"""Generate the lc-invert-binary-tree short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-invert-binary-tree/figures.py src/components/shorts/figures/lc-invert-binary-tree
The traces and the code on the code cards come from the tested module solution.py. The walk timings come from
public/shorts/lc-invert-binary-tree/audio/manifest.json when it exists; before narration they are estimated.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from solution import (copy_trace, example, invert_copy, invert_stack, invert_tree, invert_trace,  # noqa: E402
                      invert_top_only, paths, stack_trace, to_list)

OUT = sys.argv[1]
SLUG = "lc-invert-binary-tree"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example tree and what the tests say about it ----------
ORDER = [8, 12, 6, 10, 15, 11]
PATH = {v: p for p, v in paths(example()).items()}
assert PATH == {8: "", 12: "L", 6: "R", 10: "LL", 15: "LR", 11: "RR"}
BY_PATH = {p: v for v, p in PATH.items()}
PARENT = {v: BY_PATH[PATH[v][:-1]] for v in ORDER if PATH[v]}
KIDS = {v: [c for c in ORDER if PARENT.get(c) == v] for v in ORDER}
assert to_list(example()) == [8, 12, 6, 10, 15, None, 11]
assert to_list(invert_tree(example())) == [8, 6, 12, 11, None, 15, 10]
assert to_list(invert_copy(example())) == [8, 6, 12, 11, None, 15, 10]
assert to_list(invert_stack(example())) == [8, 6, 12, 11, None, 15, 10]
assert to_list(invert_top_only(example())) == [8, 6, 12, None, 11, 10, 15]
WALK = invert_trace(example())
STACK = stack_trace(example())
COPY = copy_trace(example())


def flip(ch):
    return "R" if ch == "L" else "L"


# ---------- narration timings ----------
_src = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(_src if os.path.exists(_src) else os.path.join("/tmp/claude-1000/problems-lc-invert-binary-tree", "draft.yaml")))
DISPLAY = {}  # card number -> displayed text (title and body); the cover is card 1
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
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


def words_of(c):
    return WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = words_of(c)
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    return words_of(c)[-1][1]


def increasing(ts, gap=0.25):
    out = []
    for t in ts:
        out.append(max(t, out[-1] + gap) if out else t)
    return out


# ---------- helpers (from the two-pointers and tree-dfs templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def caption(text, d, y=284, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def life(body, t_in, t_out=None, cls="fade"):
    """Shown from t_in (with cls), gone at t_out."""
    inner = g(cls, t_in, body)
    return g("out", t_out, inner) if t_out is not None else inner


def mover(body, d, dx=0, dy=0):
    """A group drawn at its final place that starts (dx, dy) away and slides in at time d."""
    if dx == 0 and dy == 0:
        return body
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{body}</g>'


def swap_list(x, y, items, fs=15, anchor="middle"):
    """items: (time, text, colour); each is replaced by the next."""
    parts = []
    items = [it for k, it in enumerate(items) if k + 1 == len(items) or items[k + 1][0] - it[0] >= 0.7]
    for k, (t, s, col) in enumerate(items):
        assert len(s) * fs * 0.55 < 330, s
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{col}">{esc(s)}</text>'
        if k + 1 < len(items):
            el = g("out", items[k + 1][0] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hls=(), replace_bands=False):
    """lines: list of (indent_level, [(text, color), ...]). hls: list of (line indexes, time) bands."""
    h = h or (44 + (len(lines) - 1) * lh + 14)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for k, (idx, t) in enumerate(hls):
        for i in idx:
            y = y0 + 44 + i * lh
            band = f'<rect x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>'
            out.append(life(band, t, hls[k + 1][1] - 0.1 if k + 1 < len(hls) and replace_bands else None))
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# Code cards are read from solution.py itself, so they match the tested code line for line.
SRC = open(os.path.join(HERE, "solution.py")).read().splitlines()
KEYWORDS = {"def", "if", "not", "return", "while", "and", "or", "else", "for", "in", "None", "True", "False"}


def source_of(name):
    i = SRC.index(next(l for l in SRC if l.startswith(f"def {name}(")))
    j = i + 1
    while j < len(SRC) and SRC[j].strip():
        j += 1
    return SRC[i:j]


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
    for l in source_of(name):
        n = len(l) - len(l.lstrip(" "))
        assert n % 4 == 0, l
        out.append((n // 4, colour(l.strip())))
    return out


# ---------- the tree, drawn as nested groups ----------
class Geo:
    """Where the tree is drawn. Offsets by depth: dxs[i] is how far a child sits to the side of its parent."""

    def __init__(self, cx, top, dxs, dy, r=17, fs=16):
        self.cx, self.top, self.dxs, self.dy, self.r, self.fs = cx, top, dxs, dy, r, fs

    def rel(self, depth, side):
        """Offset of a child (of a parent at `depth`) from its parent."""
        return (self.dxs[depth] if side == "R" else -self.dxs[depth], self.dy)

    def abs(self, path_final):
        x, y = self.cx, self.top
        for i, ch in enumerate(path_final):
            dx, dy = self.rel(i, ch)
            x, y = x + dx, y + dy
        return (x, y)


def side_of(c, flipped):
    """Which side child c is on, when the nodes in `flipped` have swapped their children."""
    s = PATH[c][-1]
    return flip(s) if PARENT[c] in flipped else s


def final_path(v, flipped):
    p = ""
    for a in [x for x in anc(v)] + [v]:
        if PARENT.get(a) is not None:
            p += side_of(a, flipped)
    return p


def anc(v):
    out = []
    while v in PARENT:
        v = PARENT[v]
        out.append(v)
    return out[::-1]


def circle(x, y, v, r, fs, fill=LW, ink=G, label=None):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label if label is not None else v))}</text>')


def line(x1, y1, x2, y2, col=MUT, w=2):
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'


def tree_scene(geo, flipped0=(), swaps=None, active=None, marks=None, only=None):
    """The example tree, drawn in the state it has at the end of the card, as nested groups.

    flipped0: nodes already swapped when the card starts.  swaps: {node: time} swapped during the card.
    active: {node: [(t_in, t_out or None), ...]} lime highlight windows.  marks: {node: svg drawn at the node, in its frame}.
    Each child group moves once, when its parent swaps: the whole subtree slides rigidly to the other side.
    """
    swaps = swaps or {}
    active = active or {}
    marks = marks or {}
    end = set(flipped0) | set(swaps)
    r, fs = geo.r, geo.fs
    nodes = only or ORDER

    def emit(v):
        x, y = geo.abs(final_path(v, end))
        d_v = len(final_path(v, end))
        parts = []
        # edges to the children (they live in this node's frame, so they travel with it)
        for c in KIDS[v]:
            if c not in nodes:
                continue
            s_after = side_of(c, end)
            dxa, dya = geo.rel(d_v, s_after)
            if v in swaps:
                s_before = side_of(c, set(flipped0))
                dxb, dyb = geo.rel(d_v, s_before)
                parts.append(g("out", swaps[v], line(x, y, x + dxb, y + dyb)))
                parts.append(g("fade", swaps[v] + 0.3, line(x, y, x + dxa, y + dya)))
            else:
                parts.append(line(x, y, x + dxa, y + dya))
        parts.append(circle(x, y, v, r, fs))
        for t_in, t_out in active.get(v, []):
            parts.append(life(circle(x, y, v, r, fs, LIME, G), t_in, t_out))
        if v in marks:
            parts.append(marks[v])
        for c in KIDS[v]:
            if c in nodes:
                parts.append(emit(c))
        body = "".join(parts)
        if v in PARENT and PARENT[v] in swaps:
            s_before = side_of(v, set(flipped0))
            s_after = side_of(v, end)
            dxb = geo.rel(d_v - 1, s_before)[0]
            dxa = geo.rel(d_v - 1, s_after)[0]
            body = mover(body, swaps[PARENT[v]], dxb - dxa, 0)
        return f"<g>{body}</g>"

    return emit(8)


def node_xy(geo, v, flipped):
    return geo.abs(final_path(v, flipped))


# ---------- the call stack panel (as in the tree-dfs short) ----------
def frames(ops, times, initial=(), label=lambda v: f"call {v}", x0=234, y_base=194, step=40, title="call stack"):
    """ops: ("push", v) / ("pop", v) in order, at the given times. initial: values already on the stack.
    A frame rises in at its push and fades out at its pop. Frames still on the stack at the end stay."""
    out = [f'<rect x="{x0}" y="34" width="118" height="200" rx="12" fill="{P}"/>', txt(x0 + 59, 56, title, 13, MUT, extra=' font-weight="600"')]
    stack = [(v, 0.3 + 0.2 * k) for k, v in enumerate(initial)]
    pieces = []

    def frame(v, depth):
        y = y_base - depth * step
        return (f'<rect x="{x0 + 8}" y="{y}" width="102" height="32" rx="7" fill="{LIME if depth == 0 else LW}"/>'
                f'<text x="{x0 + 59}" y="{y + 21}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">{esc(label(v))}</text>')

    for (op, v), t in zip(ops, times):
        if op == "push":
            stack.append((v, t))
        else:
            v2, t_in = stack.pop()
            assert v2 == v, (v2, v)
            pieces.append(life(frame(v, len(stack)), t_in, t, "up"))
    for depth, (v, t_in) in enumerate(stack):
        pieces.append(g("up", t_in, frame(v, depth)))
    return "\n".join(out + pieces), stack


figs = {}
D0 = 0.0

# ================= Cover =================
CG = Geo(90, 62, [40, 20], 54, 14, 14)
cov = [line(180, 36, 180, 196, MID, 2).replace('stroke-linecap="round"', 'stroke-dasharray="5 6" stroke-linecap="round"')]
cov.append(txt(90, 30, "before", 13, MUT, extra=' font-weight="600"', cls="fade", d=0.2))
cov.append(txt(270, 30, "after", 13, MUT, extra=' font-weight="600"', cls="fade", d=1.3))
cov.append(tree_scene(CG))
inv_geo = Geo(270, 62, [40, 20], 54, 14, 14)
cov.append(g("fade", 1.3, tree_scene(inv_geo, flipped0=set(ORDER))))
cov.append(g("fade", 1.0, f'<path d="M130 212 L226 212" stroke="{LW}" stroke-width="3" stroke-linecap="round" fill="none"/>'
             f'<path d="M214 203 L226 212 L214 221" stroke="{LW}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'))
cov.append(txt(180, 242, "invert", 17, LW, extra=' font-weight="600"', cls="pop", d=1.0))
cov.append(caption("Every left becomes a right.", 1.8, y=284))
figs["Cover"] = "\n".join(cov)

# ================= The problem: the whole tree flips =================
c = 2
PG = Geo(180, 44, [80, 44], 72, 20, 17)
T_FLIP = at(c, "twelve and six")
pr = [txt(16, 26, "before", 14, MUT, anchor="start", extra=' font-weight="600"', cls="out", d=T_FLIP)]
pr.append(txt(16, 26, "after", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=T_FLIP + 0.5))
pr.append(tree_scene(PG, swaps={v: T_FLIP for v in ORDER}))
for v, word, side in ((12, "a left", "left"), (6, "a right", "right")):
    x_, y_ = PG.abs(PATH[v])
    t_ = at(c, word, word=1)
    pr.append(life(f'<circle cx="{x_:g}" cy="{y_:g}" r="27" fill="none" stroke="{LIME}" stroke-width="3"/>'
                   + txt(x_ + (-34 if side == "left" else 34), y_ + 4, side, 13, LIME, anchor="end" if side == "left" else "start", extra=' font-weight="600"'), t_, t_ + 1.6))
x8, y8 = PG.abs("")
pr.append(life(f'<circle cx="{x8:g}" cy="{y8:g}" r="27" fill="none" stroke="{LIME}" stroke-width="3"/>', at(c, "eight keeps"), T_FLIP - 0.3))
pr.append(txt(PG.cx + 36, PG.top + 5, "root", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=0.4))
pr.append(caption("Left and right trade, at every node.", T_FLIP + 1.2, y=262))
figs["TheProblem"] = "\n".join(pr)

# ================= The rules =================
c = 3
rules = [("0 to 100 nodes", ["so the tree is never very tall"], at(c, "between zero")),
         ("values from −100 to 100", ["they are never compared", "only the shape changes"], at(c, "values can")),
         ("an empty tree is allowed", ["its answer is empty too"], at(c, "an empty tree"))]
ru = []
for k, (big, notes, t) in enumerate(rules):
    y = 16 + k * 88
    body = f'<rect x="8" y="{y}" width="344" height="78" rx="12" fill="{P}"/><text x="22" y="{y + 30}" font-size="19" font-weight="600" class="h" fill="{LIME}">{esc(big)}</text>'
    for j, n in enumerate(notes):
        body += f'<text x="22" y="{y + 52 + 18 * j}" font-size="14" fill="{LW}">{esc(n)}</text>'
    ru.append(g("up", t, body))
figs["TheRules"] = "\n".join(ru)

# ================= Think first: swapping only the top two =================
c = 4
T_TOP = at(c, "six goes left")
BIG = Geo(180, 44, [80, 44], 72, 20, 17)
tp = [tree_scene(BIG, swaps={8: T_TOP})]
x12, y12 = node_xy(BIG, 12, {8})
x10, y10 = node_xy(BIG, 10, {8})
x15, y15 = node_xy(BIG, 15, {8})
T_IN = at(c, "now look inside")
tp.append(g("fade", T_IN, f'<circle cx="{x12:g}" cy="{y12:g}" r="27" fill="none" stroke="{CORAL}" stroke-width="3"/>'))
T_Q = at(c, "ten is still")
tp.append(g("fade", T_Q, f'<circle cx="{x10:g}" cy="{y10:g}" r="26" fill="none" stroke="{CORAL}" stroke-width="3"/>'
                         f'<circle cx="{x15:g}" cy="{y15:g}" r="26" fill="none" stroke="{CORAL}" stroke-width="3"/>'))
tp.append(txt(x10, y10 + 42, "left", 13, CORAL, extra=' font-weight="600"', cls="fade", d=T_Q + 0.3))
tp.append(txt(x15, y15 + 42, "right", 13, CORAL, extra=' font-weight="600"', cls="fade", d=at(c, "fifteen on") + 0.2))
tp.append(txt(180, 262, "10 and 15 did not swap ✗", 15, CORAL, extra=' font-weight="600"', cls="fade", d=at(c, "is that a")))
figs["TopOnly"] = "\n".join(tp)

# ================= The obvious way: build a mirrored copy =================
c = 6
OG = Geo(90, 62, [40, 20], 54, 14, 14)
NG = Geo(270, 62, [40, 20], 54, 14, 14)
cw = [txt(90, 30, "old tree", 13, MUT, extra=' font-weight="600"'), txt(270, 30, "new tree", 13, LIME, extra=' font-weight="600"', cls="fade", d=0.6)]
cw.append(line(180, 40, 180, 206, MID, 2).replace('stroke-linecap="round"', 'stroke-dasharray="5 6" stroke-linecap="round"'))
cw.append(tree_scene(OG))
anchors = [at(c, "make a new"), at(c, "its left side"), at(c, "old right side", word=2), at(c, "its right side"),
           at(c, "mirrored copy of the old left", word=0), at(c, "keep going down")]
# mirrored-copy order from the tested trace: 8, 6, 11, 12, 15, 10
assert [v for v, _ in COPY] == [8, 6, 11, 12, 15, 10]
ct = increasing([max(a, 0.9) for a in anchors], 0.45)
new_edges, new_nodes = [], []
for (v, newpath), t in zip(COPY, ct):
    old = PATH[v]
    ox, oy = OG.abs(old)
    nx, ny = NG.abs(newpath)
    new_nodes.append(life(f'<circle cx="{ox:g}" cy="{oy:g}" r="19" fill="none" stroke="{LIME}" stroke-width="3"/>', t - 0.1, t + 0.9))
    if newpath:
        px, py = NG.abs(newpath[:-1])
        new_edges.append(f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{px:g} {py:g} L{nx:g} {ny:g}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>')
    new_nodes.append(g("pop", t, circle(nx, ny, v, 14, 14, LIME, G)))
cw += new_edges + new_nodes
cw.append(txt(180, 246, "the old tree is left alone", 14, MUT, cls="fade", d=ct[-1] + 0.8))
cw.append(caption("Six nodes in, six new nodes out.", ct[-1] + 1.6, y=282))
figs["CopyWay"] = "\n".join(cw)

# ================= The cost of the copy =================
c = 7


def bars(rows, y0, gap, title=None, title_d=0.2):
    out = []
    if title:
        out.append(txt(180, 26, title, 14, LW, extra=' font-weight="600"', cls="fade", d=title_d))
    for k, (lab, val, wd, col, d, range_to) in enumerate(rows):
        y = y0 + k * gap
        out.append(txt(16, y, lab, 13, MUT, anchor="start", cls="fade", d=d - 0.2))
        if range_to:
            out.append(f'<rect class="fade" style="--d:{d + 0.4:.2f}s" x="16" y="{y + 8}" width="{range_to}" height="22" rx="5" fill="none" stroke="{col}" stroke-width="1.5" stroke-dasharray="4 4"/>')
        out.append(f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y + 8}" width="{wd}" height="22" rx="{min(5, wd / 2):g}" fill="{col}"/>')
        big = (range_to or wd) > 200
        if range_to:
            out.append(txt(344, y, val, 13, col, anchor="end", extra=' font-weight="600"', cls="fade", d=d + 0.6))
        else:
            out.append(txt(344 if big else 16 + wd + 10, y + 25, val, 14, col, anchor="end" if big else "start", extra=' font-weight="600"', cls="fade", d=d + 0.6))
    return out


t1, t2 = at(c, "time is fine"), at(c, "makes one hundred")
cc = bars([("nodes visited", "100", 300, LW, t1 + 0.2, None),
           ("new nodes built", "100", 300, CORAL, t2 + 0.2, None)], 62, 70, "a tree of n = 100 nodes", 0.3)
cc.append(g("fade", at(c, "yet the old"), f'<rect x="16" y="196" width="328" height="44" rx="10" fill="{P}"/>'
                                          f'<text x="180" y="223" text-anchor="middle" font-size="15" font-weight="600" fill="{LW}">the old nodes held every value</text>'))
cc.append(caption("They only sat on the wrong sides.", at(c, "they only") + 0.3, y=276))
figs["CopyCost"] = "\n".join(cc)

# ================= The key idea: flip both sides, then swap =================
c = 8
KX, KY = 180, 46
SL, SR = (92, 160), (268, 160)
ki = [line(KX, KY, SL[0], SL[1] - 38, MUT, 2), line(KX, KY, SR[0], SR[1] - 38, MUT, 2), circle(KX, KY, 8, 20, 17)]
ki.append(txt(KX + 34, KY + 5, "node", 13, LIME, anchor="start", extra=' font-weight="600"'))
t_fl, t_fr, t_sw = at(c, "flips its left"), at(c, "flips its right"), at(c, "then swaps")


def tri(cx, cy, fill, dot_left, t_flip=None, name=""):
    """A subtree as a triangle. A dot at one bottom corner shows which way it faces. Flipping moves the dot."""
    shape = f'<path d="M{cx:g} {cy - 38:g} L{cx - 48:g} {cy + 34:g} L{cx + 48:g} {cy + 34:g} Z" fill="{fill}"/>'
    dl = (cx - 30, cy + 20)
    dr = (cx + 30, cy + 20)
    first, second = (dl, dr) if dot_left else (dr, dl)
    dot = lambda p: f'<circle cx="{p[0]:g}" cy="{p[1]:g}" r="6" fill="{G}"/>'
    parts = [shape, txt(cx, cy - 6, name, 17, G, extra=' font-weight="600"')]
    if t_flip is None:
        parts.append(dot(first))
    else:
        parts.append(g("out", t_flip, dot(first)))
        parts.append(g("fade", t_flip + 0.1, dot(second)))
    return "".join(parts)


# A starts on the left, B on the right; they swap places at t_sw (drawn at the final places)
a_tri = mover(tri(SR[0], SR[1], LW, True, t_fl, "A"), t_sw, SL[0] - SR[0], 0)
b_tri = mover(tri(SL[0], SL[1], MUT, False, t_fr, "B"), t_sw, SR[0] - SL[0], 0)
ki += [a_tri, b_tri]
ki.append(txt(SL[0], 214, "left slot", 13, MUT) + txt(SR[0], 214, "right slot", 13, MUT))
ki.append(f'<rect x="8" y="222" width="344" height="40" rx="10" fill="{P}"/>')
ki.append(swap_list(180, 248, [(0.3, "a node and its two sides", MUT), (t_fl, "1  flip the left side", LW),
                               (t_fr, "2  flip the right side", LW), (t_sw, "3  swap the two sides", LIME)], fs=16))
ki.append(caption("A mirror is flipped parts, swapped.", t_sw + 1.3, y=286))
figs["KeyIdea"] = "\n".join(ki)


# ================= The walk: calls, with a stack beside the tree =================
WG = Geo(116, 46, [58, 29], 70, 17, 16)


def walk_card(c, events, flipped0, initial, phrases, end_msg, end_cap, strip_msgs):
    """events: slice of the traced walk (push, swap, pop); phrases: one narration phrase per event."""
    times = increasing([at(c, *p) for p in phrases], 0.45)
    swaps = {v: t for (k, v), t in zip(events, times) if k == "swap" and KIDS[v]}
    active = {}
    opened = {}
    for (k, v), t in zip(events, times):
        if k == "push":
            opened[v] = t
        elif k == "pop":
            active.setdefault(v, []).append((opened.pop(v, 0.3), t))
    for v, t in opened.items():
        active.setdefault(v, []).append((t, None))
    for v in initial:
        active.setdefault(v, []).append((0.3, None))
    out = [tree_scene(WG, flipped0=flipped0, swaps=swaps, active=active)]
    ops = [(k, v) for k, v in events if k in ("push", "pop")]
    op_t = [t for (k, v), t in zip(events, times) if k in ("push", "pop")]
    fr, _ = frames(ops, op_t, initial)
    out.append(fr)
    out.append(f'<rect x="8" y="246" width="344" height="42" rx="10" fill="{P}"/>')
    msgs = []
    for (k, v), t in zip(events, times):
        m = strip_msgs(k, v)
        if m:
            msgs.append((t,) + m)
    msgs.append((times[-1] + 0.6, end_msg, LIME))
    out.append(swap_list(180, 273, msgs, fs=16))
    out.append(caption(end_cap, times[-1] + 1.4, y=236, fs=13).replace('x="180"', 'x="116"'))
    return "\n".join(out), times


def strip(k, v):
    if k == "push":
        return (f"call {v}", LW)
    if k == "swap":
        return (f"{v} swaps its two sides", LIME) if KIDS[v] else (f"{v} is a leaf: nothing to swap", MUT)
    return None


# walk 1: down the left side
c = 9
ev1 = WALK[:10]
assert ev1 == [("push", 8), ("push", 12), ("push", 10), ("swap", 10), ("pop", 10), ("push", 15), ("swap", 15), ("pop", 15), ("swap", 12), ("pop", 12)]
ph1 = [("call eight",), ("asks twelve",), ("asks ten",), ("nothing to swap",), ("then fifteen",), ("then fifteen", 1),
       ("also a leaf",), ("also a leaf", 3), ("so twelve swaps",), ("fifteen is now",)]
figs["WalkLeft"], T_WALK1 = walk_card(c, ev1, set(), [], ph1, "12 is flipped", "Left side done.", strip)

# walk 2: the right side, then the top
c = 10
ev2 = WALK[10:]
assert ev2 == [("push", 6), ("push", 11), ("swap", 11), ("pop", 11), ("swap", 6), ("pop", 6), ("swap", 8), ("pop", 8)]
ph2 = [("call six",), ("call eleven",), ("a leaf",), ("a leaf", 1), ("six swaps",), ("both sides",), ("eight swaps", 1), ("the tree is",)]
figs["WalkRight"], T_WALK2 = walk_card(c, ev2, {12}, [8], ph2, "the tree is inverted", "Inverted.", strip)

# ================= Another rung: a stack of your own =================
c = 11
ops_st = [(k, v) for k, v in STACK if k in ("push", "pop")]
head = [("keep a list",), ("pop a node",), ("swap its two",), ("then push them",), ("six and twelve", 2), ("twelve pops",),
        ("next swaps", 1), ("pushes fifteen", 1), ("fifteen and ten", 2)]
assert STACK[:9] == [("push", 8), ("pop", 8), ("swap", 8), ("push", 6), ("push", 12), ("pop", 12), ("swap", 12), ("push", 15), ("push", 10)]
st_t = increasing([at(c, *p) for p in head], 0.4)
t0, t1 = at(c, "ten and fifteen follow"), end_of(c) + 0.2
n_tail = len(STACK) - len(head)
st_t += increasing([max(t0, st_t[-1] + 0.5) + k * (t1 - max(t0, st_t[-1] + 0.5)) / (n_tail - 1) for k in range(n_tail)], 0.3)
swaps_st = {v: t for (k, v), t in zip(STACK, st_t) if k == "swap" and KIDS[v]}
active_st = {}
for (k, v), t in zip(STACK, st_t):
    if k == "pop":
        active_st.setdefault(v, []).append((t, t + 1.0))
sg = [tree_scene(WG, swaps=swaps_st, active=active_st)]
op_t = [t for (k, v), t in zip(STACK, st_t) if k in ("push", "pop")]
fr, _ = frames(ops_st, op_t, (), label=lambda v: str(v), title="your stack")
sg.append(fr)
sg.append(f'<rect x="8" y="246" width="344" height="42" rx="10" fill="{P}"/>')
msgs = []
for (k, v), t in zip(STACK, st_t):
    if k == "pop":
        msgs.append((t, f"pop {v}", LW))
    elif k == "swap":
        msgs.append((t, f"{v} swaps its two sides" if KIDS[v] else f"{v}: nothing to swap", LIME if KIDS[v] else MUT))
msgs.append((st_t[-1] + 0.8, "empty: done", LIME))
sg.append(swap_list(180, 273, msgs, fs=16))
figs["OwnStack"] = "\n".join(sg)

# ================= The code =================
c = 12
figs["Code"] = code_window(code_lines("invert_tree"), y0=8, replace_bands=True,
                           hls=[((1, 2), at(c, "an empty spot")), ((3, 4), at(c, "ask the left")), ((5, 6), at(c, "then hang")), ((7,), at(c, "return the node"))]) + "\n" + \
    caption("Flip both sides, then swap them.", at(c, "return the node") + 0.8, y=256)

# ================= The cost =================
c = 13
t_a, t_b, t_c = at(c, "both ways"), at(c, "the copy builds"), at(c, "swapping in place")
co = bars([("nodes visited, either way", "100", 300, LW, t_a + 0.2, None),
           ("new nodes, mirrored copy", "100", 300, CORAL, t_b + 0.2, None),
           ("new nodes, swap in place", "0", 3, LIME, t_c + 0.2, None),
           ("open calls, swap in place", "7 to 100", 23, LIME, at(c, "it only keeps") + 0.2, 300)], 58, 54, "a tree of n = 100 nodes", 0.3)
co.append(caption("Balanced: 7 calls. A single chain: 100.", end_of(c) + 0.2, y=284, fs=14))
figs["Cost"] = "\n".join(co)

# ================= Watch out =================
c = 14
bug = code_lines("invert_bug")
h_bug = 44 + (len(bug) - 1) * 22 + 14
wo = [code_window(bug, y0=6, hls=[((3,), at(c, "line one"))])]
y4 = 6 + 44 + 4 * 22
wo.append(g("fade", at(c, "line two"), f'<rect x="12" y="{y4 - 16}" width="336" height="22" rx="5" fill="none" stroke="{CORAL}" stroke-width="2"/>'))
# the tree after the bug: eight, with both children the same subtree six; twelve lost
by = 6 + h_bug + 22
wo.append(g("fade", at(c, "both children"),
            line(180, by + 14, 118, by + 62, CORAL, 3) + line(180, by + 14, 242, by + 62, CORAL, 3)
            + circle(180, by + 14, 8, 15, 15)
            + circle(118, by + 62, 6, 15, 15) + circle(242, by + 62, 6, 15, 15)
            + f'<path d="M136 {by + 62} L224 {by + 62}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 4" fill="none"/>'
            + txt(180, by + 82, "the same node", 13, CORAL, extra=' font-weight="600"')))
wo.append(g("fade", at(c, "twelve is lost"), circle(318, by + 14, 12, 15, 15, MID, MUT) + txt(318, by + 44, "lost", 13, CORAL, extra=' font-weight="600"')
            + f'<path d="M304 {by + 0} L332 {by + 28} M332 {by + 0} L304 {by + 28}" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>'))
figs["TheBug"] = "\n".join(wo)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "None" not in re.sub(r"<tspan[^>]*>[^<]*</tspan>", "", body), name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from the manifest)" if NARRATED else "(no manifest: estimated timings)")
