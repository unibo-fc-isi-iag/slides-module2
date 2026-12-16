"""
Generates content/rag/ann.svg: exact KNN (brute force) vs two approximate (ANN) indexes, IVF and HNSW, on toy 2D points.
Points are random (fixed seed), the seed being chosen so that IVF misses one of the true neighbours (as it may happen).

Run with: python3 sources/rag/ann_figure.py
"""
import math, random
from pathlib import Path

FG, DIM, ORANGE, BLUE, GREEN, PURPLE = "#222222", "#666666", "#c8401c", "#1f6fb4", "#2e8b3a", "#7b3fa0"
CLUSTER_COLORS = ["#1f6fb4", "#2e8b3a", "#b8860b", "#7b3fa0"]
K, SIZE = 3, 400  # neighbours to find, panel size (px)


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def make(seed):
    rnd = random.Random(seed)
    centres = [(0.27, 0.28), (0.73, 0.27), (0.28, 0.73), (0.72, 0.72)]
    points = [(min(max(rnd.gauss(cx, 0.11), 0.04), 0.96), min(max(rnd.gauss(cy, 0.11), 0.04), 0.96))
              for cx, cy in centres for _ in range(12)]
    for _ in range(5):  # a few k-means steps: the IVF centroids
        groups = [[p for p in points if min(range(4), key=lambda c: dist(p, centres[c])) == i] for i in range(4)]
        centres = [(sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g)) for g in groups]
    cluster = [min(range(4), key=lambda c: dist(p, centres[c])) for p in points]
    query = (0.5 + rnd.uniform(-0.08, 0.08), 0.5 + rnd.uniform(-0.15, 0.15))
    return points, centres, cluster, query


def hnsw(points, centres, cluster, query, ef=K + 2):
    """Returns (edges of the lower layer, upper-layer nodes, entry, path, visited, found)."""
    n = len(points)
    edges = {i: set() for i in range(n)}
    for i in range(n):  # lower layer: each point linked to its 4 nearest neighbours
        for j in sorted(range(n), key=lambda j: dist(points[i], points[j]))[1:5]:
            edges[i].add(j); edges[j].add(i)
    upper = [min((i for i in range(n) if cluster[i] == c), key=lambda i: dist(points[i], centres[c])) for c in range(4)]
    entry = max(upper, key=lambda i: dist(points[i], query))
    visited, current, path = {entry}, entry, [entry]
    while True:  # upper layer (fully connected here): greedy
        visited.update(upper)
        best = min(upper, key=lambda j: dist(points[j], query))
        if best == current:
            break
        current = best; path.append(current)
    beam = [current]  # lower layer: beam search, keeping the ef closest candidates seen so far
    expanded = set()
    while True:
        todo = [i for i in beam if i not in expanded]
        if not todo:
            break
        i = min(todo, key=lambda j: dist(points[j], query))
        expanded.add(i)
        if i != path[-1] and any(i in edges[a] for a in path[-1:]):
            path.append(i)
        visited.update(edges[i])
        beam = sorted(set(beam) | edges[i], key=lambda j: dist(points[j], query))[:ef]
    return edges, upper, entry, path, visited, set(beam[:K])


def connected(edges):
    seen, todo = set(), [0]
    while todo:
        i = todo.pop()
        if i not in seen:
            seen.add(i); todo.extend(edges[i])
    return len(seen) == len(edges)


def ivf_misses(points, centres, cluster, query):
    true = sorted(range(len(points)), key=lambda i: dist(points[i], query))[:K]
    probe = min(range(4), key=lambda c: dist(query, centres[c]))
    return [i for i in true if cluster[i] != probe]


def good(seed):
    pts, cen, clu, q = make(seed)
    e, *_, found = hnsw(pts, cen, clu, q)
    true = set(sorted(range(len(pts)), key=lambda i: dist(pts[i], q))[:K])
    return len(ivf_misses(pts, cen, clu, q)) == 1 and connected(e) and found == true


seed = next(s for s in range(5000) if good(s))
points, centres, cluster, query = make(seed)
n = len(points)
edges, upper, entry, path, visited, found = hnsw(points, centres, cluster, query)
true_knn = sorted(range(len(points)), key=lambda i: dist(points[i], query))[:K]
body = []


def xy(p, ox):
    return ox + 20 + p[0] * (SIZE - 40), 90 + p[1] * (SIZE - 40)


def line(p, q, ox, color, width=1, opacity=1.0, dash=""):
    (x1, y1), (x2, y2) = xy(p, ox), xy(q, ox)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    body.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}" stroke-opacity="{opacity}"{d}/>')


def dot(p, ox, color, r=6, ring=None):
    x, y = xy(p, ox)
    body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>')
    if ring:
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 5}" fill="none" stroke="{ring}" stroke-width="2.5"/>')


def star(p, ox):
    x, y = xy(p, ox)
    pts = " ".join(f"{x + (13 if i % 2 == 0 else 5.5) * math.sin(i * math.pi / 5):.1f},{y - (13 if i % 2 == 0 else 5.5) * math.cos(i * math.pi / 5):.1f}" for i in range(10))
    body.append(f'<polygon points="{pts}" fill="{ORANGE}" stroke="white" stroke-width="1.5"/>')


def text(x, y, s, size=17, color=FG, anchor="middle", bold=False):
    body.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{" font-weight=" + chr(34) + "bold" + chr(34) if bold else ""}>{s}</text>')


def frame(ox, title, subtitle):
    body.append(f'<rect x="{ox}" y="70" width="{SIZE}" height="{SIZE}" rx="8" fill="none" stroke="{DIM}"/>')
    text(ox + SIZE / 2, 30, title, 21, FG, bold=True)
    text(ox + SIZE / 2, 56, subtitle, 15, DIM)


# 1. Exact: compare the query with all points
ox = 10
frame(ox, "Exact (brute force)", "sqlite-vec, Example 2")
for p in points:
    line(query, p, ox, DIM, 1, 0.35)
for i, p in enumerate(points):
    dot(p, ox, DIM, ring=GREEN if i in true_knn else None)
star(query, ox)
text(ox + SIZE / 2, 500, f"{len(points)} comparisons: the true top-{K}, always", 16)
text(ox + SIZE / 2, 524, "cost grows linearly with N", 15, DIM)

# 2. IVF: compare with centroids, then only with the points of the nearest cluster
ox = 450
frame(ox, "IVF (inverted file index)", "clusters, built at indexing time")
probe = min(range(4), key=lambda c: dist(query, centres[c]))
for c in centres:
    line(query, c, ox, ORANGE, 2, 0.9, "6")
for i, p in enumerate(points):
    if cluster[i] == probe:
        line(query, p, ox, DIM, 1, 0.45)
ivf_knn = sorted([i for i in range(len(points)) if cluster[i] == probe], key=lambda i: dist(points[i], query))[:K]
for i, p in enumerate(points):
    ring = GREEN if i in ivf_knn else (ORANGE if i in true_knn else None)
    dot(p, ox, CLUSTER_COLORS[cluster[i]], 6 if cluster[i] == probe else 5, ring)
    if cluster[i] != probe:
        body[-1 if not ring else -2] = body[-1 if not ring else -2].replace('fill="', 'fill-opacity="0.3" fill="', 1)
for c, col in zip(centres, CLUSTER_COLORS):
    x, y = xy(c, ox)
    body.append(f'<path d="M{x - 9},{y - 9} L{x + 9},{y + 9} M{x - 9},{y + 9} L{x + 9},{y - 9}" stroke="{col}" stroke-width="4"/>')
star(query, ox)
n_ivf = 4 + sum(1 for c in cluster if c == probe)
text(ox + SIZE / 2, 500, f"4 centroids + {n_ivf - 4} points = {n_ivf} comparisons", 16)
text(ox + SIZE / 2, 524, "may miss neighbours across borders (orange ring)", 15, ORANGE)

# 3. HNSW: greedy walk on a sparse upper layer, then beam search (ef candidates) on the dense lower layer
ox = 890
frame(ox, "HNSW (navigable graph)", "proximity graphs, built at indexing time")
for i in range(n):
    for j in edges[i]:
        if i < j:
            line(points[i], points[j], ox, DIM, 1, 0.35)
for i in upper:
    for j in upper:
        if i < j:
            line(points[i], points[j], ox, PURPLE, 2.5, 0.6, "7 4")
for a, b in zip(path, path[1:]):
    line(points[a], points[b], ox, ORANGE, 3.5, 0.95)
for i, p in enumerate(points):
    dot(p, ox, PURPLE if i in upper else DIM, 8 if i in upper else 5, GREEN if i in found else None)
x, y = xy(points[entry], ox)
text(x, y + 26, "entry", 14, PURPLE)
star(query, ox)
text(ox + SIZE / 2, 500, f"{len(visited)} comparisons, following the orange path", 16)
text(ox + SIZE / 2, 524, "upper layer (purple): long jumps; lower layer: local steps", 15, DIM)

legend = (f'<g font-size="15" fill="{FG}"><polygon points="25,566 29,575 38,575 31,581 34,590 25,584 16,590 19,581 12,575 21,575" fill="{ORANGE}"/>'
          f'<text x="46" y="584">query</text><circle cx="140" cy="578" r="10" fill="none" stroke="{GREEN}" stroke-width="2.5"/>'
          f'<text x="158" y="584">top-{K} returned</text>'
          f'<text x="340" y="574" fill="{DIM}">ANN = Approximate Nearest Neighbours: far fewer comparisons, at the price of some recall</text>'
          f'<text x="340" y="596" fill="{DIM}">not in sqlite-vec (v0.1.x); available in pgvector, Qdrant, Chroma, FAISS, Milvus, ...</text></g>')
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1300 612" font-family="sans-serif">', *body, legend, "</svg>"]
out = Path(__file__).parents[2] / "content" / "rag" / "ann.svg"
out.write_text("\n".join(svg))
print(f"Written {out} (seed {seed}; HNSW found true top-{K}: {found == set(true_knn)})")
