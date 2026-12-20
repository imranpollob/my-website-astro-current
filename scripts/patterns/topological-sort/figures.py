"""Generate the topological-sort short's figures (inner SVG only, no braces).

    python3 -I scripts/patterns/topological-sort/figures.py src/components/shorts/figures/topological-sort

The traces come from the tested module topo_sort.py. The walk timings come from the narration's
word timings (public/shorts/topological-sort/audio/manifest.json) when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from topo_sort import (COURSES, ARROWS, CYCLE_NODES, CYCLE_ARROWS, kahn_trace, round_trace,  # noqa: E402
                       topo_order, count_needs, count_rounds)

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "topological-sort", "audio", "manifest.json")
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


# ---------- the course graph ----------
BW, BH = 64, 30                       # course box
POS = {"Code": (44, 40), "Math": (44, 150), "Web": (136, 40), "Data": (136, 100),
       "Graphs": (228, 150), "Project": (316, 95)}
CPOS = {"Code": (44, 95), "Data": (150, 95), "Graphs": (292, 40), "Web": (292, 150)}   # the cycle example


def box(name, pos, state="on"):
    x, y = pos[name]
    fill, ink, stroke = {"on": (LW, G, LW), "done": (P, MUT, MID), "hit": (LIME, G, LIME),
                         "bad": (CORAL, INK, CORAL), "ghost": (P, LW, MID)}[state]
    return (f'<rect x="{x - BW / 2:g}" y="{y - BH / 2:g}" width="{BW}" height="{BH}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{ink}">{name}</text>')


def badge_xy(name, pos):
    x, y = pos[name]
    return x + BW / 2 - 4, y - BH / 2


def badge(name, pos, v, state=None):
    bx, by = badge_xy(name, pos)
    state = state or ("zero" if v == 0 else "wait")
    fill, ink, stroke = {"zero": (LIME, G, LIME), "wait": (G, LW, LW), "done": (MID, MUT, MID),
                         "bad": (CORAL, INK, CORAL)}[state]
    return (f'<circle cx="{bx:g}" cy="{by:g}" r="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{bx:g}" y="{by + 4.5:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{v}</text>')


def _clip(cx_, cy_, dx, dy, pad):
    """Distance along (dx, dy) from a box centre to its edge, plus pad."""
    tx = (BW / 2 + pad) / abs(dx) if dx else math.inf
    ty = (BH / 2 + pad) / abs(dy) if dy else math.inf
    return min(tx, ty)


def arrow(a, b, pos, color=LW, width=2.2, cls="", d=None, extra=""):
    (x1, y1), (x2, y2) = pos[a], pos[b]
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    s = _clip(x1, y1, ux, uy, 2)
    e = _clip(x2, y2, ux, uy, 3)
    sx, sy = x1 + ux * s, y1 + uy * s
    ex, ey = x2 - ux * e, y2 - uy * e
    # arrowhead
    hx, hy = ex - ux * 9, ey - uy * 9
    px, py = -uy * 5, ux * 5
    head = f'M{ex:.1f} {ey:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z'
    line = f'M{sx:.1f} {sy:.1f} L{hx:.1f} {hy:.1f}'
    a_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    draw = ' pathLength="1"' if "draw" in cls else ""
    body = (f'<path{draw} d="{line}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<path d="{head}" fill="{color}"/>')
    if "draw" in cls:   # the line draws, then the head pops
        return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{line}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
                f'<path class="fade" style="--d:{d + 0.45:.2f}s" d="{head}" fill="{color}"/>')
    return f'<g{a_}{extra}>{body}</g>'


def graph(pos=POS, nodes=COURSES, arrows=ARROWS, cls=None, d=0.0, arrow_color=LW):
    body = "\n".join(arrow(a, b, pos, arrow_color) for a, b in arrows) + "\n" + "\n".join(box(v, pos) for v in nodes)
    return g(cls, d, body) if cls else body


# chips for the queue and the order rows
CW, CH = 54, 26


def chip(x, y, name, state="on"):
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "panel": (P, LW), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{CW}" height="{CH}" rx="6" fill="{fill}"/>'
            f'<text x="{x + CW / 2:g}" y="{y + 18:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{ink}">{name}</text>')


QX, QY = 66, 184          # queue chips: first x, y
OX, OY = 8, 244           # order chips: first x, y
OSTEP = CW + 4


def queue_state(names):
    if not names:
        return txt(QX, QY + 18, "empty", 13, MUT, anchor="start")
    return "".join(chip(QX + i * OSTEP, QY, n, "on") for i, n in enumerate(names))


def frame_labels():
    return (txt(8, QY + 18, "queue", 13, MUT, anchor="start") +
            f'<line x1="60" y1="{QY - 4}" x2="60" y2="{QY + CH + 4}" stroke="{MID}" stroke-width="2"/>' +
            txt(8, OY - 8, "order", 13, MUT, anchor="start"))


def kahn_scene(events, n_static, times, pos=POS, nodes=COURSES, arrows=ARROWS, show_queue=True, show_order=True,
               t_badges=None, drop_t=None, q_d=None, join_t=None, arrow_d=None):
    """Draw the graph with in-degree badges, the ready queue and the order row.
    events: kahn_trace output. The first n_static takes are already done; take k (k >= n_static) starts at
    times[k - n_static]. Returns (svg, schedule) where schedule lists the event times for checks."""
    start = events[0]
    takes = events[1:]
    counts = dict(start[1])
    queue = list(start[2])
    order = []
    done_nodes = set()
    for e in takes[:n_static]:
        _, v, drops, q_after = e
        order.append(v)
        done_nodes.add(v)
        for w, c, _ in drops:
            counts[w] = c
        queue = list(q_after)
    # timeline per take
    sched = []
    badge_seq = {v: [(counts[v], None)] for v in nodes}
    q_seq = [(list(queue), q_d, "take")]
    take_t, arrow_t = {}, {}
    for k, e in enumerate(takes[n_static:n_static + len(times)]):
        _, v, drops, q_after = e
        T = times[k]
        take_t[v] = T
        arrow_t[v] = (arrow_d or {}).get(v, T + 0.35)
        q = q_seq[-1][0][1:]
        q_seq.append((list(q), T, "take"))
        for j, (w, c, joined) in enumerate(drops):
            tj = drop_t[k][j] if drop_t else T + 0.7 + 0.5 * j
            badge_seq[w].append((c, tj))
            if joined:
                q = q + [w]
                q_seq.append((list(q), (join_t or {}).get(w, tj + 0.1), "join"))
            sched.append(tj)
        assert q == q_after, (v, q, q_after)
        sched.append(T)
    out, flashes = [], []
    # arrows: done ones dim, the rest fade (gone) when their source is taken
    for a, b in arrows:
        if a in done_nodes:
            out.append(f'<g opacity=".15">{arrow(a, b, pos)}</g>')
        elif a in arrow_t:
            out.append(arrow(a, b, pos, cls="gone", d=arrow_t[a]))
        else:
            out.append(arrow(a, b, pos))
    # boxes and badges
    for v in nodes:
        if v in done_nodes:
            out.append(box(v, pos, "done") + badge(v, pos, 0, "done"))
            continue
        out.append(box(v, pos))
        seq = badge_seq[v]
        if t_badges is not None:      # badges pop in (the idea card), and the arrows counted flash lime
            out.append(g("pop", t_badges[v], badge(v, pos, seq[0][0])))
            for a, b in arrows:
                if b == v:
                    flashes.append(g("out", t_badges[v] + 1.1, g("fade", t_badges[v] - 0.1, arrow(a, b, pos, LIME, 3))))
        else:
            vals = [badge(v, pos, c) for c, _ in seq]
            ts = [t for _, t in seq]
            out.append(staged(vals, ts))
        if v in take_t:
            out.append(g("fade", take_t[v], box(v, pos, "done") + badge(v, pos, 0, "done")))
    out[len(arrows):len(arrows)] = flashes
    if show_queue:
        out.append(frame_labels() if show_order else txt(8, QY + 18, "queue", 13, MUT, anchor="start") +
                   f'<line x1="60" y1="{QY - 4}" x2="60" y2="{QY + CH + 4}" stroke="{MID}" stroke-width="2"/>')
        # a take redraws the whole queue (its front left); a join only adds a chip at the back
        take_times = [t for _, t, kind in q_seq if kind == "take"]
        for k, (q, t, kind) in enumerate(q_seq):
            later_takes = [tt for tt in take_times if tt is not None and (t is None or tt > t)]
            end = later_takes[0] if later_takes else None
            if kind == "join":
                el = chip(QX + (len(q) - 1) * OSTEP, QY, q[-1], "on")
            else:
                el = queue_state(q)
                if not q and k + 1 < len(q_seq) and q_seq[k + 1][2] == "join":
                    end = q_seq[k + 1][1]          # "empty" goes before a chip joins
            el = g("fade", t, el) if t is not None else el
            if end is not None:
                el = g("out", end - 0.32, el)
            out.append(el)
    if show_order:
        for i in range(len(nodes)):
            out.append(f'<rect x="{OX + i * OSTEP}" y="{OY}" width="{CW}" height="{CH}" rx="6" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 3"/>')
        for i, v in enumerate(order):
            out.append(chip(OX + i * OSTEP, OY, v, "hit"))
        for v, T in take_t.items():
            i = len(order) + list(take_t).index(v)
            out.append(g("pop", T + 0.1, chip(OX + i * OSTEP, OY, v, "hit")))
    return "\n".join(out), sorted(sched)


EV = kahn_trace(COURSES, ARROWS)
ORDER = topo_order(COURSES, ARROWS)
assert [e[1] for e in EV[1:]] == ORDER
figs = {}

# ---------- Card 9: the walk, synced to the narration ----------
C9 = 9
t9 = [at(C9, "Take " + v, default=2.0 + 2.4 * k) for k, v in enumerate(ORDER)]
svg, sched = kahn_scene(EV, 0, t9)
# the next take starts only after the previous take's count drops are shown
for k in range(1, len(t9)):
    prev_drops = len(EV[k][2])
    assert t9[k] >= t9[k - 1] + 0.7 + 0.5 * max(prev_drops - 1, 0) + 0.4, ("walk too fast", k, t9)
t_end = at(C9, "Every arrow", default=t9[-1] + 2.0)
# every arrow redrawn as an arc under the order row, all pointing forward (left to right)
opos = {v: i for i, v in enumerate(ORDER)}
arcs = []
for k, (a, b) in enumerate(sorted(ARROWS, key=lambda e: opos[e[1]] - opos[e[0]])):
    i, j = opos[a], opos[b]
    assert i < j
    x1, x2 = OX + i * OSTEP + CW / 2, OX + j * OSTEP + CW / 2
    y0 = OY + CH + 2
    h = 8 + 10 * (j - i)
    xm, cy2 = (x1 + x2) / 2, y0 + h
    assert y0 + h / 2 <= 292
    tx, ty = x2 - xm, y0 - cy2
    L = math.hypot(tx, ty)
    ux, uy = tx / L, ty / L
    hx, hy = x2 - ux * 7, y0 - uy * 7
    px, py = -uy * 4, ux * 4
    arcs.append(f'<g class="fade" style="--d:{t_end + 0.12 * k:.2f}s"><path d="M{x1:g} {y0} Q{xm:g} {cy2} {hx:.1f} {hy:.1f}" fill="none" stroke="{LIME}" stroke-width="1.8" stroke-linecap="round"/>'
                f'<path d="M{x2:g} {y0} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z" fill="{LIME}"/></g>')
assert t_end > t9[-1] + 0.5
figs["Walk"] = svg + "\n" + "\n".join(arcs)


def ring(name, pos, color=LIME, pad=5):
    x, y = pos[name]
    return (f'<rect x="{x - BW / 2 - pad:g}" y="{y - BH / 2 - pad:g}" width="{BW + 2 * pad}" height="{BH + 2 * pad}" rx="11" '
            f'fill="none" stroke="{color}" stroke-width="2.5"/>')


START = EV[0][1]
assert START == {"Code": 0, "Data": 2, "Graphs": 2, "Math": 0, "Project": 2, "Web": 1}

# ---------- Cover: the graph with its counts, and the order it gives ----------
cv = [graph()]
cv += [g("pop", 0.3 + 0.1 * i, badge(v, POS, START[v])) for i, v in enumerate(COURSES)]
cv.append(txt(8, 206, "order", 13, MUT, anchor="start"))
cv += [g("pop", 1.0 + 0.15 * i, chip(OX + i * OSTEP, 214, v, "hit")) for i, v in enumerate(ORDER)]
cv.append(caption("Every arrow points forward.", 2.0, y=270))
figs["Cover"] = "\n".join(cv)

# ---------- Card 2: the question ----------
C2 = 2
t_arrow = at(C2, "An arrow", default=2.5)
t_md = at(C2, "Math comes", default=5.0)
t_q = at(C2, "In what", default=7.5)
q = [g("pop", 0.3 + 0.12 * i, box(v, POS)) for i, v in enumerate(COURSES)]
for k, (a, b) in enumerate(ARROWS):
    q.append(arrow(a, b, POS, LW, cls="draw", d=t_arrow + 0.2 * k))
q.append(g("out", t_md + 1.8, g("fade", t_md, arrow("Math", "Data", POS, LIME, 3.5))))
q.append(g("fade", t_md, ring("Math", POS) + ring("Data", POS)))
q.append(txt(8, 206, "order", 13, MUT, anchor="start", cls="fade", d=t_q - 0.2))
for i in range(6):
    q.append(g("pop", t_q + 0.1 * i,
               f'<rect x="{OX + i * OSTEP}" y="214" width="{CW}" height="{CH}" rx="6" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 3"/>'
               + bold(OX + i * OSTEP + CW / 2, 232, "?", 14, MUT)))
q.append(caption("Keep every arrow pointing forward.", t_q + 0.9, y=272))
figs["TheQuestion"] = "\n".join(q)

# ---------- Card 3: guessing an order ----------
C3 = 3
t_alpha = at(C3, "Taking them", default=0.8)
t_dm = at(C3, "Data would", default=2.5)
t_try = at(C3, "Trying every", default=4.5)
t_six = at(C3, "six courses", default=6.0)
t_fift = at(C3, "fifteen courses", default=8.0)
RY = 70
ax = {v: OX + i * OSTEP + CW / 2 for i, v in enumerate(COURSES)}
apos = {v: i for i, v in enumerate(COURSES)}


def arc(a, b, color, d, below):
    x1, x2 = ax[a], ax[b]
    dist = abs(apos[a] - apos[b])
    h = 10 + 12 * dist
    y0 = RY + CH + 2 if below else RY - 2
    cy = y0 + h if below else y0 - h
    xm = (x1 + x2) / 2
    # end tangent of the quadratic: from the control point to the end
    tx, ty = x2 - xm, y0 - cy
    L = math.hypot(tx, ty)
    ux, uy = tx / L, ty / L
    hx, hy = x2 - ux * 8, y0 - uy * 8
    px, py = -uy * 4.5, ux * 4.5
    return (f'<g class="fade" style="--d:{d:.2f}s"><path d="M{x1:g} {y0} Q{xm:g} {cy} {hx:.1f} {hy:.1f}" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M{x2:g} {y0} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z" fill="{color}"/></g>')


gs = [txt(8, 18, "alphabetical", 13, MUT, anchor="start", cls="fade", d=t_alpha)]
gs.append(g("up", t_alpha, "".join(chip(OX + i * OSTEP, RY, v, "on") for i, v in enumerate(COURSES))))
k_f = k_b = 0
for a, b in ARROWS:
    if apos[a] < apos[b]:
        gs.append(arc(a, b, MUT, t_alpha + 0.6 + 0.15 * k_f, False)); k_f += 1
    else:
        gs.append(arc(a, b, CORAL, t_dm + 0.25 * k_b, True)); k_b += 1
gs.append(bold(180, 150, "✗ 3 arrows point backward", 15, CORAL, cls="fade", d=t_dm + 0.8))
gs.append(g("up", t_try, f'<rect x="8" y="168" width="344" height="96" rx="12" fill="{P}"/>'
            + txt(24, 192, "try every order instead", 13, MUT, anchor="start")))
gs.append(g("fade", t_six, txt(24, 220, "6 courses", 15, LW, anchor="start") + bold(336, 220, "720 orders", 15, LW, anchor="end")))
gs.append(g("fade", t_fift, txt(24, 248, "15 courses", 15, LW, anchor="start") + bold(336, 248, "1,307,674,368,000", 15, CORAL, anchor="end")))
assert math.factorial(6) == 720 and math.factorial(15) == 1307674368000
gs.append(caption("Wrong, or far too slow.", t_fift + 1.4, y=288, color=CORAL))
figs["GuessOrders"] = "\n".join(gs)

# ---------- Card 4: which course first? ----------
C4 = 4
t_look = at(C4, "Look for", default=0.8)
t_cm = at(C4, "Code and Math", default=3.5)
t_fin = at(C4, "Now imagine", default=5.5)
t_what = at(C4, "What changes", default=7.5)
sf = [graph()]
sf.append(g("fade", t_cm, box("Code", POS, "hit") + box("Math", POS, "hit")))
sf.append(g("pop", t_cm, ring("Code", POS) + ring("Math", POS)))
sf.append(bold(180, 206, "nothing points into Code or Math", 14, LIME, cls="fade", d=t_cm + 0.3))
sf.append(g("fade", t_fin, box("Code", POS, "done") + box("Math", POS, "done")))
for a, b in ARROWS:
    if a in ("Code", "Math"):
        sf.append(g("fade", t_fin + 0.3, arrow(a, b, POS, MID, 2.6)))
for k, v in enumerate(["Web", "Data", "Graphs"]):
    bx, by = badge_xy(v, POS)
    sf.append(g("pop", t_what + 0.2 * k, f'<circle cx="{bx:g}" cy="{by:g}" r="10" fill="{G}" stroke="{LIME}" stroke-width="1.5"/>'
                + bold(bx, by + 5, "?", 14, LIME)))
sf.append(caption("Finish them. What changes?", t_what + 0.8, y=262))
figs["StartFree"] = "\n".join(sf)

# ---------- Card 6: count the arrows coming in ----------
C6 = 6
t_dgp = at(C6, "Data, Graphs", default=3.0)
t_web = at(C6, "Web has", default=5.0)
t_cm6 = at(C6, "Code and Math", default=6.5)
t_q6 = at(C6, "into a queue", default=8.0)
t_kahn = at(C6, "This is", default=10.0)
tb = {"Data": t_dgp, "Graphs": t_dgp + 0.6, "Project": t_dgp + 1.2, "Web": t_web, "Code": t_cm6, "Math": t_cm6 + 0.4}
svg6, _ = kahn_scene(EV, 0, [], t_badges=tb, q_d=t_q6, show_order=False)
figs["CountIn"] = svg6 + "\n" + caption("Kahn's method: start at zero.", t_kahn, y=262)

# ---------- Card 7: take Code ----------
C7 = 7
t7 = at(C7, "Take Code", default=1.0)
t7d = at(C7, "Data drops", default=5.0)
t7w = at(C7, "Web drops", default=7.5)
t7j = at(C7, "joins the", default=8.5)
t7r = at(C7, "remove them", default=6.0)
assert t7 < t7r < t7d
svg7, _ = kahn_scene(EV, 0, [t7], drop_t=[[t7d, t7w]], q_d=0.2, join_t={"Web": t7j}, arrow_d={"Code": t7r})
figs["TakeCode"] = svg7

# ---------- Card 8: take Math ----------
C8 = 8
t8 = at(C8, "Take Math", default=1.0)
t8d = at(C8, "Data drops", default=2.5)
t8g = at(C8, "Graphs drops", default=5.5)
t8z = at(C8, "A course joins", default=8.0)
svg8, _ = kahn_scene(EV, 1, [t8], drop_t=[[t8d, t8g]], q_d=None)
figs["TakeMath"] = svg8 + "\n" + caption("Joins only at zero: never too early.", t8z + 0.5, y=290)

# ---------- Card 10: a cycle ----------
C10 = 10
CEV = kahn_trace(CYCLE_NODES, CYCLE_ARROWS)
assert topo_order(CYCLE_NODES, CYCLE_ARROWS) == ["Code"]
t_ch = at(C10, "Change the", default=0.8)
t10 = at(C10, "Take Code", default=5.0)
t_loop = at(C10, "They wait", default=9.0)
t_short = at(C10, "If the", default=11.5)
svg10, _ = kahn_scene(CEV, 0, [t10], pos=CPOS, nodes=CYCLE_NODES, arrows=CYCLE_ARROWS, q_d=None)
cy_ = [svg10]
for phrase, (a, b) in [("Data needs", ("Web", "Data")), ("Web needs", ("Graphs", "Web")), ("Graphs needs", ("Data", "Graphs"))]:
    tn = at(C10, phrase, default=t_ch + 1.0)
    assert (a, b) in CYCLE_ARROWS
    cy_.append(g("out", tn + 1.3, g("fade", tn, arrow(a, b, CPOS, LIME, 3.5))))
for a, b in CYCLE_ARROWS[1:]:
    cy_.append(g("fade", t_loop, arrow(a, b, CPOS, CORAL, 3)))
left = {w: c for w, c, _ in CEV[1][2]}
for v in CYCLE_NODES[1:]:
    cnt = left.get(v, CEV[0][1][v])
    assert cnt == 1
    cy_.append(g("fade", t_loop + 0.3, box(v, CPOS, "bad") + badge(v, CPOS, cnt, "bad")))
cy_.append(bold(352, OY + 18, "1 of 4: a cycle", 15, CORAL, anchor="end", cls="fade", d=t_short))
figs["Cycle"] = "\n".join(cy_)
# the order row has 4 slots here; keep its label clear of the cycle note
assert len(CYCLE_NODES) == 4

# ---------- Card 11: the cost ----------
C11 = 11
t_ec = at(C11, "Every course", default=0.8)
t_ea = at(C11, "Every arrow", default=3.5)
t_13 = at(C11, "thirteen steps", default=6.0)
t_720 = at(C11, "seven hundred", default=7.0)
t_grow = at(C11, "The work", default=9.0)
n_arrows = sum(len(e[2]) for e in EV[1:])
assert n_arrows == len(ARROWS) == 7 and len(EV) - 1 == 6
co = [txt(8, 22, "each course joins and leaves once", 13, MUT, anchor="start", cls="fade", d=t_ec)]
co += [g("pop", t_ec + 0.25 * i, chip(OX + i * OSTEP, 30, v, "hit")) for i, v in enumerate(ORDER)]
co.append(txt(8, 86, "each arrow lowers one count once", 13, MUT, anchor="start", cls="fade", d=t_ea))
for i in range(7):
    x = 14 + i * 49
    co.append(g("pop", t_ea + 0.2 * i, f'<path d="M{x} 106 H{x + 28}" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'
                f'<path d="M{x + 36} 106 l-9 -5 v10 z" fill="{LIME}"/>'))
co.append(bold(180, 146, "6 + 7 = 13 steps", 18, LW, cls="fade", d=t_13))
co.append(txt(8, 176, "try every order", 13, MUT, anchor="start", cls="fade", d=t_720))
co.append(f'<rect class="grow" style="--d:{t_720 + 0.1:.2f}s" x="8" y="184" width="344" height="22" rx="5" fill="{CORAL}"/>')
co.append(bold(352, 224, "720", 14, CORAL, anchor="end", cls="fade", d=t_720 + 0.8))
co.append(txt(8, 238, "Kahn's method", 13, MUT, anchor="start", cls="fade", d=t_720 + 0.6))
w13 = 344 * 13 / 720
co.append(f'<rect class="grow" style="--d:{t_720 + 0.7:.2f}s" x="8" y="246" width="{w13:.1f}" height="22" rx="3" fill="{LIME}"/>')
co.append(bold(24, 262, "13", 14, LIME, anchor="start", cls="fade", d=t_720 + 1.0))
co.append(caption("Grows with courses plus arrows.", t_grow, y=290))
figs["Cost"] = "\n".join(co)

# ---------- Code cards: built from topo_sort.py itself ----------
SRC = open(os.path.join(HERE, "topo_sort.py")).read().split("\n")
KW = {"def", "for", "in", "if", "while", "return", "not", "and", "else"}


def src_slice(first, last):
    i = SRC.index(first)
    j = SRC.index(last, i)
    return SRC[i:j + 1]


def colour(line):
    parts, out = re.split(r"(\s+)", line), []
    for p_ in parts:
        out.append((p_, K if p_ in KW else W))
    # merge neighbours of the same colour
    merged = []
    for t_, c in out:
        if merged and merged[-1][1] == c:
            merged[-1] = (merged[-1][0] + t_, c)
        else:
            merged.append((t_, c))
    return merged


def code_lines(lines):
    """Indent in 16px levels; a continuation line keeps its extra characters past the open bracket's level."""
    res, level = [], 0
    base = min(len(l_) - len(l_.lstrip()) for l_ in lines if l_.strip())
    prev_open = False
    for l_ in lines:
        n = len(l_) - len(l_.lstrip()) - base
        if prev_open:
            res.append(((("col", n - 4 * level),), colour(l_.strip())))
        else:
            level = n // 4
            res.append((level, colour(l_.strip())))
        prev_open = l_.count("(") > l_.count(")")
    return res


def code_window2(lines, **kw):
    """code_window with continuation lines: indent (('col', n),) means 16*level + 7.85*n of the line before."""
    fixed, last_level = [], 0
    for ind, parts in lines:
        if isinstance(ind, tuple):
            fixed.append(("x", 16 * last_level + 7.85 * ind[0][1], parts))
        else:
            last_level = ind
            fixed.append(("x", 16 * ind, parts))
    return code_window([((None, x / 7.85), parts) for _, x, parts in fixed], **kw)


CC = src_slice("def count_needs(nodes, edges):", "    return after, need")
assert len(CC) == 7
figs["CodeCount"] = code_window2(code_lines(CC), y0=20, lh=22, hl=(5,)) + "\n" + caption("One pass over the arrows.", 1.8, y=280, color=MUT)

CO = src_slice("def topo_order(nodes, edges):", "    return order")
assert len(CO) == 13, len(CO)
figs["CodeOrder"] = code_window2(code_lines(CO), y0=8, lh=18, hl=(9, 10, 11))

CT = src_slice("    rounds = taken = 0", "        ready = nxt")
assert len(CT) == 11, len(CT)
figs["CodeTerms"] = code_window2(code_lines(CT), y0=10, lh=19, hl=(10,)) + "\n" + caption("The courses that reach zero form the next term.", 2.0, y=286, color=MUT)

# ---------- Card 14: every ready course in the same term ----------
C14 = 14
ROUNDS = round_trace(COURSES, ARROWS)
assert ROUNDS == [["Code", "Math"], ["Web", "Data"], ["Graphs"], ["Project"]] and count_rounds(COURSES, ARROWS) == 4
t_each = at(C14, "Each term", default=2.5)
tr = [at(C14, "Code and Math", default=4.5), at(C14, "Web and", default=6.0),
      at(C14, "then Graphs", default=7.2), at(C14, "then Project", default=8.2)]
tr[2] = tr[2] + 0.25   # on "Graphs", not "then"
tr[3] = tr[3] + 0.25
t_chain = at(C14, "That is", default=9.5)
for k in range(1, 4):
    assert tr[k] >= tr[k - 1] + 0.6, ("terms too close", tr)
# simulate the counts
after_, need_ = count_needs(COURSES, ARROWS)
bseq = {v: [(need_[v], None)] for v in COURSES}
taken_t = {}
for r, names in enumerate(ROUNDS):
    for v in names:
        taken_t[v] = tr[r]
        for w in after_[v]:
            need_[w] -= 1
            bseq[w].append((need_[w], tr[r] + 0.6 + 0.12 * len(bseq[w])))
colx = sorted({POS[v][0] for v in COURSES})
te = []
for r, x in enumerate(colx):
    te.append(g("fade", tr[r] - 0.1, f'<rect x="{x - 42}" y="8" width="84" height="176" rx="12" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
                + bold(x, 204, f"term {r + 1}", 14, LIME)))
for a, b in ARROWS:
    te.append(arrow(a, b, POS, cls="gone", d=taken_t[a] + 0.35))
# the longest chain, on "longest chain" (under the boxes)
chain = ["Code", "Data", "Graphs", "Project"]
for a, b in zip(chain, chain[1:]):
    te.append(g("fade", t_chain + 0.8, arrow(a, b, POS, LIME, 3.2)))
for v in COURSES:
    te.append(box(v, POS))
    te.append(g("fade", taken_t[v], box(v, POS, "hit")))
    te.append(staged([badge(v, POS, c) for c, _ in bseq[v]], [t for _, t in bseq[v]]))
te.append(txt(180, 232, "take every ready course at once", 13, MUT, cls="fade", d=t_each))
te.append(caption("4 terms: the longest chain has 4 courses.", t_chain + 1.0, y=262))
figs["Terms"] = "\n".join(te)

# ---------- Card 16: where it shows up ----------
def panel(y, title, chips_, d):
    body = f'<rect x="8" y="{y}" width="344" height="82" rx="10" fill="{P}"/>' + bold(22, y + 24, title, 14, LIME, anchor="start")
    x = 22
    for i, c in enumerate(chips_):
        w = 18 + 8.2 * len(c)
        body += (f'<rect x="{x:g}" y="{y + 38}" width="{w:g}" height="28" rx="6" fill="{LW}"/>'
                 f'<text x="{x + w / 2:g}" y="{y + 57}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{G}">{esc(c)}</text>')
        x += w
        if i < len(chips_) - 1:
            body += (f'<path d="M{x + 5:g} {y + 52} H{x + 21:g}" stroke="{LW}" stroke-width="2.2" stroke-linecap="round"/>'
                     f'<path d="M{x + 27:g} {y + 52} l-8 -4.5 v9 z" fill="{LW}"/>')
            x += 32
    assert x <= 344, (title, x)
    return g("up", d, body)


C16 = 16
figs["Variants"] = "\n".join([
    panel(4, "Build: compile what a program needs", ["main.c", "main.o", "app"], at(C16, "Build tools", default=0.5)),
    panel(96, "Spreadsheet: cells it uses go first", ["A1", "B1 = A1*2", "C1"], at(C16, "Spreadsheets", default=3.0)),
    panel(188, "Database: load tables others refer to", ["users", "orders"], at(C16, "A database", default=5.5)),
])

# ---------- Card 17: spot it ----------
items = ["Prerequisites or dependencies", "A build or task order", "Is there a cycle?", "Arrows that point one way"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 50
    sp.append(f'<g class="up" style="--d:{0.2 + 0.35 * k:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:1.8s"><rect x="8" y="222" width="344" height="58" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="246" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="268" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">What has nothing left to wait for?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'class="' not in re.sub(r'class="[^"]*"', "", body)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
