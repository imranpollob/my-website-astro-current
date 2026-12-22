"""Generate the lc-happy-number short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-happy-number/figures.py src/components/shorts/figures/lc-happy-number
Walk timings come from the narration's word timings (public/shorts/lc-happy-number/audio/manifest.json).
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import chain, square_sum, trace  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW
NR, RS, RF = 18, 22, 26  # node radius, slow ring, fast ring

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-happy-number", "audio", "manifest.json")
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
    if default is None:
        raise KeyError((title, word, n))
    if MAN:
        print("WARNING: default used for", title, word, n, file=sys.stderr)
    return default


# ---------- helpers (from the two-pointers and linked-list-cycle templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, cls="", d=None):
    a = f' class="{cls}"' if cls else ""
    a += f' style="--d:{d:.2f}s"' if d is not None else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(text, d, y=284, color=LIME):
    return txt(180, y, text, 15, color, weight="600", cls="fade", d=d)


def grp(cls, d, inner):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", code=False):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    c = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = grp("out", times[k + 1] - 0.3, el)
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


def arrow(p, q, color=MUT, w=2, r=NR, cls="", d=None):
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    sx, sy = x0 + ux * (r + 2), y0 + uy * (r + 2)
    tx, ty = x1 - ux * (r + 2), y1 - uy * (r + 2)
    bx, by = tx - ux * 8, ty - uy * 8
    lx, ly, rx_, ry = bx - uy * 5, by + ux * 5, bx + uy * 5, by - ux * 5
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><path d="M{sx:.1f} {sy:.1f} L{bx:.1f} {by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{tx:.1f} {ty:.1f} L{lx:.1f} {ly:.1f} L{rx_:.1f} {ry:.1f} z" fill="{color}"/></g>')


def node(x, y, label, fill=P, ink=LW, cls="", d=None, r=NR, stroke=MID, fs=14):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{label}</text></g>')


def selfloop(x, y, color=LIME, r=NR, cls="", d=None):
    """An arrow that leaves the top of a node and comes back to it."""
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><path d="M{x - 9:g} {y - r - 1:g} C{x - 30:g} {y - r - 34:g} {x + 30:g} {y - r - 34:g} {x + 10:g} {y - r - 6:g}" '
            f'fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<path d="M{x + 8:g} {y - r:g} l-4 -10 l11 2 z" fill="{color}"/></g>')


def ring(x, y, kind):
    r, c = (RS, LW) if kind == "slow" else (RF, LIME)
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{c}" stroke-width="3"/>'


def legend(x=16, y=20, d=0.2, stacked=False):
    x2, y2 = (x, y + 22) if stacked else (x + 74, y)
    return grp("fade", d,
               f'<circle cx="{x + 7}" cy="{y - 4}" r="6" fill="none" stroke="{LW}" stroke-width="3"/>'
               f'<text x="{x + 20}" y="{y}" font-size="13" font-weight="600" fill="{LW}">slow</text>'
               f'<circle cx="{x2 + 7}" cy="{y2 - 4}" r="7" fill="none" stroke="{LIME}" stroke-width="3"/>'
               f'<text x="{x2 + 20}" y="{y2}" font-size="13" font-weight="600" fill="{LIME}">fast</text>')


def box(x, y, w, h, fill=P, rx=12, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


# ---------- the chains, all from the tested code ----------
HAPPY = chain(23)[0]          # 23 13 10 1
SEVEN = chain(7)[0]           # 7 49 97 130 10 1
FIVE = chain(5)[0]            # 5 25 29 85 | 89 145 42 20 4 16 37 58
TAIL, LOOP = FIVE[:4], FIVE[4:]
assert HAPPY == [23, 13, 10, 1] and len(LOOP) == 8 and chain(5)[1] == LOOP[0] == 89

CX, CY, R = 236, 178, 86
RHO = [(28, 40), (80, 40), (132, 40), (184, 54)]
RHO += [(CX + R * math.cos(math.radians(-90 + 45 * k)), CY + R * math.sin(math.radians(-90 + 45 * k))) for k in range(8)]


def rho_xy(i):
    """Position of the i-th number of the chain from five, following the loop past the end."""
    return RHO[i] if i < 4 else RHO[4 + (i - 4) % 8]


def rho_value(i):
    return FIVE[i] if i < 4 else LOOP[(i - 4) % 8]


def rho(times=None):
    """The whole chain from five. times[i] is when number i appears; the last arrow closes the loop."""
    out = []
    for i in range(12):
        t = times[i] if times else None
        cls = "pop" if times else ""
        if i:
            out.append(arrow(RHO[i - 1], RHO[i], cls="fade" if times else "", d=t))
        out.append(node(*RHO[i], str(FIVE[i]), cls=cls, d=t))
    out.append(arrow(RHO[11], RHO[4], color=CORAL, w=2.5, cls="fade" if times else "", d=times[12] if times else None))
    return "\n".join(out)


def row_chain(vals, xs, y, last_loop=True, r=NR, color=LIME):
    out = []
    for i, (v, x) in enumerate(zip(vals, xs)):
        if i:
            out.append(arrow((xs[i - 1], y), (x, y), r=r))
        out.append(node(x, y, str(v), r=r))
    if last_loop:
        out.append(selfloop(xs[-1], y, color=color, r=r))
    return "\n".join(out)


figs = {}

# ---------- Cover: two inputs and their answers ----------
XS4 = [40, 126, 212, 298]
cov = [
    txt(16, 30, "n = 23", 15, LW, anchor="start", weight="600", cls="fade", d=0.2),
    grp("up", 0.3, row_chain(HAPPY, XS4, 82, r=22)),
    f'<g class="pop" style="--d:1.10s"><rect x="112" y="120" width="136" height="34" rx="17" fill="{LIME}"/>'
    f'<text x="180" y="143" text-anchor="middle" class="code" font-size="17" font-weight="600" fill="{G}">true ✓</text></g>',
    txt(16, 184, "n = 5", 15, LW, anchor="start", weight="600", cls="fade", d=1.3),
]
# the start of the chain from five, then its loop of eight as a ring
low = []
xs5 = [30, 88, 146, 204]
for i, v in enumerate(TAIL):
    if i:
        low.append(arrow((xs5[i - 1], 216), (xs5[i], 216), r=20))
    low.append(node(xs5[i], 216, str(v), r=20))
low.append(arrow((204, 216), (260, 216), r=18))
low.append(f'<circle cx="296" cy="216" r="36" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
           f'<path d="M304 180 l-11 -6 v12 z" fill="{CORAL}"/>')
for k in range(1, 8):
    a = math.radians(180 + 45 * k)
    low.append(f'<circle cx="{296 + 36 * math.cos(a):.1f}" cy="{216 + 36 * math.sin(a):.1f}" r="6" fill="{P}" stroke="{CORAL}" stroke-width="2"/>')
low.append(node(260, 216, str(LOOP[0]), r=17, stroke=CORAL))
cov.append(grp("up", 1.4, "\n".join(low)))
cov.append(f'<g class="pop" style="--d:2.20s"><rect x="112" y="254" width="136" height="34" rx="17" fill="{CORAL}"/>'
           f'<text x="180" y="277" text-anchor="middle" class="code" font-size="17" font-weight="600" fill="{INK}">false ✗</text></g>')
cov.append(txt(340, 278, "never 1", 13, CORAL, anchor="end", weight="600", cls="fade", d=2.0))
figs["Cover"] = "\n".join(cov)

# ---------- The problem: twenty three, digit by digit ----------
T = "Square the digits, add, and repeat."
p_start = at(T, "Start", 1, 9.0)
p_res = [at(T, "thirteen", 1, 11.0), at(T, "ten", 1, 12.0), at(T, "one", 2, 13.0)]
p_happy = at(T, "happy", 2, 15.0)
prob = [txt(180, 26, "square each digit, then add", 15, LW, weight="600", cls="fade", d=at(T, "Square", 2, 1.5))]
exprs = [(23, "2² + 3²", "4 + 9", 13), (13, "1² + 3²", "1 + 9", 10), (10, "1² + 0²", "1 + 0", 1)]
for k, (a, sq, ad, b) in enumerate(exprs):
    assert square_sum(a) == b == sum(int(c) for c in ad.split(" + "))
    y = 44 + 62 * k
    d0 = p_start if k == 0 else p_res[k - 1] + 0.15
    d1 = p_res[k]
    prob.append(grp("up", d0, box(8, y, 344, 52) + node(38, y + 26, str(a), fill=MID, r=20, fs=16)
                    + f'<text x="112" y="{y + 32}" text-anchor="middle" class="code" font-size="16" fill="{LW}">{sq}</text>'))
    prob.append(txt(208, y + 32, "= " + ad, 14, MUT, cls="fade", d=max(d0 + 0.2, d1 - 0.5)))
    prob.append(txt(274, y + 32, "=", 16, MUT, cls="fade", d=d1 - 0.1))
    prob.append(node(316, y + 26, str(b), fill=LIME, ink=G, stroke=LIME, cls="pop", d=d1, r=20, fs=16))
prob.append(f'<g class="pop" style="--d:{p_happy:.2f}s"><rect x="70" y="244" width="220" height="40" rx="20" fill="{LIME}"/>'
            f'<text x="180" y="270" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">reached 1: happy ✓</text></g>')
figs["TheProblem"] = "\n".join(prob)

# ---------- The problem: five loops ----------
F = "Some numbers never get to one."
f_five = at(F, "five", 1, 2.8)
f_25 = at(F, "Twenty", 1, 3.8)
f_29 = at(F, "nine", 1, 5.2)
f_85 = at(F, "eighty", 1, 5.8)
f_89 = at(F, "eighty", 2, 6.8)
f_keep = at(F, "Keep", 1, 8.0)
f_58 = at(F, "fifty", 1, 9.5)
f_again = at(F, "again", 1, 11.0)
f_round = at(F, "round", 1, 13.5)
f_false = at(F, "false", 1, 15.5)
ft = [f_five, f_25, f_29, f_85, f_89]
step = max(0.15, (f_58 - f_keep) / 6)
ft += [f_keep + step * k for k in range(6)] + [f_58 + 0.2]
ft += [f_again]
five_fig = [rho(ft)]
five_fig.append(node(*RHO[4], "89", fill=CORAL, ink=INK, stroke=CORAL, cls="pop", d=f_again + 0.3))
five_fig.append(txt(16, 110, "start: 5", 15, LW, anchor="start", weight="600", cls="fade", d=f_five))
five_fig.append(txt(CX, 174, "round and", 14, CORAL, weight="600", cls="fade", d=f_round))
five_fig.append(txt(CX, 193, "round", 14, CORAL, weight="600", cls="fade", d=f_round))
five_fig.append(f'<g class="pop" style="--d:{f_false:.2f}s">{box(16, 232, 104, 44, CORAL, 22)}'
                f'<text x="68" y="260" text-anchor="middle" class="code" font-size="17" font-weight="600" fill="{INK}">false ✗</text></g>')
figs["NeverOne"] = "\n".join(five_fig)

# ---------- The rules: any start shrinks at once ----------
RT = "Big numbers shrink at once."
r_billion = at(RT, "billion", 1, 4.0)
r_ten = at(RT, "ten", 1, 5.5)
r_730 = at(RT, "seven", 1, 8.0)
r_three = at(RT, "three", 1, 11.0)
r_243 = at(RT, "two", 2, 13.0)
r_small = at(RT, "small", 1, 15.0)
assert square_sum(1_999_999_999) == 730 and square_sum(999) == 243
LINE_X, LINE_W = 16, 328
x243 = LINE_X + LINE_W * 243 / 730
figs["TheRules"] = "\n".join([
    txt(180, 24, "n up to 2,147,483,647", 15, LW, weight="600", cls="fade", d=r_billion - 0.4),
    grp("up", r_ten - 0.2, box(8, 38, 344, 66)
        + f'<text x="100" y="66" text-anchor="middle" class="code" font-size="16" fill="{LW}">1,999,999,999</text>'
        + txt(100, 88, "largest digit sum in range")),
    grp("fade", r_730 - 0.3, arrow((176, 71), (318, 71), r=18)
        + txt(248, 62, "1 + 9 × 81", 13, MUT)),
    node(318, 71, "730", fill=LW, ink=G, stroke=LW, cls="pop", d=r_730, r=24, fs=16),
    grp("up", r_three - 0.2, box(8, 114, 344, 62)
        + f'<text x="100" y="142" text-anchor="middle" class="code" font-size="16" fill="{LW}">999</text>'
        + txt(100, 163, "largest of three digits")),
    grp("fade", r_243 - 0.3, arrow((176, 145), (318, 145), r=18) + txt(248, 136, "3 × 81", 13, MUT)),
    node(318, 145, "243", fill=LIME, ink=G, stroke=LIME, cls="pop", d=r_243, r=24, fs=16),
    grp("fade", r_243 + 0.5, box(LINE_X, 214, LINE_W, 14, MID, 7)),
    f'<rect class="grow" style="--d:{r_243 + 0.8:.2f}s" x="{LINE_X}" y="214" width="{x243 - LINE_X:.1f}" height="14" rx="7" fill="{LIME}"/>',
    txt(LINE_X, 248, "1", 13, MUT, anchor="start", cls="fade", d=r_243 + 0.6),
    txt(x243, 248, "243", 13, LIME, weight="600", cls="fade", d=r_243 + 1.0),
    txt(LINE_X + LINE_W, 248, "730", 13, LW, anchor="end", weight="600", cls="fade", d=r_243 + 0.6),
    caption("After one step, at most 730.", r_small, y=280),
])

# ---------- Think first: when do you stop? ----------
S = "How long should you keep going?"
s_23 = at(S, "For", 1, 3.5)
s_5 = at(S, "For", 2, 6.0)
s_never = at(S, "never", 1, 7.5)
s_forever = at(S, "forever", 1, 10.0)
s_stop = at(S, "stop", 1, 12.0)
after = []
n = 5
for k in range(1, 1001):
    n = square_sum(n)
    if k in (1, 10, 100, 1000):
        after.append(n)
assert after == [25, 37, 89, 4]
cnt_t = [s_5, s_5 + 0.9, s_never + 0.3, s_forever]
think = [
    grp("up", 0.4, box(8, 10, 344, 92)),
    txt(20, 32, "start at 23", 13, MUT, anchor="start", cls="fade", d=0.5),
]
for i, x in enumerate(XS4):
    t = s_23 + 0.45 * i
    if i:
        think.append(arrow((XS4[i - 1], 66), (x, 66), r=19, cls="fade", d=t - 0.15))
    think.append(node(x, 66, str(HAPPY[i]), r=19, cls="pop", d=t, fill=LIME if i == 3 else MID, ink=G if i == 3 else LW))
think += [
    txt(340, 32, "3 steps ✓", 13, LIME, anchor="end", weight="600", cls="fade", d=s_23 + 1.6),
    grp("up", s_5 - 0.3, box(8, 112, 344, 124)),
    txt(20, 134, "start at 5", 13, MUT, anchor="start", cls="fade", d=s_5 - 0.2),
    txt(96, 166, "steps taken", 13, MUT, cls="fade", d=s_5),
    swap_text(96, 206, ["1", "10", "100", "1,000"], cnt_t, fs=30, code=True),
    txt(264, 166, "number now", 13, MUT, cls="fade", d=s_5),
    swap_text(264, 206, [str(v) for v in after], cnt_t, fs=30, fill=CORAL, code=True),
    txt(180, 226, "still not 1", 13, CORAL, weight="600", cls="fade", d=s_forever + 0.3),
    f'<g class="pop" style="--d:{s_stop:.2f}s">{box(40, 248, 280, 40, LW, 20)}'
    f'<text x="180" y="274" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">when can you say no?</text></g>',
]
figs["ThinkFirst"] = "\n".join(think)

# ---------- The obvious way: a set of seen numbers ----------
O = "Remember every number you see."
o_look = at(O, "look", 1, 4.0)
o_five = at(O, "five", 1, 7.0)
o_89 = at(O, "Eighty", 1, 10.5)
o_there = at(O, "there", 1, 13.0)
o_false = at(O, "false", 1, 15.0)
dt = max(0.2, (o_89 - o_five - 0.2) / 12)
tn = [o_five + dt * k for k in range(12)]


def chip_xy(k):
    row, col = divmod(k, 4)
    return 20 + col * 82, 118 + row * 40


def chip(k, fill, ink):
    x, y = chip_xy(k)
    return (box(x, y, 74, 32, fill, 8)
            + f'<text x="{x + 37}" y="{y + 22}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{ink}">{FIVE[k]}</text>')


seen = [
    txt(20, 30, "current number", 13, MUT, anchor="start", cls="fade", d=0.3),
    box(150, 10, 90, 34, P, 10, MID),
    swap_text(195, 33, [str(v) for v in FIVE] + ["89"], tn + [o_89 + 0.1], fs=18, final_fill=CORAL, code=True),
    txt(250, 32, "new? add it", 13, MUT, anchor="start", cls="fade", d=o_look),
    grp("up", 0.4, box(8, 80, 344, 166, P, 12, MID)),
    txt(20, 102, "the set", 13, MUT, anchor="start", cls="fade", d=0.5),
]
for k in range(12):
    seen.append(grp("pop", tn[k] + 0.1, chip(k, MID, LW)))
seen.append(grp("pop", o_there, chip(4, CORAL, INK)))
seen.append(txt(340, 102, "89 is already here", 13, CORAL, anchor="end", weight="600", cls="fade", d=o_there + 0.2))
seen.append(caption("Seen before, so the answer is false.", o_false, y=278, color=CORAL))
figs["SeenSet"] = "\n".join(seen)

# ---------- The cost of the set ----------
C1 = "It works, but every number is kept."
c_12 = at(C1, "twelve", 1, 3.0)
c_one = at(C1, "one", 2, 6.0)
c_20 = at(C1, "twenty", 1, 9.0)
c_yes = at(C1, "yes", 1, 12.0)
c_can = at(C1, "Can", 1, 13.5)


def mini(k, x, y, fill, ink):
    return (box(x, y, 50, 28, fill, 7)
            + f'<text x="{x + 25}" y="{y + 19}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{FIVE[k]}</text>')


cost1 = [txt(16, 26, "kept in the set for n = 5", 13, MUT, anchor="start", cls="fade", d=0.3)]
for k in range(12):
    row, col = divmod(k, 6)
    x, y = 16 + col * 56, 36 + row * 36
    cost1.append(grp("pop", 0.6 + 0.1 * k, mini(k, x, y, MID, LW)))
    if k == 4:
        cost1.append(grp("pop", c_one, mini(k, x, y, LIME, G)))
cost1.append(txt(16, 128, "only 89 was ever matched", 13, LIME, anchor="start", weight="600", cls="fade", d=c_one + 0.3))
cost1 += [
    txt(16, 162, "numbers kept", 13, MUT, anchor="start", cls="fade", d=c_12),
    grp("fade", c_12, box(16, 172, 328, 20, P, 6)),
    f'<rect class="grow" style="--d:{c_12 + 0.1:.2f}s" x="16" y="172" width="{328 * 12 / 20:.1f}" height="20" rx="6" fill="{CORAL}"/>',
    txt(16 + 328 * 12 / 20 + 8, 187, "12", 13, CORAL, anchor="start", weight="600", cls="fade", d=c_12 + 0.7),
    txt(344, 210, "never above 20", 13, LW, anchor="end", weight="600", cls="fade", d=c_20),
    grp("pop", c_yes, box(16, 224, 328, 26, P, 13) + txt(180, 242, "the answer: just yes or no", 13, LW, weight="600")),
    caption("Can you remember almost nothing?", c_can, y=280),
]
figs["SetCost"] = "\n".join(cost1)

# ---------- The key idea: the chain is a linked list you never build ----------
KI = "The numbers are a linked list."
k_points = at(KI, "points", 1, 2.5)
k_build = at(KI, "build", 1, 5.5)
k_so = at(KI, "So", 1, 6.5)
k_slow = at(KI, "Slow", 2, 10.0)
k_fast = at(KI, "Fast", 2, 12.0)
ky = 112
key = []
for i, x in enumerate(XS4):
    if i:
        key.append(arrow((XS4[i - 1], ky), (x, ky), r=20, cls="draw" if False else "fade", d=k_points + 0.35 * i - 0.15))
    key.append(node(x, ky, str(FIVE[i]), r=20, cls="pop", d=k_points + 0.35 * i))
key += [
    txt(180, 66, "next = sum of the squared digits", 14, LW, weight="600", cls="fade", d=k_points),
    txt(180, 162, "nothing is built: just compute the next one", 13, MUT, cls="fade", d=k_build),
    f'<g class="pop" style="--d:{k_so + 0.6:.2f}s">{box(40, 10, 280, 34, LIME, 17)}'
    f'<text x="180" y="32" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 3</text></g>',
    grp("fade", k_slow - 0.2, walk(ring(XS4[1], ky, "slow"), [(XS4[0], ky), (XS4[1], ky)], [k_slow + 0.3])),
    grp("fade", k_fast - 0.2, walk(ring(XS4[2], ky, "fast"), [(XS4[0], ky), (XS4[1], ky), (XS4[2], ky)], [k_fast + 0.2, k_fast + 0.65])),
    grp("up", k_slow - 0.1, box(8, 182, 168, 92) + ring(92, 214, "slow")
        + txt(92, 219, "slow", 13, LW, weight="600") + txt(92, 258, "1 step each turn", 13, MUT)),
    grp("up", k_fast - 0.1, box(184, 182, 168, 92) + ring(268, 214, "fast")
        + txt(268, 219, "fast", 13, LIME, weight="600") + txt(268, 258, "2 steps each turn", 13, MUT)),
]
figs["KeyIdea"] = "\n".join(key)

# ---------- Why it works: every chain ends in a loop ----------
WY = "Even one points back to itself."
y_rep = at(WY, "repeat", 1, 3.0)
y_loop = at(WY, "loop", 1, 5.0)
y_sq = at(WY, "squared", 1, 6.5)
y_meet = at(WY, "meet", 1, 10.0)
y_on = at(WY, "meet", 2, 12.0)
y_not = at(WY, "not", 1, 14.0)
why = [
    txt(16, 22, "a happy chain", 13, MUT, anchor="start", cls="fade", d=0.3),
    grp("up", 0.5, row_chain(HAPPY, XS4, 80, last_loop=False, r=19)),
    selfloop(298, 80, r=19, cls="pop", d=y_sq),
    txt(298, 22, "1² = 1", 13, LIME, weight="600", cls="fade", d=y_sq + 0.2),
    grp("pop", y_on, box(8, 108, 180, 28, LIME, 14) + txt(98, 127, "meet on 1: true ✓", 13, G, weight="600")),
    txt(16, 162, "every other chain", 13, MUT, anchor="start", cls="fade", d=y_loop - 0.3),
]
LC = [(250 + 92 * math.cos(math.radians(-90 + 45 * k)), 224 + 52 * math.sin(math.radians(-90 + 45 * k))) for k in range(8)]
for k in range(8):
    why.append(arrow(LC[k - 1], LC[k], color=CORAL, r=15, cls="fade", d=y_loop + 0.08 * k))
for k in range(8):
    why.append(node(*LC[k], str(LOOP[k]), r=15, fs=13, cls="pop", d=y_loop + 0.08 * k))
why.append(grp("pop", y_not, box(8, 210, 126, 48, CORAL, 14)
               + txt(71, 230, "meet in here:", 13, INK, weight="600") + txt(71, 249, "false ✗", 13, INK, weight="600")))
figs["WhyItWorks"] = "\n".join(why)

# ---------- The walk: seven ----------
W7 = "Fast waits on one for slow."
w_steps = [at(W7, "Step", k, 1.5 + 2.8 * k) for k in (1, 2, 3, 4, 5)]
w_meet = at(W7, "meet", 1, 18.0)
ev = trace(7)
assert ev == [(49, 97), (97, 10), (130, 1), (10, 1), (1, 1)]
X6 = [30, 88, 146, 204, 262, 320]
SY = 112
spos = [(x, SY) for x in X6]
# each pointer hops when its name is spoken (the title says both once, so step k is occurrence k + 1)
slow_t = [at(W7, "slow", k + 2, t + 0.45) + 0.2 for k, t in enumerate(w_steps)]
fast_w = [at(W7, "fast", k + 2, t + 1.0) + 0.1 for k, t in enumerate(w_steps[:4])] + [w_steps[4] + 1.0]
fast_i = [0]
fast_t = []
for t in fast_w:
    for h in (t, t + 0.35):
        fast_i.append(min(5, fast_i[-1] + 1))
        fast_t.append(h)
assert [SEVEN[i] for i in fast_i[2::2]] == [f for _, f in ev]
assert [SEVEN[i] for i in range(1, 6)] == [s for s, _ in ev]
seven = [
    legend(),
    txt(318, 20, "step", 13, MUT, anchor="end", cls="fade", d=0.3),
    swap_text(334, 20, ["0", "1", "2", "3", "4", "5"], [0.3] + w_steps, fs=15, code=True),
    row_chain(SEVEN, X6, SY, r=19),
    grp("fade", 0.4, walk(ring(*spos[5], "slow"), spos, slow_t)),
    grp("fade", 0.4, walk(ring(*spos[5], "fast"), [spos[i] for i in fast_i], fast_t)),
    node(X6[5], SY, "1", fill=LIME, ink=G, stroke=LIME, cls="pop", d=w_meet, r=19),
    grp("fade", 0.3, box(8, 160, 344, 82)),
    txt(20, 190, "slow", 13, LW, anchor="start", weight="600", cls="fade", d=0.3),
    txt(20, 224, "fast", 13, LIME, anchor="start", weight="600", cls="fade", d=0.3),
]
for c, (s, f) in enumerate([(7, 7)] + ev):
    x = 82 + 50 * c
    ds = 0.4 if c == 0 else slow_t[c - 1] + 0.1
    df = 0.4 if c == 0 else (fast_t[2 * c - 1] + 0.1)
    seven.append(txt(x, 190, str(s), 15, LW, weight="600", cls="pop", d=ds))
    seven.append(txt(x, 224, str(f), 15, LIME, weight="600", cls="pop", d=df))
seven.append(f'<rect class="fade" style="--d:{w_meet:.2f}s" x="310" y="168" width="44" height="66" rx="8" fill="none" stroke="{LIME}" stroke-width="2"/>')
seven.append(caption("Both on 1: seven is happy ✓", w_meet + 0.4, y=276))
figs["WalkSeven"] = "\n".join(seven)

# ---------- The walk: five ----------
W5 = "Five meets on four, not one."
v_both = at(W5, "Both", 1, 1.5)
v_after = at(W5, "After", 1, 4.5)
v_here = at(W5, "From", 1, 7.5)
v_eight = at(W5, "eight", 1, 10.5)
v_four = at(W5, "four", 3, 12.0)
v_false = at(W5, "false", 1, 14.0)
v_same = at(W5, "Every", 1, 15.5)
ev5 = trace(5)
assert [(rho_value(k), rho_value(2 * k)) for k in range(1, 9)] == ev5
d_a = max(0.6, (v_here - 0.4 - (v_both + 0.5)) / 4)
d_b = max(0.6, (v_four - 0.4 - (v_here + 0.4)) / 4)
st = [v_both + 0.5 + d_a * k for k in range(4)] + [v_here + 0.4 + d_b * k for k in range(4)]
slow_path = [rho_xy(i) for i in range(9)]
fast_path = [rho_xy(i) for i in range(17)]
ft5 = []
for t in st:
    ft5 += [t, t + 0.25]
gaps = []
for k in range(4, 9):
    s_i, f_i = (k - 4) % 8, (2 * k - 4) % 8
    gaps.append((s_i - f_i) % 8)
assert gaps == [4, 3, 2, 1, 0]
walk5 = [
    rho(),
    legend(x=16, y=92, stacked=True),
    txt(16, 148, "step", 13, MUT, anchor="start", cls="fade", d=0.3),
    swap_text(66, 149, [str(k) for k in range(9)], [0.3] + st, fs=15, code=True),
    grp("fade", 0.4, walk(ring(*slow_path[-1], "slow"), slow_path, st)),
    grp("fade", 0.4, walk(ring(*fast_path[-1], "fast"), fast_path, ft5)),
    txt(16, 176, "gap", 13, MUT, anchor="start", cls="fade", d=st[3] + 0.5),
    swap_text(66, 177, [str(g) for g in gaps], [st[3] + 0.5] + [t + 0.45 for t in st[4:]], fs=15, fill=LIME, code=True),
    grp("fade", 0.4, box(8, 192, 112, 58)),
    swap_text(64, 216, ["slow 5"] + [f"slow {s}" for s, _ in ev5], [0.4] + [t + 0.3 for t in st], fs=14, fill=LW, code=True),
    swap_text(64, 238, ["fast 5"] + [f"fast {f}" for _, f in ev5], [0.4] + [t + 0.3 for t in st], fs=14, fill=LIME, code=True),
    node(*rho_xy(8), "4", fill=CORAL, ink=INK, stroke=CORAL, cls="pop", d=st[-1] + 0.6),
    grp("pop", v_false, box(8, 258, 112, 30, CORAL, 15)
        + f'<text x="64" y="279" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{INK}">false ✗</text>'),
    txt(CX, 174, "the one loop", 13, CORAL, weight="600", cls="fade", d=v_same),
    txt(CX, 193, "without a 1", 13, CORAL, weight="600", cls="fade", d=v_same),
]
figs["WalkFive"] = "\n".join(walk5)

# ---------- Code: must match solution.py square_sum and is_happy exactly ----------
CD = "A helper, then one short loop."
c_help = at(CD, "helper", 2, 2.5)
c_then = at(CD, "Then", 2, 6.0)
c_turn = at(CD, "Each", 1, 9.0)
c_when = at(CD, "When", 1, 12.0)
code_lines = [
    (0, [("def ", K), ("square_sum(n):", W)]),
    (1, [("total = 0", W)]),
    (1, [("while ", K), ("n > 0:", W)]),
    (2, [("n, digit = divmod(n, 10)", W)]),
    (2, [("total += digit * digit", W)]),
    (1, [("return ", K), ("total", W)]),
    (0, [("def ", K), ("is_happy(n):", W)]),
    (1, [("slow = fast = n", W)]),
    (1, [("while ", K), ("True:", K)]),
    (2, [("slow = square_sum(slow)", W)]),
    (2, [("fast = square_sum(square_sum(fast))", W)]),
    (2, [("if ", K), ("slow == fast:", W)]),
    (3, [("return ", K), ("slow == 1", W)]),
]
Y0, LH = 10, 18


def line_y(i):
    return Y0 + 40 + i * LH + (10 if i >= 6 else 0)


def bar(i, j, t_in, t_out=None):
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{line_y(i) - 13}" width="332" height="{line_y(j) - line_y(i) + LH}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = grp("out", t_out, el)
    return el


code = [box(8, Y0, 344, line_y(12) - Y0 + 14, P, 12, MID),
        f'<circle cx="26" cy="{Y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{Y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{Y0 + 14}" r="4" fill="{LIME}"/>',
        bar(0, 5, c_help, c_then - 0.05), bar(7, 7, c_then, c_turn - 0.05), bar(9, 10, c_turn, c_when - 0.05), bar(11, 12, c_when)]
for i, (ind, parts) in enumerate(code_lines):
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
    code.append(f'<text class="fade code" style="--d:{0.2 + 0.06 * i:.2f}s" x="{22 + 16 * ind}" y="{line_y(i)}" font-size="13" fill="{LW}">{spans}</text>')
figs["Code"] = "\n".join(code)

# ---------- The cost: digit sums against numbers kept, to one scale ----------
CS = "Twice the sums, almost no memory."
k_12 = at(CS, "twelve", 1, 3.0)
k_24 = at(CS, "twenty", 1, 7.0)
k_two = at(CS, "two", 2, 10.5)
k_each = at(CS, "each", 1, 13.5)
assert len(FIVE) == 12 and len(ev5) * 3 == 24
U = 264 / 24  # pixels per unit


def cbar(y, n, color, d, label):
    return (f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y}" width="{U * n:.1f}" height="20" rx="5" fill="{color}"/>'
            + txt(16 + U * n + 8, y + 15, label, 13, color, anchor="start", weight="600", cls="fade", d=d + 0.5))


figs["Cost"] = "\n".join([
    txt(16, 26, "digit sums, n = 5", 15, LW, anchor="start", weight="600", cls="fade", d=0.2),
    txt(16, 50, "set", 13, MUT, anchor="start", cls="fade", d=k_12 - 0.2),
    cbar(58, 12, LW, k_12, "12"),
    txt(16, 100, "two pointers", 13, MUT, anchor="start", cls="fade", d=k_24 - 0.2),
    cbar(108, 24, LW, k_24, "24"),
    txt(16, 162, "numbers kept", 15, LW, anchor="start", weight="600", cls="fade", d=k_24 + 0.8),
    txt(16, 186, "set", 13, MUT, anchor="start", cls="fade", d=k_24 + 1.0),
    cbar(194, 12, CORAL, k_24 + 1.1, "12, and more for longer chains"),
    txt(16, 236, "two pointers", 13, MUT, anchor="start", cls="fade", d=k_two - 0.2),
    cbar(244, 2, LIME, k_two, "2, always"),
    caption("A sum only reads a few digits.", k_each, y=286, color=MUT),
])

# ---------- Watch out: comparing before moving ----------
WO = "Compare too soon, and nothing runs."
o_never = at(WO, "never", 1, 6.5)
o_seven = at(WO, "seven", 1, 8.0)
o_move = at(WO, "Move", 1, 12.0)


def codeline(x, y, s, fill=LW, d=0.4):
    return f'<text class="fade code" style="--d:{d:.2f}s" x="{x}" y="{y}" font-size="13" fill="{fill}">{esc(s)}</text>'


figs["WatchOut"] = "\n".join([
    box(8, 10, 344, 128, P, 12, MID),
    codeline(22, 40, "slow = fast = n", d=0.3),
    codeline(22, 62, "while slow != fast:", CORAL, 0.4),
    codeline(38, 84, "slow = square_sum(slow)", d=0.5),
    codeline(38, 104, "fast = square_sum(square_sum(fast))", d=0.6),
    codeline(22, 126, "return slow == 1", d=0.7),
    grp("pop", o_never, box(232, 42, 110, 26, CORAL, 13) + txt(287, 60, "✗ skipped", 13, INK, weight="600")),
    grp("up", o_seven - 0.2, box(8, 148, 344, 62, P, 12, CORAL)
        + node(44, 179, "7", fill=MID) + txt(120, 184, "slow = fast = 7", 13, MUT)),
    grp("fade", o_seven + 0.6, f'<text x="262" y="184" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{CORAL}">False ✗</text>'),
    grp("pop", o_move, box(8, 224, 344, 64, LIME, 12)
        + txt(180, 250, "move both, then compare", 16, G, weight="600")
        + f'<text x="180" y="274" text-anchor="middle" class="code" font-size="13" fill="{G}">while True: ... if slow == fast:</text>'),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
