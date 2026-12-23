"""Generate the ds-sharding short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/ds-sharding/figures.py src/components/shorts/figures/ds-sharding
Shard counts, shares, ring positions and moved keys come from the sims in sims/. Animation timings come from the
narration's word timings in public/shorts/ds-sharding/audio/manifest.json; without it, placeholders are used.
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
import _shard  # noqa: E402
import hashed  # noqa: E402
import hot  # noqa: E402
import ranges  # noqa: E402
import rebalance  # noqa: E402
import ring  # noqa: E402

OUT = sys.argv[1]
SLUG = "ds-sharding"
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
    raise SystemExit(f"card {card}: phrase not found: {phrase!r}")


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


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), fade(t_in, inner))


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def fly(t, x0, y0, x1, y1, inner):
    """inner is drawn at (x1, y1); it appears at (x0, y0) at time t, flies, and stays."""
    return fade(t, move(t + 0.3, x0 - x1, y0 - y1, inner))


def packet(t, x0, y0, x1, y1, inner):
    """Like fly, but it vanishes on arrival."""
    return during(t, t + 0.8, move(t + 0.2, x0 - x1, y0 - y1, inner))


def swap(t, old, new):
    return g("out", t, old) + fade(t + 0.25, new)


def walk(times, pts, inner):
    """inner is drawn at pts[-1]; it starts at pts[0] and hops to pts[i] at times[i - 1]."""
    out = inner
    for i in range(len(pts) - 1, 0, -1):
        out = move(times[i - 1], pts[i - 1][0] - pts[i][0], pts[i - 1][1] - pts[i][1], out)
    return out


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600)


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def arrow(x1, y1, x2, y2, color=LW, w=2.5):
    a = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2 - 8 * math.cos(a + s), y2 - 8 * math.sin(a + s)) for s in (0.5, -0.5)]
    head = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} L{x2:g} {y2:g} L{pts[1][0]:.1f} {pts[1][1]:.1f}"
    return (line(x1, y1, x2, y2, color, w)
            + f'<path d="{head}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(x - r, y - r, x + r, y + r, color, w) + line(x + r, y - r, x - r, y + r, color, w)


def tick(x, y, color=LIME, w=3.5):
    return f'<path d="M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def caption(s, d, color=LIME, y=289, fs=15):
    return fade(d, bold(180, y, s, fs, color))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def join(*parts):
    return "\n".join(parts)


def num(n):
    return f"{n:,}"


# ---------- the three shards, in the same places on every card ----------
SX = (62, 180, 298)
W = 108
NAMES = _shard.SHARDS
assert NAMES == ("S1", "S2", "S3")


def shard(i, y, h, stroke=MID, label=None, ly=20):
    x = SX[i] - W / 2
    return rect(x, y, W, h, P, 10, stroke, 2.5) + bold(SX[i], y + ly, label or NAMES[i], 14, MUT)


def lit(i, y, h, color=LIME, w=3.5):
    return rect(SX[i] - W / 2, y, W, h, "none", 10, color, w)


def row(x, y, s, w=88, fill=LW, ink=G, h=20, fs=12):
    return rect(x - w / 2, y, w, h, fill, 5) + bold(x, y + h / 2 + 4.3, s, fs, ink)


figs = {}

# ---------- 1 cover ----------
cover_rows = ("Alice \u2192 Bob", "Bob \u2192 Alice", "Alice \u2192 Bob")
table = rect(96, 10, 168, 98, LW, 10) + txt(180, 30, "token transfers", 13, G, weight=600)
for k, s in enumerate(cover_rows):
    table += rect(108, 40 + 22 * k, 144, 18, "#fff", 4) + txt(180, 53.5 + 22 * k, s, 12, G)
cover = [up(0.1, table)]
for i in range(3):
    cover.append(fade(0.5 + 0.2 * i, arrow(180 + (i - 1) * 40, 114, SX[i], 158, MUT, 2.5)))
    cover.append(up(0.8 + 0.2 * i, shard(i, 164, 88) + "".join(
        rect(SX[i] - 38, 192 + 17 * k, 76, 11, LIME if (i + k) % 3 == 0 else LW, 4) for k in range(3))))
figs["Cover"] = join(*cover, caption("which row goes where?", 1.5, LIME, 281, 19))

# ---------- 2 the table outgrew its machine ----------
t_reads, t_go, t_saves, t_grows, t_stop, t_hold, t_add, t_which = (
    T(2, "An indexer", 0.2), T(2, "Go short", 3.0), T(2, "saves every", 2.0), T(2, "only grows", 4.0),
    T(2, "never stop", 5.0), T(2, "cannot hold", 6.0), T(2, "add machines", 8.0), T(2, "Which row", 9.5))
blocks = []
for k, n in enumerate((ranges.NEW_FIRST - 3, ranges.NEW_FIRST - 2, ranges.NEW_FIRST - 1)):
    blocks.append(up(t_reads + 0.3 * k, pill(30 + 80 * k, 6, 68, 28, num(n), P, LW, LW, 13)))
blocks.append(pop(t_stop, pill(30 + 80 * 3, 6, 68, 28, num(ranges.NEW_FIRST), LIME, LIME, G, 13)))
stack = []
for k in range(6):
    t = (t_saves + 0.35 * k) if k < 3 else (t_grows + 0.3 * (k - 3))
    stack.append(up(t, rect(122, 190 - 19 * k, 100, 15, LW, 4) + rect(128, 195 - 19 * k, 40 + (k * 17) % 45, 5, G, 2)))
figs["Outgrown"] = join(
    *blocks,
    fade(t_reads + 0.5, arrow(180, 38, 180, 52, MUT, 2)),
    rect(108, 56, 144, 182, P, 12, MID, 2.5) + txt(180, 228, "one machine", 13, MUT),
    *stack,
    rect(232, 76, 10, 129, MID, 5),
    up(t_grows, rect(232, 140, 10, 65, LW, 5)),
    fade(t_hold, rect(232, 76, 10, 129, CORAL, 5) + rect(108, 56, 144, 182, "none", 12, CORAL, 3.5)),
    pop(t_hold + 0.3, pill(138, 64, 74, 22, "full", CORAL, CORAL, INK, 13)),
    "".join(pop(t_add + 0.3 * k, rect(x, 96, 82, 142, P, 12, LIME, 2.5) + txt(x + 41, 228, "new", 13, MUT)
                + bold(x + 41, 172, "?", 36, LIME)) for k, x in enumerate((16, 262))),
    caption("which row goes where?", t_which, LIME, 272, 17),
)

# ---------- 4 each shard holds a part ----------
t_call, t_part7, t_diff, t_one, t_two, t_three, t_key, t_lives = (
    T(4, "called sharding", 0.6), T(4, "Part seven", 2.6), T(4, "A shard is different", 5.6), T(4, "Server one", 6.8),
    T(4, "server two", 8.0), T(4, "server three", 9.2), T(4, "shard key", 10.6), T(4, "decides where", 11.6))


def chip(i, k, s, fill=LW):
    x = SX[i] - 22 + 44 * (k % 2)
    y = 72 + 30 * (k // 2)
    return rect(x - 19, y, 38, 24, fill, 5) + bold(x, y + 16.5, s, 13, G)


idea = [fade(0.2, "".join(shard(i, 44, 132) for i in range(3)))]
idea.append(during(t_part7, t_diff, txt(180, 28, "replicas: everything, everywhere", 14, MUT)))
for i in range(3):
    idea.append(during(t_part7 + 0.3 * i, t_diff, "".join(chip(i, k, k + 1, MUT) for k in range(6))))
idea.append(fade(t_diff + 0.4, bold(180, 28, "shards: a part each", 15, LIME)))
for i, (t, keys) in enumerate(zip((t_one, t_two, t_three), ((1, 4), (2, 5), (3, 6)))):
    idea.append(fly(t, 180, 40, SX[i], 72, "".join(chip(i, k, v) for k, v in enumerate(keys))))
idea.append(up(t_key, rect(92, 212, 88, 32, P, 6, LIME, 3) + bold(136, 233, "Alice", 15, LW)
               + rect(186, 212, 88, 32, P, 6, MID) + txt(230, 233, "5 coins", 14, MUT)
               + txt(136, 262, "shard key", 13, LIME)))
idea.append(fade(t_lives, arrow(150, 208, 176, 182, LIME, 2.5)))
idea.append(pop(t_lives + 0.3, lit(1, 44, 132)))
figs["ShardIdea"] = join(*idea, caption("the key decides where it lives", t_lives + 0.6))

# ---------- 5 by range or by hash ----------
t_range, t_ah, t_ip, t_stay, t_hash, t_turn, t_pick, t_scat = (
    T(5, "By range", 0.3), T(5, "A to H", 2.0), T(5, "I to P", 3.0), T(5, "Neighbours stay", 4.0),
    T(5, "By hash", 5.2), T(5, "turns the key", 8.0), T(5, "picks the shard", 10.0), T(5, "Neighbours get", 11.4))
names = ("Ada", "Amir", "Andy")
homes = [_shard.by_mod(n, 3) for n in names]
assert sorted(homes) == [0, 1, 2], homes
two = [fade(t_range, txt(8, 14, "by range", 14, LW, "start", 600))]
for i, lab in enumerate(("A to H", "I to P", "Q to Z")):
    two.append(up((t_ah, t_ip, t_ip + 0.3)[i], shard(i, 22, 92, MID, lab)))
for k, n in enumerate(names):
    two.append(fly(t_ah + 0.4 + 0.3 * k, 180, 8, SX[0], 50 + 21 * k, row(SX[0], 50 + 21 * k, n, 76, h=18)))
two.append(pop(t_stay, lit(0, 22, 92)))
two.append(fade(t_hash, txt(8, 142, "by hash", 14, LW, "start", 600)))
two.append(pop(t_turn, pill(120, 134, 120, 28, "hash(key)", LIME, LIME, G, 14)))
for i in range(3):
    two.append(up(t_hash + 0.2 * i, shard(i, 186, 76)))
for k, (n, at) in enumerate(zip(names, homes)):
    two.append(fade(t_turn + 0.3, arrow(180 + (at - 1) * 30, 164, SX[at], 184, MUT, 2)))
    two.append(fly(t_pick + 0.3 * k, 180, 138, SX[at], 222, row(SX[at], 222, n, 76, h=20)))
two.append(fade(t_scat, "".join(lit(i, 186, 76, LIME, 3) for i in range(3))))
figs["TwoWays"] = join(*two, caption("together, or scattered", t_scat + 0.4))

# ---------- 6 the newest range takes every write ----------
new, query, alice = ranges.run()
t_three6, t_give, t_search, t_just, t_every, t_all, t_idle, t_hot = (
    T(6, "three shards", 0.8), T(6, "range of blocks", 2.4), T(6, "A search", 4.0), T(6, "asks just", 6.0),
    T(6, "every new block", 8.0), T(6, "new rows hit", 10.4), T(6, "others sit idle", 12.0), T(6, "hot shard", 13.4))
labels = [f"{num(lo)} to {num(hi)}" if hi else f"{num(lo)} and up" for lo, hi in _shard.RANGES]
hotfig = []
for i in range(3):
    hotfig.append(up(t_three6 + 0.2 * i, shard(i, 84, 156)))
    hotfig.append(fade(t_give + 0.3 * i, txt(SX[i], 122, "blocks", 12, MUT) + bold(SX[i], 139, labels[i], 13, LW)))
assert query == [1]
hotfig.append(during(t_search, t_every - 0.45, pill(84, 6, 192, 28, f"blocks {num(ranges.QUERY[0])} to {num(ranges.QUERY[1])}?", P, LW, LW, 13)))
hotfig.append(during(t_just, t_every - 0.45, arrow(180, 38, SX[1], 80, LIME, 3) + lit(1, 84, 156)
                     + bold(SX[1], 200, "asked", 14, LIME)))
for k in range(3):
    t = t_every + 0.6 * k
    hotfig.append(packet(t, 77 + 66 * k, 19, SX[2], 163, pill(SX[2] - 32, 150, 64, 26, num(ranges.NEW_FIRST + k), LIME, LIME, G, 13)))
    hotfig.append(fade(t, pill(46 + 66 * k, 6, 62, 26, num(ranges.NEW_FIRST + k), P, LIME, LW, 13)))
hotfig.append(fade(t_every, txt(180, 52, "new blocks", 13, MUT)))
for i in range(3):
    hotfig.append(fade(t_all if i == 2 else t_idle, txt(SX[i], 178, "new rows", 12, MUT)
                       + bold(SX[i], 204, num(new[i]), 20, CORAL if new[i] else MUT)))
hotfig.append(fade(t_hot, lit(2, 84, 156, CORAL, 4)))
hotfig.append(pop(t_hot + 0.2, pill(SX[2] - 36, 212, 72, 22, "hot", CORAL, CORAL, INK, 13)))
figs["NewestHot"] = join(*hotfig, caption("newest range, every write", t_hot + 0.4, CORAL, 272))

# ---------- 7 hash the address ----------
rows7, _, _, alice_home, _, _ = hashed.run()
share = _shard.spread(rows7)
assert NAMES[alice_home] == "S2"
t_each, t_file, t_ahash, t_scatter, t_third = (
    T(7, "Each transfer", 0.4), T(7, "one row under", 2.8), T(7, "A hash", 4.4), T(7, "Busy blocks", 6.6),
    T(7, "each server takes", 9.0))
BOB_HOME = _shard.by_mod(hashed.BOB, 3)
assert BOB_HOME != alice_home
spreadfig = [up(t_each, pill(108, 6, 144, 28, "Alice \u2192 Bob, 5", LW, LW, G, 14))]
spreadfig.append(fly(t_file, 180, 12, 92, 52, pill(34, 52, 116, 26, "under Alice", P, LIME, LW, 13)))
spreadfig.append(fly(t_file + 0.4, 180, 12, 268, 52, pill(210, 52, 116, 26, "under Bob", P, LW, LW, 13)))
spreadfig.append(pop(t_ahash, pill(112, 100, 136, 28, "hash(address)", LIME, LIME, G, 14)))
spreadfig.append(fade(t_ahash + 0.3, arrow(92, 80, 130, 98, MUT, 2) + arrow(268, 80, 230, 98, MUT, 2)))
for i in range(3):
    spreadfig.append(up(0.3 + 0.2 * i, shard(i, 162, 90)))
spreadfig.append(fly(t_ahash + 0.6, 180, 108, SX[alice_home], 188, row(SX[alice_home], 188, "Alice's", 76, h=18, fill=LIME)))
spreadfig.append(fly(t_ahash + 0.9, 180, 108, SX[BOB_HOME], 188, row(SX[BOB_HOME], 188, "Bob's", 76, h=18)))
for k in range(18):
    i = (0, 2, 1)[k % 3]
    n = k // 3
    x, y = SX[i] - 30 + 12 * n, 222
    spreadfig.append(fly(t_scatter + 0.12 * k, 180, 114, x, y, circle(x, y, 4.5, LW)))
for i in range(3):
    spreadfig.append(pop(t_third + 0.25 * i, bold(SX[i], 246, f"{share[i]}%", 16, LIME)))
figs["HashSpread"] = join(*spreadfig, caption("new rows, spread evenly", t_third + 0.9, LIME, 281))

# ---------- 8 two questions ----------
t_ask, t_hashh, t_straight, t_answers, t_now, t_scatt, t_allq, t_join, t_cheap, t_costly = (
    T(8, "Ask for all", 0.3), T(8, "Hash her address", 2.4), T(8, "straight to one", 3.6), T(8, "Server two", 5.0),
    T(8, "Now ask", 6.6), T(8, "are scattered", 8.6), T(8, "ask all three", 9.8), T(8, "join the answers", 11.0),
    T(8, "question cheap", 12.6), T(8, "another costly", 13.6))
assert alice_home == 1
q2 = [up(0.2 + 0.15 * i, shard(i, 98, 82)) for i in range(3)]
q2.append(during(t_ask, t_now, pill(92, 8, 176, 30, "Alice's transfers?", LIME, LIME, G, 14)))
q2.append(during(t_hashh, t_now, txt(180, 56, f"hash(Alice) = shard {NAMES[alice_home]}", 13, LW)))
q2.append(during(t_straight, t_now, arrow(180, 66, SX[1], 96, LIME, 3) + lit(1, 98, 82)))
q2.append(during(t_answers, t_now, row(SX[1], 134, "her rows", 84) + row(SX[1], 156, "her rows", 84)))
q2.append(fade(t_now + 0.3, pill(70, 8, 220, 30, f"block {num(ranges.NEW_FIRST)}: every row?", LW, LW, G, 14)))
for i in range(3):
    q2.append(fade(t_scatt + 0.2 * i, row(SX[i], 138, "some rows", 84)))
    q2.append(fade(t_allq + 0.2 * i, arrow(180 + (i - 1) * 40, 44, SX[i], 94, CORAL, 3) + lit(i, 98, 82, CORAL, 3)))
    q2.append(packet(t_join + 0.2 * i, SX[i], 148, 180, 205, circle(180, 205, 7, LW)))
    q2.append(fade(t_join, line(SX[i], 182, 180, 196, MID, 2)))
q2.append(pop(t_join + 0.9, pill(128, 196, 104, 28, "join them", P, LW, LW, 14)))
q2.append(up(t_cheap, pill(8, 238, 168, 30, "by address: 1 shard", P, LIME, LIME, 13)))
q2.append(up(t_costly, pill(184, 238, 168, 30, "by block: all 3", P, CORAL, CORAL, 13)))
figs["TwoQueries"] = join(*q2)

# ---------- 9 and 10: the bars ----------
plain, split, hot_rows, total, hot_shards = hot.run()
ps, ss = _shard.spread(plain), _shard.spread(split)
hot_share = round(100 * hot_rows / total)
home = _shard.by_mod(hot.HOT, 3)
assert NAMES[home] == "S3"
BASE, K = 244, 2.7
others = [ps[i] - (hot_share if i == home else 0) for i in range(3)]
BW = 76


def seg(i, lo, hi, color):
    """A bar segment from lo to hi percent on shard i."""
    return rect(SX[i] - BW / 2, BASE - hi * K, BW, max((hi - lo) * K - 1.5, 2), color, 4)


def axis_bars():
    o = line(8, BASE + 1, 352, BASE + 1, MUT, 2)
    return o + "".join(bold(SX[i], BASE + 19, NAMES[i], 14, MUT) for i in range(3))


def fair():
    y = BASE - 100 / 3 * K
    return line(8, y, 352, y, LW, 1.5, True) + txt(121, y - 6, "fair: 33%", 12, LW)


def plain_label(i):
    """The percent of a shard without the hot key: inside a tall bar, so the fair line never crosses it."""
    top = BASE - others[i] * K
    if ps[i] > 20:
        return bold(SX[i], top + 19, f"{ps[i]}%", 15, G)
    return bold(SX[i], top - 7, f"{ps[i]}%", 15, LW)


t_busy, t_wallet, t_pct, t_land, t_holds, t_fair = (
    T(9, "not equally busy", 0.6), T(9, "hot wallet", 2.4), T(9, "twenty eight percent", 4.2), T(9, "land together", 7.0),
    T(9, "Server three holds", 8.2), T(9, "fair share", 10.4))
bars = [axis_bars()]
for i in range(3):
    bars.append(up(t_busy + 0.25 * i, seg(i, 0, others[i], LW)))
    if i != home:
        bars.append(fade(t_busy + 0.5 + 0.25 * i, plain_label(i)))
bars.append(up(t_wallet, pill(58, 8, 244, 30, "exchange hot wallet: one key", CORAL, CORAL, INK, 14)))
bars.append(fade(t_pct, bold(180, 58, f"in {hot_share}% of all rows", 14, CORAL)))
for k in range(4):
    lo = others[home] + k * hot_share / 4
    hi = others[home] + (k + 1) * hot_share / 4
    y = BASE - hi * K
    bars.append(fly(t_land + 0.3 * k, SX[home], 66, SX[home], y, seg(home, lo, hi, CORAL)))
bars.append(pop(t_holds + 0.4, bold(SX[home], BASE - ps[home] * K - 7, f"{ps[home]}%", 18, CORAL)))
bars.append(fade(t_fair, fair()))
figs["HotKey"] = join(*bars)

t_add, t_sixteen, t_spread, t_falls, t_price, t_ask10 = (
    T(10, "Add a small", 0.3), T(10, "of sixteen", 2.0), T(10, "spread out", 5.6),
    T(10, "server three falls", 7.4), T(10, "price is on reading", 9.4), T(10, "ask every bucket", 11.6))
buckets = [0, 0, 0]
for b in range(hot.BUCKETS):
    buckets[_shard.by_mod(f"{hot.HOT}/{b}", 3)] += 1
assert sum(buckets) == 16 and sorted(hot_shards) == [0, 1, 2]
split10 = [axis_bars(), fade(0.2, fair())]
for i in range(3):
    split10.append(seg(i, 0, others[i], LW))
    if i != home:
        split10.append(g("out", t_spread + 0.5, plain_label(i)))
split10.append(g("out", t_spread, seg(home, others[home], ps[home], CORAL)))
split10.append(g("out", t_spread + 0.5, bold(SX[home], BASE - ps[home] * K - 7, f"{ps[home]}%", 18, CORAL)))
keys16 = "".join(rect(33 + 19 * b, 30, 15, 18, CORAL, 3) for b in range(hot.BUCKETS))
split10.append(during(t_add, t_price, txt(180, 20, "wallet address + bucket number", 13, LW)))
split10.append(during(t_sixteen, t_price, keys16 + txt(40, 64, "0", 12, MUT) + txt(326, 64, "15", 12, MUT)))
for i in range(3):
    hi = ss[i]
    split10.append(fly(t_spread + 0.2 * i, SX[home], BASE - ps[home] * K, SX[i], BASE - hi * K,
                       seg(i, others[i], hi, CORAL)))
    split10.append(fade(t_spread + 0.9, bold(SX[i], BASE - hi * K - 7, f"{hi}%", 18 if i == home else 15,
                                             LIME if i == home else LW)))
    split10.append(fade(t_spread + 0.9, txt(SX[i], BASE - 8, f"{buckets[i]} keys", 12, G, weight=600)))
split10.append(fade(t_price + 0.3, pill(96, 8, 168, 28, "wallet history?", LW, LW, G, 14)))
for i in range(3):
    split10.append(fade(t_ask10 + 0.2 * i, arrow(180 + (i - 1) * 40, 40, SX[i], 98, CORAL, 3)))
split10.append(pop(t_ask10 + 0.8, bold(180, 118, "ask every bucket, then merge", 13, CORAL)))
figs["SplitKey"] = join(*split10)

# ---------- 11 mod ----------
t_rule, t_remain, t_add4, t_most, t_ten, t_pct11, t_copy = (
    T(11, "A simple rule", 0.3), T(11, "hash of the key", 3.6), T(11, "Add a fourth", 5.0), T(11, "most remainders", 6.4),
    T(11, "going from ten", 8.4), T(11, "ninety one percent", 10.4), T(11, "Every move", 12.0))
CX = (54, 138, 222, 306)
small = rebalance.small()
moved = sum(a != b for _, a, b in small)


def key(x, y, k, fill):
    return rect(x - 19, y, 38, 24, fill, 5) + bold(x, y + 16.5, k, 13, INK)


modfig = [fade(t_rule, "".join(pill(CX[i] - 34, 40, 68, 26, f"S{i + 1}", P, MID, LW, 14) for i in range(3)))]
modfig.append(rect(CX[3] - 34, 40, 68, 26, "none", 8, MID, 2, True))
modfig.append(pop(t_add4, pill(CX[3] - 34, 40, 68, 26, "S4", LIME, LIME, G, 14)))
modfig.append(during(t_rule, t_add4, bold(180, 22, f"server = key mod {rebalance.SMALL_FROM}", 15, LW)))
modfig.append(fade(t_add4 + 0.25, bold(180, 22, f"server = key mod {rebalance.SMALL_TO}", 15, CORAL)))
for k, a, b in small:
    x0, y0 = CX[a], 76 + 28 * (k // 3)
    x1, y1 = CX[b], 76 + 28 * (k // 4)
    inner = key(x1, y1, k, LW)
    if a != b:
        inner += fade(t_most, key(x1, y1, k, CORAL))
    else:
        inner += fade(t_most, key(x1, y1, k, LIME))
    modfig.append(fade(t_remain + 0.05 * k, move(t_add4 + 0.6 + 0.08 * k, x0 - x1, y0 - y1, inner)))
modfig.append(pop(t_most + 0.5, bold(180, 208, f"{moved} of {len(small)} keys move", 16, CORAL)))
big = round(100 * rebalance.mod_moved(rebalance.BIG))
modfig.append(up(t_ten, rect(46, 224, 268, 42, P, 10, CORAL) + txt(150, 250, f"{rebalance.BIG} to {rebalance.BIG + 1} servers:", 14, LW)))
modfig.append(pop(t_pct11, bold(262, 254, f"{big}% move", 18, CORAL)))
figs["ModServers"] = join(*modfig, caption("every move is data to copy", t_copy, MUT, 287, 14))

# ---------- 12 and 13: the ring ----------


def at(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def arc(cx, cy, r, a0, a1, color, w):
    x0, y0 = at(cx, cy, r, a0)
    x1, y1 = at(cx, cy, r, a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f'<path d="M{x0:.1f} {y0:.1f} A{r} {r} 0 {large} 1 {x1:.1f} {y1:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def node(x, y, r, s, fill, ink, fs, stroke=LW):
    return circle(x, y, r, fill, stroke) + bold(x, y + fs * 0.36, s, fs, ink)


CXr, CYr, R = 180, 140, 104
t_circle, t_each12, t_keyh, t_walk, t_add12, t_arc, t_only, t_to4 = (
    T(12, "on a circle", 1.2), T(12, "Consistent hashing", 0.3), T(12, "A key is hashed", 3.6), T(12, "walks clockwise", 5.6),
    T(12, "Add server four", 7.4), T(12, "one arc", 9.0), T(12, "keys in that", 10.4), T(12, "only to server four", 11.8))
move1 = ring.moves(ring.SERVERS, *ring.NEW)
ring12 = [fade(t_each12, circle(CXr, CYr, R, "none", MID, 4)),
          fade(t_arc, arc(CXr, CYr, R, ring.SERVERS["S2"], ring.NEW[1], LIME, 9))]
for k, (name, deg) in enumerate(ring.SERVERS.items()):
    x, y = at(CXr, CYr, R, deg)
    ring12.append(pop(t_circle + 0.3 * k, node(x, y, 17, name, P, LW, 13)))
for k, deg in enumerate(ring.KEYS):
    x, y = at(CXr, CYr, R, deg)
    ring12.append(pop(t_keyh + 0.07 * k, circle(x, y, 6, LW)))
# one key walking clockwise to its server
start = 45
steps_deg = [45, 70, 95, 118, 136]                     # stops short of S2, so its name stays readable
assert ring.owner(ring.SERVERS, start) == "S2"
pts = [at(CXr, CYr, R, d) for d in steps_deg]
ring12.append(during(t_walk, t_add12 - 0.1, walk([t_walk + 0.35 + 0.3 * i for i in range(4)], pts,
                     circle(pts[-1][0], pts[-1][1], 8, LIME, G))))
ring12.append(during(t_walk, t_add12, bold(180, 135, "clockwise to", 14, LIME) + bold(180, 154, "the next server", 14, LIME)))
x4, y4 = at(CXr, CYr, R, ring.NEW[1])
ring12.append(pop(t_add12, node(x4, y4, 17, "S4", LIME, G, 13, LIME)))
for deg, a, b in move1:
    x, y = at(CXr, CYr, R, deg)
    ring12.append(pop(t_only, circle(x, y, 8, LIME, G)))
ring12.append(fade(t_to4 + 0.3, bold(180, 135, f"{len(move1)} of {len(ring.KEYS)} keys move", 15, LW)
                   + bold(180, 155, "all to S4", 15, LIME)))
figs["RingAdd"] = join(*ring12, caption("the rest stay put", t_to4 + 0.8))

CXm, CYm, Rm = 180, 110, 96
t_one13, t_many, t_little, t_ten13, t_pc, t_busy13, t_even = (
    T(13, "One point each", 0.3), T(13, "many points", 3.0), T(13, "a newcomer", 5.6),
    T(13, "going from ten", 7.4), T(13, "ten percent", 9.6), T(13, "busiest server", 11.0), T(13, "nearly even", 13.4))
movem = ring.moves(ring.MANY, *ring.NEW_MANY)
ringm = [fade(0.2, circle(CXm, CYm, Rm, "none", MID, 4))]
for name, degs in ring.MANY.items():
    for k, deg in enumerate(degs):
        x, y = at(CXm, CYm, Rm, deg)
        ringm.append(pop(t_many + 0.2 * k, node(x, y, 10, name[1], P, LW, 12)))
for name, deg in ring.SERVERS.items():
    x, y = at(CXm, CYm, Rm, deg)
    ringm.append(during(t_one13, t_many, node(x, y, 15, name, P, LW, 12)))
for deg in ring.KEYS:
    x, y = at(CXm, CYm, Rm - 20, deg)
    ringm.append(fade(0.4, circle(x, y, 5, LW)))
for k, deg in enumerate(ring.NEW_MANY[1]):
    x, y = at(CXm, CYm, Rm, deg)
    ringm.append(pop(t_little + 0.2 * k, node(x, y, 10, "4", LIME, G, 12, LIME)))
for k, (deg, a, b) in enumerate(movem):
    x, y = at(CXm, CYm, Rm - 20, deg)
    ringm.append(pop(t_little + 0.9 + 0.15 * k, circle(x, y, 7, LIME, G)))
ringm.append(fade(t_many, bold(180, 106, "virtual", 14, MUT) + bold(180, 125, "nodes", 14, MUT)))
small10 = round(100 * rebalance.ring_moved(rebalance.BIG)[0])
one, many = rebalance.peak(1), rebalance.peak(rebalance.VNODES)
ringm.append(up(t_ten13, txt(104, 236, f"{rebalance.BIG} to {rebalance.BIG + 1} servers:", 13, MUT)))
ringm.append(pop(t_pc, bold(238, 236, f"{small10}% of keys move", 14, LIME)))
ringm.append(up(t_busy13, txt(180, 261, "busiest server of ten, against average", 13, MUT)
                + bold(100, 284, f"1 point: {one:.1f}\u00d7", 15, CORAL)))
ringm.append(pop(t_even, arrow(165, 279, 189, 279, MUT, 2) + bold(262, 284, f"{rebalance.VNODES} points: {many:.2f}\u00d7", 15, LIME)))
figs["ManyPoints"] = join(*ringm)

# ---------- 14 two shards ----------
_, _, _, _, nsplit, ntot = hashed.run()
frac = nsplit / ntot
assert 0.64 < frac < 0.69
t_two14, t_model14, t_diff14, t_both, t_hard, t_later, t_sd = (
    T(14, "two rows", 0.6), T(14, "two times in three", 3.0), T(14, "different shards", 4.6), T(14, "Writing both", 6.0),
    T(14, "harder across", 7.4), T(14, "A later part", 9.0), T(14, "System Design", 10.4))
two14 = [up(0.3, pill(108, 8, 144, 28, "Alice \u2192 Bob, 5", LW, LW, G, 14))]
for i in range(3):
    two14.append(up(0.2 + 0.15 * i, shard(i, 112, 92)))
two14.append(fly(t_two14, 180, 16, SX[1], 144, row(SX[1], 144, "Alice's row", 92, LIME)))
two14.append(fly(t_two14 + 0.4, 180, 16, SX[0], 144, row(SX[0], 144, "Bob's row", 92)))
two14.append(pop(t_model14, bold(180, 62, "2 in 3 transfers", 18, CORAL)))
two14.append(fade(t_diff14, bold(180, 84, "two different shards", 14, LW) + lit(0, 112, 92, LW, 3) + lit(1, 112, 92, LW, 3)))
two14.append(pop(t_both, tick(SX[1], 186)))
two14.append(pop(t_hard, cross(SX[0], 186) + lit(0, 112, 92, CORAL, 4)))
two14.append(fade(t_hard + 0.3, bold(180, 232, "one saved, one lost?", 16, CORAL)))
two14.append(up(t_later, txt(180, 257, "both or neither: a later part", 13, MUT)))
figs["TwoShards"] = join(*two14, caption("System Design: databases", t_sd, LIME, 285, 13))

# ---------- 15 pick the key ----------
t_no, t_hist, t_hashit, t_scan, t_range15, t_watch, t_check, t_sd15 = (
    T(15, "no best", 0.3), T(15, "Histories by address", 3.0), T(15, "Hash the address", 4.4), T(15, "Scans by block", 5.8),
    T(15, "Ranges help", 7.2), T(15, "watch the newest", 8.2), T(15, "check for hot", 9.6), T(15, "System Design", 11.0))


def ask(t, ta, y, q, a, color=LIME):
    return (up(t, rect(8, y, 168, 46, LW, 10) + bold(92, y + 28, q, 13, G))
            + fade(ta, arrow(180, y + 23, 196, y + 23, MUT, 2))
            + pop(ta, rect(200, y, 152, 46, P, 10, color, 2.5) + bold(276, y + 28, a, 13, color)))


pick = [fade(t_no, txt(116, 22, "your question", 13, MUT) + txt(276, 22, "a key that fits", 13, MUT))]
pick.append(ask(t_hist, t_hashit, 34, "history by address?", "hash the address"))
pick.append(ask(t_scan, t_range15, 96, "scan by block?", "block ranges"))
pick.append(pop(t_watch, pill(200, 148, 152, 26, "watch the newest", CORAL, CORAL, INK, 13)))
pick.append(ask(t_check, t_check + 0.9, 196, "one busy key?", "split the key", CORAL))
figs["PickKey"] = join(*pick, caption("no best key, only a fitting one", t_check + 1.6, LIME, 280))

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures")
