"""Generate the sd-ledger short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-ledger/figures.py src/components/shorts/figures/sd-ledger
Every number comes from sims/*.out, which scripts/lang/check.py checks against real runs.
Animation timings come from the narration's word timings in public/shorts/sd-ledger/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-ledger"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
M = "−"  # minus sign in figures

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.environ.get("SD_YML") or os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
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


def find(name, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in read(name)) if m]
    assert out, (name, pattern)
    return out


def sn(v):
    """A signed number with a true minus sign."""
    v = int(v)
    return ("+" if v > 0 else M if v < 0 else "") + f"{abs(v):,}"


def num(v):
    v = int(v)
    return (M if v < 0 else "") + f"{abs(v):,}"


START, DEP_B, DEP_P = (int(x) for x in find("overwrite.out", r"start (\d+) deposits (\d+) (\d+)")[0])
W1, W2 = (int(x) for x in find("overwrite.out", r"writes (\d+) then (\d+)")[0])
EXPECT, LOST = (int(x) for x in find("overwrite.out", r"expected (\d+) lost (\d+)")[0])
ALICE_LINES = [int(x) for x in find("entries.out", r"alice lines ([+\-\d ]+) sum \d+")[0][0].split()]
ALICE_SUM = int(find("entries.out", r"alice lines .* sum (\d+)")[0][0])
PAY_A, PAY_B, PAY_SUM = (int(x) for x in find("entries.out", r"pay alice (\S+) bob (\S+) sum (\d+)")[0])
BANK, ALICE, BOB, TOTAL = (int(x) for x in find("entries.out", r"whole bank (-?\d+) alice (\d+) bob (\d+) total (\d+)")[0])
COR = {w: (int(a), int(b)) for w, a, b in find("correction.out", r"(wrong|reverse|right) alice (\S+) balance (\d+)")}
TRANSFERS = int(find("cache.out", r"transfers (\d+) accounts \d+")[0][0])
assert find("cache.out", r"cached matches rebuilt (\d)")[0][0] == "1"
SPOILED, REBUILT = (int(x) for x in find("cache.out", r"alice cached (\d+) rebuilt (\d+)")[0])
HELD, H_POSTED, H_AVAIL = (int(x) for x in find("hold.out", r"held (\d+) posted (\d+) available (\d+)")[0])
DONE_P, DONE_A = (int(x) for x in find("hold.out", r"posted posted (\d+) available (\d+)")[0])
CAN_P, CAN_A = (int(x) for x in find("hold.out", r"cancelled posted (\d+) available (\d+)")[0])
TENTHS = find("floats.out", r"ten tenths (\S+) equals one 0")[0][0]
CENTS = int(find("floats.out", r"ten times ten cents (\d+)")[0][0])
TIMES, CUT = find("floats.out", r"0\.29 times 100 (\S+) cut (\d+)")[0]
BIG = find("floats.out", r"bigint max (\d+)")[0][0]
BIG_ETH = find("floats.out", r"bigint max in ether (\S+)")[0][0]
KEY = find("retry.out", r"key (\S+) txn (\d+) retry txn (\d+)")[0][0]
WITH_KEY = int(find("retry.out", r"alice (\d+) lines for the payment 2")[0][0])
NO_KEY = int(find("retry.out", r"without a key alice (\d+)")[0][0])
ROWS = find("reconcile.out", r"row (\S+) ledger (\S+) bank (\S+) (\S+)")
FLAGGED = int(find("reconcile.out", r"flagged (\d+) of \d+")[0][0])
WK_P, WK_A = (int(x) for x in find("walk.out", r"hold txn posted (\d+) available (\d+)")[0])
WK_P2, WK_A2 = (int(x) for x in find("walk.out", r"confirmed posted (\d+) available (\d+)")[0])
STMT = int(find("walk.out", r"total 0 statement (-?\d+) ledger -?\d+ match")[0][0])
BOTH_SEE, T1, T2, BOTH_END = (int(x) for x in find("overspend.out", r"both see (\d+) take (\d+) and (\d+) balance (-?\d+)")[0])
LOCKED = {int(w): (int(h), r) for w, h, r in find("overspend.out", r"locked take (\d+) sees (\d+) (\w+)")}
LOCK_END = int(find("overspend.out", r"balance (\d+)")[0][0])
DEPOSITS = find("entries.out", r"deposit bank (\S+) (\w+) (\S+)")
LONE = int(find("entries.out", r"lone line bob (\S+) refused")[0][0])
assert [w for _, w, _ in DEPOSITS] == ["alice", "bob"] and LONE == PAY_B
assert LOCKED[T1][1] == "done" and LOCKED[T2][1] == "refused" and BOTH_END < 0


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


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def coin(x, y, v, r=14, fill=LIME, ink=G):
    return circle(x, y, r, fill) + txt(x, y + 4.5, v, 13, ink, weight=600)


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def join(*parts):
    return "\n".join(parts)


def entry(x, y, w, label, amount, color=LW, stroke=None, h=30):
    """One ledger line: a label on the left and a signed amount on the right."""
    return (rect(x, y, w, h, MID, 7, stroke) + txt(x + 12, y + h / 2 + 5, label, 13, LW, "start", weight=600)
            + txt(x + w - 12, y + h / 2 + 5, amount, 15, color, "end", weight=600))


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, rect(16, 22, 116, 66, P, 12, LW) + txt(74, 61, "Alice", 17, LW, weight=600)),
    g("up", 0.3, rect(228, 22, 116, 66, P, 12, LW) + txt(286, 61, "Bob", 17, LW, weight=600)),
    drawn("M138 55 H218 m-9 -8 l9 8 l-9 8", 0.5, LIME, 3),
    g("fade", 0.7, move(0.9, -34, 0, coin(176, 55, -PAY_A, 16))),
    g("up", 1.2, rect(40, 112, 280, 130, P, 12, MID) + txt(180, 134, "ledger", 14, MUT, weight=600)),
    g("up", 1.6, entry(56, 144, 248, "Alice", sn(PAY_A))),
    g("up", 1.9, entry(56, 178, 248, "Bob", sn(PAY_B), LIME)),
    g("fade", 2.3, line("M56 216 H304", MUT, 2) + txt(68, 234, "sum", 13, MUT, "start") + txt(292, 235, num(PAY_SUM), 17, LIME, "end", weight=600)),
    cap("every move leaves two lines", 2.6, y=274),
)

# ---------- 2 vanished coins ----------
t_bob, t_pay, t_read, t_write, t_should, t_says, t_why = (
    T(2, "Bob sends her", 1.0), T(2, "her pay of", 2.4), T(2, "Each request reads", 4.4), T(2, "writes the result", 7.0),
    T(2, "She should have", 9.0), T(2, "The row says", 10.8), T(2, "nothing says why", 12.4))
t_w1, t_w2 = t_write, t_write + 1.0
parts = [g("up", 0.2, rect(82, 8, 196, 70, P, 12, LW) + txt(180, 30, "Alice's balance row", 13, MUT)),
         g("out", t_w1, txt(180, 66, num(START), 28, LW, weight=600)),
         during(t_w1 + 0.3, t_w2, txt(180, 66, num(W1), 28, LW, weight=600)),
         g("fade", t_w2 + 0.3, txt(180, 66, num(W2), 28, CORAL, weight=600))]
for x, name, add, tin, tw, wrote in [(8, "from Bob", DEP_B, t_bob, t_w1, W1), (192, "her pay", DEP_P, t_pay, t_w2, W2)]:
    parts.append(g("up", tin, rect(x, 112, 160, 96, P, 12, MID) + txt(x + 80, 136, name + "  " + sn(add), 14, LW, weight=600)))
    parts.append(g("pop", t_read + (0.0 if x < 100 else 0.4), txt(x + 80, 164, "reads " + num(START), 13, LIME, code=True)))
    parts.append(g("pop", tw, pill(x + 20, 172, 120, 28, "writes " + num(wrote), MID, LIME, LW, 13, True)))
    ax = 100 if x < 100 else 260
    parts.append(drawn(f"M{ax} 110 V84 m-7 8 l7 -8 l7 8", tw, LIME, 3))
parts.append(g("pop", t_should, pill(16, 228, 156, 34, "should be " + num(EXPECT), P, LIME, LIME, 14)))
parts.append(g("pop", t_says, pill(188, 228, 156, 34, "row says " + num(W2), P, CORAL, CORAL, 14)))
parts.append(cap(f"{LOST} coins gone, and no record of why", t_why, y=288, color=CORAL, fs=14))
figs["VanishedCoins"] = join(*parts)

# ---------- 4 ledger lines ----------
t_away, t_list, t_a, t_b, t_c, t_entry, t_sum = (
    T(4, "throws the old number", 2.0), T(4, "keep a list", 4.4), T(4, "Alice adds", 6.4), T(4, "sends Bob five", 8.0),
    T(4, "gets twenty back", 9.4), T(4, "Each line is", 10.8), T(4, "Her balance is", 12.2))
parts = [g("gone", t_list, g("up", 0.2, txt(20, 34, "overwrite:", 13, MUT, "start") + rect(108, 12, 132, 34, P, 8, MID))
          + g("out", t_away, txt(174, 35, "balance " + num(ALICE_SUM - ALICE_LINES[2]), 14, LW, weight=600))
          + g("fade", t_away + 0.3, txt(174, 35, "balance " + num(ALICE_SUM), 14, LW, weight=600))
          + g("fade", t_away + 0.6, txt(296, 34, "old: gone", 13, CORAL, weight=600))),
         g("up", t_list, rect(24, 60, 312, 196, P, 12, LW) + txt(180, 84, "Alice's ledger", 14, MUT, weight=600))]
running = 0
for i, (label, amount, t) in enumerate(zip(["deposit", "to Bob", "from Bob"], ALICE_LINES, [t_a, t_b, t_c])):
    y = 96 + 36 * i
    parts.append(g("up", t, entry(40, y, 280, label, sn(amount), LIME if amount > 0 else LW)))
    prev, running = running, running + amount
    nxt = [t_b, t_c, None][i]
    value = txt(308, 236, num(running), 19, LIME, "end", weight=600)
    parts.append(during(t + 0.3, nxt + 0.2, value) if nxt else g("fade", t + 0.3, value))
assert running == ALICE_SUM
parts.append(g("fade", t_a, line("M40 208 H320", MUT, 2) + txt(52, 235, "balance = sum of lines", 13, LW, "start", weight=600)))
parts.append(g("pop", t_entry, rect(40, 168, 280, 30, "none", 7, LIME, 3) + pill(132, 172, 96, 22, "one entry", LIME, LIME, G, 12)))
parts.append(g("fade", t_sum, rect(262, 216, 58, 28, "none", 8, LIME, 3)))
parts.append(cap("the lines explain the total", t_sum + 0.6, y=284))
figs["LedgerLines"] = join(*parts)

# ---------- 5 two sides ----------
t_leave, t_both, t_pays, t_txn, t_minus, t_plus, t_zero, t_lone, t_nowhere = (
    T(5, "Money leaves one", 0.4), T(5, "write both", 2.6), T(5, "Alice pays Bob", 3.8), T(5, "One transaction holds", 5.6),
    T(5, "minus five", 7.2), T(5, "plus five", 8.6), T(5, "add up to zero", 10.4), T(5, "no partner is", 12.2), T(5, "from nowhere", 13.8))
figs["TwoSides"] = join(
    g("up", 0.2, rect(16, 10, 116, 52, P, 12, LW) + txt(46, 42, "Alice", 15, LW, weight=600)),
    g("up", 0.3, rect(228, 10, 116, 52, P, 12, LW) + txt(314, 42, "Bob", 15, LW, weight=600)),
    drawn("M140 36 H220 m-9 -8 l9 8 l-9 8", t_leave, MID, 3),
    g("fade", t_leave, move(t_pays + 0.3, -172, 0, coin(270, 36, -PAY_A, 16))),
    g("up", t_txn, rect(40, 76, 280, 130, P, 12, LW, 2, True) + txt(180, 98, "one transaction", 13, MUT, weight=600)),
    g("up", t_minus, entry(56, 108, 248, "Alice", sn(PAY_A))),
    g("up", t_plus, entry(56, 142, 248, "Bob", sn(PAY_B), LIME)),
    g("fade", t_zero, line("M56 180 H304", MUT, 2) + txt(68, 198, "sum", 13, MUT, "start")),
    g("pop", t_zero + 0.3, txt(292, 199, num(PAY_SUM) + " ✓", 17, LIME, "end", weight=600)),
    g("fade", t_lone, g("shake", t_lone + 0.6, rect(56, 220, 248, 32, P, 8, CORAL) + txt(68, 241, "Bob", 13, LW, "start", weight=600)
                        + txt(196, 241, sn(LONE) + ", no partner", 13, CORAL, weight=600))),
    g("pop", t_lone + 0.8, cross(328, 236, 9)),
    cap("no coin from nowhere", t_nowhere, y=282),
)

# ---------- 6 bank account ----------
t_from, t_outside, t_bank, t_alice, t_bobd, t_pays, t_add, t_exact = (
    T(6, "Where did the", 0.3), T(6, "From outside", 2.4), T(6, "the bank gets", 3.6), T(6, "Alice deposits", 5.4),
    T(6, "Bob deposits", 8.0), T(6, "Alice pays Bob", 10.2), T(6, "Add up every", 11.8), T(6, "exactly zero", 13.6))
CX = [132, 220, 308]
parts = [g("up", t_outside, txt(132, 18, "outside", 12, LIME, weight=600)),
         g("up", t_bank, rect(92, 24, 80, 218, P, 10, LIME, 2, True) + txt(132, 46, "bank", 15, LW, weight=600)),
         g("up", 0.2, txt(220, 46, "Alice", 15, LW, weight=600) + txt(308, 46, "Bob", 15, LW, weight=600) + line("M10 56 H350", MID, 2))]
(DA, _, A_IN), (DB, _, B_IN) = DEPOSITS
ROWDEF = [("deposit", t_alice, {0: int(DA), 1: int(A_IN)}), ("deposit", t_bobd, {0: int(DB), 2: int(B_IN)}), ("payment", t_pays, {1: PAY_A, 2: PAY_B})]
col = [0, 0, 0]
for i, (label, t, cells) in enumerate(ROWDEF):
    y = 66 + 38 * i
    parts.append(g("up", t, txt(46, y + 20, label, 13, MUT)))
    for k, v in cells.items():
        col[k] += v
        parts.append(g("pop", t + 0.2, rect(CX[k] - 34, y, 68, 30, MID, 7) + txt(CX[k], y + 20, sn(v), 15, LIME if v > 0 else LW, weight=600)))
assert col == [BANK, ALICE, BOB]
parts.append(g("fade", t_add, line("M10 188 H350", MUT, 2) + txt(46, 218, "balance", 13, MUT)))
for k, v in enumerate(col):
    parts.append(g("pop", t_add + 0.25 * (k + 1), txt(CX[k], 219, num(v), 18, LW, weight=600)))
parts.append(g("pop", t_exact, pill(86, 250, 188, 38, "total of all: " + num(TOTAL), LIME, LIME, G, 16)))
figs["BankAccount"] = join(*parts)

# ---------- 7 correction ----------
t_should, t_took, t_edit, t_del, t_rev, t_right, t_ends, t_hist = (
    T(7, "should have paid", 0.4), T(7, "took fifty", 2.6), T(7, "Do not edit", 4.0), T(7, "do not delete", 5.4),
    T(7, "Add a reversal", 6.8), T(7, "then the right", 8.6), T(7, "Her balance ends", 10.4), T(7, "The history shows", 12.2))
wa, wb = COR["wrong"]
ra, rb = COR["reverse"]
ga, gb = COR["right"]
START7 = wb - wa
parts = [g("up", 0.2, rect(8, 8, 232, 196, P, 12, LW) + txt(124, 32, "Alice's ledger", 14, MUT, weight=600)),
         g("up", 0.4, entry(20, 44, 208, "deposit", sn(START7), LIME)),
         g("up", t_took, entry(20, 82, 208, "charge", sn(wa), CORAL, CORAL)),
         g("up", t_rev, entry(20, 120, 208, "reversal", sn(ra), LIME)),
         g("up", t_right, entry(20, 158, 208, "payment", sn(ga))),
         g("up", 0.3, rect(250, 8, 102, 110, P, 12, MID) + txt(301, 34, "balance", 13, MUT)),
         g("out", t_took, txt(301, 82, num(START7), 28, LW, weight=600)),
         during(t_took + 0.3, t_rev, txt(301, 82, num(wb), 28, CORAL, weight=600)),
         during(t_rev + 0.3, t_right, txt(301, 82, num(rb), 28, LW, weight=600)),
         g("fade", t_right + 0.3, txt(301, 82, num(gb), 28, LIME, weight=600)),
         g("pop", t_ends, rect(262, 52, 78, 42, "none", 10, LIME, 3)),
         g("up", t_edit, g("shake", t_edit + 0.5, pill(250, 126, 102, 34, "edit", P, CORAL, CORAL, 14) + cross(334, 143, 6))),
         g("up", t_del, g("shake", t_del + 0.5, pill(250, 170, 102, 34, "delete", P, CORAL, CORAL, 14) + cross(336, 187, 6))),
         g("fade", t_should, txt(180, 232, f"meant {M}{-ga}, took {M}{-wa}", 14, MUT)),
         cap("old lines stay, new lines fix", t_hist, y=270)]
figs["Correction"] = join(*parts)

# ---------- 8 rebuild balance ----------
t_slow, t_save, t_same, t_record, t_toy, t_match, t_spoil, t_caught = (
    T(8, "gets slower", 1.4), T(8, "save a running", 3.6), T(8, "in the same", 5.4), T(8, "entries are the record", 7.6),
    T(8, "Our toy made", 9.4), T(8, "rebuild matched", 11.0), T(8, "we spoiled one", 13.0), T(8, "rebuild caught", 14.4))
parts = [g("up", 0.2, rect(8, 10, 136, 190, P, 12, MID) + txt(76, 34, "entries", 14, LW, weight=600))]
for i in range(8):
    parts.append(g("up", 0.3 + i * (0.12 if i < 3 else 0.0) + (t_slow - 0.6 + 0.25 * (i - 3) if i >= 3 else 0),
                   rect(20, 44 + 19 * i, 112, 14, MID, 4) + rect(26, 49 + 19 * i, 60 + (i * 23) % 40, 4, MUT, 2)))
parts += [
    g("fade", t_record, rect(8, 10, 136, 190, "none", 12, LIME, 3) + txt(76, 218, "the record", 13, LIME, weight=600)),
    g("up", t_save, rect(216, 10, 136, 80, P, 12, LW) + txt(284, 34, "saved balance", 13, MUT)),
    g("out", t_spoil, g("fade", t_save + 0.2, txt(284, 70, num(REBUILT), 24, LW, weight=600))),
    during(t_spoil + 0.3, t_caught + 0.5, txt(284, 70, num(SPOILED), 24, CORAL, weight=600)),
    g("fade", t_caught + 0.8, txt(284, 70, num(REBUILT), 24, LIME, weight=600)),
    drawn("M148 50 H212 m-8 -7 l8 7 l-8 7", t_same, LIME, 3),
    g("fade", t_same, txt(180, 70, "same", 12, LIME) + txt(180, 86, "transaction", 12, LIME)),
    g("up", t_toy, rect(216, 134, 136, 66, P, 12, MID) + txt(284, 156, "rebuilt from entries", 12, MUT)),
    g("fade", t_toy + 0.5, txt(284, 188, num(REBUILT), 24, LIME, weight=600)),
    g("fade", t_toy, txt(284, 218, f"{TRANSFERS:,} toy transfers", 12, MUT)),
    g("out", t_spoil, g("pop", t_match, tick(342, 112))),
    during(t_caught - 0.4, t_caught + 0.6, txt(326, 122, "≠", 30, CORAL, weight=600)),
    g("pop", t_caught + 0.9, tick(326, 112)),
    cap("if they differ, rebuild from entries", t_caught + 0.6, y=262),
]
figs["RebuildBalance"] = join(*parts)

# ---------- 9 no floats ----------
t_rough, t_add, t_not, t_or, t_mult, t_chop, t_get = (
    T(9, "stores most decimals", 0.4), T(9, "Add a tenth", 2.8), T(9, "you do not get", 5.4), T(9, "Or take twenty", 7.2),
    T(9, "Multiply by a", 10.0), T(9, "chop off", 11.2), T(9, "you get twenty eight", 12.6))
parts = [g("up", 0.2, rect(8, 8, 344, 118, P, 12, MID) + txt(20, 30, "float, one tenth at a time", 13, MUT, "start", weight=600))]
step = (t_not - t_add - 0.3) / 10
for i in range(10):
    x = 18 + 32.6 * i
    parts.append(g("pop", t_add + i * max(step, 0.12), rect(x, 40, 29, 28, MID, 6) + txt(x + 14.5, 59, "0.1", 12, LW, code=True)))
parts.append(g("pop", t_not, txt(180, 108, "= " + TENTHS, 19, CORAL, code=True, weight=600)))
parts += [
    g("up", t_or, rect(8, 136, 344, 118, P, 12, MID) + txt(20, 158, "29 cents as dollars in a float", 13, MUT, "start", weight=600)
      + pill(20, 170, 62, 30, "0.29", MID, LW, LW, 14, True)),
    g("fade", t_mult, txt(112, 190, "× 100", 14, LW, code=True)),
    g("pop", t_mult + 0.6, txt(142, 190, TIMES, 15, CORAL, "start", code=True)),
    g("fade", t_chop, txt(104, 232, "cut", 14, LW, code=True) + drawn("M134 227 H214 m-8 -7 l8 7 l-8 7", t_chop, LW, 2.5)),
    g("pop", t_get, pill(232, 210, 108, 34, CUT + " cents", CORAL, CORAL, INK, 16)),
    cap(f"in whole cents, ten tens make {CENTS}", t_get + 1.0, y=282),
]
figs["NoFloats"] = join(*parts)

# ---------- 10 whole units ----------
t_cents, t_sat, t_wei, t_cur, t_stripe, t_yen, t_size, t_nine, t_room = (
    T(10, "Store cents", 0.3), T(10, "satoshis or", 1.2), T(10, "wei", 2.0), T(10, "with the currency", 2.8),
    T(10, "one thousand means", 4.8), T(10, "but one thousand", 6.6), T(10, "Check the size", 8.2), T(10, "runs out at", 10.6), T(10, "numeric type", 13.0))
parts = [g("pop", t, pill(x, 8, 104, 32, s, P, LIME, LW, 14)) for x, s, t in [(12, "cents", t_cents), (128, "satoshis", t_sat), (244, "wei", t_wei)]]
for y, amount, cur, shown, t in [(52, "1000", "USD", "$10.00", t_stripe), (96, "1000", "JPY", "¥1,000", t_yen)]:
    parts.append(g("up", t_cur if cur == "USD" else t_cur + 0.3, rect(12, y, 196, 36, P, 8, MID)
                   + txt(62, y + 24, amount, 16, LW, code=True, weight=600) + rect(112, y + 6, 74, 24, MID, 6) + txt(149, y + 23, cur, 13, LIME, code=True)))
    parts.append(g("fade", t, line(f"M216 {y + 18} H246 m-7 -6 l7 6 l-7 6", LIME, 2.5) + pill(254, y, 98, 36, shown, LIME, LIME, G, 16)))
parts += [
    g("up", t_size, txt(12, 158, "64-bit integer, counting wei", 13, MUT, "start", weight=600) + rect(12, 168, 270, 24, MID, 8)),
    g("fade", t_size + 0.3, g("grow", t_size + 0.5, rect(12, 168, 270, 24, LIME, 8))),
    g("fade", t_nine, txt(12, 214, "max " + BIG, 12, LW, "start", code=True) + txt(282, 214, "≈ " + BIG_ETH + " ether", 13, LIME, "end", weight=600)),
    g("pop", t_nine + 0.5, pill(292, 164, 60, 32, "full", CORAL, CORAL, INK, 14)),
    g("up", t_room, pill(60, 232, 240, 36, "numeric: exact, and roomy", P, LIME, LIME, 14)),
]
figs["WholeUnits"] = join(*parts)

# ---------- 11 hold ----------
t_has, t_asks, t_time, t_pend, t_posted, t_avail, t_conf, t_fail, t_free = (
    T(11, "Alice has one", 0.3), T(11, "asks to withdraw", 1.6), T(11, "bank takes time", 3.4), T(11, "record it as", 4.8),
    T(11, "posted balance stays", 6.0), T(11, "only seventy", 8.0), T(11, "bank confirms", 10.4), T(11, "If it fails", 12.4), T(11, "free again", 14.4))
BX, BW = 20, 320
cut = BX + BW * H_AVAIL / H_POSTED
parts = [g("up", t_has, rect(BX, 50, BW, 46, LIME, 8) + txt(180, 40, "Alice's money", 13, MUT, weight=600)),
         g("out", t_pend, g("fade", t_has + 0.2, txt(180, 79, num(H_POSTED), 17, G, weight=600))),
         g("fade", t_asks, txt(336, 24, "withdraw " + num(HELD), 14, LW, "end", weight=600)),
         g("fade", t_pend, rect(cut, 50, BX + BW - cut, 46, P, 8, CORAL, 2.5, True) + txt((cut + BX + BW) / 2, 70, "pending", 12, CORAL, weight=600)
           + txt((cut + BX + BW) / 2, 87, num(HELD), 14, CORAL, weight=600)),
         g("fade", t_pend + 0.3, txt((BX + cut) / 2, 79, "free", 14, G, weight=600)),
         g("pop", t_posted, pill(20, 108, 154, 32, "posted " + num(H_POSTED), P, LW, LW, 14)),
         g("pop", t_avail, pill(186, 108, 154, 32, "available " + num(H_AVAIL), P, LIME, LIME, 14)),
         g("up", t_conf, rect(8, 158, 168, 92, P, 12, LIME) + txt(92, 182, "bank confirms", 14, LIME, weight=600)
           + txt(92, 212, "posted " + num(DONE_P), 14, LW, weight=600) + txt(92, 236, "available " + num(DONE_A), 14, LW, weight=600)),
         g("up", t_fail, rect(184, 158, 168, 92, P, 12, CORAL) + txt(268, 182, "bank fails: cancel", 14, CORAL, weight=600)
           + txt(268, 212, "posted " + num(CAN_P), 14, LW, weight=600)),
         g("pop", t_free, txt(268, 236, "available " + num(CAN_A), 14, LIME, weight=600)),
         cap("pending reserves it, posted moves it", t_free + 0.5, y=280)]
figs["HoldMoney"] = join(*parts)

# ---------- 12 posted once ----------
t_lost, t_again, t_saves, t_unique, t_second, t_first, t_without, t_twice = (
    T(12, "Replies get lost", 0.3), T(12, "requests come again", 1.8), T(12, "saves the idempotency", 4.4), T(12, "no key can", 6.8),
    T(12, "The second copy", 8.6), T(12, "gets the first", 10.0), T(12, "Without it", 11.6), T(12, "taken twice", 13.4))
msg = lambda y: rect(8, y, 112, 40, LW, 8) + txt(64, y + 17, "pay " + num(PAY_B), 13, G, weight=600) + txt(64, y + 33, KEY, 12, G, code=True)
figs["PostedOnce"] = join(
    g("up", 0.2, rect(208, 8, 144, 158, P, 12, LW) + txt(280, 30, "ledger", 14, MUT, weight=600)),
    g("up", 0.3, msg(20)),
    drawn("M124 34 H200 m-9 -8 l9 8 l-9 8", 0.5, LIME, 3),
    g("up", 0.9, entry(218, 80, 124, "Alice", sn(PAY_A))),
    g("up", 1.0, entry(218, 116, 124, "Bob", sn(PAY_B), LIME)),
    g("fade", t_lost + 0.6, line("M200 62 H130 m9 -8 l-9 8 l9 8", MUT, 2.5, True)),
    g("pop", t_lost + 1.0, cross(165, 62, 8) + txt(165, 86, "reply lost", 12, CORAL, weight=600)),
    g("up", t_again, msg(108) + txt(64, 100, "sent again", 12, MUT)),
    g("fade", t_saves, rect(218, 40, 124, 32, MID, 7) + txt(280, 61, KEY, 13, LIME, code=True, weight=600)),
    g("pop", t_unique, rect(218, 40, 124, 32, "none", 7, LIME, 3)),
    drawn("M124 126 H200 m-9 -8 l9 8 l-9 8", t_second, LIME, 3),
    g("pop", t_second + 0.4, rect(218, 40, 124, 32, "none", 7, LW, 4)),
    g("pop", t_first, pill(24, 164, 152, 30, "saved result ✓", P, LIME, LIME, 13)),
    g("up", t_without, rect(8, 206, 168, 62, P, 12, LIME) + txt(92, 228, "with the key", 13, MUT) + txt(92, 256, "Alice " + num(WITH_KEY), 18, LIME, weight=600)),
    g("up", t_without + 0.4, rect(184, 206, 168, 62, P, 12, CORAL) + txt(268, 228, "without it", 13, MUT)),
    g("pop", t_twice, txt(268, 256, "Alice " + num(NO_KEY), 18, CORAL, weight=600)),
)

# ---------- 13 match bank ----------
t_zero, t_bank, t_line, t_diff, t_reach, t_flag, t_fix = (
    T(13, "add up to zero", 0.6), T(13, "keeps its own", 3.6), T(13, "line by line", 5.6), T(13, "one withdrawal differs", 7.2),
    T(13, "One deposit reached", 9.4), T(13, "Flag both", 11.6), T(13, "new entries", 13.8))
parts = [g("up", 0.2, rect(8, 8, 344, 222, P, 12, MID) + txt(48, 32, "ref", 13, MUT) + txt(150, 32, "we recorded", 13, LW, weight=600)
           + line("M18 42 H342", MID, 2)),
         g("up", t_bank, txt(250, 32, "bank says", 13, LW, weight=600))]
bad = 0
for i, (ref, ours, theirs, verdict) in enumerate(ROWS):
    y = 50 + 35 * i
    if verdict != "match":
        t = t_diff if verdict == "differs" else t_reach
        parts.append(g("fade", t, rect(16, y, 328, 30, "none", 7, CORAL, 2.5)))
    if verdict == "only-bank":
        parts.append(g("fade", t_reach, txt(48, y + 20, ref, 13, MUT, code=True) + txt(150, y + 20, "missing", 13, CORAL, weight=600)))
    else:
        parts.append(g("up", 0.4 + 0.1 * i, txt(48, y + 20, ref, 13, MUT, code=True) + txt(150, y + 20, sn(ours), 15, LW, weight=600)))
    parts.append(g("fade", t_bank + 0.15 * i if verdict != "only-bank" else t_reach,
                   txt(250, y + 20, sn(theirs), 15, CORAL if verdict != "match" else LW, weight=600)))
    if verdict == "match":
        parts.append(g("pop", t_line + 0.3 * i, tick(318, y + 15)))
    else:
        bad += 1
        parts.append(g("pop", t_diff if verdict == "differs" else t_reach + 0.4, cross(318, y + 15, 6)))
assert bad == FLAGGED
parts += [g("pop", t_flag, pill(96, 238, 168, 30, f"{FLAGGED} flags to explain", CORAL, CORAL, INK, 14)),
          cap("zero sum is not proof: compare", t_fix, y=290, fs=14),
          g("fade", t_zero, txt(342, 254, "sum 0 ✓", 13, LIME, "end", weight=600))]
figs["MatchBank"] = join(*parts)

# ---------- 14 cash out ----------
cues = [T(14, "Her request carries", 0.3), T(14, "In one step", 1.8), T(14, "The bank sends", 5.4), T(14, "The hold becomes", 7.6),
        T(14, "Her app retries", 10.0), T(14, "bank statement shows", 12.4)]
t_match = T(14, "it matches", 14.4)
STEPS = ["request with a key", "check, then hold", "bank sends, confirms", "hold becomes posted", "retry: same result", "statement agrees"]
parts = [g("fade", 0.1, line("M26 30 V235", MID, 4))]
for i, s in enumerate(STEPS):
    y = 12 + 41 * i
    parts.append(g("up", 0.2 + 0.08 * i, circle(26, y + 18, 12, P, MID) + txt(26, y + 23, str(i + 1), 13, MUT, weight=600)
                   + rect(46, y, 178, 36, P, 9, MID) + txt(56, y + 23, s, 13, LW, "start", weight=600)))
    parts.append(g("fade", cues[i], rect(46, y, 178, 36, "none", 9, LIME, 3) + circle(26, y + 18, 12, LIME) + txt(26, y + 23, str(i + 1), 13, G, weight=600)))
parts += [
    g("up", 0.3, rect(236, 12, 116, 150, P, 12, LW) + txt(294, 34, "Alice", 14, LW, weight=600) + txt(294, 60, "posted", 12, MUT)
      + txt(294, 116, "available", 12, MUT)),
    g("out", cues[3], txt(294, 86, num(WK_P), 24, LW, weight=600)),
    g("fade", cues[3] + 0.3, txt(294, 86, num(WK_P2), 24, LIME, weight=600)),
    g("out", cues[1] + 1.2, txt(294, 144, num(WK_P), 24, LW, weight=600)),
    g("fade", cues[1] + 1.5, txt(294, 144, num(WK_A), 24, LIME, weight=600)),
    g("up", cues[5], rect(236, 186, 116, 64, P, 12, MID) + txt(294, 208, "bank says", 12, MUT) + txt(294, 236, sn(STMT), 20, LW, weight=600)),
    g("pop", t_match, tick(336, 230)),
    cap("one key, one payment, checked", t_match + 0.3, y=284),
]
figs["CashOut"] = join(*parts)

# ---------- 15 both spend ----------
t_has, t_arrive, t_sees, t_append, t_clash, t_minus, t_lock, t_check, t_wait, t_seen30, t_ref = (
    T(15, "Alice has one", 0.3), T(15, "Withdrawals of", 1.4), T(15, "sees one hundred", 4.6), T(15, "appends new", 6.0),
    T(15, "Nothing clashes", 7.4), T(15, "ends at minus", 8.6), T(15, "lock her account", 10.2), T(15, "then check", 11.6),
    T(15, "the second waits", 12.8), T(15, "sees thirty", 14.0), T(15, "is refused", 15.0))
parts = [g("up", t_has, txt(12, 20, f"append only, Alice has {BOTH_SEE}", 13, MUT, "start", weight=600))]
for y, want in [(30, T1), (74, T2)]:
    late = 0.0 if want == T1 else 0.3
    parts.append(g("up", t_arrive + late, pill(12, y, 88, 34, f"take {want}", P, LW, LW, 14)))
    parts.append(g("pop", t_sees + late, txt(142, y + 22, f"sees {BOTH_SEE}", 13, LIME, weight=600)))
    parts.append(g("up", t_append + late, entry(184, y + 2, 92, "", sn(-want), CORAL)))
parts += [
    g("pop", t_clash, txt(230, 124, "no clash", 12, MUT)),
    g("pop", t_minus, pill(286, 48, 66, 42, num(BOTH_END), CORAL, CORAL, INK, 18)),
    line("M8 140 H352", MID, 2),
    g("up", t_lock, rect(12, 160, 22, 18, LIME, 4) + line("M17 160 v-5 a6 6 0 0 1 12 0 v5", LIME, 3)
      + txt(42, 175, "lock the account first", 13, LIME, "start", weight=600)),
]
h1, r1 = LOCKED[T1]
h2, r2 = LOCKED[T2]
parts += [
    g("up", t_lock + 0.3, pill(12, 190, 88, 34, f"take {T1}", P, LIME, LW, 14)),
    g("up", t_lock + 0.5, pill(12, 236, 88, 34, f"take {T2}", P, LW, LW, 14)),
    g("pop", t_check, txt(150, 212, f"sees {h1}", 13, LIME, weight=600)),
    g("pop", t_check + 0.5, txt(236, 212, r1 + " ✓", 14, LIME, weight=600)),
    during(t_wait, t_seen30, txt(150, 258, "waits", 13, MUT, weight=600)),
    g("fade", t_seen30 + 0.3, txt(150, 258, f"sees {h2}", 13, LIME, weight=600)),
    g("pop", t_ref, txt(236, 258, r2 + " ✗", 14, CORAL, weight=600)),
    g("pop", t_ref + 0.5, pill(286, 204, 66, 42, num(LOCK_END), LIME, LIME, G, 18)),
]
figs["BothSpend"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written")
