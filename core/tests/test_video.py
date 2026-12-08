import cv2
import numpy as np
import pytest

from tsl_core.keypoints.video import frame_count, read_frames, video_fps


@pytest.fixture
def video(tmp_path):
    path = tmp_path / "clip.avi"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 30, (64, 48))
    for value in (0, 100, 200, 250):
        frame = np.zeros((48, 64, 3), dtype=np.uint8)
        frame[:, :32] = value  # left half carries the frame's marker
        writer.write(frame)
    writer.release()
    return path


def test_reads_all_frames_cropped_to_rgb(video):
    frames = list(read_frames(video, (0, 0, 32, 48)))
    assert frame_count(video) == 4
    assert len(frames) == 4
    assert frames[0].shape == (48, 32, 3)
    assert [int(f.mean()) for f in frames] == pytest.approx([0, 100, 200, 250], abs=3)


def test_reads_a_range(video):
    frames = list(read_frames(video, (0, 0, 32, 48), start=1, end=3))
    assert [int(f.mean()) for f in frames] == pytest.approx([100, 200], abs=3)


def test_range_past_the_end_raises(video):
    with pytest.raises(RuntimeError):
        list(read_frames(video, (0, 0, 32, 48), start=2, end=9))


def test_reads_whole_frames_and_frame_rate(video):
    frames = list(read_frames(video))
    assert frames[0].shape == (48, 64, 3)
    assert video_fps(video) == pytest.approx(30)
