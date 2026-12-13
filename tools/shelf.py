"""Draw shelf.svg (a pixel-art bookshelf) and the README's Shelf table from shelf.toml.

Run from the repo root:  python tools/shelf.py

Everything sits on a 4 px grid (one "pixel"); titles use a 3x5 pixel font at 2 px.
The look follows Forest Synthwave: a dark forest-green night sky fading to violet,
twinkling stars, a striped synthwave sun, neon book cloth, and two cats on the shelf.
"""
import hashlib
import random
import tomllib
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- shelf:start -->", "<!-- shelf:end -->"

WIDTH = 800
PAD = 32          # left and right margin inside the frame
TOP = 56          # room for the score line
ROW_H = 300       # one shelf: books plus board
BOARD_H = 16
GAP = 4           # space between books
BOOKEND_W = 28
CATS_W = 132
FS = 2            # font pixel size
LINE = 5 * FS + 4 # one line of title text, plus spacing

# Book cloth: (body, light edge, dark edge, title). A book's `color` in shelf.toml picks one;
# without it, the book gets one from its title.
CLOTH = {
    "pink":   ("#c42a78", "#ff5fae", "#7a1048", "#ffe6f3"),
    "cyan":   ("#138a8e", "#2de2e6", "#0a4a4d", "#e0ffff"),
    "purple": ("#6e3bb0", "#b26bff", "#3f1f6b", "#f0e2ff"),
    "green":  ("#1f8a52", "#3dff9e", "#0f4a2b", "#e8fff2"),
    "orange": ("#c86a1e", "#ff9b3d", "#6e3608", "#fff0dc"),
    "blue":   ("#2c62b0", "#4d9fff", "#16345f", "#e6f1ff"),
    "red":    ("#b8303f", "#ff4d6d", "#66131f", "#ffe8ec"),
    "yellow": ("#c9a614", "#ffe14d", "#6b5605", "#2a1d12"),
    "forest": ("#284c39", "#5a8c71", "#12281e", "#dcf7e8"),
}

# The score's letters, top row to bottom: the synthwave sun's yellow to hot pink
SUNSET = ["#ffec82", "#ffba4a", "#ff9c46", "#ff606e", "#ff3d9a"]

# 3x5 pixel font: five rows of three bits each
FONT = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110",
    "E": "111100110100111", "F": "111100110100100", "G": "011100101101011", "H": "101101111101101",
    "I": "111010010010111", "J": "001001001101010", "K": "101101110101101", "L": "100100100100111",
    "M": "101111111101101", "N": "110101101101101", "O": "010101101101010", "P": "110101110100100",
    "Q": "010101101110011", "R": "110101110101101", "S": "011100010001110", "T": "111010010010010",
    "U": "101101101101111", "V": "101101101101010", "W": "101101111111101", "X": "101101010101101",
    "Y": "101101010010010", "Z": "111001010100111",
    "0": "111101101101111", "1": "010110010010111", "2": "110001010100111", "3": "110001010001110",
    "4": "101101111001001", "5": "111100110001110", "6": "011100111101111", "7": "111001010010010",
    "8": "111101111101111", "9": "111101111001110",
    " ": "000000000000000", ".": "000000000000010", ",": "000000000010100", "'": "010010000000000",
    "-": "000000111000000", ":": "000010000010000", "&": "010101010101011", "?": "110001010000010",
    "!": "010010010000010", "(": "001010010010001", ")": "100010010010100", "/": "001001010100100",
    '"': "101101000000000",
}

STYLE = """
.dot {animation:dot var(--t) step-end var(--d) infinite}
.core {opacity:.55; animation:core var(--t) step-end var(--d) infinite}
.arm {opacity:0; animation:arm var(--t) step-end var(--d) infinite}
@keyframes dot {0%, 100% {opacity:.35} 45% {opacity:.7} 60% {opacity:1} 70% {opacity:.7} 85% {opacity:.35}}
@keyframes core {0%, 100% {opacity:.55} 58% {opacity:1} 92% {opacity:.55}}
@keyframes arm {0%, 100% {opacity:0} 64% {opacity:.85} 86% {opacity:0}}
.tb, .cb {opacity:0}
.te {animation:te 9.1s step-end -2s infinite}
@keyframes te {0%, 100% {opacity:1} 45% {opacity:0} 47% {opacity:1} 94% {opacity:0} 96.5% {opacity:1}}
.ta {animation:ta 5.3s step-end infinite} .tb {animation:tb 5.3s step-end infinite}
@keyframes ta {0%, 100% {opacity:1} 30% {opacity:0} 42% {opacity:1} 62% {opacity:0} 78% {opacity:1}}
@keyframes tb {0%, 100% {opacity:0} 30% {opacity:1} 42% {opacity:0} 62% {opacity:1} 78% {opacity:0}}
.ce {animation:ce 8.3s step-end -5s infinite}
@keyframes ce {0%, 100% {opacity:1} 58% {opacity:0} 80% {opacity:1}}
.ca {animation:ca 7.7s step-end -3s infinite} .cb {animation:cb 7.7s step-end -3s infinite}
@keyframes ca {0%, 100% {opacity:1} 80% {opacity:0} 93% {opacity:1}}
@keyframes cb {0%, 100% {opacity:0} 80% {opacity:1} 93% {opacity:0}}
@media (prefers-reduced-motion: reduce) {* {animation:none !important}}
"""

# The synthwave sun from the vault's Home header: 16 by 16 pixels, yellow to hot pink
SUN = """<path fill="rgb(255,236,130)" d="M20 0h24v4h-24zM12 4h40v4h-40z"/>
<path fill="rgb(255,214,92)" d="M8 8h48v4h-48zM4 12h56v4h-56z"/>
<path fill="rgb(255,186,74)" d="M4 16h56v4h-56zM0 20h64v4h-64z"/>
<path fill="rgb(255,156,70)" d="M0 24h64v4h-64zM0 28h64v4h-64z"/>
<path fill="rgb(255,124,84)" d="M0 32h64v4h-64z"/>
<path fill="rgb(255,96,110)" d="M0 40h64v4h-64zM4 44h56v4h-56z"/>
<path fill="rgb(255,74,134)" d="M8 52h48v4h-48z"/>
<path fill="rgb(255,61,154)" d="M20 60h24v4h-24z"/>
<path fill="rgb(255,250,214)" d="M16 4h8v4h-8zM12 8h4v4h-4z"/>"""

# The tuxedo and calico cats from the vault's Home header (132 x 80). They sit on y = 60;
# their tails hang over the shelf's edge below that. They blink and flick their tails.
CATS = """<g class="tuxedo">
<path fill="rgb(34,32,42)" d="M56 4h4v4h-4zM56 8h4v4h-4zM24 12h4v4h-4zM48 12h4v4h-4zM56 12h4v4h-4zM20 16h16v4h-16zM40 16h20v4h-20zM20 20h16v4h-16zM40 20h20v4h-20zM32 24h4v4h-4zM40 24h4v4h-4zM56 24h4v4h-4zM20 28h12v4h-12zM44 28h16v4h-16zM20 32h8v4h-8zM48 32h12v4h-12zM52 36h4v4h-4zM36 40h4v4h-4zM24 44h4v4h-4zM48 44h4v4h-4zM20 48h8v4h-8zM48 48h8v4h-8zM16 52h12v4h-12zM48 52h12v4h-12zM20 56h4v4h-4zM52 56h8v4h-8z"/>
<path fill="rgb(14,10,20)" d="M20 8h4v4h-4zM52 8h4v4h-4zM20 12h4v4h-4zM52 12h4v4h-4zM20 24h12v4h-12zM44 24h12v4h-12zM36 56h4v4h-4z"/>
<path fill="rgb(92,98,124)" d="M16 0h4v4h-4zM56 0h4v4h-4zM16 4h8v4h-8zM52 4h4v4h-4zM16 8h4v4h-4zM24 8h4v4h-4zM48 8h4v4h-4zM16 12h4v4h-4zM28 12h20v4h-20zM16 16h4v4h-4zM16 20h4v4h-4zM16 24h4v4h-4zM16 28h4v4h-4zM16 32h4v4h-4zM20 36h4v4h-4zM20 44h4v4h-4zM52 44h4v4h-4zM16 48h4v4h-4zM56 48h4v4h-4zM16 56h4v4h-4z"/>
<path fill="rgb(244,150,170)" d="M36 32h4v4h-4z"/>
<path fill="rgb(242,238,230)" d="M36 16h4v4h-4zM36 20h4v4h-4zM36 24h4v4h-4zM32 28h12v4h-12zM28 32h8v4h-8zM40 32h8v4h-8zM24 36h28v4h-28zM24 40h12v4h-12zM40 40h12v4h-12zM28 44h20v4h-20zM28 48h20v4h-20zM28 52h20v4h-20zM24 56h12v4h-12zM40 56h12v4h-12z"/>
<g class="te">
<path fill="rgb(104,204,88)" d="M20 20h4v4h-4zM28 20h4v4h-4zM44 20h4v4h-4zM52 20h4v4h-4zM20 24h4v4h-4zM28 24h4v4h-4zM44 24h4v4h-4zM52 24h4v4h-4z"/>
<path fill="rgb(16,14,20)" d="M24 20h4v4h-4zM48 20h4v4h-4zM24 24h4v4h-4zM48 24h4v4h-4z"/>
</g>
<g class="ta">
<path fill="rgb(34,32,42)" d="M16 76h4v4h-4z"/>
<path fill="rgb(92,98,124)" d="M8 52h8v4h-8zM8 56h4v4h-4zM8 60h4v4h-4zM8 64h4v4h-4zM8 68h4v4h-4zM8 72h4v4h-4zM16 72h4v4h-4zM8 76h8v4h-8z"/>
</g>
<g class="tb">
<path fill="rgb(34,32,42)" d="M8 76h4v4h-4z"/>
<path fill="rgb(92,98,124)" d="M8 52h8v4h-8zM8 56h4v4h-4zM8 60h4v4h-4zM8 64h4v4h-4zM8 68h4v4h-4zM0 72h4v4h-4zM8 72h4v4h-4zM0 76h8v4h-8z"/>
</g>
</g>
<g class="calico">
<path fill="rgb(122,124,134)" d="M76 4h4v4h-4zM108 4h4v4h-4zM72 8h4v4h-4zM80 8h4v4h-4zM104 8h4v4h-4zM112 8h4v4h-4zM72 12h4v4h-4zM88 12h20v4h-20zM112 12h4v4h-4zM92 16h8v4h-8zM104 16h12v4h-12zM76 20h12v4h-12zM96 20h20v4h-20zM72 24h4v4h-4zM96 24h4v4h-4zM76 28h4v4h-4zM108 28h8v4h-8zM76 32h4v4h-4zM108 32h8v4h-8zM76 36h4v4h-4zM76 44h4v4h-4zM108 44h4v4h-4zM72 48h4v4h-4zM80 48h4v4h-4zM104 48h4v4h-4zM76 52h4v4h-4zM104 52h4v4h-4zM112 52h4v4h-4zM72 56h4v4h-4zM112 56h4v4h-4z"/>
<path fill="rgb(14,10,20)" d="M76 24h12v4h-12zM100 24h12v4h-12zM92 56h4v4h-4z"/>
<path fill="rgb(206,138,134)" d="M92 32h4v4h-4z"/>
<path fill="rgb(212,166,118)" d="M80 12h8v4h-8zM72 16h16v4h-16zM72 20h4v4h-4zM92 20h4v4h-4zM92 24h4v4h-4zM96 28h12v4h-12zM104 32h4v4h-4zM108 36h4v4h-4zM104 44h4v4h-4zM76 48h4v4h-4zM112 48h4v4h-4zM72 52h4v4h-4zM108 52h4v4h-4z"/>
<path fill="rgb(244,150,170)" d="M76 8h4v4h-4zM108 8h4v4h-4zM76 12h4v4h-4zM108 12h4v4h-4z"/>
<path fill="rgb(242,238,230)" d="M84 32h8v4h-8zM96 32h8v4h-8zM80 36h28v4h-28zM80 40h28v4h-28zM84 44h20v4h-20zM84 48h20v4h-20zM84 52h20v4h-20zM76 56h16v4h-16zM96 56h16v4h-16z"/>
<path fill="rgb(90,92,104)" d="M72 0h4v4h-4zM112 0h4v4h-4zM72 4h4v4h-4zM112 4h4v4h-4zM100 16h4v4h-4zM112 24h4v4h-4zM72 28h4v4h-4zM80 28h4v4h-4zM72 32h4v4h-4zM80 44h4v4h-4zM108 48h4v4h-4zM80 52h4v4h-4z"/>
<path fill="rgb(232,208,172)" d="M88 16h4v4h-4zM88 20h4v4h-4zM88 24h4v4h-4zM84 28h12v4h-12zM80 32h4v4h-4z"/>
<g class="ce">
<path fill="rgb(132,168,80)" d="M76 20h4v4h-4zM84 20h4v4h-4zM100 20h4v4h-4zM108 20h4v4h-4z"/>
<path fill="rgb(156,122,70)" d="M76 24h4v4h-4zM84 24h4v4h-4zM100 24h4v4h-4zM108 24h4v4h-4z"/>
<path fill="rgb(16,14,20)" d="M80 20h4v4h-4zM104 20h4v4h-4zM80 24h4v4h-4zM104 24h4v4h-4z"/>
</g>
<g class="ca">
<path fill="rgb(122,124,134)" d="M116 52h8v4h-8zM120 64h4v4h-4zM112 72h4v4h-4zM120 72h4v4h-4zM120 76h4v4h-4z"/>
<path fill="rgb(212,166,118)" d="M120 56h4v4h-4zM120 68h4v4h-4zM116 76h4v4h-4z"/>
<path fill="rgb(90,92,104)" d="M120 60h4v4h-4zM112 76h4v4h-4z"/>
</g>
<g class="cb">
<path fill="rgb(122,124,134)" d="M116 52h8v4h-8zM120 64h4v4h-4zM120 72h4v4h-4zM128 72h4v4h-4zM120 76h4v4h-4z"/>
<path fill="rgb(212,166,118)" d="M120 56h4v4h-4zM120 68h4v4h-4zM124 76h4v4h-4z"/>
<path fill="rgb(90,92,104)" d="M120 60h4v4h-4zM128 76h4v4h-4z"/>
</g>
</g>"""


def seed(text: str) -> int:
    return int(hashlib.md5(text.encode("utf-8")).hexdigest(), 16)


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def text_path(lines: list[str], size: int = FS, only_row: int | None = None) -> str:
    """Path data for lines of pixel text, each line starting at x = 0, stacked down.
    only_row keeps just one of the font's five pixel rows (for the sunset score)."""
    d = []
    for row, line in enumerate(lines):
        y0 = row * (5 * size + 4)
        for i, ch in enumerate(line.upper()):
            bits = FONT.get(ch, FONT[" "])
            for b, on in enumerate(bits):
                if on == "1" and (only_row is None or b // 3 == only_row):
                    x = i * 4 * size + (b % 3) * size
                    y = y0 + (b // 3) * size
                    d.append(f"M{x} {y}h{size}v{size}h-{size}z")
    return "".join(d)


def text_width(line: str, size: int = FS) -> int:
    return max(len(line) * 4 * size - size, 0)


def wrap(title: str, per_line: int) -> list[str]:
    lines, cur = [], ""
    for word in title.split():
        while len(word) > per_line:            # a word longer than a line: split it
            if cur:
                lines.append(cur)
                cur = ""
            lines.append(word[:per_line])
            word = word[per_line:]
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= per_line:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def layout(book: dict) -> tuple[int, int, list[str]]:
    """A book's width, height and title lines."""
    s = seed(book["title"])
    w = 4 * (12 + s % 5)                        # 48-64 px
    h = 4 * (48 + (s // 17) % 13)               # 192-240 px
    max_lines = min(3, (w - 8) // LINE)
    while True:
        per_line = (h - 40) // (4 * FS)
        lines = wrap(book["title"], per_line)
        if len(lines) <= max_lines or h >= 248:
            break
        h += 4                                  # long title: a taller book
    if len(lines) > max_lines:                  # still too long: cut it short
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: per_line - 2].rstrip() + ".."
    return w, h, lines


def spine(book: dict, x: int, floor: int) -> tuple[str, int]:
    w, h, lines = layout(book)
    names = list(CLOTH)
    name = book.get("color") or names[(seed(book["title"]) // 1000) % len(names)]
    if name not in CLOTH:
        raise SystemExit(f'Unknown color "{name}" for {book["title"]}. Use one of: {", ".join(names)}.')
    body, light, dark, ink = CLOTH[name]
    y = floor - h
    parts = [
        f'<g><title>{escape(book["title"])}, by {escape(book["author"])}</title>',
        rect(x, y + 4, w, h - 4, body),
        rect(x + 4, y, w - 8, 4, body),                 # notched top corners
        rect(x + 4, y + 4, w - 12, 4, light),           # top edge catches the light
        rect(x, y + 4, 4, h - 4, light),                # left edge
        rect(x + w - 4, y + 4, 4, h - 4, dark),         # right edge in shade
        rect(x + 4, y + 12, w - 8, 4, "#ffe14d"),       # gold bands
        rect(x + 4, floor - 16, w - 8, 4, "#ffe14d"),
    ]
    # Title, turned to read top to bottom, centered on the spine
    block = len(lines) * LINE - 4
    area = h - 40
    tx = x + (w + block) // 2
    ty = y + 20
    d = []
    for row, line in enumerate(lines):
        offset = (area - text_width(line)) // 2
        d.append((row, line, offset))
    path = []
    for row, line, offset in d:
        p = text_path([line])
        if p:
            path.append(f'<path transform="translate({tx - row * LINE} {ty + offset}) rotate(90)" d="{p}" fill="{ink}"/>')
    parts += path
    parts.append("</g>")
    return "\n".join(parts), w


def bookend(x: int, floor: int) -> str:
    return "".join([
        rect(x, floor - 120, 8, 120, "#8a93a6"),
        rect(x, floor - 120, 4, 120, "#c4cbd8"),
        rect(x + 8, floor - 8, BOOKEND_W - 8, 8, "#8a93a6"),
        rect(x + 8, floor - 8, BOOKEND_W - 8, 4, "#c4cbd8"),
    ])


def board(y: int) -> str:
    x0, x1 = PAD - 8, WIDTH - PAD + 8
    w = x1 - x0
    seams = "".join(rect(sx, y + 4, 4, 8, "#4e2e16") for sx in range(x0 + 92, x1 - 8, 168))
    return "".join([
        rect(x0, y, w, 4, "#a8743f"),
        rect(x0, y + 4, w, 8, "#6e4422"),
        seams,
        rect(x0, y + 12, w, 4, "#3e2414"),
        rect(x0 + 4, y + 16, w - 8, 4, "#ff3d9a", ' opacity="0.45"'),   # neon underglow
        rect(x0 + 8, y + 20, w - 16, 4, "#b26bff", ' opacity="0.2"'),
    ])


def stars(top: int, bottom: int, rng: random.Random) -> list[str]:
    out = []
    for _ in range(26):
        x = 4 * rng.randrange(3, WIDTH // 4 - 3)
        y = 4 * rng.randrange(top // 4, bottom // 4)
        kind = rng.random()
        color = rng.choice(["#ffffff", "#96f5fa", "#ffa0d2"])
        t, dl = f"{rng.uniform(2.5, 6):.1f}s", f"-{rng.uniform(0, 6):.1f}s"
        if kind < 0.55:
            out.append(rect(x, y, 4, 4, "#bed7ff", ' opacity="0.3"'))
        elif kind < 0.9:
            out.append(rect(x, y, 4, 4, color, f' class="dot" style="--t:{t};--d:{dl}"'))
        else:
            out.append(rect(x, y, 4, 4, color, f' class="core" style="--t:{t};--d:{dl}"'))
            arms = f"M{x - 4} {y}h4v4h-4zM{x + 4} {y}h4v4h-4zM{x} {y - 4}h4v4h-4zM{x} {y + 4}h4v4h-4z"
            out.append(f'<path d="{arms}" fill="{color}" class="arm" style="--t:{t};--d:{dl}"/>')
    return out


def sky(height: int) -> str:
    bands = ["#06100b", "#071310", "#091712", "#0b1a13", "#0e1d1a", "#13182a", "#1c1636", "#281640"]
    step = 4 * max(1, height // len(bands) // 4)
    out = [rect(0, 0, WIDTH, height, bands[-1])]
    for i, c in enumerate(bands[:-1]):
        out.append(rect(0, i * step, WIDTH, step, c))
    return "".join(out)


def frame(height: int) -> str:
    pink = "#ff3d9a"
    return "".join([
        rect(4, 0, WIDTH - 8, 4, pink), rect(4, height - 4, WIDTH - 8, 4, pink),
        rect(0, 4, 4, height - 8, pink), rect(WIDTH - 4, 4, 4, height - 8, pink),
    ])


def draw(books: list[dict]) -> str:
    on_shelf = [b for b in books if b.get("status") == "finished"]

    # Fill each shelf left to right; start a new shelf when the next book won't fit.
    usable = WIDTH - 2 * PAD - BOOKEND_W - CATS_W - 24
    rows, row, used = [], [], 0
    for b in on_shelf:
        w = layout(b)[0]
        if row and used + w > usable:
            rows.append(row)
            row, used = [], 0
        row.append(b)
        used += w + GAP
    rows.append(row)

    height = TOP + ROW_H * len(rows) + 8
    out = [sky(height)]
    for r in range(len(rows)):
        out += stars(TOP + r * ROW_H if r else 8, TOP + r * ROW_H + ROW_H - 60, random.Random(r))
    out.append(f'<g transform="translate({WIDTH - PAD - 64 - 34} {TOP + 6})">{SUN}</g>')

    for i, row in enumerate(rows):
        floor = TOP + ROW_H * (i + 1) - BOARD_H - 24
        x = PAD + 4
        for b in row:
            svg, w = spine(b, x, floor)
            out.append(svg)
            x += w + GAP
        if row:
            out.append(bookend(x + 4, floor))
        out.append(board(floor))
        if i == len(rows) - 1:
            out.append(f'<g transform="translate({WIDTH - PAD - CATS_W - 8} {floor - 60})">{CATS}</g>')

    count = len(on_shelf)
    score = f"BOOKS READ {count:02d}"
    p = text_path([score], size=4)
    out.append(f'<path transform="translate({PAD + 4} 20)" d="{p}" fill="#3d1240"/>')   # dark shadow
    for r, color in enumerate(SUNSET):                                                 # sunset letters
        out.append(f'<path transform="translate({PAD} 16)" d="{text_path([score], 4, r)}" fill="{color}"/>')
    out.append(frame(height))

    label = f"{count} book{'s' if count != 1 else ''} read"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" shape-rendering="crispEdges" role="img" '
        f'aria-label="My bookshelf: {label}">\n<style>{STYLE}</style>\n'
        + "\n".join(out) + "\n</svg>\n"
    )


def table(books: list[dict], version: str) -> str:
    # ?v= changes whenever the picture does, so browsers fetch the new shelf
    # instead of showing the one they saved (GitHub lets them keep it for 5 minutes).
    lines = [
        f'<p align="center"><img src="shelf.svg?v={version}" alt="My bookshelf" width="100%"></p>',
        "",
        "| Book | Author | Status |",
        "|---|---|---|",
    ]
    for b in books:
        lines.append(f'| [{b["title"]}]({b["file"]}) | {b["author"]} | {b.get("status", "").capitalize()} |')
    return "\n".join(lines)


def main() -> None:
    books = tomllib.loads((ROOT / "shelf.toml").read_text(encoding="utf-8")).get("book", [])
    svg = draw(books)
    (ROOT / "shelf.svg").write_text(svg, encoding="utf-8", newline="\n")
    version = hashlib.sha256(svg.encode("utf-8")).hexdigest()[:8]

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise SystemExit(f"README.md needs {START} and {END} around the shelf.")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    readme.write_text(f"{head}{START}\n{table(books, version)}\n{END}{tail}", encoding="utf-8", newline="\n")
    print(f"Drew {sum(b.get('status') == 'finished' for b in books)} book(s) on the shelf; listed {len(books)} in the README.")


if __name__ == "__main__":
    main()
