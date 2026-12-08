# Phase 2 — Sign recognition (sign → text)

**Status:** In progress (opened 2026-12-08) · **Depends on:** Phase 1 (Done)

## Goal

Recognize which known phrase a signer made, with confidence, and turn it into the validated Arabic sentence (D-004).

## Scope

- In: `Recognizer` implementations, confirmation logic (top-3, pictograms), phrase → text through the lexicon,
  per-case language choice (Tunisian or Arabic fallback, D-006), evaluation on held-out signers.
- Out: continuous free signing, free-form translation.

## Phase rules

- Start with the zero-training matcher (DTW / nearest neighbour against 5–10 reference recordings per phrase).
  Train a small model only if the matcher misses the targets (D-005), and record why.
- Test splits by signer; the 2 held-out signers never appear in references or training.
- Confidence thresholds are tuned on validation data, never on the test set.
- Each case records which language path it uses and why.
- Data today: one signer (DJO LST); 27 entries have 2–7 takes (78 segments, mostly signed moments apart), the first
  case's citizen phrases 254, 255 and 162 among them; every other entry has one take; the Ministry LST adds a second signer only for
  21 on-screen-title classes. A signer-independent number needs the second takes and new signers of `../DATA_PLAN.md`;
  until then any number is reported as same-signer.

## Tools

NumPy (DTW), PyTorch (only if training is needed), ONNX export, the Phase 1 report helper (`evaluation.report`).

Already built in Phase 1 (extend, do not rewrite): the `Recognizer` interface and the nearest-neighbour baseline
(`recognition.nearest_neighbour`), the leave-one-out dry run (`evaluation.dry_run`), schema v1 segments of both
Tunisian datasets (`datasets`), the `Lexicon` with validated-only access. Baseline to beat (same signer): DJO LST
top-1 11.5%, top-3 15.4%; Ministry LST captions top-1 57.1%, top-3 89.3%.

## Workflow

1. Build the reference set for each case from available recordings (Tunisian first, Arabic fallback).
2. Implement and evaluate the DTW matcher.
3. Add the confirmation logic: auto-propose, top-3, pictograms.
4. If targets are missed: train a small keypoint Transformer (optionally pre-trained on KArSL / Isharah / ISLR),
   export to ONNX, compare in the same report.
5. Record the chosen recognizer per case.

## Deliverables and tracking

- [ ] Reference set per case, with language path recorded
- [x] DTW matcher implementing `Recognizer`, with report (`recognition.dtw`): DJO LST top-1 12.8%, top-3 19.2% (baseline 11.5%, 15.4%); Ministry LST top-1 64.3%, top-3 89.3% (baseline 57.1%, 89.3%); same signer. Batched and threaded: 49 ms per query on DJO (was 639 ms; target ≤ 100 ms), 14 ms on Ministry
- [ ] Confirmation logic with tuned thresholds
- [ ] (If needed) small trained model + ONNX export, with comparison report
- [ ] Phrase → validated Arabic text through the lexicon

## Tests

Unit tests for the matcher and thresholds; evaluation reports per case on held-out signers.

## Exit criteria

- ≥ 90% top-1 and ≥ 98% top-3 on held-out signers per supported case, or a documented gap with the user's waiver.
- Recognition ≤ 100 ms per phrase on the PC.
- Full test suite and lint pass; docs check done.

## Log

- 2026-12-08 — Phase opened after the Phase 1 close.
- 2026-12-08 — DTW matcher (`recognition.dtw`) behind the `Recognizer` interface; the shared ranking moved to
  `recognition.matcher` (`ReferenceMatcher`), the baseline keeps only its features and distance; the leave-one-out run
  takes `--method {nn,dtw}`. Reports `data/reports/dry_run_dtw_*_2026-12-08_1123.json`:
  - DJO LST: top-1 12.8% (baseline 11.5%), top-3 19.2% (15.4%), 78 queries; 639 ms per query against 287 references.
  - Ministry LST: top-1 64.3% (57.1%), top-3 89.3% (89.3%), 28 queries; 88 ms per query against 39 references.
  - Exploration on DJO, not used for any choice (it is the only test set): arms only top-1 17.9%, hands relative to
    the wrist 14.1%; the right entry's median rank stays 23–33 of 236 whatever the features.
  - The 9 queries whose takes are all audio-confirmed (037, 151, 218, 258) get 0% top-1. Peak key frames of 037 and
    151 show visibly different hand positions between the two takes, and one 151 take lasts 8.3 s against 3.5 s.
    This suggests the DJO repeated takes and segment boundaries are not reliable enough to measure a matcher (to
    confirm by a reviewer); the matcher cannot be judged on this data. `ruff` clean, `pytest` 83 passed.
- 2026-12-08 — DTW speed-up: all references in one padded batch, frame costs with in-place x/y arithmetic instead
  of `np.linalg.norm` (which took about 150 ms per block), computed in blocks on a thread pool, and the alignment
  filled one anti-diagonal at a time for all references at once. Distances equal the old pairwise version (largest
  difference 6.6e-08; tested). Reports `data/reports/dry_run_dtw_*_2026-12-08_1136.json`: accuracy unchanged
  (DJO 12.8% / 19.2%, Ministry 64.3% / 89.3%); 49 ms per query on DJO against 287 references (was 639 ms), 14 ms on
  Ministry (was 88 ms). Measured on a 22-core PC; the thread pool uses up to 8 workers, so a smaller machine will be
  slower. Separate timing script: median 67.6 ms, max 103.7 ms over the DJO queries. `ruff` clean, `pytest` 84
  passed.
