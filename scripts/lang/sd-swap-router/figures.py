"""Generate the sd-swap-router short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-swap-router/figures.py src/components/shorts/figures/sd-swap-router
Every number comes from sims/*.out and sims/_pools.py, which scripts/lang/check.py checks.
Animation timings come from the narration's word timings in
public/shorts/sd-swap-router/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-swap-router"
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769",
                                               "#ff6f59", "#2a0a05", "#c4d8cc", "#fff")

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _pools  # noqa: E402

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n")
              if re.match(r"  (- |  )title:", l)]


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
    raise SystemExit(f"card {card}: cue {phrase!r} not in {c['text']!r}")


# ---------- checked numbers ----------
def read(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


SPLIT, GASO, EST, WALK, STALE, SAND = (read(n) for n in ("split", "gas", "estimates", "walk", "stale", "sandwich"))
TRADE = int(find(SPLIT, r"trade (\d+)")[0][0])
RES = {n: int(a) for n, a, _, _ in find(SPLIT, r"pool (\w+) (\d+) (\d+) out ([\d.]+)")}
ALONE = {n: o for n, _, _, o in find(SPLIT, r"pool (\w+) (\d+) (\d+) out ([\d.]+)")}
AFTER_GOLD, AFTER_SILVER, _ = find(SPLIT, r"after (\d+) ([\d.]+) product (\d+)")[0]
FAIR = find(SPLIT, r"at the starting rate ([\d.]+)")[0][0]
BEST = find(SPLIT, r"best split (\d+) (\d+) (\d+) out ([\d.]+)")[0]
SHARE = {n: int(v) for n, v in zip(("big", "middle", "small"), BEST[:3])}
TOTAL = BEST[3]
LEGS = {n: o for n, _, o in find(SPLIT, r"leg (\w+) (\d+) ([\d.]+)")}
BARS = find(SPLIT, r"big pool, each 20 gold (.+)")[0][0].split()
ORDER = find(SPLIT, r"ten slices (.+)")[0][0].split()
HELD = {n: (int(a), b) for n, a, b in find(SPLIT, r"after split (\w+) (\d+) ([\d.]+)")}
SLICE, BAR = find(SPLIT, r"slice gold (\d+) and each bar gold (\d+)")[0]

GAS = find(GASO, r"gas per pool ([\d.]+)")[0][0]
SMALL = {n: (o, int(h), a) for n, o, h, a in find(GASO, r"small (\w+) out ([\d.]+) hops (\d+) after gas ([\d.]+)")}
SMALL_IN = find(GASO, r"small trade (\d+)")[0][0]
SIZES = [(int(s), int(n), sh.split(), o, a) for s, n, sh, o, a in
         find(GASO, r"size (\d+) pools (\d+) shares ([\d. ]+) out ([\d.]+) after gas ([\d.]+)")]

QPS = int(find(EST, r"quotes a second (\d+)")[0][0])
PPQ = int(find(EST, r"pools per quote (\d+)")[0][0])
READS = int(find(EST, r"node reads a second (\d+)")[0][0])
SLOT = int(find(EST, r"slot seconds (\d+)")[0][0])
BETWEEN = int(find(EST, r"quotes between blocks (\d+)")[0][0])
UPDATES = int(find(EST, r"updates a second from blocks (\d+)")[0][0])

QUOTE = find(WALK, r"quote ([\d.]+)")[0][0]
NET = find(WALK, r"after gas ([\d.]+)")[0][0]
FLOOR = find(WALK, r"minimum ([\d.]+)")[0][0]
TOL = find(WALK, r"tolerance percent ([\d.]+)")[0][0]
BOB = [(int(b), got, verdict) for b, got, verdict in find(STALE, r"bob (\d+) alice would get ([\d.]+) (goes through|reverts)")]
ATTACK = [dict(zip(("tol", "floor", "front", "alice", "gain", "net"), m)) for m in find(
    SAND, r"tolerance ([\d.]+) minimum ([\d.]+) front (\d+) alice ([\d.]+) mallory ([\d.-]+) after gas ([\d.-]+)")]
PUSH = find(SAND, r"tolerance 0\.5 push more front (\d+) alice ([\d.]+) reverts")[0]
GAS_TWO = find(SAND, r"tolerance 0\.5 gas in silver ([\d.]+) counted as gold at one for one")[0][0]
assert TRADE == 100 and QUOTE == TOTAL and len(ATTACK) == 2 and len(BOB) == 2
assert (QPS, PPQ, READS, UPDATES) == (500, 100, 50_000, 200)


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old shows until t, then new."""
    return g("out", t, old) + g("fade", t + 0.2, new)


def move(t_move, dx, dy, inner):
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=288, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def box(x, y, w, h, label, sub=None, fill=P, stroke=MID, ink=LW, sub_ink=MUT, fs=14):
    out = rect(x, y, w, h, fill, 9, stroke)
    if sub is None:
        return out + txt(x + w / 2, y + h / 2 + 5, label, fs, ink, weight=600)
    return out + txt(x + w / 2, y + h / 2 - 3, label, fs, ink, weight=600) + txt(x + w / 2, y + h / 2 + 14, sub, 12, sub_ink)


def join(*parts):
    return "\n".join(parts)


# ---------- the three pools, drawn as seesaws, in the same places on every card ----------
PX = {"big": 62, "middle": 180, "small": 298}
NAMES = list(PX)
PY = 196                                    # beam pivot height on most cards


def pivot(cx, cy):
    return f'<path d="M{cx - 11} {cy + 20} L{cx} {cy + 3} L{cx + 11} {cy + 20} Z" fill="{MID}"/>'


def beam(cx, cy, gold, silver, tilt=0, gold_fill=LW):
    """The moving part: gold side on the left, silver side on the right. A positive tilt drops the left."""
    dy = tilt * 26 / 46
    out = line(f"M{cx - 46} {cy + tilt:g} L{cx + 46} {cy - tilt:g}", LW, 4)
    out += rect(cx - 49, cy + dy - 33, 46, 28, gold_fill, 6) + txt(cx - 26, cy + dy - 14, gold, 14, G, weight=600)
    out += rect(cx + 3, cy - dy - 33, 46, 28, P, 6, LW) + txt(cx + 26, cy - dy - 14, silver, 13 if len(str(silver)) > 4 else 14, LW, weight=600)
    return out


def seesaw(name, cy=PY, tilt=0, gold=None, silver=None, label=True):
    cx = PX[name]
    out = pivot(cx, cy) + beam(cx, cy, gold or RES[name], silver or RES[name], tilt)
    if label:
        out += txt(cx, cy + 37, f"{name} pool", 13, MUT)
    return out


def legend(y):
    return (rect(116, y - 11, 14, 14, LW, 3) + txt(136, y + 1, "gold", 12, MUT, "start")
            + rect(196, y - 11, 14, 14, P, 3, LW) + txt(216, y + 1, "silver", 12, MUT, "start"))


figs = {}

# ---------- 1 cover ----------
parts = [g("pop", 0.3, rect(118, 10, 124, 40, LIME, 10) + txt(180, 36, f"{TRADE} gold", 18, G, weight=600))]
for k, n in enumerate(NAMES):
    x = PX[n]
    parts.append(drawn(f"M{180 + (x - 180) * 0.25:g} 52 L{x} 116", 0.8 + 0.2 * k, LW, 3))
    mx = (180 + x) / 2 - (8 if n == "big" else -8 if n == "small" else 0)
    parts.append(g("pop", 1.2 + 0.2 * k, rect(mx - 19, 72, 38, 24, P, 7, LIME) + txt(mx, 89, SHARE[n], 15, LW, weight=600)))
    parts.append(g("up", 0.3 + 0.15 * k, seesaw(n, 164)))
parts += [
    g("pop", 2.0, rect(76, 222, 208, 40, P, 11, LIME) + txt(180, 248, f"{TOTAL} silver", 19, LIME, weight=600)),
    cap(f"one pool alone: {ALONE['big']}", 2.4, y=284, color=MUT, fs=14),
]
figs["Cover"] = join(*parts)

# ---------- 2 one trade, three pools ----------
t_has, t_want, t_three, t_big, t_many, t_rate, t_which = (
    T(2, "one hundred gold", 0.8), T(2, "wants silver", 2.2), T(2, "Three pools", 5.0), T(2, "one big", 6.4),
    T(2, "Different exchanges", 8.4), T(2, "one silver for one gold", 11.0), T(2, "Which pool", 14.0))
parts = [
    g("up", t_has - 0.4, rect(12, 14, 112, 60, P, 10, LW) + txt(68, 38, "Alice", 14, LW, weight=600)),
    g("pop", t_has, txt(68, 62, f"{TRADE} gold", 17, LIME, weight=600)),
    g("fade", t_want, line("M132 44 H212 M202 36 L212 44 L202 52", LW, 3)),
    g("pop", t_want + 0.2, rect(224, 14, 124, 60, P, 10, MID) + txt(286, 38, "she wants", 12, MUT) + txt(286, 62, "silver", 17, LW, weight=600)),
]
for k, n in enumerate(NAMES):
    parts.append(g("up", t_three + 0.3 * k, seesaw(n)))
parts += [
    g("fade", t_three + 0.8, legend(132)),
    g("fade", t_many, txt(180, 104, "one pair, many pools", 14, LW, weight=600)),
    g("pop", t_rate, rect(84, 244, 192, 28, P, 14, LIME) + txt(180, 263, "start: 1 gold ≈ 1 silver", 13, LIME, weight=600)),
]
for k, n in enumerate(NAMES):
    parts.append(g("pop", t_which + 0.2 * k, txt(PX[n], PY - 44, "?", 22, CORAL, weight=600)))
parts.append(cap("which one should she use?", t_which, y=292, fs=14))
figs["ThreePools"] = join(*parts)

# ---------- 3 requirements ----------
t_out, t_fast, t_true, t_floor, t_most = (T(3, "pay out", 1.2), T(3, "well under a second", 3.6),
                                           T(3, "still be true", 6.0), T(3, "a floor", 9.4), T(3, "most silver", 12.6))


def need(y, title, sub, icon):
    return rect(14, y, 332, 58, P, 11, MID) + txt(72, y + 25, title, 15, LW, "start", 600) + txt(72, y + 45, sub, 13, MUT, "start") + icon(42, y + 29)


def clock(x, y):
    return circle(x, y, 17, G, LIME, 3) + line(f"M{x} {y - 10} V{y} L{x + 8} {y + 4}", LIME, 3)


def fresh(x, y):
    return circle(x, y, 17, G, LIME, 3) + tick(x - 1, y, LIME, 3.5)


def floor_icon(x, y):
    return line(f"M{x - 17} {y + 10} H{x + 17}", CORAL, 5) + line(f"M{x} {y - 14} V{y + 1} M{x - 7} {y - 6} L{x} {y + 2} L{x + 7} {y - 6}", LW, 3)


parts = [
    g("fade", t_out, txt(180, 26, "the quote: what a swap should pay out", 13, MUT)),
    g("up", t_fast, need(40, "fast", "well under one second", clock)),
    g("up", t_true, need(108, "still true", "when the swap runs", fresh)),
    g("up", t_floor, need(176, "a floor", "the worst Alice accepts", floor_icon)),
    g("pop", t_floor + 0.5, rect(14, 176, 332, 58, "none", 11, LIME, 3) + rect(236, 191, 100, 28, LIME, 8) + txt(286, 210, "matters most", 13, G, weight=600)),
    g("pop", t_most, rect(50, 248, 260, 38, LIME, 10) + txt(180, 273, "most silver, after all costs", 15, G, weight=600)),
]
figs["QuoteNeeds"] = join(*parts)

# ---------- 4 estimates ----------
t_q, t_p, t_all, t_block, t_inside, t_between, t_same = (
    T(4, "five hundred quotes", 1.6), T(4, "a hundred pools", 3.6), T(4, "fifty thousand", 5.6), T(4, "every twelve seconds", 8.4),
    T(4, "only inside blocks", 10.6), T(4, "Six thousand", 12.4), T(4, "same numbers", 14.6))
parts = [
    txt(180, 22, "made-up traffic", 13, MUT),
    g("up", t_q, box(20, 34, 140, 54, f"{QPS}", "quotes a second", fs=20)),
    g("fade", t_p - 0.1, txt(180, 69, "×", 22, LIME, weight=600)),
    g("up", t_p, box(200, 34, 140, 54, f"{PPQ}", "pools each", fs=20)),
    g("pop", t_all, rect(20, 100, 320, 38, CORAL, 9) + txt(180, 125, f"{READS:,} pool lookups a second", 16, INK, weight=600)),
    g("fade", t_block, line("M40 214 H320", MID, 4) + txt(180, 280, f"Ethereum: at most one block per {SLOT} seconds", 13, MUT)),
    g("pop", t_block, rect(16, 190, 48, 48, LW, 8) + txt(40, 219, "block", 13, G, weight=600)),
    g("pop", t_block + 0.6, rect(296, 190, 48, 48, LW, 8) + txt(320, 219, "block", 13, G, weight=600)),
    g("fade", t_inside, txt(40, 258, "pools change", 12, LW) + txt(320, 258, "pools change", 12, LW)),
]
for k in range(19):
    parts.append(g("pop", t_between + 0.09 * k, line(f"M{78 + 11.3 * k:g} 202 V226", LIME, 3)))
parts += [
    g("fade", t_between, txt(180, 184, f"{BETWEEN:,} quotes in between", 14, LIME, weight=600)),
    g("pop", t_same, txt(180, 162, "all read the same amounts", 14, LW, weight=600)),
]
figs["LookupLoad"] = join(*parts)

# ---------- 5 first design ----------
t_asks, t_node, t_works, t_best, t_gw = (T(5, "asks a router", 1.0), T(5, "asks a node", 3.0),
                                          T(5, "works out", 5.6), T(5, "whole trade", 8.0), T(5, "Part fifteen", 10.6))
parts = [
    g("up", 0.3, box(10, 16, 74, 50, "app", "Alice")),
    g("fade", t_asks, line("M88 41 H112 M104 34 L112 41 L104 48", LW, 2.5)),
    g("up", t_asks + 0.2, box(116, 16, 130, 50, "router", "gives the quote", fill=P, stroke=LW)),
    g("fade", t_node, line("M250 41 H274 M266 34 L274 41 L266 48", LW, 2.5) + line("M274 52 H250 M258 45 L250 52 L258 59", LW, 2.5)),
    g("up", t_node + 0.2, box(278, 16, 72, 50, "node", "holds pools")),
]
for k, n in enumerate(NAMES):
    parts.append(g("up", 0.5 + 0.15 * k, seesaw(n)))
    parts.append(g("pop", t_works + 0.35 * k, rect(PX[n] - 48, 116, 96, 26, P, 7, MID) + txt(PX[n], 134, f"pays {ALONE[n]}", 13, LW)))
parts += [
    g("pop", t_best, rect(PX["big"] - 48, 116, 96, 26, LIME, 7) + txt(PX["big"], 134, f"pays {ALONE['big']}", 13, G, weight=600)),
    g("fade", t_best, line("M150 70 C110 82 62 80 62 108 M54 100 L62 111 L70 100", LIME, 3)),
    g("fade", t_best + 0.3, txt(190, 97, f"all {TRADE} gold", 15, LIME, weight=600)),
    g("fade", t_gw, txt(314, 82, "part 15", 12, MUT)),
    cap("ask, compare, pick one", t_best + 1.0, y=270),
]
figs["AskNode"] = join(*parts)

# ---------- 6 one big trade tips the pool ----------
t_keeps, t_each, t_impact, t_start, t_pays = (T(6, "product", 0.8), T(6, "Each gold", 4.6), T(6, "price impact", 7.6),
                                               T(6, "starting rate", 9.0), T(6, "pays only", 12.6))
t_mev = T(6, "Solidity short", 2.6)
cy = 92


def big_beam(gold, silver, tilt=0):
    """A larger seesaw for the one card that looks at a single pool."""
    dy = tilt * 32 / 58
    out = line(f"M122 {cy + tilt:g} L238 {cy - tilt:g}", LW, 4.5)
    out += rect(119, cy + dy - 37, 56, 32, LW, 7) + txt(147, cy + dy - 16, gold, 15, G, weight=600)
    out += rect(185, cy - dy - 37, 56, 32, P, 7, LW) + txt(213, cy - dy - 16, silver, 15, LW, weight=600)
    return out


parts = [
    pivot(180, cy),
    swap(t_each, big_beam(RES["big"], RES["big"]), big_beam(AFTER_GOLD, AFTER_SILVER, 18)),
    g("fade", t_keeps, txt(12, 30, "gold × silver", 14, LW, "start", 600) + txt(12, 50, "never drops", 13, MUT, "start")),
    g("fade", t_mev, txt(348, 90, "Solidity: who sees", 12, MUT, "end") + txt(348, 105, "your transaction", 12, MUT, "end")),
    g("pop", t_each - 0.2, txt(70, 92, f"+{TRADE} gold", 15, LIME, "middle", 600)),
    g("fade", t_each, txt(12, 134, f"silver for each {BAR} gold", 13, MUT, "start")),
]
for k, v in enumerate(BARS):
    x = 14 + 68 * k
    h = (float(v) - 12) * 7.2
    parts.append(g("up", t_each + 0.45 * k, rect(x, 200 - h, 56, h, LW if k == 0 else CORAL, 5) + txt(x + 28, 218, v, 13, LW)))
parts += [
    g("pop", t_impact, txt(348, 134, "price impact", 14, CORAL, "end", 600)),
    g("fade", t_start, txt(14, 248, "at the starting rate", 13, MUT, "start") + txt(346, 248, FAIR, 15, LIME, "end", 600)),
    g("grow", t_start + 0.2, rect(14, 254, 332, 8, LIME, 4)),
    g("fade", t_pays, txt(14, 280, "the big pool pays", 13, MUT, "start") + txt(346, 280, ALONE["big"], 15, CORAL, "end", 600)),
    g("grow", t_pays + 0.2, rect(14, 286, 332 * float(ALONE["big"]) / float(FAIR), 8, CORAL, 4)),
]
figs["PoolTips"] = join(*parts)

# ---------- 8 keep the pools in memory ----------
t_dont, t_idx, t_reads, t_event, t_mem, t_toy, t_repl = (
    T(8, "Do not ask", 0.4), T(8, "An indexer", 2.0), T(8, "reads each new block", 3.8), T(8, "announces", 6.2),
    T(8, "keeps those", 9.4), T(8, "two hundred updates", 11.6), T(8, "replaced", 15.0))
parts = [
    g("up", t_reads - 0.5, box(10, 20, 84, 52, "new", "block", fill=P, stroke=LW)),
    g("fade", t_reads, line("M98 46 H122 M114 39 L122 46 L114 53", LW, 2.5)),
    g("up", t_idx, box(126, 20, 92, 52, "indexer", "part 16")),
    g("fade", t_mem - 0.3, line("M222 46 H244 M236 39 L244 46 L236 53", LW, 2.5)),
    g("up", t_mem - 0.3, rect(248, 12, 104, 112, P, 10, LIME) + txt(300, 30, "in memory", 12, MUT)),
]
for k, n in enumerate(NAMES):
    y = 40 + 26 * k
    parts.append(g("fade", t_mem + 0.25 * k, rect(254, y, 92, 22, G, 5) + txt(260, y + 16, n, 12, MUT, "start")
                   + txt(342, y + 16, RES[n], 13, LW, "end", 600)))
parts += [
    g("pop", t_event, rect(58, 90, 164, 30, LIME, 15) + txt(140, 110, "event: new amounts", 13, G, weight=600)),
    g("fade", t_event, line("M60 74 L90 88", LIME, 2.5)),
    g("fade", t_dont + 0.4, txt(14, 160, "asking the node every time", 13, MUT, "start")),
    g("grow", t_dont + 0.6, rect(14, 168, 332, 22, CORAL, 6)),
    g("fade", t_dont + 1.5, txt(340, 184, f"{READS:,} a second", 13, INK, "end", 600)),
    g("fade", t_toy, txt(14, 220, "updating from blocks", 13, MUT, "start")),
    g("grow", t_toy + 0.2, rect(14, 228, 10, 22, LIME, 4)),
    g("fade", t_toy + 0.5, txt(34, 244, f"{UPDATES} a second", 14, LIME, "start", 600)),
    g("up", t_repl, rect(14, 262, 332, 30, P, 8, MID, 2, True) + txt(180, 282, "block replaced? the indexer undoes it", 13, LW)),
]
figs["PoolMemory"] = join(*parts)

# ---------- 9 split the trade into slices ----------
t_cut, t_give, t_fill, t_next, t_ans, t_gets = (
    T(9, "a hundred slices", 1.2), T(9, "Give each slice", 3.0), T(9, "pool fills", 6.2), T(9, "next slice", 8.0),
    T(9, "fifty, thirty", 10.0), T(9, "ninety five", 12.0))
SY = 214
parts = [g("fade", t_cut, txt(180, 20, f"each dot here: {SLICE} gold", 13, MUT))]
for k, n in enumerate(NAMES):
    cx = PX[n]
    tipped = beam(cx, SY, HELD[n][0], HELD[n][1], 6)
    parts.append(g("up", 0.3 + 0.15 * k, pivot(cx, SY) + swap(t_ans + 0.3, beam(cx, SY, RES[n], RES[n]), tipped)
                   + txt(cx, SY + 37, f"{n} pool", 13, MUT)))
seen = {n: 0 for n in NAMES}
start, end = t_give + 0.3, max(t_ans - 0.4, t_give + 4.0)
for k, n in enumerate(ORDER):
    sx, sy = 81 + 22 * k, 40
    px, py = PX[n], SY - 46 - 19 * seen[n]
    seen[n] += 1
    when = start + (end - start) * k / (len(ORDER) - 1)
    parts.append(g("fade", t_cut + 0.05 * k, move(when, sx - px, sy - py, circle(px, py, 8, LIME))))
for n in NAMES:
    parts.append(g("pop", t_ans, rect(PX[n] + 14, SY - 74, 40, 28, P, 8, LIME) + txt(PX[n] + 34, SY - 55, SHARE[n], 16, LIME, weight=600)))
parts += [
    g("fade", t_gets - 0.3, txt(180, 273, "Alice gets", 13, MUT, "end") + txt(188, 273, f"{TOTAL} silver", 17, LIME, "start", 600)),
    g("fade", t_gets + 0.8, txt(180, 292, f"one pool alone: {ALONE['big']}", 12, MUT)),
]
t_real = T(9, "1inch", 17.0)
parts.append(g("fade", t_real, txt(180, 44 + 22, "1inch and Jupiter say they split too", 13, LW)))
figs["TradeSlices"] = join(*parts)

# ---------- 10 the copper detour ----------
t_third, t_buys, t_sells, t_pays, t_direct, t_gas, t_half, t_keep, t_about = (
    T(10, "third coin", 0.8), T(10, "buys copper", 2.6), T(10, "buys silver", 4.6), T(10, "pays almost", 6.6),
    T(10, "against", 8.0), T(10, "costs gas", 10.4), T(10, "half a silver", 12.2), T(10, "keeps four", 14.6),
    T(10, "four and a half", 16.4))
out_c, hops_c, net_c = SMALL["copper"]
out_d, hops_d, net_d = SMALL["big"]
parts = [
    g("up", 0.3, circle(46, 118, 34, LW) + txt(46, 116, SMALL_IN, 18, G, weight=600) + txt(46, 134, "gold", 12, G)),
    g("up", 0.5, circle(314, 118, 34, P, LW, 3) + txt(314, 123, "silver", 14, LW, weight=600)),
    g("pop", t_third, circle(180, 46, 32, P, LIME, 3) + txt(180, 51, "copper", 14, LIME, weight=600)),
    drawn("M70 93 L149 54", t_buys, LIME, 4),
    drawn("M211 54 L290 93", t_sells, LIME, 4),
    g("fade", t_direct - 0.4, line("M80 122 H280", LW, 4) + txt(180, 143, "direct: the big pool", 13, MUT)),
    g("pop", t_pays, txt(180, 102, f"detour pays {out_c}", 15, LIME, weight=600)),
    g("pop", t_direct + 0.3, txt(180, 164, f"direct pays {out_d}", 15, LW, weight=600)),
    g("pop", t_gas, rect(86, 42, 46, 24, CORAL, 8) + txt(109, 59, "gas", 13, INK, weight=600)),
    g("pop", t_gas + 0.3, rect(228, 42, 46, 24, CORAL, 8) + txt(251, 59, "gas", 13, INK, weight=600)),
    g("pop", t_gas + 0.6, rect(84, 111, 40, 22, CORAL, 7) + txt(104, 127, "gas", 12, INK, weight=600)),
    g("fade", t_half, txt(180, 190, f"made up: {GAS} silver of gas per pool", 13, MUT)),
    g("fade", t_half + 0.3, rect(14, 204, 332, 78, P, 10, MID)),
    g("up", t_keep, txt(28, 232, f"detour: {out_c} − 2 × {GAS}", 14, LW, "start") + txt(332, 232, f"= {net_c}", 17, CORAL, "end", 600)),
    g("up", t_about - 0.3, txt(28, 264, f"direct: {out_d} − {GAS}", 14, LW, "start") + txt(332, 264, f"= {net_d}", 17, LIME, "end", 600)),
    g("pop", t_about + 0.5, tick(248, 259)),
]
figs["CopperDetour"] = join(*parts)

# ---------- 11 small trades should stay simple ----------
t_price, t_five, t_fifty, t_hundred, t_less, t_tries, t_api = (
    T(11, "every extra pool", 1.0), T(11, "five gold", 3.4), T(11, "fifty", 5.2), T(11, "a hundred", 6.8),
    T(11, "adds less", 9.0), T(11, "several sets", 11.4), T(11, "quote service also", 15.0))
parts = [
    g("fade", 0.3, txt(20, 28, "trade", 13, MUT, "start") + txt(180, 28, "pools used", 13, MUT) + txt(340, 28, "after gas", 13, MUT, "end")),
]
for (size, n_pools, shares, _, after), t, y in zip(SIZES, (t_five, t_fifty, t_hundred), (40, 96, 152)):
    row = rect(10, y, 340, 48, P, 10, MID) + txt(22, y + 31, f"{size} gold", 15, LW, "start", 600)
    parts.append(g("up", t - 0.2, row))
    for k, name in enumerate(NAMES):
        x = 106 + 52 * k
        if k < n_pools:
            parts.append(g("pop", t + 0.15 * k, rect(x, y + 9, 46, 30, LIME, 7) + txt(x + 23, y + 29, shares[k], 14, G, weight=600)))
        else:
            parts.append(g("fade", t, rect(x, y + 9, 46, 30, G, 7, MID, 2, True)))
    parts.append(g("pop", t + 0.5, txt(340, y + 31, after, 15, LIME, "end", 600)))
parts += [
    g("fade", t_five - 0.4, txt(129, 215, "big", 12, MUT) + txt(181, 215, "middle", 12, MUT) + txt(233, 215, "small", 12, MUT)),
    g("fade", t_less, txt(180, 236, "copper: adds less than its gas", 13, CORAL, weight=600)),
    g("fade", t_tries, txt(180, 258, "try several sets of routes, keep the best", 13, LW)),
    g("fade", t_api, txt(180, 282, "Uniswap's API also counts transaction costs", 12, MUT)),
]
figs["PoolCount"] = join(*parts)

# ---------- 12 the floor and the deadline ----------
t_wait, t_two, t_min, t_half, t_outside, t_dead, t_one, t_short = (
    T(12, "while a swap waits", 0.8), T(12, "two limits", 2.6), T(12, "minimum amount", 4.0), T(12, "half a percent", 6.6),
    T(12, "outside price", 8.8), T(12, "a deadline", 11.4), T(12, "One router contract", 13.6), T(12, "falls short", 17.0))
parts = [
    g("fade", t_wait, txt(180, 24, f"the quote: {QUOTE} silver", 16, LW, weight=600)),
    g("up", t_min, rect(14, 38, 196, 54, P, 10, CORAL) + txt(112, 60, "minimum out", 13, MUT) + txt(112, 82, FLOOR, 19, CORAL, weight=600)),
    g("pop", t_half, txt(112, 110, f"quote minus {TOL}%", 13, MUT)),
    g("fade", t_outside, txt(112, 128, "check it against part 29's feed", 12, MUT)),
    g("up", t_dead, rect(222, 38, 124, 54, P, 10, CORAL) + txt(284, 60, "deadline", 13, MUT) + txt(284, 82, "then: no run", 14, LW, weight=600)),
    g("fade", t_one, rect(10, 140, 340, 104, P, 12, LW) + txt(180, 160, "one transaction", 13, LW, weight=600)),
]
for k, n in enumerate(NAMES):
    x = 22 + 110 * k
    parts.append(g("up", t_one + 0.3 + 0.25 * k, rect(x, 170, 96, 28, G, 7, MID) + txt(x + 48, 189, f"{n}: {LEGS[n]}", 12, LW)))
parts += [
    g("pop", t_one + 1.4, txt(180, 226, f"total ≥ {FLOOR} ?", 16, LIME, weight=600)),
    g("pop", t_short, rect(30, 254, 300, 34, CORAL, 9) + txt(180, 276, "short? all three legs are undone", 14, INK, weight=600)),
]
figs["QuoteFloor"] = join(*parts)

# ---------- 13 the walk ----------
t_ask, t_read, t_try, t_ans, t_shows, t_signs, t_swaps, t_adds, t_sends = (
    T(13, "asks for a quote", 0.6), T(13, "reads its table", 2.2), T(13, "tries the routes", 3.6), T(13, "answers", 5.0),
    T(13, "app shows", 8.0), T(13, "She signs", 10.2), T(13, "swaps all three", 11.6), T(13, "adds them up", 13.0),
    T(13, "sends her", 14.8))


def step(x, y, w, label, t, sub=None):
    base = g("fade", 0.3, box(x, y, w, 46, label, sub))
    return base + g("fade", t, rect(x, y, w, 46, "none", 9, LIME, 3))


parts = [
    step(10, 14, 92, "Alice's app", t_ask),
    step(134, 14, 92, "router", t_read),
    step(258, 14, 92, "table", t_read + 0.3, "in memory"),
    g("fade", t_ask, line("M104 30 H130 M122 23 L130 30 L122 37", LW, 2.5)),
    g("fade", t_read, line("M230 30 H254 M246 23 L254 30 L246 37", LW, 2.5)),
    g("fade", t_try, txt(180, 82, "tries the routes", 13, MUT)),
    g("pop", t_ans, rect(40, 92, 280, 34, P, 9, LIME) + txt(180, 114, f"{QUOTE} silver: {SHARE['big']} / {SHARE['middle']} / {SHARE['small']}", 15, LIME, weight=600)),
    g("fade", t_shows, txt(180, 146, f"at least {FLOOR}", 14, CORAL, weight=600)),
    g("up", t_signs, box(10, 160, 92, 40, "signed", fill=LIME, stroke=LIME, ink=G)),
    g("up", t_signs + 0.5, box(134, 160, 92, 40, "contract", fill=P, stroke=LW)),
    g("fade", t_signs + 0.4, line("M104 180 H130 M122 173 L130 180 L122 187", LW, 2.5)),
]
for k, n in enumerate(NAMES):
    x = PX[n]
    parts.append(g("fade", 0.4, box(x - 44, 224, 88, 34, f"{n} pool", fs=13)))
    parts.append(drawn(f"M{180 + (x - 180) * 0.25:g} 202 L{x} 222", t_swaps + 0.25 * k, LIME, 3))
    parts.append(g("pop", t_swaps + 0.5 + 0.25 * k, txt(x, 276, f"+{LEGS[n]}", 14, LIME, weight=600)))
parts += [
    g("pop", t_adds, rect(236, 160, 114, 40, P, 9, LIME) + txt(286, 185, f"{QUOTE} ok", 14, LW, weight=600) + tick(334, 180)),
    cap(f"silver arrives in Alice's wallet", t_sends, y=296, fs=14),
]
figs["SwapWalk"] = join(*parts)

# ---------- 14 the quote goes stale ----------
t_true, t_first, t_two, t_goes, t_forty, t_would, t_rev, t_gas, t_adv = (
    T(14, "was true", 0.6), T(14, "Bob's swap lands first", 2.6), T(14, "two gold", 4.8), T(14, "goes through", 7.4),
    T(14, "forty", 8.8), T(14, "she would get", 10.6), T(14, "reverts", 13.0), T(14, "pays the gas", 14.6),
    T(14, "Uniswap advises", 16.6))


def bx(v):
    return 118 + (float(v) - 90) * 30       # bars start at 90 silver


def bar(y, who, v, fill, t):
    out = txt(108, y + 17, who, 13, LW, "end", 600)
    out += g("grow", t + 0.1, rect(118, y, bx(v) - 118, 24, fill, 5))
    out += g("fade", t + 0.8, txt(124, y + 17, v, 14, G if fill != CORAL else INK, "start", 600))
    return g("fade", t, out)


parts = [
    g("pop", t_first, rect(110, 8, 140, 30, P, 9, LW) + txt(180, 28, "Bob swaps first", 13, LW, weight=600)),
    bar(66, "quoted", QUOTE, LW, t_true),
    bar(110, f"Bob sold {BOB[0][0]}", BOB[0][1], LIME, t_two),
    bar(154, f"Bob sold {BOB[1][0]}", BOB[1][1], CORAL, t_forty),
    g("fade", t_true + 0.9, line(f"M{bx(FLOOR):g} 58 V186", CORAL, 3, True) + txt(bx(FLOOR) - 4, 52, f"floor {FLOOR}", 13, CORAL, "end", 600)),
    g("pop", t_goes, tick(bx(BOB[0][1]) + 18, 122)),
    g("pop", t_rev, cross(bx(BOB[1][1]) + 22, 166, 7)),
    g("fade", t_true, txt(118, 200, "bars start at 90 silver", 12, MUT, "start")),
    g("up", t_gas, rect(92, 212, 176, 30, CORAL, 9) + txt(180, 232, "gas is still paid", 14, INK, weight=600)),
    g("up", t_adv, rect(14, 254, 332, 36, P, 9, LIME) + txt(180, 277, "quote over 30 seconds old? ask again", 14, LW, weight=600)),
]
figs["StaleQuote"] = join(*parts)

# ---------- 15 a loose floor invites Mallory ----------
loose, tight = ATTACK
t_five, t_buys, t_gets, t_back, t_half, t_only, t_push, t_rev, t_fits, t_less = (
    T(15, "five percent floor", 0.6), T(15, "buys first", 2.0), T(15, "gets only", 3.6), T(15, "sells back", 5.6),
    T(15, "half a percent", 8.4), T(15, "only buy", 9.8), T(15, "Push harder", 11.2), T(15, "swap reverts", 12.8),
    T(15, "small sandwich", 14.6), T(15, "less than its gas", 17.6))


def ax(v):
    return 20 + (float(v) - 94.2) * 370      # a close-up of Alice's result, around the floor


AY = 196
parts = [
    g("fade", t_five, txt(12, 20, f"floor {loose['tol'].replace('.0', '')}% under the quote: {loose['floor']}", 13, CORAL, "start", 600)),
    g("up", t_buys, box(10, 30, 104, 50, "Mallory buys", f"{loose['front']} gold", fill=CORAL, stroke=CORAL, ink=INK, sub_ink=INK, fs=13)),
    g("fade", t_gets - 0.4, line("M117 55 H126 M121 49 L127 55 L121 61", LW, 2.5)),
    g("up", t_gets, box(130, 30, 100, 50, "Alice swaps", f"gets {loose['alice']}", stroke=LW, fs=13)),
    g("fade", t_back - 0.4, line("M233 55 H242 M237 49 L243 55 L237 61", LW, 2.5)),
    g("up", t_back, box(246, 30, 104, 50, "Mallory sells", "back", fill=CORAL, stroke=CORAL, ink=INK, sub_ink=INK, fs=13)),
    g("pop", t_back + 0.8, txt(180, 101, f"Mallory: +{loose['gain']} gold before gas", 14, CORAL, weight=600)),
    g("fade", t_half, line("M12 114 H348", MID, 2) + txt(12, 136, f"floor {tight['tol']}% under the quote: {tight['floor']}", 13, LIME, "start", 600)),
    g("fade", t_half + 0.3, txt(12, 158, "what Alice gets", 12, MUT, "start") + line(f"M14 {AY} H346", MUT, 2)
      + line(f"M{ax(tight['floor']):g} {AY - 24} V{AY + 22}", CORAL, 3, True) + txt(ax(tight['floor']), AY + 38, "floor", 13, CORAL, weight=600)),
    g("pop", t_half + 0.7, circle(ax(QUOTE), AY, 8, MID, LW)),
    g("fade", t_half + 0.7, txt(ax(QUOTE), AY - 16, QUOTE, 13, LW, weight=600)),
    g("fade", t_only, move(t_only + 0.2, ax(QUOTE) - ax(tight['alice']), 0, circle(ax(tight['alice']), AY, 8, LIME))),
    g("fade", t_only + 0.7, txt(ax(tight['alice']) + 4, AY + 24, f"buys {tight['front']}: {tight['alice']}", 13, LIME, "start", 600)),
    g("fade", t_push, move(t_push + 0.3, ax(tight['alice']) - ax(PUSH[1]), 0, circle(ax(PUSH[1]), AY, 8, CORAL))),
    g("fade", t_push + 0.8, txt(ax(PUSH[1]) - 8, AY - 16, f"buys {PUSH[0]}: {PUSH[1]}", 13, CORAL, "middle", 600)),
    g("pop", t_rev, rect(20, AY + 48, 130, 28, P, 8, CORAL) + txt(85, AY + 67, "swap reverts", 13, CORAL, weight=600)),
    g("up", t_fits, rect(164, AY + 48, 184, 28, P, 8, MID) + txt(256, AY + 67, f"Mallory gains +{tight['gain']}", 13, LW, weight=600)),
    g("pop", t_less, rect(20, 276, 328, 22, LIME, 7) + txt(184, 292, f"gas on two swaps about {GAS_TWO}: not worth it", 13, G, weight=600)),
]
figs["LooseFloor"] = join(*parts)

# ---------- 16 more routes cost more ----------
t_more, t_long, t_moving, t_legs, t_relay, t_fb, t_skip, t_trust = (
    T(16, "more silver", 1.0), T(16, "takes longer", 2.4), T(16, "keep moving", 3.6), T(16, "More legs", 5.0),
    T(16, "private relay", 6.8), T(16, "Flashbots", 9.0), T(16, "will not revert", 11.6), T(16, "trust", 13.6))
parts = [
    g("up", t_more, box(10, 14, 78, 50, "more", "silver", fill=LIME, stroke=LIME, ink=G, sub_ink=G)),
    g("up", t_long, box(112, 14, 76, 50, "slower", "quote", stroke=CORAL)),
    g("up", t_moving, box(193, 14, 76, 50, "older", "amounts", stroke=CORAL)),
    g("up", t_legs, box(274, 14, 76, 50, "more", "gas", stroke=CORAL)),
    g("fade", 0.3, box(10, 140, 82, 44, "signed swap", fs=12) + box(268, 140, 82, 44, "block", "builder", fs=13)),
    g("fade", 0.6, line("M52 136 C90 80 270 80 309 136", CORAL, 3, True)
      + rect(108, 84, 144, 28, P, 8, CORAL) + txt(180, 103, "public: Mallory sees", 12, CORAL, weight=600)),
    drawn("M52 188 C90 244 270 244 309 188", t_relay, LIME, 4),
    g("pop", t_relay + 0.4, rect(118, 214, 124, 30, P, 8, LIME) + txt(180, 234, "private relay", 13, LIME, weight=600)),
    g("fade", t_fb, txt(180, 164, "hidden from sandwich bots,", 12, LW) + txt(180, 180, "says Flashbots", 12, LW)),
    g("fade", t_skip, txt(180, 266, "included only if it will not revert", 13, MUT)),
    cap("the catch: now you trust the relay", t_trust, y=292, color=CORAL, fs=14),
]
figs["MoreRoutes"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures", "(timed)" if CARDS else "(placeholder timings)")
