"""Generate the dynamic programming short's figures (inner SVG only, no braces).

Run: python3 -I scripts/patterns/dynamic-programming/figures.py src/components/shorts/figures/dynamic-programming
Walk timings come from public/shorts/dynamic-programming/audio/manifest.json when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from dynamic_programming import ways, ways_memo, ways_table, ways_two, grid_paths  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

N = 5
TABLE = [ways_table(i) for i in range(N + 1)]
assert TABLE == [1, 1, 2, 3, 5, 8] and ways(N) == ways_memo(N, {}) == ways_two(N) == 8
GR, GC = 3, 4
GRID = [[grid_paths(r + 1, c + 1) for c in range(GC)] for r in range(GR)]
assert GRID == [[1, 1, 1, 1], [1, 2, 3, 4], [1, 3, 6, 10]]


# ---------- narration timings ----------
def load_words():
    path = os.path.join(ROOT, "public", "shorts", "dynamic-programming", "audio", "manifest.json")
    if not os.path.exists(path):
        return {}
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c:
            continue
        toks = [re.sub(r"[^a-z0-9']", "", w.lower()) for w in c["text"].split()]
        if len(toks) != len(c["words"]):
            continue
        out[n] = list(zip(toks, [s for s, _ in c["words"]]))
    return out


WORDS = load_words()
if os.path.exists(os.path.join(ROOT, "public", "shorts", "dynamic-programming", "audio", "manifest.json")):
    missing = [c for c in (2, 3, 5, 6, 7, 8, 9, 11, 13, 14, 15, 16, 17, 18, 20, 21) if c not in WORDS]
    assert not missing, f"narration timings missing for cards {missing}"


def at(card, phrase, word=0, nth=1, default=0.0):
    """Start time of word `word` of the nth occurrence of phrase in card's narration."""
    ws = WORDS.get(card)
    if not ws:
        return default
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {card}: phrase {phrase!r} #{nth} not found")


# ---------- helpers (from the two-pointers and knapsack templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def flash(body, t_in, t_out=None, cls="fade"):
    """Show body at t_in, and fade it out again at t_out (if given)."""
    el = g(cls, t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk(inner, hops):
    """inner is drawn at its final place. hops: (delay, dx, dy) in time order; dx, dy is the offset before that hop."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px;--dy:{dy}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", weight="600", code=True):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        if not v:
            continue
        f = final_fill if (last and final_fill) else fill
        cls = "fade code" if code else "fade"
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def arc(x1, x2, y, h, color=LIME, w=2.5, head=6, cls="", d=None):
    """An arc above y from x1 to x2 (arrow at x2), peaking about h px above y."""
    mx = (x1 + x2) / 2
    cy = y - 2 * h
    a = math.atan2(y - cy, x2 - mx)
    bx, by = x2 - head * math.cos(a), y - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    body = (f'<path d="M{x1:.1f} {y:.1f} Q{mx:.1f} {cy:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')
    return g(cls, d, body) if cls else body


def ring(x, y, w, h, color, sw=2.5, rx=8):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not"}


def source_lines(func):
    """The lines of func in dynamic_programming.py, coloured: keywords lime, the rest lime-white."""
    src = open(os.path.join(HERE, "dynamic_programming.py")).read().split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    out = []
    for l in body:
        ind = (len(l) - len(l.lstrip())) // 4
        parts = []
        for tok in re.split(r"(\s+)", l.strip()):
            if not tok:
                continue
            col = LIME if tok in KW else LW
            if parts and (parts[-1][1] == col or not tok.strip()):
                parts[-1] = (parts[-1][0] + tok, col)
            else:
                parts.append((tok, col))
        out.append((ind, parts))
    return out, [l.strip() for l in body]


CODE_SHOWN = {}


def code_card(func, **kw):
    lines, raw = source_lines(func)
    CODE_SHOWN[func] = raw
    return code_window(lines, **kw)


figs = {}

# ---------- the call tree of ways(5) ----------
LEAF_X0, LEAF_DX = 30, 300 / 7
TY0, TDY, TR = 30, 48, 15


def build_tree():
    nodes, leaves = [], [0]
    computed = set()

    def rec(n, depth, parent, removed):
        i = len(nodes)
        hit = n >= 2 and n in computed and not removed
        nodes.append(dict(n=n, depth=depth, parent=parent, hit=hit, removed=removed, kids=[]))
        if parent is not None:
            nodes[parent]["kids"].append(i)
        if n <= 1:
            nodes[i]["x"] = LEAF_X0 + leaves[0] * LEAF_DX
            leaves[0] += 1
        else:
            a = rec(n - 1, depth + 1, i, removed or hit)
            b = rec(n - 2, depth + 1, i, removed or hit)
            nodes[i]["x"] = (nodes[a]["x"] + nodes[b]["x"]) / 2
            if not removed and not hit:
                computed.add(n)
        return i

    rec(N, 0, None, False)
    for nd in nodes:
        nd["y"] = TY0 + nd["depth"] * TDY
    return nodes


TREE = build_tree()
assert len(TREE) == 15 and sum(1 for t in TREE if not t["removed"]) == 9
assert [t["n"] for t in TREE] == [5, 4, 3, 2, 1, 0, 1, 2, 1, 0, 3, 2, 1, 0, 1]
assert [t["n"] for t in TREE if t["hit"]] == [2, 3]


def edge(i, color=MUT, w=1.6):
    t, p = TREE[i], TREE[TREE[i]["parent"]]
    a = math.atan2(t["y"] - p["y"], t["x"] - p["x"])
    return (f'<line x1="{p["x"] + TR * math.cos(a):.1f}" y1="{p["y"] + TR * math.sin(a):.1f}" '
            f'x2="{t["x"] - TR * math.cos(a):.1f}" y2="{t["y"] - TR * math.sin(a):.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')


def node(i, state="on", r=TR, fs=15):
    t = TREE[i]
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "panel": (P, LW), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    return (f'<circle cx="{t["x"]:.1f}" cy="{t["y"]}" r="{r}" fill="{fill}"/>'
            f'<text x="{t["x"]:.1f}" y="{t["y"] + fs * 0.36:.1f}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{t["n"]}</text>')


def node_ring(i, color, r=TR + 4, sw=2.5):
    t = TREE[i]
    return f'<circle cx="{t["x"]:.1f}" cy="{t["y"]}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def subtree(i):
    out = [i]
    for k in TREE[i]["kids"]:
        out += subtree(k)
    return out


# ---------- the staircase ----------
SX0, SW, SY0, SH = 20, 54, 236, 34


def stair_cx(i):
    return SX0 + i * SW + SW / 2


def stair_top(i):
    return SY0 - i * SH


def staircase(hi=(), goal=None, d=None):
    out = [f'<line x1="{SX0}" y1="{SY0 + 4}" x2="{SX0 + 6 * SW - 4}" y2="{SY0 + 4}" stroke="{MID}" stroke-width="3" stroke-linecap="round"/>']
    for i in range(1, N + 1):
        x, y = SX0 + i * SW, stair_top(i)
        fill = LIME if i == goal else (MID if i in hi else P)
        ink = G if i == goal else LW
        out.append(f'<rect x="{x}" y="{y}" width="{SW - 4}" height="{SY0 + 4 - y}" rx="4" fill="{fill}" stroke="{MID}" stroke-width="1.5"/>'
                   f'<text x="{x + (SW - 4) / 2:g}" y="{y + 22}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{ink}">{i}</text>')
    out.append(f'<text x="{stair_cx(0) - 2:g}" y="{SY0 + 24}" text-anchor="middle" class="code" font-size="13" fill="{MUT}">0</text>')
    body = "\n".join(out)
    return g("fade", d, body) if d is not None else body


def climber(i, color=LIME):
    return f'<circle cx="{stair_cx(i) - 2:g}" cy="{stair_top(i) - 11 if i else SY0 - 9}" r="9" fill="{color}"/>'


def hop_arc(a, b, color, h, cls="draw", d=0.0):
    x1, x2 = stair_cx(a) - 2, stair_cx(b) - 2
    y1, y2 = (stair_top(a) if a else SY0) - 22, stair_top(b) - 22
    mx, my = (x1 + x2) / 2, min(y1, y2) - h
    return (f'<path class="{cls}" style="--d:{d:.2f}s" pathLength="1" d="M{x1:.1f} {y1:.1f} Q{mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>')


def climb(path, times, color):
    """A dot that hops along path (list of stairs) at the given times; drawn at its last stair."""
    hops = []
    for (a, b), t in zip(zip(path, path[1:]), times):
        dy = (stair_top(b) - 11) - ((stair_top(a) - 11) if a else SY0 - 9)
        hops.append((t, -(b - a) * SW, -dy))
    return walk(climber(path[-1], color), hops)


# ---------- Cover ----------
cov = []
for i in range(1, len(TREE)):
    cov.append(edge(i, MID if TREE[i]["removed"] else MUT))
for i, t in enumerate(TREE):
    cov.append(node(i, "off" if t["removed"] else ("hit" if t["hit"] else "on")))
    if t["hit"]:
        cov.append(node_ring(i, LIME))
cov.append(caption("Solve each once. Save it. Reuse it.", 0.2, y=274))
figs["Cover"] = "\n".join(cov)


# ---------- The question: five stairs (card 2) ----------
C = 2
t_w1 = [at(C, "is one two two", w, default=4.0 + 0.4 * w) for w in (1, 2, 3)]
t_w2 = [at(C, "another is two one two", w, default=6.0 + 0.4 * w) for w in (2, 3, 4)]
t_q = at(C, "how many", default=8.0)
qf = [staircase(d=0.1),
      txt(stair_cx(0) - 2, 30, "1 or 2 stairs per move", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.3)]
# way one: 0 -> 1 -> 3 -> 5
w1 = "".join(hop_arc(a, b, LIME, 14, d=t) for (a, b), t in zip([(0, 1), (1, 3), (3, 5)], t_w1))
qf.append(g("out", t_w2[0] - 0.4, w1 + g("fade", t_w1[0] - 0.4, climb([0, 1, 3, 5], t_w1, LIME))))
qf.append(txt(20, 62, "1, 2, 2", 15, LIME, anchor="start", extra=' font-weight="600" class="code"', cls="fade", d=t_w1[0]))
# way two: 0 -> 2 -> 3 -> 5
for (a, b), t in zip([(0, 2), (2, 3), (3, 5)], t_w2):
    qf.append(hop_arc(a, b, LW, 14, d=t))
qf.append(g("fade", t_w2[0] - 0.4, climb([0, 2, 3, 5], t_w2, LW)))
qf.append(txt(20, 86, "2, 1, 2", 15, LW, anchor="start", extra=' font-weight="600" class="code"', cls="fade", d=t_w2[0]))
qf.append(caption("How many ways reach stair 5?", t_q, y=286))
figs["TheQuestion"] = "\n".join(qf)


# ---------- Last move (card 3) ----------
C = 3
t_one = at(C, "one from stair four", default=4.5)
t_two = at(C, "two from stair three", default=5.8)
t_end = at(C, "there is no other", default=7.5)
lm = [staircase(goal=5, d=0.1),
      g("fade", t_one, f'<rect x="{SX0 + 4 * SW}" y="{stair_top(4)}" width="{SW - 4}" height="{SY0 + 4 - stair_top(4)}" rx="4" fill="{LW}"/>'
                       f'<text x="{SX0 + 4 * SW + (SW - 4) / 2:g}" y="{stair_top(4) + 22}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{G}">4</text>'),
      hop_arc(4, 5, LIME, 14, d=t_one),
      txt(20, 58, "one stair from 4", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_one),
      g("fade", t_two, f'<rect x="{SX0 + 3 * SW}" y="{stair_top(3)}" width="{SW - 4}" height="{SY0 + 4 - stair_top(3)}" rx="4" fill="{LW}"/>'
                       f'<text x="{SX0 + 3 * SW + (SW - 4) / 2:g}" y="{stair_top(3) + 22}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{G}">3</text>'),
      hop_arc(3, 5, LIME, 40, d=t_two),
      txt(20, 82, "or two stairs from 3", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_two),
      txt(20, 30, "last move into stair 5", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.3),
      caption("ways(5) = ways(4) + ways(3)", t_end, y=286)]
figs["LastMove"] = "\n".join(lm)


# ---------- Plain recursion (card 5) ----------
C = 5
t_m1 = at(C, "n minus one", default=5.5)
t_m2 = at(C, "n minus two", default=6.8)
t_base = at(C, "stairs zero and one have", default=8.0)
t_empty = at(C, "empty climb", default=10.5)
pr = [code_card("ways", y0=8, hl=(1, 2))]
bx = [(180, 160, "ways(5)", LW, 0.6), (100, 222, "ways(4)", LW, t_m1), (260, 222, "ways(3)", LW, t_m2)]
for x, y, s, col, d in bx:
    pr.append(g("pop", d, f'<rect x="{x - 46}" y="{y - 20}" width="92" height="32" rx="8" fill="{P}" stroke="{col}" stroke-width="2"/>'
                          f'<text x="{x}" y="{y + 1}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{col}">{s}</text>'))
pr.append(g("fade", t_m1, arrow(160, 174, 118, 200, LIME)))
pr.append(g("fade", t_m2, arrow(200, 174, 242, 200, LIME)))
pr.append(txt(180, 228, "+", 20, LW, extra=' font-weight="600"', cls="fade", d=t_m2))
pr.append(caption("ways(0) = ways(1) = 1", t_base, y=272, color=LIME))
pr.append(txt(180, 290, "stair 0: you are already there", 13, MUT, cls="fade", d=t_empty))
figs["PlainRecursion"] = "\n".join(pr)


# ---------- Call tree (card 6) ----------
C = 6
t_l1 = at(C, "five calls four", 1, default=4.0)
t_l2 = at(C, "four calls three", 1, default=5.5)
t_three = at(C, "stair three is solved", 1, default=7.5)
t_twos = at(C, "and stair two", 2, default=9.0)
t_15 = at(C, "fifteen calls", default=10.5)
t_30 = at(C, "for thirty stairs", default=12.5)
ct = [g("pop", 0.4, node(0))]
appear = {0: 0.4}
for k in TREE[0]["kids"]:
    appear[k] = t_l1
for k in TREE[1]["kids"]:
    appear[k] = t_l2
rest = [i for i in range(len(TREE)) if i not in appear]
span = max(t_three - 0.4 - (t_l2 + 0.7), 0.6)
for j, i in enumerate(rest):
    appear[i] = t_l2 + 0.7 + span * j / max(len(rest) - 1, 1)
for i in range(1, len(TREE)):
    ct.append(g("fade", appear[i], edge(i)))
    ct.append(g("pop", appear[i], node(i)))
for i, t in enumerate(TREE):
    if t["n"] == 3:
        ct.append(g("pop", t_three, node_ring(i, CORAL)))
    if t["n"] == 2:
        ct.append(g("pop", t_twos, node_ring(i, CORAL)))
ct.append(txt(352, 30, "3: twice", 13, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_three))
ct.append(txt(352, 48, "2: three times", 13, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_twos))
ct.append(caption("15 calls to count 8 ways", t_15, y=262, color=LW))
ct.append(caption("30 stairs: 2,692,537 calls", t_30, y=286, color=CORAL))
figs["CallTree"] = "\n".join(ct)


# ---------- The idea: a memo (card 7) ----------
C = 7
t_write = at(C, "write each answer", default=6.0)
t_look = at(C, "just look it up", default=8.5)
t_name = at(C, "overlapping subproblems", default=4.5)
t_dp = at(C, "this is dynamic programming", default=10.0)
memo_x, memo_y = 214, 40
idea = [
    g("up", 0.3, f'<rect x="{memo_x}" y="{memo_y}" width="138" height="150" rx="10" fill="{LW}"/>'
                 f'<text x="{memo_x + 69}" y="{memo_y + 26}" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">memo</text>'
                 f'<line x1="{memo_x + 14}" y1="{memo_y + 36}" x2="{memo_x + 124}" y2="{memo_y + 36}" stroke="{MUT}" stroke-width="1.5"/>'),
    txt(memo_x + 69, memo_y + 66, "2 → 2", 16, G, extra=' font-weight="600" class="code"', cls="fade", d=0.6),
    # first time: solve, then write
    g("up", 1.0, f'<rect x="8" y="52" width="150" height="40" rx="10" fill="{P}" stroke="{LW}" stroke-width="2"/>'
                 f'<text x="83" y="78" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{LW}">ways(3)?</text>'),
    txt(83, 40, "first time: solve it", 13, MUT, cls="fade", d=1.0),
    g("fade", t_write, arrow(162, 72, memo_x - 6, memo_y + 92, LW)),
    txt(memo_x + 69, memo_y + 98, "3 → 3", 16, G, extra=' font-weight="600" class="code"', cls="fade", d=t_write + 0.4),
    # second time: look it up
    g("up", t_look - 0.6, f'<rect x="8" y="150" width="150" height="40" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                          f'<text x="83" y="176" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{LIME}">ways(3)?</text>'),
    txt(83, 140, "again: look it up", 13, MUT, cls="fade", d=t_look - 0.6),
    g("fade", t_look, arrow(memo_x - 6, memo_y + 100, 162, 168, LIME)),
    txt(83, 214, "= 3 ✓, no work", 15, LIME, extra=' font-weight="600"', cls="pop", d=t_look + 0.3),
    txt(180, 250, "overlapping subproblems", 14, MUT, extra=' font-weight="600"', cls="fade", d=t_name),
    caption("Solve once. Look it up after.", t_dp, y=282),
]
figs["TheIdea"] = "\n".join(idea)


# ---------- Memo walk (card 8) ----------
C = 8
calls = [i for i, t in enumerate(TREE) if not t["removed"]]
assert [TREE[i]["n"] for i in calls] == [5, 4, 3, 2, 1, 0, 1, 2, 3]
tc = {}
tc[calls[0]] = at(C, "five goes down", default=3.0)
tc[calls[1]] = at(C, "through four", 1, default=3.6)
tc[calls[2]] = at(C, "three and two", 0, default=4.0)
tc[calls[3]] = at(C, "three and two", 2, default=4.4)
tc[calls[4]] = at(C, "base cases", default=5.0)
tc[calls[5]] = tc[calls[4]] + 0.35
t_save2 = at(C, "stair two is saved", 3, default=6.5)
t_save3 = at(C, "then stair three", 2, default=7.4)
tc[calls[6]] = (t_save2 + t_save3) / 2
tc[calls[7]] = at(C, "four asks for two", 3, default=8.5)
t_hit2 = at(C, "memo answers", 1, default=9.3)
t_save4 = at(C, "four is saved as five", 4, default=10.5)
tc[calls[8]] = at(C, "five asks for three", 3, default=11.5)
t_hit3 = at(C, "also from the memo", 3, default=12.3)
t_save5 = at(C, "makes eight", 1, default=13.5)
mw = []
for i in calls[1:]:
    mw.append(g("fade", tc[i], edge(i)))
for i in calls:
    mw.append(g("pop", tc[i], node(i)))
hit_t = {calls[7]: t_hit2, calls[8]: t_hit3}
for i, th in hit_t.items():
    mw.append(g("pop", th, node(i, "hit")))
    t = TREE[i]
    mw.append(txt(t["x"], t["y"] + 32, "memo", 13, LIME, extra=' font-weight="600"', cls="fade", d=th))
# memo panel in the space the cut branches leave
px, py = 248, 132
mw.append(g("fade", 0.4, f'<rect x="{px}" y="{py}" width="104" height="146" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>'
                         f'<text x="{px + 52}" y="{py + 22}" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">memo</text>'))
for k, (n, tsv) in enumerate([(2, t_save2), (3, t_save3), (4, t_save4), (5, t_save5)]):
    col = LIME if n == 5 else LW
    mw.append(txt(px + 52, py + 50 + k * 26, f"{n} → {TABLE[n]}", 16, col, extra=' font-weight="600" class="code"', cls="pop", d=tsv))
mw.append(swap_text(20, 284, ["", "9 calls, not 15"], [0, t_save5 + 0.3], fs=15, fill=LIME, anchor="start", code=False))
figs["MemoWalk"] = "\n".join(mw)


# ---------- Collapse (card 9) ----------
C = 9
t_hit = at(C, "now comes from the memo", default=4.5)
t_cut = at(C, "nothing below it", default=6.0)
t_9 = at(C, "fifteen calls shrink", default=8.0)
t_30 = at(C, "for thirty stairs", default=10.0)
cl = []
cut = set()
for i, t in enumerate(TREE):
    if t["hit"]:
        cut |= set(subtree(i)[1:])
for i in range(1, len(TREE)):
    e = edge(i)
    cl.append(g("out", t_cut + 0.15 * (TREE[i]["depth"] - 2), g("fade", 0.2, e)) if i in cut else g("fade", 0.2, e))
for i in range(len(TREE)):
    nd = g("fade", 0.2, node(i))
    if i in cut:
        nd = g("out", t_cut + 0.15 * (TREE[i]["depth"] - 2), nd)
    cl.append(nd)
for i, t in enumerate(TREE):
    if t["hit"]:
        cl.append(g("pop", t_hit, node(i, "hit") + node_ring(i, LIME)))
        cl.append(txt(t["x"], t["y"] + 34, "memo", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_cut + 0.6))
cl.append(swap_text(180, 262, ["15 calls", "9 calls"], [0.3, t_9], fs=16, fill=LW, final_fill=LIME, code=False))
cl.append(caption("30 stairs: 2,692,537 → 59 calls", t_30, y=286, color=LIME))
figs["Collapse"] = "\n".join(cl)


# ---------- Code: memo (card 10) ----------
figs["CodeMemo"] = code_card("ways_memo", y0=8, hl=(3, 6)) + "\n" + caption("Call it as ways_memo(5, {}).", 2.0, y=258, color=MUT) + "\n" + caption("Top down: question first, base cases last.", 2.4, y=284, fs=14)


# ---------- Bottom up (card 11) ----------
C = 11
RX0, RW_, RG_ = 16, 48, 8


def rcx(i):
    return RX0 + i * (RW_ + RG_) + RW_ / 2


RY = 116
t_bz = at(C, "stairs zero and one", 1, default=3.5)
t_bo = at(C, "stairs zero and one", 3, default=4.0)
t_arc = [at(C, f"stair {w} is", default=5.0 + 1.4 * k) for k, w in enumerate(["two", "three", "four", "five"])]
t_val = [at(C, f"{a} plus {b}", 2, nth=1, default=5.8 + 1.4 * k) for k, (a, b) in enumerate([("one", "one"), ("two", "one"), ("three", "two"), ("five", "three")])]
t_eight = at(C, "makes eight", 1, default=11.0)
bu = [txt(RX0 + 6 * 56 - 8, RY + 66, "", 1)]
for i in range(N + 1):
    bu.append(txt(rcx(i), RY + 66, str(i), 13, MUT, cls="fade", d=0.2))
    bu.append(cell(RX0 + i * 56, RY, RW_, 48, "", "panel", cls="fade", d=0.2))
bu.append(cell(RX0, RY, RW_, 48, 1, "on", 18, cls="pop", d=t_bz))
bu.append(cell(RX0 + 56, RY, RW_, 48, 1, "on", 18, cls="pop", d=t_bo))
bu.append(txt(RX0, RY + 86, "stairs 0 and 1: base cases", 13, MUT, anchor="start", cls="fade", d=t_bz))
sums = []
for k, i in enumerate(range(2, N + 1)):
    t_in = t_arc[k]
    t_out = t_arc[k + 1] - 0.1 if k + 1 < len(t_arc) else None
    arcs = arc(rcx(i - 1), rcx(i) - 6, RY - 2, 12, LIME, 2.5) + arc(rcx(i - 2), rcx(i) + 4, RY - 2, 26, LW, 2.5)
    bu.append(flash(arcs, t_in, t_out))
    bu.append(cell(RX0 + i * 56, RY, RW_, 48, TABLE[i], "hit" if i == N else "on", 18, cls="pop", d=t_val[k]))
    sums.append(f"{TABLE[i - 1]} + {TABLE[i - 2]} = {TABLE[i]}")
bu.append(f'<rect class="fade" style="--d:{t_arc[0] - 0.2:.2f}s" x="70" y="214" width="220" height="44" rx="12" fill="{P}"/>')
bu.append(swap_text(180, 242, sums, t_val, fs=18, fill=LW, final_fill=LIME))
bu.append(txt(16, 40, "", 1))
bu.append(caption("Smallest first. No recursion.", t_eight + 0.3, y=284))
figs["BottomUp"] = "\n".join(bu)


# ---------- Code: table (card 12) ----------
ct2 = [code_card("ways_table", y0=8, hl=(3,))]
for i in range(N + 1):
    ct2.append(txt(rcx(i), 188, str(i), 13, MUT, cls="fade", d=1.2))
    ct2.append(cell(RX0 + i * 56, 198, RW_, 40, TABLE[i], "hit" if i == N else ("off" if i < 2 else "on"), 17, cls="up", d=1.3 + 0.12 * i))
ct2.append(txt(rcx(0) + 28, 256, "base", 13, MUT, cls="fade", d=1.3))
ct2.append(caption("dp[5] is the answer: 8.", 2.4, y=284))
figs["CodeTable"] = "\n".join(ct2)


# ---------- Two values (card 13) ----------
C = 13
t_keep = at(C, "so keep just two", default=4.5)
t_step = at(C, "each step", nth=2, default=7.0)
t_grow = at(C, "the memory never grows", default=11.5)
hop_t = [t_step + 0.4 + 0.85 * k for k in range(4)]
TV0, TVY = 16, 22
tv = [g("fade", 0.3, "".join(cell(TV0 + i * 56, TVY, RW_, 40, "", "panel") for i in range(N + 1)))]
for i in range(N + 1):
    x = TV0 + i * 56
    base = cell(x, TVY, RW_, 40, TABLE[i], "on", 17)
    if i < 2:
        el = g("fade", 0.3, base)
    else:
        el = g("pop", hop_t[i - 2] + 0.2, base)
    if i < N - 1:
        tdim = hop_t[i] if i < 4 else None
        el = el + (g("fade", tdim + 0.1, cell(x, TVY, RW_, 40, TABLE[i], "off", 17)) if tdim else "")
    tv.append(el)
win = (f'<rect x="{TV0 + 4 * 56 - 4}" y="{TVY - 4}" width="{56 + RW_ + 8}" height="48" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>'
       f'<text x="{TV0 + 4 * 56 + RW_ / 2:g}" y="{TVY + 62}" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">prev</text>'
       f'<text x="{TV0 + 5 * 56 + RW_ / 2:g}" y="{TVY + 62}" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">cur</text>')
tv.append(g("fade", t_keep, walk(win, [(t, -56, 0) for t in hop_t])))
tv.append(swap_text(180, 124, [f"prev, cur = {a}, {b}" for a, b in [(1, 1), (1, 2), (2, 3), (3, 5), (5, 8)]], [t_keep] + [h + 0.2 for h in hop_t], fs=14, fill=LW, final_fill=LIME))
tv.append(code_card("ways_two", y0=144, hl=(3,), d0=0.4))
tv.append(txt(342, 172, "two numbers, any n", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t_grow))
figs["TwoValues"] = "\n".join(tv)


# ---------- Cost (card 14) ----------
C = 14
t_plain = at(C, "plain recursion makes", default=3.5)
t_memo = at(C, "the memo makes", default=6.5)
t_tab = at(C, "the table takes", default=8.0)
t_rule = at(C, "the cost is", default=10.0)
PLAIN, MEMO, STEPS = 2_692_537, 59, 29


def bar_w(v):
    return max(3, 328 * v / PLAIN)


cs = [txt(180, 26, "30 stairs", 15, LW, extra=' font-weight="600"', cls="fade", d=0.2),
      txt(16, 56, "plain recursion", 13, MUT, anchor="start", cls="fade", d=t_plain),
      f'<rect class="grow" style="--d:{t_plain:.2f}s" x="16" y="64" width="{bar_w(PLAIN):.1f}" height="22" rx="5" fill="{CORAL}"/>',
      txt(344, 106, "2,692,537 calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_plain + 0.6),
      txt(16, 132, "memo, top down", 13, MUT, anchor="start", cls="fade", d=t_memo),
      f'<rect class="grow" style="--d:{t_memo:.2f}s" x="16" y="140" width="{bar_w(MEMO):.1f}" height="22" rx="1.5" fill="{LIME}"/>',
      txt(28, 157, "59 calls", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_memo + 0.2),
      txt(16, 186, "table, bottom up", 13, MUT, anchor="start", cls="fade", d=t_tab),
      f'<rect class="grow" style="--d:{t_tab:.2f}s" x="16" y="194" width="{bar_w(STEPS):.1f}" height="22" rx="1.5" fill="{LIME}"/>',
      txt(28, 211, "29 loop steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_tab + 0.2),
      g("up", t_rule, f'<rect x="28" y="234" width="304" height="34" rx="10" fill="{P}"/>'
                      f'<text x="180" y="256" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">cost = states × work per state</text>'),
      caption("Bars drawn to scale.", t_rule + 0.6, y=289, color=MUT, fs=13)]
figs["Cost"] = "\n".join(cs)


# ---------- The recipe (card 15) ----------
C = 15
steps = [("1", "State", "dp[i]: ways to reach stair i", at(C, "first", default=3.5)),
         ("2", "Choice", "dp[i] = dp[i - 1] + dp[i - 2]", at(C, "second", default=6.5)),
         ("3", "Base cases", "dp[0] = dp[1] = 1", at(C, "third", default=9.5)),
         ("4", "Order", "i = 2, 3, 4, ... small to big", at(C, "fourth", default=11.5))]
rc = []
for k, (num, head, ex, t) in enumerate(steps):
    y = 8 + k * 70
    assert 60 + len(ex) * 13 * 0.6 <= 348, ex
    rc.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="62" rx="10" fill="{P}"/>'
                         f'<circle cx="32" cy="{y + 31}" r="14" fill="{LIME}"/>'
                         f'<text x="32" y="{y + 36}" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">{num}</text>'
                         f'<text x="58" y="{y + 25}" font-size="15" font-weight="600" fill="{LIME}">{esc(head)}</text>'
                         f'<text x="58" y="{y + 48}" class="code" font-size="13" fill="{LW}">{esc(ex)}</text>'))
figs["TheRecipe"] = "\n".join(rc)


# ---------- the grid ----------
GX0, GCW, GY0, GRH, GGAP = 60, 56, 16, 50, 4


def gx(c):
    return GX0 + c * (GCW + GGAP)


def gy(r):
    return GY0 + r * (GRH + GGAP)


def gcx(c):
    return gx(c) + GCW / 2


def gcy(r):
    return gy(r) + GRH / 2


assert gx(GC - 1) + GCW <= 300 and gy(GR - 1) + GRH <= 180


def gcell(r, c, v="", state="panel", cls="", d=None, fs=18):
    return cell(gx(c), gy(r), GCW, GRH, v, state, fs, cls, d)


def grid_frame(d=0.2):
    return g("fade", d, "".join(gcell(r, c) for r in range(GR) for c in range(GC)))


def robot(x, y):
    return (f'<line x1="{x}" y1="{y - 16}" x2="{x}" y2="{y - 10}" stroke="{LIME}" stroke-width="2"/>'
            f'<circle cx="{x}" cy="{y - 18}" r="3" fill="{LIME}"/>'
            f'<rect x="{x - 14}" y="{y - 10}" width="28" height="22" rx="6" fill="{LIME}"/>'
            f'<circle cx="{x - 6}" cy="{y + 1}" r="3" fill="{G}"/><circle cx="{x + 6}" cy="{y + 1}" r="3" fill="{G}"/>')


def flag(x, y):
    return (f'<line x1="{x}" y1="{y - 18}" x2="{x}" y2="{y + 14}" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<path d="M{x} {y - 18} l20 7 l-20 7 z" fill="{LW}"/>')


def polyline(pts, color, d, off=(0, 0), dash=False):
    s = " ".join(f"{gcx(c) + off[0]:.1f} {gcy(r) + off[1]:.1f}" for r, c in pts)
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{s}" fill="none" stroke="{color}" '
            f'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


# ---------- Grid paths (card 16) ----------
C = 16
t_rd = at(C, "only moves right or down", default=6.0)
t_hm = at(C, "how many paths", default=8.0)
t_state = at(C, "the state is", default=11.5)
gp = [grid_frame(0.2),
      g("pop", 0.6, robot(34, gcy(0))),
      g("pop", 0.9, flag(310, gcy(GR - 1))),
      txt(34, gcy(0) + 30, "start", 13, MUT, cls="fade", d=0.6),
      txt(320, gcy(GR - 1) + 30, "goal", 13, MUT, cls="fade", d=0.9),
      polyline([(0, 0), (0, 3), (2, 3)], LIME, t_rd, (0, -6)),
      polyline([(0, 0), (1, 0), (1, 1), (2, 1), (2, 3)], LW, t_rd + 0.5, (0, 6))]
for r in range(GR):
    for c in range(GC):
        gp.append(txt(gcx(c) + 16, gy(r) + 16, "?", 13, LIME if (r, c) == (GR - 1, GC - 1) else MUT, extra=' font-weight="600"', cls="fade", d=t_state + 0.05 * (r * GC + c)))
gp.append(txt(180, 206, "3 rows, 4 columns", 14, MUT, cls="fade", d=0.4))
gp.append(txt(180, 232, "moves: right → or down ↓", 15, LW, extra=' font-weight="600"', cls="fade", d=t_rd))
gp.append(caption("How many paths reach the goal?", t_hm, y=270))
gp.append(caption("state: paths to each cell", t_state, y=290, color=MUT, fs=13))
figs["GridPaths"] = "\n".join(gp)


# ---------- From above or left (card 17) ----------
C = 17
t_ab = at(C, "the cell above", default=6.0)
t_le = at(C, "on its left", default=7.5)
t_row = at(C, "the top row", default=9.5)
TR_, TC_ = 2, 2
fa = [grid_frame(0.2),
      gcell(TR_, TC_, "", "panel"),
      g("fade", 0.6, ring(gx(TC_), gy(TR_), GCW, GRH, LIME)),
      gcell(TR_ - 1, TC_, GRID[TR_ - 1][TC_], "on", cls="pop", d=t_ab),
      g("fade", t_ab + 0.2, arrow(gcx(TC_), gy(TR_) - 14, gcx(TC_), gy(TR_) + 14, LIME, 3, 8)),
      gcell(TR_, TC_ - 1, GRID[TR_][TC_ - 1], "on", cls="pop", d=t_le),
      g("fade", t_le + 0.2, arrow(gx(TC_) - 18, gcy(TR_), gx(TC_) + 14, gcy(TR_), LIME, 3, 8)),
      gcell(TR_, TC_, GRID[TR_][TC_], "hit", cls="pop", d=t_le + 0.8)]
for c in range(GC):
    fa.append(gcell(0, c, 1, "on", cls="fade", d=t_row + 0.08 * c, fs=16))
for r in range(1, GR):
    fa.append(gcell(r, 0, 1, "on", cls="fade", d=t_row + 0.08 * (GC + r), fs=16))
fa.append(g("fade", 0.6, f'<rect x="70" y="196" width="220" height="44" rx="12" fill="{P}"/>'))
fa.append(swap_text(180, 224, ["paths here = above + left", f"above {GRID[1][2]} + left {GRID[2][1]} = {GRID[2][2]}"],
                    [0.6, t_le + 0.8], fs=14, fill=LW, final_fill=LIME, code=False))
fa.append(caption("Edges: one straight path each.", t_row + 0.4, y=276))
figs["FromAboveOrLeft"] = "\n".join(fa)


# ---------- Grid walk (card 18) ----------
C = 18
t_ones = at(C, "all ones", 1, default=4.0)
order = [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3)]
t_cells = [at(C, "is two", 1, default=6.0),
           at(C, "then three", 1, default=6.8),
           at(C, "then four", 1, default=7.6),
           at(C, "three three", 1, default=9.0),
           at(C, "then six", 1, default=9.8),
           at(C, "then ten", 1, default=10.6)]
t_corner = at(C, "ten paths reach", default=12.0)
gw = [grid_frame(0.2)]
for c in range(GC):
    gw.append(gcell(0, c, 1, "on", cls="pop", d=t_ones + 0.06 * c))
for r in range(1, GR):
    gw.append(gcell(r, 0, 1, "on", cls="pop", d=t_ones + 0.06 * (GC + r)))
reads, arrows = [], []
for k, ((r, c), t) in enumerate(zip(order, t_cells)):
    t_in = t - 0.45
    t_out = t_cells[k + 1] - 0.5 if k + 1 < len(order) else None
    arr = arrow(gcx(c), gy(r) - 12, gcx(c), gy(r) + 12, LIME, 3, 7) + arrow(gx(c) - 14, gcy(r), gx(c) + 12, gcy(r), LIME, 3, 7)
    arrows.append(flash(arr, t_in, t_out))
    gw.append(gcell(r, c, GRID[r][c], "hit" if (r, c) == (GR - 1, GC - 1) else "on", cls="pop", d=t))
    reads.append(f"{GRID[r - 1][c]} + {GRID[r][c - 1]} = {GRID[r][c]}")
gw += arrows
gw.append(txt(180, 196, "above + left", 13, MUT, cls="fade", d=t_cells[0] - 0.45))
gw.append(f'<rect class="fade" style="--d:{t_cells[0] - 0.45:.2f}s" x="90" y="204" width="180" height="40" rx="12" fill="{P}"/>')
gw.append(swap_text(180, 231, reads, [t - 0.45 for t in t_cells], fs=18, fill=LW, final_fill=LIME))
gw.append(caption("10 paths reach the corner.", t_corner, y=278))
figs["GridWalk"] = "\n".join(gw)


# ---------- Code: grid (card 19) ----------
figs["CodeGrid"] = code_card("grid_paths", y0=8, hl=(6,)) + "\n" + caption("grid_paths(3, 4) returns 10.", 2.2, y=262)


# ---------- Where it shows up (card 20) ----------
def panel(y, title, body, d, h=62):
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 22}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')


C = 20
t_lcs = at(C, "longest common subsequence", default=3.5)
t_edit = at(C, "edit distance", default=7.0)
t_block = at(C, "blocked cells", default=10.0)
t_knap = at(C, "knapsack", default=13.0)
lcs_body = (f'<text x="22" y="{8 + 46}" class="code" font-size="14" fill="{LW}">c<tspan fill="{LIME}">ake</tspan> and l<tspan fill="{LIME}">ake</tspan></text>'
            f'<text x="190" y="{8 + 46}" font-size="13" fill="{MUT}">longest shared: ake</text>')
edit_body = (f'<text x="22" y="{78 + 46}" class="code" font-size="14" fill="{LW}">c<tspan fill="{CORAL}">a</tspan>t → c<tspan fill="{LIME}">u</tspan>t</text>'
             f'<text x="190" y="{78 + 46}" font-size="13" fill="{MUT}">one change</text>')
blk = "".join(cell(22 + c * 30, 148 + 30, 26, 22, "0" if (c == 2) else "", "bad" if c == 2 else "on", 13) for c in range(4))
block_body = blk + f'<text x="190" y="{148 + 46}" font-size="13" fill="{MUT}">blocked cell holds 0</text>'
knap_body = f'<text x="22" y="{218 + 46}" font-size="13" fill="{LW}">take it or skip it, with a weight limit</text>'
figs["Variants"] = "\n".join([
    panel(8, "Longest common subsequence", lcs_body, t_lcs),
    panel(78, "Edit distance", edit_body, t_edit),
    panel(148, "Grid with blocked cells", block_body, t_block),
    panel(218, "Knapsack (Part 20)", knap_body, t_knap),
])


# ---------- Spot it (card 21) ----------
C = 21
items = ["Count the ways", "The most or the least", "A yes or no built from choices", "Recursion repeats the same calls"]
t_items = [at(C, "counting the ways", default=3.0), at(C, "the most or", default=4.0),
           at(C, "a yes or no", default=5.0), at(C, "if plain recursion", default=7.0)]
t_ask = at(C, "then ask", default=10.0)
sp = []
for k, (it, t) in enumerate(zip(items, t_items)):
    y = 10 + k * 50
    sp.append(f'<g class="up" style="--d:{t:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:{t_ask:.2f}s"><rect x="8" y="216" width="344" height="64" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="240" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="264" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">What smaller question builds this one?</text></g>')
figs["SpotIt"] = "\n".join(sp)


os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed)" if WORDS else "(default timings)")
