"""Re-extract the DJO LST source videos with the MediaPipe Tasks Holistic landmarker.

The dataset's own landmarks come from the legacy API and do not match Tasks, the API the Android app uses (parity test,
docs/ASSETS_ANALYSIS.md section 5). Each video is processed in video mode from its first frame, with the dataset's crop,
and saved with its raw landmarks so keypoint schema v1 can be re-derived at any time.

Run: python -m tsl_core.keypoints.reextract_djo_lst
"""

import hashlib
import json
import logging
import time
from collections.abc import Iterable, Iterator
from pathlib import Path

import mediapipe as mp
import numpy as np

from tsl_core import config
from tsl_core.keypoints.mediapipe_tasks import extract_holistic
from tsl_core.keypoints.video import frame_count, read_frames

logger = logging.getLogger(__name__)

VIDEOS = ("DJO_1", "DJO_2", "DJO_3")
CROP = (190, 0, 854, 576)  # useful area of the 1280x720 masters, same as the dataset extraction
FPS = 30.0
PROGRESS_EVERY = 3000


def output_dir() -> Path:
    return config.KEYPOINTS_DIR / "djo-lst" / f"tasks-{mp.__version__}"


def with_progress(frames: Iterable[np.ndarray], label: str, total: int) -> Iterator[np.ndarray]:
    for index, frame in enumerate(frames, start=1):
        if index % PROGRESS_EVERY == 0:
            logger.info("%s: %d/%d frames", label, index, total)
        yield frame


def reextract_video(video: str, model_sha256: str) -> dict[str, object]:
    path = config.DJO_LST_DIR / "source" / f"{video}.mp4"
    total = frame_count(path)
    started = time.perf_counter()
    raw = extract_holistic(with_progress(read_frames(path, CROP), video, total), FPS, config.HOLISTIC_TASK_MODEL)
    seconds = time.perf_counter() - started
    frames = raw.pose.shape[0]
    np.savez_compressed(
        output_dir() / f"holistic_{video}.npz",
        pose=raw.pose,
        face=raw.face,
        left_hand=raw.left_hand,
        right_hand=raw.right_hand,
        frame_index=np.arange(frames),
        crop=np.array(CROP),
        fps=np.array(FPS),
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
    output_dir().mkdir(parents=True, exist_ok=True)
    model_sha256 = hashlib.sha256(config.HOLISTIC_TASK_MODEL.read_bytes()).hexdigest()
    summary = {
        "mediapipe_version": mp.__version__,
        "model": config.HOLISTIC_TASK_MODEL.name,
        "model_sha256": model_sha256,
        "crop": CROP,
        "videos": {video: reextract_video(video, model_sha256) for video in VIDEOS},
    }
    (output_dir() / "extraction.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    logger.info("done: %s", output_dir())


if __name__ == "__main__":
    main()
