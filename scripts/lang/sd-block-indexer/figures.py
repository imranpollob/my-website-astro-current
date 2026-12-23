"""Generate the sd-block-indexer short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/sd-block-indexer/figures.py \
           src/components/shorts/figures/sd-block-indexer
Blocks, hashes, rows and the change log come from sims/story.py; sizes come from
sims/estimates.out. Animation timings come from the narration's word timings in
public/shorts/sd-block-indexer/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import story  # noqa: E402
from _chain import rows_of  # noqa: E402

OUT = sys.argv[1]
SLUG = "sd-block-indexer"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- numbers from the sims ----------
S1 = story.one_deep()
S2 = story.two_deep()
assert S1["good"].on_head(S1["new102"], S1["node"]) == (1, [101, 102])   # the swap the cards show
B99, B100, OLD101, NEW101, NEW102 = story.B99, S1["b100"], S1["old101"], S1["new101"], S1["new102"]
EST = dict(l.split() for l in open(os.path.join(HERE, "sims", "estimates.out")).read().split("\n") if l)


def h4(b):
    return b.hash[:4]


def row_of(b, i):
    _, _, number, src, dst, amount = rows_of(b)[i]
    return number, src, dst, amount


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


def out(d, inner):
    return g("out", d, inner)


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.25, new)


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


def head_l(x, y, color):
    """Arrow head pointing left."""
    return f'<path d="M{x:g} {y:g} l8 -5 v10 z" fill="{color}"/>'


def head_d(x, y, color):
    return f'<path d="M{x:g} {y:g} l-5 -8 h10 z" fill="{color}"/>'


def caption(s, d, color=LIME, y=290, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


# ---------- the diagram that grows across the deck ----------
BW, BH, Y1, Y2 = 62, 42, 12, 66


def bx(number):
    return 12 + (number - 99) * 74


def block(b, y, state="on"):
    """state: on (in the chain), new (the replacing branch), gone (orphaned)."""
    x = bx(b.number)
    stroke, ink, sub = {"on": (LW, LW, MUT), "new": (LIME, LIME, LIME), "gone": (CORAL, CORAL, CORAL),
                        "safe": (LIME, G, G)}[state]
    fill = LIME if state == "safe" else P
    return (rect(x, y, BW, BH, fill, 7, stroke, 2, state == "gone")
            + txt(x + BW / 2, y + 18, b.number, 14, ink, weight=600)
            + txt(x + BW / 2, y + 34, h4(b), 12, sub, code=True))


def link(number, y=Y1, color=LW):
    """Parent pointer from block number to the block on its left, same row."""
    x = bx(number)
    return line(x - 2, y + BH / 2, x - 10, y + BH / 2, color) + head_l(x - 12, y + BH / 2, color)


def fork_link(color=LIME):
    """New 101 points up and left to block 100."""
    x = bx(101)
    return (f'<path d="M{x - 2:g} {Y2 + 21} C{x - 18:g} {Y2 + 21} {bx(100) + BW / 2:g} {Y2 + 16} {bx(100) + BW / 2:g} {Y1 + BH + 9}" '
            f'fill="none" stroke="{color}" stroke-width="2"/>'
            f'<path d="M{bx(100) + BW / 2:g} {Y1 + BH + 2} l-5 9 h10 z" fill="{color}"/>')


def chain(blocks=(B99, B100, OLD101), state="on"):
    return "".join(block(b, Y1, state) + (link(b.number) if b.number > 99 else "") for b in blocks)


TX, TW, RH = 30, 300, 21
COLS = (TX + 26, TX + 108, TX + 196, TX + 272)


def thead(y):
    return (txt(COLS[0], y, "block", 12) + txt(COLS[1], y, "from", 12) + txt(COLS[2], y, "to", 12)
            + txt(COLS[3], y, "coins", 12) + line(TX, y + 6, TX + TW, y + 6))


def trow(y, r, fill=None, ink=LW, stroke=None, dash=False):
    number, src, dst, amount = r
    bg = rect(TX, y, TW, RH - 2, fill or P, 4, stroke, 2, dash)
    return (bg + txt(COLS[0], y + 14, number, 13, ink, code=True) + txt(COLS[1], y + 14, src, 13, ink)
            + txt(COLS[2], y + 14, dst, 13, ink) + txt(COLS[3], y + 14, amount, 13, ink, code=True, weight=600))


R100 = row_of(B100, 0)
R_OLD_BOB, R_MAL = row_of(OLD101, 0), row_of(OLD101, 1)
R_NEW_BOB, R_NEW_PAY = row_of(NEW101, 0), row_of(NEW101, 1)
R102 = row_of(NEW102, 0)
assert R_MAL == (101, "Mallory", "Alice", 9) and R_OLD_BOB == R_NEW_BOB == (101, "Bob", "Alice", 2)
assert R_NEW_PAY == (101, "Bob", "Mallory", 4)


def indexer(y, label="indexer", color=LW, x=118, w=124):
    return pill(x, y, w, 30, label, stroke=color, fs=13)


figs = {}

# 1 Cover: the chain forks, and one row of the table is struck out.
figs["Cover"] = "\n".join([
    chain((B99, B100)),
    block(OLD101, Y1, "gone"), link(101, Y1, CORAL),
    block(NEW101, Y2, "new"), fork_link(),
    block(NEW102, Y2, "new"), link(102, Y2, LIME),
    txt(336, 38, "old", 13, CORAL, anchor="end", weight=600),
    txt(336, 92, "new", 13, LIME, anchor="end", weight=600),
    drawn(f"M180 116 V142", 0.3, LIME, 3), head_d(180, 150, LIME),
    thead(170),
    trow(182, R100), trow(204, R_MAL, ink=CORAL, stroke=CORAL, dash=True),
    line(TX + 8, 213.5, TX + TW - 8, 213.5, CORAL, 2.5),
    trow(226, R_NEW_BOB, ink=LIME, stroke=LIME), trow(248, R_NEW_PAY, ink=LIME, stroke=LIME),
    txt(180, 290, "undo the old rows, add the new", 14, LIME, weight=600),
])

# 2 The problem: searching every block, then an index.
t1, t2, t3, t4 = T(2, "Alice opens", 0.3), T(2, "stores the chain", 4.0), T(2, "An indexer reads", 8.0), T(2, "like the index", 12.0)
small = []
for i in range(12):
    x = 12 + i * 28.2
    small.append(rect(x, 76, 24, 30, P, 4, MID))
scan = "".join(during(t2 + 0.22 * i, t2 + 0.22 * i + 0.4, rect(12 + i * 28.2, 76, 24, 30, "none", 4, CORAL, 3)) for i in range(12))
figs["TheProblem"] = "\n".join([
    g("up", t1, pill(12, 10, 336, 34, "Alice: every token I ever received?", stroke=LW, fs=14)),
    "".join(small),
    txt(180, 66, "blocks, in order", 12),
    scan,
    fade(t2 + 1.2, txt(180, 124, "searching block by block is slow", 13, CORAL, weight=600)),
    drawn("M180 134 V152", t3, LIME, 3), pop(t3 + 0.3, head_d(180, 160, LIME)),
    fade(t3, rect(40, 164, 280, 100, P, 10, LIME) + txt(180, 183, "table: transfers to Alice", 13, LIME, weight=600)),
    g("up", t3 + 0.5, txt(180, 208, "block 99 · from Bob · 1", 13, LW, code=True)),
    g("up", t3 + 0.9, txt(180, 230, "block 101 · from Bob · 2", 13, LW, code=True)),
    g("up", t3 + 1.3, txt(180, 252, "block 101 · from Mallory · 9", 13, LW, code=True)),
    caption("read once, then search fast", t4, y=288),
])

# 3 Requirements.
r1, r2, r3, r4, r5 = T(3, "Find all", 0.3), T(3, "Stay within", 2.5), T(3, "Never show", 4.5), T(3, "let each reader", 7.0), T(3, "Correct matters", 9.0)


def need(y, title, sub, color=LW):
    return rect(16, y, 328, 48, P, 10, color) + txt(30, y + 21, title, 15, LW, anchor="start", weight=600) + txt(30, y + 39, sub, 13, MUT, anchor="start")


figs["TheNeeds"] = "\n".join([
    g("up", r1, need(14, "Search by address", "quick answers")),
    g("up", r2, need(70, "Close to the newest block", "behind by seconds, not hours")),
    g("up", r3, need(126, "No rows from dropped blocks", "what the chain dropped, we drop")),
    g("up", r4, need(182, "Reader picks", "fresh, or final")),
    fade(r5, rect(16, 126, 328, 48, "none", 10, LIME, 4)),
    pop(r5 + 0.2, rect(276, 136, 58, 28, LIME, 8) + txt(305, 155, "first", 13, G, weight=600)),
    caption("a wrong history is worse than a late one", r5 + 0.6, y=264),
])

# 4 Estimates.
a0, a1, a2 = T(4, "Twenty million", 0.8), T(4, "three hundred", 3.0), T(4, "six billion", 5.0)
a3, a4, a5 = T(4, "one point two", 7.0), T(4, "A new block", 9.0), T(4, "one worker", 13.0)
a6 = T(4, "more than four days", 16.0)
assert EST["rows"] == "6000000000" and EST["size_tb"] == "1.2" and EST["head_rows_per_second"] == "25.0"
assert EST["one_worker_days"] == "4.6" and EST["history_blocks"] == "20000000" and EST["transfers_per_block"] == "300"
disks = "".join(g("drop", a2 + 0.18 * i, fade(a2 + 0.18 * i, rect(262, 108 - i * 19, 78, 16, MID, 5, LW, 1.5))) for i in range(5))
figs["TheSizes"] = "\n".join([
    txt(180, 20, "made-up numbers for the example", 12),
    g("up", a0, pill(16, 32, 190, 28, "20,000,000 blocks", code=True, stroke=MID)),
    g("up", a1, pill(16, 66, 190, 28, "× 300 transfers each", code=True, stroke=MID)),
    g("up", a2, pill(16, 102, 190, 30, "6 billion rows", code=True, stroke=LIME, fs=14)),
    disks,
    pop(a3, txt(301, 146, "≈ 1.2 TB", 15, LIME, code=True, weight=600)),
    fade(a4, line(16, 160, 344, 160) + txt(16, 184, "newest end", 13, LW, anchor="start", weight=600)
         + txt(16, 201, "a block every 12 s", 12, MUT, anchor="start")),
    pop(a4 + 1.2, pill(216, 174, 128, 28, "25 rows/s", code=True, stroke=LIME)),
    fade(a5, txt(16, 232, "history, one worker", 13, LW, anchor="start", weight=600)),
    fade(a5, rect(16, 240, 328, 18, P, 5, MID)),
    g("grow", a5 + 0.6, rect(16, 240, 328, 18, CORAL, 5)),
    pop(a6, txt(180, 281, "4.6 days", 17, CORAL, code=True, weight=600)),
])

# 5 First design: next number in, rows out.
b0, b1 = T(5, "When a new block", 1.0), T(5, "inserts them", 3.5)
b2, b3 = T(5, "remembers the block number", 5.0), T(5, "Bob sent her two", 9.0)
b4, b5 = T(5, "Mallory sent her nine", 11.0), T(5, "For most blocks", 13.0)
dot = g("out", b1 + 0.9, fade(b0, g("move", b0 + 0.1, g("move", b1, f'<circle cx="180" cy="134" r="7" fill="{LIME}"/>', ";--dy:-38px"),
                                    f";--dx:{bx(101) + BW / 2 - 180:g}px;--dy:-24px")))
figs["FirstDesign"] = "\n".join([
    chain((B99, B100)),
    fade(b0, block(OLD101, Y1) + link(101)),
    indexer(80), drawn("M180 112 V140", b1, LW, 2), pop(b1 + 0.3, head_d(180, 146, LW)),
    dot,
    thead(166),
    trow(178, R100),
    g("up", b1 + 0.6, trow(200, R_OLD_BOB)),
    g("up", b1 + 0.9, trow(222, R_MAL)),
    fade(b3, rect(TX, 200, TW, RH - 2, "none", 4, LIME, 3)),
    fade(b4, rect(TX, 222, TW, RH - 2, "none", 4, LIME, 3)),
    pop(b2, pill(248, 80, 104, 30, "last: 101", code=True, stroke=LIME)),
    caption("ask for the next number, save its rows", b5, y=284),
])

# 6 What breaks: the block is replaced, and the number hides it.
c0, c1 = T(6, "A new block one hundred and one wins", 3.0), T(6, "drops Mallory's nine", 6.0)
c2, c3 = T(6, "adds Bob paying Mallory", 8.0), T(6, "Then block one hundred and two", 10.0)
c4, c5 = T(6, "just fetches the next", 14.0), T(6, "Alice still sees", 16.0)
figs["WhatBreaks"] = "\n".join([
    chain((B99, B100)),
    out(c0 + 0.2, block(OLD101, Y1) + link(101)),
    fade(c0 + 0.45, block(OLD101, Y1, "gone") + link(101, Y1, CORAL)),
    g("up", c0, block(NEW101, Y2, "new") + fork_link()),
    g("up", c3, block(NEW102, Y2, "new") + link(102, Y2, LIME)),
    out(c4, indexer(122, "indexer: last 101", x=104, w=152)),
    fade(c4 + 0.25, indexer(122, "indexer: fetch 102", LIME, x=104, w=152)),
    fade(c4, drawn(f"M{bx(102) + BW / 2:g} 110 C{bx(102) + BW / 2:g} 130 290 137 262 137", c4, LIME, 2.5) + head_l(258, 137, LIME)),
    thead(170),
    trow(182, R100), trow(204, R_OLD_BOB),
    trow(226, R_MAL),
    fade(c1, trow(226, R_MAL, fill=CORAL, ink=INK)),
    g("up", c4 + 0.8, trow(248, R102)),
    fade(c2, rect(TX, 270, TW, RH - 2, G, 4, CORAL, 2, True) + txt(180, 284, "missing: Bob → Mallory 4", 13, CORAL, weight=600)),
    pop(c5, pill(10, 122, 86, 30, "9: ghost", fill=CORAL, stroke=CORAL, ink=INK)),
])

# 8 Check the parent hash.
d0, d1 = T(8, "Store each", 0.5), T(8, "A new block must", 6.0)
d2, d3 = T(8, "never seen", 10.0), T(8, "So stop", 11.5)


def forked(state_old="on"):
    return (chain((B99, B100)) + block(OLD101, Y1, state_old) + link(101, Y1, CORAL if state_old == "gone" else LW))


figs["CheckParent"] = "\n".join([
    forked(),
    fade(0.2, block(NEW102, Y2, "new")),
    fade(d0, rect(16, 122, 328, 62, P, 10, MID) + txt(30, 143, "stored newest:", 13, MUT, anchor="start")
         + txt(330, 143, "101  hash " + h4(OLD101), 14, LW, anchor="end", code=True)),
    fade(d1, txt(30, 170, "102 says its parent is:", 13, MUT, anchor="start")
         + txt(330, 170, "hash " + h4(NEW101), 14, LIME, anchor="end", code=True)),
    pop(d2, pill(130, 192, 100, 30, h4(NEW101) + " ≠ " + h4(OLD101), fill=CORAL, stroke=CORAL, ink=INK, code=True)),
    fade(d2, rect(bx(101), Y2, BW, BH, "none", 7, CORAL, 2, True) + txt(bx(101) + BW / 2, Y2 + 27, "?", 20, CORAL, weight=600)),
    g("up", d3, indexer(232, "stop: nothing inserted yet", CORAL, x=80, w=200)),
    caption("the parent hash gives it away", d3 + 0.6, y=288),
])

# 9 Walk back to the common ancestor.
e0, e1 = T(9, "Ask the node", 0.4), T(9, "It is the new block", 3.0)
e2, e3 = T(9, "Its parent is block one hundred", 5.0), T(9, "So block one hundred is", 8.0)
e4 = T(9, "If the swap", 12.0)
ring = f'<rect x="-4" y="-4" width="{BW + 8}" height="{BH + 8}" rx="10" fill="none" stroke="{LIME}" stroke-width="3"/>'


def at(x, y, inner):
    return f'<g transform="translate({x:g} {y:g})">{inner}</g>'


walker = (during(0.3, e1, at(bx(102), Y2, ring))
          + during(e1, e2 + 0.2, at(bx(101), Y2, g("move", e1, ring, f";--dx:74px")))
          + fade(e2 + 0.2, at(bx(100), Y1, g("move", e2 + 0.2, ring, f";--dx:74px;--dy:{Y2 - Y1}px"))))
figs["WalkBack"] = "\n".join([
    forked(),
    block(NEW102, Y2, "new"),
    g("up", e1, block(NEW101, Y2, "new") + link(102, Y2, LIME)),
    fade(e2, fork_link()),
    walker,
    fade(e3, block(B100, Y1, "safe")),
    pop(e3 + 0.3, txt(bx(100) + BW / 2, 134, "common ancestor", 13, LIME, weight=600)),
    indexer(154, "indexer"),
    fade(e0, txt(180, 210, "get block by hash " + h4(NEW101), 14, LW, code=True)),
    fade(e2, txt(180, 234, "its parent " + h4(B100) + ": I hold that one", 14, LIME, code=True)),
    caption("deeper swap? keep stepping back", e4, color=MUT, y=274),
])

# 10 Undo and apply in one transaction.
f0, f1 = T(10, "remove the old", 0.8), T(10, "add the rows", 3.0)
f2, f3 = T(10, "save your new position", 6.0), T(10, "one database transaction", 8.0)
f4, f5 = T(10, "Readers see", 10.0), T(10, "crashes in the middle", 14.0)
figs["OneSwap"] = "\n".join([
    fade(f0, rect(14, 8, 332, 222, "none", 12, LIME, 3, True)),
    fade(f3, txt(180, 28, "one transaction", 14, LIME, weight=600)),
    thead(48),
    trow(60, R100),
    out(f0 + 1.2, trow(82, R_OLD_BOB) + trow(104, R_MAL)),
    during(f0, f0 + 1.2, rect(TX, 82, TW, 41, "none", 4, CORAL, 3) + line(TX + 8, 91.5, TX + TW - 8, 91.5, CORAL, 3)
           + line(TX + 8, 113.5, TX + TW - 8, 113.5, CORAL, 3)),
    g("up", f1, trow(82, R_NEW_BOB, ink=LIME, stroke=LIME)),
    g("up", f1 + 0.4, trow(104, R_NEW_PAY, ink=LIME, stroke=LIME)),
    g("up", f1 + 0.8, trow(126, R102, ink=LIME, stroke=LIME)),
    txt(50, 186, "position:", 13, MUT, anchor="start"),
    swap(f2, txt(132, 186, "101 " + h4(OLD101), 15, LW, anchor="start", code=True),
         txt(132, 186, "102 " + h4(NEW102), 15, LIME, anchor="start", code=True)),
    pop(f4, pill(96, 196, 168, 26, "old, or new: no mix", stroke=LIME)),
    g("up", f5, pill(40, 244, 280, 30, "crash before commit: no change", stroke=CORAL)),
])

# 11 Rows keyed by block hash: a replay does nothing.
k0, k1 = T(11, "So key each row", 2.5), T(11, "A second insert", 8.0)
k2, k3 = T(11, "Writing twice", 11.0), T(11, "Bob's two coins sit", 14.0)


def krow(y, b, i, fill=P, ink=LW, stroke=MID):
    number, src, dst, amount = row_of(b, i)
    return (rect(16, y, 328, 26, fill, 5, stroke) + txt(28, y + 18, f"({h4(b)}, {i})", 14, ink, anchor="start", code=True)
            + txt(148, y + 18, f"{src} → {dst}  {amount}", 13, ink, anchor="start"))


figs["HashKeys"] = "\n".join([
    fade(k0, txt(28, 24, "key: hash + position", 13, LIME, anchor="start", weight=600)),
    line(16, 34, 344, 34),
    g("up", k0, krow(44, NEW101, 0)),
    g("up", k0 + 0.3, krow(76, NEW101, 1)),
    during(k1, k2 + 0.6, g("shake", k1 + 0.5, krow(120, NEW101, 0, G, CORAL, CORAL))),
    during(k1 + 0.5, k2 + 0.6, txt(180, 166, "key taken: do nothing", 13, CORAL, weight=600)),
    pop(k2, pill(84, 120, 192, 30, "twice = once", stroke=LIME, fs=14)),
    fade(k3, txt(180, 196, "the same payment in both versions of 101", 13, MUT)),
    g("up", k3, krow(206, OLD101, 0, ink=CORAL, stroke=CORAL)),
    g("up", k3 + 0.4, krow(238, NEW101, 0, ink=LIME, stroke=LIME)),
    caption("two hashes, so two keys", k3 + 1.6, y=288),
])

# 12 Ask for logs by hash.
h0, h1 = T(12, "then ask for the logs", 2.0), T(12, "A reorg slips in", 6.0)
h2, h3 = T(12, "Now you get", 8.0), T(12, "Ask by block hash instead", 12.0)
h4t = T(12, "or it is an error", 15.0)
figs["ByHash"] = "\n".join([
    pill(14, 10, 92, 34, "indexer", stroke=LW),
    pill(254, 10, 92, 34, "node", stroke=LW),
    fade(0.4, txt(180, 24, "I saw 101 " + h4(OLD101), 12, MUT, code=True)),
    g("up", h0, txt(180, 68, "logs of block 101?", 14, LW, code=True) + line(60, 78, 296, 78, LW) + f'<path d="M304 78 l-9 -5 v10 z" fill="{LW}"/>'),
    pop(h1, pill(104, 88, 152, 28, "reorg: 101 is new", fill=CORAL, stroke=CORAL, ink=INK)),
    g("up", h2, line(64, 132, 300, 132, CORAL) + head_l(56, 132, CORAL)
      + txt(180, 152, "logs of " + h4(NEW101) + ", filed as " + h4(OLD101), 14, CORAL, code=True)),
    pop(h2 + 1.0, txt(334, 152, "✗", 22, CORAL, weight=600)),
    fade(h3, line(16, 170, 344, 170)),
    g("up", h3, txt(180, 196, "logs of block " + h4(OLD101) + "?", 14, LW, code=True) + line(60, 206, 296, 206, LW) + f'<path d="M304 206 l-9 -5 v10 z" fill="{LW}"/>'),
    g("up", h3 + 1.2, line(64, 226, 300, 226, LIME) + head_l(56, 226, LIME) + txt(180, 246, "logs of " + h4(OLD101), 14, LIME, code=True)),
    pop(h3 + 1.8, txt(334, 246, "✓", 22, LIME, weight=600)),
    g("up", h4t, txt(180, 270, "or an error, never another block", 13, LIME, weight=600)),
])

# 13 The watermark.
w0, w1 = T(13, "marks older blocks", 0.8), T(13, "Rows below", 6.0)
w2, w3 = T(13, "Rows above", 8.0), T(13, "trails the newest", 11.0)
w4, w5 = T(13, "Readers choose", 14.0), T(13, "only final", 17.0)
rows13 = [(97, "Bob", "Alice", 3), (98, "Alice", "Bob", 5), (99, "Bob", "Alice", 1), R100, R_NEW_BOB, R102]
assert row_of(B99, 0) == rows13[2]
rows13 = rows13[2:]
body = [thead(22)]
for i, r in enumerate(reversed(rows13)):       # newest on top
    y = 34 + i * 23 + (14 if i >= 2 else 0)
    body.append(trow(y, r, stroke=LIME if i >= 2 else MID))
figs["Watermark"] = "\n".join(body + [
    fade(w0, line(16, 87, 344, 87, LIME, 3) + rect(130, 79, 100, 17, G, 6) + txt(180, 92, "finalized", 13, LIME, weight=600)),
    fade(w2, txt(180, 156, "above the line: may still change", 13, CORAL, weight=600)),
    fade(w1, txt(180, 175, "below the line: settled", 13, LIME, weight=600)),
    fade(w3, txt(180, 196, "about 15 minutes behind the newest block", 13, MUT)),
    g("up", w4, pill(16, 214, 160, 46, "", stroke=LW) + txt(96, 234, "fresh reader", 13, LW, weight=600) + txt(96, 251, "all rows", 13, MUT)),
    g("up", w5, pill(184, 214, 160, 46, "", stroke=LIME) + txt(264, 234, "careful reader", 13, LIME, weight=600) + txt(264, 251, "final rows only", 13, MUT)),
    caption("say which one you give", w5 + 0.9, y=288),
])

# 14 Backfill and follow the head.
m0, m1 = T(14, "follows the newest", 2.0), T(14, "The other loads history", 6.0)
m2, m3 = T(14, "give each to a worker", 9.0), T(14, "Stop them at", 11.0)
m4 = T(14, "With thirty two workers", 15.0)
assert EST["many_workers_hours"] == "3.5" and EST["workers"] == "32"
lanes = []
for i, (speed, frac) in enumerate(((0.0, 1.0), (0.5, 1.0), (0.2, 1.0), (0.8, 1.0))):
    y = 118 + i * 27
    lanes.append(fade(m1, txt(14, y + 14, f"worker {i + 1}", 12, MUT, anchor="start") + rect(78, y, 196, 18, P, 5, MID)))
    lanes.append(g("grow", m2 + speed, rect(78, y, 196 * frac, 18, LIME, 5)))
head_blocks = "".join(g("drop", m0 + 0.9 * i, fade(m0 + 0.9 * i, rect(214 + i * 34, 30, 28, 28, P, 5, LIME) + txt(228 + i * 34, 49, f"+{i + 1}", 12, LIME, code=True))) for i in range(4))
figs["Backfill"] = "\n".join([
    fade(m0, txt(14, 30, "follow the newest block", 14, LW, anchor="start", weight=600) + txt(14, 49, "one at a time, in order", 12, MUT, anchor="start")),
    head_blocks,
    fade(m1, line(14, 76, 346, 76) + txt(14, 100, "load history: ranges, side by side", 14, LW, anchor="start", weight=600)),
    "".join(lanes),
    fade(m3, line(282, 108, 282, 222, LIME, 3) + txt(346, 160, "stop at", 12, LIME, anchor="end", weight=600) + txt(346, 176, "final", 12, LIME, anchor="end", weight=600)),
    fade(m4, txt(180, 240, "4 of 32 workers drawn", 12)),
    g("up", m4, pill(16, 252, 150, 30, "1 worker: 4.6 days", stroke=CORAL)),
    pop(m4 + 0.8, pill(176, 252, 168, 30, "32 workers: 3.5 hours", stroke=LIME)),
])

# 15 The change log.
n0, n1 = T(15, "appends each change", 3.0), T(15, "its offset", 7.0)
n2, n3 = T(15, "add this block", 10.0), T(15, "or undo this block", 11.5)
n4, n5 = T(15, "Each service remembers", 13.0), T(15, "An undo tells", 17.0)
na = T(15, "such as", 1.5)
entries = [("add", 100, B100), ("add", 101, OLD101), ("undo", 101, OLD101), ("add", 101, NEW101), ("add", 102, NEW102)]
assert [(k, n) for _, k, n, _ in S1["good"].changes(1)] == [(k, n) for k, n, _ in entries]
EW = 66


def entry(i, kind, number, b):
    x = 9 + i * 69
    color = CORAL if kind == "undo" else LIME
    return (rect(x, 92, EW, 52, P, 7, color) + txt(x + EW / 2, 112, f"{kind} {number}", 13, color, weight=600)
            + txt(x + EW / 2, 132, h4(b), 12, MUT, code=True) + txt(x + EW / 2, 162, i + 2, 13, LW, code=True))


log_times = [n0, n2, n3, n3 + 0.6, n3 + 1.0]
cursor = (f'<path d="M42 172 l-8 12 h16 z" fill="{LW}"/>' + txt(42, 200, "alerts", 13, LW, weight=600))
step = ";--dx:-69px"
moves = [n4 + 0.6, n5, n5 + 1.0, n5 + 1.6]          # offsets 3, 4 (the undo), 5, 6
walk = f'<g transform="translate(276 0)">{cursor}</g>'
for t in reversed(moves):
    walk = g("move", t, walk, step)


def alert(x, anchor, s):
    return txt(x, 238, s, 13, LW, anchor=anchor)


figs["ChangeLog"] = "\n".join([
    indexer(12), drawn("M180 44 V66", n0, LW, 2), pop(n0 + 0.2, head_d(180, 74, LW)),
    txt(12, 82, "change log", 13, MUT, anchor="start"),
    "".join(g("pop", t, entry(i, *e)) for i, (t, e) in enumerate(zip(log_times, entries))),
    fade(n1, txt(348, 82, "offset below", 12, MUT, anchor="end")),
    fade(n4, walk),
    fade(na, rect(16, 218, 328, 30, P, 8, MID) + txt(180, 264, "Alice's alerts", 12)),
    during(n4 + 1.0, n5 + 0.4, alert(30, "start", "Bob → Alice 2")),
    fade(n5 + 1.2, alert(30, "start", "Bob → Alice 2")),
    during(n4 + 1.0, n5 + 0.4, alert(330, "end", "Mallory → Alice 9")),
    fade(n5 + 0.8, txt(330, 238, "Mallory's 9 taken back", 13, CORAL, anchor="end", weight=600)),
    caption("an undo entry takes it back", n5 + 1.6, y=284),
])

# 16 The walk: two blocks deep.
x0, x1 = T(16, "The indexer holds", 1.0), T(16, "Then block one hundred and three", 6.0)
x2, x3 = T(16, "It walks back", 9.0), T(16, "it undoes", 12.0)
x4, x5 = T(16, "adds three", 15.0), T(16, "Bob's alert", 19.0)
x6 = T(16, "takes it back", 22.0)
o1, o2 = S2["old"]
n101, n102, n103 = S2["new"]
assert S2["log"] == [("undo", 102), ("undo", 101), ("add", 101), ("add", 102), ("add", 103)]
assert row_of(o2, 0) == (102, "Mallory", "Bob", 5)
steps = [("undo", 102, o2, x3), ("undo", 101, o1, x3 + 0.8), ("add", 101, n101, x4), ("add", 102, n102, x4 + 0.4), ("add", 103, n103, x4 + 0.8)]


def step_row(i, kind, number, b):
    y = 128 + i * 25
    color = CORAL if kind == "undo" else LIME
    return rect(12, y, 150, 22, P, 5, color) + txt(20, y + 16, f"{kind} {number}", 13, color, anchor="start", weight=600) + txt(154, y + 16, h4(b), 12, MUT, anchor="end", code=True)


figs["TheWalk"] = "\n".join([
    chain((B99, B100)),
    fade(x0, block(o1, Y1) + link(101) + block(o2, Y1) + link(102)),
    fade(x3, block(o2, Y1, "gone") + link(102, Y1, CORAL)),
    fade(x3 + 0.8, block(o1, Y1, "gone") + link(101, Y1, CORAL)),
    g("up", x1, block(n103, Y2, "new")),
    g("up", x2, block(n102, Y2, "new") + link(103, Y2, LIME)),
    g("up", x2 + 0.6, block(n101, Y2, "new") + link(102, Y2, LIME)),
    fade(x2 + 1.2, fork_link() + block(B100, Y1, "safe")),
    fade(x3, txt(12, 122, "one transaction, one log", 12, MUT, anchor="start")),
    "".join(g("slide2", t, fade(t, step_row(i, k, n, b))) for i, (k, n, b, t) in enumerate(steps)),
    g("up", x5, rect(178, 128, 170, 122, P, 14, LW) + txt(263, 148, "Bob's phone", 13, MUT)
      + rect(188, 160, 150, 34, MID, 8) + txt(263, 182, "Mallory paid you 5", 13, LW)),
    fade(x6, line(194, 177, 332, 177, CORAL, 2.5) + rect(188, 204, 150, 34, P, 8, CORAL) + txt(263, 226, "that was undone", 13, CORAL, weight=600)),
    caption("the log carries the same five steps", x4 + 1.4, y=280),
])

# 17 The trade-off.
p0, p1 = T(17, "Reading at the newest", 0.3), T(17, "Waiting for final", 3.0)
p2, p3 = T(17, "A table row", 6.0), T(17, "A sent message", 8.0)
p4, p5 = T(17, "show a new payment", 11.0), T(17, "only when it is final", 13.0)
p6 = T(17, "keep enough history", 15.0)


def side(x, title, sub, color):
    return rect(x, 12, 160, 58, P, 10, color) + txt(x + 80, 36, title, 15, color, weight=600) + txt(x + 80, 57, sub, 13, MUT)


figs["TradeOff"] = "\n".join([
    g("up", p0, side(16, "newest", "fresh, can change", CORAL)),
    g("up", p1, side(184, "final", "safe, minutes late", LIME)),
    g("up", p2, pill(16, 84, 160, 32, "row: can be undone", stroke=LIME)),
    g("up", p3, pill(184, 84, 160, 32, "sent message: cannot", stroke=CORAL)),
    g("up", p4, pill(40, 136, 116, 34, "pending", stroke=LW, fs=14)),
    drawn("M162 153 H196", p5, LW, 2), fade(p5 + 0.2, f'<path d="M204 153 l-9 -5 v10 z" fill="{LW}"/>'),
    pop(p5, pill(212, 136, 108, 34, "final ✓", fill=LIME, stroke=LIME, ink=G, fs=14)),
    fade(p5 + 0.3, txt(180, 190, "move money only here", 13, LIME, weight=600)),
    fade(p6, line(16, 208, 344, 208) + txt(16, 230, "history kept for undo", 13, MUT, anchor="start")),
    g("grow", p6 + 0.3, rect(16, 240, 190, 16, LIME, 5)),
    fade(p6 + 1.2, rect(16, 264, 270, 16, CORAL, 5) + txt(346, 251, "kept", 12, LIME, anchor="end")
         + txt(346, 276, "reorg", 12, CORAL, anchor="end")),
    fade(p6 + 1.8, txt(180, 292, "deeper than you keep: wrong rows", 12, CORAL, weight=600)),
])

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    svg = "\n".join(l for l in svg.split("\n") if l)
    assert "{" not in svg and "}" not in svg, name
    for tag in re.findall(r"<[a-z]+[^>]*>", svg):
        assert tag.count("class=") <= 1, (name, tag)
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print("wrote", len(figs), "figures", "with word timings" if CARDS else "with placeholder timings")
