"""Recognizer interface and the reference matcher every zero-training recognizer shares (D-005).

A reference matcher keeps labelled reference sequences and ranks labels by their closest reference under a
sequence distance. Recognizers differ only in their features and distance.
"""

from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass
from typing import Protocol

import numpy as np

from tsl_core.contracts.keypoint_schema import GROUPS, KeypointSequence

_ARMS = list(range(11, 17))  # shoulders, elbows, wrists (pose rows 11-16)
ARMS_AND_HANDS = np.array(_ARMS + list(range(GROUPS["left_hand"].start, GROUPS["right_hand"].stop)))


@dataclass(frozen=True)
class Ranked:
    label: str
    distance: float


class Recognizer(Protocol):
    def predict(self, sequence: KeypointSequence, top: int = 3) -> list[Ranked]: ...


def arms_and_hands(sequence: KeypointSequence) -> np.ndarray:
    """(T, points, 2) x, y of arms and hands; NaN where not detected (z is too noisy to use)."""
    return sequence.keypoints.points[:, ARMS_AND_HANDS, :2]


class ReferenceMatcher:
    """Subclasses give the features and `distances`, the distance from a query to every reference at once."""

    def __init__(
        self,
        references: Sequence[tuple[str, str, KeypointSequence]],
        features: Callable[[KeypointSequence], np.ndarray],
    ) -> None:
        """references: (reference id, phrase label, sequence)."""
        self._features = features
        self._ids = [ref_id for ref_id, _, _ in references]
        self._labels = [label for _, label, _ in references]
        self._reference_features = [features(sequence) for _, _, sequence in references]

    def distances(self, query: np.ndarray) -> np.ndarray:
        raise NotImplementedError

    def predict(self, sequence: KeypointSequence, top: int = 3, exclude: Collection[str] = ()) -> list[Ranked]:
        """Labels ranked by their closest reference; `exclude` holds reference ids out (leave-one-out tests)."""
        distances = self.distances(self._features(sequence))
        best: dict[str, float] = {}
        for ref_id, label, value in zip(self._ids, self._labels, distances, strict=True):
            if ref_id not in exclude:
                best[label] = min(best.get(label, float("inf")), float(value))
        ranked = sorted(best.items(), key=lambda item: item[1])
        return [Ranked(label, value) for label, value in ranked[:top]]
