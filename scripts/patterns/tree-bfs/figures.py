"""Generate the tree-bfs short's figures (inner SVG only, no braces).

    python3 -I scripts/patterns/tree-bfs/figures.py src/components/shorts/figures/tree-bfs

The traces come from the tested module tree_bfs.py. The walk timings come from the narration's
word timings (public/shorts/tree-bfs/audio/manifest.json) when it exists.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from tree_bfs import (example_tree, bfs_trace, preorder, right_chain, right_view, level_order,  # noqa: E402
                      level_averages, zigzag, first_leaf_taken, min_depth, full_tree, max_queue)

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "tree-bfs", "audio", "manifest.json")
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

def code_window(lines, y0=6, h=None, fs=13, lh=19, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (44 + (len(lines) - 1) * lh + 14)
    assert y0 + h <= 294, ("code window too tall", y0 + h)
    hl_d = hl_d if hl_d is not None else d0 + 0.1 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl_d:.2f}s" x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

# ---------- the example tree and its layout ----------
TREE = example_tree()
LEVELS = level_order(TREE)
assert LEVELS == [[5], [2, 9], [7, 4, 6, 1], [3, 8]]
LY = [28, 68, 108, 148]   # level centres
R = 15                    # node radius
POS, PARENT, DEPTH = {}, {}, {}

def _layout(n, d, slot, parent):
    if n is None:
        return
    POS[n.val] = (8 + (slot + 0.5) * 344 / 2 ** d, LY[d])
    PARENT[n.val], DEPTH[n.val] = parent, d
    _layout(n.left, d + 1, 2 * slot, n.val)
    _layout(n.right, d + 1, 2 * slot + 1, n.val)

_layout(TREE, 0, 0, None)
ORDER = [v for lv in LEVELS for v in lv]          # level order, also the arrival order on the queue tape
NODE_STYLE = {"dim": (P, MUT, MID), "on": (LW, G, LW), "hit": (LIME, G, LIME), "bad": (CORAL, INK, CORAL)}

def node(v, state="on", ring=None):
    x, y = POS[v]
    fill, ink, stroke = NODE_STYLE[state]
    r = f'<circle cx="{x:g}" cy="{y}" r="{R + 4}" fill="none" stroke="{ring}" stroke-width="2.5"/>' if ring else ""
    return (f'{r}<circle cx="{x:g}" cy="{y}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 5.5:g}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{ink}">{v}</text>')

def edges(color=MID, only=None):
    out = []
    for v, p in PARENT.items():
        if p is None or (only and v not in only):
            continue
        (x1, y1), (x2, y2) = POS[p], POS[v]
        out.append(f'<line x1="{x1:g}" y1="{y1}" x2="{x2:g}" y2="{y2}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>')
    return "\n".join(out)

def tree(state="on", cls=None, d=0.0):
    body = edges() + "\n" + "\n".join(node(v, state) for v in ORDER)
    return g(cls, d, body) if cls else body

def band(level, color=LIME):
    y = LY[level] - 19
    return f'<rect x="8" y="{y}" width="344" height="38" rx="10" fill="{P}" stroke="{color}" stroke-width="1.5"/>'

# ---------- the queue tape, the output lists and a timeline of the level loop ----------
TX0, TS, TW, TY, TH = 56, 33, 29, 184, 30      # tape: first x, step, cell width, y, height
def slot_x(i):
    return TX0 + i * TS

OX0, OW, OG, OGAP, OY = 56, 24, 3, 12, 242      # output lists: x, cell width, cell gap, group gap, y
OUT_X = {}
_x = OX0
for lv in LEVELS:
    for v in lv:
        OUT_X[v] = _x
        _x += OW + OG
    _x += OGAP - OG
OUT_END = _x - OGAP

def tape_slots(d=0.1):
    body = "\n".join(f'<rect x="{slot_x(i)}" y="{TY}" width="{TW}" height="{TH}" rx="6" fill="none" stroke="{MID}" stroke-width="1.5"/>' for i in range(9))
    return g("fade", d, body + txt(8, TY + 13, "queue", 13, MUT, anchor="start"))

def group_box(lv_index, d=None):
    lv = LEVELS[lv_index]
    x0 = OUT_X[lv[0]] - 3
    w = len(lv) * (OW + OG) + 3
    body = f'<rect x="{x0}" y="{OY - 3}" width="{w}" height="{OW + 6}" rx="8" fill="{P}"/>'
    return g("fade", d, body) if d is not None else body

def scene(times, until=None, levels=True, pre=(), out_label="lists", status=None, tape_d=0.1, end_t=None):
    """times: event index -> time for the bfs_trace events to animate. Events with index in pre
    are shown already done. until: last event index drawn. Returns svg parts."""
    ev = bfs_trace(TREE)
    until = len(ev) - 1 if until is None else until
    parts = [tree("dim")]
    t_add, t_take = {}, {}
    lv_starts = []           # (time, level index, size)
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
    t_add[5] = None if 0 in pre else times["root"]
    # level bands behind the tree: a band lights at its level's start and goes out at the next one
    bands = []
    for j, (t, lv, size) in enumerate(lv_starts):
        nxt = lv_starts[j + 1][0] if j + 1 < len(lv_starts) else None
        if not levels:
            break
        if nxt is not None and t is None and lv_starts[j + 1][0] is None:
            continue                       # a past level, already out
        el = band(lv) if t is None else g("fade", t, band(lv))
        if nxt is not None:
            el = g("out", nxt - 0.05, el)
        bands.append(el)
    parts = bands + parts
    # tree node states: queued (bright) then taken (lime)
    for v in ORDER:
        if v in t_add:
            ta = t_add[v]
            parts.append(node(v, "on") if ta is None else g("fade", ta, node(v, "on")))
        if v in t_take:
            tt = t_take[v]
            parts.append(node(v, "hit") if tt is None else g("pop", tt, node(v, "hit")))
    # tape
    parts.append(tape_slots(tape_d))
    for i, v in enumerate(ORDER):
        if v not in t_add:
            continue
        x = slot_x(i)
        el = cell(x, TY, TW, TH, v, "on", 14)
        ta = t_add[v]
        el = el if ta is None else g("pop", ta, el)
        if v in t_take:
            tt = t_take[v]
            if tt is None:
                continue                   # left before this card
            el = g("out", tt, el)
        parts.append(el)
    # front pointer below the tape: at the slot of the next node to take
    takes = [t_take[v] for v in ORDER if v in t_take]
    done0 = sum(1 for t in takes if t is None)
    live = [t for t in takes if t is not None]
    fx = slot_x(done0 + len(live)) + TW / 2
    tri = f'<path d="M{fx:g} {TY + TH + 4} l-7 10 h14 z" fill="{LIME}"/>'
    ptr_el = g("fade", tape_d, walk(tri, [(t + 0.15, -TS, 0) for t in live]))
    parts.append(g("out", end_t, ptr_el) if end_t else ptr_el)   # an empty queue has no front
    # level size, under the queue label
    if levels and lv_starts:
        shown = [x for x in lv_starts if x[0] is not None] or lv_starts[-1:]
        vals = [f"size {s}" for _, _, s in shown]
        ts = [t if t is not None else 0.0 for t, _, _ in shown]
        sz = swap_text(8, TY + 28, vals, ts, fs=13, fill=LIME, anchor="start")
        parts.append(g("out", end_t, sz) if end_t else sz)
    # output lists
    parts.append(txt(8, OY + 17, out_label, 13, MUT, anchor="start"))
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

figs = {}

# ---------- Cover: the tree lit level by level, the queue below ----------
cov = []
for lv in range(4):
    cov.append(g("fade", 0.2 + 0.35 * lv, band(lv)))
cov.append(edges())
for lv, vals in enumerate(LEVELS):
    for v in vals:
        cov.append(g("pop", 0.3 + 0.35 * lv, node(v, "hit")))
cov.append(txt(8, TY + 20, "order", 13, MUT, anchor="start"))
for i, v in enumerate(ORDER):
    cov.append(g("pop", 1.7 + 0.08 * i, cell(slot_x(i), TY, TW, TH, v, "on", 14)))
cov.append(caption("One level at a time, with a queue.", 2.6, y=250))
figs["Cover"] = "\n".join(cov)

# ---------- Card 2: the question ----------
C2 = 2
t_nine = at(C2, "nine", default=1.6)
t_top = at(C2, "top", default=4.0)
q = []
for lv in range(4):
    q.append(g("fade", t_top + 0.5 * lv, band(lv, MID)))
    q.append(txt(14, LY[lv] + 5, str(lv + 1), 13, MUT, cls="fade", d=t_top + 0.5 * lv))
q.append(g("fade", 0.2, edges()))
for lv, vals in enumerate(LEVELS):
    for v in vals:
        q.append(g("pop", 0.3 + 0.2 * lv, node(v, "on")))
q.append(g("up", t_top + 2.2,
           f'<rect x="20" y="214" width="320" height="44" rx="12" fill="{P}"/>'
           f'<text x="180" y="242" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{LW}">[?] [? ?] [? ? ? ?] [? ?]</text>'))
q.append(caption("Top to bottom, left to right.", t_top + 2.8, y=286))
figs["TheQuestion"] = "\n".join(q)

# ---------- Card 3: pre-order mixes the levels ----------
C3 = 3
PRE = preorder(TREE)
assert PRE == [5, 2, 7, 4, 9, 6, 3, 1, 8]
t_v0 = at(C3, "visits", default=2.0)
t_seven = at(C3, "seven", default=7.0)
t_nine3 = at(C3, "nine", default=8.5)
t_mixed = at(C3, "mixed", default=10.5)
STEP3 = min(0.55, (t_seven - 0.3 - t_v0) / (len(PRE) - 1))
tv = [t_v0 + STEP3 * k for k in range(len(PRE))]
dp = [tree("on")]
for k, v in enumerate(PRE):
    dp.append(g("pop", tv[k], node(v, "hit")))
# a ring follows the visiting order
x_end, y_end = POS[PRE[-1]]
hops = []
for k in range(1, len(PRE)):
    (x0, y0), (x1, y1) = POS[PRE[k - 1]], POS[PRE[k]]
    hops.append((tv[k] - 0.3, x0 - x1, y0 - y1))
ring = f'<circle cx="{x_end:g}" cy="{y_end}" r="{R + 5}" fill="none" stroke="{LW}" stroke-width="3"/>'
dp.append(g("out", tv[-1] + 0.6, g("fade", tv[0] - 0.3, walk(ring, hops))))
# visiting order with each node's level below it
dp.append(txt(8, 196, "visits", 13, MUT, anchor="start", cls="fade", d=t_v0))
dp.append(txt(8, 232, "level", 13, MUT, anchor="start", cls="fade", d=t_v0))
for k, v in enumerate(PRE):
    x = 60 + k * 32
    dp.append(g("pop", tv[k], cell(x, 176, 28, 28, v, "on", 14)))
    dp.append(txt(x + 14, 232, str(DEPTH[v] + 1), 14, LW, extra=' font-weight="600"', cls="fade", d=tv[k]))
k7, k9 = PRE.index(7), PRE.index(9)
dp.append(g("pop", t_seven, cell(60 + k7 * 32, 176, 28, 28, 7, "bad", 14)))
dp.append(g("pop", t_seven, node(7, "bad")))
dp.append(g("fade", t_nine3, f'<rect x="{60 + k9 * 32 - 3}" y="173" width="34" height="34" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
dp.append(g("fade", t_nine3, f'<path d="M{60 + k7 * 32 + 14} 208 v6 H{60 + k9 * 32 + 14} v-6" fill="none" stroke="{CORAL}" stroke-width="2"/>'))
dp.append(caption("Level 3 comes before level 2 is done.", t_mixed, y=272, color=CORAL))
figs["DeepFirst"] = "\n".join(dp)

# ---------- Card 4: who should go next? ----------
C4 = 4
t_five4 = at(C4, "five", default=1.6)
t_two4 = at(C4, "two", default=2.2)
t_kids = at(C4, "seven", default=4.0)
t_wait = at(C4, "nine", default=5.5)
t_line = at(C4, "line", default=8.0)
wn = [tree("dim")]
wn.append(g("pop", t_five4, node(5, "hit")))
wn.append(g("pop", t_two4, node(2, "hit")))
wn.append(g("fade", 0.3, node(9, "on")))
wn.append(g("pop", t_kids, node(7, "on")))
wn.append(g("pop", t_kids + 0.2, node(4, "on")))
x9, y9 = POS[9]
wn.append(g("fade", t_wait, f'<circle cx="{x9:g}" cy="{y9}" r="{R + 5}" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
            + txt(x9 + 26, y9 - 22, "waiting", 13, LIME, anchor="middle", extra=' font-weight="600"')))
wn.append(txt(8, 196, "written", 13, MUT, anchor="start", cls="fade", d=t_five4))
wn.append(g("pop", t_five4, cell(70, 178, 28, 28, 5, "hit", 14)))
wn.append(g("pop", t_two4, cell(102, 178, 28, 28, 2, "hit", 14)))
wn.append(g("up", t_line,
            f'<rect x="40" y="222" width="280" height="48" rx="12" fill="{P}"/>'
            f'<text x="180" y="252" text-anchor="middle" font-size="16" font-weight="600" fill="{LW}">Next: <tspan class="code">9</tspan> or <tspan class="code">7</tspan> ?</text>'))
figs["WhoNext"] = "\n".join(wn)

# ---------- Card 6: the queue idea ----------
C6 = 6
t_line6 = at(C6, "line", default=2.5)
t_front = at(C6, "front", default=3.6)
t_back = at(C6, "back", default=4.5)
t_start6 = at(C6, "Start", default=5.0)
t_take6 = at(C6, "Take", 2, default=6.5)
t_add6 = [at(C6, "two", default=8.4), at(C6, "nine", default=8.9)]
times6 = {idx("level", nth=0): t_start6, idx("take", 5): t_take6, idx("add", 2): t_add6[0], idx("add", 9): t_add6[1], "root": t_start6}
qi = scene(times6, until=idx("add", 9), levels=False, out_label="written", tape_d=t_line6)
qi.append(g("fade", t_front, f'<path d="M{TX0 - 6} {TY - 8} h40" stroke="{LIME}" stroke-width="2" fill="none"/>'
            + txt(TX0 + 40, TY - 4, "take from the front", 13, LIME, anchor="start", extra=' font-weight="600"')))
qi.append(g("fade", t_back, txt(352, TY - 4, "add to the back", 13, LW, anchor="end", extra=' font-weight="600"')))
qi.append(caption("Five out. Its children in.", t_add6[1] + 0.6))
figs["QueueIdea"] = "\n".join(qi)

# ---------- Card 7: older nodes leave first ----------
C7 = 7
t_take2 = at(C7, "take", default=1.8)
t_add7 = [at(C7, "seven", default=2.6), at(C7, "four", default=3.1)]
t_behind = at(C7, "behind", default=4.6)
t_leaves = at(C7, "leaves", default=6.0)
t_done7 = at(C7, "done", default=7.4)
pre7 = set(range(idx("add", 9) + 1))
times7 = {idx("level", nth=1): t_take2 - 0.1, idx("take", 2): t_take2, idx("add", 7): t_add7[0], idx("add", 4): t_add7[1],
          idx("take", 9): t_leaves - 0.1, idx("add", 6): t_done7 - 0.2, idx("add", 1): t_done7 + 0.15}
of = scene(times7, until=idx("add", 1), levels=False, pre=pre7, out_label="written")
i9 = ORDER.index(9)
of.append(g("out", t_leaves - 0.2, g("fade", t_behind,
          f'<rect x="{slot_x(i9) - 3}" y="{TY - 3}" width="{TW + 6}" height="{TH + 6}" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
          + txt(slot_x(i9) + TW / 2, TY - 8, "older", 13, LIME, extra=' font-weight="600"'))))
of.append(caption("Level 2 leaves before level 3.", t_done7 + 0.6))
figs["OlderFirst"] = "\n".join(of)

# ---------- Card 8: the queue's size marks the level ----------
C8 = 8
t_starts8 = at(C8, "When", default=1.8)
t_two8 = at(C8, "two", 2, default=5.0)
t_take8 = at(C8, "take", default=5.6)
t_wait8 = at(C8, "wait", default=7.0)
t_four8 = at(C8, "four", default=9.0)
pre8 = set(range(idx("add", 9) + 1))
L2 = idx("level", nth=1)
times8 = {L2: t_starts8, idx("take", 2): t_take8, idx("add", 7): t_take8 + 0.35, idx("add", 4): t_take8 + 0.6,
          idx("take", 9): t_take8 + 1.0, idx("add", 6): t_take8 + 1.35, idx("add", 1): t_take8 + 1.6,
          idx("level", nth=2): t_four8}
ls = scene(times8, until=idx("level", nth=2), pre=pre8)
def bracket(i0, n, label, d, t_out=None, color=LIME):
    x0, x1 = slot_x(i0), slot_x(i0 + n - 1) + TW
    body = (f'<path d="M{x0} {TY - 4} v-6 H{x1} v6" fill="none" stroke="{color}" stroke-width="2"/>'
            + txt((x0 + x1) / 2, TY - 14, label, 13, color, extra=' font-weight="600"'))
    el = g("fade", d, body)
    return g("out", t_out, el) if t_out else el
ls.append(bracket(1, 2, "level 2", t_two8, t_four8 - 0.1))
ls.append(g("out", t_four8 - 0.1, g("fade", t_wait8, "".join(
    f'<rect x="{slot_x(i) - 2}" y="{TY - 2}" width="{TW + 4}" height="{TH + 4}" rx="7" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3"/>' for i in range(3, 7)))))
ls.append(bracket(3, 4, "level 3", t_four8))
ls.append(caption("The size at the start is the level.", t_four8 + 0.8))
figs["LevelSize"] = "\n".join(ls)

# ---------- Card 9: the whole walk, synced to the narration ----------
C9 = 9
WORD = {5: "five", 2: "two", 9: "nine", 7: "seven", 4: "four", 6: "six", 1: "one", 3: "three", 8: "eight"}
DEF9 = {}
times9 = {}
_dt = 0.9
_t = 1.5
for k, e in enumerate(EV):           # default times, then the spoken word for each event
    _t += _dt
    DEF9[k] = _t
for k, e in enumerate(EV):
    if e[0] == "add":
        times9[k] = at(C9, WORD[e[1]], 1, default=DEF9[k])
    elif e[0] == "take":
        times9[k] = at(C9, "out", default=DEF9[k]) if e[1] == 5 else at(C9, WORD[e[1]], 2, default=DEF9[k])
times9["root"] = at(C9, "Five", default=2.0)
for k, e in enumerate(EV):            # a level starts just before its first take
    if e[0] == "level":
        times9[k] = times9["root"] if k == 0 else times9[k + 1] - 0.15
t_empty = at(C9, "empty", default=times9[len(EV) - 1] + 1.0)
# order of events must hold
seq = [times9["root"]] + [times9[k] for k in range(1, len(EV)) if EV[k][0] != "level"]
assert all(a < b for a, b in zip(seq, seq[1:])), seq
wk = scene(times9, end_t=t_empty)
wk.append(caption("Four levels, queue empty.", t_empty + 0.2))
figs["Walk"] = "\n".join(wk)

# ---------- Card 10: the cost ----------
C10 = 10
t_grows = at(C10, "grows", default=2.5)
t_wide = at(C10, "widest", default=7.0)
t_half = at(C10, "half", default=10.0)
co = [txt(180, 24, "9 nodes: each joins once, leaves once", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2)]
for i, v in enumerate(ORDER):
    x = 24 + i * 36
    co.append(g("pop", 0.4 + 0.12 * i, cell(x, 36, 30, 30, v, "on", 14)))
    co.append(g("fade", 1.6 + 0.12 * i, cell(x, 36, 30, 30, v, "off", 14)))
co.append(txt(180, 90, "9 joins + 9 leaves = 18 queue steps", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_grows))
co.append(txt(180, 110, "n nodes: 2n steps", 13, MUT, cls="fade", d=t_grows + 0.3))
FULL = full_tree(4)
FL = level_order(FULL)
assert [len(x) for x in FL] == [1, 2, 4, 8] and max_queue(FULL) == 8
fy = [140, 168, 196, 224]
fpos = {}
for d, lv in enumerate(FL):
    for i, v in enumerate(lv):
        fpos[v] = (8 + (i + 0.5) * 344 / 2 ** d, fy[d])
fe = []
for d in range(1, 4):
    for i, v in enumerate(FL[d]):
        px, py = fpos[FL[d - 1][i // 2]]
        x, y = fpos[v]
        fe.append(f'<line x1="{px:g}" y1="{py}" x2="{x:g}" y2="{y}" stroke="{MID}" stroke-width="2"/>')
fn = []
for d, lv in enumerate(FL):
    for v in lv:
        x, y = fpos[v]
        fn.append(f'<circle cx="{x:g}" cy="{y}" r="9" fill="{LW}"/>')
co.append(g("fade", t_wide - 0.4, "\n".join(fe + fn)))
co.append(g("fade", t_wide, f'<rect x="10" y="{fy[3] - 15}" width="340" height="30" rx="10" fill="none" stroke="{LIME}" stroke-width="2"/>'
            + "".join(f'<circle cx="{fpos[v][0]:g}" cy="{fy[3]}" r="9" fill="{LIME}"/>' for v in FL[3])))
co.append(txt(180, 262, "the queue holds up to 8 of these 15", 14, LW, extra=' font-weight="600"', cls="fade", d=t_half))
co.append(caption("Time grows with n. Space with the widest level.", t_half + 1.0, y=288))
figs["Cost"] = "\n".join(co)

# ---------- Code cards (must match tree_bfs.py line for line) ----------
t_note = at(11, "size", default=4.0)
t_kids11 = at(11, "children", default=8.5)
figs["CodeLevels"] = code_window([
    (0, [("def ", K), ("level_order(root):", W)]),
    (1, [("levels = []", W)]),
    (1, [("queue = deque([root] ", W), ("if ", K), ("root ", W), ("else ", K), ("[])", W)]),
    (1, [("while ", K), ("queue:", W)]),
    (2, [("level = []", W)]),
    (2, [("for ", K), ("_ ", W), ("in ", K), ("range(len(queue)):", LIME)]),
    (3, [("node = queue.popleft()", LIME)]),
    (3, [("level.append(node.val)", W)]),
    (3, [("for ", K), ("child ", W), ("in ", K), ("node.left, node.right:", W)]),
    (4, [("if ", K), ("child:", W)]),
    (5, [("queue.append(child)", LIME)]),
    (2, [("levels.append(level)", W)]),
    (1, [("return ", K), ("levels", W)]),
], hl=(5, 6, 10), hl_d=t_note)

t_index = at(14, "index", default=5.0)
figs["CodeRight"] = code_window([
    (0, [("def ", K), ("right_view(root):", W)]),
    (1, [("view = []", W)]),
    (1, [("queue = deque([root] ", W), ("if ", K), ("root ", W), ("else ", K), ("[])", W)]),
    (1, [("while ", K), ("queue:", W)]),
    (2, [("size = len(queue)", LIME)]),
    (2, [("for ", K), ("i ", W), ("in ", K), ("range(size):", W)]),
    (3, [("node = queue.popleft()", W)]),
    (3, [("if ", K), ("i == size - 1:", LIME)]),
    (4, [("view.append(node.val)", LIME)]),
    (3, [("for ", K), ("child ", W), ("in ", K), ("node.left, node.right:", W)]),
    (4, [("if ", K), ("child:", W)]),
    (5, [("queue.append(child)", W)]),
    (1, [("return ", K), ("view", W)]),
], hl=(4, 7, 8), hl_d=t_index)

# ---------- Card 12: the right side view, and a shortcut that misses ----------
C12 = 12
RV = right_view(TREE)
CH = right_chain(TREE)
assert RV == [5, 9, 1, 8] and CH == [5, 9, 1]
t_one12 = at(C12, "one", default=2.5)
t_follow = at(C12, "follow", default=4.5)
t_gives = at(C12, "gives", default=5.5)
t_stops = at(C12, "stops", default=7.0)
t_misses = at(C12, "misses", default=8.0)
rs = [tree("on")]
# sight lines from the right, one per level, to the last node
for lv, vals in enumerate(LEVELS):
    x, y = POS[vals[-1]]
    rs.append(g("fade", t_one12 + 0.25 * lv,
                f'<path d="M352 {y} H{x + R + 4:g}" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4" fill="none"/>'))
# following right children: 5, 9, 1, then nothing
tc = [t_gives + 0.35 * k for k in range(3)]
for k, v in enumerate(CH):
    rs.append(g("pop", tc[k], node(v, "hit")))
x1_, y1_ = POS[1]
rs.append(g("fade", t_stops, f'<path d="M{x1_ + 10:g} {y1_ + 11} l10 12" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="3 3" fill="none"/>'
            + txt(x1_ + 28, y1_ + 30, "✗", 18, CORAL, extra=' font-weight="600"')))
rs.append(g("pop", t_misses, node(8, "bad", ring=CORAL)))
rs.append(txt(8, 196, "right children only", 13, MUT, anchor="start", cls="fade", d=t_follow))
for k, v in enumerate(CH):
    rs.append(g("pop", tc[k], cell(196 + k * 32, 180, 28, 26, v, "hit", 14)))
rs.append(g("pop", t_stops, cell(196 + 3 * 32, 180, 28, 26, "✗", "bad", 14)))
rs.append(txt(8, 236, "seen from the right", 13, MUT, anchor="start", cls="fade", d=t_misses))
for k, v in enumerate(RV):
    rs.append(g("pop", t_misses + 0.15 * k, cell(196 + k * 32, 220, 28, 26, v, "bad" if v == 8 else "on", 14)))
rs.append(caption("Eight is on view, but not a right child.", t_misses + 1.2, y=282))
figs["RightSide"] = "\n".join(rs)

# ---------- Card 13: keep the last node of each level ----------
C13 = 13
t_run = at(C13, "Run", default=2.0)
t_lbl = at(C13, "Level by", default=9.0)      # "Level by level"
t_view13 = [at(C13, "five", default=10.0), at(C13, "nine", default=10.5), at(C13, "one", 2, default=11.0), at(C13, "eight", default=11.5)]
t_end13 = t_lbl - 0.2
STEP13 = (t_end13 - t_run) / (len(EV) - 1)
times13 = {k: t_run + STEP13 * k for k in range(len(EV))}
times13["root"] = t_run - 0.3
rw = scene(times13, end_t=t_end13 + 0.4, out_label="levels")
# the last node of each level is kept: ringed in the tree and in its list as it is taken
lasts = [lv[-1] for lv in LEVELS]
assert lasts == RV
take_t = {e[1]: times13[k] for k, e in enumerate(EV) if e[0] == "take"}
for v in lasts:
    x, y = POS[v]
    rw.append(g("fade", take_t[v] + 0.1, f'<circle cx="{x:g}" cy="{y}" r="{R + 4}" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
    rw.append(g("fade", take_t[v] + 0.2, f'<rect x="{OUT_X[v] - 2}" y="{OY - 2}" width="{OW + 4}" height="{OW + 4}" rx="7" fill="none" stroke="{LW}" stroke-width="2"/>'))
# on the spoken numbers: a sight line from the right, and the view grows
for k, v in enumerate(RV):
    x, y = POS[v]
    rw.append(g("fade", t_view13[k], f'<path d="M352 {y} H{x + R + 5:g}" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 4" fill="none"/>'))
views = ["view: " + ", ".join(map(str, RV[:k + 1])) for k in range(len(RV))]
rw.append(swap_text(180, 290, views, t_view13, fs=15, fill=LIME))
figs["RightWalk"] = "\n".join(rw)

# ---------- Card 15: where it shows up ----------
AV = level_averages(TREE)
ZZ = zigzag(TREE)
assert AV == [5, 5.5, 4.5, 5.5] and ZZ == [[5], [9, 2], [7, 4, 6, 1], [8, 3]]
assert first_leaf_taken(TREE) == 7 and min_depth(TREE) == 3
t_avg = at(15, "average", default=1.8)
t_min = at(15, "minimum", default=5.0)
t_zz = at(15, "zigzag", default=8.0)

def panel(y, title, body, d):
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="90" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')

def fmt(a):
    return f"{a:g}"

# averages: one chip per level
LV_SUM = [sum(lv) for lv in LEVELS]
av_body = "".join(cell(22 + k * 62, 38, 54, 28, fmt(a), "on", 14) for k, a in enumerate(AV))
av_body += "".join(txt(49 + k * 62, 84, f"{s} ÷ {len(lv)}", 13, MUT, extra=' class="code"') for k, (s, lv) in enumerate(zip(LV_SUM, LEVELS)))
assert [s / len(lv) for s, lv in zip(LV_SUM, LEVELS)] == AV
# minimum depth: take order, stop at the first leaf
take_order = [e[1] for e in EV if e[0] == "take"]
stop = take_order.index(7)
md_body = "".join(cell(22 + i * 34, 132, 30, 28, v, "hit" if v == 7 else ("on" if i < stop else "off"), 14) for i, v in enumerate(take_order[:stop + 3]))
md_body += f'<text x="340" y="151" text-anchor="end" font-size="14" font-weight="600" fill="{LIME}">leaf: depth 3</text>'
# zigzag: levels with alternating directions
zx, zz_body = 22, ""
for k, lv in enumerate(ZZ):
    x_start = zx
    for v in lv:
        zz_body += cell(zx, 222, 24, 28, v, "on", 14)
        zx += 27
    x_end = zx - 3
    if k % 2 == 0:   # left to right
        zz_body += f'<path d="M{x_start} 260 H{x_end} m-6 -4 l6 4 l-6 4" fill="none" stroke="{LIME}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    else:
        zz_body += f'<path d="M{x_end} 260 H{x_start} m6 -4 l-6 4 l6 4" fill="none" stroke="{LIME}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    zx += 14
assert zx <= 352, zx
figs["Variants"] = "\n".join([
    panel(4, "Average each level", av_body, t_avg),
    panel(98, "Minimum depth: stop at the first leaf", md_body, t_min),
    panel(192, "Zigzag: flip every other level", zz_body, t_zz),
])

# ---------- Card 16: spot it ----------
items = ["A tree, read top to bottom", "Levels, rows or depth", "The nearest or shallowest node", "A side view or a per-level answer"]
t_look = at(16, "Look", default=1.6)
t_ask = at(16, "Do", default=7.0)
sp = []
for k, it in enumerate(items):
    y = 14 + k * 50
    sp.append(f'<g class="up" style="--d:{t_look + 0.4 * k:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:{t_ask:.2f}s"><rect x="8" y="222" width="344" height="62" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="246" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="270" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">Do I need one whole level first?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
