import numpy as np

from tsl_core.contracts.keypoint_schema import RawLandmarks
from tsl_core.evaluation.mendeley_tsl import Detection, class_dirs, count_detections


def _part(count: int, present: list[bool]) -> np.ndarray:
    part = np.zeros((len(present), count, 3), dtype=np.float32)
    part[~np.array(present)] = np.nan
    return part


def test_counts_detected_parts():
    raw = RawLandmarks(
        pose=_part(33, [True, True, False, True]),
        face=_part(478, [False, False, False, True]),
        left_hand=_part(21, [True, False, False, True]),
        right_hand=_part(21, [False, True, False, True]),
        image_size=(224, 224),
    )

    detection = count_detections(raw)

    assert detection == Detection(images=4, pose=3, face=1, left_hand=2, right_hand=2, any_hand=3, both_hands=1)
    assert detection.rates()["any_hand"] == 0.75


def test_detections_add_up():
    a = Detection(2, 1, 0, 1, 1, 2, 0)
    assert a + a == Detection(4, 2, 0, 2, 2, 4, 0)


def test_class_dirs_are_category_and_class(tmp_path):
    for name in ("Jours/lundi", "Demandes/demande", "Demandes/3aslema"):
        (tmp_path / name).mkdir(parents=True)

    assert [(c, d.name) for c, d in class_dirs(tmp_path)] == [
        ("Demandes", "3aslema"),
        ("Demandes", "demande"),
        ("Jours", "lundi"),
    ]
