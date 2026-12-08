# Phase 6 — Android app

**Status:** Not started · **Depends on:** Phase 5

## Goal

The working workflow on Android phones: signer and clerk screens using the Phase 5 core unchanged, through
protocol v1 (architecture stage B).

## Scope

- In: Kotlin app with signer and clerk roles (two phones, or a split-screen tablet), on-device keypoint extraction,
  WebSocket client, reply display (avatar and/or human clips per the Phase 5 decision), asset packs, server
  deployment (Docker).
- Out: on-device recognition (Phase 7).

## Phase rules

- MediaPipe model versions and keypoint normalization match the core exactly (Tasks Holistic landmarker,
  `holistic_landmarker.task` with the sha256 recorded in `extraction.json`, D-019); a test compares phone and PC
  keypoints on the same video.
- The app holds no recognition or matching logic; it only captures, sends, confirms and displays.
- Phones send keypoints, never video.

## Tools

Kotlin, Jetpack Compose, CameraX, MediaPipe Tasks, OkHttp WebSocket, Media3 ExoPlayer, Filament / SceneView,
Docker for the server, ktlint.

## Workflow

1. App skeleton, roles, session pairing (QR code).
2. Signer: CameraX → MediaPipe → schema v1 chunks; hold-to-sign button; candidates and confirmation UI.
3. Clerk: Arabic text display, text input, push-to-talk audio.
4. Reply display: clips and/or avatar from cached asset packs.
5. Server deployment and tests on real mid-range Android phones.

## Deliverables and tracking

- [ ] App skeleton with roles and QR pairing
- [ ] On-device keypoints matching the core (parity test)
- [ ] Signer flow: sign, candidates, confirm
- [ ] Clerk flow: read, type, speak
- [ ] Reply display from asset packs
- [ ] Server deployed; tests on real phones

## Tests

Kotlin unit tests, keypoint parity test, end-to-end tests on two real phones, latency measurement.

## Exit criteria

- A full conversation of the first case works on two real phones within the `../QUALITY.md` targets.
- Full test suites (core and Android) and lint pass; docs check done.

## Log
