# Phase 0 — Resource evaluation and setup

**Status:** In progress

## Goal

Know, with hands-on evidence, which datasets, models and tools from `../RESOURCES.md` are usable, and set up the
repository and Python environment the next phases build on.

## Scope

- In: downloading and testing resources, git repository, Python environment, lint and test tooling.
- Out: building core features (Phase 1).

## Phase rules

- Every download is approved by the user first (name, source, size). Registrations and terms are accepted by the
  user, never by us.
- Each source goes into its own folder `data/raw/<source>/` and is treated as untrusted; scripts that read it live
  in `scripts/`, outside that folder.
- Record license, size, format and a usable/rejected verdict in `RESOURCES.md` for every resource tested.
- Numbers come from real runs; a resource that cannot be tested stays `found` with the reason.

## Tools

Python 3.11, git, MediaPipe, NumPy, faster-whisper / Transformers, ONNX Runtime, pytest, ruff.

## Workflow

1. Set up git, `.gitignore`, the `core/` Python project, ruff and pytest; add the commands to `CLAUDE.md`.
2. Evaluate resources in order of size: small and quick first.
3. For each resource: download (approved) → inspect format → run a minimal test → record verdict in `RESOURCES.md`.
4. Write a short evaluation summary at the end of this doc.

## Deliverables and tracking

- [x] Git repository initialized (branch `main`), `.gitignore` covers `data/` and `.venv/`
- [x] `core/` Python project (Python 3.11.9, `tsl_core` package with `config.py`) with ruff 0.17.6 and pytest; commands in `CLAUDE.md`; ruff clean, 2/2 tests pass
- [x] DJO LST dataset (project asset) analysed: inventory, v1/v2 comparison, duplicates, label reliability, mapping to the system → `../ASSETS_ANALYSIS.md`
- [x] DJO LST dataset reorganized into `data/raw/djo-lst/` (23,396 files, checksums verified); 3.16 GB of duplicates and superseded v1 files sent to the Recycle Bin
- [x] Keypoint schema v1 decided: the dataset's 131-point layout (D-018, `../ARCHITECTURE.md`)
- [x] MediaPipe parity test (legacy 0.10.21 vs Tasks 1.3.0 on DJO LST): Tasks **not compatible** (pose median 0.053, hand agreement 84.1% / 89.9%; rule ≤ 0.05 and ≥ 90%) → `../ASSETS_ANALYSIS.md` section 5
- [ ] Decide: re-extract the DJO LST landmarks with Tasks, and which MediaPipe version the core pins
- [ ] Tunisian Sign Language Dataset (Mendeley, 25 MB): MediaPipe hand detection rate, which signs fit administrative phrases
- [ ] Tunisian Whisper models: word error rate on recorded clerk-style Darija sentences (small int8 vs large-v2)
- [ ] KArSL-502 ONNX model: runs or not, accuracy on a KArSL sample
- [ ] KArSL skeleton data and sample raw videos: format, fit to keypoint schema v1
- [ ] spoken-to-signed-translation: runs with a small test lexicon
- [ ] Isharah (after the user registers): format, pose data, fit to schema v1
- [ ] Google ISLR (only if pre-training is needed; after the user accepts rules)
- [ ] OpenHands: installs and loads a checkpoint, or rejected with reason
- [ ] Evaluation summary written; `RESOURCES.md` statuses updated

## Exit criteria

- Every resource in `RESOURCES.md` is `usable`, `rejected` or explicitly deferred, with evidence.
- A chosen speech-to-text model with a measured error rate.
- A chosen source for the Phase 1 dry run (expected: KArSL).
- Environment set up; `ruff` and `pytest` run clean on the empty core.

## Evaluation summary

To be written at the end of the phase.

## Log

- 2026-12-05 — Phase opened; resources listed in `RESOURCES.md`.
- 2026-12-06 — DJO LST dataset analysed (48,215 files, 5.7 GB; 2.87 GB exact duplicates; 111/258 entries with
  sure or probable labels, 0 human-validated).
- 2026-12-06 — DJO LST dataset moved to `data/raw/djo-lst/` (source videos, merged dataset, preview); `Assets/` leftovers
  sent to the Recycle Bin.
- 2026-12-06 — Scenario coverage of the DJO LST dataset: of 17 candidate dialogues, 5 have a reliable clip on every
  turn (2 clean), 8 more are complete after validating 14 entries, 4 are weaker or blocked; none supports a
  recognition accuracy test yet (one take per citizen phrase). See `../ASSETS_ANALYSIS.md` section 7.
- 2026-12-06 — Keypoint schema v1 set to the 131-point layout (D-018); index lists and normalization in ARCHITECTURE.
- 2026-12-06 — Git repository and `core/` environment set up (Python 3.11.9 installed via winget); `ruff format`,
  `ruff check` clean, `pytest` 2 passed.
- 2026-12-06 — Keypoint schema v1 implemented (`tsl_core.contracts.keypoint_schema`); MediaPipe parity test run on 24
  windows (2,212 frames): Tasks 1.3.0 not compatible with the legacy dataset landmarks; 0.10.21's Tasks Holistic
  crashes, so Tasks runs in `core/.venv-tasks`. `ruff` clean, `pytest` 10 passed.
