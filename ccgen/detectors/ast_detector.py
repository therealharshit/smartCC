"""Audio event detection using the Audio Spectrogram Transformer (AST).

Requires the ``ml`` optional dependency group::

    pip install -e ".[ml]"

Also requires ``ffmpeg`` on PATH for audio extraction from video files.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torchaudio  # type: ignore[import-untyped]
from transformers import ASTFeatureExtractor, ASTForAudioClassification

from ccgen.decision.taxonomy import normalize_label
from ccgen.models import AudioEvent, RawLabel, ReactionEvidence

_TARGET_SAMPLE_RATE = 16_000

# AudioSet labels that correspond to human speech — we skip these.
_SPEECH_KEYWORDS: frozenset[str] = frozenset(
    {
        "speech",
        "singing",
        "narration",
        "conversation",
        "talk",
        "voice",
        "choir",
        "chant",
        "whispering",
        "babbling",
        "laughter",
        "giggle",
        "snicker",
        "crowd",
        "hubbub",
    }
)


def _is_speech_label(label: str) -> bool:
    """Return True if *label* describes speech or human vocalisation."""
    lower = label.lower()
    return any(kw in lower for kw in _SPEECH_KEYWORDS)


class ASTAudioDetector:
    """Detect non-speech audio events from video using the AST model.

    The model is loaded lazily on first call to :meth:`detect`.
    """

    def __init__(
        self,
        model_name: str = "MIT/ast-finetuned-audioset-10-10-0.4593",
        confidence_threshold: float = 0.30,
        segment_duration: float = 2.0,
        hop_duration: float = 1.0,
        top_k: int = 5,
    ) -> None:
        self._model_name = model_name
        self._confidence_threshold = confidence_threshold
        self._segment_duration = segment_duration
        self._hop_duration = hop_duration
        self._top_k = top_k
        self._feature_extractor: ASTFeatureExtractor | None = None
        self._model: ASTForAudioClassification | None = None

    def detect(self, video: Path) -> tuple[AudioEvent, ...]:
        """Extract audio from *video*, classify sliding windows, merge."""
        self._ensure_model()
        waveform, sample_rate = self._extract_audio(video)

        raw_events = self._classify_windows(waveform, sample_rate)
        merged = self._merge_events(raw_events)
        return tuple(merged)

    def _ensure_model(self) -> None:
        if self._model is not None:
            return
        self._feature_extractor = ASTFeatureExtractor.from_pretrained(self._model_name)
        model: ASTForAudioClassification = ASTForAudioClassification.from_pretrained(
            self._model_name,
        )
        model.eval()  # type: ignore[no-untyped-call]
        self._model = model

    @staticmethod
    def _extract_audio(video: Path) -> tuple[torch.Tensor, int]:
        """Use ffmpeg to pull mono 16 kHz WAV from *video*."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = Path(tmp.name)
        try:
            subprocess.run(
                [
                    "ffmpeg",
                    "-i",
                    str(video),
                    "-ac",
                    "1",
                    "-ar",
                    str(_TARGET_SAMPLE_RATE),
                    "-y",
                    "-loglevel",
                    "error",
                    str(tmp_path),
                ],
                check=True,
                capture_output=True,
            )
            waveform, sample_rate = torchaudio.load(str(tmp_path))
            return waveform, int(sample_rate)
        finally:
            tmp_path.unlink(missing_ok=True)

    def _classify_windows(
        self,
        waveform: torch.Tensor,
        sample_rate: int,
    ) -> list[AudioEvent]:
        """Slide a window across the waveform and classify each segment."""
        assert self._feature_extractor is not None
        assert self._model is not None

        segment_samples = int(self._segment_duration * sample_rate)
        hop_samples = int(self._hop_duration * sample_rate)
        total_samples = waveform.shape[-1]

        events: list[AudioEvent] = []
        event_counter = 0

        for start_sample in range(0, max(1, total_samples - segment_samples + 1), hop_samples):
            end_sample = min(start_sample + segment_samples, total_samples)
            segment = waveform[..., start_sample:end_sample]

            # Pad short final segment
            if segment.shape[-1] < segment_samples:
                pad_size = segment_samples - segment.shape[-1]
                segment = torch.nn.functional.pad(segment, (0, pad_size))

            start_time = start_sample / sample_rate
            end_time = end_sample / sample_rate

            audio_np: np.ndarray[Any, np.dtype[np.float32]] = (
                segment.squeeze(0).numpy().astype(np.float32)
            )
            inputs = self._feature_extractor(
                audio_np,
                sampling_rate=_TARGET_SAMPLE_RATE,
                return_tensors="pt",
            )
            with torch.no_grad():
                logits: torch.Tensor = self._model(**inputs).logits
                probs = torch.softmax(logits, dim=-1)[0]

            id2label: dict[int, str] = self._model.config.id2label  # type: ignore[assignment]
            top_indices = torch.argsort(probs, descending=True)[: self._top_k]

            for idx in top_indices:
                label_raw = id2label[int(idx.item())]
                score = float(probs[idx].item())
                if score < self._confidence_threshold:
                    break
                if _is_speech_label(label_raw):
                    continue

                events.append(
                    AudioEvent(
                        event_id=f"evt_ast_{event_counter:04d}",
                        label=normalize_label(label_raw.lower()),
                        start=round(start_time, 3),
                        end=round(end_time, 3),
                        audio_confidence=round(score, 4),
                        model="ast-audioset",
                        raw_labels=(RawLabel(label=label_raw.lower(), score=round(score, 4)),),
                    )
                )
                event_counter += 1

        return events

    @staticmethod
    def _merge_events(events: list[AudioEvent]) -> list[AudioEvent]:
        """Merge consecutive detections of the same label into longer events."""
        if not events:
            return []

        by_label: dict[str, list[AudioEvent]] = {}
        for event in events:
            by_label.setdefault(event.label, []).append(event)

        merged: list[AudioEvent] = []
        final_counter = 0

        for _label, group in sorted(by_label.items()):
            group.sort(key=lambda e: e.start)
            current = group[0]

            for nxt in group[1:]:
                if nxt.start <= current.end:
                    # Overlapping or adjacent — extend
                    current = AudioEvent(
                        event_id=current.event_id,
                        label=current.label,
                        start=current.start,
                        end=max(current.end, nxt.end),
                        audio_confidence=max(
                            current.audio_confidence,
                            nxt.audio_confidence,
                        ),
                        model=current.model,
                        raw_labels=current.raw_labels + nxt.raw_labels,
                    )
                else:
                    merged.append(current)
                    current = nxt
            merged.append(current)

        # Re-sort by start time and assign clean IDs
        merged.sort(key=lambda e: e.start)
        final: list[AudioEvent] = []
        for event in merged:
            final.append(
                AudioEvent(
                    event_id=f"evt_ast_{final_counter:04d}",
                    label=event.label,
                    start=event.start,
                    end=event.end,
                    audio_confidence=event.audio_confidence,
                    model=event.model,
                    raw_labels=event.raw_labels,
                )
            )
            final_counter += 1
        return final


class NoOpReactionDetector:
    """Placeholder — returns no visual evidence.

    A real implementation would use a vision model to detect character
    reactions (head turns, startled expressions, etc.) correlated with
    the audio events.
    """

    def detect(
        self,
        video: Path,
        events: tuple[AudioEvent, ...],
    ) -> tuple[ReactionEvidence, ...]:
        del video, events
        return ()
