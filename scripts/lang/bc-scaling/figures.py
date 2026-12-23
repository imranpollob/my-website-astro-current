"""Generate the bc-scaling short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-scaling/figures.py src/components/shorts/figures/bc-scaling
Every count and rate comes from sims/*.out, which scripts/lang/check.py compares with real runs.
Animation timings come from the narration's word timings in public/shorts/bc-scaling/audio/manifest.json;
without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-scaling"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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


THR, CATCH, CROWD = read("throughput.out"), read("catchup.out"), read("crowd.out")
STALE, BIG, STUDY, HW = read("stale.out"), read("big.out"), read("study.out"), read("hardware.out")

TB = {int(s): float(t) for s, t in find(THR, r"block (\d+) MB every 12 s blocks_per_year \d+ terabytes_per_year ([\d.]+)")}
TIMES10 = int(find(THR, r"size 10 interval 600 tps [\d.]+ times (\d+)")[0][0])
GAPS = {int(k): [float(x) for x in v.split()] for k, _, v in find(CATCH, r"times (\d+) speed ([\d.]+) gaps (.+)")}
SPEEDS = {int(k): float(s) for k, s, _ in find(CATCH, r"times (\d+) speed ([\d.]+) gaps (.+)")}
CAUGHT = float(find(CATCH, r"small caught up in days ([\d.]+)")[0][0])
UP = [int(x) for x in find(CROWD, r"speeds (.+)")[0][0].split()]
KEEP = [(int(mb), int(need), int(n), int(total)) for mb, need, n, total in find(CROWD, r"block (\d+) MB needs (\d+) Mbps keeping_up (\d+) of (\d+)")]
BY = {int(i): float(p) for i, p in find(STALE, r"interval (\d+) delay [\d.]+ blocks \d+ stale \d+ percent ([\d.]+)")}
DELAY = int(find(STALE, r"interval \d+ delay (\d+) blocks .*")[0][0])
(BIG_SHARE, BIG_CHAIN), = [(int(a), float(b)) for a, b in find(BIG, r"big share (\d+) stale_percent [\d.]+ chain_percent ([\d.]+)")]
(SMALL_SHARE, SMALL_CHAIN), = [(int(a), float(b)) for a, b in find(BIG, r"small share (\d+) stale_percent [\d.]+ chain_percent ([\d.]+)")]
(BIG_EVERY, BIG_LATE), = [(int(a), int(b)) for a, b in find(BIG, r"interval (\d+) delay (\d+) blocks \d+")]
BLOCK_EVERY = int(find(THR, r"block \d+ MB every (\d+) s .*")[0][0])
LIM = {int(p): int(m) for p, m, _ in find(STUDY, r"percent (\d+) limit_mb (\d+) rate_kbps (\d+)")}
TPS4 = int(find(STUDY, r"tps_at_4mb (\d+) interval \d+")[0][0])
(ETH_RAM, ETH_NET), = [(int(a), int(b)) for a, b in find(HW, r"ethereum ram_gb (\d+) down_mbit (\d+)")]
(SOL_RAM, SOL_NET), = [(int(a), int(b)) for a, b in find(HW, r"solana ram_gb (\d+) down_mbit (\d+)")]
assert TIMES10 == 10 and [k[2] for k in KEEP] == [35, 16, 3] and [k[0] for k in KEEP] == [1, 4, 16]
assert [round(BY[i]) for i in (12, 4)] == [13, 30] and BY[600] < 1 and DELAY == 2
assert 34.5 <= BIG_CHAIN < 35 and LIM == {90: 4, 50: 38} and TPS4 == 27
assert (ETH_RAM, ETH_NET, SOL_RAM, SOL_NET) == (64, 50, 256, 2000)


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    return g("out", t, old) + g("fade", t + 0.25, new)


def move(t_show, t_move, dx, dy, inner):
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5, s=1.0):
    return line(f"M{x - 7 * s:g} {y:g} L{x - 2 * s:g} {y + 6 * s:g} L{x + 8 * s:g} {y - 7 * s:g}", color, w)


def pc(x, y, w, color, fill=P):
    """A little computer: a screen on a stand. (x, y) is its top left."""
    h = w * 0.66
    return (rect(x, y, w, h, fill, 3, color, 2)
            + line(f"M{x + w / 2:g} {y + h:g} v{w * 0.14:g} M{x + w * 0.3:g} {y + h + w * 0.14:g} h{w * 0.4:g}", color, 2))


def envelope(x, y, w=26, fill=LW, ink=G):
    h = w * 0.66
    return rect(x, y, w, h, fill, 3) + line(f"M{x + 2:g} {y + 2:g} L{x + w / 2:g} {y + h * 0.6:g} L{x + w - 2:g} {y + 2:g}", ink, 1.6)


def server(x, y, color=LIME):
    out = rect(x, y, 54, 58, P, 6, color, 2.5)
    for i in range(3):
        out += rect(x + 8, y + 9 + 15 * i, 30, 7, MID, 2) + circle(x + 45, y + 12.5 + 15 * i, 2.5, color)
    return out


figs = {}


def both(*parts):
    return "\n".join(parts)


# ---------- 1 cover ----------
def cover():
    ring = [(34, 62), (296, 62), (22, 138), (308, 138), (34, 214), (296, 214), (112, 26), (218, 26)]
    lost = {0, 2, 3, 5, 7}
    parts = []
    for i, (x, y) in enumerate(ring):
        parts.append(g("pop", 0.1 + 0.05 * i, pc(x, y, 32, LIME)))
    for k, i in enumerate(sorted(lost)):
        x, y = ring[i]
        parts.append(g("pop", 1.4 + 0.2 * k, pc(x, y, 32, MID) + cross(x + 16, y + 11, 7)))
    parts.append(g("fade", 0.2, rect(132, 110, 96, 76, P, 10, MID, 2, True)))
    parts.append(g("pop", 0.7, rect(82, 80, 196, 140, LW, 14) + bold(180, 112, "bigger block", 18, G)
                   + "".join(rect(102 + 34 * c, 128 + 26 * r, 26, 18, G, 3) for c in range(5) for r in range(3))))
    parts.append(cap("Who can still keep up?", 2.4, y=272, fs=17))
    return both(*parts)


figs["Cover"] = cover()


# ---------- 2 blocks are full ----------
def full():
    t_wait, t_full, t_room, t_bob, t_ten, t_fix = (T(2, "still waiting", 0.8), T(2, "blocks are full", 2.0), T(2, "A chain's room", 3.6),
                                                  T(2, "So Bob says", 7.0), T(2, "ten times bigger", 8.6), T(2, "Does that", 10.4))
    parts = [g("fade", 0.1, bold(58, 24, "waiting", 13, MUT))]
    for i in range(5):
        parts.append(g("up", 0.15 + 0.1 * i, envelope(14 + 6 * (i % 2), 40 + 30 * i, 30, MID, MUT)))
    parts.append(g("up", t_wait - 0.3, envelope(66, 98, 40, LW, G) + bold(86, 140, "Alice", 13, LW)))
    parts.append(g("pop", t_full - 0.4, rect(140, 46, 84, 110, P, 10, LW, 2.5)))
    for i in range(12):
        parts.append(g("pop", t_full + 0.05 * i, envelope(147 + 24 * (i % 3), 58 + 23 * (i // 3), 22)))
    parts.append(g("fade", t_full, bold(182, 32, "block: full", 14, LW)))
    parts.append(g("up", t_room, rect(8, 196, 344, 38, P, 10, MID) + bold(180, 221, "room = block size ÷ block time", 15, LIME)))
    # Bob's ten times block
    parts.append(g("fade", t_bob, rect(238, 46, 114, 110, "none", 10, MID, 2, True) + bold(295, 32, "Bob's block", 13, MUT)))
    for i in range(30):
        parts.append(g("pop", t_ten + 0.03 * i, rect(245 + 17.5 * (i % 6), 56 + 19 * (i // 6), 13, 13, LIME, 2)))
    parts.append(g("pop", t_ten + 0.3, rect(262, 160, 66, 26, G, 8, LIME) + bold(295, 178, f"× {TIMES10}", 16, LIME)))
    parts.append(cap("Does that fix it?", t_fix, y=270, fs=17))
    return both(*parts)


figs["BlocksFull"] = full()


# ---------- 4 every node redoes every payment ----------
def redo():
    t_runs, t_split, t_all, t_add, t_limit = (T(4, "runs each payment", 1.2), T(4, "not split", 3.4), T(4, "Every computer", 6.2),
                                              T(4, "adding computers", 8.0), T(4, "The limit", 9.6))
    parts = [g("fade", 0.2, bold(180, 22, "1,000 payments", 16, LW))]
    xs = (14, 101, 188, 275)

    def node(i, d, name):
        x = xs[i]
        out = rect(x, 66, 72, 134, P, 10, LIME, 2) + bold(x + 36, 86, name, 13, LW)
        for r in range(5):
            out += rect(x + 10, 98 + 20 * r, 40, 12, MID, 3)
        return g("up", d, out)

    for i in range(3):
        parts.append(node(i, 0.2 + 0.15 * i, f"node {i + 1}"))
    # the tempting idea, then struck out
    share = "".join(bold(xs[i] + 36, 47, "a third", 13, MUT) for i in range(3))
    parts.append(during(t_split, t_all, share + g("pop", t_split + 0.6, "".join(cross(xs[i] + 36, 43, 9) for i in range(3)))))
    parts.append(g("fade", t_all + 0.25, "".join(bold(xs[i] + 36, 47, "all 1,000", 13, LIME) for i in range(3))))
    for r in range(5):
        for i in range(3):
            d = t_all + 0.1 + 0.24 * r
            parts.append(g("pop", d, rect(xs[i] + 10, 98 + 20 * r, 40, 12, LIME, 3) + tick(xs[i] + 60, 104 + 20 * r, LIME, 2.5, 0.6)))
    fourth = node(3, t_add, "node 4")
    parts.append(fourth)
    parts.append(g("fade", t_add + 0.6, bold(xs[3] + 36, 47, "all 1,000", 13, LIME)))
    for r in range(5):
        parts.append(g("pop", t_add + 0.7 + 0.16 * r, rect(xs[3] + 10, 98 + 20 * r, 40, 12, LIME, 3) + tick(xs[3] + 60, 104 + 20 * r, LIME, 2.5, 0.6)))
    parts.append(g("up", t_add + 1.4, bold(180, 232, "4 computers, still 1,000 payments", 15, LW)))
    parts.append(cap("one ordinary computer sets the limit", t_limit, y=272, fs=15))
    return both(*parts)


figs["RedoEverything"] = redo()


# ---------- 5 three bills ----------
def bills():
    t_dl, t_run, t_keep, t_one, t_byte, t_ten = (T(5, "download", 1.0), T(5, "run it", 2.4), T(5, "keep it", 3.6),
                                                 T(5, "one megabyte", 7.2), T(5, "Keep every", 9.4), T(5, "At ten", 12.0))
    parts = []
    items = [(8, "bandwidth", "download", t_dl), (128, "processing", "run", t_run), (248, "disk", "keep", t_keep)]
    for x, name, verb, d in items:
        parts.append(g("up", d, rect(x, 14, 104, 96, P, 10, LIME, 2) + bold(x + 52, 36, verb, 15, LW) + txt(x + 52, 98, name, 13, MUT)))
    parts.append(g("pop", t_dl + 0.2, line("M60 48 V74 M50 66 L60 76 L70 66", LIME, 4)))
    parts.append(g("pop", t_run + 0.2, rect(164, 48, 32, 32, "none", 6, LIME, 3) + rect(173, 57, 14, 14, LIME, 2)
                   + line("M170 42 v6 M180 42 v6 M190 42 v6 M170 80 v6 M180 80 v6 M190 80 v6", LIME, 2)))
    parts.append(g("pop", t_keep + 0.2, rect(280, 46, 40, 14, LIME, 7) + rect(280, 52, 40, 24, LIME, 3) + rect(280, 70, 40, 12, LIME, 6)
                   + line("M282 61 h36 M282 71 h36", G, 2)))
    wmax = 232.0
    w1, w10 = wmax * TB[1] / TB[10], wmax
    parts.append(g("fade", t_one, bold(12, 134, f"one block every {BLOCK_EVERY} s, every byte kept", 13, MUT, "start")))
    parts.append(g("fade", t_one, bold(12, 166, "1 MB", 14, LW, "start")))
    parts.append(g("grow", t_byte, rect(58, 150, w1, 24, LIME, 5)))
    parts.append(g("fade", t_byte + 0.7, bold(58 + w1 + 8, 167, f"{TB[1]:.1f} TB a year", 14, LIME, "start")))
    parts.append(g("fade", t_ten, bold(12, 214, "10 MB", 14, LW, "start")))
    parts.append(g("grow", t_ten + 0.2, rect(58, 198, w10, 24, CORAL, 5)))
    parts.append(g("fade", t_ten + 0.9, bold(58 + w10 - 8, 215, f"{TB[10]:.1f} TB a year", 14, INK, "end")))
    parts.append(cap("every node pays all three", t_ten + 1.5, y=270))
    return both(*parts)


figs["ThreeBills"] = bills()


# ---------- 6 a newcomer must catch up ----------
def catch_up():
    t_replay, t_new, t_five, t_takes, t_heavy, t_half, t_never = (T(6, "replay", 1.4), T(6, "new ones", 3.0), T(6, "five days of history", 5.0),
                                                                  T(6, "takes five days", 7.0), T(6, "ten times heavier", 9.2),
                                                                  T(6, "half a day", 11.0), T(6, "never catches", 12.6))
    x0, x1, y0, y1 = 54, 312, 214, 44           # axes: days 0..5 across, days behind 0..24 up
    top = 24.0
    xx = lambda d: x0 + (x1 - x0) * d / 5
    yy = lambda v: y0 - (y0 - y1) * v / top
    parts = [g("fade", 0.2, line(f"M{x0} {y1 - 6} V{y0} H{x1 + 12}", MUT, 2) + txt(x0 - 6, y1 - 14, "days behind", 12, MUT, "start")
                 + "".join(txt(x0 - 10, yy(v) + 4, str(v), 12, MUT, "end") for v in (0, 10, 20))
                 + "".join(txt(xx(d), y0 + 17, str(d), 12, MUT) for d in range(6))
                 + txt(xx(2.5), y0 + 34, "days of replaying", 12, MUT))]
    parts.append(g("pop", t_replay - 0.4, circle(xx(0), yy(GAPS[1][0]), 6, LW)))
    parts.append(g("fade", t_new, txt(x0 + 10, yy(GAPS[1][0]) - 27, f"start: {GAPS[1][0]:.0f} behind", 12, LW, "start")))
    small = "M" + " L".join(f"{xx(d):g} {yy(v):g}" for d, v in enumerate(GAPS[1]))
    big = "M" + " L".join(f"{xx(d):g} {yy(v):g}" for d, v in enumerate(GAPS[10]))
    parts.append(drawn(small, t_five, LIME, 4))
    parts.append("".join(g("pop", t_five + 0.25 + 0.25 * d, circle(xx(d), yy(v), 4.5, LIME)) for d, v in enumerate(GAPS[1]) if d))
    parts.append(g("fade", t_five + 0.6, bold(xx(3), yy(GAPS[1][3]) - 10, f"{SPEEDS[1]:.0f}× speed", 13, LIME, "start")))
    parts.append(g("pop", t_takes, bold(xx(5) + 4, yy(0) - 46, "caught up", 13, LIME, "end")))
    parts.append(drawn(big, t_heavy, CORAL, 4))
    parts.append("".join(g("pop", t_heavy + 0.25 + 0.25 * d, circle(xx(d), yy(v), 4.5, CORAL)) for d, v in enumerate(GAPS[10]) if d))
    parts.append(g("fade", t_half, bold(xx(3.4), yy(GAPS[10][3]) + 20, f"10× block: {SPEEDS[10]:g}× speed", 13, CORAL)))
    parts.append(cap("falls further behind", t_never, y=282, color=CORAL))
    return both(*parts)


figs["CatchUp"] = catch_up()


# ---------- 7 some computers drop out ----------
def drop_out():
    t_toy, t_one, t_four, t_sixteen, t_rest = (T(7, "sixty home", 0.6), T(7, "one megabyte", 4.0), T(7, "four megabytes", 7.0),
                                              T(7, "At sixteen", 9.6), T(7, "Everyone else", 11.4))
    pos = [(11 + 34 * (i % 10), 58 + 33 * (i // 10)) for i in range(60)]
    parts = [g("fade", 0.1, txt(180, 280, "toy: made-up upload speeds", 12, MUT))]
    for i, (x, y) in enumerate(pos):
        parts.append(g("fade", t_toy + 0.015 * i, pc(x, y, 26, LIME)))
    gone = set()
    for (mb, need, n, total), d in zip(KEEP, (t_one, t_four, t_sixteen)):
        newly = [i for i in range(60) if UP[i] < need and i not in gone]
        assert 60 - len(gone) - len(newly) == n
        for k, i in enumerate(newly):
            x, y = pos[i]
            parts.append(g("pop", d + 0.6 + 0.025 * k, rect(x - 2, y - 2, 30, 26, G, 2) + pc(x, y, 26, MID)))
        gone |= set(newly)

    def head(mb, n, color):
        return bold(14, 32, f"block: {mb} MB", 16, LW, "start") + bold(346, 32, f"{n} of {len(UP)} keep up", 16, color, "end")

    parts.append(during(t_toy, t_one, bold(14, 32, f"{len(UP)} home computers", 16, LW, "start")))
    parts.append(during(t_one, t_four, head(KEEP[0][0], KEEP[0][2], LIME)))
    parts.append(during(t_four + 0.25, t_sixteen, head(KEEP[1][0], KEEP[1][2], LIME)))
    parts.append(g("fade", t_sixteen + 0.3, head(KEEP[2][0], KEEP[2][2], CORAL)))
    parts.append(g("fade", t_rest, bold(180, 263, "the rest cannot check for themselves", 14, CORAL)))
    return both(*parts)


figs["DropOut"] = drop_out()


# ---------- 8 a study drew a line ----------
def study():
    t_slow, t_2016, t_ten, t_four, t_ninety, t_tps, t_half, t_38 = (
        T(8, "take longer", 0.8), T(8, "twenty sixteen", 3.0), T(8, "every ten minutes", 6.0), T(8, "four megabytes", 8.0),
        T(8, "ninety percent", 9.4), T(8, "twenty seven", 12.0), T(8, "only half", 14.0), T(8, "thirty eight", 16.0))
    x0, x1 = 24, 336
    xx = lambda mb: x0 + (x1 - x0) * mb / 40
    parts = [g("fade", 0.1, line(f"M{x0} 70 H{x1}", MUT, 3) + "".join(line(f"M{xx(v):g} 64 V76", MUT, 2) + txt(xx(v), 94, f"{v} MB", 12, MUT) for v in (0, 10, 20, 30, 40)))]
    # a small and a big block travel: the big one arrives later
    parts.append(during(t_slow, t_2016, txt(x0, 20, "small block", 12, LW, "start") + move(t_slow, t_slow + 0.2, -140, 0, rect(250, 12, 12, 12, LIME, 3))))
    parts.append(during(t_slow, t_2016, txt(x0, 48, "big block", 12, LW, "start") + move(t_slow, t_slow + 1.2, -140, 0, rect(244, 34, 28, 22, CORAL, 4))))
    parts.append(g("fade", t_2016, bold(180, 24, "2016 paper: Bitcoin, a block every 10 min", 13, LW)))
    parts.append(g("drop", t_four, g("fade", t_four, line(f"M{xx(LIM[90]):g} 70 V48", LIME, 3) + rect(xx(LIM[90]) - 8, 32, 58, 20, LIME, 5) + bold(xx(LIM[90]) + 21, 47, f"{LIM[90]} MB", 13, G))))
    parts.append(g("drop", t_38, g("fade", t_38, line(f"M{xx(LIM[50]):g} 70 V48", CORAL, 3) + rect(xx(LIM[50]) - 52, 32, 62, 20, CORAL, 5) + bold(xx(LIM[50]) - 21, 47, f"{LIM[50]} MB", 13, INK))))
    pos = [(20 + 34 * i, 124) for i in range(10)]
    parts.append(g("fade", t_2016 + 0.4, "".join(pc(x, y, 26, MUT) for x, y in pos) + txt(180, 170, "ten nodes of the network", 12, MUT)))
    nine = "".join(pc(x, y, 26, LIME) for x, y in pos[:9]) + pc(*pos[9], 26, CORAL)
    parts.append(during(t_ninety, t_half, nine + bold(180, 196, "9 in 10 receive it in time", 15, LIME)))
    half = "".join(pc(x, y, 26, LIME) for x, y in pos[:5]) + "".join(pc(x, y, 26, CORAL) for x, y in pos[5:])
    parts.append(g("fade", t_half + 0.3, half + bold(180, 196, f"at {LIM[50]} MB: only 5 in 10 keep up", 15, CORAL)))
    parts.append(g("up", t_tps, rect(34, 214, 292, 36, P, 10, LIME) + bold(180, 237, f"{LIM[90]} MB allows {TPS4} payments a second", 14, LIME)))
    parts.append(cap("a bigger limit costs nodes", t_38 + 0.6, y=282, fs=14))
    return both(*parts)


figs["StudyLine"] = study()


# ---------- 9 fewer checkers ----------
def fewer():
    t_bad, t_many, t_rej, t_only, t_word = (T(9, "breaks the rules", 1.4), T(9, "many people", 4.4), T(9, "nodes reject", 6.0),
                                           T(9, "only the big", 8.2), T(9, "take their word", 10.6))
    parts = [g("fade", 0.2, rect(8, 66, 168, 190, P, 12, MID) + bold(92, 88, "many run nodes", 14, LW)),
             g("fade", 0.3, rect(184, 66, 168, 190, P, 12, MID) + bold(268, 88, "only big ones", 14, LW))]
    parts.append(g("pop", t_bad, rect(96, 10, 168, 42, CORAL, 10) + bold(180, 36, "block: coins from nowhere", 13, INK)))
    left = [(22 + 52 * (i % 3), 104 + 40 * (i // 3)) for i in range(9)]
    for i, (x, y) in enumerate(left):
        parts.append(g("pop", t_many + 0.08 * i, pc(x, y, 34, LIME)))
        parts.append(g("pop", t_rej + 0.1 * i, cross(x + 17, y + 11.5, 6.5)))
    parts.append(g("fade", t_rej + 1.0, bold(92, 244, "rejected", 15, CORAL)))
    for i in range(3):
        parts.append(g("pop", t_only + 0.2 * i, pc(192 + 53 * i, 104, 44, LW)))
        parts.append(g("pop", t_only + 1.0 + 0.2 * i, tick(214 + 53 * i, 119, LIME, 4)))
    people = [(204 + 26 * i, 196) for i in range(6)]
    parts.append(g("fade", t_word - 0.8, "".join(circle(x, y - 14, 6, MUT) + rect(x - 8, y - 6, 16, 18, MUT, 6) for x, y in people)))
    parts.append(g("fade", t_word, line("M268 150 V166", LW, 2, True) + bold(268, 244, "“trust us”", 15, LW)))
    parts.append(cap("your node is your check", t_word + 0.8, y=285))
    return both(*parts)


figs["FewerCheckers"] = fewer()


# ---------- 10 faster blocks waste work ----------
def faster():
    t_turn, t_news, t_two, t_ten, t_twelve, t_four = (T(10, "shorten", 1.0), T(10, "News still", 2.6), T(10, "two miners", 5.0),
                                                     T(10, "every ten minutes", 8.6), T(10, "Every twelve", 11.0), T(10, "Every four", 13.0))
    parts = [g("fade", 0.1, rect(8, 8, 344, 86, P, 10, MID))]
    parts.append(g("pop", 0.2, rect(20, 36, 52, 32, LW, 6) + bold(46, 57, "5", 14, G)))
    parts.append(g("pop", t_two, line("M72 52 L108 34", LIME, 3) + rect(108, 18, 52, 30, LIME, 6) + bold(134, 38, "A", 14, G)))
    parts.append(g("pop", t_two + 0.3, line("M72 52 L108 70", CORAL, 3) + rect(108, 56, 52, 30, CORAL, 6) + bold(134, 76, "B", 14, INK)))
    parts.append(g("fade", t_two + 1.2, line("M160 33 H190", LIME, 3) + rect(190, 18, 52, 30, LIME, 6) + bold(216, 38, "6", 14, G)))
    parts.append(g("pop", t_two + 1.7, cross(134, 71, 12, P, 4) + bold(172, 77, "stale", 14, CORAL, "start")))
    parts.append(g("fade", T(10, "news takes two", 6.0), bold(344, 30, f"news: {DELAY} s", 13, LW, "end") + txt(344, 46, "toy mining chain", 12, MUT, "end")))
    # first, the other knob: the same stretch of time holds more blocks
    spaced = bold(12, 130, "slow blocks", 13, MUT, "start") + "".join(rect(12 + 150 * i, 140, 30, 22, LW, 4) for i in range(3))
    packed = bold(12, 196, "fast blocks", 13, LIME, "start") + "".join(
        g("pop", t_turn + 0.3 + 0.12 * i, rect(12 + 37.5 * i, 206, 30, 22, LIME, 4)) for i in range(9))
    parts.append(during(0.3, t_two, spaced))
    parts.append(during(t_turn, t_two, packed))
    rows = [(600, "every 10 min", t_ten, 128), (12, "every 12 s", t_twelve, 170), (4, "every 4 s", t_four, 212)]
    parts.append(g("fade", t_ten - 0.6, bold(12, 115, "blocks that go stale", 13, MUT, "start")))
    for i, name, d, y in rows:
        w = max(BY[i] / 35 * 190, 4)
        color = LIME if BY[i] < 1 else CORAL
        parts.append(g("fade", d - 0.2, bold(12, y + 16, name, 13, LW, "start")))
        parts.append(g("grow", d, rect(108, y, w, 24, color, 4)))
        label = f"{BY[i]:.1f}%" if BY[i] < 1 else f"{BY[i]:.0f}%"
        parts.append(g("fade", d + 0.6, bold(108 + w + 8, y + 17, label, 15, color, "start")))
    parts.append(cap("less time to spread, more waste", t_four + 1.0, y=278, fs=15))
    return both(*parts)


figs["FasterWaste"] = faster()


# ---------- 11 stale blocks favour the big ----------
def big_pool():
    t_hears, t_less, t_four, t_thirty, t_earns, t_pull = (T(11, "hears its own", 0.8), T(11, "wastes less", 2.8), T(11, "every four seconds", 4.8),
                                                         T(11, "thirty percent", 7.6), T(11, "earns almost", 9.0), T(11, "That pulls", 11.6))
    base, scale = 220, 4.2                  # pixels per percent
    parts = [g("fade", 0.1, line(f"M14 {base} H346", MUT, 2) + bold(96, base + 20, "big pool", 14, LW) + bold(266, base + 20, "small pool", 14, LW))]

    def bar(x, pct, d, color, label, ink=LW):
        h = pct * scale
        return g("up", d, rect(x, base - h, 58, h, color, 5) + bold(x + 29, base - h - 8, label, 14, color))

    parts.append(bar(34, BIG_SHARE, t_thirty, MUT, f"{BIG_SHARE}%"))
    parts.append(bar(100, BIG_CHAIN, t_earns, LIME, f"{BIG_CHAIN:.1f}%"))
    parts.append(bar(204, SMALL_SHARE, t_thirty + 0.3, MUT, f"{SMALL_SHARE}%"))
    parts.append(bar(270, SMALL_CHAIN, t_earns + 0.4, CORAL, f"{SMALL_CHAIN:.1f}%"))
    parts.append(g("fade", t_thirty, rect(34, 16, 12, 12, MUT, 2) + txt(52, 27, "share of mining power", 13, MUT, "start")))
    parts.append(g("fade", t_earns, rect(34, 36, 12, 12, LIME, 2) + rect(48, 36, 12, 12, CORAL, 2) + txt(66, 47, "share of blocks in the chain", 13, MUT, "start")))
    parts.append(during(t_hears, t_thirty, g("pop", t_hears, pc(70, 100, 52, LIME) + bold(96, 160, "own blocks: instant", 13, LIME))))
    parts.append(during(t_hears + 0.5, t_thirty, g("pop", t_hears + 0.5, pc(240, 100, 52, CORAL) + bold(266, 160, f"others: {BIG_LATE} s late", 13, CORAL))))
    parts.append(g("fade", t_less, during(t_less, t_thirty, bold(180, 192, "stale: less for big, more for small", 14, LW))))
    parts.append(g("fade", t_four, txt(340, 70, f"block every {BIG_EVERY} s", 12, MUT, "end")))
    parts.append(cap("pulls miners into big pools", t_pull, y=276, color=CORAL))
    return both(*parts)


figs["BigPool"] = big_pool()

# ---------- the triangle ----------
TOP, LEFT, RIGHT = (180, 46), (62, 214), (298, 214)


def mid_of(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def edges():
    return line(f"M{TOP[0]} {TOP[1]} L{LEFT[0]} {LEFT[1]} L{RIGHT[0]} {RIGHT[1]} Z", MID, 4)


def corner(pt, name, color, ink, anchor="middle"):
    x, y = pt
    ty = y - 24 if pt == TOP else y + 34
    return circle(x, y, 15, color) + bold(x, ty, name, 14, color if color != MID else MUT, anchor)


# ---------- 12 three wishes ----------
def wishes():
    t_call, t_handle, t_nogroup, t_survive, t_names, t_two = (T(12, "scalability trilemma", 1.2), T(12, "handle more", 3.6), T(12, "no small group", 6.0),
                                                              T(12, "survive", 8.4), T(12, "Those are", 10.4), T(12, "you get two", 13.6))
    parts = [g("fade", t_call, edges())]
    for pt, short, long_, d in ((TOP, "scale", "scalability", t_handle), (LEFT, "no bosses", "decentralization", t_nogroup),
                                (RIGHT, "hard to attack", "security", t_survive)):
        x, y = pt
        ty = y - 24 if pt == TOP else y + 34
        parts.append(g("pop", d, circle(x, y, 15, LIME)))
        parts.append(during(d, t_names + 0.3 * [TOP, LEFT, RIGHT].index(pt), bold(x, ty, short, 14, LW)))
        parts.append(g("fade", t_names + 0.3 * [TOP, LEFT, RIGHT].index(pt) + 0.25, bold(x, ty, long_, 14, LIME)))
    mx, my = mid_of(LEFT, RIGHT)
    parts.append(g("pop", t_two, line(f"M{LEFT[0] + 15} {LEFT[1]} H{RIGHT[0] - 15}", LW, 6) + circle(mx, my, 11, LW)))
    parts.append(g("fade", t_two + 0.3, bold(180, 150, "simple designs:", 14, LW) + bold(180, 170, "pick two", 18, LIME)))
    return both(*parts)


figs["ThreeWishes"] = wishes()


# ---------- 13 which corner is left out ----------
def corners():
    t_btc, t_dec, t_few, t_scales, t_many, t_attack = (T(13, "Bitcoin has", 0.6), T(13, "That is", 3.0), T(13, "A chain run", 5.6),
                                                       T(13, "scales and stays", 7.6), T(13, "Many small", 10.4), T(13, "attackers can", 13.0))
    parts = [edges()]
    for pt, name in ((TOP, "scalability"), (LEFT, "decentralization"), (RIGHT, "security")):
        x, y = pt
        ty = y - 24 if pt == TOP else y + 34
        parts.append(circle(x, y, 15, MID))
        parts.append(bold(x, ty, name, 14, LW))
    stages = [
        (t_btc, t_few, (LEFT, RIGHT), TOP, ["everyone checks everything", "like Bitcoin"]),
        (t_few, t_many, (TOP, RIGHT), LEFT, ["a few big computers", "trust that few"]),
        (t_many, None, (TOP, LEFT), RIGHT, ["many small chains", "attack one alone"]),
    ]
    for d, end, (a, b), miss, words in stages:
        mx, my = mid_of(a, b)
        lit = (line(f"M{a[0]} {a[1]} L{b[0]} {b[1]}", LIME, 6) + circle(*a, 15, LIME) + circle(*b, 15, LIME))
        miss_t = {TOP: t_dec + 0.6, LEFT: t_scales + 1.2, RIGHT: t_attack}[miss]
        no = circle(*miss, 15, CORAL) + cross(*miss, 6, INK, 3)
        dot = circle(mx, my, 10, LW)
        note = bold(180, 174, words[0], 13, LW) + bold(180, 192, words[1], 13, MUT)
        body = g("fade", d, lit) + g("pop", miss_t, no) + g("pop", d + 0.4, dot) + g("fade", d, note)
        parts.append(body if end is None else g("out", end, body))
    parts.append(cap("two corners at a time", t_attack + 0.8, y=283))
    return both(*parts)


figs["CornerWalk"] = corners()


# ---------- 14 not a law of nature ----------
def law():
    t_not, t_two, t_shard, t_split, t_no = (T(14, "does not say", 0.8), T(14, "only two", 3.4), T(14, "Sharding is", 5.4),
                                            T(14, "splits the", 8.0), T(14, "so no one", 10.4))
    a, b, c = (180, 30), (112, 128), (248, 128)
    parts = [line(f"M{a[0]} {a[1]} L{b[0]} {b[1]} L{c[0]} {c[1]} Z", MID, 3.5), "".join(circle(*p, 8, LIME) for p in (a, b, c))]
    parts.append(txt(180, 18, "scale", 12, MUT) + txt(98, 132, "no bosses", 12, MUT, "end") + txt(262, 132, "secure", 12, MUT, "start"))
    parts.append(g("out", t_shard + 0.9, g("pop", t_two, circle(180, 128, 9, LW))))
    parts.append(g("fade", t_shard + 0.9, move(t_shard + 0.9, t_shard + 1.1, 0, 33, circle(180, 95, 11, LW) + circle(180, 95, 5, LIME))))
    parts.append(g("fade", t_shard + 1.8, bold(262, 74, "aims for all", 13, LIME, "start") + bold(262, 92, "three", 13, LIME, "start")))
    parts.append(g("fade", t_split - 0.6, bold(180, 160, "one big block, split into parts", 13, MUT)))
    for i in range(4):
        x = 24 + 82 * i
        parts.append(g("pop", t_split + 0.15 * i, rect(x, 170, 66, 26, LW, 5) + bold(x + 33, 188, f"part {i + 1}", 13, G)))
        parts.append(g("fade", t_split + 0.8 + 0.2 * i, line(f"M{x + 33} 198 V214", MUT, 2)
                       + "".join(circle(x + 15 + 18 * k, 226, 7, LIME) for k in range(3)) + txt(x + 33, 252, f"group {i + 1}", 12, MUT)))
    parts.append(cap("no computer does it all", t_no, y=283))
    return both(*parts)


figs["LawOfNature"] = law()


# ---------- 15 three ways forward ----------
def roads():
    t_roll, t_post, t_split, t_eth, t_ask, t_sol = (T(15, "move payments", 0.8), T(15, "posts the data", 3.4), T(15, "split up", 5.4),
                                                    T(15, "as Ethereum", 6.8), T(15, "ask for bigger", 8.6), T(15, "as Solana", 10.0))
    parts = []
    ys = (8, 100, 192)
    heads = (("1 rollups", t_roll), ("2 data sampling", t_split), ("3 bigger computers", t_ask))
    for y, (name, d) in zip(ys, heads):
        parts.append(g("up", d - 0.2, rect(8, y, 344, 84, P, 10, MID) + bold(20, y + 22, name, 14, LIME, "start")))
    # 1: payments off the chain, one bundle of data posted back
    parts.append(g("fade", t_roll, "".join(envelope(22 + 30 * i, 40, 24) for i in range(4))))
    parts.append(g("fade", t_roll + 0.6, line("M144 48 H172 M166 42 L173 48 L166 54", LW, 2.5) + rect(180, 34, 66, 30, MID, 6, LW) + bold(213, 54, "rollup", 13, LW)))
    parts.append(g("fade", t_post, line("M250 48 H272 M266 42 L273 48 L266 54", LW, 2.5) + rect(278, 26, 64, 46, LW, 8) + bold(310, 46, "main", 13, G) + bold(310, 63, "chain", 13, G)))
    # 2: a few random pieces of the data
    cells = [(22 + 22 * i, 134 + 20 * j) for j in range(2) for i in range(12)]
    parts.append(g("fade", t_split, "".join(rect(x, y, 18, 16, MID, 3) for x, y in cells)))
    for k, idx in enumerate((2, 7, 14, 21)):
        x, y = cells[idx]
        parts.append(g("pop", t_split + 0.7 + 0.25 * k, rect(x, y, 18, 16, LIME, 3)))
    parts.append(g("fade", t_eth, txt(342, 122, "Ethereum", 13, LW, "end")))
    # 3: bigger machines
    parts.append(g("fade", t_ask, pc(22, 232, 34, MUT)))
    parts.append(g("fade", t_ask + 0.3, line("M72 244 H138 M131 238 L139 244 L131 250", LW, 2.5)))
    parts.append(g("pop", t_ask + 0.6, "".join(server(154 + 62 * i, 216, LIME) for i in range(3))))
    parts.append(g("fade", t_sol, txt(342, 214, "Solana", 13, LW, "end")))
    parts.append(cap("each gets a part of its own", t_sol + 0.7, y=292, fs=13, color=MUT))
    return both(*parts)


figs["ThreeRoads"] = roads()


# ---------- 16 bigger computers ----------
def hardware():
    t_eth, t_64, t_50, t_sol, t_256, t_2g, t_speed, t_who = (
        T(16, "Ethereum's", 0.6), T(16, "sixty four", 3.4), T(16, "fifty megabit", 5.4), T(16, "Solana's", 7.4),
        T(16, "two hundred", 9.0), T(16, "two gigabits", 11.6), T(16, "That buys", 13.4), T(16, "who can", 15.0))
    parts = [g("fade", 0.1, txt(346, 18, "validator guidance, late 2026", 12, MUT, "end"))]

    def group(y, title, eth, sol, eth_t, sol_t, scale, unit_eth, unit_sol):
        out = g("fade", eth_t - 0.4, bold(12, y, title, 14, LW, "start"))
        out += g("fade", eth_t - 0.4, txt(12, y + 24, "Ethereum", 13, MUT, "start"))
        out += g("fade", sol_t - 0.4, txt(12, y + 56, "Solana", 13, MUT, "start"))
        out += g("grow", eth_t, rect(84, y + 10, eth * scale, 20, LIME, 4))
        out += g("fade", eth_t + 0.6, bold(84 + eth * scale + 8, y + 25, unit_eth, 14, LIME, "start"))
        out += g("grow", sol_t, rect(84, y + 42, sol * scale, 20, CORAL, 4))
        inside = sol * scale > 180
        out += g("fade", sol_t + 0.6, bold(84 + sol * scale - 8, y + 57, unit_sol, 14, INK, "end") if inside
                 else bold(84 + sol * scale + 8, y + 57, unit_sol, 14, CORAL, "start"))
        return out

    parts.append(group(44, "memory", ETH_RAM, SOL_RAM, t_64, t_256, 232 / SOL_RAM, f"{ETH_RAM} GB", f"{SOL_RAM} GB or more"))
    parts.append(group(140, "download speed", ETH_NET, SOL_NET, t_50, t_2g, 232 / SOL_NET, f"{ETH_NET} Mbit/s", f"at least {SOL_NET // 1000} Gbit/s"))
    parts.append(g("fade", t_speed, bold(180, 244, "buys speed", 15, LIME)))
    parts.append(cap("costs who can join", t_who, y=274, color=CORAL, fs=16))
    return both(*parts)


figs["BiggerComputers"] = hardware()

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"{len(figs)} figures written")
