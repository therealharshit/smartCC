"""Normalize raw sound labels into editor-facing caption labels."""

from __future__ import annotations


_LABEL_ALIASES = {
    # Horn / honking
    "vehicle horn": "car horn",
    "car horn": "car horn",
    "honking": "car horn",
    "vehicle horn, car horn, honking": "car horn",
    "beep, bleep": "car horn",
    # Gunshot
    "gunshot": "gunshot",
    "gunfire": "gunshot",
    "gunshot, gunfire": "gunshot",
    # Explosion
    "explosion": "explosion",
    "burst, pop": "explosion",
    # Alarm / siren
    "alarm": "alarm",
    "siren": "alarm",
    "alarm clock": "alarm",
    "fire alarm": "alarm",
    "smoke detector, smoke alarm": "alarm",
    "civil defense siren": "alarm",
    "ambulance (siren)": "alarm",
    "fire engine, fire truck (siren)": "alarm",
    "police car (siren)": "alarm",
    # Glass
    "glass breaking": "glass breaking",
    "shatter": "glass breaking",
    "glass": "glass breaking",
    # Music
    "background music": "background music",
    "music": "background music",
    "musical instrument": "background music",
    # Traffic
    "traffic noise": "traffic noise",
    "traffic noise, roadway noise": "traffic noise",
    # Chatter
    "chatter": "background chatter",
    # Dog / bark
    "dog": "dog barking",
    "bark": "dog barking",
    "dog bark": "dog barking",
    "bow-wow": "dog barking",
    # Knock
    "knock": "knock",
    "door knock": "knock",
    "tap": "knock",
    # Crash
    "crash": "crash",
    "smash, crash": "crash",
    # Screaming
    "scream": "scream",
    "screaming": "scream",
    "shout": "scream",
    "yell": "scream",
    # Thunder
    "thunder": "thunder",
    "thunderstorm": "thunder",
    # Bell
    "bell": "bell",
    "church bell": "bell",
    "doorbell": "doorbell",
    # Telephone
    "telephone": "telephone ring",
    "telephone bell ringing": "telephone ring",
    "ringtone": "telephone ring",
    # Crying
    "crying, sobbing": "crying",
    "baby cry, infant cry": "baby crying",
    "whimper": "crying",
}

HIGH_PRIORITY_LABELS = frozenset(
    {
        "alarm",
        "explosion",
        "glass breaking",
        "gunshot",
        "scream",
        "crash",
        "baby crying",
        "thunder",
    }
)

AMBIENT_LABELS = frozenset(
    {
        "background chatter",
        "background music",
        "traffic noise",
        "wind",
        "rain",
        "water",
    }
)


def normalize_label(raw_label: str) -> str:
    """Return a conservative editor-facing label."""

    normalized = " ".join(raw_label.lower().strip().split())
    return _LABEL_ALIASES.get(normalized, normalized)


def caption_text_for(label: str) -> str:
    """Return bracketed CC text for a normalized label."""

    return f"[{label}]"
