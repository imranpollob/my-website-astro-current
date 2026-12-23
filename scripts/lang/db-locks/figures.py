"""Generate the db-locks short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/db-locks/figures.py src/components/shorts/figures/db-locks
Balances and counts come from the toy lock manager in sims/ (checked by scripts/lang/check.py).
Animation timings come from the narration's word timings in public/shorts/db-locks/audio/manifest.json;
without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "db-locks"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- numbers from the sims (their .out files, compared by check.py) ----------
def read_out(name):
    return dict((l.split()[0], l.split()[1:]) for l in open(os.path.join(HERE, "sims", name)).read().split("\n") if l)


CASE, MANY = read_out("case.out"), read_out("many.out")
A3, A8 = map(int, CASE["start"])
D3, D8 = map(int, CASE["after_both_debits"])
B3, B8 = map(int, CASE["after_abort"])
C3, C8 = map(int, CASE["after_first_commit"])
E3, E8, TOTAL = int(CASE["end"][0]), int(CASE["end"][1]), int(CASE["end"][3])
AMT1, AMT2 = A3 - D3, A8 - D8
assert (AMT1, AMT2, B8, E3, E8, TOTAL) == (10, 5, 50, 95, 55, 150)      # the spoken numbers
ROUNDS, ACCOUNTS, AT_ONCE = int(MANY["rounds"][0]), int(MANY["rounds"][2]), int(MANY["rounds"][4])
SRC_LOOP, _, SRC_WAIT = map(int, MANY["source_first"])
LOW_LOOP, _, LOW_WAIT = map(int, MANY["lower_first"])
ODD_LOOP = int(MANY["one_odd_job"][0])
IDS = [int(x) for x in MANY["account_ids"]]
assert len(IDS) == ACCOUNTS
HELD = dict(zip(CASE["ring_holds"][::2], CASE["ring_holds"][1::2]))
assert (ROUNDS, ACCOUNTS, AT_ONCE, LOW_LOOP) == (10_000, 5, 4, 0) and SRC_WAIT == LOW_WAIT
assert round(SRC_LOOP, -2) == 2200 and round(ODD_LOOP, -2) == 2300       # "about twenty two / three hundred"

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
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def out(d, inner):
    return g("out", d, inner)


def swap(t, old, new):
    """old is replaced by new at time t."""
    return out(t, old) + fade(t + 0.3, new)


def move(d, dx, dy, inner):
    return fade(d, g("move", d, inner, f";--dx:{dx}px;--dy:{dy}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", code=False):
    return txt(x, y, s, fs, fill, anchor, code, 600)


def line(x1, y1, x2, y2, color=MID, w=2):
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def arrow(x1, y1, x2, y2, color=LW, d=None, w=3):
    """A line with a head at (x2, y2). With d, it draws itself from that time."""
    a = math.atan2(y2 - y1, x2 - x1)
    hx = [(x2 - 9 * math.cos(a + s), y2 - 9 * math.sin(a + s)) for s in (0.5, -0.5)]
    head = f'<path d="M{hx[0][0]:.1f} {hx[0][1]:.1f} L{x2:g} {y2:g} L{hx[1][0]:.1f} {hx[1][1]:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    path = f'd="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"'
    if d is None:
        return f"<path {path}/>" + head
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" {path}/>' + fade(d + 0.55, head)


def caption(s, d, color=LIME, y=286, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def padlock(x, y, color=LIME):
    """A small closed padlock, 18 wide and 22 tall, top left at (x, y)."""
    return (f'<path d="M{x + 4:g} {y + 11:g} v-4 a5 5 0 0 1 10 0 v4" fill="none" stroke="{color}" stroke-width="3"/>'
            + rect(x, y + 10, 18, 13, color, 3))


# ---------- the picture that returns: two rows in the middle, a transfer on each side ----------
RX, RW, RH = 118, 124, 56
Y3, Y8 = 34, 176             # top row, bottom row
TW, TH = 88, 48
LX, RXT, TY = 8, 264, 108    # left pill, right pill


def row(y, name, value=None, stroke=MID, value_svg=None):
    s = rect(RX, y, RW, RH, P, 10, stroke)
    if value is None and value_svg is None:
        return s + bold(180, y + 43, name, 15)
    return s + txt(180, y + 19, name, 12, MUT) + (value_svg or num(y, value))


def num(y, value, color=LW):
    return bold(180, y + 46, value, 23, color, code=True)


def tbox(x, name, sub, color=LIME, ink=LW, fill=P):
    return (rect(x, TY, TW, TH, fill, 10, color) + bold(x + TW / 2, TY + 20, name, 14, ink)
            + txt(x + TW / 2, TY + 38, sub, 12, ink, code=True))


def t1(sub="3 → 8", color=LIME):
    return tbox(LX, "transfer 1", sub, color)


def t2(sub="8 → 3", color=LW):
    return tbox(RXT, "transfer 2", sub, color)


# The four arrows of the diamond. Each: start, end, and where its label sits.
ARROWS = {
    ("L", 3): ((52, TY - 4), (RX - 4, Y3 + 30), (50, 66)),
    ("L", 8): ((52, TY + TH + 4), (RX - 4, Y8 + 26), (50, 204)),
    ("R", 3): ((308, TY - 4), (RX + RW + 4, Y3 + 30), (310, 66)),
    ("R", 8): ((308, TY + TH + 4), (RX + RW + 4, Y8 + 26), (310, 204)),
}


def holds(side, r, d=None, label=True, color=None):
    a, b, (lx, ly) = ARROWS[(side, r)]
    color = color or (LIME if side == "L" else LW)
    s = arrow(*a, *b, color, d)
    if label:
        t = bold(lx, ly, "holds", 12, color)
        s += t if d is None else fade(d + 0.3, t)
    lock = padlock(RX + 6 if side == "L" else RX + RW - 24, (Y3 if r == 3 else Y8) + 4, color)
    return s + (lock if d is None else pop(d + 0.4, lock))


def wants(side, r, d=None, label="wants"):
    a, b, (lx, ly) = ARROWS[(side, r)]
    s = arrow(*a, *b, CORAL, d)
    t = bold(lx, ly, label, 12, CORAL)
    return s + (t if d is None else fade(d + 0.3, t))


def stuck_mark(word="deadlock"):
    return rect(132, 118, 96, 30, CORAL, 15) + bold(180, 138, word, 14, INK)


figs = {}


def put(name, *parts):
    figs[name] = "\n".join(parts)


# 1. Cover.
put("Cover",
    row(Y3, "account 3"), row(Y8, "account 8"), t1(), t2(),
    holds("L", 3, .2), holds("R", 8, .5), wants("L", 8, 1.0), wants("R", 3, 1.3),
    pop(2.0, stuck_mark()),
    caption("Each one waits for the other.", 2.3, y=264, fs=15))


# 2. The puzzle: money taken out, and it never arrives.
def acct(x, name, value_svg):
    return rect(x, 70, 108, 92, P, 12, MID) + txt(x + 54, 96, name, 13, MUT) + value_svg


def bignum(x, v, color=LW):
    return bold(x + 54, 140, v, 32, color, code=True)


def coin(x, y, v, color):
    return f'<circle cx="{x}" cy="{y}" r="17" fill="{color}"/>' + bold(x, y + 5, v, 14, G, code=True)


t_ten = T(2, "ten coins", 4)
t_five = T(2, "five go", 6)
t_takes = T(2, "takes its money", 9)
t_stop = T(2, "both just stop", 11)
t_crash = T(2, "Nothing has", 12.5)
put("TwoTransfers",
    txt(180, 30, "two accounts of the exchange", 13, MUT),
    acct(12, "account 3", swap(t_takes, bignum(12, A3), bignum(12, D3, CORAL))),
    acct(240, "account 8", swap(t_takes + .4, bignum(240, A8), bignum(240, D8, CORAL))),
    arrow(126, 82, 232, 82, LIME, t_ten), fade(t_ten, bold(180, 62, f"{AMT1} coins", 13, LIME)),
    arrow(234, 150, 128, 150, LW, t_five), fade(t_five, bold(180, 184, f"{AMT2} coins", 13, LW)),
    move(t_takes, -44, 0, coin(172, 82, AMT1, LIME)),
    move(t_takes + .4, 44, 0, coin(188, 150, AMT2, LW)),
    pop(t_stop, pill(30, 196, 132, 34, "transfer 1 waits", P, CORAL, CORAL, 13)),
    pop(t_stop + .25, pill(198, 196, 132, 34, "transfer 2 waits", P, CORAL, CORAL, 13)),
    caption("Nothing crashed. Nothing moves.", t_crash, y=268, color=CORAL, fs=15))

# 4. A writer locks the row.
t_read = T(4, "readers", 1.2)
t_two = T(4, "Two writers", 3.5)
t_lock = T(4, "locks it", 7)
t_wait = T(4, "second waits", 10.5)
t_back = T(4, "key comes back", 12.5)
t_commit = T(4, "commits", 14)


def writer(x, name, color):
    return rect(x, 132, 80, 46, P, 10, color) + bold(x + 40, 160, name, 14)


put("RowLock",
    fade(t_read, rect(118, 18, 124, 38, G, 10, MUT) + txt(180, 42, "a reader", 14, LW)),
    arrow(180, 60, 180, 120, MUT, t_read + .4),
    fade(t_read + .9, bold(188, 96, "no wait ✓", 13, LIME, "start")),
    rect(112, 126, 136, 58, LW, 10) + bold(180, 162, "Alice's row", 15, G),
    fade(t_two, writer(8, "writer 1", LIME) + writer(272, "writer 2", LW)),
    out(t_commit, arrow(90, 155, 109, 155, LIME, t_lock - .3)),
    out(t_commit, pop(t_lock, padlock(120, 100, LIME))),
    fade(t_wait, out(t_commit + .2, bold(312, 202, "waits", 14, CORAL) + arrow(270, 155, 251, 155, CORAL))),
    fade(t_commit, bold(52, 202, "committed ✓", 13, LIME)),
    fade(t_commit + .6, arrow(270, 155, 251, 155, LW) + bold(312, 202, "my turn", 14, LW)),
    pop(t_commit + .6, padlock(222, 100, LW)),
    caption("One writer at a time per row.", t_back, y=254, fs=15))

# 5. Alice and Bob: the circle.
t_a = T(5, "Alice's key", 2)
t_b = T(5, "Bob's", 3)
t_wb = T(5, "asks for Bob's", 4.5)
t_wa = T(5, "second asks", 6.5)
t_nei = T(5, "Neither gives", 8)
t_dead = T(5, "circle", 12)
put("EachHoldsOne",
    row(Y3, "Alice's row"), row(Y8, "Bob's row"),
    tbox(LX, "writer 1", "pays Bob", LIME), tbox(RXT, "writer 2", "pays Alice", LW),
    holds("L", 3, t_a - .3), holds("R", 8, t_b - .3), wants("L", 8, t_wb), wants("R", 3, t_wa),
    fade(t_nei, txt(180, 137, "both wait", 13, CORAL)),
    pop(t_dead, stuck_mark()),
    caption("A deadlock: a circle of waiting.", t_dead + .4, y=264, fs=15))

# 6. The exchange: each takes its source first.
t_3 = T(6, "takes ten", 2.5)
t_l3 = T(6, "locks three", 4.5)
t_5 = T(6, "takes five", 6)
t_l8 = T(6, "locks eight", 7.5)
t_r8 = T(6, "reaches for eight", 9.5)
t_r3 = T(6, "second for three", 11)
t_luck = T(6, "unlucky timing", 12.5)
t_test = T(6, "slip past testing", 14)
put("SourceFirst",
    row(Y3, "account 3", value_svg=swap(t_l3 + .1, num(Y3, A3), num(Y3, D3, CORAL))),
    row(Y8, "account 8", value_svg=swap(t_l8 + .1, num(Y8, A8), num(Y8, D8, CORAL))),
    t1(), t2(),
    holds("L", 3, t_l3 - .4), holds("R", 8, t_l8 - .4), wants("L", 8, t_r8), wants("R", 3, t_r3),
    pop(t_r3 + .8, stuck_mark()),
    caption("Only if both lock before either ends.", t_luck, y=264, color=LW),
    fade(t_test, txt(180, 286, "Tests can miss it.", 13, CORAL, weight=600)))

# 7. The waits-for graph, three transfers in a ring.
NODES = {n: (x, y, f"holds {HELD[n]}") for n, x, y in (("T1", 180, 50), ("T2", 290, 178), ("T3", 70, 178))}


def node(name, color=LIME):
    x, y, sub = NODES[name]
    return rect(x - 42, y - 26, 84, 52, P, 26, color) + bold(x, y - 3, name, 16) + txt(x, y + 16, sub, 12, MUT)


E12, E23, E31 = (218, 70, 272, 148), (244, 178, 118, 178), (90, 148, 144, 70)
t_draw = T(7, "draw an arrow", 2)
t_loop = T(7, "A loop", 6)
t_two7 = T(7, "two transactions", 9.5)
t_three = T(7, "or three", 10.5)
t_pg = T(7, "Postgres waits", 12.5)
t_sec = T(7, "one second", 14.5)
t_cost = T(7, "costs work", 17.5)
put("WaitsFor",
    node("T1"), node("T2"), node("T3"),
    arrow(*E12, LW, t_draw), fade(t_draw + .4, txt(252, 100, "waits for", 12, LW, "start")),
    arrow(*E23, LW, t_draw + .8), fade(t_draw + 1.2, txt(181, 196, "waits for", 12, LW)),
    out(t_loop - .1, fade(t_draw + 1.7, txt(180, 126, "a queue: fine", 14, LIME, weight=600))),
    arrow(*E31, CORAL, t_loop),
    fade(t_loop + .6, txt(108, 100, "waits for", 12, CORAL, "end")),
    fade(t_loop + .9, arrow(*E12, CORAL) + arrow(*E23, CORAL) + node("T1", CORAL) + node("T2", CORAL) + node("T3", CORAL)),
    pop(t_loop + 1.1, txt(180, 126, "a loop: stuck", 15, CORAL, weight=600)),
    fade(t_pg, rect(46, 218, 268, 40, G, 12, MUT)
         + f'<circle cx="72" cy="238" r="13" fill="none" stroke="{LW}" stroke-width="2.5"/>' + line(72, 238, 72, 229, LW, 2.5) + line(72, 238, 79, 238, LW, 2.5)),
    fade(t_sec, txt(194, 243, "wait 1 s, then check", 14, LW, weight=600)),
    caption("1 s is the Postgres default.", t_cost, y=286, color=LW, fs=13))

# 8. Cancel one.
t_pick = T(8, "cancels it", 2.5)
t_rel = T(8, "lock is released", 4)
t_undo = T(8, "back to fifty", 7.5)
t_gets = T(8, "gets the row", 9.5)
t_com = T(8, "commits", 10.5)
t_hard = T(8, "count on which", 12)
start_holds = holds("R", 8)
put("CancelOne",
    row(Y3, "account 3", D3),
    row(Y8, "account 8", value_svg=out(t_undo, num(Y8, D8, CORAL))
        + fade(t_undo + .3, out(t_com + .2, num(Y8, B8))) + fade(t_com + .5, num(Y8, C8, LIME))),
    t1(), t2(),
    out(t_com + .4, holds("L", 3)),
    out(t_gets, wants("L", 8)),
    out(t_rel, start_holds),
    out(t_pick, wants("R", 3)),
    out(t_pick, stuck_mark()),
    fade(t_pick, rect(RXT, TY, TW, TH, P, 10, CORAL) + bold(RXT + TW / 2, TY + 20, "cancelled", 14, CORAL) + txt(RXT + TW / 2, TY + 38, "8 → 3", 12, CORAL, code=True)),
    fade(t_undo, txt(308, 180, "undone", 13, CORAL, weight=600)),
    out(t_com + .4, holds("L", 8, t_gets)),
    fade(t_com + .2, rect(LX, TY, TW, TH, LIME, 10) + bold(LX + TW / 2, TY + 20, "committed", 14, G) + txt(LX + TW / 2, TY + 38, "3 → 8 ✓", 12, G, code=True)),
    caption("Which one loses: don't count on it.", t_hard, y=264, color=LW))

# 9. Retry the whole transfer.
t_err = T(9, "an error", 1)
t_again = T(9, "Run all of it", 3.5)
t_first = T(9, "first step", 5)
t_free = T(9, "nothing is in", 8)
t_95 = T(9, "ninety five", 10.5)
t_55 = T(9, "fifty five", 12.5)
t_150 = T(9, "one hundred and fifty", 14.5)


def rtwo(state_cls, a, b):
    return tbox(RXT, a, b, state_cls)


put("RetryWhole",
    row(Y3, "account 3", value_svg=swap(t_95, num(Y3, C3), num(Y3, E3, LIME))),
    row(Y8, "account 8", value_svg=swap(t_55, num(Y8, C8), num(Y8, E8, LIME))),
    tbox(LX, "transfer 1", "done ✓", MID, MUT),
    out(t_again, fade(t_err, rect(RXT, TY, TW, TH, CORAL, 10) + bold(RXT + TW / 2, TY + 20, "error", 14, INK) + txt(RXT + TW / 2, TY + 38, "deadlock", 12, INK))),
    fade(t_again + .3, tbox(RXT, "retry", "8 → 3", LW)),
    out(t_150 - .5, holds("R", 8, t_first)), out(t_150 - .5, holds("R", 3, t_first + 1.2)),
    fade(t_150 - .2, rect(RXT, TY, TW, TH, LIME, 10) + bold(RXT + TW / 2, TY + 20, "committed", 14, G) + txt(RXT + TW / 2, TY + 38, "8 → 3 ✓", 12, G, code=True)),
    fade(t_free, txt(62, 204, "nothing held", 12, MUT)),
    fade(t_150, bold(180, 262, f"{E3} + {E8} = {TOTAL} ✓", 19, LIME, code=True)),
    caption("Redo every step, from the first.", t_again + .5, y=288, color=LW))

# 10. Lower number first.
t_form = T(10, "stop the loop", 1)
t_both = T(10, "Both transfers lock", 3)
t_wait = T(10, "waits at three", 8)
t_none = T(10, "holding nothing", 9.5)
t_fin = T(10, "first finishes", 11)
t_then = T(10, "then the second", 12.5)
t_high = T(10, "higher number", 14.5)
put("LowerFirst",
    row(Y3, "account 3", value_svg=out(t_fin + .4, num(Y3, A3)) + fade(t_fin + .7, out(t_then + 1.4, num(Y3, C3))) + fade(t_then + 1.7, num(Y3, E3, LIME))),
    row(Y8, "account 8", value_svg=out(t_fin + .4, num(Y8, A8)) + fade(t_fin + .7, out(t_then + 1.4, num(Y8, C8))) + fade(t_then + 1.7, num(Y8, E8, LIME))),
    t1("3 then 8"), t2("3 then 8"),
    out(t_fin + .6, holds("L", 3, t_both)),
    out(t_fin + .6, holds("L", 8, t_both + 1.6)),
    out(t_then, wants("R", 3, t_wait - .3, "waits")),
    out(t_then, fade(t_none, txt(308, 176, "holds", 12, MUT) + txt(308, 191, "nothing", 12, MUT))),
    fade(t_fin + .9, rect(LX, TY, TW, TH, LIME, 10) + bold(LX + TW / 2, TY + 20, "committed", 14, G) + txt(LX + TW / 2, TY + 38, "✓", 14, G)),
    out(t_then + 2.2, holds("R", 3, t_then)), out(t_then + 2.2, holds("R", 8, t_then + .5)),
    fade(t_then + 2.5, rect(RXT, TY, TW, TH, LIME, 10) + bold(RXT + TW / 2, TY + 20, "committed", 14, G) + txt(RXT + TW / 2, TY + 38, "✓", 14, G)),
    caption("Lower first: waits never circle back.", t_high, y=264))

# 11. Count it.
t_four = T(11, "four transfers", 1.5)
t_five11 = T(11, "five accounts", 3)
t_ten11 = T(11, "ten thousand", 4.5)
t_src = T(11, "Locking the source", 6)
t_2200 = T(11, "twenty two hundred", 9)
t_low = T(11, "lower number", 11)
t_none11 = T(11, "in none", 12.5)
t_line = T(11, "waited in line", 14)
BX, BMAX = 130, 150
bw = BMAX * SRC_LOOP / 2500
chips = "".join(pill(16 + 34 * i, 16, 30, 26, a, LW, LW, G, 13, True) for i, a in enumerate(IDS))
moves = "".join(arrow(212 + 34 * i, 29, 236 + 34 * i, 29, LIME, None, 2.5) for i in range(AT_ONCE))
put("CountRounds",
    fade(t_five11, chips), fade(t_four, moves),
    fade(t_four, txt(276, 58, f"{AT_ONCE} transfers at once", 12, LIME)),
    fade(t_five11, txt(99, 58, f"{ACCOUNTS} accounts", 12, MUT)),
    fade(t_ten11, txt(180, 90, f"rounds with a deadlock, of {ROUNDS:,}", 14, LW, weight=600)),
    fade(t_src, txt(16, 126, "source first", 14, LW, "start", weight=600)),
    g("grow", t_2200 - .4, rect(BX, 108, bw, 28, CORAL, 5)),
    pop(t_2200 + .5, bold(BX + bw + 8, 128, f"{SRC_LOOP:,}", 17, CORAL, "start", code=True)),
    fade(t_low, txt(16, 172, "lower first", 14, LW, "start", weight=600)),
    fade(t_low, rect(BX, 154, 3, 28, LIME, 1)),
    pop(t_none11, bold(BX + 14, 174, LOW_LOOP, 17, LIME, "start", code=True)),
    fade(t_line, line(16, 202, 344, 202) + txt(180, 228, "rounds where someone waited", 13, MUT)
         + bold(180, 254, f"{LOW_WAIT:,} with either rule", 16, LW)),
    caption("Waiting is fine. A loop is not.", t_line + 1.2, y=286))

# 12. One odd path.
t_one = T(12, "one of the four", 1.2)
t_ref = T(12, "refund job", 4)
t_back12 = T(12, "Deadlocks return", 6)
t_2300 = T(12, "twenty three hundred", 7.5)
t_every = T(12, "every piece", 11)


def job(y, name, first, second, color, ink):
    return (rect(16, y, 328, 30, P, 7, color) + bold(30, y + 20, name, 13, ink, "start")
            + bold(232, y + 20, first, 14, ink, code=True) + txt(264, y + 20, "then", 12, MUT) + bold(300, y + 20, second, 14, ink, code=True))


put("OddPath",
    txt(20, 24, "locks taken, in order", 13, MUT, "start"),
    job(34, "transfer", 3, 8, MID, LW), job(70, "transfer", 3, 8, MID, LW), job(106, "transfer", 3, 8, MID, LW),
    out(t_one, job(142, "transfer", 3, 8, MID, LW)),
    move(t_one + .3, 0, 26, job(142, "", 8, 3, CORAL, CORAL)
         + swap(t_ref, bold(30, 162, "one other job", 13, CORAL, "start"), bold(30, 162, "refund job", 13, CORAL, "start"))),
    fade(t_back12, txt(180, 200, "rounds with a deadlock", 13, MUT)),
    fade(t_back12, bold(98, 238, LOW_LOOP, 28, LIME, code=True) + txt(98, 258, "all lower first", 12, LIME)),
    fade(t_2300, arrow(140, 229, 206, 229, MUT)),
    pop(t_2300, bold(262, 238, f"{ODD_LOOP:,}", 28, CORAL, code=True) + txt(262, 258, "one job differs", 12, CORAL)),
    caption("Every code path, one order.", t_every, y=288))


# 13. Shared then write: a deadlock on one row.
def small(x, y, name, color=LW, ink=LW):
    return rect(x, y, 72, 36, P, 9, color) + bold(x + 36, y + 23, name, 13, ink)


def onerow(y):
    return rect(126, y, 108, 46, P, 10, MID) + bold(181, y + 29, "account 3", 13)


t_one13 = T(13, "one row", .8)
t_share = T(13, "shared lock", 4)
t_both13 = T(13, "both try to write", 7.5)
t_each = T(13, "each waits", 9)
t_take = T(13, "take the write lock", 12)
t_pg13 = T(13, "Postgres calls", 14)
put("LateUpgrade",
    txt(180, 20, "read shared, write later", 13, MUT),
    onerow(46), small(12, 51, "T1", LIME), small(276, 51, "T2"),
    arrow(88, 62, 122, 62, LIME, t_share - .4), arrow(272, 62, 238, 62, LW, t_share - .2),
    fade(t_share + .3, bold(108, 46, "read", 12, LIME) + bold(252, 46, "read", 12, LW)),
    arrow(88, 80, 122, 80, CORAL, t_both13), arrow(272, 80, 238, 80, CORAL, t_both13 + .2),
    fade(t_both13 + .4, bold(108, 100, "write?", 12, CORAL) + bold(252, 100, "write?", 12, CORAL)),
    pop(t_each, rect(132, 102, 96, 26, CORAL, 13) + bold(180, 120, "deadlock", 13, INK)),
    fade(t_take, line(16, 146, 344, 146) + txt(180, 170, "write lock at read time", 13, MUT)
         + onerow(186) + small(12, 191, "T1", LIME) + small(276, 191, "T2")),
    arrow(88, 209, 122, 209, LIME, t_take + .4),
    pop(t_take + .9, padlock(130, 197, LIME)),
    fade(t_take + 1.0, bold(312, 246, "waits", 13, CORAL) + arrow(272, 209, 238, 209, CORAL)),
    fade(t_pg13, pill(84, 244, 192, 28, "SELECT … FOR UPDATE", P, LIME, LIME, 13, True)),
    caption("The strongest lock first.", t_pg13 + 1.0, y=292, fs=13))

# 14. All at once or none.
t_names = T(14, "names its accounts", 1.2)
t_all = T(14, "locks all of them", 6)
t_none14 = T(14, "or none", 7.5)
t_no14 = T(14, "nothing holds", 9)


def txbox(x, name, color):
    return rect(x, 30, 140, 64, P, 10, color) + bold(x + 70, 54, name, 14) + txt(x + 70, 78, "accounts: 3, 8", 13, MUT)


def acc(x, name):
    return rect(x, 178, 124, 50, P, 10, MID) + bold(x + 62, 209, name, 14)


put("AllOrNone",
    txt(180, 20, "each lists its accounts first", 13, MUT),
    fade(t_names, txbox(16, "transaction 1", LIME)), fade(t_names + .4, txbox(204, "transaction 2", LW)),
    acc(40, "account 3"), acc(196, "account 8"),
    arrow(98, 98, 98, 172, LIME, t_all), arrow(128, 98, 236, 172, LIME, t_all),
    pop(t_all + .5, padlock(46, 192, LIME) + padlock(202, 192, LIME)),
    fade(t_all + .7, bold(52, 134, "takes both", 13, LIME)),
    pop(t_none14, pill(206, 106, 136, 30, "takes none", P, CORAL, CORAL, 12)),
    fade(t_no14, txt(276, 154, "holds nothing", 12, CORAL)),
    caption("All of them, or none.", t_no14 + .8, y=262, fs=15),
    fade(t_no14 + .8, txt(180, 284, "Agave, a Solana validator client", 12, MUT)))

# 15. A held lock makes a queue.
t_hold = T(15, "Hold account three", 3)
t_slow = T(15, "slow node", 5)
t_q = T(15, "every transfer", 7)
t_loop15 = T(15, "no loop", 11)
t_fin15 = T(15, "Finish the slow", 14)
queue = "".join(move(t_q + .55 * i, 0, 30, small(132, 128 + 40 * i, f"T{i + 2}", CORAL, CORAL)) for i in range(3))
put("LongHold",
    rect(122, 30, 116, 52, P, 10, MID) + bold(186, 62, "account 3", 14),
    fade(t_hold, small(16, 38, "T1", LIME) + arrow(92, 56, 118, 56, LIME) + padlock(127, 34, LIME) + bold(52, 92, "holds", 12, LIME)),
    fade(t_slow, rect(258, 30, 94, 52, G, 10, MUT) + bold(305, 53, "slow node", 13) + txt(305, 72, "waiting…", 12, MUT)),
    f'<path class="draw" style="--d:{t_slow:.2f}s" pathLength="1" d="M52 36 C52 2 300 2 305 26" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round"/>',
    fade(t_slow + .5, arrow(304, 18, 305, 28, MUT)),
    queue,
    fade(t_q + .3, arrow(180, 122, 180, 88, CORAL)),
    pop(t_loop15, rect(228, 152, 124, 48, P, 10, MUT) + bold(290, 172, "no loop:", 13, LW) + txt(290, 190, "no one cancelled", 12, MUT)),
    caption("Do the slow work before you lock.", t_fin15, y=288))

for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures;", "narration timings" if CARDS else "placeholder timings")
