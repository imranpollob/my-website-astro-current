"""Generate the lc-clone-graph short's figures (inner SVG only, no braces).

    python3 -I scripts/problems/lc-clone-graph/figures.py src/components/shorts/figures/lc-clone-graph

The traces come from the tested module solution.py. The walk timings come from the narration's
word timings (public/shorts/lc-clone-graph/audio/manifest.json) when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import G2, G5, complete, forgetful_trace, list_scans, list_steps, map_steps, walk_trace  # noqa: E402

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "lc-clone-graph", "audio", "manifest.json")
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


def total(card, default=20.0):
    return MAN["cards"][card - 1]["words"][-1][1] if MAN else default


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=15, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def codet(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, extra=""):
    c = ("code " + cls).strip()
    a = f' class="{c}"' + (f' style="--d:{d:.2f}s"' if d is not None else "")
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}" font-weight="600"{extra}>{esc(s)}</text>'


def caption(text, d, y=288, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def staged(states, times):
    """states[k] (SVG strings) shows from times[k]; each is gone (0.3s) before the next fades in.
    Leading states with time None are already past: only the last of them is kept, drawn static."""
    while len(times) > 1 and times[0] is None and times[1] is None:
        states, times = states[1:], times[1:]
    out = []
    for k, (s, t) in enumerate(zip(states, times)):
        el = g("fade", t, s) if t is not None else s
        if k < len(states) - 1:
            el = g("out", times[k + 1] - 0.32, el)
        out.append(el)
    return "\n".join(out)


def code_window(lines, y0=6, h=None, fs=13, lh=19, d0=0.2, hl=(), hl_d=None):
    h = h or (44 + (len(lines) - 1) * lh + 14)
    assert y0 + h <= 294, ("code window too tall", y0 + h)
    hl_d = hl_d if hl_d is not None else d0 + 0.1 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        x = 22 + 16 * ind
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl_d:.2f}s" x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        width = x + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{x:g}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- the nodes and links ----------
R = 13
MINI = {1: (22, 70), 2: (62, 36), 3: (62, 104), 4: (102, 70), 5: (140, 70)}
E5 = [(1, 2), (1, 3), (2, 4), (3, 4), (4, 5)]
POS_O = {v: (12 + x, 28 + y) for v, (x, y) in MINI.items()}      # the original, on the left
POS_C = {v: (190 + x, 28 + y) for v, (x, y) in MINI.items()}     # the copy, on the right


def node(c, state="on", pos=POS_O, r=R, fs=14, label=None):
    x, y = pos[c]
    fill, ink, stroke = {"on": (LW, G, LW), "dim": (P, MUT, MID), "copy": (LIME, G, LIME), "bad": (CORAL, INK, CORAL),
                         "ring": (G, LW, LIME), "ghost": (G, MID, MID)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + fs * 0.35:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{label if label is not None else c}</text>')


def ring(c, pos=POS_O, color=LIME, pad=5, r=R):
    x, y = pos[c]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r + pad}" fill="none" stroke="{color}" stroke-width="2.5"/>'


def link(a, b, pos=POS_O, color=LW, width=3, cls="", d=None, dash=False):
    (x1, y1), (x2, y2) = pos[a], pos[b]
    da = ' stroke-dasharray="6 5"' if dash else ""
    a_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    pl = ' pathLength="1"' if cls == "draw" else ""
    return f'<path{a_}{pl} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}/>'


def arrow(p1, p2, color=LW, width=2.4, cls="", d=None, gap1=0, gap2=0):
    (x1, y1), (x2, y2) = p1, p2
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    sx, sy = x1 + ux * gap1, y1 + uy * gap1
    ex, ey = x2 - ux * gap2, y2 - uy * gap2
    hx, hy = ex - ux * 9, ey - uy * 9
    px, py = -uy * 5, ux * 5
    a_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a_}><path d="M{sx:.1f} {sy:.1f} L{hx:.1f} {hy:.1f}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<path d="M{ex:.1f} {ey:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z" fill="{color}"/></g>')


def chip(x, y, label, state="panel", w=58, h=26, fs=13):
    fill, ink = {"panel": (P, LW), "hit": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{MID}" stroke-width="1.5"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.35:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(label)}</text>')


def panel(x, y, w, h, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"{s}/>'


def graph_static(pos, state, links_color=LW):
    return "\n".join(link(a, b, pos, links_color) for a, b in E5) + "\n" + "\n".join(node(v, state, pos) for v in range(1, 6))


def fmt(n):
    return f"{n:,}"


def lst(vals):
    return "[" + ", ".join(str(v) for v in vals) + "]"


figs = {}
TRACE = walk_trace(G5)
assert len(TRACE) == 26
SCANS = list_scans(G5)
LIST_K, MAP_K = list_steps(complete(100)), map_steps(complete(100))
assert (LIST_K, MAP_K) == (499851, 9901)
assert [len(e) for e in G5] == [2, 2, 2, 3, 1] and sum(len(e) for e in G5) == 10

# ---------- Cover ----------
cv = [txt(92, 20, "original", 13, MUT), txt(270, 20, "copy", 13, LIME), arrow((140, 16), (228, 16), LW, 2.6),
      graph_static(POS_O, "on"), graph_static(POS_C, "copy", LIME)]
cv.append(txt(8, 190, "input", 13, MUT, anchor="start") + codet(8, 212, "[[2,3],[1,4],[1,4],[2,3,5],[4]]", 14, LW, "start"))
cv.append(g("fade", 0.8, txt(8, 244, "output", 13, MUT, anchor="start") + codet(8, 266, "[[2,3],[1,4],[1,4],[2,3,5],[4]]", 14, LIME, "start")))
figs["Cover"] = "\n".join(cv)

# ---------- the walk scene, shared by the walk cards and the list rung ----------
TBL_Y = 200
ROWSTEP = 19


ORDER = [e[1] for e in walk_trace(G5) if e[0] == "enter" and e[2] == "make"]     # rows in the order the copies are made
assert ORDER == [1, 2, 4, 3, 5]


def row_y(v):
    return TBL_Y + ROWSTEP * ORDER.index(v)


def walk_scene(T, TP, upto=-1, end_text=None, t_end=None, hdr=True, last=None):
    """The original graph, the copy graph and the table of recorded copies, one event at a time.
    T[i]: time of event i (the ring, the link, the status text). TP[i]: when a new copy appears (make events).
    Events with index <= upto are already finished when the card opens (drawn without animation)."""
    TR = TRACE if last is None else TRACE[:last + 1]      # only the events this card shows
    out = [txt(92, 20, "original", 13, MUT), txt(270, 20, "copy", 13, LIME)]
    links_so_far, made, nbrs = {}, [], {v: [] for v in range(1, 6)}
    node_els, ring_els = [], []
    states, times = [], []
    row_t, list_states = {}, {v: ([], [None]) for v in range(1, 6)}   # v -> (states, times)
    for i, e in enumerate(TR):
        static = i <= upto
        kind = e[0]
        if kind == "enter":
            v = e[1]
            nxt = next((T[j] for j in range(i + 1, len(TR)) if TR[j][0] in ("enter", "done")), T[i] + 1.6)
            if not static:
                ring_els.append(g("out", min(nxt, T[i] + 2.4) - 0.1, g("fade", T[i], ring(v, POS_O, LIME))))
            if e[2] == "make":
                made.append(v)
                if static:
                    node_els.append(node(v, "copy", POS_C))
                else:
                    node_els.append(g("pop", TP[i], node(v, "copy", POS_C)))
                row_t[v] = None if static else TP[i]
                list_states[v] = ([lst([])], [None if static else TP[i]])
            else:
                if not static:
                    ring_els.append(g("out", min(nxt, T[i] + 2.0) - 0.1, g("fade", T[i] + 0.2, ring(v, POS_C, LIME))))
            word = "new: record it" if e[2] == "make" else "recorded: reuse it"
            s = codet(104, 162, f"copy({v})", 15, LW, "end") + txt(114, 162, word, 13, LIME, anchor="start")
            states.append(s)
            times.append(None if static else T[i])
        elif kind == "link":
            p, c = e[1], e[2]
            key = frozenset((p, c))
            first = key not in links_so_far
            links_so_far[key] = links_so_far.get(key, 0) + 1
            nbrs[p].append(c)
            st, tm = list_states[p]
            st.append(lst(nbrs[p]))
            tm.append(None if static else T[i])
    out.append("\n".join(link(a, b, POS_O, LW, 3) for a, b in E5))
    # the copy's links
    final_static = {}
    for i, e in enumerate(TR):
        if e[0] == "link" and i <= upto:
            key = frozenset((e[1], e[2]))
            final_static[key] = final_static.get(key, 0) + 1
    clean_edges = []
    for key, n in final_static.items():
        a_, b_ = sorted(key)
        clean_edges.append(link(a_, b_, POS_C, LW if n == 2 else MUT, 3, dash=(n == 1)))
    seen_anim = {}
    for key, n in final_static.items():
        seen_anim[key] = n
    for i, e in enumerate(TR):
        if e[0] == "link" and i > upto:
            key = frozenset((e[1], e[2]))
            a_, b_ = sorted(key)
            seen_anim[key] = seen_anim.get(key, 0) + 1
            if seen_anim[key] == 1:
                clean_edges.append(g("fade", T[i], link(a_, b_, POS_C, MUT, 3, dash=True)))
            else:
                clean_edges.append(g("fade", T[i], link(a_, b_, POS_C, LW, 3)))
    out.append("\n".join(clean_edges))
    out.append("\n".join(node(v, "on", POS_O) for v in range(1, 6)))
    out.append("\n".join(node_els))
    out.extend(ring_els)
    # the status line
    if end_text:
        states.append(end_text)
        times.append(t_end)
    keep = [(a_, b_) for a_, b_ in zip(states, times) if b_ is not None]
    out.append(staged([a_ for a_, _ in keep], [b_ for _, b_ in keep]))
    # the table
    if hdr:
        out.append(txt(8, 186, "recorded copies, and their neighbours", 12, MUT, anchor="start"))
    for v in ORDER:
        if v not in made:
            continue
        y = row_y(v)
        t = row_t[v]
        body = (node(v, "on", {v: (20, y)}, 8.5, 12) + arrow((32, y), (56, y), MUT, 2, gap2=0) + node(v, "copy", {v: (68, y)}, 8.5, 12))
        out.append(body if t is None else g("pop", t, body))
        st, tm = list_states[v]
        out.append(staged([codet(92, y + 5, s_, 14, LW, "start") for s_ in st], tm))
    return "\n".join(out)


def walk_times(plan, upto):
    """plan: {event index: time}. Missing indices are spaced after the previous one."""
    n = len(TRACE)
    T = [None] * n
    last = 0.0
    for i in range(n):
        if i in plan:
            T[i] = plan[i]
        else:
            T[i] = last + 0.5
        last = T[i]
    return T


# ---------- Card 2: the problem ----------
C = 2
t_node = at(C, "A node holds", default=0.3)
t_first = at(C, "You are given", default=5.0)
t_ret = at(C, "Return a copy", default=9.0)
t_same = at(C, "same numbers", default=12.0)
p = [txt(92, 20, "original", 13, MUT, cls="fade", d=0.1), g("fade", t_ret, txt(270, 20, "copy", 13, LIME))]
p.append(g("up", 0.1, graph_static(POS_O, "on")))
for k, (a, b) in enumerate(E5):
    p.append(link(a, b, POS_C, LW, 3, "draw", t_ret + 0.9 + 0.35 * k))
for k, v in enumerate([1, 2, 3, 4, 5]):
    p.append(g("pop", t_ret + 0.5 + 0.35 * k, node(v, "copy", POS_C)))
p.append(g("fade", t_first, ring(1, POS_O, LIME, 6)))
p.append(g("up", t_node, panel(8, 156, 168, 78) + txt(92, 178, "one node", 13, MUT) + codet(92, 202, "val: 2", 15, LW) + codet(92, 224, "neighbors: [1, 4]", 13, LIME)))
p.append(g("fade", t_ret, arrow((140, 16), (228, 16), LW, 2.6)))
p.append(g("pop", t_same, panel(184, 156, 168, 78, LIME) + bold(268, 192, "same numbers", 15, LIME) + bold(268, 216, "same links", 15, LIME)))
p.append(txt(180, 262, "returned: the copy of node 1", 14, MUT, cls="fade", d=t_ret + 2.6))
figs["TheProblem"] = "\n".join(p)

# ---------- Card 3: a copy shares nothing ----------
C = 3
t_new = at(C, "A deep copy", default=0.3)
t_same_ret = at(C, "Return the original", default=3.6)
t_never = at(C, "A copy node must", default=7.0)
t_change = at(C, "Change the copy", default=11.0)
X1, X2 = {1: (40, 62), 2: (136, 62)}, {1: (224, 62), 2: (320, 62)}
BOT1, BOT2 = {1: (40, 150), 2: (136, 150)}, {1: (224, 150), 2: (320, 150)}
c3 = [g("up", 0.1, panel(8, 8, 168, 212) + panel(184, 8, 168, 212))]
c3.append(txt(92, 28, "originals", 12, MUT) + txt(268, 28, "originals", 12, MUT))
c3.append(link(1, 2, X1, LW, 3) + link(1, 2, X2, LW, 3))
c3.append(node(1, "on", X1) + node(2, "on", X1) + node(1, "on", X2) + node(2, "on", X2))
c3.append(g("fade", t_new, txt(140, 108, "copies", 12, MUT) + txt(316, 108, "copies", 12, MUT)))
# left: the new copy of 1 lists the original 2 (a coral line up into the originals)
c3.append(g("fade", t_never - 0.2, link(1, 2, BOT2, LIME, 3)))
c3.append(g("fade", t_same_ret, f'<path d="M{BOT1[1][0] + 8} {BOT1[1][1] - 13} L{X1[2][0] - 8} {X1[2][1] + 14}" fill="none" stroke="{CORAL}" stroke-width="3.2" stroke-dasharray="6 5"/>'))
c3.append(g("pop", t_new + 0.3, node(1, "copy", BOT1)) + g("pop", t_new + 0.3, node(1, "copy", {1: (224, 150)})) + g("pop", t_new + 0.6, node(2, "copy", {2: (320, 150)})))
c3.append(g("fade", t_same_ret, node(2, "bad", X1)))
c3.append(g("up", t_same_ret + 0.3, bold(92, 198, "shares a node", 14, CORAL)))
c3.append(g("fade", t_never, bold(268, 198, "all new", 14, LIME)))
c3.append(g("fade", t_change, caption("Change one, the other stays put.", 0, y=256)))
figs["NothingShared"] = "\n".join(c3)

# ---------- Card 4: the rules ----------
C = 4
t_100 = at(C, "There are up to", default=0.3)
t_99 = at(C, "One node can", default=6.5)
t_reach = at(C, "Every node can", default=12.0)
t_empty = at(C, "The graph may", default=15.0)
r4 = []
r4.append(g("up", t_100, panel(8, 8, 168, 124) + bold(92, 66, "100", 40, LIME) + txt(92, 96, "nodes at most,", 14, LW) + txt(92, 116, "numbered from 1", 13, MUT)))
r4.append(g("up", t_99, panel(184, 8, 168, 124) + bold(268, 66, "9,900", 36, LIME) + txt(268, 96, "neighbour entries", 14, LW) + txt(268, 116, "at most (100 x 99)", 13, MUT)))
reach = {v: (x * 0.78 + 28, y * 0.78 + 160) for v, (x, y) in MINI.items()}
r4.append(g("up", t_reach, panel(8, 144, 168, 124) + "".join(link(a, b, reach, MUT, 2.4) for a, b in E5)
            + "".join(node(v, "on", reach, 9, 12) for v in range(1, 6)) + txt(92, 258, "all reached from node 1", 12, LIME)))
r4.append(g("fade", t_reach + 0.4, ring(1, reach, LIME, 4, 9)))
r4.append(g("up", t_empty, panel(184, 144, 168, 124) + codet(268, 192, "[]", 26, LW) + bold(268, 226, "empty graph", 14, LW) + txt(268, 248, "return nothing", 13, LIME)))
figs["TheRules"] = "\n".join(r4)

# ---------- Card 5: where does a link lead back? ----------
C = 5
t_lists = at(C, "Node one lists", default=0.3)
t_say = at(C, "Say you copy", default=4.5)
t_start = at(C, "Start at one", default=9.0)
t_end = at(C, "Where does it end", default=14.0)
P2 = {1: (110, 52), 2: (250, 52)}
c5 = [link(1, 2, P2, LW, 3, "draw", t_lists + 0.2), g("pop", 0.1, node(1, "on", P2, 17, 16) + node(2, "on", P2, 17, 16))]
chips = [1, 2, 1, 2, 1, 2, 1, 2]
gap = max(0.5, (t_end - t_start - 0.8) / 7)
c5.append(g("fade", t_say, txt(8, 118, "copies made, in order", 13, MUT, anchor="start")))
for k, v in enumerate(chips):
    x = 8 + k * 43
    t = t_start + gap * k
    state = "hit" if k < 2 else "bad"
    c5.append(g("pop", t, chip(x, 130, f"{v}", state, 39, 34, 16)))
    c5.append(g("out", t + gap * 0.9, g("fade", t, ring(v, P2, LIME if k < 2 else CORAL, 6, 17)))) if k < 7 else c5.append(g("fade", t, ring(v, P2, CORAL, 6, 17)))
c5.append(g("fade", t_end - 0.2, txt(180, 190, "the second 1 is a new copy of the same node", 13, CORAL)))
c5.append(g("pop", t_end, f'<rect x="8" y="204" width="344" height="52" rx="12" fill="{CORAL}"/>' + bold(180, 237, "it never stops", 22, INK)))
figs["BackLink"] = "\n".join(c5)

# ---------- Card 6: already copied? ----------
C = 6
t_twice = at(C, "The trouble is", default=0.3)
t_ask = at(C, "ask two questions", default=4.0)
t_q1 = at(C, "Has it been", default=6.0)
t_q2 = at(C, "where is its copy", default=9.0)
c6 = [txt(92, 20, "original", 13, MUT), txt(270, 20, "copy", 13, LIME)]
c6.append(graph_static(POS_O, "on"))
c6.append(link(1, 2, POS_C, MUT, 3, dash=True))
c6.append(node(3, "ghost", POS_C) + node(4, "ghost", POS_C) + node(5, "ghost", POS_C) + node(1, "copy", POS_C) + node(2, "copy", POS_C))
c6.append(g("fade", t_twice, ring(2, POS_O, LIME, 5)))
# we stand on 2 and follow the link back to 1
c6.append(g("fade", t_ask, link(2, 1, POS_O, CORAL, 5) + node(1, "on", POS_O) + node(2, "on", POS_O) + ring(1, POS_O, CORAL, 5) + ring(2, POS_O, LIME, 5)))
c6.append(g("pop", t_q1, panel(8, 170, 168, 54, CORAL) + bold(92, 194, "copied yet?", 16, CORAL) + txt(92, 213, "node 1 again", 13, MUT)))
c6.append(g("fade", t_q2, ring(1, POS_C, LIME, 5)))
c6.append(g("pop", t_q2, panel(184, 170, 168, 54, LIME) + bold(268, 194, "where is it?", 16, LIME) + txt(268, 213, "its copy, ready to reuse", 13, MUT)))
c6.append(g("fade", t_q2 + 1.2, caption("Look before you copy.", 0, y=262)))
figs["AlreadyCopied"] = "\n".join(c6)

# ---------- Card 8: the list of pairs ----------
C = 8
t_keep = at(C, "Keep a list", default=0.3)
t_arrive = at(C, "On arriving", default=5.0)
t_found = at(C, "Found it", default=10.0)
t_notf = at(C, "Not found", default=12.0)
t_endc = total(C, 22.0)
LIST_EVENTS = [0, 1, 2, 4, 5]          # enter events shown: 1 make, 2 make, 1 found, 4 make, 2 found
steps8 = [(1, "make", []), (2, "make", [1]), (1, "found", [1]), (4, "make", [1, 2]), (2, "found", [1, 2])]
t0 = 3.0
gap8 = max(2.0, (t_endc - t0 - 0.5) / 5)
T8 = [t0 + gap8 * k for k in range(5)]
c8 = [txt(92, 20, "original", 13, MUT), txt(270, 20, "copy", 13, LIME)]
c8.append("\n".join(link(a, b, POS_O, LW, 3) for a, b in E5))
c8.append("\n".join(node(v, "on", POS_O) for v in range(1, 6)))
made8 = [(1, 0), (2, 1), (4, 3)]
c8.append(link(1, 2, POS_C, LW, 3, "fade", T8[1] + 1.2) + link(2, 4, POS_C, LW, 3, "fade", T8[3] + 1.4))
for v, k in made8:
    c8.append(g("pop", T8[k] + 0.9 + (0.0 if v != 4 else 0.3), node(v, "copy", POS_C)))
for k, (v, kind, scan) in enumerate(steps8):
    c8.append(g("out", T8[k] + gap8 - 0.15, g("fade", T8[k], ring(v, POS_O, LIME))))
# the list of pairs: three slots
c8.append(txt(8, 164, "list of pairs", 13, MUT, anchor="start"))
SLOT = [(8 + 114 * i, 172) for i in range(3)]
for i, (sx, sy) in enumerate(SLOT):
    c8.append(f'<rect x="{sx}" y="{sy}" width="108" height="34" rx="8" fill="{P}" stroke="{MID}" stroke-width="1.5"/>')
for (v, k), (sx, sy) in zip(made8, SLOT):
    c8.append(g("pop", T8[k] + 0.9, node(v, "on", {v: (sx + 22, sy + 17)}, 11, 13) + arrow((sx + 38, sy + 17), (sx + 66, sy + 17), MUT, 2) + node(v, "copy", {v: (sx + 82, sy + 17)}, 11, 13)))
# the scan: each earlier slot flashes while we look for the node
for k, (v, kind, scan) in enumerate(steps8):
    for j, sv in enumerate(scan):
        hit = kind == "found" and sv == v
        sx, sy = SLOT[j]
        tt = T8[k] + 0.35 + 0.4 * j
        col = LIME if hit else CORAL
        c8.append(g("out", tt + 0.5, g("fade", tt, f'<rect x="{sx}" y="{sy}" width="108" height="34" rx="8" fill="none" stroke="{col}" stroke-width="3"/>')))
words = []
for k, (v, kind, scan) in enumerate(steps8):
    if kind == "make":
        w = "empty list" if not scan else f"not in the list"
        words.append(bold(180, 244, f"at {v}: " + ("list is empty" if not scan else f"{lst(scan)} is not {v}"), 14, CORAL if scan else MUT) + txt(180, 266, "so make a copy and add the pair", 13, LIME))
    else:
        words.append(bold(180, 244, f"at {v}: found its pair", 14, LIME) + txt(180, 266, "so reuse the copy", 13, LIME))
c8.append(staged(words, [T8[k] + 0.3 for k in range(5)]))
figs["ListWalk"] = "\n".join(c8)

# ---------- Card 9: the list scan costs ----------
C = 9
t_ar = at(C, "Every arrival", default=0.3)
t_here = at(C, "Here eleven", default=5.5)
t_grow = at(C, "The list grows", default=11.0)
t_100c = at(C, "For one hundred", default=15.0)
c9 = [txt(8, 22, "entries looked at, per arrival", 13, MUT, anchor="start", cls="fade", d=t_ar)]
BW = 22
for k, (v, looked, hit) in enumerate(SCANS):
    x = 44 + k * 28
    h = max(looked * 18, 3)
    t = t_ar + 0.5 + 0.12 * k if k < 6 else t_here + 0.1 * (k - 6)
    c9.append(f'<rect class="up" style="--d:{t:.2f}s" x="{x}" y="{136 - h}" width="{BW}" height="{h}" rx="4" fill="{LIME if hit else CORAL}"/>')
    c9.append(txt(x + BW / 2, 152, str(looked), 13, LW, cls="fade", d=t + 0.1))
    c9.append(txt(x + BW / 2, 168, str(v), 12, MUT, cls="fade", d=t + 0.1))
c9.append(txt(8, 152, "scans", 12, MUT, anchor="start", cls="fade", d=t_ar) + txt(8, 168, "node", 12, MUT, anchor="start", cls="fade", d=t_ar))
c9.append(g("pop", t_here, bold(180, 200, "11 arrivals, 24 entries", 16, LW)))
c9.append(g("fade", t_grow, txt(180, 220, "each search starts at the front of a longer list", 13, MUT)))
c9.append(g("up", t_100c, panel(8, 232, 344, 54, CORAL) + txt(180, 252, "100 nodes, every one linked to every other", 13, MUT) + bold(180, 275, f"{fmt(LIST_K)} entries looked at", 17, CORAL)))
figs["ListCost"] = "\n".join(c9)

# ---------- Card 10: the key idea ----------
C = 10
t_keep = at(C, "Keep a hash map", default=0.3)
t_one = at(C, "One lookup", default=5.0)
t_isl = at(C, "This is the visited", default=11.0)
COLX = (92, 268)
ROWY = [52 + 40 * i for i in range(5)]
k10 = [txt(92, 22, "original", 13, MUT), txt(268, 22, "copy", 13, LIME)]
for i in range(5):
    v = i + 1
    k10.append(g("fade", t_keep + 0.2 + 0.5 * i, arrow((COLX[0] + 22, ROWY[i]), (COLX[1] - 22, ROWY[i]), LW, 2.6)))
    k10.append(g("pop", 0.1 + 0.1 * i, node(v, "on", {v: (COLX[0], ROWY[i])}, 15, 15)))
    k10.append(g("pop", t_keep + 0.5 * i, node(v, "copy", {v: (COLX[1], ROWY[i])}, 15, 15)))
k10.append(g("fade", t_one, ring(4, {4: (COLX[0], ROWY[3])}, LIME, 6, 15) + f'<rect x="{COLX[0] + 24}" y="{ROWY[3] - 12}" width="{COLX[1] - COLX[0] - 48}" height="24" rx="6" fill="none" stroke="{LIME}" stroke-width="3"/>'))
k10.append(g("pop", t_one + 0.5, bold(180, 244, "look up 4: its copy, one step", 15, LIME)))
k10.append(g("fade", t_isl, txt(180, 272, "the visited marks of the island pattern,", 13, MUT) + txt(180, 288, "with a copy stored on each mark", 13, MUT)))
figs["KeyIdea"] = "\n".join(k10)

# ---------- Card 11: record before you follow ----------
C = 11
t_make = at(C, "Make the copy", default=0.3)
t_only = at(C, "Only then", default=4.5)
t_back = at(C, "When a link", default=7.5)
t_late = at(C, "Record it later", default=11.5)
c11 = [g("up", 0.1, panel(8, 8, 344, 112, LIME) + bold(180, 32, "record, then follow the links", 15, LIME))]
rowA = [("make 1", "hit"), ("record 1", "hit"), ("make 2", "hit"), ("record 2", "hit"), ("1 found", "hit")]
tA = [t_make, t_make + 1.4, t_only, t_only + 1.2, t_back + 0.6]
for i, ((lab, st), t) in enumerate(zip(rowA, tA)):
    c11.append(g("pop", t, chip(14 + i * 67, 46, lab, st, 63, 34, 12)))
c11.append(g("fade", t_back + 1.4, bold(180, 106, "stops: no new copy", 15, LIME)))
c11.append(g("up", 0.1, panel(8, 132, 344, 112, CORAL) + bold(180, 156, "follow the links, record later", 15, CORAL)))
rowB = ["make 1", "make 2", "make 1", "make 2", "make 1"]
for i, lab in enumerate(rowB):
    c11.append(g("pop", t_late + 0.4 * i, chip(14 + i * 67, 170, lab, "bad", 63, 34, 12)))
c11.append(g("fade", t_late + 2.2, bold(180, 230, "goes round forever", 15, CORAL)))
c11.append(g("fade", t_late + 3.0, caption("The record is what stops the loop.", 0, y=272)))
figs["RegisterFirst"] = "\n".join(c11)

# ---------- Cards 12 and 13: the walk ----------
C = 12
# events 0..12 are card A
plan = {0: at(C, "Start at one", default=0.4), 1: at(C, "The first neighbour", default=4.3),
        2: at(C, "Two lists one", default=6.5), 3: at(C, "so reuse that", default=9.0),
        4: at(C, "Then four is", default=11.0), 5: at(C, "It lists two", default=13.0), 6: at(C, "recorded too", default=14.5),
        7: at(C, "Then three is", default=16.0), 8: at(C, "Three lists one", default=18.0), 9: at(C, "Three lists one", default=18.0) + 0.7,
        10: at(C, "and four", default=20.0), 11: at(C, "and four", default=20.0) + 0.7, 12: at(C, "no new copies", default=23.0)}
TA = walk_times(plan, -1)
TPA = {0: at(C, "Make its copy", default=1.2), 1: at(C, "so copy it too", default=5.3), 4: plan[4] + 0.6, 7: plan[7] + 0.6}
TPA_l = [TPA.get(i, TA[i]) for i in range(len(TRACE))]
for i in range(1, 13):
    assert TA[i] >= TA[i - 1] - 1e-6, ("walk A out of order", i, TA)
wA = walk_scene(TA, TPA_l, -1, end_text=txt(180, 162, "four copies made, none repeated", 14, LIME), t_end=at(C, "no new copies", default=23.0, end=True) + 0.3, last=12)
figs["Walk"] = wA

C = 13
planB = {13: at(C, "so four lists", default=3.0), 14: at(C, "Four's next neighbour", default=4.5),
         15: at(C, "Five lists four", default=9.0), 16: at(C, "which is recorded", default=11.0),
         17: at(C, "Five is finished", default=13.0), 18: at(C, "so four lists it", default=14.5),
         19: at(C, "Four is finished", default=16.0), 20: at(C, "so two lists four", default=17.5),
         21: at(C, "and one lists", default=19.0) - 0.2, 22: at(C, "one lists two", default=19.5),
         23: at(C, "one's second", default=22.5), 24: at(C, "already recorded", default=24.5), 25: at(C, "The copy is", default=26.0)}
TB = [0.0] * 13 + [planB[i] for i in range(13, 26)]
TPB = [0.0] * 13 + [planB[i] for i in range(13, 26)]
TPB[14] = at(C, "Make its copy", default=6.5)
for i in range(14, 26):
    assert TB[i] >= TB[i - 1] - 1e-6, ("walk B out of order", i, TB)
wB = walk_scene(TB, TPB, 12, end_text=txt(180, 162, "5 copies, 10 neighbour entries", 14, LIME), t_end=planB[25] + 0.4)
figs["WalkBack"] = wB

# ---------- Code card ----------
SRC = open(os.path.join(HERE, "solution.py")).read().split("\n")
KW = {"def", "if", "return", "in", "for", "is"}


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


i0 = SRC.index("def clone_graph(node):")
i1 = SRC.index("    return copy(node)", i0)
CA = [l_ for l_ in SRC[i0:i1 + 1] if l_.strip()]
assert len(CA) == 13 and CA[5].strip() == "if old in copies:" and CA[8].strip() == "copies[old] = new", CA
figs["CodeClone"] = code_window(code_lines(CA), y0=4, lh=19, hl=(5, 8))

# ---------- Cost ----------
C = 15
t_l = at(C, "The list scan", default=0.3)
t_m = at(C, "The hash map", default=6.0)
t_once = at(C, "Each node is", default=12.0)
c15 = [txt(8, 24, "scan a list of pairs", 13, MUT, anchor="start", cls="fade", d=t_l)]
c15.append(f'<rect class="grow" style="--d:{t_l + 0.3:.2f}s" x="8" y="34" width="344" height="26" rx="5" fill="{CORAL}"/>')
c15.append(bold(346, 52, f"{fmt(LIST_K)} steps", 15, INK, anchor="end", cls="fade", d=t_l + 1.2))
c15.append(txt(8, 100, "look up in a hash map", 13, MUT, anchor="start", cls="fade", d=t_m))
c15.append(f'<rect class="grow" style="--d:{t_m + 0.2:.2f}s" x="8" y="110" width="{344 * MAP_K / LIST_K:.1f}" height="26" rx="2" fill="{LIME}"/>')
c15.append(bold(8 + 344 * MAP_K / LIST_K + 10, 129, f"{fmt(MAP_K)} steps", 15, LIME, anchor="start", cls="fade", d=t_m + 1.0))
c15.append(g("pop", t_m + 1.6, panel(8, 156, 344, 46) + bold(180, 186, "about fifty times fewer", 17, LIME)))
c15.append(g("up", t_once, panel(8, 214, 344, 68, MID) + txt(180, 238, "100 nodes, 9,900 neighbour entries", 13, MUT) + bold(180, 264, "one look up per entry, plus one", 15, LW)))
figs["Cost"] = "\n".join(c15)

# ---------- Watch out ----------
C = 16
t_e = at(C, "An empty graph", default=0.3)
t_o = at(C, "One node", default=5.0)
t_late2 = at(C, "never record", default=11.0)
w16 = []
w16.append(g("up", t_e, panel(8, 8, 344, 76) + codet(40, 56, "[]", 24, LW) + arrow((66, 50), (110, 50), MUT, 2.4) + bold(130, 46, "return nothing", 16, LIME, anchor="start") + txt(130, 66, "no first node to copy", 13, MUT, anchor="start")))
one = {1: (40, 134)}
one2 = {1: (150, 134)}
w16.append(g("up", t_o, panel(8, 96, 344, 76) + node(1, "on", one, 16, 15) + arrow((62, 134), (118, 134), MUT, 2.4) + node(1, "copy", one2, 16, 15)
             + bold(186, 130, "one copy, with", 15, LIME, anchor="start") + bold(186, 150, "an empty list", 15, LIME, anchor="start")))
w16.append(g("up", t_late2, panel(8, 184, 344, 98, CORAL) + bold(180, 210, "record after the neighbours?", 15, CORAL)
             + chip(14, 224, "make 1", "bad", 63, 30, 12) + chip(81, 224, "make 2", "bad", 63, 30, 12) + chip(148, 224, "make 1", "bad", 63, 30, 12)
             + bold(250, 244, "never ends", 15, CORAL, anchor="start") + txt(180, 272, "record first, always", 13, MUT)))
figs["WatchOut"] = "\n".join(w16)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = re.sub(r"\n\s*\n", "\n", body)
    assert "{" not in body and "}" not in body, name
    assert 'class="' not in re.sub(r'class="[^"]*"', "", body)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
