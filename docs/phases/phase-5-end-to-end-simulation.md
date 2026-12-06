# Phase 5 — End-to-end simulation and validation

**Status:** Not started · **Depends on:** Phases 2, 3, 4

## Goal

The full two-way conversation running on recorded videos through the real server and protocol, measured against
every target in `../QUALITY.md`, and ready to swap the browser windows for phones.

## Scope

- In: FastAPI server with protocol v1, web client pages `/signer`, `/clerk`, `/review`, end-to-end evaluation runner,
  round-trip test, Deaf comprehension sessions, real-speed streaming test with phrase start/stop detection.
- Out: Android code (Phase 6).

## Phase rules

- Clients talk to the core only through protocol v1; no shortcuts the phone could not use.
- Comprehension sessions are run with Deaf testers and an interpreter; results are recorded per reply and per
  display option.
- The avatar vs human decision is recorded in `../DECISIONS.md` with the numbers.

## Tools

FastAPI, WebSocket, the web client, the evaluation runner, the round-trip test.

## Workflow

1. Server sessions and protocol v1.
2. Signer and clerk pages (video upload, candidates, confirmation, text, reply input, reply display).
3. End-to-end runner over the test videos, with latency measurement.
4. Round-trip test (keypoint and rendered-video variants).
5. Comprehension sessions; avatar vs human decision.
6. Streaming test: videos fed frame by frame at camera speed with automatic phrase boundaries.

## Deliverables and tracking

- [ ] Server with protocol v1 and session handling
- [ ] `/signer`, `/clerk`, `/review` pages
- [ ] End-to-end evaluation runner and report
- [ ] Round-trip test report
- [ ] Comprehension session results; display decision recorded
- [ ] Streaming test report

## Tests

Protocol tests, end-to-end tests on recorded conversations, and every evaluation report above.

## Exit criteria

- All targets in `../QUALITY.md` met (or waived by the user, recorded here).
- Streaming results stay within targets.
- Full test suite and lint pass; docs check done.

## Log
