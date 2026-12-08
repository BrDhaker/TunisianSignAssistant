"""Leave-one-out recognition shared by the dataset and case runs.

Every labelled sequence is a reference. Each one whose label has at least one other take is a query, matched against
all references except itself.
"""

import statistics
import time
from collections import Counter
from collections.abc import Sequence

from tsl_core.contracts.keypoint_schema import KeypointSequence
from tsl_core.recognition import dtw, nearest_neighbour
from tsl_core.recognition.matcher import ReferenceMatcher

TOP = 3
METHODS: dict[str, tuple[type[ReferenceMatcher], str]] = {
    "nn": (
        nearest_neighbour.NearestNeighbour,
        f"nearest neighbour, {nearest_neighbour.FRAMES} evenly spaced frames, arms and hands x/y, mean point distance",
    ),
    "dtw": (
        dtw.DtwMatcher,
        f"DTW, arms and hands x/y with gaps interpolated, at most {dtw.MAX_FRAMES} frames, band {dtw.BAND}, "
        "mean point distance per frame pair, normalized by Ta + Tb",
    ),
}


def leave_one_out(samples: Sequence[tuple[str, str, KeypointSequence]], method: str) -> dict[str, object]:
    """samples: (reference id, label, sequence). Returns the report fields; needs at least one label with 2 takes."""
    matcher, description = METHODS[method]
    recognizer = matcher(samples)
    takes = Counter(label for _, label, _ in samples)
    queries, latencies = [], []
    for ref_id, label, sequence in samples:
        if takes[label] < 2:
            continue
        started = time.perf_counter()
        ranked = recognizer.predict(sequence, TOP, exclude={ref_id})
        latencies.append(time.perf_counter() - started)
        labels = [r.label for r in ranked]
        queries.append({"uid": ref_id, "label": label, "top": labels, "distances": [r.distance for r in ranked]})
    if not queries:
        raise ValueError("no label has two takes: nothing to query")
    hits = [q["label"] in q["top"][:1] for q in queries], [q["label"] in q["top"] for q in queries]
    return {
        "method": method,
        "method_detail": description,
        "references": len(samples),
        "labels": len(takes),
        "queries": len(queries),
        "query_labels": sum(1 for count in takes.values() if count >= 2),
        "top1": sum(hits[0]) / len(queries),
        f"top{TOP}": sum(hits[1]) / len(queries),
        "chance_top1": 1 / len(takes),
        "latency_ms_median": round(statistics.median(latencies) * 1000, 2),
        "results": queries,
    }


def summary(report: dict[str, object]) -> str:
    return (
        f"top-1 {100 * report['top1']:.1f}%, top-{TOP} {100 * report[f'top{TOP}']:.1f}% on {report['queries']} "
        f"queries ({report['query_labels']} labels, chance {100 * report['chance_top1']:.1f}%), "
        f"{report['latency_ms_median']:.0f} ms/query"
    )
