# Changelog

Every change to the project, newest first. During a phase, entries go under `Unreleased`; when the phase closes they
move under a `Phase N — <name>` heading with the date (see the phase workflow in `CLAUDE.md`).

Entry types: `Added`, `Changed`, `Fixed`, `Removed`, `Docs`, `Decision`.

## Unreleased

### Added
- 2026-12-08 — Reference set per case (`tsl_core.recognition.references`) and `python -m tsl_core.evaluation.case_run
  <case>`; `Lexicon.phrase` and `Lexicon.message_text` (validated phrases only); leave-one-out loop shared in
  `tsl_core.evaluation.leave_one_out`. disability-card: LST, 17 draft phrases, 20 recordings, one signer; DTW top-1
  0/5, nearest neighbour 1/5 on the only 5 queries possible.
- 2026-12-08 — DTW matcher (`tsl_core.recognition.dtw`) with 6 tests; leave-one-out run takes `--method {nn,dtw}`.
  DJO LST top-1 12.8%, top-3 19.2% (baseline 11.5%, 15.4%); Ministry LST top-1 64.3%, top-3 89.3%; 639 ms per DJO
  query, over the 100 ms target.
- 2026-12-08 — DTW matcher batched over all references and threaded: 49 ms per DJO query (was 639 ms), 14 ms on
  Ministry (was 88 ms), same accuracy; equivalence test against the pairwise version.

### Changed
- 2026-12-08 — Shared reference ranking moved to `tsl_core.recognition.matcher` (`ReferenceMatcher`, `Ranked`,
  `Recognizer`); report names carry the method (`dry_run_<method>_<dataset>_…`).

### Docs
- 2026-12-08 — Phase 2 log: DTW results and the finding that DJO LST repeated takes look unreliable; DATA_PLAN asks
  the review to check repeated takes and segment boundaries.

## Phase 1 — Core foundation (2026-12-08)

### Added
- 2026-12-08 — Lexicon format v1 (`tsl_core.contracts.lexicon`) and message protocol v1
  (`tsl_core.contracts.protocol`) with a strict JSON reader (`contracts._json`): unknown keys rejected, validated
  signs need a reviewer and media, template slots checked, JSON round trips; 32 tests.
- 2026-12-08 — `KeypointExtractor` with `MediaPipeExtractor` and `build_sequence` (`tsl_core.keypoints.extractor`);
  schema v1 storage `KeypointSequence`, `save_sequence`, `load_sequence`; `video_fps` and whole-frame reading; 6 tests
  incl. a DJO LST clip to `.npz` and back. Measured: video-mode extraction depends on where it starts (up to 0.37
  shoulder widths in the first second).
- 2026-12-08 — Dataset adapters (`tsl_core.datasets`: `djo_lst`, `ministere_lst`, `segments`) and the command
  `python -m tsl_core.datasets.segments`; 359 + 226 segments written as schema v1 files; 8 tests.
- 2026-12-08 — `Lexicon` loader (`tsl_core.lexicon`): validated-only access, ids unique across catalogs, template
  signs must exist, no citizen sign in a clerk reply; 6 tests. First-case draft catalogs
  `assets/lexicon/common/catalog.json` and `assets/lexicon/disability-card/catalog.json` (17 phrases, 16 reply
  patterns, 18 signs, all draft).
- 2026-12-08 — Report helper (`tsl_core.evaluation.report`), `Recognizer` interface with the nearest-neighbour
  baseline (`tsl_core.recognition.nearest_neighbour`) and the Phase 1 dry run (`tsl_core.evaluation.dry_run`); 5 tests.
  DJO LST top-1 11.5%, top-3 15.4% on 78 same-signer queries; Ministry LST captions top-1 57.1%, top-3 89.3% on 28.

### Changed
- 2026-12-08 — Speech and Mendeley evaluations write through the report helper; adapters name their recognition
  samples (`sample_label`).
- 2026-12-08 — Dataset videos, crop and frame rate moved from `keypoints.reextract` into the dataset adapters;
  `build_sequence` takes the MediaPipe version recorded with the landmarks.

### Decision
- 2026-12-08 — Lexicon v1 gains `direction`, `theme`, `source` and `lemma#sense` sign ids; contracts use
  standard-library dataclasses instead of pydantic (D-023).

### Docs
- 2026-12-08 — Phase 1 close: phase result in the Phase 1 doc, Phase 2 opened (data today, what is built, baseline
  to beat).
- 2026-12-08 — ARCHITECTURE: schema v1 storage details, extractor signature and the start-up effect; DATA_PLAN: 1 s
  of rest pose at each take's start and end.
- 2026-12-08 — ARCHITECTURE: full lexicon v1 field table and rules, protocol envelope and payload rules; Phase 1
  tools and tracking.

## Phase 0 — Resource evaluation and setup (2026-12-05 to 2026-12-08)

### Added
- 2026-12-08 — First speech error-rate result: whisper-small-tunisian-derja int8 on the DJO LST announcements, WER
  178.8% (73.5% on clips without extra speech), baseline large-v3-turbo 208%; 20% target missed.
- 2026-12-08 — Still-image landmark extraction (`extract_holistic_images`), an image reader that opens non-ASCII
  paths (`tsl_core.keypoints.image`) and the Mendeley detection test (`tsl_core.evaluation.mendeley_tsl`), 5 tests.
  Result on 4,423 images: hand found in 77.1%, both hands 35.5%, face 42.9%; dataset rejected for matching.
- 2026-12-07 — Speech-to-text interface and faster-whisper implementation (`tsl_core.speech.whisper`), Arabic text
  normalization and WER/CER (`tsl_core.evaluation.text_metrics`, 5 tests) and the speech evaluation on the DJO LST
  announcements (`tsl_core.evaluation.speech_djo_lst`); model whisper-small-tunisian-derja-ct2 downloaded. First run
  failed out of memory; no error rate yet.
- 2026-12-07 — Ministry LST landmarks re-extracted with MediaPipe Tasks 1.3.0 (`tsl_core.keypoints.reextract
  ministere-lst`): 30,351 frames into `data/keypoints/ministere-lst/tasks-1.3.0/`.
- 2026-12-06 — DJO LST landmarks re-extracted with MediaPipe Tasks 1.3.0 (`tsl_core.keypoints.reextract_djo_lst`):
  58,990 frames in 32 min, into `data/keypoints/djo-lst/tasks-1.3.0/`.
- 2026-12-06 — Keypoint schema v1 in code (`tsl_core.contracts.keypoint_schema`), Tasks Holistic extractor
  (`tsl_core.keypoints.mediapipe_tasks`) and the MediaPipe parity evaluation (`tsl_core.evaluation.mediapipe_parity`)
  with tests; second environment `core/.venv-tasks` (MediaPipe 1.3.0). Result: Tasks not compatible with the DJO LST
  landmarks (pose median error 0.053 shoulder widths, left-hand detection agreement 84.1%).
- 2026-12-06 — Git repository (`main`) and `core/` Python 3.11 project: `tsl_core` package with the paths module
  `config.py`, ruff and pytest configuration, first tests; environment commands in `CLAUDE.md`.

### Changed
- 2026-12-08 — Speech decoding: silence filtering (VAD) and `no_repeat_ngram_size=3` in a `Decoding` settings
  class written into each report; report names carry the run time. Rerun: WER 172.2% (was 178.8%), loops gone.
- 2026-12-08 — `tsl_core.keypoints.mediapipe_tasks`: video and image modes share one options builder and result
  conversion; video output unchanged (checked against the stored DJO LST landmarks).
- 2026-12-07 — Ministry LST dataset reorganized into `data/raw/ministere-lst/` (`source/` m1–m7, one merged
  `dataset/LST_Ministere_Dataset/`, `previews/`); 14,533 files moved with verified checksums. `DJO_LST_Documentation.md`
  moved to `data/raw/djo-lst/docs/`.
- 2026-12-07 — `tsl_core.keypoints.reextract_djo_lst` generalized to `tsl_core.keypoints.reextract` for both datasets.
- 2026-12-06 — Core uses one environment with MediaPipe 1.3.0 (Tasks API) instead of 0.10.21 + `.venv-tasks`
  (D-019); the extractor loads the model by path again (the Windows path bug is fixed in 1.3.0).
- 2026-12-06 — DJO LST dataset reorganized into `data/raw/djo-lst/` (`source/`, one merged `dataset/DJO_LST_Dataset/`
  from the 7 v2 parts + v1 full-video landmarks, `previews/`); 23,396 files moved with verified checksums.

### Removed
- 2026-12-06 — Two-environment parity script and its tests (kept in commit `3541a5b`; numbers in `ASSETS_ANALYSIS.md`).
- 2026-12-06 — `Assets/` leftovers (24,819 files, 3.16 GB: v1 duplicates and superseded old-label files) sent to the
  Recycle Bin; `Assets/` entry dropped from `.gitignore`.

### Docs
- 2026-12-08 — Phase 0 close: evaluation summary, final resource statuses (DJO LST and Ministry LST `usable`, Whisper
  models deferred to Phase 3), Phase 3 speech workflow, QUALITY speech target and report naming, Phase 1 opened.
- 2026-12-07 — Full docs check: ARCHITECTURE (where interfaces live, what is built, raw re-extraction format, both
  datasets, Tasks in the technology table, open lexicon fields), QUALITY (real report naming, number types, speech
  proxy), phase docs 0–4, 6, 7 (Phase 0 work already done, dry-run source open, Tunisian adapters and draft catalog in
  Phase 1, data limits in Phase 2, official wording and document slots in Phase 3, existing motion and reuse rights in
  Phase 4), RESOURCES (`reference` status, Whisper `testing`), stale lines in both assets analyses, overview, phases
  README; speech command in project instructions.
- 2026-12-07 — `docs/SOURCE_SOCIAL_GOV.md`: analysis of social.gov.tn, the source of the Ministry LST videos (video
  mapping, missing kafala video, official disability-card and other service texts, forms, open data, Deaf associations,
  contacts, findings on replies 154, 119, 124, 159); ASSETS_ANALYSIS, ASSETS_ANALYSIS_MINISTERE, RESOURCES, DATA_PLAN,
  Phase 0 tracking and the docs map updated.
- 2026-12-07 — `docs/REFERENCE_ISHARAT.md`: analysis of the Isharat text-to-sign widget (architecture, API calls and
  response format, lexicon schema, 9 test sentences incl. Tunisian, published metrics, ideas for the reply path);
  listed in `RESOURCES.md`.
- 2026-12-07 — `docs/ASSETS_ANALYSIS_MINISTERE.md`: analysis of the Ministry LST dataset (inventory, labels,
  duplicates, proposed layout, mapping to the system); RESOURCES, Phase 0 tracking and the docs map updated.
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
- 2026-12-08 — Phase 0 speech exit criterion waived by the user and moved to Phase 3; Phase 0 closed without a
  chosen speech model (D-022).
- 2026-12-08 — Verdicts for the remaining resources (D-021): 5 deferred to the phase that needs them, 2 references,
  the Mendeley Tunisian dataset tested now.
- 2026-12-08 — Phase 1 dry-run source: DJO LST; KArSL (data and ONNX model), Isharah, Google ISLR and OpenHands
  deferred to Phase 2 with their triggers (D-020); RESOURCES gains the `deferred` status; Phase 0 and Phase 1 docs
  updated.
- 2026-12-06 — Keypoint schema v1 is the 131-point layout of the DJO LST dataset, replacing the 107-point draft
  (D-018); ARCHITECTURE contract, Phase 0 tracking and ASSETS_ANALYSIS updated.
- 2026-12-06 — First case: disability card at the social affairs office from the DJO LST dataset, replacing the
  birth-certificate placeholder (D-017); overview, architecture (shared `common/` lexicon), phases README and data
  plan updated.
- 2026-12-05 — Non-commercial project; Tunisian Sign Language first with Arabic fallback per case; phrase
  recognition with prepared Arabic text; zero-training matcher before any training (D-004 to D-007).
