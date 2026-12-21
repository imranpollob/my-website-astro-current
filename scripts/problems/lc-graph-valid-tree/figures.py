"""Generate the lc-graph-valid-tree short's figures (inner SVG only, no braces).

    python3 -I scripts/problems/lc-graph-valid-tree/figures.py src/components/shorts/figures/lc-graph-valid-tree

The traces come from the tested module solution.py. The walk timings come from the narration's
word timings (public/shorts/lc-graph-valid-tree/audio/manifest.json) when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (LOOP, N, TOO_FEW, TOO_MANY, TREE, find_steps, search_steps, search_trace,  # noqa: E402
                      union_trace, valid_tree, valid_tree_search)

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "lc-graph-valid-tree", "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None
missing = []


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(card, phrase, occ=1, default=1.0, end=False):
    """Start time (or end time) of a phrase in a card's narration. Card 1 is the cover."""
    if not MAN:
        missing.append(phrase)
        return default
    c = MAN["cards"][card - 1]
    toks = [_norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    p = [_norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (card, phrase, hits)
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


def codet(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, extra=""):
    """Text in the code font (class code); `cls` adds an animation class."""
    c = ("code " + cls).strip()
    a = f' class="{c}"' + (f' style="--d:{d:.2f}s"' if d is not None else "")
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}" font-weight="600"{extra}>{esc(s)}</text>'


def caption(text, d, y=288, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def staged(states, times):
    """states[k] (SVG strings) shows from times[k]; each is gone (0.3s) before the next fades in."""
    out = []
    for k, (s, t) in enumerate(zip(states, times)):
        el = g("fade", t, s) if t is not None else s
        if k < len(states) - 1:
            el = g("out", times[k + 1] - 0.32, el)
        out.append(el)
    return "\n".join(out)


def code_window(lines, y0=6, h=None, fs=13, lh=19, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent, [(text, color), ...]); indent is in levels (16px) or ('col', chars)."""
    h = h or (44 + (len(lines) - 1) * lh + 14)
    assert y0 + h <= 294, ("code window too tall", y0 + h)
    hl_d = hl_d if hl_d is not None else d0 + 0.1 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        x = 22 + (7.85 * ind[1] if isinstance(ind, tuple) else 16 * ind)
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl_d:.2f}s" x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        width = x + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{x:g}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- the towns and roads ----------
R = 17
# the six-town map that is a tree: roads 0-1, 2-3, 1-3, 3-4, 4-5
POS_TREE = {0: (34, 70), 1: (104, 70), 3: (174, 70), 4: (244, 70), 5: (314, 70), 2: (174, 130)}
# the map with a loop: a triangle 0-1-2, and a path 3-4-5
POS_LOOP = {0: (52, 66), 1: (124, 66), 2: (88, 128), 3: (216, 66), 4: (288, 66), 5: (252, 128)}
ALL = list(range(N))


def town(c, state="on", pos=POS_TREE, r=R, fs=16):
    x, y = pos[c]
    fill, ink, stroke = {"on": (LW, G, LW), "dim": (P, MUT, MID), "hit": (LIME, G, LIME), "bad": (CORAL, INK, CORAL),
                         "ring": (G, LW, LIME), "plain": (MID, LW, MID)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + fs * 0.34:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{c}</text>')


def dot(c, pos, r=9, state="on"):
    x, y = pos[c]
    fill = {"on": LW, "plain": MUT}[state]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'


def ring(c, pos=POS_TREE, color=LIME, pad=5, r=R):
    x, y = pos[c]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r + pad}" fill="none" stroke="{color}" stroke-width="2.5"/>'


def road(a, b, pos=POS_TREE, color=LW, width=3, cls="", d=None, arc=0.0, dash=False):
    """An undirected road. `arc` bends it sideways (the control point sits `arc` px off the middle)."""
    (x1, y1), (x2, y2) = pos[a], pos[b]
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    path = f'M{x1:g} {y1:g} L{x2:g} {y2:g}' if not arc else f'M{x1:g} {y1:g} Q{mx - dy / L * arc:.1f} {my + dx / L * arc:.1f} {x2:g} {y2:g}'
    da = ' stroke-dasharray="6 5"' if dash else ""
    if cls == "draw":
        return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" '
                f'stroke-width="{width}" stroke-linecap="round"/>')
    a_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<path{a_} d="{path}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}/>'


def arrow(a, b, pos, color=LW, width=2.4, cls="", d=None, r=R):
    """A directed arrow a -> b, from circle edge to circle edge (a town points to its parent)."""
    (x1, y1), (x2, y2) = pos[a], pos[b]
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    sx, sy = x1 + ux * (r + 2), y1 + uy * (r + 2)
    ex, ey = x2 - ux * (r + 3), y2 - uy * (r + 3)
    hx, hy = ex - ux * 9, ey - uy * 9
    px, py = -uy * 5, ux * 5
    a_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a_}><path d="M{sx:.1f} {sy:.1f} L{hx:.1f} {hy:.1f}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<path d="M{ex:.1f} {ey:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z" fill="{color}"/></g>')


def chip(x, y, label, state="panel", w=58, h=26, fs=13):
    fill, ink = {"panel": (P, LW), "hit": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{MID}" stroke-width="1.5"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.35:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(label)}</text>')


def rl(a, b):
    return f"[{a},{b}]"


def verdict(x, y, w, h, word, sub, ok=True, d=0.0):
    fill, ink = (LIME, G) if ok else (CORAL, INK)
    return g("pop", d, f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}"/>'
             + bold(x + w / 2, y + h / 2 - 2, word, 22, ink) + txt(x + w / 2, y + h / 2 + 18, sub, 13, ink))


figs = {}
assert valid_tree(N, TREE) and valid_tree_search(N, TREE)
assert not valid_tree(N, LOOP) and not valid_tree(N, TOO_MANY) and not valid_tree(N, TOO_FEW)
TRACE = union_trace(N, TREE)
TRACE_LOOP = union_trace(N, LOOP)
SEARCH = search_trace(N, TREE)
SEARCH_LOOP = search_trace(N, LOOP)
assert [len(o) for _, _, o, _ in SEARCH] == [1, 1, 2, 4, 5]
assert [len(o) for _, _, o, _ in SEARCH_LOOP] == [1, 2, 3] and SEARCH_LOOP[-1][3]
LINE7 = [[i, i + 1] for i in range(6)]
assert search_steps(7, LINE7) == 21
LINE2000 = [[i, i + 1] for i in range(1999)]
S2000, F2000 = search_steps(2000, LINE2000), find_steps(2000, LINE2000)
assert (S2000, F2000) == (1_999_000, 1998)


def draw_map(pos, roads, state="on"):
    """Static roads, then the towns on top."""
    return "\n".join(road(a, b, pos) for a, b in roads) + "\n" + "\n".join(town(c, state, pos) for c in ALL)


# ---------- Cover ----------
cv = [draw_map(POS_TREE, TREE)]
cv.append(txt(8, 166, "n = 6, and the roads", 13, MUT, anchor="start"))
for i, (a, b) in enumerate(TREE):
    x, y = 8 + (i % 3) * 64, 176 + (i // 3) * 32
    cv.append(g("fade", 0.4 + 0.12 * i, chip(x, y, rl(a, b))))
cv.append(verdict(212, 176, 140, 58, "true", "a valid tree", True, 1.0))
cv.append(g("pop", 1.8, f'<rect x="8" y="246" width="344" height="40" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + bold(180, 271, "add [0,5] and it is false", 16, CORAL)))
figs["Cover"] = "\n".join(cv)

# ---------- Card 2: the problem ----------
C = 2
t_six = at(C, "Six towns", default=0.2)
t_road = at(C, "A road joins", default=3.0)
t_two = at(C, "two things hold", default=7.0)
t_trav = at(C, "You can travel", default=9.0)
t_loop = at(C, "And no roads", default=12.0)
p = []
for k, (a, b) in enumerate(TREE):
    p.append(road(a, b, POS_TREE, LW, 3, "draw", t_road + 0.5 * k))
for k, c in enumerate([0, 1, 3, 4, 5, 2]):
    p.append(g("pop", t_six + 0.15 * k, town(c)))
route = [(0, 1), (1, 3), (3, 4), (4, 5)]
p.append(g("out", t_trav + 3.2, g("fade", t_trav + 0.1, "".join(road(a, b, POS_TREE, LIME, 5) for a, b in route)
                                  + town(0, "hit") + town(1, "hit") + town(3, "hit") + town(4, "hit") + town(5, "hit"))))
p.append(txt(180, 168, "any town to any other", 13, MUT, cls="fade", d=t_trav))
p.append(g("pop", t_trav + 2.4, f'<rect x="8" y="182" width="168" height="44" rx="12" fill="{LIME}"/>' + bold(92, 210, "all reachable", 16, G)))
p.append(g("pop", t_loop + 0.6, f'<rect x="184" y="182" width="168" height="44" rx="12" fill="{LIME}"/>' + bold(268, 210, "no loop", 16, G)))
p.append(g("fade", t_loop + 1.6, caption("Both hold: true.", 0, y=262)))
figs["TheProblem"] = "\n".join(p)

# ---------- Card 3: two ways to break it ----------
C = 3
t_take = at(C, "Take a road", default=0.5)
t_add = at(C, "Add a road", default=4.5)
t_false = at(C, "Either one", default=9.0)
MP = {0: (22, 78), 1: (55, 78), 3: (88, 78), 4: (121, 78), 5: (154, 78), 2: (88, 118)}


def mini(x0, y0):
    return {c: (x0 + px, y0 + py) for c, (px, py) in MP.items()}


def panel(x, title, d):
    return g("up", d, f'<rect x="{x}" y="8" width="168" height="196" rx="12" fill="{P}"/>' + bold(x + 84, 32, title, 15, LW))


pa, pb = mini(8, 8), mini(184, 8)
b3 = [panel(8, "a road taken away", 0.2), panel(184, "a road added", 0.2)]
for a, b in TREE:
    if (a, b) == (3, 4):
        b3.append(g("fade", t_take, road(a, b, pa, MID, 3, dash=True)))
        b3.append(g("out", t_take, road(a, b, pa, LW, 3)))
    else:
        b3.append(road(a, b, pa, LW, 3))
    b3.append(road(a, b, pb, LW, 3))
b3.append(road(0, 5, pb, CORAL, 3, "draw", t_add, arc=-52))
for c in ALL:
    b3.append(town(c, "on", pa, 11, 12))
    b3.append(town(c, "on", pb, 11, 12))
b3.append(g("fade", t_take + 0.3, "".join(town(c, "bad", pa, 11, 12) for c in (4, 5))))
b3.append(g("fade", t_take + 0.6, txt(8 + 126, 150, "cut off", 14, CORAL)))
b3.append(g("fade", t_add + 0.9, txt(184 + 88, 150, "a second route", 14, CORAL)))
b3.append(g("fade", t_add + 1.1, txt(184 + 88, 170, "a loop", 14, CORAL)))
b3.append(verdict(8, 214, 344, 64, "false", "either break gives false", False, t_false))
figs["TwoBreaks"] = "\n".join(b3)

# ---------- Card 4: the rules ----------
C = 4
t_big = at(C, "There can be", default=0.3)
t_self = at(C, "A road never joins", default=4.5)
t_both = at(C, "A road works both ways", default=9.0)
t_many = at(C, "With this many", default=13.0)
rl4 = []
rl4.append(g("up", t_big, f'<rect x="8" y="8" width="168" height="62" rx="12" fill="{P}"/>' + txt(92, 30, "at most", 13, MUT) + bold(92, 56, "2,000 towns", 18, LIME)))
rl4.append(g("up", t_big + 0.3, f'<rect x="184" y="8" width="168" height="62" rx="12" fill="{P}"/>' + txt(268, 30, "at most", 13, MUT) + bold(268, 56, "5,000 roads", 18, LIME)))
sp = {0: (60, 122), 1: (150, 122)}
rl4.append(g("up", t_self, f'<rect x="8" y="82" width="344" height="84" rx="12" fill="{P}"/>'
             + road(0, 1, sp, CORAL, 3, arc=0) + town(0, "bad", sp) + town(1, "bad", sp)
             + bold(206, 112, "no repeats,", 14, LW, anchor="start") + bold(206, 132, "no self roads", 14, LW, anchor="start")
             + txt(206, 152, "so a road is new", 13, LIME, anchor="start")))
sp2 = {0: (60, 218), 1: (150, 218)}
rl4.append(g("up", t_both, f'<rect x="8" y="176" width="344" height="84" rx="12" fill="{P}"/>'
             + road(0, 1, sp2, LW, 3) + town(0, "on", sp2) + town(1, "on", sp2)
             + codet(206, 208, "[0,1]", 15, LIME, "start") + codet(206, 228, "is [1,0]", 15, LIME, "start")
             + txt(206, 248, "both ways", 13, MUT, anchor="start")))
rl4.append(caption("With this many roads, steps matter.", t_many, y=282))
figs["TheRules"] = "\n".join(rl4)

# ---------- Card 5: how many roads join six towns ----------
C = 5
t_start = at(C, "Start with six", default=0.3)
t_each = at(C, "Each road can join", default=3.5)
t_count = at(C, "Count the groups", default=8.0)
t_q = at(C, "leave one group", default=11.7)
gap = 1.4
tr = [t_each + 0.1 + gap * k for k in range(5)]
assert not MAN or tr[-1] + 0.6 < t_q + 0.3, (tr, t_q)
c5 = []
for a, b in TREE:
    k = TREE.index([a, b])
    c5.append(road(a, b, POS_TREE, LW, 3, "draw", tr[k]))
for c in ALL:
    c5.append(g("pop", t_start + 0.12 * c, town(c)))
for k, (a, b) in enumerate(TREE):
    c5.append(g("out", tr[k] + 0.9, g("fade", tr[k] + 0.05, ring(a) + ring(b))))
groups = [6, 5, 4, 3, 2, 1]
c5.append(f'<rect x="8" y="164" width="344" height="76" rx="12" fill="{P}"/>')
c5.append(txt(180, 188, "groups", 14, MUT))
c5.append(staged([bold(180, 228, str(v), 34, LIME) for v in groups], [t_start + 0.8] + [tr[k] + 0.5 for k in range(5)]))
c5.append(g("pop", t_q, f'<rect x="8" y="250" width="344" height="36" rx="10" fill="{LIME}"/>' + bold(180, 275, "how many roads?", 17, G)))
figs["CountJoins"] = "\n".join(c5)

# ---------- Card 6: a sixth road ----------
C = 6
t_six6 = at(C, "Add a sixth road", default=0.3)
t_in = at(C, "Both towns", default=4.0)
t_go = at(C, "Does the count", default=7.5)
t_made = at(C, "What did that road", default=11.0)
c6 = [draw_map(POS_TREE, TREE)]
c6[0] = "\n".join(road(a, b, POS_TREE) for a, b in TREE)
c6.append(road(0, 5, POS_TREE, CORAL, 3, "draw", t_six6 + 0.3, arc=-62))
c6.append("\n".join(town(c) for c in ALL))
c6.append(g("out", t_go - 0.4, g("fade", t_in, "".join(town(c, "hit") for c in ALL))))
c6.append(g("pop", t_in, txt(180, 166, "one group", 14, LIME)))
c6.append(f'<rect x="8" y="180" width="168" height="62" rx="12" fill="{P}"/>')
c6.append(txt(92, 202, "groups", 14, MUT))
c6.append(bold(92, 232, "1", 26, LIME))
c6.append(g("pop", t_go, g("shake", 0, f'<rect x="184" y="180" width="168" height="62" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
                           + txt(268, 202, "count after", 14, MUT) + bold(268, 232, "still 1", 26, CORAL))))
c6.append(g("fade", t_made, "".join(town(c, "bad") for c in (0, 5)) + caption("A second route: a loop.", 0, y=272, color=CORAL)))
figs["ExtraRoad"] = "\n".join(c6)

# ---------- Card 8: search before adding each road ----------
C = 8
t_before = at(C, "Add the roads", default=2.0)
t_fifth = at(C, "The fifth search", default=14.0)
GAP8 = (t_fifth - t_before) / 4
assert GAP8 >= 2.1, GAP8
T8 = [t_before + GAP8 * k for k in range(5)]
c8 = []
# roads present at the end
for k, (a, b) in enumerate(TREE):
    c8.append(road(a, b, POS_TREE, LW, 3, "draw", T8[k] + 0.28 * len(SEARCH[k][2]) + 0.35))
c8.append("\n".join(town(c) for c in ALL))
for k, (a, b, met, found) in enumerate(SEARCH):
    t0 = T8[k]
    for j, c in enumerate(met):
        c8.append(g("out", min(t0 + 0.28 * len(met) + 0.8, t0 + GAP8 - 0.3), g("fade", t0 + 0.28 * j, town(c, "hit") + (ring(c) if j == 0 else ""))))
    # a column of the tally
x = 8
for k, (a, b, met, found) in enumerate(SEARCH):
    cx = 8 + k * 68
    t0 = T8[k]
    c8.append(f'<rect x="{cx}" y="164" width="64" height="64" rx="10" fill="{P}" stroke="{MID}" stroke-width="1.5"/>')
    c8.append(g("fade", t0, codet(cx + 32, 186, f"{a}-{b}", 14, LW)))
    c8.append(g("pop", t0 + 0.28 * len(met), bold(cx + 32, 212, str(len(met)), 20, LIME)))
    c8.append(g("out", t0 + GAP8 - 0.1, g("fade", t0, f'<rect x="{cx}" y="164" width="64" height="64" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>')) if k < 4 else
              g("fade", t0, f'<rect x="{cx}" y="164" width="64" height="64" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
c8.append(txt(180, 250, "towns met by each search", 13, MUT, cls="fade", d=T8[0]))
c8.append(g("pop", T8[4] + 0.28 * 5 + 0.4, bold(180, 278, "no route each time: true", 15, LIME)))
figs["SearchFirst"] = "\n".join(c8)

# ---------- Card 9: a route found means a loop ----------
C = 9
t_map = at(C, "Try another map", default=0.3)
t_r1 = at(C, "zero to one", default=2.0)
t_r2 = at(C, "one to two", default=4.0)
t_r3 = at(C, "two to zero", default=6.0)
t_s = at(C, "search from two", default=9.0)
t_reach = at(C, "It reaches one", default=11.0)
t_then0 = at(C, "then zero", default=12.0)
t_ex = at(C, "A route already exists", default=14.0)
t_ret = at(C, "Return false", default=17.0)
c9 = []
c9.append(road(0, 1, POS_LOOP, LW, 3, "draw", t_r1))
c9.append(road(1, 2, POS_LOOP, LW, 3, "draw", t_r2))
c9.append(road(3, 4, POS_LOOP, MID, 3, dash=True))
c9.append(road(4, 5, POS_LOOP, MID, 3, dash=True))
c9.append(g("fade", t_r3, road(2, 0, POS_LOOP, LIME, 3, dash=True)))
c9.append(g("fade", t_s + 0.1, road(2, 1, POS_LOOP, LIME, 5)))
c9.append(g("fade", t_then0 , road(1, 0, POS_LOOP, LIME, 5)))
c9.append("\n".join(town(c, "on", POS_LOOP) if c < 3 else town(c, "dim", POS_LOOP) for c in ALL))
for c, t in [(2, t_s), (1, t_reach), (0, t_then0)]:
    c9.append(g("fade", t, town(c, "hit", POS_LOOP) + (ring(c, POS_LOOP) if c == 2 else "")))
c9.append(g("fade", t_ex, road(2, 0, POS_LOOP, CORAL, 4) + town(0, "bad", POS_LOOP) + town(2, "bad", POS_LOOP)))
c9.append(txt(8, 172, "road to add:", 13, MUT, anchor="start", cls="fade", d=t_r3))
c9.append(g("fade", t_r3, chip(104, 154, "[2,0]", "panel", 58)))
c9.append(g("fade", t_s, txt(8, 212, "search from 2:", 13, MUT, anchor="start")))
for j, (c, t) in enumerate([(2, t_s), (1, t_reach), (0, t_then0)]):
    c9.append(g("pop", t, chip(112 + j * 46, 196, str(c), "hit" if c != 0 else "bad", 40)))
c9.append(g("fade", t_ex, txt(8, 244, "found 0: a route exists", 14, CORAL, anchor="start")))
c9.append(verdict(222, 224, 130, 56, "false", "a loop", False, t_ret))
c9.append(g("fade", t_ret + 0.5, txt(8, 276, "the other roads are never read", 13, MUT, anchor="start")))
figs["SearchLoop"] = "\n".join(c9)

# ---------- Card 10: the cost of searching again ----------
C = 10
t_eachs = at(C, "Each search walks", default=0.3)
t_line = at(C, "Say the roads", default=5.0)
t_longer = at(C, "Every search is one", default=8.0)
t_two = at(C, "For two thousand", default=12.0)
c10 = []
SQ, SG = 22, 3
for k in range(6):
    y = 14 + k * 26
    t = t_eachs + 0.35 * k if k < 2 else t_line + 0.55 * (k - 1)
    c10.append(txt(8, y + 16, f"search {k + 1}", 13, MUT, anchor="start", cls="fade", d=t))
    for j in range(k + 1):
        new = j == k
        c10.append(g("up", t + 0.04 * j, f'<rect x="{82 + j * (SQ + SG)}" y="{y}" width="{SQ}" height="{SQ}" rx="4" fill="{LIME if new else CORAL}"/>'))
c10.append(g("fade", t_longer, txt(352, 40, "new town", 13, LIME, anchor="end") + txt(352, 58, "walked before", 13, CORAL, anchor="end")))
c10.append(g("pop", t_longer + 0.4, bold(180, 192, "21 steps for 7 towns", 17, LW)))
c10.append(g("up", t_two, f'<rect x="8" y="208" width="344" height="68" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
             + txt(180, 232, "2,000 towns in a line", 13, MUT) + bold(180, 262, "1,999,000 steps", 22, CORAL)))
figs["SearchCost"] = "\n".join(c10)

# ---------- Card 11: the key idea ----------
C = 11
t_ptr = at(C, "Each town points", default=3.5)
t_find = at(C, "For every road", default=8.0)
t_same = at(C, "The same root", default=11.5)
t_diff = at(C, "Different roots", default=14.5)
KP = {2: (80, 56), 0: (40, 118), 3: (120, 118), 5: (280, 56), 1: (240, 118), 4: (320, 118)}
k11 = []
for ch, pr in [(0, 2), (3, 2), (1, 5), (4, 5)]:
    k11.append(arrow(ch, pr, KP, LW, 2.4, "fade", t_ptr + 0.2))
for c in KP:
    k11.append(g("pop", 0.2 + 0.1 * c, town(c, "on" if c in (2, 5) else "dim", KP)))
k11.append(g("fade", t_ptr + 0.6, txt(80, 20, "root", 13, LIME) + txt(280, 20, "root", 13, LIME)))
k11.append(g("fade", t_find, chip(8, 152, "[0,3]", "panel", 58) + txt(74, 170, "roots:", 13, MUT, anchor="start")))
k11.append(g("fade", t_find + 0.6, "".join(ring(c, KP, LIME, 4) for c in (0, 3))))
k11.append(g("fade", t_find + 1.4, arrow(0, 2, KP, LIME, 4) + arrow(3, 2, KP, LIME, 4)))
k11.append(g("fade", t_same, bold(122, 170, "2 and 2", 15, CORAL, anchor="start") + txt(180, 194, "the same root: a loop", 14, CORAL)))
k11.append(g("fade", t_diff, chip(8, 212, "[3,4]", "panel", 58) + txt(74, 230, "roots:", 13, MUT, anchor="start")
             + bold(122, 230, "2 and 5", 15, LIME, anchor="start") + txt(240, 230, "different: join", 14, LIME, anchor="start")))
k11.append(g("fade", t_diff + 0.8, arrow(5, 2, KP, LIME, 3.2)))
k11.append(caption("Union-find, Coding Patterns part 23.", t_diff + 1.6, y=284, color=MUT))
figs["KeyIdea"] = "\n".join(k11)

# ---------- Card 12: count the roads first ----------
C = 12
t_exact = at(C, "A tree on six", default=0.3)
t_four = at(C, "Four roads", default=3.5)
t_six = at(C, "Six or more", default=7.0)
t_other = at(C, "So any other count", default=10.5)
RX = [30 + 44 * i for i in range(6)]
rows = [(50, 4, CORAL, "cut off", t_four), (130, 5, LIME, "maybe", t_exact + 0.4), (212, 6, CORAL, "a loop", t_six)]
c12 = []
for y, nroads, col, word, t in rows:
    pos = {i: (RX[i], y) for i in range(6)}
    c12.append(g("up", t, f'<rect x="8" y="{y - 30}" width="344" height="64" rx="12" fill="{P}"/>'))
    # the roads: n links in a line (a missing link shows as a dashed gap)
    body = []
    for i in range(5):
        if nroads == 4 and i == 2:
            body.append(road(i, i + 1, pos, MID, 3, dash=True))
        else:
            body.append(road(i, i + 1, pos, LW, 3))
    if nroads == 6:
        body.append(road(0, 5, pos, CORAL, 3, arc=-44))
    body += [dot(i, pos, 9, "plain" if (nroads == 4 and i > 2) else "on") for i in range(6)]
    c12.append(g("up", t, "".join(body)))
    c12.append(g("fade", t + 0.4, bold(300, y - 2, f"{nroads} roads", 16, LW) + txt(300, y + 20, word, 14, col)))
c12.append(g("pop", t_other, f'<rect x="8" y="254" width="344" height="32" rx="10" fill="{LIME}"/>' + bold(180, 276, "not 5 roads: false at once", 16, G)))
figs["CountCheck"] = "\n".join(c12)

# ---------- Card 13: five joins leave one group ----------
C = 13
t_say = at(C, "Say there are", default=0.3)
t_then = at(C, "Then every road", default=5.0)
t_six2 = at(C, "Six groups minus", default=8.0)
t_conn = at(C, "So no loop", default=12.5)
c13 = []
bx = [8 + 59 * i for i in range(6)]
for i, v in enumerate([6, 5, 4, 3, 2, 1]):
    t = t_then + 0.5 * i if i else t_say
    last = i == 5
    c13.append(g("up", t, f'<rect x="{bx[i]}" y="34" width="52" height="64" rx="10" fill="{LIME if last else P}" stroke="{MID}" stroke-width="1.5"/>'
                 + bold(bx[i] + 26, 76, str(v), 28, G if last else LW)))
    if i:
        c13.append(g("fade", t, bold(bx[i] - 3, 24, "-1", 14, LIME)))
c13.append(txt(8, 26, "groups", 13, MUT, anchor="start", cls="fade", d=t_say))
c13.append(g("up", t_six2, f'<rect x="8" y="116" width="344" height="64" rx="12" fill="{P}"/>' + bold(180, 156, "6  -  5  =  1", 30, LIME)))
c13.append(g("up", t_conn, f'<rect x="8" y="198" width="344" height="76" rx="12" fill="{LIME}"/>'
             + bold(180, 228, "no loop + 5 roads", 18, G) + bold(180, 256, "= connected", 22, G)))
figs["WhyOneGroup"] = "\n".join(c13)

# ---------- Card 14 and 15: the walks ----------
CELLX0, CWID = 54, 49
CY = 214


def parent_scene(trace, pos, steps, extra_roads=(), climbs=()):
    """The map, the road chip, the roots text, the groups box and the parent row, step by step.
    steps[k] gives the times (seconds) of road k: start, roots, join, and halve when find shortens a path.
    climbs: extra (town, in, out) lime rings for the climbing."""
    out = []
    K_ = len(trace)
    for k, ev in enumerate(trace):
        t_d = steps[k].get("draw", steps[k]["start"] + 0.5)
        if ev["same"]:      # the road is read first (lime, dashed); it turns coral when the walk says it is a loop
            out.append(g("fade", t_d, road(ev["a"], ev["b"], pos, LIME, 3, dash=True)))
            out.append(g("fade", steps[k]["bad"], road(ev["a"], ev["b"], pos, CORAL, 3.4)))
        else:
            out.append(road(ev["a"], ev["b"], pos, LW, 3, "draw", t_d))
    for a, b in extra_roads:
        out.append(road(a, b, pos, MID, 3, dash=True))
    out.append("\n".join(town(c, "on", pos) for c in ALL))
    for k, ev in enumerate(trace):
        col = CORAL if ev["same"] else LIME
        st = steps[k]
        t_out = steps[k + 1]["start"] - 0.15 if k + 1 < K_ else st["join"] + 1.5
        t_out = min(t_out, st["join"] + 1.2)
        out.append(g("out", t_out, g("fade", st["start"], ring(ev["a"], pos, col) + ring(ev["b"], pos, col))))
    for c, t_in, t_out in climbs:
        out.append(g("out", t_out, g("fade", t_in, ring(c, pos, LIME, 9))))
    chips = [chip(8, 156, rl(ev["a"], ev["b"]), "hit", 64, 36, 14) + txt(40, 150, "road", 12, MUT) for ev in trace]
    out.append(staged(chips, [steps[k]["start"] for k in range(K_)]))
    out.append(f'<rect x="262" y="154" width="90" height="40" rx="10" fill="{P}"/>')
    out.append(txt(307, 168, "groups", 12, MUT))
    gs = [bold(307, 188, str(N), 17, LIME)] + [bold(307, 188, str(ev["groups"]), 17, CORAL if ev["same"] else LIME) for ev in trace]
    gt = [None] + [steps[k]["join"] + 0.25 for k in range(K_)]
    out.append(staged(gs, gt))
    for k, ev in enumerate(trace):
        el = g("fade", steps[k]["roots"], txt(167, 179, f'roots {ev["ra"]} and {ev["rb"]}', 14, CORAL if ev["same"] else LW))
        out.append(g("out", steps[k + 1]["start"] - 0.2, el) if k + 1 < K_ else el)
    out.append(txt(6, 234, "parent", 12, MUT, anchor="start"))
    for i in range(N):
        cx = CELLX0 + i * CWID
        out.append(txt(cx + CWID / 2, 209, str(i), 12, MUT))
        out.append(f'<rect x="{cx + 2}" y="{CY}" width="{CWID - 4}" height="32" rx="6" fill="{P}" stroke="{MID}" stroke-width="1.5"/>')
        vals, tms = [i], [None]
        for k, ev in enumerate(trace):
            for (x, old, new) in ev["halved"]:      # find shortens the climb first
                if x == i:
                    vals.append(new)
                    tms.append(steps[k]["halve"])
            if ev["parent"][i] != vals[-1]:            # then the join hangs a root under the other
                vals.append(ev["parent"][i])
                tms.append(steps[k]["join"])
        out.append(staged([codet(cx + CWID / 2, CY + 22, str(v), 16, LW) for v in vals], tms))
        for t in tms[1:]:
            out.append(g("out", t + 0.9, g("fade", t, f'<rect x="{cx + 2}" y="{CY}" width="{CWID - 4}" height="32" rx="6" fill="{LIME}" opacity=".55"/>')))
    return "\n".join(out)


C = 14
S14 = [dict(start=at(C, "Zero and one", default=2.6), roots=at(C, "different roots", default=3.6), join=at(C, "so one goes", default=4.4)),
       dict(start=at(C, "Two and three", default=6.0), roots=at(C, "do the same", default=6.7), join=at(C, "same", default=7.0) + 0.3),
       dict(start=at(C, "For one and three", default=7.9), roots=at(C, "the roots are", default=8.8), join=at(C, "so two goes", default=10.6)),
       dict(start=at(C, "For three and four", default=12.2), roots=at(C, "the climb from three", default=13.2),
            halve=at(C, "shortened first", default=14.1), join=at(C, "shortened first", default=14.1) + 0.7),
       dict(start=at(C, "Four and five", default=15.5), roots=at(C, "Four and five", default=15.5) + 0.4, join=at(C, "join", default=16.2))]
for k in range(1, 5):
    assert S14[k]["start"] >= S14[k - 1]["join"] + 0.1 or not MAN, ("walk too fast", k, S14)
t14_end = at(C, "one group remains", default=S14[-1]["join"] + 1.0)
t14_climb = at(C, "the climb from three", default=13.2)
s14 = parent_scene(TRACE, POS_TREE, S14, climbs=[(3, t14_climb, S14[3]["halve"] + 0.3), (2, t14_climb + 0.45, S14[3]["halve"] + 0.3),
                                                 (0, t14_climb + 0.9, S14[3]["halve"] + 0.3)])
s14 += "\n" + g("out", S14[3]["join"] + 1.8, g("fade", S14[3]["halve"], txt(180, 266, "3 now points straight at 0", 13, LIME)))
s14 += "\n" + g("fade", t14_end, caption("One group, five joins: true.", 0, y=288))
figs["Walk"] = s14

C = 15
S15 = [dict(start=at(C, "Zero and one join", default=4.9), roots=at(C, "Zero and one join", default=4.9) + 0.35, join=at(C, "join", default=5.8) + 0.1),
       dict(start=at(C, "One and two join", default=6.5), roots=at(C, "One and two join", default=6.5) + 0.35, join=at(C, "join", occ=2, default=7.3) + 0.1),
       dict(start=at(C, "Now two and zero", default=7.6), roots=at(C, "and zero is its own", default=10.8), join=at(C, "and zero is its own", default=10.8),
            bad=at(C, "Both roots", default=12.6))]
for k in range(1, 3):
    assert S15[k]["start"] >= S15[k - 1]["join"] + 0.1 or not MAN, ("walk-loop too fast", k, S15)
t15_find = at(C, "Find climbs", default=9.1)
t15_to0 = at(C, "to zero", default=10.2)
t15_both = at(C, "Both roots", default=12.6)
t15_false = at(C, "return false", default=13.9)
t15_never = at(C, "The last two", default=15.1)
s15 = parent_scene(TRACE_LOOP, POS_LOOP, S15, extra_roads=[(3, 4), (4, 5)],
                   climbs=[(2, t15_find, t15_both + 0.1), (0, t15_to0, t15_both + 0.1)])
s15 += "\n" + g("fade", t15_both, ring(0, POS_LOOP, CORAL, 9) + ring(2, POS_LOOP, CORAL, 9))
s15 += "\n" + g("pop", t15_false, f'<rect x="8" y="254" width="150" height="32" rx="10" fill="{CORAL}"/>' + bold(83, 276, "false", 17, INK))
s15 += "\n" + g("fade", t15_never, txt(258, 276, "never read", 14, MUT))
figs["WalkLoop"] = s15

# ---------- Code cards: built from solution.py itself ----------
SRC = open(os.path.join(HERE, "solution.py")).read().split("\n")
KW = {"def", "for", "in", "if", "while", "return", "not", "and", "else"}


def src_slice(first, last, after="def valid_tree(n, edges):"):
    """The lines from `first` to `last`, searching from the line `after` (the final rung, not an earlier one)."""
    i = SRC.index(first, SRC.index(after))
    j = SRC.index(last, i)
    return [l_ for l_ in SRC[i:j + 1] if l_.strip()]


def colour(line):
    parts = re.split(r"(\s+)", line)
    merged = []
    for p_ in parts:
        c = K if p_ in KW else W
        if merged and merged[-1][1] == c:
            merged[-1] = (merged[-1][0] + p_, c)
        else:
            merged.append((p_, c))
    return merged


def code_lines(lines):
    base = min(len(l_) - len(l_.lstrip()) for l_ in lines)
    return [((len(l_) - len(l_.lstrip()) - base) // 4, colour(l_.strip())) for l_ in lines]


CA = src_slice("def valid_tree(n, edges):", "        return x", after="def valid_tree(n, edges):")
assert len(CA) == 9, len(CA)
C = 16
t16_count = at(C, "Return false unless", default=0.5)
figs["CodeFind"] = (code_window(code_lines(CA), y0=14, lh=24, hl=(1, 6)) + "\n"
                    + caption("One pass up, shortening as it goes.", 3.2, y=284, color=MUT))

CB = src_slice("    for a, b in edges:", "    return True")
assert len(CB) == 6, len(CB)
figs["CodeRoads"] = (code_window(code_lines(CB), y0=14, lh=26, hl=(2, 3)) + "\n"
                     + caption("Every road must join two groups.", 2.4, y=284, color=MUT))

# ---------- Card 18: the cost ----------
C = 18
t_srch = at(C, "Searching before every road", default=0.3)
t_ptr = at(C, "Following parent", default=7.0)
t_cnt = at(C, "And the count check", default=11.0)
c18 = [txt(8, 24, "search before each road", 13, MUT, anchor="start", cls="fade", d=t_srch)]
c18.append(f'<rect class="grow" style="--d:{t_srch + 0.3:.2f}s" x="8" y="34" width="344" height="26" rx="5" fill="{CORAL}"/>')
c18.append(bold(346, 52, "1,999,000 steps", 15, INK, anchor="end", cls="fade", d=t_srch + 1.2))
c18.append(txt(8, 100, "parent pointers followed", 13, MUT, anchor="start", cls="fade", d=t_ptr))
c18.append(f'<rect class="grow" style="--d:{t_ptr + 0.2:.2f}s" x="8" y="110" width="{max(344 * F2000 / S2000, 3):.1f}" height="26" rx="2" fill="{LIME}"/>')
c18.append(bold(20, 154, "1,998 steps", 15, LIME, anchor="start", cls="fade", d=t_ptr + 1.0))
c18.append(g("pop", t_ptr + 1.6, f'<rect x="8" y="176" width="344" height="46" rx="12" fill="{P}"/>' + bold(180, 206, "about 1,000 times fewer", 17, LIME)))
c18.append(g("up", t_cnt, f'<rect x="8" y="234" width="344" height="46" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
             + txt(180, 254, "wrong number of roads?", 13, MUT) + bold(180, 272, "false before any work", 15, LW)))
figs["Cost"] = "\n".join(c18)

# ---------- Card 19: watch out ----------
C = 19
t_four = at(C, "Four towns", default=0.3)
t_split = at(C, "But the map is split", default=5.0)
t_alone = at(C, "Checking loops alone", default=8.5)
t_count = at(C, "The count of roads", default=11.5)
t_one = at(C, "And one town", default=15.0)
WP = {0: (46, 56), 1: (116, 56), 2: (236, 56), 3: (306, 56)}
w19 = [road(0, 1, WP, LW, 3, "draw", t_four + 0.8), road(2, 3, WP, LW, 3, "draw", t_four + 1.4)]
w19.append("\n".join(town(c, "on", WP) for c in range(4)))
w19.append(g("fade", t_split, f'<line x1="176" y1="22" x2="176" y2="96" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="6 5"/>' + txt(176, 112, "two groups", 14, CORAL)))
w19.append(g("fade", t_alone, f'<rect x="8" y="124" width="168" height="40" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>' + bold(92, 150, "loops only: true", 14, CORAL)))
w19.append(g("fade", t_count, f'<rect x="184" y="124" width="168" height="40" rx="10" fill="{LIME}"/>' + bold(268, 150, "2 roads, not 3", 14, G)))
w19.append(g("up", t_one, f'<rect x="8" y="180" width="344" height="100" rx="12" fill="{P}"/>'
             + town(0, "on", {0: (60, 230)}) + bold(106, 222, "one town, no roads", 15, LW, anchor="start")
             + txt(106, 244, "n = 1: zero roads is n minus 1", 13, MUT, anchor="start") + bold(106, 266, "a valid tree: true", 15, LIME, anchor="start")))
figs["WatchOut"] = "\n".join(w19)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'class="' not in re.sub(r'class="[^"]*"', "", body)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
