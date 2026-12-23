"""Generate the bc-sequencers short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-sequencers/figures.py src/components/shorts/figures/bc-sequencers
Lines, prices and waiting limits come from sims/*.out, which scripts/lang/check.py compares with real runs.
Animation timings come from the narration's word timings in public/shorts/bc-sequencers/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-sequencers"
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


ORDER, FORCED = read("order.out"), read("forced.out")
LINES = {r: (line.split(), win) for r, line, win in find(ORDER, r"rule (\w+) line (.+) ticket (\w+)")}
TIPS = dict((w, int(n)) for w, n in re.findall(r"(\w+) (\d+)", find(ORDER, r"tips (.+)")[0][0]))
FAIR = int(find(ORDER, r"fair Alice (\d+)")[0][0])
M_PAY, A_PAY, M_GET, PROFIT = [int(x) for x in find(ORDER, r"sandwich Mallory_pays (\d+) Alice_pays (\d+) Mallory_gets (\d+) profit (\d+)")[0]]
OP_HOURS = int(find(FORCED, r"op_window_blocks \d+ hours (\d+)")[0][0])
ARB_HOURS = int(find(FORCED, r"arb_delay_blocks \d+ hours_at_most (\d+)")[0][0])
OFFLINE = [tuple(x.split(":")) for x in find(FORCED, r"offline (.+)")[0][0].split()]
# about ten minutes, from Arbitrum's "Inside Nitro" page (quoted on the card)
ARB_USUAL_MIN = 10
assert LINES["first_come"] == (["Alice", "Bob"], "Alice") and LINES["highest_tip"] == (["Bob", "Alice"], "Bob")
assert (OP_HOURS, ARB_HOURS) == (12, 24)
assert [w for w, _, _ in OFFLINE] == ["Alice", "Carol"]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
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


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5, s=1.0):
    return line(f"M{x - 7 * s:g} {y:g} L{x - 2 * s:g} {y + 6 * s:g} L{x + 8 * s:g} {y - 7 * s:g}", color, w)


def head(x, y, way, color=LW, w=2.5):
    d = dict(r=f"M{x - 8:g} {y - 6:g} L{x:g} {y:g} L{x - 8:g} {y + 6:g}", d=f"M{x - 6:g} {y - 8:g} L{x:g} {y:g} L{x + 6:g} {y - 8:g}",
             u=f"M{x - 6:g} {y + 8:g} L{x:g} {y:g} L{x + 6:g} {y + 8:g}")[way]
    return line(d, color, w)


def arrow(path, tip, d, color=LW, w=2.5):
    return drawn(path, d, color, w) + g("fade", d + 0.45, head(*tip, color, w))


def car(x, y, who, fill=LW, ink=G):
    """A transaction drawn as a small car centred at (x, y), with its sender's initial."""
    return (f'<path d="M{x - 13:g} {y - 9:g} L{x - 8:g} {y - 18:g} L{x + 8:g} {y - 18:g} L{x + 13:g} {y - 9:g} Z" fill="{fill}"/>'
            + rect(x - 22, y - 10, 44, 20, fill, 6)
            + circle(x - 12, y + 11, 5, P, fill, 2.5) + circle(x + 12, y + 11, 5, P, fill, 2.5)
            + bold(x, y + 5, who, 14, ink))


def bad_car(x, y, who):
    return car(x, y, who, CORAL, INK)


def booth(x, y, color=LIME, label="sequencer", light=None):
    """The traffic officer's booth; (x, y) is the top centre of its roof."""
    out = (rect(x - 30, y + 12, 60, 46, P, 6, color, 2.5) + rect(x - 36, y + 4, 72, 12, color, 5)
           + rect(x - 18, y + 24, 36, 18, MID, 4) + circle(x, y - 4, 7, light or color))
    if label:
        out += bold(x, y + 74, label, 13, color)
    return out


def road(y, h, label, lx=16, fill=P):
    return rect(8, y, 344, h, fill, 10) + txt(lx, y + 16, label, 12, MUT, "start")


def block(x, y, w, h, label, stroke=LW, fill=MID, fs=13, ink=LW):
    return rect(x, y, w, h, fill, 6, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, h / 2, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def lock(x, y, color=LIME):
    return (line(f"M{x - 7:g} {y:g} V{y - 6:g} Q{x - 7:g} {y - 15:g} {x:g} {y - 15:g} Q{x + 7:g} {y - 15:g} {x + 7:g} {y - 6:g} V{y:g}", color, 3)
            + rect(x - 11, y - 1, 22, 17, color, 4))


def person(x, y, color):
    return circle(x, y, 7, color) + f'<path d="M{x - 11:g} {y + 22:g} Q{x - 11:g} {y + 9:g} {x:g} {y + 9:g} Q{x + 11:g} {y + 9:g} {x + 11:g} {y + 22:g} Z" fill="{color}"/>'


def both(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = both(
    fade(0.1, road(62, 118, "rollup")),
    fade(0.1, line("M20 128 H340", MID, 3, True)),
    pop(0.3, booth(262, 72)),
    move(0.4, 0.7, -70, 0, car(182, 118, "B") + bold(182, 88, "1", 15, LIME)),
    move(0.5, 0.9, -70, 0, car(118, 118, "A") + bold(118, 88, "2", 15, LIME)),
    move(0.6, 1.1, -40, 0, car(54, 118, "C") + bold(54, 88, "3", 15, LIME)),
    fade(1.4, road(216, 46, "layer one")),
    fade(1.7, block(120, 226, 44, 28, "") + block(176, 226, 44, 28, "") + block(232, 226, 44, 28, "") + line("M164 240 H176 M220 240 H232", LW, 2)),
    arrow("M54 138 V196 Q54 212 72 212 H306 V184", (306, 182, "u"), 1.9, LIME),
    fade(2.3, bold(180, 204, "a side road?", 13, LIME)),
    cap("Who goes first?", 2.4, y=40, fs=18),
)

# ---------- 2 confirmed, then ignored ----------
t_pays, t_sec, t_in, t_main, t_notyet, t_later, t_ign, t_out = (
    T(2, "Alice pays", 0.4), T(2, "under a second", 1.8), T(2, "payment is in", 3.4), T(2, "main chain", 4.6),
    T(2, "not seen", 5.3), T(2, "Later", 6.6), T(2, "ignoring", 7.6), T(2, "locked out", 9))
figs["ConfirmedIgnored"] = both(
    fade(0.1, road(48, 106, "rollup")),
    fade(0.1, booth(258, 58)),
    during(t_pays, t_later, move(t_pays, t_pays + 0.2, -90, 0, car(150, 108, "A"))),
    during(t_in, t_later, pill(96, 52, 108, 28, "\u2713 it's in", LIME, LIME, G)),
    during(t_sec, t_later, bold(316, 100, "< 1 s", 14, LIME)),
    fade(t_main, road(182, 62, "layer one")),
    during(t_notyet, t_later, rect(118, 196, 180, 36, "none", 8, MUT, 2, True) + txt(208, 219, "nothing yet", 13)),
    fade(t_later + 0.25, rect(118, 196, 180, 36, "none", 8, MUT, 2, True) + txt(208, 219, "still no record", 13)),
    move(t_later, t_later + 0.2, -90, 0, car(100, 108, "A")),
    fade(t_ign, pill(96, 52, 108, 28, "\u2717 ignored", CORAL, CORAL, INK)),
    g("fade", t_ign + 0.3, g("shake", t_ign + 0.3, rect(150, 74, 9, 66, CORAL, 3))),
    pop(t_out, bold(190, 122, "?", 36, CORAL)),
    cap("Is she locked out?", t_out, color=CORAL),
)

# ---------- 4 one computer forms the line ----------
t_part, t_batch, t_what, t_order, t_seq, t_officer, t_time, t_arb = (
    T(4, "Part twenty two", 0.4), T(4, "batches", 2), T(4, "what goes in", 3.2), T(4, "what order", 4.2),
    T(4, "the sequencer", 5.2), T(4, "one officer", 6.4), T(4, "time of writing", 8), T(4, "one company", 10.5))
figs["OneLine"] = both(
    fade(0.1, road(46, 122, "rollup")),
    fade(t_batch, block(16, 204, 156, 44, "batch", LIME) ),
    arrow("M180 226 H208", (210, 226, "r"), t_batch + 0.3, LIME),
    fade(t_batch + 0.6, block(216, 204, 128, 44, "layer one")),
    pop(t_seq, booth(294, 58)),
    # arriving in a jumble, then lined up
    move(0.4, t_what, -142, -28, car(208, 118, "B")),
    move(0.6, t_what + 0.2, -12, 26, car(146, 118, "C")),
    move(0.8, t_what + 0.4, 112, -24, car(84, 118, "A")),
    pop(t_order, bold(208, 90, "1", 16, LIME)),
    pop(t_order + 0.25, bold(146, 90, "2", 16, LIME)),
    pop(t_order + 0.5, bold(84, 90, "3", 16, LIME)),
    pop(t_officer, circle(294, 54, 14, "none", LIME, 2.5)),
    arrow("M146 150 V198", (146, 198, "d"), t_order + 0.9, LIME),
    fade(t_time, txt(180, 270, "Optimism toolkit chains: one each", 13, LW)),
    fade(t_arb, txt(180, 290, "Arbitrum One: run by one company", 13, LW)),
)

# ---------- 5 the order decides who wins ----------
t_one, t_first, t_bob, t_fc, t_ag, t_ht, t_bg, t_use = (
    T(5, "one ticket", 0.6), T(5, "Alice asks first", 2), T(5, "bigger tip", 3.4), T(5, "first come", 4.8),
    T(5, "Alice gets", 5.8), T(5, "highest tip", 7), T(5, "Bob gets", 8), T(5, "rules like", 9.5))


def ticket(x, y, fill=LIME, ink=G):
    return (rect(x - 42, y - 17, 84, 34, fill, 6) + circle(x - 42, y, 6, G) + circle(x + 42, y, 6, G)
            + line(f"M{x + 22:g} {y - 12:g} V{y + 12:g}", ink, 1.5, True) + bold(x - 8, y + 5, "ticket", 14, ink))


def panel(x):
    return rect(x, 108, 164, 152, P, 12, MID)


who = lambda n, x, y: car(x, y, n[0])
assert TIPS == dict(Alice=1, Bob=3)
a_first, b_second = LINES["first_come"][0]
figs["OrderWinner"] = both(
    fade(0.2, txt(180, 18, "one ticket left", 13, LW)),
    pop(t_one, ticket(180, 42)),
    fade(t_first, car(96, 84, "A") + txt(96, 58, "1st, tip 1", 13, LW)),
    fade(t_first + 0.4, car(264, 84, "B") + txt(264, 58, "2nd, tip 3", 13, MUT)),
    pop(t_bob, rect(226, 44, 76, 19, "none", 9, LIME, 2)),
    fade(t_fc, panel(10) + bold(92, 130, "first come", 15, LW)
         + txt(46, 208, "back", 12) + txt(128, 208, "front", 12, LIME)),
    fade(t_fc + 0.3, car(96, 180, "A") + car(46, 180, "B") + head(150, 180, "r", MUT)),
    pop(t_ag, bold(92, 228, "Alice gets it", 15, LIME) + tick(92, 244)),
    fade(t_ht, panel(186) + bold(268, 130, "highest tip", 15, LW) + txt(222, 208, "back", 12) + txt(304, 208, "front", 12, LIME) + head(326, 180, "r", MUT)),
    move(t_ht + 0.2, t_ht + 0.6, -50, 0, car(272, 180, "B")),
    move(t_ht + 0.2, t_ht + 0.6, 50, 0, car(222, 180, "A")),
    pop(t_bg, bold(268, 228, "Bob gets it", 15, LIME) + tick(268, 244)),
    cap("Same requests, two winners.", t_use),
)

# ---------- 6 a fast reply is a promise ----------
t_place, t_sec, t_soft, t_batch, t_fin, t_set, t_late, t_chg = (
    T(6, "places", 0.5), T(6, "under a second", 2.2), T(6, "soft confirmation", 3.8), T(6, "Later", 5.2),
    T(6, "finalizes", 6.8), T(6, "settled", 8.4), T(6, "too late", 9.6), T(6, "can still change", 10.8))
SX = [62, 180, 298]


def station(i, name, color=MUT, dash=False):
    return rect(SX[i] - 50, 62, 100, 104, P, 12, color, 2.5, dash) + bold(SX[i], 188, name, 14, LW)


figs["SoftPromise"] = both(
    fade(0.1, line("M20 136 H340", MID, 4, True)),
    fade(0.2, station(0, "sequencer", LIME, True)),
    fade(0.3, station(1, "layer one", MID)),
    fade(0.4, station(2, "finalized", MID)),
    during(t_place, t_batch, move(t_place, t_place + 0.2, -40, 0, car(SX[0], 128, "A"))),
    pop(t_sec, pill(SX[0] - 42, 74, 84, 26, "\u2713 < 1 s", LIME, LIME, G)),
    pop(t_soft, bold(SX[0], 212, "soft: a promise", 13, LIME)),
    during(t_batch, t_fin, move(t_batch, t_batch + 0.1, SX[0] - SX[1], 0, car(SX[1], 128, "A"))),
    fade(t_batch + 0.6, block(SX[1] - 40, 72, 80, 26, "batch", LW)),
    move(t_fin, t_fin + 0.1, SX[1] - SX[2], 0, car(SX[2], 128, "A")),
    pop(t_fin + 0.6, lock(SX[2], 84)),
    fade(t_set, rect(SX[2] - 50, 62, 100, 104, "none", 12, LIME, 2.5) + bold(SX[2], 212, "settled", 13, LIME)),
    g("fade", t_late, g("shake", t_late, pill(20, 232, 320, 28, "batch posted too late?", P, CORAL, CORAL, 14))),
    cap("What Alice saw can change.", t_chg, color=CORAL),
)

# ---------- 7 proofs do not save your place ----------
t_part, t_false, t_sums, t_take, t_where, t_sep = (
    T(7, "Part twenty three", 0.4), T(7, "false state root", 2.2), T(7, "wrong sums", 3.8), T(7, "take your transaction", 5.6),
    T(7, "where you wanted", 7.2), T(7, "separate power", 8.6))
figs["ProofsPlace"] = both(
    fade(0.2, rect(8, 24, 166, 210, P, 12, MID) + bold(91, 48, "results", 15, LW)),
    fade(0.3, rect(186, 24, 166, 210, P, 12, MID) + bold(269, 48, "the line", 15, LW)),
    pop(t_false, f'<path d="M91 68 L136 84 V128 Q134 166 91 190 Q48 166 46 128 V84 Z" fill="{MID}" stroke="{LIME}" stroke-width="3"/>'
        + txt(91, 108, "state root", 14, LW)),
    pop(t_sums, tick(91, 140, LIME, 6, 2.2)),
    fade(t_sums + 0.3, bold(91, 218, "proofs guard it", 13, LIME)),
    fade(0.8, booth(312, 70, MUT, "")),
    fade(0.9, car(262, 176, "B") + car(316, 176, "C")),
    move(1.0, t_take, 0, 48, car(214, 128, "A")),
    fade(t_take + 0.4, cross(214, 94, 9)),
    fade(t_where, bold(269, 218, "in? where?", 13, CORAL)),
    cap("Ordering is a separate power.", t_sep),
)

# ---------- 8 the order is worth money ----------
t_mal, t_buy, t_slip, t_pay, t_sell, t_mev, t_full = (
    T(8, "Mallory runs", 0.5), T(8, "buying at ten", 2.2), T(8, "slips a buy", 3.8), T(8, "Alice pays", 5.4),
    T(8, "Mallory sells", 6.8), T(8, "maximal", 8.6), T(8, "Solidity", 10.6))
figs["OrderMoney"] = both(
    fade(0.1, txt(340, 18, "toy prices", 12, MUT, "end")),
    pop(t_mal, booth(52, 20, CORAL, "")) + fade(t_mal, bold(96, 52, "Mallory sequences", 14, CORAL, "start")),
    fade(0.3, rect(8, 92, 344, 74, P, 12, MID) + txt(20, 108, "the line", 12, MUT, "start") + head(340, 138, "r", MUT)),
    # Alice's buy is first in the line, then makes room for Mallory's
    move(t_buy, t_slip + 0.2, 96, 0, car(172, 140, "A")),
    move(t_slip, t_slip + 0.2, 0, -62, bad_car(268, 140, "M")),
    move(t_sell, t_sell + 0.2, -36, 0, bad_car(76, 140, "M")),
    during(t_buy, t_slip, bold(268, 188, f"expects {FAIR}", 14, LW)),
    pop(t_slip + 0.5, bold(268, 188, f"buys at {M_PAY}", 14, CORAL)),
    pop(t_pay, bold(172, 188, f"pays {A_PAY}", 14, LW)),
    pop(t_sell + 0.5, bold(76, 188, f"sells at {M_GET}", 14, CORAL)),
    fade(t_sell + 1.0, pill(100, 204, 160, 30, f"Mallory +{PROFIT}", CORAL, CORAL, INK, 15)),
    fade(t_mev, bold(180, 258, "MEV: value from ordering", 15, LIME)),
    fade(t_full, txt(180, 284, "full trick: the Solidity short", 13, LW)),
)

# ---------- 9 it can go silent ----------
t_fail, t_stop, t_nowhere, t_stuck, t_l1 = (
    T(9, "computers fail", 0.8), T(9, "If it stops", 2.4), T(9, "nowhere", 3.8), T(9, "looks stuck", 5.2), T(9, "Layer one keeps", 6.6))
figs["GoesSilent"] = both(
    fade(0.1, road(28, 128, "rollup")),
    during(0.2, t_fail, booth(270, 46)),
    g("fade", t_fail, g("shake", t_fail + 0.1, booth(270, 46, CORAL, "offline", MID))),
    fade(0.4, car(196, 112, "B") + car(134, 112, "C")),
    move(0.6, t_nowhere, -36, 0, car(72, 112, "A")),
    pop(t_nowhere + 0.4, bold(72, 82, "no reply", 13, CORAL)),
    pop(t_stuck, pill(104, 54, 96, 28, "stuck", CORAL, CORAL, INK, 15)),
    fade(0.3, road(182, 72, "layer one")),
    fade(0.5, block(20, 204, 56, 36, "")),
    pop(t_l1, line("M76 222 H94") + block(94, 204, 56, 36, "", LIME)),
    pop(t_l1 + 0.6, line("M150 222 H168") + block(168, 204, 56, 36, "", LIME)),
    pop(t_l1 + 1.2, line("M224 222 H242") + block(242, 204, 56, 36, "", LIME)),
    cap("Layer one keeps going.", t_l1 + 0.6),
)

# ---------- 10 a side road through layer one ----------
t_build, t_send, t_queue, t_portal, t_arb, t_force = (
    T(10, "second road", 0.8), T(10, "Alice sends", 2.2), T(10, "queues it", 4.4), T(10, "portal", 5.8),
    T(10, "delayed inbox", 7.6), T(10, "forced inclusion", 9.4))
figs["SideRoad"] = both(
    fade(0.1, road(16, 100, "rollup")),
    fade(0.1, booth(218, 28, CORAL, "")),
    fade(0.1, line("M256 36 V104", CORAL, 6)),
    fade(0.1, road(178, 92, "layer one")),
    arrow("M62 92 V164 Q62 196 94 196 H112", (114, 196, "r"), t_build, LIME),
    fade(t_build + 0.3, line("M262 196 H290 Q322 196 322 164 V92", LIME, 2.5, True) + head(322, 92, "u", LIME)),
    fade(t_queue - 0.6, rect(118, 196, 140, 54, MID, 10, LIME) + txt(188, 190, "layer one contract", 12, LW)),
    move(0.4, t_send + 0.2, 0, -142, g("move", t_send + 0.8, car(150, 220, "A"), ";--dx:-88px;--dy:0px")),
    pop(t_queue, bold(216, 228, "queued", 14, LIME)),
    fade(t_portal, txt(14, 290, "Optimism: the portal", 13, LW, "start")),
    fade(t_arb, txt(346, 290, "Arbitrum: delayed inbox", 13, LW, "end")),
    pop(t_force, pill(96, 134, 168, 30, "forced inclusion", LIME, LIME, G, 14)),
)

# ---------- 11 Arbitrum: wait, then force ----------
t_well, t_ten, t_sup, t_day, t_force, t_block = (
    T(11, "well behaved", 0.4), T(11, "ten minutes", 2.4), T(11, "Suppose", 3.8), T(11, "one day", 6), T(11, "force her message", 7.2),
    T(11, "can delay it", 9))


def clock(x, y, r, color):
    return circle(x, y, r, P, color, 3) + line(f"M{x:g} {y:g} V{y - r + 8:g} M{x:g} {y:g} L{x + r - 12:g} {y + 6:g}", color, 3)


figs["ArbitrumForce"] = both(
    fade(0.1, road(14, 98, "the main line") + head(342, 70, "r", MUT)),
    fade(0.1, booth(300, 26, MID, "") ),
    fade(0.2, car(236, 74, "B")),
    fade(0.1, road(182, 70, "layer one: delayed inbox")),
    during(0.3, t_force + 0.4, car(70, 226, "A")),
    during(t_well, t_sup, pill(124, 126, 204, 30, f"usually about {ARB_USUAL_MIN} min", P, LIME, LIME, 14)),
    fade(t_sup + 0.25, pill(124, 126, 204, 30, "\u2717 sequencer ignores it", CORAL, CORAL, INK, 14)),
    pop(t_day - 0.6, clock(36, 146, 24, LW)),
    fade(t_day, bold(128, 176, f"at most {ARB_HOURS} hours", 14, LW, "start")),
    pop(t_force, pill(206, 208, 130, 32, "force it!", LIME, LIME, G, 15)),
    move(t_force + 0.4, t_force + 0.7, -112, 152, car(182, 74, "A", LIME, G)),
    fade(t_block, txt(180, 272, "delayed, yes", 14, MUT)),
    cap("Blocked, no.", t_block + 0.6, y=292),
)

# ---------- 12 Optimism: the rules pull it in ----------
t_tool, t_window, t_hours, t_silent, t_nodes, t_order, t_button = (
    T(12, "portal transactions", 1), T(12, "within a window", 2.4), T(12, "twelve hours", 3.4), T(12, "stays silent", 5),
    T(12, "every node", 6.2), T(12, "order they arrived", 8), T(12, "button", 10))
figs["OptimismPull"] = both(
    fade(0.1, rect(8, 16, 344, 70, P, 10, MID) + txt(20, 34, "layer one portal, in arrival order", 12, LW, "start")),
    fade(t_tool, car(66, 66, "A") + bold(98, 70, "1", 14, LIME)),
    fade(t_tool + 0.5, car(144, 66, "C") + bold(176, 70, "2", 14, LIME)),
    fade(t_window, rect(16, 100, 328, 18, P, 9, MID)),
    g("grow", t_window + 0.2, rect(16, 100, 328, 18, LIME, 9)),
    pop(t_hours, bold(180, 114, f"window: {OP_HOURS} hours", 13, G)),
    fade(0.4, booth(310, 130, MID, "")),
    pop(t_silent, bold(310, 200, "silent", 13, CORAL) + cross(310, 166, 12)),
    fade(t_nodes, "".join(rect(x, 134, 66, 36, MID, 6, LW) + bold(x + 33, 157, f"node", 13, LW) for x in (16, 100, 184))),
    fade(t_nodes + 0.4, line("M49 172 V196 M133 172 V196 M217 172 V196", LIME, 2) + head(49, 196, "d", LIME) + head(133, 196, "d", LIME) + head(217, 196, "d", LIME)),
    fade(t_nodes + 0.4, rect(8, 202, 344, 62, P, 10, MID) + txt(20, 218, "the rollup chain", 12, MUT, "start")),
    move(t_order, t_order + 0.1, -40, -184, car(106, 244, "A")),
    move(t_order + 0.5, t_order + 0.6, -40, -184, car(184, 244, "C")),
    cap("No button to press.", t_button, y=288),
)

# ---------- 13 the side road is slow ----------
t_hours, t_fees, t_mean, t_price, t_warn = (
    T(13, "wait hours", 0.8), T(13, "fees", 2.6), T(13, "Meanwhile", 4.2), T(13, "price you wanted", 4.8), T(13, "warned", 6.6))
figs["SlowRoad"] = both(
    fade(0.1, road(20, 86, "the side road")),
    move(0.2, 0.6, -40, 0, car(70, 74, "A")),
    fade(0.4, line("M104 78 H338", MID, 4, True)),
    move(t_hours, t_hours + 0.1, -116, 0, car(186, 74, "A", MUT, G)),
    fade(t_hours, pill(216, 40, 124, 28, "hours later", P, LW, LW)),
    pop(t_fees, pill(224, 116, 116, 28, "+ layer one fee", CORAL, CORAL, INK)),
    fade(t_mean - 0.4, line("M40 134 V238 H340", MID, 2.5) + txt(46, 138, "price", 12, MUT, "start") + txt(338, 256, "time", 12, MUT, "end")),
    pop(t_mean, circle(70, 214, 7, LIME) + bold(64, 233, "what you wanted", 13, LIME, "start")),
    drawn("M70 214 Q130 214 160 196 T230 176 T310 160", t_price, CORAL, 3.5),
    pop(t_price + 0.6, circle(310, 160, 7, CORAL) + bold(320, 204, "what you get", 13, CORAL, "end")),
    cap("A wait someone can profit from.", t_warn, y=284, color=CORAL),
)

# ---------- 14 not every queue can force ----------
t_three, t_best, t_self, t_mid, t_stop, t_worst, t_ask = (
    T(14, "into three", 1), T(14, "Best", 2.4), T(14, "make blocks", 4), T(14, "Middle", 5.4), T(14, "stall the whole queue", 7),
    T(14, "Worst", 8.8), T(14, "Ask which", 10.6))


def lane(y, color, title, sub, t, t2):
    return (fade(t, rect(8, y, 344, 68, P, 12, color, 2.5) + bold(24, y + 28, title, 16, color, "start"))
            + fade(t2, txt(24, y + 52, sub, 13, LW, "start")))


figs["ThreeRoads"] = both(
    fade(t_three - 0.4, txt(180, 24, "when the sequencer refuses you", 13, LW)),
    lane(36, LIME, "best", "force your way in, or make blocks", t_best, t_best + 0.8),
    pop(t_self, tick(318, 62, LIME, 5, 1.6)),
    lane(114, LW, "middle", "queue, but all of it can be stalled", t_mid, t_mid + 0.8),
    pop(t_stop, rect(306, 126, 9, 26, LW, 2) + rect(322, 126, 9, 26, LW, 2)),
    lane(192, CORAL, "worst", "no road at all", t_worst, t_worst + 0.4),
    pop(t_worst + 0.4, cross(318, 218, 11, CORAL, 5)),
    cap("Which one is yours?", t_ask, y=288),
)

# ---------- 15 spread the job, or share it ----------
t_comm, t_turns, t_bully, t_shared, t_many, t_two, t_lean = (
    T(15, "committee", 0.6), T(15, "take turns", 2), T(15, "one bully", 3.4), T(15, "shared sequencer", 4.8),
    T(15, "many rollups", 6.4), T(15, "two rollups", 8), T(15, "leans on", 10))
NODES3 = [(92, 62), (52, 132), (132, 132)]
figs["SpreadShare"] = both(
    fade(0.1, rect(8, 16, 166, 214, P, 12, MID) + bold(91, 38, "committee", 15, LW)),
    fade(t_comm, line("M92 62 L52 132 H132 Z", MID, 3) + "".join(circle(x, y, 20, MID, LW) + bold(x, y + 5, f"S{i + 1}", 13, LW) for i, (x, y) in enumerate(NODES3))),
    during(t_turns, t_turns + 0.7, circle(*NODES3[0], 25, "none", LIME, 4)),
    during(t_turns + 0.7, t_turns + 1.4, circle(*NODES3[2], 25, "none", LIME, 4)),
    fade(t_turns + 1.4, circle(*NODES3[1], 25, "none", LIME, 4)),
    fade(t_turns, txt(91, 184, "take turns or vote", 13, LW)),
    fade(t_bully, bold(91, 212, "no single bully", 13, LIME)),
    fade(t_shared - 0.3, rect(186, 16, 166, 214, P, 12, MID) + bold(269, 38, "shared", 15, LW)),
    pop(t_shared, block(214, 54, 110, 36, "one network", LIME, MID, 13)),
    fade(t_many, arrow("M244 92 V140", (244, 140, "d"), t_many, LIME) + arrow("M294 92 V140", (294, 140, "d"), t_many, LIME)
         + block(198, 146, 66, 34, "rollup A", LW, MID, 13) + block(274, 146, 66, 34, "rollup B", LW, MID, 13)),
    fade(t_two, rect(192, 140, 154, 48, "none", 10, LIME, 2.5, True) + txt(269, 210, "both steps together", 13, LIME)),
    cap("But they lean on an outsider.", t_lean, y=264, color=CORAL),
)

# ---------- 16 let layer one order ----------
t_own, t_prop, t_slip, t_live, t_costs, t_fast, t_mev = (
    T(16, "no sequencer", 0.8), T(16, "block proposer", 2.4), T(16, "slip in", 3.6), T(16, "stays live", 5.4),
    T(16, "costs", 7.4), T(16, "fast replies", 8.2), T(16, "ordering profit", 9.6))
figs["BasedOrder"] = both(
    fade(0.2, booth(62, 34, MID, "")),
    pop(t_own, cross(62, 68, 24, CORAL, 5) + txt(62, 112, "no sequencer", 13, CORAL)),
    fade(0.3, rect(130, 46, 214, 108, P, 12, LW, 2.5) + txt(237, 34, "next layer one block", 13, LW)),
    pop(t_prop, person(160, 70, LIME) + txt(160, 112, "proposer", 12, LIME)),
    move(t_slip, t_slip + 0.2, -150, 112, rect(196, 66, 136, 68, MID, 10, LIME, 2.5) + bold(264, 88, "rollup block", 13, LW)
         + car(232, 114, "A") + car(296, 114, "B")),
    fade(t_live, pill(68, 168, 224, 30, "live while layer one is live", P, LIME, LIME, 14)),
    fade(t_costs, txt(180, 226, "the costs", 13, MUT)),
    pop(t_fast, pill(18, 238, 154, 30, "slower fast replies", P, CORAL, CORAL)),
    pop(t_mev, pill(188, 238, 154, 30, "profit goes to L1", P, CORAL, CORAL)),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = body.strip() + "\n"
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body)
print(len(figs), "figures written to", OUT)
