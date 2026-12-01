"""Chaabi family viewer: a read-only, password-protected page that shows the Family Map and
emergency card Chaabi saved on the NAS, readable on a phone. Standard library only, so it runs
on the stock python image with nothing to install.

Run: CHAABI_VIEWER_PASSWORD=... CHAABI_MAP_DIR=/maps python viewer.py
"""
from __future__ import annotations

import base64
import hmac
import html
import os
import re
import sys
import threading
import time
from collections import deque
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote

PORT = 8088
MIN_PASSWORD = 12
MAX_BYTES = 1_000_000  # a map is a few KB; anything bigger is not Chaabi's
MAX_FILES = 200
MAX_FAILS_PER_MINUTE = 20  # across all connections, so parallel guessing gains nothing
FAILS: deque[float] = deque()
FAIL_LOCK = threading.Lock()
NAME = re.compile(r"(Family-Map|Emergency-Card|Readiness-Report|Continuity-Plan)[\w .()-]*\.(md|txt)")
LABELS = ["Not cross-checked", "Not searched", "Not translated", "Not transcribed", "Unreadable",
          "Unverified", "Verified", "Conflict", "Missing", "Expiring", "Review", "Gap"]
CHIP = re.compile(r"\b(" + "|".join(LABELS) + r")\b")
HEADERS = {
    "Content-Type": "text/html; charset=utf-8",
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; "
                               "form-action 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}
CSS = """
:root{--bg:#f6f1e7;--ink:#14213d;--muted:#5b6475;--card:#fff;--line:#e2d8c3;--gold:#c9a227}
@media (prefers-color-scheme:dark){:root{--bg:#0f1729;--ink:#eef0f5;--muted:#a9b1c3;--card:#18233a;--line:#2c3a5c}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Segoe UI",system-ui,-apple-system,sans-serif}
header{background:#14213d;color:#f6f1e7;padding:14px 16px;font:700 20px Georgia,serif}
header span{color:var(--gold);font-weight:600}
main,footer{max-width:860px;margin:0 auto;padding:16px}
h1,h2,h3{font-family:Georgia,serif;line-height:1.2}
.headline{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.tile{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 12px;font-weight:600}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;background:var(--card);font-size:14px}
th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:#14213d;color:#f6f1e7}
li.d1{margin-left:16px} li.d2{margin-left:32px} li.d3{margin-left:48px}
code{font-family:Consolas,monospace;font-size:.9em}
.chip{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;font-weight:700;color:#fff;background:#5b6b80}
.c-Verified{background:#2f6f4f}.c-Conflict{background:#b5523b}.c-Missing{background:#7a2e2e}
.c-Expiring{background:#d9772b}.c-Gap{background:#b8860b}.c-Review{background:#8a6d3b}.c-Unverified{background:#5b6b80}
.tile.hot{color:#fff;border-color:transparent}
.card{background:var(--card);border:2px solid var(--gold);border-radius:14px;padding:4px 16px;margin-bottom:24px}
a{color:inherit} footer{color:var(--muted);font-size:13px}
"""


def inline(text: str, chips: bool = False) -> str:
    """Escape first, then add the few Markdown marks a map uses, so file text can never inject HTML."""
    out = html.escape(text)
    if chips:
        out = CHIP.sub(lambda m: f'<span class="chip c-{m[1].replace(" ", "-")}">{m[1]}</span>', out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    return re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"<i>\1</i>", out)


def tile(part: str) -> str:
    """One headline tile; a problem count above zero takes its label's colour."""
    word, _, count = part.rpartition(" ")
    hot = word in LABELS and count.isdigit() and int(count) > 0
    return f"<div class='tile{' hot c-' + word if hot else ''}'>{html.escape(part)}</div>"


def render(md: str) -> str:
    """Render the Markdown subset Chaabi writes: headings, tables, lists, quotes and the headline line."""
    out: list[str] = []
    para: list[str] = []
    rows: list[str] = []
    items: list[str] = []

    def flush() -> None:
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
        if items:
            out.append("<ul>" + "".join(items) + "</ul>")
        cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows if not re.fullmatch(r"\|[\s:|-]+\|", r)]
        if cells:
            head = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c, True)}</td>" for c in r) + "</tr>" for r in cells[1:])
            out.append(f"<div class='scroll'><table><tr>{head}</tr>{body}</table></div>")
        para.clear(), items.clear(), rows.clear()

    for raw in md.splitlines():
        line = raw.strip()
        while line.startswith(">"):
            line = line[1:].strip()
        bare = line.strip("`\"* ")
        heading = re.match(r"(#{1,3})\s+(.*)", line)
        bullet = re.match(r"(?:[-*]|\d+\.)\s+(.*)", line)
        if not line:
            flush()
        elif bare.startswith("Found ") and "Readiness:" in bare:
            flush()
            out.append("<div class='headline'>" + "".join(tile(p.strip()) for p in bare.split("·")) + "</div>")
        elif heading:
            flush()
            out.append(f"<h{len(heading[1])}>{inline(heading[2])}</h{len(heading[1])}>")
        elif line.startswith("|"):
            if para or items:
                flush()
            rows.append(line)
        elif bullet:
            if para or rows:
                flush()
            depth = min((len(raw) - len(raw.lstrip())) // 2, 3)
            items.append(f"<li class='d{depth}'>{inline(bullet[1], True)}</li>")
        else:
            if items or rows:
                flush()
            para.append(line)
    flush()
    return "".join(out)


def page(title: str, body: str) -> str:
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'><title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body><header>Chaabi <span>चाबी</span></header><main>{body}</main>"
            "<footer>A read-only view of the files Chaabi saved on this NAS. "
            "Chaabi is an organiser, not legal or financial advice.</footer></body></html>")


def listing(folder: Path) -> list[Path]:
    files = [p for p in folder.iterdir() if NAME.fullmatch(p.name) and safe_file(folder, p.name)]
    return sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)[:MAX_FILES]


def safe_file(folder: Path, name: str) -> Path | None:
    """Only Chaabi's own output files of a sane size, directly inside the shared folder. A symlink is
    judged by its target, so it cannot expose any other file."""
    if not NAME.fullmatch(name):
        return None
    path = (folder / name).resolve()
    if path.parent != folder.resolve() or not NAME.fullmatch(path.name) or not path.is_file():
        return None
    return path if path.stat().st_size <= MAX_BYTES else None


def home(folder: Path) -> str:
    files = listing(folder)
    if not files:
        return page("Chaabi", "<h1>No Chaabi files yet</h1><p>Save a Family Map from Uliya first.</p>")
    card = next((p for p in files if p.name.startswith("Emergency-Card")), None)
    top = f"<div class='card'>{render(card.read_text(encoding='utf-8', errors='replace'))}</div>" if card else ""
    links = "".join(f"<li><a href='/view/{quote(p.name)}'>{html.escape(p.name)}</a> · "
                    f"{datetime.fromtimestamp(p.stat().st_mtime):%d %b %Y %H:%M}</li>" for p in files)
    return page("Chaabi", f"{top}<h2>Saved files</h2><ul>{links}</ul>")


def locked_out(now: float) -> bool:
    with FAIL_LOCK:
        while FAILS and now - FAILS[0] > 60:
            FAILS.popleft()
        return len(FAILS) >= MAX_FAILS_PER_MINUTE


def record_failure(now: float) -> None:
    with FAIL_LOCK:
        FAILS.append(now)


def authorised(header: str, password: str) -> bool:
    if header[:6].lower() != "basic ":
        return False
    try:
        given = base64.b64decode(header[6:], validate=True).decode("utf-8").partition(":")[2]
    except ValueError:  # bad base64 (binascii.Error) or bad UTF-8 (UnicodeDecodeError)
        return False
    return hmac.compare_digest(given.encode(), password.encode())


class Viewer(BaseHTTPRequestHandler):
    server_version = "ChaabiViewer"
    sys_version = ""
    timeout = 10  # idle connections cannot pile up on the NAS

    def do_GET(self) -> None:
        if locked_out(time.monotonic()):
            return self.reply(429, page("Wait", "<p>Too many wrong passwords. Try again in a minute.</p>"))
        header = self.headers.get("Authorization", "")
        if not authorised(header, self.server.password):
            if header:
                record_failure(time.monotonic())
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="Chaabi", charset="UTF-8"')
            self.end_headers()
            return
        try:
            self.reply(200, self.view())
        except (OSError, LookupError):  # unreadable, vanished or unknown file: no path in the reply or log
            self.reply(404, page("Not found", "<p>Not found.</p>"))

    def view(self) -> str:
        folder = self.server.folder
        if self.path == "/":
            return home(folder)
        path = safe_file(folder, unquote(self.path[6:])) if self.path.startswith("/view/") else None
        if not path:
            raise LookupError(self.path)
        return page(path.name, render(path.read_text(encoding="utf-8", errors="replace")))

    def refuse(self) -> None:
        self.reply(405, page("Read-only", "<p>This viewer is read-only.</p>"))

    do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = do_OPTIONS = refuse

    def reply(self, code: int, body: str) -> None:
        data = body.encode("utf-8")
        self.send_response(code)
        for key, value in HEADERS.items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
        sys.stderr.write(f"{self.command} {code}\n")  # no paths: file names stay out of the container log


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request: object, client_address: object) -> None:
        sys.stderr.write(f"error: {sys.exc_info()[0].__name__}\n")  # no traceback, so no file paths


def make_server(folder: Path, password: str, port: int = PORT, host: str = "0.0.0.0") -> Server:
    server = Server((host, port), Viewer)
    server.folder, server.password = Path(folder), password
    return server


def main() -> int:
    password = os.environ.get("CHAABI_VIEWER_PASSWORD", "")
    if len(password.strip()) < MIN_PASSWORD:
        raise SystemExit(f"Set CHAABI_VIEWER_PASSWORD to at least {MIN_PASSWORD} characters.")
    folder = Path(os.environ.get("CHAABI_MAP_DIR", "/maps"))
    if not folder.is_dir():
        raise SystemExit(f"Map folder not found: {folder}")
    server = make_server(folder, password, int(os.environ.get("CHAABI_VIEWER_PORT", PORT)))
    sys.stderr.write(f"Chaabi viewer listening on port {server.server_address[1]}\n")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
