import re
from package_rules import REFS_DIR, read, checker_violations
DOC = REFS_DIR / "execution-contract.md"
FIELDS = ("Precondition", "Permissions", "Agent and action", "Expected output",
          "Approval", "Failure condition", "Recovery", "Continue")
OPERATIONS = {
    1: "Skill", 2: "`ug-filesystem` `stat`", 3: "`ug-filesystem` `find`", 4: "`ug-photo` `search-picture`",
    5: "`ug-document` `extract`", 6: "`ug-photo` `vision-vlm`", 7: "`ug-document` `translate`",
    8: "`ug-knowledge` `audio-transcription`", 9: "`ug-document` `reconcile`",
    10: "`ug-knowledge` `process-materials`", 11: "Skill", 12: "`ug-knowledge` `save-text`",
    13: "`ug-filesystem` `stat`", 14: "`ug-filemgr` `tag-add-file`", 15: "`ug-filesystem` `find`",
    16: "`ug-filesystem` `find`", 17: "`ug-knowledge` `process-materials`", 18: "`ug-document` `qa`",
    19: "`ug-knowledge` `save-text`", 20: "`ug-photo` `create-album-condition`", 21: "`ug-knowledge` `save-text`",
}

def blocks(text):
    parts = re.split(r"^### (\d+)\. ", text, flags=re.M)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}

def test_every_operation_has_eight_fields():
    found = blocks(read(DOC))
    assert sorted(found) == list(range(1, 22))
    for number, body in found.items():
        for field in FIELDS:
            assert f"**{field}:**" in body, (number, field)

def test_each_operation_names_its_action():
    found = blocks(read(DOC))
    for number, action in OPERATIONS.items():
        assert action in found[number], (number, action)
    # catalog 2.2.0 rules
    assert "no content option" in found[7] and "unspecified" in found[8]
    assert all("never an image or audio file" in found[n] and "read in full" in found[n] for n in (10, 17))

def test_ground_rules_statuses_and_not_searched():
    text = read(DOC)
    for token in ("completed", "failed", "cancelled", "waiting_user", "waiting_approval", "Not searched", "Partial"):
        assert token in text, token
    assert "done · failed · not checked" in text
    assert "explicitly reported that nothing matched" in text

def test_ten_approval_points():
    section = read(DOC).split("## Approval points", 1)[1]
    assert len(re.findall(r"^\d+\. ", section, flags=re.M)) == 10

def test_clean():
    assert checker_violations(read(DOC)) == []


def test_photo_only_families_still_reach_photo_search():
    assert "operations 3 and 4 both find nothing" in blocks(read(DOC))[3]


def test_operation_10_follows_the_money():
    body = blocks(read(DOC))[10]
    assert body.startswith("Follow the money and search for mentioned items")
    assert "bank statements and passbooks only" in body and "Money trail: not checked" in body

def test_failed_qa_kept_apart_from_not_stated():
    body = blocks(read(DOC))[18]
    assert "Could not read" in body and "Not checked" in body
