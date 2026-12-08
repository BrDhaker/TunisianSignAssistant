from pathlib import Path

import numpy as np
import pytest

from tests.test_keypoint_schema import make_raw
from tsl_core import config
from tsl_core.contracts.keypoint_schema import load_sequence
from tsl_core.datasets import DATASETS, Segment, SourceSet, djo_lst, ministere_lst
from tsl_core.datasets import segments as segments_module
from tsl_core.datasets.segments import cut, write_segments
from tsl_core.datasets.source import frame_range


def segment(uid: str, video: str, start: int, end: int) -> Segment:
    return Segment(uid, video, start, end, {"vocab_id": "001"})


def fake_source(items: list[Segment]) -> SourceSet:
    return SourceSet("fake", Path("unused"), ("v1",), (0, 0, 800, 400), 25.0, "fake-s01", lambda: items, lambda _: "x")


def test_cut_keeps_the_end_frame():
    raw = make_raw(10)
    part = cut(raw, segment("a", "v1", 2, 4))
    assert part.pose.shape[0] == 3
    np.testing.assert_array_equal(part.face, raw.face[2:5])


def test_cut_past_the_video_end_raises():
    with pytest.raises(ValueError, match="ends at frame 10"):
        cut(make_raw(10), segment("a", "v1", 5, 10))


@pytest.mark.parametrize(("start", "end"), [("5", "4"), ("-1", "3")])
def test_bad_frame_ranges_are_rejected(start, end):
    with pytest.raises(ValueError, match="bad frame range"):
        frame_range("a", start, end)


def test_write_segments_saves_schema_files(tmp_path, monkeypatch):
    monkeypatch.setattr(segments_module, "load_raw_video", lambda name, video: (make_raw(10), "1.3.0"))
    source = fake_source([segment("a", "v1", 0, 3), segment("b", "v1", 6, 9)])

    rows = write_segments(source, tmp_path)

    assert [row["frames"] for row in rows] == [4, 4]
    sequence = load_sequence(tmp_path / "b.npz")
    assert sequence.metadata.source == "fake:v1[6:10]"
    assert sequence.metadata.signer_id == "fake-s01"
    assert rows[1]["labels"] == {"vocab_id": "001"}


def test_write_segments_rejects_unknown_videos(tmp_path):
    with pytest.raises(ValueError, match="unknown videos"):
        write_segments(fake_source([segment("a", "v9", 0, 1)]), tmp_path)


@pytest.mark.parametrize(
    ("module", "count"),
    [
        pytest.param(djo_lst, 359, marks=pytest.mark.skipif(not config.DJO_LST_DATASET_DIR.exists(), reason="no data")),
        pytest.param(
            ministere_lst, 226, marks=pytest.mark.skipif(not ministere_lst.DATASET_DIR.exists(), reason="no data")
        ),
    ],
)
def test_real_annotations_load(module, count):
    items = module.SOURCE.load_segments()
    assert len(items) == count
    assert {item.video for item in items} <= set(module.SOURCE.videos)
    assert DATASETS[module.SOURCE.name] is module.SOURCE


def test_sample_labels_skip_non_samples():
    assert djo_lst.sample_label({"vocab_id": ""}) is None
    assert djo_lst.sample_label({"vocab_id": "254"}) == "254"
    caption = {"tier": "caption_sign", "class_id": "9", "independent_sample": "True"}
    assert ministere_lst.sample_label(caption) == "caption-9"
    assert ministere_lst.sample_label({**caption, "independent_sample": "False"}) is None
    assert ministere_lst.sample_label({**caption, "tier": "phrase"}) is None
