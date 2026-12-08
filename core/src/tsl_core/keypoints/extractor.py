"""KeypointExtractor: video → schema v1 KeypointSequence (docs/ARCHITECTURE.md)."""

from pathlib import Path
from typing import Protocol

import mediapipe as mp
import numpy as np

from tsl_core import config
from tsl_core.contracts.keypoint_schema import KeypointSequence, RawLandmarks, SequenceMetadata, to_schema
from tsl_core.keypoints.mediapipe_tasks import extract_holistic
from tsl_core.keypoints.video import read_frames, video_fps

MEDIAPIPE_API = "tasks-holistic"


class KeypointExtractor(Protocol):
    def extract(
        self,
        video: Path,
        source: str,
        signer_id: str,
        crop: tuple[int, int, int, int] | None = None,
        start: int = 0,
        end: int | None = None,
    ) -> KeypointSequence: ...


def build_sequence(
    raw: RawLandmarks, fps: float, source: str, signer_id: str, mediapipe_version: str = mp.__version__
) -> KeypointSequence:
    """Schema v1 sequence from raw Holistic landmarks; shared by live extraction and the dataset adapters,
    which cut segments from the stored Tasks re-extraction instead of running MediaPipe again."""
    frames = raw.pose.shape[0]
    metadata = SequenceMetadata(source, signer_id, fps, mediapipe_version, MEDIAPIPE_API)
    t = (np.arange(frames) / fps).astype(np.float32)
    return KeypointSequence(to_schema(raw), t, metadata)


class MediaPipeExtractor:
    """MediaPipe Tasks Holistic in video mode, the same landmarker as the Android app (D-019)."""

    def __init__(self, model_path: Path = config.HOLISTIC_TASK_MODEL) -> None:
        self._model_path = model_path

    def extract(
        self,
        video: Path,
        source: str,
        signer_id: str,
        crop: tuple[int, int, int, int] | None = None,
        start: int = 0,
        end: int | None = None,
    ) -> KeypointSequence:
        fps = video_fps(video)
        raw = extract_holistic(read_frames(video, crop, start, end), fps, self._model_path)
        if raw.pose.shape[0] == 0:
            raise ValueError(f"{video.name}: no frames in range {start}-{end}")
        return build_sequence(raw, fps, source, signer_id)
