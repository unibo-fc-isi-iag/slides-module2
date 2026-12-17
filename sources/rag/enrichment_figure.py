"""
Generates content/rag/chunk-enrichment.svg: a chunk of the regulations (Article 5), as is vs. enriched with
(a) the document's title + section, (b) an LLM-written context (contextual retrieval); scores are real cosine similarities
w.r.t. a query, computed with Ollama's nomic-embed-text (local server needed). The context of (b) is an example, written by hand.

Run with: python3 sources/rag/enrichment_figure.py
"""
import json, math, textwrap, urllib.request
from html import escape
from pathlib import Path

FG, DIM, ORANGE, BLUE, GREEN, PURPLE = "#222222", "#666666", "#c8401c", "#1f6fb4", "#2e8b3a", "#7b3fa0"
QUERY = "Do I need to prove my English to apply?"
CHUNK = ("Candidates without a valid certificate may still apply: their proficiency is then verified during the interview, "
         "and a candidate judged below B2 level is excluded from the ranking.")
TITLE = "[Regulations of the PhD Programme in Computer Science and Engineering > Article 5 - Language requirements]"
CONTEXT = ("[This chunk is from Article 5 (Language requirements) of the regulations for admission to the PhD Programme in "
           "Computer Science and Engineering; it explains what happens to applicants who lack an English language certificate "
           "(B2 level required).]")


def embed(texts):
    req = urllib.request.Request("http://localhost:11434/v1/embeddings", headers={"Content-Type": "application/json"},
                                 data=json.dumps({"model": "nomic-embed-text", "input": texts}).encode())
    return [d["embedding"] for d in json.load(urllib.request.urlopen(req))["data"]]


def cosine(u, v):
    return sum(a * b for a, b in zip(u, v)) / math.sqrt(sum(a * a for a in u) * sum(b * b for b in v))


q, *vs = embed([QUERY, CHUNK, TITLE + "\n" + CHUNK, CONTEXT + "\n" + CHUNK])
scores = [cosine(q, v) for v in vs]
body = []


def text(x, y, s, size=15, color=FG, anchor="start", bold=False, italic=False):
    extra = (' font-weight="bold"' if bold else "") + (' font-style="italic"' if italic else "")
    body.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{extra}>{s}</text>')


def para(x, y, s, width, color=FG, size=14):
    """Wrapped text; returns the y after it."""
    for line in textwrap.wrap(s, width):
        text(x, y, escape(line), size, color)
        y += size + 4
    return y


def chunk_box(x, y, w, prefix, prefix_color):
    lines = (textwrap.wrap(prefix, 92) if prefix else []) + textwrap.wrap(CHUNK, 92)
    h = 16 + 18 * len(lines)
    body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{BLUE}"/>')
    n_prefix = len(textwrap.wrap(prefix, 92)) if prefix else 0
    for i, line in enumerate(lines):
        text(x + 10, y + 22 + 18 * i, escape(line), 14, prefix_color if i < n_prefix else FG)
    return y + h


def score(x, y, s, best):
    color = GREEN if best else FG
    body.append(f'<rect x="{x}" y="{y - 22}" width="{s * 200:.0f}" height="12" fill="{color}" fill-opacity="0.6"/>')
    text(x + s * 200 + 8, y - 11, f"{s:.3f}", 16, color, bold=best)


# left: the document, with the chunk highlighted
body.append(f'<rect x="20" y="70" width="230" height="300" rx="6" fill="none" stroke="{DIM}"/>')
text(32, 96, "regulations-phd.md", 14, FG, bold=True)
text(32, 120, "## Article 5 - Language", 13, FG, bold=True)
for i, w in enumerate([190, 200, 170, 205, 185, 200, 150, 195]):
    body.append(f'<rect x="32" y="{136 + i * 18}" width="{w}" height="7" rx="2" fill="{DIM}"/>')
body.append(f'<rect x="28" y="{136 + 6 * 18 - 6}" width="214" height="{2 * 18 + 2}" rx="4" fill="none" stroke="{BLUE}" stroke-width="2.5"/>')
text(32, 310, "the chunk never says", 13, ORANGE)
text(32, 327, "English: a certificate", 13, ORANGE)
text(32, 344, 'of what? "proficiency" in what?', 13, ORANGE, italic=True)

# right: the query
text(300, 40, "query:", 15, DIM)
text(350, 40, f'"{QUERY}"', 16, FG, bold=True)
text(1000, 84, "cosine similarity with the query", 13, DIM)
text(1000, 101, "(nomic-embed-text)", 13, DIM)

rows = [(110, "as is", "", FG, None),
        (230, "(a) prepend title + section", TITLE, PURPLE, "deterministic, free"),
        (370, "(b) contextual retrieval", CONTEXT, ORANGE, "an LLM reads the whole document + the chunk, and writes the context: one call per chunk")]
for (y, title, prefix, color, note), s in zip(rows, scores):
    body.append(f'<line x1="252" y1="{180 + 6}" x2="288" y2="{y + 20}" stroke="{DIM}" stroke-width="1.5"/>')
    text(300, y - 8, title, 16, color if prefix else FG, bold=True)
    if note:
        text(300 + len(title) * 9 + 14, y - 8, note, 13, DIM, italic=True)
    end = chunk_box(300, y, 680, prefix, color)
    score(1000, (y + end) / 2 + 12, s, s == max(scores))

text(300, 535, "the enriched text is what gets embedded, and BM25-indexed: with (b), the chunk also matches the keyword \"English\";", 14, DIM)
text(300, 555, "the LLM's context of (b) is an example, written by hand; the scores are real", 14, DIM)

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1300 570" font-family="sans-serif">', *body, "</svg>"]
out = Path(__file__).parents[2] / "content" / "rag" / "chunk-enrichment.svg"
out.write_text("\n".join(svg))
print(f"Written {out}; scores: {[round(s, 3) for s in scores]}")
