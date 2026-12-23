"""Generate the db-pages short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/db-pages/figures.py \
           src/components/shorts/figures/db-pages
Page numbers, row counts and hashes come from the toy heap in sims/_heap.py.
Animation timings come from the narration's word timings in
public/shorts/db-pages/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import _heap as heap  # noqa: E402

OUT = sys.argv[1]
SLUG = "db-pages"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- numbers from the sim ----------
ROWS = heap.table()
PER = heap.per_page()
PAGES = heap.pages_for(heap.ROWS)
ALICE = [i for i, r in enumerate(ROWS) if r[2] == "Alice"]
TARGET_I = ALICE[len(ALICE) // 2]
TARGET = ROWS[TARGET_I]
SCAN_PAGES, FOUND = heap.full_scan(ROWS, TARGET[1])
(T_PAGE, T_SLOT), = FOUND
BLOCK_I = [i for i, r in enumerate(ROWS) if r[0] == heap.BLOCK]
BLOCK_PAGES = heap.pages_holding(ROWS, lambda r: r[0] == heap.BLOCK)
ALICE_PAGES = heap.pages_holding(ROWS, lambda r: r[2] == "Alice")
assert (PAGES, PER, SCAN_PAGES) == (250, 40, 250) and len(BLOCK_PAGES) == 1 and len(ALICE_PAGES) == 20
HX = "0x" + TARGET[1][:4] + "…"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, fallback):
    """Start time of the first occurrence of phrase in a card's body (card 1 is the cover)."""
    if not CARDS:
        return fallback
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    start = 0
    for t in TITLES:
        tw = [norm(w) for w in t.split()]
        if words[:len(tw)] == tw:
            start = len(tw)
    ph = [norm(w) for w in phrase.split()]
    for i in range(start, len(words) - len(ph) + 1):
        if words[i:i + len(ph)] == ph:
            return c["words"][i][0]
    raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def up(d, inner):
    return g("up", d, inner)


def out(d, inner):
    return g("out", d, inner)


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None, cls=""):
    c = " ".join(k for k in ("code" if code else "", cls) if k)
    c = f' class="{c}"' if c else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head_r(x, y, color):
    return f'<path d="M{x:g} {y:g} l-9 -5 v10 z" fill="{color}"/>'


def head_d(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 -9 h10 z" fill="{color}"/>'


def head_u(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 9 h10 z" fill="{color}"/>'


def caption(s, d, color=LIME, y=290, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def page_tile(x, y, w, h, n, fill=P, stroke=LW, ink=LW, fs=14):
    """A numbered page on the shelf: a small sheet with its number."""
    return rect(x, y, w, h, fill, 5, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, n, fs, ink, code=True, weight=600)


def shelf(y, x0=10, w=340):
    return rect(x0, y, w, 6, MID, 2)


# The 250 page grid, the same on every card that counts pages: 25 across, 10 down.
GX, CW, CH, PX, PY = 17.5, 11, 11, 13, 13


def cell_xy(n, y0):
    k = n - 1
    return GX + (k % 25) * PX, y0 + (k // 25) * PY


def grid_base(y0):
    return "".join(rect(*cell_xy(n, y0), CW, CH, MID, 2) for n in range(1, PAGES + 1))


def lit(n, y0, color):
    return rect(*cell_xy(n, y0), CW, CH, color, 2)


figs = {}

# ---------- 1 cover: a shelf of pages, one of them opened ----------
cov = [shelf(62)]
for i in range(6):
    x = 22 + i * 54
    cov.append(page_tile(x, 18, 44, 44, i + 1, fill=LIME if i == 2 else P, stroke=LIME if i == 2 else LW, ink=G if i == 2 else LW, fs=16))
cov.append(line(152, 68, 66, 92, LIME, 2) + line(196, 68, 294, 92, LIME, 2))
cov.append(rect(66, 92, 228, 178, P, 10, LIME))
cov.append(rect(74, 100, 212, 20, MID, 4) + txt(180, 114, "header", 12, MUT))
for i in range(3):
    cov.append(rect(74 + i * 40, 126, 36, 22, G, 4, LW) + txt(92 + i * 40, 142, i + 1, 12, LW, code=True))
cov.append(txt(180, 172, "free space", 12, MUT))
for i, name in enumerate(("row 3", "row 2", "row 1")):
    y = 184 + i * 28
    cov.append(rect(74, y, 212, 24, LW, 4) + txt(180, y + 17, name, 13, G, weight=600))
cov.append(txt(180, 290, "rows live in pages", 14, LIME, weight=600))
figs["Cover"] = "\n".join(cov)

# ---------- 2 the puzzle ----------
a0, a1 = T(2, "copies", 1.0), T(2, "ten thousand", 4.0)
a2, a3 = T(2, "Alice asks", 6.0), T(2, "One row is", 9.0)
a4, a5 = T(2, "reads every", 11.0), T(2, "Why", 13.0)
GY = 140
hook = [
    fade(0.2, "".join(rect(14 + i * 40, 14, 32, 30, P, 5, LW) for i in range(3)) + txt(68, 62, "chain blocks", 12)),
    drawn("M140 29 H190", a0, LW), fade(a0 + 0.3, head_r(198, 29, LW)),
    pop(a0 + 0.3, pill(206, 14, 140, 30, "indexer", stroke=LIME)),
    fade(a1, txt(276, 62, "10,000 transfers", 13, LW, weight=600)),
    up(a2, pill(40, 76, 280, 30, "find hash " + HX, stroke=LW, code=True)),
    fade(a1, grid_base(GY - 16)),
    pop(a3, txt(180, 118, "answer: one row", 13, LIME, weight=600)),
]
step = 1.6 / PAGES
for n in range(1, PAGES + 1):
    hook.append(fade(a4 + step * n, lit(n, GY - 16, CORAL)))
hook.append(fade(a4 + 1.7, lit(T_PAGE, GY - 16, LIME) + rect(cell_xy(T_PAGE, GY - 16)[0] - 2, cell_xy(T_PAGE, GY - 16)[1] - 2, CW + 4, CH + 4, "none", 3, LW)))
hook.append(fade(a4 + 1.7, txt(180, 270, f"each square is a page: all {PAGES} read", 13, CORAL, weight=600)))
hook.append(caption("why read them all?", a5, color=LIME))
figs["TheHook"] = "\n".join(hook)

# ---------- 4 blocks ----------
b0, b1 = T(4, "library", 0.3), T(4, "A disk reads", 4.0)
b2, b3 = T(4, "flash memory", 6.0), T(4, "Ask for one", 9.0)
b4, b5 = T(4, "whole block", 11.0), T(4, "desk which", 13.0)
blk = [txt(14, 22, "storage, in blocks", 13, LW, anchor="start", weight=600), shelf(82)]
for i in range(6):
    x = 16 + i * 56
    blk.append(page_tile(x, 34, 48, 48, i + 1, fs=15))
blk.append(fade(b1, txt(14, 106, "disk: sectors, 512 bytes", 13, MUT, anchor="start")))
blk.append(fade(b2, txt(14, 126, "flash: pages of a few KB", 13, MUT, anchor="start")))
want = 16 + 3 * 56
blk.append(pop(b3, rect(want + 6, 70, 36, 7, CORAL, 2)))
blk.append(fade(b3, txt(346, 116, "want 20 bytes", 13, CORAL, anchor="end", weight=600)))
blk.append(rect(14, 176, 332, 96, P, 12, MID) + txt(30, 196, "desk (memory)", 13, MUT, anchor="start"))
moved = page_tile(156, 204, 48, 48, 4, fill=LW, stroke=LW, ink=G, fs=15) + rect(162, 240, 36, 7, CORAL, 2)
blk.append(fade(b4, move(b4 + 0.2, want - 156, 34 - 204, moved)))
blk.append(fade(b4 + 1.0, txt(276, 232, "all of it", 13, LIME, weight=600)))
blk.append(caption("ask for a little, get a whole block", b5))
figs["Blocks"] = "\n".join(blk)

# ---------- 5 pages: accounts in page 1 ----------
c0, c1 = T(5, "cuts each table", 0.5), T(5, "Postgres uses", 3.5)
c2, c3 = T(5, "Here Alices", 7.0), T(5, "brings the whole", 10.0)
c4 = T(5, "Bob included", 12.0)
ACCTS = [("1", "Alice", "100"), ("2", "Carol", "70"), ("3", "Bob", "50")]


def acct_rows(x, y, w, hi=None):
    s = []
    for i, (i_, who, bal) in enumerate(ACCTS):
        yy = y + i * 24
        col = LIME if who == hi else LW
        s.append(rect(x, yy, w, 20, col, 4) + txt(x + 12, yy + 14, i_, 12, G, code=True)
                 + txt(x + 34, yy + 14, who, 13, G, anchor="start", weight=600) + txt(x + w - 12, yy + 14, bal, 13, G, anchor="end", code=True))
    return "".join(s)


pg = [txt(14, 20, "accounts table, cut into pages", 13, LW, anchor="start", weight=600), shelf(132)]
pg.append(pop(c0, rect(14, 34, 132, 98, P, 8, LIME) + txt(80, 50, "page 1", 12, LIME, weight=600)))
for i in range(3):
    pg.append(pop(c0 + 0.2 * (i + 1), page_tile(158 + i * 64, 34, 56, 98, i + 2, fs=15)))
pg.append(fade(c2, acct_rows(20, 58, 120)))
pg.append(fade(c1, txt(14, 156, "Postgres: 8 kB", 13, MUT, anchor="start", code=True) + txt(346, 156, "SQLite: 4 kB", 13, MUT, anchor="end", code=True)))
pg.append(rect(14, 168, 332, 114, P, 12, MID) + txt(30, 188, "desk (memory)", 13, MUT, anchor="start"))
desk_page = rect(138, 176, 132, 98, G, 8, LIME) + acct_rows(144, 196, 120)
pg.append(fade(c3, move(c3 + 0.2, 14 - 138, 34 - 176, desk_page)))
pg.append(fade(c4, rect(144, 244, 120, 20, "none", 4, CORAL, 3) + txt(309, 258, "Bob too", 13, CORAL, weight=600)))
figs["Pages"] = "\n".join(pg)

# ---------- 6 inside a page ----------
d0, d1 = T(6, "At the front", 0.3), T(6, "list of slots", 2.5)
d2, d3 = T(6, "The rows themselves", 5.0), T(6, "free space", 8.0)
d4 = T(6, "When the two", 10.0)
ins = [rect(40, 10, 280, 260, P, 12, LW), txt(30, 28, "front", 12, MUT, anchor="end"), txt(30, 260, "back", 12, MUT, anchor="end")]
ins.append(pop(d0, rect(50, 20, 260, 28, MID, 6) + txt(180, 39, "header", 14, LW, weight=600)))
for i in range(4):
    ins.append(pop(d1 + 0.35 * i, rect(50 + i * 66, 56, 62, 28, G, 5, LIME) + txt(81 + i * 66, 75, f"slot {i + 1}", 12, LIME, weight=600)))
for i in range(4):
    y = 230 - i * 34
    ins.append(up(d2 + 0.4 * i, rect(50, y, 260, 30, LW, 5) + txt(180, y + 20, f"row {i + 1}", 13, G, weight=600)))
ins.append(fade(d3, rect(50, 90, 260, 32, "none", 5, MUT, 1.5, True) + txt(180, 111, "free space", 14, MUT, weight=600)))
ins.append(fade(d1 + 1.4, line(328, 60, 328, 92, LIME, 3) + head_d(328, 100, LIME)))
ins.append(fade(d2 + 1.6, line(328, 250, 328, 150, LW, 3) + head_u(328, 141, LW)))
ins.append(caption("meet in the middle: the page is full", d4, y=292, fs=13))
figs["PageInside"] = "\n".join(ins)

# ---------- 7 a slot is a row's address ----------
e0, e1 = T(7, "names a row", 1.0), T(7, "The slot holds", 4.0)
e2, e3 = T(7, "one row is removed", 6.0), T(7, "slide together", 8.0)
e4, e5 = T(7, "Only the slots", 10.0), T(7, "still answers", 12.0)
RX, RW = 150, 190
slot_y = lambda i: 70 + i * 42
row_y = {"Alice": 232, "Carol": 196, "Bob": 160}


def arow(who, y, color=LW, ink=G):
    bal = dict((w, b) for _, w, b in ACCTS)[who]
    return rect(RX, y, RW, 30, color, 5) + txt(RX + 14, y + 20, who, 14, ink, anchor="start", weight=600) + txt(RX + RW - 14, y + 20, bal, 14, ink, anchor="end", code=True)


def slot_box(i, color=LIME):
    return rect(20, slot_y(i), 66, 30, G, 6, color) + txt(53, slot_y(i) + 20, f"slot {i + 1}", 12, color, weight=600)


def arrow_to(i, y, color=LIME):
    return line(88, slot_y(i) + 15, RX - 10, y + 15, color, 2) + head_r(RX - 2, y + 15, color)


sl = [rect(8, 56, 344, 216, P, 12, MID), txt(28, 264, "page 1", 12, MUT, anchor="start")]
sl.append(fade(e0, pill(70, 12, 220, 32, "Bob = page 1, slot 3", stroke=LW, fs=14)))
sl.append(slot_box(0) + out(e2 + 0.2, slot_box(1)) + slot_box(2))
sl.append(arow("Alice", row_y["Alice"]))
sl.append(out(e2 + 0.2, arow("Carol", row_y["Carol"])))
# Bob slides down into the gap.
sl.append(move(e3 + 0.1, 0, -(row_y["Carol"] - row_y["Bob"]), arow("Bob", row_y["Carol"])))
sl.append(fade(e1, arrow_to(0, row_y["Alice"])))
sl.append(out(e2 + 0.2, fade(e1 + 0.2, arrow_to(1, row_y["Carol"]))))
sl.append(out(e3 + 0.1, fade(e1 + 0.4, arrow_to(2, row_y["Bob"]))))
sl.append(fade(e3 + 0.5, arrow_to(2, row_y["Carol"])))
sl.append(fade(e2 + 0.4, rect(20, slot_y(1), 66, 30, G, 6, CORAL) + txt(53, slot_y(1) + 20, "empty", 12, CORAL, weight=600)))
sl.append(fade(e4, rect(16, slot_y(2) - 4, 74, 38, "none", 8, LW, 2)))
sl.append(pop(e5, txt(322, 36, "✓", 24, LIME, weight=600)))
sl.append(caption("the row moved, its address did not", e5 + 0.4, y=292, fs=13))
figs["PageSlot"] = "\n".join(sl)

# ---------- 8 a heap of pages ----------
f0, f1 = T(8, "keeps the block", 0.8), T(8, "they pile onto", 5.0)
f2, f3 = T(8, "forty fit", 8.0), T(8, "Ten thousand rows", 10.0)
f4 = T(8, "The next row", 12.0)
COLX = (34, 100, 176, 246, 316)
hp = [fade(f0, rect(10, 8, 340, 82, P, 8, MID) + "".join(txt(x, 27, h, 12, LIME, weight=600) for x, h in zip(COLX, ("block", "hash", "from", "to", "amount"))) + line(18, 34, 342, 34))]
for k, i in enumerate((len(ROWS) - 2, len(ROWS) - 1)):
    r = ROWS[i]
    y = 52 + k * 24
    hp.append(up(f1 + 0.5 * k, txt(COLX[0], y, r[0], 13, LW, code=True) + txt(COLX[1], y, r[1][:4] + "…", 13, LW, code=True)
                 + txt(COLX[2], y, r[2], 13, LW, code=True) + txt(COLX[3], y, "…", 13, MUT) + txt(COLX[4], y, "…", 13, MUT)))


def mini_page(x, label, color=LW):
    return rect(x, 114, 148, 130, P, 8, color) + txt(x + 74, 132, label, 13, color, weight=600)


def pcell(x, k):
    return x + 10 + (k % 8) * 16.2, 142 + (k // 8) * 19


hp.append(mini_page(20, f"page {PAGES}"))
for k in range(PER):
    hp.append(fade(f1 + 0.03 * k if k < PER - 1 else f2 + 0.3, rect(*pcell(20, k), 14, 16, LW, 2)))
hp.append(pop(f2 + 0.5, txt(94, 262, f"{PER} rows of 200 B", 13, LW, weight=600)))
hp.append(fade(f4, mini_page(192, f"page {PAGES + 1}", LIME)))
hp.append(pop(f4 + 0.5, rect(*pcell(192, 0), 14, 16, LIME, 2)))
hp.append(fade(f4 + 0.5, txt(266, 262, "row 10,001", 13, LIME, weight=600)))
hp.append(caption(f"{heap.ROWS:,} rows = {PAGES} full pages", f3, y=288))
figs["Heap"] = "\n".join(hp)

# ---------- 9 the walk ----------
w0, w1 = T(9, "brings page one", 2.0), T(9, "checks all forty", 4.0)
w2, w3 = T(9, "Then page two", 6.0), T(9, "on to the last", 8.0)
w4, w5 = T(9, "It finds", 10.0), T(9, "cannot stop", 12.0)
WY = 142


def slots40(color, hit=None):
    s = []
    for k in range(PER):
        x, y = 24 + (k % 20) * 15.8, 38 + (k // 20) * 28
        s.append(rect(x, y, 13, 22, LIME if k == hit else color, 3))
    return "".join(s)


wk = [rect(10, 8, 340, 108, P, 10, MID) + txt(24, 28, "desk (memory)", 13, MUT, anchor="start"), grid_base(WY)]
# Page 1 on the desk and its forty rows being checked one by one.
wk.append(during(w0, w2, txt(180, 28, "page 1", 14, LW, weight=600) + slots40(MID)))
for k in range(PER):
    x, y = 24 + (k % 20) * 15.8, 38 + (k // 20) * 28
    wk.append(during(w1 + 0.035 * k, w2, rect(x, y, 13, 22, CORAL, 3)))
wk.append(during(w2, w2 + 0.9, txt(180, 28, "page 2", 14, LW, weight=600) + slots40(CORAL)))
wk.append(during(w2 + 0.9, w4, txt(180, 28, "page 3 …", 14, LW, weight=600) + slots40(CORAL)))
wk.append(during(w4, w5, txt(180, 28, f"page {T_PAGE}", 14, LIME, weight=600) + slots40(CORAL, hit=T_SLOT - 1)
                 + txt(180, 108, f"hash {HX} in slot {T_SLOT}", 13, LIME, weight=600)))
wk.append(fade(w5 + 0.3, txt(180, 28, f"page {PAGES}", 14, LW, weight=600) + slots40(CORAL)
               + txt(180, 108, "no more matches, but it had to look", 13, MUT)))
# The grid fills as pages are read.
wk.append(fade(w0, lit(1, WY, CORAL)))
wk.append(fade(w2, lit(2, WY, CORAL)))
wk.append(fade(w2 + 0.9, lit(3, WY, CORAL)))
span1 = max(w4 - w3 - 0.1, 0.8)
for n in range(4, T_PAGE):
    wk.append(fade(w3 + span1 * (n - 4) / (T_PAGE - 4), lit(n, WY, CORAL)))
wk.append(fade(w4, lit(T_PAGE, WY, LIME) + rect(cell_xy(T_PAGE, WY)[0] - 2, cell_xy(T_PAGE, WY)[1] - 2, CW + 4, CH + 4, "none", 3, LW)))
for n in range(T_PAGE + 1, PAGES + 1):
    wk.append(fade(w5 + 1.4 * (n - T_PAGE) / (PAGES - T_PAGE), lit(n, WY, CORAL)))
wk.append(caption(f"pages read: {PAGES} of {PAGES}", w5 + 1.6, color=CORAL, y=288))
figs["Walk"] = "\n".join(wk)

# ---------- 10 the cost ----------
g0, g1 = T(10, "All two hundred", 0.8), T(10, "to return", 5.0)
g2, g3 = T(10, "Double the transfers", 7.0), T(10, "An index", 10.0)
cost = [
    txt(14, 24, "read from disk", 13, MUT, anchor="start"),
    g("grow", g0, rect(14, 34, 160, 30, CORAL, 5)),
    fade(g0 + 0.9, txt(20, 54, f"{PAGES} pages ≈ 2 MB", 13, INK, anchor="start", weight=600)),
    fade(g1, txt(14, 90, "returned to Alice", 13, MUT, anchor="start") + rect(14, 100, 3, 30, LIME, 1)
         + txt(24, 120, "one row, 200 B", 13, LIME, anchor="start", weight=600)),
    fade(g2, line(14, 146, 346, 146) + txt(14, 170, "twice the transfers", 13, MUT, anchor="start")),
    g("grow", g2 + 0.4, rect(14, 180, 320, 30, CORAL, 5)),
    fade(g2 + 1.3, txt(20, 200, f"{heap.pages_for(2 * heap.ROWS)} pages ≈ 4 MB", 13, INK, anchor="start", weight=600)),
    up(g3, pill(40, 232, 280, 34, "an index: read a few pages instead", stroke=LIME)),
]
assert heap.pages_for(2 * heap.ROWS) == 500
figs["TheCost"] = "\n".join(cost)

# ---------- 11 wide rows ----------
h0, h1 = T(11, "give every row", 0.5), T(11, "Only twenty", 4.0)
h2, h3 = T(11, "five hundred pages", 7.0), T(11, "cannot even spill", 10.0)
h4 = T(11, "Very large values", 12.0)
wide = [txt(92, 22, "rows of 200 B", 13, MUT), txt(268, 22, "rows of 400 B", 13, LIME, weight=600)]
wide.append(rect(16, 30, 152, 100, P, 8, LW) + "".join(rect(24 + (k % 8) * 17.2, 38 + (k // 8) * 17, 15, 15, LW, 2) for k in range(40)))
wide.append(fade(h0, rect(192, 30, 152, 100, P, 8, LIME)))
for k in range(20):
    wide.append(pop(h1 + 0.05 * k, rect(200 + (k % 4) * 34.4, 38 + (k // 4) * 17, 32, 15, LIME, 2)))
wide.append(fade(h1, txt(268, 147, "20 per page", 13, LIME, weight=600)))
wide.append(fade(0.3, txt(92, 147, "40 per page", 13, LW)))
wide.append(fade(h2, txt(14, 170, "pages", 12, MUT, anchor="start") + rect(64, 160, 120, 14, LW, 3) + txt(192, 172, f"{PAGES}", 13, LW, anchor="start", code=True)))
wide.append(g("grow", h2 + 0.3, rect(64, 180, 240, 14, LIME, 3)))
wide.append(fade(h2 + 1.2, txt(312, 192, f"{heap.pages_for(heap.ROWS, 400)}", 13, LIME, anchor="start", code=True)))
# A row cannot cross into the next page.
wide.append(fade(h3, rect(16, 208, 110, 56, P, 6, LW) + txt(71, 280, "page", 12)))
wide.append(out(h4, fade(h3, rect(140, 208, 110, 56, P, 6, LW) + txt(195, 280, "next page", 12))))
wide.append(out(h4 + 0.3, fade(h3, g("shake", h3 + 0.5, rect(70, 224, 130, 24, CORAL, 4) + txt(135, 241, "one huge row ✗", 12, INK, weight=600)))))
wide.append(fade(h4 + 0.5, rect(24, 224, 94, 24, LIME, 4) + txt(71, 241, "row → ptr", 12, G, weight=600)))
wide.append(fade(h4, rect(262, 208, 90, 56, P, 6, LIME) + txt(307, 280, "side table", 12, LIME)))
wide.append(up(h4 + 0.4, rect(270, 224, 74, 24, LIME, 4) + txt(307, 241, "big value", 12, G, weight=600)))
wide.append(drawn("M118 236 H256", h4 + 0.8, LIME, 2.5))
wide.append(fade(h4 + 1.3, head_r(266, 236, LIME)))
figs["WideRows"] = "\n".join(wide)

# ---------- 12 one block sits together ----------
NY = 138
bp = BLOCK_PAGES[0]
offs = [i % PER for i in BLOCK_I]
assert offs == list(range(offs[0], offs[0] + 20))
k0, k1 = T(12, "brought twenty", 0.8), T(12, "share one page", 4.0)
k2, k3 = T(12, "Suppose a list", 6.0), T(12, "just one page", 9.0)


def zoom_cells(occupied, color, delay, stagger=0.05):
    s = []
    for k in range(PER):
        x, y = 26 + (k % 20) * 15.6, 40 + (k // 20) * 30
        s.append(rect(x, y, 13, 24, MID, 3))
    for j, k in enumerate(occupied):
        x, y = 26 + (k % 20) * 15.6, 40 + (k // 20) * 30
        s.append(up(delay + stagger * j, rect(x, y, 13, 24, color, 3)))
    return "".join(s)


nb = [rect(16, 10, 328, 96, P, 10, MID), txt(26, 30, f"page {bp}", 13, LW, anchor="start", weight=600),
      txt(334, 30, f"slots {offs[0] + 1} to {offs[-1] + 1}", 12, MUT, anchor="end"),
      zoom_cells(offs, LIME, k0), grid_base(NY),
      pop(k1, lit(bp, NY, LIME) + rect(cell_xy(bp, NY)[0] - 3, cell_xy(bp, NY)[1] - 3, CW + 6, CH + 6, "none", 3, LW)),
      fade(k2, pill(70, 108, 220, 24, f"list: page {bp}, slots {offs[0] + 1} to {offs[-1] + 1}", stroke=LW, fs=12)),
      caption(f"block {heap.BLOCK}: 20 rows, 1 page", k3, y=290)]
figs["Together"] = "\n".join(nb)

# ---------- 13 Alice's rows are scattered ----------
s0, s1 = T(13, "hers arrived", 3.0), T(13, "Each one landed", 6.0)
s2, s3 = T(13, "now reads twenty", 9.0), T(13, "Same number", 11.0)
sc = [txt(180, 22, "Alice's twenty transfers", 14, LW, weight=600), grid_base(36)]
for j, p in enumerate(ALICE_PAGES):
    sc.append(pop(s0 + 0.19 * j, lit(p, 36, CORAL)))
sc.append(up(s2, txt(180, 190, f"pages read: {len(ALICE_PAGES)}", 17, CORAL, code=True, weight=600)))
sc.append(fade(s3, rect(16, 206, 328, 70, P, 10, MID)))
sc.append(fade(s3, txt(28, 230, f"block {heap.BLOCK}", 13, LIME, anchor="start", weight=600) + txt(122, 230, "20 rows", 13, LW, anchor="start") + rect(188, 221, 7, 10, LIME, 2) + txt(332, 230, "1 page", 13, LIME, anchor="end", code=True)))
sc.append(fade(s3 + 0.5, txt(28, 260, "Alice", 13, CORAL, anchor="start", weight=600) + txt(122, 260, "20 rows", 13, LW, anchor="start")
                   + "".join(rect(188 + (j % 10) * 8, 248 + (j // 10) * 10, 6, 8, CORAL, 1) for j in range(20)) + txt(332, 260, "20 pages", 13, CORAL, anchor="end", code=True)))
figs["Scattered"] = "\n".join(sc)

# ---------- 14 only one order ----------
o0, o1 = T(14, "Alices twenty", 3.0), T(14, "spreads across", 5.0)
o2, o3 = T(14, "only one order", 7.0), T(14, "new rows do not", 12.0)
PX14 = [12 + i * 68 for i in range(5)]
# Toy drawing: four rows a page. Before: block rows fill page 1, one Alice row in each of pages 2 to 5.
before = {}
for r in range(4):
    before[("B", r)] = (0, r)
    before[("A", r)] = (r + 1, 0)
others = []
for p in range(1, 5):
    for r in range(1, 4):
        others.append((p, r))
# After: Alice's rows fill page 1, each block row takes Alice's old place.
after = {}
for r in range(4):
    after[("A", r)] = (0, r)
    after[("B", r)] = (r + 1, 0)


def spot(page, r):
    return PX14[page] + 6, 68 + r * 30


def token(kind, x, y):
    color, ink, label = {"A": (CORAL, INK, "Alice"), "B": (LIME, G, str(heap.BLOCK)), "o": (MID, MUT, "·")}[kind]
    return rect(x, y, 48, 24, color, 4) + txt(x + 24, y + 17, label, 12, ink, weight=600)


od = [txt(14, 22, "drawn small: four rows a page", 12, MUT, anchor="start")]
for i in range(5):
    od.append(rect(PX14[i], 40, 60, 156, P, 8, LW) + txt(PX14[i] + 30, 57, f"page {i + 1}", 12, MUT))
for p, r in others:
    od.append(token("o", *spot(p, r)))
for key in before:
    x0, y0 = spot(*before[key])
    x1, y1 = spot(*after[key])
    od.append(move(o0, x0 - x1, y0 - y1, token(key[0], x1, y1)))
od.append(out(o0, txt(14, 222, "Alice: 20 pages", 14, CORAL, anchor="start", weight=600) + txt(346, 222, f"block {heap.BLOCK}: 1 page", 14, LIME, anchor="end", weight=600)))
od.append(fade(o0 + 0.7, txt(14, 222, "Alice: 1 page", 14, LIME, anchor="start", weight=600)))
od.append(fade(o1, txt(346, 222, f"block {heap.BLOCK}: 20 pages", 14, CORAL, anchor="end", weight=600)))
od.append(fade(o2, txt(180, 248, "one copy, one order", 14, LW, weight=600)))
od.append(up(o3, pill(34, 260, 292, 30, "new Alice row: lands wherever there is room", stroke=CORAL, fs=12)))
figs["OneOrder"] = "\n".join(od)

# ---------- 15 disk order is not a promise ----------
q0, q1 = T(15, "deletes rows", 1.5), T(15, "later row can fill", 4.0)
q2, q3 = T(15, "may return rows", 8.0), T(15, "ask for it", 12.0)
rows15 = {"101a": (0, 0), "101b": (0, 1), "101c": (0, 2), "102a": (1, 0), "102b": (1, 1), "102c": (1, 2)}


def chip(x, y, name, color=LW, ink=G, w=44):
    return rect(x, y, w, 24, color, 4) + txt(x + w / 2, y + 17, name, 12, ink, code=True, weight=600)


def pos15(p, k):
    return 20 + p * 172 + k * 49, 40


np_ = []
for p in range(2):
    np_.append(rect(14 + p * 172, 26, 160, 48, P, 8, LW) + txt(94 + p * 172, 20, f"page {p + 1}", 12, MUT))
for name, (p, k) in rows15.items():
    x, y = pos15(p, k)
    if name == "101b":
        np_.append(out(q0 + 0.2, chip(x, y, name)))
    else:
        np_.append(chip(x, y, name))
np_.append(during(q0 + 0.4, q1, rect(pos15(0, 1)[0], 40, 44, 24, "none", 4, CORAL, 2, True)))
np_.append(g("drop", q1, fade(q1, chip(*pos15(0, 1), "103a", CORAL, INK))))
np_.append(fade(q1 + 0.6, txt(180, 98, "block 103's row fills the gap", 13, CORAL, weight=600)))
np_.append(fade(q2, line(14, 114, 346, 114) + txt(14, 138, "no order asked: whatever the disk gives", 13, MUT, anchor="start")))
scan15 = ["101a", "103a", "101c", "102a", "102b", "102c"]
for j, name in enumerate(scan15):
    np_.append(pop(q2 + 0.3 + 0.22 * j, chip(14 + j * 56, 148, name, CORAL if name == "103a" else LW, INK if name == "103a" else G)))
np_.append(up(q3, pill(102, 188, 156, 30, "ORDER BY block", stroke=LIME, code=True)))
for j, name in enumerate(sorted(scan15)):
    np_.append(up(q3 + 0.6 + 0.18 * j, chip(14 + j * 56, 232, name, LIME, G)))
np_.append(caption("need an order? ask for it", q3 + 1.9, y=288))
figs["NotPromise"] = "\n".join(np_)

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    svg = "\n".join(l for l in svg.split("\n") if l)
    assert "{" not in svg and "}" not in svg, name
    for tag in re.findall(r"<[a-z]+[^>]*>", svg):
        assert tag.count("class=") <= 1, (name, tag)
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print("wrote", len(figs), "figures", "with word timings" if CARDS else "with placeholder timings")
