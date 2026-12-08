import pytest

from tests.test_nearest_neighbour import sequence
from tsl_core.contracts.keypoint_schema import save_sequence
from tsl_core.contracts.lexicon import Phrase
from tsl_core.evaluation.leave_one_out import leave_one_out
from tsl_core.recognition.references import load_references


def phrase(phrase_id: str, *references: str) -> Phrase:
    return Phrase(phrase_id, "نص", None, "GLOSS", "lst", references, "draft")


def test_references_are_the_recordings_each_phrase_lists(tmp_path):
    (tmp_path / "k").mkdir()
    for name, offset in (("a1", 0.0), ("a2", 0.05), ("b1", 1.0)):
        save_sequence(tmp_path / "k" / f"{name}.npz", sequence(20, offset))

    refs = load_references([phrase("a", "k/a1.npz", "k/a2.npz"), phrase("b", "k/b1.npz"), phrase("c")], tmp_path)
    assert [(ref, label) for ref, label, _ in refs] == [("k/a1.npz", "a"), ("k/a2.npz", "a"), ("k/b1.npz", "b")]
    assert refs[2][2].keypoints.points[0, 0, 0] == pytest.approx(1.0)


@pytest.mark.parametrize("method", ["nn", "dtw"])
def test_leave_one_out_queries_only_labels_with_another_take(method):
    samples = [("a1", "a", sequence(20, 0.0)), ("a2", "a", sequence(22, 0.02)), ("b1", "b", sequence(20, 1.0))]

    report = leave_one_out(samples, method)
    assert (report["queries"], report["query_labels"], report["top1"], report["chance_top1"]) == (2, 1, 1.0, 0.5)
    assert [q["uid"] for q in report["results"]] == ["a1", "a2"]
    with pytest.raises(ValueError, match="nothing to query"):
        leave_one_out(samples[1:], method)
