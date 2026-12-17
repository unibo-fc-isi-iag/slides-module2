"""
Generates two figures explaining precision and recall in general:
- content/rag/precision-recall-sets.svg: relevant vs. retrieved items, as sets (TP, FP, FN, TN)
- content/rag/precision-recall-at-k.svg: a ranked list, and precision@k / recall@k as k grows

Run with: python3 sources/rag/precision_recall_figure.py
"""
import math, random
from pathlib import Path

OUT = Path(__file__).parents[2] / "content" / "rag"
FG, DIM, ORANGE, BLUE, GREEN, LIGHT = "#222222", "#666666", "#c8401c", "#1f6fb4", "#2e8b3a", "#bbbbbb"


def svg(w, h, body):
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 60 {w} {h - 60}" width="{w}" height="{h - 60}" '
                      'font-family="Helvetica, Arial, sans-serif">', *body, "</svg>"])


def text(body, x, y, s, size=20, color=FG, anchor="start", bold=False, italic=False):
    extra = (' font-weight="bold"' if bold else "") + (' font-style="italic"' if italic else "")
    body.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{extra}>{s}</text>')


def dot(body, x, y, relevant, retrieved, r=11):
    fill = GREEN if relevant else "#ffffff"
    stroke = GREEN if relevant else LIGHT
    body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')


def fraction(body, x, y, num, den, color=FG, size=24):
    """A fraction, as two lines of coloured dot-counts: num = list of (count, colour), den likewise."""
    text(body, x, y - 10, num, size, color, "middle")
    body.append(f'<line x1="{x - 90}" y1="{y}" x2="{x + 90}" y2="{y}" stroke="{FG}" stroke-width="2"/>')
    text(body, x, y + 28, den, size, color, "middle")


# ---------------------------------------------------------------- 1. sets
def sets():
    W, H = 1700, 760
    b = []
    # the store
    X0, Y0, X1, Y1 = 40, 80, 860, 720
    b.append(f'<rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" rx="14" fill="#fafafa" stroke="{LIGHT}" stroke-width="2"/>')
    text(b, X0 + 16, Y0 + 32, "all items (e.g. chunks in the store)", 20, DIM, italic=True)
    REL = (370, 400, 230, 170)   # ellipse: cx, cy, rx, ry
    RET = (580, 400, 175)        # circle: cx, cy, r
    inside_rel = lambda x, y: ((x - REL[0]) / REL[2]) ** 2 + ((y - REL[1]) / REL[3]) ** 2 <= 1
    inside_ret = lambda x, y: (x - RET[0]) ** 2 + (y - RET[1]) ** 2 <= RET[2] ** 2
    b.append(f'<ellipse cx="{REL[0]}" cy="{REL[1]}" rx="{REL[2]}" ry="{REL[3]}" fill="{GREEN}" fill-opacity="0.08" stroke="{GREEN}" stroke-width="3" stroke-dasharray="10 6"/>')
    b.append(f'<circle cx="{RET[0]}" cy="{RET[1]}" r="{RET[2]}" fill="{BLUE}" fill-opacity="0.08" stroke="{BLUE}" stroke-width="4"/>')
    text(b, REL[0] - 150, REL[1] - REL[3] - 14, "relevant", 22, GREEN, "middle", bold=True)
    text(b, RET[0] + 120, RET[1] - RET[2] - 14, "retrieved", 22, BLUE, "middle", bold=True)

    rng = random.Random(7)
    placed = []
    LABELS = [(220, 220), (260, 220), (300, 220), (660, 216), (700, 216), (740, 216), (465, 388), (690, 388), (210, 388), (120, 683),
              (X0 + 120, Y0 + 28), (X0 + 240, Y0 + 28), (X0 + 360, Y0 + 28)]

    def place(n, ok):
        out = []
        while len(out) < n:
            x, y = rng.uniform(X0 + 30, X1 - 30), rng.uniform(Y0 + 60, Y1 - 30)
            if ok(x, y) and all(math.dist((x, y), p) > 44 for p in placed + LABELS):
                placed.append((x, y)); out.append((x, y))
        return out

    groups = {  # name: (count, region, relevant?)
        "TP": (3, lambda x, y: inside_rel(x, y) and inside_ret(x, y) and math.dist((x, y), (RET[0], RET[1])) < RET[2] - 25 and ((x - REL[0]) / (REL[2] - 25)) ** 2 + ((y - REL[1]) / (REL[3] - 25)) ** 2 <= 1, True),
        "FP": (2, lambda x, y: inside_ret(x, y) and not inside_rel(x, y) and math.dist((x, y), (RET[0], RET[1])) < RET[2] - 25 and ((x - REL[0]) / (REL[2] + 25)) ** 2 + ((y - REL[1]) / (REL[3] + 25)) ** 2 > 1, False),
        "FN": (3, lambda x, y: inside_rel(x, y) and not inside_ret(x, y) and ((x - REL[0]) / (REL[2] - 25)) ** 2 + ((y - REL[1]) / (REL[3] - 25)) ** 2 <= 1 and math.dist((x, y), (RET[0], RET[1])) > RET[2] + 25, True),
        "TN": (16, lambda x, y: ((x - REL[0]) / (REL[2] + 25)) ** 2 + ((y - REL[1]) / (REL[3] + 25)) ** 2 > 1 and math.dist((x, y), (RET[0], RET[1])) > RET[2] + 25, False),
    }
    for name, (n, ok, rel) in groups.items():
        for x, y in place(n, ok):
            dot(b, x, y, rel, name in ("TP", "FP"))
    # region labels
    text(b, 465, 395, "TP", 22, FG, "middle", bold=True)
    text(b, 690, 395, "FP", 22, FG, "middle", bold=True)
    text(b, 210, 395, "FN", 22, FG, "middle", bold=True)
    text(b, 120, 690, "TN", 22, FG, "middle", bold=True)

    # legend + formulas
    LX = 900
    rows = [("TP", "true positives: relevant, and retrieved", "3"),
            ("FP", "false positives: retrieved, but not relevant (noise)", "2"),
            ("FN", "false negatives: relevant, but missed", "3"),
            ("TN", "true negatives: not relevant, not retrieved", "16")]
    for i, (k, d, n) in enumerate(rows):
        y = 110 + 38 * i
        text(b, LX, y, k, 22, FG, bold=True)
        text(b, LX + 55, y, d, 20, FG)
        text(b, W - 40, y, n, 22, FG, "end", bold=True)
    b.append(f'<circle cx="{LX + 10}" cy="{290}" r="11" fill="{GREEN}" stroke="{GREEN}" stroke-width="3"/>')
    text(b, LX + 32, 297, "relevant item", 20, FG)
    b.append(f'<circle cx="{LX + 230}" cy="{290}" r="11" fill="#fff" stroke="{LIGHT}" stroke-width="3"/>')
    text(b, LX + 252, 297, "irrelevant item", 20, FG)

    def card(y, title, question, num, den, value, color, note):
        b.append(f'<rect x="{LX}" y="{y}" width="{W - 40 - LX}" height="190" rx="12" fill="{color}" fill-opacity="0.07" stroke="{color}" stroke-width="2"/>')
        text(b, LX + 20, y + 36, title, 26, color, bold=True)
        text(b, LX + 20, y + 68, question, 20, FG, italic=True)
        text(b, LX + 20, y + 122, f"{title.split()[0]} =", 22, FG)
        fraction(b, LX + 260, y + 118, num, den, FG, 22)
        text(b, LX + 370, y + 124, f"= {value}", 24, color, bold=True)
        text(b, LX + 20, y + 170, note, 18, DIM, italic=True)

    card(330, "Precision", "of what I retrieved, how much is relevant?", "TP", "TP + FP", "3 / 5 = 0.6", BLUE,
         "low precision ⇒ noise in the context (cost, distraction)")
    card(540, "Recall", "of what is relevant, how much did I retrieve?", "TP", "TP + FN", "3 / 6 = 0.5", GREEN,
         "low recall ⇒ missing facts (the LLM cannot answer)")
    (OUT / "precision-recall-sets.svg").write_text(svg(W, H, b))


# ---------------------------------------------------------------- 2. ranked list, @k
def at_k():
    W, H = 1700, 640
    b = []
    RELEVANT = {1, 3, 6}          # ranks of relevant items in the top 10
    TOTAL = 4                     # relevant items in the whole store (one is ranked beyond 10)
    X0, STEP, Y = 200, 98, 140
    text(b, 40, Y + 8, "ranking:", 22, FG, bold=True)
    for r in range(1, 11):
        x = X0 + (r - 1) * STEP
        rel = r in RELEVANT
        b.append(f'<rect x="{x - 43}" y="{Y - 40}" width="86" height="80" rx="10" fill="{GREEN if rel else "#fff"}" fill-opacity="{0.15 if rel else 1}" stroke="{GREEN if rel else LIGHT}" stroke-width="3"/>')
        text(b, x, Y - 8, f"#{r}", 22, FG, "middle", bold=True)
        text(b, x, Y + 24, "relevant" if rel else "—", 16, GREEN if rel else DIM, "middle", bold=rel)
    text(b, X0 + 10 * STEP - 40, Y + 8, "…", 30, DIM)
    text(b, X0 + 10 * STEP + 10, Y - 12, "4 relevant items in the store:", 19, DIM, italic=True)
    text(b, X0 + 10 * STEP + 10, Y + 16, "3 in the top 10, the 4th ranked lower", 19, DIM, italic=True)
    VX = X0 + 10 * STEP + 10

    ks = [1, 3, 5, 10]
    for i, k in enumerate(ks):
        y = 250 + 62 * i
        x_end = X0 + (k - 1) * STEP + 43
        b.append(f'<path d="M {X0 - 43} {y - 26} v 10 H {x_end} v -10" fill="none" stroke="{FG}" stroke-width="2.5"/>')
        tp = len([r for r in RELEVANT if r <= k])
        text(b, 40, y - 4, f"k = {k}", 22, FG, bold=True)
        text(b, VX, y - 6, f"P@{k} = {tp}/{k} = {round(tp / k, 2):g}", 21, BLUE, bold=True)
        text(b, VX + 250, y - 6, f"R@{k} = {tp}/{TOTAL} = {round(tp / TOTAL, 2):g}", 21, GREEN, bold=True)

    text(b, 40, 530, "As k grows:", 22, FG, bold=True)
    text(b, 180, 530, f'<tspan fill="{GREEN}" font-weight="bold">recall@k</tspan> can only grow (up to 1: retrieve everything!), while '
                      f'<tspan fill="{BLUE}" font-weight="bold">precision@k</tspan> tends to drop (more noise)', 22)
    text(b, 40, 575, "Hence the two are reported together, for a fixed k (e.g. the k of the RAG pipeline);", 22)
    text(b, 40, 610, "recall@k matters most for RAG (a missed chunk cannot be used), as long as k chunks fit in the context", 22, DIM, italic=True)
    (OUT / "precision-recall-at-k.svg").write_text(svg(W, H, b))


sets()
at_k()
