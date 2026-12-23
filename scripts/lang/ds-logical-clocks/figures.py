"""Generate the ds-logical-clocks short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/ds-logical-clocks/figures.py \
           src/components/shorts/figures/ds-logical-clocks
Every number comes from sims/. Animation timings come from the narration's word timings in
public/shorts/ds-logical-clocks/audio/manifest.json; without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import chain  # noqa: E402
import mempool  # noqa: E402
import status  # noqa: E402
import story  # noqa: E402

OUT = sys.argv[1]
SLUG = "ds-logical-clocks"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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


def up(d, inner):
    return g("up", d, inner)


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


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


def head(x1, y1, x2, y2, color, size=9):
    """Arrow head at (x2, y2), pointing away from (x1, y1)."""
    a = math.atan2(y2 - y1, x2 - x1)
    p = [(x2, y2)] + [(x2 - size * math.cos(a + s * 0.45), y2 - size * math.sin(a + s * 0.45)) for s in (-1, 1)]
    return '<path d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in p) + f' Z" fill="{color}"/>'


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


# ---------- three timelines ----------
ROW = dict(S1=44, S2=112, S3=180)
GEN = dict(tidy=(72, "S3"), take=(92, "S1"), tell=(158, "S1"), hear=(196, "S2"), **{"pass": (254, "S2")}, get=(300, "S3"))
PAY = dict(report=(72, "S3"), request=(80, "S1"), approve=(144, "S1"), tell=(208, "S1"), hear=(252, "S2"), send=(322, "S2"))
assert [e.label for e in story.GENERIC] == list(GEN) and sorted(e.label for e in story.PAY) == sorted(PAY)
for run, pos in ((story.GENERIC, GEN), (story.PAY, PAY)):
    assert all(pos[e.label][1] == e.server for e in run)
R = 14


def at(pos, name):
    x, s = pos[name]
    return x, ROW[s]


def lanes():
    out_ = []
    for s in ROW:
        y = ROW[s]
        out_.append(line(52, y, 348, y, MID, 3) + txt(10, y + 5, s, 15, LW, anchor="start", weight=600))
    return "".join(out_)


def ends(pos, a, b, pad=R + 2):
    (x1, y1), (x2, y2) = at(pos, a), at(pos, b)
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    return x1 + ux * pad, y1 + uy * pad, x2 - ux * pad, y2 - uy * pad


def edge(pos, a, b, color=LW, w=2.5):
    x1, y1, x2, y2 = ends(pos, a, b)
    return line(x1, y1, x2, y2, color, w) + head(x1, y1, x2, y2, color)


def edge_drawn(pos, a, b, d, color=LIME, w=4):
    x1, y1, x2, y2 = ends(pos, a, b)
    return drawn(f"M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}", d, color, w) + fade(d + 0.45, head(x1, y1, x2, y2, color, 11))


def dot(pos, name, label=None, stroke=LW, fill=P, inside="", ink=LW, below=True):
    x, y = at(pos, name)
    s = f'<circle cx="{x}" cy="{y}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    if inside != "":
        s += txt(x, y + 5.5, inside, 15, ink, weight=600)
    s += txt(x, y + R + 17, name if label is None else label, 13, MUT)
    return s


def ring(pos, name, color):
    x, y = at(pos, name)
    return f'<circle cx="{x}" cy="{y}" r="{R + 5}" fill="none" stroke="{color}" stroke-width="3"/>'


L = story.L


# ---------- vector clock boxes ----------
def vec(x, y, clock, color=LW, names=True, hi=()):
    """Two boxes, S1 and S2, centred on x with their top at y."""
    s = ""
    for i, srv in enumerate(("S1", "S2")):
        bx = x - 44 + i * 46
        n = clock.get(srv, 0)
        s += rect(bx, y, 42, 40, P, 6, LIME if srv in hi else color)
        s += txt(bx + 21, y + 15, srv, 12, MUT) + txt(bx + 21, y + 34, n, 16, LW if n else MUT, code=True, weight=600)
    return s


def record(x, y, value, clock, color=LW, hi=(), w=128):
    return (rect(x - w / 2, y, w, 76, P, 10, color) + txt(x, y + 21, value, 15, color, weight=600)
            + vec(x, y + 29, clock, MID, hi=hi))


START, CANCEL, APPROVE, MERGED = status.START, status.CANCEL, status.APPROVE, status.MERGED

figs = {}

# 1 Cover: the withdrawal run with its Lamport numbers.
figs["Cover"] = "\n".join([
    lanes(),
    drawn("M%.1f %.1f L%.1f %.1f" % ends(PAY, "tell", "hear"), 0.6, LW, 2.5), head(*ends(PAY, "tell", "hear"), LW),
    "".join(pop(0.2 + 0.2 * i, dot(PAY, e, "", stroke=CORAL if e == "report" else LIME, inside=L[e]))
            for i, e in enumerate(("request", "approve", "tell", "hear", "send", "report"))),
    txt(PAY["approve"][0], ROW["S1"] + 40, "approve", 13), txt(PAY["send"][0], ROW["S2"] + 40, "send", 13),
    txt(180, 260, "who came first?", 17, LIME, weight=600),
])

# 2 The puzzle: a log sorted by time.
a0, a1 = T(2, "approves", 0.6), T(2, "tells server two", 2.5)
a2, a3, a4 = T(2, "Server two does", 4.0), T(2, "clock runs behind", 6.0), T(2, "Sort the log", 9.0)


def stamp(ms):
    return f"12:00:00.{ms:03d}"


def logrow(y, ms, what, color=LW, stroke=MID):
    return (rect(30, y, 300, 30, P, 6, stroke) + txt(44, y + 20, stamp(ms), 14, color, anchor="start", code=True)
            + txt(316, y + 20, what, 14, color, anchor="end", weight=600))


figs["SentFirst"] = "\n".join([
    pill(24, 14, 100, 42, "server 1", stroke=LW, fs=15), pill(236, 14, 100, 42, "server 2", stroke=LW, fs=15),
    pop(a0, pill(30, 66, 88, 28, "approved", stroke=LIME)),
    drawn("M130 35 H224", a1, LW, 2.5), fade(a1 + 0.5, head(130, 35, 230, 35, LW)),
    fade(a1, g("move", a1, txt(180, 26, "send it", 13, LIME, weight=600), ";--dx:-30px")),
    pop(a2, pill(248, 66, 76, 28, "sent", stroke=LIME)),
    fade(a3, txt(286, 114, f"clock {story.BEHIND_MS} ms slow", 13, CORAL, weight=600)),
    fade(a0, txt(180, 140, "the log", 13)),
    fade(a0, g("move", a4 + 0.4, logrow(186, story.APPROVE_STAMP, "approved"), ";--dy:-36px")),
    fade(a2, g("move", a4 + 0.4, logrow(150, story.SEND_STAMP, "sent"), ";--dy:36px")),
    fade(a4, txt(180, 140 + 92, "sorted by time", 13, LIME, weight=600)),
    pop(a4 + 1.6, pill(62, 248, 236, 32, "money left before approval?", fill=CORAL, stroke=CORAL, ink=INK, fs=14)),
])

# 4 Happens-before: the three rules.
b0, b1 = T(4, "Forget the time", 0.3), T(4, "On one server", 3.0)
b2, b3, b4 = T(4, "A message is sent", 5.0), T(4, "links chain together", 8.0), T(4, "Leslie Lamport", 10.0)
base = lanes() + edge(GEN, "tell", "hear", MID, 2) + edge(GEN, "pass", "get", MID, 2)
dots = "".join(dot(GEN, n) for n in GEN)
figs["CauseOrder"] = "\n".join([
    base,
    edge_drawn(GEN, "take", "tell", b1 + 0.3),
    edge_drawn(GEN, "tell", "hear", b2 + 0.3),
    edge_drawn(GEN, "hear", "pass", b3 + 0.2), edge_drawn(GEN, "pass", "get", b3 + 0.7),
    dots,
    fade(b1, txt(125, 20, "same server", 13, LIME, weight=600)),
    fade(b2, txt(215, 82, "message", 13, LIME, weight=600)),
    fade(b3 + 0.9, ring(GEN, "take", LIME) + ring(GEN, "get", LIME)),
    fade(b3 + 0.9, txt(180, 238, "so take happens before get", 14, LW, weight=600)),
    caption("happens before: cause can flow", b4, y=268),
])

# 5 Concurrent: no path either way.
c0, c1, c2 = T(5, "tidies", 0.6), T(5, "Follow the arrows", 3.0), T(5, "never reach", 5.0)
c3, c4, c5 = T(5, "Go from there", 7.0), T(5, "Neither could affect", 10.0), T(5, "concurrent", 12.0)
figs["NoPath"] = "\n".join([
    base, dots,
    pop(c0, ring(GEN, "tidy", CORAL)),
    edge_drawn(GEN, "tidy", "get", c1 + 0.4, CORAL),
    pop(c2, ring(GEN, "take", LIME) + txt(GEN["take"][0] - 30, 26, "✗", 20, CORAL, weight=600)),
    edge_drawn(GEN, "take", "tell", c3 + 0.2), edge_drawn(GEN, "tell", "hear", c3 + 0.6),
    edge_drawn(GEN, "hear", "pass", c3 + 1.0), edge_drawn(GEN, "pass", "get", c3 + 1.4),
    fade(c4, txt(GEN["tidy"][0], ROW["S3"] - 24, "✗", 20, CORAL, weight=600)),
    pop(c5, pill(76, 232, 208, 32, "tidy and take: concurrent", stroke=CORAL, fs=13)),
])

# 6 The chain's address: height, place, log.
d0, d1, d2 = T(6, "same address", 1.0), T(6, "block height", 3.0), T(6, "place inside", 5.0)
d3, d4 = T(6, "log number", 7.0), T(6, "Compare height", 11.0)
COLX = (66, 136, 206)


def erow(y, key, who, color=MID):
    return (rect(24, y, 312, 28, P, 6, color) + "".join(txt(x, y + 19, k, 14, LW, code=True, weight=600) for x, k in zip(COLX, key))
            + txt(300, y + 19, who, 14, MUT))


def colmark(i, t):
    return pop(t, rect(COLX[i] - 30, 38, 60, 212, "none", 8, LIME, 2))


YS = [52, 108, 140, 172, 204]
rows6 = "".join(up(d0 + 0.15 * i, erow(y, k, who)) for i, (y, (k, who)) in enumerate(zip(YS, chain.EVENTS)))
figs["ChainClock"] = "\n".join([
    txt(COLX[0], 30, "height", 13, LIME, weight=600), txt(COLX[1], 30, "place", 13, LIME, weight=600),
    txt(COLX[2], 30, "log", 13, LIME, weight=600), txt(300, 30, "from", 13),
    rows6,
    fade(d0, line(24, 94, 336, 94, MID, 2, True)),
    during(d1, d2, colmark(0, d1)), during(d2, d3, colmark(1, d2)), during(d3, d4, colmark(2, d3)),
    fade(d4, drawn("M348 56 V224", d4 + 0.2, LIME, 3) + head(348, 56, 348, 234, LIME)),
    caption("same order on every node", d4 + 1.4, y=272),
])

# 7 and 8: three nodes and their waiting lists.
NX = dict(N1=64, N2=180, N3=296)
LISTS, TIMES, BLOCK = mempool.LISTS, mempool.TIMES, mempool.BLOCK


def node_col(n, y=62):
    x = NX[n]
    return rect(x - 52, y, 104, 160, P, 10, MID) + txt(x, y + 22, "node " + n[1], 14, LW, weight=600)


def pay(x, y, who, color=LW, extra=""):
    return rect(x - 44, y, 88, 28, G, 6, color) + txt(x, y + 19, who + extra, 14, color, weight=600)


e0, e1 = T(7, "no height", 1.0), T(7, "each node keeps", 3.0)
e2, e3 = T(7, "Alice, Bob and Carol", 6.0), T(7, "are concurrent", 9.0)
e4, e5 = T(7, "Gossip travels", 11.0), T(7, "lists them differently", 13.0)
lists7 = []
for n in mempool.NODES:
    for i, who in enumerate(LISTS[n]):
        own = mempool.HOME[who] == n
        t = e2 + 0.5 if own else e4 + 0.3 + (TIMES[n][who] - 30) / 130 * 1.6
        lists7.append(up(t, pay(NX[n], 94 + i * 36, who, LIME if own else LW)))
figs["OwnLists"] = "\n".join([
    fade(e0, pill(60, 10, 240, 30, "pending: no height, no place", stroke=CORAL)),
    "".join(node_col(n) for n in mempool.NODES),
    "".join(lists7),
    fade(e3, txt(180, 244, "none had heard of the others", 14, MUT)),
    fade(e5, "".join(rect(NX[n] - 48, 90, 96, 36, "none", 8, LIME, 3) for n in NX)),
    caption("three nodes, three orders", e5 + 0.5, y=280),
])

f0, f1 = T(8, "node two proposes", 0.6), T(8, "Bob first", 3.5)
f2, f3, f4 = T(8, "The block reaches", 6.0), T(8, "takes the block's", 10.0), T(8, "stamps the same", 11.5)
f5 = T(8, "System Design", 13.0)
ROWH = 36
lists8 = []
for n in mempool.NODES:
    for i, who in enumerate(BLOCK):
        old = LISTS[n].index(who)
        t = f1 if n == "N2" else f3 + 0.3
        card = pay(NX[n], 94 + i * ROWH, who, LIME if n == "N2" else LW)
        lists8.append(g("move", t, card, f";--dy:{(old - i) * ROWH}px") if old != i else card)
blockrow = "".join(
    pop(f1 + 0.5 * i, rect(30 + i * 104, 244, 92, 40, P, 6, LIME) + txt(76 + i * 104, 260, who, 14, LW, weight=600)
        + txt(76 + i * 104, 277, f"{chain.EVENTS[0][0][0] + 1}, {i}", 13, LIME, code=True))
    for i, who in enumerate(BLOCK))
assert chain.EVENTS[0][0][0] + 1 == mempool.HEIGHT
figs["BlockPicks"] = "\n".join([
    "".join(node_col(n) for n in mempool.NODES),
    pop(f0, rect(NX["N2"] - 56, 58, 112, 168, "none", 12, LIME, 3) + pill(NX["N2"] - 56, 14, 112, 30, "proposer", stroke=LIME)),
    "".join(lists8),
    fade(f1, txt(30, 238, f"block {mempool.HEIGHT}", 13, LIME, anchor="start", weight=600)),
    blockrow,
    drawn(f"M{NX['N2'] - 56} 40 Q110 18 {NX['N1']} 56", f2, LIME, 2.5), drawn(f"M{NX['N2'] + 56} 40 Q250 18 {NX['N3']} 56", f2, LIME, 2.5),
    fade(f2 + 0.5, head(90, 30, NX["N1"], 58, LIME) + head(270, 30, NX["N3"], 58, LIME)),
    fade(f4, "".join(txt(NX[n], 215, "same order ✓", 13, LIME, weight=600) for n in NX)),
])

# 9 A reorg moves the position.
h0, h1 = T(9, "can be replaced", 1.0), T(9, "Another block", 4.0)
h2, h3 = T(9, "moves from place one", 7.0), T(9, "trust a position", 9.0)


def blockcol(x, title, events, color, dash=False, hot=None):
    txs = []
    for k, who in events:
        if k[0] == mempool.HEIGHT and who not in [w for w, _ in txs]:
            txs.append((who, k[1]))
    s = rect(x, 40, 160, 138, P, 10, color, 2, dash) + txt(x + 80, 62, title, 14, color, weight=600)
    for i, (who, place) in enumerate(txs):
        y = 72 + i * 34
        stroke = hot if who == BLOCK[1] else MID
        s += (rect(x + 10, y, 140, 28, G, 6, stroke) + txt(x + 22, y + 19, f"{mempool.HEIGHT}, {place}", 14, color, anchor="start", code=True)
              + txt(x + 138, y + 19, who, 14, LW, anchor="end", weight=600))
    return s


assert BLOCK[1] == "Alice"
WAS = dict((who, k[:2]) for k, who in chain.EVENTS)["Alice"]
NOW = dict((who, k[:2]) for k, who in chain.AFTER)["Alice"]
assert WAS != NOW and WAS[0] == NOW[0] == mempool.HEIGHT
figs["PlaceMoves"] = "\n".join([
    out(h0 + 0.6, blockcol(12, f"block {mempool.HEIGHT}", chain.EVENTS, LW, hot=LIME)),
    fade(h0 + 0.85, blockcol(12, f"old block {mempool.HEIGHT}", chain.EVENTS, CORAL, True, hot=CORAL)),
    up(h1, blockcol(188, f"new block {mempool.HEIGHT}", chain.AFTER, LIME, hot=LIME)),
    fade(h0, txt(180, 24, "reorg: a block is swapped", 14, CORAL, weight=600)),
    up(h2, txt(70, 206, "Alice was at", 13) + pill(24, 214, 92, 30, "%d, %d" % WAS, stroke=CORAL, code=True)),
    drawn("M128 229 H214", h2 + 0.5, LW, 2.5), fade(h2 + 1.0, head(128, 229, 224, 229, LW)),
    pop(h2 + 1.1, txt(290, 206, "now at", 13) + pill(244, 214, 92, 30, "%d, %d" % NOW, stroke=LIME, code=True)),
    caption("wait for final, then trust it", h3, y=280),
])

# 10 Lamport clocks on the withdrawal.
i0, i1, i2 = T(10, "Each server keeps", 3.0), T(10, "A message carries", 7.0), T(10, "takes the request", 10.0)
i3, i4 = T(10, "approves at two", 12.0), T(10, "messages at three", 13.5)
i5, i6 = T(10, "jumps from zero", 15.0), T(10, "sends at five", 17.0)
x1, y1, x2, y2 = ends(PAY, "tell", "hear")
empty = "".join(dot(PAY, n, "" if n == "report" else None, stroke=MID) for n in PAY)


def num(name, t, color=LIME):
    return pop(t, dot(PAY, name, "", stroke=color, inside=L[name]))


figs["PassNumber"] = "\n".join([
    lanes(),
    line(x1, y1, x2, y2, MID, 2), head(x1, y1, x2, y2, MID),
    empty,
    fade(i0, txt(30, ROW["S2"] + 40, "one number per server", 13, LIME, anchor="start", weight=600)),
    drawn(f"M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}", i1, LW, 2.5), fade(i1 + 0.5, head(x1, y1, x2, y2, LW, 11)),
    during(i1 + 0.2, i1 + 1.8, g("move", i1 + 0.2, f'<circle cx="{x2:.0f}" cy="{y2:.0f}" r="7" fill="{LIME}"/>', f";--dx:{x1 - x2:.0f}px;--dy:{y1 - y2:.0f}px")),
    num("request", i2 + 0.3), num("approve", i3 + 0.3), num("tell", i4 + 0.3),
    drawn(f"M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}", i4 + 0.6, LIME, 3.5), fade(i4 + 1.1, head(x1, y1, x2, y2, LIME, 11)),
    fade(i4 + 0.6, g("move", i4 + 0.6, pill(x2 - 8, (y1 + y2) / 2 - 22, 30, 24, L["tell"], stroke=LIME), f";--dx:{x1 - x2:.0f}px;--dy:{y1 - y2:.0f}px")),
    during(i5, i5 + 1.3, pill(150, ROW["S2"] - 14, 40, 28, 0, stroke=CORAL, fs=15)),
    num("hear", i5 + 1.0), num("send", i6 + 0.3),
    pop(i5 + 0.3, txt(180, 244, "max(own, message) + 1", 14, LW, code=True)),
    caption("cause: smaller number, always", i6 + 1.0, y=276),
])

# 11 The trap: a smaller number with no cause.
j0, j1, j2 = T(11, "writes a report", 0.6), T(11, "The send is five", 3.0), T(11, "no message links", 5.0)
j3, j4, j5 = T(11, "Numbers alone", 8.0), T(11, "Break ties", 10.0), T(11, "order is a choice", 13.0)
LINE = story.LINE
chips = ""
for i, n in enumerate(LINE):
    x = 8 + i * 58
    bad = n == "report"
    chips += up(j4 + 0.18 * i, rect(x, 238, 54, 28, P, 6, CORAL if bad else LIME)
                + txt(x + 27, 257, n, 12, LW, weight=600))
figs["SmallerNumber"] = "\n".join([
    lanes(),
    edge(PAY, "tell", "hear", MID, 2),
    "".join(dot(PAY, n, "" if n == "report" else None, stroke=MID, inside=L[n]) for n in PAY),
    txt(PAY["report"][0], ROW["S3"] + 31, "report", 13),
    pop(j0, ring(PAY, "report", CORAL)), pop(j1, ring(PAY, "send", CORAL)),
    pop(j2, pill(128, 166, 214, 28, f"{L['report']} < {L['send']}, but no path", stroke=CORAL, fs=14)),
    fade(j4, txt(180, 231, "one line, ties by server name", 13, MUT)),
    chips,
    fade(j5, txt(180, 288, "a choice, not a fact", 14, CORAL, weight=600)),
])

# 12 One counter per server.
k0, k1, k2 = T(12, "marked pending", 1.0), T(12, "list of counters", 4.0), T(12, "raises only its own", 8.0)
k3, k4 = T(12, "Server one created", 10.0), T(12, "Amazons Dynamo", 13.0)
assert START[1] == dict(S1=1)
big = lambda x, y, srv, n, color: (rect(x, y, 96, 92, P, 12, color) + txt(x + 48, y + 28, srv, 15, MUT, weight=600)
                                   + txt(x + 48, y + 72, n, 34, color, code=True, weight=600))
figs["OwnCounter"] = "\n".join([
    up(0.2, pill(60, 16, 240, 40, "Alice's withdrawal: pending", stroke=LW, fs=15)),
    up(k1, big(76, 90, "server 1", "", MID) + big(188, 90, "server 2", "", MID)),
    fade(k1, txt(180, 78, "the vector clock", 13, LIME, weight=600)),
    pop(k2, rect(72, 86, 104, 100, "none", 14, LIME, 3)),
    during(k1 + 0.4, k3 + 0.6, txt(124, 162, "0", 34, MUT, code=True, weight=600)),
    pop(k3 + 0.8, txt(124, 162, START[1]["S1"], 34, LIME, code=True, weight=600)),
    fade(k1 + 0.4, txt(236, 162, "0", 34, MUT, code=True, weight=600)),
    fade(k3 + 0.8, txt(180, 214, "written (server 1, %d)" % START[1]["S1"], 14, LW, code=True)),
    up(k4, pill(72, 238, 216, 32, "the Dynamo paper does this", stroke=MID)),
])

# 13 Two edits from one version.
l0, l1 = T(13, "Alice taps cancel", 0.4), T(13, "goes up to two", 3.0)
l2, l3, l4 = T(13, "Meanwhile the risk", 5.0), T(13, "marks it approved", 8.0), T(13, "adds server two", 11.0)
figs["TwoEdits"] = "\n".join([
    record(180, 10, START[0], START[1]),
    drawn("M140 90 C110 108 90 112 90 132", l0, LW, 2.5), fade(l0 + 0.5, head(100, 112, 90, 134, LW)),
    up(l0, rect(26, 138, 128, 76, P, 10, CORAL) + txt(90, 159, CANCEL[0], 15, CORAL, weight=600)),
    during(l0 + 0.2, l1 + 0.2, vec(90, 167, START[1], MID)),
    fade(l1 + 0.4, vec(90, 167, CANCEL[1], MID, hi=("S1",))),
    drawn("M220 90 C250 108 270 112 270 132", l2, LW, 2.5), fade(l2 + 0.5, head(260, 112, 270, 134, LW)),
    up(l2 + 0.3, rect(206, 138, 128, 76, P, 10, LIME) ),
    during(l2 + 0.5, l3, txt(270, 159, "reads pending", 14, MUT, weight=600)),
    fade(l3 + 0.25, txt(270, 159, APPROVE[0], 15, LIME, weight=600)),
    during(l2 + 0.5, l4 + 0.4, vec(270, 167, START[1], MID)),
    fade(l4 + 0.6, vec(270, 167, APPROVE[1], MID, hi=("S2",))),
    fade(l0, txt(90, 234, "server 1 writes", 13, MUT)), fade(l2, txt(270, 234, "server 2 writes", 13, MUT)),
    caption("both started from (%d, %d)" % (START[1]["S1"], START[1].get("S2", 0)), l4 + 1.2, y=272),
])

# 14 Compare counter by counter.
m0, m1 = T(14, "older if none", 0.6), T(14, "Pending against", 4.0)
m2, m3 = T(14, "Now cancelled against", 7.0), T(14, "ahead on server one", 9.0)
m4, m5 = T(14, "ahead on server two", 11.0), T(14, "Neither came first", 13.0)


def cmp_block(y, left, right, t):
    return up(t, record(84, y, left[0], left[1], LW) + record(276, y, right[0], right[1], LW)
              + txt(180, y + 46, "vs", 15, MUT, weight=600))


def marks(y, i, ok_left, t):
    """Mark under counter i (0 = server 1) of both records."""
    x = -44 + i * 46 + 21
    return pop(t, rect(84 + x - 21, y + 29, 42, 40, "none", 6, LIME if ok_left else CORAL, 3)
               + rect(276 + x - 21, y + 29, 42, 40, "none", 6, LIME if ok_left else CORAL, 3))


le = lambda a, b, s: a.get(s, 0) <= b.get(s, 0)
assert le(START[1], CANCEL[1], "S1") and le(START[1], CANCEL[1], "S2")
assert not le(CANCEL[1], APPROVE[1], "S1") and not le(APPROVE[1], CANCEL[1], "S2")
figs["CompareBoxes"] = "\n".join([
    fade(0.2, txt(180, 18, "older: every counter is less or equal", 13, LIME, weight=600)),
    cmp_block(30, START, CANCEL, 0.4), marks(30, 0, True, m1 + 0.8), marks(30, 1, True, m1 + 1.2),
    pop(m1 + 1.8, txt(180, 124, "pending is older ✓", 14, LIME, weight=600)),
    cmp_block(140, CANCEL, APPROVE, m2), marks(140, 0, False, m3 + 0.2), marks(140, 1, False, m4 + 0.2),
    fade(m3 + 0.4, txt(84, 232, "%d > %d" % (CANCEL[1]["S1"], APPROVE[1]["S1"]), 14, CORAL, code=True, weight=600)),
    fade(m4 + 0.4, txt(276, 232, "%d > %d" % (APPROVE[1]["S2"], CANCEL[1].get("S2", 0)), 14, CORAL, code=True, weight=600)),
    pop(m5, pill(100, 252, 160, 34, "conflict", fill=CORAL, stroke=CORAL, ink=INK, fs=16)),
])

# 15 One number loses, two counters keep both.
n0, n1 = T(15, "just one number", 0.8), T(15, "Both edits say two", 3.0)
n2, n3 = T(15, "tie break", 5.0), T(15, "cancel vanishes", 7.0)
n4, n5 = T(15, "money goes out", 9.0), T(15, "With vector clocks", 11.0)
n6 = T(15, "hands both", 13.5)
assert status.SINGLE_KEEPS == "approved" and status.CONFLICT == ["cancelled", "approved"]
figs["OneNumber"] = "\n".join([
    fade(0.2, txt(14, 20, "one number", 14, CORAL, anchor="start", weight=600)),
    up(0.3, pill(14, 30, 156, 34, "cancelled", stroke=CORAL, fs=14)),
    up(0.5, pill(190, 30, 156, 34, "approved", stroke=LIME, fs=14)),
    pop(n1, pill(132, 34, 30, 26, status.TWO, stroke=LW, code=True)), pop(n1 + 0.2, pill(308, 34, 30, 26, status.TWO, stroke=LW, code=True)),
    fade(n2, txt(180, 86, "tie: server 2 wins by name", 13, MUT)),
    fade(n3, line(22, 47, 124, 47, CORAL, 3)),
    pop(n3 + 0.2, txt(92, 110, "gone, no error", 13, CORAL, weight=600)),
    pop(n4, pill(190, 96, 156, 30, "money sent", fill=CORAL, stroke=CORAL, ink=INK)),
    fade(n5, line(14, 142, 346, 142, MID) + txt(14, 166, "vector clocks", 14, LIME, anchor="start", weight=600)),
    up(n5 + 0.2, record(92, 176, CANCEL[0], CANCEL[1], CORAL)),
    up(n5 + 0.5, record(268, 176, APPROVE[0], APPROVE[1], LIME)),
    pop(n6, txt(180, 220, "both", 14, LW, weight=600) + txt(180, 238, "kept", 14, LW, weight=600)),
    caption("the application decides", n6 + 0.8, y=280),
])

# 16 Merge, and the costs.
o0, o1 = T(16, "only spots", 0.6), T(16, "Here we let", 3.0)
o2, o3 = T(16, "shopping cart", 7.0), T(16, "list grows", 11.0)
o4 = T(16, "trims old entries", 13.0)
assert MERGED[1] == dict(S1=3, S2=1)
grow = ""
for i in range(6):
    x = 20 + i * 54
    chip = rect(x, 244, 48, 28, P, 6, MID) + txt(x + 24, 263, f"S{i + 1}", 13, LW, weight=600)
    grow += pop(o3 + 0.25 * i, out(o4 + 0.4, chip) if i == 0 else chip)
figs["YouMerge"] = "\n".join([
    fade(0.2, record(92, 10, CANCEL[0], CANCEL[1], CORAL, w=112) + record(268, 10, APPROVE[0], APPROVE[1], LIME, w=112)),
    pop(o0 + 0.5, txt(180, 54, "conflict", 13, CORAL, weight=600)),
    drawn("M92 90 C92 104 150 100 160 112", o1, LW, 2.5), drawn("M268 90 C268 104 210 100 200 112", o1, LW, 2.5),
    up(o1 + 0.5, record(180, 116, MERGED[0], MERGED[1], CORAL)),
    fade(o1 + 0.9, txt(52, 148, "our rule:", 13, MUT) + txt(52, 167, "cancel wins", 13, LIME, weight=600)),
    up(o2, pill(12, 204, 336, 28, "Dynamo cart: a deleted item can return", stroke=CORAL)),
    grow,
    fade(o4 + 0.6, txt(180, 291, "trimmed: order can blur", 13, CORAL, weight=600)),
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
