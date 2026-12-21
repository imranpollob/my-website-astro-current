"""Generate the lc-validate-binary-search-tree short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-validate-binary-search-tree/figures.py src/components/shorts/figures/lc-validate-binary-search-tree
Walk timings come from the narration's word timings (public/shorts/lc-validate-binary-search-tree/audio/manifest.json).
Traces and code come from the tested module solution.py.
"""
import json, os, re, sys
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import build, trace_inorder, trace_range, trace_scan, scan_count  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW
NEG, INF = "\u2212\u221e", "\u221e"      # minus infinity, infinity

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-validate-binary-search-tree", "audio", "manifest.json")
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


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", code=False, fills=None, anchor="middle"):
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
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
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


def ring(x, y, color=LIME, r=19, w=3, dash=False):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"{da}/>'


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


# ---------- trees: the good tree and the bad one (the six swapped for a nine) ----------
Geo = namedtuple("Geo", "cx y0 dy dxs r fs")
TREE_V = {"": 8, "L": 4, "R": 12, "LL": 2, "LR": 6, "RL": 10, "RR": 15}
TREE_B = dict(TREE_V, LR=9)
NODE_STYLE = {"on": (LW, G), "path": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK), "panel": (P, LW)}


def as_paths(node, path=""):
    if node is None:
        return {}
    d = {path: node.val}
    d.update(as_paths(node.left, path + "L"))
    d.update(as_paths(node.right, path + "R"))
    return d


GOOD_LIST = [8, 4, 12, 2, 6, 10, 15]
BAD_LIST = [8, 4, 12, 2, 9, 10, 15]
assert as_paths(build(GOOD_LIST)) == TREE_V and as_paths(build(BAD_LIST)) == TREE_B


def pos(path, geo):
    x = geo.cx
    for i, ch in enumerate(path):
        x += (-1 if ch == "L" else 1) * geo.dxs[i]
    return x, geo.y0 + len(path) * geo.dy


def edge_line(a, b, color=MUT, w=2, cls="", d=None, dash=False):
    at_ = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    da = ' stroke-dasharray="3 4"' if dash else ""
    return f'<path{at_} d="M{a[0]:g} {a[1]:g} L{b[0]:g} {b[1]:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{da}/>'


def node_svg(tree, path, geo, state="on", label=None, r=None):
    x, y = pos(path, geo)
    fill, ink = NODE_STYLE[state]
    s = f'<circle cx="{x:g}" cy="{y:g}" r="{r or geo.r}" fill="{fill}"/>'
    t = tree[path] if label is None else label
    return s + f'<text x="{x:g}" y="{y + geo.fs * 0.36:g}" text-anchor="middle" font-size="{geo.fs}" font-weight="600" fill="{ink}">{esc(str(t))}</text>'


def draw_tree(tree, geo, states=None, skip=(), edge=MUT):
    states = states or {}
    out = []
    for p in sorted(tree, key=len):
        if p:
            out.append(edge_line(pos(p[:-1], geo), pos(p, geo), edge))
    for p in sorted(tree, key=len):
        if p not in skip:
            out.append(node_svg(tree, p, geo, states.get(p, "on")))
    return "\n".join(out)


def mark(x, y, ok, d, fs=17):
    col = LIME if ok else CORAL
    return cls_g(f'<text x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{col}">{"✓" if ok else "✗"}</text>', "pop", d)


def box_around(paths, geo, color, pad=26, dash=True):
    pts = [pos(p, geo) for p in paths]
    x0, x1 = min(p[0] for p in pts) - pad, max(p[0] for p in pts) + pad
    y0, y1 = min(p[1] for p in pts) - pad, max(p[1] for p in pts) + pad
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x0:g}" y="{y0:g}" width="{x1 - x0:g}" height="{y1 - y0:g}" rx="20" fill="none" stroke="{color}" stroke-width="2.5"{da}/>'


def subtree(path, tree):
    return [p for p in tree if p.startswith(path)]


figs = {}

# =====================================================================================
# Cover: a good tree and a bad one, with the answers
# =====================================================================================
gl, gr = Geo(90, 50, 50, (40, 20), 14, 14), Geo(270, 50, 50, (40, 20), 14, 14)
figs["Cover"] = "\n".join([
    cls_g(draw_tree(TREE_V, gl), "up", 0.2),
    cls_g(draw_tree(TREE_B, gr, states={"LR": "bad"}), "up", 0.5),
    cls_g(f'<rect x="38" y="196" width="104" height="44" rx="22" fill="{LIME}"/>'
          f'<text x="90" y="226" text-anchor="middle" font-size="22" font-weight="600" fill="{G}" class="h">true</text>', "pop", 1.2),
    cls_g(f'<rect x="218" y="196" width="104" height="44" rx="22" fill="{CORAL}"/>'
          f'<text x="270" y="226" text-anchor="middle" font-size="22" font-weight="600" fill="{INK}" class="h">false</text>', "pop", 1.6),
    caption("One number out of place.", 2.1, y=278),
])

# =====================================================================================
# The problem: smaller goes left, bigger goes right
# =====================================================================================
T = "Smaller goes left, bigger goes right."
geo = Geo(180, 32, 62, (80, 44), 19, 17)
p_eight = at(T, "Take eight", 1, 6.0)
p_small = at(T, "Four, two and six", 1, 8.0)
p_big = at(T, "Twelve, ten and fifteen", 1, 11.5)
p_four = at(T, "Take four", 1, 15.0)
p_same = at(T, "same rule holds", 1, 17.0)
bl = box_around(subtree("L", TREE_V), geo, LIME, pad=26)
br = box_around(subtree("R", TREE_V), geo, LW, pad=26)
xl, xr = pos("L", geo)[0], pos("R", geo)[0]
prob = [
    cls_g(draw_tree(TREE_V, geo), "up", 0.2),
    life(ring(*pos("", geo), LW, 25), p_eight, p_four - 0.2, "pop"),
    life(bl, p_small - 0.2, p_four - 0.2, "pop"),
    life(bold(xl, 206, "all smaller than 8", 15, LIME), p_small, p_four - 0.2),
    life(cls_g("".join(node_svg(TREE_V, p, geo, "path") for p in ("L", "LL", "LR")), "fade", 0), p_small, p_four - 0.2),
    life(br, p_big - 0.2, p_four - 0.2, "pop"),
    life(bold(xr, 206, "all bigger than 8", 15, LW), p_big, p_four - 0.2),
    life(ring(*pos("L", geo), LIME, 25), p_four, None, "pop"),
    cls_g(bold(pos("LL", geo)[0], pos("LL", geo)[1] + 36, "< 4", 15, LIME), "pop", p_four + 0.5),
    cls_g(bold(pos("LR", geo)[0], pos("LR", geo)[1] + 36, "> 4", 15, LIME), "pop", p_four + 0.9),
    caption("The same rule, at every node.", p_same + 0.2, y=284),
]
figs["TheProblem"] = "\n".join(prob)

# =====================================================================================
# One number out of place
# =====================================================================================
T = "One number out of place makes it false."
geo = Geo(180, 34, 62, (80, 44), 19, 17)
o_swap = at(T, "swap the six", 1, 3.0)
o_left = at(T, "The left side", 1, 6.5)
o_nine = at(T, "Nine is bigger", 1, 11.0)
o_false = at(T, "The answer is false", 1, 15.0)
o_one = at(T, "Just one", 1, 17.5)
x9, y9 = pos("LR", geo)
xr0, yr0 = pos("", geo)
arc = f'<path class="draw" style="--d:{o_nine + 0.2:.2f}s" pathLength="1" d="M{x9 + 6:g} {y9 - 20:g} Q{x9 + 60:g} {y9 - 70:g} {xr0 - 12:g} {yr0 + 20:g}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-dasharray="1 0" stroke-linecap="round"/>'
two = [
    cls_g(draw_tree(TREE_V, geo, skip=("LR",)), "up", 0.2),
    life(node_svg(TREE_V, "LR", geo, "on"), 0.2, o_swap, "up"),
    cls_g(node_svg(TREE_B, "LR", geo, "bad"), "pop", o_swap + 0.3),
    cls_g(box_around(subtree("L", TREE_B), geo, LIME, pad=26), "pop", o_left),
    cls_g(bold(pos("L", geo)[0], 206, "left of 8: 4, 2, 9", 15, LIME), "fade", o_left + 0.3),
    arc,
    cls_g(bold(xr0 + 30, yr0 + 6, "9 > 8 ✗", 16, CORAL, anchor="start"), "pop", o_nine + 0.5),
    cls_g(f'<rect x="108" y="226" width="144" height="46" rx="23" fill="{CORAL}"/>'
          f'<text x="180" y="258" text-anchor="middle" font-size="24" font-weight="600" fill="{INK}" class="h">false</text>', "pop", o_false),
    txt(180, 288, "just one number broke it", 13, MUT, cls="fade", d=o_one),
]
figs["OutOfPlace"] = "\n".join(two)

# =====================================================================================
# The rules
# =====================================================================================
RT = "Up to ten thousand nodes, and any whole number."
rd = [at(RT, "between one and", 1, 2.5) - 0.3, at(RT, "negative", 1, 7.0) - 0.5, at(RT, "strict", 1, 12.5) - 0.3, at(RT, "one long line", 1, 17.0) - 0.8]
rules = []
rows = [("size", "1 to 10,000 nodes"), ("any 32-bit whole number", "\u22122,147,483,648 to 2,147,483,647"),
        ("strict", "equal is not allowed"), ("shape", "can be one long line")]
for k, (lab, val) in enumerate(rows):
    y = 8 + k * 72
    d = rd[k]
    rules.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="64" rx="12" fill="{P}"/></g>')
    rules.append(txt(20, y + 24, lab, 13, MUT, anchor="start", cls="fade", d=d + 0.1))
    rules.append(bold(20, y + 50, val, 16 if k == 1 else 17, LW if k != 2 else CORAL, anchor="start", cls="fade", d=d + 0.2))
# little icons at the right of rows 1, 3, 4
rules.append(cls_g(f'<circle cx="318" cy="24" r="7" fill="{LW}"/><circle cx="302" cy="44" r="7" fill="{LW}"/><circle cx="334" cy="44" r="7" fill="{LW}"/>'
                   f'<path d="M318 31 L302 38 M318 31 L334 38" stroke="{MUT}" stroke-width="2" fill="none"/>', "pop", rd[0] + 0.4))
rules.append(cls_g(f'<circle cx="300" cy="{8 + 144 + 32}" r="12" fill="{LW}"/><text x="300" y="{8 + 144 + 37}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">6</text>'
                   f'<circle cx="332" cy="{8 + 144 + 32}" r="12" fill="{LW}"/><text x="332" y="{8 + 144 + 37}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">6</text>'
                   f'<text x="316" y="{8 + 144 + 37}" text-anchor="middle" font-size="16" font-weight="600" fill="{CORAL}">=</text>', "pop", rd[2] + 0.4))
chain_pts = [(250 + 22 * i, 8 + 216 + (18 if i % 2 == 0 else 44)) for i in range(5)]
ch = "".join(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{MUT}" stroke-width="2"/>' for a, b in zip(chain_pts, chain_pts[1:]))
ch += "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="{LW}"/>' for x, y in chain_pts)
rules.append(cls_g(ch, "pop", rd[3] + 0.4))
figs["TheRules"] = "\n".join(rules)

# =====================================================================================
# Think first: how far does a number's rule reach?
# =====================================================================================
T = "How far does a number's rule reach?"
geo = Geo(180, 34, 62, (80, 44), 19, 17)
f_look = at(T, "Look at the nine", 1, 1.5)
f_child = at(T, "right child of four", 1, 4.0)
f_fine = at(T, "looks fine", 1, 7.5)
f_above = at(T, "what else sits above", 1, 9.0)
f_whom = at(T, "Whom else", 1, 12.0)
x9, y9 = pos("LR", geo)
x4, y4 = pos("L", geo)
xr0, yr0 = pos("", geo)
think = [
    cls_g(draw_tree(TREE_B, geo, states={"LR": "path"}), "up", 0.2),
    cls_g(ring(x9, y9, LIME, 25), "pop", f_look),
    cls_g(edge_line((x4, y4), (x9, y9), LIME, 4, "draw", f_child), "fade", 0),
    cls_g(node_svg(TREE_B, "L", geo, "path"), "fade", f_child),
    cls_g(node_svg(TREE_B, "LR", geo, "path"), "fade", f_child),
    cls_g(bold(x9 + 28, y9 - 22, "9 > 4 ✓", 16, LIME, anchor="start"), "pop", f_fine - 0.5),
    f'<path class="draw" style="--d:{f_above:.2f}s" pathLength="1" d="M{x9 + 8:g} {y9 - 22:g} Q{x9 + 62:g} {y9 - 74:g} {xr0 - 10:g} {yr0 + 22:g}" fill="none" stroke="{LW}" stroke-width="3" stroke-dasharray="1 0" stroke-linecap="round"/>',
    cls_g(ring(xr0, yr0, LW, 25, dash=True), "pop", f_whom),
    cls_g(bold(xr0 + 36, yr0 + 8, "?", 26, LW, anchor="start"), "pop", f_whom + 0.2),
    caption("Whom else must the nine obey?", f_whom + 1.4, y=266),
]
figs["ThinkReach"] = "\n".join(think)

# =====================================================================================
# The obvious way, part one: compare each node with its two children (wrong)
# =====================================================================================
T = "Checking each node against its children misses it."
geo = Geo(180, 30, 56, (80, 44), 18, 16)
w8 = at(T, "Eight passes", 1, 5.0)
w4 = at(T, "Four, with two and nine", 1, 7.5)
w12 = at(T, "Twelve passes", 1, 11.0)
w_true = at(T, "So it says true", 1, 13.5)
w_false = at(T, "But the answer is false", 1, 16.0)
w_never = at(T, "never looks past", 1, 19.0)
vis = ["", "L", "R"]
vt = [w8, w4, w12]
chk = {"": "4 < 8 < 12  ✓", "L": "2 < 4 < 9  ✓", "R": "10 < 12 < 15  ✓"}
pts = [pos(p, geo) for p in vis]
x9, y9 = pos("LR", geo)
xr0, yr0 = pos("", geo)
wrong = [cls_g(draw_tree(TREE_B, geo), "up", 0.2)]
for p, t in zip(vis, vt):
    kids = [p + "L", p + "R"]
    lit = node_svg(TREE_B, p, geo, "path") + "".join(node_svg(TREE_B, k, geo, "path") for k in kids)
    wrong.append(life(lit, t, vt[vt.index(t) + 1] - 0.1 if p != "R" else w_true - 0.1))
wrong.append(cls_g(walk(ring(*pts[-1], LW, 24, 3), pts, vt[1:]), "fade", w8 - 0.4))
wrong.append(panel(y=186, h=50, d=0.3))
wrong.append(swap_text(180, 218, ["each node, against its two children", chk[""], chk["L"], chk["R"], "every node passes: true", "but the answer is false ✗"],
                       [0.4, w8, w4, w12, w_true, w_false], fs=17, fills=[MUT, LW, LW, LW, LIME, CORAL]))
arc = f'<path class="draw" style="--d:{w_never:.2f}s" pathLength="1" d="M{x9 + 8:g} {y9 - 20:g} Q{x9 + 62:g} {y9 - 68:g} {xr0 - 10:g} {yr0 + 20:g}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-dasharray="5 6" stroke-linecap="round"/>'
wrong.append(arc)
wrong.append(cls_g(bold(xr0 - 26, yr0 + 5, "never compared", 13, CORAL, anchor="end"), "fade", w_never + 0.4))
wrong.append(cls_g(f'<rect x="92" y="248" width="176" height="36" rx="18" fill="{CORAL}"/>'
                   f'<text x="180" y="272" text-anchor="middle" font-size="16" font-weight="600" fill="{INK}">says true: wrong</text>', "pop", w_true + 0.2))
figs["ChildrenOnly"] = "\n".join(wrong)

# =====================================================================================
# The obvious way, part two: scan everything below every node
# =====================================================================================
T = "Check each node against everything below it."
geo = Geo(180, 28, 56, (80, 44), 18, 16)
ev = trace_scan(build(GOOD_LIST))
s8 = at(T, "eight scans six numbers", 1, 12.0)
s4 = at(T, "Four scans two", 1, 15.0)
s12 = at(T, "Twelve scans two", 1, 17.0)
s_rule = at(T, "That is the rule", 1, 8.0)
st = {"": s8, "L": s4, "R": s12}
order = ["", "L", "R"]
ptsS = [pos(p, geo) for p in order]
scan = [cls_g(draw_tree(TREE_V, geo), "up", 0.2)]
below = {p: (p + "L", p + "R") for p in order}
total = 0
tallies = [(0.4, "scan everything below each node", MUT)]
counts = []
for k, p in enumerate(order):
    e = next(x for x in ev if x[0] == p)
    n = len(e[2]) + len(e[3])
    total += n
    sub = [q for q in TREE_V if q.startswith(p) and q != p]
    assert len(sub) == n
    t_out = st[order[k + 1]] - 0.1 if k + 1 < len(order) else st[p] + 3.2
    lit = "".join(node_svg(TREE_V, q, geo, "path") for q in sub)
    scan.append(life(lit, st[p] + 0.1, t_out))
    tallies.append((st[p], f"{TREE_V[p]} looks at {n} numbers", LW))
    counts.append((st[p], f"looks so far: {total}"))
assert total == scan_count(build(GOOD_LIST)) == 10
scan.append(life(walk(ring(*ptsS[-1], LW, 24, 3), ptsS, [st["L"], st["R"]]), st[""] - 0.4, None, "fade"))
scan.append(panel(y=176, h=104, d=0.3))
scan.append(swap_text(180, 212, [t[1] for t in tallies], [t[0] for t in tallies], fs=17, fills=[t[2] for t in tallies]))
scan.append(swap_text(180, 252, ["looks so far: 0"] + [c[1] for c in counts], [0.4] + [c[0] for c in counts], fs=22, fill=LIME, weight="600"))
figs["ScanWalk"] = "\n".join(scan)

# =====================================================================================
# The cost of scanning: a number is looked at once per node above it
# =====================================================================================
T = "Each number is looked at once per node above it."
geo = Geo(180, 24, 42, (70, 36), 13, 14)
c_six = at(T, "Six was looked at", 1, 2.0)
c_again = at(T, "and again by four", 1, 5.0)
c_every = at(T, "every node above it", 1, 9.0)
c_mil = at(T, "ten thousand nodes", 1, 12.0)
c_fifty = at(T, "almost fifty million", 1, 16.0)
c_same = at(T, "The same work", 1, 19.0)
depth = {p: len(p) for p in TREE_V}                 # a node is looked at once per ancestor
cc = [cls_g(draw_tree(TREE_V, geo), "up", 0.2)]
cc.append(cls_g(ring(*pos("LR", geo), LIME, 19), "pop", c_six))
cc.append(cls_g(node_svg(TREE_V, "LR", geo, "path"), "fade", c_six))
cc.append(cls_g(ring(*pos("", geo), LW, 19), "fade", c_six + 0.3))
cc.append(cls_g(ring(*pos("L", geo), LIME, 19), "pop", c_again))
bt = [c_every + 0.25 * k for k in range(6)]
for k, p in enumerate(["L", "R", "LL", "RL", "RR", "LR"]):
    x, y = pos(p, geo)
    n = depth[p]
    cc.append(cls_g(f'<circle cx="{x + 15:g}" cy="{y - 14:g}" r="9" fill="{CORAL if n > 1 else LIME}"/>'
                    f'<text x="{x + 15:g}" y="{y - 10:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{INK if n > 1 else G}">{n}</text>', "pop", bt[k]))
cc.append(txt(18, 146, "looks per number", 12, MUT, anchor="start", cls="fade", d=c_every))
SC = 328
cc.append(bold(16, 172, "one long line of 10,000 nodes", 14, LW, anchor="start", cls="fade", d=c_mil))
cc.append(txt(16, 196, "scan below every node", 13, MUT, anchor="start", cls="fade", d=c_mil + 0.2))
cc.append(f'<rect class="grow" style="--d:{c_mil + 0.3:.2f}s" x="16" y="204" width="{SC}" height="22" rx="5" fill="{CORAL}"/>')
cc.append(bold(344, 244, "49,995,000 looks", 15, CORAL, anchor="end", cls="fade", d=c_fifty))
cc.append(txt(16, 266, "each node once", 13, MUT, anchor="start", cls="fade", d=c_fifty + 0.8))
cc.append(f'<rect class="grow" style="--d:{c_fifty + 1.0:.2f}s" x="16" y="272" width="3" height="16" rx="1.5" fill="{LIME}"/>')
cc.append(bold(28, 285, "10,000", 14, LIME, anchor="start", cls="fade", d=c_fifty + 1.6))
figs["ScanCost"] = "\n".join(s for s in cc if s)
assert 10_000 * 9_999 // 2 == 49_995_000

# =====================================================================================
# The key idea: pass the range down
# =====================================================================================
T = "Pass down the range each node must fit."
geo = Geo(180, 80, 58, (80, 44), 17, 16)
k_pat = at(T, "This is", 1, 1.0)
k_low = at(T, "low and a high", 1, 8.0)
k_left = at(T, "Going left", 1, 13.5)
k_right = at(T, "Going right", 1, 17.0)
RANGES = {"": (NEG, INF), "L": (NEG, "8"), "R": ("8", INF), "LL": (NEG, "4"), "LR": ("4", "8"), "RL": ("8", "12"), "RR": ("12", INF)}
CHANGED = {"L": 1, "R": 0, "LL": 1, "LR": 0, "RL": 1, "RR": 0}      # which bound changed on the way down


def range_label(p, geo, t, anchor, dx=0, dy=0, fs=12):
    x, y = pos(p, geo)
    lo, hi = RANGES[p]
    ch = CHANGED.get(p)
    c_lo = LIME if ch == 0 else MUT
    c_hi = LIME if ch == 1 else MUT
    return (f'<text class="pop" style="--d:{t:.2f}s" x="{x + dx:g}" y="{y + dy:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{MUT}">'
            f'(<tspan fill="{c_lo}">{lo}</tspan>, <tspan fill="{c_hi}">{hi}</tspan>)</text>')


kt = {"": k_low, "L": k_left, "R": k_right, "LL": k_left + 1.4, "LR": k_left + 2.0, "RL": k_right + 1.4, "RR": k_right + 2.0}
key = [
    cls_g(f'<rect x="40" y="8" width="280" height="34" rx="17" fill="{LIME}"/>'
          f'<text x="180" y="30" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 9</text>', "pop", k_pat),
    cls_g(draw_tree(TREE_V, geo), "fade", 0.3),
]
for p in TREE_V:
    if p:
        key.append(cls_g(edge_line(pos(p[:-1], geo), pos(p, geo), LIME, 4, "draw", kt[p] - 0.3), "fade", 0))
for p in sorted(TREE_V, key=len):
    key.append(cls_g(node_svg(TREE_V, p, geo, "path"), "fade", kt[p]))
key.append(range_label("", geo, kt[""], "start", 26, 5))
key.append(range_label("L", geo, kt["L"], "end", -24, 5))
key.append(range_label("R", geo, kt["R"], "start", 24, 5))
for p in ("LL", "LR", "RL", "RR"):
    key.append(range_label(p, geo, kt[p], "middle", 0, 36))
key.append(panel(y=244, h=44, d=0.3))
key.append(swap_text(180, 272, ["strictly between low and high", "left: the node becomes the new high", "right: the node becomes the new low"],
                     [0.6, k_left, k_right], fs=15, fills=[LW, LIME, LIME]))
figs["KeyIdea"] = "\n".join(key)

# =====================================================================================
# Why it works: two numbers remember every node above
# =====================================================================================
T = "Two numbers remember every node above."
y_nl = 168
X = {"lo": 20, "hi": 340, 4: 120, 8: 220, 9: 252}
y_circ = 38
w_nine = at(T, "Take the nine", 1, 4.0)
w_left = at(T, "Going left of eight", 1, 6.5)
w_right = at(T, "Going right of four", 1, 10.5)
w_must = at(T, "between four and eight", 1, 14.5)
w_not = at(T, "It does not", 1, 17.5)
w_carry = at(T, "These two numbers", 1, 19.5)
cx_ = [60, 180, 300]
why = []
# the path 8 -> 4 -> 9
for i, (v, st_) in enumerate(((8, "on"), (4, "on"), (9, "bad"))):
    why.append(cls_g(f'<circle cx="{cx_[i]}" cy="{y_circ}" r="19" fill="{NODE_STYLE[st_][0]}"/>'
                     f'<text x="{cx_[i]}" y="{y_circ + 6}" text-anchor="middle" font-size="17" font-weight="600" fill="{NODE_STYLE[st_][1]}">{v}</text>', "pop", 0.3 + 0.2 * i if i < 2 else w_nine))
why.append(cls_g(f'<path d="M82 {y_circ} H158" stroke="{MUT}" stroke-width="2.5" fill="none"/><path d="M152 {y_circ - 5} L160 {y_circ} L152 {y_circ + 5}" stroke="{MUT}" stroke-width="2.5" fill="none"/>', "fade", w_left - 0.3))
why.append(cls_g(f'<path d="M202 {y_circ} H278" stroke="{MUT}" stroke-width="2.5" fill="none"/><path d="M272 {y_circ - 5} L280 {y_circ} L272 {y_circ + 5}" stroke="{MUT}" stroke-width="2.5" fill="none"/>', "fade", w_right - 0.3))
why.append(cls_g(bold(120, 22, "left", 13, LIME), "pop", w_left))
why.append(cls_g(bold(240, 22, "right", 13, LIME), "pop", w_right))
# the number line
why.append(f'<path d="M{X["lo"]} {y_nl} H{X["hi"]}" stroke="{MID}" stroke-width="3" fill="none"/>')
why.append(txt(X["lo"], y_nl + 30, NEG, 14, MUT, anchor="start"))
why.append(txt(X["hi"], y_nl + 30, INF, 14, MUT, anchor="end"))
# the allowed part of the line, narrowing
bar = lambda a, b, col: f'<rect x="{a}" y="{y_nl - 9}" width="{b - a}" height="18" rx="9" fill="{col}"/>'
why.append(life(bar(X["lo"], X["hi"], LIME), 0.6, w_left, "fade"))
why.append(life(bar(X["lo"], X[8], LIME), w_left, w_right, "fade"))
why.append(life(bar(X[4], X[8], LIME), w_right, None, "fade"))
for v, tt_ in ((8, w_left), (4, w_right)):
    why.append(cls_g(f'<path d="M{X[v]} {y_nl - 30} V{y_nl + 14}" stroke="{LW}" stroke-width="2.5" stroke-dasharray="4 4"/>'
                     f'<text x="{X[v]}" y="{y_nl + 30}" text-anchor="middle" font-size="16" font-weight="600" fill="{LW}">{v}</text>', "pop", tt_))
why.append(cls_g(f'<circle cx="{X[9]}" cy="{y_nl}" r="13" fill="{CORAL}"/><text x="{X[9]}" y="{y_nl + 5}" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">9</text>', "pop", w_must))
why.append(cls_g(bold(X[9] + 22, y_nl + 5, "outside ✗", 14, CORAL, anchor="start"), "pop", w_not))
why.append(panel(y=214, h=70, d=0.3))
why.append(swap_text(180, 240, ["start: no limits", "left of 8: below 8", "right of 4: above 4", "so 9 must sit between 4 and 8"],
                     [0.4, w_left, w_right, w_must], fs=16, fills=[MUT, LW, LW, LIME]))
why.append(cls_g(bold(180, 270, "low = 4, high = 8 carry it all", 14, MUT), "fade", w_carry))
figs["TwoNumbers"] = "\n".join(why)

# =====================================================================================
# The walk: the range rejects the nine
# =====================================================================================
T = "The range rejects the nine."
ok, EV = trace_range(build(BAD_LIST))
assert ok is False and len(EV) == 8
NARROW = Geo(116, 46, 70, (58, 29), 18, 16)
n_start = at(T, "Start at eight", 1, 1.5)
n_left = at(T, "Go left to four", 1, 4.5)
n_two = at(T, "Then two", 1, 8.0)
n_true = at(T, "so true", 1, 11.5)
n_right = at(T, "go right to nine", 1, 14.0)
n_isnot = at(T, "It is not", 1, 18.5)
n_fourf = at(T, "Four returns false", 1, 20.5)
n_eightf = at(T, "so does eight", 1, 22.5)
n_never = at(T, "never asked", 1, 24.5)
wt = increasing([n_start, n_left, n_two, n_true, n_right, n_isnot, n_fourf, n_eightf], 0.5)


def fmt(v):
    return {float("-inf"): NEG, float("inf"): INF}.get(v, str(v))


def frame(depth, v, lo, hi, color=LW, ink=G, label=None):
    y = 190 - depth * 42
    rng = f"({fmt(lo)}, {fmt(hi)})"
    body = f'<rect x="242" y="{y}" width="102" height="36" rx="8" fill="{color}"/>'
    if label:
        body += f'<text x="293" y="{y + 24}" text-anchor="middle" font-size="16" font-weight="600" fill="{ink}">{label}</text>'
    else:
        body += (f'<text x="252" y="{y + 24}" font-size="17" font-weight="600" fill="{ink}">{v}</text>'
                 f'<text x="337" y="{y + 23}" text-anchor="end" font-size="12" font-weight="600" fill="{ink}">{rng}</text>')
    return body


wk = [cls_g(draw_tree(TREE_B, NARROW), "up", 0.2),
      f'<rect x="234" y="34" width="118" height="200" rx="12" fill="{P}"/>',
      txt(293, 56, "call stack", 13, MUT, extra=' font-weight="600"')]
opened = {}
depth_now = 0
parts_edge, parts_node, parts_frame = [], [], []
for e, t in zip(EV, wt):
    if e[0] == "call":
        _, path, v, lo, hi = e
        opened[path] = (t, depth_now, v, lo, hi)
        depth_now += 1
    else:
        _, path, v, res = e
        t_in, dep, v_, lo, hi = opened.pop(path)
        depth_now -= 1
        final = path == ""
        if path:
            parts_edge.append(cls_g(edge_line(pos(path[:-1], NARROW), pos(path, NARROW), LIME, 4, "draw", t_in), "out", t))
        parts_node.append(life(node_svg(TREE_B, path, NARROW, "path"), t_in, t))
        parts_node.append(cls_g(node_svg(TREE_B, path, NARROW, "done" if res else "bad"), "fade", t))
        verdict = frame(dep, v, lo, hi, LIME if res else CORAL, G if res else INK, "true" if res else "false")
        parts_frame.append(cls_g(cls_g(frame(dep, v, lo, hi), "up", t_in), "out", t + 0.15))
        parts_frame.append(cls_g(verdict, "fade", t) if final else cls_g(cls_g(verdict, "fade", t), "out", t + 1.3))
assert not opened
wk += parts_edge + parts_node + parts_frame
x2, y2 = pos("LL", NARROW)
x9, y9 = pos("LR", NARROW)
wk.append(mark(x2, y2 + 38, True, wt[3] + 0.1))
wk.append(mark(x9, y9 + 38, False, wt[5] + 0.1))
x12, y12 = pos("R", NARROW)
wk.append(cls_g(ring(x12, y12, MUT, 24, 2, dash=True), "fade", n_never))
wk.append(txt(x12, 226, "12 is never asked", 12, MUT, cls="fade", d=n_never + 0.1))
wk.append(f'<rect x="8" y="246" width="344" height="42" rx="10" fill="{P}"/>')
msgs = [(0.4, "no limits at the start", MUT), (wt[0], f"8 is between {NEG} and {INF} ✓", LW), (wt[1], "4 is below 8 ✓ go left", LW),
        (wt[2], "2 is below 4 ✓", LW), (wt[3], "both sides empty: true", LIME), (wt[4], "9 must be between 4 and 8", LW),
        (wt[5], "9 is not below 8 ✗ false", CORAL), (wt[6], "4 returns false", CORAL), (wt[7], "8 returns false", CORAL)]
wk.append(swap_text(180, 273, [m[1] for m in msgs], [m[0] for m in msgs], fs=16, fills=[m[2] for m in msgs]))
figs["Walk"] = "\n".join(wk)

# =====================================================================================
# The code
# =====================================================================================
src = open(os.path.join(HERE, "solution.py")).read().split("\n")
KEYWORDS = {"def", "if", "not", "return", "while", "and", "or", "else", "for", "in", "None", "True", "False", "is"}


def block(name):
    i = next(k for k, l in enumerate(src) if l.startswith(f"def {name}("))
    j = i + 1
    while j < len(src) and (src[j] == "" or src[j].startswith(" ")):
        j += 1
    return [l for l in src[i:j] if l.strip()]


def colour(line):
    parts = []
    for tok in re.split(r"(\W+)", line):
        if not tok:
            continue
        c = LIME if tok in KEYWORDS else LW
        if parts and (parts[-1][1] == c or not tok.strip()):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, c))
    return parts


def code_lines(name):
    out = []
    for l in block(name):
        n = len(l) - len(l.lstrip(" "))
        assert n % 4 == 0, l
        out.append((n // 4, colour(l.strip())))
    return out


def shown(lines):
    return ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines]


CY0, LH = 14, 28


def bar(i, j, t_in, t_out=None, y0=CY0, lh=LH):
    y = y0 + 44 + i * lh - 16
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * lh - 2}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


def tag(i, s, t, color=LIME, y0=CY0, lh=LH):
    y = y0 + 44 + i * lh
    return txt(340, y, s, 13, color, anchor="end", extra=' font-weight="600"', cls="fade", d=t)


T = "Pass the range down and check each node."
c1 = at(T, "An empty spot", 1, 3.0) - 0.2
c2 = at(T, "If the number is not", 1, 7.0) - 0.2
c3 = at(T, "Then ask the left", 1, 11.5) - 0.2
c4 = at(T, "If that fails", 1, 16.0) - 0.2
c5 = at(T, "Last, ask the right", 1, 19.0) - 0.2
c6 = at(T, "The first call", 1, 24.0) - 0.2
VALID = code_lines("valid")
assert shown(VALID) == block("valid")
bars = [bar(1, 2, c1, c2 - 0.05), bar(3, 4, c2, c3 - 0.05), bar(5, 5, c3, c4 - 0.05), bar(6, 6, c4, c5 - 0.05), bar(7, 7, c5, c6 - 0.05), bar(0, 0, c6)]
figs["Code"] = (code_window(VALID, y0=CY0, lh=LH, under=bars) + "\n" + tag(2, "empty: fine", c1 + 0.1) + tag(4, "out of range", c2 + 0.1, CORAL)
                + tag(6, "left failed", c4 + 0.1, CORAL)
                + "\n" + caption("No limits at first: low and high are infinity.", c6 + 0.4, y=290, color=LIME))

# =====================================================================================
# Another way: read the numbers in order
# =====================================================================================
T = "Read it in order, and it should only climb."
ga, gb = Geo(92, 38, 38, (36, 18), 13, 13), Geo(268, 38, 38, (36, 18), 13, 13)
IN_ORDER = ["LL", "L", "LR", "", "RL", "R", "RR"]
okg, evg = trace_inorder(build(GOOD_LIST))
okb, evb = trace_inorder(build(BAD_LIST))
assert okg and not okb
popsg = [e for e in evg if e[0] == "pop"]
popsb = [e for e in evb if e[0] == "pop"]
assert [e[1] for e in popsg] == [TREE_V[p] for p in IN_ORDER]
assert [e[1] for e in popsb] == [2, 4, 9, 8] and [e[3] for e in popsb] == [True, True, True, False]
i_good = at(T, "On the good tree", 1, 11.0)
i_bad = at(T, "On the bad tree", 1, 17.0)
i_notbig = at(T, "Eight is not bigger", 1, 22.0)
i_end = speech_end(T, 25.0)
tg = [i_good + 0.3 + k * (i_bad - 0.8 - i_good) / 6 for k in range(7)]
tb = [i_bad + 0.3 + k * (i_notbig - 0.3 - i_bad - 0.3) / 3 for k in range(4)]
CW, CH, CY = 24, 28, 148
x0g, x0b = ga.cx - 7 * CW / 2, gb.cx - 4 * CW / 2


def cellx(x, y, v, col=LW, ink=G):
    return (f'<rect x="{x + 1:g}" y="{y}" width="{CW - 2}" height="{CH}" rx="5" fill="{col}"/>'
            f'<text x="{x + CW / 2:g}" y="{y + 19}" text-anchor="middle" font-size="14" font-weight="600" fill="{ink}">{v}</text>')


io = [cls_g(draw_tree(TREE_V, ga), "up", 0.2), cls_g(draw_tree(TREE_B, gb), "up", 0.4),
      txt(ga.cx, 14, "good tree", 12, MUT, cls="fade", d=0.3), txt(gb.cx, 14, "bad tree", 12, MUT, cls="fade", d=0.3)]
for k, p in enumerate(IN_ORDER):
    io.append(cls_g(node_svg(TREE_V, p, ga, "path"), "fade", tg[k]))
    io.append(cls_g(cellx(x0g + k * CW, CY, TREE_V[p], LW), "pop", tg[k] + 0.1))
    io.append(mark(x0g + k * CW + CW / 2, CY + CH + 20, True, tg[k] + 0.3, fs=14))
for k, p in enumerate(IN_ORDER[:4]):
    last = k == 3
    io.append(cls_g(node_svg(TREE_B, p, gb, "bad" if last else "path"), "fade", tb[k]))
    io.append(cls_g(cellx(x0b + k * CW, CY, TREE_B[p], CORAL if last else LW, INK if last else G), "pop", tb[k] + 0.1))
    io.append(mark(x0b + k * CW + CW / 2, CY + CH + 20, not last, tb[k] + 0.3, fs=14))
ptg = [pos(p, ga) for p in IN_ORDER]
ptb = [pos(p, gb) for p in IN_ORDER[:4]]
io.append(life(walk(ring(*ptg[-1], LW, 19, 2.5), ptg, tg[1:]), tg[0] - 0.2, i_bad - 0.3))
io.append(cls_g(walk(ring(*ptb[-1], LW, 19, 2.5), ptb, tb[1:]), "fade", tb[0] - 0.2))
io.append(panel(y=214, h=70, d=0.3))
io.append(swap_text(180, 244, ["each number must beat the last", "2, 4, 6, 8, 10, 12, 15: always climbing ✓", "2, 4, 9, 8: it fell ✗"],
                    [0.4, i_good + 0.3, i_bad + 0.3], fs=16, fills=[MUT, LIME, CORAL]))
io.append(cls_g(bold(180, 272, "8 is not bigger than 9", 14, CORAL), "pop", i_notbig + 0.2))
figs["InOrder"] = "\n".join(io)

# =====================================================================================
# The in-order code
# =====================================================================================
T = "Your own stack replaces the calls."
d1 = at(T, "Go left as far", 1, 3.0) - 0.2
d2 = at(T, "Pop one", 1, 8.0) - 0.2
d3 = at(T, "If it is not bigger", 1, 11.5) - 0.2
d4 = at(T, "Then remember it", 1, 14.5) - 0.2
d5 = at(T, "run out", 1, 19.0) - 0.2
INO = code_lines("valid_inorder")
assert shown(INO) == block("valid_inorder") and len(INO) == 12
LH2, Y02 = 23, 10
bars2 = [bar(0, 1, 0.1, d1 - 0.05, Y02, LH2), bar(2, 5, d1, d2 - 0.05, Y02, LH2), bar(6, 6, d2, d3 - 0.05, Y02, LH2), bar(7, 8, d3, d4 - 0.05, Y02, LH2),
         bar(9, 10, d4, d5 - 0.05, Y02, LH2), bar(11, 11, d5, None, Y02, LH2)]
figs["CodeInOrder"] = (code_window(INO, y0=Y02, lh=LH2, under=bars2) + "\n" + tag(5, "go left", d1 + 0.1, LIME, Y02, LH2) + tag(8, "false", d3 + 0.1, CORAL, Y02, LH2)
                       + tag(10, "go right", d4 + 0.1, LIME, Y02, LH2))

# =====================================================================================
# The cost
# =====================================================================================
T = "From fifty million looks to ten thousand."
s_once = at(T, "visits each node once", 1, 3.0)
s_mil = at(T, "fifty million", 1, 8.0)
s_in = at(T, "Reading in order", 1, 11.0)
s_deep = at(T, "as deep as the tree is tall", 1, 15.0)
s_toodeep = at(T, "too deep", 1, 21.0)
s_own = at(T, "of your own", 1, 25.0)
SCL = 328 / 10_000
co = [bold(180, 22, "10,000 nodes: looks", 14, LW, cls="fade", d=0.3)]
co += [txt(16, 46, "scan below every node", 13, MUT, anchor="start", cls="fade", d=s_once - 1.0),
       f'<rect class="grow" style="--d:{s_once - 0.8:.2f}s" x="16" y="52" width="328" height="20" rx="5" fill="{CORAL}"/>',
       bold(344, 90, "49,995,000", 14, CORAL, anchor="end", cls="fade", d=s_once),
       txt(16, 112, "range, each node once", 13, MUT, anchor="start", cls="fade", d=s_once + 0.6),
       f'<rect class="grow" style="--d:{s_once + 0.8:.2f}s" x="16" y="118" width="3" height="20" rx="1.5" fill="{LIME}"/>',
       bold(28, 133, "10,000", 14, LIME, anchor="start", cls="fade", d=s_once + 1.4)]
co += [txt(16, 156, "reading in order", 13, MUT, anchor="start", cls="fade", d=s_in - 0.2),
       f'<rect class="grow" style="--d:{s_in:.2f}s" x="16" y="162" width="3" height="20" rx="1.5" fill="{LIME}"/>',
       bold(28, 177, "10,000", 14, LIME, anchor="start", cls="fade", d=s_in + 0.6)]
co.append(cls_g(f'<path d="M16 196 H344" stroke="{MID}" stroke-width="2" stroke-dasharray="3 5"/>', "fade", s_deep - 0.5))
co.append(bold(180, 218, "calls open at once", 14, LW, cls="fade", d=s_deep - 0.4))
co += [txt(16, 240, "balanced tree", 13, MUT, anchor="start", cls="fade", d=s_deep),
       f'<rect class="grow" style="--d:{s_deep + 0.1:.2f}s" x="132" y="226" width="3" height="18" rx="1.5" fill="{LIME}"/>',
       bold(143, 240, "14", 14, LIME, anchor="start", cls="fade", d=s_deep + 0.7),
       txt(16, 266, "one long line", 13, MUT, anchor="start", cls="fade", d=s_toodeep - 0.4),
       f'<rect class="grow" style="--d:{s_toodeep:.2f}s" x="132" y="252" width="212" height="18" rx="5" fill="{CORAL}"/>',
       bold(338, 266, "10,000", 14, INK, anchor="end", cls="fade", d=s_toodeep + 0.9),
       caption("Your own stack avoids the deep calls.", s_own, y=290)]
figs["Cost"] = "\n".join(co)

# =====================================================================================
# Watch out: do not start at the 32-bit limits
# =====================================================================================
T = "Do not start at the biggest and smallest numbers."
x_lim = at(T, "smallest and biggest", 1, 3.0)
x_one = at(T, "can hold exactly one", 1, 8.0)
x_rej = at(T, "wrongly rejected", 1, 13.0)
x_inf = at(T, "Start with infinity", 1, 17.0)
bug = [(0, [("valid(root, ", LW), ("-2**31", CORAL), (", ", LW), ("2**31 - 1", CORAL), (")", LW)])]
fix = [(0, [("valid(root)", LW), ("   # lo=-inf, hi=inf", MUT)])]
wb = [cls_g(f'<rect x="8" y="8" width="344" height="58" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + txt(20, 28, "the bug", 12, CORAL, anchor="start", extra=' font-weight="600"')
            + f'<text class="code" x="20" y="52" font-size="14" fill="{LW}">valid(root, <tspan fill="{CORAL}">-2**31</tspan>, <tspan fill="{CORAL}">2**31 - 1</tspan>)</text>', "up", 0.3),
      cls_g(f'<rect x="64" y="84" width="232" height="44" rx="22" fill="{LW}"/>'
            f'<text x="180" y="113" text-anchor="middle" font-size="22" font-weight="600" fill="{G}">2147483647</text>', "pop", x_one),
      txt(180, 146, "one node, the biggest number allowed", 13, MUT, cls="fade", d=x_one + 0.3),
      cls_g(f'<text x="180" y="182" text-anchor="middle" font-size="15" font-weight="600" fill="{CORAL}">2147483647 &lt; 2147483647 ? no</text>', "fade", x_rej - 0.5),
      cls_g(f'<rect x="60" y="194" width="240" height="34" rx="17" fill="{CORAL}"/>'
            f'<text x="180" y="217" text-anchor="middle" font-size="16" font-weight="600" fill="{INK}">false ✗ should be true</text>', "pop", x_rej),
      cls_g(f'<rect x="8" y="236" width="344" height="52" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + txt(20, 256, "the fix", 12, LIME, anchor="start", extra=' font-weight="600"')
            + f'<text class="code" x="20" y="277" font-size="14" fill="{LW}">valid(root)   <tspan fill="{MUT}"># no limits: low and high are infinity</tspan></text>', "up", x_inf)]
figs["IntBounds"] = "\n".join(wb)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert name == "Code" or name == "CodeInOrder" or "None" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
for w in WARN:
    print("WARNING: default used for", w, file=sys.stderr)
