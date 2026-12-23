"""Generate the db-index-design short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/db-index-design/figures.py \
           src/components/shorts/figures/db-index-design
Positions and counts come from sims/. Animation timings come from the narration's word
timings in public/shorts/db-index-design/audio/manifest.json; without it, placeholders
are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import _table as tb  # noqa: E402
import accounts  # noqa: E402
import candidates as C  # noqa: E402
import traps as X  # noqa: E402

OUT = sys.argv[1]
SLUG = "db-index-design"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- numbers from the sims ----------
rows = C.rows
N, PAGES = tb.ROWS, tb.PAGES
ALICE_KEY = tb.ALICE
HITS = C.NONE["hits"]                                  # Alice's rows, newest first
BLK = lambda i: rows[i]["block"]
ALICE_PAGES = sorted({tb.page_of(i) for i in HITS})


def positions(index, column):
    return [n for n, (key, i) in enumerate(index.entries) if rows[i][column] == ALICE_KEY]


POS_BLOCK = positions(C.BLOCK, "to")
POS_BLOCK_TO = positions(C.BLOCK_TO, "to")
POS_TO_BLOCK = positions(C.TO_BLOCK, "to")
POS_FROM = positions(X.FROM_BLOCK, "from")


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
    return f'<g class="{cls}" style="--d:{max(d, 0):.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def out(d, inner):
    return g("out", d, inner)


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


def rise(t, dx, dy, inner):
    """Appear at t, sliding in from (dx, dy) away."""
    return fade(t, g("move", t, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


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


def drawn(path, d, color=LIME, w=3):
    """A path that draws itself at d and is hidden before it."""
    return fade(d, f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def head_d(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 -8 h10 z" fill="{color}"/>'


def head_r(x, y, color):
    return f'<path d="M{x:g} {y:g} l-8 -5 v10 z" fill="{color}"/>'


def head_l(x, y, color):
    return f'<path d="M{x:g} {y:g} l8 -5 v10 z" fill="{color}"/>'


def cross(x, y, r=9, color=CORAL):
    return line(x - r, y - r, x + r, y + r, color, 4) + line(x - r, y + r, x + r, y - r, color, 4)


def caption(s, d, color=LIME, y=290, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def chip(cx, y, s, w, fill=LW, ink=G, fs=13, h=28, code=False, stroke=None):
    return rect(cx - w / 2, y, w, h, fill, 8, stroke) + txt(cx, y + h / 2 + fs * 0.36, s, fs, ink, weight=600, code=code)


# the index, drawn as one long sorted strip
BX, BW = 12, 336


def px(n):
    return BX + BW * n / N


def bar(y, label, h=24):
    return txt(BX, y - 7, label, 13, LW, "start", weight=600) + rect(BX, y, BW, h, P, 4, MID)


def tick(n, y, h=24, color=LIME, w=2):
    return rect(px(n) - w / 2, y + 2, w, h - 4, color, 0)


def sweep(y, t0, t1, stop=0, h=24, color=CORAL, seg=48):
    """The strip filling from its newest (right) end back to position stop."""
    left = px(stop)
    w = (BX + BW - left) / seg
    step = max(t1 - t0, 0.8) / seg
    return "".join(fade(t0 + i * step, rect(BX + BW - (i + 1) * w, y + 3, w + 0.4, h - 6, color, 0)) for i in range(seg))


# the table, drawn as its 250 pages
COLS = 25
assert PAGES % COLS == 0
GH = PAGES // COLS * 10


def cell_xy(page, y0):
    r, c = divmod(page - 1, COLS)
    return 18 + c * 13, y0 + r * 10


def cell(page, y0, color):
    x, y = cell_xy(page, y0)
    return rect(x, y, 11, 8, color, 2)


def grid(y0):
    return "".join(cell(p, y0, MID) for p in range(1, PAGES + 1))


def light_rows(y0, t0, t1, color=CORAL):
    """Light every page, a row of the grid at a time."""
    n = PAGES // COLS
    step = max(t1 - t0, 0.8) / n
    return "".join(fade(t0 + r * step, "".join(cell(r * COLS + c + 1, y0, color) for c in range(COLS))) for r in range(n))


def light_pages(y0, pages, t0, span, color=LIME):
    step = span / max(len(pages), 1)
    return "".join(pop(t0 + i * step, cell(p, y0, color)) for i, p in enumerate(pages))


QUERY = "to Alice, newest first"


def query_chip(d=0.0, s=QUERY, w=230, y=6):
    inner = chip(180, y, s, w)
    return pop(d, inner) if d else inner


def entry(x, y, w, a, b, fill=P, ink=LW, stroke=MID, h=24, fs=13):
    return rect(x, y, w, h, fill, 5, stroke) + txt(x + 8, y + h / 2 + fs * 0.36, a, fs, ink, "start", weight=600) + \
        txt(x + w - 8, y + h / 2 + fs * 0.36, b, fs, ink, "end", code=True, weight=600)


figs = {}

# ---------- cover ----------
f = [query_chip(0, "transfers to Alice, newest first", 260, 8)]
f.append(fade(0.4, bar(70, "index: block, then receiver") + "".join(tick(n, 70) for n in POS_BLOCK_TO)))
f.append(fade(0.8, bar(140, "index: receiver, then block") + rect(px(POS_TO_BLOCK[0]) - 3, 137, 6, 30, LIME, 2)))
rx = px(POS_TO_BLOCK[0])
f.append(fade(1.2, line(rx, 167, 70, 196, LIME, 2) + line(rx, 167, 290, 196, LIME, 2) +
              rect(70, 196, 220, 60, P, 8, LIME)))
for i, r in enumerate(HITS[:2]):
    f.append(fade(1.4 + i * 0.2, entry(80, 202 + i * 26, 200, "Alice", BLK(r), MID, stroke=MID, h=22)))
f.append(fade(1.9, txt(180, 116, "scattered", 13, CORAL, weight=600)))
f.append(caption("column order decides", 2.2, y=284, fs=15))
figs["Cover"] = "\n".join(f)

# ---------- 2: an index, and still every row ----------
ta = T(2, "asks", 0.8)
th = T(2, "holds", 3.0)
ti = T(2, "added an index", 5.0)
ts = T(2, "Still", 7.0)
tw = T(2, "Why", 10.0)
f = [query_chip(ta)]
f.append(fade(0.3, grid(100) + txt(18, 92, f"the table: {N:,} rows, {PAGES} pages", 13, MUT, "start")))
f.append(pop(ti, chip(180, 44, "index on block ✓", 160, P, LIME, stroke=LIME)))
f.append(light_rows(100, ts, max(tw - 0.3, ts + 1.6)))
f.append(pop(max(tw - 0.6, ts + 1.4), txt(180, 228, f"{C.R['block']['rows']:,} rows checked", 17, CORAL, weight=600)))
f.append(pop(tw, chip(180, 250, "Why?", 90, LIME, G, 18, 36)))
figs["SlowScan"] = "\n".join(f)

# ---------- 4: phone-book order ----------
tco = T(4, "composite index", 1.5)
tph = T(4, "phone book", 3.0)
th = T(4, "Here", 6.5)
ta = T(4, "Alice's entries", 9.0)
tbob = T(4, "Bob's come", 11.0)
EY = lambda i: 58 + i * 34
f = [fade(0.2, txt(180, 26, "index on (owner, account)", 15, LW, code=True, weight=600))]
f.append(fade(tph, txt(40, 46, "owner", 12, MUT, "start") + txt(204, 46, "account", 12, MUT, "end")))
for start, (o, a) in enumerate(accounts.UNSORTED):
    end = accounts.INDEX.index((o, a))
    dy = EY(start) - EY(end)
    fill = LW if o == "Alice" else P
    ink = G if o == "Alice" else LW
    inner = entry(30, EY(end), 182, o, a, fill, ink, MUT, 28, 14)
    f.append(fade(0.4 + start * 0.1, g("move", th, inner, f";--dx:0px;--dy:{dy:g}px")))


def bracket(y0, y1, color):
    return f'<path d="M222 {y0} h8 v{y1 - y0} h-8" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'


f.append(fade(ta, bracket(EY(0) + 2, EY(2) + 26, LIME) + txt(240, EY(1) + 12, "Alice:", 14, LIME, "start", weight=600) +
              txt(240, EY(1) + 30, "one run", 14, LIME, "start", weight=600)))
f.append(fade(tbob, bracket(EY(3) + 2, EY(5) + 26, LW) + txt(240, EY(4) + 19, "then Bob", 14, LW, "start", weight=600)))
f.append(caption("first column, then second", tbob + 0.8, y=286))
figs["PhoneOrder"] = "\n".join(f)

# ---------- 5: the first column decides ----------
ta = T(5, "Ask for Alice's", 1.0)
tj = T(5, "jumps to her run", 3.0)
to = T(5, "already in number order", 4.5)
ts = T(5, "account seven", 6.5)
tnw = T(5, "says nothing", 9.0)
tr = T(5, "reads entry after entry", 11.0)
tall = T(5, "all", 13.0)
EY = lambda i: 58 + i * 34
f = []
for i, (o, a) in enumerate(accounts.INDEX):
    f.append(entry(30, EY(i), 150, o, a, LW if o == "Alice" else P, G if o == "Alice" else LW, MUT, 28, 14))
at = accounts.run_of("Alice")
f.append(during(ta, ts, chip(282, 52, "owner Alice", 130, LW, G, 14)))
f.append(during(tj, ts, f'<path d="M262 82 C262 110 230 {EY(1) + 14} 192 {EY(1) + 14}" fill="none" stroke="{LIME}" stroke-width="3"/>' + head_l(184, EY(1) + 14, LIME) +
                rect(27, EY(at[0]) - 3, 156, len(at) * 34, "none", 8, LIME, 3)))
f.append(during(to, ts, txt(282, EY(2) + 20, "in order: " + ", ".join(str(accounts.INDEX[i][1]) for i in at), 13, LIME)))
f.append(pop(ts, chip(282, 52, f"account {accounts.WANTED}", 130, CORAL, INK, 14)))
f.append(pop(tnw, txt(282, 108, "where? no jump", 14, CORAL, weight=600)))
step = max(tall + 0.4 - tr, 1.8) / len(accounts.INDEX)
for i, (o, a) in enumerate(accounts.INDEX):
    d = tr + i * step
    found = a == accounts.WANTED
    f.append(fade(d, rect(27, EY(i) - 2, 156, 32, "none", 7, LIME if found else CORAL, 3) +
                  (txt(192, EY(i) + 20, "✓ found", 14, LIME, "start", weight=600) if found else
                   txt(192, EY(i) + 20, "✗", 15, CORAL, "start", weight=600))))
f.append(caption("only the first column can jump", tall + 0.6, y=286))
figs["FirstColumn"] = "\n".join(f)

# ---------- 6: block first ----------
tbk = T(6, "Walking the block index", 2.0)
tfree = T(6, "newest first", 4.0)
tno = T(6, "cannot tell", 6.0)
trd = T(6, "reads all ten thousand", 8.0)
tfe = T(6, "fetches every row", 10.0)
treal = T(6, "A real database", 12.0)
r = C.R["block"]
f = [query_chip()]
f.append(fade(0.2, bar(62, "index: block") + txt(348, 55, "newest →", 12, MUT, "end")))
f.append(fade(tfree, line(344, 98, 250, 98, LIME, 3) + head_l(242, 98, LIME) + txt(236, 102, "read backward", 13, LIME, "end")))
for i, x in enumerate((60, 140, 220, 300)):
    f.append(during(tno + i * 0.15, trd, txt(x, 79, "?", 17, CORAL, weight=600)))
f.append(sweep(62, trd, tfe + 0.3))
f.append(fade(0.2, grid(116)))
f.append(light_rows(116, trd + 0.2, tfe + 0.6))
f.append(fade(trd, txt(18, 236, "entries read", 13, MUT, "start")))
f.append(pop(tfe - 0.2, txt(166, 236, f"{r['entries']:,}", 16, CORAL, "end", code=True, weight=600)))
f.append(fade(tfe, txt(194, 236, "rows fetched", 13, MUT, "start")))
f.append(pop(tfe + 0.5, txt(342, 236, f"{r['rows']:,}", 16, CORAL, "end", code=True, weight=600)))
f.append(pop(treal + 0.4, rect(24, 250, 312, 40, P, 10, MID) +
             txt(180, 275, f"likelier: read {PAGES} pages, then sort", 14, LW, weight=600)))
figs["BlockIndex"] = "\n".join(f)

# ---------- 7: block, then receiver ----------
tsec = T(7, "put it second", 1.0)
tbt = T(7, "Block, then receiver", 2.5)
tchk = T(7, "index itself can check", 4.0)
tonly = T(7, "only Alice's twenty", 5.5)
tsp = T(7, "spread along", 7.5)
tall = T(7, "All ten thousand", 9.5)
tsk = T(7, "Some databases", 11.5)
tfar = T(7, "far too many", 15.0)
r = C.R["block_to"]
f = [query_chip()]
f.append(fade(tsec, bar(62, "index: block, then receiver")))
f.append(sweep(62, tall, tall + 1.2, color=CORAL))
for k, n in enumerate(POS_BLOCK_TO):
    f.append(pop(tsp + k * 0.05, tick(n, 62, w=2.5)))
f.append(fade(tsp, txt(180, 101, "Alice's entries, all over", 13, LIME)))
f.append(fade(0.2, grid(116)))
f.append(light_pages(116, ALICE_PAGES, tonly, 0.9))
f.append(fade(tall, txt(18, 236, "entries read", 13, MUT, "start")))
f.append(pop(tall + 1.0, txt(166, 236, f"{r['entries']:,}", 16, CORAL, "end", code=True, weight=600)))
f.append(fade(tonly, txt(194, 236, "rows fetched", 13, MUT, "start")))
f.append(pop(tonly + 0.5, txt(342, 236, f"{r['rows']}", 16, LIME, "end", code=True, weight=600)))
f.append(fade(tsk, rect(24, 248, 312, 44, P, 10, MID) + txt(180, 266, "skipping helps only if the first", 13, LW) +
              txt(180, 283, "column has few values", 13, LW)))
f.append(fade(tfar, rect(24, 248, 312, 44, "none", 10, CORAL, 2)))
figs["WrongOrder"] = "\n".join(f)

# ---------- 8: receiver, then block ----------
tsw = T(8, "Receiver, then block", 1.0)
trun = T(8, "one run", 3.0)
tord = T(8, "already in block order", 4.5)
twalk = T(8, "walks down the tree", 6.5)
tread = T(8, "reads twenty entries", 8.5)
tdone = T(8, "No sorting", 10.5)
rx = px(POS_TO_BLOCK[0])
f = [query_chip()]
f.append(fade(0.2, bar(66, "index: receiver, then block")))
f.append(pop(trun, rect(rx - 3, 63, 6, 30, LIME, 2)))
f.append(fade(trun + 0.3, line(rx, 94, 60, 122, LIME, 2) + line(rx, 94, 300, 122, LIME, 2) +
              rect(60, 122, 240, 118, P, 8, LIME)))
shown = [HITS[-1], HITS[-2], None, HITS[1], HITS[0]]
for i, h in enumerate(shown):
    y = 128 + i * 22
    inner = txt(180, y + 14, f"… {len(HITS) - 4} more …", 13, MUT) if h is None else entry(70, y, 220, "Alice", BLK(h), MID, LW, MID, 19, 13)
    f.append(fade(tord + i * 0.15, inner))
f.append(drawn(f"M180 36 C {rx:g} 40 {rx:g} 44 {rx:g} 58", twalk, LIME, 3))
f.append(drawn("M320 228 L320 138", tread, LIME, 3))
f.append(fade(tread + 0.6, head_d(320, 130, LIME).replace("l-5 -8 h10", "l-6 9 h12") + txt(330, 252, "newest first", 12, LIME, "end")))
f.append(pop(tdone, chip(100, 254, f"{C.R['to_block']['entries']} entries", 130, LIME, G, 15, 34)))
f.append(pop(tdone + 0.4, chip(240, 254, "no sort", 100, LIME, G, 15, 34)))
figs["RightOrder"] = "\n".join(f)

# ---------- 9: the walk ----------
tend = T(9, "tree leads", 1.0)
tnew = T(9, "her newest entry", 3.0)
tfet = T(9, "fetch that table page", 6.0)
tback = T(9, "Step back", 8.0)
t2 = T(9, "fetch again", 10.0)
tall = T(9, "Twenty entries", 12.0)
tsc = T(9, "scattered", 14.0)
last = POS_TO_BLOCK[-3:]
assert [C.TO_BLOCK.entries[n][1] for n in last] == HITS[2::-1]
after = C.TO_BLOCK.entries[POS_TO_BLOCK[-1] + 1][1]
assert rows[after]["to"] != ALICE_KEY
EX = [30, 108, 186]
f = [txt(180, 22, "index: receiver, then block", 13, MUT)]
f.append(rect(148, 30, 64, 22, P, 5, MID))
for x in (60, 180, 300):
    f.append(line(180, 52, x, 76))
f.append(rect(30, 76, 60, 18, MID, 4) + rect(270, 76, 60, 18, MID, 4))
f.append(rect(150, 76, 60, 18, MID, 4))
f.append(line(180, 94, 180, 112))
f.append(rect(10, 112, 340, 46, P, 8, MID))
f.append(txt(20, 140, "…", 14, MUT))
for k, n in enumerate(last):
    h = C.TO_BLOCK.entries[n][1]
    f.append(entry(EX[k], 121, 76, "Alice", BLK(h), MID, LW, MID, 28, 12))
f.append(entry(270, 121, 74, rows[after]["to"], BLK(after), P, MUT, MID, 28, 12))
f.append(drawn("M180 52 L180 76", tend) + fade(tend, rect(148, 30, 64, 22, "none", 5, LIME, 3)))
f.append(fade(tend + 0.4, rect(150, 76, 60, 18, LIME, 4)))
f.append(drawn("M180 94 L180 112", tend + 0.6))
f.append(during(tnew, tback, rect(EX[2], 121, 76, 28, "none", 5, LIME, 3)))
f.append(during(tback, tall, rect(EX[1], 121, 76, 28, "none", 5, LIME, 3)))
f.append(during(tback, t2 + 0.8, f'<path d="M{EX[2] + 38} 110 C {EX[2] + 20} 96 {EX[1] + 60} 96 {EX[1] + 42} 108" fill="none" stroke="{LIME}" stroke-width="2.5"/>' + head_d(EX[1] + 40, 112, LIME)))


def page_box(x, h, d):
    inner = rect(x, 188, 104, 48, LW, 8) + txt(x + 52, 207, f"page {tb.page_of(h)}", 13, G, weight=600) + \
        txt(x + 52, 227, f"→ Alice, {BLK(h)}", 12, G, code=True)
    return rise(d, 0, 20, inner)


f.append(drawn(f"M{EX[2] + 38} 149 C {EX[2] + 38} 170 296 164 296 186", tfet))
f.append(page_box(244, HITS[0], tfet + 0.2))
f.append(drawn(f"M{EX[1] + 38} 149 L 180 186", t2))
f.append(page_box(128, HITS[1], t2 + 0.2))
f.append(drawn(f"M{EX[0] + 38} 149 L 64 186", tall))
f.append(page_box(12, HITS[2], tall + 0.2))
f.append(pop(tall + 0.6, chip(180, 250, f"{C.R['to_block']['entries']} entries, {C.R['to_block']['pages']} table pages", 260, P, LW, 14, 30, stroke=LIME)))
f.append(caption("in order in the index, scattered in the table", tsc, y=294, fs=13))
figs["NewestWalk"] = "\n".join(f)

# ---------- 10: only five ----------
tfew = T(10, "newest few", 1.5)
trec = T(10, "With the receiver first", 3.5)
tstop = T(10, "stops after five", 5.0)
tblk = T(10, "With the block index", 6.5)
twalk = T(10, "walks back", 8.0)
tnum = T(10, "one thousand", 11.0)
tfetch = T(10, "row fetches", 14.0)
top = X.TOP_RIGHT
low = X.TOP_BLOCK
f = [query_chip(0, f"newest {X.NEWEST} to Alice", 200)]
f.append(fade(0.3, bar(62, "index: receiver, then block")))
rx = px(POS_TO_BLOCK[0])
f.append(pop(trec, rect(rx - 3, 59, 6, 30, LIME, 2)))
for i in range(X.NEWEST):
    f.append(pop(trec + 0.3 + i * 0.2, rect(92 + i * 36, 96, 30, 24, LIME, 5) + txt(107 + i * 36, 113, str(BLK(HITS[i])), 12, G, code=True, weight=600)))
f.append(pop(tstop, txt(180, 140, f"{top['entries']} entries, {top['rows']} row fetches, stop", 14, LIME, weight=600)))
f.append(fade(0.5, bar(174, "index: block")))
newest5 = POS_BLOCK[-X.NEWEST:]
stop = N - low["entries"]
assert newest5[0] == stop
t_end = max(tnum - 0.2, twalk + 1.6)
f.append(sweep(174, twalk, t_end, stop=stop, seg=20))
span = t_end - twalk
for n in newest5:
    frac = (N - n) / (N - stop)
    f.append(pop(twalk + frac * span, tick(n, 174, color=LW, w=3)))
f.append(pop(tnum, txt(180, 226, f"{low['entries']:,} entries", 18, CORAL, weight=600)))
f.append(pop(tfetch, txt(180, 250, f"{low['rows']:,} row fetches", 18, CORAL, weight=600)))
f.append(caption("the right order can stop early", tfetch + 0.8, y=286))
figs["TopFive"] = "\n".join(f)

# ---------- 11: covering ----------
tneed = T(11, "only the block and the amount", 1.5)
tcopy = T(11, "copy the amount", 3.5)
tin = T(11, "inside it", 6.0)
tcov = T(11, "covering index", 7.5)
tzero = T(11, "no table rows", 9.5)
thash = T(11, "transaction hash", 11.0)
tvis = T(11, "visit the table again", 13.0)
h = HITS[0]
f = [query_chip(0, "block, amount to Alice", 220)]
f.append(txt(10, 56, "index entry", 13, LW, "start", weight=600))
f.append(rect(10, 64, 210, 46, P, 8, MID))
f.append(chip(48, 73, "Alice", 62, MID, LW, 13, 28))
f.append(chip(110, 73, str(BLK(h)), 52, MID, LW, 13, 28, code=True))
f.append(during(tneed, tcopy, rect(84, 70, 52, 34, "none", 8, LIME, 2, dash=True)))
f.append(txt(350, 126, "table row", 13, LW, "end", weight=600))
f.append(rect(150, 134, 200, 74, P, 8, MID))
amt = str(rows[h]["amount"])
f.append(txt(162, 158, "amount", 13, MUT, "start") + txt(338, 158, amt, 13, LW, "end", code=True, weight=600))
f.append(txt(162, 180, "tx_hash", 13, MUT, "start", code=True) + txt(338, 180, "…", 13, LW, "end", code=True, weight=600))
f.append(txt(162, 200, "from", 13, MUT, "start", code=True) + txt(338, 200, rows[h]["from"] + "…", 13, LW, "end", code=True, weight=600))
f.append(rise(tcopy, 130, 70, chip(178, 73, amt, 60, LIME, G, 13, 28, code=True)))
f.append(fade(tin, rect(10, 64, 210, 46, "none", 8, LIME, 3)))
f.append(pop(tcov, txt(286, 92, "covering", 16, LIME, weight=600)))
f.append(during(tzero, tvis, line(60, 112, 60, 168, MUT, 3, dash=True) + line(60, 168, 140, 168, MUT, 3, dash=True) + cross(100, 168)))
f.append(pop(tzero + 0.4, chip(180, 222, f"{C.R['cover']['entries']} entries, {C.R['cover']['rows']} table rows", 230, LIME, G, 15, 34)))
f.append(pop(thash, chip(180, 262, "also want tx_hash?", 190, CORAL, INK, 14, 30)))
f.append(drawn("M60 112 L60 180 L146 180", tvis, CORAL, 4))
f.append(fade(tvis + 0.5, head_r(150, 180, CORAL) + rect(156, 167, 188, 20, "none", 4, CORAL, 2)))
figs["Covering"] = "\n".join(f)

# ---------- 12: what Alice sent ----------
tnow = T(12, "what she sent", 1.0)
tno = T(12, "receiver index is no help", 3.0)
tall = T(12, "back to reading all", 6.0)
tsec = T(12, "A second index", 8.0)
teight = T(12, "finds her eight", 10.0)
tboth = T(12, "full history", 12.0)
f = [query_chip(tnow, "sent by Alice, newest first", 230)]
f.append(fade(0.3, bar(66, "index: receiver, then block")))
f.append(pop(tno, txt(348, 59, "no sender inside", 13, CORAL, "end", weight=600)))
f.append(sweep(66, tall, tall + 1.2))
f.append(pop(tall + 0.9, txt(180, 110, f"{X.SENT_WRONG['entries']:,} rows read again", 14, CORAL, weight=600)))
f.append(fade(tsec, bar(144, "index: sender, then block")))
rx = px(POS_FROM[0])
f.append(pop(teight, rect(rx - 3, 141, 6, 30, LIME, 2)))
f.append(fade(teight + 0.2, line(rx, 172, 30, 190, LIME, 2) + line(rx, 172, 330, 190, LIME, 2) + rect(30, 190, 300, 42, P, 8, LIME)))
for i, hh in enumerate(reversed(X.SENT_RIGHT["hits"])):
    f.append(pop(teight + 0.4 + i * 0.1, rect(37 + i * 36.5, 199, 32, 24, LIME, 5) + txt(53 + i * 36.5, 216, str(BLK(hh)), 12, G, code=True, weight=600)))
assert X.SENT_RIGHT["entries"] == len(X.SENT_RIGHT["hits"]) == 8
f.append(pop(tboth, chip(180, 250, "history = received + sent", 250, LW, G, 14, 32)))
figs["SenderQuery"] = "\n".join(f)

# ---------- 13: write cost ----------
tbl = T(13, "A new block", 0.5)
t0 = T(13, "With no index", 3.0)
teach = T(13, "Each index adds", 5.5)
th = T(13, "Hash", 7.5)
tr = T(13, "receiver and sender", 8.3)
t800 = T(13, "eight hundred", 10.0)
tadd = T(13, "So add only", 13.0)
UNIT = 0.9
ROWSW = X.NEW_ROWS * UNIT
f = [pop(tbl, chip(180, 8, f"new block: {X.NEW_ROWS} transfers", 230))]
items = [("the rows", t0, LW), ("hash index", th, LIME), ("receiver index", tr, LIME), ("sender index", tr + 0.6, LIME)]
for i, (name, d, color) in enumerate(items):
    y = 56 + i * 36
    f.append(fade(d, txt(14, y + 17, name, 13, LW, "start", weight=600) + g("grow", d, rect(128, y, ROWSW * 0.92, 24, color, 5)) +
                  txt(336, y + 17, f"+{X.NEW_ROWS}", 13, MUT, "end", code=True)))
times = [t0 + 0.4, th + 0.4, tr + 0.4, t800]
f.append(fade(t0, txt(96, 236, "writes:", 16, LW, "end", weight=600)))
for i, d in enumerate(times):
    s = txt(180, 240, f"{X.writes(i)}", 30, LIME if i == 0 else CORAL, code=True, weight=600)
    f.append(during(d, times[i + 1], s) if i < 3 else pop(d, s))
f.append(caption("index what your queries need", tadd, y=284, fs=15))
figs["WriteCost"] = "\n".join(f)

# ---------- 14: a yes or no flag ----------
tfl = T(14, "yes or no flag", 1.0)
tten = T(14, "only ten say yes", 2.5)
tfast = T(14, "finds those ten", 4.5)
tno = T(14, "rows that say no", 6.5)
tall = T(14, "all two hundred and fifty", 9.0)
twork = T(14, "only adds work", 11.0)
tmatch = T(14, "What counts", 12.5)
rare_pages = sorted({tb.page_of(i) for i in X.RARE["fetched"]})
f = [fade(tfl, txt(180, 24, "index on flag: yes or no", 15, LW, code=True, weight=600))]
f.append(fade(0.2, grid(72)))
f.append(during(tten, tno, chip(180, 36, "flag = yes", 130, LIME, G, 14, code=True)))
f.append(out(tno, light_pages(72, rare_pages, tfast, 0.8)))
f.append(during(tfast + 0.8, tno, txt(180, 194, f"{X.RARE['rows']} rows, {X.RARE['pages']} pages", 17, LIME, weight=600)))
f.append(pop(tno, chip(180, 36, "flag = no", 130, CORAL, INK, 14, code=True)))
f.append(light_rows(72, tno + 0.3, tall + 0.6))
f.append(pop(tall, txt(180, 194, f"{X.COMMON['rows']:,} rows, all {PAGES} pages", 17, CORAL, weight=600)))
f.append(fade(twork, rect(16, 204, 160, 68, P, 8, CORAL) + txt(96, 223, "through the index", 13, MUT) +
              txt(96, 244, f"{X.COMMON['entries']:,} entries", 14, CORAL, code=True, weight=600) +
              txt(96, 263, f"+ {PAGES} pages", 14, CORAL, code=True, weight=600)))
f.append(fade(twork + 0.3, rect(184, 204, 160, 68, P, 8, LIME) + txt(264, 223, "just read the table", 13, MUT) +
              txt(264, 253, f"{PAGES} pages", 15, LIME, code=True, weight=600)))
f.append(caption("the share of rows matched counts", tmatch, y=292))
figs["FlagValues"] = "\n".join(f)

# ---------- 15: visible to all? ----------
tten = T(15, "Part ten", 0.5)
tpg = T(15, "does not say", 4.0)
tvis = T(15, "marked as visible", 7.0)
tchk = T(15, "checks the row anyway", 9.0)
tidx = T(15, "indexer writes", 11.0)
tnew = T(15, "newest rows", 12.5)
old = next(i for i in HITS if i not in X.RECENT)
new = X.RECENT[0]
assert new == HITS[0]
f = [fade(tten, txt(180, 22, "index-only scan", 15, LW, weight=600))]
for k, (hh, y) in enumerate(((old, 48), (new, 160))):
    d = 0.3 + k * 0.3
    f.append(fade(d, entry(10, y + 14, 112, "Alice", BLK(hh), P, LW, MID, 32, 13) + txt(66, y + 6, "index entry", 12, MUT)))
    f.append(fade(d + 0.3, rect(238, y, 112, 60, P, 8, MID) + txt(294, y + 24, f"page {tb.page_of(hh)}", 13, LW, weight=600)))
    f.append(fade(tpg + k * 0.3, txt(294, y + 44, "which version?", 12, MUT)))
f.append(pop(tvis, chip(180, 48, "visible to all ✓", 112, LIME, G, 12, 24)))
f.append(drawn("M124 78 L148 78 L148 96", tvis + 0.6, LIME, 3))
f.append(fade(tvis + 1.0, head_d(148, 102, LIME) + txt(148, 122, "answer now", 13, LIME, weight=600) + txt(226, 126, "table skipped", 12, MUT, "start")))
f.append(pop(tchk, chip(180, 154, "not marked ✗", 112, CORAL, INK, 12, 24)))
f.append(drawn("M124 190 L228 190", tchk + 0.4, CORAL, 4))
f.append(fade(tchk + 0.9, head_r(236, 190, CORAL) + rect(238, 160, 112, 60, "none", 8, CORAL, 3) + txt(178, 210, "check the row", 13, CORAL, weight=600)))
f.append(fade(tidx, txt(294, 238, "just written", 13, CORAL, weight=600)))
f.append(caption("new rows often cost a table visit", tnew, CORAL, y=278))
figs["VisibleCheck"] = "\n".join(f)


# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(body + "\n")
print(len(figs), "figures;", "timed to narration" if CARDS else "placeholder timings")
