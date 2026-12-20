"""Generate the island-matrix short's figures (inner SVG only, no braces).

    python3 -I scripts/patterns/island-matrix/figures.py src/components/shorts/figures/island-matrix

The traces come from the tested module island.py. The walk timings come from the narration's
word timings (public/shorts/island-matrix/audio/manifest.json) when it exists.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from island import dfs_order, bfs_rings, scan_trace, local_rule_starts  # noqa: E402

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

GRID = [
    [1, 1, 0, 0, 0, 1],
    [1, 1, 1, 0, 1, 1],
    [0, 0, 1, 0, 0, 0],
    [1, 0, 0, 1, 1, 0],
    [1, 1, 0, 0, 1, 0],
]
ROWS, COLS = len(GRID), len(GRID[0])
S, PITCH = 38, 44  # cell size and distance between cell starts

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "island-matrix", "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None
missing = []

def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def at(card, phrase, occ=1, default=1.0, end=False):
    """Start time (or end time) of a phrase in a card's narration. Card 1 is the cover."""
    if not MAN:
        missing.append(phrase)
        return default
    c = MAN["cards"][card - 1]
    toks = [_norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    p = [_norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (card, phrase, hits)
    i = hits[occ - 1]
    return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]

# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'

def pos(r, c, x0, y0, pitch=PITCH):
    return x0 + c * pitch, y0 + r * pitch

def grid_cells(x0, y0, grid=GRID, s=S, pitch=PITCH, digits=False, fs=16):
    out = []
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            x, y = pos(r, c, x0, y0, pitch)
            fill = LW if v == 1 else MID
            out.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="6" fill="{fill}"/>')
            if digits:
                out.append(f'<text x="{x + s / 2:g}" y="{y + s / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{G if v == 1 else MUT}">{v}</text>')
    return "\n".join(out)

def mark(r, c, label, x0, y0, s=S, pitch=PITCH, fill=LIME, ink=G, fs=16, cls="pop", d=0.0):
    x, y = pos(r, c, x0, y0, pitch)
    body = (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="6" fill="{fill}"/>'
            f'<text x="{x + s / 2:g}" y="{y + s / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label))}</text>')
    return g(cls, d, body) if cls else body

def ring_rect(r, c, x0, y0, color=LW, s=S, pitch=PITCH, w=3):
    x, y = pos(r, c, x0, y0, pitch)
    return f'<rect x="{x - 4}" y="{y - 4}" width="{s + 8}" height="{s + 8}" rx="9" fill="none" stroke="{color}" stroke-width="{w}"/>'

def ring_at(r, c, x0, y0, t_in, t_out=None, color=LW):
    el = g("fade", t_in, ring_rect(r, c, x0, y0, color))
    return g("out", t_out, el) if t_out is not None else el

def walk(inner, hops):
    """hops: (delay, dx, dy) in time order; each is the offset before that hop."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px;--dy:{dy}px">{out}</g>'
    return out

def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", code=False):
    parts = []
    k_cls = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="{k_cls}" style="--d:{t:.2f}s" x="{x}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = g("out", times[k + 1] - 0.32, el)  # gone (0.3s) before the next value fades in
        parts.append(el)
    return "\n".join(parts)

def status_panel(y, texts, times, final_fill=LIME, d0=0.2):
    return (f'<rect class="fade" style="--d:{d0:.2f}s" x="30" y="{y}" width="300" height="44" rx="12" fill="{P}"/>\n'
            + swap_text(180, y + 28, texts, times, fs=15, final_fill=final_fill))

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (44 + (len(lines) - 1) * lh + 14)
    hl_d = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl_d:.2f}s" x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        if not parts:
            continue
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

figs = {}
K, W = LIME, LW
ISLANDS, SKIPPED = scan_trace(GRID)
ORDERS = [order for _, order in ISLANDS]

# ---------- Cover: the grid with its islands marked ----------
cov = [grid_cells(51, 22)]
for k, order in enumerate(ORDERS):
    for j, (r, c) in enumerate(order):
        cov.append(mark(r, c, k + 1, 51, 22, d=0.3 + 0.5 * k + 0.08 * j))
cov.append(caption("Flood each island once. Count the floods.", 2.6, y=272))
figs["Cover"] = "\n".join(cov)

# ---------- Card 2: the question ----------
C2 = 2
X2, Y2 = 51, 30
q = [txt(180, 18, "1 is land, 0 is water", 13, MUT, cls="fade", d=0.2)]
for r in range(ROWS):
    q.append(g("up", 0.3 + 0.12 * r, grid_cells(X2, Y2 + r * PITCH, [GRID[r]], digits=True)))
cx_, cy_ = X2 + 3 * PITCH - 3, Y2 + 3 * PITCH - 3
t_corner = at(C2, "corner", default=6.5)
q.append(g("pop", t_corner, f'<circle cx="{cx_}" cy="{cy_}" r="11" fill="{CORAL}"/>'
           f'<text x="{cx_}" y="{cy_ + 5}" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">✗</text>'))
q.append(txt(180, 266, "a corner touch is not a link", 13, MUT, cls="fade", d=t_corner + 0.2))
q.append(caption("How many islands?", at(C2, "How many", default=8.5), y=290))
figs["TheQuestion"] = "\n".join(q)

# ---------- Card 3: the local rule miscounts ----------
C3 = 3
X3, Y3 = 51, 36
starts = local_rule_starts(GRID)
assert starts == [(0, 0), (0, 5), (1, 4), (3, 0), (3, 3)]
lr = [txt(180, 20, "new if the cells above and left are water", 13, MUT, cls="fade", d=0.2), grid_cells(X3, Y3)]
t_call, t_five = at(C3, "Call", default=2.0), at(C3, "five", default=6.5)
step = (t_five - t_call) / (len(starts) - 1)
for k, (r, c) in enumerate(starts):
    d = t_call + step * k
    lr.append(g("pop", d, ring_rect(r, c, X3, Y3, LIME) + mark(r, c, k + 1, X3, Y3, fill=LW, cls="")))
t_two = at(C3, "two", default=7.5)
for (r, c) in [(0, 5), (1, 4)]:
    lr.append(g("pop", t_two, ring_rect(r, c, X3, Y3, CORAL)))
t_join = at(C3, "joins", default=9.0)
lr.append(mark(1, 5, "", X3, Y3, d=t_join))
lr.append(txt(pos(1, 5, X3, Y3)[0] + S / 2, Y3 + 2 * PITCH + 14, "joins", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_join + 0.2))
lr.append(caption("Two starts, one island.", t_join + 0.5, y=280, color=CORAL))
figs["LocalRule"] = "\n".join(lr)

# ---------- Card 4: the grid as a graph ----------
C4 = 4
X4, Y4 = 51, 24
t_dot = at(C4, "Picture", default=2.0)
t_link = at(C4, "Link", default=4.0)
t_group = at(C4, "group", default=7.0)
t_find = at(C4, "how", default=9.0)
gg = [g("gone", t_dot, grid_cells(X4, Y4))]
land = [(r, c) for r in range(ROWS) for c in range(COLS) if GRID[r][c] == 1]
ctr = lambda r, c: (X4 + c * PITCH + S / 2, Y4 + r * PITCH + S / 2)
edges = [((r, c), (r + dr, c + dc)) for r, c in land for dr, dc in ((0, 1), (1, 0))
         if r + dr < ROWS and c + dc < COLS and GRID[r + dr][c + dc] == 1]
for k, (p1, p2) in enumerate(edges):
    (x1, y1), (x2, y2) = ctr(*p1), ctr(*p2)
    gg.append(f'<path class="draw" style="--d:{t_link + 0.12 * k:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{LW}" stroke-width="4" stroke-linecap="round"/>')
for k, (r, c) in enumerate(land):
    x, y = ctr(r, c)
    gg.append(f'<circle class="pop" style="--d:{t_dot + 0.5 + 0.05 * k:.2f}s" cx="{x:g}" cy="{y:g}" r="10" fill="{LW}"/>')
for k, order in enumerate(ORDERS):
    body = "".join(f'<circle cx="{ctr(r, c)[0]:g}" cy="{ctr(r, c)[1]:g}" r="10" fill="{LIME}"/>' for r, c in order)
    for (p1, p2) in edges:
        if p1 in order:
            (x1, y1), (x2, y2) = ctr(*p1), ctr(*p2)
            body += f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" stroke="{LIME}" stroke-width="4" stroke-linecap="round"/>'
    gg.append(g("fade", t_group + 0.35 * k, body))
gg.append(caption("Find a whole group from one dot?", t_find, y=272))
figs["GridGraph"] = "\n".join(gg)

# ---------- Card 6: flood one island, depth first ----------
C6 = 6
X6, Y6 = 51, 8
order = dfs_order(GRID, 0, 0)
assert order == [(0, 0), (1, 0), (1, 1), (0, 1), (1, 2), (2, 2)]
t_mark, t_step = at(C6, "Mark", default=2.2), at(C6, "Step", default=4.0)
t_repeat = at(C6, "repeat", default=5.2)
t_dead, t_back = at(C6, "dead", default=6.4), at(C6, "back", default=7.0)
t_another = at(C6, "another", default=7.8)
t_this = at(C6, "This", default=9.0)
t_whole = at(C6, "whole", 2, default=10.0)
mark_t = [t_mark, t_step + 0.3, t_repeat, t_repeat + 0.7, t_another, t_another + 0.8]
ring_path = [(0, 0), (1, 0), (1, 1), (0, 1), (1, 1), (1, 2), (2, 2)]
ring_t = [t_mark - 0.1, mark_t[1] - 0.1, mark_t[2] - 0.1, mark_t[3] - 0.1, t_back, mark_t[4] - 0.1, mark_t[5] - 0.1]
fo = [grid_cells(X6, Y6)]
for k, (r, c) in enumerate(order):
    fo.append(mark(r, c, k + 1, X6, Y6, d=mark_t[k]))
for k, (r, c) in enumerate(ring_path):
    t_out = ring_t[k + 1] - 0.02 if k + 1 < len(ring_path) else t_whole
    fo.append(ring_at(r, c, X6, Y6, ring_t[k], t_out))
fo.append(status_panel(230, ["mark where you stand", "go to a land neighbour with no mark", "dead end: back up",
                             "try another neighbour", "whole island marked ✓"],
                       [t_mark, t_step, t_dead, t_another, t_whole]))
fo.append(txt(180, 290, "numbers show the order of the marks", 13, MUT, cls="fade", d=t_this))
figs["FloodOne"] = "\n".join(fo)

# ---------- Card 7: marks stop double counting ----------
C7 = 7
X7, Y7 = 51, 12
t_backto = at(C7, "Back", default=2.0)
t_flooding = at(C7, "Flooding", default=4.0)
t_all = at(C7, "all", default=5.0)
t_later = at(C7, "Later", default=7.0)
t_finds = at(C7, "finds", default=8.4)
t_skips = at(C7, "skips", default=9.2)
ms = [grid_cells(X7, Y7)]
ms += [mark(r, c, 1, X7, Y7, cls="") for r, c in ORDERS[0]]
for (r, c) in [(0, 5), (1, 4)]:
    ms.append(g("out", t_flooding if (r, c) == (0, 5) else t_skips, g("pop", t_backto, ring_rect(r, c, X7, Y7, CORAL))))
b_order = ORDERS[1]
assert b_order == [(0, 5), (1, 5), (1, 4)]
bt = [t_flooding + 0.3, t_all, t_all + 0.45]
for k, (r, c) in enumerate(b_order):
    ms.append(mark(r, c, 2, X7, Y7, d=bt[k]))
ms.append(ring_at(0, 5, X7, Y7, t_flooding, t_later))
ms.append(ring_at(1, 4, X7, Y7, t_later + 0.05))
ms.append(status_panel(234, ["the quick check saw two starts", "new land: flood it", "the scan moves on", "marked already: skip ✓"],
                       [t_backto, t_flooding, t_later, t_finds]))
figs["MarksSkip"] = "\n".join(ms)

# ---------- Card 8: the walk ----------
C8 = 8
X8, Y8 = 16, 30
t_visit = at(C8, "Visit", default=2.0)
t_flood = at(C8, "flood", 2, default=4.0)
t_n = [at(C8, "one", default=6.0), at(C8, "two", default=7.2), at(C8, "three", default=8.6), at(C8, "four", default=10.0)]
t_hop = [None, at(C8, "Top right", default=6.8), at(C8, "Bottom", default=7.8), at(C8, "last", default=9.4)]
t_fl = [t_flood, t_hop[1] + 0.45, t_hop[2] + 0.45, t_hop[3] + 0.45]  # flood once the ring has landed (move is 0.45s)
MSTEP = [0.2, 0.15, 0.15, 0.15]  # seconds between marks
t_cnt = [max(t_n[k], t_fl[k] + MSTEP[k] * (len(ORDERS[k]) - 1) + 0.4) for k in range(4)]  # count after the flood ends
wk = [grid_cells(X8, Y8)]
# reading-order arrows on the left while "reading order" is said
t_reading = at(C8, "reading", default=3.0)
wk.append(g("fade", t_reading, f'<path d="M{X8 + 6} {Y8 - 12} H{X8 + 6 * PITCH - 12}" stroke="{MUT}" stroke-width="2" fill="none" stroke-linecap="round"/>'
          f'<path d="M{X8 + 6 * PITCH - 18} {Y8 - 17} l6 5 l-6 5" stroke="{MUT}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'))
for k, order in enumerate(ORDERS):
    for j, (r, c) in enumerate(order):
        wk.append(mark(r, c, k + 1, X8, Y8, d=t_fl[k] + MSTEP[k] * j))
starts8 = [s for s, _ in ISLANDS]
assert starts8 == [(0, 0), (0, 5), (3, 0), (3, 3)]
hops = []
for k in range(1, 4):
    (r0, c0), (r1, c1) = starts8[k - 1], starts8[k]
    hops.append((t_hop[k], (c0 - c1) * PITCH, (r0 - r1) * PITCH))
r3, c3 = starts8[-1]
wk.append(g("out", t_cnt[3] + 1.0, g("fade", t_visit, walk(ring_rect(r3, c3, X8, Y8, LW), hops))))
# counter
wk.append(f'<g class="fade" style="--d:{t_visit:.2f}s"><rect x="290" y="30" width="62" height="96" rx="12" fill="{P}"/>'
          f'<text x="321" y="56" text-anchor="middle" font-size="13" fill="{MUT}">islands</text></g>')
wk.append(swap_text(321, 106, ["0", "1", "2", "3", "4"], [t_visit] + t_cnt, fs=36, fill=LW, final_fill=LIME, code=True))
wk.append(caption("Four floods, four islands.", t_cnt[3] + 0.6, y=284))
figs["Walk"] = "\n".join(wk)

# ---------- Card 9: the cost, to scale ----------
C9 = 9
t_scan = at(C9, "scan", default=2.0)
t_each = at(C9, "Each", 3, default=3.5)
t_mill = at(C9, "five million", default=5.5)
t_grows = at(C9, "grows", default=8.0)
unit = 328 / 5
def bar(y, label, value, n, color, d):
    return "\n".join([
        txt(16, y, label, 13, MUT, anchor="start", cls="fade", d=d),
        txt(344, y, value, 14, color, anchor="end", extra=' font-weight="600"', cls="fade", d=d),
        f'<rect class="grow" style="--d:{d + 0.1:.2f}s" x="16" y="{y + 8}" width="{unit * n:g}" height="24" rx="5" fill="{color}"/>',
    ])
figs["Cost"] = "\n".join([
    txt(180, 26, "a grid of 1,000 × 1,000 cells", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2),
    bar(64, "scan: each cell once", "1,000,000", 1, MUT, t_scan),
    bar(126, "neighbour checks, at most", "4,000,000", 4, LW, t_each),
    bar(188, "all steps, at most", "5,000,000", 5, LIME, t_mill),
    txt(180, 250, "bars drawn to scale", 13, MUT, cls="fade", d=t_mill + 0.5),
    caption("Linear: it grows with the cells.", t_grows, y=282),
])

# ---------- Code cards (must match island.py line for line) ----------
CODE_FLOOD = [
    (0, [("def ", K), ("is_land(grid, r, c):", W)]),
    (1, [("if not ", K), ("0 <= r < len(grid):", W)]),
    (2, [("return ", K), ("False", W)]),
    (1, [("if not ", K), ("0 <= c < len(grid[0]):", W)]),
    (2, [("return ", K), ("False", W)]),
    (1, [("return ", K), ("grid[r][c] == 1", W)]),
    (0, []),
    (0, [("def ", K), ("flood(grid, r, c):", W)]),
    (1, [("if not ", K), ("is_land(grid, r, c):", W)]),
    (2, [("return", K)]),
    (1, [("grid[r][c] = 2", LIME)]),
    (1, [("for ", K), ("nr, nc ", W), ("in ", K), ("neighbours(r, c):", W)]),
    (2, [("flood(grid, nr, nc)", LIME)]),
]
figs["CodeFlood"] = code_window(CODE_FLOOD, y0=8, lh=19, hl=(10, 12), hl_d=at(10, "marks", 2, default=6.0))

CODE_COUNT = [
    (0, [("def ", K), ("count_islands(grid):", W)]),
    (1, [("count = 0", W)]),
    (1, [("for ", K), ("r ", W), ("in ", K), ("range(len(grid)):", W)]),
    (2, [("for ", K), ("c ", W), ("in ", K), ("range(len(grid[0])):", W)]),
    (3, [("if ", K), ("grid[r][c] == 1:", W)]),
    (4, [("flood(grid, r, c)", LIME)]),
    (4, [("count += 1", LIME)]),
    (1, [("return ", K), ("count", W)]),
]
figs["CodeCount"] = (code_window(CODE_COUNT, y0=30, lh=22, hl=(5, 6), hl_d=at(11, "call", default=4.0))
                     + "\n" + caption("One flood, one island.", at(11, "Flood", 3, default=6.0), y=272, color=MUT))

CODE_QUEUE = [
    (0, [("def ", K), ("flood_bfs(grid, r, c):", W)]),
    (1, [("queue = deque([(r, c)])", W)]),
    (1, [("grid[r][c] = 2", W)]),
    (1, [("while ", K), ("queue:", W)]),
    (2, [("r, c = queue.popleft()", W)]),
    (2, [("for ", K), ("nr, nc ", W), ("in ", K), ("neighbours(r, c):", W)]),
    (3, [("if ", K), ("is_land(grid, nr, nc):", W)]),
    (4, [("grid[nr][nc] = 2", LIME)]),
    (4, [("queue.append((nr, nc))", LIME)]),
]
figs["CodeQueue"] = (code_window(CODE_QUEUE, y0=16, lh=22, hl=(7, 8), hl_d=at(13, "Mark", 3, default=6.0))
                     + "\n" + caption("Marked on entry: no cell joins twice.", at(13, "Marking", default=11.0), y=278, color=MUT))

# ---------- Card 12: depth first versus breadth first on a 4 by 4 block ----------
C12 = 12
BLOCK = [[1] * 4 for _ in range(4)]
s12, p12 = 30, 34
XL, XR, Y12 = 24, 204, 50
d_order = dfs_order(BLOCK, 0, 0)
b_order, b_ring = bfs_rings(BLOCK, 0, 0)
t_depth = at(C12, "Depth", default=2.0)
t_breadth = at(C12, "Breadth", default=4.6)
t_rings = at(C12, "rings", 2, default=9.0)
rg = [txt(90, 36, "depth first", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2),
      txt(270, 36, "breadth first", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2),
      grid_cells(XL, Y12, BLOCK, s12, p12), grid_cells(XR, Y12, BLOCK, s12, p12)]
dt = min(0.2, max(0.1, (t_breadth - 0.3 - t_depth) / len(d_order)))
for k, (r, c) in enumerate(d_order):
    rg.append(mark(r, c, k + 1, XL, Y12, s12, p12, fs=13, d=t_depth + dt * k))
max_ring = max(b_ring.values())
rt = (t_rings - (t_breadth + 0.4)) / max_ring
for (r, c) in b_order:
    rg.append(mark(r, c, b_ring[(r, c)], XR, Y12, s12, p12, fs=13, d=t_breadth + 0.4 + rt * b_ring[(r, c)]))
rg += [txt(90, 206, "one long path", 13, MUT, cls="fade", d=t_depth + dt * len(d_order)),
       txt(270, 206, "rings, nearest first", 13, MUT, cls="fade", d=t_rings),
       txt(90, 226, "numbers: mark order", 13, MUT, cls="fade", d=t_depth + dt * len(d_order)),
       txt(270, 226, "numbers: distance", 13, MUT, cls="fade", d=t_rings),
       caption("Same island, two orders.", t_rings + 0.6, y=272)]
figs["Rings"] = "\n".join(rg)

# ---------- Card 14: where it shows up ----------
C14 = 14
def panel(y, title, sub, body, d):
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="86" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 36}" font-size="15" font-weight="600" fill="{LIME}">{esc(title)}</text>'
            f'<text x="22" y="{y + 58}" font-size="13" fill="{MUT}">{esc(sub)}</text>' + body + '</g>')

def mini(x0, y0, grid, s=16, p=19, colors=None):
    out = []
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            out.append(f'<rect x="{x0 + c * p}" y="{y0 + r * p}" width="{s}" height="{s}" rx="3" fill="{colors[v]}"/>')
    return "".join(out)

t_big = at(C14, "biggest", default=1.5)
t_paint = at(C14, "paint", default=5.0)
t_mine = at(C14, "Minesweeper", default=8.5)
sizes = [len(o) for o in ORDERS]
assert sizes == [6, 3, 3, 3]
chips = "".join(f'<g class="pop" style="--d:{t_big + 0.5 + 0.2 * k:.2f}s"><rect x="{214 + k * 34}" y="{8 + 22}" width="28" height="28" rx="6" fill="{LIME if k == 0 else LW}"/>'
                f'<text x="{228 + k * 34}" y="{8 + 22 + 19}" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">{n}</text></g>' for k, n in enumerate(sizes))
chips += txt(282, 8 + 78, "largest: 6", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_big + 1.4)
# paint bucket: one connected light area turns lime, ring by ring; the other light area stays
PB = [[1, 1, 0, 1, 1, 1],
      [0, 1, 0, 0, 0, 0],
      [0, 1, 1, 1, 0, 1]]
pb_order, pb_ring = bfs_rings(PB, 1, 1)
pb = mini(226, 100 + 14, PB, colors={0: MID, 1: LW})
pb += "".join(f'<rect class="pop" style="--d:{t_paint + 0.5 + 0.25 * pb_ring[(r, c)]:.2f}s" x="{226 + c * 19}" y="{114 + r * 19}" width="16" height="16" rx="3" fill="{LIME}"/>' for r, c in pb_order)
# minesweeper: covered squares open from the tapped square outwards
MS = [[1, 1, 1, 0, 0, 0],
      [1, 1, 1, 1, 0, 0],
      [1, 1, 1, 1, 1, 0]]
ms_order, ms_ring = bfs_rings(MS, 0, 0)
mw = mini(226, 192 + 14, MS, colors={0: LW, 1: LW})
mw += "".join(f'<rect class="fade" style="--d:{t_mine + 0.5 + 0.2 * ms_ring[(r, c)]:.2f}s" x="{226 + c * 19}" y="{206 + r * 19}" width="16" height="16" rx="3" fill="{G}"/>' for r, c in ms_order)
mw += f'<circle class="pop" style="--d:{t_mine + 0.3:.2f}s" cx="{226 + 8}" cy="{206 + 8}" r="4" fill="{LIME}"/>'
figs["Variants"] = "\n".join([
    panel(8, "Biggest island", "count cells in each flood", chips, t_big - 0.4),
    panel(100, "Paint bucket", "refill one connected area", pb, t_paint - 0.4),
    panel(192, "Minesweeper", "clear the open area at once", mw, t_mine - 0.4),
])

# ---------- Card 15: spot it ----------
C15 = 15
items = ["A grid or matrix", "Cells that touch form groups", "Count, measure or fill regions"]
t_look = at(C15, "Look", default=2.0)
t_ask = at(C15, "ask", 2, default=5.0)
sp = []
for k, it in enumerate(items):
    y = 10 + k * 50
    sp.append(f'<g class="up" style="--d:{t_look + 0.6 * k:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:{t_ask:.2f}s"><rect x="8" y="172" width="344" height="92" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="198" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="224" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">Which cells can I reach from here?</text>'
          f'<text x="180" y="250" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">Have I been here before?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
