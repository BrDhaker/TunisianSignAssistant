"""Recognizer interface and the trivial nearest-neighbour baseline (Phase 1 dry run).

The baseline resamples each sequence to a fixed length and compares arms and hands frame by frame. It has no time
warping and nothing learned: it only shows that the pipeline produces a measurable ranking. The DTW matcher (D-005)
replaces it in Phase 2 behind the same interface.
"""

from collections.abc import Collection, Sequence
from dataclasses import dataclass
from typing import Protocol

import numpy as np

from tsl_core.contracts.keypoint_schema import GROUPS, KeypointSequence

FRAMES = 32
_ARMS = list(range(11, 17))  # shoulders, elbows, wrists (pose rows 11-16)
FEATURE_ROWS = np.array(_ARMS + list(range(GROUPS["left_hand"].start, GROUPS["right_hand"].stop)))


@dataclass(frozen=True)
class Ranked:
    label: str
    distance: float


class Recognizer(Protocol):
    def predict(self, sequence: KeypointSequence, top: int = 3) -> list[Ranked]: ...


def features(sequence: KeypointSequence) -> np.ndarray:
    """(FRAMES, points, 2) x, y of arms and hands at evenly spaced frames; NaN where not detected (z is too noisy)."""
    frames = sequence.keypoints.points.shape[0]
    picks = np.round(np.linspace(0, frames - 1, FRAMES)).astype(int)
    return sequence.keypoints.points[picks][:, FEATURE_ROWS, :2]


def distance(a: np.ndarray, b: np.ndarray) -> float:
    """Mean point distance over the points both sequences have, in shoulder widths; inf when they share none."""
    per_point = np.linalg.norm(a - b, axis=-1)
    shared = ~np.isnan(per_point)
    return float(per_point[shared].mean()) if shared.any() else float("inf")


class NearestNeighbour:
    def __init__(self, references: Sequence[tuple[str, str, KeypointSequence]]) -> None:
        """references: (reference id, phrase label, sequence)."""
        self._references = [(ref_id, label, features(sequence)) for ref_id, label, sequence in references]

    def predict(self, sequence: KeypointSequence, top: int = 3, exclude: Collection[str] = ()) -> list[Ranked]:
        """Labels ranked by their closest reference; `exclude` holds reference ids out (leave-one-out tests)."""
        query = features(sequence)
        best: dict[str, float] = {}
        for ref_id, label, reference in self._references:
            if ref_id not in exclude:
                best[label] = min(best.get(label, float("inf")), distance(query, reference))
        ranked = sorted(best.items(), key=lambda item: item[1])
        return [Ranked(label, value) for label, value in ranked[:top]]
