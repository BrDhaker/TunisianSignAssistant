import cv2
import numpy as np
import pytest

from tests.test_keypoint_schema import make_raw
from tsl_core import config
from tsl_core.contracts.keypoint_schema import N_POINTS, load_sequence, save_sequence
from tsl_core.keypoints.extractor import MediaPipeExtractor, build_sequence

DJO_1 = config.DJO_LST_DIR / "source" / "DJO_1.mp4"
DJO_CROP = (190, 0, 854, 576)
needs_model = pytest.mark.skipif(not config.HOLISTIC_TASK_MODEL.exists(), reason="MediaPipe model not downloaded")


def test_build_sequence_times_and_metadata():
    sequence = build_sequence(make_raw(3), 25.0, "test:clip", "signer-01")

    np.testing.assert_allclose(sequence.t, [0.0, 0.04, 0.08], atol=1e-6)
    assert sequence.keypoints.points.shape == (3, N_POINTS, 3)
    assert sequence.metadata.mediapipe_api == "tasks-holistic"
    assert sequence.metadata.schema_version == "1"


@needs_model
def test_video_without_a_person_is_fully_masked(tmp_path):
    path = tmp_path / "empty.avi"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 25, (128, 96))
    for _ in range(3):
        writer.write(np.full((96, 128, 3), 127, dtype=np.uint8))
    writer.release()

    sequence = MediaPipeExtractor().extract(path, "test:empty", "none")

    assert sequence.keypoints.mask.shape == (3, N_POINTS)
    assert not sequence.keypoints.mask.any()


@needs_model
@pytest.mark.skipif(not DJO_1.exists(), reason="DJO LST dataset not present")
def test_djo_clip_to_npz_and_back(tmp_path):
    sequence = MediaPipeExtractor().extract(DJO_1, "djo-lst:DJO_1[300:330]", "djo-signer-01", DJO_CROP, 300, 330)
    save_sequence(tmp_path / "clip.npz", sequence)
    loaded = load_sequence(tmp_path / "clip.npz")

    assert loaded.keypoints.points.shape == (30, N_POINTS, 3)
    assert loaded.metadata.fps == pytest.approx(30, abs=0.1)
    assert loaded.keypoints.mask[:, :25].mean() > 0.9  # signer in frame: pose found
