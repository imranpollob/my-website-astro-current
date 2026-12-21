"""Generate the lc-lowest-common-ancestor-of-a-binary-search-tree short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-lowest-common-ancestor-of-a-binary-search-tree/figures.py src/components/shorts/figures/lc-lowest-common-ancestor-of-a-binary-search-tree
Set SHORT_YAML to read a draft YAML instead of src/content/shorts/<slug>.yaml.
Walk timings come from public/shorts/<slug>/audio/manifest.json when it exists and matches the card text;
before narration they are estimated from word positions.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (balanced, example, find, lca_walk, order_trace, path_by_order, search_trace,  # noqa: E402
                      search_visits, size, walk_trace, build, lca_bug_first_is_smaller)

OUT = sys.argv[1]
SLUG = "lc-lowest-common-ancestor-of-a-binary-search-tree"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example tree and the numbers the cards state ----------
EX = example()
PARENT = {8: 20, 30: 20, 4: 8, 12: 8, 24: 30, 36: 30, 10: 12, 14: 12}
CHILDREN = {20: (8, 30), 8: (4, 12), 30: (24, 36), 12: (10, 14), 4: (None, None), 24: (None, None), 36: (None, None),
            10: (None, None), 14: (None, None)}
INORDER = {4: 0, 8: 1, 10: 2, 12: 3, 14: 4, 20: 5, 24: 6, 30: 7, 36: 8}
LEVEL = {20: 0, 8: 1, 30: 1, 4: 2, 12: 2, 24: 2, 36: 2, 10: 3, 14: 3}


def _check_tree(n):
    assert n.val in CHILDREN
    for want, kid in zip(CHILDREN[n.val], (n.left, n.right)):
        assert (kid.val if kid else None) == want
        if kid:
            _check_tree(kid)


_check_tree(EX)
assert size(EX) == 9 and sorted(INORDER, key=INORDER.get) == [4, 8, 10, 12, 14, 20, 24, 30, 36]
P10, Q14 = find(EX, 10), find(EX, 14)
assert lca_walk(EX, P10, Q14).val == 12 and lca_walk(EX, find(EX, 12), Q14).val == 12
SEARCH10, SEARCH14 = search_trace(EX, 10), search_trace(EX, 14)
assert len(SEARCH10) == 7 and len(SEARCH14) == 9
ORDER10, ORDER14 = order_trace(EX, 10), order_trace(EX, 14)
assert ORDER10 == [(20, "left"), (8, "right"), (12, "left"), (10, "found")]
assert ORDER14 == [(20, "left"), (8, "right"), (12, "right"), (14, "found")]
WALK_A = walk_trace(EX, P10, Q14)
WALK_B = walk_trace(EX, find(EX, 12), Q14)
assert WALK_A == WALK_B == [(20, "left"), (8, "right"), (12, "stop")]
assert [n.val for n in path_by_order(EX, 10)] == [20, 8, 12, 10] and [n.val for n in path_by_order(EX, 14)] == [20, 8, 12, 14]

N = 100_000
BIGT = balanced(1, N)
VISITS = search_visits(BIGT, N - 1) + search_visits(BIGT, N)
STEPS_BAL = len(walk_trace(BIGT, find(BIGT, N - 1), find(BIGT, N)))
assert size(BIGT) == N and 190_000 < VISITS <= 2 * N and STEPS_BAL <= 17
LINE_STEPS = N - 1       # a line of N nodes, p and q the last two: the walk visits N - 1 nodes (tested)
TWO = build([2, 1])
assert lca_walk(TWO, TWO, TWO.left) is TWO and lca_bug_first_is_smaller(TWO, TWO, TWO.left) is None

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
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = words_of(c)
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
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


# ---------- helpers (from the two-pointers, tree-dfs and maximum-depth templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    extra = ' font-weight="600"' + (' class="code"' if code else "")
    return txt(x, y, s, fs, fill, anchor, extra, cls, d)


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


def swap_text(x, y, items, fs=15, anchor="middle", code=False, min_gap=0.55):
    """items: (time, text, colour). Each shows until the next starts. A message with less than min_gap
    before the next one is dropped, because the next one says it."""
    items = [it for k, it in enumerate(items) if k + 1 == len(items) or items[k + 1][0] - it[0] >= min_gap]
    parts = []
    cls = "fade code" if code else "fade"
    for k, (t, s, col) in enumerate(items):
        assert len(s) * fs * 0.58 < 330, s
        el = (f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" '
              f'font-size="{fs}" font-weight="600" fill="{col}">{esc(s)}</text>')
        if k + 1 < len(items):
            el = g("out", items[k + 1][0] - 0.1, el)
        parts.append(el)
    return "\n".join(parts)


def readout(y=244, h=44, d=0.2):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'


def pill(x, y, w, h, text, d, fill=P, ink=LIME, stroke=LIME, fs=13):
    assert len(text) * fs * 0.58 < w - 8, text
    return g("pop", d, f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{h / 2:g}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
                       f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(text)}</text>')


# ---------- tree drawing ----------
def layout(y0, dy, x0=30, dx=38):
    return {v: (x0 + dx * INORDER[v], y0 + dy * LEVEL[v]) for v in INORDER}


STATE = {"on": (LW, G), "path": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK)}


def node(pos, v, state="on", r=16, fs=15, label=None):
    x, y = pos[v]
    fill, ink = STATE[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v if label is None else label))}</text>')


def edge(pos, child, color=MUT, w=2, cls="", d=None, up=False):
    (x1, y1), (x2, y2) = pos[PARENT[child]], pos[child]
    if up:
        (x1, y1), (x2, y2) = (x2, y2), (x1, y1)
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def base_tree(pos, r=16, fs=15, states=None, lit="", wrap=None):
    states = states or {}
    edges = "\n".join(edge(pos, c) for c in PARENT)
    nodes = "\n".join(node(pos, v, states.get(v, "on"), r, fs) for v in INORDER)
    if wrap:
        edges, nodes = g(wrap[0], wrap[1], edges), g(wrap[0], wrap[1], nodes)
    return edges + "\n" + lit + "\n" + nodes


def finish(parts, lit, pos, r=16, fs=15, wrap=None):
    """Join the parts of a scene; the first part is the placeholder for the tree, drawn with the lit edges under its nodes."""
    assert parts[0] == "@TREE@"
    return "\n".join([base_tree(pos, r, fs, lit="\n".join(lit), wrap=wrap)] + [p for p in parts[1:] if p])


def ring(pos, v, r=24, color=LW, w=3):
    return f'<circle cx="{pos[v][0]:g}" cy="{pos[v][1]:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/>'


def tag(pos, v, s, color=LIME, dx=0, dy=34, fs=14):
    return bold(pos[v][0] + dx, pos[v][1] + dy, s, fs, color)


BIG = layout(40, 52)       # levels at y 40, 92, 144, 196
MED = layout(34, 46)       # levels at y 34, 80, 126, 172
WP = layout(36, 50)        # the walk tree: levels at y 36, 86, 136, 186
SM = layout(26, 40)        # the small tree over the path rows: levels at y 26, 66, 106, 146
R = 16

figs = {}

# ====================================================================== Cover
cov = ["@TREE@"]
lit = []
for v, t, s, col in ((10, 0.7, "p", LIME), (14, 0.9, "q", LW)):
    cov.append(g("pop", t, node(BIG, v, "path", R, 15) + tag(BIG, v, s, col)))
for v in (10, 14):
    lit.append(edge(BIG, v, LIME, 4, "draw", 1.3, up=True))
cov.append(g("pop", 1.7, node(BIG, 12, "on", R, 15) + ring(BIG, 12, 25, LIME, 4)))
cov.append(f'<rect x="40" y="244" width="280" height="40" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>')
cov.append(bold(180, 270, "lowest common ancestor: 12", 16, LIME, cls="pop", d=2.1))
figs["Cover"] = finish(cov, lit, BIG, R, 15, wrap=("up", 0.2))

# ====================================================================== The problem
C = card("Find where two paths")
t_ten, t_fourteen = at(C, "ten and fourteen", 0), at(C, "ten and fourteen", 2)
t_each, t_meet, t_lowest, t_lca = at(C, "each has a path"), at(C, "they meet at twelve"), at(C, "the lowest node above both"), at(C, "lowest common ancestor")
pr = ["@TREE@"]
lit = []
for v, t, s, col in ((10, t_ten, "p", LIME), (14, t_fourteen, "q", LW)):
    pr.append(g("pop", t, node(MED, v, "path", R, 15) + tag(MED, v, s, col, dy=33)))
# both climb together: from 10 and 14 up to 12, then 8, then 20
arr = [t_each + 0.3, t_each + 1.0, t_each + 1.7]
for child, t in ((10, arr[0]), (14, arr[0]), (12, arr[1]), (8, arr[2])):
    lit.append(edge(MED, child, LIME, 4, "draw", t, up=True))
for v, t in ((12, arr[0]), (8, arr[1]), (20, arr[2])):
    pr.append(g("fade", t + 0.3, node(MED, v, "path", R, 15)))
for dxo, s_, col, start in ((-11, "p", LIME, 10), (11, "q", LW, 14)):
    tok = (f'<circle cx="{MED[20][0] + dxo:g}" cy="{MED[20][1] - 24:g}" r="9" fill="{col}"/>'
           f'<text x="{MED[20][0] + dxo:g}" y="{MED[20][1] - 20:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{G}">{s_}</text>')
    hops = [(arr[0] - 0.3, MED[start][0] - MED[12][0], MED[start][1] - MED[12][1]),
            (arr[1] - 0.3, MED[12][0] - MED[8][0], MED[12][1] - MED[8][1]),
            (arr[2] - 0.3, MED[8][0] - MED[20][0], MED[8][1] - MED[20][1])]
    pr.append(g("fade", t_each, walk2(tok, hops)))
pr.append(g("pop", t_meet, ring(MED, 12, 25, LIME, 4)))
pr.append(bold(MED[12][0] + 8, MED[12][1] - 24, "lowest", 13, LIME, anchor="start", cls="fade", d=t_lowest))
pr.append(readout(214, 74))
pr.append(swap_text(180, 244, [(t_each, "paths up from 10 and 14", LW), (t_meet, "they meet at 12", LIME), (t_lowest, "12 is the lowest of 12, 8, 20", LW)], fs=15))
pr.append(bold(180, 274, "lowest common ancestor: 12", 17, LIME, cls="pop", d=t_lca))
figs["TheProblem"] = finish(pr, lit, MED)

# ====================================================================== A node can be its own ancestor
C = card("A node can be its own")
t_take, t_below, t_has, t_own, t_itself = (at(C, "take twelve and fourteen"), at(C, "fourteen sits right below"), at(C, "so twelve has both"),
                                           at(C, "its own ancestor"), at(C, "twelve itself"))
oa = ["@TREE@"]
lit = []
for v, t, s, col in ((12, t_take, "p", LIME), (14, t_take + 0.5, "q", LW)):
    oa.append(g("pop", t, node(MED, v, "path", R, 15) + tag(MED, v, s, col, dy=33 if v == 14 else -26, dx=0 if v == 14 else 28)))
lit.append(edge(MED, 14, LIME, 4, "draw", t_below, up=True))
oa.append(g("pop", t_has, ring(MED, 12, 25, LIME, 4)))
oa.append(readout(214, 74))
oa.append(swap_text(180, 244, [(t_take, "p = 12, q = 14", LW), (t_below, "14 is right below 12", LW), (t_has, "12 has both at or below it", LW),
                               (t_own, "12 is its own ancestor", LIME)], fs=15))
oa.append(bold(180, 274, "lowest common ancestor: 12", 17, LIME, cls="pop", d=t_itself))
figs["OwnAncestor"] = finish(oa, lit, MED)

# ====================================================================== The rules
C = card("Up to a hundred")
r_nodes, r_diff, r_in, r_never, r_neg, r_line = (at(C, "from two to a hundred"), at(C, "every value is different"), at(C, "both nodes are in the tree"),
                                                 at(C, "never the same node"), at(C, "values can be negative"), at(C, "one long line"))


def rule_row(y, text, d, icon="✓"):
    assert len(text) * 14 * 0.55 < 290, text
    return g("up", d, f'<rect x="8" y="{y}" width="344" height="34" rx="10" fill="{P}"/>'
                      f'<text x="26" y="{y + 23}" font-size="16" font-weight="600" fill="{LIME}">{icon}</text>'
                      f'<text x="48" y="{y + 22}" font-size="14" font-weight="600" fill="{LW}">{esc(text)}</text>')


ru = [rule_row(10, "2 to 100,000 nodes", r_nodes), rule_row(50, "every value is different", r_diff),
      rule_row(90, "p and q are in the tree, and differ", r_in), rule_row(130, "values can be negative", r_neg)]
line_body = ""
LX, LY = 56, 190
pts = [(LX + 30 * i, LY + 11 * i) for i in range(8)]
for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
    line_body += f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{MUT}" stroke-width="2"/>'
for i, (x, y) in enumerate(pts):
    line_body += f'<circle cx="{x}" cy="{y}" r="8" fill="{LW if i < 7 else LIME}"/>'
ru.append(g("fade", r_line, line_body))
ru.append(bold(300, 206, "100,000", 17, LIME, cls="pop", d=r_line + 0.8))
ru.append(bold(300, 226, "deep", 14, LW, cls="fade", d=r_line + 0.8))
ru.append(caption("It can be one long line.", r_line + 1.2, y=282))
figs["TheRules"] = "\n".join(ru)

# ====================================================================== Think first: which side
C = card("Where can a smaller")
s_stand, s_twenty, s_look, s_left, s_right, s_both = (at(C, "you stand at the root"), at(C, "which is twenty"), at(C, "looking for ten"),
                                                      at(C, "on the left of twenty"), at(C, "on the right is bigger"), at(C, "on both sides"))
s_right = at(C, "everything on the right")
sd = [base_tree(MED, R, 15)]
sd.append(g("pop", s_stand, node(MED, 20, "path", R, 15) + ring(MED, 20, 24, LIME, 3)))
sd.append(g("pop", s_look, ring(MED, 10, 23, LW, 3)))
BRK_Y = 198
sd.append(g("fade", s_left, f'<path d="M14 {BRK_Y} L198 {BRK_Y}" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'
                           + bold(106, BRK_Y + 22, "smaller than 20", 14, LIME)))
sd.append(g("fade", s_right, f'<path d="M242 {BRK_Y} L346 {BRK_Y}" stroke="{LW}" stroke-width="3" stroke-linecap="round"/>'
                            + bold(294, BRK_Y + 22, "bigger than 20", 14, LW)))
dim = "".join(edge(MED, c, MID, 2) for c in (24, 36)) + "".join(node(MED, v, "done", R, 15) for v in (30, 24, 36))
sd.append(g("fade", s_both, dim))
sd.append(readout(236, 52))
sd.append(swap_text(180, 268, [(s_stand, "standing at 20", LW), (s_look, "looking for 10", LW),
                               (s_right + 0.2, "the right side is all bigger", MUT), (s_both, "need to look on the right?", LIME)], fs=16))
figs["SmallerSide"] = "\n".join(sd)

# ====================================================================== Think first: two sides
C = card("What if the two values")
u_stand, u_two, u_small, u_big, u_could, u_both = (at(C, "stand at twenty again"), at(C, "with two nodes in mind"), at(C, "one is smaller than twenty"),
                                                   at(C, "and one is bigger"), at(C, "could any node below"), at(C, "both of them under it"))
ts = ["@TREE@"]
lit = []
ts.append(g("pop", u_stand, node(MED, 20, "path", R, 15) + ring(MED, 20, 24, LIME, 3)))
ts.append(g("pop", u_two, node(MED, 4, "path", R, 15) + tag(MED, 4, "p", LIME) + node(MED, 36, "on", R, 15) + tag(MED, 36, "q", LW)))
for v in (8, 4):
    lit.append(edge(MED, v, LIME, 4, "draw", u_small + (0.0 if v == 8 else 0.4)))
for v in (30, 36):
    lit.append(edge(MED, v, LW, 4, "draw", u_big + (0.0 if v == 30 else 0.4)))
ts.append(g("pop", u_could, "".join(bold(MED[v][0], MED[v][1] - 22, "?", 17, CORAL) for v in (8, 30))))
ts.append(readout(214, 74))
ts.append(swap_text(180, 244, [(u_stand, "standing at 20", LW), (u_small, "p = 4 is smaller: left", LIME), (u_big, "q = 36 is bigger: right", LW),
                               (u_could, "does any lower node hold both?", LIME)], fs=16))
figs["TwoSides"] = finish(ts, lit, MED)


# ====================================================================== path rows (used by two cards)
def path_row(y, label, path, d_label, d_tokens, hot=()):
    out = [txt(16, y + 5, label, 13, MUT, anchor="start", cls="fade", d=d_label)]
    for j, v in enumerate(path):
        x = 124 + 36 * j
        out.append(g("fade", d_tokens[j], f'<circle cx="{x}" cy="{y}" r="14" fill="{LIME if v in hot else LW}"/>'
                                          f'<text x="{x}" y="{y + 5}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">{v}</text>'))
    return "\n".join(out)


# ====================================================================== The obvious way: search everywhere
C = card("Search the whole tree")
(o_forget, o_p, o_check, o_left, o_right, o_write, o_path, o_back, o_same, o_dead, o_compare, o_top) = (
    at(C, "forget the order"), at(C, "to find ten", 2), at(C, "check the root"), at(C, "search the left side"), at(C, "then the right"),
    at(C, "write down the path"), at(C, "down the path", 2), at(C, "back up from dead ends"), at(C, "do the same for fourteen"),
    at(C, "ten is a dead end"), at(C, "then compare"), at(C, "from the top"))
# event times, in the order of the traces
t10 = [o_check, o_left, o_left + 0.55, o_right - 0.1, o_right + 0.2, o_write + 0.1, o_path + 0.1]
q0, q1 = o_same + 0.5, o_compare - 0.1
t14 = spread(q0, q1, 9)
t10 = increasing(t10, 0.3)
t14 = increasing(t14, 0.25)
assert t10[-1] < o_same and t14[-1] < o_compare + 0.5


def search_layer(trace, times, pos, t_reset):
    """Visited nodes light up, dead ends go grey with a cross, the found node gets a tick; all of it resets at t_reset."""
    els = []
    lit_edges = {}
    for (kind, v), t in zip(trace, times):
        if kind == "visit":
            if v in PARENT:
                lit_edges[v] = [t, None]
            els.append(g("fade", t, node(pos, v, "path", 15, 14)))
        elif kind == "back":
            if v in lit_edges:
                lit_edges[v][1] = t
            cx, cy = pos[v][0] + 14, pos[v][1] - 14
            cross = (f'<circle cx="{cx:g}" cy="{cy:g}" r="8" fill="{CORAL}"/>'
                     f'<path d="M{cx - 3:g} {cy - 3:g} L{cx + 3:g} {cy + 3:g} M{cx + 3:g} {cy - 3:g} L{cx - 3:g} {cy + 3:g}" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>')
            els.append(g("fade", t, node(pos, v, "done", 15, 14)) + g("pop", t, cross))
        elif kind == "found":
            els.append(g("pop", t, f'<circle cx="{pos[v][0] + 14:g}" cy="{pos[v][1] - 14:g}" r="9" fill="{LIME}"/>'
                                   f'<text x="{pos[v][0] + 14:g}" y="{pos[v][1] - 9.5:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{G}">✓</text>'))
    edges = []
    for v, (t_in, t_out) in lit_edges.items():
        e = edge(pos, v, LIME, 4, "draw", t_in)
        edges.append(g("out", t_out, e) if t_out is not None else e)
    wrapped = [g("out", t_reset, "\n".join(part)) if t_reset is not None else "\n".join(part) for part in (edges, els)]
    return wrapped[0], wrapped[1]


se = ["@TREE@"]
e10, n10 = search_layer(SEARCH10, t10, SM, o_same + 0.2)
e14, n14 = search_layer(SEARCH14, t14, SM, o_compare + 0.9)
lit = [e10, e14]
se += [n10, n14]
rows_t10 = [t10[-1] + 0.3 + 0.12 * j for j in range(4)]
rows_t14 = [t14[-1] + 0.3 + 0.12 * j for j in range(4)]
se.append(path_row(206, "path to 10", [20, 8, 12, 10], t10[-1], rows_t10))
se.append(path_row(240, "path to 14", [20, 8, 12, 14], t14[-1], rows_t14))
se.append(g("pop", o_compare + 0.5, f'<rect x="105" y="190" width="112" height="66" rx="12" fill="none" stroke="{LIME}" stroke-width="3"/>'))
se.append(bold(290, 226, "last shared", 13, MUT, cls="fade", d=o_top))
se.append(bold(290, 246, "is 12", 18, LIME, cls="pop", d=o_top + 0.4))
se.append(caption("Compare the two paths from the top.", o_top + 0.9, y=282, fs=14))
figs["SearchEverywhere"] = finish(se, lit, SM, 15, 14)


# ====================================================================== The cost: wasted looking
def bar(y, label, val, wd, col, d, ink_in=False, BX=16, BW=328):
    out = txt(BX, y, label, 13, MUT, anchor="start", cls="fade", d=d - 0.2)
    out += f'<rect class="grow" style="--d:{d:.2f}s" x="{BX}" y="{y + 8}" width="{max(3, wd):g}" height="22" rx="{min(6, max(3, wd) / 2):g}" fill="{col}"/>'
    if ink_in:
        out += bold(BX + BW - 8, y + 25, val, 14, INK, anchor="end", cls="fade", d=d + 0.7)
    else:
        out += bold(BX + max(3, wd) + 8, y + 25, val, 14, col, anchor="start", cls="fade", d=d + 0.5)
    return out


C = card("Most of the looking")
w_four, w_ten, w_never, w_any, w_every, w_hund, w_near = (at(C, "wandered into four"), at(C, "four and ten"), at(C, "neither value"), at(C, "a node could be anywhere"),
                                                         at(C, "visit every node"), at(C, "hundred thousand nodes"), at(C, "nearly two hundred"))
wl = [base_tree(SM, 15, 14)]
bad = lambda v: node(SM, v, "bad", 15, 14)
wl.append(g("pop", w_four, bad(4)))
wl.append(g("pop", w_ten, bad(10) + bad(4)))
sweep = [20, 8, 12, 14, 30, 24, 36]
wl.append(g("out", w_every + 2.5, "".join(g("fade", w_every + 0.12 * k, node(SM, v, "path", 15, 14)) for k, v in enumerate(sweep))))
wl.append(bold(180, 20, "", 12)) if False else None
BAR_W = 328
wl.append(bar(176, "nodes in the tree", "100,000", BAR_W * N / VISITS, LW, w_hund))
wl.append(bar(224, "visits by the two searches", f"{VISITS:,}", BAR_W, CORAL, w_near, ink_in=True))
wl.append(caption("Most of it could never match.", w_near + 1.6, y=284, fs=14))
figs["WastedLooking"] = "\n".join(x for x in wl if x)

# ====================================================================== Use the order: follow the turns
C = card("The order tells you")
(f_now, f_look, f_left1, f_at8, f_right1, f_at12, f_left2, f_found, f_same, f_both) = (
    at(C, "now use the order"), at(C, "looking for ten at twenty"), at(C, "so go left"), at(C, "at eight"), at(C, "so go right"),
    at(C, "at twelve"), at(C, "so go left", 0, 2), at(C, "found it"), at(C, "do the same for fourteen"), at(C, "write down both paths"))
f_end = end_of(C)
# search for 10: stand at 20, hop to 8 after "go left", hop to 12 after "go right", hop to 10 after the second "go left"
a10 = [f_look + 0.3, f_left1 + 0.5, f_right1 + 0.5, f_left2 + 0.5]
b14 = [f_same + 0.6, f_same + 1.1, f_same + 1.6, f_same + 2.1]
b14 = increasing(b14, 0.4)
if b14[-1] > f_both + 0.2:
    b14 = spread(f_same + 0.6, f_both + 0.2, 4)


def order_layer(steps, times, t_reset, seq):
    els = [g("fade", times[0], node(MED, seq[0], "path", 15, 14))]
    edges = []
    hops = []
    for k in range(1, len(seq)):
        edges.append(edge(MED, seq[k] if seq[k] in PARENT and PARENT[seq[k]] == seq[k - 1] else seq[k - 1], LIME, 4, "draw", times[k]))
        els.append(g("fade", times[k] + 0.25, node(MED, seq[k], "path", 15, 14)))
        a, b = seq[k - 1], seq[k]
        hops.append((times[k], MED[a][0] - MED[b][0], MED[a][1] - MED[b][1]))
    token = g("fade", times[0], walk2(ring(MED, seq[-1], 23, LW, 3), hops))
    parts = ["\n".join(edges), "\n".join(els + [token])]
    return [g("out", t_reset, p_) if t_reset is not None else p_ for p_ in parts]


fo = ["@TREE@"]
ea, na = order_layer(ORDER10, a10, f_same + 0.2, [20, 8, 12, 10])
eb, nb = order_layer(ORDER14, b14, None, [20, 8, 12, 14])
lit = [ea, eb]
fo += [na, nb]
fo.append(g("pop", f_found, f'<circle cx="{MED[10][0] + 14:g}" cy="{MED[10][1] - 14:g}" r="9" fill="{LIME}"/><text x="{MED[10][0] + 14:g}" y="{MED[10][1] - 9.5:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{G}">✓</text>'))
fo = [e if i != 3 else g("out", f_same + 0.2, e) for i, e in enumerate(fo)]  # the tick on 10 goes with the first search
fo.append(path_row(210, "path to 10", [20, 8, 12, 10], f_found, [f_found + 0.1 + 0.1 * j for j in range(4)]))
fo.append(path_row(238, "path to 14", [20, 8, 12, 14], b14[-1], [b14[-1] + 0.1 + 0.1 * j for j in range(4)]))
fo.append(readout(258, 32))
fo.append(swap_text(180, 279, [(f_look, "10 < 20: go left", LW), (f_left1 + 0.2, "10 > 8: go right", LW), (f_at8 + 0.2, "10 > 8: go right", LW),
                               (f_at12, "10 < 12: go left", LW), (f_found, "found 10, no dead ends", LIME),
                               (f_same + 0.2, "now 14: left, right, right", LW), (b14[-1], "found 14", LIME)], fs=15, min_gap=0.5))
figs["FollowOrder"] = finish(fo, lit, MED, 15, 14)

# ====================================================================== The cost: the shared top
C = card("The shared top")
(h_step, h_17, h_share, h_nodes, h_twice, h_bottom, h_part) = (at(C, "at most one step per level"), at(C, "needs about seventeen"), at(C, "share their top"),
                                                               at(C, "twenty, eight and twelve"), at(C, "written twice"), at(C, "walked on to the bottom"), at(C, "where the paths parted"))
ROW_Y = (104, 156)
st = [pill(70, 10, 220, 28, "100,000 nodes: 17 levels", h_17 - 0.6, fs=14)]
for k, (y, label, path) in enumerate(zip(ROW_Y, ("path to 10", "path to 14"), ([20, 8, 12, 10], [20, 8, 12, 14]))):
    st.append(path_row(y, label, path, 0.3, [0.4 + 0.1 * j for j in range(4)]))
shared = "".join(f'<circle cx="{124 + 36 * j}" cy="{y}" r="14" fill="{CORAL}"/><text x="{124 + 36 * j}" y="{y + 5}" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">{v}</text>'
                 for y in ROW_Y for j, v in enumerate((20, 8, 12)))
st.append(g("fade", h_nodes, shared))
st.append(g("pop", h_share, f'<rect x="104" y="80" width="110" height="100" rx="14" fill="none" stroke="{CORAL}" stroke-width="3" stroke-dasharray="7 5"/>'))
st.append(bold(160, 202, "same top, written twice", 14, CORAL, cls="fade", d=h_twice))
for y in ROW_Y:
    st.append(g("fade", h_bottom, f'<circle cx="232" cy="{y}" r="19" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>'))
st.append(bold(298, 134, "walked on", 14, MUT, cls="fade", d=h_bottom))
st.append(bold(298, 152, "for nothing", 14, MUT, cls="fade", d=h_bottom + 0.2))
st.append(g("pop", h_part, "".join(f'<circle cx="196" cy="{y}" r="19" fill="none" stroke="{LIME}" stroke-width="4"/>' for y in ROW_Y)))
st.append(readout(222, 66, h_part - 0.2))
st.append(bold(180, 252, "the answer was here, at 12", 16, LIME, cls="fade", d=h_part + 0.2))
st.append(bold(180, 276, "where the two paths part", 14, LW, cls="fade", d=h_part + 0.6))
figs["SharedTop"] = "\n".join(st)

# ====================================================================== The key idea: the split rule
C = card("Walk down once")
(k_pat, k_one, k_sm, k_left, k_bg, k_right, k_other, k_ans) = (at(C, "tree depthfirst search"), at(C, "follow one branch"), at(C, "both nodes are smaller"), at(C, "go left"),
                                                              at(C, "both are bigger"), at(C, "go right"), at(C, "otherwise"), at(C, "is the answer"))
ak = [pill(70, 8, 220, 26, "Tree DFS · Part 9", k_pat, fs=14)]
NXY = (180, 74)
ak.append(g("pop", 0.3, f'<circle cx="{NXY[0]}" cy="{NXY[1]}" r="26" fill="{LW}"/>'
                        f'<text x="{NXY[0]}" y="{NXY[1] + 5}" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">node</text>'))
BOX_Y, BOX_H = 138, 84
boxes = [(8, k_sm, "both smaller", "go left", LIME, -22, 0), (128, k_other, "otherwise", "stop here", LIME, 0, 0), (248, k_bg, "both bigger", "go right", LIME, 22, 0)]
for x, t, head, sub, col, dx, _ in boxes:
    cx = x + 52
    ak.append(g("fade", t - 0.2, f'<path d="M{NXY[0] + dx} {NXY[1] + 24} L{cx} {BOX_Y - 4}" stroke="{col}" stroke-width="3" fill="none" stroke-linecap="round"/>'))
    colr = LIME
    ak.append(g("up", t - 0.1, f'<rect x="{x}" y="{BOX_Y}" width="104" height="{BOX_H}" rx="12" fill="{P}" stroke="{colr}" stroke-width="2"/>'
                               + bold(cx, BOX_Y + 30, head, 15, LW)))
ak.append(bold(60, BOX_Y + 62, "go left", 17, LIME, cls="pop", d=k_left))
ak.append(bold(300, BOX_Y + 62, "go right", 17, LIME, cls="pop", d=k_right))
ak.append(bold(180, BOX_Y + 62, "the answer", 17, LIME, cls="pop", d=k_ans - 0.2))
ak.append(caption("One branch only. Never back up.", k_one + 0.3, y=252, fs=15))
ak.append(caption("The first node where they part wins.", k_ans + 0.8, y=278, fs=14, color=LW))
figs["SplitRule"] = "\n".join(ak)

# ====================================================================== Why it works
C = card("No lower node")
(y_a, y_down, y_b, y_none, y_c, y_count) = (at(C, "say both nodes are smaller"), at(C, "answer is down there"), at(C, "say one is smaller"),
                                            at(C, "no lower node has both"), at(C, "say this node is one"), at(C, "so it counts"))


def mini_panel(y, d, cx_nodefill, dots, lines, verdict, d_verdict, vcol, node_text=""):
    nx, ny = 99, y + 20
    body = (f'<rect x="8" y="{y}" width="344" height="84" rx="12" fill="{P}"/>'
            f'<path d="M{nx - 3} {y + 32} L{nx - 55} {y + 76} L{nx - 5} {y + 76} Z" fill="{MID}" stroke="{MUT}" stroke-width="1.5"/>'
            f'<path d="M{nx + 3} {y + 32} L{nx + 5} {y + 76} L{nx + 55} {y + 76} Z" fill="{MID}" stroke="{MUT}" stroke-width="1.5"/>'
            f'<circle cx="{nx}" cy="{ny}" r="14" fill="{cx_nodefill}"/>'
            + (f'<text x="{nx}" y="{ny + 5}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">{node_text}</text>' if node_text else ""))
    for (x, yy, s, col) in dots:
        body += (f'<circle cx="{x}" cy="{y + yy}" r="7" fill="{col}"/>'
                 f'<text x="{x}" y="{y + yy + 4}" text-anchor="middle" font-size="12" font-weight="600" fill="{G}">{s}</text>')
    for k, ln in enumerate(lines):
        assert len(ln) * 13 * 0.56 < 146, ln
        body += bold(204, y + 32 + 20 * k, ln, 13, LW, anchor="start")
    return g("up", d, body) + bold(204, y + 74, verdict, 15, vcol, anchor="start", cls="pop", d=d_verdict)


wk = [mini_panel(10, y_a, LW, [(60, 66, "p", LIME), (80, 66, "q", LW)], ["both on the left,", "answer is below"], "so go left", y_down, LW),
      mini_panel(100, y_b, LW, [(60, 66, "p", LIME), (138, 66, "q", LW)], ["one on each side,", "none lower has both"], "so stop here", y_none, LIME),
      mini_panel(190, y_c, LIME, [(138, 66, "q", LW)], ["node is one of them,", "other is below it"], "so stop here", y_count, LIME, node_text="p")]
figs["WhyItWorks"] = "\n".join(wk)


# ====================================================================== The walks
def walk_scene(steps, times, p_val, q_val, msgs, itself=False, t_ans=None):
    pos = WP
    els = ["@TREE@"]
    lit = []
    seq = [s[0] for s in steps]
    els.append(txt(14, 24, f"p = {p_val}, q = {q_val}", 14, LW, anchor="start", extra=' font-weight="600"'))
    for v, s, col in ((p_val, "p", LIME), (q_val, "q", LW)):
        dx, dy = (-34, 14) if v == 12 else (0, 33)
        els.append(g("fade", 0.3, tag(pos, v, s, col, dx=dx, dy=dy)))
    els.append(g("fade", times[0], node(pos, seq[0], "path", 16, 15)))
    hops = []
    for k in range(1, len(seq)):
        lit.append(edge(pos, seq[k], LIME, 4, "draw", times[k]))
        els.append(g("fade", times[k] + 0.3, node(pos, seq[k], "path", 16, 15)))
        a, b = seq[k - 1], seq[k]
        hops.append((times[k], pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]))
    els.append(g("fade", times[0], walk2(ring(pos, seq[-1], 24, LW, 3), hops)))
    last = seq[-1]
    els.append(g("pop", t_ans, ring(pos, last, 27, LIME, 4)))
    els.append(bold(pos[last][0] + 32, pos[last][1] - 6, "answer", 14, LIME, anchor="start", cls="pop", d=t_ans))
    els.append(readout(244, 44, 0.2))
    els.append(swap_text(180, 272, msgs, fs=15, min_gap=0.5))
    return finish(els, lit, pos, 16, 15)


C = card("Both smaller, go left")
(a20, aleft, a8, aright, a12, apart, aans) = (at(C, "at twenty"), at(C, "so go left"), at(C, "at eight"), at(C, "so go right"), at(C, "at twelve"),
                                              at(C, "they part here"), at(C, "is the answer"))
tw = [a20 + 0.1, aleft + 0.4, aright + 0.4]
assert tw[0] < tw[1] < tw[2] < a12 + 1.5
m = [(a20, "10 and 14 are both below 20", LW), (aleft, "so go left", LIME), (a8, "10 and 14 are both above 8", LW), (aright, "so go right", LIME),
     (a12, "10 < 12 < 14", LW), (apart, "they part: the answer is 12", LIME)]
figs["Walk"] = walk_scene(WALK_A, tw, 10, 14, m, t_ans=aans - 0.4)

C = card("A node can stop")
(b20, bleft, b8, bright, b12, bone, bstop, bans) = (at(C, "at twenty"), at(C, "so go left"), at(C, "at eight"), at(C, "so go right"), at(C, "at twelve"),
                                                    at(C, "one value is twelve"), at(C, "the walk stops"), at(C, "the answer is twelve"))
tw2 = [b20 + 0.1, bleft + 0.4, bright + 0.4]
m2 = [(b20, "12 and 14 are both below 20", LW), (bleft, "so go left", LIME), (b8, "12 and 14 are both above 8", LW), (bright, "so go right", LIME),
      (b12, "at 12: one value is 12 itself", LW), (bstop - 1.2, "not both below, not both above", LW), (bstop, "so stop: the answer is 12", LIME)]
figs["WalkItself"] = walk_scene(WALK_B, tw2, 12, 14, m2, t_ans=bans - 0.2)

# ====================================================================== The code
# the code on the card must match the tested file line for line (checked at the end)
KW = {"def", "while", "if", "elif", "else", "return", "min", "max"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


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


def source_lines(func):
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hls=()):
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for idxs, t_in, t_out in hls:
        for i in idxs:
            y = y0 + 44 + i * lh
            out.append(flash(f'<rect x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>', t_in, t_out))
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


C = card("Two tests decide")
(c_find, c_start, c_larger, c_smaller, c_other, c_end) = (at(C, "find the smaller"), at(C, "start at the root"), at(C, "if even the larger"), at(C, "if even the smaller"),
                                                          at(C, "otherwise"), end_of(C))
lines = source_lines("lca_walk")
assert len(lines) == 10
cw = code_window(lines, y0=10, hls=[((1,), c_find, c_start - 0.1), ((2, 3), c_start, c_larger - 0.1), ((4, 5), c_larger, c_smaller - 0.1),
                                    ((6, 7), c_smaller, c_other - 0.1), ((8, 9), c_other, None)])
cw += "\n" + caption("A loop, so a tall tree cannot overflow.", c_other + 1.0, y=284, fs=14)
figs["Code"] = cw

# ====================================================================== The cost
C = card("One step per level")
(x_step, x_17, x_near, x_none, x_line, x_hs) = (at(C, "at most one step per level"), at(C, "seventeen levels"), at(C, "nearly two hundred"),
                                                at(C, "no list and no stack"), at(C, "shaped like a line"), at(C, "hundred thousand steps"))
ct = [bold(180, 22, "balanced tree, 100,000 nodes", 14, LW, cls="fade", d=0.2)]
ct.append(bar(46, "searching everywhere: visits", f"{VISITS:,}", 328, CORAL, x_near, ink_in=True))
ct.append(bar(98, "the walk: steps, at most", "17", 328 * 17 / VISITS, LIME, x_17))
ct.append(bold(180, 164, "one long line, 100,000 nodes", 14, LW, cls="fade", d=x_line - 0.3))
ct.append(bar(184, "the walk: steps, at most", f"{LINE_STEPS:,}", 328 * LINE_STEPS / VISITS, CORAL, x_hs))
ct.append(g("fade", x_none, f'<rect x="8" y="236" width="344" height="52" rx="12" fill="{P}"/>'
                            + bold(180, 258, "the walk keeps no list", 15, LIME) + bold(180, 278, "and no stack", 15, LIME)))
figs["Cost"] = "\n".join(ct)

# ====================================================================== Watch out
C = card("The two nodes can come")
(w_assume, w_third, w_tree, w_first, w_low, w_toone, w_nothing, w_fix) = (at(C, "do not assume"), at(C, "official third example"), at(C, "two with a left child"),
                                                                         at(C, "first node is two"), at(C, "low end"), at(C, "left to one"), at(C, "right to nothing"),
                                                                         at(C, "smaller and larger first"))
two_pos = {2: (50, 38), 1: (30, 82)}
wo = []
wo.append(g("fade", w_third, f'<path d="M50 38 L30 82" stroke="{MUT}" stroke-width="2"/>'))
wo.append(g("fade", w_third, f'<circle cx="50" cy="38" r="16" fill="{LW}"/><text x="50" y="43" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">2</text>'
                              f'<circle cx="30" cy="82" r="16" fill="{LW}"/><text x="30" y="87" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">1</text>'))
wo.append(bold(76, 28, "p", 14, LIME, anchor="start", cls="fade", d=w_first))
wo.append(bold(54, 98, "q", 14, LW, anchor="start", cls="fade", d=w_first + 0.4))
wo.append(bold(122, 36, "root 2, left child 1", 14, LW, anchor="start", cls="fade", d=w_tree))
wo.append(bold(122, 62, "p = 2, q = 1", 15, LIME, anchor="start", cls="fade", d=w_first))
wo.append(bold(122, 88, "the first is the bigger", 14, CORAL, anchor="start", cls="fade", d=w_first + 0.6))


def mini_code(x, title, lines, col, d, last_col):
    body = (f'<rect x="{x}" y="108" width="168" height="120" rx="12" fill="{P}" stroke="{col}" stroke-width="2"/>'
            f'<text x="{x + 84}" y="130" text-anchor="middle" font-size="13" font-weight="600" fill="{col}">{title}</text>')
    for k, ln in enumerate(lines):
        assert len(ln) * 12 * 0.6 < 150, ln
        c = last_col if k == len(lines) - 1 else LW
        body += f'<text x="{x + 12}" y="{154 + 22 * k}" class="code" font-size="12" fill="{c}">{esc(ln)}</text>'
    return g("up", d, body)


wo.append(mini_code(8, "the slip", ["lo, hi = 2, 1", "hi = 1 < 2: go left", "lo = 2 > 1: go right", "returns None"], CORAL, w_low - 0.3, CORAL))
wo.append(mini_code(184, "right", ["lo, hi = 1, 2", "hi = 2 < 2? no", "lo = 1 > 2? no", "returns 2"], LIME, w_fix - 0.2, LIME))
wo.append(readout(238, 50, 0.2))
wo.append(swap_text(180, 269, [(w_assume, "p may be the bigger one", LW), (w_toone, "the slip goes left to 1", CORAL),
                               (w_nothing, "then right to nothing: None ✗", CORAL), (w_fix, "min and max first: 2 ✓", LIME)], fs=15, min_gap=0.5))
figs["WatchOut"] = "\n".join(wo)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body and "None" not in body.replace(">None<", "").replace("returns None", "").replace("nothing: None", ""), name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the card must match the tested file line for line
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
