# Intelligent CC Generation

Precision-first CLI for suggesting meaningful non-speech closed-caption cues.

The first target user is PlanetRead accessibility editors. The tool favors high
precision over recall: it should avoid cluttering captions with low-impact
ambient sounds unless the scene provides evidence that the sound matters.

## Development Setup

Create a local virtual environment before installing dependencies:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Python 3.11 and 3.12 are supported. Python 3.13 is intentionally excluded for
now because pytest capture crashed in this local environment before test
collection.

Run checks:

```bash
pytest
ruff check .
mypy ccgen
python -m build
```

## Project Status & Usage

For detailed instructions on how to use the tool, install ML dependencies, and understand the scoring engine, see the [User Guide](USER_GUIDE.md).

**Current Status:**
- **Audio Detection:** Implemented using the MIT Audio Spectrogram Transformer (AST). Requires `pip install -e ".[ml]"`.
- **Pipeline & Scoring:** Fully implemented (prioritizes high-impact sounds, penalizes ambient noise).
- **Visual Reaction Detection:** Not yet implemented (currently uses a placeholder). Ambient sounds will currently be rejected because the scoring engine requires visual reaction evidence to accept them.

## MVP CLI Contract

To test the pipeline quickly without ML models:
```bash
ccgen suggest input.mp4 --detector fixture --out captions.srt --report decisions.json
```

To run with real ML audio detection (requires `[ml]` dependencies and `ffmpeg`):
```bash
ccgen suggest input.mp4 --detector ast --out captions.srt --report decisions.json
```

The MVP ships local packaging only. Public PyPI/TestPyPI publishing is not in
scope until the maintainer decides otherwise.
