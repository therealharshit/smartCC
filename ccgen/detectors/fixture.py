"""Deterministic detectors for tests and demos."""

from __future__ import annotations

from pathlib import Path

from ccgen.models import AudioEvent, RawLabel, ReactionEvidence


class FixtureAudioDetector:
    """Return stable audio events without model downloads."""

    def detect(self, video: Path) -> tuple[AudioEvent, ...]:
        del video
        return (
            AudioEvent(
                event_id="evt_fixture_001",
                label="vehicle horn",
                start=1.0,
                end=1.8,
                audio_confidence=0.9,
                model="fixture",
                raw_labels=(RawLabel(label="vehicle horn", score=0.9),),
            ),
            AudioEvent(
                event_id="evt_fixture_002",
                label="background music",
                start=4.0,
                end=6.0,
                audio_confidence=0.88,
                model="fixture",
                raw_labels=(RawLabel(label="music", score=0.88),),
            ),
        )


class FixtureReactionDetector:
    """Return stable reaction evidence for the fixture audio events."""

    def detect(
        self,
        video: Path,
        events: tuple[AudioEvent, ...],
    ) -> tuple[ReactionEvidence, ...]:
        del video
        evidence: list[ReactionEvidence] = []
        for event in events:
            if event.event_id == "evt_fixture_001":
                evidence.append(
                    ReactionEvidence(
                        event_id=event.event_id,
                        reaction_confidence=0.8,
                        signals={"person_visible": True, "head_motion_delta": 0.62},
                        frame_window=(0.8, 2.0),
                    )
                )
        return tuple(evidence)
