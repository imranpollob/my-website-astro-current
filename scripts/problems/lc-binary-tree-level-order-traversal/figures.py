"""Generate the lc-binary-tree-level-order-traversal short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-binary-tree-level-order-traversal/figures.py src/components/shorts/figures/lc-binary-tree-level-order-traversal
The traces come from the tested module solution.py. Walk timings come from the narration's word timings
(public/shorts/lc-binary-tree-level-order-traversal/audio/manifest.json) when it exists; before narration
they are estimated.
"""
import inspect, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import (bfs_trace, chain, complete_tree, depth_first_trace, example_tree, level_order,  # noqa: E402
                      level_order_depth_first, level_order_rewalk, rewalk_trace, rewalk_visits)

SLUG = "lc-binary-tree-level-order-traversal"
OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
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


def caption(text, d, y=288, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def walk(inner, hops):
    """hops: (delay, dx, dy) in time order; each is the offset before that hop."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", code=False, anchor="middle"):
    parts = []
    k_cls = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="{k_cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = g("out", times[k + 1] - 0.32, el)  # gone (0.3s) before the next value fades in
        parts.append(el)
    return "\n".join(parts)


def cell(x, y, w, h, v, state="on", fs=14):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')


def colorize(line):
    """Split one line of Python into (text, colour) parts: keywords in lime, the rest light."""
    parts = []
    for tok in re.findall(r"\s+|\w+|[^\w\s]+", line):
        parts.append((tok, K if tok in ("def", "for", "in", "while", "if", "else", "return") else W))
    # merge neighbours of the same colour
    merged = []
    for t, c in parts:
        if merged and merged[-1][1] == c:
            merged[-1] = (merged[-1][0] + t, c)
        else:
            merged.append((t, c))
    return merged


def code_window(lines, y0=6, fs=13, lh=19, d0=0.2, groups=()):
    """lines: list of (indent_level, [(text, color), ...]).
    groups: (line indexes, time in, time out or None): a highlight bar behind those lines."""
    h = 44 + (len(lines) - 1) * lh + 14
    assert y0 + h <= 294, ("code window too tall", y0 + h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for idxs, t_in, t_out in groups:
        bars = []
        for i in idxs:
            y = y0 + 44 + i * lh
            bars.append(f'<rect x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        el = g("fade", t_in, "".join(bars))
        out.append(g("out", t_out, el) if t_out is not None else el)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- the example tree and its layout ----------
TREE = example_tree()
LEVELS = level_order(TREE)
assert LEVELS == [[40], [25, 60], [35, 50, 75], [10, 80]]
ROOTV = TREE.val
LY = [28, 68, 108, 148]   # level centres
R = 15                    # node radius
POS, PARENT, DEPTH, SLOT = {}, {}, {}, {}


def _layout(n, d, slot, parent):
    if n is None:
        return
    POS[n.val] = (8 + (slot + 0.5) * 344 / 2 ** d, LY[d])
    PARENT[n.val], DEPTH[n.val], SLOT[n.val] = parent, d, slot
    _layout(n.left, d + 1, 2 * slot, n.val)
    _layout(n.right, d + 1, 2 * slot + 1, n.val)


_layout(TREE, 0, 0, None)
assert len(POS) == 8 and len({v for lv in LEVELS for v in lv}) == 8   # values are distinct
ORDER = [v for lv in LEVELS for v in lv]          # level order, also the arrival order on the queue tape
WORD = {40: "forty", 25: "twenty five", 60: "sixty", 35: "thirty five", 50: "fifty", 75: "seventy five", 10: "ten", 80: "eighty"}
NODE_STYLE = {"dim": (P, MUT, MID), "on": (LW, G, LW), "hit": (LIME, G, LIME), "bad": (CORAL, INK, CORAL)}
GHOST = (8 + 0.5 * 344 / 4, LY[2])               # where 25's missing left child would sit


def node(v, state="on", ring=None):
    x, y = POS[v]
    fill, ink, stroke = NODE_STYLE[state]
    r = f'<circle cx="{x:g}" cy="{y}" r="{R + 4}" fill="none" stroke="{ring}" stroke-width="2.5"/>' if ring else ""
    return (f'{r}<circle cx="{x:g}" cy="{y}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 5.5:g}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{ink}">{v}</text>')


def ghost_node(d=None, label=True):
    x, y = GHOST
    body = f'<circle cx="{x:g}" cy="{y}" r="{R}" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>'
    if label:
        body += txt(x, y + 32, "no node", 13, MUT)
    return g("fade", d, body) if d is not None else body


def edge(a, b, color=MID, width=2.5):
    (x1, y1), (x2, y2) = POS[a], POS[b]
    return f'<line x1="{x1:g}" y1="{y1}" x2="{x2:g}" y2="{y2}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'


def edges(color=MID, only=None):
    out = []
    for v, p in PARENT.items():
        if p is None or (only and v not in only):
            continue
        out.append(edge(p, v, color))
    return "\n".join(out)


def tree(state="on", cls=None, d=0.0):
    body = edges() + "\n" + "\n".join(node(v, state) for v in ORDER)
    return g(cls, d, body) if cls else body


def band(level, color=LIME):
    y = LY[level] - 19
    return f'<rect x="8" y="{y}" width="344" height="38" rx="10" fill="{P}" stroke="{color}" stroke-width="1.5"/>'


# ---------- the queue tape and the answer lists ----------
TX0, TS, TW, TY, TH = 56, 33, 29, 184, 30      # tape: first x, step, cell width, y, height


def slot_x(i):
    return TX0 + i * TS


OX0, OW, OG, OGAP, OY = 56, 24, 3, 12, 242      # answer lists: x, cell width, cell gap, group gap, y
OUT_X = {}
_x = OX0
for lv in LEVELS:
    for v in lv:
        OUT_X[v] = _x
        _x += OW + OG
    _x += OGAP - OG
OUT_END = _x - OGAP


def tape_slots(d=0.1):
    body = "\n".join(f'<rect x="{slot_x(i)}" y="{TY}" width="{TW}" height="{TH}" rx="6" fill="none" stroke="{MID}" stroke-width="1.5"/>' for i in range(8))
    return g("fade", d, body + txt(8, TY + 20, "queue", 13, MUT, anchor="start"))


def group_box(lv_index, d=None, oy=None, ox=None):
    lv = LEVELS[lv_index]
    oy = OY if oy is None else oy
    x0 = OUT_X[lv[0]] - 3
    w = len(lv) * (OW + OG) + 3
    body = f'<rect x="{x0}" y="{oy - 3}" width="{w}" height="{OW + 6}" rx="8" fill="{P}"/>'
    return g("fade", d, body) if d is not None else body


def scene(times, until=None, pre=(), tape_d=0.1, end_t=None):
    """times: bfs_trace event index -> time, plus "root" for the first node joining the queue. Events with an
    index in pre are shown already done. until: last event index drawn. Returns svg parts."""
    ev = bfs_trace(TREE)
    until = len(ev) - 1 if until is None else until
    t_add, t_take, lv_starts = {}, {}, []
    lvl = -1
    for k, e in enumerate(ev[:until + 1]):
        t = None if k in pre else times[k]
        if e[0] == "level":
            lvl += 1
            lv_starts.append((t, lvl, e[1]))
        elif e[0] == "take":
            t_take[e[1]] = t
        else:
            t_add[e[1]] = t
    t_add[ROOTV] = None if 0 in pre else times["root"]
    parts = [tree("dim")]
    bands = []
    for j, (t, lv, size) in enumerate(lv_starts):          # a band lights at its level's start and goes out at the next one
        has_next = j + 1 < len(lv_starts)
        nxt = lv_starts[j + 1][0] if has_next else None
        if t is None and has_next and nxt is None:
            continue                                        # a past level, already out
        el = band(lv) if t is None else g("fade", t, band(lv))
        if nxt is not None:
            el = g("out", nxt - 0.05, el)
        bands.append(el)
    parts = bands + parts
    for v in ORDER:                                         # queued (bright), then taken (lime)
        if v in t_add:
            ta = t_add[v]
            parts.append(node(v, "on") if ta is None else g("fade", ta, node(v, "on")))
        if v in t_take:
            tt = t_take[v]
            parts.append(node(v, "hit") if tt is None else g("pop", tt, node(v, "hit")))
    parts.append(tape_slots(tape_d))
    for i, v in enumerate(ORDER):
        if v not in t_add:
            continue
        el = cell(slot_x(i), TY, TW, TH, v, "on", 14)
        ta = t_add[v]
        el = el if ta is None else g("pop", ta, el)
        if v in t_take:
            tt = t_take[v]
            if tt is None:
                continue                                    # left before this card
            el = g("out", tt, el)
        parts.append(el)
    takes = [t_take[v] for v in ORDER if v in t_take]
    done0 = sum(1 for t in takes if t is None)
    live = [t for t in takes if t is not None]
    fx = slot_x(done0 + len(live)) + TW / 2
    tri = f'<path d="M{fx:g} {TY + TH + 4} l-7 10 h14 z" fill="{LIME}"/>'
    ptr_el = g("fade", tape_d, walk(tri, [(t + 0.15, -TS, 0) for t in live]))
    parts.append(g("out", end_t, ptr_el) if end_t else ptr_el)   # an empty queue has no front
    shown = [x for x in lv_starts if x[0] is not None] or lv_starts[-1:]   # the round label, top right of the tape
    vals = [f"round {lv + 1}: take {s}" for _, lv, s in shown]
    ts = [t if t is not None else 0.0 for t, _, _ in shown]
    sz = swap_text(352, TY - 7, vals, ts, fs=13, fill=LIME, anchor="end")
    parts.append(g("out", end_t, sz) if end_t else sz)
    parts.append(txt(8, OY + 17, "answer", 13, MUT, anchor="start"))
    for t, lv, _ in lv_starts:
        parts.append(group_box(lv, t))
    for v in ORDER:
        if v in t_take:
            tt = t_take[v]
            el = cell(OUT_X[v], OY, OW, OW, v, "hit", 13)
            parts.append(el if tt is None else g("pop", tt + 0.1, el))
    return parts


EV = bfs_trace(TREE)


def idx(kind, val=None, nth=None):
    hits = [k for k, e in enumerate(EV) if e[0] == kind and (val is None or e[1] == val)]
    return hits[0] if nth is None else hits[nth]


def answer_row(y, until_level, ds, size=24):
    """The answer as lists of cells at y: levels 0..until_level, each group appearing at ds[level]."""
    out = []
    for lv in range(until_level + 1):
        out.append(group_box(lv, ds[lv], oy=y))
        for v in LEVELS[lv]:
            out.append(g("pop", ds[lv] + 0.1, cell(OUT_X[v], y, OW, OW, v, "hit", 13)))
    return out


figs = {}

# ---------- Card 1, the cover: the tree, level by level, and its answer ----------
cov = []
for lv in range(4):
    cov.append(g("fade", 0.2 + 0.35 * lv, band(lv)))
cov.append(edges())
for lv, vals in enumerate(LEVELS):
    for v in vals:
        cov.append(g("pop", 0.3 + 0.35 * lv, node(v, "hit")))
cov.append(txt(8, 197, "answer", 13, MUT, anchor="start"))
cov += answer_row(180, 3, [1.7 + 0.25 * lv for lv in range(4)])
cov.append(caption("One list for each level.", 2.9, y=250))
figs["Cover"] = "\n".join(cov)

# ---------- Card 2, the problem: lists appear as each level is read ----------
C = 2
t_lv = [at(C, "level one", default=1.6), at(C, "level two", default=4.0), at(C, "Level three", default=6.5), at(C, "Level four", default=9.0)]
t_ans = at(C, "The answer", default=11.0)
q = []
for lv in range(4):
    q.append(g("out", (t_lv[lv + 1] - 0.05) if lv < 3 else t_ans - 0.05, g("fade", t_lv[lv], band(lv))))
q.append(g("fade", 0.2, edges()))
for lv, vals in enumerate(LEVELS):
    for v in vals:
        q.append(node(v, "dim"))
        q.append(g("pop", t_lv[lv], node(v, "hit")))
    q.append(txt(14, LY[lv] + 5, str(lv + 1), 13, MUT, cls="fade", d=t_lv[lv]))
q.append(txt(8, 197, "answer", 13, MUT, anchor="start", cls="fade", d=t_lv[0]))
q += answer_row(180, 3, [t + 0.3 for t in t_lv])
q.append(caption("Read each level left to right.", t_ans + 0.3, y=250))
figs["TheQuestion"] = "\n".join(q)

# ---------- Card 3, gaps and empty trees ----------
C = 3
t_gap = at(C, "no left child", default=1.4)
t_start = at(C, "level three starts", default=3.4)
t_one = at(C, "one node", default=6.0)
t_empty = at(C, "empty tree", default=9.0)
t_inside = at(C, "inside", default=12.0)
gp = [tree("on")]
gp.append(ghost_node(t_gap))
gp.append(g("fade", t_start, f'<circle cx="{POS[35][0]:g}" cy="{POS[35][1]}" r="{R + 5}" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
gp.append(txt(8, 178, "level three starts at the ringed node", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_start))


def panel3(x, head, body, good, d):
    col = LIME if good else CORAL
    mark = "✓" if good else "✗"
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="{x}" y="194" width="110" height="84" rx="12" fill="{P}" stroke="{col}" stroke-width="1.5"/>'
            f'<text x="{x + 55}" y="215" text-anchor="middle" font-size="13" fill="{MUT}">{esc(head)}</text>'
            f'<text x="{x + 55}" y="244" text-anchor="middle" class="code" font-size="17" font-weight="600" fill="{LW}">{esc(body)}</text>'
            f'<text x="{x + 55}" y="268" text-anchor="middle" font-size="16" font-weight="600" fill="{col}">{mark}</text></g>')


gp.append(panel3(8, "one node", "[[7]]", True, t_one))
gp.append(panel3(125, "empty tree", "[]", True, t_empty))
gp.append(panel3(242, "not this", "[[]]", False, t_inside))
figs["Gaps"] = "\n".join(gp)

# ---------- Card 4, the rules: eleven levels or two thousand ----------
C = 4
t_nodes = at(C, "between", default=2.0)
t_vals = at(C, "Values run", default=6.0)
t_shape = at(C, "shape", 2, default=10.0)
t_bal = at(C, "balanced", default=12.0)
t_eleven = at(C, "eleven", default=14.0)
t_chain = at(C, "chain", default=16.0)
t_two = at(C, "two thousand levels", default=18.0)
rl = []
rl.append(txt(180, 28, "0 to 2000 nodes", 22, LW, extra=' font-weight="600"', cls="fade", d=t_nodes))
rl.append(txt(180, 50, "values never compared", 14, MUT, cls="fade", d=t_vals))
TOP, BASE = 96, 214
tri_pts = f"90,{TOP} 22,{BASE} 158,{BASE}"
rl.append(g("fade", t_bal, f'<polygon points="{tri_pts}" fill="{P}" stroke="{MID}" stroke-width="2"/>'))
for k in range(11):
    y = TOP + (k + 0.5) * (BASE - TOP) / 11
    half = (y - TOP) / (BASE - TOP) * 68
    rl.append(g("fade", t_eleven + 0.12 * k, f'<line x1="{90 - half:g}" y1="{y:g}" x2="{90 + half:g}" y2="{y:g}" stroke="{LIME}" stroke-width="2" stroke-linecap="round"/>'))
rl.append(txt(90, 84, "balanced", 15, LW, extra=' font-weight="600"', cls="fade", d=t_bal))
rl.append(txt(90, 238, "11 levels", 16, LIME, extra=' font-weight="600"', cls="fade", d=t_eleven + 1.4))
cx = [210 + 12 * k for k in range(9)]
cy = [100 + 13 * k for k in range(9)]
for k in range(8):
    rl.append(g("fade", t_chain + 0.15 * k, f'<line x1="{cx[k]}" y1="{cy[k]}" x2="{cx[k + 1]}" y2="{cy[k + 1]}" stroke="{MID}" stroke-width="2.5"/>'))
for k in range(9):
    rl.append(g("pop", t_chain + 0.15 * k, f'<circle cx="{cx[k]}" cy="{cy[k]}" r="6" fill="{LW}"/>'))
for k in range(3):
    rl.append(g("fade", t_chain + 1.3 + 0.12 * k, f'<circle cx="{cx[8] + 8 + 7 * k}" cy="{cy[8] + 12 + 8 * k}" r="2.5" fill="{MUT}"/>'))
rl.append(txt(268, 84, "chain", 15, LW, extra=' font-weight="600"', cls="fade", d=t_chain))
rl.append(txt(268, 238, "2000 levels", 16, CORAL, extra=' font-weight="600"', cls="fade", d=t_two))
rl.append(caption("Both have 2000 nodes.", t_two + 0.5, y=266))
rl.append(txt(180, 288, "The shape can be anything.", 13, MUT, cls="fade", d=t_shape))
figs["Rules"] = "\n".join(rl)

# ---------- Card 5, think first: one level is some steps down ----------
C = 5
t_down = at(C, "go down", default=1.8)
t_two5 = at(C, "two steps", default=3.0)
t_land = at(C, "land on", default=7.0)
t_how = at(C, "How would", default=9.5)
ol = [tree("dim")]
step1 = [25, 60]
step2 = [35, 50, 75]
ol.append(g("fade", t_down + 0.1, edges(LIME, only=set(step1)) + "".join(node(v, "on") for v in step1)))
ol.append(g("fade", t_two5 + 0.3, edges(LIME, only=set(step2)) + "".join(node(v, "on") for v in step2 + step1)))
for v in step2:
    ol.append(g("pop", t_land, node(v, "hit")))
ol.append(node(ROOTV, "on"))
lbls = ["steps down: 0", "steps down: 1", "steps down: 2"]
ol.append(swap_text(8, 190, lbls, [0.4, t_down + 0.1, t_two5 + 0.3], fs=15, fill=LW, final_fill=LIME, anchor="start"))
ol.append(g("fade", t_land, txt(8, 220, "These are level three.", 15, LIME, anchor="start", extra=' font-weight="600"')))
ol.append(g("fade", t_how, txt(8, 262, "Now do this for every level?", 15, LW, anchor="start", extra=' font-weight="600"')))
figs["OneLevel"] = "\n".join(ol)

# ---------- Card 6, think first: the children of a level are the next level ----------
C = 6
t_l2 = at(C, "twenty five and sixty", default=2.0)
t_kids = at(C, "Their children", default=4.8)
t_exact = at(C, "exactly", default=8.0)
t_where = at(C, "where would", default=10.5)
nl = [g("fade", t_l2, band(1)), tree("dim")]
for v in LEVELS[1]:
    nl.append(g("pop", t_l2, node(v, "hit")))
nl.append(g("fade", t_kids, edges(LIME, only=set(LEVELS[2])) + "".join(node(v, "hit") for v in LEVELS[1])))
for v in LEVELS[2]:
    nl.append(g("pop", t_kids + 0.15, node(v, "on")))
nl.insert(0, g("out", t_where - 0.1, g("fade", t_exact, band(2))))
for v in LEVELS[2]:
    nl.append(g("pop", t_exact, node(v, "hit")))
nl.append(g("fade", t_where, txt(8, 258, "So where is level four?", 16, LW, anchor="start", extra=' font-weight="600"')))
nl.append(txt(8, 190, "children of level two", 13, MUT, anchor="start", cls="fade", d=t_kids))
nl.append(txt(8, 214, "= level three", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_exact))
figs["NextLevel"] = "\n".join(nl)

# ---------- Card 8, the obvious way: one walk from the top for every level ----------
C = 8
TR = rewalk_trace(TREE)
assert [len(p[1]) for p in TR] == [1, 3, 6, 8, 8] and rewalk_visits(TREE) == 26
T8 = [at(C, "Level one", default=1.5), at(C, "Level two", default=6.0), at(C, "Level three", default=11.0),
      at(C, "Level four", default=16.0), at(C, "fifth walk", default=19.0)]
rw = [tree("dim")]
STEP8 = 0.28
for k, (depth, visited, kept) in enumerate(TR):
    inner = []
    for i, v in enumerate(visited):
        inner.append(g("pop", T8[k] + 0.1 + STEP8 * i, node(v, "hit" if v in kept else "on")))
    nxt = T8[k + 1] - 0.05 if k + 1 < len(TR) else None
    walk_el = "".join(inner)
    rw.append(g("out", nxt, walk_el) if nxt is not None else walk_el)
# what the walk keeps goes into the answer
for k, (depth, visited, kept) in enumerate(TR[:4]):
    tk = T8[k] + 0.1 + STEP8 * len(visited) + 0.2
    rw.append(group_box(k, tk, oy=232))
    for v in kept:
        rw.append(g("pop", tk + 0.1, cell(OUT_X[v], 232, OW, OW, v, "hit", 13)))
rw.append(txt(8, 249, "answer", 13, MUT, anchor="start", cls="fade", d=T8[0]))
walk_lbl = [f"walk {k + 1}: {len(p[1])} visit" + ("" if len(p[1]) == 1 else "s") for k, p in enumerate(TR)]
rw.append(swap_text(8, 186, walk_lbl, T8, fs=15, fill=LW, anchor="start"))
tot, run = [], 0
for p in TR:
    run += len(p[1])
    tot.append(run)
rw.append(swap_text(8, 211, [f"total: {x}" for x in tot], T8, fs=15, fill=LIME, anchor="start"))
rw.append(g("fade", T8[4] + 0.1 + STEP8 * 8 + 0.3, txt(352, 186, "keeps nothing", 15, CORAL, anchor="end", extra=' font-weight="600"')))
rw.append(caption("26 visits to list 8 nodes.", T8[4] + 0.1 + STEP8 * 8 + 0.8, y=288))
figs["Rewalk"] = "\n".join(rw)

# ---------- Card 9, the cost of walking again and again ----------
C = 9
VIS = {}
for _, vis, _ in TR:
    for v in vis:
        VIS[v] = VIS.get(v, 0) + 1
assert VIS == {40: 5, 25: 4, 60: 4, 35: 3, 50: 3, 75: 3, 10: 2, 80: 2} and sum(VIS.values()) == 26
BAL = rewalk_visits(complete_tree(2000))
CHN = rewalk_visits(chain(2000))
assert (BAL, CHN) == (6036, 2003000)
t_here = at(C, "Here", default=0.8)
t_forty = at(C, "Forty is visited", default=4.5)
t_bal9 = at(C, "balanced", default=8.0)
t_chain9 = at(C, "chain", default=12.0)
t_sq = at(C, "square", default=17.0)
rc = [tree("on")]
for lv, vals in enumerate(LEVELS):
    for v in vals:
        x, y = POS[v]
        rc.append(g("pop", t_here + 0.5 + 0.35 * (3 - lv), f'<circle cx="{x + 17:g}" cy="{y - 13}" r="9.5" fill="{CORAL}"/>'
                    f'<text x="{x + 17:g}" y="{y - 8.6}" text-anchor="middle" font-size="13" font-weight="600" fill="{INK}">{VIS[v]}</text>'))
rx_, ry_ = POS[ROOTV]
rc.append(g("fade", t_forty, f'<circle cx="{rx_:g}" cy="{ry_}" r="{R + 5}" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
rc.append(txt(8, 186, "visits to each node", 13, MUT, anchor="start", cls="fade", d=t_here + 0.5))


def cost_row(y, label, num, mult, col, d):
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="44" rx="10" fill="{P}"/>'
            f'<text x="20" y="{y + 18}" font-size="13" fill="{MUT}">{esc(label)}</text>'
            f'<text x="20" y="{y + 37}" class="code" font-size="16" font-weight="600" fill="{LW}">{esc(num)}</text>'
            f'<rect x="246" y="{y + 10}" width="92" height="24" rx="12" fill="{col}"/>'
            f'<text x="292" y="{y + 27}" text-anchor="middle" font-size="14" font-weight="600" fill="{INK if col == CORAL else G}">{esc(mult)}</text></g>')


rc.append(cost_row(192, "2000 nodes, balanced", f"{BAL:,} visits", "3 times", LIME, t_bal9))
rc.append(cost_row(242, "2000 nodes, a chain", f"{CHN:,} visits", "1000 times", CORAL, t_chain9))
rc.append(g("fade", t_sq, f'<rect x="6" y="240" width="348" height="48" rx="12" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
figs["RewalkCost"] = "\n".join(rc)

# ---------- Card 10, the key idea: a level's children are the next level ----------
C = 10
t_hold = at(C, "queue", default=5.0)
t_take10 = at(C, "Take its nodes", default=8.0)
t_add10 = at(C, "add their children", default=10.0)
t_next = at(C, "next level", default=13.0)
t_nowalk = at(C, "No walk", default=15.0)
AX = [126, 184]
BX = [97, 155, 213]
AW, AY, BY, CH = 50, 76, 168, 36
t_pat = at(C, "pattern", default=2.0)
ki = []
ki.append(g("up", t_pat, f'<rect x="40" y="8" width="280" height="30" rx="15" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
            + txt(180, 28, "tree breadth-first search, part 8", 14, LIME, extra=' font-weight="600"')))
ki.append(g("fade", t_hold, txt(AX[0] - 12, AY + 23, "queue", 13, MUT, anchor="end")))
for x, v in zip(AX, [25, 60]):
    ki.append(g("pop", t_hold, cell(x, AY, AW, CH, v, "on", 16)))
ki.append(g("fade", t_hold + 0.2, f'<path d="M{AX[0]} {AY - 8} v-6 H{AX[1] + AW} v6" fill="none" stroke="{LIME}" stroke-width="2"/>'
            + txt((AX[0] + AX[1] + AW) / 2, AY - 20, "level two", 14, LIME, extra=' font-weight="600"')))
for x, v in zip(AX, [25, 60]):               # taken in order
    ki.append(g("pop", t_take10 + 0.5 * AX.index(x), cell(x, AY, AW, CH, v, "hit", 16)))
links = [(0, 0), (1, 1), (1, 2)]              # parent cell -> child cell: 25 -> 35, 60 -> 50, 60 -> 75
for j, (a, b) in enumerate(links):
    xa, xb = AX[a] + AW / 2, BX[b] + AW / 2
    ki.append(g("fade", t_add10 + 0.35 * j, f'<line x1="{xa:g}" y1="{AY + CH + 2}" x2="{xb:g}" y2="{BY - 2}" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'))
for j, (x, v) in enumerate(zip(BX, [35, 50, 75])):
    ki.append(g("pop", t_add10 + 0.35 * j + 0.2, cell(x, BY, AW, CH, v, "on", 16)))
ki.append(g("fade", t_add10 + 1.2, txt(BX[2] + AW + 10, BY + 23, "back", 13, LW, anchor="start", extra=' font-weight="600"')))
ki.append(g("fade", t_next, f'<path d="M{BX[0]} {BY + CH + 8} v6 H{BX[2] + AW} v-6" fill="none" stroke="{LIME}" stroke-width="2"/>'
            + txt((BX[0] + BX[2] + AW) / 2, BY + CH + 34, "level three", 14, LIME, extra=' font-weight="600"')))
ki.append(g("fade", t_nowalk, txt(180, 266, "✗", 20, CORAL, extra=' font-weight="600"') + txt(180, 288, "no walk from the top again", 14, LW, extra=' font-weight="600"')))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Card 11, why it works: order is kept, and gaps close ----------
C = 11
t_ord = at(C, "Twenty five comes before sixty", default=2.5)
t_c25 = at(C, "children of twenty five", default=5.5)
t_c60 = at(C, "children of sixty", default=8.0)
t_miss = at(C, "missing child", default=11.0)
t_nxt = at(C, "next level", default=14.0)
wi = [tree("dim")]
for v in [25, 60]:
    wi.append(g("pop", t_ord + (0.0 if v == 25 else 0.5), node(v, "hit")))
wi.append(g("fade", t_c25, edges(LIME, only={35}) + node(25, "hit")))
wi.append(g("pop", t_c25 + 0.2, node(35, "on")))
wi.append(g("fade", t_c60, edges(LIME, only={50, 75}) + node(60, "hit")))
for j, v in enumerate([50, 75]):
    wi.append(g("pop", t_c60 + 0.2 + 0.4 * j, node(v, "on")))
for v, num, t, sx in [(35, 1, t_c25 + 0.3, 1), (50, 2, t_c60 + 0.3, 1), (75, 3, t_c60 + 0.7, -1)]:
    x, y = POS[v]
    wi.append(g("pop", t, f'<circle cx="{x + 18 * sx:g}" cy="{y + 16}" r="9.5" fill="{LIME}"/><text x="{x + 18 * sx:g}" y="{y + 20.6}" text-anchor="middle" font-size="13" font-weight="600" fill="{G}">{num}</text>'))
wi.append(ghost_node(t_miss))
wi.append(g("fade", t_nxt, f'<path d="M{POS[35][0] - 24:g} 176 H{POS[75][0] + 24:g} m-7 -5 l7 5 l-7 5" fill="none" stroke="{LIME}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'))
wi.append(txt(180, 200, "added left to right, with no gap", 15, LIME, extra=' font-weight="600"', cls="fade", d=t_nxt))
wi.append(g("fade", t_nxt + 0.5, "".join(cell(130 + 38 * i, 220, 34, 28, v, "hit", 15) for i, v in enumerate([35, 50, 75]))
            + txt(116, 239, "level three", 12, MUT, anchor="end")))
figs["InOrder"] = "\n".join(wi)

# ---------- Cards 12 and 13, the walk ----------
C = 12
times12 = {"root": at(C, "forty", default=1.4)}
times12[idx("level", nth=0)] = at(C, "Round one", default=2.6)
times12[idx("take", 40)] = at(C, "takes one", 2, default=3.6)
times12[idx("add", 25)] = at(C, "twenty five", 1, default=5.6)
times12[idx("add", 60)] = at(C, "sixty", 1, default=6.4)
times12[idx("level", nth=1)] = at(C, "Round two", default=7.6)
times12[idx("take", 25)] = at(C, "Twenty five has", default=9.0)
times12[idx("add", 35)] = at(C, "thirty five", default=11.2)
times12[idx("take", 60)] = at(C, "Sixty adds", default=12.4)
times12[idx("add", 50)] = at(C, "fifty", default=13.2)
times12[idx("add", 75)] = at(C, "seventy five", default=14.0)
_seq = [times12["root"]] + [times12[k] for k in range(len(EV)) if k in times12]
assert all(a < b for a, b in zip(_seq, _seq[1:])), _seq
w1 = scene(times12, until=idx("add", 75))
t_l2end = at(C, "Level two is", default=16.0)
w1.append(caption("Level two is done.", t_l2end + 1.0, y=290))
figs["WalkOne"] = "\n".join(w1)

C = 13
pre13 = set(range(idx("add", 75) + 1))
times13 = {}
times13[idx("level", nth=2)] = at(C, "Round three", default=1.0)
times13[idx("take", 35)] = at(C, "thirty five", 1, default=3.2)
times13[idx("take", 50)] = at(C, "fifty", 1, default=4.0)
times13[idx("take", 75)] = at(C, "seventy five", 1, default=4.8)
times13[idx("add", 10)] = at(C, "ten", 1, default=6.4)
times13[idx("add", 80)] = at(C, "eighty", 1, default=8.4)
times13[idx("level", nth=3)] = at(C, "Round four", default=9.6)
times13[idx("take", 10)] = at(C, "ten", 2, default=10.8)
times13[idx("take", 80)] = at(C, "eighty", 2, default=11.4)
t_empty13 = at(C, "empty", default=13.5)
assert times13[idx("take", 75)] < times13[idx("add", 10)] and times13[idx("add", 80)] < times13[idx("level", nth=3)] < times13[idx("take", 10)]
w2 = scene(times13, pre=pre13, end_t=t_empty13)
w2.append(caption("Queue empty. Answer complete.", t_empty13 + 0.4, y=290))
figs["WalkTwo"] = "\n".join(w2)

# ---------- Card 14, the code (read from solution.py, so it matches line for line) ----------
SRC = inspect.getsource(solution.level_order).rstrip("\n").split("\n")
assert len(SRC) == 13, SRC
CODE_LINES = []
for ln in SRC:
    ind = (len(ln) - len(ln.lstrip(" "))) // 4
    CODE_LINES.append((ind, colorize(ln.strip())))
LI = {s.strip(): i for i, s in enumerate(SRC)}
C = 14
t_exact14 = at(C, "Take exactly", default=1.0)
t_grow = at(C, "growing", default=7.0)
t_without = at(C, "Without", default=9.0)
t_emptyt = at(C, "An empty tree", default=14.0)
figs["Code"] = code_window(CODE_LINES, groups=[
    ((LI["for _ in range(len(queue)):"], LI["node = queue.popleft()"]), t_exact14, t_emptyt - 0.1),
    ((LI["queue = deque([root] if root else [])"],), t_emptyt, None),
])

# ---------- Card 15, the cost ----------
C = 15
t_chain15 = at(C, "chain", default=1.0)
t_loop = at(C, "queue loop", default=5.0)
t_bal15 = at(C, "balanced", default=12.0)
co = []
co.append(txt(8, 24, "chain of 2000 nodes", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.2))
FULLW = 330


def bar(y, w, col, label, num, d, label_in=False):
    w = max(w, 3)
    return (f'<g class="fade" style="--d:{d:.2f}s"><text x="8" y="{y - 5}" font-size="13" fill="{MUT}">{esc(label)}</text></g>'
            f'<g class="grow" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="{w:g}" height="26" rx="6" fill="{col}"/></g>'
            f'<text class="fade code" style="--d:{d + 0.6:.2f}s" x="{(8 + w + 8) if w < 200 else (8 + w - 8):g}" y="{y + 19}" text-anchor="{"start" if w < 200 else "end"}" font-size="15" font-weight="600" fill="{LW if w < 200 else INK}">{esc(num)}</text>')


co.append(bar(52, FULLW, CORAL, "walk from the top for every level", f"{CHN:,}", t_chain15))
co.append(bar(100, FULLW * 2000 / CHN, LIME, "queue loop", "2,000", t_loop))
co.append(g("fade", t_loop + 1.2, txt(180, 144, "one visit for each node", 14, LIME, extra=' font-weight="600"')))
co.append(txt(8, 186, "balanced tree of 2000 nodes", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t_bal15))
co.append(bar(214, FULLW, CORAL, "walk from the top for every level", f"{BAL:,}", t_bal15 + 0.3))
co.append(bar(262, FULLW * 2000 / BAL, LIME, "queue loop", "2,000", t_bal15 + 0.9))
figs["Cost"] = "\n".join(co)

# ---------- Card 16, a second way: carry the level number down ----------
C = 16
PRE = [e[0] for e in depth_first_trace(TREE)]
assert PRE == [40, 25, 35, 10, 60, 50, 75, 80]
tv = [at(C, "forty", default=9.0), at(C, "twenty five", default=9.8), at(C, "thirty five", default=10.6),
      at(C, "ten", default=11.4), at(C, "sixty", default=12.8), at(C, "fifty", default=13.6), at(C, "seventy five", default=14.4), at(C, "eighty", default=15.4)]
t_left = at(C, "left side", default=3.2)
t_before = at(C, "Left always", default=17.0)
BKY = [174 + 25 * k for k in range(4)]
df = [tree("dim")]
for k, v in enumerate(PRE):
    df.append(g("pop", tv[k], node(v, "hit")))
hops = []
for k in range(1, len(PRE)):
    (x0, y0), (x1, y1) = POS[PRE[k - 1]], POS[PRE[k]]
    hops.append((tv[k] - 0.3, x0 - x1, y0 - y1))
x_s, y_s = POS[PRE[-1]]
ring = f'<circle cx="{x_s:g}" cy="{y_s}" r="{R + 5}" fill="none" stroke="{LW}" stroke-width="3"/>'
t_walk = at(C, "Walk down", default=2.5)
df.append(g("out", tv[-1] + 0.7, g("fade", t_walk, walk(ring, hops))))
df.append(g("fade", at(C, "passing", default=5.0), txt(352, 22, "level goes along", 13, LIME, anchor="end", extra=' font-weight="600"')))
for lv in range(4):
    df.append(txt(8, BKY[lv] + 16, f"level {lv + 1}", 12, MUT, anchor="start", cls="fade", d=t_left))
    df.append(g("fade", t_left, f'<rect x="60" y="{BKY[lv] - 2}" width="{OW * 3 + OG * 2 + 8 + 6}" height="{OW}" rx="6" fill="none" stroke="{MID}" stroke-width="1.5"/>'))
SLOTS = {}
for lv, vals in enumerate(LEVELS):
    for i, v in enumerate(vals):
        SLOTS[v] = (66 + i * (OW + OG + 2), BKY[lv] - 1)
for k, v in enumerate(PRE):
    x, y = SLOTS[v]
    df.append(g("pop", tv[k] + 0.15, cell(x, y, OW, OW - 2, v, "hit", 13)))
df.append(g("fade", t_before, txt(262, 232, "left before right", 14, LIME, extra=' font-weight="600"') + txt(262, 252, "keeps each list in order", 13, LW)))
figs["DepthFirst"] = "\n".join(df)

# ---------- Card 17, watch out: a chain two thousand deep ----------
C = 17
t_calls = at(C, "calls itself", default=1.5)
t_need = at(C, "two thousand nested", default=5.0)
t_limit = at(C, "limit", default=8.5)
t_err = at(C, "recursion error", default=11.0)
t_loop17 = at(C, "queue loop", default=14.0)
SX, SW, SH, SG = 20, 120, 16, 3
n_fr = 10
sy = lambda k: 262 - (k + 1) * (SH + SG)                    # frame k grows upward
td = []
step = (t_err - t_calls - 0.4) / n_fr
for k in range(n_fr):
    over = k >= 5
    td.append(g("pop", t_calls + step * k, f'<rect x="{SX}" y="{sy(k)}" width="{SW}" height="{SH}" rx="4" fill="{CORAL if over else LIME}"/>'
                f'<text x="{SX + SW / 2}" y="{sy(k) + 12}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{INK if over else G}">visit(node, d)</text>'))
td.append(g("fade", t_limit, f'<path d="M{SX - 8} {sy(4) - 1.5} H{SX + SW + 8}" stroke="{LW}" stroke-width="2" stroke-dasharray="5 4"/>'
            + txt(SX + SW + 14, sy(4) + 4, "limit: about 1,000", 13, LW, anchor="start", extra=' font-weight="600"')))
counts = [f"{200 * (k + 1):,}" for k in range(n_fr)]
td.append(txt(SX + SW + 14, 36, "nested calls", 13, MUT, anchor="start", cls="fade", d=t_calls))
td.append(swap_text(SX + SW + 14, 66, counts, [t_calls + step * k + 0.1 for k in range(n_fr)], fs=26, fill=LW, final_fill=CORAL, anchor="start", code=True))
td.append(g("pop", t_err, f'<g class="shake" style="--d:{t_err + 0.5:.2f}s"><rect x="172" y="104" width="172" height="34" rx="10" fill="{CORAL}"/>'
            f'<text x="258" y="127" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{INK}">RecursionError</text></g>'))
td.append(g("up", t_loop17, f'<rect x="172" y="206" width="180" height="54" rx="12" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
            f'<text x="262" y="229" text-anchor="middle" font-size="14" fill="{LW}">queue loop</text>'
            f'<text x="262" y="250" text-anchor="middle" font-size="15" font-weight="600" fill="{LIME}">0 nested calls ✓</text>'))
td.append(txt(SX + SW / 2, 284, "chain of 2000 nodes", 13, MUT, cls="fade", d=t_need))
figs["TooDeep"] = "\n".join(td)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
