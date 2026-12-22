"""Generate the lc-search-a-2d-matrix short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-search-a-2d-matrix/figures.py src/components/shorts/figures/lc-search-a-2d-matrix
Set SM_YAML to read a draft YAML instead of src/content/shorts/lc-search-a-2d-matrix.yaml.
Walk timings come from public/shorts/lc-search-a-2d-matrix/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import inspect, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import (search_bug, search_matrix, trace_one, trace_row, trace_rows,  # noqa: E402
                      trace_scan)

OUT = sys.argv[1]
SLUG = "lc-search-a-2d-matrix"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example and the facts the figures show ----------
GRID = [[2, 5, 8], [12, 14, 19], [23, 27, 31], [36, 42, 44]]
ROWS, COLS = 4, 3
FLAT = [v for r in GRID for v in r]
T27, T20 = 27, 20
assert FLAT == sorted(FLAT) and all(GRID[r][0] > GRID[r - 1][-1] for r in range(1, ROWS))
assert search_matrix(GRID, T27) is True and search_matrix(GRID, T20) is False
SCAN, found = trace_scan(GRID, T27)
assert found and len(SCAN) == 8
ROWSTEPS, ROW_HIT = trace_rows(GRID, T27)
assert ROWSTEPS == [(0, 1, 3, "down"), (2, 2, 3, "hit")] and ROW_HIT == 2
assert trace_row(GRID[2], T27) == ([(0, 1, 2, "hit")], True)
W27, END27, f27 = trace_one(GRID, T27)
assert f27 and [s[1] for s in W27] == [5, 8, 6, 7] and [s[5] for s in W27] == ["low", "high", "low", "hit"]
W20, END20, f20 = trace_one(GRID, T20)
assert not f20 and [s[1] for s in W20] == [5, 8, 6] and END20 == (6, 5)
assert 7 // COLS == 2 and 7 % COLS == 1 and GRID[2][1] == 27
assert (3 // ROWS, 3 % ROWS) == (0, 3) and FLAT[3] == 12
try:
    search_bug(GRID, 12)
    raise SystemExit("the bug should crash")
except IndexError:
    pass

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("SM_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
TITLES, DISPLAY = {}, {}   # title -> card number (cover is 1), card number -> displayed text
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


def card(title):
    return TITLES[title]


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


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


FILLS = {"on": (LW, G), "alt": (MUT, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK)}


def anim(cls, d):
    return f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = FILLS[state]
    mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return f'<g{anim(cls, d)}><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="5" fill="{fill}"/>{mark}</g>'


class Grid:
    """A drawn grid: cell (r, c) sits at x(c), y(r)."""

    def __init__(self, x0, y0, w, h, gap=4, fs=18):
        self.x0, self.y0, self.w, self.h, self.gap, self.fs = x0, y0, w, h, gap, fs

    def x(self, c):
        return self.x0 + c * (self.w + self.gap)

    def y(self, r):
        return self.y0 + r * (self.h + self.gap)

    @property
    def right(self):
        return self.x(COLS - 1) + self.w

    @property
    def bottom(self):
        return self.y(ROWS - 1) + self.h

    def cell(self, r, c, state="on", cls="", d=None, v=None):
        return cell(self.x(c), self.y(r), self.w, self.h, GRID[r][c] if v is None else v, state, self.fs, cls, d)

    def all(self, state="on"):
        return "".join(self.cell(r, c, state) for r in range(ROWS) for c in range(COLS))

    def ring(self, r, c, color=LIME, cls="", d=None, sw=3):
        return ring(self.x(c), self.y(r), self.w, self.h, color, cls=cls, d=d, sw=sw)

    def row_ring(self, r, color=LIME, cls="", d=None, sw=3):
        return ring(self.x0, self.y(r), self.right - self.x0, self.h, color, cls=cls, d=d, sw=sw)


def ring(x, y, w, h, color=LIME, dash=False, sw=2.5, cls="", d=None):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<rect{anim(cls, d)} x="{x - 2.5:g}" y="{y - 2.5:g}" width="{w + 5:g}" height="{h + 5:g}" rx="7" '
            f'fill="none" stroke="{color}" stroke-width="{sw}"{da}/>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=False, code=False):
    c = " ".join(k for k in (cls, "code" if code else "") if k)
    a = (f' class="{c}"' if c else "") + (f' style="--d:{d:.2f}s"' if cls else "")
    b = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{b}>{esc(s)}</text>'


def caption(text, d, y=284, color=LIME, fs=15):
    return txt(180, y, text, fs, color, cls="fade", d=d, bold=True)


def panel(x, y, w, h, d=None, cls="up", fill=P, inner=""):
    return f'<g{anim(cls if d is not None else "", d)}><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="10" fill="{fill}"/>{inner}</g>'


def arrow(x1, y1, x2, y2, d, color=LIME, sw=3):
    """A drawn line with a head at (x2, y2); horizontal or vertical only."""
    head = (f"M{x2 - 7:g} {y2 - 6:g} L{x2:g} {y2:g} L{x2 - 7:g} {y2 + 6:g}" if y1 == y2
            else f"M{x2 - 6:g} {y2 - 7:g} L{x2:g} {y2:g} L{x2 + 6:g} {y2 - 7:g}")
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'
            f'<path class="fade" style="--d:{d + 0.45:.2f}s" d="{head}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def walk(inner, hops):
    """Wrap inner so it starts sum(offsets) away and steps into place. hops: (delay, dx, dy) in time order."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=26, fills=None, code=True, anchor="middle"):
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        c = "fade code" if code else "fade"
        el = (f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" '
              f'font-weight="600" fill="{fills[k] if fills else LW}">{esc(v)}</text>')
        if k < len(values) - 1:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.3:.2f}s">{el}</g>'
        parts.append(el)
    return "".join(parts)


def seq(show, end, inner):
    """Show inner from `show`, hide it again at `end`."""
    return f'<g class="out" style="--d:{end:.2f}s"><g class="fade" style="--d:{show:.2f}s">{inner}</g></g>'


def ptr_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 27:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def ptr_down(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-8 -12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y - 17:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


# the grid read as one line of 12 cells
LW_, LGAP, LX0 = 26, 2.5, (360 - (12 * 26 + 11 * 2.5)) / 2


def LX(k):
    return LX0 + k * (LW_ + LGAP)


def LC(k):
    return LX(k) + LW_ / 2


def line_cell(k, y, state=None, h=34, cls="", d=None):
    return cell(LX(k), y, LW_, h, FLAT[k], state or ("on" if (k // COLS) % 2 == 0 else "alt"), 13, cls, d)


def spot_labels(y, d=None, cls="fade"):
    return "".join(txt(LC(k), y, str(k), 12, MUT, cls=cls if d is not None else "", d=d) for k in range(12))


figs = {}

# ---------- Cover ----------
g = Grid(80, 54, 64, 38)
figs["Cover"] = "\n".join([
    txt(180, 36, "is 27 in this grid?", 16, LW, cls="fade", d=0.1, bold=True),
    f'<g class="up" style="--d:.2s">{g.all()}</g>',
    g.cell(2, 1, "hit", "pop", 1.0),
    g.ring(2, 1, LIME, "pop", 1.0),
    txt(180, 266, "answer: true", 30, LIME, cls="pop", d=1.5, bold=True, code=True),
])

# ---------- The problem ----------
c = card("Is the number in the grid?")
g = Grid(20, 62, 60, 38)
t27, t_there, t20, t_no = at(c, "Look for"), at(c, "It is there"), at(c, "Now look"), at(c, "nowhere")
t_false = at(c, "answer is false", 2)
p = [txt(g.x0 + 92, 46, "4 rows, 3 columns", 13, MUT, cls="fade", d=0.3),
     f'<g class="up" style="--d:.3s">{g.all()}</g>',
     panel(228, 62, 122, 76, t27, inner=txt(289, 88, "target 27", 15, LW, bold=True)),
     g.cell(2, 1, "hit", "pop", t_there), g.ring(2, 1, LIME, "pop", t_there),
     txt(289, 122, "true ✓", 22, LIME, cls="pop", d=t_there + 0.5, bold=True, code=True),
     panel(228, 154, 122, 76, t20, inner=txt(289, 180, "target 20", 15, LW, bold=True)),
     # the gap where 20 would sit: after 19, before 23
     f'<path class="pop" style="--d:{t_no:.2f}s" d="M{g.x0 - 4:g} {g.y(2) - 2:g} H{g.right + 4:g}" stroke="{CORAL}" '
     f'stroke-width="3" stroke-dasharray="7 5" fill="none"/>',
     txt(289, 214, "false ✗", 22, CORAL, cls="pop", d=t_false, bold=True, code=True),
     caption("20 would sit between 19 and 23.", t_no + 0.6, y=258, color=CORAL)]
figs["TheProblem"] = "\n".join(p)

# ---------- The rules ----------
c = card("Every row starts above the one before.")
g = Grid(22, 24, 50, 30, fs=16)
t_small, t_rep, t_high, t_size, t_log = (at(c, "small to big"), at(c, "repeats"), at(c, "starts higher"),
                                         at(c, "hundred rows"), at(c, "logarithmic"))
p = [f'<g class="up" style="--d:.2s">{g.all()}</g>']
for r in range(ROWS):
    p.append(arrow(g.x0 + 4, g.bottom + 14, g.right - 4, g.bottom + 14, t_small) if r == 0 else "")
p.append(txt((g.x0 + g.right) / 2, g.bottom + 34, "small → big", 13, LIME, cls="fade", d=t_small + 0.3, bold=True))
p.append(txt((g.x0 + g.right) / 2, g.bottom + 52, "repeats are fine", 13, MUT, cls="fade", d=t_rep))
for r in range(1, ROWS):
    yb = g.y(r) - 2
    d = t_high + 0.5 * (r - 1)
    p.append(panel(198, yb - 12, 150, 25, d, cls="pop",
                   inner=txt(273, yb + 5, f"{GRID[r - 1][-1]} < {GRID[r][0]} ✓", 14, LIME, bold=True, code=True)))
p.append(panel(8, 222, 168, 66, t_size, inner=txt(92, 249, "up to 100 × 100", 15, LW, bold=True)
               + txt(92, 274, "10,000 cells", 14, LIME, bold=True)))
p.append(panel(184, 222, 168, 66, t_log, inner=txt(268, 249, "log time", 15, LW, bold=True)
               + txt(268, 274, "not every cell", 14, CORAL, bold=True)))
figs["TheRules"] = "\n".join(p)

# ---------- Think first: what does the end of a row say ----------
c = card("What does the end of a row say?")
g = Grid(80, 46, 64, 36)
t_first, t_eight, t_big, t_every, t_so = (at(c, "first row"), at(c, "eight"), at(c, "which is bigger"),
                                          at(c, "Every other"), at(c, "So what"))
p = [txt(180, 30, "looking for 27", 16, LW, cls="fade", d=0.3, bold=True), g.all("off"),
     "".join(g.cell(0, k, "on", "fade", t_first) for k in range(3)),
     g.ring(0, 2, LIME, "pop", t_eight),
     txt(g.right + 12, g.y(0) + 23, "end", 13, LIME, anchor="start", cls="fade", d=t_eight, bold=True)]
p.append(panel(60, 216, 240, 34, t_big, inner=txt(180, 238, "27 is bigger than 8", 15, LW, bold=True)))
for k in range(2):
    p.append(txt(g.x(k) + g.w / 2, g.y(0) - 4, "≤ 8", 13, LIME, cls="pop", d=t_every + 0.3 * k, bold=True, code=True))
p.append(caption("What does this one look rule out?", t_so, y=282))
figs["RowEnd"] = "\n".join(p)

# ---------- Think first: the stretches ----------
c = card("Which row could hold twenty seven?")


def SX(v):
    return 24 + v * (312 / 46)


times = [at(c, "two to eight"), at(c, "twelve to nineteen"), at(c, "twenty three to"), at(c, "thirty six to")]
t_over = at(c, "overlap")
t_cover = at(c, "covers a stretch")
p = [txt(180, 24, "each row, first number to last", 14, LW, cls="fade", d=0.3, bold=True)]
for r in range(ROWS):
    y = 56 + r * 48
    lo, hi = GRID[r][0], GRID[r][-1]
    p.append(f'<path d="M16 {y} H344" stroke="{MID}" stroke-width="2" stroke-dasharray="3 5" fill="none"/>')
    for k, v in enumerate(GRID[r]):
        p.append(f'<circle class="pop" style="--d:{t_cover + 0.35 * r + 0.1 * k:.2f}s" cx="{SX(v):g}" cy="{y}" r="4.5" fill="{MUT}"/>')
    p.append(f'<g class="up" style="--d:{times[r]:.2f}s"><rect class="grow" style="--d:{times[r]:.2f}s" x="{SX(lo):g}" y="{y - 9}" '
             f'width="{SX(hi) - SX(lo):g}" height="18" rx="6" fill="{LW}"/>'
             + txt(SX(lo), y - 14, str(lo), 13, LW, bold=True, code=True)
             + txt(SX(hi), y - 14, str(hi), 13, LW, bold=True, code=True) + "</g>")
p.append(f'<path class="draw" style="--d:{t_over:.2f}s" pathLength="1" d="M{SX(27):g} 40 V236" stroke="{LIME}" '
         f'stroke-width="3" fill="none" stroke-linecap="round"/>')
p.append(txt(SX(27), 256, "27 ?", 16, LIME, cls="pop", d=t_over + 0.4, bold=True, code=True))
p.append(caption("Do any two stretches overlap?", t_over + 0.8, y=286, color=MUT, fs=14))
figs["RowStretches"] = "\n".join(p)

# ---------- The obvious way: read every cell ----------
c = card("Read every cell until one matches.")
g = Grid(24, 42, 58, 38)
t_start, t_stop, t_eighth, t_all = at(c, "Start at"), at(c, "Stop at"), at(c, "eight looks"), at(c, "missing number")
t0 = t_start + 1.2
step = (t_eighth - 0.3 - t0) / (len(SCAN) - 1)
look_t = [t0 + step * k for k in range(len(SCAN))]
p = [txt(g.x0 + 91, 28, "looking for 27", 15, LW, cls="fade", d=0.3, bold=True), g.all()]
for k, (r, col) in enumerate(SCAN[:-1]):
    p.append(g.cell(r, col, "off", "fade", look_t[k + 1] - 0.15))
hr, hc = SCAN[-1]
p.append(g.cell(hr, hc, "hit", "pop", look_t[-1] + 0.3))
hops = []
for k in range(1, len(SCAN)):
    (r0, c0), (r1, c1) = SCAN[k - 1], SCAN[k]
    hops.append((look_t[k] - 0.25, g.x(c0) - g.x(c1), g.y(r0) - g.y(r1)))
p.append(seq(look_t[0] - 0.3, 99, walk(g.ring(hr, hc, CORAL), hops)))
p.append(panel(228, 92, 120, 104, t_start, inner=txt(288, 118, "looks so far", 13, MUT)))
p.append(swap_text(288, 172, [str(k + 1) for k in range(len(SCAN))], look_t, fs=40, fills=[LW] * 7 + [LIME]))
p.append(caption("Found, after 8 looks.", t_eighth + 0.4, y=250))
p.append(txt(180, 276, "A missing number costs all 12.", 14, CORAL, cls="fade", d=t_all, bold=True))
figs["ReadAll"] = "\n".join(p)

# ---------- its cost ----------
c = card("It works, but it wastes the order.")
g = Grid(80, 62, 64, 36)
t_10k, t_one, t_two, t_again = at(c, "ten thousand"), at(c, "One look"), at(c, "We read two"), at(c, "again")
p = [panel(60, 8, 240, 40, t_10k, inner=txt(180, 34, "10,000 looks at 100 × 100", 15, CORAL, bold=True)),
     f'<g class="up" style="--d:.3s">{g.all()}</g>',
     g.cell(0, 2, "hit", "pop", t_one), g.ring(0, 2, LIME, "pop", t_one),
     txt(g.right + 12, g.y(0) + 23, "enough", 13, LIME, anchor="start", cls="fade", d=t_one + 0.3, bold=True)]
for k in range(2):
    p.append(g.cell(0, k, "bad", "pop", t_two + 0.3 * k))
p.append(txt(g.x0 - 10, g.y(0) + 23, "wasted", 13, CORAL, anchor="end", cls="fade", d=t_two + 0.6, bold=True))
for k in range(2):
    p.append(g.cell(1, k, "bad", "pop", t_again + 0.25 * k))
p.append(g.ring(1, 2, LIME, "pop", t_again + 0.7))
p.append(txt(g.x0 - 10, g.y(1) + 23, "again", 13, CORAL, anchor="end", cls="fade", d=t_again + 0.6, bold=True))
p.append(caption("One end of a row speaks for the row.", t_again + 1.2, y=262))
figs["ReadAllCost"] = "\n".join(p)

# ---------- The key idea ----------
c = card("One look can drop half.")
t_mid, t_drop, t_down, t_along = at(c, "middle of"), at(c, "drops half"), at(c, "down the rows"), at(c, "along each")
sw, sg, sx0 = 30, 4, (360 - (7 * 30 + 6 * 4)) / 2
p = [txt(180, 22, "a sorted range", 14, LW, cls="fade", d=0.3, bold=True)]
for k, v in enumerate([3, 6, 7, 9, 11, 15, 18]):
    p.append(cell(sx0 + k * (sw + sg), 34, sw, 30, v, "on", 14))
p.append(ring(sx0 + 3 * (sw + sg), 34, sw, 30, LIME, cls="pop", d=t_mid))
for k, v in enumerate([3, 6, 7, 9]):
    p.append(cell(sx0 + k * (sw + sg), 34, sw, 30, v, "off", 14, "fade", t_drop))
p.append(txt(sx0 + 3 * (sw + sg) + sw / 2, 84, "middle", 13, LIME, cls="fade", d=t_mid, bold=True))
g = Grid(96, 128, 52, 28, fs=15)
p.append(f'<g class="up" style="--d:.6s">{g.all()}</g>')
p.append(arrow(g.x0 - 16, g.y0 + 2, g.x0 - 16, g.bottom - 2, t_down))
p.append(txt(g.x0 - 28, g.y0 + 58, "down", 13, LIME, anchor="end", cls="fade", d=t_down, bold=True))
p.append(txt(g.x0 - 28, g.y0 + 76, "the rows", 13, LIME, anchor="end", cls="fade", d=t_down, bold=True))
p.append(arrow(g.x0 + 2, g.y0 - 14, g.right - 2, g.y0 - 14, t_along))
p.append(txt(g.right + 10, g.y0 - 9, "along a row", 13, LIME, anchor="start", cls="fade", d=t_along, bold=True))
p.append(caption("Two directions, both sorted.", t_along + 0.8, y=284))
figs["KeyIdea"] = "\n".join(p)

# ---------- rung 2a: pick the row ----------
c = card("First, halve the rows to find one.")
g = Grid(56, 46, 60, 36)
t_midrow, t_runs, t_big, t_out, t_next, t_fits, t_only = (
    at(c, "middle row"), at(c, "runs from"), at(c, "is bigger"), at(c, "are out"), at(c, "next middle"),
    at(c, "seven fits"), at(c, "only this row"))
p = [txt(g.x0 + 94, 30, "looking for 27", 15, LW, cls="fade", d=0.3, bold=True), g.all()]
p.append(seq(t_midrow, t_next - 0.3, g.row_ring(1) + txt(g.right + 14, g.y(1) + 23, "middle row", 13, LIME, anchor="start", bold=True)))
for r in (0, 1):
    p.append("".join(g.cell(r, k, "off", "fade", t_out + 0.2 * (1 - r)) for k in range(COLS)))
p.append(f'<g class="fade" style="--d:{t_next:.2f}s">{g.row_ring(2)}'
         + txt(g.right + 14, g.y(2) + 23, "middle row", 13, LIME, anchor="start", bold=True) + "</g>")
p.append("".join(g.cell(2, k, "hit", "pop", t_fits) for k in range(COLS)))
p.append("".join(g.cell(3, k, "off", "fade", t_only) for k in range(COLS)))
p.append(f'<rect class="fade" style="--d:.3s" x="20" y="220" width="320" height="42" rx="12" fill="{P}"/>')
p.append(swap_text(180, 246, ["row 12 … 19", "27 > 19: go down", "row 23 … 31", "23 ≤ 27 ≤ 31: this row"],
                   [t_runs, t_big, t_next + 0.8, t_fits], fs=15, fills=[LW, LW, LW, LIME]))
p.append(caption("2 looks at rows.", t_only + 0.6, y=286))
figs["PickTheRow"] = "\n".join(p)

# ---------- rung 2b: search the row ----------
c = card("Then halve inside that row.")
t_search, t_mid, t_found, t_looks = at(c, "Now search"), at(c, "middle one"), at(c, "Found"), at(c, "two looks")
g = Grid(116, 14, 40, 22, gap=3, fs=13)
bw, bg_, bx0 = 72, 10, (360 - (3 * 72 + 2 * 10)) / 2
BX = lambda k: bx0 + k * (bw + bg_)
p = [g.all("off"), "".join(g.cell(2, k, "on") for k in range(3)), g.row_ring(2, sw=2),
     "".join(cell(BX(k), 148, bw, 46, GRID[2][k], "on", 22, "drop", t_search + 0.2 * k) for k in range(3)),
     f'<g class="fade" style="--d:{t_search + 0.8:.2f}s">{ptr_up(BX(0) + bw / 2, 198, "low")}{ptr_up(BX(2) + bw / 2, 198, "high")}</g>',
     f'<g class="pop" style="--d:{t_mid:.2f}s">{ptr_down(BX(1) + bw / 2, 144, "mid")}{ring(BX(1), 148, bw, 46)}</g>',
     cell(BX(1), 148, bw, 46, 27, "hit", 22, "pop", t_found),
     panel(40, 240, 280, 46, t_looks, inner=txt(180, 269, "2 row looks + 1 cell look", 15, LIME, bold=True))]
figs["SearchTheRow"] = "\n".join(p)

# ---------- rung 2 cost ----------
c = card("Two searches, at most fourteen looks.")
t_row, t_cell, t_14, t_loops, t_one = (at(c, "finding the row"), at(c, "Searching inside"), at(c, "That is fourteen"),
                                       at(c, "two loops"), at(c, "Could one"))


def looks_row(x, t, label):
    """A label, then one tick per look, popping in one after another."""
    out = [panel(x, 44, 164, 92, t, inner=txt(x + 82, 68, label, 14, MUT))]
    for k in range(7):
        out.append(f'<rect class="pop" style="--d:{t + 0.5 + 0.17 * k:.2f}s" x="{x + 12 + k * 20.5:g}" y="80" width="17" height="24" rx="4" fill="{LIME}"/>')
    out.append(txt(x + 82, 126, "≤ 7 looks", 16, LIME, cls="fade", d=t + 1.7, bold=True))
    return "".join(out)


p = [txt(180, 28, "100 rows × 100 columns", 15, LW, cls="fade", d=0.3, bold=True),
     looks_row(10, t_row, "find the row"), looks_row(186, t_cell, "search the row"),
     txt(180, 164, "≤ 14 looks, not 10,000", 20, LIME, cls="pop", d=t_14, bold=True)]
for k, lab in enumerate(["loop 1: top, bottom", "loop 2: low, high"]):
    p.append(panel(10 + k * 176, 186, 164, 40, t_loops + 0.4 * k, inner=txt(92 + k * 176, 211, lab, 13, LW, bold=True, code=True)))
p.append(caption("Could one search do it all?", t_one, y=270))
figs["TwoCost"] = "\n".join(p)

# ---------- rung 3: one sorted line ----------
c = card("The grid is one long sorted line.")
t_read, t_each, t_keep, t_whole, t_spots = (at(c, "row by row"), at(c, "Each row starts"), at(c, "keep going"),
                                            at(c, "whole grid"), at(c, "with spots"))
g = Grid(108, 14, 44, 28, fs=15)
LY = 204
p = ["".join(g.cell(r, k, "on" if r % 2 == 0 else "alt") for r in range(ROWS) for k in range(COLS))]
step = max(0.55, (t_each - t_read) / 4)
for r in range(ROWS):
    t = t_read + step * r
    seg = "".join(line_cell(r * COLS + k, LY) for k in range(COLS))
    dx = g.x(1) + g.w / 2 - LC(r * COLS + 1)
    p.append(f'<g class="fade" style="--d:{t:.2f}s">{walk(seg, [(t + 0.15, dx, g.y(r) - LY)])}</g>')
    p.append(seq(t, t + step, g.row_ring(r, sw=2.5)))
for r in range(1, ROWS):
    x = LX(r * COLS) - LGAP / 2
    d = t_each + 0.6 * (r - 1)
    p.append(f'<g class="pop" style="--d:{d:.2f}s"><path d="M{x:g} {LY - 6} v{34 + 12}" stroke="{LIME}" stroke-width="2.5" fill="none"/>'
             + txt(x, LY - 12, f"{FLAT[r * COLS - 1]}<{FLAT[r * COLS]}", 12, LIME, bold=True, code=True) + "</g>")
p.append(arrow(LX(0), LY + 50, LX(11) + LW_, LY + 50, t_keep))
p.append(spot_labels(LY + 70, t_spots))
p.append(caption("Spots 0 to 11, always going up.", t_spots + 0.6, y=294, fs=14))
figs["OneLine"] = "\n".join(p)

# ---------- spot -> cell ----------
c = card("A spot turns back into a cell.")
t_never, t_div, t_whole, t_left, t_seven, t_zero, t_holds = (
    at(c, "never build"), at(c, "divide the spot"), at(c, "whole part"), at(c, "left over"), at(c, "Spot seven"),
    at(c, "count from zero"), at(c, "cell holds"))
LY = 22
p = [f'<g class="up" style="--d:.3s">{"".join(line_cell(k, LY, h=30) for k in range(12))}</g>', spot_labels(LY + 46, 0.6)]
p.append(f'<g class="pop" style="--d:{t_seven:.2f}s">{ring(LX(7), LY, LW_, 30)}</g>')
p.append(panel(20, 80, 154, 52, t_div + 0.2, inner=txt(97, 102, "row", 13, MUT) + txt(97, 123, "spot // 3", 15, LW, bold=True, code=True)))
p.append(panel(186, 80, 154, 52, t_left, inner=txt(263, 102, "column", 13, MUT) + txt(263, 123, "spot % 3", 15, LW, bold=True, code=True)))
p.append(txt(97, 154, "7 // 3 = 2", 16, LIME, cls="pop", d=t_seven + 0.5, bold=True, code=True))
p.append(txt(263, 154, "7 % 3 = 1", 16, LIME, cls="pop", d=t_seven + 1.3, bold=True, code=True))
g = Grid(124, 184, 40, 24, gap=3, fs=14)
p.append(f'<g class="up" style="--d:{t_never:.2f}s">{g.all()}</g>')
p.append("".join(txt(g.x(k) + g.w / 2, g.y0 - 6, f"{k}", 12, MUT, cls="fade", d=t_zero) for k in range(COLS)))
p.append(txt(g.right + 8, g.y0 - 6, "column", 12, MUT, anchor="start", cls="fade", d=t_zero))
p.append("".join(txt(g.x0 - 10, g.y(r) + 17, f"row {r}", 12, MUT, anchor="end", cls="fade", d=t_zero) for r in range(ROWS)))
p.append(g.cell(2, 1, "hit", "pop", t_holds))
p.append(g.ring(2, 1, LIME, "pop", t_holds))
figs["SpotToCell"] = "\n".join(p)


# ---------- the walks, driven by solution.trace_one ----------
def one_walk(target, cues, final_t):
    """cues: per step (look, decide) times; the step's pointer and dimming happen at decide."""
    steps, ends, found = trace_one(GRID, target)
    assert len(cues) == len(steps)
    g = Grid(105, 30, 48, 26, gap=3, fs=14)
    LY, STEP = 180, LW_ + LGAP
    parts = [txt(180, 20, f"looking for {target}", 15, LW, cls="fade", d=0.2, bold=True),
             g.all(), "".join(line_cell(k, LY, "on") for k in range(12)), spot_labels(LY + 46)]
    low, high = 0, 11
    low_hops, high_hops, st_text, st_t, st_f = [], [], [], [], []
    for n, (lo, mid, hi, r, col, move) in enumerate(steps):
        assert (lo, hi) == (low, high)
        look, decide = cues[n]
        end = cues[n + 1][0] - 0.2 if n + 1 < len(steps) else 99
        rings = g.ring(r, col, LIME) + ring(LX(mid), LY, LW_, 34, LIME, sw=3)
        parts.append(seq(look, end if move != "hit" else 99, rings))
        st_text.append(f"spot {mid} → row {r}, col {col} → {GRID[r][col]}")
        st_t.append(look); st_f.append(LW)
        if move == "hit":
            parts.append(g.cell(r, col, "hit", "pop", decide))
            parts.append(line_cell(mid, LY, "hit", cls="pop", d=decide))
            parts.append(ring(LX(mid), LY, LW_, 34, LIME, sw=3, cls="pop", d=decide))
            break
        if move == "low":
            drop, nl, nh = range(low, mid + 1), mid + 1, high
            st_text.append(f"{GRID[r][col]} < {target}: low → spot {nl}")
            low_hops.append((decide, (low - nl) * STEP, 0))
        else:
            drop, nl, nh = range(mid, high + 1), low, mid - 1
            st_text.append(f"{GRID[r][col]} > {target}: high → spot {nh}")
            high_hops.append((decide, (high - nh) * STEP, 0))
        st_t.append(decide); st_f.append(LW)
        for k in drop:
            parts.append(g.cell(k // COLS, k % COLS, "off", "fade", decide))
            parts.append(line_cell(k, LY, "off", cls="fade", d=decide))
        low, high = nl, nh
    assert (low, high) == ends
    parts.append(walk(ptr_up(LC(low), LY + 52, "low"), low_hops))
    parts.append(walk(ptr_down(LC(high), LY - 5, "high"), high_hops))
    st_text.append(f"{target} is in the grid: true ✓" if found else "low passed high: false ✗")
    st_t.append(final_t); st_f.append(LIME if found else CORAL)
    parts.append(f'<rect class="fade" style="--d:.3s" x="20" y="266" width="320" height="30" rx="10" fill="{P}"/>')
    parts.append(swap_text(180, 286, st_text, st_t, fs=14, fills=st_f))
    return "\n".join(parts)


c = card("Four looks find twenty seven.")
cues = [(at(c, "middle is spot"), at(c, "too small", 0, 1) + 0.6),
        (at(c, "Spot eight"), at(c, "Too big") + 0.6),
        (at(c, "Spot six"), at(c, "Too small", 0, 2) + 0.6),
        (at(c, "Spot seven"), at(c, "Found"))]
figs["Walk"] = one_walk(T27, cues, at(c, "answer is true"))

c = card("A missing number empties the line.")
cues = [(at(c, "Spot five"), at(c, "low moves")),
        (at(c, "Spot eight"), at(c, "high moves")),
        (at(c, "Spot six holds"), at(c, "high moves", 0, 2))]
figs["WalkMissing"] = one_walk(T20, cues, at(c, "Low has passed"))

# ---------- the code: solution.search_matrix, line for line ----------
src = inspect.getsource(solution.search_matrix).splitlines()
i0 = next(i for i, l in enumerate(src) if l.strip().startswith("rows, cols"))
lines = [l[4:] for l in src[i0:]]
assert len(lines) == 12 and lines[0] == "rows, cols = len(matrix), len(matrix[0])" and lines[-1] == "return False", lines
KW = re.compile(r"\b(while|if|else|return)\b")
CODE = []
for l in lines:
    ind = (len(l) - len(l.lstrip())) // 4
    text = l.strip()
    parts_, pos = [], 0
    for m in KW.finditer(text):
        if m.start() > pos:
            parts_.append((text[pos:m.start()], LW))
        parts_.append((m.group(0), LIME))
        pos = m.end()
    if pos < len(text):
        parts_.append((text[pos:], LW))
    assert "".join(t for t, _ in parts_) == text
    CODE.append((ind, parts_))
c = card("One loop over the whole line.")
cues9 = [((0, 0), at(c, "Count the")), ((1, 1), at(c, "Low starts")), ((2, 4), at(c, "Find the middle")),
         ((5, 6), at(c, "If the cell")), ((7, 8), at(c, "too small")), ((9, 10), at(c, "too big")),
         ((11, 11), at(c, "When low"))]
Y0, LH = 8, 20
out = [f'<rect x="8" y="{Y0}" width="344" height="{len(CODE) * LH + 30}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
       f'<circle cx="26" cy="{Y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{Y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{Y0 + 14}" r="4" fill="{LIME}"/>']
for k, ((a, b), t) in enumerate(cues9):
    y = Y0 + 42 + a * LH - 15
    rect = f'<rect x="12" y="{y}" width="336" height="{(b - a + 1) * LH - 1}" rx="4" fill="{MID}"/>'
    out.append(seq(t, cues9[k + 1][1] - 0.2 if k + 1 < len(cues9) else 99, rect))
for i, (ind, parts_) in enumerate(CODE):
    spans = "".join(f'<tspan fill="{col}">{esc(t)}</tspan>' for t, col in parts_)
    out.append(f'<text class="fade code" style="--d:{0.2 + 0.07 * i:.2f}s" x="{20 + 16 * ind}" y="{Y0 + 42 + i * LH}" '
               f'font-size="13" fill="{LW}">{spans}</text>')
figs["Code"] = "\n".join(out)

# ---------- the cost: old against new ----------
c = card("Ten thousand looks become fourteen.")
t_scan, t_two, t_one, t_gain = at(c, "Reading every"), at(c, "Two searches"), at(c, "One search"), at(c, "you gain")
p = [txt(180, 26, "100 × 100 grid", 15, LW, cls="fade", d=0.2, bold=True)]
for k, (lab, t, width, col, val) in enumerate([
        ("read every cell", t_scan, 328, CORAL, "up to 10,000 looks"),
        ("find the row, then the cell", t_two, 3, LIME, "at most 14 looks"),
        ("one search over the line", t_one, 3, LIME, "at most 14 looks")]):
    y = 56 + k * 68
    p.append(txt(16, y, lab, 14, MUT, anchor="start", cls="fade", d=t))
    p.append(f'<rect class="grow" style="--d:{t + 0.2:.2f}s" x="16" y="{y + 8}" width="{width}" height="20" rx="{min(5, width / 2):g}" fill="{col}"/>')
    if width > 100:
        p.append(txt(344, y + 48, val, 15, col, anchor="end", cls="fade", d=t + 1.0, bold=True))
    else:
        p.append(txt(28, y + 23, val, 15, col, anchor="start", cls="fade", d=t + 0.8, bold=True))
p.append(panel(40, 244, 280, 34, t_gain, inner=txt(180, 266, "same looks, simpler code", 15, LIME, bold=True)))
p.append(txt(180, 294, "bars to scale: 14 is a sliver", 12, MUT, cls="fade", d=t_gain + 0.4))
figs["Cost"] = "\n".join(p)

# ---------- watch out: dividing by rows ----------
c = card("Divide by the columns, not the rows.")
t_grid, t_four, t_spot, t_cell, t_crash, t_square = (
    at(c, "Our grid"), at(c, "Divide by four"), at(c, "spot three"), at(c, "That cell"), at(c, "crashes"),
    at(c, "square grid"))
g = Grid(52, 26, 52, 28, fs=15)
p = [f'<g class="up" style="--d:{t_grid:.2f}s">{g.all()}</g>',
     txt((g.x0 + g.right) / 2, 16, "4 rows, 3 columns", 13, MUT, cls="fade", d=t_grid)]
gx = g.x(3)
p.append(f'<g class="pop" style="--d:{t_spot:.2f}s"><rect x="{gx:g}" y="{g.y(0)}" width="{g.w}" height="{g.h}" rx="5" fill="none" '
         f'stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>' + txt(gx + g.w / 2, g.y(0) + 20, "?", 18, CORAL, bold=True) + "</g>")
p.append(txt(gx + g.w / 2, g.y(0) - 8, "column 3", 12, CORAL, cls="fade", d=t_spot, bold=True))
p.append(txt(gx + 2, g.y(1) + 20, "no such cell", 13, CORAL, anchor="start", cls="shake", d=t_cell, bold=True))
p.append(g.ring(1, 0, LIME, "pop", t_four + 0.3))
p.append(panel(8, 160, 344, 38, t_four, inner=txt(180, 184, "spot 3, 3 columns: row 1, col 0 ✓", 13, LIME, bold=True, code=True)))
p.append(panel(8, 204, 344, 38, t_spot, inner=txt(180, 228, "spot 3, 4 rows: row 0, col 3 ✗", 13, CORAL, bold=True, code=True)))
p.append(txt(180, 264, "looking for 12: crash", 15, CORAL, cls="pop", d=t_crash, bold=True))
p.append(txt(180, 288, "square grid: both counts match, bug hides", 13, MUT, cls="fade", d=t_square))
figs["WatchOut"] = "\n".join(p)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if NARRATED else "(estimated timings)")
