# Data plan

Tunisian recordings decide how much of the system can be Tunisian (D-006). One recording campaign serves three uses:
recognition training, human signer display clips and avatar motion.

## Sources, in order

1. Existing recorded Tunisian request videos (user's personal resources, ATILS, public videos such as the ministry's
   signed service videos, `SOURCE_SOCIAL_GOV.md`).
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

Validation is recorded in the lexicon catalogs (`assets/lexicon/common/` and `assets/lexicon/disability-card/`): a
reviewer's pseudonymous id goes in `validated_by` and the entry's `status` becomes `validated`.

1. **Review session 1: validate 14 to-check entries** that complete 8 scenarios: 154, 150, 117, 119, 122, 124,
   159, 195, 144, 211, 212, 231, 118, 158. Use the dataset's `index.html` review tool. For the first case (D-017),
   also 256 or 255 (lost or expired card, scenario 5); first-case entries go first.
2. **Review session 1: confirm the reliable clips** the 13 scenarios use (none is human-validated yet):
   - citizen: 005, 016, 018, 021, 022, 024, 026, 027, 029, 038, 134, 135, 136, 162, 215, 233, 254, 257, numbers;
   - clerk: 002, 007, 008, 010, 014, 023, 028, 030, 031, 066, 067, 085, 098, 099, 101, 133, 138, 146, 157, 217, 223.

   Also confirm that the dialogues make sense and that template replies (133 + place) are correct signing.
3. **Record clips missing from the dataset:** 105 "fill in the form" (unblocks scenario 9), 012 "take a ticket",
   013 "it's your turn".
4. **Check the repeated takes and segment boundaries** of the 27 entries with 2+ takes (e.g. 037, 151, 160): are both
   takes the same sign, and does each segment hold only that sign? Phase 2's recognition numbers depend on it.
5. **Record second takes of the citizen phrases above**, first by the dataset signer, then by new signers. This is
   the first step toward a recognition accuracy number.

## Ministry LST dataset and official texts: first steps (2026-12-07)

From `SOURCE_SOCIAL_GOV.md` and `ASSETS_ANALYSIS_MINISTERE.md`:

1. **Check the first-case replies against the official sheets** during review session 1:
   - 154 (documents) leaves out the written request to the minister: keep the clip with a note, or re-record it;
   - 119 (regional committee) matches the official wording word for word;
   - 117, 118, 150, 255 have official wording to check against (documents, expiry, free, loss certificate);
   - 159 (200 dinars a month; on the site only the INPE host-family allowance) and 124 (objection; official for the
     AMEN programme) fit the generic scenarios 8 and 6, not a disability-card dialogue.
2. **Align the m6 and m7 phrases** (renewal and granting, 45 independent phrases) with their official sheets, section
   by section, then have an interpreter validate each one. Then m3, m4, m5. m1/m2 last (same footage, children's
   services, outside the first case).
3. **Ask for reuse rights** of the 8 ministry videos (hotline 1868, switchboard 71 150 000, GIZ) before any clip is
   shown to a signer. A written yes also settles whether the kafala video (`tI69s-LzyJ0`) may be downloaded.
4. **Find reviewers and signers** among the 35 Deaf associations listed in `SOURCE_SOCIAL_GOV.md` (national office
   of الجمعية التونسية لمساعدة الصم in Tunis first) and the specialised-education centres in the ministry's open data.
5. **New scenario candidates** from the official sheets, once 1–2 are done: renewal documents by disability type
   (hearing or vision test), delay and validity, card types, rights given by the card, the social case study, and
   integration aids or income projects (both need the care card).

## Recording rules

- Ordinary Android phones, normal rooms, front camera, upper body in frame.
- Each take starts and ends with about 1 s of rest pose: the landmark tracker needs it to settle (`ARCHITECTURE.md`,
  start-up effect).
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
