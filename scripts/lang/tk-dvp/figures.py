"""Generate the tk-dvp short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/tk-dvp/figures.py src/components/shorts/figures/tk-dvp
Every amount comes from cmd/facts.out (the checked Foundry run) and sims/hashlock.out (the checked toy).
Animation timings come from the narration's word timings in public/shorts/tk-dvp/audio/manifest.json;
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
SLUG = "tk-dvp"
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769",
                                               "#ff6f59", "#2a0a05", "#c4d8cc", "#fff")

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


# ---------- checked numbers ----------
F = {k: int(v) for k, v in (l.split() for l in open(os.path.join(HERE, "cmd", "facts.out")).read().split("\n") if l.strip())}
SIM = open(os.path.join(HERE, "sims", "hashlock.out")).read().split("\n")


def one(pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in SIM) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


BONDS, PAID = F["settle.bonds_bought"], F["settle.cash_paid"]
SHORT, MOVED = F["short.cash_held"], F["short.bonds_moved"]
NBONDS, NPAID = F["naive.buyer_bonds"], F["naive.seller_paid"]
assert (BONDS, PAID, SHORT, MOVED, NBONDS, NPAID, F["safe.seller_bonds"]) == (10, 10_000_000, 8_000_000, 0, 10, 0, 10)
BOND_LOCK, CASH_LOCK = (int(x) for x in one(r"lock minutes bond (\d+) cash (\d+)"))
assert [int(x) for x in one(r"amounts cash (\d+) bonds (\d+)")] == [PAID, BONDS]
WINDOW = int(one(r"shortest window after the reveal (\d+)")[0])
REVEAL, AWAY, BACK = (int(x) for x in one(r"late case reveal (\d+) away (\d+) back (\d+)"))
assert one(r"case buyer offline until late: (.*)")[0] == "buyer lost the cash"
assert (BOND_LOCK, CASH_LOCK, WINDOW) == (120, 60, 61)
M = f"${PAID // 1_000_000}m"
MS = f"${SHORT // 1_000_000}m"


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


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def until(t_out, inner):
    return g("out", t_out, inner)


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def shake(d, inner):
    return fade(d, g("shake", d, inner))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, dash=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round"{s}/>')


def drawn(path, d, color=LW, w=2.5):
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def arrow(x1, y1, x2, y2, d=None, color=LW, w=2.5):
    """A straight arrow; with d it draws in."""
    a = math.atan2(y2 - y1, x2 - x1)
    ax, ay = x2 - 9 * math.cos(a - 0.5), y2 - 9 * math.sin(a - 0.5)
    bx, by = x2 - 9 * math.cos(a + 0.5), y2 - 9 * math.sin(a + 0.5)
    head = f"M{ax:.1f} {ay:.1f} L{x2:g} {y2:g} L{bx:.1f} {by:.1f}"
    body = f"M{x1:g} {y1:g} L{x2:g} {y2:g}"
    if d is None:
        return line(body, color, w) + line(head, color, w)
    return drawn(body, d, color, w) + fade(d + 0.45, line(head, color, w))


def cap(s, d, y=288, color=LIME, fs=15):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def bank(cx, y, name="Bank B", w=92, h=42, fill=LW, ink=G):
    """A bank: a roof over a box, top of the roof at y."""
    roof = f'<path d="M{cx - w / 2 - 4:g} {y + 14} L{cx:g} {y} L{cx + w / 2 + 4:g} {y + 14} Z" fill="{fill}"/>'
    return roof + rect(cx - w / 2, y + 17, w, h - 6, fill, 5) + txt(cx, y + 17 + (h - 6) / 2 + 5, name, 14, ink, weight=600)


def manager(cx, y, w=104, fill=LW, ink=G):
    """The asset manager: a plain office box, the same height as a bank."""
    return (rect(cx - w / 2, y + 6, w, 47, fill, 8)
            + txt(cx, y + 26, "asset", 14, ink, weight=600) + txt(cx, y + 43, "manager", 14, ink, weight=600))


def parties(y=6):
    return bank(58, y) + manager(302, y)


def coin(cx, cy, label=M, r=20, fill=LIME, ink=G, fs=13):
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{fill}"/>' + txt(cx, cy + 4.5, label, fs, ink, weight=600)


def bond(cx, cy, label=f"{BONDS} bonds", w=68, h=40, fill=WHITE, ink=G):
    return (rect(cx - w / 2, cy - h / 2, w, h, fill, 4)
            + txt(cx, cy + 1, label, 13, ink, weight=600)
            + rect(cx - w / 2 + 10, cy + 9, w - 20, 3, MID, 1))


def tick(cx, cy, color=LIME, s=1.0):
    return line(f"M{cx - 7 * s:g} {cy:g} l{5 * s:g} {5 * s:g} l{10 * s:g} {-11 * s:g}", color, 3.5)


def cross(cx, cy, color=CORAL, r=7):
    return line(f"M{cx - r:g} {cy - r:g} l{2 * r:g} {2 * r:g} M{cx + r:g} {cy - r:g} l{-2 * r:g} {2 * r:g}", color, 3.5)


def padlock(cx, cy, color=LIME):
    return (line(f"M{cx - 6:g} {cy - 4:g} v-5 a6 6 0 0 1 12 0 v5", color, 3)
            + rect(cx - 10, cy - 4, 20, 16, color, 3))


def contract(cx, cy, w=104, h=56, top="DvP", bottom="contract", stroke=LIME):
    return (rect(cx - w / 2, cy - h / 2, w, h, P, 10, stroke, 2.5)
            + txt(cx, cy - 3, top, 16, LW, weight=600) + txt(cx, cy + 17, bottom, 13, MUT))


figs = {}

# ---------- cover ----------
figs["Cover"] = "\n".join([
    g("up", 0.1, parties(30)),
    g("pop", 0.6, bond(58, 130)),
    g("pop", 0.6, coin(302, 210, r=24)),
    arrow(100, 130, 272, 130, 0.9, LW, 3),
    arrow(272, 210, 92, 210, 0.9, LIME, 3),
    g("pop", 1.5, rect(146, 142, 68, 56, P, 10, LIME, 2.5) + padlock(180, 168) + txt(180, 193, "tied", 12, MUT)),
    g("fade", 1.0, txt(130, 122, "bonds", 13, MUT) + txt(230, 232, "deposit tokens", 13, MUT)),
    cap("Both legs move, or neither.", 1.8, y=278, fs=16),
])

# ---------- card 2: someone goes first ----------
t_buy = T(2, "buys ten bonds", 0.6)
t_pay = T(2, "Pay first", 3.0)
t_fail = T(2, "might fail", 4.4)
t_send = T(2, "Send the bonds first", 6.2)
t_never = T(2, "never come", 7.8)
t_lose = T(2, "lose it all", 10.0)


def side(y):
    return (pill(10, y, 78, 34, "Bank B", LW, LW, G, 13) + pill(272, y, 78, 34, "manager", LW, LW, G, 13))


figs["SomeoneFirst"] = "\n".join([
    fade(t_buy, txt(180, 20, f"{BONDS} bonds for {M}", 15, LW, weight=600)),
    fade(t_pay, txt(180, 46, "pay first", 13, MUT)),
    side(66),
    fade(t_pay, move(t_pay + 0.3, 130, 0, coin(115, 83, r=19))),
    shake(t_fail, rect(10, 66, 78, 34, CORAL, 8) + txt(49, 88, "fails", 14, INK, weight=600)),
    fade(t_fail + 0.5, line("M262 112 H190", CORAL, 3, True) + cross(180, 112, CORAL, 7)
         + txt(226, 134, "no bonds", 13, CORAL, weight=600)),
    line("M20 150 H340", MID, 2, True),
    fade(t_send, txt(180, 172, "deliver first", 13, MUT)),
    side(190),
    fade(t_send, move(t_send + 0.3, -126, 0, bond(234, 207, w=64, h=36))),
    fade(t_never, line("M98 240 H170", CORAL, 3, True) + cross(180, 240, CORAL, 7)
         + txt(134, 262, "no money", 13, CORAL, weight=600)),
    cap("Whoever goes first can lose it all.", t_lose, y=288, color=CORAL, fs=14),
])

# ---------- card 4: tie the moves ----------
t_risk = T(4, "principal risk", 1.2)
t_dvp = T(4, "delivery versus payment", 3.6)
t_iff = T(4, "if and only if", 6.0)
t_both = T(4, "both happen", 8.4)
t_none = T(4, "nothing does", 9.6)
t_force = T(4, "cannot force", 11.0)
t_half = T(4, "stops half", 13.0)
figs["TieLegs"] = "\n".join([
    during(t_risk, t_dvp, txt(180, 22, "principal risk", 17, CORAL, weight=600)),
    fade(t_dvp + 0.3, txt(180, 22, "delivery versus payment", 16, LIME, weight=600)),
    txt(46, 66, "bonds", 14, LW, weight=600),
    arrow(92, 62, 312, 62, t_dvp, LW, 3.5),
    txt(314, 122, "money", 14, LW, weight=600),
    arrow(268, 118, 48, 118, t_dvp, LIME, 3.5),
    pop(t_iff, rect(148, 50, 64, 80, P, 10, LIME, 2.5) + padlock(180, 90)),
    g("up", t_both, rect(14, 156, 106, 76, P, 10, LIME) + tick(67, 180, LIME, 1.2)
      + txt(67, 208, "both move", 14, LW, weight=600) + txt(67, 225, "good", 12, MUT)),
    g("up", t_none, rect(127, 156, 106, 76, P, 10, LIME) + tick(180, 180, LIME, 1.2)
      + txt(180, 208, "neither", 14, LW, weight=600) + txt(180, 225, "also good", 12, MUT)),
    g("up", t_half, rect(240, 156, 106, 76, CORAL, 10) + cross(293, 180, INK, 8)
      + txt(293, 208, "only one", 14, INK, weight=600) + txt(293, 225, "never", 12, INK)),
    fade(t_force, txt(180, 258, "it cannot make a trade happen", 13, MUT)),
    cap("No half trades.", t_half + 0.4),
])

# ---------- card 5: one book ----------
t_say = T(5, "both the money", 0.8)
t_once = T(5, "all four balances", 3.6)
t_fail = T(5, "any change fails", 6.2)
t_back = T(5, "none of them", 7.4)
t_half = T(5, "Nobody ever sees", 9.0)


def cell(x, y, old, new):
    """A balance that flips at t_once and is restored when a change fails."""
    box = rect(x - 36, y - 18, 72, 28, P, 6)
    return (box + until(t_once, txt(x, y + 1, old, 15, LW, weight=600))
            + during(t_once + 0.3, t_back, txt(x, y + 1, new, 15, LIME, weight=600))
            + fade(t_back + 0.3, txt(x, y + 1, old, 15, LW, weight=600)))


figs["OneBook"] = "\n".join([
    rect(10, 34, 340, 164, "none", 12, MID),
    txt(180, 26, "one ledger", 15, LW, weight=600),
    txt(216, 62, "bonds", 13, MUT),
    txt(304, 62, "money", 13, MUT),
    txt(24, 100, "Bank B", 14, LW, "start", weight=600),
    txt(24, 160, "asset manager", 14, LW, "start", weight=600),
    line("M22 126 H338", MID, 2),
    cell(216, 99, str(BONDS), "0"),
    cell(304, 99, "$0", M),
    cell(216, 159, "0", str(BONDS)),
    cell(304, 159, M, "$0"),
    fade(t_say, txt(180, 220, "one transaction, four changes", 13, MUT)),
    during(t_once + 0.3, t_fail, pill(100, 232, 160, 30, "all four at once", P, LIME, LW, 13)),
    shake(t_fail, pill(100, 232, 160, 30, "one change fails", CORAL, CORAL, INK, 13)),
    cap("All four kept, or none.", t_back + 0.4, y=288),
])

# ---------- card 6: two tokens and a contract ----------
t_bond = T(6, "The bond is", 0.4)
t_ver = T(6, "verified investors", 2.0)
t_cash = T(6, "The money is", 4.0)
t_acct = T(6, "also has an account", 6.4)
t_mid = T(6, "small contract", 9.2)
t_never = T(6, "never holds", 11.0)
figs["TwoTokens"] = "\n".join([
    parties(6),
    pop(t_bond, bond(58, 102, w=80)),
    fade(t_ver, txt(58, 142, "bond token:", 12, LW, weight=600) + txt(58, 158, "verified", 12, MUT)
         + txt(58, 173, "investors only", 12, MUT)),
    pop(t_cash, coin(302, 102, r=24, fs=14)),
    fade(t_cash, txt(302, 142, "deposit token:", 12, LW, weight=600) + txt(302, 158, "Bank A owes", 12, MUT)
         + txt(302, 173, "its holder", 12, MUT)),
    fade(t_acct, bank(180, 4, "Bank A", 76)),
    arrow(138, 32, 108, 32, t_acct + 0.3, LIME, 2.5),
    fade(t_acct + 0.5, txt(180, 82, "Bank B has an", 12, LIME) + txt(180, 97, "account here too", 12, LIME)),
    g("up", t_mid, contract(180, 214)),
    fade(t_never, txt(180, 266, "holds neither token", 14, LIME, weight=600)),
])

# ---------- card 7: the terms ----------
t_write = T(7, "writes the deal", 0.6)
t_bonds = T(7, "Ten bonds", 2.2)
t_price = T(7, "ten million dollars", 3.4)
t_buyer = T(7, "this asset manager", 4.8)
t_dead = T(7, "a deadline", 6.2)
t_only = T(7, "nobody else", 8.6)
t_edit = T(7, "cannot be edited", 11.0)


def term(y, k, v, t):
    return g("up", t, rect(96, y, 244, 30, P, 6) + txt(108, y + 20, k, 13, MUT, "start")
             + txt(328, y + 20, v, 14, LW, "end", weight=600))


figs["PostTerms"] = "\n".join([
    bank(46, 70, w=72),
    arrow(46, 130, 90, 160, t_write, LIME),
    txt(218, 22, "trade 1, stored in the contract", 13, MUT),
    term(34, "seller", "Bank B", t_write),
    term(70, "bonds", str(BONDS), t_bonds),
    term(106, "price", f"${PAID:,}", t_price),
    term(142, "buyer", "asset manager", t_buyer),
    term(178, "deadline", "set by Bank B", t_dead),
    fade(t_only, rect(96, 34, 244, 30, "none", 6, LIME, 2.5) + txt(46, 190, "the poster", 12, LIME)
         + txt(46, 205, "is the seller", 12, LIME)),
    pop(t_edit, rect(96, 218, 244, 36, P, 8, LIME) + padlock(124, 235) + txt(230, 241, "terms cannot be edited", 14, LW, weight=600)),
    cap("The exact deal, written down.", t_edit + 0.5),
])

# ---------- card 8: two approvals ----------
t_both = T(8, "both sides approve", 0.6)
t_b = T(8, "Bank B lets", 2.2)
t_m = T(8, "asset manager lets", 4.0)
t_none = T(8, "moves nothing", 8.0)
t_perm = T(8, "Permission is not payment", 9.6)
figs["TwoApprovals"] = "\n".join([
    parties(6),
    bond(58, 98),
    coin(302, 98, r=22),
    g("up", t_both, contract(180, 222)),
    fade(t_b, move(t_b + 0.2, -50, -76, pill(62, 154, 116, 30, f"may move {BONDS}", P, LIME, LW, 13, True))),
    fade(t_m, move(t_m + 0.2, 46, -76, pill(182, 154, 124, 30, f"may move {M}", P, LIME, LW, 13, True))),
    fade(t_none, txt(58, 138, "still here", 13, LIME, weight=600) + txt(302, 138, "still here", 13, LIME, weight=600)),
    fade(t_none, txt(180, 268, "balances: unchanged", 13, MUT)),
    cap("Permission is not payment.", t_perm),
])

# ---------- card 9: one call ----------
t_call = T(9, "calls settle", 1.8)
t_who = T(9, "who is calling", 3.6)
t_dead = T(9, "the deadline", 4.6)
t_l1 = T(9, "moves the bonds", 6.0)
t_l2 = T(9, "moves the money", 7.4)
t_tx = T(9, "one transaction", 9.2)
t_rec = T(9, "records them together", 10.6)
LINES = [("function settle(uint id) external {", 0),
         ("require(msg.sender == buyer);", 1),
         ("require(block.timestamp <= deadline);", 1),
         ("bond.safeTransferFrom(seller, buyer, n);", 1),
         ("cash.safeTransferFrom(buyer, seller, p);", 1),
         ("}", 0)]
ys = [44, 66, 86, 110, 132, 152]
code = [rect(8, 8, 344, 156, P, 12),
        "".join(f'<circle cx="{22 + 12 * i}" cy="20" r="4" fill="{MID}"/>' for i in range(3))]
for i, t0, t1 in ((0, t_call, t_who), (1, t_who, t_dead), (2, t_dead, t_l1), (3, t_l1, t_l2), (4, t_l2, t_tx)):
    code.append(during(t0, t1, rect(14, ys[i] - 15, 332, 21, MID, 4)))
code.append(fade(t_tx, rect(16, ys[3] - 16, 328, 45, "none", 6, LIME, 2)))
for (s, ind), y in zip(LINES, ys):
    code.append(txt(20 + 16 * ind, y, s, 12, LW, "start", True))


def bal(x, y, who, what, old, new, t):
    return (rect(x, y, 164, 54, P, 8) + txt(x + 82, y + 19, f"{who}: {what}", 13, MUT)
            + until(t, txt(x + 82, y + 43, old, 17, LW, weight=600))
            + fade(t + 0.3, txt(x + 82, y + 43, new, 17, LIME, weight=600)))


figs["OneCall"] = "\n".join(code + [
    bal(12, 184, "asset manager", "bonds", "0", str(BONDS), t_rec),
    bal(184, 184, "Bank B", "money", "$0", M, t_rec),
    fade(t_tx, txt(180, 260, "one transaction", 14, LIME, weight=600)),
    cap("Both change at the same moment.", t_rec + 0.5),
])

# ---------- card 10: cash short ----------
t_only = T(10, "only eight million", 1.0)
t_l1 = T(10, "bonds move first", 3.0)
t_l2 = T(10, "money move fails", 4.8)
t_rev = T(10, "reverts the whole", 6.6)
t_keepb = T(10, "Bank B keeps", 9.2)
t_keepm = T(10, "asset manager keeps", 10.6)
figs["ShortCash"] = "\n".join([
    parties(6),
    rect(12, 76, 336, 142, "none", 12, MID, 2, True),
    txt(180, 94, "inside one transaction", 13, MUT),
    move(t_rev + 0.4, 212, 0, move(t_l1, -212, 0, bond(62, 128))),
    coin(298, 186, MS, 22),
    fade(t_only, txt(298, 160, f"needs {M}", 13, CORAL, weight=600)),
    during(t_l1, t_rev, arrow(108, 128, 222, 128, None, LW) + txt(165, 120, "leg one", 13, LW, weight=600)),
    during(t_l2, t_rev, line("M268 186 H196", CORAL, 3, True) + cross(182, 186, CORAL, 9)
           + txt(110, 190, "leg two fails", 13, CORAL, weight=600)),
    shake(t_rev, pill(112, 140, 136, 32, "revert: undo", CORAL, CORAL, INK, 14)),
    fade(t_keepb, tick(62, 236, LIME, 1.2) + txt(62, 262, f"still {BONDS} bonds", 13, LIME, weight=600)),
    fade(t_keepm, tick(298, 236, LIME, 1.2) + txt(298, 262, f"still {MS}", 13, LIME, weight=600)),
    cap("Short of cash: nothing moves.", t_keepm + 0.6, y=290),
])

# ---------- card 11: either refuses ----------
t_rules = T(11, "Token rules", 0.6)
t_list = T(11, "investor list", 2.6)
t_ref1 = T(11, "bond refuses", 4.0)
t_nomoney = T(11, "no money moves", 5.0)
t_acct = T(11, "has no account", 6.6)
t_ref2 = T(11, "deposit token refuses", 8.2)
t_undone = T(11, "is undone", 9.8)
t_guard = T(11, "Every rule", 11.0)


def panel(y, title, t):
    return fade(t, rect(8, y, 344, 114, "none", 12, MID) + txt(180, y + 20, title, 13, LW, weight=600))


figs["EitherRefuses"] = "\n".join([
    panel(14, "manager is not a listed investor", t_list - 0.4),
    fade(t_rules, bond(50, 70) + coin(310, 70, r=20)),
    fade(t_ref1, arrow(92, 62, 164, 62, None, CORAL)),
    shake(t_ref1, rect(172, 44, 16, 40, CORAL, 4) + cross(180, 64, INK, 5)),
    fade(t_ref1, txt(122, 98, "bond refuses", 13, CORAL, weight=600)),
    fade(t_nomoney, txt(250, 98, "money stays", 13, LIME, weight=600)),
    panel(144, "Bank B has no account at Bank A", t_acct),
    fade(t_acct, bond(50, 200) + coin(310, 200, r=20)),
    during(t_acct + 0.5, t_undone, arrow(92, 190, 158, 190, None, LW)),
    fade(t_ref2, arrow(282, 208, 214, 208, None, CORAL)),
    shake(t_ref2, rect(196, 188, 16, 40, CORAL, 4) + cross(204, 208, INK, 5)),
    fade(t_ref2, txt(268, 242, "cash refuses", 13, CORAL, weight=600)),
    fade(t_undone, line("M158 190 H100", LIME, 3, True) + line("M108 183 L98 190 L108 197", LIME, 3)
         + txt(106, 242, "bond move undone", 13, LIME, weight=600)),
    cap("Each rule guards the whole trade.", t_guard, y=286),
])

# ---------- card 12: a quiet false ----------
t_some = T(12, "do not revert", 0.8)
t_false = T(12, "answer false", 2.8)
t_care = T(12, "careless contract", 4.6)
t_bmove = T(12, "bonds move", 6.6)
t_nmoney = T(12, "money does not", 7.6)
t_succ = T(12, "still succeeds", 9.0)
t_check = T(12, "Check every answer", 10.6)


def codeline(y, s, color=LW):
    return txt(20, y, s, 12, color, "start", True)


figs["QuietFalse"] = "\n".join([
    rect(8, 8, 344, 90, P, 10),
    codeline(32, "bond.transferFrom(seller, buyer, n);"),
    codeline(54, "cash.transferFrom(buyer, seller, p);"),
    fade(t_care, txt(20, 75, "answer never read", 12, CORAL, "start", weight=600)),
    shake(t_false, pill(230, 63, 114, 28, "returns false", CORAL, CORAL, INK, 13)),
    bank(58, 104),
    manager(302, 104),
    move(t_bmove, -214, 0, bond(302, 190)),
    fade(t_nmoney, txt(58, 195, "paid: $0", 17, CORAL, weight=600)),
    fade(t_nmoney, coin(302, 232, MS, 18, LW)),
    fade(t_succ, pill(110, 120, 140, 30, "succeeded", P, CORAL, CORAL, 14)),
    fade(t_some, txt(180, 180, "no revert", 13, MUT)),
    g("up", t_check, rect(8, 256, 344, 34, P, 8, LIME)
      + txt(180, 278, "cash.safeTransferFrom(...) reverts", 12, LIME, code=True)),
])

# ---------- card 13: two ledgers ----------
t_two = T(13, "money and the bonds", 0.6)
t_no = T(13, "No one transaction", 3.0)
t_lock = T(13, "a lock with", 5.4)
t_coord = T(13, "trusted coordinator", 7.4)
t_stella = T(13, "tested the lock", 9.4)


def ledger(x, title, y=44, h=110):
    return rect(x, y, 158, h, P, 12, MID) + txt(x + 79, y + 22, title, 13, LW, weight=600)


figs["TwoLedgers"] = "\n".join([
    fade(t_two, ledger(10, "cash ledger") + coin(89, 112, r=26, fs=15)),
    fade(t_two + 0.6, ledger(192, "bond ledger") + bond(271, 112, w=84, h=46)),
    fade(t_no, g("shake", t_no, line("M89 36 V24 H165 M195 24 H271 V36", CORAL, 3) + cross(180, 24, CORAL, 9))),
    fade(t_no, txt(180, 174, "no one transaction spans both", 14, CORAL, weight=600)),
    g("up", t_lock, rect(10, 188, 158, 58, P, 10, LIME) + padlock(34, 214)
      + txt(100, 212, "lock and", 14, LW, weight=600) + txt(100, 232, "deadline", 14, LW, weight=600)),
    g("up", t_coord, rect(192, 188, 158, 58, P, 10, LIME) + txt(271, 212, "a trusted", 14, LW, weight=600)
      + txt(271, 232, "coordinator", 14, LW, weight=600)),
    fade(t_stella, rect(6, 184, 166, 66, "none", 12, LW, 2) + txt(89, 270, "Project Stella, 2018", 12, MUT)),
])

# ---------- card 14: one secret ----------
t_sec = T(14, "picks a secret", 0.4)
t_l1 = T(14, "locks the bonds", 2.0)
t_hash = T(14, "hash", 4.0)
t_l2 = T(14, "locks the money", 6.0)
t_take = T(14, "takes the money", 10.4)
t_show = T(14, "shows the secret", 9.4)
t_see = T(14, "Now the manager", 12.4)
t_bonds = T(14, "takes the bonds", 13.6)


def lane(y, title):
    return (rect(8, y, 344, 100, "none", 12, MID) + txt(20, y + 20, title, 13, MUT, "start")
            + rect(116, y + 20, 128, 76, P, 10, LW, 2, True))


figs["OneSecret"] = "\n".join([
    txt(46, 20, "Bank B", 14, LW, weight=600),
    txt(316, 20, "manager", 14, LW, weight=600),
    lane(30, "bond ledger"),
    lane(166, "cash ledger"),
    fade(t_l1, txt(190, 67, f"locked {BOND_LOCK // 60} h", 13, LW) + txt(180, 120, "needs secret", 12, MUT)),
    fade(t_l2, txt(190, 203, f"locked {CASH_LOCK // 60} h", 13, LW) + txt(180, 256, "needs secret", 12, MUT)),
    fade(t_hash, padlock(134, 63) + padlock(134, 199)),
    # bond: Bank B -> lock -> manager
    move(t_bonds, -134, 0, move(t_l1 + 0.3, -134, 0, bond(314, 90, w=64, h=32))),
    # cash: manager -> lock -> Bank B
    move(t_take, 134, 0, move(t_l2 + 0.3, 134, 0, coin(46, 228, r=18))),
    pop(t_sec, pill(8, 134, 76, 28, "secret", LIME, LIME, G, 13)),
    fade(t_show, arrow(70, 164, 116, 194, None, LIME)),
    fade(t_show + 0.4, pill(232, 134, 116, 28, "now public", LIME, LIME, G, 13)),
    fade(t_see, arrow(266, 132, 246, 112, None, LIME)),
    cap("One secret opens both locks.", t_bonds + 0.6, y=290),
])

# ---------- card 15: miss the window ----------
t_never = T(15, "never shows", 0.6)
t_ref = T(15, "get refunds", 2.6)
t_takes = T(15, "takes the money", 4.6)
t_off = T(15, "stays offline", 6.2)
t_back = T(15, "bonds back too", 8.6)
t_risk = T(15, "Principal risk", 10.2)
t_hour = T(15, "over an hour", 12.0)
x0, x1 = 24, 336


def tx(minute):
    return x0 + (x1 - x0) * minute / BACK


figs["MissWindow"] = "\n".join([
    during(t_never, t_takes, pill(70, 6, 220, 28, "no secret: both refunded", P, LIME, LW, 13)),
    fade(t_takes, pill(70, 6, 220, 28, f"Bank B takes the {M}", LIME, LIME, G, 13)),
    txt(84, 58, f"money lock: {CASH_LOCK // 60} h", 13, LW, "start", weight=600),
    rect(x0, 66, tx(CASH_LOCK) - x0, 16, LW, 4),
    txt(84, 108, f"bond lock: {BOND_LOCK // 60} h", 13, LW, "start", weight=600),
    rect(x0, 116, tx(BOND_LOCK) - x0, 16, LW, 4),
    line(f"M{x0} 148 H{x1}", LW, 2),
    "".join(line(f"M{tx(m):.1f} 143 v10", LW, 2) + txt(tx(m), 168, s, 12, MUT)
            for m, s in ((0, "start"), (CASH_LOCK, f"{CASH_LOCK // 60} h"), (BOND_LOCK, f"{BOND_LOCK // 60} h"))),
    fade(t_takes, line(f"M{tx(REVEAL):.1f} 40 V142", LIME, 2.5, True) + coin(tx(REVEAL), 74, "✓", 11, fs=12)),
    fade(t_off, g("grow", t_off, rect(tx(AWAY), 180, x1 - tx(AWAY), 26, CORAL, 5))),
    fade(t_off + 0.8, txt((tx(AWAY) + x1) / 2, 198, "manager offline", 13, INK, weight=600)),
    shake(t_back, line(f"M{tx(BOND_LOCK):.1f} 96 V140", CORAL, 3.5) + txt(262, 104, "expires", 13, CORAL, weight=600)),
    fade(t_back, txt(96, 232, "Bank B has", 13, MUT) + txt(96, 252, f"{M} and {BONDS} bonds", 15, CORAL, weight=600)),
    fade(t_risk, txt(270, 232, "manager has", 13, MUT) + txt(270, 252, "neither", 15, CORAL, weight=600)),
    fade(t_hour, txt(180, 284, f"toy: awake, at least {WINDOW} min to act", 13, LIME, weight=600)),
])

# ---------- card 16: a coordinator ----------
t_one = T(16, "coordinator drives", 0.8)
t_date = T(16, "a test from May", 3.0)
t_link = T(16, "It swapped", 6.0)
t_swap = T(16, "tokenized United States", 9.0)
t_trust = T(16, "coordinator can fail", 12.0)
t_fail = T(16, "can fail", 13.6)


def net(x, a, b):
    return (rect(x, 140, 158, 100, P, 12, MID) + txt(x + 79, 162, a, 13, LW, weight=600)
            + txt(x + 79, 178, b, 12, MUT))


figs["Coordinator"] = "\n".join([
    g("up", t_one, contract(180, 56, 150, 52, "coordinator", "Chainlink, here")),
    fade(t_date, txt(180, 108, "a test, May 2025", 13, LIME, weight=600)),
    fade(t_link, net(10, "payment network", "J.P. Morgan")),
    fade(t_link + 0.5, net(192, "public test chain", "Ondo")),
    arrow(130, 84, 89, 136, t_link + 0.6, LW),
    arrow(230, 84, 271, 136, t_link + 0.9, LW),
    fade(t_swap, coin(89, 210, "$", 18, LIME, G, 16) + txt(89, 258, "dollar deposits", 13, LW)),
    fade(t_swap + 0.5, bond(271, 210, "Treasuries", 90, 36) + txt(271, 258, "tokenized Treasuries", 13, LW)),
    fade(t_trust, rect(101, 26, 158, 60, "none", 12, CORAL, 3, True)),
    shake(t_fail, pill(266, 30, 88, 30, "can fail", CORAL, CORAL, INK, 13)),
    cap("One more thing to trust.", t_trust + 0.4, y=288, color=CORAL),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures")
