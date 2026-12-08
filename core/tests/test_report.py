import json

from tsl_core.evaluation.report import write_report


def test_report_has_name_time_and_code_version(tmp_path):
    path = write_report("dry_run_test", {"top1": 0.5}, reports_dir=tmp_path / "reports")

    content = json.loads(path.read_text(encoding="utf-8"))
    assert path.name.startswith("dry_run_test_") and path.suffix == ".json"
    assert content["report"] == "dry_run_test" and content["top1"] == 0.5
    assert set(content["code"]) == {"commit", "uncommitted_changes"}
    assert content["code"]["commit"]  # the tests run inside the git repository
