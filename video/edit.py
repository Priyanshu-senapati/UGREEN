"""Edit the Chaabi demo video from raw screen recordings and a separate voice-over.

    analyze RAW_DIR      transcribe the voice-over, split it into sections at the pauses, make contact sheets
                         of every recording, and write a draft edit list (RAW_DIR/work/edl.draft.toml)
    render EDL.toml      build the video the edit list describes (add --fast for a quick low-res preview)
    frames VIDEO         contact sheet of a finished video, for review

Install once: .venv/Scripts/python -m pip install -r video/requirements.txt
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import struct
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = {"title": "00-title.png", "nas": "01-on-the-nas.png", "close": "02-close.png"}
W, H, FPS = 1920, 1080, 30
PANEL = (192, 96, 1536, 864)  # x, y, width, height of the screen; labels use the band above, captions the band below
BAND_MARGIN = 16  # least space between text and the screen, or between two pieces of text
EASE_POWER = 4  # ease-out quart for every move: quick to start, settles softly, never overshoots
LABEL_RISE, LABEL_IN, LABEL_OUT = 14, 0.45, 0.2  # pixels, seconds
CARD_RISE, CARD_IN, CARD_DELAY, CARD_STAGGER = 24, 0.6, 0.2, 0.12  # card parts enter one after another
SECTION_FADE = 0.35  # seconds from navy at the first shot of each narration section
CORNER = 14  # radius of the screen panel's corners, pixels
NAVY = "0x14213d"
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi"}
AUDIO_EXT = {".m4a", ".mp3", ".wav", ".aac", ".ogg", ".opus", ".flac"}
SECTION_GAP = 2.0  # a pause this long (seconds) between voice-over sentences starts a new section
PAD_BEFORE, PAD_AFTER = 0.25, 0.45  # breathing room around each voice-over section
MAX_SPEED = 16.0
MAX_LENGTH = 180.0  # UGREEN accepts a final demo video of up to 3 minutes
MONO = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=mono"
VOCABULARY = ("Chaabi, Uliya, UGREEN AI NAS, Family Map, Ramesh Sharma, Priya, Sunita, Suresh, TPA, "
              "Jeevan Suraksha Life, nominee, premium.")
FIXES = {"Chabi": "Chaabi", "Chaabhi": "Chaabi", "Chhabi": "Chaabi", "Ulyas": "Uliya's", "Ulya": "Uliya",
         "Uliyas": "Uliya's", "you green": "UGREEN", "Ugreen": "UGREEN"}


# ---------- pure helpers (tested in tests/test_video_edit.py) ----------

def split_sections(segments: list[dict], gap: float = SECTION_GAP) -> list[dict]:
    """Split the transcript into sections wherever the speaker paused for `gap` seconds or more.

    The split is made between words, because one transcript segment can run straight across a pause."""
    if segments and all(seg.get("words") for seg in segments):
        units = [(w[0], w[1], w[2].strip(), [w]) for seg in segments for w in seg["words"]]
    else:  # no word timings: fall back to segment edges
        units = [(seg["start"], seg["end"], seg["text"].strip(), list(seg.get("words") or [])) for seg in segments]
    sections: list[dict] = []
    for start, end, text, words in units:
        if sections and start - sections[-1]["end"] < gap:
            sections[-1]["end"] = end
            sections[-1]["text"] += " " + text
            sections[-1]["words"] += words
        else:
            sections.append({"start": start, "end": end, "text": text, "words": list(words)})
    return sections


def chunk_captions(words: list[list], max_chars: int = 46, max_secs: float = 5.5) -> list[tuple[float, float, str]]:
    """Turn [start, end, word] triples into short single-line captions that break at pauses and sentence ends."""
    captions: list[tuple[float, float, str]] = []
    text, start, end = "", 0.0, 0.0
    for w_start, w_end, word in words:
        word = word.strip()
        if not word:
            continue
        sentence_done = text.endswith((".", "?", "!")) and len(text) >= 20
        if text and (len(text) + 1 + len(word) > max_chars or w_start - end > 0.6
                     or sentence_done or w_end - start > max_secs):
            captions.append((start, end, text))
            text = ""
        if not text:
            start = w_start
        text = f"{text} {word}".strip()
        end = w_end
    if text:
        captions.append((start, end, text))
    return captions


def fix_words(text: str, fixes: dict[str, str]) -> str:
    """Correct words the transcriber mishears, such as the product name, matching whole words only."""
    for wrong, right in fixes.items():
        text = re.sub(rf"(?<!\w){re.escape(wrong)}(?!\w)", right, text)
    return text


def fit(clip_len: float, target: float) -> tuple[float, float]:
    """(speed, hold): speed a long clip up to fill the narration, or hold the last frame of a short one."""
    if clip_len <= 0 or target <= 0:
        raise ValueError("clip and narration must both have a positive length")
    if clip_len > target:
        return clip_len / target, 0.0
    return 1.0, target - clip_len


def _num(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _box_problems(where: str, scene: dict, size: tuple[int, int] | None) -> list[str]:
    """Problems with a scene's crop and blur boxes. A blur that silently misses shows what it should hide."""
    def fits(r: object) -> bool:  # [x, y, w, h] in recording pixels, inside the recording when its size is known
        return (isinstance(r, list) and len(r) == 4 and all(map(_num, r)) and min(r) >= 0 and r[2] >= 4
                and r[3] >= 4 and (size is None or (r[0] + r[2] <= size[0] and r[1] + r[3] <= size[1])))
    inside = f" inside the {size[0]}x{size[1]} recording" if size else ""
    boxes = scene.get("blur", [])
    if (boxes or "crop" in scene) and "clip" not in scene:
        return [f"{where}: crop or blur only works on a clip scene"]
    problems = [] if fits(scene.get("crop", [0, 0, 4, 4])) else [f"{where}: crop must be [x, y, width, height]{inside}"]
    if not isinstance(boxes, list) or not all(isinstance(b, dict) for b in boxes):
        return problems + [f"{where}: write blur = [ {{ rect = [x, y, width, height] }}, ... ]"]
    shot = [scene.get("in", 0), scene.get("out", 0)]
    for box in boxes:
        if not fits(box.get("rect")):
            problems.append(f"{where}: every blur needs rect = [x, y, width, height], at least 4x4{inside}")
        span = [box[k] for k in ("from", "to") if k in box]
        if len(span) == 1:
            problems.append(f"{where}: give a blur both from and to, or neither for the whole shot")
        elif span and not (all(map(_num, span)) and span[0] < span[1]):
            problems.append(f"{where}: a blur's from must come before its to")
        elif span and all(map(_num, shot)) and not (span[0] < shot[1] and span[1] > shot[0]):  # bad in/out: reported elsewhere
            problems.append(f"{where}: blur from/to ({span[0]}-{span[1]} s) is outside the shot "
                            f"({shot[0]}-{shot[1]} s in recording time)")
    return problems


def check_edl(edl: dict, sections: list[dict], durations: dict[str, float], files: set[str] | None = None,
              vo_length: float | None = None, sizes: dict[str, tuple[int, int]] | None = None) -> list[str]:
    """Every problem in the edit list, so all of them can be fixed in one pass before anything renders."""
    problems = []
    project = edl.get("project", {})
    if not edl.get("scene"):
        problems.append("no [[scene]] entries")
    if not project.get("voiceover"):
        problems.append('[project] needs voiceover = "<file name>"')
    elif files is not None and project["voiceover"] not in files:
        problems.append(f"voice-over '{project['voiceover']}' not found in the raw folder")
    for i, scene in enumerate(edl.get("scene", []), 1):
        where = f"scene {i} ({scene.get('name', 'unnamed')})"
        if len([k for k in ("card", "image", "clip") if k in scene]) != 1:
            problems.append(f"{where}: give exactly one of card, image or clip")
        if scene.get("card") and scene["card"] not in CARDS:
            problems.append(f"{where}: card must be one of {', '.join(CARDS)}")
        if "image" in scene and files is not None and scene["image"] not in files:
            problems.append(f"{where}: image '{scene['image']}' not found in the raw folder")
        timing = [k for k in ("section", "vo", "duration") if k in scene]
        if len(timing) != 1:
            problems.append(f"{where}: give exactly one of section, vo = [start, end], or duration")
        if "section" in scene and not (isinstance(scene["section"], int) and 1 <= scene["section"] <= len(sections)):
            problems.append(f"{where}: section {scene['section']} does not exist (1 to {len(sections)})")
        if "duration" in scene and not (_num(scene["duration"]) and scene["duration"] > 0):
            problems.append(f"{where}: duration must be a positive number of seconds")
        if "vo" in scene:
            vo = scene["vo"]
            if not (isinstance(vo, list) and len(vo) == 2 and all(map(_num, vo)) and 0 <= vo[0] < vo[1]):
                problems.append(f"{where}: vo must be [start, end] seconds with start < end")
            elif vo_length is not None and vo[1] > vo_length + 0.1:
                problems.append(f"{where}: vo ends at {vo[1]} s, after the voice-over ends ({vo_length:.1f} s)")
        if "clip" in scene:
            length = durations.get(scene["clip"])
            if length is None:
                problems.append(f"{where}: clip '{scene['clip']}' not found in the raw folder")
            elif not (_num(scene.get("in", 0)) and _num(scene.get("out"))
                      and 0 <= scene.get("in", 0) < scene["out"] <= length + 0.05):
                problems.append(f"{where}: set in < out, both within 0 to {length:.1f} s")
        for label in scene.get("labels", []):
            if not ({"text", "at", "for"} <= label.keys() and _num(label["at"]) and _num(label["for"])):
                problems.append(f"{where}: every label needs text, at and for")
        problems += _box_problems(where, scene, (sizes or {}).get(scene.get("clip")))
        if "zoom" in scene:
            rect = scene["zoom"].get("rect")
            if not (isinstance(rect, list) and len(rect) == 3 and all(map(_num, rect)) and rect[2] > 0
                    and rect[0] >= 0 and rect[1] >= 0 and rect[0] + rect[2] <= W and rect[1] + rect[2] * 9 / 16 <= H):
                problems.append(f"{where}: zoom rect must be [x, y, width] inside the {W}x{H} frame")
    return problems


def length_problem(plans: list[dict]) -> str | None:
    """Why the planned cut is too long for the final submission, or None if it fits."""
    total = sum(plan["length"] for plan in plans)
    if total <= MAX_LENGTH:
        return None
    return (f"The cut runs {total:.1f} s; the final video must be at most {MAX_LENGTH:.0f} s (3 minutes). "
            "Shorten or drop scenes in the edit list.")


def blur_graph(boxes: list[dict], start: float) -> tuple[list[str], str]:
    """Filter-graph parts that blur each box ([x, y, w, h] in recording pixels, from/to in recording seconds),
    for hiding a username; returns the parts and the label the scene chain continues from."""
    parts, label = [], "0:v"
    for k, box in enumerate(boxes, 1):
        x, y, w, h = box["rect"]
        when = (f":enable='between(t,{box['from'] - start:.2f},{box['to'] - start:.2f})'"
                if "from" in box and "to" in box else "")
        parts.append(f"[{label}]split=2[bm{k}][bs{k}];[bs{k}]crop={w}:{h}:{x}:{y},boxblur=luma_radius='min(w,h)/2-1':chroma_radius='min(cw,ch)/2-1':luma_power=3[bb{k}];"
                     f"[bm{k}][bb{k}]overlay={x}:{y}{when}[bl{k}]")
        label = f"bl{k}"
    return parts, label


def zoom_expr(rect: list[float], at: float, dur: float, back: float | None = None) -> str:
    """zoompan expressions that ease from the full frame to `rect` (x, y, width in 1920x1080 pixels),
    and back out again from `back` seconds if given. Drawn at the screen panel's size."""
    x, y, w = rect[:3]
    z = W / w
    cx, cy = (x + w / 2) / W, (y + w * 9 / 16 / 2) / H
    d = max(dur, 0.01)
    ease_in = f"(1-pow(1-clip((it-{at})/{d},0,1),{EASE_POWER}))"
    ease_out = f"(1-pow(1-clip((it-{back if back is not None else 1e9})/{d},0,1),{EASE_POWER}))"
    p = f"({ease_in}-{ease_out})"
    return (f"zoompan=z='1+({z}-1)*{p}'"
            f":x='max(0,min(iw-iw/zoom,(0.5+({cx}-0.5)*{p})*iw-iw/zoom/2))'"
            f":y='max(0,min(ih-ih/zoom,(0.5+({cy}-0.5)*{p})*ih-ih/zoom/2))':d=1:s={PANEL[2]}x{PANEL[3]}:fps={FPS}")


def place(kind: str, size: tuple[int, int]) -> tuple[int, int]:
    """Where an overlay of this size sits: labels and the speed tag in the band above the screen,
    captions in the band below it, so no text is ever drawn over the recording."""
    x, y, w, h = PANEL
    if kind == "layer":
        return 0, 0
    if kind == "caption":
        return (W - size[0]) // 2, y + h + (H - y - h - size[1]) // 2
    return (x if kind == "label" else x + w - size[0]), (y - size[1]) // 2


def layout_problems(plans: list[dict]) -> list[str]:
    """Every place where two pieces of text would touch, or text would spill out of its band."""
    x, y, w, h = PANEL
    problems = []
    for plan in plans:
        where = f"scene '{plan['scene'].get('name', 'unnamed')}'"
        items = plan["overlays"]
        for item in items:
            iw, ih = item["size"]
            band = y if item["kind"] in ("label", "tag") else H - y - h
            if item["kind"] != "layer" and ih > band - 2 * BAND_MARGIN:
                problems.append(f"{where}: '{item.get('text', '')}' is too tall for its band; shorten it to one line")
            if item["kind"] != "layer" and iw > w:
                problems.append(f"{where}: '{item.get('text', '')}' is too wide for the screen width")
            if item["kind"] == "label" and "card" in plan["scene"]:
                problems.append(f"{where}: label '{item.get('text', '')}' would sit on the card; cards carry no labels")
            if item["kind"] == "label" and item["at"] >= plan.get("length", float("inf")):
                problems.append(f"{where}: label '{item.get('text', '')}' starts after the shot ends")
        for a, b in ((a, b) for i, a in enumerate(items) for b in items[i + 1:]):
            overlap = a["at"] < b["at"] + b["for"] and b["at"] < a["at"] + a["for"]
            kinds = {a["kind"], b["kind"]}
            if overlap and kinds == {"label"}:
                problems.append(f"{where}: labels '{a.get('text', '')}' and '{b.get('text', '')}' show at the same time")
            if overlap and kinds == {"label", "tag"} and a["size"][0] + b["size"][0] + BAND_MARGIN > w:
                problems.append(f"{where}: label '{(a if a['kind'] == 'label' else b).get('text', '')}' "
                                "meets the speed tag; shorten its note")
    return problems


def overlay_filter(k: int, item: dict, source: str, out: str) -> str:
    """Filter-graph part that draws overlay input k: labels, tags and card layers fade in while rising a few
    pixels on an ease-out curve (fast start, no overshoot); captions cut in and out like subtitles."""
    x, y = place(item["kind"], item["size"])
    a, b = item["at"], item["at"] + item["for"]
    when = f"enable='between(t,{a:.2f},{b:.2f})'"
    if item["kind"] == "caption":
        return f"[{source}][{k}:v]overlay=x={x}:y={y}:{when}[{out}]"
    rise, dur = (CARD_RISE, CARD_IN) if item["kind"] == "layer" else (LABEL_RISE, LABEL_IN)
    fades = f"fade=t=in:st={a:.2f}:d={dur}:alpha=1"
    if item["kind"] != "layer":
        fades += f",fade=t=out:st={b - LABEL_OUT:.2f}:d={LABEL_OUT}:alpha=1"
    ease = f"{rise}*pow(1-clip((t-{a:.2f})/{dur},0,1),{EASE_POWER})"
    return (f"[{k}:v]format=rgba,{fades}[f{k}];"
            f"[{source}][f{k}]overlay=x={x}:y='{y}+{ease}':eval=frame:{when}[{out}]")


# ---------- media helpers ----------

def ffmpeg() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(args: list[str]) -> None:
    result = subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", *args],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise SystemExit(f"ffmpeg failed:\n{result.stderr.strip()[-2000:]}")


def frame_size(path: Path) -> tuple[int, int]:
    import av
    with av.open(str(path)) as media:
        video = media.streams.video[0].codec_context
        return video.width, video.height


def duration(path: Path) -> float:
    import av
    with av.open(str(path)) as media:
        if media.duration:
            return media.duration / 1_000_000
        stream = media.streams.video[0] if media.streams.video else media.streams[0]
        if stream.duration:
            return float(stream.duration * stream.time_base)
        # Files without a duration header, such as browser recordings: read the last packet time.
        last = max((pkt.pts for pkt in media.demux(stream) if pkt.pts is not None), default=0)
        return float((last - (stream.start_time or 0)) * stream.time_base)


def media_files(raw: Path) -> tuple[list[Path], Path]:
    videos = sorted(p for p in raw.iterdir() if p.suffix.lower() in VIDEO_EXT)
    audios = sorted(p for p in raw.iterdir() if p.suffix.lower() in AUDIO_EXT)
    named = [a for a in audios if a.stem.lower().startswith(("voiceover", "vo"))]
    if not (named or audios):
        raise SystemExit(f"No voice-over audio in {raw}. Name it voiceover.m4a (or .mp3, .wav).")
    return videos, (named or audios)[0]


# ---------- analyze ----------

def transcribe(audio: Path) -> list[dict]:
    import numpy as np
    from faster_whisper import WhisperModel
    # Decode with ffmpeg ourselves: faster-whisper's own decoder breaks on newer PyAV releases.
    decoded = subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-i", str(audio),
                              # no loudness levelling here: it lifts the pauses that separate the sections
                              "-af", "highpass=f=80", "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                             capture_output=True)
    if decoded.returncode:
        raise SystemExit(f"Could not read the voice-over {audio.name}:\n"
                         f"{decoded.stderr.decode('utf-8', 'replace').strip()[-1500:]}")
    pcm = decoded.stdout
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(np.frombuffer(pcm, dtype=np.float32), word_timestamps=True, vad_filter=True,
                                   initial_prompt=VOCABULARY)
    return [{"start": s.start, "end": s.end, "text": s.text,
             "words": [[w.start, w.end, w.word] for w in (s.words or [])]} for s in segments]


def contact_sheets(video: Path, out_dir: Path) -> list[Path]:
    from PIL import Image, ImageDraw
    length = duration(video)
    every = max(2.0, round(length / 96, 1))  # at most about 96 stills per recording
    frames = out_dir / f"{video.stem}-frames"
    frames.mkdir(parents=True, exist_ok=True)
    for old in frames.glob("*.jpg"):
        old.unlink()
    run(["-i", str(video), "-vf", f"fps=1/{every},scale=480:-2", "-q:v", "4", str(frames / "f_%04d.jpg")])
    stills = sorted(frames.glob("*.jpg"))
    sheets = []
    for n in range(0, len(stills), 16):
        batch = stills[n:n + 16]
        tw, th = Image.open(batch[0]).size
        sheet = Image.new("RGB", (tw * 4, (th + 24) * ((len(batch) + 3) // 4)), "white")
        draw = ImageDraw.Draw(sheet)
        for k, still in enumerate(batch):
            x, y = (k % 4) * tw, (k // 4) * (th + 24)
            sheet.paste(Image.open(still), (x, y + 24))
            t = (n + k + 0.5) * every  # the fps filter keeps the last frame of each slot, half an interval in
            draw.text((x + 6, y + 5), f"{video.name}  {int(t // 60)}:{t % 60:04.1f}  ({t:.1f} s)", fill="black")
        path = out_dir / f"{video.stem}-sheet-{n // 16 + 1}.png"
        sheet.save(path)
        sheets.append(path)
    return sheets


def draft_edl(audio: Path, sections: list[dict], videos: list[Path]) -> str:
    lines = ["# Draft edit list. For each clip scene, fill clip, in and out (seconds) from the contact sheets.",
             f"# Recordings: {', '.join(v.name for v in videos) or 'none yet'}", "",
             "[project]", f'voiceover = "{audio.name}"', 'output = "out/chaabi-demo.mp4"', ""]
    for i, section in enumerate(sections, 1):
        kind = "title" if i == 1 else "close" if i == len(sections) and i > 1 else "clip"
        lines += ["[[scene]]", f'name = "section {i}"', f"section = {i}",
                  f"# {section['start']:.1f}-{section['end']:.1f} s: {section['text'][:90]}"]
        if kind == "clip":
            lines += ['clip = ""', "in = 0.0", "out = 0.0",
                      "# layout = \"phone\"   # for a vertical phone recording",
                      "# zoom = { rect = [x, y, width], at = 1.0, for = 1.2, back = 6.0 }   # back: zoom out again",
                      '# labels = [ { text = "photo-agent", note = "finds document photos by their text", '
                      "at = 0.5, for = 5.0 } ]"]
        else:
            lines.append(f'card = "{kind}"')
        lines.append("")
    return "\n".join(lines)


def analyze(raw: Path) -> None:
    videos, audio = media_files(raw)
    work = raw / "work"
    work.mkdir(exist_ok=True)
    print(f"Voice-over: {audio.name} ({duration(audio):.1f} s)")
    segments = transcribe(audio)
    sections = split_sections(segments)
    (work / "voiceover.json").write_text(json.dumps({"segments": segments, "sections": sections}, indent=1),
                                         encoding="utf-8")
    for i, s in enumerate(sections, 1):
        print(f"  section {i}: {s['start']:6.1f}-{s['end']:6.1f} s  {s['text'][:80]}")
    for video in videos:
        sheets = contact_sheets(video, work)
        print(f"Recording: {video.name} ({duration(video):.1f} s), {len(sheets)} contact sheet(s)")
    draft = work / "edl.draft.toml"
    draft.write_text(draft_edl(audio, sections, videos), encoding="utf-8")
    print(f"Draft edit list: {draft}")


# ---------- render ----------

def overlay_pngs(plans: list[dict], out_dir: Path) -> Path:
    """Render every caption, label and speed tag as a transparent PNG in the brand fonts, each card as layers,
    and the screen panel's corner mask, whose path it returns."""
    import html

    from playwright.sync_api import sync_playwright
    sys.path.insert(0, str(HERE.parent / "media"))
    from make_gallery import FONTS, load

    from make_video_cards import PAGES, write_layers

    # One line each (nowrap), so layout_problems can measure exactly what will be drawn.
    styles = {
        "caption": "padding:10px 26px;border-radius:12px;background:#14213d;color:#f6f1e7;"
                   "font:500 36px/1.35 Mukta,sans-serif",
        "label": "align-items:center;gap:18px;color:rgba(246,241,231,.78);font:500 26px/1.3 Mukta,sans-serif",
        "tag": "padding:4px 14px;border-radius:999px;border:1.5px solid rgba(233,220,181,.5);color:#e9dcb5;"
               "font:600 20px/1.3 Mukta,sans-serif;letter-spacing:.04em",
    }
    divider = "<i style='width:2px;height:26px;background:rgba(246,241,231,.25)'></i>"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        tab = browser.new_page(viewport={"width": W, "height": H})
        for s, plan in enumerate(plans):
            for k, item in enumerate(plan["overlays"]):
                body = html.escape(item["text"])
                if item["kind"] == "label":
                    body = f"<b style='font:700 32px/1.2 Eczar,serif;color:#c9a227'>{body}</b>"
                    if item.get("note"):
                        body += f"{divider}<span>{html.escape(item['note'])}</span>"
                load(tab, f"<!doctype html><html><head><meta charset='utf-8'>{FONTS}</head>"
                          f"<body style='margin:0;background:transparent'><div id='o' style='display:inline-flex;"
                          f"white-space:nowrap;{styles[item['kind']]}'>{body}</div></body></html>")
                item["png"] = out_dir / f"s{s:02d}-o{k:02d}.png"
                tab.locator("#o").screenshot(path=str(item["png"]), omit_background=True)
                item["size"] = png_size(item["png"])
            if "card" in plan["scene"]:
                base, *layers = write_layers(tab, PAGES[Path(CARDS[plan["scene"]["card"]]).stem],
                                             out_dir / f"s{s:02d}-card")
                plan["base"] = base
                plan["overlays"] = [{"kind": "layer", "png": png, "size": (W, H), "for": plan["length"] - at,
                                     "at": at} for png, at in
                                    ((png, CARD_DELAY + j * CARD_STAGGER) for j, png in enumerate(layers))
                                    ] + plan["overlays"]
        # Navy corners with a clear middle, laid over the screen so it reads as a rounded panel.
        pw, ph = PANEL[2:]
        tab.set_content(f"<!doctype html><body style='margin:0;background:transparent'><div id='o' style='width:{pw}px;"
                        f"height:{ph}px;overflow:hidden'><div style='height:100%;border-radius:{CORNER}px;"
                        f"box-shadow:0 0 0 {CORNER}px {NAVY.replace('0x', '#')}'></div></div></body>")
        corners = out_dir / "panel-corners.png"
        tab.locator("#o").screenshot(path=str(corners), omit_background=True)
        browser.close()
    return corners


def png_size(path: Path) -> tuple[int, int]:
    width, height = struct.unpack(">II", path.read_bytes()[16:24])  # the IHDR chunk of every PNG
    return width, height


def scene_plan(edl: dict, sections: list[dict]) -> list[dict]:
    """Resolve each scene's narration window, length, speed and overlays."""
    plans = []
    fixes = {**FIXES, **edl.get("project", {}).get("fixes", {})}
    for scene in edl["scene"]:
        if "section" in scene:
            sec = sections[scene["section"] - 1]
            vo = [max(0.0, sec["start"] - PAD_BEFORE), sec["end"] + PAD_AFTER]
            words = sec["words"]
        elif "vo" in scene:
            vo = [float(v) for v in scene["vo"]]
            words = [w for s in sections for w in s["words"] if vo[0] <= w[0] < vo[1]]
        else:
            vo, words = None, []
        length = (vo[1] - vo[0]) if vo else float(scene["duration"])
        length = max(1, round(length * FPS)) / FPS  # whole frames, so picture and sound never drift apart
        if vo:
            vo[1] = vo[0] + length
        plan = {"scene": scene, "vo": vo, "length": length, "speed": 1.0, "hold": 0.0, "overlays": []}
        if "clip" in scene:
            plan["speed"], plan["hold"] = fit(scene["out"] - scene.get("in", 0.0), length)
            if plan["speed"] > MAX_SPEED:
                print(f"Warning: {scene.get('name')} plays at {plan['speed']:.0f}x; pick a shorter in/out range.")
            if plan["speed"] > 1.05:
                shown = f"{plan['speed']:.1f}" if plan["speed"] < 3 else f"{plan['speed']:.0f}"
                plan["overlays"].append({"kind": "tag", "text": f"Sped up {shown}×",
                                         "at": 0, "for": length})
        offset = vo[0] if vo else 0.0
        if scene.get("captions", True):
            captions = chunk_captions(words)
            for k, (a, b, text) in enumerate(captions):
                end = min(b + 0.15, captions[k + 1][0]) if k + 1 < len(captions) else b + 0.15
                plan["overlays"].append({"kind": "caption", "text": fix_words(text, fixes),
                                         "at": max(0.0, a - offset), "for": end - a})
        plan["overlays"] += [{**label, "kind": "label"} for label in scene.get("labels", [])]
        plans.append(plan)
    return plans


def render_scene(plan: dict, raw: Path, out: Path, fast: bool, first: bool, last: bool, corners: Path) -> None:
    """Cards fill the frame; recordings and images sit in the screen panel, with text only in the bands around it."""
    scene, length = plan["scene"], plan["length"]
    px, py, pw, ph = PANEL
    fit_panel = (f"scale={pw}:{ph}:force_original_aspect_ratio=decrease,pad={pw}:{ph}:(ow-iw)/2:(oh-ih)/2:"
                 f"color={NAVY},setsar=1")
    if "card" in scene:
        inputs = ["-loop", "1", "-t", f"{length + 0.5}", "-i", str(plan["base"])]
        chain = [f"fps={FPS}", "setsar=1"]
    else:
        if "clip" in scene:
            start = scene.get("in", 0.0)
            inputs = ["-ss", f"{start}", "-t", f"{scene['out'] - start}", "-i", str(raw / scene["clip"])]
            layout = (f"scale=-2:{ph},pad={pw}:{ph}:(ow-iw)/2:0:color={NAVY},setsar=1"
                      if scene.get("layout") == "phone" else fit_panel)
            # Always pad with the last frame: recordings of a still screen can end early, and -t trims the excess.
            crop = ["crop={2}:{3}:{0}:{1}".format(*scene["crop"])] if "crop" in scene else []
            chain = [f"setpts=(PTS-STARTPTS)/{plan['speed']}", f"fps={FPS}", *crop, layout,
                     f"tpad=stop_mode=clone:stop_duration={length:.3f}"]
        else:
            inputs = ["-loop", "1", "-t", f"{length + 0.5}", "-i", str(raw / scene["image"])]
            chain = [f"fps={FPS}", fit_panel]
        zoom = scene.get("zoom")
        if zoom and not fast:
            chain += [f"scale={pw * 2}:{ph * 2}",
                      zoom_expr(zoom["rect"], zoom.get("at", 0), zoom.get("for", 1.2), zoom.get("back"))]
        chain.append(f"pad={W}:{H}:{px}:{py}:color={NAVY}")
    blurs, source = blur_graph(scene.get("blur", []), scene.get("in", 0.0)) if "clip" in scene else ([], "0:v")
    graph, label = [*blurs, f"[{source}]{','.join(chain)}[v0]"], "v0"
    for k, item in enumerate(plan["overlays"], 1):
        looped = [] if item["kind"] == "caption" else ["-loop", "1", "-framerate", str(FPS), "-t", f"{length:.3f}"]
        inputs += [*looped, "-i", str(item["png"])]
        graph.append(overlay_filter(k, item, label, f"v{k}"))
        label = f"v{k}"
    if "card" not in scene:
        inputs += ["-i", str(corners)]
        graph.append(f"[{label}][{len(plan['overlays']) + 1}:v]overlay=x={px}:y={py}[vc]")
        label = "vc"
    # Fades come last so text fades with the picture.
    fades = (["fade=t=in:st=0:d=0.6"] if first else
             [f"fade=t=in:st=0:d={SECTION_FADE}:color={NAVY}"] if scene.get("fade_in") and "card" not in scene else [])
    if last:
        fades.append(f"fade=t=out:st={max(0, length - 0.9):.2f}:d=0.9")
    if fades:
        graph.append(f"[{label}]{','.join(fades)}[vf]")
        label = "vf"
    quality = ["-preset", "ultrafast", "-crf", "30"] if fast else ["-preset", "medium", "-crf", "18"]
    run([*inputs, "-filter_complex", ";".join(graph), "-map", f"[{label}]", "-t", f"{length:.3f}", "-an",
         "-c:v", "libx264", *quality, "-pix_fmt", "yuv420p", "-r", str(FPS), str(out)])


def render_audio(plans: list[dict], voiceover: Path, out: Path) -> None:
    graph = []
    for k, plan in enumerate(plans):
        if plan["vo"]:
            a, b = plan["vo"]
            graph.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,{MONO},"
                         f"apad=whole_dur={plan['length']:.3f}[a{k}]")
        else:
            graph.append(f"aevalsrc=0:d={plan['length']:.3f}:s=48000,{MONO}[a{k}]")
    total = sum(p["length"] for p in plans)
    graph.append("".join(f"[a{k}]" for k in range(len(plans))) + f"concat=n={len(plans)}:v=0:a=1,"
                 f"highpass=f=80,afftdn=nf=-40,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.3,"
                 f"afade=t=out:st={max(0, total - 0.9):.2f}:d=0.9,aresample=48000[aout]")
    run(["-i", str(voiceover), "-filter_complex", ";".join(graph), "-map", "[aout]", "-c:a", "aac", "-b:a", "192k",
         str(out)])


def render(edl_path: Path, fast: bool) -> Path:
    if not edl_path.is_file():
        raise SystemExit(f"Edit list not found: {edl_path}. Copy work/edl.draft.toml to work/edl.toml and fill it.")
    edl_path = edl_path.resolve()
    try:
        edl = tomllib.loads(edl_path.read_text(encoding="utf-8-sig"))
    except tomllib.TOMLDecodeError as error:
        raise SystemExit(f"Edit list is not valid TOML: {error}. Write Windows paths in single quotes, "
                         "like raw = 'C:\\Users\\...'.")
    default_raw = edl_path.parent.parent if edl_path.parent.name == "work" else edl_path.parent
    raw = (edl_path.parent / edl.get("project", {}).get("raw", default_raw)).resolve()
    work = raw / "work"
    transcript = work / "voiceover.json"
    if not transcript.exists():
        raise SystemExit(f"Run analyze on {raw} first.")
    sections = json.loads(transcript.read_text(encoding="utf-8"))["sections"]
    durations, sizes = {}, {}
    for path in raw.iterdir():
        if path.suffix.lower() in VIDEO_EXT:
            try:
                durations[path.name], sizes[path.name] = duration(path), frame_size(path)
            except Exception as error:  # PyAV raises several types; one bad file must not stop the render
                print(f"Skipping unreadable recording {path.name}: {error}")
    files = {p.name for p in raw.iterdir() if p.is_file()}
    voiceover = raw / edl.get("project", {}).get("voiceover", "")
    vo_length = duration(voiceover) if voiceover.is_file() else None
    problems = check_edl(edl, sections, durations, files, vo_length, sizes)
    if problems:
        raise SystemExit("Fix the edit list:\n- " + "\n- ".join(problems))
    plans = scene_plan(edl, sections)
    too_long = length_problem(plans)
    if too_long:
        raise SystemExit(too_long)
    pngs = work / "overlays"
    pngs.mkdir(exist_ok=True)
    corners = overlay_pngs(plans, pngs)
    crowded = layout_problems(plans)
    if crowded:
        raise SystemExit("Text would touch or spill out of its band:\n- " + "\n- ".join(crowded))
    parts = []
    for k, plan in enumerate(plans):
        part = work / f"scene-{k:02d}.mp4"
        print(f"Scene {k + 1}/{len(plans)}: {plan['scene'].get('name', '')} · {plan['length']:.1f} s"
              + (f" · {plan['speed']:.1f}x" if plan["speed"] > 1.05 else ""))
        render_scene(plan, raw, part, fast, k == 0, k == len(plans) - 1, corners)
        parts.append(part)
    audio = work / "audio.m4a"
    render_audio(plans, voiceover, audio)
    listing = work / "scenes.txt"
    quoted = (p.as_posix().replace("'", "'\\''") for p in parts)
    listing.write_text("".join(f"file '{q}'\n" for q in quoted), encoding="utf-8")
    out = raw / edl["project"].get("output", "out/chaabi-demo.mp4")
    if fast:
        out = out.with_name(out.stem + "-preview.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    run(["-f", "concat", "-safe", "0", "-i", str(listing), "-i", str(audio), "-map", "0:v", "-map", "1:a",
         "-c", "copy", "-shortest", "-movflags", "+faststart", str(out)])
    print(f"Video: {out} ({duration(out):.1f} s)")
    print(f"Review sheets: {frames(out)}")
    return out


def frames(video: Path) -> Path:
    review = video.parent / f"{video.stem}-review"
    contact_sheets(video, review)
    return review


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("analyze").add_argument("raw", type=Path)
    render_cmd = sub.add_parser("render")
    render_cmd.add_argument("edl", type=Path)
    render_cmd.add_argument("--fast", action="store_true", help="low-quality preview, no zooms")
    sub.add_parser("frames").add_argument("video", type=Path)
    args = parser.parse_args()
    if args.command == "analyze":
        analyze(args.raw)
    elif args.command == "render":
        render(args.edl, args.fast)
    else:
        print(frames(args.video))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
