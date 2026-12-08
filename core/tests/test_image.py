import cv2
import numpy as np
import pytest

from tsl_core.keypoints.image import read_image_rgb


def test_reads_non_ascii_path_as_rgb(tmp_path):
    path = tmp_path / "métro(1).png"
    bgr = np.zeros((8, 6, 3), dtype=np.uint8)
    bgr[..., 0] = 255  # blue in OpenCV's BGR order
    ok, encoded = cv2.imencode(".png", bgr)
    assert ok
    encoded.tofile(path)

    rgb = read_image_rgb(path)

    assert rgb.shape == (8, 6, 3)
    assert rgb[0, 0].tolist() == [0, 0, 255]


def test_unreadable_file_raises(tmp_path):
    path = tmp_path / "broken.jpg"
    path.write_bytes(b"not an image")
    with pytest.raises(ValueError):
        read_image_rgb(path)
