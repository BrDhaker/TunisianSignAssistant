# Decisions

Newest at the bottom. A changed decision gets a new entry that names the one it replaces; old entries stay.

| ID | Date | Decision | Reason |
| --- | --- | --- | --- |
| D-001 | 2026-12-05 | Build the translation core first, then the Android app, then integrate | The core is the riskiest part; the app is standard engineering |
| D-002 | 2026-12-05 | Test the whole workflow on recorded videos before any live camera | Repeatable, measurable tests |
| D-003 | 2026-12-05 | Target platform: Android only | Project scope; cheaper devices are common in Tunisia |
| D-004 | 2026-12-05 | Recognition = recognize which known phrase was signed, then show its prepared, validated Arabic text. No free-form video-to-text translation | Works with little data, cannot invent sentences, can ask for confirmation |
| D-005 | 2026-12-05 | Start with a zero-training matcher (nearest neighbour / DTW on keypoints against reference recordings); train small keypoint models only if accuracy is not enough. Reuse ready-made models and data before any training | Expensive training is avoided; small phrase models train in minutes to hours |
| D-006 | 2026-12-05 | Tunisian Sign Language first; Arabic (mostly Saudi) sign data and models as fallback, chosen per case depending on available data, models and recorded Tunisian cases | Best result is Tunisian, but data decides what is achievable |
| D-007 | 2026-12-05 | The project is non-commercial; research-only (non-commercial) datasets and models may be used | Dedicated to helping Deaf people in Tunisia |
| D-008 | 2026-12-05 | Clerk-facing text in Modern Standard Arabic by default, Tunisian Darija optional | Administrative context |
| D-009 | 2026-12-05 | Clerk replies are mapped to a validated reply library: whole replies, templates with slots, sign-by-sign, else text fallback | Accuracy: no invented signs |
| D-010 | 2026-12-05 | The reply is shown by a 3D avatar driven by video-based motion capture **and** by recorded clips of a human signer, tested side by side; Deaf comprehension decides which ships | The avatar is required; the human option is the quality reference |
| D-011 | 2026-12-05 | Motion cleanup is fully automated in code; no manual Blender work. Bad captures are re-recorded, not hand-fixed. A review page is the only manual step | The team does not use Blender |
| D-012 | 2026-12-05 | Avatar output is fed back through sign recognition (round-trip test) as an automatic gate; the Deaf comprehension test stays the final judge | Catches broken signs cheaply without trusting the machine alone |
| D-013 | 2026-12-05 | AI-generated photorealistic signers are not used on the phone; at most a later offline option, checked clip by clip | Cannot run on Android today; finger artifacts |
| D-014 | 2026-12-05 | Cases are chosen from the real recorded Tunisian request videos that can be found; the birth-certificate case is a placeholder | Data availability drives scope |
| D-015 | 2026-12-05 | MediaPipe keypoints are the shared representation between the PC simulation and Android; the phone sends keypoints, not video | Same models on both sides, privacy, bandwidth |
| D-016 | 2026-12-05 | Work is organized in phases with a doc each, a feature test loop, a full phase test and a docs check before the next phase; every change goes in CHANGELOG.md | Traceable, tested progress |
| D-017 | 2026-12-06 | Replaces the birth-certificate placeholder of D-014. First case: **disability card at the social affairs office** (local social promotion unit), from the DJO LST dataset, scenarios 3, 3b, 4 and 5, plus the shared reception (1) and communication-repair (2) scenarios (`ASSETS_ANALYSIS.md` section 7). Other dataset scenarios (refusal, allowance, household interview, health coverage, renewal, home visit) are the next cases | Strongest Tunisian coverage: the only administrative scenario reliable on every turn (3b), and 3 more (3, 4, 5) completed by validating 6 entries: 154, 150, 117, 119, 118, 256 |
| D-018 | 2026-12-06 | Keypoint schema v1 = the DJO LST 131-point layout (pose 25, hands 2 × 21, mouth 40, brows/eyes/face reference 24) instead of the drafted 107 points; derived in code from the full raw Holistic landmarks, which are kept; MediaPipe Tasks parity test before Phase 2 ends | Superset of the 107-point draft with separate mouth and brow/eye groups for facial grammar; the Tunisian training array is usable directly; face points detected in 99.9% of frames, so the extra points add almost no gaps |
