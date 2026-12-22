"""Generate the lc-find-the-duplicate-number short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-find-the-duplicate-number/figures.py src/components/shorts/figures/lc-find-the-duplicate-number
Walk timings come from the narration's word timings (public/shorts/lc-find-the-duplicate-number/audio/manifest.json).
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import path_from_zero, trace_count, trace_pairs, trace_walks  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

MAIN = [5, 3, 4, 4, 6, 2, 1]
COPIES = [4, 1, 4, 4, 2]
TAIL, LOOP = path_from_zero(MAIN)
assert (TAIL, LOOP) == ([0, 5, 2], [4, 6, 1, 3])
FIRST, SECOND = trace_walks(MAIN)
assert FIRST == [(5, 2), (2, 6), (4, 3), (6, 6)] and SECOND == [(5, 1), (2, 3), (4, 4)]

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-find-the-duplicate-number", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(title, word, n=1, default=None):
    """Start time of the n-th spoken occurrence of word on the card whose narration starts with title."""
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) != len(c["words"]):
                break
            hits = [c["words"][i][0] for i, t in enumerate(toks) if norm(t) == norm(word)]
            if len(hits) >= n:
                return hits[n - 1]
            break
    if MAN or default is None:
        print("WARNING: default used for", title, word, n, file=sys.stderr)
    return default


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def an(cls, d):
    return f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""


def g(cls, d, inner):
    return f'<g{an(cls, d)}>{inner}</g>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight="", cls="", d=0.0, code=False):
    c = (cls + " code").strip() if code else cls
    a = f' class="{c}"' if c else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    wt = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{wt}>{esc(s)}</text>'


def caption(text, d, y=282, color=LIME, fs=15):
    return txt(180, y, text, fs, color, weight="600", cls="fade", d=d)


def panel(x, y, w, h, fill=P, rx=12, stroke=None, cls="", d=0.0):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect{an(cls, d)} x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", code=False):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = txt(x, y, v, fs, f, anchor, "600", "fade", t, code)
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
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


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=(), x0=8, w=344):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [panel(x0, y0, w, h, P, 12, MID),
           f'<circle cx="{x0 + 18}" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="{x0 + 32}" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="{x0 + 46}" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{x0 + 14 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- the array row ----------
CW, GAP = 40, 6


def cx(i, n=7):
    x0 = (360 - (n * CW + (n - 1) * GAP)) / 2
    return x0 + i * (CW + GAP) + CW / 2


def cell(i, v, y, n=7, fill=LW, ink=G, cls="", d=0.0, h=40):
    x = cx(i, n) - CW / 2
    return g(cls, d, f'<rect x="{x:g}" y="{y:g}" width="{CW}" height="{h}" rx="7" fill="{fill}"/>'
                     + txt(cx(i, n), y + h / 2 + 7, str(v), 19, ink, weight="600", code=True))


def row(y, vals, cls="", d=0.0, stagger=0.0, fill=LW, ink=G, h=40):
    n = len(vals)
    return "\n".join(cell(i, v, y, n, fill, ink, cls, d + i * stagger, h) for i, v in enumerate(vals))


def positions(y, n=7, d=0.2, label=True, fill=MUT):
    out = [txt(cx(i, n), y, str(i), 13, fill, cls="fade", d=d, code=True) for i in range(n)]
    if label:
        out.append(txt(cx(0, n) - CW / 2, y + 18, "position", 12, fill, anchor="start", cls="fade", d=d))
    return "\n".join(out)


def box_at(i, y, n=7, h=40, color=LIME, cls="pop", d=0.0, sw=3):
    x = cx(i, n) - CW / 2 - 3
    return f'<rect{an(cls, d)} x="{x:g}" y="{y - 3:g}" width="{CW + 6}" height="{h + 6}" rx="9" fill="none" stroke="{color}" stroke-width="{sw}"/>'


# ---------- the graph ----------
R = 17
XY = {0: (30, 160), 5: (92, 160), 2: (154, 160), 4: (222, 160), 6: (272, 108), 1: (326, 160), 3: (272, 212)}


def shift(xy, dy=0, dx=0):
    return {k: (x + dx, y + dy) for k, (x, y) in xy.items()}


def arrow(p, q, color=MUT, w=2, r=R, cls="", d=0.0):
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    sx, sy = x0 + ux * (r + 2), y0 + uy * (r + 2)
    tx, ty = x1 - ux * (r + 3), y1 - uy * (r + 3)
    bx, by = tx - ux * 8, ty - uy * 8
    body = (f'<path d="M{sx:.1f} {sy:.1f} L{bx:.1f} {by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{tx:.1f} {ty:.1f} L{bx - uy * 5:.1f} {by + ux * 5:.1f} L{bx + uy * 5:.1f} {by - ux * 5:.1f} z" fill="{color}"/>')
    return g(cls, d, body)


def node(p, label, fill=P, ink=LW, cls="", d=0.0, r=R, stroke=MID):
    x, y = p
    return g(cls, d, f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
                     + txt(x, y + 5, str(label), 15, ink, weight="600", code=True))


def graph(xy, vals=MAIN, nodes=None, color=MUT, loop_fill=P):
    nodes = nodes if nodes is not None else list(xy)
    out = [arrow(xy[i], xy[vals[i]], color) for i in nodes]
    out += [node(xy[i], i) for i in nodes]
    return "\n".join(out)


def ring(p, kind, r=None):
    x, y = p
    rad, c = (21, LW) if kind == "slow" else (25, LIME)
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r or rad}" fill="none" stroke="{c}" stroke-width="3"/>'


def legend(y=22, x=16, d=0.2, names=("slow", "fast")):
    return g("fade", d,
             f'<circle cx="{x + 7}" cy="{y - 4}" r="6" fill="none" stroke="{LW}" stroke-width="3"/>'
             + txt(x + 20, y, names[0], 13, LW, anchor="start", weight="600")
             + f'<circle cx="{x + 74}" cy="{y - 4}" r="7" fill="none" stroke="{LIME}" stroke-width="3"/>'
             + txt(x + 88, y, names[1], 13, LIME, anchor="start", weight="600"))


figs = {}

# ====================== cover ======================
figs["Cover"] = "\n".join([
    txt(180, 52, "one number repeats", 14, MUT, cls="fade", d=0.2),
    row(72, MAIN, cls="up", d=0.3, stagger=0.06),
    box_at(2, 72, d=1.2), box_at(3, 72, d=1.35),
    g("pop", 1.7, panel(118, 140, 124, 100, P, 16, LIME)
      + txt(180, 162, "answer", 13, MUT)
      + txt(180, 220, "4", 52, LIME, weight="600", code=True)),
    caption("Find it. Change nothing.", 2.1, y=276, color=LW),
])

# ====================== the problem: tally each number by hand ======================
T = "One number shows up more than once."
t_seven = at(T, "Here", 1, 6.0)
t_four = at(T, "Four", 1, 9.0)
t_ret = at(T, "return", 1, 11.0)
dt = max(0.25, (t_four - t_seven - 0.3) / 7)
read = [t_seven + 0.2 + dt * k for k in range(7)]
prob = [txt(180, 24, "7 cells, numbers 1 to 6", 14, LW, weight="600", cls="fade", d=0.3),
        row(40, MAIN, cls="up", d=0.4, stagger=0.05)]
tally_x = {v: 38 + (v - 1) * 57 for v in range(1, 7)}
prob.append(txt(20, 130, "how often each number appears", 13, MUT, anchor="start", cls="fade", d=1.0))
for v in range(1, 7):
    prob.append(panel(tally_x[v] - 24, 144, 48, 84, P, 8, cls="fade", d=1.1))
    prob.append(txt(tally_x[v], 252, str(v), 16, LW, weight="600", cls="fade", d=1.1, code=True))
seen_count = {}
for i, v in enumerate(MAIN):
    seen_count[v] = seen_count.get(v, 0) + 1
    k = seen_count[v]
    y = 200 - (k - 1) * 30
    col = CORAL if k == 2 else LW
    prob.append(g("out", read[i] + dt - 0.05, g("fade", read[i], box_at(i, 40, cls="", color=LIME))) if i < 6
                else g("out", read[i] + dt, g("fade", read[i], box_at(i, 40, cls="", color=LIME))))
    prob.append(f'<rect class="pop" style="--d:{read[i] + 0.1:.2f}s" x="{tally_x[v] - 16}" y="{y}" width="32" height="24" rx="5" fill="{col}"/>')
prob.append(box_at(2, 40, d=t_four, color=CORAL))
prob.append(box_at(3, 40, d=t_four + 0.3, color=CORAL))
prob.append(g("pop", t_ret, panel(tally_x[4] - 28, 140, 56, 120, "none", 10, CORAL)))
prob.append(caption("return 4", t_ret + 0.2, y=284))
figs["TheProblem"] = "\n".join(prob)

# ====================== the rules ======================
RU = "Do not change it, and keep little."
r_change = at(RU, "change", 2, 3.5)
r_mem = at(RU, "memory", 1, 5.5)
r_sort = at(RU, "Sorting", 1, 8.5)
r_write = at(RU, "Writing", 1, 11.0)
SRT = sorted(MAIN)
rules = []
# sorting: cells slide into sorted order, then a cross
rules.append(g("up", r_sort - 0.4, panel(8, 12, 344, 92, P) + txt(20, 32, "sort it", 14, LW, anchor="start", weight="600")))
order = sorted(range(7), key=lambda i: (MAIN[i], i))
for new, old in enumerate(order):
    x_new, x_old = 58 + new * 36, 58 + old * 36
    chip = f'<rect x="{x_new - 15}" y="48" width="30" height="32" rx="6" fill="{LW}"/>' + txt(x_new, 70, str(MAIN[old]), 16, G, weight="600", code=True)
    rules.append(g("fade", r_sort - 0.2, walk(chip, [(x_old, 0), (x_new, 0)], [r_sort + 0.5])))
rules.append(txt(340, 32, "✗ changes the array", 13, CORAL, anchor="end", weight="600", cls="fade", d=r_sort + 1.1))
# writing down: a growing pile of chips
rules.append(g("up", r_write - 0.3, panel(8, 112, 344, 92, P) + txt(20, 132, "write down what you saw", 14, LW, anchor="start", weight="600")))
for k in range(12):
    rules.append(f'<rect class="pop" style="--d:{r_write + 0.2 + 0.13 * k:.2f}s" x="{22 + k * 26}" y="150" width="20" height="30" rx="4" fill="{CORAL}"/>')
rules.append(txt(340, 197, "✗ grows with the array", 13, CORAL, anchor="end", weight="600", cls="fade", d=r_write + 1.8))
rules.append(g("up", r_change - 0.3, panel(8, 216, 168, 68, P) + txt(92, 244, "array", 13, MUT)
               + txt(92, 268, "read only", 16, LIME, weight="600")))
rules.append(g("up", r_mem - 0.3, panel(184, 216, 168, 68, P) + txt(268, 244, "extra memory", 13, MUT)
               + txt(268, 268, "a few variables", 16, LIME, weight="600")))
figs["TheRules"] = "\n".join(rules)

# ====================== pigeonhole: 7 cells into 6 boxes ======================
PG = "Why must a number repeat at all?"
p_give = at(PG, "Give", 1, 3.5)
p_drop = at(PG, "drop", 1, 5.0)
p_six = at(PG, "Six", 2, 9.0)
p_seventh = at(PG, "seventh", 1, 9.0)
p_max = at(PG, "array", 1, 11.0)
bx = {v: 38 + (v - 1) * 57 for v in range(1, 7)}
pig = [row(16, MAIN, cls="fade", d=0.3, fill=MID, ink=MUT)]
for v in range(1, 7):
    pig.append(g("up", p_give + 0.08 * v, f'<path d="M{bx[v] - 23} 130 V212 H{bx[v] + 23} V130" fill="none" stroke="{LW}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
                 + txt(bx[v], 234, str(v), 16, LW, weight="600", code=True)))
drop_order = [0, 1, 2, 4, 5, 6, 3]  # the second 4 last
step = max(0.2, (p_six - p_drop) / 6)
for k, i in enumerate(drop_order):
    v = MAIN[i]
    last = k == 6
    t = p_seventh if last else p_drop + step * k
    ex, ey = bx[v], (152 if last else 188)
    chip = (f'<rect x="{ex - 18}" y="{ey - 16}" width="36" height="32" rx="6" fill="{CORAL if last else LW}"/>'
            + txt(ex, ey + 6, str(v), 17, INK if last else G, weight="600", code=True))
    pig.append(g("fade", t, walk(chip, [(cx(i), 36), (ex, ey)], [t + 0.1])))
pig.append(txt(bx[4], 122, "shared", 13, CORAL, weight="600", cls="fade", d=p_seventh + 0.6))
pig.append(caption("7 cells, 6 numbers: one repeats.", p_seventh + 0.9, y=260))
pig.append(txt(180, 284, "at most 100,001 cells", 13, MUT, cls="fade", d=p_max))
figs["WhyRepeat"] = "\n".join(pig)

# ====================== think: every number is also a position ======================
TH = "What else is each number good for?"
th_pos = at(TH, "zero", 1, 2.0)
th_range = at(TH, "Every", 1, 5.0)
th_also = at(TH, "names", 1, 8.0)
think = [txt(16, 30, "the array", 13, MUT, anchor="start", cls="fade", d=0.2),
         row(44, MAIN, cls="up", d=0.3, stagger=0.05),
         txt(16, 208, "positions", 13, MUT, anchor="start", cls="fade", d=th_pos - 0.3)]
for i in range(7):
    think.append(g("pop", th_pos + 0.14 * i, panel(cx(i) - 20, 222, 40, 34, P, 7, MID) + txt(cx(i), 245, str(i), 17, LW, weight="600", code=True)))
think.append(txt(180, 124, "numbers: 1 to 6", 14, LW, weight="600", cls="fade", d=th_range))
think.append(txt(180, 148, "positions: 0 to 6", 14, LW, weight="600", cls="fade", d=th_range + 0.3))
# light the matching pairs one at a time: a number, and the position it names
for k, i in enumerate((0, 1, 4)):
    v = MAIN[i]
    t = th_also + 1.0 * k
    tn = th_also + 1.0 * (k + 1) - 0.1
    pair = box_at(i, 44, cls="", color=LIME) + f'<rect x="{cx(v) - 23}" y="219" width="46" height="40" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>' \
        + txt(180, 188, f"the {v} in cell {i} also names position {v}", 14, LIME, weight="600")
    el = g("fade", t, pair)
    think.append(g("out", tn, el) if k < 2 else el)
figs["ThinkFirst"] = "\n".join(think)

# ====================== the obvious way: every pair ======================
OB = "Compare every number with the others."
o_first = at(OB, "compare", 2, 2.5)
o_no = at(OB, "No", 1, 5.0)
o_same = at(OB, "same", 1, 6.0)
o_then = at(OB, "Then", 1, 7.5)
o_again = at(OB, "again", 1, 10.0)
pairs = trace_pairs(MAIN)
assert len(pairs) == 12 and pairs[-1] == (2, 3)
times = []
d1 = max(0.2, (o_no - o_first) / 6)
times += [o_first + d1 * k for k in range(6)]
d2 = max(0.2, (o_then - o_same) / 5)
times += [o_same + d2 * k for k in range(5)]
times += [o_again - 0.2]
ys = 92
ob = [row(ys, MAIN, cls="up", d=0.2), positions(ys - 12, d=0.3, label=False)]


def mark(i, y, label, color):
    x = cx(i)
    return (f'<path d="M{x} {y} l-7 10 h14 z" fill="{color}"/>'
            + txt(x, y + 26, label, 13, color, weight="600"))


first_path = [(cx(i), 0) for i, _ in pairs]
other_path = [(cx(j), 0) for _, j in pairs]
ob.append(g("fade", times[0] - 0.2, walk(mark(pairs[-1][0], 137, "first", LW), first_path, times[1:])))
ob.append(g("fade", times[0] - 0.2, walk(mark(pairs[-1][1], 137, "other", LIME), other_path, times[1:])))
ob.append(txt(16, 40, "comparisons", 13, MUT, anchor="start", cls="fade", d=0.3))
ob.append(swap_text(130, 41, [str(k) for k in range(13)], [0.3] + times, fs=18, code=True))
ob.append(box_at(2, ys, d=o_again + 0.2)); ob.append(box_at(3, ys, d=o_again + 0.35))
ob.append(panel(30, 190, 300, 46, P, cls="fade", d=0.4))
vals = ["start with the 5", "the 5 has no twin", "the 3 has no twin", "4 and 4: found"]
ob.append(swap_text(180, 219, vals, [times[0] - 0.2, o_no, o_then - 0.1, o_again + 0.3], fs=15, final_fill=LIME))
ob.append(caption("No extra memory, nothing changed.", o_again + 1.4, y=270, color=MUT))
figs["EveryPair"] = "\n".join(ob)

# ====================== the cost of every pair ======================
CO = "Five billion pairs is far too slow."
c_hund = at(CO, "hundred", 1, 3.0)
c_five = at(CO, "five", 2, 4.5)
c_again = at(CO, "again", 2, 8.5)
c_later = at(CO, "later", 1, 9.5)
cost = [txt(16, 22, "7 cells: 21 pairs", 14, LW, anchor="start", weight="600", cls="fade", d=0.2)]
SQ, ST = 22, 25
ox, oy = 46, 52
for j in range(1, 7):
    cost.append(txt(ox + (j - 1) * ST + SQ / 2, oy - 8, str(j), 12, MUT, cls="fade", d=0.2, code=True))
for i in range(6):
    cost.append(txt(ox - 14, oy + i * ST + 16, str(i), 12, MUT, cls="fade", d=0.2, code=True))
k = 0
for i in range(6):
    for j in range(i + 1, 7):
        cost.append(f'<rect class="pop" style="--d:{0.3 + 0.05 * k:.2f}s" x="{ox + (j - 1) * ST}" y="{oy + i * ST}" width="{SQ}" height="{SQ}" rx="4" fill="{LW}"/>')
        k += 1
# the last column: cell 6 is read six times
cost.append(f'<rect class="fade" style="--d:{c_later:.2f}s" x="{ox + 5 * ST - 3}" y="{oy - 3}" width="{SQ + 6}" height="{6 * ST + 3}" rx="6" fill="none" stroke="{CORAL}" stroke-width="3"/>')
cost.append(g("fade", c_later + 0.2, txt(352, 98, "cell 6 is", 13, CORAL, anchor="end", weight="600")
              + txt(352, 118, "read once per", 13, CORAL, anchor="end", weight="600")
              + txt(352, 138, "earlier cell", 13, CORAL, anchor="end", weight="600")))
cost.append(g("up", c_hund - 0.2, panel(8, 212, 344, 76, P) + txt(20, 236, "100,001 cells", 14, MUT, anchor="start")))
cost.append(f'<rect class="grow" style="--d:{c_five:.2f}s" x="20" y="246" width="320" height="12" rx="4" fill="{CORAL}"/>')
cost.append(txt(340, 278, "5,000,050,000 pairs", 17, CORAL, anchor="end", weight="600", cls="fade", d=c_five + 0.3))
figs["PairCost"] = "\n".join(cost)

# ====================== a middle step: count the small numbers ======================
CT = "Count the small numbers, then halve."
rounds = trace_count(MAIN)
assert rounds == [(1, 6, 3, 3), (4, 6, 5, 6), (4, 5, 4, 5)]
q1 = at(CT, "Ask", 1, 1.5)
a1 = at(CT, "higher", 1, 5.5)
q2 = at(CT, "Five", 1, 6.5)
a2 = at(CT, "so", 2, 11.6)
q3 = at(CT, "Four", 1, 10.8)
a3 = at(CT, "repeat", 2, 13.5)
QT = [q1, q2, q3]
SHOW = [at(CT, "Three", 2, 5.4), at(CT, "takes", 1, 9.4), at(CT, "takes", 2, 14.1)]
AT = [a1, a2, a3]
cnt = [txt(16, 24, "the array", 13, MUT, anchor="start", cls="fade", d=0.2),
       row(36, MAIN, cls="up", d=0.3),
       txt(16, 118, "where the repeat can be", 13, MUT, anchor="start", cls="fade", d=0.3)]
VX = {v: 52 + (v - 1) * 51 for v in range(1, 7)}
for v in range(1, 7):
    cnt.append(g("fade", 0.4, panel(VX[v] - 21, 130, 42, 40, LW, 7) + txt(VX[v], 157, str(v), 19, G, weight="600", code=True)))
# values ruled out after each answer: 1-3, then 6, then 5
gone = [([1, 2, 3], a1), ([6], a2), ([5], a3)]
for vs, t in gone:
    for v in vs:
        cnt.append(g("fade", t + 0.2, panel(VX[v] - 21, 130, 42, 40, MID, 7) + txt(VX[v], 157, str(v), 19, MUT, weight="600", code=True)))
cnt.append(g("pop", a3 + 0.5, f'<rect x="{VX[4] - 25}" y="126" width="50" height="48" rx="10" fill="none" stroke="{LIME}" stroke-width="4"/>'))
for r, (lo, hi, mid, c) in enumerate(rounds):
    t, ta = QT[r], AT[r]
    end = QT[r + 1] - 0.1 if r < 2 else None
    hits = "".join(f'<rect class="pop" style="--d:{t + 0.5 + 0.12 * k:.2f}s" x="{cx(i) - 23:g}" y="33" width="46" height="46" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>'
                   for k, i in enumerate([i for i, x in enumerate(MAIN) if x <= mid]))
    q = panel(8, 186, 344, 96, P) + txt(180, 212, f"cells holding {mid} or less?", 15, LW, weight="600")
    res = (txt(180, 242, f"{c} cells for {mid} numbers", 17, CORAL if c > mid else LW, weight="600")
           + txt(180, 270, f"too many: repeat is {mid} or less" if c > mid else f"not too many: repeat is above {mid}", 14, LIME, weight="600"))
    body = hits + g("fade", t, q) + g("fade", SHOW[r], res)
    cnt.append(g("out", end, body) if end else body)
figs["CountHalve"] = "\n".join(cnt)

# ====================== the cost of halving ======================
CC = "Seventeen passes beat five billion pairs."
h_half = at(CC, "half", 1, 2.0)
h_sev = at(CC, "seventeen", 2, 4.5)
h_each = at(CC, "Each", 2, 6.5)
h_reads = at(CC, "reads", 2, 9.5)
h_can = at(CC, "Can", 1, 11.0)
hc = [txt(16, 22, "possible values left", 13, MUT, anchor="start", cls="fade", d=0.2)]
left = 100_000
widths = []
for r in range(18):
    widths.append(left)
    left = (left + 1) // 2
assert widths[17] == 1 and widths[16] > 1
step_h = max(0.08, (h_sev - h_half) / 17)
for r, v in enumerate(widths):
    w = max(3, 320 * v / 100_000)
    hc.append(f'<rect class="grow" style="--d:{h_half + step_h * r:.2f}s" x="20" y="{32 + r * 7}" width="{w:.1f}" height="5" rx="2" fill="{LIME}"/>')
hc.append(txt(340, 48, "100,000", 13, LW, anchor="end", cls="fade", d=h_half))
hc.append(txt(340, 148, "1 left after 17 halvings", 14, LIME, anchor="end", weight="600", cls="fade", d=h_sev + 0.2))
hc.append(g("up", h_each - 0.3, panel(8, 166, 344, 118, P)))
hc.append(txt(20, 190, "17 full passes", 14, LW, anchor="start", weight="600", cls="fade", d=h_each))
hc.append(txt(340, 190, "1.7 million reads", 14, LIME, anchor="end", weight="600", cls="fade", d=h_reads))
for r in range(17):
    hc.append(f'<rect class="pop" style="--d:{h_each + 0.2 + 0.12 * r:.2f}s" x="{20 + r * 19}" y="200" width="15" height="30" rx="3" fill="{LW}"/>')
hc.append(txt(180, 252, "each pass reads all 100,001 cells", 13, MUT, cls="fade", d=h_each + 1.2))
hc.append(caption("Can one walk do better?", h_can, y=276))
figs["CountCost"] = "\n".join(hc)

# ====================== the key idea: follow the numbers ======================
KI = "Read each number as the next stop."
k_pat = at(KI, "This", 1, 2.8)
k_start = at(KI, "Start", 1, 7.0)
k_five = at(KI, "jump", 1, 9.0)
k_two = at(KI, "jump", 2, 11.0)
k_keep = at(KI, "Keep", 1, 12.5)
k_list = at(KI, "linked", 1, 15.0)
ROW_Y = 140
hop_from = TAIL + LOOP
hop_times = [k_five, k_two] + [k_keep + 0.42 * k for k in range(len(hop_from) - 2)]


def hop_arc(i, j, t):
    """An arrow from cell i to cell j: above the row going right, below it going left."""
    up = j > i
    y = ROW_Y if up else ROW_Y + 40
    sgn = -1 if up else 1
    x0, x1 = cx(i) + (6 if up else -6), cx(j) - (6 if up else -6)
    hgt = 14 + 9 * abs(j - i)
    mx, my = (x0 + x1) / 2, y + sgn * hgt * 2
    ang = math.atan2(y - my, x1 - mx)
    tip = (x1, y + sgn * 3)
    a1_ = (tip[0] - 9 * math.cos(ang - 0.45), tip[1] - 9 * math.sin(ang - 0.45))
    a2_ = (tip[0] - 9 * math.cos(ang + 0.45), tip[1] - 9 * math.sin(ang + 0.45))
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{x0:g} {y + sgn * 3} Q{mx:g} {my:g} {x1:g} {y + sgn * 3}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<path class="fade" style="--d:{t + 0.35:.2f}s" d="M{tip[0]:g} {tip[1]:g} L{a1_[0]:.1f} {a1_[1]:.1f} L{a2_[0]:.1f} {a2_[1]:.1f} z" fill="{LIME}"/>')


key = [g("pop", k_pat, panel(32, 8, 296, 30, LIME, 15) + txt(180, 28, "Fast and slow pointers, part 3", 14, G, weight="600")),
       row(ROW_Y, MAIN, cls="fade", d=0.3),
       positions(ROW_Y + 56, d=0.5, label=False, fill=LW),
       txt(16, 260, "small: position", 12, MUT, anchor="start", cls="fade", d=0.6),
       txt(344, 260, "big: number inside", 12, MUT, anchor="end", cls="fade", d=0.6)]
for i, t in zip(hop_from, hop_times):
    key.append(hop_arc(i, MAIN[i], t))
token_path = [(cx(i), 0) for i in hop_from + [MAIN[hop_from[-1]]]]
token = box_at(MAIN[hop_from[-1]], ROW_Y, cls="", color=LW)
key.append(g("fade", k_start, walk(token, token_path, hop_times)))
key.append(caption("Each number points to a position.", k_list, y=286))
figs["KeyIdea"] = "\n".join(key)

# ====================== straighten: the cells move apart into a loop ======================
ST_ = "Straighten the arrows and see a loop."
s_spread = at(ST_, "spread", 1, 1.0)
s_five = at(ST_, "five", 1, 3.0)
s_two = at(ST_, "two", 1, 3.8)
s_four = at(ST_, "four", 1, 4.8)
s_six = at(ST_, "six", 1, 5.4)
s_one = at(ST_, "one", 1, 6.0)
s_three = at(ST_, "three", 1, 6.6)
s_back = at(ST_, "back", 1, 7.4)
s_loops = at(ST_, "loops", 1, 11.0)
SXY = shift(XY, -6)
straight = []
t_move = s_spread + 0.2
for i in range(7):
    p = SXY[i]
    start = (cx(i), 46)
    straight.append(walk(node(p, i), [start, p], [t_move + 0.06 * i]))
straight.append(txt(180, 24, "the 7 cells, by position", 13, MUT, cls="fade", d=0.2))
arrow_t = {0: s_five, 5: s_two, 2: s_four, 4: s_six, 6: s_one, 1: s_three, 3: s_back}
for i, t in arrow_t.items():
    straight.append(arrow(SXY[i], SXY[MAIN[i]], LIME if i in LOOP else LW, 2.5, cls="fade", d=max(t, t_move + 0.9)))
straight.append(txt(SXY[0][0], SXY[0][1] + 38, "start", 13, MUT, cls="fade", d=s_five))
straight.append(txt(92, 112, "the way in", 14, LW, weight="600", cls="fade", d=s_loops - 0.4))
straight.append(txt(272, 60, "the loop", 14, LIME, weight="600", cls="fade", d=s_loops))
straight.append(caption("7 cells only: the walk must revisit.", s_loops + 0.2, y=270))
figs["Straighten"] = "\n".join(straight)

# ====================== the start of the loop is the repeat ======================
SR = "The start of the loop is the repeat."
a_two = at(SR, "arrows", 1, 1.0)
a_way = at(SR, "way", 1, 3.0)
a_loop = at(SR, "loop", 2, 4.0)
a_cell = at(SR, "cell", 1, 5.5)
a_cells = at(SR, "cells", 1, 7.5)
a_zero = at(SR, "Nothing", 1, 9.0)
dy_ = 30
QXY = shift(XY, dy_)
start_ = [row(20, MAIN, cls="fade", d=0.2, h=36), positions(72, d=0.3, label=False)]
start_.append(graph(QXY, color=MUT))
start_.append(arrow(QXY[2], QXY[4], CORAL, 4, cls="fade", d=a_way))
start_.append(arrow(QXY[3], QXY[4], CORAL, 4, cls="fade", d=a_loop))
start_.append(node(QXY[4], 4, LIME, G, cls="pop", d=a_two, stroke=LIME))
start_.append(box_at(2, 20, h=36, color=CORAL, d=a_cells))
start_.append(box_at(3, 20, h=36, color=CORAL, d=a_cells + 0.3))
start_.append(txt(180, 106, "cells 2 and 3 both hold 4", 14, CORAL, weight="600", cls="fade", d=a_cells + 0.4))
start_.append(g("fade", a_zero, f'<circle cx="{QXY[0][0]}" cy="{QXY[0][1]}" r="{R + 6}" fill="none" stroke="{LW}" stroke-width="2" stroke-dasharray="4 4"/>'
                + txt(16, 236, "no number is 0,", 13, LW, anchor="start")
                + txt(16, 254, "so nothing points here", 13, LW, anchor="start")))
start_.append(caption("The loop starts at the repeat: 4.", a_cells + 1.2, y=284))
figs["LoopStart"] = "\n".join(start_)

# ====================== walk one ======================
W1 = "Slow steps once, fast steps twice."
w_steps = [at(W1, "Step", k, 3.0 + 3.0 * (k - 1)) for k in (1, 2, 3, 4)]
w_not = at(W1, "But", 1, 15.0)
H = 0.45
slow_idx = [0] + [s for s, _ in FIRST]
fast_idx = [0]
for i in range(len(FIRST)):
    prev = fast_idx[-1]
    fast_idx += [MAIN[prev], MAIN[MAIN[prev]]]
assert fast_idx[2::2] == [f for _, f in FIRST]
fast_t = []
for t in w_steps:
    fast_t += [t, t + H]
w1 = [graph(XY), legend(), txt(XY[0][0], XY[0][1] + 40, "start", 13, MUT, cls="fade", d=0.3),
      g("fade", 0.3, walk(ring(XY[6], "slow"), [XY[i] for i in slow_idx], w_steps)),
      g("fade", 0.3, walk(ring(XY[6], "fast"), [XY[i] for i in fast_idx], fast_t)),
      txt(316, 22, "step", 13, MUT, anchor="end", cls="fade", d=0.3),
      swap_text(332, 22, ["0", "1", "2", "3", "4"], [0.3] + w_steps, code=True),
      node(XY[6], 6, LIME, G, cls="pop", d=w_steps[3] + 1.1, stroke=LIME),
      panel(30, 244, 300, 40, P, cls="fade", d=0.3),
      swap_text(180, 269, ["both on 0", "slow 5, fast 2", "slow 2, fast 6", "slow 4, fast 3", "both on 6: they met", "but the repeat is 4, not 6"],
                [0.4] + [t + 0.8 for t in w_steps[:3]] + [w_steps[3] + 1.1, w_not], final_fill=CORAL),
      node(XY[4], 4, P, LIME, cls="pop", d=w_not + 0.3, stroke=LIME)]
# the answer node is outlined after the walkers have left it
figs["WalkMeet"] = "\n".join(w1)

# ====================== why: the gap is a whole lap ======================
LAP = "The gap between them is a whole lap."
l_unroll = at(LAP, "Here", 1, 3.0)
l_slow = at(LAP, "Slow", 1, 4.0)
l_fast = at(LAP, "Fast", 1, 5.5)
l_extra = at(LAP, "Those", 1, 7.5)
l_so = at(LAP, "So", 1, 9.0)
l_together = at(LAP, "together", 1, 12.0)
l_meet = at(LAP, "meet", 1, 14.5)
seq = [0]
for _ in range(8):
    seq.append(MAIN[seq[-1]])
assert seq == [0, 5, 2, 4, 6, 1, 3, 4, 6]
BW, BS = 34, 38


def tx(k):
    return 11 + k * BS + BW / 2


TY = 120
lap = [txt(16, 22, "the walk from 0, unrolled", 13, MUT, anchor="start", cls="fade", d=0.2)]
for k, p in enumerate(seq):
    d = l_unroll + 0.12 * k
    fill = P if k < 3 else MID
    lap.append(g("pop", d, panel(tx(k) - BW / 2, TY, BW, 40, fill, 7) + txt(tx(k), TY + 26, str(p), 18, LW, weight="600", code=True)
                 + txt(tx(k), TY + 56, str(k), 12, MUT, code=True)))
lap.append(txt(16, TY + 74, "steps from 0", 12, MUT, anchor="start", cls="fade", d=l_unroll + 1.0))


def brace(a, b, y, label, color, d):
    x0, x1 = tx(a), tx(b)
    return g("fade", d, f'<path d="M{x0} {y + 8} V{y} H{x1} V{y + 8}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>'
             + txt((x0 + x1) / 2, y - 7, label, 13, color, weight="600"))


lap.append(brace(0, 4, 60, "slow: 4 steps", LW, l_slow))
lap.append(g("out", l_extra - 0.1, brace(0, 8, 96, "fast: 8 steps", LIME, l_fast)))
lap.append(brace(4, 8, 96, "4 extra steps = 1 lap", CORAL, l_extra + 0.3))
# two walkers, one lap apart, move together: from step 0 and step 4, three steps each
move_t = [l_together + 0.55 * k for k in range(3)]


def marker(k, color, label):
    return (f'<rect x="{tx(k) - BW / 2 - 2}" y="{TY - 3}" width="{BW + 4}" height="46" rx="9" fill="none" stroke="{color}" stroke-width="3"/>'
            + txt(tx(k), TY + 92, label, 13, color, weight="600"))


lap.append(g("fade", l_so, walk(marker(3, LW, "from 0"), [(tx(k), 0) for k in range(4)], move_t)))
lap.append(g("fade", l_so + 0.4, walk(marker(7, LIME, "from 6"), [(tx(k), 0) for k in range(4, 8)], move_t)))
t_hit = max(l_meet, move_t[-1] + 0.5)
for k in (3, 7):
    lap.append(g("pop", t_hit, panel(tx(k) - BW / 2, TY, BW, 40, LIME, 7) + txt(tx(k), TY + 26, "4", 18, G, weight="600", code=True)))
lap.append(caption("Both reach 4, the start of the loop.", t_hit + 0.3, y=274))
figs["WholeLap"] = "\n".join(lap)

# ====================== walk two ======================
W2 = "Walk again, one step each."
v_back = at(W2, "Send", 1, 0.8)
v_steps = [at(W2, "Step", k, 5.0 + 2.0 * (k - 3)) for k in (3, 4, 5)]
v_ret = at(W2, "Return", 1, 11.0)
sl2 = [0] + [a for a, _ in SECOND]
fa2 = [6] + [b for _, b in SECOND]
w2 = [graph(XY), legend(), txt(XY[0][0], XY[0][1] + 40, "start", 13, MUT, cls="fade", d=0.3),
      # slow jumps back from 6 to 0, then both step once at a time
      g("fade", 0.3, walk(ring(XY[4], "slow"), [XY[6]] + [XY[i] for i in sl2], [v_back + 0.3] + v_steps)),
      g("fade", 0.3, walk(ring(XY[4], "fast"), [XY[i] for i in fa2], v_steps)),
      txt(316, 22, "step", 13, MUT, anchor="end", cls="fade", d=0.3),
      swap_text(332, 22, ["0", "1", "2", "3"], [0.3] + v_steps, code=True),
      node(XY[4], 4, LIME, G, cls="pop", d=v_steps[2] + 0.6, stroke=LIME),
      panel(30, 244, 300, 40, P, cls="fade", d=0.3),
      swap_text(180, 269, ["both on 6", "slow 0, fast 6", "slow 5, fast 1", "slow 2, fast 3", "both on 4", "return 4 ✓"],
                [0.3, v_back + 0.7] + [t + 0.4 for t in v_steps] + [v_ret], final_fill=LIME)]
figs["WalkStart"] = "\n".join(w2)

# ====================== edge case: more copies ======================
MC = "More copies change nothing."
m_three = at(MC, "three", 1, 1.5)
m_self = at(MC, "points", 1, 3.5)
m_walk = at(MC, "Walk", 1, 5.0)
m_four = at(MC, "four", 2, 6.0)
m_two = at(MC, "two", 1, 7.0)
m_back = at(MC, "back", 1, 8.0)
m_start = at(MC, "starts", 1, 9.5)
m_never = at(MC, "never", 1, 13.0)
assert path_from_zero(COPIES) == ([0], [4, 2])
CXY = {0: (48, 160), 4: (142, 160), 2: (248, 160), 1: (48, 232), 3: (142, 232)}
many = [row(14, COPIES, cls="fade", d=0.2, h=36), positions(66, n=5, d=0.3, label=False)]
for k, i in enumerate((0, 2, 3)):
    many.append(box_at(i, 14, n=5, h=36, color=CORAL, d=m_three + 0.2 * k))
# arrows: 4 and 2 point at each other, so curve them
many.append(arrow(CXY[0], CXY[4], LW))
many.append(f'<path d="M{CXY[4][0] + 14} 147 Q195 118 {CXY[2][0] - 18} 144" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
            f'<path d="M{CXY[2][0] - 14} 148 l-11 -2 l6 -8 z" fill="{LIME}"/>')
many.append(f'<path d="M{CXY[2][0] - 14} 173 Q195 202 {CXY[4][0] + 18} 176" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
            f'<path d="M{CXY[4][0] + 14} 172 l11 2 l-6 8 z" fill="{LIME}"/>')
many.append(arrow(CXY[3], CXY[4], MID))
sx_, sy_ = CXY[1]
many.append(f'<path d="M{sx_ + 15} {sy_ - 8} C{sx_ + 52} {sy_ - 24} {sx_ + 52} {sy_ + 26} {sx_ + 18} {sy_ + 10}" fill="none" stroke="{MID}" stroke-width="2.5"/>'
            f'<path d="M{sx_ + 15} {sy_ + 8} l11 -1 l-5 9 z" fill="{MID}"/>')
for i in (0, 4, 2):
    many.append(node(CXY[i], i))
for i in (1, 3):
    many.append(node(CXY[i], i, G, MUT))
many.append(txt(CXY[0][0], CXY[0][1] - 26, "start", 13, MUT, cls="fade", d=0.3))
many.append(g("fade", m_self, txt(186, 228, "cells 1 and 3", 13, MUT, anchor="start") + txt(186, 246, "are never reached", 13, MUT, anchor="start")))
many.append(g("fade", m_walk - 0.3, walk(ring(CXY[4], "slow"), [CXY[0], CXY[4], CXY[2], CXY[4]], [m_four, m_two, m_back + 0.2])))
many.append(node(CXY[4], 4, LIME, G, cls="pop", d=m_start + 0.2, stroke=LIME))
many.append(caption("The loop starts at 4: answer 4.", m_start + 0.5, y=280))
figs["MoreCopies"] = "\n".join(many)

# ====================== the code (must match solution.py) ======================
CD = "Two loops, no extra memory."
c_start = at(CD, "Start", 1, 2.0)
c_move = at(CD, "Move", 1, 4.5)
c_then = at(CD, "Then", 2, 8.0)
c_both = at(CD, "Move", 2, 10.0)
c_ret = at(CD, "Return", 1, 12.5)
code = [
    (0, [("def ", K), ("find_duplicate(nums):", W)]),
    (1, [("slow = fast = 0", W)]),
    (1, [("while ", K), ("True", W), (":", W)]),
    (2, [("slow = nums[slow]", W)]),
    (2, [("fast = nums[nums[fast]]", W)]),
    (2, [("if ", K), ("slow == fast:", W)]),
    (3, [("break", K)]),
    (1, [("slow = 0", W)]),
    (1, [("while ", K), ("slow != fast:", W)]),
    (2, [("slow = nums[slow]", W)]),
    (2, [("fast = nums[fast]", W)]),
    (1, [("return ", K), ("slow", W)]),
]
CY0, LH = 10, 21


def bar(i, j, t_in, t_out=None):
    y = CY0 + 44 + i * LH - 15
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * LH - 1}" rx="4" fill="{MID}"/>'
    return g("out", t_out, el) if t_out is not None else el


bars = [bar(1, 1, c_start, c_move - 0.05), bar(2, 6, c_move, c_then - 0.05), bar(7, 7, c_then, c_both - 0.05),
        bar(8, 10, c_both, c_ret - 0.05), bar(11, 11, c_ret)]
figs["Code"] = code_window(code, y0=CY0, under=bars, lh=LH)

# ====================== the cost ======================
CS = "Two variables and a few passes."
s_meet = at(CS, "meets", 1, 1.5)
s_second = at(CS, "second", 1, 3.5)
s_under = at(CS, "most", 1, 6.0)
s_halv = at(CS, "Halving", 1, 9.0)
s_pairs = at(CS, "pairs", 1, 11.5)
N = 100_000
W_MAX = 320
full = [txt(16, 22, "work for 100,001 cells", 14, LW, anchor="start", weight="600", cls="fade", d=0.2)]
full.append(txt(16, 46, "loop one: at most 100,000 steps", 13, LW, anchor="start", cls="fade", d=s_meet))
full.append(txt(16, 66, "loop two: no more steps than loop one", 13, LW, anchor="start", cls="fade", d=s_second))


def bar_row(y, label, value_text, w, color, t):
    return (txt(16, y, label, 13, MUT, anchor="start", cls="fade", d=t)
            + txt(344, y, value_text, 13, color, anchor="end", weight="600", cls="fade", d=t + 0.3)
            + f'<rect class="grow" style="--d:{t:.2f}s" x="16" y="{y + 7}" width="{w:.1f}" height="12" rx="{min(4, w / 2):.1f}" fill="{color}"/>')


full.append(bar_row(92, "two walkers", "at most 0.5 million reads", max(1.5, W_MAX * 500_000 / 5_000_050_000), LIME, s_under))
full.append(bar_row(128, "halving", "1.7 million reads", max(1.5, W_MAX * 1_700_017 / 5_000_050_000), LW, s_halv))
full.append(bar_row(164, "every pair", "5 billion pairs", W_MAX, CORAL, s_pairs))
full.append(g("up", s_halv + 0.6, panel(8, 194, 344, 68, P)))
full.append(txt(20, 216, "halving", 13, LW, anchor="start", cls="fade", d=s_halv + 0.9))
full.append(f'<rect class="grow" style="--d:{s_halv + 0.9:.2f}s" x="112" y="206" width="228" height="12" rx="4" fill="{LW}"/>')
full.append(txt(20, 246, "two walkers", 13, LIME, anchor="start", cls="fade", d=s_halv + 1.2))
full.append(f'<rect class="grow" style="--d:{s_halv + 1.2:.2f}s" x="112" y="236" width="{228 * 500_000 / 1_700_017:.1f}" height="12" rx="4" fill="{LIME}"/>')
full.append(txt(340, 246, "zoomed in", 12, MUT, anchor="end", cls="fade", d=s_halv + 1.2))
full.append(caption("Extra memory: just slow and fast.", s_pairs + 0.8, y=284))
figs["Cost"] = "\n".join(full)

# ====================== watch out ======================
WO = "Meeting is only halfway."
o_do = at(WO, "Do", 1, 1.0)
o_here = at(WO, "Here", 1, 3.5)
o_move = at(WO, "move", 1, 6.5)
o_zero = at(WO, "Both", 1, 8.5)
o_ret = at(WO, "returns", 1, 11.0)
bad1 = [panel(8, 10, 344, 128, P), txt(20, 34, "stopping at the first meeting", 14, LW, anchor="start", weight="600")]
bad1.append(txt(20, 58, "return slow  (right after loop one)", 13, MUT, anchor="start", code=True))
w1x = [g("up", o_do, "".join(bad1))]
w1x.append(g("pop", o_here, panel(40, 76, 110, 46, CORAL, 10) + txt(95, 107, "✗ 6", 22, INK, weight="600", code=True)))
w1x.append(g("pop", o_here + 0.8, panel(210, 76, 110, 46, LIME, 10) + txt(265, 107, "✓ 4", 22, G, weight="600", code=True)))
w1x.append(txt(180, 105, "but", 13, MUT, cls="fade", d=o_here + 0.6))
bad2 = [panel(8, 150, 344, 134, P), txt(20, 174, "checking before moving", 14, LW, anchor="start", weight="600")]
w1x.append(g("up", o_move - 0.3, "".join(bad2)))
w1x.append(txt(20, 202, "slow = fast = 0", 13, LW, anchor="start", cls="fade", d=o_zero, code=True))
w1x.append(txt(20, 224, "while slow != fast:", 13, CORAL, anchor="start", cls="fade", d=o_zero + 0.3, code=True))
w1x.append(txt(340, 224, "never runs", 13, CORAL, anchor="end", weight="600", cls="fade", d=o_zero + 0.9))
w1x.append(g("pop", o_ret, txt(180, 264, "✗ returns 0", 22, CORAL, weight="600", code=True)))
figs["WatchOut"] = "\n".join(w1x)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
