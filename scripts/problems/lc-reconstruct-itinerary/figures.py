"""Generate the lc-reconstruct-itinerary short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-reconstruct-itinerary/figures.py src/components/shorts/figures/lc-reconstruct-itinerary
Walk timings come from public/shorts/lc-reconstruct-itinerary/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import itertools, json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (TICKETS, always_first, every_trip, find_itinerary, flights_tried, in_and_out, one_way_flights,  # noqa: E402
                      one_way_pile, order_trace, sort_tickets, trail_trace, write_on_arrival)

OUT = sys.argv[1]
SLUG = "lc-reconstruct-itinerary"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
WHITE = "#fff"

# ---------- the example and everything the figures claim about it ----------
ANSWER = find_itinerary(TICKETS)
assert ANSWER == "JFK AMS CAI DEL JFK DEL CAI AMS".split()
TRIPS = [list(t) for t in every_trip(TICKETS)]
assert len(TRIPS) == 4 and TRIPS[0] == ANSWER and [t[1] for t in TRIPS] == ["AMS", "DEL", "DEL", "DEL"]
OTHER = "JFK DEL JFK AMS CAI DEL CAI AMS".split()
assert OTHER in TRIPS
STUCK, LEFT = always_first(TICKETS)
assert STUCK == ["JFK", "AMS", "CAI", "AMS"] and len(LEFT) == 4
GAPS = in_and_out(TICKETS)
FEW, MANY = one_way_flights(3), one_way_flights(10)
assert (FEW, MANY) == (40, 19728224) and len(one_way_pile(10)) == 23

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
TITLES = {}   # title -> 1-based card number (cover is 1)
DISPLAY = {}  # card number -> displayed text (title and body)
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()).replace("'", "") for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}, False
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
    return out, True


TIMED, NARRATED = load_words()
if NARRATED:
    missing = [n for n in DISPLAY if n not in TIMED]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = TIMED.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    ws = TIMED.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    return ws[-1][1]


# ---------- helpers (from the two-pointers, island and knapsack templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    extra = ' font-weight="600"' + (' class="code"' if code else "")
    return txt(x, y, s, fs, fill, anchor, extra, cls, d)


def caption(text, d, y=284, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def flash(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk(inner, hops):
    """hops: (delay, dx, dy) in time order, each the offset before that hop; inner is drawn at the last position."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", weight="600", code=False):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        if not v:
            continue
        f = final_fill if (last and final_fill) else fill
        cls = "fade code" if code else "fade"
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = g("out", times[k + 1] - 0.32, el)
        parts.append(el)
    return "\n".join(parts)


def status_panel(y, texts, times, final_fill=LIME, d0=0.2, h=44, fs=15):
    return (f'<rect class="fade" style="--d:{d0:.2f}s" x="16" y="{y}" width="328" height="{h}" rx="12" fill="{P}"/>\n'
            + swap_text(180, y + h / 2 + fs * 0.36, texts, times, fs=fs, final_fill=final_fill))


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def tri(cx, cy, direction, color=LIME, r=6):
    pts = {"up": [(cx, cy - r), (cx - r, cy + r * 0.6), (cx + r, cy + r * 0.6)],
           "down": [(cx, cy + r), (cx - r, cy - r * 0.6), (cx + r, cy - r * 0.6)],
           "left": [(cx - r, cy), (cx + r * 0.6, cy - r), (cx + r * 0.6, cy + r)],
           "right": [(cx + r, cy), (cx - r * 0.6, cy - r), (cx - r * 0.6, cy + r)]}[direction]
    return f'<path d="M{pts[0][0]:g} {pts[0][1]:g} L{pts[1][0]:g} {pts[1][1]:g} L{pts[2][0]:g} {pts[2][1]:g} Z" fill="{color}"/>'


def cross(cx, cy, r=9, d=0.0, cls="pop"):
    return g(cls, d, f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{CORAL}"/>'
             f'<path d="M{cx - r / 2.4:g} {cy - r / 2.4:g} L{cx + r / 2.4:g} {cy + r / 2.4:g} M{cx + r / 2.4:g} {cy - r / 2.4:g} L{cx - r / 2.4:g} {cy + r / 2.4:g}" '
             f'stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    hl_d = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * 7.85 <= 346, (ind, parts)
        if i in hl:
            t_hl = hl_d[hl.index(i)] if isinstance(hl_d, (list, tuple)) else hl_d
            out.append(f'<rect class="fade" style="--d:{t_hl:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        if not parts:
            continue
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "while"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and (tok.isspace() or parts[-1][1] == col):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, col))
    return parts


def source_lines(func):
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    CODE_SHOWN.extend(body)
    return body, [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


def line(p1, p2, color=MID, w=3):
    return f'<path d="M{p1[0]:g} {p1[1]:g} L{p2[0]:g} {p2[1]:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def box(x, y, w, h, stroke=None, fill=P):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="12" fill="{fill}"{s}/>'


# ---------- airports, flights and the strip of stops ----------
CITY = {"JFK": "New York", "AMS": "Amsterdam", "CAI": "Cairo", "DEL": "Delhi", "ZRH": "Zurich"}
INKS = {"off": (P, LW, MID), "wait": (LIME, G, LIME), "done": (LW, G, LW), "bad": (CORAL, INK, CORAL), "ghost": (G, MUT, MID)}
MAPX, MAPY = (58, 302), (44, 142)
POS = {"JFK": (MAPX[0], MAPY[0]), "AMS": (MAPX[1], MAPY[0]), "CAI": (MAPX[1], MAPY[1]), "DEL": (MAPX[0], MAPY[1])}
NW, NH = 54, 32      # an airport on the map
SW, SH = 38, 27      # a stop in a strip
PLANE = "M11 0 L8 -2 L3 -2 L-3 -9 L-6 -9 L-3 -2 L-7 -2 L-9 -5 L-11 -5 L-10 0 L-11 5 L-9 5 L-7 2 L-3 2 L-6 9 L-3 9 L3 2 L8 2 Z"


def pill(word, cx, cy, state="off", w=NW, h=NH, fs=16):
    fill, ink, stroke = INKS[state]
    dash = ' stroke-dasharray="4 4"' if state == "ghost" else ""
    return (f'<rect x="{cx - w / 2:g}" y="{cy - h / 2:g}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="2"{dash}/>'
            + bold(cx, cy + fs * 0.35, word, fs, ink, code=True))


def stop(word, cx, cy, state="done"):
    return pill(word, cx, cy, state, SW, SH, 14)


def sx(k):
    """Centre of stop k in a strip of eight."""
    return 180 + (k - 3.5) * 42.5


def slots(y, n=8):
    return "".join(f'<rect x="{sx(k) - SW / 2:g}" y="{y - SH / 2:g}" width="{SW}" height="{SH}" rx="7" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 4"/>' for k in range(n))


def halo(cx, cy, color=WHITE, w=NW, h=NH, sw=3):
    return f'<rect x="{cx - w / 2 - 5:g}" y="{cy - h / 2 - 5:g}" width="{w + 10}" height="{h + 10}" rx="11" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def cursor(points, times, color=WHITE):
    """A halo that starts on points[0] and arrives at points[k] at times[k-1]."""
    return walk(halo(*points[-1], color), [(times[k - 1], points[k - 1][0] - points[k][0], points[k - 1][1] - points[k][1])
                                          for k in range(1, len(points))])


def lane(a, b, pos=POS, both=None, nw=NW, nh=NH, off=10, gap=5):
    """Start and end of the flight a to b, keeping to its right when a flight goes the other way too."""
    (x1, y1), (x2, y2) = pos[a], pos[b]
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    both = (b, a) in TICKETS if both is None else both
    ox, oy = (-uy * off, ux * off) if both else (0, 0)
    cut = min((nw / 2) / abs(ux) if abs(ux) > 1e-6 else 1e9, (nh / 2) / abs(uy) if abs(uy) > 1e-6 else 1e9) + gap
    return (x1 + ox + ux * cut, y1 + oy + uy * cut, x2 + ox - ux * cut, y2 + oy - uy * cut)


def flight(a, b, color=LW, w=2.6, d=None, head=9, **kw):
    """The arrow for a ticket. With d, it draws itself from that time."""
    x1, y1, x2, y2 = lane(a, b, **kw)
    if d is None:
        return arrow(x1, y1, x2, y2, color, w, head)
    ang = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(ang), y2 - head * math.sin(ang)
    px, py = -math.sin(ang) * head * 0.6, math.cos(ang) * head * 0.6
    tip = f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>'
    return g("fade", d, f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:.1f} {y1:.1f} L{bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}"/>') + g("fade", d + 0.3, tip)


def plane(a, b, t, **kw):
    """A plane that flies a ticket at time t, then is gone."""
    x1, y1, x2, y2 = lane(a, b, **kw)
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    body = (f'<g transform="translate({x2 - 8 * math.cos(math.radians(ang)):.1f} {y2 - 8 * math.sin(math.radians(ang)):.1f}) rotate({ang:.1f})">'
            f'<path d="{PLANE}" fill="{WHITE}" stroke="{G}" stroke-width="1.2" stroke-linejoin="round"/></g>')
    return g("out", t + 0.55, g("fade", max(0, t - 0.4), f'<g class="move" style="--d:{t:.2f}s;--dx:{x1 - x2:.1f}px;--dy:{y1 - y2:.1f}px">{body}</g>'))


def names(which=("JFK", "AMS", "CAI", "DEL")):
    return "".join(txt(POS[a][0], POS[a][1] + (-27 if a in ("JFK", "AMS") else 34), CITY[a], 13, MUT) for a in which)


def airports(state="off"):
    return "".join(pill(a, *POS[a], state) for a in POS)


def journey(flights, start="JFK", dim=True):
    """flights: (time, from, to). Unused tickets are light; a flown one is lime, then dim when dim is set.
    Returns the arrows (to put under the airports) and the planes (to put on top)."""
    under, over = [], []
    when = {(a, b): t for t, a, b in flights}
    for a, b in TICKETS:
        under.append(flight(a, b, MID))
        if (a, b) in when:
            t = when[a, b]
            under.append(g("out", t, flight(a, b)))
            hot = flight(a, b, LIME, 4, d=t)
            under.append(g("out", t + 0.9, hot) if dim else hot)
            over.append(plane(a, b, t))
        else:
            under.append(flight(a, b))
    return "".join(under), "".join(over)


def middle(values, times, colors=None, y=98, fs=15):
    """Words in the middle of the map, one after another. A value may hold two lines, split by a bar."""
    out = []
    for k, (v, t) in enumerate(zip(values, times)):
        if not v:
            continue
        ls = v.split("|")
        col = colors[k] if colors else LW
        y0 = y - (len(ls) - 1) * 9
        el = g("fade", t, "".join(bold(180, y0 + 18 * i, l, fs, col) for i, l in enumerate(ls)))
        out.append(el if k == len(values) - 1 else g("out", times[k + 1] - 0.3, el))
    return "".join(out)


figs = {}

# ============================================================ Cover
def ticket(a, b, cx, cy, rot=0, w=100, h=38, fs=16):
    return (f'<g transform="translate({cx:g} {cy:g}) rotate({rot})"><rect x="{-w / 2:g}" y="{-h / 2:g}" width="{w}" height="{h}" rx="7" fill="{LW}"/>'
            f'<circle cx="{-w / 2:g}" cy="0" r="5" fill="{G}"/><circle cx="{w / 2:g}" cy="0" r="5" fill="{G}"/>'
            + bold(-26, fs * 0.35, a, fs, G, code=True) + bold(26, fs * 0.35, b, fs, G, code=True)
            + f'<path d="{PLANE}" fill="{G}" transform="scale(.7)"/></g>')


spots = [(62, 32, -5), (178, 28, 3), (294, 34, -4), (118, 78, 4), (238, 80, -3), (62, 122, 3), (298, 122, 5)]
cov = [g("up", 0.1 + 0.12 * k, ticket(a, b, *spots[k])) for k, (a, b) in enumerate(TICKETS)]
cov.append(g("pop", 1.2, arrow(180, 112, 180, 158, LIME, 5, 15)))
for k, a in enumerate(ANSWER):
    x, y = 45 + 90 * (k % 4), 192 + 62 * (k // 4)
    if k % 4:
        cov.append(g("fade", 1.4 + 0.14 * k, arrow(x - 57, y, x - 33, y, LIME, 3, 8)))
    cov.append(g("pop", 1.4 + 0.14 * k, pill(a, x, y, "wait", 58, 38, 19)))
figs["Cover"] = "\n".join(cov)

# ============================================================ Card: put the tickets back in order
C = card("Put the tickets")
t_each, t_seven, t_starts, t_every = at(C, "each ticket is"), at(C, "here are seven"), at(C, "the trip starts"), at(C, "and must use")
t_city = {"JFK": at(C, "between JFK", 1), "AMS": at(C, "JFK Amsterdam Cairo", 1), "CAI": at(C, "JFK Amsterdam Cairo", 2), "DEL": at(C, "Cairo and Delhi", 2)}
t0 = at(C, "delhi jfk amsterdam cairo")
T = [t0] + [at(C, "delhi jfk amsterdam cairo delhi cairo amsterdam", k) for k in range(1, 7)]
assert T == sorted(T)
o = [names()]
for k, (a, b) in enumerate(TICKETS):
    o.append(flight(a, b, LW, d=t_seven + 0.28 * k))
for t, a, b in zip(T, OTHER, OTHER[1:]):
    o.append(flight(a, b, LIME, 4.5, d=t))
for a in POS:
    o.append(pill(a, *POS[a]) + g("out", t_city[a] + 1.0, g("pop", t_city[a], pill(a, *POS[a], "done"))))
o.append(flash(cursor([POS[a] for a in OTHER], T), t_starts))
o += [plane(a, b, t) for t, a, b in zip(T, OTHER, OTHER[1:])]
o.append(middle(["7 tickets", "use every ticket|exactly once", "all 7 used"], [t_seven, t_every, T[-1] + 0.6], [LW, LW, LIME]))
Y = 226
o.append(g("fade", t_starts, slots(Y)))
for k, a in enumerate(OTHER):
    o.append(g("pop", T[k - 1] + 0.25 if k else t_starts + 0.3, stop(a, sx(k), Y, "done")))
o.append(caption("Seven flights make eight stops.", T[-1] + 0.6, y=276))
figs["TheTickets"] = "\n".join(o)

# ============================================================ Card: the alphabet decides
C = card("If many trips")
t_four, t_cmp, t_jfk, t_one, t_three, t_a, t_ret = (at(C, "four different trips"), at(C, "compare them"), at(C, "all four start"), at(C, "one goes to"),
                                                    at(C, "three go to"), at(C, "amsterdam comes before"), at(C, "that is the one"))
t_win = at(C, "so that trip")
ys = [44, 92, 140, 188]
o = []
for r, trip in enumerate(TRIPS):
    row = "".join(stop(a, sx(k), ys[r], "off") for k, a in enumerate(trip))
    row += g("pop", t_jfk + 0.1 * r, stop("JFK", sx(0), ys[r], "done"))
    row += g("pop", t_one if r == 0 else t_three + 0.12 * r, stop(trip[1], sx(1), ys[r], "wait" if r == 0 else "bad"))
    row = g("up", 0.3 + 0.25 * r, row)
    o.append(row if r == 0 else g("gone", t_win, row))
o.append("".join(g("pop", t_win + 0.3 + 0.07 * k, stop(a, sx(k), ys[0], "wait")) for k, a in enumerate(ANSWER)))
col = f'<rect x="{sx(1) - 25:g}" y="22" width="50" height="188" rx="12" fill="none" stroke="{WHITE}" stroke-width="2.5"/>'
o.append(g("out", t_ret, g("fade", t_cmp, f'<g class="move" style="--d:{at(C, "next one goes") - 0.1:.2f}s;--dx:-42.5px">{col}</g>')))
o.append(txt(sx(0) - 19, 18, "stop 1, stop 2, and so on", 13, MUT, anchor="start", cls="fade", d=t_cmp))
o.append(g("pop", t_a, bold(180, 250, "AMS < DEL", 26, LIME, code=True)))
o.append(txt(180, 278, "the first place they differ decides", 14, MUT, cls="fade", d=t_a + 0.4))
figs["AlphabetDecides"] = "\n".join(o)

# ============================================================ Card: the rules
C = card("At least one trip")
t_300, t_prom, t_twice, t_fly2, t_left, t_no = (at(C, "three hundred tickets"), at(C, "you are promised"), at(C, "the same flight"), at(C, "fly it twice"),
                                                at(C, "a trip that leaves"), at(C, "does not count"))
o = [g("up", 0.2, box(12, 10, 336, 84))]
dots = "".join(f"M{28 + 5.6 * c:.1f} {24 + 8.4 * r:.1f} h3.6 " for r in range(6) for c in range(25))
dots2 = "".join(f"M{28 + 5.6 * c:.1f} {24 + 8.4 * r:.1f} h3.6 " for r in range(6) for c in range(25, 50))
o.append(g("fade", t_300, f'<path d="{dots}" stroke="{LW}" stroke-width="6"/>') + g("fade", t_300 + 0.3, f'<path d="{dots2}" stroke="{LW}" stroke-width="6"/>'))
o.append(txt(330, 86, "300 tickets, and an answer exists", 13, LIME, anchor="end", cls="fade", d=t_prom))
o.append(g("up", 0.35, box(12, 106, 336, 84)))
two = {"JFK": (60, 148), "CAI": (196, 148)}
for i, dy in enumerate((-9, 9)):
    o.append(g("fade", t_twice + 0.4 + 0.3 * i, arrow(93, 148 + dy, 163, 148 + dy, LW, 2.6, 9)))
    o.append(g("fade", t_fly2 + 0.55 * i, arrow(93, 148 + dy, 163, 148 + dy, LIME, 4, 10)))
    pl = f'<g transform="translate(154 {148 + dy})"><path d="{PLANE}" fill="{WHITE}" stroke="{G}" stroke-width="1.2"/></g>'
    o.append(g("out", t_fly2 + 0.55 * i + 0.5, g("fade", t_fly2 + 0.55 * i - 0.3, f'<g class="move" style="--d:{t_fly2 + 0.55 * i:.2f}s;--dx:-62px">{pl}</g>')))
o.append(g("up", t_twice, "".join(pill(a, *two[a]) for a in two)))
o.append(bold(286, 144, "2 tickets", 15, LW, cls="fade", d=t_twice + 0.7) + bold(286, 166, "2 flights", 15, LIME, cls="fade", d=t_fly2 + 0.5))
o.append(g("up", 0.5, box(12, 202, 336, 84)))
for k, a in enumerate(["JFK", "AMS", "CAI"]):
    if k:
        o.append(g("fade", t_left + 0.2 * k, arrow(50 + 56 * (k - 1) + 21, 244, 50 + 56 * k - 21, 244, LW, 2.4, 7)))
    o.append(g("up", t_left + 0.2 * k, stop(a, 50 + 56 * k, 244, "done")))
o.append(g("pop", t_left + 0.9, ticket("CAI", "DEL", 256, 238, 0, 104, 32, 15)) + txt(256, 274, "1 ticket unused", 13, CORAL, cls="fade", d=t_left + 1.1))
o.append(cross(318, 222, 11, t_no))
figs["Rules"] = "\n".join(o)

# ============================================================ Card: always the first name?
C = card("Can you always fly")
T = [at(C, "that is amsterdam", 2), at(C, "then cairo", 1), at(C, "then amsterdam", 1)]
t_try, t_from, t_no, t_four, t_ruin = at(C, "try the first"), at(C, "from jfk"), at(C, "now no ticket"), at(C, "four tickets are"), at(C, "is this trip")
hops = list(zip(T, STUCK, STUCK[1:]))
under, over = journey(hops)
o = [names(), under]
for a, b in LEFT:
    o.append(flight(a, b, CORAL, 4, d=t_four + 0.12 * LEFT.index((a, b))))
o += [airports(), g("pop", t_no, pill("AMS", *POS["AMS"], "bad")), flash(cursor([POS[a] for a in STUCK], T), 0.2), over]
o.append(middle(["", "AMS or DEL?|AMS", "only CAI", "AMS or DEL?|AMS", "stuck", "4 tickets|unused"], [0, t_from, T[1] - 0.35, T[2] - 0.35, t_no, t_four],
                [LW, LW, LW, LW, CORAL, CORAL]))
Y = 226
o.append(slots(Y))
for k, a in enumerate(STUCK):
    o.append(g("pop", T[k - 1] + 0.25 if k else 0.3, stop(a, sx(k), Y, "done")))
o.append(g("pop", t_no, stop("AMS", sx(3), Y, "bad")))
o.append(caption("Three flights, then nowhere to go.", t_no + 0.3, y=276, color=CORAL))
figs["FirstName"] = "\n".join(o)

# ============================================================ Card: where could you get stuck?
C = card("Where could you")
t_cnt, t_cai, t_way, t_del, t_jfk, t_start, t_ams, t_only = (at(C, "count the tickets"), at(C, "cairo has two"), at(C, "each time you land"), at(C, "delhi is the"),
                                                             at(C, "jfk has one"), at(C, "because the trip"), at(C, "amsterdam has two"), at(C, "but only one"))
ROWS = [("CAI", 58), ("DEL", 116), ("JFK", 174), ("AMS", 232)]
o = [bold(64, 22, "tickets in", 14, MUT), bold(296, 22, "tickets out", 14, MUT)]


def mini(a, x, y, color=LW, w=58):
    ink = INK if color == CORAL else G
    return f'<rect x="{x - w / 2:g}" y="{y - 11}" width="{w}" height="22" rx="5" fill="{color}"/>' + bold(x, y + 5, a, 13, ink, code=True)


when = {"CAI": t_cai, "DEL": t_del, "JFK": t_jfk, "AMS": t_ams}
for a, y in ROWS:
    t = when[a]
    ins, outs = sorted(s for s, e in TICKETS if e == a), sorted(e for s, e in TICKETS if s == a)
    assert GAPS[a] == (len(ins), len(outs))
    o.append(g("up", 0.15 + 0.12 * ROWS.index((a, y)), box(10, y - 26, 340, 52)))
    n = min(len(ins), len(outs))
    for j, s in enumerate(ins):
        o.append(g("fade", t_cnt + 0.1 * j, mini(s, 42 + 63 * (len(ins) - 1 - j) if len(ins) > 1 else 105, y, MUT)))
    for j, e in enumerate(outs):
        o.append(g("fade", t_cnt + 0.1 * j, mini(e, 255 + 63 * j, y, MUT)))
    base = t_way if a == "CAI" else t + 0.3
    step = 0.9 if a == "CAI" else 0.35
    for j in range(n):
        x_in = 42 + 63 * (len(ins) - 1 - j) if len(ins) > 1 else 105
        o.append(g("pop", base + step * j, mini(ins[j], x_in, y, LW)))
        o.append(g("pop", base + step * j + step * 0.45, mini(outs[j], 255 + 63 * j, y, LIME)))
    if len(ins) > n:
        o.append(g("pop", t_only, mini(ins[-1], 42, y, CORAL)))
    if len(outs) > n:
        o.append(g("pop", t_start, mini(outs[-1], 255 + 63 * n, y, LIME)))
    o.append(pill(a, 180, y, "off", 56, 32) + g("pop", t, pill(a, 180, y, "bad" if a == "AMS" else "done", 56, 32)))
    o.append(f'<path d="M137 {y} h8 M215 {y} h8" stroke="{MUT}" stroke-width="2"/>')
o.append(caption("One landing in Amsterdam has no way out.", t_only + 0.4, y=284, color=CORAL))
figs["InAndOut"] = "\n".join(o)

# ============================================================ Card: take a flight back
C = card("When stuck, take")
steps = order_trace(TICKETS)
assert len(steps) == 13 and flights_tried(TICKETS) == 10
t_u1, t_u2, t_all = at(C, "so undo the last"), at(C, "undo two flights"), at(C, "all seven are")
tt = [0.1, 0.35, 0.6, t_u1 + 0.2,
      at(C, "next name delhi", 2), at(C, "then cairo then", 1), at(C, "then cairo then amsterdam", 3), t_u2 + 0.1, at(C, "back to delhi"),
      at(C, "and try jfk", 2), at(C, "then delhi cairo amsterdam", 1), at(C, "then delhi cairo amsterdam", 2), at(C, "then delhi cairo amsterdam", 3)]
assert tt == sorted(tt), tt
on, spans, trip, strip, where, halo_t = {}, [], ["JFK"], [], ["JFK"], []
for t, (kind, a, b) in zip(tt, steps):
    if kind == "fly":
        on[a, b] = (t, len(trip))
        trip.append(b)
        where.append(b)
    else:
        t0, k = on.pop((a, b))
        spans.append(((a, b), t0, t, k))
        trip.pop()
        where.append(a)
    halo_t.append(t)
spans += [((tk), t0, None, k) for tk, (t0, k) in on.items()]
assert trip == ANSWER
o = [names(), "".join(flight(a, b) for a, b in TICKETS)]
over = []
Y = 226
strip = [slots(Y), g("fade", 0.0, stop("JFK", sx(0), Y))]
for (a, b), t0, t1, k in sorted(spans, key=lambda s: s[1]):
    hot = flight(a, b, LIME, 4.5, d=t0)
    o.append(hot if t1 is None else g("out", t1, hot))
    p_ = g("pop", t0 + (0.2 if t0 > 1 else 0), stop(b, sx(k), Y))
    strip.append(p_ if t1 is None else g("out", t1, p_))
    if t0 > 1:
        over.append(plane(a, b, t0))
t_s1, t_s2 = at(C, "stuck in amsterdam"), at(C, "stuck again")
for t_a, t_b, k in ((t_s1 + 0.3, tt[3], 3), (t_s2, tt[7], 5)):
    strip.append(g("out", t_b, g("pop", t_a, stop("AMS", sx(k), Y, "bad"))))
    over.insert(0, g("out", t_b, g("fade", t_a, pill("AMS", *POS["AMS"], "bad"))))
o += [airports(), *over[:0]]
o += [x for x in over] + [flash(cursor([POS[a] for a in where], halo_t), 0.0)]
o += strip
o.append(middle(["stuck|4 tickets left", "undo 1 flight", "try DEL next", "stuck|2 tickets left", "undo 2 flights", "try JFK next", "all 7 used"],
                [t_s1 + 0.3, tt[3], tt[4] - 0.4, t_s2, tt[7], tt[9] - 0.4, t_all], [CORAL, LW, LW, CORAL, LW, LW, LIME]))
for k, a in enumerate(ANSWER):
    o.append(g("pop", t_all + 0.06 * k, stop(a, sx(k), Y, "wait")))
o.append(caption("10 flights tried, 3 taken back", t_all + 0.5, y=276))
figs["UndoWalk"] = "\n".join(o)

# ============================================================ Card: some piles make it try every order
C = card("Some piles make")
t_one, t_three, t_zrh, t_six, t_ten, t_mil = (at(C, "is one way"), at(C, "three round trips"), at(C, "the trip to zurich"), at(C, "all six orders"),
                                              at(C, "with ten round"), at(C, "almost twenty million"))
fp = {"ZRH": (46, 26), "JFK": (46, 112), "AMS": (186, 112), "BER": (314, 22), "BKK": (314, 68), "BOM": (314, 114)}
kw = dict(pos=fp, nw=50, nh=28, off=6, gap=4)
o = [flight("JFK", "AMS", CORAL, 4, d=t_one - 0.5, both=False, **kw), flight("JFK", "ZRH", LW, both=True, **kw), flight("ZRH", "JFK", LW, both=True, **kw)]
o.append(flight("JFK", "ZRH", LIME, 4, d=t_zrh, both=True, **kw) + flight("ZRH", "JFK", LIME, 4, d=t_zrh + 0.5, both=True, **kw))
o.append(txt(116, 102, "one way", 13, CORAL, cls="fade", d=t_one))
for k, b in enumerate(("BER", "BKK", "BOM")):
    x1, y1 = 216, 112 + (k - 2) * 7 + 2                 # one line per round trip, with a head at both ends
    x2, y2 = 285, fp[b][1]
    o.append(g("fade", t_three + 0.3 * k, arrow(x1 + (x2 - x1) / 2, y1 + (y2 - y1) / 2, x2, y2, LW, 2.6, 9) + arrow(x1 + (x2 - x1) / 2, y1 + (y2 - y1) / 2, x1, y1, LW, 2.6, 9)))
o += [pill(a, *fp[a], "off", 50, 28, 15) for a in fp]
o.append(txt(80, 31, "should be first", 13, LIME, anchor="start", cls="fade", d=t_zrh + 0.6))
gapt = (t_ten - 0.5 - t_six) / 6
for i, order in enumerate(itertools.permutations(("BER", "BKK", "BOM"))):
    x, y = 64 + 116 * (i % 3), 156 + 32 * (i // 3)
    t = t_six + gapt * i
    o.append(g("up", t, f'<rect x="{x - 54}" y="{y - 13}" width="108" height="26" rx="6" fill="{P}" stroke="{CORAL}" stroke-width="1.5"/>'
               + txt(x - 9, y + 4.5, " ".join(order), 12, LW, extra=' class="code"')))
    o.append(cross(x + 42, y, 7, t + 0.15))
o.append(txt(12, 226, "10 round trips, 23 tickets", 14, MUT, anchor="start", cls="fade", d=t_ten))
o.append(f'<rect class="grow" style="--d:{t_mil:.2f}s" x="10" y="238" width="340" height="40" rx="7" fill="{CORAL}"/>')
o.append(bold(180, 264, f"{MANY:,} flights", 19, INK, cls="fade", d=t_mil + 0.6))
figs["UndoCost"] = "\n".join(o)

# ============================================================ Card: stuck means you found the last stop
C = card("Stuck means you")
t_not, t_end, t_write, t_step, t_side, t_slip, t_dfs, t_eul = (at(C, "so do not undo"), at(C, "the trip has to"), at(C, "so write that"), at(C, "step back to"),
                                                               at(C, "and fly a side"), at(C, "it slips in"), at(C, "this is depth"), at(C, "used to find"))
kx = [42, 126, 210, 318]
y1, y2 = 36, 118
kp = {"C": (kx[2], y1), "D": (kx[2], y2)}
o = [txt(12, 14, "the trail", 13, MUT, anchor="start")]
for k in range(3):
    ar = arrow(kx[k] + 32, y1, kx[k + 1] - 32, y1, LW, 2.6, 9)
    o.append(g("fade", 0.2 + 0.15 * k, ar if k < 2 else ar))
for k, a in enumerate(STUCK):
    o.append(g("pop", 0.2 + 0.15 * k, pill(a, kx[k], y1, "off" if k < 3 else "bad")))
o.append(g("pop", t_write, pill("AMS", kx[3], y1, "wait")) + txt(kx[3], 70, "last stop", 14, LIME, cls="fade", d=t_write + 0.3))
o.append(flash(cursor([(kx[3], y1), (kx[2], y1), (kx[2], y2), (kx[2], y1)], [t_step, t_side + 0.5, t_side + 1.3]), t_not))
o.append(flight("C", "D", LIME, 4, d=t_side + 0.4, pos=kp, both=True) + flight("D", "C", LIME, 4, d=t_side + 1.2, pos=kp, both=True))
o.append(g("fade", t_side, pill("DEL", *kp["D"], "off")))
o.append(txt(kx[2] - 40, y2 + 5, "side trip", 14, LIME, anchor="end", cls="fade", d=t_side + 0.6))
# the joined trip: the last stop slides right, the side trip drops into the gap
Y = 190
six = [180 + (k - 2.5) * 56 for k in range(6)]
o.append(g("fade", t_slip - 0.9, box(8, Y - 30, 344, 60)))
for k in range(3):
    o.append(g("fade", t_slip - 0.8, stop(STUCK[k], six[k], Y)))
    if k:
        o.append(g("fade", t_slip - 0.8, arrow(six[k - 1] + 21, Y, six[k] - 21, Y, LW, 2, 6)))
o.append(g("fade", t_slip - 0.8, f'<g class="move" style="--d:{t_slip:.2f}s;--dx:{six[3] - six[5]:g}px">{stop("AMS", six[5], Y, "wait")}</g>'))
for k, a in ((3, "DEL"), (4, "CAI")):
    o.append(g("fade", t_slip + 0.45, f'<g class="move" style="--d:{t_slip + 0.5:.2f}s;--dy:-34px">{stop(a, six[k], Y, "wait")}</g>'))
for k in (3, 4, 5):
    o.append(g("fade", t_slip + 1.0, arrow(six[k - 1] + 21, Y, six[k] - 21, Y, LIME, 2, 6)))
o.append(bold(180, 246, "write each stop on the way out", 15, LW, cls="fade", d=t_dfs))
o.append(caption("Every ticket once: an Euler path", t_eul, y=269))
o.append(txt(180, 289, "Hierholzer's algorithm, 1873", 13, MUT, cls="fade", d=t_eul + 0.4))
figs["KeyIdea"] = "\n".join(o)

# ============================================================ Card: every side trip comes back
C = card("Every side trip")
t_only, t_take, t_same, t_side, t_back, t_loop, t_fit = (at(C, "amsterdam was the only"), at(C, "take away"), at(C, "every airport has as"), at(C, "so a side trip"),
                                                         at(C, "stuck back in"), at(C, "it is a loop"), at(C, "and it fits"))
rest = in_and_out(LEFT)
assert all(i == o_ for i, o_ in rest.values()) and "AMS" not in rest
o = []
for a, b in TICKETS:
    if (a, b) in LEFT:
        o.append(flight(a, b))
    else:
        o.append(flight(a, b, MID) + g("out", t_take + 0.35 * list(zip(STUCK, STUCK[1:])).index((a, b)), flight(a, b)))
o.append(flight("CAI", "DEL", LIME, 4.5, d=t_side + 0.6) + flight("DEL", "CAI", LIME, 4.5, d=t_back - 0.2))
for a in POS:
    y = POS[a][1] + (-27 if a in ("JFK", "AMS") else 34)
    i, u = GAPS[a]
    i2, u2 = rest.get(a, (0, 0))
    x = POS[a][0] + (6 if POS[a][0] < 180 else -6)
    o.append(g("out", t_take + 0.9, g("fade", 0.3, bold(x, y, f"in {i}, out {u}", 14, CORAL if a == "AMS" else LW))))
    o.append(g("fade", t_take + 1.25, bold(x, y, f"in {i2}, out {u2}", 14, LIME)))
o.append(airports())
o.append(g("out", t_take, g("pop", t_only, pill("AMS", *POS["AMS"], "bad"))))
o.append(flash(cursor([POS["CAI"], POS["DEL"], POS["CAI"]], [t_side + 0.6, t_back - 0.2]), t_side) + plane("CAI", "DEL", t_side + 0.6) + plane("DEL", "CAI", t_back - 0.2))
o.append(middle(["1 more in|than out", "3 flights flown", "in = out|everywhere", "back in CAI"], [t_only, t_take, t_same + 0.4, t_back + 0.4], [CORAL, LW, LIME, LIME]))
Y = 226
o.append(g("fade", t_loop - 1.0, "".join(stop(STUCK[k], six[k], Y) for k in range(3))))
o.append(g("fade", t_loop - 1.0, f'<g class="move" style="--d:{t_loop:.2f}s;--dx:{six[3] - six[5]:g}px">{stop("AMS", six[5], Y)}</g>'))
for k, a in ((3, "DEL"), (4, "CAI")):
    o.append(g("fade", t_loop + 0.4, f'<g class="move" style="--d:{t_loop + 0.5:.2f}s;--dy:-34px">{stop(a, six[k], Y, "wait")}</g>'))
o.append(caption("It leaves Cairo and ends in Cairo.", t_fit, y=276))
figs["ComesBack"] = "\n".join(o)

# ============================================================ Card: the alphabet still wins
C = card("The alphabet still")
t_first, t_go, t_never, t_waste, t_delhi, t_in, t_later, t_only = (at(C, "in cairo amsterdam"), at(C, "but go there"), at(C, "and you never"), at(C, "other ticket is wasted"),
                                                                 at(C, "delhi has to"), at(C, "in delhi jfk"), at(C, "a later name"), at(C, "only when the"))
o = [g("up", 0.2, box(8, 8, 344, 84)), txt(22, 30, "Amsterdam first", 14, MUT, anchor="start", cls="fade", d=t_first)]
o.append(g("fade", 0.5, pill("CAI", 50, 60)) + g("fade", t_go, arrow(82, 60, 114, 60, LW, 2.6, 9)) + g("pop", t_go + 0.3, pill("AMS", 146, 60)))
o.append(g("pop", t_never, pill("AMS", 146, 60, "bad")) + bold(188, 56, "no way back", 14, CORAL, anchor="start", cls="fade", d=t_never))
o.append(bold(188, 77, "CAI to DEL is wasted", 14, CORAL, anchor="start", cls="fade", d=t_waste))
o.append(g("up", t_delhi - 0.3, box(8, 102, 344, 84)) + txt(22, 124, "Delhi first", 14, MUT, anchor="start", cls="fade", d=t_delhi))
loop = ANSWER[2:]
assert loop == ["CAI", "DEL", "JFK", "DEL", "CAI", "AMS"]
lx = [38 + 56.8 * k for k in range(6)]
for k, a in enumerate(loop):
    t = t_delhi + 0.22 * k
    if k:
        o.append(g("fade", t, arrow(lx[k - 1] + 22, 154, lx[k] - 22, 154, LIME, 2.4, 7)))
    o.append(g("pop", t, stop(a, lx[k], 154, "wait")))
Y = 226
o.append(g("fade", t_delhi + 1.4, "".join(stop(a, sx(k), Y) for k, a in enumerate(ANSWER))))
for k, t, a, b in ((3, t_delhi + 1.9, "DEL", "AMS"), (4, t_in + 0.4, "JFK", "CAI")):
    assert ANSWER[k] == a
    o.append(g("pop", t, stop(a, sx(k), Y, "wait")))
    x = 100 if k == 3 else 260
    o.append(g("fade", t + 0.2, line((sx(k), Y + 15), (x, 252), LIME, 2)) + bold(x, 266, f"{a} before {b}", 14, LIME, cls="fade", d=t + 0.3))
o.append(txt(180, 288, "fly there first, and you never come back", 13, MUT, cls="fade", d=t_only))
figs["StillFirst"] = "\n".join(o)

# ============================================================ The walk
TRACE = trail_trace(TICKETS)
YT, YW = 214, 266      # the trail and the written list


def walk_scene(lo, hi, times, notes, note_t, note_c, last=False, t_labels=0.1):
    """Steps lo..hi of trail_trace at the given times. Everything before lo is already done."""
    trail, wrote, used = ["JFK"], [], {}
    born = {0: -1}
    moves, under, over, body = [], [], [], []
    where, wt = None, []
    for i, (kind, a) in enumerate(TRACE[:hi]):
        if i == lo:
            where = [trail[-1]]
        t = times[i - lo] if i >= lo else -1
        if kind == "fly":
            used[trail[-1], a] = t
            trail.append(a)
            born[len(trail) - 1] = t
        else:
            k = len(trail) - 1
            moves.append((a, k, len(wrote), born[k], t))
            trail.pop()
            wrote.append(a)
        if i >= lo:
            if trail:
                where.append(trail[-1])
                wt.append(t)
    if lo == 0:
        where = where or ["JFK"]
    for tk in TICKETS:
        under.append(flight(*tk, MID))
        if tk not in used:
            under.append(flight(*tk))
        elif used[tk] >= 0:
            t = used[tk]
            under.append(g("out", t, flight(*tk)) + g("out", t + 0.9, flight(*tk, LIME, 4, d=t)))
            over.append(plane(*tk, t))
    body.append(txt(10, YT - 21, "trail", 13, MUT, anchor="start") + txt(10, YW - 21, "written", 13, LIME, anchor="start"))
    body.append(slots(YT) + slots(YW))
    for a, k, n, t_in, t_out in moves:
        if t_out < 0:                                   # written before this card
            body.append(stop(a, sx(n), YW, "wait"))
            continue
        here = stop(a, sx(k), YT)
        if t_in >= 0:
            here = g("pop", t_in + 0.2, here)
        body.append(g("out", t_out, here))
        body.append(g("fade", t_out, f'<g class="move" style="--d:{t_out + 0.05:.2f}s;--dx:{sx(k) - sx(n):g}px;--dy:{YT - YW}px">{stop(a, sx(n), YW, "wait")}</g>'))
    for k, a in enumerate(trail):
        here = stop(a, sx(k), YT)
        body.append(g("pop", born[k] + 0.2, here) if born[k] >= 0 else here)
    cur = cursor([POS[a] for a in where], wt)
    if last:
        cur = g("out", times[-1] + 0.2, cur)
    return [names(), "".join(under), airports(), cur, *over, *body, middle(notes, note_t, note_c)]


C = card("Fly until stuck")
first = at(C, "fly to amsterdam then", 2)
T1 = [first, at(C, "then cairo then", 1), at(C, "then amsterdam no", 1), at(C, "so write amsterdam", 1), at(C, "fly to delhi", 2), at(C, "fly to delhi then cairo", 4),
      at(C, "so write cairo", 1)]
assert T1 == sorted(T1)
t_none, t_still, t_emp = at(C, "no tickets are"), at(C, "cairo still has"), at(C, "now cairo is")
o = walk_scene(0, 7, T1, ["take the|first name", "AMS is empty", "CAI has DEL", "CAI is empty", "DEL has JFK"],
               [at(C, "start at"), t_none, t_still, t_emp, T1[-1] + 0.9], [LW, CORAL, LW, CORAL, LW])
for t_a, t_b, a in ((t_none, T1[3] + 0.5, "AMS"), (t_emp, T1[6] + 0.5, "CAI")):
    o.insert(3, g("out", t_b, g("pop", t_a, pill(a, *POS[a], "bad"))))
figs["WalkStart"] = "\n".join(o)

C = card("Then turn the list")
T2 = [at(C, "fly to jfk", 2), at(C, "then delhi delhi", 1), at(C, "so write delhi", 1)] + [at(C, "jfk delhi cairo amsterdam jfk", k) for k in range(5)]
assert T2 == sorted(T2)
t_has, t_emp, t_every, t_first, t_turn, t_that = (at(C, "delhi still has"), at(C, "delhi is empty"), at(C, "every ticket is"), at(C, "the last stop"),
                                                  at(C, "so turn the"), at(C, "that is the trip"))
o = walk_scene(7, 15, T2, ["DEL has JFK", "DEL is empty", "all 7 used|step back and write", "turn it around"], [0.2, t_emp, t_every, t_turn], [LW, CORAL, LW, LIME], last=True)
o.insert(3, g("out", T2[2] + 0.5, g("pop", t_emp, pill("DEL", *POS["DEL"], "bad"))))
assert [a for k, a in TRACE if k == "write"][::-1] == ANSWER
for i, s in enumerate(o):
    if s.startswith("<text") and ">trail<" in s:
        o[i] = s.replace(txt(10, YT - 21, "trail", 13, MUT, anchor="start"),
                         g("out", t_turn - 0.3, txt(10, YT - 21, "trail", 13, MUT, anchor="start")) + txt(10, YT - 21, "the trip", 13, LIME, anchor="start", cls="fade", d=t_turn))
        break
else:
    raise SystemExit("no trail label")
for n, a in enumerate(ANSWER[::-1]):
    k = 7 - n
    t = t_turn + 0.1 * k
    o.append(g("fade", t, f'<g class="move" style="--d:{t:.2f}s;--dx:{sx(n) - sx(k):g}px;--dy:{YW - YT}px">{stop(a, sx(k), YT, "wait")}</g>'))
figs["WalkEnd"] = "\n".join(o)

# ============================================================ The code
C = card("Give each airport")
_, L1 = source_lines("sort_tickets")
assert len(L1) == 7
t_go, t_add, t_sort, t_so, t_end = at(C, "go through"), at(C, "each one adds"), at(C, "then sort every"), at(C, "so the first"), at(C, "taking from")
o = [code_window(L1, y0=6, lh=21, hl=(2, 3, 5), hl_d=[t_go, t_add, t_sort])]
loose, tidy = {}, sort_tickets(TICKETS)
for s, e in TICKETS:
    loose.setdefault(s, []).append(e)
colx = {"JFK": 50, "AMS": 137, "CAI": 224, "DEL": 311}
o.append(txt(14, 205, "tickets out", 13, MUT, anchor="start", cls="fade", d=t_go))
for a, x in colx.items():
    o.append(g("up", t_go + 0.2, box(x - 41, 212, 82, 66) + bold(x, 231, a, 15, LW, code=True)))
    n = len(loose[a])
    for i, e in enumerate(loose[a]):
        j = tidy[a].index(e)
        cx = lambda q: x + (q - (n - 1) / 2) * 38
        t = t_add + 0.22 * TICKETS.index((a, e))
        body = f'<rect x="{cx(j) - 17:g}" y="242" width="34" height="26" rx="6" fill="{LW}"/>' + bold(cx(j), 260, e, 13, G, code=True)
        body = g("pop", t, body)
        o.append(body if i == j else f'<g class="move" style="--d:{t_sort + 0.4:.2f}s;--dx:{cx(i) - cx(j):g}px">{body}</g>')
        if j == n - 1:
            o.append(g("pop", t_so + 0.8, f'<rect x="{cx(j) - 17:g}" y="242" width="34" height="26" rx="6" fill="{LIME}"/>' + bold(cx(j), 260, e, 13, G, code=True)))
o.append(txt(346, 205, "lime is taken first", 13, LIME, anchor="end", cls="fade", d=t_so + 1.0))
figs["CodeLists"] = "\n".join(o)

C = card("Visit, and write")
_, L2 = source_lines("find_itinerary")
assert len(L2) == 11 and L2[5][1][0][0].strip() == "while"
t_wh, t_tk, t_wr, t_st, t_re = at(C, "while an airport"), at(C, "take the last"), at(C, "when none"), at(C, "start at jfk"), at(C, "and return the")
figs["CodeVisit"] = code_window(L2, y0=8, lh=22, hl=(5, 6, 7, 9, 10), hl_d=[t_wh, t_tk, t_wr, t_st, t_re])

# ============================================================ Card: do not write when you land
C = card("Do not write when")
t_land, t_give, t_but, t_only, t_real = at(C, "it is tempting"), at(C, "that gives jfk"), at(C, "but no ticket"), at(C, "write an airport only"), at(C, "every step is")
bad = write_on_arrival(TICKETS)
holes = [k for k in range(1, 8) if (bad[k - 1], bad[k]) not in TICKETS]
assert holes == [4, 6] and bad[:5] == ["JFK", "AMS", "CAI", "AMS", "DEL"]
o = []
for y0, t, head, code, col in ((8, t_land, "write as you land", ["written.append(airport)", "while out[airport]: ..."], CORAL),
                               (154, t_only, "write when no tickets are left", ["while out[airport]: ...", "written.append(airport)"], LIME)):
    o.append(g("up", t, box(8, y0, 344, 136) + bold(22, y0 + 24, head, 14, col, anchor="start")
               + "".join(txt(22, y0 + 47 + 19 * i, l, 13, LW if "written" in l else MUT, anchor="start", extra=' class="code"') for i, l in enumerate(code))))
tb = [at(C, "that gives jfk amsterdam cairo amsterdam", 2 + k) for k in range(4)] + [at(C, "and then delhi", 2)]
tb += [tb[-1] + 0.25 * k for k in (1, 2, 3)]
rows = []
for k, a in enumerate(bad):
    rows.append(g("pop", tb[k], stop(a, sx(k), 100)))
for k in holes:
    x = (sx(k) + sx(k - 1)) / 2
    t = t_but + (0 if k == 4 else 1.0)
    rows.append(g("pop", t, stop(bad[k - 1], sx(k - 1), 100, "bad") + stop(bad[k], sx(k), 100, "bad")))
    rows.append(cross(x, 100, 8, t + 0.2) + txt(x, 133, "no ticket", 14, CORAL, cls="fade", d=t + 0.3))
for k, a in enumerate(ANSWER):
    rows.append(g("pop", t_only + 0.8 + 0.12 * k, stop(a, sx(k), 242, "wait")))
o.append(f'<g transform="scale(.95)">{"".join(rows)}</g>')
o.append(txt(180, 276, "turned around: every step is a ticket", 13, LIME, cls="fade", d=t_real))
figs["WatchOut"] = "\n".join(o)

# ============================================================ Card: the cost
C = card("Each ticket is flown")
t_mil, t_wr, t_23, t_300, t_sort = (at(C, "almost twenty million"), at(C, "writing the last"),
                                                    at(C, "twenty three one"), at(C, "with three hundred"), at(C, "plus sorting"))
o = [bold(180, 24, "10 round trips, 23 tickets", 15, LW, cls="fade", d=0.3), txt(10, 54, "undo and try again", 14, MUT, anchor="start", cls="fade", d=0.6),
     f'<rect class="grow" style="--d:{t_mil:.2f}s" x="10" y="62" width="340" height="38" rx="6" fill="{CORAL}"/>',
     bold(338, 87, f"{MANY:,} flights", 18, INK, anchor="end", cls="fade", d=t_mil + 0.6),
     txt(10, 134, "write the last stop first", 14, MUT, anchor="start", cls="fade", d=t_wr),
     f'<rect class="grow" style="--d:{t_23:.2f}s" x="10" y="142" width="1.5" height="38" fill="{LIME}"/>',
     bold(22, 167, "23 flights", 18, LIME, anchor="start", cls="fade", d=t_23 + 0.3)]
assert 340 * 23 / MANY < 1.5
o.append(g("up", t_300, box(10, 200, 340, 82) + txt(26, 226, "300 tickets", 14, MUT, anchor="start") + bold(26, 262, "300 flights", 24, LIME, anchor="start")))
o.append(g("fade", t_sort, bold(196, 260, "+", 20, MUT) + bold(272, 250, "sort the lists", 15, LW) + txt(272, 269, "E log E steps", 13, MUT)))
figs["Cost"] = "\n".join(o)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    assert {h.lower() for h in re.findall(r'(?<!&)#[0-9a-fA-F]{3,6}\b', body)} <= {G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE}, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the cards must match the tested file line for line
for l in CODE_SHOWN:
    assert l in SRC.split("\n"), l
print(len(figs), "figures;", "narration timings" if TIMED else "estimated timings")
