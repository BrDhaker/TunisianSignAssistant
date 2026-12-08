"""MediaPipe detection rates on the Mendeley Tunisian Sign Language still images.

The images are 224x224 crops of one signer's upper body (category/class/*.jpg). Holistic runs in image mode, one
image at a time. A part counts as detected when the landmarker returned it. The rates say whether these images can
feed our landmark-based matcher (D-015); they say nothing about the signs themselves.

Run: python -m tsl_core.evaluation.mendeley_tsl
"""

import json
import logging
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import mediapipe as mp
import numpy as np

from tsl_core import config
from tsl_core.contracts.keypoint_schema import RawLandmarks
from tsl_core.keypoints.image import read_image_rgb
from tsl_core.keypoints.mediapipe_tasks import extract_holistic_images

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Detection:
    images: int
    pose: int
    face: int
    left_hand: int
    right_hand: int
    any_hand: int
    both_hands: int

    def __add__(self, other: "Detection") -> "Detection":
        return Detection(*(a + b for a, b in zip(asdict(self).values(), asdict(other).values(), strict=True)))

    def rates(self) -> dict[str, float]:
        return {name: round(count / self.images, 4) for name, count in asdict(self).items() if name != "images"}


def _present(part: np.ndarray) -> np.ndarray:
    return np.isfinite(part[:, 0, 0])


def count_detections(raw: RawLandmarks) -> Detection:
    left, right = _present(raw.left_hand), _present(raw.right_hand)
    return Detection(
        images=len(left),
        pose=int(_present(raw.pose).sum()),
        face=int(_present(raw.face).sum()),
        left_hand=int(left.sum()),
        right_hand=int(right.sum()),
        any_hand=int((left | right).sum()),
        both_hands=int((left & right).sum()),
    )


def class_dirs(root: Path) -> list[tuple[str, Path]]:
    """(category, class directory) pairs, sorted."""
    return [(category.name, cls) for category in sorted(root.iterdir()) for cls in sorted(category.iterdir())]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    classes: dict[str, dict[str, object]] = {}
    categories: dict[str, Detection] = {}
    for category, directory in class_dirs(config.MENDELEY_TSL_IMAGES_DIR):
        images = sorted(directory.glob("*.jpg"))
        detection = count_detections(
            extract_holistic_images((read_image_rgb(path) for path in images), config.HOLISTIC_TASK_MODEL)
        )
        classes[f"{category}/{directory.name}"] = {"images": detection.images, **detection.rates()}
        categories[category] = categories[category] + detection if category in categories else detection
        logger.info("%s/%s: %s", category, directory.name, detection.rates())
    total = sum(categories.values(), start=Detection(0, 0, 0, 0, 0, 0, 0))
    report = {
        "date": date.today().isoformat(),
        "source": "Mendeley Data fbjjgzgv7f v1, Tunisian Sign Language Dataset",
        "extractor": f"MediaPipe {mp.__version__} Tasks HolisticLandmarker, image mode",
        "overall": {"images": total.images, **total.rates()},
        "categories": {name: {"images": d.images, **d.rates()} for name, d in categories.items()},
        "classes": classes,
    }
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = config.REPORTS_DIR / f"mendeley_tsl_detection_{report['date']}.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("overall: %s -> %s", report["overall"], path)


if __name__ == "__main__":
    main()
