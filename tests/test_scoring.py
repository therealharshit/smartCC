from ccgen.decision.scoring import DecisionConfig, score_event, score_events
from ccgen.models import AudioEvent, DecisionStatus, ReactionEvidence


def _event(label: str, confidence: float = 0.8, event_id: str = "evt_001") -> AudioEvent:
    return AudioEvent(
        event_id=event_id,
        label=label,
        start=1.0,
        end=1.5,
        audio_confidence=confidence,
        model="fixture",
    )


def _evidence(confidence: float = 0.7, event_id: str = "evt_001") -> ReactionEvidence:
    return ReactionEvidence(
        event_id=event_id,
        reaction_confidence=confidence,
        signals={"person_visible": True},
        frame_window=(0.8, 1.8),
    )


def test_rejects_event_below_audio_floor() -> None:
    decision = score_event(_event("car horn", confidence=0.3), _evidence())

    assert decision.decision is DecisionStatus.REJECTED
    assert "below floor" in decision.reasons[0]


def test_accepts_high_priority_event_at_lower_threshold() -> None:
    decision = score_event(_event("gunfire", confidence=0.72), None)

    assert decision.decision is DecisionStatus.ACCEPTED
    assert decision.caption_text == "[gunshot]"
    assert any("high-priority" in reason for reason in decision.reasons)


def test_rejects_ambient_event_without_reaction() -> None:
    decision = score_event(_event("background music", confidence=0.9), None)

    assert decision.decision is DecisionStatus.REJECTED
    assert any("ambient class penalty" in reason for reason in decision.reasons)
    assert any("below ambient requirement" in reason for reason in decision.reasons)


def test_accepts_ambient_event_with_strong_reaction() -> None:
    decision = score_event(_event("background music", confidence=0.98), _evidence(0.95))

    assert decision.decision is DecisionStatus.ACCEPTED
    assert decision.caption_text == "[background music]"


def test_rejects_routine_event_below_decision_threshold() -> None:
    decision = score_event(_event("car horn", confidence=0.56), _evidence(0.2))

    assert decision.decision is DecisionStatus.REJECTED
    assert any("below threshold" in reason for reason in decision.reasons)


def test_score_events_matches_reaction_evidence_by_event_id() -> None:
    decisions = score_events(
        (
            _event("car horn", event_id="evt_001"),
            _event("background music", confidence=0.98, event_id="evt_002"),
        ),
        (_evidence(0.95, event_id="evt_002"),),
    )

    assert decisions[0].decision is DecisionStatus.REJECTED
    assert decisions[1].decision is DecisionStatus.ACCEPTED


def test_thresholds_are_configurable() -> None:
    decision = score_event(
        _event("car horn", confidence=0.56),
        _evidence(0.2),
        DecisionConfig(accept_threshold=0.4),
    )

    assert decision.decision is DecisionStatus.ACCEPTED
