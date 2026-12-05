"""The Chen family: a second, well-prepared synthetic family with Chinese documents and Mandarin voice notes."""
import re
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "sample-family"))
import chen  # noqa: E402
import generate  # noqa: E402

TODAY = date(2026, 12, 4)
# Real Chinese insurers and banks: a fictional document must never carry one of these names.
REAL_CN_BRANDS = ("中国人寿", "平安", "太平洋保险", "新华保险", "泰康", "工商银行", "建设银行", "农业银行",
                  "中国银行", "招商银行", "交通银行", "江南农村商业银行")


def html(template):
    return generate.render_html(template, TODAY, chen)


@pytest.fixture(scope="session")
def out(tmp_path_factory):
    root = tmp_path_factory.mktemp("chen")
    generate.generate(root, TODAY, fam=chen)
    return root


def test_all_documents_exist_in_chinese_folders(out):
    for doc in chen.DOCUMENTS:
        assert (out / doc.relpath).exists(), doc.relpath
    assert len(list((out / chen.PHOTOS).glob("decoy-*.jpg"))) == chen.DECOYS


def test_every_document_is_fictional_and_bilingual():
    for doc in chen.DOCUMENTS:
        page = html(doc.template)
        assert "SAMPLE" in page and re.search(r"[一-鿿]", page), doc.template
        assert all(brand not in page for brand in REAL_CN_BRANDS), doc.template
    assert all("虚构" in name and "fictional" in name for name in chen.INSTITUTIONS.values())


def test_well_prepared_family_has_will_beneficiaries_and_contacts():
    policy = html("life_policy")
    for person in ("王丽华", "陈思雨", "陈浩"):
        assert person in policy
    assert "50%" in policy and "30%" in policy and "20%" in policy
    assert "遗嘱执行人" in html("will") and "公证处" in html("will")
    sheet = html("contact_sheet")
    assert chen.ADVISER_PHONE in sheet and "律师" in sheet and "家庭医生" in sheet


def test_hospital_steps_and_expiring_deposit():
    health = html("health_policy")
    assert "24小时内" in health and chen.HEALTH_HOTLINE in health and "预授权" in health
    deposit = html("deposit_certificate")
    assert "2026-12-20" in deposit and "未约定自动转存" in deposit


def test_mandarin_voice_notes_match_the_documents():
    scripts = generate._voice_scripts(chen)
    assert set(scripts) == {"voice-note-1", "voice-note-2"}
    assert "二叔" in scripts["voice-note-1"] and "房产证" in scripts["voice-note-1"]  # the one Missing item
    assert "十二月二十号" in scripts["voice-note-2"] and "转存三年" in scripts["voice-note-2"]
    assert chen.DEPOSIT_MATURITY == date(2026, 12, 20)
    assert all(not re.search(r"[A-Za-z]{3,}", text) for text in scripts.values())  # pure Mandarin for TTS
