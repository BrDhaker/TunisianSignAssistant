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
- Speech-to-text is measured on real clerk-style Darija recordings, with French mixing.

## Tools

faster-whisper with whisper-small-tunisian-derja (int8); TuniSpeech large model for comparison; an LLM for
constrained matching; spoken-to-signed-translation as reference for gloss → sign lookup.

## Workflow

1. Wire the speech model chosen in Phase 0 behind `SpeechToText`; record a clerk test set.
2. Write reply patterns and slots for the first case.
3. Implement constrained matching and measure it on typed and transcribed replies.
4. Implement the sequencer with levels 1 → 2 → 3 → text and facial markers.

## Deliverables and tracking

- [ ] `SpeechToText` with measured error rate on the clerk test set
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
