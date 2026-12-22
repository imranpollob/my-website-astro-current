"""Generate the lc-binary-tree-right-side-view short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-binary-tree-right-side-view/figures.py src/components/shorts/figures/lc-binary-tree-right-side-view
The traces come from the tested module solution.py. Walk timings come from the narration's word timings
(public/shorts/lc-binary-tree-right-side-view/audio/manifest.json) when it exists; before narration
they are estimated.
"""
import inspect, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import (bfs_trace, chain, complete_tree, deepest_calls, depth_first_trace,  # noqa: E402
                      example_tree, live_size_trace, most_waiting, rewalk_trace, rewalk_visits,
                      right_children_only_bug, right_view, right_view_live_size_bug)

SLUG = "lc-binary-tree-right-side-view"
OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(card, phrase, occ=1, default=1.0, end=False):
    """Start time (or end time) of a phrase in a card's narration. Card 1 is the cover."""
    if not MAN:
        return default
    c = MAN["cards"][card - 1]
    toks = [_norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    p = [_norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (card, phrase, hits)
    i = hits[occ - 1]
    return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]


def rising(ts):
    assert all(a < b for a, b in zip(ts, ts[1:])), ts
    return ts


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, cls="", d=None, code=False):
    c = " ".join(k for k in (cls, "code" if code else "") if k)
    a = f' class="{c}"' if c else ""
    a += f' style="--d:{d:.2f}s"' if cls else ""
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(text, d, y=288, color=LIME):
    return txt(180, y, text, 15, color, bold=True, cls="fade", d=d)


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def walk(inner, hops):
    """hops: (delay, dx, dy) in time order; each is the offset before that hop."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", code=False):
    """Show values one after another at one place; each is gone before the next fades in."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = txt(x, y, v, fs, f, anchor=anchor, bold=True, cls="fade", d=t, code=code)
        if not last:
            el = g("out", times[k + 1] - 0.32, el)
        parts.append(el)
    return "\n".join(parts)


def cell(x, y, w, h, v, state="on", fs=14):
    fill, ink = {"on": (LW, G), "off": (MID, LW), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')


def colorize(line):
    """Split one line of Python into (text, colour) parts: keywords in lime, the rest light."""
    merged = []
    for tok in re.findall(r"\s+|\w+|[^\w\s]+", line):
        if tok.isspace() and merged:          # a space-only tspan would be dropped, so it joins the one before
            merged[-1] = (merged[-1][0] + tok, merged[-1][1])
            continue
        c = LIME if tok in ("def", "for", "in", "while", "if", "else", "return", "is", "None") else LW
        if merged and merged[-1][1] == c:
            merged[-1] = (merged[-1][0] + tok, c)
        else:
            merged.append((tok, c))
    return merged


def code_window(fn, y0=4, fs=13, lh=19, d0=0.2, groups=()):
    """The source of a function in solution.py, line for line.
    groups: (stripped lines, time in, time out or None): a highlight bar behind those lines."""
    src = inspect.getsource(fn).rstrip("\n").split("\n")
    li = {s.strip(): i for i, s in enumerate(src) if s.strip()}
    h = 44 + (len(src) - 1) * lh + 14
    assert y0 + h <= 294, ("code window too tall", y0 + h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for lines, t_in, t_out in groups:
        bars = "".join(f'<rect x="14" y="{y0 + 44 + li[s] * lh - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>' for s in lines)
        el = g("fade", t_in, bars)
        out.append(g("out", t_out, el) if t_out is not None else el)
    for i, raw in enumerate(src):
        if not raw.strip():
            continue
        ind = (len(raw) - len(raw.lstrip(" "))) // 4
        y = y0 + 44 + i * lh
        assert 22 + 16 * ind + 7.85 * len(raw.strip()) <= 346, ("code line too wide", raw)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in colorize(raw.strip()))
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- the example tree and its layout (the right edge is kept free for the eyes) ----------
TREE = example_tree()
VIEW = right_view(TREE)
assert VIEW == [12, 15, 20, 18]
LEVELS = [[12], [17, 15], [11, 19, 20], [14, 18]]
LY = [28, 68, 108, 148]
R = 15
EYE_X = 338
POS, PARENT, DEPTH = {}, {}, {}


def _layout(n, d, slot, parent):
    if n is None:
        return
    POS[n.val] = (8 + (slot + 0.5) * 300 / 2 ** d, LY[d])
    PARENT[n.val], DEPTH[n.val] = parent, d
    _layout(n.left, d + 1, 2 * slot, n.val)
    _layout(n.right, d + 1, 2 * slot + 1, n.val)


_layout(TREE, 0, 0, None)
ORDER = [v for lv in LEVELS for v in lv]
assert len(POS) == 8 and sorted(POS) == sorted(ORDER)
assert [v for v in ORDER if DEPTH[v] == 2] == [11, 19, 20]
NODE_STYLE = {"dim": (P, MUT, MID), "on": (LW, G, LW), "off": (MID, LW, MID), "hit": (LIME, G, LIME), "bad": (CORAL, INK, CORAL)}


def node(v, state="on", ring=None, pos=None):
    x, y = pos or POS[v]
    fill, ink, stroke = NODE_STYLE[state]
    r = f'<circle cx="{x:g}" cy="{y}" r="{R + 4}" fill="none" stroke="{ring}" stroke-width="2.5"/>' if ring else ""
    return (f'{r}<circle cx="{x:g}" cy="{y}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 5.5:g}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{ink}">{v}</text>')


def edge(a, b, color=MID, width=2.5):
    (x1, y1), (x2, y2) = POS[a], POS[b]
    return f'<line x1="{x1:g}" y1="{y1}" x2="{x2:g}" y2="{y2}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'


def edges(color=MID, only=None):
    return "\n".join(edge(p, v, color) for v, p in PARENT.items() if p is not None and (not only or v in only))


def tree(state="on"):
    return edges() + "\n" + "\n".join(node(v, state) for v in ORDER)


def eye(y, x=EYE_X, color=LW):
    return (f'<path d="M{x - 11} {y} q11 -10 22 0 q-11 10 -22 0 z" fill="{P}" stroke="{color}" stroke-width="1.8"/>'
            f'<circle cx="{x - 3}" cy="{y}" r="3.6" fill="{color}"/>')


def ray(v, color=LIME):
    """A sight line from the eye leftward to the node's right edge."""
    x, y = POS[v]
    end = x + R + 5
    return (f'<line x1="{EYE_X - 15}" y1="{y}" x2="{end + 3:g}" y2="{y}" stroke="{color}" stroke-width="2.2" stroke-dasharray="5 4"/>'
            f'<path d="M{end:g} {y} l8 -5 v10 z" fill="{color}"/>')


def band(level, color=LIME, w=352):
    y = LY[level] - 19
    return f'<rect x="4" y="{y}" width="{w}" height="38" rx="10" fill="{P}" stroke="{color}" stroke-width="1.5"/>'


# ---------- the answer row ----------
VW, VG = 40, 6


def view_row(y, ds, x0=88, label="answer", d_label=None, state="hit", h=30):
    out = [txt(x0 - 10, y + h / 2 + 5, label, 13, MUT, anchor="end", cls="fade", d=ds[0] - 0.2 if d_label is None else d_label)]
    for i, (v, d) in enumerate(zip(VIEW, ds)):
        out.append(g("fade", max(0.1, ds[0] - 0.2) if d_label is None else d_label,
                     f'<rect x="{x0 + i * (VW + VG)}" y="{y}" width="{VW}" height="{h}" rx="6" fill="none" stroke="{MID}" stroke-width="1.5"/>'))
        out.append(g("pop", d, cell(x0 + i * (VW + VG), y, VW, h, v, state, 15)))
    return out


figs = {}

# ---------- Card 1, the cover ----------
cov = [g("fade", 0.2, edges())]
for lv, vals in enumerate(LEVELS):
    for v in vals:
        cov.append(g("pop", 0.3 + 0.2 * lv, node(v, "hit" if v in VIEW else "off")))
for lv, v in enumerate(VIEW):
    cov.append(g("fade", 1.3 + 0.3 * lv, eye(LY[lv]) + ray(v)))
cov += view_row(192, [1.5 + 0.3 * lv for lv in range(4)])
cov.append(caption("What the eye on the right can see.", 2.9, y=256))
figs["Cover"] = "\n".join(cov)

# ---------- Card 2, the problem: one node per level ----------
C = 2
t_lv = rising([at(C, "Twelve is alone", default=2.2), at(C, "level two", default=4.6),
               at(C, "level three", default=7.0), at(C, "level four", default=9.6)])
t_see = rising([at(C, "see it", default=3.8), at(C, "fifteen stands", default=5.6),
                at(C, "twenty hides", default=8.0), at(C, "see eighteen", default=10.8)])
t_ans = at(C, "The answer", default=12.0)
q = []
for lv in range(4):
    q.append(g("out", (t_lv[lv + 1] - 0.05) if lv < 3 else t_ans - 0.05, g("fade", t_lv[lv], band(lv))))
q.append(g("fade", 0.2, edges()))
for lv in range(4):
    q.append(g("fade", 0.3, eye(LY[lv])))
for lv, vals in enumerate(LEVELS):
    for v in vals:
        q.append(node(v, "on"))
        if v in VIEW:
            q.append(g("pop", t_see[lv], node(v, "hit")))
        else:
            q.append(g("fade", t_see[lv], node(v, "off")))
    q.append(g("fade", t_see[lv], ray(VIEW[lv])))
q += view_row(192, [t + 0.3 for t in t_see], d_label=0.4)
q.append(caption("The rightmost node of each level.", t_ans + 0.3, y=256))
figs["TheView"] = "\n".join(q)

# ---------- Card 3, the view reaches into the left side, and tiny trees ----------
C = 3
t_left = at(C, "left half", default=1.2)
t_still = at(C, "still see", default=3.0)
t_one = at(C, "one node", default=7.0)
t_empty = at(C, "empty tree", default=10.0)
MIDX = POS[12][0]
lr = [g("fade", t_left, f'<rect x="4" y="46" width="{MIDX - 4:g}" height="124" rx="10" fill="{P}"/>'
        + f'<line x1="{MIDX:g}" y1="46" x2="{MIDX:g}" y2="170" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 4"/>'
        + txt(10, 24, "left half", 13, MUT, anchor="start"))]
lr.append(edges())
for v in ORDER:
    lr.append(node(v, "on" if v != 18 else "hit"))
lr.append(g("pop", t_left + 0.3, f'<circle cx="{POS[18][0]:g}" cy="{POS[18][1]}" r="{R + 5}" fill="none" stroke="{LW}" stroke-width="2.5"/>'))
lr.append(g("fade", t_still, eye(LY[3]) + ray(18)))


def panel(x, head, shape, out, d):
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="{x}" y="188" width="166" height="96" rx="12" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
            + txt(x + 83, 210, head, 13, MUT) + shape
            + txt(x + 83, 271, out, 17, LIME, bold=True, code=True) + '</g>')


lr.append(panel(8, "one node", node(16, "hit", pos=(91, 234)), "[16]", t_one))
lr.append(panel(186, "empty tree", f'<circle cx="269" cy="234" r="{R}" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>', "[]", t_empty))
figs["LeftReach"] = "\n".join(lr)

# ---------- Card 4, the rules: the shape decides ----------
C = 4
t_nodes = at(C, "between", default=1.2)
t_vals = at(C, "Values run", default=4.5)
t_shape = at(C, "shape", 2, default=9.0)
t_chain = at(C, "chain", default=11.0)
t_all = at(C, "all one hundred", default=13.0)
t_full = at(C, "Fill each level", default=15.0)
t_seven = at(C, "see seven", default=19.0)
SEEN_CHAIN, SEEN_FULL = len(right_view(chain(100))), len(right_view(complete_tree(100)))
assert (SEEN_CHAIN, SEEN_FULL) == (100, 7)
rl = [txt(180, 26, "0 to 100 nodes", 22, LW, bold=True, cls="fade", d=t_nodes),
      txt(180, 48, "values from -100 to 100, repeats allowed", 13, MUT, cls="fade", d=t_vals)]
# a chain: each node alone on its level
CY = [92 + 21 * k for k in range(6)]
CXS = [30 + 14 * k for k in range(6)]
for k in range(5):
    rl.append(g("fade", t_chain + 0.12 * k, f'<line x1="{CXS[k]}" y1="{CY[k]}" x2="{CXS[k + 1]}" y2="{CY[k + 1]}" stroke="{MID}" stroke-width="2.5"/>'))
for k in range(6):
    rl.append(g("pop", t_chain + 0.12 * k, f'<circle cx="{CXS[k]}" cy="{CY[k]}" r="7" fill="{LW}"/>'))
    rl.append(g("fade", t_all + 0.1 * k, f'<circle cx="{CXS[k]}" cy="{CY[k]}" r="7" fill="{LIME}"/>'
                f'<line x1="158" y1="{CY[k]}" x2="{CXS[k] + 12}" y2="{CY[k]}" stroke="{LIME}" stroke-width="1.8" stroke-dasharray="4 3"/>'))
rl.append(txt(90, 74, "a chain", 15, LW, bold=True, cls="fade", d=t_chain))
rl.append(txt(90, 232, "you see 100", 17, LIME, bold=True, cls="pop", d=t_all + 0.6))
# a full tree: seven levels
TOP, BASE = 92, 204
rl.append(g("fade", t_full, f'<polygon points="262,{TOP - 6} 188,{BASE + 4} 336,{BASE + 4}" fill="{P}" stroke="{MID}" stroke-width="2"/>'))
for k in range(7):
    y = TOP + 6 + k * 17.5
    half = (y - TOP + 6) / (BASE - TOP + 10) * 72
    n_dots = min(2 ** k, 12)
    xs = [262] if n_dots == 1 else [262 - half + 2 * half * i / (n_dots - 1) for i in range(n_dots)]
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:g}" r="3.4" fill="{LW}"/>' for x in xs)
    rl.append(g("fade", t_full + 0.3 + 0.15 * k, dots))
    rl.append(g("pop", t_seven + 0.1 * k - 0.4, f'<circle cx="{xs[-1]:.1f}" cy="{y:g}" r="5" fill="{LIME}"/>'))
rl.append(txt(262, 74, "7 levels", 15, LW, bold=True, cls="fade", d=t_full))
rl.append(txt(262, 232, "you see 7", 17, LIME, bold=True, cls="pop", d=t_seven + 0.3))
rl.append(caption("The shape decides what you see.", t_seven + 0.9, y=276))
figs["Rules"] = "\n".join(rl)

# ---------- Card 5, think first: following right children is not enough ----------
C = 5
CHAIN_R = right_children_only_bug(TREE)
assert CHAIN_R == [12, 15, 20]
t_start = at(C, "Start at the top", default=2.0)
t_hop = rising([at(C, "twelve", default=4.6), at(C, "fifteen", default=5.4), at(C, "twenty", default=6.2)])
t_stop = at(C, "you stop", default=9.0)
t_nine = at(C, "But eighteen", default=10.2)
t_diff = at(C, "not the same", default=14.0)
sc = [edges()]
for v in ORDER:
    sc.append(node(v, "on"))
for k, v in enumerate(CHAIN_R):
    if k:
        sc.append(g("fade", t_hop[k] - 0.15, edge(CHAIN_R[k - 1], v, LIME, 4) + node(CHAIN_R[k - 1], "hit")))
    sc.append(g("pop", t_hop[k], node(v, "hit")))
x0, y0 = POS[TREE.val]
ring = f'<circle cx="{x0:g}" cy="{y0}" r="{R + 5}" fill="none" stroke="{LW}" stroke-width="3"/>'
hops = [(t_hop[k] - 0.3, POS[CHAIN_R[k - 1]][0] - POS[CHAIN_R[k]][0], POS[CHAIN_R[k - 1]][1] - POS[CHAIN_R[k]][1]) for k in (1, 2)]
moved = f'<circle cx="{POS[20][0]:g}" cy="{POS[20][1]}" r="{R + 5}" fill="none" stroke="{LW}" stroke-width="3"/>'
sc.append(g("fade", t_start, walk(moved, hops)))
sx, sy = POS[20]
sc.append(g("pop", t_stop, f'<line x1="{sx + 12:g}" y1="{sy + 12}" x2="{sx + 21:g}" y2="{sy + 21}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="4 3"/>'
            + txt(sx + 29, sy + 32, "✗", 20, CORAL, bold=True)))
sc.append(g("pop", t_nine, node(18, "bad", ring=CORAL) + ray(18, CORAL) + eye(LY[3], color=CORAL)))
sc.append(txt(8, 206, "right children only:", 13, MUT, anchor="start", cls="fade", d=t_start))
sc.append(txt(176, 206, "[12, 15, 20]", 16, LW, anchor="start", bold=True, cls="fade", d=t_hop[2] + 0.3, code=True))
sc.append(txt(8, 236, "you can see:", 13, MUT, anchor="start", cls="fade", d=t_nine))
sc.append(txt(176, 236, "[12, 15, 20, 18]", 16, LIME, anchor="start", bold=True, cls="fade", d=t_nine + 0.4, code=True))
sc.append(caption("The right side is not the right children.", t_diff, y=276, color=CORAL))
figs["Shortcut"] = "\n".join(sc)

# ---------- Card 6, think first: who can hide whom ----------
C = 6
t_l3 = at(C, "level three", default=1.2)
t_only = at(C, "Only twenty", default=3.4)
t_hidden = at(C, "hidden behind", default=5.2)
t_two = at(C, "level two", default=7.4)
t_no = at(C, "No, they", default=10.0)
t_what = at(C, "So what", default=12.5)
hd = [g("fade", t_l3, band(2)), edges()]
for v in ORDER:
    hd.append(node(v, "dim" if DEPTH[v] != 2 else "on"))
hd.append(g("pop", t_only, node(20, "hit")))
hd.append(g("fade", t_only, eye(LY[2]) + ray(20)))
hd.append(g("fade", t_hidden, node(11, "off") + node(19, "off")))
hd.append(g("fade", t_two, node(17, "on") + node(15, "hit") + eye(LY[1]) + ray(15)))
hd.append(txt(8, 204, "level two rays stay on level two", 14, LW, anchor="start", bold=True, cls="fade", d=t_no))
hd.append(txt(8, 228, "they never reach level three", 14, MUT, anchor="start", cls="fade", d=t_no + 0.5))
hd.append(caption("So what must you compare?", t_what, y=272))
figs["WhoHides"] = "\n".join(hd)

# ---------- Card 8, the obvious way: one walk from the top for every level ----------
C = 8
TR = rewalk_trace(TREE)
assert [(len(v), k) for _, v, k in TR] == [(1, 12), (3, 15), (6, 20), (8, 18), (8, None)]
T8 = rising([at(C, "Level one", default=1.0), at(C, "Level two", default=4.0), at(C, "Level three", default=10.0),
             at(C, "Level four", default=15.0), at(C, "fifth walk", default=18.0)])
STEP = 0.28
rw = [edges()] + [node(v, "dim") for v in ORDER]
kept_t = []
for k, (depth, visited, kept) in enumerate(TR):
    inner, seen_t, seen_v = [], [], []
    start, step = T8[k] + 0.15, STEP
    if k == 1:
        start = max(start, at(C, "passes seventeen", default=T8[k] + 1.4) - STEP)
    if k + 1 < len(TR) and T8[k + 1] - start < STEP * len(visited) + 1.0:
        start, step = T8[k], 0.1        # a short window: hurry between the nodes that matter
    t = start - step
    for i, v in enumerate(visited):
        t += step
        here = DEPTH[v] == depth
        if k == 1 and v == 15:
            t = max(t, at(C, "then fifteen", default=t))
        if here and seen_t:             # leave each "last met" value on screen long enough to read
            t = max(t, seen_t[-1] + 0.8)
        inner.append(g("pop", t, node(v, "hit" if here else "on", ring=LIME if here else None)))
        if here:
            seen_t.append(t)
            seen_v.append(v)
    body = "".join(inner)
    if seen_v:   # the "last one met" box: each new node on this level overwrites the one before
        for j, (v, tv_) in enumerate(zip(seen_v, seen_t)):
            el = g("pop", tv_, txt(126, 199, str(v), 17, LIME, bold=True, code=True))
            body += g("out", seen_t[j + 1] - 0.3, el) if j + 1 < len(seen_v) else el
    nxt = T8[k + 1] - 0.05 if k + 1 < len(TR) else None
    rw.append(g("out", nxt, body) if nxt is not None else body)
    if kept is not None:
        tk = t + step + 0.1
        if k == 1:
            tk = max(tk, at(C, "keeps the last", default=tk))
        kept_t.append(tk)
    else:
        t_none = t + step + 0.2
rising(kept_t)
assert all(kept_t[k] < T8[k + 1] for k in range(4)), (kept_t, T8)
rw.append(g("fade", T8[0], f'<rect x="106" y="178" width="40" height="28" rx="6" fill="none" stroke="{LIME}" stroke-width="1.5" stroke-dasharray="4 3"/>'
            + txt(96, 197, "last met", 13, MUT, anchor="end")))
rw.append(swap_text(352, 197, [f"walk {k + 1}" for k in range(len(TR))], T8, fs=15, fill=LW, anchor="end"))
rw += view_row(232, kept_t, d_label=T8[0])
rw.append(g("fade", t_none, txt(126, 197, "none", 13, CORAL, bold=True)))
rw.append(caption("Nothing found, so stop.", t_none + 0.5, y=286))
figs["Rewalk"] = "\n".join(rw)

# ---------- Card 9, the cost of walking again and again ----------
C = 9
VIS = {}
for _, vis, _ in TR:
    for v in vis:
        VIS[v] = VIS.get(v, 0) + 1
assert VIS == {12: 5, 17: 4, 15: 4, 11: 3, 19: 3, 20: 3, 14: 2, 18: 2} and sum(VIS.values()) == rewalk_visits(TREE) == 26
CHN = rewalk_visits(chain(100))
assert CHN == 5150
t_these = at(C, "These five", default=0.8)
t_eight = at(C, "Twelve is visited", default=4.0)
t_chain9 = at(C, "chain", default=7.0)
t_five = at(C, "more than five thousand", default=9.0)
t_rep = at(C, "repeated", default=13.0)
rc = [edges()] + [node(v, "on") for v in ORDER]
for lv, vals in enumerate(LEVELS):
    for v in vals:
        x, y = POS[v]
        rc.append(g("pop", t_these + 0.5 + 0.3 * (3 - lv), f'<circle cx="{x + 17:g}" cy="{y - 13}" r="9.5" fill="{CORAL}"/>'
                    + txt(x + 17, y - 8.6, str(VIS[v]), 13, INK, bold=True)))
rc.append(g("fade", t_eight, f'<circle cx="{POS[12][0]:g}" cy="{POS[12][1]}" r="{R + 5}" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
rc.append(txt(352, 22, "26 visits", 17, LW, anchor="end", bold=True, cls="fade", d=t_these + 1.2))
rc.append(txt(352, 42, "8 nodes", 13, MUT, anchor="end", cls="fade", d=t_these + 1.2))
rc.append(g("up", t_chain9, f'<rect x="8" y="184" width="344" height="78" rx="12" fill="{P}"/>'
            + txt(20, 204, "a chain of 100 nodes", 13, MUT, anchor="start")
            + "".join(f'<circle cx="{26 + 17 * k}" cy="228" r="6" fill="{LW}"/>' for k in range(8))
            + "".join(f'<line x1="{32 + 17 * k}" y1="228" x2="{37 + 17 * k}" y2="228" stroke="{MUT}" stroke-width="2"/>' for k in range(7))
            + "".join(f'<circle cx="{162 + 7 * k}" cy="228" r="2" fill="{MUT}"/>' for k in range(3))))
rc.append(g("pop", t_five, txt(340, 236, f"{CHN:,}", 26, CORAL, anchor="end", bold=True, code=True) + txt(340, 255, "visits", 13, MUT, anchor="end")))
rc.append(caption("Almost all of it is repeated.", t_rep, y=287, color=CORAL))
figs["RewalkCost"] = "\n".join(rc)

# ---------- Card 10, the key idea: one level at a time, keep the last one out ----------
C = 10
t_pat = at(C, "tree breadth", default=0.8)
t_hold = at(C, "Hold one level", default=5.0)
t_last = at(C, "last node", default=8.0)
t_right = at(C, "rightmost", default=10.5)
t_kids = at(C, "Its children", default=12.0)
t_nowalk = at(C, "no walk", default=14.5)
AW, CH, AY, BY = 52, 36, 82, 176
AX = [128, 188]
BX = [98, 158, 218]
ki = [g("up", t_pat, f'<rect x="36" y="8" width="288" height="30" rx="15" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
        + txt(180, 28, "tree breadth-first search, part 8", 14, LIME, bold=True))]
ki.append(g("fade", t_hold, txt(AX[0] - 12, AY + 23, "queue", 13, MUT, anchor="end")
            + txt((AX[0] + AX[1] + AW) / 2, AY - 14, "level two", 14, LW, bold=True)))
for x, v in zip(AX, [17, 15]):
    ki.append(g("pop", t_hold + 0.25 * AX.index(x), cell(x, AY, AW, CH, v, "on", 17)))
ki.append(g("pop", t_last, cell(AX[1], AY, AW, CH, 15, "hit", 17) + txt(AX[1] + AW + 8, AY + 16, "last out", 13, LIME, anchor="start", bold=True)))
ki.append(g("fade", t_right, eye(AY + 30, x=AX[1] + AW + 36, color=LIME)))
for j, (a, b) in enumerate([(0, 0), (0, 1), (1, 2)]):
    ki.append(g("fade", t_kids + 0.2 * j, f'<line x1="{AX[a] + AW / 2:g}" y1="{AY + CH + 2}" x2="{BX[b] + AW / 2:g}" y2="{BY - 2}" stroke="{MUT}" stroke-width="2"/>'))
for j, (x, v) in enumerate(zip(BX, [11, 19, 20])):
    ki.append(g("pop", t_kids + 0.2 * j + 0.15, cell(x, BY, AW, CH, v, "on", 17)))
ki.append(g("fade", t_kids + 0.6, txt((BX[0] + BX[2] + AW) / 2, BY + CH + 22, "level three", 14, LW, bold=True)))
ki.append(g("pop", t_kids + 1.0, cell(BX[2], BY, AW, CH, 20, "hit", 17) + txt(BX[2] + AW + 8, BY + 23, "last out", 13, LIME, anchor="start", bold=True)))
ki.append(g("fade", t_nowalk, txt(180, 272, "no walk from the top again", 15, LIME, bold=True)))
figs["KeyIdea"] = "\n".join(ki)

# ---------- shared pieces for the queue walks ----------
EV = bfs_trace(TREE)


def idx(kind, val=None, nth=0):
    hits = [k for k, e in enumerate(EV) if e[0] == kind and (val is None or e[1] == val)]
    return hits[nth]


TX0, TS, TW, TY, TH = 56, 33, 29, 184, 30
QUEUE_ORDER = [e[1] for e in EV if e[0] == "take"]
assert QUEUE_ORDER == ORDER


def slot_x(i):
    return TX0 + i * TS


def scene(times, until=None, pre=(), end_t=None):
    """times: bfs_trace event index -> time, plus "root" for the first node joining the queue.
    Events with an index in pre are shown already done. until: last event index drawn."""
    until = len(EV) - 1 if until is None else until
    t_add, t_take, t_see, levels = {}, {}, {}, []
    lvl = -1
    for k, e in enumerate(EV[:until + 1]):
        t = None if k in pre else times[k]
        if e[0] == "level":
            lvl += 1
            levels.append((t, lvl, e[1]))
        elif e[0] == "take":
            t_take[e[1]] = t
        elif e[0] == "see":
            t_see[e[1]] = t
        else:
            t_add[e[1]] = t
    t_add[TREE.val] = None if 0 in pre else times["root"]
    parts = []
    for j, (t, lv, _) in enumerate(levels):        # a band lights at its level's start and goes out at the next one
        nxt = levels[j + 1][0] if j + 1 < len(levels) else None
        if t is None and nxt is None and j + 1 < len(levels):
            continue
        el = band(lv) if t is None else g("fade", t, band(lv))
        if nxt is not None:
            el = g("out", nxt - 0.05, el)
        parts.append(el)
    parts.append(edges())
    for v in ORDER:
        parts.append(node(v, "dim"))
        if v in t_add:                             # waiting in the queue: bright
            ta = t_add[v]
            parts.append(node(v, "on") if ta is None else g("fade", ta, node(v, "on")))
        if v in t_take:                            # taken: muted, unless it is the one seen
            tt = t_take[v]
            parts.append(node(v, "off") if tt is None else g("fade", tt, node(v, "off")))
        if v in t_see:
            ts = t_see[v]
            body = node(v, "hit") + ray(v) + eye(LY[DEPTH[v]])
            parts.append(body if ts is None else g("fade", ts, body))
    slots = "".join(f'<rect x="{slot_x(i)}" y="{TY}" width="{TW}" height="{TH}" rx="6" fill="none" stroke="{MID}" stroke-width="1.5"/>' for i in range(8))
    parts.append(slots + txt(8, TY + 20, "queue", 13, MUT, anchor="start"))
    for i, v in enumerate(ORDER):
        if v not in t_add:
            continue
        el = cell(slot_x(i), TY, TW, TH, v, "on", 14)
        ta = t_add[v]
        el = el if ta is None else g("pop", ta, el)
        if v in t_take:
            tt = t_take[v]
            if tt is None:
                continue                           # left before this card
            el = g("out", tt, el)
        parts.append(el)
    takes = [t_take[v] for v in ORDER if v in t_take]
    done0 = sum(1 for t in takes if t is None)
    live = [t for t in takes if t is not None]
    fx = slot_x(done0 + len(live)) + TW / 2
    tri = f'<path d="M{fx:g} {TY + TH + 4} l-7 10 h14 z" fill="{LW}"/>'
    ptr_el = walk(tri, [(t + 0.15, -TS, 0) for t in live])
    parts.append(g("out", end_t, ptr_el) if end_t else ptr_el)
    shown = [x for x in levels if x[0] is not None]
    head = swap_text(352, TY - 6, [f"round {lv + 1}: take {s}" for _, lv, s in shown], [t for t, _, _ in shown], fs=13, fill=LIME, anchor="end")
    parts.append(g("out", end_t, head) if end_t else head)
    # the view row
    parts.append(txt(78, 263, "view", 13, MUT, anchor="end"))
    for i, v in enumerate(VIEW):
        x = 88 + i * (VW + VG)
        parts.append(f'<rect x="{x}" y="242" width="{VW}" height="30" rx="6" fill="none" stroke="{MID}" stroke-width="1.5"/>')
        if v in t_see:
            ts = t_see[v]
            el = cell(x, 242, VW, 30, v, "hit", 15)
            parts.append(el if ts is None else g("pop", ts + 0.1, el))
    return parts


# ---------- Cards 12 and 13, the walk ----------
C = 12
t12 = {"root": at(C, "twelve", 1, default=1.0),
       idx("level", nth=0): at(C, "Round one", default=2.6),
       idx("take", 12): at(C, "takes one", 2, default=3.6),
       idx("see", 12): at(C, "keep twelve", default=5.4),
       idx("add", 17): at(C, "add seventeen", default=6.6),
       idx("add", 15): at(C, "and fifteen", default=7.4),
       idx("level", nth=1): at(C, "Round two", default=8.8),
       idx("take", 17): at(C, "Seventeen adds", default=10.2),
       idx("add", 11): at(C, "eleven", default=11.0),
       idx("add", 19): at(C, "and nineteen", default=11.8),
       idx("take", 15): at(C, "Fifteen is", default=13.0),
       idx("see", 15): at(C, "keep it", default=14.6),
       idx("add", 20): at(C, "twenty", default=16.4)}
rising([t12["root"]] + [t12[k] for k in range(len(EV)) if k in t12])
w1 = scene(t12, until=idx("add", 20))
w1.append(caption("Level two gave fifteen.", t12[idx("add", 20)] + 0.8, y=294))
figs["WalkOne"] = "\n".join(w1)

C = 13
pre13 = set(range(idx("add", 20) + 1))
t13 = {idx("level", nth=2): at(C, "Round three", default=0.8),
       idx("take", 11): at(C, "Eleven adds", default=3.0),
       idx("take", 19): at(C, "Nineteen adds", default=4.8),
       idx("add", 14): at(C, "adds fourteen", default=5.6),
       idx("add", 18): at(C, "and eighteen", default=6.4),
       idx("take", 20): at(C, "Twenty is", default=8.0),
       idx("see", 20): at(C, "keep it", default=9.4),
       idx("level", nth=3): at(C, "Round four", default=10.8),
       idx("take", 14): at(C, "takes fourteen", default=12.0),
       idx("take", 18): at(C, "then eighteen", default=13.0),
       idx("see", 18): at(C, "keep it", 2, default=15.0)}
rising([t13[k] for k in range(len(EV)) if k in t13])
t_empty13 = at(C, "queue is empty", default=16.6)
w2 = scene(t13, pre=pre13, end_t=t_empty13)
w2.append(caption("Queue empty: the view is complete.", t_empty13 + 0.4, y=294))
figs["WalkTwo"] = "\n".join(w2)

# ---------- Card 11, why it works: the queue keeps left to right ----------
C = 11
t_sit = at(C, "Say level two", default=0.8)
t_3 = at(C, "Seventeen leaves", default=4.0)
t_3kids = at(C, "eleven and nineteen", default=5.6)
t_15 = at(C, "Then fifteen", 2, default=7.6)
t_20 = at(C, "twenty", default=8.8)
t_wait = at(C, "Level three waits", default=10.4)
t_lr = at(C, "left to right", 2, default=13.0)
t_see11 = at(C, "last one out", default=14.6)
wi = [g("fade", t_wait, band(2)), edges()]
wi += [node(v, "dim") for v in ORDER]
for v in (17, 15):
    wi.append(g("pop", t_sit, node(v, "on")))
wi.append(g("fade", t_3, node(17, "off")))
wi.append(g("fade", t_3kids, edges(LIME, only={11, 19}) + node(17, "off")))
for j, v in enumerate((11, 19)):
    wi.append(g("pop", t_3kids + 0.3 * j, node(v, "on")))
wi.append(g("fade", t_15, node(15, "off")))
wi.append(g("fade", t_20, edges(LIME, only={20}) + node(15, "off")))
wi.append(g("pop", t_20 + 0.1, node(20, "on")))
wi.append(g("fade", t_see11, node(20, "hit") + ray(20) + eye(LY[2])))
# the queue underneath: slots 3, 15, 6, 1, 20
QX = [44 + 56 * i for i in range(5)]
wi.append(g("fade", t_sit, "".join(f'<rect x="{x}" y="200" width="46" height="34" rx="6" fill="none" stroke="{MID}" stroke-width="1.5"/>' for x in QX)
            + txt(QX[0], 192, "front", 13, MUT, anchor="start") + txt(QX[4] + 46, 192, "back", 13, MUT, anchor="end")))
for i, (v, ta, tt) in enumerate([(17, t_sit, t_3), (15, t_sit, t_15), (11, t_3kids, None), (19, t_3kids + 0.3, None), (20, t_20, None)]):
    el = g("pop", ta, cell(QX[i], 200, 46, 34, v, "on", 16))
    wi.append(g("out", tt, el) if tt else el)
wi.append(g("fade", t_lr, f'<path d="M{QX[2]} 246 H{QX[4] + 46} m-8 -5 l8 5 l-8 5" fill="none" stroke="{LIME}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
            + txt((QX[2] + QX[4] + 46) / 2, 266, "left to right", 14, LIME, bold=True)))
wi.append(g("pop", t_see11, cell(QX[4], 200, 46, 34, 20, "hit", 16)))
wi.append(caption("The last one out is the one you see.", t_see11 + 0.5, y=292))
figs["InOrder"] = "\n".join(wi)

# ---------- Card 14, the code ----------
C = 14
t_size = at(C, "counted once", default=1.0)
t_idx = at(C, "index runs", default=4.5)
t_lastp = at(C, "last place", default=7.5)
t_leftr = at(C, "Left is added", default=10.5)
t_emp = at(C, "An empty tree", default=15.0)
figs["Code"] = code_window(solution.right_view, groups=[
    (["size = len(queue)"], t_size, t_idx - 0.1),
    (["for i in range(size):"], t_idx, t_lastp - 0.1),
    (["if i == size - 1:", "view.append(node.val)"], t_lastp, t_leftr - 0.1),
    (["for child in node.left, node.right:"], t_leftr, t_emp - 0.1),
    (["queue = deque([root] if root else [])"], t_emp, None),
])

# ---------- Card 15, watch out: the live queue length ----------
C = 15
LT = live_size_trace(TREE)
BUG = right_view_live_size_bug(TREE)
assert BUG == [17, 15, 14]
t_chg = at(C, "keeps changing", default=2.0)
t_cmp = at(C, "If you compare", default=7.0)
t_ans15 = at(C, "seventeen, fifteen, fourteen", default=11.0)
t_fix = at(C, "saved size", default=14.0)
wo = [g("fade", 0.2, f'<rect x="8" y="6" width="344" height="68" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')]
wo.append(txt(22, 32, "✗ if i == len(queue) - 1:", 13, CORAL, anchor="start", bold=True, cls="fade", d=t_chg, code=True))
wo.append(txt(22, 60, "✓ if i == size - 1:", 13, LIME, anchor="start", bold=True, cls="fade", d=t_fix, code=True))
CW = 33
X0 = 84
for k, label in enumerate(("node", "i", "len - 1")):
    wo.append(txt(X0 - 8, [104, 136, 168][k], label, 13, MUT, anchor="end", cls="fade", d=t_cmp - 0.3))
for n, (i, qlen, v, picked) in enumerate(LT):
    d = t_cmp + 0.4 * n
    x = X0 + n * CW
    body = cell(x, 86, CW - 4, 26, v, "bad" if picked else "off", 13)
    body += txt(x + (CW - 4) / 2, 136, str(i), 14, LW, bold=True, code=True)
    body += txt(x + (CW - 4) / 2, 168, str(qlen - 1), 14, CORAL if picked else LW, bold=True, code=True)
    if picked:
        body += f'<rect x="{x - 1}" y="120" width="{CW - 2}" height="56" rx="6" fill="none" stroke="{CORAL}" stroke-width="2"/>'
    wo.append(g("fade", d, body))
assert t_cmp + 0.4 * len(LT) < t_ans15 + 1.5


def result_row(y, label, vals, good, d):
    col = LIME if good else CORAL
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="40" rx="10" fill="{P}" stroke="{col}" stroke-width="1.5"/>'
            + txt(20, y + 25, label, 13, MUT, anchor="start")
            + txt(318, y + 26, str(vals), 16, col, anchor="end", bold=True, code=True)
            + txt(336, y + 27, "✓" if good else "✗", 17, col, bold=True) + '</g>')


wo.append(result_row(192, "current length", BUG, False, t_ans15))
wo.append(result_row(240, "saved size", VIEW, True, t_fix + 0.3))
figs["LiveSize"] = "\n".join(wo)

# ---------- Card 16, a second way: go right first ----------
C = 16
DF = depth_first_trace(TREE)
t_deep = at(C, "depth first", default=2.0)
t_rf = at(C, "right child before", default=4.0)
t_carry = at(C, "level number", default=6.5)
t_first = at(C, "first node you reach", default=9.5)
t_only = at(C, "only when", default=13.0)
rf = [g("fade", t_first, band(2, w=300)), edges(), *[node(v, "on") for v in ORDER]]
rf.append(g("fade", t_rf, edges(LIME, only={15, 20}) + node(12, "on") + node(15, "on") + node(20, "on")))
for lv in range(4):
    rf.append(txt(EYE_X, LY[lv] + 5, f"d = {lv}", 13, MUT, cls="fade", d=t_carry + 0.2 * lv, code=True))
for v, num, ex in [(20, 1, 1), (19, 2, 1), (11, 3, -1)]:
    x, y = POS[v]
    fill, ink = (LIME, G) if num == 1 else (CORAL, INK)
    rf.append(g("pop", t_first + 0.5 * (num - 1), f'<circle cx="{x + 18 * ex:g}" cy="{y + 17}" r="9.5" fill="{fill}"/>' + txt(x + 18 * ex, y + 21.6, str(num), 13, ink, bold=True)))
rf.append(g("pop", t_first, node(20, "hit")))
rf.append(g("fade", t_only, node(19, "off") + node(11, "off")))
rf.append(txt(180, 204, "right first meets a level right to left", 14, LW, bold=True, cls="fade", d=t_first + 1.2))
rf.append(g("up", t_only, f'<rect x="40" y="224" width="280" height="54" rx="12" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
            + txt(180, 246, "new level? keep the node", 15, LIME, bold=True)
            + txt(180, 267, "seen level? skip it", 13, MUT)))
figs["RightFirst"] = "\n".join(rf)

# ---------- Card 17, the depth-first walk ----------
C = 17
assert [v for v, _, _ in DF] == [12, 15, 20, 17, 19, 18, 14, 11]
tv = rising([at(C, "Twelve is", default=0.6), at(C, "fifteen", default=4.0), at(C, "twenty", default=4.8),
             at(C, "left to seventeen", default=7.0), at(C, "Then nineteen", default=10.0), at(C, "Then eighteen", default=12.0),
             at(C, "Fourteen and", default=15.0), at(C, "add nothing", default=15.8)])
dw = [edges()] + [node(v, "dim") for v in ORDER]
kept_t = []
for k, (v, depth, kept) in enumerate(DF):
    dw.append(g("pop", tv[k], node(v, "hit" if kept else "off")))
    if kept:
        kept_t.append(tv[k] + 0.25)
        dw.append(g("fade", tv[k] + 0.2, ray(v) + eye(LY[depth])))
hops = [(tv[k] - 0.3, POS[DF[k - 1][0]][0] - POS[DF[k][0]][0], POS[DF[k - 1][0]][1] - POS[DF[k][0]][1]) for k in range(1, len(DF))]
lx, ly = POS[DF[-1][0]]
ring = f'<circle cx="{lx:g}" cy="{ly}" r="{R + 5}" fill="none" stroke="{LW}" stroke-width="3"/>'
dw.append(g("out", tv[-1] + 0.9, g("fade", tv[0], walk(ring, hops))))
notes = [f"d = {d}, len(view) = {n}: " + ("new, keep" if kept else "taken, skip")
         for (v, d, kept), n in zip(DF, [sum(x[2] for x in DF[:k]) for k in range(len(DF))])]
assert all((int(s.split("d = ")[1][0]) == int(s.split("len(view) = ")[1][0])) == ("keep" in s) for s in notes)
for k, ((v, d, kept), s) in enumerate(zip(DF, notes)):
    el = txt(180, 200, s, 13, LIME if kept else MUT, bold=True, cls="fade", d=tv[k], code=True)
    dw.append(g("out", tv[k + 1] - 0.32, el) if k + 1 < len(DF) else el)
dw += view_row(232, kept_t, label="view", d_label=0.3)
dw.append(caption("One visit each, and the same view.", tv[-1] + 1.2, y=288))
figs["DepthWalk"] = "\n".join(dw)

# ---------- Card 18, the depth-first code ----------
C = 18
t_holds = at(C, "one value for each", default=1.0)
t_eq = at(C, "depth equals", default=5.0)
t_add18 = at(C, "Add the node", default=8.5)
t_right18 = at(C, "visit the right child first", default=10.0)
t_swap = at(C, "Swap", default=12.5)
figs["CodeDepth"] = code_window(solution.right_view_depth_first, groups=[
    (["view = []"], t_holds, t_eq - 0.1),
    (["if depth == len(view):"], t_eq, t_add18 - 0.1),
    (["view.append(node.val)"], t_add18, t_right18 - 0.1),
    (["visit(node.right, depth + 1)"], t_right18, t_swap - 0.1),
    (["visit(node.right, depth + 1)", "visit(node.left, depth + 1)"], t_swap, None),
])

# ---------- Card 19, the cost: bars to scale, then memory ----------
C = 19
t_walks = at(C, "repeated walks", default=1.5)
t_fast = at(C, "Both faster", default=5.0)
t_mem = at(C, "differ in memory", default=8.0)
t_chainm = at(C, "On a chain, the queue", default=10.0)
t_stack = at(C, "stacks a hundred", default=13.0)
t_full = at(C, "levels filled", default=15.0)
t_fifty = at(C, "fifty", default=17.0)
t_sevm = at(C, "seven deep", default=19.0)
Q1, D1 = most_waiting(chain(100)), deepest_calls(chain(100))
Q2, D2 = most_waiting(complete_tree(100)), deepest_calls(complete_tree(100))
assert (Q1, D1, Q2, D2) == (1, 100, 50, 7)
FULLW = 250
co = [txt(8, 18, "visits, chain of 100 nodes", 14, LW, anchor="start", bold=True, cls="fade", d=0.2)]


def bar(y, value, col, label, d):
    w = FULLW * value / CHN
    return (txt(8, y - 5, label, 13, MUT, anchor="start", cls="fade", d=d)
            + g("grow", d, f'<rect x="8" y="{y}" width="{w:.1f}" height="18" rx="{min(6, w / 2):.1f}" fill="{col}"/>')
            + txt(8 + w + 8, y + 14, f"{value:,}", 15, LW, anchor="start", bold=True, cls="fade", d=d + 0.6, code=True))


co.append(bar(42, CHN, CORAL, "walk from the top for every level", t_walks))
co.append(bar(82, 100, LIME, "queue loop", t_fast))
co.append(bar(122, 100, LIME, "right child first", t_fast + 0.4))
co.append(g("fade", t_mem, f'<line x1="8" y1="156" x2="352" y2="156" stroke="{MID}" stroke-width="2"/>'
            + txt(8, 176, "memory at most", 14, LW, anchor="start", bold=True)
            + txt(196, 176, "queue", 13, MUT) + txt(294, 176, "call stack", 13, MUT)))


def mem_row(y, label, q, dq, s, ds):
    return (g("fade", min(dq, ds) - 0.2, f'<rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>' + txt(20, y + 26, label, 13, MUT, anchor="start"))
            + g("pop", dq, txt(196, y + 28, str(q), 20, LIME if q < s else CORAL, bold=True, code=True))
            + g("pop", ds, txt(294, y + 28, str(s), 20, LIME if s < q else CORAL, bold=True, code=True)))


co.append(mem_row(188, "a chain", Q1, t_chainm + 0.8, D1, t_stack))
co.append(mem_row(238, "levels filled", Q2, t_fifty, D2, t_sevm))
figs["Cost"] = "\n".join(co)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
