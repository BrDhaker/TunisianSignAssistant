import numpy as np
import pytest

from tsl_core.contracts.keypoint_schema import N_POINTS, KeypointSequence, SchemaKeypoints, SequenceMetadata
from tsl_core.recognition.matcher import ARMS_AND_HANDS
from tsl_core.recognition.nearest_neighbour import FRAMES, NearestNeighbour, distance, features


def sequence(frames: int, offset: float, lose_left_hand: bool = False) -> KeypointSequence:
    points = np.zeros((frames, N_POINTS, 3), dtype=np.float32)
    points[..., 0] = np.linspace(0, 1, frames)[:, None] + offset  # motion over time, shifted per sign
    mask = np.ones((frames, N_POINTS), dtype=bool)
    if lose_left_hand:
        mask[:, 25:46] = False
        points[~mask] = np.nan
    metadata = SequenceMetadata("test", "s01", 30.0, "1.3.0", "tasks-holistic")
    return KeypointSequence(SchemaKeypoints(points, mask), np.arange(frames, dtype=np.float32) / 30, metadata)


def test_features_resample_arms_and_hands():
    feats = features(sequence(10, 0.0))
    assert feats.shape == (FRAMES, len(ARMS_AND_HANDS), 2)
    assert feats[0, 0, 0] == 0.0 and feats[-1, 0, 0] == pytest.approx(1.0)


def test_distance_uses_only_shared_points():
    a, b = features(sequence(20, 0.0)), features(sequence(20, 0.5, lose_left_hand=True))
    assert distance(a, b) == pytest.approx(0.5)
    assert distance(a, np.full_like(a, np.nan)) == float("inf")


def test_ranks_labels_by_closest_reference_and_excludes_held_out():
    recognizer = NearestNeighbour(
        [("r1", "hello", sequence(20, 0.0)), ("r2", "hello", sequence(25, 0.05)), ("r3", "card", sequence(20, 1.0))]
    )

    ranked = recognizer.predict(sequence(30, 0.0), top=3)
    assert [r.label for r in ranked] == ["hello", "card"]
    held_out = recognizer.predict(sequence(30, 0.0), top=1, exclude={"r1"})
    assert held_out[0].label == "hello" and held_out[0].distance == pytest.approx(0.05, abs=1e-3)
