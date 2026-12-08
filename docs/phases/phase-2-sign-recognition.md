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
- [ ] DTW matcher implementing `Recognizer`, with report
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
