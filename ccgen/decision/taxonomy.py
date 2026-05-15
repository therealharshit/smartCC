"""Normalize raw sound labels into editor-facing caption labels."""

from __future__ import annotations


_LABEL_ALIASES = {
    "vehicle horn": "car horn",
    "car horn": "car horn",
    "honking": "car horn",
    "gunshot": "gunshot",
    "gunfire": "gunshot",
    "explosion": "explosion",
    "alarm": "alarm",
    "siren": "alarm",
    "glass breaking": "glass breaking",
    "shatter": "glass breaking",
    "background music": "background music",
    "music": "background music",
    "traffic noise": "traffic noise",
    "chatter": "background chatter",
}

HIGH_PRIORITY_LABELS = frozenset(
    {
        "alarm",
        "explosion",
        "glass breaking",
        "gunshot",
        "scream",
        "crash",
    }
)

AMBIENT_LABELS = frozenset(
    {
        "background chatter",
        "background music",
        "traffic noise",
    }
)


def normalize_label(raw_label: str) -> str:
    """Return a conservative editor-facing label."""

    normalized = " ".join(raw_label.lower().strip().split())
    return _LABEL_ALIASES.get(normalized, normalized)


def caption_text_for(label: str) -> str:
    """Return bracketed CC text for a normalized label."""

    return f"[{label}]"
