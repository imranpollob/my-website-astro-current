"""Generate the db-columnar short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/db-columnar/figures.py src/components/shorts/figures/db-columnar
Numbers come from the .out files of the sims (checked by scripts/lang/check.py).
Animation timings come from the narration's word timings in
public/shorts/db-columnar/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import random
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "sims"))
from _table import CODE, COINS, NEEDED, ROWS, WIDTHS  # noqa: E402  (constants only)

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "db-columnar"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims ----------
def read(name):
    d = {}
    for line in open(os.path.join(HERE, "sims", name + ".out")):
        k, _, v = line.strip().partition(" ")
        d[k] = v
    return d


Q, C, R, B = read("query"), read("compress"), read("reorg"), read("batch")


def num(d, k):
    return int(d[k])


def mb(n):
    return f"{n / 1e6:.0f}" if n >= 1e7 else f"{n / 1e6:.1f}"


ROW_MB = mb(num(Q, "row_scan_bytes"))
COL_MB = mb(num(Q, "column_scan_bytes"))
ALL_MB = mb(num(Q, "ask_for_all_columns_bytes"))
ENC_MB = mb(num(C, "three_columns_encoded"))
assert (ROW_MB, COL_MB, ALL_MB, ENC_MB) == ("205", "60", "132", "5.8")
assert round(float(C["row_scan_over_encoded"])) == 35

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"(    |  - )title:", l)]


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


def gone(d, inner):
    return g("gone", d, inner)


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head_d(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 -9 h10 z" fill="{color}"/>'


def arrow_down(x, y1, y2, d, color=LW):
    return drawn(f"M{x:g} {y1:g} V{y2 - 7:g}", d, color) + fade(d + 0.35, head_d(x, y2, color))


def caption(s, d, color=LIME, y=290, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def cell(x, y, w, h, s, fill=P, stroke=LW, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 5, stroke, 1.5) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


COLS = tuple(WIDTHS)
NEED = tuple(COLS.index(n) for n in NEEDED)


def strip_x(i):
    return 14 + i * 56


def column_strip(i, y, n, lit=None, color=None, h=22):
    """One column of the transfers table: a header and n cells."""
    x = strip_x(i)
    fill = color or P
    edge = color or MUT
    s = [txt(x + 26, y, COLS[i], 13, color or LW, weight=600)]
    for k in range(n):
        s.append(rect(x, y + 10 + k * (h + 4), 52, h, fill, 4, edge, 1.5))
    return "".join(s)


figs = {}

# ---------- 1 cover ----------
cov = [txt(180, 24, "transfers", 14, MUT)]
for i in range(6):
    hot = i in NEED
    cov.append(column_strip(i, 52, 5, color=LIME if hot else None))
for i in NEED:
    cov.append(line(strip_x(i) + 26, 196, strip_x(i) + 26, 218, LIME, 2.5) + head_d(strip_x(i) + 26, 226, LIME))
cov.append(pill(14, 230, 332, 34, "volume per day, for a year", stroke=LIME, fs=15))
cov.append(txt(180, 290, "read only what the sum needs", 14, LIME, weight=600))
figs["Cover"] = "\n".join(cov)

# ---------- 2 the puzzle ----------
a0, a1 = T(2, "asks for", 1.0), T(2, "holds every", 4.0)
a2, a3 = T(2, "needs the block", 7.0), T(2, "the token", 8.0)
a4, a5, a6 = T(2, "the amount", 9.0), T(2, "hashes and senders", 11.0), T(2, "Why", 13.0)
hk = [pop(a0, pill(30, 8, 300, 32, "volume per day, for a year?", stroke=LW, fs=14))]
base = "".join(column_strip(i, 66, 5) for i in range(6))
hk.append(up(a1, base))
for i, d in zip(NEED, (a2, a3, a4)):
    hk.append(fade(d, column_strip(i, 66, 5, color=LIME)))
waste = "".join(column_strip(i, 66, 5, color=CORAL) for i in (1, 2, 3))
hk.append(fade(a5, waste))
hk.append(fade(a5 + 0.4, txt(strip_x(2) + 26, 232, "read anyway", 14, CORAL, weight=600)
              + line(strip_x(1) + 4, 214, strip_x(3) + 48, 214, CORAL, 3)))
hk.append(caption("three columns wanted, all six read", a6, color=LW))
figs["TheHook"] = "\n".join(hk)

# ---------- 4 a row store ----------
ACC = [("1", "Alice", "100"), ("2", "Carol", "70"), ("3", "Bob", "50")]
RX = (46, 134, 242)          # account, owner, balance
CW = 72


def acc_cell(j, i, x, y, fill=P, stroke=LW, ink=LW):
    return cell(x, y, CW, 30, ACC[i][j], fill, stroke, ink, 14, code=j != 1)


def rowpos(j, i):
    return RX[j], 72 + i * 40


b0 = T(4, "Each row", 1.0)
b1, b2 = T(4, "Fetch Alice", 6.0), T(4, "one page gives", 7.0)
b3, b4 = T(4, "Add up every", 9.0), T(4, "you still haul", 11.0)
rs = [rect(30, 30, 300, 172, "none", 12, MUT, 1.5), txt(44, 22, "page 1", 13, MUT, anchor="start")]
for j, h in enumerate(("account", "owner", "balance")):
    rs.append(txt(RX[j] + CW / 2, 56, h, 13, MUT))
for i in range(3):
    rs.append(pop(b0 + 0.25 * i, "".join(acc_cell(j, i, *rowpos(j, i)) for j in range(3))))
rs.append(during(b1, b3, rect(40, 68, 280, 38, "none", 8, LIME, 3)))
rs.append(during(b2, b3, txt(180, 232, "one page: all of Alice", 14, LIME, weight=600)))
for i in range(3):
    rs.append(fade(b3 + 0.2 * i, acc_cell(2, i, *rowpos(2, i), fill=LIME, stroke=LIME, ink=G)))
for i in range(3):
    rs.append(fade(b4 + 0.15 * i, acc_cell(0, i, *rowpos(0, i), fill=CORAL, stroke=CORAL, ink=INK)
                   + acc_cell(1, i, *rowpos(1, i), fill=CORAL, stroke=CORAL, ink=INK)))
rs.append(fade(b3 + 0.5, txt(180, 232, "wanted: three balances", 14, LIME, weight=600)))
rs.append(fade(b4 + 0.5, txt(180, 256, "also hauled: every number and owner", 14, CORAL, weight=600)))
figs["RowStore"] = "\n".join(rs)


# ---------- 5 the same table, turned into column files ----------
def filepos(j, i):
    return 104 + i * 80, 130 + j * 52


FILES = ("account file", "owner file", "balance file")


def file_frame(j, color=MID):
    y = 130 + j * 52
    return rect(96, y - 8, 248, 46, "none", 10, color, 2) + txt(8, y + 19, FILES[j], 13, LW, anchor="start", weight=600)


c1, c2 = T(5, "account numbers go", 1.5), T(5, "owners in another", 3.5)
c3, c4 = T(5, "balances in a third", 5.0), T(5, "read one file", 10.0)
cols = []
for j, d in enumerate((c1, c2, c3)):
    frame = fade(d, file_frame(j))
    cells = ""
    for i in range(3):
        x, y = filepos(j, i)
        sx_, sy = RX[j], 12 + i * 34                      # the row layout, above the files
        cells += move(d + 0.08 * i, sx_ - x, sy - y, acc_cell(j, i, x, y))
    cols.append(gone(c4 + 0.2, frame + cells) if j < 2 else frame + cells)
cols.append(fade(c4, rect(96, 226, 248, 46, "none", 10, LIME, 3)))
for i in range(3):
    cols.append(fade(c4 + 0.3 + 0.2 * i, acc_cell(2, i, *filepos(2, i), fill=LIME, stroke=LIME, ink=G)))
cols.append(caption("add up balances: read one file", c4 + 1.0, y=292))
figs["ColumnsApart"] = "\n".join(cols)

# ---------- 6 a row is a position ----------
d0, d1 = T(6, "By position", 4.0), T(6, "first in the owner", 6.0)
d2, d3 = T(6, "balance is first", 8.0), T(6, "visit to every", 10.0)
dq = T(6, "get Alice back", 3.0)
d4 = T(6, "weak spot", 13.0)
ps = [txt(104 + i * 80 + CW / 2, 114, i + 1, 13, MUT, code=True) for i in range(3)]
ps.append(txt(8, 114, "position", 13, MUT, anchor="start"))
for j in range(3):
    ps.append(file_frame(j) + "".join(acc_cell(j, i, *filepos(j, i)) for i in range(3)))
# The row to rebuild: three empty slots at the top.
ps.append(fade(dq, "".join(rect(RX[j], 44, CW, 30, "none", 5, MUT, 1.5, True) for j in range(3))
               + txt(180, 30, "Alice's whole row?", 14, LW, weight=600)))
ps.append(fade(d0, rect(99, 120, 82, 154, "none", 10, LIME, 3)))
for j, d in ((1, d1), (2, d2)):
    ps.append(fade(d, acc_cell(j, 0, *filepos(j, 0), fill=LIME, stroke=LIME, ink=G)))
for j in range(3):
    x, y = filepos(j, 0)
    d = d3 + 0.5 * j
    ps.append(fade(d, move(d, x - RX[j], y - 44, acc_cell(j, 0, RX[j], 44, fill=LIME, stroke=LIME, ink=G))))
    ps.append(pop(d, rect(x + CW - 14, y - 9, 20, 18, CORAL, 9) + txt(x + CW - 4, y + 5, j + 1, 13, INK, weight=600)))
ps.append(fade(d3 + 1.4, txt(180, 96, "three files visited for one row", 14, CORAL, weight=600)))
ps.append(fade(d4, txt(180, 294, "a row store reads one page", 13, LW)))
figs["SamePosition"] = "\n".join(ps)

# ---------- 7 the query ----------
e0, e1 = T(7, "million transfers", 1.5), T(7, "the block", 9.0)
e2, e3 = T(7, "the token", 11.0), T(7, "the amount", 12.0)
e4 = T(7, "sixty bytes", 13.0)
WID = tuple(WIDTHS.items())
OTHER = num(Q, "row_bytes_each") - sum(w for _, w in WID)
assert OTHER == 68 and num(Q, "needed_bytes_each") == 60
qy = [fade(e0, txt(180, 20, f"{num(Q, 'rows'):,} transfers, {num(Q, 'row_bytes_each')} bytes each", 14, LW, weight=600))]
rows_ = list(WID) + [("other", OTHER)]
for k, (name, w) in enumerate(rows_):
    y = 34 + k * 29
    qy.append(txt(76, y + 17, name, 13, MUT if name == "other" else LW, anchor="end", weight=600))
    qy.append(rect(84, y, w * 3.2, 23, MID if name == "other" else P, 4, None if name == "other" else MUT, 1.5))
    qy.append(txt(84 + w * 3.2 + 8, y + 16, f"{w} B", 12, MUT, anchor="start", code=True))
for name, d in (("block", e1), ("token", e2), ("amount", e3)):
    k = [n for n, _ in rows_].index(name)
    w = dict(rows_)[name]
    y = 34 + k * 29
    qy.append(g("grow", d, rect(84, y, w * 3.2, 23, LIME, 4)))
    qy.append(fade(d, txt(76, y + 17, name, 13, LIME, anchor="end", weight=600)))
qy.append(pop(e4, txt(180, 262, f"needed: {num(Q, 'needed_bytes_each')} of every {num(Q, 'row_bytes_each')} bytes", 16, LIME, weight=600)))
qy.append(fade(e1, txt(346, 50, "gives the day", 12, MUT, anchor="end")))
qy.append(txt(180, 290, "toy widths; other = row header and more", 12, MUT))
figs["TheQuery"] = "\n".join(qy)

# ---------- 8 the row store walk ----------
f0, f1 = T(8, "brings page after", 0.8), T(8, "Hashes and senders", 4.0)
f2, f3 = T(8, "picks out three", 6.0), T(8, "Twenty five thousand", 8.0)
f4, f5 = T(8, "two hundred megabytes", 10.0), T(8, "to use sixty", 12.0)
CX = [30 + i * 51 for i in range(6)]
sc = [rect(12, 8, 336, 108, P, 10, MID), txt(24, 25, f"desk (memory): one page, {num(Q, 'rows_per_page')} rows", 12, MUT, anchor="start")]
for i, name in enumerate(COLS):
    sc.append(txt(CX[i] + 23, 43, name, 12, LW, weight=600))
page_rows = ""
for r in range(3):
    page_rows += "".join(rect(CX[i], 50 + r * 20, 46, 16, MID, 3) for i in range(6))
sc.append(fade(f0, page_rows))
sc.append(fade(f1, "".join(rect(CX[i], 50 + r * 20, 46, 16, CORAL, 3) for i in (1, 2, 3) for r in range(3))))
sc.append(fade(f2, "".join(rect(CX[i], 50 + r * 20, 46, 16, LIME, 3) for i in NEED for r in range(3))))
# The shelf of pages: one square is 250 pages.
PGS = num(Q, "pages")
assert PGS == 25000
GN, GY = 100, 130
sq = lambda n: (14 + (n % 20) * 16.8, GY + (n // 20) * 15)
sc.append("".join(rect(*sq(n), 13, 12, MID, 2) for n in range(GN)))
span = max(f3 - f0 - 0.3, 1.5)
sc += [fade(f0 + 0.3 + span * n / GN, rect(*sq(n), 13, 12, CORAL, 2)) for n in range(GN)]
sc.append(fade(f3, txt(180, 222, f"{PGS:,} pages (a square is {PGS // GN})", 13, LW, weight=600)))
sc.append(fade(f4, txt(14, 248, "moved", 13, MUT, anchor="start")) + g("grow", f4, rect(66, 236, 220, 16, CORAL, 4))
          + fade(f4 + 0.8, txt(294, 249, f"{ROW_MB} MB", 13, CORAL, anchor="start", code=True, weight=600)))
sc.append(fade(f5, txt(14, 276, "used", 13, MUT, anchor="start")) + g("grow", f5, rect(66, 264, 65, 16, LIME, 4))
          + fade(f5 + 0.6, txt(139, 277, f"{COL_MB} MB", 13, LIME, anchor="start", code=True, weight=600)))
figs["RowScan"] = "\n".join(sc)

# ---------- 9 the column store walk ----------
h0, h1 = T(9, "the block", 1.5), T(9, "token and", 3.0)
h2, h3 = T(9, "amount files", 4.0), T(9, "never opened", 7.0)
h4, h5 = T(9, "sixty megabytes", 9.0), T(9, "Ask for every", 13.0)
cs = [txt(180, 18, "one file per column", 13, MUT)]
for i in range(6):
    cs.append(column_strip(i, 40, 4, h=18))
for i, d in zip(NEED, (h0, h1, h2)):
    cs.append(fade(d, column_strip(i, 40, 4, color=LIME, h=18)))
cs.append(during(h3, h5, "".join(txt(strip_x(i) + 26, 156, "skipped", 12, MUT, weight=600) for i in (1, 2, 3))))
cs.append(fade(h5, "".join(column_strip(i, 40, 4, color=CORAL, h=18) for i in (1, 2, 3))))
bars = [("row store", ROW_MB, CORAL, h4, 180), ("three columns", COL_MB, LIME, h4 + 0.3, 210)]
for name, val, col, d, y in bars + [("all six", ALL_MB, CORAL, h5 + 0.6, 240)]:
    w = float(val) * 0.82
    cs.append(fade(d, txt(108, y + 14, name, 13, LW, anchor="end", weight=600)))
    cs.append(g("grow", d, rect(116, y, w, 18, col, 4)))
    cs.append(fade(d + 0.7, txt(116 + w + 8, y + 14, f"{val} MB", 13, col, anchor="start", code=True, weight=600)))
cs.append(caption("the win is what you leave out", h5 + 1.4, y=288))
figs["ColumnScan"] = "\n".join(cs)

# ---------- 10 dictionary ----------
i0, i1 = T(10, "A million rows", 2.0), T(10, "write each address", 6.0)
i2, i3 = T(10, "one byte code", 9.0), T(10, "shrinks about", 12.0)
SEQ = [0, 1, 0, 2, 0, 1]
ADDR = ["0xA11…", "0xB0b…", "0xCaf…"]
CC = [LIME, LW, MUT]
dc = [txt(62, 20, "token column", 13, LW, weight=600)]
for k, c in enumerate(SEQ):
    y = 30 + k * 27
    long_ = cell(14, y, 96, 23, ADDR[c], P, CC[c], CC[c], 13, code=True)
    short = cell(40, y, 44, 23, c, CC[c], CC[c], G, 14, code=True)
    dc.append(fade(i0 + 0.12 * k, out(i2 + 0.1 * k, long_)))
    dc.append(fade(i2 + 0.1 * k + 0.15, short))
dc.append(fade(i0, txt(118, 110, "20 bytes", 12, MUT, anchor="start")) if False else "")
dc.append(fade(i1, rect(168, 40, 178, 118, P, 10, LIME) + txt(257, 60, "dictionary, kept once", 13, LIME, weight=600)))
for c, name in enumerate(("coin A", "coin B", "coin C")):
    y = 72 + c * 27
    dc.append(pop(i1 + 0.3 * (c + 1), cell(178, y, 30, 22, c, CC[c], CC[c], G, 13, code=True)
                  + txt(216, y + 16, ADDR[c], 13, CC[c], anchor="start", code=True)
                  + txt(338, y + 16, name, 12, MUT, anchor="end")))
dc.append(fade(i2, txt(62, 204, f"{CODE} byte a row", 13, LIME, weight=600)))
dc.append(fade(i0, txt(14, 232, "plain", 13, MUT, anchor="start")) + g("grow", i0 + 0.2, rect(90, 220, 200, 16, CORAL, 4))
          + fade(i0 + 0.9, txt(298, 233, f"{mb(num(C, 'token_plain'))} MB", 13, CORAL, anchor="start", code=True)))
dc.append(fade(i3, txt(14, 260, "codes", 13, MUT, anchor="start")) + g("grow", i3, rect(90, 248, 10, 16, LIME, 3))
          + fade(i3 + 0.5, txt(108, 261, f"{mb(num(C, 'token_dictionary'))} MB", 13, LIME, anchor="start", code=True)))
dc.append(caption("about twenty times smaller", i3 + 0.8, y=290))
figs["Dictionary"] = "\n".join(dc)

# ---------- 11 runs ----------
j0, j1 = T(11, "arrival order", 0.5), T(11, "counting repeats", 2.5)
j2, j3 = T(11, "sort the rows", 5.0), T(11, "coin A six", 7.0)
j4, j5 = T(11, "Three short notes", 10.0), T(11, "Every other column", 13.0)
mix = [c for c, (_, n) in enumerate(COINS) for _ in range(n * 20 // ROWS)]
assert len(mix) == 20
random.Random(7).shuffle(mix)
order = sorted(range(20), key=lambda k: (mix[k], k))          # position after the sort
sx = lambda k: 11 + k * 17
rn = [fade(j0, txt(11, 22, "coin codes, one per row", 13, LW, anchor="start", weight=600))]
rn.append(txt(11, 98, "amounts, numbered by row", 13, LW, anchor="start", weight=600))
for new, old in enumerate(order):
    c = mix[old]
    d = j2 + 0.02 * new
    top = cell(sx(new), 32, 16, 28, "ABC"[c], CC[c], CC[c], G, 13)
    bot = cell(sx(new), 108, 16, 28, old + 1, P, CC[c], CC[c], 12)
    rn.append(move(d, sx(old) - sx(new), 0, top))
    # The amounts follow a moment later, when the narration says so.
    rn.append(move(j5 + 0.02 * new, sx(old) - sx(new), 0, bot))
rn.append(during(j1, j2, txt(180, 80, f"arrival order: {num(C, 'token_runs_in_arrival_order'):,} runs, {mb(num(C, 'token_rle_in_arrival_order'))} MB", 13, CORAL, weight=600)))
runs = [(f"{name} × {n:,}", col) for (name, n), col in zip(COINS, (LIME, LW, MUT))]
for k, (s, col) in enumerate(runs):
    rn.append(pop(j3 + 0.45 * k, rect(70, 154 + k * 33, 220, 28, col, 7) + txt(180, 173 + k * 33, s, 14, G, weight=600, code=True)))
rn.append(fade(j4, txt(180, 270, f"{len(COINS)} runs + dictionary: {num(C, 'token_rle_sorted')} bytes", 14, LIME, weight=600)))
rn.append(caption("every column moves in the same order", j5 + 0.6, color=LW, y=292, fs=13))
figs["Runs"] = "\n".join(rn)

# ---------- 12 numbers ----------
k0, k1 = T(12, "blocks climb", 1.0), T(12, "store just the step", 3.0)
k2, k3 = T(12, "drop the empty", 7.0), T(12, "three columns shrink", 9.0)
k4, k5 = T(12, "under six", 11.0), T(12, "thirty five times", 13.0)
blocks = [int(v) for v in C["sample_blocks"].split()]
amt, _, nbytes = C["sample_amount"].split()
nbytes = int(nbytes)                          # stored size in the toy code
vbytes = num(C, "sample_amount_value_bytes")  # bytes that are not leading zeros
WA = WIDTHS["amount"]
nm = [txt(12, 18, "block", 13, LW, anchor="start", weight=600)]
for k, b in enumerate(blocks):
    x = 12 + k * 86
    nm.append(cell(x, 26, 78, 26, f"{b:,}", P, LW, LW, 13, code=True) if k == 0
              else out(k1 + 0.2 * k, cell(x, 26, 78, 26, f"{b:,}", P, LW, LW, 13, code=True))
              + fade(k1 + 0.2 * k + 0.15, cell(x, 26, 78, 26, f"+{b - blocks[k - 1]}", LIME, LIME, G, 14, code=True)))
nm.append(fade(k0, txt(348, 18, "sorted, small steps", 12, MUT, anchor="end")))
nm.append(txt(12, 80, f"amount: {WA} bytes", 13, LW, anchor="start", weight=600))
empty = WA - vbytes
bx = lambda k: 12 + (k % 16) * 21
by = lambda k: 90 + (k // 16) * 22
nm.append(out(k2 + 0.3, "".join(rect(bx(k), by(k), 18, 18, P, 3, MID, 1.5) + txt(bx(k) + 9, by(k) + 13, "0", 12, MUT, code=True) for k in range(empty))))
nm.append("".join(rect(bx(k), by(k), 18, 18, LIME, 3) for k in range(empty, WA)))
nm.append(fade(k2 + 0.5, txt(12, 104, f"drop {empty} zeros, store it in {nbytes} bytes", 13, LIME, anchor="start", weight=600)))
for name, val, col, d, y in (("row store", ROW_MB, CORAL, k3, 148), ("3 columns", COL_MB, LW, k3 + 0.4, 180), ("3 packed", ENC_MB, LIME, k4, 212)):
    w = max(float(val) * 1.05, 6)
    nm.append(fade(d, txt(84, y + 15, name, 13, LW, anchor="end", weight=600)))
    nm.append(g("grow", d, rect(92, y, w, 20, col, 4)))
    nm.append(fade(d + 0.6, txt(92 + w + 6, y + 15, f"{val} MB", 13, col, anchor="start", code=True, weight=600)))
nm.append(pop(k5, txt(180, 264, f"about {round(float(C['row_scan_over_encoded']))} times less to read", 16, LIME, weight=600)))
nm.append(txt(180, 290, "toy model", 12, MUT))
figs["Numbers"] = "\n".join(nm)

# ---------- 13 batches ----------
v0, v1 = T(13, "long list", 2.0), T(13, "hands the processor", 5.0)
v2, v3 = T(13, "not one row", 7.0), T(13, "single instruction", 11.0)
VALS = tuple(int(v) for v in B["values"].split())
LANES = num(B, "lanes")
vx = lambda k: 14 + k * 42
vc = [txt(14, 22, "one at a time", 13, LW, anchor="start", weight=600),
      txt(14, 132, "a batch at a time", 13, LW, anchor="start", weight=600)]
vc.append(fade(v0, "".join(cell(vx(k), 32, 38, 30, v, P, LW, LW, 14, code=True) for k, v in enumerate(VALS))))
vc.append(fade(v1, "".join(cell(vx(k), 142, 38, 30, v, P, LW, LW, 14, code=True) for k, v in enumerate(VALS))))
step = 0.45
for k, v in enumerate(VALS):
    vc.append(fade(v2 + step * k, cell(vx(k), 32, 38, 30, v, CORAL, CORAL, INK, 14, code=True)))
    vc.append(pop(v2 + step * k, txt(vx(k) + 19, 82, "+", 18, CORAL, weight=600)))
for b in range(num(B, "batched")):
    d = v3 + 0.6 * b
    vc.append(fade(d, "".join(cell(vx(k), 142, 38, 30, VALS[k], LIME, LIME, G, 14, code=True) for k in range(LANES * b, LANES * b + LANES))))
    vc.append(pop(d, rect(vx(LANES * b), 180, 164, 26, P, 8, LIME) + txt(vx(LANES * b) + 82, 198, f"+ {LANES} at once", 14, LIME, weight=600)))
vc.append(fade(v2 + step * 7, txt(180, 104, f"{num(B, 'one_at_a_time')} instructions", 14, CORAL, weight=600)))
vc.append(fade(v3 + 0.9, txt(180, 234, f"{num(B, 'batched')} instructions", 14, LIME, weight=600)))
vc.append(txt(180, 262, f"toy: {LANES} values in a batch", 12, MUT))
vc.append(caption("DuckDB and ClickHouse work in batches", v3 + 1.2, color=LW, y=290, fs=13))
figs["Batches"] = "\n".join(vc)

# ---------- 14 writes ----------
w0, w1 = T(14, "new transfer must", 2.0), T(14, "every column file", 3.0)
w2, w3 = T(14, "rewriting them", 6.0), T(14, "collect new rows", 9.0)
w4, w5 = T(14, "big sorted batches", 11.0), T(14, "rarely changes", 15.0)
fx = lambda i: strip_x(i)
wr = [pop(w0, pill(110, 6, 140, 28, "new transfer", stroke=LW))]
for i, name in enumerate(COLS):
    wr.append(rect(fx(i), 192, 52, 50, P, 6, MUT, 1.5) + txt(fx(i) + 26, 258, name, 12, LW, weight=600))
for i in range(6):
    d = w1 + 0.22 * i
    wr.append(during(d, w3, line(180, 36, fx(i) + 26, 190, CORAL, 2) + head_d(fx(i) + 26, 192, CORAL)))
    wr.append(fade(d + 0.2, rect(fx(i) + 8, 226, 36, 10, LW, 2)))
wr.append(during(w1 + 1.3, w3, rect(96, 92, 168, 28, G, 8, CORAL) + txt(180, 111, f"{len(COLS)} places to write", 13, CORAL, weight=600)))
wr.append(during(w2, w3, "".join(rect(fx(i) - 2, 190, 56, 54, "none", 7, CORAL, 3) for i in range(6))))
wr.append(fade(w3, rect(60, 44, 240, 92, P, 10, LIME) + txt(180, 63, "memory: new rows", 13, LIME, weight=600)))
for r in range(4):
    wr.append(up(w3 + 0.3 + 0.3 * r, rect(76, 72 + r * 15, 208, 11, LW, 3)))
for i in range(6):
    wr.append(arrow_down(fx(i) + 26, 140, 190, w4, LIME))
    wr.append(fade(w4 + 0.5, rect(fx(i) + 8, 198, 36, 26, LIME, 3)))
wr.append(caption("one big batch, not many small writes", w4 + 0.8, color=LIME, y=290, fs=13))
figs["Writes"] = "\n".join(wr)

# ---------- 15 reorg ----------
z0, z1 = T(15, "replace its newest", 1.0), T(15, "Deleting from packed", 5.0)
z2, z3 = T(15, "final blocks", 8.0), T(15, "cancelling row", 10.0)
z4 = T(15, "later merge", 12.0)
assert R["rows_before_merge"] == "4 rows_after_merge 2"
TX = (30, 104, 210, 290)
RW = [R[f"row{i}"].split() for i in range(4)]
(B1, W1, A1, _), (B2, W2, A2, _), (B3, W3, A3, _), (B4, W4, A4, S4) = RW
assert (B4, W4, A4, S4) == (B3, W3, A3, "-1") and R["dropped_block"] == B3


def trow(y, b, who, amount, sign, color=LW, ink=LW, fill=P):
    s = rect(20, y, 320, 28, fill, 5, color, 1.5)
    for x, v in zip(TX, (b, who, amount, sign)):
        s += txt(x, y + 19, v, 14, ink, anchor="start", code=True)
    return s


ro = [txt(x, 24, h, 12, MUT, anchor="start") for x, h in zip(TX, ("block", "who", "amount", "sign"))]
ro.append(trow(34, B1, W1, A1, "+1") + trow(68, B2, W2, A2, "+1"))
ro.append(gone(z4 + 0.4, trow(102, B3, W3, A3, "+1")))
ro.append(during(z0, z4, rect(18, 100, 324, 32, "none", 6, CORAL, 3) + txt(180, 190, f"block {B3} was replaced", 14, CORAL, weight=600)))
ro.append(during(z1, z3, txt(180, 214, "deleting inside packed columns: costly", 13, CORAL)))
ro.append(during(z2, z3, txt(180, 238, "or load only final blocks", 13, LIME, weight=600)))
ro.append(fade(z3, gone(z4 + 0.4, g("slide2", z3, trow(136, B4, W4, A4, S4, color=LIME, ink=LIME)))))
ro.append(txt(30, 270, "volume", 14, LW, anchor="start", weight=600))
ro.append(out(z3 + 0.7, txt(104, 271, R["before"], 20, CORAL, anchor="start", code=True, weight=600)))
ro.append(fade(z3 + 0.95, txt(104, 271, R["after_cancel"], 20, LIME, anchor="start", code=True, weight=600)))
ro.append(fade(z4 + 0.5, txt(340, 270, "merge removes the pair", 13, LIME, anchor="end", weight=600)))
figs["Reorg"] = "\n".join(ro)

# ---------- 16 one log, two stores ----------
l0, l1 = T(16, "row store", 2.0), T(16, "through a log", 6.0)
l2, l3 = T(16, "column store", 7.0), T(16, "AWS publishes", 12.0)
l4 = T(16, "Dune", 16.0)
lg = [txt(14, 20, "log of new events", 13, LW, anchor="start", weight=600)]
for k in range(6):
    lg.append(up(0.3 + 0.2 * k, cell(14 + k * 56, 30, 50, 30, k + 1, P, LW, LW, 14, code=True)))
lg.append(pop(l0, rect(14, 118, 152, 94, P, 10, LW) + txt(90, 138, "row store", 14, LW, weight=600)
              + txt(90, 158, "live ledger", 12, MUT)))
for r, (who, bal) in enumerate((("Alice", "100"), ("Bob", "50"))):
    y = 166 + r * 21
    lg.append(fade(l0 + 0.4, rect(24, y, 132, 18, LW, 4) + txt(32, y + 13, who, 12, G, anchor="start", weight=600)
                   + txt(148, y + 13, bal, 12, G, anchor="end", code=True)))
lg.append(pop(l2, rect(194, 118, 152, 94, P, 10, LIME) + txt(270, 138, "column store", 14, LIME, weight=600)
              + txt(270, 158, "reports", 12, MUT)))
for i in range(3):
    lg.append(fade(l2 + 0.4 + 0.15 * i, "".join(rect(224 + i * 34, 166 + k * 13, 24, 10, LIME, 2) for k in range(3))))
lg.append(arrow_down(90, 64, 114, l1, LW))
lg.append(arrow_down(270, 64, 114, l1 + 0.3, LIME))
lg.append(up(l3, pill(14, 226, 332, 28, "AWS: Ethereum data as Parquet", stroke=MUT, fs=13)))
lg.append(up(l4, pill(14, 260, 332, 28, "Dune: chain tables in columns", stroke=MUT, fs=13)))
figs["OneLog"] = "\n".join(lg)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = "\n".join(l for l in body.split("\n") if l)
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(body + "\n")
print(len(figs), "figures written")
