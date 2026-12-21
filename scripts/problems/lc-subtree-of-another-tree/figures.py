"""Generate the lc-subtree-of-another-tree short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-subtree-of-another-tree/figures.py src/components/shorts/figures/lc-subtree-of-another-tree
Walk timings come from the narration's word timings (public/shorts/lc-subtree-of-another-tree/audio/manifest.json).
Traces and code come from the tested module solution.py.
"""
import json, os, re, sys
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (Node, build, paths_of, trace_find_run, trace_pairs, trace_sized, trace_sweep, work_each,  # noqa: E402
                      work_lists, work_sized, write_out)

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-subtree-of-another-tree", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []
WARN = []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(title, phrase, n=1, default=None, end=False):
    """Start (or end) time of the n-th spoken occurrence of a phrase on the card whose narration starts with title."""
    for c in MAN:
        if c["text"].startswith(title):
            toks = [norm(w) for w in c["text"].split()]
            if len(toks) != len(c["words"]):
                break
            p = [norm(w) for w in phrase.split()]
            hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
            if len(hits) >= n:
                i = hits[n - 1]
                return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]
            break
    if default is None:
        raise KeyError((title, phrase, n))
    if MAN:
        WARN.append((title, phrase, n))
    return default


def speech_end(title, default=14.0):
    for c in MAN:
        if c["text"].startswith(title):
            return c["words"][-1][1]
    return default


def increasing(ts, gap=0.25):
    out = []
    for t in ts:
        out.append(max(t, out[-1] + gap) if out else t)
    return out


# ---------- helpers (from the two-pointers, tree-dfs and lc-reverse-linked-list templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def cls_g(inner, cls, d):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def life(inner, t_in, t_out=None, cls="fade"):
    out = cls_g(inner, cls, t_in)
    return cls_g(out, "out", t_out) if t_out is not None else out


def panel(y=232, h=40, d=0.3, x=8, w=344):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", code=False, fills=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    c = "fade code" if code else "fade"
    # a message with less than 0.7 s before the next is dropped: the next one says it
    keep = [k for k in range(len(values)) if k + 1 == len(values) or times[k + 1] - times[k] >= 0.7]
    values = [values[k] for k in keep]
    times = [times[k] for k in keep]
    fills = [fills[k] for k in keep] if fills else None
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def walk(inner, path, times):
    """inner is drawn at path[-1]. It starts at path[0] and hops to path[k] at times[k - 1]."""
    out = inner
    for k in range(len(path) - 1, 0, -1):
        (x0, y0), (x1, y1) = path[k - 1], path[k]
        dx, dy = x0 - x1, y0 - y1
        if dx == 0 and dy == 0:
            continue
        out = f'<g class="move" style="--d:{times[k - 1]:.2f}s;--dx:{dx:.1f}px;--dy:{dy:.1f}px">{out}</g>'
    return out


def ring(x, y, color=LIME, r=19, w=3):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/>'


def code_window(lines, y0=10, h=None, fs=13, lh=24, d0=0.2, under=(), w=344, x0=8):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="{x0 + 18}" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="{x0 + 32}" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="{x0 + 46}" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{x0 + 14 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- trees ----------
Geo = namedtuple("Geo", "cx y0 dy dxs r fs sx sdy sr")
A = {"": 5, "L": 3, "R": 8, "LL": 1, "LR": 4}     # the example tree
B = {"": 5, "L": 3, "R": 8, "LL": 1, "LR": 6}     # the same, with the last leaf changed
NODE_STYLE = {"on": (LW, G), "path": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK), "panel": (P, LW)}


def pos(path, geo):
    x = geo.cx
    for i, ch in enumerate(path):
        x += (-1 if ch == "L" else 1) * geo.dxs[i]
    return x, geo.y0 + len(path) * geo.dy


def stub(path, geo):
    """Where the empty spot at path is drawn: below its parent."""
    px, py = pos(path[:-1], geo)
    return px + (-1 if path[-1] == "L" else 1) * geo.sx, py + geo.sdy


def where(tree, path, geo):
    return pos(path, geo) if path in tree else stub(path, geo)


def empties(tree):
    return [p + s for p in sorted(tree, key=len) for s in "LR" if p + s not in tree]


def edge_line(a, b, color=MUT, w=2, cls="", d=None, dash=False):
    at_ = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    da = ' stroke-dasharray="3 4"' if dash else ""
    return f'<path{at_} d="M{a[0]:g} {a[1]:g} L{b[0]:g} {b[1]:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{da}/>'


def node_svg(tree, path, geo, state="on", label=None):
    x, y = pos(path, geo)
    fill, ink = NODE_STYLE[state]
    s = f'<circle cx="{x:g}" cy="{y:g}" r="{geo.r}" fill="{fill}"/>'
    t = tree[path] if label is None else label
    return s + f'<text x="{x:g}" y="{y + geo.fs * 0.36:g}" text-anchor="middle" font-size="{geo.fs}" font-weight="600" fill="{ink}">{esc(str(t))}</text>'


def stub_svg(path, geo, fill=None, stroke=MUT):
    x, y = stub(path, geo)
    f = f'fill="{fill}"' if fill else 'fill="none"'
    d = "" if fill else ' stroke-dasharray="2 2.5"'
    return f'<circle cx="{x:g}" cy="{y:g}" r="{geo.sr}" {f} stroke="{stroke}" stroke-width="1.5"{d}/>'


def draw_tree(tree, geo, states=None, show_empty=False, edge=MUT):
    states = states or {}
    out = []
    for p in sorted(tree, key=len):
        if p:
            out.append(edge_line(pos(p[:-1], geo), pos(p, geo), edge))
    if show_empty:
        for e in empties(tree):
            out.append(edge_line(pos(e[:-1], geo), stub(e, geo), MID, 1.5, dash=True))
            out.append(stub_svg(e, geo))
    for p in sorted(tree, key=len):
        out.append(node_svg(tree, p, geo, states.get(p, "on")))
    return "\n".join(out)


def mark(x, y, ok, d, fs=17):
    col = LIME if ok else CORAL
    return cls_g(f'<text x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{col}">{"✓" if ok else "✗"}</text>', "pop", d)


def geo_pair(y0=30, dy=40, dxs=(40, 20, 10), r=14, fs=14, sx=10, sdy=22, sr=5, cxs=(88, 272)):
    return Geo(cxs[0], y0, dy, dxs, r, fs, sx, sdy, sr), Geo(cxs[1], y0, dy, dxs, r, fs, sx, sdy, sr)


figs = {}


def pair_walk(tree_p, tree_q, events, times, geo_p, geo_q, msgs, final_note=None, never=None, cap=None, chip_y=170):
    """events from trace_pairs, times one per event. msgs: (time, text, colour)."""
    assert len(events) == len(times)
    out = [cls_g(draw_tree(tree_p, geo_p, show_empty=True), "fade", 0.2), cls_g(draw_tree(tree_q, geo_q, show_empty=True), "fade", 0.2)]
    out.append(cls_g(txt(14, chip_y - 8, "calls", 12, MUT, anchor="start", cls="fade", d=0.3), "out", times[-1] + 1.3))
    depth = 0
    open_ = []
    parts_edge, parts_node, parts_chip = [], [], []
    called = {}
    for e, t in zip(events, times):
        path = e[1]
        if e[0] == "call":
            called[path] = (t, depth, e[2], e[3])
            depth += 1
        else:
            res = e[4]
            t_in, dep, pv, qv = called.pop(path)
            depth -= 1
            tp, tq = tree_p, tree_q
            # tree pieces: lit while the call is open, then settled
            for tree, geo in ((tp, geo_p), (tq, geo_q)):
                if path in tree:
                    if path:
                        parts_edge.append(cls_g(edge_line(pos(path[:-1], geo), pos(path, geo), LIME, 4, "draw", t_in), "out", t))
                    parts_node.append(life(node_svg(tree, path, geo, "path"), t_in, t))
                    parts_node.append(cls_g(node_svg(tree, path, geo, "done" if res else "bad"), "fade", t))
                elif path:
                    # an empty spot: a lime dot while asked, a lime ring when it settles
                    sx, sy = stub(path, geo)
                    parts_node.append(life(stub_svg(path, geo, LIME, LIME), t_in, t + 0.6))
            # the chip
            x = 14 + dep * 86
            lab = f'{"–" if pv is None else pv} · {"–" if qv is None else qv}'
            chip = (f'<rect x="{x}" y="{chip_y}" width="78" height="28" rx="8" fill="{LW}"/>'
                    f'<text x="{x + 39}" y="{chip_y + 19}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">{lab}</text>')
            verdict = (f'<rect x="{x}" y="{chip_y}" width="78" height="28" rx="8" fill="{LIME if res else CORAL}"/>'
                       f'<text x="{x + 39}" y="{chip_y + 19}" text-anchor="middle" font-size="14" font-weight="600" fill="{G if res else INK}">{"true" if res else "false"}</text>')
            parts_chip.append(cls_g(cls_g(chip, "up", t_in), "out", t + 0.15))
            parts_chip.append(cls_g(cls_g(verdict, "fade", t), "out", t + 1.1))
    assert not called
    out += parts_edge + parts_node + parts_chip
    out.append(panel(y=212, h=44, d=0.3))
    out.append(swap_text(180, 240, [m[1] for m in msgs], [m[0] for m in msgs], fs=15, fills=[m[2] for m in msgs]))
    if never:
        out.append(never)
    if cap:
        out.append(cap)
    return "\n".join(out)




def cell(i, y, v, color=LW, ink=G, h=26, x0=52, w=27, fs=14, dash_ink=MUT):
    x = x0 + i * w
    if v is None:
        return (f'<rect x="{x + 1:.1f}" y="{y}" width="{w - 2:.1f}" height="{h}" rx="5" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'
                f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + 5:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{dash_ink}">–</text>')
    return (f'<rect x="{x + 1:.1f}" y="{y}" width="{w - 2:.1f}" height="{h}" rx="5" fill="{color}"/>'
            f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + 5:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')


# =====================================================================================
# The example: a big tree of ten nodes and a small tree of three
# =====================================================================================
sys.setrecursionlimit(20000)
EXT = {"": 8, "L": 6, "R": 3, "LL": 2, "LR": 5, "LRL": 9, "RL": 6, "RR": 7, "RLL": 2, "RLR": 5}
SUBT = {"": 6, "L": 2, "R": 5}
NEAR = {"": 6, "L": 2, "R": 5, "RL": 9}          # the left six: a nine hangs below its five
BIG = build([8, 6, 3, 2, 5, 6, 7, None, None, 9, None, 2, 5])
SMALL = build([6, 2, 5])
assert {p: n.val for p, n in paths_of(BIG)} == EXT
assert {p: n.val for p, n in paths_of(SMALL)} == SUBT
assert {p: n.val for p, n in paths_of(BIG.left)} == NEAR
PIECE = ["RL", "RLL", "RLR"]                     # where the small tree hides
LEFTSIDE = ["L", "LL", "LR", "LRL"]
RIGHTSIDE = ["R", "RL", "RR", "RLL", "RLR"]
ORDER = ["", "L", "LL", "LR", "LRL", "R", "RL"]  # the nodes the sweep asks, in order


def big_geo(y0, dy, r=13, fs=14):
    return Geo(180, y0, dy, (82, 44, 22), r, fs, 8, 20, 5)


def small_geo(cx, y0, dy=32, r=12, fs=13, dx=28):
    return Geo(cx, y0, dy, (dx,), r, fs, 8, 18, 5)


def box(paths, geo, color=LIME, d=0.0, pad=19, dash=True, w=2.5, cls="pop"):
    pts = [pos(p, geo) for p in paths]
    x0, x1 = min(x for x, _ in pts) - pad, max(x for x, _ in pts) + pad
    y0, y1 = min(y for _, y in pts) - pad, max(y for _, y in pts) + pad
    da = ' stroke-dasharray="6 4"' if dash else ""
    rect = f'<rect x="{x0:g}" y="{y0:g}" width="{x1 - x0:g}" height="{y1 - y0:g}" rx="18" fill="none" stroke="{color}" stroke-width="{w}"{da}/>'
    return cls_g(rect, cls, d) if cls else rect


def recolor(tree, paths, geo, state, d, cls="fade"):
    return cls_g("".join(node_svg(tree, p, geo, state) for p in paths), cls, d)


def mini_node(x, y, label=None, color=LW, ink=G, r=13, empty=False):
    if empty:
        return f'<circle cx="{x:g}" cy="{y:g}" r="{r - 2}" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="3 3.5"/>'
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{ink}">{esc(str(label))}</text>')


def two_lines(x, y, lines, times, fs=14, fill=LW, fill2=MUT, anchor="start", gap=18):
    """A two line message that is swapped for the next one. lines: (first, second)."""
    out = []
    keep = [k for k in range(len(lines)) if k + 1 == len(lines) or times[k + 1] - times[k] >= 0.7]
    lines = [lines[k] for k in keep]
    times = [times[k] for k in keep]
    for k, ((a, b), t) in enumerate(zip(lines, times)):
        last = k == len(lines) - 1
        g = (f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{fill}">{esc(a)}</text>'
             f'<text x="{x:g}" y="{y + gap:g}" text-anchor="{anchor}" font-size="{fs - 1}" fill="{fill2}">{esc(b)}</text>')
        el = cls_g(g, "fade", t)
        if not last:
            el = cls_g(el, "out", times[k + 1] - 0.05)
        out.append(el)
    return "\n".join(out)


# =====================================================================================
# Cover: the big tree, the piece that matches, and the answer
# =====================================================================================
gc = big_geo(34, 42)
gcs = small_geo(84, 232, dy=34)
figs["Cover"] = "\n".join([
    cls_g(draw_tree(EXT, gc), "up", 0.2),
    box(PIECE, gc, LIME, 1.3),
    cls_g(node_svg(EXT, "RL", gc, "path") + node_svg(EXT, "RLL", gc, "path") + node_svg(EXT, "RLR", gc, "path"), "fade", 1.3),
    txt(84, 212, "small tree", 13, MUT, cls="fade", d=0.5),
    cls_g(draw_tree(SUBT, gcs, states={"": "path", "L": "path", "R": "path"}), "up", 0.6),
    cls_g(f'<rect x="196" y="224" width="140" height="50" rx="25" fill="{LIME}"/>'
          f'<text x="266" y="259" text-anchor="middle" font-size="24" font-weight="600" fill="{G}" class="h">true</text>', "pop", 1.8),
    cls_g(bold(150, 248, "found", 14, LIME), "fade", 1.7),
])

# =====================================================================================
# The problem: a subtree, and the piece that looks like the small tree
# =====================================================================================
T1 = "Is the small tree hiding in the big one?"
p_sub = at(T1, "A subtree", 1, 2.5)
p_here = at(T1, "Here three", 1, 6.5)
p_does = at(T1, "Does the big tree", 1, 11.5)
p_look = at(T1, "looks exactly", 1, 14.0)
g1 = big_geo(28, 40)
g1s = small_geo(66, 226, dy=34)
t_off = max(p_look - 0.2, p_here + 3.0)
fig = [
    cls_g(draw_tree(EXT, g1), "up", 0.2),
    cls_g(f'<rect x="8" y="196" width="344" height="94" rx="12" fill="{P}"/>', "fade", 0.3),
    cls_g(draw_tree(SUBT, g1s, states={"": "path", "L": "path", "R": "path"}), "up", 0.6),
    two_lines(124, 232, [("the small tree", "6, with 2 and 5 below"),
                         ("a subtree", "3 and everything below it"),
                         ("a piece like the small tree", "6, with 2 and 5: yes ✓")],
              [0.7, p_here, max(p_look, p_here + 1.0)], fs=14),
    life(box(RIGHTSIDE, g1, LW, 0, pad=19, cls=None), p_here + 0.1, t_off, cls="pop"),
    box(PIECE, g1, LIME, max(p_look, p_here + 1.0)),
    recolor(EXT, PIECE, g1, "path", max(p_look, p_here + 1.0)),
]
figs["TheProblem"] = "\n".join(fig)

# =====================================================================================
# A match goes all the way down: the near miss and the real one
# =====================================================================================
T2 = "A match must go all the way down."
q_left = at(T2, "Look at the left six", 1, 2.5)
q_nine = at(T2, "But a nine", 1, 7.0)
q_not = at(T2, "does not count", 1, 11.0)
q_under = at(T2, "The six under the three", 1, 13.5)
q_does = at(T2, "so it does", 1, 18.0)
gs2 = small_geo(110, 26, dy=30, r=12, fs=13, dx=26)
gA = Geo(92, 142, 40, (34, 16), 14, 14, 8, 20, 5)
gB = Geo(268, 142, 40, (34,), 14, 14, 8, 20, 5)
TB = {"": 6, "L": 2, "R": 5}
fig = [
    cls_g(draw_tree(SUBT, gs2, states={"": "path", "L": "path", "R": "path"}), "up", 0.2),
    txt(160, 46, "the small tree", 14, MUT, anchor="start", cls="fade", d=0.4),
    cls_g(f'<rect x="8" y="94" width="168" height="196" rx="12" fill="{P}"/>', "fade", 0.3),
    cls_g(f'<rect x="184" y="94" width="168" height="196" rx="12" fill="{P}"/>', "fade", 0.3),
    txt(92, 118, "the left six", 13, MUT, cls="fade", d=q_left),
    cls_g(draw_tree(NEAR, gA), "up", q_left + 0.1),
    cls_g(ring(*pos("RL", gA), CORAL, 20) + bold(92, 258, "a nine hangs below ✗", 14, CORAL), "pop", q_nine + 0.5),
    cls_g(bold(92, 280, "too big: no", 14, CORAL), "fade", q_not),
    txt(268, 118, "the six under the three", 13, MUT, cls="fade", d=q_under),
    cls_g(draw_tree(TB, gB, states={"": "path", "L": "path", "R": "path"}), "up", q_under + 0.1),
    cls_g(bold(268, 258, "nothing extra ✓", 14, LIME) + bold(268, 280, "same all the way: yes", 14, LIME), "pop", q_does),
]
figs["AllTheWayDown"] = "\n".join(fig)

# =====================================================================================
# The rules
# =====================================================================================
RT = "Never empty, and numbers repeat."
rd = [at(RT, "Neither tree", 1, 2.5) - 0.2, at(RT, "The big one", 1, 6.0) - 0.2,
      at(RT, "The whole big tree", 1, 11.0) - 0.2, at(RT, "a number can appear", 1, 15.5) - 0.2]
rules = []
rowdefs = [("at least one node each", "so there is no empty case"),
           ("up to 2000 and 1000 nodes", "so up to 2000 places to look"),
           ("the whole tree counts", "a tree is a subtree of itself"),
           ("numbers repeat", "a matching top proves little")]
for k, (a, b) in enumerate(rowdefs):
    y = 10 + k * 70
    d = rd[k]
    rules.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="62" rx="12" fill="{P}"/></g>')
    rules.append(txt(20, y + 28, a, 15, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=d + 0.1))
    rules.append(txt(20, y + 49, b, 13, MUT, anchor="start", cls="fade", d=d + 0.2))
# pictures on the right of each row
pic = []
pic.append(cls_g(mini_node(284, 10 + 31, 1, r=12) + mini_node(320, 10 + 31, 1, color=LIME, r=12), "pop", rd[0] + 0.4))
pic.append(cls_g(f'<rect x="262" y="{80 + 16}" width="80" height="12" rx="3" fill="{LW}"/>'
                 f'<rect x="262" y="{80 + 34}" width="40" height="12" rx="3" fill="{LIME}"/>', "pop", rd[1] + 0.4))
pic.append(cls_g(mini_node(272, 150 + 31, 6, r=12) + bold(298, 150 + 36, "=", 18, LIME) + mini_node(324, 150 + 31, 6, r=12), "pop", rd[2] + 0.4))
pic.append(cls_g(mini_node(268, 220 + 31, 6, r=12) + mini_node(298, 220 + 31, 6, r=12) + mini_node(328, 220 + 31, 6, r=12), "pop", rd[3] + 0.4))
figs["TheRules"] = "\n".join(rules + pic)

# =====================================================================================
# Think first: where could the small tree start?
# =====================================================================================
TF = "Where could the small tree start?"
f_land = at(TF, "landing on one node", 1, 2.5)
f_many = at(TF, "How many nodes", 1, 7.0)
f_check = at(TF, "how would you check", 1, 11.0)
gt = big_geo(34, 44)
land = ["L", "LR", "R", "RL"]
span = max(f_many - f_land - 0.3, 2.0)
hops = [f_land + 0.4 + k * span / 3 for k in range(4)]
pts = [pos(p, gt) for p in land]
fig = [
    cls_g(draw_tree(EXT, gt), "up", 0.2),
    life(walk(ring(*pts[-1], LIME, 21, 3), pts, hops[1:]), hops[0] - 0.3, f_many + 0.1),
]
allrings = "".join(ring(*pos(p, gt), LIME, 20, 2) for p in EXT)
fig.append(cls_g(allrings, "pop", f_many + 0.3))
fig.append(cls_g(bold(180, 236, "10 nodes, 10 places to start", 16, LIME), "fade", f_many + 0.6))
fig.append(cls_g(box(PIECE, gt, LW, 0, pad=20, cls=None) +
                 txt(150, 268, "everything below it too?", 15, LW, extra=' font-weight="600"'), "pop", f_check))
figs["ThinkWhere"] = "\n".join(fig)

# =====================================================================================
# The obvious way: write both trees as lists, slide the small one along
# =====================================================================================
OW = "Write both trees as lists, then slide."
BL, SL = [], []
write_out(BIG, BL)
write_out(SMALL, SL)
assert len(BL) == 21 and len(SL) == 7
okf, EVS = trace_find_run(BL, SL)
assert okf and len(EVS) == 12 and EVS[1][2] == 5 and EVS[0][2] == 0
CW2, X02 = 16.3, 8
YB, YS = 66, 100
o_write = at(OW, "Write each tree", 1, 1.5)
o_slide = at(OW, "Slide the small list", 1, 6.0)
o_first = at(OW, "The first start", 1, 8.5)
o_second = at(OW, "The second", 1, 11.0)
o_five = at(OW, "five entries", 1, 13.0)
o_nine = at(OW, "meets the nine", 1, 14.5)
o_later = at(OW, "Later", 1, 17.0)
o_all = at(OW, "all the way", 1, 19.5)
o_end = speech_end(OW, 22.0)


def rcell(i, y, v, h=24, color=LW, ink=G, x0=X02):
    return cell(i, y, v, color, ink, h=h, x0=x0, w=CW2, fs=12)


def hit(i, y, v, ok, x0=X02, h=24):
    col, ink = (LIME, G) if ok else (CORAL, INK)
    x = x0 + i * CW2
    return (f'<rect x="{x + 1:.1f}" y="{y}" width="{CW2 - 2:.1f}" height="{h}" rx="5" fill="{col}"/>'
            f'<text x="{x + CW2 / 2:.1f}" y="{y + h / 2 + 4.5:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{ink}">{"–" if v is None else v}</text>')


fig = [txt(X02, 56, "big list", 12, MUT, anchor="start", cls="fade", d=0.3)]
for i, v in enumerate(BL):
    fig.append(cls_g(rcell(i, YB, v), "pop", o_write + 0.04 * i))
# the window with the small list in it; it hops from start 0 to start 11
win_inner = (f'<rect x="{X02 - 2:.1f}" y="{YB - 6}" width="{7 * CW2 + 3:.1f}" height="{YS - YB + 24 + 34}" rx="8" fill="none" stroke="{LW}" stroke-width="2.5"/>'
             + "".join(rcell(j, YS, v, color=LW) for j, v in enumerate(SL))
             + f'<text x="{X02 + 3.5 * CW2:.1f}" y="{YS + 46}" text-anchor="middle" font-size="12" fill="{MUT}">small list</text>')
SH = 11 * CW2
rapid = [o_later + 0.4 + 0.2 * k for k in range(10)]            # hops to starts 2 .. 11
hop_t = [o_second] + rapid
# the window is drawn once at start 11 and slid from start 0
slide_path = [(k * CW2, 0) for k in range(12)]
win = f'<g transform="translate({SH:.1f} 0)">{win_inner}</g>'
win_moves = win
for k in range(11, 0, -1):
    (x0_, y0_), (x1_, y1_) = slide_path[k - 1], slide_path[k]
    win_moves = f'<g class="move" style="--d:{hop_t[k - 1]:.2f}s;--dx:{x0_ - x1_:.1f}px;--dy:0px">{win_moves}</g>'
fig.append(cls_g(win_moves, "fade", o_slide))
# start 1 (the first start): 8 against 6 differ
d0 = o_first + 0.5
fig.append(life(hit(0, YB, BL[0], False) + hit(0, YS, SL[0], False), d0, o_second - 0.1, cls="pop"))
# start 2 (second): five agree, then the nine against a dash
d1 = o_five - 0.4
agg = ""
for j in range(5):
    agg += cls_g(hit(1 + j, YB, BL[1 + j], True) + hit(1 + j, YS, SL[j], True), "pop", d1 + 0.2 * j)
agg += cls_g(hit(6, YB, BL[6], False) + hit(6, YS, SL[5], False), "pop", max(o_nine, d1 + 1.2))
fig.append(cls_g(agg, "out", o_later + 0.3))
# the last start: all seven agree
last = "".join(hit(11 + j, YB, BL[11 + j], True) + hit(11 + j, YS, SL[j], True) for j in range(7))
fig.append(cls_g(last, "pop", o_all + 0.2 if o_all + 0.2 > rapid[-1] + 0.5 else rapid[-1] + 0.5))
fig.append(panel(y=190, h=96, d=0.3))
msgs = [(0.5, "the two trees, written out", MUT),
        (o_first + 0.3, "first start: 8 is not 6 ✗", CORAL),
        (o_second + 0.3, "second start: five entries agree", LW),
        (max(o_nine + 0.3, o_five + 1.2), "then 9 is not a dash ✗", CORAL),
        (o_later + 0.2, "the next starts fail at once", MUT),
        (max(o_all, rapid[-1] + 0.6), "start 12: all seven agree ✓", LIME)]
msgs = [(t, s, c) for t, s, c in msgs]
tt_ = increasing([m[0] for m in msgs], 0.75)
fig.append(swap_text(180, 244, [m[1] for m in msgs], tt_, fs=16, fills=[m[2] for m in msgs]))
fig.append(cls_g(txt(180, 272, "21 entries and 7 entries", 13, MUT), "fade", 0.5))
figs["ListSlide"] = "\n".join(s for s in fig if s)

# =====================================================================================
# The cost of the lists: wasted starts, and starting over
# =====================================================================================
CT = "It tries every start, even the dashes."
l_num = at(CT, "starts with a number", 1, 2.0)
l_half = at(CT, "about half", 1, 6.5)
l_front = at(CT, "from the front", 1, 9.0)
l_mil = at(CT, "one and a half million", 1, 14.5)
l_six = at(CT, "six thousand", 1, 19.0)
fig = [txt(X02, 24, "the big list: every start is a place to try", 12, MUT, anchor="start", cls="fade", d=0.3)]
for i, v in enumerate(BL):
    fig.append(cls_g(rcell(i, 32, v, h=26), "pop", 0.3 + 0.03 * i))
for i, v in enumerate(BL):
    fig.append(cls_g(hit(i, 32, v, v is not None, h=26) if v is None else f'<rect x="{X02 + i * CW2 + 1:.1f}" y="31" width="{CW2 - 2:.1f}" height="28" rx="5" fill="none" stroke="{LIME}" stroke-width="2"/>',
                     "pop", l_num + 0.05 * i))
fig.append(cls_g(bold(X02 + 0 * CW2 + 6, 82, "11 dashes can never match", 14, CORAL, anchor="start"), "fade", l_half))
fig.append(cls_g(bold(X02 + 6, 100, "10 numbers could", 14, LIME, anchor="start"), "fade", l_half + 0.5))
fig.append(cls_g(f'<rect x="8" y="112" width="344" height="94" rx="12" fill="{P}"/>', "fade", l_front - 0.4))
fig.append(txt(18, 134, "second start", 12, MUT, anchor="start", cls="fade", d=l_front))
fig.append(txt(18, 172, "third start", 12, MUT, anchor="start", cls="fade", d=l_front + 1.2))
for j in range(7):
    ok = j < 5
    fig.append(cls_g(hit(j, 120, SL[j], ok, x0=110) if j < 6 else rcell(j, 120, SL[j], x0=110), "pop", l_front + 0.1 * j))
for j in range(7):
    fig.append(cls_g(hit(j, 158, SL[j], j > 0, x0=110) if j == 0 else rcell(j, 158, SL[j], x0=110), "pop", l_front + 1.3 + 0.08 * j))
fig.append(cls_g(bold(18, 197, "each start begins again at the front", 13, LW, anchor="start"), "fade", l_front + 2.0))
fig.append(panel(y=214, h=76, d=l_mil - 0.8))
fig.append(cls_g(txt(18, 233, "at the limits, 2000 and 1000 nodes", 13, MUT, anchor="start"), "fade", l_mil - 0.5))
fig.append(cls_g(bold(18, 256, "1,501,500 entry checks", 17, CORAL, anchor="start"), "fade", l_mil))
fig.append(cls_g(bold(18, 279, "4,001 + 2,001 entries written", 15, LW, anchor="start"), "fade", l_six))
figs["ListCost"] = "\n".join(fig)

# =====================================================================================
# The key idea: the same question at every node
# =====================================================================================
KT = "Ask at every node: is it the same?"
k_pat = at(KT, "This is", 1, 2.0)
k_here = at(KT, "is the same as it", 1, 9.0)
k_left = at(KT, "left side", 1, 12.0)
k_right = at(KT, "right side", 1, 14.5)
k_same = at(KT, "Same Tree answers", 1, 17.5)
gk = big_geo(78, 38)
fig = [
    cls_g(f'<rect x="40" y="8" width="280" height="34" rx="17" fill="{LIME}"/>'
          f'<text x="180" y="30" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 9</text>', "pop", k_pat),
    cls_g(draw_tree(EXT, gk), "fade", 0.2),
    cls_g(node_svg(EXT, "", gk, "path") + ring(*pos("", gk), LIME, 20), "pop", k_here),
    box(LEFTSIDE, gk, LIME, k_left),
    box(RIGHTSIDE, gk, LW, k_right),
    panel(y=214, h=76, d=0.3),
    cls_g(f'<circle cx="28" cy="234" r="6" fill="{LIME}"/>' + txt(44, 239, "the tree here is the same", 15, LW, anchor="start", extra=' font-weight="600"'), "up", k_here),
    cls_g(f'<rect x="22" y="249" width="12" height="12" rx="3" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="3 2.5"/>' + txt(44, 260, "or the left side holds it", 15, LW, anchor="start", extra=' font-weight="600"'), "up", k_left),
    cls_g(f'<rect x="22" y="269" width="12" height="12" rx="3" fill="none" stroke="{LW}" stroke-width="2.5" stroke-dasharray="3 2.5"/>' + txt(44, 280, "or the right side holds it", 15, LW, anchor="start", extra=' font-weight="600"'), "up", k_right),
    cls_g(bold(340, 239, "Same Tree", 14, LIME, anchor="end"), "pop", k_same),
]
figs["KeyIdea"] = "\n".join(fig)

# =====================================================================================
# The walk: ask at each node, in order, until the first yes
# =====================================================================================
WK = "Check each spot, and stop at the first yes."
okw, EVW = trace_sweep(BIG, SMALL)
visits = [e for e in EVW if e[0] == "visit"]
assert okw and [e[1] for e in visits] == ORDER and [e[3] for e in visits] == [False] * 6 + [True]
w_t = [at(WK, "Start at the eight", 1, 2.5), at(WK, "Next the left six", 1, 6.0), None, None, None, at(WK, "Then three", 1, 17.0), at(WK, "Now the six", 1, 19.0)]
w_two = at(WK, "Then two", 1, 12.5)
w_all = at(WK, "all no", 1, 15.0, end=False)
w_t[2], w_t[3], w_t[4] = w_two, w_two + 0.9 * (max(w_all - w_two, 2.0)) / 2.0, w_two + 1.8 * (max(w_all - w_two, 2.0)) / 2.0
w_t = increasing(w_t, 0.6)
w_yes = at(WK, "Yes", 2, 22.0)
w_nev = at(WK, "never asked", 1, 25.0)
gw = big_geo(30, 40)
pts = [pos(p, gw) for p in ORDER]
fig = [cls_g(draw_tree(EXT, gw), "up", 0.2),
       life(walk(ring(*pts[-1], LW, 21, 3), pts, w_t[1:]), w_t[0] - 0.3, w_yes + 0.2)]
for k, p in enumerate(ORDER[:-1]):
    t = w_t[k] + 0.35
    fig.append(recolor(EXT, [p], gw, "done", t))
    fig.append(cls_g(f'<rect x="{10 + k * 49}" y="186" width="45" height="28" rx="8" fill="{P}"/>'
                     f'<text x="{10 + k * 49 + 20}" y="205" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">{EXT[p]}</text>'
                     f'<text x="{10 + k * 49 + 35}" y="205" text-anchor="middle" font-size="13" font-weight="600" fill="{CORAL}">✗</text>', "pop", t))
k = 6
fig.append(cls_g(f'<rect x="{10 + k * 49}" y="186" width="45" height="28" rx="8" fill="{LIME}"/>'
                 f'<text x="{10 + k * 49 + 20}" y="205" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">6</text>'
                 f'<text x="{10 + k * 49 + 35}" y="205" text-anchor="middle" font-size="13" font-weight="600" fill="{G}">✓</text>', "pop", w_yes))
fig.append(recolor(EXT, PIECE, gw, "path", w_yes))
fig.append(box(PIECE, gw, LIME, w_yes))
fig.append(cls_g(ring(*pos("RR", gw), MUT, 20, 2) + txt(pos("RR", gw)[0], pos("RR", gw)[1] + 38, "never asked", 12, MUT), "fade", w_nev))
fig.append(panel(y=224, h=42, d=0.3))
mm = [(0.5, "ask about every node, in order", MUT), (w_t[0], "8: not the same ✗", LW), (w_t[1], "6: close, but not the same ✗", LW),
      (w_t[2], "2, then 5, then 9: no ✗", LW), (w_t[5], "3: no ✗", LW), (w_t[6], "6: same all the way ✓", LIME)]
tt_ = increasing([m[0] for m in mm], 0.75)
fig.append(swap_text(180, 251, [m[1] for m in mm], tt_, fs=15, fills=[m[2] for m in mm]))
fig.append(caption("The first yes ends the search.", w_yes + 1.2, y=286))
figs["Walk"] = "\n".join(fig)

# =====================================================================================
# The near miss: the left six against the small tree
# =====================================================================================
NM = "A near miss fails at the nine."
okn, EVN = trace_pairs(BIG.left, SMALL)
assert okn is False
EVN = [e for e in EVN if not (e[2] is None and e[3] is None)]
assert [(e[0], e[1]) for e in EVN] == [("call", ""), ("call", "L"), ("return", "L"), ("call", "R"), ("call", "RL"),
                                       ("return", "RL"), ("return", "R"), ("return", "")]
n_six = at(NM, "Six meets six", 1, 2.5)
n_two = at(NM, "Two meets two", 1, 5.0)
n_five = at(NM, "Five meets five", 1, 7.5)
n_nine = at(NM, "Now the nine", 1, 10.0)
n_none = at(NM, "nothing there", 1, 12.0)
n_spoil = at(NM, "The extra nine", 1, 17.0)
nt = increasing([n_six, n_two, n_two + 0.7, n_five, n_nine, n_none + 0.4, n_none + 1.4, max(n_spoil, n_none + 2.4)], 0.5)
ga_, gb_ = geo_pair(y0=34, dy=46, dxs=(36, 16), r=15, fs=15, sx=12, sdy=26, sr=6, cxs=(92, 268))
hl = cls_g(ring(*pos("RL", ga_), CORAL, 20) + ring(*stub("RL", gb_), CORAL, 16), "pop", nt[5] - 0.2)
msgs = [(0.4, "the left six, beside the small tree", MUT), (nt[0], "6 and 6 match: ask below", LW), (nt[1], "2 and 2 match: ask below", LW),
        (nt[3], "5 and 5 match: ask below", LW), (nt[4], "9 against an empty spot", LW), (nt[5], "only one has a node: no ✗", CORAL),
        (nt[6], "so 5 fails, and so does 6 ✗", CORAL)]
mt = increasing([m[0] for m in msgs], 0.75)
msgs = [(t, m[1], m[2]) for t, m in zip(mt, msgs)]
figs["NearMiss"] = pair_walk(NEAR, SUBT, EVN, nt, ga_, gb_, msgs, never=hl, chip_y=176,
                             cap=caption("The extra nine spoils the match.", nt[-1] + 1.4, y=286))

# =====================================================================================
# The code of the second rung
# =====================================================================================
CD = "The same check, asked at every node."
c_empty = at(CD, "is empty", 1, 3.0) - 0.2
c_same = at(CD, "is the same as the small tree", 1, 6.5) - 0.2
c_other = at(CD, "Otherwise", 1, 10.0) - 0.2
c_pull = at(CD, "The check is", 1, 16.0)
EACH = [
    (0, [("def ", K), ("is_subtree(root, sub):", W)]),
    (1, [("if ", K), ("root ", W), ("is None", K), (":", W)]),
    (2, [("return ", K), ("False", K)]),
    (1, [("if ", K), ("is_same(root, sub):", W)]),
    (2, [("return ", K), ("True", K)]),
    (1, [("return ", K), ("(is_subtree(root.left, sub) ", W), ("or", K)]),
    (3, [("is_subtree(root.right, sub))", W)]),
]
CY0, LH = 14, 25


def bar(i, j, t_in, t_out=None, lh=LH, y0=CY0):
    y = y0 + 44 + i * lh - 16
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * lh - 2}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


def tag(i, s, t, color=LIME, lh=LH, y0=CY0):
    y = y0 + 44 + i * lh
    return txt(340, y, s, 13, color, anchor="end", extra=' font-weight="600"', cls="fade", d=t)


bars = [bar(1, 2, c_empty, c_same - 0.05), bar(3, 4, c_same, c_other - 0.05), bar(5, 6, c_other)]
figs["Code"] = (code_window(EACH, y0=CY0, lh=LH, under=bars) + "\n" + tag(2, "no spot", c_empty + 0.1, CORAL) + tag(4, "found it", c_same + 0.1)
                + "\n" + cls_g(f'<rect x="8" y="228" width="344" height="30" rx="15" fill="{P}" stroke="{MID}" stroke-width="2"/>'
                               + txt(180, 248, "is_same(p, q) is the check from Same Tree", 13, LW, extra=' font-weight="600"'), "fade", c_pull)
                + "\n" + caption("A yes anywhere is a yes.", c_other + 2.0, y=282))

# code on the cards must match solution.py, line for line
src = open(os.path.join(HERE, "solution.py")).read().split("\n")


def shown(lines):
    return ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines]


def block(name):
    i = next(k for k, l in enumerate(src) if l.startswith(f"def {name}("))
    j = i + 1
    while j < len(src) and (src[j] == "" or src[j].startswith(" ")):
        j += 1
    return [l for l in src[i:j] if l.strip()]


assert shown(EACH) == block("is_subtree"), (shown(EACH), block("is_subtree"))

# =====================================================================================
# The cost of the second rung: every spot starts a fresh compare
# =====================================================================================
CE = "Every spot starts a fresh compare."
e_lines = at(CE, "line of two thousand", 1, 2.0)
e_last = at(CE, "different last node", 1, 6.0)
e_walk = at(CE, "walks down", 1, 9.0)
e_mil = at(CE, "one and a half million", 1, 13.5)
e_wrong = at(CE, "wrong number", 1, 17.0)
DX = 16
fig = [txt(14, 22, "the big tree: a line of 2000 ones", 12, MUT, anchor="start", cls="fade", d=e_lines - 0.3)]
for i in range(20):
    fig.append(cls_g(f'<circle cx="{22 + i * DX:g}" cy="40" r="6" fill="{LW}"/>', "pop", e_lines + 0.04 * i))
fig.append(txt(14, 66, "the small tree: a line of 1000, the last one is a 2", 12, MUT, anchor="start", cls="fade", d=e_last - 0.3))
for i in range(10):
    last_ = i == 9
    fig.append(cls_g(f'<circle cx="{22 + i * DX:g}" cy="82" r="6" fill="{CORAL if last_ else LIME}"/>', "pop", e_last + 0.05 * i))
for r_ in range(6):
    y = 112 + r_ * 17
    d = e_walk + 0.45 * r_
    x0_, x1_ = 22 + r_ * DX, 22 + (r_ + 9) * DX
    fig.append(cls_g(f'<rect x="{x0_ - 4:g}" y="{y - 5}" width="{x1_ - x0_ + 8:g}" height="10" rx="5" fill="{LIME}" opacity="0.85"/>', "grow", d))
    fig.append(cls_g(f'<circle cx="{x1_:g}" cy="{y}" r="7" fill="{CORAL}"/><text x="{x1_:g}" y="{y + 4}" text-anchor="middle" font-size="11" font-weight="600" fill="{INK}">✗</text>', "pop", d + 0.9))
fig.append(cls_g(txt(250, 134, "each spot walks", 13, LW, anchor="start", extra=' font-weight="600"') +
                 txt(250, 151, "down again", 13, LW, anchor="start", extra=' font-weight="600"') +
                 txt(250, 168, "almost to the end", 13, MUT, anchor="start"), "fade", e_walk + 0.4))
fig.append(panel(y=222, h=68, d=e_mil - 0.7))
fig.append(cls_g(bold(20, 248, "2000 spots, about 1,500,000 steps", 16, CORAL, anchor="start"), "fade", e_mil))
fig.append(cls_g(txt(20, 274, "yet a spot of the wrong size could never match", 13, MUT, anchor="start"), "fade", e_wrong))
figs["CostEach"] = "\n".join(fig)

# =====================================================================================
# The third rung: count each spot, compare only where the count fits
# =====================================================================================
CW_ = "Count first, and compare only the right size."
okc, EVC = trace_sized(BIG, SMALL)
assert okc and [e[1] for e in EVC] == ["LL", "LRL", "LR", "L", "RLL", "RLR", "RL", "RR", "R", ""]
assert [e[3] for e in EVC] == [1, 1, 2, 4, 1, 1, 3, 1, 5, 10]
z_three = at(CW_, "three nodes", 1, 2.5)
z_more = at(CW_, "more or fewer", 1, 5.5)
z_count = at(CW_, "count each spot", 1, 9.0)
z_plus = at(CW_, "one plus", 1, 13.0)
z_only = at(CW_, "Compare only where", 1, 16.5)
z_one = at(CW_, "one spot", 1, 20.0)
z_skip = at(CW_, "skipped", 1, 25.0)
gz = big_geo(34, 42)
cnt_t = [z_count + 0.3 + k * max(z_only - z_count - 1.0, 5.0) / 9 for k in range(10)]
fig = [cls_g(draw_tree(EXT, gz), "up", 0.2),
       cls_g(f'<rect x="8" y="226" width="344" height="64" rx="12" fill="{P}"/>', "fade", 0.3),
       cls_g(draw_tree(SUBT, small_geo(40, 246, dy=26, r=11, fs=12, dx=22), states={"": "path", "L": "path", "R": "path"}), "up", z_three - 0.2),
]
for (kind, path, val, count, compared, same), t in zip(EVC, cnt_t):
    x, y = pos(path, gz)
    col = LIME if compared else (CORAL if path == "L" else MUT)
    px, py = (x - 12, y + 16) if path in EXT and not any(q != path and q.startswith(path) for q in EXT) else (x + 17, y - 9)
    fig.append(cls_g(f'<rect x="{px:g}" y="{py:g}" width="24" height="18" rx="9" fill="{P}" stroke="{col}" stroke-width="1.5"/>'
                     f'<text x="{px + 12:g}" y="{py + 13:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{col}">{count}</text>', "pop", t))
t_rl = cnt_t[6]
fig.append(cls_g(ring(*pos("RL", gz), LIME, 20, 3), "pop", max(z_only, t_rl + 0.3)))
fig.append(box(PIECE, gz, LIME, max(z_one, t_rl + 0.9)))
fig.append(recolor(EXT, PIECE, gz, "path", max(z_one, t_rl + 0.9)))
fig.append(cls_g(ring(*pos("L", gz), CORAL, 19, 3), "pop", z_skip - 0.5))
msg = [(0.4, "the small tree has 3 nodes", MUT), (z_count, "count each spot, children first", LW),
       (z_only, "compare where the count is 3", LW), (z_one, "one spot: 6 ✓", LIME), (z_skip, "the six with 4 is skipped", LW)]
mt = increasing([m[0] for m in msg], 0.75)
fig.append(swap_text(212, 262, [m[1] for m in msg], mt, fs=14, fills=[m[2] for m in msg]))
figs["CountWalk"] = "\n".join(fig)

# =====================================================================================
# The code of the third rung
# =====================================================================================
C3 = "One count, one extra test."
d_k = at(C3, "First count", 1, 3.0) - 0.2
d_call = at(C3, "Each call hands back", 1, 6.5) - 0.2
d_cmp = at(C3, "Compare only when", 1, 11.5) - 0.2
d_yes = at(C3, "Then a yes", 1, 16.0) - 0.2
SIZED = [
    (0, [("def ", K), ("is_subtree_sized(root, sub):", W)]),
    (1, [("k = size(sub)", W)]),
    (1, [("def ", K), ("go(n):", W)]),
    (2, [("if ", K), ("n ", W), ("is None", K), (":", W)]),
    (3, [("return ", K), ("0, False", W)]),
    (2, [("cl, fl = go(n.left)", W)]),
    (2, [("cr, fr = go(n.right)", W)]),
    (2, [("count = cl + cr + 1", W)]),
    (2, [("hit = count == k ", W), ("and ", K), ("is_same(n, sub)", W)]),
    (2, [("return ", K), ("count, hit ", W), ("or ", K), ("fl ", W), ("or ", K), ("fr", W)]),
    (1, [("return ", K), ("go(root)[1]", W)]),
]
assert shown(SIZED) == block("is_subtree_sized"), (shown(SIZED), block("is_subtree_sized"))
L3, Y3 = 22, 8
bars3 = [bar(1, 1, d_k, d_call - 0.05, lh=L3, y0=Y3), bar(3, 7, d_call, d_cmp - 0.05, lh=L3, y0=Y3), bar(8, 8, d_cmp, d_yes - 0.05, lh=L3, y0=Y3),
         bar(9, 9, d_yes, lh=L3, y0=Y3)]
figs["CodeSized"] = (code_window(SIZED, y0=Y3, lh=L3, under=bars3) + "\n"
                     + tag(1, "the small size", d_k + 0.1, lh=L3, y0=Y3) + tag(7, "count here", d_call + 0.1, lh=L3, y0=Y3)
)

# =====================================================================================
# The cost: three bars at the limits
# =====================================================================================
def chain(vals):
    root = None
    for v in reversed(vals):
        root = Node(v, root, None)
    return root


CS = "One pass, not one pass per spot."
s_inside = at(CS, "never sit inside", 1, 2.5)
s_pass = at(CS, "one pass", 3, 8.0)
s_five = at(CS, "five thousand", 1, 12.0)
s_mil = at(CS, "one and a half million", 1, 16.0)
LB, LS = chain([1] * 2000), chain([1] * 999 + [2])
wl, we, wz = work_lists(LB, LS), work_each(LB, LS), work_sized(LB, LS)
N1, N2, N3 = wl[1] + wl[2] + wl[4], we[1] + we[3], wz[1] + wz[4]      # entries written + checks, spots + pairs, spots + pairs
assert (N1, N2, N3) == (1507502, 1504501, 5001), (N1, N2, N3)
SC = 328 / N1
cost3 = [
    bold(180, 26, "steps at 2000 and 1000 nodes", 14, LW, cls="fade", d=0.3),
    txt(16, 56, "slide the lists", 13, MUT, anchor="start", cls="fade", d=s_pass - 0.5),
    f'<rect class="grow" style="--d:{s_pass - 0.4:.2f}s" x="16" y="64" width="{N1 * SC:.1f}" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 102, "1,507,502", 14, CORAL, anchor="end", cls="fade", d=s_pass + 0.7),
    txt(16, 128, "ask at every node", 13, MUT, anchor="start", cls="fade", d=s_pass - 0.2),
    f'<rect class="grow" style="--d:{s_pass:.2f}s" x="16" y="136" width="{N2 * SC:.1f}" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 174, "1,504,501", 14, CORAL, anchor="end", cls="fade", d=s_pass + 1.1),
    txt(16, 200, "count first, compare the right size", 13, MUT, anchor="start", cls="fade", d=s_five - 0.3),
    f'<rect class="grow" style="--d:{s_five:.2f}s" x="16" y="208" width="{max(N3 * SC, 3):.1f}" height="22" rx="2" fill="{LIME}"/>',
    bold(16 + max(N3 * SC, 3) + 10, 225, "5,001", 14, LIME, anchor="start", cls="fade", d=s_five + 0.9),
    txt(344, 250, "bars drawn to scale", 12, MUT, anchor="end", cls="fade", d=s_five + 1.0),
    caption("About three hundred times fewer.", s_mil + 0.5, y=282),
]
figs["Cost"] = "\n".join(cost3)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert name in ("Code", "CodeSized") or "None" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
for w in WARN:
    print("WARNING: default used for", w, file=sys.stderr)
