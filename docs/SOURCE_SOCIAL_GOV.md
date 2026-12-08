# Source analysis — social.gov.tn (Ministry of Social Affairs)

Analysis of the ministry website on 2026-12-07, limited to what matters for the assistant. Starting page:
[النهوض الاجتماعي](https://www.social.gov.tn/ar/%D8%A7%D9%84%D9%86%D9%87%D9%88%D8%B6-%D8%A7%D9%84%D8%A7%D8%AC%D8%AA%D9%85%D8%A7%D8%B9%D9%8A)
(social promotion). Pages, YouTube metadata and the open-data catalogue were read in the browser. **Nothing was
downloaded**; no file from the site is in `data/`.

**Result:** the site is where the Ministry LST dataset comes from. Each service page embeds one ministry YouTube
video signed by an interpreter, and 7 of those 8 videos are our m1–m7 (`ASSETS_ANALYSIS_MINISTERE.md`). The page text
next to each video is the official service sheet. It is very likely the script the interpreter signs, so it is the
reference for transcribing the 175 untranscribed phrases, and it gives authoritative wording for the clerk side of
the first case (disability card, D-017). The site has no other signed content.

## 1. Videos and the dataset

The ministry YouTube channel is « Ministère des affaires sociales-Tunisie »: @maschanel7567, id
`UCgvW0oBxJDzbTnK-q6s3Lcg`, 490 videos, 1.67 thousand subscribers.

| Website service page | YouTube id | Length | Dataset |
| --- | --- | --- | --- |
| إسناد بطاقة الإعاقة — granting the disability card | `5v5Wcemiy9E` (published 2022-07-17) | 204 s | m7 |
| تجديد بطاقة الإعاقة — renewing it | `xC155HmVb44` | 195 s | m6 |
| إسناد آلة ميسرة للإدماج — integration aids (video title « آلات تساعد على التنقل ») | `ueD0OeGCQt8` | 213 s | m5 |
| بعث موارد رزق للأشخاص ذوي الإعاقة القادرين عن العمل — income projects | `fJAH5OO9EDg` | 127 s | m3 |
| التكفل بشخص ذي إعاقة لدى أسر حاضنة — host families | `Cs_M-v88d0M` | 218 s | m4 |
| تبني طفل من المعهد الوطني لرعاية الطفولة — adoption | `lL4Qj0gYkg0` | 128 s | m2 |
| الإيداع العائلي للأطفال منظوري المعهد الوطني لرعاية الطفولة — family placement | `BAayJS5Ap0A` | 129 s | m1 |
| كفالة طفل من المعهد الوطني لرعاية الطفولة — child sponsorship (kafala) | `tI69s-LzyJ0` | 129 s | **not in the dataset** |

- **Kafala video:** missing from the dataset. The adoption, kafala and family-placement pages have the same
  conditions and the same document list, and m1 = m2 is already verified. The kafala video (129 s) is probably a third
  copy of that footage, so it would add little. Not verified; downloading it needs the user's approval and the reuse
  question in section 5.
- **Other channel videos:** searching the channel for sign-language terms (« لغة الإشارة » and others) returned
  nothing; the channel is mostly news and speeches. One related video: `joCaEiwKDos`, a 200 s minister's speech at a
  2023 conference on the disability-rights convention. Not checked for an interpreter.
- **No other signed content:** no sign-language version of the site, no glossary, no signed services outside the 8
  pages above. Services for poor families (9 services) and the other pages have no video.

## 2. Official texts: disability card (first case)

Official pages: [إسناد بطاقة الإعاقة](https://www.social.gov.tn/ar/%D8%A5%D8%B3%D9%86%D8%A7%D8%AF-%D8%A8%D8%B7%D8%A7%D9%82%D8%A9-%D8%A7%D9%84%D8%A5%D8%B9%D8%A7%D9%82%D8%A9)
(m7) and [تجديد بطاقة الإعاقة](https://www.social.gov.tn/ar/%D8%AA%D8%AC%D8%AF%D9%8A%D8%AF-%D8%A8%D8%B7%D8%A7%D9%82%D8%A9-%D8%A7%D9%84%D8%A5%D8%B9%D8%A7%D9%82%D8%A9-0)
(m6). The page sections are the dataset's on-screen title classes, in this order:

| Section on the page | Granting (m7) | Renewal (m6) |
| --- | --- | --- |
| الهيكل الإداري — office | الوحدة المحلية للنهوض الاجتماعي (local social promotion unit) | Same |
| آجال الحصول على الخدمة — delay | 45 days from filing | Same |
| Online | Not available online (الخدمة غير متوفرة عن بعد) | Same |
| تقديم الخدمة — card types | Card varies by type and degree of disability, shown by lines: 1 line = light, 2 = medium, 3 = profound | Same (by degree only) |
| مدة صلوحية البطاقة — validity | 5 or 10 years, proposed by the treating doctor, approved by the regional committee for disabled persons | Same |
| شروط الانتفاع / الإطار القانوني — legal basis | Decree 3086 of 29 Nov 2005 (regional committees, disability criteria, card conditions), amended by decree 1859 of 3 Jul 2006 | Same |
| مكونات الملف — documents | See below (5 items) | See below (5 items + 2 by disability type) |
| إيداع الملف — filing | At the local unit of the applicant's home area; answer within 45 days; the file goes to the regional committee for disabled persons at the social promotion division of each governorate | Same |
| الحقوق — rights | **Not on the granting page** | 8 rights, see below |

**Documents for granting (مكونات الملف):**
1. مطلب كتابي باسم وزير الشؤون الاجتماعية — written request addressed to the Minister of Social Affairs
2. مضمون ولادة — birth extract
3. نسخة من بطاقة التعريف الوطنية — copy of the national ID card (the guardian's for minors)
4. صورتان شمسيتان — two photos
5. شهادة طبية لطلب « بطاقة إعاقة » — medical certificate from the treating doctor on the ministry's model form,
   available at the local units or « from the ministry website » (not found online, section 4)

**Documents for renewal:**
1. Recent birth extract (for minors)
2. Copy of the national ID card (adults)
3. One photo
4. The current card, or a loss certificate (شهادة ضياع) if it was lost
5. Medical certificate on the model form
6. Hearing card: plus a medical hearing-test certificate (شهادة طبية في قيس السمع)
7. Vision card: plus a medical vision-test certificate (شهادة طبية في قيس البصر)

**Rights given by the card (renewal page):**
1. Priority reception in public and private administrations and institutions
2. Reserved seats on public and private group transport
3. Free care, treatment and stays in public health facilities
4. Free or reduced-rate public road transport; for profound disability the accompanying person gets the same
5. 50% of the normal fare on air and sea transport
6. Free transport of the person's mobility device on road, air and sea transport
7. Use of temporary stopping places and reserved spaces in public car parks
8. Free entry to museums, archaeological sites, stadiums and public leisure spaces

**Procedure (programme page [إسناد بطاقات الإعاقة](https://www.social.gov.tn/ar/%D8%A5%D8%B3%D9%86%D8%A7%D8%AF-%D8%A8%D8%B7%D8%A7%D9%82%D8%A7%D8%AA-%D8%A7%D9%84%D8%A5%D8%B9%D8%A7%D9%82%D8%A9)):**
the person or their guardian files the request at the local unit; the unit's social worker makes a social and
economic **case study** (دراسة حالة); the regional committee examines the file. No objection procedure is described
for the card (one exists for the AMEN programme, section 3).

## 3. Official texts: other services

| Service | Office / delay | Conditions | Documents |
| --- | --- | --- | --- |
| إسناد آلة ميسرة للإدماج — integration aids (m5) | Local unit, 45 days, regional committee | Disability card **and** a free or reduced-rate care card | Written request to the minister; birth extract; specialist's certificate of need with a medical report; for home breathing machines a specialist's certificate with a blood-oxygen test and a commitment to keep and return the machine. Five aid types: hearing aids, vision aids, mobility aids, prosthetic parts, breathing machines |
| بعث موارد رزق — income projects (m3) | Local unit, 30 days, regional committee | Disability card and a free or reduced-rate care card | Written request to the minister; ID copy; professional qualification certificate if needed; certificate of use of premises; certificate that the premises are fit; cost estimates. Rights: several disabled people in one family can each get a project; extra support can be requested |
| التكفل لدى أسر حاضنة — host families (m4) | Local unit, regional directorate or social promotion division; 30 days; regional committee; placement decision by the minister | Person free of contagious disease; family: healthy housing, both spouses agree, someone to care for the person, all members free of contagious and mental illness, at most 2 disabled people per family. Decree 3088 of 29 Nov 2005 | Request to the minister; ID of the host and spouse; signed, certified consent; health certificate of the family; commitment to good treatment; bank account copy; medical certificate, birth extract and disability card copy of the person. Social workers follow up; the committee or the governor can end the placement |
| تبني / كفالة / إيداع عائلي — adoption, kafala, family placement (m2, —, m1) | INPE (national childhood institute) | Couple, widow or divorced woman of good conduct, psychologically, physically and financially able. Law 27 of 1958; circular 21 of 22 Nov 2019 (adoption, kafala); law 47 of 1967 and circular 20 of 21 Oct 2020 (family placement); host-family allowance raised from 100 to **200 dinars a month** (order of 30 Jan 2020) | Request form from the website signed by both spouses; marriage certificate (or death or divorce document); 4 stamped envelopes; birth extract; criminal record (بطاقة عدد 3); medical certificate; pay slip or income declaration; ID copy; written commitment; 2 photos. Social worker and psychologist assess the family |
| إسناد بطاقات العلاج المجاني والعلاج بالتعريفة المنخفضة — free or reduced-rate care cards (no video) | Local unit; AMEN social programme | Income thresholds per family size (raised by half a minimum wage if a dependant has a profound disability); no second home; no sales or purchases above 30 minimum wages in 3 years; no social insurance | AMEN application form; birth extracts; IDs; school certificates; photos; water and electricity bills; **copy of a valid disability card** where relevant. Steps: registration with a unique id, desk and field study, scoring model, regional committee decision, letter to the applicant, **objection possible** |
| إحداث المؤسسات الخاصة للتربية المختصة — opening private special-education centres (no video) | Regional directorate | Promoter's civil rights, no record; 2007 specifications | Not citizen-facing for our case |

The free or reduced-rate care card is a prerequisite for integration aids and income projects, and the disability
card is a document for the care card: these link the first case to two follow-up dialogues.

## 4. Other site content

- **Forms page** ([وثائق](https://www.social.gov.tn/ar/documents?service=158)): only 4 PDFs: the AMEN programme
  application, and the adoption, kafala and family-placement requests
  (`/sites/default/files/2024-04/مطلب تبني.pdf`, `مطلب كفالة.pdf`, `مطلب ايداع عائلي.pdf`). The disability-card
  medical certificate model form is **not online**, although the card pages say it can be taken from the site.
- **Associations** (map pages `/ar/societes?service=155`, `156`, `157`): the disability list has 205 entries, of which
  35 are associations of or for Deaf and hard-of-hearing people:
  - الجمعية التونسية لمساعدة الصم (Tunisian association for helping the Deaf): national office in Tunis and branches
    in Sidi Hassine, Ben Arous, Nabeul, Sousse, Hammam Sousse, Msaken, Jemmal, Sfax, Siliana, Sidi Bouzid, Douz,
    Medenine, Midoun, Ben Guerdane, Zarzis, Tataouine, El Hamma, Gabes, Feriana, Jendouba, Manouba, Beja.
  - جمعية رعاية فاقدي السمع (association for the care of people with hearing loss): Kelibia, Kairouan, Borj Cedria,
    Monastir, Moknine, Meknassy, Gafsa, Om Larayes, Houmt Souk, Kasserine.
  - جمعية الصم بالمهدية and جمعية الصم بالجم (Deaf associations of Mahdia and El Jem).
  The other two lists (8 and 32 entries) have no Deaf association.
- **Contacts:** switchboard 71 150 000; free hotline 1868.
- **Not checked:** the e-services portal (`eservices.social.gov.tn`; the card pages say the card is not available
  online), the ministry mobile app, statistics and news pages, the laws page (no sign-language text found in its
  list).

## 5. Open data (catalog.data.gov.tn)

The ministry publishes 53 datasets, licence **CC-BY**, XLS, last updated Oct–Nov 2023. Relevant ones:

| Dataset | Use for the system |
| --- | --- |
| Liste des unités locales de promotion sociale, one per governorate (all 24) | The offices of the first case: pilot-site choice, answer to « where do I file? » |
| Liste des divisions de promotion sociale; Liste des directions régionales des affaires sociales | Where the regional committee sits; second-level offices |
| Liste des institutions publiques de prise en charge et d'intégration des personnes handicapées | Places to meet Deaf reviewers and signers |
| Liste des centres pilotes de l'éducation spécialisée et de la promotion des personnes handicapées | Same, including schools for Deaf children |
| Liste des centres de défense et d'intégration sociale (CDIS) | Other offices with clerks |

The others (child allowances, AMEN cards, school aid, labour inspection, social-worker counts) do not help the
system. Downloading any of them needs the user's approval.

## 6. What it gives the system

| System part | What the site gives | Gap |
| --- | --- | --- |
| Transcription of the Ministry LST phrases | The official sheet of each video, in section order: phrases can be **aligned and validated** section by section instead of transcribed from scratch | The 2022 videos may not follow today's text word for word; an interpreter checks each phrase |
| Clerk replies, first case | Official wording for the documents (154), « you must bring… » (117), expired document (118), regional committee (119, **confirmed word for word**: « يعرض الملف على أنظار اللجنة الجهوية »), free (150), lost card (255: loss certificate) | Replies are still signed by the DJO signer or the ministry interpreter and need validation (golden rule 5) |
| New scenarios | Renewal documents by disability type, delay (45 days), validity (5 or 10 years), card types (1–3 lines), the 8 rights, the social case study, integration aids and income projects (need the care card), host families | New clips or ministry phrases needed for each turn |
| Lexicon (Phase 1) | Official MSA terms: مضمون ولادة, شهادة طبية, صورة شمسية, شهادة ضياع, قيس السمع, قيس البصر, اللجنة الجهوية, الوحدة المحلية للنهوض الاجتماعي, بطاقة علاج مجاني | Signs for the new terms |
| Validation (golden rule 5) | 35 Deaf associations by governorate; INPE and specialised-education centres (open data) | Contacting them is the user's step |
| Reuse rights | Hotline 1868 and switchboard can identify the producer and interpreter of the 2022 videos (GIZ) | **The site states no licence for the videos** |

**Findings to act on:**
- **Reply 154 is incomplete.** It lists birth extract, ID copy, two photos and medical certificate, but leaves out
  the written request to the minister, the first official document. The reviewer decides whether the clip stays as
  it is with a written note, or is re-recorded.
- **Reply 159 (« 200 dinars a month »)**: on the pages read, this amount appears only as the INPE host-family
  allowance, not in a disability-card service. It does not belong in a first-case dialogue (scenario 8 is generic).
- **Reply 124 (objection)** has an official basis for the AMEN programme and care cards (fits scenario 6), not for
  the disability card.
- **The medical certificate model form** is only at the local units: a clerk reply « take the form from the
  website » would be wrong today.
