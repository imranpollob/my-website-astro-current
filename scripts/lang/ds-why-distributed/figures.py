"""Generate the ds-why-distributed short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/ds-why-distributed/figures.py \
           src/components/shorts/figures/ds-why-distributed
Numbers come from sims/*.out. Animation timings come from the narration's word timings in
public/shorts/ds-why-distributed/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "ds-why-distributed"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims ----------
def sim(name):
    lines = open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")
    return dict(l.split(" ", 1) for l in lines if l)


CAP, CRED, LAT = sim("capacity"), sim("credit"), sim("latency")
PER, QUIET, RUSH, BIG = (int(CAP[k]) for k in ("per_server", "quiet", "rush", "big"))
GROW, AFTER10, AFTER60 = (int(CAP[k]) for k in ("one_rush_growth", "one_rush_after_10s", "one_rush_after_minute"))
SHARE3, SHARE2 = CAP["share_of_three"], int(CAP["share_of_two"])
BIG_GROW = int(CAP["big_two_growth"])
COINS, BOTH = int(CRED["coins"]), int(CRED["both_watch_balance"])
WAITING = [int(n) for n in CRED["waiting"].split(",")]
TWICE = [int(n) for n in CRED["credited_twice_if_only_slow"].split(",")]
MEM_NS, OCEAN_MS, FLOOR_MS = (int(LAT[k]) for k in ("memory_ns", "ocean_ms", "floor_ms"))
RATIO, DAYS = int(LAT["ratio"]), int(LAT["days_if_memory_were_one_second"])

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


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), fade(t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + fade(t + 0.25, new)


def move(t_show, t_move, dx, dy, inner, dur=None):
    """inner shows at t_show, offset by (dx, dy), and slides home starting at t_move."""
    extra = f";--dx:{dx:g}px;--dy:{dy:g}px" + (f";animation-duration:{dur:g}s" if dur else "")
    return fade(t_show, g("move", t_move, inner, extra))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="4 4"'
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, cls=""):
    c = f' class="{cls}"' if cls else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cross(x, y, r=8, color=CORAL, w=4):
    return f'<path d="M{x - r} {y - r} l{2 * r} {2 * r} M{x + r} {y - r} l{-2 * r} {2 * r}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def tick(x, y, color=LIME, w=3):
    return f'<path d="M{x - 6} {y} l4 5 l8 -10" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def server(x, y, name, w=64, h=44, state="ok", fs=16):
    """A server box centred on x, top at y."""
    fill, stroke, ink = {"ok": (P, LIME, LW), "dead": (CORAL, CORAL, INK), "off": (MID, MID, MUT), "main": (LW, LW, G)}[state]
    return (rect(x - w / 2, y, w, h, fill, 8, stroke) + bold(x, y + h / 2 + fs * 0.36 - 3, name, fs, ink)
            + "".join(circle(x - 10 + 10 * i, y + h - 8, 2.2, stroke if state == "ok" else ink) for i in range(3)))


def coin(x, y, r=7, color=LIME):
    return circle(x, y, r, color) + circle(x, y, r - 3, "none", G, 1.5)


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


figs = {}

# ---------- 1. Cover ----------
p = []
p.append(pop(0.2, server(180, 22, "1", w=96, h=62, state="main", fs=26)))
p.append(fade(0.2, txt(250, 58, "one machine", 13, MUT, "start")))
for x, d in ((66, 0.7), (180, 0.8), (294, 0.9)):
    p.append(drawn(f"M180 92 L{x} 150", d, MUT, 2))
p.append(drawn("M100 190 L146 190", 1.5, LIME, 3))
p.append(fade(1.5, line(214, 190, 260, 190, CORAL, 3, dash=True)))
p.append(pop(1.0, server(66, 166, "S1", w=68, h=50)))
p.append(pop(1.1, server(180, 166, "S2", w=68, h=50)))
p.append(pop(1.2, server(294, 166, "S3", w=68, h=50)))
p.append(pop(2.0, cross(237, 190, 10)))
p.append(caption("Many machines, new ways to fail.", 2.3, y=262, fs=15))
figs["Cover"] = p

# ---------- 2. One server, one busy hour ----------
t_rush, t_behind, t_crash, t_alice, t_still = (
    T(2, "Then the market", 3.6), T(2, "falls behind", 5.0), T(2, "crashes", 6.0), T(2, "Alice has sent", 6.8), T(2, "balance does not", 8.2))
p = []
p.append(txt(46, 24, "chain", 13))
for i in range(3):
    p.append(rect(18, 34 + 40 * i, 56, 32, P, 6, MID))
    p.append(txt(46, 55 + 40 * i, "block", 12))
p.append(line(78, 130, 136, 196, MID, 2, dash=True))
sx = 176
p.append(txt(sx, 24, "deposits waiting", 13))
p.append(rect(sx - 38, 32, 76, 128, "none", 8, MID, 2, dash=True))
# The queue fills from the bottom, faster in the rush.
slots = [(sx - 24 + 24 * c, 147 - 20 * r) for r in range(6) for c in range(3)]
t_watch = T(2, "watches the chain", 2.0)
for k in range(4):
    t = t_watch + 0.9 * k
    p.append(during(t, t + 0.95, move(t, t + 0.05, 46 - sx, 90 - 196, coin(sx, 196, 8), dur=0.8)))
times = [t_rush + 0.14 * i for i in range(18)]
for (x, y), t in zip(slots, times):
    p.append(move(t, t + 0.05, 46 - x, 90 - y, coin(x, y, 8)))
p.append(fade(t_behind, txt(sx, 176, "falling behind", 13, CORAL, weight=600)))
p.append(swap(t_crash, server(sx, 184, "S1", w=80, h=54), server(sx, 184, "S1", w=80, h=54, state="dead")))
p.append(pop(t_crash + 0.3, bold(sx, 258, "crashed", 14, CORAL)))
p.append(fade(t_alice, rect(248, 84, 100, 126, P, 10, MID) + bold(298, 106, "Alice", 15) + txt(298, 126, "sent", 12)
              + coin(268, 143, 8) + bold(308, 148, f"{COINS} coins", 13, LIME) + line(258, 160, 338, 160)))
p.append(fade(t_alice, txt(298, 178, "balance", 12)))
p.append(fade(t_alice, bold(298, 201, "0", 22, LW)))
p.append(pop(t_still, rect(278, 180, 40, 28, "none", 6, CORAL, 2.5)))
p.append(caption("The deposit is on chain, not credited.", t_still + 0.5, CORAL, y=285))
figs["BusyHour"] = p

# ---------- 4. One machine is simple ----------
t_clock, t_mem, t_fail, t_fate, t_cook, t_nothing = (
    T(4, "one clock", 2.0), T(4, "one memory", 3.0), T(4, "power fails", 4.0), T(4, "Engineers call", 6.0),
    T(4, "Think of", 7.5), T(4, "nothing gets", 10.0))


def machine(dead):
    ink, fill, stroke = (MUT, MID, MID) if dead else (LW, P, LIME)
    accent = MUT if dead else LIME
    q = [rect(40, 36, 280, 140, fill, 14, stroke, 3)]
    q.append(circle(100, 96, 30, "none", ink, 3) + line(100, 96, 100, 76, ink, 3) + line(100, 96, 116, 104, ink, 3))
    for r in range(3):
        for c in range(4):
            q.append(rect(154 + 20 * c, 74 + 16 * r, 14, 11, accent, 2))
    q.append(circle(278, 96, 20, "none", accent, 3) + line(278, 68, 278, 94, accent, 4))
    return "".join(q)


p = [txt(180, 24, "one machine", 13)]
p.append(swap(t_fail + 0.3, machine(False), machine(True)))
p.append(fade(t_clock, txt(100, 150, "one clock", 13, LW)))
p.append(fade(t_mem, txt(193, 150, "one memory", 13, LW)))
p.append(fade(t_fail - 0.2 if t_fail > 0.4 else 0.2, txt(278, 150, "power", 13, LW)))
p.append(pop(t_fail + 0.5, cross(278, 96, 17, CORAL, 5)))
p.append(pop(t_fate, rect(106, 188, 148, 30, CORAL, 15) + bold(180, 208, "all stop together", 14, INK)))
p.append(up(t_cook, rect(16, 232, 158, 34, P, 8, LIME) + bold(95, 254, "cook works", 13, LIME)))
p.append(up(t_nothing, rect(186, 232, 158, 34, P, 8, CORAL) + bold(265, 254, "nothing cooks", 13, CORAL)))
p.append(caption("It works, or it does not.", t_nothing + 0.6))
figs["OneMachine"] = p

# ---------- 5. Three reasons ----------
t1, t2, t_die, t3, t_near = (T(5, "First load", 0.5), T(5, "Second survival", 4.0), T(5, "When one dies", 5.0),
                             T(5, "Third distance", 7.0), T(5, "A copy near", 8.0))
p = []
for i, (name, t) in enumerate((("Load", t1), ("Survival", t2), ("Distance", t3))):
    y = 14 + 92 * i
    p.append(up(0.3 + 0.2 * i, rect(10, y, 340, 82, P, 10, MID) + bold(24, y + 26, name, 16, MUT, "start")))
    p.append(fade(t, rect(10, y, 340, 82, "none", 10, LIME) + bold(24, y + 26, name, 16, LIME, "start")))
# load: one overflowing bar, then the same work on three
p.append(during(t1 + 0.4, t1 + 1.7, rect(128, 24, 208, 16, CORAL, 4) + txt(232, 58, "too much for one", 13, CORAL)))
p.append(fade(t1 + 1.9, "".join(rect(128 + 72 * i, 24, 64, 16, LIME, 4) + txt(160 + 72 * i, 58, f"S{i + 1}", 13, LW) for i in range(3))
              + txt(232, 82, "shared by three", 13)))
# survival: the middle server dies, the others carry on
for i, x in enumerate((160, 232, 304)):
    if i == 1:
        p.append(up(t2, swap(t_die, server(x, 118, "S2", w=54, h=36, fs=13), server(x, 118, "S2", w=54, h=36, state="dead", fs=13))))
    else:
        p.append(up(t2, server(x, 118, f"S{i + 1}", w=54, h=36, fs=13)))
p.append(fade(t_die + 0.6, tick(160, 171) + tick(304, 171) + txt(232, 175, "carry on", 13, LW)))
# distance: a far server, then a near copy
p.append(up(t3, circle(36, 248, 9, LW) + txt(36, 273, "user", 12) + server(314, 228, "far", w=54, h=36, fs=13)
            + line(48, 248, 284, 248, MID, 2, dash=True)))
p.append(during(t3 + 0.5, t_near, move(t3 + 0.5, t3 + 0.6, -224, 0, circle(272, 248, 5, CORAL), dur=1.6)))
p.append(pop(t_near, server(112, 228, "near", w=58, h=36, fs=13)))
p.append(move(t_near + 0.4, t_near + 0.5, -32, 0, circle(77, 248, 5, LIME), dur=0.3))
p.append(fade(t_near + 1.0, txt(212, 270, "answers sooner", 13, LIME, weight=600)))
figs["ThreeReasons"] = p

# ---------- 6. Partial failure ----------
t_send, t_nothing, t_dead, t_slow, t_lost, t_know = (
    T(6, "Server one sends", 3.0), T(6, "hears nothing", 5.0), T(6, "Is server two dead", 6.0),
    T(6, "Is it just slow", 7.5), T(6, "Did the message", 9.0), T(6, "cannot always know", 12.0))
p = []
p.append(server(58, 30, "S1", w=72, h=50))
p.append(server(302, 30, "S2", w=72, h=50))
p.append(line(100, 55, 260, 55, MID, 2, dash=True))
p.append(during(t_send, t_nothing, move(t_send, t_send + 0.1, -63, 0, rect(163, 43, 34, 24, LW, 4) + bold(180, 60, "hi", 13, G), dur=1.0)))
p.append(fade(t_send, txt(180, 34, "message", 13)))
p.append(pop(t_nothing, circle(58, 112, 18, CORAL) + bold(58, 119, "?", 20, INK)))
p.append(fade(t_nothing + 0.2, txt(92, 117, "no reply", 13, CORAL, "start", weight=600)))


def story(y, t, label, draw):
    return up(t, rect(10, y, 340, 40, P, 8, MID) + txt(26, y + 25, label, 14, LW, "start") + draw(y + 20))


p.append(story(136, t_dead, "Is it dead?", lambda y: server(292, y - 16, "", w=52, h=32, state="dead") + cross(292, y - 4, 7, INK, 3)))
p.append(story(182, t_slow, "Is it slow?", lambda y: circle(292, y, 13, "none", LW, 2.5) + line(292, y, 292, y - 8, LW) + line(292, y, 298, y + 3, LW)))
p.append(story(228, t_lost, "Did the message get lost?", lambda y: line(262, y, 322, y, MUT, 2, dash=True) + rect(270, y - 8, 20, 15, LW, 3) + cross(304, y, 7)))
p.append(caption("From S1, all three look the same.", t_know))
figs["PartialFailure"] = p

# ---------- 7. The rush outruns one server ----------
t_toy, t_ten, t_sixteen, t_six, t_minute, t_wait = (
    T(7, "toy model", 1.0), T(7, "One server credits", 3.0), T(7, "In the rush", 5.0), T(7, "six more", 6.5),
    T(7, "After one minute", 8.5), T(7, "three hundred", 9.5))
p = []
p.append(fade(t_toy, txt(346, 22, "toy model", 12, MUT, "end")))
scale = 13.0
p.append(fade(0.4, rect(74, 32, RUSH * scale, 20, P, 5, MID) + rect(74, 64, PER * scale, 20, P, 5, MID)
              + txt(14, 46, "arrive", 13, MUT, "start") + txt(14, 78, "credited", 13, MUT, "start") + txt(14, 126, "waiting", 13, MUT, "start")
              + rect(82, 132, 88, 124, "none", 6, MID, 2, dash=True)))
p.append(g("grow", t_sixteen, rect(74, 32, RUSH * scale, 20, LW, 5)))
p.append(fade(t_sixteen + 0.3, bold(74 + RUSH * scale + 8, 48, f"{RUSH}/s", 14, LW, "start")))
p.append(g("grow", t_ten, rect(74, 64, PER * scale, 20, LIME, 5)))
p.append(fade(t_ten + 0.3, bold(74 + PER * scale - 8, 79, f"{PER}/s", 14, G, "end")))
p.append(pop(t_six, rect(74 + PER * scale, 64, GROW * scale, 20, "none", 5, CORAL, 2.5) + bold(74 + PER * scale + GROW * scale / 2, 101, f"+{GROW} a second", 13, CORAL)))
# the pile: one row of six per second
for r in range(10):
    y = 242 - 12 * r
    row = "".join(rect(84 + 14 * c, y, 11, 9, CORAL, 2) for c in range(GROW))
    p.append(pop(t_six if r == 0 else t_six + 1.0 + 0.14 * (r - 1), row))
p.append(fade(t_six + 0.2, txt(126, 270, "one row each second", 12, MUT)))
p.append(during(t_six + 0.2, t_six + 1.0, bold(260, 190, f"1 s: {GROW}", 18, LW)))
p.append(during(t_six + 2.3, t_wait - 0.3, bold(260, 190, f"10 s: {AFTER10}", 18, LW)))
p.append(fade(t_wait, txt(268, 170, "after 1 minute", 13, LW)))
p.append(pop(t_wait, bold(268, 210, str(AFTER60), 34, CORAL)))
p.append(caption("The queue only grows.", t_wait + 1.2, CORAL))
figs["RushOverflow"] = p

# ---------- 8. Three share, one can die ----------
t_three, t_lb, t_each, t_die, t_eight, t_nothing = (
    T(8, "three servers", 1.0), T(8, "load balancer", 2.5), T(8, "Each takes", 7.0), T(8, "Then server two", 9.0),
    T(8, "The other two", 10.5), T(8, "Nothing piles", 13.0))
p = []
p.append(txt(180, 18, f"rush: {RUSH} a second", 13, LW))
p.append(up(t_lb, rect(110, 30, 140, 34, P, 8, LIME) + bold(180, 52, "load balancer", 14)))
xs = (66, 180, 294)
for i, x in enumerate(xs):
    p.append(fade(t_three, line(180, 66, x, 112, MID, 2)))
    if i == 1:
        p.append(pop(t_three, swap(t_die, server(x, 114, "S2", w=80, h=50), server(x, 114, "S2", w=80, h=50, state="dead"))))
    else:
        p.append(pop(t_three + 0.1 * i, server(x, 114, f"S{i + 1}", w=80, h=50)))
# dots flow to the servers
for k in range(6):
    i = k % 3
    t = t_lb + 0.5 + 0.22 * k
    p.append(during(t, t + 0.75, move(t, t + 0.05, 180 - xs[i], -44, circle(xs[i], 110, 5, LW))))
for k in range(6):
    i = (0, 2)[k % 2]
    t = t_eight + 0.3 + 0.22 * k
    p.append(during(t, t + 0.75, move(t, t + 0.05, 180 - xs[i], -44, circle(xs[i], 110, 5, LW))))
W = 80
for i, x in enumerate(xs):
    p.append(rect(x - W / 2, 176, W, 14, MID, 4))
    old = rect(x - W / 2, 176, W * RUSH / 3 / PER, 14, LIME, 4)
    lab_old = bold(x, 212, f"{SHARE3} of {PER}", 13, LW)
    if i == 1:
        p.append(during(t_each, t_die + 0.2, g("grow", t_each, old) + lab_old))
        p.append(fade(t_die + 0.4, bold(x, 212, "down", 13, CORAL)))
    else:
        p.append(g("out", t_eight + 0.9, fade(t_each, g("grow", t_each, old))))
        p.append(fade(t_eight, g("grow", t_eight, rect(x - W / 2, 176, W * SHARE2 / PER, 14, LIME, 4))))
        p.append(during(t_each, t_eight, lab_old))
        p.append(fade(t_eight + 0.3, bold(x, 212, f"{SHARE2} of {PER}", 13, LIME)))
p.append(pop(t_nothing, rect(104, 232, 152, 30, P, 15, LIME) + tick(124, 247) + bold(190, 252, "waiting: 0", 14, LIME)))
p.append(caption("One died. The work still gets done.", t_nothing + 0.6))
p.append(txt(352, 18, "toy model", 12, MUT, "end"))
figs["ThreeShare"] = p

# ---------- 9. Spare room ----------
t_raise, t_three, t_lose, t_two, t_pile, t_spare = (
    T(9, "Raise the rush", 0.5), T(9, "Three servers can", 3.5), T(9, "lose one", 5.0), T(9, "two manage", 6.0),
    T(9, "Four deposits pile", 8.0), T(9, "A spare only", 10.0))
p = []
u = 8.8
x0 = 24
p.append(fade(0.4, rect(x0, 68, BIG * u, 28, P, 4, MID) + rect(x0, 140, BIG * u, 28, P, 4, MID)))
p.append(fade(t_raise, line(x0 + BIG * u, 34, x0 + BIG * u, 196, CORAL, 2.5, dash=True) + bold(x0 + BIG * u, 24, f"rush: {BIG}/s", 14, CORAL)))


def bar(y, n, t, label, fill):
    q = [fade(t, txt(x0, y - 8, label, 13, LW, "start"))]
    for i in range(n):
        q.append(g("grow", t + 0.1 * i, rect(x0 + i * PER * u, y, PER * u - 3, 28, fill, 4) + txt(x0 + i * PER * u + PER * u / 2, y + 19, f"{PER}/s", 13, G, weight=600)))
    return "".join(q)


p.append(bar(68, 3, t_three, "three servers", LIME))
p.append(pop(t_three + 0.8, tick(322, 56)))
p.append(bar(140, 2, t_lose, "one lost: two servers", LIME))
p.append(fade(t_two, rect(x0 + 2 * PER * u, 140, (BIG - 2 * PER) * u, 28, "none", 4, CORAL, 2.5) + bold(x0 + 2 * PER * u + (BIG - 2 * PER) * u / 2, 159, f"+{BIG_GROW}", 13, CORAL)))
p.append(fade(t_pile, txt(x0, 214, "waiting", 13, MUT, "start")))
for s in range(5):
    p.append(pop(t_pile + 0.35 * s, "".join(rect(88 + 46 * s + 9 * c, 204, 7, 12, CORAL, 2) for c in range(BIG_GROW))))
    p.append(fade(t_pile + 0.35 * s, txt(101 + 46 * s, 232, f"{s + 1} s", 12)))
p.append(caption("A spare needs room to take the load.", t_spare, y=272, fs=15))
p.append(txt(12, 24, "toy model", 12, MUT, "start"))
figs["SpareRoom"] = p

# ---------- 10. Now who credits Alice? ----------
t_watch, t_alice, t_once, t_one, t_five, t_two, t_again, t_ten, t_nothing, t_agreed = (
    T(10, "All three servers", 0.5), T(10, "Alice sends", 2.5), T(10, "records it once", 4.0), T(10, "Server one sees", 5.5),
    T(10, "adds five", 6.5), T(10, "Server two sees", 7.5), T(10, "five again", 9.0), T(10, "Her balance says", 10.0),
    T(10, "Nothing crashed", 12.0), T(10, "never agreed", 14.0))
p = []
p.append(rect(112, 10, 136, 46, P, 8, MID))
p.append(txt(180, 27, "chain", 12))
p.append(pop(t_alice, coin(132, 42, 7) + bold(192, 47, f"Alice +{COINS}", 14, LIME)))
p.append(pop(t_once + 0.3, rect(256, 20, 62, 24, LW, 12) + bold(287, 37, "once", 13, G)))
for i, x in enumerate(xs):
    p.append(fade(t_watch + 0.15 * i, line(180, 58, x, 100, MID, 2, dash=True)))
    p.append(pop(t_watch + 0.15 * i, server(x, 102, f"S{i + 1}", w=68, h=46)))
for x, t in ((66, t_one), (180, t_two)):
    p.append(move(t, t + 0.1, 180 - x, -122, coin(x, 164, 9), dur=0.8))
p.append(pop(t_five, bold(66, 192, f"+{COINS}", 18, LIME)))
p.append(pop(t_again, bold(180, 192, f"+{COINS}", 18, CORAL)))
p.append(fade(t_watch, rect(96, 208, 168, 54, P, 10, MID) + txt(180, 225, "Alice's balance", 13)))
p.append(during(t_watch, t_five + 0.2, bold(180, 252, "0", 24)))
p.append(during(t_five + 0.5, t_again + 0.2, bold(180, 252, str(COINS), 24, LIME)))
p.append(pop(t_again + 0.5, bold(180, 252, str(BOTH), 24, CORAL)))
p.append(pop(t_ten + 0.3, rect(96, 208, 168, 54, "none", 10, CORAL, 3)))
p.append(caption(f"Sent {COINS}, credited {BOTH}. Nobody picked one server.", t_agreed, CORAL, fs=13))
p.append(txt(12, 24, "toy model", 12, MUT, "start"))
figs["WhoCredits"] = p

# ---------- 11. Split the work, one goes quiet ----------
t_split, t_number, t_share, t_once, t_quiet, t_wait, t_take, t_slow, t_wake = (
    T(11, "So split", 0.3), T(11, "gets a number", 2.0), T(11, "takes its share", 3.0), T(11, "credited once", 4.5),
    T(11, "Then server two", 6.0), T(11, "deposits wait", 7.5), T(11, "Another server", 9.0), T(11, "But if server", 11.0),
    T(11, "it wakes", 12.5))
p = []
col = dict(zip((1, 2, 3), xs))


def owner(n):
    return (1, 2, 3)[n % 3]


assert WAITING == [n for n in range(1, 10) if owner(n) == 2] == TWICE
for s, x in col.items():
    if s != 2:
        p.append(pop(0.3 + 0.15 * s, server(x, 14, f"S{s}", w=76, h=46)))
p.append(pop(0.6, server(col[2], 14, "S2", w=76, h=46)))
p.append(during(t_quiet, t_wake, server(col[2], 14, "S2", w=76, h=46, state="off") + pop(t_quiet, circle(col[2] + 46, 24, 12, CORAL) + bold(col[2] + 46, 29, "?", 15, INK))))
p.append(fade(t_wake, server(col[2], 14, "S2", w=76, h=46)))
seen = dict.fromkeys(col, 0)
for n in range(1, 10):
    s = owner(n)
    x, y = col[s], 78 + 44 * seen[s]
    assert seen[s] == (n - 1) // 3   # a chip keeps its row when it moves to its column
    seen[s] += 1
    chip = rect(x - 46, y, 92, 32, P, 8, MID) + txt(x - 20, y + 21, f"#{n}", 14, LW)
    p.append(move(t_number + 0.08 * n, t_share + 0.05 * n, xs[(n - 1) % 3] - x, 0, chip, dur=0.6))
    if s != 2:
        p.append(pop(t_once + 0.04 * n, tick(x + 24, y + 16)))
    else:
        p.append(during(t_once, t_wait + 0.1, txt(x + 22, y + 20, "...", 16, MUT)))
        p.append(during(t_wait, t_take + 0.6, rect(x - 46, y, 92, 32, "none", 8, CORAL, 2.5) + txt(x + 20, y + 21, "wait", 13, CORAL, weight=600)))
        taker = "S1" if seen[s] != 2 else "S3"
        t = t_take + 0.3 + 0.25 * seen[s]
        p.append(during(t, t_wake + 0.3, rect(x - 46, y, 92, 32, "none", 8, LIME, 2) + txt(x + 8, y + 21, taker, 13, LIME) + tick(x + 32, y + 16)))
        p.append(pop(t_wake + 0.4 + 0.2 * seen[s], rect(x - 46, y, 92, 32, "none", 8, CORAL, 2.5) + rect(x + 6, y + 5, 34, 22, CORAL, 6) + bold(x + 23, y + 21, "2x", 14, INK)))
p.append(during(t_quiet + 0.4, t_slow, txt(180, 232, "dead, or slow?", 15, LW, weight=600)))
p.append(during(t_slow + 0.25, t_wake + 0.6, txt(180, 232, "only slow", 15, LW, weight=600)))
p.append(fade(t_wake + 1.1, txt(180, 232, "only slow: it wakes", 15, LW, weight=600)))
p.append(caption("Silence cannot tell you which it was.", t_wake + 1.6, CORAL, y=272))
p.append(txt(352, 294, "toy model", 12, MUT, "end"))
figs["GoesQuiet"] = p

# ---------- 12. A chain is the extreme case ----------
t_chain, t_thousand, t_nodes, t_none, t_drop, t_why = (
    T(12, "A blockchain", 0.3), T(12, "thousands of independent", 2.5), T(12, "called nodes", 5.0), T(12, "No single person", 6.0),
    T(12, "keeps going", 8.5), T(12, "The Blockchain short", 11.0))
p = []
for x, y, w, h in ((12, 40, 108, 132), (140, 22, 92, 96), (252, 70, 96, 136)):
    p.append(fade(t_chain, rect(x, y, w, h, P, 40)))
pts = [(40, 70), (90, 92), (52, 126), (98, 146), (160, 46), (208, 60), (174, 94), (272, 102), (322, 96), (286, 146), (326, 178), (276, 186)]
links = [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (4, 6), (5, 6), (5, 7), (7, 8), (7, 9), (9, 10), (9, 11), (3, 11), (6, 9)]
for a, b in links:
    p.append(fade(t_thousand, line(*pts[a], *pts[b], MID, 1.5)))
down = (2, 8, 5)
for i, (x, y) in enumerate(pts):
    dot = circle(x, y, 10, LIME) + circle(x, y, 4, G)
    p.append(pop(t_thousand + 0.09 * i, dot))
for k, i in enumerate(down):
    x, y = pts[i]
    p.append(pop(t_drop - 0.2 + 0.25 * k, circle(x, y, 11, CORAL) + cross(x, y, 4, INK, 2.5)))
for name, i, dy in (("N1", 0, -16), ("N2", 6, 30), ("N3", 10, 29)):
    x, y = pts[i]
    p.append(fade(t_nodes, bold(x, y + dy, name, 13, LW)))


def hop(a, b, t, dur):
    (x1, y1), (x2, y2) = pts[a], pts[b]
    return during(t, t + 0.45 + dur + 0.25, move(t, t + 0.45, x1 - x2, y1 - y2, circle(x2, y2, 6, "#fff"), dur=dur))


# a short hop is quick, an ocean hop is slow
for start in (t_nodes + 0.1, t_drop + 0.1):
    p.append(hop(0, 1, start, 0.5))
    p.append(hop(1, 4, start + 0.75, 1.6))
    p.append(hop(4, 6, start + 2.6, 0.5))
    p.append(hop(6, 9, start + 3.35, 1.6))
    p.append(hop(9, 10, start + 5.2, 0.5))
p.append(pop(t_none, rect(12, 220, 170, 30, P, 15, LIME) + bold(97, 240, "no single owner", 13, LIME)))
p.append(pop(t_drop + 0.3, rect(196, 220, 152, 30, P, 15, CORAL) + bold(272, 240, "some are offline", 13, CORAL)))
p.append(caption("Thousands of nodes, one network.", t_why, y=280))
figs["ChainWorld"] = p

# ---------- 13. Messages take real time ----------
t_mem, t_memns, t_packet, t_ms, t_ratio, t_if, t_days = (
    T(13, "reading main memory", 1.0), T(13, "hundred nanoseconds", 3.0), T(13, "A packet", 4.5), T(13, "milliseconds", 7.5),
    T(13, "one and a half", 9.0), T(13, "If a memory", 11.0), T(13, "seventeen days", 13.5))
p = []
p.append(up(T(13, "In Peter", 0.5), rect(10, 12, 340, 62, P, 10, MID) + txt(22, 36, "main memory", 14, LW, "start")
            + rect(140, 22, 44, 34, MID, 6, LIME) + rect(214, 22, 44, 34, MID, 6, LIME) + line(186, 39, 212, 39, MUT, 2)
            + txt(162, 70, "CPU", 12) + txt(236, 70, "RAM", 12)))
p.append(move(t_mem + 0.5, t_mem + 0.7, -74, 0, circle(236, 39, 6, LIME), dur=0.15))
p.append(pop(t_memns, bold(308, 48, f"{MEM_NS} ns", 16, LIME)))
p.append(up(t_packet, rect(10, 84, 340, 104, P, 10, MID) + txt(44, 108, "US", 14, LW) + txt(316, 108, "Europe", 14, LW)
            + circle(44, 136, 15, LW) + circle(316, 136, 15, LW)
            + '<path d="M62 136 q13 -9 26 0 t26 0 t26 0 t26 0 t26 0 t26 0 t26 0 t26 0 t26 0" fill="none" stroke="#0f5a4d" stroke-width="3"/>'))
dur = 1.3
go = t_packet + 0.4
p.append(during(go, go + dur + 0.05, move(go, go, -224, 0, circle(286, 136, 8, CORAL), dur=dur)))
p.append(move(go + dur + 0.1, go + dur + 0.1, 224, 0, circle(62, 136, 8, CORAL), dur=dur))
p.append(pop(max(t_ms, go + 2 * dur), bold(180, 174, f"there and back: {OCEAN_MS} ms", 15, CORAL)))
p.append(pop(t_ratio, bold(180, 222, f"{RATIO:,}x longer", 24, LW)))
p.append(up(t_if, rect(24, 240, 130, 40, P, 8, LIME) + bold(89, 265, "read: 1 s", 14, LIME)))
p.append(fade(t_if + 0.4, line(160, 260, 196, 260, MUT, 2.5) + '<path d="M200 260 l-9 -5 v10 z" fill="#c4d8cc"/>'))
p.append(up(t_days, rect(206, 240, 130, 40, P, 8, CORAL) + bold(271, 265, f"trip: {DAYS} days", 14, CORAL)))
figs["OceanTrip"] = p


# ---------- 14 and 15. The fallacies ----------
def fallacy_row(i, t_show, t_strike, claim, icon):
    y = 12 + 62 * i
    x1 = 24 + len(claim) * 7.6
    q = [up(t_show, rect(10, y, 340, 52, P, 10, MID) + txt(22, y + 31, claim, 14, LW, "start"))]
    q.append(drawn(f"M20 {y + 27} L{x1:g} {y + 27}", t_strike, CORAL, 3))
    q.append(icon(t_strike + 0.2, y + 26))
    return "".join(q)


def cut_cable(t, y):
    return (fade(t - 0.2, line(236, y, 334, y, LIME, 4))
            + pop(t + 0.2, rect(272, y - 8, 24, 16, P, 0) + cross(284, y, 8)))


def slow_clock(t, y):
    return (fade(t - 0.2, line(236, y, 334, y, MID, 3, dash=True))
            + move(t, t, -70, 0, circle(318, y, 7, CORAL), dur=1.6)
            + pop(t + 0.8, txt(270, y - 11, "delay", 12, CORAL, weight=600)))


def full_pipe(t, y):
    q = [fade(t - 0.2, rect(262, y - 11, 72, 22, "none", 4, MUT))]
    for k in range(7):
        x = 270 + 9 * k
        q.append(move(t + 0.12 * k, t + 0.12 * k, -34, 0, rect(x - 3, y - 7, 7, 14, LW, 2)))
    q.append(pop(t + 1.2, cross(246, y, 7)))
    return "".join(q)


def open_lock(t, y):
    shut = '<path d="M276 Y1 v-8 a9 9 0 0 1 18 0 v8" fill="none" stroke="#e6f5c8" stroke-width="3"/>'.replace("Y1", str(y - 2))
    opened = '<path d="M276 Y1 v-8 a9 9 0 0 1 18 0 v2" fill="none" stroke="#ff6f59" stroke-width="3" transform="translate(16 -3)"/>'.replace("Y1", str(y - 2))
    return fade(t - 0.2, rect(272, y - 2, 26, 20, LW, 4) + swap(t + 0.3, shut, opened))


rows = [("The network is reliable", "The network is reliable", "reliable", cut_cable),
        ("Latency is zero", "Latency the delay", "is zero", slow_clock),
        ("Bandwidth is infinite", "Bandwidth how much", "is infinite", full_pipe),
        ("The network is secure", "The network is secure", "secure", open_lock)]
p = [fallacy_row(i, T(14, "New designers", 0.5) + 0.35 * i, T(14, b, 2.2 + 2.2 * i), claim, icon) for i, (claim, a, b, icon) in enumerate(rows)]
p += [fade(T(14, a, 1.0 + 2.2 * i), rect(10, 12 + 62 * i, 340, 52, "none", 10, LIME)) for i, (claim, a, b, icon) in enumerate(rows)]
p.append(caption("Assume none of these.", T(14, "Each one breaks", 11.0), y=280))
figs["FallaciesFirst"] = p


def moved_server(t, y):
    return (fade(t - 0.2, rect(238, y - 14, 34, 28, "none", 5, MID, 2, dash=True) + rect(298, y - 14, 34, 28, "none", 5, MID, 2, dash=True))
            + move(t - 0.2, t + 0.3, -60, 0, rect(298, y - 14, 34, 28, LW, 5) + bold(315, y + 5, "S3", 13, G), dur=0.9))


def many_admins(t, y):
    q = []
    for k, x in enumerate((252, 286, 320)):
        q.append(pop(t + 0.3 * k, circle(x, y - 7, 7, LIME) + f'<path d="M{x - 12} {y + 17} a12 12 0 0 1 24 0 z" fill="{LIME}"/>'))
    return "".join(q)


def costs(t, y):
    return (fade(t - 0.2, txt(240, y + 4, "cost", 12, MUT) + rect(258, y - 7, 76, 14, MID, 4))
            + g("grow", t + 0.2, rect(258, y - 7, 62, 14, CORAL, 4)))


def unalike(t, y):
    return (pop(t, rect(240, y - 12, 24, 24, LW, 4)) + pop(t + 0.25, circle(287, y, 13, LIME))
            + pop(t + 0.5, f'<path d="M322 {y - 14} l15 26 h-30 z" fill="{CORAL}"/>'))


rows = [("The layout never changes", "The layout", "never changes", moved_server),
        ("There is one administrator", "There is one", "one administrator", many_admins),
        ("Moving data costs nothing", "Moving data", "costs nothing", costs),
        ("Every machine is alike", "Every machine", "is alike", unalike)]
p = [fallacy_row(i, 0.4 + 0.25 * i, T(15, b, 1.3 + 2.0 * i), claim, icon) for i, (claim, a, b, icon) in enumerate(rows)]
p += [fade(T(15, a, 0.5 + 2.0 * i), rect(10, 12 + 62 * i, 340, 52, "none", 10, LIME)) for i, (claim, a, b, icon) in enumerate(rows)]
t_chain, t_lie = T(15, "a chain shows", 9.0), T(15, "Some nodes can", 13.0)
p.append(during(t_chain, t_lie, txt(180, 280, "A chain: many operators, many clients.", 14, LIME, weight=600)))
p.append(fade(t_lie + 0.3, txt(180, 280, "Lying nodes: the Blockchain BFT shorts.", 14, LIME, weight=600)))
figs["FallaciesRest"] = p

# ---------- 16. One plus a backup ----------
t_load, t_room, t_backup, t_extra, t_learn, t_hard = (
    T(16, "carry your load", 1.0), T(16, "room to spare", 2.5), T(16, "add a backup", 4.0), T(16, "Every extra", 5.5),
    T(16, "learn that", 9.0), T(16, "the hard part", 10.5))
p = []
p.append(swap(t_learn, server(100, 30, "main", w=130, h=76, state="main", fs=20), server(100, 30, "main", w=130, h=76, state="dead", fs=20)))
p.append(txt(100, 128, f"load: {QUIET} of {PER} a second", 13, LW))
p.append(rect(35, 138, 130, 14, MID, 4))
p.append(g("grow", t_load, rect(35, 138, 130 * QUIET / PER, 14, LIME, 4)))
p.append(pop(t_room, rect(35 + 130 * QUIET / PER + 2, 138, 130 * (PER - QUIET) / PER - 2, 14, "none", 3, LW, 2) + bold(152, 170, "spare", 13, LW)))
p.append(pop(t_backup, server(282, 46, "backup", w=104, h=60, fs=15)))
p.append(fade(t_backup + 0.3, line(168, 76, 228, 76, MUT, 2, dash=True)))
# each extra machine adds ways to fail
p.append(during(t_extra, t_learn, fade(t_extra, txt(180, 200, "each extra machine adds:", 13, LW))))
for k, (label, x) in enumerate((("lost link", 66), ("slow reply", 180), ("paused", 294))):
    p.append(during(t_extra + 0.3 + 0.35 * k, t_learn, rect(x - 52, 212, 104, 30, P, 8, CORAL) + txt(x, 232, label, 13, CORAL, weight=600)))
p.append(during(t_learn, t_learn + 30, move(t_learn, t_learn, -58, 0, circle(226, 76, 6, CORAL))))
p.append(pop(t_learn + 0.6, circle(282, 140, 18, CORAL) + bold(282, 147, "?", 20, INK)))
p.append(fade(t_learn + 0.8, txt(282, 184, "dead, or slow?", 14, LW, weight=600)))
p.append(up(t_hard, rect(30, 216, 300, 36, P, 10, LIME) + bold(180, 239, "Keep it simple while one is enough.", 14, LIME)))
p.append(txt(352, 18, "toy model", 12, MUT, "end"))
figs["OnePlusBackup"] = p

os.makedirs(OUT, exist_ok=True)
for name, parts in figs.items():
    body = "\n".join(parts) + "\n"
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body)
print("wrote", len(figs), "figures")
