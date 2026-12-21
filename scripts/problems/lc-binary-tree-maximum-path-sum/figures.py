"""Generate the lc-binary-tree-maximum-path-sum short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-binary-tree-maximum-path-sum/figures.py src/components/shorts/figures/lc-binary-tree-maximum-path-sum
Set SHORT_YAML to read a draft YAML instead of src/content/shorts/<slug>.yaml.
Walk timings come from public/shorts/<slug>/audio/manifest.json when it exists and matches the card text;
before narration they are estimated from word positions.
Every number a figure shows is computed from the tested module solution.py.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (build, by_path, every_top_steps, every_top_steps_line, every_top_table, max_path_best_from_zero,  # noqa: E402
                      max_path_hand_up_both, max_path_sum, raw_gain, trace_gain)

OUT = sys.argv[1]
SLUG = "lc-binary-tree-maximum-path-sum"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example tree and every number the cards state ----------
SPEC = [-6, 10, 8, 11, 12, None, -3]
EX = build(SPEC)
T = by_path(EX)
assert T == {"": -6, "L": 10, "R": 8, "LL": 11, "LR": 12, "RR": -3}
BEST = max_path_sum(EX)
assert BEST == 33
LONG = ["LR", "L", "", "R"]                      # twelve, ten, minus six, eight
WIN = ["LL", "L", "LR"]                          # eleven, ten, twelve
assert sum(T[p] for p in LONG) == 24 and sum(T[p] for p in WIN) == 33
assert T["R"] + T["RR"] == 5
TABLE = {r[0]: r[1:] for r in every_top_table(EX)}
assert TABLE["L"] == (11, 12, 33) and TABLE[""] == (22, 8, 24) and TABLE["R"] == (0, 0, 8) and TABLE["RR"] == (0, 0, -3)
assert max(v[2] for v in TABLE.values()) == 33
_, TRACE = trace_gain(EX)
RET = {e[1]: e[2:] for e in TRACE if e[0] == "return"}     # path -> (left, right, bend, hand_up, best)
assert RET["L"] == (11, 12, 33, 22, 33) and RET["R"] == (0, 0, 8, 8, 33) and RET[""] == (22, 8, 24, 16, 33)
assert raw_gain(EX)["RR"] == -3
assert max_path_hand_up_both(EX) == 35
WO = build([-8, -3, -5])
assert max_path_sum(WO) == -3 and max_path_best_from_zero(WO) == 0
assert every_top_steps(EX) == 8
LINE_N = 30_000
LINE_STEPS = every_top_steps_line(LINE_N)
assert LINE_STEPS == 449_985_000
PAIRS = LINE_N * (LINE_N + 1) // 2
assert 449_000_000 < PAIRS < 451_000_000

# ---------- narration timings ----------
YAML_PATH = os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES = {}   # title -> 1-based card number (cover is 1)
DISPLAY = {}  # card number -> displayed text (title and body)
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}, False
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
    return out, True


WORDS, NARRATED = load_words()
if NARRATED:
    missing = [n for n in DISPLAY if n not in WORDS]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def words_of(c):
    return WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration, after the title."""
    ws = words_of(c)
    p = toks(phrase)
    k = 0
    skip = len(toks([t for t, n in TITLES.items() if n == c][0]))
    for i in range(skip, len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    return words_of(c)[-1][1]


def spread(t0, t1, n):
    return [t0 + (t1 - t0) * k / max(1, n - 1) for k in range(n)]


def increasing(ts, gap=0.3):
    out = []
    for t in ts:
        out.append(max(t, out[-1] + gap) if out else t)
    return out


# ---------- helpers (from the two-pointers, tree-dfs, lc-same-tree and lc-maximum-depth templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None, code=False):
    if code:
        cls = (cls + " code").strip()
    a = f' class="{cls}"' if cls else ""
    if d is not None:
        a += f' style="--d:{d:.2f}s"'
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d, code)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def flash(body, t_in, t_out=None, cls="fade"):
    el = g(cls, t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk2(inner, hops):
    """hops: (time, dx, dy). Each layer slides from its offset to its place; the first layer is outermost."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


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


def swap_text(x, y, items, fs=15, anchor="middle", code=False, min_gap=0.55):
    """items: (time, text, colour). Each shows until the next starts. A message with less than min_gap
    before the next one is dropped, because the next one says it."""
    items = [it for k, it in enumerate(items) if k + 1 == len(items) or items[k + 1][0] - it[0] >= min_gap]
    parts = []
    cls = "fade code" if code else "fade"
    for k, (t, s, col) in enumerate(items):
        assert len(s) * fs * 0.58 < 336, s
        el = (f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" '
              f'font-size="{fs}" font-weight="600" fill="{col}">{esc(s)}</text>')
        if k + 1 < len(items):
            el = g("out", items[k + 1][0] - 0.1, el)
        parts.append(el)
    return "\n".join(parts)


def readout(y=244, h=44, d=0.2, x=8, w=344):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{P}"/>'


def pill(x, y, w, h, text, d, fill=P, ink=LIME, stroke=LIME, fs=13, cls="pop"):
    return g(cls, d, f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{h / 2:g}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
                     f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(text)}</text>')


def ring(x, y, color=LW, r=24, w=3, dash=False):
    da = ' stroke-dasharray="4 4"' if dash else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"{da}/>'


def num(v):
    """A value as the figures write it: a real minus sign."""
    return str(v).replace("-", "−")


# ---------- trees, keyed by path: "" is the root, then L or R per step down ----------
class Geo:
    def __init__(self, cx, y0, dy, dxs, r=18, fs=15):
        self.cx, self.y0, self.dy, self.dxs, self.r, self.fs = cx, y0, dy, dxs, r, fs


def pos(path, geo):
    x = geo.cx
    for i, ch in enumerate(path):
        x += (-1 if ch == "L" else 1) * geo.dxs[i]
    return x, geo.y0 + len(path) * geo.dy


STATE = {"on": (LW, G), "path": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK), "dim": (MID, MUT), "lw": (LW, G)}


def node(tree, path, geo, state="on", label=None):
    x, y = pos(path, geo)
    fill, ink = STATE[state]
    v = tree[path] if label is None else label
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{geo.r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + geo.fs * 0.36:g}" text-anchor="middle" font-size="{geo.fs}" font-weight="600" fill="{ink}">{esc(num(v))}</text>')


def edge(path, geo, color=MUT, w=2, cls="", d=None, rev=False):
    a, b = pos(path[:-1], geo), pos(path, geo)
    if rev:
        a, b = b, a
    if w >= 4:                      # a lit link stops at the circles, so it never covers a number
        L = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        a, b = (a[0] + ux * geo.r, a[1] + uy * geo.r), (b[0] - ux * geo.r, b[1] - uy * geo.r)
    at_ = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    return f'<path{at_} d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def tree_svg(tree, geo, states=None):
    states = states or {}
    out = [edge(p, geo) for p in sorted(tree, key=len) if p]
    out += [node(tree, p, geo, states.get(p, "on")) for p in sorted(tree, key=len)]
    return "\n".join(out)


def light_path(tree, paths, geo, times, color=LIME, state="path", w=5, t_out=None):
    """Light the nodes of a path in order, drawing each link as it is reached."""
    links, dots = [], []
    for k, p in enumerate(paths):
        if k:
            a, b = pos(paths[k - 1], geo), pos(p, geo)
            links.append(seg(a, b, geo.r, color, w, times[k] - 0.3))
        dots.append(g("fade", times[k], node(tree, p, geo, state)))
    body = "\n".join(links + dots)
    return body if t_out is None else g("out", t_out, body)


def seg(a, b, r, color, w, d):
    """A link drawn from circle edge to circle edge, so it never covers a node."""
    (x1, y1), (x2, y2) = a, b
    L = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1 + ux * r:.1f} {y1 + uy * r:.1f} L{x2 - ux * r:.1f} {y2 - uy * r:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')


def nodes_on_top(tree, paths, geo, state, t):
    """Redraw nodes above a lit link, so the link does not cover them."""
    return g("fade", t, "".join(node(tree, p, geo, state) for p in paths))


def badge(x, y, v, fill=LIME, ink=G, r=12, fs=12):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{G}" stroke-width="2"/>'
            f'<text x="{x:.1f}" y="{y + fs * 0.36:.1f}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(num(v))}</text>')


def rest_point(path, geo, u=0.5):
    (px, py), (cx, cy) = pos(path[:-1], geo), pos(path, geo)
    return px + (cx - px) * u, py + (cy - py) * u


def carrier(path, geo, v, t, fill=LIME, ink=G, t_out=None):
    """The child's chain slides up its link from the child to the middle of the link."""
    rx, ry = rest_point(path, geo)
    cx, cy = pos(path, geo)
    body = g("fade", t, walk2(badge(rx, ry, v, fill, ink), [(t, cx - rx, cy - ry)]))
    return body if t_out is None else g("out", t_out, body)


def empty_spot(parent, side, geo, t=None, label="0"):
    px, py = pos(parent, geo)
    sx = px + (-1 if side == "L" else 1) * 26
    sy = py + 44
    body = (f'<path d="M{px + (-1 if side == "L" else 1) * 9:g} {py + 15:g} L{sx:g} {sy - 9:g}" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3" fill="none"/>'
            f'<circle cx="{sx:g}" cy="{sy:g}" r="9" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3"/>'
            + (f'<text x="{sx:g}" y="{sy + 4.5:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{MUT}">{label}</text>' if label else ""))
    return body if t is None else g("fade", t, body)


figs = {}
BIG = Geo(180, 46, 62, (80, 40), r=19, fs=15)

# ====================================================================== Cover
cov = [g("up", 0.2, tree_svg(T, BIG))]
cov.append(light_path(T, WIN, BIG, [0.7, 1.0, 1.3]))
cov.append(g("pop", 1.4, ring(*pos("L", BIG), LIME, 26, 2.5, dash=True)))
cov.append(f'<rect class="fade" style="--d:1.6s" x="62" y="230" width="236" height="46" rx="14" fill="{P}" stroke="{LIME}" stroke-width="2"/>')
cov.append(bold(180, 260, "11 + 10 + 12 = 33", 19, LIME, cls="pop", d=1.8))
figs["Cover"] = "\n".join(cov)

# ====================================================================== The problem
C = card("Find the path with the biggest sum")
t_links = at(C, "follows the links")
t_any = at(C, "start and end")
t_long = [at(C, "Twelve, ten"), at(C, "ten, minus", 0), at(C, "minus six and"), at(C, "and eight make", 1)]
t_24 = at(C, "twenty four")
t_win = [at(C, "Eleven, ten and"), at(C, "ten and twelve", 0), at(C, "and twelve make", 1)]
t_33 = at(C, "thirty three")
t_big = at(C, "the biggest")
DIM = {p: "dim" for p in T}
pr = [g("up", 0.2, tree_svg(T, BIG, DIM))]
pr.append(txt(180, 20, "a path: follow the links, no node twice", 13, MUT, cls="fade", d=t_links))
pr.append(light_path(T, LONG, BIG, t_long, LW, "lw", 5, t_out=t_win[0] - 0.15))
pr.append(light_path(T, WIN, BIG, t_win, LIME, "path", 5))
pr.append(readout(232, 46))
seq_long = ["12", "12 + 10", "12 + 10 − 6", "12 + 10 − 6 + 8"]
seq_win = ["11", "11 + 10", "11 + 10 + 12"]
items = [(0.5, "any start, any end", MUT), (t_any, "it can start and end anywhere", MUT)]
items += [(t, s, LW) for t, s in zip(t_long, seq_long)] + [(t_24, "12 + 10 − 6 + 8 = 24", LW)]
items += [(t, s, LIME) for t, s in zip(t_win, seq_win)] + [(t_33, "11 + 10 + 12 = 33", LIME), (t_big, "11 + 10 + 12 = 33 ✓ biggest", LIME)]
pr.append(swap_text(180, 261, items, fs=17))
figs["TheProblem"] = "\n".join(pr)

# ====================================================================== Shorter paths win
C = card("Negative numbers make shorter paths win")
s_eight = at(C, "Eight alone")
s_add = at(C, "Add the minus three")
s_drop = at(C, "drops to five")
s_stop = at(C, "stop at eight")
s_single = at(C, "single node")
s_best = at(C, "And the best path")
s_top = at(C, "top node, minus six")
sh = [g("up", 0.2, tree_svg(T, BIG))]
sh.append(g("fade", s_eight, node(T, "R", BIG, "path") + ring(*pos("R", BIG), LIME, 25, 2.5)))
sh.append(g("out", s_stop, g("fade", s_add, edge("RR", BIG, CORAL, 5) + node(T, "R", BIG, "path") + node(T, "RR", BIG, "bad"))))
sh.append(g("fade", s_stop, node(T, "RR", BIG, "dim")))
sh.append(g("pop", s_single, ring(*pos("R", BIG), LIME, 29, 2, dash=True)))
sh.append(light_path(T, WIN, BIG, [s_best + 0.1, s_best + 0.4, s_best + 0.7]))
sh.append(g("pop", s_top, ring(*pos("", BIG), CORAL, 26, 2.5, dash=True)))
sh.append(g("fade", s_top + 0.3, bold(pos("", BIG)[0] + 32, pos("", BIG)[1] - 8, "not used", 13, CORAL, anchor="start")))
sh.append(readout(232, 46))
sh.append(swap_text(180, 261, [(s_eight, "8 alone = 8", LIME), (s_add, "8 + (−3)", CORAL), (s_drop, "8 + (−3) = 5, worse ✗", CORAL),
                               (s_stop, "stop at 8 ✓", LIME), (s_single, "one node is a path too", LIME), (s_best, "best: 11 + 10 + 12 = 33", LIME),
                               (s_top + 0.3, "33, without the top node", LIME)], fs=17))
figs["ShorterWins"] = "\n".join(sh)

# ====================================================================== The rules
C = card("Up to thirty thousand nodes")
r_one = at(C, "at least one node")
r_range = at(C, "runs from minus")
r_neg = at(C, "best sum can be negative")
r_pairs = at(C, "Thirty thousand nodes give")
r_slow = at(C, "far too slow")
ru = [pill(36, 10, 288, 32, "1 to 30,000 nodes", 0.3, fs=15),
      pill(36, 50, 288, 32, "each number: −1000 to 1000", r_range - 0.3, fs=15)]
rows = [(r_one, "at least one node", "always a path ✓", LIME),
        (r_neg, "all numbers negative", "best sum < 0", CORAL),
        (r_pairs, "30,000 nodes", f"about 450 million pairs", CORAL)]
for k, (d, a, b, col) in enumerate(rows):
    y = 92 + k * 54
    ru.append(g("up", d, f'<rect x="8" y="{y}" width="344" height="46" rx="12" fill="{P}"/>'
                         + txt(22, y + 28, a, 14, MUT, anchor="start") + bold(338, y + 28, b, 15, col, anchor="end")))
ru.append(g("fade", r_pairs + 0.4, txt(180, 264, f"{PAIRS:,} pairs of ends, one path each", 12, MUT)))
ru.append(caption("Checking every pair is too slow.", r_slow, y=288, color=CORAL))
figs["TheRules"] = "\n".join(ru)

# ====================================================================== Think first: where does a path turn?
C = card("Where does a path turn around?")
f_follow = at(C, "Follow any path")
f_climb = at(C, "climbs toward")
f_reach = at(C, "reaches one highest")
f_down = at(C, "heads back down")
f_ex1 = at(C, "Twelve, ten, minus")
f_t1 = at(C, "turns at minus six")
f_ex2 = at(C, "Eleven, ten, twelve")
f_t2 = at(C, "turns at ten")
f_call = at(C, "Call that node")
TG = Geo(180, 52, 62, (80, 40), r=19, fs=15)
tf = [g("up", 0.2, tree_svg(T, TG, DIM))]
dot = f'<circle cx="0" cy="0" r="7" fill="{LW}" stroke="{G}" stroke-width="2"/>'


def dot_walk(paths, times, t_in, t_out, color=LW):
    pts = [pos(p, TG) for p in paths]
    d = ring(pts[-1][0], pts[-1][1], color, 25, 2.5)
    return flash(walk(d, pts, times[1:]), t_in, t_out)


# path one: twelve up to minus six and down to eight, during the general sentences, then named
h1 = [f_follow + 0.3, f_climb + 0.2, f_reach + 0.2, f_down + 0.3]
tf.append(light_path(T, LONG, TG, h1, LW, "lw", 5, t_out=f_ex2 - 0.15))
tf.append(dot_walk(LONG, h1, f_follow + 0.1, f_ex2 - 0.15))
tf.append(flash(ring(*pos("", TG), LW, 27, 3) + bold(pos("", TG)[0] + 34, pos("", TG)[1] - 18, "top", 14, LW, anchor="start"), f_t1, f_ex2 - 0.15, "pop"))
tf.append(flash(bold(66, 28, "up", 14, MUT) + bold(294, 28, "down", 14, MUT), f_climb, f_ex2 - 0.15))
h2 = increasing([f_ex2, f_ex2 + 0.45, f_ex2 + 0.9], 0.3)
tf.append(light_path(T, WIN, TG, h2, LIME, "path", 5))
tf.append(dot_walk(WIN, h2, f_ex2 - 0.1, f_t2 - 0.05, LIME))
tf.append(g("pop", f_t2, ring(*pos("L", TG), LIME, 27, 3) + bold(pos("L", TG)[0] - 34, pos("L", TG)[1] - 20, "top", 14, LIME, anchor="end")))
tf.append(readout(232, 46))
tf.append(swap_text(180, 261, [(f_follow, "end to end", MUT), (f_climb, "it climbs up...", LW), (f_reach, "...to one highest node", LW),
                               (f_down, "...then heads back down", LW), (f_t1, "12, 10, −6, 8: top is −6", LW), (f_ex2, "11, 10, 12...", LIME),
                               (f_t2, "11, 10, 12: top is 10", LIME), (f_call, "every path has one top", LIME)], fs=17))
figs["TurnAround"] = "\n".join(tf)

# ====================================================================== Think first: what hangs below the top?
C = card("What hangs below the top?")
b_left = at(C, "the left side")
b_right = at(C, "the right side")
b_both = at(C, "both or neither")
b_chain = at(C, "straight chain")
b_turns = at(C, "no more turns")
b_q = at(C, "So on each side")
# an abstract tree: the top and two small subtrees, nodes without numbers
AB = {"": (180, 34), "L": (110, 92), "R": (250, 92), "LL": (76, 150), "LR": (144, 150), "RL": (216, 150), "RR": (284, 150),
      "LRL": (124, 206), "LRR": (164, 206), "RLL": (198, 206)}
PAR = {k: k[:-1] for k in AB if k}


def ab_edge(k, color=MID, w=2, cls="", d=None):
    (x1, y1), (x2, y2) = AB[PAR[k]], AB[k]
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def ab_node(k, fill=MID, r=11):
    x, y = AB[k]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'


bt = [g("fade", 0.2, "".join(ab_edge(k) for k in PAR) + "".join(ab_node(k) for k in AB if k))]
bt.append(g("pop", 0.4, ab_node("", LIME, 17) + bold(180, 39, "top", 12, G)))
left_chain, right_chain = ["L", "LR", "LRR"], ["R", "RL", "RLL"]


def ab_chain(keys, d, color=LIME, t_out=None):
    out = []
    for i, k in enumerate(keys):
        out.append(ab_edge(k, color, 4, "draw", d + 0.3 * i))
        out.append(g("fade", d + 0.3 * i + 0.2, ab_node(k, color, 11)))
    body = "".join(out)
    return body if t_out is None else g("out", t_out, body)


bt.append(ab_chain(left_chain, b_left + 0.1, LIME, b_right - 0.1))
bt.append(ab_chain(right_chain, b_right + 0.1, LIME, b_both - 0.1))
bt.append(ab_chain(left_chain, b_both + 0.1, LIME))
bt.append(ab_chain(right_chain, b_both + 0.1, LIME))
bt.append(ab_node("", LIME, 17) + bold(180, 39, "top", 12, G))
# a second turn below the top is not allowed: from LRL up to LR and down to LRR would turn twice
bad = (f'<path d="M{AB["LRL"][0]:g} {AB["LRL"][1]:g} L{AB["LR"][0]:g} {AB["LR"][1]:g}" stroke="{CORAL}" stroke-width="4" stroke-linecap="round" stroke-dasharray="5 4"/>'
       + ab_node("LRL", CORAL, 11) + bold(AB["LRL"][0] - 18, AB["LRL"][1] + 5, "✗", 17, CORAL, anchor="end"))
bt.append(g("pop", b_turns, bad))
bt.append(g("pop", b_q, badge(AB["L"][0] - 32, AB["L"][1] - 8, "?", LW, G, 13, 15) + badge(AB["R"][0] + 32, AB["R"][1] - 8, "?", LW, G, 13, 15)))
bt.append(readout(232, 46))
bt.append(swap_text(180, 261, [(0.5, "below the top", MUT), (b_left, "down the left side", LIME), (b_right, "down the right side", LIME),
                               (b_both, "both, or neither", LIME), (b_chain, "each side: a straight chain", LIME),
                               (b_turns, "no second turn ✗", CORAL), (b_q, "the best chain on each side?", LW)], fs=17))
figs["BelowTheTop"] = "\n".join(bt)

# ====================================================================== The obvious way: every node as the top
C = card("Try every node as the top")
e_each = at(C, "For each node")
e_left = at(C, "its left side")
e_right = at(C, "then its right side")
e_below = at(C, "below zero is left out")
e_add = at(C, "Add both chains")
e_ten = at(C, "At ten")
e_33 = at(C, "make thirty three")
e_six = at(C, "At minus six")
e_24 = at(C, "make twenty four")
e_best = at(C, "Ten is the best top")
EG = Geo(180, 36, 52, (80, 40), r=17, fs=14)
ORDER = ["", "L", "LL", "LR", "R", "RR"]           # the loop's order, parents first
CHIP_W, CHIP_X0, CHIP_Y = 54, 16, 162
ev = [g("fade", 0.2, tree_svg(T, EG))]


def chip(p, t, col=LW, ink=G):
    k = ORDER.index(p)
    x = CHIP_X0 + k * (CHIP_W + 2)
    return g("pop", t, f'<rect x="{x}" y="{CHIP_Y}" width="{CHIP_W}" height="46" rx="9" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'
                       + txt(x + CHIP_W / 2, CHIP_Y + 17, num(T[p]), 12, MUT, extra=' font-weight="600"')
                       + f'<rect x="{x + 5}" y="{CHIP_Y + 23}" width="{CHIP_W - 10}" height="18" rx="5" fill="{col}"/>'
                       + bold(x + CHIP_W / 2, CHIP_Y + 37, num(TABLE[p][2]), 14, ink))


def top_scene(p, t0, t1, chains, t_out):
    """Ring the top at t0; light each chain (list of paths) in turn; dim the dropped ones."""
    out = [flash(ring(*pos(p, EG), LW, 23, 3), t0, t_out, "pop")]
    for (paths, tt, col) in chains:
        for i, q in enumerate(paths):
            out.append(flash(edge(q, EG, col, 4) + node(T, q, EG, "path" if col == LIME else "bad"), tt + 0.25 * i, t_out))
    return "".join(out)


# phase A: eight as the top, during the general sentences
ev.append(top_scene("R", e_each + 0.2, None, [(["RR"], e_right + 0.3, CORAL)], e_add + 0.1))
ev.append(flash(empty_spot("R", "L", EG), e_left + 0.2, e_add + 0.1))
ev.append(flash(bold(pos("RR", EG)[0] + 26, pos("RR", EG)[1] + 5, "→ 0", 14, CORAL, anchor="start"), e_below, e_add + 0.1, "pop"))
ev.append(chip("R", e_add + 0.2))
# phase B: ten as the top
ev.append(top_scene("L", e_ten, None, [(["LL"], e_ten + 0.5, LIME), (["LR"], e_ten + 0.9, LIME)], e_six - 0.1))
ev.append(chip("L", e_33))
# phase C: minus six as the top: the left walk visits ten, eleven and twelve, the best chain is ten, twelve
visit = [g("out", e_six + 1.6, "".join(g("fade", e_six + 0.3 + 0.25 * i, ring(*pos(q, EG), MUT, 22, 2)) for i, q in enumerate(["L", "LL", "LR"])))]
ev.append("".join(visit))
ev.append(top_scene("", e_six, None, [(["L", "LR"], e_six + 1.0, LIME), (["R"], e_six + 1.6, LIME)], e_best - 0.1))
ev.append(chip("", e_24))
# the leaves, then the winner
for k, p in enumerate(["LL", "LR", "RR"]):
    ev.append(chip(p, e_24 + 0.6 + 0.2 * k))
xk = CHIP_X0 + ORDER.index("L") * (CHIP_W + 2)
ev.append(g("pop", e_best, f'<rect x="{xk - 3}" y="{CHIP_Y - 3}" width="{CHIP_W + 6}" height="52" rx="11" fill="none" stroke="{LIME}" stroke-width="3"/>'))
ev.append(g("fade", e_best, light_path(T, WIN, EG, [e_best, e_best + 0.2, e_best + 0.4])))
ev.append(readout(222, 60))
ev.append(swap_text(180, 247, [(0.5, "each node takes a turn as the top", MUT), (e_each, "top 8", LW), (e_left, "left side: empty, 0", LW),
                               (e_right, "right side: −3", CORAL), (e_below, "below zero: left out", CORAL), (e_add, "0 + 8 + 0 = 8", LW),
                               (e_ten, "top 10: chains 11 and 12", LW), (e_33, "11 + 10 + 12 = 33", LIME),
                               (e_six, "top −6: walk 10, 11, 12", LW), (e_six + 1.6, "chains 22 and 8", LW), (e_24, "22 − 6 + 8 = 24", LW),
                               (e_best, "best top: 10, sum 33 ✓", LIME)], fs=16))
ev.append(g("fade", e_six + 1.8, txt(180, 272, "a chain walk for every node", 12, MUT)))
figs["EveryTop"] = "\n".join(ev)

# ====================================================================== The cost of every top
C = card("The same chains are walked again")
w_ten = at(C, "When ten is the top")
w_visit = at(C, "visit eleven and twelve")
w_six = at(C, "When minus six")
w_again = at(C, "eleven and twelve again")
w_line = at(C, "In a tree shaped")
w_steps = at(C, "four hundred fifty million")
WG = Geo(180, 36, 52, (80, 40), r=17, fs=14)
wa = [g("fade", 0.2, tree_svg(T, WG))]


def count_badge(p, values, times, col_last=CORAL):
    x, y = pos(p, WG)
    x, y = x + 20, y - 16
    items = []
    for k, (v, t) in enumerate(zip(values, times)):
        col = col_last if v >= 2 else LW
        el = g("pop", t, badge(x, y, f"×{v}", col, INK if v >= 2 else G, 12, 12))
        if k + 1 < len(values):
            el = g("out", times[k + 1] - 0.05, el)
        items.append(el)
    return "".join(items)


wa.append(flash(ring(*pos("L", WG), LW, 23, 3), w_ten, w_six - 0.1, "pop"))
wa.append(flash(node(T, "LL", WG, "path") + node(T, "LR", WG, "path"), w_visit + 0.2, w_six - 0.1))
wa.append(flash(ring(*pos("", WG), LW, 23, 3), w_six, w_line - 0.1, "pop"))
wa.append(flash(node(T, "L", WG, "lw") + node(T, "LL", WG, "bad") + node(T, "LR", WG, "bad"), w_again - 0.6, w_line - 0.1))
wa.append(count_badge("LL", [1, 2], [w_visit + 0.3, w_again]))
wa.append(count_badge("LR", [1, 2], [w_visit + 0.5, w_again + 0.2]))
wa.append(count_badge("L", [1], [w_again - 0.6]))
# the line of thirty thousand nodes
LY = 186
wa.append(g("fade", w_line - 0.2, f'<rect x="8" y="{LY - 24}" width="344" height="124" rx="12" fill="{P}"/>'))
for i in range(9):
    x = 30 + i * 30
    wa.append(g("fade", w_line + 0.08 * i, (f'<path d="M{x - 30:g} {LY:g} L{x:g} {LY:g}" stroke="{MUT}" stroke-width="2"/>' if i else "")
                + f'<circle cx="{x}" cy="{LY}" r="8" fill="{LW}"/>'))
wa.append(g("fade", w_line + 0.8, bold(318, LY + 5, "…", 16, LW)))
wa.append(g("fade", w_line + 0.5, txt(180, LY + 30, "30,000 nodes in one line", 13, MUT)))
wa.append(g("fade", w_line + 1.0, txt(180, LY + 50, "each top walks every node below it", 13, MUT)))
wa.append(g("pop", w_steps, bold(180, LY + 80, f"{LINE_STEPS:,} steps", 18, CORAL)))
figs["WalkedAgain"] = "\n".join(wa)

# ====================================================================== The key idea: hand the chain up
C = card("Let each node hand its best chain up")
k_pat = at(C, "This is")
k_kids = at(C, "Visit the children first")
k_hand = at(C, "Each child hands up")
k_two = at(C, "two jobs")
k_top = at(C, "As a top")
k_keep = at(C, "keeps the best")
k_parent = at(C, "To its parent")
k_larger = at(C, "the larger chain")
KG = Geo(180, 100, 54, (80,), r=20, fs=16)
TEN = {"": 10, "L": 11, "R": 12}
ky = [pill(40, 8, 280, 32, "Coding Patterns, part 9", k_pat, fill=LIME, ink=G, stroke=LIME, fs=14)]
# the parent above, dashed
ky.append(g("fade", 0.2, f'<path d="M{KG.cx} {KG.y0 - 21} L{KG.cx} {KG.y0 - 48}" stroke="{MID}" stroke-width="2" stroke-dasharray="3 3"/>'
                         + txt(KG.cx + 24, KG.y0 - 40, "to its parent", 12, MUT, anchor="start")))
ky.append(g("fade", 0.2, tree_svg(TEN, KG)))
ky.append(g("fade", k_kids, node(TEN, "L", KG, "path") + node(TEN, "R", KG, "path")))
ky.append(carrier("L", KG, 11, k_hand + 0.2))
ky.append(carrier("R", KG, 12, k_hand + 0.6))
ky.append(readout(180, 110, d=k_two - 0.3))
ky.append(g("fade", k_two, txt(22, 199, "two jobs at each node", 13, MUT, anchor="start")))
ky.append(g("up", k_top, bold(22, 223, "1. as a top", 15, LIME, anchor="start") + bold(338, 223, "11 + 10 + 12 = 33", 15, LIME, anchor="end")))
ky.append(g("fade", k_keep, txt(338, 240, "keep the best so far", 13, MUT, anchor="end")))
ky.append(g("up", k_parent, bold(22, 264, "2. to its parent", 15, LW, anchor="start") + bold(338, 264, "10 + 12 = 22", 15, LW, anchor="end")))
ky.append(g("fade", k_larger, txt(338, 281, "itself plus the larger chain", 13, MUT, anchor="end")))
ky.append(g("pop", k_top + 0.4, ring(*pos("", KG), LIME, 26, 3)))
# twenty two rises out of ten toward the parent
up = walk2(badge(KG.cx, KG.y0 - 44, 22, LW, G, 13, 13), [(k_larger, 0, 44)])
ky.append(g("fade", k_larger, up))
figs["HandItUp"] = "\n".join(ky)

# ====================================================================== Why it works: one side, never both
C = card("Hand up one side, never both")
o_bend = at(C, "best bend")
o_if = at(C, "If ten handed")
o_join = at(C, "minus six would join")
o_three = at(C, "three branches meet")
o_fork = at(C, "That is a fork")
o_35 = at(C, "thirty five")
o_so = at(C, "So ten hands up")
o_22 = at(C, "twenty two")
OG = Geo(180, 46, 62, (80, 40), r=19, fs=15)
os_ = [g("fade", 0.2, tree_svg(T, OG))]
os_.append(light_path(T, WIN, OG, [o_bend + 0.2, o_bend + 0.5, o_bend + 0.8], t_out=o_so - 0.1))
# the bad hand-up: the whole bend, joined at minus six to eight
bad_body = (edge("L", OG, CORAL, 5) + edge("R", OG, CORAL, 5) + node(T, "", OG, "bad") + node(T, "R", OG, "bad")
            + node(T, "L", OG, "path"))
os_.append(flash(carrier("L", OG, 33, o_if + 0.2, CORAL, INK), 0, o_join))
os_.append(flash(bad_body, o_join, o_so - 0.1))
os_.append(flash(ring(*pos("L", OG), CORAL, 27, 3.5), o_three, o_so - 0.1, "pop"))
for k, q in enumerate(["LL", "LR", ""]):
    x0, y0 = pos("L", OG)
    x1, y1 = pos(q, OG)
    ux, uy = (x1 - x0), (y1 - y0)
    os_.append(flash(f'<path d="M{x0 + ux * 0.35:g} {y0 + uy * 0.35:g} L{x0 + ux * 0.62:g} {y0 + uy * 0.62:g}" stroke="{CORAL}" stroke-width="7" stroke-linecap="round"/>',
                     o_three + 0.2 + 0.2 * k, o_so - 0.1, "pop"))
os_.append(flash(bold(pos("L", OG)[0] - 34, pos("L", OG)[1] - 22, "fork ✗", 15, CORAL, anchor="end"), o_fork, o_so - 0.1, "pop"))
# the right hand-up: ten plus twelve
os_.append(g("fade", o_so, edge("L", OG, LIME, 5) + edge("LR", OG, LIME, 5) + node(T, "L", OG, "path") + node(T, "LR", OG, "path")))
os_.append(carrier("L", OG, 22, o_22))
os_.append(readout(232, 46))
os_.append(swap_text(180, 261, [(o_bend, "10's best bend: 11 + 10 + 12 = 33", LIME), (o_if, "hand all of it up?", CORAL),
                                (o_three, "three branches meet at 10", CORAL), (o_fork, "a fork, not a path ✗", CORAL),
                                (o_35, "it would claim 33 − 6 + 8 = 35 ✗", CORAL), (o_so, "hand up one side", LIME),
                                (o_22, "10 + 12 = 22 ✓", LIME)], fs=16))
figs["OneSide"] = "\n".join(os_)

# ====================================================================== Why it works: a chain below zero counts as zero
C = card("A chain below zero counts as zero")
z_hand = at(C, "Minus three hands up")
z_add = at(C, "Adding it would")
z_zero = at(C, "counts it as zero")
z_empty = at(C, "An empty spot")
z_never = at(C, "So a node never")
ZG = Geo(170, 60, 92, (0,), r=22, fs=17)
EIGHT = {"": 8, "R": -3}
zg = [g("fade", 0.2, f'<path d="M{ZG.cx - 40} {ZG.y0 - 44} L{ZG.cx - 12} {ZG.y0 - 18}" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>'
                     + txt(ZG.cx - 52, ZG.y0 - 40, "to −6", 13, MUT, anchor="end"))]
ZG.dxs = (56,)
zg.append(g("fade", 0.2, tree_svg(EIGHT, ZG)))
zg.append(flash(carrier("R", ZG, -3, z_hand + 0.3, CORAL, INK), 0, z_zero))
zg.append(g("fade", z_zero, badge(*rest_point("R", ZG), 0, LW, G)))
zg.append(g("fade", z_zero, node(EIGHT, "R", ZG, "dim")))
zg.append(g("fade", z_empty, empty_spot("", "L", Geo(ZG.cx, ZG.y0, 92, (56,), r=22), label=None)))
lx, ly = ZG.cx - 26, ZG.y0 + 44
zg.append(g("pop", z_empty + 0.4, badge(lx, ly, 0, LW, G)))
zg.append(readout(184, 54))
zg.append(swap_text(180, 217, [(z_hand, "−3 hands up −3", CORAL), (z_add, "8 + (−3) = 5, smaller ✗", CORAL),
                               (z_zero, "count it as 0: 8 stays 8 ✓", LIME), (z_empty, "an empty spot is 0 too", LW),
                               (z_never, "never take a chain that hurts", LIME)], fs=16))
zg.append(g("fade", z_never + 0.3, f'<rect x="40" y="250" width="280" height="36" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                                   + bold(180, 273, "max(gain(n.left), 0)", 15, LIME, code=True)))
figs["BelowZero"] = "\n".join(zg)


# ====================================================================== The walks
WG2 = Geo(180, 36, 60, (80, 40), r=19, fs=15)


def walk_scene(events, times, msgs, best_items, pre_done=(), pre_carriers=(), ring_from=None, extra=(), pre_open=(), under=()):
    """events from trace_gain, one time each. A ring follows the open call; each return settles the node,
    and its hand-up slides onto the link above it (lime, or coral when below zero)."""
    out = [g("fade", 0.2, tree_svg(T, WG2, {p: "done" for p in pre_done}))]
    out += list(under)
    out += list(pre_carriers)
    ring_pts, ring_t = [], []
    opened = {p: 0.0 for p in pre_open}
    for e, t in zip(events, times):
        p = e[1]
        if e[0] == "call":
            opened[p] = t
            out.append(flash(node(T, p, WG2, "path"), t, None))
            ring_pts.append(pos(p, WG2))
            ring_t.append(t)
        else:
            _, _, left, right, bend, up, best = e
            t_in = opened.pop(p)
            out.append(g("fade", t + 0.35, node(T, p, WG2, "done")))
            if p:
                col, ink = (LIME, G) if up >= 0 else (CORAL, INK)
                out.append(carrier(p, WG2, up, t + 0.4, col, ink))
            parent = p[:-1] if p else None
            if parent is not None and parent in opened:
                ring_pts.append(pos(parent, WG2))
                ring_t.append(t + 0.9)
    start = ring_pts[0] if ring_from is None else ring_from
    pts = ([start] if ring_from is not None else []) + ring_pts
    ts = ([ring_t[0] - 0.4] if ring_from is not None else []) + ring_t
    ts = increasing(ts, 0.3)
    out.append(flash(walk(ring(*pts[-1], LW, 25, 3), pts, ts[1:]), ts[0] - 0.1))
    out += list(extra)
    out.append(readout(204, 40))
    out.append(swap_text(180, 230, msgs, fs=16))
    out.append(readout(250, 38))
    out.append(txt(22, 274, "best so far", 14, MUT, anchor="start", cls="fade", d=0.3))
    out.append(swap_text(300, 275, best_items, fs=18))
    return "\n".join(out)


# ----- walk 1: the left side -----
C = card("The left side settles first")
a_m6 = at(C, "Call minus six")
a_ten = at(C, "then ten")
a_11 = at(C, "then eleven")
a_leaf = at(C, "Eleven is a leaf")
a_makes11 = at(C, "makes eleven")
a_bsf = at(C, "the best so far")
a_hand11 = at(C, "It hands up eleven")
a_12 = at(C, "Twelve makes twelve")
a_newbest1 = at(C, "the new best", nth=1)
a_back = at(C, "Back at ten")
a_chains = at(C, "the chains are")
a_astop = at(C, "As a top, ten")
a_33 = at(C, "thirty three")
a_hand22 = at(C, "It hands up ten")
a_22 = at(C, "twenty two")
LEFT_EV = TRACE[:7]
assert [e[:2] for e in LEFT_EV] == [("call", ""), ("call", "L"), ("call", "LL"), ("return", "LL"), ("call", "LR"), ("return", "LR"), ("return", "L")]
lt = increasing([a_m6, a_ten, a_11, a_hand11 - 0.4, a_12 - 0.1, a_12 + 0.9, a_hand22 - 0.4], 0.4)
msgs = [(0.4, "start at the top node", MUT), (a_m6, "call −6", LW), (a_ten, "call 10", LW), (a_11, "call 11", LW),
        (a_leaf, "11 is a leaf", LW), (a_makes11, "as a top: 0 + 11 + 0 = 11", LIME), (a_hand11, "11 hands up 11", LIME),
        (a_12, "call 12: as a top, 12", LIME), (a_back, "back at 10", LW), (a_chains, "chains 11 and 12", LW),
        (a_astop, "as a top: 11 + 10 + 12 = 33", LIME), (a_hand22, "hand up 10 + 12 = 22", LW)]
best1 = [(0.4, "−6", MUT), (a_bsf, "11", LIME), (a_newbest1, "12", LIME), (a_33, "33", LIME)]
win_edges = g("out", a_hand22 + 0.2, g("fade", a_33, edge("LL", WG2, LIME, 5) + edge("LR", WG2, LIME, 5)))
win_nodes = g("out", a_hand22 + 0.2, g("fade", a_33, node(T, "LL", WG2, "path") + node(T, "LR", WG2, "path")))
figs["WalkLeft"] = walk_scene(LEFT_EV, lt, msgs, best1, under=[win_edges], extra=[win_nodes])
assert RET["LL"][3] == 11 and RET["LR"][3] == 12

# ----- walk 2: the right side and the top node -----
C = card("Then the right side, and the top node")
b_calls8 = at(C, "Minus six calls eight")
b_m3 = at(C, "then minus three")
b_makes = at(C, "Minus three makes")
b_hands = at(C, "and hands it up")
b_counts = at(C, "Eight counts it")
b_astop = at(C, "so as a top")
b_hand8 = at(C, "It hands up eight")
b_at = at(C, "At minus six")
b_24 = at(C, "make twenty four")
b_stays = at(C, "Thirty three stays")
RIGHT_EV = TRACE[7:]
assert [e[:2] for e in RIGHT_EV] == [("call", "R"), ("call", "RR"), ("return", "RR"), ("return", "R"), ("return", "")]
rt = increasing([b_calls8, b_m3, b_hands - 0.4, b_hand8 - 0.4, b_at + 0.3], 0.4)
# twenty two already rests on ten's link, from walk 1
pre = [badge(*rest_point("L", WG2), 22, LIME, G)]
zero_swap = g("fade", b_counts, badge(*rest_point("RR", WG2), 0, LW, G) + node(T, "RR", WG2, "dim"))
whole = g("fade", b_24, edge("LR", WG2, LW, 4) + edge("L", WG2, LW, 4) + edge("R", WG2, LW, 4)
          + node(T, "LR", WG2, "done") + node(T, "L", WG2, "done") + node(T, "R", WG2, "done") + node(T, "", WG2, "lw"))
whole = g("out", b_stays - 0.1, whole)
stays = g("fade", b_stays, edge("LL", WG2, LIME, 5) + edge("LR", WG2, LIME, 5))
stays_nodes = g("fade", b_stays, node(T, "LL", WG2, "path") + node(T, "LR", WG2, "path") + node(T, "L", WG2, "path"))
msgs2 = [(0.4, "left side done: it handed up 22", MUT), (b_calls8, "call 8", LW), (b_m3, "call −3", LW),
         (b_makes, "as a top: −3, not better", LW), (b_hands, "−3 hands up −3", CORAL), (b_counts, "8 counts −3 as 0", LIME),
         (b_astop, "as a top: 0 + 8 + 0 = 8", LW), (b_hand8, "8 hands up 8", LIME), (b_at, "back at −6", LW),
         (b_24, "22 − 6 + 8 = 24, less than 33", LW), (b_stays, "the answer is 33 ✓", LIME)]
best2 = [(0.4, "33", LIME)]
figs["WalkRight"] = walk_scene(RIGHT_EV, rt, msgs2, best2, pre_done=("L", "LL", "LR"), pre_carriers=pre,
                               ring_from=pos("", WG2), extra=[zero_swap, stays_nodes], under=[whole, stays], pre_open=("",))
# the root starts open in walk 2: light it from the start
figs["WalkRight"] = figs["WalkRight"].replace(tree_svg(T, WG2, {p: "done" for p in ("L", "LL", "LR")}),
                                              tree_svg(T, WG2, {"L": "done", "LL": "done", "LR": "done", "": "path"}), 1)
assert RET["RR"][3] == -3 and RET["R"][2] == 8 and RET[""][2] == 24

# ====================================================================== Watch out: start the best at a real path
C = card("Start the best at a real path")
x_take = at(C, "Take minus eight")
x_neg = at(C, "Every path is negative")
x_alone = at(C, "minus three alone")
x_zero = at(C, "Start the best at zero")
x_beats = at(C, "no path ever beats it")
x_ret = at(C, "You return zero")
x_root = at(C, "Start at the root's")
WT = {"": -8, "L": -3, "R": -5}
XG = Geo(180, 34, 54, (64,), r=19, fs=15)
wo = [g("up", x_take, tree_svg(WT, XG))]
wo.append(g("pop", x_alone, ring(*pos("L", XG), LIME, 25, 3) + bold(pos("L", XG)[0] - 32, pos("L", XG)[1] + 5, "best", 13, LIME, anchor="end")))
wo.append(g("fade", x_neg, txt(180, 124, "every path sum is below zero", 13, MUT)))


def wo_panel(x, title, d, col):
    return g("up", d, f'<rect x="{x}" y="136" width="168" height="150" rx="12" fill="{P}" stroke="{col}" stroke-width="1.5"/>'
                      + bold(x + 84, 162, title, 14, col, code=True))


wo.append(wo_panel(8, "best = 0", x_zero, CORAL))
wo.append(wo_panel(184, "best = root.val", x_root, LIME))
# left: each bend loses to zero
bends = [("−3", "≤ 0"), ("−5", "≤ 0"), ("−8 + …", "≤ 0")]
for k, (a, b) in enumerate(bends):
    wo.append(g("fade", x_beats + 0.3 * k, txt(92, 190 + 20 * k, f"{a} {b}", 13, MUT)))
wo.append(g("pop", x_ret, bold(92, 270, "returns 0 ✗", 15, CORAL)))
wo.append(g("fade", x_ret + 0.6, txt(92, 252, "a path with no nodes", 12, CORAL)))
wo.append(swap_text(268, 200, [(x_root + 0.3, "best: −8", LW), (x_root + 1.0, "best: −3", LIME)], fs=15))
wo.append(g("pop", x_root + 1.5, bold(268, 270, "returns −3 ✓", 15, LIME)))
figs["WatchOut"] = "\n".join(wo)

# ====================================================================== The code
C = card("Two jobs in one small function")
c_start = at(C, "Start the best")
c_empty = at(C, "An empty spot")
c_ask = at(C, "Ask both children")
c_rec = at(C, "Record the bend")
c_hand = at(C, "Then hand up")
c_end = end_of(C)
KW = {"def", "return", "if", "is", "None", "nonlocal", "max"}
SRC = open(os.path.join(HERE, "solution.py")).read()


def source_lines(func):
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    return [l for l in body if l.strip()]


def colour_line(l):
    parts = []
    for tok in re.split(r"(\W)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in {"def", "return", "if", "is", "None", "nonlocal"} else LW
        if parts and (parts[-1][1] == col or not tok.strip()):
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return parts


CODE = source_lines("max_path_sum")
assert len(CODE) == 12, CODE
LH, Y0, IND = 21, 8, 15
cw = [f'<rect x="8" y="{Y0}" width="344" height="{36 + 11 * LH + 12}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      f'<circle cx="26" cy="{Y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{Y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{Y0 + 16}" r="4" fill="{LIME}"/>']
assert Y0 + 36 + 11 * LH + 12 <= 292


def hl(idxs, t_in, t_out=None):
    out = []
    for i in idxs:
        y = Y0 + 38 + i * LH
        out.append(f'<rect x="14" y="{y - 15}" width="332" height="{LH - 1}" rx="4" fill="{MID}"/>')
    return flash("".join(out), t_in, t_out)


cw.append(hl([1], c_start, c_empty - 0.1))
cw.append(hl([4, 5], c_empty, c_ask - 0.1))
cw.append(hl([6, 7], c_ask, c_rec - 0.1))
cw.append(hl([8], c_rec, c_hand - 0.1))
cw.append(hl([9], c_hand, c_end + 0.8))
for i, l in enumerate(CODE):
    ind = (len(l) - len(l.lstrip())) // 4
    parts = colour_line(l)
    n = len(l.strip())
    x = 20 + IND * ind
    assert x + n * 13 * 0.6 <= 348, (l, x + n * 7.8)
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
    cw.append(f'<text class="fade code" style="--d:{0.2 + 0.1 * i:.2f}s" x="{x}" y="{Y0 + 38 + i * LH}" font-size="13" fill="{LW}">{spans}</text>')
figs["Code"] = "\n".join(cw)

# ====================================================================== The cost
C = card("From millions of steps")
s_line = at(C, "On a line")
s_450 = at(C, "four hundred fifty million")
s_one = at(C, "One pass visits")
s_30 = at(C, "so thirty thousand")
s_stack = at(C, "The calls stack")
s_deep = at(C, "too deep")
s_raise = at(C, "raise it first")
co = [g("fade", s_line - 0.2, bold(180, 26, "one line of 30,000 nodes", 15, LW))]
co.append(txt(16, 58, "every node as the top", 13, MUT, anchor="start", cls="fade", d=s_line))
co.append(f'<rect class="grow" style="--d:{s_450 - 0.4:.2f}s" x="16" y="66" width="328" height="24" rx="5" fill="{CORAL}"/>')
co.append(bold(344, 110, f"{LINE_STEPS:,} steps", 15, CORAL, anchor="end", cls="fade", d=s_450))
co.append(txt(16, 136, "one pass", 13, MUT, anchor="start", cls="fade", d=s_one))
w_one = max(328 * LINE_N / LINE_STEPS, 3)
co.append(f'<rect class="grow" style="--d:{s_one + 0.2:.2f}s" x="16" y="144" width="{w_one:.1f}" height="24" rx="2" fill="{LIME}"/>')
co.append(bold(30, 161, "30,000 visits", 15, LIME, anchor="start", cls="fade", d=s_30))
co.append(txt(344, 186, "to scale: the one-pass bar is a sliver", 12, MUT, anchor="end", cls="fade", d=s_30 + 0.6))
co.append(readout(200, 88, d=s_stack - 0.3))
co.append(g("fade", s_stack, txt(22, 224, "open calls at the deepest point", 13, MUT, anchor="start") + bold(338, 224, "30,000", 15, LW, anchor="end")))
co.append(g("fade", s_deep, txt(22, 248, "Python's default limit", 13, MUT, anchor="start") + bold(338, 248, "too deep ✗", 15, CORAL, anchor="end")))
co.append(g("pop", s_raise, bold(180, 276, "sys.setrecursionlimit(100_000)", 14, LIME, code=True)))
figs["Cost"] = "\n".join(co)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body and "None" not in body.replace(">None<", "").replace("None:", "").replace("None<", ""), name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the card must match the tested file line for line
shown = [l for l in CODE]
src_block = source_lines("max_path_sum")
assert shown == src_block
for l in CODE:
    assert l in SRC.split("\n"), l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
