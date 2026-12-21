"""Generate the lc-kth-smallest-element-in-a-bst short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-kth-smallest-element-in-a-bst/figures.py src/components/shorts/figures/lc-kth-smallest-element-in-a-bst
Walk timings come from the narration's word timings (public/shorts/lc-kth-smallest-element-in-a-bst/audio/manifest.json).
Traces and code come from the tested module solution.py.
"""
import json, os, re, sys
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import build, as_paths, sizes_by_path, trace_sort, trace_in_order, trace_stop, trace_by_size  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-kth-smallest-element-in-a-bst", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []
WARN = []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def _card(title):
    for c in MAN:
        if c["text"].startswith(title):
            toks = [norm(w) for w in c["text"].split()]
            if len(toks) == len(c["words"]):
                return c, toks
    return None, None


def at(title, phrase, n=1, default=None, end=False):
    """Start (or end) time of the n-th spoken occurrence of a phrase on the card whose narration starts with title."""
    c, toks = _card(title)
    if c:
        p = [norm(w) for w in phrase.split()]
        hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
        if len(hits) >= n:
            i = hits[n - 1]
            return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]
    if default is None:
        raise KeyError((title, phrase, n))
    if MAN:
        WARN.append((title, phrase, n))
    return default


def seq(title, phrase, default=1.0, gap=0.6, n=1):
    """Start time of every word of a phrase (the n-th occurrence), for spoken lists of numbers."""
    c, toks = _card(title)
    p = [norm(w) for w in phrase.split()]
    if c:
        hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
        if len(hits) >= n:
            i = hits[n - 1]
            return [c["words"][i + j][0] for j in range(len(p))]
    if MAN:
        WARN.append((title, phrase, n))
    return [default + gap * j for j in range(len(p))]


def speech_end(title, default=14.0):
    c, _ = _card(title)
    return c["words"][-1][1] if c else default


def increasing(ts, gap=0.25):
    out = []
    for t in ts:
        out.append(max(t, out[-1] + gap) if out else t)
    return out


# ---------- helpers (from the two-pointers, tree-dfs and lc-validate-binary-search-tree templates) ----------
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


def rect_ring(x, y, w, h, color=LIME, sw=3, dash=False, rx=7):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{sw}"{da}/>'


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


# ---------- the tree: 20 on top; 10 and 30 below; 5, 15 and 40; and 2 under the 5 ----------
Geo = namedtuple("Geo", "cx y0 dy dxs r fs")
TREE = {"": 20, "L": 10, "R": 30, "LL": 5, "LR": 15, "RR": 40, "LLL": 2}
SPEC = [20, 10, 30, 5, 15, None, 40, 2]
SIZES = {"": 7, "L": 4, "R": 2, "LL": 2, "LR": 1, "RR": 1, "LLL": 1}
assert as_paths(build(SPEC)) == TREE and sizes_by_path(build(SPEC)) == SIZES
IN_ORDER = ["LLL", "LL", "L", "LR", "", "R", "RR"]          # paths, smallest number first
SORTED = [TREE[p] for p in IN_ORDER]
assert SORTED == sorted(TREE.values()) == trace_in_order(build(SPEC))
PRE_ORDER = ["", "L", "LL", "LLL", "LR", "R", "RR"]
assert [TREE[p] for p in PRE_ORDER] == trace_sort(build(SPEC), 3)[0]
WORD = {2: "two", 5: "five", 10: "ten", 15: "fifteen", 20: "twenty", 30: "thirty", 40: "forty"}
NODE_STYLE = {"on": (LW, G), "path": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK), "panel": (P, LW)}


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


def box_around(paths, geo, color, pad=26, dash=True):
    pts = [pos(p, geo) for p in paths]
    x0, x1 = min(p[0] for p in pts) - pad, max(p[0] for p in pts) + pad
    y0, y1 = min(p[1] for p in pts) - pad, max(p[1] for p in pts) + pad
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x0:g}" y="{y0:g}" width="{x1 - x0:g}" height="{y1 - y0:g}" rx="18" fill="none" stroke="{color}" stroke-width="2.5"{da}/>'


def subtree(path, tree=TREE):
    return [p for p in tree if p.startswith(path)]


def badge(x, y, s, d, fill=LIME, ink=G, cls="pop", w=None):
    w = w or (16 + 8 * len(str(s)))
    return cls_g(f'<rect x="{x - w / 2:g}" y="{y - 10:g}" width="{w:g}" height="20" rx="10" fill="{fill}"/>'
                 f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{ink}">{s}</text>', cls, d)


def cell(x, y, v, col=LW, ink=G, cw=40, ch=28, fs=14):
    return (f'<rect x="{x + 1:g}" y="{y:g}" width="{cw - 2:g}" height="{ch:g}" rx="6" fill="{col}"/>'
            f'<text x="{x + cw / 2:g}" y="{y + ch / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')


figs = {}
GA = Geo(190, 28, 48, (84, 44, 24), 16, 15)          # the standard tree: y 28, 76, 124, 172

# =====================================================================================
# Cover: an example tree, k = 3, and the answer
# =====================================================================================
figs["Cover"] = "\n".join([
    cls_g(draw_tree(TREE, GA, states={"L": "path"}), "up", 0.2),
    cls_g(ring(*pos("L", GA), LIME, 23), "pop", 1.0),
    cls_g(f'<rect x="24" y="214" width="120" height="44" rx="22" fill="{P}" stroke="{MID}" stroke-width="2"/>'
          f'<text x="84" y="243" text-anchor="middle" font-size="22" font-weight="600" fill="{LW}" class="h">k = 3</text>', "pop", 0.8),
    cls_g(f'<path d="M152 236 H194" stroke="{LW}" stroke-width="3" fill="none"/><path d="M186 229 L194 236 L186 243" stroke="{LW}" stroke-width="3" fill="none"/>', "fade", 1.2),
    cls_g(f'<rect x="204" y="214" width="132" height="44" rx="22" fill="{LIME}"/>'
          f'<text x="270" y="243" text-anchor="middle" font-size="22" font-weight="600" fill="{G}" class="h">answer 10</text>', "pop", 1.5),
    caption("The third smallest.", 2.1, y=284),
])

# =====================================================================================
# The problem
# =====================================================================================
T = "Find the third smallest number."
geo = Geo(190, 28, 46, (84, 44, 24), 16, 15)
pr_small = at(T, "smaller numbers on the left", 1, 2.5)
pr_big = at(T, "bigger ones", 1, 5.0)
pr_k = at(T, "Here k is three", 1, 11.5)
pr_two = at(T, "Two is the smallest", 1, 14.0)
pr_five = at(T, "Five is next", 1, 16.0)
pr_ten = at(T, "Ten is third", 1, 17.5)
badges = [("LLL", 1, pr_two + 0.9), ("LL", 2, pr_five + 0.7), ("L", 3, pr_ten + 0.6)]
prob = [cls_g(draw_tree(TREE, geo), "up", 0.2),
        cls_g(bold(142, 36, "smaller", 13, LIME, anchor="end"), "fade", pr_small),
        cls_g(bold(238, 36, "bigger", 13, LW, anchor="start"), "fade", pr_big)]
for p, n, t in badges:
    prob.append(cls_g(node_svg(TREE, p, geo, "path"), "fade", t))
    x, y = pos(p, geo)
    prob.append(badge(x + 17, y - 17, n, t + 0.1, ink=G, fill=LIME, w=22))
prob.append(cls_g(ring(*pos("L", geo), LIME, 23), "pop", pr_ten + 0.6))
prob.append(panel(y=214, h=70, d=0.3))
prob.append(swap_text(180, 256, ["smaller on the left, bigger on the right", "k = 3: the third smallest", "the 3rd smallest is 10"],
                      [0.4, pr_k, pr_ten + 0.6], fs=17, fills=[MUT, LW, LIME]))
figs["TheProblem"] = "\n".join(prob)

# =====================================================================================
# The rules
# =====================================================================================
RT = "Up to ten thousand nodes, and k always fits."
rd = [at(RT, "up to ten thousand nodes", 1, 1.5) - 0.2, at(RT, "Each holds", 1, 5.0) - 0.2, at(RT, "at least one", 1, 8.5) - 0.3, at(RT, "one long line", 1, 15.0) - 0.8]
rules = []
rows = [("size", "1 to 10,000 nodes", LW), ("each number", "0 to 10,000", LW), ("k", "1 up to the number of nodes", LW), ("shape", "can be one long line", LW)]
for k_, (lab, val, col) in enumerate(rows):
    y = 8 + k_ * 72
    d = rd[k_]
    rules.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="64" rx="12" fill="{P}"/></g>')
    rules.append(txt(20, y + 24, lab, 13, MUT, anchor="start", cls="fade", d=d + 0.1))
    rules.append(bold(20, y + 50, val, 17, col, anchor="start", cls="fade", d=d + 0.2))
rules.append(cls_g(f'<circle cx="326" cy="24" r="7" fill="{LW}"/><circle cx="310" cy="44" r="7" fill="{LW}"/><circle cx="342" cy="44" r="7" fill="{LW}"/>'
                   f'<path d="M326 31 L310 38 M326 31 L342 38" stroke="{MUT}" stroke-width="2" fill="none"/>', "pop", rd[0] + 0.4))
rules.append(cls_g(f'<text x="326" y="{80 + 28}" text-anchor="middle" font-size="22" font-weight="600" fill="{LW}">0+</text>'
                   f'<text x="326" y="{80 + 46}" text-anchor="middle" font-size="13" fill="{MUT}">no negatives</text>', "pop", rd[1] + 0.4))
rules.append(cls_g(f'<circle cx="328" cy="{152 + 32}" r="14" fill="{LIME}"/><path d="M321 {152 + 32} L326 {152 + 38} L336 {152 + 26}" stroke="{G}" stroke-width="3" fill="none"/>', "pop", rd[2] + 0.5))
chain_pts = [(262 + 20 * i, 224 + (18 if i % 2 == 0 else 46)) for i in range(5)]
ch = "".join(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{MUT}" stroke-width="2"/>' for a, b in zip(chain_pts, chain_pts[1:]))
ch += "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="{LW}"/>' for x, y in chain_pts)
rules.append(cls_g(ch, "pop", rd[3] + 0.4))
figs["TheRules"] = "\n".join(rules)

# =====================================================================================
# Think first 1: where does the smallest number sit?
# =====================================================================================
T = "Where does the smallest number sit?"
th_top = at(T, "Start at the top", 1, 1.0)
th_left = at(T, "keep going left", 1, 5.0)
th_small = at(T, "That is the smallest", 1, 8.0)
th_next = at(T, "next smallest", 1, 10.5)
gp = Geo(190, 28, 46, (84, 44, 24), 16, 15)
pth = ["", "L", "LL", "LLL"]
pts = [pos(p, gp) for p in pth]
hops = [th_left, th_left + 0.7, th_left + 1.4]
think = [cls_g(draw_tree(TREE, gp), "up", 0.2),
         cls_g(ring(*pts[0], LW, 23, 3), "pop", th_top)]
think.append(life(walk(ring(*pts[-1], LW, 23, 3), pts, hops), th_top + 0.3, th_small + 0.1, "fade"))
for k_ in range(1, 4):
    think.append(cls_g(edge_line(pts[k_ - 1], pts[k_], LIME, 4, "draw", hops[k_ - 1]), "fade", 0))
think.append(cls_g(node_svg(TREE, "LLL", gp, "path"), "fade", th_small))
think.append(cls_g(ring(*pts[-1], LIME, 23), "pop", th_small))
think.append(cls_g(bold(pts[-1][0] + 2, pts[-1][1] + 36, "smallest", 14, LIME), "pop", th_small + 0.2))
think.append(cls_g(f'<circle cx="150" cy="{pts[-1][1]}" r="17" fill="none" stroke="{LW}" stroke-width="2.5" stroke-dasharray="4 4"/>'
                   f'<text x="150" y="{pts[-1][1] + 8}" text-anchor="middle" font-size="22" font-weight="600" fill="{LW}">?</text>', "pop", th_next))
think.append(panel(y=222, h=62, d=0.3))
think.append(swap_text(180, 260, ["from the top, go left each time", "no left child: that is the smallest", "which number is next?"],
                       [0.4, th_small, th_next], fs=16, fills=[MUT, LIME, LW]))
figs["ThinkSmallest"] = "\n".join(think)

# =====================================================================================
# Think first 2: how many numbers come before the top?
# =====================================================================================
T = "How many numbers come before the top?"
tr_top = at(T, "Look at the top node", 1, 1.0)
tr_left = at(T, "Everything on its left", 1, 3.5)
tr_many = at(T, "how many numbers", 1, 8.0)
tr_rank = at(T, "where does twenty rank", 1, 11.5)
LEFT = ["LLL", "LL", "L", "LR"]
think2 = [cls_g(draw_tree(TREE, gp), "up", 0.2), cls_g(ring(*pos("", gp), LW, 23, 3), "pop", tr_top),
          cls_g(box_around(subtree("L"), gp, LIME, pad=24), "pop", tr_left),
          cls_g(bold(60, 222, "all smaller", 14, LIME), "fade", tr_left + 0.3)]
for k_, p in enumerate(LEFT):
    t = tr_many + 0.35 * k_
    x, y = pos(p, gp)
    think2.append(cls_g(node_svg(TREE, p, gp, "path"), "fade", t))
    think2.append(badge(x + 17, y - 17, k_ + 1, t + 0.05, w=22))
think2.append(cls_g(f'<circle cx="{pos("", gp)[0] + 38}" cy="{pos("", gp)[1] + 2}" r="15" fill="none" stroke="{LW}" stroke-width="2.5" stroke-dasharray="4 4"/>'
                    f'<text x="{pos("", gp)[0] + 38}" y="{pos("", gp)[1] + 10}" text-anchor="middle" font-size="22" font-weight="600" fill="{LW}">?</text>', "pop", tr_rank))
think2.append(panel(y=236, h=50, d=0.3))
think2.append(swap_text(180, 268, ["everything on the left is smaller", "count the numbers before 20", "so where does 20 rank?"],
                        [0.4, tr_many, tr_rank], fs=16, fills=[MUT, LIME, LW]))
figs["ThinkRank"] = "\n".join(think2)

# =====================================================================================
# The obvious way, part one: write them all down, sort, count
# =====================================================================================
T = "Write them all down, sort, and count."
order, srt, ans = trace_sort(build(SPEC), 3)
assert srt == SORTED and ans == 10
gs = Geo(190, 24, 40, (84, 44, 24), 14, 14)
vt = seq(T, "That goes twenty ten five two fifteen thirty forty", 4.0, 0.6)[-7:]
st = seq(T, "It becomes two five ten fifteen twenty thirty forty", 12.0, 0.5)[-7:]
s_sort = at(T, "Then sort the list", 1, 11.0)
s_count = at(T, "Count in to the third", 1, 20.0)
s_ten = at(T, "That is ten", 1, 23.0)
vt = increasing(vt, 0.3)
st = increasing(st, 0.25)
CW0, X0 = 40, 40
ys1, ys2 = 166, 214
ppts = [pos(p, gs) for p in PRE_ORDER]
srt_ = [cls_g(draw_tree(TREE, gs), "up", 0.2),
        txt(180, 160, "written down in visiting order", 12, MUT, cls="fade", d=vt[0] - 0.3),
        life(walk(ring(*ppts[-1], LW, 20, 3), ppts, [t - 0.45 for t in vt[1:]]), vt[0] - 0.4, s_sort, "fade")]
for k_, p in enumerate(PRE_ORDER):
    srt_.append(cls_g(node_svg(TREE, p, gs, "done"), "fade", vt[k_] + 0.1))
    srt_.append(cls_g(cell(X0 + k_ * CW0, ys1, TREE[p]), "pop", vt[k_] + 0.1))
srt_.append(txt(180, 208, "sorted", 12, MUT, cls="fade", d=s_sort))
for k_, v in enumerate(SORTED):
    srt_.append(cls_g(cell(X0 + k_ * CW0, ys2, v, LIME if k_ == 2 and False else LW), "pop", st[k_]))
for k_ in range(3):
    srt_.append(badge(X0 + k_ * CW0 + CW0 / 2, ys2 + 42, k_ + 1, s_count + 0.55 * k_, w=24))
srt_.append(cls_g(rect_ring(X0 + 2 * CW0, ys2 - 3, CW0, 34, LIME, 3), "pop", s_ten))
srt_.append(cls_g(f'<rect x="108" y="262" width="144" height="30" rx="15" fill="{LIME}"/>'
                  f'<text x="180" y="283" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">the third is 10</text>', "pop", s_ten + 0.2))
figs["SortWalk"] = "\n".join(srt_)

# =====================================================================================
# The obvious way, part two: it sorts what was already in order
# =====================================================================================
T = "It sorts what was already in order."
q_visit = at(T, "Every number is visited", 1, 1.0)
q_tree = at(T, "already kept them in order", 1, 8.0)
q_sort = at(T, "sorting takes", 1, 11.0)
q_work = at(T, "All that work", 1, 16.0)
VIS = 328 * 10_000 / 142_877
SRT = 328 * 132_877 / 142_877
cost1 = [bold(180, 24, "10,000 nodes, k = 1", 15, LW, cls="fade", d=0.3),
         txt(16, 52, "visit every node", 13, MUT, anchor="start", cls="fade", d=q_visit),
         f'<rect class="grow" style="--d:{q_visit + 0.2:.2f}s" x="16" y="58" width="{VIS:.0f}" height="20" rx="5" fill="{LW}"/>',
         bold(16 + VIS + 8, 73, "10,000", 14, LW, anchor="start", cls="fade", d=q_visit + 0.7),
         txt(16, 106, "then sort them", 13, MUT, anchor="start", cls="fade", d=q_sort - 0.2),
         f'<rect class="grow" style="--d:{q_sort:.2f}s" x="16" y="112" width="{SRT:.0f}" height="20" rx="5" fill="{CORAL}"/>',
         bold(344, 152, "about 133,000 steps", 14, CORAL, anchor="end", cls="fade", d=q_sort + 1.2)]
cost1.append(cls_g(f'<rect x="8" y="170" width="344" height="86" rx="12" fill="{P}"/>', "fade", q_tree - 0.4))
cost1.append(bold(180, 192, "but the tree is already in order", 14, LIME, cls="fade", d=q_tree))
for k_, v in enumerate(SORTED):
    cost1.append(cls_g(cell(X0 + k_ * CW0, 206, v, MID, MUT, ch=30), "pop", q_tree + 0.3 + 0.12 * k_))
cost1.append(caption("The sort rebuilds an order we already have.", q_work, y=284))
figs["SortCost"] = "\n".join(cost1)

# =====================================================================================
# The key idea: left, node, right comes out sorted
# =====================================================================================
T = "Read left, node, right, and it comes out sorted."
k_pat = at(T, "This is", 1, 0.8)
k_read = at(T, "Read the left side", 1, 9.0)
k_nosort = at(T, "No sort is needed", 1, 15.0)
XR = [40 + 46 * r for r in range(7)]
YD = {0: 70, 1: 108, 2: 146, 3: 184}
FLAT = {p: (XR[IN_ORDER.index(p)], YD[len(p)]) for p in TREE}
fl = Geo(0, 0, 0, (0,), 15, 15)
tk = [k_read + 0.2 + k_ * (k_nosort - 0.5 - k_read) / 6 for k_ in range(7)]


def flat_node(p, state, label=None):
    x, y = FLAT[p]
    fill, ink = NODE_STYLE[state]
    return (f'<circle cx="{x}" cy="{y}" r="15" fill="{fill}"/><text x="{x}" y="{y + 5.4:g}" text-anchor="middle" font-size="15" font-weight="600" fill="{ink}">{TREE[p] if label is None else label}</text>')


key = [cls_g(f'<rect x="40" y="6" width="280" height="34" rx="17" fill="{LIME}"/>'
             f'<text x="180" y="28" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 9</text>', "pop", k_pat)]
for p in sorted(TREE, key=len):
    if p:
        key.append(cls_g(edge_line(FLAT[p[:-1]], FLAT[p], MUT, 2), "fade", 0.2))
for p in TREE:
    key.append(cls_g(flat_node(p, "on"), "fade", 0.3))
YC = 226
for k_, p in enumerate(IN_ORDER):
    x, y = FLAT[p]
    key.append(cls_g(edge_line((x, y + 15), (x, YC - 2), LIME, 2, "draw", tk[k_] + 0.05), "fade", 0))
    key.append(cls_g(flat_node(p, "path"), "fade", tk[k_]))
    key.append(cls_g(cell(x - 20, YC, TREE[p], LW, G, ch=28), "pop", tk[k_] + 0.2))
fp = [FLAT[p] for p in IN_ORDER]
key.append(life(walk(ring(*fp[-1], LW, 20, 3), fp, [t - 0.4 for t in tk[1:]]), tk[0] - 0.3, tk[-1] + 0.8, "fade"))
key.append(caption("Smallest to biggest, and nothing to sort.", k_nosort + 0.2, y=284))
figs["KeyIdea"] = "\n".join(key)

# =====================================================================================
# Why it works: everything on the left comes first
# =====================================================================================
T = "Everything on the left comes first."
w_top = at(T, "Take the top node", 1, 1.0)
w_left = at(T, "Its whole left side", 1, 4.0)
w_right = at(T, "Its whole right side", 1, 9.5)
w_same = at(T, "The same holds", 1, 15.0)
w_so = at(T, "So reading left", 1, 18.5)
YR = 44


def bracket(x0, x1, y, color, t, label, ly=None):
    return cls_g(f'<path d="M{x0:g} {y - 7} V{y} H{x1:g} V{y - 7}" stroke="{color}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                 + bold((x0 + x1) / 2, y + 22 if ly is None else ly, label, 14, color), "pop", t)


why = []
for k_, v in enumerate(SORTED):
    why.append(cls_g(cell(XR[k_] - 20, YR, v, LW, G, ch=30), "up", 0.2 + 0.05 * k_))
why.append(cls_g(rect_ring(XR[4] - 21, YR - 3, 42, 36, LIME, 3), "pop", w_top))
why.append(bracket(XR[0] - 19, XR[3] + 19, 100, LIME, w_left, "all smaller"))
why.append(bracket(XR[5] - 19, XR[6] + 19, 100, LW, w_right, "all bigger"))
why.append(cls_g(bold(XR[4], 122, "20", 14, LIME), "pop", w_top + 0.2))
why.append(cls_g(rect_ring(XR[2] - 21, YR - 3, 42, 36, LIME, 3), "pop", w_same))
why.append(bracket(XR[0] - 19, XR[1] + 19, 158, LIME, w_same + 0.3, "smaller"))
why.append(bracket(XR[3] - 19, XR[3] + 19, 158, LW, w_same + 0.6, "bigger"))
why.append(cls_g(bold(XR[2], 180, "10", 14, LIME), "pop", w_same + 0.3))
why.append(panel(y=206, h=78, d=0.3))
why.append(swap_text(180, 252, ["20: its left side comes first", "its right side comes after", "inside each side, the same rule", "so left, node, right is sorted"],
                     [0.4, w_right, w_same, w_so], fs=17, fills=[LIME, LW, MUT, LIME]))
figs["WhyItWorks"] = "\n".join(why)

# =====================================================================================
# The walk, rung two: read in order, then take the third
# =====================================================================================
T = "Read in order, then take the third."
c_go = at(T, "Go left as far", 1, 1.0)
c_two = at(T, "down to two", 1, 4.0)
c_five = at(T, "then five", 1, 6.0)
c_ten = at(T, "then ten", 1, 7.2)
c_fif = at(T, "write fifteen", 1, 10.0)
c_20 = at(T, "Then twenty", 1, 13.0)
c_30 = at(T, "thirty", 1, 14.0)
c_40 = at(T, "forty", 1, 14.8)
c_third = at(T, "the third is ten", 1, 18.5)
wr = increasing([c_two, c_five, c_ten, c_fif, c_20, c_30, c_40], 0.45)
gw = Geo(190, 24, 40, (84, 44, 24), 14, 14)
path_pts = [pos(p, gw) for p in ["", "L", "LL", "LLL"]] + [pos(p, gw) for p in IN_ORDER[1:]]
hop_t = [c_go, c_go + 0.5, c_go + 1.0] + [t - 0.45 for t in wr[1:]]
ys = 188
cw_ = [cls_g(draw_tree(TREE, gw), "up", 0.2), txt(180, 178, "the list", 12, MUT, cls="fade", d=wr[0] - 0.4)]
cw_.append(life(walk(ring(*path_pts[-1], LW, 20, 3), path_pts, hop_t), c_go - 0.3, c_third, "fade"))
for k_, p in enumerate(IN_ORDER):
    cw_.append(cls_g(node_svg(TREE, p, gw, "done"), "fade", wr[k_] + 0.1))
    cw_.append(cls_g(cell(X0 + k_ * CW0, ys, TREE[p]), "pop", wr[k_] + 0.1))
cw_.append(cls_g(rect_ring(X0 + 2 * CW0, ys - 3, CW0, 34, LIME, 3), "pop", c_third))
cw_.append(cls_g(ring(*pos("L", gw), LIME, 22), "pop", c_third))
cw_.append(panel(y=236, h=50, d=0.3))
cw_.append(swap_text(180, 268, ["go left, and write numbers as you pass", "the list is sorted: take the third", "the third is 10"],
                     [0.4, wr[-1] + 0.5, c_third], fs=16, fills=[MUT, LW, LIME]))
figs["CollectWalk"] = "\n".join(cw_)

# =====================================================================================
# A better rung: why read past the third?
# =====================================================================================
T = "Why read past the third?"
s_need = at(T, "We only need", 1, 1.0)
s_count = at(T, "count as you go", 1, 5.5)
s_zero = at(T, "reaches zero", 1, 13.0)
s_stop = at(T, "Stop right there", 1, 16.0)
rt = [s_count + 0.3 + k_ * (s_zero - 0.3 - s_count - 0.3) / 2 for k_ in range(3)]
rt[-1] = s_zero
YS = 112
si = [bold(180, 30, "count", 13, MUT, cls="fade", d=0.3)]
si.append(swap_text(180, 72, ["k = 3", "2", "1", "0"], [0.4, rt[0], rt[1], rt[2]], fs=30, fills=[LW, LW, LW, LIME]))
for k_, v in enumerate(SORTED):
    if k_ < 3:
        si.append(cls_g(cell(X0 + k_ * CW0, YS, v, LW, G, ch=32), "pop", 0.3 + 0.08 * k_))
    else:
        si.append(cls_g(cell(X0 + k_ * CW0, YS, v, LW, G, ch=32), "pop", 0.3 + 0.08 * k_)
                  if False else life(cell(X0 + k_ * CW0, YS, v, LW, G, ch=32), 0.3 + 0.08 * k_, s_stop, "pop"))
        si.append(cls_g(cell(X0 + k_ * CW0, YS, v, MID, MUT, ch=32), "fade", s_stop))
cx_ = [X0 + k_ * CW0 + CW0 / 2 for k_ in range(7)]
si.append(life(walk(rect_ring(0, 0, CW0, 38, LW, 3).replace('x="0"', f'x="{X0}"').replace('y="0"', f'y="{YS - 3}"'),
                    [(X0 + k_ * CW0, 0) for k_ in range(3)], [rt[0] - 0.4, rt[1] - 0.4]), s_count - 0.3, s_zero, "fade"))
si.append(cls_g(rect_ring(X0 + 2 * CW0, YS - 3, CW0, 38, LIME, 3), "pop", s_zero))
si.append(cls_g(bold(cx_[2], 176, "answer", 14, LIME), "pop", s_zero + 0.2))
si.append(cls_g(f'<path d="M{X0 + 3 * CW0 + 4} 168 H{X0 + 7 * CW0 - 4}" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>', "fade", s_stop))
si.append(cls_g(bold((X0 + 3 * CW0 + X0 + 7 * CW0) / 2, 190, "never read", 14, MUT), "fade", s_stop + 0.1))
si.append(panel(y=214, h=70, d=0.3))
si.append(swap_text(180, 256, ["read a number, count down", "count is 0: that number is the answer", "stop: the rest is skipped"],
                    [0.4, s_zero, s_stop], fs=17, fills=[MUT, LIME, LW]))
figs["StopIdea"] = "\n".join(si)

# =====================================================================================
# The walk, rung three: your own stack, and stop at zero
# =====================================================================================
T = "Your own stack, and stop at zero."
EV = trace_stop(build(SPEC), 3)
assert EV == [("push", 20), ("push", 10), ("push", 5), ("push", 2), ("pop", 2, 2), ("pop", 5, 1), ("pop", 10, 0), ("answer", 10)]
z_keep = at(T, "Keep a stack", 1, 1.0)
z_push = seq(T, "pushing twenty ten five and two", 4.0, 0.6)
pushes = increasing([z_push[1], z_push[2], z_push[3], z_push[5]], 0.45)
pops = increasing([at(T, "Pop two", 1, 10.0), at(T, "Pop five", 1, 13.0), at(T, "Pop ten", 1, 16.0)], 0.6)
drops = increasing([at(T, "drops to two", 1, 11.5), at(T, "drops to one", 1, 14.0), at(T, "drops to zero", 1, 17.0)], 0.6)
z_never = at(T, "never read", 1, 21.0)
gz = Geo(124, 28, 46, (56, 30, 16), 14, 14)
SX, SW = 236, 116
zw = [cls_g(draw_tree(TREE, gz), "up", 0.2),
      f'<rect x="{SX}" y="14" width="{SW}" height="206" rx="12" fill="{P}"/>',
      txt(SX + SW / 2, 36, "stack", 13, MUT, extra=' font-weight="600"')]
FY = lambda i: 176 - i * 40          # top of the frame at depth i (0 is the bottom)


def frame(i, v, fill=LW, ink=G):
    y = FY(i)
    return (f'<rect x="{SX + 10}" y="{y}" width="{SW - 20}" height="34" rx="8" fill="{fill}"/>'
            f'<text x="{SX + SW / 2:g}" y="{y + 23}" text-anchor="middle" font-size="17" font-weight="600" fill="{ink}">{v}</text>')


stack_paths = ["", "L", "LL", "LLL"]
for i, p in enumerate(stack_paths):
    t_push = pushes[i]
    t_pop = {3: pops[0], 2: pops[1], 1: pops[2]}.get(i)
    zw.append(life(frame(i, TREE[p]), t_push, t_pop, "drop"))
    zw.append(cls_g(node_svg(TREE, p, gz, "path"), "fade", t_push))
    if i:
        zw.append(cls_g(edge_line(pos(p[:-1], gz), pos(p, gz), LIME, 4, "draw", t_push - 0.2), "fade", 0))
for n_, (p, t) in enumerate(zip(["LLL", "LL", "L"], pops)):
    x, y = pos(p, gz)
    zw.append(cls_g(node_svg(TREE, p, gz, "done"), "fade", t))
    zw.append(badge(x + 16, y - 16, n_ + 1, t + 0.1, w=22))
zw.append(cls_g(ring(*pos("L", gz), LIME, 20), "pop", drops[2]))
for p in ("LR", "R", "RR"):
    x, y = pos(p, gz)
    zw.append(cls_g(ring(x, y, MUT, 20, 2, dash=True), "fade", z_never))
zw.append(cls_g(bold(pos("R", gz)[0] + 14, 200, "never read", 13, MUT), "fade", z_never + 0.1))
zw.append(cls_g(f'<rect x="{SX + 10}" y="226" width="{SW - 20}" height="34" rx="17" fill="{LIME}"/>'
               f'<text x="{SX + SW / 2:g}" y="249" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">answer 10</text>', "pop", drops[2] + 0.5))
zw.append(f'<rect x="8" y="226" width="220" height="60" rx="12" fill="{P}"/>')
zw.append(txt(20, 246, "count", 12, MUT, anchor="start"))
zw.append(swap_text(20, 276, ["k = 3", "k = 2", "k = 1", "k = 0"], [0.4, drops[0], drops[1], drops[2]], fs=26, anchor="start", fills=[LW, LW, LW, LIME]))
zw.append(swap_text(212, 276, ["push", "pop 2", "pop 5", "pop 10"], [0.4, pops[0], pops[1], pops[2]], fs=15, anchor="end", fills=[MUT, MUT, MUT, LIME]))
figs["StopWalk"] = "\n".join(zw)

# =====================================================================================
# The code
# =====================================================================================
src = open(os.path.join(HERE, "solution.py")).read().split("\n")
KEYWORDS = {"def", "if", "not", "return", "while", "and", "or", "else", "for", "in", "None", "True", "False", "is", "elif"}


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


def bar(i, j, t_in, t_out=None, y0=10, lh=22):
    y = y0 + 44 + i * lh - 16
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * lh - 2}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


def tag(i, s, t, color=LIME, y0=10, lh=22):
    y = y0 + 44 + i * lh
    return txt(340, y, s, 13, color, anchor="end", extra=' font-weight="600"', cls="fade", d=t)


T = "Count down, and return at zero."
d1 = at(T, "Keep a stack", 1, 1.0) - 0.2
d2 = at(T, "Go left as far", 1, 4.0) - 0.2
d3 = at(T, "Pop one", 1, 9.0) - 0.2
d4 = at(T, "Count down by one", 1, 10.5) - 0.2
d5 = at(T, "If the count is zero", 1, 12.5) - 0.2
d6 = at(T, "Otherwise move", 1, 16.0) - 0.2
KS = code_lines("kth_stop")
assert shown(KS) == block("kth_stop") and len(KS) == 11
bars = [bar(0, 1, d1, d2 - 0.05), bar(3, 5, d2, d3 - 0.05), bar(6, 6, d3, d4 - 0.05), bar(7, 7, d4, d5 - 0.05), bar(8, 9, d5, d6 - 0.05), bar(10, 10, d6)]
figs["Code"] = (code_window(KS, y0=10, lh=22, under=bars) + "\n" + tag(5, "go left", d2 + 0.1) + tag(9, "the answer", d5 + 0.1) + tag(10, "go right", d6 + 0.1))

# =====================================================================================
# The cost
# =====================================================================================
T = "Seventeen steps instead of thousands."
o_sort = at(T, "sorting costs", 1, 1.5)
o_in = at(T, "Reading in order", 1, 6.0)
o_stop = at(T, "Stopping at", 1, 9.0)
o_deep = at(T, "A very deep tree", 1, 16.0)
o_own = at(T, "but your own stack", 1, 20.0)
BW = 300
co = [bold(180, 22, "10,000 nodes, k = 3: steps", 14, LW, cls="fade", d=0.3),
      txt(16, 46, "sort everything", 13, MUT, anchor="start", cls="fade", d=o_sort - 0.3),
      f'<rect class="grow" style="--d:{o_sort:.2f}s" x="16" y="52" width="{BW}" height="20" rx="5" fill="{CORAL}"/>',
      bold(344, 46, "143,000", 14, CORAL, anchor="end", cls="fade", d=o_sort + 1.0),
      txt(16, 96, "read in order", 13, MUT, anchor="start", cls="fade", d=o_in - 0.3),
      f'<rect class="grow" style="--d:{o_in:.2f}s" x="16" y="102" width="{BW * 10_000 / 142_877:.0f}" height="20" rx="5" fill="{LW}"/>',
      bold(16 + BW * 10_000 / 142_877 + 8, 117, "10,000", 14, LW, anchor="start", cls="fade", d=o_in + 0.6),
      txt(16, 146, "stop at k (balanced tree)", 13, MUT, anchor="start", cls="fade", d=o_stop - 0.3),
      f'<rect class="grow" style="--d:{o_stop:.2f}s" x="16" y="152" width="3" height="20" rx="1.5" fill="{LIME}"/>',
      bold(28, 167, "17", 14, LIME, anchor="start", cls="fade", d=o_stop + 0.6),
      cls_g(f'<path d="M16 192 H344" stroke="{MID}" stroke-width="2" stroke-dasharray="3 5"/>', "fade", o_deep - 0.5),
      bold(180, 214, "one long line of 10,000 nodes", 14, LW, cls="fade", d=o_deep - 0.3),
      cls_g(f'<rect x="16" y="226" width="150" height="30" rx="15" fill="{CORAL}"/>'
            f'<text x="91" y="246" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">recursion ✗ too deep</text>', "pop", o_deep + 0.2),
      cls_g(f'<rect x="178" y="226" width="166" height="30" rx="15" fill="{LIME}"/>'
            f'<text x="261" y="246" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">your own stack ✓</text>', "pop", o_own),
      caption("Height plus k, not the whole tree.", o_own + 0.8, y=284)]
figs["Cost"] = "\n".join(co)

# =====================================================================================
# The follow up, part one: keep a count on every node
# =====================================================================================
T = "When the tree keeps changing, keep a count."
gi = Geo(190, 28, 44, (84, 44, 24), 16, 15)
f_ask = at(T, "What if numbers", 1, 1.0)
f_node = at(T, "let every node remember", 1, 9.0)
f_add = at(T, "Adding or removing", 1, 13.0)
f_path = at(T, "on its way down", 1, 17.0)
NEWP = "LRL"
NEWT = dict(TREE, **{NEWP: 12})
NEWSZ = dict(SIZES, **{"": 8, "L": 5, "LR": 2})
sz_pos = lambda p: (pos(p, gi)[0] + 20, pos(p, gi)[1] - 17)
fz = [cls_g(draw_tree(TREE, gi), "up", 0.2)]
order_b = ["", "L", "R", "LL", "LR", "RR", "LLL"]
for k_, p in enumerate(order_b):
    x, y = sz_pos(p)
    if p in ("", "L", "LR"):
        fz.append(life(badge(x, y, SIZES[p], 0, w=24, cls="fade"), f_node + 0.2 * k_, f_add + 0.5 + 0.4 * len(p), "pop"))
        fz.append(badge(x, y, NEWSZ[p], f_add + 0.7 + 0.4 * len(p), fill=LW, w=24))
    else:
        fz.append(badge(x, y, SIZES[p], f_node + 0.2 * k_, w=24))
fz.append(cls_g(edge_line(pos("LR", gi), pos(NEWP, gi), LIME, 3, "draw", f_add + 0.1), "fade", 0))
fz.append(cls_g(node_svg(NEWT, NEWP, gi, "path"), "drop", f_add + 0.3))
fz.append(panel(y=226, h=58, d=0.3))
fz.append(swap_text(180, 262, ["ask for the kth again and again", "each node counts its subtree", "add 12: only three counts change"],
                    [0.4, f_node, f_add], fs=16, fills=[MUT, LIME, LW]))
figs["SizesIdea"] = "\n".join(fz)

# =====================================================================================
# The follow up, part two: walk down by the counts
# =====================================================================================
T = "Walk down by the counts."
EVS = trace_by_size(build(SPEC), 4)
assert EVS == [("at", 20, 4, 4), ("go", "L", 4), ("at", 10, 2, 4), ("go", "R", 1), ("at", 15, 0, 1), ("answer", 15)]
b_k = at(T, "Say k is four", 1, 1.0)
b_20 = at(T, "At twenty", 1, 3.0)
b_goleft = at(T, "so go left", 1, 7.0)
b_10 = at(T, "At ten", 1, 9.0)
b_third = at(T, "Ten is third", 1, 12.0)
b_drop = at(T, "Drop three", 1, 14.5)
b_goright = at(T, "and go right", 1, 17.0)
b_15 = at(T, "At fifteen", 1, 19.0)
b_ans = at(T, "So fifteen is the answer", 1, 23.0)
gq = Geo(190, 28, 44, (84, 44, 24), 16, 15)
wpath = ["", "L", "LR"]
wp = [pos(p, gq) for p in wpath]
sw = [cls_g(draw_tree(TREE, gq), "up", 0.2)]
for p in IN_ORDER:
    x, y = pos(p, gq)
    sw.append(badge(x + 20, y - 17, SIZES[p], 0.4, w=24, cls="fade"))
sw.append(cls_g(ring(*wp[0], LW, 23, 3), "pop", b_20))
sw.append(life(walk(ring(*wp[-1], LW, 23, 3), wp, [b_goleft, b_goright]), b_20 + 0.2, b_ans, "fade"))
sw.append(cls_g(edge_line(wp[0], wp[1], LIME, 4, "draw", b_goleft), "fade", 0))
sw.append(cls_g(edge_line(wp[1], wp[2], LIME, 4, "draw", b_goright), "fade", 0))
for p, t in (("", b_20), ("L", b_10), ("LR", b_15)):
    sw.append(cls_g(node_svg(TREE, p, gq, "path"), "fade", t))
sw.append(cls_g(bold(pos("", gq)[0] + 40, pos("", gq)[1] + 5, "left: 4", 13, LIME, anchor="start"), "pop", b_20 + 0.5))
sw.append(cls_g(bold(pos("L", gq)[0] - 30, pos("L", gq)[1] + 5, "left: 2", 13, LIME, anchor="end"), "pop", b_10 + 0.5))
sw.append(cls_g(bold(pos("LR", gq)[0] + 30, pos("LR", gq)[1] + 5, "left: 0", 13, LIME, anchor="start"), "pop", b_15 + 0.5))
sw.append(cls_g(ring(*wp[-1], LIME, 24), "pop", b_ans))
sw.append(panel(y=212, h=74, d=0.3))
msgs = [(0.4, "find the 4th smallest", MUT), (b_20, "at 20: left holds 4, k = 4", LW), (b_goleft, "4 fits on the left: go left", LIME),
        (b_10, "at 10: left holds 2, k = 4", LW), (b_third, "10 is 3rd, so 4 is past it", LW), (b_drop, "k = 4 - 3 = 1: go right", LIME),
        (b_15, "at 15: left holds 0, k = 1", LW), (b_ans, "15 is the answer", LIME)]
sw.append(swap_text(180, 256, [m[1] for m in msgs], [m[0] for m in msgs], fs=17, fills=[m[2] for m in msgs]))
figs["SizesWalk"] = "\n".join(sw)

# =====================================================================================
# Watch out: k counts from one, not zero
# =====================================================================================
T = "K counts from one, not zero."
x_list = at(T, "A list counts from zero", 1, 1.0)
x_idx3 = at(T, "index three holds", 1, 6.0)
x_idx2 = at(T, "at index two", 1, 11.0)
x_use = at(T, "So use k minus one", 1, 14.0)
x_end = at(T, "runs off the end", 1, 18.0)
CX0 = 14
off = [txt(CX0 - 4, 56, "k", 13, MUT, anchor="start", cls="fade", d=0.3), txt(CX0 - 4, 126, "index", 13, MUT, anchor="start", cls="fade", d=x_list)]
for k_, v in enumerate(SORTED):
    x = CX0 + 28 + k_ * 40 - 14
    off.append(cls_g(cell(CX0 + 14 + k_ * 40, 66, v, LW, G, ch=32), "up", 0.3 + 0.05 * k_))
    off.append(txt(CX0 + 14 + k_ * 40 + 20, 56, str(k_ + 1), 13, LIME, cls="fade", d=0.5 + 0.05 * k_))
    off.append(txt(CX0 + 14 + k_ * 40 + 20, 120, str(k_), 13, LW, cls="fade", d=x_list + 0.1 * k_))
off.append(cls_g(rect_ring(CX0 + 14 + 7 * 40 + 1, 66, 38, 32, MUT, 2, dash=True), "fade", x_end))
off.append(cls_g(txt(CX0 + 14 + 7 * 40 + 20, 120, "7", 13, CORAL, extra=' font-weight="600"'), "fade", x_end))
off.append(cls_g(bold(CX0 + 14 + 7 * 40 + 20, 86, "✗", 18, CORAL), "pop", x_end + 0.2))
off.append(cls_g(rect_ring(CX0 + 14 + 3 * 40 + 1, 63, 38, 38, CORAL, 3), "pop", x_idx3))
off.append(cls_g(rect_ring(CX0 + 14 + 2 * 40 + 1, 63, 38, 38, LIME, 3), "pop", x_idx2))
off.append(panel(y=150, h=134, d=0.3))
off.append(swap_text(180, 184, ["a list starts at index 0", "nums[3] is 15: the 4th", "nums[2] is 10: the 3rd", "use nums[k - 1]", "k = 7 needs nums[6]"],
                     [0.4, x_idx3, x_idx2, x_use, x_end], fs=18, fills=[MUT, CORAL, LIME, LIME, LW]))
off.append(cls_g(f'<text class="code" x="180" y="244" text-anchor="middle" font-size="15" fill="{CORAL}">nums[k]  <tspan fill="{MUT}">: one too far</tspan></text>', "fade", x_idx3 + 0.3))
off.append(cls_g(f'<text class="code" x="180" y="268" text-anchor="middle" font-size="15" fill="{LIME}">nums[k - 1]  <tspan fill="{MUT}">: right</tspan></text>', "fade", x_use))
figs["OffByOne"] = "\n".join(off)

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
