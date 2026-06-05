import json

from typer.testing import CliRunner

from ccgen.cli import app


runner = CliRunner()


def test_suggest_writes_srt_and_report(tmp_path) -> None:
    video = tmp_path / "sample.mp4"
    video.write_bytes(b"not a real video yet")
    srt_path = tmp_path / "captions.srt"
    report_path = tmp_path / "decisions.json"

    result = runner.invoke(
        app,
        [
            "suggest",
            str(video),
            "--detector",
            "fixture",
            "--out",
            str(srt_path),
            "--report",
            str(report_path),
        ],
    )

    assert result.exit_code == 0
    assert "[car horn]" in srt_path.read_text(encoding="utf-8")
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    assert payload["source"] == str(video)
    assert payload["decisions"][0]["decision"] == "accepted"


def test_suggest_fails_when_output_parent_is_missing(tmp_path) -> None:
    video = tmp_path / "sample.mp4"
    video.write_bytes(b"not a real video yet")

    result = runner.invoke(
        app,
        [
            "suggest",
            str(video),
            "--out",
            str(tmp_path / "missing" / "captions.srt"),
            "--report",
            str(tmp_path / "decisions.json"),
        ],
    )

    assert result.exit_code != 0
    assert "--out parent directory does not exist" in result.output


def test_suggest_fails_when_input_is_missing(tmp_path) -> None:
    result = runner.invoke(
        app,
        [
            "suggest",
            str(tmp_path / "missing.mp4"),
            "--out",
            str(tmp_path / "captions.srt"),
            "--report",
            str(tmp_path / "decisions.json"),
        ],
    )

    assert result.exit_code != 0
    assert "Invalid value for" in result.output
