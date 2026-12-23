"""Generate the sd-payment-flow short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-payment-flow/figures.py src/components/shorts/figures/sd-payment-flow
Every amount and count comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py checks against
real runs. Animation timings come from the narration's word timings in
public/shorts/sd-payment-flow/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-payment-flow"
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
sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402
import _pay  # noqa: E402


def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def one(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


def usd(cents):
    return f"${int(cents) // 100}"


HND, KEYS, EST, SET, REP, WLK = (read(n + ".out") for n in ("handlers", "keys", "estimates", "settle", "report", "walk"))
WRONG = one(HND, r"overwrite: wrong final state (\d+), illegal moves in \d+")[0]
RIGHT = one(HND, r"forward only: wrong final state (\d+), illegal moves in \d+, captured twice \d+")[0]
PAYMENTS = int(one(HND, r"payments (\d+)")[0])
TWICE = one(KEYS, r"new key each try: held more than once (\d+)")[0]
ONE_TWICE = one(KEYS, r"one key per payment: holds \d+, held more than once (\d+)")[0]
PER_DAY = int(one(EST, r"per day (\d+)")[0])
AVG = one(EST, r"average per second ([\d.]+)")[0]
DAY_SECONDS = int(one(EST, r"seconds per day (\d+)")[0])
PEAKX = one(EST, r"peak factor (\d+)")[0]
PEAK = one(EST, r"peak per second (\d+)")[0]
ROWS, ROWB = one(EST, r"rows (\d+) of (\d+) bytes")
TBY = one(EST, r"terabytes per year ([\d.]+)")[0]
ITEMS = [(m.group(1), int(m.group(2))) for m in (re.fullmatch(r"item (\w+) (-?\d+)", l) for l in SET) if m]
NET = one(SET, r"net (\d+)")[0]
ROWS_REP = [m.groups() for m in (re.fullmatch(r"order (\d+) amount (\d+) ours (\w+) report (\w+)", l) for l in REP) if m]
MISSED = one(REP, r"missed capture: order (\d+)")[0]
ORDER, CENTS, KEY = one(WLK, r"order (\d+) amount (\d+) key (\w+): created")
HOLDS, AVAIL, BAL = one(WLK, r"retry: same answer, holds (\d+), authorized, available (\d+) of (\d+)")
AMT = usd(CENTS)
HOLD_DAYS, DISPUTE_DAYS, RETRY_DAYS = _facts.ONLINE_HOLD_DAYS, _facts.DISPUTE_DAYS, _facts.WEBHOOK_RETRY_DAYS


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, way, color=LW, s=5):
    """Arrow head with its tip at (x, y); way is r, l, d or u."""
    p = dict(r=f"M{x - s} {y - s} L{x} {y} L{x - s} {y + s}", l=f"M{x + s} {y - s} L{x} {y} L{x + s} {y + s}",
             d=f"M{x - s} {y - s} L{x} {y} L{x + s} {y - s}", u=f"M{x - s} {y + s} L{x} {y} L{x + s} {y + s}")[way]
    return line(p, color, 2.5)


def arrow(x1, y1, x2, y2, color=LW, d=None):
    way = ("r" if x2 > x1 else "l") if y1 == y2 else ("d" if y2 > y1 else "u")
    path = f"M{x1} {y1} L{x2} {y2}"
    if d is None:
        return line(path, color) + head(x2, y2, way, color)
    return drawn(path, d, color) + g("fade", d + 0.45, head(x2, y2, way, color))


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def envelope(x, y, w, h, label, fill=LW, ink=G):
    """A message drawn as an envelope; (x, y) is its top left corner."""
    out = rect(x, y, w, h, fill, 7) + line(f"M{x + 4:g} {y + 4:g} L{x + w / 2:g} {y + 14:g} L{x + w - 4:g} {y + 4:g}", ink, 1.8)
    return out + txt(x + w / 2, y + h - 7, label, 13, ink, weight=600)


def node(x, y, w, h, label, fill=P, stroke=LW, ink=LW, fs=14):
    return rect(x, y, w, h, fill, 10, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, weight=600)


def join(*parts):
    return "\n".join(parts)


# ---------- shared layout: the four parties ----------
PX = [8, 96, 184, 272]
PW = 80


def parties(y, lit=()):
    out = []
    for i, (x, a, b) in enumerate(zip(PX, ["shop", "processor", "card", "Alice's"], [None, None, "network", "bank"])):
        out.append(rect(x, y, PW, 52, P, 10, MID))
        if b:
            out.append(txt(x + 40, y + 23, a, 13, LW, weight=600) + txt(x + 40, y + 40, b, 13, LW, weight=600))
        else:
            out.append(txt(x + 40, y + 31, a, 13, LW, weight=600))
        if i < 3:
            out.append(line(f"M{x + PW} {y + 26} H{PX[i + 1]}", MID, 3))
    for i, t in lit:
        out.append(g("fade", t, rect(PX[i], y, PW, 52, "none", 10, LIME, 3)))
    return join(*out)


# ---------- shared layout: shop, processor and the order record ----------
def pair(y=20, proc_extra=""):
    return join(node(8, y, 108, 46, "shop"), node(244, y, 108, 46, "processor"), proc_extra)


def record(y, status_parts, x=8, w=164, title=None):
    """The shop's row for one order. status_parts is the SVG for its status line."""
    return join(rect(x, y, w, 66, "#fff", 8), txt(x + w / 2, y + 22, title or f"order {ORDER}: {AMT}", 13, G, weight=600),
                status_parts)


def status(x, y, s, bad=False, w=140):
    return rect(x, y, w, 28, CORAL if bad else LIME, 7) + txt(x + w / 2, y + 19, s, 14, INK if bad else G, weight=600)


# ---------- shared layout: the state machine ----------
SM = dict(created=(34, 12, 140), authorized=(34, 72, 140), captured=(34, 132, 140), settled=(34, 192, 140),
          canceled=(226, 42, 122), refunded=(226, 162, 122))


def state_box(name, fill=P, stroke=LW, ink=LW):
    x, y, w = SM[name]
    return node(x, y, w, 34, name, fill, stroke, ink)


def state_lit(name, t, bad=False):
    return g("pop", t, state_box(name, CORAL if bad else LIME, CORAL if bad else LIME, INK if bad else G))


def edge(a, b, d=None, color=LW):
    ax, ay, aw = SM[a]
    bx, by, bw = SM[b]
    if ax == bx:
        return arrow(ax + 70, ay + 34, ax + 70, by - 2, color, d)
    y1, y2 = ay + 17, by + 17
    if by > ay:                                   # main column to a side state below
        sy = y1 + (6 if (a, b) == ("captured", "refunded") else 0)
        path = f"M{ax + aw} {sy} L{bx - 3} {y2 - 4}"
    else:
        sy = y1 - (6 if (a, b) == ("settled", "refunded") else 0)
        path = f"M{ax + aw} {sy} L{bx - 3} {y2 + 4}"
    ex, ey = path.split("L")[1].split()
    ex, ey = float(ex), float(ey)
    tip = circle(ex, ey, 4, color)
    if d is None:
        return line(path, color) + tip
    return drawn(path, d, color) + g("fade", d + 0.45, tip)


assert set(SM) == set(_pay.ALLOWED)
EDGES = [(a, b) for a, targets in _pay.ALLOWED.items() for b in targets]

figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, rect(120, 10, 120, 92, "#fff", 14) + txt(180, 36, f"{AMT}.00", 17, G, weight=600)
      + rect(134, 50, 92, 36, LIME, 10) + txt(180, 74, "Pay", 18, G, weight=600)),
    drawn("M180 106 V138 m-7 -7 l7 7 l7 -7", 0.6, LIME, 3),
    g("fade", 0.9, parties(146)),
    g("up", 1.3, pill(8, 224, 160, 34, "today: a hold", P, LW)),
    g("up", 1.7, pill(192, 224, 160, 34, "later: money", P, LIME, LIME)),
    g("fade", 2.0, arrow(170, 241, 188, 241, LIME)),
)

# ---------- 2 the problem ----------
n = 2
tp, tn, tb, ta = (T(n, "asks a payment", 3.0), T(n, "asks a card", 6.5), T(n, "network asks", 8.5), T(n, "Then approved", 10.5))


def token(x, label, fill, ink):
    return rect(x, 168, 80, 30, fill, 15) + txt(x + 40, 188, label, 13, ink, weight=600)


req = move(tp, -88, 0, move(tn, -88, 0, move(tb, -88, 0, token(272, f"{AMT}?", LW, G))))
back = move(ta + 0.3, 88, 0, move(ta + 0.9, 88, 0, move(ta + 1.5, 88, 0, token(8, "approved", LIME, G))))
figs["AlicePays"] = join(
    rect(8, 8, 80, 82, "#fff", 12), txt(48, 31, "Alice", 13, G, weight=600),
    rect(18, 42, 60, 30, LIME, 8), txt(48, 62, "Pay", 14, G, weight=600),
    txt(200, 40, "Bob's shop sells shoes", 14, MUT), txt(200, 62, f"price {AMT}", 14, LW, weight=600),
    during(T(n, "taps Pay", 2.0), ta + 2.0, circle(78, 42, 9, "none", CORAL, 3)),
    parties(110, [(0, T(n, "taps Pay", 2.0)), (1, tp + 0.3), (2, tn + 0.3), (3, tb + 0.3)]),
    during(T(n, "taps Pay", 2.0), ta, req),
    g("fade", ta, back),
    g("pop", ta + 2.0, circle(70, 82, 13, LIME) + tick(70, 82, G, 3)),
    cap("the question goes out, the answer comes back", ta + 2.0, fs=14),
)

# ---------- 3 requirements ----------
n = 3
rows = [("charged at most once", T(n, "Alice is never", 2.0)), ("no payment gets lost", T(n, "No payment", 4.0)),
        ("the shop knows each state", T(n, "shop always", 5.5)), ("Alice is not left waiting", T(n, "not left waiting", 8.0))]
reqs = []
for i, (s, t) in enumerate(rows):
    y = 20 + 52 * i
    reqs.append(g("up", t, rect(20, y, 320, 42, P, 10, LIME if i < 3 else MID) + txt(62, y + 27, s, 15, LW, "start", weight=600)
                  + circle(40, y + 21, 11, LIME if i < 3 else MID) + txt(40, y + 26, i + 1, 13, G if i < 3 else LW, weight=600)))
figs["FourNeeds"] = join(*reqs, cap("being right comes before being fast", T(n, "Being right", 10.5), y=262))

# ---------- 4 how big ----------
n = 4
t1, t2, t3, t4 = (T(n, "one million", 3.0), T(n, "about twelve", 5.0), T(n, "peak is", 6.5), T(n, "Keep five", 9.0))
ty = T(n, "a year is", 12.0)
figs["HowBig"] = join(
    txt(180, 20, "made-up numbers for the example", 13, MUT),
    g("up", t1, pill(70, 30, 220, 34, f"{PER_DAY:,} payments a day", P, LW, LW, 14)),
    g("fade", t2 - 0.3, arrow(180, 66, 180, 86) + txt(192, 81, f"÷ {DAY_SECONDS:,} seconds", 12, MUT, "start")),
    g("pop", t2, pill(96, 90, 168, 34, f"{round(float(AVG))} a second", P, LIME, LIME, 16)),
    g("fade", t3, arrow(180, 126, 180, 146) + txt(192, 141, f"× {PEAKX} at peak", 12, MUT, "start")),
    g("pop", t3 + 0.3, pill(96, 150, 168, 34, f"{PEAK} a second", P, LIME, LIME, 16)),
    g("up", t4, txt(180, 210, f"{ROWS} rows × {ROWB} bytes each", 14, LW)),
    g("pop", ty, pill(96, 220, 168, 34, f"{TBY} TB a year", LIME, LIME, G, 16)),
    cap("modest size, strict rules", T(n, "Modest", 14.0)),
)

# ---------- 5 authorization ----------
n = 5
tc, tm, ty_, th, tn0 = (T(n, "card is valid", 3.0), T(n, "has the money", 4.5), T(n, "says approved", 6.5),
                        T(n, "aside", 8.0), T(n, "Nothing has moved", 9.0))
free_w = 304 * int(AVAIL) / int(BAL)
figs["BankHolds"] = join(
    parties(10, [(3, 0.3)]),
    txt(28, 92, f"Alice's account: {usd(BAL)}", 14, LW, "start", weight=600),
    rect(28, 102, 304, 40, LIME, 8),
    g("fade", th, rect(28 + free_w, 102, 304 - free_w, 40, CORAL, 8)
      + txt(28 + free_w + (304 - free_w) / 2, 127, f"held {AMT}", 13, INK, weight=600)),
    during(0.3, th, txt(180, 127, f"free {usd(BAL)}", 14, G, weight=600)),
    g("fade", th + 0.3, txt(28 + free_w / 2, 127, f"free {usd(AVAIL)}", 14, G, weight=600)),
    g("up", tc, rect(28, 156, 148, 34, P, 8, MID) + tick(46, 173) + txt(64, 178, "card is valid", 13, LW, "start")),
    g("up", tm, rect(184, 156, 148, 34, P, 8, MID) + tick(202, 173) + txt(220, 178, "money is there", 13, LW, "start")),
    g("pop", ty_, pill(110, 200, 140, 32, "approved", LIME, LIME, G, 15)),
    g("fade", tn0, txt(180, 256, "Bob's shop received: $0", 14, MUT)),
    cap("authorization: a hold", th + 0.5),
)

# ---------- 6 capture, clearing, settlement ----------
n = 6
tcap, tbat, tclr, tset, tsum = (T(n, "shop captures", 1.0), T(n, "joins a batch", 4.0), T(n, "called clearing", 8.0),
                                T(n, "banks settle", 9.5), T(n, "three sales", 12.0))
items = []
for i, (who, cents) in enumerate(ITEMS):
    y = 70 + 34 * i
    s = f"{who} {usd(cents)}" if cents > 0 else f"{who} refund {usd(-cents)}"
    items.append(g("up", tbat + 0.3 * i, rect(12, y, 132, 28, "#fff", 6) + txt(78, y + 19, s, 13, G, weight=600)))
figs["MoneyLater"] = join(
    g("pop", tcap, pill(12, 14, 132, 32, f"capture {AMT}", LIME, LIME, G, 14)),
    g("fade", tbat, txt(78, 62, "today's batch", 12, MUT)),
    *items,
    g("fade", tclr, rect(8, 66, 140, 140, "none", 10, LW, 2, True) + arrow(154, 138, 196, 138)
      + txt(252, 130, "clearing:", 14, LW, weight=600) + txt(252, 150, "records swap", 14, LW, weight=600)),
    g("fade", tset, node(12, 224, 96, 36, "Alice's bank", P, MID, LW, 13) + node(252, 224, 96, 36, "shop's bank", P, MID, LW, 13)),
    drawn("M112 242 H246", tset + 0.3, LIME, 4), g("fade", tset + 0.8, head(248, 242, "r", LIME, 7)),
    g("fade", tset + 0.5, txt(180, 262, "settlement", 13, MUT)),
    g("pop", tsum, pill(132, 208, 96, 28, f"net {usd(NET)}", LIME, LIME, G, 14)),
    cap("records first, money after", tset + 0.6, y=288),
)

# ---------- 7 first design ----------
n = 7
tk, tcall, tlater, tok = (T(n, "one status", 2.0), T(n, "calls the processor", 4.0), T(n, "sends messages", 7.0),
                          T(n, "It works", 10.0))
figs["OneField"] = join(
    pair(20),
    g("fade", tk, record(150, "", 98, 164)),
    during(tk + 0.2, tcall + 1.0, status(110, 180, "created")),
    g("fade", tcall, arrow(120, 34, 240, 34) + txt(180, 27, "authorize", 13, LW)),
    g("fade", tcall + 0.6, arrow(240, 54, 120, 54, LIME) + txt(180, 71, "approved", 13, LIME)),
    during(tcall + 1.0, tlater + 1.0, status(110, 180, "authorized")),
    g("fade", tcall + 0.8, drawn("M62 68 V120 H180 V146", tcall + 0.8)),
    g("fade", tlater, move(tlater + 0.3, 150, -60, envelope(232, 92, 110, 38, "captured")) ),
    g("fade", tlater + 1.0, status(110, 180, "captured")),
    cap("write down whatever comes last", tok, y=260),
)

# ---------- 8 what breaks ----------
n = 8
tcapd, told, tover, tjob, tgone, tpaid = (T(n, "is captured", 2.0), T(n, "old message", 4.5), T(n, "writes it over", 7.0),
                                          T(n, "cleanup job", 9.0), T(n, "her order is gone", 12.5), T(n, "Alice has paid", 11.5))
figs["LateMessage"] = join(
    pair(20),
    record(108, ""),
    during(0.2, tover, g("pop", tcapd, status(20, 138, "captured"))),
    during(tover, tgone, status(20, 138, "authorized", True)),
    g("fade", tgone, status(20, 138, "canceled", True)),
    g("fade", told, move(told + 0.3, 0, -0.01, move(told + 0.6, 120, 0, envelope(186, 80, 126, 38, "authorized", CORAL, INK)))),
    g("fade", told + 0.3, txt(249, 136, "sent long ago", 12, CORAL)),
    g("up", tjob, rect(196, 148, 156, 46, P, 10, CORAL) + txt(274, 168, "nightly cleanup", 13, LW, weight=600)
      + txt(274, 186, "cancel uncaptured", 12, MUT)),
    g("fade", tjob + 0.6, arrow(192, 171, 176, 171, CORAL)),
    g("up", tpaid, rect(8, 196, 344, 44, P, 10, MID) + txt(24, 224, f"Alice's card: charged {AMT}", 14, LW, "start", weight=600)),
    g("pop", tgone, txt(336, 224, "no shoes", 14, CORAL, "end", weight=600)),
    cap("the last message is not the latest news", tgone + 0.4, y=272, color=CORAL, fs=14),
)

# ---------- 10 the state machine ----------
n = 10
ts = [T(n, "Created", 4.0), T(n, "then authorized", 5.0), T(n, "then captured", 6.0), T(n, "then settled", 7.0)]
tcan, texp, tref, tnot = (T(n, "be canceled", 8.5), T(n, "expires", 11.0), T(n, "be refunded", 13.0), T(n, "Nothing else", 15.0))
when = {("created", "authorized"): ts[1] - 0.2, ("authorized", "captured"): ts[2] - 0.2, ("captured", "settled"): ts[3] - 0.2,
        ("created", "canceled"): tcan, ("authorized", "canceled"): tcan + 0.2, ("captured", "refunded"): tref,
        ("settled", "refunded"): tref + 0.2}
assert set(when) == set(EDGES)
figs["StateMachine"] = join(
    g("fade", ts[0], state_box("created")), g("fade", ts[1], state_box("authorized")),
    g("fade", ts[2], state_box("captured")), g("fade", ts[3], state_box("settled")),
    *[edge(a, b, when[(a, b)]) for a, b in EDGES],
    g("fade", tcan + 0.3, state_box("canceled", P, CORAL)),
    g("fade", texp, txt(287, 94, "or expires,", 12, MUT) + txt(287, 110, f"about {HOLD_DAYS} days online", 12, MUT)),
    g("fade", tref + 0.3, state_box("refunded", P, CORAL)),
    cap("no arrow, no move", tnot, y=262),
)

# ---------- 11 one key ----------
n = 11
tsv, tc1, tlost, tre, tknow, tone, ttoy = (T(n, "saves the order", 3.0), T(n, "then calls", 5.0), T(n, "reply is lost", 6.0),
                                          T(n, "asks again", 7.5), T(n, "knows the key", 10.0), T(n, "One hold", 12.0),
                                          T(n, "In our toy", 14.0))
figs["OneKey"] = join(
    pair(14),
    g("up", tsv, record(104, txt(90, 156, f"key {KEY}", 14, G, code=True))),
    g("fade", tc1, arrow(120, 28, 240, 28) + txt(180, 21, f"key {KEY}", 12, LW, code=True)),
    g("up", tc1 + 0.6, rect(202, 104, 150, 66, P, 8, LW) + txt(277, 126, "saved answers", 12, MUT)
      + txt(277, 154, f"{KEY}: approved", 13, LIME, code=True)),
    during(tlost - 0.3, tre, arrow(240, 44, 190, 44, CORAL) + cross(172, 44) + txt(180, 68, "reply lost", 13, CORAL)),
    g("fade", tre, arrow(120, 44, 240, 44) + txt(180, 61, "same key again", 12, LW)),
    g("pop", tknow, rect(202, 104, 150, 66, "none", 8, LIME, 3)),
    g("fade", tknow + 0.6, arrow(240, 76, 120, 76, LIME) + txt(180, 93, "approved", 13, LIME)),
    g("pop", tone, pill(108, 184, 144, 32, f"holds on Alice: {HOLDS}", LIME, LIME, G, 14)),
    g("fade", ttoy, txt(180, 238, f"toy, {PAYMENTS:,} payments, held more than once", 13, MUT)),
    g("up", ttoy + 1.5, pill(30, 248, 140, 34, f"new key: {TWICE}", P, CORAL, CORAL, 14)),
    g("up", ttoy + 3.5, pill(190, 248, 140, 34, f"one key: {ONE_TWICE}", P, LIME, LIME, 14)),
)

# ---------- 12 webhooks ----------
n = 12
tw, tslow, ttwice, tord, tsig, tq, tans, twork = (
    T(n, "is a webhook", 2.0), T(n, "take days", 5.0), T(n, "arrive twice", 7.5), T(n, "out of order", 9.0),
    T(n, "check its signature", 10.5), T(n, "save it to", 12.0), T(n, "answer success", 13.5), T(n, "work through", 15.5))


def msg(i, label, t, fill=LW, ink=G):
    """A message leaves the processor and lands in slot i of the queue."""
    x = 14 + 112 * i
    return g("fade", t, move(t + 0.2, 242 - x, -74, envelope(x, 140, 108, 38, label, fill, ink)))


figs["WebhookInbox"] = join(
    pair(18),
    g("fade", tw, arrow(240, 41, 120, 41, LIME) + txt(180, 33, "webhook", 14, LIME, weight=600)),
    g("fade", tslow, txt(298, 82, "bank debit: days", 12, MUT)),
    rect(8, 134, 344, 50, "none", 10, MID, 2, True),
    g("fade", tq, txt(180, 202, "shop's queue", 13, MUT)),
    msg(0, "captured", ttwice - 1.0), msg(1, "captured", ttwice), msg(2, "authorized", tord, CORAL, INK),
    g("fade", ttwice + 0.6, txt(180, 128, "twice", 13, LW, weight=600)),
    g("fade", tord + 0.6, txt(292, 128, "out of order", 13, CORAL, weight=600)),
    g("up", tsig, pill(8, 214, 108, 34, "1 signature", P, LW)),
    g("up", tq, pill(126, 214, 108, 34, "2 queue it", P, LW)),
    g("up", tans, pill(244, 214, 108, 34, "3 reply OK", LIME, LIME, G)),
    g("fade", tans + 0.3, arrow(120, 58, 240, 58) + txt(180, 76, f"{_facts.WEBHOOK_OK_STATUS} OK", 13, LW, code=True)),
    cap("then work through the queue", twork),
)

# ---------- 13 forward only ----------
n = 13
tlate, tcapt, tback, tsame, tok2, tfirst, ttake, ttoy, tnone = (
    T(n, "late authorized", 1.0), T(n, "already captured", 3.0), T(n, "leads back", 4.5), T(n, "nothing changes", 6.0),
    T(n, "reply with success", 7.5), T(n, "captured arrives first", 10.5), T(n, "take it", 12.5), T(n, "In our toy", 14.0),
    T(n, "only forward left", 19.0))
quiet = [state_box(s, P, MID, MUT) for s in ("created", "authorized", "captured", "settled")]
cx, cy, cw = SM["captured"]
figs["ForwardOnly"] = join(
    *quiet,
    edge("created", "authorized"), edge("authorized", "captured"), edge("captured", "settled"),
    during(tcapt - 1.0, tfirst, state_lit("captured", tcapt - 0.9)),
    during(tlate, tfirst, move(tlate + 0.3, 80, 0, envelope(218, 72, 122, 38, "authorized", CORAL, INK))),
    during(tback, tfirst, line("M32 149 C6 138 6 100 30 90", CORAL, 3, True) + head(32, 89, "r", CORAL) + cross(14, 119, 8)),
    during(tsame, tfirst, txt(279, 130, "ignored", 14, CORAL, weight=600)),
    during(tok2, tfirst, pill(230, 146, 98, 32, f"{_facts.WEBHOOK_OK_STATUS} OK", P, LIME, LIME, 14)),
    during(tfirst, ttake + 0.3, state_lit("created", tfirst)),
    g("fade", tfirst, move(tfirst + 0.3, 80, 0, envelope(218, 72, 122, 38, "captured", LIME, G))),
    drawn("M32 29 C6 45 6 130 30 148", ttake, LIME, 3), g("fade", ttake + 0.45, circle(30, 148, 4, LIME)),
    g("fade", ttake + 0.3, state_lit("captured", ttake + 0.3)),
    g("fade", ttake + 0.5, txt(279, 130, "jump ahead", 14, LIME, weight=600)),
    g("fade", ttoy, txt(180, 248, f"toy: {PAYMENTS:,} payments, ended wrong", 13, MUT)),
    g("up", ttoy + 2.0, pill(22, 256, 152, 34, f"overwrite: {WRONG}", P, CORAL, CORAL, 14)),
    g("up", tnone, pill(186, 256, 152, 34, f"forward only: {RIGHT}", P, LIME, LIME, 14)),
)

# ---------- 14 reconciliation ----------
n = 14
tret, tdown, tday, tmiss, tfeed, tpaid = (
    T(n, "for up to", 1.0), T(n, "down longer", 5.0), T(n, "every day", 8.0), T(n, "Order forty two", 12.0),
    T(n, "Feed it", 15.0), T(n, "become settled", 19.0))
tab = [txt(70, 72, "order", 12, MUT), txt(178, 72, "our records", 12, MUT), txt(294, 72, "report", 12, MUT)]
for i, (order, cents, ours, rep) in enumerate(ROWS_REP):
    y = 80 + 36 * i
    base = rect(8, y, 344, 30, P, 6) + txt(70, y + 20, f"{order}  {usd(cents)}", 13, LW)
    tab.append(g("fade", tday + 0.2 * i, base + txt(294, y + 20, rep, 13, LW)))
    if order == MISSED:
        tab.append(during(tday + 0.2 * i, tfeed + 0.6, txt(178, y + 20, ours, 13, LW)))
        tab.append(during(tmiss, tfeed + 0.6, rect(8, y, 344, 30, "none", 6, CORAL, 3)))
        tab.append(during(tfeed + 0.6, tpaid, txt(178, y + 20, rep, 13, LIME, weight=600)))
        tab.append(g("pop", tfeed + 0.6, rect(8, y, 344, 30, "none", 6, LIME, 3)))
    else:
        tab.append(during(tday + 0.2 * i, tpaid, txt(178, y + 20, ours, 13, LW)))
    tab.append(g("fade", tpaid + 0.15 * i, txt(178, y + 20, "settled", 13, LIME, weight=600)))
figs["MatchReport"] = join(
    g("up", tret, pill(18, 14, 154, 34, f"retries: {RETRY_DAYS} days", P, LW)),
    g("up", tdown, pill(188, 14, 154, 34, "then silence", P, CORAL, CORAL)),
    g("fade", tday, join(*tab[:3])),
    *tab[3:],
    g("pop", tfeed, pill(70, 232, 220, 32, "through the same machine", P, LIME, LIME, 13)),
    cap("the report catches what you missed", tpaid + 0.6, y=288),
)

# ---------- 15 the walk ----------
n = 15
ws = [T(n, "saves order", 1.0), T(n, "reply is lost", 5.0), T(n, "retry gets", 6.5), T(n, "shop captures", 9.5),
      T(n, "old authorized", 12.0), T(n, "report shows", 15.0)]
steps = ["created", "authorized", "captured", "settled"]
sx = [8, 96, 184, 272]


def stepbar(lit):
    out = []
    for i, (s, x) in enumerate(zip(steps, sx)):
        out.append(rect(x, 190, 80, 34, P, 8, MID) + txt(x + 40, 212, s, 13, MUT))
        if i < 3:
            out.append(line(f"M{x + 80} 207 H{sx[i + 1]}", MID, 3))
    for i, t in lit:
        out.append(g("pop", t, rect(sx[i], 190, 80, 34, LIME, 8) + txt(sx[i] + 40, 212, steps[i], 13, G, weight=600)))
    return join(*out)


figs["WholeWalk"] = join(
    pair(18),
    g("up", ws[0], record(96, txt(90, 148, f"key {KEY}", 14, G, code=True))),
    during(ws[0] + 0.5, ws[2], arrow(120, 32, 240, 32) + txt(180, 25, "authorize", 13, LW)),
    during(ws[1], ws[2], arrow(240, 50, 190, 50, CORAL) + cross(172, 50)),
    during(ws[2], ws[3], arrow(120, 32, 240, 32) + txt(180, 25, "same key", 13, LW)
           + arrow(240, 50, 120, 50, LIME) + txt(180, 68, "approved", 13, LIME)),
    during(ws[3], ws[4], arrow(120, 32, 240, 32, LIME) + txt(180, 25, "capture", 13, LIME, weight=600)),
    during(ws[3] + 0.8, ws[4], pill(204, 108, 140, 34, "shoes ship", P, LIME, LIME, 14)),
    during(ws[4], ws[5], move(ws[4] + 0.3, 60, -30, envelope(204, 100, 140, 38, "authorized", CORAL, INK))
           + g("fade", ws[4] + 1.0, txt(274, 158, "ignored", 14, CORAL, weight=600))),
    g("up", ws[5], rect(204, 100, 140, 50, "#fff", 8) + txt(274, 121, "report", 13, G, weight=600)
      + txt(274, 140, f"{ORDER}: paid out", 13, G)),
    stepbar([(0, ws[0] + 0.3), (1, ws[2] + 0.6), (2, ws[3] + 0.5), (3, ws[5] + 0.6)]),
    cap(f"one order, one hold, one capture", ws[5] + 1.2, y=262),
)

# ---------- 16 ship when ----------
n = 16
tfin, tdis, tdays, tpull, twait, tship, tadd = (
    T(n, "not final", 1.0), T(n, "can dispute", 3.0), T(n, "one hundred twenty", 5.0), T(n, "pulled back", 8.0),
    T(n, "Waiting that long", 9.5), T(n, "ship once", 12.0), T(n, "disputed state", 15.0))
figs["ShipWhen"] = join(
    line("M24 92 H336", MID, 4),
    circle(36, 92, 8, LIME), txt(36, 72, "capture", 13, LIME, weight=600),
    g("fade", tfin, circle(116, 92, 8, LW) + txt(116, 72, "settled", 13, LW)),
    g("fade", tdays, drawn("M36 114 H330", tdays, CORAL, 5) + txt(183, 134, f"dispute: usually up to {DISPUTE_DAYS} days", 12, CORAL)
      + txt(183, 150, "counted from the payment", 12, MUT)),
    g("fade", tdis, circle(270, 92, 8, CORAL) + txt(270, 72, "dispute", 13, CORAL, weight=600)),
    g("fade", tpull, drawn("M270 58 C236 20 96 20 42 56", tpull, CORAL, 3) + g("fade", tpull + 0.5, circle(42, 56, 4, CORAL))
      + txt(156, 22, f"{AMT} pulled back", 13, CORAL, weight=600)),
    g("fade", twait, rect(188, 176, 160, 44, P, 10, MID) + txt(268, 203, f"wait {DISPUTE_DAYS} days?", 14, MUT)
      + cross(336, 176, 8)),
    g("pop", tship, rect(12, 176, 160, 44, LIME, 10) + txt(92, 203, "ship on capture", 14, G, weight=600)),
    g("fade", tadd, node(12, 238, 140, 34, "settled", P, LW, LW, 13) + arrow(156, 255, 204, 255, CORAL)
      + node(208, 238, 140, 34, "disputed", P, CORAL, CORAL, 13)),
)

# ---------- 17 stablecoin ----------
n = 17
twal, tchain, tnohold, tnocb, tref2, twait2 = (
    T(n, "wallet sends", 4.0), T(n, "on a chain", 5.5), T(n, "no hold", 8.0), T(n, "no chargebacks", 10.5),
    T(n, "A refund is", 12.0), T(n, "must wait", 16.0))
chain = []
for i in range(3):
    chain.append(g("pop", twait2 + 0.5 * i, rect(118 + 44 * i, 112, 36, 36, P, 6, LIME) + tick(136 + 44 * i, 130)))
figs["StableTransfer"] = join(
    node(8, 24, 108, 46, "Alice's wallet", "#fff", "#fff", G, 13), node(244, 24, 108, 46, "shop", P, LW, LW),
    g("fade", tchain, arrow(120, 47, 240, 47, LIME) + txt(180, 38, "on a chain", 13, LIME)),
    g("fade", twal, move(tchain + 0.3, -116, 0, circle(180, 74, 13, LIME) + txt(180, 79, "$", 15, G, weight=600))),
    g("fade", twait2 - 0.3, txt(180, 102, "wait until it will not be undone", 13, LW)),
    *chain,
    g("up", tnohold, pill(12, 166, 164, 34, "hold, then capture", P, MID, MUT) ),
    g("pop", tnohold + 0.5, cross(176, 166, 8)),
    g("up", tnocb, pill(184, 166, 164, 34, "chargeback", P, MID, MUT)),
    g("pop", tnocb + 0.5, cross(348, 166, 8)),
    g("fade", tref2, arrow(280, 236, 80, 236) + txt(180, 226, "refund: a new transfer", 13, LW)
      + node(8, 218, 68, 36, "wallet", P, MID, LW, 13) + node(284, 218, 68, 36, "shop", P, MID, LW, 13)),
    cap("no hold here, so wait for the chain", twait2 + 1.5, y=284),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"{len(figs)} figures in {OUT}" + ("" if CARDS else " (placeholder timings)"))
