# Phase 0 — Resource evaluation and setup

**Status:** Done (2026-12-08; speech criterion waived, D-022)

## Goal

Know, with hands-on evidence, which datasets, models and tools from `../RESOURCES.md` are usable, and set up the
repository and Python environment the next phases build on.

## Scope

- In: downloading and testing resources, git repository, Python environment, lint and test tooling.
- Out: building core features (Phase 1).

## Phase rules

- Every download is approved by the user first (name, source, size). Registrations and terms are accepted by the
  user, never by us.
- Each source goes into its own folder `data/raw/<source>/` and is treated as untrusted; code that reads it lives
  outside that folder (in `core/`, or `scripts/` for one-off tools).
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
- [x] DJO LST landmarks re-extracted with Tasks 1.3.0 (58,990 frames, 32 min, frame counts match); core moved to one MediaPipe 1.3.0 environment (D-019)
- [x] Ministry LST dataset (project asset) analysed: inventory, duplicates, label reliability, mapping → `../ASSETS_ANALYSIS_MINISTERE.md`
- [x] Ministry LST dataset reorganized into `data/raw/ministere-lst/` (14,533 files, checksums verified); `DJO_LST_Documentation.md` moved to `data/raw/djo-lst/docs/`
- [x] Ministry LST dataset re-extracted with Tasks 1.3.0 (30,351 frames, frame counts match, detection within 0.7 points of the dataset's)
- [x] social.gov.tn analysed (source of the Ministry LST videos): 7 of 8 signed service videos are m1–m7, kafala video missing; official disability-card texts, open data (CC-BY) and 35 Deaf associations recorded; nothing downloaded → `../SOURCE_SOCIAL_GOV.md`
- [x] Isharat text-to-sign widget analysed as a design reference for the reply path (not a data source) → `../REFERENCE_ISHARAT.md`
- [x] Tunisian Sign Language Dataset (Mendeley, 26 MB): **rejected** for matching (still images, no motion). Holistic image mode on 4,423 images: hand 77.1%, both hands 35.5%, face 42.9%, pose 95.1%; 15 of 57 classes are DJO LST words, 7 more appear in DJO phrases; licence differs between page (CC BY 4.0) and file (CC0) → `RESOURCES.md`, `tsl_core.evaluation.mendeley_tsl`
- [x] ~~Waived~~ (D-022, moved to Phase 3) Tunisian Whisper models: word error rate of small int8 on the DJO LST announcements (proxy test set, `tsl_core.evaluation.speech_djo_lst`; baseline: the dataset's own large-v3-turbo transcripts). Model downloaded (245 MB). Run 2026-12-08: **misses the target**: WER 178.8% on 64 clips (73.5% on the 47 clips without extra speech), 15.6% exact, baseline 208%. Rerun with silence filtering and repeat blocking: WER 172.2%, loops gone, accuracy unchanged. The proxy itself is weak (1–5-word references, extra speech in the recordings), so no model is chosen yet. Large-v2 (TuniSpeech, ~3 GB) only if small misses the target. Clerk-style test set: Phase 3
- [x] Phase 1 dry-run source chosen: DJO LST (D-020)
- [x] KArSL-502 ONNX model: deferred to Phase 2 (D-020)
- [x] KArSL skeleton data and sample raw videos: deferred to Phase 2 (D-020)
- [x] spoken-to-signed-translation: deferred to Phase 3 (D-021)
- [x] ArabSign, Uni-Sign, TuniSpeech large, Tamaththul3D, SMPL-X, ministry open data: verdicts recorded (D-021, `RESOURCES.md`)
- [x] Isharah: deferred to Phase 2 (D-020)
- [x] Google ISLR: deferred to Phase 2 (D-020)
- [x] OpenHands: deferred to Phase 2 (D-020)
- [x] Evaluation summary written; `RESOURCES.md` statuses updated (no `found` or `testing` row left)

## Exit criteria

- Every data, model and tool resource in `RESOURCES.md` is `usable`, `rejected` or explicitly deferred, with evidence
  (`reference` rows are design references and contacts, not evaluated).
- ~~A chosen speech-to-text model with a measured error rate.~~ **Waived by the user on 2026-12-08** (D-022) and
  moved to Phase 3: the proxy measurement exists (WER 172.2%) but no model is chosen; speech is only needed in the
  reply path.
- A chosen source for the Phase 1 dry run: DJO LST (D-020, decided 2026-12-08).
- Environment set up; `ruff` and `pytest` run clean on the empty core.

## Evaluation summary

Phase test on 2026-12-08: `ruff format --check` and `ruff check` clean, `pytest` 20 passed.

| Exit criterion | Result |
| --- | --- |
| Every resource usable, rejected or deferred | Met. Usable: DJO LST, Ministry LST, MediaPipe Tasks 1.3.0. Rejected: Mendeley TSL (still images). Deferred with triggers: KArSL data and ONNX model, Isharah, ArabSign, Google ISLR, OpenHands (Phase 2), Whisper small and TuniSpeech large, spoken-to-signed-translation (Phase 3), SMPL-X (Phase 4), ministry open data (Phase 3 or 7). References: Uni-Sign, Tamaththul3D, Isharat, social.gov.tn, Deaf associations |
| Chosen speech model with measured error rate | **Waived by the user** (D-022), moved to Phase 3. Measured: whisper-small-tunisian-derja int8, WER 172.2% on the DJO LST proxy (64 clips), baseline 208%; the proxy cannot decide between models |
| Phase 1 dry-run source | Met: DJO LST (D-020) |
| Environment, ruff and pytest clean | Met: Python 3.11.9, MediaPipe 1.3.0, one `.venv` |

What Phase 0 established:

- **Tunisian data:** two signers. DJO LST (1 signer, 258 administrative entries, 359 clips, 111 entries with sure or
  probable labels, 0 human-validated) covers 5 of 17 candidate dialogues reliably on every turn and 8 more after
  14 validations; Ministry LST (1 interpreter, 226 segments of continuous signing, 0 transcribed) is reply-side
  material for the disability card. Neither supports a recognition accuracy number yet: one take per citizen phrase.
- **Keypoints:** schema v1 is 131 points (D-018) from the MediaPipe Tasks Holistic landmarker on PC and Android
  (D-019). The legacy dataset landmarks failed the parity test (pose median 0.053, hand agreement 84.1% / 89.9%), so
  both datasets were re-extracted: 58,990 and 30,351 frames, frame counts identical.
- **Speech:** the small Tunisian model misses 20% on the proxy (172.2%; 76.6% on clips with only the entry);
  silence filtering and repeat blocking removed repetition loops but not errors.
- **Open for later phases:** label review and validation (golden rule 5), more signers and second takes, reuse rights
  of the ministry videos, a clerk speech test set.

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
- 2026-12-06 — DJO LST re-extracted with Tasks 1.3.0 into `data/keypoints/djo-lst/tasks-1.3.0/` (frame counts match;
  left hand detected 3.7–11.2 points more often). Core moved to one MediaPipe 1.3.0 environment, parity script removed
  (kept in commit `3541a5b`). `ruff` clean, `pytest` 10 passed.
- 2026-12-07 — Ministry LST dataset analysed (14,533 files, 2.2 GB; 7 videos, 226 segments, 0 transcribed or
  validated; m2 = m1 verified; 39.8 MB structural duplicates; no data shared with DJO LST).
- 2026-12-07 — Ministry LST dataset moved to `data/raw/ministere-lst/` (masters renamed m1–m7, 6 parts merged);
  re-extraction script generalized to both datasets (`tsl_core.keypoints.reextract`).
- 2026-12-07 — Ministry LST re-extracted with Tasks 1.3.0 into `data/keypoints/ministere-lst/tasks-1.3.0/` (47 min,
  slowed by low free memory). `ruff` clean, `pytest` 15 passed.
- 2026-12-07 — social.gov.tn analysed: the Ministry LST videos are the signed videos of its service pages; the official
  sheets become the transcription reference and the clerk-reply wording for the first case. Reply 154 found to omit
  the written request to the minister; 119 confirmed word for word. No licence stated for the videos.
- 2026-12-07 — Whisper small Tunisian model downloaded (245 MB); speech evaluation (`speech.whisper`,
  `evaluation.text_metrics`, `evaluation.speech_djo_lst`) written, 5 text-metric tests pass; the run failed with
  `mkl_malloc` out of memory (1.2 GB free of 31 GB, other programs running). Rerun pending.
- 2026-12-07 — Isharat widget analysed as a reply-path reference (`../REFERENCE_ISHARAT.md`).
- 2026-12-07 — Full docs check after the Ministry dataset and social.gov.tn analyses: stale statements fixed, open
  specifications listed (lexicon fields, dry-run source, first-case scope).
- 2026-12-08 — Dry-run source decided: DJO LST (D-020). KArSL (data and ONNX model), Isharah, Google ISLR and
  OpenHands deferred to Phase 2 with their triggers in `RESOURCES.md`.
- 2026-12-08 — Verdicts for the remaining `found` resources recorded (D-021); Mendeley dataset download approved for
  testing.
- 2026-12-08 — Mendeley dataset downloaded (26.3 MB zip, 4,423 JPEGs, nothing outside its folder) and tested:
  Holistic image mode detects a hand in 77.1% of images (per class 3% to 100%), both hands in 35.5%; the face is
  missing in 57% because most classes are cropped below the chin. Rejected for matching: single frames carry no
  motion. Still-image extraction added to `keypoints.mediapipe_tasks`; the refactored video mode reproduces the stored
  DJO LST landmarks exactly (60 frames, difference 0). `ruff` clean, `pytest` 20 passed.
- 2026-12-08 — Speech test rerun with 7 GB free: whisper-small-tunisian-derja int8 scores WER 178.8%, CER 123.4% on
  the 64 DJO LST announcements (236 s); the dataset's large-v3-turbo transcripts score 208%. On the 47 clips where the
  guide says only the entry: WER 73.5%. Most errors come from speech around the entry and repetition loops; some are
  spelling variants. Target 20% missed; the speech exit criterion stays open.
- 2026-12-08 — Speech decoding now uses silence filtering (VAD) and blocks repeated 3-word sequences; rerun: WER
  172.2%, 14.1% exact, reference found 23.4% (unchanged), max latency 23.0 s → 3.7 s. The remaining errors are
  real: the guide explains entries at length and the model mishears short isolated words. Reports keep the run time
  in their name. `ruff` clean, `pytest` 20 passed.
- 2026-12-08 — Speech exit criterion waived by the user and moved to Phase 3 (D-022). Phase test: ruff clean,
  `pytest` 20 passed; every resource has a final status. Docs check done. **Phase 0 closed.**
