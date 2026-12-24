"""Generate the sol-accounts short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/sol-accounts/figures.py \
           src/components/shorts/figures/sol-accounts
Balances, rent figures and address prefixes come from sims/. Animation timings come
from the narration's word timings in public/shorts/sol-accounts/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import _accounts as sim  # noqa: E402

OUT = sys.argv[1]
SLUG = "sol-accounts"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- numbers from the sims ----------
BEFORE = sim.start()
AFTER = sim.transfer(BEFORE, sim.ALICE_ATA, sim.DEPOSIT_ATA, 40 * sim.UNIT)
A0, A1 = (sim.amount(x, sim.ALICE_ATA) // sim.UNIT for x in (BEFORE, AFTER))
D0, D1 = (sim.amount(x, sim.DEPOSIT_ATA) // sim.UNIT for x in (BEFORE, AFTER))
SENT = D1 - D0
assert (A0, A1, D0, D1) == (100, 60, 0, 40) and AFTER[sim.DEPOSIT] == BEFORE[sim.DEPOSIT]
LAMPORTS = BEFORE[sim.DEPOSIT].lamports
SOL = f"{LAMPORTS / sim.LAMPORTS_PER_SOL:g} SOL"
TOKEN_LEN, TOKEN_RENT, WALLET_RENT = sim.TOKEN_LEN, sim.minimum_balance(sim.TOKEN_LEN), sim.minimum_balance(0)
RATE = sim.RATE
STEPS = [int(x) for x in open(os.path.join(HERE, "sims", "rent.out")).read().split("steps ")[1].split()]
assert STEPS[3] == RATE


def short(key):
    return str(key)[:4] + "…"


DEP, DATA_ACC, ALICE_ACC = short(sim.DEPOSIT), short(sim.DEPOSIT_ATA), short(sim.ALICE_ATA)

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


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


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


def ring(x, y, w, h, color=LIME, rx=6):
    return rect(x, y, w, h, "none", rx, color, 3)


def box(x, y, w, h, title, stroke=LW, title_fs=13, title_fill=LW):
    """An account box: a panel with a heading line."""
    return (rect(x, y, w, h, P, 10, stroke)
            + txt(x + w / 2, y + 19, title, title_fs, title_fill, weight=600)
            + line(x + 8, y + 27, x + w - 8, y + 27))


def field(x, y, w, name, value, ink=LW, vfs=13, code=True):
    """One field of an account: name on the left, value on the right."""
    return (txt(x + 10, y, name, 13, MUT, anchor="start")
            + txt(x + w - 10, y, value, vfs, ink, anchor="end", code=code, weight=600))


def num(n):
    return f"{n:,}"


figs = {}

# 1 Cover: every kind of thing is a box.
def tile(x, y, addr, what, sub, fill=P, ink=LW, sub_ink=MUT):
    return (rect(x, y, 158, 92, fill, 12, LIME)
            + txt(x + 79, y + 22, addr, 13, sub_ink, code=True)
            + line(x + 14, y + 31, x + 144, y + 31, sub_ink, 1)
            + txt(x + 79, y + 57, what, 17, ink, weight=600)
            + txt(x + 79, y + 78, sub, 13, sub_ink))


figs["Cover"] = "\n".join([
    g("pop", 0.1, tile(14, 26, DEP, "wallet", "holds SOL")),
    g("pop", 0.4, tile(188, 26, short(sim.TOKEN), "program", "holds code")),
    g("pop", 0.7, tile(14, 134, short(sim.USDC_MINT), "token type", "USDC")),
    g("pop", 1.0, tile(188, 134, DATA_ACC, "token balance", f"{D1} USDC", fill=LIME, ink=G, sub_ink=G)),
    caption("every one of them is an account", 1.5, y=264, fs=15),
])

# 2 The hook: paid, but the watcher sees nothing.
h0, h1 = T(2, "Alice sends forty", 1.0), T(2, "chain says it worked", 3.0)
h2, h3 = T(2, "exchange's watcher", 4.5), T(2, "again and again", 6.0)
h4, h5 = T(2, "never changes", 8.0), T(2, "where did the", 10.0)
polls = []
for i, t in enumerate((h2 + 0.5, h3, h3 + 0.9)):
    y = 138 + i * 34
    polls.append(up(t, rect(16, y, 328, 28, P, 7, MID) + txt(30, y + 19, f"ask {i + 1}: balance?", 13, MUT, anchor="start")
                    + txt(330, y + 19, SOL, 14, LW, anchor="end", code=True, weight=600)))
figs["PaidButUnseen"] = "\n".join([
    pill(14, 18, 76, 40, "Alice"),
    box(222, 8, 128, 66, "deposit address", title_fs=12) + txt(286, 56, DEP, 14, MUT, code=True),
    arrow(94, 38, 217, 38, h0, LIME, 3),
    fade(h0, g("move", h0, pill(114, 8, 84, 24, f"{SENT} USDC", LIME, LIME, G), ";--dx:-60px")),
    pop(h1, txt(156, 63, "✓ success", 14, LIME, weight=600)),
    up(h2, pill(16, 92, 328, 32, "exchange watcher", stroke=LW)),
    "".join(polls),
    pop(h4, ring(256, 207, 82, 25, CORAL)),
    fade(h4 + 0.3, txt(180, 260, "the number never moves", 14, CORAL, weight=600)),
    caption(f"so where are the {SENT} USDC?", h5, LW, y=288, fs=15),
])

# 4 The general idea: stateless services, rows with one writer.
i0, i1 = T(4, "Picture a web", 0.3), T(4, "keeps nothing in memory", 1.6)
i2, i3 = T(4, "sits in rows", 3.5), T(4, "Each row names", 5.5)
i5, i6 = T(4, "Programs are the", 10.0), T(4, "accounts are the", 11.5)
ROWS = [(130, "invoice 7", "billing", "account 1", "program A"),
        (168, "invoice 8", "billing", "account 2", "program A"),
        (206, "user 3", "login", "account 3", "program B")]
rows = []
for k, (y, name, owner, acc, prog) in enumerate(ROWS):
    rows.append(up(i2 + 0.25 * k, rect(28, y, 304, 32, G, 7, MID)))
    rows.append(fade(i2 + 0.25 * k, swap(i6, txt(44, y + 21, name, 14, LW, anchor="start", weight=600),
                                        txt(44, y + 21, acc, 14, LW, anchor="start", weight=600))))
    rows.append(fade(i3 + 0.25 * k, swap(i6, txt(316, y + 21, f"writer: {owner}", 13, LIME, anchor="end"),
                                        txt(316, y + 21, f"writer: {prog}", 13, LIME, anchor="end"))))
figs["StatelessCode"] = "\n".join([
    g("pop", i0, rect(30, 14, 138, 52, P, 10, LW)), fade(i0, swap(i5, txt(99, 37, "billing service", 14, LW, weight=600), txt(99, 37, "program A", 14, LW, weight=600))),
    g("pop", i0 + 0.2, rect(192, 14, 138, 52, P, 10, LW)), fade(i0 + 0.2, swap(i5, txt(261, 37, "login service", 14, LW, weight=600), txt(261, 37, "program B", 14, LW, weight=600))),
    fade(i1, txt(99, 56, "no memory", 12) + txt(261, 56, "no memory", 12)),
    fade(i2, rect(16, 92, 328, 160, P, 12, MID)),
    fade(i2, swap(i6, txt(180, 116, "the store: rows", 13, MUT, weight=600), txt(180, 116, "the chain: accounts", 13, MUT, weight=600))),
    "".join(rows),
    arrow(70, 68, 70, 90, i3, LIME), arrow(290, 68, 290, 90, i3 + 0.3, LIME),
    caption("code keeps no state, rows do", i6 + 0.6, y=282),
])

# 5 Everything is an account: one table.
e0, e1 = T(5, "one big table", 0.5), T(5, "thirty two byte address", 2.0)
e2, e3 = T(5, "wallet is an account", 4.0), T(5, "A program is", 5.5)
e4, e5 = T(5, "token's balance", 7.0), T(5, "Only the job", 9.0)
e6, e7 = T(5, "accounts holding money", 1.0), T(5, "puts everything in", 2.0)


def entry(y, addr, job, d):
    return up(d, rect(14, y, 110, 40, P, 8, MID) + txt(69, y + 25, addr, 14, LW, code=True)
              + line(128, y + 20, 156, y + 20, MUT) + head(160, y + 20, "r", MUT)
              + rect(166, y, 180, 40, P, 8, LW) + txt(256, y + 25, job, 14, LW, weight=600))


figs["AllAccounts"] = "\n".join([
    # empty slots from the start, so the table is there before its rows are named
    "".join(rect(14, y, 110, 40, P, 8) + rect(166, y, 180, 40, P, 8) for y in (54, 104, 154)),
    fade(e0, txt(69, 24, "address", 14, LIME, weight=600) + txt(256, 24, "account", 14, LIME, weight=600)),
    fade(e1, txt(69, 41, f"{len(bytes(sim.DEPOSIT))} bytes", 12)),
    during(e6, e2, txt(69, 79, "address", 13) + txt(256, 79, "money", 15, LIME, weight=600)),
    during(e7, e3, txt(69, 129, "address", 13) + txt(256, 129, "code", 15, LIME, weight=600)),
    during(e7 + 0.3, e4, txt(69, 179, "address", 13) + txt(256, 179, "data", 15, LIME, weight=600)),
    entry(54, DEP, "a wallet", e2),
    entry(104, short(sim.TOKEN), "a program", e3),
    entry(154, DATA_ACC, "a token balance", e4),
    fade(e4 + 0.6, txt(180, 220, "… and every other piece of state", 13)),
    fade(e5, ring(166, 54, 180, 40) + ring(166, 104, 180, 40) + ring(166, 154, 180, 40)),
    caption("same kind of box, different job", e5 + 0.4, y=262, fs=15),
])

# 6 The fields: the deposit's token account, field by field.
f1, f2 = T(6, "Lamports are", 1.5), T(6, "Data is", 4.0)
f3, f4 = T(6, "The owner is", 6.0), T(6, "And an executable", 8.5)
f5 = T(6, "A fifth field", 11.0)


def frow(y, name, value, note, d):
    return (rect(30, y, 300, 40, G, 8, MID)
            + fade(d, ring(30, y, 300, 40) + txt(42, y + 18, name, 14, LIME, anchor="start", code=True, weight=600)
                   + txt(42, y + 34, note, 12, MUT, anchor="start")
                   + txt(318, y + 25, value, 14, LW, anchor="end", code=True, weight=600)))


figs["FourFields"] = "\n".join([
    rect(18, 12, 324, 244, P, 14, LW),
    txt(180, 33, f"one account   {DATA_ACC}", 14, LW, weight=600),
    frow(44, "lamports", num(TOKEN_RENT), "money, in tiny units of SOL", f1),
    frow(88, "data", f"{TOKEN_LEN} bytes", "a block of bytes", f2),
    frow(132, "owner", "Token program", "who may change it", f3),
    frow(176, "executable", "false", "is it a program?", f4),
    fade(f5, rect(30, 222, 300, 26, "none", 6, MID, 2, True) + txt(180, 240, "rent_epoch: deprecated", 13, MUT, code=True)),
    caption("four fields to know", f4 + 0.8, y=282),
])

# 7 Programs hold no data of their own.
p0, p1 = T(7, "A program is", 0.3), T(7, "carries code", 2.0)
p2, p3 = T(7, "handed other accounts", 4.0), T(7, "lists them up", 7.0)
p4, p5 = T(7, "Ethereum token contract", 9.0), T(7, "program stores none", 11.5)


def mini(x, who, val, d):
    return up(d, rect(x, 138, 86, 56, P, 8, LW) + txt(x + 43, 160, who, 12) + txt(x + 43, 182, val, 14, LW, code=True, weight=600))


figs["NoStorage"] = "\n".join([
    fade(p0, txt(103, 20, "Solana", 14, LIME, weight=600)),
    g("pop", p0, box(14, 30, 178, 66, "Token program", LIME)),
    fade(p0 + 0.3, txt(103, 75, "executable: true", 13, LW, code=True)),
    fade(p1, txt(103, 91, "code only", 12, LIME, weight=600)),
    arrow(58, 98, 58, 134, p2, LW), arrow(148, 98, 148, 134, p2 + 0.2, LW),
    mini(14, "Alice", f"{A0} USDC", p2 + 0.4), mini(106, "exchange", f"{D0} USDC", p2 + 0.6),
    fade(p3, txt(103, 214, "each listed up front", 12, MUT)),
    fade(p4, txt(280, 20, "Ethereum", 14, MUT, weight=600)),
    up(p4, box(214, 30, 132, 164, "token contract", MUT) + txt(280, 80, "code", 13, MUT)
       + rect(224, 96, 112, 86, G, 8, MID) + txt(280, 114, "storage", 12)
       + txt(232, 140, "Alice", 13, LW, anchor="start") + txt(328, 140, A0, 13, LW, anchor="end", code=True)
       + txt(232, 164, "exchange", 13, LW, anchor="start") + txt(328, 164, D0, 13, LW, anchor="end", code=True)),
    fade(p5, ring(14, 30, 178, 66, LIME, 10)),
    caption("balances live outside the program", p5 + 0.4, y=256, fs=15),
])

# 8 Only the owner program may write.
o0, o1 = T(8, "names one owner", 0.5), T(8, "Only that program", 2.5)
o2, o3 = T(8, "Mallory writes", 5.0), T(8, "rejects the write", 7.5)
o4, o5 = T(8, "whole transaction", 9.0), T(8, "Anyone may add", 11.0)
figs["OwnerWrites"] = "\n".join([
    box(96, 92, 168, 92, "Alice's balance"),
    field(96, 142, 168, "owner", "Token", LIME) + field(96, 168, 168, "amount", A0),
    fade(o0, ring(101, 126, 158, 23)),
    up(o1, pill(8, 14, 150, 38, "Token program")),
    arrow(83, 54, 128, 90, o1 + 0.3, LIME),
    pop(o1 + 0.8, txt(64, 80, "✓ write", 14, LIME, weight=600)),
    up(o2, pill(202, 14, 150, 38, "Mallory's program", CORAL, CORAL, INK)),
    out(o3 + 0.3, arrow(277, 54, 232, 90, o2 + 0.3, CORAL)),
    during(o3, o3 + 0.9, g("move", o3, f'<circle cx="277" cy="60" r="7" fill="{CORAL}"/>', ";--dx:-42px;--dy:30px")),
    pop(o3, g("shake", o3, txt(302, 82, "✗ refused", 14, CORAL, weight=600))),
    fade(o4, txt(308, 122, "the whole", 13, CORAL, weight=600) + txt(308, 139, "transaction", 13, CORAL, weight=600)
         + txt(308, 156, "is undone", 13, CORAL, weight=600)),
    up(o5, pill(8, 224, 88, 32, "anyone", stroke=LW)),
    arrow(98, 232, 140, 188, o5 + 0.3, LIME),
    fade(o5 + 0.6, txt(238, 245, "+ lamports: allowed", 13, LIME, weight=600)),
    caption("one writer for every account", o5 + 1.0, y=286),
])

# 9 The storage deposit.
r0, r1 = T(9, "minimum balance", 0.5), T(9, "nothing drains", 3.0)
r2, r3 = T(9, "Close the account", 5.0), T(9, "stepping down", 7.5)
r4 = T(9, "ask the network", 9.0)
BAR = 118 / TOKEN_RENT


def rentrow(y, label, size, val, d):
    return (fade(d, txt(14, y + 14, f"{label} {size} B", 13, LW, anchor="start"))
            + fade(d, g("grow", d + 0.2, rect(148, y, val * BAR, 18, LIME, 4)))
            + fade(d + 0.5, txt(346, y + 14, num(val), 13, LW, anchor="end", code=True, weight=600)))


stairs = []
for k, rate in enumerate(STEPS):
    x, h = 18 + k * 55, 76 * rate / STEPS[0]
    y = 246 - h
    now, later = k == 3, k > 3
    t = r3 + 0.3 * k
    stairs.append(fade(t, rect(x, y, 46, h, "none" if later else (LIME if now else MID), 4, MID if later else (LIME if now else LW), 1.5, later)
                       + txt(x + 23, y - 5, num(rate), 12, LIME if now else (MUT if later else LW), code=True, weight=600 if now else None)))
figs["StorageDeposit"] = "\n".join([
    pill(30, 6, 300, 28, f"({sim.OVERHEAD} + bytes) × {num(RATE)} lamports", code=True, stroke=LW),
    rentrow(46, "wallet,", 0, WALLET_RENT, r0 + 0.4),
    rentrow(72, "token acct,", TOKEN_LEN, TOKEN_RENT, r0 + 0.8),
    during(r1, r2, txt(180, 114, "a deposit, not a fee: it stays put", 13, LIME, weight=600)),
    fade(r2 + 0.3, txt(180, 114, "close the account: it all comes back", 13, LIME, weight=600)),
    fade(r3, txt(18, 138, "lamports per byte", 12, MUT, anchor="start")),
    "".join(stairs),
    fade(r3 + 0.9, txt(18 + 3 * 55 + 23, 262, "now", 13, LIME, weight=600)),
    fade(r3 + 1.6, txt(18 + 4 * 55 + 50, 262, "proposed", 12)),
    caption("ask the network, don't hard-code", r4, y=288),
])

# 10 A wallet is an account.
w0, w1 = T(10, "plain account", 1.0), T(10, "owned by the System", 2.5)
w2, w3 = T(10, "data is empty", 4.5), T(10, "lamports are its", 6.0)
w4, w5 = T(10, "Ask the network", 7.5), T(10, "that one number", 10.0)


def wline(y, name, value, d, ink=LW):
    return fade(d, field(40, y, 280, name, value, ink, 14))


figs["WalletAccount"] = "\n".join([
    g("pop", 0.3, box(40, 10, 280, 150, f"deposit address   {DEP}", LW, 14)),
    fade(w0, ring(40, 10, 280, 150, LIME, 10)),
    wline(58, "owner", "System Program", w1),
    wline(84, "data", "empty", w2),
    wline(110, "lamports", num(LAMPORTS), w3, LIME),
    wline(136, "executable", "false", w3 + 0.5),
    up(w4, pill(14, 214, 118, 36, "watcher", stroke=LW)),
    arrow(100, 210, 136, 164, w4 + 0.3, LW),
    fade(w4 + 0.6, txt(70, 190, "balance?", 13, MUT)),
    fade(w5, ring(46, 93, 268, 25)),
    arrow(226, 164, 256, 209, w5 + 0.2, LIME),
    pop(w5 + 0.6, pill(196, 214, 150, 36, f"= {SOL}", LIME, LIME, G, 14, True)),
    caption("one number, and no tokens in it", w5 + 1.2, y=282),
])

# 11 The tokens are in another account.
k0, k1 = T(11, "not in that box", 0.8), T(11, "a token account", 2.5)
k2, k3 = T(11, "token program owns", 5.0), T(11, "which token", 6.5)
k4, k5 = T(11, "how much", 8.0), T(11, "who may spend", 9.0)
k6 = T(11, "That is the", 10.5)
figs["OtherBox"] = "\n".join([
    box(10, 40, 134, 120, "deposit address"),
    txt(77, 86, DEP, 14, MUT, code=True) + txt(77, 114, SOL, 15, LW, code=True, weight=600) + txt(77, 140, "data: empty", 13),
    pop(k0, g("shake", k0, txt(77, 26, "no USDC here", 14, CORAL, weight=600))),
    g("pop", k1, box(166, 14, 186, 216, f"token account {DATA_ACC}", LIME, 13)),
    fade(k2, txt(259, 60, "program owner", 12) + txt(259, 78, "Token program", 14, LIME, weight=600)),
    fade(k1 + 0.4, rect(176, 90, 166, 132, G, 8, MID) + txt(259, 107, "data", 12)),
    fade(k3, field(176, 132, 166, "mint", "USDC")),
    fade(k4, field(176, 164, 166, "amount", D1, LIME, 14)),
    fade(k5, field(176, 196, 166, "owner", DEP)),
    fade(k6, ring(180, 180, 158, 24)),
    drawn("M180 214 C120 236 90 214 82 194", k6 + 0.2, LIME, 2.5), fade(k6 + 0.7, head(78, 164, "u", LIME) + line(78, 170, 82, 194, LIME, 2.5)),
    caption("two addresses, two accounts", k6 + 1.0, y=272, fs=15),
])

# 12 The walk: follow the 40 USDC.
m0 = T(12, "token program moves", 0.3)
m1, m2 = T(12, "Alice's token account", 2.5), T(12, "exchange's token account", 4.5)
m3, m4 = T(12, "does not change", 7.5), T(12, "watcher asks", 9.0)
m5 = T(12, "Nothing to credit", 12.0)


def bal(cx, old, new, t, color):
    return (out(t, txt(cx, 116, old, 24, LW, code=True, weight=600))
            + fade(t + 0.3, txt(cx, 116, new, 24, color, code=True, weight=600)))


figs["FollowMoney"] = "\n".join([
    up(m0, pill(108, 6, 144, 30, "Token program", stroke=LIME)),
    box(10, 48, 150, 86, "Alice's tokens"), box(200, 48, 150, 86, "exchange's tokens"),
    bal(85, A0, A1, m1 + 0.5, LW),
    bal(275, D0, D1, m2 + 0.5, LIME),
    arrow(163, 92, 196, 92, m2, LIME, 3),
    during(m2, m2 + 1.4, g("move", m2, f'<circle cx="190" cy="78" r="9" fill="{LIME}"/>', ";--dx:-30px")),
    fade(m2 + 1.4, txt(180, 72, f"+{SENT}", 13, LIME, code=True, weight=600)),
    box(98, 150, 164, 66, f"deposit address {DEP}", LW, 12),
    txt(180, 201, SOL, 17, LW, code=True, weight=600),
    fade(m3, ring(98, 150, 164, 66, CORAL, 10) + txt(308, 188, "same", 14, CORAL, weight=600)),
    up(m4, pill(24, 232, 104, 30, "watcher", stroke=LW)),
    arrow(108, 230, 132, 220, m4 + 0.3, LW),
    fade(m4 + 0.8, txt(238, 252, f"balance: still {SOL}", 13, LW)),
    pop(m5, txt(180, 286, "✗ nothing to credit", 15, CORAL, weight=600)),
])

# 13 Watch the token accounts too.
n0, n1 = T(13, "two lists", 0.8), T(13, "Wallet addresses", 2.0)
n2, n3 = T(13, "token accounts each", 3.5), T(13, "associated token account", 7.0)
n4, n5 = T(13, "A later part", 9.0), T(13, "can own more", 11.0)
figs["TwoLists"] = "\n".join([
    pill(120, 6, 120, 30, "watcher", stroke=LW),
    drawn("M140 38 L94 62", n0, LW, 2), drawn("M220 38 L266 62", n0 + 0.2, LW, 2),
    up(n1, box(10, 66, 158, 100, "for SOL", LW) + txt(89, 112, "wallet address", 12) + txt(89, 134, DEP, 14, LW, code=True)
       + txt(89, 156, SOL, 14, LW, code=True, weight=600)),
    up(n2, box(192, 66, 158, 100, "for tokens", LIME) + txt(271, 112, "token account", 12) + txt(271, 134, DATA_ACC, 14, LW, code=True)),
    fade(n2 + 0.2, swap(n2 + 1.1, txt(271, 156, f"{D0} USDC", 14, LW, code=True, weight=600),
                        txt(271, 156, f"{D1} USDC", 14, LIME, code=True, weight=600))),
    pop(n2 + 1.7, pill(192, 170, 158, 30, f"✓ credit {SENT} USDC", LIME, LIME, G)),
    fade(n3, txt(271, 218, "usual one: the", 12) + txt(271, 234, "associated token account", 12, LW, weight=600)),
    fade(n4, txt(271, 252, "how to find it: a later part", 12)),
    fade(n5, rect(192, 262, 158, 26, "none", 6, LIME, 2, True) + txt(271, 280, "+ another one?", 13, LIME)),
    fade(n5 + 0.4, txt(89, 280, "one address, many", 13, LIME, weight=600)),
])

# 14 Two fields are called owner.
q0, q1 = T(14, "program owner may", 0.5), T(14, "that is the token program", 3.0)
q2, q3 = T(14, "Inside the bytes", 5.5), T(14, "the wallet that may", 7.0)
q4, q5 = T(14, "Look for your", 9.5), T(14, "find nothing", 12.0)
figs["TwoOwners"] = "\n".join([
    box(30, 6, 300, 154, f"token account {DATA_ACC}", LW, 14),
    field(30, 56, 300, "program owner", "Token program", LIME),
    fade(q0, ring(36, 39, 288, 25)),
    fade(q1, txt(180, 80, "may change the bytes", 12, LIME)),
    rect(42, 90, 276, 60, G, 8, MID), txt(180, 106, "data", 12),
    field(42, 136, 276, "token owner", DEP, LW, 14),
    fade(q2, ring(48, 119, 264, 25, LW)),
    fade(q3, txt(180, 176, "may spend the tokens", 12, LW)),
    up(q4, rect(10, 190, 340, 34, P, 8, CORAL) + txt(22, 212, f"program owner = {DEP}", 13, LW, anchor="start", code=True)),
    pop(q5, txt(336, 212, "0 found", 13, CORAL, anchor="end", weight=600)),
    up(q5 + 0.9, rect(10, 230, 340, 34, P, 8, LIME) + txt(22, 252, f"token owner = {DEP}", 13, LW, anchor="start", code=True)
       + txt(336, 252, "✓ found", 13, LIME, anchor="end", weight=600)),
    caption("same word, two different jobs", q5 + 1.6, y=288),
])

# 15 A fake balance: check who wrote the bytes first.
z0, z1 = T(15, "Anyone can create", 0.3), T(15, "Mallory makes", 3.0)
z2 = T(15, "would believe it", 7.0)
z3, z4, z5 = T(15, "program owner first", 9.0), T(15, "then the mint", 10.5), T(15, "then the token owner", 11.5)
FAKE_UNITS = int(open(os.path.join(HERE, "sims", "rules.out")).read().split("fake_reader_sees_usdc ")[1].split()[0])


def bytes_card(x, title, owner, val, color):
    return (box(x, 8, 164, 128, title, color)
            + txt(x + 82, 50, "program owner", 12) + txt(x + 82, 67, owner, 13, color, weight=600)
            + rect(x + 8, 76, 148, 52, G, 7, MID) + txt(x + 82, 96, "bytes say", 12)
            + txt(x + 82, 117, val, 13, LW, code=True, weight=600))


def gate(y, label, d):
    return (rect(10, y, 340, 30, P, 7, MID) + fade(d, ring(10, y, 340, 30, LW, 7))
            + txt(180, y + 20, label, 13, LW, weight=600))


figs["FakeBalance"] = "\n".join([
    up(z0, bytes_card(10, "real", "Token program", f"{D1} USDC", LIME)),
    up(z1, bytes_card(186, "Mallory's", "Mallory's own", f"{num(FAKE_UNITS)} USDC", CORAL)),
    during(z2, z3, txt(180, 156, "the bytes look the same", 14, CORAL, weight=600)),
    fade(z3, gate(148, "1. program owner", z3)), fade(z4, gate(184, "2. mint", z4)), fade(z5, gate(220, "3. token owner", z5)),
    pop(z3 + 0.6, g("shake", z3 + 0.6, txt(304, 168, "✗", 18, CORAL, weight=600))),
    pop(z3 + 0.9, txt(56, 168, "✓", 18, LIME, weight=600)),
    pop(z4 + 0.6, txt(56, 204, "✓", 18, LIME, weight=600)),
    pop(z5 + 0.6, txt(56, 240, "✓", 18, LIME, weight=600)),
    caption("bytes can lie: check who wrote them", z5 + 1.0, y=282),
])

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    assert "{" not in svg and "}" not in svg, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print(len(figs), "figures;", "timed from narration" if CARDS else "placeholder timings")
