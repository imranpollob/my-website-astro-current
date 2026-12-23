"""Generate the sd-token-issuer short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s -B scripts/lang/sd-token-issuer/figures.py src/components/shorts/figures/sd-token-issuer
Numbers come from sims/ (checked by scripts/lang/check.py). Animation timings come from the narration's
word timings in public/shorts/sd-token-issuer/audio/manifest.json; without it, placeholders are used.
"""
import contextlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-token-issuer"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
WHITE = "#fff"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402
from _model import walk  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    import books  # noqa: E402
    import chains  # noqa: E402
    import rush  # noqa: E402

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
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def fly(t_in, dx, dy, inner, t_out=None):
    """Appears at t_in at offset (dx, dy) from its place and slides home; optionally leaves at t_out."""
    body = g("fade", t_in, move(t_in + 0.45, dx, dy, inner))
    return g("out", t_out, body) if t_out else body


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, head=False):
    c = ' class="h"' if head else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def bill(cx, cy, label, w=62, h=28):
    """Dollars: a lime banknote."""
    return (rect(cx - w / 2, cy - h / 2, w, h, LIME, 5) + rect(cx - w / 2 + 3, cy - h / 2 + 3, w - 6, h - 6, "none", 3, G, 1.2)
            + txt(cx, cy + 5, label, 13, G, weight=600))


def token(cx, cy, label, r=18, fill=LW, ink=G, fs=13):
    """A token: a round coin."""
    return circle(cx, cy, r, fill) + circle(cx, cy, r - 3.5, "none", ink, 1.2) + txt(cx, cy + fs * 0.36, label, fs, ink, weight=600)


def box(x, y, w, h, title, sub=None, stroke=LW, fill=P, fs=14, ink=LW):
    out = rect(x, y, w, h, fill, 10, stroke)
    if sub:
        out += txt(x + w / 2, y + h / 2 - 3, title, fs, ink, weight=600) + txt(x + w / 2, y + h / 2 + 15, sub, 12, MUT)
    else:
        out += txt(x + w / 2, y + h / 2 + fs * 0.36, title, fs, ink, weight=600)
    return out


def bank_icon(x, y, w, h):
    """A bank: a roof over a panel."""
    return (f'<path d="M{x - 4:g} {y + 20:g} L{x + w / 2:g} {y:g} L{x + w + 4:g} {y + 20:g} z" fill="{LW}"/>'
            + rect(x, y + 22, w, h - 22, P, 6, LW))


def envelope(cx, cy, color=LW):
    return rect(cx - 17, cy - 11, 34, 22, color, 3) + line(f"M{cx - 16:g} {cy - 9:g} L{cx:g} {cy + 3:g} L{cx + 16:g} {cy - 9:g}", G, 1.8)


def key(cx, cy, color=LIME):
    return circle(cx - 9, cy, 7, "none", color, 3) + line(f"M{cx - 2:g} {cy:g} H{cx + 15:g} M{cx + 9:g} {cy:g} V{cy + 6:g} M{cx + 15:g} {cy:g} V{cy + 6:g}", color, 3)


def lock(cx, cy, color=CORAL):
    return rect(cx - 10, cy - 2, 20, 16, color, 3) + line(f"M{cx - 6:g} {cy - 2:g} V{cy - 8:g} A6 6 0 0 1 {cx + 6:g} {cy - 8:g} V{cy - 2:g}", color, 3)


def money(n):
    return "$" + format(int(n), ",")


def join(*parts):
    return "\n".join(parts)


figs = {}

PAID = books.ORDER[0][0]                 # the toy's one wire of $100

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, bank_icon(18, 62, 104, 150) + txt(70, 108, "in a bank", 13, MUT) + bill(70, 146, f"${PAID}", 76, 36)
      + txt(70, 194, "dollars", 14, LW, weight=600)),
    g("up", 0.4, rect(238, 62, 108, 150, P, 12, LIME) + txt(292, 108, "on a chain", 13, MUT)
      + token(292, 146, str(PAID), 27, fs=15) + txt(292, 194, "tokens", 14, LW, weight=600)),
    drawn("M132 112 H228 m-9 -8 l9 8 l-9 8", 0.9, LIME, 3),
    g("fade", 1.1, txt(180, 98, "mint", 14, LIME, weight=600)),
    drawn("M228 176 H132 m9 -8 l-9 8 l9 8", 1.4, LW, 3),
    g("fade", 1.6, txt(180, 200, "redeem", 14, LW, weight=600)),
    g("pop", 1.9, rect(144, 128, 72, 32, G, 16, LIME) + txt(180, 149, "1 = 1", 14, LIME, weight=600)),
    cap("Keeping the two in step.", 2.2, y=262, fs=16),
)

# ---------- 2 two worlds ----------
t_shop, t_send, t_offer, t_bank, t_chain, t_why, t_keep = (
    T(2, "Alice's shop", 0.3), T(2, "send dollars", 2.0), T(2, "An issuer offers", 4.2), T(2, "dollar stays", 6.0),
    T(2, "token lives", 7.6), T(2, "swapping back", 10.0), T(2, "keep both", 12.0))
figs["TwoWorlds"] = join(
    g("fade", 0.1, line("M180 26 V250", MID, 2.5, True) + txt(92, 22, "off the chain", 13, MUT, weight=600)
      + txt(268, 22, "on the chain", 13, MUT, weight=600)),
    g("up", t_shop, box(20, 40, 112, 46, "Alice's shop")),
    g("up", t_send, box(228, 40, 116, 46, "supplier", "abroad")),
    drawn("M134 63 H224 m-8 -7 l8 7 l-8 7", t_send + 0.2, LIME, 3),
    g("pop", t_offer, rect(106, 104, 148, 34, G, 17, LIME) + txt(180, 126, "1 token = $1", 15, LIME, weight=600)),
    g("up", t_bank, bank_icon(30, 154, 106, 94) + txt(83, 195, "bank", 13, MUT) + bill(83, 222, "$1", 56)),
    g("up", t_chain, rect(228, 154, 106, 94, P, 10, LW) + txt(281, 180, "chain", 13, MUT) + token(281, 212, "1", 20, fs=15)),
    g("fade", t_why, txt(180, 186, "swap", 13, LW) + txt(180, 236, "back", 13, LW)),
    g("fade", t_why, line("M146 210 H214 m-7 -6 l7 6 l-7 6 M153 204 l-7 6 l7 6", LW, 2.5)),
    cap("Keep both sides in step.", t_keep),
)

# ---------- 3 four rules ----------
cues = [T(3, "Never mint", 1.2), T(3, "Never pay out", 3.6), T(3, "Only checked", 6.0), T(3, "on any day", 8.4)]
rules = ["No money, no mint", "No payout while a token lives", "Only checked customers", "Reserve covers every token"]
rows = []
for i, (d, s) in enumerate(zip(cues, rules)):
    y = 14 + i * 52
    rows.append(g("up", d, rect(16, y, 328, 44, P, 10, MID) + circle(40, y + 22, 13, LIME) + txt(40, y + 27, i + 1, 13, G, weight=600)
                  + txt(64, y + 28, s, 15, LW, "start", weight=600)))
t_res = T(3, "The reserve is", 10.8)
figs["MoneyRules"] = join(
    *rows,
    g("fade", t_res, txt(20, 243, "reserve", 13, MUT, "start") + txt(20, 271, "tokens", 13, MUT, "start")),
    g("grow", t_res + 0.2, rect(88, 230, 252, 18, LIME, 4)),
    g("grow", t_res + 0.7, rect(88, 258, 244, 18, LW, 4)),
    g("fade", t_res + 1.3, txt(214, 243, "money held for holders", 12, G, weight=600)),
)

# ---------- 4 estimates ----------
t_out, t_mint, t_avg, t_req, t_each = (T(4, "Ten billion", 2.0), T(4, "Five hundred mints", 4.0), T(4, "averaging", 6.6),
                                       T(4, "That is one", 9.0), T(4, "a hundred million", 12.0))
figs["IssuerSizes"] = join(
    g("fade", 0.1, txt(180, 20, "made-up numbers", 13, MUT)),
    g("up", t_out, rect(16, 30, 328, 46, P, 10, LIME) + txt(180, 60, f"{books.SUPPLY // 10**9} billion tokens out", 19, LW, weight=600)),
    g("up", t_mint, box(16, 86, 158, 50, f"{books.MINTS_A_DAY} mints", "a day")),
    g("up", t_mint + 0.9, box(186, 86, 158, 50, f"{books.REDEMPTIONS_A_DAY} redemptions", "a day")),
    g("pop", t_avg, txt(180, 158, f"{money(books.AVERAGE)} on average", 15, LIME, weight=600)),
    g("up", t_req, rect(16, 170, 328, 34, P, 17, MID) + circle(38, 187, 10, "none", LW, 2) + line("M38 181 V187 H43", LW, 2)
      + txt(188, 192, f"1 request every {round(books.gap)} seconds", 14, LW, weight=600)),
    g("fade", t_each, txt(20, 229, "in", 13, MUT, "start") + txt(20, 259, "out", 13, MUT, "start")),
    g("grow", t_each + 0.1, rect(52, 214, 288, 22, LIME, 5)),
    g("grow", t_each + 0.5, rect(52, 244, 288, 22, LW, 5)),
    g("fade", t_each + 1.2, txt(196, 230, f"${books.flow // 10**6} million a day", 13, G, weight=600)
      + txt(196, 260, f"${books.flow // 10**6} million a day", 13, G, weight=600)),
)


# ---------- the board: one system, grown card by card ----------
# Alice top left, the bank bottom left, the issuer's parts in the middle, the chain on the right.
def part(x, y, w, h, new=False, d=0.2):
    r = rect(x, y, w, h, P, 10, LIME if new else LW, 3 if new else 2)
    return g("up", d, r) if new else r


def board(checks=False, middle="service", signer=False, new=None):
    out = [line("M52 74 V180", MID, 2.5), line("M94 222 L122 170", MID, 2.5), line("M236 140 H258", MID, 2.5),
           box(8, 20, 88, 52, "Alice"), bank_icon(12, 184, 80, 80), txt(52, 228, "bank", 13, MUT),
           rect(260, 20, 92, 244, P, 10, MID), txt(306, 40, "chain", 13, MUT, weight=600)]
    if checks:
        out += [line("M96 46 H122", MID, 2.5), line("M180 82 V96", MID, 2.5), part(124, 20, 112, 60, new == "checks")]
        if new != "checks":
            out.append(txt(180, 47, "checks", 14, LW, weight=600) + txt(180, 66, "✓ passed", 12, LIME))
    out.append(part(124, 98, 112, 84, new == "middle"))
    out.append(txt(180, 118, "mint service" if middle == "service" else "ledger", 14, LW, weight=600))
    if middle == "service":
        out.append(key(180, 143) + txt(180, 170, "one key", 12, MUT))
    if signer:
        out += [line("M180 184 V198", MID, 2.5), part(124, 200, 112, 64, new == "signer")]
    return join(*out)


def reserve(points):
    """The bank's balance: [(time, text)], each value replaced by the next."""
    return series(52, 252, points, LIME, 15)


def supply(points):
    """Tokens on chain, at the foot of the chain column: [(time, text)]."""
    return txt(306, 232, "tokens", 12, MUT) + series(306, 253, points, LW, 16)


def series(x, y, points, color=LW, fs=21):
    """points: [(time, value)]; each value stays until the next one, which arrives 0.3 s after it leaves."""
    out = []
    for i, (t, v) in enumerate(points):
        body = txt(x, y, f"{v:,}" if isinstance(v, int) else v, fs, color, weight=600)
        start = t + 0.3 if i else t
        if i + 1 < len(points):
            out.append(during(start, points[i + 1][0], body))
        else:
            out.append(g("fade", start, body))
    return "\n".join(out)


# ---------- 5 first design ----------
t_wire, t_said, t_mints, t_back, t_pay, t_plenty = (
    T(5, "Alice wires", 1.0), T(5, "Her bank says", 2.8), T(5, "service mints", 5.0), T(5, "sends tokens back", 8.0),
    T(5, "wires dollars", 10.0), T(5, "one small service", 12.0))
figs["FirstDesign"] = join(
    board(),
    fly(t_wire, 0, -100, bill(52, 172, f"${PAID}", 54, 22), t_pay),
    fly(t_said, -66, 40, envelope(108, 190), t_mints + 0.6),
    during(t_said + 0.4, t_back, txt(176, 214, "“wire sent”", 13, LW, weight=600)),
    fly(t_mints, -126, 44, token(306, 96, str(PAID), 22), t_back),
    g("fade", t_back, line("M258 164 H238 m8 -6 l-8 6 l8 6", LW, 3)),
    fly(t_back, 80, -44, token(226, 196, str(PAID), 17), t_pay + 0.6),
    fly(t_pay, 0, 148, bill(52, 104, f"${PAID}", 54, 22)),
    cap("Simple. Is it safe?", t_plenty),
)

# ---------- 6 sent is not arrived ----------
t_fail, t_twice, t_every, t_toy, t_two, t_half = (
    T(6, "can still fail", 1.0), T(6, "arrive twice", 3.0), T(6, "mints on every", 5.0), T(6, "one wire of", 7.0),
    T(6, "two hundred tokens", 9.0), T(6, "Half of them", 11.0))
MINTED, HELD = books.twice
figs["SentTwice"] = join(
    board(),
    during(0.2, t_twice - 0.2, txt(178, 40, "a sent wire can", 14, CORAL, weight=600) + txt(178, 60, "still fail", 14, CORAL, weight=600)),
    g("fade", t_twice + 0.1, txt(178, 40, "one message,", 14, CORAL, weight=600) + txt(178, 60, "delivered twice", 14, CORAL, weight=600)),
    fly(t_every - 0.6, -56, 30, envelope(108, 190), t_two - 0.6),
    fly(t_two - 0.5, -56, 30, envelope(108, 190)),
    fly(t_every + 0.2, -126, 50, token(306, 90, str(HELD), 22)),
    fly(t_two + 0.1, -126, -4, token(306, 144, str(MINTED - HELD), 22, CORAL, INK)),
    g("fade", t_toy, txt(52, 252, f"${HELD}", 15, LIME, weight=600)),
    supply([(t_every + 0.8, HELD), (t_two + 0.6, MINTED)]),
    g("pop", t_half, rect(124, 204, 126, 40, CORAL, 10) + txt(187, 229, f"${MINTED - HELD} missing", 15, INK, weight=600)),
    cap("Half the tokens are unbacked.", t_half + 0.6, color=CORAL),
)

# ---------- 8 check first ----------
t_who, t_sanc, t_list, t_only, t_circle, t_delay = (
    T(8, "who Alice is", 0.8), T(8, "sanctions lists", 2.2), T(8, "allowed list", 5.0), T(8, "only there", 6.6),
    T(8, "administrator approves", 9.0), T(8, "twenty four hours", 12.0))
figs["CheckFirst"] = join(
    board(checks=True, new="checks"),
    g("fade", t_who, txt(180, 44, "identity ✓", 14, LIME, weight=600)),
    g("fade", t_sanc, txt(180, 67, "sanctions ✓", 14, LIME, weight=600)),
    g("up", t_list, rect(266, 52, 80, 68, MID, 8, LIME) + txt(306, 72, "Alice", 14, LW, weight=600)),
    during(t_list + 0.4, t_circle, txt(306, 100, "listed", 13, LIME)),
    during(t_circle + 0.3, t_delay + 0.2, txt(306, 92, "admin", 12, LIME) + txt(306, 108, "approved", 12, LIME)),
    g("fade", t_delay + 0.5, txt(306, 92, f"wait {_facts.ADDRESS_DELAY_HOURS} h,", 12, LIME) + txt(306, 108, "then live", 12, LIME)),
    fly(t_only, -126, -46, token(306, 140, str(PAID), 16)),
    g("up", t_only + 0.9, rect(266, 170, 80, 50, P, 8, CORAL, 2, True) + txt(306, 190, "thief’s", 12, MUT) + txt(306, 207, "wallet", 12, MUT)),
    g("pop", t_only + 1.5, cross(344, 172, 7)),
    cap("Tokens go only to listed wallets.", t_only + 1.8),
)

# ---------- 9 one wire, one entry ----------
t_entry, t_ref, t_pend, t_land, t_mint, t_again, t_one = (
    T(9, "Each wire gets", 2.4), T(9, "bank's reference", 4.0), T(9, "starts as pending", 6.0), T(9, "money lands", 8.6),
    T(9, "mints once", 9.6), T(9, "A repeated message", 11.0), T(9, "exactly one hundred", 15.0))
figs["OneWireEntry"] = join(
    board(checks=True, middle="ledger", new="middle"),
    g("up", t_entry, rect(132, 128, 96, 46, MID, 8) + txt(180, 146, f"${PAID}", 13, LW, weight=600)),
    g("pop", t_ref, txt(146, 146, "W1", 13, LIME, weight=600)),
    during(t_pend, t_land, txt(180, 166, "pending", 14, MUT, weight=600)),
    during(t_land + 0.3, t_mint + 0.3, txt(180, 166, "confirmed", 14, LIME, weight=600)),
    g("fade", t_mint + 0.6, txt(180, 166, "minted ✓", 14, LIME, weight=600)),
    fly(t_entry - 0.4, -56, 30, envelope(108, 190), t_entry + 0.8),
    reserve([(t_land, f"${PAID}")]),
    fly(t_mint + 0.3, -126, 40, token(306, 100, str(PAID), 22)),
    supply([(t_mint + 0.9, PAID)]),
    fly(t_again, -56, 30, envelope(108, 190, CORAL), t_again + 2.2),
    g("fade", t_again + 0.5, txt(178, 208, "W1 again", 13, LW, weight=600)),
    g("pop", t_again + 1.6, rect(118, 220, 122, 34, P, 8, CORAL) + txt(179, 242, "already used", 14, CORAL, weight=600)),
    cap(f"One wire of ${PAID} gives {PAID} tokens.", t_one),
)

# ---------- 10 the mint key has a budget ----------
START, LEFT = books.ALLOWANCE_START // 10**6, books.ALLOWANCE_LEFT // 10**6
t_signer, t_allow, t_lower, t_thief, t_five, t_roles = (
    T(10, "signing service", 1.2), T(10, "each minter an allowance", 3.6), T(10, "every mint lowers", 5.6), T(10, "a thief with", 8.4),
    T(10, "five million at most", 11.0), T(10, "Pausing and blocking", 13.0))
figs["MintBudget"] = join(
    board(checks=True, middle="ledger", signer=True, new="signer"),
    txt(180, 154, "W1 minted ✓", 13, LIME),
    during(0.3, t_thief, txt(200, 220, "signer", 13, LW, weight=600)),
    g("fade", t_thief + 0.3, txt(200, 220, "stolen!", 13, CORAL, weight=600)),
    g("pop", t_signer, key(152, 215)),
    g("fade", t_allow, rect(132, 230, 96, 26, MID, 6)),
    during(t_allow + 0.2, t_lower + 0.4, rect(132, 230, 96, 26, LIME, 6) + txt(180, 248, f"{START}M left", 13, G, weight=600)),
    during(t_lower + 0.7, t_five, rect(132, 230, 96 * LEFT / START, 26, LIME, 6) + txt(192, 248, f"{LEFT}M left", 13, LW, weight=600)),
    g("fade", t_five + 0.3, txt(180, 248, "0: stopped", 13, CORAL, weight=600)),
    *[fly(t_thief + 0.6 + i * 0.35, -126, 168 - i * 38, token(306, 68 + i * 38, "1M", 15, CORAL, INK, 12)) for i in range(LEFT)],
    g("fade", t_five + 0.6, txt(306, 258, f"= {LEFT}M", 13, CORAL, weight=600)),
    during(t_five + 0.9, t_roles, txt(180, 286, "A stolen key has a ceiling.", 15, LIME, weight=600)),
    g("fade", t_roles + 0.3, txt(180, 286, "mint, pause, block: separate roles", 15, LIME, weight=600)),
)

# ---------- 11 burn, then pay ----------
t_send, t_final, t_burn, t_wire, t_in, t_out, t_never = (
    T(11, "sends tokens back", 0.8), T(11, "is final", 3.0), T(11, "issuer burns", 4.4), T(11, "wire the dollars", 8.0),
    T(11, "Money in before", 10.0), T(11, "Burn before money", 11.4), T(11, "never outnumber", 13.4))
(S0, R0), _, (S1, R1), (S2, R2) = books.ORDER
BACK = S0 - S1
figs["BurnThenPay"] = join(
    board(checks=True, middle="ledger", signer=True),
    txt(180, 220, "signer", 13, LW, weight=600) + key(180, 240),
    g("fade", t_send, line("M258 140 H238 m8 -6 l-8 6 l8 6", LIME, 3)),
    fly(t_send + 0.1, 100, -8, token(208, 150, str(BACK), 18), t_burn + 0.6),
    g("fade", t_final, txt(154, 146, "final ✓", 13, LIME, weight=600)),
    g("pop", t_burn, cross(208, 150, 18, CORAL, 4)),
    g("fade", t_burn + 0.4, txt(154, 168, "burned", 14, CORAL, weight=600)),
    supply([(0.3, S0), (t_burn + 0.4, S1)]),
    reserve([(0.3, f"${R0}"), (t_wire + 0.8, f"${R2}")]),
    fly(t_wire, 0, 148, bill(52, 104, f"${BACK}", 54, 22)),
    during(t_in, t_out, txt(180, 286, "money in, then mint", 15, LW, weight=600)),
    during(t_out + 0.3, t_never, txt(180, 286, "burn, then money out", 15, LW, weight=600)),
    g("fade", t_never + 0.3, txt(180, 286, "Tokens never above the reserve.", 15, LIME, weight=600)),
)

# ---------- 12 a rush waits in line ----------
DAYS = rush.days
t_part, t_arrive, t_day, t_queue, t_four, t_wait, t_ondo = (
    T(12, "Only part", 0.3), T(12, "one billion dollars", 3.4), T(12, "pay three hundred", 6.0), T(12, "A queue pays", 8.4),
    T(12, "day four", 10.2), T(12, "Customers wait", 11.4), T(12, "Ondo limits", 12.6))
H = 122                                  # pixel height of 1,000 million
total = rush.RUSH
cols = [(20 + i * 66, total - sum(p for p, _ in DAYS[:i]), DAYS[i - 1][0] if i else 0) for i in range(len(DAYS) + 1)]
bars = []
for i, (x, left, paid) in enumerate(cols):
    d = t_arrive if i == 0 else t_queue + (i - 1) * max((t_four - t_queue) / 3, 0.5)
    h = H * left / total
    body = (rect(x, 216 - h, 56, h, CORAL if i == 0 else LW, 5) if left else line(f"M{x} 214 H{x + 56}", LIME, 4))
    label = f"{left:,}M" if left else "0 ✓"
    body += txt(x + 28, 208 - h, label, 13, CORAL if i == 0 else (LIME if not left else LW), weight=600)
    body += txt(x + 28, 233, "asked" if i == 0 else f"day {i}", 12, MUT)
    bars.append(g("up", d, body))
figs["RushQueue"] = join(
    g("fade", t_part, txt(16, 22, "the reserve", 13, MUT, "start") + rect(16, 30, 84, 26, LIME, 5) + txt(58, 48, "cash", 13, G, weight=600)
      + rect(104, 30, 240, 26, P, 5, LW) + txt(224, 48, "government debt and more", 12, LW)),
    *bars,
    g("fade", t_day, txt(180, 72, f"can pay {rush.CAN_PAY}M a day", 14, LIME, weight=600)),
    g("fade", t_wait, txt(180, 258, "waiting tokens stay backed", 13, LW, weight=600)),
    g("up", t_ondo, rect(16, 266, 328, 28, P, 8, MID) + txt(180, 285, "Ondo: instant redemptions have daily limits", 12, LW)),
)

# ---------- 13 one supply across chains ----------
t_want, t_wrap, t_burn, t_mint, t_proof, t_once, t_total = (
    T(13, "another chain", 0.8), T(13, "wrapped copies", 3.4), T(13, "burn on the first", 5.4), T(13, "mint on the second", 6.8),
    T(13, "signs a proof", 9.4), T(13, "Each proof works", 12.6), T(13, "total never grows", 14.2))
t_fin = T(13, "burn is final", 11.0)
XS = (8, 126, 244)
cols = []
for i, x in enumerate(XS):
    cols.append(g("up", 0.2 + i * 0.1, rect(x, 34, 108, 126, P, 10, LW if i < 2 else MID) + txt(x + 54, 56, f"chain {i + 1}", 13, MUT, weight=600)))
figs["OneSupply"] = join(
    *cols,
    during(0.4, t_burn + 0.3, token(62, 104, str(chains.BEFORE[0]), 26)),
    g("fade", t_burn + 0.6, token(62, 104, str(chains.AFTER[0]), 26)),
    during(0.4, t_fin + 0.6, token(180, 104, str(chains.BEFORE[1]), 26)),
    g("fade", t_fin + 0.9, token(180, 104, str(chains.AFTER[1]), 26)),
    g("fade", 0.5, token(298, 104, str(chains.AFTER[2]), 26, MUT)),
    g("fade", t_wrap, txt(180, 22, "one token, no wrapped copy", 13, MUT)),
    g("pop", t_burn, cross(40, 144, 8) + txt(78, 149, f"−{chains.MOVED}", 14, CORAL, weight=600)),
    fly(t_proof, -110, 0, rect(166, 134, 30, 20, LIME, 4) + tick(181, 144, G, 3), t_fin + 0.6),
    g("fade", t_proof, txt(122, 178, "signed proof", 13, LIME, weight=600)),
    g("fade", t_fin, txt(230, 178, "after final", 13, LIME)),
    g("pop", t_fin + 0.9, txt(180, 149, f"+{chains.MOVED}", 14, LIME, weight=600)),
    g("pop", t_once, rect(92, 190, 176, 32, P, 8, CORAL) + txt(180, 211, "same proof again ✗", 14, CORAL, weight=600)),
    g("up", 0.5, rect(24, 230, 312, 36, P, 10, MID) + txt(40, 253, "all chains + in flight", 13, MUT, "start")),
    g("fade", 0.5, txt(322, 255, f"{sum(chains.BEFORE):,}", 20, LW, "end", 600)),
    cap("One supply, wherever it sits.", t_total),
)

# ---------- 14 freeze ----------
t_list, t_role, t_block, t_send, t_mintto, t_legal, t_trust = (
    T(14, "sanctions list", 0.6), T(14, "blacklister role", 4.0), T(14, "blocked address cannot", 6.0), T(14, "send or receive", 7.2),
    T(14, "nothing can be minted", 8.6), T(14, "legal duties", 11.0), T(14, "every holder", 13.0))
figs["FrozenAddress"] = join(
    g("up", t_list, rect(8, 14, 164, 54, P, 10, LW) + txt(90, 36, "sanctions list", 13, MUT, weight=600) + txt(90, 57, "crypto address", 13, LW)),
    g("up", t_role, box(188, 14, 164, 54, "blacklister", "a role in the token", CORAL)),
    drawn("M270 72 V112 m-7 -9 l7 9 l7 -9", t_role + 0.5, CORAL, 3),
    g("up", 0.3, box(124, 130, 112, 58, "0xMa…11", "Mallory", LW)),
    g("fade", t_block, rect(124, 130, 112, 58, "none", 10, CORAL, 3)),
    g("pop", t_block, lock(262, 156)),
    g("up", 0.4, box(8, 134, 76, 50, "Alice") + box(276, 200, 76, 50, "mint")),
    g("fade", t_send, line("M122 148 H90 m8 -6 l-8 6 l8 6", MUT, 2.5) + line("M90 172 H122 m-8 -6 l8 6 l-8 6", MUT, 2.5)),
    g("pop", t_send + 0.4, cross(104, 148, 6) + cross(104, 172, 6)),
    g("fade", t_mintto, line("M272 224 L222 192 m0 10 l0 -10 l10 -1", MUT, 2.5)),
    g("pop", t_mintto + 0.4, cross(248, 209, 7)),
    g("up", t_legal, rect(16, 214, 146, 34, P, 8, LIME) + txt(89, 236, "legal duties", 14, LW, weight=600)),
    cap("A power every holder must trust.", t_trust),
)

# ---------- 15 same moment ----------
t_add, t_transit, t_cmp, t_same, t_nine, t_false, t_gap = (
    T(15, "add the tokens", 1.0), T(15, "in transit", 3.0), T(15, "compare with the bank", 4.4), T(15, "Read both", 6.4),
    T(15, "reading the bank at nine", 8.6), T(15, "false alarm", 11.0), T(15, "A real gap", 13.0))
rows = ""
for i, v in enumerate(chains.AFTER):
    rows += txt(24, 46 + i * 30, f"chain {i + 1}", 13, MUT, "start")
    if i < 2:
        rows += txt(158, 46 + i * 30, v, 14, LW, "end", 600)
TOTAL, LATE = sum(chains.AFTER), sum(chains.LATER)
figs["SameMoment"] = join(
    g("up", 0.2, rect(8, 14, 164, 172, P, 10, LW)),
    g("up", 0.3, rect(188, 14, 164, 172, P, 10, LIME) + txt(270, 46, "bank", 13, MUT)),
    g("fade", t_add, rows),
    g("fade", t_add, during(0.0, t_nine + 1.4, txt(158, 106, chains.AFTER[2], 14, LW, "end", 600))),
    g("fade", t_nine + 1.7, txt(158, 106, chains.LATER[2], 14, CORAL, "end", 600)),
    g("fade", t_transit, txt(24, 136, "in transit", 13, MUT, "start") + txt(158, 136, "0", 14, LW, "end", 600) + line("M20 146 H160", MID, 2)),
    during(t_transit + 0.4, t_nine + 1.4, txt(24, 172, "total", 13, MUT, "start") + txt(158, 172, f"{TOTAL:,}", 18, LW, "end", 600)),
    during(t_cmp, t_nine + 1.4, txt(270, 100, f"{chains.BANK_AT_9:,}", 30, LIME, weight=600) + tick(270, 140)),
    # the trap: the bank is read at nine, the chains a little later, after one more wire and mint
    g("fade", t_nine, txt(270, 70, "read at 9:00", 13, LW, weight=600)),
    g("fade", t_nine + 1.7, txt(270, 100, f"{chains.BANK_AT_9:,}", 30, LIME, weight=600)),
    g("fade", t_nine + 1.7, txt(24, 172, "total at 9:05", 13, MUT, "start") + txt(158, 172, f"{LATE:,}", 18, CORAL, "end", 600)),
    g("pop", t_false, rect(56, 198, 248, 34, CORAL, 9) + txt(180, 220, f"gap of {LATE - chains.BANK_AT_9}: a false alarm", 15, INK, weight=600)),
    g("up", t_gap, rect(16, 240, 328, 28, P, 8, CORAL) + txt(180, 259, "real gap: stop minting, find why", 13, LW, weight=600)),
    cap("Every day, and at one moment.", t_same, y=290),
)

# ---------- 16 the walk, on the finished board ----------
W = {name: (c1, c2, tk, rs) for name, c1, c2, tk, rs in walk()}
t_pass, t_wirein, t_ledger, t_move, t_later, t_burned, t_paid, t_end = (
    T(16, "passes the checks", 0.6), T(16, "wire of a hundred", 3.0), T(16, "ledger entry mints", 5.4), T(16, "moves forty", 8.0),
    T(16, "sends back thirty", 10.6), T(16, "They are burned", 12.4), T(16, "she is paid", 13.6), T(16, "Seventy thousand tokens", 15.0))
IN, MOVED = W["mint"][0], W["moved"][1]
BACK = W["moved"][0] - W["burned"][0]


def k(n):
    return f"{n // 1000}k"


figs["FullWalk"] = join(
    board(checks=True, middle="ledger", signer=True),
    g("pop", t_pass, rect(124, 20, 112, 60, "none", 10, LIME, 3)),
    txt(180, 220, "signer", 13, LW, weight=600) + key(180, 240),
    g("pop", t_ledger + 0.4, rect(124, 200, 112, 64, "none", 10, LIME, 3)),
    fly(t_wirein, 0, -100, bill(52, 172, f"${k(IN)}", 54, 22), t_ledger),
    reserve([(0.3, "$0"), (t_wirein + 0.6, f"${W['wire'][3]:,}"), (t_paid + 0.7, f"${W['paid'][3]:,}")]),
    during(t_wirein + 0.6, t_later, txt(180, 144, f"W1 ${k(IN)}", 13, LW)),
    during(t_ledger + 0.3, t_later, txt(180, 166, "minted ✓", 14, LIME, weight=600)),
    during(t_later + 0.3, t_paid, txt(180, 144, f"burn {k(BACK)}", 13, LW)),
    during(t_burned + 0.3, t_paid, txt(180, 166, "burned ✓", 14, LIME, weight=600)),
    g("fade", t_paid + 0.3, txt(180, 144, f"paid ${k(BACK)}", 13, LW) + txt(180, 166, "closed ✓", 14, LIME, weight=600)),
    txt(306, 66, "chain 1", 12, MUT),
    series(306, 90, [(0.3, 0), (t_ledger + 0.8, IN), (t_move + 0.6, W["moved"][0]), (t_burned + 0.3, W["burned"][0])], LW, 17),
    g("fade", t_move, line("M270 118 H342", MID, 2) + txt(306, 142, "chain 2", 12, MUT)),
    g("fade", t_move + 1.0, txt(306, 166, f"{MOVED:,}", 17, LW, weight=600)),
    fly(t_ledger + 0.3, -126, 40, token(306, 108, k(IN), 16, LW, G, 12), t_move),
    fly(t_move + 0.1, 0, -82, token(306, 196, k(MOVED), 16, LW, G, 12), t_move + 2.0),
    fly(t_later, 100, -54, token(206, 184, k(BACK), 16, LW, G, 12), t_burned + 0.5),
    during(t_burned, t_paid, cross(206, 184, 15)),
    fly(t_paid, 0, 148, bill(52, 104, f"${k(BACK)}", 54, 22)),
    supply([(0.3, 0), (t_ledger + 0.8, W["mint"][2]), (t_burned + 0.5, W["burned"][2])]),
    g("fade", t_end, txt(180, 286, f"tokens {W['paid'][2]:,} = reserve ${W['paid'][3]:,}", 15, LIME, weight=600)),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(f"{len(figs)} figures written to {OUT}")
