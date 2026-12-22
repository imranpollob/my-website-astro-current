"""Generate the lc-cheapest-flights-within-k-stops short's figures (inner SVG only, no braces).

    python3 -I scripts/problems/lc-cheapest-flights-within-k-stops/figures.py \
        src/components/shorts/figures/lc-cheapest-flights-within-k-stops

The traces come from the tested module solution.py. The walk timings come from the narration's
word timings (public/shorts/<slug>/audio/manifest.json); before narration they are estimated
from word positions. An optional second argument is a draft YAML to read instead of the live one.
"""
import json, math, os, re, sys

import yaml

SLUG = "lc-cheapest-flights-within-k-stops"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (DST, FLIGHTS, K, N, SRC, cheapest_first_once, cheapest, in_place,  # noqa: E402
                      round_trace, route_walk, trap_trace, try_every_route)

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- checks: the facts the cards show ----------
assert (N, SRC, DST, K) == (5, 0, 4, 2) and len(FLIGHTS) == 6
assert cheapest(N, FLIGHTS, SRC, DST, K) == try_every_route(N, FLIGHTS, SRC, DST, K) == 50
assert cheapest(N, FLIGHTS, SRC, DST, 3) == 40
assert cheapest_first_once(N, FLIGHTS, SRC, DST, K) == -1
assert in_place(N, FLIGHTS, SRC, DST, 0) == 40
ROWS, STEPS = round_trace(N, FLIGHTS, SRC, K)
assert ROWS[1:] == [[0, 10, float("inf"), 50, float("inf")], [0, 10, 20, 40, 60], [0, 10, 20, 30, 50]]
WALK = route_walk(N, FLIGHTS, SRC, DST, K)
TRAP = trap_trace(N, FLIGHTS, SRC, DST, K)


def full_network_trips(n):
    flights = [(a, b, 1) for a in range(n) for b in range(a + 1, n)]
    return sum(1 for _, b, _, _ in route_walk(n, flights, 0, n - 1, n - 2) if b == n - 1)


TRIPS = {n: full_network_trips(n) for n in (6, 8, 10)}
assert TRIPS == {6: 16, 8: 64, 10: 256}
assert all(full_network_trips(n) == 2 ** (n - 2) for n in range(3, 15))
MAX_N = 100
MAX_FLIGHTS = MAX_N * (MAX_N - 1) // 2
MAX_ROUNDS = MAX_N            # k < n, so k + 1 <= 100
assert MAX_FLIGHTS == 4950 and MAX_ROUNDS * MAX_FLIGHTS == 495_000 < 500_000
assert 2 ** (MAX_N - 2) > 10 ** 27

# ---------- narration timings ----------
_yaml_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(_yaml_path))
TITLES, DISPLAY = {}, {}          # title -> card number (cover is 1); card number -> spoken text
for _n, _c in enumerate(SHORT["cards"], 2):
    if "title" in _c:
        TITLES[_c["title"]] = _n
        DISPLAY[_n] = _c["title"] + " " + _c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}
    out = {}
    for n, c in enumerate(json.load(open(path))["cards"], 1):
        if c and n in DISPLAY and c.get("text") == DISPLAY[n] and len(toks(c["text"])) == len(c["words"]):
            out[n] = list(zip(toks(c["text"]), [s for s, _ in c["words"]]))
    missing = [n for n in DISPLAY if n not in out]
    assert not missing, f"narration timings missing or stale for cards {missing}"
    return out


WORDS = load_words()


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = toks(phrase)
    found = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            found += 1
            if found == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def rising(*ts, gap=0.25):
    for a, b in zip(ts, ts[1:]):
        assert b >= a + gap, ("timings out of order", ts)
    return ts


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=15, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def caption(text, d, y=290, color=LIME, fs=15):
    assert len(text) * fs * 0.53 < 344, text
    return bold(180, y, text, fs, color, cls="fade", d=d)


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def box(x, y, w, h, fill=P, rx=10, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def during(t0, t1, body):
    """Shows from t0 until t1."""
    return g("out", t1, g("fade", t0, body))


def span(t0, t1, body):
    """Shows from t0; until t1 if given."""
    return g("fade", t0, body) if t1 is None else during(t0, t1, body)


def staged(states, times):
    """states[k] shows from times[k] (None: from the start); each is gone before the next fades in."""
    out = []
    for k, (s, t) in enumerate(zip(states, times)):
        el = g("fade", t, s) if t is not None else s
        if k < len(states) - 1:
            el = g("out", times[k + 1] - 0.32, el)
        out.append(el)
    return "\n".join(out)


def show(v):
    return "∞" if v == float("inf") else str(v)


# ---------- the flight map ----------
R = 17
POS = {0: (34, 122), 1: (104, 52), 2: (232, 52), 3: (232, 152), 4: (326, 122)}
PRICE = {(a, b): p for a, b, p in FLIGHTS}


def node(n, state="on"):
    x, y = POS[n]
    fill, ink, stroke = {"on": (LW, G, LW), "used": (LIME, G, LIME), "bad": (CORAL, INK, CORAL),
                         "off": (P, LW, MID)}[state]
    return (f'<circle cx="{x}" cy="{y}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x}" y="{y + 5.5:g}" text-anchor="middle" font-size="16" font-weight="600" fill="{ink}">{n}</text>')


def ring(n, color=LIME, pad=5):
    x, y = POS[n]
    return f'<circle cx="{x}" cy="{y}" r="{R + pad}" fill="none" stroke="{color}" stroke-width="2.5"/>'


def arrow(a, b, color=MUT, width=2, dash=False):
    (x1, y1), (x2, y2) = POS[a], POS[b]
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    sx, sy = x1 + ux * (R + 2), y1 + uy * (R + 2)
    ex, ey = x2 - ux * (R + 3), y2 - uy * (R + 3)
    hx, hy = ex - ux * 9, ey - uy * 9
    px, py = -uy * 5, ux * 5
    d = ' stroke-dasharray="6 4"' if dash else ""
    return (f'<path d="M{sx:.1f} {sy:.1f} L{hx:.1f} {hy:.1f}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{d}/>'
            f'<path d="M{ex:.1f} {ey:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z" fill="{color}"/>')


def price_tag(a, b, color=MUT, ink=LW):
    x, y = (POS[a][0] + POS[b][0]) / 2, (POS[a][1] + POS[b][1]) / 2
    return (box(x - 12, y - 10, 24, 20, G, 4, color, 1.5)
            + f'<text x="{x:g}" y="{y + 4.5:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{PRICE[(a, b)]}</text>')


def graph():
    s = [arrow(a, b) for a, b, _ in FLIGHTS]
    s += [price_tag(a, b) for a, b, _ in FLIGHTS]
    s += [node(n) for n in range(N)]
    return "\n".join(s)


def lit(a, b, color=LIME, dash=False):
    """A highlighted flight, with its two cities redrawn on top of the line."""
    return arrow(a, b, color, 3.6, dash) + price_tag(a, b, color, color) + node(a) + node(b)


def lit_only(a, b, color=LIME):
    """A highlighted flight that leaves the city circles as they are."""
    return arrow(a, b, color, 3.6) + price_tag(a, b, color, color)


def ends():
    """start and goal labels."""
    return txt(34, 158, "start", 13, LIME) + txt(326, 158, "goal", 13, LIME)


figs = {}

# ---------- cover ----------
cv = [graph()]
cv += [g("fade", 0.3 + 0.3 * i, lit(a, b)) for i, (a, b) in enumerate([(0, 1), (1, 3), (3, 4)])]
cv.append(ends())
cv.append(g("up", 0.5, box(8, 182, 344, 40, P) + bold(180, 208, "at most 2 stops", 17, LW)))
cv.append(g("pop", 1.5, box(8, 232, 344, 58, LIME, 12) + bold(180, 258, "answer: 50", 22, G)
            + txt(180, 279, "0 → 1 → 3 → 4", 14, G)))
figs["Cover"] = "\n".join(cv)

# ---------- the cheapest trip ----------
C = card("Find the cheapest way")
t_f = at(C, "Five cities are")
t_start, t_goal = at(C, "city zero"), at(C, "city four")
t_sum = at(C, "A trip costs")
hop = rising(*[at(C, "one two three four", i) for i in range(4)], gap=0.2)
t_forty = at(C, "That is forty")
s = [graph()]
s.append(g("fade", t_start, ring(0) + txt(34, 158, "start", 13, LIME)))
s.append(g("fade", t_goal, ring(4) + txt(326, 158, "goal", 13, LIME)))
path4 = [(0, 1), (1, 2), (2, 3), (3, 4)]
for (a, b), t in zip(path4, hop):
    s.append(g("fade", t, lit(a, b)))
s.append(g("fade", t_sum, box(64, 190, 232, 56, P, 12) + txt(180, 210, "trip price so far", 13, MUT)))
s.append(staged([bold(180, 237, v, 20, LIME) for v in ("0", "10", "10 + 10", "10 + 10 + 10", "10 + 10 + 10 + 10")],
                [t_sum] + list(hop)))
s.append(caption("This trip costs 40.", t_forty, y=278))
figs["CheapestTrip"] = "\n".join(s)

# ---------- the stop limit ----------
C = card("But you may only")
t_stop = at(C, "A stop is")
t_two = at(C, "at most two stops")
t_out = at(C, "stops three times")
t_50, t_60 = at(C, "Zero one three four"), at(C, "zero three four costs")
t_ans = at(C, "So the answer")
rising(t_stop, t_two, t_out, t_50, t_60, t_ans, gap=0.6)
s = [graph()]
s.append(during(t_out - 1.0, t_50 - 0.4, "".join(lit_only(a, b, CORAL) for a, b in path4)
                + "".join(node(n) for n in range(N)) + ring(1, CORAL) + ring(2, CORAL) + ring(3, CORAL)))
s.append(during(t_50 - 0.1, t_60 - 0.4, "".join(lit(a, b) for a, b in [(0, 1), (1, 3), (3, 4)])))
s.append(during(t_60 - 0.1, t_ans - 0.4, "".join(lit(a, b) for a, b in [(0, 3), (3, 4)])))
s.append(g("fade", t_ans, "".join(lit(a, b) for a, b in [(0, 1), (1, 3), (3, 4)])))


def trip_row(y, route, stops, price, state="on"):
    fill, ink, stroke = {"on": (P, LW, MID), "bad": (CORAL, INK, CORAL), "win": (LIME, G, LIME)}[state]
    return (box(8, y, 344, 27, fill, 7, stroke, 1.5) + bold(20, y + 18.5, route, 14, ink, anchor="start")
            + txt(214, y + 18.5, stops, 13, ink) + bold(340, y + 18.5, price, 15, ink, anchor="end"))


s.append(g("fade", t_two, txt(180, 186, "at most 2 stops = at most 3 flights", 13, LIME)))
s.append(g("up", t_two + 0.2, trip_row(196, "0 1 2 3 4", "3 stops", "40")))
s.append(g("fade", t_out, trip_row(196, "0 1 2 3 4", "3 stops ✗", "40", "bad")))
s.append(g("up", t_50, trip_row(229, "0 1 3 4", "2 stops", "50")))
s.append(g("up", t_60, trip_row(262, "0 3 4", "1 stop", "60")))
s.append(g("fade", t_ans, trip_row(229, "0 1 3 4", "2 stops ✓", "50", "win")))
figs["StopLimit"] = "\n".join(s)

# ---------- the rules ----------
C = card("Stops are capped")
t_n, t_fl = at(C, "up to one hundred"), at(C, "four thousand")
t_pr, t_circ = at(C, "Every price"), at(C, "flying in a circle")
t_z, t_m = at(C, "Zero stops means"), at(C, "If no trip")
rising(t_n, t_fl, t_pr, t_circ, t_z, t_m)
s = [g("up", t_n, box(8, 8, 168, 60, P, 12) + txt(92, 30, "up to", 13, MUT) + bold(92, 55, "100 cities", 19, LIME)),
     g("up", t_fl, box(184, 8, 168, 60, P, 12) + txt(268, 30, "up to", 13, MUT) + bold(268, 55, "4,950 flights", 19, LIME))]
loop = (box(8, 76, 344, 70, P, 12) + bold(100, 107, "price ≥ 1", 18, LW) + txt(100, 130, "a circle only adds cost", 13, MUT))
s.append(g("up", t_pr, loop))
s.append(g("fade", t_circ,
           f'<path d="M232 98 Q268 74 302 98" fill="none" stroke="{CORAL}" stroke-width="2.5"/><path d="M305 100 L294 97 L299 90 Z" fill="{CORAL}"/>'
           f'<path d="M302 124 Q268 148 232 124" fill="none" stroke="{CORAL}" stroke-width="2.5"/><path d="M229 122 L240 125 L235 132 Z" fill="{CORAL}"/>'
           f'<circle cx="222" cy="111" r="14" fill="{LW}"/><circle cx="312" cy="111" r="14" fill="{LW}"/>'
           + bold(267, 116, "+ more", 13, CORAL)))
s.append(g("up", t_z, box(8, 154, 344, 62, P, 12) + bold(24, 180, "0 stops", 17, LIME, anchor="start")
           + txt(24, 202, "= a direct flight only", 14, LW, anchor="start")
           + f'<circle cx="262" cy="185" r="13" fill="{LW}"/><circle cx="326" cy="185" r="13" fill="{LW}"/>'
           f'<path d="M278 185 L302 185" stroke="{LIME}" stroke-width="3"/><path d="M311 185 L301 180 L301 190 Z" fill="{LIME}"/>'))
s.append(g("up", t_m, box(8, 224, 344, 62, CORAL, 12) + bold(180, 250, "no trip fits the limit", 16, INK)
           + bold(180, 274, "return -1", 17, INK)))
figs["Rules"] = "\n".join(s)


# ---------- three ways into city 3 ----------
def pips(x, y, used, total=3, color=LIME):
    out = []
    for i in range(total):
        fill = color if i < used else "none"
        out.append(f'<circle cx="{x + i * 17}" cy="{y}" r="6" fill="{fill}" stroke="{color}" stroke-width="2"/>')
    return "".join(out)


C = card("Is the cheapest way")
t3 = at(C, "Look at city")
t30, t40, t50 = at(C, "for thirty"), at(C, "for forty"), at(C, "for fifty")
t_on, t_tot = at(C, "fly on to city four"), at(C, "three flights in total")
rising(t3, t30, t40, t50, t_on, t_tot)
s = [graph()]
s.append(g("fade", t3, ring(3)))
for t0, t1, legs in [(t30, t40, [(0, 1), (1, 2), (2, 3)]), (t40, t50, [(0, 1), (1, 3)]), (t50, t_on, [(0, 3)])]:
    s.append(during(t0, t1 - 0.35, "".join(lit(a, b) for a, b in legs) + ring(3)))
s.append(g("fade", t_on, lit(3, 4) + ring(4) + bold(326, 90, "?", 20, CORAL)))


def arrival_row(y, price, route, used):
    return (box(8, y, 344, 30, P, 8) + bold(22, y + 20.5, f"${price}", 16, LW, anchor="start")
            + txt(74, y + 20.5, route, 14, MUT, anchor="start") + pips(218, y + 15, used)
            + txt(340, y + 20, f"{used} used", 13, LW, anchor="end"))


s.append(g("up", t30, arrival_row(182, 30, "0 1 2 3", 3)))
s.append(g("up", t40, arrival_row(218, 40, "0 1 3", 2)))
s.append(g("up", t50, arrival_row(254, 50, "0 3", 1)))
s.append(g("fade", t_tot, txt(168, 20, "you get 3 flights in all", 13, LIME)))
figs["ThreeArrivals"] = "\n".join(s)

# ---------- try every trip ----------
C = card("Try every trip")
# the flight 0 to 1 is taken at "Go to one", then one flight per city named
w = [at(C, "Go to one", 2), at(C, "one two and three", 1), at(C, "one two and three", 3),
     at(C, "take three and then four", 1), at(C, "take three and then four", 4),
     at(C, "straight to three", 2), at(C, "on to four", 2)]
rising(*w, gap=0.3)
t_run, t_50, t_back = at(C, "flights run out"), at(C, "for fifty"), at(C, "Back at city")
t_60, t_keep = at(C, "for sixty"), at(C, "Keep the cheapest")
assert [(a, b) for a, b, _, _ in WALK] == [(0, 1), (1, 2), (2, 3), (1, 3), (3, 4), (0, 3), (3, 4)]
# when each step's flight leaves the current trip again (None: it stays)
leave = [w[5] - 0.45, t_back, t_back, w[5] - 0.45, w[5] - 0.45, t_keep - 0.3, t_keep - 0.3]
s = [graph(), ends()]
for (a, b, _, _), t0, t1 in zip(WALK, w, leave):
    s.append(span(t0 - 0.1, t1, lit(a, b)))
s.append(during(t_run, t_back + 0.4, ring(3, CORAL) + bold(258, 172, "3 flights: stop", 13, CORAL, anchor="start")))
s.append(g("fade", t_keep, lit(0, 1) + lit(1, 3) + lit(3, 4)))
# the running trip
states = ["at city 0"]
times = [None]
stack = [0]
for (a, b, total, used), t in zip(WALK, w):
    del stack[used:]
    stack.append(b)
    states.append(" → ".join(map(str, stack)) + f"  =  {total}")
    times.append(t)
states.append("0 → 1 → 3 → 4  =  50")      # the kept trip, matching the lit map
times.append(t_keep + 0.2)
s.append(box(8, 182, 344, 40, P, 10))
s.append(txt(20, 207, "trip:", 13, MUT, anchor="start"))
s.append(staged([bold(190, 208, v, 17, LW) for v in states], times))
s.append(txt(20, 250, "reached city 4:", 13, MUT, anchor="start"))
s.append(g("pop", t_50, box(134, 232, 62, 28, P, 7, LW, 1.5) + bold(165, 251, "50", 16, LW)))
s.append(g("pop", t_60, box(206, 232, 62, 28, P, 7, LW, 1.5) + bold(237, 251, "60", 16, LW)))
s.append(g("pop", t_keep + 0.2, box(134, 232, 62, 28, LIME, 7) + bold(165, 251, "50", 16, G)))
s.append(caption("Keep the cheapest: 50.", t_keep + 0.5))
figs["EveryTrip"] = "\n".join(s)

# ---------- the trips explode ----------
C = card("Each new city")
t_pic = at(C, "every city flying")
t6, t10, t100 = at(C, "Six cities"), at(C, "ten cities"), at(C, "A hundred cities")
t_same, t_onw = at(C, "two trips that"), at(C, "search onward")
rising(t_pic, t6, t10, t100, t_same, t_onw)
s = [g("fade", t_pic, bold(180, 20, "trips from the first city to the last", 14, LW))]
for i, (n, t) in enumerate([(6, t6), (8, (t6 + t10) / 2), (10, t10)]):
    y = 32 + i * 30
    wid = 232 * TRIPS[n] / TRIPS[10]
    s.append(g("fade", t, txt(8, y + 16, f"{n} cities", 13, MUT, anchor="start")))
    s.append(g("grow", t + 0.1, box(72, y, wid, 22, CORAL, 3)))
    s.append(bold(78 + wid, y + 16.5, str(TRIPS[n]), 14, CORAL, anchor="start", cls="fade", d=t + 0.6))
s.append(g("up", t100, box(8, 124, 344, 36, P, 10, CORAL) + bold(180, 148, "100 cities: about 3 × 10^29 trips", 15, CORAL)))


def dot(x, y, label, fill=LW, ink=G):
    return f'<circle cx="{x}" cy="{y}" r="14" fill="{fill}"/>' + bold(x, y + 5, label, 14, ink)


def seg(x1, y1, x2, y2, color=LW, dash=False):
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    d = ' stroke-dasharray="4 4"' if dash else ""
    return (f'<line x1="{x1 + ux * 16:.1f}" y1="{y1 + uy * 16:.1f}" x2="{x2 - ux * 16:.1f}" y2="{y2 - uy * 16:.1f}" '
            f'stroke="{color}" stroke-width="2.5"{d}/>')


s.append(g("fade", t_same, seg(34, 228, 94, 196) + seg(34, 228, 94, 260) + seg(94, 196, 168, 228) + seg(94, 260, 168, 228)
           + dot(34, 228, "0") + dot(94, 196, "1") + dot(94, 260, "2") + dot(168, 228, "3", LIME)
           + txt(168, 186, "both after 2 flights", 13, MUT)))
fan = "".join(seg(168, 228, 244, yy, CORAL, True)
              + f'<circle cx="244" cy="{yy}" r="7" fill="{CORAL}"/>' for yy in (200, 228, 256))
s.append(g("fade", t_onw, fan + bold(350, 224, "same search,", 13, CORAL, anchor="end")
           + bold(350, 242, "done twice", 13, CORAL, anchor="end")))
s.append(caption("Too many trips to try.", t_onw + 1.0))
figs["TripExplosion"] = "\n".join(s)


# ---------- the shortcut: cheapest first, each city once ----------
def arrive_chip(x, y, price, city, used, state="on"):
    fill, ink = {"on": (LW, G), "used": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    return (box(x, y, 82, 44, fill, 8) + bold(x + 41, y + 19, f"${price} city {city}", 13, ink)
            + txt(x + 41, y + 37, f"{used} flight" + ("" if used == 1 else "s"), 12, ink))


WX, WY = 80, 182


def waiting_row(items):
    if not items:
        return txt(WX, WY + 27, "nothing left", 13, MUT, anchor="start")
    return "".join(arrive_chip(WX + i * 90, WY, p, c, u) for i, (p, c, u) in enumerate(sorted(items)))


C = card("What if we always")
t_alw, t_once = at(C, "Always fly on"), at(C, "only once")
u0, u1, u2 = at(C, "City zero goes"), at(C, "then one at ten"), at(C, "then two at twenty")
u3, t_all = at(C, "City three comes"), at(C, "took all three")
k40, k50 = at(C, "The forty"), at(C, "and fifty arrivals", 1)
t_no = at(C, "It says")
rising(t_alw, u0, u1 + 0.2, u2 + 0.2, u3, t_all, k40, k50, t_no, gap=0.35)
use_t = [u0, u1 + 0.3, u2 + 0.3, u3]
skip_t = [k40 + 0.2, k50 + 0.2]
s = [graph()]
s.append(txt(8, WY + 20, "waiting", 13, LW, anchor="start"))
s.append(txt(8, WY + 36, "arrivals", 12, MUT, anchor="start"))
s.append(txt(8, 260, "used", 13, LIME, anchor="start"))
s += [box(WX + i * 66, 240, 58, 30, "none", 8, MID, 1.5, dash=True) for i in range(4)]
waiting = [(0, 0, 0)]
states, times = [waiting_row(waiting)], [None]
over = []
ei = 0
assert [e[0] for e in TRAP] == ["use"] * 4 + ["skip"] * 2
for kind, price, city, used in TRAP:
    waiting.remove((price, city, used))
    if kind == "use":
        t = use_t[ei]
        pushes = [(price + p, b, used + 1) for a, b, p in FLIGHTS if a == city] if used <= K else []
        states.append(waiting_row(waiting))
        times.append(t + 0.35)
        s.append(g("fade", t, node(city, "used")))
        s.append(g("pop", t + 0.1, box(WX + ei * 66, 240, 58, 30, LIME, 8) + bold(WX + ei * 66 + 29, 253, f"city {city}", 12, G)
                   + txt(WX + ei * 66 + 29, 266, f"${price}", 12, G)))
        if pushes:
            waiting += pushes
            states.append(waiting_row(waiting))
            times.append(t + 0.85)
            nxt = [b for _, b, _ in pushes]
            s.append(during(t + 0.6, t + 1.5, "".join(lit_only(city, b) for b in nxt)))
        ei += 1
    else:
        t = skip_t[ei - 4]
        slot = sorted(waiting + [(price, city, used)]).index((price, city, used))
        over.append(during(t - 0.1, t + 0.9, arrive_chip(WX + slot * 90, WY, price, city, used, "bad")
                           + bold(WX + slot * 90 + 41, WY - 6, "skip ✗", 13, CORAL)))
        states.append(waiting_row(waiting))
        times.append(t + 1.2)
        ei += 1
assert not waiting
assert all(b - a >= 0.34 for a, b in zip(times[1:], times[2:])), times
s.append(staged(states, times))
s += over
s.append(g("fade", t_all, ring(3, CORAL) + bold(258, 172, "no flights left", 13, CORAL, anchor="start")))
s.append(g("pop", t_no, box(238, 278 - 82, 0, 0, "none") + box(80, 176, 262, 56, CORAL, 12) + bold(211, 201, "answer: -1", 20, INK)
           + txt(211, 222, "wrong: a 50 trip exists", 14, INK)))
figs["CheapestTrap"] = "\n".join(s)

# ---------- why it fails ----------
C = card("It threw away")
t_low, t_out_ = at(C, "kept only"), at(C, "out of flights")
t_dear, t_dj = at(C, "dearer ones"), at(C, "With no stop limit")
t_name, t_lim = at(C, "it is called"), at(C, "With a limit")
t_cnt = at(C, "We must also")
rising(t_low, t_out_, t_dear, t_dj, t_name, t_lim, t_cnt)
s = [txt(180, 20, "two arrivals at city 3", 14, MUT)]
s.append(g("up", t_low, box(8, 32, 168, 88, P, 12) + bold(92, 62, "$30", 22, LW) + pips(75, 82, 3)
           + txt(92, 108, "3 flights used", 13, MUT)))
s.append(g("fade", t_out_, box(8, 32, 168, 88, "none", 12, CORAL, 3) + bold(92, 142, "stuck at city 3 ✗", 14, CORAL)))
s.append(g("up", t_dear, box(184, 32, 168, 88, P, 12, LIME) + bold(268, 62, "$40", 22, LIME) + pips(251, 82, 2)
           + txt(268, 108, "1 flight to spare", 13, MUT) + bold(268, 142, "→ city 4 for 50 ✓", 14, LIME)))
s.append(g("up", t_dj, box(8, 160, 344, 54, P, 12) + txt(180, 182, "no stop limit: cheapest first works", 14, LW)))
s.append(g("fade", t_name, bold(180, 204, "Dijkstra's algorithm", 14, LIME)))
s.append(g("up", t_lim, box(8, 222, 344, 66, P, 12, CORAL) + txt(180, 246, "with a limit, a price is not enough", 14, LW)))
s.append(g("fade", t_cnt, bold(180, 274, "count the flights too", 17, LIME)))
figs["PriceForgets"] = "\n".join(s)

# ---------- the price rows ----------
CX0, CW_, CG_ = 90, 46, 6


def cx(i):
    return CX0 + i * (CW_ + CG_)


def cell(i, y, v, state="on", h=28):
    fill, ink, stroke = {"on": (LW, G, None), "hit": (LIME, G, None), "bad": (CORAL, INK, None),
                         "off": (MID, MUT, None), "panel": (P, LW, MID)}[state]
    return (box(cx(i), y, CW_, h, fill, 6, stroke, 1.5)
            + f'<text x="{cx(i) + CW_ / 2:g}" y="{y + h / 2 + 5.8:g}" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{ink}">{v}</text>')


def vcell(i, y, v, state=None, h=28):
    return cell(i, y, show(v), state or ("off" if v == float("inf") else "on"), h)


def city_header(y):
    return txt(8, y, "city", 13, MUT, anchor="start") + "".join(bold(cx(i) + CW_ / 2, y, str(i), 14, MUT) for i in range(N))


C = card("Allow one more")
r1, r2, r3 = at(C, "with at most one"), at(C, "with at most two"), at(C, "then at most three")
t_build, t_bf, t_dp = at(C, "Each round builds"), at(C, "Bellman Ford"), at(C, "dynamic programming")
rising(r1, r2, r3, t_build, t_bf, t_dp)
s = [city_header(30), g("fade", 0.3, txt(8, 62, "0 flights", 13, LW, anchor="start")
                        + "".join(vcell(i, 42, v) for i, v in enumerate(ROWS[0])))]
for k, t in enumerate([r1, r2, r3], 1):
    y = 42 + k * 38
    s.append(g("up", t, txt(8, y + 20, f"at most {k}", 13, LW, anchor="start")
               + "".join(cell(i, y, "?", "panel") for i in range(N))))
for k, t in enumerate([r1, r2, r3], 1):
    s.append(g("fade", t_build + 0.45 * (k - 1),
               f'<path d="M84 {42 + k * 38 - 16} L84 {42 + k * 38 + 6}" stroke="{LIME}" stroke-width="2.5"/>'
               f'<path d="M84 {42 + k * 38 + 11} L80 {42 + k * 38 + 3} L88 {42 + k * 38 + 3} Z" fill="{LIME}"/>'))
s.append(g("up", t_bf, box(8, 200, 168, 62, LIME, 12) + bold(92, 227, "Bellman-Ford", 16, G) + txt(92, 249, "one round per flight", 13, G)))
s.append(g("up", t_dp, box(184, 200, 168, 62, P, 12) + bold(268, 227, "dynamic programming", 13, LW) + txt(268, 249, "Coding Patterns 24", 13, MUT)))
figs["RoundByRound"] = "\n".join(s)

# ---------- why it works ----------
C = card("A round only needs")
t_take = at(C, "Take the cheapest")
t_either, t_third = at(C, "Either it needs"), at(C, "Or its third")
t_part = at(C, "The part before")
rising(t_take, t_either, t_third, t_part)
s = [city_header(26), txt(8, 56, "at most 2", 13, LW, anchor="start")]
s += [vcell(i, 36, v) for i, v in enumerate(ROWS[2])]
s.append(txt(8, 254, "at most 3", 13, LW, anchor="start"))
s.append(cell(4, 234, "?", "panel"))
s.append(g("fade", t_take, f'<rect x="{cx(4) - 4}" y="230" width="{CW_ + 8}" height="36" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
# keep
s.append(g("fade", t_either, vcell(4, 36, 60, "hit")
           + f'<path d="M{cx(4) + 23} 66 L{cx(4) + 23} 222" stroke="{LW}" stroke-width="2.5" stroke-dasharray="6 4"/>'
           f'<path d="M{cx(4) + 23} 230 L{cx(4) + 18} 220 L{cx(4) + 28} 220 Z" fill="{LW}"/>'))
# one more flight from city 3
s.append(g("fade", t_third, f'<path d="M{cx(3) + 23} 66 Q{cx(3) + 24} 190 {cx(4) - 2} 236" fill="none" stroke="{LIME}" stroke-width="3"/>'
           f'<path d="M{cx(4) + 3} 240 L{cx(4) - 10} 236 L{cx(4) - 2} 227 Z" fill="{LIME}"/>'
           + box(cx(3) - 2, 136, 50, 26, G, 6, LIME, 2) + bold(cx(3) + 23, 154, "+10", 15, LIME)))
s.append(g("fade", t_part, vcell(3, 36, 40, "hit")))
s.append(g("up", t_part + 1.0, box(8, 112, 190, 92, P, 12) + txt(103, 134, "two choices", 13, MUT)
           + bold(103, 160, "keep:  60", 16, LW) + bold(103, 188, "40 + 10 = 50", 16, LIME)))
s.append(g("fade", t_part + 2.0, cell(4, 234, "50", "hit")))
s.append(caption("The smaller one wins: 50.", t_part + 2.3, y=290))
figs["LastFlight"] = "\n".join(s)


# ---------- the three rounds ----------
OY, NY_ = 190, 244


def flight_link(a, b, color):
    """An arrow from the old row's city a down to the new row's city b."""
    x1, x2 = cx(a) + CW_ / 2, cx(b) + CW_ / 2
    y1, y2 = OY + 28, NY_
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    hx, hy = x2 - ux * 9, y2 - uy * 9
    px, py = -uy * 5, ux * 5
    return (f'<path d="M{x1:.1f} {y1:.1f} L{hx:.1f} {hy:.1f}" stroke="{color}" stroke-width="3" fill="none"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z" fill="{color}"/>')


def round_card(r, events, copy_t, old_name, new_name):
    """events: (a, b, time) for each write of round r, in flight order."""
    old, new = ROWS[r - 1], ROWS[r]
    assert [(a, b) for a, b, _ in events] == [(a, b) for a, b, _ in STEPS[r - 1]], (r, events)
    out = [graph(), city_header(183),
           txt(8, OY + 19, old_name, 13, MUT, anchor="start"),
           txt(8, NY_ + 19, new_name, 13, LIME, anchor="start")]
    out += [vcell(i, OY, v) for i, v in enumerate(old)]
    out.append(g("out", copy_t, "".join(box(cx(i), NY_, CW_, 28, "none", 6, MID, 1.5, dash=True) for i in range(N))))
    # the new row starts as a copy of the old one
    out.append(g("fade", copy_t, "".join(vcell(i, NY_, v) for i, v in enumerate(old))))
    for k, ((a, b, t), (_, _, val)) in enumerate(zip(events, STEPS[r - 1])):
        nxt = events[k + 1][2] if k + 1 < len(events) else None
        end = nxt - 0.35 if nxt else t + 2.4
        out.append(during(t - 0.1, end, lit(a, b)))
        out.append(during(t, end, f'<rect x="{cx(a) - 3}" y="{OY - 3}" width="{CW_ + 6}" height="34" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
                          + flight_link(a, b, LIME)))
        out.append(g("pop", t + 0.45, vcell(b, NY_, val, "hit")))
    return out


C = card("Round one allows")
t_before, t_copy, t_try = at(C, "Before any flight"), at(C, "Copy that row"), at(C, "try all six")
e1, e3, t_oth = at(C, "Zero to one"), at(C, "Zero to three"), at(C, "The other flights")
rising(t_before, t_copy, t_try, e1, e3, t_oth, gap=0.5)
s = round_card(1, [(0, 1, e1), (0, 3, e3)], t_copy, "0 flights", "1 flight")
others = [(a, b) for a, b, _ in FLIGHTS if a != 0]
assert others == [(1, 2), (2, 3), (3, 4), (1, 3)] and all(ROWS[0][a] == float("inf") for a, _ in others)
s.append(g("fade", t_oth, "".join(arrow(a, b, CORAL, 3, True) + price_tag(a, b, CORAL, CORAL) for a, b in others)
           + "".join(node(n) for n in range(N)) + bold(180, 22, "no price to start from", 14, CORAL)))
figs["RoundOne"] = "\n".join(s)

C = card("Round two allows")
t_read = at(C, "Now read from")
a12, a34, a13 = at(C, "One to two"), at(C, "Three to four"), at(C, "One to three")
t_next = at(C, "cannot use")
rising(t_read, a12, a34, a13, t_next, gap=0.8)
s = round_card(2, [(1, 2, a12), (3, 4, a34), (1, 3, a13)], t_read, "1 flight", "2 flights")
s.append(g("fade", t_next, bold(180, 22, "city 4 used the old 50, not 40", 14, LIME)))
s.append(g("pop", t_next, f'<rect x="{cx(4) - 3}" y="{NY_ - 3}" width="{CW_ + 6}" height="34" rx="8" fill="none" stroke="{LW}" stroke-width="2.5"/>'))
figs["RoundTwo"] = "\n".join(s)

C = card("Round three allows")
t_read = at(C, "Read from round")
b23, b34 = at(C, "Two to three"), at(C, "Three to four")
t_third, t_ans, t_late = at(C, "That was our"), at(C, "City four costs"), at(C, "came too late")
rising(t_read, b23, b34, t_third, t_ans, t_late, gap=0.8)
s = round_card(3, [(2, 3, b23), (3, 4, b34)], t_read, "2 flights", "3 flights")
s.append(g("fade", t_third, bold(180, 22, "3 flights used: stop", 14, MUT)))
s.append(g("fade", t_ans, lit(0, 1) + lit(1, 3) + lit(3, 4)))
s.append(g("pop", t_ans, f'<rect x="{cx(4) - 4}" y="{NY_ - 4}" width="{CW_ + 8}" height="36" rx="9" fill="none" stroke="{LW}" stroke-width="3"/>'))
s.append(caption("Answer: 50", t_ans + 0.3, y=292, fs=16))
figs["RoundThree"] = "\n".join(s)

# ---------- watch out: one row ----------
C = card("Read the old row")
t_one, t_here = at(C, "update a single row"), at(C, "Here round one")
chain = rising(*[at(C, "zero one two three four", i) for i in (1, 2, 3, 4)], gap=0.2)
t_say, t_four, t_cp, t_old = at(C, "say forty"), at(C, "four flights in"), at(C, "copy the row"), at(C, "read only from")
rising(t_one, t_here, chain[0], chain[-1], t_say + 0.3, t_four, t_cp, t_old, gap=0.1)
s = [g("fade", t_one, bold(8, 20, "one row, updated in place", 14, CORAL, anchor="start")), city_header(42)]
s.append(txt(8, 90, "round 1", 13, LW, anchor="start"))
inf = float("inf")
s.append(cell(0, 71, 0))
for i, t in zip(range(1, 5), chain):
    s.append(g("out", t + 0.1, vcell(i, 71, inf)))
    s.append(g("pop", t + 0.3, vcell(i, 71, 10 * i, "bad")))
    x1, x2 = cx(i - 1) + 23, cx(i) + 23
    s.append(g("fade", t, f'<path d="M{x1} 70 Q{(x1 + x2) / 2:g} 46 {x2 - 4} 66" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
               f'<path d="M{x2} 70 L{x2 - 10} 66 L{x2 - 3} 59 Z" fill="{CORAL}"/>'))
s.append(g("fade", t_four, bold(215, 124, "4 flights in 1 round ✗", 15, CORAL)))
s.append(g("fade", t_cp - 0.2, f'<line x1="8" y1="140" x2="352" y2="140" stroke="{MID}" stroke-width="2"/>'))
s.append(g("up", t_cp, bold(8, 164, "copy, then read the copy", 14, LIME, anchor="start")
           + txt(8, 194, "old", 13, MUT, anchor="start") + "".join(vcell(i, 175, v) for i, v in enumerate(ROWS[0]))
           + txt(8, 252, "new", 13, LIME, anchor="start") + "".join(vcell(i, 233, v) for i, v in enumerate(ROWS[0]))))
def copy_link(a, b):
    x1, y1, x2, y2 = cx(a) + CW_ / 2, 203, cx(b) + CW_ / 2, 233
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    hx, hy = x2 - ux * 9, y2 - uy * 9
    px, py = -uy * 5, ux * 5
    return (f'<path d="M{x1:.1f} {y1:.1f} L{hx:.1f} {hy:.1f}" stroke="{LIME}" stroke-width="3" fill="none"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z" fill="{LIME}"/>')


assert [(a, b) for a, b, _ in STEPS[0]] == [(0, 1), (0, 3)]
s.append(g("fade", t_old, copy_link(0, 1) + copy_link(0, 3) + vcell(1, 233, 10, "hit") + vcell(3, 233, 50, "hit")))
s.append(caption("Each round: one flight only ✓", t_old + 0.5, y=288))
figs["CopyTheRow"] = "\n".join(s)

# ---------- the code, from solution.py ----------
SRC_TEXT = open(os.path.join(HERE, "solution.py")).read().split("\n")
first = SRC_TEXT.index("def cheapest(n, flights, src, dst, k):")
last = SRC_TEXT.index("    return cost[dst]", first)
assert "from math import inf" in SRC_TEXT
CODE = ["from math import inf"] + SRC_TEXT[first:last + 1]
assert len(CODE) == 13, CODE
KW = {"def", "for", "in", "if", "return"}


def code_window(lines, y0=4, fs=13, lh=19, d0=0.2):
    h = 44 + (len(lines) - 1) * lh + 14
    assert y0 + h <= 294, ("code window too tall", y0 + h)
    out = [box(8, y0, 344, h, P, 12, MID),
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, line in enumerate(lines):
        level, text = (len(line) - len(line.lstrip())) // 4, line.strip()
        y, x = y0 + 40 + i * lh, 20 + 16 * level
        assert x + 7.85 * len(text) <= 348, ("code line too wide", text)
        spans = []
        for p in re.split(r"(\s+)", text):
            c = LIME if p in KW else LW
            if spans and spans[-1][1] == c:
                spans[-1] = (spans[-1][0] + p, c)
            elif p:
                spans.append((p, c))
        body = "".join(f'<tspan fill="{c}">{esc(p)}</tspan>' for p, c in spans)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{x}" y="{y}" font-size="{fs}" fill="{LW}" xml:space="preserve">{body}</text>')
    return "\n".join(out)


C = card("One fresh row")
m = [at(C, "Start every price"), at(C, "Loop once"), at(C, "Copy the row"), at(C, "then try every"),
     at(C, "reading the old"), at(C, "If the goal")]
rising(*m, gap=0.5)
s = [code_window(CODE)]


def mark(i, n_lines=1):
    return box(14, 4 + 40 + i * 19 - 14, 332, 19 * n_lines, "none", 4, LIME, 2)


for k, (i, count) in enumerate([(2, 2), (4, 1), (5, 1), (6, 1), (7, 2), (10, 3)]):
    s.append(span(m[k], m[k + 1] - 0.3 if k + 1 < len(m) else None, mark(i, count)))
assert CODE[2].strip() == "cost = [inf] * n" and CODE[4].strip().startswith("for _ in range(k + 1)")
assert CODE[5].strip() == "new = cost[:]" and CODE[6].strip().startswith("for a, b, price")
assert CODE[7].strip().startswith("if cost[a] + price") and CODE[10].strip() == "if cost[dst] == inf:"
figs["Code"] = "\n".join(s)

# ---------- the cost ----------
C = card("Under half a million")
t_each, t_lim = at(C, "Each round checks"), at(C, "At the limits")
t_half, t_trips, t_rows = at(C, "under half a million checks", nth=2), at(C, "instead of more"), at(C, "just two rows")
rising(t_each, t_lim, t_half, t_trips, t_rows)
s = [bold(180, 22, "work at the limits", 15, LW)]
s.append(g("fade", t_each, txt(180, 46, "each round: every flight once", 13, MUT)))
s.append(g("up", t_lim, box(8, 56, 344, 36, P, 10) + bold(180, 80, "100 rounds × 4,950 flights", 16, LW)))
s.append(g("fade", t_half, txt(8, 120, "round by round", 13, MUT, anchor="start")))
s.append(g("grow", t_half + 0.1, box(8, 128, 2, 24, LIME, 0)))
s.append(bold(20, 146, "495,000 checks", 17, LIME, anchor="start", cls="fade", d=t_half + 0.3))
s.append(g("fade", t_trips, txt(8, 182, "every trip", 13, MUT, anchor="start")))
s.append(g("grow", t_trips + 0.1, box(8, 190, 344, 24, CORAL, 4)))
s.append(bold(352, 236, "about 3 × 10^29 trips", 15, CORAL, anchor="end", cls="fade", d=t_trips + 0.8))
s.append(g("up", t_rows, box(8, 248, 344, 40, P, 10, LIME) + bold(180, 273, "memory: just two rows of prices", 15, LW)))
figs["Cost"] = "\n".join(s)

# ---------- write ----------
want = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


assert {pascal(f) for f in want} == set(figs), ({pascal(f) for f in want} ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body and 'id="' not in body, name
    for tag in re.findall(r"<[a-z][^>]*>", body):
        assert tag.count(' class="') <= 1 and tag.count(' style="') <= 1, (name, tag)
    for fs in re.findall(r'font-size="([\d.]+)"', body):
        assert float(fs) >= 12, (name, fs)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from the manifest)" if WORDS else "(estimated timings)")
