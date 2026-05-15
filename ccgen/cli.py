"""Command line interface for the caption suggestion pipeline."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

import typer

from ccgen.export.report import write_report
from ccgen.export.srt import cues_from_decisions, render_srt
from ccgen.models import AudioEvent, Decision, DecisionStatus, RunReport

app = typer.Typer(no_args_is_help=True)


class DetectorName(StrEnum):
    """Available detector backends."""

    FIXTURE = "fixture"


def _validate_parent(path: Path, label: str) -> None:
    if not path.parent.exists():
        typer.echo(f"Error: {label} parent directory does not exist: {path.parent}", err=True)
        raise typer.Exit(code=2)


def _build_stub_report(source: Path) -> RunReport:
    event = AudioEvent(
        event_id="evt_fixture_001",
        label="car horn",
        start=1.0,
        end=1.8,
        audio_confidence=0.9,
        model="fixture",
    )
    decision = Decision(
        event_id=event.event_id,
        label=event.label,
        decision=DecisionStatus.ACCEPTED,
        decision_score=0.8,
        caption_text="[car horn]",
        reasons=("fixture detector accepted a deterministic sample event",),
    )
    cues = cues_from_decisions((decision,), {event.event_id: (event.start, event.end)})
    return RunReport(source=str(source), audio_events=(event,), decisions=(decision,), cues=cues)


@app.callback()
def main() -> None:
    """Precision-first non-speech closed-caption suggestions."""


@app.command()
def suggest(
    video: Path = typer.Argument(..., exists=True, dir_okay=False, readable=True),
    out: Path = typer.Option(..., "--out", help="Path for editor-ready SRT output."),
    report: Path = typer.Option(..., "--report", help="Path for explainability JSON output."),
    detector: DetectorName = typer.Option(
        DetectorName.FIXTURE,
        "--detector",
        help="Detector backend to use. Only fixture is available in the MVP slice.",
    ),
) -> None:
    """Suggest meaningful non-speech closed-caption cues for a video."""

    _validate_parent(out, "--out")
    _validate_parent(report, "--report")

    if detector is not DetectorName.FIXTURE:
        raise typer.BadParameter(f"unsupported detector: {detector}")

    run_report = _build_stub_report(video)
    out.write_text(render_srt(run_report.cues), encoding="utf-8")
    write_report(run_report, report)
    typer.echo(f"Wrote {out}")
    typer.echo(f"Wrote {report}")


if __name__ == "__main__":
    app()
