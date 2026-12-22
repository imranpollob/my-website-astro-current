"""Generate the lc-k-closest-points-to-origin short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-k-closest-points-to-origin/figures.py src/components/shorts/figures/lc-k-closest-points-to-origin
Walk timings come from the narration's word timings (public/shorts/lc-k-closest-points-to-origin/audio/manifest.json).
The walks are drawn from the tested trace_heap() in solution.py, and the code card is read from solution.py.
"""
import inspect, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import squared, trace_heap  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

PTS = [(4, 3), (-2, -3), (1, 4), (0, -2), (5, 2), (-3, 0), (-4, 2)]
KK = 3
ANS = set(map(tuple, solution.k_closest(PTS, KK)))
assert ANS == {(0, -2), (-3, 0), (-2, -3)}
EV = trace_heap(PTS, KK)
BAD = trace_heap(PTS, KK, sign=1)

# ---------- narration timings, found by card title and phrase ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-k-closest-points-to-origin", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(title, phrase, default, n=0, end=False):
    """Start (or end) time of the n-th occurrence of phrase on the card whose text starts with title."""
    for c in MAN:
        if c["text"].startswith(title):
            toks = [norm(t) for t in c["text"].split()]
            if len(toks) != len(c["words"]):
                break
            ph = [norm(w) for w in phrase.split()]
            hits = [i for i in range(len(toks)) if toks[i:i + len(ph)] == ph]
            if len(hits) > n:
                i = hits[n]
                return c["words"][i + len(ph) - 1][1] if end else c["words"][i][0]
            break
    if MAN:
        print("WARN: no timing for", repr(phrase), "on", repr(title), file=sys.stderr)
    return default


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def out_at(t, inner):
    return g("out", t, inner)


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, code=False, cls="", d=None):
    classes = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{classes}"' if classes else ""
    st = f' style="--d:{d:.2f}s"' if cls else ""
    w = ' font-weight="600"' if bold else ""
    return f'<text{a}{st} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None, code=True):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            + txt(x + w / 2, y + h / 2 + fs * 0.36, str(v), fs, ink, bold=True, code=code) + '</g>')


def caption(text, d, y=284, color=LIME):
    return txt(180, y, text, 15, color, bold=True, cls="fade", d=d)


def line(x1, y1, x2, y2, color=MID, w=2, dash="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line{a} x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{color}" stroke-width="{w}"{da}/>'


def draw(d_attr, t, color=LIME, w=3):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d_attr}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def swap_text(x, y, values, times, fs=15, fills=None, code=False, anchor="middle"):
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        f = fills[k] if fills else LW
        el = txt(x, y, v, fs, f, anchor, bold=True, code=code, cls="fade", d=t)
        if k < len(values) - 1:
            el = out_at(times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def name(p):
    return f"{p[0]}, {p[1]}"


# ---------- the plane ----------
class Plane:
    def __init__(self, ox, oy, u, xr=(-5, 5), yr=(-4, 5)):
        self.ox, self.oy, self.u, self.xr, self.yr = ox, oy, u, xr, yr

    def at(self, p):
        return self.ox + p[0] * self.u, self.oy - p[1] * self.u

    def grid(self, d=0.0):
        o = []
        x1, x2 = self.ox + self.xr[0] * self.u, self.ox + self.xr[1] * self.u
        y1, y2 = self.oy - self.yr[1] * self.u, self.oy - self.yr[0] * self.u
        for i in range(self.xr[0], self.xr[1] + 1):
            o.append(line(self.ox + i * self.u, y1, self.ox + i * self.u, y2, MID, 1))
        for j in range(self.yr[0], self.yr[1] + 1):
            o.append(line(x1, self.oy - j * self.u, x2, self.oy - j * self.u, MID, 1))
        o.append(line(self.ox, y1, self.ox, y2, MUT, 1.5))
        o.append(line(x1, self.oy, x2, self.oy, MUT, 1.5))
        o.append(f'<circle cx="{self.ox:g}" cy="{self.oy:g}" r="4" fill="{CORAL}"/>')
        return g("fade", d, "".join(o))

    def dot(self, p, color=LW, r=5.5, ring=False):
        x, y = self.at(p)
        if ring:
            return f'<circle cx="{x:g}" cy="{y:g}" r="{r + 4:g}" fill="none" stroke="{color}" stroke-width="2.5"/>'
        return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{color}" stroke="{G}" stroke-width="1.5"/>'

    # where each point's label goes, so no two labels and no label and dot collide
    OFF = {(4, 3): (0, -9), (-2, -3): (-4, -10), (1, 4): (0, -9), (0, -2): (23, 12), (5, 2): (-2, 18),
           (-3, 0): (10, -10), (-4, 2): (0, -9)}

    def label(self, p, color=LW):
        x, y = self.at(p)
        dx, dy = self.OFF[p]
        return txt(x + dx, y + dy, name(p), 12, color, bold=True, code=True)

    def ring(self, radius, color=LIME, w=2.5, dash=""):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        return f'<circle cx="{self.ox:g}" cy="{self.oy:g}" r="{radius * self.u:.1f}" fill="none" stroke="{color}" stroke-width="{w}"{da}/>'


figs = {}

# ============ 1. Cover ============
pl = Plane(180, 130, 22)
cv = [pl.grid(0.0), g("fade", 1.0, pl.ring(3.85, LIME, 2.5, "6 4"))]
for i, p in enumerate(PTS):
    cv.append(g("pop", 0.2 + 0.1 * i, pl.dot(p, LIME if p in ANS else LW, 7 if p in ANS else 5.5) + pl.label(p, LIME if p in ANS else LW)))
cv.append(txt(16, 30, "k = 3", 18, LIME, "start", bold=True, cls="fade", d=0.1))
cv.append(txt(180, 250, "[0,-2]  [-3,0]  [-2,-3]", 18, LIME, bold=True, code=True, cls="fade", d=1.4))
cv.append(caption("the 3 points nearest the center", 1.7, y=278, color=MUT))
figs["Cover"] = "\n".join(cv)

# ============ 2. The problem: grow a circle ============
TP = "Find the points nearest the center."
pl = Plane(180, 133, 24)
t_pts = T(TP, "seven points", 0.8)
t_org = T(TP, "origin", 4.0)
t_want = T(TP, "three points", 6.0)
t_grow = T(TP, "Draw a circle", 8.0)
t_touch = T(TP, "first three", 10.0)
pr = [pl.grid(0.1)]
for i, p in enumerate(PTS):
    pr.append(g("pop", t_pts + 0.18 * i, pl.dot(p) + pl.label(p)))
pr.append(g("pop", t_org, f'<circle cx="{pl.ox}" cy="{pl.oy}" r="10" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
            + txt(pl.ox - 34, pl.oy + 17, "origin", 13, CORAL, bold=True)))
step = max((t_touch - t_grow) / 2, 0.8)
radii = [(2.05, (0, -2)), (3.05, (-3, 0)), (3.8, (-2, -3))]
for i, (r, p) in enumerate(radii):
    t = t_grow + i * step
    ring = g("fade", t, pl.ring(r, LIME, 2.5))
    if i < 2:
        ring = out_at(t + step - 0.05, ring)
    pr.append(ring)
    pr.append(g("pop", t + 0.2, pl.dot(p, LIME, 7.5) + pl.label(p, LIME)))
pr.append(caption("The first 3 it reaches are the answer.", t_grow + 2 * step + 0.6, y=282))
figs["TheProblem"] = "\n".join(pr)

# ============ 3. Distance ============
TD = "Distance means the straight line."
pl = Plane(250, 62, 31, xr=(-4, 2), yr=(-4, 1))
t_pt = T(TD, "minus two", 0.6)
t_ac = T(TD, "two steps", 3.0)
t_dn = T(TD, "three steps", 4.2)
t_line = T(TD, "straight line", 6.0, n=1)
t_py = T(TD, "Pythagoras", 7.5)
t_sum = T(TD, "squared plus", 8.5)
t_root = T(TD, "square root of thirteen", 10.5)
t_appr = T(TD, "about", 12.5)
ox, oy = pl.at((0, 0))
ax, ay = pl.at((-2, 0))
px, py = pl.at((-2, -3))
di = [pl.grid(0.1), g("pop", t_pt, pl.dot((-2, -3), LIME, 7) + txt(px - 14, py + 20, "-2, -3", 13, LIME, bold=True, code=True)),
      draw(f"M{ox} {oy} L{ax} {ay}", t_ac, LW),
      txt((ox + ax) / 2, oy - 9, "2", 16, LW, bold=True, code=True, cls="fade", d=t_ac),
      draw(f"M{ax} {ay} L{px} {py}", t_dn, LW),
      txt(ax - 14, (ay + py) / 2 + 5, "3", 16, LW, bold=True, code=True, cls="fade", d=t_dn),
      draw(f"M{ox} {oy} L{px} {py}", t_line, LIME, 4),
      txt(180, 240, "distance = √(2² + 3²)", 17, LW, bold=True, code=True, cls="fade", d=t_sum),
      txt(180, 270, "= √13 ≈ 3.6", 19, LIME, bold=True, code=True, cls="fade", d=t_root)]
figs["Distance"] = "\n".join(di)

# ============ 4. The rules ============
TR = "Up to ten thousand points."
rows = [("points", "1 to 10,000", T(TR, "ten thousand points", 0.4, n=1)),
        ("k", "1 up to all of them", T(TR, "k is", 3.0)),
        ("x and y", "-10,000 to 10,000", T(TR, "Coordinates", 5.0)),
        ("answer order", "any order", T(TR, "Any order", 9.0)),
        ("last place", "never a tie", T(TR, "no tie", 12.0))]
ru = []
for i, (a, b, t) in enumerate(rows):
    y = 18 + i * 44
    ru.append(g("up", t, f'<rect x="16" y="{y}" width="328" height="36" rx="9" fill="{P}"/>'
                + txt(30, y + 23, a, 14, MUT, "start") + txt(330, y + 23, b, 15, LW, "end", bold=True, code=True)))
ru.append(txt(180, 252, "biggest x² + y² = 200,000,000", 14, LW, bold=True, code=True, cls="fade", d=T(TR, "squared sum", 14.0)))
ru.append(caption("A normal integer holds that.", T(TR, "fits", 17.0), y=282))
figs["Rules"] = "\n".join(ru)

# ============ 5. Think first: do you need the root? ============
TS = "Do you need the square root?"
t_a = T(TS, "square root of thirteen", 2.0)
t_b = T(TS, "square root of seventeen", 4.0)
t_q = T(TS, "Which is closer", 7.0)
t_r = T(TS, "without", 8.5)
sq = [txt(16, 34, "straight line from the center", 13, MUT, "start", cls="fade", d=0.1)]
for i, (n, t, y) in enumerate(((13, t_a, 56), (17, t_b, 116))):
    w = math.sqrt(n) * 58
    sq.append(f'<circle class="fade" style="--d:.2s" cx="28" cy="{y + 18}" r="6" fill="{CORAL}"/>')
    sq.append(f'<rect class="grow" style="--d:{t:.2f}s" x="38" y="{y + 12}" width="{w:.1f}" height="12" rx="6" fill="{LW}"/>')
    sq.append(g("pop", t + 0.4, f'<circle cx="{38 + w + 8:.1f}" cy="{y + 18}" r="8" fill="{LIME}"/>'))
    sq.append(txt(38 + w / 2, y + 2, f"√{n}", 17, LW, bold=True, code=True, cls="fade", d=t))
sq.append(txt(180, 190, "which is closer?", 19, LIME, bold=True, cls="pop", d=t_q))
sq.append(g("fade", t_r, f'<rect x="40" y="214" width="120" height="44" rx="10" fill="{P}"/>' + txt(100, 243, "13", 22, LW, bold=True, code=True)
            + f'<rect x="200" y="214" width="120" height="44" rx="10" fill="{P}"/>' + txt(260, 243, "17", 22, LW, bold=True, code=True)
            + txt(180, 243, "?", 22, LIME, bold=True, code=True)))
sq.append(caption("Can these two numbers decide it?", t_r + 0.8, y=284, color=MUT))
figs["SkipRoot"] = "\n".join(sq)

# ============ 6. Think first: must every point be ranked? ============
TN = "Must every point be ranked?"
t_any = T(TN, "any order", 2.5)
t_three = T(TN, "three winners", 6.0)
t_sev = T(TN, "seventh", 9.0)
t_six = T(TN, "sixth", 10.0)
nr = [txt(180, 40, "a full ranking, nearest first", 13, MUT, cls="fade", d=0.1)]
x0 = (360 - (7 * 42 + 6 * 5)) / 2
for i, lab in enumerate(["1st", "2nd", "3rd", "4th", "5th", "6th", "7th"]):
    x = x0 + i * 47
    nr.append(cell(x, 58, 42, 44, "●", "on", 18, cls="pop", d=0.3 + 0.1 * i))
    nr.append(txt(x + 21, 122, lab, 13, MUT, cls="fade", d=0.3 + 0.1 * i))
nr.append(g("fade", t_any, f'<path d="M{x0} 136 v10 h136 v-10" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
            + txt(x0 + 68, 168, "any order is fine", 14, LIME, bold=True)))
nr.append(g("fade", t_three, txt(x0 + 68, 190, "3 winners", 14, LIME, bold=True)))
nr.append(g("fade", t_sev, f'<path d="M{x0 + 141} 136 v10 h183 v-10" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
            + txt(x0 + 232, 168, "order these too?", 14, CORAL, bold=True)))
for i, x in ((6, t_sev), (5, t_six)):
    nr.append(g("fade", x, cell(x0 + i * 47, 58, 42, 44, "?", "bad", 20)))
nr.append(caption("Which of this work do you need?", t_six + 0.8, y=256))
figs["NeedRanking"] = "\n".join(nr)

# ============ 8. The obvious way: score every point ============
TC = "Give every point a score."
sc_t = []
said = ["twenty five", "thirteen", "seventeen", "four", "twenty nine", "nine", "twenty"]
t_list = T(TC, "The seven scores", 6.0)
for i, w in enumerate(said):
    # "twenty" alone also starts two longer numbers, and "nine" ends "twenty nine", so skip those hits
    t = T(TC, w, t_list + 1.0 + 0.7 * i, n=dict(twenty=2, nine=1).get(w, 0))
    sc_t.append(t)
score_ax = [txt(70, 26, "point", 13, MUT, cls="fade", d=0.1), txt(186, 26, "x² + y²", 13, MUT, code=True, cls="fade", d=0.1),
            txt(306, 26, "score", 13, MUT, cls="fade", d=0.1)]
for i, p in enumerate(PTS):
    y = 36 + i * 31
    sq_p = lambda v: f"({v})²" if v < 0 else f"{v}²"
    score_ax.append(g("up", 0.3 + 0.1 * i, f'<rect x="16" y="{y}" width="328" height="27" rx="7" fill="{P}"/>'
                      + txt(70, y + 19, name(p), 15, LW, bold=True, code=True)
                      + txt(186, y + 19, f"{sq_p(p[0])} + {sq_p(p[1])}", 14, MUT, code=True)))
    score_ax.append(g("pop", sc_t[i], txt(306, y + 19, str(squared(p)), 16, LIME, bold=True, code=True)))
score_ax.append(caption("Smaller score, closer point.", sc_t[-1] + 0.8, y=280))
figs["ScoreAll"] = "\n".join(score_ax)

# ============ 9. Sort by score ============
TO = "Sort by score, take three."
t_sort = T(TO, "Sort all", 1.0, n=0)
t_first = T(TO, "Four, nine and thirteen", 4.0)
t_ans = T(TO, "answer", 7.0)
t_order = T(TO, "order inside", 9.0)
order = sorted(PTS, key=squared)
CW, STEP = 44, 48
sx = lambda i: (360 - (7 * CW + 6 * 4)) / 2 + i * STEP


def card2(x, y, p, state):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{CW}" height="52" rx="7" fill="{fill}"/>'
            + txt(x + CW / 2, y + 23, str(squared(p)), 18, ink, bold=True, code=True)
            + txt(x + CW / 2, y + 42, f"{p[0]},{p[1]}", 12, ink, code=True))


so = [txt(16, 36, "as they came", 13, MUT, "start", cls="fade", d=0.1),
      txt(16, 148, "sorted by score", 13, MUT, "start", cls="fade", d=t_sort)]
for i, p in enumerate(PTS):
    so.append(g("fade", 0.1, f'<rect x="{sx(i)}" y="48" width="{CW}" height="52" rx="7" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>'
                + txt(sx(i) + CW / 2, 71, str(squared(p)), 18, MUT, code=True) + txt(sx(i) + CW / 2, 90, f"{p[0]},{p[1]}", 12, MUT, code=True)))
for i, p in enumerate(PTS):
    j = order.index(p)
    inner = card2(sx(j), 162, p, "on")
    inner += g("fade", t_first + 0.3 * j, card2(sx(j), 162, p, "hit")) if j < 3 else g("fade", t_ans, card2(sx(j), 162, p, "off"))
    moving = f'<g class="move" style="--d:{t_sort + 0.12 * j:.2f}s;--dx:{sx(i) - sx(j):g}px;--dy:-114px">{inner}</g>'
    so.append(g("fade", 0.2 + 0.08 * i, moving))
so.append(g("fade", t_ans, f'<path d="M{sx(0)} 222 v9 h140 v-9" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
            + txt(sx(1) + 22, 252, "the answer", 15, LIME, bold=True)))
so.append(caption("Their order among themselves is free.", t_order, y=282, color=MUT))
figs["SortScores"] = "\n".join(so)

# ============ 10. Cost of sorting ============
TL = "Sorting ranks the losers too."
N, KBIG = 10_000, 10
sort_steps, heap_steps = N * math.log2(N), N * math.log2(KBIG)
assert round(sort_steps, -3) == 133_000 and round(heap_steps, -3) == 33_000
t_all = T(TL, "all the points", 0.8)
t_thr = T(TL, "throw away", 3.0)
t_ten = T(TL, "ten thousand points", 4.5)
t_los = T(TL, "losers", 9.0)
t_step = T(TL, "steps", 11.0)
t_every = T(TL, "needs every point", 14.0)
ls = [txt(180, 30, "10,000 points, you want 10", 15, LW, bold=True, cls="fade", d=t_ten),
      txt(16, 62, "points the sort puts in order", 13, MUT, "start", cls="fade", d=t_all),
      f'<rect class="grow" style="--d:{t_all + 0.1:.2f}s" x="16" y="72" width="328" height="28" rx="5" fill="{CORAL}"/>',
      txt(180, 91, "10,000", 15, INK, bold=True, code=True, cls="fade", d=t_all + 0.8),
      txt(16, 126, "points you wanted, to the same scale", 13, MUT, "start", cls="fade", d=t_thr),
      f'<rect class="fade" style="--d:{t_thr + 0.1:.2f}s" x="16" y="136" width="1" height="28" fill="{LIME}"/>',
      txt(26, 155, "10", 15, LIME, "start", bold=True, code=True, cls="fade", d=t_thr + 0.3),
      txt(344, 155, "9,990 losers ranked", 14, CORAL, "end", bold=True, cls="fade", d=t_los),
      g("up", t_step, f'<rect x="16" y="184" width="328" height="42" rx="10" fill="{P}"/>'
        + txt(30, 211, "n log n", 15, MUT, "start", code=True) + txt(330, 211, "about 133,000 steps", 15, CORAL, "end", bold=True)),
      caption("And it cannot start until all arrive.", t_every, y=264, color=MUT)]
figs["SortCost"] = "\n".join(ls)


# ============ the max heap scene ============
class Chip:
    """A score chip with its point under it; hops between positions and changes colour."""
    W, H = 58, 44

    def __init__(self, p, pos, appear=None):
        self.p, self.path, self.appear, self.ov, self.gone = p, [(None, pos)], appear, [], None

    def go(self, pos, t):
        if self.path[-1][1] != pos:
            self.path.append((t, pos))

    def mark(self, state, t):
        self.ov.append((state, t))

    def face(self, x, y, state):
        fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK)}[state]
        return (f'<rect x="{x - self.W / 2:g}" y="{y - self.H / 2:g}" width="{self.W}" height="{self.H}" rx="8" fill="{fill}"/>'
                + txt(x, y - 1, str(squared(self.p)), 19, ink, bold=True, code=True)
                + txt(x, y + 16, name(self.p), 12, ink, code=True))

    def render(self):
        x, y = self.path[-1][1]
        body = self.face(x, y, "on")
        for state, t in self.ov:
            body += g("fade", t, self.face(x, y, state))
        for j in range(len(self.path) - 1, 0, -1):
            t, pos = self.path[j]
            prev = self.path[j - 1][1]
            body = f'<g class="move" style="--d:{t:.2f}s;--dx:{prev[0] - pos[0]:g}px;--dy:{prev[1] - pos[1]:g}px">{body}</g>'
        if self.appear is not None:
            body = g("fade", self.appear, body)
        if self.gone is not None:
            body = out_at(self.gone, body)
        return body


OUT_SECONDS = 0.3                            # how long the "out" fade takes
PL = Plane(96, 110, 18)
NODE = [(272, 58), (232, 128), (312, 128)]
NEW = (272, 196)
OUTSPOT = (212, 196)


def heap_frame(top_word, color):
    o = []
    for i in (1, 2):
        o.append(line(NODE[0][0], NODE[0][1] + 22, NODE[i][0], NODE[i][1] - 22, MID, 3))
    for x, y in NODE:
        o.append(f'<rect x="{x - 30}" y="{y - 23}" width="60" height="46" rx="9" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
    x, y = NODE[0]
    o.append(f'<rect x="{x - 33}" y="{y - 26}" width="66" height="52" rx="11" fill="none" stroke="{color}" stroke-width="2.5"/>')
    o.append(txt(x, 22, top_word, 13, color, bold=True))
    return g("fade", 0.0, "".join(o))


class Scene:
    """Replays trace events: chips in the heap, dots and the ring on the plane, a status line."""

    def __init__(self, events, ring_color=CORAL):
        self.events = events
        self.slots, self.chips, self.plane, self.status = [], [], [], []
        self.top = None                      # the ring currently shown: [radius, time, out]
        self.rings, self.ring_color = [], ring_color
        self.free_at = 0.0                   # when the new point slot is empty again

    def say(self, t, s, color=LW):
        self.status.append((s, t, color))

    def set_ring(self, t):
        if len(self.slots) < KK:
            return
        r = math.sqrt(squared(self.slots[0].p))
        if self.rings and abs(self.rings[-1][0] - r) < 1e-9:
            return
        self.rings.append((r, t))

    def keep_dot(self, p, t):
        self.plane.append(g("pop", t, PL.dot(p, LIME, 6.5)))

    def drop_dot(self, p, t):
        self.plane.append(g("fade", t, PL.dot(p, CORAL, 6.5)))

    def arrive_dot(self, p, t, until):
        self.plane.append(out_at(until, g("pop", t, PL.dot(p, LW, 6, ring=True))))

    def settle(self, new_chip, out_chip, t):
        """Move chips to where the event's heap array says they are."""
        want = [tuple(q) for q in self.events[self.k][4]]
        current = {c.p: c for c in self.slots}
        current[new_chip.p] = new_chip
        if out_chip is not None:
            del current[out_chip.p]
        self.slots = [current[q] for q in want]
        for i, c in enumerate(self.slots):
            c.go(NODE[i], t)

    def preset(self, upto, d=0.0):
        """The heap as it stands after `upto` events, shown from the start of the card."""
        seen = self.events[:upto]
        heap = [tuple(q) for q in seen[-1][4]]
        for i, p in enumerate(heap):
            c = Chip(p, NODE[i], appear=d)
            self.slots.append(c)
            self.chips.append(c)
            self.keep_dot(p, d)
        for p, _, action, out, _h in seen:
            if action == "skip":
                self.drop_dot(p, d)
            if out:
                self.drop_dot(out, d)
        self.set_ring(d)

    def take_slot(self, t_in, t_free):
        assert t_in >= self.free_at, ("two chips in the new point slot", t_in, self.free_at)
        self.free_at = t_free

    def push(self, k, t):
        self.k = k
        p = self.events[k][0]
        t_in = t - 0.1 if t > 0.1 else 0.0
        self.take_slot(t_in, t + 1.2)
        c = Chip(p, NEW, appear=t_in)
        self.chips.append(c)
        self.arrive_dot(p, t, t + 1.0)
        self.settle(c, None, t + 0.7)
        self.keep_dot(p, t + 0.9)
        self.set_ring(t + 1.1)
        return c

    def replace(self, k, t_in, t_cmp, t_out, t_up):
        self.k = k
        p, _, action, out, _h = self.events[k]
        assert action == "replace"
        self.take_slot(t_in, t_up + 0.45)
        c = Chip(p, NEW, appear=t_in)
        self.chips.append(c)
        self.arrive_dot(p, t_in, t_up + 0.3)
        top = self.slots[0]
        assert top.p == out
        top.mark("bad", t_cmp)
        top.go(OUTSPOT, t_out)
        top.gone = t_out + 0.7
        self.drop_dot(out, t_out)
        self.settle(c, top, t_up)
        self.keep_dot(p, t_up + 0.2)
        self.set_ring(t_up + 0.4)

    def skip(self, k, t_in, t_cmp, t_gone):
        p, _, action, _, _h = self.events[k]
        assert action == "skip"
        self.take_slot(t_in, t_gone + OUT_SECONDS)
        c = Chip(p, NEW, appear=t_in)
        self.chips.append(c)
        self.arrive_dot(p, t_in, t_gone)
        c.mark("off", t_cmp)
        c.gone = t_gone
        self.drop_dot(p, t_gone)

    def render(self, top_word="top: farthest", top_color=LIME):
        o = [PL.grid(0.0)]
        o += [g("fade", 0.0, PL.dot(p, MUT, 4.5) + PL.label(p, MUT)) for p in PTS]
        for i, (r, t) in enumerate(self.rings):
            ring = g("fade", t, PL.ring(r, self.ring_color, 2.2, "6 4"))
            if i < len(self.rings) - 1:
                ring = out_at(self.rings[i + 1][1], ring)
            o.append(ring)
        o += self.plane
        o.append(heap_frame(top_word, top_color))
        o.append(g("fade", 0.0, f'<rect x="{NEW[0] - 30}" y="{NEW[1] - 23}" width="60" height="46" rx="9" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>'
                   + txt(NEW[0], NEW[1] + 37, "new point", 12, MUT)))
        o += [c.render() for c in self.chips]
        o.append(f'<rect x="8" y="240" width="344" height="48" rx="10" fill="{P}"/>')
        o.append(swap_text(180, 269, [s for s, _, _ in self.status], [t for _, t, _ in self.status],
                           fills=[c for _, _, c in self.status]))
        return "\n".join(o)


# ============ 11. Key idea ============
TK = "Keep only the best k."
t_keep = T(TK, "just k points", 2.0)
t_pat = T(TK, "top k elements", 4.0)
t_heap = T(TK, "max heap", 9.0)
t_top = T(TK, "farthest keeper", 11.0)
t_new = T(TK, "new point", 13.0)
ki = [g("fade", 0.2, "".join(f'<rect x="{x - 30}" y="{y - 23}" width="60" height="46" rx="9" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>'
                            for x, y in [(180, 86), (116, 176), (244, 176)]))]
for i in (1, 2):
    ki.append(line(180, 108, 116 if i == 1 else 244, 154, MID, 3, cls="fade", d=t_heap))
for i, (p, pos) in enumerate(zip([(4, 3), (-2, -3), (1, 4)], [(180, 86), (116, 176), (244, 176)])):
    c = Chip(p, pos, appear=t_keep + 0.25 * i)
    ki.append(c.render())
ki.append(g("fade", t_top, f'<rect x="147" y="60" width="66" height="52" rx="11" fill="none" stroke="{LIME}" stroke-width="3"/>'
            + txt(220, 82, "top:", 14, LIME, "start", bold=True) + txt(220, 100, "farthest", 14, LIME, "start", bold=True)))
ki.append(txt(180, 32, "keep only 3 of them", 14, MUT, cls="fade", d=0.4))
ki.append(g("fade", t_new, f'<rect x="23" y="62" width="58" height="44" rx="8" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + txt(52, 91, "?", 22, LIME, bold=True, code=True) + txt(52, 128, "new point", 13, MUT)))
ki.append(draw("M87 84 L140 84 M132 78 L140 84 L132 90", t_new + 0.4, LIME, 2.5))
ki.append(txt(180, 238, "Top K Elements, part 14", 15, LW, bold=True, cls="fade", d=t_pat))
ki.append(caption("A new point only has to beat the top.", t_new + 1.0, y=270))
figs["KeepBest"] = "\n".join(ki)

# ============ 12. Why it is safe ============
TW = "Beaten by three, out for good."
t_cl = T(TW, "closer than", 1.0)
t_three = T(TW, "three points are now", 4.0)
t_nev = T(TW, "never be", 6.0)
t_far = T(TW, "farther than", 8.5)
t_ahead = T(TW, "ahead", 11.0)
t_one = T(TW, "one comparison", 13.0)
LX = lambda s: 30 + s * 9.2


def number_line(y, d):
    o = [line(20, y, 340, y, MUT, 2, cls="fade", d=d), txt(20, y + 22, "0", 12, MUT, code=True, cls="fade", d=d),
         txt(340, y + 22, "score", 12, MUT, "end", cls="fade", d=d)]
    return o


def mark(s, y, color, t, r=8, cls="pop"):
    return g(cls, t, f'<circle cx="{LX(s)}" cy="{y}" r="{r}" fill="{color}"/>' + txt(LX(s), y + 24, str(s), 14, color, bold=True, code=True))


wy = [txt(16, 26, "a closer newcomer", 14, LW, "start", bold=True, cls="fade", d=t_cl)]
wy += number_line(82, 0.1)
for s in (13, 17):
    wy.append(mark(s, 82, LIME, 0.3))
wy.append(mark(25, 82, LIME, 0.3))
wy.append(mark(4, 82, LW, t_cl + 0.3))
wy.append(txt(LX(25), 62, "top", 13, LIME, bold=True, cls="fade", d=0.5))
wy.append(txt(LX(4), 62, "new", 13, LW, bold=True, cls="fade", d=t_cl + 0.3))
wy.append(draw(f"M{LX(4)} 46 v-6 H{LX(17)} v6", t_three, LIME, 2.5))
wy.append(txt(LX(10.5), 34 + 92, "3 closer than 25", 14, LIME, bold=True, cls="fade", d=t_three))
wy.append(g("fade", t_nev, mark(25, 82, CORAL, 0, 9, "fade")).replace('class="fade" style="--d:0.00s"', f'class="fade" style="--d:{t_nev:.2f}s"'))
wy.append(txt(LX(25), 126, "25 is out", 14, CORAL, bold=True, cls="fade", d=t_nev))
wy.append(txt(16, 160, "a farther newcomer", 14, LW, "start", bold=True, cls="fade", d=t_far))
wy += number_line(206, t_far)
for s in (4, 13, 17):
    wy.append(mark(s, 206, LIME, t_far + 0.2))
wy.append(mark(29, 206, CORAL, t_far + 0.5))
wy.append(txt(LX(29), 186, "new", 13, CORAL, bold=True, cls="fade", d=t_far + 0.5))
wy.append(txt(LX(10.5), 250, "3 already ahead of 29", 14, CORAL, bold=True, cls="fade", d=t_ahead))
wy.append(caption("One look at the top settles it.", t_one, y=284))
figs["WhySafe"] = "\n".join(wy)

# ============ 13. Flip the sign ============
TF = "Flip the sign to get farthest first."
t_small = T(TF, "smallest number on top", 1.0)
t_minus = T(TF, "minus sign", 4.0)
t_cmp = T(TF, "Minus twenty five", 6.0)
t_top = T(TF, "farthest point", 10.0)
fl = [txt(92, 34, "score", 14, MUT, cls="fade", d=0.1), txt(268, 34, "stored", 14, MUT, cls="fade", d=t_minus)]
for i, s in enumerate((25, 13, 17)):
    y = 52 + i * 52
    fl.append(cell(56, y, 72, 40, s, "on", 19, cls="pop", d=0.3 + 0.2 * i))
    fl.append(g("fade", t_minus + 0.2 * i, f'<path d="M140 {y + 20} H212 M204 {y + 14} L214 {y + 20} L204 {y + 26}" fill="none" stroke="{MUT}" stroke-width="2.5"/>'))
    fl.append(cell(232, y, 72, 40, -s, "on", 19, cls="pop", d=t_minus + 0.3 + 0.2 * i))
fl.append(g("fade", t_cmp, cell(232, 52, 72, 40, -25, "hit", 19)))
fl.append(g("fade", t_top, f'<rect x="227" y="47" width="82" height="50" rx="10" fill="none" stroke="{LIME}" stroke-width="3"/>'))
fl.append(txt(180, 232, "-25 < -17 < -13", 18, LW, bold=True, code=True, cls="fade", d=t_cmp))
fl.append(caption("Smallest stored is the farthest point.", t_top, y=270))
figs["FlipSign"] = "\n".join(fl)

# ============ 14. Walk: fill ============
W1 = "Fill the first three places."
a1 = T(W1, "four three", 2.0)
a2 = T(W1, "minus two", 5.0)
a3 = T(W1, "one four", 8.0)
a4 = T(W1, "farthest", 12.0)
s = Scene(EV)
s.say(0.2, "no keepers yet", MUT)
for k, t, word in ((0, a1, "4, 3 scores 25: keep it"), (1, a2, "-2, -3 scores 13: keep it"), (2, a3, "1, 4 scores 17: keep it")):
    s.say(t, word)
    s.push(k, t)
s.say(a4, "25 is the farthest: it sits on top", LIME)
figs["WalkFill"] = s.render()

# ============ 15. Walk: replace and skip ============
W2 = "A closer point pushes one out."
b_in = T(W2, "Zero, minus two", 0.4)
b_cmp = T(W2, "beats twenty five", 3.0)
b_out = T(W2, "leaves", 5.0)
b_up = T(W2, "goes in", 6.0)
b_in2 = T(W2, "five, two", 9.0)
b_cmp2 = T(W2, "does not beat", 12.0)
b_skip = T(W2, "skip it", 13.5)
s = Scene(EV)
s.preset(3)
s.say(0.1, "keeping 25, 13, 17", MUT)
s.say(b_in, "0, -2 scores 4")
s.say(b_cmp, "4 < 25: the top is beaten", LIME)
s.say(b_out, "25 leaves", CORAL)
s.replace(3, b_in, b_cmp, b_out, b_up)
s.say(b_up, "4 goes in, 17 rises to the top", LIME)
s.say(b_in2, "5, 2 scores 29")
s.say(b_cmp2, "29 is not below 17", CORAL)
s.say(b_skip, "skip it", MUT)
s.skip(4, b_in2, b_cmp2, b_skip + 0.4)
figs["WalkSwap"] = s.render()

# ============ 16. Walk: finish ============
W3 = "Two more, and we are done."
c_in = T(W3, "Minus three", 0.4)
c_cmp = T(W3, "beats seventeen", 3.0)
c_out = T(W3, "leaves", 5.0)
c_up = T(W3, "rises", 6.5)
c_in2 = T(W3, "Minus four", 8.5)
c_cmp2 = T(W3, "does not beat", 11.0)
c_skip = T(W3, "skip it", 12.5)
c_ans = T(W3, "answer", 14.0)
s = Scene(EV)
s.preset(5)
s.say(0.1, "keeping 17, 13, 4", MUT)
s.say(c_in, "-3, 0 scores 9")
s.say(c_cmp, "9 < 17: the top is beaten", LIME)
s.say(c_out, "17 leaves", CORAL)
s.replace(5, c_in, c_cmp, c_out, c_up - 0.3)
s.say(c_up, "13 rises to the top", LIME)
s.say(c_in2, "-4, 2 scores 20")
s.say(c_cmp2, "20 is not below 13", CORAL)
s.say(c_skip, "skip it", MUT)
s.skip(6, c_in2, c_cmp2, c_skip + 0.4)
assert {c.p for c in s.slots} == ANS
for c in s.slots:
    c.mark("hit", c_ans)
s.say(c_ans, "answer: the three keepers", LIME)
figs["WalkDone"] = s.render()

# ============ 19. Watch out: the closest on top ============
WW = "Keep the farthest on top."
d_top = T(WW, "closest keeper", 2.0)
d_fill = T(WW, "first three", 5.0)
d_in = T(WW, "four beats", 8.0)
d_nine = T(WW, "Twenty nine", 12.0)
d_twenty = T(WW, "cannot", 15.2)
d_never = T(WW, "never leave", 16.0)
d_wrong = T(WW, "wrong", 19.0)
s = Scene(BAD, ring_color=CORAL)
s.preset(3)
s.say(0.1, "no minus sign", CORAL)
s.say(d_fill, "25, 13, 17 kept, 13 on top")
s.say(d_in, "4 < 13: the 13 is pushed out", CORAL)
s.replace(3, d_in, d_in + 0.6, d_in + 1.2, d_in + 1.9)
# one chip at a time in the new point slot; the 9, a true winner turned away, stays the longest
s.say(d_nine, "29 is not below 4: skip", CORAL)
s.skip(4, d_nine, d_nine + 0.2, d_nine + 0.35)
s.say(d_nine + 0.65, "9 belongs, but is not below 4", CORAL)
s.skip(5, d_nine + 0.65, d_nine + 0.9, d_twenty + 0.3)
s.say(d_twenty + 0.65, "20 is not below 4: skip", CORAL)
s.skip(6, d_twenty + 0.65, d_twenty + 0.9, d_twenty + 1.4)
s.say(d_never, "17 and 25 never leave", CORAL)
for c in s.slots:
    if squared(c.p) > 13:
        c.mark("bad", d_never)
s.say(d_wrong, "kept 4, 25, 17. Right: 4, 9, 13", CORAL)
# the ring would claim to fence the answer, which it does not here
s.rings = []
figs["WrongTop"] = s.render(top_word="top: closest!", top_color=CORAL)

# ============ 17. Code, read from solution.py ============
src = inspect.getsource(solution.k_closest).rstrip().split("\n")
CODE = ["import heapq"] + [l for l in src if not l.strip().startswith('"""')]
KW = {"def", "if", "elif", "else", "for", "in", "return", "while", "import", "not", "and", "or"}
TX = "The code is short."
h_score = T(TX, "Score each point", 1.0)
h_push = T(TX, "push it", 4.0)
h_cmp = T(TX, "compare it", 6.0)
h_rep = T(TX, "replace the top", 8.0)
h_ret = T(TX, "At the end", 10.0)


def idx(s_):
    return next(i for i, l in enumerate(CODE) if s_ in l)


LH, Y0, FS = 24, 8, 13
co = [f'<rect x="8" y="{Y0}" width="344" height="{len(CODE) * LH + 36}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      f'<circle cx="26" cy="{Y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{Y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{Y0 + 16}" r="4" fill="{LIME}"/>']
hls = [([idx("d = x * x")], h_score), ([idx("len(heap) < k"), idx("heappush")], h_push),
       ([idx("elif d")], h_cmp), ([idx("heapreplace")], h_rep), ([idx("return")], h_ret)]
for n_, (lines_, t) in enumerate(hls):
    band = "".join(f'<rect x="14" y="{Y0 + 44 + i * LH - 16}" width="332" height="{LH - 1}" rx="4" fill="{MID}"/>' for i in lines_)
    band = g("fade", t, band)
    if n_ < len(hls) - 1:
        band = out_at(hls[n_ + 1][1], band)
    co.append(band)
for i, l in enumerate(CODE):
    ind = (len(l) - len(l.lstrip(" "))) // 4
    parts = []
    for tok in re.findall(r"[A-Za-z_]+|[^A-Za-z_]+", l.strip()):
        col = LIME if tok in KW else LW
        if parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
    co.append(f'<text class="fade code" style="--d:{0.2 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{Y0 + 44 + i * LH}" font-size="{FS}" fill="{LW}">{spans}</text>')
figs["CodeCard"] = "\n".join(co)

# ============ 18. Cost: old against new, to scale ============
TG = "Each point costs at most log k."
g_s = T(TG, "sorting takes", 3.0)
g_h = T(TG, "heap takes", 6.0)
g_mem = T(TG, "holds just ten", 9.0)
g_near = T(TG, "close to n", 13.0)
wsort, wheap = 328, 328 * heap_steps / sort_steps
cs = [txt(180, 24, "10,000 points, k = 10", 15, LW, bold=True, cls="fade", d=0.1),
      txt(16, 52, "sort everything: n log n", 13, MUT, "start", cls="fade", d=g_s),
      f'<rect class="grow" style="--d:{g_s:.2f}s" x="16" y="60" width="{wsort}" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 102, "about 133,000 steps", 14, CORAL, "end", bold=True, cls="fade", d=g_s + 0.6),
      txt(16, 122, "heap of k: n log k", 13, MUT, "start", cls="fade", d=g_h),
      f'<rect class="grow" style="--d:{g_h:.2f}s" x="16" y="130" width="{wheap:.1f}" height="24" rx="5" fill="{LIME}"/>',
      txt(16, 172, "about 33,000 steps", 14, LIME, "start", bold=True, cls="fade", d=g_h + 0.6),
      g("up", g_mem, f'<rect x="16" y="190" width="328" height="40" rx="10" fill="{P}"/>'
        + txt(30, 215, "points held", 14, MUT, "start") + txt(220, 215, "10,000", 15, CORAL, "end", bold=True, code=True)
        + txt(250, 215, "vs", 13, MUT) + txt(330, 215, "10", 15, LIME, "end", bold=True, code=True)),
      caption("k close to n? Sorting is as good.", g_near, y=262, color=MUT),
      txt(180, 286, "rough step counts, bars to scale", 12, MUT, cls="fade", d=g_near + 0.4)]
figs["CostBars"] = "\n".join(cs)

os.makedirs(OUT, exist_ok=True)
for n_, body in figs.items():
    assert "{" not in body and "}" not in body, n_
    with open(os.path.join(OUT, n_ + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures:", " ".join(figs))
