"""Generate the lc-network-delay-time short's figures (inner SVG only, no braces).

    python3 -I scripts/problems/lc-network-delay-time/figures.py src/components/shorts/figures/lc-network-delay-time

The traces come from the tested module solution.py. The walk timings come from the narration's
word timings (public/shorts/lc-network-delay-time/audio/manifest.json) when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (K, N, TIMES, TIMES_FLIPPED, heap_trace, network_delay, network_delay_rounds,  # noqa: E402
                      rounds_trace)

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "lc-network-delay-time", "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(card, phrase, default=1.0, occ=1, end=False):
    """Start time (or end time) of a phrase in a card's narration. Card 1 is the cover."""
    if not MAN:
        return default
    c = MAN["cards"][card - 1]
    toks = [_norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    p = [_norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (card, phrase, c["text"])
    i = hits[occ - 1]
    return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=15, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def caption(text, d, y=288, color=LIME):
    return bold(180, y, text, 15, color, cls="fade", d=d)


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def box(x, y, w, h, fill=P, rx=10, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def staged(states, times):
    """states[k] shows from times[k] (None: from the start); each is gone before the next fades in."""
    out = []
    for k, (s, t) in enumerate(zip(states, times)):
        el = g("fade", t, s) if t is not None else s
        if k < len(states) - 1:
            el = g("out", times[k + 1] - 0.32, el)
        out.append(el)
    return "\n".join(out)


def during(t0, t1, body):
    """Shows from t0 until t1."""
    return g("out", t1, g("fade", t0, body))


def code_window(lines, y0=6, fs=13, lh=19, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent level, text)."""
    h = 44 + (len(lines) - 1) * lh + 14
    assert y0 + h <= 280, ("code window too tall", y0 + h)
    hl_d = hl_d if hl_d is not None else d0 + 0.1 * len(lines) + 0.3
    out = [box(8, y0, 344, h, P, 12, MID),
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    kw = {"def", "for", "in", "if", "while", "return", "not", "continue"}
    for i, (level, s) in enumerate(lines):
        y = y0 + 44 + i * lh
        x = 22 + 16 * level
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl_d:.2f}s" x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        assert x + 7.85 * len(s) <= 346, ("code line too wide", s)
        spans, merged = [(p, LIME if p in kw else LW) for p in re.split(r"(\s+)", s)], []
        for p, c in spans:
            if merged and (merged[-1][1] == c or not p.strip()):      # a space takes the colour before it
                merged[-1] = (merged[-1][0] + p, merged[-1][1])
            else:
                merged.append((p, c))
        body = "".join(f'<tspan fill="{c}">{esc(p)}</tspan>' for p, c in merged)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{x:g}" y="{y}" font-size="{fs}" fill="{LW}" xml:space="preserve">{body}</text>')
    return "\n".join(out)


# ---------- the network ----------
R = 17
POS = {1: (34, 96), 2: (148, 40), 3: (148, 152), 4: (250, 96), 5: (328, 96)}
BADGE = {1: (34, 130), 2: (178, 30), 3: (178, 164), 4: (250, 62), 5: (328, 62)}
LINKS = [(u, v, w) for u, v, w in TIMES]
NODES = list(range(1, N + 1))


def node(n, state="on", pos=POS):
    x, y = pos[n]
    fill, ink, stroke = {"on": (LW, G, LW), "lock": (LIME, G, LIME), "bad": (CORAL, INK, CORAL),
                         "off": (P, LW, MID)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 5.5:g}" text-anchor="middle" font-size="16" font-weight="600" fill="{ink}">{n}</text>')


def ring(n, color=LIME, pad=5, pos=POS):
    x, y = pos[n]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{R + pad}" fill="none" stroke="{color}" stroke-width="2.5"/>'


def arrow(u, v, pos=POS, color=LW, width=2.2, cls="", d=None):
    (x1, y1), (x2, y2) = pos[u], pos[v]
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    sx, sy = x1 + ux * (R + 2), y1 + uy * (R + 2)
    ex, ey = x2 - ux * (R + 3), y2 - uy * (R + 3)
    hx, hy = ex - ux * 9, ey - uy * 9
    px, py = -uy * 5, ux * 5
    head = f'M{ex:.1f} {ey:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z'
    line = f'M{sx:.1f} {sy:.1f} L{hx:.1f} {hy:.1f}'
    if cls == "draw":
        return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{line}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
                f'<path class="fade" style="--d:{d + 0.45:.2f}s" d="{head}" fill="{color}"/>')
    return (f'<path d="{line}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<path d="{head}" fill="{color}"/>')


def mid_of(u, v, pos=POS):
    return (pos[u][0] + pos[v][0]) / 2, (pos[u][1] + pos[v][1]) / 2


def weight(u, v, w, pos=POS, color=MUT, ink=LW):
    """The delay, in a small square box on the link."""
    x, y = mid_of(u, v, pos)
    return (box(x - 9, y - 10, 18, 20, G, 4, color, 1.5)
            + f'<text x="{x:g}" y="{y + 4.5:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{w}</text>')


def graph(links=LINKS, pos=POS, state="on", nodes=NODES, weights=True):
    s = [arrow(u, v, pos) for u, v, _ in links]
    if weights:
        s += [weight(u, v, w, pos) for u, v, w in links]
    s += [node(n, state, pos) for n in nodes]
    return "\n".join(s)


def lit_link(u, v, w, color=LIME, pos=POS):
    return arrow(u, v, pos, color, 3.6) + weight(u, v, w, pos, color, color)


def badge(n, value, state="wait", at_=BADGE):
    """The arrival time, in a circle beside a node."""
    x, y = at_[n]
    fill, ink, stroke = {"wait": (G, LW, LW), "lock": (LIME, G, LIME), "none": (G, MUT, MID),
                         "bad": (CORAL, INK, CORAL)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="12" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 4.5:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{value}</text>')


def W_(u, v):
    return next(w for a, b, w in TIMES if (a, b) == (u, v))


def link_chip(x, y, u, v, w, state="on", width=108):
    fill, ink, stroke = {"on": (P, LW, MID), "hit": (LIME, G, LIME), "look": (MID, LW, LW)}[state]
    return (box(x, y, width, 28, fill, 7, stroke, 1.5)
            + f'<text x="{x + width / 2:g}" y="{y + 19:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{u}→{v} : {w}</text>')


def link_xy(i, y0=202):
    return 8 + (i % 3) * 118, y0 + (i // 3) * 34


# ---------- checks: the facts the cards show ----------
assert network_delay(TIMES, N, K) == network_delay_rounds(TIMES, N, K) == 10
assert network_delay(TIMES_FLIPPED, N, K) == network_delay_rounds(TIMES_FLIPPED, N, K) == -1
EV = heap_trace(TIMES, N, K)
assert [(e[0], e[1], e[2]) for e in EV] == [("lock", 0, 1), ("lock", 2, 3), ("lock", 6, 2), ("lock", 7, 4),
                                           ("skip", 9, 2), ("lock", 10, 5), ("skip", 11, 4)]
ROUNDS = rounds_trace(TIMES, N, K)
assert [[x[2] for x in r if x[2] is not None] for r in ROUNDS] == [[9, 2], [10, 6], [13, 7], [10], []]
ARRIVE = {e[2]: e[1] for e in EV if e[0] == "lock"}
assert ARRIVE == {1: 0, 3: 2, 2: 6, 4: 7, 5: 10}
TOTAL_W = sum(w for _, _, w in TIMES)
assert TOTAL_W == 28

figs = {}

# ---------- Card 1: cover ----------
cv = [graph()]
cv.append(g("pop", 0.3, ring(1)))
cv.append(txt(34, 62, "start", 13, LIME))
cv.append(g("up", 0.8, box(8, 184, 344, 46, P) + txt(180, 212, "one way links, each with a delay", 14, LW)))
cv.append(g("pop", 1.6, box(8, 238, 344, 54, LIME, 12) + bold(180, 261, "answer: 10", 22, G)
            + txt(180, 281, "when the last node hears it", 13, G)))
figs["Cover"] = "\n".join(cv)

# ---------- Card 2: the signal spreads ----------
C = 2
t0 = at(C, "At time zero", 1.5)
t3 = at(C, "Node three hears it", 5.0)
t2 = at(C, "Node two hears it", 7.0)
t4 = at(C, "Then four", 10.0)
t5 = at(C, "five at ten", 12.0)
t_five = at(C, "Five nodes", 0.3)
t_links = at(C, "one way links", 1.5)
s = [arrow(u, v, POS, cls="draw", d=t_links + 0.15 * i) for i, (u, v, _) in enumerate(LINKS)]
s += [g("fade", at(C, "each link has a delay", 2.8) + 0.1 * i, weight(u, v, w)) for i, (u, v, w) in enumerate(LINKS)]
s += [g("pop", t_five + 0.12 * i, node(n)) for i, n in enumerate(NODES)]
s.append(g("fade", t0, node(1, "lock") + badge(1, 0, "lock") + ring(1)))
for (u, v, t) in [(1, 3, t3), (3, 2, t2), (2, 4, t4), (4, 5, t5)]:
    (ax, ay), (bx, by) = POS[u], POS[v]
    start = t - 0.55
    dot = f'<circle cx="{bx}" cy="{by}" r="8" fill="{LIME}" stroke="{G}" stroke-width="2"/>'
    s.append(during(start, t + 0.1, g("move", start, dot, f";--dx:{ax - bx}px;--dy:{ay - by}px")))
    s.append(g("fade", t, lit_link(u, v, W_(u, v)) + node(u, "lock") + node(v, "lock")))
    s.append(g("pop", t, badge(v, ARRIVE[v], "lock")))
clock_t = [None, t3, t2, t4, t5]
s.append(box(106, 204, 148, 62, P, 12))
s.append(txt(180, 224, "clock", 13, MUT))
s.append(staged([bold(180, 256, f"time {v}", 24, LIME) for v in (0, 2, 6, 7, 10)], clock_t))
s.append(txt(180, 290, "squares: delays    circles: arrival times", 13, MUT))
figs["SignalSpreads"] = "\n".join(s)

# ---------- Card 3: the last arrival is the answer ----------
C = 3
t_last = at(C, "Node five hears it last", 0.5)
t_ans = at(C, "So the answer is ten", 3.0)
t_add = at(C, "We do not add up", 5.0)
t_side = at(C, "side by side", 7.0)
t_mom = at(C, "We want the moment", 9.0)
AX, AW = 30, 300


def tx(t):
    return AX + AW * t / 10


s = [bold(180, 26, "when each node hears it", 15, LW)]
s.append(f'<line x1="{AX}" y1="120" x2="{AX + AW}" y2="120" stroke="{MID}" stroke-width="4" stroke-linecap="round"/>')
for i, (n, t) in enumerate(sorted(ARRIVE.items(), key=lambda kv: kv[1])):
    x = tx(t)
    up = n in (1, 2, 5)
    cy = 76 if up else 164
    body = (f'<line x1="{x:g}" y1="120" x2="{x:g}" y2="{cy + (17 if up else -17)}" stroke="{MID}" stroke-width="2"/>'
            f'<circle cx="{x:g}" cy="120" r="5" fill="{LW}"/>'
            f'<circle cx="{x:g}" cy="{cy}" r="16" fill="{LW}"/>'
            + bold(x, cy + 5.5, str(n), 16, G) + bold(x, cy - 23 if up else cy + 32, f"t={t}", 13, MUT))
    s.append(g("pop", 0.2 + 0.18 * i, body))
s.append(g("fade", t_last, f'<circle cx="{tx(10):g}" cy="76" r="16" fill="{LIME}"/>' + bold(tx(10), 81.5, "5", 16, G)
           + f'<circle cx="{tx(10):g}" cy="76" r="21" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
s.append(g("pop", t_ans, box(104, 204, 152, 40, LIME, 10) + bold(180, 230, "answer: 10", 19, G)))
sumtxt = "3+1+9+4+9+2 = 28"
s.append(g("fade", t_add, f'<text class="code" x="180" y="268" text-anchor="middle" font-size="14" fill="{CORAL}">{sumtxt}</text>'))
s.append(g("fade", t_side - 0.2, f'<line x1="104" y1="263" x2="256" y2="263" stroke="{CORAL}" stroke-width="2.5"/>'))
s.append(caption("The last arrival, not the sum.", t_mom, y=292))
figs["LastArrival"] = "\n".join(s)

# ---------- Card 4: links go one way ----------
C = 4
t_turn = at(C, "turn the last link around", 1.0)
t_none = at(C, "Nothing points", 4.0)
t_never = at(C, "It never hears", 5.5)
t_m = at(C, "the answer is minus one", 7.0)
rest = [(u, v, w) for u, v, w in LINKS if (u, v) != (4, 5)]
s = [graph(rest)]
s.append(g("out", t_turn + 0.7, arrow(4, 5) + weight(4, 5, 3)))
s.append(arrow(5, 4, POS, CORAL, 3, cls="draw", d=t_turn + 1.0))
s.append(g("fade", t_turn + 1.3, weight(5, 4, 3, POS, CORAL, CORAL) + txt(289, 130, "now 5→4", 13, CORAL)))
s.append(g("fade", t_none, node(5, "bad")))
s.append(g("fade", t_never, g("shake", t_never + 0.1, ring(5, CORAL)) + txt(316, 58, "never", 13, CORAL)))
for i, n in enumerate([1, 2, 3, 4]):
    s.append(g("pop", t_never + 0.12 * i, badge(n, ARRIVE[n], "lock")))
s.append(g("pop", t_m, box(104, 206, 152, 48, CORAL, 12) + bold(180, 237, "answer: -1", 20, INK)))
s.append(caption("Follow the arrows, never backwards.", t_m + 0.6, y=284, color=MUT))
figs["OneWay"] = "\n".join(s)

# ---------- Card 5: the rules ----------
C = 5
t_n = at(C, "one hundred nodes", 1.0)
t_l = at(C, "six thousand links", 2.5)
t_d = at(C, "A delay is", 4.0)
t_neg = at(C, "never below zero", 7.0)
t_so = at(C, "So going further", 9.0)
s = [g("up", t_n, box(8, 10, 168, 66, P, 12) + txt(92, 34, "at most", 13, MUT) + bold(92, 62, "100 nodes", 19, LIME)),
     g("up", t_l, box(184, 10, 168, 66, P, 12) + txt(268, 34, "at most", 13, MUT) + bold(268, 62, "6,000 links", 19, LIME))]
s.append(g("up", t_d, box(8, 90, 344, 106, P, 12) + txt(180, 112, "every delay, a whole number", 13, MUT)
           + f'<line x1="44" y1="148" x2="120" y2="148" stroke="{MID}" stroke-width="3" stroke-dasharray="5 5"/>'
           + f'<line x1="120" y1="148" x2="324" y2="148" stroke="{LIME}" stroke-width="6" stroke-linecap="round"/>'
           + f'<circle cx="120" cy="148" r="7" fill="{LIME}"/><circle cx="324" cy="148" r="7" fill="{LIME}"/>'
           + bold(120, 176, "0", 15, LW) + bold(324, 176, "100", 15, LW)))
s.append(g("pop", t_neg, bold(70, 155, "✗", 24, CORAL) + txt(70, 178, "below 0", 13, CORAL)))
s.append(g("up", t_so, box(8, 210, 344, 78, P, 12, LIME) + bold(180, 242, "going further along a path", 16, LW)
           + bold(180, 268, "never takes time away", 16, LIME)))
figs["Rules"] = "\n".join(s)

# ---------- Card 6: two routes to node two ----------
C = 6
t_dir = at(C, "direct link", 1.0)
t_oth = at(C, "another way", 4.0)
t_two = at(C, "Two, then four", 6.0)
t_six = at(C, "That is six", 8.0)
t_more = at(C, "A route with", 10.0)
U = 30
s = [txt(8, 24, "two ways to reach node 2", 14, MUT, anchor="start")]
s.append(txt(8, 58, "direct: 1→2", 13, LW, anchor="start", cls="fade", d=t_dir))
s.append(g("grow", t_dir + 0.1, box(8, 66, 9 * U, 34, CORAL, 6)))
s.append(bold(8 + 9 * U / 2, 89, "9", 16, INK, cls="fade", d=t_dir + 0.8))
s.append(txt(8, 140, "through node 3: 1→3→2", 13, LW, anchor="start", cls="fade", d=t_oth))
s.append(g("grow", t_two, box(8, 148, 2 * U - 2, 34, LIME, 6)))
s.append(bold(8 + U, 171, "2", 16, G, cls="fade", d=t_two + 0.4))
s.append(g("grow", t_two + 0.6, box(8 + 2 * U, 148, 4 * U, 34, LW, 6)))
s.append(bold(8 + 4 * U, 171, "4", 16, G, cls="fade", d=t_two + 1.1))
s.append(g("pop", t_six, bold(8 + 6 * U + 34, 172, "= 6", 20, LIME)))
s.append(g("fade", t_six, f'<line x1="{8 + 9 * U:g}" y1="60" x2="{8 + 9 * U:g}" y2="192" stroke="{CORAL}" stroke-width="1.5" stroke-dasharray="4 4"/>'
           f'<line x1="{8 + 6 * U:g}" y1="142" x2="{8 + 6 * U:g}" y2="192" stroke="{LIME}" stroke-width="1.5" stroke-dasharray="4 4"/>'
           + bold(8 + 9 * U, 210, "9", 14, CORAL) + bold(8 + 6 * U, 210, "6", 14, LIME)))
s.append(g("up", t_more, box(8, 232, 344, 52, P, 12) + bold(180, 264, "2 links beat 1 link here", 16, LW)))
figs["TwoRoutes"] = "\n".join(s)

# ---------- Card 8: go down the links ----------
C = 8
t_start = at(C, "Give the start", 0.6)
t_rest = at(C, "every other node", 2.5)
t_go = at(C, "Go down the list", 4.5)
t_soon = at(C, "If a link gets", 6.5)
t_stop = at(C, "Stop after", 9.5)
s = [graph()]
s.append(g("fade", t_start, node(1, "lock") + badge(1, 0, "lock")))
for i, n in enumerate([2, 3, 4, 5]):
    s.append(g("pop", t_rest + 0.15 * i, badge(n, "?", "none")))
for i, (u, v, w) in enumerate(LINKS):
    x, y = link_xy(i)
    s.append(g("fade", 0.3 + 0.08 * i, link_chip(x, y, u, v, w)))
step = max(0.45, (t_stop - t_go - 0.4) / 6)
for i, (u, v, w) in enumerate(LINKS):
    x, y = link_xy(i)
    a = t_go + step * i
    s.append(during(a, a + step - 0.05, box(x - 3, y - 3, 114, 34, "none", 9, LIME, 3)))
s.append(g("fade", t_stop, caption("A round with no change: stop.", 0, y=288)))
s.append(txt(180, 193, "one round: all six links in order", 13, MUT, cls="fade", d=t_go))
figs["RoundsSetup"] = "\n".join(s)

# ---------- Card 9: the rounds walk ----------
C = 9
tr = [at(C, f"Round {w}", d) for w, d in zip(["one", "two", "three", "four", "five"], [0.5, 4.0, 7.5, 11.0, 13.5])]
ev_t = [
    [at(C, "node two nine", 1.2), at(C, "node three two", 2.5)],
    [at(C, "node four ten", 5.0), at(C, "cuts node two", 6.2)],
    [at(C, "node five thirteen", 8.2), at(C, "cuts node four", 9.6)],
    [at(C, "cuts node five", 11.8)],
    [],
]
t_stop = at(C, "so we stop", 15.0)
s = [graph()]
s.append(node(1, "lock") + badge(1, 0, "lock"))
seqs = {n: [(None, "?")] for n in (2, 3, 4, 5)}
flashes, hits = [], {}
for r, times_ in zip(ROUNDS, ev_t):
    changed = [(u, v, new) for u, v, new in r if new is not None]
    assert len(changed) == len(times_)
    for (u, v, new), t in zip(changed, times_):
        seqs[v].append((t, new))
        flashes.append(during(t - 0.1, t + 1.0, lit_link(u, v, W_(u, v)) + node(u) + node(v)))
        hits.setdefault((u, v), []).append(t)
s += flashes
for n, seq in seqs.items():
    s.append(staged([badge(n, v, "none" if v == "?" else "wait") for _, v in seq], [t for t, _ in seq]))
for i, (u, v, w) in enumerate(LINKS):
    x, y = link_xy(i)
    s.append(link_chip(x, y, u, v, w))
    for t in hits.get((u, v), []):
        s.append(during(t - 0.1, t + 1.0, link_chip(x, y, u, v, w, "hit")))
s.append(staged([bold(180, 193, "start", 15, MUT)] + [bold(180, 193, f"round {i + 1}", 16, LIME) for i in range(5)],
                [None] + tr))
s.append(g("fade", t_stop, caption("No change in round 5: done, 10.", 0, y=288)))
figs["RoundsWalk"] = "\n".join(s)

# ---------- Card 10: the cost of the rounds ----------
C = 10
t_30 = at(C, "thirty checks", 1.0)
t_most = at(C, "Most changed nothing", 3.0)
t_13 = at(C, "Node five got thirteen", 4.5)
t_again = at(C, "done again", 8.0)
t_bf = at(C, "Bellman Ford", 9.5)
t_lim = at(C, "six hundred thousand", 12.0)
CX, CW_, RY = 62, 48, 34
s = []
for i, (u, v, w) in enumerate(LINKS):
    s.append(f'<text class="code" x="{CX + i * CW_ + 22}" y="22" text-anchor="middle" font-size="12" fill="{MUT}">{u}→{v}</text>')
for r, steps in enumerate(ROUNDS):
    y = RY + r * 30
    s.append(txt(8, y + 17, f"round {r + 1}", 12, MUT, anchor="start"))
    for i, (u, v, new) in enumerate(steps):
        x = CX + i * CW_
        s.append(g("pop", 0.2 + 0.05 * (r * 6 + i), box(x, y, 44, 25, P, 5, MID, 1.5)))
        if new is None:
            s.append(txt(x + 22, y + 17, "–", 13, MUT, cls="fade", d=max(t_30, 0.3 + 0.05 * (r * 6 + i))))
        else:
            s.append(g("fade", max(t_30, 0.3 + 0.05 * (r * 6 + i)), box(x, y, 44, 25, LIME, 5) + bold(x + 22, y + 17.5, str(new), 13, G)))
assert ROUNDS[2][0][2] == 13 and ROUNDS[3][0][2] == 10
s.append(g("fade", t_13, box(CX - 2, RY + 60 - 2, 48, 29, "none", 6, CORAL, 3)))
s.append(g("fade", t_again, box(CX - 2, RY + 90 - 2, 48, 29, "none", 6, CORAL, 3)))
s.append(g("fade", t_most, bold(180, 200, "30 checks, only 7 changed a time", 15, LW)))
s.append(g("fade", t_bf, txt(180, 222, "the Bellman-Ford method", 13, MUT)))
s.append(g("up", t_lim, box(8, 234, 344, 58, P, 12, CORAL) + txt(180, 256, "at the limits: 100 rounds × 6,000 links", 13, MUT)
           + bold(180, 280, "up to 600,000 checks", 18, CORAL)))
figs["RoundsGrid"] = "\n".join(s)


# ---------- the waiting row (the heap) and the locked row ----------
def heap_chip(x, y, t, n, state="on"):
    fill, ink = {"on": (LW, G), "lock": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    return (box(x, y, 62, 40, fill, 8) + bold(x + 31, y + 18, f"t={t}", 15, ink)
            + txt(x + 31, y + 33, f"node {n}", 12, ink))


HX, HY = 86, 190
LX, LY = 86, 244


def heap_row(items):
    if not items:
        return txt(HX, HY + 25, "empty", 13, MUT, anchor="start")
    return "".join(heap_chip(HX + i * 68, HY, t, n) for i, (t, n) in enumerate(items))


def lock_slot(i):
    return box(LX + i * 52, LY, 46, 34, "none", 8, MID, 1.5).replace('stroke-width="1.5"', 'stroke-width="1.5" stroke-dasharray="4 3"')


def lock_chip(i, n, t):
    x = LX + i * 52
    return box(x, LY, 46, 34, LIME, 8) + bold(x + 23, LY + 15, f"n{n}", 13, G) + txt(x + 23, LY + 29, f"t={t}", 12, G)


def walk_frame():
    s_ = [txt(8, HY + 17, "waiting", 13, LW, anchor="start"), txt(8, HY + 32, "(heap)", 12, MUT, anchor="start"),
          txt(8, LY + 22, "locked", 13, LIME, anchor="start")]
    s_ += [lock_slot(i) for i in range(5)]
    return s_


# ---------- Card 11: the key idea ----------
C = 11
t_wait = at(C, "Of the nodes still waiting", 0.5)
t_early = at(C, "earliest time", 3.0)
t_lock = at(C, "lock it", 5.0)
t_once = at(C, "just once", 7.0)
t_gr = at(C, "greedy choice", 9.0)
t_dj = at(C, "It is called", 12.0)
s = [graph()]
s.append(node(1, "lock") + badge(1, 0, "lock"))
s.append(badge(2, 9) + badge(3, 2))
s.append(txt(8, 210, "waiting:", 13, MUT, anchor="start", cls="fade", d=t_wait))
s.append(g("pop", t_wait, heap_chip(78, 188, 2, 3)))
s.append(g("pop", t_wait + 0.3, heap_chip(148, 188, 9, 2)))
s.append(g("pop", t_early, box(75, 185, 68, 46, "none", 10, LIME, 3) + bold(284, 213, "smallest", 14, LIME)))
s.append(g("fade", t_lock, heap_chip(78, 188, 2, 3, "lock") + node(3, "lock") + badge(3, 2, "lock")))
s.append(g("fade", t_once, lit_link(3, 2, 4) + lit_link(3, 4, 9) + node(3, "lock") + node(2) + node(4)))
s.append(g("up", t_gr, box(8, 236, 168, 56, P, 10) + txt(92, 258, "a greedy choice", 13, MUT) + bold(92, 280, "Greedy: Part 22", 14, LW)))
s.append(g("up", t_dj, box(184, 236, 168, 56, LIME, 10) + bold(268, 259, "Dijkstra's", 16, G) + bold(268, 281, "algorithm", 16, G)))
figs["EarliestWins"] = "\n".join(s)

# ---------- Card 12: why it works ----------
C = 12
t_say = at(C, "Say node three", 0.5)
t_other = at(C, "Any other way", 4.0)
t_here = at(C, "here node two", 7.0)
t_neg = at(C, "Delays are never negative", 9.0)
t_later = at(C, "only get later", 11.0)
wp = {1: (40, 108), 3: (306, 56), 2: (184, 164)}
s = [box(8, 66, 66, 84, "none", 12, LIME, 2).replace('stroke-width="2"', 'stroke-width="2" stroke-dasharray="5 4"'),
     txt(41, 168, "locked", 13, LIME)]
s.append(node(1, "lock", wp))
s.append(g("fade", t_say, arrow(1, 3, wp) + weight(1, 3, 2, wp) + node(3, "on", wp) + bold(306, 100, "waits: 2", 14, LIME)))
s.append(g("fade", t_say, box(266, 18, 80, 62, "none", 12, LIME, 2)))
s.append(g("fade", t_other, arrow(1, 2, wp, CORAL, 3) + weight(1, 2, 9, wp, CORAL, CORAL) + node(2, "on", wp)))
s.append(g("fade", t_here, node(2, "bad", wp) + bold(184, 201, "waits: 9", 14, CORAL)))
(ax, ay), (bx, by) = wp[2], wp[3]
s.append(g("fade", t_neg, f'<path d="M{ax + 18} {ay - 8} Q{ax + 110} {ay - 10} {bx + 2} {by + 56}" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="6 5"/>'
           f'<path d="M{bx} {by + 20} L{bx - 3} {by + 30} L{bx + 8} {by + 29} Z" fill="{CORAL}"/>'
           + txt(306, 156, "any more links:", 12, CORAL) + txt(306, 171, "+0 or more", 13, CORAL)).replace(
               f'Q{ax + 110} {ay - 10} {bx + 2} {by + 56}', 'Q238 100 286 74').replace(
               f'M{bx} {by + 20} L{bx - 3} {by + 30} L{bx + 8} {by + 29} Z', 'M289 72 L277 75 L283 84 Z'))
s.append(g("up", t_later, box(8, 218, 344, 70, P, 12, LIME) + bold(180, 246, "9 + 0 or more is at least 9", 16, LW)
           + bold(180, 272, "so 2 is final for node 3", 17, LIME)))
figs["WhyFinal"] = "\n".join(s)


# ---------- Cards 13 and 14: the walk ----------
def walk_card(events, pre, cues, holds=()):
    """events: the pops of heap_trace shown on this card. pre: how many pops are already done.
    cues: per pop, (time it comes out, [time of each push]). holds: how long each skipped entry stays red."""
    holds = list(holds)
    badges = {n: [(None, "?", "none")] for n in NODES}
    badges[1] = [(None, 0, "wait")]
    locked, heap = [], [(0, 1)]
    for e in EV[:pre]:
        heap.pop(0)
        if e[0] == "lock":
            _, t, u, pushes, after = e
            locked.append((u, t))
            badges[u] = [(None, t, "lock")]
            for tv, v in pushes:
                badges[v] = [(None, tv, "wait")]
            heap = list(after)
        else:
            heap = list(e[3])
    out = [graph()]
    for u, t in locked:
        out.append(node(u, "lock"))
    heap_states, heap_times = [heap_row(heap)], [None]
    chips = [lock_chip(i, u, t) for i, (u, t) in enumerate(locked)]
    extra, over, n_locked = [], [], len(locked)      # over: drawn above the waiting row
    for e, (t_out, t_push) in zip(events, cues):
        kind, t, u = e[0], e[1], e[2]
        assert heap[0] == (t, u), (heap, e)
        if kind == "skip":
            hold = holds.pop(0)
            over.append(during(t_out, t_out + hold, heap_chip(HX, HY, t, u, "bad") + bold(330, HY + 25, "skip", 15, CORAL)))
            heap = heap[1:]
            assert heap == e[3]
            heap_states.append(heap_row(heap))
            heap_times.append(t_out + hold + 0.3)
            continue
        _, _, _, pushes, after = e
        # the chip leaves the row and its node is locked
        heap = heap[1:]
        heap_states.append(heap_row(heap))
        heap_times.append(t_out + 0.35)
        out.append(g("fade", t_out, node(u, "lock")))
        badges[u].append((t_out, t, "lock"))
        extra.append(during(t_out - 0.1, t_out + 1.0, ring(u, LIME, 6)))
        chips.append(g("pop", t_out + 0.2, lock_chip(n_locked, u, t)))
        n_locked += 1
        assert len(t_push) == len(pushes), (e, t_push)
        for (tv, v), tp in zip(pushes, t_push):
            heap = sorted(heap + [(tv, v)])
            heap_states.append(heap_row(heap))
            heap_times.append(tp)
            old = badges[v][-1][1]
            if old == "?" or tv < old:
                badges[v].append((tp, tv, "wait"))
            extra.append(during(tp - 0.1, tp + 0.9, lit_link(u, v, W_(u, v))))
        assert heap == after
    out += extra
    for n in NODES:
        seq = badges[n]
        out.append(staged([badge(n, v, st) for _, v, st in seq], [t for t, _, _ in seq]))
    out += walk_frame()
    out.append(staged(heap_states, heap_times))
    out += chips + over
    return out


C = 13
cues = [
    (at(C, "Node one comes out", 3.0), [at(C, "node two at nine", 4.5), at(C, "node three at two", 6.0)]),
    (at(C, "Node three comes out", 8.0), [at(C, "node four at eleven", 9.5), at(C, "node two at six", 11.0)]),
    (at(C, "Node two comes out", 13.0), [at(C, "node four at seven", 15.0)]),
]
assert all(cues[i + 1][0] > cues[i][1][-1] for i in range(2)), cues
s = walk_card(EV[:3], 0, cues)
s.append(during(at(C, "A heap holds", 1.5), cues[0][0] - 0.3, box(4, HY - 6, 156, 52, "none", 10, LIME, 2.5)))
figs["WalkFirst"] = "\n".join(s)

C = 14
t4_ = at(C, "Node four comes out", 0.5)
p5 = at(C, "node five at ten", 2.0)
s9 = at(C, "Next comes node two", 4.0)
t5_ = at(C, "Node five comes out", 8.0)
s11 = at(C, "the old entry", 10.5)
t_all = at(C, "All five", 13.0)
h9 = at(C, "skip it", s9 + 3.0) + 0.55 - s9
h11 = at(C, "is skipped", s11 + 1.5, end=True) - s11 + 0.3
assert s11 > t5_ + 0.6 and t5_ > s9 + h9 + 0.3, (s9, h9, t5_, s11)
s = walk_card(EV[3:], 3, [(t4_, [p5]), (s9, []), (t5_, []), (s11, [])], [h9, h11])
s.append(g("pop", t_all + 1.0, box(226, 140, 126, 38, LIME, 10) + bold(289, 165, "answer: 10", 17, G)))
figs["WalkSecond"] = "\n".join(s)

# ---------- Cards 15 and 16: the code, built from solution.py itself ----------
SRC = open(os.path.join(HERE, "solution.py")).read().split("\n")


def src_slice(first, last):
    i = SRC.index(first)
    j = SRC.index(last, i)
    return SRC[i:j + 1]


def code_lines(lines):
    return [((len(l_) - len(l_.lstrip())) // 4, l_.strip()) for l_ in lines]


CB = src_slice("def network_delay(times, n, k):", "    arrival = {}")
assert len(CB) == 6, CB
C = 15
figs["CodeBuild"] = "\n".join([
    code_window(code_lines(CB), y0=8, lh=24, hl=(4,), hl_d=at(C, "The heap starts", 2.5)),
    g("up", at(C, "arrival table", 5.0), box(8, 216, 168, 56, P, 10) + txt(92, 238, "links[3]", 13, MUT) + bold(92, 260, "(4, 9)  (2, 4)", 15, LW)),
    g("up", at(C, "A node goes in", 7.0), box(184, 216, 168, 56, P, 10) + txt(268, 238, "waiting", 13, MUT) + bold(268, 260, "(0, 1)", 15, LIME)),
])

CL = src_slice("    while waiting:", "    return max(arrival.values())")
assert len(CL) == 11, CL
C = 16
marks = [(1, at(C, "Take the smallest", 0.5)), (2, at(C, "If that node", 2.5)), (4, at(C, "Otherwise lock", 5.0)),
         (7, at(C, "push a new entry", 6.5)), (8, at(C, "At the end", 9.5)), (10, at(C, "return the latest", 12.0))]
body = code_window(code_lines(CL), y0=4, lh=21, hl=())
hls = []
for k, (i, t) in enumerate(marks):
    end = marks[k + 1][1] - 0.3 if k + 1 < len(marks) else None
    rect = box(14, 4 + 44 + i * 21 - 14, 332, 20, "none", 4, LIME, 2)
    hls.append(during(t, end, rect) if end else g("fade", t, rect))
figs["CodeLoop"] = body + "\n" + "\n".join(hls)

# ---------- Card 17: lock a node only once ----------
C = 17
t_tw = at(C, "wait in the heap twice", 1.0)
t_first = at(C, "Only the first", 4.5)
t_no = at(C, "do not lock a node when", 6.5)
t_still = at(C, "A better time", 8.5)
t_when = at(C, "Lock it when", 10.0)
s = [txt(8, 24, "node 2 is in the heap twice", 14, MUT, anchor="start")]
s.append(g("pop", t_tw, heap_chip(78, 40, 6, 2)))
s.append(g("pop", t_tw + 0.3, heap_chip(220, 40, 9, 2)))
s.append(g("fade", t_first, heap_chip(78, 40, 6, 2, "lock") + bold(109, 104, "first out: lock", 14, LIME)))
s.append(g("fade", t_first + 0.6, heap_chip(220, 40, 9, 2, "off") + bold(251, 104, "later: skip", 14, CORAL)))
s.append(g("up", t_no, box(8, 130, 344, 66, P, 12, CORAL) + bold(24, 170, "✗", 24, CORAL, anchor="start")
           + bold(58, 160, "lock when pushed", 15, LW, anchor="start") + txt(58, 182, "node 2 would stay at 9", 13, CORAL, anchor="start", cls="fade", d=t_still)))
s.append(g("up", t_when, box(8, 208, 344, 66, P, 12, LIME) + bold(24, 248, "✓", 24, LIME, anchor="start")
           + bold(58, 238, "lock when popped", 15, LW, anchor="start") + txt(58, 260, "node 2 gets its true time, 6", 13, LIME, anchor="start")))
figs["LockOnPop"] = "\n".join(s)

# ---------- Card 18: the cost ----------
C = 18
t_each = at(C, "Each link is now", 0.5)
t_six = at(C, "six thousand", 3.0)
t_old = at(C, "six hundred thousand", 5.0)
t_heap = at(C, "the heap work", 7.0)
t_scan = at(C, "With only one hundred nodes", 10.0)
s = [bold(180, 24, "link checks at the limits", 15, LW)]
s.append(txt(8, 56, "rounds over every link", 13, MUT, anchor="start", cls="fade", d=t_each))
s.append(g("grow", t_each + 0.2, box(8, 64, 344, 28, CORAL, 5)))
s.append(bold(352, 112, "600,000", 16, CORAL, anchor="end", cls="fade", d=t_old))
s.append(txt(8, 142, "earliest first", 13, MUT, anchor="start", cls="fade", d=t_each + 0.4))
s.append(g("grow", t_six, box(8, 150, 344 * 6000 / 600000, 28, LIME, 1)))
s.append(bold(20, 170, "6,000", 16, LIME, anchor="start", cls="fade", d=t_six + 0.3))
s.append(g("fade", t_heap, txt(180, 206, "plus a little heap work per link", 13, MUT)))
s.append(g("up", t_scan, box(8, 222, 344, 66, P, 12) + bold(180, 248, "100 nodes: a plain scan", 15, LW)
           + txt(180, 272, "for the smallest works too", 13, MUT)))
figs["Cost"] = "\n".join(s)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    for tag in re.findall(r"<[a-z][^>]*>", body):
        assert tag.count(' class="') <= 1 and tag.count(' style="') <= 1, (name, tag)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
