from ccgen.decision.taxonomy import caption_text_for, normalize_label


def test_normalize_label_collapses_aliases() -> None:
    assert normalize_label("  Vehicle   Horn ") == "car horn"
    assert normalize_label("MUSIC") == "background music"


def test_caption_text_for_uses_bracketed_lowercase_label() -> None:
    assert caption_text_for("car horn") == "[car horn]"
