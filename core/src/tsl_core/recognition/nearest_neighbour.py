"""Trivial nearest-neighbour baseline (Phase 1 dry run): fixed-length resampling, no time warping, nothing learned."""

from collections.abc import Sequence

import numpy as np

from tsl_core.contracts.keypoint_schema import KeypointSequence
from tsl_core.recognition.matcher import ReferenceMatcher, arms_and_hands

FRAMES = 32


def features(sequence: KeypointSequence) -> np.ndarray:
    """Arms and hands at FRAMES evenly spaced frames."""
    points = arms_and_hands(sequence)
    return points[np.round(np.linspace(0, len(points) - 1, FRAMES)).astype(int)]


def distance(a: np.ndarray, b: np.ndarray) -> float:
    """Mean point distance over the points both sequences have, in shoulder widths; inf when they share none."""
    per_point = np.linalg.norm(a - b, axis=-1)
    shared = ~np.isnan(per_point)
    return float(per_point[shared].mean()) if shared.any() else float("inf")


class NearestNeighbour(ReferenceMatcher):
    def __init__(self, references: Sequence[tuple[str, str, KeypointSequence]]) -> None:
        super().__init__(references, features)

    def distances(self, query: np.ndarray) -> np.ndarray:
        return np.array([distance(query, reference) for reference in self._reference_features])
