"""Generate the ds-logs short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/ds-logs/figures.py \
           src/components/shorts/figures/ds-logs
Payments, balances, hashes and shards come from sims/_log.py; the counts come from the sims' .out
files. Animation timings come from the narration's word timings in
public/shorts/ds-logs/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
from _log import MAIN, FORK, apply, changes, hashes, replay, shard, split  # noqa: E402

OUT = sys.argv[1]
SLUG = "ds-logs"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NAMES = ("Alice", "Bob", "cafe", "taxi")
SHORT = {"Alice": "A", "Bob": "B", "cafe": "cafe", "taxi": "taxi"}


def sim_out(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


# ---------- numbers from the sims ----------
STATES, live = [], {}
for pay in MAIN:
    apply(live, pay)
    STATES.append(dict(live))
NEW = MAIN[:4] + FORK
OLD_H, NEW_H = hashes(MAIN), hashes(NEW)
CHANGES = changes(MAIN)
LANES = split(CHANGES, 4)
BEHIND = int(re.search(r"blocks behind (\d+)", sim_out("catchup")).group(1))
CAUGHT = int(re.search(r"caught up after seconds (\d+)", sim_out("catchup")).group(1))
MOVED = int(re.search(r"moved (\d+) of 1000", sim_out("shards")).group(1))
ALICE_D = re.search(r"Alice changes (.*)", sim_out("trim")).group(1).split()
ALICE_T = re.search(r"Alice balances (.*)", sim_out("trim")).group(1).split()
HOURS = int(re.search(r"stopped for hours (\d+)", sim_out("catchup")).group(1))
SPEED = int(re.search(r"indexing blocks a second (\d+)", sim_out("catchup")).group(1))
assert (BEHIND, CAUGHT, HOURS, SPEED) == (300, 30, 1, 10) and 750 <= MOVED <= 850


def signed(n):
    return f"+{n}" if n > 0 else f"−{-n}"


def cell_words(pay):
    src, dst, n = pay
    if src is None:
        return SHORT[dst], signed(n)
    return f"{SHORT[src]}→{SHORT[dst]}", str(n)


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


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.25, new)


def walk(inner, points, times):
    """inner is drawn at (0, 0); it starts at points[0] and moves to points[i] at times[i - 1]."""
    x, y = points[-1]
    s = f'<g transform="translate({x:g} {y:g})">{inner}</g>'
    for i in range(len(points) - 1, 0, -1):
        dx, dy = points[i - 1][0] - points[i][0], points[i - 1][1] - points[i][1]
        s = g("move", times[i - 1], s, f";--dx:{dx:g}px;--dy:{dy:g}px")
    return s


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


def tri_r(x, y, color):
    return f'<path d="M{x:g} {y:g} l-8 -5 v10 z" fill="{color}"/>'


def tri_u(x, y, color):
    return f'<path d="M{x:g} {y:g} l-6 9 h12 z" fill="{color}"/>'


def caption(s, d, color=LIME, y=290, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


# ---------- the tape: one look for the log across the deck ----------
CW, STEP, CH = 46, 49, 42


def tx(i):
    return 10 + i * STEP


def mid(i):
    return tx(i) + CW / 2


def cell(i, y, pay, stroke=MID, ink=LW, fill=P, dash=False, number=True, ncolor=MUT):
    top, bottom = cell_words(pay)
    x = tx(i)
    s = (rect(x, y, CW, CH, fill, 6, stroke, 2, dash) + txt(x + CW / 2, y + 17, top, 12, ink, weight=600)
         + txt(x + CW / 2, y + 34, bottom, 13, ink, code=True))
    if number:
        s += txt(x + CW / 2, y + CH + 15, i, 13, ncolor, code=True)
    return s


def tape(y, n=6, **kw):
    return "".join(cell(i, y, MAIN[i], **kw) for i in range(n))


figs = {}

# 1 Cover: one list, three readers at different places.


def reader(i, y, name, color):
    return tri_u(mid(i), y, color) + rect(mid(i) - 26, y + 9, 52, 22, P, 6, color) + txt(mid(i), y + 25, name, 12, LW)


figs["Cover"] = "\n".join([
    txt(180, 40, "add only at the end", 15, LIME, weight=600),
    "".join(fade(0.15 * i, cell(i, 70, MAIN[i])) for i in range(6)),
    fade(1.0, rect(tx(6), 70, CW, CH, "none", 6, LIME, 2, True) + txt(mid(6), 98, "+", 22, LIME)),
    up(1.2, reader(1, 140, "audit", LW)),
    up(1.4, reader(3, 140, "alerts", LW)),
    up(1.6, reader(5, 140, "wallet", LIME)),
    fade(1.9, rect(40, 208, 280, 56, P, 12, LIME) + txt(180, 232, "one list, many readers", 16, LW, weight=600)
         + txt(180, 253, "each keeps its own place", 13, MUT)),
])

# 2 A new service, an old chain.
a0, a1 = T(2, "has been running", 3.0), T(2, "starts today", 6.0)
a2, a3 = T(2, "Alice opens", 9.0), T(2, "How can it learn", 12.0)
old = "".join(fade(0.8 + 0.3 * i, cell(i, 48, MAIN[i], number=False)) for i in range(6))
figs["JoinLate"] = "\n".join([
    fade(0.3, txt(12, 30, "the chain: years of blocks", 13, LW, anchor="start", weight=600)),
    old,
    fade(a0 + 0.8, txt(348, 30, "still growing →", 12, MUT, anchor="end")),
    up(a1, rect(60, 140, 240, 112, P, 12, LW) + txt(180, 162, "new balance service", 14, LW, weight=600)
       + line(76, 172, 284, 172) + txt(100, 196, "Alice", 13, MUT, anchor="start") + txt(100, 218, "Bob", 13, MUT, anchor="start")
       + txt(260, 196, "–", 15, MUT, anchor="end", code=True) + txt(260, 218, "–", 15, MUT, anchor="end", code=True)
       + txt(180, 242, "empty table", 12, MUT)),
    pop(a2 + 0.6, pill(216, 180, 68, 24, "???", fill=CORAL, stroke=CORAL, ink=INK)),
    drawn("M110 96 C110 120 180 112 180 134", a3, LIME, 3),
    pop(a3 + 0.5, f'<path d="M180 140 l-6 -10 h12 z" fill="{LIME}"/>' + txt(232, 122, "how?", 16, LIME, weight=600)),
    caption("it was not there when it happened", a3 + 0.9, y=284),
])

# 4 A log only grows at the end.
b0, b1 = T(4, "a list of events", 0.5), T(4, "Writers add", 4.0)
b2, b3 = T(4, "called its offset", 6.5), T(4, "Old entries", 8.0)
b4, b5 = T(4, "You add a line", 11.0), T(4, "never rub one out", 12.0)
figs["OnlyAppend"] = "\n".join([
    fade(0.6, txt(12, 86, "oldest", 12, MUT, anchor="start") + txt(348, 86, "newest →", 12, MUT, anchor="end")),
    "".join(fade(0.6 + 0.3 * i, cell(i, 96, MAIN[i], number=False)) for i in range(4)),
    pop(b1 + 0.3, pill(tx(4) - 4, 40, 92, 28, "writer", stroke=LIME)),
    g("drop", b1 + 0.9, fade(b1 + 0.9, cell(4, 96, MAIN[4], stroke=LIME, number=False))),
    g("drop", b1 + 1.7, fade(b1 + 1.7, cell(5, 96, MAIN[5], stroke=LIME, number=False))),
    "".join(pop(b2 + 0.12 * i, txt(mid(i), 153, i, 14, LIME, code=True, weight=600)) for i in range(6)),
    fade(b2 + 0.8, txt(180, 172, "offset", 13, LIME)),
    fade(b3, line(tx(0), 188, tx(5) + CW, 188, LW, 2) + txt(180, 208, "written entries stay as they are", 13, LW)),
    up(b4, rect(96, 220, 168, 44, "#fff", 8) + line(180, 224, 180, 260, MUT)
       + line(108, 234, 168, 234, G) + line(108, 244, 168, 244, G) + line(108, 254, 160, 254, G) + line(192, 234, 252, 234, G)),
    drawn("M192 244 H246", b4 + 0.5, G, 2),
    pop(b5, txt(282, 250, "✗", 26, CORAL, weight=600) + txt(314, 248, "erase", 12, CORAL)),
    caption("only add at the end", b5 + 0.5, y=290),
])

# 5 Each reader keeps its own offset.
c0, c1 = T(5, "Reading removes nothing", 0.3), T(5, "like a bookmark", 3.0)
c2, c3 = T(5, "A fast reader", 5.0), T(5, "A slow one", 6.5)
c4, c5 = T(5, "go back", 9.0), T(5, "A queue is different", 11.0)
c6 = T(5, "is deleted", 12.5)


def mark(name, color):
    return tri_u(0, 0, color) + rect(-27, 8, 54, 21, P, 6, color) + txt(0, 23, name, 12, LW)


def at(i, y):
    return (mid(i), y)


q = lambda x, n: rect(x, 244, 58, 26, P, 6, LW) + txt(x + 29, 262, f"job {n}", 12, LW)
figs["OwnPlace"] = "\n".join([
    tape(10),
    fade(c1, walk(mark("wallet", LIME), [at(0, 76), at(5, 76)], [c2])),
    fade(c1 + 0.2, walk(mark("alerts", LW), [at(0, 110), at(1, 110), at(3, 110)], [c1 + 0.8, c3 + 0.3])),
    fade(c1 + 0.4, walk(mark("audit", LW), [at(3, 144), at(1, 144)], [c4])),
    fade(c4 + 0.4, txt(mid(1) + 34, 166, "read again", 12, LIME, anchor="start")),
    fade(c5, line(12, 200, 348, 200) + txt(12, 232, "a queue:", 13, MUT, anchor="start", weight=600)
         + q(190, 2) + q(260, 3)),
    fade(c5, out(c6 + 0.4, q(120, 1))),
    pop(c6 + 0.6, txt(149, 262, "done ✓", 12, CORAL, weight=600)),
    caption("a log keeps them, a queue does not", c6 + 0.8, y=292),
])

# 6 Replay: one cursor, one table.
d0 = T(6, "Start from nothing", 3.0)
d1, d2, d3 = T(6, "Alice gets ten", 4.5), T(6, "She pays Bob", 6.0), T(6, "Bob pays", 7.5)
d4, d5 = T(6, "and so on", 9.0), T(6, "At the end", 11.0)
d6 = T(6, "Same entries", 17.0)
step_t = [d1, d2, d3, d4, d4 + 0.4, d4 + 0.8]
assert d4 + 1.1 <= d5 + 0.2, "steps overrun the end line"
ring = f'<rect x="-3" y="-3" width="{CW + 6}" height="{CH + 6}" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/>'
rows = []
for r, name in enumerate(NAMES):
    y = 106 + r * 36
    rows.append(rect(70, y, 220, 30, P, 6, MID) + txt(84, y + 20, name, 14, LW, anchor="start"))
    value, since = 0, None
    seq = [(None, 0)]
    for t, state in zip(step_t, STATES):
        v = state.get(name, 0)
        if v != seq[-1][1]:
            seq.append((t + 0.15, v))
    for k, (t, v) in enumerate(seq):
        s = txt(276, y + 21, v, 16, LIME if t else MUT, anchor="end", code=True, weight=600)
        end = seq[k + 1][0] if k + 1 < len(seq) else None
        if t is None:
            rows.append(out(end, s) if end else s)
        else:
            rows.append(out(end, fade(t, s)) if end else fade(t, s))
figs["ReplayState"] = "\n".join([
    tape(10),
    fade(d1, walk(ring, [(tx(i), 10) for i in range(6)], step_t[1:])),
    during(d0, d1, txt(180, 98, "start: every balance is zero", 13, MUT)),
    "".join(rows),
    pop(d5, rect(64, 102, 232, 148, "none", 10, LIME, 3)),
    caption("same entries, same order, same result", d6, y=280),
])

# 7 The same list in three places.
e0, e1 = T(7, "A database writes", 0.3), T(7, "before its data files", 2.5)
e2, e3 = T(7, "After a crash", 4.0), T(7, "Raft keeping", 7.0)
e4, e5 = T(7, "Apache Kafka", 10.0), T(7, "Different tools", 13.0)


def minis(x, y, n, t, color=LIME, gap=0.18, w=16):
    return "".join(pop(t + gap * i, rect(x + i * (w + 3), y, w, 18, color, 3)) for i in range(n))


figs["SameList"] = "\n".join([
    fade(e0, rect(8, 8, 344, 80, P, 10, MID) + txt(20, 30, "database", 14, LW, anchor="start", weight=600)
         + txt(20, 50, "write-ahead log", 12, MUT, anchor="start")),
    minis(140, 34, 4, e0 + 0.5),
    fade(e1, drawn("M222 43 H252", e1, LW, 2) + tri_r(260, 43, LW) + rect(266, 24, 74, 40, G, 6, LW)
         + txt(303, 49, "data files", 12, LW)),
    pop(e2, txt(303, 80, "✗ crash", 12, CORAL, weight=600)),
    drawn("M148 64 C180 82 236 82 266 62", e2 + 0.8, LIME, 2),
    fade(e2 + 1.2, txt(140, 80, "replay", 12, LIME, anchor="start")),
    fade(e3, rect(8, 96, 344, 80, P, 10, MID) + txt(20, 118, "Raft", 14, LW, anchor="start", weight=600)
         + txt(20, 138, "same log on", 12, MUT, anchor="start") + txt(20, 154, "several servers", 12, MUT, anchor="start")
         + "".join(txt(150, 118 + k * 22, f"S{k + 1}", 12, MUT) for k in range(3))),
    "".join(minis(166, 105 + k * 22, 6, e3 + 0.3 + 0.12 * k) for k in range(3)),
    fade(e4, rect(8, 184, 344, 80, P, 10, MID) + txt(20, 206, "Kafka", 14, LW, anchor="start", weight=600)
         + txt(20, 226, "a log as a service", 12, MUT, anchor="start")),
    minis(150, 215, 5, e4 + 0.4),
    fade(e4 + 1.2, txt(150, 207, "writers →", 12, MUT, anchor="start") + drawn("M250 224 H292", e4 + 1.4, LW, 2)
         + tri_r(300, 224, LW) + txt(322, 228, "readers", 12, LW)),
    caption("different tools, one idea", e5, y=290),
])

# 8 A chain is a replicated log.
f0, f1 = T(8, "Blocks are the entries", 0.3), T(8, "Many nodes", 4.0)
f2, f3 = T(8, "A full sync", 6.0), T(8, "executes every block", 8.0)
f4, f5 = T(8, "A snap sync", 11.0), T(8, "trusted checkpoint", 13.0)


def squares(y, t, idx, stroke=LIME, gap=0.0, fill=P):
    return "".join(pop(t + gap * k, rect(tx(i) + 9, y, 28, 24, fill, 5, stroke) + txt(mid(i), y + 17, i, 13, LW, code=True))
                   for k, i in enumerate(idx))


def node_row(y, name, color=LW):
    return txt(10, y - 5, name, 12, color, anchor="start", weight=600)


figs["ChainLog"] = "\n".join([
    fade(f0, txt(10, 22, "a chain", 13, LW, anchor="start", weight=600)),
    "".join(fade(f0 + 0.15 * i, cell(i, 30, MAIN[i])) for i in range(6)),
    fade(f0 + 1.3, txt(348, 22, "offset = block height", 12, LIME, anchor="end")),
    fade(f1, node_row(114, "node N1") + node_row(154, "node N2")),
    squares(114, f1 + 0.2, range(6), MID) + squares(154, f1 + 0.5, range(6), MID),
    fade(f2, node_row(198, "new node N3, full sync", LIME)),
    fade(f2 + 0.3, "".join(rect(tx(i) + 9, 198, 28, 24, "none", 5, MID, 2, True) for i in range(6))),
    squares(198, f3, range(6), LIME, 0.35),
    fade(f4, node_row(244, "new node N4, snap sync", LIME)),
    fade(f4 + 0.3, "".join(rect(tx(i) + 9, 244, 28, 24, "none", 5, MID, 2, True) for i in range(6))),
    pop(f5, rect(tx(3) + 9, 244, 28, 24, LIME, 5) + txt(mid(3), 261, 3, 13, G, code=True, weight=600)
        + txt(mid(3), 284, "checkpoint", 12, LIME)),
    squares(244, f5 + 0.8, (4, 5), LIME, 0.35),
])

# 9 The indexer's offset, a stop, and catching up.
h0, h1 = T(9, "An indexer reads", 0.3), T(9, "offset is the last", 3.0)
h2, h3 = T(9, "saved with the rows", 5.0), T(9, "Say it stops", 9.0)
h4, h5 = T(9, "Ethereum adds", 11.0), T(9, "At ten a second", 15.0)
h6 = T(9, "it catches up", 17.0)
figs["IndexerOffset"] = "\n".join([
    tape(10),
    fade(h1, walk(tri_u(0, 0, LIME), [(mid(0), 74), (mid(5), 74)], [h1 + 0.3])),
    up(h0, rect(50, 104, 260, 100, P, 12, LW) + txt(180, 122, "indexer database", 13, MUT)),
    fade(h0 + 0.6, pill(64, 134, 108, 30, "balances", stroke=MID)),
    pop(h1 + 0.6, pill(188, 134, 108, 30, "offset: 5", stroke=LIME, code=True)),
    fade(h2, rect(56, 128, 248, 44, "none", 10, LIME, 2, True) + txt(180, 192, "one transaction", 13, LIME, weight=600)),
    pop(h3, pill(20, 84, 116, 26, f"stopped {HOURS} h", fill=CORAL, stroke=CORAL, ink=INK)),
    fade(h4, txt(12, 224, "behind the newest block", 12, MUT, anchor="start")
         + rect(12, 230, 336, 20, P, 6, MID)),
    g("grow", h4 + 1.0, rect(12, 230, 336, 20, CORAL, 6)),
    pop(h4 + 2.2, txt(348, 222, f"up to {BEHIND}", 13, CORAL, anchor="end", code=True, weight=600)),
    g("grow", h6, rect(12, 230, 336, 20, LIME, 6)),
    pop(h5, txt(180, 271, f"toy rate: {SPEED} blocks a second", 12, MUT)),
    pop(h6 + 1.1, txt(180, 292, f"caught up in about {CAUGHT} s", 14, LIME, weight=600)),
])

# 10 and 11 share a two-row chain: the old blocks on top, the replacing branch below.
BW, BH, Y1, Y2 = 44, 42, 10, 62


def block(i, y, h, stroke=MID, ink=LW, sub=MUT, fill=P, dash=False):
    x = tx(i)
    return (rect(x, y, BW, BH, fill, 6, stroke, 2, dash) + txt(x + BW / 2, y + 18, i, 14, ink, weight=600)
            + txt(x + BW / 2, y + 34, h, 12, sub, code=True))


def main_row(n=6):
    return "".join(block(i, Y1, OLD_H[i]) for i in range(n))


def old_gone(i):
    return block(i, Y1, OLD_H[i], CORAL, CORAL, CORAL, G, True)


def new_block(i):
    return block(i, Y2, NEW_H[i], LIME, LIME, LIME)


def fork_line(color=LIME):
    return (f'<path d="M{tx(4) - 2:g} {Y2 + 21} C{tx(4) - 16:g} {Y2 + 21} {mid(3):g} {Y2 + 14} {mid(3):g} {Y1 + BH + 6}" '
            f'fill="none" stroke="{color}" stroke-width="2"/>')


i0, i1 = T(10, "an unfinished entry", 1.0), T(10, "nobody has acted", 3.0)
i2, i3 = T(10, "shows you its newest", 5.0), T(10, "A reorg swaps", 9.0)
i4, i5 = T(10, "Same height", 12.0), T(10, "risky bookmark", 15.0)
figs["NewestBlocks"] = "\n".join([
    main_row(4),
    block(4, Y1, OLD_H[4]) + block(5, Y1, OLD_H[5]),
    fade(i3, old_gone(4)) + fade(i3 + 0.2, old_gone(5)),
    during(i2, i3, rect(tx(4) - 3, Y1 - 3, 2 * STEP + 3, BH + 6, "none", 8, CORAL, 3)),
    during(i2, i3, txt(tx(5) + BW, Y1 + BH + 20, "not final yet", 13, CORAL, anchor="end", weight=600)),
    fade(i3 + 0.3, fork_line()),
    up(i3 + 0.4, new_block(4)), up(i3 + 0.7, new_block(5)), up(i3 + 1.0, new_block(6)),
    pop(i4, rect(tx(5) - 4, Y1 - 4, BW + 8, BH + 8, "none", 9, LW, 3) + rect(tx(5) - 4, Y2 - 4, BW + 8, BH + 8, "none", 9, LW, 3)),
    fade(i4 + 0.5, txt(180, 134, f"height 5: {OLD_H[5]} then {NEW_H[5]}", 14, LW, code=True)),
    pop(i5, pill(88, 146, 184, 30, "saved: “block 5” ?", stroke=CORAL, fs=14)),
    fade(i0, rect(12, 190, 336, 78, P, 10, MID) + txt(24, 210, "Raft, part 13", 12, MUT, anchor="start")
         + pill(24, 220, 74, 32, "entry 1", stroke=MID) + pill(104, 220, 74, 32, "entry 2", stroke=MID)),
    fade(i0 + 0.4, out(i0 + 1.8, pill(184, 220, 74, 32, "entry 3 ?", stroke=CORAL))),
    fade(i0 + 2.05, pill(184, 220, 74, 32, "new 3", stroke=LIME)),
    pop(i1, txt(304, 233, "never", 12, LIME, weight=600) + txt(304, 249, "applied", 12, LIME, weight=600)),
    caption("a chain lets you read before it settles", i5 + 0.7, y=290),
])

j0, j1 = T(11, "saves each blocks", 0.5), T(11, "It has reached", 3.0)
j2, j3 = T(11, "Then the chain replaces", 5.0), T(11, "adds six", 7.0)
j4, j5 = T(11, "It steps back", 9.0), T(11, "at block three", 11.0)
j6, j7 = T(11, "It undoes five", 13.0), T(11, "then applies", 15.0)
table, seq = replay(MAIN), []
seq.append((None, dict(table), 5))
for k, height in enumerate((5, 4)):
    apply(table, MAIN[height], -1)
    seq.append((j6 + 0.7 * k, dict(table), height - 1))
for k, height in enumerate((4, 5, 6)):
    apply(table, NEW[height])
    seq.append((j7 + 0.55 * k, dict(table), height))
assert table == replay(NEW)


def timed(k, s):
    t = seq[k][0]
    end = seq[k + 1][0] if k + 1 < len(seq) else None
    if t is None:
        return out(end, s)
    return out(end, fade(t, s)) if end else fade(t, s)


cols = []
for c, name in enumerate(NAMES):
    x = 12 + c * 85
    cols.append(rect(x, 176, 81, 52, P, 8, MID) + txt(x + 40, 194, name, 13, MUT))
    for k in range(len(seq)):
        changed = k and seq[k][1].get(name, 0) != seq[k - 1][1].get(name, 0)
        cols.append(timed(k, txt(x + 40, 218, seq[k][1].get(name, 0), 17, LIME if changed else LW, code=True, weight=600)))
off = "".join(timed(k, txt(180, 256, f"saved offset: {seq[k][2]}", 14, LIME, code=True)) for k in range(len(seq)))
look = f'<rect x="-4" y="-4" width="{BW + 8}" height="{BH + 8}" rx="10" fill="none" stroke="{LW}" stroke-width="3"/>'
s5 = min(j4 + 0.1, j5 - 0.9)
s4 = (s5 + j5) / 2
assert j1 < s5 < s4 < j5
figs["StepBack"] = "\n".join([
    main_row(6),
    fade(j1, out(j6 - 0.1, walk(look, [(tx(5), Y1), (tx(4), Y1), (tx(3), Y1)], [s4, j5]))),
    fade(j2 + 0.6, fork_line()),
    up(j2 + 0.6, new_block(4)), up(j2 + 0.9, new_block(5)), up(j3, new_block(6)),
    during(s5, j6 - 0.1, txt(mid(5), 126, "✗", 18, CORAL, weight=600)),
    during(s4, j6 - 0.1, txt(mid(4), 126, "✗", 18, CORAL, weight=600)),
    pop(j5 + 0.4, rect(tx(3), Y1, BW, BH, LIME, 6) + txt(mid(3), Y1 + 18, 3, 14, G, weight=600)
        + txt(mid(3), Y1 + 34, OLD_H[3], 12, G, code=True) + txt(mid(3), 126, "✓ match", 13, LIME, weight=600)),
    fade(j6, old_gone(5)), fade(j6 + 0.7, old_gone(4)),
    "".join(pop(j7 + 0.55 * k, rect(tx(i) - 2, Y2 - 2, BW + 4, BH + 4, "none", 8, LIME, 3)) for k, i in enumerate((4, 5, 6))),
    during(j6, j7, txt(180, 160, "undo 5, then 4", 14, CORAL, weight=600)),
    fade(j7 + 0.25, txt(180, 160, "apply the new 4, 5, 6", 14, LIME, weight=600)),
    fade(j0, "".join(cols)),
    fade(j1, off),
    caption("undo to the shared block, then replay", j7 + 1.8, y=290),
])

# 12, 13, 14: the shards.
assert [len(l) for l in LANES] == [4, 5, 1, 1]
OWNER = ["Bob", "Alice", "cafe", "taxi"]
assert all(c[1] == OWNER[s] for s, l in enumerate(LANES) for c in l)
LX, LS = 96, 50


def lane_y(s):
    return 98 + s * 42


def lane_bg(s, color=MID):
    y = lane_y(s)
    return (rect(8, y, 344, 36, P, 8, color) + txt(18, y + 15, f"shard {s}", 12, MUT, anchor="start")
            + txt(18, y + 30, OWNER[s], 13, LW, anchor="start", weight=600))


def chip(x, y, delta, color=MID, ink=LW, fill=G):
    return rect(x, y, 44, 26, fill, 6, color) + txt(x + 22, y + 18, signed(delta), 13, ink, code=True, weight=600)


def chip_at(s, k, **kw):
    return chip(LX + k * LS, lane_y(s) + 5, LANES[s][k][2], **kw)


k0, k1 = T(12, "writes its own log", 0.5), T(12, "split the log", 5.0)
k2, k3 = T(12, "A hash of the address", 8.0), T(12, "A payment becomes", 11.0)
k4, k5 = T(12, "Each goes to", 15.0), T(12, "minus three", 12.0)
minus = LANES[1].index((1, "Alice", -3))
plus = LANES[0].index((1, "Bob", 3))


def flying(s, k, start, color):
    end = (LX + k * LS, lane_y(s) + 5)
    return walk(chip(0, 0, LANES[s][k][2], color, color), [start, end], [k4])


rest, n = [], 0
for c in CHANGES:
    s = shard(c[1], 4)
    k = LANES[s].index(c)
    if (s, k) not in ((1, minus), (0, plus)):
        rest.append(pop(k4 + 0.7 + 0.12 * n, chip_at(s, k)))
        n += 1
figs["SplitShards"] = "\n".join([
    fade(k0, pill(16, 8, 142, 28, "indexer", stroke=LW)),
    pop(k0 + 0.6, pill(16, 46, 142, 30, "Alice → Bob: 3", stroke=LW, fs=14)),
    "".join(up(k1 + 0.15 * s, lane_bg(s)) for s in range(4)),
    fade(k2, txt(344, 26, "shard = hash(address)", 12, LIME, anchor="end")),
    fade(k3, drawn("M162 61 H184", k3, LW, 2) + tri_r(192, 61, LW)),
    during(k5, k4, txt(222, 44, "Alice", 12, CORAL)), during(k5 + 0.8, k4, txt(300, 44, "Bob", 12, LIME)),
    fade(k5, flying(1, minus, (200, 50), CORAL)),
    fade(k5 + 0.8, flying(0, plus, (278, 50), LIME)),
    "".join(rest),
    caption("one address, always one shard", k4 + 2.2, y=288),
])

l0, l1 = T(13, "land in one shard", 0.5), T(13, "Across shards", 4.0)
l2, l3 = T(13, "read at its own", 6.0), T(13, "a reader sees Bob", 8.0)
l4, l5 = T(13, "before it sees", 10.0), T(13, "pick the key", 13.0)
# The read order printed by sims/shards.py: Alice +10, Bob +3, Bob -1, Alice -3.
assert "read Alice+10@0 Bob+3@1 Bob-1@2 Alice-3@1" in sim_out("shards")
reads = [(1, 0, l3 - 0.5), (0, 0, l3 + 0.4), (0, 1, l3 + 1.2), (1, 1, max(l4 + 0.4, l3 + 2.0))]
badge = []
for order, (s, k, t) in enumerate(reads, 1):
    x, y = LX + k * LS, lane_y(s) + 5
    color = CORAL if (s, k) == (1, 1) else LIME
    badge.append(pop(t, chip_at(s, k, color=color, ink=color) + f'<circle cx="{x + 42:g}" cy="{y + 1:g}" r="9" fill="{color}"/>'
                     + txt(x + 42, y + 5, order, 12, G if color == LIME else INK, weight=600)))
says = [("Alice +10", LW), ("Bob +3", LIME), ("Bob −1", LIME), ("Alice −3", CORAL)]
line_up = "".join(pop(t, pill(10 + i * 86, 40, 82, 28, f"{i + 1}. {s}", stroke=c, fs=12))
                  for i, ((s, c), (_, _, t)) in enumerate(zip(says, reads)))
figs["ShardOrder"] = "\n".join([
    "".join(lane_bg(s) + "".join(chip_at(s, k) for k in range(len(LANES[s]))) for s in range(4)),
    during(l0, l1, rect(8, lane_y(1), 344, 36, "none", 8, LIME, 3)),
    during(l0 + 0.4, l1, txt(180, 30, "Alice's changes: in order", 14, LIME, weight=600)),
    during(l1, l3 - 0.6, txt(180, 30, "between shards: no order", 14, CORAL, weight=600)),
    fade(l3 - 0.5, txt(180, 24, "what one reader sees", 13, MUT)),
    "".join(badge),
    line_up,
    fade(reads[3][2] + 0.3, txt(180, 88, "Bob is paid and spends, then Alice pays", 13, CORAL, weight=600)),
    caption("key by what must stay in order", l5, y=288),
])

m0, m1 = T(14, "form a consumer group", 0.5), T(14, "Each shard goes", 3.0)
m2, m3 = T(14, "take two shards", 5.5), T(14, "If one dies", 8.0)
m4, m5 = T(14, "the other takes over", 9.5), T(14, "saved offsets", 11.0)
m6, m7 = T(14, "An alerts group", 13.0), T(14, "offsets of its own", 15.0)


def sbox(s):
    y = 28 + s * 44
    return rect(10, y, 96, 36, P, 8, MID) + txt(58, y + 23, f"shard {s}", 13, LW, weight=600)


def sy(s):
    return 46 + s * 44


def rbox(y, name, color=LW):
    return rect(246, y, 104, 40, P, 10, color) + txt(298, y + 25, name, 14, color, weight=600)


def wire(s, y, t, color=LW):
    return drawn(f"M108 {sy(s)} C170 {sy(s)} 186 {y} 242 {y}", t, color, 2.5)


figs["ReaderGroup"] = "\n".join([
    "".join(sbox(s) for s in range(4)),
    fade(m0, txt(298, 20, "balances group", 13, MUT)),
    pop(m0 + 0.3, rbox(46, "reader 1")), pop(m0 + 0.5, rbox(130, "reader 2")),
    wire(0, 66, m1) + wire(1, 66, m1 + 0.3),
    out(m3 + 0.4, wire(2, 150, m1 + 0.6) + wire(3, 150, m1 + 0.9)),
    during(m2, m3, txt(298, 104, "two shards", 12, LIME, weight=600) + txt(298, 188, "two shards", 12, LIME, weight=600)),
    fade(m3, rect(246, 130, 104, 40, CORAL, 10) + txt(298, 155, "reader 2 ✗", 14, INK, weight=600)),
    wire(2, 70, m4, LIME) + wire(3, 74, m4 + 0.3, LIME),
    pop(m5, txt(298, 104, "from the saved", 12, LIME, weight=600) + txt(298, 119, "offsets", 12, LIME, weight=600)),
    up(m6, rect(10, 214, 340, 48, P, 10, LIME) + txt(180, 234, "alerts group", 14, LIME, weight=600)
       + txt(180, 252, "reads all four shards too", 13, LW)),
    fade(m7, txt(180, 284, "its own offsets", 14, LIME, weight=600)),
])

n0, n1 = T(15, "the hash of the address", 0.5), T(15, "Grow from four", 4.0)
n2, n3 = T(15, "most addresses move", 6.0), T(15, "about eight in ten", 8.0)
n4, n5 = T(15, "old changes wait", 10.0), T(15, "new ones go", 12.0)
n6 = T(15, "A reader may", 14.0)
assert shard("Bob", 4) == 0 and shard("Bob", 5) == 1 and "Bob 0 to 1" in sim_out("shards")


def vshard(i, y=54):
    x = 10 + i * 69
    return rect(x, y, 64, 118, P, 8, LIME if i == 4 else MID) + txt(x + 32, y + 18, f"shard {i}", 12, MUT)


def tag(i, row, s, color, ink=LW):
    x, y = 15 + i * 69, 80 + row * 29
    return rect(x, y, 54, 24, G, 6, color) + txt(x + 27, y + 17, s, 12, ink, weight=600)


figs["MoreShards"] = "\n".join([
    fade(n0, txt(180, 20, "shard = hash(address) mod N", 13, LW, code=True)),
    "".join(vshard(i) for i in range(4)),
    swap(n1, txt(180, 42, "N = 4", 14, MUT, code=True), txt(180, 42, "N = 5", 14, LIME, code=True, weight=600)),
    g("slide2", n1, fade(n1, vshard(4))),
    "".join(fade(n4 + 0.25 * r, tag(0, r, "Bob old", CORAL if r == 2 else MID)) for r in range(3)),
    g("drop", n5, fade(n5, tag(1, 0, "Bob new", LIME, LIME))),
    fade(n3, txt(12, 196, f"toy model: {MOVED} of 1000 addresses move", 13, LW, anchor="start")),
    fade(n2, rect(12, 204, 336, 16, P, 5, MID)),
    g("grow", n2 + 0.2, rect(12, 204, 336 * MOVED / 1000, 16, CORAL, 5)),
    fade(n6, txt(12, 248, "reader sees:", 13, MUT, anchor="start")),
    pop(n6 + 0.5, pill(108, 232, 98, 28, "1. Bob new", stroke=LIME)),
    pop(n6 + 1.3, pill(212, 232, 98, 28, "2. Bob old", stroke=CORAL)),
    caption("the new change overtakes the old", n6 + 1.9, color=CORAL, y=288),
])

# 16 Trimming: retention, and compaction of changes against totals.
o0, o1 = T(16, "Retention deletes", 2.0), T(16, "replay from the start", 4.0)
o2, o3 = T(16, "Compaction keeps", 6.0), T(16, "an entry says Alice", 9.0)
o4, o5 = T(16, "plus ten", 12.0), T(16, "only minus four", 15.0)
o6 = T(16, "Keep totals", 18.0)
assert ALICE_D == ["+10", "-3", "-2", "+1", "-4"] and ALICE_T == ["10", "7", "5", "6", "2"]


def ent(i, y, s, color=MID, ink=LW, fill=P, dash=False):
    x = 14 + i * 50
    return rect(x, y, 44, 28, fill, 6, color, 2, dash) + txt(x + 22, y + 19, s.replace("-", "−"), 14, ink, code=True, weight=600)


def keep_last(values, y, t, color):
    kept = "".join(ent(i, y, v) for i, v in enumerate(values[:-1]))
    gone = "".join(ent(i, y, v, MID, MID, G, True) for i, v in enumerate(values[:-1]))
    return swap(t, kept, gone) + ent(4, y, values[-1]) + fade(t + 0.3, ent(4, y, values[-1], color, color))


figs["TrimHistory"] = "\n".join([
    fade(0.3, txt(14, 22, "retention: the oldest go", 13, LW, anchor="start", weight=600)),
    "".join(out(o0 + 0.3 * i, ent(i, 30, ALICE_D[i])) + fade(o0 + 0.3 * i + 0.25, ent(i, 30, ALICE_D[i], MID, MID, G, True)) for i in range(2)),
    "".join(ent(i, 30, ALICE_D[i]) for i in range(2, 5)),
    pop(o1, txt(272, 42, "replay from", 12, CORAL, anchor="start", weight=600) + txt(272, 57, "start ✗", 12, CORAL, anchor="start", weight=600)),
    fade(o2, line(14, 72, 346, 72) + txt(14, 94, "compaction: entries are totals", 13, LW, anchor="start", weight=600)),
    fade(o2 + 0.4, keep_last(ALICE_T, 102, o3, LIME)),
    pop(o3 + 0.7, txt(272, 114, "balance", 12, LIME, anchor="start") + txt(272, 132, "2 ✓", 16, LIME, anchor="start", code=True, weight=600)),
    fade(o4 - 0.3, line(14, 148, 346, 148) + txt(14, 170, "compaction: entries are changes", 13, LW, anchor="start", weight=600)),
    fade(o4, keep_last(ALICE_D, 178, o5, CORAL)),
    pop(o5 + 0.5, txt(272, 190, "“balance”", 12, CORAL, anchor="start") + txt(272, 208, "−4 ✗", 16, CORAL, anchor="start", code=True, weight=600)),
    up(o6, pill(30, 228, 120, 30, "snapshot", stroke=LIME) + txt(180, 249, "+", 18, LW) + pill(210, 228, 120, 30, "later entries", stroke=LIME)),
    caption("enough to rebuild the state", o6 + 0.7, y=284),
])

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    svg = "\n".join(l for l in svg.split("\n") if l)
    assert "{" not in svg and "}" not in svg, name
    for tg in re.findall(r"<[a-z]+[^>]*>", svg):
        assert tg.count("class=") <= 1, (name, tg)
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print("wrote", len(figs), "figures", "with word timings" if CARDS else "with placeholder timings")
