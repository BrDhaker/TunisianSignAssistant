# Phase 1 — Core foundation

**Status:** Not started · **Depends on:** Phase 0

## Goal

The contracts and the keypoint pipeline that every later phase and the Android app rely on, proven by a dry run
on public data.

## Scope

- In: `contracts/` (keypoint schema v1, lexicon format v1, protocol v1 message types), MediaPipe keypoint
  extraction, dataset adapters, lexicon loader, evaluation report helper, dry run on KArSL.
- Out: recognition quality work (Phase 2), server and clients (Phase 5).

## Phase rules

- Contracts are written once, in `core/src/tsl_core/contracts/`, and mirrored in `../ARCHITECTURE.md`.
- Extraction must record the MediaPipe version and never zero-fill missing points (mask instead).
- Adapters convert each dataset into schema v1; no dataset-specific code outside its adapter.
- The dry run is labelled as Arabic (Saudi) data, never as Tunisian.

## Tools

MediaPipe, OpenCV, NumPy, pydantic (contracts), pytest.

## Workflow

1. Define contracts and their validation.
2. Implement `KeypointExtractor` (video → schema v1 `.npz`) with normalization and masks.
3. Write the KArSL adapter (and Isharah if available from Phase 0).
4. Implement the `Lexicon` loader for the catalog format.
5. Dry run: extract a KArSL subset, run a trivial nearest-neighbour baseline, write the first report.

## Deliverables and tracking

- [ ] Keypoint schema v1, lexicon format v1, protocol v1 message models, with tests
- [ ] `KeypointExtractor` with normalization and masks, tested on sample videos
- [ ] KArSL adapter to schema v1
- [ ] `Lexicon` loader with `validated`-only access
- [ ] Report helper writing to `data/reports/`
- [ ] Dry run on a KArSL subset with a real accuracy number

## Tests

Unit tests for contracts, normalization, masks, adapters and lexicon filtering; an integration test from a sample
video to a saved `.npz` and back.

## Exit criteria

- Contracts implemented, tested and identical to `ARCHITECTURE.md`.
- A KArSL video goes through extraction and a baseline match with a measured accuracy in a report.
- Full test suite and lint pass.

## Log
