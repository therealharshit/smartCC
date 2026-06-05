"""Detector interfaces."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from ccgen.models import AudioEvent, ReactionEvidence


class AudioDetector(Protocol):
    """Detect non-speech audio events for a video."""

    def detect(self, video: Path) -> tuple[AudioEvent, ...]:
        """Return timestamped audio events."""


class ReactionDetector(Protocol):
    """Detect visual reaction evidence for audio events."""

    def detect(
        self,
        video: Path,
        events: tuple[AudioEvent, ...],
    ) -> tuple[ReactionEvidence, ...]:
        """Return reaction evidence keyed by audio event id."""
