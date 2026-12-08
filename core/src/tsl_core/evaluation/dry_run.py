"""Leave-one-out recognition on one dataset's schema v1 segments: the Phase 1 dry run (D-020), reused in Phase 2.

Every labelled segment is a reference. Each segment whose label has at least one other take is a query, matched
against all references except itself. Both datasets have one signer and unvalidated labels, and most repeated takes
were signed moments apart, so the result is a same-signer pipeline number, never a signer-independent accuracy.

Run: python -m tsl_core.evaluation.dry_run {djo-lst,ministere-lst} [--method {nn,dtw}]
"""

import argparse
import json
import logging
import statistics
import time
from collections import Counter

from tsl_core.contracts.keypoint_schema import load_sequence
from tsl_core.datasets import DATASETS
from tsl_core.datasets.segments import output_dir
from tsl_core.evaluation.report import write_report
from tsl_core.recognition import dtw, nearest_neighbour
from tsl_core.recognition.matcher import ReferenceMatcher

logger = logging.getLogger(__name__)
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


def run(name: str, method: str) -> dict[str, object]:
    source, folder = DATASETS[name], output_dir(name)
    index = json.loads((folder / "index.json").read_text(encoding="utf-8"))["segments"]
    samples = [(row, label) for row in index if (label := source.sample_label(row["labels"]))]
    sequences = {row["uid"]: load_sequence(folder / row["file"]) for row, _ in samples}
    matcher, description = METHODS[method]
    recognizer = matcher([(row["uid"], label, sequences[row["uid"]]) for row, label in samples])
    takes = Counter(label for _, label in samples)
    queries, latencies = [], []
    for row, label in samples:
        if takes[label] < 2:
            continue
        started = time.perf_counter()
        ranked = recognizer.predict(sequences[row["uid"]], TOP, exclude={row["uid"]})
        latencies.append(time.perf_counter() - started)
        labels = [r.label for r in ranked]
        queries.append({"uid": row["uid"], "label": label, "top": labels, "distances": [r.distance for r in ranked]})
    hits = [q["label"] in q["top"][:1] for q in queries], [q["label"] in q["top"] for q in queries]
    return {
        "dataset": name,
        "signer": f"{source.signer_id} only (same signer in references and queries)",
        "labels_validated": False,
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


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dataset", choices=sorted(DATASETS))
    parser.add_argument("--method", choices=sorted(METHODS), default="dtw")
    args = parser.parse_args()
    report = run(args.dataset, args.method)
    path = write_report(f"dry_run_{args.method}_{args.dataset}", report)
    logger.info(
        "%s %s: top-1 %.1f%%, top-%d %.1f%% on %d queries (%d labels, chance %.1f%%), %.0f ms/query -> %s",
        args.method,
        report["dataset"],
        100 * report["top1"],
        TOP,
        100 * report[f"top{TOP}"],
        report["queries"],
        report["query_labels"],
        100 * report["chance_top1"],
        report["latency_ms_median"],
        path,
    )


if __name__ == "__main__":
    main()
