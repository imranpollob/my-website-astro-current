"""Generate the bc-transaction-life short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-transaction-life/figures.py src/components/shorts/figures/bc-transaction-life
Fees, the base fee run, the toy block, balances and replacement thresholds come from the sims next to
this file (imported; scripts/lang/check.py runs them and compares their output). Animation timings come
from the narration's word timings in public/shorts/bc-transaction-life/audio/manifest.json; without it,
placeholder times are used.

Sourced constants (not simulated):
  12 second slots, 32 slots per epoch, two thirds: ethereum.org proof-of-stake and gasper pages
  about 15 minutes to finality, at least a third of stake burned: ethereum.org single-slot-finality page
  geth's 10 percent price bump: go-ethereum core/txpool/legacypool (PriceBump: 10)
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.append(os.path.join(HERE, "sims"))
import basefee as BF  # noqa: E402
import execute as EX  # noqa: E402
import finality as FIN  # noqa: E402
import pick as PK  # noqa: E402
import stuck as ST  # noqa: E402
from _tx import ETHER, GWEI, PRICE_BUMP, TRANSFER_GAS, ether, gwei, settle  # noqa: E402

OUT = sys.argv[1]
SLUG = "bc-transaction-life"
G, P, MID, LW, LIME, CORAL, INK, MUT, W = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc", "#fff"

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
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) until t_move, then slides home."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    d = ' stroke-dasharray="4 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, d, color=LW, w=2.5):
    a = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2 - 9 * math.cos(a + s), y2 - 9 * math.sin(a + s)) for s in (-0.55, 0.55)]
    head = (f'<path d="M{pts[0][0]:.1f} {pts[0][1]:.1f} L{x2:g} {y2:g} L{pts[1][0]:.1f} {pts[1][1]:.1f}" fill="none" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", d, color, w) + g("fade", d + 0.45, head)


def dot(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def envelope(cx, cy, w=44, h=30, fill=W, ink=G):
    x, y = cx - w / 2, cy - h / 2
    return (rect(x, y, w, h, fill, 4)
            + f'<path d="M{x + 3:g} {y + 3:g} L{cx:g} {cy + h * 0.08:g} L{x + w - 3:g} {y + 3:g}" fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/>')


def person(x, y, name, color=LW):
    return dot(x, y, 9, color) + f'<path d="M{x - 15:g} {y + 28:g} q15 -26 30 0 z" fill="{color}"/>' + bold(x, y + 45, name, 13)


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


STAGES = ["sign", "send", "wait", "pick", "run", "confirm", "final"]
STAGE_X = [28, 77, 126, 175, 224, 283, 334]


def stages(cur, d=0.2):
    """The progress bar shared by the stage cards: stages before cur are done, cur lights up."""
    out = line(STAGE_X[0], 17, STAGE_X[-1], 17, MID, 3)
    if cur:
        out += line(STAGE_X[0], 17, STAGE_X[cur - 1], 17, LIME, 3)
        out += g("grow", d, line(STAGE_X[cur - 1], 17, STAGE_X[cur], 17, LIME, 3))
    for i, (x, name) in enumerate(zip(STAGE_X, STAGES)):
        out += dot(x, 17, 5, LIME if i < cur else MID)
        if i == cur:
            out += g("pop", d + 0.6, dot(x, 17, 8, LIME))
        out += txt(x, 39, name, 12, LW if i == cur else MUT, weight=600 if i == cur else None)
    return out


# ---------- figures ----------
def cover():
    s = rect(100, 34, 160, 104, W, 10)
    s += f'<path d="M106 42 L180 96 L254 42" fill="none" stroke="{G}" stroke-width="3" stroke-linejoin="round"/>'
    s += g("pop", 0.5, rect(132, 98, 96, 28, LIME, 8) + txt(180, 117, f"{ether(EX.PAY['value'])} ETH", 16, G, weight=600))
    s += bold(180, 166, "Alice → Bob", 17, LW)
    xs = [30, 80, 130, 180, 230, 280, 330]
    s += line(xs[0], 214, xs[-1], 214, MID, 4)
    s += drawn(f"M{xs[0]} 214 L{xs[-1]} 214", 0.9, LIME, 4)
    for i, x in enumerate(xs[:-1]):
        s += g("pop", 0.9 + i * 0.1, dot(x, 214, 7, LIME))
    s += g("pop", 1.6, dot(330, 214, 15, LIME) + txt(330, 220, "✓", 18, G, weight=600))
    s += txt(30, 246, "send", 14, LW, weight=600) + txt(324, 246, "final", 14, LW, weight=600)
    s += txt(180, 278, "one payment, start to finish", 14, MUT)
    return s


def sent_not_paid():
    t_send, t_hash, t_bob, t_q = T(2, "sends Bob", 1.5), T(2, "long code", 3.5), T(2, "Bob checks", 5.5), T(2, "Is Bob", 8)
    s = rect(22, 24, 136, 222, W, 18) + rect(34, 40, 112, 186, G, 8)
    s += bold(90, 64, "Alice", 14) + txt(90, 92, "to Bob", 13, MUT) + bold(90, 118, f"{ether(EX.PAY['value'])} ETH", 22)
    s += rect(48, 134, 84, 30, MID, 8) + g("lit", t_send, rect(48, 134, 84, 30, LIME, 8)) + txt(90, 154, "Send", 14, G, weight=600)
    s += g("pop", t_hash, rect(40, 176, 100, 40, P, 8, LIME) + txt(90, 193, "tx hash", 12, MUT) + txt(90, 209, "0x…", 14, LIME, code=True))
    s += g("up", t_bob, rect(206, 68, 132, 118, P, 12, MID) + person(272, 92, "Bob") + txt(272, 166, "received", 13, MUT))
    s += g("pop", t_bob + 0.9, bold(272, 214, "0 ETH", 24, CORAL))
    s += arrow(160, 118, 200, 118, t_send + 0.5, MUT)
    s += g("pop", t_q, dot(180, 118, 18, CORAL) + txt(180, 126, "?", 22, INK, weight=600))
    s += cap("sent is not the same as paid", t_q + 0.5)
    return s


def signed_form():
    t_who, t_how, t_work, t_most = T(4, "receives it", 1), T(4, "how much", 2), T(4, "much work", 3), T(4, "most she", 4)
    t_nonce, t_sign, t_change = T(4, "nonce", 5.5), T(4, "signs it", 7), T(4, "Change one", 9)
    s = stages(0)
    s += rect(30, 52, 214, 206, W, 10)
    rows = [("to", "Bob", t_who), ("value", None, t_how), ("gas limit", f"{TRANSFER_GAS:,}", t_work),
            ("max fee", f"{gwei(EX.PAY['max_fee'])} gwei", t_most), ("tip", f"{gwei(EX.PAY['tip'])} gwei", t_most + 0.4),
            ("nonce", str(EX.PAY["nonce"]), t_nonce)]
    for i, (k, v, t) in enumerate(rows):
        y = 80 + i * 32
        s += line(42, y + 9, 232, y + 9, "#dbe7e0", 1.5)
        s += g("fade", t, txt(44, y, k, 14, MID, "start"))
        if v is not None:
            s += g("fade", t, txt(230, y, v, 15, G, "end", weight=600))
    y = 112
    s += during(t_how, t_change + 0.3, txt(230, y, f"{ether(EX.PAY['value'])} ETH", 15, G, "end", weight=600))
    s += g("fade", t_change + 0.55, rect(170, y - 17, 66, 23, CORAL, 5) + txt(230, y, "9 ETH", 15, INK, "end", weight=600))
    seal_ok = dot(302, 140, 34, LIME) + txt(302, 136, "signed", 14, G, weight=600) + txt(302, 156, "✓", 18, G, weight=600)
    seal_bad = dot(302, 140, 34, CORAL) + txt(302, 136, "not hers", 13, INK, weight=600) + txt(302, 156, "✗", 18, INK, weight=600)
    s += during(t_sign, t_change + 0.9, g("pop", t_sign, seal_ok))
    s += g("fade", t_change + 1.15, g("shake", t_change + 1.15, seal_bad))
    s += g("fade", t_sign, txt(302, 196, "private key", 12, MUT) + txt(302, 212, "seals every", 12, MUT) + txt(302, 228, "field", 12, MUT))
    s += cap("edit a field, lose the signature", t_change + 1.6, 282)
    return s


def node_spreads():
    t_hand, t_sig, t_bal = T(5, "hands the", 1), T(5, "the signature", 2.5), T(5, "the balance", 3.5)
    t_pass, t_hash, t_name = T(5, "passes it", 4.5), T(5, "hash it", 6), T(5, "only a name", 7)
    s = stages(1)
    s += rect(14, 98, 66, 92, W, 10) + rect(22, 108, 50, 64, G, 5) + bold(47, 146, "wallet", 12)
    s += rect(132, 84, 100, 128, P, 12, LIME) + bold(182, 104, "node", 14)
    s += g("fade", t_hand, move(t_hand + 0.15, -135, 0, envelope(182, 130)))
    s += g("pop", t_sig, txt(182, 170, "signature ✓", 13, LIME, weight=600))
    s += g("pop", t_bal, txt(182, 194, "balance ✓", 13, LIME, weight=600))
    peers = [(314, 78), (314, 148), (314, 218)]
    for i, (x, y) in enumerate(peers):
        s += line(232, 148, x - 24, y, MID, 2, True)
        s += dot(x, y, 25, P, MUT) + txt(x, y + 4, "peer", 12, MUT)
        s += g("fade", t_pass + i * 0.15, move(t_pass + 0.1 + i * 0.15, 182 - x, 130 - y, envelope(x, y, 36, 25)))
    s += g("fade", t_hash, move(t_hash + 0.15, 135, 0, rect(10, 208, 82, 40, LIME, 8) + txt(51, 225, "tx hash", 12, G) + txt(51, 241, "0x…", 13, G, code=True, weight=600)))
    s += cap("a name to track, not a receipt", t_name)
    return s


def waiting_room():
    t_sit, t_rcpt, t_moved, t_read = T(6, "sits in", 0.8), T(6, "no receipt", 2.5), T(6, "Nothing has", 4), T(6, "other people", 5.5)
    s = stages(2)
    s += rect(14, 58, 222, 150, P, 14, MID) + bold(125, 80, "mempool", 14, MUT)
    for x, y in ((56, 112), (196, 108), (64, 172), (190, 178)):
        s += envelope(x, y, 40, 27, MUT)
    s += g("fade", t_sit, move(t_sit + 0.15, 0, -70, envelope(126, 140, 66, 44, LIME) + txt(126, 154, "Alice", 12, G, weight=600)))
    s += g("pop", t_rcpt, rect(246, 66, 100, 46, W, 8) + txt(296, 85, "receipt", 12, MID) + txt(296, 103, "none yet", 14, G, weight=600))
    start = EX.START
    s += g("up", t_moved, rect(14, 218, 222, 40, P, 8, MID) + txt(70, 243, f"Alice {ether(start['Alice']['balance'])} ETH", 14, LW, weight=600)
           + txt(180, 243, f"Bob {ether(start['Bob']['balance'])} ETH", 14, LW, weight=600))
    s += g("fade", t_moved + 0.4, txt(125, 280, "nothing has moved", 14, LIME, weight=600))
    eye = ('<path d="M268 172 q28 -26 56 0 q-28 26 -56 0 z" fill="#e6f5c8"/>' + dot(296, 172, 9, G) + dot(299, 169, 2.5, W))
    s += g("pop", t_read, eye + bold(296, 208, "Mallory", 13, CORAL) + txt(296, 224, "can read it", 12, MUT))
    s += arrow(268, 162, 166, 140, t_read + 0.5, CORAL, 2)
    return s


def two_prices():
    base, tip, mx = EX.BASE // GWEI, EX.PAY["tip"] // GWEI, EX.PAY["max_fee"] // GWEI
    fee = settle(EX.PAY, EX.BASE, TRANSFER_GAS)
    t_base, t_burn, t_tip, t_max, t_never = T(7, "base fee", 2.5), T(7, "burned", 4), T(7, "tip goes", 5.5), T(7, "maximum fee", 7), T(7, "never pays", 9)
    Y0, K = 220, 11  # y of zero, pixels per gwei
    s = txt(18, 20, "price per unit of gas, in gwei", 13, MUT, "start")
    s += line(70, Y0, 190, Y0, MUT, 2)
    y_b, y_t, y_m = Y0 - base * K, Y0 - (base + tip) * K, Y0 - mx * K
    s += g("up", t_base, rect(86, y_b, 88, base * K, MUT, 4) + txt(130, y_b + base * K / 2, f"base {base}", 16, G, weight=600))
    s += g("drop", t_tip, g("fade", t_tip, rect(86, y_t, 88, tip * K - 2, LIME, 4) + txt(130, y_t + 16, f"tip {tip}", 14, G, weight=600)))
    s += g("fade", t_max, line(64, y_m, 196, y_m, CORAL, 3, True) + txt(60, y_m + 5, f"max {mx}", 14, CORAL, "end", weight=600))
    s += g("fade", t_never, txt(130, y_t - 9, "not charged", 12, MUT))
    flame = '<path d="M262 108 q-24 14 -14 34 q4 9 14 10 q20 -2 17 -23 q-6 8 -9 4 q5 -15 -8 -25 z" fill="#ff6f59"/>'
    s += arrow(178, 164, 232, 140, t_burn, CORAL)
    s += g("pop", t_burn + 0.4, flame + bold(264, 170, "burned", 14, CORAL) + txt(264, 188, f"{fee['burned'] // GWEI:,} gwei", 13, MUT))
    s += arrow(178, y_t + 10, 232, 64, t_tip + 0.4, LIME)
    s += g("pop", t_tip + 0.8, rect(238, 40, 106, 46, P, 8, LIME) + txt(291, 59, "block producer", 12, MUT) + txt(291, 77, f"{fee['tip'] // GWEI:,} gwei", 13, LIME, weight=600))
    s += g("up", t_never + 0.3, rect(20, 236, 320, 50, P, 10, MID)
           + txt(180, 256, f"{TRANSFER_GAS:,} gas × ({base} + {tip}) = {fee['paid'] // GWEI:,} gwei", 14, LW, weight=600)
           + txt(180, 276, f"= {ether(fee['paid'])} ETH, to an existing account", 13, MUT))
    return s


def picked_by_tip():
    t_twelve, t_room, t_bigger, t_bob = T(8, "twelve seconds", 1), T(8, "Room is", 3.5), T(8, "bigger tips", 4.5), T(8, "squeezes", 6)
    t_mal, t_below = T(8, "Mallory offers", 8), T(8, "below the", 10)
    s = stages(3)
    s += txt(12, 66, f"base fee {gwei(PK.BASE)}", 13, LW, "start", weight=600)
    s += txt(128, 66, "max", 12, MUT) + txt(188, 66, "tip", 12, MUT)
    s += g("pop", t_room, rect(232, 56, 116, 118, P, 12, LIME) + txt(290, 76, "next block", 13, LIME, weight=600)
           + rect(242, 86, 96, 34, G, 6, MID, dash=True) + rect(242, 128, 96, 34, G, 6, MID, dash=True))
    ys = {"Alice": 80, "Bob": 122, "Carol": 164, "Mallory": 206}
    by = dict((t["who"], t) for t in PK.POOL)
    for i, tx in enumerate(PK.POOL):
        who, y = tx["who"], ys[tx["who"]]
        row = rect(10, y, 204, 34, P, 8, MID) + txt(20, y + 22, who, 14, LW, "start", weight=600)
        row += txt(128, y + 22, gwei(tx["max_fee"]), 15, LW)
        if who != "Bob":
            row += txt(188, y + 22, gwei(tx["tip"]), 15, LW)
        s += g("up", 0.4 + i * 0.2, row)
    y = ys["Bob"] + 22
    s += during(0.9, t_bob, txt(188, y, gwei(by["Bob"]["tip"]), 15, LW))
    s += g("pop", t_bob + 0.3, rect(172, y - 17, 32, 24, CORAL, 5) + txt(188, y, gwei(PK.TIPS["Bob"]), 15, INK, weight=600))
    for slot, who in enumerate(PK.PICKED):
        sy = 86 + slot * 42
        t = t_bigger + slot * 0.7
        chip = rect(242, sy, 96, 34, LIME, 6) + txt(290, sy + 22, f"{who} +{gwei(PK.TIPS[who])}", 14, G, weight=600)
        s += g("fade", t, move(t + 0.15, -200, ys[who] - sy, chip))
    s += g("fade", t_below, rect(10, ys["Mallory"], 204, 34, CORAL, 8) + txt(20, ys["Mallory"] + 22, "Mallory", 14, INK, "start", weight=600)
           + txt(128, ys["Mallory"] + 22, gwei(by["Mallory"]["max_fee"]) + " ✗", 15, INK, weight=600) + txt(188, ys["Mallory"] + 22, gwei(by["Mallory"]["tip"]), 15, INK, weight=600))
    s += g("fade", t_bob + 0.6, txt(290, 196, "Bob waits", 13, MUT))
    s += g("fade", t_below + 0.3, txt(290, 228, f"{gwei(by['Mallory']['max_fee'])} is under {gwei(PK.BASE)}", 13, CORAL, weight=600))
    s += g("fade", t_twelve, txt(112, 260, f"one block every {FIN.SLOT_SECONDS} s", 13, MUT))
    s += cap("tip decides order, max fee decides entry", t_below + 1, 284, LIME, 14)
    return s


def base_fee():
    t_half, t_full, t_empty, t_eighth, t_rush = T(9, "half full", 1.5), T(9, "fuller block", 2.5), T(9, "emptier one", 4.5), T(9, "one eighth", 7), T(9, "a rush", 9)
    fees = BF.FEES
    xs = [34 + i * 42 for i in range(8)]
    fy = lambda f: 130 - (f / GWEI - 9) * 17
    s = txt(14, 18, "base fee, gwei", 13, MUT, "start")
    base_y, top_y = 252, 172
    s += g("fade", t_half, line(12, (base_y + top_y) / 2, 318, (base_y + top_y) / 2, LW, 1.5, True) + txt(352, (base_y + top_y) / 2 + 4, "half", 12, LW, "end"))
    s += line(12, base_y, 318, base_y, MUT, 2)
    times = [t_full, t_full + 0.5, t_full + 1.0, t_full + 2.0, t_empty, t_empty + 0.45, t_empty + 0.9]
    for i, used in enumerate(BF.BLOCKS):
        x, t = xs[i], times[i]
        h = 80 * used // BF.LIMIT
        s += rect(x - 14, top_y, 28, 80, P, 4, MID, 1.5)
        if h:
            s += g("up", t, rect(x - 14, base_y - h, 28, h, LIME if used == BF.FULL else MUT, 4))
        else:
            s += g("fade", t, txt(x, base_y - 8, "0", 13, MUT))
    s += txt(180, 272, "gas used by each block", 13, MUT)
    s += g("fade", 0.4, dot(xs[0], fy(fees[0]), 5, W) + txt(xs[0], fy(fees[0]) - 10, gwei(fees[0]), 12, LW))
    for i in range(1, 8):
        t = times[i - 1] + 0.25
        a, b = fees[i - 1], fees[i]
        col = CORAL if b > a else (LIME if b < a else MUT)
        s += drawn(f"M{xs[i - 1]} {fy(a):.1f} L{xs[i]} {fy(b):.1f}", t, col, 3)
        label = f"{b / GWEI:.2f}".rstrip("0").rstrip(".")
        s += g("fade", t + 0.3, dot(xs[i], fy(b), 5, col) + txt(xs[i], fy(b) - 10, label, 12, LW))
    s += g("fade", times[-1] + 0.6, txt(xs[7], base_y - 6, "next", 12, MUT))
    s += g("pop", t_eighth, rect(14, 134, 140, 26, P, 8, LIME) + txt(84, 152, "at most ±12.5%", 13, LIME, weight=600))
    s += cap("set by how full the last block was", t_rush, 292, LIME, 14)
    return s


def run_it():
    t_in, t_nonce, t_fee, t_move = T(10, "makes the", 1), T(10, "counts it", 3.5), T(10, "takes the fee", 5), T(10, "moves one", 6.5)
    t_rcpt, t_work, t_gas, t_logs = T(10, "writes a", 8), T(10, "whether it", 9), T(10, "gas used", 10), T(10, "any logs", 11)
    a0, a1 = EX.START["Alice"]["balance"], EX.PAID["Alice"]["balance"]
    after_fee = a0 - EX.PAID_FEE["paid"]
    b0, b1 = EX.START["Bob"]["balance"], EX.PAID["Bob"]["balance"]
    s = stages(4)

    def card(x, name):
        return rect(x, 56, 144, 92, P, 12, MID) + bold(x + 72, 78, name, 15)

    s += card(14, "Alice") + card(202, "Bob")
    s += during(0.3, t_fee, bold(86, 110, f"{ether(a0)} ETH", 18))
    s += during(t_fee + 0.3, t_move, bold(86, 110, f"{ether(after_fee)} ETH", 18, CORAL))
    s += g("fade", t_move + 0.3, bold(86, 110, f"{ether(a1)} ETH", 18))
    s += during(0.3, t_move + 0.8, bold(274, 110, f"{ether(b0)} ETH", 18))
    s += g("pop", t_move + 1.1, bold(274, 110, f"{ether(b1)} ETH", 18, LIME))
    s += during(0.3, t_nonce, txt(86, 134, "nonce 0", 13, MUT))
    s += g("pop", t_nonce + 0.3, txt(86, 134, "nonce 1", 13, LIME, weight=600))
    s += during(t_move, t_move + 1.0, move(t_move + 0.2, -188, 0, dot(274, 104, 16, LIME) + txt(274, 109, ether(EX.PAY["value"]), 14, G, weight=600)))
    fee = EX.PAID_FEE
    s += g("fade", t_fee, move(t_fee + 0.15, -80, -54, rect(100, 160, 104, 28, P, 8, CORAL) + txt(152, 179, f"fee {ether(fee['paid'])}", 13, CORAL, weight=600)))
    s += g("up", t_rcpt, rect(60, 196, 240, 96, W, 8) + txt(180, 214, "receipt", 13, MID, weight=600) + line(74, 220, 286, 220, "#dbe7e0", 1.5))
    s += g("pop", t_work, txt(76, 240, "status", 13, MID, "start") + txt(284, 240, "1, worked", 14, G, "end", weight=600))
    s += g("pop", t_gas, txt(76, 261, "gas used", 13, MID, "start") + txt(284, 261, f"{EX.PAID_RECEIPT['gas_used']:,}", 14, G, "end", weight=600))
    s += g("pop", t_logs, txt(76, 282, "logs", 13, MID, "start") + txt(284, 282, "none here", 14, G, "end", weight=600))
    return s


def failed_inside():
    t_pay, t_gone, t_rev, t_back = T(11, "pays a", 0.8), T(11, "tickets are", 2), T(11, "contract reverts", 3.5), T(11, "comes back", 5.5)
    t_fee, t_nonce, t_status, t_one = T(11, "fee is", 7), T(11, "her nonce", 8), T(11, "check the", 9.5), T(11, "One means", 11)
    s = rect(14, 40, 128, 104, P, 12, MID) + bold(78, 62, "Alice", 15)
    s += rect(218, 40, 128, 104, P, 12, MID) + bold(282, 62, "tickets", 15) + txt(282, 80, "contract", 12, MUT)
    s += during(0.3, t_pay + 0.3, bold(78, 98, f"{ether(EX.START['Alice']['balance'])} ETH", 20))
    s += during(t_pay + 0.6, t_back + 0.7, bold(78, 98, f"{ether(EX.START['Alice']['balance'] - EX.BUY['value'])} ETH", 20, MUT))
    s += g("fade", t_back + 1.0, bold(78, 98, f"{ether(EX.FAILED['Alice']['balance'])} ETH", 18))
    s += g("pop", t_gone, rect(234, 92, 96, 30, CORAL, 8) + txt(282, 112, "sold out", 14, INK, weight=600))
    coin = dot(0, 0, 17, LIME) + txt(0, 5, ether(EX.BUY["value"]), 15, G, weight=600)

    def at(x, y):
        return f'<g transform="translate({x} {y})">{coin}</g>'

    s += during(t_pay, t_rev + 0.3, move(t_pay + 0.2, -40, 0, at(196, 100)))
    s += during(t_back, t_back + 1.0, move(t_back + 0.15, 40, 0, at(164, 100)))
    s += g("pop", t_rev, g("shake", t_rev, rect(146, 36, 68, 28, CORAL, 8) + txt(180, 55, "revert", 13, INK, weight=600)))
    s += g("pop", t_back + 1.0, txt(78, 126, f"{ether(EX.BUY['value'])} ETH back ✓", 13, LIME, weight=600))
    fee = EX.FAILED_FEE["paid"]
    s += g("fade", t_fee, rect(14, 156, 160, 32, P, 8, CORAL) + txt(94, 177, f"fee {ether(fee)} paid", 13, CORAL, weight=600))
    s += g("fade", t_nonce, rect(186, 156, 160, 32, P, 8, CORAL) + txt(266, 177, "nonce 0 → 1", 13, CORAL, weight=600))
    s += g("up", t_status, rect(90, 200, 180, 58, W, 8) + txt(180, 219, "receipt", 12, MID) + txt(180, 245, "status 0", 20, "#a32d18", weight=600))
    s += g("fade", t_one, txt(180, 282, "1 = success  ·  0 = failure", 14, LIME, weight=600))
    return s


def piling_blocks():
    t_each, t_reorg, t_drop, t_pool, t_safe = T(12, "Each new", 0.8), T(12, "a reorg", 3.5), T(12, "drop her", 5), T(12, "mempool", 6.5), T(12, "safer", 8)
    s = stages(5)
    y, xs = 92, [14, 84, 154, 224]

    def block(x, y, stroke, fill=P):
        return rect(x, y, 58, 46, fill, 8, stroke)

    s += block(xs[0], y, MUT) + line(72, y + 23, 84, y + 23, MUT, 3)
    s += g("gone", t_drop, g("pop", 0.3, block(xs[1], y, LIME)))
    s += during(0.6, t_drop + 0.6, envelope(113, y + 23, 34, 23, LIME))
    for i, x in enumerate(xs[2:]):
        t = t_each + 0.2 + i * 0.7
        s += g("gone", t_drop, g("fade", t, move(t + 0.05, 30, 0, line(x - 12, y + 23, x, y + 23, MUT, 3) + block(x, y, MUT))))
    for i in range(3):
        t = t_each + i * 0.7
        lbl = txt(314, y + 20, str(i + 1), 28, LIME, weight=600)
        if i < 2:
            s += during(t, t + 0.7, lbl)
        else:
            s += during(t, t_drop + 0.6, lbl)
    s += g("fade", t_each, txt(309, y + 60, "confirmations", 12, MUT))
    s += g("pop", t_drop + 0.9, txt(314, y + 20, "0", 28, CORAL, weight=600))
    # the competing branch grows from the parent block and ends up longer
    s += g("fade", t_reorg, f'<path d="M58 {y + 46} L84 180" fill="none" stroke="{CORAL}" stroke-width="3"/>')
    for i, x in enumerate([84, 154, 224, 294]):
        t = t_reorg + 0.1 + i * 0.3
        s += g("pop", t, (line(x - 12, 180, x, 180, CORAL, 3) if i else "") + block(x, 157, CORAL))
    s += g("fade", t_drop, rect(xs[1], y, 198, 46, "none", 8, CORAL, 2, True) + txt(183, y - 7, "dropped", 13, CORAL, weight=600))
    s += rect(14, 224, 190, 48, P, 12, MID) + txt(60, 253, "mempool", 14, MUT)
    s += g("fade", t_pool, move(t_pool + 0.1, -49, -133, envelope(162, 248, 44, 28, LIME)))
    s += g("fade", t_safe, txt(282, 244, "deeper is safer,", 13, LIME, weight=600) + txt(282, 262, "not final", 13, LIME, weight=600))
    return s


def finalized_vote():
    t_vote, t_epoch, t_two, t_just = T(13, "validators vote", 2.5), T(13, "Each epoch", 0.5), T(13, "two thirds", 4), T(13, "is justified", 6)
    t_next, t_final, t_min, t_burn = T(13, "next checkpoint", 7.5), T(13, "is finalized", 9), T(13, "fifteen minutes", 11), T(13, "would burn", 12.5)
    s = stages(6)
    xs = [30, 182]
    for i, x in enumerate(xs):
        s += rect(x, 70, 40, 40, P, 8, LW) + txt(x + 20, 95, f"C{i + 1}", 15, LW, weight=600)
        s += txt(x + 92, 62, f"epoch: {FIN.SLOTS} slots", 12, MUT)
        for k in range(8):
            s += rect(x + 46 + k * 12, 84, 9, 13, MID, 2)
    s += g("pop", t_epoch, dot(50, 90, 27, "none", LIME, 3))
    n = len(FIN.STAKE)
    yes = len(FIN.VOTERS)
    for i in range(n):
        x = 40 + i * 35
        s += dot(x, 140, 13, P, MUT) + txt(x, 144, f"V{i + 1}", 12, MUT)
        if i < yes:
            s += g("pop", t_vote + i * 0.18, dot(x, 140, 13, LIME) + txt(x, 144, f"V{i + 1}", 12, G, weight=600))
    s += rect(22, 162, 316, 16, P, 8, MID)
    s += g("grow", t_two - 0.3, rect(22, 162, 316 * yes / n, 16, LIME, 8))
    mx = 22 + 316 * 2 / 3
    s += line(mx, 156, mx, 184, W, 2, True) + txt(mx, 198, "two thirds of stake", 12, LW)

    def stamp(x, text, fill, ink):
        return rect(x - 46, 204, 92, 26, fill, 8) + txt(x, 222, text, 13, ink, weight=600)

    s += during(t_just, t_final + 0.2, g("drop", t_just, stamp(60, "justified", LW, G)))
    s += g("pop", t_next, dot(202, 90, 27, "none", LIME, 3))
    s += g("drop", t_next + 0.5, g("fade", t_next + 0.5, stamp(212, "justified", LW, G)))
    s += g("pop", t_final + 0.45, stamp(60, "finalized ✓", LIME, G))
    s += g("fade", t_min, txt(96, 264, "about 15 minutes", 15, LIME, weight=600))
    s += g("pop", t_burn, rect(196, 244, 150, 42, P, 8, CORAL) + txt(271, 261, "undo: burn at least", 12, CORAL) + txt(271, 278, "⅓ of staked ETH", 13, CORAL, weight=600))
    return s


def whole_trip():
    words = [("Signed", "signed in wallet"), ("Sent to", "sent to a node"), ("Waiting in", "waiting in mempool"),
             ("Picked for", "picked for a block"), ("Run with", "run, receipt written"), ("Confirmed", "blocks on top"),
             ("Finalized by", "finalized")]
    ts = [T(14, w, 1 + i) for i, (w, _) in enumerate(words)]
    t_latest, t_fin = T(14, "latest block", 10), T(14, "finalized one", 11)
    ys = [24 + i * 39 for i in range(7)]
    s = line(36, ys[0], 36, ys[-1], MID, 4)
    for i, ((_, label), y, t) in enumerate(zip(words, ys, ts)):
        s += dot(36, y, 7, MID)
        if i:
            s += g("fade", t, line(36, ys[i - 1], 36, y, LIME, 4))
        s += g("pop", t, dot(36, y, 8, LIME))
        s += rect(62, y - 15, 172, 30, P, 8, MID)
        s += g("fade", t, rect(62, y - 15, 172, 30, P, 8, LIME) + txt(74, y + 5, label, 14, LW, "start", weight=600))
    # one nested move per row: until its time, each holds the envelope one row higher
    env = envelope(36, ys[-1], 30, 21)
    for i in range(6, 0, -1):
        env = move(ts[i], 0, ys[i - 1] - ys[i], env)
    s += g("fade", ts[0], env)

    def tag(y, a, b, col):
        return (f'<path d="M248 {y} l12 -8 v16 z" fill="{col}"/>' + rect(260, y - 24, 88, 48, P, 8, col)
                + txt(304, y - 5, a, 14, col, weight=600) + txt(304, y + 14, b, 12, MUT))

    s += g("fade", t_latest, tag(ys[4], "latest", "can change", CORAL))
    s += g("fade", t_fin, tag(ys[6], "finalized", "waits longer", LIME))
    return s


def stuck_below():
    t_set, t_rush, t_past, t_cannot, t_next = T(15, "set her", 0.6), T(15, "rush of", 2.5), T(15, "past it", 4.5), T(15, "cannot be", 5.5), T(15, "next ones", 7.5)
    xs = [46, 116, 186, 256]
    fy = lambda f: 156 - (f / GWEI - 10) * 27
    s = txt(14, 20, "base fee, gwei", 13, MUT, "start")
    cy = fy(ST.OLD["max_fee"])
    s += g("fade", t_set, line(20, cy, 296, cy, LW, 2.5, True) + txt(348, cy - 4, "Alice's", 12, LW, "end") + txt(348, cy + 13, f"max {gwei(ST.OLD['max_fee'])}", 13, LW, "end", weight=600))
    s += g("fade", 0.4, dot(xs[0], fy(ST.BASES[0]), 6, W) + txt(xs[0], fy(ST.BASES[0]) + 22, gwei(ST.BASES[0]), 13, LW))
    for i in range(1, 4):
        t = t_rush + (i - 1) * 0.65
        a, b = ST.BASES[i - 1], ST.BASES[i]
        s += drawn(f"M{xs[i - 1]} {fy(a):.1f} L{xs[i]} {fy(b):.1f}", t, CORAL, 3.5)
        s += g("fade", t + 0.35, dot(xs[i], fy(b), 6, CORAL) + txt(xs[i] + 4, fy(b) - 12, f"{b / GWEI:.2f}".rstrip("0").rstrip("."), 13, LW))
    s += g("fade", t_rush, txt(186, 178, "full blocks", 12, MUT))
    s += g("fade", t_set + 0.3, envelope(70, 222, 56, 38, W) + txt(70, 236, "nonce 0", 12, G, weight=600))
    s += g("fade", t_past, txt(20, 66, "above her ceiling", 14, CORAL, "start", weight=600))
    s += g("fade", t_cannot, g("shake", t_cannot, envelope(70, 222, 56, 38, CORAL, INK) + txt(70, 236, "nonce 0", 12, INK, weight=600))
           + txt(70, 262, "stuck", 14, CORAL, weight=600))
    for i, x in enumerate((162, 240)):
        t = t_next + i * 0.4
        s += g("fade", t, move(t + 0.1, 40, 0, envelope(x, 222, 56, 38, MUT) + txt(x, 236, f"nonce {i + 1}", 12, G, weight=600)))
    s += g("fade", t_next + 0.9, txt(201, 262, "waiting behind it", 13, MUT) + arrow(132, 222, 104, 222, t_next + 0.9, MUT))
    s += cap("nonces run in order", t_next + 1.5, 290)
    return s


def replace_same_nonce():
    t_new, t_same, t_only, t_geth, t_ten = T(16, "Sign a", 0.5), T(16, "same nonce", 1.5), T(16, "Only one", 3.5), T(16, "Geth", 5.5), T(16, "ten percent", 7)
    t_cancel, t_old = T(16, "To cancel", 8.5), T(16, "old one", 10)

    def env(x, fill, ink, who, tx):
        return (rect(x, 36, 150, 96, fill, 10)
                + f'<path d="M{x + 6} 42 L{x + 75} 66 L{x + 144} 42" fill="none" stroke="{ink}" stroke-width="2"/>'
                + txt(x + 75, 86, f"{who}: nonce {tx['nonce']}", 14, ink, weight=600)
                + txt(x + 75, 104, f"max fee {gwei(tx['max_fee'])}", 13, ink)
                + txt(x + 75, 121, f"tip {gwei(tx['tip'])}", 13, ink))

    old = env(14, W, G, "old", ST.OLD)
    s = g("fade", 0.2, old)
    s += g("fade", t_new, move(t_new + 0.15, 0, 44, env(196, LIME, G, "new", ST.NEW)))
    s += g("pop", t_same, rect(108, 140, 144, 24, P, 8, LW) + txt(180, 157, f"same nonce: {ST.NEW['nonce']}", 13, LW, weight=600))
    s += g("pop", t_only, txt(180, 90, "or", 17, LIME, weight=600))
    s += g("fade", t_only + 0.3, txt(62, 157, "either one,", 13, LIME, weight=600) + txt(298, 157, "never both", 13, LIME, weight=600))
    m = ST.MINIMUM
    s += g("up", t_geth, rect(14, 172, 332, 52, P, 10, MID) + txt(180, 192, "geth's default to accept a replacement", 13, MUT))
    s += g("pop", t_ten, txt(180, 214, f"max ≥ {gwei(m['max_fee'])} and tip ≥ {gwei(m['tip'])}  (+{PRICE_BUMP}%)", 14, LIME, weight=600))
    s += g("up", t_cancel, rect(14, 232, 332, 32, P, 8, LW) + txt(180, 253, "cancel: same nonce, send 0 to yourself", 13, LW, weight=600))
    s += g("fade", t_old, txt(180, 284, "the old one may still land first", 14, CORAL, weight=600))
    return s


FIGS = dict(Cover=cover, SentNotPaid=sent_not_paid, SignedForm=signed_form, NodeSpreads=node_spreads,
            WaitingRoom=waiting_room, TwoPrices=two_prices, PickedByTip=picked_by_tip, BaseFee=base_fee, RunIt=run_it,
            FailedInside=failed_inside, PilingBlocks=piling_blocks, FinalizedVote=finalized_vote,
            WholeTrip=whole_trip, StuckBelow=stuck_below, ReplaceSameNonce=replace_same_nonce)

os.makedirs(OUT, exist_ok=True)
for name, fn in FIGS.items():
    body = fn()
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body + "\n")
print(len(FIGS), "figures", "with narration timings" if CARDS else "with placeholder timings")
