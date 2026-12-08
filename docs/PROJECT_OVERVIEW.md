# Project overview

## Goal

A two-way conversation between a Deaf signer and a speaking clerk in a Tunisian administrative office, running on
**Android phones**. The project is non-commercial and dedicated to Deaf people in Tunisia.

## Users

| User | Device | Input | Output |
| --- | --- | --- | --- |
| Signer (Deaf) | Android phone, front camera | Signing | Signs from the clerk's reply (avatar or human signer), Arabic text as backup |
| Clerk (speaking) | Android phone, or the same tablet | Typed text or voice (Darija / Arabic / French) | Arabic text of what the signer said, optional voice |

## Workflow

1. The signer signs in front of the camera.
2. The system recognizes which known phrase was signed and proposes it; the signer confirms (top-3 or pictograms
   when unsure).
3. The validated Arabic sentence is sent to the clerk.
4. The clerk replies by typing or speaking.
5. The reply is matched to a validated reply pattern and turned into a sign sequence.
6. The signer sees the reply signed by a 3D avatar or by recorded clips of a human signer. Unsupported replies are
   shown as text and the clerk is asked to rephrase.

## Scope

- **Now:** the translation core, tested on recorded videos (simulation). Two browser windows stand in for the two
  phones.
- **Then:** the Android app, reusing the same core and contracts.
- **Cases:** prepared administrative requests, chosen from the recorded Tunisian videos available (D-014). First
  case: the **disability card at the social affairs office** (DJO LST dataset), with the shared reception and
  communication-repair dialogues (D-017). Candidate scenarios and their data coverage: `ASSETS_ANALYSIS.md` section 7.
  The service's official wording comes from the ministry's own sheets (`SOURCE_SOCIAL_GOV.md`), and the Ministry LST
  dataset has an interpreter signing them (`ASSETS_ANALYSIS_MINISTERE.md`).
- **Language:** Tunisian Sign Language first; Arabic (mostly Saudi) sign data and models as the fallback, chosen per
  case by how much data and how many ready-made models exist (see D-006).

## Out of scope (for now)

- Open-ended translation of any signing into free text.
- AI-generated photorealistic signers on the phone.
- iOS.
