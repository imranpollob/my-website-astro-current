"""Generate the tk-interop short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/tk-interop/figures.py src/components/shorts/figures/tk-interop
Unit counts come from the toy in sims/ (imported and replayed here, not retyped). Animation timings come
from the narration's word timings in public/shorts/tk-interop/audio/manifest.json; without it, placeholders.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "tk-interop"
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "sims"))

from _link import Ledger, Link, bank_ledger  # noqa: E402

G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769",
                                               "#ff6f59", "#2a0a05", "#c4d8cc", "#fff")

# ---------- numbers from the toy ----------
link = Link(bank_ledger(), Ledger("copy"))
START = link.home.of("alice")
msg = link.lock("alice", 40, "msg-1")
link.deliver(msg)
LOCK, COPIES, ALICE_LEFT = link.locked(), link.copies(), link.home.of("alice")
back = link.burn("alice", 15, "msg-2")
AFTER_BURN = (link.locked(), link.copies())
link.deliver(back)
AFTER_UNLOCK = (link.locked(), link.copies())
BACK = COPIES - AFTER_UNLOCK[1]
careless = Link(bank_ledger(), Ledger("copy"), check_ids=False)
m = careless.lock("alice", LOCK, "msg-1")
careless.deliver(m)
careless.deliver(m)
TWICE = careless.copies()
UNBACKED = TWICE - careless.locked()
assert (START, LOCK, COPIES, ALICE_LEFT, BACK, TWICE, UNBACKED) == (100, 40, 40, 60, 15, 80, 40)

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"')
              for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]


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
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("{", "&#123;").replace("}", "&#125;"))


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def until(t_out, inner):
    return g("out", t_out, inner)


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def fly(d, dx, dy, inner):
    """Appear at d, offset by (dx, dy), then slide home."""
    return fade(d, move(d + 0.25, dx, dy, inner))


def shake(d, inner):
    return fade(d, g("shake", d, inner))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, dash=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round"{s}/>')


def drawn(path, d, color=LW, w=2.5):
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def tick(cx, cy, color=LIME, s=1.0):
    return line(f"M{cx - 7 * s:g} {cy:g} l{5 * s:g} {5 * s:g} l{10 * s:g} {-11 * s:g}", color, 3.5)


def cross(cx, cy, color=CORAL, r=7):
    return line(f"M{cx - r:g} {cy - r:g} l{2 * r:g} {2 * r:g} M{cx + r:g} {cy - r:g} l{-2 * r:g} {2 * r:g}", color, 3.5)


def padlock(cx, cy, color=LIME):
    return (line(f"M{cx - 6:g} {cy - 4:g} v-5 a6 6 0 0 1 12 0 v5", color, 3)
            + rect(cx - 10, cy - 4, 20, 16, color, 3))


def eye(cx, cy, color=LW):
    return (line(f"M{cx - 13:g} {cy:g} q13 -12 26 0 q-13 12 -26 0 z", color, 2.5)
            + f'<circle cx="{cx:g}" cy="{cy:g}" r="3.5" fill="{color}"/>')


def cap(s, d, y=288, color=LIME, fs=15):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def tag(cx, cy, label, fill=LIME, ink=G, w=72, h=26, fs=12.5):
    return rect(cx - w / 2, cy - h / 2, w, h, fill, 5) + bold(cx, cy + fs * 0.36, label, fs, ink)


def units(cx, cy, n, w=84):
    return tag(cx, cy, f"{n} units", WHITE, G, w)


def copies(cx, cy, n, w=88):
    return (rect(cx - w / 2, cy - 13, w, 26, LW, 5, G, 2, True) + bold(cx, cy + 4.5, f"{n} copies", 12.5, G))


def box(x, y, w, h, title, stroke=MID, fs=13):
    return rect(x, y, w, h, P, 10, stroke) + bold(x + w / 2, y + 19, title, fs)


def private(x, y, w, h, title="Bank A ledger"):
    """The private ledger: a walled box with a padlock."""
    return rect(x, y, w, h, P, 10, LW, 2, True) + bold(x + w / 2 + 10, y + 19, title, 13) + padlock(x + 14, y + 17, LW)


def blocks(cx, cy, color=LIME):
    """A public chain: three linked blocks."""
    out = ""
    for i in (-1, 0, 1):
        out += rect(cx + i * 30 - 10, cy - 10, 20, 20, color, 4)
    out += line(f"M{cx - 20:g} {cy:g} h10 M{cx + 10:g} {cy:g} h10", color, 3)
    return out


def envelope(cx, cy, fill=LW, w=38, h=26):
    x, y = cx - w / 2, cy - h / 2
    return rect(x, y, w, h, fill, 3) + line(f"M{x + 2:g} {y + 3:g} L{cx:g} {cy + 2:g} L{x + w - 2:g} {y + 3:g}", G, 2)


def person(cx, cy, name, color=LW):
    return (f'<circle cx="{cx:g}" cy="{cy - 14:g}" r="9" fill="{color}"/>'
            + rect(cx - 14, cy - 3, 28, 16, color, 8) + bold(cx, cy + 30, name, 13, color))


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = "\n".join([
    fade(0.1, private(12, 56, 128, 150) + units(76, 118, START) + txt(76, 152, "held by Alice", 12)),
    fade(0.3, box(220, 56, 128, 150, "Ethereum", LIME) + blocks(284, 104)
         + pill(230, 140, 108, 44, "lender", P, LIME, LIME, 14)),
    drawn("M146 118 C176 90 196 90 214 118", 0.6, LW, 3),
    fade(0.9, line("M204 112 L215 119 L218 106", LW, 3)),
    pop(1.1, tag(180, 74, "?", CORAL, INK, 36, 34, 20)),
    cap("Three ways across.", 1.5, y=250, fs=18),
])

# ---------- 2 the hook ----------
t_hold = T(2, "holds one hundred", 0.5)
t_lender = T(2, "lending contract", 3.5)
t_pledge = T(2, "pledged", 6.0)
t_take = T(2, "may take", 8.5)
t_cannot = T(2, "cannot read", 12.0)
figs["WrongLedger"] = "\n".join([
    private(10, 46, 136, 170),
    person(48, 122, "Alice"),
    fade(t_hold, units(100, 110, START, 76)),
    fade(t_lender, box(214, 46, 136, 170, "Ethereum", LIME) + blocks(282, 92)
         + pill(230, 122, 104, 44, "lender", P, LIME, LIME, 14) + txt(282, 186, "a lending contract", 12)),
    fade(t_pledge, drawn("M104 126 C130 190 190 190 226 156", t_pledge, LW, 3)),
    fade(t_pledge + 0.7, line("M213 156 L228 155 L223 169", LW, 3) + txt(180, 236, "pledge as collateral", 14, LW, weight=600)),
    fade(t_take, txt(282, 206, "may take it", 12, LW)),
    fade(t_cannot, line("M180 36 V150", CORAL, 4, True) + cross(180, 92, CORAL, 10)),
    cap("Ethereum cannot read Bank A.", t_cannot + 0.3, y=280, color=CORAL),
])

# ---------- 4 one usable copy ----------
t_goods = T(4, "goods in", 0.6)
t_receipt = T(4, "receipt that", 2.4)
t_lock = T(4, "stay locked", 4.5)
t_both = T(4, "both could", 7.0)
t_two = T(4, "two people", 9.0)
t_rule = T(4, "Only one copy", 13.0)


def crate(cx, cy):
    return (rect(cx - 30, cy - 24, 60, 48, LW, 4) + line(f"M{cx - 30:g} {cy - 24:g} L{cx + 30:g} {cy + 24:g} M{cx + 30:g} {cy - 24:g} L{cx - 30:g} {cy + 24:g}", G, 2.5))


def receipt(cx, cy, fill=WHITE):
    return rect(cx - 24, cy - 17, 48, 34, fill, 3) + line(f"M{cx - 15:g} {cy - 7:g} h30 M{cx - 15:g} {cy:g} h30 M{cx - 15:g} {cy + 7:g} h18", G, 2)


figs["OneCopy"] = "\n".join([
    line("M18 88 L84 46 L150 88", LW, 3),
    rect(24, 88, 120, 130, P, 6, LW),
    bold(84, 110, "warehouse", 13),
    fade(t_goods, crate(84, 160)),
    person(300, 96, "Bob"),
    fly(t_receipt, 84 - 222, 160 - 92, receipt(222, 92)),
    fade(t_receipt + 0.7, txt(222, 128, "receipt", 12)),
    pop(t_lock, padlock(84, 164, CORAL) + txt(84, 206, "locked", 13, LIME, weight=600)),
    fade(t_both, person(300, 190, "Carol", CORAL)),
    fade(t_both, drawn("M148 170 C190 180 230 190 270 190", t_both, CORAL, 3)),
    fade(t_two, txt(216, 214, "sold again?", 13, CORAL, weight=600)),
    shake(t_two + 0.4, cross(216, 186, CORAL, 10)),
    cap("Only one copy in use at a time.", t_rule, y=276),
])

# ---------- 5 three ways ----------
t1 = T(5, "Issue the asset", 0.6)
t2 = T(5, "keep it on", 3.6)
t2b = T(5, "mint a copy", 5.6)
t3 = T(5, "messaging network", 7.6)
t4 = T(5, "Each way", 11.0)


def way(y, n, title, color=LW):
    return (rect(10, y, 340, 70, P, 10, MID) + f'<circle cx="32" cy="{y + 35}" r="13" fill="{color}"/>'
            + bold(32, y + 40, str(n), 14, G) + bold(56, y + 21, title, 13, LW, "start"))


figs["ThreeWays"] = "\n".join([
    fade(t1, way(10, 1, "issue it on the public chain") + blocks(200, 56) + tag(296, 56, "token", WHITE, G, 62, 24)),
    fade(t2, way(90, 2, "a keeper holds, mints a copy") + units(110, 137, LOCK, 70) + padlock(170, 138, LIME)),
    fade(t2b, line("M192 137 H228 M220 130 L230 137 L220 144", LW, 3) + copies(284, 137, COPIES, 84)),
    fade(t3, way(170, 3, "a network carries instructions") + tag(100, 217, "ledger", MID, LW, 70, 24)
         + envelope(186, 217) + tag(286, 217, "chain", MID, LW, 70, 24)
         + line("M139 217 H162 M210 217 H247", LW, 2.5, True)),
    cap("Each trusts something different.", t4, y=276),
])

# ---------- 6 issue it there ----------
t_none = T(6, "no bridge", 1.2)
t_rec = T(6, "records the units", 3.4)
t_bui = T(6, "BlackRock's", 5.6)
t_mar = T(6, "March", 9.0)
t_pass = T(6, "pass it", 11.0)
t_hour = T(6, "any hour", 14.0)
figs["IssueThere"] = "\n".join([
    box(10, 10, 340, 250, "Ethereum, a public chain", LIME),
    blocks(180, 58),
    fade(t_none, txt(180, 90, "no bridge needed", 13, LIME, weight=600)),
    fade(t_rec, tag(180, 116, "fund units, issued here", WHITE, G, 190, 28)),
    fade(t_bui, txt(180, 146, "BlackRock's BUIDL", 14, LW, weight=600)),
    fade(t_mar, txt(180, 164, "announced March 2024", 12)),
    fade(t_pass, person(62, 204, "investor") + person(298, 204, "investor") + tick(100, 188, LIME) + tick(328, 178, LIME)
         + txt(180, 244, "both pre-approved", 12, LIME)),
    fly(t_pass + 0.9, -130, 0, tag(245, 204, "units", WHITE, G, 56, 24)),
    fade(t_hour, pill(118, 270, 124, 26, "any hour", P, LIME, LIME, 13)),
])

# ---------- 7 as collateral ----------
t_june = T(7, "June", 0.5)
t_cry = T(7, "Crypto.com", 4.0)
t_der = T(7, "Deribit", 5.0)
t_post = T(7, "post it", 9.0)
t_toy = T(7, "separate from", 12.0)
figs["AsCollateral"] = "\n".join([
    fade(0.1, tag(180, 40, "BUIDL units", WHITE, G, 130, 34, 15)),
    fade(t_june, txt(180, 80, "Securitize, June 2025", 13, LW)),
    fade(t_cry, box(16, 128, 156, 96, "Crypto.com", LIME) + txt(94, 165, "exchange", 12)),
    fade(t_der, box(188, 128, 156, 96, "Deribit", LIME) + txt(266, 165, "exchange", 12)),
    fly(t_post, 180 - 94, 40 - 198, tag(94, 198, "collateral", LIME, G, 100, 28)),
    fly(t_post + 0.2, 180 - 266, 40 - 198, tag(266, 198, "collateral", LIME, G, 100, 28)),
    fade(t_post + 0.8, txt(180, 244, "backs a client's trading", 13, LW, weight=600)),
    fade(t_toy, txt(180, 280, "exchange services, not our toy", 13, MUT)),
])

# ---------- 8 every holder needs approval ----------
t_only = T(8, "only to approved", 2.0)
t_bounce = T(8, "bounces", 6.0)
t_appr = T(8, "is approved", 8.0)
t_repay = T(8, "does not repay", 10.5)
t_sell = T(8, "only to an approved buyer", 12.5)
t_arr = T(8, "Arrange both", 15.0)
AX, LX, Y1 = 66, 282, 100
t_dep = t_appr + 1.0
figs["ApprovedOnly"] = "\n".join([
    box(12, 34, 108, 100, "Alice"),
    box(228, 34, 120, 100, "lender"),
    fade(t_only, txt(180, 20, "approved addresses only", 13, LW, weight=600)),
    g("out", t_dep + 0.3, units(AX, 82, START, 80)),
    fade(t_dep + 0.3, units(AX, 82, START - LOCK, 80)),
    # first try: refused at the door
    until(t_appr, fade(t_bounce - 0.9, move(t_bounce - 0.7, -104, 0, units(190, Y1 + 14, LOCK, 66)))),
    until(t_appr, shake(t_bounce, cross(190, 72, CORAL, 10) + txt(174, 150, "refused", 13, CORAL, weight=600))),
    pop(t_appr, tag(LX + 6, 72, "approved ✓", LIME, G, 100, 24)),
    fly(t_dep, AX - LX, 0, units(LX + 6, Y1 + 14, LOCK, 80)),
    fade(t_repay, txt(216, 172, "loan unpaid?", 13, CORAL, weight=600)),
    fade(t_sell, box(52, 184, 108, 62, "stranger", CORAL) + cross(106, 226, CORAL, 8)),
    fade(t_sell + 0.3, box(200, 184, 148, 62, "approved buyer", LIME) + tick(274, 226)),
    fade(t_sell + 0.6, drawn(f"M{LX + 6} 134 V180", t_sell + 0.6, LIME, 3) + drawn("M232 118 C180 130 120 150 108 180", t_sell, CORAL, 3)),
    cap("Approve both before lending.", t_arr, y=280),
])

# ---------- 9 keeper locks then mints ----------
t_stay = T(9, "stay on", 1.0)
t_lock = T(9, "locks forty", 3.6)
t_final = T(9, "is final", 6.0)
t_mint = T(9, "mints forty", 7.4)
t_pledge = T(9, "can pledge", 9.6)
figs["LockMint"] = "\n".join([
    private(8, 20, 132, 210),
    box(148, 70, 64, 110, "keeper", LW),
    box(220, 20, 132, 210, "Ethereum", LIME),
    blocks(286, 62),
    txt(74, 62, "Alice", 12),
    g("out", t_lock + 0.3, units(74, 82, START)),
    fade(t_lock + 0.3, units(74, 82, ALICE_LEFT)),
    fade(t_stay, rect(20, 150, 108, 66, G, 8, MID) + txt(74, 168, "vault", 12)),
    fly(t_lock, 0, 82 - 196, units(74, 196, LOCK, 80)),
    pop(t_lock + 0.8, padlock(34, 176, CORAL)),
    pop(t_final, txt(180, 120, "lock is", 12, LIME) + txt(180, 136, "final", 12, LIME) + tick(180, 154)),
    fade(t_pledge, box(232, 146, 108, 66, "lender", LIME)),
    until(t_pledge + 0.4, pop(t_mint, copies(286, 108, COPIES, 96))),
    fly(t_pledge + 0.4, 0, 108 - 190, copies(286, 190, COPIES, 90)),
    cap("Lock on one side, mint on the other.", t_mint + 0.6, y=272, fs=14),
])

# ---------- 10 the two totals ----------
t_rev = T(10, "in reverse", 1.0)
t_ret = T(10, "returns fifteen", 2.6)
t_burn = T(10, "burns them", 4.6)
t_unl = T(10, "unlocks fifteen", 6.6)
t_eq = T(10, "that leaves", 8.4)
t_never = T(10, "never outnumber", 11.0)
t_match = T(10, "two match", 14.0)
PX = 6  # pixels per unit
X0 = 60


def bar(y, n, color):
    return rect(X0, y, n * PX, 34, color, 5)


keep = COPIES - BACK
figs["TwoTotals"] = "\n".join([
    txt(X0, 34, "locked on Bank A", 13, LW, "start", weight=600),
    txt(X0, 120, "copies on Ethereum", 13, LW, "start", weight=600),
    bar(44, keep, WHITE), bar(130, keep, LW),
    until(t_unl + 0.4, rect(X0 + keep * PX, 44, BACK * PX, 34, WHITE, 0)),
    until(t_burn + 0.4, rect(X0 + keep * PX, 130, BACK * PX, 34, LW, 0)),
    g("out", t_unl + 0.4, bold(32, 67, str(LOCK), 18)),
    fade(t_unl + 0.4, bold(32, 67, str(AFTER_UNLOCK[0]), 18)),
    g("out", t_burn + 0.4, bold(32, 153, str(COPIES), 18)),
    fade(t_burn + 0.4, bold(32, 153, str(AFTER_BURN[1]), 18)),
    until(t_burn, fade(t_ret, txt(X0 + (keep + BACK / 2) * PX, 188, f"Alice returns {BACK}", 13, LW))),
    until(t_unl, fade(t_burn, txt(X0 + (keep + BACK / 2) * PX, 188, "1. burn", 14, CORAL, weight=600))),
    fade(t_unl, txt(X0 + (keep + BACK / 2) * PX, 104, "2. unlock", 14, LIME, weight=600)),
    fade(t_never, pill(90, 208, 180, 34, "copies ≤ locked", P, LIME, LIME, 16)),
    fade(t_match, line(f"M{X0 + keep * PX + 2} 40 V170", LIME, 2.5, True)),
    cap(f"At rest: {AFTER_UNLOCK[0]} and {AFTER_UNLOCK[1]}.", t_match, y=280),
])

# ---------- 11 the Swift experiment ----------
t_send = T(11, "over Swift", 1.6)
t_exp = T(11, "experiment", 4.4)
t_tell = T(11, "move tokens", 7.6)
t_pub = T(11, "public chains", 10.2)
t_priv = T(11, "private one", 11.6)
t_doz = T(11, "dozen", 13.4)
t_sim = T(11, "simulated", 15.6)


def chain(x, name, kind, color):
    return box(x, 132, 104, 84, name, color) + txt(x + 52, 207, kind, 12)


figs["SwiftTest"] = "\n".join([
    fade(t_send, pill(20, 30, 320, 34, "Swift: the banks' message network", P, LW, LW, 13)),
    fade(t_exp, txt(180, 20, "2023 experiment, with Chainlink", 13, LIME, weight=600)),
    fade(t_tell, drawn("M70 66 V128", t_tell, LW, 3) + drawn("M180 66 V128", t_tell + 0.15, LW, 3)
         + drawn("M290 66 V128", t_tell + 0.3, LW, 3)),
    fade(t_pub, chain(14, "Ethereum", "public", LIME) + chain(128, "Avalanche", "public", LIME)),
    fade(t_priv, chain(242, "Quorum", "private", LW) + padlock(254, 204, LW)),
    pop(t_pub + 0.4, tag(66, 172, "token", WHITE, G, 56, 22)),
    fly(t_pub + 0.9, 66 - 180, 0, tag(180, 172, "token", WHITE, G, 56, 22)),
    fly(t_priv + 0.5, 66 - 294, 0, tag(294, 172, "token", WHITE, G, 56, 22)),
    fade(t_doz, txt(180, 244, "over a dozen institutions", 13, LW, weight=600)),
    shake(t_sim, pill(110, 258, 140, 30, "simulated", P, CORAL, CORAL, 14)),
])

# ---------- 12 the walk ----------
s1 = T(12, "usual instruction", 0.8)
s2 = T(12, "built a", 3.4)
s2b = T(12, "signed with", 5.4)
s3 = T(12, "depository", 6.8)
s4 = T(12, "submitted it", 10.2)
s5 = T(12, "result came", 12.4)
s6 = T(12, "books", 14.4)
W, H = 104, 80
POS = [(8, 30), (128, 30), (248, 30), (248, 160), (128, 160), (8, 160)]
NAMES = ["custodian", "Swift", "depository", "Chainlink", "chain", "books"]
SUBS = ["sent", "built", "approved", "submitted", "moved", "recorded"]
TIMES = [s1, s2, s3, s4, s4 + 0.9, s6]
walk_parts = []
for (x, y), n, sub, t in zip(POS, NAMES, SUBS, TIMES):
    walk_parts.append(rect(x, y, W, H, P, 10, MID))
    walk_parts.append(fade(t, rect(x, y, W, H, "none", 10, LIME, 3)))
    walk_parts.append(bold(x + W / 2, y + 21, n, 15.5))
    walk_parts.append(fade(t, txt(x + W / 2, y + H - 9, sub, 15, LIME)))


def mid(i):
    x, y = POS[i]
    return x + W / 2, y + 46


# the message hops station to station; the old copy leaves as the next one arrives
hops = [(s1, 0, None), (s2, 1, 0), (s3, 2, 1), (s4, 3, 2), (s4 + 0.9, 4, 3), (s5, 5, 4)]
for k, (t, i, prev) in enumerate(hops):
    cx, cy = mid(i)
    env = envelope(cx, cy)
    if prev is not None:
        px, py = mid(prev)
        env = move(t, px - cx, py - cy, env)
    env = fade(t, env)
    if k + 1 < len(hops):
        env = until(hops[k + 1][0], env)
    walk_parts.append(env)
walk_parts += [
    fade(s2b, tag(230, 135, "signed with custodian's key", LW, G, 224, 28, 15)),
    fade(s3 + 0.5, tick(mid(2)[0] + 34, mid(2)[1])),
    fade(s5, line("M60 158 V116 M53 124 L60 114 L67 124", LIME, 3) + txt(68, 141, "status", 15, LIME, "start")),
    cap("In and out in the bank's own language.", s6 + 0.4, y=278, fs=16),
]
figs["MessageWalk"] = "\n".join(walk_parts)

# ---------- 13 a message twice ----------
t_again = T(13, "sent again", 1.4)
t_crit = T(13, "critical", 4.6)
t_nonce = T(13, "stores it", 8.0)
t_ref = T(13, "refuses it", 9.0)
t_without = T(13, "without that check", 11.4)
t_forty = T(13, "forty more", 13.6)
t_nothing = T(13, "backed by nothing", 15.4)
figs["SentTwice"] = "\n".join([
    box(208, 8, 144, 96, "contract", LW),
    fade(0.2, envelope(60, 42, LW, 52, 32) + txt(60, 76, f"lock {LOCK} + nonce", 12, LW)),
    drawn("M90 42 H200", 0.5, LW, 2.5),
    fade(t_again, envelope(60, 114, CORAL, 52, 32) + txt(60, 148, "the same again", 12, CORAL)),
    fade(t_again + 0.3, drawn("M90 112 C150 108 170 88 202 78", t_again + 0.3, CORAL, 2.5)),
    fade(t_nonce, tag(280, 54, "nonce stored", LIME, G, 120, 26)),
    shake(t_ref, tag(280, 86, "2nd: refused", CORAL, INK, 120, 24)),
    fade(t_without, rect(8, 164, 344, 96, P, 10, CORAL, 2, True) + txt(20, 184, "no check:", 13, CORAL, "start", weight=600)
         + txt(98, 207, "locked", 12, LW, "end") + rect(106, 196, LOCK * 2.4, 16, WHITE, 3)
         + bold(106 + LOCK * 2.4 + 16, 209, str(LOCK), 13)
         + txt(98, 237, "copies", 12, LW, "end") + rect(106, 226, LOCK * 2.4, 16, LW, 3)),
    fade(t_without + 0.4, g("out", t_forty, bold(106 + LOCK * 2.4 + 16, 239, str(LOCK), 13))),
    fade(t_forty, rect(106 + LOCK * 2.4, 226, UNBACKED * 2.4, 16, CORAL, 3) + bold(106 + TWICE * 2.4 + 16, 239, str(TWICE), 13, CORAL)),
    cap(f"{UNBACKED} copies backed by nothing.", t_nothing, y=284, color=CORAL),
])

# ---------- 14 rules stay behind ----------
t_live = T(14, "Rules live", 0.6)
t_carry = T(14, "carries units", 3.6)
t_ref = T(14, "refuses Mallory", 7.0)
t_plain = T(14, "lets Mallory", 9.6)
t_own = T(14, "own approved list", 12.6)
t_frz = T(14, "freeze must", 14.6)


def side(x, title, stroke, dash=False):
    return rect(x, 10, 164, 220, P, 10, stroke, 2, dash) + bold(x + 82, 30, title, 13)


figs["RulesStay"] = "\n".join([
    side(10, "Bank A ledger", LW, True), side(186, "copy on Ethereum", LIME),
    fade(t_live, pill(28, 40, 128, 26, "rules inside", P, LIME, LIME, 12.5)),
    fade(t_carry, pill(204, 40, 128, 26, "no rules", P, CORAL, CORAL, 12.5)),
    person(46, 108, "Alice"), person(222, 108, "Alice"),
    person(138, 186, "Mallory", CORAL), person(314, 186, "Mallory", CORAL),
    fade(t_ref, drawn("M62 118 L104 150", t_ref, LW, 3) + cross(108, 154, LIME, 9) + txt(56, 214, "refused", 13, LIME, weight=600)),
    until(t_own, fade(t_plain, drawn("M238 118 L294 164", t_plain, CORAL, 3) + txt(232, 214, "allowed", 13, CORAL, weight=600))),
    fade(t_own, pill(204, 40, 128, 26, "own list", LIME, LIME, G, 12.5)),
    fade(t_own + 0.3, line("M238 118 L280 150", LW, 3) + cross(284, 154, LIME, 9) + txt(232, 214, "refused", 13, LIME, weight=600)),
    fade(t_frz, tag(92, 252, "freeze", LW, G, 90, 26) + tag(268, 252, "freeze", LW, G, 90, 26)
         + line("M140 252 H220 M212 245 L222 252 L212 259", LW, 3)),
    cap("The copy needs its own guard.", t_frz + 0.6, y=288),
])

# ---------- 15 every way trusts something ----------
w1 = T(15, "Way one", 0.5)
w2 = T(15, "Way two", 3.4)
w3 = T(15, "Way three", 6.6)
t_no = T(15, "disagreed", 9.6)
t_hack = T(15, "bridge hacks", 12.0)


def trust(y, n, how, what, t):
    return fade(t, rect(10, y, 340, 58, P, 10, MID) + bold(22, y + 24, f"{n}. {how}", 16, LW, "start")
                + txt(22, y + 47, what, 15.5, LIME, "start"))


figs["TrustChoice"] = "\n".join([
    trust(10, 1, "issue on the public chain", "trust: the chain, the issuer's powers", w1),
    trust(76, 2, "keeper locks and mints", "trust: whoever holds the original", w2),
    trust(142, 3, "a message network", "trust: the carrier and its software", w3),
    fade(t_no, txt(180, 230, "participants disagreed on how to cross", 15.5, LW, weight=600)),
    cap("Choose whom you trust.", t_hack, y=274, fs=19),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures")
