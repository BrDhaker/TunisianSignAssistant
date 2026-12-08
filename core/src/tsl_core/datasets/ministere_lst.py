"""Ministry LST: 7 official videos, 1 interpreter, 226 segments (docs/ASSETS_ANALYSIS_MINISTERE.md)."""

import csv

from tsl_core import config
from tsl_core.datasets.source import Segment, SourceSet, frame_range

DATASET_DIR = config.MINISTERE_LST_DIR / "dataset" / "LST_Ministere_Dataset"
LABELS = ("tier", "class_id", "label_ar", "section_ar", "independent_sample", "same_footage_as", "duplicate_of")


def sample_label(labels: dict[str, str]) -> str | None:
    """On-screen title class, first occurrences only: phrases have no class and reused footage would leak."""
    if labels["tier"] == "caption_sign" and labels["independent_sample"] == "True":
        return f"caption-{labels['class_id']}"
    return None


def load_segments() -> list[Segment]:
    with (DATASET_DIR / "annotations" / "segments.csv").open(encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    return [
        Segment(
            row["uid"],
            row["video_id"],
            *frame_range(row["uid"], row["sign_start_frame"], row["sign_end_frame"]),
            {key: row[key] for key in LABELS},
        )
        for row in rows
    ]


SOURCE = SourceSet(
    "ministere-lst",
    config.MINISTERE_LST_DIR,
    (
        "m1_ida3_3a2ili",
        "m2_tabanni_tifl",  # same footage as m1, kept because the dataset's segments refer to it
        "m3_ba3th_mawared_rizq",
        "m4_takaffol_osar_hadhina",
        "m5_alat_tanaqqol",
        "m6_tajdid_bitaqa",
        "m7_isnad_bitaqa",
    ),
    (360, 0, 1200, 1080),
    25.0,
    "min-s01",
    load_segments,
    sample_label,
)
