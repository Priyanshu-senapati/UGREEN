import re
from package_rules import ROOT, SKILL_DIR, REFS_DIR, read, checker_violations, run_kit_checker, catalog_actions
SKILL = SKILL_DIR / "SKILL.md"
HEADINGS = ["# Goal", "# Required input", "# Generation-time capability evidence", "# Workflow", "# Completion and failure"]
EVIDENCE = ["- `ug-filesystem` → `file-agent`", "- `ug-filemgr` → `file-agent`", "- `ug-photo` → `photo-agent`",
            "- `ug-document` → `document-agent`", "- `ug-knowledge` → `knowledge-agent`"]
REFS = ["family-map-format", "privacy-and-consent", "execution-contract", "situations", "disclosures", "setup-and-usage"]
AGENTS = {"file-agent", "photo-agent", "document-agent", "knowledge-agent"}
DELEGATE = re.compile(r"`delegate --target (\S+) --instruction '([^']*)'`")

def frontmatter(text):
    head = text.split("---", 2)[1]
    return dict(line.split(": ", 1) for line in head.strip().splitlines())

def test_kit_checker_static_pass():
    result = run_kit_checker(SKILL_DIR)
    assert result["status"] == "static-pass", result["diagnostics"]
    assert result["summary"]["errors"] == 0 and result["summary"]["warnings"] == 0

def test_frontmatter():
    fm = frontmatter(read(SKILL))
    assert set(fm) == {"name", "description"} and fm["name"] == "chaabi-family-map"
    assert len(fm["description"]) <= 1024 and "Use when" in fm["description"]

def test_headings_evidence_and_links():
    text = read(SKILL)
    assert [line for line in text.splitlines() if line.startswith("# ")] == HEADINGS
    assert [line for line in text.splitlines() if line.startswith("- `ug-")] == EVIDENCE
    for name in REFS:
        assert f"](references/{name}.md)" in text, name

def test_delegates_are_clean_and_cover_every_agent():
    found = DELEGATE.findall(read(SKILL))
    assert {target for target, _ in found} == AGENTS
    for target, instruction in found:
        assert not re.search(r"[<>`|]", instruction), instruction

def test_consent_before_first_delegate_and_not_sure_rule():
    text = read(SKILL)
    assert text.index("explicit consent") < text.index("delegate --")
    assert 'Treat "not sure" the same as a cloud model' in text

def test_review_focus_rules():
    text = read(SKILL)
    # catalog 2.2.0: language is required, one of zh/en/de/ja/other/unspecified (no hi)
    assert ("en for English, zh for Chinese, de for German, ja for Japanese, other for Hindi or any other single "
            "language, and unspecified for mixed") in text
    assert "language to hi" not in text and "Do not save the transcript" in text
    assert "filename-hint Family-Map" in text and "never overwrite" in text
    # process-materials only extracts; Missing needs a full read, and images are never sent to it
    evidence = _delegate_for("process-materials")
    assert evidence and all("never an image or audio file" in i and "read in full" in i for i in evidence)
    assert "batches of at most 60 files" in text
    assert "empty list" in text and "real result" in text

def test_transcribe_before_translate():
    text = read(SKILL)
    assert text.index("**Transcribe voice notes.**") < text.index("**Translate non-English sentences.**")
    # catalog 2.2.0: translate --content writes the given text as a pre-translated copy
    calls = [i for _, i in DELEGATE.findall(text) if "ug-document translate" in i]
    assert calls and all("in the query" in i and "no file or content option" in i for i in calls)


def test_readiness_change_types_and_freshness_header():
    text = read(SKILL)
    for change in ("new file", "file modified", "fact changed", "conflict resolved", "new conflict"):
        assert change in text, change
    assert text.count("Map last updated") >= 2 and "Gaps to fill now" in text

def test_preview_and_report_open_with_the_headline():
    text = read(SKILL)
    preview = text.split("11. **Preview and approval.**", 1)[1].split("\n12. ", 1)[0]
    report = text.split("4. **Report.**", 1)[1].split("\n5. ", 1)[0]
    assert "Open the preview with the headline line" in preview
    assert "headline line" in report

def test_three_conversations_three_situations_and_scope():
    text = read(SKILL)
    for heading in ("## Conversation 1: Set up Chaabi", "## Conversation 2: Check our readiness",
                    "## Conversation 3: What if someone is unavailable"):
        assert heading in text
    for situation in ("Temporarily unavailable", "Long-term memory or decision-making difficulty", "Passed away"):
        assert situation in text
    for out_of_scope in ("does not store passwords", "not legal or financial advice", "does not change who can access"):
        assert out_of_scope in text

def test_body_length_and_clean():
    text = read(SKILL)
    assert len(text.split("---", 2)[2].splitlines()) <= 500
    for path in [SKILL, *REFS_DIR.glob("*.md")]:
        assert checker_violations(read(path)) == [], path

def test_disclosures():
    text = read(REFS_DIR / "disclosures.md")
    for heading in ("## Third-party components", "## Licences", "## AI tools used", "## Work done during the hackathon"):
        assert heading in text
    assert "uliya-skill-kit 0.8.0" in text and "Claude Code" in text


# ---- Final review fixes ----
def _delegate_for(action):
    return [i for _, i in DELEGATE.findall(read(SKILL)) if action in i]


def test_identity_images_recorded_by_path_never_opened():
    text = read(SKILL)
    assert "record identity images by path only and never open them" in text
    assert all("describe no person" in i for i in _delegate_for("vision-vlm"))


def test_voice_notes_redact_credentials():
    assert all("never return passwords, PINs or OTPs" in i for i in _delegate_for("audio-transcription"))
    # the S1 rehearsal sent a passwords file to the mentioned-item search: searches must never return credentials
    searches = _delegate_for("process-materials")
    assert searches and all("never return passwords, PINs or OTPs" in i for i in searches)
    assert "except any file reported as holding credentials" in _delegate_for("process-materials")[0]
    assert "never quote or translate a sentence that contains a credential" in read(SKILL)


def test_update_reruns_consent_with_owner_present():
    text = read(SKILL)
    assert "rerun Conversation 1 steps 1 to 14" in text and "only with the owner present" in text


def test_versioned_save_checks_destination_first():
    text = read(SKILL)
    assert any("Family-Map" in i and "destination folder" in i for i in _delegate_for("ug-filesystem find"))
    saves = _delegate_for("save-text")
    # catalog 2.2.0: save-text appends a timestamp to filename-hint, so the returned path is the name
    assert saves and all("filename-hint" in i and "return the saved file path" in i.lower() for i in saves)
    # NAS 4 Dec 2026: a described text ("the approved map text") or a content-ref saved only a title or the
    # voice-note transcripts, and line breaks and double quotes were stripped (an append via file-agent failed),
    # so every save carries the whole text itself, as one line with literal backslash-n markers, and is read back
    assert all(i.endswith("never a content reference: ...") and "exactly the following text" in i for i in saves)
    assert "full approved map text in one request" in read(SKILL) and "content reference instead" not in read(SKILL)
    assert "no double quotes, dollar signs" in read(SKILL) and r"read each \n as a line break" in read(SKILL)
    assert not _delegate_for("ug-filesystem echo")
    assert any("previous map" in i and "ug-filesystem cat" in i for i in _delegate_for("ug-filesystem stat"))
    assert "Never repeat a save" in read(SKILL) and "Never repeat the save by yourself" in read(SKILL)


ACTION_REF = re.compile(r"`?(ug-[a-z]+)`?\s+`?([a-z]+(?:-[a-z]+)*)")


def test_every_named_action_is_in_the_kit_catalog():
    known = catalog_actions()
    for path in [SKILL, *REFS_DIR.glob("*.md")]:
        for cli, action in ACTION_REF.findall(read(path)):
            assert (cli, action) in known, (path.name, cli, action)
    assert "tag-get-by-name" in read(SKILL)


def test_failed_qa_is_not_reported_as_not_stated():
    assert "Could not read" in read(SKILL)


def test_fixed_output_names_and_full_read():
    text = read(SKILL)
    assert "filename-hint Readiness-Report" in text and "filename-hint Continuity-Plan" in text
    assert any("Family-Map*.md" in i and "whole file" in i for i in _delegate_for("ug-filesystem cat"))


def test_expected_items_gap_check():
    text = read(SKILL)
    assert "a will or trust, and a nominee or beneficiary on each policy, account, deposit and investment" in text
    assert "a joint holder or a payable-on-death beneficiary also counts" in text
    # no voice notes or no photos are not failures for a family that has none
    assert "or the owner said there are none, leave this step out and report nothing as failed" in text
    assert "report that there were no photos, not that they were not searched" in text
    assert "No will found in the folders you shared" in read(REFS_DIR / "family-map-format.md")


def test_works_for_any_family_not_only_india():
    # judges run the Skill on their own evaluation data, likely English and US-style papers
    text = read(SKILL)
    search = _delegate_for("search-picture")
    for term in ("insurance", "beneficiary", "statement", "mortgage", "pension", "passport", "license"):
        assert search and all(term in i for i in search), term
    assert "only matching terms are Aadhaar, passport, license or identity" in text
    for action in ("ug-document extract", "vision-vlm"):
        assert all("nominee or beneficiary" in i for i in _delegate_for(action)), action
    assert "Hindi, English, or mixed" not in text


def test_package_guide_explains_setup_and_usage():
    # the kit checker allows only SKILL.md and references/ at the Skill root, so the guide lives in references/
    readme = read(REFS_DIR / "setup-and-usage.md")
    for phrase in ("## Before you start", "## Try it", "Set up Chaabi", "Check our readiness", "What if",
                   "local model", "photo library", "Family-Map", "not legal or financial advice"):
        assert phrase in readme, phrase
    assert not checker_violations(readme)


def test_optional_album_and_emergency_card():
    text = read(SKILL)
    assert (text.index("**Confirm the save.**") < text.index("**Family Papers album (optional).**")
            < text.index("**Emergency card (optional).**"))
    albums = _delegate_for("create-album-condition")
    assert albums and all("ocr-contains" in i and "each allowed folder" in i for i in albums)
    for instruction in albums:
        # identity and account-number-heavy terms would pull ID cards and passbooks into the album
        terms = instruction.split("ocr-contains", 1)[1].split("so that", 1)[0]
        assert not re.search(r"aadhaar|identity|passport|license|receipt|passbook|खाता", terms, re.I), terms
        assert "beneficiary" in terms
    assert "no album was created" in text and "remove any photo" in text
    cards = [i for i in _delegate_for("save-text") if "Emergency-Card" in i]
    assert cards and all("approved emergency card text" in i and "folder the owner chose for the card" in i
                         for i in cards)
    assert "the card stays in the chat" in text
    assert text.lower().count("readiness score") >= 2


def test_reconcile_documents_only_and_partial_copies():
    text = read(SKILL)
    assert all("document files only" in i for i in _delegate_for("reconcile"))
    assert "a field missing from a partial copy is not a difference" in text


def test_each_step_runs_once():
    # NAS 4 Dec 2026: the local model re-ran photo reads in a loop after they had succeeded
    text = read(SKILL)
    assert "Run each step once" in text and "never run a step that is done again" in text
    assert "retry it at most once" in text


def test_preview_keeps_every_result_and_chat_stays_short():
    # NAS 4 Dec 2026: in a long chat the local model looped on photo reads, then built the preview from only the
    # last step, dropping voice-note facts, the photo premium notice (Expiring) and the village land Missing
    text = read(SKILL)
    assert "a long chat makes the model repeat steps and forget results" in text
    assert "Never rebuild the map from only the latest step" in text and "within 30 days" in text
    assert "Send every listed photo and scanned paper in one request, and read each one once" in text
    assert "read it in step 6 with the photos" in text
    assert "A sentence that only says where an item is kept does not show the item" in text


def test_plan_and_readiness_skip_setup_consent_and_copy_the_map():
    # NAS 4 Dec 2026: the hospital plan asked setup consent, invented "Papa Documents safe", recounted the
    # readiness (3 of 7 against the map's 7 of 10) and asked the health policy only after a nudge
    text = read(SKILL)
    assert "These two conversations never run the consent script" in text
    conv3 = text.split("## Conversation 3", 1)[1].split("# Completion and failure", 1)[0]
    # rehearsal R2: the documents are asked first, so the plan can quote them
    assert conv3.index("**Ask the original documents**") < conv3.index("**Build the plan**")
    plan = conv3.split("**Build the plan**", 1)[1].split("**Close the plan**", 1)[0]
    assert "readiness score copied from the map; never recount it" in plan
    assert "Never guess where a paper is kept" in plan and 'write "—"' in plan
    assert "always ask that policy one question" in conv3 and "its helpline" in conv3
    assert all("at its absolute path" in i for i in _delegate_for("ug-document qa on the named source"))
    assert "Ask who is asking and the situation" in conv3 and "offer it once" in conv3


def test_voice_notes_folder_is_listed_again_before_calling_it_empty():
    # NAS 4 Dec 2026: set-up claimed the Voice Notes folder was empty while it held two mp3 files
    find = [i for i in _delegate_for("ug-filesystem find") if "type audio" in i]
    assert find and "find again in that folder with type all" in find[0]
    assert "voice-notes folder is empty only when step 3 listed it with type all" in read(SKILL)


def test_rehearsal_fixes_for_real_nas_runs():
    # rehearsals R1 and R2, 5 Dec 2026, with mocks that behave like the real NAS
    text = read(SKILL)
    # single-quoted instructions break on an apostrophe
    assert "never put an apostrophe or a single quote in an instruction or a saved text" in text
    assert "didn" not in text
    # try the folder-limited search first; a wider search needs the owner's explicit yes, because telling an
    # agent to ignore results is not access control (external review, 5 Dec 2026)
    search = _delegate_for("search-picture")
    assert search and all("dir set to each allowed folder" in i for i in search)
    assert "Only after an explicit yes, run the same delegation without dir" in text
    assert "drop every returned path that is not inside an allowed folder" in text
    assert "create no album" in text
    # paths: re-check after asking, and keep absolute paths in the map for later conversations
    assert "run this check again with those paths" in text
    fmt = read(REFS_DIR / "family-map-format.md")
    assert "absolute NAS paths" in fmt and "its absolute file path" in fmt
    # a credentials file is never read; the approved text is the saved text
    assert "is never read: record it by path as a Review finding" in text
    assert "Change only the Version and Previous version lines" in text and "6,000" not in text


def test_privacy_claims_do_not_contradict_the_cloud_option():
    # external review, 5 Dec 2026: "no cloud" and "never sends anything outside the NAS" contradicted the
    # consent flow, which allows a cloud model that receives the extracted text
    readme, privacy = read(ROOT / "README.md"), read(REFS_DIR / "privacy-and-consent.md")
    for text in (read(SKILL), readme, privacy):
        assert "no cloud" not in text.lower() and "never sends anything outside the NAS" not in text
    assert "designed for the NAS's local model. A cloud model is optional and needs a separate explicit consent" in read(SKILL)
    assert "cloud model is optional and needs separate, explicit consent" in readme
    assert "the extracted text goes to that model's provider" in privacy
    assert "this search never runs without that yes" in privacy


def test_any_country_gap_rules_and_chinese_search_terms():
    # the Chen family (Shanghai): deposits have no nominee field, health insurance pays the insured
    text = read(SKILL)
    assert "health insurance pays the insured person" in text
    assert "in many countries, such as China, deposits have no such field" in text
    assert all(term in _delegate_for("search-picture")[0] for term in ("保险", "受益人", "存单", "遗嘱", "身份证"))
    assert "or 身份证 or 护照, goes into the map as an identity-document location" in text
    assert "CNY 500,000" in text

def test_step_10_follows_the_money_and_keeps_spending_out():
    step = read(SKILL).split("10. **Follow the money")[1].split("11. **Preview")[0]
    assert "ug-document qa" in step and "bank statements and passbooks only" in step
    for kept_out in ("shopping", "household bills", "transfers to or from people", "medical payments"):
        assert kept_out in step, kept_out
    assert "never Missing" in step and "never infer a sum assured" in step
    assert "Money trail: not checked" in step and "or the money trail mentions" in step

def test_money_trail_cannot_leak_spending_or_find_itself():
    text = read(SKILL)
    step5 = text.split("5. **Read documents.**")[1].split("6. **Read document photos.**")[0]
    assert "For a bank statement or passbook, return only the account details, not its transactions" in step5
    step10 = text.split("10. **Follow the money")[1].split("11. **Preview")[0]
    assert "account, policy, loan and other reference numbers only by their last 4 characters" in step10
    for phrase in ("a fixed or recurring deposit", "transfers to or from people", "medical payments or claim settlements"):
        assert phrase in step10, phrase
    assert "only as photos or could not be read, write Money trail: not checked" in step10
    searches = [i for _, i in re.findall(r"delegate --target (\S+) --instruction '([^']*)'", text) if "process-materials" in i]
    assert len(searches) == 2 and all("never a bank statement or passbook" in s for s in searches)

def test_goal_says_what_sets_chaabi_apart_and_the_package_is_gender_neutral():
    text = read(SKILL)
    goal = text.split("# Goal")[1].split("# Required input")[0]
    for point in ("It cross-checks.", "It follows the money.", "It never guesses."):
        assert point in goal, point
    assert "bank statements" in frontmatter(text)["description"]
    for path in [SKILL, *REFS_DIR.glob("*.md")]:
        assert not re.search(r"\b(?:he|she|his|her|him)\b", read(path), re.I), path.name

def test_setup_guide_is_accurate_and_explains_the_money_trail():
    guide = read(REFS_DIR / "setup-and-usage.md")
    assert "Documents in any language can be read" not in guide
    assert "English, Chinese, German or Japanese" in guide and "Not transcribed" in guide
    assert "follows the money" in guide and "transfers to or from people" in guide
    assert "Money trail: not checked" in guide and "full path" in guide

def test_skill_hub_listing_matches_the_package():
    listing = read(ROOT / "docs" / "skill-hub-listing.md")
    name = re.search(r"\| \*\*Name\*\* \| `([^`]+)` \|", listing).group(1)
    assert name == frontmatter(read(SKILL))["name"]
    assert "| **Slug** | `chaabi-family-map` |" in listing and "Follow the money" in listing

def test_retries_and_waits_follow_the_kit_completion_rules():
    # Kit: never retry a cancelled task automatically, and never start a replacement while one waits.
    text = read(SKILL)
    assert "retry it at most once" in text
    assert "Never retry a cancelled delegation" in text
    contract = read(REFS_DIR / "execution-contract.md")
    for doc in (text, contract):
        assert "Never start a second request in its place" in doc
