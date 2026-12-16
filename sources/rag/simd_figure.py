"""
Generates content/rag/simd.svg: dot product (the core of cosine similarity) of two 768-dim vectors, scalar vs SIMD.

Run with: python3 sources/rag/simd_figure.py
"""
from pathlib import Path

FG, DIM, ORANGE, BLUE, GREEN = "#222222", "#666666", "#c8401c", "#1f6fb4", "#2e8b3a"
N, LANES, W = 768, 8, 56  # vector dimension, floats per 256-bit register (AVX), lane width in px
body = []


def text(x, y, s, size=18, color=FG, anchor="start", mono=False, bold=False):
    family = ' font-family="monospace"' if mono else ""
    weight = ' font-weight="bold"' if bold else ""
    body.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{family}{weight}>{s}</text>')


def lanes(x, y, name, color, active, label=None):
    """A row of LANES boxes, the first `active` ones highlighted."""
    text(x - 12, y + 26, name, 18, color, "end", mono=True)
    for i in range(LANES):
        on = i < active
        body.append(f'<rect x="{x + i * W}" y="{y}" width="{W - 4}" height="38" rx="4" fill="{color if on else "none"}" '
                    f'fill-opacity="0.15" stroke="{color if on else DIM}"{"" if on else " stroke-dasharray=" + chr(34) + "4" + chr(34)}/>')
        text(x + i * W + (W - 4) / 2, y + 25, label.format(i) if label else f"{name[0]}{i}", 15, color if on else DIM, "middle", mono=True)
    text(x + LANES * W + 6, y + 25, "…", 18, DIM)


def ops(x, y, active, symbol="×"):
    for i in range(LANES):
        on = i < active
        cx = x + i * W + (W - 4) / 2
        body.append(f'<circle cx="{cx}" cy="{y}" r="15" fill="none" stroke="{ORANGE if on else "none"}" stroke-width="2"/>')
        if on:
            text(cx, y + 6, symbol, 18, ORANGE, "middle", bold=True)


def panel(y, title, subtitle, active, steps, note):
    text(20, y, title, 22, FG, bold=True)
    text(20, y + 26, subtitle, 16, DIM)
    x = 120
    lanes(x, y + 50, "a", BLUE, active)
    lanes(x, y + 96, "b", BLUE, active)
    ops(x, y + 162, active)
    if active > 1:
        lanes(x, y + 190, "acc", GREEN, active, "s{}")
    else:  # a single accumulator
        text(x - 12, y + 216, "acc", 18, GREEN, "end", mono=True)
        body.append(f'<rect x="{x}" y="{y + 190}" width="{W - 4}" height="38" rx="4" fill="{GREEN}" fill-opacity="0.15" stroke="{GREEN}"/>')
        text(x + (W - 4) / 2, y + 215, "s", 15, GREEN, "middle", mono=True)
    body.append(f'<rect x="{x + LANES * W + 50}" y="{y + 60}" width="330" height="160" rx="8" fill="{ORANGE}" fill-opacity="0.08" stroke="{ORANGE}"/>')
    text(x + LANES * W + 215, y + 110, f"{steps} steps", 30, ORANGE, "middle", bold=True)
    text(x + LANES * W + 215, y + 145, f"for {N} dimensions", 16, DIM, "middle")
    text(x + LANES * W + 215, y + 185, note, 15, FG, "middle")


panel(40, "Scalar: one pair of floats per instruction",
      "acc += a[i] * b[i], for i in 0 … 767 (Example 2 does it in interpreted Python: even slower)", 1, N, "one multiply-add each")
panel(350, f"SIMD: {LANES} pairs of floats per instruction (e.g. AVX, 256-bit registers)",
      "Single Instruction, Multiple Data: the CPU multiplies and adds 8 lanes at once", LANES, N // LANES,
      f"then sum the {LANES} lanes: s0 + … + s7")
text(20, 670, "Cosine similarity = a · b / (‖a‖ ‖b‖): dot products all the way down. ARM's NEON has 4 lanes, AVX-512 has 16.", 16, DIM)

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 690" font-family="sans-serif">', *body, "</svg>"]
out = Path(__file__).parents[2] / "content" / "rag" / "simd.svg"
out.write_text("\n".join(svg))
print(f"Written {out}")
