"""Generate the lc-same-tree short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-same-tree/figures.py src/components/shorts/figures/lc-same-tree
Walk timings come from the narration's word timings (public/shorts/lc-same-tree/audio/manifest.json).
Traces and code come from the tested module solution.py.
"""
import json, os, re, sys
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import build, trace_pairs, trace_write, write_out, to_tuple  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-same-tree", "audio", "manifest.json")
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

# =====================================================================================
# Cover: two matching trees and the answer
# =====================================================================================
ga, gb = geo_pair(y0=62, dy=46, dxs=(40, 20, 10), r=15, fs=15)
figs["Cover"] = "\n".join([
    bold(ga.cx, 30, "first tree", 13, MUT, cls="fade", d=0.1),
    bold(gb.cx, 30, "second tree", 13, MUT, cls="fade", d=0.1),
    cls_g(draw_tree(A, ga), "up", 0.2),
    cls_g(draw_tree(A, gb), "up", 0.5),
    cls_g(f'<text x="180" y="{ga.y0 + 12}" text-anchor="middle" font-size="34" font-weight="600" fill="{LIME}">=</text>', "pop", 1.0),
    cls_g(f'<rect x="110" y="196" width="140" height="48" rx="24" fill="{LIME}"/>'
          f'<text x="180" y="229" text-anchor="middle" font-size="24" font-weight="600" fill="{G}" class="h">true</text>', "pop", 1.4),
    caption("Every spot matches.", 1.9, y=278),
])

# =====================================================================================
# The problem: an example checked by hand
# =====================================================================================
T1 = "Do the two trees match, spot by spot?"
ga, gb = geo_pair(y0=50, dy=46, r=15, fs=15)
ORDER = ["", "L", "R", "LL", "LR"]
t_start = at(T1, "every spot", 1, 8.0)
t_end = speech_end(T1, 15.0) - 0.8
hops = [t_start + k * (t_end - t_start) / 4 for k in range(5)]
pts_a = [pos(p, ga) for p in ORDER]
pts_b = [pos(p, gb) for p in ORDER]
chip_w = 62
fig = [
    bold(ga.cx, 24, "first tree", 13, MUT, cls="fade", d=0.2),
    bold(gb.cx, 24, "second tree", 13, MUT, cls="fade", d=0.2),
    cls_g(draw_tree(A, ga), "up", 0.3),
    cls_g(draw_tree(A, gb), "up", 0.5),
]
for k, p in enumerate(ORDER):
    t = hops[k] + 0.35
    fig.append(cls_g(node_svg(A, p, ga, "path"), "fade", t))
    fig.append(cls_g(node_svg(A, p, gb, "path"), "fade", t))
fig.append(cls_g(walk(ring(*pts_a[-1], LW, 21), pts_a, hops[1:]), "fade", hops[0] - 0.2))
fig.append(cls_g(walk(ring(*pts_b[-1], LW, 21), pts_b, hops[1:]), "fade", hops[0] - 0.2))
fig.append(panel(y=190, h=60, d=0.3))
for k, p in enumerate(ORDER):
    cx = 22 + chip_w / 2 + k * (chip_w + 4)
    fig.append(cls_g(f'<text x="{cx:g}" y="226" text-anchor="middle" font-size="16" font-weight="600" fill="{LW}">{A[p]} = {A[p]}</text>'
                     f'<text x="{cx:g}" y="243" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">✓</text>', "pop", hops[k] + 0.4))
fig.append(caption("Same shape, same numbers.", t_end + 0.8, y=280))
figs["TheProblem"] = "\n".join(fig)

# =====================================================================================
# Two ways to differ: a number, or a shape
# =====================================================================================
T2 = "Two trees can differ in two ways."
SM = Geo(90, 0, 34, (34,), 12, 13, 8, 18, 5)
T3a, T3b = {"": 5, "L": 3, "R": 8}, {"": 5, "L": 3, "R": 9}
TL, TR = {"": 5, "L": 3}, {"": 5, "R": 3}


def geo_at(cx, y0):
    return SM._replace(cx=cx, y0=y0)


w_num = at(T2, "different number", 1, 3.0) - 0.4
w_eight = at(T2, "Eight", 1, 5.0)
w_shape = at(T2, "different shape", 1, 9.5) - 0.5
w_three = at(T2, "Here three", 1, 11.0)
w_not = at(T2, "not the same", 1, 18.0)
g1a, g1b = geo_at(90, 52), geo_at(270, 52)
g2a, g2b = geo_at(90, 186), geo_at(270, 186)
two = [
    cls_g(f'<rect x="8" y="8" width="344" height="128" rx="12" fill="{P}"/>', "fade", 0.2),
    txt(20, 28, "a different number", 13, MUT, anchor="start", cls="fade", d=w_num),
    cls_g(draw_tree(T3a, g1a), "up", w_num + 0.2), cls_g(draw_tree(T3b, g1b), "up", w_num + 0.4),
    cls_g(ring(*pos("R", g1a), CORAL, 18) + ring(*pos("R", g1b), CORAL, 18), "pop", w_eight + 0.4),
    cls_g(bold(180, 118, "8 and 9 differ ✗", 15, CORAL), "fade", w_eight + 0.9),
    cls_g(f'<rect x="8" y="148" width="344" height="144" rx="12" fill="{P}"/>', "fade", 0.2),
    txt(20, 168, "a different shape", 13, MUT, anchor="start", cls="fade", d=w_shape),
    cls_g(draw_tree(TL, g2a, show_empty=False) + stub_svg("R", g2a), "up", w_shape + 0.2),
    cls_g(draw_tree(TR, g2b) + stub_svg("L", g2b), "up", w_shape + 0.4),
    cls_g(ring(*pos("L", g2a), CORAL, 18) + ring(*pos("R", g2b), CORAL, 18), "pop", w_three + 0.4),
    cls_g(bold(180, 270, "3 on the left, 3 on the right ✗", 15, CORAL), "fade", w_three + 0.9),
]
figs["TwoWays"] = "\n".join(two)

# =====================================================================================
# The rules: empty, one node, negatives
# =====================================================================================
RT = "Up to a hundred nodes, maybe none."
rd = [at(RT, "either can be empty", 1, 4.0) - 0.8, at(RT, "An empty tree", 1, 8.0) - 0.3, at(RT, "Negative", 1, 12.0) - 0.3]
ra = [at(RT, "are the same", 1, 7.0), at(RT, "are not", 1, 11.0), at(RT, "nothing", 1, 14.0)]


def mini_node(x, y, label=None, color=LW, ink=G, r=13, empty=False):
    if empty:
        return f'<circle cx="{x:g}" cy="{y:g}" r="{r - 2}" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="3 3.5"/>'
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{ink}">{esc(str(label))}</text>')


rows = [("both trees empty", None, None, "same ✓", LIME),
        ("one empty, one node", None, 7, "different ✗", CORAL),
        ("negative numbers", -4, -4, "same ✓", LIME)]
rules = [bold(180, 28, "each tree: 0 to 100 nodes", 14, LIME, cls="fade", d=0.3)]
for k, (lab, a, b, verdict, col) in enumerate(rows):
    y = 42 + k * 76
    d = rd[k]
    rules.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="68" rx="12" fill="{P}"/></g>')
    rules.append(txt(20, y + 24, lab, 13, MUT, anchor="start", cls="fade", d=d + 0.1))
    shown = (mini_node(44, y + 48, a, empty=a is None) + mini_node(92, y + 48, b, empty=b is None))
    rules.append(cls_g(shown, "fade", d + 0.2))
    rules.append(cls_g(f'<text x="68" y="{y + 53}" text-anchor="middle" font-size="16" font-weight="600" fill="{MUT}">:</text>', "fade", d + 0.2))
    rules.append(cls_g(bold(340, y + 53, verdict, 17, col, anchor="end"), "pop", ra[k]))
figs["TheRules"] = "\n".join(rules)

# =====================================================================================
# Think first: what does one pair of nodes tell you?
# =====================================================================================
TF = "What does one pair of nodes tell you?"
f_roots = at(TF, "two roots", 1, 3.0)
f_nine = at(TF, "nine", 1, 6.0)
f_further = at(TF, "further", 1, 8.0)
f_both = at(TF, "both hold", 1, 11.0)
f_left = at(TF, "left", 1, 14.0)

def tri(x, y, color, d, q=True, cls="fade"):
    p = f'<path d="M{x:g} {y:g} l-28 38 h56 z" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="4 4" stroke-linejoin="round"/>'
    if q:
        p += f'<text x="{x:g}" y="{y + 32:g}" text-anchor="middle" font-size="16" font-weight="600" fill="{color}">?</text>'
    return p


think = [
    cls_g(f'<rect x="8" y="8" width="344" height="130" rx="12" fill="{P}"/>', "fade", 0.2),
    cls_g(f'<rect x="8" y="148" width="344" height="144" rx="12" fill="{P}"/>', "fade", 0.2),
    # panel 1: roots differ
    cls_g(mini_node(110, 46, 5, r=17) + mini_node(250, 46, 9, r=17), "pop", f_roots),
    cls_g(tri(110, 72, MUT, 0) + tri(250, 72, MUT, 0), "fade", f_roots + 0.4),
    cls_g(ring(110, 46, CORAL, 22) + ring(250, 46, CORAL, 22), "pop", f_nine + 0.3),
    cls_g(bold(180, 52, "≠", 24, CORAL), "pop", f_nine + 0.3),
    cls_g(bold(180, 131, "look further down?", 14, MUT), "fade", f_further),
    # panel 2: roots match
    cls_g(mini_node(110, 186, 5, r=17) + mini_node(250, 186, 5, r=17), "pop", f_both),
    cls_g(ring(110, 186, LIME, 22) + ring(250, 186, LIME, 22), "pop", f_both + 0.5),
    cls_g(bold(180, 192, "=", 24, LIME), "pop", f_both + 0.5),
    cls_g(tri(110, 212, LIME, 0) + tri(250, 212, LIME, 0), "fade", f_left),
    cls_g(bold(180, 278, "what is still left to check?", 14, LIME), "fade", f_left + 0.8),
]
figs["ThinkPair"] = "\n".join(think)

# =====================================================================================
# The obvious way: write both trees out as lists
# =====================================================================================
OW = "Write both trees out as lists, then compare."
CELLS_X0, CW_ = 52, 27
la, lb = [], []
write_out(build([5, 3, 8, 1, 4]), la)
write_out(build([5, 3, 8, 1, 6]), lb)
assert la == [5, 3, 1, None, None, 4, None, None, 8, None, None] and len(la) == len(lb) == 11
assert lb[5] == 6 and [i for i in range(11) if la[i] != lb[i]] == [5]


def cell(i, y, v, color=LW, ink=G, h=26, x0=CELLS_X0, w=CW_, fs=14, dash_ink=MUT):
    x = x0 + i * w
    if v is None:
        body = (f'<rect x="{x + 1}" y="{y}" width="{w - 2}" height="{h}" rx="5" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'
                f'<text x="{x + w / 2:g}" y="{y + h / 2 + 5:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{dash_ink}">–</text>')
    else:
        body = (f'<rect x="{x + 1}" y="{y}" width="{w - 2}" height="{h}" rx="5" fill="{color}"/>'
                f'<text x="{x + w / 2:g}" y="{y + h / 2 + 5:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')
    return body


ga, gb = geo_pair(y0=24, dy=36, dxs=(40, 20, 10), r=14, fs=14, sx=10, sdy=20, sr=5)
YA, YB = 146, 178
o_first = at(OW, "Walk the first", 1, 3.0)
o_dash = at(OW, "dash", 1, 7.0)
o_second = at(OW, "second tree", 1, 10.0)
o_then = at(OW, "Then compare the", 1, 14.5)
o_end = speech_end(OW, 18.0)


def visits(tree, vals_list):
    ev = trace_write(build(vals_list))
    return [("n", e[1]) if e[0] == "node" else ("e", e[1], e[2]) for e in ev]


def path_of_events(tree, ev):
    """Turn the visits into tree paths, in the same order as write_out."""
    out = []

    def go(path):
        if path not in tree:
            out.append(path)
            return
        out.append(path)
        go(path + "L")
        go(path + "R")

    go("")
    assert len(out) == len(ev)
    for p, e in zip(out, ev):
        assert (p in tree) == (e[0] == "n")
    return out


EVA = visits(A, [5, 3, 8, 1, 4])
EVB = visits(B, [5, 3, 8, 1, 6])
PA = path_of_events(A, EVA)
PB = path_of_events(B, EVB)
o_same = at(OW, "Do the same", 1, 8.4)
span_a = (o_first + 0.5, o_first + 0.5 + 3.4)
span_b = (o_same + 0.3, o_same + 0.3 + 2.7)
ta = [span_a[0] + k * (span_a[1] - span_a[0]) / 10 for k in range(11)]
tb = [span_b[0] + k * (span_b[1] - span_b[0]) / 10 for k in range(11)]
ow = [
    cls_g(draw_tree(A, ga, show_empty=True), "up", 0.2),
    cls_g(draw_tree(B, gb, show_empty=True), "up", 0.4),
    txt(46, YA + 18, "first", 12, MUT, anchor="end", cls="fade", d=0.4),
    txt(46, YB + 18, "second", 12, MUT, anchor="end", cls="fade", d=0.4),
]
for i, (p, t) in enumerate(zip(PA, ta)):
    lit = node_svg(A, p, ga, "path") if p in A else stub_svg(p, ga, LIME, LIME)
    ow.append(cls_g(lit, "fade", t))
    ow.append(cls_g(cell(i, YA, la[i]), "pop", t + 0.1))
for i, (p, t) in enumerate(zip(PB, tb)):
    lit = node_svg(B, p, gb, "path") if p in B else stub_svg(p, gb, LIME, LIME)
    ow.append(cls_g(lit, "fade", t))
    ow.append(cls_g(cell(i, YB, lb[i]), "pop", t + 0.1))
ptsa = [where(A, p, ga) for p in PA]
ptsb = [where(B, p, gb) for p in PB]
# the first ring is put away when the second starts
ow.append(life(walk(ring(*ptsa[-1], LW, 20, 2.5), ptsa, ta[1:]), ta[0] - 0.2, ta[-1] + 0.8))
ow.append(cls_g(walk(ring(*ptsb[-1], LW, 20, 2.5), ptsb, tb[1:]), "fade", tb[0] - 0.2))
tc0 = max(o_then + 0.3, span_b[1] + 0.7)
tc = [tc0 + 0.27 * k for k in range(6)]
for i in range(6):
    ok = la[i] == lb[i]
    ow.append(mark(CELLS_X0 + i * CW_ + CW_ / 2, 226, ok, tc[i], fs=15))
ow.append(panel(y=238, h=48, d=0.3))
ow.append(swap_text(180, 268, ["two lists, one per tree", "walk the first tree", "walk the second tree", "compare, entry by entry", "4 against 6: not the same ✗"],
                    [0.4, o_first, o_same, tc0 - 0.3, tc[5] + 0.1], fs=15, final_fill=CORAL))
figs["ListWalk"] = "\n".join(s for s in ow if s)

# =====================================================================================
# The trap: leave out the dashes
# =====================================================================================
TP = "Leave out the dashes and it goes wrong."
p_skip = at(TP, "Skip the dashes", 1, 3.0)
p_left = at(TP, "left three", 1, 5.5)
p_right = at(TP, "right three", 1, 8.5)
p_match = at(TP, "The lists match", 1, 12.0)
p_dash = at(TP, "dashes carry", 1, 15.5)
GT = Geo(0, 0, 36, (26,), 13, 14, 8, 18, 5)
gx, gy = GT._replace(cx=88, y0=34), GT._replace(cx=272, y0=34)
trap = [
    cls_g(draw_tree(TL, gx, show_empty=False) + stub_svg("R", gx), "up", 0.2),
    cls_g(draw_tree(TR, gy) + stub_svg("L", gy), "up", 0.4),
    txt(180, 52, "vs", 13, MUT, cls="fade", d=0.4),
]
# row 1: no dashes
r1 = 112
trap.append(txt(180, r1 - 6, "without dashes", 13, MUT, cls="fade", d=p_skip))


def mini_row(cx, y, vals, color=LW, ink=G, w=24, h=24, fs=14, d0=0.0, cls_="pop", dt=0.12):
    out = []
    x0 = cx - w * len(vals) / 2
    for i, v in enumerate(vals):
        out.append(cls_g(cell(i, y, v, color, ink, h=h, x0=x0, w=w, fs=fs), cls_, d0 + dt * i))
    return "".join(out)


trap.append(mini_row(88, r1, [5, 3], d0=p_left))
trap.append(mini_row(272, r1, [5, 3], d0=p_right))
trap.append(cls_g(bold(180, r1 + 17, "=", 22, CORAL), "pop", p_match))
trap.append(cls_g(bold(180, r1 + 50, "equal lists, different trees ✗", 15, CORAL), "fade", p_match + 0.3))
# row 2: with dashes
r2 = 196
trap.append(txt(180, r2 - 6, "with dashes", 13, MUT, cls="fade", d=p_dash))
trap.append(mini_row(88, r2, [5, 3, None, None, None], d0=p_dash + 0.2, dt=0.1))
trap.append(mini_row(272, r2, [5, None, 3, None, None], d0=p_dash + 0.2, dt=0.1))
x1 = 88 - 60 + 24 + 12
x2 = 272 - 60 + 24 + 12
trap.append(cls_g(f'<rect x="{88 - 60 + 24 + 1}" y="{r2 - 3}" width="22" height="30" rx="6" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
                  f'<rect x="{272 - 60 + 24 + 1}" y="{r2 - 3}" width="22" height="30" rx="6" fill="none" stroke="{CORAL}" stroke-width="2.5"/>', "pop", p_dash + 1.0))
trap.append(cls_g(bold(180, r2 + 17, "≠", 22, LIME), "pop", p_dash + 1.0))
trap.append(cls_g(bold(180, r2 + 50, "now they differ ✓", 15, LIME), "fade", p_dash + 1.3))
figs["Trap"] = "\n".join(trap)

# =====================================================================================
# The cost of the lists
# =====================================================================================
CT = "It writes everything before it compares anything."
c_roots = at(CT, "roots are", 1, 3.0)
c_full = at(CT, "full", 1, 8.0)
c_twice = at(CT, "twice", 1, 11.0)
c_hund = at(CT, "hundred", 1, 17.0)
lp = [5, 3, 1, None, None, 4, None, None, 8, None, None]
lq = [9] + lp[1:]
cost = [
    txt(46, 46 + 19, "first", 12, MUT, anchor="end", cls="fade", d=c_roots - 0.3),
    txt(46, 104 + 19, "second", 12, MUT, anchor="end", cls="fade", d=c_roots - 0.3),
]
fill_t = [c_full - 0.3 + 0.17 * i for i in range(11)]
for i in range(11):
    cost.append(cls_g(cell(i, 46, lp[i], h=28), "pop", fill_t[i] if i else c_roots))
    cost.append(cls_g(cell(i, 104, lq[i], h=28), "pop", fill_t[i] if i else c_roots))
cmp_t = max(fill_t[-1] + 0.8, c_twice - 0.5)
# entries after the first differing one are never needed: they are dimmed
cost.append(cls_g(f'<rect x="{CELLS_X0 + CW_ + 1}" y="44" width="{10 * CW_ - 2}" height="92" rx="8" fill="{G}" opacity="0.62"/>', "fade", cmp_t + 0.6))
cost.append(cls_g(f'<rect x="{CELLS_X0 + 1}" y="44" width="{CW_ - 2}" height="92" rx="8" fill="none" stroke="{CORAL}" stroke-width="2.5"/>', "pop", cmp_t))
cost.append(cls_g(bold(CELLS_X0 + CW_ / 2, 158, "5 ≠ 9 ✗", 14, CORAL, anchor="start"), "pop", cmp_t + 0.2))
cost.append(cls_g(txt(CELLS_X0 + 6.5 * CW_, 124 + 52, "never needed", 13, MUT), "fade", cmp_t + 0.9))
cost.append(panel(y=186, h=100, d=c_twice - 0.5))
cost.append(cls_g(bold(20, 212, "each spot is handled twice", 14, LW, anchor="start") + txt(20, 230, "once to write it, once to compare it", 13, MUT, anchor="start"), "fade", c_twice))
cost.append(cls_g(bold(20, 258, "100 nodes each", 15, LW, anchor="start") +
                  bold(340, 258, "2 lists of 201 entries", 15, CORAL, anchor="end"), "fade", c_hund))
cost.append(txt(180, 277, "100 nodes write 201 entries, with the dashes", 12, MUT, cls="fade", d=c_hund + 0.4))
figs["CostWrite"] = "\n".join(s for s in cost if s)

# =====================================================================================
# The key idea: roots, then both sides
# =====================================================================================
KT = "Match the roots, then ask the same of both sides."
k_pat = at(KT, "This is", 1, 2.5)
k_roots = at(KT, "roots match", 1, 9.0)
k_left = at(KT, "left subtrees", 1, 12.5)
k_right = at(KT, "right subtrees", 1, 16.0)
k_sub = at(KT, "A subtree", 1, 19.0)
ga, gb = geo_pair(y0=84, dy=40, dxs=(40, 20, 10), r=14, fs=14)


def left_box(geo, color, d):
    x = geo.cx - 78
    return cls_g(f'<rect x="{x}" y="{geo.y0 + 40 - 24}" width="76" height="86" rx="18" fill="none" stroke="{color}" stroke-width="2.5" stroke-dasharray="5 4"/>', "pop", d)


def right_box(geo, color, d):
    x, y = pos("R", geo)
    return cls_g(f'<circle cx="{x}" cy="{y}" r="23" fill="none" stroke="{color}" stroke-width="2.5" stroke-dasharray="5 4"/>', "pop", d)


key = [
    cls_g(f'<rect x="40" y="8" width="280" height="34" rx="17" fill="{LIME}"/>'
          f'<text x="180" y="30" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 9</text>', "pop", k_pat),
    cls_g(draw_tree(A, ga), "fade", 0.2), cls_g(draw_tree(A, gb), "fade", 0.2),
    cls_g(node_svg(A, "", ga, "path") + node_svg(A, "", gb, "path") + ring(*pos("", ga), LIME, 20) + ring(*pos("", gb), LIME, 20), "pop", k_roots),
    left_box(ga, LIME, k_left), left_box(gb, LIME, k_left),
    right_box(ga, LW, k_right), right_box(gb, LW, k_right),
    cls_g(bold(180, ga.y0 + 6, "=", 24, LIME), "pop", k_roots),
    cls_g(bold(180, ga.y0 + 50, "?", 22, LIME), "pop", k_left),
    cls_g(bold(180, ga.y0 + 90, "?", 22, LW), "pop", k_right),
    panel(y=198, h=88, d=0.3),
]
key.append(cls_g(f'<circle cx="28" cy="222" r="6" fill="{LIME}"/>' + txt(44, 227, "the roots match", 15, LW, anchor="start", extra=' font-weight="600"'), "up", k_roots))
key.append(cls_g(f'<rect x="22" y="236" width="12" height="12" rx="3" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="3 2.5"/>' + txt(44, 247, "the left subtrees are the same", 15, LW, anchor="start", extra=' font-weight="600"'), "up", k_left))
key.append(cls_g(f'<rect x="22" y="256" width="12" height="12" rx="6" fill="none" stroke="{LW}" stroke-width="2.5" stroke-dasharray="3 2.5"/>' + txt(44, 267, "the right subtrees are the same", 15, LW, anchor="start", extra=' font-weight="600"'), "up", k_right))
figs["KeyIdea"] = "\n".join(key)

# =====================================================================================
# Why it works: four cases cover every pair
# =====================================================================================
WT = "Four cases decide every pair."
w_rows = [at(WT, "Both empty", 1, 4.0), at(WT, "Only one empty", 1, 7.0), at(WT, "Both there", 1, 10.0), at(WT, "Otherwise", 1, 14.0)]
w_chk = at(WT, "Check for empty", 1, 19.0)
cases = [("both empty", (None, None), "same ✓", LIME),
         ("only one empty", (3, None), "different ✗", CORAL),
         ("numbers differ", (3, 4), "different ✗", CORAL),
         ("numbers agree", (3, 3), "ask the children", LW)]
why = []
for k, (lab, (a, b), verdict, col) in enumerate(cases):
    y = 10 + k * 64
    d = w_rows[k] - 0.3
    why.append(cls_g(f'<rect x="8" y="{y}" width="344" height="56" rx="12" fill="{P}"/>', "up", d))
    why.append(cls_g(mini_node(36, y + 28, a, empty=a is None) + mini_node(80, y + 28, b, empty=b is None), "fade", d + 0.15))
    why.append(txt(104, y + 33, lab, 14, MUT, anchor="start", cls="fade", d=d + 0.2))
    why.append(cls_g(bold(340, y + 34, verdict, 16, col, anchor="end"), "pop", d + 0.5))
why.append(caption("Look for an empty spot first.", w_chk, y=282))
figs["FourCases"] = "\n".join(why)


# =====================================================================================
# The walks: both trees at once, the calls as chips, one line of words
# =====================================================================================
def pair_walk(tree_p, tree_q, events, times, geo_p, geo_q, msgs, final_note=None, never=None, cap=None, chip_y=170):
    """events from trace_pairs, times one per event. msgs: (time, text, colour)."""
    assert len(events) == len(times)
    out = [cls_g(draw_tree(tree_p, geo_p, show_empty=True), "fade", 0.2), cls_g(draw_tree(tree_q, geo_q, show_empty=True), "fade", 0.2)]
    out.append(txt(14, chip_y - 8, "calls", 12, MUT, anchor="start", cls="fade", d=0.3))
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


# ----- walk 1: five, three, eight, one, four against five, three, eight, one, six -----
WK = "One bad leaf ends the whole check."
ok1, EV1 = trace_pairs(build([5, 3, 8, 1, 4]), build([5, 3, 8, 1, 6]))
assert ok1 is False and len(EV1) == 12
gwa, gwb = geo_pair(y0=26, dy=38, dxs=(40, 20, 10), r=14, fs=14, sx=10, sdy=20, sr=5)
ph = [("two fives", 1, 3.0), ("three and three", 1, 6.0), ("one and one", 1, 9.0), ("Both children", 1, 11.5), ("Both children", 1, 11.5), ("Both children", 1, 11.5),
      ("true", 1, 13.5), ("four meets six", 1, 15.5), ("false", 1, 18.0), ("Three is false", 1, 19.5), ("five is false", 1, 21.0)]
tw = {
    0: at(WK, "two fives", 1, 3.0),
    1: at(WK, "three and three", 1, 6.0),
    2: at(WK, "one and one", 1, 9.0),
    3: at(WK, "Both children", 1, 11.5),
    5: at(WK, "Both children", 1, 11.5) + 0.7,
    7: at(WK, "that pair is true", 1, 14.0, end=True),
    8: at(WK, "four meets six", 1, 16.0),
    9: at(WK, "so false", 1, 19.0),
    10: at(WK, "Three is false", 1, 20.0),
    11: at(WK, "five is false", 1, 21.5),
}
# events: 0 call(5,5) 1 call(3,3) 2 call(1,1) 3 call(-,-) 4 ret 5 call(-,-) 6 ret 7 ret(1,1) 8 call(4,6) 9 ret(4,6) 10 ret(3,3) 11 ret(5,5)
tw[4] = tw[3] + 0.5
tw[6] = tw[5] + 0.5
tw[7] = max(tw[7], tw[6] + 0.5)
tw[8] = max(tw[8], tw[7] + 0.5)
tw[9] = max(tw[9], tw[8] + 0.8)
tt = increasing([tw[i] for i in range(12)], 0.35)
msgs1 = [(0.4, "two trees, two roots", MUT), (tt[0], "5 and 5 match: ask the left", LW), (tt[1], "3 and 3 match: ask the left", LW),
         (tt[2], "1 and 1 match: ask the left", LW), (tt[3], "both left sides empty: true", LIME), (tt[5], "both right sides empty: true", LIME),
         (tt[7], "1 and 1: true", LIME), (tt[8], "right pair of 3: 4 and 6", LW), (tt[9], "4 and 6 differ: false ✗", CORAL),
         (tt[10], "right pair is false: false", CORAL), (tt[11], "left pair is false: false", CORAL)]
never = [cls_g(ring(*pos("R", gwb), MUT, 18, 2) + ring(*pos("R", gwa), MUT, 18, 2), "fade", tt[11] + 0.6),
         txt(pos("R", gwa)[0], pos("R", gwa)[1] + 43, "never asked", 12, MUT, cls="fade", d=tt[11] + 0.7),
         txt(pos("R", gwb)[0], pos("R", gwb)[1] + 43, "never asked", 12, MUT, cls="fade", d=tt[11] + 0.7)]
figs["Walk"] = pair_walk(A, B, EV1, tt, gwa, gwb, msgs1, never="\n".join(never),
                         cap=caption("false: no need to look right.", tt[11] + 1.4, y=282, color=LIME))

# ----- walk 2: the shape trap, five and a left three against five and a right three -----
SW = "A different shape fails at an empty spot."
ok2, EV2 = trace_pairs(build([5, 3]), build([5, None, 3]))
assert ok2 is False and len(EV2) == 4
gsa, gsb = geo_pair(y0=34, dy=54, dxs=(40,), r=17, fs=17, sx=14, sdy=28, sr=6)
sw = [at(SW, "Five meets five", 1, 3.0), at(SW, "One tree has", 1, 7.0), at(SW, "Only one is empty", 1, 12.0), at(SW, "never asked", 1, 15.0)]
ts = increasing([sw[0], sw[1], sw[2], sw[2] + 1.0], 0.5)
TS, TS2 = {"": 5, "L": 3}, {"": 5, "R": 3}
msgs2 = [(0.4, "5 and 5 hold the same number", MUT), (ts[0], "5 and 5 match: ask the left", LW),
         (ts[1], "3 against an empty spot", LW), (ts[2], "only one is empty: false ✗", CORAL), (ts[3], "false goes back up", CORAL)]
hl = cls_g(ring(*pos("L", gsa), CORAL, 24) + ring(*stub("L", gsb), CORAL, 16), "pop", ts[2])
figs["ShapeWalk"] = pair_walk(TS, TS2, EV2, ts, gsa, gsb, msgs2, never=hl, chip_y=170 + 10,
                              cap=caption("The empty spot gave it away.", ts[3] + 1.4, y=282, color=LIME))

# =====================================================================================
# The code
# =====================================================================================
CD = "Three checks, then two questions."
c_start = at(CD, "both are empty", 1, 3.0) - 0.2
c_one = at(CD, "only one", 1, 6.0) - 0.2
c_differ = at(CD, "numbers differ", 1, 9.0) - 0.2
c_other = at(CD, "Otherwise", 1, 12.0) - 0.2
SAME = [
    (0, [("def ", K), ("is_same(p, q):", W)]),
    (1, [("if ", K), ("p ", W), ("is None and ", K), ("q ", W), ("is None", K), (":", W)]),
    (2, [("return ", K), ("True", K)]),
    (1, [("if ", K), ("p ", W), ("is None or ", K), ("q ", W), ("is None", K), (":", W)]),
    (2, [("return ", K), ("False", K)]),
    (1, [("if ", K), ("p.val != q.val:", W)]),
    (2, [("return ", K), ("False", K)]),
    (1, [("return ", K), ("(is_same(p.left, q.left) ", W), ("and", K)]),
    (3, [("is_same(p.right, q.right))", W)]),
]
CY0, LH = 14, 24


def bar(i, j, t_in, t_out=None):
    y = CY0 + 44 + i * LH - 16
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * LH - 2}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


def tag(i, s, t, color=LIME):
    y = CY0 + 44 + i * LH
    return txt(340, y, s, 13, color, anchor="end", extra=' font-weight="600"', cls="fade", d=t)


bars = [bar(1, 2, c_start, c_one - 0.05), bar(3, 4, c_one, c_differ - 0.05), bar(5, 6, c_differ, c_other - 0.05), bar(7, 8, c_other)]
figs["Code"] = (code_window(SAME, y0=CY0, lh=LH, under=bars) + "\n" + tag(2, "both empty", c_start + 0.1) + tag(4, "one empty", c_one + 0.1, CORAL)
                + tag(6, "differ", c_differ + 0.1, CORAL) + tag(8, "both", c_other + 0.1)
                + "\n" + caption("True only if every pair is.", c_other + 2.0, y=284))

# code on the card must match solution.py, line for line
src = open(os.path.join(HERE, "solution.py")).read().split("\n")


def shown(lines):
    return ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines]


def block(name):
    i = next(k for k, l in enumerate(src) if l.startswith(f"def {name}("))
    j = i + 1
    while j < len(src) and (src[j] == "" or src[j].startswith(" ")):
        j += 1
    return [l for l in src[i:j] if l.strip()]


assert shown(SAME) == block("is_same"), (shown(SAME), block("is_same"))

# =====================================================================================
# The cost: three bars at 100 nodes
# =====================================================================================
CS = "Same time, much less memory."
s_time = at(CS, "time in proportion", 1, 3.0)
s_lists = at(CS, "The lists", 1, 6.5)
s_calls = at(CS, "calls hold", 1, 12.0)
s_line = at(CS, "long line", 1, 17.0)
s_stop = at(CS, "stop at the first", 1, 20.0)
SCALE = 328 / 402
cost2 = [
    cls_g(f'<rect x="16" y="8" width="328" height="34" rx="10" fill="{P}"/>'
          f'<text x="180" y="30" text-anchor="middle" font-size="14" fill="{LW}">time: each spot is visited about once</text>', "up", s_time - 0.2),
    bold(180, 66, "extra memory, 100 nodes in each tree", 14, LW, cls="fade", d=s_lists - 0.6),
    txt(16, 92, "the two lists", 13, MUT, anchor="start", cls="fade", d=s_lists),
    f'<rect class="grow" style="--d:{s_lists + 0.1:.2f}s" x="16" y="100" width="328" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 140, "402 entries", 14, CORAL, anchor="end", cls="fade", d=s_lists + 0.9),
    txt(16, 166, "open calls, one long line", 13, MUT, anchor="start", cls="fade", d=s_line - 0.3),
    f'<rect class="grow" style="--d:{s_line:.2f}s" x="16" y="174" width="{100 * SCALE:.1f}" height="22" rx="5" fill="{LW}"/>',
    bold(16 + 100 * SCALE + 8, 191, "100 calls", 14, LW, anchor="start", cls="fade", d=s_line + 0.8),
    txt(16, 220, "open calls, balanced tree", 13, MUT, anchor="start", cls="fade", d=s_calls),
    f'<rect class="grow" style="--d:{s_calls + 0.1:.2f}s" x="16" y="228" width="{max(7 * SCALE, 3):.1f}" height="22" rx="2" fill="{LIME}"/>',
    bold(16 + 7 * SCALE + 10, 245, "7 calls", 14, LIME, anchor="start", cls="fade", d=s_calls + 0.8),
    txt(344, 270, "bars drawn to scale", 12, MUT, anchor="end", cls="fade", d=s_line + 1.0),
    caption("It can stop at the first mismatch.", s_stop, y=288),
]
figs["Cost"] = "\n".join(cost2)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert name == "Code" or "None" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
for w in WARN:
    print("WARNING: default used for", w, file=sys.stderr)
