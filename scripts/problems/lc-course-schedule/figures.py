"""Generate the lc-course-schedule short's figures (inner SVG only, no braces).

    python3 -I scripts/problems/lc-course-schedule/figures.py src/components/shorts/figures/lc-course-schedule

The traces come from the tested module solution.py. The walk timings come from the narration's
word timings (public/shorts/lc-course-schedule/audio/manifest.json) when it exists.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (N, PAIRS, PAIRS_LOOP, kahn_trace, leftover, walk_totals, walk_trace,  # noqa: E402
                      can_finish, can_finish_walks)

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "lc-course-schedule", "audio", "manifest.json")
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
R = 17                                  # course circle radius
POS = {2: (34, 64), 0: (104, 34), 4: (104, 94), 1: (174, 64), 5: (244, 64), 3: (314, 64), 6: (34, 128)}
ARROWS = [(b, a) for a, b in PAIRS]             # (first, then): the pair [a, b] means b comes first
LOOP_ARROWS = [(b, a) for a, b in PAIRS_LOOP]
ALL = list(range(N))


def node(c, state="on", pos=POS):
    x, y = pos[c]
    fill, ink, stroke = {"on": (LW, G, LW), "done": (P, MUT, MID), "hit": (LIME, G, LIME),
                         "bad": (CORAL, INK, CORAL), "ghost": (P, LW, MID), "ring": (G, LW, LIME)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{R}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 5.5:g}" text-anchor="middle" font-size="16" font-weight="600" fill="{ink}">{c}</text>')


def ring(c, pos=POS, color=LIME, pad=5):
    x, y = pos[c]
    return f'<circle cx="{x:g}" cy="{y:g}" r="{R + pad}" fill="none" stroke="{color}" stroke-width="2.5"/>'


def badge_xy(c, pos=POS):
    x, y = pos[c]
    return x + R - 3, y - R + 1


def badge(c, v, state=None, pos=POS):
    bx, by = badge_xy(c, pos)
    state = state or ("zero" if v == 0 else "wait")
    fill, ink, stroke = {"zero": (LIME, G, LIME), "wait": (G, LW, LW), "done": (MID, MUT, MID),
                         "bad": (CORAL, INK, CORAL)}[state]
    return (f'<circle cx="{bx:g}" cy="{by:g}" r="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{bx:g}" y="{by + 4.5:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{v}</text>')


BEND = 10


def arrow(a, b, pos=POS, color=LW, width=2.2, cls="", d=None, bend=0.0, extra=""):
    """Arrow from course a to course b. A `bend` curves it sideways (for two arrows between the same pair)."""
    (x1, y1), (x2, y2) = pos[a], pos[b]
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    cx, cy = (x1 + x2) / 2 - uy * bend * 2, (y1 + y2) / 2 + ux * bend * 2     # control point (the arc peaks at `bend`)
    if bend:
        sx_, sy_ = cx - x1, cy - y1
        l1 = math.hypot(sx_, sy_)
        sx, sy = x1 + sx_ / l1 * (R + 2), y1 + sy_ / l1 * (R + 2)
        ex_, ey_ = x2 - cx, y2 - cy
        l2 = math.hypot(ex_, ey_)
        vx, vy = ex_ / l2, ey_ / l2
    else:
        sx, sy = x1 + ux * (R + 2), y1 + uy * (R + 2)
        vx, vy = ux, uy
    ex, ey = x2 - vx * (R + 3), y2 - vy * (R + 3)
    hx, hy = ex - vx * 9, ey - vy * 9
    px, py = -vy * 5, vx * 5
    head = f'M{ex:.1f} {ey:.1f} L{hx + px:.1f} {hy + py:.1f} L{hx - px:.1f} {hy - py:.1f} Z'
    line = f'M{sx:.1f} {sy:.1f} Q{cx:.1f} {cy:.1f} {hx:.1f} {hy:.1f}' if bend else f'M{sx:.1f} {sy:.1f} L{hx:.1f} {hy:.1f}'
    if "draw" in cls:   # the line draws, then the head pops
        return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{line}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
                f'<path class="fade" style="--d:{d + 0.45:.2f}s" d="{head}" fill="{color}"/>')
    a_ = f' class="{cls}" style="--d:{d:.2f}s{extra}"' if cls else ""
    return (f'<g{a_}><path d="{line}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<path d="{head}" fill="{color}"/></g>')


def bends(arrows):
    """A bend for each arrow: 0, or BEND when the reverse arrow is also there (the two arcs then sit side by side)."""
    s = set(arrows)
    return {e: (BEND if (e[1], e[0]) in s else 0) for e in arrows}


def graph(arrows=ARROWS, nodes=ALL, pos=POS, color=LW, state="on"):
    bd = bends(arrows)
    return ("\n".join(arrow(a, b, pos, color, bend=bd[(a, b)]) for a, b in arrows) + "\n"
            + "\n".join(node(c, state, pos) for c in nodes))


def self_loop(c, color=CORAL, pos=POS, cls="", d=None):
    x, y = pos[c]
    a_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a_}><path d="M{x - 9:g} {y - R + 1:g} C{x - 34:g} {y - R - 34:g} {x + 34:g} {y - R - 34:g} {x + 8:g} {y - R - 2:g}" '
            f'fill="none" stroke="{color}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<path d="M{x + 8:g} {y - R + 2:g} L{x + 15:g} {y - R - 10:g} L{x + 1:g} {y - R - 9:g} Z" fill="{color}"/></g>')


# chips for the ready row and the taken row
CW, CH = 38, 26
OSTEP = CW + 6


def chip(x, y, name, state="on"):
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "panel": (P, LW), "bad": (CORAL, INK), "off": (MID, MUT)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{CW}" height="{CH}" rx="6" fill="{fill}"/>'
            f'<text x="{x + CW / 2:g}" y="{y + 18:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{ink}">{name}</text>')


QX, QY = 66, 168          # ready chips: first x, y
OX, OY = 8, 222           # taken chips: first x, y


def ready_state(names):
    if not names:
        return txt(QX, QY + 18, "empty", 13, MUT, anchor="start")
    return "".join(chip(QX + i * OSTEP, QY, n, "on") for i, n in enumerate(names))


def frame_labels(order=True):
    s = (txt(8, QY + 18, "ready", 13, MUT, anchor="start") +
         f'<line x1="60" y1="{QY - 4}" x2="60" y2="{QY + CH + 4}" stroke="{MID}" stroke-width="2"/>')
    if order:
        s += txt(8, OY - 8, "taken", 13, MUT, anchor="start")
    return s


def kahn_scene(events, times, pos=POS, arrows=ARROWS, show_order=True, t_badges=None, q_d=None,
               drop_t=None, join_t=None, arrow_d=None):
    """Draw the graph with its counts, the ready row and the taken row.
    events: kahn_trace output. Take k (0-based) starts at times[k]; only len(times) takes are shown.
    Returns the SVG."""
    start, takes = events[0], events[1:]
    counts = {c: start[1][c] for c in ALL}
    shown = takes[:len(times)]
    take_t, arrow_t = {}, {}
    badge_seq = {c: [(counts[c], None)] for c in ALL}
    q_seq = [(list(start[2]), q_d, "take")]
    for k, e in enumerate(shown):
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
        assert q == q_after, (v, q, q_after)
    out, flashes = [], []
    bd = bends(arrows)
    for a, b in arrows:
        if a in arrow_t:
            out.append(arrow(a, b, pos, cls="gone", d=arrow_t[a], bend=bd[(a, b)]))
        else:
            out.append(arrow(a, b, pos, bend=bd[(a, b)]))
    for c in ALL:
        out.append(node(c, "on", pos))
        seq = badge_seq[c]
        if t_badges is not None:      # badges pop in (the idea card), and the arrows counted flash lime
            out.append(g("pop", t_badges[c], badge(c, seq[0][0], pos=pos)))
            for a, b in arrows:
                if b == c:
                    flashes.append(g("out", t_badges[c] + 1.1, g("fade", t_badges[c] - 0.1, arrow(a, b, pos, LIME, 3, bend=bd[(a, b)]))))
        else:
            out.append(staged([badge(c, v, pos=pos) for v, _ in seq], [t for _, t in seq]))
        if c in take_t:
            out.append(g("fade", take_t[c], node(c, "done", pos) + badge(c, 0, "done", pos)))
    out[len(arrows):len(arrows)] = flashes
    out.append(frame_labels(show_order))
    take_times = [t for _, t, kind in q_seq if kind == "take"]
    for k, (q, t, kind) in enumerate(q_seq):
        later = [tt for tt in take_times if tt is not None and (t is None or tt > t)]
        end = later[0] if later else None
        if kind == "join":
            el = chip(QX + (len(q) - 1) * OSTEP, QY, q[-1], "on")
        else:
            el = ready_state(q)
            if not q and k + 1 < len(q_seq) and q_seq[k + 1][2] == "join":
                end = q_seq[k + 1][1]
        el = g("fade", t, el) if t is not None else el
        if end is not None:
            el = g("out", end - 0.32, el)
        out.append(el)
    if show_order:
        for i in range(N):
            out.append(f'<rect x="{OX + i * OSTEP}" y="{OY}" width="{CW}" height="{CH}" rx="6" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 3"/>')
        for i, v in enumerate(take_t):
            out.append(g("pop", take_t[v] + 0.1, chip(OX + i * OSTEP, OY, v, "hit")))
    return "\n".join(out)


def walk_gaps(ts, evs, label):
    """Each take must wait until the previous take's count drops have been shown."""
    for k in range(1, len(ts)):
        drops = len(evs[k][2])
        need = 0.7 + 0.5 * max(drops - 1, 0) + 0.4 if drops else 0.9
        assert ts[k] >= ts[k - 1] + need, (label, "walk too fast", k, ts)


figs = {}
EV = kahn_trace(N, PAIRS)
EVL = kahn_trace(N, PAIRS_LOOP)
ORDER = [e[1] for e in EV[1:]]
assert ORDER == [2, 6, 0, 4, 1, 5, 3]
START = EV[0][1]
assert START == [1, 2, 0, 1, 1, 1, 0]
assert can_finish(N, PAIRS) and can_finish_walks(N, PAIRS)
assert not can_finish(N, PAIRS_LOOP) and not can_finish_walks(N, PAIRS_LOOP)


def pair_chip(x, y, a, b, state="on"):
    fill, ink = {"on": (P, LW), "hit": (LIME, G), "bad": (CORAL, INK)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="58" height="26" rx="6" fill="{fill}" stroke="{MID}" stroke-width="1.5"/>'
            f'<text x="{x + 29:g}" y="{y + 18:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">[{a},{b}]</text>')


# ---------- Cover: the graph, its pairs and the answer ----------
cv = [graph()]
cv.append(g("fade", 1.6, arrow(5, 1, POS, CORAL, 2.2, bend=BEND) + arrow(1, 5, POS, CORAL, 2.2, bend=BEND)))
for i, (a, b) in enumerate(PAIRS):
    x, y = 8 + (i % 3) * 64, 176 + (i // 3) * 32
    cv.append(g("fade", 0.4 + 0.12 * i, pair_chip(x, y, a, b)))
cv.append(txt(8, 166, "n = 7, and the pairs", 13, MUT, anchor="start"))
cv.append(g("pop", 1.0, f'<rect x="212" y="176" width="140" height="58" rx="12" fill="{LIME}"/>'
            + bold(282, 202, "true", 22, G) + txt(282, 222, "all seven", 13, G)))
cv.append(g("pop", 1.8, f'<rect x="8" y="246" width="344" height="40" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + bold(180, 271, "add [1,5] and it is false", 16, CORAL)))
figs["Cover"] = "\n".join(cv)

# ---------- Card 2: the question ----------
C2 = 2
t_pair = at(C2, "The pair zero and two", default=3.0)
t_six = at(C2, "six pairs", default=7.0)
t_can = at(C2, "Can you take", default=10.0)
q = [g("pop", 0.3 + 0.12 * i, node(c)) for i, c in enumerate(ALL)]
first_arrow = ARROWS[0]
assert first_arrow == (2, 0)
q.append(arrow(2, 0, POS, LW, cls="draw", d=t_pair + 0.3))
q.append(g("out", t_pair + 2.2, g("fade", t_pair + 0.2, arrow(2, 0, POS, LIME, 3.6))))
q.append(g("out", t_pair + 2.2, g("fade", t_pair + 0.2, ring(0) + ring(2))))
for k, (a, b) in enumerate(ARROWS[1:], start=1):
    q.append(arrow(a, b, POS, LW, cls="draw", d=t_six + 0.25 * (k - 1)))
q.append(txt(8, 166, "the pairs", 13, MUT, anchor="start", cls="fade", d=t_pair))
for i, (a, b) in enumerate(PAIRS):
    x, y = 8 + (i % 3) * 64, 176 + (i // 3) * 32
    t = t_pair if i == 0 else t_six + 0.25 * (i - 1)
    q.append(g("pop", t, pair_chip(x, y, a, b, "hit" if i == 0 else "on")))
    if i == 0:
        q.append(g("fade", t_pair + 2.4, pair_chip(x, y, a, b, "on")))
q.append(bold(282, 202, "true or false?", 18, LIME, cls="pop", d=t_can))
q.append(txt(282, 224, "all seven", 13, MUT, cls="fade", d=t_can + 0.2))
q.append(caption("[0,2]: course 0 needs 2 first.", t_pair + 0.6, y=284, color=MUT))
figs["TheQuestion"] = "\n".join(q)

# ---------- Card 3: one extra pair ----------
C3 = 3
t_add = at(C3, "add the pair one and five", default=0.6)
t_new = at(C3, "Course one needs course five", default=3.0)
t_old = at(C3, "already needs course one", default=5.0)
t_wait = at(C3, "Each waits", default=7.2)
t_false = at(C3, "The answer is false", default=10.0)
lp = [("\n".join(arrow(a, b, POS, LW, bend=(BEND if (a, b) == (1, 5) else 0)) for a, b in ARROWS) + "\n" + "\n".join(node(c) for c in ALL))]
lp.append(g("pop", t_add, pair_chip(8, 176, 1, 5, "hit")))
lp.append(txt(74, 194, "the new pair", 13, MUT, anchor="start", cls="fade", d=t_add + 0.2))
lp.append(arrow(5, 1, POS, LIME, 3, cls="draw", d=t_new + 0.2, bend=BEND))
lp.append(g("out", t_old + 1.3, g("fade", t_old, arrow(1, 5, POS, LIME, 3.4, bend=BEND))))
lp.append(g("fade", t_wait, arrow(5, 1, POS, CORAL, 2.6, bend=BEND) + arrow(1, 5, POS, CORAL, 2.6, bend=BEND)))
lp.append(g("fade", t_wait, g("shake", t_wait + 0.2, node(1, "bad") + node(5, "bad"))))
lp.append(g("pop", t_false, f'<rect x="212" y="176" width="140" height="58" rx="12" fill="{CORAL}"/>'
            + bold(282, 202, "false", 22, INK) + txt(282, 222, "a loop of two", 13, INK)))
lp.append(caption("Each waits for the other.", t_wait + 0.5, y=270, color=CORAL))
figs["LoopPair"] = "\n".join(lp)

# ---------- Card 4: the rules ----------
C4 = 4
t_no = at(C4, "A course in no pair", default=1.5)
t_self = at(C4, "A pair like three and three", default=5.0)
t_never = at(C4, "That can never work", default=8.0)
t_many = at(C4, "With this many", default=10.0)
rl = []
rl.append(g("up", 0.3, f'<rect x="8" y="8" width="168" height="62" rx="12" fill="{P}"/>' + txt(92, 30, "at most", 13, MUT) + bold(92, 56, "2,000 courses", 18, LIME)))
rl.append(g("up", 0.6, f'<rect x="184" y="8" width="168" height="62" rx="12" fill="{P}"/>' + txt(268, 30, "at most", 13, MUT) + bold(268, 56, "5,000 pairs", 18, LIME)))
rpos = {6: (60, 124), 3: (60, 230)}
rl.append(g("up", t_no, f'<rect x="8" y="82" width="344" height="84" rx="12" fill="{P}"/>' + node(6, "on", rpos)
           + bold(106, 118, "course 6: in no pair", 15, LW, anchor="start") + txt(106, 140, "needs nothing, always fine", 13, LIME, anchor="start")))
rl.append(g("up", t_self, f'<rect x="8" y="176" width="344" height="92" rx="12" fill="{P}"/>' + node(3, "bad", rpos)
           + self_loop(3, CORAL, rpos) + bold(106, 226, "[3,3]: needs itself", 15, LW, anchor="start")))
rl.append(g("fade", t_never, txt(106, 248, "can never work", 13, CORAL, anchor="start")))
rl.append(caption("With this many, steps matter.", t_many, y=290))
figs["Rules"] = "\n".join(rl)

# ---------- Card 5: where does a trail end? ----------
C5 = 5
t_pick = at(C5, "Pick a course", default=0.8)
t_look = at(C5, "look at what it needs", default=1.8)
t_trail = at(C5, "That is a trail", default=6.0)
t_stop = at(C5, "A trail can stop", default=8.0)
t_else = at(C5, "What else could", default=11.0)
tp = {2: (70, 52), 4: (180, 52)}
te = [arrow(2, 4, tp, LW), node(2, "on", tp), node(4, "on", tp)]
te.append(g("fade", t_pick, node(4, "hit", tp)))
te.append(g("fade", t_look, arrow(2, 4, tp, LIME, 3.4)))
te.append(g("fade", t_look, txt(125, 92, "4 needs 2", 13, LIME)))
te.append(g("fade", t_trail, node(2, "hit", tp)))
te.append(g("fade", t_stop, bold(300, 46, "stops", 16, LIME, anchor="middle") + txt(300, 66, "(needs nothing)", 13, MUT)))
te.append(f'<rect x="8" y="112" width="344" height="170" rx="12" fill="{P}" class="fade" style="--d:{t_else:.2f}s"/>')
lpos = {1: (110, 196), 5: (250, 196)}
te.append(g("fade", t_else, arrow(1, 5, lpos, LW, 2.2, bend=BEND) + arrow(5, 1, lpos, LW, 2.2, bend=BEND) + node(1, "on", lpos) + node(5, "on", lpos)
            + bold(180, 140, "or does it come back?", 16, LIME) + txt(180, 262, "1 needs 5, and 5 needs 1", 13, MUT)))
figs["TrailEnds"] = "\n".join(te)

# ---------- Card 7: follow the needs from course three ----------
C7 = 7
order3, back3 = walk_trace(N, PAIRS, 3)
assert order3 == [5, 1, 0, 2, 4] and not back3
# the course each new course was reached from (its parent in the trail)
parent = {5: 3, 1: 5, 0: 1, 2: 0, 4: 1}
t7 = {3: at(C7, "Take course three", default=1.0), 5: at(C7, "It needs five", default=2.5),
      1: at(C7, "five needs one", default=4.0), 0: at(C7, "One needs zero", default=6.0),
      2: at(C7, "Zero needs two", default=8.0), 4: at(C7, "Four needs two", default=11.0)}
t_none = at(C7, "which needs nothing", default=9.0)
t_back = at(C7, "never came back", default=13.0)
tw = [graph()]
tw.append(g("fade", t7[3], node(3, "hit") + ring(3)))
tw.append(txt(8, 166, "trail", 13, MUT, anchor="start", cls="fade", d=t7[3]))
CHX = 56
tw.append(g("pop", t7[3], chip(CHX, 150 + 16, 3, "hit")))
for k, c in enumerate(order3):
    ch = parent[c]
    tw.append(g("fade", t7[c] - 0.1, arrow(c, ch, POS, LIME, 3.6)))
    tw.append(g("fade", t7[c], node(c, "hit")))
    tw.append(g("pop", t7[c], chip(CHX + (k + 1) * (CW + 6), 150 + 16, c, "hit")))
tw.append(g("fade", t_none, txt(34, 95, "needs", 12, LIME) + txt(34, 108, "nothing", 12, LIME)))
tw.append(g("pop", t_back, f'<rect x="8" y="214" width="344" height="58" rx="12" fill="{LIME}"/>'
            + bold(180, 238, "never back at 3", 17, G) + txt(180, 260, "so course 3 is fine", 14, G)))
figs["TrailWalk"] = "\n".join(tw)

# ---------- Card 8: a trail that returns ----------
C8 = 8
t8s = at(C8, "Start at course one", default=1.0)
t8n = at(C8, "It needs five", default=3.0)
t8b = at(C8, "five needs one", default=4.6)
t8l = at(C8, "a loop", default=7.0)
t8t = at(C8, "Starting at three", default=9.0)
lf = [graph(LOOP_ARROWS)]
lf.append(g("fade", t8s, node(1, "hit") + ring(1)))
lf.append(g("fade", t8n, arrow(5, 1, POS, LIME, 3.6, bend=BEND) + node(5, "hit")))
lf.append(g("out", t8l - 0.3, g("fade", t8b, arrow(1, 5, POS, LIME, 3.6, bend=BEND) + ring(1, POS, LIME, 9))))
lf.append(g("fade", t8l, arrow(5, 1, POS, CORAL, 3.2, bend=BEND) + arrow(1, 5, POS, CORAL, 3.2, bend=BEND) + node(1, "bad") + node(5, "bad")))
lf.append(g("fade", t8l, g("shake", t8l, ring(1, POS, CORAL, 5) + ring(5, POS, CORAL, 5))))
lf.append(g("pop", t8l, f'<rect x="212" y="176" width="140" height="58" rx="12" fill="{CORAL}"/>'
            + bold(282, 202, "false", 22, INK) + txt(282, 222, "back at 1", 13, INK)))
lf.append(txt(8, 192, "from 1:", 13, MUT, anchor="start", cls="fade", d=t8s))
lf.append(g("fade", t8n, bold(8, 214, "1 needs 5", 15, LW, anchor="start")))
lf.append(g("fade", t8b, bold(8, 236, "5 needs 1", 15, LW, anchor="start")))
lf.append(g("fade", t8l, bold(8, 258, "back at 1", 15, CORAL, anchor="start")))
lf.append(g("fade", t8t, txt(180, 288, "from 3 it never returns: try every start", 13, MUT)))
figs["LoopFound"] = "\n".join(lf)

# ---------- Card 9: the same courses walked again and again ----------
C9 = 9
per, total = walk_totals(N, PAIRS)
reach = {c: sum(1 for s in ALL if c in walk_trace(N, PAIRS, s)[0]) for c in ALL}
assert reach == {0: 3, 1: 2, 2: 5, 3: 0, 4: 3, 5: 1, 6: 0} and total == 14 == sum(reach.values())
t9_two = at(C9, "Course two", default=0.8)
t9_zf = at(C9, "Zero and four", default=3.8)
t9_all = at(C9, "All the walks", default=6.5)
t9_lim = at(C9, "At the limits", default=10.5)
rp = [graph()]
rp.append(g("fade", t9_two, node(2, "hit")))
rp.append(g("pop", t9_two, badge(2, 5, "wait")))
rp.append(g("pop", t9_zf, badge(0, 3, "wait") + badge(4, 3, "wait")))
rp.append(g("pop", t9_all, badge(1, 2, "wait") + badge(5, 1, "wait")))
rp.append(txt(8, 166, "times a walk reaches each course", 13, MUT, anchor="start", cls="fade", d=t9_two))
rp.append(g("up", t9_all + 0.2, f'<rect x="8" y="176" width="344" height="40" rx="10" fill="{P}"/>'
            + bold(24, 202, "14 visits", 17, CORAL, anchor="start") + txt(336, 202, "for 7 courses", 15, LW, anchor="end")))
rp.append(g("up", t9_lim, f'<rect x="8" y="226" width="344" height="52" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + txt(24, 248, "at the limits", 13, MUT, anchor="start") + bold(24, 269, "up to 14,000,000 steps", 17, CORAL, anchor="start")))
figs["Repeat"] = "\n".join(rp)

# ---------- Card 10: count what each course waits for ----------
C10 = 10
t10_i = at(C10, "Instead of chasing", default=0.5)
t10_e = at(C10, "Each course holds", default=2.5)
t10_z = at(C10, "A course at zero", default=7.0)
t10_p = at(C10, "This is", default=9.5)
tb = {c: t10_e + 0.4 * k for k, c in enumerate([0, 1, 4, 5, 3, 2, 6])}
tb[2] = t10_z - 0.6          # the zeros are counted last, just before they are named
tb[6] = t10_z - 0.3
sc = kahn_scene(EV, [], t_badges=tb, q_d=t10_z + 0.5, show_order=False)
cn = [sc]
cn.append(g("fade", t10_z, node(2, "hit") + node(6, "hit") + badge(2, 0) + badge(6, 0)))
cn.append(caption("Topological sort: Part 16", t10_p, y=232))
figs["CountNeeds"] = "\n".join(cn)

# ---------- Card 11: running dry means a loop ----------
C11 = 11
left, lneed = leftover(N, PAIRS_LOOP)
assert left == [1, 3, 5]
t11_d = at(C11, "Say nothing is ready", default=0.5)
t11_l = at(C11, "Each course left", default=3.5)
t11_f = at(C11, "Follow those needs", default=6.5)
t11_t = at(C11, "meet a course twice", default=9.0)
t11_loop = at(C11, "That is a loop", default=11.0)
t11_ok = at(C11, "If every course", default=13.0)
sk = []
bd = bends(LOOP_ARROWS)
for a, b in LOOP_ARROWS:
    dim = a not in left
    sk.append(f'<g opacity=".18">{arrow(a, b, POS, LW, bend=bd[(a, b)])}</g>' if dim else arrow(a, b, POS, LW, bend=bd[(a, b)]))
for c in ALL:
    if c in left:
        sk.append(node(c))
        sk.append(badge(c, lneed[c], "wait"))
    else:
        sk.append(node(c, "done") + badge(c, 0, "done"))
sk.append(g("fade", t11_d, frame_labels(False) + txt(QX, QY + 18, "empty", 13, CORAL, anchor="start")))
sk.append(g("fade", t11_l, "".join(node(c, "bad") + badge(c, lneed[c], "bad") for c in left)))
sk.append(txt(8, 218, "trail:", 13, MUT, anchor="start", cls="fade", d=t11_f))
for k, (c, t) in enumerate([(3, t11_f), (5, t11_f + 0.8), (1, t11_f + 1.6), (5, t11_t)]):
    x = 62 + k * 50
    last = k == 3
    sk.append(g("pop", t, chip(x, 200, c, "bad" if last else "hit")))
    if k:
        sk.append(g("fade", t, txt(x - 6, 218, "›", 14, MUT)))
sk.append(g("fade", t11_f, arrow(5, 3, POS, LIME, 3.4)))
sk.append(g("fade", t11_f + 0.8, arrow(1, 5, POS, LIME, 3.4, bend=BEND)))
sk.append(g("fade", t11_t, arrow(5, 1, POS, CORAL, 3.4, bend=BEND)))
sk.append(g("fade", t11_loop, caption("5 is met twice: a loop.", 0, y=262, color=CORAL)))
sk.append(g("fade", t11_ok, caption("All taken: the order proves no loop.", 0, y=288, color=LIME)))
figs["StuckMeansLoop"] = "\n".join(sk)

# ---------- Card 12: the walk, synced to the narration ----------
C12 = 12
tt = [at(C12, "Take two", default=2.0), at(C12, "Take six", default=5.0), at(C12, "Take zero", default=8.0),
      at(C12, "Take four", default=11.0), at(C12, "Take one", default=14.0), at(C12, "Take five", default=17.0),
      at(C12, "Take three", default=20.0)]
walk_gaps(tt, EV[1:], "walk")
t12_end = at(C12, "All seven", default=tt[-1] + 2.0)
sw = kahn_scene(EV, tt, q_d=None)
figs["Walk"] = sw + "\n" + caption("7 of 7 taken: true.", t12_end, y=290)

# ---------- Card 13: the walk with the loop ----------
C13 = 13
t13_add = at(C13, "Add the pair", default=0.5)
t13_three = at(C13, "waits for three", default=3.0)
tl = [at(C13, "Take two", default=5.0), at(C13, "Take six", default=7.5), at(C13, "Take zero", default=9.5),
      at(C13, "Take four", default=12.5)]
walk_gaps(tl, EVL[1:], "walk-loop")
t13_dry = at(C13, "Nothing is ready", default=tl[-1] + 2.5)
t13_four = at(C13, "Only four", default=tl[-1] + 4.5)
t13_three2 = at(C13, "Three is not", default=tl[-1] + 8.5)
lw = [kahn_scene(EVL, tl, arrows=LOOP_ARROWS, q_d=None)]
lw.append(g("fade", t13_add, arrow(5, 1, POS, LIME, 3.6, bend=BEND)))
lw.append(g("out", t13_three + 2.2, g("fade", t13_three, "".join(arrow(a, b, POS, LIME, 3.4, bend=bd[(a, b)]) for a, b in LOOP_ARROWS if b == 1))))
lw.append(g("fade", t13_dry, "".join(arrow(a, b, POS, CORAL, 2.8, bend=bd[(a, b)]) for a, b in [(1, 5), (5, 1)])
            + "".join(node(c, "bad") for c in (1, 5))
            + "".join(badge(c, 1, "bad") for c in (1, 5))))
lw.append(g("fade", t13_dry, txt(QX, QY + 18, "empty", 13, CORAL, anchor="start")))
lw.append(g("pop", t13_four, bold(352, OY + 18, "4 of 7: false", 16, CORAL, anchor="end")))
lw.append(g("fade", t13_three2, node(3, "bad") + badge(3, 1, "bad")))
lw.append(g("fade", t13_three2, txt(314, 100, "waits behind", 12, CORAL) + txt(314, 114, "the loop", 12, CORAL)))
figs["WalkLoop"] = "\n".join(lw)

# ---------- Card 14: watch out ----------
C14 = 14
t14_end = at(C14, "The loop ends", default=0.5)
t14_good = at(C14, "That happens at the end", default=3.0)
t14_not = at(C14, "So do not return true", default=6.0)
t14_cmp = at(C14, "Compare the number", default=8.0)
t14_self = at(C14, "A course that needs itself", default=12.0)


def panel(x, title, taken, ok, d):
    col = LIME if ok else CORAL
    return g("up", d, f'<rect x="{x}" y="8" width="168" height="130" rx="12" fill="{P}" stroke="{col}" stroke-width="2"/>'
             + bold(x + 84, 32, title, 14, LW)
             + txt(x + 84, 58, "ready list: empty", 13, MUT)
             + bold(x + 84, 88, f"{taken} of 7 taken", 16, col)
             + bold(x + 84, 122, "true" if ok else "false", 20, col))


wo = [panel(8, "a good run", 7, True, t14_end), panel(184, "a loop", 4, False, t14_end + 0.3)]
wo.append(g("fade", t14_not, bold(180, 160, "empty list: not the answer", 15, CORAL)))
wo.append(g("pop", t14_cmp, f'<rect x="8" y="172" width="344" height="40" rx="10" fill="{LIME}"/>' + bold(180, 198, "return taken == n", 17, G)))
wo.append(g("up", t14_self, f'<rect x="8" y="222" width="344" height="64" rx="12" fill="{P}"/>'))
wo.append(g("up", t14_self, node(0, "bad", {0: (50, 258)}) + badge(0, 1, "bad", {0: (50, 258)})
            + bold(86, 254, "needs itself:", 14, LW, anchor="start") + txt(86, 274, "the count stays at 1", 13, MUT, anchor="start")))
figs["WatchOut"] = "\n".join(wo)

# ---------- Code cards: built from solution.py itself ----------
SRC = open(os.path.join(HERE, "solution.py")).read().split("\n")
KW = {"def", "for", "in", "if", "while", "return", "not", "and", "else"}


def src_slice(first, last):
    i = SRC.index(first)
    j = SRC.index(last, i)
    return SRC[i:j + 1]


def colour(line):
    parts, out = re.split(r"(\s+)", line), []
    for p_ in parts:
        out.append((p_, K if p_ in KW else W))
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
    fixed, last_level = [], 0
    for ind, parts in lines:
        if isinstance(ind, tuple):
            fixed.append(("x", 16 * last_level + 7.85 * ind[0][1], parts))
        else:
            last_level = ind
            fixed.append(("x", 16 * ind, parts))
    return code_window([((None, x / 7.85), parts) for _, x, parts in fixed], **kw)


CB = src_slice("def can_finish(n, pairs):", "                  if need[c] == 0)")
assert len(CB) == 8, len(CB)
figs["CodeBuild"] = code_window2(code_lines(CB), y0=14, lh=24, hl=(5,)) + "\n" + caption("One pass over the pairs.", 1.8, y=284, color=MUT)

CT = src_slice("    taken = 0", "    return taken == n")
assert len(CT) == 9, len(CT)
figs["CodeTake"] = code_window2(code_lines(CT), y0=14, lh=24, hl=(8,)) + "\n" + caption("True only if every course was taken.", 2.2, y=284, color=MUT)

# ---------- Card 17: the cost ----------
C17 = 17
t17_a = at(C17, "Each course is taken once", default=0.5)
t17_b = at(C17, "each pair lowers", default=3.0)
t17_c = at(C17, "seven thousand", default=5.5)
t17_d = at(C17, "Following trails", default=8.0)
assert 2000 + 5000 == 7000 and 2000 * (2000 + 5000) == 14_000_000
co = [txt(8, 22, "each course taken once", 13, MUT, anchor="start", cls="fade", d=t17_a)]
co.append(g("grow", t17_a + 0.2, f'<rect x="8" y="30" width="{344 * 2000 / 7000:.0f}" height="22" rx="4" fill="{LIME}"/>'))
co.append(bold(8 + 344 * 2000 / 7000 / 2, 46, "2,000", 14, G, cls="fade", d=t17_a + 0.6))
co.append(txt(8, 78, "each pair lowers a count once", 13, MUT, anchor="start", cls="fade", d=t17_b))
co.append(g("grow", t17_b + 0.2, f'<rect x="{8 + 344 * 2000 / 7000:.0f}" y="86" width="{344 * 5000 / 7000:.0f}" height="22" rx="4" fill="{LW}"/>'))
co.append(bold(8 + 344 * 2000 / 7000 + 344 * 5000 / 7000 / 2, 102, "5,000", 14, G, cls="fade", d=t17_b + 0.6))
co.append(bold(180, 140, "7,000 steps", 20, LIME, cls="pop", d=t17_c))
co.append(txt(8, 176, "trails from every course", 13, MUT, anchor="start", cls="fade", d=t17_d))
co.append(f'<rect class="grow" style="--d:{t17_d + 0.1:.2f}s" x="8" y="184" width="344" height="22" rx="5" fill="{CORAL}"/>')
co.append(bold(352, 224, "14,000,000", 14, CORAL, anchor="end", cls="fade", d=t17_d + 0.8))
co.append(txt(8, 244, "counting and taking", 13, MUT, anchor="start", cls="fade", d=t17_d + 0.6))
co.append(f'<rect class="grow" style="--d:{t17_d + 0.7:.2f}s" x="8" y="252" width="3" height="22" rx="1.5" fill="{LIME}"/>')
co.append(bold(20, 268, "7,000", 14, LIME, anchor="start", cls="fade", d=t17_d + 1.0))
figs["Cost"] = "\n".join(co)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'class="' not in re.sub(r'class="[^"]*"', "", body)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
