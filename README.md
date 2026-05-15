# Intelligent CC Generation

Precision-first CLI for suggesting meaningful non-speech closed-caption cues.

The first target user is PlanetRead accessibility editors. The tool favors high
precision over recall: it should avoid cluttering captions with low-impact
ambient sounds unless the scene provides evidence that the sound matters.

## Development Setup

Create a local virtual environment before installing dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Run checks:

```bash
pytest
ruff check .
mypy ccgen
```

## MVP CLI Contract

```bash
ccgen suggest input.mp4 --detector fixture --out captions.srt --report decisions.json
```

The MVP ships local packaging only. Public PyPI/TestPyPI publishing is not in
scope until the maintainer decides otherwise.
