"""Generate the bc-forks short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-forks/figures.py src/components/shorts/figures/bc-forks
Every hash, count and rate comes from sims/*.out, which scripts/lang/check.py compares with real runs;
the network map and its arrival times come from sims/flood.py. Animation timings come from the narration's
word timings in public/shorts/bc-forks/audio/manifest.json; without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-forks"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import flood  # noqa: E402  (the toy network and its arrival times)

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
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


# ---------- checked numbers ----------
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


STORY, RATE, DEPTH = read("story.out"), read("rate.out"), read("depth.out")
HASH = {n: find(STORY, rf"{n} height \d hash (\w+)")[0][0] for n in ("start", "A", "B", "A2")}
TXA = [t for t, in find(STORY, r"block A tx (.+)")]
TXB = [t for t, in find(STORY, r"block B tx (.+)")]
BACK = find(STORY, r"back in mempool (.+)")[0][0]
DROPPED = find(STORY, r"double spend dropped (.+)")[0][0]
COUNTS = find(STORY, r"confirmations (.+)")[0][0].split()
SELF_SPEND = find(STORY, r"double spend winner (.+)")[0][0]
SPENT = DROPPED.split()[-1]                      # the coins Mallory spends twice
PAID = TXA[0].split()[-1]                        # what Alice pays Bob
assert TXA == ["Alice pays Bob 2", "Carol pays Alice 1"] and TXB == TXA + ["Bob pays Carol 3"] and BACK == TXB[2]
assert DROPPED == "Mallory pays Bob 5" and COUNTS == [str(i) for i in range(1, 7)]
TOY = {int(i): float(p) for i, p in find(RATE, r"toy interval (\d+) delay [\d.]+ blocks \d+ stale \d+ percent ([\d.]+)")}
DELAY = float(find(RATE, r"mean delay ([\d.]+) median [\d.]+")[0][0])
ONE_IN = int(find(RATE, r"measured forks \d+ blocks \d+ one in (\d+)")[0][0])
assert sorted(TOY) == [15, 60, 600] and [round(TOY[i]) for i in (600, 60, 15)] == [2, 16, 41] and ONE_IN == 59
DN = {int(d): int(n) for d, n in find(DEPTH, r"depth (\d+) count (\d+)")}
TOY_BLOCKS = int(find(DEPTH, r"blocks (\d+) stale \d+ branches \d+")[0][0])
assert sorted(DN) == [1, 2] and DN[1] // 1000 == 18 and DN[2] == 74 and TOY_BLOCKS == 1_000_000


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + g("fade", t + 0.25, new)


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def stroke(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, line=None, sw=2):
    s = f' stroke="{line}" stroke-width="{sw}"' if line else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return stroke(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return stroke(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


# The two sides of a tie keep their colour and letter on every card.
SIDE = dict(A=(LIME, G), B=(CORAL, INK), old=(LW, G))


def block(x, y, w, h, side, name, sub=None, fs=14):
    fill, ink = SIDE[side]
    out = rect(x, y, w, h, fill, 10) + txt(x + w / 2, y + h / 2 + (-4 if sub else 5), name, fs, ink, weight=600)
    if sub:
        out += txt(x + w / 2, y + h / 2 + 15, sub, 13, ink, code=True)
    return out


def txblock(x, y, w, side, name, txs):
    fill, ink = SIDE[side]
    h = 30 + 17 * len(txs)
    return (rect(x, y, w, h, fill, 10) + txt(x + w / 2, y + 19, name, 14, ink, weight=600)
            + "".join(txt(x + w / 2, y + 38 + 17 * i, t, 12, ink) for i, t in enumerate(txs)))


def stale_block(x, y, w, h, name, sub=None):
    out = rect(x, y, w, h, P, 10, CORAL, 2, True) + txt(x + w / 2, y + h / 2 + (-4 if sub else 5), name, 14, CORAL, weight=600)
    if sub:
        out += txt(x + w / 2, y + h / 2 + 15, sub, 13, CORAL, code=True)
    return out


figs = {}


def both(*parts):
    return "\n".join(parts)


# ---------- 1 cover ----------
figs["Cover"] = both(
    g("fade", 0.1, txt(180, 34, "one parent, two blocks", 16, LW, weight=600)),
    g("fade", 0.2, stroke("M98 150 L150 92", LIME, 4) + stroke("M98 150 L150 208", CORAL, 4)),
    g("up", 0.2, block(12, 118, 86, 64, "old", "block 5", HASH["start"])),
    g("pop", 0.7, block(150, 60, 92, 64, "A", "block A", HASH["A"])),
    g("pop", 0.9, block(150, 176, 92, 64, "B", "block B", HASH["B"])),
    g("fade", 1.3, stroke("M242 92 H270", LIME, 3, True) + stroke("M242 208 H270", CORAL, 3, True)),
    g("pop", 1.5, rect(270, 66, 78, 52, P, 10, LIME, 2, True) + txt(309, 101, "?", 26, LIME, weight=600)),
    g("pop", 1.6, rect(270, 182, 78, 52, P, 10, CORAL, 2, True) + txt(309, 217, "?", 26, CORAL, weight=600)),
    cap("Which one survives?", 2.0, y=276),
)

# ---------- 2 the hook ----------
t_al, t_race, t_win, t_valid, t_same = (T(2, "Alice sends", 0.5), T(2, "Miners race", 2.6), T(2, "two of them", 5.2),
                                        T(2, "Both blocks", 7.0), T(2, "both follow", 8.8))


def miner(y, name, color):
    return rect(196, y, 156, 44, P, 10, color, 2) + txt(214, y + 27, name, 13, LW, "start", weight=600)


def guessing(y):
    return "".join(g("pop", t_race + 0.5 + 0.35 * i, circle(294 + 16 * i, y + 22, 4.5, MUT)) for i in range(3))


figs["TwoWinners"] = both(
    g("up", t_al, rect(8, 8, 344, 36, P, 9, MID)),
    during(t_al, t_win + 0.9, txt(20, 31, "waiting:", 13, MUT, "start") + txt(84, 31, TXB[0], 13, LW, "start", weight=600)),
    g("fade", t_win + 1.2, txt(180, 31, TXB[0] + " is now in both blocks", 13, LW, weight=600)),
    g("fade", 0.2, block(10, 126, 84, 66, "old", "block 5", HASH["start"])),
    during(t_race, t_win, miner(78, "miner one", MID) + guessing(78)),
    during(t_race + 0.2, t_win + 0.45, miner(200, "miner two", MID) + guessing(200)),
    drawn("M94 148 L180 106", t_win, LIME, 3.5),
    g("pop", t_win + 0.25, txblock(180, 58, 172, "A", "block A", TXA)),
    drawn("M94 170 L180 208", t_win + 0.55, CORAL, 3.5),
    g("pop", t_win + 0.8, txblock(180, 168, 172, "B", "block B", TXB)),
    g("pop", t_valid + 0.2, pill(112, 56, 60, 26, "valid", P, LIME, LIME, 13)),
    g("pop", t_valid + 0.45, pill(112, 236, 60, 26, "valid", P, LIME, LIME, 13)),
    g("fade", t_same, rect(6, 122, 92, 74, "none", 12, LW, 2.5, True)),
    cap("both valid, same parent", t_same + 0.3, y=284),
)

# ---------- the toy map (cards 4 and 5) ----------
POS = flood.POS
T_FROM = dict(A=flood.FROM_A, B=flood.FROM_B)


def links():
    return "".join(stroke(f"M{POS[a][0]} {POS[a][1]} L{POS[b][0]} {POS[b][1]}", MID, 3) for a, b in flood.LINKS)


def idle(n):
    return circle(*POS[n], 11, P, MUT)


def node(n, side):
    x, y = POS[n]
    fill, ink = SIDE[side]
    return circle(x, y, 12.5, fill) + txt(x, y + 4.5, side, 13, ink, weight=600)


def sender(n, side):
    """The neighbour that passed the block of this side on to node n."""
    for a, b in flood.LINKS:
        if n in (a, b):
            m = b if a == n else a
            if abs(T_FROM[side][m] + math.dist(POS[m], POS[n]) / 100 - T_FROM[side][n]) < 1e-9:
                return m
    raise SystemExit(f"no sender for {n}")


def message(n, side, arrive):
    """A dot that runs from the sender to node n and arrives at `arrive`."""
    m = sender(n, side)
    x, y = POS[n]
    dot = circle(x, y, 5.5, SIDE[side][0])
    return g("out", arrive, move(arrive - 0.75, arrive - 0.45, POS[m][0] - x, POS[m][1] - y, dot))


def mname(n, s, d, color):
    x, y = POS[n]
    return g("fade", d, txt(x, y + 29, s, 13, color, weight=600))


t_send, t_takes, t_13, t_until, t_finds = (T(4, "sends a new", 0.6), T(4, "That takes", 3.4), T(4, "thirteen seconds", 5.2),
                                           T(4, "Until the news", 7.0), T(4, "finds a block", 10.0))
A_NODES = [n for n in range(len(POS)) if flood.FIRST[n] == "A"]
B_NODES = [n for n in range(len(POS)) if flood.FIRST[n] == "B"]
span = max(flood.FROM_A[n] for n in A_NODES)
scale_a = max(t_until - t_send - 0.6, 2.0) / span
at_a = {n: t_send + 0.4 + flood.FROM_A[n] * scale_a for n in A_NODES}
at_b = {n: t_finds + (flood.FROM_B[n] - flood.B_FOUND) * 0.8 for n in B_NODES}
parts = [links()] + [idle(n) for n in range(len(POS))]
for n in A_NODES:
    if n != flood.MINER_A:
        parts.append(message(n, "A", at_a[n]))
    parts.append(g("pop", at_a[n], node(n, "A")))
# Miner B has not heard anything yet and keeps guessing on the old block.
bx, by = POS[flood.MINER_B]
parts.append(during(t_until, t_finds, circle(bx, by, 17, "none", LW, 2.5) + txt(bx - 12, by + 42, "still guessing", 13, LW, weight=600)))
for n in B_NODES:
    if n != flood.MINER_B:
        parts.append(message(n, "B", at_b[n]))
    parts.append(g("pop", at_b[n], node(n, "B")))
parts += [mname(flood.MINER_A, "miner A", t_send, LIME), mname(flood.MINER_B, "miner B", t_until, CORAL),
          g("fade", t_13, txt(180, 18, f"2013 study: {DELAY} s on average", 13, LW, weight=600)),
          cap("news is not instant", t_finds + 1.0, y=290)]
figs["NewsHops"] = both(*parts)

t_first, t_keep, t_seven, t_five, t_two, t_fork = (T(5, "Each node", 0.5), T(5, "It keeps", 2.4), T(5, "seven nodes", 4.6),
                                                   T(5, "and five", 6.6), T(5, "two versions", 8.6), T(5, "That is", 10.0))
scale_w = max(t_keep - t_first, 1.4) / max(flood.WHEN)
parts = [links()] + [idle(n) for n in range(len(POS))]
for n in range(len(POS)):
    side = flood.FIRST[n]
    parts.append(g("pop", t_first + 0.2 + flood.WHEN[n] * scale_w, node(n, side)))
for i, n in enumerate(range(len(POS))):
    other = "B" if flood.FIRST[n] == "A" else "A"
    x, y = POS[n]
    parts.append(g("pop", t_keep + 0.2 + 0.05 * i, circle(x + 14, y - 12, 5.5, P, SIDE[other][0], 2)))
parts += [g("fade", t_seven, txt(70, 20, f"A first: {len(A_NODES)} nodes", 14, LIME, weight=600)),
          g("fade", t_five, txt(292, 20, f"B first: {len(B_NODES)} nodes", 14, CORAL, weight=600)),
          drawn("M196 12 L198 270", t_two, LW, 2.5),
          cap("small ring: the other block, kept", t_keep + 0.3, y=290, color=MUT, fs=13)]
figs["NetworkSplits"] = both(*parts)

# ---------- 6 one height, two blocks ----------
t_six, t_page, t_hash, t_store = (T(6, "height six", 0.8), T(6, "page number", 2.8), T(6, "block hashes", 5.6),
                                  T(6, "remember the", 9.0))


def page(x, y, color, letter):
    return (rect(x, y, 34, 44, "#fff", 4) + stroke(f"M{x + 7} {y + 10} H{x + 27} M{x + 7} {y + 18} H{x + 27} M{x + 7} {y + 26} H{x + 20}", color, 3)
            + txt(x + 17, y + 40, "p. 6", 12, G, weight=600))


figs["SameHeight"] = both(
    g("fade", 0.1, stroke("M80 112 L132 62", LIME, 3.5) + stroke("M80 112 L132 162", CORAL, 3.5)),
    g("fade", 0.1, block(6, 82, 76, 60, "old", "block 5")),
    g("fade", 0.2, block(132, 30, 104, 66, "A", "block A")),
    g("fade", 0.3, block(132, 130, 104, 66, "B", "block B")),
    g("pop", t_six, txt(184, 86, "height 6", 13, G, weight=600)),
    g("pop", t_six + 0.3, txt(184, 186, "height 6", 13, INK, weight=600)),
    g("up", t_page, page(266, 40, LIME, "A")),
    g("up", t_page + 0.4, page(312, 40, CORAL, "B")),
    g("fade", t_page + 0.8, txt(306, 104, "which one?", 13, LW, weight=600)),
    g("pop", t_hash, pill(250, 120, 100, 30, "hash " + HASH["A"], P, LIME, LIME, 13, True)),
    g("pop", t_hash + 0.4, pill(250, 160, 100, 30, "hash " + HASH["B"], P, CORAL, CORAL, 13, True)),
    g("fade", t_store - 0.8, rect(8, 212, 344, 52, P, 10, MID)),
    g("fade", t_store - 0.5, txt(20, 233, "paid in height 6", 13, MUT, "start")),
    g("pop", t_store - 0.2, cross(334, 228, 6)),
    g("fade", t_store, txt(20, 254, "paid in block " + HASH["A"], 13, LW, "start", weight=600)),
    g("pop", t_store + 0.35, tick(334, 250)),
    cap("store the hash, not just the number", t_store + 0.6, y=288, fs=14),
)

# ---------- 7 the next block breaks the tie ----------
t_keepb, t_wins, t_more, t_reach, t_see, t_most = (T(7, "Miners on", 0.5), T(7, "wins the", 3.6), T(7, "more work", 5.4),
                                                   T(7, "When that", 6.6), T(7, "see a", 8.6), T(7, "most work", 11.0))


def slot(x, y, color):
    return rect(x, y, 84, 52, P, 10, color, 2, True) + "".join(g("pop", t_keepb + 0.3 + 0.35 * i, circle(x + 26 + 16 * i, y + 26, 4.5, color)) for i in range(3))


def bar(x, y, n, color, d):
    return "".join(g("pop", d + 0.3 * i, rect(x + 26 * i, y, 22, 16, color, 4)) for i in range(n))


figs["NextBlock"] = both(
    g("fade", 0.1, stroke("M66 82 L96 44", LIME, 3.5) + stroke("M66 82 L96 128", CORAL, 3.5)),
    g("fade", 0.1, block(6, 56, 60, 52, "old", "5")),
    g("fade", 0.2, block(96, 18, 84, 52, "A", "block A")),
    g("fade", 0.3, block(96, 102, 84, 52, "B", "block B")),
    during(t_keepb, t_wins, g("fade", t_keepb, stroke("M180 44 H206", LIME, 3, True)) + slot(206, 18, LIME)),
    g("fade", t_keepb, stroke("M180 128 H206", CORAL, 3, True) + slot(206, 102, CORAL)),
    drawn("M180 44 H206", t_wins, LIME, 4),
    g("pop", t_wins + 0.2, block(206, 18, 84, 52, "A", "block 7")),
    g("fade", t_more, txt(303, 24, "work", 13, MUT, "start")),
    bar(303, 34, 2, LIME, t_more),
    g("fade", t_more + 0.4, txt(303, 118, "work", 13, MUT, "start")),
    bar(303, 128, 1, CORAL, t_more + 0.6),
    g("fade", 0.4, txt(180, 178, "nodes on side B", 13, MUT)),
    "".join(g("fade", 0.4, circle(120 + 60 * i, 208, 17, CORAL) + txt(120 + 60 * i, 213, "B", 14, INK, weight=600)) for i in range(3)),
    "".join(g("out", t_reach + 1.2 + 0.25 * i, move(t_reach, t_reach + 0.4 + 0.25 * i, 128 - 60 * i, -126, circle(120 + 60 * i, 208, 8, LIME, LW))) for i in range(3)),
    "".join(g("pop", t_see + 0.35 * i, circle(120 + 60 * i, 208, 17, LIME) + txt(120 + 60 * i, 213, "A", 14, G, weight=600)) for i in range(3)),
    g("fade", t_see + 1.2, txt(180, 248, "they switch", 14, LW, weight=600)),
    cap("most work wins, not first", t_most, y=284),
)

# ---------- 8 the reorg ----------
t_off, t_adda, t_top, t_reorg, t_stale, t_gone = (T(8, "takes block", 1.0), T(8, "adds block", 3.6), T(8, "then the new", 5.0),
                                                  T(8, "called a reorg", 6.6), T(8, "now stale", 8.6), T(8, "no longer", 10.4))


def logline(i, d, s, color):
    return g("up", d, txt(200, 178 + 26 * i, s, 14, color, "start", weight=600))


figs["RewindReplay"] = both(
    g("fade", 0.1, txt(10, 24, "one node's chain", 13, MUT, "start")),
    g("fade", 0.1, block(10, 40, 92, 66, "old", "block 5", HASH["start"])),
    g("fade", 0.1, stroke("M102 73 H134", LW, 3.5)),
    rect(134, 40, 92, 66, P, 10, MID, 2, True),
    # block B starts in the chain, then drops out to the side
    g("move", t_off, g("out", t_off + 0.1, block(34, 160, 92, 66, "B", "block B", HASH["B"])) + g("fade", t_off + 0.1, stale_block(34, 160, 92, 66, "block B", HASH["B"])), ";--dx:100px;--dy:-120px"),
    move(t_adda, t_adda + 0.1, 0, 90, block(134, 40, 92, 66, "A", "block A", HASH["A"])),
    move(t_top, t_top + 0.1, 0, 90, block(258, 40, 92, 66, "A", "block 7", HASH["A2"])),
    drawn("M226 73 H258", t_top + 0.5, LIME, 3.5),
    logline(0, t_off + 0.3, "1. remove B", CORAL),
    logline(1, t_adda + 0.3, "2. add A", LIME),
    logline(2, t_top + 0.3, "3. add block 7", LIME),
    g("pop", t_reorg, pill(128, 122, 104, 32, "reorg", LW, None, G, 17)),
    g("pop", t_stale, txt(80, 248, "stale", 16, CORAL, weight=600)),
    cap("valid, but not in the chain", t_gone, y=284),
)

# ---------- 9 back to the pool ----------
t_back, t_pool, t_two, t_only = (T(9, "The node puts", 2.6), T(9, "where payments", 5.2), T(9, "Two of", 7.4), T(9, "Only Bobs", 10.0))


def chip(x, y, s, fill=LW, ink=G, line=None):
    return rect(x, y, 150, 26, fill, 7, line) + txt(x + 75, y + 17.5, s, 12, ink, weight=600)


DEST = [(18, 196), (192, 196), (105, 232)]
parts = [g("fade", 0.1, rect(8, 8, 166, 136, P, 10, CORAL, 2, True) + txt(91, 29, "block B, stale", 14, CORAL, weight=600)),
         g("fade", 0.2, rect(186, 8, 166, 136, P, 10, LIME, 2) + txt(269, 29, "block A", 14, LIME, weight=600)),
         "".join(g("fade", 0.3, chip(194, 40 + 32 * i, t)) for i, t in enumerate(TXA)),
         g("fade", t_back - 0.3, rect(8, 164, 344, 104, P, 10, MID) + txt(20, 184, "mempool", 13, MUT, "start", weight=600))]
for i, t in enumerate(TXB):
    x, y = DEST[i]
    moved = g("move", t_back + 0.4 + 0.35 * i, chip(x, y, t), f";--dx:{16 - x:g}px;--dy:{40 + 32 * i - y:g}px")
    if i < 2:
        parts.append(g("out", t_two + 0.9 + 0.2 * i, moved))
        parts.append(g("fade", t_two + 1.2 + 0.2 * i, rect(x, y, 150, 26, "none", 7, MID, 2, True) + txt(x + 75, y + 17.5, "already in A", 12, MUT)))
    else:
        parts.append(moved)
for i in range(2):
    parts.append(g("pop", t_two + 0.2 + 0.25 * i, rect(192, 38 + 32 * i, 154, 30, "none", 8, LIME, 2.5) + tick(332, 53 + 32 * i, G, 3)))
parts += [g("pop", t_only, rect(101, 228, 158, 34, "none", 9, LIME, 3)),
          cap("only one payment waits again", t_only + 0.3, y=290)]
figs["BackToPool"] = both(*parts)

# ---------- 10 Mallory's payment vanishes ----------
t_mb, t_ma, t_awins, t_spent, t_thrown, t_saw, t_van = (T(10, "Mallory pays Bob", 0.6), T(10, "Block A holds", 2.8), T(10, "Block A wins", 6.6),
                                                        T(10, "now spends", 8.2), T(10, "thrown out", 10.2), T(10, "Bob saw", 11.6), T(10, "still vanished", 13.0))


def payblock(x, side, name, line1, line2):
    fill, ink = SIDE[side]
    return rect(x, 62, 168, 66, fill, 10) + txt(x + 84, 81, name, 14, ink, weight=600) + txt(x + 84, 101, line1, 13, ink) + txt(x + 84, 119, line2, 13, ink)


figs["MalloryVanish"] = both(
    g("fade", 0.2, circle(180, 26, 18, LW) + txt(180, 31, SPENT, 15, G, weight=600) + txt(208, 31, "Mallory's coins", 13, LW, "start")),
    drawn("M164 36 L104 62", t_mb, CORAL, 3),
    g("pop", t_mb + 0.2, payblock(8, "B", "block B", "Mallory pays", " ".join(DROPPED.split()[2:]))),
    drawn("M178 46 L262 62", t_ma, LIME, 3),
    g("pop", t_ma + 0.2, payblock(184, "A", "block A", "Mallory pays", " ".join(SELF_SPEND.split()[2:]))),
    g("up", t_awins, rect(226, 148, 84, 32, LIME, 8) + txt(268, 169, "block 7", 13, G, weight=600)),
    g("fade", t_awins, stroke("M268 128 V148", LIME, 3.5)),
    g("fade", t_awins + 0.6, stale_block(8, 62, 168, 66, "block B", "stale")),
    g("fade", t_spent, txt(154, 31, "already spent in A", 13, CORAL, "end", weight=600)),
    g("pop", t_spent + 0.3, cross(180, 26, 14, CORAL, 4)),
    move(t_thrown - 0.2, t_thrown, 0, -58, pill(12, 144, 160, 30, DROPPED, P, CORAL, CORAL, 12)),
    g("fade", t_thrown + 0.5, txt(92, 192, "thrown out", 13, CORAL, weight=600)),
    g("up", t_saw - 0.2, rect(58, 206, 244, 46, "#fff", 10) + txt(72, 234, "Bob's wallet", 13, G, "start", weight=600)),
    during(t_saw, t_van, txt(228, 234, "1 confirmation", 13, "#0f5a4d", weight=600)),
    g("pop", t_van + 0.2, pill(172, 216, 116, 26, "payment gone", CORAL, None, INK, 13)),
    cap("seen in a block is not forever", t_van + 0.5, y=284, color=CORAL),
)

# ---------- 11 deeper reorgs are rarer ----------
t_both, t_undo, t_toy, t_one, t_two2 = (T(11, "both sides", 0.6), T(11, "undo two", 3.4), T(11, "toy race", 5.6),
                                        T(11, "eighteen thousand", 7.4), T(11, "seventy four", 10.4))


def mini(x, y, side, s):
    fill, ink = SIDE[side]
    return rect(x, y, 66, 34, fill, 8) + txt(x + 33, y + 22, s, 13, ink, weight=600)


def mini_stale(x, y, s):
    return rect(x, y, 66, 34, P, 8, CORAL, 2, True) + txt(x + 33, y + 22, s, 13, CORAL, weight=600)


BW = 232
w1, w2 = BW, max(BW * DN[2] / DN[1], 2)
figs["DeeperRarer"] = both(
    g("fade", 0.1, stroke("M74 61 L100 33", LIME, 3) + stroke("M74 61 L100 89", CORAL, 3) + mini(8, 44, "old", "5")),
    g("fade", 0.2, mini(100, 16, "A", "A") + mini(100, 72, "B", "B")),
    g("fade", t_both, stroke("M166 33 H190", LIME, 3) + stroke("M166 89 H190", CORAL, 3)),
    g("pop", t_both + 0.2, mini(190, 16, "A", "7A")),
    g("pop", t_both + 0.2, mini(190, 72, "B", "7B")),
    g("fade", t_undo - 0.6, stroke("M256 33 H280", LIME, 3)),
    g("pop", t_undo - 0.4, mini(280, 16, "A", "8")),
    g("fade", t_undo, mini_stale(100, 72, "B") + mini_stale(190, 72, "7B")),
    g("pop", t_undo + 0.2, txt(178, 126, "undo two blocks", 14, CORAL, weight=600)),
    g("fade", t_toy, rect(8, 142, 344, 118, P, 10, MID) + txt(180, 162, f"toy race: {TOY_BLOCKS:,} blocks", 13, MUT)),
    g("fade", t_one, txt(20, 190, "1 block deep", 13, LW, "start", weight=600) + txt(340, 190, f"{DN[1]:,}", 14, LIME, "end", weight=600)),
    g("grow", t_one + 0.1, rect(20, 198, w1, 14, LIME, 4)),
    g("fade", t_two2, txt(20, 234, "2 blocks deep", 13, LW, "start", weight=600) + txt(340, 234, f"{DN[2]:,}", 14, CORAL, "end", weight=600)),
    g("grow", t_two2 + 0.1, rect(20, 242, w2, 14, CORAL, 1)),
    cap("each extra block: much rarer", t_two2 + 0.9, y=288),
)

# ---------- 12 confirmations ----------
t_first_c, t_adds, t_undo_c, t_waits, t_credit = (T(12, "is the first", 3.0), T(12, "block on top", 4.4), T(12, "To undo", 6.2),
                                                  T(12, "an exchange", 9.0), T(12, "credits a", 11.0))
CT = [t_first_c, t_adds + 0.3, t_adds + 0.9, t_adds + 1.5, t_undo_c + 1.6, t_waits]
assert all(a < b for a, b in zip(CT, CT[1:])), CT


def cblock(i):
    x = 8 + 58 * i
    out = rect(x, 118, 52, 52, LW if i == 0 else LIME, 9)
    if i == 0:
        out += circle(x + 26, 138, 10, G) + txt(x + 26, 143, PAID, 13, LW, weight=600) + txt(x + 26, 164, "Bob", 12, G, weight=600)
    else:
        out += txt(x + 26, 150, "+1", 15, G, weight=600)
    return out


parts = [g("fade", 0.2, txt(180, 34, "confirmations", 15, MUT, weight=600)),
         g("fade", 0.3, cblock(0))]
for i in range(1, 6):
    parts.append(g("pop", CT[i], stroke(f"M{8 + 58 * i - 7} 144 H{8 + 58 * i}", LW, 4) + cblock(i)))
for i in range(6):
    num = txt(180, 92, COUNTS[i], 46, LW, weight=600)
    parts.append(g("fade", CT[i], num) if i == 5 else during(CT[i], CT[i + 1] - 0.3, num))
parts += [g("fade", t_undo_c, rect(3, 110, 352, 68, "none", 12, CORAL, 2.5, True)),
          g("fade", t_undo_c + 0.3, txt(180, 200, "to undo it, replace all of these", 13, CORAL, weight=600)),
          g("up", t_credit, pill(78, 222, 204, 36, "exchange: credit now", P, LIME, LIME, 14)),
          cap("deeper is safer", t_credit + 0.5, y=286)]
figs["CountConfirms"] = both(*parts)

# ---------- 13 six is a habit ----------
t_say, t_arb, t_high, t_no, t_reward, t_stale2 = (T(13, "wait for six", 0.8), T(13, "somewhat arbitrary", 3.6), T(13, "at least six", 5.6),
                                                  T(13, "No rule", 8.0), T(13, "make miners", 10.0), T(13, "in case", 13.0))
figs["SixHabit"] = both(
    g("pop", t_say, rect(10, 12, 108, 74, LW, 14) + txt(64, 62, "6?", 40, G, weight=600)),
    g("up", t_arb, rect(130, 12, 222, 74, P, 12, MID) + txt(241, 40, "\u201csomewhat arbitrary\u201d", 15, LW, weight=600)
      + txt(241, 66, "Bitcoin developer guide", 13, MUT)),
    g("up", t_high, rect(10, 98, 342, 40, P, 10, LIME) + txt(181, 123, "high value: at least 6", 14, LIME, weight=600)),
    g("up", t_no, rect(10, 148, 342, 40, P, 10, CORAL) + txt(181, 173, "the protocol enforces no number", 14, CORAL, weight=600)),
    g("fade", t_reward, txt(20, 216, "new block reward: locked", 13, LW, "start", weight=600) + txt(340, 216, "100 blocks", 14, LIME, "end", weight=600)),
    g("fade", t_reward, rect(10, 226, 342, 18, P, 6, MID)),
    g("grow", t_reward + 0.3, rect(12, 228, 338, 14, LIME, 5)),
    cap("because a block can turn stale", t_stale2, y=280, fs=14),
)

# ---------- 14 faster blocks, more ties ----------
t_matter, t_13b, t_ten, t_min, t_sec = (T(14, "compared with", 1.4), T(14, "thirteen seconds", 4.2), T(14, "ten minute", 6.0),
                                        T(14, "one minute", 9.0), T(14, "fifteen second", 10.6))


def rbar(i, d, d_pct, label, interval):
    y = 96 + 58 * i
    pct = TOY[interval]
    w = 260 * pct / TOY[15]
    return (g("fade", d, txt(16, y, label, 14, LW, "start", weight=600) + rect(16, y + 9, 328, 18, P, 5))
            + g("fade", d_pct, txt(344, y, f"{pct:.0f}%", 16, CORAL, "end", weight=600))
            + g("grow", d_pct, rect(16, y + 9, max(w * 328 / 260, 4), 18, CORAL, 5)))


figs["FasterTies"] = both(
    g("fade", t_matter - 0.6, txt(180, 24, "same spread time, shorter block gaps", 13, MUT)),
    g("fade", t_13b, pill(96, 38, 168, 30, f"spread: {DELAY} s", P, LW, LW, 14)),
    rbar(0, t_ten, T(14, "two in", 7.0), "10 minute blocks", 600),
    rbar(1, t_min, T(14, "sixteen", 9.8), "1 minute blocks", 60),
    rbar(2, t_sec, T(14, "forty one", 11.4), "15 second blocks", 15),
    g("fade", t_sec + 1.2, txt(180, 264, "stale blocks, toy model", 13, MUT)),
    cap(f"real Bitcoin, 2013 study: 1 in {ONE_IN}", t_sec + 1.8, y=288, fs=13, color=LIME),
)

# ---------- 15 rule changes ----------
t_up, t_soft, t_most2, t_hard, t_rej, t_split, t_etc = (T(15, "A software", 0.4), T(15, "A soft", 2.6), T(15, "if most", 4.6),
                                                        T(15, "A hard", 7.6), T(15, "reject so", 9.4), T(15, "split for", 10.2), T(15, "Ethereum Classic", 12.0))


def ring(x, y, r, color, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{color}" stroke-width="3"{d}/>'


figs["RuleForks"] = both(
    g("fade", t_up, txt(90, 20, "soft fork", 15, LIME, weight=600) + txt(270, 20, "hard fork", 15, CORAL, weight=600)),
    g("fade", t_up + 0.2, stroke("M180 10 V176", MID, 2)),
    g("fade", t_up + 0.4, ring(90, 92, 56, MUT) + ring(258, 92, 50, MUT)),
    g("pop", t_soft + 0.4, ring(90, 100, 36, LIME)),
    g("pop", t_soft + 1.0, circle(90, 100, 8, LIME)),
    g("fade", t_soft + 1.0, txt(90, 165, "old node: accepts \u2713", 13, LIME, weight=600)),
    g("pop", t_hard + 0.3, ring(286, 92, 50, CORAL, True)),
    g("pop", t_hard + 1.0, circle(322, 92, 8, CORAL)),
    g("fade", t_rej - 0.3, txt(270, 165, "old node: rejects \u2717", 13, CORAL, weight=600)),
    g("fade", t_most2, txt(90, 185, "most miners upgraded", 12, MUT)),
    g("fade", t_up + 0.6, txt(36, 40, "old rules", 12, MUT) + txt(214, 40, "old rules", 12, MUT)),
    g("fade", t_soft + 0.4, txt(90, 90, "new rules", 12, LIME)),
    g("fade", t_hard + 0.3, txt(322, 40, "new rules", 12, CORAL)),
    g("fade", t_split - 0.5, block(14, 214, 56, 34, "old", "") + txt(42, 236, "shared", 12, G, weight=600)),
    drawn("M70 231 L120 208 H236", t_split, LIME, 4),
    drawn("M70 231 L120 254 H236", t_split + 0.2, CORAL, 4),
    g("fade", t_etc, txt(246, 213, "Ethereum", 13, LIME, "start", weight=600)),
    g("fade", t_etc + 0.3, txt(246, 252, "Ethereum", 13, CORAL, "start", weight=600) + txt(246, 268, "Classic", 13, CORAL, "start", weight=600)),
    cap("2016: a fork that never healed", t_etc + 0.8, y=290, fs=14),
)

# ---------- 16 code that can undo ----------
t_rem, t_new, t_walk, t_replay, t_go, t_sol = (T(16, "Remember each", 2.0), T(16, "If a new", 4.0), T(16, "walk back", 7.0),
                                               T(16, "then replay", 9.0), T(16, "The Go", 10.4), T(16, "The Solidity", 13.0))


def row(y, height, h, fill=P, line=MID, ink=LW):
    return rect(8, y, 214, 34, fill, 8, line) + txt(20, y + 22, f"block {height}", 13, ink, "start", weight=600) + txt(210, y + 22, "hash " + h, 13, ink, "end", True)


figs["CodeUndo"] = both(
    g("fade", 0.3, txt(10, 24, "my records", 13, MUT, "start", weight=600)),
    g("fade", t_rem, row(36, 5, HASH["start"])),
    g("out", t_replay, g("fade", t_rem + 0.3, row(78, 6, HASH["B"]))),
    g("up", t_new, rect(236, 36, 116, 76, P, 10, LIME) + txt(294, 56, "new block 7", 13, LIME, weight=600)
      + txt(294, 78, "parent", 13, MUT) + txt(294, 100, HASH["A"], 15, LW, code=True, weight=600)),
    during(t_new + 1.0, t_replay, cross(229, 95, 6) + txt(115, 134, "no match: " + HASH["B"] + " vs " + HASH["A"], 13, CORAL, weight=600)),
    during(t_walk, t_replay, rect(5, 33, 220, 40, "none", 10, LIME, 3)),
    during(t_walk + 0.6, t_replay, txt(115, 158, "walk back to a match", 13, LIME, weight=600)),
    g("fade", t_replay + 0.2, row(78, 6, HASH["A"], P, LIME)),
    g("up", t_replay + 0.7, row(120, 7, HASH["A2"], P, LIME)),
    g("fade", t_go, rect(8, 178, 344, 36, P, 10, MID) + txt(180, 201, "Go: How does Go code survive a reorg?", 13, LW, weight=600)),
    g("fade", t_sol, rect(8, 224, 344, 36, P, 10, MID) + txt(180, 247, "Solidity: fake a reorg on your laptop", 13, LW, weight=600)),
    cap("follow hashes, be ready to undo", t_sol + 0.8, y=288, fs=14),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}")
