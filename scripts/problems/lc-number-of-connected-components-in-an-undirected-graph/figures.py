"""Generate the lc-number-of-connected-components-in-an-undirected-graph short's figures (inner SVG only, no braces).

    python3 -I scripts/problems/lc-number-of-connected-components-in-an-undirected-graph/figures.py src/components/shorts/figures/lc-number-of-connected-components-in-an-undirected-graph

The traces come from the tested module solution.py. The walk timings come from the narration's
word timings (public/shorts/<slug>/audio/manifest.json) when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (EDGES, N, count_components, count_components_marks, count_components_search_all,  # noqa: E402
                      count_components_wrong, marks_trace, search_trace, union_trace, visit_counts)

SLUG = "lc-number-of-connected-components-in-an-undirected-graph"
OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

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
    assert len(hits) >= occ, (card, phrase, hits)
    i = hits[occ - 1]
    return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]


# ---------- helpers ----------
def esc(s):
    s = str(s)
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=15, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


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
    """lines: list of (x_chars, [(text, color), ...]); x_chars is the indent in characters (7.85px each)."""
    h = h or (44 + (len(lines) - 1) * lh + 14)
    assert y0 + h <= 294, ("code window too tall", y0 + h)
    hl_d = hl_d if hl_d is not None else d0 + 0.1 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        x = 22 + 7.85 * ind
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl_d:.2f}s" x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        width = x + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{x:g}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- the town map ----------
R = 16
POS = {3: (30, 34), 4: (94, 34), 2: (156, 34), 1: (30, 98), 0: (94, 98),
       5: (232, 32), 6: (300, 66), 7: (232, 100), 8: (176, 150)}
ALL = list(range(N))
GROUPS = [[0, 1, 2, 3, 4], [5, 6, 7], [8]]
GBOX = [(12, 10, 176, 112), (206, 8, 126, 116)]       # x, y, w, h of the dashed outline of group A and group B
RING8 = (176, 150, 25)


def node(c, state="on", pos=POS):
    x, y = pos[c]
    fill, ink, stroke = {"on": (LW, G, LW), "done": (P, MUT, MID), "hit": (LIME, G, LIME), "mark": (P, LIME, LIME),
                         "bad": (CORAL, INK, CORAL), "ghost": (P, LW, MID)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 5.5:g}" text-anchor="middle" font-size="16" font-weight="600" fill="{ink}">{c}</text>')


def ring(c, pos=POS, color=LIME, pad=5):
    x, y = pos[c]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{R + pad}" fill="none" stroke="{color}" stroke-width="2.5"/>'


def road(a, b, color=LW, width=2.4, cls="", d=None, pos=POS, dash=False):
    (x1, y1), (x2, y2) = pos[a], pos[b]
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L          # stop at the circle edges, so a road never crosses a number
    x1, y1, x2, y2 = x1 + ux * (R + 1), y1 + uy * (R + 1), x2 - ux * (R + 1), y2 - uy * (R + 1)
    dd = f'M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}'
    da = ' stroke-dasharray="5 4"' if dash else ""
    if cls == "draw":
        return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{dd}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
    a_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<path{a_} d="{dd}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}/>'


def roads(edges=EDGES, color=LW, width=2.4):
    return "\n".join(road(a, b, color, width) for a, b in edges)


def towns(nodes=ALL, state="on"):
    return "\n".join(node(c, state) for c in nodes)


def graph(edges=EDGES, edge_color=LW):
    return roads(edges, edge_color) + "\n" + towns()


def group_outlines(d, color=LIME, fill_op=None):
    out = []
    for (x, y, w, h) in GBOX:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="none" stroke="{color}" stroke-width="2.2" stroke-dasharray="6 5"/>')
    cx, cy, r = RING8
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="2.2" stroke-dasharray="6 5"/>')
    return g("fade", d, "\n".join(out))


def group_outline(i, d, color=LIME):
    if i == 2:
        cx, cy, r = RING8
        return g("fade", d, f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="2.2" stroke-dasharray="6 5"/>')
    x, y, w, h = GBOX[i]
    return g("fade", d, f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="none" stroke="{color}" stroke-width="2.2" stroke-dasharray="6 5"/>')


def road_chip(x, y, a, b, state="on", w=58):
    fill, ink = {"on": (P, LW), "hit": (LIME, G), "bad": (CORAL, INK), "mut": (P, MUT)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="26" rx="6" fill="{fill}" stroke="{MID}" stroke-width="1.5"/>'
            f'<text x="{x + w / 2:g}" y="{y + 18:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">[{a},{b}]</text>')


def chip(x, y, name, state="on", w=34, h=26):
    fill, ink, stroke = {"on": (LW, G, LW), "hit": (LIME, G, LIME), "mark": (P, LIME, LIME), "empty": (G, MUT, MID),
                         "bad": (CORAL, INK, CORAL)}[state]
    da = ' stroke-dasharray="4 3"' if state == "empty" else ""
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{da}/>'
            f'<text x="{x + w / 2:g}" y="{y + 18:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{ink}">{name}</text>')


# the parent list: nine cells under the map
CX0, CSTEP, CY, CH = 22, 36, 212, 28


def cell(i, v, state="on"):
    x = CX0 + i * CSTEP
    fill, ink, stroke = {"on": (P, LW, MID), "hit": (LIME, G, LIME), "bad": (CORAL, INK, CORAL), "root": (P, LIME, LIME)}[state]
    return (f'<rect x="{x}" y="{CY}" width="32" height="{CH}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x + 16}" y="{CY + 19}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{ink}">{v}</text>')


def cell_index():
    return "".join(txt(CX0 + i * CSTEP + 16, CY - 6, i, 12, MUT) for i in range(N))


def check(cond, *info):
    assert cond, info


figs = {}
assert count_components(N, EDGES) == count_components_marks(N, EDGES) == count_components_search_all(N, EDGES) == 3
EV = union_trace(N, EDGES)
SEARCH = search_trace(N, EDGES)
STARTS, SKIPPED = marks_trace(N, EDGES)
PER, TOTAL = visit_counts(N, EDGES)
assert TOTAL == 35 and PER == [5, 5, 5, 5, 5, 3, 3, 3, 1]
FINAL = EV[-1]["after"]
assert FINAL == [3, 0, 3, 3, 3, 5, 5, 5, 8] and len(set(FINAL)) == 4 == count_components_wrong(N, EDGES)

# ---------- Cover: the map, its roads and the answer ----------
cv = [roads(), towns(), group_outlines(0)]
cv.append(txt(8, 190, "9 towns, and the roads", 13, MUT, anchor="start"))
for i, (a, b) in enumerate(EDGES):
    x, y = 8 + (i % 4) * 64, 200 + (i // 4) * 32
    cv.append(road_chip(x, y, a, b))
cv.append(f'<rect x="272" y="196" width="80" height="62" rx="12" fill="{LIME}"/>' + bold(312, 230, "3", 30, G) + txt(312, 250, "groups", 13, G))
figs["Cover"] = "\n".join(cv)

# ---------- Card 2: the question ----------
C = 2
t_nine = at(C, "Nine towns", default=0.3)
t_road = at(C, "Seven roads", default=3.5)
t_both = at(C, "every road goes", default=6.0)
t_grp = at(C, "A group is", default=8.5)
t_how = at(C, "How many groups", default=13.0)
q = [g("pop", t_nine + 0.12 * k, node(c)) for k, c in enumerate(ALL)]
for k, (a, b) in enumerate(EDGES):
    q.append(road(a, b, LW, 2.4, "draw", t_road + 0.3 * k))
    q.append(g("pop", t_road + 0.3 * k, road_chip(8 + (k % 4) * 64, 200 + (k // 4) * 32, a, b)))
q.append(txt(8, 190, "the roads", 13, MUT, anchor="start", cls="fade", d=t_road))
q.append(g("fade", t_both, bold(300, 150, "both ways", 14, LIME)))
q.append(g("out", t_how - 0.4, g("fade", t_grp, "".join(ring(c, POS, LIME, 4) for c in (5, 6, 7)))))
q.append(g("pop", t_how, f'<rect x="272" y="196" width="80" height="62" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
           + bold(312, 230, "?", 30, LIME) + txt(312, 250, "groups", 13, MUT)))
figs["TheQuestion"] = "\n".join(q)

# ---------- Card 3: the groups ----------
C = 3
t_eight = at(C, "Town eight", default=0.4)
t_a = at(C, "Zero, one, two, three and four", default=4.0)
t_b = at(C, "Five, six and seven", default=7.5)
t_ans = at(C, "So the answer", default=10.0)
gp = [graph()]
gp.append(g("fade", t_eight, ring(8, POS, LIME, 6) + txt(176, 188, "no road: a group of one", 13, LIME)))
gp.append(group_outline(2, t_eight + 0.3))
gp.append(group_outline(0, t_a))
gp.append(g("fade", t_a, txt(98, 138, "five towns", 13, LIME)))
gp.append(group_outline(1, t_b))
gp.append(g("fade", t_b, txt(270, 138, "three towns", 13, LIME)))
gp.append(g("pop", t_ans, f'<rect x="8" y="204" width="344" height="62" rx="14" fill="{LIME}"/>'
            + bold(180, 232, "3 groups", 24, G) + txt(180, 254, "5 towns, 3 towns, 1 town", 14, G)))
figs["TheGroups"] = "\n".join(gp)

# ---------- Card 4: the rules ----------
C = 4
t_dir = at(C, "A road from three", default=0.5)
t_alone = at(C, "A town with no road", default=5.0)
t_pic = at(C, "Picture two thousand", default=8.0)
t_steps = at(C, "Then the number", default=12.0)
rp = {3: (50, 56), 0: (130, 56)}
rl = []
rl.append(g("up", t_dir, f'<rect x="8" y="8" width="344" height="86" rx="12" fill="{P}"/>'
            + road(3, 0, LW, 3, pos={3: (60, 46), 0: (160, 46)}) + node(3, "on", {3: (60, 46)}) + node(0, "on", {0: (160, 46)})
            + bold(220, 40, "3 to 0 is 0 to 3", 15, LW, anchor="start") + txt(220, 62, "no direction", 13, LIME, anchor="start")))
rl.append(g("up", t_alone, f'<rect x="8" y="104" width="344" height="72" rx="12" fill="{P}"/>'
            + node(8, "on", {8: (60, 140)}) + bold(100, 134, "no road, still a group", 15, LW, anchor="start") + txt(100, 156, "a group of one", 13, LIME, anchor="start")))
rl.append(g("up", t_pic, f'<rect x="8" y="186" width="168" height="62" rx="12" fill="{P}"/>' + txt(92, 208, "picture", 13, MUT) + bold(92, 236, "2,000 towns", 18, LIME)))
rl.append(g("up", t_pic + 0.3, f'<rect x="184" y="186" width="168" height="62" rx="12" fill="{P}"/>' + txt(268, 208, "and", 13, MUT) + bold(268, 236, "5,000 roads", 18, LIME)))
rl.append(caption("With this many, steps matter.", t_steps, y=278))
figs["Rules"] = "\n".join(rl)

# ---------- Card 5: what does one town tell you? (spreading from town five) ----------
C = 5
t_pick = at(C, "Pick a town", default=0.8)
t_follow = at(C, "Follow its roads", default=2.0)
t_reach = at(C, "Every town you reach", default=6.0)
t_never = at(C, "A town you never reach", default=9.0)
t_how = at(C, "How could you use", default=12.5)
sp = [graph()]
sp.append(g("fade", t_pick, node(5, "hit") + ring(5)))
sp.append(g("fade", t_follow, road(5, 6, LIME, 3.6) + node(6, "hit")))
sp.append(g("fade", t_follow + 1.6, road(6, 7, LIME, 3.6) + node(7, "hit")))
sp.append(g("fade", t_reach, group_outline(1, 0)))
sp.append(g("fade", t_never, "".join(node(c, "ghost") for c in (0, 1, 2, 3, 4, 8)) + txt(100, 138, "never reached", 13, MUT)))
sp.append(g("pop", t_how, f'<rect x="8" y="204" width="344" height="58" rx="14" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 230, "reached from 5: same group", 15, LIME) + txt(180, 250, "not reached: another group", 13, MUT)))
figs["Spread"] = "\n".join(sp)

# ---------- Card 7: search from town zero ----------
C = 7
order0 = SEARCH[0]
assert order0 == [0, 1, 4, 3, 2]
t_start = at(C, "Start at zero", default=0.5)
t_roads = at(C, "Its roads lead", default=3.0)
t_then = at(C, "Then one leads on", default=6.0)
t_four = at(C, "four leads on", default=7.8)
t_none = at(C, "Nothing new", default=10.0)
t_all = at(C, "all five", default=12.0)
sz = [graph()]
sz.append(g("fade", t_start, node(0, "hit") + ring(0)))
sz.append(g("fade", t_roads, road(0, 1, LIME, 3.6) + road(0, 4, LIME, 3.6) + node(1, "hit") + node(4, "hit")))
sz.append(g("fade", t_then, road(1, 3, LIME, 3.6) + node(3, "hit")))
sz.append(g("fade", t_four, road(4, 2, LIME, 3.6) + node(2, "hit")))
sz.append(g("fade", t_none, "".join(node(c, "ghost") for c in (5, 6, 7, 8))))
sz.append(txt(8, 196, "marked, in order", 13, MUT, anchor="start", cls="fade", d=t_start))
times7 = [t_start, t_roads, t_roads + 0.4, t_then, t_four]
for k, c in enumerate(order0):
    sz.append(g("pop", times7[k], chip(8 + k * 40, 206, c, "hit")))
sz.append(g("pop", t_all, f'<rect x="8" y="244" width="344" height="40" rx="12" fill="{LIME}"/>' + bold(180, 270, "group of 0: all five", 17, G)))
figs["SearchZero"] = "\n".join(sz)

# ---------- Card 8: search from every town ----------
C = 8
t_one = at(C, "Now search from town one", default=0.5)
t_two = at(C, "So do two", default=3.5)
t_three = at(C, "three", occ=1, default=4.3)
t_four = at(C, "and four", default=5.0)
t_five = at(C, "Town five", default=6.5)
t_six = at(C, "So do six and seven", default=9.5)
t_eight = at(C, "Town eight", default=11.5)
t_cnt = at(C, "you get three", default=16.0)
BX, BS, BY = 20, 37, 262


def bar(i, h):
    return f'<rect x="{BX + i * BS}" y="{BY - h}" width="28" height="{h}" rx="4" fill="{LW}"/>'


def lit(group, start, end):
    body = "".join(node(c, "hit") for c in group)
    return g("out", end, g("fade", start, body))


sa = [graph()]
sa.append(txt(8, 190, "towns met by each search", 13, MUT, anchor="start", cls="fade", d=0.3))
for i in ALL:
    sa.append(txt(BX + i * BS + 14, BY + 16, i, 13, MUT))
bar_t = {0: 0.3, 1: t_one, 2: t_two, 3: t_three, 4: t_four, 5: t_five, 6: t_six, 7: t_six + 0.7, 8: t_eight}
for i in ALL:
    t = bar_t[i]
    sa.append(g("grow", t + 0.25, bar(i, 10 * PER[i])))
    sa.append(g("fade", t + 0.8, bold(BX + i * BS + 14, BY - 10 * PER[i] - 5, PER[i], 13, LIME)))
sa.append(lit(GROUPS[0], 0.3, t_one - 0.2))
for t0, t1 in ((t_one, t_two), (t_two, t_three), (t_three, t_four), (t_four, t_five)):
    sa.append(lit(GROUPS[0], t0, t1 - 0.3))
sa.append(lit(GROUPS[1], t_five, t_six - 0.3))
sa.append(lit(GROUPS[1], t_six, t_eight - 0.3))
sa.append(lit(GROUPS[2], t_eight, t_cnt - 0.3))
sa.append(g("fade", t_cnt, group_outlines(0)))
sa.append(g("pop", t_cnt, bold(300, 160, "3 groups", 18, LIME)))
figs["SearchAll"] = "\n".join(sa)

# ---------- Card 9: the repeated work ----------
C = 9
reach = {c: sum(1 for s in ALL if c in SEARCH[s]) for c in ALL}
assert reach == {0: 5, 1: 5, 2: 5, 3: 5, 4: 5, 5: 3, 6: 3, 7: 3, 8: 1} and sum(reach.values()) == TOTAL
t_each = at(C, "Each town in a group", default=0.5)
t_all = at(C, "All nine searches", default=4.5)
t_lim = at(C, "With two thousand", default=9.5)


def badge(c, v, state="wait"):
    x, y = POS[c]
    fill, ink, stroke = {"wait": (G, LW, LW), "bad": (CORAL, INK, CORAL)}[state]
    return (f'<circle cx="{x + R - 3:g}" cy="{y - R + 1:g}" r="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x + R - 3:g}" y="{y - R + 5.5:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{v}</text>')


rp9 = [graph()]
rp9.append(g("pop", t_each, "".join(badge(c, 5) for c in GROUPS[0])))
rp9.append(g("pop", t_all, "".join(badge(c, 3) for c in GROUPS[1]) + badge(8, 1)))
rp9.append(txt(8, 190, "times a search reaches each town", 13, MUT, anchor="start", cls="fade", d=t_each))
rp9.append(g("up", t_all + 0.2, f'<rect x="8" y="200" width="344" height="40" rx="10" fill="{P}"/>'
             + bold(24, 226, "35 visits", 17, CORAL, anchor="start") + txt(336, 226, "for 9 towns", 15, LW, anchor="end")))
rp9.append(g("up", t_lim, f'<rect x="8" y="248" width="344" height="40" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
             + txt(20, 273, "at the limits", 13, MUT, anchor="start") + bold(340, 273, "24,000,000 steps", 16, CORAL, anchor="end")))
figs["Repeat"] = "\n".join(rp9)

# ---------- Card 10: mark towns, and start only at an unmarked one ----------
C = 10
assert STARTS == [(0, [0, 1, 4, 3, 2]), (5, [5, 6, 7]), (8, [8])] and SKIPPED == [1, 2, 3, 4, 6, 7]
t_keep = at(C, "Keep the marks", default=0.3)
t_zero = at(C, "Zero is not marked", default=3.0)
t_marks = at(C, "That marks all five", default=5.5)
t_c1 = at(C, "the count is one", default=7.5)
t_skip = at(C, "Skip one, two, three and four", default=9.5)
t_five = at(C, "Five starts a search", default=13.0)
t_c2 = at(C, "the count is two", default=15.0)
t_skip2 = at(C, "Skip six and seven", default=16.5)
t_eight = at(C, "Eight starts the last", default=18.5)
t_c3 = at(C, "the count is three", default=20.5)
MCX, MCS, MCY = 21, 36, 196


def mchip(i, state):
    return chip(MCX + i * MCS, MCY, i, state, w=32)


mk = [roads(), "".join(node(c, "on") for c in ALL)]
mk.append("".join(mchip(i, "empty") for i in ALL))
mk.append(txt(8, MCY - 8, "marked?", 13, MUT, anchor="start", cls="fade", d=t_keep))
# search from zero
mk.append(g("fade", t_zero, node(0, "hit") + ring(0) + mchip(0, "hit")))
a_marks = [t_marks + 0.35 * k for k in range(5)]
for k, c in enumerate([1, 4, 3, 2]):
    mk.append(g("fade", a_marks[k + 1], node(c, "mark") + mchip(c, "mark")))
mk.append(g("fade", t_marks, node(0, "mark") + mchip(0, "mark")))
mk.append(g("fade", t_marks, "".join(road(a, b, LIME, 3) for a, b in EDGES if a in GROUPS[0] and b in GROUPS[0])))
SK = lambda i, d: g("pop", d, txt(MCX + i * MCS + 16, MCY + 44, "skip", 12, CORAL))
for k, c in enumerate([1, 2, 3, 4]):
    mk.append(SK(c, t_skip + 0.45 * k))
# search from five
mk.append(g("fade", t_five, node(5, "hit") + ring(5) + mchip(5, "hit")))
mk.append(g("fade", t_c2 - 0.6, "".join(road(a, b, LIME, 3) for a, b in EDGES if a in GROUPS[1] and b in GROUPS[1])
            + node(5, "mark") + node(6, "mark") + node(7, "mark") + mchip(5, "mark") + mchip(6, "mark") + mchip(7, "mark")))
for k, c in enumerate([6, 7]):
    mk.append(SK(c, t_skip2 + 0.45 * k))
mk.append(g("fade", t_eight, node(8, "hit") + ring(8) + mchip(8, "hit")))
mk.append(g("fade", t_c3 - 0.3, node(8, "mark") + mchip(8, "mark")))
cnt_t = [None, t_c1, t_c2, t_c3]
mk.append(txt(8, 268, "searches started", 13, MUT, anchor="start"))
mk.append(staged([bold(172, 270, v, 24, LIME, anchor="start") for v in (0, 1, 2, 3)], [None, t_c1 - 0.2, t_c2 - 0.2, t_c3 - 0.2]))
figs["MarkWalk"] = "\n".join(mk)

# ---------- Card 11: the cost of marking ----------
C = 11
t_once = at(C, "Each town is marked once", default=0.3)
t_th = at(C, "For two thousand", default=5.0)
t_need = at(C, "But it needs a list", default=9.0)
t_q = at(C, "Could we just count", default=12.5)
assert 2000 * (2000 + 2 * 5000) == 24_000_000 and 2000 + 2 * 5000 == 12_000
mc = [txt(8, 22, "search from every town", 13, MUT, anchor="start", cls="fade", d=t_th)]
mc.append(f'<rect class="grow" style="--d:{t_th + 0.1:.2f}s" x="8" y="30" width="344" height="22" rx="5" fill="{CORAL}"/>')
mc.append(bold(352, 70, "24,000,000", 14, CORAL, anchor="end", cls="fade", d=t_th + 0.8))
mc.append(txt(8, 98, "mark towns, search from unmarked", 13, MUT, anchor="start", cls="fade", d=t_th + 0.6))
mc.append(f'<rect class="grow" style="--d:{t_th + 0.7:.2f}s" x="8" y="106" width="3" height="22" rx="1.5" fill="{LIME}"/>')
mc.append(bold(20, 122, "12,000", 14, LIME, anchor="start", cls="fade", d=t_th + 1.0))
mc.append(g("fade", t_once, txt(180, 160, "each town once, each road from both ends", 13, LW)))
mc.append(g("up", t_need, f'<rect x="8" y="172" width="344" height="82" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
            + txt(20, 194, "needs a neighbor list first", 13, MUT, anchor="start")
            + txt(20, 216, "0: 1, 4", 14, LW, anchor="start", extra=' class="code"')
            + txt(110, 216, "1: 0, 3", 14, LW, anchor="start", extra=' class="code"')
            + txt(200, 216, "2: 4", 14, LW, anchor="start", extra=' class="code"')
            + txt(20, 240, "3: 4, 1", 14, LW, anchor="start", extra=' class="code"')
            + txt(110, 240, "4: 3, 0, 2", 14, LW, anchor="start", extra=' class="code"')
            + txt(260, 240, "...", 14, MUT, anchor="start")))
mc.append(g("pop", t_q, bold(180, 282, "Could we just count?", 17, LIME)))
figs["MarkCost"] = "\n".join(mc)

# ---------- Card 12: the key idea ----------
C = 12
t_diff = at(C, "Count differently", default=0.3)
t_alone = at(C, "Start with every town alone", default=1.8)
t_join = at(C, "A road between two different groups", default=5.0)
t_inside = at(C, "A road inside one group", default=9.0)
t_pat = at(C, "This is the union-find", default=11.5)
t_roots = at(C, "Its roots tell", default=19.0)
ci = [towns()]
ci.append(staged([bold(300, 150, "9 groups", 20, LIME)], [t_alone]))
ci.append(g("up", t_join, f'<rect x="8" y="184" width="168" height="86" rx="12" fill="{P}"/>'
            + node(3, "on", {3: (46, 232)}) + node(4, "on", {4: (138, 232)})
            + g("fade", t_join + 0.8, road(3, 4, LIME, 3.6, pos={3: (46, 232), 4: (138, 232)}))
            + txt(92, 206, "two groups join", 13, LW) + bold(92, 262, "count minus 1", 14, LIME)))
ci.append(g("up", t_inside, f'<rect x="184" y="184" width="168" height="86" rx="12" fill="{P}"/>'
            + f'<path d="M212 242 L324 242" fill="none" stroke="{LW}" stroke-width="2.4"/>'
            + "".join(f'<circle cx="{x}" cy="242" r="12" fill="{LW}"/>' for x in (212, 268, 324))
            + f'<path d="M212 230 Q268 192 324 230" fill="none" stroke="{CORAL}" stroke-width="2.6" stroke-dasharray="5 4"/>'
            + txt(268, 200, "already together", 13, LW, anchor="middle") + bold(268, 266, "no change", 14, CORAL)))
ci.append(g("fade", t_pat, caption("Union-Find: Part 23", 0, y=292, color=LIME)))
figs["CountJoins"] = "\n".join(ci)

# ---------- Card 13: groups only ever join ----------
C = 13
t_never = at(C, "A road never splits", default=0.3)
t_down = at(C, "So the count only", default=3.0)
t_each = at(C, "Each of those roads", default=6.5)
t_ans = at(C, "The answer is the number", default=9.5)
t_here = at(C, "Here, nine minus six", default=15.0)
joined = [e["merged"] for e in EV]
assert joined == [True, True, True, True, False, True, True] and sum(joined) == 6
oj = [txt(8, 22, "the seven roads, in order", 13, MUT, anchor="start", cls="fade", d=t_never)]
for k, (a, b) in enumerate(EDGES):
    x, y = 8 + (k % 4) * 64, 32 + (k // 4) * 62
    st = "hit" if joined[k] else "mut"
    oj.append(g("pop", t_never + 0.15 * k, road_chip(x, y, a, b, "on")))
    tt = t_each + 0.5 * k
    if joined[k]:
        oj.append(g("fade", tt, f'<rect x="{x}" y="{y}" width="58" height="26" rx="6" fill="{LIME}"/>'
                    + f'<text x="{x + 29}" y="{y + 18}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{G}">[{a},{b}]</text>'))
        oj.append(g("pop", tt, bold(x + 29, y + 46, "-1", 16, LIME)))
    else:
        oj.append(g("pop", tt, bold(x + 29, y + 46, "0", 16, CORAL)))
        oj.append(g("fade", tt, txt(x + 29, y + 60, "same group", 12, CORAL)))
oj.append(g("up", t_ans, f'<rect x="8" y="176" width="344" height="52" rx="12" fill="{P}"/>'
            + txt(180, 198, "answer = towns - roads that joined two groups", 13, MUT)
            + bold(180, 218, "joins: 6 of 7 roads", 14, LIME)))
oj.append(g("pop", t_here, f'<rect x="8" y="238" width="344" height="48" rx="12" fill="{LIME}"/>' + bold(180, 270, "9 - 6 = 3", 24, G)))
figs["OnlyJoins"] = "\n".join(oj)


# ---------- Cards 14 and 15: the walk ----------
def walk_scene(C, evs, first_index, road_phr, ring_phr, cnt_phr, labels, defaults):
    """Draw the map, the parent list and the group count, synced to the narration.
    evs: the trace events shown; first_index: index into EV of the first one."""
    start_parent = EV[first_index - 1]["after"] if first_index else list(range(N))
    start_groups = EV[first_index - 1]["groups"] if first_index else N
    sc = []
    # roads: faint until their turn; already-done roads are lime or coral from the start
    for j in range(first_index):
        a, b = EDGES[j]
        sc.append(road(a, b, LIME if EV[j]["merged"] else CORAL, 3.4))
    for k, ev in enumerate(evs):
        a, b = ev["edge"]
        sc.append(road(a, b, MID, 2.4, dash=True))
    sc.append(towns())
    sc.append(cell_index())
    sc.append(txt(8, CY - 20, "parent of each town", 13, MUT, anchor="start"))
    # timings
    tr = [at(C, p, default=defaults[k][0]) for k, p in enumerate(road_phr)]
    tg = [at(C, p, default=defaults[k][1]) for k, p in enumerate(cnt_phr)]
    tq = [at(C, p, default=defaults[k][2]) if p else tr[k] + 1.0 for k, p in enumerate(ring_phr)]
    for k in range(len(evs)):
        assert tr[k] < tq[k] + 0.01 and tq[k] < tg[k] + 0.01, (C, k, tr[k], tq[k], tg[k])
        if k:
            assert tr[k] > tg[k - 1], (C, k, "next road starts before the previous count", tr[k], tg[k - 1])
    cur = list(start_parent)
    cell_states = {i: [(cell(i, cur[i], "root" if cur[i] == i else "on"), None)] for i in ALL}
    count_states = [(bold(78, 266, start_groups, 30, LIME, anchor="start"), None)]
    label_states = [(txt(352, 264, "", 13), None)]
    for k, ev in enumerate(evs):
        a, b = ev["edge"]
        merged = ev["merged"]
        col = LIME if merged else CORAL
        sc.append(road(a, b, col, 3.6, "draw", tr[k] + 0.2))
        ra, rb = ev["path_a"][-1], ev["path_b"][-1]
        rings = ring(ra, POS, col, 5) + (ring(rb, POS, col, 5) if rb != ra else "")
        sc.append(g("out", tg[k] + 0.2, g("fade", tq[k], rings)))
        label_states.append((labels[k][0], tq[k]))
        label_states.append((labels[k][1], tg[k] - 0.1))
        t_arr = tg[k] - 0.2
        after = ev["after"]
        for i in ALL:
            if after[i] != cur[i]:
                cell_states[i].append((cell(i, after[i], "hit"), t_arr))
                cell_states[i].append((cell(i, after[i], "on"), t_arr + 1.6))
                cur[i] = after[i]
        if merged:
            count_states.append((bold(78, 266, ev["groups"], 30, LIME, anchor="start"), tg[k]))
        else:
            count_states.append((bold(78, 266, ev["groups"], 30, CORAL, anchor="start"), tg[k]))
            count_states.append((bold(78, 266, ev["groups"], 30, LIME, anchor="start"), tg[k] + 1.6))
    for i in ALL:
        sts = cell_states[i]
        sc.append(staged([s for s, _ in sts], [t for _, t in sts]))
    sc.append(txt(8, 264, "groups", 15, MUT, anchor="start"))
    sc.append(staged([s for s, _ in count_states], [t for _, t in count_states]))
    sc.append(staged([s for s, _ in label_states], [t for _, t in label_states]))
    return "\n".join(sc), tr, tg


# card 14: roads 0 to 3
C = 14
w1, tr1, tg1 = walk_scene(
    C, EV[0:4], 0,
    ["Road three and four", "Road five and six", "Road zero and one", "Road three and one"],
    [None, None, None, "one climbs to root zero"],
    ["Eight groups", "so seven", "so six", "Five groups"],
    [(txt(130, 264, "roots 3 and 4", 13, LW, anchor="start"), bold(130, 264, "join: 4 under 3", 13, LIME, anchor="start")),
     (txt(130, 264, "roots 5 and 6", 13, LW, anchor="start"), bold(130, 264, "join: 6 under 5", 13, LIME, anchor="start")),
     (txt(130, 264, "roots 0 and 1", 13, LW, anchor="start"), bold(130, 264, "join: 1 under 0", 13, LIME, anchor="start")),
     (txt(130, 264, "roots 3 and 0", 13, LW, anchor="start"), bold(130, 264, "join: 0 under 3", 13, LIME, anchor="start"))],
    [(1.5, 4.5, 3.0), (6.0, 7.5, 6.8), (9.0, 10.5, 9.8), (12.0, 16.0, 14.0)])
figs["WalkOne"] = w1 + "\n" + caption("Each join drops the count by one.", at(C, "Five groups", default=16.0) + 0.5, y=292)

# card 15: roads 4 to 6
C = 15
w2, tr2, tg2 = walk_scene(
    C, EV[4:7], 4,
    ["Road four and zero", "Road seven and six", "Road two and four"],
    ["Four climbs to root three", "Seven is a root", None],
    ["Still five groups", "four groups", "so three"],
    [(txt(130, 264, "both climb to 3", 13, LW, anchor="start"), bold(130, 264, "same root: skip", 13, CORAL, anchor="start")),
     (txt(130, 264, "roots 7 and 5", 13, LW, anchor="start"), bold(130, 264, "join: 7 under 5", 13, LIME, anchor="start")),
     (txt(130, 264, "roots 2 and 3", 13, LW, anchor="start"), bold(130, 264, "join: 2 under 3", 13, LIME, anchor="start"))],
    [(1.5, 5.5, 3.0), (7.0, 10.5, 8.5), (11.5, 13.5, 12.2)])
figs["WalkTwo"] = w2 + "\n" + caption("Answer: 3 groups.", at(C, "The answer is three", default=16.0), y=292)

# ---------- Code card ----------
SRC = open(os.path.join(HERE, "solution.py")).read().split("\n")
KW = {"def", "for", "in", "if", "while", "return", "not", "and", "else"}


def src_slice(first, last):
    i = SRC.index(first)
    j = SRC.index(last, i)
    return SRC[i:j + 1]


def colour(line):
    out = []
    for p_ in re.split(r"(\s+)", line):
        out.append((p_, K if p_ in KW else W))
    merged = []
    for t_, c in out:
        if merged and merged[-1][1] == c:
            merged[-1] = (merged[-1][0] + t_, c)
        else:
            merged.append((t_, c))
    return merged


def code_lines(lines):
    base = min(len(l_) - len(l_.lstrip()) for l_ in lines if l_.strip())
    return [(((len(l_) - len(l_.lstrip()) - base) // 4) * 2, colour(l_.strip())) for l_ in lines]


i0 = SRC.index("def count_components(n, edges):")
CB = SRC[i0 + 1:SRC.index("    return groups", i0)]      # every line of the function except the def and the return
assert len(CB) == 12 and CB[0].strip() == "parent = list(range(n))" and CB[-1].strip() == "groups -= 1", CB
t_start = at(16, "Start with a group", default=0.5)
t_drop = at(16, "drop the count by one", default=12.0)
figs["CodeCount"] = (code_window(code_lines(CB), y0=8, lh=19, hl=(11,), hl_d=t_drop - 0.5)
                     + "\n" + caption("Then return groups.", 2.4, y=290, color=MUT))

# ---------- Card 17: the cost ----------
C = 17
t_a = at(C, "Searching from every town", default=0.3)
t_b = at(C, "Marking towns", default=4.5)
t_c = at(C, "Union-find does", default=7.0)
t_d = at(C, "It needs no neighbor", default=12.5)
co = [txt(8, 22, "search from every town", 13, MUT, anchor="start", cls="fade", d=t_a)]
co.append(f'<rect class="grow" style="--d:{t_a + 0.1:.2f}s" x="8" y="30" width="344" height="22" rx="5" fill="{CORAL}"/>')
co.append(bold(352, 70, "24,000,000 steps", 14, CORAL, anchor="end", cls="fade", d=t_a + 0.8))
co.append(txt(8, 98, "mark towns, search from unmarked", 13, MUT, anchor="start", cls="fade", d=t_b))
co.append(f'<rect class="grow" style="--d:{t_b + 0.1:.2f}s" x="8" y="106" width="3" height="22" rx="1.5" fill="{LW}"/>')
co.append(bold(20, 122, "12,000 steps", 14, LW, anchor="start", cls="fade", d=t_b + 0.5))
co.append(txt(8, 150, "count the joins", 13, MUT, anchor="start", cls="fade", d=t_c))
co.append(f'<rect class="grow" style="--d:{t_c + 0.1:.2f}s" x="8" y="158" width="3" height="22" rx="1.5" fill="{LIME}"/>')
co.append(bold(20, 174, "10,000 finds, each nearly constant", 14, LIME, anchor="start", cls="fade", d=t_c + 0.5))
co.append(g("up", t_d, f'<rect x="8" y="204" width="344" height="52" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 228, "no neighbor lists", 16, LIME) + txt(180, 246, "roads can simply arrive", 13, MUT)))
figs["Cost"] = "\n".join(co)

# ---------- Card 18: watch out ----------
C = 18
t_try = at(C, "It is tempting", default=0.3)
t_four = at(C, "that gives four", default=4.5)
t_one = at(C, "One points at zero", default=7.5)
t_join = at(C, "Count the joins", default=11.5)
wo = [cell_index(), txt(8, CY - 20, "parent list at the end", 13, MUT, anchor="start")]
for i in ALL:
    wo.append(cell(i, FINAL[i], "root" if FINAL[i] == i else "on"))
distinct = sorted(set(FINAL))
assert distinct == [0, 3, 5, 8]
wo.append(g("fade", t_try, txt(8, 112, "different values:", 13, MUT, anchor="start")
            + "".join(chip(136 + k * 40, 94, v, "on") for k, v in enumerate(distinct))))
wo.append(g("pop", t_four, bold(180, 146, "4 different values: wrong", 18, CORAL)))
wo.append(g("fade", t_one, f'<rect x="{CX0 + 1 * CSTEP}" y="{CY}" width="32" height="{CH}" rx="6" fill="{CORAL}"/>'
            + f'<text x="{CX0 + 1 * CSTEP + 16}" y="{CY + 19}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{INK}">0</text>'))
wo.append(g("fade", t_one, txt(CX0 + 36 + 16, CY + 46, "0 is not a root", 13, CORAL, anchor="start", extra=' transform="translate(-30 0)"')))
wo.append(g("pop", t_join, f'<rect x="8" y="262" width="344" height="30" rx="10" fill="{LIME}"/>' + bold(180, 283, "start at 9, minus each join: 3", 16, G)))
figs["WatchOut"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'class="' not in re.sub(r'class="[^"]*"', "", body), name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
