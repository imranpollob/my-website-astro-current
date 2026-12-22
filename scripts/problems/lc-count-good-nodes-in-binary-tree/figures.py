"""Generate the lc-count-good-nodes-in-binary-tree short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-count-good-nodes-in-binary-tree/figures.py src/components/shorts/figures/lc-count-good-nodes-in-binary-tree
Walk timings come from the narration's word timings (public/shorts/lc-count-good-nodes-in-binary-tree/audio/manifest.json).
Traces and code come from the tested module solution.py.
"""
import json, os, re, sys
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import build, good_nodes, good_zero_start, lookups, trace_nodes, trace_paths, trace_stack  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NEG = "\u2212\u221e"       # minus infinity
MINUS = "\u2212"

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-count-good-nodes-in-binary-tree", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []
WARN = []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(title, phrase, n=1, default=1.0, end=False):
    """Start (or end) time of the n-th spoken occurrence of a phrase on the card whose narration starts with title."""
    for c in MAN:
        if c["text"].startswith(title):
            toks = [norm(w) for w in c["text"].split()]
            assert len(toks) == len(c["words"]), (title, len(toks), len(c["words"]))
            p = [norm(w) for w in phrase.split()]
            hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
            assert len(hits) >= n, (title, phrase, n, hits)
            i = hits[n - 1]
            return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]
    WARN.append((title, phrase, n))
    return default


# ---------- helpers (from the two-pointers, tree-dfs and lc-validate-binary-search-tree templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def caption(text, d, y=286, color=LIME):
    return bold(180, y, text, 15, color, cls="fade", d=d)


def cls_g(inner, cls, d):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def life(inner, t_in, t_out=None, cls="fade"):
    out = cls_g(inner, cls, t_in)
    return cls_g(out, "out", t_out) if t_out is not None else out


def panel(y=232, h=40, d=0.3, x=8, w=344):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def swap_text(x, y, values, times, fs=15, fill=LW, fills=None, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        f = fills[k] if fills else fill
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if k + 1 < len(values):
            el = f'<g class="out" style="--d:{times[k + 1] - 0.3:.2f}s">{el}</g>'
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


def ring(x, y, color=LIME, r=22, w=3, dash=False):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"{da}/>'


def mark(x, y, ok, d, fs=17):
    col = LIME if ok else CORAL
    return cls_g(bold(x, y, "✓" if ok else "✗", fs, col), "pop", d)


def code_window(lines, y0=10, fs=13, lh=24, d0=0.2, under=(), w=344, x0=8):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = len(lines) * lh + 34
    assert y0 + h <= 298, ("code window too tall", y0 + h)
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


# ---------- the tree ----------
Geo = namedtuple("Geo", "cx y0 dy dxs r fs")
SPEC = [5, 3, 8, 6, 4, 7, 8, 5]
TREE = {"": 5, "L": 3, "R": 8, "LL": 6, "LR": 4, "RL": 7, "RR": 8, "LLL": 5}
ORDER = ["", "L", "LL", "LLL", "LR", "R", "RL", "RR"]        # the order a walk visits them
GOOD = {"", "LL", "R", "RR"}


def as_paths(node, path=""):
    if node is None:
        return {}
    d = {path: node.val}
    d.update(as_paths(node.left, path + "L"))
    d.update(as_paths(node.right, path + "R"))
    return d


assert as_paths(build(SPEC)) == TREE and good_nodes(build(SPEC)) == len(GOOD) == 4
assert [e[0] for e in trace_paths(build(SPEC))] == ORDER
assert {e[0] for e in trace_paths(build(SPEC)) if e[3]} == GOOD

# fill, ink, outline
STYLE = {"plain": (P, LW, LW), "good": (LIME, G, LIME), "bad": (CORAL, INK, CORAL), "path": (LW, G, LW), "dim": (MID, MUT, MID)}


def pos(path, geo):
    x = geo.cx
    for i, ch in enumerate(path):
        x += (-1 if ch == "L" else 1) * geo.dxs[i]
    return x, geo.y0 + len(path) * geo.dy


def disc(x, y, label, state="plain", r=18, fs=17):
    fill, ink, edge = STYLE[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{edge}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label))}</text>')


def node(path, geo, state="plain", tree=TREE):
    x, y = pos(path, geo)
    return disc(x, y, fmt(tree[path]), state, geo.r, geo.fs)


def edge_line(a, b, color=MUT, w=2, cls="", d=None):
    at_ = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    return f'<path{at_} d="M{a[0]:g} {a[1]:g} L{b[0]:g} {b[1]:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def draw_tree(geo, states=None, tree=TREE):
    states = states or {}
    out = [edge_line(pos(p[:-1], geo), pos(p, geo), MID, 3) for p in sorted(tree, key=len) if p]
    out += [node(p, geo, states.get(p, "plain"), tree) for p in sorted(tree, key=len)]
    return "\n".join(out)


def fmt(v):
    if v == float("-inf"):
        return NEG
    return str(v).replace("-", MINUS)


# the big tree used on the walk cards, and where each node's "biggest above" box sits
BIG = Geo(192, 30, 54, (78, 42, 22), 17, 17)
SIDE = {"": 1, "L": -1, "R": 1, "LL": -1, "LR": 0, "RL": 0, "RR": 1, "LLL": -1}   # 0: underneath


def box_pos(p, geo=BIG):
    x, y = pos(p, geo)
    return (x + SIDE[p] * 30, y) if SIDE[p] else (x, y + 34)


def box(x, y, s, color=LW):
    return (f'<rect x="{x - 11:g}" y="{y - 11:g}" width="22" height="22" rx="5" fill="{G}" stroke="{color}" stroke-width="2" stroke-dasharray="3 2"/>'
            f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{esc(s)}</text>')


def down_box(p, val, t):
    """The number a node receives: it slides from the parent's box down to the node's box."""
    x, y = box_pos(p)
    if not p:
        return cls_g(box(x, y, val), "pop", t)
    px, py = box_pos(p[:-1])
    return cls_g(f'<g class="move" style="--d:{t:.2f}s;--dx:{px - x:.0f}px;--dy:{py - y:.0f}px">{box(x, y, val)}</g>', "fade", t)


EV = trace_nodes(build(SPEC))[1]
BEST = {e[1]: fmt(e[3]) for e in EV if e[0] == "call"}
assert BEST == {"": NEG, "L": "5", "LL": "5", "LLL": "6", "LR": "5", "R": "5", "RL": "8", "RR": "8"}

figs = {}

# =====================================================================================
# Cover: the tree with its good nodes lit, and the answer
# =====================================================================================
geo = Geo(190, 34, 52, (78, 42, 22), 18, 18)
figs["Cover"] = "\n".join([
    cls_g(draw_tree(geo, {p: "good" for p in GOOD}), "up", 0.2),
    cls_g(f'<rect x="92" y="224" width="176" height="50" rx="25" fill="{LIME}"/>'
          f'<text class="h" x="180" y="257" text-anchor="middle" font-size="24" fill="{G}">4 good nodes</text>', "pop", 1.2),
])

# =====================================================================================
# The problem: what makes one node good
# =====================================================================================
T = "A good node has nothing bigger above it."
six = at(T, "Down to this six", 1, 6.0)
six_ok = at(T, "six is good", 1, 10.0)
four = at(T, "Down to this four", 1, 12.0)
five_big = at(T, "Five is bigger", 1, 15.0)
four_no = at(T, "four is not", 1, 16.5)
geo = Geo(190, 30, 56, (78, 42, 22), 18, 18)
pp = [cls_g(draw_tree(geo), "up", 0.2)]
b_root = at(T, "at the root", 1, 4.0)
b_two = at(T, "two children", 1, 6.0)
look = at(T, "Look at", 1, 7.5)


def rim(a, b, r=19):
    """The part of the line from a to b that lies outside both circles."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = (dx * dx + dy * dy) ** 0.5
    return (a[0] + dx / n * r, a[1] + dy / n * r), (b[0] - dx / n * r, b[1] - dy / n * r)


def lit_path(paths, t0, t1=None, step=0.45):
    out = []
    for k, p in enumerate(paths):
        t = t0 + k * step
        if p:
            out.append(life(edge_line(*rim(pos(p[:-1], geo), pos(p, geo)), LW, 5, "draw", t - 0.3), 0, t1))
        out.append(life(ring(*pos(p, geo), LW, 24), t, t1, "pop"))
    return "\n".join(out)


pp.append(life(ring(*pos("", geo), LIME, 24), b_root, look, "pop"))
pp.append(life(bold(pos("", geo)[0] + 34, pos("", geo)[1] + 5, "root", 14, LIME, anchor="start"), b_root, look))
for p in ("L", "R"):
    pp.append(life(edge_line(*rim(pos("", geo), pos(p, geo)), LIME, 4, "draw", b_two), 0, look))
    pp.append(life(ring(*pos(p, geo), LIME, 24), b_two + 0.3, look, "pop"))
pp.append(life(ring(*pos("", geo), LW, 24), look + 0.6, six, "pop"))
pp.append(lit_path(["", "L", "LL"], six, four - 0.1, 0.5))
pp.append(cls_g(node("LL", geo, "good"), "pop", six_ok))
pp.append(mark(pos("LL", geo)[0] - 36, pos("LL", geo)[1] + 7, True, six_ok + 0.2, 22))
pp.append(lit_path(["", "L", "LR"], four, None, 0.4))
pp.append(cls_g(ring(*pos("", geo), CORAL, 24, 4), "pop", five_big))
pp.append(cls_g(node("LR", geo, "bad"), "pop", four_no))
pp.append(mark(pos("LR", geo)[0] + 36, pos("LR", geo)[1] + 7, False, four_no + 0.2, 22))
pp.append(panel(y=232, h=56, d=0.3))
pp.append(swap_text(180, 266, ["on the way down: is anything bigger?", "5, 3, then 6: nothing bigger ✓", "5 is bigger than 4 ✗"],
                    [0.5, six_ok, five_big], fs=16, fills=[MUT, LIME, CORAL]))
figs["TheProblem"] = "\n".join(pp)

# =====================================================================================
# The problem: count them
# =====================================================================================
T = "Count every good node in the tree."
c_root = at(T, "root five", 1, 1.0)
c_six = at(T, "Six is good", 1, 5.0)
c_r = at(T, "right eight", 1, 6.5)
c_rr = at(T, "eight below it", 1, 9.0)
c_tie = at(T, "a tie", 1, 11.0)
c_four = at(T, "That makes four", 1, 13.0)
c_rest = at(T, "The other four", 1, 15.5)
geo = Geo(190, 30, 56, (78, 42, 22), 18, 18)
ct = [cls_g(draw_tree(geo), "up", 0.2)]
for p, t in (("", c_root), ("LL", c_six), ("R", c_r), ("RR", c_rr)):
    ct.append(cls_g(node(p, geo, "good"), "pop", t))
ct.append(cls_g(bold(pos("RR", geo)[0] - 8, pos("RR", geo)[1] + 40, "8 = 8 is fine", 14, LIME), "pop", c_tie))
for k, p in enumerate(["L", "LLL", "LR", "RL"]):
    ct.append(cls_g(node(p, geo, "bad"), "pop", c_rest + 0.25 * k))
ct.append(panel(y=232, h=56, d=0.3))
ct.append(swap_text(180, 268, ["good nodes: 0", "good nodes: 1", "good nodes: 2", "good nodes: 3", "good nodes: 4"],
                    [0.4, c_root + 0.2, c_six + 0.2, c_r + 0.2, c_rr + 0.2], fs=22, fill=LIME))
ct.append(cls_g(f'<rect x="96" y="242" width="168" height="36" rx="18" fill="none" stroke="{LIME}" stroke-width="2.5"/>', "pop", c_four))
figs["CountThem"] = "\n".join(ct)

# =====================================================================================
# The rules
# =====================================================================================
T = "Up to one hundred thousand nodes."
rd = [at(T, "The tree has", 1, 1.0), at(T, "Values run", 1, 5.0), at(T, "Only a bigger", 1, 10.0), at(T, "one long line", 1, 14.0) - 0.6]
rules = []
rows = [("size", "1 to 100,000 nodes"), ("values", "\u221210,000 to 10,000"), ("ties", "equal is still good"), ("shape", "can be one long line")]
for k, (lab, val) in enumerate(rows):
    y = 8 + k * 72
    d = rd[k]
    rules.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="64" rx="12" fill="{P}"/></g>')
    rules.append(txt(20, y + 24, lab, 13, MUT, anchor="start", cls="fade", d=d + 0.1))
    rules.append(bold(20, y + 50, val, 18, LW, anchor="start", cls="fade", d=d + 0.2))
rules.append(cls_g(f'<path d="M314 26 L296 48 M314 26 L332 48" stroke="{MUT}" stroke-width="2" fill="none"/>'
                   + "".join(f'<circle cx="{x}" cy="{y}" r="8" fill="{LW}"/>' for x, y in ((314, 26), (296, 50), (332, 50))), "pop", rd[0] + 0.4))
rules.append(cls_g(disc(312, 8 + 72 + 32, MINUS + "7", "path", 18, 15), "pop", rd[1] + 0.4))
rules.append(cls_g(disc(286, 8 + 144 + 32, "8", "good", 15, 15) + disc(330, 8 + 144 + 32, "8", "good", 15, 15)
                   + bold(308, 8 + 144 + 38, "=", 18, LW), "pop", rd[2] + 0.4))
chain_pts = [(250 + 22 * i, 8 + 216 + (18 if i % 2 == 0 else 44)) for i in range(5)]
ch = "".join(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{MUT}" stroke-width="2"/>' for a, b in zip(chain_pts, chain_pts[1:]))
ch += "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="{LW}"/>' for x, y in chain_pts)
rules.append(cls_g(ch, "pop", rd[3] + 0.4))
figs["TheRules"] = "\n".join(rules)

# =====================================================================================
# Think first: is the parent enough?
# =====================================================================================
T = "Is it enough to check the parent?"
k_look = at(T, "Look at the four", 1, 1.0)
k_par = at(T, "parent is three", 1, 2.5)
k_bigger = at(T, "four is bigger", 1, 4.0)
k_yes = at(T, "That looks like", 1, 6.0)
k_path = at(T, "path to the four", 1, 8.0)
k_far = at(T, "How far up", 1, 11.0)
geo = Geo(190, 34, 58, (78, 42, 22), 18, 18)
x4, y4 = pos("LR", geo)
x3, y3 = pos("L", geo)
x5, y5 = pos("", geo)
tp = [cls_g(draw_tree(geo), "up", 0.2),
      cls_g(node("LR", geo, "path"), "fade", k_look),
      cls_g(ring(x4, y4, LIME, 25), "pop", k_look),
      cls_g(edge_line((x3, y3), (x4, y4), LIME, 5, "draw", k_par), "fade", 0),
      cls_g(node("L", geo, "path") + node("LR", geo, "path"), "fade", k_par),
      cls_g(bold(x4, y4 + 47, "4 > 3", 16, LIME), "pop", k_bigger),
      cls_g(bold(x4, y4 + 70, "good?", 16, LW), "pop", k_yes),
      cls_g(edge_line((x5, y5), (x3, y3), LW, 5, "draw", k_path), "fade", 0),
      cls_g(node("", geo, "path") + node("L", geo, "path"), "fade", k_path),
      cls_g(ring(x5, y5, LW, 25, dash=True), "pop", k_far),
      cls_g(bold(x5 + 34, y5 + 9, "?", 28, LW, anchor="start"), "pop", k_far + 0.2),
      caption("Which numbers above the 4 count?", k_far + 1.0, y=280)]
figs["ThinkParent"] = "\n".join(tp)

# =====================================================================================
# The obvious way: every node against every number above it
# =====================================================================================
T = "Check each node against every number above it."
times = [at(T, "Five has nothing", 1, 4.0), at(T, "Three is under", 1, 6.5), at(T, "Six beats", 1, 9.0),
         at(T, "The five below", 1, 12.0), at(T, "Four no", 1, 14.0), at(T, "Eight yes", 1, 15.5),
         at(T, "Seven no", 1, 17.0), at(T, "The last eight", 1, 18.5)]
t_end = at(T, "That is four", 1, 21.0)
EVP = trace_paths(build(SPEC))
geo = Geo(190, 26, 48, (78, 42, 22), 17, 17)
pw = [cls_g(draw_tree(geo), "up", 0.2)]
pts = [pos(p, geo) for p in ORDER]
lines1, lines2, fills2 = [], [], []
for k, (p, v, above, ok) in enumerate(EVP):
    t = times[k]
    t_next = times[k + 1] if k + 1 < len(times) else t_end
    anc = [p[:i] for i in range(len(p))]
    assert tuple(TREE[a] for a in anc) == above
    for a in anc:
        pw.append(life(ring(*pos(a, geo), LW, 22, 2.5, dash=True), t, t_next - 0.1))
    pw.append(cls_g(node(p, geo, "good" if ok else "bad"), "pop", t + 0.45))
    lines1.append("above: " + (", ".join(map(str, above)) if above else "nothing"))
    if not above:
        lines2.append(f"{v} is good ✓")
    elif ok:
        lines2.append(f"biggest is {max(above)}, {v} ≥ {max(above)} ✓")
    else:
        lines2.append(f"biggest is {max(above)}, {v} < {max(above)} ✗")
    fills2.append(LIME if ok else CORAL)
pw.append(cls_g(walk(ring(*pts[-1], LIME, 23, 3), pts, times[1:]), "fade", times[0] - 0.3))
pw.append(panel(y=220, h=72, d=0.3))
pw.append(swap_text(180, 248, ["a list of the numbers above"] + lines1 + ["count the good ones"],
                    [0.5] + times + [t_end], fs=16, fill=LW))
pw.append(swap_text(180, 276, lines2 + ["4 good nodes"], [t + 0.35 for t in times] + [t_end], fs=17, fills=fills2 + [LIME]))
figs["PathsWalk"] = "\n".join(pw)

# =====================================================================================
# The cost of reading whole lists
# =====================================================================================
T = "The same numbers are read again and again."
c_each = at(T, "Every node reads", 1, 1.0)
c_root = at(T, "The root five", 1, 3.0)
c_line = at(T, "one long line", 1, 8.0)
c_five = at(T, "five billion", 1, 13.0)
c_over = at(T, "worked out", 1, 17.0)
READS = {}
for p in ORDER:
    for i in range(len(p)):
        READS[p[:i]] = READS.get(p[:i], 0) + 1
assert READS == {"": 7, "L": 3, "LL": 1, "R": 2} and sum(READS.values()) == lookups(build(SPEC)) == 13
assert lookups(build([1])) == 0 and 100_000 * 99_999 // 2 == 4_999_950_000
geo = Geo(196, 24, 38, (70, 40, 20), 13, 13)
pc = [cls_g(draw_tree(geo), "up", 0.2)]
pc.append(cls_g(ring(*pos("", geo), CORAL, 18), "pop", c_root))
pc.append(cls_g(node("", geo, "bad"), "fade", c_root))
for k, p in enumerate(["", "L", "R", "LL"]):
    x, y = pos(p, geo)
    n = READS[p]
    dx = -34 if p in ("L", "LL") else 34
    t = c_root + 0.3 if p == "" else c_root + 1.4 + 0.35 * k
    pc.append(cls_g(bold(x + dx, y + 5, f"×{n}", 16, CORAL, anchor="middle"), "pop", t))
pc.append(txt(16, 24, "times each", 12, MUT, anchor="start", cls="fade", d=c_root + 0.3))
pc.append(txt(16, 40, "number is read", 12, MUT, anchor="start", cls="fade", d=c_root + 0.3))
pc.append(bold(16, 176, "one long line, 100,000 nodes", 14, LW, anchor="start", cls="fade", d=c_line))
pc.append(txt(16, 200, "reads from the lists above", 13, MUT, anchor="start", cls="fade", d=c_line + 0.3))
pc.append(f'<rect class="grow" style="--d:{c_line + 0.6:.2f}s" x="16" y="208" width="328" height="22" rx="5" fill="{CORAL}"/>')
pc.append(bold(344, 250, "4,999,950,000", 17, CORAL, anchor="end", cls="fade", d=c_five))
pc.append(caption("The biggest is found again at every node.", c_over, y=282, color=LW))
figs["PathsCost"] = "\n".join(pc)

# =====================================================================================
# The key idea: pass the biggest number down
# =====================================================================================
T = "Carry one number down: the biggest so far."
k_pat = at(T, "This is", 1, 1.0)
k_pass = at(T, "Pass down the biggest", 1, 8.0)
k_good = at(T, "A node is good", 1, 11.0)
k_kids = at(T, "Its children then", 1, 15.0)
geo = BIG._replace(y0=68, dy=48)
key = [cls_g(f'<rect x="72" y="6" width="216" height="30" rx="15" fill="{LIME}"/>'
             f'<text x="180" y="26" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 9</text>', "pop", k_pat),
       cls_g(draw_tree(geo), "fade", 0.3)]


def kbox(p):
    return box_pos(p, geo)


for p in sorted(TREE, key=len):
    t = k_pass + 0.55 * len(p)
    x, y = kbox(p)
    if p:
        px, py = kbox(p[:-1])
        key.append(cls_g(f'<g class="move" style="--d:{t:.2f}s;--dx:{px - x:.0f}px;--dy:{py - y:.0f}px">{box(x, y, BEST[p])}</g>', "fade", t))
    else:
        key.append(cls_g(box(x, y, BEST[p]), "pop", t))
x, y = pos("LL", geo)
key.append(life(ring(x, y, LIME, 23), k_good, k_kids - 0.1, "pop"))
key.append(cls_g(node("LL", geo, "good"), "pop", k_good + 0.6))
key.append(life(ring(*kbox("LLL"), LIME, 17, 3), k_kids, None, "pop"))
key.append(panel(y=244, h=46, d=0.3))
key.append(swap_text(180, 272, ["the box: biggest number above", "good if value ≥ biggest above", "children get the bigger of the two"],
                     [k_pass, k_good, k_kids], fs=15, fills=[MUT, LIME, LIME]))
figs["KeyIdea"] = "\n".join(key)

# =====================================================================================
# Why it works: only the biggest matters
# =====================================================================================
T = "Only the biggest number above matters."
w_sit = at(T, "sit five three", 1, 2.5)
w_good = at(T, "To be good", 1, 5.0)
w_reach = at(T, "reaches six", 1, 8.0)
w_one = at(T, "shrinks to one", 1, 12.0)
w_not = at(T, "does not reach", 1, 15.0)
why = []
chip_x = [70, 150, 230]
why.append(txt(180, 20, "the numbers above the lower 5", 13, MUT, cls="fade", d=0.3))
for i, v in enumerate((5, 3, 6)):
    inner = disc(chip_x[i], 52, v, "path", 20, 18)
    t_in = w_sit + 0.5 * i
    if v == 6:
        why.append(cls_g(inner, "pop", t_in))
        why.append(cls_g(disc(chip_x[i], 52, v, "good", 20, 18), "fade", w_one))
    else:
        why.append(life(inner, t_in, w_one, "pop"))
        why.append(cls_g(disc(chip_x[i], 52, v, "dim", 20, 18), "fade", w_one + 0.1))
why.append(cls_g(disc(310, 52, 5, "plain", 20, 18), "pop", 0.3))
why.append(cls_g(bold(270, 59, "?", 20, LW), "fade", w_good))
NL, X = 150, {0: 24, 3: 108, 5: 196, 6: 240, 8: 328}
why.append(f'<path d="M{X[0]} {NL} H344" stroke="{MID}" stroke-width="4" fill="none" stroke-linecap="round"/>')
why.append(txt(30, NL + 34, "smaller", 12, MUT, anchor="start"))
why.append(txt(338, NL + 34, "bigger", 12, MUT, anchor="end"))
# the part of the line that reaches all three, drawn from six up
why.append(cls_g(f'<rect x="{X[6]}" y="{NL - 10}" width="{344 - X[6]}" height="20" rx="6" fill="{LIME}"/>', "fade", w_reach))
for i, v in enumerate((3, 5, 6)):
    t = w_good + 0.5 * i
    why.append(cls_g(f'<path d="M{X[v]} {NL - 28} V{NL + 14}" stroke="{LIME if v == 6 else LW}" stroke-width="3" stroke-dasharray="4 4"/>'
                     + bold(X[v], NL - 36, str(v), 17, LIME if v == 6 else LW), "pop", t))
why.append(cls_g(f'<circle cx="{X[5]}" cy="{NL}" r="14" fill="{CORAL}"/>' + bold(X[5], NL + 5, "5", 15, INK), "pop", w_not - 0.3))
why.append(cls_g(bold(X[5], NL + 34, "below 6 ✗", 14, CORAL), "pop", w_not))
why.append(panel(y=214, h=72, d=0.3))
why.append(swap_text(180, 242, ["three numbers to beat", "reach 6, and you reach 5 and 3 too", "one number is enough: 6"],
                     [0.5, w_reach, w_one], fs=16, fills=[MUT, LW, LIME]))
why.append(cls_g(bold(180, 270, "the rest of the list can be forgotten", 14, MUT), "fade", w_one + 1.0))
figs["WhyBiggest"] = "\n".join(why)


# =====================================================================================
# The walks: the number goes down
# =====================================================================================
def base_walk():
    return [cls_g(draw_tree(BIG), "up", 0.2)]


T = "Down the left side, the number grows."
start = at(T, "Start at five", 1, 0.8)
g_root = at(T, "It is good", 1, 2.5)
kids = at(T, "Its children get", 1, 3.5)
no3 = at(T, "Three is smaller", 1, 5.0)
g6_in = at(T, "Six gets five", 1, 7.0)
g6 = at(T, "so good", 1, 8.5)
in6 = at(T, "Its child gets", 1, 9.5)
no5 = at(T, "That five is", 1, 11.0)
in4 = at(T, "four gets five", 1, 14.0)
no4 = at(T, "Not good", 3, 16.0)
wl = base_walk()
left_in = {"": (start, BEST[""]), "L": (kids, BEST["L"]), "R": (kids + 0.3, BEST["R"]), "LL": (g6_in, BEST["LL"]),
           "LLL": (in6, BEST["LLL"]), "LR": (in4, BEST["LR"])}
for p, (t, v) in left_in.items():
    wl.append(down_box(p, v, t))
left_verdict = {"": g_root, "L": no3 + 0.6, "LL": g6, "LLL": no5 + 0.6, "LR": no4}
for p, t in left_verdict.items():
    wl.append(cls_g(node(p, BIG, "good" if p in GOOD else "bad"), "pop", t))
visit = ["", "L", "LL", "LLL", "L", "LR"]
vt = [start, no3 - 0.2, g6_in, in6, in4 - 1.2, in4]
assert all(a < b for a, b in zip(vt, vt[1:])), vt
vp = [pos(p, BIG) for p in visit]
wl.append(cls_g(walk(ring(*vp[-1], LW, 23, 3), vp, vt[1:]), "fade", start))
wl.append(panel(y=228, h=62, d=0.3))
wl.append(txt(180, 250, "dashed box: biggest number above", 13, MUT, cls="fade", d=0.5))
wl.append(swap_text(180, 278, ["good nodes: 0", "good nodes: 1", "good nodes: 2"], [0.6, g_root + 0.1, g6 + 0.1], fs=19, fill=LIME))
figs["WalkLeft"] = "\n".join(wl)

T = "The right side starts from five again."
leak = at(T, "never leaks", 1, 3.5)
in8 = at(T, "Eight gets five", 1, 6.0)
g8 = at(T, "so good", 1, 8.0)
kids8 = at(T, "Its children get", 1, 9.0)
no7 = at(T, "Seven is smaller", 1, 11.0)
tie = at(T, "other eight ties", 1, 13.5)
total = at(T, "total is four", 1, 16.0)
done = {p: ("good" if p in GOOD else "bad") for p in ("", "L", "LL", "LLL", "LR")}
wr = [cls_g(draw_tree(BIG, done), "up", 0.2)]
for p in ("", "L", "R", "LL", "LLL", "LR"):
    wr.append(cls_g(box(*box_pos(p), BEST[p]), "fade", 0.4))
wr.append(life(ring(*box_pos("LLL"), CORAL, 17), leak - 0.3, in8, "pop"))
wr.append(life(txt(12, 222, "the 6 stays on this side", 13, MUT, anchor="start"), leak, in8))
wr.append(cls_g(node("R", BIG, "good"), "pop", g8))
for p in ("RL", "RR"):
    wr.append(down_box(p, BEST[p], kids8 + (0.3 if p == "RR" else 0)))
wr.append(cls_g(node("RL", BIG, "bad"), "pop", no7 + 0.6))
wr.append(cls_g(node("RR", BIG, "good"), "pop", tie + 0.6))
wr.append(cls_g(bold(pos("RR", BIG)[0] - 8, pos("RR", BIG)[1] + 38, "8 ≥ 8", 14, LIME), "pop", tie + 0.4))
visit = ["", "R", "RL", "RR"]
vp = [pos(p, BIG) for p in visit]
vt = [in8 - 0.6, in8, no7 - 0.2, tie]
wr.append(cls_g(walk(ring(*vp[-1], LW, 23, 3), vp, vt[1:]), "fade", vt[0]))
wr.append(panel(y=228, h=62, d=0.3))
wr.append(txt(180, 250, "dashed box: biggest number above", 13, MUT, cls="fade", d=0.3))
wr.append(swap_text(180, 278, ["good nodes: 2", "good nodes: 3", "good nodes: 4"], [0.4, g8 + 0.1, tie + 0.7], fs=19, fill=LIME))
wr.append(cls_g(f'<rect x="102" y="257" width="156" height="28" rx="14" fill="none" stroke="{LIME}" stroke-width="2.5"/>', "pop", total))
figs["WalkRight"] = "\n".join(wr)

# =====================================================================================
# The counts come back up
# =====================================================================================
T = "Each call hands a count back up."
t_rule = at(T, "A call counts", 1, 1.0)
u = {"LLL": at(T, "lower five returns", 1, 5.0), "LL": at(T, "six returns one", 1, 6.5),
     "LR": at(T, "Four returns", 1, 8.0), "L": at(T, "three returns one", 1, 9.5),
     "RL": at(T, "seven returns", 1, 12.0), "RR": at(T, "eight returns one", 1, 13.5),
     "R": at(T, "parent returns two", 1, 15.0), "": at(T, "The root adds", 1, 17.0)}
ret = {e[1]: e[3] for e in EV if e[0] == "return"}
assert ret == {"LLL": 0, "LL": 1, "LR": 0, "L": 1, "RL": 0, "RR": 1, "R": 2, "": 4}
states = {p: ("good" if p in GOOD else "bad") for p in TREE}
cu = [cls_g(draw_tree(BIG, states), "up", 0.2)]


def chip(x, y, n):
    return (f'<rect x="{x - 12:g}" y="{y - 12:g}" width="24" height="24" rx="12" fill="{LW}"/>'
            f'<text x="{x:g}" y="{y + 6:g}" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">{n}</text>')


for p, t in u.items():
    x, y = box_pos(p)
    cu.append(cls_g(chip(x, y, ret[p]), "pop", t + 0.2))
    if p:                                       # a copy of the count travels up to the parent
        (cx, cy), (px, py) = pos(p, BIG), pos(p[:-1], BIG)
        mx, my = (cx + px) / 2, (cy + py) / 2
        cu.append(life(f'<g class="move" style="--d:{t + 0.5:.2f}s;--dx:{cx - mx:.0f}px;--dy:{cy - my:.0f}px">{chip(mx, my, ret[p])}</g>', t + 0.5, t + 1.5))
cu.append(panel(y=228, h=62, d=0.3))
cu.append(swap_text(180, 254, ["returns: itself, plus both sides", "left side: 6 gives 1, then 3 gives 1", "right side: 8 returns 1 + 0 + 1 = 2", "root: 1 + 1 + 2 = 4"],
                    [t_rule, u["LL"], u["RL"], u[""]], fs=16, fills=[MUT, LW, LW, LIME]))
cu.append(txt(180, 279, "green counts one, red counts zero", 13, MUT, cls="fade", d=t_rule + 0.8))
figs["CountsUp"] = "\n".join(cu)

# =====================================================================================
# The code cards, read from solution.py
# =====================================================================================
src = open(os.path.join(HERE, "solution.py")).read().split("\n")
KEYWORDS = {"def", "if", "not", "return", "while", "and", "or", "else", "for", "in", "None", "True", "False", "is", "continue"}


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


def bar(i, j, t_in, t_out, y0, lh):
    y = y0 + 44 + i * lh - 16
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * lh - 2}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


def tag(i, s, t, color, y0, lh):
    return txt(340, y0 + 44 + i * lh, s, 13, color, anchor="end", extra=' font-weight="600"', cls="fade", d=t)


T = "One small function passes the number down."
c1 = at(T, "An empty spot", 1, 1.0) - 0.2
c2 = at(T, "Otherwise", 1, 3.0) - 0.2
c3 = at(T, "Then raise best", 1, 6.0) - 0.2
c4 = at(T, "Count the left", 1, 9.0) - 0.2
c5 = at(T, "Return all three", 1, 12.0) - 0.2
c6 = at(T, "The first call", 1, 14.0) - 0.2
NODES = code_lines("good_nodes")
assert shown(NODES) == block("good_nodes") and len(NODES) == 8
Y0, LH = 14, 29
spans = [(1, 2, c1, c2), (3, 3, c2, c3), (4, 4, c3, c4), (5, 6, c4, c5), (7, 7, c5, c6), (0, 0, c6, None)]
bars = [bar(i, j, a, None if b is None else b - 0.05, Y0, LH) for i, j, a, b in spans]
figs["Code"] = (code_window(NODES, y0=Y0, lh=LH, under=bars) + "\n" + tag(2, "empty: 0", c1 + 0.1, LIME, Y0, LH)
                + tag(4, "raise it", c3 + 0.1, LIME, Y0, LH))

T = "Pop, compare, and push both children."
d1 = at(T, "Start with", 1, 0.5)
d2 = at(T, "Pop a pair", 1, 3.0) - 0.2
d3 = at(T, "If the value", 1, 6.0) - 0.2
d4 = at(T, "Then raise best", 1, 8.0) - 0.2
d5 = at(T, "Push both", 1, 9.5) - 0.2
d6 = at(T, "When the stack", 1, 12.0) - 0.2
STK = code_lines("good_stack")
assert shown(STK) == block("good_stack") and len(STK) == 12
Y1, LH1 = 6, 21
spans = [(1, 1, d1, d2), (2, 5, d2, d3), (6, 7, d3, d4), (8, 8, d4, d5), (9, 10, d5, d6), (11, 11, d6, None)]
bars = [bar(i, j, a, None if b is None else b - 0.05, Y1, LH1) for i, j, a, b in spans]
figs["CodeStack"] = (code_window(STK, y0=Y1, lh=LH1, under=bars) + "\n" + tag(5, "skip empty", d2 + 0.1, LIME, Y1, LH1)
                     + tag(7, "count", d3 + 0.1, LIME, Y1, LH1))

# =====================================================================================
# Another way: your own stack of (node, biggest above)
# =====================================================================================
T = "Your own stack can carry the pairs."
s_keep = at(T, "keep your own", 1, 4.0)
p5 = at(T, "Pop five", 1, 8.0)
push5 = at(T, "Push both", 1, 9.5)
p3 = at(T, "Pop three", 1, 11.0)
p6 = at(T, "Pop six", 1, 14.0)
carry = at(T, "Carry on", 1, 18.0)
said = at(T, "is empty", 1, 21.0, end=True)
count, SEV = trace_stack(build(SPEC))
assert count == 4 and [e[2] for e in SEV] == [5, 3, 6, 5, 4, 8, 7, 8]
assert [p for _, p, *_ in SEV] == ORDER
gap = (said - 0.3 - carry) / 4
assert gap >= 0.25, gap
st_times = [p5, p3, p6] + [carry + gap * k for k in range(5)]
push_times = [push5, p3 + 0.9, p6 + 1.4] + [t + gap / 2 for t in st_times[3:]]
geo = Geo(116, 36, 52, (52, 28, 14), 13, 14)
os_ = [cls_g(draw_tree(geo), "up", 0.2)]
os_.append(f'<rect class="fade" style="--d:{s_keep:.2f}s" x="232" y="8" width="120" height="212" rx="12" fill="{P}"/>')
os_.append(cls_g(bold(292, 30, "your stack", 13, LW) + txt(292, 47, "node · biggest", 12, MUT), "fade", s_keep))


def entry(slot, v, b):
    """slot 0 is the bottom of the stack."""
    y = 174 - slot * 40
    return (f'<rect x="244" y="{y}" width="96" height="34" rx="8" fill="{LW}"/>'
            f'<text x="267" y="{y + 23}" text-anchor="middle" font-size="17" font-weight="600" fill="{G}">{v}</text>'
            f'<path d="M292 {y + 7} V{y + 27}" stroke="{G}" stroke-width="1.5"/>'
            f'<text x="317" y="{y + 23}" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">{fmt(b)}</text>')


# entries: (node path, val, best) with the time it appears and the time it is popped
alive = {"": (0, 5, float("-inf"), s_keep + 0.3)}
spans_ = []
stack_order = [""]
for k, (_, p, v, best, ok, left) in enumerate(SEV):
    slot, val, b, t_in = alive.pop(p)
    stack_order.remove(p)
    spans_.append((slot, val, b, t_in, st_times[k]))
    new = [q for q, _, _ in left if q not in alive]
    for q, val_q, b_q in left:
        if q in new:
            alive[q] = ([x[0] for x in left].index(q), val_q, b_q, push_times[k])
    assert [x[0] for x in left] == stack_order + new
    stack_order += new
assert not alive
for slot, val, b, t_in, t_out in spans_:
    os_.append(life(entry(slot, val, b), t_in, t_out, "up" if t_in < t_out - 0.6 else "fade"))
for k, (_, p, v, best, ok, left) in enumerate(SEV):
    os_.append(cls_g(node(p, geo, "good" if ok else "bad"), "pop", st_times[k]))
pts = [pos(p, geo) for p in ORDER]
os_.append(cls_g(walk(ring(*pts[-1], LW, 18, 2.5), pts, st_times[1:]), "fade", p5 - 0.2))
msgs = [f"pop {v} with {fmt(b)}: " + ("count ✓" if ok else "no ✗") for _, _, v, b, ok, _ in SEV]
tally, counts = 0, []
for e in SEV:
    tally += e[4]
    counts.append(f"count: {tally}")
os_.append(panel(y=228, h=64, d=0.3))
# the five quick pops share one message and jump to the final count: one message each would flicker
os_.append(swap_text(180, 254, ["start: the root and " + NEG] + msgs[:3] + ["the rest, the same way"], [s_keep] + st_times[:4], fs=16,
                     fills=[MUT] + [LIME if e[4] else CORAL for e in SEV[:3]] + [LW]))
os_.append(swap_text(180, 281, ["count: 0"] + counts[:3] + [counts[-1]], [0.4] + [t + 0.1 for t in st_times[:3]] + [st_times[-1] + 0.1], fs=17, fill=LW))
os_.append(cls_g(bold(292, 190, "empty", 15, MUT), "fade", st_times[-1] + 0.4))
figs["OwnStack"] = "\n".join(os_)

# =====================================================================================
# The cost
# =====================================================================================
T = "From five billion reads to one visit each."
s_once = at(T, "visits each node once", 1, 2.0)
s_five = at(T, "almost five billion", 1, 8.0)
s_deep = at(T, "as deep as", 1, 11.0)
s_17 = at(T, "seventeen", 1, 13.0)
s_long = at(T, "long line", 1, 15.0)
s_own = at(T, "Your own stack", 1, 18.0)
co = [bold(180, 20, "a tree of 100,000 nodes", 14, LW, cls="fade", d=0.3)]
co += [txt(16, 46, "read the lists, one long line: reads", 13, MUT, anchor="start", cls="fade", d=0.5),
       f'<rect class="grow" style="--d:0.70s" x="16" y="52" width="328" height="20" rx="5" fill="{CORAL}"/>',
       bold(344, 90, "4,999,950,000", 15, CORAL, anchor="end", cls="fade", d=max(1.3, s_five)),
       txt(16, 112, "one number down: visits", 13, MUT, anchor="start", cls="fade", d=s_once - 0.2),
       f'<rect class="grow" style="--d:{s_once:.2f}s" x="16" y="118" width="2" height="20" rx="1" fill="{LIME}"/>',
       bold(26, 133, "100,000  (too thin to see at this scale)", 13, LIME, anchor="start", cls="fade", d=s_once + 0.4)]
co.append(cls_g(f'<path d="M16 154 H344" stroke="{MID}" stroke-width="2" stroke-dasharray="3 5"/>', "fade", s_deep - 0.2))
co.append(bold(180, 176, "calls open at once", 14, LW, cls="fade", d=s_deep))
co += [txt(16, 204, "shortest tree", 13, MUT, anchor="start", cls="fade", d=s_17 - 0.3),
       f'<rect class="grow" style="--d:{s_17:.2f}s" x="124" y="190" width="2" height="18" rx="1" fill="{LIME}"/>',
       bold(134, 204, "17", 14, LIME, anchor="start", cls="fade", d=s_17 + 0.3),
       txt(16, 232, "one long line", 13, MUT, anchor="start", cls="fade", d=s_long - 0.3),
       f'<rect class="grow" style="--d:{s_long:.2f}s" x="124" y="218" width="220" height="18" rx="5" fill="{CORAL}"/>',
       bold(338, 232, "100,000", 14, INK, anchor="end", cls="fade", d=s_long + 0.9),
       caption("Own stack: no deep calls.", s_own, y=280)]
figs["Cost"] = "\n".join(co)

# =====================================================================================
# Watch out: a start of zero fails on negative numbers
# =====================================================================================
T = "Do not start the biggest number at zero."
z_tree = {"": -4, "L": -2, "R": -9}
z_spec = [-4, -2, -9]
assert good_zero_start(build(z_spec)) == 0 and good_nodes(build(z_spec)) == 2
z_in = at(T, "Take a root", 1, 2.0)
z_zero = at(T, "Start at zero", 1, 6.0)
z_none = at(T, "count is zero", 1, 9.0)
z_two = at(T, "right count is two", 1, 11.0)
z_inf = at(T, "Start with minus", 1, 13.0)
ga = Geo(180, 44, 64, (74,), 23, 18)
zb = [cls_g(draw_tree(ga, tree=z_tree), "up", max(0.2, z_in - 0.5))]
zb.append(life(box(ga.cx + 44, ga.y0, "0", CORAL), z_zero, z_two - 0.1, "pop"))
for k, p in enumerate(["", "L", "R"]):
    zb.append(life(node(p, ga, "bad", z_tree), z_zero + 0.5 + 0.4 * k, z_two - 0.1, "pop"))
zb.append(cls_g(node("", ga, "good", z_tree) + node("L", ga, "good", z_tree), "pop", z_two + 0.2))
zb.append(cls_g(node("R", ga, "bad", z_tree), "pop", z_two + 0.5))
zb.append(cls_g(box(ga.cx + 48, ga.y0, NEG, LIME), "pop", z_two + 0.2))
zb.append(panel(y=148, h=44, d=0.3))
zb.append(swap_text(180, 176, ["start at 0, or at " + NEG + "?", "start at 0: nothing reaches 0", "start at 0: count 0 ✗", "right answer: count 2 ✓"],
                    [0.5, z_zero, z_none, z_two], fs=17, fills=[MUT, LW, CORAL, LIME]))
zb.append(cls_g(f'<rect x="8" y="208" width="344" height="78" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                + txt(20, 228, "the fix, already in the code", 12, LIME, anchor="start", extra=' font-weight="600"')
                + f'<text class="code" x="20" y="252" font-size="13" fill="{LW}">def good_nodes(node, best=-inf):</text>'
                + txt(20, 275, "minus infinity is below every value", 13, MUT, anchor="start"), "up", z_inf))
assert "def good_nodes(node, best=-inf):" in block("good_nodes")
figs["ZeroStart"] = "\n".join(zb)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
for w in WARN if MAN else []:
    print("WARNING: default used for", w, file=sys.stderr)
