"""Reading still images for keypoint extraction."""

from pathlib import Path

import cv2
import numpy as np


def read_image_rgb(path: Path) -> np.ndarray:
    """RGB image. The bytes are read first because cv2.imread cannot open non-ASCII paths on Windows."""
    image = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"{path.name}: not a readable image")
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
