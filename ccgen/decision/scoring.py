"""Rule-based caption decision scoring."""

from __future__ import annotations

from dataclasses import dataclass

from ccgen.decision.taxonomy import (
    AMBIENT_LABELS,
    HIGH_PRIORITY_LABELS,
    caption_text_for,
    normalize_label,
)
from ccgen.models import AudioEvent, Decision, DecisionStatus, ReactionEvidence


@dataclass(frozen=True)
class DecisionConfig:
    """Thresholds for precision-first caption decisions."""

    audio_floor: float = 0.55
    accept_threshold: float = 0.65
    high_priority_threshold: float = 0.58
    reaction_required_threshold: float = 0.55
    audio_weight: float = 0.65
    reaction_weight: float = 0.35
    high_priority_bonus: float = 0.12
    ambient_penalty: float = 0.22


def score_event(
    event: AudioEvent,
    evidence: ReactionEvidence | None,
    config: DecisionConfig | None = None,
) -> Decision:
    """Score one audio event and return an explainable accept/reject decision."""

    thresholds = config or DecisionConfig()
    label = normalize_label(event.label)
    reaction_confidence = evidence.reaction_confidence if evidence else 0.0
    score = (
        thresholds.audio_weight * event.audio_confidence
        + thresholds.reaction_weight * reaction_confidence
    )
    reasons: list[str] = []

    if event.audio_confidence < thresholds.audio_floor:
        reasons.append(
            f"audio confidence {event.audio_confidence:.2f} below floor "
            f"{thresholds.audio_floor:.2f}"
        )
        return _rejected(event.event_id, label, score, reasons)

    reasons.append(
        f"audio confidence {event.audio_confidence:.2f} >= floor {thresholds.audio_floor:.2f}"
    )

    if label in HIGH_PRIORITY_LABELS:
        score += thresholds.high_priority_bonus
        reasons.append(f"high-priority label bonus applied for {label}")

    if label in AMBIENT_LABELS:
        score -= thresholds.ambient_penalty
        reasons.append(f"ambient class penalty applied for {label}")
        if reaction_confidence < thresholds.reaction_required_threshold:
            reasons.append(
                f"reaction confidence {reaction_confidence:.2f} below ambient requirement "
                f"{thresholds.reaction_required_threshold:.2f}"
            )
            return _rejected(event.event_id, label, score, reasons)

    if evidence:
        reasons.append(f"reaction confidence {reaction_confidence:.2f} included")
    else:
        reasons.append("no visual reaction evidence available")

    threshold = (
        thresholds.high_priority_threshold
        if label in HIGH_PRIORITY_LABELS
        else thresholds.accept_threshold
    )
    if score >= threshold:
        reasons.append(f"decision score {score:.2f} >= threshold {threshold:.2f}")
        return Decision(
            event_id=event.event_id,
            label=label,
            decision=DecisionStatus.ACCEPTED,
            decision_score=_clamp_score(score),
            caption_text=caption_text_for(label),
            reasons=tuple(reasons),
        )

    reasons.append(f"decision score {score:.2f} below threshold {threshold:.2f}")
    return _rejected(event.event_id, label, score, reasons)


def score_events(
    events: tuple[AudioEvent, ...],
    evidence_items: tuple[ReactionEvidence, ...],
    config: DecisionConfig | None = None,
) -> tuple[Decision, ...]:
    """Score all events, matching visual evidence by event id."""

    evidence_by_id = {evidence.event_id: evidence for evidence in evidence_items}
    return tuple(score_event(event, evidence_by_id.get(event.event_id), config) for event in events)


def _rejected(event_id: str, label: str, score: float, reasons: list[str]) -> Decision:
    return Decision(
        event_id=event_id,
        label=label,
        decision=DecisionStatus.REJECTED,
        decision_score=_clamp_score(score),
        reasons=tuple(reasons),
    )


def _clamp_score(score: float) -> float:
    return round(max(0.0, min(1.0, score)), 4)
