# Assets analysis — DJO LST dataset

Analysis of the delivered `Assets/` folder on 2026-12-06. Every number below comes from reading the files (checksums
of all 48,215 files, CSV/NPZ/JSON contents, `ffprobe`). The cleanup in section 4 was applied the same day: the
dataset now lives in `data/raw/djo-lst/`.

**Result:** `Assets/` holds one real Tunisian Sign Language dataset (one signer, 258 administrative entries) in two
versions. v2 supersedes v1 completely except for one part, and 2.87 GB of the 5.7 GB are duplicates.

## 1. What is there

| Item | Files | Size | Content |
| --- | --- | --- | --- |
| `DJO 1.mp4`, `DJO 2.mp4`, `DJO 3.mp4` | 3 | 389.5 MB | Source videos, 1280×720, 30 fps, H.264 + AAC 48 kHz stereo; 7:46, 8:38, 16:22 (32:46 total) |
| `apercu_entree_021.jpg` | 1 | 0.1 MB | Preview sheet of entry 021 (skeleton on 6 key frames + face, mouth, hand crops) |
| `dataset updated_/` (v2, labels from the guide's voice) | 9,389 + 1 | 2,254 MB | 7 extracted parts + `Correspondance_DJO_LST.md` |
| `Extracted/` (v1, older labels) | 24,821 | 3,140 MB | 10 part folders, of which 4 are copies |

Dataset facts (README, checked against the files):

- **Vocabulary:** 258 entries with gloss, Derja, MSA, French, type, theme, speaker, direction, priority.
    - Types: 104 words, 81 sentences, 73 expressions. Priority: 235 P1, 23 P2.
    - Direction: 26 citizen → recognition, 50 agent → avatar, 182 both.
    - 17 themes; largest: dates and times 35, case steps 30, disability 24, documents 20, identity 19.
- **Signer:** one woman, plain light-blue background, useful area 854×576 inside the 1280×720 frame.
- **Clips:** 359 segments cut from the videos (87 / 81 / 191), 1,099 s of signing in total. Each segment exists as
  7 videos: sign 854×576, context with audio 640×432, face 224², mouth 160², left hand 224², right hand 224²,
  skeleton overlay 640×432. Clips are re-encoded (H.264 CRF 20–23), not stream copies.
- **Key frames:** 9 per segment (k0–k7 + peak) × 6 views = 19,386 JPG.
- **Audio:** 359 WAV (16 kHz) of the guide's spoken announcement before each sign.
- **Landmarks** (MediaPipe Holistic 0.10.21, legacy solution API, `model_complexity=1`, refined face; superseded for
  matching by the Tasks re-extraction, section 5):
    - per segment `.npz`: pose 33 (+ metric `pose_world`), face 478, hands 2×21, 15 finger angles per hand,
      12 face metrics;
    - per segment Kaggle ISLR `.parquet` (543 points per frame per the README; contents not opened, no parquet
      reader installed yet);
    - every frame of the 3 full videos (13,978 / 15,547 / 29,465 frames, float16, v1 only);
    - `training/train_ready_T48.npz`: 359 × 48 frames × 131 points, shoulder-normalized, with mask, label, quality.
- **Avatar:** 359 JSON animations per frame: metric 3D pose, hands, finger flexion, face, mouth contour, brows/eyes.
- **Annotations:** CSV, JSON, JSONL, Parquet, Excel, SRT/VTT, ELAN, COCO; offline review tool `index.html`;
  18 pipeline scripts (segmentation, alignment, Whisper transcription, corrections).

## 2. Label reliability (v2)

| Label quality | Clips | Distinct entries |
| --- | --- | --- |
| `sur_audio` — the guide's voice clearly names the entry | 64 | 56 |
| `probable_ordre` — placed by order between two sure clips | 55 | 55 |
| `a_verifier` — best guess, needs checking | 240 | 135 |
| of which: no identifiable sign (`XXX`, discussion between takes) | 72 | — |
| Human-validated | 0 | 0 |

- Entries with a sure or probable clip: **111 / 258**. With any clip: 237. With none: 22.
- By direction: citizen phrases 8 sure, 5 probable, 13 to check; clerk phrases 8 sure, 3 probable, 36 to check,
  3 without clip.
- 27 entries have 2 or more clips (repeated takes, up to 7).
- Hands detected in 76% (left) / 79% (right) of frames (median per clip); 14 clips under 30% for one hand.
- Whisper large-v3-turbo transcripts of the announcements (in `pipeline/`) are often wrong, which is why 240 clips
  stay "to check".

## 3. v1 vs v2 and duplicates

| Part | v1 → v2 |
| --- | --- |
| 1 Annotations | 28 files updated (segments, vocabulary, Excel, ELAN, subtitles, training array, README, review tool), 9 added (ASR transcripts and labelling scripts) |
| 2a Sign clips | Same 359 videos, 273 renamed to corrected labels; `metadata.jsonl` updated |
| 2b Context clips, 3 Crops, 4 Key frames, 6 Parquet | Identical content, renamed |
| 5 Landmarks + avatar | NPZ identical (renamed); 273 avatar JSON changed only in label fields (`vocab_id`, `gloss`, `derja`, `french`) |
| 7 Full-video landmarks | **Only in v1** — no v2 part (label-independent, still valid) |

Duplicates:

- `Extracted/…2a (1)`, `(2)` and `…2b (1)`, `(2)`: byte-identical copies (≈ 910 MB).
- All other `Extracted/` parts except part 7 (≈ 2.25 GB): 1.96 GB byte-identical to v2 files under new names, the
  rest older versions of the annotations and avatar label fields.
- `Correspondance_DJO_LST.md`: same file at `dataset updated_/` root and inside part 1.
- Inside v2: 479 key frames identical to another frame of the same view (mostly `k0 = k7` and `kN = peak`), and
  16 groups of announcement WAVs shared by consecutive clips (42 clips) — structural, not storage waste.

## 4. Clean layout (applied 2026-12-06)

```
data/raw/djo-lst/                      (ignored by git)
  source/DJO_1.mp4 DJO_2.mp4 DJO_3.mp4   masters, renamed without spaces
  dataset/DJO_LST_Dataset/               ONE merged tree from the 7 v2 parts + v1 part 7
    annotations/ vocabulary/ training/ pipeline/ scripts/ index.html README.md Correspondance_DJO_LST.md
    clips/{sign,context_audio,face,mouth,hand_left,hand_right,overlay}/
    frames/{full,overlay,face,mouth,hand_left,hand_right}/
    audio/announcement/
    landmarks/{npz,parquet_islr,full_videos}/
    avatar/
  previews/apercu_entree_021.jpg
```

- The 7 v2 parts and v1 part 7 were merged into one `DJO_LST_Dataset/` tree (what the dataset README requires for
  `index.html`): 23,396 files moved, every checksum verified, no name collisions.
- The rest of `Assets/` (24,819 files, 3.16 GB: v1 duplicates, the root copy of `Correspondance_DJO_LST.md`, and
  304 superseded v1 files with old labels) was sent to the Windows Recycle Bin. Old labels survive in v2 as
  `old_vocab_id` and in the Correspondance table.

| Category | Content | Kept as |
| --- | --- | --- |
| Masters | 3 source videos | Source of truth for any re-cut or re-extraction |
| Labels and metadata | vocabulary, segments, review queue, Correspondance, ELAN, subtitles | Basis for the lexicon |
| Display media | `clips/sign`, `clips/context_audio`, `audio/announcement` | Human signer option, review |
| Motion and keypoints | `landmarks/*`, `avatar/*`, `training/*` | Recognition and avatar input |
| Derived, regenerable | crops, overlay, key frames, parquet | Review and inspection only |
| Tooling | `scripts/`, `pipeline/`, `index.html` | Third-party reference, not part of `core/` |

## 5. Video handling: keep videos and landmarks, do not cut everything into frames

- Cutting all frames would produce about 59,000 frames per view (58,990 at 30 fps). Our recognizer works on
  keypoints (D-015), and the keypoints for **every frame** already exist in 176 MB (part 7). Frames add gigabytes
  and no capability.
- Keep the 3 masters: clips are lossy re-encodes, so any re-segmentation or re-extraction must start from them.
- Keep the 359 sign clips as display assets (human signer option) and the per-segment landmarks as the working data.
- Extract frames only on demand (thumbnails, review, visual checks); the 9 key frames per clip already cover review.
- The dataset used the legacy solution API, while Android uses **MediaPipe Tasks**: a parity check decided whether
  the masters had to be re-extracted with Tasks (yes, below).

**Parity test, 2026-12-06** (report `data/reports/mediapipe_parity_2026-12-06.json`): 24 sign windows (every 15th
segment), 2,212 frames, each after 30 warm-up frames; 2D error in shoulder widths in schema v1 space. Rule fixed before
the run: median error ≤ 0.05 per group and hand detection agreement ≥ 90%.

| Group | Legacy 0.10.21 rerun vs dataset (median / p95) | Tasks 1.3.0 vs dataset (median / p95) |
| --- | --- | --- |
| Pose | 0.018 / 0.065 | **0.053** / 0.191 |
| Left hand | 0.018 / 0.082, agreement 91.5% | 0.048 / 0.178, agreement **84.1%** |
| Right hand | 0.015 / 0.056, agreement 94.4% | 0.043 / 0.149, agreement **89.9%** |
| Mouth | 0.012 / 0.030 | 0.037 / 0.087 |
| Brows/eyes | 0.013 / 0.034 | 0.043 / 0.114 |

- **Verdict: not compatible.** Tasks fails 3 of the 7 checks (bold), and every group's median error is 2.5–3.3 times
  the noise floor of rerunning the legacy API.
- The pose error is largest on elbows and wrists (pose 13–22: medians 0.07–0.10), the points that matter most for
  signing. Shoulders agree (0.017).
- The noise floor is not zero (hand agreement 91.5%) because the dataset tracked each video from frame 0, while the
  rerun starts 30 frames before each window.
- Consequence: matcher references from the dataset landmarks and Android queries from Tasks would not come from the
  same extractor. The planned remedy is to re-extract the dataset from the 3 masters with Tasks.
- MediaPipe 0.10.21's Tasks Holistic landmarker crashes on the 3rd frame (`packet is empty`); Tasks ran on MediaPipe
  1.3.0, which no longer includes the legacy API. The two-environment parity script is in commit `3541a5b`; it was
  removed when the core moved to MediaPipe 1.3.0 only (D-019).

**Re-extraction with Tasks, 2026-12-06** (`tsl_core.keypoints.reextract djo-lst`, summary in
`data/keypoints/djo-lst/tasks-1.3.0/extraction.json`): the 3 masters, every frame, same crop, video mode from the first
frame, MediaPipe 1.3.0. 350 MB (float32, compressed). 32 min on this PC (27–32 fps).

| Video | Frames (dataset / Tasks) | Left hand detected (dataset / Tasks) | Right hand detected (dataset / Tasks) |
| --- | --- | --- | --- |
| DJO_1 | 13,978 / 13,978 | 75.0% / 78.7% | 84.5% / 82.8% |
| DJO_2 | 15,547 / 15,547 | 59.7% / 70.9% | 79.0% / 79.5% |
| DJO_3 | 29,465 / 29,465 | 68.9% / 76.5% | 82.2% / 80.5% |

- Pose and face are detected on 99.4–100% of frames with both extractors.
- Tasks finds the left hand more often (+3.7 to +11.2 points); the right hand stays within 1.7 points.
- The dataset's original landmarks stay in `data/raw/djo-lst/` as received; they are not used for matching.

## 6. How the assets map to the system

| System part | What the assets give | Gap |
| --- | --- | --- |
| Lexicon (Phase 1) | 258 entries with Derja, MSA, French, gloss, theme and **direction** = signer phrases (citizen), clerk replies (agent), shared | Add `direction` and `theme` to lexicon format v1; nothing is `validated` yet |
| Keypoint schema (Phase 1) | `train_ready_T48` layout: pose 25, hands 2×21, mouth 40, brows/eyes 24 = **131 points** | Adopted as schema v1 (D-018); the layout is reused, the points now come from the Tasks re-extraction (section 5, D-019) |
| Recognition (Phase 2) | Reference recordings for the DTW matcher on 237 entries; 27 entries with repeated takes | One signer only: no held-out-signer test possible; 6–10 more signers needed (DATA_PLAN) |
| Reply display — human (Phase 4) | Real Tunisian signer clips for the clerk vocabulary; the sampled clip starts in a rest pose | Neutral start/end not verified on every clip; labels must be validated first |
| Reply display — avatar (Phase 4) | Per-frame metric 3D pose, finger flexion and face metrics: a ready motion source from MediaPipe | Retargeting to a rigged character still to build; SMPL-X capture may not be needed for a first version |
| Speech-to-text (Phase 3) | 359 WAV of a Tunisian speaker saying the entries, with the expected text: a ready test set for the Tunisian Whisper models | Single speaker; announcement style, not clerk dialogue |
| Quality / review | `index.html` review tool and `apply_corrections.py` | Needs a Deaf reviewer or interpreter to validate the 240 clips to check |

Biggest open item: label validation. Under golden rule 5, no clip or sign from this dataset can reach a signer until
a Deaf reviewer or interpreter validates it.

## 7. Scenario coverage

The dataset defines no scenarios (`part` and `page` only locate entries in the source booklet). The 17 candidate
dialogues below were built on 2026-12-06 from real vocabulary entries; they are proposals until a Deaf reviewer
confirms them. A turn is **reliable** if its best clip is `sur_audio` or `probable_ordre`, **to check** if it only has
`a_verifier` clips, **no clip** otherwise; alternatives (e.g. 002 or 003) count with their best entry. Every clip comes
with its announcement audio, avatar JSON and landmarks, so a turn with a clip has all its media. C = citizen,
A = clerk.

**Reliable on every turn (5):**

| # | Scenario | Turns | Caveat |
| --- | --- | --- | --- |
| 1 | Reception and communication setup | A 002, A 010, C 021, C 022, A 014, A 008, C 005, A 007 | Generic, no administrative task |
| 2 | Communication repair | A 023, C 024, C 026, C 027, C 029, A 030, A 028 | Generic |
| 3b | Disability card, referral | C 254 → A 133 "you must go to …" + A 146 local social promotion unit | Template + slot: the combination needs review |
| 11 | Feeling ill | C 233 → A 085, A 133, A 223 | Reply made of single signs, weak |
| 13 | Complaint, speak to the manager | C 136 → A 014, A 099, A 138 | Reply made of nouns, weak |

**Complete once 1–3 clips are validated (8):**

| # | Scenario | Turns | To validate |
| --- | --- | --- | --- |
| 3 | Disability card, full answer | C 254 → A 154 (documents list), C 038, A 150 | 154, 150 |
| 4 | Change card category | C 257 → A 117, A 098, A 119 | 117, 119 |
| 6 | Refused request, explanation | C 162 → A 122, A 124, C 135 | 122, 124 |
| 8 | Allowance payment | C 215 → A 159, A 195, A 133, A 144 | 159, 195, 144 |
| 10 | Household interview | A 067, C numbers, A 066, C numbers, A 211, C 212 | 211, 212 |
| 12 | Health coverage check | A 231, C 016, A 031, A 217 | 231 |
| 14 | Renewal | C 134 → A 031, A 118, A 101 | 118 |
| 15 | Home visit announcement | A 157, C 018, A 158, C 005 | 158 |

**Weaker or blocked (4):** 5 lost or expired card (256, 118, 117 to check); 7 case status (126, 125, 127 to check);
16 wrong office (011, 132 to check); 9 AMEN social application (blocked: 105 "fill in the form" has no clip; 012
"take a ticket" and 013 "it's your turn" have no clip either).

**Checked against the ministry's official sheets** (`SOURCE_SOCIAL_GOV.md`, 2026-12-07): 154 leaves out the written
request to the minister (scenario 3); 119 matches the official wording (scenario 4); 255 matches the renewal rule
(loss certificate, scenario 5); the objection in 124 is official for the AMEN programme (scenario 6), not for the
disability card; on the pages read, « 200 dinars a month » (159, scenario 8) appears only as the INPE host-family
allowance.

**What can be tested:**

- **Now:** end-to-end pipeline and round-trip runs on scenarios 1, 2 and 3b. They show the system works, not how
  accurate it is.
- **After one review session** (the 14 entries above + the reliable clips the scenarios use): 13 scenarios ready for
  display and round-trip testing.
- **Recognition accuracy:** no scenario yet. Each citizen phrase has one take, and matching a clip against itself
  measures nothing. Only 254, 162 (1 sure + 2 to check each) and 255 (2 to check) have extra takes, all unvalidated.
  Second takes, ideally from other signers, are needed (see `DATA_PLAN.md`).
