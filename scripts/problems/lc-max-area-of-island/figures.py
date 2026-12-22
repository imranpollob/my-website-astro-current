"""Generate the lc-max-area-of-island short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-max-area-of-island/figures.py src/components/shorts/figures/lc-max-area-of-island
Walk timings come from public/shorts/lc-max-area-of-island/audio/manifest.json when it exists;
before narration they are estimated from word positions.
An optional second argument is a draft YAML to read in place of the one in src/content/shorts.

How cells look, on every card: land is a light cell with 1, water a mid cell with 0.
A visit mark never replaces the value: the cell being measured turns lime,
and a seen cell is dark with a lime border.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (area_from, max_area, max_area_every_cell, max_area_late_mark, max_area_recursive,  # noqa: E402
                      measure, recursion_trace, scan_trace, stack_trace, visits_every_cell)

OUT = sys.argv[1]
SLUG = "lc-max-area-of-island"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example and everything the figures claim about it ----------
GRID = [[int(ch) for ch in row] for row in ["111001", "000101", "101110", "100100", "110011"]]
ROWS, COLS = len(GRID), len(GRID[0])
assert max_area(GRID) == max_area_recursive(GRID) == max_area_every_cell(GRID) == 5
ISLANDS, BESTS = scan_trace(GRID)
STARTS = [s for s, _ in ISLANDS]
ORDERS = [o for _, o in ISLANDS]
AREAS = [len(o) for o in ORDERS]
assert AREAS == [3, 2, 5, 4, 2] and BESTS == [3, 3, 5, 5, 5]
assert STARTS == [(0, 0), (0, 5), (1, 3), (2, 0), (4, 4)]
PLUS = ORDERS[2]
A, B, C_, D, E = (1, 3), (2, 3), (3, 3), (2, 4), (2, 2)
NAMES = {A: "a", B: "b", C_: "c", D: "d", E: "e"}
assert sorted(PLUS) == sorted(NAMES)
LAND = sum(map(sum, GRID))
VISITS = visits_every_cell(GRID)
assert LAND == 16 and VISITS == sum(a * a for a in AREAS) == 58
FULL = [[1] * 50 for _ in range(50)]
FULL_VISITS, FULL_CELLS = 2500 * 2500, 2500
assert FULL_VISITS == 6_250_000 and measure(FULL, set(), 0, 0) == FULL_CELLS
TOUCHES = [((0, 2), (1, 3)), ((1, 5), (2, 4)), ((3, 3), (4, 4))]
assert AREAS[0] + AREAS[1] + AREAS[2] + AREAS[4] == 12
CALLS = recursion_trace(GRID, *A)
assert [(e[0], e[1]) for e in CALLS] == [("call", A), ("call", B), ("call", C_), ("return", C_), ("call", D), ("return", D),
                                         ("call", E), ("return", E), ("return", B), ("return", A)]
assert [e[3] for e in CALLS if e[0] == "return"] == [1, 1, 1, 4, 5] and area_from(GRID, set(), *A) == 5
STACK = stack_trace(GRID, *A)
assert [(s[0], s[1], s[3]) for s in STACK] == [(A, [B], 1), (B, [C_, D, E], 2), (E, [], 3), (D, [], 4), (C_, [], 5)]
SQUARE = [[1, 1], [1, 1]]
LATE = stack_trace(SQUARE, 0, 0, late=True)
assert max_area(SQUARE) == 4 and max_area_late_mark(SQUARE) == 5 and len(LATE) == 5

# ---------- narration timings ----------
YAML_PATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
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


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    return ws[-1][1]


# ---------- helpers (from the two-pointers and island templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=False, code=False):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cl}"' if cl else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(str(s))}</text>'


def caption(text, d, y=284, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 344, text
    return txt(180, y, text, fs, color, cls="fade", d=d, bold=True)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def show(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=3, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}{extra}/>'


def panel(x, y, w, h, d=0.1):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", code=False):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        if v == "":
            continue
        f = final_fill if (last and final_fill) else fill
        el = txt(x, y, v, fs, f, anchor, cls="fade", d=t, bold=True, code=code)
        if not last:
            el = g("out", max(t + 0.05, times[k + 1] - 0.3), el)
        parts.append(el)
    return "\n".join(parts)


def status(texts, times, y=244, h=40, fs=14, final_fill=LIME):
    for t in texts:
        assert len(t) * fs * 0.55 < 322, t
    return panel(12, y, 336, h) + "\n" + swap_text(180, y + h / 2 + fs * 0.36, texts, times, fs=fs, final_fill=final_fill)


def walk(inner, hops):
    """hops: (delay, dx, dy) in time order, each the offset before that hop; inner is drawn at the last position."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def cross(cx, cy, d, r=9):
    return g("pop", d, f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{CORAL}"/>'
             f'<path d="M{cx - r / 2.4:g} {cy - r / 2.4:g} L{cx + r / 2.4:g} {cy + r / 2.4:g} M{cx + r / 2.4:g} {cy - r / 2.4:g} L{cx - r / 2.4:g} {cy + r / 2.4:g}" '
             f'stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')


class Grid:
    """The map drawn with its top left corner at (x0, y0). rows and cols choose a crop."""
    def __init__(self, x0, y0, s=36, pitch=42, grid=GRID, r0=0, c0=0, rows=None, cols=None, fs=15):
        self.x0, self.y0, self.s, self.p, self.grid, self.r0, self.c0, self.fs = x0, y0, s, pitch, grid, r0, c0, fs
        self.rows = rows or len(grid)
        self.cols = cols or len(grid[0])

    def xy(self, cell):
        r, c = cell
        return self.x0 + (c - self.c0) * self.p, self.y0 + (r - self.r0) * self.p

    def ctr(self, cell):
        x, y = self.xy(cell)
        return x + self.s / 2, y + self.s / 2

    def cells(self):
        return [(r, c) for r in range(self.r0, self.r0 + self.rows) for c in range(self.c0, self.c0 + self.cols)]

    def draw(self, cell, state):
        """state: land, water, now (being measured), seen, bad."""
        x, y = self.xy(cell)
        v = self.grid[cell[0]][cell[1]]
        fill, ink, stroke = {"land": (LW, G, None), "water": (MID, MUT, None), "now": (LIME, G, None),
                             "seen": (G, LIME, LIME), "bad": (CORAL, INK, None)}[state]
        if stroke:
            body = rect(x + 1.5, y + 1.5, self.s - 3, self.s - 3, fill, 5, stroke, 3)
        else:
            body = rect(x, y, self.s, self.s, fill)
        return body + txt(x + self.s / 2, y + self.s / 2 + self.fs * 0.36, v, self.fs, ink, bold=True, code=True)

    def base(self):
        return "\n".join(self.draw(cell, "land" if self.grid[cell[0]][cell[1]] else "water") for cell in self.cells())

    def marked(self, cell, t_now, t_seen):
        """The cell turns lime at t_now and becomes seen at t_seen."""
        return show(self.draw(cell, "now"), t_now, t_seen) + show(self.draw(cell, "seen"), t_seen)

    def ring(self, cell, color=LIME, w=3):
        x, y = self.xy(cell)
        return rect(x - 4, y - 4, self.s + 8, self.s + 8, "none", 9, color, w)

    def walker(self, path, times, color=LW):
        """A ring that sits on path[0] and arrives at path[k] at times[k - 1]."""
        hops = [(times[k - 1], (path[k - 1][1] - path[k][1]) * self.p, (path[k - 1][0] - path[k][0]) * self.p)
                for k in range(1, len(path))]
        return walk(self.ring(path[-1], color), hops)


def seen_legend(x, y, d):
    return show(rect(x, y, 18, 18, G, 4, LIME, 3) + txt(x + 24, y + 14, "seen", 13, LIME, "start"), d)


def counter(x, y, w, label, values, times, fs=30, final_fill=LIME, d=0.2):
    return (panel(x, y, w, 76, d) + "\n" + txt(x + w / 2, y + 22, label, 13, MUT, cls="fade", d=d)
            + "\n" + swap_text(x + w / 2, y + 62, values, times, fs=fs, final_fill=final_fill, code=True))


figs = {}

# ============================================================ Cover
gr = Grid(57, 16)
cov = [gr.base()]
for k, cell in enumerate(PLUS):
    cov.append(g("pop", 0.5 + 0.18 * k, gr.draw(cell, "now")))
cov.append(g("pop", 1.6, rect(70, 240, 220, 40, P, 12, LIME, 2) + txt(180, 267, "biggest area: 5", 19, LIME, bold=True)))
figs["Cover"] = "\n".join(cov)

# ============================================================ Card 2: the map
C = card("Find the biggest")
gr = Grid(14, 34)
t_one, t_zero, t_touch = at(C, "each one is land"), at(C, "each zero is water"), at(C, "land that touches")
t_area = at(C, "its area is")
t_k = [at(C, "of three two", 1), at(C, "three two five", 1), at(C, "two five four", 1), at(C, "five four and", 1), at(C, "four and two", 2)]
t_ans = at(C, "so the answer")
tm = [gr.base()]
tm.append(show(rect(14, 6, 18, 18, LW, 4) + txt(23, 20, "1", 13, G, code=True, bold=True) + txt(38, 20, "land", 13, MUT, "start"), t_one))
tm.append(show(rect(96, 6, 18, 18, MID, 4) + txt(105, 20, "0", 13, MUT, code=True) + txt(120, 20, "water", 13, MUT, "start"), t_zero))
bridges = ""
for n in ((1, 3), (3, 3), (2, 2), (2, 4)):
    (px, py), (qx, qy) = gr.ctr((2, 3)), gr.ctr(n)
    bw, bh = (12, 16) if py == qy else (16, 12)
    bridges += rect((px + qx) / 2 - bw / 2, (py + qy) / 2 - bh / 2, bw, bh, LIME, 2)
tm.append(g("out", t_area, g("fade", t_touch, gr.ring((2, 3), LIME) + bridges)))
tm.append(panel(272, 34, 76, 204, t_area))
tm.append(txt(310, 56, "areas", 13, MUT, cls="fade", d=t_area))
for k, order in enumerate(ORDERS):
    t_done = t_k[k + 1] if k < 4 else t_ans
    for cell in order:
        tm.append(show(gr.draw(cell, "now"), t_k[k], t_done))
        if k == 2:  # the biggest island lights again with the answer
            tm.append(show(gr.draw(cell, "now"), t_ans))
    y = 66 + k * 33
    tm.append(g("pop", t_k[k], rect(288, y, 44, 28, LW, 7) + txt(310, y + 20, AREAS[k], 16, G, bold=True, code=True)))
tm.append(g("pop", t_ans, rect(285, 66 + 2 * 33 - 3, 50, 34, "none", 9, LIME, 3)))
tm.append(g("pop", t_ans + 0.3, rect(96, 252, 168, 34, P, 10, LIME, 2) + txt(180, 275, "answer: 5", 17, LIME, bold=True)))
figs["TheMap"] = "\n".join(tm)

# ============================================================ Card 3: corners
C = card("A corner touch")
gr = Grid(14, 14, 34, 39, fs=14)
t_only, t_if, t_three, t_glue, t_twelve = (at(C, "only cells that"), at(C, "if corners counted"), at(C, "three corner touches"),
                                           at(C, "glue four"), at(C, "twelve cells"))
t_stays, t_none, t_zero = at(C, "here the answer stays"), at(C, "and on a map"), at(C, "the answer is zero")
co = [gr.base()]
merged = ORDERS[0] + ORDERS[1] + ORDERS[2] + ORDERS[4]
for cell in merged:
    co.append(show(gr.draw(cell, "bad"), t_glue, t_stays))
for k, (p, q) in enumerate(TOUCHES):
    (ax, ay), (bx, by) = gr.ctr(p), gr.ctr(q)
    t = t_three + 0.3 * k
    co.append(show(f'<line x1="{ax:g}" y1="{ay:g}" x2="{bx:g}" y2="{by:g}" stroke="{CORAL}" stroke-width="4" stroke-dasharray="4 4"/>'
                   f'<circle cx="{(ax + bx) / 2:g}" cy="{(ay + by) / 2:g}" r="7" fill="{CORAL}" stroke="{INK}" stroke-width="2"/>', t))
for cell in PLUS:
    co.append(show(gr.draw(cell, "now"), t_stays))
co.append(show(panel(254, 14, 94, 76, 0.1) + txt(301, 36, "side steps", 13, MUT) + txt(301, 72, "5 ✓", 26, LIME, bold=True, code=True), t_stays))
co.append(show(panel(254, 102, 94, 76, 0.1) + txt(301, 124, "with corners", 13, MUT) + txt(301, 160, "12 ✗", 26, CORAL, bold=True, code=True), t_twelve))
water = "".join(rect(100 + k * 28, 224 + j * 28, 24, 24, MID, 5) + txt(112 + k * 28, 241 + j * 28, 0, 12, MUT, code=True)
                for j in range(2) for k in range(3))
co.append(g("up", t_none, water))
co.append(show(txt(196, 248, "no land", 14, LW, "start", bold=True), t_none + 0.2))
co.append(show(txt(196, 272, "answer: 0", 16, LIME, "start", bold=True), t_zero))
figs["Corners"] = "\n".join(co)

# ============================================================ Card 4: the rules
C = card("At most fifty rows")
t_cells, t_val, t_water, t_fill, t_reach = (at(C, "that is at most"), at(C, "each cell holds"), at(C, "water surrounds"),
                                            at(C, "one island can fill"), at(C, "its area can reach"))
sx, sy, sw = 44, 46, 180
ru = [show(rect(sx - 12, sy - 12, sw + 24, sw + 24, MID, 14) , t_water)]
ru.append(g("pop", 0.2, rect(sx, sy, sw, sw, LW, 4)))
lines = "".join(f'M{sx + k * 9} {sy}v{sw}M{sx} {sy + k * 9}h{sw}' for k in range(1, 20))
ru.append(show(f'<path d="{lines}" stroke="{MUT}" stroke-width="1" fill="none"/>', 0.3))
ru.append(show(rect(sx, sy, sw, sw, LIME, 4), t_fill))
ru.append(show(txt(sx + sw / 2, sy + sw / 2 + 6, "all land", 18, G, bold=True), t_fill + 0.2))
ru.append(txt(sx + sw / 2, sy - 20, "up to 50 columns", 13, MUT, cls="fade", d=0.3))
ru.append(f'<text class="fade" style="--d:0.3s" transform="translate({sx - 20} {sy + sw / 2}) rotate(-90)" font-size="13" fill="{MUT}" text-anchor="middle" x="0" y="0">up to 50 rows</text>')
ru.append(show(txt(sx + sw / 2, sy + sw + 30, "water on every side", 13, MUT), t_water + 0.2))
ru.append(show(panel(250, 34, 100, 66, 0.1) + txt(300, 66, "2,500", 24, LW, bold=True, code=True) + txt(300, 88, "cells at most", 13, MUT), t_cells))
ru.append(g("pop", t_val, rect(256, 118, 40, 36, LW, 8) + txt(276, 142, 1, 18, G, bold=True, code=True)
            + rect(304, 118, 40, 36, MID, 8) + txt(324, 142, 0, 18, MUT, bold=True, code=True)))
ru.append(show(txt(300, 174, "numbers", 13, MUT), t_val + 0.2))
ru.append(show(rect(250, 196, 100, 66, P, 12, LIME, 2) + txt(300, 220, "biggest area", 13, LIME)
               + txt(300, 248, "2,500", 22, LIME, bold=True, code=True), t_reach))
figs["Rules"] = "\n".join(ru)

# ============================================================ Card 5: the fog
C = card("How big is this")
gr = Grid(57, 20)
t_stand, t_see, t_bends, t_how, t_twice = (at(C, "stand on one"), at(C, "picture seeing"), at(C, "the island bends"),
                                           at(C, "how would you"), at(C, "none of them twice"))
start, up = (3, 3), (2, 3)
fog = [rect(*gr.xy(cell), gr.s, gr.s, P, 6, MID, 1.5) for cell in gr.cells()]
fog.append(show(gr.draw(start, "now"), t_stand))
fog.append(show(gr.ring(start, LW), t_stand))
for k, n in enumerate([(2, 3), (3, 4), (4, 3), (3, 2)]):
    fog.append(g("pop", t_see + 0.3 * k, gr.draw(n, "land" if GRID[n[0]][n[1]] else "water")))
for k, n in enumerate([(1, 3), (2, 4), (2, 2)]):
    x, y = gr.ctr(n)
    fog.append(g("pop", t_bends + 0.35 * k, gr.ring(n, LIME, 2) + txt(x, y + 7, "?", 20, LIME, bold=True)))
(ax, ay), (bx, by) = gr.ctr(start), gr.ctr(up)
fog.append(show(txt(180, 250, "one step shows one more piece", 13, MUT), t_how, t_twice))
fog.append(caption("Reach all of it. Count each cell once.", t_twice, y=270))
figs["Fog"] = "\n".join(fog)


# ============================================================ Card 6: what to carry
def shape(order, x, y, s=15, pitch=17, fill=LW):
    r0, c0 = min(r for r, _ in order), min(c for _, c in order)
    return "".join(rect(x + (c - c0) * pitch, y + (r - r0) * pitch, s, s, fill, 3) for r, c in order)


C = card("What must you carry")
t_im = at(C, "imagine the areas")
t_k = [at(C, "three then two", 0), at(C, "three then two", 2), at(C, "then five", 1), at(C, "then four", 1), at(C, "then two", 1, nth=2)]
t_no, t_what = at(C, "no island knows"), at(C, "what is the least")
ca = [txt(180, 24, "one island at a time", 13, MUT, cls="fade", d=t_im)]
slot = 70
for k, order in enumerate(ORDERS):
    cols = max(c for _, c in order) - min(c for _, c in order) + 1
    rows = max(r for r, _ in order) - min(r for r, _ in order) + 1
    cx = 40 + slot * k
    body = panel(cx - 32, 40, 64, 114, t_k[k]) + shape(order, cx - (cols * 17 - 2) / 2, 76 - (rows * 17 - 2) / 2)
    body += txt(cx, 140, AREAS[k], 22, LW, bold=True, code=True)
    ca.append(g("drop", t_k[k], g("fade", t_k[k], body)))
ca.append(show(f'<path d="M24 172 H330" stroke="{MUT}" stroke-width="2" fill="none" stroke-linecap="round"/>'
               f'<path d="M322 166 l9 6 l-9 6" stroke="{MUT}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>', t_k[1]))
ca.append(g("pop", t_what, rect(132, 190, 96, 66, P, 14, LIME, 3) + txt(180, 236, "?", 36, LIME, bold=True, code=True)))
ca.append(caption("What do you keep?", t_what + 0.4, y=282))
figs["Carry"] = "\n".join(ca)

# ============================================================ Card 8: the obvious way
C = card("Measure from every")
gr = Grid(14, 24)
t_go, t_each, t_keep, t_watch, t_again = (at(C, "go over every"), at(C, "at each land"), at(C, "keep the biggest"),
                                          at(C, "watch the plus"), at(C, "it gets measured"))
ev = [gr.base()]
ev.append(g("out", t_watch - 0.2, g("fade", t_go, gr.walker([(0, c) for c in range(6)], [t_go + 0.3 * k for k in range(1, 6)]))))
STARTS5 = sorted(PLUS)
ROUND = 0.95  # five walks must fit inside the narration
t_r = [t_watch + 0.3 + ROUND * k for k in range(5)]
for k, s in enumerate(STARTS5):
    order = [st[0] for st in stack_trace(GRID, *s)]
    assert sorted(order) == STARTS5
    t = t_r[k]
    end = t + ROUND - 0.1 if k < 4 else None
    for j, cell in enumerate(order):
        ev.append(show(gr.draw(cell, "now"), t + 0.1 * j, end))
    ev.append(show(gr.ring(s, CORAL, 4), t, end))
assert 5 * len(STARTS5) == 25 and t_r[-1] + 0.9 < end_of(C) + 2.0  # the player moves on 3s after the last word
# one counter value per walk keeps the number readable
ev.append(counter(272, 24, 76, "walks", ["0", "1", "2", "3", "4", "5"], [0.2] + t_r, final_fill=CORAL))
ev.append(counter(272, 112, 76, "visits", ["0", "5", "10", "15", "20", "25"], [0.2] + [t + 0.5 for t in t_r], final_fill=CORAL))
ev.append(status(["", "from each land cell, walk its island", "keep the biggest count", "the plus: 5 cells", "walk it again from each cell",
                  "same island, measured 5 times"],
                 [0.2, t_each, t_keep, t_watch, t_again, t_r[4] + 0.6], final_fill=CORAL))
figs["EveryCell"] = "\n".join(ev)

# ============================================================ Card 9: the obvious way, its cost
C = card("One island gets counted")
t_16, t_58, t_all, t_each, t_six = (at(C, "sixteen land cells"), at(C, "fifty eight"), at(C, "on a map that"),
                                    at(C, "each of two thousand"), at(C, "over six million"))
W = 318
ec = [txt(16, 22, "this map", 14, LW, "start", "fade", 0.2, True)]
x = 16
for k, a in enumerate(AREAS):
    part = f"{a}×{a}" + (" +" if k < 4 else f" = {VISITS}")
    ec.append(txt(x, 46, part, 15, CORAL if k == 2 else LW, "start", "fade", t_58 - 1.0 + 0.25 * k, True, True))
    x += (len(part) + 1) * 9
assert x < 360
u = W / VISITS
ec.append(show(txt(16, 70, "land cells", 13, MUT, "start"), t_16))
ec.append(f'<rect class="grow" style="--d:{t_16:.2f}s" x="16" y="76" width="{LAND * u:.1f}" height="18" rx="4" fill="{LIME}"/>')
ec.append(show(txt(24 + LAND * u, 90, LAND, 15, LIME, "start", bold=True, code=True), t_16 + 0.3))
ec.append(show(txt(16, 114, "cells visited", 13, MUT, "start"), t_58))
ec.append(f'<rect class="grow" style="--d:{t_58:.2f}s" x="16" y="120" width="{VISITS * u:.1f}" height="18" rx="4" fill="{CORAL}"/>')
ec.append(show(txt(16 + VISITS * u - 8, 134, VISITS, 15, INK, "end", bold=True, code=True), t_58 + 0.5))
ec.append(show(f'<line x1="16" y1="152" x2="344" y2="152" stroke="{MID}" stroke-width="2"/>' + txt(16, 174, "50 × 50, all land", 14, LW, "start", bold=True), t_all))
ec.append(show(txt(16, 196, "land cells", 13, MUT, "start"), t_each))
ec.append(f'<rect class="fade" style="--d:{t_each:.2f}s" x="16" y="202" width="1" height="18" fill="{LIME}"/>')
ec.append(show(txt(24, 216, "2,500", 15, LIME, "start", bold=True, code=True) + txt(344, 216, "to scale: under 1 pixel", 12, MUT, "end"), t_each + 0.2))
ec.append(show(txt(16, 244, "cells visited: 2,500 × 2,500", 13, MUT, "start"), t_each + 0.6))
ec.append(f'<rect class="grow" style="--d:{t_six:.2f}s" x="16" y="252" width="{W}" height="24" rx="5" fill="{CORAL}"/>')
ec.append(show(txt(175, 270, "6,250,000", 16, INK, bold=True, code=True), t_six + 0.5))
figs["EveryCost"] = "\n".join(ec)

# ============================================================ Card 10: the key idea
C = card("Measure each island once")
gr = Grid(14, 24)
t_pat, t_flood, t_count, t_mark, t_skips, t_twice = (at(C, "this is the island"), at(C, "flood out from"), at(C, "counting as you"),
                                                     at(C, "mark every cell"), at(C, "the scan then skips"), at(C, "measured twice"))
ki = [gr.base()]
t_c = [t_flood + 0.45 * k for k in range(5)]
ki.append(show(gr.ring(A, LW), t_flood, t_mark))
for k, cell in enumerate(PLUS):
    ki.append(gr.marked(cell, t_c[k], max(t_mark, t_c[-1] + 0.4) + 0.08 * k))
scan_path = [(2, 2), (2, 3), (2, 4)]
ki.append(show(gr.walker(scan_path, [t_skips + 0.8, t_skips + 1.6]), t_skips))
ki.append(counter(272, 24, 76, "area", ["0", "1", "2", "3", "4", "5"], [0.2] + t_c))
ki.append(seen_legend(280, 120, t_mark))
ki.append(show(txt(310, 170, "skip", 18, LIME, bold=True), t_skips + 0.2))
ki.append(status(["", "flood from one land cell", "count each cell reached", "mark it seen", "the scan skips seen cells", "each island: measured once"],
                 [0.2, t_flood, t_count, t_mark, t_skips, t_twice - 0.3]))
figs["KeyIdea"] = "\n".join(ki)

# ============================================================ Card 11: why one measurement is enough
C = card("One measurement covers")
gr = Grid(14, 14)
t_every, t_one, t_side, t_water, t_corner, t_so = (at(C, "every cell of"), at(C, "one walk is enough"), at(C, "the flood follows"),
                                                   at(C, "it stops at water"), at(C, "ignores corners"), at(C, "so it counts"))
wo = [gr.base()]
for k, cell in enumerate(PLUS):
    wo.append(g("pop", 0.3 + 0.1 * k, gr.draw(cell, "now")))
# lines from each starting cell to the one answer they share
bx, by = 312, 90
for k, cell in enumerate(sorted(PLUS)):
    cx, cy = gr.ctr(cell)
    wo.append(show(f'<line class="draw" style="--d:{t_every + 0.25 * k:.2f}s" pathLength="1" x1="{cx + 9:g}" y1="{cy - 9:g}" x2="{bx - 24}" y2="{by}" stroke="{LIME}" stroke-width="2"/>'
                   f'<circle cx="{cx + 9:g}" cy="{cy - 9:g}" r="3.5" fill="{G}"/>', t_every + 0.25 * k, t_side))
wo.append(g("pop", t_every + 0.6, rect(bx - 26, by - 24, 52, 48, P, 12, LIME, 3) + txt(bx, by + 10, 5, 28, LIME, bold=True, code=True)))
wo.append(show(txt(bx, by + 44, "from any", 12, MUT) + txt(bx, by + 60, "of its cells", 12, MUT), t_one))
# a bridge in each gap between linked cells: these are the sides the flood crosses
for p, q in [((1, 3), (2, 3)), ((3, 3), (2, 3)), ((2, 2), (2, 3)), ((2, 4), (2, 3))]:
    (px, py), (qx, qy) = gr.ctr(p), gr.ctr(q)
    mx, my = (px + qx) / 2, (py + qy) / 2
    bw, bh = (12, 16) if py == qy else (16, 12)
    wo.append(g("pop", t_side, rect(mx - bw / 2, my - bh / 2, bw, bh, LIME, 2)))
water = sorted({(r + dr, c + dc) for r, c in PLUS for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
                if 0 <= r + dr < ROWS and 0 <= c + dc < COLS and GRID[r + dr][c + dc] == 0})
assert len(water) == 8
for k, cell in enumerate(water):
    cx, cy = gr.ctr(cell)
    wo.append(cross(cx, cy, t_water + 0.08 * k))
for k, (p, q) in enumerate([((1, 3), (0, 2)), ((2, 4), (1, 5)), ((3, 3), (4, 4))]):
    (ax, ay), (qx, qy) = gr.ctr(p), gr.ctr(q)
    t = t_corner + 0.2 * k
    wo.append(show(gr.ring(q, CORAL) + f'<line x1="{ax:g}" y1="{ay:g}" x2="{qx:g}" y2="{qy:g}" stroke="{CORAL}" stroke-width="3.5" stroke-dasharray="4 4"/>', t))
    wo.append(cross((ax + qx) / 2, (ay + qy) / 2, t + 0.2, 8))
wo.append(txt(180, 246, "stops at water, ignores corners", 13, MUT, cls="fade", d=t_water))
wo.append(caption("One flood: one island, all of it.", t_so, y=278))
figs["WhyOnce"] = "\n".join(wo)


# ============================================================ the plus island, close up
def plus_crop(x0, y0, s=46, pitch=52):
    return Grid(x0, y0, s, pitch, r0=1, c0=2, rows=3, cols=3, fs=17)


def letter(gr, cell, fill=G):
    x, y = gr.xy(cell)
    return txt(x + 9, y + 14, NAMES[cell], 13, fill, bold=True)


# ============================================================ Card 12: the reports coming back
C = card("Each cell adds one")
gr = plus_crop(10, 34)
t_start, t_below = at(C, "start at the top"), at(C, "it asks the cell")
t_three, t_nowhere, t_one = at(C, "asks its three"), at(C, "has nowhere new"), at(C, "so each reports")
t_four, t_five = at(C, "reports four"), at(C, "reports five")
pos = {A: (260, 40), B: (260, 112), C_: (204, 190), D: (260, 190), E: (316, 190)}
# the three neighbours are asked in turn: c, d, e
t_call = {A: t_start, B: t_below + 0.3, C_: t_three, D: t_three + 0.8, E: t_three + 1.6}
t_ret = {C_: t_one, D: t_one + 0.3, E: t_one + 0.6, B: t_four - 0.2, A: t_five - 0.2}
assert t_call[E] < t_one
rb = [gr.base()] + [letter(gr, c) for c in NAMES]
for cell in (A, B, C_, D, E):
    rb.append(show(gr.draw(cell, "now") + letter(gr, cell), t_call[cell], t_ret[cell]))
    rb.append(show(gr.draw(cell, "seen") + letter(gr, cell, LIME), t_ret[cell]))
parent = {B: A, C_: B, D: B, E: B}
for kid, par in parent.items():
    (px, py), (kx, ky) = pos[par], pos[kid]
    rb.append(f'<line class="draw" style="--d:{t_call[kid] - 0.2:.2f}s" pathLength="1" x1="{px}" y1="{py}" x2="{kx}" y2="{ky}" stroke="{MUT}" stroke-width="3"/>')
for cell, (x, y) in pos.items():
    node = f'<circle cx="{x}" cy="{y}" r="17" fill="{LW}"/>' + txt(x, y + 6, NAMES[cell], 16, G, bold=True)
    rb.append(g("pop", t_call[cell], node))
    rb.append(show(f'<circle cx="{x}" cy="{y}" r="17" fill="{LIME}"/>' + txt(x, y + 6, NAMES[cell], 16, G, bold=True), t_ret[cell]))


def report(x, y, v, t):
    return g("pop", t, rect(x - 17, y - 13, 34, 26, P, 8, LIME, 2) + txt(x, y + 6, v, 16, LIME, bold=True, code=True))


rb.append(report(204, 226, 1, t_ret[C_]))
rb.append(report(260, 226, 1, t_ret[D]))
rb.append(report(316, 226, 1, t_ret[E]))
rb.append(report(296, 112, 4, t_ret[B]))
rb.append(report(296, 40, 5, t_ret[A]))
rb.append(txt(88, 22, "the plus island", 13, MUT, cls="fade", d=0.2))
rb.append(status(["", "a asks b, the cell below", "b asks c, d and e", "c, d, e: nothing new, report 1", "b: 1 + 1 + 1 + 1 = 4", "a: 1 + 4 = 5"],
                 [0.2, t_below, t_three, t_nowhere, t_ret[B], t_ret[A]], y=248))
figs["ReportBack"] = "\n".join(rb)


# ============================================================ Cards 13 and 14: the walk over the map
def reading(a, b):
    """The cells from a to b in reading order, both included."""
    i, j = a[0] * COLS + a[1], b[0] * COLS + b[1]
    return [divmod(k, COLS) for k in range(i, j + 1)]


def scan_hops(stops):
    """stops: (cell, arrival time). Returns the full path and the arrival times for every step between stops."""
    path, times = [stops[0][0]], []
    t_prev = stops[0][1]
    for cell, t in stops[1:]:
        seg = reading(path[-1], cell)[1:]
        span = min(0.22 * len(seg), max(0.1, t - t_prev - 0.1))
        for k, s in enumerate(seg):
            path.append(s)
            times.append(t - span + span * (k + 1) / len(seg))
        t_prev = t
    return path, times


STEP = 0.24


def measure_marks(gr, k, t0):
    """Island k lights cell by cell from t0, then turns seen. Returns (svg, cell times, done time)."""
    order = ORDERS[k]
    ts = [t0 + STEP * j for j in range(len(order))]
    done = ts[-1] + 0.6
    return "".join(gr.marked(cell, ts[j], done) for j, cell in enumerate(order)), ts, done


C = card("Scan, measure, keep")
gr = Grid(14, 24)
t_read, t_first, t_b3, t_next, t_small, t_stay = (at(C, "read the map"), at(C, "the first unseen"), at(C, "best becomes three"),
                                                  at(C, "next is an island"), at(C, "two is smaller"), at(C, "best stays three"))
t_plus, t_b5 = at(C, "then comes the plus"), at(C, "best jumps")
t_m = [t_first + 0.3, t_next + 0.2, t_plus + 0.3]
wk = [gr.base()]
area_v, area_t = ["0"], [0.2]
for k in range(3):
    body, ts, done = measure_marks(gr, k, t_m[k])
    wk.append(body)
    for j, t in enumerate(ts):
        area_v.append(str(j + 1))
        area_t.append(t)
assert t_m[0] + STEP * 2 < t_b3 + 0.4 and t_m[1] + STEP + 0.6 < t_plus
path, times = scan_hops([((0, 0), t_read), ((0, 5), t_m[1] - 0.15), ((1, 3), t_m[2] - 0.15)])
wk.append(g("fade", t_read, gr.walker(path, times)))
wk.append(counter(272, 24, 76, "area", area_v, area_t, fs=30, final_fill=LW))
t_best3 = max(t_b3, t_m[0] + STEP * 2 + 0.2)
t_best5 = max(t_b5, t_m[2] + STEP * 4 + 0.2)
wk.append(counter(272, 112, 76, "best", ["0", "3", "5"], [0.2, t_best3, t_best5]))
wk.append(seen_legend(280, 202, t_m[0] + 1.0))
wk.append(status(["", "read row by row", "unseen land: measure it", "area 3 > 0, best = 3", "another unseen island",
                  "area 2 < 3, best stays 3", "the plus: measure it", "area 5 > 3, best = 5"],
                 [0.2, t_read, t_first, t_best3, t_next, t_small, t_plus, t_best5]))
figs["WalkRise"] = "\n".join(wk)

C = card("Smaller islands leave")
gr = Grid(14, 24)
t_next, t_less, t_again, t_skip, t_last, t_all, t_ans = (at(C, "next an l"), at(C, "four is less"), at(C, "then the scan meets"),
                                                         at(C, "those cells are"), at(C, "the last island"), at(C, "all the land"), at(C, "the answer is five"))
wh = [gr.base()]
for k in range(3):
    wh.append("".join(gr.draw(cell, "seen") for cell in ORDERS[k]))
area_v, area_t = ["5"], [0.2]
t_m4, t_m5 = t_next + 0.5, t_last + 0.3
for k, t0 in ((3, t_m4), (4, t_m5)):
    body, ts, done = measure_marks(gr, k, t0)
    wh.append(body)
    for j, t in enumerate(ts):
        area_v.append(str(j + 1))
        area_t.append(t)
assert t_m4 + STEP * 3 + 0.6 < t_again + 0.5
path, times = scan_hops([((1, 4), 0.2), ((2, 0), t_m4 - 0.15), ((2, 2), t_again + 0.6), ((2, 3), t_skip), ((2, 4), t_skip + 0.45),
                         ((4, 4), t_m5 - 0.15)])
wh.append(g("out", t_ans, gr.walker(path, times)))
# one dashed outline round the three seen cells the scan meets in that row
(lx_, ly_), (rx_, _) = gr.xy((2, 2)), gr.xy((2, 4))
wh.append(show(rect(lx_ - 3, ly_ - 3, rx_ + gr.s - lx_ + 6, gr.s + 6, "none", 8, LW, 2, ' stroke-dasharray="6 4"'), t_again + 0.6, t_last))
wh.append(counter(272, 24, 76, "area", area_v, area_t, fs=30, final_fill=LW))
wh.append(counter(272, 112, 76, "best", ["5"], [0.2]))
wh.append(seen_legend(280, 202, 0.3))
wh.append(g("pop", t_ans, "".join(rect(*gr.xy(cell), gr.s, gr.s, "none", 6, LW, 3.5) for cell in PLUS)))
wh.append(status(["", "an L shape: measure it", "area 4 < 5, best stays 5", "the scan meets the plus again", "seen: skip it",
                  "area 2 < 5, best stays 5", "all 16 land cells are seen", "answer: 5"],
                 [0.2, t_next, t_less, t_again, t_skip, t_m5 + 0.4, t_all, t_ans]))
figs["WalkHold"] = "\n".join(wh)

# ============================================================ Card 15: too deep
C = card("Calls can pile up")
t_rec, t_wait, t_all, t_pile, t_stop, t_err = (at(C, "those reports are"), at(C, "one call waiting"), at(C, "on a grid that"),
                                               at(C, "the calls pile"), at(C, "python stops"), at(C, "raises a recursion"))
sx, sy, side = 16, 40, 150
pts = []
for k in range(10):
    x = sx + 7.5 + 15 * k
    ys = (sy + 8, sy + side - 8) if k % 2 == 0 else (sy + side - 8, sy + 8)
    pts += [(x, ys[0]), (x, ys[1])]
d_path = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)
td = [show(rect(sx, sy, side, side, LW, 8), t_all)]
td.append(txt(sx + side / 2, 28, "50 × 50, all land", 13, MUT, cls="fade", d=t_all))
td.append(f'<path class="draw" style="--d:{t_all + 0.4:.2f}s" pathLength="1" d="{d_path}" fill="none" stroke="{G}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>')
td.append(show(txt(sx + side / 2, 214, "one long chain of calls", 13, MUT), t_all + 0.6))
td.append(show(txt(sx + side / 2, 244, "2,500 deep", 20, CORAL, bold=True, code=True), t_pile + 0.6))
FR = 11
LIMIT_Y = 118
labels = ["area_from(0, 0)", "area_from(1, 0)", "area_from(2, 0)", "area_from(3, 0)"] + ["⋮"] * (FR - 4)
for k in range(FR):
    y = 250 - k * 19
    over = y < LIMIT_Y
    fill, ink = (CORAL, INK) if over else (LW, G)
    t = (t_wait + 0.35 * k) if k < 4 else t_pile + 0.18 * (k - 4)
    td.append(g("up", t, rect(196, y, 148, 17, fill, 3) + txt(270, y + 13, labels[k], 12, ink, bold=True, code=True)))
td.append(show(f'<line x1="186" y1="{LIMIT_Y}" x2="352" y2="{LIMIT_Y}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="6 4"/>'
               + txt(270, 24, "over about 1,000: too deep", 12, CORAL, bold=True), t_stop))
td.append(g("pop", t_err, g("shake", t_err + 0.3, rect(196, 46, 148, 32, CORAL, 9, INK, 2) + txt(270, 67, "RecursionError", 14, INK, bold=True, code=True))))
td.append(caption("Too deep for Python's default.", t_err + 0.5, y=286, color=CORAL))
figs["TooDeep"] = "\n".join(td)


# ============================================================ a stack drawn as a column
def stack_column(x, y_bottom, events, names, w=62, h=26):
    """events: (name_key, slot, t_in, t_out or None, bad). Slot 0 is the bottom."""
    out = []
    for key, slot, t_in, t_out, bad in events:
        y = y_bottom - slot * (h + 4)
        fill, ink = (CORAL, INK) if bad else (LW, G)
        body = rect(x, y, w, h, fill, 6) + txt(x + w / 2, y + 18, names[key], 15, ink, bold=True)
        el = g("drop", t_in, g("fade", t_in, body))
        out.append(el if t_out is None else g("out", t_out, el))
    return "\n".join(out)


# ============================================================ Card 16: our own stack
C = card("Keep your own stack")
gr = plus_crop(10, 34)
t_put, t_mark, t_take, t_add, t_each, t_empty, t_five = (at(C, "put the first cell"), at(C, "mark it seen"), at(C, "take the last one"),
                                                         at(C, "add one to the area"), at(C, "put each unseen"), at(C, "when the list"), at(C, "the area is five"))
t_push_b = t_each + 0.5
t_pop = [t_take + 0.3, t_each + 1.6]
gap = max(0.9, (t_empty + 0.4 - t_pop[1]) / 3)
t_pop += [t_pop[1] + gap * k for k in (1, 2, 3)]
assert t_pop[0] < t_push_b < t_pop[1]
t_push = {A: t_put + 0.2, B: t_push_b, C_: t_pop[1] + 0.3, D: t_pop[1] + 0.45, E: t_pop[1] + 0.6}
assert t_push[E] < t_pop[2]
popped = [s[0] for s in STACK]
t_popped = dict(zip(popped, t_pop))
own = [gr.base()] + [letter(gr, c) for c in NAMES]
for cell in NAMES:
    # marked seen as it goes on the stack; lime while it is being looked at
    own.append(show(gr.draw(cell, "seen") + letter(gr, cell, LIME), t_mark if cell == A else t_push[cell]))
    own.append(show(gr.draw(cell, "now") + letter(gr, cell), t_popped[cell], t_popped[cell] + 0.7))
    own.append(show(gr.draw(cell, "seen") + letter(gr, cell, LIME), t_popped[cell] + 0.7))
slots = {A: 0, B: 0, C_: 0, D: 1, E: 2}
own.append(panel(178, 34, 84, 190, 0.2))
own.append(txt(220, 56, "stack", 13, MUT, cls="fade", d=0.2))
own.append(f'<path class="fade" style="--d:0.2s" d="M184 66 V212 H256 V66" stroke="{MID}" stroke-width="3" fill="none" stroke-linejoin="round"/>')
own.append(stack_column(189, 180, [(cell, slots[cell], t_push[cell], t_popped[cell], False) for cell in NAMES], NAMES))
own.append(show(txt(220, 160, "empty", 14, MUT), t_pop[-1] + 0.3))
own.append(counter(272, 34, 76, "area", ["0", "1", "2", "3", "4", "5"], [0.2, max(t_add, t_pop[0] + 0.2)] + [t + 0.1 for t in t_pop[1:]]))
own.append(seen_legend(280, 128, t_mark))
own.append(txt(88, 22, "the same plus", 13, MUT, cls="fade", d=0.2))
own.append(status(["", "push a, marked seen", "pop a: area 1", "push b, marked seen", "pop b: push c, d, e", "pop e: area 3",
                   "pop d: area 4", "pop c: area 5", "stack empty: area is 5"],
                  [0.2, t_put + 0.2, t_pop[0], t_push_b, t_pop[1], t_pop[2], t_pop[3], t_pop[4], max(t_five - 0.2, t_pop[4] + 0.8)], y=248))
figs["OwnStack"] = "\n".join(own)

# ============================================================ Cards 17 and 18: the code
KW = {"def", "for", "in", "return", "if", "while", "and", "not"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\b(?:%s)\b)" % "|".join(sorted(KW)), l.strip()):
        if tok:
            parts.append((tok, LIME if tok in KW else LW))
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


def code_window(lines, marks, y0=6, fs=13, lh=22, d0=0.2):
    """marks: (first line, line count, time) in time order; each highlight lasts until the next."""
    h = len(lines) * lh + 32
    assert y0 + h <= 292, (y0, h)
    out = [rect(8, y0, 344, h, P, 12, MID, 2),
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']
    top = y0 + 40
    for k, (first, count, t) in enumerate(marks):
        bar = rect(14, top + first * lh - 14, 332, lh * count - 1, MID, 4)
        out.append(show(bar, t, marks[k + 1][2] if k + 1 < len(marks) else None))
    for i, (ind, parts) in enumerate(lines):
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{top + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


C = card("The stack measures")
lines = source_lines("measure")
assert len(lines) == 13
figs["CodeMeasure"] = code_window(lines, [(1, 2, at(C, "mark the start")), (4, 1, at(C, "while the stack")), (5, 2, at(C, "pop one and")),
                                          (7, 2, at(C, "look in four")), (9, 1, at(C, "each neighbour")), (10, 2, at(C, "gets marked")),
                                          (12, 1, at(C, "at the end"))], lh=19)

C = card("The scan keeps")
lines = source_lines("max_area")
assert len(lines) == 9
t_go, t_new, t_meas, t_keep, t_none = (at(C, "go through every"), at(C, "new land means"), at(C, "measure that island"),
                                       at(C, "keep the larger"), at(C, "with no land"))
cs = [code_window(lines, [(3, 2, t_go), (5, 1, t_new), (6, 1, t_meas), (7, 1, t_keep), (2, 1, t_none), (8, 1, t_none + 1.2)], lh=22)]
# what new_land() checks, drawn as three chips
for k, (label, x, w) in enumerate([("on the grid", 14, 104), ("is a 1", 128, 74), ("not in seen", 212, 108)]):
    cs.append(g("pop", t_new + 0.35 * (k + 1), rect(x, 260, w, 28, P, 8, LIME, 2) + txt(x + w / 2, 279, label, 13, LW, bold=True)))
cs.append(show(txt(350, 279, "✓", 16, LIME, "end", bold=True), t_new + 1.4))
cs.append(show(txt(14, 253, "new_land checks:", 13, MUT, "start", code=True), t_new))
figs["CodeScan"] = "\n".join(cs)

# ============================================================ Card 19: the cost
C = card("Each land cell is visited")
t_full, t_now, t_most, t_four, t_mem = (at(C, "on a full map"), at(C, "now each land"), at(C, "at most two thousand"),
                                        at(C, "each checks four"), at(C, "the extra memory"))
W = 328
co = [txt(16, 24, "cells visited, 50 × 50 all land", 14, LW, "start", "fade", 0.2, True)]
co.append(txt(16, 50, "from every land cell", 13, MUT, "start", "fade", t_full))
co.append(f'<rect class="grow" style="--d:{t_full:.2f}s" x="16" y="58" width="{W}" height="26" rx="5" fill="{CORAL}"/>')
co.append(show(txt(180, 77, "6,250,000", 16, INK, bold=True, code=True), t_full + 0.6))
co.append(txt(16, 108, "each island once", 13, MUT, "start", "fade", t_now))
co.append(f'<rect class="fade" style="--d:{t_most:.2f}s" x="16" y="116" width="1" height="26" fill="{LIME}"/>')
co.append(show(txt(24, 135, "2,500", 16, LIME, "start", bold=True, code=True) + txt(344, 135, "to scale: under 1 pixel", 12, MUT, "end"), t_most))
# four side checks around one cell
cx, cy = 70, 204
co.append(show(rect(cx - 15, cy - 15, 30, 30, LIME, 6) + txt(cx, cy + 6, 1, 15, G, bold=True, code=True), t_four))
for k, (dx, dy) in enumerate([(0, 1), (0, -1), (1, 0), (-1, 0)]):
    co.append(g("pop", t_four + 0.2 * k, rect(cx + dx * 34 - 12, cy + dy * 34 - 12, 24, 24, "none", 5, LW, 2)))
co.append(show(txt(70, 270, "4 sides each", 13, LW, bold=True) + txt(70, 287, "10,000 checks at most", 12, MUT), t_four + 0.3))
co.append(show(panel(152, 166, 196, 122, 0.1) + txt(250, 188, "extra memory", 13, MUT)
               + txt(166, 218, "seen set", 13, LW, "start") + txt(166, 252, "stack", 13, LW, "start")
               + txt(250, 278, "at most 2,500 each", 12, MUT), t_mem))
for k in range(6):
    co.append(g("pop", t_mem + 0.2 + 0.1 * k, rect(232 + 18 * k, 205, 15, 15, G, 3, LIME, 2)))
    co.append(g("pop", t_mem + 0.6 + 0.1 * k, rect(232 + 18 * k, 239, 15, 15, LW, 3)))
figs["Cost"] = "\n".join(co)

# ============================================================ Card 20: mark on push
C = card("Mark a cell when")
t_if, t_twice, t_sq, t_five, t_one = (at(C, "if you mark"), at(C, "pushed twice"), at(C, "on a square"),
                                      at(C, "answers five"), at(C, "one cell was"))
a, b, c, d_ = (0, 0), (1, 0), (0, 1), (1, 1)
nm = {a: "a", b: "b", c: "c", d_: "d"}
assert [(s[0], s[1], s[3]) for s in LATE] == [(a, [b, c], 1), (c, [d_], 2), (d_, [b], 3), (b, [], 4), (b, [], 5)]
gr = Grid(20, 46, 62, 68, grid=SQUARE, fs=20)


def sqname(cell, fill=G):
    x, y = gr.xy(cell)
    return txt(x + 11, y + 17, nm[cell], 14, fill, bold=True)


t_p = [t_if + 0.9, t_if + 1.9, t_twice - 0.3]
t_p += [max(t_sq + 0.6, t_p[2] + 1.0)]
t_p += [t_five - 0.1]
assert all(x < y for x, y in zip(t_p, t_p[1:])), t_p
lm = [gr.base()] + [sqname(cell) for cell in nm]
marked_at = {a: t_p[0], c: t_p[1], d_: t_p[2], b: t_p[3]}
for cell, t in marked_at.items():
    lm.append(show(gr.draw(cell, "seen") + sqname(cell, LIME), t))
lm.append(show(gr.draw(b, "bad") + sqname(b, INK), t_p[4]))
lm.append(txt(85, 30, "4 land cells", 13, MUT, cls="fade", d=0.2))
lm.append(panel(176, 34, 84, 190, 0.2))
lm.append(txt(218, 56, "stack", 13, MUT, cls="fade", d=0.2))
lm.append(f'<path class="fade" style="--d:0.2s" d="M182 66 V212 H254 V66" stroke="{MID}" stroke-width="3" fill="none" stroke-linejoin="round"/>')
events = [  # key, slot, pushed at, popped at, is the second copy
    (a, 0, t_if, t_p[0], False),
    (b, 0, t_p[0] + 0.3, t_p[4], False),
    (c, 1, t_p[0] + 0.45, t_p[1], False),
    (d_, 1, t_p[1] + 0.3, t_p[2], False),
    (b, 1, max(t_twice, t_p[2] + 0.2), t_p[3], True),
]
lm.append(stack_column(187, 180, events, nm))
lm.append(counter(272, 34, 76, "area", ["0", "1", "2", "3", "4", "5"], [0.2] + [t + 0.1 for t in t_p], final_fill=CORAL))
lm.append(show(txt(310, 140, "should", 13, MUT) + txt(310, 164, "be 4", 17, LIME, bold=True), t_five))
lm.append(status(["", "pop a: push b and c", "pop c: push d", "pop d: b is not marked yet", "b is on the stack twice",
                  "pop b: area 4", "pop b again: area 5", "one cell, counted two times"],
                 [0.2, t_p[0], t_p[1], t_p[2], max(t_twice, t_p[2] + 0.2), t_p[3], t_p[4], max(t_one, t_p[4] + 0.6)], y=248, final_fill=CORAL))
figs["LateMark"] = "\n".join(lm)

# ============================================================ write
for line in CODE_SHOWN:
    assert line in SRC.split("\n")
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body + "\n")
wanted = {"".join(p.capitalize() for p in c["figure"].split("/")[1].split("-")) for c in [SHORT["cover"]] + SHORT["cards"] if "figure" in c}
assert wanted == set(figs), (wanted - set(figs), set(figs) - wanted)
print(f"{len(figs)} figures written; narrated timings: {NARRATED}")
