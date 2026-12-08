# Assets analysis — Ministry LST dataset

Analysis of the download folder `data/datase 2 site wzara-20261207T101031Z-1-001/` on 2026-12-07; since the cleanup
(section 4) the dataset lives in `data/raw/ministere-lst/`. Every number below comes from reading
the files (checksums of all 14,533 files, CSV/NPZ contents, `ffprobe`, `volumedetect`) or is marked as the dataset's
own claim. The dataset's scripts and `index.html` were not run.

**Result:** one Tunisian Sign Language dataset built from 7 official Ministry of Social Affairs videos: a second signer
(a man) signing **continuously** the ministry's service sheets for people with disabilities, two of them on the
**disability card** (our first case, D-017). It is strongest as reply-side material (what a clerk explains), weak as
recognition data, and nothing in it is transcribed or validated yet.

**Source:** the 7 videos are ministry YouTube videos embedded on the service pages of social.gov.tn, next to the
official service sheet each one signs; an 8th video (kafala, `tI69s-LzyJ0`) is not in the dataset. Mapping, official
texts and what they change: `SOURCE_SOCIAL_GOV.md`.

## 1. What is there

| Item | Files | Size | Content |
| --- | --- | --- | --- |
| 7 source videos (root) | 7 | 295 MB | 1920×1080, 25 fps, H.264, 20 min 14 s in total (2:08 to 3:38 each); file names in Arabic |
| `DJO_LST_Documentation.md` (root) | 1 | 60 KB | Full documentation of the **DJO LST** dataset (not this one); was missing from `data/raw/djo-lst/`, moved to `data/raw/djo-lst/docs/` (section 4) |
| `apercu_ministere.jpg` (root) | 1 | 0.3 MB | Preview: the title « مكونات الملف » in 5 videos, key frames and crops |
| `LST_MIN_1` … `LST_MIN_6` | 14,524 | 1,934 MB | 6 extracted parts of one `LST_Ministere_Dataset/` tree, same pipeline and layout as DJO LST |

| Video id | Service | Frames | Segments (caption / phrase) |
| --- | --- | --- | --- |
| m1 | الإيداع العائلي — family placement | 3,225 | 5 / 17 |
| m2 | تبني طفل — adoption (**same footage as m1**) | 3,211 | 5 / 17 |
| m3 | بعث موارد رزق — income projects | 3,182 | 7 / 17 |
| m4 | التكفل بشخص ذي إعاقة لدى أسر حاضنة — host families | 5,441 | 7 / 31 |
| m5 | آلات تساعد على التنقل — mobility aids | 5,319 | 8 / 31 |
| m6 | تجديد بطاقة الإعاقة — **disability card renewal** | 4,884 | 10 / 30 |
| m7 | إسناد بطاقة الإعاقة — **disability card granting** | 5,089 | 9 / 32 |

- **Segments:** 226 = 51 `caption_sign` (the sign made while an on-screen title is shown; label = the title text,
  read visually) + 175 `phrase` (continuous signing cut at pauses, 0.6–11.9 s, median 6.2 s, 1,069 s in total).
  21 caption classes (section titles such as « مكونات الملف » documents of the file, « مدة صلوحية البطاقة » card
  validity).
- **Per segment**, as in DJO LST: 7 clip views (sign 800×720, context with the burned-in title 960×540, face, mouth,
  hands, overlay), 9 key frames × 6 views, landmarks `.npz` and Kaggle `.parquet`, avatar JSON.
- **Full-video landmarks:** every frame of the 7 videos (30,351 frames), MediaPipe Holistic **0.10.21 legacy API**,
  crop x=360, 1200×1080, float16.
- **Training arrays:** `caption_signs_T48.npz` (131-point layout, same as schema v1) and `phrases_ragged.npz`.
- **Audio:** the README says the videos are silent. 6 of the 7 audio tracks are digital silence (−91 dB); m6 has
  sound from 0:11 to 0:46 (max −19 dB), content not checked.

## 2. Label reliability

| Label | Segments | Independent | Source |
| --- | --- | --- | --- |
| `caption_sign` | 51 | 39 | On-screen title read visually |
| `phrase` | 175 | 134 | Weak: current section + video service only |
| Transcribed (`transcription_ar`) | 0 | — | Empty, to be written by an expert |
| Human-validated | 0 | — | — |

- Caption classes have 1–5 independent samples each (21 classes, 39 samples).
- The dataset claims a DTW check that the interpreter signs the displayed title. The preview shows the same title
  in 5 videos with visibly different hand positions at the same key frames; whether each caption segment really
  holds the title sign needs a reviewer.
- Hands are detected in a median 96.7% (left) / 94.6% (right) of frames per segment (DJO LST: 76% / 79%).
- **Label leak:** the title is burned into `clips/sign`, `clips/overlay`, `frames/full` and `frames/overlay`; only
  landmark-based use (our case, D-015) is unaffected.

## 3. Duplicates

- **Byte-identical files:** 908 extra copies in 836 groups, 39.8 MB: key frames identical inside a segment (as in DJO
  LST) and 3 caption segments whose span equals a phrase segment (their 7 views exist twice). Structural, not worth
  removing.
- **m2 = m1:** verified on the landmarks: m2 matches m1 shifted by 14 frames (0.56 s), median pose difference
  0.001; 79% of frames nearly identical. The dataset flags m2's 22 segments `independent_sample = False`.
- **Reused footage:** the dataset flags 51 segments as the same footage as another video (m6 ↔ m7: 27, m3 ↔ m5: 12);
  only first occurrences count as independent (173 of 226).
- **Against DJO LST:** no data file is shared (only the pipeline script `extract.py` is byte-identical). Different
  signer, different videos.
- `clips/sign/` holds 227 files for 226 segments: the extra file is `metadata.jsonl`.

## 4. Clean layout (applied 2026-12-07)

```
data/raw/ministere-lst/                (ignored by git)
  source/m1_ida3_3a2ili.mp4 … m7_isnad_bitaqa.mp4   masters renamed to the dataset's video ids
  dataset/LST_Ministere_Dataset/                     ONE merged tree from the 6 parts
  previews/apercu_ministere.jpg
data/raw/djo-lst/docs/DJO_LST_Documentation.md       belongs to the DJO LST dataset
```

- The 6 parts were merged into one tree and the masters renamed: 14,533 files moved, every checksum verified, no name
  collisions; the emptied download folder (only empty directories left) was removed.
- Keep m2 and the structural duplicates: they are small and already flagged.
- **Re-extracted with MediaPipe Tasks 1.3.0** (D-019, `tsl_core.keypoints.reextract ministere-lst`) into
  `data/keypoints/ministere-lst/tasks-1.3.0/`: 30,351 frames, 166 MB, frame counts identical to the dataset's for all
  7 videos. 47 min at 7–15 fps, slowed by other programs using most of the memory at the time (DJO LST ran at
  27–32 fps).

| Video | Pose (dataset / Tasks) | Left hand (dataset / Tasks) | Right hand (dataset / Tasks) |
| --- | --- | --- | --- |
| m1 | 89.7% / 89.7% | 88.1% / 87.8% | 86.2% / 85.9% |
| m2 | 89.5% / 89.6% | 88.3% / 88.0% | 86.6% / 85.9% |
| m3 | 88.0% / 88.1% | 84.9% / 85.1% | 84.5% / 84.6% |
| m4 | 93.1% / 93.1% | 91.3% / 91.0% | 87.3% / 87.7% |
| m5 | 92.8% / 92.9% | 89.1% / 88.7% | 88.1% / 88.3% |
| m6 | 91.8% / 91.8% | 89.0% / 89.2% | 88.2% / 88.1% |
| m7 | 92.1% / 92.2% | 89.4% / 89.2% | 87.6% / 87.6% |

  Both extractors agree within 0.7 points on every part. Pose is missing on 7–12% of frames in both: frames without
  the interpreter (title cards), not detection failures. Per-segment rates in section 2 are higher because segments
  only cover signing.

## 5. How the data maps to the system

| System part | What it gives | Gap |
| --- | --- | --- |
| Reply display (Phases 3–4) | An interpreter signing the ministry's own explanations of the disability card: 45 independent phrases in m6 + m7 (documents of the file 10, benefits 11, filing and delays 7, procedures 6, validity 4) — the content of clerk replies such as 154, 117, 118, 119 | No transcription; titles are burned into the source videos themselves, so segments shown during a title card cannot be cleaned by re-cutting; reuse rights of the ministry / GIZ videos unknown |
| Avatar motion (Phase 4) | Avatar JSON and full-video landmarks of continuous signing by a second signer; Tasks re-extraction done (section 4) | Same transcription gap |
| Recognition (Phase 2) | A second signer; 21 caption classes, 39 independent samples | Titles are not citizen phrases; 1–5 samples per class; no overlap with the DJO entries beyond shared key terms (C16 ↔ 254, C17 ↔ 134, C19 ↔ 256, C18 ↔ 235) |
| Lexicon (Phase 1) | Official ministry wording of the disability-card services, by section | The ministry's sheets are now recorded (`SOURCE_SOCIAL_GOV.md` section 2); signs still come from the validated transcription |
| Speech (Phase 3) | Nothing (no speech) | — |
| Scenario coverage | No scenario turn completed today | After transcription and validation, m7 « مكونات الملف » phrases could confirm or replace reply 154 (scenario 3) |

Biggest open items: transcription of the phrases by an interpreter, validation (golden rule 5), and the reuse terms
of the ministry videos before any clip is shown to a signer.

Since the source analysis (`SOURCE_SOCIAL_GOV.md`): transcription becomes **aligning and validating** each phrase
against the official sheet of its video, section by section (the caption classes are the sheet's section titles).
The website states no licence for the videos; the producer (GIZ) and interpreter can be traced through the ministry
(hotline 1868, switchboard 71 150 000).
