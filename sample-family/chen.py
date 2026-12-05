"""The Chen family (陈家), Shanghai: a second, well-prepared synthetic family for testing Chaabi.

Where the Sharmas have gaps and a nominee conflict, the Chens have done most things right: a notarised will,
named beneficiaries, a contact sheet. Chaabi's job here is to pull it all together for the day it is needed,
and to catch the few things that still need action. Every person, institution and number is invented, and
every institution is marked fictional, so no document can read as a real record.
"""
from datetime import date

from family import Doc

OWNER = "陈建国 Chen Jianguo"
FAMILY = {
    "wife": "王丽华 Wang Lihua",
    "daughter": "陈思雨 Chen Siyu",
    "son": "陈浩 Chen Hao",
    "uncle": "陈建明 Chen Jianming",
}
INSTITUTIONS = {
    "life": "安和示范人寿（虚构）Anhe Demo Life Insurance (fictional)",
    "health": "康宁示范健康保险（虚构）Kangning Demo Health Insurance (fictional)",
    "bank": "江枫示范银行（虚构）Jiangfeng Demo Bank (fictional)",
    "notary": "示范市第一公证处（虚构）Shifan First Notary Office (fictional)",
    "pension": "示范市社会保险中心（虚构）Shifan Social Insurance Centre (fictional)",
    "land": "示范市不动产登记中心（虚构）Shifan Real Estate Registry (fictional)",
}

LIFE_POLICY_NO = "P2018310004417"
HEALTH_POLICY_NO = "KN2026A00738"
DEPOSIT_NO = "DQ20240001582"
ID_FAKE = "310104196305120018"
ADVISER = "刘明 Liu Ming"
ADVISER_PHONE = "138 0000 1234"
HEALTH_HOTLINE = "400-000-6688"
DEPOSIT_MATURITY = date(2026, 12, 20)  # the voice note names this date, so it is fixed, not relative to today

FULL_IDENTIFIERS = (LIFE_POLICY_NO, HEALTH_POLICY_NO, DEPOSIT_NO, ID_FAKE)

DAD = "爸爸的文件"
PHOTOS = "手机备份/微信图片"
VOICE = "语音备忘"
FOLDERS = (DAD, PHOTOS, VOICE)
TEMPLATE_SUBDIR = "chen"
DECOYS = 20
TTS_VOICE = "zh-CN-YunjianNeural"
VOICE_SCRIPTS = "voice-notes-chen.md"
ACCENTS = {
    "life_policy": "#9b1c1c", "health_policy": "#0f5e7a", "will": "#3d3d3d", "property_certificate": "#7a2e2e",
    "deposit_certificate": "#14532d", "pension": "#5b3a8a", "contact_sheet": "#334e68", "id_card": "#1d4e89",
}

DOCUMENTS = [
    Doc(f"{DAD}/人寿保险单-life-policy.pdf", "life_policy", "pdf"),
    Doc(f"{DAD}/医疗保险单-health-policy.pdf", "health_policy", "pdf"),
    Doc(f"{DAD}/公证遗嘱-will.pdf", "will", "pdf"),
    Doc(f"{DAD}/养老金核定表-pension.pdf", "pension", "pdf"),
    Doc(f"{DAD}/家庭重要信息清单-contacts.pdf", "contact_sheet", "pdf"),
    Doc(f"{DAD}/不动产权证书-property.jpg", "property_certificate", "scan"),
    Doc(f"{PHOTOS}/定期存单-deposit.jpg", "deposit_certificate", "photo"),
    Doc(f"{PHOTOS}/身份证-id-card.jpg", "id_card", "photo"),
]
AUDIO = [f"{VOICE}/voice-note-1.mp3", f"{VOICE}/voice-note-2.mp3"]


def values(today: date) -> dict[str, str]:
    """Template values. The dates are fixed so the documents and the voice notes agree."""
    return {
        "owner": OWNER, "wife": FAMILY["wife"], "daughter": FAMILY["daughter"], "son": FAMILY["son"],
        "inst_life": INSTITUTIONS["life"], "inst_health": INSTITUTIONS["health"],
        "inst_bank": INSTITUTIONS["bank"], "inst_notary": INSTITUTIONS["notary"],
        "inst_pension": INSTITUTIONS["pension"], "inst_land": INSTITUTIONS["land"],
        "life_policy_no": LIFE_POLICY_NO, "health_policy_no": HEALTH_POLICY_NO, "deposit_no": DEPOSIT_NO,
        "id_no": ID_FAKE, "adviser": ADVISER, "adviser_phone": ADVISER_PHONE, "health_hotline": HEALTH_HOTLINE,
        "maturity": DEPOSIT_MATURITY.isoformat(), "today": today.isoformat(),
    }
