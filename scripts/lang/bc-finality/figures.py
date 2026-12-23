"""Generate the bc-finality short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-finality/figures.py src/components/shorts/figures/bc-finality
Odds, waits, leak length and overlaps come from sims/ (the helper module, and the .out files that
scripts/lang/check.py compares with real runs). Animation timings come from the narration's word timings
in public/shorts/bc-finality/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-finality"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
from _finality import MIN_EPOCHS_TO_LEAK, SLOTS, SLOT_SECONDS, catch_up  # noqa: E402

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
def read(name, pattern):
    text = open(os.path.join(HERE, "sims", name)).read()
    return re.search(pattern, text).groups()


LOW_MIN, HIGH_MIN = read("clock.out", r"other blocks (\d+) to (\d+) min")
LEAK_DAYS = round(float(read("stall.out", r"= ([\d.]+) days")[0]))
ETH_FROM, ETH_TO = read("stall.out", r"offline stake (\d+) to (\d+) ETH")
NEED, VALS = map(int, read("commit.out", r"need (\d+) of (\d+)"))
GROUP_A, GROUP_B, OVERLAP = [[int(v) for v in x.split(",")] for x in
                             read("overlap.out", r"groups \[([\d, ]+)\] and \[([\d, ]+)\] share \[([\d, ]+)\]")]
NINE = int(read("overlap.out", r"overlap \d+ of (\d+)")[0])
OFF = int(read("commit.out", r"with (\d+) offline")[0])
EPOCH_MIN = read("clock.out", r"epoch ([\d.]+) min")[0]
EPOCHS_WAIT = int(read("clock.out", r"checkpoint waits (\d+) slots")[0]) // SLOTS
VOTING_SHARE = int(read("stall.out", r"online share at the stall (\d+)%")[0]) / 100
units = read("stall.out", r"stake units voting (\d+) offline (\d+) (\d+) (\d+)")
VOTING, OFF_STEPS = int(units[0]), [int(v) for v in units[1:]]


# ---------- helpers ----------
def a(cls, d):
    return f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""


def g(inner, cls="", d=0.0):
    return f"<g{a(cls, d)}>{inner}</g>"


def move(inner, d, dx=0, dy=0):
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{inner}</g>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=0.0, w=None, font=""):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    weight = f' font-weight="{w}"' if w else ""
    c = " ".join(x for x in (cls, font) if x)
    st = f' style="--d:{d:.2f}s"' if cls else ""
    cl = f' class="{c}"' if c else ""
    return f'<text{cl}{st} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{weight} fill="{fill}">{s}</text>'


def rect(x, y, w, h, fill=P, rx=8, stroke=None, sw=2, dash=None, cls="", d=0.0):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect{a(cls, d)} x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}{ds}/>'


def circle(x, y, r, fill, cls="", d=0.0, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle{a(cls, d)} cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def path(dpath, stroke, sw=2.5, fill="none", cls="", d=0.0, dash=None):
    pl = ' pathLength="1"' if cls == "draw" else ""
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path{a(cls, d)}{pl} d="{dpath}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{ds}/>'


def lock(x, y, color=LIME, ink=G, s=1.0):
    """A closed padlock centred on (x, y)."""
    return (f'<g transform="translate({x:g} {y:g}) scale({s:g})">'
            f'<path d="M-7 -3 V-8 a7 7 0 0 1 14 0 V-3" fill="none" stroke="{color}" stroke-width="3.5"/>'
            f'<rect x="-11" y="-4" width="22" height="17" rx="4" fill="{color}"/>'
            f'<circle cx="0" cy="3" r="2.6" fill="{ink}"/><rect x="-1.2" y="3" width="2.4" height="6" fill="{ink}"/></g>')


def block(x, y, w, h, label="", fill=LW, ink=G, fs=14):
    out = rect(x, y, w, h, fill, rx=7)
    if label:
        out += txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, w=600)
    return out


def link(x1, x2, y, color=MUT):
    return f'<line x1="{x1:g}" y1="{y:g}" x2="{x2:g}" y2="{y:g}" stroke="{color}" stroke-width="3"/>'


def person(x, y, name, fill=LW, d=0.0, cls="pop"):
    return g(circle(x, y, 17, fill) + txt(x, y + 5, name[0], 15, G, w=700) + txt(x, y + 34, name, 13, LW), cls, d)


def caption(s, d, color=LIME, y=280, fs=15):
    return txt(180, y, s, fs, color, cls="fade", d=d, w=600)


def tick(x, y, color=LIME, s=1.0):
    return path(f"M{x - 7 * s:g} {y:g} l{5 * s:g} {5 * s:g} l{9 * s:g} {-10 * s:g}", color, 3.5)


def cross(x, y, color=CORAL, s=6):
    return path(f"M{x - s} {y - s} l{2 * s} {2 * s} M{x + s} {y - s} l{-2 * s} {2 * s}", color, 3.5)


figs = {}

# ---------- 1. cover ----------
o = []
for i in range(5):
    x = 22 + i * 66
    if i:
        o.append(g(link(x - 14, x, 76, LW), "fade", 0.2 + i * 0.15))
    o.append(g(block(x, 50, 52, 52, fill=LW if i < 4 else MUT), "up", 0.2 + i * 0.15))
o.append(g(g(lock(48, 76, G, LW, 1.3), "drop", 1.1), "fade", 1.1))
o.append(g(g(lock(114, 76, G, LW, 1.3), "drop", 1.25), "fade", 1.25))
o.append(g(txt(312, 85, "?", 30, G, w=700), "pop", 1.5))
for i, (name, how) in enumerate((("unlikely", "by work"), ("costly", "by stake"), ("voted", "by quorum"))):
    x = 16 + i * 112
    o.append(g(rect(x, 140, 104, 96, P, 12, MID) + txt(x + 52, 204, name, 17, LIME, w=700) + txt(x + 52, 224, how, 13, MUT), "up", 1.6 + i * 0.25))
# icons: stacked blocks, a coin, raised ticks
o.append(g("".join(rect(52, 150 + k * 10, 32, 8, LW, 2) for k in range(3)), "pop", 1.8))
o.append(g(circle(180, 164, 15, LIME) + txt(180, 169, "Ξ", 15, G, w=700), "pop", 2.05))
o.append(g(tick(276, 164, LIME, .9) + tick(292, 164, LIME, .9) + tick(308, 164, LIME, .9), "pop", 2.3))
o.append(txt(180, 272, "Can it still be undone?", 16, LW, cls="fade", d=2.6, w=600))
figs["Cover"] = o

# ---------- 2. the bike ----------
t_bike = T(2, "Bob is selling", 0.3)
t_pay = T(2, "Alice pays", 1.5)
t_land = T(2, "lands in a block", 3.0)
t_swap = T(2, "swapped out", 6.0)
t_when = T(2, "So when", 8.5)
o = [person(40, 42, "Alice", d=0.2), person(316, 42, "Bob", d=t_bike)]
bike = (circle(216, 58, 17, "none", stroke=LW, sw=3) + circle(254, 58, 17, "none", stroke=LW, sw=3)
        + path("M216 58 L230 34 L244 58 Z M230 34 H250 L244 58 M250 34 L254 58 M226 28 h10 M250 34 l-3 -9 h9", LIME, 3))
o.append(g(bike, "pop", t_bike + .2))
coin = circle(216, 128, 11, LIME) + circle(216, 128, 6, "none", stroke=G)
o.append(g(g(move(coin, t_land, dx=-120, dy=-86), "out", t_land + .5), "fade", t_pay))
# the chain
o.append(g(block(20, 140, 58, 58, "4") + link(78, 92, 169) + block(92, 140, 58, 58, "5") + link(150, 164, 169), "fade", 0.5))
paid = block(164, 140, 92, 58, "", LIME) + txt(210, 165, "Alice pays", 13, G, w=600) + txt(210, 184, "Bob", 13, G, w=600)
o.append(g(g(paid, "shake", t_swap + .3), "drop", t_land))
o[-1] = g(o[-1], "fade", t_land)
rival = (path("M150 169 L164 236", CORAL, 3, dash="6 5") + rect(164, 212, 92, 50, P, 7, CORAL, 2, "6 4")
         + txt(210, 242, "rival block", 13, CORAL, w=600))
o.append(g(rival, "up", t_swap))
o.append(g(txt(308, 186, "?", 56, CORAL, w=700), "pop", t_when))
o.append(txt(180, 290, "Is the bike safe to hand over?", 14, LW, cls="fade", d=t_when + .5, w=600))
figs["PayForBike"] = o

# ---------- 4. buried, never sealed ----------
t_stamp = T(4, "nothing ever stamps", 1.2)
t_land = T(4, "Each new block", 3.0)
t_coin = T(4, "Think of a coin", 4.8)
t_deep = T(4, "The deeper", 6.5)
t_name = T(4, "probabilistic finality", 8.5)
t_final = T(4, "Final here", 10.0)
o = []
o.append(g(block(70, 210, 150, 34, "Alice pays Bob", LIME, G, 14), "up", 0.3))
ys = [172, 134, 96, 58]
step = max(0.5, (t_deep - t_land) / 4)
for i, y in enumerate(ys):
    o.append(g(g(block(70, y, 150, 34, f"+{i + 1} block", LW if i < 2 else MUT, G, 13), "drop", t_land + i * step), "fade", t_land + i * step))
coin = circle(46, 227, 15, LIME) + circle(46, 227, 9, "none", stroke=G)
o.append(g(move(coin, t_coin + .1, dy=-150), "fade", t_coin))
no_seal = (rect(248, 90, 84, 84, P, 12, MID) + g(lock(290, 122, MUT, P, 1.7), "gone", t_stamp + .4)
           + g(cross(290, 126, CORAL, 20), "pop", t_stamp + .4) + txt(290, 164, "no seal", 13, CORAL, w=600))
o.append(g(no_seal, "pop", t_stamp))
o.append(g(path("M46 64 V204 m-7 -9 l7 9 l7 -9", LIME, 3), "fade", t_deep))
o.append(f'<g transform="rotate(-90 28 136)">{txt(28, 140, "harder to dig out", 13, LIME, cls="fade", d=t_deep + .3, w=600)}</g>')
o.append(g(txt(290, 212, "probabilistic", 14, LW, w=600) + txt(290, 232, "finality", 14, LW, w=600), "up", t_name))
o.append(caption("Very unlikely to change, not locked.", t_final, y=280, fs=14))
figs["BuriedNotSealed"] = o

# ---------- 5. the odds fall ----------
cues = [T(5, "one block on top", 2.5), T(5, "With two", 4.5), T(5, "With three", 6.0)]
t_six = T(5, "With six", 8.0)
t_zero = T(5, "never reaches zero", 10.0)
cues += [cues[2] + (t_six - cues[2]) * 0.45, cues[2] + (t_six - cues[2]) * 0.7, t_six]
o = [txt(180, 22, "Mallory has 10% of the power", 14, CORAL, cls="fade", d=0.3, w=600),
     txt(14, 46, "blocks on top", 12, MUT, "start", cls="fade", d=0.3), txt(346, 46, "chance to undo", 12, MUT, "end", cls="fade", d=0.3)]
top = catch_up(0.1, 1)
for i in range(6):
    z = i + 1
    p = catch_up(0.1, z)
    y = 56 + i * 34
    w = max(2.0, 196 * p / top)
    pct = f"{p * 100:.3g}%" if p >= 0.001 else f"{p * 100:.2g}%"
    o.append(g(txt(34, y + 18, str(z), 15, LW, w=600) + rect(62, y + 2, 196, 22, P, 4), "fade", 0.4 + i * .08))
    o.append(rect(62, y + 2, w, 22, CORAL, 4, cls="grow", d=cues[i]))
    o.append(g(txt(62 + w + 8, y + 18, pct, 14, LW, "start", w=600, font="code"), "fade", cues[i] + .25))
o.append(caption("Smaller every block, never zero.", t_zero, y=280))
figs["OddsFall"] = o

# ---------- 6. a stronger attacker ----------
t_small = T(6, "a small attacker", 1.0)
t_three = T(6, "three tenths", 3.5)
t_half = T(6, "half or more", 7.0)
t_later = T(6, "sooner or later", 10.0)
o = [txt(180, 22, "six blocks on top, chance to undo", 14, LW, cls="fade", d=0.3, w=600)]
for i, (q, label, t) in enumerate(((0.1, "10%", t_small), (0.3, "30%", t_three), (0.5, "50%", t_half))):
    x = 36 + i * 108
    p = catch_up(q, 6)
    h = max(2.0, 150 * p)
    o.append(g(rect(x, 42, 72, 150, P, 8, MID), "fade", 0.4 + i * .15))
    fill = f'<rect x="{x}" y="{192 - h:g}" width="72" height="{h:g}" rx="{min(6, h / 2):g}" fill="{CORAL}"/>'
    o.append(g(g(fill, "up", t + .15), "fade", t + .15))
    val = "100%" if p == 1 else (f"{p * 100:.0f}%" if p > 0.01 else f"{p * 100:.3f}%")
    inside = h > 40
    o.append(g(txt(x + 36, (192 - h + 30) if inside else (192 - h - 10), val, 17, INK if inside else LW, w=700, font="code"), "pop", t + .5))
    o.append(g(txt(x + 36, 216, "Mallory", 12, MUT) + txt(x + 36, 236, label, 17, CORAL, w=700), "up", 0.5 + i * .15))
o.append(g(txt(180, 266, "Half or more: waiting does not help.", 14, CORAL, w=600), "fade", t_half + .8))
o.append(caption("The attacker catches up sooner or later.", t_later, y=288, fs=13, color=LW))
figs["StrongerAttacker"] = o

# ---------- 7. a price on undoing ----------
t_vote = T(7, "Two thirds", 2.0)
t_first = T(7, "back a checkpoint", 3.2)
t_next = T(7, "then the next", 4.5)
t_fin = T(7, "is finalized", 6.0)
t_undo = T(7, "To undo it", 7.5)
t_econ = T(7, "economic finality", 11.0)
o = [link(20, 340, 150, MID)]
for i, (x, name) in enumerate(((46, "checkpoint 1"), (226, "checkpoint 2"))):
    o.append(g(block(x, 122, 76, 56, str(i + 1), LW, G, 22), "up", 0.3 + i * .2))
    o.append(txt(x + 38, 196, name, 12, MUT, cls="fade", d=0.3 + i * .2))
for k in range(3):
    o.append(move(g(circle(46 + 14 + k * 24, 104, 9, LIME) + tick(46 + 14 + k * 24, 104, G, .6), "pop", t_vote + k * .15), t_first + k * .12, dy=-60))
    o.append(move(g(circle(226 + 14 + k * 24, 104, 9, LIME) + tick(226 + 14 + k * 24, 104, G, .6), "pop", t_next + k * .15), t_next + .5 + k * .12, dy=-60))
o.append(txt(180, 30, "2/3 of staked ether", 14, LIME, cls="fade", d=t_vote, w=600))
o.append(g(g(txt(84, 80, "justified", 13, LW, w=600), "fade", t_first + .5), "out", t_fin))
o.append(g(txt(84, 80, "finalized", 14, LIME, w=700), "fade", t_fin + .2))
o.append(txt(264, 80, "justified", 13, LW, cls="fade", d=t_next + 1.0, w=600))
o.append(g(lock(132, 136, LIME, G, 1.3), "drop", t_fin))
o[-1] = g(o[-1], "fade", t_fin)
price = (rect(30, 210, 300, 40, P, 10, CORAL) + txt(180, 235, "to undo: lose a fortune in deposits", 14, CORAL, w=600))
o.append(g(price, "up", t_undo))
o.append(caption("Economic finality: undoing has a price.", t_econ, y=278, fs=14))
figs["PriceTag"] = o

# ---------- 8. the price is a third ----------
t_rival = T(8, "a rival history", 1.2)
t_behind = T(8, "two thirds", 3.0)
t_share = T(8, "must share", 6.0)
t_both = T(8, "voted both ways", 8.5)
t_slash = T(8, "get slashed", 11.0)
t_burn = T(8, "at least a third", 12.5)
o = []
xs = [32 + i * 37 for i in range(9)]
for i, x in enumerate(xs):
    v = i + 1
    base = g(circle(x, 130, 15, LW) + txt(x, 135, f"V{v}", 12, G, w=700), "pop", 0.2 + i * .06)
    o.append(base)
    if v in OVERLAP:
        both = circle(x, 130, 15, CORAL) + txt(x, 135, f"V{v}", 12, INK, w=700)
        o.append(g(g(both, "shake", t_slash), "fade", t_both))
        burnt = circle(x, 130, 15, P, stroke=CORAL, sw=2.5) + txt(x, 135, f"V{v}", 12, CORAL, w=700)
        o.append(g(burnt, "fade", t_burn))
o.append(g(path("M17 102 v-12 H232 v12", LIME, 3) + txt(124, 78, f"locked history: {len(GROUP_A)} of {NINE}", 14, LIME, w=600), "fade", 0.9))
o.append(g(path("M128 158 v12 H343 v-12", CORAL, 3) + txt(236, 192, f"rival history: {len(GROUP_B)} of {NINE}", 14, CORAL, w=600), "up", t_behind))
o.append(txt(62, 52, "Mallory wants a rival", 13, MUT, "start", cls="fade", d=t_rival))
o.append(g(rect(126, 108, 118, 44, "none", 10, CORAL, 3) + txt(185, 226, "signed both: at least a third", 14, LW, w=600), "pop", t_share))
o.append(g(txt(185, 250, "conflicting votes are slashable", 13, CORAL, w=600), "fade", t_slash))
o.append(caption("Undoing burns at least 1/3 of all stake.", t_burn, y=282, fs=14))
figs["BurnThird"] = o

# ---------- 9. the clock ----------
t_slot = T(9, "a slot lasts", 1.0)
t_epoch = T(9, "thirty two slots", 2.5)
t_two = T(9, "two epochs later", 6.0)
t_mid = T(9, "A payment", 8.0)
t_wait = T(9, "waits for the next", 10.0)
t_total = T(9, "thirteen to nineteen", 12.0)
o = [txt(180, 24, f"1 slot = {SLOT_SECONDS} s, {SLOTS} slots = 1 epoch", 14, LW, cls="fade", d=t_slot, w=600)]
X0, EW = 18, 108
for i, name in enumerate(("epoch N", "N + 1", "N + 2")):
    x = X0 + i * EW
    ticks = "".join(rect(x + 4 + k * 6.4, 128, 4.4, 26, MID if k else LW, 1) for k in range(16))
    o.append(g(rect(x, 122, EW - 4, 38, P, 6, MID) + ticks + txt(x + EW / 2, 180, name, 13, MUT) + txt(x + EW / 2, 198, f"{EPOCH_MIN} min", 12, MUT), "up", 0.4 + i * .2))
# checkpoints
cp1 = X0 + EW + 4
end = X0 + 3 * EW - 4
o.append(g(path(f"M{cp1} 118 V84", LW, 3) + txt(cp1, 76, "next checkpoint", 13, LW, w=600) + circle(cp1, 118, 5, LW), "fade", t_two - .6))
o.append(path(f"M{cp1 + 2} 100 C {cp1 + 70} 52, {end - 50} 52, {end - 4} 92", LIME, 3, cls="draw", d=t_two))
o.append(g(lock(end - 4, 108, LIME, G, 1.3), "drop", t_two + .7))
o[-1] = g(o[-1], "fade", t_two + .7)
o.append(txt(end - 70, 46, f"{EPOCHS_WAIT} epochs", 13, LIME, cls="fade", d=t_two + .5, w=600))
pay_x = X0 + EW / 2
o.append(g(circle(pay_x, 141, 11, CORAL) + txt(pay_x, 146, "Ξ", 13, INK, w=700), "drop", t_mid))
o[-1] = g(o[-1], "fade", t_mid)
o.append(txt(20, 106, "payment", 13, CORAL, "start", cls="fade", d=t_mid, w=600))
o.append(path(f"M{pay_x} 116 q {(cp1 - pay_x) / 2} -16 {cp1 - pay_x - 6} -2 m-9 -6 l9 6 l-10 4", CORAL, 2.5, cls="fade", d=t_wait))
o.append(g(path(f"M{pay_x} 210 v10 H{end} v-10", LIME, 3) + txt((pay_x + end) / 2, 250, f"about {LOW_MIN} to {HIGH_MIN} minutes", 17, LIME, w=700), "up", t_total))
o.append(caption("Often quoted as about fifteen.", T(9, "usually quoted", 14.0), MUT, y=284, fs=13))
figs["CheckpointClock"] = o

# ---------- 10. three tags ----------
t_latest = T(10, "Latest is", 2.0)
t_drop = T(10, "can still drop", 4.0)
t_safe = T(10, "Safe will", 6.0)
t_fin = T(10, "Finalized is", 10.0)
t_pick = T(10, "Pick by", 12.0)
o = []
bx = [14 + i * 49 for i in range(7)]
for i, x in enumerate(bx):
    if i:
        o.append(g(link(x - 9, x, 138), "fade", 0.3 + i * .1))
    blk = block(x, 118, 40, 40, "", LW)
    if i == 6:
        o.append(g(g(blk, "up", 0.9), "out", t_drop + .3))
        o.append(g(block(x, 118, 40, 40, "", MUT), "up", t_drop + .9))
        o[-1] = g(o[-1], "fade", t_drop + .9)
    else:
        o.append(g(blk, "up", 0.3 + i * .1))


def marker(i, name, sub, color, d, up):
    x = bx[i] + 20
    if up:
        body = (path(f"M{x} 78 V108 m-6 -8 l6 8 l6 -8", color, 3) + txt(x, 48, name, 15, color, w=700) + txt(x, 68, sub, 12, MUT))
    else:
        body = (path(f"M{x} 196 V166 m-6 8 l6 -8 l6 8", color, 3) + txt(x, 216, name, 15, color, w=700) + txt(x, 234, sub, 12, MUT))
    return g(g(body, "drop", d), "fade", d)


o.append(g(g(path(f"M{bx[6] + 20} 78 V108 m-6 -8 l6 8 l6 -8", CORAL, 3) + txt(344, 48, "latest", 15, CORAL, "end", w=700) + txt(344, 68, "can be dropped", 12, MUT, "end"), "drop", t_latest), "fade", t_latest))
o.append(marker(4, "safe", "if most are honest", LW, t_safe, up=False))
o.append(marker(1, "finalized", "locked by vote", LIME, t_fin, True))
o.append(g(lock(bx[1] + 20, 138, G, LW, 1.0), "pop", t_fin + .4))
o.append(caption("More to lose? Wait for a stronger tag.", t_pick, y=276, fs=14))
figs["ThreeTags"] = o

# ---------- 11. finality stalls ----------
t_off = T(11, "goes offline", 2.0)
t_no = T(11, "No checkpoint", 3.5)
t_keep = T(11, "keeps adding blocks", 5.0)
t_stop = T(11, "stops moving", 7.0)
t_may = T(11, "In May", 8.5)
t_25 = T(11, "twenty five minutes", 11.0)
t_hour = T(11, "about an hour", 13.0)
t_soft = T(11, "Overloaded", 15.0)
t_catch = T(11, "finality caught up", 17.0)
o = [txt(16, 24, "stake voting", 13, MUT, "start", cls="fade", d=0.3)]
o.append(rect(16, 32, 328, 22, P, 6, MID, cls="fade", d=0.3))
o.append(g(g(rect(16, 32, 328, 22, LIME, 6), "fade", 0.4), "out", t_off + .4))
o.append(g(rect(16, 32, 328 * VOTING_SHARE, 22, CORAL, 6), "fade", t_off + .4))
tx = 16 + 328 * 2 / 3
o.append(g(path(f"M{tx:g} 28 V60", LW, 3) + txt(tx, 76, "two thirds", 12, LW), "fade", 0.6))
step = max(.3, (t_stop - t_keep) / 4)
for i in range(8):
    x = 16 + i * 42
    d = 0.6 + i * .1 if i < 4 else t_keep + (i - 4) * step
    o.append(g((link(x - 8, x, 120) if i else "") + block(x, 104, 34, 32, "", LW if i < 4 else MUT), "pop", d))
fx = 16 + 42 + 17  # the finalized block stays put
o.append(g(lock(fx, 120, G, LW, .9), "pop", 1.0))
o.append(txt(fx, 156, "finalized", 13, LIME, cls="fade", d=1.0, w=700))
o.append(g(txt(fx, 174, "stuck", 13, CORAL, w=700), "pop", t_stop))
last = 16 + 7 * 42 + 17
slide = txt(last, 94, "latest", 13, LW, w=700) + path(f"M{last} 98 v3", LW, 3)
for k in range(4):
    slide = move(slide, t_keep + k * step, dx=-42)
o.append(g(slide, "fade", 1.2))
o.append(g(rect(16, 186, 328, 74, P, 10, MID) + txt(30, 206, "May 2023, Ethereum mainnet", 13, LW, "start", w=600), "up", t_may))
o.append(g(circle(36, 222, 5, CORAL) + txt(48, 227, "11 May: stalled about 25 min", 13, MUT, "start"), "fade", t_25))
o.append(g(circle(36, 244, 5, CORAL) + txt(48, 249, "12 May: stalled about 1 hour", 13, MUT, "start"), "fade", t_hour))
o.append(g(txt(180, 278, "cause: overloaded client software", 13, CORAL, w=600), "fade", t_soft))
o.append(caption("Then finality caught up.", t_catch, y=296, fs=13))
figs["FinalityStalls"] = o

# ---------- 12. the leak ----------
t_four = T(12, "more than four epochs", 1.5)
t_leak = T(12, "inactivity leak", 3.0)
t_lose = T(12, "slowly lose stake", 5.0)
t_again = T(12, "two thirds again", 8.0)
t_toy = T(12, "In our toy", 10.0)
t_weeks = T(12, "two weeks", 14.0)
o = [g(txt(180, 24, f"no finality for more than {MIN_EPOCHS_TO_LEAK} epochs", 13, MUT), "fade", t_four),
     g(txt(180, 50, "inactivity leak", 18, CORAL, w=700), "pop", t_leak)]
U = 3.2  # pixels per unit of stake
BX = 20
o.append(g(rect(BX, 96, VOTING * U, 46, LIME, 6) + txt(BX + VOTING * U / 2, 125, f"voting: {VOTING}", 15, G, w=700), "up", 0.3))
widths = OFF_STEPS
last_step = len(widths) - 1
ts = [0.5] + [t_lose + k * max(.4, (t_again - t_lose) / last_step) for k in range(last_step)]
for i, w in enumerate(widths):
    seg = rect(BX + VOTING * U + 2, 96, w * U, 46, CORAL, 6) + txt(BX + VOTING * U + 2 + w * U / 2, 125, f"off: {w}", 14, INK, w=700)
    inner = g(seg, "fade", ts[i])
    if i < last_step:
        inner = g(inner, "out", ts[i + 1])
    o.append(inner)
# the two thirds line: two thirds of the total, which shrinks as the offline stake drains
line = path(f"M{BX + VOTING * U} 84 V154", LW, 3, dash="6 4") + txt(BX + VOTING * U, 78, "two thirds of the total", 12, LW)
for k in range(last_step):
    w_from, w_to = widths[k], widths[k + 1]
    line = move(line, ts[k + 1], dx=U * 2 / 3 * (w_from - w_to))
o.append(g(line, "fade", 0.8))
back = max(ts[-1] + .5, t_again)
o.append(g(g(lock(BX + VOTING * U, 180, LIME, G, 1.3), "drop", back), "fade", back))
o.append(txt(BX + VOTING * U, 212, "finality returns", 13, LIME, cls="fade", d=back + .3, w=600))
o.append(g(rect(30, 224, 300, 38, P, 10, MID) + txt(180, 248, f"each offline vote counts: {ETH_FROM} to {ETH_TO} ETH", 14, LW, w=600), "up", t_toy))
o.append(caption(f"about {LEAK_DAYS} days in this toy", t_weeks, y=286, fs=15))
figs["LeakReturns"] = o

# ---------- 13. final by vote ----------
t_vote = T(13, "Validators vote before", 2.0)
t_more = T(13, "more than two thirds", 4.5)
t_commit = T(13, "is committed", 8.0)
t_rival = T(13, "No rival block", 9.5)
t_one = T(13, "no waiting", 13.0)
t_name = T(13, "instant finality", 15.0)
o = []
vx = [52, 136, 220, 304]
o.append(g(block(138, 26, 84, 42, "block 8", LW, G, 14), "drop", 0.5))
o[-1] = g(g(o[-1], "out", t_commit), "fade", 0.5)
for i, x in enumerate(vx):
    o.append(g(circle(x, 118, 19, LW) + txt(x, 123, f"V{i + 1}", 13, G, w=700), "pop", t_vote + i * .1))
yes_t = [t_more, t_more + .45, t_more + .9]
for i, d in enumerate(yes_t):
    o.append(g(path(f"M180 70 L{vx[i]} 96", LIME, 2, cls="draw", d=t_vote + .5 + i * .1), "out", t_commit))
    o.append(g(circle(vx[i] + 15, 100, 11, LIME) + tick(vx[i] + 15, 100, G, .7), "pop", d))
counts = [f"{n} of {VALS} say yes" for n in range(1, NEED + 1)]
for i, s in enumerate(counts):
    node = g(txt(180, 164, s, 16, LIME if i == NEED - 1 else LW, w=700), "fade", yes_t[i])
    if i < len(counts) - 1:
        node = g(node, "out", yes_t[i + 1])
    o.append(node)
o.append(g(block(14, 190, 58, 46, "6", MUT) + link(72, 84, 213) + block(84, 190, 58, 46, "7", MUT) + link(142, 154, 213), "fade", 0.8))
done = block(154, 190, 58, 46, "8", LIME) + lock(212, 192, LW, G, 1.0)
o.append(g(g(done, "drop", t_commit), "fade", t_commit))
o.append(txt(183, 256, "committed", 13, LIME, cls="fade", d=t_commit + .3, w=700))
riv = rect(266, 190, 70, 46, P, 7, CORAL, 2, "5 4") + txt(301, 210, "rival", 13, CORAL, w=600) + txt(301, 227, "8", 13, CORAL, w=600)
o.append(g(riv, "fade", t_rival))
o.append(g(cross(336, 190, CORAL, 9), "pop", t_rival + .5))
o.append(g(g(txt(180, 284, "no waiting for confirmations", 15, LW, w=600), "fade", t_one), "out", t_name))
o.append(caption("Instant finality", t_name, y=284, fs=16))
figs["VoteCommit"] = o

# ---------- 14. the chain can halt ----------
t_quiet = T(14, "goes quiet", 2.0)
t_pass = T(14, "no block can pass", 4.0)
t_wait = T(14, "whole chain waits", 5.5)
t_eth = T(14, "Ethereum would keep", 7.0)
t_delay = T(14, "delay finality", 9.0)
t_six = T(14, "finality instead", 12.0)
o = [txt(16, 22, "CometBFT chain", 14, LW, "start", cls="fade", d=0.3, w=700)]
for i, x in enumerate([40, 92, 144, 196]):
    o.append(g(circle(x, 62, 18, LW) + txt(x, 67, f"V{i + 1}", 13, G, w=700), "pop", 0.3 + i * .1))
    if i >= 2:
        o.append(g(circle(x, 62, 18, MID) + txt(x, 67, f"V{i + 1}", 13, MUT, w=700), "fade", t_quiet + (i - 2) * .2))
    else:
        o.append(g(circle(x + 14, 46, 10, LIME) + tick(x + 14, 46, G, .65), "pop", t_quiet + .6 + i * .2))
o.append(g(txt(290, 60, f"{VALS - OFF} of {VALS}", 20, CORAL, w=700) + txt(290, 80, f"need {NEED}", 13, MUT), "pop", t_pass - .5))
o.append(g(block(20, 100, 48, 36, "6", MUT) + link(68, 78, 118) + block(78, 100, 48, 36, "7", MUT), "fade", 0.6))
o.append(g(rect(140, 100, 66, 36, P, 7, CORAL, 2, "5 4") + txt(173, 123, "8", 14, CORAL, w=700), "up", 1.0))
o.append(g(cross(224, 118, CORAL, 11), "pop", t_pass))
o.append(g(txt(292, 124, "halted", 18, CORAL, w=700), "shake", t_wait))
o[-1] = g(o[-1], "fade", t_wait)
o.append(path("M16 158 H344", MID, 2, cls="fade", d=t_eth - .3))
o.append(txt(16, 182, "Ethereum", 14, LW, "start", cls="fade", d=t_eth, w=700))
for i in range(7):
    x = 16 + i * 46
    o.append(g((link(x - 10, x, 213) if i else "") + block(x, 196, 36, 34, "", LW if i < 2 else MUT), "pop", t_eth + .2 + i * .3))
o.append(g(lock(80, 213, G, LW, .9), "pop", t_eth + .9))
o.append(txt(180, 254, "blocks keep coming, finality waits", 13, MUT, cls="fade", d=t_delay, w=600))
o.append(caption("Safety first, or liveness first.", t_six, y=284, fs=15))
figs["ChainHalts"] = o

# ---------- 15. conditions ----------
t_odds = T(15, "Odds hold", 0.8)
t_price = T(15, "A price holds", 4.0)
t_vote = T(15, "A vote holds", 7.0)
t_say = T(15, "Say which", 10.0)
o = []
rows = (("odds", "work", "attacker under half", t_odds), ("price", "stake", "nobody burns a third", t_price),
        ("vote", "quorum", "under a third cheat", t_vote))
for i, (name, by, cond, d) in enumerate(rows):
    y = 22 + i * 72
    body = (rect(14, y, 332, 60, P, 12, MID) + txt(30, y + 28, name, 18, LIME, "start", w=700) + txt(30, y + 48, by, 12, MUT, "start")
            + txt(108, y + 26, "holds if", 12, MUT, "start") + txt(108, y + 46, cond, 15, LW, "start", w=600))
    o.append(g(body, "slide2", d))
    o.append(g(lock(322, y + 30, LIME, P, 1.0), "pop", d + .5))
o.append(caption("Which final? What would break it?", t_say, y=266, fs=16))
figs["EveryCondition"] = o

# ---------- 16. final is not correct ----------
t_fail = T(16, "failed payment", 2.0)
t_bug = T(16, "if a bug", 5.0)
t_wrong = T(16, "a wrong block", 7.0)
t_people = T(16, "people would have", 9.0)
t_tells = T(16, "Final tells you", 12.0)
o = [g(rect(14, 16, 156, 150, P, 12, MID) + block(40, 34, 104, 60, "", LW) + lock(144, 36, LIME, G, 1.2), "up", 0.3),
     g(txt(92, 60, "payment", 13, G, w=600) + txt(92, 80, "status: 0", 13, G, w=700, font="code"), "fade", 0.6),
     g(txt(92, 122, "failed", 18, CORAL, w=700) + txt(92, 146, "and final", 13, MUT), "pop", t_fail)]
bug = rect(190, 16, 156, 150, P, 12, MID) + rect(208, 30, 120, 30, MID, 6) + txt(268, 50, "buggy client", 13, LW, w=600)
o.append(g(bug, "up", t_bug))
o.append(path("M268 60 V76 m-6 -7 l6 7 l6 -7", MUT, 2.5, cls="fade", d=t_wrong - .2))
o.append(g(block(216, 82, 104, 48, "wrong block", CORAL, INK, 13) + lock(320, 84, LIME, G, 1.2), "pop", t_wrong))
o.append(txt(268, 152, "and final", 13, MUT, cls="fade", d=t_wrong + .4))
for i, x in enumerate([130, 180, 230]):
    o.append(g(circle(x, 196, 11, LW) + path(f"M{x - 18} 232 a18 18 0 0 1 36 0", LW, 5), "up", t_people + i * .2))
o.append(txt(180, 252, "people agree on a fix", 13, LW, cls="fade", d=t_people + .8, w=600))
o.append(caption("Final means it stays, not that it is right.", t_tells, y=284, fs=14))
figs["NotCorrect"] = o

os.makedirs(OUT, exist_ok=True)
for name, parts in figs.items():
    body = "\n".join(parts)
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"{len(figs)} figures, {'timed from narration' if CARDS else 'placeholder timings'}")
