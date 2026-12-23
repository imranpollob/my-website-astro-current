"""Generate the ds-transactions short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/ds-transactions/figures.py \
           src/components/shorts/figures/ds-transactions
Balances, payouts and overdraft counts come from the sims in sims/. Animation timings come from the narration's
word timings in public/shorts/ds-transactions/audio/manifest.json; without it, placeholders are used.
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
    import chain  # noqa: E402
    import crash  # noqa: E402
    import race  # noqa: E402
from _db import AMOUNT, START, balance, paid_out  # noqa: E402

OUT = sys.argv[1]
SLUG = "ds-transactions"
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


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def num(n):
    return str(n).replace("-", "\u2212")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), fade(t_in, inner))


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def packet(t, x0, y0, x1, y1, inner):
    """inner is drawn at (x1, y1); it flies there from (x0, y0) and vanishes on arrival."""
    return during(t, t + 0.8, move(t + 0.15, x0 - x1, y0 - y1, inner))


def shake(d, inner):
    return fade(d, g("shake", d, inner))


def swap(t, old, new):
    return g("out", t, old) + fade(t + 0.25, new)


def steps(times, values):
    """Show values[0] at once, then values[i] from times[i - 1] on, each replacing the last."""
    out = [g("out", times[0], values[0])]
    for i in range(1, len(values)):
        shown = fade(times[i - 1] + 0.25, values[i])
        out.append(g("out", times[i], shown) if i < len(times) else shown)
    return "".join(out)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600)


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def arrow(x1, y1, x2, y2, color=LW, w=2.5):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2 - 8 * math.cos(a + s), y2 - 8 * math.sin(a + s)) for s in (0.5, -0.5)]
    head = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} L{x2:g} {y2:g} L{pts[1][0]:.1f} {pts[1][1]:.1f}"
    return (line(x1, y1, x2, y2, color, w)
            + f'<path d="{head}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return (line(x - r, y - r, x + r, y + r, color, w) + line(x + r, y - r, x - r, y + r, color, w))


def tick(x, y, color=LIME, w=3.5):
    return f'<path d="M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def padlock(x, y, color=LIME):
    """A small closed padlock centred on (x, y)."""
    return (f'<path d="M{x - 5:g} {y - 1:g} v-5 a5 5 0 0 1 10 0 v5" fill="none" stroke="{color}" stroke-width="2.5"/>'
            + rect(x - 8, y - 2, 16, 12, color, 3))


def caption(s, d, color=LIME, y=289, fs=15):
    return fade(d, bold(180, y, s, fs, color))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def join(*parts):
    return "\n".join(parts)


def ev(run, who, op, i=0):
    """The value of the i-th `op` that server `who` did in a sim run."""
    return [e[2] for e in run["log"] if e[0] == who and e[1] == op][i]


assert crash.BALANCE == START and crash.AMOUNT == AMOUNT and chain.AMOUNT == AMOUNT

# ---------- the shared scene: servers S1 and S2, Alice's data between them ----------
SRV = {"S1": 58, "S2": 302}


def server(name, stroke=MID):
    x = SRV[name]
    return rect(x - 50, 10, 100, 112, P, 10, stroke, 2.5) + bold(x, 32, name, 15, MUT) + txt(x, 48, f"withdraw {AMOUNT}", 12, MUT)


def note(name, row, s, fill=None, ink=LW, fs=13):
    """A line inside a server box. row 0..2."""
    x, y = SRV[name], 56 + row * 22
    back = rect(x - 45, y, 90, 20, fill, 6) if fill else ""
    return back + bold(x, y + 14.5, s, fs, ink)


def row_box(value_svg, y=56, label="Alice"):
    return rect(130, y, 100, 68, LW, 10) + txt(180, y + 19, label, 12, G) + value_svg


def big(value, y=56, fill=G):
    return bold(180, y + 53, num(value), 30, fill)


def to_server(t, name, s, color=LIME, ink=G):
    """A value flying from the row to a server's note."""
    x = SRV[name]
    return packet(t, 180, 90, x, 66, pill(x - 28, 56, 56, 20, s, color, color, ink, 12))


def to_row(t, name, s, color=LIME, ink=G, y=90):
    x = SRV[name]
    return packet(t, x, y - 10, 180, y, pill(152, y - 11, 56, 22, s, color, color, ink, 13))


def paid_line(times, values, y=154):
    """'paid out: N ether', stepping through values."""
    boxes = []
    for v in values:
        bad = v > START
        color = CORAL if bad else LIME
        boxes.append(rect(100, y, 160, 30, P, 8, color) + bold(180, y + 20, f"paid out: {v} ether", 14, color))
    return steps(times, boxes)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, server("S1", LIME) + server("S2", LIME)),
    g("up", 0.4, row_box(big(START))),
    fade(0.6, arrow(108, 80, 128, 84, LIME, 3) + arrow(252, 80, 232, 84, LIME, 3)),
    pop(0.9, "".join(note(n, 0, f"reads {ev(race.rc_row, n, 'read')}") for n in SRV)),
    pop(1.3, note("S1", 1, "says yes", LIME, G) + note("S2", 1, "says yes", LIME, G)),
    g("up", 1.8, rect(70, 164, 220, 70, CORAL, 14) + bold(180, 195, f"{2 * AMOUNT} ether out", 26, INK)
      + txt(180, 220, f"from a balance of {START}", 14, INK)),
    caption("both in a transaction", 2.3, LIME, 268, 17),
)

# ---------- 2 the puzzle ----------
t_has, t_two, t_one, t_2nd, t_open, t_read, t_yes, t_out = (
    T(2, "Alice has", 0.2), T(2, "Two requests", 1.8), T(2, "Server one", 3.6), T(2, "server two", 4.6),
    T(2, "Each opens", 5.6), T(2, "reads five", 6.8), T(2, "Each says", 8.0), T(2, "Eight ether", 9.4))
req = lambda t, name, x: packet(t, x, 206, SRV[name], 134, pill(SRV[name] - 40, 122, 80, 24, f"take {AMOUNT}", LW, LW, G, 13))
figs["TwoTaps"] = join(
    fade(0.1, server("S1") + server("S2")),
    g("up", t_has, row_box(big(START))),
    g("up", t_two, rect(130, 196, 100, 46, P, 10, LW) + bold(180, 224, "Alice taps", 13, LW)),
    req(t_one, "S1", 118),
    req(t_2nd, "S2", 242),
    "".join(fade(t_open, rect(SRV[n] - 56, 4, 112, 124, "none", 14, LIME, 2, True)
                 + txt(SRV[n], 145, "one transaction", 12, LIME)) for n in SRV),
    "".join(to_server(t_read, n, num(ev(race.rc_row, n, "read"))) for n in SRV),
    "".join(fade(t_read + 0.8, note(n, 0, f"reads {ev(race.rc_row, n, 'read')}")) for n in SRV),
    "".join(pop(t_yes, note(n, 1, "says yes", LIME, G)) for n in SRV),
    "".join(packet(t_yes + 0.5, SRV[n], 100, SRV[n], 176, circle(SRV[n], 176, 9, LIME)) for n in SRV),
    "".join(fade(t_yes + 1.2, pill(SRV[n] - 40, 164, 80, 26, f"sent {AMOUNT}", P, CORAL, CORAL, 13)) for n in SRV),
    fade(t_out, rect(94, 250, 172, 36, CORAL, 10) + bold(180, 274, f"{2 * AMOUNT} ether out", 18, INK)),
)

# ---------- 4 ACID ----------
t_group, t_acid, t_a, t_c, t_i, t_d, t_here, t_eight = (
    T(4, "A transaction", 0.3), T(4, "spell ACID", 2.2), T(4, "Atomic", 3.2), T(4, "consistent", 3.9),
    T(4, "isolated", 4.6), T(4, "durable", 5.3), T(4, "Consistent here", 6.4), T(4, "Part eight", 9.6))


def tile(x, y, letter, word, sub):
    return (rect(x, y, 164, 92, P, 12, MID) + bold(x + 28, y + 41, letter, 30, LIME)
            + bold(x + 104, y + 34, word, 15, LW) + txt(x + 104, y + 54, sub[0], 12, MUT)
            + txt(x + 104, y + 70, sub[1], 12, MUT))


figs["FourPromises"] = join(
    g("up", t_group, rect(70, 8, 220, 34, "none", 10, LIME, 2, True) + bold(180, 30, "read, check, write", 14, LW)),
    fade(t_acid, txt(180, 62, "the database keeps four promises", 12, MUT)),
    pop(t_a, tile(12, 74, "A", "atomic", ("all of it,", "or none"))),
    pop(t_c, tile(184, 74, "C", "consistent", ("your rules", "still hold"))),
    pop(t_i, tile(12, 176, "I", "isolated", ("others do not", "see half done"))),
    pop(t_d, tile(184, 176, "D", "durable", ("committed", "stays saved"))),
    fade(t_here, rect(184, 74, 164, 92, "none", 12, LIME, 3)),
    fade(t_eight, rect(62, 270, 236, 26, P, 8, MUT) + txt(180, 287.5, "Part 8 meant reads, not rules", 13, LW)),
)

# ---------- 5 atomic and durable ----------
t_take, t_note, t_crash, t_gone, t_with, t_atom, t_dur, t_disk = (
    T(5, "Lower the balance", 1.4), T(5, "note the payment", 2.8), T(5, "Crash in between", 4.4),
    T(5, "money is gone", 6.6), T(5, "With one", 8.0), T(5, "That is atomic", 10.0), T(5, "Durable means", 11.4),
    T(5, "writes its log", 15.0))
no_tx = crash.run(1, False)
with_tx = crash.run(1, True)


def writes(y, state, color):
    bal, pay = state
    return (pill(16, y, 150, 34, f"balance: {bal}", P, color, LW, 15) + pill(194, y, 150, 34, f"to pay: {pay}", P, color, LW, 15))


figs["AllOrNothing"] = join(
    fade(0.2, txt(16, 20, "without a transaction", 13, MUT, "start")),
    steps([t_take + 0.3], [writes(28, (START, 0), MID), writes(28, no_tx, LW)]),
    shake(t_crash, pill(132, 66, 96, 26, "crash", CORAL, CORAL, INK, 14)),
    fade(t_gone, writes(28, no_tx, CORAL) + bold(180, 108, f"{AMOUNT} ether vanished", 14, CORAL)),
    fade(t_with, txt(16, 134, "with a transaction", 13, MUT, "start")),
    g("fade", t_with, writes(142, (START, 0), MID)),
    during(t_with + 0.6, t_atom, writes(142, (START - AMOUNT, 0), LW)),
    during(t_with + 1.2, t_atom, pill(132, 180, 96, 26, "crash", CORAL, CORAL, INK, 14)),
    fade(t_atom + 0.3, writes(142, with_tx, LIME) + bold(180, 196, "both writes undone", 14, LIME)),
    fade(t_dur, line(16, 214, 344, 214, MID)),
    g("up", t_dur, rect(16, 228, 150, 42, LW, 8) + bold(91, 254, "\"committed\"", 14, G)),
    g("up", t_disk, rect(194, 228, 150, 42, P, 8, LIME) + bold(269, 254, "log on disk", 14, LW)),
    fade(t_disk + 0.5, arrow(194, 249, 168, 249, LIME)),
    fade(t_disk + 0.8, bold(180, 290, "disk first, then the answer", 14, LIME)),
)

# ---------- 6 levels ----------
t_same, t_level, t_cost, t_rc, t_only, t_strong = (
    T(6, "at the same time", 1.6), T(6, "called a level", 3.6), T(6, "cost more", 5.8), T(6, "read committed", 8.0),
    T(6, "only promises", 9.6), T(6, "strongest level", 11.8))


def rung(x, y, name, sub, stroke):
    return rect(x, y, 250, 56, P, 10, stroke, 2.5) + bold(x + 125, y + 24, name, 15, LW) + txt(x + 125, y + 43, sub, 12, MUT)


figs["ThreeLevels"] = join(
    g("up", t_same, pill(16, 8, 90, 26, "S1", P, LW, LW) + pill(16, 40, 90, 26, "S2", P, LW, LW) + txt(184, 40, "both running now", 13, MUT)),
    g("up", t_level, rung(14, 208, "read committed", "sees only committed data", LW)),
    g("up", t_level + 0.3, rung(55, 144, "repeatable read", "one snapshot of the data", LW)),
    g("up", t_level + 0.6, rung(96, 80, "serializable", "as if one at a time", LW)),
    fade(t_cost, arrow(330, 252, 352, 146, LIME, 3) + txt(350, 272, "stronger", 12, LIME, "end") + txt(350, 288, "costs more", 12, LIME, "end")),
    pop(t_rc, rect(14, 270, 170, 24, LIME, 8) + bold(99, 287, "Postgres default", 13, G)),
    fade(t_only, rect(14, 208, 250, 56, "none", 10, LIME, 3.5)),
    fade(t_strong, rect(96, 80, 250, 56, "none", 10, LIME, 3.5)),
)

# ---------- 7 lost update ----------
rc = race.rc_row
assert balance(rc, "row-abs") == START - AMOUNT and paid_out(rc) == 2 * AMOUNT
t_row, t_r1, t_r2, t_w1, t_w2, t_says, t_over, t_lost = (
    T(7, "one row", 0.6), T(7, "Server one reads", 2.0), T(7, "Server two reads", 3.4), T(7, "Server one writes", 4.8),
    T(7, "server two writes", 7.2), T(7, "The row says", 10.0), T(7, "was overwritten", 12.6), T(7, "lost update", 14.2))
figs["LostUpdate"] = join(
    fade(0.1, server("S1") + server("S2")),
    g("up", t_row, rect(130, 56, 100, 68, LW, 10) + txt(180, 75, "Alice", 12, G) + swap(t_w1 + 0.9, big(START), big(ev(rc, "S1", "write")))),
    to_server(t_r1, "S1", num(ev(rc, "S1", "read"))), fade(t_r1 + 0.8, note("S1", 0, f"reads {ev(rc, 'S1', 'read')}")),
    to_server(t_r2, "S2", num(ev(rc, "S2", "read"))), fade(t_r2 + 0.8, note("S2", 0, f"reads {ev(rc, 'S2', 'read')}")),
    to_row(t_w1, "S1", num(ev(rc, "S1", "write"))), fade(t_w1, note("S1", 1, f"writes {ev(rc, 'S1', 'write')}")), pop(t_w1 + 1.2, note("S1", 2, "commit", LIME, G)),
    to_row(t_w2, "S2", num(ev(rc, "S2", "write")), CORAL, INK), fade(t_w2, note("S2", 1, f"writes {ev(rc, 'S2', 'write')}")),
    pop(t_w2 + 1.2, note("S2", 2, "commit", LIME, G)),
    paid_line([t_w1 + 1.2, t_w2 + 1.2], [0, AMOUNT, 2 * AMOUNT]),
    fade(t_says, rect(130, 56, 100, 68, "none", 10, CORAL, 3.5)),
    fade(t_says, txt(180, 214, f"{paid_out(rc)} went out, yet the row says {balance(rc, 'row-abs')}", 13, MUT)),
    shake(t_over, rect(70, 226, 220, 30, P, 8, CORAL) + bold(180, 246, "S1's write is overwritten", 13, CORAL)),
    pop(t_lost, rect(100, 264, 160, 32, CORAL, 10) + bold(180, 286, "lost update", 17, INK)),
)

# ---------- 8 snapshot ----------
si = race.si_row
assert paid_out(si) == AMOUNT
t_next, t_name, t_snap, t_try, t_changed, t_abort, t_over, t_one, t_no = (
    T(8, "next level", 0.3), T(8, "repeatable read", 1.8), T(8, "sees the data", 4.6), T(8, "tries to change", 7.4),
    T(8, "has changed", 9.6), T(8, "aborts it", 11.6), T(8, "starts over", 13.0), T(8, "reads one", 14.0),
    T(8, "says no", 15.0))
s1_done = t_snap + 1.8
s2_state = lambda vals, times: steps(times, vals)
figs["SnapshotCatches"] = join(
    fade(0.1, server("S1") + server("S2")),
    fade(0.2, rect(130, 56, 100, 68, LW, 10) + txt(180, 75, "Alice", 12, G)) + swap(s1_done, big(START), big(ev(si, "S1", "write"))),
    fade(t_name, pill(84, 130, 192, 22, "repeatable read = snapshot", P, LIME, LW, 12)),
    "".join(to_server(t_snap, n, num(ev(si, n, "read"))) for n in SRV),
    fade(t_snap + 0.8, "".join(note(n, 0, f"sees {ev(si, n, 'read')}") for n in SRV)),
    pop(s1_done + 0.3, note("S1", 1, f"wrote {ev(si, 'S1', 'write')}", LIME, G) + note("S1", 2, "commit", LIME, G)),
    to_row(t_try, "S2", num(START - AMOUNT), CORAL, INK),
    during(t_try, t_over, note("S2", 1, f"writes {START - AMOUNT}")),
    fade(t_changed, rect(130, 56, 100, 68, "none", 10, CORAL, 3.5)),
    during(t_abort, t_over, note("S2", 2, "aborted", CORAL, INK)),
    during(t_abort, t_over, rect(58, 158, 244, 26, P, 8, CORAL) + txt(180, 175.5, "row changed since S2's snapshot", 13, CORAL)),
    fade(t_over + 0.3, rect(58, 158, 244, 26, P, 8, LIME) + txt(180, 175.5, "S2 starts over with a new view", 13, LW)),
    fade(t_one, note("S2", 1, f"reads {ev(si, 'S2', 'read', 1)}")),
    pop(t_no, note("S2", 2, "refuses", P, CORAL)),
    paid_line([s1_done + 0.3], [0, AMOUNT], 196),
    fade(t_no + 0.5, bold(180, 262, "one withdrawal, as it should be", 15, LIME)),
    fade(t_next, txt(180, 291, "writing the same row is a clash", 13, MUT)),
)


# ---------- 9, 10: the ledger of entries ----------
def entry(y, who, amount, color=LW, ink=G):
    return rect(120, y, 120, 24, color, 6) + txt(144, y + 17, who, 12, ink) + bold(214, y + 17, amount, 14, ink)


def ledger_frame():
    return (rect(112, 6, 136, 134, P, 10, MID) + txt(180, 24, "Alice's entries", 12, MUT)
            + entry(32, "deposit", f"+{START}"))


def small_server(name, stroke=MID):
    x = {"S1": 50, "S2": 310}[name]
    return rect(x - 42, 30, 84, 108, P, 10, stroke, 2.5) + bold(x, 52, name, 15, MUT)


def snote(name, row, s, fill=None, ink=LW, fs=13):
    x, y = {"S1": 50, "S2": 310}[name], 60 + row * 25
    back = rect(x - 38, y, 76, 22, fill, 6) if fill else ""
    return back + bold(x, y + 15.5, s, fs, ink)


def total(times, values, y=152, label="balance = sum of entries"):
    boxes = []
    for v in values:
        color = CORAL if v < 0 else LIME
        boxes.append(rect(122, y + 22, 116, 40, P, 10, color) + bold(180, y + 51, num(v), 26, color))
    return txt(180, y + 14, label, 12, MUT) + steps(times, boxes)


ent = race.si_ent
assert balance(ent, "entries") == -3 and paid_out(ent) == 2 * AMOUNT
t_never, t_sum, t_add1, t_add2, t_new, t_both, t_minus, t_each, t_skew, t_sd = (
    T(9, "only add", 0.4), T(9, "balance is their sum", 2.6), T(9, "Server one adds", 4.6),
    T(9, "Server two adds", 6.2), T(9, "two new rows", 8.2), T(9, "Both commit", 10.0), T(9, "minus three", 11.4),
    T(9, "Each check", 12.8), T(9, "write skew", 15.6), T(9, "System Design", 17.4))
figs["WriteSkew"] = join(
    fade(0.1, small_server("S1") + small_server("S2") + ledger_frame()),
    fade(t_never, "".join(snote(n, 0, f"sees {ev(ent, n, 'read')}") for n in SRV)),
    packet(t_add1, 50, 70, 180, 74, entry(62, "S1", num(-AMOUNT), LIME)), fade(t_add1 + 0.8, entry(62, "S1", num(-AMOUNT))),
    packet(t_add2, 310, 70, 180, 104, entry(92, "S2", num(-AMOUNT), LIME)), fade(t_add2 + 0.8, entry(92, "S2", num(-AMOUNT))),
    total([t_add1 + 0.9, t_add2 + 0.9], [START, ev(ent, "S1", "commit"), ev(ent, "S2", "commit")]),
    pop(t_new, tick(96, 74) + tick(264, 104)),
    fade(t_new, txt(180, 130, "no row in common", 12, LIME)),
    pop(t_both, snote("S1", 2, "commit", LIME, G) + snote("S2", 2, "commit", LIME, G)),
    fade(t_minus, rect(120, 62, 120, 54, "none", 6, CORAL, 3)),
    fade(t_each, txt(180, 234, "each check was true when made", 13, MUT)),
    pop(t_skew, rect(100, 242, 160, 30, CORAL, 10) + bold(180, 263, "write skew", 17, INK)),
    fade(t_sd, txt(180, 292, "System Design: ledger", 13, LIME)),
)

se = race.se_ent
assert balance(se, "entries") == 1 and paid_out(se) == AMOUNT
t_same, t_order, t_watch, t_check, t_abort, t_retry, t_one, t_ref, t_price = (
    T(10, "same result", 1.2), T(10, "in some order", 3.4), T(10, "watches what", 5.0), T(10, "check was built", 7.4),
    T(10, "is aborted", 9.6), T(10, "It retries", 10.8), T(10, "sees one", 11.6), T(10, "and refuses", 12.6),
    T(10, "The price", 13.8))
figs["SerializableAborts"] = join(
    fade(0.1, small_server("S1") + small_server("S2") + ledger_frame()),
    fade(t_same, snote("S1", 0, f"sees {ev(se, 'S1', 'read')}")) + during(t_same, t_retry, snote("S2", 0, f"sees {ev(se, 'S2', 'read')}")),
    fade(t_order, entry(62, "S1", num(-AMOUNT))),
    pop(t_order + 0.4, snote("S1", 2, "commit", LIME, G)),
    during(t_watch, t_abort + 0.6, entry(92, "S2", num(-AMOUNT), LIME)),
    during(t_watch, t_abort, pill(58, 142, 244, 22, "S2 read before S1's new row", P, LIME, LW, 12)),
    fade(t_check, rect(120, 62, 120, 24, "none", 6, CORAL, 3)),
    during(t_abort, t_retry, snote("S2", 2, "aborted", CORAL, INK)),
    during(t_abort, t_abort + 1.4, cross(180, 104, 11)),
    total([t_order + 0.4], [START, ev(se, "S1", "commit")], 166, "balance = sum of entries"),
    fade(t_retry + 0.3, snote("S2", 0, "retries")),
    fade(t_one, snote("S2", 1, f"sees {ev(se, 'S2', 'read', 1)}")),
    pop(t_ref, snote("S2", 2, "refuses", P, CORAL)),
    fade(t_price, txt(180, 250, "the price:", 13, MUT)),
    "".join(pop(t_price + 0.4 + 0.4 * i, pill(x, 262, 106, 28, s, P, LW, LW, 12))
            for i, (x, s) in enumerate(((10, "aborted work"), (127, "retries"), (244, "overhead")))),
)

# ---------- 11 row lock ----------
lk = race.lock_row
assert paid_out(lk) == AMOUNT
t_second, t_lock, t_ask, t_wait, t_check, t_then, t_refuse, t_must, t_sd = (
    T(11, "This works", 0.4), T(11, "lock Alices", 3.2), T(11, "asks for", 5.0), T(11, "and waits", 6.4),
    T(11, "Server one checks", 7.6), T(11, "Then server two", 10.0), T(11, "refuses", 11.4),
    T(11, "every withdrawal", 14.0), T(11, "System Design", 16.2))
figs["LockRow"] = join(
    fade(0.1, server("S1") + server("S2")),
    fade(0.2, rect(130, 56, 100, 68, LW, 10) + txt(180, 75, "Alice", 12, G)) + swap(t_check + 1.6, big(START), big(ev(lk, "S1", "write"))),
    fade(t_second, txt(180, 140, "account row", 12, MUT)),
    during(t_lock, t_then, padlock(108, 116) + rect(8, 8, 100, 116, "none", 10, LIME, 3.5)),
    to_row(t_lock - 0.2, "S1", "lock"), 
    to_row(t_ask, "S2", "lock?", LW, G),
    during(t_wait, t_then, note("S2", 0, "waiting", P, MUT) + note("S2", 1, ". . .", None, MUT)),
    fade(t_check, note("S1", 0, f"reads {ev(lk, 'S1', 'read')}")), fade(t_check + 0.8, note("S1", 1, f"writes {ev(lk, 'S1', 'write')}")),
    to_row(t_check + 0.8, "S1", num(ev(lk, "S1", "write"))),
    pop(t_check + 1.8, note("S1", 2, "commit", LIME, G)),
    fade(t_then + 0.3, padlock(252, 116) + rect(252, 8, 100, 116, "none", 10, LIME, 3.5)),
    fade(t_then + 0.5, note("S2", 0, f"reads {ev(lk, 'S2', 'read')}")),
    pop(t_refuse, note("S2", 1, "refuses", P, CORAL)),
    paid_line([t_check + 1.8], [0, AMOUNT], 164),
    fade(t_refuse + 0.6, bold(180, 222, "nothing aborted, S2 just waited", 14, LIME)),
    fade(t_must, rect(40, 236, 280, 28, P, 8, CORAL) + txt(180, 255, "a path that skips the lock skips the fix", 13, LW)),
    fade(t_sd, txt(180, 290, "System Design: withdrawals", 13, LIME)),
)

# ---------- 12 count ----------
R = race.RESULT
t_every, t_rc, t_six, t_snap, t_eighteen, t_never = (
    T(12, "every order", 1.2), T(12, "Read committed", 4.0), T(12, "six of eight", 5.0),
    T(12, "Snapshot never", 7.6), T(12, "eighteen of twenty", 9.6), T(12, "Serializable and", 11.8))


def cell(x, y, key):
    n, over = R[key][0], R[key][1]
    bad = over > 0
    return (rect(x, y, 98, 40, CORAL if bad else P, 8, None if bad else LIME)
            + bold(x + 49, y + 26, f"{over} of {n}", 16, INK if bad else LIME))


def blank(x, y):
    return rect(x, y, 98, 40, "none", 8, MID, 2, True)


rows = [("read committed", "plain", "read committed", t_six), ("snapshot", "plain", "snapshot", t_snap),
        ("serializable", "plain", "serializable", t_never), ("row lock", "row lock", "read committed", t_never + 0.5)]
table = [fade(0.2, txt(194, 24, "one balance row", 12, MUT) + txt(301, 24, "entries", 12, MUT)
              + txt(12, 24, "orders that overspend", 12, MUT, "start"))]
for i, (label, extra, level, when) in enumerate(rows):
    y = 38 + 50 * i
    table.append(fade(t_every, txt(12, y + 25, label, 13, LW, "start")))
    second = {"read committed": t_six + 0.4, "snapshot": t_eighteen}.get(label, when + 0.2)
    table.append(g("out", when, fade(t_every, blank(145, y))))
    table.append(pop(when, cell(145, y, (extra, level, "row-abs"))))
    table.append(g("out", second, fade(t_every, blank(252, y))))
    table.append(pop(second, cell(252, y, (extra, level, "entries"))))
figs["CountOrders"] = join(
    *table,
    fade(t_every + 0.5, txt(180, 256, "toy model: every order of the two", 13, MUT) + txt(180, 273, "transactions' steps", 13, MUT)),
    caption(f"a lock leaves only {R['row lock', 'read committed', 'row-abs'][0]} orders", t_never + 1.4, LIME, 295, 13),
)

# ---------- 13 EVM ----------
t_holds, t_two, t_order, t_first, t_second, t_rev, t_undone, t_fee, t_atom = (
    T(13, "holds Alices", 0.8), T(13, "Two calls", 2.6), T(13, "one at a time", 4.6), T(13, "The first succeeds", 6.6),
    T(13, "The second", 8.0), T(13, "and reverts", 9.4), T(13, "is undone", 11.0), T(13, "still pays", 12.6),
    T(13, "is atomic", 14.6))
assert chain.results == ["success", "reverted"]
left = chain.state["deposit"]["alice"]


def call_box(x, label):
    return rect(x, 40, 156, 52, P, 10, LW) + bold(x + 78, 62, label, 14, LW) + txt(x + 78, 80, f"withdraw {chain.AMOUNT}", 12, MUT)


figs["OneByOne"] = join(
    fade(0.1, rect(8, 8, 344, 94, "none", 12, MID) + txt(180, 29, "one block, in order", 13, MUT)),
    g("up", t_two, call_box(18, "call 1") + call_box(186, "call 2")),
    fade(t_holds, rect(96, 160, 168, 66, LW, 10) + txt(180, 180, "contract: Alice's deposit", 12, G)
         + "") + swap(t_first + 0.8, bold(180, 215, str(START), 28, G), bold(180, 215, str(left), 28, G)),
    fade(t_order, arrow(174, 66, 186, 66, LIME, 3)),
    packet(t_first, 96, 98, 160, 150, circle(160, 150, 9, LIME)),
    pop(t_first + 1.1, pill(30, 108, 132, 28, "success", LIME, LIME, G, 14)),
    packet(t_second, 264, 98, 200, 150, circle(200, 150, 9, CORAL)),
    fade(t_second + 0.9, txt(311, 190, f"finds only {left}", 13, CORAL)),
    shake(t_rev, pill(198, 108, 132, 28, "reverted", CORAL, CORAL, INK, 14)),
    fade(t_undone, bold(180, 250, "call 2 changes nothing", 14, LW)),
    fade(t_fee, txt(180, 269, "but its used gas is still paid", 13, MUT)),
    caption("atomic, and one at a time", t_atom, LIME, 292, 15),
)

# ---------- 14 Solana ----------
t_many, t_lists, t_both, t_turns, t_beside, t_bc = (
    T(14, "many transactions", 0.8), T(14, "Each lists", 2.8), T(14, "Both of Alices", 4.8), T(14, "take turns", 7.2),
    T(14, "runs beside", 10.6), T(14, "Blockchain short", 12.2))
assert chain.plan == [["withdraw 1", "Bob pays Carol"], ["withdraw 2"]]


def sol(x, y, title, color):
    return rect(x, y, 160, 58, P, 10, color, 2.5) + bold(x + 80, y + 24, title, 14, LW)


figs["SolanaLocks"] = join(
    fade(0.2, txt(12, 20, "waiting", 13, MUT, "start")),
    g("up", t_many, sol(12, 30, "withdraw 1", LW)),
    g("up", t_many + 0.3, sol(188, 30, "withdraw 2", LW)),
    g("up", t_many + 0.6, sol(100, 96, "Bob pays Carol", LW)),
    fade(t_lists, txt(92, 75, "writes: Alice", 12, MUT) + txt(268, 75, "writes: Alice", 12, MUT)
         + txt(180, 141, "writes: Bob, Carol", 12, MUT)),
    fade(t_both, rect(12, 30, 160, 58, "none", 10, CORAL, 3) + rect(188, 30, 160, 58, "none", 10, CORAL, 3)),
    fade(t_turns, txt(36, 180, "1st", 14, LIME) + txt(36, 250, "2nd", 14, LIME) + line(12, 164, 348, 164, MID)),
    g("up", t_turns, rect(60, 176, 134, 36, LIME, 9) + bold(127, 199, "withdraw 1", 14, G)),
    g("up", t_turns + 0.8, rect(60, 236, 134, 36, LIME, 9) + bold(127, 259, "withdraw 2", 14, G)),
    g("up", t_beside, rect(204, 176, 144, 36, LW, 9) + bold(276, 199, "Bob pays Carol", 14, G)),
    pop(t_turns + 0.4, padlock(182, 190, G)),
    fade(t_bc, txt(276, 252, "Blockchain:", 13, LIME) + txt(276, 270, "Solana", 13, LIME)),
)

# ---------- 15 a rule on the row ----------
t_tell, t_minus, t_lost, t_passes, t_one, t_add, t_back = (
    T(15, "never go below", 1.6), T(15, "refuses minus", 3.6), T(15, "lost update", 5.6), T(15, "passes the rule", 8.0),
    T(15, "checks one row", 9.8), T(15, "add up entries", 11.4), T(15, "backstop", 12.8))
assert race.over("rule", "read committed", "row-sub") == 0 and race.over("rule", "read committed", "row-abs") > 0
figs["RuleMisses"] = join(
    g("up", t_tell, rect(70, 8, 220, 40, LIME, 10) + bold(180, 34, "rule: balance >= 0", 16, G)),
    fade(t_minus - 0.4, txt(92, 78, "subtract in place", 12, MUT) + pill(22, 88, 140, 40, f"{START - AMOUNT} \u2212 {AMOUNT} = {num(START - 2 * AMOUNT)}", P, LW, LW, 17)),
    pop(t_minus + 0.3, pill(42, 138, 100, 30, "refused", LIME, LIME, G, 14)),
    fade(t_lost, txt(268, 78, "write the old result", 12, MUT) + pill(198, 88, 140, 40, f"{START} \u2212 {AMOUNT} = {START - AMOUNT}", P, LW, LW, 17)),
    pop(t_passes, pill(218, 138, 100, 30, "passes", CORAL, CORAL, INK, 14)),
    fade(t_passes + 0.5, bold(268, 190, f"{paid_out(race.rc_row)} ether out", 14, CORAL)),
    fade(t_one, "".join(rect(40, 208 + 16 * i, 150, 13, LW, 3) for i in range(3))),
    fade(t_one + 0.3, rect(36, 205, 158, 19, "none", 5, LIME, 2.5) + txt(208, 219, "sees one row", 12, LIME, "start")),
    fade(t_add, txt(208, 250, "not the sum", 12, CORAL, "start")),
    caption("a backstop, not the fix", t_back, LIME, 285, 16),
)

# ---------- 16 retry the whole thing ----------
t_again, t_only, t_old, t_eight, t_coins, t_back, t_later = (
    T(16, "start again", 0.6), T(16, "Redo only", 3.4), T(16, "old five", 5.0), T(16, "Eight goes", 6.4),
    T(16, "send no coins", 8.0), T(16, "call them back", 10.4), T(16, "later part", 11.6))
assert race.over("retry write only", "serializable", "row-abs") > 0


def chip(x, y, w, s, color=LW, ink=LW, fill=P):
    return pill(x, y, w, 30, s, fill, color, ink, 13)


figs["RetryAll"] = join(
    fade(0.2, pill(120, 6, 120, 28, "S2 aborted", CORAL, CORAL, INK, 14)),
    fade(t_again, txt(12, 60, "start again from the read", 13, LIME, "start")),
    g("up", t_again, chip(12, 68, 96, f"read {ev(race.se_ent, 'S2', 'read', 1)}", LIME) + chip(132, 68, 96, "check") + chip(252, 68, 96, "refuse", LIME)),
    fade(t_again + 0.4, arrow(110, 83, 129, 83, LIME) + arrow(230, 83, 249, 83, LIME) + tick(340, 56)),
    fade(t_only, txt(12, 132, "redo only the write", 13, CORAL, "start")),
    g("up", t_old, chip(12, 140, 96, f"old: {ev(race.rc_row, 'S2', 'read')}", CORAL) + chip(132, 140, 96, f"write {ev(race.rc_row, 'S2', 'write')}", CORAL)),
    fade(t_old + 0.4, arrow(110, 155, 129, 155, CORAL)),
    fade(t_eight, arrow(230, 155, 249, 155, CORAL) + chip(252, 140, 96, f"{2 * AMOUNT} ether out", CORAL, INK, CORAL) + cross(340, 128, 6)),
    fade(t_coins, line(12, 188, 348, 188, MID) + rect(12, 202, 190, 56, "none", 10, LIME, 2, True)
         + txt(107, 222, "transaction", 12, LIME) + txt(107, 246, "database only", 13, LW)),
    g("up", t_coins + 0.4, chip(240, 214, 106, "send coins", LW)),
    fade(t_coins + 0.9, cross(222, 229, 8)),
    fade(t_back, txt(180, 278, "a rollback cannot call coins back", 13, CORAL)),
    fade(t_later, txt(180, 295, "a later part connects the two", 12, MUT)),
)

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(svg + "\n")
    assert "{" not in svg and "}" not in svg, name
print(len(figs), "figures:", ", ".join(figs))
