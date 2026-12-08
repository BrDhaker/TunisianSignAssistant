"""Keypoint schema v1: 131 points per frame derived from MediaPipe Holistic landmarks (D-018)."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

SCHEMA_VERSION = "1"

POSE_INDICES = tuple(range(25))
HAND_POINTS = 21
MOUTH_INDICES = (
    61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185,
    78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191,
)  # fmt: skip
BROWS_EYES_INDICES = (
    276, 283, 282, 295, 285, 46, 53, 52, 65, 55, 33, 133, 159, 145, 263, 362, 386, 374, 1, 4, 152, 10, 234, 454,
)  # fmt: skip

GROUPS: dict[str, slice] = {
    "pose": slice(0, 25),
    "left_hand": slice(25, 46),
    "right_hand": slice(46, 67),
    "mouth": slice(67, 107),
    "brows_eyes": slice(107, 131),
}
N_POINTS = 131

_LEFT_SHOULDER, _RIGHT_SHOULDER = 11, 12

FloatArray = NDArray[np.float32]


@dataclass(frozen=True)
class RawLandmarks:
    """Holistic output for T frames in normalized image coordinates; NaN where a part was not detected."""

    pose: FloatArray  # (T, 33, 3)
    face: FloatArray  # (T, 478, 3)
    left_hand: FloatArray  # (T, 21, 3), signer's own left hand
    right_hand: FloatArray  # (T, 21, 3)
    image_size: tuple[int, int]  # (width, height) of the analysed frame


@dataclass(frozen=True)
class SchemaKeypoints:
    points: FloatArray  # (T, 131, 3), NaN where mask is False
    mask: NDArray[np.bool_]  # (T, 131)


def to_schema(raw: RawLandmarks) -> SchemaKeypoints:
    """Select the 131 schema points and normalize them to the shoulders.

    Coordinates are scaled to pixels first so x and y share one unit, then centred on the shoulder midpoint and
    divided by the 2D shoulder width. Frames without both shoulders are fully masked.
    """
    width, height = raw.image_size
    scale = np.array([width, height, width], dtype=np.float32)
    pose = raw.pose[..., :3].astype(np.float32)
    selected = np.concatenate(
        [
            pose[:, POSE_INDICES],
            raw.left_hand[..., :3],
            raw.right_hand[..., :3],
            raw.face[:, MOUTH_INDICES, :3],
            raw.face[:, BROWS_EYES_INDICES, :3],
        ],
        axis=1,
    ).astype(np.float32)
    centre = (pose[:, _LEFT_SHOULDER] + pose[:, _RIGHT_SHOULDER]) / 2
    shoulder_width = np.linalg.norm((pose[:, _LEFT_SHOULDER, :2] - pose[:, _RIGHT_SHOULDER, :2]) * scale[:2], axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        shoulder_width = np.where(shoulder_width > 0, shoulder_width, np.nan)
        points = (selected - centre[:, None, :]) * scale / shoulder_width[:, None, None]
    mask = ~np.isnan(points).any(axis=-1)
    points[~mask] = np.nan
    return SchemaKeypoints(points=points.astype(np.float32), mask=mask)


@dataclass(frozen=True)
class SequenceMetadata:
    source: str  # dataset and range, e.g. "djo-lst:DJO_1[1200:1350]"
    signer_id: str  # pseudonymized
    fps: float
    mediapipe_version: str
    mediapipe_api: str  # e.g. "tasks-holistic"
    schema_version: str = SCHEMA_VERSION


@dataclass(frozen=True)
class KeypointSequence:
    """One stored schema v1 sequence: what extractors write and recognizers read."""

    keypoints: SchemaKeypoints
    t: FloatArray  # (T,) seconds from the first frame
    metadata: SequenceMetadata


def save_sequence(path: Path, sequence: KeypointSequence) -> None:
    """`.npz` with points (NaN where masked), mask, t and the metadata as a JSON string."""
    np.savez_compressed(
        path,
        points=sequence.keypoints.points,
        mask=sequence.keypoints.mask,
        t=sequence.t,
        metadata=np.array(json.dumps(asdict(sequence.metadata))),
    )


def load_sequence(path: Path) -> KeypointSequence:
    with np.load(path, allow_pickle=False) as data:
        points, mask, t = data["points"], data["mask"], data["t"]
        metadata = SequenceMetadata(**json.loads(str(data["metadata"])))
    if metadata.schema_version != SCHEMA_VERSION:
        raise ValueError(f"{path.name}: schema {metadata.schema_version}, expected {SCHEMA_VERSION}")
    frames = len(t)
    if points.shape != (frames, N_POINTS, 3) or mask.shape != (frames, N_POINTS):
        raise ValueError(f"{path.name}: shapes {points.shape}, {mask.shape} do not match {frames} frames")
    return KeypointSequence(
        SchemaKeypoints(points.astype(np.float32), mask.astype(bool)), t.astype(np.float32), metadata
    )
