import json

import pytest
from pydantic import ValidationError

from ccgen.models import (
    AudioEvent,
    CaptionCue,
    Decision,
    DecisionStatus,
    RawLabel,
    ReactionEvidence,
    RunReport,
)


def test_audio_event_validates_time_bounds() -> None:
    event = AudioEvent(
        event_id="evt_001",
        label="car horn",
        start=1.0,
        end=1.5,
        audio_confidence=0.91,
        model="fixture",
        raw_labels=(RawLabel(label="vehicle horn", score=0.82),),
    )

    assert event.end > event.start


def test_audio_event_rejects_invalid_time_bounds() -> None:
    with pytest.raises(ValidationError, match="end must be greater than start"):
        AudioEvent(
            event_id="evt_001",
            label="car horn",
            start=2.0,
            end=2.0,
            audio_confidence=0.91,
            model="fixture",
        )


def test_reaction_evidence_accepts_partial_signals() -> None:
    evidence = ReactionEvidence(
        event_id="evt_001",
        reaction_confidence=0.7,
        signals={"person_visible": True, "head_motion_delta": 0.4},
        frame_window=(0.8, 1.8),
    )

    assert evidence.signals["person_visible"] is True


def test_decision_requires_caption_text_for_accepted_events() -> None:
    with pytest.raises(ValidationError, match="accepted decisions require caption_text"):
        Decision(
            event_id="evt_001",
            label="car horn",
            decision=DecisionStatus.ACCEPTED,
            decision_score=0.8,
            reasons=("audio confidence passed",),
        )


def test_decision_rejects_caption_text_for_rejected_events() -> None:
    with pytest.raises(ValidationError, match="rejected decisions must not include caption_text"):
        Decision(
            event_id="evt_001",
            label="car horn",
            decision=DecisionStatus.REJECTED,
            decision_score=0.2,
            caption_text="[car horn]",
            reasons=("below threshold",),
        )


def test_caption_cue_validates_time_bounds() -> None:
    cue = CaptionCue(index=1, start=1.0, end=2.0, text="[car horn]")

    assert cue.text == "[car horn]"


def test_run_report_serializes_deterministic_json() -> None:
    report = RunReport(
        source="sample.mp4",
        audio_events=(
            AudioEvent(
                event_id="evt_001",
                label="car horn",
                start=1.0,
                end=1.5,
                audio_confidence=0.91,
                model="fixture",
            ),
        ),
        decisions=(
            Decision(
                event_id="evt_001",
                label="car horn",
                decision=DecisionStatus.ACCEPTED,
                decision_score=0.8,
                caption_text="[car horn]",
                reasons=("audio confidence passed",),
            ),
        ),
        cues=(CaptionCue(index=1, start=1.0, end=1.5, text="[car horn]"),),
    )

    payload = json.loads(report.to_pretty_json())
    assert payload["source"] == "sample.mp4"
    assert payload["audio_events"][0]["event_id"] == "evt_001"
    assert payload["decisions"][0]["decision"] == "accepted"
