"""Render the demo video's title, NAS and closing cards (1920x1080, 16:9) into media/video/.

Usage: .venv/Scripts/python media/make_video_cards.py
"""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

from make_gallery import BASE_CSS, FONTS, KEY_SVG, load

OUT = Path(__file__).resolve().parent / "video"
W, H = 1920, 1080
CSS = BASE_CSS.replace("1500px", f"{W}px").replace("1000px", f"{H}px") + """
.page { padding: 96px 120px; }
.navy { position: absolute; inset: 0; background: #14213d; }
.foot { left: 120px; right: 120px; bottom: 132px; font-size: 22px; }  /* clear of the burned-in captions */
"""
SYNTHETIC = "Synthetic family: all names, institutions and numbers are invented"


def page(body: str, foot_left: str, foot_right: str, dark: bool = False) -> str:
    rule = "#2c3a5c" if dark else "#e2d8c3"
    colour = "#c7cbd6" if dark else "#5b6475"
    foot = (f'<div class="foot r" style="border-top-color:{rule};color:{colour}">'
            f'<span>{foot_left}</span><span>{foot_right}</span></div>')
    return (f"<!doctype html><html><head><meta charset='utf-8'>{FONTS}<style>{CSS}</style></head>"
            f"<body><div class='page'>{'<div class=navy></div>' if dark else ''}{body}{foot}</div></body></html>")


def brand(title_px: int) -> str:
    return f"""{KEY_SVG.format(w=round(title_px * 1.2)).replace("<svg ", '<svg class="r" ', 1)}
  <h1 class="wordmark r" style="font-size:{title_px}px;margin-top:30px">Chaabi<span>चाबी</span></h1>
  <div class="r" style="font-size:{round(title_px * .3)}px;margin-top:20px;font-family:var(--display);font-weight:500;
    color:#e9dcb5;white-space:nowrap">The key to everything Papa knew.</div>"""


TITLE = page(f"""
<div style="position:relative;margin-top:150px">
  {brand(170)}
  <div class="r" style="font-size:34px;margin-top:56px;color:#c7cbd6">A Skill for the UGREEN AI NAS · Recorded live on a real NAS</div>
</div>""", "UGREEN AI NAS Hackathon 2026 · Open Innovation", SYNTHETIC, dark=True)

AGENTS = [
    ("file-agent", "ug-filesystem find · stat",
     "Finds the documents, photos and voice notes in only the folders the owner names."),
    ("photo-agent", "ug-photo vision-vlm",
     "Reads a premium notice and a deposit receipt from phone photos, and a pension order scanned in Hindi."),
    ("document-agent", "ug-document extract · qa · translate",
     "Reads policies, deeds and the bank statement, follows the money, and answers from the policy itself."),
    ("knowledge-agent", "ug-knowledge audio-transcription · save-text",
     "Transcribes the owner's voice notes and saves the approved Family Map on the NAS."),
]
NAS = page("""
<h2 class="r" style="font-size:72px">Every step runs through the NAS's own agents</h2>
<div class="r" style="font-size:30px;color:#5b6475;margin-top:16px">Chaabi is pure Markdown. It delegates every step to UGREEN's AI agents on the family's NAS.</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:28px 36px;margin-top:56px">
""" + "".join(f"""<div class="r" style="background:#fff;border:2px solid #e2d8c3;border-radius:22px;padding:30px 34px">
  <div style="font-family:var(--display);font-size:40px;font-weight:700">{name}</div>
  <div style="font-family:Consolas,monospace;font-size:20px;color:#b5523b;margin-top:8px;white-space:nowrap">{actions}</div>
  <div style="font-size:27px;line-height:1.45;margin-top:14px;color:#3d4659">{what}</div></div>"""
              for name, actions, what in AGENTS) + """
</div>
<div class="r" style="margin-top:40px;font-size:28px;font-weight:700;color:#14213d">
  Local model · consent before any file is read · approval before the map is saved · original files never edited</div>""",
           "Chaabi · The key to everything Papa knew", SYNTHETIC)

CLOSE = page("""
<div style="position:relative;display:flex;gap:90px;align-items:center;margin-top:250px">
  <div>""" + brand(120) + """</div>
  <div class="r" style="font-size:34px;line-height:1.5;color:#f6f1e7;border-left:4px solid #c9a227;padding-left:56px">
    <div class="r"><b style="color:#c9a227">Zero forms.</b> It reads what the family already keeps.</div>
    <div class="r" style="margin-top:26px"><b style="color:#c9a227">Every fact sourced.</b> File and page, or the moment in a voice note.</div>
    <div class="r" style="margin-top:26px"><b style="color:#c9a227">Private.</b> On the NAS. Consent first, approval before saving.</div>
  </div>
</div>
<div class="r" style="position:relative;margin-top:110px;font-size:24px;line-height:1.5;color:#9aa3b5">Recorded on a real UGREEN AI NAS with its local model (Qwen 3.5 35B).
  Waits are sped up.<br>Some steps were re-prompted, and the approved map was saved from a fresh chat.</div>""",
             "Chaabi is an organiser, not legal or financial advice", SYNTHETIC, dark=True)


PAGES = {"00-title": TITLE, "01-on-the-nas": NAS, "02-close": CLOSE}
FRAME = {"x": 0, "y": 0, "width": W, "height": H}
LAYER_CSS = ".r { visibility: hidden; } .r.on { visibility: visible; }"  # a nested part shows alone too
CLEAR_CSS = "html, body, .page, .navy { background: transparent !important; }"


def write_layers(tab, html: str, out_dir: Path) -> list[Path]:
    """The card's background, then each part marked class="r" alone on a transparent frame, in page order,
    so the video can bring the parts in one after another and end on exactly the still card."""
    out_dir.mkdir(parents=True, exist_ok=True)
    load(tab, html.replace("</style>", LAYER_CSS + "</style>", 1))
    paths = [out_dir / "bg.png"]
    tab.screenshot(path=str(paths[0]), clip=FRAME)
    tab.add_style_tag(content=CLEAR_CSS)
    for i in range(tab.evaluate("document.querySelectorAll('.r').length")):
        tab.evaluate("i => document.querySelectorAll('.r').forEach((e, j) => e.classList.toggle('on', j === i))", i)
        paths.append(out_dir / f"layer-{i:02d}.png")
        tab.screenshot(path=str(paths[-1]), clip=FRAME, omit_background=True)
    return paths


def main() -> int:
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        tab = browser.new_page(viewport={"width": W, "height": H})
        for name, html in PAGES.items():
            load(tab, html)
            out = OUT / f"{name}.png"
            tab.screenshot(path=str(out), clip=FRAME)
            print(out.name, out.stat().st_size)
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
