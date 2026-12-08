# Phase 1 — Core foundation

**Status:** Done (2026-12-08) · **Depends on:** Phase 0 (Done)

## Goal

The contracts and the keypoint pipeline that every later phase and the Android app rely on, proven by a dry run
on the DJO LST dataset (D-020).

## Scope

- In: `contracts/` (lexicon format v1, protocol v1 message types; keypoint schema v1 exists), the
  `KeypointExtractor` interface, dataset adapters (DJO LST, Ministry LST), lexicon loader and
  the first-case draft catalog, evaluation report helper, dry run.

Already built in Phase 0 (extend, do not rewrite): `contracts.keypoint_schema` (schema v1, `to_schema`, masks),
`keypoints.mediapipe_tasks` (`extract_holistic` for video, `extract_holistic_images` for stills), `keypoints.video`,
`keypoints.image`, `keypoints.reextract` (raw Tasks landmarks of every frame of both Tunisian datasets in
`data/keypoints/<dataset>/tasks-1.3.0/`), `speech.whisper` and `evaluation.text_metrics` (used in Phase 3).
- Out: recognition quality work (Phase 2), server and clients (Phase 5).

## Phase rules

- Contracts are written once, in `core/src/tsl_core/contracts/`, and mirrored in `../ARCHITECTURE.md`.
- Extraction must record the MediaPipe version and never zero-fill missing points (mask instead).
- Adapters convert each dataset into schema v1; no dataset-specific code outside its adapter.
- The dry run uses DJO LST (D-020) and is labelled as what it is: one signer, labels not yet validated, so a
  same-signer pipeline number, never a signer-independent accuracy.
- Lexicon text for the first case uses the official ministry wording where it exists (`../SOURCE_SOCIAL_GOV.md`
  section 2); every entry starts as `draft`.

## Tools

MediaPipe, OpenCV, NumPy, standard-library dataclasses for the contracts (D-023), pytest.

## Workflow

1. Settle the open lexicon fields (`../ARCHITECTURE.md`, lexicon format v1), then define the lexicon and protocol
   contracts and their validation.
2. Wrap `extract_holistic` + `to_schema` as `KeypointExtractor` (video → schema v1 `.npz` with `t` and metadata).
3. Dataset adapters: DJO LST and Ministry LST segments cut from the Tasks re-extraction into schema v1 files.
4. Implement the `Lexicon` loader; write the first-case draft catalog (`assets/lexicon/disability-card/` and
   `common/`) from the DJO LST vocabulary.
5. Dry run on DJO LST (D-020): a trivial nearest-neighbour baseline on the entries with repeated takes, the first
   report; the Ministry LST segments check that the pipeline runs on a second signer.

## Deliverables and tracking

- [x] Keypoint schema v1 in code, with tests (Phase 0)
- [x] Lexicon format v1 and protocol v1 message models, with tests (`contracts.lexicon`, `contracts.protocol`; 32 tests; open fields settled, D-023)
- [x] `KeypointExtractor` with normalization and masks, tested on sample videos (`keypoints.extractor`, schema v1 storage in `contracts.keypoint_schema`; a 30-frame DJO LST clip to `.npz` and back; start-up effect measured, see log)
- [x] DJO LST and Ministry LST adapters to schema v1 (per segment, from the Tasks re-extraction): 359 DJO segments (33,327 frames, median 75) and 226 Ministry segments (31,778 frames, median 116) in `data/keypoints/<dataset>/schema-v1/`
- [x] `Lexicon` loader with `validated`-only access; first-case draft catalog (`tsl_core.lexicon`; `common` 13/10/10 and `disability-card` 4/6/8 phrases/patterns/signs, all `draft`, 0 emittable)
- [x] Report helper writing to `data/reports/` (`evaluation.report`: run time, git commit, uncommitted-changes flag; the speech and Mendeley evaluations use it)
- [x] Dry run on DJO LST with a real (same-signer) accuracy number: **top-1 11.5%, top-3 15.4%** on 78 leave-one-out queries over 27 entries (chance 0.4%); Ministry LST captions top-1 57.1%, top-3 89.3% on 28 queries over 10 classes (chance 4.8%). Reports `data/reports/dry_run_*_2026-12-08_1104.json`

## Tests

Unit tests for contracts, normalization, masks, adapters and lexicon filtering; an integration test from a sample
video to a saved `.npz` and back.

## Exit criteria

- Contracts implemented, tested and identical to `ARCHITECTURE.md`.
- A DJO LST video (the dry-run source, D-020) goes through extraction and a baseline match with a measured accuracy in a report.
- Full test suite and lint pass.

## Phase result

Phase test on 2026-12-08: `ruff format --check` and `ruff check` clean, `pytest` 77 passed.

| Exit criterion | Result |
| --- | --- |
| Contracts implemented, tested and identical to `ARCHITECTURE.md` | Met: keypoint schema v1 with storage, lexicon v1 and protocol v1 (D-023), checked against the ARCHITECTURE tables in the docs check |
| A DJO LST video goes through extraction and a baseline match with a measured accuracy in a report | Met: extraction tested on a DJO clip; dry run top-1 11.5%, top-3 15.4% on 78 same-signer queries (`data/reports/dry_run_djo-lst_2026-12-08_1104.json`) |
| Full test suite and lint pass | Met |

Findings carried forward: video-mode extraction depends on where it starts (references and queries must come from the
same kind of run, recordings start with 1 s of rest pose); the trivial baseline misses every first-case phrase, so
Phase 2's DTW matcher starts from 11.5%; nothing in the lexicon is validated yet.

## Log

- 2026-12-08 — Phase opened after the Phase 0 close.
- 2026-12-08 — Lexicon fields settled (D-023: `direction`, `theme`, `source`, `lemma#sense` sign ids); lexicon v1 and
  protocol v1 contracts written with strict validation and JSON round trips. `ruff` clean, `pytest` 52 passed.
- 2026-12-08 — `KeypointExtractor` (`MediaPipeExtractor`, `build_sequence`) and schema v1 storage (`KeypointSequence`,
  `save_sequence`, `load_sequence`); the reader takes a whole frame when no crop is given. A DJO LST clip goes from
  video to `.npz` and back. Finding: a clip extracted on its own differs from the same frames of the whole-video run
  (seeking is exact; the landmarker's tracking state is not): pose median 0.12–0.37 shoulder widths in the first
  second, 0.03–0.06 after 6 s. The adapters therefore cut segments from the whole-video runs, and matcher references
  and queries must come from the same kind of run. `ruff` clean, `pytest` 58 passed.
- 2026-12-08 — Dataset adapters in `tsl_core.datasets` (dataset details moved out of `keypoints.reextract`); segments
  cut from the whole-video Tasks runs into schema v1: DJO LST 359 segments, Ministry LST 226. Median detection per
  segment: DJO pose 100%, left hand 77.7%, right 75.0%; Ministry 100%, 98.0%, 95.8%; no segment without any hand.
  (The datasets' own figures, 75.6/78.9% and 96.7/94.6%, cover their padded clips, so they are close but not the same
  frames.) `ruff` clean, `pytest` 66 passed.
- 2026-12-08 — `Lexicon` loader (validated-only access, cross-catalog checks) and the first-case draft catalogs from the
  29 DJO LST entries of scenarios 1, 2, 3, 3b, 4, 5: `common` (greetings, communication repair) and `disability-card`
  (request, category change, expired or lost card; documents, place, free, regional committee, expired document).
  Replies 154 and 119 cite the official granting sheet (documents, filing); 133 and 117 are level-2 templates with a
  `place` or `document` slot. All 20 phrase references exist; nothing is emittable until review session 1. `ruff`
  clean, `pytest` 72 passed.
- 2026-12-08 — Report helper (`evaluation.report`) used by every evaluation. Recognizer interface and the nearest-
  neighbour baseline (`recognition.nearest_neighbour`: 32 evenly spaced frames, arms and hands x/y, mean distance over
  shared points, no time warping); each adapter names which segments are samples (`sample_label`).
- 2026-12-08 — Dry run (`evaluation.dry_run`), leave-one-out, same signer, unvalidated labels:
  - DJO LST: 287 labelled references, 236 entries; 78 queries from the 27 entries with 2+ takes. Top-1 11.5% (9),
    top-3 15.4%, chance 0.4%. Hits come from 5 entries (037, 156, 160, 206, 213); the first-case phrases 254, 255 and
    162 get 0 of 8. Missed queries have no fewer detected hands than hits (median 78% vs 64%), so the baseline itself
    (no time alignment, segment boundaries not reviewed) is the main limit, not detection.
  - Ministry LST: 39 independent caption references, 21 classes; 28 queries over 10 classes. Top-1 57.1%, top-3
    89.3%, chance 4.8%: the pipeline also runs on the second signer.
  - Median latency per query: 15.6 ms (DJO, 287 references), 2.0 ms (Ministry, 39). These are pipeline numbers, not recognition accuracy (D-020). `ruff` clean,
    `pytest` 77 passed.
- 2026-12-08 — Phase test passed (ruff clean, 77 tests), docs check done. **Phase 1 closed.**
