"""DJO LST: 3 videos, 1 signer, 359 segments of administrative entries (docs/ASSETS_ANALYSIS.md)."""

import csv
from pathlib import Path

from tsl_core import config
from tsl_core.datasets.source import Segment, SourceSet, frame_range

LABELS = ("vocab_id", "status", "label_quality", "speaker", "is_repeat", "type", "theme")


def load_segments() -> list[Segment]:
    path = config.DJO_LST_DATASET_DIR / "annotations" / "segments.csv"
    with path.open(encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    return [
        Segment(
            row["uid"],
            Path(row["video"]).stem,
            *frame_range(row["uid"], row["sign_start_frame"], row["sign_end_frame"]),
            {key: row[key] for key in LABELS},
        )
        for row in rows
    ]


def sample_label(labels: dict[str, str]) -> str | None:
    """The vocabulary entry; `extra` segments have none."""
    return labels["vocab_id"] or None


SOURCE = SourceSet(
    "djo-lst",
    config.DJO_LST_DIR,
    ("DJO_1", "DJO_2", "DJO_3"),
    (190, 0, 854, 576),
    30.0,
    "djo-s01",
    load_segments,
    sample_label,
)
