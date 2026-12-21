"""Generate the union-find short's figures (inner SVG only, no braces).

    python3 -I scripts/patterns/union-find/figures.py src/components/shorts/figures/union-find

Every tree state comes from the tested module union_find.py (union_trace, compress_trace, ...).
Walk timings come from the narration's word timings (public/shorts/union-find/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from union_find import (N, CABLES, EXTRA_N, EXTRA_CABLES, CHAIN_N, CHAIN_UNIONS, union_trace,  # noqa: E402
                        compress_trace, careless_chain, by_size_star, union_careless, union,
                        path_to_root, count_networks, extra_cable)

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "union-find", "audio", "manifest.json")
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


def bold(x, y, s, fs=15, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def caption(text, d, y=286, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def staged(states, times, gap=0.32):
    """states[k] (SVG strings) shows from times[k] (None: from the start); each is gone before the next fades in."""
    out = []
    for k, (s, t) in enumerate(zip(states, times)):
        el = g("fade", t, s) if t is not None else s
        if k < len(states) - 1:
            el = g("out", times[k + 1] - gap, el)
        out.append(el)
    return "\n".join(out)


def swap_text(x, y, values, times, fs=15, fill=LW, anchor="middle", final_fill=None, code=False):
    els = []
    for k, v in enumerate(values):
        f = final_fill if (final_fill and k == len(values) - 1) else fill
        c = ' class="code"' if code else ""
        els.append(f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>')
    return staged(els, times)


def code_window(lines, y0=6, h=None, fs=13, lh=19, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent levels, [(text, color), ...])."""
    h = h or (44 + (len(lines) - 1) * lh + 14)
    assert y0 + h <= 294, ("code window too tall", y0 + h)
    hl_d = hl_d if hl_d is not None else d0 + 0.1 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        x = 22 + 16 * ind
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl_d:.2f}s" x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        width = x + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{x:g}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- nodes and pointers ----------
def node(x, y, v, state="on", r=15, fs=15):
    fill, ink, stroke = {"on": (LW, G, LW), "root": (LIME, G, LIME), "bad": (CORAL, INK, CORAL),
                         "off": (MID, MUT, MID)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')


def ring(x, y, r=15, color=LIME):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r + 5}" fill="none" stroke="{color}" stroke-width="2.5"/>'


def pointer(p1, p2, r=15, color=LW, width=2.2, cls="", d=None):
    """Arrow from child centre p1 to parent centre p2."""
    (x1, y1), (x2, y2) = p1, p2
    dx, dy = x2 - x1, y2 - y1
    L = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / L, dy / L
    sx, sy = x1 + ux * (r + 2), y1 + uy * (r + 2)
    ex, ey = x2 - ux * (r + 3), y2 - uy * (r + 3)
    hx, hy = ex - ux * 8, ey - uy * 8
    px, py = -uy * 4.5, ux * 4.5
    head = f'M{ex:.1f} {ey:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z'
    line = f'M{sx:.1f} {sy:.1f} L{hx:.1f} {hy:.1f}'
    if cls == "draw":
        return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{line}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
                f'<path class="fade" style="--d:{d + 0.4:.2f}s" d="{head}" fill="{color}"/>')
    body = (f'<path d="{line}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<path d="{head}" fill="{color}"/>')
    return g(cls, d, body) if cls else body


def cable(p1, p2, color=LW, width=3, cls="", d=None, dash=False):
    da = ' stroke-dasharray="5 4"' if dash else ""
    pl = ' pathLength="1"' if cls == "draw" else ""
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<path{a}{pl} d="M{p1[0]:g} {p1[1]:g} L{p2[0]:g} {p2[1]:g}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}/>'


# ---------- tree layout: each tree fills the slots of its members, leaves share the width ----------
class Geo:
    def __init__(self, n, sw, ys, r=15, fs=15, cell_y=198, cell_h=30, cell_w=None, idx_y=None, head_y=None):
        self.n, self.sw, self.ys, self.r, self.fs = n, sw, ys, r, fs
        self.cell_y, self.cell_h = cell_y, cell_h
        self.cell_w = cell_w or sw - 6
        self.idx_y = idx_y if idx_y is not None else cell_y - 6
        self.head_y = head_y

    def sx(self, i):
        return 180 + (i - (self.n - 1) / 2) * self.sw

    def layout(self, parent):
        n = self.n
        kids = {v: sorted(c for c in range(n) if parent[c] == v and c != v) for v in range(n)}
        pos = {}
        for rt in [v for v in range(n) if parent[v] == v]:
            members = []

            def collect(v, depth):
                members.append(v)
                for c in kids[v]:
                    collect(c, depth + 1)
            collect(rt, 0)
            lo, hi = min(members), max(members)
            assert hi - lo + 1 == len(members), ("tree members must be neighbours", members)
            left = self.sx(lo) - self.sw / 2
            width = (hi - lo + 1) * self.sw
            leaves = []

            def order(v):
                if not kids[v]:
                    leaves.append(v)
                for c in kids[v]:
                    order(c)
            order(rt)

            def place(v, depth):
                if not kids[v]:
                    x = left + width * (leaves.index(v) + 0.5) / len(leaves)
                else:
                    xs = [place(c, depth + 1) for c in kids[v]]
                    x = sum(xs) / len(xs)
                assert depth < len(self.ys), ("tree too deep", depth)
                pos[v] = (round(x, 1), self.ys[depth])
                return x
            place(rt, 0)
        return pos


def scene(geo, states, rings=(), lime_arrows=(), sizes=None, cells=True, cell_d=None, node_d=None, roots_lime=True, pos_fn=None):
    """Draw a forest that changes over time.
    states: [(t, parent)], t is when nodes move to the new layout (None for the first).
    rings: [(v, t_in, t_out)] highlight rings that travel with their node.
    lime_arrows: [(child, state index, t_in, t_out)] the pointer, drawn lime, for a climb.
    sizes: [list per state] or None; shows each root's size beside it."""
    lays = [(pos_fn or geo.layout)(p) for _, p in states]
    ts = [t for t, _ in states]
    n, r = geo.n, geo.r
    out_arrows, out_nodes, out_cells = [], [], []
    # pointers: one run per (child, parent, geometry)
    runs = {}
    for k, (_, p) in enumerate(states):
        for c in range(n):
            if p[c] != c:
                key = (c, p[c], lays[k][c], lays[k][p[c]])
                runs.setdefault(key, []).append(k)
    for key, ks in runs.items():
        c, pc, a, b = key
        # split into consecutive runs
        segs, cur = [], [ks[0]]
        for k in ks[1:]:
            if k == cur[-1] + 1:
                cur.append(k)
            else:
                segs.append(cur); cur = [k]
        segs.append(cur)
        for seg in segs:
            k0, k1 = seg[0], seg[-1] + 1
            el = pointer(a, b, r) if k0 == 0 else pointer(a, b, r, cls="draw", d=ts[k0] + 0.45)
            if k1 < len(states) and k0 > 0:
                assert (ts[k1] - 0.3) - (ts[k0] + 0.45) >= 0.75, ("pointer flashes too briefly", c, pc, ts[k0], ts[k1])
            if k1 < len(states):
                el = g("out", ts[k1] - 0.3, el)
            out_arrows.append(el)
    for c, k, t_in, t_out in lime_arrows:
        p = states[k][1]
        el = g("fade", t_in, pointer(lays[k][c], lays[k][p[c]], r, LIME, 3.2))
        out_arrows.append(g("out", t_out, el))
    # nodes
    for v in range(n):
        fx, fy = lays[-1][v]
        body = node(fx, fy, v, "on", r, geo.fs)
        if roots_lime:
            is_root = [states[k][1][v] == v for k in range(len(states))]
            if is_root[0]:
                lime = node(fx, fy, v, "root", r, geo.fs)
                if not all(is_root):
                    k_end = is_root.index(False)
                    assert all(not x for x in is_root[k_end:])
                    lime = g("out", ts[k_end] - 0.05, lime)
                body += lime
        for vv, t_in, t_out in rings:
            if vv == v:
                el = g("fade", t_in, ring(fx, fy, r))
                body += g("out", t_out, el) if t_out is not None else el
        if sizes is not None:
            vals, tms = [], []
            for k in range(len(states)):
                s = str(sizes[k][v]) if states[k][1][v] == v else ""
                if not vals or s != vals[-1]:
                    vals.append(s); tms.append(None if k == 0 else ts[k] + 0.5)
            els = [(f'<text x="{fx + r + 4:g}" y="{fy - r + 4:g}" font-size="13" font-weight="600" fill="{LIME}">{s}</text>' if s else "")
                   for s in vals]
            body += staged(els, tms)
        # moves: nest the latest innermost
        hops = []
        for k in range(1, len(states)):
            (x0, y0), (x1, y1) = lays[k - 1][v], lays[k][v]
            if (x0, y0) != (x1, y1):
                hops.append((ts[k], x0 - x1, y0 - y1))
        for t, dx, dy in hops[::-1]:
            body = f'<g class="move" style="--d:{t:.2f}s;--dx:{dx:.1f}px;--dy:{dy:.1f}px">{body}</g>'
        if node_d is not None:
            body = g("pop", node_d + 0.06 * v, body)
        out_nodes.append(body)
    if cells:
        out_cells.append(parent_cells(geo, states, cell_d))
    return "\n".join(out_arrows + out_nodes + out_cells)


def parent_cells(geo, states, cell_d=None):
    """The parent list under a scene: one cell per computer, its value swapping as unions land."""
    ts = [t for t, _ in states]
    out = []
    if geo.head_y:
        out.append(txt(180, geo.head_y, "parent list", 13, MUT))
    for i in range(geo.n):
        x = geo.sx(i)
        out.append(txt(x, geo.idx_y, str(i), 13, MUT, extra=' class="code"'))
        vals, tms = [], []
        for k, (_, p) in enumerate(states):
            if not vals or p[i] != vals[-1]:
                vals.append(p[i]); tms.append(None if k == 0 else ts[k] + 0.3)
        els = []
        for val in vals:
            fill = LIME if val == i else LW
            els.append(f'<rect x="{x - geo.cell_w / 2:g}" y="{geo.cell_y}" width="{geo.cell_w:g}" height="{geo.cell_h}" rx="6" fill="{fill}"/>'
                       f'<text x="{x:g}" y="{geo.cell_y + geo.cell_h / 2 + 5.5:g}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{G}">{val}</text>')
        cell_el = staged(els, tms)
        if cell_d is not None:
            cell_el = g("pop", cell_d + 0.07 * i, cell_el)
        out.append(cell_el)
    return "\n".join(out)


# main example: 8 computers
MG = Geo(N, 43, [34, 84, 134], cell_y=198, cell_h=30, idx_y=191, head_y=172)
EV = union_trace(N, CABLES)
assert [e["groups"] for e in EV] == count_networks(N, CABLES) == [7, 6, 5, 4, 3, 3, 2]
START = list(range(N))
AFTER = [e["after"] for e in EV]


def dash(c):
    return f"{c[0]}–{c[1]}"


figs = {}

# ---------- Cover ----------
cv = scene(MG, [(None, AFTER[-1])])
figs["Cover"] = cv + "\n" + bold(180, 256, "2 networks: roots 0 and 4", 15, LW) + "\n" + caption("The root names the group.", 0.6)

# ---------- graph view (cards 2 to 4) ----------
GP = {0: (40, 40), 1: (120, 40), 2: (40, 110), 3: (120, 110), 4: (240, 40), 5: (320, 40), 6: (240, 110), 7: (320, 110)}
GR = 16


def gnode(v, state="on"):
    return node(GP[v][0], GP[v][1], v, state, GR, 15)


def gcable(a, b, **kw):
    import math
    (x1, y1), (x2, y2) = GP[a], GP[b]
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    return cable((x1 + ux * GR, y1 + uy * GR), (x2 - ux * GR, y2 - uy * GR), **kw)


# Card 2: the question
C2 = 2
t_alone = at(C2, "Eight computers", default=0.3)
t_arr = at(C2, "Cables arrive", 2, default=2.0)   # occurrence 1 is in the title
t_how = at(C2, "how many", default=5.5)
t_keep = at(C2, "Keep this", default=8.0)
q = [g("pop", t_alone + 0.08 * v, gnode(v)) for v in range(N)]
q.append(txt(8, 166, "cables, in order", 13, MUT, anchor="start", cls="fade", d=t_arr))
CHX = [8 + i * 49 for i in range(7)]
for k, (a, b) in enumerate(CABLES):
    tk = t_arr + 0.3 + 0.35 * k
    q.append(g("pop", tk, f'<rect x="{CHX[k]}" y="174" width="44" height="28" rx="6" fill="{LW}"/>'
               + f'<text x="{CHX[k] + 22}" y="193" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{G}">{dash((a, b))}</text>'))
    q.append(gcable(a, b, cls="draw", d=tk + 0.1))
q.insert(0, "")
q.append(txt(8, 224, "networks after each one", 13, MUT, anchor="start", cls="fade", d=t_how))
for k in range(7):
    q.append(g("pop", t_how + 0.3 + 0.1 * k, f'<rect x="{CHX[k]}" y="232" width="44" height="28" rx="6" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 3"/>'
               + bold(CHX[k] + 22, 251, "?", 15, LIME)))
q.append(caption("Start: 8 networks of one.", t_keep, y=288, color=MUT))
# the graph's cables go under the nodes: put them first
cab = [e for e in q if 'class="draw"' in e and "<path" in e]
rest = [e for e in q if e not in cab]
figs["TheQuestion"] = "\n".join(cab + rest)

# Card 3: search again
C3 = 3
t_add = at(C3, "Add the", default=0.3)
t_run = at(C3, "run a graph", default=1.5)
t_each = at(C3, "Each pass", default=5.0)
t_big = at(C3, "With a", default=7.5)
t_ten = at(C3, "ten billion", default=10.0)
sa = []
for a, b in CABLES[:4]:
    sa.append(gcable(a, b))
sa.append(gcable(1, 3, color=LIME, cls="draw", d=t_add + 0.3))
for v in range(N):
    sa.append(gnode(v))
LABEL = {0: "A", 1: "A", 3: "A", 2: "A", 4: "B", 5: "B", 6: "C", 7: "C"}
visit = [0, 1, 3, 2, 4, 5, 6, 7]
gap3 = min(0.45, max(0.25, (t_each - t_run - 0.4) / 8))
tv = [t_run + 0.4 + gap3 * k for k in range(8)]
for k, v in enumerate(visit):
    x, y = GP[v]
    sa.append(g("fade", tv[k], node(x, y, v, "root" if LABEL[v] == "A" else "on", GR, 15) + ring(x, y, GR)))
    sa.append(g("pop", tv[k] + 0.1, f'<circle cx="{x + 17}" cy="{y - 17}" r="10" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
                + bold(x + 17, y - 12.5, LABEL[v], 13, LIME)))
sa.append(txt(8, 166, "visits in one pass", 13, MUT, anchor="start", cls="fade", d=t_run))
sa.append(swap_text(352, 166, [str(k + 1) for k in range(8)], tv, fs=15, anchor="end", final_fill=LIME))
sa.append(bold(180, 190, "every cable: visit all 8 again", 14, LW, cls="fade", d=t_each))
sa.append(g("up", t_big, f'<rect x="8" y="204" width="344" height="62" rx="12" fill="{P}"/>'
            + txt(24, 228, "100,000 cables × 100,000 visits", 14, LW, anchor="start")))
sa.append(bold(24, 254, "= 10,000,000,000 visits", 16, CORAL, anchor="start", cls="fade", d=t_ten))
assert 100_000 * 100_000 == 10_000_000_000
sa.append(caption("Correct, but far too slow.", t_ten + 1.0, y=288, color=CORAL))
figs["SearchAgain"] = "\n".join(sa)

# Card 4: leaders
C4 = 4
t_pick = at(C4, "Pick one", default=0.5)
t_share = at(C4, "Two computers", default=3.0)
t_link = at(C4, "Now a", default=6.0)
t_least = at(C4, "What is", default=8.0)
FINAL = AFTER[-1]
le = [f'<rect x="12" y="12" width="136" height="126" rx="14" fill="{P}"/>',
      f'<rect x="212" y="12" width="136" height="126" rx="14" fill="{P}"/>']
for a, b in CABLES:
    le.append(gcable(a, b))
for v in range(N):
    le.append(gnode(v))
for ld in (0, 4):
    x, y = GP[ld]
    le.append(g("fade", t_pick, node(x, y, ld, "root", GR, 15)))
    le.append(g("pop", t_pick + 0.2, ring(x, y, GR)))
le.append(bold(80, 160, "leader 0", 14, LIME, cls="fade", d=t_pick + 0.3))
le.append(bold(280, 160, "leader 4", 14, LIME, cls="fade", d=t_pick + 0.3))
for k, v in enumerate([1, 2, 3, 5, 6, 7]):
    x, y = GP[v]
    ldr = 0 if v < 4 else 4
    assert path_to_root(FINAL, v)[-1] == ldr
    le.append(g("pop", t_share + 0.15 * k, f'<circle cx="{x + 17}" cy="{y - 17}" r="10" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
                + bold(x + 17, y - 12.5, str(ldr), 13, LIME)))
le.append(txt(180, 186, "small badge: the leader", 13, MUT, cls="fade", d=t_share + 1.0))
le.append(g("fade", t_link, gcable(3, 6, color=CORAL, dash=True)))
le.append(g("pop", t_link + 0.3, f'<circle cx="180" cy="110" r="13" fill="{CORAL}"/>' + bold(180, 115.5, "?", 15, INK)))
le.append(g("up", t_least, f'<rect x="8" y="204" width="344" height="52" rx="12" fill="{P}"/>'
            + bold(180, 236, "What is the least to change?", 15, LW)))
figs["Leaders"] = "\n".join(le)

# ---------- Card 6: parents ----------
C6 = 6
t_list = at(C6, "Keep a", default=0.5)
t_own = at(C6, "its own parent", default=3.5)
t_root = at(C6, "called a root", default=6.0)
t_names = at(C6, "The root is", default=7.5)
pa = [scene(MG, [(None, START)], node_d=0.2, cell_d=t_list)]
for v in range(N):
    x, y = MG.layout(START)[v]
    loop = (f'<path d="M{x - 7:g} {y - 13:g} C{x - 15:g} {y - 34:g} {x + 15:g} {y - 34:g} {x + 8.5:g} {y - 16:g}" fill="none" stroke="{LIME}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M{x + 7:g} {y - 13:g} l-1 -8.5 l6.5 4 z" fill="{LIME}"/>')
    pa.append(g("pop", t_own + 0.12 * v, loop))
pa.append(bold(180, 92, "each one points to itself", 14, LIME, cls="fade", d=t_own + 1.0))
pa.append(g("fade", t_root, bold(180, 120, "its own parent = a root", 15, LW)))
pa.append(caption("The root names the network.", t_names, y=256))
pa.append(caption("8 roots, so 8 networks.", t_names + 1.2, y=284, color=MUT))
figs["Parents"] = "\n".join(pa)


def cable_bar(labels, times, nets, net_times, y=256):
    """Bottom line: the cable on the left, the network count on the right."""
    return "\n".join([
        txt(8, y, "cable", 13, MUT, anchor="start"),
        swap_text(52, y, labels, times, fs=15, anchor="start", code=True),
        txt(300, y, "networks", 13, MUT, anchor="end"),
        swap_text(352, y, [str(x) for x in nets], net_times, fs=17, anchor="end", fill=LIME),
    ])


# ---------- Card 7: union of roots ----------
C7 = 7
t_first = at(C7, "The first", default=0.5)
t_both = at(C7, "Both are", default=2.5)
t_point = at(C7, "point one", default=3.6)
t_next = at(C7, "The next", default=7.5)
t_four = at(C7, "reaches four", default=10.0)
tm7 = [t_point + 0.4, t_next + 0.5, t_next + 1.2, t_next + 1.9]
st7 = [(None, START)] + [(tm7[k], AFTER[k]) for k in range(4)]
rings7 = [(0, t_both, tm7[0] - 0.2), (1, t_both, tm7[0] - 0.2)]
u7 = [scene(MG, st7, rings=rings7)]
u7.append(cable_bar(["–"] + [dash(c) for c in CABLES[:4]], [None, t_first, tm7[1] - 0.4, tm7[2] - 0.4, tm7[3] - 0.4],
                    [8, 7, 6, 5, 4], [None] + [t + 0.35 for t in tm7]))
u7.append(caption("Both roots, so point one at the other.", t_both + 0.2, y=286))
figs["UnionRoots"] = "\n".join(u7)

# ---------- Card 8: find climbs first ----------
C8 = 8
t_nxt = at(C8, "The next", default=0.5)
t_one = at(C8, "One leads", default=4.5)
t_zero = at(C8, "to zero", default=5.2)
t_three = at(C8, "three leads", default=6.0)
t_two = at(C8, "to two", default=6.8)
t_pt = at(C8, "Point two", default=7.8)
t_along = at(C8, "three comes", default=9.0)
e5 = EV[4]
assert e5["path_a"] == [1, 0] and e5["path_b"] == [3, 2] and e5["joined"]
tm8 = t_pt + 0.5
st8 = [(None, AFTER[3]), (tm8, AFTER[4])]
rings8 = [(1, t_one, tm8 - 0.2), (0, t_zero, tm8 + 1.0), (3, t_three, tm8 - 0.2), (2, t_two, tm8 + 1.0)]
la8 = [(1, 0, t_one + 0.2, tm8 - 0.6), (3, 0, t_three + 0.2, tm8 - 0.6)]
f8 = [scene(MG, st8, rings=rings8, lime_arrows=la8)]
f8.append(cable_bar(["–", dash(CABLES[4])], [None, t_nxt], [4, 3], [None, tm8 + 0.35]))
f8.append(swap_text(180, 286, ["roots: 0 and 2", "point 2 at 0"], [t_zero + 0.2, tm8 - 0.2], fs=15, fill=LIME))
figs["FindRoots"] = "\n".join(f8)

# ---------- Card 9: same root ----------
C9 = 9
t_now = at(C9, "Now a", default=0.5)
t_c2 = at(C9, "from two", default=2.5)
t_z1 = at(C9, "to zero", 1, default=3.2)
t_c1 = at(C9, "from one", default=4.0)
t_z2 = at(C9, "to zero", 2, default=4.7)
t_match = at(C9, "The roots match", default=5.5)
t_stays = at(C9, "count stays", default=8.5)
t_loop = at(C9, "closes a loop", default=10.0)
e6 = EV[5]
assert e6["path_a"] == [2, 0] and e6["path_b"] == [1, 0] and not e6["joined"] and e6["after"] == AFTER[4]
rings9 = [(2, t_c2, None), (0, t_z1, None), (1, t_c1, None)]
la9 = [(2, 0, t_c2 + 0.2, t_match + 2.0), (1, 0, t_c1 + 0.2, t_match + 2.0)]
s9 = [scene(MG, [(None, AFTER[4])], rings=rings9, lime_arrows=la9)]
s9.append(cable_bar(["–", dash(CABLES[5])], [None, t_now], [3], [None]))
s9.append(g("pop", t_stays, f'<rect x="318" y="238" width="38" height="26" rx="6" fill="none" stroke="{LIME}" stroke-width="2"/>'))
s9.append(swap_text(180, 286, ["same root: 0 and 0", "closes a loop: skip it"], [t_match, t_loop], fs=15, fill=LIME, final_fill=CORAL))
figs["SameRoot"] = "\n".join(s9)

# ---------- 5-computer cards: chain, by size, compression ----------
SG = Geo(CHAIN_N, 64, [22, 66, 110, 154, 198], r=13, fs=14, cell_y=240, cell_h=26, idx_y=234, head_y=None)

# careless unions, one state per union, straight from the tested functions
chain_states = [list(range(CHAIN_N))]
pc = list(range(CHAIN_N))
for a, b in CHAIN_UNIONS:
    union_careless(pc, a, b)
    chain_states.append(pc[:])
assert chain_states[-1] == careless_chain() == [1, 2, 3, 4, 4]

C10 = 10
t_sup = at(C10, "Suppose union", default=0.5)
t_01 = at(C10, "Link zero", default=4.0)
t_12 = at(C10, "then one", default=5.0)
t_soon = at(C10, "and so on", default=6.0)
t_climb = at(C10, "find from zero", default=8.5)
t_every = at(C10, "every computer", default=10.0)
t_n = at(C10, "With n", default=11.0)
tm10 = [t_01 + 0.5]
for t_ in (t_12 + 0.5, t_soon + 0.3, t_soon + 0.3):
    tm10.append(max(t_, tm10[-1] + 1.55))
assert tm10[-1] + 0.5 <= t_climb + 0.3, ("chain still moving when find starts", tm10, t_climb)
path10 = path_to_root(chain_states[-1], 0)
assert path10 == [0, 1, 2, 3, 4]
gap10 = max(0.3, min(0.5, (t_every - t_climb) / 5))
tr10 = [t_climb + 0.3 + gap10 * k for k in range(5)]
rings10 = [(v, tr10[k], None) for k, v in enumerate(path10)]
ch = [scene(SG, [(None, chain_states[0])] + [(tm10[k], chain_states[k + 1]) for k in range(4)], rings=rings10)]
ch.append(txt(8, 150, "first under second", 13, MUT, anchor="start", cls="fade", d=t_sup))
ch.append(txt(352, 22, "find(0)", 13, MUT, anchor="end", cls="fade", d=t_climb))
ch.append(swap_text(352, 42, [f"{k} steps" if k != 1 else "1 step" for k in range(5)], tr10, fs=15, anchor="end", fill=LW, final_fill=CORAL))
ch.append(caption("n computers: up to n steps.", t_n + 0.3, y=288, color=CORAL))
figs["Chain"] = "\n".join(ch)

# union by size on the same links
star_states, sizes11 = [list(range(CHAIN_N))], [[1] * CHAIN_N]
ps, ss = list(range(CHAIN_N)), [1] * CHAIN_N
for a, b in CHAIN_UNIONS:
    union(ps, ss, a, b)
    star_states.append(ps[:]); sizes11.append(ss[:])
assert star_states[-1] == by_size_star() == [0, 0, 0, 0, 0] and sizes11[-1][0] == 5

C11 = 11
t_size = at(C11, "Keep a size", default=0.5)
t_join = at(C11, "When two", default=2.5)
t_same = at(C11, "The same four", default=5.0)
t_four11 = at(C11, "four children", default=6.5)
t_ubs = at(C11, "This is", default=8.0)
tm11 = [t_join + 0.8, t_same + 0.4, t_same + 1.0, t_same + 1.6]
X11 = {1: 52, 2: 116, 0: 180, 3: 244, 4: 308}


def pos11(p):
    return {v: (X11[v], SG.ys[0] if p[v] == v else 80) for v in range(CHAIN_N)}


bs = [scene(SG, [(None, star_states[0])] + [(tm11[k], star_states[k + 1]) for k in range(4)], sizes=sizes11, pos_fn=pos11)]
bs.append(txt(8, 150, "size beside each root", 13, LIME, anchor="start", cls="fade", d=t_size))
bs.append(bold(352, 110, "every find: 1 step", 14, LIME, anchor="end", cls="fade", d=t_four11 + 0.4))
bs.append(caption("Smaller under bigger: about log n levels.", t_ubs, y=288))
figs["BySize"] = "\n".join(bs)

# path compression on the tall chain
C12 = 12
t_back = at(C12, "Go back", default=0.5)
t_cl = at(C12, "Find climbs", default=2.0)
t_r4 = at(C12, "the root, four", default=3.5)
t_pts = at(C12, "Then it points", default=4.5)
t_flat = at(C12, "The chain becomes", default=7.5)
t_pc = at(C12, "This is called", default=11.0)
pch = careless_chain()
path12, moves12 = compress_trace(pch, 0)
assert path12 == [0, 1, 2, 3, 4] and moves12 == [(0, 1, 4), (1, 2, 4), (2, 3, 4)] and pch == [4] * 5
gap12 = max(0.3, min(0.5, (t_r4 + 0.6 - t_cl) / 5))
tr12 = [t_cl + 0.3 + gap12 * k for k in range(5)]
tm12 = [t_pts + 0.4 + 0.9 * k for k in range(3)]
cur = careless_chain()
st12 = [(None, cur[:])]
for (v, old, rt), t in zip(moves12, tm12):
    assert cur[v] == old
    cur[v] = rt
    st12.append((t, cur[:]))
assert cur == pch
rings12 = [(v, tr12[k], tm12[-1] + 0.8) for k, v in enumerate(path12)]
# fixed spots: the chain stays still, and only the computer being redirected moves up beside the root
STAR12 = {0: (52, 88), 1: (116, 88), 2: (244, 88)}


def pos12(p):
    out = {}
    for v in range(CHAIN_N):
        d = len(path_to_root(p, v)) - 1
        out[v] = STAR12[v] if (d == 1 and v in STAR12) else (180, SG.ys[d])
    return out


for k in range(1, len(st12)):
    a, b = pos12(st12[k - 1][1]), pos12(st12[k][1])
    assert [v for v in a if a[v] != b[v]] == [moves12[k - 1][0]]
cp = [scene(SG, st12, rings=rings12, pos_fn=pos12)]
cp.append(txt(8, 22, "find(0)", 13, MUT, anchor="start", cls="fade", d=t_cl))
cp.append(swap_text(352, 22, ["4 steps up", "point each at 4", "1 step each"], [t_cl + 0.2, t_pts, t_flat + 0.3], fs=14, anchor="end", fill=LW, final_fill=LIME))
cp.append(caption("Path compression: trees get flatter.", t_pc, y=288))
figs["Compress"] = "\n".join(cp)

# ---------- Card 13: the walk ----------
C13 = 13
phr = ["Zero and one", "two and three", "four and five", "six and seven", "One and three", "Two and one", "Five and seven"]
tc = [at(C13, p, default=0.3 + 1.2 * k) for k, p in enumerate(phr)]
t_leaves = at(C13, "That leaves", default=6.0)
t_rz = at(C13, "zero and two", default=9.0)
t_nothing = at(C13, "nothing changes", default=11.5)
t_r46 = at(C13, "four and six", default=14.0)
t_remain = at(C13, "Two networks remain", default=16.0)
tm13 = [tc[0] + 0.7, tc[1] + 0.5, tc[2] + 0.5, tc[3] + 0.5, t_rz + 0.6, None, t_r46 + 0.6]
for k in range(1, 4):
    assert tm13[k] >= tm13[k - 1] + 0.55, ("walk too fast", tm13)
assert tm13[4] > tm13[3] + 1.0 and tm13[6] > t_nothing
st13 = [(None, START)]
for k, e in enumerate(EV):
    if e["joined"]:
        st13.append((tm13[k], e["after"]))
    else:
        assert e["after"] == e["before"]
rings13, la13 = [], []
# the find climbs for the three cables whose ends are not both roots
for k in (4, 5, 6):
    e = EV[k]
    t_in = tc[k] + 0.3
    t_out = (tm13[k] - 0.15) if tm13[k] else t_nothing + 1.0
    for path in (e["path_a"], e["path_b"]):
        for j, v in enumerate(path):
            rings13.append((v, t_in + 0.25 * j, t_out))
# the state index each lime climb is drawn on
state_of = {4: 4, 5: 5, 6: 5}
for k in (4, 5, 6):
    e = EV[k]
    t_in = tc[k] + 0.3
    t_out = (tm13[k] - 0.45) if tm13[k] else t_nothing + 0.8
    for path in (e["path_a"], e["path_b"]):
        for j in range(len(path) - 1):
            la13.append((path[j], state_of[k], t_in + 0.25 * j + 0.1, t_out))
for c, k, _, _ in la13:
    assert st13[k][1][c] != c
wk = [scene(MG, st13, rings=rings13, lime_arrows=la13)]
lab_t = [None] + tc
nets = [8] + [e["groups"] for e in EV]
net_t = [None] + [(tm13[k] + 0.35) if tm13[k] else t_nothing for k in range(7)]
wk.append(cable_bar(["–"] + [dash(c) for c in CABLES], lab_t, nets, net_t))
verd = ["join two roots", "4 networks", "roots 0 and 2: join", "same root 0: skip", "roots 4 and 6: join", "2 networks remain"]
verd_t = [tc[0] + 0.2, t_leaves, t_rz, t_nothing - 0.3, t_r46, t_remain]
wk.append(swap_text(180, 286, verd, verd_t, fs=15, fill=LIME, final_fill=LIME))
figs["Walk"] = "\n".join(wk)

# ---------- Card 14: the cost ----------
C14 = 14
t_s14 = at(C14, "Searching again", default=0.5)
t_both14 = at(C14, "With both", default=4.0)
t_test = at(C14, "In a test", default=8.0)
STEPS_MEASURED = "about 268,000"   # test_union_find.py::test_pointer_steps measures this
co = [bold(180, 24, "100,000 computers, 100,000 cables", 14, LW, cls="fade", d=0.1)]
co.append(txt(8, 58, "search again after every cable", 13, MUT, anchor="start", cls="fade", d=t_s14))
co.append(f'<rect class="grow" style="--d:{t_s14 + 0.2:.2f}s" x="8" y="66" width="344" height="24" rx="5" fill="{CORAL}"/>')
co.append(bold(352, 112, "10,000,000,000 visits", 14, CORAL, anchor="end", cls="fade", d=t_s14 + 1.0))
co.append(txt(8, 150, "union-find, both fixes", 13, MUT, anchor="start", cls="fade", d=t_both14))
co.append(bold(180, 182, "nearly constant per operation", 14, LW, cls="fade", d=t_both14 + 0.6))
co.append(f'<rect class="grow" style="--d:{t_test:.2f}s" x="8" y="198" width="3" height="24" rx="1.5" fill="{LIME}"/>')
co.append(bold(20, 216, f"{STEPS_MEASURED} pointer steps", 14, LIME, anchor="start", cls="fade", d=t_test + 0.3))
co.append(txt(20, 240, "under 3 per cable, in a test run", 13, MUT, anchor="start", cls="fade", d=t_test + 0.8))
co.append(caption("Bars drawn to scale.", t_test + 1.6, y=284, color=MUT))
figs["Cost"] = "\n".join(co)

# ---------- code cards, sliced from union_find.py ----------
SRC = open(os.path.join(HERE, "union_find.py")).read().split("\n")
KW = {"def", "for", "in", "if", "while", "return", "not", "and", "else", "False", "True", "None"}


def src_slice(first, last):
    i = SRC.index(first)
    j = SRC.index(last, i)
    return SRC[i:j + 1]


def colour(line):
    out = []
    for p_ in re.split(r"(\s+|,|:|\(|\))", line):
        if p_:
            # whitespace takes the colour before it, so it never sits alone in a tspan (SVG drops it)
            c = (out[-1][1] if out else W) if p_.isspace() else (K if p_ in KW else W)
            out.append((p_, c))
    merged = []
    for t_, c in out:
        if merged and merged[-1][1] == c:
            merged[-1] = (merged[-1][0] + t_, c)
        else:
            merged.append((t_, c))
    return merged


def code_lines(lines):
    res = []
    for l_ in lines:
        n = len(l_) - len(l_.lstrip())
        assert n % 4 == 0
        res.append((n // 4, colour(l_.strip())))
    return res


CF = src_slice("def find(parent, x):", "    return root")
assert len(CF) == 9, len(CF)
figs["CodeFind"] = (code_window(code_lines(CF), y0=10, lh=22, hl=(4, 5, 6, 7)) + "\n"
                    + caption("First climb, then point the path at the root.", 2.2, y=286, color=MUT))

CU = src_slice("def union(parent, size, a, b):", "    return True")
assert len(CU) == 10, len(CU)
figs["CodeUnion"] = code_window(code_lines(CU), y0=8, lh=22, hl=(5, 6, 7, 8)) + "\n" + caption("False means: already connected.", 2.4, y=286, color=MUT)

CE = src_slice("def extra_cable(n, cables):", "    return None")
assert len(CE) == 7, len(CE)
figs["CodeExtra"] = code_window(code_lines(CE), y0=24, lh=24, hl=(4, 5)) + "\n" + caption("The first cable union rejects closes the loop.", 2.2, y=272, color=MUT)

# ---------- Card 17: the extra cable ----------
C17 = 17
EP = {0: (110, 40), 1: (250, 40), 2: (250, 118), 3: (110, 118), 4: (36, 118)}
EG = Geo(EXTRA_N, 60, [0], cell_y=190, cell_h=28, idx_y=183, head_y=None)
EEV = union_trace(EXTRA_N, EXTRA_CABLES)
assert extra_cable(EXTRA_N, EXTRA_CABLES) == (2, 3) and not EEV[-1]["joined"] and all(e["joined"] for e in EEV[:-1])
t_five = at(C17, "Five computers", default=0.5)
t_which = at(C17, "Which cable", default=4.0)
t_inord = at(C17, "Union the", default=5.5)
t_until = at(C17, "until two", default=8.0)
t_share = at(C17, "They already", default=9.0)
t_closes = at(C17, "closes a loop", 2, default=11.0)   # occurrence 1 is in the title
tk17 = [t_inord + 0.4 + 0.55 * k for k in range(4)]
tk17.append(t_until + 0.2)


def ecable(a, b, **kw):
    import math
    (x1, y1), (x2, y2) = EP[a], EP[b]
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    return cable((x1 + ux * 16, y1 + uy * 16), (x2 - ux * 16, y2 - uy * 16), **kw)


ex = [txt(8, 166, "cables drawn as union takes them", 13, MUT, anchor="start", cls="fade", d=t_inord)]
for k, (a, b) in enumerate(EXTRA_CABLES[:4]):
    ex.append(ecable(a, b, cls="draw", d=tk17[k]))
ex.append(ecable(2, 3, color=CORAL, cls="draw", d=tk17[4]))
# the loop it closes: 2-1-0-3 (the cables before it) turns coral
loop = [(2, 1), (1, 0), (0, 3)]
for a, b in loop:
    ex.append(g("fade", t_closes, ecable(a, b, color=CORAL, width=3.5)))
for v in range(EXTRA_N):
    x, y = EP[v]
    ex.append(g("pop", t_five + 0.1 * v, node(x, y, v, "on", 16, 15)))
ex.append(g("fade", t_share, ring(*EP[2], 16) + ring(*EP[3], 16)))
ex.append(g("fade", t_closes, node(*EP[2], 2, "bad", 16, 15) + node(*EP[3], 3, "bad", 16, 15)))
ex.append(g("out", t_share - 0.3, g("pop", t_which, f'<circle cx="180" cy="80" r="13" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>' + bold(180, 85.5, "?", 15, LIME))))
# the parent list under the graph, from the trace
st17 = [(None, list(range(EXTRA_N)))] + [(tk17[k], EEV[k]["after"]) for k in range(4)]
ex.append(parent_cells(EG, st17))
ex.append(swap_text(180, 250, ["root of 2: 0, root of 3: 0", "same root: this cable closes a loop"], [t_share, t_closes], fs=14, fill=LIME, final_fill=CORAL))
ex.append(caption("Drop 2–3, and a tree is left.", t_closes + 1.2, y=284))
figs["ExtraCable"] = "\n".join(ex)

# ---------- Card 19: where it shows up ----------
C19 = 19


def panel(y, title, body, d):
    return g("up", d, f'<rect x="8" y="{y}" width="344" height="86" rx="10" fill="{P}"/>' + bold(22, y + 24, title, 14, LIME, anchor="start") + body)


def chipx(x, y, s, state="on", w=None):
    w = w or 18 + 8.4 * len(s)
    fill, ink = {"on": (LW, G), "bad": (CORAL, INK), "hit": (LIME, G)}[state]
    return (f'<rect x="{x:g}" y="{y}" width="{w:g}" height="28" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + 19}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{esc(s)}</text>'), w


def chips(y, items):
    out, x = "", 22
    for s, st in items:
        el, w = chipx(x, y, s, st)
        out += el
        x += w + 8
    assert x <= 352, (items, x)
    return out


pix = ""
grid = ["##..#", "#...#", "##.##"]
for r_, row_ in enumerate(grid):
    for c_, ch_ in enumerate(row_):
        fill = LW if ch_ == "." else MID
        pix += f'<rect x="{22 + c_ * 22}" y="{132 + r_ * 16}" width="20" height="14" rx="2" fill="{fill}"/>'
pix += txt(150, 148, "white pixels that touch", 13, MUT, anchor="start") + txt(150, 166, "form one region", 13, MUT, anchor="start")
figs["Variants"] = "\n".join([
    panel(4, "Cheapest network (Kruskal's method)", chips(44, [("1", "hit"), ("2", "hit"), ("3 loop ✗", "bad"), ("4", "hit")])
          + txt(232, 63, "cheapest first", 13, MUT, anchor="start"), at(C19, "Kruskal's method", default=0.5)),
    panel(98, "Regions in an image", pix, at(C19, "Image tools", default=4.0)),
    panel(192, "Live questions", chips(232, [("connected(2, 7)?", "on"), ("roots 0, 4: no", "bad")]), at(C19, "And a", default=7.0)),
])

# ---------- Card 20: spot it ----------
items = ["Groups that merge, never split", "Are these two connected?", "How many groups are there?", "Does this edge close a loop?"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 50
    sp.append(f'<g class="up" style="--d:{0.2 + 0.35 * k:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:1.8s"><rect x="8" y="222" width="344" height="58" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="246" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="268" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">Which root does each item lead to?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'class="' not in re.sub(r'class="[^"]*"', "", body), name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
