# Reference system: Isharat (Arabic text → recorded human sign videos)

Analysis of <https://web.isharat.net/ar/sign-language.html>, done 2026-12-07. Isharat (by Diginovia, Egypt/KSA) is a
web accessibility widget: a visitor selects text on a licensed site and sees it signed by recorded human interpreters.
It is the closest working equivalent of our **clerk → signer** direction (D-009, D-010).

## How the analysis was done, and its limits

- Used the widget (v3.9.0, build 11) as a visitor on the site's own pages, mainly the playground
  (`/ar/playground-sign-language.html`). Requests and responses were read in the browser by wrapping the page's
  `XMLHttpRequest`, which records what the server sends to the page. The widget script's code was **not** read or
  deobfuscated: its header forbids reverse engineering, and the translation logic runs on their server anyway.
- Read the site's own non-widget scripts (`sign-sentences.js`, `playground-sign.js`) and the methodology PDF
  *How we measure* (status 14 Oct 2026).
- No paper, repository or dataset behind it was found (web search, 2026-12-07).
- Their lexicon and clips are proprietary (Egyptian unified dictionary, Qatar and UAE dictionaries). The clip server
  answers 403 to requests that do not come from their pages. Not a data source for us; nothing was downloaded.

## Architecture

| Piece | What it is |
| --- | --- |
| Host page | Static site plus one `<script>` tag that loads the widget (one ~600 KB React bundle, rendered in the page DOM) |
| Widget API | Laravel-style REST backend (`/api/...`); a test server serves the widget on their own site, production is `apis.isharat.net` |
| Sign clips | Static WebM files on a separate media host, `media/<interpreter>/<words or verbs>/<id>.webm`, hotlink-protected |
| Images/branding | Cloudflare R2 bucket |
| Unrelated extras | n8n chatbot, screen reader TTS voices, AI image description (`/api/imgdesc/`) |

Every request carries a fixed `X-Security-Key` header shipped in the public script (identical for all visitors):
it identifies the client but protects nothing. Per-site licensing comes from `websiteUrl` and a `subdomainId`.

### Calls made by the widget

| When | Call | Purpose |
| --- | --- | --- |
| Page load | `GET showWebSiteWidget`, `home`, `websiteAbout` | Is this site licensed, branding, about text. Cached in `localStorage` (`isharat-website-data`), including `NumOfAllowedWords: 30` (max words per selection) |
| Widget opened | `GET allCountries`, `allTranslators`, `allLanguages`, `tts/voices` | Settings lists: 3 interpreters (ids 1–3, photo each), countries, languages |
| Translate, "meaning" on | `POST contextTranslation/translate` | The current engine (below) |
| Translate, "meaning" off | `POST trans/Translate` | Older exact-match engine (below) |
| Throughout | `POST widget/events` | Usage analytics, batched: `{visitorId, subdomainId, events:[{type:"open"}, {type:"sign_translation", value:"selection"}, ...]}` |

Visitor settings live in `localStorage` (`isharat-settings`): `enable_translate_letters`, `enable_grammer`,
`enable_text_selection`, `enable_formation` (show diacritics), `enable_current_word_coloring`,
`enable_smart_number_reader`, plus selected language and country. A random `isharat-visitor-id` UUID tracks the visitor.

### Current engine: `contextTranslation/translate`

Request:

```json
{"parag": "<selected text>", "translator": 1, "language": "ar", "isharatUiLanguage": "ar",
 "websiteUrl": "...", "pageUrl": "...", "enable_auto_translate": 1, "enable_translate_letters": 1,
 "enable_grammer": 1, "enable_smart_number_reader": 1, "enable_dialect": 0, "enable_sign_grammar": 1}
```

Response:

```json
{"success": true, "status": "completed",
 "result": [[ {"Vocalized": "أُرِيد", "UnVocalized": "أريد", "Wcode": "<clip url>", "WordTypeID": "1",
               "Is_Female": 0, "Is_Plural": 0, "Is_Doubled": 0}, ... ]],
 "arabic_text": "<MSA rewrite shown to the user>", "context_meaning_text": null,
 "detected_language": "ar", "branch_used": "arsl_grammar | per_word_similarity", "confidence": 100}
```

- `result` is a list of sentences, each a list of signs **already in signing order**. The browser only plays them.
- A fingerspelled word comes as an object of letters (`{"0": {...}, "1": {...}}`), each letter its own clip with
  `WordTypeID` 12. Numbers come the same way, as number-word clips.
- `branch_used` is `arsl_grammar` when the grammar toggle is on (reordered) and `per_word_similarity` when off
  (source order, each word matched to the nearest lexicon entry by similarity: the engine behind their 7.9% figure).
- `Is_Female` / `Is_Plural` / `Is_Doubled` (dual) carry the inflection of the entry; verbs come from a separate
  `verbs/` folder of conjugated clips (e.g. تجدد, نستخرج, فهم).
- `confidence` was 100 on every call, including wrong ones, so it carries no information.

### Older engine: `trans/Translate` (exact match)

Same request without the grammar/language fields. The response is the raw lexicon rows, which shows their dictionary
schema:

| Field | Meaning (inferred from values) |
| --- | --- |
| `id` | Entry id |
| `Vocalized` / `UnVocalized` / `Unified` | Word with diacritics / without / normalized lookup key |
| `Freq` | Request counter, incremented on every lookup (letters had thousands) |
| `Wcode` | Clip URL |
| `SubjectID` | Topic category (49 = alphabet letters, 41 = particles) |
| `WordTypeID` | Part of speech or kind (8 = particle, 12 = letter, 1 = word) |
| `LanguageID`, `CountryID`, `SlangID` | Language, country (66 = Egypt) and dialect of the entry: how they localize per country |
| `TagID`, `Created_by`, `created_at`, `updated_at` | Admin fields |

It matches surface forms only: in «ما فهمتش شنوة الأوراق اللي لازمة» only ما matched and the other five words were
fingerspelled (الأوراق too, because of the article).

### Player

One `<video>` element; the clip list plays in order, the current word is highlighted in the gloss line, speed
0.5×–1.5×, replay, then the "هل فهمت المعنى؟" buttons (clear / partly / unclear). Clips are VP9 WebM, 640 px wide
(360 or 481 px high), 2.5–5.3 s, no audio needed. The rating buttons were not pressed, so the feedback call was not seen.

## Pipeline, as reconstructed from the requests

1. Selection (≤ 30 words) → one POST with the text and the visitor's toggles.
2. Server: dialect → MSA rewrite (`arabic_text`), done by an unnamed AI model.
3. Server: split pronoun suffixes into separate signs (هاتفي → أنا + رقم + تليفون), map synonyms to lexicon entries
   (بطاقة الهوية → the entry «بطاقة إثبات شخصية»), match words to entries by similarity, pick verb clips by conjugation.
4. Server, grammar on: drop particles and prepositions, reorder object-first, verb, then modal or negation last
   (أريد تجديد بطاقة الهوية → بطاقة · تجدد · أريد; لم يذهب → يذهب · لا).
5. Server: unmatched words → letter clips; numbers → number-word clips.
6. Server caches the result per sentence (replay ~0.2 s); an "unclear" rating drops that cache entry.
7. Browser plays the clip URLs in order.

## Test results (2026-12-07)

| Input | Engine | Signed sequence | Notes |
| --- | --- | --- | --- |
| نحب نطلع بطاقة إعاقة لولدي (Tunisian) | grammar on | ابن · بطاقة · إعاقات · نستخرج · أريد | MSA rewrite «نريد استخراج بطاقة إعاقة لابني»: good |
| same | grammar off | أريد · نستخرج · بطاقة · إعاقات · ابن | Same signs, source order |
| ما فهمتش شنوة الأوراق اللي لازمة (Tunisian) | exact match | ما + 5 fingerspelled words | |
| same | meaning on | أنا · غير · فهم · ورقة · ضروري | 5 signs; question word شنوة lost |
| أريد تجديد بطاقة الهوية | grammar on | بطاقة إثبات شخصية · تجدد · أريد | Multi-word entry, conjugated verb |
| أحمد لم يذهب إلى المكتب | grammar on | أ-ح-م-د · مكتب المدير · الذهاب · لا | Name spelled; wrong sense «manager's office» |
| رقم هاتفي 22123456 وعمري 35 سنة | grammar on | أنا · رقم · تليفون · «22 million 123 thousand 456» · العمر · خمسة ثلاثون · سنة | Phone number read as a quantity, not digit by digit |
| «أنا أمي لا أقرأ» | grammar on | أنا · أمّيّ · لا | Right sense, but the verb أقرأ dropped |
| «أمي تطبخ الطعام» ← الأم | grammar on | أم | Whole sentence reduced to one sign |

### Earlier test: the page heading

Input: «سدّ الفجوة الرقمية لمجتمع الصم» ("bridge the digital gap for the Deaf community").

| Setting | MSA rewrite shown | Signed sequence |
| --- | --- | --- |
| Meaning on, grammar off | جسور الفجوه القائمه رقم مجتمع الصم | جسور · الفجوه · القائمة · رقم · مجتمع · الصم |
| Meaning on, grammar on | سد الفجوة الرقمية لمجتمع الصم | الصم · مجتمع · رقم · الفجوه · القائمة · مد |

- The verb سدّ (to close a gap) became the noun جسور (bridges) in one run and مد in the other: the LLM rewrite is not
  deterministic for the same input.
- الرقمية (digital) became رقم (number): lemmatization lost the meaning.
- A word not in the source (القائمة) was inserted.
- The "grammar" run is close to a plain reversal of the word order, not topic–comment.

One sentence is not a benchmark, but it shows the failure modes of free LLM rewriting, which is exactly what our
golden rule 5 forbids for the signer.

## Their published numbers (PDF, status 14 Oct 2026)

| Figure | Definition | Type (their label) |
| --- | --- | --- |
| 88.2% vs 50% | Right sense picked in 90/102 controlled sentences around 17 homographs, vs 51/102 for word-only lookup | engineering |
| 76% vs 18% | Text units matched to a real filmed sign, vs literal matching | engineering |
| 7.9% (from 26.8%) | Words falling back to fingerspelling, 200-sentence bank (40 each MSA, Egyptian, Gulf, Levantine, Maghrebi) | engineering |
| 70.3% | Production words that got a real sign (78,865 of 112,181, to 17 Aug 2026); the rest fingerspelled | production |
| 63.6% | "Understood" in 119 of 187 Deaf ratings (sign-grammar path); 91% at least partly; self-selected volunteers | participant |
| 97.3% | Translation jobs that completed (not accuracy) | activity |
| 8,368 + 2,600 | Signs (one per meaning) + idioms; verbs filmed per person/tense/gender | lexicon |

Only the 63.6% comes from Deaf people, and from self-selected volunteers, not a controlled study. Note that the
Maghrebi set is 40 sentences of input dialect; the signs are Egyptian/Gulf, not Tunisian.

## What this means for our system

**Confirms our choices**
- Recorded human clips, one per validated meaning, played in sequence, with a text caption: same as our human-signer
  output (D-010). 2.5–5 s, 640 px VP9 WebM clips are a realistic size budget for the Android app.
- Even with 8,368 signs and an LLM, one word in three in real text is fingerspelled. A small administrative domain with
  whole validated replies and templates (D-009) is the right scope; open-text sign-by-sign is the weakest tier.
- Their only user-rated number is 63.6% understood. Our Deaf comprehension test as final judge (D-012) is necessary.

**Ideas worth adopting** (proposals, not decisions)
1. **Sense-level lexicon ids.** Key each entry by meaning (`lemma#sense`), not by surface word, so homographs (أمي,
   سد, عين…) cannot collide. Fits the lexicon format in `ARCHITECTURE.md` (a change there needs a version bump).
2. **Normalize the clerk's text before lookup**: Darija/MSA variants → one concept (عايز/أبغى/نحب → أريد). For us this
   must be a deterministic, reviewed variant table, not a free LLM rewrite (see the failures above).
3. **Show the clerk what will be signed.** Isharat shows the MSA reading and the signed words. Our clerk screen should
   show the gloss sequence before it plays, so the clerk can catch a wrong reading.
4. **Ask instead of guessing.** Their candidate list for ambiguous words matches golden rule 5: when two senses are
   possible, the clerk picks, or the reply falls back to text.
5. **Missing-sign log.** Count every word that had no validated sign, ranked by frequency: a recording priority list for
   the Tunisian data plan (`DATA_PLAN.md`).
6. **Signer feedback after each reply** (clear / partly / unclear), stored with the gloss sequence; an "unclear" reply
   is flagged for review. Gives us a live comprehension measure next to the formal test.
7. **Fingerspelling and numbers** as explicit fallback tiers (Tunisian manual alphabet, digit-by-digit for ids and
   phone numbers), each needing its own validated clips.
8. **Separate metric types** the way their PDF does (activity vs engineering vs Deaf-rated), so a coverage number is
   never read as accuracy. Matches `QUALITY.md` and golden rule 4.
9. **The core returns a ready playlist.** One call: text in, an ordered list of `{gloss, clip, kind}` out (kind =
   sign, letter, number), plus the text reading shown to the clerk. The Android player only plays it. This maps
   cleanly onto our message protocol in `ARCHITECTURE.md`.
10. **Lexicon fields worth having** (from their schema): vocalized and unvocalized forms, a normalized lookup key,
    topic, part of speech, country and dialect, inflection (gender, number, dual), a usage counter, plus what they
    lack: validation status, reviewer and date (golden rule 5).
11. **Conjugated verb clips as their own table**, as they do (`verbs/`), instead of building inflection at play time.
12. **A real confidence value.** Theirs is always 100. Ours must be computed and must drive the fallback to text.

**What not to copy**
- LLM rewriting straight to the signer without validation, and unseeded/non-deterministic output.
- A "grammar" step that only reorders words: Tunisian sign order must come from validated Tunisian sentences.
- Their sign content: Egyptian/Gulf signs, proprietary, and not Tunisian Sign Language.
- A fixed client key in the app as the only API protection; reading phone numbers as quantities.
