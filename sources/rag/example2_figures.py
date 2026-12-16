"""
Generates the figures of Example 2 (content/rag/example2-*.svg), from real data: lab-snippets' corpus (imported from the
submodule, without writing bytecode there) and Ollama's nomic-embed-text (local server needed).
- example2-chunking.svg: how Mario Rossi's letter is split into chunks
- example2-table.svg: the `chunks` table of output/rag-example2.db, at runtime
- example2-search.svg: how search() answers a query filtered by candidate

Run with: python3 sources/rag/example2_figures.py
"""
import json, math, sys, urllib.request
from array import array
from html import escape
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "static" / "lab-snippets"))
import data  # noqa: E402
from snippets.lecture_rag.corpus import chunks, letter_chunks  # noqa: E402

CANDIDATE, QUERY, K = "mario-rossi", "What did the candidate research?", 3
FG, DIM, ORANGE, BLUE, GREEN = "#222222", "#666666", "#c8401c", "#1f6fb4", "#2e8b3a"  # for the slides' white background
MONO = 'font-family="monospace"'


def embed(texts: list[str]) -> list[list[float]]:
    req = urllib.request.Request("http://localhost:11434/v1/embeddings", headers={"Content-Type": "application/json"},
                                 data=json.dumps({"model": "nomic-embed-text", "input": texts}).encode())
    return [d["embedding"] for d in json.load(urllib.request.urlopen(req))["data"]]


def cosine(u, v):
    return sum(a * b for a, b in zip(u, v)) / (math.sqrt(sum(a * a for a in u)) * math.sqrt(sum(b * b for b in v)))


def short(text: str, n: int) -> str:
    text = " ".join(text.split())
    return escape(text if len(text) <= n else text[:n - 1] + "…")


def svg(width: int, height: int, body: list[str]) -> str:
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" font-family="sans-serif" font-size="16" fill="{FG}">',
                      '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                      f'<path d="M0,0 L10,5 L0,10 z" fill="{DIM}"/></marker></defs>', *body, "</svg>"])


def arrow(x1, y1, x2, y2, label="", dy=-8):
    out = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{DIM}" stroke-width="2" marker-end="url(#arrow)"/>'
    if label:
        out += f'<text x="{(x1 + x2) / 2}" y="{(y1 + y2) / 2 + dy}" text-anchor="middle" fill="{DIM}" font-size="15">{label}</text>'
    return out


def chunking_figure() -> str:
    paragraphs = data.letter(CANDIDATE).read_text().split("\n\n")
    kept = {c.id.split("#p")[1]: c for c in letter_chunks(CANDIDATE)}
    body = [f'<text x="20" y="28" font-size="20" font-weight="bold">{data.letter(CANDIDATE).name}</text>',
            f'<text x="20" y="50" fill="{DIM}" font-size="15">split on blank lines: {len(paragraphs)} paragraphs</text>',
            f'<text x="600" y="28" font-size="20" font-weight="bold">{len(kept)} chunks (dataclass Chunk)</text>',
            f'<text x="600" y="50" fill="{DIM}" font-size="15">paragraphs with &lt; 10 words are skipped (date, greetings, subject, ...)</text>']
    y, ends = 70, {}
    for i, text in enumerate(paragraphs, start=1):
        words = len(text.split())
        h = 14 + words * 0.75
        ok = str(i) in kept
        style = f'fill="{ORANGE}" fill-opacity="0.1" stroke="{ORANGE}"' if ok else f'fill="none" stroke="{DIM}" stroke-dasharray="4"'
        body.append(f'<rect x="20" y="{y:.0f}" width="380" height="{h:.0f}" rx="4" {style}/>')
        label = f"p{i} · {words} words" + ("" if ok else " · skipped")
        body.append(f'<text x="30" y="{y + min(h, 30) / 2 + 5:.0f}" font-size="13" fill="{FG if ok else DIM}">{label}'
                    f'<tspan fill="{DIM}">  {short(text, 32 if ok else 22)}</tspan></text>')
        ends[str(i)] = y + h / 2
        y += h + 5
    cy, ch = 70, 64
    for i, c in kept.items():
        body.append(arrow(402, ends[i], 596, cy + ch / 2))
        body.append(f'<rect x="600" y="{cy}" width="680" height="{ch}" rx="6" fill="{BLUE}" fill-opacity="0.06" stroke="{BLUE}"/>')
        body.append(f'<text x="612" y="{cy + 20}" {MONO} font-size="15"><tspan fill="{BLUE}" font-weight="bold">{c.id}</tspan>'
                    f'<tspan fill="{DIM}">  candidate={c.candidate}, section="{c.section}"</tspan></text>')
        body.append(f'<text x="612" y="{cy + 40}" font-size="14" fill="{ORANGE}">{escape(c.text.splitlines()[0])}</text>')
        body.append(f'<text x="612" y="{cy + 57}" font-size="14">{short(c.text.split(chr(10), 1)[1], 80)}</text>')
        cy += ch + 6
    body.append(f'<text x="600" y="{cy + 22}" fill="{ORANGE}" font-size="15">prefix added to each chunk: paragraphs say "Mr. Rossi", or just "he"</text>')
    return svg(1300, max(y, cy) + 40, body)


def table_figure(store: list, vectors: dict) -> str:
    shown = [c for c in store if c.candidate == CANDIDATE][1:4] + [None] + [c for c in store if c.id in ("regulations-phd#art5", "regulations-phd#art8")] + [None]
    cols = [("id", 230), ("source", 175), ("candidate", 120), ("section", 230), ("text", 330), ("embedding", 400)]
    body = [f'<text x="20" y="30" font-size="20" font-weight="bold">output/rag-example2.db, table <tspan {MONO}>chunks</tspan>'
            f' <tspan fill="{DIM}" font-weight="normal">({len(store)} rows)</tspan></text>']
    x, y = 20, 50
    for name, w in cols:
        body.append(f'<rect x="{x}" y="{y}" width="{w}" height="34" fill="{BLUE}" fill-opacity="0.15" stroke="{DIM}"/>')
        body.append(f'<text x="{x + 8}" y="{y + 23}" {MONO} font-weight="bold">{name}</text>')
        x += w
    y += 34
    for c in shown:
        x = 20
        if c is None:
            for _, w in cols:
                body.append(f'<rect x="{x}" y="{y}" width="{w}" height="30" fill="none" stroke="{DIM}"/>'
                            f'<text x="{x + w / 2}" y="{y + 21}" text-anchor="middle" fill="{DIM}">⋮</text>')
                x += w
            y += 30
            continue
        blob = array("f", vectors[c.id]).tobytes()
        cells = [(c.id, BLUE), (c.source, FG), (c.candidate or "NULL", FG if c.candidate else DIM), (short(c.section, 24), FG),
                 (short(c.text, 34), FG), (f"x'{blob[:8].hex(' ')} …' ({len(blob)} bytes)", ORANGE)]
        for (_, w), (value, color) in zip(cols, cells):
            body.append(f'<rect x="{x}" y="{y}" width="{w}" height="30" fill="none" stroke="{DIM}"/>'
                        f'<text x="{x + 8}" y="{y + 20}" {MONO} font-size="14" fill="{color}">{value}</text>')
            x += w
        y += 30
    body.append(f'<text x="20" y="{y + 30}" fill="{DIM}" font-size="15">embedding = to_blob(vector): '
                f'{len(blob) // 4} floats × 4 bytes, opaque to SQLite; candidate is NULL for the regulations (no filter matches them)</text>')
    return svg(1530, y + 50, body)


def search_figure(store: list, vectors: dict, query_vector: list[float]) -> str:
    rows = [c for c in store if c.candidate == CANDIDATE]
    scored = sorted(((cosine(query_vector, vectors[c.id]), c) for c in rows), key=lambda p: p[0], reverse=True)
    body = [f'<rect x="20" y="40" width="300" height="90" rx="8" fill="{ORANGE}" fill-opacity="0.2" stroke="{ORANGE}"/>',
            f'<text x="34" y="68" fill="{DIM}" font-size="14">query</text>',
            f'<text x="34" y="92">"{QUERY}"</text>',
            f'<text x="34" y="116" {MONO} font-size="14" fill="{DIM}">candidate = "{CANDIDATE}"</text>',
            arrow(170, 132, 170, 196), f'<text x="182" y="170" fill="{DIM}" font-size="15">① embed([query])</text>',
            f'<rect x="20" y="200" width="300" height="56" rx="8" fill="none" stroke="{ORANGE}"/>',
            f'<text x="34" y="234" {MONO} font-size="14" fill="{ORANGE}">q = [{", ".join(f"{v:+.3f}" for v in query_vector[:3])}, …]</text>',
            f'<rect x="20" y="300" width="300" height="140" rx="8" fill="none" stroke="{BLUE}"/>',
            f'<text x="34" y="326" fill="{DIM}" font-size="14">② SQL: only the rows of the candidate</text>',
            f'<text x="34" y="352" {MONO} font-size="13" fill="{BLUE}">SELECT id, text, embedding</text>',
            f'<text x="34" y="372" {MONO} font-size="13" fill="{BLUE}">FROM chunks</text>',
            f'<text x="34" y="392" {MONO} font-size="13" fill="{BLUE}">WHERE ? IS NULL OR candidate = ?</text>',
            f'<text x="34" y="422" fill="{DIM}" font-size="14">{len(rows)} of {len(store)} rows; the others never reach Python</text>',
            f'<text x="380" y="30" font-size="15" fill="{DIM}">③ for each row: from_blob(embedding), then cosine(q, v), in Python</text>',
            f'<text x="380" y="52" font-size="15" fill="{DIM}">④ sorted(..., reverse=True)[:k], with k = {K}</text>']
    body.append(arrow(322, 228, 376, 228))
    body.append(arrow(322, 370, 376, 370))
    y, bar = 70, 260
    for rank, (score, c) in enumerate(scored):
        top = rank < K
        color = GREEN if top else DIM
        body.append(f'<rect x="380" y="{y}" width="900" height="34" rx="4" fill="{GREEN if top else "none"}" fill-opacity="0.15" stroke="{color}"/>')
        body.append(f'<text x="392" y="{y + 23}" {MONO} font-size="15" fill="{BLUE if top else DIM}">{c.id}</text>')
        body.append(f'<rect x="620" y="{y + 9}" width="{bar * score:.0f}" height="16" fill="{color}"/>')
        body.append(f'<text x="{628 + bar * score:.0f}" y="{y + 23}" {MONO} font-size="15" fill="{color}">{score:.3f}</text>')
        body.append(f'<text x="960" y="{y + 23}" font-size="14" fill="{FG if top else DIM}">{short(c.text.split(chr(10), 1)[1], 36)}</text>')
        y += 40
        if rank == K - 1:
            body.append(f'<line x1="380" y1="{y - 3}" x2="1280" y2="{y - 3}" stroke="{GREEN}" stroke-dasharray="6"/>'
                        f'<text x="1292" y="{y + 2}" font-size="15" fill="{GREEN}">↑ top-{K}</text>')
    return svg(1370, y + 20, body)


if __name__ == "__main__":
    store = chunks()
    vectors = dict(zip([c.id for c in store], embed([c.text for c in store])))
    [query_vector] = embed([QUERY])
    out = ROOT / "content" / "rag"
    (out / "example2-chunking.svg").write_text(chunking_figure())
    (out / "example2-table.svg").write_text(table_figure(store, vectors))
    (out / "example2-search.svg").write_text(search_figure(store, vectors, query_vector))
    print(f"Written 3 figures into {out}")
