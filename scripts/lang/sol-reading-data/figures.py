"""Generate the sol-reading-data short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/sol-reading-data/figures.py \
           src/components/shorts/figures/sol-reading-data
Counts, amounts, positions and the scale numbers come from sims/ (the pinned real block,
the labelled toy block, the scale and bookmark models). Animation timings come from the
narration's word timings in public/shorts/sol-reading-data/audio/manifest.json; without
it, placeholders are used.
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
with contextlib.redirect_stdout(io.StringIO()):
    import cursor  # noqa: E402
    import real_block  # noqa: E402
    import scale  # noqa: E402
    import toy_block  # noqa: E402
from _deposits import UNIT, balances, usdc  # noqa: E402

OUT = sys.argv[1]
SLUG = "sol-reading-data"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
TITLES = []
if os.path.exists(YML):
    TITLES = [ln.split("title:", 1)[1].strip().strip('"') for ln in open(YML).read().split("\n") if re.match(r"    title:|  - title:", ln)]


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


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def up(d, inner):
    return g("up", d, inner)


def out(d, inner):
    return g("out", d, inner)


def move(d, dx, dy, inner):
    """Starts offset by (dx, dy), shows from time d and slides to its place."""
    return fade(d, g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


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


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, color, way="right"):
    pts = dict(right="l-8 -5 v10", left="l8 -5 v10", down="l-5 -8 h10", up="l-5 8 h10")[way]
    return f'<path d="M{x:g} {y:g} {pts} z" fill="{color}"/>'


def arrow(x1, y1, x2, y2, d, color=LW, way="right", w=2.5):
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", d, color, w) + fade(d + 0.45, head(x2 + {"right": 6, "left": -6, "down": 0, "up": 0}[way], y2 + {"down": 6, "up": -6}.get(way, 0), color, way))


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, bold(180, y, s, fs, color))


def pill(x, y, w, h, s, stroke=LIME, ink=LW, fs=13, fill=P, code=False, dash=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def cross(x, y, r=8, color=CORAL, w=3.5):
    return line(x - r, y - r, x + r, y + r, color, w) + line(x - r, y + r, x + r, y - r, color, w)


def tick(x, y, color=LIME, w=3.5):
    return f'<path d="M{x - 8:g} {y:g} l6 7 l11 -13" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def slot(x, y, number, w=40, h=40, state="plain"):
    fill, stroke, ink, dash = {"plain": (P, LW, LW, False), "lit": (LIME, LIME, G, False), "empty": (G, MID, MUT, True),
                               "bad": (CORAL, CORAL, INK, False)}[state]
    return rect(x, y, w, h, fill, 7, stroke, 2, dash) + bold(x + w / 2, y + h / 2 + 5, number, 14, ink)


figs = {}

# 1 Cover: ask every address, or read every block.
cov = [bold(180, 24, "ask every address", 15, CORAL)]
cov.append(pill(14, 62, 84, 40, "watcher", LW))
for i in range(5):
    y = 36 + i * 24
    cov.append(line(98, 82, 236, y + 9, CORAL, 2))
    cov.append(rect(238, y, 108, 19, P, 5, LW) + txt(292, y + 14, f"address {i + 1}", 12, LW))
cov.append(bold(180, 182, "or read every block", 15, LIME))
cov.append(pill(14, 206, 84, 40, "watcher", LW))
cov.append(line(100, 226, 150, 226, LIME, 4) + head(158, 226, LIME))
cov.append(rect(162, 194, 184, 66, P, 10, LIME))
for i in range(5):
    x = 172 + i * 34
    cov.append(rect(x, 206, 28, 42, LIME if i in (1, 3) else MID, 5))
cov.append(bold(180, 286, "one read, every user", 15, LIME))
figs["Cover"] = "\n".join(cov)

# 2 Puzzle: one call per address.
a, b = T(2, "wallet address", 0.4), T(2, "USDC token account", 1.6)
c, d = T(2, "asks about each one", 5.5), T(2, "Anything new", 7.0)
e, f = T(2, "twenty thousand", 10.0), T(2, "slow down", 12.5)
h = T(2, "better way", 14.5)
assert scale.addresses == 20000
parts = [pill(10, 100, 82, 44, "watcher", LW)]
for u in range(4):
    y = 26 + u * 52
    parts.append(fade(a + 0.12 * u, txt(214, y + 12, f"user {u + 1}", 12, MUT, "end")))
    parts.append(fade(a + 0.12 * u, pill(222, y - 4, 56, 24, "SOL", LW, LW, 12)))
    parts.append(fade(b + 0.12 * u, pill(284, y - 4, 62, 24, "USDC", LIME, LW, 12)))
ys = [(26 + u * 52 + 8) for u in range(4)]
for i, y in enumerate(ys):
    parts.append(drawn(f"M94 122 L160 {y}", c + 0.2 * i, CORAL, 2))
    parts.append(drawn(f"M94 122 C130 {y + 30} 150 {y + 14} 162 {y + 4}", c + 0.8 + 0.2 * i, CORAL, 1.5))
parts.append(pop(d, bold(52, 84, "anything new?", 12, LW)))
parts.append(up(e, pill(10, 232, 190, 34, f"{scale.addresses:,} addresses", LW, LW, 14)))
parts.append(pop(f, pill(212, 232, 136, 34, "429 slow down", CORAL, INK, 14, CORAL, True)))
parts.append(caption("calls grow with every user", h, LIME, 290))
figs["TooManyCalls"] = "\n".join(parts)

# 4 Ring every flat, or read the list once.
a, b = T(4, "ring every flat", 1.0), T(4, "read today's delivery list", 4.0)
c, d = T(4, "mark your names", 6.0), T(4, "Asking grows", 9.0)
e = T(4, "Reading grows", 11.0)
parts = [bold(88, 20, "ring every flat", 14, LW), bold(268, 20, "read the list once", 14, LW), line(180, 30, 180, 232, MID, 2, True)]
for r in range(3):
    for col in range(3):
        x, y = 22 + col * 50, 40 + r * 44
        parts.append(rect(x, y, 32, 34, P, 4, MID) + f'<circle cx="{x + 25}" cy="{y + 18}" r="2.5" fill="{MUT}"/>')
        n = r * 3 + col
        parts.append(fade(a + 0.22 * n, rect(x, y, 32, 34, "none", 4, CORAL) + txt(x + 14, y + 23, "?", 17, CORAL, weight=600)))
NAMES = ["flat 2", "flat 7", "flat 4", "flat 9", "flat 2", "flat 5"]
MINE = (1, 4)
parts.append(rect(198, 38, 140, 166, LW, 8))
for i, n in enumerate(NAMES):
    y = 62 + i * 26
    if i in MINE:
        parts.append(fade(c + 0.25 * MINE.index(i), rect(206, y - 16, 124, 22, LIME, 4)))
    parts.append(fade(b + 0.18 * i, txt(216, y, f"parcel: {n}", 13, G, "start")))
    if i in MINE:
        parts.append(pop(c + 0.3 + 0.25 * MINE.index(i), tick(314, y - 6, G)))
parts.append(up(d, pill(12, 244, 160, 40, "work: per name", CORAL, LW, 13)))
parts.append(up(e, pill(188, 244, 160, 40, "work: per news", LIME, LW, 13)))
figs["MailRoom"] = "\n".join(parts)

# 5 Address history walks backwards.
a, b = T(5, "transactions that touched", 0.6), T(5, "at most a thousand", 3.0)
c, d = T(5, "page back", 6.0), T(5, "last one you saw", 7.5)
e, f = T(5, "fetch each one", 9.0), T(5, "two thousand five hundred new", 12.0)
h, i_ = T(5, "three calls", 15.0), T(5, "suits only a few", 18.0)
assert (scale.pages, len(scale.new)) == (3, 2500)
# 3,000 signatures shown, newest at the right
X0, W = 20, 320
def xs(age):
    return X0 + W - W * age / 3000


parts = [bold(180, 18, "getSignaturesForAddress", 13, LW, code=True),
         txt(20, 50, "older", 12, MUT, "start"), txt(340, 50, "newest", 12, MUT, "end")]
parts.append(fade(a, rect(X0, 58, W, 30, P, 5, MID)))
for k in range(3):
    x = xs((k + 1) * 1000)
    when = b if k == 0 else c + 0.7 * (k - 1)
    parts.append(move(when, 40, 0, rect(x + 2, 60, W / 3 - 4, 26, MID, 4, LW) + bold(x + W / 6, 78, f"page {k + 1}: {scale.PAGE:,}", 12, LW)))
x_seen = xs(2500)
parts.append(fade(d, line(x_seen, 42, x_seen, 57, LIME, 3) + line(x_seen, 89, x_seen, 99, LIME, 3) + bold(x_seen, 114, "last one seen", 13, LIME)))
parts.append(fade(c, drawn(f"M{xs(100):g} 130 H{xs(2450):g}", c, LW, 2) + head(xs(2500), 130, LW, "left") + txt(xs(900), 148, "before: the oldest so far", 12, MUT)))
parts.append(fade(e, bold(180, 176, "then getTransaction for each", 13, LW, code=True)))
for k in range(10):
    parts.append(pop(e + 0.15 * k, rect(34 + k * 30, 186, 22, 22, P, 4, LW) + bold(45 + k * 30, 202, "tx", 12, LW)))
parts.append(up(f, txt(180, 234, f"{len(scale.new):,} new ones (toy)", 14, MUT)))
parts.append(pop(h, bold(180, 258, f"{scale.pages} + {len(scale.new):,} = {scale.pages + len(scale.new):,} calls", 18, CORAL)))
parts.append(caption("fine for a few accounts", i_, LIME, 288))
figs["WalkBack"] = "\n".join(parts)

# 6 Block by block from a bookmark.
a, b = T(6, "bookmark", 0.6), T(6, "which slots", 3.5)
c, d = T(6, "fetch those blocks", 6.0), T(6, "some slots stay empty", 9.0)
e, f = T(6, "not on the list", 11.0), T(6, "One block holds", 13.0)
h = T(6, "newest format", 16.0)
CHAIN_SLOTS = list(range(100, 107))
have = cursor.get_blocks(100)
assert have == [100, 101, 103, 104, 106]
sx = lambda i: 12 + i * 49
parts = [txt(12, 108, "slot", 12, MUT, "start"), txt(348, 12, "toy slots", 12, MUT, "end")]
for i, n in enumerate(CHAIN_SLOTS):
    parts.append(slot(sx(i), 54, n, 42, 40, "plain" if n in have else "empty"))
    if n not in have:
        parts.append(fade(d, txt(sx(i) + 21, 108, "empty", 12, MUT)))
def done_flag(px):
    """A flag whose pole stands at px, pointing left."""
    return (line(px, 20, px, 52, LIME, 3) + f'<path d="M{px - 1} 20 h-48 l8 9 l-8 9 h48 z" fill="{LIME}"/>'
            + bold(px - 22, 34, "done", 12, G))


# the bookmark starts at slot 100 and follows the blocks as they are read
first_pole, last_pole = sx(0) + 42, sx(6) + 42
parts.append(pop(a, out(c + 2.2, done_flag(first_pole))))
parts.append(move(c + 2.2, first_pole - last_pole, 0, done_flag(last_pole)))
parts.append(up(b, rect(12, 118, 336, 30, P, 8, LW) + bold(180, 138, "getBlocks: " + " ".join(map(str, have)), 13, LW, code=True)))
for k, n in enumerate(have[1:]):
    i = CHAIN_SLOTS.index(n)
    parts.append(fade(c + 0.55 * k, slot(sx(i), 54, n, 42, 40, "lit")))
parts.append(fade(e, bold(180, 166, "skipped slots are not listed", 13, MUT)))
parts.append(up(f, rect(12, 180, 336, 66, P, 10, LIME) + bold(56, 204, "block 103", 13, LIME)))
users = ["Alice", "Bob"] + [f"user {n}" for n in range(3, 7)]
for k, u in enumerate(users):
    x = 100 + (k % 3) * 82
    y = 188 + (k // 3) * 27
    parts.append(fade(f + 0.12 * k, pill(x, y, 76, 23, u, LIME if u == "Bob" else MID, LW, 12)))
parts.append(fade(f + 1.0, bold(56, 232, "one read", 12, LW)))
parts.append(fade(h, bold(180, 276, "maxSupportedTransactionVersion: 1", 12, LIME, code=True)))
figs["BlockByBlock"] = "\n".join(parts)

# 7 Work follows the chain, not the users.
a, b = T(7, "two hundred milliseconds", 2.0), T(7, "at most five", 4.5)
c, d = T(7, "ten users or a million", 6.5), T(7, "two thousand calls", 9.5)
e, f = T(7, "made up", 12.0), T(7, "calls get capped", 13.5)
h, i_ = T(7, "price is size", 17.0), T(7, "one point three", 19.0)
assert (scale.polls, scale.blocks_per_s) == (2000, 5)
BASE, TOP = 188, 62
MAXV = 4000
ys = lambda v: BASE - (BASE - TOP) * v / MAXV
parts = [txt(10, 18, "calls per second", 12, MUT, "start"), line(40, BASE, 350, BASE, MUT, 2)]
for k, users_n in enumerate((1_000, 5_000, 10_000, 20_000)):
    x = 62 + k * 74
    v = users_n * scale.ACCOUNTS_EACH // scale.EVERY_S
    parts.append(txt(x + 18, BASE + 16, f"{users_n // 1000}k users", 12, MUT))
    parts.append(fade(d + 0.25 * k - 0.6, rect(x, ys(v), 36, BASE - ys(v), CORAL, 4) + bold(x + 18, ys(v) - 6, f"{v:,}", 13, CORAL)))
    parts.append(fade(b + 0.2 * k, rect(x - 6, BASE - 5, 48, 5, LIME, 2)))
parts.append(fade(a, pill(186, 6, 164, 26, f"1 slot: about {scale.SLOT_MS} ms", LIME, LW, 12)))
parts.append(fade(b + 0.8, bold(10, 48, f"reading blocks: at most {scale.blocks_per_s}", 13, LIME, "start") + rect(184, 40, 16, 7, LIME, 2)))
parts.append(fade(e, txt(180, 222, f"toy: {scale.ACCOUNTS_EACH} addresses a user, asked every {scale.EVERY_S} s", 12, MUT)))
parts.append(fade(f, drawn(f"M42 {ys(scale.TOY_CALL_LIMIT):g} H350", f, LW, 2) + bold(108, ys(scale.TOY_CALL_LIMIT) - 6, "toy call limit", 12, LW)))
parts.append(up(h, pill(20, 240, 320, 34, "", LIME) + bold(72, 262, "the price:", 13, LW)))
parts.append(pop(i_, bold(212, 262, f"one saved block {real_block.size / 1e6:.1f} MB", 14, LIME)))
figs["ChainPace"] = "\n".join(parts)

# 8 The real block: 338 transactions as squares, in block order.
a, b = T(8, "three hundred", 1.5), T(8, "Nineteen", 4.0)
c, d = T(8, "Fifty eight", 6.5), T(8, "six of those", 8.5)
e, f = T(8, "not thrown away", 10.5), T(8, "error written", 12.0)
txs = real_block.txs
idx = {id(t): n for n, t in enumerate(txs)}
usdc_n = {idx[id(t)] for t in real_block.token}
failed_n = {idx[id(t)] for t in real_block.failed}
assert len(txs) == 26 * 13 and len(usdc_n & failed_n) == 6
xy = lambda n: (18 + (n % 26) * 12.5, 36 + (n // 26) * 12.5)
base = "".join(rect(*xy(n), 9.5, 9.5, MID, 2) for n in range(len(txs)))
rows = []
for r in range(13):
    rows.append(fade(a + 0.08 * r, "".join(rect(*xy(n), 9.5, 9.5, MUT, 2) for n in range(r * 26, r * 26 + 26))))
usd = "".join(rect(*xy(n), 9.5, 9.5, LIME, 2) for n in sorted(usdc_n))
bad = "".join(rect(*xy(n), 9.5, 9.5, CORAL, 2) for n in sorted(failed_n))
ring = "".join(rect(xy(n)[0] - 2, xy(n)[1] - 2, 13.5, 13.5, "none", 3, LW, 2.5) for n in sorted(usdc_n & failed_n))
figs["RealBlock"] = "\n".join([
    txt(180, 22, "one mainnet block, slot 485335160", 13, MUT),
    base, "".join(rows),
    fade(b, usd), fade(c, bad), pop(d, ring),
    fade(a + 0.4, bold(60, 222, f"{len(txs)}", 20, LW) + txt(60, 240, "transactions", 12)),
    fade(b, bold(150, 222, f"{len(usdc_n)}", 20, LIME) + txt(150, 240, "touch USDC", 12)),
    fade(c, bold(236, 222, f"{len(failed_n)}", 20, CORAL) + txt(236, 240, "failed", 12)),
    fade(d, bold(312, 222, f"{len(usdc_n & failed_n)}", 20, LW) + txt(312, 240, "both", 12)),
    fade(e, bold(180, 266, "failed ones stay in the block", 14, LW)),
    pop(f, pill(100, 270, 160, 26, 'err: "Custom": 1', CORAL, INK, 12, CORAL, True)),
])

# 9 A failed transfer still pays a fee.
a, b = T(9, "tries to send", 1.0), T(9, "holds only ten", 3.0)
c, d = T(9, "fails", 4.5), T(9, "lands in a block", 7.0)
e, f = T(9, "pays the fee", 8.5), T(9, "fifty eight", 10.0)
h, i_ = T(9, "credit Bob", 15.0), T(9, "Check the error", 16.5)
fail = toy_block.failed
assert toy_block.changes(fail) == {"BobOwnUSDC": 0} and fail["instruction"][2] == 25 and toy_block.FEE == 5000
figs["FailedFee"] = "\n".join([
    txt(10, 16, "toy example", 12, MUT, "start"),
    up(a, rect(72, 20, 216, 42, P, 10, LW) + bold(180, 38, "transfer 25 USDC", 14, LW, code=True) + txt(180, 55, "Bob to the exchange", 12)),
    rect(12, 96, 150, 60, P, 10, MID) + txt(87, 115, "Bob's USDC", 12) + bold(87, 142, "10", 22, LW),
    rect(198, 96, 150, 60, P, 10, MID) + txt(273, 115, "exchange USDC", 12) + bold(273, 142, "0", 22, LW),
    fade(b, rect(12, 96, 150, 60, "none", 10, CORAL, 2.5)),
    arrow(166, 123, 188, 123, a + 0.8),
    pop(c, pill(94, 66, 172, 26, "error: not enough", CORAL, INK, 13, CORAL)),
    fade(c + 0.5, bold(87, 172, "still 10", 13, MUT) + bold(273, 172, "still 0", 13, MUT) + cross(178, 123, 9)),
    up(d, rect(12, 184, 336, 46, P, 10, CORAL) + bold(96, 212, "in a block ✓", 14, LW)),
    pop(e, bold(256, 212, f"fee: -{toy_block.FEE:,} lamports", 13, CORAL)),
    fade(f, txt(180, 250, f"saved block: {len(real_block.failed)} of {len(real_block.failed)} paid, 0 token balances moved", 12, MUT)),
    fade(h, out(i_, bold(180, 276, "instruction reader: +25 to Bob", 14, CORAL))),
    fade(i_ + 0.35, bold(180, 276, "check err first, then count", 15, LIME)),
])

# 10 Believe the balances.
a, b = T(10, "token balances before", 1.0), T(10, "after it ran", 2.5)
c, d = T(10, "Each entry gives", 4.0), T(10, "after minus before", 9.0)
e, f = T(10, "net change", 11.0), T(10, "Some tokens take", 15.0)
h = T(10, "really arrived", 18.0)
good = toy_block.block["transactions"][0]
pre, post = balances(good, "pre"), balances(good, "post")
assert [pre[1], post[1], pre[2], post[2]] == [100 * UNIT, 60 * UNIT, 100 * UNIT, 140 * UNIT]
parts = [txt(10, 16, "toy example", 12, MUT, "start"), bold(176, 36, "before", 13, LW), bold(248, 36, "after", 13, LW), bold(322, 36, "change", 13, LIME)]
for k, (name, i) in enumerate((("Alice's account", 1), ("deposit account", 2))):
    y = 48 + k * 46
    parts.append(rect(10, y, 340, 38, P, 8, MID) + txt(20, y + 24, name, 13, LW, "start"))
    parts.append(fade(a + 0.3 * k, bold(176, y + 25, usdc(pre[i]), 16, LW)))
    parts.append(fade(b + 0.3 * k, bold(248, y + 25, usdc(post[i]), 16, LW)))
    diff = post[i] - pre[i]
    parts.append(pop(d + 0.4 * k, bold(322, y + 25, ("+" if diff > 0 else "-") + usdc(abs(diff)), 17, LIME if diff > 0 else CORAL)))
for k, (label, stroke) in enumerate((("account", LW), ("mint", LW), ("amount", LW), ("owner?", MID))):
    parts.append(fade(c + 0.6 * k, pill(10 + k * 86, 148, 80, 28, label, stroke, LW, 13)))
parts.append(fade(e, bold(180, 202, "one net number per account", 14, LIME)))
parts.append(fade(e + 0.6, txt(180, 220, "however many transfers happened inside", 12)))
parts.append(up(f, rect(10, 234, 340, 56, P, 10, LW) + txt(70, 258, "fee token", 13, MUT) + bold(180, 258, f"sent {toy_block.SENT}", 14, LW)))
parts.append(pop(h, bold(286, 258, f"arrived {toy_block.ARRIVED}", 14, LIME) + txt(180, 280, "the balance says what arrived", 12)))
figs["BeforeAfter"] = "\n".join(parts)

# 11 A new account has no before.
a, b = T(11, "create the token account", 1.5), T(11, "did not exist", 4.0)
c, d = T(11, "only in the after list", 6.0), T(11, "holding twenty", 7.5)
e, f = T(11, "missing before", 9.0), T(11, "demands both", 11.5)
new = toy_block.block["transactions"][2]
pre, post = balances(new, "pre"), balances(new, "post")
assert 2 not in pre and post[2] == 20 * UNIT and (pre[1], post[1]) == (50 * UNIT, 30 * UNIT)
figs["NewAccount"] = "\n".join([
    txt(10, 16, "toy example", 12, MUT, "start"),
    bold(92, 40, "preTokenBalances", 13, LW, code=True), bold(268, 40, "postTokenBalances", 13, LW, code=True),
    rect(12, 50, 160, 36, P, 8, MID) + txt(24, 73, "sender", 13, LW, "start") + bold(152, 74, usdc(pre[1]), 16, LW),
    rect(188, 50, 160, 36, P, 8, MID) + txt(200, 73, "sender", 13, LW, "start") + bold(328, 74, usdc(post[1]), 16, LW),
    fade(b, rect(12, 98, 160, 36, G, 8, CORAL, 2, True) + bold(92, 121, "no entry at all", 13, CORAL)),
    pop(a, rect(188, 98, 160, 36, P, 8, LIME) + txt(200, 121, "Bob", 13, LW, "start")),
    fade(c, rect(185, 95, 166, 42, "none", 10, LIME, 2.5)),
    fade(d, bold(328, 122, usdc(post[2]), 16, LIME)),
    up(e, pill(30, 154, 300, 36, "missing before = 0", LIME, G, 15, LIME)),
    fade(e + 0.5, bold(180, 214, "20 - 0 = +20 USDC", 17, LIME, code=True)),
    up(f, rect(12, 228, 336, 46, P, 10, CORAL, 2, True) + bold(180, 248, "needs both entries: skipped", 13, CORAL) + txt(180, 266, "Bob's first deposit is lost", 12, LW)),
])

# 12 Positions count the whole list.
a, b = T(12, "by position", 1.0), T(12, "lookup table", 4.0)
c, d = T(12, "listed apart", 6.5), T(12, "position twenty five", 9.0)
e, f = T(12, "listed only twenty one", 11.5), T(12, "parsed form", 13.5)
POS, STATIC, ALL = real_block.past[0]
assert (POS, STATIC, ALL) == (25, 21, 39)
cell = lambda n: (10 + (n % 13) * 26.2, 64 + (n // 13) * 40)
parts = [fade(a, pill(60, 10, 240, 30, f"balance entry: position {POS}", LIME, LW, 13))]
for n in range(ALL):
    x, y = cell(n)
    if n < STATIC:
        parts.append(rect(x, y, 23, 28, P, 5, LW) + txt(x + 11.5, y + 19, n, 12, LW))
    else:
        parts.append(out(f, rect(x, y, 23, 28, G, 5, MID, 2, True)))
        parts.append(fade(b + 0.03 * (n - STATIC), rect(x, y, 23, 28, "none", 5, MUT, 1.5, True)))
        parts.append(fade(f + 0.05 * (n - STATIC), rect(x, y, 23, 28, P, 5, LIME) + txt(x + 11.5, y + 19, n, 12, LIME)))
x, y = cell(POS)
parts.append(fade(d, rect(x - 3, y - 3, 29, 34, "none", 7, CORAL, 3)))
parts.append(fade(c, txt(180, 196, "0 to 20: in the message. 21 on: lookup table", 12, MUT)))
parts.append(up(e, pill(30, 208, 300, 32, f"message lists {STATIC} keys, 0 to {STATIC - 1}", CORAL, LW, 13)))
parts.append(up(f + 0.4, pill(30, 248, 300, 32, f"parsed form lists all {ALL}", LIME, LIME, 14)))
figs["FullList"] = "\n".join(parts)

# 13 Let the node push.
a, b = T(13, "only settled data", 1.0), T(13, "refuse processed", 4.0)
c, d = T(13, "Geyser plugin", 9.0), T(13, "hands out transactions", 11.0)
e = T(13, "only those", 14.0)
parts = [fade(a, pill(10, 14, 170, 34, "read blocks", LW, LW, 14) + bold(262, 36, "finalized only", 13, LIME)),
         fade(b, pill(196, 56, 150, 28, "processed", CORAL, MUT, 13, G, dash=True) + cross(206, 70, 6)),
         up(c, rect(10, 112, 118, 120, P, 12, LW) + bold(69, 134, "validator", 14, LW) + pill(22, 174, 94, 44, "Geyser", LIME, LIME, 14)),
         pill(262, 150, 88, 56, "watcher", LW) if False else "",
         fade(c + 0.4, pill(262, 140, 88, 56, "watcher", LW))]
# transactions flow through a filter; only the ones using a watched account pass
parts.append(fade(e, line(196, 112, 196, 232, LIME, 4) + bold(196, 250, "filter: your", 12, LIME) + bold(196, 265, "token accounts", 12, LIME)))
for k, mine in enumerate((False, True, False, True, False)):
    y = 122 + k * 24
    box = rect(150, y - 9, 34, 18, LIME if mine else MUT, 4) + bold(167, y + 4, "tx", 12, G)
    parts.append(move(d + 0.3 * k, -34, 0, box if mine else out(e + 0.4, box)))
    if mine:
        parts.append(arrow(208, y, 252, 168, e + 0.5 + 0.1 * k, LIME, "right", 2))
parts.append(fade(d, bold(180, 100, "pushed as it happens", 13, LW)))
parts.append(caption("early news for the pending label", e + 1.2, LIME, 290))
figs["PushStream"] = "\n".join(parts)

# 14 Stream for speed, blocks for truth.
a, b = T(14, "connection can drop", 0.8), T(14, "recent window", 3.0)
c, d = T(14, "still be skipped", 5.0), T(14, "show pending", 7.0)
e, f = T(14, "block reader credit", 8.5), T(14, "from your bookmark", 10.5)
h = T(14, "loses nothing", 12.0)
SL = list(range(101, 109))
px = lambda i: 26 + i * 44
parts = [bold(10, 30, "stream (processed)", 13, LW, "start"), bold(10, 150, "block reader (finalized)", 13, LIME, "start"),
         txt(10, 12, "toy slots", 12, MUT, "start")]
parts.append(line(10, 66, 350, 66, MID, 2) + line(10, 186, 350, 186, MID, 2))
for i, n in enumerate(SL):
    lost = i in (3, 4)
    if not lost:
        parts.append(fade(0.3 + 0.15 * i if i < 3 else a + 0.5 + 0.2 * (i - 5), f'<circle cx="{px(i) + 12}" cy="66" r="10" fill="{LW}"/>'))
    parts.append(txt(px(i) + 12, 99, n, 12, MUT))
parts.append(pop(a, rect(px(3) - 4, 50, 76, 32, G, 8, CORAL, 2, True) + bold(px(3) + 34, 71, "dropped", 13, CORAL)))
parts.append(fade(b, txt(180, 119, "replay covers only a recent window", 12, MUT)))
parts.append(up(d, pill(232, 10, 118, 28, "show pending", LW, LW, 12, P, dash=True)))
parts.append(up(e, pill(250, 130, 100, 28, "credit", LIME, G, 13, LIME)))
for i, n in enumerate(SL):
    parts.append(pop(f + 0.2 * i, rect(px(i) + 2, 176, 20, 20, LIME, 4)))
    parts.append(txt(px(i) + 12, 214, n, 12, MUT))
parts.append(fade(h, rect(px(3) - 2, 170, 72, 32, "none", 8, LW, 2.5)))
parts.append(pop(h + 0.3, bold(180, 244, "the gap slots are read anyway", 14, LW)))
parts.append(caption("while your node keeps those blocks", h + 1.0, MUT, 270, 13))
figs["StreamGap"] = "\n".join(parts)

# 15 Follow Bob's deposit through the adapter.
a, b = T(15, "same interface", 1.0), T(15, "The stream reports", 5.0)
c, d = T(15, "shows pending", 7.0), T(15, "block reader reaches", 9.0)
e, f = T(15, "no error", 11.0), T(15, "goes from nothing", 12.5)
h, i_ = T(15, "credits Bob", 14.5), T(15, "token logs", 17.0)
assert ("sigBob", "account") in cursor.run("one_transaction", 103)[0]
figs["FollowDeposit"] = "\n".join([
    up(a, rect(10, 8, 340, 40, P, 10, LW) + bold(180, 33, "next block · deposits · how final", 13, LW, code=True)),
    pill(10, 68, 96, 40, "stream", LW), pill(10, 144, 96, 40, "blocks", LIME),
    fade(b, txt(58, 126, "processed", 12, LW)),
    arrow(110, 88, 188, 88, b + 0.2),
    pill(194, 68, 156, 116, "", MID),
    txt(272, 90, "Bob's deposit row", 12),
    fade(c, out(h, pill(206, 100, 132, 28, "pending", LW, LW, 13, G, dash=True))),
    fade(h + 0.3, pill(206, 100, 132, 28, "credited ✓", LIME, G, 13, LIME)),
    fade(h + 0.3, bold(272, 150, "final, slot 103", 13, LIME)),
    fade(d, txt(58, 202, "slot 103", 12, LIME)),
    arrow(110, 164, 188, 164, d + 0.2, LIME),
    pop(e, bold(150, 154, "err: none", 12, LIME)),
    rect(10, 214, 340, 38, P, 10, MID) + txt(24, 238, "Bob's token account", 13, LW, "start"),
    txt(350, 62, "toy slot", 12, MUT, "end"),
    fade(f, out(f + 0.9, txt(286, 238, "none", 14, MUT, weight=600))),
    pop(f + 1.2, bold(286, 239, "+20 USDC", 17, LIME)),
    fade(i_, txt(180, 270, "Ethereum adapter: token logs", 13, MUT)),
    fade(i_ + 0.8, bold(180, 290, "Solana adapter: before and after", 14, LIME)),
])

# 16 Move the bookmark last.
a, b = T(16, "bookmark first", 0.6), T(16, "never read again", 3.0)
c, d = T(16, "never noticed", 5.5), T(16, "one database transaction", 8.0)
e, f = T(16, "see a slot twice", 11.0), T(16, "signature and token account", 12.5)
h = T(16, "do nothing", 14.5)
first = cursor.run("bookmark_first", 103)
whole = cursor.run("one_transaction", 103)
assert ("sigBob", "account") not in first[0] and ("sigBob", "account") in whole[0] and whole[1] == 1
TS = [100, 101, 103, 104]
tx_ = lambda i: 60 + i * 72


def flag(x, color=LIME):
    return line(x, 46, x, 70, color, 3) + f'<path d="M{x} 46 h22 l-5 6 l5 6 h-22 z" fill="{color}"/>'


parts = [bold(10, 20, "bookmark first", 14, CORAL, "start"), txt(350, 20, "toy slots", 12, MUT, "end")]
for i, n in enumerate(TS):
    parts.append(slot(tx_(i), 70, n, 44, 34, "lit" if n == 103 else "plain"))
parts.append(fade(a, out(a + 1.0, flag(tx_(1) + 4, LIME))))
parts.append(move(a + 1.0, -144, 0, flag(tx_(3) + 4, CORAL)))
parts.append(pop(b, bold(tx_(2) + 22, 46, "crash!", 14, CORAL)))
parts.append(fade(b + 0.6, txt(tx_(3) + 22, 122, "restart here", 12, CORAL)))
parts.append(fade(c, txt(tx_(2) + 22, 122, "Bob: lost", 13, CORAL, weight=600)))
parts.append(fade(d, bold(10, 156, "one transaction", 14, LIME, "start")))
parts.append(up(d + 0.3, rect(10, 166, 340, 62, P, 10, LIME) + pill(22, 182, 150, 30, "deposit row", LW, LW, 13) + pill(188, 182, 150, 30, "bookmark 103", LIME, LW, 13)))
parts.append(fade(e, txt(180, 248, "read slot 103 again after a restart", 13, LW)))
parts.append(up(f, pill(30, 256, 300, 32, "key: signature + token account", LIME, LIME, 13, P, True)))
parts.append(pop(h, bold(180, 154, "repeat changes nothing", 12, LIME, "start")))
figs["BookmarkLast"] = "\n".join(parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = "\n".join(line_ for line_ in body.split("\n") if line_.strip())
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(body + "\n")
print("wrote", len(figs), "figures to", OUT)
