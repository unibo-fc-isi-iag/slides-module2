"""
Generates content/rag/chunking-strategies.svg: the same (schematic) document, laid out as a strip, chunked in 4 ways
(fixed-size with overlap, recursive, structural, semantic), one row per strategy, aligned for comparison.
Segments are sentences (length = number of characters), dark ones are headings, wider gaps are paragraph breaks.

Run with: python3 sources/rag/chunking_figure.py
"""
from pathlib import Path

FG, DIM, ORANGE = "#222222", "#666666", "#c8401c"
CHUNK_COLORS = ["#1f6fb4", "#2e8b3a", "#b8860b", "#7b3fa0", "#c8401c"]
X0, K = 250, 0.38  # strip start (px), px per character
SENT_GAP, PARA_GAP = 4, 18  # px between sentences, between paragraphs

# The document: (kind, length in chars, topic, paragraph); kind is "h" (heading) or "s" (sentence)
DOC = [("h", 150, "A", 0), ("s", 260, "A", 1), ("s", 180, "A", 1), ("s", 220, "A", 1),
       ("s", 200, "A", 2), ("s", 240, "A", 2), ("s", 160, "B", 2), ("s", 300, "B", 2), ("s", 190, "B", 2),
       ("h", 160, "C", 3), ("s", 230, "C", 4), ("s", 280, "C", 4)]

# layout: x span and char span of each item
items, x, char = [], X0, 0
for n, (kind, length, topic, para) in enumerate(DOC):
    if n > 0:
        x += PARA_GAP if para != DOC[n - 1][3] else SENT_GAP
    items.append({"kind": kind, "x": x, "w": length * K, "c0": char, "c1": char + length, "topic": topic})
    x, char = x + length * K, char + length
X1, TOTAL = x, char


def cx(c):
    """x of a character offset."""
    it = next(i for i in items if c <= i["c1"])
    return it["x"] + (c - it["c0"]) * K


body = []


def text(x, y, s, size=16, color=FG, anchor="start", bold=False):
    weight = ' font-weight="bold"' if bold else ""
    body.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{weight}>{s}</text>')


def strip(y):
    for it in items:
        h = 12 if it["kind"] == "h" else 8
        body.append(f'<rect x="{it["x"]:.1f}" y="{y - h / 2:.1f}" width="{it["w"]:.1f}" height="{h}" rx="2" fill="{FG if it["kind"] == "h" else DIM}"/>')


def box(x1, x2, y, c, label=True, h=30):
    color = CHUNK_COLORS[c % len(CHUNK_COLORS)]
    body.append(f'<rect x="{x1 - 3:.1f}" y="{y - h / 2:.1f}" width="{x2 - x1 + 6:.1f}" height="{h}" rx="6" '
                f'fill="{color}" fill-opacity="0.18" stroke="{color}" stroke-width="2"/>')
    if label:
        text((x1 + x2) / 2, y - h / 2 - 6, f"chunk {c + 1}", 13, color, "middle", bold=True)


def row(y, title, lines):
    text(20, y - 6, title, 19, FG, bold=True)
    for i, line in enumerate(lines):
        text(20, y + 14 + i * 17, line, 13, DIM)
    body.append(f'<line x1="20" y1="{y + 62}" x2="{X1 + 10}" y2="{y + 62}" stroke="#dddddd"/>')


def span(first, last):
    return items[first]["x"], items[last]["x"] + items[last]["w"]


# 0. the document itself, annotated
y = 40
text(20, y + 4, "The document", 19, FG, bold=True)
strip(y)
for label, first, last in [("Article 5", 0, 8), ("Article 6", 9, 11)]:
    a, b = span(first, last)
    body.append(f'<path d="M{a},{y - 14} L{a},{y - 20} L{b},{y - 20} L{b},{y - 14}" fill="none" stroke="{FG}"/>')
    text((a + b) / 2, y - 26, label, 14, FG, "middle", bold=True)
for label, first, last in [("¶ 1", 1, 3), ("¶ 2", 4, 8), ("¶ 1", 10, 11)]:
    a, b = span(first, last)
    body.append(f'<path d="M{a},{y + 12} L{a},{y + 18} L{b},{y + 18} L{b},{y + 12}" fill="none" stroke="{DIM}"/>')
    text((a + b) / 2, y + 34, label, 13, DIM, "middle")
for label, first, last in [("topic: language certificates", 0, 5), ("topic: exemptions", 6, 8), ("topic: deadlines", 9, 11)]:
    a, b = span(first, last)
    text((a + b) / 2, y + 52, label, 13, ORANGE, "middle")
body.append(f'<line x1="20" y1="{y + 66}" x2="{X1 + 10}" y2="{y + 66}" stroke="#bbbbbb"/>')

# 1. fixed-size, with overlap: two lanes, so that overlaps are visible
size, overlap = 700, 120
fixed = [(s, min(s + size, TOTAL)) for s in range(0, TOTAL - overlap, size - overlap)]
y = 160
row(y, "1. Fixed-size", [f"every {size} chars, {overlap} of overlap", "cuts anywhere (✂)"])
strip(y + 10)
for c, (a, b) in enumerate(fixed):
    box(cx(a), cx(b), y + 10 + (-9 if c % 2 == 0 else 9), c, label=False, h=24)
    text((cx(a) + cx(b)) / 2, y + 10 + (-28 if c % 2 == 0 else 38), f"chunk {c + 1}", 13, CHUNK_COLORS[c % 5], "middle", bold=True)
for a, b in fixed:
    for c in (a, b):
        if 0 < c < TOTAL and not any(c in (it["c0"], it["c1"]) for it in items):
            text(cx(c), y + 17, "✂", 22, ORANGE, "middle", bold=True)

# 2. recursive: paragraphs first; a paragraph above 900 chars is split on sentences
y = 290
row(y, "2. Recursive", ["paragraphs; if too long (> 900", "chars), sentences; then words ..."])
strip(y + 10)
for c, (first, last) in enumerate([(0, 3), (4, 6), (7, 8), (9, 11)]):
    box(*span(first, last), y + 10, c)

# 3. structural: one chunk per article
y = 410
row(y, "3. Structural", ["the document's own units:", "here, one chunk per article"])
strip(y + 10)
for c, (first, last) in enumerate([(0, 8), (9, 11)]):
    box(*span(first, last), y + 10, c)

# 4. semantic: cut where consecutive sentences are dissimilar
y = 530
row(y, "4. Semantic", ["cut where similarity of", "consecutive sentences drops"])
strip(y + 10)
for c, (first, last) in enumerate([(0, 5), (6, 8), (9, 11)]):
    box(*span(first, last), y + 10, c)
sims = [0.85 if a["topic"] == b["topic"] else 0.35 for a, b in zip(items, items[1:])]
sims = [s + d for s, d in zip(sims, [0.03, -0.05, 0.04, -0.02, 0.05, 0, -0.04, 0.02, 0, 0.03, -0.03])]
py, ph = y + 40, 46  # similarity plot, below the strip, one point per boundary between sentences
points = [((a["x"] + a["w"] + b["x"]) / 2, py + ph * (1 - s)) for (a, b), s in zip(zip(items, items[1:]), sims)]
body.append(f'<line x1="{X0}" y1="{py + ph * 0.4}" x2="{X1}" y2="{py + ph * 0.4}" stroke="{ORANGE}" stroke-dasharray="5"/>')
text(X1 + 6, py + ph * 0.4 + 4, "threshold", 12, ORANGE)
body.append(f'<polyline points="{" ".join(f"{px:.1f},{qy:.1f}" for px, qy in points)}" fill="none" stroke="{FG}" stroke-width="1.5"/>')
for (px, qy), s in zip(points, sims):
    body.append(f'<circle cx="{px:.1f}" cy="{qy:.1f}" r="{5 if s < 0.6 else 3}" fill="{ORANGE if s < 0.6 else FG}"/>')
text(20, py + 30, "cos(sentence i, i + 1):", 13, DIM)
text(20, py + 47, "a drop = a new topic,", 13, ORANGE)
text(20, py + 64, "even mid-paragraph", 13, ORANGE)

legend_y = 680
body.append(f'<rect x="250" y="{legend_y - 12}" width="40" height="12" rx="2" fill="{FG}"/>')
text(298, legend_y - 1, "heading", 14)
body.append(f'<rect x="380" y="{legend_y - 10}" width="40" height="8" rx="2" fill="{DIM}"/>')
text(428, legend_y - 1, "sentence (length = number of characters); wider gaps = paragraph breaks", 14)

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {X1 + 80:.0f} 695" font-family="sans-serif">', *body, "</svg>"]
out = Path(__file__).parents[2] / "content" / "rag" / "chunking-strategies.svg"
out.write_text("\n".join(svg))
print(f"Written {out}")
