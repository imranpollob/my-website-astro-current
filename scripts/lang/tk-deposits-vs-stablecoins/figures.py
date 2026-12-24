"""Generate the tk-deposits-vs-stablecoins figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/tk-deposits-vs-stablecoins/figures.py src/components/shorts/figures/tk-deposits-vs-stablecoins
Every amount comes from sims/_books.py, which sims/payment.py checks. Animation timings come from the
narration's word timings in public/shorts/tk-deposits-vs-stablecoins/audio/manifest.json; without it,
placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "tk-deposits-vs-stablecoins"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import _books as B  # noqa: E402

W0 = B.start()
DEP = B.deposit_pay(W0)
BAD = B.deposit_pay(W0, settled=False)
BUY = B.buy_coins(W0)
PAID = B.coin_pay(BUY)
RED = B.redeem(PAID)
BIG = B.BIG


def k(v):
    return f"{v}k"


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


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.6), g("fade", t_in, inner))


def swap(t, old, new):
    """old is on screen until t, then new."""
    return g("out", t, old) + g("fade", t + 0.3, new)


def move(t, dx, dy, inner):
    """inner starts offset by (dx, dy) from where it is drawn and slides home at t."""
    return g("move", t, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, t, color=LIME, w=3):
    """A drawn horizontal or vertical arrow with its head."""
    if y1 == y2:
        s = 1 if x2 > x1 else -1
        head = f"M{x2 - 8 * s:g} {y2 - 6:g} L{x2:g} {y2:g} L{x2 - 8 * s:g} {y2 + 6:g}"
    else:
        s = 1 if y2 > y1 else -1
        head = f"M{x2 - 6:g} {y2 - 8 * s:g} L{x2:g} {y2:g} L{x2 + 6:g} {y2 - 8 * s:g}"
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", t, color, w) + g("fade", t + 0.4, line(head, color, w))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def coin(x, y, s, r=19, fill=LIME, ink=G, fs=13):
    return circle(x, y, r, fill, G, 2) + circle(x, y, r - 4, "none", ink, 1.2) + txt(x, y + fs * 0.36, s, fs, ink, weight=600)


def cross(x, y, r=8, color=CORAL, w=4):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=4):
    return line(f"M{x - 8:g} {y:g} L{x - 2:g} {y + 7:g} L{x + 9:g} {y - 8:g}", color, w)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def join(*parts):
    return "\n".join(parts)


# ---------- the one picture: a bank's book, with what it owns and what it owes ----------
ROW = 22


def row_y(y, side, i):
    """Baseline of row i on the owns (0) or owes (1) side of a book whose top is y."""
    return y + 58 + i * ROW if side == 0 else y + 58 + 2 * ROW + 18 + i * ROW


def value(x, y, w, v, fill=LW, fs=13):
    return txt(x + w - 10, y, v, fs, fill, "end", 600)


def label(x, y, s, fill=LW, fs=13):
    return txt(x + 10, y, s, fs, fill, "start")


def book(x, y, w, name, owns, owes, h=176, stake=True, edge=MID):
    """owns and owes are lists of svg strings already placed with row_y."""
    out = rect(x, y, w, h, P, 12, edge)
    out += txt(x + w / 2, y + 21, name, 14, LIME, weight=600) + line(f"M{x + 10:g} {y + 29:g} H{x + w - 10:g}", MID, 2)
    out += txt(x + 10, y + 42, "OWNS", 12, MUT, "start", 600) + txt(x + 10, y + 42 + 2 * ROW + 18, "OWES", 12, MUT, "start", 600)
    out += "".join(owns) + "".join(owes)
    if stake:
        out += line(f"M{x + 10:g} {y + h - 26:g} H{x + w - 10:g}", MID, 1.5)
        out += txt(x + 10, y + h - 9, "owners' stake", 12, MUT, "start") + txt(x + w - 10, y + h - 9, k(B.equity(W0["A"])), 12, MUT, "end")
    return out


def plain_row(x, y, w, side, i, name, v, fill=LW):
    ry = row_y(y, side, i)
    return label(x, ry, name, fill) + value(x, ry, w, v, fill)


def swap_row(x, y, w, side, i, name, old, new, t, fill=LIME):
    ry = row_y(y, side, i)
    return label(x, ry, name) + swap(t, value(x, ry, w, old), value(x, ry, w, new, fill))


def flash(x, y, w, side, i, t, color=LIME):
    ry = row_y(y, side, i)
    return g("fade", t, rect(x + 5, ry - 15, w - 10, 20, "none", 5, color, 2))


def bank_book(x, y, w, name, who, world, **kw):
    """A still book of bank A or B from a state of the toy."""
    b = world[name]
    other = "others"
    return book(x, y, w, "Bank " + name,
                [plain_row(x, y, w, 0, 0, "central money", k(b["owns"]["cbm"])), plain_row(x, y, w, 0, 1, "loans", k(b["owns"]["loans"]))],
                [plain_row(x, y, w, 1, 0, who[1], k(b["owes"][who[0]])), plain_row(x, y, w, 1, 1, other, k(b["owes"][other]))], **kw)


LX, RX, BW = 10, 186, 164

figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, rect(14, 16, 154, 236, P, 14, LIME) + txt(91, 42, "deposit token", 14, LIME, weight=600)
      + g("pop", 0.6, coin(91, 96, "$", 34, LIME, G, 30))
      + txt(91, 160, "Bank A owes you", 14, LW, weight=600)
      + rect(36, 176, 110, 62, MID, 8) + txt(91, 202, "the whole", 13, LW) + txt(91, 220, "bank", 13, LW)),
    g("up", 0.5, rect(192, 16, 154, 236, P, 14, LW) + txt(269, 42, "stablecoin", 14, LW, weight=600)
      + g("pop", 0.9, coin(269, 96, "$", 34, LW, G, 30))
      + txt(269, 160, "an issuer owes you", 14, LW, weight=600)
      + "".join(rect(220 + 34 * (i % 3), 176 + 22 * (i // 3), 30, 18, LW, 4) for i in range(9))),
    cap("same dollar sign, different promise", 1.4, y=280, fs=16),
)

# ---------- 2 Alice pays her supplier ----------
t_owes, t_a, t_b, t_tok, t_two = (T(2, "Alice's company", 2.6), T(2, "She banks", 5.0), T(2, "Bob banks", 6.6),
                                  T(2, "She pays", 8.2), T(2, "two kinds", 9.8))
figs["AlicePays"] = join(
    g("up", 0.3, rect(10, 14, 140, 76, P, 12, LW) + txt(80, 42, "Alice's company", 14, LW, weight=600)),
    g("up", 0.5, rect(210, 14, 140, 76, P, 12, LW) + txt(280, 42, "Bob's company", 14, LW, weight=600)),
    g("fade", t_a, pill(32, 56, 96, 24, "at Bank A", MID, LIME, LW, 13)),
    g("fade", t_b, pill(232, 56, 96, 24, "at Bank B", MID, LIME, LW, 13)),
    arrow(154, 52, 206, 52, t_owes, CORAL),
    g("fade", t_owes + 0.3, txt(180, 40, k(B.PAY), 15, CORAL, weight=600) + txt(180, 74, "owes", 12, MUT)),
    g("pop", t_tok, coin(180, 130, k(B.PAY), 26, LIME, G, 15)),
    g("fade", t_two, line("M166 154 L104 182", MID, 3) + line("M194 154 L256 182", MID, 3)),
    g("up", t_two + 0.2, rect(14, 184, 156, 68, P, 12, LIME) + txt(92, 212, "a bank's token", 14, LIME, weight=600)
      + txt(92, 236, "moves how?", 13, LW)),
    g("up", t_two + 0.6, rect(190, 184, 156, 68, P, 12, LW) + txt(268, 212, "an issuer's coin", 14, LW, weight=600)
      + txt(268, 236, "moves how?", 13, LW)),
    cap("two kinds of dollar token", t_two + 1.0),
)

# ---------- 4 your balance is a promise ----------
t_two_s, t_owns, t_owe, t_bal, t_ask = (T(4, "two sides", 1.0), T(4, "One lists", 2.6), T(4, "other lists", 4.2),
                                        T(4, "Your balance", 6.0), T(4, "ask who owes", 10.0))
X, Y, WW = 60, 14, 240
figs["BalancePromise"] = join(
    g("up", 0.3, rect(X, Y, WW, 210, P, 12, MID) + txt(X + WW / 2, Y + 24, "Bank A's book", 15, LIME, weight=600) + txt(X + WW - 12, Y + 24, "toy", 12, MUT, "end")
      + line(f"M{X + 10} {Y + 34} H{X + WW - 10}", MID, 2)),
    g("fade", t_owns, txt(X + 14, Y + 54, "OWNS", 12, MUT, "start", 600)
      + txt(X + 14, Y + 76, "central bank money", 14, LW, "start") + txt(X + WW - 14, Y + 76, k(W0["A"]["owns"]["cbm"]), 14, LW, "end", 600)
      + txt(X + 14, Y + 98, "loans", 14, LW, "start") + txt(X + WW - 14, Y + 98, k(W0["A"]["owns"]["loans"]), 14, LW, "end", 600)),
    g("fade", t_owe, txt(X + 14, Y + 124, "OWES", 12, MUT, "start", 600)
      + txt(X + 14, Y + 146, "Alice's company", 14, LW, "start") + txt(X + WW - 14, Y + 146, k(W0["A"]["owes"]["alice"]), 14, LW, "end", 600)
      + txt(X + 14, Y + 168, "other customers", 14, LW, "start") + txt(X + WW - 14, Y + 168, k(W0["A"]["owes"]["others"]), 14, LW, "end", 600)
      + line(f"M{X + 10} {Y + 180} H{X + WW - 10}", MID, 1.5) + txt(X + 14, Y + 198, "owners' stake", 13, MUT, "start")
      + txt(X + WW - 14, Y + 198, k(B.equity(W0["A"])), 13, MUT, "end")),
    g("fade", t_bal, rect(X + 6, Y + 130, WW - 12, 23, "none", 6, LIME, 3)),
    g("pop", t_bal + 0.9, pill(70, 236, 220, 28, "the bank's promise to pay", LIME, LIME, G, 14)),
    cap("ask: who owes you?", t_ask),
)

# ---------- 5 a voucher changes hands ----------
t_stay, t_acct, t_trav, t_vouch, t_book, t_money = (T(5, "stay with", 1.0), T(5, "bank account", 2.4), T(5, "Others travel", 4.0),
                                                    T(5, "Whoever holds", 6.0), T(5, "books do not", 7.6), T(5, "money versions", 9.8))
figs["VoucherHands"] = join(
    g("up", t_stay, rect(10, 12, 340, 100, P, 12, MID) + txt(22, 34, "stays with a name", 13, MUT, "start", 600)),
    g("fade", t_acct, rect(22, 46, 172, 52, G, 8, LIME) + txt(34, 68, "book line", 12, MUT, "start")
      + txt(34, 88, "Alice: " + k(W0["A"]["owes"]["alice"]), 15, LW, "start", 600)
      + txt(272, 78, "deposit", 17, LIME, weight=600)),
    g("up", t_trav, rect(10, 124, 340, 140, P, 12, MID) + txt(22, 146, "travels with the paper", 13, MUT, "start", 600)
      + txt(60, 236, "Alice", 14, LW, weight=600) + txt(200, 236, "Bob", 14, LW, weight=600)),
    g("pop", t_trav + 0.3, move(t_vouch, -140, 0, rect(164, 162, 72, 44, LW, 8) + txt(200, 181, "voucher", 13, G, weight=600)
                                + txt(200, 199, "bearer", 12, G))),
    g("fade", t_book, rect(258, 158, 84, 62, G, 8, MID) + txt(300, 180, "shop book", 12, MUT) + txt(300, 204, "unchanged", 13, LIME, weight=600)),
    cap("deposits stay, stablecoins travel", t_money),
)

# ---------- 6 tokenized deposit ----------
t_same, t_still, t_own, t_fdic, t_meets = (T(6, "that same", 1.0), T(6, "still owes", 4.4), T(6, "What the bank", 6.0),
                                           T(6, "deposit insurer", 8.4), T(6, "legal definition", 10.6))
X, Y, WW = 88, 8, 184
figs["SamePromise"] = join(
    book(X, Y, WW, "Bank A",
         [plain_row(X, Y, WW, 0, 0, "central money", k(W0["A"]["owns"]["cbm"])), plain_row(X, Y, WW, 0, 1, "loans", k(W0["A"]["owns"]["loans"]))],
         [swap(t_same, label(X, row_y(Y, 1, 0), "Alice"), label(X, row_y(Y, 1, 0), "Alice's token", LIME)),
          value(X, row_y(Y, 1, 0), WW, k(W0["A"]["owes"]["alice"])), plain_row(X, Y, WW, 1, 1, "others", k(W0["A"]["owes"]["others"]))]),
    flash(X, Y, WW, 1, 0, t_same + 0.3),
    g("pop", t_same + 0.6, coin(318, row_y(Y, 1, 0) - 5, k(W0["A"]["owes"]["alice"]), 26, LIME, G, 13)),
    g("fade", t_same + 0.8, line(f"M{X + WW + 2} {row_y(Y, 1, 0) - 5} H290", LIME, 2.5, True)),
    g("fade", t_still, txt(318, row_y(Y, 1, 0) + 40, "still owed", 12, LIME, weight=600) + txt(318, row_y(Y, 1, 0) + 56, "by Bank A", 12, LIME, weight=600)),
    g("pop", t_own, pill(6, row_y(Y, 0, 0) - 4, 78, 26, "same", P, LIME, LIME, 13)),
    g("up", t_fdic, rect(24, 196, 312, 50, P, 10, LW) + txt(180, 217, "Meets the legal meaning of deposit?", 13, MUT)
      + txt(180, 237, "insured like other deposits", 14, LW, weight=600)),
    g("pop", t_meets + 0.5, tick(322, 236)),
    cap("new record, same promise", t_meets + 1.2),
)

# ---------- 7 stablecoin: a new promise ----------
t_from, t_send, t_mint, t_law, t_one, t_res = (T(7, "from an issuer", 0.8), T(7, "Alice sends", 2.6), T(7, "it mints", 5.4),
                                               T(7, "GENIUS Act", 7.2), T(7, "one dollar of", 9.6), T(7, "our toy", 12.4))
amt = BUY["coins"]["alice"]
figs["IssuerPromise"] = join(
    g("up", 0.2, rect(LX, 40, BW, 100, P, 12, MID) + txt(LX + BW / 2, 62, "Bank A owes", 14, LIME, weight=600)),
    swap(t_send, txt(LX + 14, 94, "Alice", 14, LW, "start") + txt(LX + BW - 14, 94, k(W0["A"]["owes"]["alice"]), 14, LW, "end", 600),
         txt(LX + 14, 94, "issuer", 14, LIME, "start") + txt(LX + BW - 14, 94, k(BUY["A"]["owes"]["issuer"]), 14, LIME, "end", 600)),
    txt(LX + 14, 120, "others", 14, LW, "start") + txt(LX + BW - 14, 120, k(W0["A"]["owes"]["others"]), 14, LW, "end", 600),
    g("up", t_from, rect(RX, 40, BW, 148, P, 12, LW) + txt(RX + BW / 2, 62, "Issuer", 14, LIME, weight=600)
      + txt(RX + 10, 88, "OWNS (reserve)", 12, MUT, "start", 600) + txt(RX + 10, 138, "OWES", 12, MUT, "start", 600)),
    g("fade", t_send + 0.6, txt(RX + 14, 110, "cash at Bank A", 13, LW, "start") + txt(RX + BW - 14, 110, k(BUY["I"]["owns"]["deposit_at_A"]), 14, LW, "end", 600)),
    g("fade", t_mint, txt(RX + 14, 162, "coins out", 13, LW, "start") + txt(RX + BW - 14, 162, k(B.side(BUY["I"], "owes")), 14, LW, "end", 600)),
    arrow(LX + BW + 2, 90, RX - 2, 90, t_send + 0.2),
    g("fade", t_mint, txt(70, 216, "Alice holds", 13, MUT)),
    g("pop", t_mint + 0.3, move(t_mint + 0.6, 138, -40, coin(146, 211, k(amt), 24, LW, G, 13))),
    g("pop", t_one, pill(186, 196, 164, 30, "reserve ≥ coins out", LIME, LIME, G, 14)),
    g("fade", t_res, rect(RX + 6, 94, BW - 12, 24, "none", 6, LIME, 3) + rect(LX + 6, 78, BW - 12, 24, "none", 6, LIME, 3)),
    g("fade", t_law, txt(180, 250, "GENIUS Act: US law of 2025", 13, MUT)),
    cap("a new debt, owed to coin holders", t_res + 0.8),
)

# ---------- 8 what stands behind ----------
t_boe, t_whole, t_pile, t_reuse, t_first = (T(8, "Most deposits", 0.8), T(8, "whole bank", 6.0), T(8, "Behind a stablecoin", 8.0),
                                            T(8, "not reuse", 11.2), T(8, "holders come first", 15.0))
figs["WhatBacks"] = join(
    g("up", 0.2, coin(91, 34, "$", 22, LIME, G, 18) + txt(91, 76, "deposit", 14, LIME, weight=600)),
    g("up", t_boe, rect(16, 90, 150, 126, P, 12, MID) + rect(26, 100, 130, 54, MID, 6) + txt(91, 132, "loans", 14, LW, weight=600)
      + rect(26, 158, 130, 24, MID, 6) + txt(91, 175, "securities", 13, LW) + rect(26, 186, 130, 22, MID, 6) + txt(91, 202, "cash", 13, LW)),
    g("fade", t_whole, rect(12, 86, 158, 134, "none", 14, LIME, 3) + txt(91, 240, "the whole bank", 14, LIME, weight=600)),
    g("up", t_pile, coin(269, 34, "$", 22, LW, G, 18) + txt(269, 76, "stablecoin", 14, LW, weight=600)
      + rect(194, 90, 150, 144, P, 12, LW) + txt(269, 110, "set aside (US law)", 13, MUT)
      + "".join(rect(210 + 40 * (i % 3), 120 + 28 * (i // 3), 34, 22, LW, 4) + txt(227 + 40 * (i % 3), 136 + 28 * (i // 3), "$", 13, G, weight=600) for i in range(9))),
    g("pop", t_reuse, pill(204, 201, 130, 26, "no reuse*", P, CORAL, CORAL, 13)),
    g("fade", t_first, txt(269, 254, "holders are first", 13, LIME, weight=600) + txt(269, 270, "in line for it", 13, LIME, weight=600)),
    g("fade", t_reuse + 0.6, txt(91, 266, "* a few listed exceptions", 12, MUT)),
    cap("two different things to lean on", t_first + 0.9, y=290, fs=14),
)

# ---------- central bank strip, shared by the walk and the trap ----------
CY = 192


def cb_strip(a_svg, b_svg):
    return (rect(10, CY, 340, 58, MID, 12) + txt(180, CY + 18, "central bank owes", 13, MUT)
            + txt(24, CY + 44, "Bank A", 14, LW, "start") + a_svg + txt(236, CY + 44, "Bank B", 14, LW, "start") + b_svg)


def cbv(x, v, fill=LW):
    return txt(x, CY + 44, v, 15, fill, "end", 600)


# ---------- 9 the walk: burn, issue, settle ----------
t_design, t_burn, t_issue, t_move = (T(9, "Alice's payment", 2.2), T(9, "destroys", 3.6), T(9, "creates", 6.4), T(9, "moves from", 11.4))
figs["BurnIssueSettle"] = join(
    book(LX, 8, BW, "Bank A",
         [swap_row(LX, 8, BW, 0, 0, "central money", k(W0["A"]["owns"]["cbm"]), k(DEP["A"]["owns"]["cbm"]), t_move + 0.5, CORAL),
          plain_row(LX, 8, BW, 0, 1, "loans", k(W0["A"]["owns"]["loans"]))],
         [swap_row(LX, 8, BW, 1, 0, "Alice", k(W0["A"]["owes"]["alice"]), k(DEP["A"]["owes"]["alice"]), t_burn + 0.4, CORAL),
          plain_row(LX, 8, BW, 1, 1, "others", k(W0["A"]["owes"]["others"]))], h=176),
    book(RX, 8, BW, "Bank B",
         [swap_row(RX, 8, BW, 0, 0, "central money", k(W0["B"]["owns"]["cbm"]), k(DEP["B"]["owns"]["cbm"]), t_move + 0.9),
          plain_row(RX, 8, BW, 0, 1, "loans", k(W0["B"]["owns"]["loans"]))],
         [swap_row(RX, 8, BW, 1, 0, "Bob", k(W0["B"]["owes"]["bob"]), k(DEP["B"]["owes"]["bob"]), t_issue + 0.4),
          plain_row(RX, 8, BW, 1, 1, "others", k(W0["B"]["owes"]["others"]))], h=176),
    flash(LX, 8, BW, 1, 0, t_burn, CORAL),
    flash(RX, 8, BW, 1, 0, t_issue),
    during(t_burn, t_burn + 1.4, coin(92, row_y(8, 1, 0) - 5, k(B.PAY), 17, CORAL, INK, 12) + cross(92, row_y(8, 1, 0) - 5, 14, INK, 3)),
    g("pop", t_issue, coin(268, row_y(8, 1, 0) - 5, k(B.PAY), 17, LIME, G, 12)),
    cb_strip(swap(t_move + 0.5, cbv(124, k(W0["C"]["owes"]["A"])), cbv(124, k(DEP["C"]["owes"]["A"]), CORAL)),
             swap(t_move + 0.9, cbv(336, k(W0["C"]["owes"]["B"])), cbv(336, k(DEP["C"]["owes"]["B"]), LIME))),
    g("fade", t_move, move(t_move + 0.1, -40, 0, coin(190, CY + 40, k(B.PAY), 17, LW, G, 12))),
    g("fade", t_design, txt(180, 268, "BIS design: burn and issue", 13, MUT)),
    cap("burn, issue, settle", t_move + 1.4, y=290),
)

# ---------- 10 the trap: no settlement ----------
t_burns, t_say, t_nothing, t_owes_b, t_lend, t_fix = (
    T(10, "Bank A burns", 2.4), T(10, "Bank B issues", 4.0), T(10, "no central", 5.4), T(10, "now owes Bob", 6.4),
    T(10, "one bank lending", 10.0), T(10, "Settling in", 12.4))


def both(t_in, t_out, inner):
    return during(t_in, t_out, inner)


figs["UnsettledTrap"] = join(
    book(LX, 8, BW, "Bank A",
         [swap_row(LX, 8, BW, 0, 0, "central money", k(BAD["A"]["owns"]["cbm"]), k(DEP["A"]["owns"]["cbm"]), t_fix + 0.5, CORAL),
          plain_row(LX, 8, BW, 0, 1, "loans", k(BAD["A"]["owns"]["loans"]))],
         [swap_row(LX, 8, BW, 1, 0, "Alice", k(W0["A"]["owes"]["alice"]), k(BAD["A"]["owes"]["alice"]), t_burns + 0.3, CORAL),
          plain_row(LX, 8, BW, 1, 1, "others", k(BAD["A"]["owes"]["others"])),
          both(t_owes_b, t_fix, label(LX, row_y(8, 1, 2), "Bank B", CORAL) + value(LX, row_y(8, 1, 2), BW, k(BAD["A"]["owes"]["bank_B"]), CORAL))],
         h=186, stake=False),
    book(RX, 8, BW, "Bank B",
         [swap_row(RX, 8, BW, 0, 0, "central money", k(BAD["B"]["owns"]["cbm"]), k(DEP["B"]["owns"]["cbm"]), t_fix + 0.9),
          plain_row(RX, 8, BW, 0, 1, "loans", k(BAD["B"]["owns"]["loans"]))],
         [swap_row(RX, 8, BW, 1, 0, "Bob", k(W0["B"]["owes"]["bob"]), k(BAD["B"]["owes"]["bob"]), t_say + 0.3),
          plain_row(RX, 8, BW, 1, 1, "others", k(BAD["B"]["owes"]["others"]))], h=186, stake=False),
    both(t_owes_b, t_fix, rect(RX + 5, 160, BW - 10, 24, CORAL, 6) + txt(RX + 10, 177, "IOU from A", 13, INK, "start", 600)
         + txt(RX + BW - 10, 177, k(BAD["B"]["owns"]["claim_on_A"]), 13, INK, "end", 600)),
    cb_strip(swap(t_fix + 0.5, cbv(124, k(W0["C"]["owes"]["A"])), cbv(124, k(DEP["C"]["owes"]["A"]), CORAL)),
             swap(t_fix + 0.9, cbv(336, k(W0["C"]["owes"]["B"])), cbv(336, k(DEP["C"]["owes"]["B"]), LIME))),
    both(t_nothing, t_fix, rect(10, CY, 340, 58, "none", 12, CORAL, 3)),
    g("fade", t_fix, move(t_fix + 0.1, -40, 0, coin(190, CY + 40, k(B.PAY), 17, LW, G, 12))),
    both(t_lend, t_fix, txt(180, 278, "B has lent to A by accident", 15, CORAL, weight=600)),
    cap("settled: no IOU between banks", t_fix + 1.4, y=278),
)

# ---------- the three small books, shared by the stablecoin walk and redemption ----------
MX = [8, 126, 244]
MW = 108


def mini(i, name, edge=MID):
    return rect(MX[i], 112, MW, 102, P, 10, edge) + txt(MX[i] + MW / 2, 132, name, 13, LIME, weight=600)


def mrow(i, j, name, v, fill=LW):
    y = 150 + 36 * j
    return txt(MX[i] + MW / 2, y, name, 12, MUT) + txt(MX[i] + MW / 2, y + 18, v, 15, fill, weight=600)


def mval(i, j, v, fill=LW):
    return txt(MX[i] + MW / 2, 168 + 36 * j, v, 15, fill, weight=600)


def mname(i, j, name):
    return txt(MX[i] + MW / 2, 150 + 36 * j, name, 12, MUT)


def holder(x, name):
    return rect(x, 14, 104, 70, P, 12, LW) + txt(x + 52, 36, name, 14, LW, weight=600) + txt(x + 52, 54, "holds", 12, MUT)


def hv(x, v, fill=LW):
    return txt(x + 52, 76, v, 16, fill, weight=600)


# ---------- 11 stablecoin payment ----------
t_send, t_nob, t_noi, t_still, t_bob = (T(11, "Alice sends", 0.8), T(11, "No bank book", 3.6), T(11, "issuer's book does", 5.4),
                                        T(11, "same total", 8.0), T(11, "Bob now holds", 10.6))
figs["CoinMoves"] = join(
    holder(8, "Alice"), holder(248, "Bob"),
    swap(t_send + 0.2, hv(8, k(BUY["coins"]["alice"])), hv(8, k(PAID["coins"]["alice"]), CORAL)),
    swap(t_send + 1.2, hv(248, k(BUY["coins"].get("bob", 0))), hv(248, k(PAID["coins"]["bob"]), LIME)),
    drawn("M116 50 H244", t_send, MID, 3),
    g("fade", t_send + 0.2, move(t_send + 0.5, -100, 0, coin(230, 50, k(B.PAY), 21, LW, G, 13))),
    mini(0, "Bank A"), mrow(0, 0, "owes issuer", k(PAID["A"]["owes"]["issuer"])),
    mini(1, "Issuer", LW), mrow(1, 0, "reserve", k(B.side(PAID["I"], "owns"))), mrow(1, 1, "coins out", k(B.side(PAID["I"], "owes"))),
    mini(2, "Bank B"), mrow(2, 0, "owes Bob", k(PAID["B"]["owes"]["bob"])),
    g("pop", t_nob, pill(14, 222, 96, 26, "no change", P, MUT, MUT, 13)) + g("pop", t_nob + 0.3, pill(250, 222, 96, 26, "no change", P, MUT, MUT, 13)),
    g("pop", t_noi, pill(132, 222, 96, 26, "no change", P, MUT, MUT, 13)),
    g("fade", t_still, rect(MX[1] + 6, 174, MW - 12, 34, "none", 6, LIME, 3)),
    g("fade", t_bob, rect(248, 14, 104, 70, "none", 12, LIME, 4)),
    cap("only the holder changed", t_bob + 0.8, y=280),
)

# ---------- 12 redemption ----------
t_back, t_burn, t_pay, t_move, t_grow = (T(12, "sends the coins", 3.0), T(12, "burns them", 5.6), T(12, "pays from", 6.8),
                                         T(12, "central bank money", 9.4), T(12, "Bob's deposit", 12.0))
figs["Redeem"] = join(
    holder(248, "Bob"),
    swap(t_back + 0.2, hv(248, k(PAID["coins"]["bob"])), hv(248, k(RED["coins"]["bob"]), CORAL)),
    drawn("M248 50 H180 V108", t_back, MID, 3),
    during(t_back + 0.3, t_burn + 0.5, move(t_back + 0.6, 100, -40, coin(180, 90, k(B.PAY), 21, LW, G, 13))),
    mini(0, "Bank A"), mname(0, 0, "owes issuer"), swap(t_pay, mval(0, 0, k(PAID["A"]["owes"]["issuer"])), mval(0, 0, k(RED["A"]["owes"]["issuer"]), CORAL)),
    mini(1, "Issuer", LW), mname(1, 0, "reserve"), mname(1, 1, "coins out"),
    swap(t_pay, mval(1, 0, k(B.side(PAID["I"], "owns"))), mval(1, 0, k(B.side(RED["I"], "owns")), CORAL)),
    swap(t_burn + 0.3, mval(1, 1, k(B.side(PAID["I"], "owes"))), mval(1, 1, k(B.side(RED["I"], "owes")), LIME)),
    mini(2, "Bank B"), mname(2, 0, "owes Bob"), swap(t_grow + 0.2, mval(2, 0, k(PAID["B"]["owes"]["bob"])), mval(2, 0, k(RED["B"]["owes"]["bob"]), LIME)),
    during(t_burn, t_burn + 1.6, txt(96, 92, "burned", 14, CORAL, weight=600) + cross(132, 87, 7)),
    arrow(62, 232, 298, 232, t_move),
    g("fade", t_move + 0.2, move(t_move + 0.4, -180, 0, coin(240, 232, k(B.PAY), 17, LIME, G, 12))),
    g("fade", t_move + 0.6, txt(180, 262, "central bank money", 13, MUT)),
    cap("now the bank books move", t_grow + 0.8, y=290),
)

# ---------- 13 promises can trade at different prices ----------
t_pass, t_slip, t_notes, t_far, t_dep, t_face = (T(13, "passes hand", 1.0), T(13, "slip below", 3.8), T(13, "old American", 7.0),
                                                 T(13, "far from", 10.0), T(13, "A deposit payment", 12.0), T(13, "face value", 15.0))
figs["ParOrNot"] = join(
    g("fade", 0.3, line("M20 62 H340", LIME, 2.5, True) + txt(166, 52, "one dollar", 13, LIME)),
    g("pop", t_pass, move(t_slip, 0, -34, coin(96, 96, "$", 22, LW, G, 18))),
    g("fade", t_slip + 0.4, txt(96, 136, "coin on the market", 13, LW) + arrow(62, 66, 62, 92, t_slip + 0.4, CORAL)),
    g("up", t_notes, rect(30, 154, 150, 72, LW, 8) + rect(36, 160, 138, 60, "none", 4, G, 1.5) + txt(105, 184, "old bank note", 14, G, weight=600)
      + txt(105, 208, "private bank", 13, G)),
    g("pop", t_far, pill(30, 236, 150, 28, "up to 20% off", CORAL, CORAL, INK, 14)),
    g("pop", t_dep, coin(268, 62, "$", 22, LIME, G, 18)),
    g("fade", t_dep + 0.3, txt(268, 108, "deposit payment", 13, LIME, weight=600) + txt(268, 126, "lands in your bank", 13, LIME)),
    g("fade", t_face, rect(236, 30, 64, 64, "none", 32, LIME, 3) + pill(214, 140, 108, 28, "face value", LIME, LIME, G, 14)),
    cap("a price can drift, a payment at par", t_face + 0.8, y=290, fs=14),
)

# ---------- 14 who can receive it ----------
t_design, t_never, t_bob, t_coin, t_any, t_unchecked, t_weak = (
    T(14, "that design", 0.6), T(14, "never leaves", 2.6), T(14, "Bob gets", 5.0), T(14, "A stablecoin", 7.4),
    T(14, "any wallet", 9.0), T(14, "never checked", 11.0), T(14, "weakness", 13.6))
figs["WhoHolds"] = join(
    g("fade", 0.3, rect(10, 26, 160, 92, P, 12, LIME) + txt(90, 16, "Bank A's checked clients", 12, LIME, weight=600)
      + txt(54, 106, "Alice", 13, LW) + rect(190, 26, 160, 92, P, 12, LIME) + txt(270, 16, "Bank B's checked clients", 12, LIME, weight=600) + txt(306, 106, "Bob", 13, LW)),
    g("fade", t_design, g("shake", t_never + 0.7, move(t_never, -74, 0, coin(128, 66, "A", 20, LIME, G, 15)))),
    g("fade", t_never + 0.5, line("M172 40 V104", CORAL, 5)),
    g("pop", t_bob, coin(306, 66, "B", 20, LIME, G, 15)),
    g("fade", t_coin, txt(180, 140, "a stablecoin", 13, LW, weight=600) + rect(10, 152, 340, 90, P, 12, MID)
      + txt(54, 232, "Alice", 13, LW) + txt(180, 232, "Bob", 13, LW)),
    g("fade", t_any, move(t_any + 0.3, -126, 0, move(t_unchecked, -126, 0, coin(306, 188, "$", 20, LW, G, 16)))),
    g("fade", t_any, rect(272, 160, 68, 58, "none", 8, CORAL, 2, True)),
    g("fade", t_unchecked, txt(306, 232, "unchecked", 13, CORAL, weight=600)),
    g("pop", t_weak, pill(88, 254, 184, 28, "a KYC weakness (BIS)", CORAL, CORAL, INK, 13)),
)

# ---------- 15 insurance ----------
t_none, t_res, t_ins, t_limit, t_mil = (T(15, "no federal", 2.0), T(15, "reserves kept", 4.6), T(15, "A deposit is insured", 8.6),
                                        T(15, "standard amount", 11.4), T(15, "company's million", 16.0))
cover = B.INSURED_LIMIT / BIG
BX, BWID = 24, 312
split = BX + BWID * cover
figs["InsuranceLine"] = join(
    g("up", 0.3, coin(52, 40, "$", 22, LW, G, 18) + txt(86, 36, "stablecoin", 14, LW, "start", 600) + txt(86, 54, "holder", 13, MUT, "start")),
    g("pop", t_none, pill(188, 24, 164, 30, "no federal cover", P, CORAL, CORAL, 14)),
    g("fade", t_res, rect(24, 78, 150, 40, P, 8, MID) + txt(99, 103, "reserve in a bank", 13, LW)
      + rect(210, 78, 126, 40, P, 8, MID) + txt(273, 103, "coin holders", 13, LW) + line("M176 98 H208", CORAL, 3, True) + cross(192, 98, 8)),
    g("up", t_ins, coin(52, 160, "$", 22, LIME, G, 18) + txt(86, 156, "company's deposit", 14, LIME, "start", 600)
      + txt(86, 174, "one bank", 13, MUT, "start") + rect(BX, 196, BWID, 30, MID, 6)),
    g("grow", t_limit, rect(BX, 196, split - BX, 30, LIME, 6)),
    g("fade", t_limit + 0.6, txt((BX + split) / 2, 216, k(B.INSURED_LIMIT), 13, G, weight=600) + txt(BX, 244, "insured, standard amount", 12, LIME, "start")),
    g("fade", t_mil, rect(split + 2, 196, BX + BWID - split - 2, 30, CORAL, 6)
      + txt((split + BX + BWID) / 2, 216, k(B.uninsured(BIG)) + " above the limit", 13, INK, weight=600)),
    g("fade", t_mil + 0.3, txt(BX + BWID, 188, "balance " + k(BIG), 13, LW, "end", 600)),
    cap("cover follows the deposit", t_mil + 1.2, y=284),
)

# ---------- 16 a bank's stablecoin is not its deposit ----------
t_both, t_sub, t_coin, t_dep, t_brand, t_date = (T(16, "offer both", 1.4), T(16, "subsidiary", 3.2), T(16, "a stablecoin", 5.4),
                                                 T(16, "deposit on a ledger", 8.0), T(16, "Same brand", 10.4), T(16, "take effect", 14.0))
figs["TwoDoors"] = join(
    g("up", 0.3, rect(60, 8, 240, 40, P, 10, LW) + txt(180, 34, "one bank group", 15, LW, weight=600)),
    g("fade", t_both, line("M120 48 L90 78", MID, 3) + line("M240 48 L270 78", MID, 3)),
    g("up", t_both, rect(14, 80, 154, 40, P, 10, LIME) + txt(91, 105, "the bank", 14, LIME, weight=600)),
    g("up", t_sub, rect(192, 80, 154, 40, P, 10, LW) + txt(269, 105, "its subsidiary", 14, LW, weight=600)),
    g("pop", t_coin, coin(269, 154, "$", 24, LW, G, 20) + txt(269, 198, "stablecoin", 14, LW, weight=600)),
    g("pop", t_dep, coin(91, 154, "$", 24, LIME, G, 20) + txt(91, 198, "deposit token", 14, LIME, weight=600)),
    g("fade", t_brand, tick(30, 214) + txt(108, 219, "insured to a limit", 13, LIME, weight=600)
      + cross(214, 214, 7) + txt(280, 219, "not insured", 13, CORAL, weight=600)),
    g("fade", t_date, txt(180, 244, "US rules take effect", 13, MUT) + txt(180, 262, "18 January 2027", 15, LW, weight=600)),
    cap("ask who owes you", t_brand + 1.0, y=288, fs=14),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures;", "timed" if CARDS else "placeholder timings")
