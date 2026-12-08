"""Reading video frames for keypoint extraction."""

from collections.abc import Iterator
from pathlib import Path

import cv2
import numpy as np


def frame_count(path: Path) -> int:
    capture = cv2.VideoCapture(str(path))
    try:
        return int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
    finally:
        capture.release()


def video_fps(path: Path) -> float:
    capture = cv2.VideoCapture(str(path))
    try:
        fps = capture.get(cv2.CAP_PROP_FPS)
    finally:
        capture.release()
    if fps <= 0:
        raise RuntimeError(f"{path.name}: no frame rate in the container")
    return float(fps)


def read_frames(
    path: Path, crop: tuple[int, int, int, int] | None = None, start: int = 0, end: int | None = None
) -> Iterator[np.ndarray]:
    """RGB frames [start, end) of a video, cropped to (x0, y0, width, height) or whole when crop is None;
    end=None reads to the last frame."""
    capture = cv2.VideoCapture(str(path))
    if start:
        capture.set(cv2.CAP_PROP_POS_FRAMES, start)
    index = start
    try:
        while end is None or index < end:
            ok, frame = capture.read()
            if not ok:
                if end is None:
                    return
                raise RuntimeError(f"{path.name}: cannot read frame {index} (range {start}-{end})")
            if crop is not None:
                x0, y0, width, height = crop
                frame = frame[y0 : y0 + height, x0 : x0 + width]
            yield cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            index += 1
    finally:
        capture.release()
