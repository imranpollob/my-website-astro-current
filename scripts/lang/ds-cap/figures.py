"""Generate the ds-cap short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/ds-cap/figures.py src/components/shorts/figures/ds-cap
Balances, block counts and stake numbers come from the sims in sims/. Animation timings come from the narration's
word timings in public/shorts/ds-cap/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import _chains as ch  # noqa: E402
import register as reg  # noqa: E402  (prints nothing harmful; asserts run on import)

OUT = sys.argv[1]
SLUG = "ds-cap"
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


MISSING = []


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
    MISSING.append((card, phrase))
    return fallback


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


def move(d, dx, dy, inner):
    return g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def packet(t, x0, y0, x1, y1, inner):
    """inner is drawn at (x1, y1); it flies there from (x0, y0) and vanishes on arrival."""
    return during(t, t + 0.85, move(t + 0.15, x0 - x1, y0 - y1, inner))


def swap(t, old, new):
    return out(t, old) + fade(t + 0.25, new)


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
    return line(x - r, y - r, x + r, y + r, color, w) + line(x + r, y - r, x - r, y + r, color, w)


def tick(x, y, color=LIME, w=3.5):
    return f'<path d="M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def caption(s, d, color=LIME, y=288, fs=15):
    return fade(d, bold(180, y, s, fs, color))


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def join(*parts):
    return "\n".join(parts)


# ---------- the two data centres and the cable ----------
def centre(x, name, y=60, h=116):
    return rect(x, y, 128, h, P, 12, MID) + txt(x + 64, y + 18, name, 12, MUT)


def server(cx, y, name, value=None, color=LW):
    o = rect(cx - 44, y, 88, 66, G, 9, LIME, 2.5) + bold(cx, y + 20, name, 13, MUT)
    if value is not None:
        o += bold(cx, y + 52, str(value), 28, color)
    return o


def value_text(cx, y, v, color=LW):
    return bold(cx, y + 52, str(v), 28, color)


def cable(x1, x2, y):
    return line(x1, y, x2, y, LW, 4)


def cut_mark(cx, y, r=11):
    """A coral break in the middle of the cable."""
    return (rect(cx - r, y - 6, 2 * r, 12, G, 0)
            + line(cx - 8, y - 11, cx - 2, y + 11, CORAL, 3.5) + line(cx + 2, y - 11, cx + 8, y + 11, CORAL, 3.5))


def cut_at(t, cx, y, label=True, ly=None):
    o = pop(t, cut_mark(cx, y))
    if label:
        o += fade(t + 0.2, bold(cx, ly or y + 30, "cut", 13, CORAL))
    return o


def lost(t, x0, x1, y):
    """A message that reaches the cut and dies there."""
    mid = (x0 + x1) / 2 - 16
    return (packet(t, x0, y, mid, y, circle(mid, y, 7, LIME, G))
            + during(t + 0.8, t + 1.9, cross(mid, y, 7)))


LX, RX = 70, 290          # server centres
CY = 126                  # cable height

figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    up(0.2, centre(6, "data centre 1") + centre(226, "data centre 2")),
    cable(134, 226, CY),
    cut_at(0.9, 180, CY, ly=106),
    up(0.4, server(LX, 90, "S1", reg.NEW, LIME)),
    up(0.6, server(RX, 90, "S2", reg.OLD, CORAL)),
    up(1.3, arrow(RX, 214, RX, 182, MUT, 2.5) + pill(RX - 56, 218, 112, 34, "balance?", P, LW, LW, 15)),
    caption("refuse, or answer old?", 1.8, LIME, 282, 19),
)

# ---------- 2 the puzzle ----------
t_each, t_ten, t_cable, t_spend, t_ask, t_say = (
    T(2, "Two data centres", 0.2), T(2, "ten coins", 2.2), T(2, "cable between", 3.6),
    T(2, "Alice spends", 5.4), T(2, "somebody asks", 7.4), T(2, "What should", 9.6))
figs["CutCable"] = join(
    up(t_each, centre(6, "data centre 1") + centre(226, "data centre 2")),
    up(t_each + 0.2, server(LX, 90, "S1") + server(RX, 90, "S2")),
    fade(t_each + 0.6, cable(134, 226, CY)),
    fade(t_ten, txt(180, 30, "Alice's balance", 13, MUT)),
    swap(t_spend + 0.8, fade(t_ten, value_text(LX, 90, reg.OLD)), value_text(LX, 90, reg.NEW, LIME)),
    fade(t_ten, value_text(RX, 90, reg.OLD)),
    cut_at(t_cable, 180, CY, ly=106),
    up(t_spend - 0.2, pill(14, 232, 112, 30, f"spend {reg.SPEND}", LIME, LIME, G, 14)),
    packet(t_spend, LX, 228, LX, 180, circle(LX, 180, 9, LIME, G)),
    fade(t_spend + 0.2, arrow(LX, 228, LX, 180, LIME, 2)),
    up(t_ask - 0.2, pill(234, 232, 112, 30, "balance?", P, LW, LW, 14)),
    packet(t_ask, RX, 228, RX, 180, circle(RX, 180, 9, LW, G)),
    fade(t_ask + 0.2, arrow(RX, 228, RX, 180, LW, 2)),
    pop(t_say, rect(156, 196, 48, 48, CORAL, 24) + bold(180, 231, "?", 30, INK)),
    caption("what should S2 say?", t_say + 0.5),
)

# ---------- 4 refuse or answer old ----------
t_two, t_refuse, t_later, t_answer, t_old, t_keeps, t_up, t_both = (
    T(4, "two moves", 1.0), T(4, "can refuse", 2.2), T(4, "try again", 3.4), T(4, "Or it can", 4.8),
    T(4, "that is old", 6.8), T(4, "Refusing keeps", 8.0), T(4, "Answering keeps", 9.8), T(4, "cannot do both", 12.2))


def lane(y, name, reply_svg, t_in):
    o = up(t_in, rect(8, y, 344, 100, P, 12, MID) + bold(24, y + 22, name, 14, LIME, "start")
           + rect(236, y + 24, 102, 62, G, 9, LIME, 2.5) + bold(287, y + 46, "S2", 13, MUT)
           + bold(287, y + 74, str(reg.OLD), 22, LW))
    return o


ASK_Y = 62
figs["TwoMoves"] = join(
    fade(t_two, txt(180, 24, "S2 cannot hear S1", 13, CORAL)),
    lane(38, "refuse", "", t_refuse),
    packet(t_refuse + 0.4, 30, 108, 226, 108, circle(226, 108, 8, LW, G)),
    fade(t_later, arrow(228, 110, 160, 110, LW, 2) + pill(32, 92, 126, 34, "try later", P, LW, LW, 15)),
    lane(152, "answer", "", t_answer),
    packet(t_answer + 0.4, 30, 222, 226, 222, circle(226, 222, 8, LW, G)),
    fade(t_old, arrow(228, 224, 160, 224, CORAL, 2) + pill(32, 206, 126, 34, f"{reg.OLD} (old)", CORAL, CORAL, INK, 15)),
    pop(t_keeps, tick(124, 56) + bold(140, 61, "true", 13, LIME, "start")),
    pop(t_up, tick(124, 170) + bold(140, 175, "up", 13, LIME, "start")),
    caption("one or the other", t_both, CORAL, 280),
)

# ---------- 5 strict words ----------
t_c, t_lin, t_a, t_every, t_p, t_cut, t_lost, t_all = (
    T(5, "Consistency means", 0.4), T(5, "linearizable", 1.6), T(5, "Availability means", 3.6),
    T(5, "Every working", 4.6), T(5, "Partition tolerance means", 7.4), T(5, "network cut", 9.4),
    T(5, "messages get", 10.4), T(5, "cannot promise", 12.4))


def word_row(y, letter, name, t_name, definition, t_def):
    return (up(t_name, rect(8, y, 344, 66, P, 12, MID) + rect(18, y + 11, 44, 44, LIME, 10)
               + bold(40, y + 42, letter, 26, G) + bold(74, y + 26, name, 16, LW, "start"))
            + fade(t_def, txt(74, y + 49, definition, 13, MUT, "start")))


figs["StrictWords"] = join(
    word_row(14, "C", "Consistency", t_c, "linearizable: acts like one copy", t_lin),
    word_row(90, "A", "Availability", t_a, "every working node answers", t_every),
    word_row(166, "P", "Partition tolerance", t_p, "the network may lose messages", t_lost),
    pop(t_cut, line(286, 193, 334, 193, LW, 4) + cut_mark(310, 193, 9)),
    fade(t_all, rect(8, 244, 344, 40, CORAL, 10) + bold(180, 270, "no design can promise all three", 15, INK)),
)

# ---------- 6 the proof ----------
t_write, t_fin, t_then, t_read, t_never, t_answers, t_must, t_waits, t_na, t_third = (
    T(6, "A write", 0.3), T(6, "finishes on", 1.0), T(6, "Only then", 2.6), T(6, "a read start", 3.2),
    T(6, "never heard", 5.0), T(6, "If it answers", 7.0), T(6, "linearizable read must", 8.6),
    T(6, "If it waits", 11.2), T(6, "not available", 13.0), T(6, "There is no", 14.4))
assert t_third > 0
figs["LateRead"] = join(
    txt(16, 20, "time", 12, MUT, "start") + arrow(50, 16, 346, 16, MID, 2),
    bold(26, 70, "S1", 15, LW) + line(48, 65, 346, 65, MID, 2),
    bold(26, 172, "S2", 15, LW) + line(48, 167, 346, 167, MID, 2),
    up(t_write, pill(52, 48, 108, 34, f"write {reg.NEW}", LIME, LIME, G, 15)),
    pop(t_fin, circle(160, 65, 11, G, LIME, 2.5) + tick(160, 65, LIME, 3)),
    fade(t_fin + 0.2, txt(160, 40, "done", 12, LIME)),
    fade(t_then, line(186, 28, 186, 196, LW, 2, True)),
    up(t_read, pill(202, 150, 70, 34, "read", P, LW, LW, 15)),
    fade(t_never, line(104, 84, 134, 128, MUT, 2.5, True)) + packet(t_never, 104, 84, 134, 128, circle(134, 128, 7, LIME, G)),
    pop(t_never + 0.8, cross(138, 132, 9) + bold(114, 124, "lost", 12, CORAL)),
    fade(t_answers, arrow(276, 167, 290, 167, CORAL, 2) + pill(294, 150, 52, 34, str(reg.OLD), CORAL, CORAL, INK, 17)),
    fade(t_must, bold(286, 208, f"should be {reg.NEW}", 13, CORAL)),
    fade(t_waits, pill(20, 222, 154, 36, "answer " + str(reg.OLD), CORAL, CORAL, INK, 14) + txt(97, 276, "not linearizable", 13, CORAL)),
    fade(t_na, pill(186, 222, 154, 36, "wait for cable", P, MUT, MUT, 14) + txt(263, 276, "not available", 13, CORAL)),
)

# ---------- 7 not pick two ----------
t_say2, t_pick, t_fail, t_hard, t_cons, t_nocut, t_both2, t_brewer, t_mis = (
    T(7, "People say", 0.3), T(7, "pick any two", 1.2), T(7, "cables fail", 3.8), T(7, "during a cut", 6.0),
    T(7, "consistency or availability", 7.0), T(7, "With no cut", 8.8), T(7, "have both", 10.0), T(7, "Brewer", 11.2),
    T(7, "misleading", 13.4))
letters = "".join(rect(x, 22, 56, 44, P, 10, LW) + bold(x + 28, 52, s, 22, LW) for x, s in ((74, "C"), (152, "A"), (230, "P")))
figs["NotPickTwo"] = join(
    up(t_say2, letters),
    fade(t_pick, txt(180, 90, "“pick any two”", 16, MUT)),
    pop(t_fail, line(98, 85, 262, 85, CORAL, 3.5) + bold(180, 112, "cuts just happen", 13, CORAL)),
    fade(0.3, txt(180, 140, "the life of one network", 12, MUT)),
    fade(0.3, rect(8, 152, 344, 10, MID, 5)),
    fade(t_hard, rect(132, 152, 96, 10, CORAL, 5) + bold(180, 182, "cut", 13, CORAL)),
    fade(t_cons, bold(180, 206, "C or A", 17, CORAL)),
    fade(t_nocut, rect(8, 152, 118, 10, LIME, 5) + rect(234, 152, 118, 10, LIME, 5)
         + bold(67, 182, "no cut", 13, LIME) + bold(293, 182, "no cut", 13, LIME)),
    fade(t_both2, bold(67, 206, "C and A", 17, LIME) + bold(293, 206, "C and A", 17, LIME)),
    fade(t_brewer, rect(30, 232, 300, 46, P, 10, MID) + bold(180, 251, "Brewer, twelve years later:", 13, LW)),
    fade(t_mis, txt(180, 269, "“2 of 3” was always misleading", 13, MUT)),
)

# ---------- 8 the CA label ----------
t_call, t_ca, t_cut8, t_drop, t_one, t_pay, t_ref, t_tick, t_oldp = (
    T(8, "Some call", 0.3), T(8, "consistent and available", 1.4), T(8, "cut can still", 3.4),
    T(8, "drop one", 4.8), T(8, "one database", 6.6), T(8, "payment check", 8.4), T(8, "can refuse", 9.4),
    T(8, "price ticker", 10.8), T(8, "old price", 12.6))
figs["LabelCA"] = join(
    up(t_call, rect(96, 10, 168, 60, P, 12, LW) + bold(180, 34, "database", 14, MUT)),
    pop(t_ca, rect(146, 40, 68, 24, LIME, 8) + bold(180, 57, "“CA”", 15, G)),
    fade(t_cut8, line(20, 96, 340, 96, LW, 4)),
    cut_at(t_cut8 + 0.4, 180, 96, False),
    pop(t_drop, cross(180, 52, 16, CORAL, 4)),
    fade(t_drop + 0.2, txt(180, 126, "C or A must go", 14, CORAL)),
    fade(t_one, txt(180, 152, "choose per request", 13, LIME)),
    up(t_pay, rect(8, 164, 344, 50, P, 10, MID) + bold(24, 194, "payment check", 14, LW, "start")),
    pop(t_ref, pill(228, 172, 112, 34, "refuses", P, LW, LW, 14)),
    up(t_tick, rect(8, 224, 344, 50, P, 10, MID) + bold(24, 254, "price ticker", 14, LW, "start")),
    pop(t_oldp, pill(228, 232, 112, 34, "old price", CORAL, CORAL, INK, 14)),
)

# ---------- the chain scene: N1 N2 N3 on side A, N4 N5 on side B ----------
NODE_X = {"N1": 34, "N2": 88, "N3": 142, "N4": 250, "N5": 312}


def node(name, y, color=LIME):
    x = NODE_X[name]
    return circle(x, y, 22, P, color, 2.5) + bold(x, y + 5, name, 13, LW)


def node_group(y):
    return (rect(6, y - 34, 168, 68, "none", 14, MID) + rect(214, y - 34, 140, 68, "none", 14, MID)
            + "".join(node(n, y) for n in NODE_X))


# ---------- 9 three chains, one cut ----------
t_now, t_n123, t_60, t_n45, t_40, t_lies, t_only, t_three = (
    T(9, "Now cut", 0.3), T(9, "Nodes N1", 1.4), T(9, "sixty percent", 3.4), T(9, "N4 and N5", 5.4),
    T(9, "forty", 6.6), T(9, "Nobody lies", 7.8), T(9, "Only the cable", 8.8), T(9, "Three designs", 10.4))
NY9 = 74
figs["ThreeChains"] = join(
    fade(t_now, line(174, NY9, 214, NY9, LW, 4)),
    cut_at(t_now + 0.6, 194, NY9, False),
    fade(0.3, node_group(NY9)),
    fade(t_n123, "".join(circle(NODE_X[n], NY9, 25, "none", LIME, 3) for n in ("N1", "N2", "N3"))),
    pop(t_60, bold(90, 136, f"side A: {ch.SHARE_A}%", 17, LIME)),
    fade(t_n45, "".join(circle(NODE_X[n], NY9, 25, "none", LW, 3) for n in ("N4", "N5"))),
    pop(t_40, bold(284, 136, f"side B: {ch.SHARE_B}%", 17, LW)),
    fade(t_lies, txt(180, 24, "all honest, all running", 13, MUT)),
    up(t_three, pill(8, 180, 108, 44, "most work", P, LW, LW, 14)),
    up(t_three + 0.3, pill(126, 180, 108, 44, "voting", P, LW, LW, 14)),
    up(t_three + 0.6, pill(244, 180, 108, 44, "Ethereum", P, LW, LW, 14)),
    pop(t_three + 1.0, bold(62, 258, "?", 26, CORAL) + bold(180, 258, "?", 26, CORAL) + bold(298, 258, "?", 26, CORAL)),
)


# ---------- block rows ----------
def block(x, y, fill=LW, w=24):
    return rect(x, y, w, 24, fill, 5) + line(x - 6, y + 12, x - 1, y + 12, MUT, 2)


def trunk(y):
    return rect(12, y, 24, 24, MUT, 5) + rect(42, y, 24, 24, MUT, 5) + line(36, y + 12, 42, y + 12, MUT, 2)


def bx(i):
    return 74 + 30 * i


ROW_A, ROW_B = 58, 190
NA, NB = 7, 4             # blocks drawn; the real counts are in the labels


def row(y, n, t0, t1, fill):
    step = (t1 - t0) / max(n - 1, 1)
    return "".join(pop(t0 + step * i, block(bx(i), y, fill)) for i in range(n))


def side_tags():
    return (bold(12, ROW_A - 16, f"side A, {ch.SHARE_A}%", 13, LIME, "start")
            + bold(12, ROW_B - 16, f"side B, {ch.SHARE_B}%", 13, LW, "start"))


def cut_line():
    return (line(8, 136, 150, 136, CORAL, 3, True) + line(210, 136, 352, 136, CORAL, 3, True)
            + bold(180, 141, "cut", 14, CORAL))


# ---------- 10 Bitcoin keeps building ----------
pw = ch.pow_cut()
t_bit, t_miners, t_accept, t_day, t_big, t_small, t_avail = (
    T(10, "Bitcoin asks", 0.3), T(10, "Miners on", 2.6), T(10, "accept payments", 4.6), T(10, "In our toy", 6.2),
    T(10, "The big side", 8.4), T(10, "the small side", 10.8), T(10, "That is availability", 12.4))
figs["BothBuild"] = join(
    fade(0.3, side_tags() + trunk(ROW_A) + trunk(ROW_B) + cut_line()),
    row(ROW_A, NA, t_miners, t_big + 0.4, LIME),
    row(ROW_B, NB, t_miners + 0.3, t_big + 0.4, LW),
    pop(t_accept, pill(236, ROW_A - 38, 110, 28, "payments ✓", P, LIME, LW, 13)
        + pill(236, ROW_B - 38, 110, 28, "payments ✓", P, LIME, LW, 13)),
    fade(t_day, txt(180, 20, "a one day cut", 13, MUT)),
    pop(t_big, txt(286, ROW_A + 17, "…", 20, LIME) + bold(346, ROW_A + 48, f"{pw['A']} blocks", 17, LIME, "end")),
    pop(t_small, txt(196, ROW_B + 17, "…", 20, LW) + bold(346, ROW_B + 48, f"{pw['B']} blocks", 17, LW, "end")),
    caption("both sides keep answering", t_avail),
)

# ---------- 11 healing drops a branch ----------
t_fix, t_follow, t_rew, t_pay, t_conf, t_leaves, t_again, t_rival = (
    T(11, "cable is fixed", 0.6), T(11, "nodes follow", 1.6), T(11, "small side rewinds", 3.8),
    T(11, "A payment with", 6.2), T(11, "confirmations there", 7.4), T(11, "leaves the chain", 8.8),
    T(11, "mined again", 10.0), T(11, "rival spend", 11.6))
figs["HealDrop"] = join(
    side_tags() + trunk(ROW_A) + trunk(ROW_B),
    "".join(block(bx(i), ROW_A, LIME) for i in range(NA)) + txt(286, ROW_A + 17, "…", 20, LIME),
    bold(346, ROW_A + 48, f"{pw['A']} blocks", 15, LIME, "end"),
    out(t_fix, cut_line()),
    fade(t_fix + 0.3, line(8, 136, 352, 136, LW, 4)),
    fade(t_follow, arrow(100, 90, 100, 130, LIME, 3) + txt(110, 114, "most work wins", 13, LIME, "start")),
    "".join(out(t_rew + 0.35 * (NB - 1 - i), block(bx(i), ROW_B, LW)) for i in range(NB)),
    "".join(fade(t_rew + 0.35 * (NB - 1 - i) + 0.25, rect(bx(i), ROW_B, 24, 24, "none", 5, CORAL, 2, True)) for i in range(NB)),
    fade(t_rew + 0.9, bold(346, ROW_B + 17, f"{pw['B']} rewound", 15, CORAL, "end")),
    out(t_leaves, fade(t_pay, rect(74, 222, 210, 30, CORAL, 8) + bold(179, 242, f"a payment: {pw['B']} confirmations", 13, INK)
                       + line(86, 222, 86, 216, CORAL, 2.5))),
    fade(t_leaves + 0.25, pill(74, 222, 210, 30, "payment: not in the chain", P, CORAL, CORAL, 13)),
    fade(t_again, txt(180, 270, "it can be mined again", 13, LW)),
    fade(t_rival, txt(180, 289, "unless a rival spend won", 13, CORAL)),
)


# ---------- 12 a voting chain stops ----------
def meter(y, share, color):
    return rect(BAR_X, y, BAR_W * share / 100, 30, color, 6)


BAR_X, BAR_W = 40, 270
LINE_X = BAR_X + BAR_W * float(ch.TWO_THIRDS)
ROWS = (54, 128)          # bar tops for side A and side B


def bar_color(share):
    return LIME if ch.can_commit(share) else CORAL


def status(i, share):
    y = ROWS[i] + 38
    if ch.can_commit(share):
        return rect(52, y, 108, 26, LIME, 6) + bold(106, y + 18, "carries on", 13, G)
    return rect(52, y, 108, 26, P, 6, CORAL) + bold(106, y + 18, "stopped", 13, CORAL)


t_commit, t_two3, t_sixty, t_forty, t_stop, t_noconf, t_wait, t_seventy, t_only, t_bft = (
    T(12, "commits a block", 0.6), T(12, "two thirds", 2.0), T(12, "Sixty is", 4.4), T(12, "forty is", 5.8),
    T(12, "both sides stop", 7.2), T(12, "no blocks can", 8.4), T(12, "New payments", 9.8), T(12, "seventy thirty", 11.4),
    T(12, "only the big", 13.0), T(12, "The Blockchain", 15.0))
tA, tB = ch.SHARE_A, ch.SHARE_B
figs["VotingStops"] = join(
    txt(180, 18, "CometBFT (Tendermint) commit rule", 13, MUT),
    fade(0.3, rect(40, 54, 270, 30, P, 6, MID) + rect(40, 128, 270, 30, P, 6, MID)
         + bold(20, 74, "A", 15, LW) + bold(20, 148, "B", 15, LW)),
    fade(t_two3, line(LINE_X, 40, LINE_X, 170, LIME, 3, True) + bold(LINE_X, 36, "over two thirds", 13, LIME)),
    out(t_seventy, g("grow", t_sixty, meter(ROWS[0], tA, bar_color(tA))) + g("grow", t_forty, meter(ROWS[1], tB, bar_color(tB)))
        + fade(t_sixty, bold(346, 74, f"{tA}%", 15, bar_color(tA), "end"))
        + fade(t_forty, bold(346, 148, f"{tB}%", 15, bar_color(tB), "end"))),
    out(t_seventy, fade(t_stop, status(0, tA)) + fade(t_stop + 0.2, status(1, tB))),
    out(t_seventy, fade(t_noconf, tick(62, 218) + txt(78, 223, "no conflicting blocks", 14, LIME, "start"))
        + fade(t_wait, cross(62, 246, 6) + txt(78, 251, "new payments wait", 14, CORAL, "start"))),
    fade(t_seventy + 0.3, g("grow", t_seventy + 0.3, meter(ROWS[0], ch.ALT_A, bar_color(ch.ALT_A)))
         + g("grow", t_seventy + 0.3, meter(ROWS[1], ch.ALT_B, bar_color(ch.ALT_B)))
         + bold(346, 74, f"{ch.ALT_A}%", 15, bar_color(ch.ALT_A), "end")
         + bold(346, 148, f"{ch.ALT_B}%", 15, bar_color(ch.ALT_B), "end")),
    fade(t_only, status(0, ch.ALT_A) + status(1, ch.ALT_B)),
    fade(t_bft, txt(180, 240, "why two thirds?", 14, LW)),
    fade(t_bft + 0.5, txt(180, 262, "Blockchain: BFT quorums", 13, MUT)),
)

# ---------- 13 Ethereum does both ----------
et = ch.eth_cut()
addA = et["head"]["A"] - ch.FINAL_BEFORE
addB = et["head"]["B"] - ch.FINAL_BEFORE
FX = 68


def final_bar():
    """The finalized line, broken around the row labels."""
    return line(FX, 50, FX, 160, LIME, 4) + line(FX, 184, FX, 218, LIME, 4)


def more(y, fill):
    return txt(78 + 30 * (NA + 1) + 8, y + 17, "\u2026", 20, fill)


SLOTS_A = [c == "A" for c in et["slots"][:NA + 2]]


def slot_row(y, mine, t0, t1, fill):
    """Draw the first slots; a side only fills the slots of its own proposers."""
    n = NA + 1
    step = (t1 - t0) / n
    o = ""
    for i in range(n):
        x = 78 + 30 * i
        if (et["slots"][i] == "A") == (mine == "A"):
            o += pop(t0 + step * i, block(x, y, fill))
        else:
            o += fade(t0 + step * i, rect(x, y, 24, 24, "none", 5, MID, 2, True))
    return o


t_keeps13, t_needs, t_neither, t_line, t_part, t_latest, t_final = (
    T(13, "keeps proposing", 0.6), T(13, "finality needs", 3.0), T(13, "neither side", 5.2), T(13, "finalized line", 6.4),
    T(13, "Part eight", 8.6), T(13, "Asking for latest", 10.4), T(13, "Asking for finalized", 12.6))
figs["EthBoth"] = join(
    fade(0.3, side_tags() + trunk(ROW_A) + trunk(ROW_B) + cut_line()),
    slot_row(ROW_A, "A", t_keeps13, t_needs + 1.0, LIME),
    slot_row(ROW_B, "B", t_keeps13 + 0.2, t_needs + 1.0, LW),
    fade(t_needs + 1.0, more(ROW_A, LIME) + more(ROW_B, LW)),
    pop(t_keeps13 + 2.2, bold(346, ROW_A + 48, f"+{addA} blocks", 15, LIME, "end")
        + bold(346, ROW_B + 42, f"+{addB} blocks", 15, LW, "end")),
    fade(t_needs, txt(346, 20, "needs two thirds", 13, MUT, "end")),
    pop(t_line, final_bar() + bold(FX + 8, 118, "finalized: stuck", 13, LIME, "start")),
    fade(t_latest, pill(84, 244, 126, 28, "latest: newest", P, LW, LW, 13) + txt(147, 290, "always answers", 13, LW)),
    fade(t_final, pill(220, 244, 126, 28, "finalized", LIME, LIME, G, 13) + txt(283, 290, "both sides agree", 13, LIME)),
    fade(t_part, txt(40, 262, "tags:", 13, MUT)),
)

# ---------- 14 healing: the unfinalized tip ----------
t_fix14, t_more, t_loses, t_before, t_stays, t_beat, t_only14, t_cons14 = (
    T(14, "cable is fixed", 0.6), T(14, "more stake", 2.0), T(14, "loses", 4.2), T(14, "finalized before", 6.0),
    T(14, "stays put", 7.2), T(14, "has not beaten", 8.6), T(14, "Only its", 10.4), T(14, "stays consistent", 11.6))


def filled(mine):
    return [i for i in range(NA + 1) if (et["slots"][i] == "A") == (mine == "A")]


figs["TipDropped"] = join(
    side_tags() + trunk(ROW_A) + trunk(ROW_B) + final_bar(),
    "".join(block(78 + 30 * i, ROW_A, LIME) for i in filled("A")) + more(ROW_A, LIME),
    "".join(rect(78 + 30 * i, ROW_A, 24, 24, "none", 5, MID, 2, True) for i in filled("B")),
    "".join(rect(78 + 30 * i, ROW_B, 24, 24, "none", 5, MID, 2, True) for i in filled("A")),
    out(t_fix14, cut_line()),
    fade(t_fix14 + 0.3, line(8, 136, 58, 136, LW, 4) + line(80, 136, 352, 136, LW, 4)),
    out(t_loses, more(ROW_B, LW)),
    fade(t_more, arrow(196, 92, 196, 128, LIME, 3) + txt(204, 114, "more stake wins", 13, LIME, "start")),
    "".join(out(t_loses + 0.25 * k, block(78 + 30 * i, ROW_B, LW)) for k, i in enumerate(reversed(filled("B")))),
    "".join(fade(t_loses + 0.25 * k + 0.25, rect(78 + 30 * i, ROW_B, 24, 24, "none", 5, CORAL, 2, True))
            for k, i in enumerate(reversed(filled("B")))),
    fade(t_loses + 0.8, bold(346, ROW_B + 48, f"{addB} blocks dropped", 15, CORAL, "end")),
    fade(t_before, txt(12, 244, "finalized before the cut", 13, LIME, "start")),
    pop(t_stays, tick(36, ROW_A - 4 + 40) + tick(36, ROW_B - 4 + 40)),
    fade(t_beat, rect(8, 254, 344, 36, P, 10, CORAL) + out(t_only14, txt(180, 277, "the theorem still holds", 14, CORAL))),
    fade(t_only14 + 0.25, txt(180, 277, "only the finalized part agrees", 14, LIME)),
)

# ---------- 15 a very long cut ----------
half_a, half_b = int(ch.stake_left_needed(tA)), int(ch.stake_left_needed(tB))
t_stall, t_leak, t_cannot, t_weeks, t_count, t_finown, t_two15, t_slash, t_choose = (
    T(15, "finality stalls", 0.6), T(15, "inactivity leak", 2.0), T(15, "Stake that", 3.6), T(15, "After weeks", 5.8),
    T(15, "count two thirds", 7.2), T(15, "finalize its own", 8.6), T(15, "two finalized", 10.6),
    T(15, "Nobody is", 12.6), T(15, "people have", 14.0))


def view(y, who, here, away, left):
    """One side's chain: its own stake, then the unheard stake, of which the drained part fades out."""
    scale = 3.0
    x = 40
    o = fade(0.3, txt(x, y - 8, f"side {who}'s chain", 13, MUT, "start"))
    here_w, left_w, away_w = here * scale, left * scale, away * scale
    color = LIME if who == "A" else LW
    o += fade(0.3, rect(x, y, here_w, 30, color, 4) + bold(x + here_w / 2, y + 20, f"heard {here}", 13, G))
    o += fade(0.3, rect(x + here_w, y, left_w, 30, MID, 4))
    o += out(t_cannot, fade(0.3, rect(x + here_w + left_w, y, away_w - left_w, 30, MID, 0)
                            + txt(x + here_w + away_w / 2, y + 20, f"silent {away}", 13, LW)))
    o += fade(t_cannot + 0.3, rect(x + here_w + left_w, y, away_w - left_w, 30, "none", 0, CORAL, 1.5, True)
              + txt(x + here_w + left_w / 2, y + 20, str(left), 13, LW))
    return o


figs["LongCut"] = join(
    view(48, "A", tA, tB, half_a),
    view(128, "B", tB, tA, half_b),
    fade(t_leak, txt(180, 20, "inactivity leak", 15, CORAL)),
    fade(t_weeks, txt(346, 20, "weeks later", 13, MUT, "end")),
    pop(t_count, bold(40 + 3 * (tA + half_a) / 2, 100, f"{tA} of {tA + half_a}: two thirds", 13, LIME)),
    pop(t_count + 0.4, bold(40 + 3 * (tB + half_b) / 2, 180, f"{tB} of {tB + half_b}: two thirds", 13, LIME)),
    up(t_finown, pill(8, 196, 160, 30, "A finalizes block X", LIME, LIME, G, 13)),
    up(t_finown + 0.4, pill(192, 196, 160, 30, "B finalizes block Y", LW, LW, G, 13)),
    pop(t_two15, bold(180, 218, "≠", 24, CORAL) + txt(180, 248, "two final histories", 14, CORAL)),
    fade(t_slash, txt(180, 268, "nobody broke a slashing rule", 13, MUT)),
    fade(t_choose, bold(180, 289, "people must choose one", 15, CORAL)),
)

# ---------- 16 no cut, still a trade ----------
t_only16, t_later16, t_pacelc, t_if, t_else, t_far, t_slow, t_conf16, t_sd = (
    T(16, "only speaks", 0.4), T(16, "later paper", 2.0), T(16, "PACELC", 3.8), T(16, "If there is", 4.8),
    T(16, "Else choose", 7.2), T(16, "far copies", 9.4), T(16, "slower", 10.4), T(16, "more confirmations", 11.4),
    T(16, "System Design", 14.0))
figs["ElseTrade"] = join(
    up(t_only16, pill(122, 8, 116, 30, "network cut?", P, LW, LW, 14)),
    pop(t_pacelc, bold(304, 29, "PACELC", 15, LIME)),
    fade(t_later16, txt(304, 45, "Abadi, 2012", 12, MUT)),
    fade(t_if, line(150, 40, 92, 72, CORAL, 2.5) + txt(100, 52, "yes", 13, CORAL)
         + rect(8, 74, 160, 52, P, 10, CORAL) + bold(88, 96, "availability or", 14, LW) + bold(88, 115, "consistency", 14, LW)),
    fade(t_else, line(210, 40, 268, 72, LIME, 2.5) + txt(262, 62, "no", 13, LIME)
         + rect(192, 74, 160, 52, P, 10, LIME) + bold(272, 96, "latency or", 14, LW) + bold(272, 115, "consistency", 14, LW)),
    fade(t_far, rect(20, 160, 76, 40, P, 8, LIME) + bold(58, 185, "S1", 14, LW)
         + rect(264, 160, 76, 40, P, 8, LIME) + bold(302, 185, "S2, far", 14, LW) + line(96, 180, 264, 180, MID, 3)),
    packet(t_far + 0.2, 104, 180, 256, 180, circle(256, 180, 8, LIME, G)),
    packet(t_far + 1.0, 256, 180, 104, 180, circle(104, 180, 8, LW, G)),
    fade(t_slow, txt(180, 165, "wait: slower", 13, LIME)),
    up(t_conf16, rect(70, 220, 28, 24, LW, 5) + txt(84, 214, "paid", 12, LW)),
    "".join(pop(t_conf16 + 0.35 * i, rect(104 + 34 * i, 220, 28, 24, LIME, 5) + tick(118 + 34 * i, 232, G, 3)) for i in range(5)),
    fade(t_conf16 + 1.0, txt(180, 268, "more confirmations: surer, later", 14, LW)),
    fade(t_sd, txt(180, 289, "System Design: databases", 13, MUT)),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures")
for m in MISSING:
    print("MISSING cue", m)
