# Family Map format

The Family Map is one Markdown file per version. It is the only memory Chaabi keeps between conversations, and family members read it as an ordinary document.

## File naming and versions

- Save each new map with the file name prefix `Family-Map`. The NAS save action appends a timestamp, and the file name it returns is the name of that version.
- The NAS save keeps a text on one line and drops double quotes, so the saved file is one line with the two characters \n wherever a line break belongs, and it uses no double quotes, dollar signs or backticks. The family viewer and Chaabi read each \n as a line break.
- Previous versions are never overwritten. Every update is a new file, and the header of the new file names the previous version.
- The map is saved only after the owner approves it, in the destination the owner chose: a **Private Map** folder or a **Family Continuity Map** folder.

## 1. Header

- Owner name.
- `Map last updated:` date and time, and `Version:` number (1 for the first map, then 2, 3, …).
- Previous version file name, or "none".
- The headline line, as defined under Headline below.
- This line, verbatim: "Chaabi is an organiser, not legal or financial advice. It does not give anyone legal or financial authority."

## 2. Setup record

- Who confirmed consent, and when.
- Allowed folders, listed by their absolute NAS paths, so later conversations can open them.
- Model setting as the owner stated it: *local*, or *cloud, explicitly approved*.
- Destination type: Private Map or Family Continuity Map.
- Voice-note languages, as the owner stated them, or none.

## 3. At a glance

One table row per item:

| ID | Type | Institution | Reference | Holder | Nominee or beneficiary | Key date | Paper original | Status |
|---|---|---|---|---|---|---|---|---|

- **Reference** shows only the last 4 characters (`XXXX-4821`).
- **Key date** is the next date that matters: premium due, maturity, renewal, EMI.
- **Paper original** is where the physical document is kept, only if a source says so. Otherwise write "—" and raise no finding: not knowing where a paper is kept is normal, not a gap.
- **Status** is the item's most serious label or finding.

Items covered: life insurance, health insurance, bank accounts, fixed deposits, property (deeds, land records), investments (mutual funds, demat, PPF, EPF, NPS, 401(k), IRA, brokerage), pension, loans and mortgages, bank locker or safe deposit box, will or trust, vehicle. Identity documents are recorded by **location only**.

## 4. Item cards

One card per item. The title line uses exactly this form:

`**A<n> · <Item type>: <Institution>** · <masked reference> · <status>`

Each card lists the facts for that item, one per line. Every fact line ends with its label and its source: the source ID from section 7 plus a page (`S2 p.1`) or a voice-note timestamp (`S9 00:14`). If the result gave no page, cite the source ID alone.

Record a nominee or beneficiary exactly as the document names them. A nominee is not necessarily the legal heir or the owner, and the map never says who will inherit.

Items mentioned only in a voice note get their own card, with status **Missing**, **Unverified** or **Not searched**. An example is village land papers that are mentioned but not found.

An item seen only in the money trail gets its own card with reference "not known", the payment as a Verified fact citing the statement and page, and status **Missing** or **Not searched**. Its Missing finding suggests: ask the owner now, or ask the institution with this statement.

A **Missing** or **Not searched** fact line cites the source that mentions the item, then the search outcome. For example: "- Village land papers: with Suresh · Missing · S8 00:31–00:40; searched 2026-11-10, empty list".

For a fact read from a non-English source, the card keeps the original sentence (at most 2 sentences around the fact) and a translation labelled "Translation:". The original is never replaced.

Example (synthetic family, fictional institutions):

> **A3 · Life insurance: Jeevan Suraksha Life** · XXXX-4821 · **Conflict**
> - Policyholder: Ramesh Sharma · Verified · S2 p.1
> - Nominee: Sunita Sharma · Verified · S2 p.2, S6 (photo of page 1)
> - Nominee: Priya Sharma · Verified · S4 p.1 (nomination change letter) · Conflict with S2: check which nomination is current
> - Next premium due: 22 Nov 2026 · Verified · S5 (photo of premium notice) · Expiring
> - Paper original: Bharat National Bank locker, key with Suresh · Unverified · S9 00:14–00:22
>   - Original (Hindi): "असली कागज़ बैंक के लॉकर में हैं, चाबी सुरेश के पास है।"
>   - Translation: "The original papers are in the bank locker; Suresh has the key."
> - Contact: agent R. Kulkarni · Verified · S2 p.4

## 5. People and contacts

- Owner, family members and their roles (spouse, daughter, son, brother-in-law).
- Useful contacts (insurance agent, bank branch, lawyer, claims or TPA helpline), included only when they appear in the shared files. Each contact cites its source.

## 6. Open findings

Every finding names the item ID, what was found, its source IDs, and a suggested next step. Findings are listed in this order:

1. **Conflict**: the same item disagrees across sources.
2. **Expiring**: a date falls within 30 days of today, or has already passed.
3. **Missing**: something is referred to but was not found.
4. **Unverified**: a fact comes only from a voice note, or the text was hard to read.
5. **Review**: different items differ in a way worth checking. This is not an error.
6. **Gap**: an expected detail is absent.
7. Step failures: **Not searched**, **Not cross-checked**, **Unreadable**, **Not translated** and **Not transcribed**, each naming the file or item affected.

## 7. Sources and changes

- **Sources:** a numbered list, `S1`, `S2`, …, each with its absolute file path, the file type and the last-modified date. Change checks compare against this list.
- **Money trail:** one line per payment or credit that step 10 read from a bank statement or passbook, in the form `- <description as printed, numbers masked to the last 4 characters> · <institution> · <amount> every <frequency> or once in this statement, last on <date> · S<n> p.<x> · matches A<n>`. Instead of `matches A<n>`, a line ends `· likely A<n>, Review` when the match is likely but not certain, `· A<n> Not searched` when the search failed, or `· no paper found: A<n> Missing`. Only payments to and from financial institutions; never shopping, household bills, transfers to or from people, or medical payments or claim settlements. If no statement was shared, write "Money trail: no statement shared". If the read failed, write "Money trail: not checked".
- **Skipped:** counts only, using the real number the photo search reported, never names of personal photos. If the search did not report a number, write "not counted".
- **Changes since the previous version**, grouped as: new file · file modified · fact changed · conflict resolved · new conflict.

## Fact labels

- **Verified**: read clearly from a document or a document photo.
- **Unverified**: stated only in a voice note, or the text was hard to read.
- **Conflict**: the same item (the same reference number or the same property) disagrees across sources.
- **Missing**: referred to somewhere, and a search of the allowed folders ran and found nothing.

## Finding types

- **Review**: different items differ in a way worth checking, for example a bank nominee who differs from an insurance nominee on a different product.
- **Gap**: an expected detail is absent, for example no nominee on a mutual fund statement. Expected on every map: a will or trust, and a nominee or beneficiary for each policy, account, deposit and investment; for a bank account or deposit, a joint holder or a payable-on-death beneficiary also counts. Wording is always "not found in the folders you shared", never "you have none"; for example "No will found in the folders you shared. If one exists, add it."
- **Expiring**: a deadline within 30 days of today, or one that has passed: a premium or renewal due date, a maturity, a policy end date, or a submission such as a pension life certificate. Routine recurring payments such as monthly EMIs and bills are recorded as facts, never as Expiring. The raw date is always shown next to this label.
- **Not searched**: the search for a mentioned item failed, so nothing is known. It is never shown as Missing.
- **Not cross-checked**: comparing documents about the same item failed, so no agreement is claimed.
- **Unreadable**: a file or photo could not be read.
- **Not translated**: the original sentence is kept because translation failed or was declined.
- **Not transcribed**: the audio is kept because transcription failed.

## Privacy rules inside the map

- Policy, account, folio, loan, PAN, Aadhaar, Social Security, passport and driver's license numbers show only the last 4 characters, for example `XXXX-4821`. The full number stays in the original document, which the map points to.
- Never copied into the map: passwords, PINs, OTPs, CVVs, full card numbers, net-banking IDs. If a file appears to contain any of these, list a **Review** finding: "S7 appears to contain passwords; not copied. Consider storing them securely."
- From bank statements, only payments to and from financial institutions are kept, in the Money trail; never shopping, household bills, transfers to or from people, or medical payments or claim settlements.
- Health: no diagnoses or medical details. Only health-insurance details and the location of medical records are kept.
- Photos of people are never described or stored.
- Amounts are kept only where they help (sum assured, loan outstanding) and always carry an "as of" date. If the source gives no date for an amount, write "as of: not stated".
- Original-language text is limited to at most 2 sentences around the fact it supports.

## Headline

One line that opens the setup preview, the saved map header and the readiness report, so the family sees the state of things at a glance:

`Found <items> items in <files> files · Conflict <c> · Expiring <e> · Missing <m> · Unverified <u> · Readiness: <passed> of <checks> checks · <photos> photos left unopened`

- Items are the item cards. Files are the sources in section 7 that were read; an identity image recorded by location only is not counted as a file.
- Conflict, Expiring, Missing and Unverified each count the open findings of that type, not the facts that carry that label. A count of zero is shown as 0, never left out.
- Photos left unopened are the skipped photos without matching text, plus identity images recorded by location only. If the photo search failed or did not run, write "photos not searched" in place of that last part. If the owner shared no photos, write 0.
- A saved map keeps the line as it was on the day it was saved. A readiness report rebuilds it from the map and today's date, so its Expiring count and readiness score match the findings listed below it.

## Readiness score

Shown in the setup preview, at the top of the readiness report and on the emergency card as "Readiness: N of M checks". It is counted from the map only, and recalculated against today:
- a will or trust is found;
- each policy, account, deposit and investment has a nominee or beneficiary, one check per item; for a bank account or deposit, a joint holder or a payable-on-death beneficiary also passes;
- each item has no Conflict, one check per item;
- each deadline in the map has not passed, one check per deadline;
- each item mentioned in a document, a voice note or the money trail was found, one check per mentioned item. An item that is Missing or Not searched does not pass.

Under the score, list at most 3 fixes: the open findings whose fix would add the most checks. The score measures how complete the shared papers are, not the family's finances or anyone's choices.

## Emergency card

A one-page summary for the moment someone needs it, built only from the approved map:
- Title: "If something happens to" followed by the owner's name.
- "Map last updated:" with the map date and version, and the readiness score.
- At most 5 urgent actions, taken in the order of the open findings, each with its item ID and deadline.
- Key contacts from the map, such as the claims or TPA helpline, the agent and the bank branch, each with its source. Phone numbers are shown as the map records them.
- Where the paper originals are, each with its label.
- Masked references only: policy, account and other reference numbers show their last 4 characters. No amounts, no health details, nothing the map itself would not hold.
- The line: "Chaabi is an organiser, not legal or financial advice. It does not give anyone legal or financial authority."
- At most 40 lines, so it reads on a phone.

The card is saved only after the owner approves its text, in the folder the owner chooses for it. Suggest a folder that the family members who may need it can already open. A card is a snapshot of one map version.
