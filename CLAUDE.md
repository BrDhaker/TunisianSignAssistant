# Tunisian Sign Language Assistant — project instructions

A non-commercial assistant that lets a Deaf signer and a speaking clerk talk in Tunisian administrative offices.
Signer's signing → validated Arabic text for the clerk. Clerk's text or voice → signs shown to the signer
(3D avatar or recorded human signer). The final product is an **Android app**; the translation core is built
and tested first as a simulation on recorded videos.

Start every session by reading this file, `CHANGELOG.md` (latest entries) and the doc of the **current phase**.

## Current status

- Current phase: **Phase 2 — Sign recognition** → [docs/phases/phase-2-sign-recognition.md](docs/phases/phase-2-sign-recognition.md)
- Phase 1 — Core foundation: **Done** 2026-12-08
- Phase 0 — Resource evaluation and setup: **Done** 2026-12-08 (speech criterion waived, moved to Phase 3, D-022)
- Phase list and status: [docs/phases/README.md](docs/phases/README.md)

## Golden rules

1. **No duplication.** One implementation per responsibility. Search before writing; extend or reuse what exists.
   Delete dead code instead of leaving it next to the new version.
2. **Clean, efficient code only.** Typed, small functions, clear names, no speculative abstractions, no unused
   dependencies, no commented-out code, no debug prints left behind. Comments explain *why*, never *what*.
3. **Commits, tags and pull requests never mention Claude, AI or any assistant.** No `Co-Authored-By` or
   "Generated with" lines, no AI wording in subjects or bodies. A commit that touches this file is described as
   "project instructions".
4. **No fake AI.** Never present a placeholder or hardcoded output as recognition, matching or translation.
   Never invent datasets, accuracy numbers or test results. Report real results, including failures.
5. **Only validated signs reach the signer.** A sign, phrase or animation is shown only if a Deaf reviewer or
   interpreter validated it. Anything uncertain asks for confirmation or falls back to text.
6. **Data stays out of git.** Datasets, videos, audio, keypoints and model weights live under `data/` (ignored).
   Signers are pseudonymized. Respect every dataset's license and usage agreement (see `docs/RESOURCES.md`).
7. **Contracts are versioned.** The keypoint schema, the lexicon format and the message protocol in
   `docs/ARCHITECTURE.md` are shared by the core and the Android app. Changing one means a version bump, a
   decision entry and updated docs in the same change.
8. **Downloads need the user's approval** (name, source, size). Accepting a dataset's terms or registering is the
   user's action, never ours. Downloaded files go in their own folder under `data/raw/<source>/` and are treated
   as untrusted.

## Phase workflow (mandatory)

**Feature loop** — for every feature added or updated:
1. Implement it following the golden rules.
2. Add or update its tests; run the **full** test suite, not only the new tests.
3. Tick the item in the phase doc's tracking list and note real results (numbers, failures).
4. Add an entry to `CHANGELOG.md` under `Unreleased`.

**Phase close** — before moving to the next phase:
1. Run the full phase test: all automated tests plus every exit criterion in the phase doc, with real numbers.
2. Docs check: re-read and update `CLAUDE.md`, `docs/ARCHITECTURE.md`, `docs/DECISIONS.md`,
   `docs/RESOURCES.md`, `docs/QUALITY.md` and the phase doc so they match the code and results.
3. Mark the phase **Done** in its doc and in `docs/phases/README.md`, update "Current status" above.
4. Move `Unreleased` entries in `CHANGELOG.md` under a `Phase N — <name>` heading with the date.
5. Only then open the next phase. An exit criterion can be skipped only if the user explicitly waives it; record
   the waiver in the phase doc.

## Documentation map

| Doc | Content |
| --- | --- |
| [docs/PROJECT_OVERVIEW.md](docs/PROJECT_OVERVIEW.md) | Goal, users, workflow, scope |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Every decision with date and reason |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Components, contracts, repository layout, simulation → Android path |
| [docs/RESOURCES.md](docs/RESOURCES.md) | Datasets, models, tools, licenses, evaluation status |
| [docs/QUALITY.md](docs/QUALITY.md) | Quality checks, round-trip test, targets |
| [docs/DATA_PLAN.md](docs/DATA_PLAN.md) | Tunisian recordings: what, how many, consent |
| [docs/ASSETS_ANALYSIS.md](docs/ASSETS_ANALYSIS.md) | DJO LST dataset: inventory, duplicates, label reliability, mapping to the system |
| [docs/ASSETS_ANALYSIS_MINISTERE.md](docs/ASSETS_ANALYSIS_MINISTERE.md) | Ministry LST dataset (7 official videos, second signer): same analysis |
| [docs/SOURCE_SOCIAL_GOV.md](docs/SOURCE_SOCIAL_GOV.md) | social.gov.tn: origin of the ministry videos, official disability-card texts, open data, Deaf associations |
| [docs/REFERENCE_ISHARAT.md](docs/REFERENCE_ISHARAT.md) | Isharat text → sign video widget: observed pipeline, metrics, lessons |
| [docs/phases/](docs/phases/README.md) | One doc per phase: rules, tools, workflow, tracking |
| [CHANGELOG.md](CHANGELOG.md) | Every change, newest first |

## Engineering conventions

- **Python (core):** 3.11, type hints everywhere, `ruff` for format and lint, `pytest` for tests, `pathlib` for
  paths, `logging` instead of `print`, one config module for paths and settings.
- **Kotlin (Android, Phase 6):** Jetpack Compose, MVVM, coroutines, `ktlint`.
- **Interfaces first:** each core module exposes one small interface (see ARCHITECTURE) so implementations can be
  swapped (e.g. DTW matcher → trained model) without touching callers.
- **Reproducible evaluation:** every reported number comes from a script under `core/` with a fixed test split
  and is saved as a report file under `data/reports/`.

## Commands

Run from `core/` in PowerShell, with Python 3.11 and one environment `.venv` (MediaPipe 1.3.0, Tasks API, D-019).

| Task | Command |
| --- | --- |
| Create the environment (once) | `py -3.11 -m venv .venv; .venv\Scripts\python -m pip install -e ".[dev]"` |
| Format | `.venv\Scripts\ruff format .` |
| Lint | `.venv\Scripts\ruff check .` |
| Full test suite | `.venv\Scripts\python -m pytest` |
| Re-extract a dataset's landmarks with Tasks | `.venv\Scripts\python -m tsl_core.keypoints.reextract djo-lst` (~32 min) or `ministere-lst` |
| Leave-one-out recognition run | `.venv\Scripts\python -m tsl_core.evaluation.dry_run djo-lst` or `ministere-lst`, `--method dtw` (default, ~1 min on DJO) or `nn` |
| Reference set and leave-one-out run of one case | `.venv\Scripts\python -m tsl_core.evaluation.case_run disability-card`, `--method dtw` (default) or `nn` (seconds) |
| Cut a dataset's segments into schema v1 files | `.venv\Scripts\python -m tsl_core.datasets.segments djo-lst` or `ministere-lst` (seconds; needs the re-extraction) |
| Speech error rate on the DJO LST announcements | `.venv\Scripts\python -m tsl_core.evaluation.speech_djo_lst` (~2 min; needs a few GB of free memory) |

## Domain rules

- Sign languages have their own grammar: never translate word by word, never claim unvalidated output is correct.
- Tunisian Sign Language first; Arabic (mostly Saudi) data and models are the fallback, chosen per case by data
  availability (D-006).
- Clerk-facing text is Modern Standard Arabic by default, Tunisian Darija optional.
- Test splits are by signer: signers used for testing never appear in training.
