"""Generate the tk-why short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/tk-why/figures.py src/components/shorts/figures/tk-why
Every amount comes from sims/*.out, which scripts/lang/check.py checks against real runs. Animation timings
come from the narration's word timings in public/shorts/tk-why/audio/manifest.json; without it,
placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "tk-why"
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
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def one(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


EXP, BKS, NET, REPO = (read(n + ".out") for n in ("exposure", "books", "netting", "repo"))
PRICE = float(one(EXP, r"price ([\d.]+)")[0])
PATH = [float(x) for x in one(EXP, r"path (.*)")[0].split()]
END, GAP = one(EXP, r"end price ([\d.]+) replacement cost at settlement ([\d.]+)")
SENT, DUE, RISK, HRS = one(EXP, r"split cash sent (\d+) bonds due (\d+) principal at risk (\d+) hours (\d+)")
TRADES = [x.split(":") for x in one(BKS, r"trades (.*)")[0].split()]
BRK, BRK_A, BRK_B = one(BKS, r"separate books break trade (\d+) bank_a (\d+) bank_b (\d+)")
CUSTODIAN = [x.split(":") for x in one(BKS, r"custodian book (.*)")[0].split()]
NTRADES = [re.fullmatch(r"(\w)>(\w):(\d+)", x).groups() for x in one(NET, r"trades (.*)")[0].split()]
GROSS = int(one(NET, r"one at a time: A needs (\d+), B needs \d+")[0])
NETTED = int(one(NET, r"netted: A needs (\d+), B needs \d+")[0])
LOAN, MINUTES, INTEREST, REPAID = one(REPO, r"loan (\d+) minutes (\d+) interest ([\d.]+) repaid ([\d.]+)")
REQ, BONDS, FALLEN, CALL = one(REPO, r"required (\S+) bonds (\S+) fall 4 percent to (\S+) call (\S+)")
START, END_H, RATE = one(REPO, r"start hour (\d+) end hour (\d+) toy rate percent (\d+)")
CUSHION, FALL = one(REPO, r"cushion percent (\d+) fall percent (\d+)")
assert FALL == "4" and (START, END_H) == (SENT, DUE)
LOAN_M = int(LOAN) // 1_000_000
assert LOAN_M == int(RISK) == int(PRICE) and int(HRS) * 60 == int(MINUTES)
CASH = f"${LOAN_M}m"
OPEN, CLOSE = f"{START}:00", f"{END_H}:00"


# ---------- helpers ----------
def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("{", "&#123;").replace("}", "&#125;"))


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
    return drawn(body, d, color, w) + g("fade", d + 0.45, line(head, color, w))


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def bank(cx, y, name, w=92, h=42, fill=LW, ink=G):
    """A bank: a roof over a box, top of the roof at y."""
    roof = f'<path d="M{cx - w / 2 - 4:g} {y + 14} L{cx:g} {y} L{cx + w / 2 + 4:g} {y + 14} Z" fill="{fill}"/>'
    return roof + rect(cx - w / 2, y + 17, w, h - 6, fill, 5) + txt(cx, y + 17 + (h - 6) / 2 + 5, name, 14, ink, weight=600)


def coin(cx, cy, label=None, r=21, fill=LIME, ink=G, fs=12):
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{fill}"/>' + txt(cx, cy + 4.5, label or CASH, fs, ink, weight=600)


def bond(cx, cy, label="BOND", w=50, h=36, fill=WHITE, ink=G):
    return (rect(cx - w / 2, cy - h / 2, w, h, fill, 4)
            + txt(cx, cy + 1, label, 12, ink, weight=600)
            + rect(cx - w / 2 + 8, cy + 8, w - 16, 3, MID, 1))


def claim(cx, cy, label="CLAIM", w=52, h=36):
    return (rect(cx - w / 2, cy - h / 2, w, h, P, 4, LW, 2, True)
            + txt(cx, cy + 4.5, label, 12, LW, weight=600))


def tick(cx, cy, color=LIME, s=1.0):
    return line(f"M{cx - 7 * s:g} {cy:g} l{5 * s:g} {5 * s:g} l{10 * s:g} {-11 * s:g}", color, 3.5)


def cross(cx, cy, color=CORAL, r=7):
    return line(f"M{cx - r:g} {cy - r:g} l{2 * r:g} {2 * r:g} M{cx + r:g} {cy - r:g} l{-2 * r:g} {2 * r:g}", color, 3.5)


def clock(cx, cy, hour, r=24):
    ha = math.radians(hour % 12 * 30 - 90)
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{P}" stroke="{LW}" stroke-width="2.5"/>'
            + line(f"M{cx} {cy} L{cx + r * 0.55 * math.cos(ha):.1f} {cy + r * 0.55 * math.sin(ha):.1f}", LIME, 3.5)
            + line(f"M{cx} {cy} L{cx} {cy - r * 0.75:g}", LW, 2))


figs = {}

# ---------- cover ----------
figs["Cover"] = "\n".join([
    g("up", 0.1, bank(62, 34, "Bank A")),
    g("up", 0.1, bank(298, 34, "Bank B")),
    rect(14, 112, 332, 142, P, 14, MID),
    txt(180, 134, "one shared ledger", 14, LW, weight=600),
    g("pop", 0.6, coin(62, 178)),
    g("pop", 0.6, claim(298, 224)),
    arrow(92, 178, 286, 178, 0.9, LIME),
    arrow(264, 224, 74, 224, 0.9, LW),
    txt(180, 170, "cash", 12, MUT),
    txt(180, 216, "claim on bonds", 12, MUT),
    cap("Both legs, one step.", 1.6, y=284),
])

# ---------- card 2: short of cash ----------
t_bonds = T(2, "plenty of bonds", 0.8)
t_ten = T(2, "ten o'clock", 1.8)
t_short = T(2, "short of cash", 2.3)
t_three = T(2, "until three", 3.6)
t_night = T(2, "overnight deal", 5.0)
t_line = T(2, "credit line", 6.0)
t_cost = T(2, "costly and clumsy", 8.0)
stack = "".join(bond(250 + 13 * i, 128 - 9 * i, "BOND" if i == 2 else "", 58, 40)
                + rect(221 + 13 * i, 108 - 9 * i, 58, 40, "none", 4, MID) for i in range(3))
figs["ShortCash"] = "\n".join([
    g("up", 0.2, bank(264, 16, "Bank B")),
    g("pop", t_bonds, stack),
    g("fade", t_ten, clock(70, 62, int(START), 34)),
    g("fade", t_ten + 0.2, txt(70, 116, OPEN, 15, LW, code=True, weight=600)),
    g("fade", t_short, g("shake", t_short, pill(214, 154, 118, 30, "cash: 0", CORAL, CORAL, INK, 14))),
    g("fade", t_three, txt(70, 138, "needs it until", 13, MUT) + txt(70, 156, CLOSE, 15, LIME, code=True, weight=600)),
    arrow(118, 62, 196, 62, t_three, MUT, 2),
    g("fade", t_three, txt(157, 52, f"{HRS} hours", 12, MUT)),
    g("up", t_night, pill(12, 190, 162, 44, "overnight deal", P, MID, LW, 14)),
    g("up", t_line, pill(186, 190, 162, 44, "credit line for the day", P, MID, LW, 13)),
    g("pop", t_cost, txt(180, 262, "costly, and prone to friction", 14, CORAL, weight=600)),
    cap("Only a few hours. Why is that hard?", t_cost + 0.6, fs=14),
])

# ---------- card 4: the wait ----------
t_agree = T(4, "agrees on Monday", 0.4)
t_later = T(4, "comes later", 2.0)
t_us = T(4, "next business day", 3.6)
t_two = T(4, "Some markets take two", 6.0)
t_fail = T(4, "Bank B fails", 7.5)
t_toy = T(4, "two million more", 10.0)
t_risk = T(4, "replacement cost risk", 12.0)
xs = [44 + i * 270 / (len(PATH) - 1) for i in range(len(PATH))]


def py(p):
    return 164 - (p - PRICE) * 30


chart = []
span = max(t_two - t_later, 2.0)
for k in range(0, len(PATH) - 1, 6):
    pts = " ".join(f"{'M' if j == k else 'L'}{xs[j]:.1f} {py(PATH[j]):.1f}" for j in range(k, min(k + 7, len(PATH))))
    chart.append(drawn(pts, t_later + span * k / (len(PATH) - 1), LIME, 3))
figs["PriceWaits"] = "\n".join([
    g("up", t_agree, pill(12, 14, 160, 28, f"deal: bonds for {PRICE:g}m", P, LIME, LW, 13)),
    line(f"M44 {py(PRICE):g} H336", MID, 2, True),
    txt(12, py(PRICE) + 4, f"{PRICE:g}", 12, MUT, "start"),
    g("fade", t_later, txt(12, 66, "price of the same bonds, toy", 12, MUT, "start")),
    "\n".join(chart),
    line("M44 222 H336", LW, 2),
    line("M44 217 v10 M179 217 v10 M314 217 v10", LW, 2),
    txt(44, 244, "Mon", 13, LW, weight=600),
    txt(179, 244, "Tue", 13, LW, weight=600),
    txt(314, 244, "Wed", 13, LW, weight=600),
    g("fade", t_us, txt(179, 262, "US: next day", 12, LIME, weight=600)),
    g("fade", t_two, txt(308, 262, "some: two days", 12, LIME, weight=600)),
    g("fade", t_fail, g("shake", t_fail, pill(232, 14, 116, 28, "Bank B fails", CORAL, CORAL, INK, 13))),
    g("fade", t_toy, line(f"M320 {py(PRICE):g} V{py(float(END)):g}", CORAL, 4)
      + txt(348, py(float(END)) - 10, f"+{float(GAP):g}m", 14, CORAL, "end", weight=600)),
    cap("Replacement cost risk.", t_risk, y=290, color=CORAL, fs=14),
])

# ---------- card 5: split legs ----------
t_legs = T(5, "are its legs", 1.0)
t_cash = T(5, "sends the cash", 2.4)
t_due = T(5, "due at three", 3.8)
t_fail = T(5, "Bank B fails", 5.4)
t_whole = T(5, "whole amount", 7.0)
t_dvp = T(5, "delivery versus payment", 11.0)
t_move = T(5, "moving one leg", 9.0)
figs["SplitRisk"] = "\n".join([
    g("up", 0.1, bank(62, 14, "Bank A")),
    g("up", 0.1, bank(298, 14, "Bank B")),
    g("fade", t_legs, txt(180, 24, "leg 1: cash", 12, MUT) + txt(180, 42, "leg 2: bonds", 12, MUT)),
    move(t_cash, -206, 0, coin(270, 100)),
    g("fade", t_cash + 0.4, txt(62, 106, f"sent {OPEN}", 13, LW, weight=600)),
    g("fade", t_due, bond(320, 100) + txt(298, 138, f"due {CLOSE}", 13, MUT)),
    g("fade", t_fail, g("shake", t_fail, rect(250, 30, 96, 36, CORAL, 5) + txt(298, 53, "fails", 14, INK, weight=600))),
    line("M40 196 H320", LW, 2),
    line("M70 191 v10 M290 191 v10", LW, 2),
    txt(70, 216, f"{SENT}:00", 13, MUT, code=True),
    txt(290, 216, f"{DUE}:00", 13, MUT, code=True),
    g("fade", t_cash + 0.4, f'<rect class="grow" style="--d:{t_cash + 0.4:.2f}s" x="70" y="166" width="220" height="22" rx="4" fill="{CORAL}"/>'),
    g("fade", t_cash + 1.0, txt(180, 182, f"at risk: {int(RISK)}m for {HRS} hours", 14, INK, weight=600)),
    g("pop", t_whole, txt(180, 154, "principal risk", 15, CORAL, weight=600)),
    g("up", t_move, pill(30, 232, 300, 30, "one leg moves only if the other does", P, LIME, LW, 13)),
    cap("Delivery versus payment.", t_dvp, y=288),
])

# ---------- card 6: separate books ----------
t_keep = T(6, "each keep records", 1.6)
t_msg = T(6, "send messages", 3.4)
t_cmp = T(6, "compare them", 4.8)
t_typo = T(6, "typo shows up", 7.6)


def book(x, name, rows, t, sub=""):
    out = [rect(x, 40, 104, 152, P, 10, MID), txt(x + 52, 62, name, 14, LW, weight=600)]
    for i, (n, amt) in enumerate(rows):
        y = 74 + i * 34
        out.append(g("up", t + 0.2 * i, rect(x + 8, y, 88, 26, LW, 5) + txt(x + 52, y + 18, f"#{n}  {amt}m", 13, G, code=True)))
    return "".join(out)


b_rows = [(n, BRK_B if n == BRK else a) for n, a in TRADES]
flag_y = 74 + (int(BRK) - 1) * 34
figs["TwoBooks"] = "\n".join([
    txt(180, 22, "three separate books (toy)", 13, MUT),
    book(10, "Bank A", TRADES, t_keep),
    book(128, "Bank B", b_rows, t_keep),
    book(246, "Custodian", CUSTODIAN, t_keep),
    arrow(62, 200, 166, 214, t_msg, MUT, 2),
    arrow(298, 200, 194, 214, t_msg + 0.3, MUT, 2),
    g("fade", t_msg, txt(180, 228, "messages between them", 12, MUT)),
    g("fade", t_cmp, rect(10, flag_y - 3, 340, 32, "none", 6, LIME, 2, True)),
    g("fade", t_typo, g("shake", t_typo, rect(136, flag_y, 88, 26, CORAL, 5) + txt(180, flag_y + 18, f"#{BRK}  {BRK_B}m", 13, INK, code=True))),
    g("pop", t_typo + 0.5, txt(180, 250, f"#{BRK}: {BRK_A}m or {BRK_B}m?", 16, CORAL, weight=600)),
    cap("Reconciliation: matching the copies.", t_cmp, y=280, fs=14),
])

# ---------- card 7: one shared record ----------
t_tok = T(7, "as tokens", 2.0)
t_same = T(7, "same record", 4.0)
t_clock = T(7, "around the clock", 7.6)
rows = ""
for i, (n, a) in enumerate(TRADES):
    y = 126 + i * 30
    rows += g("up", t_same + 0.2 * i, rect(92, y, 176, 24, LW, 5) + txt(180, y + 17, f"#{n}  {a}m", 13, G, code=True))
figs["SharedRecord"] = "\n".join([
    g("up", 0.1, bank(52, 14, "Bank A", 80)),
    g("up", 0.1, bank(308, 14, "Bank B", 80)),
    rect(72, 86, 216, 138, P, 12, LIME),
    txt(180, 110, "one shared ledger", 14, LW, weight=600),
    g("pop", t_tok, coin(38, 140, "cash", 22)),
    g("pop", t_tok + 0.3, bond(322, 140)),
    g("fade", t_tok, txt(38, 182, "token", 12, MUT)),
    g("fade", t_tok + 0.3, txt(322, 182, "token", 12, MUT)),
    rows,
    arrow(52, 66, 88, 102, t_same, LIME),
    arrow(308, 66, 272, 102, t_same, LIME),
    g("fade", t_clock, clock(128, 254, 2, 20) + txt(158, 259, "could run around the clock", 13, LW, "start")),
    cap("No two copies to match.", t_same + 0.9, y=294, fs=14),
])

# ---------- card 8: atomic ----------
t_swap = T(8, "swap in a single step", 2.2)
t_atom = T(8, "atomic settlement", 4.4)
t_nocash = T(8, "has no cash", 6.2)
t_stay = T(8, "stay put", 7.4)
figs["BothOrNeither"] = "\n".join([
    g("up", 0.1, bank(62, 6, "Bank A")),
    g("up", 0.1, bank(298, 6, "Bank B")),
    txt(180, 80, "trade 1", 13, MUT),
    move(t_swap, -200, 0, coin(280, 102)),
    move(t_swap, 200, 0, bond(80, 102)),
    g("pop", t_swap + 0.7, tick(180, 106, LIME, 1.5)),
    g("fade", t_atom, txt(180, 138, "atomic: all legs, or none", 14, LIME, weight=600)),
    line("M20 152 H340", MID, 2, True),
    g("fade", t_nocash, txt(180, 170, "trade 2", 13, MUT)),
    g("fade", t_nocash, f'<circle cx="80" cy="200" r="28" fill="none" stroke="{CORAL}" stroke-width="3" stroke-dasharray="5 4"/>'
      + txt(80, 204.5, "no cash", 12, CORAL, weight=600)),
    g("fade", t_nocash, bond(280, 200)),
    arrow(114, 192, 160, 192, t_nocash + 0.4, CORAL),
    arrow(252, 208, 200, 208, t_nocash + 0.4, CORAL),
    g("fade", t_stay, g("shake", t_stay, cross(180, 200, CORAL, 12))),
    g("fade", t_stay, txt(180, 250, "nothing moves", 15, CORAL, weight=600)),
    cap("Never one leg alone.", t_stay + 0.6, y=284),
])

# ---------- card 9: repo ----------
t_sell = T(9, "sells bonds", 1.0)
t_back = T(9, "buy them back", 3.0)
t_loan = T(9, "secured loan", 5.4)
t_int = T(9, "repo interest", 7.0)
t_never = T(9, "never pays", 8.4)
figs["RepoLoan"] = "\n".join([
    txt(12, 20, "start", 14, LIME, "start", weight=600),
    g("up", 0.1, bank(52, 26, "Bank A", 76)),
    g("up", 0.1, bank(308, 26, "Bank B", 76)),
    g("fade", t_sell, arrow(262, 44, 98, 44, None, LW) + bond(180, 44)),
    g("fade", t_sell + 0.6, arrow(98, 90, 262, 90, None, LIME) + coin(180, 90, "cash", 16, fs=12)),
    line("M12 122 H348", MID, 2, True),
    g("fade", t_back, txt(12, 144, "later", 14, LIME, "start", weight=600)),
    g("fade", t_back, bank(52, 150, "Bank A", 76) + bank(308, 150, "Bank B", 76)),
    g("fade", t_back + 0.4, arrow(98, 168, 262, 168, None, LW) + bond(180, 168)),
    g("fade", t_back + 0.8, arrow(262, 214, 98, 214, None, LIME) + pill(130, 200, 100, 28, "cash + more", LIME, LIME, G, 12)),
    g("pop", t_int, txt(180, 248, "the extra is the repo interest", 13, LW)),
    g("fade", t_loan, txt(180, 118, "bonds stand behind the cash", 13, MUT)),
    g("fade", t_never, txt(180, 272, "no repayment? Bank A sells the bonds", 13, CORAL, weight=600)),
    cap("A secured loan, in effect.", t_loan, y=294, fs=14),
])

# ---------- card 10: get ready ----------
t_bonds = T(10, "sets bonds aside", 3.0)
t_claim = T(10, "records a claim", 4.6)
t_cash = T(10, "moves cash", 6.4)
t_sign = T(10, "both sign", 8.6)


def ledger_panel(y=96, h=100):
    return (rect(14, y, 332, h, P, 12, MID) + txt(180, y + 20, "the ledger", 13, MUT)
            + txt(92, y + h - 10, "Bank A's side", 12, MUT) + txt(268, y + h - 10, "Bank B's side", 12, MUT))


figs["GetReady"] = "\n".join([
    g("up", 0.1, bank(62, 4, "Bank A")),
    g("up", 0.1, bank(298, 4, "Bank B")),
    ledger_panel(),
    rect(214, 214, 122, 58, "none", 10, LW),
    txt(275, 289, "custodian", 12, MUT),
    g("fade", t_bonds, bond(275, 243)),
    g("fade", t_bonds + 0.5, rect(318, 222, 14, 12, LIME, 2) + line("M321 222 v-4 a4 4 0 0 1 8 0 v4", LIME, 2.5)),
    g("fade", t_claim, arrow(330, 214, 298, 158, None, LIME)),
    g("pop", t_claim + 0.4, claim(268, 148)),
    move(t_cash, -30, -72, coin(92, 148)),
    g("fade", t_cash + 0.4, txt(180, 152, "deposit account", 12, LIME)),
    g("pop", t_sign, tick(62, 80, LIME) + tick(298, 80, LIME)),
    g("fade", t_sign, txt(180, 80, "terms signed", 13, LIME, weight=600)),
    g("fade", t_bonds, txt(96, 232, "bonds set", 13, LW) + txt(96, 250, "aside and checked", 13, LW)),
])

# ---------- card 11: ten o'clock ----------
t_time = T(11, "agreed time", 0.6)
t_once = T(11, "at once", 3.4)
t_out = T(11, "ordinary account", 7.0)
figs["CashSwaps"] = "\n".join([
    g("up", 0.1, bank(62, 4, "Bank A")),
    g("up", 0.1, bank(298, 4, "Bank B")),
    g("fade", t_time, clock(180, 40, int(START), 26) + txt(180, 84, OPEN, 15, LW, code=True, weight=600)),
    ledger_panel(),
    move(t_once, 176, 0, claim(92, 148)),
    move(t_out, 0, -96, move(t_once, -200, 0, coin(292, 244))),
    g("pop", t_once + 0.7, tick(180, 150, LIME, 1.5)),
    g("fade", t_out, rect(250, 216, 88, 56, "none", 10, LW, 2, True) + txt(178, 240, "Bank B's", 13, MUT) + txt(178, 258, "ordinary account", 13, MUT)),
    cap("Cash and claim, together.", t_once + 0.9, y=292, fs=14),
])

# ---------- card 12: three o'clock ----------
t_fill = T(12, "puts the cash", 1.0)
t_code = T(12, "smart contract", 4.0)
t_swap = T(12, "swaps again", 6.0)
t_min = T(12, "to the minute", 10.0)
int_txt = f"{float(INTEREST):,.2f}"
figs["CodeUnwinds"] = "\n".join([
    g("up", 0.1, bank(62, 4, "Bank A")),
    g("up", 0.1, bank(298, 4, "Bank B")),
    clock(180, 40, int(END_H), 26),
    txt(180, 84, CLOSE, 15, LW, code=True, weight=600),
    ledger_panel(),
    move(t_swap, -176, 0, claim(268, 148)),
    move(t_swap, 200, 0, move(t_fill, 33, 83, coin(92, 148, f"{LOAN_M}m+", fs=12))),
    rect(204, 207, 148, 48, "none", 10, LW, 2, True),
    txt(256, 235, "ordinary account", 12, MUT),
    g("up", t_code, pill(14, 206, 180, 30, f"at {CLOSE}: swap back", P, LIME, LW, 13)),
    g("pop", t_swap + 0.7, tick(180, 150, LIME, 1.5)),
    g("fade", t_min, txt(180, 270, f"{MINUTES} minutes of interest: ${int_txt}", 13, LW, weight=600)
      + txt(180, 288, f"toy rate of {RATE}% a year", 12, MUT)),
])

# ---------- card 13: margin call ----------
t_lose = T(13, "lose value", 1.0)
t_ask = T(13, "ask for more", 3.0)
t_code = T(13, "Code on the ledger", 5.4)
t_fall = T(13, "bonds fall", 7.8)
t_call = T(13, "four million more", 9.6)
SC = 2.8          # px per million
x0 = 20
need_x = x0 + float(REQ) * SC
full_w = float(BONDS) * SC
fall_w = float(FALLEN) * SC
figs["MarginCall"] = "\n".join([
    txt(20, 30, f"loan: {LOAN_M}m", 14, LW, "start", weight=600),
    rect(x0, 40, LOAN_M * SC, 22, MID, 4),
    txt(20, 100, "value of the bonds held", 14, LW, "start", weight=600),
    line(f"M{need_x:.1f} 108 V176", LIME, 2.5, True),
    txt(need_x + 4, 100, f"need {float(REQ):g}", 13, LIME, "end", weight=600),
    during(0.2, t_fall, rect(x0, 118, full_w, 36, LW, 4) + txt(x0 + full_w / 2, 142, f"{float(BONDS):g}m", 16, G, weight=600)),
    g("fade", t_fall, rect(x0, 118, fall_w, 36, LW, 4) + txt(x0 + fall_w / 2, 142, f"{float(FALLEN):g}m", 16, G, weight=600)),
    during(t_fall, t_call + 0.8, rect(x0 + fall_w, 118, full_w - fall_w, 36, CORAL, 2)),
    g("fade", t_call + 0.8, rect(x0 + fall_w, 118, full_w - fall_w, 36, LIME, 2)),
    g("up", t_code, pill(20, 186, 320, 30, f"rule in code: bonds worth {CUSHION}% of loan", P, LIME, LW, 13)),
    g("fade", t_ask, txt(180, 82, "a margin call asks for more", 12, MUT)),
    g("pop", t_call, pill(92, 228, 176, 32, f"margin call: {float(CALL):g}m", CORAL, CORAL, INK, 14)),
    g("fade", t_call + 0.8, bond(318, 244, "+BOND", 56, 36)),
    cap("Checked by a rule, not by hand.", t_call + 1.2, y=290, fs=14),
])

# ---------- card 14: netting ----------
t_net = T(14, "add up the day's trades", 1.6)
t_diff = T(14, "pay only the difference", 3.2)
t_once = T(14, "each at once", 5.0)
t_need = T(14, "twenty million", 8.0)
t_full = T(14, "one hundred million", 10.0)
out = [txt(180, 20, "one day of trades (toy, millions)", 13, MUT)]
for i, (p, q, a) in enumerate(NTRADES):
    y = 34 + i * 30
    left = p == "A"
    body = (txt(62, y + 16, "Bank A", 13, LW, weight=600) + txt(298, y + 16, "Bank B", 13, LW, weight=600)
            + (arrow(100, y + 11, 260, y + 11, None, LIME if left else LW, 2) if left else arrow(260, y + 11, 100, y + 11, None, LW, 2))
            + rect(160, y, 40, 22, P, 5) + txt(180, y + 16, a, 13, LW, code=True, weight=600))
    out.append(g("up", 0.4 + 0.5 * i, body))
SC2 = 2.2
out += [
    g("fade", t_diff, txt(20, 180, "netting: pay the difference once", 13, LW, "start", weight=600)),
    g("fade", t_need, f'<rect class="grow" style="--d:{t_need:.2f}s" x="20" y="188" width="{NETTED * SC2:g}" height="26" rx="4" fill="{LIME}"/>'
      + txt(28 + NETTED * SC2, 206, f"A needs {NETTED}m", 14, LIME, "start", weight=600)),
    g("fade", t_once, txt(20, 240, "one at a time: full cash up front", 13, LW, "start", weight=600)),
    g("fade", t_full, f'<rect class="grow" style="--d:{t_full:.2f}s" x="20" y="248" width="{GROSS * SC2:g}" height="26" rx="4" fill="{CORAL}"/>'
      + txt(28 + GROSS * SC2, 266, f"A needs {GROSS}m", 14, CORAL, "start", weight=600)),
]
figs["NettingCash"] = "\n".join(out)

# ---------- card 15: the token is not the bond ----------
t_claim = T(15, "moved a claim", 0.6)
t_stay = T(15, "stay with the custodian", 2.2)
t_law = T(15, "depends on the law", 5.0)
t_match = T(15, "fail to match", 6.8)
t_rec = T(15, "outside records", 9.0)
figs["TokenNotBond"] = "\n".join([
    rect(14, 12, 214, 96, P, 12, MID),
    txt(121, 34, "the ledger", 13, MUT),
    g("pop", t_claim, claim(121, 70, "CLAIM", 80, 40)),
    g("fade", t_stay, rect(48, 186, 146, 74, "none", 12, LW) + txt(121, 280, "custodian", 13, MUT)),
    g("fade", t_stay, f'<g class="gone" style="--d:{t_match:.2f}s">' + bond(121, 223, "BOND", 80, 46) + "</g>"),
    during(t_stay, t_match, line("M121 108 V186", LIME, 3, True)),
    g("fade", t_match, line("M121 108 V134 M121 164 V186", CORAL, 3, True) + cross(121, 149, CORAL, 10)),
    g("fade", t_match, txt(204, 226, "missing?", 14, CORAL, "start", weight=600)),
    g("up", t_law, rect(248, 42, 100, 92, WHITE, 6) + txt(298, 66, "law", 14, G, weight=600)
      + txt(298, 90, "does the", 12, G) + txt(298, 106, "claim hold?", 12, G)
      + rect(264, 118, 68, 3, MID, 1)),
    g("fade", t_rec, txt(298, 170, "records outside", 12, LIME, weight=600) + txt(298, 188, "the ledger", 12, LIME, weight=600)
      + txt(298, 206, "still matter", 12, LIME, weight=600)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures")
