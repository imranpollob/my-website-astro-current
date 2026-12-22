"""Generate the solidity-vaults short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-vaults/figures.py src/components/shorts/figures/solidity-vaults
Code shown on the cards is read from the checked contracts next to this file (the lines between
the [name] and [end] comments) and, for the OpenZeppelin formula, from the v5.7.0 library itself.
Every number on a card is asserted in test/Vault.t.sol.
Animation timings come from the narration's word timings in
public/shorts/solidity-vaults/audio/manifest.json; without it, placeholder times are used.
"""
import json
import math
import os
import re
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "solidity-vaults"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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


# ---------- snippets ----------
def snippet(path, tag):
    lines = open(os.path.join(HERE, path)).read().split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// [{tag}]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    part = lines[a + 1:b]
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    return [l[cut:] for l in part]


def library_line():
    """OpenZeppelin's share formula, broken for the card; checked against the library source."""
    shown = ["return assets.mulDiv(",
             "    totalSupply()",
             "        + 10 ** _decimalsOffset(),",
             "    totalAssets() + 1,",
             "    rounding",
             ");"]
    lib = Path.home() / ".cache/sol-libs/openzeppelin-contracts/contracts/token/ERC20/extensions/ERC4626.sol"
    squash = lambda s: re.sub(r"\s", "", s)
    assert squash("".join(shown)) in squash(lib.read_text()), "library formula changed"
    return shown


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    """inner appears at t_show offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", code=False):
    return txt(x, y, s, fs, fill, anchor, code, 600)


def pill(x, y, w, h, s, fill=LW, ink=G, fs=14, stroke=None, dash=False, code=True):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def caption(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def swap(x, y, items, fs=18, anchor="middle"):
    """items: (text, time, colour). Each shows from its time and is replaced by the next one."""
    parts = []
    for k, (v, t, col) in enumerate(items):
        el = g("fade", t, bold(x, y, v, fs, col, anchor, True))
        if k < len(items) - 1:
            el = g("out", items[k + 1][1] - 0.1, el)
        parts.append(el)
    return "".join(parts)


def arrow(x1, y1, x2, y2, d, color=LW, w=3):
    a = math.atan2(y2 - y1, x2 - x1)
    h = "".join(f" M{x2:g} {y2:g} L{x2 - 9 * math.cos(a + s):.1f} {y2 - 9 * math.sin(a + s):.1f}" for s in (0.5, -0.5))
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}{h}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def coin(x, y, r=9, fill=LIME):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/><circle cx="{x:g}" cy="{y:g}" r="{r - 4}" fill="none" stroke="{G}" stroke-width="1.5"/>'


def flying(x, y, dx, dy, t, n=3, fill=LIME, stay=False):
    """A few coins that start at (x - dx, y - dy) at time t and land at (x, y)."""
    out = []
    for i in range(n):
        c = coin(x + (i - (n - 1) / 2) * 13, y, 9, fill)
        m = move(t + 0.12 * i, t + 0.12 * i + 0.1, -dx, -dy, c)
        out.append(m if stay else g("out", t + 1.0 + 0.12 * i, m))
    return "".join(out)


def slice_path(cx, cy, r, a0, a1, fill, stroke=G):
    """Pie slice from angle a0 to a1, in turns clockwise from twelve o'clock."""
    p = lambda a: (cx + r * math.sin(2 * math.pi * a), cy - r * math.cos(2 * math.pi * a))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    large = 1 if a1 - a0 > 0.5 else 0
    return f'<path d="M{cx:g} {cy:g} L{x0:.1f} {y0:.1f} A{r} {r} 0 {large} 1 {x1:.1f} {y1:.1f} Z" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


KWS = r"\b(?:function|external|internal|public|view|pure|override|returns|return)\b"


def code_window(lines, y0=6, lh=20, fs=13, hls=(), d0=0.2, bad=()):
    """lines: source lines. hls: (line indexes, time in, time out or None, colour)."""
    h = len(lines) * lh + 34
    out = [rect(8, y0, 344, h, P, 12, MID),
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for idxs, t_in, t_out, col in hls:
        a, b = min(idxs), max(idxs)
        r = rect(14, y0 + 44 + a * lh - 14.5, 332, (b - a + 1) * lh - 1, col, 4)
        out.append(during(t_in, t_out, r) if t_out is not None else g("fade", t_in, r))
    for i, line in enumerate(lines):
        lead = len(line) - len(line.lstrip(" "))
        assert 22 + (lead + len(line.strip())) * fs * 0.6 < 350, line
        spans = "".join(f'<tspan fill="{CORAL if i in bad else LIME if re.fullmatch(KWS, t) else LW}">{esc(t)}</tspan>'
                        for t in re.split(f"({KWS})", line.strip()) if t)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + lead * fs * 0.6:g}" y="{y0 + 44 + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "".join(out)


def vault_box(x, y, w, h, label="vault"):
    return rect(x, y, w, h, P, 14, LW, 3) + bold(x + w / 2, y + 20, label, 14, MUT)


figs = {}

# ---------- 1. Cover: tokens in, shares out, and the price ----------
figs["Cover"] = "".join([
    g("up", 0.1, vault_box(116, 34, 128, 116)),
    g("fade", 0.3, "".join(coin(x, y, 13) for x, y in
                           [(148, 130), (176, 130), (204, 130), (162, 108), (190, 108), (218, 122), (176, 86)])),
    g("pop", 0.5, bold(52, 62, "tokens", 14, LW) + coin(52, 92, 15) + coin(40, 112, 15) + coin(66, 112, 15)),
    arrow(84, 92, 112, 92, 0.8, LIME),
    arrow(248, 92, 276, 92, 1.1, LIME),
    g("pop", 1.4, bold(312, 62, "shares", 14, LW) + pill(282, 76, 60, 26, "50%") + pill(282, 108, 60, 26, "50%", LIME)),
    g("up", 1.7, rect(40, 176, 280, 92, P, 12, MID)
      + txt(96, 228, "price =", 15, LW, code=True, weight=600)
      + bold(214, 210, "tokens in the vault", 14, LIME)
      + f'<path d="M142 222 H288" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>'
      + bold(214, 248, "shares handed out", 14, LW)),
    caption("Get the price right.", 2.1, y=290, color=MUT, fs=14),
])

# ---------- 2. A vault pools one token ----------
c = 2
t_many, t_hands, t_claim, t_pizza = (T(c, "Many people", 0.4), T(c, "hands each", 2.0),
                                     T(c, "a claim", 5.0), T(c, "a pizza", 7.0))
t_alice, t_bob = t_many + 0.2, t_many + 1.2
el = [g("up", 0.1, vault_box(108, 8, 144, 96))]
el.append(g("fade", 0.2, bold(50, 30, "Alice", 14, LIME) + bold(310, 30, "Bob", 14, LW)))
el.append(flying(160, 80, 110, 40, t_alice, 4, LIME, stay=True))
el.append(flying(212, 80, -98, 40, t_bob, 2, LW, stay=True))
el.append(swap(180, 58, [("0 tokens", 0.2, LW), ("100 tokens", t_alice + 0.5, LW), ("150 tokens", t_bob + 0.4, LW)], fs=16))
el.append(move(t_hands, t_hands + 0.1, 100, 0, pill(8, 46, 88, 30, "100 sh", LIME)))
el.append(move(t_hands + 0.4, t_hands + 0.5, -100, 0, pill(264, 46, 88, 30, "50 sh", LW)))
el.append(g("fade", t_hands + 0.9, txt(180, 122, "sh means shares", 13, MUT)))
el.append(g("pop", t_claim, slice_path(120, 204, 66, 0, 2 / 3, LIME) + slice_path(120, 204, 66, 2 / 3, 1, LW)))
el.append(g("fade", t_claim + 0.5, bold(212, 184, "Alice: two thirds", 14, LIME, "start")
            + bold(212, 212, "Bob: one third", 14, LW, "start")))
el.append(g("fade", t_pizza, txt(212, 244, "of whatever the", 13, MUT, "start") + txt(212, 262, "pot holds", 13, MUT, "start")))
figs["Pool"] = "".join(el)

# ---------- 3. The puzzle ----------
c = 3
t_alice, t_earn, t_none, t_bob = (T(c, "Alice puts", 0.4), T(c, "vault earns", 3.0),
                                  T(c, "No new", 5.0), T(c, "Bob puts", 6.5))
el = [g("up", 0.1, vault_box(84, 70, 192, 120))]
el.append(flying(150, 172, 104, 112, t_alice, 3, LIME, stay=True))
el.append(g("fade", t_alice, bold(46, 30, "Alice", 14, LIME)))
el.append(move(t_alice + 1.0, t_alice + 1.1, 120, 50, pill(8, 40, 82, 30, "100 sh", LIME)))
el.append(flying(212, 172, 0, -150, t_earn + 0.2, 3, LIME, stay=True))
el.append(g("fade", t_earn + 0.2, bold(226, 18, "+100 earned", 14, LIME)))
el.append(txt(132, 116, "tokens", 13, MUT) + txt(228, 116, "shares", 13, MUT))
el.append(swap(132, 144, [("0", 0.2, LW), ("100", t_alice + 0.5, LW), ("200", t_earn + 0.8, LIME)], fs=24))
el.append(swap(228, 144, [("0", 0.2, LW), ("100", t_alice + 1.2, LW)], fs=24))
el.append(g("pop", t_none, rect(196, 120, 64, 32, "none", 8, LIME, 2.5)))
el.append(g("fade", t_bob, bold(312, 210, "Bob", 14, LW) + "".join(coin(x, 232) for x in (299, 312, 325))
            + bold(312, 260, "100", 15, LW, code=True)))
el.append(arrow(296, 222, 262, 196, t_bob + 0.5, LW))
el.append(g("pop", t_bob + 0.9, pill(16, 224, 190, 40, "Bob gets ? shares", P, LIME, 15, LIME)))
figs["Puzzle"] = "".join(el)

# ---------- 5. The price formula ----------
c = 5
price = snippet("src/SimpleVault.sol", "price")
t_worth, t_so, t_first, t_bob, t_fifty = (T(c, "A share", 0.4), T(c, "So new shares", 3.5), T(c, "very first", 7.0),
                                          T(c, "For Bob", 9.5), T(c, "Fifty shares", 13.0))
el = [code_window(price, y0=4, lh=19, hls=[([2, 3], t_so, t_first, MID), ([1], t_first, t_bob, MID), ([2, 3], t_bob, None, MID)])]
el.append(g("fade", t_worth, bold(20, 148, "one share is worth", 13, MUT, "start")
            + bold(340, 148, "tokens ÷ shares", 14, LIME, "end", True)))
el.append(g("up", t_so, bold(20, 180, "new shares =", 14, LW, "start", True)
            + bold(238, 170, "deposit × all shares", 13, LIME, code=True)
            + f'<path d="M146 176 H332" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>'
            + bold(238, 193, "all tokens", 13, LW, code=True)))
el.append(g("fade", t_first + 0.3, txt(180, 217, "first deposit: one share per token", 13, MUT)))
el.append(g("up", t_bob, rect(40, 228, 280, 52, P, 10, LIME) + bold(92, 260, "Bob:", 15, LW)
            + bold(182, 248, "100 × 100", 14, LW, code=True)
            + f'<path d="M134 254 H232" stroke="{LW}" stroke-width="2" stroke-linecap="round"/>'
            + bold(182, 273, "200", 14, LW, code=True)))
el.append(g("pop", t_fifty, bold(274, 261, "= 50", 20, LIME, code=True)))
figs["Price"] = "".join(el)


# ---------- the state board shared by the two walks ----------
def board(y, rows_tokens, rows_shares, rows_alice, rows_bob):
    out = [rect(8, y, 344, 104, P, 12, MID)]
    for x, name, col, items in ((52, "vault tokens", MUT, rows_tokens), (138, "all shares", MUT, rows_shares),
                                (224, "Alice", LIME, rows_alice), (308, "Bob", LW, rows_bob)):
        out.append(txt(x, y + 24, name, 13, col))
        out.append(swap(x, y + 56, items, fs=19))
    return "".join(out)


# ---------- 6. Walk: two deposits ----------
c = 6
t_empty, t_alice, t_agets, t_bob, t_math, t_gets, t_price = (
    T(c, "Start with", 0.2), T(c, "Alice deposits", 1.8), T(c, "gets a hundred", 3.0), T(c, "Bob deposits", 4.5),
    T(c, "Fifty times", 6.0), T(c, "gives fifty", 9.0), T(c, "price has", 10.5))
el = [code_window(price, y0=4, lh=19, hls=[([1], t_alice, t_bob, MID), ([2, 3], t_bob, None, MID)])]
el.append(board(132,
                [("0", t_empty, LW), ("100", t_alice + 0.4, LW), ("150", t_gets + 0.3, LW)],
                [("0", t_empty, LW), ("100", t_agets + 0.2, LW), ("150", t_gets + 0.3, LW)],
                [("0 sh", t_empty, LIME), ("100 sh", t_agets + 0.2, LIME)],
                [("0 sh", t_empty, LW), ("50 sh", t_gets + 0.3, LW)]))
el.append(flying(52, 212, 0, 34, t_alice, 3, LIME))
el.append(flying(52, 212, 0, 34, t_bob, 2, LW))
el.append(g("up", t_math, bold(180, 262, "50 × 100 ÷ 100", 17, LW, code=True)))
el.append(g("pop", t_gets, bold(300, 262, "= 50", 17, LIME, code=True)))
el.append(caption("1 share is still 1 token", t_price, y=288))
figs["TwoDeposits"] = "".join(el)

# ---------- 7. Walk: a gain, then a redeem ----------
c = 7
redeem = snippet("src/SimpleVault.sol", "redeem")
t_earn, t_nosh, t_worth, t_alice, t_burn, t_pays, t_bob = (
    T(c, "thirty tokens", 0.6), T(c, "No shares", 2.5), T(c, "each share", 3.5), T(c, "Alice redeems", 6.5),
    T(c, "vault burns", 9.0), T(c, "and pays", 10.0), T(c, "Bob keeps", 12.0))
el = [code_window(redeem, y0=4, lh=18, hls=[([1, 2], t_alice, t_burn, MID), ([3, 4], t_burn, t_pays, MID), ([5], t_pays, None, MID)])]
el.append(board(166,
                [("150", 0.3, LW), ("180", t_earn + 0.5, LIME), ("60", t_pays + 0.4, LW)],
                [("150", 0.3, LW), ("50", t_burn + 0.4, LW)],
                [("100 sh", 0.3, LIME), ("0 sh", t_burn + 0.4, LIME), ("+120", t_pays + 0.6, LIME)],
                [("50 sh", 0.3, LW), ("= 60", t_bob + 0.8, LIME)]))
el.append(flying(60, 248, 44, -30, t_earn, 3, LIME))
el.append(flying(224, 250, 172, 0, t_pays + 0.1, 3, LIME))
el.append(swap(180, 290, [("price 1", 0.3, MUT), ("price 180 ÷ 150 = 1.2", t_worth, LIME),
                          ("Alice: 100 × 1.2 = 120", t_pays, LIME), ("Bob: 50 × 1.2 = 60", t_bob + 0.5, LW)], fs=15))
figs["GainRedeem"] = "".join(el)

# ---------- 8. ERC-4626 ----------
c = 8
t_std, t_dep, t_mint, t_prev, t_erc20, t_any = (
    T(c, "standard interface", 1.0), T(c, "Deposit and", 3.0), T(c, "Mint and", 6.0),
    T(c, "preview function", 9.0), T(c, "shares are", 12.0), T(c, "any app", 15.0))
el = [g("fade", 0.2, txt(96, 18, "you give", 13, MUT) + txt(268, 18, "you get", 13, MUT))]
rows = [("deposit", "tokens", "shares", 0, t_dep), ("redeem", "shares", "tokens", 0, t_dep + 0.9),
        ("mint", "tokens", "shares", 1, t_mint), ("withdraw", "shares", "tokens", 1, t_mint + 0.9)]
for k, (name, give, get, fixed, t) in enumerate(rows):
    y = 28 + k * 46
    row = []
    for side, (x, word) in enumerate(((92, give), (232, get))):
        if side == fixed:
            row.append(g("pop", t + 0.3, pill(x, y, 82, 36, word, LIME, G, 14)))
        else:
            row.append(pill(x, y, 82, 36, word, P, LW, 14, MUT, True))
    row.append(arrow(182, y + 18, 224, y + 18, t + 0.1, LW, 2.5))
    el.append(g("fade", t_std + 0.15 * k, bold(10, y + 24, name, 14, LW, "start", True) + "".join(row)))
el.append(g("fade", t_dep + 0.4, rect(92, 213, 14, 14, LIME, 4) + txt(112, 225, "= the amount you choose", 13, MUT, "start")))
el.append(g("up", t_prev, pill(8, 238, 168, 30, "previewDeposit", P, LW, 14, LIME) + txt(184, 258, "shows the result first", 13, MUT, "start")))
el.append(g("fade", t_erc20, bold(180, 290, "shares are an ERC-20 token", 14, LIME)))
figs["Interface"] = "".join(el)

# ---------- 9. Rounding ----------
c = 9
t_which, t_get, t_pay, t_dep, t_wd, t_red, t_mint = (
    T(c, "standard says", 2.5), T(c, "you receive", 3.5), T(c, "you pay", 5.0), T(c, "A hundred tokens buy", 8.0),
    T(c, "taking them back", 10.0), T(c, "hundred shares redeem", 13.0), T(c, "cost a hundred", 15.0))
el = [g("fade", 0.2, pill(16, 6, 328, 28, "OpenZeppelin: 1 share ≈ 1.199 tokens", P, LW, 13, MID)),
      g("fade", t_get, rect(8, 46, 344, 22, LIME, 6) + bold(180, 62, "what you get rounds DOWN", 14, G)),
      g("fade", t_pay, rect(8, 164, 344, 22, CORAL, 6) + bold(180, 180, "what you pay rounds UP", 14, INK))]
rrows = [(t_dep, 74, "deposit 100 tokens", "get 83 sh", "83.4", LIME),
         (t_red, 118, "redeem 100 shares", "get 119", "119.9", LIME),
         (t_wd, 192, "withdraw 100 tokens", "burn 84 sh", "83.4", CORAL),
         (t_mint, 236, "mint 100 shares", "pay 120", "119.9", CORAL)]
for t, y, left, right, exact, col in rrows:
    el.append(g("up", t, rect(8, y, 344, 38, P, 8) + txt(16, y + 24, left, 13, LW, "start", True)
                + txt(198, y + 24, exact, 13, MUT, "middle", True)))
    el.append(g("pop", t + 0.6, pill(236, y + 5, 108, 28, right, col, G if col == LIME else INK, 13)))
    el.append(g("fade", t + 0.5, txt(226, y + 24, "→", 14, MUT)))
el.append(g("fade", t_dep + 0.3, txt(180, 290, "why not exactly 1.2? See imaginary shares, ahead", 13, MUT)))
figs["Rounding"] = "".join(el)

# ---------- 10. Round the wrong way ----------
c = 10
up = snippet("src/RoundUpVault.sol", "round-up")
t_ten, t_up, t_one, t_whole, t_red, t_again, t_leave = (
    T(c, "worth ten", 1.0), T(c, "rounds new shares", 3.0), T(c, "Deposit one", 5.0), T(c, "a whole share", 6.5),
    T(c, "Redeem that", 8.0), T(c, "Do it", 11.0), T(c, "other holders", 13.0))
el = [code_window(up, y0=4, lh=18, hls=[([2, 3, 4, 5], t_up, None, MID)], bad=(2, 3, 4, 5))]
el.append(g("up", t_ten, rect(8, 154, 160, 94, P, 12, MID) + txt(88, 176, "vault tokens", 13, MUT)))
el.append(g("up", t_ten, rect(192, 154, 160, 94, P, 12, CORAL) + txt(272, 176, "Mallory's tokens", 13, CORAL)))
step = 0.45
trip = [t_again + step * i for i in range(4)]
el.append(swap(88, 212, [("1,000", t_ten, LW), ("1,001", t_one + 0.6, LW), ("992", t_red + 0.8, LW),
                         ("984", trip[0], LW), ("976", trip[1], LW), ("968", trip[2], LW), ("960", trip[3], CORAL)], fs=24))
el.append(swap(272, 212, [("1", t_ten, LW), ("0", t_one + 0.6, LW), ("9", t_red + 0.8, LIME),
                          ("17", trip[0], LIME), ("25", trip[1], LIME), ("33", trip[2], LIME), ("41", trip[3], LIME)], fs=24))
el.append(flying(88, 258, -184, 0, t_one, 1, LW))
el.append(flying(272, 258, 184, 0, t_red + 0.3, 3, LIME))
el.append(g("fade", t_ten + 0.4, txt(88, 236, "about 10 per share", 13, MUT)))
el.append(during(t_whole, t_red + 0.4, bold(272, 236, "gets 1 share", 14, LW)))
el.append(g("fade", t_again, bold(180, 272, "deposit 1, redeem 1, repeat", 14, LW, code=True)))
el.append(caption("The other holders pay.", t_leave, y=294, color=CORAL, fs=14))
figs["RoundUp"] = "".join(el)

# ---------- 11. The trap: a scale that tips ----------
c = 11
t_empty, t_dep, t_one, t_send, t_nonew, t_worth, t_saw = (
    T(c, "vault is empty", 0.3), T(c, "deposits one", 1.8), T(c, "one share", 3.0), T(c, "sends a hundred", 5.0),
    T(c, "No new", 8.5), T(c, "that one share", 10.0), T(c, "front-running showed", 12.5))


def scale(tilt):
    """A balance: left pan holds tokens, right pan holds shares. tilt is how far the left end sinks."""
    lx, ly, rx, ry = 92, 112 + tilt, 268, 112 - tilt
    out = f'<path d="M{lx} {ly} L{rx} {ry}" stroke="{LW}" stroke-width="5" stroke-linecap="round"/>'
    for x, y in ((lx, ly), (rx, ry)):
        out += f'<path d="M{x} {y} L{x - 42} {y + 56} M{x} {y} L{x + 42} {y + 56}" stroke="{MUT}" stroke-width="1.5"/>'
        out += rect(x - 56, y + 56, 112, 9, LW, 4)
    return out


el = [f'<path d="M180 112 V216 M140 218 H220" stroke="{MID}" stroke-width="8" stroke-linecap="round"/>',
      during(0.1, t_send + 0.5, scale(0)), g("fade", t_send + 0.5, scale(26)),
      f'<circle cx="180" cy="112" r="8" fill="{LIME}"/>']
# level pans rest at y 168; after tipping, left 194 and right 142
el.append(during(t_dep, t_send + 0.5, coin(92, 158)))
el.append(flying(92, 158, -72, -110, t_dep, 1, LIME))
el.append(during(t_one, t_send + 0.5, pill(240, 138, 56, 28, "1 sh", LW)))
el.append(g("fade", t_send + 0.5, pill(240, 112, 56, 28, "1 sh", LW)))
pile = [(x, y) for y, xs in ((184, (60, 76, 92, 108, 124)), (170, (68, 84, 100, 116)), (156, (76, 92, 108))) for x in xs]
for i, (x, y) in enumerate(pile):
    el.append(move(t_send + 0.04 * i, t_send + 0.04 * i + 0.1, 0, -(y - 40), coin(x, y, 8, CORAL if i else LIME)))
el.append(g("fade", t_send, bold(92, 24, "Mallory sends 100", 14, CORAL)))
el.append(g("fade", t_send + 0.6, txt(92, 44, "no deposit call", 13, MUT)))
el.append(g("pop", t_nonew, bold(272, 72, "still 1 share", 14, LW)))
el.append(swap(92, 246, [("tokens 0", t_empty, LW), ("tokens 1", t_dep + 0.4, LW), ("tokens 101", t_send + 0.8, CORAL)], fs=16))
el.append(swap(268, 246, [("shares 0", t_empty, LW), ("shares 1", t_one, LW)], fs=16))
el.append(g("pop", t_worth, pill(64, 260, 232, 32, "1 share = 101 tokens", CORAL, INK, 15)))
figs["Trap"] = "".join(el)

# ---------- 12. Bob gets zero ----------
c = 12
t_bob, t_math, t_div, t_down, t_nothing, t_mal, t_all = (
    T(c, "Bob deposits", 0.3), T(c, "A hundred times", 2.0), T(c, "divided by", 3.5), T(c, "rounds down", 6.5),
    T(c, "Bob pays", 8.0), T(c, "Mallory redeems", 9.5), T(c, "all two hundred", 11.5))
el = [code_window(price, y0=4, lh=19, hls=[([2, 3], t_math, t_mal, MID)])]
el.append(g("up", t_math, bold(160, 148, "100 × 1 ÷ 101 = 0.99", 17, LW, code=True)))
el.append(g("pop", t_down, pill(282, 130, 66, 28, "→ 0", CORAL, INK, 15)))
el.append(g("up", 0.2, vault_box(118, 172, 124, 76)))
el.append(swap(180, 226, [("101", 0.3, LW), ("201", t_bob + 0.7, LW), ("0", t_all + 0.6, CORAL)], fs=24))
el.append(g("fade", 0.2, bold(46, 180, "Bob", 14, LW) + bold(314, 180, "Mallory", 14, CORAL)))
el.append(swap(46, 214, [("100", 0.3, LW), ("0", t_bob + 0.7, LW)], fs=22))
el.append(swap(314, 214, [("0", 0.3, LW), ("201", t_all + 0.6, LIME)], fs=22))
el.append(flying(180, 240, 134, 0, t_bob, 3, LW))
el.append(g("pop", t_nothing, pill(8, 232, 80, 30, "0 shares", CORAL, INK, 14)))
el.append(during(t_mal, t_all, pill(280, 232, 64, 30, "1 sh", LW)))
el.append(flying(314, 240, 134, 4, t_all, 4, LIME))
el.append(g("fade", t_all + 0.9, bold(180, 285, "Mallory put in 101, takes out 201", 14, CORAL)))
figs["BobZero"] = "".join(el)

# ---------- 13. Virtual shares ----------
c = 13
formula = library_line()
t_adds, t_opt, t_three, t_big, t_claim = (
    T(c, "imaginary share", 1.0), T(c, "decimal offset", 5.0), T(c, "offset of three", 8.0),
    T(c, "tiny", 12.0), T(c, "part of any", 14.0))
el = [code_window(formula, y0=4, lh=18, hls=[([1, 3], t_adds, t_opt, MID), ([2], t_opt, None, MID)])]
el.append(g("fade", t_adds, txt(88, 176, "real", 13, LW) + txt(266, 176, "imaginary", 13, LIME)))
el.append(g("out", t_three, g("up", t_adds, pill(40, 186, 96, 38, "1 share", LW))
            + g("up", t_adds + 0.4, pill(218, 186, 96, 38, "1 share", "none", LIME, 14, LIME, True))))
el.append(g("fade", t_three + 0.2, pill(40, 186, 96, 38, "1,000 sh", LW)
            + pill(218, 186, 96, 38, "1,000 sh", G, LIME, 14, LIME, True) + txt(180, 210, "offset 3", 13, MUT)))
# a donation splits between the two
el.append(g("fade", t_claim, bold(180, 242, "a gift to the vault", 14, CORAL)))
for i in range(3):
    el.append(move(t_claim + 0.3 + 0.1 * i, t_claim + 0.4 + 0.1 * i, 105 - 13 * i, -12, coin(75 + 13 * i, 268, 8, CORAL)))
    el.append(move(t_claim + 0.3 + 0.1 * i, t_claim + 0.4 + 0.1 * i, -73 - 13 * i, -12, coin(253 + 13 * i, 268, 8, CORAL)))
el.append(g("fade", t_claim + 0.9, txt(88, 292, "half", 13, MUT) + txt(266, 292, "half stays trapped", 13, LIME)))
figs["Virtual"] = "".join(el)

# ---------- 14. Three vaults, one attack ----------
c = 14
t_plain, t_def, t_bob33, t_off = (T(c, "plain vault", 2.0), T(c, "OpenZeppelin's default", 6.0),
                                  T(c, "Bob still", 8.5), T(c, "offset of three", 11.0))
SC = 1.12  # pixels per token, so 201 tokens fit
BX = 72
el = [g("fade", 0.2, txt(180, 16, "tokens each one takes back out", 13, MUT))]
data = [("plain vault", 201, 0, t_plain, t_plain + 1.3, 28),
        ("OpenZeppelin, offset 0", 67, 67, t_def, t_bob33, 112),
        ("offset 3", 51, 99, t_off + 0.8, t_off, 196)]
for name, mal, bob, t_m, t_b, y in data:
    el.append(g("fade", t_m - 0.2 if t_m < t_b else t_b - 0.2, bold(8, y + 14, name, 14, LW, "start")))
    for k, (who, v, put, col, t) in enumerate((("Mallory", mal, 101, CORAL, t_m), ("Bob", bob, 100, LIME, t_b))):
        yy = y + 24 + k * 27
        el.append(g("fade", t, txt(8, yy + 15, who, 13, col, "start")))
        if v:
            el.append(g("grow", t, rect(BX, yy, v * SC, 20, col, 4)))
        el.append(g("fade", t + 0.5, bold(BX + v * SC + 8, yy + 15, str(v), 14, col, "start", True)))
x100 = BX + 100 * SC
el.append(g("fade", t_plain - 0.3, f'<path d="M{x100:g} 46 V272" stroke="{LW}" stroke-width="1.5" stroke-dasharray="4 5"/>'))
el.append(g("fade", t_plain - 0.3, txt(x100, 290, "what each put in: about 100", 13, MUT)))
figs["Compare"] = "".join(el)

# ---------- 15. Seeding ----------
c = 15
t_team, t_thou, t_same, t_move, t_bob, t_back, t_mal = (
    T(c, "team deposits", 1.0), T(c, "thousand tokens", 4.0), T(c, "same attack", 5.5), T(c, "barely moves", 7.0),
    T(c, "Bob gets", 9.0), T(c, "takes back", 10.5), T(c, "Mallory gets", 12.0))
el = [g("up", 0.2, vault_box(8, 6, 344, 96))]
el.append(g("grow", t_thou, rect(20, 36, 262, 30, LIME, 6)) + g("fade", t_thou + 0.3, bold(151, 56, "team: 1000 shares", 14, G)))
el.append(g("fade", t_same, rect(285, 36, 6, 30, CORAL, 2) + bold(330, 56, "1 sh", 14, CORAL, code=True)))
el.append(g("pop", t_bob, rect(295, 74, 30, 20, LW, 4) + bold(276, 89, "Bob: 90 sh", 14, LW, "end")))
for i in range(5):
    el.append(flying(110 + 20 * i, 88, -200, 0, t_same + 0.6 + 0.08 * i, 1, CORAL))
el.append(g("fade", t_same, txt(180, 126, "Mallory sends 100 again", 13, CORAL)))
el.append(g("fade", t_thou, txt(180, 152, "price of one share", 13, MUT)))
el.append(swap(180, 180, [("1.0", t_thou, LW), ("1.1", t_move + 0.3, LIME)], fs=26))
el.append(g("up", t_bob, rect(8, 200, 168, 64, P, 10, LIME) + bold(92, 222, "Bob put in 100", 14, LW)))
el.append(g("pop", t_back + 0.4, bold(92, 250, "takes back 99", 15, LIME, code=True)))
el.append(g("up", t_mal, rect(184, 200, 168, 64, P, 10, CORAL) + bold(268, 222, "Mallory put in 101", 14, LW)))
el.append(g("pop", t_mal + 0.6, bold(268, 250, "takes back 1", 15, CORAL, code=True)))
el.append(caption("The seed stays in for good.", t_mal + 1.2, y=290, fs=14))
figs["Seed"] = "".join(el)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert not re.search(r'class="[^"]*"[^>]*\sclass="', body), name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures")
