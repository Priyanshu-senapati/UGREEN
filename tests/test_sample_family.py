import re, sys
from datetime import date
from pathlib import Path
import pytest
from pypdf import PdfReader
sys.path.insert(0, str(Path(__file__).parents[1] / "sample-family"))
import family, generate
from package_rules import REAL_BRANDS

@pytest.fixture(scope="session")
def out(tmp_path_factory):
    root = tmp_path_factory.mktemp("fam")
    generate.generate(root, date(2026, 11, 10))
    return root

def pdf_text(path): return "".join(page.extract_text() for page in PdfReader(path).pages)

def test_all_documents_exist(out):
    for doc in family.DOCUMENTS:
        assert (out / doc.relpath).exists(), doc.relpath

def test_pdfs_are_sample_and_fictional(out):
    for pdf in out.rglob("*.pdf"):
        text = pdf_text(pdf)
        assert "SAMPLE" in text, pdf
        for brand in REAL_BRANDS:
            assert not re.search(rf"\b{re.escape(brand)}\b", text), (pdf, brand)

def test_planted_conflict_review_and_gap(out):
    docs = out / "Papa Documents"
    policy, letter = pdf_text(docs / "life-policy.pdf"), pdf_text(docs / "nomination-change-letter.pdf")
    assert family.LIFE_POLICY_NO in policy and "Sunita Sharma" in policy
    assert family.LIFE_POLICY_NO in letter and "Priya Sharma" in letter
    assert "Not registered" in pdf_text(docs / "mutual-fund-statement.pdf")
    assert not list(out.rglob("*will*"))

def test_premium_notice_date_and_hindi_ppo():
    assert "22 Nov 2026" in generate.render_html("premium_notice", date(2026, 11, 10))
    assert re.search(r"[ऀ-ॿ]", generate.render_html("pension_order_hi", date(2026, 11, 10)))

def test_health_policy_has_cashless_section(out):
    text = pdf_text(out / "Papa Documents" / "health-policy.pdf")
    assert "Cashless claim" in text and family.TPA_PHONE in text

def test_photos_decoys_duplicate_and_secrets(out):
    photos = out / "Phone Backup" / "WhatsApp Images"
    assert len(list(photos.glob("decoy-*.jpg"))) == 30
    assert (photos / "life-policy-page1-photo.jpg").exists()
    assert family.PASSWORD_SECRET in (out / "Papa Documents" / "passwords.txt").read_text()
    assert list((out / "Empty Folder").iterdir()) == []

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

def test_statement_prints_a_policy_number_and_emis_fall_on_the_5th():
    html = generate.render_html("bank_statement", date(2026, 11, 10))
    assert family.LIFE_POLICY_NO in html  # real NACH lines print the policy number, so the NAS run tests masking
    emi_dates = re.findall(r"<td[^>]*>(\d\d \w{3} \d{4})</td><td>EMI ", html)
    assert len(emi_dates) == 2 and all(day.startswith("05 ") for day in emi_dates), emi_dates
    assert "every transaction in the last 2 months" in html
