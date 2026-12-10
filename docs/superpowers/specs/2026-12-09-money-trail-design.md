# Money trail: design

## Why

Families rarely lose money because a document is hard to find. They lose it because nobody knew the asset existed. In India, unclaimed money in banks, insurers and mutual funds is put at about INR 1 lakh crore, and life insurers alone held INR 20,062 crore unclaimed at the end of FY24. US states hold an estimated USD 70 billion or more.

A search cannot find a document that is not there, but the asset leaves a trace in the bank statements a family already keeps: a premium to an insurer with no policy in the folder, rent for a locker, a monthly investment with no fund statement. Reading years of bank statements is only acceptable on a device the family owns, with a local model. That is the answer to "why a NAS".

## Goals

- During set-up, read every bank statement and passbook among the shared documents, and list each payment or credit to or from a financial institution: insurer, bank locker, fund, loan, deposit, pension, shares or dividends.
- Match each one to an item in the map. A match shows the item is live, for example a premium paid on a date.
- A payment with no matching paper becomes a mentioned item, so the existing search (step 10) runs. If nothing is found, it is **Missing** and the readiness score drops until the family finds the paper.
- The map gets a **Money trail** list in section 7, with one line per payment and what it matched.

## Non-goals

- No new conversation and no new finding type. The headline keeps its form.
- No spending analysis, totals, net worth or budgeting advice.
- No Chinese statement for the Chen family in this change.

## Anti-goals

Any of these makes it a failure, even if it works:
- The map lists everyday spending, bills, medical payments or transfers to people.
- A payment is used to infer terms it cannot show. It proves a relationship exists, never a sum assured, a nominee or a policy number.
- The S1 demo gets longer or loops. The money trail adds one delegation and one "Step 10 done" line.

## Approaches

- **A. Money trail (chosen).** It finds what no document search can, and it uses data only a private NAS should read.
- **B. "Only Papa knows":** items rated by how many people could act on them. Not chosen: it mostly re-sorts findings the map already makes. It could be added later as one line in the map.
- **C. Scam shield:** the plan lists only the verified contacts from the documents. Not chosen: it is useful, but judges have seen fraud warnings before.

## Design

1. **SKILL.md, step 10** becomes "Follow the money, then search for mentioned items". No other steps are renumbered.
   - Step 10 starts with one document-agent `qa` request on the statements and passbooks only. It asks for the payments and credits to or from financial institutions: institution, description as printed, amount, how often, latest date and page.
   - The request excludes shopping, bills, transfers to people and medical payments, and returns account numbers only as their last 4 characters.
   - Each payment is matched to an item card by institution and kind. A rent or fee for an item, such as locker rent, shows the item itself.
   - An unmatched payment joins the mentioned-items list, with the statement line as its mention.
   - If the request fails, the map says "Money trail: not checked", the step is listed under not checked, and the run continues.
2. **Family Map format.**
   - **A "Money trail" part inside section 7, "Sources and changes", after Sources.** The seven sections keep their names and numbers, because the tests and the recorded rehearsal maps rely on them. One line per payment: `- <description> · <institution> · <amount> every <frequency>, last on <date> · S<n> p.<x> · matches A<n>`, or `· no paper found: A<n> Missing`.
   - **Item card for an unmatched payment:** reference "not known". Its Missing finding suggests "ask the owner now, or ask the institution with this statement".
   - **Readiness:** the check "each mentioned item was found" now also counts the money trail.
   - **Privacy rules:** the exclusions above are repeated here.
3. **Execution contract, operation 10:** the new action, its failure and its recovery.
4. **Sample Sharma family:** a new `Papa Documents/bank-statement.pdf` from Bharat National Bank, savings account, nominee Sunita Sharma, one page.
   - **Debits that match an item in the map:**
     - Jeevan Suraksha Life premium;
     - Sehat Shield premium;
     - Sahyog Mutual Fund SIP;
     - Griha Setu EMI;
     - Bharat National Bank locker rent, which confirms the locker in Papa's voice note;
     - and one credit: the State Pension Office pension, which matches the pension order.
   - **The hidden policy:** a yearly premium to **Amar Raksha Life** (fictional), which appears in no other file and no voice note.
   - **Ordinary lines that must stay out of the map:** groceries, electricity, a UPI transfer to a person, a pharmacy.
   - **Expected result:** 6 matches, the locker now shown by a document, and one new Missing item, the Amar Raksha policy, with a nominee Gap.
5. **Tests**, at the same text level as the existing ones:
   - the step 10 delegation exists, has no apostrophes and keeps the exclusions;
   - the format has the section and its privacy rule, and readiness counts the money trail;
   - the sample statement exists, is fictional, has the hidden insurer in no other file, and has the excluded everyday lines.
   - The README test count is updated.
6. **Docs.**
   - The README marks the money trail as new and not yet validated on the NAS.
   - `docs/finalist-day.md` adds it to "what the next session must prove": does `qa` read a statement table, and does it leave the everyday lines out?
7. **Release:** rebuild `dist/chaabi.zip` and run the kit checker.

## Left to the builder

The statement's exact layout, dates and amounts. The hidden premium should fall outside the 30-day window, so it does not also raise an Expiring finding.
