<p align="center"><img src="media/00-banner.png" alt="Chaabi (चाबी): the key to everything Papa knew. Example findings: two nominees on one life policy, village land papers mentioned in a voice note but found in no folder, and a premium due in 12 days." width="100%"></p>

<h3 align="center">When the one person who knows where everything is can't tell you,<br>Chaabi reads what the family already keeps, and shows what exists, what's missing, and what to do.</h3>

<p align="center">
A Skill for the <b>UGREEN AI NAS</b> · <b>Top-30 finalist</b>, UGREEN AI NAS Hackathon 2026 (Open Innovation)<br>
<b>Installed from Skill Hub and tested on a real UGREEN AI NAS with its local model.</b> No forms to fill in. Designed for the local model; a cloud model is optional and needs separate, explicit consent.<br>
<a href="https://youtu.be/vIzXboy1LQw"><b>Watch the demo video</b></a> · <a href="#tested-on-a-real-ugreen-ai-nas">See it on the NAS</a> · <a href="#install">Install</a> · <a href="#how-it-uses-the-nas">How it uses the NAS</a> · <a href="#privacy-by-design">Privacy</a> · <a href="#for-developers">For developers</a>
</p>

---

## The problem

In most families, one person knows where the insurance policies, bank deposits, property deeds and pension papers are, who the nominees are, and which key is with whom. When that person is suddenly in hospital, losing their memory, or gone, the family still has the papers. What it loses is the context that makes them useful.

The cost is real. In India, where Chaabi was built, more than ₹72,000 crore (roughly US$8 billion) sits unclaimed in the RBI's Depositor Education and Awareness Fund (Rajya Sabha reply, January 2026). Family-vault apps ask someone to type everything in, and that is exactly the person who never gets round to it.

**Chaabi is zero-form.** It reads the documents, document photos and voice notes already on the family's NAS, and builds the picture from them.

## What it does

| Conversation | Who runs it | What the family gets |
|---|---|---|
| **1. Set up Chaabi** | The owner, after consent | An approved, versioned **Family Map** of every policy, account, property paper, pension, loan and contact, with where each paper original is kept |
| **2. Check our readiness** | The owner or a permitted family member | Conflicts, deadlines within 30 days, papers mentioned but missing, facts only a voice note supports, and what changed |
| **3. What if someone is unavailable?** | A permitted family member | A plan for the first 24 hours, week, 30 days and later, quoting the family's own documents |

What a first run finds in the synthetic Sharma family:
- **Conflict:** two different nominees for the same life policy, one on the policy and one on a later letter.
- **Missing:** village land papers that Papa mentions in a voice note, found in no shared folder.
- **Expiring:** a premium due in 12 days.
- **Gap:** no will, and a mutual fund with no nominee, "not found in the folders you shared".

Every fact is labelled **Verified**, **Unverified**, **Conflict** or **Missing**, and points to its source file and page, or to the moment in the voice note. Every preview, map and report opens with one **headline line** and a **readiness score** ("Readiness: N of M checks"), followed by the fixes that would raise it most.

Also built for the finals:
- **Follow the money:** a search can only find papers that exist, but the money families lose is in the assets nobody knew about. Chaabi reads the bank statements already on the NAS and matches each payment to or from an insurer, locker, fund, loan or pension against the papers it found. A payment with no paper behind it becomes a Missing item, and shopping, bills, transfers to or from people and medical payments stay out of the map. On the NAS on 14 Dec 2026, a yearly ₹18,400 premium to Amar Raksha Life matched no policy and no voice note and became a Missing item: a life policy nobody knew about. The locker rent confirmed the bank locker Papa mentions, and the grocery line stayed out. That step was re-prompted once to read the statement with the right action.
- **Family viewer:** an optional [companion container](companion/README.md) for the NAS Docker app that shows the map and card on any phone at home. Phone numbers are tap-to-call, and it is read-only and password-protected. It already opens the map saved on the real NAS (below).
- **Emergency card:** the Family Map is for understanding; the emergency card is for the moment you don't have time to understand. One "If something happens to…" page of urgent actions, contacts and where the originals are, saved only after the owner approves it. *Built and rehearsed; not yet run on the NAS.*
- **Family Papers album:** a smart photo album that takes in new document photos matching its terms as the NAS indexes them. It never searches for identity terms. *Built and rehearsed; not yet run on the NAS.*
- **Any family's papers:** a nominee or a beneficiary, a PPF or a 401(k), a home loan or a mortgage. The NAS transcription accepts English, Chinese, German and Japanese (English is tested on the NAS so far); a note in another language is marked Not transcribed and the rest carry on. A non-English sentence in a document keeps its original next to the translation.

## Tested on a real UGREEN AI NAS

**14 December 2026, installed from Skill Hub.** Chaabi was installed as `49518746/chaabi-family-map` (version 2.0.0) with one sentence to Uliya, and ran on the hackathon's UGREEN AI NAS with its **local Qwen 3.5 35B model**. The synthetic Sharma family's three folders held 11 documents, 36 photos and 2 voice notes. The [demo video](https://youtu.be/vIzXboy1LQw) is recorded from this run.

<p align="center"><a href="https://youtu.be/vIzXboy1LQw"><img src="media/video/00-title.png" alt="Watch the Chaabi demo video on YouTube, recorded on a real UGREEN AI NAS" width="70%"></a></p>

**What it found, on its own files:**
- **Conflict:** the life policy names his wife as nominee; a 2021 letter changed it to his daughter.
- **Expiring:** a premium of INR 24,860 due on 26 Dec 2026, 12 days away, read from a phone photo of the notice.
- **Missing, found by following the money:** the bank statement shows a yearly INR 18,400 premium to Amar Raksha Life, an insurer that no paper mentions.
- **Missing:** village land papers that a voice note says are kept with Suresh, found in no folder.
- **Gap:** a mutual fund with no registered nominee.
- **Read and translated:** a pension order scanned in Hindi, with the original sentence kept next to the translation, and both voice notes transcribed.
- **Safe:** the password file was flagged and never read, the ID card photo was never opened, and account numbers show only their last 4 digits.

Before anything was saved, the preview showed the headline and a readiness score of 11 of 15 checks. Ramesh approved the map, and it was saved in `Family/Chaabi` on the NAS. Then Priya, his daughter, asked what to do now that Papa is in hospital. Chaabi read the saved map, built a plan for the first 24 hours, week and month, and asked the family's own health policy: pre-authorisation within 24 hours of an emergency admission, 48 hours for a planned one, and the TPA helpline.

**What still needed a nudge on 14 Dec:**
- Set-up is one long chat, and the local model sometimes stalled or repeated itself, so several steps were re-prompted by hand. Near the end the chat began to loop, and the approved map was saved from a fresh chat.
- The photo search limited to the named folders found no photos. After Ramesh named the photo files, the photo agent found them with a keyword search of the whole photo library. Only those five photos were read, and the ID card was never opened.
- The money-trail step first used the wrong document action and was re-prompted to ask the statement directly.
- The translate action wrote a translated draft copy as a new file. The original was untouched, but Chaabi only needs the translation in the chat.
- The preview's counts did not all match its own findings: it said 2 conflicts and 2 gaps where the findings, and the saved map, list 1 of each.
- In the hospital chat, Chaabi asked the health policy only after a nudge, and labelled the claim steps "page 5 of 6" although pre-authorisation is on page 6.

**Earlier run, 3–4 December 2026.** Before the Skill could be installed from Skill Hub (a naming check, since fixed), it ran by pasting its instructions into Uliya. These screenshots are from that run.

<table>
<tr>
<td width="50%"><img src="media/nas-01-family-map-preview.png" alt="The Family Map preview in Uliya on the NAS: the headline line 'Found 9 items in 8 files · Conflict 1 · Expiring 1 · Missing 2 · Readiness: 7 of 10 checks' and the At a glance table with a nominee conflict on the life policy"></td>
<td width="50%"><img src="media/nas-02-hospital-plan.png" alt="The hospital plan in Uliya on the NAS: cashless claim steps quoted from page 6 of the family's health policy, with pre-authorisation within 24 hours of an emergency admission and the TPA helpline"></td>
</tr>
<tr>
<td><sub><b>"Set up Chaabi."</b> The Family Map preview, built by Uliya's agents from the family's own files.</sub></td>
<td><sub><b>"Papa is in hospital. What should we do?"</b> The plan quotes their own health policy, page 6.</sub></td>
</tr>
</table>

<p align="center"><img src="media/nas-03-saved-map-viewer.png" alt="The Family Map file saved on the NAS, opened unedited in Chaabi's family viewer on two phones, with coloured Conflict, Expiring, Missing and Gap labels" width="85%"></p>

That run found the same nominee conflict, premium, village land and mutual fund gap, and saved the approved map and a Continuity Plan on the NAS. It also showed where a long chat on a local model needs help. Each problem it exposed is fixed in the Skill and covered by a test: absolute folder paths up front, a dedicated nominee check, a photo-search fallback, a save that carries the whole text and reads it back, "run each step once", and a preview built from every result. The full record is in [`docs/finalist-day.md`](docs/finalist-day.md#results-from-the-nas-34-dec-2026).

## See it in the design

<table>
<tr>
<td width="50%"><img src="media/04-family-map.png" alt="The Family Map: a table of items, each with a masked reference and a status label, with a nominee conflict and a missing paper explained below"></td>
<td width="50%"><img src="media/05-what-if-plan.png" alt="A plan for the first 24 hours after Papa is admitted to hospital, quoting page 6 of the family's own health policy"></td>
</tr>
<tr>
<td><sub><b>The Family Map.</b> Every fact labelled and linked to its source.</sub></td>
<td><sub><b>"What if Papa is in hospital?"</b> The plan quotes their own policy, page 6.</sub></td>
</tr>
<tr>
<td><img src="media/08-family-viewer.png" alt="The family viewer on two phones: the emergency card with tap-to-call numbers, and the Family Map with coloured problem counts"></td>
<td><img src="media/06-privacy.png" alt="Six privacy rules: owner consent first, local model recommended, only named folders, masked identifiers, read-only and versioned, no workaround"></td>
</tr>
<tr>
<td><sub><b>On every phone at home.</b> The optional family viewer.</sub></td>
<td><sub><b>Private by design.</b> Every rule maps to a UGREEN guideline clause.</sub></td>
</tr>
</table>

## How it uses the NAS

Chaabi is pure Markdown. It does no work itself: every step is delegated to UGREEN's own AI agents on the family's NAS.

| NAS agent | Actions Chaabi calls | What for |
|---|---|---|
| file-agent | `ug-filesystem` find, stat, cat · `ug-filemgr` tag-get-by-name, tag-add-file | Find documents and voice notes in only the folders the owner names, confirm every save, read the latest map, optional tags |
| photo-agent | `ug-photo` search-picture, vision-vlm, vision-ocr, create-album-condition | Find document photos by their indexed text, read only those, keep the Family Papers album |
| document-agent | `ug-document` extract, reconcile, translate, qa | Read policies and deeds, cross-check the same policy, translate, quote the family's own document |
| knowledge-agent | `ug-knowledge` audio-transcription, process-materials, save-text | Transcribe voice notes, search for papers that were mentioned, save each map as a new version |

A test checks every action the Skill names against UGREEN's 84-action capability catalog, and the official kit checker passes with 0 errors and 0 warnings.

## Privacy by design

- **Owner consent first.** A cloud model, or a "not sure" answer, needs a separate explicit yes; the local model is recommended.
- **Only the folders the owner names.** Chaabi asks the NAS photo text index for document photos in the named folders only. If the NAS cannot limit that search, Chaabi asks the owner before searching his whole photo library, keeps only matches inside the named folders, and opens nothing else. An identity image is recorded by location only.
- **Masked and minimal.** Identifiers show only their last 4 characters (`XXXX-4821`). Passwords, PINs and OTPs are never copied.
- **Original files are never edited.** Every map is a new version, and nothing is overwritten.
- **Never grants, changes or works around access.** No access means it explains and stops.
- **Every rule maps to a clause** of UGREEN's Skill Content Safety and Publishing Guidelines. See [`docs/rules-audit.md`](docs/rules-audit.md).
- **Misuse inside the family** is the real risk for a map like this. [`docs/threat-model.md`](docs/threat-model.md) covers who could misuse it, how each risk is bounded, and what Chaabi cannot do.

## Install

1. **From Skill Hub:** Chaabi is published as `49518746/chaabi-family-map`. In Uliya, say:

   ```text
   Please install 49518746/chaabi-family-map according to https://api.ugnas.com/api/system/install/ugreen-skillhub.md
   ```

   Or upload `dist/chaabi.zip` (built below) as a Skill.
2. Follow the [setup and usage guide](skill/chaabi-family-map/references/setup-and-usage.md), which ships inside the package: arrange the folders, let the photo library finish indexing, and say **"Set up Chaabi for my family"**. Keep Uliya on the local model.
3. Optionally, run the [family viewer](companion/README.md) from the NAS Docker app.

## For developers

Requirements: Windows, macOS or Linux; Python 3.13; Node.js 18+; Git.

1. Install the development environment. On Windows the venv's Python is `.venv/Scripts/python`; on macOS and Linux it is `.venv/bin/python`.

   ```bash
   python -m venv .venv
   .venv/Scripts/python -m pip install -r requirements-dev.txt
   .venv/Scripts/python -m playwright install chromium
   ```

2. Get the official UGREEN Skill Developer Package (`uliya-skill-kit-0.8.0-en.zip`, capability catalog 2.2.0; 0.7.7 from the [hackathon starter kit](https://ai.ugreen.com/pages/hackathon-starter-kit) gives the same results except the line-ending check) and unzip it to `~/tools/uliya-skill-kit`, or point `UGREEN_KIT_DIR` at wherever you put it.

3. Run the tests and the official checker:

   ```bash
   .venv/Scripts/python -m pytest -q
   node ~/tools/uliya-skill-kit/scripts/check-skill.mjs skill/chaabi-family-map
   ```

   Expected: all tests pass, and the checker reports `"status": "static-pass"` with 0 errors and 0 warnings.

4. Build the submission files:

   ```bash
   .venv/Scripts/python scripts/build_zip.py      # dist/chaabi.zip
   .venv/Scripts/python proposal/build_pdf.py     # proposal/chaabi-proposal.pdf
   ```

5. Generate the synthetic family (optional; `--with-audio` uses edge-tts and needs a network connection):

   ```bash
   .venv/Scripts/python sample-family/generate.py --out sample-family/out --today 2026-12-03 --with-audio
   ```

6. Re-render the banner, gallery and demo-video cards (needs a network connection for the fonts):

   ```bash
   .venv/Scripts/python media/make_gallery.py
   .venv/Scripts/python media/make_video_cards.py
   ```

### Repository layout

```text
skill/chaabi-family-map/              The Skill package (Markdown only; this is what ships)
  SKILL.md                 Goal, inputs, capability evidence, workflow, completion and failure
  references/              Execution contract, Family Map format, situations guide,
                           privacy and consent, setup and usage, disclosures
companion/                 Optional family viewer container for the NAS Docker app (not part of the Skill package)
tests/                     pytest suite (package rules, kit checker, sample data, simulations, ZIP, viewer, proposal)
tests/simulations/         Rehearsal harness, six scenarios (S1-S6) and their recorded results
sample-family/             Generator for the synthetic Sharma family (HTML → Playwright → PDF/JPG, TTS voice notes)
scripts/build_zip.py       Builds dist/chaabi.zip (one top folder, sorted, fixed timestamps)
media/                     Banner, Devpost gallery and demo-video cards, and the scripts that render them
video/                     Demo-video pipeline: transcribe the voice-over, cut, caption and mix (see video/README.md)
proposal/                  Round 1 proposal (Markdown) and its PDF builder
devpost/                   Devpost project story and form checklist
docs/                      Design spec, implementation plan, rules audit, finalist-day run-book
```

## How it was rehearsed before the NAS

Round 1 provides no hardware, so Chaabi was first rehearsed in simulation. The real NAS runs [above](#tested-on-a-real-ugreen-ai-nas) supersede these rehearsals.

1. A fresh AI agent plays the Uliya runtime, following [`tests/simulations/harness.md`](tests/simulations/harness.md).
2. It reads `SKILL.md` literally and receives scripted results from the NAS agents. It never sees the tests.
3. Deterministic checks in `tests/test_simulations.py` then verify the recorded results: no full ID numbers or passwords, consent before any file is read, the right Conflict, Missing and Gap findings, and versioned saves.

| Scenario | What it proves |
|---|---|
| S1 Set up | Full map from the Sharma family; nominee Conflict; village land Missing; ID card never opened; headline line and readiness score; Family Papers album and emergency card saved |
| S2 What if Papa is in hospital | Plan quotes the cashless-claim steps and TPA number from the policy, p.6 |
| S3 No access | A family member without access is told why, and nothing else happens |
| S4 Failures | Offline folder, unreadable file and failed searches are labelled, never invented |
| S5 Translation declined | The Hindi original is kept and labelled Not translated |
| S6 Change check | A new file is detected, and a same-day update is saved as version 2 without touching version 1 |

S1 and S2 were re-run on 1 December 2026 against the current Skill (kit 0.7.7). The S1 re-run surfaced one real gap: the search for mentioned items could be handed a file holding passwords. That is now fixed in the Skill and covered by a test; the recorded S1 shows the run that found it. S3 to S6 are rehearsals of earlier drafts: they use the project's former name, Next of Kin, and predate kit 0.7.7. Runs on a real UGREEN AI NAS supersede all of them.

## Status

- **Round 1 package:** complete. 76 automated tests passed at submission, and the official kit checker reported static-pass with 0 errors and 0 warnings.
- **Finals:** selected as a top-30 finalist. The package passes kit 0.8.0 (capability catalog 2.2.0) with no errors or warnings, including its new line-ending check. It adds the headline line, readiness score, emergency card and Family Papers album, and it reads any family's papers, not only Indian ones. 137 automated tests pass, including one that checks every action the Skill names against that catalog.
- **Real NAS, 3–4 Dec 2026:** set-up and the hospital plan ran end to end on the hackathon NAS with the local model, and the map and plan were saved there ([details](#tested-on-a-real-ugreen-ai-nas)). The fixes from that run are in this version.
- **Real NAS, 14 Dec 2026:** installed from Skill Hub as `49518746/chaabi-family-map` (version 2.0.0). Set-up and the hospital plan ran with the local model, and the money trail, the Hindi scan and the readiness score worked on the NAS for the first time, with the re-prompts listed [above](#tested-on-a-real-ugreen-ai-nas). The [demo video](https://youtu.be/vIzXboy1LQw) is recorded from this run.
- **Still to validate on the NAS:** the emergency card, the Family Papers album, the family viewer inside the Docker app, a photo text search that stays inside the named folders, and a set-up that runs without re-prompts.
- **A second family, for any country:** the synthetic Chen family (陈家, Shanghai) has bilingual Chinese documents, a notarised will, named beneficiaries and two Mandarin voice notes. Chinese is one of the four languages the NAS transcription accepts, but this family has not yet run on the NAS, so Chaabi makes no multilingual claim beyond what the NAS has shown. Generate it with `sample-family/generate.py --family chen`.
- **Planned next:** split set-up into shorter conversations so a local model keeps its place, re-process only changed files, track photo modification dates, and add more Indian languages as the NAS speech models add them.

## Disclosures

- **The Skill package** contains no third-party code; it is original Markdown written for this hackathon.
- **Development tools** used only to build and test it: uliya-skill-kit 0.8.0 (UGREEN; 0.7.3 for Round 1, 0.7.7 for the NAS test day), Playwright (Apache-2.0), Pillow (MIT-CMU), pypdf (BSD-3-Clause), Markdown (BSD-3-Clause), pytest (MIT), edge-tts (LGPL-3.0).
- **Type:** the banner, gallery and video cards are set in Eczar (Rosetta, designed by Vaibhav Singh) and Mukta (Ek Type), both under the SIL Open Font License. They are loaded from Google Fonts only while the images render.
- **Companion viewer:** runs on the official `python:3.13-alpine` Docker image (Python Software Foundation License) and uses only the Python standard library.
- **AI tools:** Claude Code (Anthropic) was used for research, drafting, tests and synthetic data.
- **Data:** every person, institution and number in the sample family is invented.
- **Full list:** [`skill/chaabi-family-map/references/disclosures.md`](skill/chaabi-family-map/references/disclosures.md).

Chaabi is an organiser, not legal or financial advice, and it does not give anyone legal or financial authority.

## Author

Priyanshu Kumar Senapati. No licence has been chosen yet; all rights reserved.
