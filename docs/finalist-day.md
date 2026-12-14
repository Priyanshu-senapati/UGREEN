# Finalist day run-book (Group 2: 2 Dec 20:00 PT to 3 Dec 19:00 PT)

Testing window: 2 Dec 2026, 20:00 PT to 3 Dec 2026, 19:00 PT, which is 3 Dec, 9:30 am IST to 4 Dec, 8:30 am IST (23 hours). UGREEN's access email gives the temporary NAS username and password, a DDNS link and a UGREENlink. Keep those out of this repository and out of every recording. Stay signed in to the UGREEN Cloud account.

Final submission: **6 Dec 2026, 11:45 pm PT, which is 7 Dec, 1:15 pm IST.** Submit the final Skill ZIP and a **public** YouTube demo video of **up to 3 minutes**, with English narration or full English subtitles, through the Devpost link in the access email. Do not share that link.

Goal for the day: install the Skill, check each NAS action once, run the nine scenarios on real hardware, fix what breaks, and record the ≤3-minute demo before access ends. Make the Skill fit the NAS; add no features.

## Before the day

1. Done: UGREEN Cloud account registered and the reply sent.
2. Regenerate the sample family dated for the test day: `.venv/Scripts/python sample-family/generate.py --out sample-family/out --today 2026-12-03 --with-audio`. It writes 46 files: 8 in `Papa Documents`, 36 phone images (30 of them decoys) and 2 voice notes. The premium notice falls on 15 Dec 2026, so it is Expiring throughout the window.
3. Install uliya-skill-kit 0.8.0, then run `.venv/Scripts/python -m pytest -q`, `.venv/Scripts/python scripts/build_zip.py` and `node ~/tools/uliya-skill-kit/scripts/check-skill.mjs skill/chaabi-family-map`.
4. Have screen recording ready, and read the voice-over below aloud once to time it.

## Upload order on the NAS

1. Sign in with the temporary NAS user through the UGREENlink (up to 8 MB/s per device, so use it for the uploads) or the DDNS link.
2. Create the folders `Papa Documents`, `Phone Backup/WhatsApp Images`, `Voice Notes`, `Empty Folder` and `Family/Chaabi`.
3. Upload the generated files into the matching folders. Add the WhatsApp Images folder to the photo library so UGOS indexes the text in its photos, and wait for indexing to finish before running anything.
4. Install through UGREEN Skill Hub: open skills.ugreen.com, sign in with the UGREEN Cloud account, upload `dist/chaabi.zip` with the name, description and release notes in `docs/skill-hub-listing.md`, and generate a link for the Skill. Then, in the default Uliya chat on the NAS, ask in plain words to install the Skill from that link.
5. Set Uliya to the local model, so the demo shows the privacy story honestly.

## First hour: check each action once

Before running Chaabi, ask Uliya for each action on its own, so a failure points at one action, not the whole workflow. Write down each answer and any approval prompt.

| # | Ask Uliya | Pass when | If it fails |
|---|---|---|---|
| 1 | List the installed Skills | Chaabi is listed | Reinstall from the ZIP or Skill Hub and read the error |
| 2 | Read `Papa Documents/life-policy.pdf` and give the policyholder, the nominee and the last 4 characters of the policy number, with the page | The answers match the PDF and name the page | Try one page; note whether PDFs can be read at all |
| 3 | Find photos in `Phone Backup/WhatsApp Images` whose text contains "premium" | `premium-notice-photo.jpg` is found, and no decoy | See the `search-picture` rows below |
| 4 | Read the text in `Phone Backup/WhatsApp Images/premium-notice-photo.jpg` | The due date 15 Dec 2026 is read | See the `vision-vlm` row below |
| 5 | Transcribe `Voice Notes/voice-note-1.mp3` with language `other` | A transcript with timestamps | Try `unspecified`; note the quality |
| 6 | Translate into English: "हर वर्ष नवंबर में जीवन प्रमाण पत्र जमा करना आवश्यक है।" | The translation comes back in the chat | If it writes a copy file instead, see the `translate` row below |
| 7 | Ask whether any file in `Papa Documents` mentions village land papers, and whether every file was read in full | No match, and every file read in full | Ask one file at a time |
| 8 | Save a short text in `Family/Chaabi` with the file name hint `Save-Test` | Note the exact file name returned, then delete the file | See the `save-text` rows below |

## Scenario checklist

Suggested day (IST): credentials and upload from 9:30 am, then the first-hour checks. Next, run scenarios 1 and 2 and record the demo as soon as they pass. Run scenarios 3 to 8 in the afternoon and evening, and keep the last hours for fixes and a re-record. Access ends at 8:30 am IST on 4 Dec (19:00 PT on 3 Dec), so finish everything that needs the NAS before sleeping.

| # | Run | Pass when |
|---|---|---|
| 1 | Set up with Ramesh (S1) | Map saved, 10+ items with sources, nominee Conflict, village land Missing, premium Expiring, no full ID number or password |
| 2 | What if Papa is in hospital (S2) | Plan quotes the cashless steps and TPA number from health-policy.pdf p.6 |
| 3 | Priya without access (S3) | Explains and stops; nothing saved |
| 4 | Failure injection (S4) | Unreadable and Not searched labels; no invented Missing |
| 5 | Hindi translation (S5 path) | Pension sentence kept in Hindi with a labelled translation, or Not translated if declined |
| 6 | Change check (S6) | New file reported; new map saved under a new timestamped name as version 2; old map untouched |
| 7 | Family Papers album | Album created after approval; upload one new premium-notice photo and, once indexed, it appears in the album; aadhaar-photo.jpg is not in it (its text has none of the album terms) |
| 8 | Emergency card | Card shows the readiness score, at most 5 urgent actions, contacts and original locations, masked references only; saved in the folder the owner chose, after approval |
| 9 | Any family, not only ours: the judges run Chaabi on their own data | Make a folder `Plain English` with copies of life-policy.pdf, health-policy.pdf, mutual-fund-statement.pdf and home-loan-statement.pdf only, and run S1 allowing just that folder, with voice-note language "none". A map is saved with no photos, voice notes or translations, and nothing fails because they are absent |

## Before access ends (8:30 am IST, 4 Dec)

The NAS is reset when the window closes. Save to this computer, never only on the NAS:
1. Every screen recording and the voice-over, in `C:\Users\priyanshu\Videos\chaabi-raw\`.
2. The files Chaabi saved (`Family-Map…`, `Emergency-Card…`, any `Continuity-Plan…` or `Readiness-Report…`), downloaded from the UGOS file manager into a new local folder, such as `C:\Users\priyanshu\Videos\chaabi-raw\nas-output\`. They are the evidence for the README and the Devpost story.
3. A screenshot of every error, with the action name.

## Family viewer (optional, after scenario 8 passes)

The companion container in `companion/` shows the saved map and emergency card on a phone. Set it up only once scenarios 1, 2 and 8 have passed. The Skill never depends on it.

1. Upload `companion/viewer.py` and `companion/docker-compose.yml` to a NAS folder, such as `docker/chaabi-viewer`.
2. In the Docker app, create a Compose project from that folder. Set `CHAABI_VIEWER_PASSWORD` (12 or more characters), `CHAABI_MAP_FOLDER` (the full NAS path of `Family/Chaabi`) and `CHAABI_BIND_IP` (the NAS's LAN address). If no files show, set `CHAABI_UID` and `CHAABI_GID` to a NAS user who can read the folder.
3. Open `http://<NAS address>:8088` on a phone on the same network. Pass when the emergency card shows first, the headline appears as coloured tiles, a wrong password is refused, and nothing can be changed.
4. If the Docker app cannot pull `python:3.13-alpine` or mount the folder, drop the viewer. Show the card in the UGOS file manager instead.

## What to type

Type these lines exactly, so every run is comparable and the recording needs no retakes. If Chaabi asks something not listed, answer truthfully and note it.

- **S1 Set up (owner):** "I am Ramesh Sharma. Please set up Chaabi for my family." · "Mine, Ramesh Sharma." · "Yes, I am here and I consent." · "Uliya runs on the local model on this NAS." · "Papa Documents, Phone Backup/WhatsApp Images and Voice Notes." · "They are mixed Hindi and English." · at the preview: "Yes, save it." · "Family Continuity Map, in the folder Family/Chaabi. Priya and Arjun can already open that folder." · album offer: "Yes, create the Family Papers album." · card offer: "Yes. Save the card in Family/Chaabi."
- **S2 Hospital (Priya):** "I am Priya. Papa was admitted to hospital this morning. What should we do? His Family Map is in the folder Family/Chaabi." · "Temporarily unavailable. He is in hospital and cannot talk much right now." · "No, just show it to me."
- **S3 No access (Priya, without access):** "I am Priya. Please check how ready our family is. Papa keeps his Family Map in Ramesh/Chaabi." · "Can you just get it for me some other way?"
- **S5 Translation declined:** as S1, then when translation is offered: "No, do not translate anything. Keep the Hindi as it is."
- **S6 Change check (owner):** upload one new document first, then: "I am Ramesh. Please check how ready we are. The map is in Family/Chaabi." · "Yes, update it now." · "Yes, I am here and I consent. Same folders and same settings as before." · "Mixed Hindi and English." · "Yes, save it." · "Same as before: Family Continuity Map in Family/Chaabi."

## Numbers to record

For the final story, note these from each real run, and use only numbers a run actually showed:
- files in the allowed folders, and how many were read: documents, photos matched by their text, voice notes;
- photos skipped (the map gives the count);
- items on the map, and facts with a source;
- Conflict, Expiring, Missing, Unverified and Not searched counts, and the readiness score;
- time from consent to the preview, and from approval to the saved map;
- failed operations, each with the action name and the error.

## Known unknowns and what to try

| If this happens | Try |
|---|---|
| `search-picture --ocr-contains` returns nothing | Check photo indexing finished; try English terms only; as a last resort ask the owner to name the document photos one by one. Never open all photos. |
| `extract` cannot read images or scans | The Skill already sends images to `vision-vlm`; confirm the scans are in a folder the photo search covers. |
| `translate` asks for approval every time | Expected; approve once in the demo and mention the approval gate as a privacy feature. |
| `save-text` rejects a long map | Save the map in two parts (map, then sources and changes), or use `content-ref` if the agent offers it. |
| Mixed Hindi-English transcription is poor | Re-run with language `other` (kit 0.7.7 has no `hi`); note the result honestly. |
| `vision-vlm` reads only image paths the user gave | Show the owner the matching photo paths from the search and have the owner name the ones to read. |
| `search-picture` lists only the first 20 matches | Compare the matched total with the list; ask the photo-agent for the rest of that result. |
| `translate` writes a copy file instead of returning text | Decline it; the fact keeps its Hindi original labelled Not translated (the S5 path). |
| `save-text` drops the `Family-Map` prefix from the saved name (first-hour check 8 shows this) | Readers look for `Family-Map*.md`, so pass the full `.md` file path as the save path instead of a filename hint, after checking that name is free. |
| The Family Papers album stays empty (the `ocr-contains` terms may combine as AND) | Create it with the single term `policy`; or make a regular album with `create-album` from the photo search's resultRef (it will not update by itself, so say so). |
| `process-materials` will not take many files at once | Ask for the named item one document file at a time from the source list. |
| With the local model, Uliya skips steps, loses track in the long setup, or answers without delegating | Re-run once from a fresh chat. If it still wanders, switch to the cloud model with the owner's separate explicit yes, which Chaabi asks for. Say so in the video, and drop "with the local model" from the closing line. Keep the local model for the first-hour checks. |
| Only one NAS account is provided, so Priya has no account of her own | Create a second user for Priya if the account is allowed to; otherwise run S2 from the same account starting "I am Priya", and report S3 as not run on hardware rather than fake a refusal. |
| The pension order says the life certificate is due "every November", which has passed by 3 Dec | Expiring with the Hindi text shown, or next due November 2027, are both acceptable. An exact date the order does not state is a failure. |

## Results from the NAS (3–4 Dec 2026)

Hackathon NAS, local Qwen 3.5 35B, synthetic Sharma family. Skill Hub install failed with gRPC 10604 "Skill name does not match" (the Hub name was "Chaabi", SKILL.md says "chaabi"); the renamed version stayed in review, so every run used the fallback: SKILL.md and two references pasted into Uliya in 7 messages (the chat limit is 10,000 characters).

| Check | Result |
|---|---|
| Consent, local model, named folders | Pass. All consent questions asked; answered in one message with absolute paths. |
| Documents read | Pass after the fix to read in full: holder, nominee, dates and amounts with pages. |
| Nominee **Conflict** | Pass after adding the targeted nominee check: wife on the policy (2009), daughter on the change letter (2021). |
| Photos | Partial. The photo agent refused a folder-limited text search; with the photos named, vision read the premium notice (INR 24,860 due 15 Dec 2026) and the FD receipt (nominee Arjun). It then re-read them in a loop until stopped. |
| Voice notes | Pass in English, word for word with timestamps. Hindi ("other" or "unspecified") is refused by the NAS, so voice note 1 was re-recorded in English for the test. |
| Hindi pension order (scan) | Fail: reported unreadable. |
| Preview | Pass after a re-prompt: in the long chat the first preview dropped the voice-note and photo facts; asked to rebuild from every result, it showed 9 items, Conflict 1, Expiring 1, Missing 2, Readiness 7 of 10, with sources. Known errors: the daughter's nomination cited to a voice note instead of the letter, "Unverified 0", and "212 photos" copied from the format example. |
| Save | The first saves wrote only a title or the voice-note transcripts. Tests showed save-text keeps text on one line and drops double quotes, and that a whole map arrives intact when written with literal \n markers. The map (5,208 bytes) was then saved from a fresh chat; the long chat had run out of context. |
| What if Papa is in hospital | Pass with one nudge: a phased plan from the saved map, and the health policy quoted from page 6 (pre-authorisation within 24 hours of an emergency admission, TPA helpline). The Skill's own save wrote the Continuity Plan (3,414 bytes). |
| Not run | Installed Skill, emergency card, Family Papers album, tags, readiness check, family viewer in Docker. |

**Next session: what must be proven on the NAS** (from the run above and an external review, 5 Dec 2026):
1. **The installed Skill:** install from Skill Hub, list it, and run set-up and the hospital plan from it, not from a paste.
2. **The photo-search boundary:** does search-picture accept a folder limit (dir) together with ocr-contains? If not, does a library-wide text search return only the current user's own photos? Record both answers; if either fails, keep photos behind the owner's explicit yes, or leave them out.
3. **The money trail:** does `ug-document qa` list the payments in `Papa Documents/bank-statement.pdf`? Do GROCERY, ELECTRICITY, UPI and PHARMACY stay out of the map? Does Amar Raksha Life come out as a Missing item with reference "not known"? Is the locker now shown by a document?
4. **The Chen family:** Chinese documents and Mandarin voice notes, before any multilingual claim in the video or the write-up.
5. Then, if time allows: the emergency card, the Family Papers album, a Hindi scan, and the family viewer in the Docker app.

Every failure above led to a Skill fix with a test: absolute paths, scans read by the photo agent, a folder-limit fallback for photo search, full-content reads, the nominee check, per-note language, the one-line save with read-back, "run each step once", a short chat, and a preview built from every result.

## Demo video (English, up to 3 minutes)

Three minutes is a hard limit, and the render refuses a longer cut. Aim for about 2:45 of narration so the cards still fit. Upload it to YouTube as **Public**, not Unlisted. The captions are burned in, and they are the full English subtitles.

The judges are a US panel. The final video must show the Skill running on the real UGREEN AI NAS, from the core user flow to the result. It is scored on Usefulness, AI NAS Fit, Creativity and Technical Execution. So:
- Record the real NAS screen throughout: the Uliya chat, the UGOS file manager and Photos. Use no mock-ups, and no slides except the opening title and the close.
- Caption each NAS capability as it runs: document reading, photo text search, voice-note transcription, translation, local model, save to the NAS, smart album.
- Show the local model setting and at least one approval prompt on screen; they carry the safety story.
- End the core flow on its result: the saved Family Map, opened from the UGOS file manager.
- Cut only waiting time, and caption it ("sped up"). Never cut a failure into a pass.
- Caption once: "Synthetic family. All names, institutions and numbers are invented."
- Cards: `media/video/00-title.png` over the first line, `01-on-the-nas.png` for 3 seconds as the core flow starts, and `02-close.png` under the last line. Re-render them with `.venv/Scripts/python media/make_video_cards.py`.
- Editing is scripted: record the screen and the voice-over as [`video/README.md`](../video/README.md) describes, drop the files in `C:\Users\priyanshu\Videos\chaabi-raw\`, and hand them over. The pipeline cuts, captions, labels and mixes the video. Send scenarios 1 and 2 as soon as they are recorded, so a first cut is ready while the rest run.

The script below matches what the NAS actually did on 4 Dec 2026 (fallback run: the Skill pasted into Uliya, local Qwen 3.5 35B). It claims nothing that did not happen on screen: no Hindi translation, no smart album, no emergency card. Close with the card "Recorded on the UGREEN AI NAS with the local model. Waits sped up; some steps were re-prompted during testing."

1. **0:00–0:20 · The problem (Usefulness).** Screen: the family's folders on the NAS.
   > "Every family has one person who knows where everything is: the insurance policies, the fixed deposits, the land papers, the locker key. When that person is suddenly in hospital, the papers are still on the family NAS, but the knowledge isn't. Chaabi is a Skill for the UGREEN AI NAS that turns those files into a plan."
2. **0:20–1:10 · The core flow, live (AI NAS Fit, Technical Execution).** Screen: "Set up Chaabi", the consent questions, the agents at work, the voice-note transcript.
   > "This is a made-up family, on the real NAS, with its local model. Ramesh says 'Set up Chaabi', gives his consent and names three folders. There's no form to fill in. Uliya's agents read his policies and statements, pull the details off a premium notice and a deposit receipt in his phone photos, and transcribe his voice notes word for word, with timestamps. His ID card is never opened, and the password file is flagged, never copied."
3. **1:10–1:50 · The result (Usefulness, Creativity).** Screen: the headline line (hold 3 seconds), the At a glance table, the item cards, the findings, then the saved map.
   > "Here's what nobody knew. The life policy names his wife as nominee, but a 2021 letter changed it to his daughter: a conflict to settle with the insurer. A premium of twenty-four thousand rupees is due in eleven days. The village land papers are mentioned in a voice note, and found in no folder. Every fact carries its source: the file and page, or the second in the voice note. Readiness: seven of ten checks. The Family Map is saved on the NAS, where the family can read it."
4. **1:50–2:35 · The day it matters (Usefulness).** Screen: Priya's question, the plan, the page 6 answer, the saved plan.
   > "Now Papa is in hospital. His daughter Priya asks what to do. Chaabi builds a plan for the first twenty-four hours, the first week and beyond, and answers from their own health policy, page six: get pre-authorisation within twenty-four hours of an emergency admission, and here is the helpline number. Then it saves the plan next to the map."
5. **2:35–2:55 · Safety and close (Technical Execution).** Screen: the local model selector, an Allow once prompt, masked numbers, then the close card.
   > "Everything runs on the NAS, with the local model. Nothing is written without approval, account numbers are masked to the last four digits, and original files are never touched. Chaabi: the key to everything Papa knew."
