# Demo video pipeline

`edit.py` turns raw screen recordings and a separate voice-over into the finished demo. It cuts each clip to the length of its narration, speeds up waiting time and labels it "Sped up", and adds slow zooms, the title, NAS and closing cards, capability labels and brand-font subtitles. It also cleans and levels the audio (−14 LUFS), and exports a 1080p MP4. Everything runs on this laptop; nothing is uploaded.

## On the test day: your part

1. **Record the screen** at 1920×1080 with OBS or the Windows Game Bar (Win+Alt+R). Use one continuous take per scenario, and don't stop while the NAS is thinking. Name the files after the run-book scenarios:
   `s1-setup.mp4`, `s2-hospital.mp4`, `s6-change.mp4`, `s7-album.mp4`, `s8-card.mp4`, `s9-plain.mp4`. Name phone recordings of the family viewer `phone-card.mp4`, and record them with HDR video turned off (HDR clips look washed out after editing).
   - Browser at 125% zoom, notifications and bookmarks hidden, about 2 seconds of stillness before and after each action.
   - Never show the temporary NAS password or the login page.
2. **Record the voice-over** as one separate audio file, `voiceover.m4a` (a phone voice memo in a quiet room is fine).
   - Read the five sections of the voice-over in [`docs/finalist-day.md`](../docs/finalist-day.md#demo-video-english-aim-for-3-minutes), in order, with the real numbers filled in.
   - Leave about **3 seconds of silence between sections** (the script splits there), and 5 seconds of silence at the end.
   - If you fluff a line, pause, and read the whole section again. Say which take to use.
3. **Put everything in one folder**, `C:\Users\priyanshu\Videos\chaabi-raw\`, and say "the footage is in".

## Then: the edit (Claude)

```bash
.venv/Scripts/python video/edit.py analyze C:/Users/priyanshu/Videos/chaabi-raw
```

This transcribes the voice-over (Whisper `small.en`, offline), splits it into sections at the pauses, and makes time-stamped contact sheets of every recording in `chaabi-raw/work/`. It also writes `work/edl.draft.toml`. The draft is copied to `work/edl.toml`, and each clip scene gets its `clip`, `in` and `out` from the contact sheets.

```bash
.venv/Scripts/python video/edit.py render C:/Users/priyanshu/Videos/chaabi-raw/work/edl.toml --fast   # quick preview
.venv/Scripts/python video/edit.py render C:/Users/priyanshu/Videos/chaabi-raw/work/edl.toml          # final
```

The final video lands in `chaabi-raw/out/chaabi-demo.mp4`, with review contact sheets beside it. Watch it once, end to end, before uploading.

## Edit list reference

```toml
[project]
voiceover = "voiceover.m4a"
output = "out/chaabi-demo.mp4"
fixes = { "Chabi" = "Chaabi" }        # optional: more caption corrections

[[scene]]
name = "opening title"
card = "title"                        # title, nas or close (media/video/*.png); or image = "file.png"
duration = 2.5                        # a silent scene; otherwise section = n or vo = [start, end]
captions = false

[[scene]]
name = "setup runs"
clip = "s1-setup.mp4"                 # a recording in the raw folder
in = 42.0                             # seconds into the recording
out = 410.0                           # a long range is sped up to fit, and labelled "Sped up"
section = 2                           # the voice-over section that plays over it
layout = "phone"                      # optional, for a vertical phone recording
zoom = { rect = [600, 200, 960], at = 3.0, for = 1.2, back = 7.0 }   # x, y, width of the area to fill the frame
labels = [ { text = "photo-agent", note = "finds document photos by their text", at = 1.0, for = 5.0, pos = "bl" } ]
```

Label positions: `tl`, `tr`, `bl` (above the subtitles). The tool reports every problem in the edit list at once, before rendering anything.

## Install

```bash
.venv/Scripts/python -m pip install -r video/requirements.txt
```

`imageio-ffmpeg` brings its own ffmpeg; `faster-whisper` downloads the `small.en` model (about 480 MB) on first use. Rendering the overlays loads the brand fonts from Google Fonts, so it needs a network connection.
