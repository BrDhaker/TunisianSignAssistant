"""Holistic landmarks with the MediaPipe Tasks API, the API the Android app uses."""

from collections.abc import Iterable, Sequence
from pathlib import Path

import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import HolisticLandmarker, HolisticLandmarkerOptions, RunningMode

from tsl_core.contracts.keypoint_schema import RawLandmarks

MIN_CONFIDENCE = 0.5  # same thresholds as the legacy Holistic run of the DJO LST dataset


def landmarks_to_array(landmarks: Sequence[object], count: int) -> np.ndarray:
    """(count, 3) array of x, y, z; NaN when the part was not detected."""
    if not landmarks:
        return np.full((count, 3), np.nan, dtype=np.float32)
    return np.array([[lm.x, lm.y, lm.z] for lm in landmarks], dtype=np.float32)


def extract_holistic(frames_rgb: Iterable[np.ndarray], fps: float, model_path: Path) -> RawLandmarks:
    """Run the Tasks Holistic landmarker in video mode over consecutive RGB frames of one size."""
    options = HolisticLandmarkerOptions(
        # A buffer, not a path: MediaPipe 0.10.21 on Windows prefixes absolute paths with its own install folder.
        base_options=BaseOptions(model_asset_buffer=model_path.read_bytes()),
        running_mode=RunningMode.VIDEO,
        min_face_detection_confidence=MIN_CONFIDENCE,
        min_face_landmarks_confidence=MIN_CONFIDENCE,
        min_pose_detection_confidence=MIN_CONFIDENCE,
        min_pose_landmarks_confidence=MIN_CONFIDENCE,
        min_hand_landmarks_confidence=MIN_CONFIDENCE,
    )
    pose, face, left, right = [], [], [], []
    size = (0, 0)
    with HolisticLandmarker.create_from_options(options) as landmarker:
        for index, frame in enumerate(frames_rgb):
            size = (frame.shape[1], frame.shape[0])
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(frame))
            result = landmarker.detect_for_video(image, round(index * 1000 / fps))
            pose.append(landmarks_to_array(result.pose_landmarks, 33))
            face.append(landmarks_to_array(result.face_landmarks, 478))
            left.append(landmarks_to_array(result.left_hand_landmarks, 21))
            right.append(landmarks_to_array(result.right_hand_landmarks, 21))
    return RawLandmarks(
        pose=np.stack(pose), face=np.stack(face), left_hand=np.stack(left), right_hand=np.stack(right), image_size=size
    )
