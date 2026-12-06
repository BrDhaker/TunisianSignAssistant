# Data plan

Tunisian recordings decide how much of the system can be Tunisian (D-006). One recording campaign serves three uses:
recognition training, human signer display clips and avatar motion.

## Sources, in order

1. Existing recorded Tunisian request videos (user's personal resources, ATILS, public videos).
2. New recordings with Tunisian signers and an interpreter.
3. Arabic (mostly Saudi) datasets as fallback for cases with no Tunisian data (see `RESOURCES.md`).

## Per case (one administrative request)

| Item | Amount | Used for |
| --- | --- | --- |
| Signer requests (whole phrases) | About 40 | Recognition (Phase 2) |
| Clerk replies (whole replies + templates) | About 30 + slot values (numbers, days, times, documents) | Reply display (Phase 4), round-trip recognizer |
| Individual domain signs | A few hundred | Sign-by-sign replies, later sign-level recognition |
| Arabic alphabet and numbers | Full sets | Names, dates, amounts |
| Signers | 6 to 10, varied age, gender, region | Signer-independent recognition |
| Repetitions | 5 to 10 per item per signer; 3 to 5 takes for avatar motion | Training, reference set for the matcher, best-take selection |
| Held-out test signers | 2, never used in training | Honest accuracy numbers |
| Display signer | 1 interpreter, fixed setup, neutral start and end pose | Human clip option |

## DJO LST dataset: first steps (2026-12-06)

Scenario coverage is in `ASSETS_ANALYSIS.md` section 7. In order of value:

1. **Review session 1: validate 14 to-check entries** that complete 8 scenarios: 154, 150, 117, 119, 122, 124,
   159, 195, 144, 211, 212, 231, 118, 158. Use the dataset's `index.html` review tool. For the first case (D-017),
   also 256 or 255 (lost or expired card, scenario 5); first-case entries go first.
2. **Review session 1: confirm the reliable clips** the 13 scenarios use (none is human-validated yet):
   - citizen: 005, 016, 018, 021, 022, 024, 026, 027, 029, 038, 134, 135, 136, 162, 215, 233, 254, 257, numbers;
   - clerk: 002, 007, 008, 010, 014, 023, 028, 030, 031, 066, 067, 085, 098, 099, 101, 133, 138, 146, 157, 217, 223.

   Also confirm that the dialogues make sense and that template replies (133 + place) are correct signing.
3. **Record clips missing from the dataset:** 105 "fill in the form" (unblocks scenario 9), 012 "take a ticket",
   013 "it's your turn".
4. **Record second takes of the citizen phrases above**, first by the dataset signer, then by new signers. This is
   the first step toward a recognition accuracy number.

## Recording rules

- Ordinary Android phones, normal rooms, front camera, upper body in frame.
- Every item validated by an interpreter and a Deaf reviewer before entering the lexicon.
- Written consent per signer covering training, display and storage (Tunisian Organic Law 2004-63, INPDP).
- Pseudonymized signer IDs; videos stay in private local storage under `data/`.

## File layout (under `data/`, not in git)

```
data/
  raw/<source>/           downloaded datasets and original recordings, untouched
  keypoints/<source>/     extracted keypoint sequences (.npz, schema version in metadata)
  lexicon/                validated clips, motion files, reference recordings
  reports/                evaluation reports (one per run)
```
