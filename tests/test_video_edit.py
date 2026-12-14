import sys

import pytest
from package_rules import ROOT

sys.path.insert(0, str(ROOT / "video"))
import edit  # noqa: E402

ONE_SECTION = [{"start": 0.0, "end": 1.0, "text": "x", "words": []}]


def test_sections_split_at_long_pauses():
    segments = [{"start": 0, "end": 3, "text": " One.", "words": [[0, 2.9, " One."]]},
                {"start": 3.5, "end": 6, "text": " Two.", "words": [[3.5, 5.9, " Two."]]},
                {"start": 9, "end": 12, "text": " Three.", "words": [[9, 11.9, " Three."]]}]
    sections = edit.split_sections(segments)
    assert [(s["start"], s["end"]) for s in sections] == [(0, 5.9), (9, 11.9)]
    assert sections[0]["text"] == "One. Two." and len(sections[0]["words"]) == 2
    # one segment running straight across a pause, as Whisper produces with a vocabulary prompt
    across = [{"start": 0, "end": 8, "text": " A. B.", "words": [[0, 2.0, " A."], [4.5, 5.5, " B."]]}]
    assert [s["text"] for s in edit.split_sections(across)] == ["A.", "B."]
    # no word timings: segment edges decide
    plain = [{"start": 0, "end": 3, "text": " X."}, {"start": 6, "end": 8, "text": " Y."}]
    assert [s["text"] for s in edit.split_sections(plain)] == ["X.", "Y."]


def test_captions_break_at_sentence_ends_pauses_and_length():
    words = [[0, .4, "Every"], [.4, .8, " family"], [.8, 1.2, " has"], [1.2, 1.6, " one"],
             [1.6, 2.0, " person."], [2.0, 2.4, " When"], [3.5, 3.9, " that"]]
    assert [text for _, _, text in edit.chunk_captions(words)] == ["Every family has one person.", "When", "that"]
    many = [[i * .2, i * .2 + .2, " word"] for i in range(40)]
    assert all(len(text) <= 46 for _, _, text in edit.chunk_captions(many))


def test_misheard_brand_words_are_fixed_as_whole_words_only():
    assert edit.fix_words("Ramesh says, set up Chabi. Ulyas agents", edit.FIXES) == \
        "Ramesh says, set up Chaabi. Uliya's agents"
    assert edit.fix_words("Chabiness stays", edit.FIXES) == "Chabiness stays"


def test_fit_speeds_up_long_clips_and_holds_short_ones():
    assert edit.fit(120, 30) == (4.0, 0.0)
    assert edit.fit(10, 12.5) == (1.0, 2.5)
    with pytest.raises(ValueError):
        edit.fit(0, 5)


def test_scene_plan_uses_whole_frames_and_captions_never_overlap():
    words = [[1.0, 1.4, "Every"], [1.4, 1.8, " family"], [1.8, 2.2, " has"], [2.2, 2.6, " one"],
             [2.6, 3.0, " person."], [3.05, 3.4, " When"]]
    sections = [{"start": 1.0, "end": 3.4, "text": "x", "words": words}]
    edl = {"project": {"voiceover": "vo.m4a"},
           "scene": [{"name": "s", "clip": "x.mp4", "in": 0, "out": 10, "section": 1}]}
    plan = edit.scene_plan(edl, sections)[0]
    frames = plan["length"] * edit.FPS
    assert abs(frames - round(frames)) < 1e-9 and plan["vo"][1] - plan["vo"][0] == pytest.approx(plan["length"])
    captions = [o for o in plan["overlays"] if o["kind"] == "caption"]
    assert len(captions) == 2 and captions[0]["at"] + captions[0]["for"] <= captions[1]["at"] + 1e-9
    assert [o["text"] for o in plan["overlays"] if o["kind"] == "tag"] == ["Sped up 3×"]


def test_check_edl_reports_every_problem_at_once():
    bad = {"project": {}, "scene": [{"name": "a", "card": "poster", "section": 9},
                                    {"name": "b", "clip": "x.mp4", "in": 5, "out": 2, "section": 1},
                                    {"name": "c"}]}
    found = "\n".join(edit.check_edl(bad, ONE_SECTION, {"x.mp4": 60.0}))
    for needle in ("voiceover", "card must be one of", "section 9 does not exist", "set in < out",
                   "exactly one of card", "exactly one of section"):
        assert needle in found, needle
    worse = {"project": {"voiceover": "vo.m4a"},
             "scene": [{"card": "title", "section": 1, "duration": 3},
                       {"clip": "x.mp4", "in": 0, "out": 9, "vo": [5, 2], "labels": [{"text": "x"}],
                        "zoom": {"rect": [1800, 0, 960]}},
                       {"image": "missing.png", "vo": [0, 99]}]}
    found = "\n".join(edit.check_edl(worse, ONE_SECTION, {"x.mp4": 60.0}, files={"x.mp4"}, vo_length=40.0))
    for needle in ("voice-over 'vo.m4a' not found", "exactly one of section", "start < end", "every label needs",
                   "zoom rect", "image 'missing.png' not found", "after the voice-over ends"):
        assert needle in found, needle
    good = {"project": {"voiceover": "vo.m4a"},
            "scene": [{"card": "title", "section": 1}, {"clip": "x.mp4", "in": 0, "out": 30, "duration": 4}]}
    assert edit.check_edl(good, ONE_SECTION, {"x.mp4": 60.0}) == []


def test_cut_longer_than_three_minutes_is_refused():
    # UGREEN's final submission allows a demo video of up to 3 minutes
    assert edit.length_problem([{"length": 120.0}, {"length": 60.0}]) is None
    assert "at most 180 s" in edit.length_problem([{"length": 120.0}, {"length": 60.5}])


def test_blur_boxes_hide_regions_in_recording_time():
    # Recording coordinates and seconds, so boxes match the contact sheets; -ss makes filter time start at `in`.
    parts, out = edit.blur_graph([{"rect": [10, 20, 300, 40], "from": 105, "to": 110}, {"rect": [0, 0, 50, 50]}], 100.0)
    graph = ";".join(parts)
    assert "crop=300:40:10:20" in graph and "overlay=10:20:enable='between(t,5.00,10.00)'" in graph
    assert "crop=50:50:0:0" in graph and graph.count("enable") == 1  # no from/to: the whole scene
    assert parts[0].startswith("[0:v]") and out == "bl2"
    assert edit.blur_graph([], 0.0) == ([], "0:v")


def test_check_edl_rejects_bad_blur_boxes():
    edl = {"project": {"voiceover": "v.m4a"},
           "scene": [{"clip": "a.mp4", "in": 0, "out": 5, "duration": 5,
                      "blur": [{"rect": [0, 0, 10]}, {"rect": [0, 0, 10, 10], "from": 4, "to": 2}]}]}
    problems = edit.check_edl(edl, ONE_SECTION, {"a.mp4": 10.0})
    assert sum("blur" in p for p in problems) == 2


def test_check_edl_checks_crop_boxes():
    # Crop is in recording pixels, so the chat can fill the frame instead of the desktop around it.
    scene = {"clip": "a.mp4", "in": 0, "out": 5, "duration": 5}
    good = {"project": {"voiceover": "v.m4a"}, "scene": [{**scene, "crop": [0, 160, 1720, 1220]}]}
    bad = {"project": {"voiceover": "v.m4a"}, "scene": [{**scene, "crop": [0, 0, 100]}, {**scene, "crop": [0, 0, 0, 9]}]}
    assert edit.check_edl(good, ONE_SECTION, {"a.mp4": 10.0}) == []
    assert sum("crop" in p for p in edit.check_edl(bad, ONE_SECTION, {"a.mp4": 10.0})) == 2


def _blur_problems(scene, sizes=None):
    edl = {"project": {"voiceover": "v.m4a"}, "scene": [{"vo": [0, 5], **scene}]}
    return [p for p in edit.check_edl(edl, ONE_SECTION, {"a.mp4": 100.0}, sizes=sizes) if "blur" in p or "crop" in p]


def test_a_blur_that_could_miss_is_an_error():
    # A privacy blur that silently fails would show the very thing it hides, so every way of missing must be loud.
    clip = {"clip": "a.mp4", "in": 10, "out": 20}
    assert "only works on a clip" in _blur_problems({"card": "title", "blur": [{"rect": [0, 0, 10, 10]}]})[0]
    assert "outside the shot" in _blur_problems({**clip, "blur": [{"rect": [0, 0, 10, 10], "from": 30, "to": 40}]})[0]
    assert "both from and to" in _blur_problems({**clip, "blur": [{"rect": [0, 0, 10, 10], "from": 12}]})[0]
    assert "100x50" in _blur_problems({**clip, "blur": [{"rect": [95, 0, 10, 10]}]}, {"a.mp4": (100, 50)})[0]
    assert "100x50" in _blur_problems({**clip, "crop": [0, 0, 100, 60]}, {"a.mp4": (100, 50)})[0]
    assert "at least 4x4" in _blur_problems({**clip, "blur": [{"rect": [0, 0, 2, 10]}]})[0]
    assert "rect = [x, y" in _blur_problems({**clip, "blur": ["0, 0, 10, 10"]})[0]  # a string, not a table
    assert _blur_problems({**clip, "blur": [{"rect": [90, 40, 10, 10], "from": 15, "to": 25}]}, {"a.mp4": (100, 50)}) == []


def test_text_sits_in_its_own_band_clear_of_the_screen():
    x, y, w, h = edit.PANEL
    lx, ly = edit.place("label", (600, 52))
    tx, ty = edit.place("tag", (180, 40))
    cx, cy = edit.place("caption", (800, 64))
    assert lx == x and ly + 52 <= y  # above the screen, on its left edge
    assert tx + 180 == x + w and ty + 40 <= y  # above the screen, on its right edge
    assert cy >= y + h and cy + 64 <= edit.H and cx == (edit.W - 800) // 2  # below the screen, centred
    assert edit.place("layer", (edit.W, edit.H)) == (0, 0)  # a card layer covers the frame


def test_layout_problems_catch_text_that_would_touch():
    def plan(*items): return {"scene": {"name": "s"}, "overlays": list(items)}
    label, tag = {"kind": "label", "at": 0, "for": 2, "size": (700, 52)}, {"kind": "tag", "at": 0, "for": 9, "size": (180, 40)}
    assert edit.layout_problems([plan(label, tag, {"kind": "caption", "at": 0, "for": 2, "size": (900, 64)})]) == []
    assert "speed tag" in edit.layout_problems([plan({**label, "size": (1400, 52)}, tag)])[0]
    assert "at the same time" in edit.layout_problems([plan(label, {**label, "at": 1.5})])[0]
    assert edit.layout_problems([plan(label, {**label, "at": 2.0})]) == []  # one after the other is fine
    assert "too tall" in edit.layout_problems([plan({"kind": "caption", "at": 0, "for": 2, "size": (900, 130)})])[0]
    assert "too wide" in edit.layout_problems([plan({"kind": "caption", "at": 0, "for": 2, "size": (1700, 64)})])[0]


def test_labels_ease_in_without_overshoot_and_captions_cut():
    label = edit.overlay_filter(3, {"kind": "label", "at": 1.0, "for": 2.0, "size": (600, 52)}, "v2", "v3")
    assert "fade=t=in:st=1.00:d=" in label and ":alpha=1" in label and "fade=t=out:st=2.80" in label
    assert "pow(1-clip((t-1.00)/" in label  # ease-out: fast start, settles with no overshoot
    layer = edit.overlay_filter(1, {"kind": "layer", "at": 0.3, "for": 5.0, "size": (1920, 1080)}, "v0", "v1")
    assert "fade=t=out" not in layer  # card layers stay until the scene ends
    caption = edit.overlay_filter(2, {"kind": "caption", "at": 0.5, "for": 1.0, "size": (800, 64)}, "v1", "v2")
    assert "fade" not in caption and caption.startswith("[v1][2:v]overlay=")


def test_layout_problems_catch_labels_that_would_be_lost_or_land_on_a_card():
    label = {"kind": "label", "text": "x", "at": 0, "for": 2, "size": (700, 52)}
    assert "too wide" in edit.layout_problems([{"scene": {}, "length": 5, "overlays": [{**label, "size": (1600, 52)}]}])[0]
    assert "card" in edit.layout_problems([{"scene": {"card": "title"}, "length": 5, "overlays": [label]}])[0]
    assert "after the shot ends" in edit.layout_problems([{"scene": {}, "length": 5, "overlays": [{**label, "at": 5}]}])[0]


def test_blur_check_survives_a_bad_in_or_out():
    edl = {"project": {"voiceover": "v.m4a"},
           "scene": [{"vo": [0, 5], "clip": "a.mp4", "in": "x", "out": 20, "blur": [{"rect": [0, 0, 9, 9], "from": 1, "to": 2}]}]}
    assert edit.check_edl(edl, ONE_SECTION, {"a.mp4": 100.0})  # problems listed, no TypeError
