# Phase 1 — Core foundation

**Status:** In progress (opened 2026-12-08) · **Depends on:** Phase 0 (Done)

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

MediaPipe, OpenCV, NumPy, pydantic (contracts), pytest.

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
- [ ] Lexicon format v1 and protocol v1 message models, with tests
- [ ] `KeypointExtractor` with normalization and masks, tested on sample videos
- [ ] DJO LST and Ministry LST adapters to schema v1 (per segment, from the Tasks re-extraction)
- [ ] `Lexicon` loader with `validated`-only access; first-case draft catalog
- [ ] Report helper writing to `data/reports/`
- [ ] Dry run on DJO LST with a real (same-signer) accuracy number

## Tests

Unit tests for contracts, normalization, masks, adapters and lexicon filtering; an integration test from a sample
video to a saved `.npz` and back.

## Exit criteria

- Contracts implemented, tested and identical to `ARCHITECTURE.md`.
- A DJO LST video (the dry-run source, D-020) goes through extraction and a baseline match with a measured accuracy in a report.
- Full test suite and lint pass.

## Log
