"""Generate the lc-serialize-and-deserialize-binary-tree short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-serialize-and-deserialize-binary-tree/figures.py src/components/shorts/figures/lc-serialize-and-deserialize-binary-tree
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
Traces and code come from the tested module solution.py.
"""
import json, os, re, sys
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (from_paths, open_counts, serialize, serialize_levels, serialize_spots,  # noqa: E402
                      trace_read, trace_write)

SLUG = "lc-serialize-and-deserialize-binary-tree"
OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W, S = LIME, LW, MUT

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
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


# ---------- helpers (from the two-pointers, tree-dfs and lc-same-tree templates) ----------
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


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", fills=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    keep = [k for k in range(len(values)) if k + 1 == len(values) or times[k + 1] - times[k] >= 0.7]
    values = [values[k] for k in keep]
    times = [times[k] for k in keep]
    fills = [fills[k] for k in keep] if fills else None
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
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


def arrow(x1, y1, x2, y2, color=LW, w=2.5, cls="", d=None):
    """A straight arrow with a small head at (x2, y2)."""
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - 9 * math.cos(a - 0.45), y2 - 9 * math.sin(a - 0.45)
    hx2, hy2 = x2 - 9 * math.cos(a + 0.45), y2 - 9 * math.sin(a + 0.45)
    at_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{at_}><path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{hx1:.1f} {hy1:.1f} L{x2:g} {y2:g} L{hx2:.1f} {hy2:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/></g>')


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
E = {"": 6, "L": 2, "R": 9, "LR": 4, "RR": 13}     # the example tree
E_PRE = serialize(from_paths(E))
TOK = E_PRE.split(",")
assert E_PRE == "6,2,#,4,#,#,9,#,13,#,#" and len(TOK) == 11
NODE_STYLE = {"on": (LW, G), "path": (LIME, G), "done": (MID, LW), "bad": (CORAL, INK), "panel": (P, LW)}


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


def cell(x, y, v, w=28, h=28, fs=14, color=LW, ink=G, mark_ink=MUT, code=True):
    """One entry of a written line: a number on a light chip, or a hash mark on a dark one."""
    c = ' class="code"' if code else ""
    if v == "#" or v is None:
        return (f'<rect x="{x + 1:g}" y="{y:g}" width="{w - 2}" height="{h}" rx="5" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'
                f'<text{c} x="{x + w / 2:g}" y="{y + h / 2 + 5:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{mark_ink}">#</text>')
    return (f'<rect x="{x + 1:g}" y="{y:g}" width="{w - 2}" height="{h}" rx="5" fill="{color}"/>'
            f'<text{c} x="{x + w / 2:g}" y="{y + h / 2 + 5:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')


def paper(x, y, w=88, h=74, lines=4, color=LW):
    """A sheet of text, its lines drawn as bars: the format is not shown."""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{color}"/>']
    for i in range(lines):
        lw = w - 24 - (18 if i == lines - 1 else (i % 2) * 8)
        out.append(f'<rect x="{x + 12}" y="{y + 14 + i * 14}" width="{lw}" height="6" rx="3" fill="{MUT}"/>')
    return "".join(out)


def mark(x, y, ok, d, fs=17):
    col = LIME if ok else CORAL
    return cls_g(f'<text x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{col}">{"✓" if ok else "✗"}</text>', "pop", d)


figs = {}

# =====================================================================================
# Cover: a tree, a sheet of text, the same tree again
# =====================================================================================
gc1 = Geo(82, 70, 44, (40, 20), 15, 15, 12, 24, 5)
gc2 = gc1._replace(cx=278)
figs["Cover"] = "\n".join([
    bold(gc1.cx, 30, "tree", 13, MUT, cls="fade", d=0.1),
    bold(180, 30, "text", 13, MUT, cls="fade", d=0.1),
    bold(gc2.cx, 30, "same tree", 13, MUT, cls="fade", d=0.1),
    cls_g(draw_tree(E, gc1), "up", 0.2),
    cls_g(paper(150, 58, 60, 70, 4), "pop", 0.8),
    arrow(130, 93, 146, 93, LIME, 2.5, "fade", 0.7),
    arrow(214, 93, 230, 93, LIME, 2.5, "fade", 1.1),
    cls_g(draw_tree(E, gc2), "up", 1.2),
    cls_g(f'<rect x="100" y="196" width="160" height="48" rx="24" fill="{LIME}"/>'
          f'<text x="180" y="228" text-anchor="middle" font-size="22" font-weight="600" fill="{G}" class="h">match ✓</text>', "pop", 1.7),
    caption("Write it down. Build it back.", 2.1, y=278),
])

# =====================================================================================
# The problem: write the tree as text, then build it back
# =====================================================================================
T1 = "Write the tree as text, then build it back."
p_one = at(T1, "One turns", 1, 3.0)
p_other = at(T1, "The other reads", 1, 6.5)
p_fmt = at(T1, "The format", 1, 10.0)
p_match = at(T1, "must match", 1, 12.5)
gp1 = Geo(84, 46, 42, (40, 20), 15, 15, 12, 24, 5)
gp2 = Geo(180, 168, 42, (40, 20), 15, 15, 12, 24, 5)
# the rebuilt tree appears row by row
rows_t = [p_other + 0.9, p_other + 1.5, p_other + 2.1]
prob = [
    bold(gp1.cx, 22, "a tree", 13, MUT, cls="fade", d=0.2),
    cls_g(draw_tree(E, gp1), "up", 0.3),
    arrow(146, 82, 214, 82, LIME, 2.5, "fade", p_one + 0.3),
    bold(180, 72, "serialize", 13, LIME, cls="fade", d=p_one + 0.3),
    cls_g(paper(226, 44, 98, 76, 4), "pop", p_one + 0.8),
    bold(275, 140, "one line of text", 13, MUT, cls="fade", d=p_one + 0.9),
    arrow(256, 150, 222, 172, LIME, 2.5, "fade", p_other),
    bold(296, 176, "deserialize", 13, LIME, cls="fade", d=p_other + 0.1),
]
for p in sorted(E, key=len):
    if p:
        prob.append(cls_g(edge_line(pos(p[:-1], gp2), pos(p, gp2)), "fade", rows_t[len(p)]))
for p in sorted(E, key=len):
    prob.append(cls_g(node_svg(E, p, gp2), "pop", rows_t[len(p)]))
prob.append(cls_g(bold(56, 196, "format:", 13, MUT) + bold(56, 214, "your choice", 13, LW), "fade", p_fmt))
prob.append(caption("Same shape, same numbers.", p_match + 0.3, y=284))
figs["TheProblem"] = "\n".join(prob)

# =====================================================================================
# The rules: empty tree, negative numbers and commas, one long line
# =====================================================================================
RT = "Up to ten thousand nodes, and negative numbers."
r_empty = at(RT, "can be empty", 1, 4.0)
r_nothing = at(RT, "Even no tree", 1, 5.5)
r_minus = at(RT, "Numbers go", 1, 8.0)
r_comma = at(RT, "put a comma", 1, 11.0)
r_twelve = at(RT, "twelve", 1, 13.5)
r_line = at(RT, "one long line", 1, 16.0)
rules = [bold(180, 26, "0 to 10,000 nodes, values -1000 to 1000", 14, LIME, cls="fade", d=0.3)]
# row 1: the empty tree still writes something
y = 40
rules.append(cls_g(f'<rect x="8" y="{y}" width="344" height="70" rx="12" fill="{P}"/>', "up", r_empty - 0.3))
rules.append(txt(20, y + 22, "an empty tree", 13, MUT, anchor="start", cls="fade", d=r_empty - 0.2))
rules.append(cls_g(f'<circle cx="56" cy="{y + 46}" r="12" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="3 3.5"/>', "fade", r_empty))
rules.append(arrow(80, y + 46, 118, y + 46, LIME, 2.5, "fade", r_nothing))
rules.append(cls_g(paper(128, y + 26, 54, 40, 2), "pop", r_nothing + 0.2))
rules.append(cls_g(bold(340, y + 51, "still writes text", 15, LIME, anchor="end"), "pop", r_nothing + 0.5))
# row 2: commas
y = 118
rules.append(cls_g(f'<rect x="8" y="{y}" width="344" height="90" rx="12" fill="{P}"/>', "up", r_minus - 0.3))
rules.append(txt(20, y + 22, "no comma", 13, MUT, anchor="start", cls="fade", d=r_comma))
rules.append(cls_g(cell(100, y + 6, "1", 26) + cell(126, y + 6, "2", 26), "pop", r_comma + 0.2))
rules.append(cls_g(bold(176, y + 26, "or", 13, MUT) + cell(196, y + 6, "12", 36), "pop", r_twelve))
rules.append(cls_g(bold(340, y + 26, "? ✗", 16, CORAL, anchor="end"), "pop", r_twelve + 0.3))
rules.append(txt(20, y + 66, "with commas", 13, MUT, anchor="start", cls="fade", d=r_twelve + 0.8))
rules.append(cls_g(f'<text class="code" x="124" y="{y + 71}" font-size="15" font-weight="600" fill="{LW}">1,2</text>'
                   f'<text x="168" y="{y + 71}" font-size="15" font-weight="600" fill="{MUT}">≠</text>'
                   f'<text class="code" x="190" y="{y + 71}" font-size="15" font-weight="600" fill="{LW}">12</text>'
                   f'<text class="code" x="226" y="{y + 71}" font-size="15" font-weight="600" fill="{LW}">-1000</text>', "fade", r_twelve + 1.0))
rules.append(cls_g(bold(340, y + 71, "✓", 16, LIME, anchor="end"), "pop", r_twelve + 1.3))
# row 3: one long line
y = 216
rules.append(cls_g(f'<rect x="8" y="{y}" width="344" height="74" rx="12" fill="{P}"/>', "up", r_line - 0.3))
rules.append(txt(20, y + 22, "one long line", 13, MUT, anchor="start", cls="fade", d=r_line - 0.2))
chain = []
for j in range(5):
    cx, cy = 40 + j * 26, y + 36 + j * 6
    if j:
        chain.append(edge_line((cx - 26, cy - 6), (cx, cy), MUT, 2))
    chain.append(f'<circle cx="{cx}" cy="{cy}" r="7" fill="{LW}"/>')
chain.append(txt(168, y + 66, "…", 15, MUT))
rules.append(cls_g("".join(chain), "fade", r_line))
rules.append(cls_g(bold(340, y + 51, "10,000 deep", 15, CORAL, anchor="end"), "pop", r_line + 0.6))
figs["TheRules"] = "\n".join(rules)

# =====================================================================================
# Think first: are the numbers alone enough?
# =====================================================================================
TF = "Are the numbers alone enough?"
f_left = at(TF, "Six with a left", 1, 4.0)
f_right = at(TF, "Six with a right", 1, 7.5)
f_cannot = at(TF, "cannot tell", 1, 11.0)
f_what = at(TF, "What else", 1, 13.0)
GT = Geo(0, 60, 46, (36,), 17, 16, 10, 20, 5)
gl, gr = GT._replace(cx=94), GT._replace(cx=266)
TL, TR = {"": 6, "L": 2}, {"": 6, "R": 2}
think = [
    cls_g(f'<rect x="8" y="10" width="166" height="190" rx="12" fill="{P}"/><rect x="186" y="10" width="166" height="190" rx="12" fill="{P}"/>', "fade", 0.2),
    txt(94, 30, "left child", 13, MUT, cls="fade", d=f_left),
    txt(266, 30, "right child", 13, MUT, cls="fade", d=f_right),
    cls_g(draw_tree(TL, gl), "up", f_left),
    cls_g(draw_tree(TR, gr), "up", f_right),
]
for x, t in ((94, f_left), (266, f_right)):
    think.append(cls_g(cell(x - 30, 150, "6", 30, 30, 15) + cell(x, 150, "2", 30, 30, 15), "pop", t + 1.0))
think.append(cls_g(bold(180, 172, "=", 24, CORAL), "pop", f_cannot))
think.append(cls_g(bold(180, 232, "the same text, two trees ✗", 15, CORAL), "fade", f_cannot + 0.3))
think.append(caption("What else must the text say?", f_what, y=272, color=LIME))
figs["ThinkNumbers"] = "\n".join(think)

# =====================================================================================
# The obvious way: number every spot, row by row
# =====================================================================================
OW = "Number every spot, row by row."
s_root = at(OW, "spot one", 1, 2.0)
s_kids = at(OW, "children of spot", 1, 4.0)
s_write = at(OW, "Write every spot", 1, 9.0)
s_mark = at(OW, "hash mark", 1, 13.0)
s_read = at(OW, "To read it back", 1, 16.0)
s_end = speech_end(OW, 22.0)
SPOTS = serialize_spots(from_paths(E)).split(",")
assert SPOTS == ["6", "2", "9", "#", "4", "#", "13"]
gs = Geo(180, 40, 48, (80, 40), 16, 15, 0, 0, 0)
SPOT_PATH = {1: "", 2: "L", 3: "R", 4: "LL", 5: "LR", 6: "RL", 7: "RR"}
sp = []
for k in range(2, 8):
    p = SPOT_PATH[k]
    if p in E:
        sp.append(cls_g(edge_line(pos(p[:-1], gs), pos(p, gs)), "fade", 0.2))
    else:
        sp.append(cls_g(edge_line(pos(p[:-1], gs), pos(p, gs), MID, 1.5, dash=True), "fade", 0.2))
for k in range(1, 8):
    p = SPOT_PATH[k]
    x, y = pos(p, gs)
    if p in E:
        sp.append(cls_g(node_svg(E, p, gs), "fade", 0.2))
    else:
        sp.append(cls_g(f'<circle cx="{x:g}" cy="{y:g}" r="14" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="3 3.5"/>', "fade", 0.2))
# spot numbers, root first, then the rest
t_lab = [s_root + 0.2] + [s_kids + 0.5 + 0.35 * j for j in range(6)]
for k in range(1, 8):
    x, y = pos(SPOT_PATH[k], gs)
    sp.append(cls_g(f'<rect x="{x - 23:g}" y="{y - 33:g}" width="16" height="16" rx="4" fill="{LIME}"/>'
                    f'<text x="{x - 15:g}" y="{y - 20.5:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{G}">{k}</text>', "pop", t_lab[k - 1]))
# the written line
RX0, RW, RY = 40, 40, 176
t_cell = [s_write + 0.3 + 0.4 * j for j in range(7)]
for k in range(1, 8):
    x = RX0 + (k - 1) * RW
    sp.append(txt(x + RW / 2, RY - 6, str(k), 12, LIME, cls="fade", d=t_cell[k - 1]))
    sp.append(cls_g(cell(x + 4, RY, SPOTS[k - 1], RW - 8, 30, 15), "pop", t_cell[k - 1] + 0.05))
# a ring walks the spots in number order while they are written
ptsS = [pos(SPOT_PATH[k], gs) for k in range(1, 8)]
sp.append(life(walk(ring(*ptsS[-1], LW, 21, 2.5), ptsS, t_cell[1:]), t_cell[0], t_cell[-1] + 0.8))
# reading back: spot 2 finds 4 and 5
c2 = RX0 + 1 * RW + RW / 2
c4, c5 = RX0 + 3 * RW + RW / 2, RX0 + 4 * RW + RW / 2
arc = (f'<path class="draw" style="--d:{s_read + 0.4:.2f}s" pathLength="1" d="M{c2:g} 208 Q{(c2 + c4) / 2:g} 236 {c4:g} 210" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
       f'<path class="draw" style="--d:{s_read + 0.8:.2f}s" pathLength="1" d="M{c2:g} 208 Q{(c2 + c5) / 2:g} 246 {c5:g} 210" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
sp.append(arc)
sp.append(panel(y=250, h=40, d=0.3))
sp.append(swap_text(180, 276, ["root: spot 1", "children of k: 2k and 2k + 1", "write spots 1 to 7, # if empty", "read: spot 2 finds 4 and 5"],
                    [0.4, s_kids, s_write, s_read], fs=15))
figs["Spots"] = "\n".join(s for s in sp if s)

# =====================================================================================
# The cost of numbered spots: a thin line of right children
# =====================================================================================
CT = "A thin tree needs a million spots."
c_line = at(CT, "line of nodes", 1, 2.5)
c_spots = at(CT, "spots one, three", 1, 6.0)
c_double = at(CT, "doubles", 1, 9.0)
c_twenty = at(CT, "Twenty nodes", 1, 11.0)
c_room = at(CT, "empty spot still", 1, 14.0)
LINE = {"R" * j: v for j, v in enumerate([6, 9, 13, 2])}
LINE_SPOTS = serialize_spots(from_paths(LINE)).split(",")
assert len(LINE_SPOTS) == 15 and [k + 1 for k, v in enumerate(LINE_SPOTS) if v != "#"] == [1, 3, 7, 15]
cost = []
lx = [44 + 40 * j for j in range(4)]
ly = [30 + 30 * j for j in range(4)]
nums = [1, 3, 7, 15]
for j in range(4):
    t = c_line + 0.3 + 0.35 * j
    piece = ""
    if j:
        ux, uy = (lx[j] - lx[j - 1]) / 50, (ly[j] - ly[j - 1]) / 50
        piece += edge_line((lx[j - 1] + 13 * ux, ly[j - 1] + 13 * uy), (lx[j] - 13 * ux, ly[j] - 13 * uy), MUT, 2)
    piece += (f'<circle cx="{lx[j]}" cy="{ly[j]}" r="13" fill="{LW}"/>'
              f'<text x="{lx[j]}" y="{ly[j] + 5}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">{LINE["R" * j]}</text>')
    cost.append(cls_g(piece, "pop", t))
    cost.append(cls_g(bold(lx[j] - 26, ly[j] + 5, str(nums[j]), 13, LIME, anchor="end"), "pop", c_spots + 0.45 * j))
cost.append(cls_g(bold(340, 46, "spot = 2 × spot + 1", 14, LW, anchor="end") + txt(340, 66, "it doubles every step", 13, MUT, anchor="end"), "fade", c_double))
# the 15 written spots
CX0, CW = 22, 21
t_c = [c_double + 0.6 + 0.08 * k for k in range(15)]
for k in range(15):
    v = LINE_SPOTS[k]
    cost.append(cls_g(cell(CX0 + k * CW, 150, v, CW, 26, 12), "pop", t_c[k]))
cost.append(cls_g(bold(180, 196, "4 nodes, 15 spots, 11 of them #", 14, LW), "fade", t_c[-1] + 0.3))
cost.append(panel(y=210, h=78, d=c_twenty - 0.4))
cost.append(cls_g(bold(20, 236, "20 nodes", 15, LW, anchor="start") + bold(340, 236, "1,048,575 spots", 15, CORAL, anchor="end"), "fade", c_twenty))
cost.append(cls_g(bold(20, 260, "10,000 nodes", 15, LW, anchor="start") + bold(340, 260, "3,011 digit spot", 15, CORAL, anchor="end"), "fade", c_twenty + 1.0))
cost.append(cls_g(txt(180, 280, "every empty spot keeps room for its children", 12, MUT), "fade", c_room))
figs["SpotsCost"] = "\n".join(cost)

# =====================================================================================
# The key idea: write node, left side, right side; one mark per empty spot
# =====================================================================================
KT = "Mark an empty spot once, and nothing below it."
k_pat = at(KT, "This is", 1, 2.5)
k_write = at(KT, "Write the node", 1, 7.5)
k_pre = at(KT, "pre-order", 1, 14.0)
k_mark = at(KT, "An empty spot", 1, 15.0)
k_end = speech_end(KT, 19.0)
gk = Geo(180, 70, 40, (76, 38), 15, 15, 14, 26, 6)
EVW = trace_write(from_paths(E))
assert [str(e[2]) if e[0] == "node" else "#" for e in EVW] == TOK
PW = [e[1] for e in EVW]
TX0, TW, TY = 26, 28, 216
span = (k_write + 0.3, max(k_write + 7.0, k_end - 0.8))
tk = [span[0] + j * (span[1] - span[0]) / 10 for j in range(11)]
key = [
    cls_g(f'<rect x="40" y="8" width="280" height="34" rx="17" fill="{LIME}"/>'
          f'<text x="180" y="30" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 9</text>', "pop", k_pat),
    cls_g(draw_tree(E, gk, show_empty=True), "fade", 0.2),
]
for j, (p, t) in enumerate(zip(PW, tk)):
    lit = node_svg(E, p, gk, "path") if p in E else stub_svg(p, gk, LIME, LIME)
    key.append(cls_g(lit, "fade", t))
    key.append(cls_g(cell(TX0 + j * TW, TY, TOK[j], TW), "pop", t + 0.1))
ptsW = [where(E, p, gk) for p in PW]
key.append(life(walk(ring(*ptsW[-1], LW, 20, 2.5), ptsW, tk[1:]), tk[0] - 0.2, tk[-1] + 0.8))
key.append(swap_text(180, 272, ["node, left side, right side", "11 entries: 5 numbers, 6 marks"], [k_write, tk[-1] + 0.9], fs=15,
                     fills=[LW, LIME]))
figs["KeyIdea"] = "\n".join(key)

# =====================================================================================
# Why it works: a number opens two spots, a mark opens none
# =====================================================================================
WT = "A number opens two spots. A mark opens none."
w_one = at(WT, "one open spot", 1, 3.5)
w_num = at(WT, "A number fills", 1, 6.0)
w_mark = at(WT, "A hash mark just", 1, 9.5)
w_next = at(WT, "always knows", 1, 12.0)
w_zero = at(WT, "hits zero", 1, 14.5)
w_five = at(WT, "Five nodes", 1, 17.0)
CNT = open_counts(E_PRE)
assert CNT == [2, 3, 2, 3, 2, 1, 2, 1, 2, 1, 0]
WX0, WW, WY = 62, 26, 12
why = [txt(WX0 - 8, 30, "entries", 12, MUT, anchor="end", cls="fade", d=0.2)]
for j, v in enumerate(TOK):
    why.append(cls_g(cell(WX0 + j * WW, WY, v, WW), "fade", 0.3))
# open-spot columns: one square per open spot, the start column first
BASE, SQ = 150, 11
why.append(txt(180, 82, "open spots after each entry", 13, MUT, cls="fade", d=w_one - 0.3))
cols = [1] + CNT
t_cols = [w_one + 0.2] + [max(w_next, w_num + 2.5) + 0.25 * j for j in range(11)]
xs = [WX0 - 22] + [WX0 + j * WW + WW / 2 for j in range(11)]
for j, (c, t, x) in enumerate(zip(cols, t_cols, xs)):
    stack = "".join(f'<rect x="{x - 9:g}" y="{BASE - (i + 1) * (SQ + 2):g}" width="18" height="{SQ}" rx="2" fill="{LIME if j else LW}"/>' for i in range(c))
    lab = bold(x, BASE + 18, str(c), 13, LIME if c else LW)
    why.append(cls_g(stack + lab, "up" if j else "pop", t))
why.append(txt(WX0 - 22, BASE + 34, "start", 12, MUT, cls="fade", d=w_one))
# the two rules
why.append(cls_g(cell(18, 200, "9", 28) + bold(54, 219, "fills one, opens two: +1", 14, LW, anchor="start"), "fade", w_num))
why.append(cls_g(cell(18, 234, "#", 28) + bold(54, 253, "fills one: −1", 14, LW, anchor="start"), "fade", w_mark))
why.append(cls_g(bold(344, 219, "0 left:", 14, LIME, anchor="end") + bold(344, 239, "the end ✓", 14, LIME, anchor="end"), "pop", max(w_zero, t_cols[-1] + 0.3)))
why.append(caption("5 numbers + 6 marks = 11 entries", w_five, y=286, color=LIME))
figs["OpenSpots"] = "\n".join(why)


# =====================================================================================
# The walks: reading the line back. A cursor on the entries, the tree growing, the open calls as chips
# =====================================================================================
_, EVR = trace_read(E_PRE)
assert len(EVR) == 22
gr = Geo(180, 86, 40, (76, 38), 15, 15, 14, 26, 6)
RTX0, RTW, RTY = 26, 28, 12
CHIP_Y = 204


def read_walk(times, first, last, msgs, hint=None, done_before=()):
    """times: event index -> time, for events first..last. Nodes read before `first` are drawn settled.
    Layers, bottom to top: entries, edges, empty spots, nodes, chips, cursor, words."""
    base, edges, spots, nodes, chips = [], [], [], [], []
    used_before = {e[2] for e in EVR[:first] if e[0] == "call"}
    for j, v in enumerate(TOK):
        c = cell(RTX0 + j * RTW, RTY, v, RTW)
        base.append(f'<g opacity="0.45">{c}</g>' if j in used_before else c)
    # calls still open when the card starts
    stack = []
    for e in EVR[:first]:
        if e[0] == "call":
            stack.append(e)
        else:
            stack.pop()
    open_paths = {e[1] for e in stack}
    # the tree read before this card: settled
    for p in done_before:
        if p in E:
            if p:
                edges.append(edge_line(pos(p[:-1], gr), pos(p, gr), MUT, 3))
            nodes.append(node_svg(E, p, gr, "done"))
        else:
            edges.append(edge_line(pos(p[:-1], gr), stub(p, gr), MID, 2, dash=True))
            spots.append(stub_svg(p, gr, G, MUT))
    for e in stack:
        if e[1]:
            edges.append(edge_line(pos(e[1][:-1], gr), pos(e[1], gr), LIME, 3))
        nodes.append(node_svg(E, e[1], gr, "path"))
    if hint:
        edges.append(hint[0])
        spots.append(hint[1])
    ret_t = {EVR[k][1]: times[k] for k in range(first, last + 1) if EVR[k][0] == "return"}
    depth = len(stack)
    chips_open = {e[1]: (0.0, d, e[2]) for d, e in enumerate(stack)}
    cursor_pts, cursor_t = [], []
    for k in range(first, last + 1):
        e, t = EVR[k], times[k]
        path, i = e[1], e[2]
        v = TOK[i]
        if e[0] == "call":
            chips_open[path] = (t, depth, i)
            depth += 1
            cursor_pts.append((RTX0 + i * RTW + RTW / 2, RTY + 36))
            cursor_t.append(t)
            base.append(cls_g(f'<rect x="{RTX0 + i * RTW + 1}" y="{RTY}" width="{RTW - 2}" height="28" rx="5" fill="{G}" opacity="0.55"/>', "fade", t + 0.5))
            if v == "#":
                edges.append(life(edge_line(pos(path[:-1], gr), stub(path, gr), LIME, 2.5), t + 0.1, ret_t.get(path)))
                spots.append(life(stub_svg(path, gr, LIME, LIME), t + 0.1, ret_t.get(path), "pop"))
            else:
                if path:
                    edges.append(edge_line(pos(path[:-1], gr), pos(path, gr), LIME, 3, "draw", t + 0.05))
                nodes.append(cls_g(node_svg(E, path, gr, "path"), "pop", t + 0.1))
        else:
            depth -= 1
            t_in, dep, i_in = chips_open.pop(path)
            if v == "#":
                edges.append(cls_g(edge_line(pos(path[:-1], gr), stub(path, gr), MID, 2, dash=True), "fade", t))
                spots.append(cls_g(stub_svg(path, gr, G, MUT), "fade", t))
            else:
                if path:
                    edges.append(cls_g(edge_line(pos(path[:-1], gr), pos(path, gr), MUT, 3), "fade", t))
                nodes.append(cls_g(node_svg(E, path, gr, "done"), "fade", t))
            chip = chip_svg(dep, v)
            inner = cls_g(chip, "up", t_in) if t_in > 0 else chip
            chips.append(cls_g(inner, "out", t))
    for path, (t_in, dep, i) in chips_open.items():
        chip = chip_svg(dep, TOK[i])
        chips.append(cls_g(chip, "up", t_in) if t_in > 0 else chip)
    tri = lambda x, y: f'<path d="M{x:g} {y - 8:g} l-7 10 h14 z" fill="{LIME}"/>'
    cur = [cls_g(walk(tri(*cursor_pts[-1]), cursor_pts, cursor_t[1:]), "fade", cursor_t[0] - 0.1)] if cursor_pts else []
    words = [txt(14, CHIP_Y - 8, "open calls", 12, MUT, anchor="start", cls="fade", d=0.3), panel(y=244, h=40, d=0.3),
             swap_text(180, 270, [m[1] for m in msgs], [m[0] for m in msgs], fs=15, fills=[m[2] for m in msgs])]
    return "\n".join(base + edges + spots + nodes + chips + cur + words)


def chip_svg(dep, v):
    x = 14 + dep * 66
    num = v != "#"
    return (f'<rect x="{x}" y="{CHIP_Y}" width="60" height="28" rx="8" fill="{LW if num else P}" stroke="{MID}" stroke-width="1.5"/>'
            f'<text x="{x + 30}" y="{CHIP_Y + 19}" text-anchor="middle" font-size="14" font-weight="600" fill="{G if num else MUT}">{esc(v)}</text>')


# events: 0 call 6 | 1 call 2 | 2 call # (LL) | 3 ret | 4 call 4 | 5 call # | 6 ret | 7 call # | 8 ret | 9 ret 4 | 10 ret 2
# 11 call 9 | 12 call # | 13 ret | 14 call 13 | 15 call # | 16 ret | 17 call # | 18 ret | 19 ret 13 | 20 ret 9 | 21 ret 6
W1 = "Read the entries in the same order."
a_six = at(W1, "Read six", 1, 3.0)
a_two = at(W1, "Read two", 1, 6.5)
a_hash = at(W1, "Next is a hash mark", 1, 9.0)
a_four = at(W1, "Read four", 1, 12.5)
a_two_h = at(W1, "Two hash marks", 1, 15.5)
a_close = at(W1, "spots of four", 1, 17.0, end=True)
a_fin = at(W1, "Two is finished", 1, 18.5)
a_right = at(W1, "moves on to its right", 1, 20.5)
t1 = {0: a_six, 1: a_two, 2: a_hash, 3: a_hash + 0.9, 4: a_four, 5: a_two_h, 6: a_two_h + 0.5, 7: a_two_h + 0.9, 8: a_two_h + 1.4,
      9: a_close + 0.1, 10: a_fin}
tt1 = increasing([t1[k] for k in range(11)], 0.35)
t1 = dict(enumerate(tt1))
msgs1 = [(0.4, "read the entries left to right", MUT), (t1[0], "6: make a node, build its left", LW), (t1[1], "2: make a node, build its left", LW),
         (t1[2], "#: the left of 2 is empty", MUT), (t1[4], "4: the right of 2", LW), (t1[5], "# and #: both spots of 4 empty", MUT),
         (t1[10], "2 is finished", LIME), (a_right, "6 moves on to its right", LIME)]
hint = (cls_g(edge_line(pos("", gr), stub("R", gr), LIME, 2, dash=True), "fade", a_right + 0.2),
        cls_g(f'<circle cx="{stub("R", gr)[0]:g}" cy="{stub("R", gr)[1]:g}" r="8" fill="{G}" stroke="{LIME}" stroke-width="2" stroke-dasharray="3 2.5"/>', "pop", a_right + 0.2))
figs["ReadLeft"] = read_walk(t1, 0, 10, msgs1, hint=hint)

W2 = "Each call stops where its part ends."
b_nine = at(W2, "Read nine", 1, 2.5)
b_hash = at(W2, "A hash mark", 1, 5.0)
b_thirteen = at(W2, "Thirteen", 1, 7.5)
b_two = at(W2, "two hash marks", 1, 9.5)
b_close = at(W2, "close it", 1, 11.0, end=True)
b_nret = at(W2, "Nine returns", 1, 12.0)
b_six = at(W2, "then six", 1, 13.0)
b_every = at(W2, "Every entry", 1, 14.0)
t2 = {11: b_nine, 12: b_hash, 13: b_hash + 0.9, 14: b_thirteen, 15: b_two, 16: b_two + 0.5, 17: b_two + 0.9, 18: b_two + 1.4,
      19: b_close + 0.1, 20: b_nret, 21: b_six}
tt2 = increasing([t2[k] for k in range(11, 22)], 0.35)
t2 = {k: tt2[k - 11] for k in range(11, 22)}
msgs2 = [(0.4, "6 still waits for its right", MUT), (t2[11], "9: the right of 6", LW), (t2[12], "#: the left of 9 is empty", MUT),
         (t2[14], "13: the right of 9", LW), (t2[15], "# and #: both spots of 13 empty", MUT), (t2[20], "9 returns", LIME),
         (t2[21], "6 returns: the tree is back", LIME), (b_every, "every entry used once ✓", LIME)]
figs["ReadRight"] = read_walk(t2, 11, 21, msgs2, done_before=["L", "LL", "LR", "LRL", "LRR"])

# =====================================================================================
# The code: writer and reader
# =====================================================================================
WRITE = [
    (0, [("def ", K), ("serialize(root):", W)]),
    (1, [("out = []", W)]),
    (1, [("def ", K), ("write(node):", W)]),
    (2, [("if ", K), ("node ", W), ("is None", K), (":", W)]),
    (3, [("out.append(", W), ('"#"', S), (")", W)]),
    (3, [("return", K)]),
    (2, [("out.append(str(node.val))", W)]),
    (2, [("write(node.left)", W)]),
    (2, [("write(node.right)", W)]),
    (1, [("write(root)", W)]),
    (1, [("return ", K), ('","', S), (".join(out)", W)]),
]
READ = [
    (0, [("def ", K), ("deserialize(data):", W)]),
    (1, [("vals = iter(data.split(", W), ('","', S), ("))", W)]),
    (1, [("def ", K), ("read():", W)]),
    (2, [("v = next(vals)", W)]),
    (2, [("if ", K), ("v == ", W), ('"#"', S), (":", W)]),
    (3, [("return ", K), ("None", K)]),
    (2, [("node = Node(int(v))", W)]),
    (2, [("node.left = read()", W)]),
    (2, [("node.right = read()", W)]),
    (2, [("return ", K), ("node", W)]),
    (1, [("return ", K), ("read()", W)]),
]
CY0, LH = 8, 23


def bar(i, j, t_in, t_out=None):
    y = CY0 + 44 + i * LH - 16
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * LH - 2}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


def tag(i, s, t, color=LIME):
    y = CY0 + 44 + i * LH
    return txt(340, y, s, 13, color, anchor="end", extra=' font-weight="600"', cls="fade", d=t)


CW1 = "Writing is a walk that adds to a list."
cw_empty = at(CW1, "For an empty spot", 1, 3.0) - 0.2
cw_num = at(CW1, "Otherwise add", 1, 6.0) - 0.2
cw_join = at(CW1, "At the end", 1, 10.0) - 0.2
bars = [bar(3, 5, cw_empty, cw_num - 0.05), bar(6, 8, cw_num, cw_join - 0.05), bar(9, 10, cw_join)]
figs["CodeWrite"] = (code_window(WRITE, y0=CY0, lh=LH, under=bars) + "\n" + tag(4, "empty", cw_empty + 0.1, MUT)
                     + tag(7, "node, left, right", cw_num + 0.1) + tag(10, "6,2,#,…", cw_join + 0.1, MUT))

CR1 = "Reading takes one entry per call."
cr_split = at(CR1, "Split the text", 1, 3.0) - 0.2
cr_next = at(CR1, "Each call takes", 1, 5.5) - 0.2
cr_hash = at(CR1, "A hash mark means", 1, 8.0) - 0.2
cr_num = at(CR1, "A number makes", 1, 10.5) - 0.2
bars = [bar(1, 1, cr_split, cr_next - 0.05), bar(3, 3, cr_next, cr_hash - 0.05), bar(4, 5, cr_hash, cr_num - 0.05), bar(6, 9, cr_num)]
figs["CodeRead"] = (code_window(READ, y0=CY0, lh=LH, under=bars) + "\n" + tag(5, "empty spot", cr_hash + 0.1, MUT)
                    + tag(8, "left, then right", cr_num + 0.1))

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


assert shown(WRITE) == block("serialize"), (shown(WRITE), block("serialize"))
assert shown(READ) == block("deserialize"), (shown(READ), block("deserialize"))

# =====================================================================================
# The cost: a million spots against forty one entries
# =====================================================================================
CS = "From a million spots to forty one entries."
q_spots = at(CS, "numbered spots write", 1, 3.5)
q_marks = at(CS, "Marking each", 1, 7.0)
q_any = at(CS, "A tree of n nodes", 1, 10.0)
q_time = at(CS, "both functions", 1, 14.0)
line20 = from_paths({"R" * j: j for j in range(20)})
n_spots = len(serialize_spots(line20).split(","))
n_pre = len(serialize(line20).split(","))
assert (n_spots, n_pre) == (1048575, 41)
cost2 = [
    bold(180, 26, "a line of 20 nodes", 15, LW, cls="fade", d=0.3),
    txt(16, 56, "numbered spots", 13, MUT, anchor="start", cls="fade", d=q_spots),
    f'<rect class="grow" style="--d:{q_spots + 0.1:.2f}s" x="16" y="64" width="328" height="24" rx="5" fill="{CORAL}"/>',
    bold(344, 106, "1,048,575 entries", 15, CORAL, anchor="end", cls="fade", d=q_spots + 0.9),
    txt(16, 132, "one mark per empty spot", 13, MUT, anchor="start", cls="fade", d=q_marks),
    f'<rect class="grow" style="--d:{q_marks + 0.1:.2f}s" x="16" y="140" width="2" height="24" rx="1" fill="{LIME}"/>',
    bold(26, 158, "41 entries", 15, LIME, anchor="start", cls="fade", d=q_marks + 0.6),
    txt(344, 182, "bars to scale: 41 is a sliver", 12, MUT, anchor="end", cls="fade", d=q_marks + 1.0),
    panel(y=196, h=90, d=q_any - 0.3),
    cls_g(bold(20, 222, "any tree of n nodes", 15, LW, anchor="start") + bold(340, 222, "2n + 1 entries", 15, LIME, anchor="end"), "fade", q_any),
    cls_g(bold(20, 248, "10,000 nodes", 15, LW, anchor="start") + bold(340, 248, "20,001 entries", 15, LIME, anchor="end"), "fade", q_any + 1.2),
    cls_g(txt(180, 274, "time: in proportion to the entries", 13, MUT), "fade", q_time),
]
figs["Cost"] = "\n".join(cost2)

# =====================================================================================
# Watch out: ten thousand calls in a row; keep the open spots on your own stack
# =====================================================================================
WO = "A line ten thousand deep breaks the calls."
o_calls = at(WO, "ten thousand calls", 1, 4.0)
o_past = at(WO, "goes past", 1, 7.0)
o_crash = at(WO, "crashes", 1, 9.0)
o_own = at(WO, "Keep the open spots", 1, 10.5)
o_pop = at(WO, "Pop a spot", 1, 13.5)
o_push = at(WO, "push its right spot", 1, 15.5)
deep = [
    cls_g(f'<rect x="8" y="8" width="166" height="284" rx="12" fill="{P}"/><rect x="186" y="8" width="166" height="284" rx="12" fill="{P}"/>', "fade", 0.2),
    bold(91, 30, "the call stack", 13, MUT, cls="fade", d=0.3),
    bold(269, 30, "your own stack", 13, MUT, cls="fade", d=o_own - 0.2),
]
# a tower of calls, bottom up, past a limit line
LIMIT_Y = 101
for j in range(9):
    y = 248 - j * 22
    lab = "…" if j == 7 else ("call 10,000" if j == 8 else f"call {j + 1}")
    t = o_calls - 0.6 + 0.22 * j
    deep.append(cls_g(f'<rect x="22" y="{y}" width="104" height="18" rx="5" fill="{LW if y > LIMIT_Y else CORAL}"/>'
                      f'<text x="74" y="{y + 13.5}" text-anchor="middle" font-size="12" font-weight="600" fill="{G if y > LIMIT_Y else INK}">{lab}</text>', "up", t))
deep.append(cls_g(f'<path d="M16 {LIMIT_Y + 13} H132" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="6 4"/>', "fade", o_past))
deep.append(cls_g(bold(91, 280, "default limit: crash ✗", 13, CORAL), "pop", o_crash))
deep.append(cls_g(bold(166, LIMIT_Y + 17, "limit", 12, CORAL, anchor="end"), "fade", o_past + 0.2))
# own stack: open spots as chips, a loop with no deep calls
steps = [("pop a spot", LW, o_pop), ("fill it", LW, o_pop + 0.9), ("number? push", LIME, o_push), ("its right spot,", LIME, o_push + 0.5), ("then its left", LIME, o_push + 1.0)]
for j, (s, col, t) in enumerate(steps):
    deep.append(cls_g(bold(269, 70 + j * 24, s, 14, col), "fade", t))
for j in range(3):
    y = 230 - j * 26
    labs = ["right of 6", "right of 2", "left of 2"]
    deep.append(cls_g(f'<rect x="208" y="{y}" width="122" height="22" rx="6" fill="{LW}"/>'
                      f'<text x="269" y="{y + 16}" text-anchor="middle" font-size="13" font-weight="600" fill="{G}">{labs[j]}</text>', "up", o_own + 0.3 + 0.3 * j))
deep.append(cls_g(bold(269, 280, "a list: no limit ✓", 13, LIME), "pop", o_push + 1.6))
figs["TooDeep"] = "\n".join(s for s in deep if s)

# =====================================================================================
# Another way: the problem's own format, row by row
# =====================================================================================
AW = "The problem's own format goes row by row."
v_rows = at(AW, "write trees row by row", 1, 3.0)
v_queue = at(AW, "with a queue", 1, 5.0)
v_part = at(AW, "part eight", 1, 8.0)
v_spots = at(AW, "It is the numbered spots", 1, 10.0)
v_room = at(AW, "no room kept", 1, 12.0)
v_short = at(AW, "stays short", 1, 15.0)
F = {"": 6, "R": 9, "RR": 13}
f_spots = serialize_spots(from_paths(F)).split(",")
f_rows = serialize_levels(from_paths(F)).split(",")
assert f_spots == ["6", "#", "9", "#", "#", "#", "13"] and f_rows == ["6", "#", "9", "#", "13"]
ga = Geo(110, 30, 40, (56, 28), 14, 14, 0, 0, 0)
SP = {1: "", 2: "L", 3: "R", 4: "LL", 5: "LR", 6: "RL", 7: "RR"}
row = []
for k in range(2, 8):
    p = SP[k]
    row.append(edge_line(pos(p[:-1], ga), pos(p, ga), MUT if p in F else MID, 2 if p in F else 1.5, dash=p not in F))
for k in range(1, 8):
    p = SP[k]
    x, y = pos(p, ga)
    if p in F:
        row.append(node_svg(F, p, ga))
    else:
        row.append(f'<circle cx="{x:g}" cy="{y:g}" r="12" fill="none" stroke="{CORAL if k in (4, 5) else MUT}" stroke-width="2" stroke-dasharray="3 3.5"/>')
    row.append(f'<text x="{x + 15:g}" y="{y - 13:g}" font-size="12" font-weight="600" fill="{LIME}">{k}</text>')
aw = [cls_g("".join(row), "fade", 0.2),
      cls_g(bold(296, 46, "below an", 13, CORAL) + bold(296, 64, "empty spot:", 13, CORAL) + bold(296, 82, "spots 4 and 5", 13, CORAL), "fade", v_room)]
RX, RWW = 64, 36
aw.append(txt(56, 150, "spots", 13, MUT, anchor="end", cls="fade", d=v_spots - 0.4))
for k, v in enumerate(f_spots):
    aw.append(cls_g(cell(RX + k * RWW, 132, v, RWW - 4, 28), "pop", v_spots - 0.3 + 0.12 * k))
aw.append(cls_g(f'<path d="M{RX + 3 * RWW + 2} 128 L{RX + 5 * RWW - 6} 164 M{RX + 5 * RWW - 6} 128 L{RX + 3 * RWW + 2} 164" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>', "pop", v_room + 0.4))
aw.append(txt(56, 204, "rows", 13, MUT, anchor="end", cls="fade", d=v_room + 0.8))
for k, v in enumerate(f_rows):
    aw.append(cls_g(cell(RX + k * RWW, 186, v, RWW - 4, 28), "pop", v_room + 0.9 + 0.12 * k))
aw.append(cls_g(f'<rect x="40" y="226" width="280" height="30" rx="15" fill="{P}"/>'
                f'<text x="180" y="246" text-anchor="middle" font-size="13" font-weight="600" fill="{LW}">a queue, as in Coding Patterns, part 8</text>', "fade", v_part))
aw.append(caption("Short, and no deep calls.", v_short, y=282))
figs["RowByRow"] = "\n".join(aw)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert name.startswith("Code") or "None" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
for w in WARN:
    print("WARNING: default used for", w, file=sys.stderr)
