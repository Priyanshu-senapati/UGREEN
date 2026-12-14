# Devpost form: everything to paste, field by field

Project folder: `C:\Users\priyanshu\next-of-kin`. Deadline: Sunday 15 Nov 2026, 11:45 pm PT, which is Monday 16 Nov, 1:15 pm IST. Aim to submit on the evening of Sunday 15 Nov IST.

## 1. Project overview

| Field | Paste this |
|---|---|
| **Project name** | Chaabi |
| **Elevator pitch** (≤200 characters; this one is 197) | When the person who knows where everything is can't tell you, Chaabi reads the papers, photos and voice notes already on your NAS, and shows your family what exists, what's missing, and what to do. |
| **Tagline** (if asked) | The key to everything Papa knew. |
| **Thumbnail** (if asked) | `media/01-cover.png` |

## 2. Project details

**About the project:** open `devpost/about.md`, select everything, and paste it in. It is already Markdown with these headings: Inspiration · What it does · How I built it · Challenges I ran into · Accomplishments that I'm proud of · What I learned · What's next for Chaabi.

**Built with** (type each tag and press Enter):

```text
UGREEN AI NAS, UGOS, Uliya, Uliya Skill Kit, Markdown, Python, pytest, Playwright, Pillow, pypdf, Node.js, edge-tts, OCR, speech-to-text, AI agents, Git, GitHub, Claude Code
```

**"Try it out" links:**
- If you make the GitHub repo public: `https://github.com/Priyanshu-senapati/UGREEN`
- If it stays private, leave this empty. Round 1 does not require a link, and judges cannot open a private repo.

**Image gallery:** upload these 7 files from `media/`, in this order (each is 3:2 and under 5 MB):
1. `01-cover.png`
2. `02-problem.png`
3. `03-how-it-works.png`
4. `04-family-map.png`
5. `05-what-if-plan.png`
6. `06-privacy.png`
7. `07-synthetic-family.png`

**Demo video URL:** leave empty for Round 1. Finalists record the demo on the real NAS (see `docs/finalist-day.md`).

## Finals update (after the 14 Dec NAS session)

The final entry is a **reply to UGREEN's finalist access email**, not the Devpost form. Deadline: **Wednesday 16 Dec 2026, 11:45 pm PT, which is Thursday 17 Dec, 1:15 pm IST.** Do not share the submission link.

Put these in the reply:
- **Skill name:** `chaabi-family-map` (on Skill Hub: `49518746/chaabi-family-map`)
- **Final version:** 2.0.0
- **Skill package:** attach `dist/chaabi.zip`. Rebuild it with `scripts/build_zip.py` if the Skill changed; its files must match `skill/chaabi-family-map/`.
- **Demo video:** https://youtu.be/vIzXboy1LQw (public, 2:17, English narration with burned-in English captions).
- **Repository:** https://github.com/Priyanshu-senapati/UGREEN (public).

If Devpost still asks for the project story, paste the updated `devpost/about.md`.

### YouTube upload

- **Visibility:** Public. **Audience:** not made for kids.
- **Thumbnail:** `media/video/00-title.png`.
- **Title:**

  ```text
  Chaabi: the key to everything Papa knew | UGREEN AI NAS Hackathon 2026
  ```

- **Description** (chapter times are for the 2:17 cut; for the 2:09 cut, drop the readiness line and use 1:30 and 1:51 for the last two):

  ```text
  When the one person who knows where everything is suddenly can't tell you, Chaabi reads the documents, phone photos and voice notes a family already keeps on its UGREEN AI NAS, and shows what exists, what's missing, and what to do.

  Recorded live on a real UGREEN AI NAS with its local model (Qwen 3.5 35B). Chaabi is installed from Skill Hub as 49518746/chaabi-family-map. The family is synthetic: every name, institution and number is invented.

  0:00 The problem
  0:20 Install from Skill Hub, consent first, and the NAS agents at work
  0:53 What nobody knew: a nominee conflict, a premium due in 12 days, and a hidden policy found by following the money
  1:25 The readiness score, and the owner approves the map
  1:37 Papa is in hospital: a plan from the saved map and the family's own health policy
  1:58 Everything stays on the NAS

  Waits are sped up. Some steps were re-prompted, and the approved map was saved from a fresh chat.

  Built for the UGREEN AI NAS Hackathon 2026 (Open Innovation), top-30 finalist.
  Skill and code: https://github.com/Priyanshu-senapati/UGREEN

  Chaabi is an organiser, not legal or financial advice.
  ```

## 3. Submission questions (Round 1 requirements)

| Item | Answer / file |
|---|---|
| **Track** | Open Innovation |
| **Project Proposal (PDF, ≤1 MB)** | `proposal/chaabi-proposal.pdf` (46 KB, 2 pages, 493 words) |
| **Pre-test Skill Package (ZIP, ≤10 MB)** | `dist/chaabi.zip` (20 KB: `chaabi/SKILL.md` and 5 references) |
| **Team / solo** | Solo: Priyanshu Kumar Senapati |
| **Third-party components** | None in the Skill package. Development tools are listed in the proposal and in `skill/chaabi-family-map/references/disclosures.md`. |
| **AI tools used** (if asked) | Claude Code (Anthropic), for research, drafting, tests and synthetic test data |
| **Code repository link** | Not required for Round 1 |
| **Demo video** | Not required for Round 1 |

## 4. Final checks before you press Submit

- [ ] Open `proposal/chaabi-proposal.pdf` once and read it. Your name is in the Declarations section.
- [ ] Upload `dist/chaabi.zip`, not any older file.
- [ ] Choose the Open Innovation track.
- [ ] If you add the GitHub link, make the repo public first and open the link in a private browser window to confirm it works.
- [ ] Keep every Round 1 file afterwards (the rules say not to delete them).
