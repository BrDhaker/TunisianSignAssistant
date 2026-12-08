# Phase 3 — Reply path (text / voice → sign sequence)

**Status:** Not started · **Depends on:** Phase 1

## Goal

Turn the clerk's typed or spoken reply into a validated sign sequence, or a clear text fallback (D-009).

## Scope

- In: `SpeechToText`, `ReplyMatcher`, `SignSequencer`, reply patterns and slots in the lexicon, coverage levels 1–3,
  text fallback.
- Out: rendering the signs (Phase 4).

## Phase rules

- The matcher may only choose from validated reply patterns; anything else is `Unsupported`.
- Slots (numbers, days, times, documents) map to validated sign entries; an unknown slot value falls back to
  fingerspelling only if the alphabet is validated, otherwise text.
- Speech-to-text is measured on real clerk-style Darija recordings, with French mixing. The Phase 0 number on the
  DJO LST announcements is a proxy only (WER 172.2% for small int8 with VAD); the model choice moved here from Phase 0
  (D-022).
- First-case reply patterns take their Arabic text from the official ministry sheets (`../SOURCE_SOCIAL_GOV.md`
  section 2) and their signs from validated DJO LST or Ministry LST clips. The `document` slot values are the official
  documents: written request to the minister, birth extract, ID card copy, photos, medical certificate on the model
  form, current card or loss certificate, hearing or vision test.

## Tools

faster-whisper with whisper-small-tunisian-derja (int8); TuniSpeech large model for comparison; an LLM for
constrained matching; spoken-to-signed-translation as reference for gloss → sign lookup.

## Workflow

1. Record a clerk test set (about 30 first-case replies read from the official wording); score whisper-small-tunisian-derja
   (already behind `SpeechToText`) and, if it misses 20%, the TuniSpeech large model; choose one (D-022).
2. Write reply patterns and slots for the first case.
3. Implement constrained matching and measure it on typed and transcribed replies.
4. Implement the sequencer with levels 1 → 2 → 3 → text and facial markers.

## Deliverables and tracking

- [ ] Speech model chosen (moved from Phase 0, D-022); `SpeechToText` with measured error rate on the clerk test set
- [ ] Reply patterns and slots for the first case
- [ ] `ReplyMatcher` with measured accuracy
- [ ] `SignSequencer` with coverage levels and fallback, tested

## Tests

Unit tests for slot parsing and sequencing; evaluation reports for speech-to-text and matching.

## Exit criteria

- Speech-to-text error rate ≤ 20% on clerk replies.
- Replies matched to the right pattern ≥ 95% (typed and spoken).
- Unsupported replies always produce a text fallback.
- Full test suite and lint pass; docs check done.

## Log
