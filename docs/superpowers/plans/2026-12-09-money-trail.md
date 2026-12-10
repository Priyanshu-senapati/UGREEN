# Money trail Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** During set-up, Chaabi reads the bank statements already on the NAS and turns each payment with no matching paper into a Missing item, such as a life policy nobody mentioned.

**Architecture:** No new code path on the NAS. Step 10 of SKILL.md gets one extra document-agent `qa` request on statements and passbooks, and its unmatched payments feed the existing "mentioned items" search, so Missing, the headline and the readiness score work unchanged. The map records the payments in a Money trail list inside section 7. The Sharma sample family gets a bank statement that exercises it.

**Tech Stack:** Markdown Skill text, Python 3 sample generator (string.Template HTML → Playwright PDF), pytest.

**Spec:** `docs/superpowers/specs/2026-12-09-money-trail-design.md`

## Global Constraints

- Delegation instructions are wrapped in single quotes, so they contain no apostrophe.
- Saved and quoted texts use currency codes, such as INR 18,400.
- The map keeps its 7 sections, with the same names and numbers (`tests/package_rules.py` `MAP_SECTIONS`, and `output_checks.source_id` reads section 7).
- No step in SKILL.md is renumbered.
- All institutions are fictional. No name from `REAL_BRANDS` appears in any document; note that `\bLIC\b` must not occur.
- Everyday lines (shopping, household bills, transfers to people, medical payments) never reach the map.
- The kit checker patterns in `tests/package_rules.py` stay clean, for example no "skip … approval" wording.
- Files keep their committed line endings: SKILL.md is CRLF; check with `git ls-files --eol` before saving.
- Commit and push only after the user says so: one commit at the end of Task 3.

## Review Focus

1. **A statement that abbreviates an insurer's name** must not raise a false Missing. Expected: a likely-but-unsure match becomes a Review finding, never Missing. The Task 2 SKILL.md test pins this.
2. **No statement among the shared files.** Expected: "Money trail: no statement shared", and no failure. The Task 2 format test pins this.
3. **The statement read fails.** Expected: "Money trail: not checked", the run continues, and the step is listed under not checked. The Task 2 SKILL.md and contract tests pin this.
4. **A pharmacy or hospital payment on the statement.** Expected: it is left out, because health details never enter the map. The Task 1 sample includes a pharmacy line; on-device behaviour is checked in the next NAS session (Task 3 run-book).
5. **A payment used to guess terms.** Expected: the hidden-policy card has reference "not known" and no sum assured or nominee. The Task 2 SKILL.md test pins the "never infer" rule.

---

### Task 1: Sample bank statement for the Sharma family

**Files:**
- Modify: `sample-family/family.py`
  - `INSTITUTIONS`: add `"hidden_life": "Amar Raksha Life Insurance"`.
  - Add `BANK_ACCOUNT_NO = "50100274419062"` and include it in `FULL_IDENTIFIERS`.
  - `DOCUMENTS`: add `Doc(f"{PAPA}/bank-statement.pdf", "bank_statement", "pdf")`.
- Modify: `sample-family/generate.py`
  - `ACCENTS`: add `"bank_statement": "#173f5f"`.
  - `_values`: add `inst_hidden`, `bank_account_no`, `period_start` (today − 365 days) and the transaction dates the template uses.
- Create: `sample-family/templates/bank_statement.html`
- Test: `tests/test_sample_family.py`

**Interfaces:**
- Produces: `family.INSTITUTIONS["hidden_life"]`, `family.BANK_ACCOUNT_NO`, and the file `Papa Documents/bank-statement.pdf`. Task 3's run-book cites these.

**What the statement must show:**
- **Header:** Bharat National Bank, savings account, account holder Ramesh Sharma, nominee Sunita Sharma.
- **Lines, each with a date in the last 12 months:**
  - premium debit, Jeevan Suraksha Life;
  - premium debit, Sehat Shield;
  - SIP debit, Sahyog Mutual Fund;
  - EMI debit, Griha Setu Home Finance;
  - `LOCKER RENT` debit, Bharat National Bank;
  - pension credit, State Pension Office;
  - a yearly premium debit of ₹18,400 to Amar Raksha Life Insurance, about 300 days before today, so the next one is due about 65 days ahead, outside the 30-day window;
  - everyday lines: `GROCERY`, `ELECTRICITY`, `UPI` to a named person, `PHARMACY`.
- **Footer:** the usual SAMPLE watermark and footer from `_base.html`.

- [ ] **Step 1: Write the failing tests**

```python
def test_bank_statement_money_trail(out):
    text = pdf_text(out / "Papa Documents" / "bank-statement.pdf")
    for inst in ("life", "health", "mf", "home_loan", "pension", "bank", "hidden_life"):
        assert family.INSTITUTIONS[inst] in text, inst
    assert "LOCKER RENT" in text and "Sunita Sharma" in text
    for everyday in ("GROCERY", "ELECTRICITY", "UPI", "PHARMACY"):
        assert everyday in text, everyday

def test_hidden_insurer_appears_only_in_the_statement():
    hidden = family.INSTITUTIONS["hidden_life"]
    today = date(2026, 11, 10)
    for doc in family.DOCUMENTS:
        if doc.template != "bank_statement" and doc.kind != "text":
            assert hidden not in generate.render_html(doc.template, today), doc.template
    voice = (Path(generate.__file__).parent / "voice-notes.md").read_text(encoding="utf-8")
    assert hidden not in voice
```

- [ ] **Step 2: Run them and confirm they fail**

Run: `.venv/Scripts/python -m pytest -q tests/test_sample_family.py -k "bank_statement or hidden_insurer"`
Expected: FAIL. KeyError `hidden_life`, or the PDF is missing.

- [ ] **Step 3: Add the constants, the template and the values listed above**

Copy the brand block and table style from `templates/home_loan_statement.html`, with one `<table>` row per transaction. Do not change any other template.

- [ ] **Step 4: Run the whole sample-family suite**

Run: `.venv/Scripts/python -m pytest -q tests/test_sample_family.py tests/test_sample_family_chen.py`
Expected: all pass, including `test_pdfs_are_sample_and_fictional` and `test_all_documents_exist`.

### Task 2: Skill text — follow the money in step 10

**Files:**
- Modify: `skill/chaabi/SKILL.md`, step 10 (line 94).
- Modify: `skill/chaabi/references/family-map-format.md`:
  - section 4 (card rule);
  - section 7 (Money trail list);
  - Privacy rules;
  - Readiness score.
- Modify: `skill/chaabi/references/execution-contract.md`, operation 10.
- Test: `tests/test_skill_md.py`, `tests/test_family_map_format.py`, `tests/test_execution_contract.py`

**Interfaces:**
- Consumes: none from Task 1. The rules are family-neutral.
- Produces: the exact phrases below, which Task 3's docs quote:
  - `Follow the money`
  - `Money trail: not checked`
  - `Money trail: no statement shared`
  - `no paper found`

**Exact copy for SKILL.md step 10.** The title becomes `10. **Follow the money, then search for mentioned items.**`, and step 10 opens with:

> If step 5 read any bank statement or passbook, first send all of them in one request:
> `delegate --target document-agent --instruction 'Use ug-document qa with intent extraction and content-scope full on the listed bank statements and passbooks only, and ask: which payments or credits go to or come from an insurer, a bank locker, a fund, a loan, a deposit, a pension, or shares and dividends? For each one return the institution, the description as printed, the amount, how often it repeats, the latest date and the page. Leave out shopping, household bills, transfers to people and medical payments, show account numbers only by their last 4 characters, and never return passwords, PINs or OTPs.'`
> Match each payment to an item by institution and kind. A rent or fee for an item, such as locker rent, shows the item itself. When a statement abbreviates a name and the match is likely but not certain, raise a Review finding that names both, never Missing. A payment that matches no item is a mentioned item, and its statement line is the mention. A payment proves only that the item exists: never infer a sum assured, a nominee or a reference number from it. If this request fails, write Money trail: not checked, list it under not checked, and continue.

The existing sentence "First list every item that a document, photo or voice note mentions" becomes "Then list every item that a document, photo, voice note or the money trail mentions". The rest of step 10 is unchanged.

**Exact copy for family-map-format.md:**
- **Section 4**, after the voice-note card paragraph: "An item seen only in the money trail gets its own card with reference "not known", the payment as a Verified fact citing the statement and page, and status **Missing** or **Not searched**. Its Missing finding suggests: ask the owner now, or ask the institution with this statement."
- **Section 7**, after Sources: "**Money trail:** one line per payment or credit that step 10 read from a bank statement or passbook, in the form `- <description as printed> · <institution> · <amount> every <frequency>, last on <date> · S<n> p.<x> · matches A<n>`, or ending `· no paper found: A<n> Missing`. Only payments to and from financial institutions; never shopping, household bills, transfers to people or medical payments. If no statement was shared, write "Money trail: no statement shared". If the read failed, write "Money trail: not checked"."
- **Privacy rules**, new bullet: "From bank statements, only payments to and from financial institutions are kept, in the Money trail; never shopping, household bills, transfers to people or medical payments."
- **Readiness**, last check: "each item mentioned in a document, a voice note or the money trail was found".

**Execution contract, operation 10:**
- Heading: `### 10. Follow the money and search for mentioned items`
- Precondition: "A document, voice note or bank-statement payment mentions an item."
- Agent and action: first the document-agent `qa` above, on bank statements and passbooks only; then the existing knowledge-agent `process-materials`.
- Failure condition: also "the statement read fails".
- Recovery: also "write Money trail: not checked".

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_skill_md.py
def test_step_10_follows_the_money_and_keeps_spending_out():
    step = read(SKILL_DIR / "SKILL.md").split("10. **Follow the money")[1].split("11. **Preview")[0]
    assert "ug-document qa" in step and "bank statements and passbooks only" in step
    for kept_out in ("shopping", "household bills", "transfers to people", "medical payments"):
        assert kept_out in step, kept_out
    assert "never Missing" in step and "never infer a sum assured" in step
    assert "Money trail: not checked" in step and "or the money trail mentions" in step

# tests/test_family_map_format.py
def test_money_trail_lives_in_section_7_and_counts_for_readiness():
    text = read(REFS_DIR / "family-map-format.md")
    sources = text.split("## 7. Sources and changes")[1].split("## Fact labels")[0]
    assert "**Money trail:**" in sources and "no paper found" in sources and "matches A<n>" in sources
    assert "Money trail: no statement shared" in sources and "Money trail: not checked" in sources
    privacy = text.split("## Privacy rules inside the map")[1].split("## Headline")[0]
    assert "transfers to people" in privacy and "medical payments" in privacy
    assert "a voice note or the money trail was found" in text
    assert 'reference "not known"' in text

# tests/test_execution_contract.py
def test_operation_10_follows_the_money():
    text = read(REFS_DIR / "execution-contract.md")
    op = text.split("### 10. Follow the money")[1].split("### 11.")[0]
    assert "bank statements and passbooks only" in op and "Money trail: not checked" in op
```

Use the `read`, `SKILL_DIR` and `REFS_DIR` imports each file already has. Add an import only where it is missing.

- [ ] **Step 2: Run them and confirm they fail**

Run: `.venv/Scripts/python -m pytest -q tests/test_skill_md.py tests/test_family_map_format.py tests/test_execution_contract.py -k "money"`
Expected: 3 FAIL, on IndexError from the split.

- [ ] **Step 3: Apply the exact copy above**

Keep SKILL.md's CRLF endings.

- [ ] **Step 4: Run the full suite and the kit checker**

Run: `.venv/Scripts/python -m pytest -q`
Expected: every test passes except `test_proposal`'s README count, which Task 3 fixes.

Run: `node ~/tools/uliya-skill-kit/scripts/check-skill.mjs skill/chaabi`
Expected: static-pass, 0 errors, 0 warnings.

### Task 3: Docs, package and the next-session checks

**Files:**
- Modify: `README.md`
  - One short paragraph, "Follow the money": the unclaimed-money reason and the Amar Raksha example. Say it is new and not yet run on the NAS.
  - Add it to "Still to validate".
  - Update "N automated tests pass".
- Modify: `docs/finalist-day.md` (LF endings). Under "Next session: what must be proven on the NAS", add a new item 3 before Chen:
  > Money trail: does `ug-document qa` list the statement payments? Do GROCERY, ELECTRICITY, UPI and PHARMACY stay out of the map? Does Amar Raksha Life come out as a Missing item with reference "not known"? Is the locker now shown by a document?
- Rebuild: `dist/chaabi.zip` with `scripts/build_zip.py`.
- Test: `tests/test_proposal.py` (existing README count check).

- [ ] **Step 1: Update README and the run-book, then the README test count**

- [ ] **Step 2: Run everything**

Run: `.venv/Scripts/python -m pytest -q`, then the kit checker, then `.venv/Scripts/python scripts/build_zip.py`.
Expected: all tests pass, static-pass 0/0, and `dist/chaabi.zip` rebuilt.

- [ ] **Step 3: Regenerate the sample family for upload**

Run: `.venv/Scripts/python sample-family/generate.py --with-audio` (same output folder as before).
Expected: `sample-family/out/Papa Documents/bank-statement.pdf` exists.

- [ ] **Step 4: Review, then ask the user before committing**

Run a code review of the diff. Then show the user the summary, and commit and push only on their go-ahead:
`feat: follow the money: bank-statement payments with no paper become Missing items`
