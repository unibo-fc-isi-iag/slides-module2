"""
Generates content/rag/metadata.svg: (left) a chunk with its metadata, and what each field is for;
(right) pre- vs post-filtering, with the real ranking of lab-snippets' corpus for a query, by Ollama's nomic-embed-text
(local server needed; the corpus is imported from the submodule, without writing bytecode there).

Run with: python3 sources/rag/metadata_figure.py
"""
import json, math, sys, textwrap, urllib.request
from html import escape
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "static" / "lab-snippets"))
from snippets.lecture_rag.corpus import chunks  # noqa: E402

FG, DIM, ORANGE, BLUE, GREEN, PURPLE, GOLD = "#222222", "#666666", "#c8401c", "#1f6fb4", "#2e8b3a", "#7b3fa0", "#b8860b"
QUERY, CANDIDATE, K = "research experience", "jean-dupont", 3
COLORS = {"jean-dupont": BLUE, "mario-rossi": GOLD, "mohammed-ali": PURPLE, None: DIM}


def embed(texts):
    req = urllib.request.Request("http://localhost:11434/v1/embeddings", headers={"Content-Type": "application/json"},
                                 data=json.dumps({"model": "nomic-embed-text", "input": texts}).encode())
    return [d["embedding"] for d in json.load(urllib.request.urlopen(req))["data"]]


def cosine(u, v):
    return sum(a * b for a, b in zip(u, v)) / math.sqrt(sum(a * a for a in u) * sum(b * b for b in v))


store = chunks()
q, *vs = embed([QUERY] + [c.text for c in store])
ranked = sorted(((cosine(q, v), c) for c, v in zip(store, vs)), key=lambda p: p[0], reverse=True)
body = []


def text(x, y, s, size=15, color=FG, anchor="start", bold=False, italic=False, mono=False):
    extra = (' font-weight="bold"' if bold else "") + (' font-style="italic"' if italic else "") + (' font-family="monospace"' if mono else "")
    body.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{extra}>{s}</text>')


def arrow(x1, y1, x2, y2, color=DIM):
    body.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.5" marker-end="url(#arrow)"/>')


# left: a chunk and its metadata
chunk = next(c for c in store if c.id == "letter-jean-dupont#p9")
text(20, 30, "A chunk, with its metadata", 20, FG, bold=True)
body.append(f'<rect x="20" y="50" width="400" height="400" rx="8" fill="{BLUE}" fill-opacity="0.05" stroke="{BLUE}"/>')
text(36, 78, "text", 14, DIM, mono=True)
y = 98
for line in textwrap.wrap(" ".join(chunk.text.split()), 52)[:4]:
    text(36, y, escape(line), 13); y += 17
text(36, y, "…", 13); y += 26
text(36, y, "embedding", 14, DIM, mono=True)
text(36, y + 20, f"[{', '.join(f'{x:+.3f}' for x in vs[store.index(chunk)][:3])}, …]", 13, ORANGE, mono=True)
fields = [("id", chunk.id, "unique key", True),
          ("source", chunk.source, "citations", True),
          ("section", chunk.section, "citations", True),
          ("candidate", chunk.candidate, "filters", True),
          ("indexed_at", "2026-12-01", "staleness", False),
          ("readers", "committee", "access control", False),
          ("hash", "9f2c…e1", "re-index if changed", False)]
y += 58
for name, value, use, real in fields:
    text(36, y, name, 14, FG if real else DIM, bold=True, mono=True)
    text(150, y, escape(value), 14, BLUE if real else DIM, mono=True, italic=not real)
    arrow(410, y - 5, 448, y - 5)
    text(456, y, use, 14, GREEN, bold=True)
    y += 26
text(36, y + 4, "grey italics: further examples, not in our corpus", 12, DIM, italic=True)

# right: pre- vs post-filtering
x0 = 640
text(x0, 30, f'Filtered retrieval: "{QUERY}", only {CANDIDATE}, k = {K}', 20, FG, bold=True)


def ranking(x, y, rows, highlight, title, subtitle, result):
    text(x, y, title, 17, FG, bold=True)
    text(x, y + 20, subtitle, 13, DIM)
    y += 36
    for i, (s, c) in enumerate(rows):
        on = c.id in highlight
        color = COLORS[c.candidate]
        body.append(f'<rect x="{x}" y="{y}" width="300" height="24" rx="4" fill="{color}" fill-opacity="{0.2 if on else 0.06}" '
                    f'stroke="{GREEN if on else color}" stroke-width="{2.5 if on else 1}"/>')
        text(x + 8, y + 17, c.id, 13, color, mono=True, bold=on)
        text(x + 292, y + 17, f"{s:.3f}", 13, FG if on else DIM, "end", mono=True)
        y += 28
    text(x, y + 18, result, 15, GREEN if highlight else ORANGE, bold=True)
    return y


top = ranked[:10]
post_kept = [c.id for _, c in top[:K] if c.candidate == CANDIDATE]
y = ranking(x0, 70, top, post_kept, "Post-filtering: KNN, then filter",
            f"top-{K} of all {len(store)} chunks, then keep those of {CANDIDATE}", f"→ {len(post_kept)} results (of {K} wanted)")
body.append(f'<line x1="{x0 - 6}" y1="{106 + K * 28 - 2}" x2="{x0 + 306}" y2="{106 + K * 28 - 2}" stroke="{ORANGE}" stroke-width="2" stroke-dasharray="6"/>')
text(x0 + 312, 106 + K * 28 + 3, f"k = {K}", 13, ORANGE)
pre = [(s, c) for s, c in ranked if c.candidate == CANDIDATE]
ranking(x0 + 380, 70, pre, [c.id for _, c in pre[:K]], "Pre-filtering: filter, then KNN",
        f"only the {len(pre)} chunks of {CANDIDATE}, then top-{K}", f"→ {K} results")
legend = " · ".join(f'<tspan fill="{color}">{name or "regulations"}</tspan>' for name, color in COLORS.items())
text(x0, 470, legend, 14)
text(x0, 492, "real cosine similarities (nomic-embed-text); post-filtering is common with ANN indexes", 13, DIM)

svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1340 505" font-family="sans-serif">',
       f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{DIM}"/></marker></defs>',
       *body, "</svg>"]
out = ROOT / "content" / "rag" / "metadata.svg"
out.write_text("\n".join(svg))
print(f"Written {out}; post-filtering kept {post_kept}")
