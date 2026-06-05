from ccgen.detectors.base import AudioDetector, ReactionDetector
from ccgen.detectors.fixture import FixtureAudioDetector, FixtureReactionDetector


def test_fixture_audio_detector_is_deterministic(tmp_path) -> None:
    video = tmp_path / "sample.mp4"
    video.write_bytes(b"fixture")
    detector = FixtureAudioDetector()

    first = detector.detect(video)
    second = detector.detect(video)

    assert first == second
    assert first[0].event_id == "evt_fixture_001"


def test_fixture_audio_detector_conforms_to_protocol() -> None:
    detector: AudioDetector = FixtureAudioDetector()

    assert detector.detect


def test_fixture_reaction_detector_matches_known_event(tmp_path) -> None:
    video = tmp_path / "sample.mp4"
    video.write_bytes(b"fixture")
    events = FixtureAudioDetector().detect(video)

    evidence = FixtureReactionDetector().detect(video, events)

    assert len(evidence) == 1
    assert evidence[0].event_id == "evt_fixture_001"


def test_fixture_reaction_detector_conforms_to_protocol() -> None:
    detector: ReactionDetector = FixtureReactionDetector()

    assert detector.detect
