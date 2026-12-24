"""Generate the sol-tokens short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/sol-tokens/figures.py \
           src/components/shorts/figures/sol-tokens
Addresses, amounts and rent come from sims/. The derivation speed comes from
measured/derive_speed.txt. Animation timings come from the narration's word timings
in public/shorts/sol-tokens/audio/manifest.json; without it, placeholders are used.
"""
import contextlib
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import _tokens as sim  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    import ledger  # noqa: E402  (runs the sim, keeps its numbers in ledger.R)
    import fees  # noqa: E402

OUT = sys.argv[1]
SLUG = "sol-tokens"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- numbers ----------
R = ledger.R
short = sim.short
BOB_DEP, BOB_IN = short(sim.BOB_DEPOSIT), short(sim.ata(sim.BOB_DEPOSIT, sim.USDC_MINT))
ALICE_DEP, ALICE_IN = short(sim.ALICE_DEPOSIT), short(sim.ata(sim.ALICE_DEPOSIT, sim.USDC_MINT))
ALICE_OUT = short(sim.ata(sim.ALICE, sim.USDC_MINT))
WRONG = short(sim.ata(sim.BOB_DEPOSIT, sim.USDC_MINT, sim.TOKEN_2022))
USDC = short(sim.USDC_MINT)
SIDE = short(R["side_key"])
TRIES, _, BUMP = sim.search(sim.BOB_DEPOSIT, sim.USDC_MINT)
assert [(b, c) for b, _, c in TRIES] == [(255, True), (254, False)]
ON = short(TRIES[0][1])
RENT, LEN = sim.RENT_165, sim.TOKEN_LEN
DEPOSIT = R["deposit"]
UNITS = sim.UNIT
DECIMALS = sim.pinned("rpc_usdc_mint.json")["value"]["data"]["parsed"]["info"]["decimals"]
SENT, HELD, GOT = fees.sent // UNITS, fees.withheld // UNITS, fees.balance_change // UNITS
SPEED = open(os.path.join(HERE, "measured", "derive_speed.txt")).read()
N_DER, T_DER = re.match(r"(\d+) derivations in ([\d.]+) s", SPEED).groups()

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
    """When the narration of card (1 is the cover) says phrase, past the card's title."""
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


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def up(d, inner):
    return g("up", d, inner)


def out(d, inner):
    return g("out", d, inner)


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.3, new)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, to, color):
    """Arrow head with its tip at (x, y), pointing to 'r', 'l', 'd' or 'u'."""
    d = dict(r="l-9 -5 v10 z", l="l9 -5 v10 z", d="l-5 -9 h10 z", u="l-5 9 h10 z")[to]
    return f'<path d="M{x:g} {y:g} {d}" fill="{color}"/>'


def arrow(x1, y1, x2, y2, d, color=LW, w=2.5):
    to = ("d" if y2 > y1 else "u") if abs(y2 - y1) > abs(x2 - x1) else ("r" if x2 > x1 else "l")
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", d, color, w) + fade(d + 0.5, head(x2, y2, to, color))


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def ring(x, y, w, h, color=LIME, rx=8):
    return rect(x, y, w, h, "none", rx, color, 3)


def box(x, y, w, h, title, stroke=LW, title_fs=13, title_fill=LW):
    """An account box: a panel with a heading line."""
    return (rect(x, y, w, h, P, 10, stroke)
            + txt(x + w / 2, y + 19, title, title_fs, title_fill, weight=600)
            + line(x + 8, y + 27, x + w - 8, y + 27))


def field(x, y, w, name, value, ink=LW, vfs=13, code=True, pad=10):
    """One field of an account: name on the left, value on the right."""
    return (txt(x + pad, y, name, 13, MUT, anchor="start")
            + txt(x + w - pad, y, value, vfs, ink, anchor="end", code=code, weight=600))


def num(n):
    return f"{n:,}"


def chip(x, y, w, label, value, stroke=LW, ink=LW):
    """A two-line input: a small label over a code value."""
    return (rect(x, y, w, 48, P, 8, stroke) + txt(x + w / 2, y + 18, label, 12)
            + txt(x + w / 2, y + 38, value, 14, ink, code=True, weight=600))


figs = {}

# 1 Cover: three known things give the address of a balance.
figs["Cover"] = "\n".join([
    pop(0.1, chip(8, 12, 108, "owner", BOB_DEP)),
    pop(0.3, chip(126, 12, 108, "token program", "Token")),
    pop(0.5, chip(244, 12, 108, "mint", "USDC")),
    drawn("M62 62 L150 96", 0.8), drawn("M180 62 L180 94", 0.8), drawn("M298 62 L210 96", 0.8),
    pop(1.1, pill(130, 96, 100, 34, "hash", MID, LW, LW, 15)),
    arrow(180, 132, 180, 160, 1.4, LIME),
    up(1.8, rect(62, 164, 236, 82, LIME, 12) + txt(180, 194, BOB_IN, 22, G, code=True, weight=600)
       + txt(180, 217, f"{DEPOSIT} USDC", 17, G, weight=600) + txt(180, 236, "token account", 12, G)),
    caption("an address you can work out", 2.3, y=274, fs=15),
])

# 2 The hook: USDC is coming, and there is nothing to watch yet.
a0, a1 = T(2, "gets a deposit address", 1.0), T(2, "sends twenty five", 3.0)
a2, a3 = T(2, "watcher asked", 6.0), T(2, "list was empty", 8.5)
a4 = T(2, "what should", 10.5)
figs["NowhereToLook"] = "\n".join([
    up(a0, box(96, 8, 168, 62, "Bob's deposit address", LW) + txt(180, 58, BOB_DEP, 15, LW, code=True, weight=600)),
    up(0.5, pill(8, 118, 140, 34, "exchange watcher", stroke=LW)),
    arrow(78, 116, 122, 74, a2, LIME),
    fade(a2 + 0.3, txt(20, 100, "token accounts?", 12, LIME, anchor="start")),
    fade(a2 + 0.6, rect(186, 90, 166, 66, P, 10, MID) + txt(269, 112, "answer", 12)),
    pop(a3, txt(269, 141, "[ none ]", 18, CORAL, code=True, weight=600)),
    up(0.7, rect(8, 196, 96, 56, P, 8, LW) + txt(56, 220, "Bob", 15, LW, weight=600) + txt(56, 240, "own wallet", 12)),
    arrow(108, 224, 236, 224, a1, LIME, 3),
    fade(a1, g("move", a1, pill(122, 184, 98, 28, f"{DEPOSIT} USDC", LIME, LIME, G), ";--dx:-44px")),
    fade(a1 + 0.4, rect(242, 196, 110, 56, "none", 10, LIME, 2, True) + txt(297, 236, "?", 34, LIME, weight=600)),
    caption("so what should it watch?", a4, LW, y=284, fs=15),
])

# 4 The general idea: a number worked out from two facts.
b0, b1 = T(4, "Your locker number", 0.5), T(4, "your name", 2.5)
b2, b3 = T(4, "kind of locker", 3.5), T(4, "No desk keeps", 5.0)
b4, b5 = T(4, "Anyone who knows", 6.5), T(4, "even before", 9.0)
b6 = T(4, "Solana finds", 10.5)
lockers = "".join(rect(18 + i * 66, 128, 58, 52, G, 7, MID) for i in range(5))
figs["LockerFormula"] = "\n".join([
    up(b1, rect(34, 10, 126, 40, P, 8, LW)) + fade(b1, swap(b6, txt(97, 35, "your name", 14, LW, weight=600), txt(97, 35, "owner", 14, LIME, weight=600))),
    up(b2, rect(200, 10, 126, 40, P, 8, LW)) + fade(b2, swap(b6, txt(263, 35, "locker kind", 14, LW, weight=600), txt(263, 35, "token", 14, LIME, weight=600))),
    drawn("M97 52 L156 76", b2 + 0.3, LW, 2), drawn("M263 52 L204 76", b2 + 0.3, LW, 2),
    fade(b0, pill(120, 72, 120, 32, "a formula", MID, LW)),
    lockers,
    arrow(179, 106, 179, 124, b2 + 0.9, LIME),
    fade(b2 + 1.2, rect(150, 128, 58, 52, LIME, 7) + txt(179, 161, "42", 20, G, code=True, weight=600)),
    up(b4, pill(18, 232, 112, 32, "watcher", stroke=LW)), up(b4 + 0.3, pill(230, 232, 112, 32, "sender", stroke=LW)),
    arrow(80, 228, 146, 186, b4 + 0.6, LIME, 2), arrow(280, 228, 212, 186, b4 + 0.9, LIME, 2),
    fade(b5, txt(312, 196, "can be empty", 12, LW) + line(268, 192, 212, 176, LW, 1.5, True)),
    out(b4 + 1.1, fade(b3, txt(180, 286, "no directory to look it up in", 14, CORAL, weight=600))),
    caption("same facts, same answer", b4 + 1.5, y=286),
])

# 5 One mint for each token.
m0, m1 = T(5, "stands for one", 0.8), T(5, "USDC has one mint", 2.5)
m2, m3 = T(5, "total supply", 4.0), T(5, "the decimals", 5.0)
m4, m5 = T(5, "has six", 6.5), T(5, "million small units", 8.0)
m6, m7 = T(5, "create more", 10.0), T(5, "who may freeze", 11.5)


def mrow(y, name, value, d, ink=LW, code=False):
    return (rect(50, y, 260, 32, G, 7, MID)
            + fade(d, field(50, y + 21, 260, name, value, ink, 14, code)))


figs["OneMint"] = "\n".join([
    g("pop", 0.3, box(40, 8, 280, 196, f"USDC mint   {USDC}", LIME, 14)),
    fade(m0, ring(40, 8, 280, 196, LIME, 10)),
    mrow(44, "supply", "all units", m2),
    mrow(82, "decimals", str(DECIMALS), m3, LIME, True),
    mrow(120, "mint authority", "can create", m6),
    mrow(158, "freeze authority", "can freeze", m7),
    fade(m4, ring(50, 82, 260, 32, LIME, 7)),
    up(m5, pill(56, 220, 248, 34, f"1 USDC = {num(UNITS)} units", LIME, LIME, G, 15, True)),
    caption("one token, one mint account", m1, y=282),
])

# 6 One token account per holder per mint.
c0, c1 = T(6, "records a mint", 1.5), T(6, "an owner", 2.5)
c2, c3 = T(6, "an amount", 3.5), T(6, "Alice with two", 5.0)
c4, c5 = T(6, "another design", 8.5), T(6, "one contract holds", 10.0)


def account(x, who, mint, amount, d):
    return (up(d, box(x, 82, 110, 132, f"{who}'s account", LW, 12))
            + fade(c0, field(x, 132, 110, "mint", mint, LW, 13, False, 7))
            + fade(c1, field(x, 164, 110, "owner", who, LW, 13, False, 7))
            + fade(c2, field(x, 196, 110, "amount", amount, LIME, 14, True, 6)))


figs["TokenAccounts"] = "\n".join([
    pop(0.3, pill(62, 10, 120, 32, "USDC mint", stroke=LIME)),
    pop(0.5, pill(248, 10, 100, 32, "toy mint", stroke=LW)),
    drawn("M62 80 L100 44", c0, LIME, 2), drawn("M180 80 L144 44", c0, LIME, 2), drawn("M298 80 L298 44", c0, LW, 2),
    account(7, "Alice", "USDC", R["alice_usdc"], 0.6),
    account(125, "Bob", "USDC", R["bob_usdc"], 0.8),
    account(243, "Alice", "toy", R["alice_toy"], 1.0),
    fade(c3, ring(7, 82, 110, 132, LIME, 10) + ring(243, 82, 110, 132, LIME, 10)),
    fade(c3 + 0.6, txt(180, 234, "two kinds of token, two accounts", 13, LIME, weight=600)),
    up(c5, rect(40, 248, 280, 34, P, 8, MUT) + txt(180, 270, "ERC-20: one contract, all balances", 13, MUT)),
])

# 7 Three inputs make the associated token account's address.
d0, d1 = T(7, "associated token account", 1.5), T(7, "built by hashing", 3.5)
d2, d3 = T(7, "the owner", 4.5), T(7, "the token program and", 5.5)
d4, d5 = T(7, "and the mint", 6.5), T(7, "Same inputs", 7.5)
d6, d7 = T(7, "Use the wrong", 10.0), T(7, "different address", 12.0)
figs["ThreeInputs"] = "\n".join([
    fade(d2, chip(8, 8, 108, "owner", BOB_DEP)),
    fade(d3, chip(126, 8, 108, "token program", "Token", LIME, LIME)),
    fade(d4, chip(244, 8, 108, "mint", "USDC")),
    drawn("M62 58 L148 86", d2 + 0.2, LW, 2), drawn("M180 58 L180 84", d3 + 0.2, LW, 2), drawn("M298 58 L212 86", d4 + 0.2, LW, 2),
    fade(d1, pill(130, 86, 100, 30, "hash", MID, LW)),
    arrow(180, 118, 180, 136, d4 + 0.4, LIME),
    fade(d0, rect(80, 140, 200, 54, "none", 10, LIME, 2, True) + txt(180, 186, "associated token account", 12, MUT)),
    pop(d4 + 0.8, txt(180, 166, BOB_IN, 20, LIME, code=True, weight=600)),
    fade(d5, txt(180, 212, "same inputs, same address, anywhere", 13, LW)),
    up(d6, rect(14, 224, 332, 40, P, 8, CORAL) + txt(26, 249, "with Token-2022:", 13, LW, anchor="start")
       + txt(150, 249, WRONG, 15, CORAL, anchor="start", code=True, weight=600)),
    pop(d7, txt(334, 249, "✗ different", 13, CORAL, anchor="end", weight=600)),
    caption("all three inputs must be right", d7 + 0.6, y=287),
])

# 8 No private key: the address falls off the curve.
e0, e1 = T(8, "Real public keys", 0.3), T(8, "pushed off", 2.5)
e2, e3 = T(8, "no private key", 3.8), T(8, "program derived address", 5.5)
e4, e5 = T(8, "counts down", 7.0), T(8, "from two hundred", 9.0)
e6 = T(8, "owner still signs", 12.0)


def dot(x, y, color):
    return f'<circle cx="{x:g}" cy="{y:g}" r="7" fill="{color}" stroke="{G}" stroke-width="2"/>'


# points on the curve M20 120 C110 10 230 190 340 60, at t = 0.2 and t = 0.72
figs["OffCurve"] = "\n".join([
    drawn("M20 120 C110 10 230 190 340 60", e0, MUT, 3),
    fade(e0 + 0.6, txt(344, 46, "the curve", 12, MUT, anchor="end")),
    pop(e0 + 0.8, dot(77.3, 84, LW)),
    fade(e0 + 0.9, txt(14, 24, f"{BOB_DEP} a real public key", 13, LW, anchor="start")
         + txt(14, 42, "has a private key", 12, MUT, anchor="start") + line(62, 48, 74, 74, MUT, 1.5)),
    pop(e4, dot(246, 111.6, CORAL)),
    fade(e4 + 0.2, txt(270, 138, "bump 255:", 13, CORAL, weight=600) + txt(270, 155, f"{ON} on the curve ✗", 13, CORAL)),
    fade(e1, txt(20, 156, "off the curve:", 13, MUT, anchor="start")),
    pop(e1 + 0.3, dot(60, 176, LIME)),
    fade(e1 + 0.4, swap(e5, txt(74, 181, BOB_IN, 14, LIME, anchor="start", code=True, weight=600),
                        txt(74, 181, f"bump {BUMP}: {BOB_IN}", 14, LIME, anchor="start", code=True, weight=600))),
    fade(e3, txt(74, 200, "program derived address (PDA)", 13, LW, anchor="start", weight=600)),
    fade(e2, txt(74, 217, "no private key", 13, CORAL, anchor="start", weight=600)),
    pop(e5 + 0.7, txt(222, 181, "✓", 16, LIME, weight=600)),
    up(e6, rect(14, 226, 332, 38, P, 8, LIME) + txt(180, 250, f"owner {BOB_DEP} signs, tokens move", 13, LW, weight=600)),
    caption("an address with no key behind it", e6 + 0.7, y=287),
])

# 9 The watcher's index.
f0, f1 = T(9, "derives this address", 1.0), T(9, "stores address", 3.0)
f2, f3 = T(9, "No network call", 5.0), T(9, "million users", 6.5)
f4, f5 = T(9, "transfer lands", 8.0), T(9, "index names", 9.5)


def irow(y, dep, acc, who, d):
    return (rect(16, y, 328, 30, G, 7, MID) + fade(d - 0.3, txt(70, y + 20, dep, 14, LW, code=True))
            + arrow(116, y + 15, 142, y + 15, d, LIME, 2)
            + fade(d + 0.5, txt(196, y + 20, acc, 14, LIME, code=True, weight=600))
            + fade(f1, txt(300, y + 20, who, 14, LW, weight=600)))


figs["WatcherIndex"] = "\n".join([
    pill(116, 8, 128, 30, "watcher", stroke=LW),
    rect(10, 46, 340, 110, P, 10, LW),
    txt(70, 66, "deposit addr", 12) + txt(196, 66, "watch this", 12) + fade(f1, txt(300, 66, "user", 12)),
    irow(76, ALICE_DEP, ALICE_IN, "Alice", f0),
    irow(114, BOB_DEP, BOB_IN, "Bob", f0 + 0.6),
    up(f2, pill(16, 166, 144, 30, "no network call", G, LIME, LIME)),
    fade(f3, txt(278, 176, f"{num(int(N_DER))} derived", 13, LW)
         + txt(278, 192, f"in {float(T_DER):.1f} s, on", 13, LW)
         + txt(278, 208, "one machine", 12, MUT)),
    fade(f4, ring(16, 114, 328, 30, LIME, 7)),
    fade(f4, g("move", f4, pill(146, 214, 100, 28, f"{DEPOSIT} USDC", LIME, LIME, G), ";--dy:40px")),
    arrow(196, 212, 196, 150, f4 + 0.5, LIME),
    pop(f5, pill(258, 214, 90, 28, "→ Bob", LIME, LIME, G, 15)),
    caption("a lookup in your own table", f5 + 0.6, y=282),
])

# 10 An address is not an account.
h0, h1 = T(10, "creates nothing", 1.0), T(10, "Until someone creates", 2.5)
h2, h3 = T(10, "storage deposit", 4.5), T(10, "seven hundred fifty", 7.0)
h4, h5 = T(10, "time of writing", 9.0), T(10, "Whoever creates", 10.5)
figs["EmptyAddress"] = "\n".join([
    pop(0.3, chip(110, 6, 140, "worked out", BOB_IN, LIME, LIME)),
    arrow(180, 56, 180, 72, 0.6, MUT, 2),
    out(h2, fade(h0, rect(60, 76, 240, 128, "none", 10, MID, 2, True) + txt(180, 134, "no account here", 15, MUT, weight=600))
        + fade(h1, txt(180, 156, "nothing on chain", 12))),
    fade(h2 + 0.3, box(60, 76, 240, 128, "token account", LW, 14)
         + field(60, 124, 240, "mint", "USDC", LW, 14)
         + field(60, 150, 240, "amount", "0", LW, 14)
         + field(60, 176, 240, "data", f"{LEN} bytes", LW, 14)),
    fade(h3, field(60, 197, 240, "lamports", num(RENT), LIME, 14) + ring(66, 182, 228, 21, LIME, 5)),
    fade(h4, txt(180, 222, "storage deposit, at the time of writing", 12, MUT)),
    up(h5, pill(12, 236, 138, 32, "whoever creates it", stroke=LW)),
    arrow(154, 252, 208, 252, h5 + 0.3, LIME),
    pop(h5 + 0.8, pill(212, 236, 136, 32, f"pays {num(RENT)}", LIME, LIME, G)),
    caption("an address is free, an account is not", h5 + 1.3, y=288),
])

# 11 The walk: Bob's first deposit.
i0, i1 = T(11, "works out", 0.5), T(11, "one transaction", 3.0)
i2, i3 = T(11, "Create the account", 4.5), T(11, "move twenty five", 6.5)
i4, i5 = T(11, "succeed or fail", 8.5), T(11, "watcher sees", 10.5)
i6 = T(11, "credits Bob", 12.0)
figs["FirstDeposit"] = "\n".join([
    box(8, 8, 116, 68, "Bob's wallet", LW, 13),
    out(i3 + 0.5, txt(66, 60, f"{R['bob_before']} USDC", 15, LW, code=True, weight=600)),
    fade(i3 + 0.8, txt(66, 60, f"{R['bob_after']} USDC", 15, LW, code=True, weight=600)),
    fade(i0, txt(180, 38, "same address:", 12) + txt(180, 58, BOB_IN, 14, LIME, code=True, weight=600)),
    out(i2 + 0.4, rect(236, 8, 116, 68, "none", 10, MID, 2, True) + txt(294, 48, "not yet", 13)),
    fade(i2 + 0.7, box(236, 8, 116, 68, BOB_IN, LIME, 13)),
    fade(i2 + 0.7, out(i3 + 0.5, txt(294, 60, "0 USDC", 15, LW, code=True, weight=600))),
    fade(i3 + 0.8, txt(294, 60, f"{DEPOSIT} USDC", 15, LIME, code=True, weight=600)),
    up(i1, rect(30, 88, 300, 100, P, 10, LW) + txt(180, 108, "one transaction", 13, LW, weight=600)),
    fade(i2, rect(42, 118, 276, 28, G, 7, MID) + txt(54, 137, "1. create account if missing", 13, LW, anchor="start")),
    fade(i3, rect(42, 152, 276, 28, G, 7, MID) + txt(54, 171, f"2. transfer {DEPOSIT} USDC", 13, LW, anchor="start")),
    fade(i4, ring(30, 88, 300, 100, LIME, 10) + txt(180, 206, "both happen, or neither", 13, LIME, weight=600)),
    up(i5, rect(30, 218, 300, 50, P, 10, LW) + txt(46, 240, "watcher index", 12, MUT, anchor="start")
       + txt(46, 258, f"{BOB_IN} is Bob", 14, LW, anchor="start", code=True)),
    pop(i6, pill(208, 228, 110, 30, f"✓ +{DEPOSIT} Bob", LIME, LIME, G)),
    caption("credited once it is finalized", i6 + 0.6, y=288),
])

# 12 Withdrawals: the destination is a token account.
j0, j1 = T(12, "Alice withdraws", 0.8), T(12, "wallet address", 2.5)
j2, j3 = T(12, "straight to it fails", 5.0), T(12, "No tokens are lost", 7.0)
j4, j5 = T(12, "derive Alices", 8.5), T(12, "create it if missing", 10.0)
j6 = T(12, "send the USDC there", 11.5)
HOT0, HOT1 = R["hot_before"], R["hot_after"]
figs["WithdrawAccount"] = "\n".join([
    box(8, 98, 138, 76, "hot wallet's USDC", LW, 12),
    out(j6 + 0.5, txt(77, 154, num(HOT0), 20, LW, code=True, weight=600)),
    fade(j6 + 0.8, txt(77, 154, num(HOT1), 20, LW, code=True, weight=600)),
    up(j0, pill(8, 10, 138, 30, f"Alice: withdraw {R['withdrawal']}", stroke=LW)),
    up(j1, box(218, 10, 134, 76, "Alice's wallet", CORAL, 13) + txt(285, 58, "address only,", 12) + txt(285, 74, "no token data", 12)),
    arrow(116, 94, 214, 52, j1 + 0.6, CORAL),
    pop(j2, g("shake", j2, txt(160, 62, "✗", 24, CORAL, weight=600))),
    fade(j2 + 0.3, txt(285, 106, "✗ transfer fails", 13, CORAL, weight=600)),
    fade(j3, txt(285, 123, "no tokens lost", 12, MUT)),
    fade(j4, rect(218, 172, 134, 78, "none", 10, LIME, 2, True) + txt(285, 194, ALICE_OUT, 14, LIME, code=True, weight=600)
         + txt(285, 214, "Alice's account", 12)),
    fade(j5, rect(218, 172, 134, 78, "none", 10, LIME, 2) + txt(285, 164, "create if missing", 12, LIME)),
    arrow(116, 178, 214, 214, j6, LIME, 3),
    pop(j6 + 0.7, txt(285, 241, f"✓ {R['withdrawal']} USDC", 15, LIME, weight=600)),
    caption("pay the token account, not the wallet", j6 + 1.2, y=282),
])

# 13 Watch out: an owner can have more than one token account.
k0, k1 = T(13, "several token accounts", 1.0), T(13, "Money sent", 3.5)
k2, k3 = T(13, "never touches", 5.0), T(13, "read the owner", 7.0)
k4 = T(13, "found ten more", 10.0)
figs["SecondAccount"] = "\n".join([
    pill(90, 8, 180, 32, f"owner {BOB_DEP}", stroke=LW),
    drawn("M140 42 L92 66", 0.5, LW, 2),
    drawn("M220 42 L268 66", k0, LW, 2),
    box(12, 70, 160, 92, BOB_IN, LIME, 14) + txt(92, 116, "in your index", 12)
    + txt(92, 146, f"{R['by_address']} USDC", 17, LIME, code=True, weight=600),
    up(k0, box(188, 70, 160, 92, SIDE, CORAL, 14) + txt(268, 116, "not in your index", 12)),
    pop(k1, txt(268, 146, f"{R['side']} USDC", 17, CORAL, code=True, weight=600)),
    up(k2, rect(12, 178, 336, 36, P, 8, CORAL) + txt(26, 201, "watch by address", 13, LW, anchor="start")
       + txt(334, 201, f"sees {R['by_address']} ✗", 14, CORAL, anchor="end", weight=600)),
    up(k3, rect(12, 224, 336, 36, P, 8, LIME) + txt(26, 247, "match owner and mint", 13, LW, anchor="start")),
    pop(k4, txt(334, 247, f"sees {R['by_owner']} ✓", 14, LIME, anchor="end", weight=600)),
    caption("check the owner and mint too", k4 + 0.6, y=287),
])

# 14 Watch out: paying to create accounts can be farmed.
n0, n1 = T(14, "belongs to the recipient", 0.3), T(14, "close it and keep", 3.0)
n2, n3 = T(14, "Say your exchange", 5.0), T(14, "Mallory withdraws", 7.0)
n4, n5 = T(14, "moves the money", 8.5), T(14, "closes the account", 10.0)
n6, n7 = T(14, "and repeats", 11.5), T(14, "never pay", 13.0)
ROUNDS = R["rounds"]
figs["FarmedDeposit"] = "\n".join([
    pill(8, 8, 116, 34, "exchange", stroke=LW),
    pill(236, 8, 116, 34, "Mallory", CORAL, CORAL, INK),
    out(n5 + 0.6, box(106, 66, 148, 96, "new account", LW, 13)
        + txt(180, 110, "owner: Mallory", 13, CORAL, weight=600)
        + fade(n2 + 0.5, txt(180, 132, f"deposit {num(RENT)}", 13, LIME, code=True))
        + fade(n3, out(n4 + 0.4, txt(180, 153, "1 USDC", 13, LW, code=True, weight=600)))
        + fade(n4 + 0.7, txt(180, 153, "0 USDC", 13, LW, code=True, weight=600))),
    out(n5 + 0.6, fade(n0, ring(106, 66, 148, 96, CORAL, 10))),
    fade(n5 + 0.9, rect(106, 66, 148, 96, "none", 10, MID, 2, True) + txt(180, 120, "closed", 15, MUT, weight=600)),
    arrow(66, 46, 108, 82, n2, LIME),
    fade(n2 + 0.3, txt(52, 82, "pays", 13, LIME, weight=600)),
    arrow(254, 82, 296, 46, n5, CORAL),
    fade(n5 + 0.4, txt(310, 82, "deposit", 13, CORAL, weight=600)),
    fade(n1, swap(n6 + 0.9, txt(180, 184, "its owner can close it", 13, LW),
                  txt(180, 184, f"toy run, {ROUNDS} rounds, in lamports", 13, MUT))),
    "".join(pop(n6 + 0.4 * i, pill(98 + i * 58, 194, 48, 26, f"#{i + 1}", G, CORAL, CORAL)) for i in range(ROUNDS)),
    fade(n6 + 1.2, rect(12, 228, 164, 38, P, 8, CORAL) + txt(94, 244, "exchange paid", 12)
         + txt(94, 261, num(R["farmed"]), 14, CORAL, code=True, weight=600)
         + rect(184, 228, 164, 38, P, 8, CORAL) + txt(266, 244, "Mallory holds", 12)
         + txt(266, 261, num(R["farmed"]), 14, CORAL, code=True, weight=600)),
    caption("no free accounts without a safeguard", n7, y=288),
])

# 15 Watch out: a fee token delivers less than was sent.
p0, p1 = T(15, "takes a fee", 1.5), T(15, "you send one hundred", 3.5)
p2, p3 = T(15, "ninety nine arrive", 5.5), T(15, "extra code", 7.0)
p4, p5 = T(15, "block a transfer", 8.0), T(15, "change in your balance", 9.5)
p6 = T(15, "never the amount sent", 11.0)
W = 300
GW = W * GOT / SENT
figs["FeeSlice"] = "\n".join([
    fade(p0, pill(70, 6, 220, 28, "toy token: 1% transfer fee", stroke=LW)),
    fade(p1, txt(30, 56, f"sent {SENT}", 14, LW, anchor="start", weight=600))
    + fade(p1, g("grow", p1 + 0.2, rect(30, 64, W, 22, LW, 4))),
    fade(p2, txt(30, 108, f"arrives {GOT}", 14, LIME, anchor="start", weight=600))
    + fade(p2, g("grow", p2 + 0.2, rect(30, 116, GW, 22, LIME, 4))),
    pop(p2 + 1.2, rect(30 + GW, 116, W - GW, 22, CORAL, 1) + txt(330, 108, f"{HELD} held back", 13, CORAL, anchor="end", weight=600)),
    up(p3, rect(30, 150, 300, 34, P, 8, MUT) + txt(46, 172, "extra code on each transfer", 13, LW, anchor="start")),
    pop(p4, txt(318, 172, "may block", 13, CORAL, anchor="end", weight=600)),
    up(p5, rect(14, 200, 160, 58, P, 10, LIME) + txt(94, 222, "balance change", 12)
       + txt(94, 248, f"+{GOT} ✓ credit", 16, LIME, weight=600)),
    up(p6, rect(186, 200, 160, 58, P, 10, CORAL) + txt(266, 222, "amount sent", 12)
       + txt(266, 248, f"+{SENT} ✗", 16, CORAL, weight=600)),
    caption("credit what arrived", p6 + 0.7, y=286),
])

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    assert "{" not in svg and "}" not in svg, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print(len(figs), "figures;", "timed from narration" if CARDS else "placeholder timings")
