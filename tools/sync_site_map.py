"""Write the front page's track map and big-race list from the app's track directory.

The website front page (index.html) draws a map of every track and a list of the
big races coming up. It reads two small lists, SITE_TRACKS and SITE_BIG, which this
script writes between the MAP-DATA markers in index.html. The source is TRACK_DIR in
app/index.html. Re-run this after changing tracks, coordinates or big-race dates, and
before each release.

Usage, from the repo root:
    python tools/sync_site_map.py           write the lists into index.html
    python tools/sync_site_map.py --check   report the counts only; change nothing
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app" / "index.html"
SITE = ROOT / "index.html"
START_MARK = "<!-- MAP-DATA:START"
END_MARK = "<!-- MAP-DATA:END -->"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NUM_RE = re.compile(r"-?\d+(\.\d+)?([eE][-+]?\d+)?")
KEY_RE = re.compile(r"[A-Za-z_$][\w$]*|\"[^\"]*\"")


def read_lf(path):
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def literal_end(text, start):
    """Return the index just past the bracket that closes the one at `start`.

    Skips string contents and comments, so brackets inside text don't count.
    """
    depth, i, quote = 0, start, None
    while i < len(text):
        c = text[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
        elif c in "\"'`":
            quote = c
        elif text.startswith("//", i):
            i = text.index("\n", i)
            continue
        elif text.startswith("/*", i):
            i = text.index("*/", i) + 2
            continue
        elif c in "[{(":
            depth += 1
        elif c in "]})":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise SystemExit("TRACK_DIR is not closed in app/index.html")


class Literal:
    """Reads a plain JavaScript data literal: objects, arrays, strings, numbers, true/false/null.

    Anything else (a function call, a + between strings) stops with an error, so a
    change in the app's data format is caught here instead of publishing bad data.
    """

    def __init__(self, text):
        self.s = text
        self.i = 0

    def fail(self, what):
        raise SystemExit("cannot read %s in TRACK_DIR at: %r" % (what, self.s[self.i:self.i + 40]))

    def skip(self):
        s = self.s
        while self.i < len(s):
            if s[self.i] in " \t\r\n":
                self.i += 1
            elif s.startswith("//", self.i):
                self.i = s.index("\n", self.i)
            elif s.startswith("/*", self.i):
                self.i = s.index("*/", self.i) + 2
            else:
                return

    def value(self):
        self.skip()
        c = self.s[self.i:self.i + 1]
        if c == "[":
            return self.array()
        if c == "{":
            return self.obj()
        if c == '"':
            return self.string()
        m = NUM_RE.match(self.s, self.i)
        if m:
            self.i = m.end()
            return float(m.group(0)) if (m.group(1) or m.group(2)) else int(m.group(0))
        for word, val in (("true", True), ("false", False), ("null", None)):
            if self.s.startswith(word, self.i):
                self.i += len(word)
                return val
        self.fail("a value")

    def string(self):
        self.i += 1
        out = []
        while True:
            c = self.s[self.i]
            if c == '"':
                self.i += 1
                return "".join(out)
            if c == "\\":
                n = self.s[self.i + 1]
                if n == "u":
                    out.append(chr(int(self.s[self.i + 2:self.i + 6], 16)))
                    self.i += 6
                else:
                    out.append({"n": "\n", "t": "\t", "r": "\r"}.get(n, n))
                    self.i += 2
            else:
                out.append(c)
                self.i += 1

    def array(self):
        self.i += 1
        out = []
        while True:
            self.skip()
            if self.s[self.i] == "]":
                self.i += 1
                return out
            out.append(self.value())
            self.skip()
            if self.s[self.i] == ",":
                self.i += 1

    def obj(self):
        self.i += 1
        out = {}
        while True:
            self.skip()
            if self.s[self.i] == "}":
                self.i += 1
                return out
            m = KEY_RE.match(self.s, self.i)
            if not m:
                self.fail("a key")
            self.i = m.end()
            key = m.group(0).strip('"')
            self.skip()
            if self.s[self.i] != ":":
                self.fail("a colon")
            self.i += 1
            out[key] = self.value()
            self.skip()
            if self.s[self.i] == ",":
                self.i += 1


def track_directory(app_text):
    m = re.search(r"const TRACK_DIR = \[", app_text)
    if not m:
        raise SystemExit("TRACK_DIR not found in app/index.html")
    start = m.end() - 1
    return Literal(app_text[start:literal_end(app_text, start)]).value()


def build(tracks_raw):
    keys = [t.get("key") for t in tracks_raw]
    if len(keys) != len(set(keys)):
        raise SystemExit("duplicate track keys in TRACK_DIR")
    tracks, big = [], []
    for t in tracks_raw:
        key = t["key"]
        if not (ROOT / "tracks" / key / "index.html").exists():
            raise SystemExit("no track page for %s (tracks/%s/index.html is missing)" % (key, key))
        if isinstance(t.get("lat"), (int, float)) and isinstance(t.get("lon"), (int, float)):
            tracks.append({"key": key, "name": t["name"], "place": t.get("place", ""),
                           "lat": t["lat"], "lon": t["lon"]})
        for s in t.get("schedule") or []:
            if s.get("big") is True:
                if not DATE_RE.match(s["date"]):
                    raise SystemExit("bad date for %s: %r" % (key, s["date"]))
                big.append({"date": s["date"], "note": s.get("note", ""), "key": key,
                            "name": t["name"], "place": t.get("place", "")})
    big.sort(key=lambda b: b["date"])  # stable sort: same-day races keep directory order
    return tracks, big


def js_line(obj):
    text = json.dumps(obj, ensure_ascii=False)
    return "  " + text.replace("</", "<\\/") + ","


def block(tracks, big):
    lines = [START_MARK + " (written by tools/sync_site_map.py from app/index.html; do not edit by hand) -->",
             "<script>",
             "// Generated from the app's track directory. Re-run tools/sync_site_map.py after changing tracks or big-race dates.",
             "const SITE_TRACKS = ["]
    lines += [js_line(t) for t in tracks]
    lines += ["];", "const SITE_BIG = ["]
    lines += [js_line(b) for b in big]
    lines += ["];", "</script>", END_MARK]
    return "\n".join(lines)


def main():
    tracks, big = build(track_directory(read_lf(APP)))
    print("track pins: %d | big races: %d" % (len(tracks), len(big)))
    if "--check" in sys.argv[1:]:
        return
    site = read_lf(SITE)
    if site.count(START_MARK) != 1 or site.count(END_MARK) != 1:
        raise SystemExit("MAP-DATA markers are missing or repeated in index.html")
    a = site.index(START_MARK)
    b = site.index(END_MARK) + len(END_MARK)
    new = site[:a] + block(tracks, big) + site[b:]
    SITE.write_bytes(new.replace("\n", "\r\n").encode("utf-8"))
    print("index.html updated with %d track pins and %d big races" % (len(tracks), len(big)))


if __name__ == "__main__":
    main()
