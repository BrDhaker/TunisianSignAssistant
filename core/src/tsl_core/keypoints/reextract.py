"""Re-extract a dataset's source videos with the MediaPipe Tasks Holistic landmarker.

The datasets' own landmarks come from the legacy API and do not match Tasks, the API the Android app uses (parity test,
docs/ASSETS_ANALYSIS.md section 5, D-019). Each video is processed in video mode from its first frame, with the
dataset's crop, and saved with its raw landmarks so keypoint schema v1 can be re-derived at any time.

Run: python -m tsl_core.keypoints.reextract {djo-lst,ministere-lst}
"""

import argparse
import hashlib
import json
import logging
import time
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

import mediapipe as mp
import numpy as np

from tsl_core import config
from tsl_core.keypoints.mediapipe_tasks import extract_holistic
from tsl_core.keypoints.video import frame_count, read_frames

logger = logging.getLogger(__name__)

PROGRESS_EVERY = 3000


@dataclass(frozen=True)
class SourceSet:
    root: Path  # holds source/<video>.mp4
    videos: tuple[str, ...]
    crop: tuple[int, int, int, int]  # useful area of the masters, same as the dataset's own extraction
    fps: float


SOURCES = {
    "djo-lst": SourceSet(config.DJO_LST_DIR, ("DJO_1", "DJO_2", "DJO_3"), (190, 0, 854, 576), 30.0),
    "ministere-lst": SourceSet(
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
    ),
}


def output_dir(name: str) -> Path:
    return config.KEYPOINTS_DIR / name / f"tasks-{mp.__version__}"


def with_progress(frames: Iterable[np.ndarray], label: str, total: int) -> Iterator[np.ndarray]:
    for index, frame in enumerate(frames, start=1):
        if index % PROGRESS_EVERY == 0:
            logger.info("%s: %d/%d frames", label, index, total)
        yield frame


def reextract_video(source: SourceSet, video: str, out: Path, model_sha256: str) -> dict[str, object]:
    path = source.root / "source" / f"{video}.mp4"
    total = frame_count(path)
    started = time.perf_counter()
    frames_rgb = with_progress(read_frames(path, source.crop), video, total)
    raw = extract_holistic(frames_rgb, source.fps, config.HOLISTIC_TASK_MODEL)
    seconds = time.perf_counter() - started
    frames = raw.pose.shape[0]
    np.savez_compressed(
        out / f"holistic_{video}.npz",
        pose=raw.pose,
        face=raw.face,
        left_hand=raw.left_hand,
        right_hand=raw.right_hand,
        frame_index=np.arange(frames),
        crop=np.array(source.crop),
        fps=np.array(source.fps),
        mediapipe_version=np.array(mp.__version__),
        model_sha256=np.array(model_sha256),
    )
    detected = {
        part: float((~np.isnan(getattr(raw, part)[:, 0, 0])).mean())
        for part in ("pose", "face", "left_hand", "right_hand")
    }
    logger.info("%s: %d frames in %.0f s (%.1f fps)", video, frames, seconds, frames / seconds)
    return {"frames": frames, "container_frames": total, "seconds": round(seconds, 1), "detection_rate": detected}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dataset", choices=sorted(SOURCES))
    name = parser.parse_args().dataset
    source, out = SOURCES[name], output_dir(name)
    out.mkdir(parents=True, exist_ok=True)
    model_sha256 = hashlib.sha256(config.HOLISTIC_TASK_MODEL.read_bytes()).hexdigest()
    summary = {
        "mediapipe_version": mp.__version__,
        "model": config.HOLISTIC_TASK_MODEL.name,
        "model_sha256": model_sha256,
        "crop": source.crop,
        "fps": source.fps,
        "videos": {video: reextract_video(source, video, out, model_sha256) for video in source.videos},
    }
    (out / "extraction.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    logger.info("done: %s", out)


if __name__ == "__main__":
    main()
