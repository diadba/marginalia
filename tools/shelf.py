"""Draw shelf.svg and the README's Shelf table from shelf.toml.

Run from the repo root:  python tools/shelf.py
"""
import hashlib
import tomllib
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- shelf:start -->", "<!-- shelf:end -->"

# Book-cloth colors: (spine, text)
COLORS = [
    ("#7b2d26", "#f3e6c8"),  # oxblood
    ("#1f3a5f", "#f3e6c8"),  # navy
    ("#2f5233", "#f3e6c8"),  # forest
    ("#b8862b", "#2a1d12"),  # mustard
    ("#5b2a4a", "#f3e6c8"),  # plum
    ("#1d5c63", "#f3e6c8"),  # teal
    ("#3a3f45", "#e9d9a6"),  # charcoal
    ("#a0522d", "#f7ecd6"),  # rust
    ("#d8c9a3", "#2a1d12"),  # cream
]

WIDTH = 800
PAD = 32          # space inside the panel, left and right
ROW_H = 300       # one shelf: books plus board
BOARD_H = 18
GAP = 4           # space between books
BOOKEND_W = 34
PLANT_W = 70


def seed(text: str) -> int:
    return int(hashlib.md5(text.encode("utf-8")).hexdigest(), 16)


def spine(book: dict, x: float, floor: float) -> tuple[str, float]:
    """One book standing on the board at `floor`. Returns (svg, width)."""
    s = seed(book["title"])
    w = 48 + s % 17                    # 48-64 px wide
    h = 190 + (s // 17) % 51           # 190-240 px tall
    h = max(h, min(250, 72 + 5 * len(book["title"])))  # long titles get a taller book
    fill, ink = COLORS[(s // 1000) % len(COLORS)]
    y = floor - h

    title = book["title"]
    room = h - 70                      # length left for the title between the bands
    size = min(18, room / (0.5 * max(len(title), 1)))
    if size < 10:                      # too long: shrink to 10 px and cut it short
        size = 10
        keep = int(room / (0.5 * size)) - 1
        title = title[:keep].rstrip() + "…"
    cx, cy = x + w / 2, y + h / 2

    parts = [
        f'<g><title>{escape(book["title"])}, by {escape(book["author"])}</title>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}"/>',
        # light on the left edge, shade on the right, so it looks round
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="url(#spineShade)"/>',
    ]
    for by in (y + 16, y + 22, floor - 22, floor - 16):
        parts.append(f'<rect x="{x + 3}" y="{by}" width="{w - 6}" height="2" fill="#d4af37" opacity="0.85"/>')
    parts.append(
        f'<text x="{cx}" y="{cy}" transform="rotate(90 {cx} {cy})" text-anchor="middle" '
        f'dominant-baseline="central" font-family="Georgia, \'Times New Roman\', serif" '
        f'font-size="{size:.1f}" letter-spacing="0.5" fill="{ink}">{escape(title)}</text>'
    )
    parts.append("</g>")
    return "\n".join(parts), w


def bookend(x: float, floor: float) -> str:
    return (
        f'<path d="M{x} {floor} L{x} {floor - 120} Q{x} {floor - 128} {x + 8} {floor - 128} '
        f'L{x + 12} {floor - 128} L{x + 12} {floor - 8} L{x + BOOKEND_W} {floor - 8} '
        f'L{x + BOOKEND_W} {floor} Z" fill="#7d858c"/>'
        f'<rect x="{x}" y="{floor - 128}" width="3" height="128" fill="#a9b1b8"/>'
    )


def plant(x: float, floor: float) -> str:
    leaves = "".join(
        f'<ellipse cx="{x + 35 + dx}" cy="{floor - 70 + dy}" rx="9" ry="26" '
        f'transform="rotate({r} {x + 35 + dx} {floor - 70 + dy})" fill="{c}"/>'
        for dx, dy, r, c in [(-16, 6, -38, "#3f7d4e"), (16, 6, 38, "#3f7d4e"),
                              (-7, -8, -14, "#4f9a5f"), (8, -10, 16, "#4f9a5f"), (0, -16, 0, "#5cae6c")]
    )
    pot = (
        f'<path d="M{x + 14} {floor - 46} L{x + 56} {floor - 46} L{x + 50} {floor} L{x + 20} {floor} Z" fill="#b5653a"/>'
        f'<rect x="{x + 11}" y="{floor - 52}" width="48" height="9" rx="2" fill="#c97a4c"/>'
    )
    return leaves + pot


def board(y: float) -> str:
    return (
        f'<rect x="{PAD - 12}" y="{y}" width="{WIDTH - 2 * PAD + 24}" height="{BOARD_H}" rx="2" fill="url(#wood)"/>'
        f'<rect x="{PAD - 12}" y="{y}" width="{WIDTH - 2 * PAD + 24}" height="3" fill="#c48a52"/>'
        f'<rect x="{PAD - 4}" y="{y + BOARD_H}" width="{WIDTH - 2 * PAD + 8}" height="10" fill="#000" opacity="0.25"/>'
    )


def draw(books: list[dict]) -> str:
    on_shelf = [b for b in books if b.get("status") == "finished"]

    # Fill each shelf left to right; start a new shelf when the next book won't fit.
    usable = WIDTH - 2 * PAD - BOOKEND_W - PLANT_W - 20
    rows, row, used = [], [], 0
    for b in on_shelf:
        w = 48 + seed(b["title"]) % 17
        if row and used + w > usable:
            rows.append(row)
            row, used = [], 0
        row.append(b)
        used += w + GAP
    rows.append(row)

    height = 24 + ROW_H * len(rows)
    body = []
    for i, row in enumerate(rows):
        floor = 24 + ROW_H * (i + 1) - BOARD_H - 14
        x = PAD + 6
        for b in row:
            svg, w = spine(b, x, floor)
            body.append(svg)
            x += w + GAP
        if row:
            body.append(bookend(x + 2, floor))
        if i == len(rows) - 1:
            body.append(plant(WIDTH - PAD - PLANT_W - 6, floor))
        body.append(board(floor))

    count = len(on_shelf)
    label = f"{count} book{'s' if count != 1 else ''} read"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-label="My bookshelf: {label}">
<defs>
  <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#3b2f27"/><stop offset="1" stop-color="#2a211b"/>
  </linearGradient>
  <linearGradient id="wood" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#9a6535"/><stop offset="1" stop-color="#6e4422"/>
  </linearGradient>
  <linearGradient id="spineShade" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0.18"/>
    <stop offset="0.35" stop-color="#fff" stop-opacity="0"/>
    <stop offset="0.8" stop-color="#000" stop-opacity="0.12"/>
    <stop offset="1" stop-color="#000" stop-opacity="0.35"/>
  </linearGradient>
</defs>
<rect width="{WIDTH}" height="{height}" rx="12" fill="url(#wall)"/>
{chr(10).join(body)}
</svg>
"""


def table(books: list[dict]) -> str:
    lines = [
        '<p align="center"><img src="shelf.svg" alt="My bookshelf" width="100%"></p>',
        "",
        "| Book | Author | Status |",
        "|---|---|---|",
    ]
    for b in books:
        lines.append(f'| [{b["title"]}]({b["file"]}) | {b["author"]} | {b.get("status", "").capitalize()} |')
    return "\n".join(lines)


def main() -> None:
    books = tomllib.loads((ROOT / "shelf.toml").read_text(encoding="utf-8")).get("book", [])
    (ROOT / "shelf.svg").write_text(draw(books), encoding="utf-8", newline="\n")

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise SystemExit(f"README.md needs {START} and {END} around the shelf.")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    readme.write_text(f"{head}{START}\n{table(books)}\n{END}{tail}", encoding="utf-8", newline="\n")
    print(f"Drew {sum(b.get('status') == 'finished' for b in books)} book(s) on the shelf; listed {len(books)} in the README.")


if __name__ == "__main__":
    main()
