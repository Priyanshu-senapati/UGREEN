# Finalist day run-book (one full testing day, 12:00 am–11:59 pm PT)

The testing day runs 12:00 am–11:59 pm PT, which is 1:30 pm IST that day to 1:29 pm IST the next day. UGREEN confirms the date by email after the registration reply, then sends the NAS login and access instructions before the session. Access is through UGREEN Skill Hub with the whitelisted UGREEN Cloud account.

Final submission is due on Devpost by 30 Nov 2026, 11:45 pm PT (1 Dec, 1:15 pm IST), per the hackathon page. If the finalist email gives a different date, that date applies.

Goal for the day: install the Skill, run the six scenarios on real hardware, fix what breaks, and record the ≤3-minute demo before access ends.

## Before the day

1. Register a UGREEN Cloud account with the Devpost email, and reply to the finalist email with the project name and that email by 29 Nov, 12:00 pm PT (30 Nov, 1:30 am IST).
2. Regenerate the sample family dated for the test day: `.venv/Scripts/python sample-family/generate.py --out sample-family/out --today <test-day YYYY-MM-DD> --with-audio`. The premium notice then falls 12 days after the test day, so it is Expiring.
3. Rebuild and check the package: `.venv/Scripts/python scripts/build_zip.py`, then `node ~/tools/uliya-skill-kit/scripts/check-skill.mjs skill/chaabi`.
4. Have screen recording ready. Write the demo voice-over (English) in advance.

## Upload order on the NAS

1. Create the folders `Papa Documents`, `Phone Backup/WhatsApp Images`, `Voice Notes`, `Empty Folder` and `Family/Chaabi`.
2. Upload the generated files into the matching folders. Add the WhatsApp Images folder to the photo library so UGOS indexes the text in its photos, and wait for indexing to finish before running anything.
3. Install the Skill from `dist/chaabi.zip`, or through UGREEN Skill Hub if the access instructions say so. Then do one test save to see how `save-text` names the file (see Known unknowns).
4. Set Uliya to the local model, so the demo shows the privacy story honestly.

## Scenario checklist

Record the demo as soon as scenarios 1 and 2 pass, then run 3 to 6. Access ends at 11:59 pm PT (1:29 pm IST the next day).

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
| `save-text` drops the `Family-Map` prefix from the saved name (check this first, with one test save) | Readers look for `Family-Map*.md`, so pass the full `.md` file path as the save path instead of a filename hint, after checking that name is free. |
| The Family Papers album stays empty (the `ocr-contains` terms may combine as AND) | Create it with the single term `policy`; or make a regular album with `create-album` from the photo search's resultRef (it will not update by itself, so say so). |
| `process-materials` will not take many files at once | Ask for the named item one document file at a time from the source list. |

## Demo video (≤3 minutes, English)

1. **0:00–0:30 · The problem:** one person knows where everything is; the family has papers but not context.
2. **0:30–1:20 · Zero-form discovery:** run setup on the messy folders. Show the photo search finding the premium notice among the decoys, the Hindi pension order and the voice note.
3. **1:20–2:00 · The unexpected discovery:** show the nominee Conflict and the village land papers Missing (mentioned in the voice note, not in any folder), and the readiness score with its top 3 fixes.
4. **2:00–2:45 · The plan:** Priya asks what to do while Papa is in hospital; the plan quotes their own policy, page 6. Cut to the emergency card on a phone screen.
5. **2:45–3:00 · Close:** the Family Papers album collecting a new document photo by itself (if scenario 7 passed), privacy (local model, masked IDs, consent) and the tagline.
