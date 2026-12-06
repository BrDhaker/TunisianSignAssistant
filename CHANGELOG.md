# Changelog

Every change to the project, newest first. During a phase, entries go under `Unreleased`; when the phase closes they
move under a `Phase N — <name>` heading with the date (see the phase workflow in `CLAUDE.md`).

Entry types: `Added`, `Changed`, `Fixed`, `Removed`, `Docs`, `Decision`.

## Unreleased

### Added
- 2026-12-06 — Keypoint schema v1 in code (`tsl_core.contracts.keypoint_schema`), Tasks Holistic extractor
  (`tsl_core.keypoints.mediapipe_tasks`) and the MediaPipe parity evaluation (`tsl_core.evaluation.mediapipe_parity`)
  with tests; second environment `core/.venv-tasks` (MediaPipe 1.3.0). Result: Tasks not compatible with the DJO LST
  landmarks (pose median error 0.053 shoulder widths, left-hand detection agreement 84.1%).
- 2026-12-06 — Git repository (`main`) and `core/` Python 3.11 project: `tsl_core` package with the paths module
  `config.py`, ruff and pytest configuration, first tests; environment commands in `CLAUDE.md`.

### Changed
- 2026-12-06 — DJO LST dataset reorganized into `data/raw/djo-lst/` (`source/`, one merged `dataset/DJO_LST_Dataset/`
  from the 7 v2 parts + v1 full-video landmarks, `previews/`); 23,396 files moved with verified checksums.

### Removed
- 2026-12-06 — `Assets/` leftovers (24,819 files, 3.16 GB: v1 duplicates and superseded old-label files) sent to the
  Recycle Bin; `Assets/` entry dropped from `.gitignore`.

### Docs
- 2026-12-06 — Scenario coverage (17 candidate dialogues scored turn by turn) in `ASSETS_ANALYSIS.md` section 7;
  validation and recording priorities for the DJO LST dataset in `DATA_PLAN.md`; Phase 0 log.
- 2026-12-06 — `docs/ASSETS_ANALYSIS.md`: analysis of the DJO LST dataset in `Assets/` (inventory, v1 vs v2,
  duplicates, label reliability, proposed layout, mapping to the system); RESOURCES, Phase 0 tracking and the docs
  map updated; `Assets/` added to `.gitignore`.
- 2026-12-05 — Project instructions (`CLAUDE.md`) with golden rules, phase workflow and conventions.
- 2026-12-05 — Project overview, decisions log (D-001 to D-016), architecture with versioned contracts, resources
  survey, quality targets and data plan.
- 2026-12-05 — One doc per phase (Phases 0–7) with rules, tools, workflow, exit criteria and tracking.
- 2026-12-05 — README and `.gitignore`.

### Decision
- 2026-12-06 — Keypoint schema v1 is the 131-point layout of the DJO LST dataset, replacing the 107-point draft
  (D-018); ARCHITECTURE contract, Phase 0 tracking and ASSETS_ANALYSIS updated.
- 2026-12-06 — First case: disability card at the social affairs office from the DJO LST dataset, replacing the
  birth-certificate placeholder (D-017); overview, architecture (shared `common/` lexicon), phases README and data
  plan updated.
- 2026-12-05 — Non-commercial project; Tunisian Sign Language first with Arabic fallback per case; phrase
  recognition with prepared Arabic text; zero-training matcher before any training (D-004 to D-007).
