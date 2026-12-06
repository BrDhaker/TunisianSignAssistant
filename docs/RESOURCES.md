# Resources

Datasets, models and tools found on 2026-12-05. Status is updated during Phase 0 evaluation.
No ready-made model recognizes Tunisian Sign Language; Saudi sign data and Tunisian speech models are the strongest
ready-made resources. The project is non-commercial (D-007), so research-only licenses are acceptable.

Status values: `found` (not yet tested) · `testing` · `usable` · `rejected` (reason in notes).

## Sign language data

| Resource | Content | Access / license | Planned role | Status |
| --- | --- | --- | --- | --- |
| DJO LST dataset (Tunisian, project asset) | 258 administrative entries, 359 clips of 1 signer from 3 source videos (33 min), MediaPipe landmarks, avatar JSON, Darija announcements; labels: 111 entries sure/probable, 240 clips to check, 0 human-validated | Local, `data/raw/djo-lst/` (see `ASSETS_ANALYSIS.md`) | Primary Tunisian source: lexicon, matcher references, human clips, avatar motion, speech test set | testing |
| [KArSL](https://hamzah-luqman.github.io/KArSL/) (Saudi) | 502 isolated signs × 3 signers × 50 repeats = 75,300 videos; RGB, depth, skeleton | Direct download; cite the paper | Pipeline dry run, zero-training matcher test, pre-training | found |
| [Isharah](https://snalyami.github.io/Isharah_CSLR/) (Saudi) | 30,000+ smartphone sentence videos, 18 signers, gloss + Arabic translation, pose data | User registers and accepts agreement; non-commercial research, no redistribution | Sentence-level fallback, pre-training | found |
| [ArabSign](https://arxiv.org/abs/2210.03951) (Saudi) | 9,335 sentence samples, 6 signers (Kinect) | Data and code on GitHub per the paper | Secondary | found |
| [Tunisian Sign Language Dataset](https://data.mendeley.com/datasets/fbjjgzgv7f/1) | 4,423 still images, 57 signs, 7 people, made with ATILS; 25 MB | CC BY 4.0 | Handshape checks; ATILS as partner lead | found |
| [Google ISLR (Kaggle)](https://www.kaggle.com/competitions/asl-signs/data) | 94k American sign clips as MediaPipe Holistic keypoints; 56 GB | User accepts competition rules | Pre-training only | found |

## Recognition models

| Resource | What it does | License | Planned role | Status |
| --- | --- | --- | --- | --- |
| [OpenHands](https://github.com/AI4Bharat/OpenHands) | Pre-trained pose-based recognizers for 6 sign languages (none Arabic); no longer maintained | Apache-2.0 | Fine-tuning start point | found |
| [Uni-Sign](https://github.com/ZechengLi19/Uni-Sign) (ICLR 2025) | Video-to-text translation; Chinese and American checkpoints; pose-only online inference | Data CC-BY-NC | Reference only (D-004) | found |
| [KArSL-502 ONNX model](https://github.com/xdc7-css/Vision-Based-Sign-Language-Recognition) | Third-party Transformer for the 502 KArSL signs; accuracy unverified | Unclear | Quick dry-run test | found |

## Speech-to-text (clerk)

| Resource | What it does | License | Status |
| --- | --- | --- | --- |
| [whisper-small-tunisian-derja](https://huggingface.co/TheBiggyBang/whisper-small-tunisian-derja) | Tunisian Derja with French/English code-switching; repo reports 30.4% WER, 12.0% CER; fast int8 [CTranslate2 version](https://huggingface.co/TheBiggyBang/whisper-small-tunisian-derja-ct2) (250 MB) | Apache-2.0 | found |
| [whisper-tunisian-dialect](https://huggingface.co/TuniSpeech-AI/whisper-tunisian-dialect) | Whisper-large-v2 tuned on 21 h of Tunisian speech | CC-BY-NC-4.0 | found |

## Text-to-sign and avatar

| Resource | What it does | License | Planned role | Status |
| --- | --- | --- | --- | --- |
| [spoken-to-signed-translation](https://github.com/sign-language-processing/spoken-to-signed-translation) | Text → gloss → pose → video with a lexicon we supply | MIT | Base or reference for the reply path | found |
| [Tamaththul3D](https://arxiv.org/abs/2605.05367) | SMPL-X 3D motion for 500 Saudi signs from monocular video (SMPLer-X + WiLoR + MediaPipe); no code found | Paper | Avatar capture reference | found |
| [SMPL-X](https://smpl-x.is.tue.mpg.de/modellicense.html) / SMPLer-X | Whole-body 3D pose and shape from video | Academic license (fine for this non-commercial project) | Avatar motion capture | found |
| MediaPipe (Holistic / Tasks) | Hand, pose, face landmarks on PC and Android | Apache-2.0 | Keypoint extraction everywhere (D-015) | found |

## Still missing

More Tunisian signers: the DJO LST dataset has one signer, so signer-independent recognition still needs 6–10 more
signers recording the same vocabulary. Sources: the user's personal contacts, ATILS (Tunisian Association of Sign
Language Interpreters), public Tunisian sign videos. See `DATA_PLAN.md`.
