import numpy as np

from tsl_core.contracts.keypoint_schema import (
    BROWS_EYES_INDICES,
    GROUPS,
    MOUTH_INDICES,
    N_POINTS,
    RawLandmarks,
    to_schema,
)

WIDTH, HEIGHT = 800, 400


def make_raw(frames: int = 2) -> RawLandmarks:
    rng = np.random.default_rng(0)
    pose = rng.uniform(0.2, 0.8, (frames, 33, 3)).astype(np.float32)
    pose[:, 11] = [0.6, 0.5, 0.0]  # shoulder width 0.2 x 800 = 160 px
    pose[:, 12] = [0.4, 0.5, 0.0]
    face = rng.uniform(0.2, 0.8, (frames, 478, 3)).astype(np.float32)
    hand = rng.uniform(0.2, 0.8, (frames, 21, 3)).astype(np.float32)
    return RawLandmarks(pose=pose, face=face, left_hand=hand, right_hand=hand.copy(), image_size=(WIDTH, HEIGHT))


def test_groups_cover_all_points_once():
    sizes = [s.stop - s.start for s in GROUPS.values()]
    assert sizes == [25, 21, 21, 40, 24]
    assert sum(sizes) == N_POINTS
    assert len(set(MOUTH_INDICES)) == 40
    assert len(set(BROWS_EYES_INDICES)) == 24


def test_shoulders_map_to_unit_width_around_origin():
    keypoints = to_schema(make_raw())
    assert keypoints.points.shape == (2, N_POINTS, 3)
    np.testing.assert_allclose(keypoints.points[:, 11], [[0.5, 0, 0]] * 2, atol=1e-6)
    np.testing.assert_allclose(keypoints.points[:, 12], [[-0.5, 0, 0]] * 2, atol=1e-6)


def test_aspect_ratio_is_corrected():
    raw = make_raw(1)
    raw.face[0, MOUTH_INDICES[0]] = [0.5, 0.9, 0.0]  # 0.4 x 400 = 160 px below = one shoulder width
    point = to_schema(raw).points[0, GROUPS["mouth"].start]
    np.testing.assert_allclose(point[:2], [0.0, 1.0], atol=1e-6)


def test_missing_hand_is_masked_not_zero_filled():
    raw = make_raw()
    raw.left_hand[1] = np.nan
    keypoints = to_schema(raw)
    assert not keypoints.mask[1, GROUPS["left_hand"]].any()
    assert np.isnan(keypoints.points[1, GROUPS["left_hand"]]).all()
    assert keypoints.mask[0].all()


def test_frame_without_shoulders_is_fully_masked():
    raw = make_raw()
    raw.pose[0, 11] = np.nan
    keypoints = to_schema(raw)
    assert not keypoints.mask[0].any()
    assert keypoints.mask[1].all()
