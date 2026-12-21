"""Generate the lc-maximum-depth-of-binary-tree short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-maximum-depth-of-binary-tree/figures.py src/components/shorts/figures/lc-maximum-depth-of-binary-tree
Set SHORT_YAML to read a draft YAML instead of src/content/shorts/<slug>.yaml.
Walk timings come from public/shorts/<slug>/audio/manifest.json when it exists and matches the card text;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (comb, depth_bug_empty_is_one, depth_levels, depth_trace, example, levels_trace,  # noqa: E402
                      max_depth, path_copies, paths_in_order, size)

OUT = sys.argv[1]
SLUG = "lc-maximum-depth-of-binary-tree"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example tree and the numbers the cards state ----------
EX = example()
PARENT = {5: 8, 12: 8, 2: 5, 6: 5, 9: 12, 4: 6}
CHILDREN = {8: (5, 12), 5: (2, 6), 12: (None, 9), 6: (4, None), 2: (None, None), 4: (None, None), 9: (None, None)}
INORDER = {2: 0, 5: 1, 4: 2, 6: 3, 8: 4, 12: 5, 9: 6}
LEVEL = {8: 0, 5: 1, 12: 1, 2: 2, 6: 2, 9: 2, 4: 3}


def _check_tree(n):
    assert n.val in CHILDREN
    for want, kid in zip(CHILDREN[n.val], (n.left, n.right)):
        assert (kid.val if kid else None) == want
        if kid:
            _check_tree(kid)


_check_tree(EX)
assert size(EX) == 7 and max_depth(EX) == depth_levels(EX) == 4
PATHS = paths_in_order(EX)
assert PATHS == [[8, 5, 2], [8, 5, 6, 4], [8, 12, 9]]
TRACE = depth_trace(EX)
assert len(TRACE) == 22 and TRACE[13] == ("return", 5, 1, 2, 3) and TRACE[21] == ("return", 8, 3, 2, 4)
assert levels_trace(EX) == [[8], [5, 12], [2, 6, 9], [4]]
SPINE, SPINE_N = 5000, size(comb(5000))
COPIES = path_copies(comb(SPINE))
assert SPINE_N == 10_000 and COPIES == 12_507_500
assert depth_bug_empty_is_one(EX) == 5 and depth_bug_empty_is_one(None) == 1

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


# ---------- helpers (from the two-pointers, tree-dfs and climbing-stairs templates) ----------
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
    return g("pop", d, f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{h / 2:g}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
                       f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(text)}</text>')


# ---------- tree drawing ----------
def layout(y0, dy, x0=36, dx=48):
    return {v: (x0 + dx * INORDER[v], y0 + dy * LEVEL[v]) for v in INORDER}


STATE = {"on": (LW, G), "path": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK)}


def node(pos, v, state="on", r=18, fs=16, label=None):
    x, y = pos[v]
    fill, ink = STATE[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v if label is None else label))}</text>')


def edge(pos, child, color=MUT, w=2, cls="", d=None):
    (x1, y1), (x2, y2) = pos[PARENT[child]], pos[child]
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def base_tree(pos, r=18, fs=16, states=None):
    states = states or {}
    return "\n".join([edge(pos, c) for c in PARENT] + [node(pos, v, states.get(v, "on"), r, fs) for v in INORDER])


def badge(x, y, v, fill=LIME, ink=G, r=9, fs=12):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:.1f}" y="{y + fs * 0.36:.1f}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')


def rest_point(pos, child, u=0.45):
    """Where a child's answer rests on its edge: a fraction u of the way from the parent."""
    (px, py), (cx, cy) = pos[PARENT[child]], pos[child]
    return px + (cx - px) * u, py + (cy - py) * u


def carrier(pos, child, value, t, fill=LIME, static=False):
    """The child's answer slides up its edge to its resting place, near the parent."""
    rx, ry = rest_point(pos, child)
    cx, cy = pos[child]
    body = badge(rx, ry, value, fill)
    if static:
        return body
    return g("fade", t, walk2(body, [(t, cx - rx, cy - ry)]))


def empty_spot(pos, parent, side, t=None, r=7):
    """A dashed empty spot under a node that is missing that child, with its answer 0."""
    px, py = pos[parent]
    x, y = px + (-16 if side == "left" else 16), py + 32
    body = (f'<path d="M{px + (-6 if side == "left" else 6):g} {py + 14:g} L{x:g} {y - r:g}" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3" fill="none"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3"/>'
            f'<text x="{x:g}" y="{y + r + 14:g}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{MUT}">0</text>')
    return body if t is None else g("fade", t, body)


# ---------- code window, read from solution.py so the card matches the tested code ----------
def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hls=()):
    """lines: list of (indent_level, [(text, color), ...]). hls: (line indexes, time in, time out or None)."""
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


KW = {"def", "for", "in", "return", "if", "not", "else", "and"}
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


figs = {}
BIG = layout(40, 52)          # the big tree: levels at y 40, 92, 144, 196
WP = layout(36, 50)           # the walk tree: levels at y 36, 86, 136, 186
R = 18

# ====================================================================== Cover
cov = [g("up", 0.2, base_tree(BIG, R, 16))]
for v in (4, 6, 5):
    cov.append(edge(BIG, v, LIME, 4, "draw", 0.6 + 0.2 * (4 - v if v == 4 else 0)))
for k, v in enumerate((8, 5, 6, 4)):
    cov.append(g("fade", 0.6 + 0.3 * k, node(BIG, v, "path", R, 16)))
cov.append(f'<rect x="88" y="238" width="184" height="42" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>')
cov.append(bold(180, 266, "4 nodes: depth 4", 17, LIME, cls="pop", d=1.9))
figs["Cover"] = "\n".join(cov)

# ====================================================================== The problem
C = card("Count the nodes on the longest path down")
tp_root, tp_leaf = at(C, "starts at a root", 3), at(C, "is a leaf", 2)
tp_walk, tp_count, tp_pass, tp_depth = at(C, "walk from the root"), at(C, "count the nodes", nth=2), at(C, "passes four"), at(C, "so the depth is four")
arr = spread(tp_count + 0.3, tp_pass + 0.1, 4)
pr = [base_tree(BIG, R, 16)]
for v in (5, 6, 4):
    pr.append(edge(BIG, v, LIME, 4, "draw", arr[(8, 5, 6, 4).index(v)] - 0.3))
for k, v in enumerate((8, 5, 6, 4)):
    pr.append(g("fade", arr[k], node(BIG, v, "path", R, 16)))
pr.append(bold(BIG[8][0] + 30, BIG[8][1] - 14, "root", 13, LIME, anchor="start", cls="fade", d=tp_root))
for v in (2, 4, 9):
    lx, ly, an = (BIG[v][0] - 30, BIG[v][1] + 5, "end") if v == 4 else (BIG[v][0], BIG[v][1] + 36, "middle")
    pr.append(bold(lx, ly, "leaf", 13, MUT, anchor=an, cls="fade", d=tp_leaf + 0.3 * (v != 2) + 0.3 * (v == 9)))
ring = f'<circle cx="{BIG[4][0]:g}" cy="{BIG[4][1]:g}" r="26" fill="none" stroke="{LW}" stroke-width="3"/>'
hops = [(arr[k + 1] - 0.3, BIG[a][0] - BIG[b][0], BIG[a][1] - BIG[b][1]) for k, (a, b) in enumerate(zip((8, 5, 6), (5, 6, 4)))]
pr.append(g("fade", tp_walk, walk2(ring, hops)))
pr.append(readout(246, 42))
pr.append(swap_text(180, 274, [(arr[0], "count: 1", LW), (arr[1], "count: 2", LW), (arr[2], "count: 3", LW),
                               (arr[3], "count: 4", LW), (tp_depth, "depth = 4 ✓", LIME)], fs=17, min_gap=0.4))
figs["TheProblem"] = "\n".join(pr)

# ====================================================================== The rules
C = card("Up to ten thousand nodes")
r_range, r_neg, r_empty, r_one, r_line, r_deep = (at(C, "between zero and ten thousand"), at(C, "can be negative"), at(C, "an empty tree"),
                                                   at(C, "one lone node"), at(C, "one long line"), at(C, "as deep as it has"))
ru = [pill(104, 12, 152, 28, "0 to 10,000 nodes", r_range)]


def panel(x, title, d, body, depth_txt, d_depth, ccol=LIME):
    return (g("up", d, f'<rect x="{x}" y="56" width="108" height="164" rx="12" fill="{P}"/>'
                      f'<text x="{x + 54}" y="80" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">{esc(title)}</text>{body}')
            + bold(x + 54, 208, depth_txt, 17, ccol, cls="pop", d=d_depth))


empty_body = (f'<circle cx="62" cy="132" r="18" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>'
              f'<text x="62" y="138" text-anchor="middle" font-size="16" fill="{MUT}">∅</text>')
one_body = (f'<circle cx="180" cy="132" r="19" fill="{LW}"/>'
            f'<text x="180" y="138" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">-7</text>')
line_body = ""
LX, LY = 262, 100
for i, v in enumerate((3, 7, 2, 9, 6)):
    x, y = LX + 17 * i, LY + 19 * i
    if i:
        line_body += f'<path d="M{x - 17} {y - 19} L{x} {y}" stroke="{MUT}" stroke-width="2"/>'
for i, v in enumerate((3, 7, 2, 9, 6)):
    x, y = LX + 17 * i, LY + 19 * i
    line_body += (f'<circle cx="{x}" cy="{y}" r="9" fill="{LW}"/>'
                  f'<text x="{x}" y="{y + 4.3:.1f}" text-anchor="middle" font-size="12" font-weight="600" fill="{G}">{v}</text>')
ru += [panel(8, "empty", r_range + 0.7, empty_body, "depth 0", r_empty + 0.4),
       panel(126, "one node", r_range + 1.1, one_body, "depth 1", r_one + 0.4),
       panel(244, "a line of 5", r_range + 1.5, line_body, "depth 5", r_deep, ccol=LIME)]
ru.append(bold(180, 252, "-7 or 99: same shape, same depth", 14, MUT, cls="fade", d=r_neg + 0.3))
ru.append(caption("A line is as deep as it is long.", r_deep + 1.2, y=282))
figs["TheRules"] = "\n".join(ru)

# ====================================================================== Think first: smaller trees
C = card("Every node tops a smaller tree")
s_any, s_five, s_twelve, s_leaf, s_tell = (at(C, "pick any node"), at(C, "the tree under five"), at(C, "the tree under twelve"),
                                           at(C, "even a single leaf"), at(C, "could tell you"))
sm = [base_tree(BIG, R, 16)]
box = lambda x, y, w, h, col=LIME: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{col}" stroke-width="3" stroke-dasharray="7 5"/>'
sm.append(flash(box(8, 66, 202, 168), s_five))
sm.append(flash(box(250, 66, 100, 106), s_twelve))
sm.append(flash(box(104, 170, 56, 52), s_leaf))
sm.append(readout(236, 52))
sm.append(swap_text(180, 268, [(s_five, "the tree under 5", LIME), (s_twelve, "the tree under 12", LIME),
                               (s_leaf, "a leaf is a tree too", LIME), (s_tell, "each tree has its own depth", LW)], fs=16))
figs["SmallerTrees"] = "\n".join(sm)

# ====================================================================== The obvious way: every path
C = card("Write down every path")
p_intro = at(C, "walk from the root")
path_w = [[at(C, "eight five two", i) for i in range(3)], [at(C, "eight five six four", i) for i in range(4)],
          [at(C, "eight twelve nine", i) for i in range(3)]]
path_n = [at(C, "has three", 1, 1), at(C, "has four", 1), at(C, "has three", 1, 2)]
p_keep, p_four = at(C, "keep the biggest"), at(C, "which is four")
YP = layout(30, 44)
ev = [base_tree(YP, 15, 15)]
ev.append(readout(190, 100, 0.3))
starts = [p_intro, path_w[0][0], path_w[1][0], path_w[2][0]]
for k, path in enumerate(PATHS):
    t0, off = path_w[k][0] - 0.2, (path_w[k + 1][0] - 0.3 if k < 2 else p_keep)
    layer = ""
    for j, v in enumerate(path):
        if j:
            layer += edge(YP, v, LIME, 4, "draw", path_w[k][j] - 0.2)
    ev.append(g("out", off, layer))
    for j, v in enumerate(path):
        ev.append(g("out", off, g("fade", path_w[k][j], node(YP, v, "path", 15, 15))))
rows_y = [214, 240, 266]
for k, path in enumerate(PATHS):
    y = rows_y[k]
    ev.append(txt(24, y + 5, ", ".join(str(v) for v in path), 15, LW, anchor="start", extra=' font-weight="600" class="code"', cls="fade", d=path_w[k][0]))
    ev.append(bold(340, y + 5, f"{len(path)} nodes", 14, LW, anchor="end", cls="fade", d=path_n[k]))
win = f'<rect x="14" y="{rows_y[1] - 14}" width="332" height="26" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
ev.append(g("pop", p_four, win))
lit = ""
for j, v in enumerate(PATHS[1]):
    if j:
        lit += edge(YP, v, LIME, 4)
ev.append(g("fade", p_keep, lit + "".join(node(YP, v, "path", 15, 15) for v in PATHS[1])))
figs["EveryPath"] = "\n".join(ev)

# ====================================================================== The cost of writing every path
C = card("The top of the tree is written")
c_eight, c_five, c_spine, c_ten, c_mil, c_once = (at(C, "eight is written"), at(C, "five is written"), at(C, "long spine"),
                                                 at(C, "ten thousand nodes"), at(C, "twelve million"), at(C, "needed once"))
rp = [f'<rect class="fade" style="--d:0.2s" x="8" y="10" width="344" height="100" rx="12" fill="{P}"/>']
XS = {0: 28, 1: 58, 2: 88, 3: 118}
for k, path in enumerate(PATHS):
    y = 38 + 26 * k
    for j, v in enumerate(path):
        x = 24 + 34 * j
        hot8 = (v == 8)
        hot5 = (v == 5)
        label = txt(x + 11, y + 5, str(v), 15, LW, extra=' font-weight="600" class="code"')
        rp.append(g("fade", 0.3 + 0.12 * k, label))
        if hot8:
            rp.append(g("fade", c_eight + 0.15 * k, f'<rect x="{x}" y="{y - 12}" width="22" height="22" rx="6" fill="{CORAL}"/>'
                                                  + txt(x + 11, y + 5, "8", 15, INK, extra=' font-weight="600" class="code"')))
        if hot5:
            rp.append(g("fade", c_five + 0.2 * k, f'<rect x="{x}" y="{y - 12}" width="22" height="22" rx="6" fill="{CORAL}"/>'
                                                  + txt(x + 11, y + 5, "5", 15, INK, extra=' font-weight="600" class="code"')))
rp.append(bold(340, 52, "8 written 3 times", 14, CORAL, anchor="end", cls="fade", d=c_eight + 0.5))
rp.append(bold(340, 78, "5 written 2 times", 14, CORAL, anchor="end", cls="fade", d=c_five + 0.5))
# the spine tree, drawn small
sp = ""
for i in range(4):
    x, y = 34 + 24 * i, 132 + 20 * i
    if i:
        sp += f'<path d="M{x - 24} {y - 20} L{x} {y}" stroke="{MUT}" stroke-width="2"/>'
    sp += f'<path d="M{x} {y} L{x - 12} {y + 17}" stroke="{MUT}" stroke-width="2"/>'
for i in range(4):
    x, y = 34 + 24 * i, 132 + 20 * i
    sp += f'<circle cx="{x}" cy="{y}" r="7" fill="{LW}"/><circle cx="{x - 12}" cy="{y + 17}" r="5" fill="{LIME}"/>'
rp.append(g("fade", c_spine, sp))
rp.append(bold(150, 140, "a spine with a leaf", 14, LW, anchor="start", cls="fade", d=c_spine))
rp.append(bold(150, 160, "on every spine node", 14, LW, anchor="start", cls="fade", d=c_spine + 0.2))
rp.append(bold(150, 184, "10,000 nodes", 14, LIME, anchor="start", cls="fade", d=c_ten))
BAR_X, BAR_W = 100, 244
rp.append(txt(16, 236, "nodes", 13, MUT, anchor="start", cls="fade", d=c_ten))
rp.append(f'<rect class="grow" style="--d:{c_ten:.2f}s" x="{BAR_X}" y="224" width="3" height="18" rx="1.5" fill="{LIME}"/>')
rp.append(bold(BAR_X + 10, 238, "10,000", 14, LIME, anchor="start", cls="fade", d=c_ten + 0.5))
rp.append(txt(16, 270, "written", 13, MUT, anchor="start", cls="fade", d=c_mil))
rp.append(f'<rect class="grow" style="--d:{c_mil:.2f}s" x="{BAR_X}" y="254" width="{BAR_W}" height="22" rx="6" fill="{CORAL}"/>')
rp.append(bold(BAR_X + BAR_W - 8, 270, f"{COPIES:,}", 14, INK, anchor="end", cls="fade", d=c_mil + 0.7))
figs["Repeats"] = "\n".join(rp)

# ====================================================================== The key idea: ask the children
C = card("Ask each node how deep")
k_pat, k_left, k_right, k_larger, k_adds, k_empty = (at(C, "this is the tree"), at(C, "its left child"), at(C, "its right child"),
                                                    at(C, "takes the larger"), at(C, "adds one"), at(C, "an empty spot"))
ak = []
NX, NY = 180, 70
LCX, RCX, CY = 96, 264, 128
ak.append(g("pop", 0.3, f'<circle cx="{NX}" cy="{NY}" r="24" fill="{LW}"/>'
                        f'<text x="{NX}" y="{NY + 5}" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">node</text>'))
for cx, side, t in ((LCX, "left", k_left), (RCX, "right", k_right)):
    ak.append(g("draw" if False else "fade", t - 0.2, f'<path d="M{NX + (-14 if cx < NX else 14)} {NY + 20} L{cx} {CY - 14}" stroke="{LIME}" stroke-width="3" fill="none" stroke-linecap="round"/>'))
    ak.append(g("fade", t - 0.2, f'<circle cx="{cx}" cy="{CY}" r="13" fill="{LW}"/>'))
# the two subtrees: a short triangle (depth 2) and a tall one (depth 5)
tri_l = f'<path d="M{LCX} {CY + 14} L{LCX - 34} {CY + 50} L{LCX + 34} {CY + 50} Z" fill="{P}" stroke="{MUT}" stroke-width="2"/>'
tri_r = f'<path d="M{RCX} {CY + 14} L{RCX - 44} {CY + 84} L{RCX + 44} {CY + 84} Z" fill="{P}" stroke="{MUT}" stroke-width="2"/>'
ak.append(g("fade", k_left, tri_l))
ak.append(g("fade", k_right, tri_r))
ak.append(bold(LCX, CY + 42, "2", 18, LIME, cls="pop", d=k_left + 0.5))
ak.append(bold(RCX, CY + 68, "5", 18, LIME, cls="pop", d=k_right + 0.5))
ak.append(txt(LCX, CY + 68, "left answer", 13, MUT, cls="fade", d=k_left + 0.5))
ak.append(txt(RCX, CY + 102, "right answer", 13, MUT, cls="fade", d=k_right + 0.5))
ak.append(readout(244, 44, k_larger - 0.5))
ak.append(swap_text(216, 272, [(k_larger, "larger of 2 and 5 is 5", LW), (k_adds, "1 + 5 = 6", LIME)], fs=17))
ak.append(g("fade", k_empty, f'<circle cx="26" cy="266" r="7" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="3 3"/>'
                             + txt(38, 271, "empty: 0", 12, MUT, anchor="start", extra=' font-weight="600"')))
ak.append(pill(96, 8, 168, 26, "Tree DFS · Part 9", k_pat, fs=13))
figs["AskChildren"] = "\n".join(ak)

# ====================================================================== The walks
def walk_scene(events, times, pre_done=(), pre_active=(), pre_carriers=(), pre_empties=(), msgs=(), final_badge=None):
    """The tree with the calls going down and the answers climbing back up, driven by the trace."""
    pos, r, fs = WP, 16, 15
    edges, nodes, over, carriers, dots = [], [], [], [], []
    base = [edge(pos, c) for c in PARENT] + [node(pos, v, "on", r, fs) for v in INORDER]
    called = {}
    for e, t in zip(events, times):
        if e[0] == "call":
            called[e[1]] = t
    returned = {e[1]: t for e, t in zip(events, times) if e[0] == "return"}
    for v in pre_done:
        over.append(node(pos, v, "done", r, fs))
    for v in pre_active:
        over.append(node(pos, v, "path", r, fs))
    for ch, val in pre_carriers:
        carriers.append(carrier(pos, ch, val, 0, static=True))
    for p, side in pre_empties:
        dots.append(empty_spot(pos, p, side))
    for e, t in zip(events, times):
        if e[0] == "call":
            v = e[1]
            t_ret = returned.get(v)
            if v in PARENT:
                lit = edge(pos, v, LIME, 4, "draw", t)
                edges.append(lit if t_ret is None else g("out", t_ret, lit))
            lit_node = g("fade", t, node(pos, v, "path", r, fs))
            over.append(lit_node if t_ret is None else g("out", t_ret + 0.05, lit_node))
            if t_ret is not None:
                over.append(g("fade", t_ret, node(pos, v, "done", r, fs)))
        elif e[0] == "empty":
            dots.append(empty_spot(pos, e[1], e[2], t))
        elif e[0] == "return":
            v, res = e[1], e[4]
            if v in PARENT:
                carriers.append(carrier(pos, v, res, t))
    out = ["\n".join(base[:len(PARENT)])] + edges + dots + ["\n".join(base[len(PARENT):])] + over + carriers
    out.append(readout(244, 44, 0.2))
    out.append(swap_text(180, 272, msgs, fs=15, min_gap=0.5))
    if final_badge:
        t, v = final_badge
        x, y = pos[8][0] + 34, pos[8][1] - 14
        out.append(g("pop", t, f'<circle cx="{x}" cy="{y}" r="15" fill="{LIME}"/>'
                               f'<text x="{x}" y="{y + 6}" text-anchor="middle" font-size="17" font-weight="600" fill="{G}">{v}</text>'))
    return "\n".join(out)


C = card("Go down the left side")
ev1 = TRACE[:14]
w = {}
w[0], w[1], w[2] = at(C, "call eight"), at(C, "then five"), at(C, "then two")
w[3], w[4] = at(C, "empty spots"), at(C, "each answers")
w[5] = at(C, "two returns one", 1)
w[6], w[7] = at(C, "call six"), at(C, "then four")
w[10] = at(C, "four returns one", 1)
w[8], w[9] = (w[7] + 0.45 * (w[10] - w[7]), w[7] + 0.75 * (w[10] - w[7]))
w[11] = at(C, "no right child")
w[12] = at(C, "six returns two", 1)
w[13] = at(C, "returns three")
t1 = increasing([w[i] for i in range(14)], 0.25)
m1 = [(t1[0], "call 8", LW), (t1[1], "call 5", LW), (t1[2], "call 2", LW), (t1[3], "2 has no children: 0 and 0", MUT),
      (t1[5], "2 returns 1 + max(0, 0) = 1", LIME), (t1[6], "call 6", LW), (t1[7], "call 4", LW),
      (t1[10], "4 returns 1 + max(0, 0) = 1", LIME), (t1[11], "6 has no right child: 0", MUT),
      (t1[12], "6 returns 1 + max(1, 0) = 2", LIME), (t1[13], "5 returns 1 + max(1, 2) = 3", LIME)]
figs["WalkLeft"] = walk_scene(ev1, t1, msgs=m1)

C = card("Then the right side")
ev2 = TRACE[14:]
v = {}
v[0], v[1], v[2] = at(C, "call twelve"), at(C, "left spot"), at(C, "call nine")
v[3], v[4] = at(C, "a leaf"), at(C, "a leaf", 0) + 0.35
v[5] = at(C, "returns one")
v[6] = at(C, "and returns two", 1)
v[7] = at(C, "makes four")
t2 = increasing([v[i] for i in range(8)], 0.25)
t_larger = at(C, "the larger")
m2 = [(t2[0], "call 12", LW), (t2[1], "12 has no left child: 0", MUT), (t2[2], "call 9", LW), (t2[3], "9 has no children: 0 and 0", MUT),
      (t2[5], "9 returns 1 + max(0, 0) = 1", LIME), (t2[6], "12 returns 1 + max(0, 1) = 2", LIME),
      (t_larger, "8: the larger of 3 and 2 is 3", LW), (t2[7] - 0.4, "8 returns 1 + 3 = 4", LIME)]
figs["WalkRight"] = walk_scene(ev2, t2, pre_done=(2, 4, 6, 5), pre_active=(8,), pre_carriers=((2, 1), (4, 1), (6, 2), (5, 3)),
                               pre_empties=((2, "left"), (2, "right"), (4, "left"), (4, "right"), (6, "right")),
                               msgs=m2, final_badge=(t2[7], 4))
_rx, _ry = rest_point(WP, 5)
figs["WalkRight"] += "\n" + g("fade", t_larger, f'<circle cx="{_rx:.1f}" cy="{_ry:.1f}" r="14" fill="none" stroke="{LW}" stroke-width="2.5"/>')

# ====================================================================== Another way: the levels
C = card("Or count the levels")
l1, l2, l3, l4 = at(C, "level one"), at(C, "level two"), at(C, "level three"), at(C, "keep going")
l_none, l_num, l_bfs, l_nest = at(C, "has no children"), at(C, "number of levels"), at(C, "breadthfirst search"), at(C, "never nests calls")
LV = levels_trace(EX)
lv = []
band_y = [WP[8][1] + 50 * i for i in range(4)]
BH = 20
for i, t in enumerate((l1, l2, l3, l4)):
    lv.append(g("fade", t - 0.1, f'<rect x="8" y="{band_y[i] - BH - 2}" width="344" height="{2 * BH + 4}" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'))
lv.append(f'<rect class="fade" style="--d:{l_none:.2f}s" x="8" y="{band_y[3] + BH + 6}" width="344" height="24" rx="8" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="5 4"/>')
lv.append(bold(180, band_y[3] + BH + 22, "level 5: empty, stop", 12, MUT, cls="fade", d=l_none + 0.2))
lv.append(base_tree(WP, 16, 15))
for i, vals in enumerate(LV):
    t = (l1, l2, l3, l4)[i]
    for vv in vals:
        if vv in PARENT:
            lv.append(edge(WP, vv, LIME, 3.5, "draw", t - 0.1))
for i, vals in enumerate(LV):
    t = (l1, l2, l3, l4)[i]
    for vv in vals:
        lv.append(g("fade", t, node(WP, vv, "path", 16, 15)))
lv.append(readout(240, 26, 0.2))
lv.append(swap_text(180, 259, [(l1, "level 1: 8", LW), (l2, "level 2: 5, 12", LW), (l3, "level 3: 2, 6, 9", LW), (l4, "level 4: 4", LW),
                               (l_none, "next level is empty", MUT), (l_num, "4 levels: depth 4 ✓", LIME)], fs=15, min_gap=0.4))
figs["ByLevels"] = "\n".join(lv)
figs["ByLevels"] += "\n" + pill(110, 268, 140, 22, "Tree BFS · Part 8", l_bfs, fs=12)

# ====================================================================== The code
C = card("One small function")
cd_empty, cd_left, cd_right, cd_ret = at(C, "an empty spot"), at(C, "ask the left"), at(C, "then the right"), at(C, "return one plus")
cd_each = at(C, "each call does")
lines = source_lines("max_depth")
assert len(lines) == 6
cw = code_window(lines, y0=10, hls=[((1, 2), cd_empty, cd_left - 0.1), ((3,), cd_left, cd_right - 0.1), ((4,), cd_right, cd_ret - 0.1),
                                    ((5,), cd_ret, cd_each)])
cw += "\n" + g("fade", cd_each + 0.2, f'<rect x="8" y="196" width="344" height="68" rx="12" fill="{P}"/>'
                                      f'<text x="24" y="224" class="code" font-size="14" fill="{LW}"><tspan fill="{MUT}">answer = </tspan><tspan fill="{LIME}">max_depth</tspan>(root)</text>'
                                      f'<text x="24" y="250" class="code" font-size="14" fill="{MUT}">for the example tree</text>')
cw += "\n" + bold(336, 238, "4", 30, LIME, anchor="end", cls="pop", d=cd_each + 0.7)
figs["Code"] = cw

# ====================================================================== The cost
C = card("Each node is visited once")
x_vis, x_mil, x_tall, x_14, x_line = (at(C, "ten thousand visits"), at(C, "twelve million"), at(C, "as deep as the tree"),
                                      at(C, "fourteen"), at(C, "one long line"))
BX, BW = 16, 328


def bar(y, label, val, wd, col, d, ink_in=False):
    out = txt(BX, y, label, 13, MUT, anchor="start", cls="fade", d=d - 0.2)
    out += f'<rect class="grow" style="--d:{d:.2f}s" x="{BX}" y="{y + 8}" width="{max(3, wd):g}" height="22" rx="{min(6, max(3, wd) / 2):g}" fill="{col}"/>'
    if ink_in:
        out += bold(BX + BW - 8, y + 25, val, 14, INK, anchor="end", cls="fade", d=d + 0.7)
    else:
        out += bold(BX + max(3, wd) + 8, y + 25, val, 14, col, anchor="start", cls="fade", d=d + 0.5)
    return out


ct = [bold(180, 22, "the spine tree: 10,000 nodes", 14, LW, cls="fade", d=0.2)]
ct.append(bar(40, "node visits", "10,000", 328 * 10_000 / COPIES, LIME, x_vis))
ct.append(bar(94, "values written by the every-path way", f"{COPIES:,}", BW, CORAL, x_mil, ink_in=True))
ct.append(bold(180, 154, "calls stacked at once", 14, LW, cls="fade", d=x_tall - 0.3))
ct.append(bar(170, "shortest tree of 10,000 nodes", "14", 328 * 14 / 10_000, LIME, x_14))
ct.append(bar(224, "one long line", "10,000", BW, CORAL, x_line, ink_in=True))
figs["Cost"] = "\n".join(ct)

# ====================================================================== Watch out
C = card("An empty spot is zero")
w_slip, w_leaf, w_big, w_empty, w_nodes, w_links = (at(C, "a common slip"), at(C, "every leaf returns"), at(C, "one too big"),
                                                   at(C, "an empty tree"), at(C, "counts nodes"), at(C, "count links"))


BUG_SRC = [l.strip() for l in SRC.split("def depth_bug_empty_is_one")[1].split("\n")[:4]]
assert BUG_SRC[2:4] == ["if not node:", "return 1"], BUG_SRC


def mini_code(x, title, ret, col, d):
    return g("up", d, f'<rect x="{x}" y="10" width="168" height="84" rx="12" fill="{P}" stroke="{col}" stroke-width="2"/>'
                      f'<text x="{x + 84}" y="32" text-anchor="middle" font-size="13" font-weight="600" fill="{col}">{title}</text>'
                      f'<text x="{x + 14}" y="58" class="code" font-size="13" fill="{LIME}">if not node:</text>'
                      f'<text x="{x + 30}" y="78" class="code" font-size="13" fill="{col}">return {ret}</text>')


wo = [mini_code(8, "the slip", 1, CORAL, w_slip), mini_code(184, "right", 0, LIME, w_slip + 0.5)]
wo.append(bold(92, 124, "leaf = 1 + max(1, 1)", 13, LW, cls="fade", d=w_leaf, code=True))
wo.append(bold(92, 146, "= 2 ✗", 17, CORAL, cls="pop", d=w_leaf + 0.5))
wo.append(bold(268, 124, "leaf = 1 + max(0, 0)", 13, LW, cls="fade", d=w_leaf + 0.3, code=True))
wo.append(bold(268, 146, "= 1 ✓", 17, LIME, cls="pop", d=w_leaf + 0.8))
wo.append(g("fade", w_big, f'<rect x="8" y="160" width="344" height="40" rx="10" fill="{P}"/>'
                          + bold(24, 185, "our example", 14, MUT, anchor="start")
                          + bold(160, 185, "5 ✗", 16, CORAL) + bold(206, 185, "4 ✓", 16, LIME)
                          + bold(336, 185, "too big by 1", 13, MUT, anchor="end")))
wo.append(g("fade", w_empty, f'<rect x="8" y="206" width="344" height="40" rx="10" fill="{P}"/>'
                            + bold(24, 231, "an empty tree", 14, MUT, anchor="start")
                            + bold(160, 231, "1 ✗", 16, CORAL) + bold(206, 231, "0 ✓", 16, LIME)))
wo.append(g("fade", w_nodes, f'<rect x="8" y="252" width="344" height="38" rx="10" fill="{P}"/>'
                            + bold(24, 276, "one lone node", 14, MUT, anchor="start")
                            + bold(170, 276, "links: 0", 14, MUT) + bold(270, 276, "nodes: 1 ✓", 14, LIME)))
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
    assert 'id="' not in body and "None" not in body.replace(">None<", ""), name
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
