"""Structured report writer."""

from __future__ import annotations

from pathlib import Path

from ccgen.models import RunReport


def write_report(report: RunReport, path: Path) -> None:
    """Write a deterministic JSON report."""

    path.write_text(report.to_pretty_json(), encoding="utf-8")
