"""Holistic landmarks with the MediaPipe Tasks API, the API the Android app uses."""

from collections.abc import Iterable, Sequence
from pathlib import Path

import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import HolisticLandmarker, HolisticLandmarkerOptions, RunningMode

from tsl_core.contracts.keypoint_schema import RawLandmarks

MIN_CONFIDENCE = 0.5  # same thresholds as the dataset's original Holistic run, so detection rates compare
_PARTS = (("pose_landmarks", 33), ("face_landmarks", 478), ("left_hand_landmarks", 21), ("right_hand_landmarks", 21))

Frame = tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]


def landmarks_to_array(landmarks: Sequence[object], count: int) -> np.ndarray:
    """(count, 3) array of x, y, z; NaN when the part was not detected."""
    if not landmarks:
        return np.full((count, 3), np.nan, dtype=np.float32)
    return np.array([[lm.x, lm.y, lm.z] for lm in landmarks], dtype=np.float32)


def _options(model_path: Path, mode: RunningMode) -> HolisticLandmarkerOptions:
    return HolisticLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(model_path)),
        running_mode=mode,
        min_face_detection_confidence=MIN_CONFIDENCE,
        min_face_landmarks_confidence=MIN_CONFIDENCE,
        min_pose_detection_confidence=MIN_CONFIDENCE,
        min_pose_landmarks_confidence=MIN_CONFIDENCE,
        min_hand_landmarks_confidence=MIN_CONFIDENCE,
    )


def _to_mp_image(rgb: np.ndarray) -> mp.Image:
    return mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))


def _frame_arrays(result: object) -> Frame:
    pose, face, left, right = (landmarks_to_array(getattr(result, name), count) for name, count in _PARTS)
    return pose, face, left, right


def _stack(frames: list[Frame], size: tuple[int, int]) -> RawLandmarks:
    pose, face, left, right = (np.stack(part) for part in zip(*frames, strict=True))
    return RawLandmarks(pose=pose, face=face, left_hand=left, right_hand=right, image_size=size)


def extract_holistic(frames_rgb: Iterable[np.ndarray], fps: float, model_path: Path) -> RawLandmarks:
    """Run the Tasks Holistic landmarker in video mode over consecutive RGB frames of one size."""
    frames: list[Frame] = []
    size = (0, 0)
    with HolisticLandmarker.create_from_options(_options(model_path, RunningMode.VIDEO)) as landmarker:
        for index, frame in enumerate(frames_rgb):
            size = (frame.shape[1], frame.shape[0])
            frames.append(_frame_arrays(landmarker.detect_for_video(_to_mp_image(frame), round(index * 1000 / fps))))
    return _stack(frames, size)


def extract_holistic_images(images_rgb: Iterable[np.ndarray], model_path: Path) -> RawLandmarks:
    """Run the landmarker in image mode on independent RGB still images of one size (no tracking between them)."""
    frames: list[Frame] = []
    size: tuple[int, int] | None = None
    with HolisticLandmarker.create_from_options(_options(model_path, RunningMode.IMAGE)) as landmarker:
        for image in images_rgb:
            image_size = (image.shape[1], image.shape[0])
            if size not in (None, image_size):
                raise ValueError(f"images must share one size: {size} then {image_size}")
            size = image_size
            frames.append(_frame_arrays(landmarker.detect(_to_mp_image(image))))
    if size is None:
        raise ValueError("no images")
    return _stack(frames, size)
