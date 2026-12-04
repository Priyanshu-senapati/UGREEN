import base64
import sys
import threading
import urllib.error
import urllib.request

import pytest
from package_rules import ROOT

sys.path.insert(0, str(ROOT / "companion"))
import viewer  # noqa: E402

PASSWORD = "correct horse"
AUTH = {"Authorization": "Basic " + base64.b64encode(f"family:{PASSWORD}".encode()).decode()}
MAP = """# Family Map: Ramesh Sharma
`Found 2 items in 3 files · Conflict 1 · Expiring 0 · Missing 1 · Unverified 0 · Readiness: 3 of 5 checks · 4 photos left unopened`

| ID | Status |
|---|---|
| A1 | Conflict |

- Nominee: <script>alert(1)</script> · Verified · S1 p.2
"""


def test_render_headline_chips_and_escaping():
    out = viewer.render(MAP)
    assert "class='headline'" in out and "Readiness: 3 of 5 checks" in out
    assert "tile hot c-Conflict" in out and "hot c-Expiring" not in out  # only non-zero problems stand out
    assert 'class="chip c-Conflict"' in out and 'class="chip c-Verified"' in out
    assert "<script>" not in out and "&lt;script&gt;" in out
    assert "<table>" in out and "|---|" not in out


def test_one_line_map_from_the_nas_save_renders_as_lines():
    # NAS 4 Dec 2026: save-text strips line breaks, so the Skill writes the map with literal \n markers
    one_line = MAP.strip().replace("\n", "\\n")
    assert viewer.render(one_line) == viewer.render(MAP.strip())
    # a normal multi-line file keeps a literal backslash-n as text
    assert "a \\n b" in viewer.render("a \\n b\n\nc")


def test_phone_numbers_are_tappable_but_dates_are_not():
    out = viewer.render("- Agent R. Kulkarni 98450 00000 · Verified\n- TPA helpline 1800-000-4455\n\n"
                        "Saved 2026-11-10 10:42, premium ₹24,860, voice note S9 00:14–00:22")
    assert 'href="tel:9845000000"' in out and 'href="tel:18000004455"' in out
    assert out.count("tel:") == 2


def test_long_map_gets_sections_item_headings_and_a_way_home():
    out = viewer.render("# Family Map\n\n## 1. Header\n\n## 2. Setup record\n\n## 3. At a glance\n\n"
                        "## 4. Item cards\n\n**A1 · Life insurance: Jeevan Suraksha Life** · XXXX-4821 · Conflict\n"
                        "- Holder: Ramesh\n\n## 5. People and contacts")
    assert "<nav" in out and "href='#2-setup-record'" in out and "id='2-setup-record'" in out
    assert "<nav" not in viewer.render("# Card\n\n## Do first\n\n## Call\n\n## Where the originals are")
    assert "<h3 class='item'>" in out and 'class="chip c-Conflict"' in out
    assert "href='/'" in viewer.page("Family-Map_x.md", out, back=True)


def test_only_chaabi_files_inside_the_folder(tmp_path):
    (tmp_path / "Family-Map_20261203.md").write_text("# Map", encoding="utf-8")
    (tmp_path / "notes.md").write_text("x", encoding="utf-8")
    assert viewer.safe_file(tmp_path, "Family-Map_20261203.md")
    for bad in ("notes.md", "../Family-Map.md", "Family-Map/../../x.md", "/etc/passwd", "Family-Map_none.md"):
        assert viewer.safe_file(tmp_path, bad) is None, bad


def test_symlinks_and_large_files_are_refused(tmp_path):
    (tmp_path / "notes.md").write_text("private", encoding="utf-8")
    (tmp_path / "Family-Map_big.md").write_text("x" * (viewer.MAX_BYTES + 1), encoding="utf-8")
    assert viewer.safe_file(tmp_path, "Family-Map_big.md") is None
    try:
        (tmp_path / "Family-Map_link.md").symlink_to(tmp_path / "notes.md")
    except OSError:
        pytest.skip("symlinks need extra rights on this machine")
    assert viewer.safe_file(tmp_path, "Family-Map_link.md") is None


def test_basic_auth():
    assert viewer.authorised(AUTH["Authorization"], PASSWORD)
    assert not viewer.authorised(AUTH["Authorization"], "another password")
    assert not viewer.authorised("Basic !!!", PASSWORD) and not viewer.authorised("", PASSWORD)
    assert viewer.authorised(AUTH["Authorization"].replace("Basic", "basic"), PASSWORD)


def test_refuses_to_start_without_a_strong_password(monkeypatch, tmp_path):
    monkeypatch.setenv("CHAABI_MAP_DIR", str(tmp_path))
    for weak in ("short", " " * 16):
        monkeypatch.setenv("CHAABI_VIEWER_PASSWORD", weak)
        with pytest.raises(SystemExit):
            viewer.main()


def test_locks_everyone_out_after_repeated_wrong_passwords():
    viewer.FAILS.clear()
    try:
        for _ in range(viewer.MAX_FAILS_PER_MINUTE):
            viewer.record_failure(0.0)
        assert viewer.locked_out(30.0)  # even a correct password waits, so guessing gains nothing
        assert not viewer.locked_out(61.0)
    finally:
        viewer.FAILS.clear()


def test_server_is_read_only_and_password_protected(tmp_path):
    (tmp_path / "Emergency-Card_20261203.md").write_text("# If something happens to Ramesh", encoding="utf-8")
    server = viewer.make_server(tmp_path, PASSWORD, port=0, host="127.0.0.1")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        with pytest.raises(urllib.error.HTTPError) as denied:
            urllib.request.urlopen(base + "/")
        assert denied.value.code == 401
        home = urllib.request.urlopen(urllib.request.Request(base + "/", headers=AUTH))
        assert "If something happens to Ramesh" in home.read().decode()
        assert "default-src 'none'" in home.headers["Content-Security-Policy"]
        for path, method in (("/view/..%2Fsecret.md", "GET"), ("/", "POST"), ("/", "HEAD")):
            with pytest.raises(urllib.error.HTTPError) as refused:
                urllib.request.urlopen(urllib.request.Request(base + path, headers=AUTH, method=method))
            assert refused.value.code in (404, 405)
    finally:
        server.shutdown()
