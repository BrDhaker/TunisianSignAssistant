# Quality checks and targets

Every reply passes three checks in order; the project moves to Android only when all targets are met.

## Checks

1. **Automatic motion quality** — jitter, impossible joint angles, missing frames, bone-length drift. Free, instant.
2. **Round-trip recognition** (D-012) — the avatar's output is fed back through sign recognition and must come out as
   the intended reply. Minutes for the whole library.
3. **Deaf reviewer approval and comprehension test** — only for replies that passed checks 1 and 2. Final judge.

## Round-trip test rules

- Run it two ways: **keypoint test** (avatar skeleton projected to schema v1 and fed to the recognizer: checks the
  motion) and **rendered-video test** (full MediaPipe pipeline on the rendered avatar: checks visual clarity).
- The recognizer must cover the clerk's reply vocabulary, not only the signer's requests.
- Use a recognizer trained on different signers or takes than those driving the avatar.
- Never tune the avatar only to pass the recognizer; human review stays mandatory.
- Rendered avatar videos (varied angles, lights, characters) may be used as extra recognizer training data.

## Targets before moving to Android

| Measure | Target |
| --- | --- |
| Phrase recognition on held-out signers | ≥ 90% top-1, ≥ 98% top-3 |
| Speech recognition error rate (WER) on Darija clerk replies | ≤ 20% (Phase 0 proxy on DJO LST announcements: 172.2%, not decisive; measured on clerk replies in Phase 3, D-022) |
| Reply matched to the right pattern | ≥ 95% |
| Round-trip accuracy (avatar output recognized as intended) | ≥ 95% before human review |
| Deaf testers understand the reply (avatar and human scored separately) | ≥ 90% |
| End-to-end time, sign → text → reply → display | ≤ 3 s |

## Reports

Each evaluation run writes one JSON report through `tsl_core.evaluation.report.write_report`:
`data/reports/<evaluation>_<subject>_<YYYY-MM-DD_HHMM>.json` (e.g. `speech_wer_<model>_…`, `dry_run_djo-lst_…`), with the
run time, the git commit and whether the tree had uncommitted changes, the test set, model version and settings,
numbers and per-item failures. (The 2026-12-06 parity report predates the helper and has only the date.) Phase docs link the reports their exit criteria rely on.

Report each number with its type, so a coverage or proxy number is never read as accuracy: **measured** on the
target task, **proxy** (a related test set, e.g. Darija announcements instead of clerk replies), **coverage** (how
much of a lexicon or text has a validated sign), **Deaf-rated** (from Deaf testers).
