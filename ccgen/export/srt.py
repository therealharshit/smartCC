"""SRT export for accepted caption decisions."""

from __future__ import annotations

from ccgen.models import CaptionCue, Decision, DecisionStatus


def cues_from_decisions(
    decisions: tuple[Decision, ...],
    event_times: dict[str, tuple[float, float]],
    min_duration: float = 0.8,
    max_duration: float = 5.0,
) -> tuple[CaptionCue, ...]:
    """Create non-overlapping cues for accepted decisions."""

    accepted = [decision for decision in decisions if decision.decision is DecisionStatus.ACCEPTED]
    accepted.sort(key=lambda decision: event_times[decision.event_id][0])

    cues: list[CaptionCue] = []
    last_end = 0.0
    for decision in accepted:
        start, end = event_times[decision.event_id]
        duration = max(min_duration, min(max_duration, end - start))
        adjusted_end = start + duration
        if start < last_end:
            continue
        cues.append(
            CaptionCue(
                index=len(cues) + 1,
                start=start,
                end=adjusted_end,
                text=decision.caption_text or decision.label,
            )
        )
        last_end = adjusted_end
    return tuple(cues)


def render_srt(cues: tuple[CaptionCue, ...]) -> str:
    """Render cues as an SRT document."""

    blocks = [
        f"{cue.index}\n{_format_timestamp(cue.start)} --> {_format_timestamp(cue.end)}\n{cue.text}"
        for cue in cues
    ]
    if not blocks:
        return ""
    return "\n\n".join(blocks) + "\n"


def _format_timestamp(seconds: float) -> str:
    total_milliseconds = round(seconds * 1000)
    milliseconds = total_milliseconds % 1000
    total_seconds = total_milliseconds // 1000
    secs = total_seconds % 60
    total_minutes = total_seconds // 60
    minutes = total_minutes % 60
    hours = total_minutes // 60
    return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"
