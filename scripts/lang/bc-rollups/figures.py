"""Generate the bc-rollups short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-rollups/figures.py src/components/shorts/figures/bc-rollups
Every balance, hash and cost comes from sims/*.out, which scripts/lang/check.py compares with real runs.
Animation timings come from the narration's word timings in public/shorts/bc-rollups/audio/manifest.json;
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
SLUG = "bc-rollups"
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


COST, ROLL, SIZE = read("cost.out"), read("rollup.out"), read("bytes.out")
FIXED, DATA = [int(x) for x in find(COST, r"fixed (\d+) per_payment_data (\d+)")[0]]
EACH = {int(n): float(c) for n, c in find(COST, r"batch (\d+) each ([\d.]+) fixed_share [\d.]+")}


def balances(s):
    w = s.split()
    return {w[i]: int(w[i + 1]) for i in range(0, len(w), 2)}


DEP = balances(find(ROLL, r"deposits (.+)")[0][0])
HELD = int(find(ROLL, r"held (\d+)")[0][0])
STEPS = [(a, b, int(n), balances(rest)) for _, a, b, n, rest in find(ROLL, r"step (\d+) (\w+) pays (\w+) (\d+) then (.+)")]
FINAL = STEPS[-1][3]
OLD, NEW = find(ROLL, r"old_root (\w+) new_root (\w+)")[0]
EDIT_AMT, EDITED = find(ROLL, r"edited first_amount (\d+) root (\w+) match no")[0]
STALE_NEW = find(ROLL, r"stale_batch old \w+ new (\w+) held_root \w+ refused yes")[0][0]
PATH = [tuple(p.split(":")) for p in find(ROLL, r"carol_path (.+)")[0][0].split()]
OUT_AMT, LEFT = [int(x) for x in find(ROLL, r"exit Carol (\d+) held (\d+)")[0]]
NAMES = list(DEP)
assert NAMES == ["Alice", "Bob", "Carol", "Mallory"] and HELD == 10 and (OUT_AMT, LEFT) == (5, 5)
assert [EACH[n] for n in (1, 10, 100, 1000)] == [102, 12, 3, 2.1] and (FIXED, DATA) == (100, 2)
assert [p[0] for p in PATH] == ["right", "left"]
# bytes in a simple payment, quoted from a source and recorded in sims/bytes.py
YEAR, BYTES_L1, BYTES_L2 = [int(x) for x in find(SIZE, r"year (\d+) layer_one_bytes (\d+) rollup_bytes (\d+)")[0]]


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


def coin(x, y, s, r=11, fill=LIME, ink=G):
    return circle(x, y, r, fill) + bold(x, y + 4.5, str(s), 13, ink)


def block(x, y, w, h, label, sub=None, color=LIME, fill=P):
    out = rect(x, y, w, h, fill, 8, color, 2)
    out += bold(x + w / 2, y + (h / 2 + 5 if sub is None else h / 2 - 3), label, 13, LW)
    if sub:
        out += txt(x + w / 2, y + h / 2 + 15, sub, 12, MUT)
    return out


def bus(x, y, w=140, h=58, windows=True):
    """A bus, side view. (x, y) is its top left; the wheels hang below."""
    out = rect(x, y, w, h, LW, 12)
    for i in range(int((w - 34) // 30) if windows else 0):
        out += rect(x + 10 + 30 * i, y + 9, 22, 18, G, 3)
    out += rect(x + w - 22, y + 9, 14, 32, G, 3)
    for cx in (x + 28, x + w - 34):
        out += circle(cx, y + h, 10, P, LW, 3)
    return out


def chip(cx, y, s, color=LIME, fs=13, w=None, fill=P, ink=None):
    w = w or len(s) * fs * 0.6 + 18
    return rect(cx - w / 2, y, w, 26, fill, 8, color, 2) + bold(cx, y + 17.5, s, fs, ink or color)


# ---------- 1 cover ----------
def cover():
    parts = [txt(14, 26, "layer two", 14, MUT, "start"), line("M8 132 H352", MID, 3, True)]
    parts.append(g("fade", 0.1, bus(128, 46, 150, 62, False)))
    for i in range(4):
        parts.append(move(0.3 + 0.2 * i, 0.4 + 0.2 * i, -104 + 0, 0, envelope(137 + 30 * i, 56, 22, G, LW)))
    parts.append(g("fade", 1.5, bold(203, 98, "one batch", 13, G)))
    parts.append(drawn("M290 80 C 338 90 332 140 300 168", 1.8, LIME, 3))
    parts.append(g("fade", 2.2, line("M302 155 L299 170 L314 169", LIME, 3)))
    parts.append(txt(14, 160, "layer one", 14, MUT, "start"))
    for i in range(2):
        parts.append(g("fade", 0.2, rect(14 + 82 * i, 186, 70, 56, P, 8, MID, 2) + line(f"M{84 + 82 * i} 214 h12", LW, 3)))
    parts.append(g("pop", 2.4, block(178, 176, 160, 76, "data + new root", "one trip", LIME)))
    parts.append(cap("work outside, record inside", 2.9, y=282, fs=16))
    return both(*parts)


figs["Cover"] = cover()


# ---------- 2 let someone else do the work ----------
def someone():
    t_grow, t_bob, t_runs, t_rep, t_why = (T(2, "cannot simply grow", 1.4), T(2, "So Bob", 3.6), T(2, "runs everyone's", 5.4),
                                          T(2, "reports the new", 8.0), T(2, "why would", 10.2))
    parts = [g("fade", 0.1, txt(14, 224, "main chain", 13, MUT, "start"))]
    for i in range(4):
        x = 14 + 84 * i
        parts.append(g("fade", 0.15, rect(x, 232, 72, 40, P, 8, MID, 2) + "".join(rect(x + 8 + 15 * k, 243, 11, 18, MID, 2) for k in range(4))))
        for k in range(4):
            parts.append(g("pop", t_grow - 0.3 + 0.04 * (4 * i + k), rect(x + 8 + 15 * k, 243, 11, 18, LW, 2)))
    parts.append(g("fade", t_grow, bold(346, 224, "full", 13, CORAL, "end")))
    names = ("Alice", "Bob", "Carol")
    for i, n in enumerate(names):
        parts.append(g("up", 0.2 + 0.15 * i, chip(48, 30 + 52 * i, n, LW, 13, 68)))
    parts.append(g("pop", t_bob, rect(208, 30, 130, 110, P, 12, LIME, 2.5) + server(246, 44) + bold(273, 126, "fast computer", 13, LW)))
    for i in range(3):
        for k in range(2):
            d = t_runs + 0.22 * i + 0.7 * k
            parts.append(during(d, d + 1.0, move(d, d, -130, -(40 - 52 * i) - 0, envelope(214, 74, 26))))
    for i in range(3):
        parts.append(g("fade", t_runs + 0.9, line(f"M88 {43 + 52 * i} L202 {85}", MID, 2, True)))
    slip = rect(214, 164, 118, 42, LW, 8) + bold(273, 182, "new balances", 13, G) + txt(273, 199, "trust me", 12, G)
    parts.append(move(t_rep, t_rep + 0.1, 0, -58, slip))
    parts.append(g("pop", t_why, circle(150, 180, 24, CORAL) + bold(150, 190, "?", 28, INK)))
    parts.append(g("fade", t_why + 0.3, bold(150, 218, "why trust it?", 14, CORAL)))
    return both(*parts)


figs["SomeoneElse"] = someone()


# ---------- 4 many riders, one trip ----------
def one_trip():
    t_off, t_l1, t_l2, t_pack, t_bus, t_share = (T(4, "off the main chain", 2.6), T(4, "layer one", 4.4), T(4, "layer two", 6.4),
                                                T(4, "packs many", 8.2), T(4, "Like a bus", 10.4), T(4, "share one trip", 11.8))
    parts = []
    parts.append(g("fade", t_l1, rect(8, 214, 344, 46, P, 10, LW, 2) + bold(180, 243, "layer one: the main chain", 15, LW)))
    parts.append(g("fade", t_l2, bold(14, 30, "layer two: the rollup", 15, LIME, "start")))
    parts.append(g("fade", t_off, line("M8 158 H352", MID, 3, True) + chip(300, 10, "operator", LIME, 13, 82)))
    ride = g("fade", 0.3, bus(20, 80, 160, 66, False))
    for i in range(10):
        col, row = i % 5, i // 5
        sx, sy = 14 + 34 * i, 44
        tx, ty = 29 + 24 * col, 87 + 27 * row
        d = t_pack + 0.14 * i
        ride += g("fade", 0.2 + 0.08 * i, g("move", d, envelope(tx, ty, 20, MID, LW), f";--dx:{sx - tx:g}px;--dy:{sy - ty:g}px"))
    parts.append(f'<g class="move" style="--d:{t_bus + 0.3:.2f}s;--dx:-150px;--dy:0px"><g transform="translate(150 0)">{ride}</g></g>')
    parts.append(g("fade", t_share + 0.7, drawn("M262 152 V206", t_share + 0.7, LIME, 4) + line("M254 196 L262 208 L270 196", LIME, 4)))
    parts.append(cap("one trip, many transactions", t_share + 1.0, y=286, fs=16))
    return both(*parts)


figs["OneTrip"] = one_trip()


# ---------- 5 two things go to layer one ----------
def two_things():
    t_data, t_root, t_every, t_rec, t_keep, t_run = (T(5, "data about", 1.0), T(5, "new state root", 3.6), T(5, "one hash of every", 6.0),
                                                    T(5, "records the data", 8.4), T(5, "keeps the root", 9.6), T(5, "does not run", 10.8))
    parts = [g("fade", 0.1, rect(110, 8, 140, 38, LW, 10) + bold(180, 32, "one batch", 15, G))]
    data = rect(14, 74, 156, 84, P, 10, LIME, 2) + bold(92, 96, "transaction data", 13, LW)
    for i, (a, b, n) in enumerate([(s[0], s[1], s[2]) for s in STEPS]):
        data += txt(92, 116 + 17 * i, f"{a} → {b}: {n}", 12, MUT)
    parts.append(move(t_data, t_data, 70, -40, data))
    rootbox = rect(190, 74, 156, 84, P, 10, LIME, 2) + bold(268, 96, "new state root", 13, LW)
    rootbox += f'<text x="268" y="140" text-anchor="middle" font-size="22" class="code" fill="{LIME}">{NEW}…</text>'
    parts.append(move(t_root, t_root, -70, -40, rootbox))
    parts.append(g("fade", t_every, txt(268, 116, "hash of " + ", ".join(str(FINAL[n]) for n in NAMES), 12, LW)))
    parts.append(g("fade", t_rec - 0.6, rect(8, 182, 344, 92, P, 12, LW, 2) + bold(20, 202, "layer one", 14, LW, "start")))
    parts.append(g("up", t_rec, rect(20, 214, 150, 46, MID, 8) + "".join(envelope(32 + 34 * i, 227, 26) for i in range(4))))
    parts.append(g("up", t_keep, rect(190, 214, 150, 46, MID, 8) + f'<text x="265" y="244" text-anchor="middle" font-size="18" class="code" fill="{LIME}">root {NEW}…</text>'))
    parts.append(g("pop", t_run, chip(286, 187, "no re-run", CORAL, 12, 92)))
    return both(*parts)


figs["TwoThings"] = two_things()


# ---------- 6 a contract holds the money ----------
def bridge():
    t_alice, t_cred, t_rest, t_hold, t_sum = (T(6, "Alice locks", 2.0), T(6, "rollup credits", 4.2), T(6, "Bob, Carol", 6.2),
                                             T(6, "contract now holds", 9.0), T(6, "exactly what", 10.6))
    parts = [g("fade", 0.1, bold(120, 20, "layer one contract", 13, LW) + bold(300, 20, "rollup books", 13, LIME))]
    parts.append(g("fade", 0.2, rect(72, 34, 96, 196, P, 12, LW, 2.5)))
    parts.append(g("fade", 0.3, rect(248, 34, 104, 196, P, 12, LIME, 2)))
    starts = [t_alice, t_rest, t_rest + 0.9, t_rest + 1.8]
    for i, n in enumerate(NAMES):
        y = 62 + 46 * i
        t = starts[i]
        parts.append(g("up", 0.2 + 0.1 * i, txt(36, y + 5, n, 13, LW)))
        parts.append(move(t - 0.3, t, -68, 0, coin(120, y, DEP[n], 17)))
        tc = t_cred if i == 0 else t + 0.6
        parts.append(g("fade", tc, drawn(f"M180 {y} H238", tc, MID, 2.5) + txt(260, y + 5, n, 13, MUT, "start") + bold(340, y + 5, str(DEP[n]), 15, LIME, "end")))
    parts.append(g("pop", t_hold, chip(120, 238, f"holds {HELD}", LW, 15, 96)))
    parts.append(g("pop", t_sum, chip(300, 238, "total " + str(sum(DEP.values())), LIME, 15, 104) + bold(210, 257, "=", 24, LIME)))
    parts.append(cap("the books match the money held", t_sum + 0.8, y=288, fs=14))
    return both(*parts)


figs["BridgeDeposit"] = bridge()


# ---------- 7 follow one batch ----------
def one_batch():
    t_take, t_ab, t_bc, t_ca, t_work, t_hash, t_l1, t_data, t_old, t_new = (
        T(7, "three payments", 1.0), T(7, "Alice sends", 2.6), T(7, "Bob sends", 4.4), T(7, "Carol sends", 6.0),
        T(7, "works out", 7.6), T(7, "hashes them", 9.0), T(7, "Layer one receives", 10.6), T(7, "the payments", 11.6),
        T(7, "old root", 12.4), T(7, "and the new", 13.4))
    pay_t = [t_ab, t_bc, t_ca]
    parts = [g("fade", 0.1, bold(78, 22, "payments", 13, MUT) + bold(268, 22, "balances", 13, MUT))]
    for i, (a, b, n, _) in enumerate(STEPS):
        y = 34 + 40 * i
        parts.append(g("up", t_take + 0.15 * i, rect(8, y, 140, 32, P, 8, MID, 2) + txt(78, y + 21, f"{a} → {b}: {n}", 13, LW)))
        parts.append(g("fade", pay_t[i], rect(8, y, 140, 32, "none", 8, LIME, 2.5)))
    for k, name in enumerate(NAMES):
        y = 34 + 30 * k
        parts.append(g("fade", 0.3, rect(184, y, 168, 26, P, 6) + txt(196, y + 18, name, 13, MUT, "start")))
        # every change of this balance, at the word that names the payment
        seq = [(0.4, DEP[name])]
        prev = DEP[name]
        for i, (_, _, _, after) in enumerate(STEPS):
            if after[name] != prev:
                seq.append((pay_t[i] + 0.4, after[name]))
                prev = after[name]
        for j, (t, v) in enumerate(seq):
            val = bold(336, y + 18.5, str(v), 15, LW if j == 0 else LIME, "end")
            if j + 1 < len(seq):
                parts.append(during(t, seq[j + 1][0] - 0.2, val))
            else:
                parts.append(g("fade", t, val))
    parts.append(g("fade", t_work, rect(181, 31, 174, 122, "none", 9, LIME, 2)))
    parts.append(g("fade", t_hash - 0.2, line("M268 154 V166 M262 160 L268 168 L274 160", LIME, 2.5)))
    parts.append(g("pop", t_hash + 0.3, rect(212, 170, 112, 30, P, 8, LIME, 2) + f'<text x="268" y="190" text-anchor="middle" font-size="15" class="code" fill="{LIME}">{NEW}…</text>'))
    parts.append(g("fade", t_l1 - 0.4, rect(8, 216, 344, 74, P, 12, LW, 2) + bold(20, 235, "layer one gets", 13, LW, "start")))
    parts.append(move(t_data, t_data, 0, -40, rect(16, 246, 108, 34, MID, 8) + txt(70, 268, f"{len(STEPS)} payments", 13, LW)))
    parts.append(move(t_old, t_old, 0, -40, rect(130, 246, 108, 34, MID, 8) + f'<text x="184" y="268" text-anchor="middle" font-size="13" class="code" fill="{MUT}">old {OLD}…</text>'))
    parts.append(move(t_new, t_new, 0, -40, rect(244, 246, 100, 34, MID, 8) + f'<text x="294" y="268" text-anchor="middle" font-size="13" class="code" fill="{LIME}">new {NEW}…</text>'))
    parts.append(g("fade", t_hash + 0.3, txt(202, 190, "toy hash", 12, MUT, "end")))
    return both(*parts)


figs["OneBatch"] = one_batch()


def mono(x, y, s, fill=LW, fs=16, anchor="middle"):
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" class="code" fill="{fill}">{esc(s)}</text>'


# ---------- 8 the old root must match ----------
def old_root():
    t_check, t_holds, t_swap, t_late, t_ref, t_money = (T(8, "checks that", 0.8), T(8, "holds now", 2.8), T(8, "swaps in", 4.6),
                                                       T(8, "A batch built", 6.2), T(8, "is refused", 8.2), T(8, "The money", 9.6))
    parts = [g("fade", 0.1, rect(196, 40, 156, 180, P, 12, LW, 2.5) + bold(274, 26, "contract", 14, LW) + txt(274, 66, "current root", 13, MUT))]
    parts.append(during(0.2, t_swap, mono(274, 96, OLD + "…", LW, 20)))
    parts.append(g("fade", t_swap + 0.25, mono(274, 96, NEW + "…", LIME, 20)))

    def batch(y, color):
        return (rect(8, y, 150, 62, P, 10, color, 2) + txt(20, y + 24, "old", 13, MUT, "start") + mono(146, y + 24, OLD + "…", LW, 15, "end")
                + txt(20, y + 48, "new", 13, MUT, "start"))

    first = batch(52, LIME) + mono(146, 100, NEW + "…", LIME, 15, "end")
    parts.append(move(0.3, 0.4, 0, -30, first))
    parts.append(g("fade", t_holds, drawn("M160 72 C 190 72 190 90 228 90", t_holds, LIME, 2.5)))
    parts.append(g("pop", t_holds + 0.5, circle(177, 126, 15, LIME) + tick(177, 126, G, 3.5)))
    second = batch(158, CORAL) + mono(146, 206, STALE_NEW + "…", CORAL, 15, "end")
    parts.append(g("fade", t_late, g("shake", t_ref, second)))
    parts.append(g("fade", t_late - 0.2, txt(83, 148, "a late batch", 13, MUT)))
    parts.append(g("fade", t_ref - 0.2, mono(274, 134, OLD + " ≠ " + NEW, CORAL, 15)))
    parts.append(g("pop", t_ref, circle(177, 189, 15, CORAL) + cross(177, 189, 7, INK)))
    parts.append(g("fade", t_ref + 0.3, bold(83, 242, "refused", 16, CORAL)))
    parts.append(g("up", t_money, chip(274, 176, f"holds {HELD}", LW, 15, 110)))
    parts.append(g("fade", 0.3, txt(274, 240, "toy hashes", 12, MUT)))
    parts.append(cap("each batch builds on the last root", t_money + 0.8, y=282, fs=14))
    return both(*parts)


figs["OldRoot"] = old_root()


# ---------- 9 one fee, shared ----------
def shared_fee():
    t_fix, t_adds, t_toy, t_two, t_one, t_hun = (T(9, "fixed cost", 1.0), T(9, "adds its own", 3.6), T(9, "In our toy", 5.4),
                                                T(9, "adds two", 7.0), T(9, "One payment costs", 8.6), T(9, "A hundred payments", 10.8))
    parts = [g("fade", 0.1, txt(346, 18, "toy units, not real fees", 12, MUT, "end"))]
    parts.append(g("up", t_fix, rect(8, 34, 232, 38, LW, 8) + bold(124, 58, f"fixed per batch: {FIXED}", 14, G)))
    parts.append(g("up", t_adds, rect(252, 34, 100, 38, LIME, 8) + bold(302, 58, "+ data each", 13, G)))
    parts.append(g("pop", t_two, bold(302, 90, f"{DATA} each", 14, LIME)))
    k = 2.4  # pixels per unit

    def bar(y, n, t):
        share = FIXED / n
        out = g("fade", t, bold(8, y - 8, f"{n} payment{'s' if n > 1 else ''}", 14, LW, "start"))
        out += g("grow", t + 0.2, rect(8, y, share * k, 26, LW, 3))
        out += g("fade", t + 0.8, rect(8 + share * k, y, max(DATA * k, 5), 26, LIME, 1))
        out += g("fade", t + 1.0, bold(8 + (share + DATA) * k + 10, y + 19, f"{EACH[n]:g} each", 15, LIME, "start"))
        return out

    parts.append(bar(124, 1, t_one))
    parts.append(bar(188, 10, (t_one + t_hun) / 2 + 0.2))
    parts.append(bar(252, 100, t_hun))
    return both(*parts)


figs["SharedFee"] = shared_fee()


# ---------- 10 the data is the floor ----------
def floor():
    t_pack, t_each, t_never, t_sq, t_guide, t_big, t_small, t_cap = (
        T(10, "Pack a thousand", 0.6), T(10, "two point one", 2.4), T(10, "never drop", 4.0), T(10, "squeeze the data", 6.4),
        T(10, "guide put", 8.2), T(10, "one hundred and ten", 11.4), T(10, "about twelve", 10.0), T(10, "still caps", 13.0))
    # the curve of cost per payment against batch size (log scale)
    pts = [(n, (FIXED + DATA * n) / n) for n in (10, 14, 20, 30, 50, 80, 130, 220, 400, 700, 1000)]

    def xy(n, c):
        return 46 + (math.log10(n) - 1) * 130, 130 - c * 9

    d = "M" + " L".join(f"{xy(n, c)[0]:.1f} {xy(n, c)[1]:.1f}" for n, c in pts)
    parts = [g("fade", 0.1, line("M46 10 V130 H320", MID, 2) + txt(16, 20, "cost", 12, MUT, "start") + txt(322, 148, "1000 in a batch", 12, MUT, "end")
               + txt(46, 148, "10", 12, MUT))]
    parts.append(drawn(d, t_pack, LW, 3))
    ex, ey = xy(1000, EACH[1000])
    parts.append(g("pop", t_each, circle(ex, ey, 6, LIME) + bold(ex - 4, ey - 14, f"{EACH[1000]:g}", 15, LIME)))
    fy = xy(10, DATA)[1]
    parts.append(g("fade", t_never, line(f"M46 {fy} H320", CORAL, 2.5, True) + bold(56, fy + 14, f"floor: its own data, {DATA}", 13, CORAL, "start")))
    parts.append(g("fade", t_guide, bold(8, 176, f"bytes in a simple payment ({YEAR})", 13, MUT, "start")))
    w = 236 / BYTES_L1
    parts.append(g("fade", t_guide, txt(8, 204, "layer one", 13, MUT, "start")))
    parts.append(g("fade", t_guide, txt(8, 236, "rollup", 13, MUT, "start")))
    parts.append(g("grow", t_guide + 0.4, rect(82, 190, BYTES_L1 * w, 20, MUT, 4)))
    parts.append(g("fade", t_guide + 1.0, bold(82 + BYTES_L1 * w - 8, 205, f"~{BYTES_L1}", 14, G, "end")))
    ghost = rect(82, 222, BYTES_L1 * w, 20, MUT, 4)
    parts.append(during(t_small - 1.0, t_small, ghost))
    parts.append(g("fade", t_small, rect(82, 222, BYTES_L2 * w, 20, LIME, 4)))
    parts.append(g("pop", t_small + 0.2, bold(82 + BYTES_L2 * w + 10, 237, f"~{BYTES_L2}", 15, LIME, "start")))
    parts.append(cap("layer one's data space caps the total", t_cap, y=280, fs=14))
    return both(*parts)


figs["DataFloor"] = floor()


# ---------- 11 anyone can rebuild ----------
def rebuild():
    t_start, t_replay, t_same, t_change, t_no, t_serve, t_save = (
        T(11, "Start from", 0.5), T(11, "Replay every", 2.4), T(11, "same root", 5.4), T(11, "Change one", 6.8),
        T(11, "no longer matches", 8.6), T(11, "need not serve", 10.2), T(11, "must save", 11.8))
    parts = [g("fade", 0.1, bold(64, 20, "posted data", 13, MUT) + bold(254, 20, "your own copy", 13, MUT))]
    parts.append(g("up", t_start, rect(8, 32, 112, 28, P, 6, MID, 2) + txt(64, 51, f"{len(DEP)} deposits", 13, LW)))
    for i, (a, b, n, _) in enumerate(STEPS):
        y = 68 + 34 * i
        t = t_replay + 0.7 * i
        parts.append(g("up", t_start + 0.2 + 0.15 * i, rect(8, y, 112, 28, P, 6, MID, 2) + txt(64, y + 19, f"{a[0]} → {b[0]}: {n}", 13, LW)))
        parts.append(during(t, t + 0.9, rect(8, y, 112, 28, "none", 6, LIME, 3)))
    parts.append(g("fade", t_start, line("M128 96 H156 M148 89 L157 96 L148 103", LIME, 3)))
    for k, name in enumerate(NAMES):
        y = 32 + 30 * k
        parts.append(g("fade", t_start + 0.3, rect(166, y, 186, 26, P, 6) + txt(178, y + 18, name, 13, MUT, "start")))
        seq = [(t_start + 0.4, DEP[name])]
        prev = DEP[name]
        for i, (_, _, _, after) in enumerate(STEPS):
            if after[name] != prev:
                seq.append((t_replay + 0.7 * i + 0.3, after[name]))
                prev = after[name]
        for j, (t, v) in enumerate(seq):
            val = bold(336, y + 18.5, str(v), 15, LW if j == 0 else LIME, "end")
            parts.append(during(t, seq[j + 1][0] - 0.2, val) if j + 1 < len(seq) else g("fade", t, val))
    good = (mono(100, 194, "rebuilt " + NEW + "…", LIME, 14) + mono(266, 194, "stored " + NEW + "…", LW, 14) + bold(184, 195, "=", 20, LIME))
    parts.append(during(t_same, t_change, good))
    bad = (mono(100, 194, "edited " + EDITED + "…", CORAL, 14) + mono(266, 194, "stored " + NEW + "…", LW, 14))
    parts.append(during(t_change + 0.3, t_serve, bad))
    parts.append(g("fade", t_serve + 0.3, good))
    parts.append(during(t_no, t_serve, bold(184, 196, "≠", 22, CORAL)))
    edit = rect(8, 68, 112, 28, CORAL, 6) + bold(64, 87, f"{STEPS[0][0][0]} → {STEPS[0][1][0]}: {EDIT_AMT}", 13, INK)
    parts.append(during(t_change, t_serve, edit))
    parts.append(g("fade", t_serve, rect(8, 214, 160, 56, P, 10, MID, 2, True) + txt(88, 238, "layer one may stop", 12, MUT) + txt(88, 256, "serving old data", 12, MUT)))
    parts.append(g("pop", t_save, rect(186, 214, 166, 56, P, 10, LIME, 2) + bold(269, 238, "someone keeps", 13, LIME) + bold(269, 256, "a copy", 13, LIME)))
    return both(*parts)


figs["RebuildBooks"] = rebuild()


# ---------- 12 the operator vanishes ----------
def vanish():
    t_gone, t_reb, t_hatch, t_show, t_match, t_pay, t_stay = (
        T(12, "operator disappears", 0.6), T(12, "Carol rebuilds", 2.4), T(12, "escape hatch", 4.8), T(12, "Merkle proof", 6.6),
        T(12, "matches the stored", 9.0), T(12, "pays out", 10.6), T(12, "Five ether stay", 12.0))
    parts = [g("fade", 0.1, server(14, 16) + txt(41, 92, "operator", 12, MUT))]
    parts.append(g("fade", t_gone, rect(10, 12, 62, 66, G, 6) + rect(14, 16, 54, 58, "none", 6, CORAL, 2, True) + cross(41, 45, 14)))
    # contract on the right
    parts.append(g("fade", 0.2, rect(240, 8, 112, 92, P, 12, LW, 2.5) + bold(296, 28, "contract", 13, LW) + txt(296, 46, "stored root", 12, MUT) + mono(296, 66, NEW + "…", LIME, 16)))
    parts.append(during(0.3, t_pay + 0.5, bold(296, 90, f"holds {HELD}", 13, LW)))
    parts.append(g("fade", t_pay + 0.75, bold(296, 90, f"holds {LEFT}", 13, LIME)))
    parts.append(g("pop", t_hatch, chip(161, 16, "escape hatch", LIME, 12, 104)))
    # the Merkle tree Carol builds
    xs = [58, 140, 222, 304]
    for i, n in enumerate(NAMES):
        x = xs[i]
        col = LIME if n == "Carol" else MID
        parts.append(g("up", t_reb + 0.15 * i, rect(x - 36, 214, 72, 40, P, 8, col, 2) + bold(x, 231, n, 12, LW) + txt(x, 247, str(FINAL[n]), 13, MUT)))
    top = t_reb + 0.8
    parts.append(g("fade", top, line("M58 214 L99 184 L140 214 M222 214 L263 184 L304 214 M99 164 L181 140 L263 164", MID, 2)))
    node_l = rect(65, 160, 68, 26, P, 6, MID, 2)
    node_r = rect(229, 160, 68, 26, P, 6, MID, 2)
    node_top = rect(147, 114, 68, 26, P, 6, MID, 2)
    parts.append(g("fade", top, node_l + node_r + node_top))
    parts.append(g("fade", top, txt(14, 140, "toy tree", 12, MUT, "start")))
    side_m, hm = PATH[0]
    side_ab, hab = PATH[1]
    parts.append(g("pop", t_show, rect(268, 214, 72, 40, "none", 8, LW, 3) + mono(304, 272, hm + "…", LW, 13)))
    parts.append(g("pop", t_show + 0.6, rect(65, 160, 68, 26, LW, 6) + mono(99, 178, hab + "…", G, 13)))
    parts.append(g("fade", t_show + 0.3, drawn("M222 214 L263 186", t_show + 0.3, LIME, 4)))
    parts.append(g("pop", t_show + 1.0, rect(229, 160, 68, 26, LIME, 6) + tick(263, 172, G, 3)))
    parts.append(g("fade", t_show + 1.3, drawn("M263 160 L183 141", t_show + 1.3, LIME, 4)))
    parts.append(g("pop", t_match - 0.2, rect(147, 114, 68, 26, LIME, 6) + mono(181, 132, NEW + "…", G, 14)))
    parts.append(g("fade", t_match, drawn("M183 112 C 190 80 210 62 250 61", t_match, LIME, 2.5)))
    parts.append(g("pop", t_match + 0.6, circle(226, 100, 13, LIME) + tick(226, 100, G, 3)))
    parts.append(g("fade", t_pay, move(t_pay, t_pay, 74, -188, coin(222, 276, OUT_AMT, 14))))
    parts.append(g("fade", t_pay + 0.8, bold(130, 281, f"Carol gets {OUT_AMT}", 14, LIME)))
    parts.append(g("fade", t_stay, bold(286, 122, f"{LEFT} stay for others", 12, LW)))
    return both(*parts)


figs["OperatorGone"] = vanish()


# ---------- 13 data alone is not an exit ----------
def frozen():
    t_shows, t_let, t_some, t_other, t_appr, t_stop, t_frz = (
        T(13, "shows what", 0.6), T(13, "let you act", 3.0), T(13, "Some rollups", 5.0), T(13, "Others", 7.6),
        T(13, "approved parties", 9.2), T(13, "If those stop", 10.8), T(13, "withdrawals freeze", 12.0))
    parts = [g("up", t_shows, rect(96, 8, 168, 40, LW, 10) + bold(180, 33, f"data: Carol owns {OUT_AMT}", 14, G))]
    parts.append(g("fade", t_let, bold(180, 72, "who may post a new root?", 14, LW)))

    def col(x, color, title, t):
        return g("fade", t, rect(x, 84, 166, 168, P, 12, color, 2) + bold(x + 83, 106, title, 14, color))

    parts.append(col(8, LIME, "anyone", t_some))
    for i in range(5):
        parts.append(g("pop", t_some + 0.3 + 0.15 * i, pc(24 + 29 * i, 120, 22, LIME)))
    parts.append(g("fade", t_some + 1.3, line("M91 146 V176 M84 169 L91 177 L98 169", LIME, 3)))
    parts.append(g("up", t_some + 1.6, chip(91, 188, "root posted", LIME, 13, 110)))
    parts.append(g("pop", t_some + 2.0, bold(91, 240, "exit goes on", 14, LIME)))
    parts.append(col(186, CORAL, "approved only", t_other))
    for i in range(5):
        x = 202 + 29 * i
        if i == 2:
            parts.append(g("pop", t_appr, pc(x, 120, 22, LW)))
        else:
            parts.append(g("fade", t_appr, pc(x, 120, 22, MID)))
    parts.append(g("pop", t_stop, cross(271, 127, 12) ))
    parts.append(g("fade", t_stop + 0.4, chip(269, 188, "no new root", CORAL, 13, 112)))
    parts.append(g("pop", t_frz, bold(269, 240, "exit frozen", 14, CORAL)))
    parts.append(cap("data shows it, the contract frees it", t_frz + 0.8, y=280, fs=14))
    return both(*parts)


figs["FrozenExit"] = frozen()


# ---------- 14 who can change the contract ----------
def upgrade():
    t_upg, t_key, t_rules, t_ask, t_warn = (T(14, "be upgraded", 1.2), T(14, "that key", 2.8), T(14, "even the rules", 5.0),
                                           T(14, "who can upgrade", 7.2), T(14, "how much warning", 8.8))
    parts = [g("fade", 0.1, rect(124, 8, 228, 148, P, 12, LW, 2.5) + bold(238, 30, "rollup contract", 14, LW) + txt(140, 56, "post a batch", 13, MUT, "start")
               + txt(140, 80, "hold deposits", 13, MUT, "start") + txt(140, 104, "withdraw:", 13, MUT, "start"))]
    parts.append(during(0.2, t_rules, bold(212, 104, "open", 14, LIME, "start")))
    parts.append(g("fade", t_rules + 0.25, bold(212, 104, "new rules", 14, CORAL, "start")))
    parts.append(g("pop", t_upg, chip(238, 119, "can be upgraded", LW, 12, 134)))
    key = circle(34, 76, 14, "none", LIME, 4) + line("M48 76 H92 M78 76 V90 M90 76 V86", LIME, 4)
    parts.append(g("fade", t_key - 0.3, g("move", t_rules - 0.5, key, ";--dx:0px;--dy:0px")))
    parts.append(g("fade", t_key, txt(60, 110, "admin key", 13, MUT)))
    parts.append(g("fade", t_rules - 0.5, drawn("M96 76 C 112 76 108 99 134 99", t_rules - 0.5, CORAL, 3)))
    parts.append(g("fade", t_ask, bold(180, 176, "ask: who holds it?", 16, LW)))
    # a warning period, during which users can leave
    parts.append(g("fade", t_warn, bold(14, 208, "announced", 13, MUT, "start") + bold(346, 208, "takes effect", 13, CORAL, "end")))
    parts.append(g("fade", t_warn, rect(14, 218, 332, 20, P, 6, MID, 2)))
    parts.append(g("grow", t_warn + 0.3, rect(14, 218, 332, 20, LIME, 6)))
    parts.append(g("fade", t_warn + 1.3, bold(180, 233, "time to leave", 13, G)))
    for i, n in enumerate(("Alice", "Bob", "Carol")):
        t = t_warn + 0.8 + 0.3 * i
        parts.append(move(t, t + 0.1, -8, 0, chip(112 + 74 * i, 248, n + " →", LIME, 12, 66)))
    parts.append(cap("how much warning do you get?", t_warn + 2.0, y=292, fs=14))
    return both(*parts)


figs["UpgradeKey"] = upgrade()


# ---------- 15 is the new root true? ----------
def truth():
    t_never, t_how, t_opt, t_time, t_zk, t_proof, t_later = (
        T(15, "never ran", 0.8), T(15, "how does it", 2.8), T(15, "Optimistic", 5.0), T(15, "leave time", 6.4),
        T(15, "Zero knowledge", 8.4), T(15, "a proof that", 9.6), T(15, "A later part", 11.4))
    parts = [g("fade", 0.1, rect(110, 10, 140, 62, P, 10, LW, 2.5) + bold(180, 32, "new root", 13, MUT) + mono(180, 58, NEW + "…", LW, 18))]
    parts.append(g("pop", t_how, circle(280, 41, 20, CORAL) + bold(280, 50, "?", 24, INK)))
    parts.append(g("fade", t_never, bold(55, 36, "never ran", 13, CORAL) + bold(55, 54, "the payments", 13, CORAL)))
    parts.append(g("up", t_opt, rect(8, 98, 166, 160, P, 12, LW, 2) + bold(91, 122, "Optimistic", 15, LW)))
    parts.append(g("up", t_zk, rect(186, 98, 166, 160, P, 12, LIME, 2) + bold(269, 122, "Zero knowledge", 15, LIME)))
    parts.append(g("fade", t_opt + 0.4, txt(91, 144, "accept it, then", 13, MUT) + txt(91, 162, "allow objections", 13, MUT)))
    parts.append(g("fade", t_time, rect(24, 188, 134, 18, MID, 6)))
    parts.append(g("grow", t_time + 0.2, rect(24, 188, 134, 18, LW, 6)))
    parts.append(g("fade", t_time + 0.5, txt(91, 232, "time to object", 13, LW)))
    parts.append(g("fade", t_zk + 0.4, txt(269, 144, "check a proof", 13, MUT)))
    parts.append(g("pop", t_proof, circle(269, 188, 24, LIME) + tick(269, 188, G, 5, 1.6)))
    parts.append(g("fade", t_proof + 0.4, txt(269, 232, "attached to it", 13, LW)))
    parts.append(cap("how each works: a later part", t_later, y=284, fs=15))
    return both(*parts)


figs["RootTrue"] = truth()


# ---------- 16 rollup or sidechain ----------
def sidechain():
    t_sep, t_own, t_bridge, t_no, t_cheat, t_help, t_roll, t_lean = (
        T(16, "separate chain", 0.6), T(16, "own validators", 2.0), T(16, "by a bridge", 3.4), T(16, "does not post", 4.8),
        T(16, "validators cheat", 6.8), T(16, "cannot help", 8.2), T(16, "A rollup posts", 9.6), T(16, "leans on", 11.6))
    parts = [g("fade", 0.1, bold(92, 22, "sidechain", 16, LW) + bold(268, 22, "rollup", 16, LIME))]
    parts.append(line("M180 10 V280", MID, 2, True))
    parts.append(g("up", t_sep, rect(12, 40, 160, 82, P, 12, LW, 2) + txt(92, 60, "its own chain", 13, MUT)))
    for i in range(3):
        x = 46 + 46 * i
        parts.append(g("pop", t_own + 0.15 * i, circle(x, 92, 17, LW) + bold(x, 97, f"V{i + 1}", 13, G)))
        parts.append(g("pop", t_cheat + 0.15 * i, circle(x, 92, 17, CORAL) + bold(x, 97, f"V{i + 1}", 13, INK)))
    parts.append(g("fade", t_bridge, line("M92 122 V214", MUT, 3, True) + txt(100, 172, "bridge", 12, MUT, "start")))
    parts.append(g("fade", 0.2, rect(12, 214, 336, 46, P, 10, LW, 2) + bold(180, 243, "layer one", 15, LW)))
    parts.append(g("pop", t_no, chip(56, 154, "no data", CORAL, 12, 70)))
    parts.append(g("pop", t_help, cross(92, 196, 11)))
    parts.append(g("fade", t_help + 0.2, bold(92, 282, "cannot help", 14, CORAL)))
    parts.append(g("up", t_roll, rect(188, 40, 160, 82, P, 12, LIME, 2) + txt(268, 68, "runs payments", 13, MUT) + txt(268, 92, "off layer one", 13, MUT)))
    for i in range(3):
        d = t_roll + 0.6 + 0.35 * i
        parts.append(move(d, d, 0, -78, envelope(202 + 34 * i, 190, 26)))
    parts.append(move(t_roll + 1.7, t_roll + 1.7, 0, -78, rect(304, 188, 40, 20, LIME, 4) + bold(324, 203, "root", 12, G)))
    parts.append(g("fade", t_lean, drawn("M268 122 V176", t_lean, LIME, 3) + bold(268, 282, "leans on it", 14, LIME)))
    return both(*parts)


figs["SideChain"] = sidechain()

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"{len(figs)} figures written")
