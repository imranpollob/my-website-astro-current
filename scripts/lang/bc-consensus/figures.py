"""Generate the bc-consensus short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-consensus/figures.py src/components/shorts/figures/bc-consensus
Every vote count, block count and delay comes from sims/*.out, which scripts/lang/check.py compares
with real runs. Animation timings come from the narration's word timings in
public/shorts/bc-consensus/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-consensus"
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


# ---------- checked numbers ----------
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


SYB, RUL, DEL, SPL = read("sybil.out"), read("rules.out"), read("delays.out"), read("split.out")
N_HONEST, N_FAKE, SHARE = map(int, find(SYB, r"honest nodes (\d+) fake names (\d+) share (\d+)")[0])
NAME_BOB, NAME_CAROL = map(int, find(SYB, r"by name bob (\d+) carol (\d+) winner Carol")[0])
RES_BOB, RES_CAROL = map(int, find(SYB, r"by resource bob (\d+) carol (\d+) winner Bob")[0])
SPLITS = [(int(a), int(b)) for a, b in find(SYB, r"split names (\d+) weight (\d+)")]
MAJ_BOB, MAJ_CAROL = map(int, find(SYB, r"majority bob (\d+) carol (\d+) winner Carol")[0])
HEARD_BOB, HEARD_CAROL = map(int, find(RUL, r"heard first: bob (\d+) carol (\d+)")[0])
FIRST = {n: (got.split(), who) for n, got, who in find(RUL, r"first three at (N\d): (N\d N\d N\d) decides (\w+)")}
LIMIT, CALM = map(int, find(DEL, r"limit (\d+) calm from (\d+)")[0])
DELAYS = [int(x) for x in find(DEL, r"delays (.+)")[0][0].split()]
NN, BIG, SMALL = map(int, find(SPL, r"nodes (\d+) split (\d+) (\d+) rounds \d+")[0])
ORDER = find(SPL, r"order (.+)")[0][0].split()
B_BIG, B_SMALL = map(int, find(SPL, r"blocks big (\d+) small (\d+)")[0])
KEPT, DROPPED = map(int, find(SPL, r"healed kept (\d+) dropped (\d+)")[0])
QUORUM = int(find(SPL, r"voting needs (\d+) of .*")[0][0])
assert (N_HONEST, N_FAKE, NAME_BOB, NAME_CAROL) == (5, 1000, 5, 1000)  # spoken: a thousand, five
assert (HEARD_BOB, HEARD_CAROL) == (3, 2) and (NN, BIG, SMALL, QUORUM) == (10, 6, 4, 7)
assert (B_BIG, B_SMALL, KEPT, DROPPED) == (7, 3, 7, 3)  # spoken: seven and three
# The vote each node holds: the payment it heard first.
RING_NAMES = ["N1", "N2", "N3", "N4", "N5"]
HEARD = dict(find(RUL, r"node (N\d) heard (\w+)"))
assert list(HEARD) == sorted(RING_NAMES) and list(HEARD.values()).count("Bob") == HEARD_BOB
assert [sum(HEARD[s] == "Bob" for s in FIRST[n][0]) for n in ("N1", "N4")] == [2, 1]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + g("fade", t + 0.25, new)


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="4 4"'
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 5"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, d, color=LW, w=2.5):
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    a = (x2 - 9 * ux - 5 * uy, y2 - 9 * uy + 5 * ux)
    b = (x2 - 9 * ux + 5 * uy, y2 - 9 * uy - 5 * ux)
    head = line(f"M{a[0]:.1f} {a[1]:.1f} L{x2:g} {y2:g} L{b[0]:.1f} {b[1]:.1f}", color, w)
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", d, color, w) + g("fade", d + 0.45, head)


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def node(x, y, name, fill=LW, ink=G, r=23, edge=None, dash=False):
    """A computer on the network: a disc with its name."""
    return circle(x, y, r, fill, edge, 3, dash) + bold(x, y + 5, name, 14, ink)


def chip(x, y, who, w=54, h=22, fs=13):
    """A vote or payment tag. Bob is light, Carol is dark with a light edge."""
    if who == "Bob":
        return rect(x - w / 2, y - h / 2, w, h, LW, 7, LW) + bold(x, y + fs * 0.36, who, fs, G)
    if who == "Carol":
        return rect(x - w / 2, y - h / 2, w, h, P, 7, LW) + bold(x, y + fs * 0.36, who, fs, LW)
    return rect(x - w / 2, y - h / 2, w, h, P, 7, MUT, 2, True) + bold(x, y + fs * 0.36, who, fs, MUT)


def dot(x1, y1, x2, y2, t, color=LIME, dur=0.0, r=7):
    """A message that appears at (x1, y1) at time t, travels to (x2, y2) and stays there."""
    return move(t, t + 0.15, x1 - x2, y1 - y2, circle(x2, y2, r, color, G, 2))


def both(*parts):
    return "\n".join(parts)


# five nodes in a ring
RING = dict(N1=(180, 44), N2=(302, 118), N3=(256, 228), N4=(104, 228), N5=(58, 118))


def edges(names=tuple(RING), color=MID):
    out = []
    ks = list(names)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            (x1, y1), (x2, y2) = RING[a], RING[b]
            out.append(line(f"M{x1} {y1} L{x2} {y2}", color, 2))
    return "".join(out)


def between(a, b, f):
    (x1, y1), (x2, y2) = RING[a], RING[b]
    return x1 + (x2 - x1) * f, y1 + (y2 - y1) * f


def msg(a, b, t, color=LIME, stop=0.73):
    x1, y1 = between(a, b, 0.2)
    x2, y2 = between(a, b, stop)
    return dot(x1, y1, x2, y2, t, color)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = both(
    g("fade", 0.1, edges()),
    msg("N1", "N2", 0.6), msg("N5", "N1", 0.8), msg("N2", "N3", 1.0),
    g("pop", 0.2, node(*RING["N1"], "N1")), g("pop", 0.3, node(*RING["N2"], "N2")),
    g("pop", 0.4, node(*RING["N3"], "N3", CORAL, INK)), g("pop", 0.5, node(*RING["N4"], "N4", P, MUT, edge=MUT, dash=True)),
    g("pop", 0.6, node(*RING["N5"], "N5")),
    g("fade", 1.2, bold(104, 272, "off", 14, MUT)),
    g("fade", 1.4, bold(256, 272, "lying", 14, CORAL)),
    g("pop", 1.7, pill(126, 130, 108, 36, "no boss", P, LIME, LIME, 16)),
)

# ---------- 2 the puzzle ----------
t_mal, t_bob, t_car, t_one, t_three, t_two, t_who = (
    T(2, "Mallory sends", 0.6), T(2, "to Bob", 1.6), T(2, "also to", 2.6), T(2, "one agreed", 4.2),
    T(2, "Three of", 5.6), T(2, "Two heard", 7.6), T(2, "who decides", 10))
POS = [36, 108, 180, 252, 324]
items = [
    g("fade", 0.2, pill(130, 8, 100, 30, "Mallory", P, CORAL, CORAL, 14)),
    g("pop", t_bob, chip(64, 62, "Bob", 82, 26)) + g("fade", t_bob, txt(64, 96, "pay Bob", 13, LW)),
    g("pop", t_car, chip(296, 62, "Carol", 82, 26)) + g("fade", t_car, txt(296, 96, "pay Carol", 13, LW)),
    arrow(128, 30, 100, 48, t_bob - 0.2, CORAL), arrow(232, 30, 260, 48, t_car - 0.2, CORAL),
    g("pop", t_one, txt(180, 72, "one coin", 14, CORAL, weight=600)),
]
for i, (x, n) in enumerate(zip(POS, HEARD)):
    items.append(g("fade", 0.3 + 0.08 * i, node(x, 156, n)))
    t = (t_three if HEARD[n] == "Bob" else t_two) + 0.12 * i
    items.append(move(t, t + 0.15, 0, -36, chip(x, 204, HEARD[n])))
items += [
    g("fade", t_three, txt(180, 244, "heard first", 13, MUT)),
    g("pop", t_who, pill(70, 254, 220, 34, "Nobody is in charge.", P, CORAL, CORAL, 15)),
]
figs["FiveTwoAnswers"] = both(*items)

# ---------- 4 consensus ----------
t_cons, t_off, t_slow, t_lie, t_friends, t_noorg = (
    T(4, "Consensus", 0.4), T(4, "are off", 3.4), T(4, "are slow", 4.6), T(4, "some lie", 5.8),
    T(4, "Think of", 7.2), T(4, "no organiser", 9.6))
sx1, sy1 = between("N1", "N4", 0.2)
sx2, sy2 = between("N1", "N4", 0.3)  # stops above the order pills
figs["OneOrder"] = both(
    g("fade", 0.1, edges()),
    msg("N1", "N2", t_cons + 0.2), msg("N2", "N5", t_cons + 0.5, stop=0.87), msg("N5", "N1", t_cons + 0.8), msg("N2", "N1", t_cons + 1.1),
    g("fade", 0.2, "".join(node(*RING[n], n) for n in ("N1", "N2", "N5"))),
    g("fade", 0.2, node(*RING["N4"], "N4")), g("fade", 0.2, node(*RING["N3"], "N3")),
    g("fade", t_off, node(*RING["N4"], "N4", P, MUT, edge=MUT, dash=True) + bold(104, 272, "off", 14, MUT)),
    dot(sx1, sy1, sx2, sy2, t_slow, MUT),
    g("fade", t_slow + 0.2, bold(sx2 - 25, sy2 + 5, "slow", 14, MUT)),
    g("pop", t_lie, node(*RING["N3"], "N3", CORAL, INK) + bold(256, 272, "lying", 14, CORAL)),
    msg("N3", "N2", t_lie + 0.3, CORAL), msg("N3", "N5", t_lie + 0.5, CORAL, stop=0.86),
    g("pop", t_friends, pill(98, 112, 164, 28, "1. Mallory pays Bob", P, LIME, LW, 13)),
    g("pop", t_friends + 0.3, pill(98, 146, 164, 28, "2. Alice pays Carol", P, LIME, LW, 13)),
    g("fade", t_noorg, bold(180, 192, "one shared order", 14, LIME)),
)


# ---------- 5 safety ----------
t_final, t_safe, t_never, t_one, t_other, t_broken = (
    T(5, "Finalising", 0.4), T(5, "Safety means", 2.6), T(5, "never finalise", 3.8), T(5, "one settles", 6),
    T(5, "another on", 7.6), T(5, "safety is broken", 9))


def book(x, y, name):
    return rect(x, y, 152, 92, P, 10, LW) + bold(x + 76, y + 22, name, 14, MUT) + line(f"M{x + 12} {y + 34} H{x + 140}", MID, 2)


def entry(x, y, s, ok=True, t=0.0):
    fill, ink = (LIME, G) if ok else (CORAL, INK)
    return rect(x + 12, y + 46, 128, 32, fill, 8) + bold(x + 76, y + 67, s, 14, ink)


figs["NeverTwoTruths"] = both(
    g("fade", 0.2, book(18, 22, "honest node A")), g("fade", 0.3, book(190, 22, "honest node B")),
    g("pop", t_final, entry(18, 22, "pay Bob \u2713")), g("pop", t_never, entry(190, 22, "pay Bob \u2713")),
    g("pop", t_never + 0.8, bold(180, 144, "\u2713 same history: safe", 15, LIME)),
    g("fade", t_one - 0.3, book(18, 164, "honest node A")), g("fade", t_one - 0.3, book(190, 164, "honest node B")),
    g("pop", t_one, entry(18, 164, "pay Bob \u2713")),
    g("pop", t_other, entry(190, 164, "pay Carol \u2713", False)),
    g("fade", t_broken, g("shake", t_broken, bold(180, 282, "\u2717 two truths: not safe", 15, CORAL))),
)

# ---------- 6 liveness ----------
t_live, t_prog, t_new, t_never, t_safe, t_useless, t_both = (
    T(6, "Liveness means", 0.3), T(6, "making progress", 1.6), T(6, "New payments", 3.2), T(6, "never decides", 5.4),
    T(6, "perfectly safe", 6.8), T(6, "useless", 8.4), T(6, "need both", 9.6))


def blk(x, y, label, fill=LW, ink=G):
    return rect(x, y, 56, 48, fill, 8) + bold(x + 28, y + 30, label, 14, ink)


xs = [8, 80, 152, 224, 296]
items = [g("fade", 0.1, txt(8, 28, "a system that keeps going", 14, LIME, "start", weight=600))]
times = [t_live, t_prog, t_new, t_new + 0.6, t_new + 1.2]
for i, x in enumerate(xs):
    if i:
        items.append(g("fade", times[i], line(f"M{x - 16} 70 H{x}", LIME, 3)))
    items.append(g("pop", times[i], blk(x, 46, str(i + 1))))
items += [
    g("fade", t_never, txt(8, 148, "a system that never decides", 14, CORAL, "start", weight=600)),
    g("fade", t_never, blk(8, 166, "1")),
    g("fade", t_never + 0.4, "".join(rect(x, 166, 56, 48, "none", 8, MID, 2, True) + bold(x + 28, 196, "?", 18, MUT) for x in xs[1:])),
    g("pop", t_safe, pill(22, 232, 152, 30, "\u2713 nothing wrong", P, LIME, LIME, 14)),
    g("pop", t_useless, pill(186, 232, 152, 30, "\u2717 nothing done", P, CORAL, CORAL, 14)),
    cap("Safety and liveness: both.", t_both),
]
figs["NeverStuck"] = both(*items)

# ---------- 7 the liar ----------
t_silent, t_bobf, t_carf, t_sig, t_byz, t_gen = (
    T(7, "go silent", 1), T(7, "tell one node", 2.4), T(7, "tell another", 4), T(7, "Signatures", 5.6),
    T(7, "Byzantine", 8), T(7, "generals", 9.4))
figs["TwoStories"] = both(
    g("fade", 0.2, line("M180 76 L68 168 M180 76 L292 168", MID, 2)),
    g("fade", 0.2, node(180, 58, "N3", CORAL, INK, 28)),
    g("fade", 0.3, node(68, 180, "N1", r=28)), g("fade", 0.3, node(292, 180, "N5", r=28)),
    g("fade", t_silent, bold(180, 20, "faulty node", 14, CORAL)),
    move(t_bobf, t_bobf + 0.2, 62, -50, pill(58, 106, 112, 30, "Bob first", LW, LW, G, 14)),
    move(t_carf, t_carf + 0.2, -62, -50, pill(190, 106, 112, 30, "Carol first", P, CORAL, CORAL, 14)),
    g("pop", t_bobf + 1.0, bold(68, 232, "believes: Bob", 14, LW)),
    g("pop", t_carf + 1.0, bold(292, 232, "believes: Carol", 14, CORAL)),
    g("pop", t_sig, txt(180, 182, "both signed", 13, MUT) + txt(180, 200, "by N3 \u270e", 13, MUT)),
    g("fade", t_byz, pill(70, 248, 220, 34, "a Byzantine fault", P, CORAL, CORAL, 16)),
)

# ---------- 8 rule one ----------
t_rule, t_five, t_usually, t_bobw, t_crash, t_never = (
    T(8, "Say a node", 0.4), T(8, "all five", 1.8), T(8, "Usually", 3.4), T(8, "Bob wins", 4.4),
    T(8, "crashes", 6.4), T(8, "never comes", 8.6))
BX = [36, 108, 180, 252, 324]


def slot(x, y, who=None):
    base = rect(x - 30, y - 17, 60, 34, P, 8, MID)
    return base + (chip(x, y, who) if who else "")


items = [g("fade", 0.1, bold(180, 22, "rule 1: wait for all five", 15, LIME))]
items.append(g("fade", 0.2, "".join(node(x, 62, n, r=19) for x, n in zip(BX, HEARD))))
items.append(g("fade", 0.3, "".join(slot(x, 122) for x in BX)))
for i, (x, n) in enumerate(zip(BX, HEARD)):
    t = t_five + 0.25 * i
    items.append(move(t, t + 0.1, 0, -42, chip(x, 122, HEARD[n])))
items.append(during(t_bobw, t_crash, bold(180, 166, f"\u2713 decided: Bob, {HEARD_BOB} to {HEARD_CAROL}", 16, LIME)))
# second run: N5 crashes, its vote never arrives
items.append(g("fade", t_crash, node(324, 62, "N5", P, CORAL, 19, CORAL, True)))
items.append(g("fade", t_crash + 0.1, rect(2, 100, 356, 44, G, 0) + "".join(slot(x, 122, HEARD[n]) for x, n in zip(BX[:4], list(HEARD)[:4]))
              + rect(294, 105, 60, 34, P, 8, CORAL, 2, True) + bold(324, 128, "?", 18, CORAL)))
items.append(g("fade", t_crash + 0.4, bold(180, 176, "waiting for N5 ...", 15, CORAL)))
# a clock that keeps turning
for i, t in enumerate((t_crash + 0.8, t_crash + 1.5, t_never, t_never + 0.6)):
    items.append(g("pop", t, pill(48 + 68 * i, 194, 60, 30, ["1 s", "1 min", "1 hour", "..."][i], P, MUT, MUT, 13)))
items.append(cap("Never wrong, but stuck.", t_never + 0.3, y=262, color=CORAL))
figs["WaitForAll"] = both(*items)

# ---------- 9 rule two ----------
t_three, t_speed, t_a, t_b, t_dis, t_gone = (
    T(9, "three votes", 1.6), T(9, "different speeds", 3.6), T(9, "One node", 5), T(9, "Another hears", 7),
    T(9, "They disagree", 9), T(9, "gone", 10))


def viewer(y, name, got, t, result, color):
    ink = G if color == LIME else INK
    out = [g("fade", 0.3, node(36, y + 24, name, r=22) + txt(36, y + 62, "sees", 13, MUT))]
    for i, s in enumerate(got):
        x = 106 + 64 * i
        out.append(g("fade", 0.3, rect(x - 29, y + 7, 58, 34, P, 8, MID)))
        out.append(move(t + 0.35 * i, t + 0.35 * i + 0.1, 0, -20, chip(x, y + 24, HEARD[s], 54, 24)))
    out.append(g("pop", t + 1.4, rect(284, y + 7, 70, 34, color, 8) + bold(319, y + 29, result, 14, ink)))
    return "".join(out)


figs["GoEarly"] = both(
    g("fade", 0.1, bold(180, 22, "rule 2: decide on the first three", 15, LIME)),
    g("fade", t_speed, txt(180, 48, "messages arrive in different orders", 13, MUT)),
    viewer(64, "N1", FIRST["N1"][0], t_a, FIRST["N1"][1], LIME),
    viewer(160, "N4", FIRST["N4"][0], t_b, FIRST["N4"][1], CORAL),
    g("fade", t_dis, g("shake", t_dis, bold(180, 254, "\u2717 two different answers", 16, CORAL))),
    cap("Never stuck, but not safe.", t_gone, y=282, color=CORAL),
)

# ---------- 10 the limit ----------
t_year, t_any, t_crash, t_no, t_agree, t_finish, t_det = (
    T(10, "Fischer", 1), T(10, "any length", 4), T(10, "may crash", 5.6), T(10, "no deterministic", 7),
    T(10, "nodes agreeing", 8.6), T(10, "promise to finish", 9.8), T(10, "Deterministic means", 11.6))
items = [g("fade", t_year, bold(180, 24, "Fischer, Lynch, Paterson, 1985", 14, LW))]
for i in range(4):
    y = 44 + 40 * i
    t = [t_any, t_crash, t_no, t_agree][i]
    items.append(g("fade", t, txt(14, y + 20, f"step {i + 1}", 13, MUT, "start")
                   + rect(70, y, 176, 30, P, 8, MID) + txt(84, y + 20, "one message late", 13, MUT, "start")))
    items.append(g("pop", t + 0.4, rect(254, y, 92, 30, P, 8, CORAL) + bold(300, y + 20, "undecided", 13, CORAL)))
items += [
    g("fade", t_finish, bold(180, 222, "... and so on, possibly forever", 15, CORAL)),
    g("pop", t_det, pill(44, 240, 272, 30, "deterministic: no dice rolls", P, MUT, MUT, 14)),
    cap("Agreement kept, no finish promised.", t_det + 0.8, y=290),
]
figs["NoPromise"] = both(*items)

# ---------- 11 partial synchrony ----------
t_add, t_unknown, t_below, t_before, t_after, t_name = (
    T(11, "one assumption", 1), T(11, "unknown moment", 2.4), T(11, "below a limit", 3.8), T(11, "never disagrees", 6.4),
    T(11, "progress resumes", 8.4), T(11, "partial synchrony", 10))
bx = lambda i: 20 + 23 * i
BASE = 210
unit = 15
items = [g("fade", 0.1, txt(8, 18, "message delay (toy)", 13, MUT, "start")), g("fade", 0.1, line(f"M12 {BASE} H348", MID, 3))]
for i, d in enumerate(DELAYS):
    calm = i >= CALM
    t = (t_add + 0.12 * i) if not calm else (t_below + 0.15 * (i - CALM))
    items.append(g("up", t, g("fade", t, rect(bx(i), BASE - d * unit, 17, d * unit, LIME if calm else CORAL, 4))))
cx = bx(CALM) - 3
items += [
    g("fade", t_unknown, line(f"M{cx} 40 V{BASE + 6}", LW, 2.5, True) + txt(cx, 32, "calm begins: unknown", 13, LW)),
    g("fade", t_below, line(f"M{cx} {BASE - LIMIT * unit - 6} H350", LIME, 2.5, True) + txt(346, BASE - LIMIT * unit - 14, "limit", 13, LIME, "end")),
    g("pop", t_before, pill(14, 222, 166, 30, "\u2713 no disagreement", P, LIME, LIME, 14)),
    g("pop", t_after, pill(190, 222, 158, 30, "\u2713 decides again", P, LIME, LIME, 14)),
    cap("Partial synchrony.", t_name),
]
figs["StormPasses"] = both(*items)

# ---------- 12 the Sybil attack ----------
t_vote, t_check, t_fake, t_beat, t_name = (
    T(12, "one vote", 1), T(12, "Without someone", 2.6), T(12, "Mallory fakes", 5), T(12, "beats", 7),
    T(12, "Sybil attack", 9.2))
items = [
    g("fade", 0.2, "".join(node(32 + 40 * i, 46, n, r=17) for i, n in enumerate(HEARD))),
    g("fade", 0.3, txt(112, 84, f"{N_HONEST} honest nodes", 13, LW)),
    g("fade", t_check, pill(252, 30, 98, 32, "Mallory", P, CORAL, CORAL, 14)),
]
# a swarm of fake names, a sample of the thousand
for r in range(4):
    for c in range(14):
        k = r * 14 + c
        x, y = 26 + 23.7 * c, 112 + 22 * r
        items.append(g("pop", t_fake + 0.025 * k, circle(x, y, 8, CORAL)))
items += [
    g("fade", t_fake + 1.0, txt(180, 206, f"{N_FAKE:,} fake names", 14, CORAL, weight=600)),
    g("fade", t_beat, bold(10, 232, "Bob", 14, LW, "start") + rect(56, 220, 5, 16, LW, 2) + bold(72, 233, str(NAME_BOB), 14, LW, "start")),
    g("fade", t_beat, bold(10, 256, "Carol", 14, CORAL, "start")) + g("grow", t_beat + 0.2, rect(56, 244, 250, 16, CORAL, 4)),
    g("fade", t_beat + 0.9, bold(314, 257, f"{NAME_CAROL:,}", 14, CORAL, "start")),
    cap("A Sybil attack.", t_name, y=286, color=CORAL),
]
figs["ThousandVoters"] = both(*items)

# ---------- 13 weigh by a resource ----------
t_weigh, t_pow, t_pos, t_split, t_five, t_most = (
    T(13, "weigh each", 1), T(13, "computing power", 3), T(13, "coins locked", 5), T(13, "now split", 7),
    T(13, "against five", 8.4), T(13, "owns most", 10))
U = 0.042  # pixels per resource unit
BL = 14


def blocks(y, n, color, ink, label):
    w = SHARE * U
    return "".join(rect(BL + 60 + (w + 2) * i, y, w, 30, color, 5) for i in range(n))


W = SHARE * U
items = [
    g("fade", t_weigh, bold(180, 24, "weight, not names", 16, LIME)),
    g("pop", t_pow, pill(18, 40, 154, 32, "computing power", P, LIME, LW, 14)),
    g("pop", t_pos, pill(188, 40, 154, 32, "locked coins", P, LIME, LW, 14)),
    g("fade", t_weigh + 0.5, bold(14, 112, "Bob", 14, LW, "start") + bold(14, 164, "Carol", 14, CORAL, "start")),
]
for i in range(RES_BOB // SHARE):
    items.append(g("pop", t_five + 0.14 * i, rect(64 + (W + 3) * i, 92, W, 30, LW, 5)))
items.append(g("fade", t_five + 0.8, bold(318, 112, f"{RES_BOB:,}", 14, LW, "start")))
# Mallory's one share, cut into slivers for the fake names
slivers = "".join(rect(64 + i * (W / 14), 144, W / 14 - 1, 30, CORAL, 0) for i in range(14))
items.append(g("fade", t_weigh + 0.5, swap(t_split, rect(64, 144, W, 30, CORAL, 5), slivers)))
items.append(g("fade", t_split + 0.4, bold(64 + W + 10, 164, f"{RES_CAROL:,}", 14, CORAL, "start") + txt(64 + W + 56, 164, f"in {N_FAKE:,} names", 13, CORAL, "start")))
items += [
    g("pop", t_five + 1.1, bold(180, 204, "\u2713 Bob wins", 16, LIME)),
    g("fade", t_most, rect(14, 222, 332, 36, P, 10, CORAL) + txt(180, 245, f"if Mallory held {MAJ_CAROL:,}, Carol wins", 14, CORAL, weight=600)),
    cap("Honest must hold the most.", t_most + 0.8),
]
figs["CostSomething"] = both(*items)

# ---------- 14 not consensus ----------
t_call, t_fake, t_adds, t_rule, t_whole = (
    T(14, "call proof", 0.6), T(14, "fake identities", 3), T(14, "adds a block", 5), T(14, "a rule", 7),
    T(14, "whole package", 9.4))


def layer(y, title, sub, color):
    return rect(30, y, 260, 52, P, 10, color, 2.5) + bold(160, y + 22, title, 15, color) + txt(160, y + 41, sub, 13, MUT)


figs["WholePackage"] = both(
    g("fade", t_call, pill(46, 6, 268, 30, "\u201cproof of work is consensus\u201d", P, MUT, LW, 14)),
    g("fade", t_fake - 0.2, line("M62 22 H298", CORAL, 3)),
    g("up", t_fake, g("fade", t_fake, layer(52, "who counts", "work or stake stops fakes", LIME))),
    g("up", t_adds, g("fade", t_adds, layer(114, "who adds a block", "work or stake helps pick", LIME))),
    g("up", t_rule, g("fade", t_rule, layer(176, "which history to follow", "a separate rule", LW))),
    g("fade", t_whole, line("M302 56 q22 0 14 40 q-2 40 20 46 q-22 6 -20 46 q8 40 -14 40", LIME, 3)),
    g("pop", t_whole + 0.3, bold(180, 258, "all of it together", 15, LW)),
    cap("= consensus", t_whole + 0.7, y=284, fs=17),
)

# ---------- 15 two families ----------
t_first, t_work, t_btc, t_part, t_second, t_vote, t_name, t_later = (
    T(15, "first family", 0.8), T(15, "most work", 2), T(15, "Bitcoin does", 4), T(15, "guards old", 5),
    T(15, "second family", 6.6), T(15, "votes on", 7.6), T(15, "Byzantine fault", 9.4), T(15, "Later parts", 11))


def chain_pic(x, y, t):
    out = []
    for i in range(3):
        out.append(g("pop", t + 0.25 * i, rect(x + 40 * i, y, 28, 28, LW, 6)))
        if i:
            out.append(g("fade", t + 0.25 * i, line(f"M{x + 40 * i - 12} {y + 14} H{x + 40 * i}", LW, 3)))
    return "".join(out)


def voters(x, y, t):
    return "".join(g("fade", t, circle(x + 26 * i, y + 8, 9, MID)) + g("pop", t + 0.2 * i, circle(x + 26 * i, y + 8, 9, LIME)
                   + bold(x + 26 * i, y + 13, "\u2713", 12, G)) for i in range(4))


figs["TwoFamilies"] = both(
    g("fade", 0.2, pill(116, 10, 128, 32, "consensus", P, LIME, LW, 15)),
    drawn("M140 42 L92 74", t_first, LIME, 3), drawn("M220 42 L268 74", t_second, LIME, 3),
    g("up", t_first, g("fade", t_first, rect(8, 76, 166, 166, P, 12, LW) + bold(91, 100, "longest chain", 15, LW))),
    chain_pic(36, 116, t_work),
    g("fade", t_work, txt(91, 166, "follow the most work", 13, MUT)),
    g("fade", t_btc, txt(91, 190, "Bitcoin", 14, LIME, weight=600)),
    g("fade", t_later, txt(91, 224, "proof of work: later", 13, MUT)),
    g("up", t_second, g("fade", t_second, rect(186, 76, 166, 166, P, 12, LW) + bold(269, 100, "voting", 15, LW))),
    voters(230, 122, t_vote),
    g("fade", t_vote + 0.8, txt(269, 166, "enough yes: decided", 13, MUT)),
    g("fade", t_name, txt(269, 190, "BFT", 14, LIME, weight=600)),
    g("fade", t_later, txt(269, 224, "BFT voting: later", 13, MUT)),
    g("fade", t_part, bold(180, 272, "Part 5: work guards old blocks", 14, LIME)),
)

# ---------- 16 split, longest chain ----------
t_cable, t_split, t_rule, t_keep, t_seven, t_three, t_link, t_longer, t_drop = (
    T(16, "cable fails", 0.4), T(16, "split into", 1.8), T(16, "longest chain rule", 3.4), T(16, "keep building", 4.6),
    T(16, "seven blocks", 5.8), T(16, "side three", 7.4) + 0.35, T(16, "link returns", 8.8), T(16, "takes the longer", 9.8),
    T(16, "are dropped", 11.4))
NX = [22 + 29 * i for i in range(10)]


def ten(y, t_gap):
    """Ten node discs in a row; the last four slide right when the cable fails."""
    big = "".join(circle(NX[i], y, 11, LW) for i in range(BIG))
    small = "".join(circle(NX[i] + 45, y, 11, LW) for i in range(BIG, NN))
    return g("fade", 0.2, big) + move(0.2, t_gap, -29, 0, small)


def cut(t_in, t_out):
    return during(t_in, t_out, line("M194 14 l10 12 l-10 12 l10 12", CORAL, 3.5) + bold(199, 68, "\u2717", 16, CORAL))


def small_block(x, y, fill=LW):
    return rect(x, y, 24, 24, fill, 5)


# Block times follow the sim's order of rounds.
def build(y_big, y_small, t0, t1):
    out, ib, is_ = [], 0, 0
    step = (t1 - t0) / max(len(ORDER) - 1, 1)
    for k, side in enumerate(ORDER):
        t = t0 + step * k
        if side == "B":
            x = 16 + 34 * ib
            out.append(g("pop", t, small_block(x, y_big) + (line(f"M{x - 10} {y_big + 12} H{x}", LW, 3) if ib else "")))
            ib += 1
        else:
            x = 16 + 34 * is_
            out.append(g("pop", t, small_block(x, y_small) + (line(f"M{x - 10} {y_small + 12} H{x}", LW, 3) if is_ else "")))
            is_ += 1
    assert ib == B_BIG and is_ == B_SMALL
    return "".join(out)


items = [
    ten(40, t_split), cut(t_cable, t_link),
    g("fade", t_split + 0.4, txt(95, 72, f"side of {BIG}", 13, LW) + txt(284, 72, f"side of {SMALL}", 13, LW)),
    g("fade", t_rule, txt(16, 96, "chain on the big side", 13, MUT, "start") + txt(16, 164, "chain on the small side", 13, MUT, "start")),
    build(108, 172, t_keep, t_seven),
    g("pop", t_seven + 0.3, bold(326, 126, f"{B_BIG}", 18, LIME)),
    g("pop", t_three, bold(326, 190, f"{B_SMALL}", 18, LW)),
    g("fade", t_link, pill(108, 204, 144, 28, "\u2713 link is back", P, LIME, LIME, 14)),
    g("pop", t_longer, rect(10, 103, 8 + 34 * B_BIG, 34, "none", 8, LIME, 3)),
    g("fade", t_drop, "".join(small_block(16 + 34 * i, 172, CORAL) + bold(28 + 34 * i, 189, "\u2717", 14, INK) for i in range(B_SMALL))),
    g("fade", t_drop + 0.3, bold(188, 189, "thrown out", 14, CORAL, "start")),
    cap("Payments in them can come undone.", t_drop + 0.4, y=270, color=CORAL, fs=14),
]
figs["SplitChain"] = both(*items)

# ---------- 17 split, voting ----------
t_cut, t_need, t_later, t_neither, t_nothing, t_link, t_carry, t_undone = (
    T(17, "same way", 0.6), T(17, "seven yes", 2.4), T(17, "later part", 4), T(17, "Neither", 5.6),
    T(17, "nothing gets decided", 7), T(17, "link returns", 8.6), T(17, "carries on", 9.6), T(17, "undone", 11))


def meter(y, name, n, color, t):
    out = [g("fade", 0.3, bold(14, y + 18, name, 13, LW, "start"))]
    for i in range(QUORUM):
        out.append(g("fade", 0.3, rect(112 + 26 * i, y, 22, 26, P, 5, MID)))
    for i in range(n):
        out.append(g("pop", t + 0.1 * i, rect(112 + 26 * i, y, 22, 26, color, 5) + bold(123 + 26 * i, y + 18, "\u2713", 13, G if color != CORAL else INK)))
    return "".join(out)


items = [
    ten(40, t_cut), cut(t_cut, t_link),
    g("fade", t_need, bold(180, 90, f"a block needs {QUORUM} yes votes", 15, LIME)),
    during(t_need, t_link, meter(108, f"side of {BIG}", BIG, LW, t_need + 0.6) + meter(146, f"side of {SMALL}", SMALL, LW, t_need + 1.0)),
    during(t_neither, t_link, bold(328, 126, "\u2717", 18, CORAL) + bold(328, 164, "\u2717", 18, CORAL)),
    during(t_nothing, t_link, pill(62, 194, 236, 34, "waiting: no new blocks", P, MUT, MUT, 15)),
    g("fade", t_link + 0.3, meter(108, "all ten", QUORUM, LIME, t_link + 0.5)),
    g("pop", t_carry + 0.4, pill(62, 194, 236, 34, "\u2713 next block decided", P, LIME, LIME, 15)),
    cap("It paused, but never split.", t_undone, y=266),
]
figs["VotingStops"] = both(*items)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
