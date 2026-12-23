"""Generate the bc-stablecoins short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-stablecoins/figures.py src/components/shorts/figures/bc-stablecoins
Every amount comes from sims/*.out, which scripts/lang/check.py compares with real runs; the incident
figures come from sims/facts.py, which quotes its sources. Animation timings come from the narration's
word timings in public/shorts/bc-stablecoins/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-stablecoins"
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
def find(name, pattern):
    lines = open(os.path.join(HERE, "sims", name)).read().split("\n")
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, (name, pattern)
    return out


MINT, SUP0, SUP1 = [int(x) for x in find("reserve.out", r"mint dollars (\d+) coins \d+ supply (\d+) to (\d+)")[0]]
CHEAP, C_PAID, C_GOT, C_PROFIT, _, C_AFTER = [int(x) for x in find("reserve.out", r"cheap price (\d+) paid (\d+) got (\d+) profit (\d+) supply (\d+) to (\d+)")[0]]
DEAR, D_PAID, D_GOT, D_PROFIT, _, D_AFTER = [int(x) for x in find("reserve.out", r"dear price (\d+) paid (\d+) got (\d+) profit (\d+) supply (\d+) to (\d+)")[0]]
STEPS = [(int(p), int(w), int(r), s) for p, w, r, s in find("vault.out", r"step price (\d+) worth (\d+) ratio (\d+) (\w+)")]
TARGET, DEBT, PENALTY, SOLD, RETURNED = [int(x) for x in find("vault.out", r"auction target (\d+) debt (\d+) penalty (\d+) sold (\d+) returned (\d+)")[0]]
CRASH, CWORTH, _, SHORT = [int(x) for x in find("vault.out", r"crash price (\d+) worth (\d+) debt (\d+) short (\d+)")[0]]
ROUNDS = [(float(p), int(m), int(got), float(a)) for _, p, m, got, a in find("loop.out", r"round (\d+) price ([\d.]+) minted (\d+) got (\d+) after ([\d.]+)")]
PEAK, ANCHOR, RATE = find("facts.out", r"terra peak (\d+) anchor (\d+) rate ([\d.]+)")[0]
LB, LA, TIMES = find("facts.out", r"luna before ([\d.]+) after ([\d.]+) times (\d+)")[0]
STUCK, RES, FLOOR, DAYS = find("facts.out", r"circle stuck ([\d.]+) of (\d+) floor (\d+) days (\d+)")[0]
TERRA_YEAR, CIRCLE_YEAR = find("facts.out", r"years terra (\d+) circle (\d+)")[0]
RULE = int(find("vault.out", r"rule (\d+)")[0][0])
REDEEM = int(find("loop.out", r"redeem (\d+)")[0][0])
LOCKED = STEPS[0][1] // STEPS[0][0]
assert [s[2] for s in STEPS] == [200, 180, 160, 140] and (LOCKED, DEBT, TARGET, SOLD, RETURNED, SHORT) == (4, 200, 210, 3, 1, 20)
assert [r[1] for r in ROUNDS] == [25, 39, 67, 134] and SUP1 - SUP0 == MINT


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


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


def arrow(x1, y1, x2, y2, color=LW, w=2.5):
    """A straight arrow with a small head."""
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    hx, hy = x2 - 8 * ux, y2 - 8 * uy
    return line(f"M{x1:g} {y1:g} L{x2:g} {y2:g} M{hx - 5 * uy:.1f} {hy + 5 * ux:.1f} L{x2:g} {y2:g} L{hx + 5 * uy:.1f} {hy - 5 * ux:.1f}", color, w)


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5, s=1.0):
    return line(f"M{x - 7 * s:g} {y:g} L{x - 2 * s:g} {y + 6 * s:g} L{x + 8 * s:g} {y - 7 * s:g}", color, w)


def coin(x, y, r=13, fill=LIME, ink=G, s="$1"):
    return circle(x, y, r, fill) + circle(x, y, r - 3, "none", ink, 1.3) + bold(x, y + r * 0.3, s, max(12, round(r * 0.8)), ink)


def person(x, y, name, color=LW):
    """Head and shoulders, centred on x, head at y."""
    return (circle(x, y, 13, color)
            + f'<path d="M{x - 22:g} {y + 44:g} Q{x - 22:g} {y + 17:g} {x:g} {y + 17:g} Q{x + 22:g} {y + 17:g} {x + 22:g} {y + 44:g} Z" fill="{color}"/>'
            + bold(x, y + 64, name, 14, color))


def chip(cx, y, s, color=LIME, fs=13, w=None, fill=P, ink=None):
    w = w or len(s) * fs * 0.6 + 18
    return rect(cx - w / 2, y, w, 26, fill, 8, color, 2) + bold(cx, y + 17.5, s, fs, ink or color)


def gem(x, y, s=13, color=LW):
    """A small ether diamond."""
    return (f'<path d="M{x:g} {y - s * 1.3:g} L{x + s * .8:g} {y:g} L{x:g} {y + s * .45:g} L{x - s * .8:g} {y:g} Z" fill="{color}"/>'
            f'<path d="M{x:g} {y + s * .75:g} L{x + s * .8:g} {y + s * .28:g} L{x:g} {y + s * 1.35:g} L{x - s * .8:g} {y + s * .28:g} Z" fill="{color}"/>')


def bank(x, y, w=64, color=LW):
    """A bank front. (x, y) is its top left; height is about 0.9 w."""
    out = f'<path d="M{x:g} {y + w * .28:g} L{x + w / 2:g} {y:g} L{x + w:g} {y + w * .28:g} Z" fill="{color}"/>'
    for i in range(4):
        out += rect(x + w * (.08 + .24 * i), y + w * .36, w * .12, w * .38, color, 1)
    return out + rect(x, y + w * .78, w, w * .12, color, 2)


def lock(x, y, color=CORAL, s=1.0):
    return (f'<path d="M{x - 6 * s:g} {y:g} v{-6 * s:g} a{6 * s:g} {6 * s:g} 0 0 1 {12 * s:g} 0 v{6 * s:g}" fill="none" stroke="{color}" stroke-width="{2.6 * s:g}"/>'
            + rect(x - 10 * s, y, 20 * s, 15 * s, color, 3))


figs = {}


def both(*parts):
    return "\n".join(parts)


# ---------- 1 cover ----------
def cover():
    parts = [g("pop", 0.2, coin(180, 74, 48))]
    xs = (66, 180, 294)
    for i, x in enumerate(xs):
        parts.append(drawn(f"M{180 + (x - 180) * .25:g} {124 if i == 1 else 112} L{x:g} 164", 0.7 + 0.35 * i, MID, 3))
    for i, x in enumerate(xs):
        parts.append(g("up", 0.9 + 0.35 * i, rect(x - 52, 168, 104, 92, P, 12, LIME, 2)))
    parts.append(g("up", 0.9, bank(40, 178, 52) + bold(66, 248, "cash", 14, LW)))
    parts.append(g("up", 1.25, gem(166, 200) + gem(194, 200) + bold(180, 248, "collateral", 14, LW)))
    parts.append(g("up", 1.6, coin(276, 200, 15) + circle(312, 200, 15, CORAL) + bold(312, 205, "S", 13, INK)
                   + line("M282 180 Q294 171 306 180 M299 175 L306 180 L298 183", LW, 2) + line("M306 220 Q294 229 282 220 M289 225 L282 220 L290 217", LW, 2)
                   + bold(294, 248, "sister token", 13, LW)))
    parts.append(cap("what stands behind it?", 2.3, y=286, fs=16))
    return both(*parts)


figs["Cover"] = cover()


# ---------- 2 the puzzle ----------
def bike_pay():
    t_bike, t_coins, t_worth, t_rec, t_part, t_behind = (T(2, "bike", 0.8), T(2, "one hundred coins", 1.8), T(2, "worth a dollar", 3.4),
                                                        T(2, "only records", 5.4), T(2, "Part twenty nine", 9.0), T(2, "stands behind", 12.0))
    parts = [g("fade", 0.1, person(46, 40, "Bob") + person(314, 40, "Alice"))]
    # the bike goes to Bob, the coins go to Alice
    bike = (circle(250, 82, 13, "none", LIME, 3) + circle(290, 82, 13, "none", LIME, 3)
            + line("M250 82 L262 64 H282 L290 82 M262 64 L272 82 L282 64 M258 60 H266 M282 64 L279 56 H287", LIME, 2.5))
    parts.append(g("fade", t_bike - 0.2, g("move", t_bike, f'<g transform="translate(-152 0)">{bike}</g>', ";--dx:152px;--dy:0px")))
    stack = "".join(coin(250 + 9 * i, 110, 12) for i in range(3)) + bold(259, 140, "100 coins", 14, LIME)
    parts.append(g("fade", t_coins - 0.2, g("move", t_coins, stack, ";--dx:-160px;--dy:0px")))
    parts.append(g("pop", t_worth, chip(180, 4, "each meant to be $1", LIME, 13, 160)))
    # the chain only holds numbers
    parts.append(g("fade", t_rec - 0.3, rect(52, 156, 256, 74, P, 12, LW, 2) + bold(180, 176, "the chain records", 13, MUT)
                   + txt(78, 200, "Bob", 14, LW, "start") + txt(78, 220, "Alice", 14, LW, "start")))
    parts.append(during(t_rec - 0.2, t_rec + 0.9, bold(282, 200, "100", 16, LW, "end") + bold(282, 220, "0", 16, LW, "end")))
    parts.append(g("fade", t_rec + 1.15, bold(282, 200, "0", 16, LW, "end") + bold(282, 220, "100", 16, LIME, "end")))
    parts.append(g("fade", t_part, txt(180, 250, "Part 29: a wrapped coin is only as good as its bridge", 12, MUT)))
    parts.append(g("pop", t_behind, bold(180, 281, "what stands behind each coin?", 16, CORAL)))
    return both(*parts)


figs["BikePay"] = bike_pay()


# ---------- 4 a peg needs a way out ----------
def peg_exit():
    t_hold, t_chip, t_cash, t_red = (T(4, "holding a peg", 1.4), T(4, "casino chip", 3.2), T(4, "the cashier", 5.2), T(4, "redemption", 8.4))
    parts = []
    parts.append(g("fade", t_hold - 0.4, line("M20 54 H340", LIME, 3, True) + bold(340, 40, "the peg: $1.00", 14, LIME, "end")))
    parts.append(drawn("M20 54 C 50 40 66 70 92 54 S 140 46 160 54", t_hold + 0.2, LW, 2.5))
    # the cashier's window
    parts.append(g("fade", t_cash - 0.5, rect(232, 90, 110, 126, P, 12, LW, 2.5) + rect(246, 128, 82, 56, G, 6, MID, 2)
                   + bold(287, 112, "cashier", 14, LW) + line("M240 184 H334", LW, 4)))
    parts.append(g("fade", 0.2, person(48, 128, "you")))
    # chip goes in, dollar comes out
    chip_ = circle(118, 138, 24, LIME) + circle(118, 138, 17, "none", G, 3) + bold(118, 143, "$1", 13, G)
    parts.append(g("pop", t_chip, g("move", t_cash + 0.3, f'<g transform="translate(169 14)">{chip_}</g>', ";--dx:-169px;--dy:-14px")))
    bill = rect(96, 180, 58, 30, LIME, 5) + circle(125, 195, 9, "none", G, 2) + bold(125, 200, "$", 13, G)
    parts.append(g("fade", t_cash + 1.1, g("move", t_cash + 1.1, bill, ";--dx:150px;--dy:-30px")))
    parts.append(g("pop", t_red, chip(180, 232, "swap it back = redemption", LIME, 14, 224)))
    parts.append(cap("the way out gives the coin its value", t_red + 0.9, y=286, fs=14))
    return both(*parts)


figs["PegExit"] = peg_exit()


# ---------- 5 arbitrage ----------
def cheap_coins():
    t_slip, t_buy, t_red, t_keep, t_lift, t_burn, t_high, t_mint, t_sell, t_name = (
        T(5, "slips", 1.0), T(5, "buys a hundred", 3.0), T(5, "redeems them", 4.4), T(5, "keeping two", 6.2), T(5, "price lifts", 7.6),
        T(5, "are burned", 9.2), T(5, "a dollar and two", 10.6), T(5, "mints coins", 13.0), T(5, "sells them", 14.0), T(5, "arbitrage", 16.0))
    px = lambda cents: 180 + (cents - 100) * 52
    parts = [g("fade", 0.1, line("M40 46 H320", MID, 4) + "".join(line(f"M{px(c)} 38 v16", MID, 3) for c in (CHEAP, 100, DEAR))
               + txt(px(CHEAP), 74, f"${CHEAP / 100:.2f}", 15, MUT) + txt(px(100), 74, "$1.00", 15, LIME) + txt(px(DEAR), 74, f"${DEAR / 100:.2f}", 15, MUT))]
    marker = circle(px(100), 46, 11, LW) + bold(px(100), 20, "market price", 14, LW)
    # one move layer per step: slips, is bought back, rises, is sold down again
    m = marker
    seq = [(t_slip, CHEAP), (t_lift, 100), (t_high, DEAR), (t_sell + 0.6, 100)]
    prev = 100
    for t, to in seq:
        m = g("move", t, m, f";--dx:{px(prev) - px(to):g}px;--dy:0px")
        prev = to
    parts.append(g("fade", 0.2, m))
    parts.append(g("fade", 0.3, rect(8, 100, 108, 66, P, 10, MID, 2) + bold(62, 128, "market", 14, LW) + txt(62, 150, "traders", 14, MUT)
                   + rect(244, 100, 108, 66, P, 10, LW, 2) + bold(298, 128, "issuer", 14, LW) + txt(298, 150, "$1 per coin", 14, MUT)))
    parts.append(g("fade", t_buy - 0.3, person(180, 110, "Bob")))
    # first trade: buy cheap, redeem
    parts.append(during(t_buy, t_red - 0.1, move(t_buy, t_buy, -60, 0, coin(146, 120, 12))))
    parts.append(during(t_red, t_high - 0.3, move(t_red, t_red + 0.1, -74, 0, coin(226, 120, 12))))
    parts.append(during(t_buy, t_high - 0.3, rect(8, 190, 164, 56, P, 10, MID, 2) + txt(90, 212, f"buys {MINT} for ${C_PAID}", 13, LW)))
    parts.append(during(t_red, t_high - 0.3, txt(90, 234, f"redeems for ${C_GOT}", 13, LW)))
    parts.append(during(t_keep, t_high - 0.3, g("pop", t_keep, chip(236, 196, f"keeps ${C_PROFIT}", LIME, 14, 100))))
    parts.append(during(t_burn, t_high - 0.3, chip(298, 222, f"{MINT} burned", CORAL, 13, 104)))
    # second trade: mint, sell dear
    parts.append(during(t_mint, t_name - 0.3, move(t_mint, t_mint, 60, 0, coin(214, 120, 12))))
    parts.append(during(t_sell, t_name - 0.3, move(t_sell, t_sell + 0.1, 74, 0, coin(134, 120, 12))))
    parts.append(g("fade", t_mint, rect(8, 190, 164, 56, P, 10, MID, 2) + txt(90, 212, f"mints {MINT} for ${D_PAID}", 13, LW)))
    parts.append(g("fade", t_sell, txt(90, 234, f"sells them for ${D_GOT}", 13, LW)))
    parts.append(g("pop", t_sell + 0.5, chip(236, 196, f"keeps ${D_PROFIT}", LIME, 14, 100)))
    parts.append(g("fade", t_mint, chip(298, 222, f"{MINT} minted", LIME, 13, 104)))
    parts.append(cap("trading the gap closes it: arbitrage", t_name, y=282, fs=15))
    return both(*parts)


figs["CheapCoins"] = cheap_coins()


# ---------- 6 design one ----------
def company_cash():
    t_send, t_mint, t_keep, t_back, t_burn, t_move, t_check = (
        T(6, "You send", 0.6), T(6, "mints one hundred", 2.6), T(6, "keeps the money", 4.2), T(6, "Return coins", 7.4),
        T(6, "are burned", 8.6), T(6, "come back", 11.0), T(6, "Circle says", 12.8))
    parts = [g("fade", 0.1, bank(50, 14, 62) + bold(81, 90, "reserves", 14, LW) + bold(279, 90, "coins out", 14, LW) + coin(279, 46, 28))]
    parts.append(g("fade", 0.2, txt(180, 122, "toy numbers", 12, MUT)))
    base, unit = 236, 0.085
    h0, h1 = SUP0 * unit, SUP1 * unit
    for x, color in ((46, LW), (244, LIME)):
        parts.append(g("fade", 0.3, rect(x, base - h0, 70, h0, color, 4)))
        parts.append(during(t_mint, t_back + 1.0, rect(x, base - h1, 70, h1 - h0 - 2, LIME, 3)))
    for x, unit_ in ((81, "$"), (279, "")):
        parts.append(during(0.4, t_mint, bold(x, base + 20, f"{unit_}{SUP0:,}", 16, LW)))
        parts.append(during(t_mint + 0.2, t_back + 1.0, bold(x, base + 20, f"{unit_}{SUP1:,}", 16, LIME)))
        parts.append(g("fade", t_back + 1.25, bold(x, base + 20, f"{unit_}{SUP0:,}", 16, LW)))
    bill = rect(150, 30, 60, 28, LIME, 5) + bold(180, 49, f"${MINT}", 13, G)
    parts.append(during(t_send, t_mint + 0.6, move(t_send, t_send + 0.4, 60, 0, f'<g transform="translate(-40 0)">{bill}</g>')))
    tokens = "".join(coin(172 + 8 * i, 76, 11) for i in range(3))
    parts.append(during(t_mint, t_back - 0.2, move(t_mint, t_mint + 0.1, -60, 0, f'<g transform="translate(30 0)">{tokens}</g>') + bold(180, 104, f"+{MINT}", 14, LIME)))
    parts.append(during(t_keep, t_back - 0.2, bold(81, 110, "cash + T-bills", 13, LIME)))
    back = "".join(coin(150 + 8 * i, 160, 11, CORAL, INK) for i in range(3))
    parts.append(during(t_back, t_burn + 0.6, move(t_back, t_back + 0.1, 60, 0, back)))
    parts.append(g("pop", t_burn, bold(180, 192, "burned", 14, CORAL)))
    parts.append(g("fade", t_burn + 0.6, arrow(148, 214, 210, 214, LIME) + bold(178, 236, "dollars", 13, LIME)))
    parts.append(g("fade", t_move, bold(180, 154, "=", 26, LIME)))
    parts.append(g("pop", t_check, chip(180, 270 - 2, "monthly check by accountants", LIME, 13, 226)))
    return both(*parts)


figs["CompanyCash"] = company_cash()


# ---------- 7 trusting the issuer ----------
def issuer_trust():
    t_only, t_rest, t_block, t_freeze, t_mal, t_ali = (T(7, "only its account holders", 1.4), T(7, "Everyone else", 4.4), T(7, "block an address", 7.0),
                                                      T(7, "cannot move", 8.6), T(7, "Mallory's transfer", 10.2), T(7, "while Alice's", 11.8))
    parts = [g("fade", 0.1, rect(238, 14, 114, 116, P, 12, LW, 2.5) + bank(265, 24, 60) + bold(295, 100, "issuer", 14, LW) + txt(295, 118, "redeem window", 12, MUT))]
    parts.append(g("up", t_only, chip(76, 22, "account holder", LIME, 13, 128)))
    parts.append(g("fade", t_only + 0.4, drawn("M142 35 H226", t_only + 0.4, LIME, 3) + line("M218 28 L228 35 L218 42", LIME, 3) + bold(186, 27, "$1", 13, LIME)))
    parts.append(g("up", t_rest, chip(76, 76, "everyone else", MUT, 13, 128)))
    parts.append(g("fade", t_rest + 0.4, line("M142 89 H196", MID, 3, True) + cross(208, 89, 7)))
    parts.append(g("fade", t_rest + 1.0, txt(76, 122, "trades on the market", 12, MUT)))
    # the block list
    for y, name in ((158, "Mallory"), (224, "Alice")):
        parts.append(g("fade", t_block - 0.4, rect(8, y, 112, 40, P, 8, MID, 2) + bold(64, y + 25, name, 14, LW)))
        parts.append(g("fade", t_block - 0.4, rect(240, y, 112, 40, P, 8, MID, 2) + txt(296, y + 25, "another user", 13, MUT)))
    parts.append(g("pop", t_block, chip(180, 134, "block list", CORAL, 13, 92)))
    parts.append(g("pop", t_freeze, rect(8, 158, 112, 40, "none", 8, CORAL, 3) + lock(126, 176, CORAL, 0.9)))
    parts.append(g("fade", t_mal, g("shake", t_mal + 0.5, coin(160, 178, 13, CORAL, INK)) + cross(206, 178, 9) + bold(180, 210, "refused", 13, CORAL)))
    parts.append(g("fade", t_ali, move(t_ali, t_ali + 0.1, -68, 0, coin(216, 244, 13)) + bold(180, 282, "goes through", 13, LIME)))
    return both(*parts)


figs["IssuerTrust"] = issuer_trust()


# ---------- 8 March 2023 ----------
def stuck_cash():
    t_when, t_stuck, t_about, t_fell, t_back = (T(8, "In March", 0.6), T(8, "got stuck", 4.0), T(8, "Total reserves", 6.0),
                                               T(8, "fell below", 9.0), T(8, "recovered", 11.4))
    parts = [g("fade", 0.1, bold(14, 22, f"March {CIRCLE_YEAR}", 14, MUT, "start"))]
    w = 332
    part = w * float(STUCK) / float(RES)
    parts.append(g("fade", t_when, rect(14, 34, w, 34, LW, 5) + bold(180, 56, "Circle's reserves", 14, G)))
    slice_ = rect(14 + w - part, 34, part, 34, CORAL, 3)
    parts.append(g("fade", t_stuck - 0.6, g("move", t_stuck, f'<g transform="translate(0 44)">{slice_}</g>', ";--dx:0px;--dy:-44px")))
    parts.append(g("pop", t_stuck + 0.4, lock(14 + w - part / 2, 126, CORAL) + bold(306, 134, f"${STUCK} billion", 14, CORAL, "end") + txt(306, 118, "stuck at SVB", 13, MUT, "end")))
    parts.append(g("fade", t_about, txt(14, 90, f"about ${RES} billion in all", 13, MUT, "start")))
    # price line
    y1, y9 = 176, 236
    parts.append(g("fade", t_fell - 0.8, line(f"M58 {y1} H346", MID, 2, True) + line(f"M58 {y9} H346", MID, 2, True)
                   + txt(14, y1 + 5, "$1.00", 13, MUT, "start") + txt(14, y9 + 5, f"$0.{FLOOR}", 13, MUT, "start") + txt(346, 164, "market price", 12, MUT, "end")))
    parts.append(drawn(f"M60 {y1} H128 C 150 {y1} 152 {y9 + 14} 172 {y9 + 12}", t_fell, CORAL, 4))
    parts.append(drawn(f"M172 {y9 + 12} C 214 {y9 + 8} 226 {y1 + 6} 290 {y1} H344", t_back, LIME, 4))
    parts.append(g("fade", t_back + 0.8, bold(250, 262, f"back over {DAYS} days", 13, LIME)))
    parts.append(cap("backed is not the same as reachable", t_back + 1.4, y=288, fs=14))
    return both(*parts)


figs["StuckCash"] = stuck_cash()


# ---------- 9 lock more than you borrow ----------
def lock_more():
    t_no, t_lock, t_worth, t_borrow, t_pawn, t_back, t_rule = (
        T(9, "This design", 0.5), T(9, "Alice locks", 2.0), T(9, "worth four hundred", 3.4), T(9, "borrows two hundred", 6.6),
        T(9, "pawn shop", 9.0), T(9, "To get the ether back", 10.4), T(9, "Our rule", 13.0))
    parts = [g("fade", 0.1, person(44, 56, "Alice"))]
    parts.append(g("pop", T(9, "Sky", 2.5), chip(108, 8, "Sky's Dai works like this", LIME, 13, 196)))
    parts.append(g("fade", t_no, rect(212, 14, 140, 152, P, 14, LW, 3) + bold(282, 36, "vault contract", 13, LW) + circle(282, 148, 9, "none", MID, 3)))
    for i in range(LOCKED):
        x = 240 + 28 * i
        parts.append(g("fade", t_lock - 0.2 + 0.15 * i, g("move", t_lock + 0.15 * i, gem(x, 74, 12), f";--dx:{92 - x + 24 * i:g}px;--dy:0px")))
    parts.append(g("pop", t_worth, bold(282, 118, f"{LOCKED} ether = ${STEPS[0][1]}", 14, LIME)))
    parts.append(g("fade", t_borrow - 0.2, g("move", t_borrow, "".join(coin(80 + 9 * i, 150, 12) for i in range(3)), ";--dx:150px;--dy:-60px")))
    parts.append(g("pop", t_borrow + 0.5, bold(126, 180, f"{DEBT} new coins", 14, LIME)))
    parts.append(g("fade", t_pawn, txt(140, 60, "like a pawn shop", 13, MUT)))
    parts.append(g("fade", t_back, drawn("M186 196 C 228 214 270 200 281 174", t_back, LW, 2.5) + line("M271 179 L282 172 L285 185", LW, 2.5)
                   + txt(228, 216, "repay to unlock", 12, LW)))
    parts.append(g("up", t_rule, rect(14, 222, 332, 62, P, 12, LIME, 2) + bold(180, 246, f"{STEPS[0][1]} ÷ {DEBT} = {STEPS[0][2]}%", 17, LIME)
                   + txt(180, 270, f"rule in our toy: at least {RULE}%", 13, MUT)))
    return both(*parts)


figs["LockMore"] = lock_more()


# ---------- 10 price falls ----------
def ratio_falls():
    t_feed, t_start, t_90, t_80, t_70, t_under = (T(10, "price feed", 0.6), T(10, "Ether starts", 3.4), T(10, "At ninety", 7.0),
                                                 T(10, "At eighty", 8.8), T(10, "At seventy", 10.6), T(10, "under the line", 12.4))
    times = [t_start, t_90, t_80, t_70]
    parts = [g("up", t_feed, rect(14, 14, 120, 52, P, 10, LW, 2) + bold(74, 36, "price feed", 14, LW) + txt(74, 56, "(an oracle)", 12, MUT))]
    parts.append(g("fade", t_feed + 0.5, arrow(138, 40, 196, 40, LW)))
    parts.append(g("fade", t_feed + 0.5, rect(200, 14, 152, 52, P, 10, MID, 2) + txt(212, 36, "1 ether", 12, MUT, "start") + txt(212, 56, "her vault", 12, MUT, "start")))
    for i, ((p, w, r, s), t) in enumerate(zip(STEPS, times)):
        color = LIME if s == "safe" else CORAL
        val = bold(340, 37, f"${p}", 17, color, "end") + bold(340, 57, f"${w}", 14, LW, "end")
        parts.append(during(t, times[i + 1] - 0.2, val) if i + 1 < len(times) else g("fade", t, val))
    # the gauge: a bar from 100% to 220%
    xr = lambda r: 24 + (r - 100) * 312 / 120
    parts.append(g("fade", 0.2, rect(24, 150, xr(RULE) - 24, 30, CORAL, 4) + rect(xr(RULE), 150, 336 - xr(RULE), 30, MID, 4)
                   + txt(24, 200, "100%", 12, MUT, "start") + txt(336, 200, "220%", 12, MUT, "end")))
    parts.append(g("fade", 0.3, line(f"M{xr(RULE):g} 140 V192", LW, 4) + bold(xr(RULE), 212, f"line: {RULE}%", 13, LW)))
    last = STEPS[-1][2]
    m = f'<path d="M{xr(last) - 10:g} 132 L{xr(last) + 10:g} 132 L{xr(last):g} 148 Z" fill="{LW}"/>' + rect(xr(last) - 2, 150, 4, 30, LW, 2)
    for i in range(1, len(STEPS)):
        m = g("move", times[i], m, f";--dx:{xr(STEPS[i - 1][2]) - xr(STEPS[i][2]):g}px;--dy:0px")
    parts.append(g("fade", t_start, m))
    for i, ((p, w, r, s), t) in enumerate(zip(STEPS, times)):
        color = LIME if s == "safe" else CORAL
        val = bold(180, 112, f"${w} ÷ {DEBT} = {r}%", 20, color)
        parts.append(during(t + 0.3, times[i + 1] - 0.1, val) if i + 1 < len(times) else g("fade", t + 0.3, val))
    for i, ((p, w, r, s), t) in enumerate(zip(STEPS, times)):
        x = 14 + 86 * i
        color = LIME if s == "safe" else CORAL
        parts.append(g("up", t + 0.2, rect(x, 228, 74, 34, P, 8, color, 2) + bold(x + 37, 250, f"${p}: {r}%", 12, color)))
    parts.append(g("pop", t_under, bold(180, 287, "under the line", 16, CORAL)))
    return both(*parts)


figs["RatioFalls"] = ratio_falls()


# ---------- 11 liquidation ----------
def ether_auction():
    t_any, t_name, t_auc, t_three, t_sell, t_burn, t_pen, t_back, t_keep = (
        T(11, "Anyone can", 0.5), T(11, "liquidation", 3.6), T(11, "auctions enough", 5.0), T(11, "three ether sell", 8.0),
        T(11, "two hundred ten", 9.0), T(11, "cancel her debt", 10.6), T(11, "are the penalty", 11.8), T(11, "last ether back", 13.0),
        T(11, "keeps what", 14.4))
    parts = [g("fade", 0.1, rect(8, 62, 120, 92, P, 14, CORAL, 3) + bold(68, 84, "vault", 14, LW))]
    parts.append(g("fade", 0.2, rect(232, 62, 120, 92, P, 14, LW, 2) + bold(292, 84, "buyers", 14, LW)))
    parts.append(g("up", t_any, chip(180, 8, "anyone: liquidate!", CORAL, 13, 144)))
    parts.append(g("fade", t_any + 0.8, arrow(130, 36, 92, 58, CORAL) + txt(268, 48, "earns a reward", 12, MUT)))
    for i in range(LOCKED):
        x = 30 + 25 * i
        if i < SOLD:
            tx = 256 + 34 * i
            parts.append(g("fade", 0.2, g("move", t_three + 0.2 * i, gem(tx, 118, 12, LW), f";--dx:{x - tx:g}px;--dy:0px")))
        else:
            parts.append(during(0.2, t_back + 0.1, gem(x, 118, 12)))
    parts.append(g("pop", t_name, bold(180, 108, "liquidation", 15, CORAL)))
    parts.append(g("fade", t_auc, arrow(134, 126, 226, 126, MUT) + txt(180, 146, "auction", 13, MUT)))
    pay = "".join(coin(280 + 12 * i, 186, 13) for i in range(3))
    parts.append(g("fade", t_sell - 0.2, g("move", t_sell, f'<g transform="translate(-112 0)">{pay}</g>', ";--dx:112px;--dy:-40px") + bold(180, 214, f"{TARGET} coins", 15, LIME)))
    parts.append(g("up", t_burn, rect(96, 224, 100, 28, LW, 6) + bold(146, 243, f"{DEBT} debt", 13, G)))
    parts.append(g("up", t_pen, rect(200, 224, 100, 28, CORAL, 6) + bold(250, 243, f"+{PENALTY} penalty", 13, INK)))
    parts.append(g("fade", t_back - 0.2, person(36, 196, "Alice")))
    parts.append(g("fade", t_back, g("move", t_back + 0.1, gem(80, 196, 12, LIME), ";--dx:25px;--dy:-78px")))
    parts.append(g("pop", t_keep, chip(180, 262, f"Alice still has her {DEBT} coins", LIME, 13, 226)))
    return both(*parts)


figs["EtherAuction"] = ether_auction()


# ---------- 12 fast crash ----------
def fast_crash():
    t_drop, t_worth, t_owes, t_short, t_feed, t_unb, t_sold = (
        T(12, "drops to", 0.8), T(12, "are worth", 3.8), T(12, "but she owes", 5.4), T(12, "Twenty coins", 7.2),
        T(12, "price feed", 9.8), T(12, "minted", 12.0), T(12, "safe vaults", 13.4))
    parts = [g("fade", 0.1, bold(14, 24, f"${STEPS[0][0]} per ether", 14, LW, "start"))]
    parts.append(g("pop", t_drop + 0.6, bold(346, 24, f"then ${CRASH} at once", 14, CORAL, "end")))
    base, u = 190, 0.34
    full, low, debt = STEPS[0][1] * u, CWORTH * u, DEBT * u
    parts.append(during(0.2, t_drop + 0.6, rect(60, base - full, 80, full, LIME, 4) + bold(100, base - full - 8, f"${STEPS[0][1]}", 14, LIME)))
    parts.append(g("fade", t_drop + 0.7, rect(60, base - low, 80, low, CORAL, 4)))
    parts.append(g("pop", t_worth, bold(100, base - low + 24, f"${CWORTH}", 16, INK)))
    parts.append(g("fade", 0.3, bold(100, base + 18, f"{LOCKED} ether", 13, MUT) + bold(250, base + 18, "she owes", 13, MUT)))
    parts.append(g("fade", t_owes - 0.3, rect(210, base - debt, 80, debt, LW, 4) + bold(250, base - debt + 40, f"{DEBT}", 18, G)))
    parts.append(g("fade", t_short, line(f"M140 {base - debt:g} H210 M140 {base - low:g} H210", CORAL, 2, True)))
    parts.append(g("pop", t_short, chip(180, 72, f"{SHORT} coins unbacked", CORAL, 14, 164)))
    parts.append(g("up", t_feed, rect(14, 222, 120, 54, P, 10, CORAL, 2) + bold(74, 244, "price feed", 13, LW) + txt(74, 264, "wrong or stale", 12, CORAL)))
    parts.append(g("fade", t_unb, arrow(138, 238, 182, 232, CORAL) + rect(188, 218, 164, 28, P, 8, CORAL, 2) + bold(270, 237, "unbacked coins", 13, LW)))
    parts.append(g("fade", t_sold, arrow(138, 258, 182, 270, CORAL) + rect(188, 256, 164, 28, P, 8, CORAL, 2) + bold(270, 275, "safe vaults sold", 13, LW)))
    return both(*parts)


figs["FastCrash"] = fast_crash()


# ---------- 13 design three ----------
def sister_token():
    t_none, t_burn, t_mint, t_price, t_hund, t_tw, t_rev = (
        T(13, "no outside assets", 1.0), T(13, "Burn one coin", 3.0), T(13, "mints a dollar's", 4.6), T(13, "four dollars", 7.0),
        T(13, "Burning one hundred", 8.6), T(13, "twenty five", 10.4), T(13, "in reverse", 11.8))
    price = int(ROUNDS[0][0])
    parts = [g("pop", t_none, chip(180, 10, "no pile of dollars", CORAL, 13, 144))]
    parts.append(g("fade", 0.2, rect(122, 76, 116, 100, P, 16, LW, 3) + bold(180, 120, "the", 14, LW) + bold(180, 142, "protocol", 15, LW)))
    parts.append(g("fade", 0.3, coin(54, 100, 24) + txt(54, 148, "stable coin", 13, MUT) + circle(306, 100, 24, CORAL) + bold(306, 106, "S", 17, INK) + txt(306, 148, "sister token", 13, MUT)))
    parts.append(g("fade", t_burn, arrow(84, 100, 118, 100, LIME, 3) + bold(98, 88, "burn", 13, LIME)))
    parts.append(g("fade", t_mint, arrow(242, 100, 276, 100, LIME, 3) + bold(260, 88, "mint", 13, LIME)))
    parts.append(g("pop", t_price, bold(306, 62, f"${price} each", 15, LW)))
    parts.append(g("fade", t_hund, bold(54, 62, f"{REDEEM} coins", 15, LW)))
    n = ROUNDS[0][1]
    for i in range(n):
        x, y = 128 + 13 * (i % 9), 198 + 14 * (i // 9)
        parts.append(g("pop", t_tw - 0.2 + 0.04 * i, circle(x, y, 5.5, CORAL)))
    parts.append(g("pop", t_tw + 0.4, bold(314, 214, f"{n} tokens", 15, CORAL) + txt(314, 232, f"worth ${REDEEM}", 12, MUT)))
    parts.append(g("fade", t_rev, drawn("M290 166 C 250 290 110 290 70 166", t_rev, LW, 2.5) + line("M68 178 L70 165 L82 170", LW, 2.5)
                   + bold(62, 250, "and back", 13, LW)))
    parts.append(cap("arbitrage can hold the peg", t_rev + 1.2, y=286, fs=15))
    return both(*parts)


figs["SisterToken"] = sister_token()


# ---------- 14 the toy loop ----------
def loop_toy():
    t_hold, t_lim, t_r1, t_r2, t_r3, t_r4, t_price, t_less = (
        T(14, "Holders burn", 2.6), T(14, "limited cash", 5.0), T(14, "mint twenty five", 7.2), T(14, "thirty nine", 9.0),
        T(14, "sixty seven", 10.2), T(14, "one hundred thirty four", 11.6), T(14, "price sinks", 14.0), T(14, "Each seller", 16.6))
    times = [t_r1, t_r2, t_r3, t_r4]
    parts = [g("fade", 0.1, txt(346, 18, "toy, not Terra", 12, MUT, "end") + bold(14, 18, f"burn {REDEEM} coins, get:", 14, LW, "start"))]
    parts.append(g("fade", t_hold, rect(14, 28, 332, 26, P, 8, MID, 2) + txt(180, 46, "burn coins  →  new tokens  →  sell", 13, MUT)))
    base, u = 184, 0.8
    for i, ((p, m, got, after), t) in enumerate(zip(ROUNDS, times)):
        x = 26 + 82 * i
        h = m * u
        parts.append(g("fade", 0.3, txt(x + 30, base + 16, f"round {i + 1}", 12, MUT)))
        parts.append(g("up", t, rect(x, base - h, 60, h, CORAL, 4) + bold(x + 30, base - h - 8, f"{m}", 16, CORAL)))
    parts.append(g("fade", t_lim, txt(14, 224, "price", 13, MUT, "start") + txt(14, 252, "seller gets", 12, MUT, "start")))
    parts.append(g("fade", t_price - 0.2, bold(70, 224, f"${ROUNDS[0][0]:.2f}", 13, LW)))
    for i, (p, m, got, after) in enumerate(ROUNDS):
        x = 128 + 62 * i
        parts.append(g("pop", t_price + 0.35 * i, txt(x - 30, 224, "→", 13, MUT) + bold(x, 224, f"${after:.2f}", 13, CORAL)))
    for i, (p, m, got, after) in enumerate(ROUNDS):
        x = 128 + 62 * i
        parts.append(g("pop", t_less + 0.3 * i, bold(x, 252, f"${got}", 14, LW)))
    parts.append(cap("more tokens, each worth less", t_less + 1.4, y=286, fs=15))
    return both(*parts)


figs["LoopToy"] = loop_toy()


# ---------- 15 Terra ----------
def terra_fall():
    t_peak, t_app, t_rate, t_conf, t_rush, t_two, t_times, t_both, t_name = (
        T(15, "At its peak", 5.0), T(15, "sixteen of", 6.0), T(15, "nearly twenty percent", 3.0), T(15, "trust broke", 8.4),
        T(15, "rushed to redeem", 9.8), T(15, "In two days", 11.4), T(15, "eighty times", 13.8), T(15, "That is", 15.4),
        T(15, "death spiral", 17.0))
    parts = [g("fade", 0.1, bold(14, 18, "Terra", 14, MUT, "start"))]
    parts.append(g("fade", t_conf - 0.8, bold(346, 18, f"May {TERRA_YEAR}", 14, CORAL, "end")))
    w = 332
    parts.append(g("fade", t_peak, rect(14, 28, w, 30, LW, 5) + bold(180, 48, f"Terra's coin: ~${PEAK} billion", 14, G)))
    # the two tokens, as they are named; they make way for the bars
    pair = g("pop", T(15, "dollar coin", 1.0), coin(120, 54, 24) + txt(120, 96, "dollar coin", 14, LW))
    pair += g("pop", T(15, "Luna", 2.4), circle(244, 54, 24, CORAL) + bold(244, 60, "L", 18, INK) + txt(244, 96, "Luna", 14, LW))
    parts.append(g("out", t_peak - 0.4, pair))
    wa = w * int(ANCHOR) / int(PEAK)
    parts.append(g("grow", t_app + 0.4, rect(14, 64, wa, 24, LIME, 4)))
    parts.append(g("fade", t_app + 1.0, bold(14 + wa / 2, 81, f"~${ANCHOR} billion of it in Anchor", 13, G)))
    parts.append(g("pop", t_rate, bold(346, 106, f"the Anchor app paid {RATE}% a year", 13, LIME, "end")))
    # the loop
    boxes = [(14, 118, "redeem the coin", t_rush), (206, 118, "mint Luna", t_two), (206, 180, "Luna price falls", t_two + 1.2), (14, 180, "trust falls", t_conf)]
    for x, y, s, t in boxes:
        parts.append(g("pop", t, rect(x, y, 140, 34, P, 8, CORAL, 2) + bold(x + 70, y + 22, s, 13, LW)))
    parts.append(g("fade", t_two, arrow(158, 135, 202, 135, CORAL)))
    parts.append(g("fade", t_two + 1.2, arrow(276, 155, 276, 177, CORAL)))
    parts.append(g("fade", t_two + 1.6, arrow(202, 197, 158, 197, CORAL)))
    parts.append(g("fade", t_two + 2.0, arrow(84, 177, 84, 155, CORAL)))
    # Luna's supply, to scale
    full = 250
    parts.append(g("fade", T(15, "Luna", 2.4) + 0.4, txt(14, 238, "Luna supply", 13, MUT, "start") + rect(96, 228, full * float(LB) / float(LA), 14, CORAL, 2)
                   + bold(104 + full * float(LB) / float(LA), 240, f"{LB} billion", 13, LW, "start")))
    parts.append(g("grow", t_times - 0.6, rect(96, 248, full, 14, CORAL, 2)))
    parts.append(g("pop", t_times, bold(14, 260, f"~{TIMES}×", 17, CORAL, "start") + bold(342, 260, f"{float(LA):g} billion", 13, INK, "end")))
    parts.append(g("pop", t_name, bold(180, 287, "a death spiral", 16, CORAL)))
    return both(*parts)


figs["TerraFall"] = terra_fall()


os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = body.replace("\n\n", "\n")
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures")
