# Phase 7 — Pilot and offline readiness

**Status:** Not started · **Depends on:** Phase 6

## Goal

Run the app with real users in one administrative office and move recognition onto the phone so the signer side
keeps working with a weak connection (architecture stage C).

## Scope

- In: on-device recognizer (TFLite or ONNX Runtime Mobile), cached lexicon assets, pilot in one office, measurement
  of task completion and time, next case selection.
- Out: new platforms.

## Phase rules

- The on-device recognizer must match the server recognizer's accuracy on the same test set before it replaces it.
- Pilot sessions follow consent rules; no recordings kept without consent.

## Tools

ONNX Runtime Mobile or TFLite, Android profiler, the evaluation runner.

## Workflow

1. Export and integrate the recognizer on device; compare accuracy and latency.
2. Offline behaviour: cached assets, clear messages when the server is unreachable.
3. Pilot in one office with Deaf users and clerks; collect results.
4. Choose and plan the next case (candidates: the other DJO LST scenarios of D-017 and the services in
   `../SOURCE_SOCIAL_GOV.md` section 3, see `../DATA_PLAN.md`).

## Deliverables and tracking

- [ ] On-device recognizer with parity report
- [ ] Offline behaviour for the signer side
- [ ] Pilot results (task completion, time, user feedback)
- [ ] Next case selected

## Exit criteria

- On-device recognition matches server accuracy within 1 point.
- Pilot completed with recorded results.
- Docs check done.

## Log
