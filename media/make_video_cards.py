"""Render the demo video's title, NAS and closing cards (1920x1080, 16:9) into media/video/.

Usage: .venv/Scripts/python media/make_video_cards.py
"""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

from make_gallery import BASE_CSS, KEY_SVG

OUT = Path(__file__).resolve().parent / "video"
W, H = 1920, 1080
CSS = BASE_CSS.replace("1500px", f"{W}px").replace("1000px", f"{H}px") + """
.page { padding: 96px 120px; }
.navy { position: absolute; inset: 0; background: #14213d; }
.foot { left: 120px; right: 120px; bottom: 48px; font-size: 22px; }
"""
SYNTHETIC = "Synthetic family: all names, institutions and numbers are invented"


def page(body: str, foot_left: str, foot_right: str, dark: bool = False) -> str:
    rule = "#2c3a5c" if dark else "#e2d8c3"
    colour = "#c7cbd6" if dark else "#5b6475"
    foot = (f'<div class="foot" style="border-top-color:{rule};color:{colour}">'
            f'<span>{foot_left}</span><span>{foot_right}</span></div>')
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head>"
            f"<body><div class='page'>{'<div class=navy></div>' if dark else ''}{body}{foot}</div></body></html>")


def brand(title_px: int) -> str:
    return f"""{KEY_SVG.format(w=round(title_px * 1.7))}
  <h1 style="font-size:{title_px}px;margin-top:28px;color:#f6f1e7;white-space:nowrap">Chaabi
    <span class="hi" style="font-size:{round(title_px * .6)}px;color:#c9a227;font-weight:600">चाबी</span></h1>
  <div style="font-size:{round(title_px * .31)}px;margin-top:16px;font-family:Georgia,serif;font-style:italic;
    color:#e9dcb5;white-space:nowrap">The key to everything Papa knew.</div>"""


TITLE = page(f"""
<div style="position:relative;margin-top:150px">
  {brand(170)}
  <div style="font-size:34px;margin-top:56px;color:#c7cbd6">A Skill for the UGREEN AI NAS · Recorded live on a real NAS</div>
</div>""", "UGREEN AI NAS Hackathon 2026 · Open Innovation", SYNTHETIC, dark=True)

AGENTS = [
    ("file-agent", "ug-filesystem find · stat",
     "Finds documents and voice notes in only the folders the owner names, and confirms every save."),
    ("photo-agent", "ug-photo search-picture · vision-vlm · create-album-condition",
     "Finds document photos by their indexed text, reads only those, and keeps a Family Papers album."),
    ("document-agent", "ug-document extract · reconcile · translate · qa",
     "Reads policies and deeds, cross-checks the same policy, translates Hindi, and quotes page 6."),
    ("knowledge-agent", "ug-knowledge audio-transcription · process-materials · save-text",
     "Transcribes voice notes, searches for papers that were mentioned, and saves each map as a new version."),
]
NAS = page("""
<h2 style="font-size:72px">Every step runs through the NAS's own agents</h2>
<div style="font-size:30px;color:#5b6475;margin-top:16px">Chaabi is pure Markdown. It delegates every step to UGREEN's AI agents on the family's NAS.</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:28px 36px;margin-top:56px">
""" + "".join(f"""<div style="background:#fff;border:2px solid #e2d8c3;border-radius:22px;padding:30px 34px">
  <div style="font-family:Georgia,serif;font-size:40px;font-weight:700">{name}</div>
  <div style="font-family:Consolas,monospace;font-size:20px;color:#b5523b;margin-top:8px;white-space:nowrap">{actions}</div>
  <div style="font-size:27px;line-height:1.45;margin-top:14px;color:#3d4659">{what}</div></div>"""
              for name, actions, what in AGENTS) + """
</div>
<div style="margin-top:40px;font-size:28px;font-weight:700;color:#14213d">
  Local model recommended · consent before any file is read · approval before every save · original files never edited</div>""",
           "Chaabi · The key to everything Papa knew", SYNTHETIC)

CLOSE = page("""
<div style="position:relative;display:flex;gap:90px;align-items:center;margin-top:250px">
  <div>""" + brand(120) + """</div>
  <div style="font-size:34px;line-height:1.5;color:#f6f1e7;border-left:4px solid #c9a227;padding-left:56px">
    <div><b style="color:#c9a227">Zero forms.</b> It reads what the family already keeps.</div>
    <div style="margin-top:26px"><b style="color:#c9a227">Every fact sourced.</b> File and page, or the moment in a voice note.</div>
    <div style="margin-top:26px"><b style="color:#c9a227">Private.</b> On the NAS, with consent and approval at every step.</div>
  </div>
</div>""", "Chaabi is an organiser, not legal or financial advice", SYNTHETIC, dark=True)


def main() -> int:
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        tab = browser.new_page(viewport={"width": W, "height": H})
        for name, html in {"00-title": TITLE, "01-on-the-nas": NAS, "02-close": CLOSE}.items():
            tab.set_content(html, wait_until="load")
            out = OUT / f"{name}.png"
            tab.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": W, "height": H})
            print(out.name, out.stat().st_size)
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
