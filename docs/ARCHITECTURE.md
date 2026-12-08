# Architecture

The system is one **translation core** (Python) behind a small, versioned set of contracts. The PC simulation and
the final Android app are two clients of the same core: the simulation feeds recorded videos, the phones feed live
keypoints. Nothing in the core knows which client is talking to it.

## Principles

1. **Android is the destination.** Every core choice must have a clear path to the phone: keypoints instead of
   video (D-015), small models, assets that can be cached offline.
2. **Contracts before code.** Keypoint schema, lexicon format and message protocol are defined here and versioned.
3. **Swappable implementations.** Each step has one interface; the zero-training matcher, a trained model, or an
   on-device model all implement the same `Recognizer`.
4. **Validated output only.** The core can only emit phrases and signs that exist, validated, in the lexicon.
5. **Measured, not assumed.** Every component ships with an evaluation script and a report.

## System view

```
                SIGNER CLIENT                         CORE (FastAPI)                        CLERK CLIENT
  simulation: video file upload          ┌──────────────────────────────────┐     simulation: browser window
  android:    CameraX + MediaPipe ──────►│ 1 Keypoint input (extract or     │     android:    Compose app
              keypoint chunks            │   receive, normalize, schema v1) │
                                         │ 2 Recognizer → top-k candidates  │
          ◄── sign.candidates ───────────│ 3 Confirmation (signer picks)    │
          ─── sign.confirm ─────────────►│ 4 Lexicon → validated Arabic text│── message.text ──────►
                                         │                                  │
                                         │ 5 Speech-to-text (Tunisian       │◄── reply.text / audio ─
                                         │   Whisper) or typed text         │
                                         │ 6 Reply matcher → pattern + slots│── reply.status ──────►
                                         │ 7 Sign sequencer → sign tokens   │
          ◄── reply.signs ───────────────│   + facial markers, or fallback  │
  plays avatar motion or human clips     └──────────────────────────────────┘
  from cached lexicon assets
```

## Core components and interfaces

The shared contracts (keypoint schema, lexicon format, protocol messages: data the Android app also reads) live in
`core/src/tsl_core/contracts/`. Each module's own interface lives in that module, next to its first implementation
(e.g. `speech.whisper.SpeechToText`). Shapes below are the intent; exact signatures are fixed in code when each
module is built and kept in sync here.

Built so far: `contracts.keypoint_schema` (schema v1), `contracts.lexicon` and `contracts.protocol` (v1, D-023), `keypoints.extractor` (`KeypointExtractor`, `MediaPipeExtractor`,
`build_sequence`), `keypoints.mediapipe_tasks` (`extract_holistic` for video, `extract_holistic_images` for stills),
`keypoints.video` and `keypoints.image` (readers), `keypoints.reextract` (dataset re-extraction), `datasets` (DJO LST and Ministry LST adapters, segment cutting), `lexicon` (loader), `recognition` (`matcher`, `nearest_neighbour`, `dtw`, `references`), `evaluation.report`, `evaluation.leave_one_out`, `evaluation.dry_run`, `evaluation.case_run`, `speech.whisper`
(`SpeechToText`, `WhisperSpeechToText`), `evaluation.text_metrics`, `evaluation.speech_djo_lst` and
`evaluation.mendeley_tsl`.

| Module | Interface | Input → output | First implementation | Later |
| --- | --- | --- | --- | --- |
| `keypoints` | `KeypointExtractor.extract` | video (+ source, signer id, crop, frame range) → `KeypointSequence` (schema v1) | MediaPipe (PC) | Same models on Android |
| `recognition` | `Recognizer.predict(sequence, top)` | `KeypointSequence` → ranked `Ranked[]` (label, distance); the core turns them into protocol candidates | `ReferenceMatcher` (shared ranking) with `NearestNeighbour` (Phase 1 baseline) and `DtwMatcher` (Phase 2: gaps interpolated, ≤ 40 frames, band 0.3, batched over all references, D-005); references per case from the lexicon phrases (`references.load_references`) | Small Transformer; TFLite / ONNX on device |
| `speech` | `SpeechToText.transcribe` | audio file (16 kHz mono) → `Transcript(text, seconds)` | whisper-small-tunisian-derja (faster-whisper, int8, CPU) | On-device option |
| `matching` | `ReplyMatcher.match` | text → `ReplyIntent(pattern_id, slots)` or `Unsupported` | LLM constrained to the validated pattern list | Local embedding classifier for offline use |
| `sequencing` | `SignSequencer.build` | `ReplyIntent` → `SignSequence` (tokens, facial markers, coverage level) | Level 1 → 2 → 3 → text fallback (D-009) | — |
| `rendering` | `ClipAssembler`, `AvatarComposer` | `SignSequence` → joined video / avatar animation | Human clips with crossfade; glTF motion clips blended | — |
| `motion` | `MotionPipeline` | capture video → cleaned motion + quality score | SMPLer-X + MediaPipe face, automatic cleanup (D-011) | Glove capture for failing signs |
| `lexicon` | `Lexicon.load(cases)`; `phrases()`, `phrase(id)`, `message_text(phrase_id)`, `reply_patterns()`, `sign(id)` return validated entries only; `catalogs` keeps drafts for review | ids → validated texts, glosses, assets | JSON catalog per case (`assets/lexicon/<case>/catalog.json`) | — |
| `evaluation` | runners | test split → report file | Per-module and end-to-end reports | — |
| `server` | HTTP + WebSocket | protocol v1 | FastAPI | Same server for Android |

## Contracts

### Keypoint schema v1

- Source: MediaPipe Holistic landmarks; the **same model versions** on PC and Android (recorded in metadata).
- Points per frame, in this order = **131 points**, each `(x, y, z)` (same layout as the DJO LST
  `train_ready_T48.npz`, D-018):

  | Rows | Group | MediaPipe source indices |
  | --- | --- | --- |
  | 0–24 | Upper-body pose (25) | pose 0–24 |
  | 25–45 | Left hand (21, signer's own) | hand 0–20 |
  | 46–66 | Right hand (21, signer's own) | hand 0–20 |
  | 67–106 | Mouth, outer and inner lips (40) | face mesh 61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185, 78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191 |
  | 107–130 | Brows 10, eyes 8, face reference 6 (24) | face mesh 276, 283, 282, 295, 285, 46, 53, 52, 65, 55, 33, 133, 159, 145, 263, 362, 386, 374, 1, 4, 152, 10, 234, 454 |

- Derived in code from the full raw landmarks (pose 33, face mesh 478, hands 2 × 21), which are always kept, so the
  layout can be re-derived without new recordings.
- Normalization: image coordinates are first scaled to pixels of the analysed frame (x by width, y by height, z by
  width) so the aspect ratio is correct; then origin at the shoulder midpoint (pose 11 and 12), divided by the 2D
  shoulder width; `z` kept but optional for models.
- Missing detections: a boolean mask per point and frame, never zero-filled silently.
- Storage: `.npz` with `points float32[T,131,3]`, `mask bool[T,131]`, `t float32[T]` (seconds) and `metadata`, a JSON
  string (`schema_version`, `source`, `signer_id`, `fps`, `mediapipe_version`, `mediapipe_api`); written and read by
  `save_sequence` / `load_sequence`, which reject another schema version or mismatched shapes. `t` counts from the
  sequence's first frame; `source` names the dataset and frame range (`djo-lst:DJO_1[300:330]`). Fixed-length resampling
  (e.g. 48 frames) is a recognizer input step, not part of the stored schema.
- **Start-up effect (measured 2026-12-08):** video mode carries tracking and smoothing state between frames, so a
  clip processed on its own differs from the same frames cut from a whole-video run (decoding is identical): on
  DJO LST, pose median 0.12–0.37 shoulder widths and hands up to 1.9 in the first second, 0.03–0.06 after about 6 s,
  never exactly 0. References and queries compared with each other must come from the same kind of run; recordings
  start with about 1 s of rest pose so the start-up falls outside the sign.
- Extractor: MediaPipe **Tasks** Holistic landmarker on PC (MediaPipe 1.3.0, model `holistic_landmarker.task`) and on
  Android (D-019). The DJO LST dataset's own landmarks (legacy API 0.10.21) failed the parity test against Tasks, so
  both Tunisian datasets were re-extracted with Tasks into `data/keypoints/<dataset>/tasks-1.3.0/` (`djo-lst`,
  `ministere-lst`); matcher references come only from there (`ASSETS_ANALYSIS.md` section 5,
  `ASSETS_ANALYSIS_MINISTERE.md` section 4).
- Re-extraction output today (raw, before schema v1): one `holistic_<video>.npz` per full source video with `pose`,
  `face`, `left_hand`, `right_hand` (NaN where not detected), `frame_index`, `crop`, `fps`, `mediapipe_version`,
  `model_sha256`, plus `extraction.json` with detection rates. Per-segment schema v1 files in the storage format above
  are written by the dataset adapters: `data/keypoints/<dataset>/schema-v1/<uid>.npz` plus `index.json` (segment,
  frame range, the dataset's unvalidated labels, detection rates). Segments are cut from the whole-video runs, never
  extracted as separate clips (start-up effect). Signer ids: `djo-s01`, `min-s01`.
- Adapters live in `tsl_core.datasets`, one module per dataset with its source videos, crop, frame rate, signer id
  and annotation columns; no dataset detail outside it.
- Dataset adapters (KArSL, Isharah, Kaggle ISLR) convert their own keypoints into this schema; points a dataset
  lacks stay masked.

### Lexicon format v1

One folder per case: `assets/lexicon/<case>/` holds the JSON catalog (text only, small, in git); media live in
`data/lexicon/<case>/`. Shared entries (greetings, communication repair, numbers, dates) live once in
`assets/lexicon/common/` and are referenced by id, never copied into a case. First case: `disability-card` (D-017).

Catalog file: `{"lexicon_version": "1", "case": <slug>, "phrases": [...], "reply_patterns": [...], "signs": [...]}`.
Fixed in code in `tsl_core.contracts.lexicon` (D-023). Optional fields are in brackets.

| Entry | Fields |
| --- | --- |
| Phrase (signer request) | `id` (slug), `text_msa`, [`text_darija`], `gloss`, `language` (`lst` or `arsl-sa`), [`references`] (schema v1 keypoint files), `status`, [`theme`], [`source`] |
| Reply pattern (clerk) | `id` (slug), `examples` (typical clerk sentences, ≥ 1), [`slots`] (`name`, `kind`: number, day, time, date, document, place), `gloss_template` (sign ids and `{slot}` placeholders, in signing order), [`facial_markers`], `level` (1–3), `status`, [`theme`], [`source`] |
| Sign | `id` (`lemma#sense`), `gloss`, `language`, [`clip`], [`motion`], [`neutral_start_end`] (default false), [`validated_by`] (pseudonymous reviewer ids), `status`, `direction` (`citizen`, `clerk`, `both`), [`theme`] |

- `status` is `draft`, `validated` or `rejected`; only `validated` entries can be emitted. A `validated` sign must
  name a reviewer and have a clip or a motion.
- `id`: lowercase ASCII slug (`want-disability-card`); signs add a sense number (`card#1`, `card#2`) so homographs
  never share an id (`REFERENCE_ISHARAT.md`, idea 1). Ids are unique within a catalog.
- `direction` (signs): whose messages may use the sign, from the DJO LST speaker; a citizen's clip is not shown as a
  clerk reply. `theme`: free label such as `disability_card` or `greetings` (`ASSETS_ANALYSIS.md` section 6).
- `source` (phrases, reply patterns): `{"document", ["section"]}`, where the wording comes from, e.g. an official
  ministry sheet and section (`SOURCE_SOCIAL_GOV.md` section 2) or `djo-lst:<vocab_id>`, so a reviewer can check it.
- `slots` must match the template's placeholders exactly. Unknown keys are errors (they are usually typos).
- One catalog is checked alone; the lexicon loader checks them together: ids unique across catalogs, every template
  sign exists, no `citizen` sign in a clerk reply. A reply pattern is emitted only when it and every sign in its
  template are `validated`.
- First case catalogs (all `draft`): `common` (13 phrases, 10 reply patterns, 10 signs: greetings, communication
  repair) and `disability-card` (4 phrases, 6 reply patterns, 8 signs), from DJO LST scenarios 1, 2, 3, 3b, 4, 5.

### Message protocol v1 (WebSocket `/ws/session/{session_id}?role=signer|clerk`)

Envelope: `{"protocol_version": "1", "type": <type>, "payload": {...}}`; in code in `tsl_core.contracts.protocol`
(D-023). Rules: `keypoints.chunk` sends `t[T]`, `points[T][131][3]` and `mask[T][131]`, masked points as 0 with the
mask deciding (JSON has no NaN); `reply.audio` is `audio_b64` (16 kHz mono 16-bit PCM WAV) with `sample_rate: 16000`;
`reply.status` carries either a `pattern_id` or `unsupported: true`; every `reply.signs` token has a motion or a clip;
candidate scores are in [0, 1].

| Direction | Type | Payload |
| --- | --- | --- |
| signer → core | `video.submit` (simulation) | video upload reference |
| signer → core | `keypoints.chunk` (Android) | `seq`, frames in schema v1, `final` flag |
| core → signer | `sign.candidates` | `[{phrase_id, text_msa, score}]`, `needs_confirmation` |
| signer → core | `sign.confirm` | `phrase_id` (from candidates or pictograms) |
| core → clerk | `message.text` | `phrase_id`, `text_msa`, `text_darija` |
| clerk → core | `reply.text` / `reply.audio` | text, or 16 kHz mono audio |
| core → clerk | `reply.status` | `transcript`, `pattern_id` or `unsupported` |
| core → signer | `reply.signs` | `tokens[{gloss, sign_id, motion, clip}]`, `facial_markers`, `level`, `fallback_text` |
| any | `error` | `code`, `message` |

## From simulation to Android

| Stage | Signer side | Clerk side | Core location |
| --- | --- | --- | --- |
| A. Simulation (Phases 1–5) | Browser window, recorded video upload | Browser window, typed text or recorded audio | PC |
| B. Android, server core (Phase 6) | Phone extracts keypoints on device, streams chunks | Phone sends text or audio | Server (cloud VM or a PC on the office network) |
| C. Android, offline-ready (Phase 7) | Recognizer on device (TFLite / ONNX Runtime Mobile), lexicon assets cached | Speech-to-text on server or on device | Server for speech and matching only |

### Android app (Phase 6)

- Kotlin, Jetpack Compose, MVVM, coroutines; Android only.
- **Signer screen:** CameraX `ImageAnalysis` → MediaPipe Tasks landmarkers (same model versions as the core) →
  normalization → `keypoints.chunk` over an OkHttp WebSocket. Phrase boundaries: a hold-to-sign button in v1,
  automatic start/stop detection (hands leaving the rest position, motion energy) after Phase 5's streaming test.
- **Reply display:** Media3 ExoPlayer playlist with crossfades for human clips; Filament / SceneView rendering the
  glTF avatar and its motion clips. Arabic text always shown below.
- **Clerk screen:** large Arabic text, text input, push-to-talk audio (16 kHz mono) sent to the core.
- **Asset packs:** each case's validated clips and motion files downloaded once and cached for offline playback.
- Also supports a single split-screen tablet at the counter.

## Repository layout

```
TunisianSignAssistant/
  CLAUDE.md  CHANGELOG.md  README.md
  docs/                      project docs and one doc per phase
  core/                      Python translation core
    pyproject.toml
    src/tsl_core/
      config.py
      contracts/             keypoint schema, lexicon format, protocol messages
      datasets/              one adapter per dataset (sources, annotations, segment cutting)
      keypoints/  recognition/  speech/  matching/  sequencing/
      rendering/  motion/  lexicon/  evaluation/  server/
    tests/
  apps/web/                  simulation client: /signer, /clerk, /review pages
  android/                   Android app (Phase 6)
  assets/lexicon/<case>/     validated catalogs (text only)
  scripts/                   one-off tools (dataset adapters and re-extraction live in core/)
  data/                      datasets, media, keypoints, reports (not in git)
```

## Technology

| Area | Choice |
| --- | --- |
| Core language | Python 3.11 |
| Keypoints | MediaPipe Tasks Holistic landmarker (MediaPipe 1.3.0, `holistic_landmarker.task`), same model on PC and Android (D-019) |
| Recognition | NumPy DTW matcher → PyTorch small Transformer → ONNX / TFLite export |
| Speech-to-text | whisper-small-tunisian-derja (faster-whisper, int8); TuniSpeech large model for comparison |
| Reply matching | LLM constrained to the validated pattern list; embedding classifier fallback |
| Avatar motion | SMPLer-X + MediaPipe face blendshapes, automatic cleanup, glTF export |
| Avatar rendering | Three.js (simulation), Filament / SceneView (Android) |
| Server | FastAPI + WebSocket, Docker for deployment |
| Android | Kotlin, Compose, CameraX, MediaPipe Tasks, OkHttp, Media3 ExoPlayer |

## Latency budget (target ≤ 3 s end to end, excluding the signer's confirmation)

| Step | Budget |
| --- | --- |
| Keypoint extraction (on device) | real time |
| Keypoint transfer | ≤ 200 ms |
| Recognition | ≤ 100 ms |
| Speech-to-text (short reply) | ≤ 1.5 s |
| Reply matching | ≤ 1 s |
| Sequencing + cached assets | ≤ 100 ms |

## Privacy and security

- Phones send keypoints, not video; audio is processed and not stored by default.
- Sessions are short-lived; no personal data in logs.
- Recordings and datasets stay local under `data/`, with consent records (see `DATA_PLAN.md`).
