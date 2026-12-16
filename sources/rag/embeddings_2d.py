"""
Generates content/rag/embeddings-2d.svg (Example 1): the 6 sentences of lab-snippets' rag/example1,
embedded with Ollama's nomic-embed-text, projected to 2D via PCA (no centring, so vectors stay arrows from the origin).
Also prints the first dimensions of each vector, for the slides. Plain Python, needs a local Ollama server.

Run with: python3 sources/rag/embeddings_2d.py
"""
import json, math, urllib.request
from pathlib import Path

sentences = [
    "The candidate must certify an English level of at least B2.",
    "Applicants need an upper-intermediate knowledge of the English language.",
    "Mario Rossi wrote his thesis on predictive analytics for web data.",
    "Mr. Rossi's dissertation dealt with forecasting models on online datasets.",
    "The recipe calls for two eggs and a cup of flour.",
    "It will probably rain in Bologna tomorrow.",
]
colors = ["#e6502a", "#e6502a", "#3fa7d6", "#3fa7d6", "#aaaaaa", "#aaaaaa"]

req = urllib.request.Request("http://localhost:11434/v1/embeddings", headers={"Content-Type": "application/json"},
                             data=json.dumps({"model": "nomic-embed-text", "input": sentences}).encode())
vectors = [d["embedding"] for d in json.load(urllib.request.urlopen(req))["data"]]
vectors = [[x / math.sqrt(sum(y * y for y in v)) for x in v] for v in vectors]  # unit length
for i, v in enumerate(vectors, 1):
    print(f"{i}) [{', '.join(f'{x:+.3f}' for x in v[:6])}, ...]  ({len(v)} dims)")

def top_component(rows, orthogonal_to=None, steps=200):  # power iteration on rows^T rows
    w = [1.0] * len(rows[0])
    for _ in range(steps):
        if orthogonal_to:
            d = sum(a * b for a, b in zip(w, orthogonal_to)); w = [a - d * b for a, b in zip(w, orthogonal_to)]
        s = [sum(a * b for a, b in zip(r, w)) for r in rows]
        w = [sum(s[k] * rows[k][j] for k in range(len(rows))) for j in range(len(w))]
        n = math.sqrt(sum(a * a for a in w)); w = [a / n for a in w]
    return w

pc1 = top_component(vectors); pc2 = top_component(vectors, orthogonal_to=pc1)
points = [(sum(a * b for a, b in zip(v, pc1)), sum(a * b for a, b in zip(v, pc2))) for v in vectors]
for i, (x, y) in enumerate(points, 1):
    print(f"{i}) 2D: ({x:+.2f}, {y:+.2f}), angle {math.degrees(math.atan2(y, x)):+.0f}°")

# SVG: arrows from the origin (left), scaled so that the longest arrow is 'r' pixels; all x > 0 (shared direction)
size, r = 520, 380
scale = r / max(math.hypot(x, y) for x, y in points)
c, ox = size / 2, 30
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" font-family="sans-serif" font-size="24">',
       '<defs>' + ''.join(f'<marker id="h{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
                          f'<path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>' for i, col in enumerate(colors)) + '</defs>',
       f'<line x1="0" y1="{c}" x2="{size}" y2="{c}" stroke="#666" stroke-dasharray="4"/>',
       f'<line x1="{ox}" y1="0" x2="{ox}" y2="{size}" stroke="#666" stroke-dasharray="4"/>']
for i, ((x, y), col) in enumerate(zip(points, colors)):
    px, py = ox + x * scale, c - y * scale
    n = math.hypot(x, y); sx, sy = x / n, -y / n  # arrow direction, in SVG coordinates
    px2, py2 = points[i ^ 1]  # partner (paraphrases are 1-2, 3-4): the label of the upper arrow goes above, the other below
    side = 1 if math.atan2(y, x) >= math.atan2(py2, px2) else -1
    lx, ly = px + 22 * sx + 18 * side * sy, py + 22 * sy - 18 * side * sx
    svg.append(f'<line x1="{ox}" y1="{c}" x2="{px:.1f}" y2="{py:.1f}" stroke="{col}" stroke-width="3" marker-end="url(#h{i})"/>')
    svg.append(f'<text x="{lx:.1f}" y="{ly:.1f}" fill="{col}" text-anchor="middle" dominant-baseline="middle">{i + 1}</text>')
svg.append('</svg>')
out = Path(__file__).parents[2] / "content" / "rag" / "embeddings-2d.svg"
out.write_text("\n".join(svg))
print(f"Written {out}")
