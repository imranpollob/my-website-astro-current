"""Generate the sd-matching-engine short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-matching-engine/figures.py src/components/shorts/figures/sd-matching-engine
Every price, size, count and estimate comes from sims/*.out, which scripts/lang/check.py checks
against real runs. Animation timings come from the narration's word timings in
public/shorts/sd-matching-engine/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-matching-engine"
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
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


def one(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


EST, WLK, DBL, RUL, FAIL = (read(n) for n in ("estimates", "walk", "double", "rules", "failover"))
PEAK = int(one(EST, r"busiest market peak per second (\d+)")[0])
RESTING = int(one(EST, r"orders resting (\d+)")[0])
BYTES = int(one(EST, r"bytes per order (\d+)")[0])
BOOKMB = int(one(EST, r"book megabytes (\d+)")[0])
LOGGB = one(EST, r"log gigabytes per day ([\d.]+)")[0]
FILLS = [tuple(int(x) for x in m.groups()) for m in (re.fullmatch(r"trade with number (\d+): (\d+) at (\d+)", l) for l in WLK) if m]
REST_Q, REST_P = (int(x) for x in one(WLK, r"rests (\d+) at (\d+)"))
HOLD, PAID, HELD, FREED = (int(x) for x in one(WLK, r"hold (\d+) paid (\d+) still held (\d+) freed (\d+)"))
EV1, EV2 = (int(x) for x in one(WLK, r"events (\d+) to (\d+)"))
SOLD, HAD = (int(x) for x in one(DBL, r"no lock: (\d+) sold from (\d+)"))
LOCKED = int(one(DBL, r"with a lock: at most (\d+) a second")[0])
WAITING = int(one(DBL, r"peak \d+, waiting after one second of peak (\d+)")[0])
WANT, PRICE, SEES, SELLS, LEFT = (int(x) for x in one(DBL, r"each wants (\d+) from the ask at (\d+), sees (\d+), sells (\d+), left (\d+)"))
LOCK_MS = int(one(DBL, r"lock held per order ms (\d+)")[0])
MISSED = int(one(WLK, r"a follower that misses event (\d+) sees \d+ too early")[0])
WAS, NOW, OTHER = (int(x) for x in one(RUL, r"number 2 raises from (\d+) to (\d+) coins, number 3 has (\d+): .*"))
OLD_TERM, NEW_TERM = (int(x) for x in one(FAIL, r"term (\d+) write after term (\d+): refused"))
SIZE_A, SIZE_B, INCOMING = (int(x) for x in one(RUL, r"sizes (\d+) (\d+) incoming (\d+)"))
FIFO_A, FIFO_B = (int(x) for x in one(RUL, r"first in first out (\d+) (\d+)"))
PRO_A, PRO_B = (int(x) for x in one(RUL, r"pro rata (\d+) (\d+)"))

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402
from _engine import Engine  # noqa: E402

ORDERS = _facts.RESTING_ORDERS                 # (number, side, price, coins, owner)
A_NO, _, A_LIMIT, A_QTY, _ = _facts.ALICE
LMAX = _facts.LMAX_PER_SECOND
assert [f[0] for f in FILLS] == [2, 3, 1]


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


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, d, color=LW, w=2.5):
    """A straight arrow that draws itself at d."""
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    hx = [x2 - 8 * math.cos(a + s) for s in (-0.6, 0.6)]
    hy = [y2 - 8 * math.sin(a + s) for s in (-0.6, 0.6)]
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g} M{hx[0]:.1f} {hy[0]:.1f} L{x2:g} {y2:g} L{hx[1]:.1f} {hy[1]:.1f}", d, color, w)


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def lock(x, y, color=LIME):
    """A padlock centred on x, with its body from y to y + 20."""
    return line(f"M{x - 7:g} {y:g} v-6 a7 7 0 0 1 14 0 v6", color, 3) + rect(x - 12, y, 24, 20, color, 4) + circle(x, y + 9, 3, G)


def join(*parts):
    return "\n".join(parts)


# ---------- the order book ladder ----------
ROW = {103: 40, 102: 76, 101: 112, 100: 158, 99: 194}     # top of each price row
BX = [70, 166]                                            # queue slots, front of line first
BW, BH = 90, 30


def chip(x, y, no, coins, side, w=BW, h=BH):
    fill = LW if side == "sell" else LIME
    word = "coin" if coins == 1 else "coins"
    return rect(x, y, w, h, fill, 7) + txt(x + w / 2, y + h / 2 + 4.5, f"#{no} · {coins} {word}", 13, G, weight=600)


def slots():
    """number -> (x, y, coins, side) for the six waiting orders, in arrival order at each price."""
    used, out = {}, {}
    for no, side, price, coins, _ in ORDERS:
        k = used.get(price, 0)
        used[price] = k + 1
        out[no] = (BX[k], ROW[price], coins, side)
    return out


SLOTS = slots()


def axis(prices=(103, 102, 101, 100, 99), side_labels=True, divider=True):
    out = [txt(34, ROW[p] + 20, f"${p}", 14, LW, weight=600) for p in prices]
    if divider:
        out.append(line("M10 150 H262", MID, 2, True))
    if side_labels:
        out.append(txt(308, ROW[102] + 4, "asks", 14, LW, weight=600) + txt(308, ROW[102] + 20, "sell", 12))
        out.append(txt(308, ROW[100] + 24, "bids", 14, LIME, weight=600) + txt(308, ROW[100] + 40, "buy", 12))
    return join(*out)


def order_chip(no):
    x, y, coins, side = SLOTS[no]
    return chip(x, y, no, coins, side)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("fade", 0.1, axis(side_labels=False)),
    *[g("up", 0.3 + 0.12 * i, order_chip(o[0])) for i, o in enumerate(ORDERS)],
    g("pop", 1.3, pill(282, 96, 70, 62, "", LIME, LIME, G) + txt(317, 120, "Alice", 14, G, weight=600)
      + txt(317, 144, f"buy {A_QTY}", 17, G, weight=600)),
    arrow(279, 127, 263, 127, 1.6, LIME, 4),
    g("fade", 1.8, rect(66, 108, 194, 38, "none", 9, LIME, 3)),
    cap("price first, then time", 2.1, y=268, fs=18),
)

# ---------- 2 the problem ----------
t_al, t_most, t_sev, t_px, t_time, t_who, t_price, t_first = (
    T(2, "Alice wants", 0.3), T(2, "at most", 2.2), T(2, "Several people", 4.2), T(2, "different prices", 5.4),
    T(2, "different times", 7.0), T(2, "Who sells", 8.6), T(2, "what price", 9.8), T(2, "goes first", 11.0))
sellers = [o for o in ORDERS if o[1] == "sell"]
parts = [g("up", t_al, rect(10, 70, 118, 90, P, 12, LIME) + txt(69, 96, "Alice", 16, LW, weight=600)
           + txt(69, 124, f"buy {A_QTY} coins", 15, LIME, weight=600)),
         g("fade", t_most, txt(69, 148, f"at most ${A_LIMIT}", 13, LW)),
         g("fade", t_sev, txt(276, 20, "selling", 13, MUT))]
for i, (no, _, price, coins, _) in enumerate(sellers):
    y = 32 + 52 * i
    parts.append(g("up", t_sev + 0.15 * i, rect(200, y, 152, 40, P, 9, MID) + txt(220, y + 25, f"#{no}", 14, MUT, weight=600)
                   + txt(256, y + 25, f"{coins} " + ("coin" if coins == 1 else "coins"), 13, LW)))
    parts.append(g("fade", t_px, txt(324, y + 25, f"${price}", 15, LW, weight=600)))
parts += [g("fade", t_time, txt(200, 246, "#1 came first, #4 last", 13, MUT, "start")),
          g("pop", t_who, circle(164, 115, 20, CORAL) + txt(164, 123, "?", 22, INK, weight=600)),
          arrow(130, 115, 140, 115, t_who, LIME, 3),
          cap("who trades, at what price, who first?", t_first)]
figs["WhoSells"] = join(*parts)

# ---------- 3 requirements ----------
needs = [("one rule decides every trade", T(3, "One rule", 1.0)),
         ("no coin is sold twice", T(3, "No coin", 3.0)),
         ("answers come back fast", T(3, "Answers come", 4.6)),
         ("after a crash, the same book", T(3, "after a crash", 6.2))]
t_order = T(3, "Being correct", 8.6)
parts = []
for i, (s, t) in enumerate(needs):
    y = 14 + 52 * i
    correct = i != 2
    parts.append(g("up", t, rect(14, y, 332, 42, P, 10, MID) + circle(40, y + 21, 13, LIME if correct else MUT)
                   + txt(40, y + 26, i + 1, 14, G, weight=600) + txt(64, y + 26, s, 15, LW, "start", weight=600)))
    if correct:
        parts.append(g("fade", t_order, rect(14, y, 332, 42, "none", 10, LIME, 3)))
parts += [g("pop", t_order, pill(40, 228, 120, 32, "correct first", LIME, LIME, G, 14)),
          g("fade", t_order + 0.6, txt(190, 249, "then", 14, MUT) + pill(220, 228, 100, 32, "fast", P, MUT, MUT, 14))]
figs["FourNeeds"] = join(*parts)

# ---------- 4 estimates ----------
t_made, t_peak, t_mill, t_bytes, t_mb, t_mach, t_log = (
    T(4, "made up", 0.3), T(4, "busiest market", 2.0), T(4, "A million", 5.0), T(4, "two hundred bytes", 6.6),
    T(4, "That is", 8.6), T(4, "one machine", 10.2), T(4, "The log", 12.4))
dots = "".join(rect(20 + 16 * (i % 20), 92 + 13 * (i // 20), 11, 8, LW, 2) for i in range(60))
figs["BookInMemory"] = join(
    g("fade", t_made, pill(106, 6, 148, 24, "made-up numbers", P, MUT, MUT, 13)),
    g("up", t_peak, txt(180, 58, f"{PEAK:,} a second", 22, LW, weight=600) + txt(180, 76, "orders and cancels, busiest market", 12)),
    g("fade", t_mill, dots),
    g("fade", t_mill, txt(180, 148, f"{RESTING:,} orders waiting", 14, LW, weight=600)),
    g("fade", t_bytes, txt(180, 168, f"× {BYTES} bytes each", 13, MUT)),
    g("pop", t_mb, pill(100, 178, 160, 34, f"= {BOOKMB} MB", LIME, LIME, G, 18)),
    g("fade", t_mach, rect(14, 86, 332, 132, "none", 12, LIME, 2, True) + txt(340, 232, "fits in one machine's memory", 13, LIME, "end", 600)),
    g("up", t_log, rect(60, 244, 240, 36, P, 9, MID) + txt(180, 267, f"log: about {float(LOGGB):.0f} GB a day", 15, LW, weight=600)),
)

# ---------- 5 the order book ----------
t_book, t_bid, t_ask, t_sort, t_line, t_arr, t_wait, t_rest = (
    T(5, "order book", 1.0), T(5, "Buy orders", 2.4), T(5, "sell orders", 4.0), T(5, "sorted by price", 6.0),
    T(5, "own line", 7.6), T(5, "arrival order", 8.8), T(5, "cannot trade", 10.2), T(5, "resting", 12.6))
asks = [o for o in ORDERS if o[1] == "sell"]
bids = [o for o in ORDERS if o[1] == "buy"]
figs["TwoSides"] = join(
    g("fade", t_book, line("M10 150 H262", MID, 2, True) + txt(136, 18, "the order book", 14, MUT, weight=600)),
    *[g("up", t_bid + 0.25 * i, order_chip(o[0])) for i, o in enumerate(bids)],
    g("fade", t_bid, txt(308, ROW[100] + 24, "bids", 14, LIME, weight=600) + txt(308, ROW[100] + 40, "buy", 12)),
    *[g("up", t_ask + 0.2 * i, order_chip(o[0])) for i, o in enumerate(asks)],
    g("fade", t_ask, txt(308, ROW[102] + 4, "asks", 14, LW, weight=600) + txt(308, ROW[102] + 20, "sell", 12)),
    g("fade", t_sort, join(*[txt(34, ROW[p] + 20, f"${p}", 14, LW, weight=600) for p in ROW])
      + arrow(58, 214, 58, 46, t_sort, MUT, 2)),
    g("fade", t_line, rect(66, ROW[101] - 3, 194, 36, "none", 9, LIME, 2.5)),
    during(t_arr, t_wait, txt(115, ROW[101] + 44, "first", 12, LIME, weight=600) + txt(211, ROW[101] + 44, "then", 12, LIME)),
    g("pop", t_rest, pill(116, 240, 130, 30, "resting orders", LIME, LIME, G, 14)),
)

# ---------- 6 price, then time ----------
t_cheap, t_101, t_two, t_three, t_102, t_dear, t_rest, t_name, t_px = (
    T(6, "cheapest ask", 1.2), T(6, "hundred and one", 2.8), T(6, "number two came", 4.6), T(6, "number three", 5.8),
    T(6, "hundred and two", 7.6), T(6, "too dear", 9.6), T(6, "rest as a bid", 11.0), T(6, "price time", 13.0),
    T(6, "Every trade", 14.8))
f2, f3, f1 = FILLS
t_fill = [t_two + 0.3, t_three + 0.3, t_102 + 0.7]
left = [A_QTY, A_QTY - f2[1], A_QTY - f2[1] - f3[1], A_QTY - f2[1] - f3[1] - f1[1]]
assert left[-1] == REST_Q
parts = [axis(side_labels=False, divider=False),
         g("out", t_rest + 0.3, line("M10 150 H262", MID, 2, True)),
         g("fade", t_rest + 0.6, line("M10 73 H262", MID, 2, True)),
         pill(10, 6, 176, 26, f"Alice: buy {A_QTY} up to ${A_LIMIT}", P, LIME, LW, 13),
         txt(308, 108, "Alice", 13, MUT), txt(308, 124, "still wants", 13, MUT)]
for no in (4, 5, 6):
    parts.append(order_chip(no))
for (no, coins, price), t in zip(FILLS, t_fill):
    x, y, c, side = SLOTS[no]
    parts.append(g("out", t + 0.4, order_chip(no)))
    parts.append(during(t, t + 0.4, rect(x - 3, y - 3, BW + 6, BH + 6, "none", 9, LIME, 3)))
    parts.append(g("fade", t + 0.7, rect(x, y, BW, BH, "none", 7, MID, 2, True) + txt(x + BW / 2, y + 20, f"{coins} traded", 13, LIME, weight=600)))
times = [0.0] + t_fill
for i, v in enumerate(left):
    val = txt(308, 158, v, 30, LW, weight=600)
    nxt = times[i + 1] if i + 1 < len(times) else None
    body = val if i == 0 else g("fade", times[i] + 0.4, val)
    parts.append(body if nxt is None else g("out", nxt + 0.1, body))
parts += [during(t_cheap, t_two + 0.3, rect(62, ROW[101] - 4, 200, 38, "none", 9, LIME, 2.5)),
          during(t_dear, t_rest, cross(62, ROW[103] + 15, 8)),
          # the two coins left over take the empty 102 row, as a bid
          g("out", t_rest + 0.5, g("fade", t_102 + 1.4, rect(BX[0] - 1, ROW[102] - 1, BW + 2, BH + 2, G, 7)
                                     + rect(BX[0], ROW[102], BW, BH, "none", 7, MID, 2, True))),
          g("fade", t_rest + 0.3, rect(BX[0] - 1, ROW[102] - 1, BW + 2, BH + 2, LIME, 7) + chip(BX[0], ROW[102], A_NO, REST_Q, "buy")),
          g("pop", t_rest + 0.6, txt(214, ROW[102] + 20, "new bid", 13, LIME, weight=600)),
          g("fade", t_name, txt(180, 250, "best price first, then first come", 15, LIME, weight=600)),
          cap("each trade uses the waiting price", t_px, y=278, color=LW, fs=14)]
figs["PriceTime"] = join(*parts)


# ---------- 7 and 8: many copies, one shared database ----------
CX = [14, 134, 254]


def farm(t_copies, t_db, names=True):
    out = [g("fade", t_db, rect(70, 188, 220, 76, P, 12, LW) + txt(180, 206, "database", 12, MUT))]
    for i, x in enumerate(CX):
        out.append(g("up", t_copies + 0.2 * i, rect(x, 92, 92, 46, P, 10, LIME) + txt(x + 46, 112, "matching", 13, LW, weight=600)
                     + txt(x + 46, 129, f"copy {i + 1}", 12, MUT)))
    return join(*out)


t_like, t_copies, t_db, t_read, t_trade, t_write, t_easy, t_add = (
    T(7, "Start like", 0.3), T(7, "Many copies", 1.8), T(7, "share one database", 3.4), T(7, "reads the best", 5.4),
    T(7, "trades", 6.6), T(7, "writes the result", 7.4), T(7, "easy to build", 9.0), T(7, "adding copies", 10.2))
figs["ManyCopies"] = join(
    g("up", t_like, pill(62, 14, 90, 30, "Alice", P, LIME, LW, 14) + pill(208, 14, 90, 30, "Bob", P, LIME, LW, 14)),
    arrow(107, 46, 60, 88, t_like + 0.5), arrow(253, 46, 300, 88, t_like + 0.7),
    farm(t_copies, t_db),
    g("fade", t_db, txt(180, 232, "the order book", 14, LW, weight=600) + txt(180, 252, f"best ask: {HAD} coins at ${PRICE}", 13, LW)),
    *[arrow(x + 46, 142, 180 + (x + 46 - 180) * 0.55, 184, t_db + 0.2 * i, MID, 2.5) for i, x in enumerate(CX) if i],
    arrow(84, 186, 40, 142, t_read, LW, 3),
    g("fade", t_read, txt(34, 176, "read", 13, LW, weight=600)),
    g("pop", t_trade, pill(6, 58, 56, 24, "trade", LIME, LIME, G, 13)),
    arrow(82, 142, 128, 186, t_write, LIME, 3),
    g("fade", t_write, txt(138, 166, "write", 13, LIME, weight=600)),
    cap("simple, and easy to add copies", t_add),
)

t_same, t_read, t_see, t_sell, t_six, t_only = (
    T(8, "same moment", 2.0), T(8, "Two copies", 3.6), T(8, "Both see", 5.6), T(8, "both sell", 6.8),
    T(8, "Six coins", 8.4), T(8, "only three", 10.0))
figs["DoubleSale"] = join(
    g("fade", 0.3, pill(24, 14, 90, 30, "Alice", P, LIME, LW, 14) + pill(246, 14, 90, 30, "Bob", P, LIME, LW, 14)),
    g("fade", 0.8, txt(69, 64, f"buy {WANT}", 13, LIME, weight=600) + txt(291, 64, f"buy {WANT}", 13, LIME, weight=600)),
    arrow(69, 70, 60, 88, t_same), arrow(291, 70, 300, 88, t_same),
    farm(0.1, 0.1),
    txt(180, 232, f"ask at ${PRICE}", 13, MUT),
    g("out", t_sell + 0.6, txt(180, 256, f"{HAD} coins left", 17, LW, weight=600)),
    g("fade", t_sell + 1.0, txt(180, 256, f"{LEFT} coins left", 17, CORAL, weight=600)),
    arrow(108, 188, 63, 142, t_read, LW, 3), arrow(252, 188, 297, 142, t_read, LW, 3),
    g("pop", t_see, pill(52, 154, 62, 24, f"sees {SEES}", P, LW, LW, 13) + pill(246, 154, 62, 24, f"sees {SEES}", P, LW, LW, 13)),
    g("pop", t_sell, pill(14, 92, 92, 46, f"sold {SELLS}", CORAL, CORAL, INK, 17) + pill(254, 92, 92, 46, f"sold {SELLS}", CORAL, CORAL, INK, 17)),
    g("pop", t_six, pill(112, 58, 136, 34, f"sold {SOLD} of {HAD}", CORAL, CORAL, INK, 17)),
    cap("the same three coins, sold twice", t_only, color=CORAL),
)

# ---------- 10 a lock makes one line ----------
t_lock, t_one, t_trips, t_half, t_most, t_peak, t_grow, t_more = (
    T(10, "Lock the market", 0.3), T(10, "only one copy", 1.6), T(10, "two database trips", 4.2), T(10, "half a millisecond", 5.8),
    T(10, "at most", 8.0), T(10, "peak of ten", 10.0), T(10, "grows by", 11.4), T(10, "More copies", 13.4))
queue = join(*[g("pop", t_one + 0.12 * i, rect(206 - 24 * i, 34, 18, 26, LW, 4)) for i in range(8)])
figs["OneLine"] = join(
    g("pop", t_lock, lock(262, 40)),
    g("fade", t_lock, rect(290, 24, 62, 46, P, 9, LW) + txt(321, 52, "book", 13, LW, weight=600)),
    queue,
    g("fade", t_one, txt(120, 80, "orders wait in one line", 13, MUT)),
    g("fade", t_trips, rect(14, 94, 332, 40, P, 9, MID) + txt(24, 119, "one order:", 13, MUT, "start")),
    g("fade", t_trips + 0.2, pill(108, 101, 70, 26, "read", P, LIME, LW, 13)),
    g("fade", t_trips + 0.6, pill(186, 101, 70, 26, "write", P, LIME, LW, 13)),
    g("fade", t_half, txt(338, 119, f"~{LOCK_MS} ms", 14, LW, "end", 600)),
    g("fade", t_most, txt(14, 160, "can do", 13, MUT, "start") + g("grow", t_most, rect(92, 148, 20, 18, LIME, 4))
      + txt(122, 162, f"{LOCKED:,} a second", 14, LIME, "start", 600)),
    g("fade", t_peak, txt(14, 192, "peak", 13, MUT, "start") + g("grow", t_peak, rect(92, 180, 150, 18, CORAL, 4))
      + txt(250, 194, f"{PEAK:,}", 14, CORAL, "start", 600)),
    g("pop", t_grow, pill(64, 212, 232, 34, f"+{WAITING:,} waiting, every second", CORAL, CORAL, INK, 14)),
    cap("more copies wait on the same lock", t_more, color=CORAL, y=278),
)


# ---------- the pipeline strip, used from card 11 ----------
SX, SW = [8, 96, 184, 272], 80
NAMES = ["risk check", "sequencer", "engine", "events"]


def strip(built, lit=(), y=6):
    out = []
    for i, x in enumerate(SX):
        if i < 3:
            out.append(line(f"M{x + SW} {y + 15} H{x + 88}", MID, 3))
        if i in built:
            out.append(rect(x, y, SW, 30, P, 8, MID) + txt(x + SW / 2, y + 20, NAMES[i], 13, LW, weight=600))
        else:
            out.append(rect(x, y, SW, 30, "none", 8, MID, 2, True) + txt(x + SW / 2, y + 20, NAMES[i], 13, MUT))
    for i, t in lit:
        out.append(g("fade", t, rect(SX[i], y, SW, 30, LIME, 8) + txt(SX[i] + SW / 2, y + 20, NAMES[i], 13, G, weight=600)))
    return join(*out)


def book_lines(messages, x, y, w=116, fs=13):
    """The book after the engine has applied these messages: one line of text per price."""
    eng = Engine()
    for m in messages:
        eng.apply(("new",) + m)
    levels = sorted(((price, side, q) for side, price, q in eng.book.dump()), reverse=True)
    rows = [(f"${price}", side + " " + " · ".join(str(e[1]) for e in q), LW if side == "sell" else LIME)
            for price, side, q in levels]
    out = []
    for i, (p, s, c) in enumerate(rows):
        out.append(txt(x, y + 17 * i, p, fs, MUT, "start") + txt(x + w, y + 17 * i, s, fs, c, "end", 600))
    return join(*out)


# ---------- 11 one thread per market ----------
t_drop, t_thread, t_mem, t_once, t_nolock, t_other, t_lmax, t_one = (
    T(11, "drop the database", 0.3), T(11, "one thread", 2.0), T(11, "whole book", 3.8), T(11, "one order at a time", 5.6),
    T(11, "no lock", 7.0), T(11, "Other markets", 8.6), T(11, "benchmark at LMAX", 10.4), T(11, "on one thread", 12.6))
figs["OneThread"] = join(
    strip({2}, [(2, t_thread)]),
    during(0.3, t_thread - 0.3, rect(120, 80, 120, 62, P, 12, MUT) + txt(180, 116, "database", 14, LW, weight=600)),
    during(t_drop + 0.6, t_thread - 0.3, cross(180, 111, 24, CORAL, 5)),
    g("up", t_thread, rect(108, 50, 144, 152, P, 12, LIME) + txt(180, 70, "market A: one thread", 12, LIME, weight=600)),
    g("fade", t_mem, book_lines(ORDERS, 122, 92)),
    g("fade", t_mem + 0.3, txt(180, 193, "book in memory", 12, MUT)),
    *[g("pop", t_once + 0.7 * i, move(t_once + 0.7 * i + 0.1, -34, 0, rect(74 - 30 * i, 112, 22, 26, LW, 4))) for i in range(3)],
    arrow(82, 154, 102, 154, t_once, LIME, 3),
    g("fade", t_once, txt(52, 176, "one at a time", 12, LW)),
    g("pop", t_nolock, lock(306, 92, MUT) + cross(306, 96, 20)),
    g("fade", t_nolock, txt(306, 140, "no lock", 13, LW, weight=600)),
    g("up", t_other, rect(108, 208, 144, 30, P, 9, MID) + txt(180, 228, "market B: its own", 13, LW)),
    g("fade", t_lmax, txt(180, 262, f"LMAX: {LMAX // 10**6} million orders a second", 14, LW, weight=600)),
    g("fade", t_lmax + 0.8, txt(180, 282, f"on one thread, a {_facts.LMAX_YEAR} benchmark", 13, MUT)),
)

# ---------- 12 the sequencer ----------
t_many, t_all, t_next, t_log, t_read, t_clock, t_not = (
    T(12, "Many servers", 0.3), T(12, "All of them", 2.4), T(12, "next number", 4.6), T(12, "saves it", 6.6),
    T(12, "engine reads", 8.0), T(12, "number decides", 10.0), T(12, "not the clock", 11.6))
parts = [strip({1, 2}, [(1, t_all)])]
for i in range(3):
    y = 52 + 40 * i
    parts.append(g("up", t_many + 0.15 * i, rect(12, y, 72, 30, P, 8, MUT) + txt(48, y + 20, "server", 13, LW)))
    parts.append(arrow(88, y + 15, 128, 107 + 8 * (i - 1), t_all + 0.15 * i, MID, 2.5))
parts.append(g("up", t_all, rect(132, 76, 96, 62, P, 12, LIME) + txt(180, 104, "sequencer", 14, LW, weight=600)
               + txt(180, 124, "gives numbers", 12, MUT)))
for i in range(3):
    n = A_NO + 1 + i
    parts.append(g("pop", t_next + 0.45 * i, pill(128 + 36 * i, 146, 32, 24, f"{n}", LIME, LIME, G, 14)))
parts.append(g("up", t_log, txt(62, 208, "the log", 13, MUT)
               + join(*[rect(100 + 36 * i, 190, 32, 28, P, 6, LW) + txt(116 + 36 * i, 209, A_NO - 2 + i, 13, LW) for i in range(6)])))
for i in range(3):
    parts.append(g("fade", t_log + 0.3 + 0.3 * i, rect(208 + 36 * i, 190, 32, 28, LIME, 6) + txt(224 + 36 * i, 209, A_NO + 1 + i, 13, G, weight=600)))
parts += [g("up", t_read, rect(258, 76, 92, 62, P, 12, LW) + txt(304, 112, "engine", 14, LW, weight=600)),
          arrow(304, 186, 304, 142, t_read + 0.3, LIME, 3),
          g("fade", t_clock, rect(96, 186, 248, 36, "none", 8, LIME, 2.5)),
          g("pop", t_not, circle(96, 254, 17, "none", MUT, 2.5) + line("M96 244 V254 H104", MUT, 2.5) + cross(96, 254, 20)),
          g("fade", t_not, txt(126, 259, "no server clock needed", 13, LW, "start")),
          cap("the number is the order of arrival", t_not + 0.5)]
figs["Numbered"] = join(*parts)

# ---------- 13 replay ----------
t_det, t_same, t_while, t_clk, t_dice, t_call, t_crash, t_replay, t_back, t_snap = (
    T(13, "deterministic", 0.8), T(13, "same orders", 2.0), T(13, "while matching", 4.6), T(13, "reads a clock", 5.6),
    T(13, "rolls dice", 6.6), T(13, "calls another", 7.6), T(13, "After a crash", 9.2), T(13, "replay the log", 10.2),
    T(13, "book comes back", 11.4), T(13, "saved snapshot", 13.6))
t_audit = T(13, "shows later why", 12.4)


def struck(x, label, t):
    return g("pop", t, pill(x, 46, 100, 28, label, P, CORAL, LW, 13) + line(f"M{x + 6} 70 L{x + 94} 50", CORAL, 3))


LOGGED = ORDERS + [_facts.ALICE]              # the log holds these, numbered 1 to 7
assert [m[0] for m in LOGGED] == list(range(1, A_NO + 1))
parts = [strip({1, 2}, [(1, t_replay), (2, t_replay)]),
         struck(14, "clock", t_clk), struck(130, "dice", t_dice), struck(246, "other service", t_call),
         during(t_det, t_audit, txt(14, 98, "same orders, same order, same trades", 13, LW, "start", 600)),
         g("fade", t_audit + 0.4, txt(14, 98, "a replay also shows why a trade happened", 13, LIME, "start", 600))]
for i in range(len(LOGGED)):
    x = 14 + 48 * i
    parts.append(rect(x, 112, 40, 28, P, 6, LW) + txt(x + 20, 131, i + 1, 13, LW))
    parts.append(g("fade", t_replay + 0.22 * i, rect(x, 112, 40, 28, LIME, 6) + txt(x + 20, 131, i + 1, 13, G, weight=600)))
parts += [g("fade", t_same, rect(14, 162, 148, 110, P, 10, MID) + txt(88, 180, "live book", 12, MUT) + book_lines(LOGGED, 30, 198, fs=12)),
          g("fade", t_crash, rect(14, 162, 148, 110, "none", 10, CORAL, 3, True) + txt(88, 288, "lost in a crash", 13, CORAL, weight=600)),
          g("fade", t_replay, rect(198, 162, 148, 110, P, 10, LIME) + txt(272, 180, "rebuilt book", 12, LIME)),
          g("up", t_replay + 1.6, book_lines(LOGGED, 214, 198, fs=12)),
          arrow(272, 143, 272, 158, t_replay, LIME, 3),
          g("pop", t_back + 1.0, circle(180, 216, 14, LIME) + txt(180, 222, "=", 18, G, weight=600)),
          g("fade", t_snap, line("M202 108 V146", LW, 3, True) + txt(202, 157, "snapshot", 12, LW, weight=600))]
figs["Replay"] = join(*parts)

# ---------- 14 standby ----------
t_second, t_same, t_away, t_dies, t_take, t_frozen, t_wake, t_term, t_refuse = (
    T(14, "second engine", 0.3), T(14, "same log", 1.8), T(14, "thrown away", 4.2), T(14, "live engine dies", 6.0),
    T(14, "takes over", 7.4), T(14, "frozen engine", 8.8), T(14, "wake up", 9.8), T(14, "higher term", 11.8),
    T(14, "refuses older", 14.0))
figs["Standby"] = join(
    strip({1, 2}, [(2, t_second)]),
    pill(120, 46, 120, 28, "the input log", P, LW, LW, 13),
    g("up", 0.2, rect(14, 100, 140, 62, P, 12, LW) + txt(84, 126, "engine A", 15, LW, weight=600)),
    g("out", t_dies, txt(84, 148, f"live, term {OLD_TERM}", 13, LIME, weight=600)),
    during(t_dies, t_wake, txt(84, 148, "frozen", 13, CORAL, weight=600)),
    g("fade", t_wake, txt(84, 148, f"awake: term {OLD_TERM}", 13, CORAL, weight=600)),
    during(t_dies, t_wake, rect(14, 100, 140, 62, "none", 12, CORAL, 3)),
    g("up", t_second, rect(206, 100, 140, 62, P, 12, MID) + txt(276, 126, "engine B", 15, LW, weight=600)),
    g("out", t_take, g("fade", t_second, txt(276, 148, "standby", 13, MUT))),
    g("fade", t_take, rect(206, 100, 140, 62, "none", 12, LIME, 3) + txt(276, 148, f"live, term {NEW_TERM}", 13, LIME, weight=600)),
    arrow(150, 76, 100, 96, 0.4, MID), arrow(210, 76, 260, 96, t_same, LIME),
    during(t_away - 0.6, t_take, line("M276 166 V188", MUT, 2.5, True) + cross(276, 200, 8, MUT) + txt(276, 226, "thrown away", 13, MUT)),
    g("fade", 0.5, rect(72, 232, 216, 34, P, 9, MID) + txt(180, 254, "output log", 14, LW, weight=600)),
    g("out", t_dies, arrow(84, 166, 130, 228, 0.6, LIME, 3)),
    arrow(276, 166, 230, 228, t_take + 0.2, LIME, 3),
    g("fade", t_wake + 0.4, line("M84 166 L130 228", CORAL, 3, True)),
    g("pop", t_refuse, cross(108, 198, 11, CORAL, 5)),
    cap("only the newest term may write", t_refuse + 0.3),
)

# ---------- 15 risk check and followers ----------
t_never, t_risk, t_hold, t_two, t_after, t_read, t_events, t_skip = (
    T(15, "never stops", 0.6), T(15, "risk check runs", 2.6), T(15, "holds the money", 4.0), T(15, "back two orders", 6.4),
    T(15, "After matching", 8.2), T(15, "price feed read", 9.6), T(15, "numbered events", 10.8), T(15, "skipped number", 13.0))
t_events = t_after + 0.4
figs["AroundEngine"] = join(
    strip({1, 2}, [(0, t_risk), (3, t_after)]),
    g("up", t_risk, rect(14, 52, 150, 66, P, 12, LIME) + txt(89, 72, "risk check", 13, LW, weight=600)),
    g("pop", t_hold, lock(38, 90) + txt(102, 104, f"hold ${HOLD}", 15, LIME, weight=600)),
    g("fade", t_hold + 0.3, txt(102, 86, "in the ledger", 12, MUT)),
    g("fade", t_two, rect(190, 56, 156, 56, "none", 10, CORAL, 2, True) + txt(268, 80, "same money again:", 12, LW)
      + txt(268, 100, "refused", 14, CORAL, weight=600)),
    g("up", 0.4, rect(132, 130, 96, 36, P, 9, LW) + txt(180, 153, "engine", 14, LW, weight=600)),
    g("out", t_never + 2.0, g("fade", t_never, txt(14, 144, "no balance", 12, MUT, "start") + txt(14, 160, "lookups here", 12, MUT, "start"))),
    g("fade", t_events, join(*[rect(72 + 44 * i, 186, 38, 26, LIME, 6) + txt(91 + 44 * i, 204, EV1 + i, 13, G, weight=600) for i in range(EV2 - EV1 + 1)])
                             + txt(14, 204, "events", 12, MUT, "start")),
    arrow(180, 168, 180, 183, t_events, LIME, 3),
    g("up", t_read, rect(30, 232, 132, 34, P, 9, MID) + txt(96, 254, "ledger", 14, LW, weight=600)
      + rect(198, 232, 132, 34, P, 9, MID) + txt(264, 254, "price feed", 14, LW, weight=600)),
    arrow(120, 214, 100, 229, t_read, LW, 2.5), arrow(236, 214, 260, 229, t_read, LW, 2.5),
    g("pop", t_skip, pill(258, 186, 90, 26, f"{MISSED} missing?", CORAL, CORAL, INK, 13)),
    g("fade", t_skip, rect(72 + 44 * (MISSED - EV1), 186, 38, 26, G, 6) + rect(72 + 44 * (MISSED - EV1), 186, 38, 26, "none", 6, CORAL, 2, True)),
    cap("a gap in the numbers shows a loss", t_skip + 0.4),
)

# ---------- 16 the walk ----------
t_risk, t_hold, t_seq, t_logs, t_fill2, t_fill1, t_fill3, t_rest, t_ev, t_led, t_paid, t_keep, t_free = (
    T(16, "risk check", 0.3), T(16, "holds eight", 1.4), T(16, "sequencer gives", 3.6), T(16, "logs it", 5.4),
    T(16, "fills two", 6.8), T(16, "then one", 7.8), T(16, "then three", 8.6), T(16, "rests the last", 9.8),
    T(16, "numbered events", 11.6), T(16, "ledger pays", 13.2), T(16, "six hundred and nine", 14.0),
    T(16, "keeps two hundred", 15.6), T(16, "frees", 17.4))


def step(y, label, t):
    return g("up", t, rect(10, y, 340, 38, P, 9, MID) + txt(20, y + 24, label, 13, MUT, "start"))


def val(x, y, s, t, c=LW, anchor="start", fs=14):
    return g("pop", t, txt(x, y, s, fs, c, anchor, 600))


figs["WholeWalk"] = join(
    strip(set(), [(0, t_risk), (1, t_seq), (2, t_fill2), (3, t_ev)]),
    g("fade", 0.2, txt(180, 56, f"Alice: buy {A_QTY} coins, up to ${A_LIMIT}", 14, LW, weight=600)),
    step(66, "risk check", t_risk), val(130, 90, f"holds ${HOLD}", t_hold, LIME),
    step(110, "sequencer", t_seq), val(130, 134, f"order #{A_NO}", t_seq + 0.8, LIME), val(230, 134, "in the log", t_logs),
    step(154, "engine", t_fill2),
    *[g("pop", t, pill(x, 161, 58, 24, f"{f[1]} @ {f[2]}", P, LW, LW, 13))
      for x, f, t in zip((74, 138, 202), FILLS, (t_fill2 + 0.3, t_fill1, t_fill3))],
    g("pop", t_rest, pill(274, 161, 68, 24, f"rest {REST_Q}", LIME, LIME, G, 13)),
    step(198, "events", t_ev),
    *[g("pop", t_ev + 0.15 * i, pill(130 + 48 * i, 205, 40, 24, f"{EV1 + i}", LIME, LIME, G, 13)) for i in range(EV2 - EV1 + 1)],
    step(242, "ledger", t_led), val(74, 266, f"paid ${PAID}", t_paid), val(166, 266, f"held ${HELD}", t_keep),
    val(262, 266, f"freed ${FREED}", t_free, LIME),
)

# ---------- 17 an edit loses the place ----------
t_free, t_cme, t_fifo, t_raise, t_price, t_back, t_hold, t_grow = (
    T(17, "not free", 0.8), T(17, "At CME", 2.0), T(17, "first in first out", 3.6), T(17, "raising the size", 6.0),
    T(17, "changing the price", 7.4), T(17, "back of the line", 9.6), T(17, "hold the front", 11.6), T(17, "then grow", 13.0))
S0, S1 = 66, 196
QY = 110


def big(x, no, coins, fill=LW):
    word = "coin" if coins == 1 else "coins"
    return rect(x, QY, 118, 40, fill, 9) + txt(x + 59, QY + 25, f"#{no} · {coins} {word}", 14, G, weight=600)


figs["BackOfLine"] = join(
    txt(34, QY + 26, "$101", 14, LW, weight=600),
    g("fade", t_cme, txt(180, 24, "CME, first in first out", 14, MUT, weight=600)),
    txt(125, QY - 14, "front", 13, LIME, weight=600), txt(255, QY - 14, "back", 13, MUT),
    g("out", t_raise, big(S0, 2, WAS)),
    during(t_raise, t_back, big(S0, 2, NOW, LIME)),
    g("fade", t_back, move(t_back + 0.1, S0 - S1, 0, big(S1, 2, NOW, LIME))),
    move(t_back + 0.1, S1 - S0, 0, g("fade", 0.2, big(S0, 3, OTHER))),
    g("fade", t_raise, txt(125, 176, "raise the size", 13, LW, weight=600)),
    g("fade", t_price, txt(255, 176, "or change the price", 13, LW, weight=600)),
    g("pop", t_back + 0.7, pill(184, 190, 142, 28, "back of the line", CORAL, CORAL, INK, 13)),
    g("fade", t_hold, rect(14, 232, 332, 34, P, 9, MID) + txt(180, 254, "no holding a spot, then growing", 13, LW)),
    cap("an edit can cost you your turn", t_grow),
)

# ---------- 18 the trade-off ----------
t_split, t_hot, t_tiny, t_nodb, t_time, t_cme, t_size, t_name = (
    T(18, "cannot easily split", 0.6), T(18, "hot market", 2.8), T(18, "work tiny", 4.8), T(18, "no database", 6.2),
    T(18, "also a choice", 8.4), T(18, "For some futures", 9.8), T(18, "by order size", 11.6), T(18, "pro rata", 13.0))


def bars(y, label, a, b, t):
    k = 14
    out = txt(14, y + 14, label, 13, MUT, "start")
    out += g("grow", t, rect(118, y, max(a * k, 2), 18, LIME, 4)) + txt(118 + max(a * k, 2) + 8, y + 14, a, 14, LW, "start", 600)
    out += g("grow", t + 0.2, rect(118, y + 22, max(b * k, 2), 18, LW, 4)) + txt(118 + max(b * k, 2) + 8, y + 36, b, 14, LW, "start", 600)
    return g("fade", t, out)


figs["Ceiling"] = join(
    g("up", 0.3, rect(14, 12, 150, 70, P, 12, LIME) + txt(89, 36, "hot market", 14, LW, weight=600) + txt(89, 66, "one thread", 14, LIME, weight=600)),
    g("fade", t_split, line("M170 47 H200", MID, 3, True) + rect(206, 12, 66, 70, "none", 10, MID, 2, True)
      + rect(280, 12, 66, 70, "none", 10, MID, 2, True) + txt(239, 52, "half", 13, MUT) + txt(313, 52, "half", 13, MUT)),
    g("pop", t_split + 0.4, cross(276, 47, 18, CORAL, 5)),
    g("fade", t_tiny, txt(180, 104, "keep its work tiny", 14, LW, weight=600)),
    g("pop", t_nodb, pill(60, 114, 112, 26, "no database", P, CORAL, LW, 13) + pill(188, 114, 112, 26, "no network", P, CORAL, LW, 13)),
    g("fade", t_time, line("M14 154 H346", MID, 2) + txt(180, 174, f"waiting: {SIZE_A} coins, then {SIZE_B}. {INCOMING} arrive.", 13, LW)),
    g("fade", t_time + 0.3, txt(346, 200, "toy example", 12, MUT, "end")),
    bars(186, "time priority", FIFO_A, FIFO_B, t_time + 0.3),
    bars(238, "pro rata", PRO_A, PRO_B, t_size),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(body + "\n")
print(f"{len(figs)} figures, {'synced' if CARDS else 'placeholder timings'}")
