"""Generate the ds-backpressure short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/ds-backpressure/figures.py \
           src/components/shorts/figures/ds-backpressure
Numbers are parsed from the sims' .out files. Animation timings come from the narration's
word timings in public/shorts/ds-backpressure/audio/manifest.json; without it, placeholders.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "ds-backpressure"
G, P, MID, LW, LIME, CORAL, INK, MUT = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59",
                                        "#2a0a05", "#c4d8cc")


# ---------- numbers from the sims ----------
def read_out(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def nums(text, pattern):
    found = re.findall(pattern, text)
    assert len(found) == 1, (pattern, found)
    return found[0]


OV = read_out("overload")
RATE, SERVE, GIVE_UP, CAP, BIG = (int(v) for v in nums(
    OV, r"setup: (\d+) arrive and (\d+) finish a second, give up after (\d+) s, lines of (\d+) and (\d+)"))
IN10, IN30, IN60 = (int(nums(OV, rf"after {s} s, (\d+) requests inside")) for s in (10, 30, 60))
W60 = float(nums(OV, r"arriving at 60 s is done ([\d.]+) s later"))
FIRST_LATE = float(nums(OV, r"comes too late was asked at ([\d.]+) s"))
SENT, USEFUL = (int(v) for v in nums(OV, r"of (\d+) requests in two minutes, (\d+) answered"))
REFUSED, USEFUL20 = (int(v) for v in nums(OV, r"line of 20: (\d+) refused, (\d+) answered"))
WORST20 = float(nums(OV, r"worst wait ([\d.]+) s"))
USEFUL1000 = int(nums(OV, r"line of 1000: \d+ refused, (\d+) answered"))
assert (IN60, SENT, USEFUL, USEFUL20, REFUSED, USEFUL1000) == (121, 1440, 295, 1220, 220, 295)

LT = read_out("little")
L_RATE, L_TIME, L_IN = nums(LT, r"(\d+) a second x ([\d.]+) s inside = (\d+) inside")
L_MANY, L_RATE2, L_WAIT = nums(LT, r"(\d+) inside at (\d+) a second = (\d+) s each")

CV = read_out("curve")
CURVE = {int(p): int(v) for p, v in re.findall(r"(\d+)% busy: formula (\d+)", CV)}
assert CURVE == {50: 2, 80: 5, 95: 20, 99: 100}

BR = read_out("breaker")
TIMEOUT, TRIP, OPEN_FOR = (int(v) for v in nums(BR, r"setup: (\d+) s timeout, trips after (\d+) failures, stays open (\d+) s"))
DEAD_NO = int(nums(BR, r"no breaker: (\d+) calls"))
DEAD_YES = int(nums(BR, r"breaker: (\d+) calls sent to the dead service, \d+"))
assert (DEAD_NO, DEAD_YES) == (300, 26)

MP = read_out("mempool")
ROOM = int(nums(MP, r"room for (\d+), a block"))
FULL = [int(v) for v in re.findall(r":(\d+)", nums(MP, r"full pool: (.*)"))]
NEW_IN = int(nums(MP, r"new g offering (\d+): added, f dropped"))
NEW_NO = int(nums(MP, r"new h offering (\d+): refused"))
TAKEN = [int(v) for v in re.findall(r":(\d+)", nums(MP, r"next block takes: (.*)"))]
SLOTS = int(nums(MP, r"= (\d+) slots"))
assert FULL == [9, 7, 6, 5, 4, 3] and (NEW_IN, NEW_NO, SLOTS) == (8, 2, 6144) and TAKEN == [9, 8, 7]

BF = read_out("basefee")
N_FULL, N_EMPTY, DENOM = (int(v) for v in nums(BF, r"setup: (\d+) full blocks then (\d+) empty, largest change 1/(\d+)"))
FEES = [float(v) for v in re.findall(r"block\s+\d+: ([\d.]+)", BF)]
assert len(FEES) == 21 and FEES[0] == 100.0 and round(FEES[10]) == 325 and round(FEES[20]) == 85

BL = read_out("backlog")
RUSH_S = int(nums(BL, r"a rush of (\d+) s"))
PEAK = int(nums(BL, r"busy minute: (\d+)"))
SPARE = int(nums(BL, r"spare capacity afterwards: (\d+)"))
DRAIN = int(nums(BL, r"drained (\d+) s"))
assert (PEAK, SPARE, DRAIN) == (1200, 30, 40)

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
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
    """Shows from t_in and leaves at t_out."""
    return g("out", max(t_out, t_in + 0.4), fade(t_in, inner))


def move(t_show, t_move, dx, dy, inner, dur=None):
    """inner shows at t_show, offset by (dx, dy), and slides home starting at t_move."""
    extra = f";--dx:{dx:g}px;--dy:{dy:g}px" + (f";animation-duration:{dur:g}s" if dur else "")
    return fade(t_show, g("move", t_move, inner, extra))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def path(d, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    return path(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", color, w, dash)


def drawn(d, delay, color=LW, w=2.5, dur=None):
    extra = f";animation-duration:{dur:g}s" if dur else ""
    return (f'<path class="draw" style="--d:{delay:.2f}s{extra}" pathLength="1" d="{d}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def head(x1, y1, x2, y2, color):
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    bx, by = x2 - 9 * ux, y2 - 9 * uy
    return f'<path d="M{x2:.1f} {y2:.1f} L{bx - 5 * uy:.1f} {by + 5 * ux:.1f} L{bx + 5 * uy:.1f} {by - 5 * ux:.1f} Z" fill="{color}"/>'


def arrow(x1, y1, x2, y2, delay, color=LW):
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", delay, color) + fade(delay + 0.45, head(x1, y1, x2, y2, color))


def cross(x, y, r=8, color=CORAL, w=4):
    return path(f"M{x - r:g} {y - r:g} l{2 * r} {2 * r} M{x + r:g} {y - r:g} l{-2 * r} {2 * r}", color, w)


def chip(cx, cy, w, s, fill=LIME, ink=G, fs=13, h=24):
    return rect(cx - w / 2, cy - h / 2, w, h, fill, 6) + bold(cx, cy + fs * 0.36, s, fs, ink)


def outline(cx, cy, w, s, stroke=LIME, ink=LW, fs=13, h=26, fill=P):
    return rect(cx - w / 2, cy - h / 2, w, h, fill, 7, stroke) + bold(cx, cy + fs * 0.36, s, fs, ink)


def caption(s, d, color=LIME, y=289, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def server(x, y, name, sub="", stroke=LIME, ink=LW, w=72, h=62, dash=False, fill=P):
    out = rect(x, y, w, h, fill, 11, stroke, 2.5, dash)
    out += bold(x + w / 2, y + (27 if sub else h / 2 + 7), name, 19, ink)
    if sub:
        out += txt(x + w / 2, y + 48, sub, 12, MUT)
    return out


def sq(x, y, fill=LW, s=16):
    return rect(x, y, s, s, fill, 3)


def line_of(n, x_right, y, cols, fill=LW, s=14, gap=4):
    """n squares of a queue, the front at the right, filling columns top to bottom."""
    out = []
    for i in range(n):
        col, row = divmod(i, cols)
        out.append(sq(x_right - s - col * (s + gap), y + row * (s + gap), fill, s))
    return out


figs = {}

# ---------- 1. Cover ----------
p = [bold(92, 36, f"{RATE} a second in", 15, CORAL), bold(304, 36, f"{SERVE} out", 15, LIME)]
p.append(arrow(20, 56, 170, 56, 0.2, CORAL) + arrow(272, 56, 340, 56, 0.4, LIME))
p.append(server(268, 92, "S1", "busy", w=76, h=78))
for i, s in enumerate(line_of(22, 250, 96, 2, LW, 16, 4)):
    p.append(pop(0.3 + 0.07 * i, s))
p.append(txt(22, 204, "time to answer", 13, MUT, "start", 600))
p.append(rect(22, 214, 316, 24, P, 7, MID))
p.append(g("grow", 0.8, rect(22, 214, 280, 24, CORAL, 7), ";animation-duration:2s"))
p.append(caption("a little too much, for too long", 2.4, y=276, fs=15))
figs["Cover"] = p

# ---------- 2. The puzzle ----------
t_fin = T(2, "can finish ten", 1.5)
t_rush = T(2, "A rush sends", 3.0)
t_stop = T(2, "stops waiting", 5.5)
t_rests = T(2, "never rests", 7.0)
t_toy = T(2, "our toy model", 9.0)
t_first = T(2, "after the first", 10.5)
t_late = T(2, "too late", 13.0)
p = [server(268, 20, "S1", f"{SERVE} a second", w=80, h=66)]
p.append(fade(0.4, txt(12, 24, "wallets", 13, MUT, "start", 600)))
p.append(fade(t_fin, arrow(232, 53, 264, 53, t_fin, LIME)))
p.append(fade(t_rush, bold(72, 24, f"send {RATE} a second", 13, CORAL, "start")))
for i, s in enumerate(line_of(20, 226, 36, 2, LW, 14, 3)):
    p.append(pop(t_rush + 0.12 * i, s))
p.append(fade(t_stop, outline(70, 112, 120, f"gives up: {GIVE_UP} s", CORAL, CORAL)))
p.append(fade(t_rests, txt(236, 108, "S1 busy", 13, MUT) + rect(160, 116, 180, 16, P, 5, MID))
         + g("grow", t_rests + 0.2, rect(160, 116, 180, 16, LIME, 5)) + pop(t_rests + 1.2, bold(336, 108, "100%", 14, LIME)))
# a time line: answers asked after 24.6 s are all late
X0, X1, SPAN = 24, 336, 60.0
xl = X0 + (X1 - X0) * FIRST_LATE / SPAN
p.append(fade(t_toy, txt(180, 164, "when each request was asked (toy)", 13, MUT) + line(X0, 214, X1, 214, MUT, 2)
              + "".join(line(X0 + (X1 - X0) * s / SPAN, 210, X0 + (X1 - X0) * s / SPAN, 218, MUT, 2)
                        + txt(X0 + (X1 - X0) * s / SPAN, 236, f"{s} s", 12, MUT) for s in (0, 20, 40, 60))))
p.append(g("grow", t_first, rect(X0, 184, xl - X0, 22, LIME, 5)) + fade(t_first + 0.5, bold((X0 + xl) / 2, 200, "in time", 13, G)))
p.append(g("grow", t_late - 0.4, rect(xl + 2, 184, X1 - xl - 2, 22, CORAL, 5)) + fade(t_late + 0.3, bold((xl + X1) / 2, 200, "too late", 14, INK)))
p.append(pop(t_late + 0.8, bold(xl, 258, f"{FIRST_LATE:.1f} s", 14, CORAL) + line(xl, 182, xl, 244, CORAL, 2, True)))
p.append(caption("busy, and useless", t_late + 1.4, CORAL, y=288, fs=15))
figs["FlatOut"] = p

# ---------- 4. The line grows ----------
t_shop = T(4, "coffee shop", 0.3)
t_arr = T(4, "Twelve people", 2.0)
t_srv = T(4, "ten get served", 3.5)
t_grow = T(4, "grows by two", 5.0)
t_s1 = T(4, "does the same", 9.0)
t_min = T(4, "After a minute", 10.5)
t_wait = T(4, "waits twelve", 14.0)
p = [fade(t_shop, txt(180, 22, "each minute at the coffee shop", 13, MUT))]
p.append(pop(t_arr, chip(72, 48, 96, f"+{RATE} arrive", CORAL, INK, 14, 28)))
p.append(pop(t_srv, chip(180, 48, 96, f"{SERVE} served", LIME, G, 14, 28)))
p.append(pop(t_grow, outline(288, 48, 96, f"+{RATE - SERVE} stay", CORAL, CORAL, 14, 28)))
p.append(fade(t_s1, txt(180, 90, "on S1, the same each second", 13, LW, weight=600) + line(40, 242, 320, 242, MUT, 2)))
for k, (sec, n, t) in enumerate(((10, IN10, t_s1 + 0.4), (30, IN30, t_s1 + 1.0), (60, IN60, t_min))):
    x = 66 + 90 * k
    h = 125 * n / IN60
    p.append(fade(t, txt(x + 22, 262, f"{sec} s", 13, MUT)))
    p.append(up(t, rect(x, 242 - h, 44, h, CORAL if sec == 60 else LW, 5) + bold(x + 22, 234 - h, str(n), 15, CORAL if sec == 60 else LW)))
p.append(pop(t_wait, chip(104, 134, 164, f"new one waits {W60:.0f} s", CORAL, INK, 13, 30)))
p.append(caption("more in than out: no end", t_wait + 0.9, y=288, fs=13))
figs["GrowingLine"] = p

# ---------- 5. Little's law ----------
t_count = T(5, "average number", 1.0)
t_arrive = T(5, "how fast", 2.5)
t_long = T(5, "times how long", 4.0)
t_ten = T(5, "Ten arrive", 6.0)
t_half = T(5, "half a second", 7.5)
t_five = T(5, "five are inside", 9.0)
t_turn = T(5, "Turn it round", 10.5)
t_fifty = T(5, "Fifty inside", 11.5)
t_stays = T(5, "stays five", 13.5)
p = [fade(t_count, bold(66, 30, "inside", 16, LIME)) + fade(t_arrive, bold(120, 30, "=", 18, LW) + bold(182, 30, "arrivals", 16, LW))
     + fade(t_long, bold(246, 30, "×", 18, LW) + bold(304, 30, "time", 16, LW))]
p.append(rect(110, 52, 140, 100, P, 12, LW) + txt(180, 71, "the system", 13, MUT))
p.append(fade(t_ten, bold(52, 92, f"{L_RATE} a second", 13, LW) + arrow(14, 108, 104, 108, t_ten, LW)))
p.append(fade(t_five + 0.3, arrow(256, 108, 346, 108, t_five + 0.3, LW)))
for i in range(5):
    cx = 134 + 23 * i
    p.append(move(t_ten + 0.2 * i, t_ten + 0.2 * i + 0.05, 20 - cx, 0, circle(cx, 108, 8, LIME), dur=0.8))
p.append(pop(t_half, outline(180, 137, 100, f"{L_TIME} s each", MID, MUT, 13, 22)))
p.append(pop(t_five, bold(310, 80, f"{L_IN} inside", 15, LIME)))
p.append(fade(t_turn, line(20, 172, 340, 172, MID, 2, True) + txt(180, 190, "turned round", 13, MUT)))
p.append(pop(t_fifty, chip(72, 222, 100, f"{L_MANY} inside", CORAL, INK, 14, 34)))
p.append(fade(t_fifty + 0.8, bold(136, 229, "÷", 20, LW) + chip(208, 222, 110, f"{L_RATE2} a second", P, LW, 14, 34)))
p.append(fade(t_stays, bold(276, 229, "=", 20, LW)) + pop(t_stays + 0.2, chip(318, 222, 60, f"{L_WAIT} s", CORAL, INK, 16, 34)))
p.append(caption("a long line is a long wait", t_stays + 1.0, y=282))
figs["InsideCount"] = p

# ---------- 6. The curve ----------
t_bunch = T(6, "bunch up", 0.3)
t_model = T(6, "textbook model", 3.0)
t_half_busy = T(6, "Half busy", 5.0)
t_80 = T(6, "At eighty", 8.0)
t_95 = T(6, "At ninety five", 9.5)
t_99 = T(6, "At ninety nine", 11.0)
t_slack = T(6, "no slack", 13.0)
XA, XB, YB, YT = 46, 336, 238, 44


def cx_of(rho):
    return XA + (XB - XA) * (rho - 0.40) / 0.60


def cy_of(v):
    return YB - (YB - YT) * v / 100.0


p = [txt(12, 20, "time until done, job takes 1 s", 13, MUT, "start"), line(XA, YB, XB + 6, YB, MUT, 2), line(XA, YB, XA, YT - 12, MUT, 2)]
for r in (0.5, 0.8, 0.95):
    p.append(txt(cx_of(r) - (6 if r == 0.95 else 0), 258, f"{int(r * 100)}%", 12, MUT))
p.append(txt(XB + 2, 258, "99%", 12, MUT))
p.append(txt(180, 279, "how busy the server is", 13, MUT, weight=600))
pts = [(0.40 + 0.005 * i) for i in range(119)]                  # 40% to 99%
d = "M" + " L".join(f"{cx_of(r):.1f} {cy_of(1 / (1 - r)):.1f}" for r in pts)
p.append(drawn(d, t_model, MUT, 3, dur=2.2))
steps = ((0.50, CURVE[50], t_half_busy, LIME), (0.80, CURVE[80], t_80, LIME), (0.95, CURVE[95], t_95, CORAL), (0.99, CURVE[99], t_99, CORAL))
for (r, v, t, col), dx, dy in zip(steps, (0, 0, -26, -34), (-14, -16, -6, 10)):
    p.append(pop(t, circle(cx_of(r), cy_of(v), 6, col) + bold(cx_of(r) + dx, cy_of(v) + dy, f"{v} s", 16, col)))
p.append(fade(t_slack, bold(150, 90, "near full,", 15, CORAL) + bold(150, 110, "no slack left", 15, CORAL)))
p.append(fade(t_bunch, txt(150, 148, "arrivals bunch up", 13, MUT)))
figs["BusyCurve"] = p

# ---------- 7. Work for people who left ----------
t_rush = T(7, "gets the rush", 0.6)
t_nolim = T(7, "no limit", 2.0)
t_ask = T(7, "Alice asks", 3.5)
t_give = T(7, "gives up after", 5.5)
t_reach = T(7, "reaches her", 7.5)
t_anyway = T(7, "work anyway", 9.0)
t_retry = T(7, "Wallets that retry", 10.5)
t_toy = T(7, "In our toy", 14.0)
p = [server(276, 36, "N1", f"{SERVE} a second", w=72, h=66)]
p.append(fade(0.3, rect(12, 30, 56, 80, P, 10, LW) + bold(40, 75, "Alice", 14, LW)))
for i, s in enumerate(line_of(20, 266, 52, 2, MUT, 12, 3)):
    p.append(pop(t_rush + 0.07 * i, s))
p.append(fade(t_nolim, txt(177, 30, "a line with no limit", 13, LW, weight=600)))
# Alice's request joins the back of the line, and is served last
p.append(move(t_ask, t_ask + 0.05, -76, -2, g("out", t_reach, chip(108, 90, 20, "A", LIME, G, 13, 20)), dur=0.9))
p.append(fade(t_reach, move(t_reach, t_reach + 0.05, -156, -23, chip(264, 67, 20, "A", LIME, G, 13, 20), dur=1.0)))
p.append(fade(t_ask, txt(12, 134, "Alice waits", 13, MUT, "start", 600) + rect(96, 122, 130, 16, P, 5, MID)))
p.append(g("grow", t_give - 0.3, rect(96, 122, 130 * GIVE_UP / W60, 16, CORAL, 5), ";animation-duration:0.8s"))
p.append(pop(t_give + 0.4, bold(232, 135, f"gives up at {GIVE_UP} s", 13, CORAL, "start")))
p.append(fade(t_reach, txt(12, 164, "N1 gets there", 13, MUT, "start", 600) + rect(108, 152, 130, 16, P, 5, MID)))
p.append(g("grow", t_reach + 0.3, rect(108, 152, 130, 16, LW, 5), ";animation-duration:1s"))
p.append(pop(t_reach + 1.3, bold(244, 165, f"at {W60:.0f} s", 13, LW, "start")))
p.append(during(t_anyway, t_retry, move(t_anyway, t_anyway + 0.05, 200, -130, chip(100, 194, 76, "answer", CORAL, INK), dur=1.0)))
p.append(during(t_anyway + 1.0, t_retry, bold(234, 199, "nobody waiting", 14, CORAL)))
p.append(fade(t_retry, bold(150, 199, "retries join the line too", 14, CORAL)))
for i in range(6):
    p.append(pop(t_retry + 0.3 + 0.18 * i, sq(104 - 15 * (i // 2), 52 + 15 * (i % 2), CORAL, 12)))
p.append(fade(t_toy, txt(12, 234, "answered in time (toy, 2 minutes)", 13, MUT, "start") + rect(12, 244, 336, 26, P, 7, MID)))
p.append(g("grow", t_toy + 0.5, rect(12, 244, 336 * USEFUL / SENT, 26, CORAL, 7)))
p.append(fade(t_toy + 1.4, bold(336, 262, f"{USEFUL} of {SENT:,}", 14, LW, "end")))
figs["LateWork"] = p

# ---------- 8. Cap the line ----------
t_twenty = T(8, "only twenty", 0.8)
t_full = T(8, "line is full", 3.0)
t_no = T(8, "says no", 4.0)
t_or = T(8, "makes the sender", 5.0)
t_back = T(8, "Pushing the load", 6.5)
t_bp = T(8, "backpressure", 8.0)
t_toy = T(8, "In our toy", 9.5)
t_two = T(8, "two a second", 12.0)
t_alc = T(8, "Alchemy", 14.0)
t_429 = T(8, "four twenty nine", 16.0)
p = [server(276, 32, "N1", f"{SERVE} a second", w=72, h=66)]
p.append(fade(t_twenty, txt(194, 24, f"room for {CAP}", 13, LW, weight=600)))
for i in range(CAP):
    col, row = divmod(i, 2)
    x, y = 252 - col * 15, 50 + row * 17
    p.append(fade(t_twenty + 0.03 * i, rect(x, y, 12, 14, "none", 3, MID, 1.5)))
    p.append(pop(t_twenty + 0.8 + 0.09 * i, rect(x, y, 12, 14, LW, 3)))
p.append(pop(t_full, outline(196, 104, 84, "full", CORAL, CORAL, 14, 24)))
p.append(fade(t_full, rect(12, 36, 60, 58, P, 10, LW) + bold(42, 70, "sender", 13, LW)))
p.append(during(t_full + 0.2, t_no + 0.7, move(t_full + 0.2, t_full + 0.25, -30, 0, chip(96, 65, 20, "?", LIME, G, 14, 22), dur=0.6)))
p.append(pop(t_no, cross(96, 65, 9)))
p.append(move(t_no + 0.7, t_no + 0.75, 54, -47, chip(42, 112, 56, "no", CORAL, INK, 14, 24), dur=0.7))
p.append(fade(t_or, txt(12, 148, "or: wait before sending", 13, MUT, "start")))
p.append(fade(t_back, arrow(150, 112, 76, 112, t_back, CORAL)))
p.append(pop(t_bp, chip(266, 134, 156, "backpressure", LIME, G, 16, 32)))
p.append(fade(t_toy, rect(12, 166, 162, 58, P, 10, LIME) + bold(93, 191, f"{USEFUL20:,} in time", 16, LIME) + txt(93, 212, "0 late (toy)", 13, MUT)))
p.append(fade(t_two, rect(186, 166, 162, 58, P, 10, CORAL) + bold(267, 191, f"{REFUSED} refused", 16, CORAL) + txt(267, 212, f"{RATE - SERVE} a second", 13, MUT)))
p.append(fade(t_alc, txt(12, 254, "Alchemy, over your limit:", 13, MUT, "start", 600)))
p.append(pop(t_429, chip(180, 276, 236, "429 Too Many Requests", CORAL, INK, 15, 30)))
figs["CappedLine"] = p

# ---------- 9. Load shedding ----------
t_shed = T(9, "load shedding", 0.8)
t_eq = T(9, "Not all requests", 2.5)
t_rep = T(9, "history report", 4.0)
t_pay = T(9, "Alice's payment", 5.5)
t_google = T(9, "Google sorts", 7.0)
t_lower = T(9, "lower ones sooner", 10.0)
t_cost = T(9, "Even a refusal", 12.0)
t_cheap = T(9, "keep it cheap", 13.0)
t_sd = T(9, "System Design", 14.0)
p = [server(276, 56, "N1", "full", CORAL, LW, w=72, h=66)]
p.append(pop(t_shed, chip(180, 20, 150, "load shedding", LIME, G, 15, 28)))
p.append(fade(t_eq, outline(92, 62, 160, "history report", MID, MUT, 14, 28)))
p.append(fade(t_eq + 0.3, outline(92, 100, 160, "Alice's payment", LIME, LW, 14, 28)))
p.append(fade(t_rep, arrow(176, 62, 214, 62, t_rep, CORAL)) + pop(t_rep + 0.5, cross(232, 62, 9)))
p.append(fade(t_pay, arrow(176, 100, 270, 100, t_pay, LIME)) + pop(t_pay + 0.6, bold(228, 92, "served", 13, LIME)))
p.append(fade(t_google, txt(12, 138, "Google's four levels", 13, MUT, "start", 600)))
for i, name in enumerate(("critical plus", "critical", "sheddable plus", "sheddable")):
    y = 148 + 30 * i
    p.append(fade(t_google + 0.25 * i, rect(12, y, 176, 24, P, 6, MID) + bold(100, y + 17, name, 13, LW)))
for i, at in ((3, t_lower), (2, t_lower + 0.7)):
    y = 148 + 30 * i
    name = ("critical plus", "critical", "sheddable plus", "sheddable")[i]
    p.append(fade(at, rect(12, y, 176, 24, CORAL, 6) + bold(100, y + 17, name, 13, INK)))
p.append(fade(t_lower + 0.4, bold(272, 251, "refused first", 14, CORAL) + arrow(220, 246, 192, 246, t_lower + 0.4, CORAL)))
p.append(fade(t_cost, txt(268, 164, "a refusal", 13, MUT) + txt(268, 182, "costs a little", 13, MUT)))
p.append(pop(t_cheap, chip(268, 196 + 4, 112, "keep it cheap", P, LIME, 13, 24)))
p.append(caption("refuse early, and cheaply", t_cheap + 0.6, y=289, fs=13))
figs["DropOrder"] = p

# ---------- 10. Circuit breaker ----------
t_down = T(10, "is down", 1.0)
t_wait = T(10, "waits two seconds", 2.5)
t_cnt = T(10, "counts the failures", 4.0)
t_five = T(10, "After five", 5.5)
t_fail = T(10, "fail at once", 7.0)
t_ten = T(10, "After ten seconds", 8.5)
t_trial = T(10, "one trial call", 9.5)
t_close = T(10, "closes again", 11.5)
t_toy = T(10, "In our toy", 13.0)
t_26 = T(10, "twenty six", 14.0)
t_300 = T(10, "three hundred", 16.0)
p = [server(12, 40, "app", "Alice's", w=66, h=58)]
p.append(g("out", t_down, server(282, 40, "N1", "", w=66, h=58)))
p.append(fade(t_down, server(282, 40, "N1", "down", CORAL, CORAL, w=66, h=58)))
p.append(line(80, 69, 150, 69, MID, 2) + line(212, 69, 280, 69, MID, 2))
p.append(rect(150, 46, 62, 46, P, 8, LW) + txt(181, 64, "breaker", 12, MUT))
p.append(during(t_wait, t_cnt, bold(181, 26, f"{TIMEOUT} s timeout", 14, CORAL)))
for i in range(TRIP):
    p.append(pop(t_cnt + 0.28 * i, circle(157 + 12 * i, 81, 4, CORAL)))
for k, (name, t_on, t_off, col) in enumerate((("closed", 0.0, t_five, LIME), ("open", t_five, t_trial, CORAL), ("half-open", t_trial, t_close, LW))):
    x = 72 + 108 * k
    p.append(outline(x, 132, 96, name, MID, MUT, 13, 28))
    lit = chip(x, 132, 96, name, col, INK if col == CORAL else G, 14, 28)
    if k == 0:
        p.append(g("out", t_off, lit))
    else:
        p.append(g("out", t_off, fade(t_on, lit)))
p.append(fade(t_close, chip(72, 132, 96, "closed", LIME, G, 14, 28)))
p.append(during(t_fail, t_ten, bold(181, 166, "calls fail at once", 14, CORAL) + cross(116, 69, 8)))
p.append(during(t_ten, t_trial, bold(181, 166, f"pause: {OPEN_FOR} s", 14, LW)))
p.append(during(t_trial, t_close, bold(181, 166, "one trial call", 14, LW)))
p.append(during(t_trial, t_close, move(t_trial, t_trial + 0.05, -120, 0, chip(248, 69, 22, "?", LW, G, 14, 22), dur=1.0)))
p.append(fade(t_close, bold(181, 166, "it worked: close", 14, LIME)))
p.append(fade(t_toy, txt(12, 196, "calls that reached the dead node (toy)", 13, MUT, "start")))
p.append(fade(t_26, txt(12, 223, "breaker", 13, LW, "start", 600) + rect(100, 208, 200, 22, P, 6, MID)))
p.append(g("grow", t_26 + 0.2, rect(100, 208, 200 * DEAD_YES / DEAD_NO, 22, LIME, 6)) + fade(t_26 + 0.8, bold(346, 225, str(DEAD_YES), 16, LIME, "end")))
p.append(fade(t_300, txt(12, 255, "without", 13, LW, "start", 600) + rect(100, 240, 200, 22, P, 6, MID)))
p.append(g("grow", t_300 + 0.2, rect(100, 240, 200, 22, CORAL, 6)) + fade(t_300 + 0.8, bold(346, 257, str(DEAD_NO), 16, CORAL, "end")))
p.append(caption("stop waiting on what is broken", t_300 + 1.2, y=289, fs=13))
figs["BreakerStates"] = p

# ---------- 11. The mempool ----------
t_room = T(11, "limited room", 2.0)
t_wait = T(11, "may have to wait", 3.5)
t_pool = T(11, "in a mempool", 4.5)
t_own = T(11, "its own", 6.0)
t_bound = T(11, "pool is bounded", 7.0)
t_geth = T(11, "Geth's default", 9.0)
t_six = T(11, "six thousand", 11.0)
p = [txt(296, 30, "next block", 13, LW, weight=600) + rect(264, 42, 64, 132, P, 10, LIME, 2.5)]
for i in range(3):
    p.append(pop(t_room + 0.3 + 0.25 * i, rect(276, 54 + 40 * i, 40, 30, LIME, 5)))
p.append(rect(12, 42, 196, 132, P, 10, LW))
p.append(fade(t_pool, txt(108, 30, "mempool", 14, LW, weight=600)))
for i in range(12):
    col, row = i % 4, i // 4
    p.append(pop(t_wait + 0.12 * i, rect(26 + 44 * col, 50 + 34 * row, 34, 27, LW, 5)))
p.append(fade(t_wait, arrow(214, 108, 258, 108, t_wait, LIME)))
for k, (name, n, x) in enumerate((("N1", 7, 56), ("N2", 5, 180), ("N3", 6, 304))):
    out = rect(x - 48, 190, 96, 58, P, 8, MID) + bold(x, 208, f"{name}'s pool", 13, LW)
    out += "".join(rect(x - 41 + 12 * i, 218, 9, 20, LW, 2) for i in range(n))
    p.append(up(t_own + 0.3 * k, out))
p.append(pop(t_bound, outline(108, 163, 150, "a fixed size", CORAL, CORAL, 13, 22)))
p.append(fade(t_geth, txt(180, 270, "Geth's default, at the time of writing", 13, MUT)))
p.append(pop(t_six, bold(180, 292, f"{SLOTS:,} slots", 17, LIME)))
figs["WaitingRoom"] = p

# ---------- 12. A full pool ----------
t_hold = T(12, "holds six", 0.8)
t_alice = T(12, "Alice's transaction offers", 3.0)
t_in = T(12, "gets in", 5.0)
t_drop = t_in            # the cheapest leaves as the newcomer arrives
t_bob = T(12, "Bob offers", 8.0)
t_away = T(12, "turned away", 9.0)
t_block = T(12, "next block takes", 10.5)
t_name = T(12, "load shedding", 13.0)
t_cancel = T(12, "not cancelled", 15.0)
BASE, W, X = 196, 36, [18 + 46 * i for i in range(6)]


def bar(fee, x, col=LW, ink=LW):
    h = 14 * fee
    return rect(x, BASE - h, W, h, col, 5) + bold(x + W / 2, BASE - h - 7, str(fee), 15, ink)


p = [txt(147, 22, f"toy pool: room for {ROOM}, fee offered", 13, MUT)]
p.append(line(12, BASE + 2, 292, BASE + 2, MUT, 2))
order = FULL            # 9 7 6 5 4 3
p.append(up(t_hold, bar(9, X[0])))
# 7 6 5 4 move one place to the right to make room for 8
for i, fee in enumerate(order[1:5], start=1):
    p.append(up(t_hold + 0.12 * i, move(0, t_in + 0.6, X[i] - X[i + 1], 0, bar(fee, X[i + 1]))))
# 3 is dropped
p.append(g("out", t_drop, up(t_hold + 0.7, bar(order[5], X[5], CORAL, CORAL))))
fallen = '<g transform="translate(0 56)">' + bar(order[5], X[5], CORAL, CORAL) + '</g>'
p.append(during(t_drop, t_drop + 1.1, g("move", t_drop, fallen, ";--dx:0px;--dy:-56px;animation-duration:1.2s")))
# Alice's 8 arrives from the right
p.append(move(t_alice, t_in + 0.8, 318 - X[1] - W / 2, 16, bar(NEW_IN, X[1], LIME, LIME) + bold(X[1] + W / 2, BASE - 10, "Alice", 12, G), dur=0.9))
p.append(during(t_bob, t_away + 0.5, move(t_bob, t_bob + 0.05, 40, 0, bar(NEW_NO, 312 - W / 2, LW, LW), dur=0.6)))
p.append(fade(t_away + 0.6, bar(NEW_NO, 312 - W / 2, CORAL, CORAL)) + pop(t_away + 0.8, cross(312, 140, 10)))
p.append(fade(t_bob, txt(312, 214, "Bob", 13, LW, weight=600)))
p.append(fade(t_block, rect(X[0] - 6, 36, X[2] + W + 6 - (X[0] - 6), BASE - 30, "none", 9, LIME, 2.5, True)
              + bold((X[0] + X[2] + W) / 2, 214, "next block", 14, LIME)))
p.append(pop(t_name, chip(100, 250, 176, "shedding by price", P, LIME, 14, 30)))
p.append(pop(t_cancel, chip(266, 250, 148, "not cancelled", CORAL, INK, 14, 30)))
p.append(fade(t_cancel + 0.6, txt(180, 288, "another node may still hold it", 13, MUT)))
figs["PoolEviction"] = p

# ---------- 13. The base fee ----------
t_back = T(13, "pushes back", 0.5)
t_half = T(13, "half full", 2.5)
t_full = T(13, "A full block raises", 4.0)
t_empty = T(13, "an empty one lowers", 6.0)
t_toy = T(13, "ten full blocks take", 8.0)
t_325 = T(13, "three hundred and twenty five", 10.0)
t_ten = T(13, "ten empty ones", 12.0)
t_85 = T(13, "eighty five", 13.0)
BY, BT, TOP = 214, 40, 340.0
p = [txt(12, 20, "base fee, toy units", 13, MUT, "start"), line(14, BY, 350, BY, MUT, 2)]


def fee_bar(i, col):
    h = (BY - BT) * FEES[i] / TOP
    return rect(16 + 16 * i, BY - h, 12, h, col, 3)


p.append(fade(t_back, fee_bar(0, LW) + bold(22, BY - (BY - BT) * FEES[0] / TOP - 8, "100", 13, LW)))
for i in range(1, 11):
    p.append(up(t_toy + 0.2 * i, fee_bar(i, CORAL)))
p.append(pop(t_325, bold(16 + 16 * 10 + 6, BY - (BY - BT) * FEES[10] / TOP - 8, f"{FEES[10]:.0f}", 16, CORAL)))
for i in range(11, 21):
    p.append(up(t_ten + 0.14 * (i - 10), fee_bar(i, LIME)))
p.append(pop(t_85, bold(16 + 16 * 20 + 6, BY - (BY - BT) * FEES[20] / TOP - 8, f"{FEES[20]:.0f}", 16, LIME)))
p.append(during(t_half, t_toy, rect(40, 66, 80, 50, P, 8, LW) + rect(46, 72, 68, 19, "none", 4, MID, 1.5) + rect(46, 91, 68, 19, LW, 4)
                + bold(80, 134, "half full", 13, LW)))
p.append(during(t_full, t_toy, rect(146, 66, 80, 50, P, 8, CORAL) + rect(152, 72, 68, 38, CORAL, 4) + bold(186, 134, f"fee +1/{DENOM}", 14, CORAL)))
p.append(during(t_empty, t_toy, rect(252, 66, 80, 50, P, 8, LIME) + rect(258, 72, 68, 38, "none", 4, MID, 1.5) + bold(292, 134, f"fee −1/{DENOM}", 14, LIME)))
p.append(fade(t_toy, rect(32, 224, 160, 12, CORAL, 3) + txt(112, 254, f"{N_FULL} full blocks", 13, CORAL, weight=600)))
p.append(fade(t_ten, rect(192, 224, 160, 12, "none", 3, LIME, 1.5) + txt(272, 254, f"{N_EMPTY} empty", 13, LIME, weight=600)))
p.append(caption("the price slows the senders", t_85 + 0.8, y=287))
figs["BaseFee"] = p

# ---------- 14. The indexer ----------
t_copy = T(14, "copies chain events", 0.5)
t_matter = T(14, "must not lose one", 2.5)
t_shed = T(14, "cannot shed", 4.0)
t_pace = T(14, "own pace", 5.5)
t_part = T(14, "Part seventeen", 7.5)
t_chain = T(14, "chain holds", 9.0)
t_min = T(14, "busy minute", 10.5)
t_1200 = T(14, "twelve hundred", 12.0)
t_spare = T(14, "thirty a second", 13.5)
t_forty = T(14, "forty seconds", 15.5)
p = [fade(t_copy, txt(12, 30, "chain", 13, MUT, "start", 600))]
for i in range(6):
    p.append(fade(t_copy + 0.1 * i, rect(58 + 26 * i, 16, 22, 22, LW, 4)))
p.append(server(266, 8, "idx", "", w=82, h=40))
p.append(fade(t_copy + 0.7, arrow(214, 27, 260, 27, t_copy + 0.7, LIME)))
p.append(during(t_matter, t_min, chip(68, 70, 108, "no event lost", LIME, G)))
p.append(during(t_shed, t_min, chip(186, 70, 108, "no shedding", CORAL, INK)))
p.append(during(t_pace, t_min, bold(292, 74, "own pace", 14, LIME)))
p.append(during(t_part, t_min, txt(292, 94, "keeps its offset", 13, MUT)))
p.append(during(t_chain, t_min, bold(180, 122, "the chain holds the backlog", 14, LW)))
# backlog over time
GX, GY, SX, SY = 50, 250, 2.5, 120 / 1200
p.append(fade(t_min, txt(12, 118, "events waiting (toy)", 13, MUT, "start") + line(GX, GY, 340, GY, MUT, 2) + line(GX, GY, GX, 124, MUT, 2)
              + txt(GX, 268, "0", 12, MUT) + txt(GX + SX * RUSH_S, 268, f"{RUSH_S} s", 12, MUT) + txt(GX + SX * (RUSH_S + DRAIN), 268, f"{RUSH_S + DRAIN} s", 12, MUT)))
p.append(drawn(f"M{GX} {GY} L{GX + SX * RUSH_S:g} {GY - SY * PEAK:g}", t_min + 0.3, CORAL, 4, dur=1.4))
p.append(pop(t_1200, bold(GX + SX * RUSH_S, GY - SY * PEAK - 10, f"{PEAK:,}", 16, CORAL)))
p.append(drawn(f"M{GX + SX * RUSH_S:g} {GY - SY * PEAK:g} L{GX + SX * (RUSH_S + DRAIN):g} {GY}", t_spare, LIME, 4, dur=1.4))
p.append(fade(t_spare, bold(306, 190, f"{SPARE} a second", 13, LIME) + bold(306, 208, "spare", 13, LIME)))
p.append(pop(t_forty, chip(180, 288, 190, f"caught up in {DRAIN} s", LIME, G, 14, 24)))
figs["IndexerBacklog"] = p

# ---------- 15. A longer line ----------
t_ref = T(15, "Refusals look bad", 0.3)
t_k = T(15, "to a thousand", 2.0)
t_none = T(15, "nothing is refused", 3.5)
t_295 = T(15, "two hundred ninety five", 5.5)
t_same = T(15, "same as with no limit", 8.0)
t_stores = T(15, "stores work", 10.0)
t_google = T(15, "Google's reliability", 12.0)
t_queues = T(15, "System Design", 15.0)
p = [txt(12, 24, f"answered in time, of {SENT:,} (toy)", 13, MUT, "start")]
rows = ((f"room for {CAP}", USEFUL20, t_ref, LIME), (f"room for {BIG:,}", USEFUL1000, t_k, CORAL), ("no limit", USEFUL, t_same, CORAL))
for i, (label, v, t, col) in enumerate(rows):
    y = 38 + 62 * i
    p.append(fade(t, txt(12, y + 14, label, 14, LW, "start", 600) + rect(12, y + 20, 288, 26, P, 7, MID)))
    grow_at = t + 0.3 if i != 1 else t_295
    p.append(g("grow", grow_at, rect(12, y + 20, 288 * v / SENT, 26, col, 7)) + fade(grow_at + 0.8, bold(348, y + 39, f"{v:,}", 16, col, "end")))
p.append(pop(t_none, chip(214, 108, 116, "0 refused", P, LW, 13, 20)))
p.append(pop(t_stores, chip(180, 240, 250, "a queue stores work, no more", CORAL, INK, 14, 28)))
p.append(fade(t_google, bold(180, 280, "steady traffic: keep lines short", 14, LIME)))
figs["LongerLine"] = p

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, parts in figs.items():
    svg = "\n".join(x for x in parts if x)
    assert "{" not in svg and "}" not in svg, name
    for tag in re.findall(r"<[a-z]+[^>]*>", svg):
        assert tag.count("class=") <= 1, (name, tag)
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print("wrote", len(figs), "figures", "with word timings" if CARDS else "with placeholder timings")
