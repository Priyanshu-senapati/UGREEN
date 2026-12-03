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
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = {"title": "00-title.png", "nas": "01-on-the-nas.png", "close": "02-close.png"}
W, H, FPS = 1920, 1080, 30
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


def check_edl(edl: dict, sections: list[dict], durations: dict[str, float],
              files: set[str] | None = None, vo_length: float | None = None) -> list[str]:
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


def zoom_expr(rect: list[float], at: float, dur: float, back: float | None = None) -> str:
    """zoompan expressions that ease from the full frame to `rect` (x, y, width in 1920x1080 pixels),
    and back out again from `back` seconds if given."""
    x, y, w = rect[:3]
    z = W / w
    cx, cy = (x + w / 2) / W, (y + w * 9 / 16 / 2) / H
    d = max(dur, 0.01)
    ease_in = f"(st(1,clip((it-{at})/{d},0,1))*0+ld(1)*ld(1)*(3-2*ld(1)))"
    ease_out = f"(st(2,clip((it-{back if back is not None else 1e9})/{d},0,1))*0+ld(2)*ld(2)*(3-2*ld(2)))"
    p = f"({ease_in}-{ease_out})"
    return (f"zoompan=z='1+({z}-1)*{p}'"
            f":x='max(0,min(iw-iw/zoom,(0.5+({cx}-0.5)*{p})*iw-iw/zoom/2))'"
            f":y='max(0,min(ih-ih/zoom,(0.5+({cy}-0.5)*{p})*ih-ih/zoom/2))':d=1:s={W}x{H}:fps={FPS}")


# ---------- media helpers ----------

def ffmpeg() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(args: list[str]) -> None:
    result = subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", *args],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise SystemExit(f"ffmpeg failed:\n{result.stderr.strip()[-2000:]}")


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
            t = (n + k) * every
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

def overlay_pngs(plans: list[dict], out_dir: Path) -> None:
    """Render every caption, label and speed tag as a transparent PNG in the brand fonts."""
    import html

    from playwright.sync_api import sync_playwright
    sys.path.insert(0, str(HERE.parent / "media"))
    from make_gallery import FONTS, load

    styles = {
        "caption": "padding:14px 30px;border-radius:16px;background:rgba(20,33,61,.9);color:#f6f1e7;"
                   "font:600 40px/1.3 Mukta,sans-serif;max-width:1640px;text-align:center",
        "label": "align-items:baseline;gap:14px;padding:12px 24px;border-radius:999px;background:#fffdf8;"
                 "border:2px solid #c9a227;color:#14213d;font:500 28px/1.3 Mukta,sans-serif;max-width:1700px",
        "tag": "padding:8px 18px;border-radius:999px;background:rgba(20,33,61,.85);color:#e9dcb5;"
               "font:600 24px/1.2 Mukta,sans-serif",
    }
    with sync_playwright() as p:
        browser = p.chromium.launch()
        tab = browser.new_page(viewport={"width": W, "height": 400})
        for s, plan in enumerate(plans):
            for k, item in enumerate(plan["overlays"]):
                body = html.escape(item["text"])
                if item.get("note"):
                    body = (f"<b style='font-family:Eczar,serif;font-weight:700'>{body}</b>"
                            f"<span>{html.escape(item['note'])}</span>")
                load(tab, f"<!doctype html><html><head><meta charset='utf-8'>{FONTS}</head>"
                          f"<body style='margin:0;background:transparent'><div id='o' style='display:inline-flex;"
                          f"{styles[item['kind']]}'>{body}</div></body></html>")
                item["png"] = out_dir / f"s{s:02d}-o{k:02d}.png"
                tab.locator("#o").screenshot(path=str(item["png"]), omit_background=True)
        browser.close()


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
                                         "at": 0, "for": length, "pos": "tr"})
        offset = vo[0] if vo else 0.0
        if scene.get("captions", True):
            captions = chunk_captions(words)
            for k, (a, b, text) in enumerate(captions):
                end = min(b + 0.15, captions[k + 1][0]) if k + 1 < len(captions) else b + 0.15
                plan["overlays"].append({"kind": "caption", "text": fix_words(text, fixes),
                                         "at": max(0.0, a - offset), "for": end - a, "pos": "bottom"})
        plan["overlays"] += [{"kind": "label", "pos": "tl", **label} for label in scene.get("labels", [])]
        plans.append(plan)
    return plans


def render_scene(plan: dict, raw: Path, out: Path, fast: bool, first: bool, last: bool) -> None:
    scene, length = plan["scene"], plan["length"]
    fit_frame = (f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:"
                 f"color={NAVY},setsar=1")
    if "clip" in scene:
        start = scene.get("in", 0.0)
        inputs = ["-ss", f"{start}", "-t", f"{scene['out'] - start}", "-i", str(raw / scene["clip"])]
        layout = (f"scale=-2:{H - 80},pad={W}:{H}:(ow-iw)/2:40:color={NAVY},setsar=1"
                  if scene.get("layout") == "phone" else fit_frame)
        # Always pad with the last frame: recordings of a still screen can end early, and -t trims the excess.
        chain = [f"setpts=(PTS-STARTPTS)/{plan['speed']}", f"fps={FPS}", layout,
                 f"tpad=stop_mode=clone:stop_duration={length:.3f}"]
        zoom = scene.get("zoom")
    else:
        image = HERE.parent / "media" / "video" / CARDS[scene["card"]] if "card" in scene else raw / scene["image"]
        inputs = ["-loop", "1", "-t", f"{length + 0.5}", "-i", str(image)]
        chain = [f"fps={FPS}", fit_frame]
        zoom = scene.get("zoom", {"rect": [37, 21, 1846], "at": 0, "for": length})  # a slow 4% push-in
    if zoom and not fast:
        chain += [f"scale={W * 2}:{H * 2}",
                  zoom_expr(zoom["rect"], zoom.get("at", 0), zoom.get("for", 1.2), zoom.get("back"))]
    if first:
        chain.append("fade=t=in:st=0:d=0.6")
    if last:
        chain.append(f"fade=t=out:st={max(0, length - 0.9):.2f}:d=0.9")
    graph, label = [f"[0:v]{','.join(chain)}[v0]"], "v0"
    positions = {"bottom": "x=(W-w)/2:y=H-h-56", "tl": "x=56:y=56", "tr": "x=W-w-56:y=56",
                 "bl": "x=56:y=H-h-170"}
    for k, item in enumerate(plan["overlays"], 1):
        inputs += ["-i", str(item["png"])]
        a, b = item["at"], item["at"] + item["for"]
        graph.append(f"[{label}][{k}:v]overlay={positions[item['pos']]}:enable='between(t,{a:.2f},{b:.2f})'[v{k}]")
        label = f"v{k}"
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
    durations = {}
    for path in raw.iterdir():
        if path.suffix.lower() in VIDEO_EXT:
            try:
                durations[path.name] = duration(path)
            except Exception as error:  # PyAV raises several types; one bad file must not stop the render
                print(f"Skipping unreadable recording {path.name}: {error}")
    files = {p.name for p in raw.iterdir() if p.is_file()}
    voiceover = raw / edl.get("project", {}).get("voiceover", "")
    vo_length = duration(voiceover) if voiceover.is_file() else None
    problems = check_edl(edl, sections, durations, files, vo_length)
    if problems:
        raise SystemExit("Fix the edit list:\n- " + "\n- ".join(problems))
    plans = scene_plan(edl, sections)
    too_long = length_problem(plans)
    if too_long:
        raise SystemExit(too_long)
    pngs = work / "overlays"
    pngs.mkdir(exist_ok=True)
    overlay_pngs(plans, pngs)
    parts = []
    for k, plan in enumerate(plans):
        part = work / f"scene-{k:02d}.mp4"
        print(f"Scene {k + 1}/{len(plans)}: {plan['scene'].get('name', '')} · {plan['length']:.1f} s"
              + (f" · {plan['speed']:.1f}x" if plan["speed"] > 1.05 else ""))
        render_scene(plan, raw, part, fast, k == 0, k == len(plans) - 1)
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
