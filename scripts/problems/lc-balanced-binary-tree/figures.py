"""Generate the lc-balanced-binary-tree short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-balanced-binary-tree/figures.py src/components/shorts/figures/lc-balanced-binary-tree
Set SHORT_YAML to read a draft YAML instead of src/content/shorts/<slug>.yaml.
Walk timings come from public/shorts/<slug>/audio/manifest.json when it exists and matches the card text;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (BEFORE, EXAMPLE, balanced_bug, balanced_top_down, build, check, check_trace, example,  # noqa: E402
                      full, height, is_balanced, one_pass_visits, top_down_trace, top_down_visits, watch_out_tree)

OUT = sys.argv[1]
SLUG = "lc-balanced-binary-tree"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example and the numbers the cards state ----------
assert BEFORE == [30, 17, 42, 8, None, 36, 50] and EXAMPLE == BEFORE + [3, 11]
assert is_balanced(build(BEFORE)) and balanced_top_down(build(BEFORE))
assert not is_balanced(example()) and not balanced_top_down(example())
assert top_down_trace(example()) == [(30, 3, 2, True), (17, 2, 0, False)]
TRACE = check_trace(example())
assert len(TRACE) == 15 and TRACE[11] == ("return", 8, 1, 1, 2) and TRACE[13] == ("return", 17, 2, 0, -1)
assert TRACE[14] == ("return", 30, -1, None, -1)
assert top_down_visits(full(15)) == 34
VIS_TD, VIS_ONE = top_down_visits(full(5000)), one_pass_visits(full(5000))
assert (VIS_TD, VIS_ONE) == (51_822, 5000) and height(full(5000)) == 13
assert balanced_bug(watch_out_tree()) and not is_balanced(watch_out_tree())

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


# ---------- tree drawing (the example tree, and the smaller one inside it) ----------
PARENT = {17: 30, 42: 30, 8: 17, 36: 42, 50: 42, 3: 8, 11: 8}
INORDER = {3: 0, 8: 1, 11: 2, 17: 3, 30: 4, 36: 5, 42: 6, 50: 7}
LEVEL = {30: 0, 17: 1, 42: 1, 8: 2, 36: 2, 50: 2, 3: 3, 11: 3}
SMALL = [v for v in INORDER if v not in (3, 11)]
ALL = list(INORDER)


def _check_tree(n):
    for side, kid in (("l", n.left), ("r", n.right)):
        if kid:
            assert PARENT[kid.val] == n.val
            assert (INORDER[kid.val] < INORDER[n.val]) == (side == "l")
            assert LEVEL[kid.val] == LEVEL[n.val] + 1
            _check_tree(kid)


_check_tree(example())


def layout(y0, dy, x0=36, dx=41):
    return {v: (x0 + dx * INORDER[v], y0 + dy * LEVEL[v]) for v in INORDER}


STATE = {"on": (LW, G), "path": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK)}


def node(pos, v, state="on", r=17, fs=15, label=None):
    x, y = pos[v]
    fill, ink = STATE[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v if label is None else label))}</text>')


def edge(pos, child, color=MUT, w=2, cls="", d=None):
    (x1, y1), (x2, y2) = pos[PARENT[child]], pos[child]
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def edges_of(pos, vals=ALL):
    return "\n".join(edge(pos, c) for c in PARENT if c in vals)


def nodes_of(pos, vals=ALL, r=17, fs=15):
    return "\n".join(node(pos, v, "on", r, fs) for v in vals)


def tree(pos, vals=ALL, r=17, fs=15):
    return edges_of(pos, vals) + "\n" + nodes_of(pos, vals, r, fs)


def tag(x, y, s, fill=P, ink=LIME, stroke=LIME, w=None, fs=13, h=20):
    """A small labelled box centred at x, y."""
    w = w or max(22, len(s) * fs * 0.62 + 12)
    return (f'<rect x="{x - w / 2:g}" y="{y - h / 2:g}" width="{w:g}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(s)}</text>')


def ring(pos, v, color=LW, r=23, w=3):
    x, y = pos[v]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/>'


def badge(x, y, s, fill=LIME, ink=G, r=10, fs=12):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:.1f}" y="{y + fs * 0.36:.1f}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(s))}</text>')


def rest_point(pos, child, u=0.47):
    (px, py), (cx, cy) = pos[PARENT[child]], pos[child]
    return px + (cx - px) * u, py + (cy - py) * u


def carrier(pos, child, value, t, fill=LIME, ink=G, static=False):
    """A child's answer slides up its edge and rests near the parent."""
    rx, ry = rest_point(pos, child)
    cx, cy = pos[child]
    body = badge(rx, ry, value, fill, ink)
    if static:
        return body
    return g("fade", t, walk2(body, [(t, cx - rx, cy - ry)]))


def empty_spot(pos, parent, side, t=None, r=10):
    """A dashed empty spot under a node with no child there, showing its height 0."""
    px, py = pos[parent]
    x, y = px + (-17 if side == "left" else 17), py + 36
    body = (f'<path d="M{px + (-7 if side == "left" else 7):g} {py + 15:g} L{x:g} {y - r:g}" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3" fill="none"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{G}" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3"/>'
            f'<text x="{x:g}" y="{y + 4.3:g}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{MUT}">0</text>')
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

# ====================================================================== Cover: two trees and their answers
def mini(x0, vals):
    pos = layout(68, 46, x0, 19.5)
    return tree(pos, vals, 11, 12)


cov = [bold(180, 30, "balanced?", 18, LW, cls="fade", d=0.2)]
cov.append(f'<rect x="8" y="46" width="166" height="234" rx="14" fill="{P}"/><rect x="186" y="46" width="166" height="234" rx="14" fill="{P}"/>')
cov.append(g("up", 0.3, mini(23, SMALL)))
cov.append(g("up", 0.6, mini(201, ALL)))
cov.append(bold(91, 258, "true ✓", 20, LIME, cls="pop", d=1.2))
cov.append(bold(269, 258, "false ✗", 20, CORAL, cls="pop", d=1.7))
figs["Cover"] = "\n".join(cov)

# ====================================================================== The problem: every node is fine
C = card("At every node, compare the two sides")
p_child, p_height, p_path, p_empty, p_fine, p_every = (at(C, "at most two children"), at(C, "the height of a side"), at(C, "longest path down"),
                                                        at(C, "an empty side"), at(C, "a node is fine"), at(C, "every node here"))
BP = layout(46, 66)
pr = [edges_of(BP, SMALL)]
for v in (17, 42):
    pr.append(edge(BP, v, LIME, 4, "draw", p_child))
# the longest path on the left side of 30: 17 then 8
pr.append(g("out", p_empty - 0.1, edge(BP, 8, LIME, 5, "draw", p_path)))
pr.append(nodes_of(BP, SMALL))
left_side = node(BP, 17, "path") + node(BP, 8, "path")
pr.append(g("out", p_empty - 0.1, g("fade", p_height, left_side)))
pr.append(g("out", p_empty - 0.1, g("fade", p_path + 0.3, tag(84, 122, "height 2", w=76))))
ex, ey = BP[17][0] + 28, BP[17][1] + 42
pr.append(g("out", p_fine - 0.1, g("fade", p_empty, f'<path d="M{BP[17][0] + 8} {BP[17][1] + 14} L{ex} {ey - 11}" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3"/>'
                                   f'<circle cx="{ex}" cy="{ey}" r="11" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3"/>'
                                   + txt(ex, ey + 4.5, "0", 13, LW, extra=' font-weight="600" class="code"'))))
LAB = {30: (BP[30][0], BP[30][1] - 29), 17: (BP[17][0] - 46, BP[17][1] - 6), 42: (BP[42][0] + 46, BP[42][1] - 6),
       8: (BP[8][0], BP[8][1] + 32), 36: (BP[36][0], BP[36][1] + 32), 50: (BP[50][0], BP[50][1] + 32)}
HTS = {30: (2, 2), 17: (1, 0), 42: (1, 1), 8: (0, 0), 36: (0, 0), 50: (0, 0)}
for k, v in enumerate((8, 36, 50, 17, 42, 30)):
    pr.append(g("pop", p_fine + 0.18 * k, tag(*LAB[v], "%d · %d" % HTS[v], w=48)))
    x, y = BP[v]
    dx, dy = {30: (20, -7), 42: (-17, -13)}.get(v, (17, -13))     # clear of the height tags
    pr.append(g("pop", p_every + 0.15 * k, badge(x + dx, y + dy, "✓", LIME, G, 9, 12)))
pr.append(readout(246, 42, 0.2))
pr.append(swap_text(180, 272, [(0.3, "two children at most", LW), (p_height, "height: nodes on the longest path", LW),
                               (p_empty, "an empty side: height 0", LW), (p_fine, "fine: heights differ by 0 or 1", LW),
                               (p_every, "all fine: balanced ✓", LIME)], fs=15, min_gap=0.5))
figs["TheProblem"] = "\n".join(pr)

# ====================================================================== The problem: one bad node
C = card("One bad node spoils the whole tree")
o_hang, o_under, o_seven, o_left, o_right, o_differ, o_fails, o_top, o_three, o_false = (
    at(C, "now hang three"), at(C, "under eight"), at(C, "seventeen has"), at(C, "height two"), at(C, "empty right side"),
    at(C, "differ by two"), at(C, "seventeen fails"), at(C, "the top node"), at(C, "three and two"), at(C, "answer is false"))
OP = layout(30, 56)
ob = [edges_of(OP, SMALL)]
for v in (3, 11):
    ob.append(g("fade", o_hang, edge(OP, v, LIME, 3)))
ob.append(nodes_of(OP, SMALL))
for v in (3, 11):
    t_new = o_hang + (0.4 if v == 11 else 0.1)
    ob.append(g("fade", t_new, g("drop", t_new, node(OP, v, "path"))))
ob.append(g("out", o_fails - 0.1, g("fade", o_seven, ring(OP, 17))))
box = f'<rect x="12" y="{OP[8][1] - 26}" width="134" height="{OP[3][1] - OP[8][1] + 48}" rx="14" fill="none" stroke="{LIME}" stroke-width="3" stroke-dasharray="7 5"/>'
ob.append(g("fade", o_left, box))
ob.append(g("fade", o_left, bold(20, OP[8][1] - 34, "height 2", 13, LIME, anchor="start")))
ob.append(empty_spot(OP, 17, "right", o_right))
ob.append(g("fade", o_fails, node(OP, 17, "bad")))
ob.append(g("pop", o_differ, tag(OP[17][0] - 52, OP[17][1] - 10, "2 · 0 ✗", CORAL, INK, CORAL, w=62)))
ob.append(g("fade", o_top, ring(OP, 30, LIME)))
ob.append(g("pop", o_three, tag(OP[30][0] + 62, OP[30][1] - 4, "3 · 2 ✓", w=62)))
ob.append(readout(246, 44, 0.2))
ob.append(swap_text(180, 273, [(0.3, "balanced so far ✓", LIME), (o_hang, "3 and 11 join, under 8", LW), (o_left, "17: left height 2", LW), (o_right, "17: right height 0", LW),
                               (o_differ, "gap at 17 is 2: not allowed", CORAL), (o_three, "top node: 3 and 2, gap 1", LIME),
                               (o_false, "answer: false", CORAL)], fs=16, min_gap=0.45))
figs["OneBadNode"] = "\n".join(ob)

# ====================================================================== The rules
C = card("Heights matter")
r_range, r_neg, r_empty, r_many, r_close = (at(C, "between zero and five thousand"), at(C, "can be negative"), at(C, "an empty tree"),
                                            at(C, "one side may hold"), at(C, "heights stay close"))
ru = [pill(96, 10, 168, 28, "0 to 5,000 nodes", r_range)]
ru.append(g("up", r_empty, f'<rect x="8" y="50" width="100" height="168" rx="12" fill="{P}"/>'
                           f'<text x="58" y="74" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">empty tree</text>'
                           f'<circle cx="58" cy="128" r="18" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>'
                           f'<text x="58" y="134" text-anchor="middle" font-size="16" fill="{MUT}">∅</text>'))
ru.append(bold(58, 196, "true ✓", 17, LIME, cls="pop", d=r_empty + 0.4))
# a lopsided but balanced tree: 7 nodes on the left, 4 on the right, both of height 3
NODES = {"t": (236, 78), "L": (184, 112), "R": (292, 112), "La": (160, 146), "Lb": (208, 146), "Ra": (270, 146), "Rb": (316, 146),
         "L1": (148, 178), "L2": (172, 178), "L3": (196, 178), "L4": (220, 178), "R1": (258, 178)}
LINKS = [("t", "L"), ("t", "R"), ("L", "La"), ("L", "Lb"), ("R", "Ra"), ("R", "Rb"),
         ("La", "L1"), ("La", "L2"), ("Lb", "L3"), ("Lb", "L4"), ("Ra", "R1")]
body = f'<rect x="118" y="50" width="234" height="168" rx="12" fill="{P}"/>'
body += "".join(f'<path d="M{NODES[a][0]} {NODES[a][1]} L{NODES[b][0]} {NODES[b][1]}" stroke="{MUT}" stroke-width="2"/>' for a, b in LINKS)
body += "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{LW}"/>' for x, y in NODES.values())
ru.append(g("up", r_many - 0.2, body))
ru.append(bold(174, 208, "7 nodes", 14, LW, cls="fade", d=r_many + 0.2))
ru.append(bold(296, 208, "4 nodes", 14, LW, cls="fade", d=r_many + 0.5))
ru.append(bold(180, 244, "both sides have height 3: fine ✓", 15, LIME, cls="pop", d=r_close))
ru.append(f'<g class="fade" style="--d:{r_neg:.2f}s">' + txt(180, 278, "values -10,000 to 10,000: never matter", 13, MUT) + "</g>")
figs["TheRules"] = "\n".join(ru)

# ====================================================================== Think first: only the top?
C = card("Is checking the top node enough")
q_top, q_three, q_not, q_every, q_each, q_where = (at(C, "the top node here"), at(C, "height three and two"), at(C, "tree is not balanced"),
                                                   at(C, "every node not just"), at(C, "each node needs"), at(C, "where could"))
QP = layout(40, 58)
tq = [tree(QP)]
tq.append(g("fade", q_top, ring(QP, 30, LIME)))
tq.append(g("pop", q_three, tag(QP[30][0] + 66, QP[30][1] - 6, "3 · 2 ✓", w=62)))
for k, v in enumerate((17, 42, 8, 36, 50, 3, 11)):
    x, y = QP[v]
    tq.append(g("pop", q_each + 0.14 * k, badge(x + 16, y - 14, "?", CORAL, INK, 10, 13)))
tq.append(readout(246, 44, 0.2))
tq.append(swap_text(180, 273, [(q_top, "top node: 3 and 2", LW), (q_not, "but the tree is not balanced", CORAL),
                               (q_every, "every node must pass", LW), (q_where, "where do the heights come from?", LIME)], fs=16, min_gap=0.45))
figs["TopNodeOnly"] = "\n".join(tq)

# ====================================================================== The obvious way: measure, then measure again
C = card("Measure both sides at every node")
m_start, m_left = at(C, "start at the top"), at(C, "measuring the left side")
m_seq = [at(C, "visits seventeen eight three and eleven", 1), at(C, "visits seventeen eight three and eleven", 2),
         at(C, "visits seventeen eight three and eleven", 3), at(C, "visits seventeen eight three and eleven", 5)]
m_right, m_pass, m_move = at(C, "then measure the right"), at(C, "thirty passes"), at(C, "move down to seventeen")
m_seq2 = [at(C, "eight three and eleven are", 0), at(C, "eight three and eleven are", 1), at(C, "eight three and eleven are", 3)]
m_gap2, m_stop = at(C, "gap is two"), at(C, "so stop")
MP = layout(32, 56)
mm = [tree(MP)]
mm.append(g("out", m_move - 0.1, g("fade", m_start, ring(MP, 30))))
mm.append(g("fade", m_move, ring(MP, 17)))
count_first = dict(zip((17, 8, 3, 11), m_seq))
for k, v in enumerate((42, 36, 50)):
    count_first[v] = m_right + 0.3 + 0.25 * k
count_second = dict(zip((8, 3, 11), increasing(m_seq2, 0.2)))
for v, t in count_first.items():
    x, y = MP[v]
    t2 = count_second.get(v)
    lit = g("fade", t, node(MP, v, "path"))
    mm.append(lit if v not in count_second else g("out", t2 - 0.1, lit))
    b1 = g("pop", t, badge(x + 17, y - 13, 1, LW, G, 9, 12))
    if t2:
        b1 = g("out", t2 - 0.1, b1)
        mm.append(g("fade", t2, node(MP, v, "path") + ring(MP, v, CORAL, 20, 2.5)))
        mm.append(g("pop", t2, badge(x + 17, y - 13, 2, CORAL, INK, 10, 13)))
    mm.append(b1)
mm.append(g("fade", m_gap2 + 0.2, node(MP, 17, "bad")))
mm.append(readout(236, 56, 0.2))
mm.append(swap_text(180, 259, [(m_left, "30: measure the left side", LW), (m_right, "30: measure the right side", LW),
                               (m_pass - 0.5, "30: heights 3 and 2, gap 1 ✓", LIME), (m_move, "17: measure again", LW),
                               (m_gap2, "17: heights 2 and 0, gap 2 ✗", CORAL), (m_stop, "stop: answer false", CORAL)], fs=15, min_gap=0.4))
mm.append(swap_text(180, 281, [(0.3, "height visits: 0", MUT), (m_seq[0], "height visits: 1", MUT), (m_seq[1], "height visits: 2", MUT),
                               (m_seq[2], "height visits: 3", MUT), (m_seq[3], "height visits: 4", MUT), (m_right + 0.8, "height visits: 7", MUT),
                               (count_second[8], "height visits: 8", CORAL), (count_second[3], "height visits: 9", CORAL),
                               (count_second[11], "height visits: 10", CORAL)], fs=13, min_gap=0.15))
assert top_down_visits(example()) == 10
figs["MeasureAgain"] = "\n".join(mm)

# ====================================================================== The cost: the same nodes again and again
C = card("The same nodes are measured")
c_once, c_full, c_34, c_five, c_52, c_thrown = (at(C, "once for every node above"), at(C, "full tree of fifteen"), at(C, "thirty four visits"),
                                                at(C, "with five thousand"), at(C, "fifty two thousand"), at(C, "thrown away"))
rv = [txt(180, 18, "how many times each node is measured", 13, MUT, extra=' font-weight="600"', cls="fade", d=0.2)]
FX = lambda level, i: 8 + 344 / (2 ** level) * (i + 0.5)
FY = [42, 80, 118, 156]
for level in range(1, 4):
    for i in range(2 ** level):
        rv.append(f'<path d="M{FX(level - 1, i // 2):g} {FY[level - 1]} L{FX(level, i):g} {FY[level]}" stroke="{MUT}" stroke-width="2"/>')
TIMES = [0.3, c_once, c_once + 0.6, c_once + 1.2]
FILL = [(LW, G), (LIME, G), (LIME, G), (CORAL, INK)]
total = 0
for level in range(4):
    for i in range(2 ** level):
        total += level
        x, y = FX(level, i), FY[level]
        rv.append(f'<circle cx="{x:g}" cy="{y}" r="14" fill="{MID}"/>')
        fill, ink = FILL[level]
        rv.append(g("pop", max(TIMES[level], 0.3) + 0.03 * i, badge(x, y, level, fill, ink, 14, 14)))
assert total == 34
rv.append(g("pop", c_34, f'<rect x="84" y="178" width="192" height="30" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
                         + bold(180, 199, "34 visits for 15 nodes", 15, CORAL)))
rv.append(txt(16, 238, "nodes", 13, MUT, anchor="start", cls="fade", d=c_five))
BX, BW = 92, 260
rv.append(f'<rect class="grow" style="--d:{c_five:.2f}s" x="{BX}" y="226" width="{BW * VIS_ONE / VIS_TD:.1f}" height="18" rx="5" fill="{LIME}"/>')
rv.append(bold(BX + BW * VIS_ONE / VIS_TD + 8, 240, "5,000", 14, LIME, anchor="start", cls="fade", d=c_five + 0.5))
rv.append(txt(16, 270, "visits", 13, MUT, anchor="start", cls="fade", d=c_52))
rv.append(f'<rect class="grow" style="--d:{c_52:.2f}s" x="{BX}" y="256" width="{BW}" height="22" rx="6" fill="{CORAL}"/>')
rv.append(bold(BX + BW - 8, 272, f"about {round(VIS_TD, -3):,}", 14, INK, anchor="end", cls="fade", d=c_52 + 0.7))
figs["RepeatedVisits"] = "\n".join(rv)

# ====================================================================== The key idea
C = card("Let each node report its height")
k_pat, k_ask, k_back, k_cmp, k_up, k_once = (at(C, "this is the tree"), at(C, "asks its left child"), at(C, "hands back its height"),
                                             at(C, "compares the two"), at(C, "passes its own height"), at(C, "one visit"))
NX, NY, LX, RX, CY = 180, 96, 92, 268, 162
kk = [pill(96, 10, 168, 26, "Tree DFS · Part 9", k_pat, fs=13)]
for cx in (LX, RX):
    kk.append(f'<path class="fade" style="--d:{k_ask:.2f}s" d="M{NX + (-18 if cx < NX else 18)} {NY + 16} L{cx} {CY - 16}" stroke="{MUT}" stroke-width="3" fill="none" stroke-linecap="round"/>')
kk.append(g("pop", 0.3, f'<circle cx="{NX}" cy="{NY}" r="25" fill="{LW}"/>' + bold(NX, NY + 5, "node", 15, G)))
for cx, name in ((LX, "left"), (RX, "right")):
    kk.append(g("fade", k_ask + (0.4 if name == "right" else 0),
                f'<circle cx="{cx}" cy="{CY}" r="17" fill="{LW}"/>'
                f'<path d="M{cx} {CY + 18} L{cx - 36} {CY + 54} L{cx + 36} {CY + 54} Z" fill="{P}" stroke="{MUT}" stroke-width="2"/>'
                + txt(cx, CY + 72, f"{name} side", 13, MUT)))
# the heights climb back to the node
for cx, val in ((LX, 2), (RX, 1)):
    mx, my = (cx + NX) / 2, (CY + NY) / 2 - 2
    kk.append(g("fade", k_back, walk2(badge(mx, my, val, LIME, G, 13, 15), [(k_back, cx - mx, CY - my)])))
kk.append(g("pop", k_cmp, tag(NX, NY + 62, "gap 1 ✓", w=76, fs=13)))
kk.append(g("fade", k_up, f'<path d="M{NX} {NY - 28} L{NX} {NY - 52}" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'
                          f'<path d="M{NX - 7} {NY - 45} L{NX} {NY - 53} L{NX + 7} {NY - 45}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'))
kk.append(g("pop", k_up + 0.3, badge(NX + 28, NY - 42, 3, LIME, G, 13, 15)))
kk.append(readout(248, 40, 0.2))
kk.append(swap_text(180, 273, [(0.3, "one node and its two sides", LW), (k_ask, "ask both children first", LW), (k_back, "they answer 2 and 1", LW), (k_cmp, "gap 1: this node is fine", LIME),
                               (k_up, "pass up 1 + 2 = 3", LIME), (k_once, "one visit: check and height", LIME)], fs=16, min_gap=0.45))
figs["ReportHeight"] = "\n".join(kk)

# ====================================================================== Why it works: minus one
C = card("Minus one means already broken")
w_neg, w_msg, w_hears, w_up, w_any = (at(C, "a height is never negative"), at(C, "so minus one"), at(C, "a node that hears"),
                                      at(C, "straight up"), at(C, "once any node fails"))
bs = [txt(16, 36, "a height:", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=w_neg)]
for k, v in enumerate((0, 1, 2, 3)):
    bs.append(g("pop", w_neg + 0.2 * k, tag(110 + 42 * k, 31, str(v), w=32, fs=15, h=28)))
bs.append(txt(16, 76, "broken:", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=w_msg))
bs.append(g("pop", w_msg + 0.2, tag(110, 71, "-1", CORAL, INK, CORAL, w=32, fs=15, h=28)))
CH = [(190, 112), (146, 164), (102, 216)]      # top, middle, the node that fails
SIB = [(234, 164), (190, 216)]                  # what the upper two never have to look at
for (ax, ay), (bx_, by_) in ((CH[0], CH[1]), (CH[1], CH[2]), (CH[0], SIB[0]), (CH[1], SIB[1])):
    bs.append(f'<path d="M{ax} {ay} L{bx_} {by_}" stroke="{MUT}" stroke-width="2"/>')
for x, y in CH + SIB:
    bs.append(f'<circle cx="{x}" cy="{y}" r="17" fill="{LW}"/>')
bs.append(g("fade", w_msg + 0.5, f'<circle cx="{CH[2][0]}" cy="{CH[2][1]}" r="17" fill="{CORAL}"/>' + bold(CH[2][0], CH[2][1] + 5, "✗", 16, INK)))
for k, (i, t) in enumerate(((1, w_hears), (0, w_up))):
    (x, y), (cx, cy) = CH[i], CH[i + 1]
    mx, my = (x + cx) / 2, (y + cy) / 2
    bs.append(g("fade", t, walk2(badge(mx, my, -1, CORAL, INK, 12, 13), [(t, cx - mx, cy - my)])))
    bs.append(g("fade", t + 0.6, f'<circle cx="{x}" cy="{y}" r="17" fill="{CORAL}"/>'))
for x, y in SIB:
    bs.append(g("fade", w_up + 0.8, f'<circle cx="{x}" cy="{y}" r="17" fill="{MID}" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 3"/>'))
bs.append(g("fade", w_up + 0.8, txt(264, 170, "not asked", 13, MUT, anchor="start") + txt(220, 222, "not asked", 13, MUT, anchor="start")))
bs.append(readout(246, 42, w_any - 0.1))
bs.append(bold(180, 272, "one broken node: the answer is false", 15, CORAL, cls="fade", d=w_any))
figs["BrokenSignal"] = "\n".join(bs)


# ====================================================================== The walks
WP = layout(30, 54)


def walk_scene(events, times, msgs, pre_done=(), pre_active=(), pre_carriers=(), pre_empties=(), extra=""):
    pos = WP
    edges, over, carriers, dots = [], [], [], []
    returned = {e[1]: t for e, t in zip(events, times) if e[0] == "return"}
    for v in pre_done:
        over.append(node(pos, v, "done"))
    for v in pre_active:
        over.append(node(pos, v, "path") if v not in returned else g("out", returned[v] + 0.05, node(pos, v, "path")))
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
            lit_node = g("fade", t, node(pos, v, "path"))
            over.append(lit_node if t_ret is None else g("out", t_ret + 0.05, lit_node))
        elif e[0] == "empty":
            dots.append(empty_spot(pos, e[1], e[2], t))
    for e, t in zip(events, times):
        if e[0] == "return":
            v, res = e[1], e[4]
            bad = res == -1
            over.append(g("fade", t, node(pos, v, "bad" if bad else "done")))
            if v in PARENT:
                carriers.append(carrier(pos, v, res, t, CORAL if bad else LIME, INK if bad else G))
    out = [tree(pos)] + edges + dots + over + carriers
    out.append(extra)
    out.append(readout(252, 38, 0.2))
    out.append(swap_text(180, 276, msgs, fs=15, min_gap=0.5))
    return "\n".join(x for x in out if x)


C = card("Heights climb up from the bottom")
ev1 = TRACE[:12]
w = [at(C, "call thirty"), at(C, "then seventeen"), at(C, "then eight"), at(C, "then three"),
     at(C, "two empty sides"), at(C, "zero and zero"), at(C, "returns one", 0, 1),
     at(C, "eleven does"), at(C, "does the same"), at(C, "does the same", 2), at(C, "returns one", 0, 2), at(C, "eight returns two")]
t1 = increasing(w, 0.22)
m1 = [(t1[0], "call 30", LW), (t1[1], "call 17", LW), (t1[2], "call 8", LW), (t1[3], "call 3", LW),
      (t1[4], "3: both sides empty, 0 and 0", MUT), (t1[6], "3 returns 1 + max(0, 0) = 1", LIME),
      (t1[7], "call 11", LW), (t1[10], "11 returns 1 + max(0, 0) = 1", LIME),
      (at(C, "eight sees"), "8 sees 1 and 1: gap 0 ✓", LW), (t1[11], "8 returns 1 + max(1, 1) = 2", LIME)]
figs["WalkUp"] = walk_scene(ev1, t1, m1)

C = card("Seventeen fails")
ev2 = TRACE[12:]
s_ask, s_empty, s_zero, s_differ, s_ret, s_hears, s_once, s_never, s_false = (
    at(C, "asks its right side"), at(C, "it is empty"), at(C, "so zero"), at(C, "differ by two"), at(C, "returns minus one"),
    at(C, "thirty hears"), at(C, "at once"), at(C, "never visited"), at(C, "answer is false"))
t2 = increasing([s_zero, s_ret, s_once], 0.3)
grey = "".join(edge(WP, v, MID, 3) for v in (36, 50)) + "".join(node(WP, v, "done") for v in (42, 36, 50))
box = (f'<rect x="{WP[36][0] - 24}" y="{WP[42][1] - 27}" width="{WP[50][0] - WP[36][0] + 46}" height="{WP[36][1] - WP[42][1] + 52}" rx="14" '
       f'fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="6 5"/>')
extra = g("fade", s_never - 0.4, grey + box + bold((WP[36][0] + WP[50][0]) / 2, WP[36][1] + 42, "never visited", 14, MUT))
extra += g("pop", s_false, tag(WP[30][0] + 68, WP[30][1], "false ✗", CORAL, INK, CORAL, w=78, fs=15, h=26))
m2 = [(0.3, "17 has heard from the left: 2", LW), (s_ask, "17: now the right side", LW), (s_empty, "empty: height 0", MUT), (s_differ, "17: 2 and 0, gap 2 ✗", CORAL),
      (t2[1], "17 returns -1", CORAL), (s_hears, "30 hears -1 from the left", CORAL), (t2[2], "30 returns -1 at once", CORAL),
      (s_never, "42, 36 and 50 are never asked", MUT), (s_false, "answer: false", CORAL)]
figs["WalkStop"] = walk_scene(ev2, t2, m2, pre_done=(3, 11, 8), pre_active=(30, 17),
                              pre_carriers=((3, 1), (11, 1), (8, 2)),
                              pre_empties=((3, "left"), (3, "right"), (11, "left"), (11, "right")), extra=extra)

# ====================================================================== The code
C = card("One helper returns a height")
cd_empty, cd_left, cd_right, cd_gap, cd_ret = (at(C, "an empty spot"), at(C, "ask the left"), at(C, "ask the right"),
                                               at(C, "if the gap"), at(C, "otherwise return"))
lines = source_lines("check")
wrap = source_lines("is_balanced")
assert len(lines) == 12 and len(wrap) == 2
LH, Y0 = 17.5, 4


def rows(ls, first_y, d0):
    out = []
    for i, (ind, parts) in enumerate(ls):
        y = first_y + i * LH
        assert 22 + 16 * ind + sum(len(t) for t, _ in parts) * 13 * 0.6 <= 348, parts
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y:g}" font-size="13" fill="{LW}">{spans}</text>')
    return out


FIRST = Y0 + 38
SECOND = FIRST + 12 * LH + 10
cw = [f'<rect x="8" y="{Y0}" width="344" height="284" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      f'<circle cx="26" cy="{Y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{Y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{Y0 + 14}" r="4" fill="{LIME}"/>']
for idxs, t_in, t_out in (((1, 2), cd_empty, cd_left - 0.1), ((3, 4, 5), cd_left, cd_right - 0.1), ((6, 7, 8), cd_right, cd_gap - 0.1),
                          ((9, 10), cd_gap, cd_ret - 0.1), ((11,), cd_ret, None)):
    for i in idxs:
        cw.append(flash(f'<rect x="14" y="{FIRST + i * LH - 13:g}" width="332" height="{LH - 0.5:g}" rx="4" fill="{MID}"/>', t_in, t_out))
cw += rows(lines, FIRST, 0.2) + rows(wrap, SECOND, 1.2)
assert SECOND + LH <= Y0 + 284
figs["Code"] = "\n".join(cw)

# ====================================================================== The cost
C = card("Every node is visited once")
x_five, x_52, x_tall, x_line, x_raise = (at(C, "five thousand nodes"), at(C, "fifty two thousand"), at(C, "calls stack"),
                                         at(C, "a very long line"), at(C, "raise it"))


def bar(y, label, val, wd, col, d, ink_in=False):
    out = txt(16, y, label, 13, MUT, anchor="start", cls="fade", d=max(0.2, d - 0.2))
    out += f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y + 8}" width="{max(3, wd):g}" height="22" rx="{min(6, max(3, wd) / 2):g}" fill="{col}"/>'
    if ink_in:
        out += bold(336, y + 25, val, 14, INK, anchor="end", cls="fade", d=d + 0.7)
    else:
        out += bold(16 + max(3, wd) + 8, y + 25, val, 14, col, anchor="start", cls="fade", d=d + 0.5)
    return out


ct = [bold(180, 22, "visits on a full tree of 5,000 nodes", 14, LW, cls="fade", d=0.2)]
ct.append(bar(46, "one pass", "at most 5,000", 328 * VIS_ONE / VIS_TD, LIME, x_five))
ct.append(bar(100, "measure at every node", f"{VIS_TD:,}", 328, CORAL, x_52, ink_in=True))
ct.append(bold(180, 160, "one pass: calls stacked at once", 14, LW, cls="fade", d=x_tall))
ct.append(bar(182, "full tree of 5,000 nodes", "13", 328 * height(full(5000)) / 5000, LIME, x_tall + 0.3))
ct.append(bar(236, "a line of 5,000 nodes", "5,000", 328, CORAL, x_line, ink_in=True))
ct.append(g("fade", x_raise, bold(336, 288, "past Python's default limit", 13, CORAL, anchor="end")))
figs["Cost"] = "\n".join(ct)

# ====================================================================== Watch out
C = card("Look for minus one before")
a_skip, a_height, a_here, a_differ, a_fine, a_says, a_wrong = (at(C, "skip that check"), at(C, "treated like a height"), at(C, "here a broken node"),
                                                               at(C, "differ by only one"), at(C, "looks fine"), at(C, "the code says"), at(C, "is wrong"))
SRC_BUG = [l.strip() for l in SRC.split("def check_bug")[1].split("\n")[:7]]
assert "if abs(left - right) > 1:" in SRC_BUG and "if left == -1:" not in SRC_BUG, SRC_BUG
SRC_OK = SRC.split("def check(node):")[1].split("def is_balanced")[0]
assert "if left == -1:\n        return -1" in SRC_OK


def mini_code(y, title, lines, col, d):
    """lines: (indent, source line), each one taken from solution.py."""
    out = (f'<rect x="8" y="{y}" width="344" height="46" rx="10" fill="{P}" stroke="{col}" stroke-width="2"/>'
           f'<text x="20" y="{y + 28}" font-size="14" font-weight="600" fill="{col}">{title}</text>')
    for k, (ind, line) in enumerate(lines):
        assert line in SRC
        out += f'<text x="{108 + 26 * ind}" y="{y + 19 + 19 * k}" class="code" font-size="13" fill="{LW if k == 0 else col}">{esc(line)}</text>'
    return g("up", d, out)


wo = [mini_code(4, "slip ✗", [(0, "right = check_bug(node.right)"), (0, "if abs(left - right) > 1:")], CORAL, a_skip),
      mini_code(54, "right ✓", [(0, "if left == -1:"), (1, "return -1")], LIME, a_skip + 0.6)]
# the tree: 25, with the broken 17 on its left and an empty spot on its right
TX, TY = 180, 126
wo.append(f'<path d="M{TX} {TY} L{TX - 62} {TY + 46}" stroke="{MUT}" stroke-width="2"/>'
          f'<path d="M{TX} {TY} L{TX + 62} {TY + 46}" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>'
          f'<circle cx="{TX}" cy="{TY}" r="18" fill="{LW}"/>' + bold(TX, TY + 5, "25", 15, G) +
          f'<circle cx="{TX - 62}" cy="{TY + 46}" r="18" fill="{CORAL}"/>' + bold(TX - 62, TY + 51, "17", 15, INK) +
          f'<circle cx="{TX + 62}" cy="{TY + 46}" r="14" fill="{G}" stroke="{MUT}" stroke-width="2" stroke-dasharray="4 4"/>')
wo.append(g("pop", a_here, tag(TX - 114, TY + 46, "-1", CORAL, INK, CORAL, w=34, fs=15, h=24)))
wo.append(g("pop", a_here + 0.5, tag(TX + 106, TY + 46, "0", P, LW, MUT, w=30, fs=15, h=24)))
wo.append(g("fade", a_differ, f'<rect x="8" y="194" width="344" height="32" rx="10" fill="{P}"/>'
                              + bold(180, 215, "abs(-1 - 0) = 1, not more than 1", 14, LW, code=True)))
wo.append(g("fade", a_fine, f'<rect x="8" y="230" width="344" height="32" rx="10" fill="{P}"/>'
                            + bold(180, 251, "25 passes up 1 + max(-1, 0) = 1", 14, CORAL, code=True)))
wo.append(g("fade", a_says, bold(30, 285, "says: balanced", 15, CORAL, anchor="start")))
wo.append(g("pop", a_wrong, bold(330, 285, "truth: false", 15, LIME, anchor="end")))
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
