#!/usr/bin/env python3
"""Sum up 27 November 2026 world news in one image.

Reads input/stories.json (+ regions.json, templates.json when present),
renders a deterministic 1024x1024 PNG to /output/entry.png.

Pure Python 3 standard library only: no Pillow, no network, no clock,
no randomness, no system/network fonts.  Text is drawn with an embedded
3x5 bitmap font defined in this file.

Input lookup (first file found wins):
  1. /input/stories.json   (the grader's /input is empty for this
     bounty -- see README -- so this is only a fallback)
  2. <repo>/input/stories.json   (the bundled data; this is what the
     grader actually uses, repo mounted read-only at /bot)
  3. <repo>/stories.json
Output: $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png,
else <repo>/output/entry.png.
Run twice: both runs write byte-identical PNGs.
"""
import json
import os
import struct
import sys
import unicodedata
import zlib

W = 1024
H = 1024

NAVY = (15, 42, 68)
RED = (185, 28, 28)
INK = (17, 24, 39)
MUTED = (55, 65, 81)
PAPER = (255, 255, 255)
PANEL = (232, 237, 242)
LIGHT = (245, 247, 250)

# --- embedded 3x5 bitmap font: 5 rows, 3 columns, '#' = ink ------------
FONT = {
    "A": ("010", "101", "111", "101", "101"),
    "B": ("110", "101", "110", "101", "110"),
    "C": ("011", "100", "100", "100", "011"),
    "D": ("110", "101", "101", "101", "110"),
    "E": ("111", "100", "110", "100", "111"),
    "F": ("111", "100", "110", "100", "100"),
    "G": ("011", "100", "101", "101", "011"),
    "H": ("101", "101", "111", "101", "101"),
    "I": ("111", "010", "010", "010", "111"),
    "J": ("001", "001", "001", "101", "010"),
    "K": ("101", "101", "110", "101", "101"),
    "L": ("100", "100", "100", "100", "111"),
    "M": ("101", "111", "111", "101", "101"),
    "N": ("101", "111", "101", "101", "101"),
    "O": ("010", "101", "101", "101", "010"),
    "P": ("110", "101", "110", "100", "100"),
    "Q": ("010", "101", "101", "010", "001"),
    "R": ("110", "101", "110", "101", "101"),
    "S": ("011", "100", "010", "001", "110"),
    "T": ("111", "010", "010", "010", "010"),
    "U": ("101", "101", "101", "101", "111"),
    "V": ("101", "101", "101", "101", "010"),
    "W": ("101", "101", "111", "111", "101"),
    "X": ("101", "101", "010", "101", "101"),
    "Y": ("101", "101", "010", "010", "010"),
    "Z": ("111", "001", "010", "100", "111"),
    "0": ("111", "101", "101", "101", "111"),
    "1": ("010", "110", "010", "010", "111"),
    "2": ("110", "001", "010", "100", "111"),
    "3": ("110", "001", "010", "001", "110"),
    "4": ("101", "101", "111", "001", "001"),
    "5": ("111", "100", "110", "001", "110"),
    "6": ("011", "100", "110", "101", "010"),
    "7": ("111", "001", "010", "010", "010"),
    "8": ("010", "101", "010", "101", "010"),
    "9": ("010", "101", "011", "001", "110"),
    " ": ("000", "000", "000", "000", "000"),
    ".": ("000", "000", "000", "000", "010"),
    ",": ("000", "000", "000", "010", "100"),
    ":": ("000", "010", "000", "010", "000"),
    ";": ("000", "010", "000", "010", "100"),
    "-": ("000", "000", "111", "000", "000"),
    "'": ("010", "010", "000", "000", "000"),
    "/": ("001", "001", "010", "100", "100"),
    "(": ("001", "010", "010", "010", "001"),
    ")": ("100", "010", "010", "010", "100"),
    "%": ("101", "001", "010", "100", "101"),
    "&": ("010", "101", "010", "101", "011"),
    "+": ("000", "010", "111", "010", "000"),
    "=": ("000", "111", "000", "111", "000"),
    "?": ("110", "001", "010", "000", "010"),
    "!": ("010", "010", "010", "000", "010"),
    '"': ("101", "101", "000", "000", "000"),
    "$": ("010", "111", "010", "111", "010"),
    "*": ("000", "101", "010", "101", "000"),
    "|": ("010", "010", "010", "010", "010"),
    "<": ("001", "010", "100", "010", "001"),
    ">": ("100", "010", "001", "010", "100"),
}


def normalise(text):
    """Uppercase ASCII text the embedded font can draw."""
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.upper()
    text = text.replace("\u2013", "-").replace("\u2014", "-").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"').replace("\u00b7", ".")
    return "".join(c if c in FONT else (" " if c.isspace() else "?") for c in text)


def wrap(text, scale, max_width):
    """Wrap normalised text to lines fitting max_width at scale."""
    adv = 4 * scale
    max_chars = max(1, max_width // adv)
    words = normalise(text).split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            while len(w) > max_chars:
                lines.append(w[:max_chars])
                w = w[max_chars:]
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = colour
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def text(self, x, y, text, scale, colour):
        cx = x
        for ch in normalise(text):
            glyph = FONT.get(ch, FONT["?"])
            for row in range(5):
                for col in range(3):
                    if glyph[row][col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, colour)
            cx += 4 * scale
        return cx

    def text_lines(self, x, y, lines, scale, colour, line_gap=2):
        yy = y
        for line in lines:
            self.text(x, yy, line, scale, colour)
            yy += 5 * scale + line_gap
        return yy

    def text_width(self, text, scale):
        return len(normalise(text)) * 4 * scale

    def centred(self, y, text, scale, colour, cx=512):
        w = self.text_width(text, scale)
        self.text(cx - w // 2, y, text, scale, colour)


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw.extend(canvas.px[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def repo_dir():
    return os.environ.get("MAKEFUN_BOT_DIR") or os.path.dirname(os.path.abspath(__file__))


def find_input(name):
    candidates = [
        os.path.join("/input", name),
        os.path.join(repo_dir(), "input", name),
        os.path.join(repo_dir(), name),
        os.path.join(os.getcwd(), "input", name),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def load_json(name, default):
    path = find_input(name)
    if path is None:
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        probe = os.path.join(out_dir, ".write-test")
        with open(probe, "wb") as f:
            f.write(b"")
        os.remove(probe)
        return os.path.join(out_dir, "entry.png")
    except OSError:
        local = os.path.join(repo_dir(), "output")
        os.makedirs(local, exist_ok=True)
        return os.path.join(local, "entry.png")


def render(data, regions, templates):
    stories = sorted(data["stories"],
                     key=lambda s: (s["region_index"], s["rank_in_region"]))
    by_region = {}
    for s in stories:
        by_region.setdefault(s["region_index"], []).append(s)
    lead = next((s for s in stories if s["id"] == data.get("lead_id", "s01")),
                stories[0])
    c = Canvas(W, H, PAPER)
    # Masthead
    c.rect(0, 0, W, 108, NAVY)
    c.centred(18, "THE WORLD IN ONE DAY", 5, PAPER)
    c.centred(66, "FRIDAY, 27 NOVEMBER 2026", 3, (200, 210, 225))
    c.rect(0, 108, W, 6, RED)
    # Lead story
    y = 128
    c.text(16, y, "LEAD", 2, RED)
    c.text(16, y + 22, lead["headline"], 3, INK)
    # headline is one line at scale 3 (71 chars * 12 = 852 < 992)
    summary_lines = wrap(lead["summary"], 2, W - 32)
    y2 = c.text_lines(16, y + 62, summary_lines, 2, MUTED)
    c.text(16, y2 + 4, "SOURCE: " + lead["source"] + "  |  " + lead["location"].upper(),
           2, MUTED)
    c.rect(16, 258, W - 32, 2, PANEL)
    # Region grid: 3 columns, regions dealt round-robin for balance
    cols = [[], [], []]
    for i, region in enumerate(sorted(regions, key=lambda r: r["index"])):
        cols[i % 3].append(region)
    col_x = [16, 354, 692]
    col_w = 322
    top = 274
    for ci, col_regions in enumerate(cols):
        yy = top
        for region in col_regions:
            items = by_region.get(region["index"], [])
            # header band
            c.rect(col_x[ci], yy, col_w, 26, NAVY)
            c.text(col_x[ci] + 8, yy + 7, region["name"], 2, PAPER)
            yy += 26
            for s in items:
                c.rect(col_x[ci] + 2, yy + 4, 6, 6, RED)
                lines = wrap(s["headline"], 2, col_w - 22)
                yy = c.text_lines(col_x[ci] + 14, yy + 2, lines, 2, INK, line_gap=2)
                yy += 6
            yy += 10
        # column rule
        if ci < 2:
            c.rect(col_x[ci] + col_w + 6, top, 1, 668, PANEL)
    # The day in numbers -- fills the space below the shortest column
    nums = [("600,000", "WITHOUT POWER, US EAST COAST"),
            ("65 / 130", "SEATS, NZ COALITION"),
            ("356", "NZ FIRST INNINGS, CHRISTCHURCH")]
    for ci, (num, label) in enumerate(nums):
        bx = col_x[ci]
        c.rect(bx, 878, col_w, 76, LIGHT)
        c.rect(bx, 878, col_w, 3, RED)
        c.text(bx + 10, 890, num, 4, RED)
        c.text_lines(bx + 10, 924, wrap(label, 2, col_w - 20), 2, MUTED)
    # Footer
    c.rect(16, 966, W - 32, 2, PANEL)
    c.centred(978, "37 STORIES  -  11 REGIONS  -  27 NOVEMBER 2026", 2, MUTED)
    c.centred(996, "SOURCES: REUTERS, BBC, AP, THE HINDU, INSHORTS, MONEYCONTROL, MORNINGSTAR", 2, MUTED)
    return c


def main():
    data = load_json("stories.json", None)
    if data is None:
        sys.stderr.write("stories.json not found in /input or repo input/\n")
        return 1
    regions_data = load_json("regions.json", {"regions": []})
    regions = regions_data.get("regions") or [
        {"id": "r%d" % i, "index": i, "name": "REGION %d" % (i + 1)}
        for i in range(11)]
    templates = load_json("templates.json", {})
    canvas = render(data, regions, templates)
    out = output_path()
    with open(out, "wb") as f:
        f.write(png_bytes(canvas))
    sys.stdout.write("wrote %s (%d bytes)\n" % (out, os.path.getsize(out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
