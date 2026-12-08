"""Cut a dataset's annotated segments from its whole-video Tasks runs into schema v1 files.

Segments are cut from the whole-video runs, not extracted as separate clips: MediaPipe's video mode depends on where
it starts (docs/ARCHITECTURE.md, start-up effect), and the whole-video run is what a continuous phone stream gives.

Run: python -m tsl_core.datasets.segments {djo-lst,ministere-lst}
"""

import argparse
import json
import logging
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

from tsl_core import config
from tsl_core.contracts.keypoint_schema import SCHEMA_VERSION, RawLandmarks, save_sequence
from tsl_core.datasets import DATASETS, Segment, SourceSet
from tsl_core.keypoints.extractor import build_sequence
from tsl_core.keypoints.reextract import load_raw_video

logger = logging.getLogger(__name__)


def output_dir(name: str) -> Path:
    return config.KEYPOINTS_DIR / name / f"schema-v{SCHEMA_VERSION}"


def cut(raw: RawLandmarks, segment: Segment) -> RawLandmarks:
    frames = raw.pose.shape[0]
    if segment.end_frame >= frames:
        raise ValueError(f"{segment.uid}: ends at frame {segment.end_frame}, video has {frames}")
    window = slice(segment.start_frame, segment.end_frame + 1)
    return replace(
        raw,
        pose=raw.pose[window],
        face=raw.face[window],
        left_hand=raw.left_hand[window],
        right_hand=raw.right_hand[window],
    )


def write_segments(source: SourceSet, out: Path) -> list[dict[str, object]]:
    """One `<uid>.npz` per segment; returns the index rows."""
    segments = source.load_segments()
    unknown = {segment.video for segment in segments} - set(source.videos)
    if unknown:
        raise ValueError(f"{source.name}: segments refer to unknown videos {sorted(unknown)}")
    rows = []
    for video in source.videos:
        raw, mediapipe_version = load_raw_video(source.name, video)
        for segment in (s for s in segments if s.video == video):
            name = f"{source.name}:{video}[{segment.start_frame}:{segment.end_frame + 1}]"
            sequence = build_sequence(cut(raw, segment), source.fps, name, source.signer_id, mediapipe_version)
            save_sequence(out / f"{segment.uid}.npz", sequence)
            mask = sequence.keypoints.mask
            rows.append(
                {
                    **asdict(segment),
                    "file": f"{segment.uid}.npz",
                    "frames": int(mask.shape[0]),
                    "detected": {
                        "pose": round(float(mask[:, 11].mean()), 3),  # shoulders present = whole frame usable
                        "left_hand": round(float(mask[:, 25].mean()), 3),
                        "right_hand": round(float(mask[:, 46].mean()), 3),
                    },
                }
            )
        logger.info("%s: %d segments", video, sum(1 for s in segments if s.video == video))
    return rows


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dataset", choices=sorted(DATASETS))
    source = DATASETS[parser.parse_args().dataset]
    out = output_dir(source.name)
    out.mkdir(parents=True, exist_ok=True)
    rows = write_segments(source, out)
    index = {"dataset": source.name, "schema_version": SCHEMA_VERSION, "signer_id": source.signer_id, "segments": rows}
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    frames = np.array([row["frames"] for row in rows])
    logger.info("%d segments, %d frames (median %d) -> %s", len(rows), frames.sum(), np.median(frames), out)


if __name__ == "__main__":
    main()
