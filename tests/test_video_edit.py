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
