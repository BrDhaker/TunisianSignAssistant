"""DTW matcher (D-005): aligns query and reference in time before comparing them, so signing speed matters less.

Gaps in a point's track are filled by linear interpolation over time first (a hand lost for a few frames is not a
missing sign). After that a point is either present in every frame of a sequence or in none, so the points two
sequences share are fixed per pair; that lets one query be compared with all references in a few array operations
(the latency target is 100 ms per phrase).
"""

import os
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from tsl_core.contracts.keypoint_schema import KeypointSequence
from tsl_core.recognition.matcher import ReferenceMatcher, arms_and_hands

MAX_FRAMES = 40  # longer sequences are subsampled: keeps the cost matrices small
BAND = 0.3  # Sakoe-Chiba window as a share of the longer sequence: a sign is not stretched beyond that
NO_SHARED_POINTS_COST = 1.0  # shoulder widths, for sequence pairs with no point detected in both
_CHUNK = 16  # references per block: bounds memory and spreads the work over the cores
_POOL = ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 1))


def fill_gaps(points: np.ndarray) -> np.ndarray:
    """Interpolate each coordinate's NaN runs over time; edges take the nearest detected value."""
    filled = points.copy()
    flat = filled.reshape(len(filled), -1)
    frames = np.arange(len(flat))
    for column in flat.T:
        known = ~np.isnan(column)
        if known.any() and not known.all():
            column[~known] = np.interp(frames[~known], frames[known], column[known])
    return filled


def features(sequence: KeypointSequence) -> np.ndarray:
    points = fill_gaps(arms_and_hands(sequence))
    if len(points) > MAX_FRAMES:
        points = points[np.round(np.linspace(0, len(points) - 1, MAX_FRAMES)).astype(int)]
    return points.astype(np.float32)


def _block_costs(qx: np.ndarray, qy: np.ndarray, rx: np.ndarray, ry: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Frame costs for one block of references, with in-place arithmetic: allocation dominated the time."""
    x = np.subtract(qx, rx[:, None])
    y = np.subtract(qy, ry[:, None])
    np.multiply(x, x, out=x)
    np.multiply(y, y, out=y)
    np.add(x, y, out=x)
    np.sqrt(x, out=x)
    return np.einsum("rijp,rp->rij", x, weights)


def frame_costs(query: np.ndarray, references: np.ndarray, present: np.ndarray) -> np.ndarray:
    """(R, Tq, Tr) mean distance between frames over the points query and reference both have.

    query: (Tq, P, 2) with NaN for points it lacks; references: (2, R, Tr, P), x then y, padded with anything;
    present: (R, P) points each reference has. Blocks of references run on several cores (NumPy releases the GIL).
    """
    shared = present & ~np.isnan(query[0, :, 0])
    counts = shared.sum(axis=1)
    weights = (shared / np.maximum(counts, 1)[:, None]).astype(np.float32)
    qx, qy = np.nan_to_num(query[..., 0])[None, :, None], np.nan_to_num(query[..., 1])[None, :, None]
    blocks = [slice(start, start + _CHUNK) for start in range(0, references.shape[1], _CHUNK)]
    parts = _POOL.map(lambda b: _block_costs(qx, qy, references[0, b], references[1, b], weights[b]), blocks)
    costs = np.concatenate(list(parts)) if blocks else np.empty((0, len(query), references.shape[2]), np.float32)
    costs[counts == 0] = NO_SHARED_POINTS_COST
    return costs


def dtw_batch(costs: np.ndarray, lengths: np.ndarray, band: float = BAND) -> np.ndarray:
    """Banded DTW of one query against R references, normalized by Tq + Tr so long and short signs compare.

    costs: (R, Tq, Tmax), only the first lengths[r] columns of reference r count. The cells are filled one
    anti-diagonal at a time, for all references together.
    """
    count, rows, width = costs.shape
    lengths = np.asarray(lengths)
    window = np.maximum((band * np.maximum(rows, lengths)).astype(int), np.abs(rows - lengths)) + 1
    i = np.arange(1, rows + 1)[None, :, None]
    j = np.arange(1, width + 1)[None, None, :]
    centre = np.round(i * lengths[:, None, None] / rows)
    allowed = (np.abs(j - centre) <= window[:, None, None]) & (j <= lengths[:, None, None])
    costs = np.where(allowed, costs, np.inf)
    total = np.full((count, rows + 1, width + 1), np.inf)
    total[:, 0, 0] = 0.0
    for diagonal in range(2, rows + width + 1):
        ii = np.arange(max(1, diagonal - width), min(rows, diagonal - 1) + 1)
        jj = diagonal - ii
        previous = np.minimum(np.minimum(total[:, ii - 1, jj], total[:, ii, jj - 1]), total[:, ii - 1, jj - 1])
        total[:, ii, jj] = costs[:, ii - 1, jj - 1] + previous
    return total[np.arange(count), rows, lengths] / (rows + lengths)


def distance(a: np.ndarray, b: np.ndarray) -> float:
    """DTW distance between two feature sequences."""
    costs = frame_costs(a, np.moveaxis(np.nan_to_num(b), -1, 0)[:, None], ~np.isnan(b[0, :, 0])[None])
    return float(dtw_batch(costs, np.array([len(b)]))[0])


class DtwMatcher(ReferenceMatcher):
    def __init__(self, references: Sequence[tuple[str, str, KeypointSequence]]) -> None:
        super().__init__(references, features)
        feats = self._reference_features
        self._lengths = np.array([len(f) for f in feats])
        self._present = np.array([~np.isnan(f[0, :, 0]) for f in feats]).reshape(len(feats), -1)
        self._padded = np.zeros((2, len(feats), max(self._lengths, default=0), feats[0].shape[1]), dtype=np.float32)
        for index, f in enumerate(feats):
            self._padded[:, index, : len(f)] = np.moveaxis(np.nan_to_num(f), -1, 0)

    def distances(self, query: np.ndarray) -> np.ndarray:
        return dtw_batch(frame_costs(query, self._padded, self._present), self._lengths)
