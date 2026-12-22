"""Generate the lc-course-schedule-ii short's figures (inner SVG only, no braces).

    python3 -I scripts/problems/lc-course-schedule-ii/figures.py src/components/shorts/figures/lc-course-schedule-ii

The traces come from the tested module solution.py. The walk timings come from the narration's
word timings (public/shorts/lc-course-schedule-ii/audio/manifest.json) when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (LOOP_PAIR, N, PAIRS, PAIRS_LOOP, dfs_trace, find_order, find_order_dfs,  # noqa: E402
                      find_order_rounds, kahn_trace, rounds_trace)

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "lc-course-schedule-ii", "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(card, phrase, default, occ=1, end=False):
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
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=15, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def mono(x, y, s, fs=13, fill=LW, anchor="middle", cls="", d=None):
    a = f' class="{cls} code" style="--d:{d:.2f}s"' if cls else ' class="code"'
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}">{esc(s)}</text>'


def caption(text, d, y=288, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def box(x, y, w, h, fill=P, stroke=None, rx=12):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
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


def code_window(lines, y0=6, fs=13, lh=19, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent in 16px levels, [(text, color), ...])."""
    h = 44 + (len(lines) - 1) * lh + 14
    assert y0 + h <= 294, ("code window too tall", y0 + h)
    hl_d = hl_d if hl_d is not None else d0 + 0.1 * len(lines) + 0.3
    out = [box(8, y0, 344, h, P, MID),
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


# ---------- the course graph ----------
R = 17
POS = {4: (40, 92), 1: (125, 42), 5: (125, 142), 3: (222, 92), 0: (314, 92), 2: (314, 166)}
ARROWS = [(b, a) for a, b in PAIRS]             # (first, then): the pair [a, b] means b comes first
LOOP_ARROWS = [(b, a) for a, b in PAIRS_LOOP]
NEW_ARROW = (LOOP_PAIR[1], LOOP_PAIR[0])
ALL = list(range(N))
BEND = 11


def node(c, state="on"):
    x, y = POS[c]
    fill, ink, stroke = {"on": (LW, G, LW), "done": (P, MUT, MID), "hit": (LIME, G, LIME),
                         "bad": (CORAL, INK, CORAL)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 5.5:g}" text-anchor="middle" font-size="16" font-weight="600" fill="{ink}">{c}</text>')


def ring(c, color=LIME, pad=5):
    x, y = POS[c]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{R + pad}" fill="none" stroke="{color}" stroke-width="2.5"/>'


def badge_xy(c):
    x, y = POS[c]
    # course 5 carries its count underneath: the arrow added for the loop comes in from above
    return x + R - 3, y + (R - 1 if c == 5 else 1 - R)


def badge(c, v, state=None):
    bx, by = badge_xy(c)
    state = state or ("zero" if v == 0 else "wait")
    fill, ink, stroke = {"zero": (LIME, G, LIME), "wait": (G, LW, LW), "done": (MID, MUT, MID),
                         "bad": (CORAL, INK, CORAL)}[state]
    return (f'<circle cx="{bx:g}" cy="{by:g}" r="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{bx:g}" y="{by + 4.5:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{v}</text>')


def arrow(a, b, color=LW, width=2.2, cls="", d=None, bend=None, arrows=ARROWS):
    """Arrow from course a to course b. It curves when the reverse arrow is also in `arrows`."""
    if bend is None:
        bend = BEND if (b, a) in arrows else 0
    (x1, y1), (x2, y2) = POS[a], POS[b]
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    cx, cy = (x1 + x2) / 2 - uy * bend * 2, (y1 + y2) / 2 + ux * bend * 2
    if bend:
        l1 = math.hypot(cx - x1, cy - y1)
        sx, sy = x1 + (cx - x1) / l1 * (R + 2), y1 + (cy - y1) / l1 * (R + 2)
        l2 = math.hypot(x2 - cx, y2 - cy)
        vx, vy = (x2 - cx) / l2, (y2 - cy) / l2
    else:
        sx, sy = x1 + ux * (R + 2), y1 + uy * (R + 2)
        vx, vy = ux, uy
    ex, ey = x2 - vx * (R + 3), y2 - vy * (R + 3)
    hx, hy = ex - vx * 9, ey - vy * 9
    px, py = -vy * 5, vx * 5
    head = f'M{ex:.1f} {ey:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z'
    line = f'M{sx:.1f} {sy:.1f} Q{cx:.1f} {cy:.1f} {hx:.1f} {hy:.1f}' if bend else f'M{sx:.1f} {sy:.1f} L{hx:.1f} {hy:.1f}'
    if cls == "draw":
        return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{line}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
                f'<path class="fade" style="--d:{d + 0.45:.2f}s" d="{head}" fill="{color}"/>')
    a_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a_}><path d="{line}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<path d="{head}" fill="{color}"/></g>')


def graph(arrows=ARROWS, color=LW):
    return ("\n".join(arrow(a, b, color, arrows=arrows) for a, b in arrows) + "\n" + "\n".join(node(c) for c in ALL))


# chips
CW, CH = 38, 26
OSTEP = CW + 6
QX, QY = 66, 196          # ready chips: first x, y
OX, OY = 8, 250           # order chips: first x, y


def chip(x, y, name, state="on", w=CW):
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "panel": (P, LW), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{CH}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + 18:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{ink}">{name}</text>')


def slot(x, y, w=CW):
    return f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{CH}" rx="6" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 3"/>'


PW = 54


def pair_chip(i, y, a, b, state="on", x=None):
    x = 8 + i * (PW + 4) if x is None else x
    fill, ink = {"on": (P, LW), "hit": (LIME, G), "bad": (CORAL, INK)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{PW}" height="26" rx="6" fill="{fill}" stroke="{MID}" stroke-width="1.5"/>'
            f'<text x="{x + PW / 2:g}" y="{y + 18:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">[{a},{b}]</text>')


def label_left(y, s, cls="", d=None):
    return (txt(8, y + 18, s, 13, MUT, anchor="start", cls=cls, d=d)
            + f'<line x1="60" y1="{y - 4}" x2="60" y2="{y + CH + 4}" stroke="{MID}" stroke-width="2"/>')


# ---------- the queue walk ----------
EV = kahn_trace(N, PAIRS)
EVL = kahn_trace(N, PAIRS_LOOP)
ORDER = find_order(N, PAIRS)
assert ORDER == [2, 4, 1, 5, 3, 0] == find_order_rounds(N, PAIRS) == [e[1] for e in EV[1:]]
assert find_order(N, PAIRS_LOOP) == []


def scene(events, n_static, times, arrows=ARROWS, drop_t=None, join_t=None, arrow_d=None, t_badges=None,
          q_d=None, rows=True, pre=None, draw_t=None, rows_out=None):
    """The graph with its counts, the ready row and the order row.
    The first n_static takes are already done; take n_static + k starts at times[k].
    pre: {course: (old count, time it becomes the start count)}. draw_t: {arrow: time it is drawn}."""
    start, takes = events[0], events[1:]
    counts = {c: start[1][c] for c in ALL}
    queue = list(start[2])
    done = []
    for e in takes[:n_static]:
        _, v, drops, q_after = e
        done.append(v)
        for w, c, _ in drops:
            counts[w] = c
        queue = list(q_after)
    take_t, arrow_t = {}, {}
    badge_seq = {c: [(counts[c], None)] for c in ALL}
    for c, (old, t) in (pre or {}).items():
        badge_seq[c] = [(old, None), (counts[c], t)]
    q_seq = [(queue, q_d, "take")]
    for k, e in enumerate(takes[n_static:n_static + len(times)]):
        _, v, drops, q_after = e
        T = times[k]
        if k:
            prev = len(takes[n_static + k - 1][2])
            gap = 0.7 + 0.5 * max(prev - 1, 0) + 0.4 if prev else 0.9
            assert T >= times[k - 1] + gap - 0.05, ("walk too fast", k, times)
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
        assert q == q_after, (v, q, q_after)
    out = []
    for a, b in arrows:
        if a in done:
            out.append(f'<g opacity=".15">{arrow(a, b, arrows=arrows)}</g>')
        elif (a, b) in (draw_t or {}):
            out.append(arrow(a, b, LIME, 3, cls="draw", d=draw_t[(a, b)], arrows=arrows))
        elif a in arrow_t:
            out.append(arrow(a, b, cls="gone", d=arrow_t[a], arrows=arrows))
        else:
            out.append(arrow(a, b, arrows=arrows))
    flashes = []
    for c in ALL:
        if c in done:
            out.append(node(c, "done") + badge(c, 0, "done"))
            continue
        out.append(node(c))
        seq = badge_seq[c]
        if t_badges is not None:
            out.append(g("pop", t_badges[c], badge(c, seq[0][0])))
            for a, b in arrows:
                if b == c:
                    flashes.append(g("out", t_badges[c] + 0.9, g("fade", t_badges[c] - 0.1, arrow(a, b, LIME, 3.4, arrows=arrows))))
        else:
            out.append(staged([badge(c, v) for v, _ in seq], [t for _, t in seq]))
        if c in take_t:
            out.append(g("fade", take_t[c], node(c, "done") + badge(c, 0, "done")))
    out[len(arrows):len(arrows)] = flashes
    if rows:
        r = [label_left(QY, "ready")]
        take_times = [t for _, t, kind in q_seq if kind == "take"]
        for k, (q, t, kind) in enumerate(q_seq):
            later = [tt for tt in take_times if tt is not None and (t is None or tt > t)]
            end = later[0] if later else None
            if kind == "join":
                el = chip(QX + (len(q) - 1) * OSTEP, QY, q[-1])
            else:
                el = "".join(chip(QX + i * OSTEP, QY, n) for i, n in enumerate(q)) if q else txt(QX, QY + 18, "empty", 13, MUT, anchor="start")
                if not q and k + 1 < len(q_seq) and q_seq[k + 1][2] == "join":
                    end = q_seq[k + 1][1]
            el = g("fade", t, el) if t is not None else el
            if end is not None:
                el = g("out", end - 0.32, el)
            r.append(el)
        r.append(txt(8, OY - 8, "order", 13, MUT, anchor="start"))
        out.append(g("out", rows_out, "".join(r)) if rows_out is not None else "".join(r))
        out.append("".join(slot(OX + i * OSTEP, OY) for i in range(N)))
        for i, v in enumerate(done):
            out.append(chip(OX + i * OSTEP, OY, v, "hit"))
        for i, v in enumerate(take_t):
            out.append(g("pop", take_t[v] + 0.1, chip(OX + (len(done) + i) * OSTEP, OY, v, "hit")))
    return "\n".join(out)


figs = {}

# ---------- Cover ----------
cv = [graph()]
for i, (a, b) in enumerate(PAIRS):
    cv.append(g("fade", 0.3 + 0.12 * i, pair_chip(i, 196, a, b)))
cv.append(txt(8, 244, "an order that works", 13, MUT, anchor="start", cls="fade", d=1.2))
for i, c in enumerate(ORDER):
    cv.append(g("pop", 1.4 + 0.2 * i, chip(8 + i * (PW + 4), 254, c, "hit", PW)))
figs["Cover"] = "\n".join(cv)

# ---------- Card 2: the question ----------
C = 2
t_pair = at(C, "The pair one and four", 2.5)
t_arrow = at(C, "Draw that as", 5.5)
t_six = at(C, "Six pairs give", 8.0)
t_list = at(C, "Now list all", 10.0)
assert ARROWS[0] == (4, 1) and PAIRS[0] == [1, 4]
q = [g("pop", 0.3 + 0.1 * i, node(c)) for i, c in enumerate(ALL)]
q.append(arrow(4, 1, cls="draw", d=t_arrow + 0.3))
q.append(g("out", t_six - 0.2, g("fade", t_pair + 0.2, ring(1) + ring(4))))
q.append(g("out", t_six - 0.2, g("fade", t_arrow + 0.9, arrow(4, 1, LIME, 3.6))))
for k, (a, b) in enumerate(ARROWS[1:]):
    q.append(arrow(a, b, cls="draw", d=t_six + 0.25 * k))
for i, (a, b) in enumerate(PAIRS):
    t = t_pair if i == 0 else t_six + 0.25 * (i - 1)
    q.append(g("pop", t, pair_chip(i, 196, a, b, "hit" if i == 0 else "on")))
    if i == 0:
        q.append(g("fade", t_six, pair_chip(i, 196, a, b)))
q.append(txt(8, 244, "your list", 13, MUT, anchor="start", cls="fade", d=t_list))
for i in range(N):
    q.append(g("pop", t_list + 0.12 * i, slot(8 + i * (PW + 4), 254, PW) + bold(8 + i * (PW + 4) + PW / 2, 272, "?", 14, LIME)))
figs["TheQuestion"] = "\n".join(q)

# ---------- Card 3: many orders ----------
C = 3
t_a = at(C, "Two four one", 0.6)
t_b = at(C, "So does four", 4.0)
t_c = at(C, "Counting up", 7.5)
t_why = at(C, "course zero needs course three", 9.5)
t_any = at(C, "Any working order", 12.0)
other = find_order_dfs(N, PAIRS)
assert other == [4, 1, 5, 3, 2, 0]
counting = list(range(N))


def order_row(y, order, t, ok, mark_t):
    out = [g("pop", t + 0.22 * i, chip(8 + i * OSTEP, y, c, "hit" if ok else "on")) for i, c in enumerate(order)]
    col = LIME if ok else CORAL
    out.append(g("pop", mark_t, bold(312, y + 19, "✓ works" if ok else "✗ fails", 14, col)))
    return "".join(out)


m = [graph()]
m.append(order_row(198, ORDER, t_a, True, t_a + 1.5))
m.append(order_row(230, other, t_b, True, t_b + 1.5))
m.append(order_row(262, counting, t_c, False, t_why))
m.append(g("fade", t_why, chip(8, 262, 0, "bad")))
m.append(g("fade", t_why, arrow(3, 0, CORAL, 3.6) + ring(3, CORAL) + ring(0, CORAL)))
m.append(g("fade", t_why + 0.2, txt(268, 26, "3 must come before 0", 13, CORAL)))
figs["ManyOrders"] = "\n".join(m)

# ---------- Card 4: the rules ----------
C = 4
t_loop = at(C, "If courses wait", 0.5)
t_ret = at(C, "return an empty list", 4.0, occ=2)
t_none = at(C, "A course in no pair", 6.0)
t_many = at(C, "two thousand courses", 9.5)
t_pairs = at(C, "four million pairs", 11.0)
assert find_order(2, [[0, 1], [1, 0]]) == [] and find_order(2, []) == [0, 1]
assert 2000 * 1999 == 3_998_000
rl = [g("up", t_loop, box(8, 8, 344, 88) + bold(22, 32, "a loop: no order", 14, LW, anchor="start")
        + mono(22, 56, "[0,1] and [1,0]", 13, MUT, anchor="start"))]
# a two course loop drawn small
loop2 = (chip(196, 24, 0, "bad", 34) + chip(196, 62, 1, "bad", 34)
         + f'<path d="M196 37 Q172 56 195 74" fill="none" stroke="{CORAL}" stroke-width="2.4" stroke-linecap="round"/>'
         + f'<path d="M196 76 L185 74 L191 66 Z" fill="{CORAL}"/>'
         + f'<path d="M230 75 Q254 56 231 38" fill="none" stroke="{CORAL}" stroke-width="2.4" stroke-linecap="round"/>'
         + f'<path d="M230 37 L241 38 L235 46 Z" fill="{CORAL}"/>')
rl.append(g("fade", t_loop + 0.8, loop2))
rl.append(g("pop", t_ret, box(266, 30, 72, 44, CORAL) + mono(302, 59, "[ ]", 20, INK)))
rl.append(g("up", t_none, box(8, 104, 344, 80) + bold(22, 130, "no pairs at all", 14, LW, anchor="start")
            + mono(22, 156, "2 courses", 13, MUT, anchor="start") + chip(196, 131, 0, "hit", 34) + chip(236, 131, 1, "hit", 34)
            + txt(233, 176, "every course is listed", 13, LIME)))
rl.append(g("up", t_many, box(8, 194, 168, 66) + txt(92, 218, "up to", 13, MUT) + bold(92, 246, "2,000 courses", 18, LIME)))
rl.append(g("up", t_pairs, box(184, 194, 168, 66) + txt(268, 218, "up to about", 13, MUT) + bold(268, 246, "4,000,000 pairs", 17, LIME)))
rl.append(caption("So the number of reads matters.", t_pairs + 1.0, y=286))
figs["Rules"] = "\n".join(rl)

# ---------- Card 5: which course could go first? ----------
C = 5
t_look = at(C, "Look at the arrows", 0.5)
t_free = at(C, "Some courses have", 5.0)
t_take = at(C, "Now take one", 8.0)
t_what = at(C, "What changes", 10.0)
gf = [graph()]
gf.append(g("out", t_free - 0.3, g("fade", t_look, arrow(3, 0, LIME, 3.6) + arrow(2, 0, LIME, 3.6) + ring(0))))
gf.append(g("out", t_free - 0.3, g("fade", t_look, txt(266, 30, "two arrows point in", 13, LIME))))
gf.append(g("fade", t_free, node(2, "hit") + node(4, "hit")))
gf.append(g("out", t_take - 0.2, g("pop", t_free, ring(2) + ring(4))))
gf.append(g("fade", t_free + 0.2, bold(180, 216, "nothing points into 2 or 4", 15, LIME)))
gf.append(g("fade", t_take, node(4, "done")))
gf.append(g("fade", t_take + 0.3, arrow(4, 1, MID, 2.6) + arrow(4, 5, MID, 2.6)))
for k, c in enumerate([1, 5]):
    x, y = POS[c]
    gf.append(g("pop", t_what + 0.25 * k, ring(c) + f'<circle cx="{x + 24:g}" cy="{y - 14:g}" r="10" fill="{G}" stroke="{LIME}" stroke-width="1.5"/>'
                + bold(x + 24, y - 9, "?", 14, LIME)))
gf.append(caption("Take one. What changes?", t_what + 0.8, y=262))
figs["GoFirst"] = "\n".join(gf)

# ---------- Card 7: the obvious way, two rounds ----------
C = 7
RT = rounds_trace(N, PAIRS)
assert [r[3] for r in RT] == ORDER and RT[0][2] == [0, 1, 3, 5] == RT[1][2]
t_gen = at(C, "read all six pairs", 1.0)
t_r1 = at(C, "Round one blocks", 6.0)
t_two = at(C, "take two", 9.5)
t_r2 = at(C, "Round two reads", 11.0)
t_four = at(C, "takes four", 15.0)
PY = 196
rw = [graph()]
rw.append("".join(pair_chip(i, PY, a, b) for i, (a, b) in enumerate(PAIRS)))
rw.append(label_left(OY, "order") + "".join(slot(66 + i * OSTEP, OY) for i in range(N)))
# a preview while the rule is said: each pair lights in turn
step0 = max(0.2, min(0.4, (t_r1 - t_gen - 0.8) / 6))
for i, (a, b) in enumerate(PAIRS):
    rw.append(g("out", t_gen + step0 * i + 0.4, g("fade", t_gen + step0 * i, pair_chip(i, PY, a, b, "hit"))))


def until(t, body):
    """Fade the body out before t, or keep it when t is None."""
    return body if t is None else g("out", t - 0.3, body)


def read_round(t0, t1, rnd, clear_t):
    """Read the pairs one by one between t0 and t1; a blocked course turns coral until clear_t."""
    taken, blocks, blocked, free = rnd
    out, seen = [], set()
    dt = (t1 - t0) / len(PAIRS)
    for i, ((a, b), x) in enumerate(zip(PAIRS, blocks)):
        t = t0 + dt * i
        out.append(until(clear_t, g("fade", t, pair_chip(i, PY, a, b, "bad" if x else "hit"))))
        if x and a not in seen:
            seen.add(a)
            out.append(until(clear_t, g("fade", t + 0.15, node(a, "bad"))))
    assert sorted(seen) == blocked
    return "".join(out)


r1_end = max(t_r1 + 1.5, t_two - 0.6)
rw.append(read_round(t_r1, r1_end, RT[0], t_r2))
rw.append(g("out", t_r2 - 0.3, g("pop", t_two - 0.3, ring(2) + ring(4))))
rw.append(g("fade", t_two + 0.2, node(2, "done")))
rw.append(g("pop", t_two + 0.2, chip(66, OY, 2, "hit")))
r2_end = max(t_r2 + 1.5, t_four - 0.6)
rw.append(read_round(t_r2 + 0.1, r2_end, RT[1], None))
rw.append(g("pop", t_four - 0.2, ring(4)))
rw.append(g("fade", t_four + 0.3, node(4, "done")))
rw.append(g("pop", t_four + 0.3, chip(66 + OSTEP, OY, 4, "hit")))
assert t_r1 < t_two < t_r2 < t_four
figs["RoundsWalk"] = "\n".join(rw)

# ---------- Card 8: all six rounds ----------
C = 8
t_1 = at(C, "take one", 1.2)
t_5 = at(C, "then five", 2.2)
t_3 = at(C, "then three", 3.2)
t_0 = at(C, "then zero", 4.2)
t_36 = at(C, "thirty six reads", 7.0, occ=2)
t_yet = at(C, "Yet taking", 9.0)
t_lim = at(C, "At the limits", 12.5)
reads = sum(len(r[1]) for r in RT)
assert reads == 36 and [r[3] for r in RT][2:] == [1, 5, 3, 0]
m_dense = 1999 * 2000 // 2
assert m_dense == 1_999_000 and 2000 * m_dense == 3_998_000_000
GX, GW, GY, GH = 30, 44, 30, 24
rc = [txt(GX + i * GW + GW / 2, 20, f"[{a},{b}]", 12, MUT, extra=' class="code"') for i, (a, b) in enumerate(PAIRS)]
rc.append(txt(326, 20, "take", 13, MUT))
row_t = [0.2, 0.5, t_1, t_5, t_3, t_0]
for r, (taken, blocks, blocked, free) in enumerate(RT):
    y = GY + r * GH
    body = bold(14, y + 17, str(r + 1), 13, MUT)
    for i, x in enumerate(blocks):
        body += f'<rect x="{GX + i * GW + 2}" y="{y + 1}" width="{GW - 4}" height="{GH - 3}" rx="4" fill="{CORAL if x else MID}"/>'
    body += (f'<rect x="310" y="{y + 1}" width="34" height="{GH - 3}" rx="4" fill="{LIME}"/>' + bold(327, y + 17, str(free), 14, G))
    rc.append(g("up", row_t[r], body))
# the cells that differ from the round before: the only news each round
news = []
for r in range(1, len(RT)):
    for i, (x, was) in enumerate(zip(RT[r][1], RT[r - 1][1])):
        if x != was:
            news.append(f'<rect x="{GX + i * GW + 2}" y="{GY + r * GH + 1}" width="{GW - 4}" height="{GH - 3}" rx="4" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
rc.append(g("fade", t_yet, "".join(news)))
rc.append(g("pop", t_36, bold(180, 196, "6 rounds × 6 pairs = 36 reads", 16, LW)))
rc.append(g("fade", t_yet, txt(180, 216, "outlined: the only cells that changed", 13, LIME)))
rc.append(g("up", t_lim, box(8, 226, 344, 64, P, CORAL) + txt(180, 249, "2,000 rounds × 2,000,000 pairs, no loop", 14, MUT)
            + bold(180, 276, "about 4,000,000,000 reads", 18, CORAL)))
figs["RoundsCost"] = "\n".join(rc)

# ---------- Card 9: count what each course waits for ----------
C = 9
t_each = at(C, "Give each course", 2.0)
t_low = at(C, "A take lowers", 7.0)
t_pat = at(C, "This is", 10.5)
t_ans = at(C, "Here the order", 15.0)
tb = {c: t_each + 0.45 * k for k, c in enumerate([0, 1, 3, 5, 2, 4])}
assert EV[0][1] == [2, 1, 0, 2, 0, 1]
cn = [scene(EV, 0, [], t_badges=tb, q_d=t_each + 3.4, rows=False)]
cn.append(g("out", t_pat - 0.3, g("fade", t_low, arrow(4, 1, LIME, 3.6) + arrow(4, 5, LIME, 3.6) + ring(4))))
cn.append(g("out", t_pat - 0.3, g("fade", t_low + 0.4, ring(1) + ring(5) + bold(180, 210, "taking 4 touches only 1 and 5", 15, LIME))))
cn.append(g("up", t_pat, box(8, 194, 344, 46) + bold(180, 214, "topological sort", 16, LIME)
            + txt(180, 232, "Coding Patterns, part 16", 13, MUT)))
cn.append(txt(8, OY + 4, "the answer", 13, MUT, anchor="start", cls="fade", d=t_ans))
for i in range(N):
    cn.append(g("pop", t_ans + 0.12 * i, slot(8 + i * OSTEP, OY + 14) + bold(8 + i * OSTEP + CW / 2, OY + 32, "?", 14, LIME)))
figs["CountNeeds"] = "\n".join(cn)

# ---------- Card 10: the walk, first two takes ----------
C = 10
t_z = at(C, "Two and four", 0.4)
t_t2 = at(C, "Take two", 3.0)
t_d0 = at(C, "zero drops", 4.0)
t_t4 = at(C, "Take four", 6.0)
t_d15 = at(C, "One and five drop", 7.0)
t_both = at(C, "both become ready", 9.0)
t_sofar = at(C, "The order so far", 11.0)
sw = scene(EV, 0, [t_t2, t_t4], drop_t=[[t_d0], [t_d15, t_d15 + 0.35]], join_t={1: t_both, 5: t_both + 0.3})
sw += "\n" + g("out", t_t2 - 0.3, g("pop", t_z, ring(2) + ring(4)))
sw += "\n" + g("pop", t_sofar, f'<rect x="4" y="{OY - 4}" width="{2 * OSTEP + 2}" height="{CH + 8}" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
               + bold(2 * OSTEP + 18, OY + 18, "so far", 13, LIME, anchor="start"))
figs["WalkStart"] = sw

# ---------- Card 11: the walk, to the end ----------
C = 11
t1 = at(C, "Take one", 0.5)
t1d = at(C, "three drops", 1.6)
t5 = at(C, "Take five", 3.5)
t5j = at(C, "three joins", 4.5)
t3 = at(C, "Take three", 6.5)
t3j = at(C, "zero joins", 7.5)
t0 = at(C, "Take zero", 9.0)
t_all = at(C, "All six", 10.0)
t_fwd = at(C, "every arrow points", 12.0)
we = scene(EV, 2, [t1, t5, t3, t0], drop_t=[[t1d], [t5j], [t3j], []], join_t={3: t5j + 0.2, 0: t3j + 0.2},
           rows_out=t_fwd - 0.4)
pos_in = {c: i for i, c in enumerate(ORDER)}
arcs = []
for k, (a, b) in enumerate(sorted(ARROWS, key=lambda e: pos_in[e[0]])):
    i, j = pos_in[a], pos_in[b]
    assert i < j
    x1, x2 = OX + i * OSTEP + CW / 2, OX + j * OSTEP + CW / 2
    y0 = OY - 2
    h = 14 + 11 * (j - i)
    xm, cy = (x1 + x2) / 2, y0 - h
    tx, ty = x2 - xm, y0 - cy
    L = math.hypot(tx, ty)
    ux, uy = tx / L, ty / L
    hx, hy = x2 - ux * 7, y0 - uy * 7
    px, py = -uy * 4, ux * 4
    assert y0 - h / 2 >= 205
    arcs.append(f'<g class="fade" style="--d:{t_fwd + 0.15 * k:.2f}s"><path d="M{x1:g} {y0} Q{xm:g} {cy} {hx:.1f} {hy:.1f}" fill="none" stroke="{LIME}" stroke-width="1.8" stroke-linecap="round"/>'
                f'<path d="M{x2:g} {y0} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z" fill="{LIME}"/></g>')
assert t_fwd > t0 + 0.8
we += "\n" + "\n".join(arcs)
we += "\n" + g("pop", t_all, bold(312, OY + 18, "6 of 6 ✓", 15, LIME))
figs["WalkEnd"] = we

# ---------- Card 12: the walk with the loop ----------
C = 12
t_add = at(C, "Add the pair", 0.4)
t_also = at(C, "also waits", 2.6)
l2 = at(C, "Take two", 5.0)
l4 = at(C, "Take four", 6.5)
l1 = at(C, "Take one", 8.5)
t_dry = at(C, "nothing is ready", 10.0)
t_each = at(C, "Three and five", 12.0)
t_only = at(C, "only three courses", 14.0)
t_empty = at(C, "return an empty list", 16.0)
t_not = at(C, "not those three", 18.0)
assert [e[1] for e in EVL[1:]] == [2, 4, 1] and EVL[0][1][5] == 2 and EV[0][1][5] == 1
wl = scene(EVL, 0, [l2, l4, l1], arrows=LOOP_ARROWS, pre={5: (1, t_also)}, draw_t={NEW_ARROW: t_add + 0.4})
wl += "\n" + g("fade", t_dry, txt(QX, QY + 18, "empty", 13, CORAL, anchor="start").replace('fill="#c4d8cc"', f'fill="{CORAL}"'))
wl += "\n" + g("fade", t_each, "".join(arrow(a, b, CORAL, 3, arrows=LOOP_ARROWS) for a, b in [(3, 5), (5, 3)])
               + node(3, "bad") + node(5, "bad") + badge(3, 1, "bad") + badge(5, 1, "bad"))
wl += "\n" + g("fade", t_only, "".join(chip(OX + i * OSTEP, OY, c, "bad") for i, c in enumerate([2, 4, 1])))
wl += "\n" + g("pop", t_empty, box(272, 244, 80, 40, CORAL) + mono(312, 271, "[ ]", 20, INK))
wl += "\n" + g("fade", t_not, f'<path d="M{OX} {OY + CH / 2} H{OX + 2 * OSTEP + CW}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
figs["WalkLoop"] = wl

# ---------- Card 13: watch out, the arrow direction ----------
C = 13
t_means = at(C, "means four comes first", 1.0)
t_goes = at(C, "the arrow goes", 3.0)
t_other = at(C, "Build it the other", 5.5)
t_back = at(C, "comes out backwards", 7.5)
t_yes = at(C, "A yes or no", 9.5)
t_not = at(C, "An order does not", 12.0)
flipped = [[b, a] for a, b in PAIRS]
bad_order = find_order(N, flipped)
assert bad_order == [0, 3, 2, 1, 5, 4]


def direction(x, title, a, b, code, ok, d):
    col = LIME if ok else CORAL
    body = (box(x, 40, 168, 96, P, col) + bold(x + 84, 62, title, 13, col) + chip(x + 22, 72, a, "hit" if ok else "bad", 34)
            + f'<path d="M{x + 62} 85 H{x + 98}" stroke="{col}" stroke-width="2.6" stroke-linecap="round"/>'
            + f'<path d="M{x + 108} 85 l-11 -6 v12 z" fill="{col}"/>' + chip(x + 112, 72, b, "hit" if ok else "bad", 34)
            + mono(x + 84, 122, code, 13, LW))
    return g("up", d, body)


wo = [g("pop", 0.3, pair_chip(0, 6, 1, 4, "on", x=153))]
wo.append(direction(8, "✓ four first", 4, 1, "after[b] gets a", True, t_goes))
wo.append(direction(184, "✗ flipped", 1, 4, "after[a] gets b", False, t_other))
wo.append(txt(8, 160, "right order", 13, LIME, anchor="start", cls="fade", d=t_goes + 0.5))
wo += [g("pop", t_goes + 0.5 + 0.08 * i, chip(8 + i * OSTEP, 168, c, "hit")) for i, c in enumerate(ORDER)]
wo.append(txt(8, 214, "flipped order: backwards", 13, CORAL, anchor="start", cls="fade", d=t_back))
wo += [g("pop", t_back + 0.08 * i, chip(8 + i * OSTEP, 222, c, "bad")) for i, c in enumerate(bad_order)]
wo.append(g("up", t_yes, box(8, 258, 344, 34) + txt(22, 280, "can finish? true both ways", 13, MUT, anchor="start")))
wo.append(g("pop", t_not, bold(338, 280, "hidden!", 14, CORAL, anchor="end")))
figs["WatchOut"] = "\n".join(wo)

# ---------- Code cards: built from solution.py itself ----------
SRC = open(os.path.join(HERE, "solution.py")).read().split("\n")
KW = {"def", "for", "in", "if", "while", "return", "not", "and", "else"}


def src_slice(after, first, last):
    s = SRC.index(after)
    i = SRC.index(first, s)
    j = SRC.index(last, i)
    return SRC[i:j + 1]


def colour(line):
    out = []
    for p_ in re.split(r"(\s+)", line):
        c = LIME if p_ in KW else LW
        if out and (p_.isspace() or out[-1][1] == c):     # a span of spaces alone is dropped from the page
            out[-1] = (out[-1][0] + p_, out[-1][1])
        else:
            out.append((p_, c))
    return out


def code_lines(lines):
    """Indent in 16px levels; a continuation line keeps its extra characters past the open bracket's level."""
    res, level, prev_open = [], 0, False
    base = min(len(l_) - len(l_.lstrip()) for l_ in lines if l_.strip())
    for l_ in lines:
        n = len(l_) - len(l_.lstrip()) - base
        if prev_open:
            res.append((level + (n - 4 * level) * 7.85 / 16, colour(l_.strip())))
        else:
            level = n // 4
            res.append((level, colour(l_.strip())))
        prev_open = l_.count("(") > l_.count(")")
    return res


HEAD = "def find_order(n, pairs):"
CB = src_slice(HEAD, HEAD, "                  if need[c] == 0)")
assert len(CB) == 8, len(CB)
figs["CodeBuild"] = code_window(code_lines(CB), y0=14, lh=24, hl=(4, 5)) + "\n" + caption("One pass over the pairs.", 1.8, y=284, color=MUT)

CT = src_slice(HEAD, "    order = []", "    return order if len(order) == n else []")
assert len(CT) == 9, len(CT)
figs["CodeTake"] = code_window(code_lines(CT), y0=14, lh=24, hl=(3, 8)) + "\n" + caption("Short of a full order? Return empty.", 2.2, y=284, color=MUT)

VT = src_slice("def find_order_dfs(n, pairs):", "    def visit(c):", "        return True")
assert len(VT) == 12, len(VT)
figs["CodeTrail"] = (code_window(code_lines(VT), y0=6, lh=19, hl=(1, 2, 10)) + "\n"
                     + caption("A long chain? Raise the recursion limit.", 2.4, y=292, color=MUT))

# ---------- Cards 16 and 17: follow the needs ----------
DT = dfs_trace(N, PAIRS)
assert [e[1] for e in DT if e[0] == "write"] == find_order_dfs(N, PAIRS) == [4, 1, 5, 3, 2, 0]
C = 16
t_start = at(C, "Start at course zero", 1.0)
w = {("enter", 0): t_start + 0.6,
     ("enter", 3): at(C, "from three", 3.0),
     ("enter", 1): at(C, "to one", 3.8),
     ("enter", 4): at(C, "to four", 4.6),
     ("write", 4): at(C, "write it down", 6.0),
     ("write", 1): at(C, "Then one", 7.5),
     ("enter", 5): at(C, "follow five", 8.8),
     ("write", 5): at(C, "write five", 10.0),
     ("write", 3): at(C, "then three", 11.0),
     ("enter", 2): at(C, "Last come", 12.0),
     ("write", 2): at(C, "come two", 12.6, end=True) + 0.3,
     ("write", 0): at(C, "and zero", 13.6, end=True) + 0.3}
times = [w[(e[0], e[1])] for e in DT]
assert all(b > a + 0.2 for a, b in zip(times, times[1:])), times
t_after = at(C, "Each course is written", 15.0)
dt = [graph()]
dt.append(label_left(QY, "trail") + label_left(OY, "written").replace('x="8"', 'x="6"') + "".join(slot(QX + i * OSTEP, OY) for i in range(N)))
stack, wrote, chips = [], 0, []
for e, t in zip(DT, times):
    if e[0] == "enter":
        _, c, parent = e
        if parent is not None:
            dt.append(g("fade", t - 0.15, arrow(c, parent, LIME, 3.4)))
        dt.append(g("fade", t, node(c, "hit")))
        stack.append((c, t, len(stack)))
    else:
        c, t_in, depth = stack.pop()
        assert c == e[1]
        chips.append(g("out", t - 0.1, g("pop", t_in, chip(QX + depth * OSTEP, QY, c, "on"))))
        dt.append(g("fade", t + 0.1, node(c, "done")))
        chips.append(g("pop", t + 0.15, chip(QX + wrote * OSTEP, OY, c, "hit")))
        wrote += 1
assert not stack and wrote == N
dt += chips
dt.append(g("fade", t_after, bold(180, QY + 18, "each one after its needs ✓", 15, LIME)))
figs["DeepTrail"] = "\n".join(dt)

DL = dfs_trace(N, PAIRS_LOOP)
assert DL[-1] == ("loop", 3, 5) and find_order_dfs(N, PAIRS_LOOP) == []
C = 17
t_new = at(C, "as new", 1.0)
t_trail = at(C, "on the trail", 1.8)
t_done = at(C, "or done", 3.0)
w = {("enter", 0): at(C, "goes zero", 5.0, end=True) - 0.3,
     ("enter", 3): at(C, "three then one", 6.0),
     ("enter", 1): at(C, "then one", 6.8, end=True) - 0.2,
     ("enter", 4): at(C, "and four", 7.4, end=True) - 0.2,
     ("write", 4): at(C, "which finish", 8.4),
     ("write", 1): at(C, "which finish", 9.0, end=True),
     ("enter", 5): at(C, "to five", 10.0)}
t_needs = at(C, "Five needs three", 11.0)
t_still = at(C, "three is still", 13.0)
t_loop = at(C, "That is a loop", 15.0)
t_empty = at(C, "empty list", 16.5)
times = [w[(e[0], e[1])] for e in DL[:-1]]
assert all(b > a for a, b in zip(times, times[1:])), times
dl = [graph(LOOP_ARROWS)]
for e, t in zip(DL[:-1], times):
    if e[0] == "enter":
        if e[2] is not None:
            dl.append(g("fade", t - 0.15, arrow(e[1], e[2], LIME, 3.4, arrows=LOOP_ARROWS)))
        dl.append(g("fade", t, node(e[1], "hit")))
    else:
        dl.append(g("fade", t, node(e[1], "done")))
dl.append(g("fade", t_needs, arrow(3, 5, CORAL, 3.6, arrows=LOOP_ARROWS)))
dl.append(g("fade", t_still, node(3, "bad")))
dl.append(g("fade", t_still, g("shake", t_still + 0.2, ring(3, CORAL))))
for k, (name, st, t) in enumerate([("new", "on", t_new), ("on the trail", "hit", t_trail), ("done", "done", t_done)]):
    x = [20, 110, 254][k]
    fill, stroke = {"on": (LW, LW), "hit": (LIME, LIME), "done": (P, MID)}[st]
    dl.append(g("pop", t, f'<circle cx="{x}" cy="208" r="10" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
                + txt(x + 16, 213, name, 14, LW, anchor="start")))
dl.append(g("up", t_loop, box(8, 230, 344, 54, P, CORAL) + bold(22, 262, "back on the trail: a loop", 15, CORAL, anchor="start")))
dl.append(g("pop", t_empty, box(286, 237, 56, 40, CORAL) + mono(314, 264, "[ ]", 18, INK)))
figs["DeepLoop"] = "\n".join(dl)

# ---------- Card 19: the cost ----------
C = 19
t_build = at(C, "reads each pair once", 0.6)
t_low = at(C, "lowers one count", 3.0)
t_take = at(C, "Each course is taken", 5.0)
t_four = at(C, "four million steps", 8.0)
t_bil = at(C, "four billion", 9.5)
t_trail = at(C, "Following the trail", 11.0)
work = 2000 + 2 * m_dense
assert work == 4_000_000
co = [txt(180, 20, "2,000 courses, 1,999,000 pairs", 13, MUT)]
co.append(txt(8, 46, "read each pair to build", 13, MUT, anchor="start", cls="fade", d=t_build))
co.append(g("grow", t_build + 0.2, f'<rect x="8" y="54" width="{344 * m_dense / work:.1f}" height="20" rx="4" fill="{LIME}"/>'))
co.append(txt(8, 94, "lower one count for each pair", 13, MUT, anchor="start", cls="fade", d=t_low))
co.append(g("grow", t_low + 0.2, f'<rect x="{8 + 344 * m_dense / work:.1f}" y="102" width="{344 * m_dense / work:.1f}" height="20" rx="4" fill="{LW}"/>'))
co.append(txt(8, 142, "plus 2,000 takes", 13, MUT, anchor="start", cls="fade", d=t_take))
co.append(bold(352, 142, "4,000,000 steps", 16, LIME, anchor="end", cls="pop", d=t_four))
co.append(f'<line x1="8" y1="156" x2="352" y2="156" stroke="{MID}" stroke-width="2"/>')
co.append(txt(8, 178, "reading every pair each round", 13, MUT, anchor="start", cls="fade", d=t_bil - 0.4))
co.append(f'<rect class="grow" style="--d:{t_bil:.2f}s" x="8" y="186" width="344" height="20" rx="4" fill="{CORAL}"/>')
co.append(bold(352, 224, "3,998,000,000", 14, CORAL, anchor="end", cls="fade", d=t_bil + 0.6))
co.append(txt(8, 242, "counting and taking, same scale", 13, MUT, anchor="start", cls="fade", d=t_bil + 0.6))
co.append(f'<rect class="grow" style="--d:{t_bil + 0.8:.2f}s" x="8" y="250" width="{max(1.5, 344 * work / 3_998_000_000):.1f}" height="20" rx=".5" fill="{LIME}"/>')
co.append(bold(18, 265, "a thousand times shorter", 14, LIME, anchor="start", cls="fade", d=t_bil + 1.1))
co.append(txt(180, 290, "following the trail: about 4,000,000 too", 13, LW, cls="fade", d=t_trail))
figs["Cost"] = "\n".join(co)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
