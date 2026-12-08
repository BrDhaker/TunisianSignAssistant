# Resources

Datasets, models and tools found on 2026-12-05. Phase 0 verdicts closed on 2026-12-08; later phases update the
status of the resources they pick up.
No ready-made model recognizes Tunisian Sign Language; Saudi sign data and Tunisian speech models are the strongest
ready-made resources. The project is non-commercial (D-007), so research-only licenses are acceptable.

Status values: `found` (not yet tested) · `testing` · `usable` · `rejected` (reason in notes) · `deferred` (not
evaluated in Phase 0, reason and trigger in notes) · `reference` (design
reference or contact, analysed but not a data or model input; not part of the Phase 0 verdicts).

## Sign language data

| Resource | Content | Access / license | Planned role | Status |
| --- | --- | --- | --- | --- |
| DJO LST dataset (Tunisian, project asset) | 258 administrative entries, 359 clips of 1 signer from 3 source videos (33 min), MediaPipe landmarks, avatar JSON, Darija announcements; labels: 111 entries sure/probable, 240 clips to check, 0 human-validated | Local, `data/raw/djo-lst/` (see `ASSETS_ANALYSIS.md`) | Primary Tunisian source: lexicon, matcher references, human clips, avatar motion, speech test set | usable: Phase 1 dry-run source (D-020); landmarks re-extracted with Tasks 1.3.0; labels still need review |
| Ministry LST dataset (Tunisian, project asset) | 7 official Ministry of Social Affairs videos (20 min, GIZ 2022), 1 male interpreter signing continuously; 226 segments: 51 on-screen-title signs (21 classes), 175 phrases; 0 transcribed, 0 human-validated; re-extracted with Tasks 1.3.0 | Local, `data/raw/ministere-lst/` (see `ASSETS_ANALYSIS_MINISTERE.md`); reuse rights of the videos unknown | Reply-side content for the disability card, avatar motion, second signer | usable: second signer and reply-side material; landmarks re-extracted with Tasks 1.3.0; needs transcription, validation and reuse rights before display |
| [KArSL](https://hamzah-luqman.github.io/KArSL/) (Saudi) | 502 isolated signs × 3 signers × 50 repeats = 75,300 videos; RGB, depth, skeleton | Direct download; cite the paper | Arabic fallback, pre-training | deferred (D-020): the Phase 1 dry run uses DJO LST; evaluate when a case needs the Arabic fallback or Phase 2 needs pre-training |
| [Isharah](https://snalyami.github.io/Isharah_CSLR/) (Saudi) | 30,000+ smartphone sentence videos, 18 signers, gloss + Arabic translation, pose data | User registers and accepts agreement; non-commercial research, no redistribution | Sentence-level fallback, pre-training | deferred (D-020): needs the user's registration; only for Phase 2 pre-training if the matcher misses its targets |
| [ArabSign](https://arxiv.org/abs/2210.03951) (Saudi) | 9,335 sentence samples, 6 signers (Kinect) | Data and code on GitHub per the paper | Secondary | deferred (D-021): Saudi sentences recorded with a Kinect depth camera; only for Phase 2 pre-training or an Arabic-fallback case |
| [Tunisian Sign Language Dataset](https://data.mendeley.com/datasets/fbjjgzgv7f/1) | 4,423 still images (224×224, 17 byte duplicates), 57 signs in 5 categories (requests and greetings 24, places 8, family 12, days 7, transport 6), 7 people per the page; framing and clothing change between classes; made with ATILS; 26 MB, local in `data/raw/mendeley-tsl/` | The page says CC BY 4.0, the `LICENSE` file in the download says CC0 1.0: credit the authors if anything is reused | Handshape cross-check of the 15 shared words during review; ATILS as partner lead | rejected (2026-12-08, `data/reports/mendeley_tsl_detection_2026-12-08.json`): one still frame per image, no motion, so it cannot feed sequence matching (D-015). Holistic in image mode finds a hand in 77.1% of images, both hands in 35.5%, the face in 42.9% (cropped out in most classes, so no mouth or brow points). 15 classes are DJO LST words (hello, yes, no, municipality, post office, 7 days, today, father, mother), 7 appear inside DJO phrases (request, help, ministry, home, family, child, read), 35 are outside the administrative vocabulary |
| [Google ISLR (Kaggle)](https://www.kaggle.com/competitions/asl-signs/data) | 94k American sign clips as MediaPipe Holistic keypoints; 56 GB | User accepts competition rules | Pre-training only | deferred (D-020): 56 GB of American signs; only if Phase 2 training needs pre-training |

## Recognition models

| Resource | What it does | License | Planned role | Status |
| --- | --- | --- | --- | --- |
| [OpenHands](https://github.com/AI4Bharat/OpenHands) | Pre-trained pose-based recognizers for 6 sign languages (none Arabic); no longer maintained | Apache-2.0 | Fine-tuning start point | deferred (D-020): unmaintained, no Arabic or Tunisian checkpoint; only if Phase 2 moves to a trained model |
| [Uni-Sign](https://github.com/ZechengLi19/Uni-Sign) (ICLR 2025) | Video-to-text translation; Chinese and American checkpoints; pose-only online inference | Data CC-BY-NC | Reference only (D-004) | reference: free-form video-to-text translation, ruled out by D-004 |
| [KArSL-502 ONNX model](https://github.com/xdc7-css/Vision-Based-Sign-Language-Recognition) | Third-party Transformer for the 502 KArSL signs; accuracy unverified | Unclear | Arabic fallback check | deferred (D-020): goes with the KArSL data |

## Speech-to-text (clerk)

| Resource | What it does | License | Status |
| --- | --- | --- | --- |
| [whisper-small-tunisian-derja](https://huggingface.co/TheBiggyBang/whisper-small-tunisian-derja) | Tunisian Derja with French/English code-switching; repo reports 30.4% WER, 12.0% CER; fast int8 [CTranslate2 version](https://huggingface.co/TheBiggyBang/whisper-small-tunisian-derja-ct2) (250 MB) | Apache-2.0 | deferred to Phase 3 (D-022): starting model for the reply path; misses the 20% target on the DJO LST proxy (2026-12-08, `data/reports/speech_wer_whisper-small-tunisian-derja-ct2_2026-12-08_0912.json`): 64 announcements, 236 s; WER 178.8%, CER 123.4%, 15.6% exact, reference found in the transcript 23.4%; WER 73.5% on the 47 clips where the guide says only the entry. Better than the dataset's large-v3-turbo transcripts (WER 208%, 1.6% exact). Errors: extra speech around the entry, repetition loops, Derja spelling variants. Rerun with VAD and `no_repeat_ngram_size=3` (`_0921` report): WER 172.2%, 14.1% exact, reference found 23.4%, 76.6% on the 47 short clips; loops gone (max latency 23.0 s → 3.7 s, real-time factor 0.87 → 0.58), accuracy unchanged |
| [whisper-tunisian-dialect](https://huggingface.co/TuniSpeech-AI/whisper-tunisian-dialect) | Whisper-large-v2 tuned on 21 h of Tunisian speech | CC-BY-NC-4.0 | deferred to Phase 3 (D-021, D-022): compared on the clerk test set if the small model misses 20% WER |

## Text-to-sign and avatar

| Resource | What it does | License | Planned role | Status |
| --- | --- | --- | --- | --- |
| [spoken-to-signed-translation](https://github.com/sign-language-processing/spoken-to-signed-translation) | Text → gloss → pose → video with a lexicon we supply | MIT | Base or reference for the reply path | deferred (D-021) to the start of Phase 3: its value depends on lexicon format v1 and the reply design |
| [Tamaththul3D](https://arxiv.org/abs/2605.05367) | SMPL-X 3D motion for 500 Saudi signs from monocular video (SMPLer-X + WiLoR + MediaPipe); no code found | Paper | Avatar capture reference | reference: paper, no code |
| [SMPL-X](https://smpl-x.is.tue.mpg.de/modellicense.html) / SMPLer-X | Whole-body 3D pose and shape from video | Academic license (fine for this non-commercial project) | Avatar motion capture | deferred (D-021) to Phase 4: both datasets already carry MediaPipe avatar motion; the user registers and accepts the license if SMPL-X is needed |
| MediaPipe Tasks Holistic landmarker (1.3.0, `holistic_landmarker.task` float16, 13.7 MB) | Hand, pose, face landmarks on PC and Android | Apache-2.0 | Keypoint extraction everywhere (D-015, D-019) | usable: DJO LST re-extracted at 27–32 fps on CPU, Ministry LST at 7–15 fps (low free memory); the 0.10.21 Python Tasks Holistic crashes |
| [Isharat](https://web.isharat.net/ar/sign-language.html) widget (Diginovia) | Arabic text → MSA rewrite → sense choice → recorded human sign clips in sequence, fingerspelling fallback | Proprietary (script forbids reverse engineering; content not reusable) | Design reference for the reply path only (`REFERENCE_ISHARAT.md`) | reference (analysed 2026-12-07) |

## Reference texts and contacts

| Resource | Content | Access / license | Planned role | Status |
| --- | --- | --- | --- | --- |
| [social.gov.tn service sheets](https://www.social.gov.tn/ar/%D8%A7%D9%84%D9%86%D9%87%D9%88%D8%B6-%D8%A7%D9%84%D8%A7%D8%AC%D8%AA%D9%85%D8%A7%D8%B9%D9%8A) (Ministry of Social Affairs) | Official sheets of the disability services (card granting and renewal, integration aids, income projects, host families) and of adoption, kafala, family placement and care cards; each embeds the signed video that became m1–m7 (kafala video `tI69s-LzyJ0` not in the dataset) | Public website, no licence stated for texts or videos | Transcription reference for the Ministry LST phrases; official clerk-reply wording and lexicon terms for the first case | reference (analysed 2026-12-07, `SOURCE_SOCIAL_GOV.md`) |
| [Ministry open data](https://catalog.data.gov.tn/fr/dataset/?_organization_limit=0&organization=ministere-des-affaires-sociales) | 53 datasets (XLS, 2023); relevant: local social promotion units of all 24 governorates, divisions and regional directorates, public institutions and pilot centres for disabled people, CDIS | CC-BY | Pilot-site choice, « where do I file? » answers, places to find reviewers | deferred (D-021) to Phase 3 (place answers) or Phase 7 (pilot site); not downloaded |
| Deaf associations (social.gov.tn associations map) | 35 associations of or for Deaf and hard-of-hearing people across the governorates, listed in `SOURCE_SOCIAL_GOV.md` section 4 | Public list | Deaf reviewers and signers for validation and recording | reference |

## Still missing

More Tunisian signers: the DJO LST dataset has one signer, so signer-independent recognition still needs 6–10 more
signers recording the same vocabulary. Sources: the user's personal contacts, ATILS (Tunisian Association of Sign
Language Interpreters), the Deaf associations above, public Tunisian sign videos. See `DATA_PLAN.md`.

Reuse rights of the ministry videos (Ministry LST dataset): the website states none; ask the ministry (hotline 1868)
and the producer (GIZ) before any clip is shown to a signer.
