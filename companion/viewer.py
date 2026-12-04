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
# 10 to 15 digits, spaces and hyphens allowed; dates, times, amounts and masked references never qualify.
PHONE = re.compile(r"(?<![\w:+./-])\+?\d[\d -]{7,}\d(?![\w:,./])")
ITEM = re.compile(r"\*\*A\d+ ·")
KINDS = {"Family-Map": "Family Map", "Emergency-Card": "Emergency card",
         "Readiness-Report": "Readiness report", "Continuity-Plan": "Continuity plan"}
HEADERS = {
    "Content-Type": "text/html; charset=utf-8",
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; "
                               "form-action 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}
CSS = """
:root{--bg:#f6f1e7;--ink:#14213d;--muted:#535c6e;--card:#fffdf8;--line:#e2d8c3;--gold:#c9a227;--navy:#14213d;
--focus:#14213d;--shade:rgba(20,33,61,.22);--conflict:#b5523b;--missing:#7a2e2e;--expiring:#b45309;
--verified:#2f6f4f;--unverified:#5b6b80;--gap:#8a6508;--review:#8a6d3b;
--serif:Georgia,"Iowan Old Style","Noto Serif",serif;
--sans:"Segoe UI",system-ui,-apple-system,Roboto,"Noto Sans","Nirmala UI","Noto Sans Devanagari",sans-serif;
color-scheme:light dark}
@media (prefers-color-scheme:dark){:root{--bg:#0f1729;--ink:#eef0f5;--muted:#a9b1c3;--card:#18233a;
--line:#2c3a5c;--focus:#c9a227;--shade:rgba(0,0,0,.55)}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:1rem/1.6 var(--sans)}
::selection{background:rgba(201,162,39,.35)}
a{color:inherit;text-decoration-color:var(--gold);text-decoration-thickness:.08em;text-underline-offset:.2em}
a:hover{text-decoration-thickness:.16em}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px;border-radius:4px}
header{position:sticky;top:0;z-index:2;background:var(--navy);color:#f6f1e7;border-bottom:1px solid rgba(201,162,39,.35)}
.bar{max-width:46rem;margin:0 auto;padding:.7rem 1rem;display:flex;align-items:center;justify-content:space-between;gap:1rem}
.brand{font:700 1.25rem/1 var(--serif);text-decoration:none}
.brand [lang=hi]{color:var(--gold);font-weight:600}
.back{font-size:.95rem;padding:.4rem 0}
main{max-width:46rem;margin:0 auto;padding:.5rem 1rem 2.5rem}
footer{width:min(44rem,calc(100% - 2rem));margin:0 auto;padding:1.25rem 0 2rem;border-top:1px solid var(--line);
color:var(--muted);font-size:.85rem}
h1,h2,h3{font-family:var(--serif);line-height:1.2;letter-spacing:-.01em;text-wrap:balance}
h1{font-size:clamp(1.75rem,6vw,2.5rem);margin:1.25rem 0 .75rem}
h2{font-size:1.45rem;margin:2.25rem 0 .6rem;scroll-margin-top:4.5rem}
h3{font-size:1.1rem;margin:1.75rem 0 .4rem}
h3.item{border-top:1px solid var(--line);padding-top:1.1rem}
p,li{max-width:70ch}
ul{padding-left:1.25rem;margin:.4rem 0 1rem}
li{margin:.3rem 0}
li::marker{color:var(--gold)}
li.d1{margin-left:1rem}li.d2{margin-left:2rem}li.d3{margin-left:3rem}
code{font-family:ui-monospace,Consolas,monospace;font-size:.9em}
a[href^="tel:"]{font-weight:700;white-space:nowrap}
.chip{display:inline-block;white-space:nowrap;vertical-align:.08em;padding:0 .55rem;border-radius:999px;
font:700 .75rem/1.6 var(--sans);color:#fff;background:var(--tone,var(--unverified))}
.c-Conflict{--tone:var(--conflict)}.c-Missing{--tone:var(--missing)}.c-Expiring{--tone:var(--expiring)}
.c-Verified{--tone:var(--verified)}.c-Unverified{--tone:var(--unverified)}.c-Gap{--tone:var(--gap)}
.c-Review{--tone:var(--review)}
.headline{display:flex;flex-wrap:wrap;gap:.5rem;margin:.75rem 0 1.25rem}
.tile{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:.45rem .8rem;font-weight:600;
font-variant-numeric:tabular-nums}
.tile.hot{color:#fff;background:var(--tone);border-color:transparent}
.toc{display:flex;flex-wrap:wrap;gap:.25rem;margin:1rem 0 .5rem;padding:.5rem;border:1px solid var(--line);
border-radius:12px;background:var(--card)}
.toc a{display:inline-block;padding:.4rem .6rem;border-radius:8px;font-size:.9rem;text-decoration:none}
.toc a:hover{background:var(--bg)}
.scroll{overflow-x:auto;margin:.5rem 0 1.25rem;border:1px solid var(--line);border-radius:12px;
scrollbar-color:var(--gold) transparent;
background:linear-gradient(to right,var(--card) 30%,transparent) left/2.5rem 100% no-repeat local,
linear-gradient(to left,var(--card) 30%,transparent) right/2.5rem 100% no-repeat local,
radial-gradient(farthest-side at 0 50%,var(--shade),transparent) left/.9rem 100% no-repeat scroll,
radial-gradient(farthest-side at 100% 50%,var(--shade),transparent) right/.9rem 100% no-repeat scroll,var(--card)}
table{border-collapse:collapse;width:100%;font-size:.875rem;font-variant-numeric:tabular-nums}
th,td{padding:.55rem .7rem;text-align:left;vertical-align:top;border-bottom:1px solid var(--line);min-width:8.5rem}
th:first-child,td:first-child{min-width:0}
tr:last-child td{border-bottom:0}
th{background:var(--navy);color:#f6f1e7;font-weight:600;white-space:nowrap}
td:first-child{position:sticky;left:0;background:var(--card);font-weight:700}
th:first-child{position:sticky;left:0}
.card{background:var(--card);border:2px solid var(--gold);border-radius:16px;padding:.25rem 1.25rem 1rem;
margin-top:1rem;box-shadow:0 12px 32px -14px var(--shade)}
.card h1{font-size:clamp(1.5rem,5.5vw,2rem);margin-top:1rem}
.card h2{font-size:1.2rem;margin-top:1.5rem}
.meta{color:var(--muted);font-size:.9rem;margin:.75rem .25rem 0}
.files{list-style:none;padding:0;margin:.5rem 0;border-top:1px solid var(--line)}
.files li{margin:0;max-width:none;border-bottom:1px solid var(--line)}
.files a{display:grid;grid-template-columns:1fr auto;gap:.1rem 1rem;padding:.8rem .25rem;text-decoration:none}
.files .kind{font-weight:700}
.files a:hover .kind{text-decoration:underline;text-decoration-color:var(--gold)}
.files .when{color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}
.files .file{grid-column:1/-1;color:var(--muted);font-size:.8rem;overflow-wrap:anywhere}
@media print{header,footer,.toc,.meta,.files,.files-h{display:none}body{background:#fff;color:#000}
.card{border:0;box-shadow:none;padding:0}}
"""


def inline(text: str, chips: bool = False) -> str:
    """Escape first, then add the few Markdown marks a map uses, so file text can never inject HTML."""
    out = html.escape(text)
    if chips:
        out = CHIP.sub(lambda m: f'<span class="chip c-{m[1].replace(" ", "-")}">{m[1]}</span>', out)
    out = PHONE.sub(tel, out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    return re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"<i>\1</i>", out)


def tel(match: re.Match[str]) -> str:
    """A phone number becomes a tap-to-call link; the href holds digits only."""
    digits = re.sub(r"\D", "", match[0])
    if not 10 <= len(digits) <= 15:
        return match[0]
    return f'<a href="tel:{"+" if match[0].startswith("+") else ""}{digits}">{match[0]}</a>'


def tile(part: str) -> str:
    """One headline tile; a problem count above zero takes its label's colour."""
    word, _, count = part.rpartition(" ")
    hot = word in LABELS and count.isdigit() and int(count) > 0
    return f"<div class='tile{' hot c-' + word if hot else ''}'>{html.escape(part)}</div>"


def render(md: str) -> str:
    """Render the Markdown subset Chaabi writes: headings, tables, lists, quotes and the headline line."""
    if "\n" not in md.strip():  # the NAS save strips line breaks, so the Skill marks them as a literal \n
        md = md.replace("\\n", "\n")
    out: list[str] = []
    para: list[str] = []
    rows: list[str] = []
    items: list[str] = []
    sections: list[tuple[str, str]] = []
    toc_at = 0

    def flush() -> None:
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
        if items:
            out.append("<ul>" + "".join(items) + "</ul>")
        cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows if not re.fullmatch(r"\|[\s:|-]+\|", r)]
        if cells:
            head = "".join(f"<th scope='col'>{inline(c)}</th>" for c in cells[0])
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
        elif heading and len(heading[1]) == 2:
            flush()
            plain = re.sub(r"[*`]", "", heading[2])
            slug = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-") or "section"
            slug = f"{slug}-{len(sections)}" if any(slug == s for s, _ in sections) else slug
            toc_at = toc_at if sections else len(out)
            sections.append((slug, plain))
            out.append(f"<h2 id='{slug}'>{inline(heading[2])}</h2>")
        elif heading:
            flush()
            out.append(f"<h{len(heading[1])}>{inline(heading[2])}</h{len(heading[1])}>")
        elif ITEM.match(line):
            flush()
            out.append(f"<h3 class='item'>{inline(line, True)}</h3>")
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
    if len(sections) >= 5:  # a long map gets a jump list; a short card does not need one
        links = "".join(f"<a href='#{slug}'>{html.escape(text)}</a>" for slug, text in sections)
        out.insert(toc_at, f"<nav class='toc' aria-label='Sections'>{links}</nav>")
    return "".join(out)


def page(title: str, body: str, back: bool = False) -> str:
    nav = "<a class='back' href='/'>All files</a>" if back else ""
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{html.escape(title)} · Chaabi</title><style>{CSS}</style></head><body>"
            f"<header><div class='bar'><a class='brand' href='/'>Chaabi <span lang='hi'>चाबी</span></a>{nav}</div>"
            f"</header><main>{body}</main><footer>A read-only view of the files Chaabi saved on this NAS. "
            "Chaabi is an organiser, not legal or financial advice.</footer></body></html>")


def kind(name: str) -> str:
    return next(label for prefix, label in KINDS.items() if name.startswith(prefix))


def saved(path: Path) -> str:
    when = datetime.fromtimestamp(path.stat().st_mtime)
    return f"{when.day} {when:%b %Y, %H:%M}"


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
        return page("No files yet", "<h1>No Chaabi files yet</h1><p>Ask Uliya to set up Chaabi and save the "
                    "Family Map in this folder. It appears here as soon as it is saved.</p>")
    card = next((p for p in files if p.name.startswith("Emergency-Card")), None)
    top = ""
    if card:
        top = (f"<article class='card'>{render(card.read_text(encoding='utf-8', errors='replace'))}</article>"
               f"<p class='meta'>Emergency card saved {saved(card)} · "
               f"<a href='/view/{quote(card.name)}'>Open it on its own page to print</a></p>")
    rows = "".join(f"<li><a href='/view/{quote(p.name)}'><span class='kind'>{kind(p.name)}</span>"
                   f"<span class='when'>{saved(p)}</span><span class='file'>{html.escape(p.name)}</span></a></li>"
                   for p in files)
    return page("Saved files", f"{top}<h2 class='files-h'>Saved files</h2><ul class='files'>{rows}</ul>")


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
            return self.reply(429, page("Wait a minute", "<h1>Too many wrong passwords</h1>"
                                        "<p>The viewer is locked for a minute. Wait, then try again.</p>"))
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
            self.reply(404, page("Not found", "<h1>File not found</h1><p>It may have been moved or renamed. "
                                 "<a href='/'>See all saved files</a>.</p>", back=True))

    def view(self) -> str:
        folder = self.server.folder
        if self.path == "/":
            return home(folder)
        path = safe_file(folder, unquote(self.path[6:])) if self.path.startswith("/view/") else None
        if not path:
            raise LookupError(self.path)
        return page(kind(path.name), render(path.read_text(encoding="utf-8", errors="replace")), back=True)

    def refuse(self) -> None:
        self.reply(405, page("Read-only", "<h1>Read-only</h1><p>This viewer can only show files.</p>", back=True))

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
