from package_rules import REFS_DIR, read, LABELS, FINDING_TYPES, MAP_SECTIONS, REAL_BRANDS, checker_violations
import re
DOC = REFS_DIR / "family-map-format.md"


def test_seven_sections_in_order():
    text = read(DOC)
    positions = [text.index(f"## {i}. {name}") for i, name in enumerate(MAP_SECTIONS, 1)]
    assert positions == sorted(positions)


def test_defines_labels_and_findings():
    text = read(DOC)
    for word in LABELS + FINDING_TYPES:
        assert f"**{word}**" in text, word


def test_masking_and_never_copied():
    text = read(DOC)
    assert "last 4 characters" in text and "XXXX-4821" in text
    for item in ("passwords", "PINs", "OTPs", "CVVs", "full card numbers", "net-banking IDs"):
        assert item in text, item


def test_versioned_file_naming():
    text = read(DOC)
    assert "prefix `Family-Map`" in text and "appends a timestamp" in text and "never overwritten" in text


def test_expiring_window_and_gap_wording():
    text = read(DOC)
    assert "30 days" in text and "not found in the folders you shared" in text


def test_card_title_format_and_voice_only_items():
    text = read(DOC)
    assert "**A3 · Life insurance: Jeevan Suraksha Life**" in text
    assert "Items mentioned only in a voice note get their own card" in text


def test_readiness_score_and_emergency_card():
    text = read(DOC)
    assert "## Readiness score" in text and "Readiness: N of M checks" in text and "at most 3 fixes" in text
    assert "one check per deadline" in text and "Missing or Not searched does not pass" in text
    card = text.split("## Emergency card", 1)[1]
    for phrase in ("If something happens to", "Map last updated:", "At most 5 urgent actions",
                   "Masked references only", "not legal or financial advice", "At most 40 lines"):
        assert phrase in card, phrase


def test_headline_line():
    text = read(DOC)
    head = text.split("## Headline", 1)[1].split("\n## ", 1)[0]
    assert ("`Found <items> items in <files> files · Conflict <c> · Expiring <e> · Missing <m> · Unverified <u> · "
            "Readiness: <passed> of <checks> checks · <photos> photos left unopened`") in head
    assert "open findings of that type, not the facts" in head and "shown as 0" in head
    assert "photos not searched" in head and "rebuilds it from the map and today's date" in head
    assert "headline" in text.split("## 1. Header", 1)[1].split("\n## ", 1)[0]


def test_map_format_works_for_any_family():
    text = read(DOC)
    assert "| Nominee or beneficiary |" in text and "401(k)" in text and "safe deposit box" in text
    assert "Social Security" in text and "a nominee or beneficiary, one check per item" in text
    assert "non-English source" in text and "Hindi source" not in text
    # a nominee is often only a trustee for the legal heirs; the map must not imply inheritance
    assert "not necessarily the legal heir" in text and "never says who will inherit" in text


def test_fictional_institutions_only():
    text = read(DOC)
    for brand in REAL_BRANDS:
        assert not re.search(rf"\b{re.escape(brand)}\b", text), brand


def test_kit_checker_patterns_clean():
    assert checker_violations(read(DOC)) == []

def test_money_trail_lives_in_section_7_and_counts_for_readiness():
    text = read(DOC)
    sources = text.split("## 7. Sources and changes")[1].split("## Fact labels")[0]
    assert "**Money trail:**" in sources and "no paper found" in sources and "matches A<n>" in sources
    assert "Money trail: no statement shared" in sources and "Money trail: not checked" in sources
    privacy = text.split("## Privacy rules inside the map")[1].split("## Headline")[0]
    assert "transfers to or from people" in privacy and "claim settlements" in privacy
    assert "a voice note or the money trail was found" in text
    assert 'reference "not known"' in text

def test_money_trail_line_has_every_ending_and_masks_numbers():
    sources = read(DOC).split("## 7. Sources and changes")[1].split("## Fact labels")[0]
    for ending in ("· likely A<n>, Review", "· A<n> Not searched", "once in this statement"):
        assert ending in sources, ending
    assert "numbers masked to the last 4 characters" in sources
