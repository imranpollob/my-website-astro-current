"""Generate the lc-min-cost-to-connect-all-points short's figures (inner SVG only, no braces).

    python3 -I scripts/problems/lc-min-cost-to-connect-all-points/figures.py \
        src/components/shorts/figures/lc-min-cost-to-connect-all-points

The traces and counts come from the tested module solution.py. The timings come from the narration's
word timings (public/shorts/lc-min-cost-to-connect-all-points/audio/manifest.json) when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (NAMES, POINTS, dist, groups, measured_again, measured_once, min_cost_connect_points,  # noqa: E402
                      mistake_links,
                      nearest_links, number_of_networks, number_of_sets, overwrite_the_number,
                      rescan_trace, sorted_trace, table_trace)

OUT = sys.argv[1]
SLUG = "lc-min-cost-to-connect-all-points"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(card, phrase, occ=1, default=1.0, end=False):
    """Start time (or end time) of a phrase in a card's narration. Card 1 is the cover."""
    if not MAN:
        return default
    c = MAN["cards"][card - 1]
    toks = [_norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    p = [_norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (card, phrase, hits, c["text"])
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


def codet(x, y, s, fs=14, fill=LW, anchor="middle"):
    return f'<text class="code" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}" font-weight="600">{esc(s)}</text>'


def caption(text, d, y=288, color=LIME, fs=15):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def during(t0, t1, body):
    """Shown from t0 until t1."""
    return g("out", t1, g("fade", t0, body))


def staged(states, times):
    """states[k] shows from times[k] (None: from the start); each is gone before the next fades in."""
    out = []
    for k, (s, t) in enumerate(zip(states, times)):
        el = g("fade", t, s) if t is not None else s
        if k < len(states) - 1:
            el = g("out", times[k + 1] - 0.32, el)
        out.append(el)
    return "\n".join(out)


def panel(x, y, w, h, stroke=None, fill=P, rx=12):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


# ---------- the points and links ----------
R = 13
N = len(POINTS)
ALL = list(range(N))
PP, QQ, RR, SS, TT, UU = ALL
BEST = [(PP, RR), (RR, QQ), (RR, SS), (SS, TT), (TT, UU)]
assert min_cost_connect_points(POINTS) == 18 == sum(dist(POINTS[a], POINTS[b]) for a, b in BEST)


def price(a, b):
    return dist(POINTS[a], POINTS[b])


class Board:
    """The six points at one place and size on the card."""

    def __init__(self, x0=28, y0=26, sx=27.6, sy=30, r=R):
        self.r, self.x0, self.y0, self.sx, self.sy = r, x0, y0, sx, sy
        self.pos = [self.xy(x, y) for x, y in POINTS]

    def xy(self, x, y):
        return (self.x0 + self.sx * x, self.y0 + self.sy * (5 - y))

    def curve(self, a, b):
        """The control point of the link a-b: straight, or bent just enough to miss the other points."""
        (x1, y1), (x2, y2) = self.pos[a], self.pos[b]
        L = math.hypot(x2 - x1, y2 - y1)
        nx, ny = -(y2 - y1) / L, (x2 - x1) / L
        for off in (0, 26, -26, 40, -40, 56, -56, 74, -74, 96, -96, 120, -120):
            cx, cy = (x1 + x2) / 2 + nx * off, (y1 + y2) / 2 + ny * off
            pts = [self.on(a, b, (cx, cy), t / 40) for t in range(41)]
            clear = min(math.hypot(px - qx, py - qy) for px, py in pts
                        for k, (qx, qy) in enumerate(self.pos) if k not in (a, b))
            if clear >= self.r + 4 and all(8 <= px <= 352 and 6 <= py <= 292 for px, py in pts):
                return cx, cy
        raise AssertionError(("no clear path", a, b, self.x0, self.y0, self.sy))

    def on(self, a, b, c, t):
        (x1, y1), (x2, y2) = self.pos[a], self.pos[b]
        return ((1 - t) ** 2 * x1 + 2 * (1 - t) * t * c[0] + t * t * x2,
                (1 - t) ** 2 * y1 + 2 * (1 - t) * t * c[1] + t * t * y2)

    def path(self, a, b):
        (x1, y1), (x2, y2) = self.pos[a], self.pos[b]
        cx, cy = self.curve(a, b)
        return f'M{x1:g} {y1:g} Q{cx:.1f} {cy:.1f} {x2:g} {y2:g}'

    def link(self, a, b, color=LW, width=3, cls="", d=0.0, dash=False):
        if cls == "draw":
            return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{self.path(a, b)}" fill="none" '
                    f'stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')
        a_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
        da = ' stroke-dasharray="5 5"' if dash else ""
        return f'<path{a_} d="{self.path(a, b)}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}/>'

    def links(self, es, color=LW, width=3):
        return "".join(self.link(a, b, color, width) for a, b in es)

    def tag(self, a, b, color=LW, text=None, t=None):
        """The price of a link, on the link, where it is farthest from every point."""
        c = self.curve(a, b)
        ts = (t,) if t is not None else (0.5, 0.42, 0.58, 0.36, 0.64)
        px, py = max((self.on(a, b, c, t_) for t_ in ts),
                     key=lambda p: min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in self.pos))
        s = str(price(a, b)) if text is None else text
        w = 9 + 8 * len(s)
        return (f'<rect x="{px - w / 2:.1f}" y="{py - 9:.1f}" width="{w}" height="18" rx="6" fill="{G}" stroke="{color}" stroke-width="1.2"/>'
                f'<text x="{px:.1f}" y="{py + 4.6:.1f}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{s}</text>')

    def node(self, k, state="on"):
        x, y = self.pos[k]
        fill, ink, stroke = {"on": (LW, G, LW), "dim": (P, MUT, MID), "in": (LIME, G, LIME), "bad": (CORAL, INK, CORAL)}[state]
        return (f'<circle cx="{x:g}" cy="{y:g}" r="{self.r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
                f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{ink}">{NAMES[k]}</text>')

    def nodes(self, state="on", which=ALL):
        return "".join(self.node(k, state) for k in which)

    def ring(self, k, color=LIME, pad=5):
        x, y = self.pos[k]
        return f'<circle cx="{x:g}" cy="{y:g}" r="{self.r + pad}" fill="none" stroke="{color}" stroke-width="2.5"/>'

    def halo(self, ks, color=MUT, pad=21):
        xs, ys = [self.pos[k][0] for k in ks], [self.pos[k][1] for k in ks]
        x, y = min(xs) - pad, min(ys) - pad
        return (f'<rect x="{x:g}" y="{y:g}" width="{max(xs) + pad - x:g}" height="{max(ys) + pad - y:g}" rx="26" '
                f'fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="6 5"/>')

    def network(self, es=BEST, color=LW, width=3, tags=True, tagc=LW):
        return self.links(es, color, width) + ("".join(self.tag(a, b, tagc) for a, b in es) if tags else "")


def chip(x, y, label, state="panel", w=50, h=26, fs=13):
    fill, ink, stroke = {"panel": (P, LW, MID), "hit": (LIME, G, LIME), "bad": (CORAL, INK, CORAL), "off": (G, MUT, MID),
                         "loop": (MID, LIME, LIME)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.35:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(label)}</text>')


def verdict(x, y, w, h, word, sub, ok=True, d=0.0):
    fill, ink = (LIME, G) if ok else (CORAL, INK)
    return g("pop", d, f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}"/>'
             + bold(x + w / 2, y + h / 2 - 2, word, 20, ink) + txt(x + w / 2, y + h / 2 + 18, sub, 13, ink))


def nm(a, b):
    return NAMES[a] + " " + NAMES[b]


figs = {}

# ---------- Card 1: cover ----------
B = Board(y0=30, sy=38)
cv = []
for k, (a, b) in enumerate(BEST):
    cv.append(B.link(a, b, LIME, 3.5, "draw", 0.5 + 0.25 * k))
for k, (a, b) in enumerate(BEST):
    cv.append(g("fade", 0.8 + 0.25 * k, B.tag(a, b, LIME)))
cv.append(B.nodes())
cv.append(verdict(70, 222, 220, 64, "cost 18", "every point connected", True, 2.0))
figs["Cover"] = "\n".join(cv)

# ---------- Card 2: the price of a link ----------
C = 2
t_grid = at(C, "Each point", default=0.2)
t_link = at(C, "A link between", default=2.6)
t_across = at(C, "steps across", default=4.0)
t_up = at(C, "plus the steps", default=5.0)
t_man = at(C, "Manhattan distance", default=7.0)
t_from = at(C, "From R to T", default=9.0)
t_six = at(C, "six across", default=10.0)
t_two = at(C, "two down", default=11.0)
t_eight = at(C, "costs eight", default=12.5)
B = Board(y0=32, sy=34)
lk = []
for x in range(12):
    (x1, y1), (_, y2) = B.xy(x, 5), B.xy(x, 1)
    lk.append(f'<line x1="{x1:g}" y1="{y1 - 12:g}" x2="{x1:g}" y2="{y2 + 12:g}" stroke="{MID}" stroke-width="1"/>')
for y in range(1, 6):
    (x1, y1), (x2, _) = B.xy(0, y), B.xy(11, y)
    lk.append(f'<line x1="{x1 - 12:g}" y1="{y1:g}" x2="{x2 + 12:g}" y2="{y1:g}" stroke="{MID}" stroke-width="1"/>')
assert POINTS[RR] == [3, 4] and POINTS[TT] == [9, 2]
corner = B.xy(3, 2)
rx_, ry_ = B.pos[RR]
tx_, ty_ = B.pos[TT]
lk.append(f'<path class="draw" style="--d:{t_from + 0.2:.2f}s" pathLength="1" d="M{rx_:g} {ry_:g} L{corner[0]:g} {corner[1]:g}" fill="none" stroke="{LIME}" stroke-width="4"/>')
lk.append(f'<path class="draw" style="--d:{t_six:.2f}s" pathLength="1" d="M{corner[0]:g} {corner[1]:g} L{tx_:g} {ty_:g}" fill="none" stroke="{LIME}" stroke-width="4"/>')
for i in range(1, 7):
    x, y = B.xy(3 + i, 2)
    if i < 6:
        lk.append(g("pop", t_six + 0.14 * i, f'<circle cx="{x:g}" cy="{y:g}" r="4" fill="{LIME}"/>'))
for i in (1, 2):
    x, y = B.xy(3, 4 - i)
    lk.append(g("pop", t_two + 0.2 * (i - 1), f'<circle cx="{x:g}" cy="{y:g}" r="4" fill="{LIME}"/>'))
lk.append(B.nodes())
lk.append(during(t_link, t_from - 0.3, B.ring(RR) + B.ring(TT)))
lk.append(g("fade", t_from, B.ring(RR) + B.ring(TT)))
lk.append(g("fade", t_six + 0.6, bold(B.xy(6, 2)[0], B.xy(6, 2)[1] + 22, "6 across", 14, LIME)))
lk.append(g("fade", t_two + 0.2, bold(B.xy(3, 3)[0] + 34, B.xy(3, 3)[1] + 5, "2 down", 14, LIME)))
lk.append(during(t_across, t_from - 0.3, panel(8, 224, 344, 58) + bold(180, 248, "price = steps across", 16, LW)
                 + g("fade", t_up, bold(180, 272, "+ steps up or down", 16, LW))))
lk.append(g("fade", t_eight, panel(8, 224, 344, 58, LIME) + bold(180, 260, "R to T costs 6 + 2 = 8", 19, LIME)))
lk.append(g("fade", t_man, txt(352, 18, "Manhattan distance", 13, LIME, anchor="end")))
figs["LinkPrice"] = "\n".join(lk)

# ---------- Card 3: everyone reaches everyone ----------
C = 3
t_choose = at(C, "You choose", default=0.2)
t_end = at(C, "At the end", default=2.0)
t_one = at(C, "exactly one route", default=4.0)
t_this = at(C, "This choice", default=6.0)
t_23 = at(C, "twenty three", default=8.0)
t_too = at(C, "This one does", default=9.5)
t_18 = at(C, "only eighteen", default=11.0)
t_ans = at(C, "Eighteen is the answer", default=12.5)
CHAIN = [(PP, RR), (RR, QQ), (QQ, TT), (TT, SS), (SS, UU)]


def chain_tags(board, color):
    """The price tags of the chain; the one on S-U sits low, clear of the tag on S-T."""
    return [board.tag(a, b, color, t=0.7 if (a, b) == (SS, UU) else None) for a, b in CHAIN]


assert CHAIN == mistake_links(POINTS)
assert sum(price(a, b) for a, b in CHAIN) == 23 == overwrite_the_number(POINTS)
B = Board(y0=28, sy=38)
ra = []
first = "".join(B.link(a, b, LW, 3, "draw", t_choose + 0.45 * k) for k, (a, b) in enumerate(CHAIN))
first += "".join(g("fade", t_choose + 0.45 * k + 0.4, tag) for k, tag in enumerate(chain_tags(B, LW)))
ra.append(g("out", t_too - 0.3, first))
ra.append(during(t_this, t_too - 0.3, "".join(B.ring(k, LW, 4) for k in ALL)))
ra.append("".join(B.link(a, b, LIME, 3.5, "draw", t_too + 0.22 * k) for k, (a, b) in enumerate(BEST)))
ra.append("".join(g("fade", t_too + 0.22 * k + 0.3, B.tag(a, b, LIME)) for k, (a, b) in enumerate(BEST)))
ra.append(B.nodes())
ra.append(during(t_one, t_this - 0.2, bold(180, 214, "one route between any two points", 15, LIME)))
ra.append(during(t_23, t_too - 0.3, panel(8, 222, 168, 56) + bold(92, 248, "cost 23", 22, LW) + txt(92, 268, "all connected", 13)))
ra.append(g("fade", t_too - 0.1, panel(8, 222, 168, 56) + bold(92, 248, "cost 23", 22, MUT) + txt(92, 268, "the first choice", 13)))
ra.append(g("pop", t_18, panel(184, 222, 168, 56, LIME) + bold(268, 248, "cost 18", 22, LIME) + txt(268, 268, "all connected", 13)))
ra.append(g("pop", t_ans, bold(268, 214, "the answer", 15, LIME)))
figs["ReachAll"] = "\n".join(ra)

# ---------- Card 4: the rules ----------
C = 4
t_five = 0.3
t_fewer = at(C, "With fewer", default=1.5)
t_cut = at(C, "some point", default=2.0)
t_more = at(C, "One more", default=4.5)
t_loop = at(C, "makes a loop", default=5.5)
t_thou = at(C, "With a thousand", default=9.0)
t_half = at(C, "half a million", default=11.0)
t_single = at(C, "A single point", default=14.0)
B = Board(y0=24, sy=30)
fl = [B.links(BEST[:4])]
fl.append(g("out", t_fewer, B.link(*BEST[4])))
fl.append(g("fade", t_loop - 0.2, B.link(*BEST[4])))
fl.append(during(t_fewer + 0.2, t_loop - 0.4, B.link(*BEST[4], CORAL, 2.5, dash=True)))
fl.append(g("fade", t_loop - 0.1, B.link(PP, QQ, CORAL, 4)))
fl.append(g("fade", t_loop, B.link(PP, RR, CORAL, 4) + B.link(RR, QQ, CORAL, 4)))
fl.append(B.nodes())
fl.append(during(t_cut, t_loop - 0.4, B.node(UU, "bad")))
fl.append(staged([bold(180, 174, "6 points, 5 links", 16, LIME), bold(180, 174, "4 links: U is cut off", 16, CORAL),
                  bold(180, 174, "6 links: a loop", 16, CORAL)], [None, t_cut, t_loop]))
fl.append(g("up", t_thou, panel(8, 190, 344, 52) + txt(180, 211, "1,000 points", 13)))
fl.append(g("fade", t_half, bold(180, 233, f"{measured_once(1000):,} possible links", 18, LW)))
fl.append(g("up", t_single, panel(8, 250, 344, 38) + bold(180, 274, "1 point: cost 0", 16, LW)))
figs["FiveLinks"] = "\n".join(fl)

# ---------- Card 5: everyone grabs its nearest ----------
C = 5
t_cheap = at(C, "That sounds cheap", default=0.2)
t_each = at(C, "Each point buys", default=1.5)
t_pr = at(C, "P takes R", default=4.0)
t_qr = at(C, "Q takes R", default=5.5)
t_right = at(C, "S, T and U", default=7.0)
t_alone = at(C, "Nobody is left", default=9.0)
t_can = at(C, "But can P", default=11.0)
NEAR = nearest_links(POINTS)
assert NEAR == [(PP, RR), (QQ, RR), (SS, TT), (TT, UU)]
assert groups(N, NEAR) == [[PP, QQ, RR], [SS, TT, UU]]
B = Board(y0=36, sy=36)
ng = []
for (a, b), t in zip(NEAR, [t_pr, t_qr, t_right, t_right + 0.5]):
    ng.append(B.link(a, b, LIME, 3.5, "draw", t))
    ng.append(g("fade", t + 0.4, B.tag(a, b, LIME)))
ng.append(B.nodes())
ng.append(during(t_each, t_pr - 0.2, "".join(B.ring(k, MUT) for k in ALL)))
ng.append(g("fade", t_alone, B.halo([PP, QQ, RR], MUT) + B.halo([SS, TT, UU], MUT)))
ng.append(g("fade", t_can, B.ring(PP, CORAL) + B.ring(UU, CORAL)))
ng.append(during(t_each, t_alone - 0.2, bold(180, 238, "every point buys its cheapest link", 15, LW)))
ng.append(during(t_alone, t_can - 0.2, bold(180, 238, "no point is alone", 16, LIME)))
ng.append(g("pop", t_can, f'<rect x="8" y="250" width="344" height="36" rx="10" fill="{CORAL}"/>' + bold(180, 274, "can P reach U?", 18, INK)))
figs["NearestGrab"] = "\n".join(ng)

# ---------- Card 6: which link joins them ----------
C = 6
t_now = at(C, "two groups", default=0.3)
t_many = at(C, "Many links", default=3.0)
t_prices = at(C, "very different prices", default=4.5)
t_which = at(C, "Which one", default=6.5)
t_better = at(C, "could a different", default=8.0)
B = Board(y0=56, sy=34)
tg = [B.links(NEAR, LIME, 3.5)]
CROSS = [(RR, SS), (QQ, TT), (RR, TT), (QQ, SS)]
assert [price(a, b) for a, b in CROSS] == [5, 7, 8, 8]
for k, (a, b) in enumerate(CROSS):
    tg.append(g("fade", t_many + 0.35 * k, B.link(a, b, LW, 2, dash=True)))
for (a, b), tp, k in zip(CROSS, (0.5, 0.64, 0.36, 0.66), range(4)):
    tg.append(g("pop", t_prices + 0.25 * k, B.tag(a, b, LW, t=tp)))
tg.append(B.nodes())
tg.append(g("fade", t_now, B.halo([PP, QQ, RR], MUT) + B.halo([SS, TT, UU], MUT)))
tg.append(g("pop", t_which, f'<rect x="8" y="232" width="344" height="36" rx="10" fill="{LIME}"/>' + bold(180, 256, "which link would you buy?", 17, G)))
tg.append(g("fade", t_better, caption("Could another one ever win?", 0, y=288, color=MUT)))
figs["TwoGroups"] = "\n".join(tg)

# ---------- Card 8: try every set ----------
C = 8
t_pick = at(C, "Pick five", default=0.2)
t_check = at(C, "check that", default=2.0)
t_loop = at(C, "This set has a loop", default=5.0)
t_ucut = at(C, "so U is cut off", default=6.5)
t_works = at(C, "This one works", default=8.0)
t_19 = at(C, "costs nineteen", default=9.0)
t_every = at(C, "Check every set", default=10.5)
t_18 = at(C, "costs eighteen", default=13.0)
LOOPY = [(PP, QQ), (RR, QQ), (PP, RR), (RR, SS), (SS, TT)]
OTHER = [(PP, QQ), (RR, QQ), (RR, SS), (SS, TT), (TT, UU)]
assert groups(N, LOOPY) == [[PP, QQ, RR, SS, TT], [UU]] and sum(price(a, b) for a, b in OTHER) == 19
B = Board(y0=24, sy=33)


def set_scene(es, color):
    return B.network(es, color, 3, True, color)


ts = [during(t_check - 0.6, t_works - 0.4, set_scene(LOOPY, LW)),
      during(t_loop, t_works - 0.4, B.links([(PP, QQ), (RR, QQ), (PP, RR)], CORAL, 5)
             + "".join(B.tag(a, b, CORAL) for a, b in [(PP, QQ), (RR, QQ), (PP, RR)])),
      during(t_works - 0.1, t_every - 0.4, set_scene(OTHER, LW)),
      g("fade", t_every + 0.5, set_scene(BEST, LIME)),
      B.nodes(), during(t_ucut, t_works - 0.4, B.node(UU, "bad"))]
ts.append(during(t_check - 0.4, t_loop - 0.2, bold(180, 186, "5 of the 15 links", 16, LW)))
for y, label, word, col, t0, t1 in [(196, "a loop, and U is left out", "✗", CORAL, t_loop, None),
                                    (227, "connects all: cost 19", "✓", LW, t_19, None),
                                    (258, "cheapest that works: 18", "✓", LIME, t_18, None)]:
    ts.append(g("up", t0, panel(8, y, 344, 27, col if col != LW else None, rx=7) + bold(20, y + 18, word, 14, col, anchor="start")
                + bold(42, y + 18, label, 14, col, anchor="start")))
ts.append(during(t_every, t_18 - 0.2, txt(180, 186, "… on through all 3,003 sets", 14, MUT)))
figs["TrySets"] = "\n".join(ts)

# ---------- Card 9: the number of sets ----------
C = 9
t_six = at(C, "Six points", default=0.2)
t_sets = at(C, "three thousand and three", default=1.5)
t_real = at(C, "twelve hundred", default=4.0)
t_ten = at(C, "Ten points", default=7.5)
t_every = at(C, "Every set starts", default=10.0)
t_again = at(C, "the same links", default=11.5)
sets6, nets6 = number_of_sets(6), number_of_networks(6)
assert (sets6, nets6) == (3003, 1296)
LINK_IN = math.comb(14, 4)
assert LINK_IN == 1001
sc = [txt(10, 26, "6 points", 14, LW, anchor="start", cls="fade", d=t_six),
      bold(350, 26, f"{sets6:,} sets", 17, CORAL, anchor="end", cls="fade", d=t_sets),
      f'<rect class="grow" style="--d:{t_sets:.2f}s" x="8" y="38" width="344" height="28" rx="4" fill="{CORAL}"/>',
      f'<rect class="grow" style="--d:{t_real:.2f}s" x="8" y="38" width="{344 * nets6 / sets6:.1f}" height="28" rx="4" fill="{LIME}"/>',
      g("fade", t_real + 0.6, bold(8 + 172 * nets6 / sets6, 57, f"{nets6:,} connect all", 13, G)),
      g("up", t_ten, panel(8, 80, 344, 62, CORAL) + txt(180, 102, "10 points", 14, MUT)
        + bold(180, 130, f"{number_of_networks(10):,} networks", 21, CORAL))]
sc.append(g("fade", t_every, txt(180, 168, "one set after another, from nothing", 14, LW)))
for k in range(4):
    y = 180 + k * 24
    body = txt(10, y + 16, f"set {k + 1}", 13, MUT, anchor="start")
    for j in range(5):
        hot = j == 0
        body += chip(66 + j * 57, y, "P R" if hot else "· · ·", "bad" if hot else "panel", 52, 21, 12)
    sc.append(g("up", t_every + 0.3 + 0.35 * k, body))
sc.append(g("fade", t_again + 0.6, caption(f"P to R is judged in {LINK_IN:,} sets.", 0, y=290, color=CORAL, fs=14)))
figs["SetsCost"] = "\n".join(sc)

# ---------- Card 10: the key idea ----------
C = 10
t_start = at(C, "Start with any", default=0.3)
t_look = at(C, "Look only", default=2.0)
t_buy = at(C, "buy the cheapest", default=4.5)
t_rep = at(C, "Repeat until", default=6.0)
t_prim = at(C, "Prim's algorithm", default=8.5)
t_mst = at(C, "minimum spanning tree", default=10.0)
B = Board(y0=34, sy=36)
ki = []
# first the links out of P, then buy P-R, then the links out of P and R, then buy R-Q
out1 = [(PP, k) for k in ALL[1:]]
out2 = [(a, k) for a in (PP, RR) for k in (QQ, SS, TT, UU)]
ki.append(during(t_look, t_rep - 0.2, "".join(B.link(a, b, MUT, 1.6, dash=True) for a, b in out1)))
ki.append(during(t_rep, t_prim - 0.2, "".join(B.link(a, b, MUT, 1.6, dash=True) for a, b in out2)))
ki.append(B.link(PP, RR, LIME, 4.5, "draw", t_buy + 0.2))
ki.append(B.link(RR, QQ, LIME, 4.5, "draw", t_rep + 0.9))
for k, (a, b) in enumerate(BEST[2:]):
    ki.append(B.link(a, b, LIME, 4.5, "draw", t_prim + 0.35 * k))
ki.append(B.nodes())
for k, t in zip([PP, RR, QQ, SS, TT, UU], [t_start, t_buy + 0.7, t_rep + 1.4, t_prim + 0.4, t_prim + 0.75, t_prim + 1.1]):
    ki.append(g("fade", t, B.node(k, "in")))
ki.append(during(t_look, t_rep - 0.2, bold(180, 208, "inside: lime.  outside: white.", 14, LW)))
ki.append(g("fade", t_rep, bold(180, 208, "buy the cheapest way out, again", 14, LW)))
ki.append(g("pop", t_prim, panel(8, 220, 344, 34, None, LIME) + bold(180, 243, "Prim's algorithm", 18, G)))
ki.append(g("up", t_mst, panel(8, 260, 344, 30) + bold(180, 280, "builds a minimum spanning tree", 15, LIME)))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Card 11: why it is safe ----------
C = 11
t_split = at(C, "Split the points", default=0.2)
t_sup = at(C, "Suppose a network", default=2.0)
t_skip = at(C, "skips the cheapest", default=3.0)
t_qt = at(C, "uses Q to T", default=6.0)
t_add = at(C, "Add R to S", default=8.0)
t_loop = at(C, "a loop appears", default=9.5)
t_drop = at(C, "Now drop Q", default=11.0)
t_still = at(C, "Everyone is still", default=12.5)
t_less = at(C, "costs two less", default=14.0)
USED = [(PP, RR), (RR, QQ), (QQ, TT), (SS, TT), (TT, UU)]
assert sum(price(a, b) for a, b in USED) == 20 and price(RR, SS) == 5 and price(QQ, TT) == 7
B = Board(y0=40, sy=34)
mx = B.xy(5.6, 0)[0]
sl = [f'<line class="fade" style="--d:{t_split:.2f}s" x1="{mx:g}" y1="16" x2="{mx:g}" y2="196" stroke="{MUT}" stroke-width="2" stroke-dasharray="3 6"/>',
      txt(mx - 10, 24, "inside", 14, LIME, anchor="end", cls="fade", d=t_split),
      txt(mx + 10, 24, "outside", 14, LW, anchor="start", cls="fade", d=t_split)]
sl.append(B.links([e for e in USED if e != (QQ, TT)]))
sl.append(g("out", t_drop + 0.2, B.link(QQ, TT, LW, 3)))
sl.append(during(t_sup, t_add - 0.2, B.link(RR, SS, LIME, 2.5, dash=True)))
sl.append(B.link(RR, SS, LIME, 4, "draw", t_add + 0.2))
sl.append(during(t_loop, t_drop, B.links([(RR, SS), (SS, TT), (QQ, TT), (RR, QQ)], CORAL, 5)))
sl.append(g("fade", t_drop + 0.5, B.link(QQ, TT, CORAL, 2, dash=True)))
sl.append(g("fade", t_drop + 0.5, B.link(RR, SS, LIME, 4)))
sl.append(g("fade", t_skip, B.tag(RR, SS, LIME)))
sl.append(g("fade", t_qt, B.tag(QQ, TT, CORAL, t=0.64)))
sl.append(B.nodes())
sl.append(g("fade", t_split, B.nodes("in", [PP, QQ, RR])))
sl.append(staged([bold(180, 226, "cheapest link across: R to S, 5", 15, LIME),
                  bold(180, 226, "this network: cost 20", 16, LW),
                  bold(180, 226, "add R to S: 25, with a loop", 16, CORAL),
                  bold(180, 226, "drop Q to T: 25 - 7 = 18", 16, LIME)], [t_skip, t_qt, t_add, t_drop]))
sl.append(g("pop", t_less, panel(8, 240, 344, 44, None, LIME) + bold(180, 259, "still all connected, 2 cheaper", 15, G)
            + bold(180, 277, "so take the cheapest link across", 14, G)))
figs["SafeLink"] = "\n".join(sl)

# ---------- Card 12: round by round ----------
C = 12
t_start = at(C, "Start at P", default=0.2)
t_r1 = at(C, "Five links", default=1.0)
t_p1 = at(C, "P to R is", default=2.5)
t_r2 = at(C, "eight links", default=5.0)
t_p2 = at(C, "R to Q", default=6.5)
t_r3 = at(C, "Next comes", default=8.0)
t_p3 = at(C, "R to S", default=8.5)
t_r4 = at(C, "Then S to T", default=10.0)
t_r5 = at(C, "T to U", default=11.5)
t_each = at(C, "three each", default=12.5)
t_tot = at(C, "The total", default=13.5)
ROUNDS = rescan_trace(POINTS)
T12 = [(t_r1, t_p1 + 0.2), (t_r2, t_p2 + 0.2), (t_r3 - 0.2, t_p3 + 0.4), (t_r4 - 0.5, t_r4 + 0.3), (t_r5 - 0.05, t_each + 0.35)]
for k in range(1, 5):
    assert not MAN or T12[k][0] >= T12[k - 1][1] + 0.3, ("rounds too fast", k, T12)
B = Board(y0=36, sy=34)
rw = []
for k, ((links, (cost, a, b)), (tc, tp)) in enumerate(zip(ROUNDS, T12)):
    end = T12[k + 1][0] - 0.25 if k < 4 else tp + 0.2
    rw.append(during(tc, end, "".join(B.link(x, y, MUT, 1.5, dash=True) for x, y in links)))
for (links, (cost, a, b)), (tc, tp) in zip(ROUNDS, T12):
    rw.append(B.link(a, b, LIME, 4.5, "draw", tp))
    rw.append(g("fade", tp + 0.3, B.tag(a, b, LIME)))
rw.append(B.nodes())
rw.append(g("fade", t_start, B.node(PP, "in")))
for (links, (cost, a, b)), (tc, tp) in zip(ROUNDS, T12):
    rw.append(g("fade", tp + 0.4, B.node(b, "in")))
counts, total = [], 0
for links, _ in ROUNDS:
    total += len(links)
    counts.append(total)
assert counts == [5, 13, 22, 30, 35]
rw.append(panel(8, 224, 168, 62) + txt(92, 244, "links measured", 13))
rw.append(staged([bold(92, 274, str(c), 24, CORAL) for c in [0] + counts], [None] + [t for t, _ in T12]))
spent, running = [0], 0
for _, (cost, a, b) in ROUNDS:
    running += cost
    spent.append(running)
assert spent == [0, 4, 7, 12, 15, 18]
rw.append(panel(184, 224, 168, 62) + txt(268, 244, "total price", 13))
rw.append(staged([bold(268, 274, str(c), 24, LIME) for c in spent], [None] + [p + 0.4 for _, p in T12]))
rw.append(g("fade", t_tot + 0.3, f'<rect x="184" y="224" width="168" height="62" rx="12" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
rounds_lbl = [bold(350, 20, f"round {k}", 14, LW, anchor="end") for k in range(1, 6)]
rw.append(staged(rounds_lbl, [t for t, _ in T12]))
figs["RoundWalk"] = "\n".join(rw)

# ---------- Card 13: measured again ----------
C = 13
t_every = at(C, "Every round", default=0.2)
t_ps = at(C, "P to S", default=4.0)
t_1 = at(C, "round one", default=5.0)
t_2 = at(C, "in round two", default=6.0)
t_3 = at(C, "round three", default=7.5)
t_thou = at(C, "With a thousand", default=9.0)
t_total = at(C, "one hundred and sixty seven", default=10.0)
ac = [g("fade", t_every, f'<rect x="10" y="6" width="13" height="13" rx="3" fill="{LIME}"/>' + txt(28, 17, "new", 13, LIME, anchor="start")
        + f'<rect x="84" y="6" width="13" height="13" rx="3" fill="{CORAL}"/>' + txt(102, 17, "measured before", 13, CORAL, anchor="start"))]
seen = set()
SQ, STEP = 23, 27
where = {}
tr = [t_every + 0.5 * k for k in range(5)]
for k, (links, _) in enumerate(ROUNDS):
    y = 28 + k * 30
    old = [l_ for l_ in links if l_ in seen]
    new = [l_ for l_ in links if l_ not in seen]
    seen.update(links)
    ac.append(txt(10, y + 17, f"round {k + 1}", 13, MUT, anchor="start", cls="fade", d=tr[k]))
    for j, l_ in enumerate(old + new):
        x = 74 + j * STEP
        where[(k, l_)] = (x, y)
        ac.append(g("up", tr[k] + 0.03 * j, f'<rect x="{x}" y="{y}" width="{SQ}" height="{SQ}" rx="4" fill="{CORAL if l_ in old else LIME}"/>'))
    ac.append(txt(352, y + 17, str(len(links)), 14, LW, anchor="end", cls="fade", d=tr[k] + 0.3))
assert len(seen) == 15 == measured_once(6) and sum(len(l_) for l_, _ in ROUNDS) == 35 == measured_again(6)
for k, t in enumerate((t_1, t_2, t_3)):
    x, y = where[(k, (PP, SS))]
    ac.append(g("pop", max(t, tr[4] + 0.5), f'<rect x="{x - 1}" y="{y - 1}" width="{SQ + 2}" height="{SQ + 2}" rx="5" fill="{G}" stroke="{LW}" stroke-width="2"/>'
                + txt(x + SQ / 2, y + 16, "PS", 12, LW, extra=' font-weight="600"')))
ac.append(g("up", t_thou, panel(8, 190, 344, 92, CORAL) + txt(180, 214, "1,000 points", 14, MUT)))
ac.append(g("fade", t_total, bold(180, 247, f"{measured_again(1000):,}", 26, CORAL) + txt(180, 270, "measurements", 14, CORAL)))
figs["AgainCost"] = "\n".join(ac)

# ---------- Card 14: one number per outside point ----------
C = 14
t_for = at(C, "For each outside", default=0.2)
t_cheap = at(C, "price of its cheapest", default=2.0)
t_new = at(C, "When a new point", default=5.0)
t_own = at(C, "measure only its own", default=7.0)
t_smaller = at(C, "whichever is smaller", default=9.0)
t_buy = at(C, "Then buy", default=10.5)
t_twice = at(C, "Nothing old", default=12.0)
B = Board(y0=26, sy=29)
on_ = [B.links([(PP, RR)], LIME, 4)]
on_.append(during(t_cheap, t_smaller + 0.3, B.link(PP, SS, MUT, 2, dash=True)))
on_.append(during(t_cheap, t_smaller + 0.3, B.tag(PP, SS, MUT, t=0.62)))
on_.append(g("fade", t_own, B.link(RR, SS, LIME, 3, dash=True)))
on_.append(g("fade", t_own + 0.3, B.tag(RR, SS, LIME)))
on_.append(B.nodes())
on_.append(B.node(PP, "in"))
on_.append(g("fade", t_new, B.node(RR, "in")))
on_.append(g("fade", t_for, B.ring(SS, LW)))
on_.append(g("up", t_for, panel(8, 164, 344, 76) + bold(20, 188, "number kept for S", 14, LW, anchor="start")))
on_.append(g("fade", t_cheap, txt(20, 210, "from P: 9 steps", 14, MUT, anchor="start")))
on_.append(g("fade", t_own + 0.3, txt(20, 230, "R joined: 5 steps", 14, LIME, anchor="start")))
on_.append(staged([bold(312, 222, "?", 34, MUT), bold(312, 222, "9", 34, LW), bold(312, 222, "5", 34, LIME)],
                  [None, t_cheap + 0.4, t_smaller + 0.3]))
on_.append(g("pop", t_buy, panel(8, 248, 168, 40, None, LIME) + bold(92, 273, "buy the smallest", 15, G)))
on_.append(g("pop", t_twice, panel(184, 248, 168, 40, LIME) + bold(268, 273, "9 is forgotten", 15, LIME)))
figs["OneNumber"] = "\n".join(on_)

# ---------- Cards 15 and 16: the walk with the numbers ----------
STEPS = table_trace(POINTS)
B = Board(y0=24, sy=29)
OUTS = [QQ, RR, SS, TT, UU]
CW = 66


def cellx(k):
    return 16 + (k - 1) * CW


def walk_card(first_pick, picks, changes, pre, shown=None):
    """picks: [(point, time)] bought on this card. changes: (point, time) when its number changes.
    pre: the steps already done before the card. shown: when each first dashed link appears."""
    out = []
    # the table after the steps already done
    table = dict(STEPS[pre - 1][3])
    bought = [STEPS[i][0] for i in range(1, pre)]
    hist = {k: [(None, table[k] if k in table else None)] for k in OUTS}
    pick_t = dict(picks)
    # replay the steps made on this card
    for i in range(pre, pre + len(picks)):
        p, cost, via, after = STEPS[i]
        for k, v in after.items():
            if hist[k][-1][1] != v:
                hist[k].append((changes[(p, k)], v))
    used = {(p, k) for i in range(pre, pre + len(picks)) for p in [STEPS[i][0]] for k, v in STEPS[i][3].items()
            if v[1] == p}
    assert set(changes) == used, (changes.keys(), used)
    # best links: dashed while waiting, solid once bought
    for k in OUTS:
        if k in bought:
            continue
        h = hist[k]
        for i, (t, v) in enumerate(h):
            if v is None:
                continue
            c, frm = v
            stop = h[i + 1][0] - 0.3 if i + 1 < len(h) else (pick_t.get(k) + 0.2 if k in pick_t else None)
            body = B.link(frm, k, MUT, 1.8, dash=True)
            if t is None and shown:
                t = shown[k]
            if t is not None:
                body = g("fade", t, body)
            if stop is not None:
                body = g("out", stop, body)
            out.append(body)
    for i in range(1, pre):
        p, cost, via, _ = STEPS[i]
        out.append(B.link(via, p, LIME, 4.5) + B.tag(via, p, LIME))
    for p, t in picks:
        via = next(s for s in STEPS if s[0] == p)[2]
        out.append(B.link(via, p, LIME, 4.5, "draw", t))
        out.append(g("fade", t + 0.3, B.tag(via, p, LIME)))
    out.append(B.nodes())
    out.append(B.nodes("in", [PP] + bought))
    for p, t in picks:
        out.append(g("fade", t + 0.4, B.node(p, "in")))
    # the row of numbers
    out.append(txt(8, 165, "cheapest link into the network", 13, MUT, anchor="start"))
    for k in OUTS:
        x = cellx(k)
        out.append(bold(x + 30, 186, NAMES[k], 15, LW))
        out.append(panel(x, 192, 60, 46, MID, rx=8))
        states, times = [], []
        for t, v in hist[k]:
            if v is None:
                states.append(bold(x + 30, 222, "?", 20, MUT))
            else:
                states.append(bold(x + 30, 215, str(v[0]), 21, LW) + txt(x + 30, 232, "via " + NAMES[v[1]], 12, MUT))
            times.append(t)
        if k not in bought:
            body = staged(states, times)
            if k in pick_t:
                body = g("out", pick_t[k] + 0.5, body)
            out.append(body)
        for t, _ in hist[k][1:]:
            out.append(during(t, t + 0.8, f'<rect x="{x}" y="192" width="60" height="46" rx="8" fill="{LIME}" opacity=".35"/>'))
        done = f'<rect x="{x}" y="192" width="60" height="46" rx="8" fill="{LIME}"/>' + bold(x + 30, 221, "in ✓", 15, G)
        if k in bought:
            out.append(done)
        elif k in pick_t:
            t = pick_t[k]
            out.append(during(t - 0.7, t + 0.5, f'<rect x="{x - 2}" y="190" width="64" height="50" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>'))
            out.append(g("fade", t + 0.82, done))
    return out


C = 15
t_from = at(C, "From P", default=0.2)
t_vals = [at(C, "Q needs five", default=1.0), at(C, "R four", default=2.0), at(C, "S nine", default=2.8),
          at(C, "T twelve", default=3.6), at(C, "U fifteen", default=4.4)]
t_small = at(C, "R is smallest", default=5.5)
t_buyr = at(C, "so buy it", default=6.8)
t_q3 = at(C, "Q to three", default=8.5)
t_s5 = at(C, "S to five", default=9.5)
t_t8 = at(C, "T to eight", default=10.5)
t_u11 = at(C, "U to eleven", default=11.5)
t_qn = at(C, "Q is next", default=13.0)
t_t7 = at(C, "T to seven", default=14.5)
t_u10 = at(C, "U to ten", default=15.5)
ch15 = {(RR, QQ): t_q3, (RR, SS): t_s5, (RR, TT): t_t8, (RR, UU): t_u11, (QQ, TT): t_t7, (QQ, UU): t_u10}
# before this card only P is in: its numbers appear one word at a time
assert STEPS[0][3] == {QQ: (5, PP), RR: (4, PP), SS: (9, PP), TT: (12, PP), UU: (15, PP)}


def walk_from_p():
    out = walk_card(None, [(RR, t_buyr), (QQ, t_qn + 0.4)], ch15, 1, dict(zip(OUTS, t_vals)))
    body = "\n".join(out)
    return body


ws = walk_from_p()
# the first numbers and their dashed links arrive with the words, so hide them until then
for k, t in zip(OUTS, t_vals):
    x = cellx(k)
    ws += "\n" + g("out", t, f'<rect x="{x + 2}" y="194" width="56" height="42" rx="7" fill="{P}"/>' + bold(x + 30, 222, "?", 20, MUT))
ws += "\n" + during(t_from, t_vals[0] - 0.1, B.ring(PP, LW))
total15 = [bold(180, 272, f"total: {v}", 17, LIME) for v in (0, 4, 7)]
ws += "\n" + staged(total15, [None, t_buyr + 0.5, t_qn + 0.9])
figs["WalkStart"] = ws

C = 16
t_snow = at(C, "S is now", default=0.2)
t_buys = at(C, "at five", default=1.5)
t_t3 = at(C, "T to three", default=3.0)
t_u6 = at(C, "U to six", default=4.0)
t_tj = at(C, "T joins", default=5.5)
t_u3 = at(C, "U to three", default=7.0)
t_uj = at(C, "Then U joins", default=8.5)
t_sum = [at(C, "Four, three", default=10.0), at(C, "Four, three", default=10.0) + 0.45, at(C, "five, three", default=11.0),
         at(C, "five, three", default=11.0) + 0.45, at(C, "and three add", default=12.0) + 0.25]
t_18 = at(C, "eighteen", default=13.0)
ch16 = {(SS, TT): t_t3, (SS, UU): t_u6, (TT, UU): t_u3}
wf = "\n".join(walk_card(None, [(SS, t_buys), (TT, t_tj + 0.3), (UU, t_uj + 0.3)], ch16, 3))
total16 = [bold(180, 272, f"total: {v}", 17, LIME) for v in (7, 12, 15, 18)]
wf += "\n" + g("out", t_sum[0] - 0.3, staged(total16, [None, t_buys + 0.5, t_tj + 0.8, t_uj + 0.8]))
sumline = []
for i, (t, v) in enumerate(zip(t_sum, [price(a, b) for a, b in BEST])):
    x = 24 + i * 52
    sumline.append(g("pop", t, chip(x, 253, str(v), "loop", 36, 30, 16)))
    if i < 4:
        sumline.append(g("fade", t + 0.2, bold(x + 44, 273, "+", 16, MUT)))
assert [price(a, b) for a, b in BEST] == [4, 3, 5, 3, 3]
sumline.append(g("pop", t_18, chip(292, 250, "= 18", "hit", 60, 36, 18)))
wf += "\n" + "".join(sumline)
figs["WalkFinish"] = wf

# ---------- Card 17: the code, built from solution.py itself ----------
SRC = open(os.path.join(HERE, "solution.py")).read().split("\n")
i0 = SRC.index("def min_cost_connect_points(points):")
CODE = SRC[i0:SRC.index("    return total", i0) + 1]
KW = {"def", "for", "in", "while", "return"}


def colour(line):
    parts = re.split(r"(\s+)", line)
    merged = []
    for p_ in parts:
        c = LIME if p_ in KW else LW
        if merged and merged[-1][1] == c:
            merged[-1] = (merged[-1][0] + p_, c)
        else:
            merged.append((p_, c))
    return merged


def code_window(lines, y0=8, lh=17, hl=()):
    h = 44 + (len(lines) - 1) * lh + 14
    assert y0 + h <= 291, ("code window too tall", y0 + h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 15}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 15}" r="4" fill="{LIME}"/>']
    for idx, t0, t1 in hl:
        y = y0 + 40 + idx[0] * lh
        rect = f'<rect x="14" y="{y - 13}" width="332" height="{lh * len(idx)}" rx="4" fill="{MID}"/>'
        out.append(during(t0, t1, rect) if t1 else g("fade", t0, rect))
    for i, l_ in enumerate(lines):
        y = y0 + 40 + i * lh
        x = 20 + 16 * ((len(l_) - len(l_.lstrip())) // 4)
        s = l_.strip()
        assert x + 7.85 * len(s) <= 348, ("code line too wide", s, x + 7.85 * len(s))
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in colour(s))
        out.append(f'<text class="fade code" style="--d:{0.2 + 0.06 * i:.2f}s" x="{x:g}" y="{y}" font-size="13" fill="{LW}">{spans}</text>')
    return "\n".join(out)


C = 17
t_best = at(C, "Best holds", default=0.3)
t_zero = at(C, "The first point", default=3.0)
t_take = at(C, "Take out", default=5.0)
t_meas = at(C, "Then measure", default=8.0)
t_keep = at(C, "keep the smaller", default=10.0)


def line_no(text):
    return next(i for i, l_ in enumerate(CODE) if l_.strip().startswith(text))


assert line_no("p = min") + 1 == line_no("total +=") and line_no("x, y") + 1 == line_no("d = abs")
figs["CodeCard"] = code_window(CODE, hl=[((line_no("best = "),), t_best, t_zero - 0.2),
                                         ((line_no("best[0]"),), t_zero, t_take - 0.2),
                                         ((line_no("p = min"), line_no("total +=")), t_take, t_meas - 0.2),
                                         ((line_no("for q"), line_no("x, y"), line_no("d = abs")), t_meas, t_keep - 0.2),
                                         ((line_no("best[q]"),), t_keep, None)])

# ---------- Card 18: the cost ----------
C = 18
t_hope = at(C, "Trying every set", default=0.2)
t_again = at(C, "Measuring all over", default=2.5)
t_one = at(C, "One number per", default=7.0)
t_n2 = at(C, "Time grows", default=10.0)
t_mem = at(C, "extra memory", default=12.0)
AG, ONCE = measured_again(1000), measured_once(1000)
assert len(str(number_of_networks(1000))) == 2995
cb = [txt(10, 20, "1,000 points, bars to scale", 13, MUT, anchor="start")]
cb.append(g("fade", t_hope, txt(8, 46, "try every set", 14, LW, anchor="start") + bold(352, 46, "off any chart", 14, CORAL, anchor="end")))
cb.append(f'<path class="draw" style="--d:{t_hope + 0.3:.2f}s" pathLength="1" d="M8 66 L340 66" stroke="{CORAL}" stroke-width="20" fill="none"/>')
cb.append(g("fade", t_hope + 1.2, f'<path d="M340 52 L354 66 L340 80 Z" fill="{CORAL}"/>' + bold(176, 71, "a 2,995 digit number of networks", 13, INK)))
for y, label, total, col, t in [(100, "measure all again", AG, CORAL, t_again), (162, "one number per point", ONCE, LIME, t_one)]:
    w = max(344 * total / AG, 2)
    cb.append(g("fade", t, txt(8, y + 12, label, 14, LW, anchor="start") + bold(352, y + 12, f"{total:,}", 16, col, anchor="end")))
    cb.append(f'<rect class="grow" style="--d:{t + 0.3:.2f}s" x="8" y="{y + 20}" width="{w:.1f}" height="24" rx="1" fill="{col}"/>')
cb.append(g("fade", t_one + 0.8, txt(20, 198, "about 333 times fewer", 13, MUT, anchor="start")))
cb.append(g("up", t_n2, panel(8, 228, 168, 56, LIME) + txt(92, 250, "time", 13) + bold(92, 272, "grows with n²", 16, LIME)))
cb.append(g("up", t_mem, panel(184, 228, 168, 56, LIME) + txt(268, 250, "extra memory", 13) + bold(268, 272, "grows with n", 16, LIME)))
figs["CostBars"] = "\n".join(cb)

# ---------- Card 19: sort every link first ----------
C = 19
t_take = at(C, "Take links", default=0.2)
t_skip = at(C, "skip any", default=2.0)
t_pq = at(C, "P to Q is", default=4.0)
t_kr = at(C, "Kruskal's algorithm", default=6.0)
t_uf = at(C, "union-find pattern", default=7.0)
t_but = at(C, "But it must", default=11.0)
KR = sorted_trace(POINTS)
assert [(c, a, b, ok) for c, a, b, ok in KR] == [(3, QQ, RR, True), (3, SS, TT, True), (3, TT, UU, True), (4, PP, RR, True),
                                                 (5, PP, QQ, False), (5, RR, SS, True)]
times = [t_take + 0.4, t_take + 0.9, t_take + 1.4, max(t_skip, t_take + 1.9), t_pq, t_pq + 1.0]
B = Board(y0=28, sy=30)
sv = []
for (c, a, b, ok), t in zip(KR, times):
    if ok:
        sv.append(B.link(a, b, LIME, 4, "draw", t))
        sv.append(g("fade", t + 0.3, B.tag(a, b, LIME)))
    else:
        sv.append(g("fade", t, B.link(a, b, CORAL, 3, dash=True) + B.tag(a, b, CORAL)))
sv.append(B.nodes())
sv.append(txt(10, 172, "links, cheapest first", 13, MUT, anchor="start", cls="fade", d=t_take))
for i, ((c, a, b, ok), t) in enumerate(zip(KR, times)):
    x = 8 + i * 58
    sv.append(g("up", t_take + 0.08 * i, chip(x, 180, nm(a, b), "panel", 54, 26) + txt(x + 27, 222, str(c), 13, MUT)))
    sv.append(g("fade", t, chip(x, 180, nm(a, b), "hit" if ok else "bad", 54, 26)))
sv.append(during(t_pq + 0.3, t_kr, bold(180, 247, "P and Q already connected: skip", 14, CORAL)))
sv.append(g("fade", t_kr + 0.3, bold(180, 247, "Kruskal: 3 + 3 + 3 + 4 + 5 = 18", 15, LIME)))
sv.append(g("fade", t_uf + 0.4, txt(180, 266, "union-find: Coding Patterns part 23", 13, MUT)))
sv.append(g("pop", t_but + 0.3, f'<rect x="8" y="272" width="344" height="24" rx="8" fill="{CORAL}"/>' + bold(180, 289, f"sorts and holds {measured_once(1000):,} links", 13, INK)))
figs["SortedView"] = "\n".join(sv)

# ---------- Card 20: watch out ----------
C = 20
t_slip = at(C, "A common slip", default=0.2)
t_new = at(C, "new distance", default=2.5)
t_then = at(C, "only the newest", default=4.5)
t_chain = at(C, "one long chain", default=6.0)
t_cost = at(C, "costs twenty three", default=8.0)
t_keep = at(C, "Always keep", default=11.0)
assert overwrite_the_number(POINTS) == 23
B = Board(y0=28, sy=30)
ks = []
ks.append("".join(B.link(a, b, CORAL, 4, "draw", t_then + 0.35 * k) for k, (a, b) in enumerate(CHAIN)))
ks.append("".join(g("fade", t_then + 0.35 * k + 0.3, tag) for k, tag in enumerate(chain_tags(B, CORAL))))
ks.append(B.nodes())
ks.append(g("fade", t_slip + 0.3, panel(8, 168, 344, 38, CORAL) + bold(22, 193, "✗", 16, CORAL, anchor="start")
            + codet(46, 192, "best[q] = d", 13, LW, anchor="start")))
ks.append(g("fade", t_cost, bold(340, 193, "cost 23", 16, CORAL, anchor="end")))
good = next(l_.strip() for l_ in CODE if l_.strip().startswith("best[q] ="))
assert good == "best[q] = min(best[q], d)"
ks.append(g("up", t_keep, panel(8, 214, 344, 38, LIME) + bold(22, 239, "✓", 16, LIME, anchor="start")
            + codet(46, 238, good, 13, LW, anchor="start")))
ks.append(g("fade", t_keep + 0.4, bold(340, 239, "18", 16, LIME, anchor="end")))
ks.append(g("fade", t_keep + 0.8, caption("A link found earlier can still win.", 0, y=282, color=MUT)))
figs["KeepSmaller"] = "\n".join(ks)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    for tag in re.findall(r"<[^>]+>", body):
        assert tag.count(" class=") <= 1, (name, tag)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
