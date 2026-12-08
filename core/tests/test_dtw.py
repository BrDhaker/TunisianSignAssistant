import numpy as np
import pytest

from tests.test_nearest_neighbour import sequence
from tsl_core.contracts.keypoint_schema import N_POINTS, KeypointSequence, SchemaKeypoints, SequenceMetadata
from tsl_core.recognition import nearest_neighbour
from tsl_core.recognition.dtw import (
    NO_SHARED_POINTS_COST,
    DtwMatcher,
    distance,
    dtw_batch,
    features,
    fill_gaps,
    frame_costs,
)


def eased(frames: int, offset: float = 0.0) -> KeypointSequence:
    """The same path as `sequence` but signed slowly at first and fast at the end."""
    points = np.zeros((frames, N_POINTS, 3), dtype=np.float32)
    points[..., 0] = (np.linspace(0, 1, frames) ** 2)[:, None] + offset
    mask = np.ones((frames, N_POINTS), dtype=bool)
    metadata = SequenceMetadata("test", "s01", 30.0, "1.3.0", "tasks-holistic")
    return KeypointSequence(SchemaKeypoints(points, mask), np.arange(frames, dtype=np.float32) / 30, metadata)


def test_fill_gaps_interpolates_inside_and_holds_edges():
    points = np.array([[[np.nan, 0.0]], [[1.0, 0.0]], [[np.nan, 0.0]], [[3.0, 0.0]], [[np.nan, 0.0]]])
    np.testing.assert_allclose(fill_gaps(points)[:, 0, 0], [1.0, 1.0, 2.0, 3.0, 3.0])


def test_never_detected_points_stay_missing_and_cost_a_penalty():
    a = np.full((2, 1, 2), np.nan, dtype=np.float32)
    references = np.zeros((2, 1, 3, 1), dtype=np.float32)  # x, y planes of one 3-frame reference
    assert np.isnan(fill_gaps(a)).all()
    np.testing.assert_allclose(frame_costs(a, references, np.ones((1, 1), dtype=bool)), NO_SHARED_POINTS_COST)


def test_dtw_is_zero_on_itself_and_follows_the_cheapest_path():
    costs = np.array([[0.0, 1.0, 1.0], [1.0, 0.0, 1.0], [1.0, 1.0, 0.0]])
    assert dtw_batch(costs[None], np.array([3]))[0] == 0.0
    assert dtw_batch(np.ones((1, 4, 2)), np.array([2]))[0] == pytest.approx(4 / 6)  # 4 steps of cost 1 over 4 + 2


def test_time_warping_absorbs_a_change_of_speed():
    steady, eased_take = features(sequence(30, 0.0)), features(eased(30))
    warped = distance(steady, eased_take)
    unwarped = nearest_neighbour.distance(
        nearest_neighbour.features(sequence(30, 0.0)), nearest_neighbour.features(eased(30))
    )
    assert warped < unwarped / 2


def test_long_sequences_are_subsampled():
    assert features(sequence(100, 0.0)).shape[0] == 40


def test_matcher_ranks_the_same_sign_signed_at_another_speed_first():
    matcher = DtwMatcher([("r1", "hello", eased(40)), ("r2", "card", sequence(30, 0.3))])
    assert matcher.predict(sequence(25, 0.0), top=2)[0].label == "hello"


def slow_dtw(costs: np.ndarray, band: float = 0.3) -> float:
    """Plain-loop DTW with the same band, as an independent check of the batched version."""
    rows, cols = costs.shape
    window = max(int(band * max(rows, cols)), abs(rows - cols)) + 1
    total = np.full((rows + 1, cols + 1), np.inf)
    total[0, 0] = 0.0
    for i in range(1, rows + 1):
        centre = round(i * cols / rows)
        for j in range(max(1, centre - window), min(cols, centre + window) + 1):
            total[i, j] = costs[i - 1, j - 1] + min(total[i - 1, j], total[i, j - 1], total[i - 1, j - 1])
    return float(total[rows, cols] / (rows + cols))


def test_batched_matcher_equals_pairwise_slow_dtw():
    rng = np.random.default_rng(1)
    sequences = []
    for frames in (12, 25, 40, 60, 33):
        points = rng.normal(size=(frames, N_POINTS, 3)).astype(np.float32)
        mask = np.ones((frames, N_POINTS), dtype=bool)
        mask[:, 25:46] = rng.random() < 0.4  # left hand absent from some sequences
        mask[rng.random((frames, N_POINTS)) < 0.1] = False  # and short gaps everywhere
        points[~mask] = np.nan
        metadata = SequenceMetadata("test", "s01", 30.0, "1.3.0", "tasks-holistic")
        sequences.append(KeypointSequence(SchemaKeypoints(points, mask), np.arange(frames) / 30, metadata))
    matcher = DtwMatcher([(str(i), str(i), s) for i, s in enumerate(sequences)])

    for query in sequences:
        q = features(query)
        expected = []
        for reference in sequences:
            r = features(reference)
            per_point = np.linalg.norm(q[:, None] - r[None, :], axis=-1)
            shared = ~np.isnan(per_point)
            counts = shared.sum(axis=-1)
            costs = np.where(counts > 0, np.where(shared, per_point, 0).sum(-1) / np.maximum(counts, 1), 1.0)
            expected.append(slow_dtw(costs))
        np.testing.assert_allclose(matcher.distances(q), expected, rtol=1e-5)
