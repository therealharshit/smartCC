"""Core data contracts for the caption suggestion pipeline."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class DecisionStatus(StrEnum):
    """Decision outcome for a detected non-speech event."""

    ACCEPTED = "accepted"
    REJECTED = "rejected"


class RawLabel(BaseModel):
    """Raw model label before editor-facing normalization."""

    model_config = ConfigDict(frozen=True)

    label: str = Field(min_length=1)
    score: float = Field(ge=0.0, le=1.0)


class AudioEvent(BaseModel):
    """Timestamped non-speech audio event."""

    model_config = ConfigDict(frozen=True)

    event_id: str = Field(min_length=1)
    label: str = Field(min_length=1)
    start: float = Field(ge=0.0)
    end: float = Field(gt=0.0)
    audio_confidence: float = Field(ge=0.0, le=1.0)
    model: str = Field(min_length=1)
    raw_labels: tuple[RawLabel, ...] = ()

    @model_validator(mode="after")
    def validate_time_bounds(self) -> AudioEvent:
        if self.end <= self.start:
            raise ValueError("audio event end must be greater than start")
        return self


class ReactionEvidence(BaseModel):
    """Visual and temporal evidence that an audio event matters to the scene."""

    model_config = ConfigDict(frozen=True)

    event_id: str = Field(min_length=1)
    reaction_confidence: float = Field(ge=0.0, le=1.0)
    signals: dict[str, bool | float | int | str | None] = Field(default_factory=dict)
    frame_window: tuple[float, float]

    @model_validator(mode="after")
    def validate_frame_window(self) -> ReactionEvidence:
        start, end = self.frame_window
        if start < 0:
            raise ValueError("frame window start must be non-negative")
        if end <= start:
            raise ValueError("frame window end must be greater than start")
        return self


class Decision(BaseModel):
    """Caption decision plus the explanation editors can audit."""

    model_config = ConfigDict(frozen=True)

    event_id: str = Field(min_length=1)
    label: str = Field(min_length=1)
    decision: DecisionStatus
    decision_score: float = Field(ge=0.0, le=1.0)
    caption_text: str | None = None
    reasons: tuple[str, ...] = Field(min_length=1)

    @field_validator("reasons")
    @classmethod
    def validate_reasons(cls, reasons: tuple[str, ...]) -> tuple[str, ...]:
        if any(not reason.strip() for reason in reasons):
            raise ValueError("decision reasons must be non-empty")
        return reasons

    @model_validator(mode="after")
    def validate_caption_text(self) -> Decision:
        if self.decision is DecisionStatus.ACCEPTED and not self.caption_text:
            raise ValueError("accepted decisions require caption_text")
        if self.decision is DecisionStatus.REJECTED and self.caption_text is not None:
            raise ValueError("rejected decisions must not include caption_text")
        return self


class CaptionCue(BaseModel):
    """SRT-ready caption cue."""

    model_config = ConfigDict(frozen=True)

    index: int = Field(ge=1)
    start: float = Field(ge=0.0)
    end: float = Field(gt=0.0)
    text: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_time_bounds(self) -> CaptionCue:
        if self.end <= self.start:
            raise ValueError("caption cue end must be greater than start")
        return self


class RunReport(BaseModel):
    """Complete structured output for one CLI run."""

    model_config = ConfigDict(frozen=True)

    source: str = Field(min_length=1)
    audio_events: tuple[AudioEvent, ...] = ()
    reaction_evidence: tuple[ReactionEvidence, ...] = ()
    decisions: tuple[Decision, ...] = ()
    cues: tuple[CaptionCue, ...] = ()

    def to_pretty_json(self) -> str:
        """Return stable JSON for reports and snapshots."""

        return self.model_dump_json(indent=2) + "\n"
