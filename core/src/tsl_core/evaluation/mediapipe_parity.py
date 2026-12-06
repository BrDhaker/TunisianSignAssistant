"""Parity of MediaPipe Holistic APIs against the DJO LST landmarks (keypoint schema v1).

The dataset's landmarks come from the legacy solution API (0.10.21); Android uses the Tasks API. On a fixed sample of
sign windows from the source videos this script compares, in schema v1 space (shoulder-width units):

- legacy rerun vs dataset: the noise floor of re-running the same API on this machine;
- Tasks vs dataset: the gap the Android app would introduce.

The two APIs need different MediaPipe versions (0.10.21's Tasks Holistic crashes; 1.x no longer has the legacy API),
so the run has two stages, each in its own environment (commands in CLAUDE.md):

1. ``extract-tasks`` (.venv-tasks): Tasks landmarks of the sample windows → data/keypoints/djo-lst/.
2. ``compare`` (.venv): legacy rerun, comparison with the dataset, report → data/reports/.
"""

import argparse
import csv
import json
import logging
from dataclasses import dataclass, field
from datetime import date

import mediapipe as mp
import numpy as np

from tsl_core import config
from tsl_core.contracts.keypoint_schema import GROUPS, SCHEMA_VERSION, RawLandmarks, SchemaKeypoints, to_schema
from tsl_core.keypoints.mediapipe_tasks import MIN_CONFIDENCE, extract_holistic, landmarks_to_array
from tsl_core.keypoints.video import read_frames

logger = logging.getLogger(__name__)

TASKS_LANDMARKS = config.KEYPOINTS_DIR / "djo-lst" / "parity_tasks_landmarks.npz"
PARTS = ("pose", "face", "left_hand", "right_hand")

SEGMENT_STRIDE = 15  # every 15th segment by uid: 24 windows spread over the 3 videos
WARMUP_FRAMES = 30  # tracking warm-up before each window, excluded from the comparison
FPS = 30.0
HAND_GROUPS = ("left_hand", "right_hand")

# Decision rule, fixed before the first run: Tasks is compatible with the dataset if, for every group, the median
# point error is at most 0.05 shoulder widths (about 2 cm) and hand detection agrees on at least 90% of frames.
MAX_MEDIAN_ERROR = 0.05
MIN_HAND_AGREEMENT = 0.90


@dataclass
class Window:
    uid: str
    video: str
    start: int  # first compared frame
    end: int  # one past the last compared frame


@dataclass
class Comparison:
    errors: dict[str, list[np.ndarray]] = field(default_factory=lambda: {g: [] for g in GROUPS})
    agree: dict[str, list[np.ndarray]] = field(default_factory=lambda: {g: [] for g in HAND_GROUPS})
    detected: dict[str, list[np.ndarray]] = field(default_factory=lambda: {g: [] for g in HAND_GROUPS})

    def add(self, reference: SchemaKeypoints, test: SchemaKeypoints) -> None:
        both = reference.mask & test.mask
        distance = np.linalg.norm(reference.points[..., :2] - test.points[..., :2], axis=-1)
        for group, rows in GROUPS.items():
            self.errors[group].append(distance[:, rows][both[:, rows]])
        for group in HAND_GROUPS:
            ref_seen = reference.mask[:, GROUPS[group]].any(axis=1)
            test_seen = test.mask[:, GROUPS[group]].any(axis=1)
            self.agree[group].append(ref_seen == test_seen)
            self.detected[group].append(test_seen)

    def summary(self) -> dict[str, dict[str, float]]:
        result: dict[str, dict[str, float]] = {}
        for group, chunks in self.errors.items():
            values = np.concatenate(chunks)
            result[group] = {
                "median_error": float(np.median(values)),
                "p95_error": float(np.percentile(values, 95)),
                "points_compared": int(values.size),
            }
        for group in HAND_GROUPS:
            result[group]["detection_agreement"] = float(np.concatenate(self.agree[group]).mean())
            result[group]["detection_rate"] = float(np.concatenate(self.detected[group]).mean())
        return result


def compatible(summary: dict[str, dict[str, float]]) -> bool:
    errors_ok = all(stats["median_error"] <= MAX_MEDIAN_ERROR for stats in summary.values())
    hands_ok = all(summary[group]["detection_agreement"] >= MIN_HAND_AGREEMENT for group in HAND_GROUPS)
    return errors_ok and hands_ok


def sample_windows() -> list[Window]:
    path = config.DJO_LST_DATASET_DIR / "annotations" / "segments.csv"
    with path.open(encoding="utf-8-sig") as file:
        rows = sorted(csv.DictReader(file), key=lambda row: row["uid"])
    return [
        Window(row["uid"], row["video"].removesuffix(".mp4"), int(row["sign_start_frame"]), int(row["sign_end_frame"]))
        for row in rows[::SEGMENT_STRIDE]
    ]


def extract_legacy(frames_rgb: list[np.ndarray]) -> RawLandmarks:
    """Legacy solution API with the exact settings of the dataset's holistic_run.py."""
    pose, face, left, right = [], [], [], []
    with mp.solutions.holistic.Holistic(
        static_image_mode=False,
        model_complexity=1,
        smooth_landmarks=True,
        refine_face_landmarks=True,
        min_detection_confidence=MIN_CONFIDENCE,
        min_tracking_confidence=MIN_CONFIDENCE,
    ) as holistic:
        for frame in frames_rgb:
            result = holistic.process(frame)
            pose.append(landmarks_to_array(result.pose_landmarks.landmark if result.pose_landmarks else [], 33))
            face.append(landmarks_to_array(result.face_landmarks.landmark if result.face_landmarks else [], 478))
            left.append(
                landmarks_to_array(result.left_hand_landmarks.landmark if result.left_hand_landmarks else [], 21)
            )
            right.append(
                landmarks_to_array(result.right_hand_landmarks.landmark if result.right_hand_landmarks else [], 21)
            )
    size = (frames_rgb[0].shape[1], frames_rgb[0].shape[0])
    return RawLandmarks(np.stack(pose), np.stack(face), np.stack(left), np.stack(right), size)


def dataset_landmarks(full: dict[str, np.ndarray], start: int, end: int) -> RawLandmarks:
    def part(name: str) -> np.ndarray:
        return full[name][start:end, :, :3].astype(np.float32)

    width, height = (int(v) for v in full["crop"][2:])
    return RawLandmarks(part("pose"), part("face"), part("left_hand"), part("right_hand"), (width, height))


def drop_warmup(raw: RawLandmarks, frames: int) -> RawLandmarks:
    return RawLandmarks(
        raw.pose[frames:], raw.face[frames:], raw.left_hand[frames:], raw.right_hand[frames:], raw.image_size
    )


def load_full_video(video: str) -> dict[str, np.ndarray]:
    path = config.DJO_LST_DATASET_DIR / "landmarks" / "full_videos" / f"holistic_{video}.npz"
    with np.load(path) as data:
        return {key: data[key] for key in (*PARTS, "crop")}


def window_frames(window: Window, crop: np.ndarray) -> tuple[list[np.ndarray], int]:
    """Frames of the window preceded by the tracking warm-up, and the warm-up length."""
    first = max(0, window.start - WARMUP_FRAMES)
    video = config.DJO_LST_DIR / "source" / f"{window.video}.mp4"
    box = (int(crop[0]), int(crop[1]), int(crop[2]), int(crop[3]))
    return list(read_frames(video, box, first, window.end)), window.start - first


def extract_tasks() -> None:
    """Stage 1: Tasks landmarks of every sample window, saved for the compare stage."""
    windows = sample_windows()
    crops = {video: load_full_video(video)["crop"] for video in {w.video for w in windows}}
    arrays: dict[str, np.ndarray] = {"mediapipe_version": np.array(mp.__version__)}
    for number, window in enumerate(windows, start=1):
        frames, warmup = window_frames(window, crops[window.video])
        raw = drop_warmup(extract_holistic(frames, FPS, config.HOLISTIC_TASK_MODEL), warmup)
        for part in PARTS:
            arrays[f"{window.uid}/{part}"] = getattr(raw, part)
        logger.info("tasks %d/%d %s", number, len(windows), window.uid)
    TASKS_LANDMARKS.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(TASKS_LANDMARKS, **arrays)
    logger.info("saved: %s", TASKS_LANDMARKS)


def compare() -> dict[str, object]:
    """Stage 2: legacy rerun and comparison of both APIs with the dataset landmarks."""
    windows = sample_windows()
    legacy, tasks = Comparison(), Comparison()
    full_videos: dict[str, dict[str, np.ndarray]] = {}
    compared_frames = 0
    with np.load(TASKS_LANDMARKS) as saved:
        tasks_version = str(saved["mediapipe_version"])
        for number, window in enumerate(windows, start=1):
            full = full_videos.setdefault(window.video, load_full_video(window.video))
            frames, warmup = window_frames(window, full["crop"])
            size = (int(full["crop"][2]), int(full["crop"][3]))
            reference = to_schema(dataset_landmarks(full, window.start, window.end))
            legacy.add(reference, to_schema(drop_warmup(extract_legacy(frames), warmup)))
            tasks_raw = RawLandmarks(*(saved[f"{window.uid}/{part}"] for part in PARTS), image_size=size)
            tasks.add(reference, to_schema(tasks_raw))
            compared_frames += window.end - window.start
            logger.info("compare %d/%d %s", number, len(windows), window.uid)
    tasks_summary = tasks.summary()
    return {
        "date": date.today().isoformat(),
        "schema_version": SCHEMA_VERSION,
        "legacy_mediapipe_version": mp.__version__,
        "tasks_mediapipe_version": tasks_version,
        "task_model": config.HOLISTIC_TASK_MODEL.name,
        "windows": [window.uid for window in windows],
        "frames_compared": compared_frames,
        "units": "2D point distance in shoulder widths (schema v1 normalization)",
        "rule": {"max_median_error": MAX_MEDIAN_ERROR, "min_hand_agreement": MIN_HAND_AGREEMENT},
        "legacy_rerun_vs_dataset": legacy.summary(),
        "tasks_vs_dataset": tasks_summary,
        "tasks_compatible": compatible(tasks_summary),
    }


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=("extract-tasks", "compare"))
    if parser.parse_args().stage == "extract-tasks":
        extract_tasks()
        return
    report = compare()
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = config.REPORTS_DIR / f"mediapipe_parity_{report['date']}.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    logger.info("report: %s", path)
    logger.info("tasks compatible: %s", report["tasks_compatible"])


if __name__ == "__main__":
    main()
