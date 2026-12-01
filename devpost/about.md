## Inspiration

In most families, one person knows where everything is: the insurance policies and who the nominee is, the fixed deposits, the property deed in the bank locker, the pension order, which agent to call. When that person is in hospital, losing their memory, or gone, the family usually still has the papers. What they lose is the context that makes the papers useful.

The cost is real. In India, where I built Chaabi, more than ₹72,000 crore (roughly US$8 billion) sits unclaimed in the RBI's Depositor Education and Awareness Fund (Rajya Sabha reply, January 2026). Government recovery portals exist, but they only help if you already know what to search for.

Family-vault apps try to solve this by asking someone to type everything in. That is exactly the person who never gets round to it. So I wanted something that needs **zero forms**: it should read what the family already keeps on its NAS and build the picture from that.

## What it does

**Chaabi** (चाबी, Hindi for "key") is a Uliya Skill for UGREEN AI NAS with three conversations:

1. **Set up, with the owner.** After consent, it reads only the folders the owner names: documents, scans, phone photos (found by their indexed text, so personal photos are never opened) and voice notes. It extracts facts with identifiers masked to the last 4 characters, transcribes the owner's voice, translates Hindi while keeping the original, cross-checks documents about the same item, and saves an approved **Family Map**.
2. **Check our readiness.** It reports conflicts, deadlines about to pass, papers that are mentioned but missing, facts that only a voice note supports, and what changed since the last map.
3. **What if someone is unavailable?** For a hospital stay, long-term memory loss, or a death, it builds a plan for the first 24 hours, week, 30 days and later. Each step quotes the family's own documents, such as the cashless-claim steps and TPA helpline from page 6 of their own health policy, and is kept separate from general guidance.

Every fact is labelled **Verified**, **Unverified**, **Conflict** or **Missing** and linked to its source file and page, or to the voice-note timestamp.

New for the finals:
- **A headline and a readiness score.** Every preview, map and report opens with one line in a fixed format: "Found [items] items in [files] files · Conflict [n] · Expiring [n] · Missing [n] · Unverified [n] · Readiness: [passed] of [checks] checks · [photos] photos left unopened". Below it are the 3 fixes that would raise the score most.
- **An emergency card.** The Family Map is for understanding; the emergency card is for the moment you don't have time to understand. One "If something happens to Ramesh" page of urgent actions, contacts and where the originals are, short enough to read on a phone and saved only after the owner approves it.
- **A Family Papers album.** A smart photo album that takes in new document photos matching its terms as the NAS indexes them. It never searches for identity terms, and the owner reviews it once.
- **Any family's papers.** Built in India, it now reads US-style papers too: beneficiaries as well as nominees, a 401(k) or an IRA, a mortgage, a safe deposit box. Voice notes can be in English, Chinese, German, Japanese, Hindi or a mix. A setup and usage guide ships inside the Skill package.
- **A family viewer.** An optional companion container for the NAS Docker app shows the saved map and emergency card on any phone at home. It is read-only and password-protected, it uses only the Python standard library, and it loads nothing from outside the home network.

## How I built it

- **Started from UGREEN's Skill Developer Package** (uliya-skill-kit 0.7.3 in Round 1, 0.7.7 for the finals). I read its capability catalog and the source of its static checker, so the Skill uses only real actions and follows the checker's exact rules.
- **Moved to kit 0.7.7 for the finals.** I compared the two catalogs action by action. `collect-evidence` was gone, transcription now needs a language, and translation takes its text in the query. I rewrote those steps test-first and added a test that checks every action the Skill names against the 84-action catalog, because the official checker does not.
- **Designed privacy first.** I mapped every rule to a clause of UGREEN's Skill Content Safety Guidelines:
  - the owner's consent comes before anything is read;
  - a cloud model (or a "not sure") needs a separate explicit yes;
  - only the folders the owner names are read;
  - nothing is copied that should not be (passwords, PINs, OTPs);
  - originals are read-only, and every map is a new version.
- **Wrote the Skill as pure Markdown:** `SKILL.md` plus five references, including a 21-operation execution contract that fixes preconditions, approvals and recovery for every step. The Skill delegates to UGREEN's file-, photo-, document- and knowledge-agents.
- **Built a synthetic test family, the Sharmas.** A Python generator renders realistic documents with Playwright: policies, a Hindi pension order, "phone photos" of premium notices, a passwords file, an ID card, 30 decoy photos and two voice notes. Every institution is fictional and every page is watermarked SAMPLE.
- **Rehearsed without a NAS.** Round 1 has no hardware, so I built a rehearsal harness. A fresh AI agent plays the Uliya runtime, follows the Skill literally, and gets scripted responses from the NAS agents. Deterministic pytest checks then verify the output: no full ID numbers, no passwords, the right findings, and consent before any file is read. There are six scenarios, and the suite now has 98 automated tests.
- **Finished with an independent review.** A separate reviewer checked the whole build, and I fixed every important finding test-first.

## Challenges I ran into

- **No NAS until the finals.** The rehearsal harness was my answer. It turned "it should work" into something I could test.
- **The rehearsals found real bugs:**
  - the Hindi pension scan sat in a documents folder that the photo search never covered;
  - an Aadhaar photo was being sent to the vision model even though only its location was needed;
  - a second save on the same day could have collided with the first map;
  - a missing will was never flagged;
  - every card was flagged "paper original not found", which buried the real findings.
- **Honesty about privacy.** The Skill cannot verify whether Uliya runs a local or a cloud model, so it does not pretend to. It asks, explains what a cloud model would receive, and requires explicit consent.
- **"Missing" has to mean missing.** If a search fails, the item is labelled *Not searched*, never *Missing*. Otherwise a family could be told a deed is lost when the Skill simply could not look.

## Accomplishments that I'm proud of

- Chaabi was selected as one of the **top 30 finalists**.
- The package passes UGREEN's official checker with **0 errors and 0 warnings**.
- The best moment in the rehearsals: the owner says in a voice note that the village land papers are with his brother-in-law. Chaabi searches every shared folder, finds nothing, and flags it, before anyone needs those papers.

## What I learned

- In AI orchestration, the hard part is not the happy path but failure handling. What does the Skill say when a folder is offline, a scan is unreadable, or a translation is declined? Writing that contract first made everything else simpler.
- Privacy is a design input, not a disclaimer: minimum data, masked identifiers, consent before reading, and labelled uncertainty.

## What's next for Chaabi

- Run all eight scenarios on a real UGREEN AI NAS during the finals, and report plainly what held up and what did not: photo text search, scan extraction, translation approval, mixed Hindi-English transcription and save naming.
- Re-process only the files that changed, and track photo modification dates.
- Add more Indian languages, starting with Kannada and Tamil.
