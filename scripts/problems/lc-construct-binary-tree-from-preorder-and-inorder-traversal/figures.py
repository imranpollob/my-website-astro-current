"""Generate the lc-construct-binary-tree-from-preorder-and-inorder-traversal short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-construct-binary-tree-from-preorder-and-inorder-traversal/figures.py src/components/shorts/figures/lc-construct-binary-tree-from-preorder-and-inorder-traversal
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
Traces and code come from the tested module solution.py.
"""
import json, os, re, sys
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import build_tree, build_tree_slices, as_paths, build, preorder_of, inorder_of, trace_slices, trace_window, slices_search_steps, slices_copied  # noqa: E402

SLUG = "lc-construct-binary-tree-from-preorder-and-inorder-traversal"
OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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


# ---------- helpers (from the two-pointers, tree-dfs, lc-same-tree and lc-validate-binary-search-tree templates) ----------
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


def code_window(lines, y0=10, h=None, fs=13, lh=24, d0=0.2, under=(), w=344, x0=8, top=44):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + top - 10)
    out = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="{x0 + 18}" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="{x0 + 32}" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="{x0 + 46}" cy="{y0 + 14}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + top + i * lh
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.06 * i:.2f}s" x="{x0 + 14 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- the example: lists and tree ----------
PRE = [30, 10, 50, 20, 60, 40]
INO = [50, 10, 20, 30, 60, 40]
TREE = {"": 30, "L": 10, "R": 60, "LL": 50, "LR": 20, "RR": 40}
assert as_paths(build_tree(PRE, INO)) == TREE and as_paths(build_tree_slices(PRE, INO)) == TREE
assert preorder_of(build(PRE_LEVEL := [30, 10, 60, 50, 20, None, 40])) == PRE and inorder_of(build(PRE_LEVEL)) == INO
PRE_PATHS = ["", "L", "LL", "LR", "R", "RR"]            # the tree's nodes in pre-order
IN_PATHS = ["LL", "L", "LR", "", "R", "RR"]             # and in in-order
assert [TREE[p] for p in PRE_PATHS] == PRE and [TREE[p] for p in IN_PATHS] == INO
SMALL_PRE, SMALL_IN = [20, 70, 50], [70, 20, 50]
SMALL = {"": 20, "L": 70, "R": 50}
assert as_paths(build_tree(SMALL_PRE, SMALL_IN)) == SMALL

NODE_STYLE = {"on": (LW, G), "path": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK), "panel": (P, LW)}
Geo = namedtuple("Geo", "cx y0 dy dxs r fs")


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


# ---------- list rows (cells) ----------
CW, CH = 46, 28
X0 = 42


def cellx(i, x0=X0, cw=CW):
    return x0 + i * cw


def one_cell(i, y, v, fill=LW, ink=G, x0=X0, cw=CW, ch=CH, fs=15):
    x = cellx(i, x0, cw)
    return (f'<rect x="{x + 1:g}" y="{y:g}" width="{cw - 2}" height="{ch}" rx="6" fill="{fill}"/>'
            f'<text x="{x + cw / 2:g}" y="{y + ch / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')


def row(vals, y, x0=X0, cw=CW, ch=CH, fs=15, fill=LW, ink=G, states=None):
    states = states or {}
    return "".join(one_cell(i, y, v, *states.get(i, (fill, ink)), x0, cw, ch, fs) for i, v in enumerate(vals))


def slot_row(n, y, x0=X0, cw=CW, ch=CH):
    return "".join(f'<rect x="{cellx(i, x0, cw) + 1:g}" y="{y:g}" width="{cw - 2}" height="{ch}" rx="6" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>' for i in range(n))


def span_box(i, j, y, color, x0=X0, cw=CW, ch=CH, pad=4, dash=False, w=2.5):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{cellx(i, x0, cw) - pad + 1:g}" y="{y - pad:g}" width="{(j - i) * cw - 2 + 2 * pad:g}" height="{ch + 2 * pad}" rx="9" fill="none" stroke="{color}" stroke-width="{w}"{da}/>'


def cx_of(i, x0=X0, cw=CW):
    return cellx(i, x0, cw) + cw / 2


def tri(x, y, color=LIME, s=8):
    """A little up-pointing triangle with its tip at (x, y)."""
    return f'<path d="M{x:g} {y:g} L{x - s:g} {y + s * 1.5:g} L{x + s:g} {y + s * 1.5:g} Z" fill="{color}"/>'


figs = {}

# =====================================================================================
# Cover: two lists, and the tree they make
# =====================================================================================
ge = Geo(180, 150, 48, (64, 36), 15, 14)
figs["Cover"] = "\n".join([
    txt(X0, 14, "pre-order", 12, MUT, anchor="start"),
    cls_g(row(PRE, 20), "up", 0.2),
    txt(X0, 66, "in-order", 12, MUT, anchor="start"),
    cls_g(row(INO, 72), "up", 0.5),
    cls_g(f'<path d="M180 108 V126" stroke="{LIME}" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M172 120 L180 128 L188 120" stroke="{LIME}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>', "fade", 1.0),
    cls_g(draw_tree(TREE, ge), "up", 1.2),
    caption("Two lists, one tree.", 2.0, y=288),
])

# =====================================================================================
# The problem: one tree, written two ways
# =====================================================================================
T = "One tree, written two ways."
geo = Geo(180, 24, 46, (66, 38), 16, 14)
a_pre = at(T, "Pre-order writes", 1, 6.5)
a_in = at(T, "In-order writes", 1, 13.0)
a_both = at(T, "Here is one tree", 1, 20.0)
ts_pre = [a_pre + 0.9 + k * (a_in - a_pre - 1.9) / 5 for k in range(6)]
ts_in = [a_in + 0.9 + k * (a_both - a_in - 1.9) / 5 for k in range(6)]
ry1, ry2 = 160, 208
pre_pts = [pos(p, geo) for p in PRE_PATHS]
in_pts = [pos(p, geo) for p in IN_PATHS]
two = [cls_g(draw_tree(TREE, geo), "up", 0.2),
       txt(X0, ry1 - 6, "pre-order", 12, MUT, anchor="start"), txt(X0, ry2 - 6, "in-order", 12, MUT, anchor="start"),
       cls_g(slot_row(6, ry1) + slot_row(6, ry2), "fade", 0.3)]
for k in range(6):
    two.append(cls_g(one_cell(k, ry1, PRE[k]), "pop", ts_pre[k]))
    two.append(cls_g(one_cell(k, ry2, INO[k]), "pop", ts_in[k]))
two.append(life(walk(ring(*pre_pts[-1], LIME, 22), pre_pts, ts_pre[1:]), ts_pre[0] - 0.4, a_in - 0.2))
two.append(life(walk(ring(*in_pts[-1], LIME, 22), in_pts, ts_in[1:]), ts_in[0] - 0.4, a_both + 0.4))
two.append(panel(y=246, h=44, d=0.3))
two.append(swap_text(180, 274, ["walk the tree, write each number", "pre-order: node, left, right", "in-order: left, node, right", "one tree, two lists"],
                     [0.4, a_pre, a_in, a_both], fs=16, fills=[MUT, LW, LW, LIME]))
figs["TwoLists"] = "\n".join(two)

# =====================================================================================
# The problem: now go backwards
# =====================================================================================
T = "Now go backwards: rebuild the tree."
b_pre = at(T, "Pre-order is twenty", 1, 7.0)
b_in = at(T, "In-order is seventy", 1, 11.0)
b_tree = at(T, "The tree is twenty", 1, 15.0)
b_left = at(T, "seventy on its left", 1, 18.0)
b_right = at(T, "fifty on its right", 1, 20.0)
gs = Geo(262, 76, 62, (46,), 19, 16)
bx0 = 20
rb = [txt(bx0, 36, "pre-order", 12, MUT, anchor="start"), cls_g(row(SMALL_PRE, 42, x0=bx0), "up", b_pre),
      txt(bx0, 100, "in-order", 12, MUT, anchor="start"), cls_g(row(SMALL_IN, 106, x0=bx0), "up", b_in),
      cls_g(f'<path d="M172 98 H196" stroke="{LIME}" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M190 91 L198 98 L190 105" stroke="{LIME}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>', "fade", b_tree - 0.4),
      txt(262, 36, "the tree", 12, MUT, cls="fade", d=b_tree - 0.4),
      cls_g(edge_line(pos("", gs), pos("L", gs), MUT, 2, "draw", b_left - 0.3), "fade", 0),
      cls_g(edge_line(pos("", gs), pos("R", gs), MUT, 2, "draw", b_right - 0.3), "fade", 0),
      cls_g(node_svg(SMALL, "", gs, "path"), "pop", b_tree),
      cls_g(node_svg(SMALL, "L", gs), "pop", b_left),
      cls_g(node_svg(SMALL, "R", gs), "pop", b_right),
      panel(y=196, h=88, d=0.3)]
rb.append(swap_text(180, 230, ["you get only the two lists", "you return the tree"], [0.4, b_tree], fs=16, fills=[LW, LIME]))
rb.append(cls_g(bold(180, 262, "20 on top, 70 on its left, 50 on its right", 14, LW), "fade", b_right + 0.5))
figs["Rebuild"] = "\n".join(rb)

# =====================================================================================
# The rules
# =====================================================================================
RT = "Up to three thousand nodes, all different."
rd = [at(RT, "between one and", 1, 2.5) - 0.3, at(RT, "different", 1, 6.0) - 0.5, at(RT, "always fit", 1, 12.0) - 0.3, at(RT, "one long line", 1, 17.0) - 0.8]
rules = []
rows = [("size", "1 to 3,000 nodes"), ("numbers", "\u22123,000 to 3,000, no repeats"), ("the two lists", "always fit one tree"), ("shape", "can be one long line")]
for k, (lab, val) in enumerate(rows):
    y = 8 + k * 72
    d = rd[k]
    rules.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="64" rx="12" fill="{P}"/></g>')
    rules.append(txt(20, y + 24, lab, 13, MUT, anchor="start", cls="fade", d=d + 0.1))
    rules.append(bold(20, y + 50, val, 17, LW, anchor="start", cls="fade", d=d + 0.2))
rules.append(cls_g(f'<circle cx="318" cy="24" r="7" fill="{LW}"/><circle cx="302" cy="44" r="7" fill="{LW}"/><circle cx="334" cy="44" r="7" fill="{LW}"/>'
                   f'<path d="M318 31 L302 38 M318 31 L334 38" stroke="{MUT}" stroke-width="2" fill="none"/>', "pop", rd[0] + 0.4))
rules.append(cls_g(f'<circle cx="300" cy="{8 + 72 + 32}" r="12" fill="{LW}"/><text x="300" y="{8 + 72 + 37}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">6</text>'
                   f'<circle cx="332" cy="{8 + 72 + 32}" r="12" fill="{LW}"/><text x="332" y="{8 + 72 + 37}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">7</text>'
                   f'<text x="316" y="{8 + 72 + 38}" text-anchor="middle" font-size="18" font-weight="600" fill="{LIME}">\u2260</text>', "pop", rd[1] + 0.4))
rules.append(cls_g(f'<rect x="288" y="{8 + 144 + 20}" width="56" height="10" rx="3" fill="{LW}"/><rect x="288" y="{8 + 144 + 36}" width="56" height="10" rx="3" fill="{LW}"/>'
                   f'<text x="316" y="{8 + 144 + 20}" text-anchor="middle" font-size="14" font-weight="600" fill="{LIME}">\u2713</text>', "pop", rd[2] + 0.4))
chain_pts = [(250 + 22 * i, 8 + 216 + (18 if i % 2 == 0 else 44)) for i in range(5)]
ch = "".join(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{MUT}" stroke-width="2"/>' for a, b in zip(chain_pts, chain_pts[1:]))
ch += "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="{LW}"/>' for x, y in chain_pts)
rules.append(cls_g(ch, "pop", rd[3] + 0.4))
figs["TheRules"] = "\n".join(rules)

# =====================================================================================
# Think first: who is written first?
# =====================================================================================
T = "Who is written first?"
w_look = at(T, "Look at the pre-order list", 1, 1.0)
w_before = at(T, "writes a node before", 1, 7.0)
w_who = at(T, "which node must come first", 1, 11.0)
geo = Geo(180, 112, 50, (66, 38), 17, 15)
x30, y30 = pos("", geo)
wf = [txt(X0, 14, "pre-order", 12, MUT, anchor="start"), cls_g(row(PRE, 20), "up", 0.3),
      cls_g(draw_tree(TREE, geo), "up", 0.5),
      cls_g(one_cell(0, 20, PRE[0], LIME, G), "pop", w_before),
      cls_g(f'<rect x="{cellx(0) - 2}" y="18" width="{CW + 2}" height="{CH + 4}" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/>', "pop", w_before),
      cls_g(f'<path d="M{cx_of(0):g} 54 Q{cx_of(0):g} {y30 - 6:g} {x30 - 26:g} {y30 - 4:g}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-dasharray="1 0" pathLength="1" class="draw" style="--d:{w_who:.2f}s"/>', "fade", 0),
      cls_g(node_svg(TREE, "", geo, "path"), "pop", w_who + 0.6),
      cls_g(ring(x30, y30, LIME, 24), "pop", w_who + 0.6),
      cls_g(bold(x30 + 34, y30 + 6, "?", 26, LW, anchor="start"), "pop", w_who - 0.3),
      caption("Written before everything below it.", w_who + 1.8, y=270)]
figs["WhoFirst"] = "\n".join(wf)

# =====================================================================================
# Think first: where is the root in the in-order list?
# =====================================================================================
T = "Where is the root in the in-order list?"
r_find = at(T, "Now find thirty", 1, 1.0)
r_whole = at(T, "In-order writes", 1, 4.5)
r_before = at(T, "what must come before", 1, 11.5)
r_after = at(T, "what must come after", 1, 14.0)
geo = Geo(180, 122, 50, (66, 38), 17, 15)
wr = [txt(X0, 14, "in-order", 12, MUT, anchor="start"), cls_g(row(INO, 20), "up", 0.3),
      cls_g(draw_tree(TREE, geo), "up", 0.5),
      cls_g(one_cell(3, 20, 30, LIME, G), "pop", r_find + 0.6),
      cls_g(f'<rect x="{cellx(3) - 2}" y="18" width="{CW + 2}" height="{CH + 4}" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/>', "pop", r_find + 0.6),
      cls_g(span_box(0, 3, 20, LIME, dash=True), "pop", r_before),
      cls_g(bold((cx_of(0) + cx_of(2)) / 2, 70, "its left side", 14, LIME), "fade", r_before + 0.2),
      cls_g(span_box(4, 6, 20, LW, dash=True), "pop", r_after),
      cls_g(bold((cx_of(4) + cx_of(5)) / 2, 70, "its right side", 14, LW), "fade", r_after + 0.2),
      cls_g(box_around(subtree("L", TREE), geo, LIME, pad=24), "pop", r_before + 0.8),
      cls_g(box_around(subtree("R", TREE), geo, LW, pad=24), "pop", r_after + 0.8),
      cls_g(ring(*pos("", geo), LIME, 24), "pop", r_find + 0.9),
      caption("Left of the root, then right of it.", r_after + 2.2, y=276)]
figs["WhereRoot"] = "\n".join(wr)

# =====================================================================================
# The obvious way, one: find the root, cut both lists in three
# =====================================================================================
T = "Find the root, then cut both lists in three."
c_first = at(T, "Take the first", 1, 0.8)
c_search = at(T, "Search the in-order", 1, 4.5)
c_fourth = at(T, "It is the fourth", 1, 8.5)
c_cut_in = at(T, "Cut in-order", 1, 11.0)
c_cut_pre = at(T, "Cut pre-order", 1, 17.0)
ty1, ty2 = 40, 98
sl = [txt(X0, ty1 - 12, "pre-order", 12, MUT, anchor="start"), cls_g(row(PRE, ty1), "up", 0.2),
      txt(X0, ty2 - 12, "in-order", 12, MUT, anchor="start"), cls_g(row(INO, ty2), "up", 0.4),
      cls_g(one_cell(0, ty1, 30, LIME, G), "pop", c_first),
      cls_g(ring(cx_of(0), ty1 + CH / 2, LIME, 18, 3), "pop", c_first)]
# the search walks along the in-order row, one look per cell, and stops at thirty
st = [c_search + 0.4 + k * (c_fourth - c_search - 0.4) / 3 for k in range(4)]
pts = [(cx_of(k), ty2 + CH / 2) for k in range(4)]
sl.append(life(walk(tri(pts[-1][0], ty2 + CH + 4, LIME), [(p[0], 0) for p in pts], st[1:]), st[0] - 0.1, None, "fade"))
for k in range(3):
    sl.append(life(one_cell(k, ty2, INO[k], MID, MUT), st[k], st[k + 1] + 0.4, "fade"))
sl.append(cls_g(one_cell(3, ty2, 30, LIME, G), "pop", st[3]))
counts = ["looks: 1", "looks: 2", "looks: 3", "looks: 4"]
sl.append(swap_text(180, 162, counts, st, fs=15, fills=[LW] * 3 + [LIME]))
# the cuts
sl.append(cls_g(span_box(0, 3, ty2, LIME), "pop", c_cut_in))
sl.append(cls_g(span_box(4, 6, ty2, LW), "pop", c_cut_in + 0.3))
sl.append(cls_g(span_box(1, 4, ty1, LIME), "pop", c_cut_pre))
sl.append(cls_g(span_box(4, 6, ty1, LW), "pop", c_cut_pre + 0.3))
sl.append(panel(y=174, h=90, d=0.3))
code_y = [198, 223, 249]


def code_text(x, y, s_, color, t):
    return cls_g(f'<text class="code" x="{x}" y="{y}" font-size="14" fill="{color}">{esc(s_)}</text>', "fade", t)


sl.append(code_text(22, code_y[0], "k = inorder.index(30)", LW, c_search))
sl.append(code_text(240, code_y[0], "# 3", LIME, c_fourth))
sl.append(code_text(22, code_y[1], "left", LIME, c_cut_in))
sl.append(code_text(72, code_y[1], "preorder[1:4]", LW, c_cut_in))
sl.append(code_text(196, code_y[1], "inorder[:3]", LW, c_cut_in))
sl.append(code_text(22, code_y[2], "right", LW, c_cut_in + 0.3))
sl.append(code_text(72, code_y[2], "preorder[4:]", LW, c_cut_in + 0.3))
sl.append(code_text(196, code_y[2], "inorder[4:]", LW, c_cut_in + 0.3))
sl.append(caption("Three left, two right, in both lists.", c_cut_pre + 1.8, y=284))
figs["CutThree"] = "\n".join(sl)

# =====================================================================================
# The obvious way, two: ask the same question on each half
# =====================================================================================
T = "Ask the same question on each half."
SL = trace_slices(PRE, INO)
roots = [e for e in SL if e[0] == "root"]
calls = {e[1]: (e[2], e[3]) for e in SL if e[0] == "call"}
assert [e[1] for e in roots] == PRE_PATHS and sum(e[4] for e in roots) == 10 == slices_search_steps(PRE, INO)
q_left = at(T, "The left half", 1, 3.0)
q_ten = at(T, "Its root is ten", 1, 7.0)
q_stand = at(T, "fifty and twenty", 1, 11.0)
q_right = at(T, "The right half", 1, 15.0)
q_same = at(T, "works the same way", 1, 18.5)
q_six = at(T, "Six roots", 1, 21.0)
qt = increasing([1.0, q_ten - 0.2, q_stand - 0.2, q_stand + 1.6, q_right, q_right + 2.3], 0.9)
geo = Geo(180, 20, 38, (62, 34), 13, 12)
ya, yb = 128, 172
cl = [txt(8, ya + 18, "pre", 12, MUT, anchor="start"), txt(8, yb + 18, "in", 12, MUT, anchor="start"),
      cls_g(row(PRE, ya, fs=14) + row(INO, yb, fs=14), "up", 0.2)]
looks = 0
msgs, mt, cnt = ["each call: find the root, cut, ask again"], [0.3], ["looks so far: 0"]
for k, e in enumerate(roots):
    _, path, val, absk, lk = e
    (plo, phi), (ilo, ihi) = calls[path]
    t_in, t_out = qt[k], (qt[k + 1] - 0.05 if k + 1 < len(qt) else None)
    win = span_box(plo, phi, ya, LIME, pad=3, w=2.5) + span_box(ilo, ihi, yb, LIME, pad=3, w=2.5)
    cl.append(life(win, t_in, t_out, "pop"))
    cl.append(cls_g(one_cell(plo - 0, ya, PRE[plo], LIME, G, fs=14), "pop", t_in + 0.2))
    cl.append(cls_g(one_cell(absk, yb, val, LIME, G, fs=14), "pop", t_in + 0.5))
    if t_out is not None:
        cl.append(cls_g(one_cell(plo, ya, PRE[plo], MID, MUT, fs=14), "fade", t_out))
        cl.append(cls_g(one_cell(absk, yb, val, MID, MUT, fs=14), "fade", t_out))
    if path:
        cl.append(cls_g(edge_line(pos(path[:-1], geo), pos(path, geo), MUT, 2, "draw", t_in + 0.4), "fade", 0))
    cl.append(cls_g(node_svg(TREE, path, geo, "on"), "pop", t_in + 0.6))
    looks += lk
    msgs.append(f"root {val}: {lk} {'look' if lk == 1 else 'looks'}")
    mt.append(t_in + 0.3)
    cnt.append(f"looks so far: {looks}")
assert looks == 10
cl.append(panel(y=214, h=76, d=0.3))
cl.append(swap_text(180, 244, msgs, mt, fs=16, fills=[MUT] + [LW] * 5 + [LIME]))
cl.append(swap_text(180, 276, cnt, [0.3] + [t + 0.0 for t in mt[1:]], fs=20, fill=LIME))
figs["Calls"] = "\n".join(cl)

# =====================================================================================
# The cost of searching and copying
# =====================================================================================
T = "The same places are searched for again and again."
n_every = at(T, "Every call searches", 1, 2.0)
n_line = at(T, "long line leaning left", 1, 7.0)
n_three = at(T, "three thousand looks", 1, 11.0)
n_total = at(T, "over four and a half million", 1, 17.0)
n_copies = at(T, "nine million copies", 1, 21.0)
assert 3000 * 3001 // 2 == 4_501_500 and 3000 * 2999 == 8_997_000
pre_line, in_line = list(range(3000)), list(range(2999, -1, -1))
assert slices_search_steps(pre_line[:60], in_line[-60:]) == 60 * 61 // 2 and slices_copied(pre_line[:60], in_line[-60:]) == 60 * 59
sc = [bold(180, 14, "a long line leaning left: looks per call", 13, MUT, cls="fade", d=n_every)]
widths = [296, 236, 176, 116, 56]
labels = ["3,000", "2,999", "2,998", "2,997", "\u2026"]
for k, (wd, lab) in enumerate(zip(widths, labels)):
    y = 24 + k * 18
    d = (n_every + 0.8 if k == 0 else n_line + 0.3 + k * 0.35) if k < 3 else n_three + 0.2 + k * 0.2
    sc.append(f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y}" width="{wd}" height="13" rx="4" fill="{CORAL}"/>')
    sc.append(bold(16 + wd + 8, y + 11, lab, 12, MUT, anchor="start", cls="fade", d=d + 0.3))
sc.append(txt(16, 140, "searching, in all", 13, MUT, anchor="start", cls="fade", d=n_total - 0.5))
sc.append(f'<rect class="grow" style="--d:{n_total - 0.3:.2f}s" x="16" y="146" width="164" height="22" rx="5" fill="{CORAL}"/>')
sc.append(bold(188, 163, "4,501,500 looks", 15, CORAL, anchor="start", cls="fade", d=n_total + 0.4))
sc.append(txt(16, 196, "copying, in all", 13, MUT, anchor="start", cls="fade", d=n_copies - 0.5))
sc.append(f'<rect class="grow" style="--d:{n_copies - 0.3:.2f}s" x="16" y="202" width="328" height="22" rx="5" fill="{CORAL}"/>')
sc.append(bold(336, 219, "8,997,000 numbers", 15, INK, anchor="end", cls="fade", d=n_copies + 0.5))
sc.append(caption("Every call starts from scratch.", n_copies + 1.6, y=262))
figs["SearchCost"] = "\n".join(sc)

# =====================================================================================
# The key idea: a table of places, and a window
# =====================================================================================
T = "Look each place up once, and pass down a window."
k_table = at(T, "write them all down", 1, 4.0)
k_window = at(T, "pass down just two", 1, 9.5)
k_pat = at(T, "This is the tree", 1, 16.0)
k_hand = at(T, "hands back", 1, 21.0)
chips_y = 66
ki = [cls_g(f'<rect x="40" y="8" width="280" height="34" rx="17" fill="{LIME}"/>'
            f'<text x="180" y="30" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 9</text>', "pop", k_pat),
      txt(18, chips_y - 6, "place of each number, written down once", 12, MUT, anchor="start", cls="fade", d=k_table - 0.3)]
for i, v in enumerate(INO):
    x = 18 + i * 54
    ki.append(cls_g(f'<rect x="{x}" y="{chips_y}" width="50" height="28" rx="14" fill="{LW}"/>'
                    f'<text x="{x + 25}" y="{chips_y + 19}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">{v}\u2192{i}</text>', "pop", k_table + 0.3 + i * 0.4))
ry = 150
ki.append(txt(X0, ry - 8, "in-order", 12, MUT, anchor="start", cls="fade", d=0.3))
ki.append(cls_g(row(INO, ry), "up", 0.3))
ki.append(life(span_box(0, 6, ry, LIME, pad=5), k_window + 0.4, k_hand - 0.2, "pop"))
ki.append(life(bold(180, ry + 52, "window: lo 0, hi 6", 14, LIME), k_window + 0.5, k_hand - 0.2))
ki.append(cls_g(span_box(0, 3, ry, LIME, pad=5), "pop", k_hand))
ki.append(cls_g(span_box(4, 6, ry, LW, pad=5), "pop", k_hand + 0.3))
ki.append(cls_g(bold((cx_of(0) + cx_of(2)) / 2, ry + 52, "lo 0, hi 3", 13, LIME), "fade", k_hand + 0.2))
ki.append(cls_g(bold((cx_of(4) + cx_of(5)) / 2, ry + 52, "lo 4, hi 6", 13, LW), "fade", k_hand + 0.5))
ki.append(panel(y=228, h=60, d=0.3))
ki.append(swap_text(180, 254, ["each call gets two numbers", "each call hands back a tree"], [k_window, k_hand], fs=16, fills=[LW, LIME]))
ki.append(cls_g(bold(180, 278, "the tree for its window", 13, MUT), "fade", k_hand + 0.8))
figs["KeyIdea"] = "\n".join(ki)

# =====================================================================================
# Why it works: pre-order is read once, in step with the calls
# =====================================================================================
T = "Pre-order is read once, in step with the calls."
o_how = at(T, "How do we find", 1, 1.0)
o_lists = at(T, "Pre-order lists a node", 1, 5.5)
o_left = at(T, "Build the left side", 1, 12.0)
o_next = at(T, "the next unused number", 1, 15.5)
o_one = at(T, "one pointer", 1, 19.5)
geo = Geo(180, 112, 46, (60, 34), 15, 14)
yr = 28
LEFTP = ["L", "LL", "LR"]
tl = [o_left + 0.6 + k * 0.9 for k in range(3)]
t_root = o_lists + 0.5
t_rightroot = o_next
t_last = o_one
pk = [txt(X0, yr - 8, "pre-order", 12, MUT, anchor="start"), cls_g(row(PRE, yr), "up", 0.3),
      cls_g(box_around(subtree("L", TREE), geo, LIME, pad=22), "pop", o_left - 0.2),
      cls_g(box_around(subtree("R", TREE), geo, LW, pad=22), "pop", o_next - 0.5),
      cls_g(span_box(1, 4, yr, LIME, pad=4), "pop", o_left - 0.2),
      cls_g(span_box(4, 6, yr, LW, pad=4), "pop", o_next - 0.5),
      cls_g(span_box(0, 1, yr, LW, pad=4), "pop", t_root)]
# the tree grows with the pointer
order = [("", t_root, 0)] + [(p, tl[i], i + 1) for i, p in enumerate(LEFTP)] + [("R", t_rightroot + 0.2, 4), ("RR", t_last, 5)]
for p, t, idx in order:
    if p:
        pk.append(cls_g(edge_line(pos(p[:-1], geo), pos(p, geo), MUT, 2, "draw", t - 0.2), "fade", 0))
    pk.append(cls_g(node_svg(TREE, p, geo, "path" if p in ("",) else "on"), "pop", t))
# taken numbers turn dim, one by one
for p, t, idx in order:
    pk.append(cls_g(one_cell(idx, yr, PRE[idx], MID, MUT), "fade", t + 0.6))
# the pointer under the row
ptr_idx = [0, 1, 2, 3, 4, 5]
ptr_t = [t_root - 0.2, tl[0], tl[1], tl[2], t_rightroot, t_last]
pts = [(cx_of(i), 0) for i in ptr_idx]
pk.append(life(walk(tri(pts[-1][0], yr + CH + 4, LIME), pts, ptr_t[1:]), ptr_t[0], None, "fade"))
pk.append(panel(y=244, h=44, d=0.3))
pk.append(swap_text(180, 272, ["the pointer only moves forward", "left side first: three numbers", "left done: the next is the right root", "one pointer is enough"],
                    [0.4, o_left, o_next, o_one], fs=15, fills=[MUT, LIME, LW, LIME]))
figs["OneAlong"] = "\n".join(pk)


# =====================================================================================
# The walks: window, pointer and tree
# =====================================================================================
def walk_figure(steps, built0, taken0, gw_state, msgs):
    """steps: list of dicts (path, lo, hi, taken_before, val, mid, msg, t). built0: tree paths already drawn.
    taken0: pre-order numbers already read. msgs: (time, text, fill) for the panel. Layout: tree on top, in-order row with the window, pre-order row with the pointer."""
    geo = Geo(180, 22, 42, (62, 34), 14, 13)
    yi, yp = 136, 206
    out = []
    # the tree so far
    sofar = {p: TREE[p] for p in built0}
    out.append(cls_g(draw_tree(sofar, geo) if sofar else "", "fade", 0.2))
    out.append(txt(X0, yi - 7, "in-order", 12, MUT, anchor="start"))
    out.append(txt(X0, yp - 6, "pre-order", 12, MUT, anchor="start"))
    dim = (MID, MUT)
    out.append(cls_g(row(INO, yi, states={i: dim for i in gw_state["in_done"]}) + row(PRE, yp, states={i: dim for i in range(taken0)}), "up", 0.2))
    ts = [s["t"] for s in steps]
    ws = [s.get("w", s["t"]) for s in steps]
    nxt = ts[1:] + [None]
    for k, s in enumerate(steps):
        t, t_out = ts[k], (nxt[k] - 0.05 if nxt[k] is not None else None)
        w_out = ws[k + 1] - 0.05 if k + 1 < len(steps) else None
        # the window of this call
        win = span_box(s["lo"], s["hi"], yi, LIME, pad=4) + bold((cx_of(s["lo"]) + cx_of(s["hi"] - 1)) / 2, yi + CH + 16, f"window: lo {s['lo']}, hi {s['hi']}", 13, LIME)
        out.append(life(win, ws[k], w_out, "pop"))
        # the number read from pre-order and its place in the in-order row
        out.append(cls_g(one_cell(s["taken"], yp, s["val"], LIME, G), "pop", t + 0.3))
        out.append(cls_g(one_cell(s["mid"], yi, s["val"], LIME, G), "pop", t + 0.9))
        if t_out is not None:
            out.append(cls_g(one_cell(s["taken"], yp, s["val"], MID, MUT), "fade", t_out))
            out.append(cls_g(one_cell(s["mid"], yi, s["val"], MID, MUT), "fade", t_out))
        # the node
        p = s["path"]
        if p:
            out.append(cls_g(edge_line(pos(p[:-1], geo), pos(p, geo), MUT, 2, "draw", t + 1.0), "fade", 0))
        out.append(cls_g(node_svg(TREE, p, geo, "path"), "pop", t + 1.2))
    # the pointer under the pre-order row: it sits on the next number to read
    idxs = [taken0] + [q["taken"] + 1 for q in steps]
    hops = [(i, ts[k] + 1.6) for k, i in enumerate(idxs[1:]) if i <= 5]
    pts = [(cx_of(idxs[0]), 0)] + [(cx_of(i), 0) for i, _ in hops]
    inner = walk(tri(pts[-1][0], yp + CH + 4, LIME), pts, [t for _, t in hops])
    if idxs[-1] > 5:
        inner = cls_g(inner, "out", ts[-1] + 1.6)
    out.append(cls_g(inner, "fade", 0.5))
    out.append(panel(y=252, h=38, d=0.3))
    out.append(swap_text(180, 277, [m[1] for m in msgs], [m[0] for m in msgs], fs=15, fills=[m[2] for m in msgs]))
    return "\n".join(x for x in out if x)


WIN = trace_window(PRE, INO)
roots_w = [e for e in WIN if e[0] == "root"]
calls_w = {e[1]: (e[2], e[3], e[4]) for e in WIN if e[0] == "call"}
assert [e[1] for e in roots_w] == PRE_PATHS


def step_for(path, t):
    lo, hi, taken = calls_w[path]
    r = next(e for e in roots_w if e[1] == path)
    val, mid = r[2], r[3]
    nxt_lo, nxt_hi = (lo, mid), (mid + 1, hi)
    return dict(path=path, lo=lo, hi=hi, taken=taken, val=val, mid=mid, t=t, left=nxt_lo, right=nxt_hi)


T = "Read a root, look it up, build the left first."
l_one = at(T, "Window zero to six", 1, 1.0)
l_thirty = at(T, "Read thirty", 1, 2.5)
l_w2 = at(T, "The left window is zero to three", 1, 6.0)
l_ten = at(T, "Read ten", 1, 8.0)
l_w3 = at(T, "Its left window is zero to one", 1, 10.5)
l_fifty = at(T, "Read fifty", 1, 13.0)
l_w4 = at(T, "right window is two to three", 1, 18.0)
l_twenty = at(T, "Read twenty", 1, 21.0)
lt = increasing([l_thirty, l_ten, l_fifty, l_twenty], 2.0)
lw = [l_one, l_w2, l_w3, l_w4]
steps = [step_for(p, t) for p, t in zip(["", "L", "LL", "LR"], lt)]
for s_, w in zip(steps, lw):
    s_["w"] = w
assert [(s_["lo"], s_["hi"]) for s_ in steps] == [(0, 6), (0, 3), (0, 1), (2, 3)] and [s_["left"] for s_ in steps][:2] == [(0, 3), (0, 1)]
assert steps[3]["right"] == (3, 3) and steps[1]["right"] == (2, 3)
mm = [(0.4, "the table of places is ready", MUT), (l_one, "start: window 0 to 6", LW), (lt[0], "read 30, place 3", LW), (l_w2, "left window: 0 to 3", LIME),
      (lt[1], "read 10, place 1", LW), (l_w3, "left window: 0 to 1", LIME), (lt[2], "read 50, place 0: a leaf", LW),
      (l_w4, "10's right window: 2 to 3", LIME), (lt[3], "read 20, place 2: a leaf", LW)]
figs["WalkLeft"] = walk_figure(steps, [], 0, dict(in_done=[]), mm)

T = "Then the right side starts where the pointer is."
r_done = at(T, "The left side is done", 1, 1.0)
r_win = at(T, "The right window", 1, 6.0)
r_sixty = at(T, "Read sixty", 1, 9.5)
r_empty = at(T, "Its left window is empty", 1, 13.0)
r_w2 = at(T, "Its right window is five to six", 1, 16.0)
r_forty = at(T, "Read forty", 1, 19.0)
r_all = at(T, "All six numbers", 1, 22.0)
rt_ = increasing([r_sixty, r_forty], 3.0)
steps2 = [step_for(p, t) for p, t in zip(["R", "RR"], rt_)]
for s_, w in zip(steps2, [r_win, r_w2]):
    s_["w"] = w
assert [(s_["lo"], s_["hi"], s_["taken"]) for s_ in steps2] == [(4, 6, 4), (5, 6, 5)] and steps2[0]["left"] == (4, 4) and steps2[0]["right"] == (5, 6)
mm2 = [(0.4, "left side built: pointer on 60", MUT), (r_win, "30's right window: 4 to 6", LIME), (rt_[0], "read 60, place 4", LW),
       (r_empty, "left window 4 to 4: empty", LW), (r_w2, "right window: 5 to 6", LIME), (rt_[1], "read 40, place 5: a leaf", LW),
       (r_all, "all six used: the tree is done", LIME)]
figs["WalkRight"] = walk_figure(steps2, ["", "L", "LL", "LR"], 4, dict(in_done=[0, 1, 2, 3]), mm2)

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


CY0, LH, TOP = 4, 19.5, 34


def bar(i, j, t_in, t_out=None, y0=CY0, lh=LH, top=TOP):
    y = y0 + top + i * lh - 14
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y:g}" width="332" height="{(j - i + 1) * lh - 1:g}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


def tag(i, s, t, color=LIME, y0=CY0, lh=LH, top=TOP):
    y = y0 + top + i * lh
    return txt(340, y, s, 12, color, anchor="end", extra=' font-weight="600"', cls="fade", d=t)


T = "Read the next root, and build both sides."
d1 = at(T, "First make the table", 1, 2.0) - 0.2
d2 = at(T, "Then build takes a window", 1, 9.0) - 0.2
d3 = at(T, "If the window is empty", 1, 12.0) - 0.2
d4 = at(T, "Otherwise read", 1, 15.5) - 0.2
d5 = at(T, "Build the left side", 1, 21.0) - 0.2
d6 = at(T, "Then build the right", 1, 26.0) - 0.2
d7 = at(T, "Start with the whole", 1, 30.0) - 0.2
BT = code_lines("build_tree")
assert shown(BT) == block("build_tree") and len(BT) == 14, len(BT)
bars = [bar(1, 4, d1, d2 - 0.05), bar(5, 5, d2, d3 - 0.05), bar(6, 7, d3, d4 - 0.05), bar(8, 9, d4, d5 - 0.05), bar(10, 10, d5, d6 - 0.05), bar(11, 11, d6, d7 - 0.05), bar(13, 13, d7)]
figs["Code"] = (code_window(BT, y0=CY0, lh=LH, top=TOP, under=bars, fs=13, h=14 * LH + TOP - 8) + "\n" + tag(3, "the table", d1 + 0.1) + tag(7, "empty: nothing", d3 + 0.1, MUT)
                + tag(8, "next root", d4 + 0.1) + tag(9, "its place", d4 + 0.3) + tag(10, "left first", d5 + 0.1))

# =====================================================================================
# The cost
# =====================================================================================
T = "From millions of looks to a few thousand steps."
s_table = at(T, "Filling the table", 1, 1.5)
s_each = at(T, "Each number is then", 1, 5.5)
s_six = at(T, "about six thousand", 1, 10.0)
s_first = at(T, "The first way", 1, 14.0)
co = [bold(180, 18, "a line of 3,000 numbers", 14, LW, cls="fade", d=0.3)]
co += [txt(16, 46, "table: one step each", 13, MUT, anchor="start", cls="fade", d=s_table - 0.3),
       f'<rect class="grow" style="--d:{s_table:.2f}s" x="16" y="52" width="3" height="18" rx="1.5" fill="{LIME}"/>',
       bold(28, 66, "3,000", 14, LIME, anchor="start", cls="fade", d=s_table + 0.8),
       txt(16, 94, "build: read once, look up once", 13, MUT, anchor="start", cls="fade", d=s_each - 0.3),
       f'<rect class="grow" style="--d:{s_each:.2f}s" x="16" y="100" width="3" height="18" rx="1.5" fill="{LIME}"/>',
       bold(28, 114, "3,000", 14, LIME, anchor="start", cls="fade", d=s_each + 0.8),
       bold(180, 146, "about 6,000 steps in all", 15, LIME, cls="pop", d=s_six)]
co += [cls_g(f'<path d="M16 160 H344" stroke="{MID}" stroke-width="2" stroke-dasharray="3 5"/>', "fade", s_first - 0.4),
       txt(16, 184, "the first way: searching", 13, MUT, anchor="start", cls="fade", d=s_first - 0.2),
       f'<rect class="grow" style="--d:{s_first:.2f}s" x="16" y="190" width="164" height="18" rx="5" fill="{CORAL}"/>',
       bold(188, 205, "4,501,500", 14, CORAL, anchor="start", cls="fade", d=s_first + 0.8),
       txt(16, 230, "the first way: copying", 13, MUT, anchor="start", cls="fade", d=s_first + 1.4),
       f'<rect class="grow" style="--d:{s_first + 1.6:.2f}s" x="16" y="236" width="328" height="18" rx="5" fill="{CORAL}"/>',
       bold(336, 251, "8,997,000", 14, INK, anchor="end", cls="fade", d=s_first + 2.4),
       caption("Look up, do not search.", s_first + 3.2, y=284)]
figs["Cost"] = "\n".join(co)

# =====================================================================================
# Watch out: build the left side first
# =====================================================================================
T = "Build the left side first."
x_pre = at(T, "Pre-order lists", 1, 1.0)
x_first = at(T, "So the left call", 1, 5.0)
x_swap = at(T, "Swap the two lines", 1, 8.0)
x_ten = at(T, "After thirty", 1, 10.0)
x_not = at(T, "ten is not in", 1, 14.0)
x_crash = at(T, "runs out", 1, 18.0)
wo_y1, wo_y2 = 102, 158
good = (f'<rect x="8" y="8" width="344" height="72" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
        + txt(20, 26, "the right order", 12, LIME, anchor="start", extra=' font-weight="600"')
        + f'<text class="code" x="20" y="50" font-size="14" fill="{LW}">node.left = build(lo, mid)</text>'
        + f'<text class="code" x="20" y="70" font-size="14" fill="{LW}">node.right = build(mid + 1, hi)</text>')
bad = (f'<rect x="8" y="8" width="344" height="72" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
       + txt(20, 26, "the bug: the two lines swapped", 12, CORAL, anchor="start", extra=' font-weight="600"')
       + f'<text class="code" x="20" y="50" font-size="14" fill="{LW}">node.right = build(mid + 1, hi)</text>'
       + f'<text class="code" x="20" y="70" font-size="14" fill="{LW}">node.left = build(lo, mid)</text>')
wo = [life(good, 0.3, x_swap - 0.1, "up"), cls_g(bad, "up", x_swap),
      txt(X0, wo_y1 - 6, "pre-order", 12, MUT, anchor="start"), cls_g(row(PRE, wo_y1), "up", 0.3),
      txt(X0, wo_y2 - 6, "in-order", 12, MUT, anchor="start"), cls_g(row(INO, wo_y2), "up", 0.4),
      life(span_box(1, 4, wo_y1, LIME) + span_box(4, 6, wo_y1, LW), x_pre + 1.5, x_swap - 0.1, "pop"),
      cls_g(one_cell(0, wo_y1, 30, MID, MUT), "fade", x_ten - 0.5),
      cls_g(span_box(4, 6, wo_y2, LW, dash=True), "pop", x_ten - 0.3),
      cls_g(bold(348, wo_y2 + CH + 22, "right window: 4 to 6", 13, LW, anchor="end"), "fade", x_ten - 0.2),
      cls_g(one_cell(1, wo_y1, 10, CORAL, INK), "pop", x_ten + 0.4),
      cls_g(one_cell(1, wo_y2, 10, CORAL, INK), "pop", x_not),
      cls_g(f'<path d="M{cx_of(1):g} {wo_y1 + CH + 2} V{wo_y2 - 3}" stroke="{CORAL}" stroke-width="3" stroke-dasharray="4 4" fill="none"/>', "fade", x_not - 0.3),
      cls_g(bold(X0 + 4, wo_y2 + CH + 22, "place 1: outside \u2717", 13, CORAL, anchor="start"), "pop", x_not + 0.3),
      panel(y=230, h=58, d=0.3)]
wo.append(swap_text(180, 256, ["the left side comes first", "swapped: the right call reads next", "it reads 10, not 60", "10 is not in the right window", "it reads on, and runs out"],
                    [0.4, x_swap, x_ten, x_not, x_crash], fs=15, fills=[LIME, LW, LW, CORAL, CORAL]))
wo.append(cls_g(f'<rect x="108" y="262" width="144" height="22" rx="11" fill="{CORAL}"/><text x="180" y="278" text-anchor="middle" font-size="13" font-weight="600" fill="{INK}">StopIteration</text>', "pop", x_crash + 1.0))
figs["WrongOrder"] = "\n".join(wo)

# =====================================================================================
# Watch out: a long line goes three thousand deep
# =====================================================================================
T = "One long line goes three thousand deep."
dp_wait = at(T, "Each call waits", 1, 1.0)
dp_open = at(T, "three thousand calls", 1, 7.0)
dp_limit = at(T, "default limit", 1, 12.0)
dp_raise = at(T, "Raise the limit", 1, 18.0)
dp_bal = at(T, "balanced tree", 1, 21.0)
SC3 = 300 / 3000
lim_x = 16 + 1000 * SC3
stack = "".join(
    cls_g(f'<rect x="70" y="{40 + k * 28}" width="220" height="22" rx="6" fill="{LW if k < 3 else MID}"/>'
          f'<text x="180" y="{40 + k * 28 + 16}" text-anchor="middle" font-size="13" font-weight="600" fill="{G if k < 3 else MUT}">{lab}</text>', "up", dp_wait + 0.4 + k * 0.9)
    for k, lab in enumerate(["call for node 1 waits", "call for node 2 waits", "call for node 3 waits", "and so on, down the line"]))
dd = [bold(180, 18, "calls open at once", 14, LW, cls="fade", d=0.3),
      life(stack, 0.3, dp_open - 0.3),
      txt(16, 58, "one long line", 13, MUT, anchor="start", cls="fade", d=dp_open - 0.4),
      f'<rect class="grow" style="--d:{dp_open:.2f}s" x="16" y="64" width="300" height="22" rx="5" fill="{CORAL}"/>',
      bold(308, 80, "3,000", 14, INK, anchor="end", cls="fade", d=dp_open + 1.2),
      cls_g(f'<path d="M{lim_x:g} 44 V160" stroke="{LW}" stroke-width="2.5" stroke-dasharray="5 4"/>', "fade", dp_limit - 0.3),
      bold(lim_x + 6, 40, "default limit: about 1,000", 12, LW, anchor="start", cls="fade", d=dp_limit - 0.3),
      cls_g(bold(lim_x + 8, 110, "crash \u2717", 15, CORAL, anchor="start"), "pop", dp_limit + 0.6),
      txt(16, 136, "balanced tree", 13, MUT, anchor="start", cls="fade", d=dp_bal - 0.3),
      f'<rect class="grow" style="--d:{dp_bal:.2f}s" x="16" y="142" width="4" height="18" rx="1.5" fill="{LIME}"/>',
      bold(28, 156, "12", 14, LIME, anchor="start", cls="fade", d=dp_bal + 0.8)]
dd.append(cls_g(f'<rect x="8" y="176" width="344" height="76" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                + txt(20, 195, "the fix", 12, LIME, anchor="start", extra=' font-weight="600"')
                + f'<text class="code" x="20" y="218" font-size="14" fill="{LW}"><tspan fill="{LIME}">import</tspan> sys</text>'
                + f'<text class="code" x="20" y="240" font-size="14" fill="{LW}">sys.setrecursionlimit(10_000)</text>', "up", dp_raise))
dd.append(caption("Raise the limit before you build.", dp_raise + 1.2, y=278))
figs["TooDeep"] = "\n".join(dd)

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
