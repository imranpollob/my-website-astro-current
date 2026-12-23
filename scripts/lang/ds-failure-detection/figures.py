"""Generate the ds-failure-detection short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/ds-failure-detection/figures.py \
           src/components/shorts/figures/ds-failure-detection
Numbers come from sims/*.out. Animation timings come from the narration's word timings in
public/shorts/ds-failure-detection/audio/manifest.json; without it, placeholders are used.
"""
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "ds-failure-detection"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
WHITE = "#fff"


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


def up(d, inner):
    return g("up", d, inner)


def during(t_in, t_out, inner):
    """Shows from t_in and leaves at t_out."""
    return g("out", max(t_out, t_in + 0.4), fade(t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + fade(t + 0.25, new)


def move(t_show, t_move, dx, dy, inner, dur=None):
    """inner shows at t_show, offset by (dx, dy), and slides home starting at t_move."""
    extra = f";--dx:{dx:g}px;--dy:{dy:g}px" + (f";animation-duration:{dur:g}s" if dur else "")
    return fade(t_show, g("move", t_move, inner, extra))


def grow(d, inner, dur=None):
    return g("grow", d, inner, f";animation-duration:{dur:g}s" if dur else "")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, cls=""):
    c = f' class="{cls}"' if cls else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def path(d, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    return path(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", color, w, dash)


def drawn(d, delay, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{delay:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cross(x, y, r=8, color=CORAL, w=4):
    return path(f"M{x - r:g} {y - r:g} l{2 * r} {2 * r} M{x + r:g} {y - r:g} l{-2 * r} {2 * r}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return path(f"M{x - 7:g} {y:g} l5 6 l10 -13", color, w)


def box(x, y, w, h, name, state="ok", fs=15, sub=None):
    """A machine box, top left (x, y)."""
    fill, stroke, ink = {"ok": (P, LIME, LW), "dead": (CORAL, CORAL, INK), "off": (P, MID, MUT), "main": (LW, LW, G)}[state]
    out = rect(x, y, w, h, fill, 9, stroke)
    if sub:
        return out + bold(x + w / 2, y + h / 2 - 2, name, fs, ink) + txt(x + w / 2, y + h / 2 + 15, sub, 12, ink)
    return out + bold(x + w / 2, y + h / 2 + fs * 0.36, name, fs, ink)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def dot(x, y, fill=LW, r=8):
    """A message: a small envelope centred on (x, y)."""
    return rect(x - r - 2, y - r + 1, 2 * r + 4, 2 * r - 2, fill, 3) + path(f"M{x - r} {y - r + 3} L{x} {y + 2} L{x + r} {y - r + 3}", G, 1.6)


def send(t, x1, x2, y, fill=LW, dur=0.8, stop=None):
    """A message leaves x1 and travels to x2 along y. With stop=time it disappears then."""
    inner = move(t, t + 0.05, x1 - x2, 0, dot(x2, y, fill), dur)
    return g("out", stop, inner) if stop else inner


def spinner(x, y, r, color=LIME, w=4, track=MID):
    arc = (f'<g class="spin">{circle(x, y, r, "none")}'
           + path(f"M{x} {y - r} a{r} {r} 0 1 1 {-r} {r}", color, w) + "</g>")
    ring = circle(x, y, r, "none", track, w)
    return ring + arc


def caption(s, d, color=LIME, y=287, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


# ---------- numbers from the sims ----------
def read(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def one(text, pattern):
    found = re.findall(pattern, text)
    assert len(found) == 1, (pattern, found)
    return found[0]


PAIRS = read("allpairs")
ALL = {int(n): int(a) for n, a in re.findall(r"members (\d+): all-to-all (\d+)", PAIRS)}
BIG = max(int(n) for n in re.findall(r"members (\d+):.*per member 999 against", PAIRS))
PER_PROBE = int(one(PAIRS, r"members 1000: .*per member 999 against (\d+)"))
PER_ALL = int(one(PAIRS, r"members 1000: .*per member (\d+) against"))
GOS = read("gossip")
ROUNDS = {int(n): int(r) for n, r in re.findall(r"nodes (\d+): median (\d+) rounds", GOS)}
TRACE = [(int(h), [int(x) for x in new.split(",")]) for h, new in re.findall(r"trace round \d+: (\d+) have it, new ([\d,]+)", GOS)]
FANOUT = int(one(GOS, r"sends per node per round: (\d+)"))
PHI = read("phi")
CURVES = {name: [(float(a), float(b)) for a, b in re.findall(r"([\d.]+):([\d.]+)", one(PHI, name + r" curve (.*)"))] for name in ("calm", "shaky")}
AT_S = one(PHI, r"calm: phi at ([\d.]+) s")
AT13 = {name: float(one(PHI, name + r": phi at 1\.3 s ([\d.]+)")) for name in ("calm", "shaky")}
IND = read("indirect")
LONE = float(one(IND, r"direct only: ([\d.]+) in 100"))
HELPED = float(one(IND, r"with helpers: ([\d.]+) in 100"))
HELPERS = int(one(IND, r"helpers (\d+)"))
LOSS = int(one(IND, r"loss (\d+) in 100"))
MESH = read("mesh")
SCORES = {int(k): int(s) for k, s in re.findall(r"N3 delivered (\d) of 4: score ([+-]\d+)", MESH)}
LEFT = int(one(MESH, r"mesh size after prune: (\d+)"))
ADDED, FULL = (int(x) for x in one(MESH, r"new peers grafted: (\d+), mesh size (\d+)"))
CAS = read("cascade")
C400 = CAS.split("load 300")[0]
STEPS = [(int(a), int(p)) for a, p in re.findall(r"(\d) left, each at (\d+) percent", C400)]
START = int(one(C400, r"before, (\d+) percent each"))
C300 = "load 300" + CAS.split("load 300")[1]
SAFE_START = int(one(C300, r"before, (\d+) percent each"))
SAFE_AFTER = int(one(C300, r"4 left, each at (\d+) percent"))
assert PER_PROBE == 2 and PER_ALL == 999 and len(TRACE) == ROUNDS[100] == 6 and STEPS == [(4, 100), (3, 133), (2, 200), (1, 400)]


def comma(n):
    return f"{n:,}"


def node(x, y, name, state="ok", r=19, fs=14):
    fill, stroke, ink = {"ok": (P, LIME, LW), "dead": (CORAL, CORAL, INK), "off": (P, MID, MUT), "main": (LW, LW, G),
                         "lit": (LIME, LIME, G), "warn": (P, CORAL, LW)}[state]
    return circle(x, y, r, fill, stroke, 2.5) + bold(x, y + fs * 0.36, name, fs, ink)


def hop(t, a, b, fill=LW, dur=0.7, stop=None, r=7):
    """An envelope flying from point a to point b, gone on arrival unless stop says later."""
    inner = move(t, t + 0.02, a[0] - b[0], a[1] - b[1], dot(b[0], b[1], fill, r), dur)
    return g("out", stop if stop is not None else t + dur, inner)


def near(a, b, ra, rb):
    """The segment a to b, shortened by the two radii."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    return ((a[0] + dx * ra / n, a[1] + dy * ra / n), (b[0] - dx * rb / n, b[1] - dy * rb / n))


def link(a, b, color=MID, w=2, ra=21, rb=21, dash=False):
    p, q = near(a, b, ra, rb)
    return line(p[0], p[1], q[0], q[1], color, w, dash)


figs = {}

# ---------- 1. Cover ----------
rng = random.Random(7)
pos = [(48, 56), (128, 38), (222, 50), (306, 70), (76, 134), (172, 118), (300, 162), (46, 216), (140, 206), (232, 214)]
edges = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (1, 5), (5, 2), (3, 6), (4, 7), (7, 8), (8, 5), (8, 9), (9, 6), (5, 9)]
p = []
for a, b in edges:
    p.append(link(pos[a], pos[b], MID, 2.5, 17, 17))
ORDER = {5: 0, 4: 1, 1: 1, 2: 1, 8: 1, 9: 2, 0: 2, 7: 2, 3: 2}
for i, (x, y) in enumerate(pos):
    if i == 6:
        continue
    p.append(node(x, y, "", "off", 16) + pop(0.4 + 0.45 * ORDER[i], circle(x, y, 16, LIME)))
p.append(node(300, 162, "", "off", 16) + pop(1.9, circle(300, 162, 24, CORAL) + bold(300, 173, "?", 30, INK)))
p.append(caption("Silence is only a suspicion.", 2.1, y=270, fs=18))
figs["Cover"] = p

# ---------- 2. Node three has gone quiet ----------
t_link, t_quiet, t_dead, t_busy, t_cut, t_many, t_who, t_others = (
    T(2, "linked to", 1.6), T(2, "stops answering", 4.4), T(2, "Is it dead", 5.6), T(2, "or busy", 6.4), T(2, "cut off", 7.2),
    T(2, "thousands of nodes", 8.4), T(2, "Who should check", 10.0), T(2, "how would the others", 11.0))
ME, P2, P3, P4 = (52, 140), (170, 46), (188, 140), (170, 234)
p = []
rng = random.Random(3)
dots = "".join(circle(rng.randrange(14, 346), rng.randrange(14, 266), 3, MID) for _ in range(150))
p.append(fade(t_many, dots))
for q in (P2, P3, P4):
    p.append(drawn("M%g %g L%g %g" % (near(ME, q, 30, 23)[0] + near(ME, q, 30, 23)[1]), t_link, MID, 3))
p.append(node(ME[0], ME[1], "N1", "main", 28, 17) + txt(52, 186, "Alice's node", 12))
for q, n in ((P2, "N2"), (P4, "N4")):
    p.append(node(q[0], q[1], n))
    for k in range(4):
        t = t_link + 0.6 + k * 2.4
        p.append(hop(t, near(ME, q, 30, 23)[0], near(ME, q, 30, 23)[1], LW, 0.6))
        p.append(hop(t + 0.7, near(ME, q, 30, 23)[1], near(ME, q, 30, 23)[0], LIME, 0.6))
p.append(node(P3[0], P3[1], "N3"))
p.append(hop(t_link + 0.7, (86, 140), (164, 140), LW, 0.6))
p.append(hop(t_link + 1.5, (164, 140), (86, 140), LIME, 0.6))
p.append(hop(t_quiet - 0.6, (86, 140), (164, 140), LW, 0.6))
p.append(fade(t_quiet, node(P3[0], P3[1], "N3", "warn")))
p.append(hop(t_quiet + 0.5, (86, 140), (164, 140), LW, 0.6))
p.append(pop(t_quiet + 0.3, bold(126, 130, "no reply", 13, CORAL)))
for t, label, y in ((t_dead, "dead?", 92), (t_busy, "busy?", 138), (t_cut, "cut off?", 184)):
    p.append(up(t, pill(250, y - 16, 96, 32, label, P, CORAL, LW, 14)))
p.append(fade(t_who, pill(16, 250, 150, 30, "who checks?", LW, LW, G, 14)))
p.append(fade(t_others, pill(188, 250, 156, 30, "who tells the rest?", LW, LW, G, 14)))
figs["QuietPeer"] = p

# ---------- 4. A heartbeat only raises doubt ----------
t_keep, t_here, t_beat, t_quiet, t_guess, t_prove, t_susp, t_lb = (
    T(4, "keep sending", 1.2), T(4, "I am here", 3.4), T(4, "is a heartbeat", 4.4), T(4, "goes quiet", 6.0),
    T(4, "Part two showed", 7.6), T(4, "cannot prove death", 10.0), T(4, "only raise suspicion", 11.8),
    T(4, "The System Design", 13.4))
S1, S2, S3 = (62, 62), (298, 62), (180, 196)
p = []
for a, b in ((S1, S2), (S1, S3), (S2, S3)):
    p.append(link(a, b, MID, 2.5, 27, 27))
p.append(node(*S1, "S1", r=25, fs=17) + node(*S2, "S2", r=25, fs=17) + node(*S3, "S3", r=25, fs=17))


def beats(a, b, t, stop, fill):
    out, s, e = "", near(a, b, 29, 29)[0], near(a, b, 29, 29)[1]
    while t + 0.7 < stop:
        out += hop(t, s, e, fill, 0.7)
        t += 1.4
    return out


p.append(beats(S1, S2, t_keep, 99 if not CARDS else CARDS[3]["words"][-1][1], LW))
p.append(beats(S2, S1, t_keep + 0.7, 99 if not CARDS else CARDS[3]["words"][-1][1], LW))
for a, b, off in ((S3, S1, 0.0), (S3, S2, 0.35)):
    p.append(beats(a, b, t_keep + off, t_quiet + 0.2, LIME))
p.append(during(t_here, t_quiet, pill(130, 232, 100, 28, "I am here", LIME, LIME, G, 14)))
p.append(pop(t_beat, bold(180, 34, "heartbeat", 16, LIME)))
p.append(fade(t_quiet, node(*S3, "S3", "off", 25, 17)))
p.append(during(t_quiet + 0.2, t_susp - 0.2, bold(180, 246, "silence", 15, CORAL)))
p.append(during(t_guess, t_susp - 0.2, pop(t_guess, circle(214, 162, 15, CORAL) + bold(214, 168, "?", 18, INK))))
p.append(pop(t_prove, rect(20, 196, 88, 34, P, 8, MID) + bold(64, 218, "dead", 15, MUT)))
p.append(pop(t_prove + 0.4, cross(64, 213, 14)))
p.append(fade(t_susp, node(*S3, "S3", "warn", 25, 17)))
p.append(pop(t_susp, rect(122, 228, 116, 34, CORAL, 9) + bold(180, 250, "suspected", 16, INK)))
p.append(caption("Silence: suspect, not dead.", t_lb, y=286))
figs["Heartbeats"] = p

# ---------- 5. Everyone watching everyone ----------
t_every, t_ten, t_hundred, t_thousand, t_times = (
    T(5, "checks every other", 1.4), T(5, "Ten servers", 4.2), T(5, "A hundred send", 7.0), T(5, "A thousand send", 9.4),
    T(5, "Ten times", 11.4))
ring = [(120 + 96 * math.cos(2 * math.pi * i / 10 - math.pi / 2), 138 + 96 * math.sin(2 * math.pi * i / 10 - math.pi / 2)) for i in range(10)]
p = []
rng = random.Random(5)
pairs = [(i, j) for i in range(10) for j in range(i + 1, 10)]
assert len(pairs) * 2 == ALL[10]
for k, (i, j) in enumerate(sorted(pairs, key=lambda q: ((q[1] - q[0]) % 10, q[0]))):
    a, b = ring[i], ring[j]
    p.append(drawn(f"M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}", t_every + k * (t_ten - t_every) / 45, MID, 1.6))


def web(n, color, seed):
    r = random.Random(seed)
    out = ""
    for _ in range(n):
        a, b = (r.uniform(0, 2 * math.pi) for _ in range(2))
        out += (f'<path d="M{120 + 96 * math.cos(a):.0f} {138 + 96 * math.sin(a):.0f} L{120 + 96 * math.cos(b):.0f} {138 + 96 * math.sin(b):.0f}"'
                f' fill="none" stroke="{color}" stroke-width="1" opacity="0.55"/>')
    return out


p.append(fade(t_hundred, web(90, LW, 1)))
p.append(fade(t_thousand, web(220, CORAL, 2)))
for x, y in ring:
    p.append(circle(x, y, 9, LW))
for t, n, y, fill, stroke in ((t_ten, 10, 30, P, LIME), (t_hundred, 100, 104, P, LW), (t_thousand, 1000, 178, P, CORAL)):
    p.append(up(t, rect(238, y, 114, 62, fill, 10, stroke) + txt(295, y + 20, f"{comma(n)} servers", 12)
                + bold(295, y + 46, comma(ALL[n]), 18, CORAL if n == 1000 else LW)))
p.append(txt(295, 262, "heartbeats a round", 12))
p.append(caption("10× the servers, about 100× the messages.", t_times, CORAL, 290, 14))
figs["AllPairs"] = p

# ---------- 6. Gossip on 100 nodes ----------
t_like, t_block, t_three, t_round, t_six, t_nomore, t_bc = (
    T(6, "like a rumour", 0.8), T(6, "has a new block", 4.0), T(6, "tells three others", 5.0), T(6, "each round", 6.4),
    T(6, "typically all have", 8.4), T(6, "No node sends", 10.6), T(6, "The Blockchain short", 13.0))


def gxy(i):
    return 22 + (i % 10) * 22, 22 + (i // 10) * 22


p = [circle(*gxy(i), 8, P, MID, 1.6) for i in range(100)]
first = t_three + 0.2
last = max(t_six + 0.8, first + 4.0)
times = [first + k * (last - first) / (len(TRACE) - 1) for k in range(len(TRACE))]
for k, x in enumerate(TRACE[0][1]):
    a, b = gxy(0), gxy(x)
    p.append(g("out", times[1], drawn(f"M{a[0]} {a[1]} L{b[0]} {b[1]}", first - 0.1, LW, 2)))
p.append(pop(0.5, circle(*gxy(0), 9, LW) + bold(gxy(0)[0], gxy(0)[1] + 4, "B", 12, G)))
for k, (have, new) in enumerate(TRACE):
    dots = "".join(circle(*gxy(i), 8, LIME) for i in new)
    p.append(pop(times[k] + 0.25, dots) if len(new) < 20 else fade(times[k] + 0.25, dots))
p.append(rect(244, 20, 108, 130, P, 10, MID))
p.append(txt(298, 42, "round", 13))
p.append(txt(298, 110, "nodes with it", 12))
states = [(0, 1)] + [(k + 1, h) for k, (h, _) in enumerate(TRACE)]
starts = [0.5] + [t + 0.25 for t in times]
for j, (k, have) in enumerate(states):
    inner = bold(298, 80, k, 30, LW) + bold(298, 138, have, 22, LIME)
    if j + 1 < len(states):
        p.append(during(starts[j], starts[j + 1], inner))
    else:
        p.append(fade(starts[j], inner))
p.append(up(t_nomore, rect(244, 162, 108, 74, P, 10, LIME) + bold(298, 190, f"{FANOUT} sends", 16, LW)
            + txt(298, 210, "per node,", 12) + txt(298, 226, "per round", 12)))
p.append(txt(120, 256, "100 nodes, toy model", 12))
p.append(caption("Few each, everyone soon.", max(t_bc, last + 0.8), y=286))
figs["RumourGrid"] = p

# ---------- 7. Ten times the nodes, two more rounds ----------
t_thou, t_ten, t_hundredx, t_four, t_loses, t_real = (
    T(7, "thousand nodes take", 1.4), T(7, "ten thousand take", 3.6), T(7, "network grows", 5.8), T(7, "four rounds", 7.6),
    T(7, "loses no messages", 9.0), T(7, "Real networks", 10.6))
p = []
p.append(txt(12, 22, "rounds until every node has the block", 13, LW, "start", 600))
SEG = 23
for n, y, t in ((100, 38, 0.4), (1000, 88, t_thou), (10000, 138, t_ten)):
    r = ROUNDS[n]
    p.append(fade(t, txt(12, y + 14, comma(n), 14, LW, "start", 600) + txt(12, y + 31, "nodes", 12, MUT, "start")))
    for i in range(r):
        p.append(pop(t + 0.12 * i, rect(74 + i * SEG, y, SEG - 4, 34, LIME, 4)))
    p.append(pop(t + 0.12 * r + 0.2, bold(74 + r * SEG + 16, y + 24, r, 20, LW)))
extra = "".join(rect(74 + i * SEG - 1, 137, SEG - 2, 36, "none", 4, LW, 3) for i in range(ROUNDS[100], ROUNDS[10000]))
p.append(fade(t_four, extra + bold(74 + 8 * SEG, 192, f"+{ROUNDS[10000] - ROUNDS[100]} rounds", 14, LW)))
p.append(fade(t_hundredx, bold(46, 192, f"{10000 // 100}× nodes", 13, LW)))
# a lost copy, another one gets there
A, B, C = (60, 240), (180, 212), (300, 240)
p.append(fade(t_loses, node(*A, "N1", r=17, fs=13) + node(*B, "N2", r=17, fs=13) + node(*C, "N3", r=17, fs=13)
              + link(A, C, MID, 2, 20, 20, True) + link(A, B, MID, 2, 20, 20) + link(B, C, MID, 2, 20, 20)))
p.append(hop(t_real, (84, 240), (176, 240), LW, 0.6))
p.append(pop(t_real + 0.6, cross(182, 240, 7)))
p.append(hop(t_real + 0.9, (80, 234), (162, 215), LIME, 0.5))
p.append(hop(t_real + 1.5, (198, 214), (280, 236), LIME, 0.5))
p.append(pop(t_real + 2.0, circle(*C, 17, LIME) + tick(C[0], C[1], G)))
p.append(caption("One copy lost, another one arrives.", t_real + 2.4, y=284, fs=13))
figs["RoundGrowth"] = p

# ---------- 8. A silent peer loses its place ----------
t_gs, t_mesh, t_score, t_little, t_below, t_cut, t_six, t_eight, t_sd = (
    T(8, "with gossipsub", 2.4), T(8, "small mesh", 4.2), T(8, "scores each one", 5.6), T(8, "forwards too little", 8.8),
    T(8, "Below zero", 10.0), T(8, "peer is cut", 11.0), T(8, "falls under six", 14.0), T(8, "refills to eight", 15.0),
    T(8, "The System Design", 16.4))
C = (126, 134)


def around(a, r=96):
    return C[0] + r * math.cos(math.radians(a)), C[1] + r * math.sin(math.radians(a))


peers = [("N2", -90), ("N3", -30), ("N4", 30), ("N5", 90), ("N6", 150), ("N7", 210)]
newp = [("N8", -60), ("N9", 60), ("N10", 180)]
assert len(peers) == LEFT + 1 and len(newp) == ADDED and LEFT + ADDED == FULL
p = []
for n, a in peers:
    x, y = around(a)
    if n == "N3":
        p.append(g("out", t_cut, drawn("M%.1f %.1f L%.1f %.1f" % (near(C, (x, y), 25, 19)[0] + near(C, (x, y), 25, 19)[1]), t_mesh, LW, 3)))
        p.append(g("out", t_cut + 0.6, node(x, y, n, "ok", 17, 13)))
        p.append(fade(t_cut + 0.6, node(x, y, n, "off", 17, 13)))
        p.append(fade(t_little, circle(x, y, 17, "none", CORAL, 3)))
    else:
        p.append(drawn("M%.1f %.1f L%.1f %.1f" % (near(C, (x, y), 25, 19)[0] + near(C, (x, y), 25, 19)[1]), t_mesh, LW, 3))
        p.append(node(x, y, n, "ok", 17, 13))
        for k, t in enumerate((t_score + 0.2, t_little, t_little + 1.1)):
            s, e = near(C, (x, y), 30, 22)
            p.append(hop(t + 0.08 * k, e, s, LIME, 0.7, r=5))
s, e = near(C, around(-30), 30, 22)
p.append(hop(t_score + 0.2, e, s, LIME, 0.7, r=5))
p.append(pop(t_cut, cross(*((C[0] + around(-30)[0]) / 2, (C[1] + around(-30)[1]) / 2), 10)))
for k, (n, a) in enumerate(newp):
    x, y = around(a)
    t = t_eight + 0.25 * k
    p.append(drawn("M%.1f %.1f L%.1f %.1f" % (near(C, (x, y), 25, 19)[0] + near(C, (x, y), 25, 19)[1]), t, LIME, 3))
    p.append(pop(t + 0.2, node(x, y, n, "lit", 17, 13)))
p.append(node(C[0], C[1], "N1", "main", 23, 15))
p.append(rect(260, 14, 92, 134, P, 10, MID) + txt(306, 34, "N1 scores", 12) + txt(306, 50, "N3", 14, LW, weight=600))
p.append(during(t_score, t_little + 0.4, bold(306, 92, f"{SCORES[4]:+d}", 30, LIME)))
p.append(fade(t_little + 0.65, bold(306, 92, f"−{-SCORES[2]}", 30, CORAL)))
p.append(fade(t_below, line(270, 110, 342, 110, CORAL, 2, True) + txt(306, 128, "below 0:", 12, CORAL) + txt(306, 142, "cut", 12, CORAL)))
p.append(rect(260, 160, 92, 80, P, 10, LW) + txt(306, 182, "mesh size", 12))
p.append(during(t_mesh, t_cut + 0.4, bold(306, 220, len(peers), 30, LW)))
p.append(during(t_cut + 0.65, t_eight + 0.5, bold(306, 220, LEFT, 30, CORAL)))
p.append(fade(t_eight + 0.75, bold(306, 220, FULL, 30, LIME)))
p.append(fade(t_six, txt(306, 258, "floor 6", 12, LW) + txt(306, 273, "aim 8", 12, LW)))
p.append(caption("Toy scores. Each node judges its own peers.", t_sd, y=292, fs=13))
figs["MeshScore"] = p

# ---------- 9. Silence as a number ----------
t_fixed, t_phi, t_learns, t_long, t_one, t_two, t_three = (
    T(9, "fixed timer", 0.4), T(9, "phi accrual", 2.6), T(9, "learns how far", 5.4), T(9, "longer the silence", 8.6),
    T(9, "At level one", 10.4), T(9, "At level two", 13.2), T(9, "At level three", 15.0))
p = []
p.append(txt(18, 22, "N3's heartbeats", 13, LW, "start", 600))
p.append(line(18, 60, 342, 60, MID, 3))
for i in range(5):
    x = 30 + i * 42
    p.append(pop(0.4 + i * 0.3 if i < 2 else t_learns + (i - 2) * 0.4, dot(x, 60, LIME, 8)))
p.append(fade(t_learns + 1.4, path("M72 76 v8 h42 v-8", LW, 2) + txt(93, 100, "usual gap", 12, LW)))
p.append(grow(t_long, rect(212, 54, 128, 12, CORAL, 6), max(t_three - t_long, 1.0)))
p.append(fade(t_long, bold(276, 44, "silence", 14, CORAL)))
X = [30, 124, 218, 312]
p.append(fade(t_phi, txt(30, 130, "suspicion level: phi", 13, LW, "start", 600)))
p.append(fade(t_phi, rect(30, 140, 282, 26, P, 6, MID)))
for k, t, fill in ((1, t_one, LW), (2, t_two, "#ffb0a2"), (3, t_three, CORAL)):
    p.append(grow(t, rect(X[k - 1], 140, X[k] - X[k - 1], 26, fill, 3), 0.7))
for k, t, odds in ((1, t_one, "1 in 10"), (2, t_two, "1 in 100"), (3, t_three, "1 in 1000")):
    p.append(fade(t_phi + 0.2, line(X[k], 136, X[k], 172, LW, 2)))
    p.append(pop(t + 0.3, bold(X[k], 190, k, 17, LW)))
    p.append(up(t + 0.6, pill(X[k] - 40, 204, 80, 30, odds, P, LIME, LW, 13)))
p.append(fade(t_one + 0.6, txt(180, 256, "how often a healthy gap runs this long", 13)))
p.append(caption("A level, not a yes or no.", t_three + 1.6, y=286))
figs["SuspicionLevel"] = p

# ---------- 10. A shaky link ----------
t_same, t_toy, t_13, t_calm, t_shaky, t_under, t_learn = (
    T(10, "same silence", 0.4), T(10, "In our toy model", 3.0), T(10, "one point three", 4.2), T(10, "a calm link", 6.0),
    T(10, "On a shaky", 8.4), T(10, "under one", 9.8), T(10, "The detector learns", 11.0))


def CX(s):
    return 46 + (s - 1.0) * 296


def CY(v):
    return 222 - v * 46


def curve(name, t, color):
    pts = [(a, b) for a, b in CURVES[name] if b <= 4.0]
    d = "M" + " L".join(f"{CX(a):.1f} {CY(b):.1f}" for a, b in pts)
    return drawn(d, t, color, 3.5)


p = []
p.append(txt(14, 20, "suspicion level (phi), toy links", 13, LW, "start", 600))
for v in (1, 2, 3):
    p.append(line(46, CY(v), 342, CY(v), MID, 1.5, True) + txt(30, CY(v) + 4, v, 13))
p.append(line(46, 222, 342, 222, MID, 2.5) + line(46, 36, 46, 222, MID, 2.5))
for s in (1.0, 1.5, 2.0):
    p.append(txt(CX(s), 240, f"{s:.1f} s", 12))
p.append(txt(194, 258, "how long N3 has been silent", 12))
t_first = T(10, "on different links", 4.6)
p.append(curve("calm", t_first, LIME))
p.append(fade(t_first + 0.9, bold(CX(1.39) + 8, 48, "calm link", 14, LIME, "start")))
p.append(drawn(f"M{CX(float(AT_S)):.1f} 222 V40", t_13, LW, 2))
p.append(fade(t_13 + 0.4, txt(CX(float(AT_S)), 34, f"{AT_S} s", 13, LW, weight=600)))
p.append(pop(t_calm + 0.5, circle(CX(float(AT_S)), CY(AT13["calm"]), 8, LIME) + pill(CX(float(AT_S)) - 66, CY(AT13["calm"]) - 16, 52, 30, AT13["calm"], LIME, LIME, G, 15)))
p.append(curve("shaky", t_shaky, CORAL))
p.append(fade(t_shaky + 0.8, bold(342, CY(2.4) + 18, "shaky link", 14, CORAL, "end")))
p.append(pop(t_under, circle(CX(float(AT_S)), CY(AT13["shaky"]), 8, CORAL) + pill(CX(float(AT_S)) - 66, CY(AT13["shaky"]) - 16, 52, 30, AT13["shaky"], CORAL, CORAL, INK, 15)))
p.append(caption("Same silence, different meaning.", t_learn, y=286))
figs["ShakyLink"] = p

# ---------- 11. Ask a friend to knock ----------
t_ping, t_nothing, t_path, t_asks, t_for, t_reply, t_swim, t_toy, t_lone, t_help, t_under = (
    T(11, "pings node three", 0.6), T(11, "hears nothing", 2.0), T(11, "only the path", 3.4), T(11, "asks a few", 5.6),
    T(11, "to ping node three", 7.0), T(11, "One reply", 8.4), T(11, "This is how", 9.6), T(11, "In our toy model", 11.6),
    T(11, "a lone ping", 13.6), T(11, "With three helpers", 16.2), T(11, "under once", 17.4))
N1, N3 = (40, 122), (320, 122)
H = [(114, 40), (246, 40), (180, 204)]
assert len(H) == HELPERS
p = []
p.append(link(N1, N3, MID, 2, 26, 26, True))
for h in H:
    p.append(link(N1, h, MID, 2, 24, 21) + link(h, N3, MID, 2, 21, 24))
p.append(node(*N1, "N1", "main", 23, 16) + node(*N3, "N3", "ok", 23, 16))
for h, n in zip(H, ("N2", "N4", "N5")):
    p.append(node(*h, n, "ok", 19, 14))
p.append(hop(t_ping, (68, 122), (170, 122), LW, 0.8))
p.append(pop(t_ping + 0.8, cross(180, 122, 10)))
p.append(fade(t_nothing, txt(180, 108, "no reply", 13, CORAL, weight=600)))
p.append(during(t_path, t_asks, txt(180, 145, "only this path bad?", 13, LW, weight=600)))
for h in H:
    s, e = near(N1, h, 28, 24)
    a, b = near(h, N3, 24, 28)
    p.append(hop(t_asks, s, e, LW, 0.8))
    p.append(hop(t_for, a, b, LW, 0.8))
    p.append(hop(t_for + 0.9, b, a, LIME, 0.6))
    p.append(hop(t_for + 1.5, e, s, LIME, 0.6))
p.append(pop(t_reply + 0.6, circle(N3[0], N3[1], 23, LIME) + bold(N3[0], N3[1] + 6, "N3", 16, G)))
p.append(pop(t_reply + 0.8, bold(318, 166, "alive", 15, LIME)))
p.append(pop(t_swim, pill(10, 186, 90, 30, "SWIM", LW, LW, G, 15)))
p.append(fade(t_toy, txt(180, 242, f"healthy N3 wrongly failed, {LOSS} in 100 messages lost", 12, LW, weight=600)))
p.append(up(t_lone, rect(14, 252, 162, 38, CORAL, 9) + bold(95, 276, f"alone: {LONE:.0f} in 100", 14, INK)))
assert HELPED < 1
p.append(up(t_help, rect(184, 252, 162, 38, P, 9, MID)))
p.append(fade(t_under, rect(184, 252, 162, 38, LIME, 9) + bold(265, 276, "helpers: under 1", 14, G)))
p.append(during(t_help + 0.3, t_under, txt(265, 276, f"{HELPERS} helpers ...", 14, LW)))
figs["HelperKnock"] = p

# ---------- 12. Suspect first ----------
t_still, t_marks, t_spread, t_slow, t_hears, t_answers, t_cleared, t_noans, t_timer, t_dead = (
    T(12, "still does not call", 2.2), T(12, "marks it suspected", 4.2), T(12, "spreads the word", 5.6),
    T(12, "only slow", 7.4), T(12, "hears this", 8.6), T(12, "I am alive", 9.6), T(12, "mark is cleared", 11.0),
    T(12, "If no answer", 12.4), T(12, "timer runs out", 14.0), T(12, "declared dead", 15.6))
XS4 = [(34, "N1"), (90, "N2"), (146, "N4"), (202, "N5")]
p = []
p.append(node(318, 44, "N3", "ok", 23, 16))
for x, n in XS4:
    p.append(node(x, 44, n, "main" if n == "N1" else "ok", 20, 14))
p.append(txt(118, 14, "what they think of N3", 12, MUT))
for k, (x, n) in enumerate(XS4):
    t = t_marks if n == "N1" else t_spread + 0.3 * k
    q = rect(x - 16, 72, 32, 28, CORAL, 7) + bold(x, 92, "?", 17, INK)
    p.append(during(t, t_cleared + 0.1 * k, pop(t, q)))
    p.append(pop(t_cleared + 0.25 + 0.1 * k, rect(x - 16, 72, 32, 28, LIME, 7) + tick(x, 86, G)))
    if n != "N1":
        p.append(hop(t_spread + 0.3 * k - 0.6, (XS4[0][0], 44), (x, 44), CORAL, 0.6, r=6))
p.append(during(t_still, t_marks, txt(268, 92, "not dead yet", 13, LW, weight=600)))
p.append(pop(t_slow, rect(282, 74, 72, 26, P, 7, LW) + bold(318, 92, "slow", 13, LW)))
p.append(hop(t_hears - 0.6, (240, 44), (292, 44), CORAL, 0.6, r=6))
p.append(hop(t_answers + 0.2, (292, 60), (226, 82), LIME, 0.8))
p.append(up(t_answers, rect(8, 116, 344, 52, P, 10, LIME) + bold(180, 138, "N3 hears it: \"I am alive\"", 15, LIME)
            + txt(180, 158, "newer number, so the mark is cleared", 12, LW)))
p.append(up(t_noans, rect(8, 180, 344, 80, P, 10, CORAL) + bold(24, 202, "no answer from N3", 14, LW, "start")
            + rect(24, 214, 208, 14, MID, 7)))
p.append(grow(t_timer, rect(24, 214, 208, 14, CORAL, 7), max(t_dead - t_timer, 1.0)))
p.append(fade(t_timer, txt(24, 248, "a timer runs", 12, MUT, "start")))
p.append(pop(t_dead, rect(246, 208, 96, 34, CORAL, 9) + bold(294, 230, "dead", 16, INK)))
p.append(caption("Two ways out of suspicion.", t_dead + 0.8, y=286))
figs["SuspectFirst"] = p

# ---------- 13. News rides on the pings ----------
t_how, t_no, t_tuck, t_rumour, t_share, t_big = (
    T(13, "How does everyone", 0.3), T(13, "no extra broadcast", 1.8), T(13, "tucks the news", 3.2), T(13, "like a rumour", 6.6),
    T(13, "share of messages", 8.0), T(13, "however big", 9.4))
A, B, D, E = (48, 46), (196, 30), (60, 168), (212, 168)
F = (320, 100)
p = []
for a, b in ((A, B), (A, D), (B, E), (D, E), (A, E)):
    p.append(link(a, b, MID, 2, 22, 22))
p.append(node(*A, "N1", "main") + node(*B, "N2") + node(*D, "N4") + node(*E, "N5") + node(*F, "N3", "off"))
p.append(txt(320, 136, "suspect", 12, CORAL))


def knows(q, t):
    return pop(t, circle(q[0] + 17, q[1] - 16, 10, CORAL) + bold(q[0] + 17, q[1] - 11, "!", 13, INK))


def carry(t, a, b, dur=1.0):
    """A ping with the news stuck on it."""
    s, e = near(a, b, 25, 25)
    inner = dot(e[0], e[1], LW, 10) + rect(e[0] + 2, e[1] - 19, 24, 15, CORAL, 4) + bold(e[0] + 14, e[1] - 8, "N3", 12, INK)
    return g("out", t + dur + 0.1, move(t, t + 0.02, s[0] - e[0], s[1] - e[1], inner, dur))


p.append(knows(A, 0.4))
p.append(carry(t_tuck, A, B))
p.append(knows(B, t_tuck + 1.0))
p.append(carry(t_tuck + 1.6, A, D))
p.append(carry(t_tuck + 1.6, B, E))
p.append(knows(D, t_tuck + 2.6) + knows(E, t_tuck + 2.6))
p.append(during(t_no, t_rumour, txt(130, 104, "no extra broadcast", 13, LW, weight=600)))
p.append(fade(t_rumour, txt(130, 104, "rides on pings", 14, LIME, weight=600)))
p.append(up(t_share, rect(8, 200, 168, 62, P, 10, LIME) + txt(92, 220, "SWIM style, per node", 12)
            + bold(92, 248, f"{PER_PROBE} messages", 17, LIME)))
p.append(up(t_big, rect(184, 200, 168, 62, P, 10, CORAL) + txt(268, 220, "all to all, per node", 12)
            + bold(268, 248, f"{PER_ALL} messages", 17, CORAL)))
p.append(fade(t_big + 0.3, txt(180, 281, f"{comma(BIG)} nodes, a round, toy count", 12)))
figs["RidingNews"] = p

# ---------- 14. The domino ----------
t_five, t_stall, t_four, t_late, t_another, t_none, t_google, t_room, t_refuse = (
    T(14, "five RPC nodes", 0.4), T(14, "One stalls", 2.6), T(14, "other four now", 4.6), T(14, "answer late", 6.0),
    T(14, "lose another", 7.0), T(14, "Soon none", 8.4), T(14, "cascading failure", 10.4), T(14, "Keep spare room", 11.6),
    T(14, "refuse extra work", 13.0))
BASE, SC = 190, 1.05  # 100 percent is 105 px
BX = [20, 88, 156, 224, 292]
p = []
p.append(line(10, BASE - 100 * SC, 352, BASE - 100 * SC, CORAL, 2, True))
p.append(txt(12, BASE - 100 * SC - 6, "full", 12, CORAL, "start"))
p.append(line(10, BASE, 352, BASE, MID, 3))
for i, x in enumerate(BX):
    p.append(txt(x + 25, BASE + 16, f"RPC {i + 1}", 12))


def bar(x, pct, color, t_in, t_out=None):
    h = min(pct, 135) * SC
    body = rect(x, BASE - h, 50, h, color, 5) + bold(x + 25, BASE - h - 6, f"{pct}%", 13, color)
    return during(t_in, t_out, body) if t_out else fade(t_in, body)


def dead_mark(x, t):
    return pop(t, rect(x, BASE - 34, 50, 34, CORAL, 5) + bold(x + 25, BASE - 12, "dead", 13, INK))


s4, s3, s2, s1 = (pct for _, pct in STEPS)
t_two, t_one_, t_zero = t_none, t_none + 0.45, t_none + 0.9
die = [t_stall, t_another, t_two, t_one_, t_zero]
for i, x in enumerate(BX):
    phases = [(t_five, START, LIME), (t_four, s4, LW), (t_another + 0.3, s3, CORAL), (t_two + 0.2, s2, CORAL), (t_one_ + 0.2, s1, CORAL)]
    for k, (t0, pct, color) in enumerate(phases):
        if t0 >= die[i]:
            break
        t1 = min(phases[k + 1][0] if k + 1 < len(phases) else 999, die[i])
        p.append(bar(x, pct, color, t0 + (0.3 if k else 0), t1))  # the old bar leaves first
    p.append(dead_mark(x, die[i]))
p.append(fade(t_late, bold(246, 22, "replies come late", 13, CORAL)))
p.append(pop(t_google, rect(70, 40, 220, 34, P, 9, CORAL) + bold(180, 62, "cascading failure", 16, CORAL)))
p.append(up(t_room, rect(8, 216, 344, 34, P, 9, LIME) + bold(180, 238, f"at {SAFE_START}%: four survivors run at {SAFE_AFTER}%", 13, LIME)))
p.append(up(t_refuse, rect(8, 256, 344, 34, P, 9, LW) + bold(180, 278, "busy? refuse early, keep answering", 13, LW)))
figs["LoadDomino"] = p

# ---------- 15. Suspected is not stopped ----------
t_call, t_slow, t_cut, t_working, t_reach, t_two, t_sign, t_enough, t_later = (
    T(15, "call dead", 0.6), T(15, "only be slow", 1.8), T(15, "cut off", 2.8), T(15, "still be working", 4.4),
    T(15, "does not reach", 6.2), T(15, "two nodes must", 7.8), T(15, "like signing", 9.6), T(15, "suspicion is not", 10.6),
    T(15, "A later part", 12.4))
N1, N3, N4 = (180, 40), (52, 126), (308, 126)
p = []
p.append(link(N1, N3, MID, 2.5, 24, 26, True) + link(N1, N4, MID, 2.5, 24, 26))
p.append(node(*N1, "N1", "main", 21, 15) + node(*N3, "N3", "ok", 24, 16) + node(*N4, "N4", "off", 24, 16))
p.append(pop(t_call, rect(12, 62, 80, 30, CORAL, 8) + bold(52, 82, "\"dead\"", 14, INK)))
p.append(during(t_slow, t_cut, txt(52, 172, "slow?", 14, LW, weight=600)))
p.append(pop(t_cut, path("M108 72 l-6 12 l10 2 l-8 14", CORAL, 4)))
p.append(fade(t_cut, txt(52, 172, "cut off?", 14, LW, weight=600)))
p.append(rect(100, 222, 160, 44, P, 10, LW) + bold(180, 249, "the chain", 15, LW))
p.append(drawn("M76 147 L122 218", t_working - 0.3, LIME, 3))
p.append(hop(t_working, (76, 147), (118, 214), LIME, 0.9))
p.append(pop(t_working + 0.9, rect(20, 190, 70, 28, LIME, 7) + bold(55, 209, "signs", 13, G)))
p.append(hop(t_reach - 0.4, (164, 52), (112, 86), CORAL, 0.6))
p.append(pop(t_reach + 0.2, cross(108, 90, 9)))
p.append(fade(t_two, circle(N4[0], N4[1], 24, LIME) + bold(N4[0], N4[1] + 6, "N4", 16, G) + txt(308, 92, "takes over", 13, LW, weight=600)))
p.append(drawn("M284 147 L238 218", t_sign - 0.3, LIME, 3))
p.append(hop(t_sign, (284, 147), (242, 214), LIME, 0.9))
p.append(pop(t_sign + 0.9, rect(270, 190, 70, 28, LIME, 7) + bold(305, 209, "signs", 13, G)))
p.append(pop(t_enough, rect(116, 140, 128, 58, CORAL, 10) + bold(180, 165, "two signers,", 15, INK) + bold(180, 187, "one job", 15, INK)))
p.append(caption("A verdict does not switch a machine off.", t_later, y=290, fs=13))
figs["StillWorking"] = p

os.makedirs(OUT, exist_ok=True)
for name, parts in figs.items():
    body = "\n".join(parts)
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}")
