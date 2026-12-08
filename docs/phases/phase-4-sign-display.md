# Phase 4 — Sign display (avatar and human signer)

**Status:** Not started · **Depends on:** Phase 3

## Goal

Play any supported sign sequence two ways — a 3D avatar driven by captured motion and recorded human signer clips —
so they can be compared (D-010).

## Scope

- In: motion capture and automatic cleanup (D-011), best-take selection, glTF export, avatar composer with
  blending and facial markers, human clip assembler, review page, automatic motion quality checks.
- Out: Android rendering (Phase 6).

## Phase rules

- No manual animation work. Blender may only run headless as a library from code.
- Bad captures are re-recorded, not hand-fixed: a sign with no take above the quality threshold is flagged.
- Every sign starts and ends in the same neutral pose (clips and motion).
- Only `validated` signs are rendered; review page approvals update lexicon status.
- Ministry LST clips are shown only after written reuse permission (`../SOURCE_SOCIAL_GOV.md` section 6); segments
  with a burned-in title are not used as human clips.

## Tools

SMPLer-X (SMPL-X, academic license), MediaPipe face blendshapes, NumPy / SciPy filters (One-Euro, Savitzky-Golay),
a ready-made rigged character with full finger bones and facial blendshapes, Three.js, FFmpeg for clip joining.

## Workflow

1. Capture pipeline: video → SMPL-X body and hands + face blendshapes. First check whether the existing motion is
   enough for a first avatar: Tasks landmarks of both Tunisian datasets and their avatar JSON (metric 3D pose,
   finger flexion, face); SMPLer-X is added only for what they cannot drive.
2. Automatic cleanup: smoothing, gap filling, bone lengths, joint limits, hand-swap fix, lower-body lock, trimming,
   retargeting, glTF export.
3. Best-take scoring and re-record flags.
4. Avatar composer: sign motions blended over about 150–250 ms, facial markers on top, rendered in Three.js.
5. Human clip assembler with crossfades.
6. Review page: signer video next to avatar, Approve / Reject.

## Deliverables and tracking

- [ ] Capture pipeline producing SMPL-X + face data
- [ ] Automatic cleanup with quality score per take
- [ ] Best-take selection and re-record list
- [ ] glTF export and avatar composer with blending and facial markers
- [ ] Human clip assembler
- [ ] Review page updating lexicon status
- [ ] Automatic motion quality checks (`../QUALITY.md` check 1)

## Tests

Unit tests for each cleanup step and blending; quality-check report over the whole sign library.

## Exit criteria

- Every validated reply of the first case plays in both display options.
- All rendered signs pass the automatic motion quality checks.
- Full test suite and lint pass; docs check done.

## Log
