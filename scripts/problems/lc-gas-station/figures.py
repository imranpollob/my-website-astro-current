"""Generate the lc-gas-station short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-gas-station/figures.py src/components/shorts/figures/lc-gas-station
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
Card numbers in T() count the cover as 1 and the mid-deck quiz as a card.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (can_complete_circuit, can_complete_circuit_no_total_bug,  # noqa: E402
                      trace_brute, trace_drive, trace_jump, trace_pass)

OUT = sys.argv[1]
SLUG = "lc-gas-station"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
MINUS = "\u2212"

GAS = [5, 3, 1, 2, 7, 1]
COST = [3, 2, 5, 3, 2, 3]
GAS_SHORT = [5, 3, 1, 2, 5, 1]
NET = [g_ - c for g_, c in zip(GAS, COST)]
N = len(GAS)
ANS = can_complete_circuit(GAS, COST)
BRUTE = trace_brute(GAS, COST)
JUMP = trace_jump(GAS, COST)
PASS = trace_pass(GAS, COST)
LAP = trace_drive(GAS, COST, ANS)
LAP_SHORT = trace_drive(GAS_SHORT, COST, 4)
assert ANS == 4 and NET == [2, 1, -4, -1, 5, -2]
assert can_complete_circuit(GAS_SHORT, COST) == -1 and can_complete_circuit_no_total_bug(GAS_SHORT, COST) == 4
assert sum(len(l) for _, l in BRUTE) == 13 and sum(len(l) for _, l in JUMP) == 10
assert [t for _, t in LAP] == [5, 3, 5, 6, 2, 1] and [t for _, t in LAP_SHORT] == [3, 1, 3, 4, 0, -1]


def fmt(v, plus=False):
    if v < 0:
        return MINUS + str(-v)
    return ("+" if plus else "") + str(v)


# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0, default=1.0):
    """Start time of the nth occurrence of phrase in a card's text (cover is card 1).

    The narration reads the title first, so the search starts after the title's last word."""
    if not CARDS:
        return default
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    assert len(words) == len(c["words"]), (card, len(words), len(c["words"]))
    ph = [norm(w) for w in phrase.split()]
    body = next(i for i, w in enumerate(c["text"].split()) if w[-1] in ".?!") + 1
    hits = [i for i in range(body, len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase, hits)
    return c["words"][hits[nth]][0]


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, cls="", d=0.0, code=False):
    classes = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{classes}"' if classes else ""
    st = f' style="--d:{d:.2f}s"' if cls else ""
    w = ' font-weight="600"' if bold else ""
    return f'<text{a}{st} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def num(x, y, s, fs=16, fill=LW, anchor="middle", cls="", d=0.0):
    return txt(x, y, s, fs, fill, anchor, True, cls, d, code=True)


def caption(text, d, y=286, color=LIME, fs=15):
    return txt(180, y, text, fs, color, bold=True, cls="fade", d=d)


def g(cls, d, inner):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def out(inner, d):
    return g("out", d, inner)


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx, dy) in time order, each layer removes one offset."""
    res = inner
    for d, dx, dy in hops[::-1]:
        res = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{res}</g>'
    return res


def swap_text(x, y, values, times, fs=16, fills=None, fill=LW, anchor="middle", code=True):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        f = fills[k] if fills else fill
        el = txt(x, y, v, fs, f, anchor, True, "fade", t, code)
        if k + 1 < len(values):
            el = out(el, times[k + 1] - 0.05)
        parts.append(el)
    return "\n".join(parts)


def panel(x, y, w, h, fill=P, stroke=None, rx=10):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return (f'<path d="M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}" '
            f'stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round"/>')


# ---------- the loop of six stations ----------
CX, CY, R = 180, 142, 82


def polar(r, deg):
    return CX + r * math.cos(math.radians(deg)), CY + r * math.sin(math.radians(deg))


POS = [polar(R, -90 + 60 * i) for i in range(N)]
OUTER = [polar(R + 37, -90 + 60 * i) for i in range(N)]
MIDR = [polar(R * math.cos(math.radians(30)), -60 + 60 * i) for i in range(N)]     # middle of road i
COSTAT = [polar(R * math.cos(math.radians(30)) + 21, -60 + 60 * i) for i in range(N)]


def road(i, color=MUT, w=2.5):
    (x1, y1), (x2, y2) = POS[i], POS[(i + 1) % N]
    mx, my = MIDR[i]
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    cut = 20 / math.hypot(x2 - x1, y2 - y1)
    (x1, y1), (x2, y2) = (x1 + (x2 - x1) * cut, y1 + (y2 - y1) * cut), (x2 - (x2 - x1) * cut, y2 - (y2 - y1) * cut)
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"/>'
            f'<path d="M-5 -6 L4 0 L-5 6" transform="translate({mx:.1f} {my:.1f}) rotate({ang:.0f})" fill="none" '
            f'stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')


def node(i, fill=LW, ink=G):
    x, y = POS[i]
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="19" fill="{fill}"/>' + num(round(x, 1), round(y + 6, 1), str(i), 17, ink))


def gas_label(i, v, color=LIME, cls="", d=0.0):
    x, y = OUTER[i]
    return num(round(x, 1), round(y + 6, 1), "+" + str(v), 17, color, cls=cls, d=d)


def cost_label(i, v, color=CORAL, cls="", d=0.0):
    x, y = COSTAT[i]
    return num(round(x, 1), round(y + 5, 1), MINUS + str(v), 14, color, cls=cls, d=d)


def legend():
    return (txt(8, 18, "+ pump", 13, LIME, "start", True) + txt(8, 36, MINUS + " road", 13, CORAL, "start", True))


def loop(gas=GAS, cost=COST, d=0.2, labels=True):
    """The six stations. d=None draws it at once."""
    parts = []
    roads = "".join(road(i) for i in range(N))
    parts.append(g("fade", d, roads) if d is not None else roads)
    for i in range(N):
        el = node(i)
        if labels:
            el += gas_label(i, gas[i]) + cost_label(i, cost[i])
        parts.append(g("fade", d + 0.08 * i, el) if d is not None else el)
    return "\n".join(parts)


def ring_at(i, color=LIME):
    x, y = POS[i]
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="24" fill="none" stroke="{color}" stroke-width="4"/>'


def car(path, times, d=0.2, color=LIME):
    """A ring that visits the stations in path; times[k] is when it drives to path[k + 1]."""
    hops = []
    for (a, b), t in zip(zip(path, path[1:]), times):
        hops.append((t, round(POS[a][0] - POS[b][0], 1), round(POS[a][1] - POS[b][1], 1)))
    return g("fade", d, walk(ring_at(path[-1], color), hops))


def centre(label, values, times, fills=None, y=CY, fs=34):
    return (txt(CX, y - 14, label, 14, MUT, cls="fade", d=0.2) +
            swap_text(CX, y + 24, values, times, fs=fs, fills=fills))


figs = {}

# ---------- 1. Cover ----------
figs["Cover"] = "\n".join([
    legend(),
    loop(d=None),
    g("pop", 1.2, ring_at(ANS) + node(ANS, LIME)),
    g("fade", 1.5, txt(CX, CY - 6, "start at", 15, MUT) + num(CX, CY + 30, "4", 36, LIME)),
    caption("One start gets all the way round.", 1.9, color=LW, fs=14),
])

# ---------- 2. The loop ----------
c = 2
t_six, t_pump, t_road, t_empty, t_drive = T(c, "Six stations"), T(c, "Each pump"), T(c, "each road burns"), T(c, "Your tank"), T(c, "Pick a station")
base = [g("fade", t_six, "".join(road(i) for i in range(N)))]
base += [g("pop", t_six + 0.12 * i, node(i)) for i in range(N)]
base += [gas_label(i, GAS[i], cls="pop", d=t_pump + 0.1 * i) for i in range(N)]
base += [cost_label(i, COST[i], cls="pop", d=t_road + 0.1 * i) for i in range(N)]
hop = [t_drive + 0.6 + 0.42 * k for k in range(6)]
figs["TheLoop"] = "\n".join([
    g("fade", t_pump, txt(8, 18, "+ pump", 13, LIME, "start", True)),
    g("fade", t_road, txt(8, 36, MINUS + " road", 13, CORAL, "start", True)),
    *base,
    out(g("fade", t_empty, txt(CX, CY - 8, "tank", 14, MUT) + num(CX, CY + 26, "0", 34)), t_drive - 0.1),
    car([0, 1, 2, 3, 4, 5, 0], hop, d=t_drive),
    caption("One full lap, back to the start.", hop[-1] + 0.2, color=LW, fs=14),
])

# ---------- 3. A full lap from station four ----------
c = 3
times = [T(c, "so you arrive with five"), T(c, "leave three"), T(c, "then five"), T(c, "six"), T(c, "two", 1), T(c, "and one")]
t_add, t_home, t_ans = T(c, "The pump adds"), T(c, "you make it home"), T(c, "The answer is four")
vals = ["0", "7"] + [fmt(t) for _, t in LAP]
vt = [0.3, t_add] + times
figs["FullLap"] = "\n".join([
    legend(),
    loop(d=0.1),
    car([(ANS + k) % N for k in range(N + 1)], times, d=0.3),
    centre("tank", vals, vt, fills=[LW] * len(vals)),
    g("pop", t_home, txt(CX, CY + 46, "home!", 15, LIME, bold=True)),
    caption("Start 4 never drops below zero.", t_ans),
])

# ---------- 4. A start that runs dry ----------
c = 4
t_go, t_add, t_two = T(c, "start at station zero"), T(c, "You add five"), T(c, "arrive with two")
t_three, t_st2, t_dry, t_all = T(c, "leaves you with three"), T(c, "At station two"), T(c, "You run dry"), T(c, "If every start")
x, y = MIDR[2]
figs["RunsDry"] = "\n".join([
    legend(),
    loop(d=0.1),
    car([0, 1, 2], [t_two, t_three], d=t_go),
    centre("tank", ["0", "5", "2", "3", "4", MINUS + "1"], [0.3, t_add, t_two, t_three, t_st2 + 0.5, t_dry],
           fills=[LW, LW, LW, LW, LW, CORAL]),
    g("fade", t_dry, road(2, CORAL, 4)),
    g("pop", t_dry + 0.1, cross(x + 1, y - 1, 9, CORAL, 4.5)),
    caption("No start at all? Answer " + MINUS + "1.", t_all, color=LW, fs=14),
])

# ---------- 5. The rules ----------
c = 5
rows = [
    ("1 \u2264 stations \u2264 100,000", "every start, every road: too slow", CORAL, T(c, "up to a hundred thousand"), T(c, "billions of roads")),
    ("0 \u2264 gas, cost \u2264 10,000", "a station can gain or lose gas", LW, T(c, "Gas and cost"), T(c, "Gas and cost") + 0.8),
    ("answer: a station, or " + MINUS + "1", "if a start works, it is the only one", LIME, T(c, "The answer is"), T(c, "it is the only one")),
]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rows):
    y = 14 + k * 84
    rp.append(g("up", d1, panel(8, y, 344, 72) + num(24, y + 30, rule, 15, LW, "start")))
    rp.append(txt(24, y + 56, "\u2192 " + imp, 14, col, "start", True, "fade", d2))
figs["Rules"] = "\n".join(rp)

# ---------- 6. Think first: the difference ----------
c = 6
t_diff, t_take, t_zero, t_two_, t_six = T(c, "only feels the difference"), T(c, "Take the pump"), T(c, "Station zero gains"), T(c, "Station two loses"), T(c, "Six stations become")
COLX = [98 + 46 * i for i in range(N)]


def tcell(i, y, s, fill, ink, fs=17, h=34):
    return panel(COLX[i] - 20, y, 40, h, fill, rx=7) + num(COLX[i], y + h / 2 + 6, s, fs, ink)


parts = [txt(10, 34, "station", 14, MUT, "start", True, "fade", 0.2)]
parts += [txt(COLX[i], 34, str(i), 15, LW, bold=True, cls="fade", d=0.2 + 0.05 * i) for i in range(N)]
parts.append(txt(10, 82, "pump", 14, LIME, "start", True, "fade", t_take))
parts += [g("up", t_take + 0.08 * i, tcell(i, 58, "+" + str(GAS[i]), P, LIME)) for i in range(N)]
parts.append(txt(10, 130, "road", 14, CORAL, "start", True, "fade", t_take + 0.6))
parts += [g("up", t_take + 0.6 + 0.08 * i, tcell(i, 106, MINUS + str(COST[i]), P, CORAL)) for i in range(N)]
parts.append(g("draw", t_zero - 0.2, f'<path pathLength="1" d="M10 160 H350" stroke="{MUT}" stroke-width="2" fill="none"/>'))
parts.append(txt(10, 200, "change", 14, LW, "start", True, "fade", t_zero))
when = [t_zero, t_six, t_two_, t_six + 0.15, t_six + 0.3, t_six + 0.45]
parts += [g("pop", when[i], tcell(i, 176, fmt(NET[i], True), LIME if NET[i] > 0 else CORAL, G if NET[i] > 0 else INK, 17)) for i in range(N)]
parts.append(caption("Change = pump minus road.", t_six + 0.9, y=262))
figs["Difference"] = "\n".join(parts)

# ---------- 7. Think first: the whole loop ----------
c = 7
t_add = T(c, "Add the six")
when = [T(c, "two"), T(c, "one"), T(c, "minus four"), T(c, "minus one"), T(c, "five"), T(c, "minus two")]
t_spare, t_below = T(c, "One full loop"), T(c, "What would it mean")
running = [sum(NET[:i + 1]) for i in range(N)]
parts = [g("fade", 0.1, "".join(road(i) for i in range(N)))]
for i in range(N):
    x, y = OUTER[i]
    parts.append(g("fade", 0.15 + 0.06 * i, node(i)))
    parts.append(num(round(x, 1), round(y + 6, 1), fmt(NET[i], True), 17, LIME if NET[i] > 0 else CORAL, cls="fade", d=0.3 + 0.06 * i))
    parts.append(g("pop", when[i], ring_at(i, LIME if NET[i] > 0 else CORAL)))
parts.append(txt(CX, CY - 14, "total", 14, MUT, cls="fade", d=t_add))
parts.append(swap_text(CX, CY + 24, [fmt(v) for v in running], when, fs=34, fills=[LIME if v >= 0 else CORAL for v in running]))
parts.append(g("pop", t_spare, txt(CX, CY + 46, "to spare", 14, LIME, bold=True)))
parts.append(caption("And if the total were below zero?", t_below, color=LW, fs=14))
figs["LoopSum"] = "\n".join(parts)

# ---------- 9 and 10. The obvious way ----------
GX, GW, GP, GY, GH, GS = 66, 40, 47, 40, 30, 38


def gx(i):
    return GX + GP * i


def grid_head(d=0.2):
    return g("fade", d, txt(8, 26, "start", 14, MUT, "start", True) +
             "".join(txt(gx(i) + GW / 2, 26, str(i), 14, LW, bold=True) for i in range(N)))


def chip(row, i, t):
    y = GY + row * GS
    dry = t < 0
    return panel(gx(i), y, GW, GH, CORAL if dry else LW, rx=7) + num(gx(i) + GW / 2, y + 21, fmt(t), 16, INK if dry else G)


def row_label(row, s):
    return num(28, GY + row * GS + 21, str(s), 17, LW)


c = 9
t_start, t_zero = T(c, "Start at zero"), T(c, "Station zero dies")
t_one, t_one_dies = T(c, "So try station one"), T(c, "It dies at station two")
t_two_dies, t_three, t_four, t_home = T(c, "Two dies at once"), T(c, "so does three"), T(c, "Station four drives"), T(c, "gets home")
starts_t = [(t_start, t_zero), (t_one, t_one_dies), (t_two_dies, t_two_dies + 0.2), (t_three, t_three + 0.2), (t_four, t_home)]
parts = [grid_head()]
for r, ((s, legs), (a, b)) in enumerate(zip(BRUTE, starts_t)):
    parts.append(g("fade", a, row_label(r, s)))
    step = max(0.12, (b - a) / max(1, len(legs) - 1)) if len(legs) > 1 else 0
    for k, (i, t) in enumerate(legs):
        parts.append(g("pop", a + 0.1 + step * k, chip(r, i, t)))
    if legs[-1][1] >= 0:
        parts.append(g("pop", t_home, f'<rect x="{gx(0) - 4}" y="{GY + r * GS - 4}" width="{gx(5) + GW - gx(0) + 8}" height="{GH + 8}" rx="10" fill="none" stroke="{LIME}" stroke-width="3"/>'))
parts.append(txt(180, 250, "each chip: tank after that station\u2019s road", 13, MUT, cls="fade", d=t_start))
parts.append(txt(180, 267, "start 4 drives 4, 5, then 0 to 3", 13, LW, cls="fade", d=t_four))
parts.append(caption("Start 4 gets home.", t_home))
figs["EveryStart"] = "\n".join(parts)

c = 10
t_look, t_first, t_second, t_thirteen, t_big, t_bill = (T(c, "Look at stations"), T(c, "The first try"), T(c, "and the second try"),
                                                        T(c, "thirteen roads"), T(c, "With a hundred thousand"), T(c, "five billion"))
parts = [grid_head(0.1)]
for r, (s, legs) in enumerate(BRUTE):
    parts.append(g("fade", 0.15, row_label(r, s) + "".join(chip(r, i, t) for i, t in legs)))


def hollow(row, a, b, color):
    return f'<rect x="{gx(a) - 3}" y="{GY + row * GS - 3}" width="{gx(b) + GW - gx(a) + 6}" height="{GH + 6}" rx="9" fill="none" stroke="{color}" stroke-width="3"/>'


parts.append(g("fade", t_look, f'<rect x="{gx(1) - 4}" y="{GY - 6}" width="{GP + GW + 8}" height="{2 * GS + 4}" rx="10" fill="{LIME}" fill-opacity=".18"/>'))
parts.append(g("fade", t_first, hollow(0, 1, 2, LIME)))
parts.append(g("fade", t_second, hollow(1, 1, 2, CORAL)))
parts.append(g("pop", t_thirteen, num(180, 250, "6 stations: 13 roads", 15, LW)))
parts.append(g("pop", t_big, num(180, 280, "100,000: about 5,000,000,000", 15, CORAL)))
figs["Repeats"] = "\n".join(parts)


# ---------- 11. The key idea ----------
def netchip(i, y, fill=None, ink=None):
    f = fill or (LIME if NET[i] > 0 else CORAL)
    k = ink or (G if NET[i] > 0 else INK)
    return panel(nx(i) - 23, y, 46, 36, f, rx=8) + num(nx(i), y + 24, fmt(NET[i], True), 17, k)


def nx(i):
    return 40 + 56 * i


c = 11
t_name, t_drive, t_below, t_give, t_every, t_next, t_never = (T(c, "greedy pattern"), T(c, "Drive on"), T(c, "drops below zero"), T(c, "give up that start"),
                                                             T(c, "every station you passed"), T(c, "Try the station right after"), T(c, "Never go back"))
Y = 76
parts = [g("fade", t_name, txt(180, 24, "greedy pattern \u00b7 part 22", 14, MUT, bold=True))]
for i in range(N):
    parts.append(g("up", 0.2 + 0.06 * i, netchip(i, Y) + txt(nx(i), Y - 10, str(i), 14, LW, bold=True)))
tanks = [t for _, t in BRUTE[0][1]]
parts.append(txt(10, 140, "tank", 14, MUT, "start", True, "fade", t_drive))
for k, t in enumerate(tanks):
    d = t_drive + (t_below - t_drive) * k / 2
    parts.append(g("pop", d, num(nx(k), 162, fmt(t), 19, CORAL if t < 0 else LW)))
parts.append(g("fade", t_give, "".join(netchip(0, Y, MID, MUT) for _ in [0]) + cross(nx(0), Y + 18, 10)))
parts.append(g("fade", t_every, "".join(netchip(i, Y, MID, MUT) + cross(nx(i), Y + 18, 10) for i in (1, 2))))
arc = f"M{nx(0)} 178 Q{(nx(0) + nx(3)) / 2} 226 {nx(3) - 4} 180 m-12 4 l12 -5 l1 13"
parts.append(g("draw", t_next, f'<path pathLength="1" d="{arc}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'))
parts.append(g("pop", t_next + 0.5, f'<rect x="{nx(3) - 28}" y="{Y - 5}" width="56" height="46" rx="11" fill="none" stroke="{LIME}" stroke-width="3.5"/>' +
               txt(nx(3), Y + 66, "next start", 13, LIME, bold=True)))
parts.append(g("up", t_never, panel(8, 228, 344, 40) + txt(180, 253, "run dry: the next start is after the failure", 14, LW, bold=True)))
figs["SkipStretch"] = "\n".join(parts)

# ---------- 12. Why: a later start has less gas ----------
c = 12
t_why, t_from, t_two_, t_at1, t_less, t_every = (T(c, "Why drop them all"), T(c, "From zero you reached"), T(c, "with two"),
                                                 T(c, "Starting at one"), T(c, "Same roads"), T(c, "You reached every passed"))
ZY, U = 176, 30


def px(k):
    return 46 + 90 * k


def py(v):
    return ZY - U * v


A = [(0, 0), (1, 2), (2, 3), (3, -1)]
B = [(1, 0), (2, 1), (3, -3)]
assert [v for _, v in A[1:]] == [t for _, t in trace_drive(GAS, COST, 0)]
assert [v for _, v in B[1:]] == [t for _, t in trace_drive(GAS, COST, 1)]


def line(pts, color, d):
    path = "M" + " L".join(f"{px(k)} {py(v)}" for k, v in pts)
    el = g("draw", d, f'<path pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>')
    dots = "".join(g("pop", d + 0.25 * n, f'<circle cx="{px(k)}" cy="{py(v)}" r="6" fill="{color}"/>') for n, (k, v) in enumerate(pts))
    return el + dots


parts = [g("fade", 0.2, f'<line x1="20" y1="{ZY}" x2="346" y2="{ZY}" stroke="{MUT}" stroke-width="2" stroke-dasharray="5 4"/>' +
           txt(8, ZY + 5, "0", 14, MUT, "start", True) +
           "".join(txt(px(k), 44, f"station {k}" if k == 0 else str(k), 14, LW, bold=True) +
                   f'<line x1="{px(k)}" y1="52" x2="{px(k)}" y2="272" stroke="{MID}" stroke-width="1.5"/>' for k in range(4)))]
parts.append(g("fade", t_from, txt(10, 20, "\u25cf start at 0", 14, LIME, "start", True)))
parts.append(g("fade", t_at1, txt(150, 20, "\u25cf start at 1", 14, LW, "start", True)))
parts.append(line(A, LIME, t_from))
parts.append(g("pop", t_two_, num(px(1) - 14, py(2) - 8, "2", 17, LIME)))
parts.append(line(B, LW, t_at1))
parts.append(g("pop", t_at1 + 0.3, num(px(1) + 14, py(0) + 21, "0", 17, LW)))
for k, a, b, side in ((1, 2, 0, -1), (2, 3, 1, -1), (3, -1, -3, 1)):
    parts.append(g("pop", t_less + 0.3 * (k - 1), f'<line x1="{px(k)}" y1="{py(a) + 8}" x2="{px(k)}" y2="{py(b) - 8}" stroke="{CORAL}" stroke-width="3"/>' +
                   num(px(k) + 8 * side, (py(a) + py(b)) / 2 + 5, MINUS + "2", 15, CORAL, "start" if side > 0 else "end")))
parts.append(caption("Always 2 lower, so it fails too.", t_every, y=292, color=LW, fs=14))
figs["LessGas"] = "\n".join(parts)

# ---------- 13. Jump past each failure ----------
c = 13
t_so, t_zero, t_two_, t_j3, t_three, t_j4, t_four, t_ten, t_two_laps = (
    T(c, "So jump"), T(c, "Zero runs dry"), T(c, "at station two"), T(c, "so jump to three"), T(c, "Three runs dry"),
    T(c, "so jump to four"), T(c, "Four drives"), T(c, "ten roads"), T(c, "never more than two laps"))
path = [0, 1, 2, 3, 4, 5, 0, 1, 2, 3, 4]
lap_end = max(t_ten - 0.2, t_four + 1.8)
lap_t = [t_four + (lap_end - t_four) * k / 5 for k in range(6)]
hop_t = [t_zero + 0.1, t_two_, t_j3, t_j4] + lap_t
x2, y2 = MIDR[2]
x3, y3 = MIDR[3]
figs["Jumps"] = "\n".join([
    loop(d=0.1),
    legend(),
    car(path, hop_t, d=t_so),
    g("pop", t_two_ + 0.5, road(2, CORAL, 4) + cross(x2 + 1, y2 - 1, 9, CORAL, 4.5)),
    g("pop", t_three + 0.3, road(3, CORAL, 4) + cross(x3 - 1, y3 - 1, 9, CORAL, 4.5)),
    g("fade", t_j3, node(0, MID, MUT) + node(1, MID, MUT) + node(2, MID, MUT)),
    g("fade", t_j4, node(3, MID, MUT)),
    txt(CX, CY - 14, "roads driven", 14, MUT, cls="fade", d=0.2),
    swap_text(CX, CY + 24, ["0", "3", "4", "10"], [0.3, t_two_ + 0.5, t_three + 0.3, lap_end], fs=34, fills=[LW, LW, LW, LIME]),
    g("pop", t_ten, num(352, 20, "was 13", 14, CORAL, "end")),
    caption("At most two laps of driving.", t_two_laps, color=LW, fs=14),
])

# ---------- 14. Why the last lap is safe ----------
c = 14
t_must, t_split, t_each, t_together, t_from4, t_total, t_early, t_never, t_so = (
    T(c, "Must you drive"), T(c, "Split the loop"), T(c, "Each stretch"), T(c, "Together they make"), T(c, "From four onward"),
    T(c, "so the total is one"), T(c, "In the early stations"), T(c, "never drops below"), T(c, "So if the total"))
Y = 26
parts = []
for i in range(N):
    parts.append(g("fade", 0.15 + 0.06 * i, netchip(i, Y) + txt(nx(i), 18, str(i), 14, LW, bold=True)))
parts.append(g("draw", t_split, f'<path pathLength="1" d="M{(nx(3) + nx(4)) / 2} 6 V74" stroke="{LW}" stroke-width="3" fill="none"/>'))


def under(a, b, y, color):
    return f'<path d="M{nx(a) - 22} {y - 6} v6 H{nx(b) + 22} v-6" fill="none" stroke="{color}" stroke-width="2.5"/>'


parts.append(g("fade", t_each, under(0, 2, 74, CORAL) + num(nx(1), 94, MINUS + "1", 17, CORAL)))
parts.append(g("fade", t_each + 0.4, under(3, 3, 74, CORAL) + num(nx(3), 94, MINUS + "1", 17, CORAL)))
parts.append(g("fade", t_from4, under(4, 5, 74, LIME) + num((nx(4) + nx(5)) / 2, 94, "+3", 17, LIME)))
parts.append(g("pop", t_together, num(nx(1.5), 122, "early: " + MINUS + "2", 16, CORAL)))
parts.append(g("pop", t_total, num(272, 122, "3 " + MINUS + " 2 = 1", 16, LIME)))
# the lap from station four, as bars drawn to scale
BY, BU = 242, 15
for k, (i, t) in enumerate(LAP):
    d = t_must + 0.3 + 0.12 * k
    parts.append(g("up", d, panel(nx(k) - 20, BY - BU * t, 40, BU * t, LIME, rx=4) + num(nx(k), BY - BU * t - 5, str(t), 15, LW) +
                   txt(nx(k), BY + 16, str(i), 14, LW, bold=True)))
parts.append(f'<line x1="14" y1="{BY}" x2="346" y2="{BY}" stroke="{MUT}" stroke-width="2"/>')
parts.append(g("fade", t_early, "".join(panel(nx(k) - 20, BY - BU * t, 40, BU * t, LW, rx=4) for k, (i, t) in enumerate(LAP) if i < ANS)))
parts.append(g("draw", t_never, f'<path pathLength="1" d="M14 {BY - BU} H346" stroke="{CORAL}" stroke-width="3" fill="none"/>'))
parts.append(g("fade", t_never + 0.4, txt(nx(5) + 8, BY - BU - 30, "total 1", 14, CORAL, bold=True)))
parts.append(txt(180, 274, "a lap from station 4: tank after each road", 13, MUT, cls="fade", d=t_must + 0.3))
parts.append(caption("Total not negative: the lap is safe.", t_so, y=293, color=LW, fs=14))
figs["WrapSafe"] = "\n".join(parts)


# ---------- 15 and 16. The single pass ----------
def walk_figure(steps, cues, t_status0, status0):
    """steps: station indexes to animate. cues[k]: when, reset_at, total_at, status."""
    first = steps[0]
    Y = 34
    parts = []
    for i in range(N):
        parts.append(g("up", 0.15 + 0.05 * i, netchip(i, Y) + txt(nx(i), 24, str(i), 14, LW, bold=True)))
    if first > 0:
        parts.append(g("fade", 0.2, "".join(netchip(i, Y, MID, MUT) + cross(nx(i), Y + 18, 10) for i in range(3))))
    # pointer under the chips
    last = steps[-1]
    start_i = first - 1 if first > 0 else first
    hops, prev = [], start_i
    for k, i in enumerate(steps):
        if i != prev:
            hops.append((cues[k]["when"], -(nx(i) - nx(prev)), 0))
        prev = i
    ptr = f'<path d="M{nx(last)} 76 l-8 12 h16 z" fill="{LW}"/>' + txt(nx(last), 103, "here", 13, LW, bold=True)
    parts.append(g("fade", cues[0]["when"] - 0.2 if first == 0 else 0.3, walk(ptr, hops)))
    # panels
    for x, label in ((8, "tank"), (126, "total"), (244, "start")):
        parts.append(panel(x, 116, 108, 82) + txt(x + 54, 138, label, 14, MUT))
    p0 = PASS[first - 1] if first > 0 else None
    tv, tt_, tf = [fmt(0 if first > 0 else 0)], [0.25], [LW]
    ov, ot, of = [fmt(p0[3]) if p0 else "0"], [0.25], [CORAL if p0 and p0[3] < 0 else LW]
    sv, st, sf = [str(p0[4]) if p0 else "0"], [0.25], [LW]
    mv, mt, mf = [status0], [t_status0], [MUT]
    marks = []
    for k, i in enumerate(steps):
        _, diff, tank, total, start, reset = PASS[i]
        cu = cues[k]
        tv.append(fmt(tank)); tt_.append(cu["when"] + 0.25); tf.append(CORAL if tank < 0 else LIME)
        ov.append(fmt(total)); ot.append(cu.get("total_at", cu["when"] + 0.25)); of.append(CORAL if total < 0 else LIME)
        mv.append(cu["status"]); mt.append(cu["when"] + 0.25); mf.append(CORAL if reset else LW)
        if reset:
            tv.append("0"); tt_.append(cu["reset_at"] + 0.5); tf.append(LW)
            sv.append(str(start)); st.append(cu["reset_at"]); sf.append(LIME)
            lo = PASS[i - 1][4] if i > 0 else 0
            marks.append(g("fade", cu["reset_at"], "".join(netchip(j, Y, MID, MUT) + cross(nx(j), Y + 18, 10) for j in range(lo, start))))
    parts += marks
    parts.append(swap_text(62, 180, tv, tt_, fs=32, fills=tf))
    parts.append(swap_text(180, 180, ov, ot, fs=32, fills=of))
    parts.append(swap_text(298, 180, sv, st, fs=32, fills=sf))
    parts.append(panel(8, 212, 344, 40))
    parts.append(swap_text(180, 237, mv, mt, fs=15, fills=mf, code=False))
    return "\n".join(parts)


c = 15
A0 = dict(when=T(c, "Station zero gains"), status="tank 0 + 2 = 2")
A1 = dict(when=T(c, "Station one gains"), status="tank 2 + 1 = 3")
A2 = dict(when=T(c, "Station two loses"), reset_at=T(c, "So the start becomes"), status="3 " + MINUS + " 4 = " + MINUS + "1: below zero")
t_keep = T(c, "The total keeps")
figs["WalkFirst"] = "\n".join([
    walk_figure([0, 1, 2], [A0, A1, A2], T(c, "Keep three"), "tank, total, start"),
    caption("Start moves to 3. Total keeps \u22121.", t_keep, y=282, color=LW, fs=14),
])

c = 16
B3 = dict(when=T(c, "Station three loses"), reset_at=T(c, "so the start becomes"), total_at=T(c, "the total is minus two"),
          status="tank " + MINUS + "1: below zero again")
B4 = dict(when=T(c, "Station four gains"), total_at=T(c, "The total climbs"), status="tank 0 + 5 = 5")
B5 = dict(when=T(c, "Station five loses"), total_at=T(c, "The total ends"), status="tank 5 " + MINUS + " 2 = 3")
t_ans = T(c, "so the answer is four")
figs["WalkSecond"] = "\n".join([
    walk_figure([3, 4, 5], [B3, B4, B5], 0.3, "stations 0 to 2 are ruled out"),
    g("pop", t_ans, f'<rect x="244" y="116" width="108" height="82" rx="10" fill="none" stroke="{LIME}" stroke-width="4"/>'),
    caption("Total 1 \u2265 0: answer 4.", t_ans, y=282),
])

# ---------- 17. The code ----------
c = 17


def source_lines(fn_name):
    src = open(os.path.join(HERE, "solution.py")).read().split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {fn_name}("))
    res = [src[start]]
    for l in src[start + 1:]:
        if l.strip() == "" or not l.startswith(" "):
            break
        res.append(l)
    return res


def colorize(line):
    ind = (len(line) - len(line.lstrip(" "))) // 4
    spans = []
    for tok in re.split(r"(\b(?:def|for|in|if|else|return)\b)", line.strip()):
        if tok:
            spans.append((tok, LIME if tok in ("def", "for", "in", "if", "else", "return") else LW))
    return ind, spans


SRC = source_lines("can_complete_circuit")
assert len(SRC) == 12, SRC
cues = [((1, 3), T(c, "Set the total")), ((4, 5), T(c, "At each station")), ((6, 7), T(c, "Add it to both")),
        ((8, 10), T(c, "If the tank drops")), ((11, 11), T(c, "At the end"))]
Y0, LH = 8, 21
H = len(SRC) * LH + 32
parts = [panel(8, Y0, 344, H, P, MID, 12),
         f'<circle cx="26" cy="{Y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{Y0 + 15}" r="4" fill="{MUT}"/><circle cx="54" cy="{Y0 + 15}" r="4" fill="{LIME}"/>']
for k, ((a, b), t) in enumerate(cues):
    y = Y0 + 42 + a * LH - 15
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(b - a + 1) * LH}" rx="4" fill="{MID}"/>'
    if k < len(cues) - 1:
        rect = out(rect, cues[k + 1][1] - 0.05)
    parts.append(rect)
for i, line_ in enumerate(SRC):
    ind, spans = colorize(line_)
    body = "".join(f'<tspan fill="{col}">{esc(s)}</tspan>' for s, col in spans)
    parts.append(f'<text class="fade code" style="--d:{0.2 + 0.05 * i:.2f}s" x="{20 + 17 * ind}" y="{Y0 + 42 + i * LH}" font-size="14" fill="{LW}">{body}</text>')
figs["Code"] = "\n".join(parts)

# ---------- 18. The cost ----------
c = 18
t_every, t_bill, t_jump, t_pass, t_three = (T(c, "Trying every start"), T(c, "five billion"), T(c, "Jumping past"),
                                            T(c, "The single pass"), T(c, "only three numbers"))
parts = [txt(12, 18, "our 6 stations, roads driven", 14, MUT, "start", True, "fade", 0.2)]
for k, (name, v, col, d) in enumerate((("every start", 13, CORAL, t_every), ("jump past", 10, LW, t_jump), ("one pass", 6, LIME, t_pass))):
    y = 28 + 24 * k
    parts.append(txt(12, y + 13, name, 13, LW, "start", True, "fade", d))
    parts.append(f'<rect class="grow" style="--d:{d + 0.1:.2f}s" x="102" y="{y}" width="{v * 17}" height="17" rx="3" fill="{col}"/>')
    parts.append(num(108 + v * 17, y + 14, str(v), 14, col, "start", cls="fade", d=d + 0.6))
parts.append(txt(12, 122, "100,000 stations", 14, MUT, "start", True, "fade", t_bill - 0.3))
SC = 32  # pixels for each factor of ten
for e in (3, 5, 7, 9):
    x = 16 + SC * e
    parts.append(g("fade", 0.4, f'<line x1="{x}" y1="132" x2="{x}" y2="262" stroke="{MID}" stroke-width="1.5"/>' +
                   txt(x, 276, "10" + str(e).translate(str.maketrans("3579", "\u00b3\u2075\u2077\u2079")), 13, MUT)))
for k, (name, v, shown, col, d) in enumerate((("every start", 5_000_050_000, "about 5 billion", CORAL, t_bill),
                                              ("jump past failures", 200_000, "at most 200,000", LW, t_jump),
                                              ("one pass", 100_000, "100,000", LIME, t_pass))):
    y = 134 + 43 * k
    parts.append(txt(16, y + 14, name, 13, LW, "start", True, "fade", d))
    parts.append(num(346, y + 14, shown, 14, col, "end", cls="fade", d=d + 0.5))
    parts.append(f'<rect class="grow" style="--d:{d + 0.1:.2f}s" x="16" y="{y + 19}" width="{math.log10(v) * SC:.0f}" height="16" rx="3" fill="{col}"/>')
parts.append(txt(180, 294, "bottom scale: each mark is 100 times more", 13, MUT, cls="fade", d=t_three))
figs["Cost"] = "\n".join(parts)

# ---------- 19. Watch out ----------
c = 19
t_make, t_sum, t_no, t_drive = T(c, "Make the pump"), T(c, "The loop now"), T(c, "Without the total check"), T(c, "Drive it")
lap_w = [T(c, "Three"), T(c, "one", 1), T(c, "three", 1), T(c, "four", 2), T(c, "zero"), T(c, "on the last road")]
t_ans = T(c, "The answer is minus one")
path = [(4 + k) % N for k in range(6)]
xc, yc = MIDR[3]
x4, y4 = OUTER[4]
figs["WatchOut"] = "\n".join([
    legend(),
    loop(d=0.1),
    out(g("fade", 0.2, f'<rect x="{x4 - 16:.1f}" y="{y4 - 12:.1f}" width="32" height="24" rx="6" fill="{G}"/>' + gas_label(4, 7)), t_make),
    g("pop", t_make, f'<rect x="{x4 - 16:.1f}" y="{y4 - 12:.1f}" width="32" height="24" rx="6" fill="{CORAL}"/>' + gas_label(4, 5, INK)),
    g("pop", t_sum, num(352, 20, "total " + MINUS + "1", 16, CORAL, "end")),
    g("pop", t_no, num(352, 44, "code says 4", 14, CORAL, "end")),
    car(path, lap_w[:5], d=t_drive),
    txt(CX, CY - 14, "tank", 14, MUT, cls="fade", d=t_drive),
    swap_text(CX, CY + 24, [fmt(t) for _, t in LAP_SHORT], lap_w, fs=34, fills=[LW] * 5 + [CORAL]),
    g("pop", lap_w[5] + 0.1, road(3, CORAL, 4) + cross(xc - 1, yc - 1, 9, CORAL, 4.5)),
    caption("Check the total: answer " + MINUS + "1.", t_ans),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if CARDS else "(default timings)")
