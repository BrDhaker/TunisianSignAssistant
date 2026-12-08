"""Leave-one-out recognition on one dataset's schema v1 segments: the Phase 1 dry run (D-020), reused in Phase 2.

Both datasets have one signer and unvalidated labels, and most repeated takes were signed moments apart, so the
result is a same-signer pipeline number, never a signer-independent accuracy.

Run: python -m tsl_core.evaluation.dry_run {djo-lst,ministere-lst} [--method {nn,dtw}]
"""

import argparse
import json
import logging

from tsl_core.contracts.keypoint_schema import load_sequence
from tsl_core.datasets import DATASETS
from tsl_core.datasets.segments import output_dir
from tsl_core.evaluation.leave_one_out import METHODS, leave_one_out, summary
from tsl_core.evaluation.report import write_report

logger = logging.getLogger(__name__)


def run(name: str, method: str) -> dict[str, object]:
    source, folder = DATASETS[name], output_dir(name)
    index = json.loads((folder / "index.json").read_text(encoding="utf-8"))["segments"]
    samples = [
        (row["uid"], label, load_sequence(folder / row["file"]))
        for row in index
        if (label := source.sample_label(row["labels"]))
    ]
    return {
        "dataset": name,
        "signer": f"{source.signer_id} only (same signer in references and queries)",
        "labels_validated": False,
        **leave_one_out(samples, method),
    }


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dataset", choices=sorted(DATASETS))
    parser.add_argument("--method", choices=sorted(METHODS), default="dtw")
    args = parser.parse_args()
    report = run(args.dataset, args.method)
    path = write_report(f"dry_run_{args.method}_{args.dataset}", report)
    logger.info("%s %s: %s -> %s", args.method, args.dataset, summary(report), path)


if __name__ == "__main__":
    main()
