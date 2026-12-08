"""Evaluation reports: one JSON file per run under data/reports/ (docs/QUALITY.md)."""

import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

from tsl_core import config


def code_version() -> dict[str, object]:
    """Commit the run used and whether the working tree had uncommitted changes, so a number can be traced."""

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=config.PROJECT_ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()

    try:
        commit, changes = git("rev-parse", "--short", "HEAD"), git("status", "--porcelain")
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "uncommitted_changes": None}
    return {"commit": commit, "uncommitted_changes": bool(changes)}


def write_report(name: str, report: dict[str, Any], reports_dir: Path = config.REPORTS_DIR) -> Path:
    """Write `<name>_<YYYY-MM-DD_HHMM>.json` with the run time and code version added in front."""
    created = datetime.now()
    reports_dir.mkdir(parents=True, exist_ok=True)
    path = reports_dir / f"{name}_{created:%Y-%m-%d_%H%M}.json"
    content = {"report": name, "created": created.isoformat(timespec="seconds"), "code": code_version(), **report}
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
