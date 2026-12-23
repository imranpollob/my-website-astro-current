"""Generate the ds-distributed-transactions short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/ds-distributed-transactions/figures.py \
           src/components/shorts/figures/ds-distributed-transactions
Balances and counts come from sims/*.out, which scripts/lang/check.py checks against real runs. Animation
timings come from the narration's word timings in public/shorts/ds-distributed-transactions/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "ds-distributed-transactions"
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


# ---------- figures ----------

def read(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


def one(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


SAGA, WALK, DUAL, SWAP = (read(n) for n in ("saga", "walk", "dual", "swap"))
SETTLED, RELEASED, _ = (int(x) for x in one(SAGA, r"saga: settled (\d+) released (\d+) left held (\d+)"))
TOTAL = SETTLED + RELEASED
BOTH = int(one(SAGA, r"saga: paid twice or more \d+ paid and released (\d+)")[0])
EARLY = int(one(SAGA, r"release on silence: paid and also released (\d+)")[0])
FRESH = int(one(SAGA, r"new nonce on each send: paid twice or more (\d+)")[0])
BAL, HELD, FREE = (int(x) for x in one(WALK, r"lands: hold balance (\d+) held (\d+) free (\d+)"))
NONCE = int(one(WALK, r"lands: signed 'pay \d+ nonce (\d+)'")[0])
END_BAL, END_HELD, END_FREE, WALLET = (int(x) for x in one(WALK, r"lands: end balance (\d+) held (\d+) free (\d+) wallet (\d+)"))
F_BAL, F_HELD, F_FREE, _ = (int(x) for x in one(WALK, r"fails: end balance (\d+) held (\d+) free (\d+) wallet (\d+)"))
AMOUNT = HELD
SAVE_BAL, SAVE_SENT = (int(x) for x in one(DUAL, r"save first, then crash: balance (\d+) sent (\d+)"))
SEND_BAL, SEND_SENT = (int(x) for x in one(DUAL, r"send first, then crash: balance (\d+) sent (\d+)"))
EQUAL_LOST = int(one(SWAP, r"equal deadlines: swapped \d+ refunded \d+ Bob lost (\d+)")[0])
STEP_LOST = int(one(SWAP, r"Bob's lock ends first: swapped \d+ refunded \d+ Bob lost (\d+)")[0])
SWAPS = sum(int(x) for x in one(SWAP, r"equal deadlines: swapped (\d+) refunded (\d+) Bob lost (\d+)"))
assert BOTH == 0 and STEP_LOST == 0


def n(x):
    return f"{x:,}"


def write(name, *parts):
    body = join(*parts)
    assert "{" not in body and "}" not in body
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")


def database(x, y, name, w=120, h=76, stroke=MID, sub=None):
    """A database drawn as a panel with a cylinder on the left of its name."""
    cx = x + 19
    cyl = (f'<path d="M{cx - 9:g} {y + 13:g} v13 a9 3.5 0 0 0 18 0 v-13" fill="none" stroke="{MUT}" stroke-width="2"/>'
           f'<ellipse cx="{cx:g}" cy="{y + 13:g}" rx="9" ry="3.5" fill="none" stroke="{MUT}" stroke-width="2"/>')
    s = rect(x, y, w, h, P, 10, stroke, 2.5) + cyl + bold(x + 34, y + 25, name, 14, LW, "start")
    return s + (txt(x + w / 2, y + 46, sub, 12) if sub else "")


def chain_blocks(x, y, count=3, size=30, gap=10, fill=MID):
    out = []
    for i in range(count):
        bx = x + i * (size + gap)
        if i:
            out.append(line(bx - gap, y + size / 2, bx, y + size / 2, LW, 2.5))
        out.append(rect(bx, y, size, size, fill, 6, LW, 2))
    return "".join(out)


def bolt(x, y, color=CORAL):
    return f'<path d="M{x + 4:g} {y - 14:g} L{x - 8:g} {y + 2:g} L{x - 1:g} {y + 2:g} L{x - 5:g} {y + 14:g} L{x + 9:g} {y - 4:g} L{x + 1:g} {y - 4:g} Z" fill="{color}"/>'


def curve(d, path, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, direction, color=LW):
    """An arrow head at (x, y): direction is up, down, left or right."""
    dx, dy = dict(up=(0, 1), down=(0, -1), left=(1, 0), right=(-1, 0))[direction]
    if dx:
        d = f"M{x + 7 * dx:g} {y - 5:g} L{x:g} {y:g} L{x + 7 * dx:g} {y + 5:g}"
    else:
        d = f"M{x - 5:g} {y + 7 * dy:g} L{x:g} {y:g} L{x + 5:g} {y + 7 * dy:g}"
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'


# 1. cover: two systems, and no commit reaches across
def cover():
    write("Cover",
          fade(.1, database(14, 62, "Exchange", 140, 118, MID)
               + bold(84, 118, "Alice", 14, MUT) + bold(84, 160, f"{BAL} \u2192 {END_BAL}", 28)),
          fade(.4, rect(206, 62, 140, 118, P, 10, MID, 2.5) + bold(276, 88, "Chain", 14, LW)
               + chain_blocks(221, 112) + bold(276, 164, f"send {AMOUNT}", 14, LIME)),
          fade(.8, line(154, 121, 169, 121, LW, 3, True) + line(191, 121, 206, 121, LW, 3, True)),
          pop(1.2, cross(180, 121, 9)),
          fade(1.5, bold(180, 36, "one withdrawal", 17, LW)),
          fade(1.8, bold(180, 214, "no single commit", 15, CORAL)),
          caption("two writes, two systems", 2.2, y=262))


# 2. two writes: a crash between them, in either order
def two_writes():
    c = 2
    t1, t2, t3 = T(c, "Save first", 5), T(c, "crash and", 6.5), T(c, "never arrive", 8)
    t4, t5, t6 = T(c, "Send first", 9), T(c, "she is paid", 11), T(c, "still shows", 12)

    def row(y, label, first, second, t_first, t_crash):
        return (fade(t_first - .2, bold(16, y - 10, label, 14, MUT, "start"))
                + fade(t_first, pill(16, y, 126, 38, first, LW, LW, G, 13))
                + pop(t_crash, bolt(180, y + 19))
                + fade(t_crash, rect(218, y, 126, 38, G, 8, CORAL, 2, True) + bold(281, y + 24, second, 13, MUT))
                + fade(t_crash + .3, cross(344, y, 7)))

    write("TwoWrites",
          fade(.2, database(16, 8, "database", 130, 44) + chain_blocks(250, 16, 3, 26, 8)),
          fade(.3, "".join(rect(x, y, 126, 38, G, 8, MID, 2, True) for x in (16, 218) for y in (84, 188))),
          row(84, "save first", f"balance {BAL} \u2192 {SAVE_BAL}", f"send {AMOUNT} ether", t1, t2),
          fade(t3, bold(180, 142, f"{AMOUNT} ether gone, never sent", 14, CORAL)),
          row(188, "send first", f"send {AMOUNT} ether", f"lower balance", t4, t5),
          fade(t6, bold(180, 246, f"paid {SEND_SENT}, still shows {SEND_BAL}", 14, CORAL)),
          caption("one crash, two wrong endings", t6 + 1))


# 3. both or neither, across two databases
def both_or_neither():
    c = 4
    t1, t2 = T(c, "take four", 4), T(c, "add them", 6)
    t3, t4, t5 = T(c, "Both must", 7), T(c, "or neither", 8), T(c, "atomic commitment", 11)

    def box(x, name, values, t):
        return (database(x, 16, name, 130, 100, MID)
                + steps([t], [bold(x + 65, 92, values[0], 34), bold(x + 65, 92, values[1], 34, LIME)]))

    write("BothOrNeither",
          fade(.1, box(16, "first", (str(BAL), str(END_BAL)), t1 + .4)),
          fade(.1, box(214, "second", ("0", str(AMOUNT)), t2 + .4)),
          packet(t1 + .1, 100, 80, 276, 80, pill(252, 68, 48, 24, f"{AMOUNT}", LIME, LIME, G, 14)),
          fade(t3, tick(120, 147) + bold(180, 152, "both", 16, LIME)),
          fade(t4, cross(125, 183) + bold(197, 188, "only one", 16, CORAL)),
          fade(t4 + .4, txt(180, 215, f"{AMOUNT} units vanish, or appear twice", 13)),
          caption("atomic commitment: all or none", t5))


# the two-phase commit scene, shared by two cards
DBX = {"S1": 16, "S2": 214}


def coordinator(stroke=LIME):
    return rect(110, 10, 140, 44, P, 10, stroke, 2.5) + bold(180, 37, "coordinator", 15)


def participant(name, stroke=MID):
    return database(DBX[name], 168, f"database {name[1]}", 130, 90, stroke)


def msg(t, down, name, s, fill=LIME, ink=G):
    cx = DBX[name] + 65
    a, b = ((180, 54), (cx, 168)) if down else ((cx, 168), (180, 54))
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    x0, y0 = (a[0] + (mx - a[0]) * .2), (a[1] + (my - a[1]) * .2)
    x1, y1 = (mx + (b[0] - mx) * .6), (my + (b[1] - my) * .6)
    return packet(t, x0, y0, x1, y1, pill(x1 - 38, y1 - 12, 76, 24, s, fill, fill, ink, 13))


def links():
    return "".join(line(180, 54, DBX[k] + 65, 168, MID, 2, True) for k in ("S1", "S2"))


def note_in(name, s, color=LW):
    return bold(DBX[name] + 65, 244, s, 14, color)


def ask_then_tell():
    c = 5
    t1, t2, t3 = T(c, "asks each", 3), T(c, "keeps its locks", 7), T(c, "votes", 8)
    t4, t5, t6 = T(c, "yes is a promise", 9), T(c, "say commit", 13), T(c, "One no", 15)
    parts = [fade(.1, links() + coordinator() + participant("S1") + participant("S2"))]
    for k in ("S1", "S2"):
        cx = DBX[k] + 65
        parts += [msg(t1, True, k, "prepare?", LW),
                  pop(t2, padlock(cx - 46, 221)),
                  msg(t3, False, k, "yes"),
                  steps([t4, t5 + 1.0], [" ", fade(t4, note_in(k, "promised")), note_in(k, "committed", LIME)]),
                  msg(t5, True, k, "commit"),
                  fade(t5 + 1.0, tick(cx + 48, 215))]
    parts += [fade(t1, bold(30, 36, "1. ask", 14, LIME, "start")),
              fade(t5, bold(330, 36, "2. tell", 14, LIME, "end")),
              caption("one no, and all roll back", t6, CORAL, 285)]
    write("AskThenTell", *parts)


def coordinator_dies():
    c = 6
    t1, t2, t3 = T(c, "dies", 3), T(c, "hears the decision", 6), T(c, "neither may guess", 8)
    t4, t5, t6 = T(c, "may guess", 9), T(c, "holding their locks", 13), T(c, "One fix", 19)
    dead = coordinator(CORAL) + bolt(262, 32)
    parts = [fade(.1, links() + participant("S1") + participant("S2")),
             g("out", t6, g("out", t1, coordinator()) + fade(t1, dead))]
    for k in ("S1", "S2"):
        cx = DBX[k] + 65
        parts += [fade(.1, padlock(cx - 46, 221) + note_in(k, "voted yes")),
                  fade(t2, txt(cx, 156, "decision?", 13, MUT)),
                  fade(t4, pill(cx - 62, 110, 58, 24, "commit?", G, LW, LW, 12)
                       + pill(cx + 4, 110, 58, 24, "abort?", G, LW, LW, 12)),
                  fade(t3, cross(cx + 46, 215, 6)),
                  shake(t5, bold(cx, 281, "waiting", 14, CORAL))]
    trio = "".join(circle(x, 32, 19, P, LIME, 2.5) + bold(x, 37, s, 13)
                   for x, s in ((130, "C1"), (180, "C2"), (230, "C3")))
    parts += [pop(t6 + .3, trio), fade(t6 + .8, bold(180, 72, "agree by consensus", 14, LIME))]
    write("CoordinatorDies", *parts)


# 6. a chain has no prepare step
def no_prepare():
    c = 7
    t1, t2 = T(c, "no prepare step", 3), T(c, "hold a payment", 5)
    t3, t4, t5 = T(c, "send a signed", 8), T(c, "dies", 12), T(c, "final", 14)
    write("NoPrepare",
          fade(.1, rect(16, 66, 124, 62, P, 10, LIME, 2.5) + bold(78, 93, "your", 14) + bold(78, 112, "service", 14)),
          fade(.1, rect(206, 46, 140, 104, P, 10, MID, 2.5) + bold(276, 72, "chain", 15)
               + chain_blocks(221, 88)),
          packet(t2 - .6, 140, 80, 190, 80, pill(152, 68, 76, 24, "prepare?", LW, LW, G, 13)),
          during(t2 + .3, t3, cross(173, 97, 10) + bold(173, 40, "no such step", 14, CORAL)),
          packet(t3, 100, 112, 253, 103, pill(214, 91, 78, 24, "signed", LIME, LIME, G, 13)),
          fade(t3 + .9, rect(261, 88, 30, 30, LIME, 6) + tick(276, 103, G)),
          fade(t4, rect(16, 66, 124, 62, G, 10, CORAL, 3) + bold(78, 93, "your", 14, CORAL)
               + bold(78, 112, "service", 14, CORAL) + bolt(132, 70)),
          fade(t4 + .4, bold(276, 170, "runs anyway", 14, LIME)),
          fade(t5, pill(216, 186, 120, 32, "final", CORAL, CORAL, INK, 15)
               + bold(180, 248, "no taking it back", 15, CORAL)),
          caption("a chain cannot wait for your vote", t5 + 1.2))


# 7. the saga: local steps forward, an undo back
STATION = {"hold": 60, "send": 180, "settle": 300}


def station(name, sub, fill=P, stroke=LIME, y=92):
    x = STATION[name]
    return rect(x - 46, y, 92, 58, fill, 10, stroke, 2.5) + bold(x, y + 27, name, 17) + txt(x, y + 45, sub, 12)


def saga_stations():
    c = 8
    t0, t1 = T(c, "local transaction", 4), T(c, "compensating step", 8)
    t2, t3, t4 = T(c, "are held", 10), T(c, "sent", 12), T(c, "then settled", 13)
    t5, t6 = T(c, "releases the hold", 15), T(c, "no undo", 18)
    write("SagaStations",
          fade(.1, bold(180, 34, "a saga", 18)),
          fade(t0, bold(180, 60, "each step commits on its own", 14, MUT)),
          fade(.3, "".join(station(k, v, G, MID) for k, v in (("hold", "database"), ("send", "chain"), ("settle", "database")))),
          fade(t2, station("hold", "database")),
          fade(t3, station("send", "chain")),
          fade(t4, station("settle", "database")),
          fade(t3, line(106, 121, 134, 121, LW, 2.5) + head(134, 121, "right")),
          fade(t4, line(226, 121, 254, 121, LW, 2.5) + head(254, 121, "right")),
          during(t1, t5, bold(180, 184, "a failed step is undone", 14, CORAL)),
          curve(t5, "M180 150 C 180 196, 60 196, 60 156", CORAL, 3),
          fade(t5 + .7, head(60, 156, "up", CORAL) + pill(84, 194, 72, 26, "release", CORAL, CORAL, INK, 13)),
          fade(t6, line(240, 76, 240, 232, LW, 2, True) + bold(240, 250, "no way back", 13, LW)),
          caption("forward only after final", t6 + .8))


# 8. outbox: the hold and the to-do are one local transaction
def table(x, y, title, row, w=176):
    return (rect(x, y, w, 62, P, 8, MID, 2) + txt(x + 10, y + 18, title, 12, MUT, "start")
            + rect(x + 8, y + 26, w - 16, 28, LW, 6) + bold(x + w / 2, y + 45, row, 13, G))


def outbox_write():
    c = 9
    t1, t2 = T(c, "one database transaction", 4), T(c, "holds four", 6)
    t3, t4, t5 = T(c, "writes a row", 8), T(c, "Both are saved", 12), T(c, "separate relay", 14)
    write("OutboxWrite",
          fade(.1, bold(108, 30, "exchange database", 14, MUT)),
          g("out", t4, fade(t1, rect(10, 44, 196, 160, G, 12, LW, 2, True) + bold(108, 224, "one transaction", 14))),
          fade(t4 + .25, rect(10, 44, 196, 160, G, 12, LIME, 3) + bold(108, 224, "committed", 15, LIME)),
          fade(t2, table(20, 54, "balances", f"Alice: held {AMOUNT}")),
          fade(t3, table(20, 132, "outbox", f"send Alice {AMOUNT}")),
          fade(t5, pill(258, 141, 84, 40, "relay", P, LIME, LW, 15)),
          fade(t5 + .5, arrow(258, 171, 200, 171, LIME)),
          fade(t5 + 1.0, arrow(300, 141, 300, 108, LIME)),
          fade(t5 + 1.0, chain_blocks(246, 66, 3, 30, 9)),
          caption("saved together, sent after", t5 + 1.6))


# 9. the relay sends twice, the chain runs it once
def relay_twice():
    c = 10
    t1, t2 = T(c, "signs once", 2), T(c, "sends it", 5)
    t3, t4 = T(c, "crashes", 7), T(c, "sends the very", 10)
    t5, t6 = T(c, "runs only once", 13), T(c, "signing afresh", 17)
    tx = f"nonce {NONCE}"
    write("RelayTwice",
          fade(.1, rect(12, 26, 132, 92, P, 10, MID, 2.5) + bold(78, 48, "outbox row", 14, MUT)),
          fade(t1, pill(22, 58, 112, 24, f"signed, {tx}", LW, LW, G, 12)),
          steps([t4 + 1.0], [fade(t1, txt(78, 104, "sent: no", 13)), bold(78, 104, "sent: yes", 13, LIME)]),
          fade(.1, rect(206, 26, 142, 92, P, 10, MID, 2.5) + bold(277, 48, "chain", 14, MUT) + chain_blocks(222, 66, 3, 30, 10)),
          fade(.1, pill(44, 148, 68, 30, "relay", P, LIME, LW, 14)),
          packet(t2, 112, 160, 277, 81, pill(244, 69, 66, 24, tx, LIME, LIME, G, 12)),
          fade(t2 + .9, rect(262, 66, 30, 30, LIME, 6) + bold(277, 86, str(NONCE), 14, G)),
          during(t3, t4, bolt(130, 163) + bold(200, 168, "crash", 15, CORAL)),
          packet(t4 + .2, 112, 160, 230, 140, pill(190, 128, 96, 24, "same bytes", LIME, LIME, G, 12)),
          fade(t4 + 1.2, pill(190, 128, 96, 24, "same bytes", G, CORAL, LW, 12)),
          fade(t5, cross(302, 140, 8) + bold(250, 172, f"{tx} is used", 13, CORAL)),
          fade(t6, rect(12, 200, 336, 56, P, 10, CORAL, 2.5) + txt(180, 222, "a fresh signature on each send, toy model:", 12)
               + bold(180, 244, f"{n(FRESH)} of {n(TOTAL)} paid twice or more", 14, CORAL)),
          caption("same bytes, one payment", t5 + .6))


# 10 and 11. the walk: ledger on the left, chain on the right
def ledger_frame():
    return (rect(12, 14, 150, 156, P, 10, MID, 2.5) + bold(87, 38, "Alice's ledger", 14, MUT)
            + "".join(txt(24, 70 + i * 34, s, 14, MUT, "start") for i, s in enumerate(("balance", "held", "free"))))


def figures_column(times, triples):
    """The three ledger numbers; triples[i] takes over at times[i - 1]."""
    out = []
    for row in range(3):
        vals = []
        for i, tr in enumerate(triples):
            colour = LIME if row == 2 else LW
            vals.append(bold(136, 71 + row * 34, str(tr[row]), 20, colour))
        changed = [i for i in range(1, len(triples)) if triples[i][row] != triples[i - 1][row]]
        out.append(steps([times[i - 1] for i in changed], [vals[0]] + [vals[i] for i in changed])
                   if changed else vals[0])
    return "".join(out)


def chain_frame():
    return rect(198, 14, 150, 156, P, 10, MID, 2.5) + bold(273, 38, "chain", 14, MUT) + chain_blocks(214, 62, 3, 32, 11, G)


def walk_lands():
    c = 11
    t1, t2 = T(c, "hold takes four", 3), T(c, "outbox row", 6)
    t3, t4 = T(c, "relay signs", 7), T(c, "sends", 9)
    t5, t6 = T(c, "succeeds", 11), T(c, "it is final", 13)
    t7, t8 = T(c, "settles the hold", 16), T(c, "reach her wallet", 19)
    write("WalkLands",
          fade(.1, ledger_frame() + chain_frame()),
          fade(.1, figures_column([t1 + .3, t7 + .3], [(BAL, 0, BAL), (BAL, HELD, FREE), (END_BAL, END_HELD, END_FREE)])),
          fade(t2, pill(24, 184, 126, 30, f"outbox: send {AMOUNT}", LW, LW, G, 12)),
          fade(t3, pill(210, 184, 126, 30, f"signed, nonce {NONCE}", G, LIME, LW, 12)),
          packet(t4, 273, 190, 316, 78, pill(296, 66, 40, 24, str(NONCE), LIME, LIME, G, 13)),
          fade(t4 + .9, rect(300, 62, 32, 32, LIME, 6) + bold(316, 83, str(NONCE), 15, G)),
          pop(t5, tick(316, 112)),
          fade(t6, pill(234, 130, 80, 28, "final", LIME, LIME, G, 14)),
          fade(t7, bold(87, 250, "settled", 15, LIME)),
          fade(t8, pill(210, 232, 126, 34, f"wallet +{WALLET}", P, LIME, LW, 15)),
          caption("hold, send, wait, settle", t8 + .8))


def walk_fails():
    c = 12
    t1, t2 = T(c, "lands", 3), T(c, "receipt says", 4.5)
    t3, t4 = T(c, "is final", 7), T(c, "releases the hold", 11)
    t5 = T(c, "every one", 17)
    write("WalkFails",
          fade(.1, ledger_frame() + chain_frame()),
          fade(.1, figures_column([t4 + .5], [(BAL, HELD, FREE), (F_BAL, F_HELD, F_FREE)])),
          fade(.3, rect(300, 62, 32, 32, LW, 6) + bold(316, 83, str(NONCE), 15, G)),
          pop(t1, cross(316, 112)),
          fade(t2, pill(214, 126, 118, 30, "receipt: failed", G, CORAL, LW, 12)),
          fade(t3, pill(240, 180, 66, 28, "final", LIME, LIME, G, 14)),
          curve(t4, "M234 194 C 180 196, 180 120, 164 104", CORAL, 3),
          fade(t4 + .6, head(163, 103, "left", CORAL) + bold(87, 194, "hold released", 15, CORAL)),
          fade(t5, rect(12, 214, 336, 52, P, 10, LIME, 2) + txt(180, 234, f"toy model, {n(TOTAL)} withdrawals with crashes", 12)
               + bold(180, 256, f"{n(SETTLED)} settled, {n(RELEASED)} released, {BOTH} both", 14, LIME)),
          caption("undo with a new step", t4 + 1.2))


# 12. others see the middle of a saga
def half_done():
    c = 13
    t1, t2 = T(c, "half done state", 5), T(c, "on hold", 7)
    t3, t4 = T(c, "second request", 8), T(c, "says no", 11)
    t5, t6 = T(c, "Without the hold", 12), T(c, "hold money", 17)
    write("HalfDone",
          fade(.1, ledger_frame()),
          fade(.1, figures_column([], [(BAL, HELD, FREE)])),
          fade(t1, bold(87, 192, "saga in progress", 13, LW)),
          fade(t2, rect(12, 204, 150, 32, G, 8, LW, 2, True) + bold(87, 225, f"{AMOUNT} on hold", 14)),
          fade(t3, move(t3, 90, 0, pill(208, 40, 130, 34, f"withdraw {AMOUNT}?", LW, LW, G, 14))),
          fade(t3 + .8, arrow(208, 58, 166, 130, LW)),
          fade(t4 - .4, bold(273, 106, f"sees free {FREE}", 14, MUT)),
          pop(t4, pill(238, 118, 70, 32, "no", CORAL, CORAL, INK, 16)),
          fade(t5, rect(188, 176, 164, 60, P, 10, CORAL, 2, True) + txt(270, 198, "without the hold", 12)
               + bold(270, 222, f"sees {BAL}, passes", 14, CORAL)),
          caption("every middle state is visible", t6))


# 13. silence is not failure
def silence_trap():
    c = 14
    t1, t2 = T(c, "goes quiet", 2), T(c, "release the hold", 4)
    t3, t4 = T(c, "land later", 7), T(c, "Release only", 9)
    t5, t6, t7 = T(c, "final failure", 11), T(c, "another transaction", 13), T(c, "our toy", 18)

    def meter(x, label, values, times, colour):
        vals = [bold(x, 62, v, 24, col) for v, col in zip(values, colour)]
        return rect(x - 70, 10, 140, 66, P, 10, MID, 2.5) + txt(x, 30, label, 12) + (steps(times, vals) if times else vals[0])

    write("SilenceTrap",
          fade(.1, meter(84, "Alice's free balance", (str(FREE), str(BAL)), [t2 + .5], (LW, CORAL))),
          fade(.1, meter(276, "Alice's wallet", ("0", str(AMOUNT)), [t3 + .9], (LW, CORAL))),
          fade(.1, line(24, 116, 336, 116, MID, 3) + circle(40, 116, 6, LIME) + txt(40, 138, "sent", 12)),
          fade(t1, bold(108, 104, ". . .  quiet", 14, MUT)),
          fade(t2, circle(196, 116, 6, CORAL) + txt(196, 138, "released", 12, CORAL)),
          fade(t3, circle(304, 116, 6, CORAL) + txt(304, 138, "lands", 12, CORAL)),
          fade(t3 + .9, bold(268, 98, "paid and refunded", 14, CORAL)),
          fade(t4, bold(180, 166, "release only on proof", 15, LIME)),
          fade(t5, pill(12, 178, 164, 32, "final failure", P, LIME, LW, 13)),
          fade(t6, pill(184, 178, 164, 32, f"nonce {NONCE} used, final", P, LIME, LW, 13)),
          fade(t7, rect(12, 222, 336, 52, G, 10, CORAL, 2) + txt(180, 242, "toy model, released after silence:", 12)
               + bold(180, 264, f"{n(EARLY)} of {n(TOTAL)} paid and refunded", 14, CORAL)))


# 14. a swap on two chains with one secret
def chain_column(x, name, owner_line):
    return (rect(x, 70, 148, 140, P, 10, MID, 2.5) + bold(x + 74, 94, name, 14, MUT)
            + padlock(x + 74, 118) + bold(x + 74, 150, owner_line, 13))


def secret_swap():
    c = 15
    t1, t2 = T(c, "Alice locks", 6), T(c, "behind the hash", 7)
    t3, t4 = T(c, "Bob locks", 10), T(c, "takes Bob's", 14)
    t5, t6 = T(c, "Bob then", 17), T(c, "takes hers", 19)
    write("SecretSwap",
          fade(.1, bold(86, 30, "Alice", 16) + bold(274, 30, "Bob", 16)),
          fade(.3, "".join(rect(x, 70, 148, 140, G, 10, MID, 2, True) for x in (12, 200))),
          fade(t1, pill(46, 40, 80, 24, "secret s", LIME, LIME, G, 13)),
          fade(t2, chain_column(12, "chain one", "Alice's, for Bob") + txt(86, 172, "hash of s", 12)),
          fade(t3, chain_column(200, "chain two", "Bob's, for Alice") + txt(274, 172, "hash of s", 12)),
          packet(t4, 100, 52, 274, 190, pill(234, 178, 80, 24, "s", LIME, LIME, G, 14)),
          fade(t4 + .9, pill(212, 178, 124, 24, "s shown, paid", LIME, LIME, G, 12)),
          fade(t5, arrow(212, 196, 150, 196, LIME) + bold(180, 232, "Bob reads s", 14, LIME)),
          fade(t6, pill(24, 178, 124, 24, "s used, paid", LIME, LIME, G, 12)),
          caption("one secret opens both", t6 + .7))


# 15. two deadlines
def two_deadlines():
    c = 16
    t1, t2 = T(c, "refunds its owner", 3), T(c, "expire first", 6)
    t3, t4 = T(c, "Alice shows late", 9), T(c, "be awake", 12)
    t5, t6 = T(c, "equal deadlines", 15), T(c, "Lightning", 20)
    x0, xb, xa = 24, 236, 316

    def bar(y, x1, label, colour):
        return (bold(x0, y - 8, label, 13, LW, "start") + rect(x0, y, x1 - x0, 20, colour, 6)
                + line(x1, y - 6, x1, y + 26, LW, 3))

    write("TwoDeadlines",
          fade(.1, txt(336, 24, "time \u2192", 12, MUT, "end")),
          fade(t1, bar(52, xb, "Bob's lock, chain two", MID)),
          fade(t2, bar(116, xa, "Alice's lock, chain one", MID)),
          fade(t2 + .4, txt(160, 92, "ends first", 12)),
          pop(t3, circle(xb - 22, 62, 9, LIME) + txt(xb - 22, 66.5, "s", 13, G)),
          fade(t3 + .5, bold(xb - 76, 66.5, "Alice claims", 12, LIME)),
          fade(t4, arrow(xb - 22, 74, xb + 34, 122, LIME) + circle(xb + 40, 126, 9, LIME) + tick(xb + 40, 126, G, 2.5)
               + bold(xb + 6, 164, "Bob still has time", 13, LIME)),
          fade(t5, rect(12, 182, 336, 70, P, 10, CORAL, 2.5) + txt(180, 202, "toy model, both locks end together:", 12)
               + bold(180, 224, f"Bob lost {n(EQUAL_LOST)} of {n(SWAPS)}", 15, CORAL)
               + txt(180, 243, f"with Bob's ending first, awake: {STEP_LOST}", 12)),
          caption("the secret holder waits longer", t6 - .4 if t6 > 6 else t6))


os.makedirs(OUT, exist_ok=True)
for f in (cover, two_writes, both_or_neither, ask_then_tell, coordinator_dies, no_prepare, saga_stations,
          outbox_write, relay_twice, walk_lands, walk_fails, half_done, silence_trap, secret_swap, two_deadlines):
    f()
print("figures written", len(os.listdir(OUT)))
