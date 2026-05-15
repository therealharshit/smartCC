from ccgen.export.srt import cues_from_decisions, render_srt
from ccgen.models import Decision, DecisionStatus


def _accepted(event_id: str, text: str = "[car horn]") -> Decision:
    return Decision(
        event_id=event_id,
        label=text.strip("[]"),
        decision=DecisionStatus.ACCEPTED,
        decision_score=0.8,
        caption_text=text,
        reasons=("accepted",),
    )


def _rejected(event_id: str) -> Decision:
    return Decision(
        event_id=event_id,
        label="background music",
        decision=DecisionStatus.REJECTED,
        decision_score=0.2,
        reasons=("rejected",),
    )


def test_render_srt_formats_milliseconds() -> None:
    cues = cues_from_decisions((_accepted("evt_001"),), {"evt_001": (1.234, 2.345)})

    assert render_srt(cues) == "1\n00:00:01,234 --> 00:00:02,345\n[car horn]\n"


def test_cues_exclude_rejected_decisions() -> None:
    cues = cues_from_decisions(
        (_accepted("evt_001"), _rejected("evt_002")),
        {"evt_001": (1.0, 2.0), "evt_002": (3.0, 4.0)},
    )

    assert len(cues) == 1
    assert cues[0].text == "[car horn]"


def test_cues_apply_minimum_duration() -> None:
    cues = cues_from_decisions((_accepted("evt_001"),), {"evt_001": (1.0, 1.1)})

    assert cues[0].end == 1.8


def test_cues_apply_maximum_duration() -> None:
    cues = cues_from_decisions((_accepted("evt_001"),), {"evt_001": (1.0, 20.0)})

    assert cues[0].end == 6.0


def test_cues_are_sorted_and_reindexed() -> None:
    cues = cues_from_decisions(
        (_accepted("evt_002", "[alarm]"), _accepted("evt_001", "[car horn]")),
        {"evt_001": (1.0, 2.0), "evt_002": (3.0, 4.0)},
    )

    assert [cue.index for cue in cues] == [1, 2]
    assert [cue.text for cue in cues] == ["[car horn]", "[alarm]"]


def test_cues_skip_overlaps_by_default() -> None:
    cues = cues_from_decisions(
        (_accepted("evt_001"), _accepted("evt_002", "[alarm]")),
        {"evt_001": (1.0, 2.0), "evt_002": (1.5, 2.5)},
    )

    assert len(cues) == 1
    assert cues[0].text == "[car horn]"


def test_render_empty_srt() -> None:
    assert render_srt(()) == ""
