"""Generate the lc-diameter-of-binary-tree short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-diameter-of-binary-tree/figures.py src/components/shorts/figures/lc-diameter-of-binary-tree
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
from solution import (EXAMPLE, all_nodes, build, chain, depth, diameter, diameter_pass_both,  # noqa: E402
                      diameter_root_only, every_top_table, example, measure_steps_line, measure_visits, trace)

OUT = sys.argv[1]
SLUG = "lc-diameter-of-binary-tree"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example tree and every number the cards state ----------
EX = example()
NODES = {n.val: n for n in all_nodes(EX)}
PARENT = {kid.val: n.val for n in NODES.values() for kid in (n.left, n.right) if kid}


def inorder(n):
    return inorder(n.left) + [n.val] + inorder(n.right) if n else []


INORDER = {v: i for i, v in enumerate(inorder(EX))}


def level(v):
    return 0 if v not in PARENT else 1 + level(PARENT[v])


LEVEL = {v: level(v) for v in NODES}
VALS = [n.val for n in all_nodes(EX)]
assert VALS == [50, 30, 20, 10, 90, 40, 60, 70, 80] and len(NODES) == 9
assert diameter(EX) == 6 and diameter_root_only(EX) == 5 and diameter_pass_both(EX) == 8
PATH6 = [90, 10, 20, 30, 40, 60, 70]       # the longest path
PATH5 = [90, 10, 20, 30, 50, 80]           # the longest path through the root
PATH3 = [80, 50, 30, 40]
LEFT30, RIGHT30 = [30, 20, 10, 90], [30, 40, 60, 70]
for p in (PATH6, PATH5, PATH3, LEFT30, RIGHT30):
    assert all(PARENT.get(a) == b or PARENT.get(b) == a for a, b in zip(p, p[1:])), p
assert (len(PATH6) - 1, len(PATH5) - 1, len(PATH3) - 1) == (6, 5, 3)
assert (depth(NODES[30].left), depth(NODES[30].right), depth(NODES[50].left), depth(NODES[50].right)) == (3, 3, 4, 1)
TABLE = every_top_table(EX)
assert TABLE[:3] == [(50, 4, 1, 5), (30, 3, 3, 6), (20, 2, 0, 2)]
assert measure_visits(EX)[90] == 4
LINE_N = 10_000
LINE_STEPS = measure_steps_line(LINE_N)
PAIRS = LINE_N * (LINE_N - 1) // 2
assert LINE_STEPS == PAIRS == 49_995_000
assert diameter(build([40])) == 0 and diameter(chain(4)) == 3 and diameter(build([1, 2])) == 1
TRACE = trace(EX)
RET = {e[1]: e[2:] for e in TRACE if e[0] == "return"}
assert RET[30] == (3, 3, 6, 4, 6) and RET[50] == (4, 1, 5, 5, 6)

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


# ---------- helpers (from the two-pointers, tree-dfs and max depth templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def life(body, t_in, t_out=None, cls="fade"):
    el = g(cls, t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk2(inner, hops):
    """hops: (time, dx, dy). Each layer slides from its offset to its place; the first layer is outermost."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def swap_text(x, y, items, fs=15, anchor="middle", min_gap=0.55):
    """items: (time, text, colour). Each shows until the next starts. A message with less than min_gap
    before the next one is dropped, because the next one says it."""
    items = [it for k, it in enumerate(items) if k + 1 == len(items) or items[k + 1][0] - it[0] >= min_gap]
    parts = []
    for k, (t, s, col) in enumerate(items):
        assert len(s) * fs * 0.58 < 336, s
        el = (f'<text class="fade" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" '
              f'font-size="{fs}" font-weight="600" fill="{col}">{esc(s)}</text>')
        if k + 1 < len(items):
            el = g("out", items[k + 1][0] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)


def readout(y=248, h=42, d=0.2):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'


def pill(x, y, w, h, text, d, fill=P, ink=LIME, stroke=LIME, fs=13):
    return g("pop", d, f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{h / 2:g}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
                       f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(text)}</text>')


# ---------- tree drawing ----------
def layout(y0, dy, x0=26, dx=38):
    return {v: (x0 + dx * INORDER[v], y0 + dy * LEVEL[v]) for v in NODES}


BIG = layout(32, 47)     # levels at y 32, 79, 126, 173, 220
R = 17
STATE = {"on": (LW, G), "path": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK)}


def node(v, state="on", pos=BIG, r=R, fs=15):
    x, y = pos[v]
    fill, ink = STATE[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')


def ends(a, b):
    """(child, parent) of the link between a and b."""
    return (a, b) if PARENT.get(a) == b else (b, a)


def edge(a, b, color=MUT, w=2, cls="", d=None, pos=BIG, dash=""):
    """The link from a to b, drawn starting at a."""
    ends(a, b)
    (x1, y1), (x2, y2) = pos[a], pos[b]
    at_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    if cls == "draw":
        at_ += ' pathLength="1"'
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path{at_} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{ds}/>'


def base_edges():
    return "\n".join(edge(p, c) for c, p in PARENT.items())


def base_nodes():
    return "\n".join(node(v) for v in VALS)


def mid(a, b, u=0.5):
    (x1, y1), (x2, y2) = BIG[a], BIG[b]
    return x1 + (x2 - x1) * u, y1 + (y2 - y1) * u


def badge(x, y, v, fill=LIME, ink=G, r=9.5, fs=12):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{G}" stroke-width="1.5"/>'
            f'<text x="{x:.1f}" y="{y + fs * 0.36:.1f}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')


def lit_path(path, times, t_out=None, color=LIME, state="path", numbers=True, w=5):
    """A path lighting up link by link. times[0] lights the first node, times[k] draws link k.
    Returns (edges, nodes and numbers): edges go under the base nodes, the rest above them."""
    under, over = [], []

    def wrap(el):
        return el if t_out is None else g("out", t_out, el)

    over.append(wrap(g("fade", times[0], node(path[0], state))))
    for k, (a, b) in enumerate(zip(path, path[1:]), 1):
        t = times[k]
        under.append(wrap(edge(a, b, color, w, "draw", t - 0.25)))
        over.append(wrap(g("fade", t, node(b, state))))
        if numbers:
            x, y = mid(a, b)
            over.append(wrap(g("pop", t, badge(x, y, k, LW if color == LIME else color, G))))
    return under, over


def scene(under=(), over=()):
    return [base_edges()] + list(under) + [base_nodes()] + list(over)


def ring(v, color=LW, r=R + 6, w=3, dash=""):
    x, y = BIG[v]
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"{ds}/>'


figs = {}

# ====================================================================== Cover
under, over = lit_path(PATH6, [0.5 + 0.35 * k for k in range(7)])
cov = scene(under, over)
cov.append(g("pop", 3.0, f'<rect x="70" y="250" width="220" height="40" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                         f'<text x="180" y="276" text-anchor="middle" font-size="17" font-weight="600" fill="{LIME}">longest path: 6 links</text>'))
figs["Cover"] = "\n".join(cov)

# ====================================================================== The problem: nodes, links, paths
C = card("Find the longest path between")
p_two, p_links, p_path, p_len, p_from = (at(C, "at most two children"), at(C, "are links"), at(C, "a path goes"),
                                         at(C, "its length"), at(C, "from eighty to forty"))
p_three = at(C, "three links")
times = [p_from, p_from + 0.55, p_from + 1.15, max(p_three, p_from + 1.75)]
under, over = lit_path(PATH3, times)
pr_under = [g("out", p_links - 0.3, g("fade", p_two, edge(30, 20, LIME, 5) + edge(30, 40, LIME, 5)))]
pr_under.append(g("out", p_path, g("fade", p_links, edge(10, 90, LIME, 5))))
pr = scene(pr_under + under, over)
pr.append(g("out", p_links - 0.3, g("fade", p_two, ring(30, LIME))))
pr.append(bold(BIG[20][0] - 28, BIG[20][1] - 2, "node", 13, LIME, anchor="end", cls="fade", d=1.0))
pr.append(bold(mid(10, 90)[0] + 14, mid(10, 90)[1] + 12, "link", 13, LIME, anchor="start", cls="fade", d=p_links))
pr.append(readout())
pr.append(swap_text(180, 275, [(p_two, "node 30 has two children", MUT), (p_links, "the lines are links", LW),
                               (p_path, "a path: link after link", LW), (p_len, "length = number of links", LW),
                               (times[1], "80 to 40: 1 link", LW), (times[2], "80 to 40: 2 links", LW),
                               (times[3], "80 to 40: 3 links", LIME)], fs=16, min_gap=0.4))
figs["TheProblem"] = "\n".join(pr)

# ====================================================================== The longest path can skip the root
C = card("The longest path can skip")
s_root, s_thru, s_five, s_but, s_never, s_ans = (at(C, "called the root"), at(C, "from ninety to eighty"), at(C, "five links"),
                                                 at(C, "but ninety"), at(C, "never visits"), at(C, "answer here is six"))
t5 = spread(s_thru, max(s_five + 0.3, s_thru + 1.8), 6)
under5, over5 = lit_path(PATH5, t5, t_out=s_but - 0.1, color=LW, state="path")
t6 = spread(s_but + 0.2, max(at(C, "six links"), s_but + 2.0), 7)
under6, over6 = lit_path(PATH6, t6)
sk = scene(under5 + under6, over5 + over6)
sk.append(bold(BIG[50][0] - 24, BIG[50][1] - 8, "root", 13, LIME, anchor="end", cls="fade", d=s_root))
sk.append(g("fade", s_never, ring(50, CORAL, dash="6 4")))
sk.append(bold(BIG[50][0] + 4, BIG[50][1] + 42, "skipped", 13, CORAL, anchor="end", cls="fade", d=s_never + 0.2))
sk.append(readout())
sk.append(swap_text(180, 275, [(t5[0], "through the root: 90 to 80", LW), (t5[-1], "through the root: 5 links", LW),
                               (t6[0], "90 to 70, below the root", LW), (t6[-1], "90 to 70: 6 links", LIME),
                               (s_ans, "answer: 6 ✓", LIME)], fs=16, min_gap=0.4))
figs["SkipsTheRoot"] = "\n".join(sk)

# ====================================================================== The rules
C = card("Up to ten thousand nodes")
r_one, r_zero, r_names, r_ten, r_pairs, r_slow = (at(C, "at least one node"), at(C, "answer is zero"), at(C, "only names"),
                                                  at(C, "ten thousand nodes make"), at(C, "fifty million pairs"), at(C, "far too slow"))
ru = [pill(96, 8, 168, 28, "1 to 10,000 nodes", r_one)]


def small(x, y, v, r=12, fill=LW, ink=G, fs=12):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + 4.3:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')


def panel(x, title, d, body, foot, d_foot):
    return (g("up", d, f'<rect x="{x}" y="46" width="108" height="128" rx="12" fill="{P}"/>'
                       f'<text x="{x + 54}" y="68" text-anchor="middle" font-size="13" font-weight="600" fill="{LW}">{esc(title)}</text>{body}')
            + bold(x + 54, 164, foot, 15, LIME, cls="pop", d=d_foot))


one_body = small(62, 112, 40, r=16, fs=14)
line_body = "".join(f'<path d="M{150 + 22 * i} {84 + 18 * i} L{172 + 22 * i} {102 + 18 * i}" stroke="{MUT}" stroke-width="2"/>' for i in range(3))
line_body += "".join(small(150 + 22 * i, 84 + 18 * i, v, r=10) for i, v in enumerate((1, 2, 3, 4)))


def pair(y, a, b):
    return f'<path d="M286 {y} L320 {y + 20}" stroke="{MUT}" stroke-width="2"/>' + small(286, y, a) + small(320, y + 20, b)


names_body = pair(88, 7, 9) + pair(118, -5, 80)
ru += [panel(8, "one node", r_one + 0.4, one_body, "0 links", r_zero),
       panel(126, "a line of 4", r_one + 0.8, line_body, "3 links", r_zero + 0.5),
       panel(244, "names only", r_names - 0.3, names_body, "1 link each", r_names + 0.4)]
BX, BW = 8, 344
ru.append(txt(BX + 4, 200, "nodes", 13, MUT, anchor="start", cls="fade", d=r_ten))
ru.append(f'<rect class="grow" style="--d:{r_ten:.2f}s" x="{BX}" y="208" width="3" height="18" rx="1.5" fill="{LIME}"/>')
ru.append(bold(BX + 12, 222, f"{LINE_N:,}", 14, LIME, anchor="start", cls="fade", d=r_ten + 0.4))
ru.append(txt(BX + 4, 248, "pairs of ends", 13, MUT, anchor="start", cls="fade", d=r_pairs - 0.2))
ru.append(f'<rect class="grow" style="--d:{r_pairs:.2f}s" x="{BX}" y="256" width="{BW}" height="24" rx="6" fill="{CORAL}"/>')
ru.append(bold(BX + BW - 10, 273, f"{PAIRS:,}", 15, INK, anchor="end", cls="fade", d=r_pairs + 0.7))
ru.append(bold(BX + 10, 273, "too slow", 14, INK, anchor="start", cls="fade", d=r_slow))
figs["TheRules"] = "\n".join(ru)

# ====================================================================== Think first: where does a path turn?
C = card("Where does a path turn")
a_follow, a_climb, a_down, a_from, a_turn, a_call, a_every = (
    at(C, "follow any path"), at(C, "climbs to one"), at(C, "heads back down"), at(C, "the path from ninety"),
    at(C, "turns at thirty"), at(C, "call that node"), at(C, "every path has"))
# the dot climbs while "climbs ... heads back down" is said, three links up and three down
up_t = spread(a_climb, a_down - 0.5, 3)
down_t = spread(a_down, max(a_from + 0.6, a_down + 1.2), 3)
hop_t = up_t + down_t
under, over = [], [g("fade", a_follow, node(90, "path"))]
for k, (a, b) in enumerate(zip(PATH6, PATH6[1:])):
    under.append(edge(a, b, LIME, 5, "draw", hop_t[k]))
    over.append(g("fade", hop_t[k] + 0.3, node(b, "path")))
ta = scene(under, over)
dot = f'<circle cx="{BIG[70][0]:g}" cy="{BIG[70][1]:g}" r="{R + 6}" fill="none" stroke="{LW}" stroke-width="3"/>'
hops = [(hop_t[k], BIG[a][0] - BIG[b][0], BIG[a][1] - BIG[b][1]) for k, (a, b) in enumerate(zip(PATH6, PATH6[1:]))]
ta.append(g("out", a_turn - 0.4, g("fade", a_follow, walk2(dot, hops))))
ta.append(g("pop", a_turn, ring(30, CORAL, R + 6, 4)))
ta.append(bold(BIG[30][0] - 2, BIG[30][1] - 31, "top", 15, CORAL, cls="pop", d=a_call))
ta.append(bold(40, 130, "up ↗", 14, LIME, cls="fade", d=up_t[1]))
ta.append(bold(264, 130, "down ↘", 14, LIME, cls="fade", d=down_t[1]))
ta.append(readout())
ta.append(swap_text(180, 275, [(a_follow, "start at 90", LW), (a_climb, "up, link by link", LW), (a_down, "then down", LW),
                               (a_turn, "90 to 70 turns at 30", LW), (a_call, "30 is the top of this path", LIME),
                               (a_every, "every path has exactly one top", LIME)], fs=16, min_gap=0.5))
figs["TurnAround"] = "\n".join(ta)

# ====================================================================== Think first: how far from the top?
C = card("How far can a path reach")
h_below, h_noturn, h_side, h_gives, h_top, h_need = (at(C, "below its top"), at(C, "no more turns"), at(C, "a side that goes"),
                                                     at(C, "gives three links"), at(C, "counting the link"), at(C, "so what do you"))
t3 = [h_side, h_side + 0.6, h_side + 1.2, max(h_gives + 0.2, h_side + 1.8)]
under, over = [], []
under.append(g("out", h_side - 0.3, g("fade", h_below, "".join(edge(a, b, LW, 4) for p in (LEFT30, RIGHT30) for a, b in zip(p, p[1:])))))
u3, o3 = lit_path(LEFT30, t3)
under += u3
over += o3
rd = scene(under, over)
rd.append(g("fade", 0.5, ring(30, CORAL, R + 6, 4)))
rd.append(bold(BIG[30][0] - 2, BIG[30][1] - 31, "top", 15, CORAL, cls="fade", d=0.5))
rd.append(bold(44, 112, "3 deep", 15, LIME, cls="pop", d=t3[-1]))
rd.append(bold(44, 130, "3 links", 13, LW, cls="fade", d=t3[-1] + 0.2))
rd.append(g("pop", h_need, ring(40, LW, R + 6, 3, "5 4")))
rd.append(bold(262, 126, "? deep", 16, LW, cls="pop", d=h_need + 0.3))
rd.append(readout())
rd.append(swap_text(180, 275, [(h_below, "below the top: a side, or both", LW), (h_noturn, "straight down, no turns", LW),
                               (t3[1], "1 link", LW), (t3[2], "2 links", LW), (t3[3], "3 nodes deep = 3 links", LIME),
                               (h_need, "what matters on each side?", LW)], fs=16, min_gap=0.5))
figs["ReachDown"] = "\n".join(rd)

# ====================================================================== The obvious way: every node as the top
C = card("Try every node as the top")
e_each, e_add, e_50, e_30, e_20, e_all, e_keep = (at(C, "for each node"), at(C, "add the two"), at(C, "at fifty"), at(C, "at thirty"),
                                                  at(C, "at twenty"), at(C, "check every node"), at(C, "keep the biggest"))
rest = spread(e_all, max(e_keep - 0.7, e_all + 2.1), 6)
t_fin = max(e_keep, rest[-1] + 0.6)          # the answer lights only after the last top has been shown
top_t = [e_50, e_30, e_20] + rest
assert len(top_t) == len(TABLE)
sum_t = [at(C, "makes five"), at(C, "makes six"), at(C, "makes two")] + [t + 0.15 for t in rest]


def deepest(n):
    out = []
    while n:
        out.append(n.val)
        n = max((k for k in (n.left, n.right) if k), key=depth, default=None)
    return out


under, over = [], []
for i, (v, left, right, through) in enumerate(TABLE):
    t_in, t_out = top_t[i], top_t[i + 1] - (0.3 if i < 3 else 0.12) if i + 1 < len(TABLE) else t_fin - 0.2
    assert t_out > t_in, (v, t_in, t_out)
    n = NODES[v]
    for kid in (n.left, n.right):
        if not kid:
            continue
        path = [v] + deepest(kid)
        under.append(g("out", t_out, g("fade", t_in, "".join(edge(a, b, LIME, 5) for a, b in zip(path, path[1:])))))
        over.append(g("out", t_out, g("fade", t_in, "".join(node(x, "path") for x in path[1:]))))
    over.append(g("out", t_out, g("fade", t_in, ring(v, CORAL, R + 6, 4))))
u6, o6 = lit_path(PATH6, [t_fin + 0.1 * k for k in range(7)], numbers=False)
under += u6
over += o6
ev = scene(under, over)
ev.append(g("fade", t_fin, ring(30, CORAL, R + 6, 4)))
# best so far
ev.append(f'<rect x="8" y="10" width="92" height="56" rx="10" fill="{P}"/>')
ev.append(txt(54, 29, "best", 13, MUT, extra=' font-weight="600"'))
bests, cur = [(0.2, "0", LW)], 0
for i, row in enumerate(TABLE):
    if row[3] > cur:
        cur = row[3]
        bests.append((sum_t[i], str(cur), LIME))
assert [b[1] for b in bests] == ["0", "5", "6"]
ev.append(swap_text(54, 56, bests, fs=24))
ev.append(readout())
msgs = [(e_each, "left depth + right depth", MUT)]
for i, (v, left, right, through) in enumerate(TABLE[:3]):
    msgs.append((sum_t[i] - 0.5, f"top {v}: {left} + {right} = {through}", LW))
assert all(row[3] <= 2 for row in TABLE[3:])
msgs.append((rest[0], "then every other node: 2 at most", LW))
msgs.append((t_fin, "the biggest: 6 links", LIME))
ev.append(swap_text(180, 275, msgs, fs=17, min_gap=0.35))
figs["EveryTop"] = "\n".join(ev)

# ====================================================================== The cost: measured again and again
C = card("The same sides are measured")
m_50, m_30, m_20, m_10, m_line, m_mil = (at(C, "below fifty"), at(C, "below thirty"), at(C, "so does twenty"), at(C, "so does ten"),
                                         at(C, "one long line"), at(C, "fifty million steps"))
ma = []
tops = [(50, m_50), (30, m_30), (20, m_20), (10, m_10)]
for k, (top, t) in enumerate(tops):
    path = [90]
    while path[-1] != top:
        path.append(PARENT[path[-1]])
    path = path[::-1]
    t_next = tops[k + 1][1] - 0.3 if k < 3 else m_line - 0.3
    lit = "".join(edge(a, b, CORAL, 5) for a, b in zip(path, path[1:]))
    over_ = "".join(node(x, "bad") for x in path[1:])
    ma.append(g("out", t_next, g("fade", t, lit + over_)))
    ma.append(g("out", t_next, g("fade", t, ring(top, LW))))
    # a walker goes down from the top to ninety
    w = f'<circle cx="{BIG[90][0]:g}" cy="{BIG[90][1]:g}" r="{R + 5}" fill="none" stroke="{LW}" stroke-width="2.5"/>'
    step = 0.9 / max(1, len(path) - 1)
    hops = [(t + 0.2 + step * j, BIG[a][0] - BIG[b][0], BIG[a][1] - BIG[b][1]) for j, (a, b) in enumerate(zip(path, path[1:]))]
    ma.append(g("out", t_next, g("fade", t, walk2(w, hops))))
assert len(tops) == measure_visits(EX)[90]
ma.append(f'<rect class="fade" style="--d:{m_50:.2f}s" x="66" y="204" width="150" height="34" rx="10" fill="{P}"/>')
ma.append(swap_text(141, 226, [(t + 1.1, f"90 measured {k}×", CORAL) for k, (_, t) in enumerate(tops, 1)], fs=15))
# the small tree leaves, and a long line takes its place: how far each top walks, to scale
small_tree = "\n".join(scene() + ma)
ln = [bold(180, 24, f"one long line of {LINE_N:,} nodes", 14, LW, cls="fade", d=m_line)]
ln.append(txt(16, 50, "steps walked below each top", 13, MUT, anchor="start", cls="fade", d=m_line + 0.2))
rows = [("top node", 0), ("a quarter down", LINE_N // 4), ("halfway", LINE_N // 2), ("three quarters", 3 * LINE_N // 4)]
for k, (label, d_) in enumerate(rows):
    steps = LINE_N - d_ - 1
    assert steps == measure_steps_line(LINE_N - d_) - measure_steps_line(LINE_N - d_ - 1)
    y, t = 64 + 44 * k, m_line + 0.4 + 0.35 * k
    ln.append(txt(16, y + 12, label, 13, LW, anchor="start", cls="fade", d=t))
    ln.append(bold(344, y + 12, f"{steps:,}", 13, CORAL, anchor="end", cls="fade", d=t + 0.4))
    ln.append(f'<rect class="grow" style="--d:{t:.2f}s" x="16" y="{y + 18}" width="{328 * steps / (LINE_N - 1):.1f}" height="14" rx="4" fill="{CORAL}"/>')
ln.append(txt(180, 240, "and every node in between", 13, MUT, cls="fade", d=m_line + 1.9))
ma = [g("out", m_line - 0.3, small_tree)] + ln
ma.append(readout())
ma.append(swap_text(180, 275, [(m_50, "below 50: walk down to 90", LW), (m_30, "below 30: down to 90 again", LW),
                               (m_20, "below 20: again", LW), (m_10, "below 10: again", LW),
                               (m_line, "every top walks what is below it", LW),
                               (m_mil, f"total: {LINE_STEPS:,} steps", CORAL)], fs=16, min_gap=0.5))
figs["MeasuredAgain"] = "\n".join(ma)

# ====================================================================== The key idea: two jobs
C = card("Check each turn while")
k_pat, k_meas, k_once, k_child, k_add, k_keep, k_up = (
    at(C, "this is the tree"), at(C, "measuring a depth"), at(C, "so measure once"), at(C, "children first"),
    at(C, "adds its two"), at(C, "keeps the best"), at(C, "hands its own"))
NX, NY = 180, 94
tj = [pill(96, 8, 168, 26, "Tree DFS · Part 9", k_pat)]
for cx, t in ((86, k_meas), (274, k_meas + 0.2)):
    tj.append(g("fade", t, f'<path d="M{NX + (-18 if cx < NX else 18)} {NY + 16} L{cx} 144" stroke="{MUT}" stroke-width="3" fill="none" stroke-linecap="round"/>'))
    tj.append(g("fade", t, f'<path d="M{cx} 158 L{cx - 42} 198 L{cx + 42} 198 Z" fill="{P}" stroke="{MUT}" stroke-width="2" stroke-linejoin="round"/>'
                           f'<circle cx="{cx}" cy="150" r="14" fill="{LW}"/>'))
    tj.append(txt(cx, 190, "3 deep", 13, LW, extra=' font-weight="600"', cls="fade", d=k_once + 0.3))
    ax, ay = (NX + (-18 if cx < NX else 18) + cx) / 2, (NY + 16 + 144) / 2
    tj.append(g("fade", k_child, walk2(badge(ax, ay, 3, r=12, fs=14), [(k_child, cx - ax, 150 - ay)])))
tj.append(g("pop", 0.3, f'<circle cx="{NX}" cy="{NY}" r="24" fill="{LW}"/>'
                        f'<text x="{NX}" y="{NY + 5}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">node</text>'))


def job(y, head, body, d, col):
    return g("up", d, f'<rect x="8" y="{y}" width="344" height="38" rx="10" fill="{P}" stroke="{col}" stroke-width="2"/>'
                      f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{col}">{esc(head)}</text>'
                      f'<text x="340" y="{y + 25}" text-anchor="end" font-size="17" font-weight="600" fill="{LW}">{esc(body)}</text>')


tj.append(job(206, "keep as best", "3 + 3 = 6", k_add, LIME))
tj.append(job(250, "hand up its depth", "1 + 3 = 4", k_up, LW))
tj.append(g("fade", k_keep, f'<circle cx="{NX}" cy="{NY}" r="30" fill="none" stroke="{LIME}" stroke-width="3"/>'))
tj.append(g("fade", k_up, f'<path d="M{NX} {NY - 32} L{NX} 40 M{NX - 7} 47 L{NX} 40 L{NX + 7} 47" stroke="{LW}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'))
tj.append(g("fade", k_up, walk2(badge(NX + 26, 50, 4, LW, G, r=13, fs=15), [(k_up, -26, NY - 50)])))
figs["TwoJobs"] = "\n".join(tj)

# ====================================================================== Why it works: hand up one side
C = card("Hand up one side, never")
o_parent, o_if, o_third, o_fork, o_claim, o_so, o_rec, o_up = (
    at(C, "a parent can"), at(C, "if thirty handed"), at(C, "add a third"), at(C, "that is a fork"), at(C, "claim eight"),
    at(C, "so thirty records"), at(C, "records six"), at(C, "hands up only"))
both = "".join(edge(a, b, CORAL, 5) for p in (LEFT30, RIGHT30) for a, b in zip(p, p[1:]))
both_nodes = "".join(node(x, "bad") for x in [30, 20, 10, 90, 40, 60, 70])
under = [g("out", o_so - 0.3, g("fade", o_if, both)),
         g("out", o_so - 0.3, g("fade", o_third, edge(30, 50, CORAL, 5) + edge(50, 80, CORAL, 5)))]
over = [g("out", o_so - 0.3, g("fade", o_if, both_nodes)),
        g("out", o_so - 0.3, g("fade", o_third, node(50, "bad") + node(80, "bad")))]
# 30 records both sides
under.append(g("out", o_up - 0.3, g("fade", o_rec, "".join(edge(a, b, LIME, 5) for p in (LEFT30, RIGHT30) for a, b in zip(p, p[1:])))))
over.append(g("out", o_up - 0.3, g("fade", o_rec, "".join(node(x, "path") for x in [30, 20, 10, 90, 40, 60, 70]))))
# then hands up one side only
under.append(g("fade", o_up, "".join(edge(a, b, LIME, 5) for a, b in zip(PATH5, PATH5[1:]))))
over.append(g("fade", o_up, "".join(node(x, "path") for x in PATH5)))
os_ = scene(under, over)
mx, my = mid(50, 30, 0.45)
os_.append(g("out", o_so - 0.3, g("pop", o_if + 0.6, badge(mx, my, 7, CORAL, INK, r=13, fs=15))))
os_.append(g("pop", o_up, badge(mx, my, 4, LW, G, r=13, fs=15)))
os_.append(g("out", o_so - 0.3, g("pop", o_fork, ring(30, CORAL, R + 7, 4))))
os_.append(g("out", o_so - 0.3, g("pop", o_fork, f'<text x="{BIG[30][0] - 2}" y="{BIG[30][1] - 30}" text-anchor="middle" font-size="15" font-weight="600" fill="{CORAL}">fork ✗</text>')))
os_.append(readout())
os_.append(swap_text(180, 275, [(o_parent, "a parent continues one chain", LW), (o_if, "if 30 handed up 1 + 3 + 3 = 7", CORAL),
                                (o_claim, "50 would claim 7 + 1 = 8 ✗", CORAL), (o_rec, "30 records 3 + 3 = 6", LIME),
                                (o_up, "30 hands up 1 + 3 = 4 ✓", LIME)], fs=16, min_gap=0.5))
figs["OneSide"] = "\n".join(os_)


# ====================================================================== The walks
def carrier(child, value, t, static=False):
    """The depth a child hands up slides along its link to rest near the parent."""
    rx, ry = mid(PARENT[child], child, 0.47)
    cx, cy = BIG[child]
    body = badge(rx, ry, value)
    if static:
        return body
    return g("fade", t, walk2(body, [(t, cx - rx, cy - ry)]))


def walk_scene(events, times, best0, msgs, pre_done=(), pre_active=(), final_t=None):
    """The tree with calls going down and depths climbing back up, driven by the trace."""
    under, over, carriers = [], [], []
    returned = {e[1]: t for e, t in zip(events, times) if e[0] == "return"}
    for v in pre_done:
        over.append(node(v, "done"))
        if v in PARENT:
            carriers.append(carrier(v, RET[v][3], 0, static=True))
    for v in pre_active:
        over.append(life(node(v, "path"), 0.1, returned.get(v)))
        if v in returned:
            over.append(g("fade", returned[v], node(v, "done")))
        if v in PARENT:
            under.append(life(edge(PARENT[v], v, LIME, 5), 0.1, returned.get(v)))
    called = []
    for e, t in zip(events, times):
        if e[0] == "call":
            v = e[1]
            called.append(v)
            t_ret = returned.get(v)
            if v in PARENT:
                lit = edge(PARENT[v], v, LIME, 5, "draw", t - 0.2)
                under.append(lit if t_ret is None else g("out", t_ret, lit))
            over.append(life(node(v, "path"), t, t_ret))
            if t_ret is not None:
                over.append(g("fade", t_ret, node(v, "done")))
        elif e[0] == "return":
            v, up = e[1], e[5]
            if v in PARENT:
                carriers.append(carrier(v, up, t + 0.15))
    if final_t is None:
        out = scene(under, over) + carriers
    else:
        u, o = lit_path(PATH6, [final_t + 0.18 * k for k in range(7)])
        out = scene(under + u, over + [g("out", final_t, "".join(carriers))] + o)
    # best so far, top left
    out.append(f'<rect x="8" y="10" width="92" height="56" rx="10" fill="{P}"/>')
    out.append(txt(54, 29, "best", 13, MUT, extra=' font-weight="600"'))
    bests, cur = [(0.1, str(best0), LW)], best0
    for e, t in zip(events, times):
        if e[0] == "return" and e[6] > cur:
            cur = e[6]
            bests.append((t, str(cur), LIME))
    out.append(swap_text(54, 56, bests, fs=24, min_gap=0.3))
    out.append(readout())
    out.append(swap_text(180, 275, msgs, fs=16, min_gap=0.4))
    return "\n".join(out)


def ret_msg(v):
    left, right, through, up, _ = RET[v]
    return f"{v}: records {left} + {right} = {through}, hands up {up}"


cut = next(i for i, e in enumerate(TRACE) if e[0] == "call" and e[1] == 40)
EV1, EV2 = TRACE[:cut], TRACE[cut:]
assert [(e[0], e[1]) for e in EV1] == [("call", 50), ("call", 30), ("call", 20), ("call", 10), ("call", 90),
                                       ("return", 90), ("return", 10), ("return", 20)]

C = card("Below thirty")
t1 = [at(C, "call fifty", 1), at(C, "thirty twenty ten"), at(C, "twenty ten then"), at(C, "ten then ninety"),
      at(C, "then ninety", 1), at(C, "hands up one"), at(C, "ten records one"), at(C, "twenty records two")]
assert t1 == sorted(t1), t1
m1 = [(t1[0], "call 50", LW), (t1[1], "call 30", LW), (t1[2], "call 20", LW), (t1[3], "call 10", LW), (t1[4], "call 90", LW),
      (at(C, "has no children"), "90 has no children", MUT), (t1[5] - 0.7, ret_msg(90), LIME), (t1[6], ret_msg(10), LIME),
      (t1[7], ret_msg(20), LIME)]
figs["WalkLeft"] = walk_scene(EV1, t1, 0, m1)

C = card("Then the right side, and the two")
t2 = [at(C, "forty sixty and"), at(C, "sixty and seventy"), at(C, "and seventy are", 1),
      at(C, "seventy hands up"), at(C, "sixty two"), at(C, "and forty three", 1),
      at(C, "records six"), at(C, "eighty hands up"), at(C, "eighty hands up", 1), at(C, "is five")]
assert [(e[0], e[1]) for e in EV2] == [("call", 40), ("call", 60), ("call", 70), ("return", 70), ("return", 60), ("return", 40),
                                       ("return", 30), ("call", 80), ("return", 80), ("return", 50)]
assert t2 == sorted(t2), t2
t_stays = at(C, "six stays")
m2 = [(t2[0], "call 40", LW), (t2[1], "call 60", LW), (t2[2], "call 70", LW), (t2[3], ret_msg(70), LIME), (t2[4], ret_msg(60), LIME),
      (t2[5], ret_msg(40), LIME), (at(C, "at thirty"), "30: sides 3 and 3", LW), (t2[6], ret_msg(30), LIME),
      (t2[7], "80 is a leaf: hands up 1", LW), (at(C, "at fifty"), "50: sides 4 and 1", LW),
      (t2[9], "50: 4 + 1 = 5, less than 6", LW), (t_stays, "answer: 6 links ✓", LIME)]
figs["WalkRight"] = walk_scene(EV2, t2, 2, m2, pre_done=(90, 10, 20), pre_active=(50, 30), final_t=t_stays)

# ====================================================================== The code
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []
KW = {"def", "if", "not", "return", "nonlocal"}


def source_lines(func):
    """The function's lines from solution.py, without blank lines."""
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        if l.strip():
            body.append(l)
    CODE_SHOWN.extend(body)
    return body


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and not tok.strip():
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        elif parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return parts


C = card("Return the depth, and keep")
c_inner, c_empty, c_ask, c_upd, c_ret, c_ans = (at(C, "the inner function"), at(C, "an empty spot"), at(C, "ask both"),
                                                at(C, "then update"), at(C, "return one plus"), at(C, "the answer is"))
lines = source_lines("diameter")
assert len(lines) == 12 and lines[2].strip() == "def depth(node):" and lines[-1].strip() == "return best"
LH, Y0 = 20, 10
cw = [f'<rect x="8" y="{Y0}" width="344" height="{len(lines) * LH + 36}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      f'<circle cx="26" cy="{Y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{Y0 + 15}" r="4" fill="{MUT}"/><circle cx="54" cy="{Y0 + 15}" r="4" fill="{LIME}"/>']
for idxs, t_in, t_out in (((2,), c_inner, c_empty), ((4, 5), c_empty, c_ask), ((6, 7), c_ask, c_upd),
                          ((8,), c_upd, c_ret), ((9,), c_ret, c_ans), ((11,), c_ans, None)):
    for i in idxs:
        y = Y0 + 42 + i * LH
        cw.append(life(f'<rect x="14" y="{y - 14}" width="332" height="{LH - 1}" rx="4" fill="{MID}"/>', t_in,
                       None if t_out is None else t_out - 0.3))
for i, l in enumerate(lines):
    ind = (len(l) - len(l.lstrip())) // 4
    y = Y0 + 42 + i * LH
    assert 22 + 16 * ind + len(l.strip()) * 13 * 0.6 <= 348, l
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in colour_line(l))
    cw.append(f'<text class="fade code" style="--d:{0.2 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="13" fill="{LW}">{spans}</text>')
figs["Code"] = "\n".join(cw)

# ====================================================================== The cost
C = card("From fifty million steps")
x_line, x_mil, x_once, x_ten, x_stack, x_limit, x_raise = (
    at(C, "on a line"), at(C, "fifty million steps"), at(C, "one walk"), at(C, "so ten thousand"),
    at(C, "its calls stack"), at(C, "default limit"), at(C, "raise it first"))
BX, BW = 16, 328


def bar(y, label, val, wd, col, d, ink_in=False):
    out = txt(BX, y, label, 13, MUT, anchor="start", cls="fade", d=d - 0.2)
    out += f'<rect class="grow" style="--d:{d:.2f}s" x="{BX}" y="{y + 8}" width="{max(3, wd):g}" height="24" rx="{min(6, max(3, wd) / 2):g}" fill="{col}"/>'
    if ink_in:
        out += bold(BX + BW - 8, y + 26, val, 15, INK, anchor="end", cls="fade", d=d + 0.7)
    else:
        out += bold(BX + max(3, wd) + 8, y + 26, val, 15, col, anchor="start", cls="fade", d=d + 0.5)
    return out


ct = [bold(180, 24, f"one long line of {LINE_N:,} nodes", 14, LW, cls="fade", d=x_line)]
ct.append(bar(52, "every node as the top: steps", f"{LINE_STEPS:,}", BW, CORAL, x_mil, ink_in=True))
ct.append(bar(112, "one walk: node visits", f"{LINE_N:,}", BW * LINE_N / LINE_STEPS, LIME, x_ten))
ct.append(g("up", x_stack, f'<rect x="8" y="170" width="344" height="118" rx="12" fill="{P}"/>'))
ct.append(bold(180, 196, f"calls stacked at once: {LINE_N:,}", 15, LW, cls="fade", d=x_stack + 0.2))
ct.append(bold(180, 222, "past Python's default limit ✗", 14, CORAL, cls="pop", d=x_limit))
ct.append(g("up", x_raise, f'<rect x="30" y="238" width="300" height="36" rx="8" fill="{G}" stroke="{LIME}" stroke-width="1.5"/>'
                           f'<text class="code" x="180" y="261" text-anchor="middle" font-size="13" fill="{LW}">sys.setrecursionlimit(20_000)</text>'))
figs["Cost"] = "\n".join(ct)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body and "None" not in body.replace(">None<", ""), name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the card must match the tested file line for line
for l in CODE_SHOWN:
    assert l in SRC.split("\n"), l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
