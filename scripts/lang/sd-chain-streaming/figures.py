"""Generate the sd-chain-streaming short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-chain-streaming/figures.py src/components/shorts/figures/sd-chain-streaming
Every number comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py checks.
Animation timings come from the narration's word timings in
public/shorts/sd-chain-streaming/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-chain-streaming"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402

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


# ---------- numbers from the sims ----------
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out[0]


EST, FAN, FIL, REP, TWO, COM = (read(n + ".out") for n in ("estimates", "fanout", "filters", "replay", "twonodes", "commitment"))


def num(lines, label):
    return int(find(lines, label + r" (\d+)")[0])


BYTES_IN = num(EST, "bytes in per second")
ALL_OUT = num(EST, "everything out per second")
MSGS = num(EST, "messages out per second")
FILTERED = num(EST, "filtered out per second")
POLLS = num(EST, "polls per second")
ONE = num(EST, "one server messages per second")
SERVERS = num(EST, "servers needed")
LOG_HOUR = num(EST, "log bytes per hour")
LOG_LONG = num(EST, "log bytes provider window")
BIG, BIG_TOTAL = (int(x) for x in find(EST, r"big buffer (\d+) total bytes (\d+)"))
TAKES = num(FAN, "slow client takes per second")
GETS = num(FAN, "slow client gets per second")
LATE = [int(x) for x in find(FAN, r"blocking others late seconds (\d+) (\d+) (\d+)")]
LIMIT = num(FAN, "buffer limit")
FILL = [int(x) for x in find(FAN, r"slow buffer (.+)")[0].split()]
CUT = num(FAN, "cut off at seconds")
FAST_US = num(FAN, "healthy worst us with slow")
SCAN = num(FIL, "checks per update scanning")
LOOK = num(FIL, "checks per update with index")
SAVED = num(REP, "last saved")
HEAD = num(REP, "head")
FIRST_KEPT = num(REP, "first kept")
MATCHING = [int(x) for x in find(REP, r"matching (.+)")[0].split()]
REPLAYED = [int(x) for x in find(REP, r"replayed (.+)")[0].split()]
COPIES, KEPT = num(TWO, "copies received"), num(TWO, "kept")
assert FAST_US < 1000 and len(FILL) == 5 and SERVERS == 4 and SAVED == 4812 and REPLAYED == [4813, 4815, 4816]
REFUSED = int(find(REP, r"offset (\d+) refused: .*")[0])
LOG0 = FIRST_KEPT
NEXT = REPLAYED[0]                                   # the first offset after the saved one
MATCH_2 = MATCHING[1]                                # an earlier update for Alice's account
BEATS = [int(x) for x in find(TWO, r"heartbeat slots (.+)")[0].split()]


def com(pattern):
    return [m.groups() for m in (re.fullmatch(pattern, l) for l in COM) if m]


PAID = [(int(s), int(k)) for s, k in com(r"slot (\d+) processed alice \+(\d+)")]
DROPPED = int(com(r"slot (\d+) dropped")[0][0])
FINALS = [int(s) for (s,) in com(r"slot (\d+) finalized")]
LOST_PAY = dict(PAID)[DROPPED]
KEPT_PAY = next(k for s, k in PAID if s in FINALS)
BEFORE, AFTER = max(s for s in FINALS if s < DROPPED), min(s for s in FINALS if s > DROPPED)
assert COPIES > KEPT and NEXT == SAVED + 1 and len(BEATS) == 3


def size(n):
    for unit, v in (("GB", 10**9), ("MB", 10**6), ("KB", 10**3)):
        if n >= v:
            return f"{n / v:g} {unit}"
    return f"{n} B"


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


def box(x, y, w, h, label, fill=P, stroke=MID, ink=LW, fs=13, sub=None, subink=MUT, dash=False):
    out = rect(x, y, w, h, fill, 9, stroke, 2, dash)
    if sub is None:
        return out + txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, weight=600)
    return out + txt(x + w / 2, y + h / 2 - 3, label, fs, ink, weight=600) + txt(x + w / 2, y + h / 2 + 14, sub, 12, subink)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=290, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def dot(t, pts, color=LIME, r=6, leg=0.4):
    """A message: a dot that travels along pts starting at t, then vanishes."""
    ex, ey = pts[-1]
    inner = circle(ex, ey, r, color)
    for i in range(len(pts) - 1, 0, -1):
        inner = move(t + leg * (i - 1), pts[i - 1][0] - pts[i][0], pts[i - 1][1] - pts[i][1], inner)
    return g("out", t + leg * (len(pts) - 1) + 0.15, g("fade", max(0, t - 0.1), inner))


def join(*parts):
    return "\n".join(parts)


# ---------- the shared picture: node, log, server, buffers, clients ----------
CX, CW, CY = [8, 96, 184, 272], 80, 232
NAMES = ["Alice", "Bob's bot", "phone", "more apps"]
LX, LW_, LY = [92 + 52 * i for i in range(5)], 48, 20
SRV_MID = (180, 120)


def node(stroke=LW, label="node", y=16):
    return box(8, y, 64, 42, label, P, stroke, LW, 14)


def cell(i, off, fill=P, stroke=MID, ink=LW):
    return rect(LX[i], LY, LW_, 34, fill, 6, stroke, 2) + txt(LX[i] + LW_ / 2, LY + 22, f"{off:,}", 13, ink, code=True)


def log_cells(first, t=None, step=0.0):
    out = ""
    for i in range(5):
        c = cell(i, first + i)
        out += c if t is None else g("pop", t + step * i, c)
    return out


def server(stroke=LW, label="server", sub=None, y=100, h=40):
    return box(84, y, 192, h, label, P, stroke, LW, 14, sub=sub)


def client(i, stroke=MID, ink=LW, sub=None, name=None, subink=MUT, fill=P):
    return box(CX[i], CY, CW, 40, name or NAMES[i], fill, stroke, ink, 13, sub=sub, subink=subink)


def clients(**kw):
    return "".join(client(i, **kw) for i in range(4))


def wire(i, color=MID, y0=140, y1=CY):
    return line(f"M180 {y0} L{CX[i] + CW / 2} {y1}", color, 2)


def slot(i, k, fill, stroke=None):
    """Slot k (0 is the bottom) of the buffer above client i."""
    return rect(CX[i] + 18, 214 - 13 * k, 44, 11, fill, 3, stroke, 1.5)


def buffer_frame(i, color=MID):
    return rect(CX[i] + 14, 157, 52, 72, "none", 6, color, 2) + "".join(slot(i, k, P) for k in range(5))


figs = {}

# ---------- 1 cover ----------
parts = [
    g("up", 0.2, node()), g("fade", 0.3, line("M72 37 H92", LW, 2)), log_cells(LOG0, 0.35, 0.08),
    g("fade", 0.7, line("M180 56 V98", LW, 2.5)), g("up", 0.8, server()),
]
for i in range(4):
    slow = i == 2
    parts.append(g("fade", 1.1, line(f"M180 140 L{CX[i] + 40} 156", CORAL if slow else MID, 2, slow)))
    parts.append(g("up", 1.1 + 0.08 * i, buffer_frame(i, CORAL if slow else MID)))
    parts.append(g("pop", 1.5 + 0.08 * i, "".join(slot(i, k, CORAL) for k in range(5)) if slow else slot(i, 0, LIME)))
    parts.append(g("up", 1.3 + 0.08 * i, client(i, CORAL if slow else MID)))
parts += [
    g("pop", 2.0, circle(CX[2] + 66, 158, 11, CORAL) + cross(CX[2] + 66, 158, 4, INK, 3)),
    g("fade", 2.1, txt(322, 120, f"{_facts.CLIENTS:,}", 16, LIME, weight=600) + txt(322, 138, "clients", 12, MUT)),
    cap("one stream in, thousands out", 2.2, y=292),
]
figs["Cover"] = join(*parts)

# ---------- 2 the problem ----------
t_al, t_bob, t_apps, t_ask, t_calls, t_nothing = (T(2, "wallet wants", 0.4), T(2, "bot wants", 3.0), T(2, "thousand apps", 5.4),
                                                  T(2, "each asks", 7.6), T(2, "calls a second", 10.2), T(2, "Almost every", 12.0))
AY = [20, 96, 172]
NX, NY = 280, 116                        # node's left edge and middle
parts = [
    g("up", t_al, box(8, AY[0], 108, 50, "Alice's wallet", sub="a payment", subink=LIME)),
    g("up", t_bob, box(8, AY[1], 108, 50, "Bob's bot", sub="every trade", subink=LIME)),
    g("up", t_apps, box(8, AY[2], 108, 50, f"{_facts.CLIENTS:,} apps", sub="news too", subink=LIME)),
    g("up", 0.2, box(NX, 90, 72, 52, "node", P, LW, fs=14)),
]
for k in range(3):
    parts.append(g("fade", t_ask - 0.2, line(f"M116 {AY[k] + 25} L{NX} {NY}", MID, 2)))
for wave in range(3):
    t = t_ask + 1.5 * wave
    for k in range(3):
        y = AY[k] + 25
        parts.append(dot(t + 0.08 * k, [(122, y), (NX - 8, NY)], LW, 5, 0.6))
        parts.append(dot(t + 0.75 + 0.08 * k, [(NX - 8, NY), (122, y)], MUT, 5, 0.6))
parts += [
    g("fade", t_ask + 0.3, txt(196, 46, "anything new?", 13, LW)),
    g("fade", t_ask + 1.1, txt(232, 186, "no", 13, MUT)),
    g("pop", t_calls, box(86, 236, 188, 30, f"{POLLS:,} calls a second", P, CORAL, CORAL, 14)),
    cap("almost always: nothing new", t_nothing, y=290, color=CORAL),
]
figs["Problem"] = join(*parts)

# ---------- 3 requirements ----------
t_fast, t_filt, t_catch, t_slow, t_final = (T(3, "News should", 0.3), T(3, "only what it asked", 2.6), T(3, "drops off", 4.8),
                                            T(3, "slow client", 7.6), T(3, "how final", 10.2))


def need(row, title, mini, t):
    y = 8 + 54 * row
    return g("up", t, rect(8, y, 344, 46, P, 9, MID) + txt(22, y + 28, title, 14, LW, "start", weight=600) + mini)


def y_of(row):
    return 8 + 54 * row + 23


m0 = dot(t_fast + 0.5, [(196, y_of(0)), (330, y_of(0))], LIME, 6, 0.5) + g("fade", t_fast + 1.0, txt(262, y_of(0) + 5, "under 1 s", 14, LIME, weight=600))
m1 = "".join(g("pop", t_filt + 0.2 + 0.1 * k, circle(216 + 22 * k, y_of(1), 7, MID)) for k in range(6))
m1 += g("pop", t_filt + 0.9, circle(238, y_of(1), 7, LIME) + circle(304, y_of(1), 7, LIME))
m2 = ""
for k in range(5):
    hole = k in (2, 3)
    c = rect(200 + 29 * k, y_of(2) - 11, 24, 22, LIME, 5) + txt(212 + 29 * k, y_of(2) + 5, k + 1, 13, G, weight=600)
    if hole:
        m2 += during(t_catch, t_catch + 1.1 + 0.25 * (k - 2), rect(200 + 29 * k, y_of(2) - 11, 24, 22, "none", 5, CORAL, 2, True))
        m2 += g("pop", t_catch + 0.8 + 0.25 * (k - 2), c)
    else:
        m2 += g("pop", t_catch + 0.1 * k, c)
m3 = g("pop", t_slow + 0.3, "".join(tick(214 + 34 * k, y_of(3)) for k in range(3)) + rect(312, y_of(3) - 13, 30, 26, CORAL, 6) + txt(327, y_of(3) + 5, "slow", 12, INK, weight=600))
m4 = g("pop", t_final + 0.2, rect(176, y_of(4) - 12, 80, 24, MID, 7) + txt(216, y_of(4) + 4, "pending", 13, LW))
m4 += g("pop", t_final + 0.8, rect(268, y_of(4) - 12, 74, 24, LIME, 7) + txt(305, y_of(4) + 4, "final", 13, G, weight=600))
figs["Needs"] = join(
    need(0, "fast", m0, t_fast),
    need(1, "only what you asked", m1, t_filt),
    need(2, "no holes", m2, t_catch),
    need(3, "slow ones apart", m3, t_slow),
    need(4, "says how final", m4, t_final),
)

# ---------- 4 sizes ----------
t_made, t_in, t_bytes, t_all, t_25, t_filt, t_50, t_500 = (T(4, "made up", 0.3), T(4, "five thousand updates", 2.4), T(4, "five hundred bytes", 4.2),
                                                           T(4, "Sending all", 6.0), T(4, "twenty five gigabytes", 8.4), T(4, "With filters", 10.4),
                                                           T(4, "fifty megabytes", 13.0), T(4, "five hundred times", 14.4))
figs["Sizes"] = join(
    g("fade", t_made, txt(180, 20, "made-up numbers for the example", 13, MUT)),
    g("up", t_in, rect(8, 32, 344, 52, P, 10, MID) + txt(20, 53, "from the chain", 13, MUT, "start")
      + txt(20, 74, f"{_facts.UPDATES_PER_SECOND:,} updates a second", 14, LW, "start", weight=600)),
    g("fade", t_bytes, txt(340, 53, f"× {_facts.BYTES_PER_UPDATE} B", 13, MUT, "end") + txt(340, 74, f"{size(BYTES_IN)}/s", 16, LIME, "end", weight=600)),
    g("fade", t_all, txt(8, 112, f"all of it, to {_facts.CLIENTS:,} clients", 14, LW, "start", weight=600)),
    g("grow", t_25, rect(8, 122, 344, 30, CORAL, 6)),
    g("fade", t_25 + 0.5, txt(180, 143, f"{size(ALL_OUT)} every second", 16, INK, weight=600)),
    g("fade", t_filt, txt(8, 186, f"filtered: {_facts.MATCHES_PER_CLIENT_PER_SECOND} a second each", 14, LW, "start", weight=600)),
    g("grow", t_50, rect(8, 196, max(3, 344 * FILTERED / ALL_OUT), 30, LIME, 1)),
    g("fade", t_50, txt(20, 217, f"{size(FILTERED)} every second", 16, LIME, "start", weight=600)),
    g("pop", t_500, box(76, 250, 208, 34, f"{ALL_OUT // FILTERED} times less", P, LIME, LIME, 16)),
)

# ---------- 5 first design ----------
t_part, t_same, t_takes, t_checks, t_writes, t_after, t_works = (T(5, "gateway subscribed", 0.8), T(5, "Do the same", 3.8), T(5, "takes every update", 5.8),
                                                                 T(5, "checks each", 8.2), T(5, "writes to each", 10.0), T(5, "one after another", 11.2),
                                                                 T(5, "that works", 13.6))
parts = [g("up", 0.2, node()), g("pop", t_same, server()), g("fade", t_same + 0.3, line("M72 37 L150 100", MID, 2))]
for i in range(4):
    parts.append(g("fade", t_same + 0.4, wire(i)))
    parts.append(g("up", t_part + 0.12 * i, client(i)))
    parts.append(g("pop", t_checks + 0.3 * i, rect(CX[i] + 18, CY - 30, 44, 18, P, 5, LIME, 1.5) + txt(CX[i] + 40, CY - 17, "filter", 12, LIME)))
for k in range(3):
    parts.append(dot(t_takes + 0.45 * k, [(72, 37), (150, 96)], LW, 6, 0.5))
for n, i in enumerate([0, 1, 3]):
    t = t_writes + 0.75 * n
    parts.append(dot(t, [(180, 140), (CX[i] + 40, CY - 4)], LIME, 7, 0.5))
    parts.append(g("pop", t + 0.5, circle(CX[i] + CW - 4, CY - 2, 10, LIME) + txt(CX[i] + CW - 4, CY + 3, n + 1, 13, G, weight=600)))
parts.append(g("fade", t_works, txt(320, 116, "check,", 13, LW) + txt(320, 132, "then write", 13, LW)))
parts.append(cap("one loop, one server", t_works, y=292))
figs["FirstDesign"] = join(*parts)

# ---------- 6 what breaks ----------
t_weak, t_takes, t_waits, t_too, t_ten, t_late, t_drop, t_gone = (T(6, "weak network", 1.2), T(6, "takes only five", 4.2), T(6, "waits on every", 6.0),
                                                                  T(6, "waits too", 7.6), T(6, "after ten seconds", 9.4), T(6, "eleven seconds late", 11.2),
                                                                  T(6, "connection drops", 13.0), T(6, "is gone", 15.0))
parts = [node(), server(), line("M72 37 L150 100", MID, 2)]
for i in range(4):
    parts.append(wire(i, MID))
    parts.append(client(i))
parts += [
    g("fade", t_weak, wire(2, CORAL) + client(2, CORAL, sub="weak net", subink=CORAL)),
    g("fade", t_takes, txt(224, 210, f"gets {GETS}/s", 13, LW, "start") + txt(224, 227, f"takes {TAKES}/s", 13, CORAL, "start", weight=600)),
    g("fade", t_waits, server(CORAL, "server", "waiting on the phone")),
    g("fade", t_waits, txt(252, 14, "updates waiting", 12, CORAL)),
]
for k in range(12):
    x, y = 180 + 24 * (k % 6), 24 + 24 * (k // 6)
    parts.append(g("pop", t_waits + 0.2 + 0.3 * k, rect(x, y, 20, 20, CORAL, 4)))
for n, i in enumerate([0, 1, 3]):
    x = CX[i] + 40
    tag = lambda s: rect(x - 30, 176, 60, 24, P, 7, CORAL) + txt(x, 193, s, 13, CORAL, weight=600)
    if i == 1:
        x = CX[i] + 30
    parts.append(during(t_too, t_ten + 0.6, tag(f"+{LATE[0]} s")))
    parts.append(during(t_ten + 0.6, t_late, tag(f"+{LATE[1]} s")))
    parts.append(g("fade", t_late, tag(f"+{LATE[2]} s")))
parts += [
    g("fade", t_drop, client(0, CORAL, sub="dropped", subink=CORAL)),
    g("pop", t_drop + 0.2, circle(CX[0] + CW - 4, CY, 11, CORAL) + cross(CX[0] + CW - 4, CY, 4, INK, 3)),
    g("fade", t_gone, txt(8, 140, "sent while", 13, CORAL, "start", weight=600) + txt(8, 157, "away: gone", 13, CORAL, "start", weight=600)),
    cap("everyone moves at the slowest pace", t_late + 0.6, y=292, color=CORAL, fs=14),
]
figs["StallAll"] = join(*parts)

# ---------- 8 the log ----------
t_read, t_gey, t_eth, t_writes, t_num, t_off, t_queue, t_each, t_hour = (
    T(8, "One reader", 0.3), T(8, "Geyser plugin", 2.4), T(8, "Ethereum subscription", 3.8), T(8, "writes each", 5.4),
    T(8, "That number", 8.2), T(8, "offset", 9.0), T(8, "reading removes nothing", 11.0), T(8, "Each reader", 13.0), T(8, "keep the last", 15.0))
parts = [node(), server(MID), "".join(wire(i) for i in range(4)), clients()]
parts += [
    g("fade", t_read, line("M72 37 H92", LIME, 3)),
    g("up", t_gey, box(8, 68, 104, 26, "Geyser", P, LIME, LW, 13)),
    g("up", t_eth, box(8, 100, 72, 40, "Ethereum", P, LIME, LW, 12, sub="subscribe")),
]
for i in range(5):
    parts.append(g("pop", t_writes + 0.35 * i, cell(i, LOG0 + i)))
    parts.append(g("fade", t_off, rect(LX[i], LY, LW_, 34, "none", 6, LIME, 2.5)))
parts += [
    g("fade", t_num, txt(236, 14, "each update gets an offset", 12, LIME, weight=600)),
]
# Two readers walk along the log; nothing is removed.


def reader(x, y, label, color):
    return line(f"M{x} {y - 14} V{y - 26} M{x - 5} {y - 21} L{x} {y - 27} L{x + 5} {y - 21}", color, 2.5) + txt(x, y, label, 12, color, weight=600)


x1, x2 = LX[2] + 24, LX[4] + 24
parts.append(g("fade", t_queue - 0.3, move(t_queue + 0.6, -52, 0, move(t_queue, -52, 0, reader(x1, 82, "reader 1", LIME)))))
parts.append(g("fade", t_each, move(t_each + 0.6, -52, 0, reader(x2, 82, "reader 2", LW))))
parts.append(g("fade", t_hour, txt(248, 97, "the last hour is kept", 13, LIME)))
figs["UpdateLog"] = join(*parts)

# ---------- 9 the index ----------
t_waste, t_turn, t_table, t_arr, t_look, t_find, t_twenty = (
    T(9, "Checking ten thousand", 2.0), T(9, "turn it round", 4.2), T(9, "Keep a table", 5.4), T(9, "update arrives", 8.4),
    T(9, "looks up its account", 10.0), T(9, "finds just those", 11.8), T(9, "that is twenty", 14.0))
ROWS = [("alice account", "Alice, phone"), ("swap program", "Bob's bot"), ("token mint", "more apps")]
parts = [node(MID), log_cells(LOG0), line("M72 37 H92", MID, 2)]
parts.append(clients())
for i in range(4):
    parts.append(line(f"M180 186 L{CX[i] + 40} {CY}", MID, 2))
parts.append(rect(20, 74, 320, 112, P, 10, LW))
parts.append(during(t_waste, t_turn, txt(180, 122, f"check all {SCAN:,} filters", 16, CORAL, weight=600)
                    + txt(180, 146, "for every update", 13, CORAL) + cross(300, 118, 10)))
parts.append(g("fade", t_turn, txt(34, 93, "account", 12, MUT, "start") + txt(326, 93, "watched by", 12, MUT, "end")))
for k, (acc, who) in enumerate(ROWS):
    y = 100 + 27 * k
    parts.append(g("up", t_table + 0.35 * k, rect(28, y, 304, 23, G, 6) + txt(38, y + 16, acc, 13, LW, "start", weight=600)
                   + txt(322, y + 16, who, 13, LW, "end")))
parts.append(dot(t_arr, [(LX[MATCH_2 - LOG0] + 24, 58), (90, 106)], LIME, 8, 0.7))
parts.append(g("fade", t_arr, cell(MATCH_2 - LOG0, MATCH_2, LIME, LIME, G)))
parts.append(g("fade", t_look, rect(28, 100, 304, 23, "none", 6, LIME, 3)))
for i in (0, 2):
    parts.append(dot(t_find + 0.1 * i, [(180, 186), (CX[i] + 40, CY - 3)], LIME, 7, 0.7))
    parts.append(g("fade", t_find + 0.8, rect(CX[i], CY, CW, 40, "none", 9, LIME, 3)))
parts.append(g("fade", t_twenty, txt(180, 292, f"{LOOK} checks, not {SCAN:,}", 15, LIME, weight=600)))
figs["AccountIndex"] = join(*parts)

# ---------- 10 fan-out servers ----------
t_one, t_need, t_four, t_reads, t_quarter, t_lb, t_fifth = (
    T(10, "one server can push", 0.5), T(10, "We need", 3.4), T(10, "four servers", 5.0), T(10, "Each reads", 6.4),
    T(10, "holds a quarter", 8.8), T(10, "load balancer places", 10.8), T(10, "Run a fifth", 13.6))
SX = [8 + 70 * i for i in range(5)]
parts = [node(), log_cells(LOG0), line("M72 37 H92", LW, 2)]
parts.append(g("fade", t_one, txt(180, 74, f"one server: {ONE:,} a second", 13, LW)))
parts.append(g("fade", t_need, txt(180, 92, f"needed: {MSGS:,} a second", 13, LIME, weight=600)))
for i in range(SERVERS):
    t = t_four + 0.18 * i
    parts.append(g("fade", t_reads + 0.12 * i, line(f"M180 98 L{SX[i] + 31} 122", LIME, 2)))
    parts.append(g("up", t, box(SX[i], 124, 62, 38, f"server {i + 1}", P, LW, fs=12)))
    parts.append(g("fade", t_reads + 0.3 + 0.12 * i, txt(SX[i] + 31, 178, "at " + f"{_facts.SERVER_READS_AT[i]:,}", 12, MUT, code=True)))
    dots = "".join(circle(SX[i] + 13 + 9 * (k % 5), 190 + 9 * (k // 5), 3, LIME) for k in range(15))
    parts.append(g("pop", t_quarter + 0.15 * i, dots + txt(SX[i] + 31, 238, f"{_facts.CLIENTS // SERVERS:,}", 13, LW, weight=600)))
parts.append(g("up", t_lb, rect(8, 248, 344, 24, P, 8, LW) + txt(180, 265, "load balancer: places new connections", 12, LW)))
parts.append(g("pop", t_fifth, box(SX[4], 124, 62, 38, "server 5", P, LIME, fs=12, dash=True)
               + txt(SX[4] + 31, 196, "in case", 12, LIME) + txt(SX[4] + 31, 212, "one dies", 12, LIME)))
parts.append(g("fade", t_fifth, line(f"M180 98 L{SX[4] + 31} 122", LIME, 2, True)))
parts.append(cap(f"each reads the same log", t_reads + 0.6, y=293, fs=14))
figs["ManyServers"] = join(*parts)

# ---------- 11 bounded buffers ----------
t_never, t_drops, t_moves, t_holds, t_fills, t_ten, t_cut, t_others, t_yell = (
    T(11, "never waits", 0.6), T(11, "drops each update", 2.0), T(11, "moves on", 4.4), T(11, "buffer holds", 5.4),
    T(11, "fills its own", 7.6), T(11, "ten seconds", 9.0), T(11, "is disconnected", 10.0), T(11, "others never fall", 11.4),
    T(11, "Yellowstone", 13.8))
parts = [node(), log_cells(LOG0), line("M72 37 H92", LW, 2), line("M180 56 V98", LW, 2), server()]
parts.append(g("fade", t_never, server(LIME, "server", "never waits")))
for i in range(4):
    parts.append(line(f"M180 140 L{CX[i] + 40} 156", MID, 2))
    parts.append(client(i))
    parts.append(g("up", t_drops + 0.1 * i, buffer_frame(i)))
for rnd in range(3):
    for i in range(4):
        t = t_drops + 0.5 + 1.6 * rnd + 0.12 * i
        if i == 2 and t > t_fills - 0.3:
            continue
        parts.append(dot(t, [(180, 142), (CX[i] + 40, 214)], LIME, 5, 0.5))
        if i != 2:
            parts.append(during(t + 0.5, t + 1.0, slot(i, 0, LIME)))
parts.append(g("fade", t_holds, txt(8, 130, "limit", 13, LW, "start") + txt(8, 148, f"{LIMIT} each", 13, LW, "start", weight=600)))
step = max(0.2, (t_cut - t_fills - 0.2) / 5)
for k in range(5):
    t = t_fills + step * k
    parts.append(g("pop", t, slot(2, k, CORAL if k >= 3 else LIME)))
    parts.append(during(t, t + step, txt(352, 148, f"{2 * (k + 1)} s", 14, CORAL, "end", weight=600)) if k < 4
                 else g("fade", t, txt(352, 148, f"{CUT} s: full", 14, CORAL, "end", weight=600)))
parts += [
    g("fade", t_cut, buffer_frame(2, CORAL) + "".join(slot(2, k, CORAL) for k in range(5)) + client(2, CORAL, sub="cut off", subink=CORAL)),
    g("pop", t_cut + 0.2, circle(CX[2] + 70, 162, 11, CORAL) + cross(CX[2] + 70, 162, 4, INK, 3)),
]
for i in (0, 1, 3):
    parts.append(g("fade", t_others, client(i, LIME, sub="< 1 ms late", subink=LIME)))
parts.append(cap("Yellowstone cuts off laggers too", t_yell, y=292, fs=14))
figs["ClientBuffers"] = join(*parts)

# ---------- 12 reconnect ----------
t_saves, t_num, t_recon, t_send, t_replay, t_filt, t_live, t_skip, t_nolonger, t_say = (
    T(12, "saves the last", 0.5), T(12, "four thousand", 2.0), T(12, "It reconnects", 4.6), T(12, "sends that number", 5.6),
    T(12, "replays the log", 7.2), T(12, "through the filter", 8.8), T(12, "carries on live", 10.0), T(12, "Skip any number", 11.6),
    T(12, "no longer goes", 14.0), T(12, "say so", 16.0))
LOG_FIRST = SAVED                      # five cells: 4,812 to 4,816
parts = [node(), line("M72 37 H92", MID, 2), log_cells(LOG_FIRST), server()]
parts.append(line("M180 56 V98", MID, 2))
parts.append(g("fade", t_saves, box(112, 196, 136, 44, "Alice", P, LIME, LW, 14, sub=" ")))
parts.append(g("fade", t_num, txt(180, 232, f"saved: {SAVED:,}", 13, LIME, code=True)))
parts.append(g("fade", t_num, rect(LX[0], LY, LW_, 34, "none", 6, LIME, 3) + txt(LX[0] + 24, 68, "done", 12, LIME)))
parts.append(g("out", t_recon, txt(180, 180, "✗ offline", 14, CORAL, weight=600)))
parts.append(drawn("M180 194 V142", t_recon, LIME, 3))
parts.append(g("out", t_replay, g("fade", t_send, move(t_send, 0, 66, rect(190, 148, 108, 24, P, 7, LIME) + txt(244, 165, f"after {SAVED:,}", 13, LIME, code=True)))))
for n, off in enumerate(REPLAYED):
    i = off - LOG_FIRST
    t = t_replay + 0.55 * n
    parts.append(g("fade", t, cell(i, off, LIME, LIME, G)))
    parts.append(dot(t, [(LX[i] + 24, 58), (180, 98), (180, 190)], LIME, 7, 0.45))
    x = 44 + 68 * n
    parts.append(g("pop", t + 0.9, rect(x, 252, 60, 24, LIME, 6) + txt(x + 30, 269, f"{off:,}", 13, G, code=True)))
skipped = [o for o in range(SAVED + 1, HEAD + 1) if o not in REPLAYED]
assert len(skipped) == 1
parts.append(g("fade", t_filt, cell(skipped[0] - LOG_FIRST, skipped[0], P, CORAL, MUT) + txt(LX[skipped[0] - LOG_FIRST] + 24, 68, "not hers", 12, CORAL)))
parts.append(g("pop", t_live, rect(260, 252, 60, 24, P, 6, LIME) + txt(290, 269, "live", 13, LIME, weight=600)))
parts.append(g("fade", t_skip, txt(8, 122, "seen it?", 13, LW, "start") + txt(8, 139, "skip it", 13, LW, "start", weight=600)))
parts.append(g("fade", t_nolonger, rect(282, 92, 70, 40, P, 8, CORAL, 2, True) + txt(317, 109, f"{REFUSED:,}", 13, CORAL, code=True)
                + txt(317, 125, "too old", 12, CORAL)))
parts.append(g("fade", t_say, txt(317, 150, "say so", 13, CORAL, weight=600)))
parts.append(cap("never skip ahead in silence", t_say + 0.6, y=295, fs=14))
figs["Reconnect"] = join(*parts)

# ---------- 13 how final ----------
t_proc, t_skipped, t_later, t_alp, t_conf, t_tags, t_notice, t_wallet, t_shop = (
    T(13, "as processed", 1.0), T(13, "may still be", 2.8), T(13, "Later that block", 4.6), T(13, "introduced the Alpenglow", 6.6),
    T(13, "confirmed means", 7.8), T(13, "tags each update", 10.6), T(13, "sends a short", 12.0), T(13, "wallet shows", 13.8),
    T(13, "shop waits", 15.2))
figs["HowFinal"] = join(
    g("up", t_proc, rect(8, 46, 132, 62, P, 10, LW) + txt(74, 72, "processed", 15, LW, weight=600) + txt(74, 93, "newest view", 12, MUT)),
    g("fade", t_skipped, txt(74, 128, "may be skipped", 13, CORAL, weight=600)),
    g("fade", t_later - 0.2, line("M146 77 H214 m-9 -7 l9 7 l-9 7", MUT, 2.5)),
    g("up", t_later, rect(220, 46, 132, 62, P, 10, LIME) + txt(286, 72, "finalized", 15, LIME, weight=600) + txt(286, 93, "stays", 12, MUT)),
    dot(t_later - 0.3, [(140, 77), (218, 77)], LIME, 8, 0.8),
    g("fade", t_alp, txt(180, 24, "since Alpenglow", 13, MUT)),
    g("pop", t_conf, rect(220, 116, 132, 28, G, 8, MUT, 1.5, True) + txt(286, 135, "= confirmed", 14, MUT)),
    g("up", t_tags, rect(56, 156, 184, 34, P, 8, LW) + txt(100, 178, f"alice +{KEPT_PAY}", 14, LW, code=True)),
    during(t_tags + 0.4, t_notice + 0.3, rect(140, 162, 94, 22, MID, 6) + txt(187, 178, "processed", 12, LW)),
    g("fade", t_notice + 0.3, rect(140, 162, 94, 22, LIME, 6) + txt(187, 178, "finalized", 12, G, weight=600)),
    g("pop", t_notice, rect(250, 158, 102, 30, LIME, 8) + txt(301, 178, "slot final", 13, G, weight=600)),
    g("up", t_wallet, rect(8, 212, 166, 52, P, 10, LW) + txt(91, 234, "wallet", 14, LW, weight=600) + txt(91, 254, "shows “pending”", 13, MUT)),
    g("up", t_shop, rect(186, 212, 166, 52, P, 10, LIME) + txt(269, 234, "shop", 14, LIME, weight=600) + txt(269, 254, "waits for final", 13, MUT)),
    cap("every update carries its level", t_shop + 0.8, y=290, fs=14),
)

# ---------- 14 the walk ----------
t_pays, t_runs, t_plugin, t_slow, t_log, t_looks, t_fills, t_pend, t_final = (
    T(14, "Bob pays", 0.3), T(14, "node runs", 1.6), T(14, "hands over", 3.2), T(14, "slow plugin", 5.2),
    T(14, "gives it offset", 7.6), T(14, "looks up her account", 10.2), T(14, "fills her buffer", 12.2), T(14, "sees pending", 13.8),
    T(14, "then final", 15.0))
parts = [node(), line("M72 37 H92", MID, 2), line("M180 56 V98", MID, 2), server()]
for i in range(4):
    parts.append(g("fade", 0.1, line(f"M180 140 L{CX[i] + 40} 156", MID, 2)))
    parts.append(buffer_frame(i))
    parts.append(client(i))
for i in range(4):
    parts.append(cell(i, LOG0 + i))
parts.append(rect(LX[4], LY, LW_, 34, "none", 6, MID, 2, True))
parts.append(g("fade", t_pays, rect(8, 66, 96, 24, P, 7, LW) + txt(56, 83, "Bob → Alice", 13, LW)))
parts.append(g("fade", t_runs, node(LIME)))
parts.append(dot(t_plugin, [(72, 37), (LX[4] + 24, 62)], LIME, 8, 0.9))
parts.append(g("fade", t_plugin, txt(8, 106, "plugin: hand", 12, LIME, "start") + txt(8, 121, "off at once", 12, LIME, "start")))
parts.append(g("pop", t_log, cell(4, NEXT, LIME, LIME, G)))
parts.append(dot(t_looks - 0.6, [(LX[4] + 24, 58), (270, 100)], LIME, 7, 0.5))
parts.append(g("fade", t_looks, server(LIME, "server 2", "alice account → Alice")))
parts.append(dot(t_fills, [(180, 142), (CX[0] + 40, 214)], LIME, 7, 0.6))
parts.append(g("pop", t_fills + 0.6, slot(0, 0, LIME)))
parts.append(during(t_pend, t_final, client(0, MUT, sub="pending", subink=LW)))
parts.append(g("fade", t_final, client(0, LIME, sub="final ✓", subink=LIME)))
parts.append(g("fade", t_final + 0.3, slot(0, 0, P)))
parts.append(cap("node, log, server, buffer, phone", t_final + 0.7, y=292, fs=14))
figs["Walk"] = join(*parts)

# ---------- 15 trade-off ----------
t_big, t_mem, t_thousand, t_five, t_long, t_nine, t_hel, t_48 = (
    T(15, "bigger buffer", 0.4), T(15, "older news", 2.4), T(15, "A thousand updates", 4.8), T(15, "five gigabytes", 6.6),
    T(15, "A longer log", 8.4), T(15, "nine gigabytes", 11.0), T(15, "Helius", 13.0), T(15, "forty eight hours", 14.2))
parts = [g("fade", t_big, txt(8, 20, "buffer per client", 14, LW, "start", weight=600))]
parts.append(g("up", t_big, box(8, 32, 56, 34, f"{LIMIT}", P, LIME, LW, 14)))
parts.append(g("up", t_big + 0.6, box(72, 32, 164, 34, f"{BIG:,}", P, CORAL, LW, 14)))
parts.append(g("fade", t_mem, txt(244, 46, "older news,", 13, CORAL, "start") + txt(244, 63, "more memory", 13, CORAL, "start")))
parts.append(g("fade", t_thousand, txt(8, 92, f"{BIG:,} updates × {_facts.CLIENTS:,} clients", 13, MUT, "start")))
parts.append(g("pop", t_five, txt(8, 118, f"up to {size(BIG_TOTAL)}", 18, CORAL, "start", weight=600)))
parts.append(g("fade", t_long, line("M8 134 H352", MID, 2) + txt(8, 160, "how long the log is kept", 14, LW, "start", weight=600)))
HOURS = _facts.PROVIDER_REPLAY_HOURS
parts.append(g("fade", t_nine, txt(8, 188, "1 hour", 13, MUT, "start")) + g("grow", t_nine, rect(70, 175, 6, 18, LIME, 2))
             + g("fade", t_nine + 0.2, txt(84, 190, size(LOG_HOUR), 15, LIME, "start", weight=600)))
parts.append(g("fade", t_48, txt(8, 222, f"{HOURS} hours", 13, MUT, "start")) + g("grow", t_48, rect(70, 209, 6 * HOURS * 0.9, 18, CORAL, 4)))
parts.append(g("fade", t_48 + 0.5, txt(70, 246, f"{size(LOG_LONG)} at our toy rate", 14, CORAL, "start", weight=600)))
parts.append(g("fade", t_hel, txt(8, 272, f"Helius replays about {HOURS} hours of Solana", 13, MUT, "start")))
figs["Tradeoff"] = join(*parts)

# ---------- 16 no undo ----------
t_sees, t_skips, t_sent, t_noundo, t_watch, t_tell, t_geth, t_removed = (
    T(16, "sees five coins", 0.6), T(16, "chain skips", 3.6), T(16, "already sent", 6.0), T(16, "sends no undo", 7.8), T(16, "watch the slots", 9.0),
    T(16, "tell Alice", 9.4), T(16, "Ethereum's Geth", 11.8), T(16, "marked removed", 14.4))


def block(x, y, n, stroke=MID, sub=None, ink=LW, subink=MUT, fill=P):
    return box(x, y, 82, 46, f"slot {n}", fill, stroke, ink, 13, sub=sub, subink=subink)


figs["NoUndo"] = join(
    g("up", 0.2, block(8, 40, BEFORE, LW)),
    during(t_sent, t_tell + 0.5, txt(60, 178, "already sent", 12, CORAL, weight=600)),
    g("up", t_sees, block(120, 40, DROPPED, LW, f"Alice +{LOST_PAY}", subink=LIME) + line("M90 63 H120", MID, 2.5)),
    g("fade", t_sees + 0.4, txt(161, 30, "processed", 13, LW)),
    g("fade", t_skips, block(120, 40, DROPPED, CORAL, "skipped", ink=CORAL, subink=CORAL)),
    g("up", t_skips + 0.3, block(232, 98, AFTER, LIME) + line("M50 86 V121 H232", LIME, 2.5)),
    g("up", t_sees + 0.8, rect(8, 186, 104, 62, P, 10, LW) + txt(60, 208, "Alice", 14, LW, weight=600)),
    g("out", t_tell + 0.5, g("fade", t_sees + 0.9, txt(60, 234, f"+{LOST_PAY} coins", 15, LIME, weight=600))),
    g("fade", t_tell + 0.5, txt(60, 234, "+0 coins", 15, CORAL, weight=600)),
    g("pop", t_noundo, box(232, 30, 120, 40, "no undo sent", P, CORAL, CORAL, 13)),
    g("up", t_watch, box(184, 186, 168, 62, "our service", P, LIME, LW, 14, sub="watches the slots")),
    g("fade", t_tell, line("M184 217 H116 m9 -7 l-9 7 l9 7", LIME, 2.5) + txt(148, 206, f"{DROPPED} gone", 12, LIME, weight=600)),
    g("up", t_geth, rect(8, 262, 344, 32, P, 8, MID) + txt(20, 283, "Ethereum logs, Geth:", 13, MUT, "start")),
    g("pop", t_removed, txt(340, 283, "removed: true", 14, LIME, "end", code=True, weight=600)),
)

# ---------- 17 two nodes ----------
t_stall, t_quiet, t_two, t_keep, t_name, t_second, t_beat, t_look = (
    T(17, "node stalls", 0.5), T(17, "goes quiet", 2.0), T(17, "read from two", 5.0), T(17, "keep the first", 6.6),
    T(17, "Name it by", 8.2), T(17, "second copy", 10.6), T(17, "heartbeat", 12.4), T(17, "Quiet and stuck", 14.6))
parts = [
    g("up", 0.2, box(8, 36, 76, 44, "node one", P, LW, LW, 13)),
    g("fade", t_stall, box(8, 36, 76, 44, "node one", P, CORAL, CORAL, 13) + txt(46, 98, "stalled", 13, CORAL, weight=600)),
    g("up", t_two, box(8, 122, 76, 44, "node two", P, LIME, LW, 13)),
    g("up", 0.3, box(134, 60, 92, 86, "dedupe", P, LW, LW, 14, sub="first wins")),
    g("fade", 0.3, line("M84 58 L134 90", MID, 2)),
    g("fade", t_two, line("M84 144 L134 116", MID, 2)),
    g("up", 0.4, box(272, 78, 80, 50, "clients", P, MID, LW, 13)),
    g("fade", 0.4, line("M226 103 H272", MID, 2)),
    during(t_quiet, t_two, txt(312, 150, "all quiet?", 13, CORAL, weight=600)),
]
parts.append(dot(t_keep, [(86, 144), (134, 118), (226, 103), (268, 103)], LIME, 7, 0.4))
parts.append(dot(t_keep + 0.9, [(86, 144), (134, 118), (226, 103), (268, 103)], LIME, 7, 0.4))
parts.append(g("up", t_name, rect(8, 180, 344, 30, P, 8, MID) + txt(180, 200, "key: slot + transaction + account", 14, LW, weight=600)))
parts.append(dot(t_second - 0.8, [(86, 58), (128, 88)], MUT, 7, 0.7))
parts.append(g("pop", t_second, txt(180, 46, "copy: dropped", 13, CORAL, weight=600)))
parts.append(g("fade", t_beat, txt(8, 240, "heartbeat to clients", 13, MUT, "start")))
for k in range(3):
    x = 8 + 116 * k
    parts.append(g("pop", t_beat + 0.4 + 0.7 * k, rect(x, 248, 104, 26, P, 7, LIME) + txt(x + 52, 266, f"slot {BEATS[k]}", 13, LIME, code=True)))
parts.append(cap("quiet and stuck look different", t_look, y=294, fs=14))
figs["TwoNodes"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"{len(figs)} figures, timings {'from narration' if CARDS else 'placeholder'}")
