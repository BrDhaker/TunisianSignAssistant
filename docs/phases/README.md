# Phases

Each phase has its own doc with goal, rules, tools, workflow, deliverables, tests, exit criteria and a tracking list.
The workflow that applies to every phase (feature loop, full phase test, docs check) is in `CLAUDE.md`.

| # | Phase | Status | Doc |
| --- | --- | --- | --- |
| 0 | Resource evaluation and setup | In progress | [phase-0-resource-evaluation.md](phase-0-resource-evaluation.md) |
| 1 | Core foundation | Not started | [phase-1-core-foundation.md](phase-1-core-foundation.md) |
| 2 | Sign recognition (sign → text) | Not started | [phase-2-sign-recognition.md](phase-2-sign-recognition.md) |
| 3 | Reply path (text / voice → sign sequence) | Not started | [phase-3-reply-path.md](phase-3-reply-path.md) |
| 4 | Sign display (avatar and human signer) | Not started | [phase-4-sign-display.md](phase-4-sign-display.md) |
| 5 | End-to-end simulation and validation | Not started | [phase-5-end-to-end-simulation.md](phase-5-end-to-end-simulation.md) |
| 6 | Android app | Not started | [phase-6-android-app.md](phase-6-android-app.md) |
| 7 | Pilot and offline readiness | Not started | [phase-7-pilot-offline.md](phase-7-pilot-offline.md) |

**Parallel track — Tunisian data.** Finding and recording Tunisian request videos (`../DATA_PLAN.md`) runs alongside
Phases 0–4. Its progress decides, per case, whether the Tunisian or the Arabic fallback path is used (D-006).

**First case** (used by "the first case" in the phase docs): disability card at the social affairs office, DJO LST
scenarios 1, 2, 3, 3b, 4 and 5 (D-017, `../ASSETS_ANALYSIS.md` section 7). Its review and recording needs are in
`../DATA_PLAN.md`.

Status values: `Not started` · `In progress` · `Done` · `Waived` (with the user's reason).
