import numpy as np

from tsl_core.contracts.keypoint_schema import GROUPS, N_POINTS, SchemaKeypoints
from tsl_core.evaluation.mediapipe_parity import Comparison, compatible


def keypoints(offset: float = 0.0, hide_left_hand: bool = False) -> SchemaKeypoints:
    points = np.zeros((4, N_POINTS, 3), dtype=np.float32)
    points[..., 0] += offset
    mask = np.ones((4, N_POINTS), dtype=bool)
    if hide_left_hand:
        mask[:2, GROUPS["left_hand"]] = False
        points[~mask] = np.nan
    return SchemaKeypoints(points, mask)


def test_identical_keypoints_are_compatible():
    comparison = Comparison()
    comparison.add(keypoints(), keypoints())
    summary = comparison.summary()
    assert all(stats["median_error"] == 0 for stats in summary.values())
    assert summary["left_hand"]["detection_agreement"] == 1.0
    assert compatible(summary)


def test_large_offset_fails_the_rule():
    comparison = Comparison()
    comparison.add(keypoints(), keypoints(offset=0.1))
    summary = comparison.summary()
    assert np.isclose(summary["pose"]["median_error"], 0.1)
    assert not compatible(summary)


def test_missed_hand_lowers_agreement_and_skips_errors():
    comparison = Comparison()
    comparison.add(keypoints(), keypoints(hide_left_hand=True))
    summary = comparison.summary()
    assert summary["left_hand"]["detection_agreement"] == 0.5
    assert summary["left_hand"]["points_compared"] == 2 * 21
    assert not compatible(summary)
