"""Generate the lc-linked-list-cycle short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-linked-list-cycle/figures.py src/components/shorts/figures/lc-linked-list-cycle
Walk timings come from the narration's word timings (public/shorts/lc-linked-list-cycle/audio/manifest.json).
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import build, trace  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW
NR, RS, RF = 16, 21, 25  # node radius, slow ring, fast ring

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-linked-list-cycle", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(title, word, n=1, default=None):
    """Start time of the n-th spoken occurrence of word on the card whose narration starts with title."""
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) != len(c["words"]):
                break
            hits = [c["words"][i][0] for i, t in enumerate(toks) if norm(t) == norm(word)]
            if len(hits) >= n:
                return hits[n - 1]
            break
    if default is None:
        raise KeyError((title, word, n))
    if MAN:
        print("WARNING: default used for", title, word, n, file=sys.stderr)
    return default


# ---------- helpers (from the two-pointers and fast-slow-pointers templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=(), w=344, x0=8):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="{x0 + 18}" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="{x0 + 32}" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="{x0 + 46}" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{x0 + 14 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", code=False, fills=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    c = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def walk(inner, path, times):
    """inner is drawn at path[-1]. It starts at path[0] and hops to path[k] at times[k - 1]."""
    out = inner
    for k in range(len(path) - 1, 0, -1):
        (x0, y0), (x1, y1) = path[k - 1], path[k]
        dx, dy = x0 - x1, y0 - y1
        if dx == 0 and dy == 0:
            continue
        out = f'<g class="move" style="--d:{times[k - 1]:.2f}s;--dx:{dx:.1f}px;--dy:{dy:.1f}px">{out}</g>'
    return out


def arrow(p, q, color=MUT, w=2, r=NR, cls="", d=None):
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    sx, sy = x0 + ux * (r + 2), y0 + uy * (r + 2)
    tx, ty = x1 - ux * (r + 3), y1 - uy * (r + 3)
    bx, by = tx - ux * 8, ty - uy * 8
    lx, ly, rx_, ry = bx - uy * 5, by + ux * 5, bx + uy * 5, by - ux * 5
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><path d="M{sx:.1f} {sy:.1f} L{bx:.1f} {by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{tx:.1f} {ty:.1f} L{lx:.1f} {ly:.1f} L{rx_:.1f} {ry:.1f} z" fill="{color}"/></g>')


def node(x, y, label, fill=P, ink=LW, cls="", d=None, r=NR):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{MID}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" font-size="15" font-weight="600" fill="{ink}">{label}</text></g>')


def ring(x, y, kind):
    r, c = (RS, LW) if kind == "slow" else (RF, LIME)
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{c}" stroke-width="3"/>'


def legend(y=20, d=0.2, x=16):
    return (f'<g class="fade" style="--d:{d:.2f}s"><circle cx="{x + 7}" cy="{y - 4}" r="6" fill="none" stroke="{LW}" stroke-width="3"/>'
            f'<text x="{x + 20}" y="{y}" font-size="13" font-weight="600" fill="{LW}">slow</text>'
            f'<circle cx="{x + 74}" cy="{y - 4}" r="7" fill="none" stroke="{LIME}" stroke-width="3"/>'
            f'<text x="{x + 88}" y="{y}" font-size="13" font-weight="600" fill="{LIME}">fast</text></g>')


def panel(y=246, h=40, d=0.3, x=30, w=300):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def hit(p, label, d, r=NR):
    return node(p[0], p[1], label, LIME, G, cls="pop", d=d, r=r)


def none_mark(x, y, d=None):
    cls = ' class="fade" style="--d:%.2f' % d + 's"' if d is not None else ""
    return (f'<path d="M{x - 40} {y} H{x - 22}" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>'
            f'<text{cls} x="{x}" y="{y + 5}" text-anchor="middle" class="code" font-size="13" fill="{MUT}">None</text>')


# ---------- the lists ----------
# The main list: 5, 8, 3, 6, 2, and the tail node 2 points back to the node holding 3.
MAIN_VALS = [5, 8, 3, 6, 2]
MAIN_POS = 2
MAIN_NEXT = {0: 1, 1: 2, 2: 3, 3: 4, 4: 2}
MAIN_XY = {0: (36, 130), 1: (104, 130), 2: (172, 130), 3: (262, 78), 4: (262, 182)}
# the exact walk drawn on "The walk" card comes from the tested trace
assert trace(build(MAIN_VALS, MAIN_POS)) == ([(8, 3), (3, 2), (6, 6)], True)
# the straight list: 7, 1, 9, 4
END_VALS = [7, 1, 9, 4]
assert trace(build(END_VALS, -1)) == ([(1, 9), (9, None)], False)
END_XY = {i: (44 + 76 * i, 130) for i in range(4)}
END_NONE = (324, 130)


def shift(xy, dx=0, dy=0):
    return {k: (x + dx, y + dy) for k, (x, y) in xy.items()}


def draw_list(xy, vals, nxt, head=True, none=None, r=NR):
    out = [arrow(xy[a], xy[b], r=r) for a, b in nxt.items()]
    out += [node(*xy[i], str(vals[i]), r=r) for i in range(len(vals))]
    if head:
        out.append(txt(xy[0][0], xy[0][1] + 36, "head", 13, MUT))
    return "\n".join(out)


def draw_straight(xy, vals, y_none=None, d_none=None):
    n = len(vals)
    nxt = {i: i + 1 for i in range(n - 1)}
    out = [draw_list(xy, vals, nxt)]
    x, y = xy[n - 1]
    out.append(f'<path d="M{x + NR + 2} {y} H{x + NR + 14}" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>')
    out.append(txt(x + NR + 36, y + 5, "None", 13, MUT, extra=' class="code"'))
    return "\n".join(out)


def walker_path(xy, idx):
    return [xy[i] for i in idx]


figs = {}

# ---------- Cover: two example lists and their answers, no technique ----------
CY = -40
cxy = shift(MAIN_XY, 0, CY)
exy = {i: (44 + 76 * i, 226) for i in range(4)}
figs["Cover"] = "\n".join([
    f'<g class="up" style="--d:.1s">{draw_list(cxy, MAIN_VALS, MAIN_NEXT)}</g>',
    f'<g class="up" style="--d:.5s">{draw_straight(exy, END_VALS)}</g>',
    txt(16, 32, "loops back", 13, MUT, anchor="start", cls="fade", d=1.0),
    f'<text class="pop code" style="--d:1.2s" x="16" y="58" font-size="26" font-weight="600" fill="{LIME}">true ✓</text>',
    txt(16, 270, "ends", 13, MUT, anchor="start", cls="fade", d=1.6),
    f'<text class="pop code" style="--d:1.8s" x="70" y="271" font-size="22" font-weight="600" fill="{LW}">false</text>',
])

# ---------- The problem: follow the arrows on a looping list and on an ending list ----------
T = "Follow the arrows."
pxy = shift(MAIN_XY, 0, -50)
qxy = {i: (44 + 76 * i, 214) for i in range(4)}
t_first = at(T, "first", 1, 6.5)
t_ret1 = at(T, "Return", 1, 9.5)
t_ret2 = at(T, "Return", 2, 12.5)
t_chain3 = at(T, "chain", 3, 13.0)
DT = 0.5
loop_idx = [0, 1, 2, 3, 4, 2, 3, 4, 2]
lt = [t_first + 0.2 + DT * k for k in range(len(loop_idx) - 1)]
end_idx = [0, 1, 2, 3]
et = [t_ret2 + 0.2 + 0.45 * k for k in range(4)]
q_none = (qxy[3][0] + 52, qxy[3][1])
figs["TheProblem"] = "\n".join([
    draw_list(pxy, MAIN_VALS, MAIN_NEXT),
    f'<g class="fade" style="--d:{t_first - 0.2:.2f}s">{walk(ring(*pxy[2], "slow"), walker_path(pxy, loop_idx), lt)}</g>',
    txt(16, 22, "the arrows loop back", 13, MUT, anchor="start", cls="fade", d=t_ret1 - 0.3),
    f'<text class="pop code" style="--d:{t_ret1:.2f}s" x="16" y="48" font-size="24" font-weight="600" fill="{LIME}">true ✓</text>',
    draw_straight(qxy, END_VALS),
    f'<g class="fade" style="--d:{t_ret2 - 0.1:.2f}s">{walk(ring(*q_none, "fast"), [qxy[0], qxy[1], qxy[2], qxy[3], q_none], et)}</g>',
    f'<text class="pop code" style="--d:{et[-1] + 0.3:.2f}s" x="180" y="284" text-anchor="middle" font-size="22" font-weight="600" fill="{LW}">the chain ends: false</text>',
])

# ---------- The rules: empty, one node, one node pointing at itself ----------
def harrow(x1, x2, y, color=MUT):
    return (f'<path d="M{x1} {y} H{x2 - 7}" stroke="{color}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M{x2} {y} l-8 -5 v10 z" fill="{color}"/>')


def codetxt(x, y, s, fill=MUT):
    return f'<text x="{x}" y="{y}" text-anchor="middle" class="code" font-size="13" fill="{fill}">{s}</text>'


rows = [(10, 74, 60, "empty list", "false", LW), (92, 74, 142, "one node, and no arrow out", "false", LW),
        (174, 112, 258, "one node, pointing to itself", "true", LIME)]
RT = "Up to ten thousand nodes, maybe none."
rd = [at(RT, "empty", 1, 3.0) - 0.3, at(RT, "single", 1, 6.0) - 0.1, at(RT, "itself", 1, 7.5) - 0.5]
ra = [at(RT, "false", 1, 5.0), rd[1] + 0.8, at(RT, "loop", 1, 8.8)]
rules = []
for k, (ry, rh, cy, label, ans, col) in enumerate(rows):
    d = rd[k]
    rules.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{ry}" width="344" height="{rh}" rx="12" fill="{P}"/></g>')
    rules.append(txt(20, ry + 22, label, 13, MUT, anchor="start", cls="fade", d=d + 0.1))
    rules.append(f'<text class="pop code" style="--d:{ra[k]:.2f}s" x="340" y="{cy + 7}" text-anchor="end" font-size="20" font-weight="600" fill="{col}">{ans}{" ✓" if ans == "true" else ""}</text>')
rules.append(f'<g class="fade" style="--d:{rd[0] + 0.2:.2f}s">{codetxt(56, 65, "head")}{harrow(80, 150, 60)}{codetxt(184, 65, "None")}</g>')
rules.append(f'<g class="fade" style="--d:{rd[1] + 0.2:.2f}s">{codetxt(52, 147, "head")}{harrow(76, 102, 142)}{node(120, 142, "6")}{harrow(138, 170, 142)}{codetxt(202, 147, "None")}</g>')
sx, sy = 120, 258
rules.append(f'<g class="fade" style="--d:{rd[2] + 0.2:.2f}s">{codetxt(52, sy + 5, "head")}{harrow(76, 102, sy)}{node(sx, sy, "6")}</g>'
              f'<path class="draw" style="--d:{rd[2] + 0.8:.2f}s" pathLength="1" d="M{sx - 8} {sy - NR - 1} C{sx - 36} {sy - NR - 34} {sx + 36} {sy - NR - 34} {sx + 8} {sy - NR - 4}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'
              f'<path class="fade" style="--d:{rd[2] + 1.4:.2f}s" d="M{sx + 8} {sy - NR - 1} l-7 -9 h14 z" fill="{LIME}"/>')
figs["TheRules"] = "\n".join(rules)

# ---------- Think first: two fours, one loop ----------
S = "What proves you stood here before?"
ax, ay = 90, 76
bx, by = 90, 190
a_nodes = [(ax, ay), (ax + 80, ay)]
b_nodes = [(bx, by), (bx + 80, by)]
t_a = 0.4
t_b = at(S, "Only", 1, 5.0)
sameq = [
    txt(16, 30, "list one", 13, MUT, anchor="start", cls="fade", d=0.2),
    f'<g class="up" style="--d:{t_a:.2f}s">{arrow(a_nodes[0], a_nodes[1])}{node(*a_nodes[0], "4")}{node(*a_nodes[1], "4")}'
    f'<path d="M{ax + 96} {ay} H{ax + 114}" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>'
    f'<text x="{ax + 142}" y="{ay + 5}" text-anchor="middle" class="code" font-size="13" fill="{MUT}">None</text></g>',
    txt(180, 114, "two fours, two different nodes", 14, MUT, cls="fade", d=t_a + 0.8),
    txt(16, 150, "list two", 13, MUT, anchor="start", cls="fade", d=t_b - 0.3),
    f'<g class="up" style="--d:{t_b - 0.2:.2f}s">{arrow(b_nodes[0], b_nodes[1])}{node(*b_nodes[0], "4")}{node(*b_nodes[1], "4")}</g>',
    f'<path class="draw" style="--d:{t_b + 0.3:.2f}s" pathLength="1" d="M{bx + 80} {by + NR + 2} C{bx + 80} {by + 56} {bx} {by + 56} {bx} {by + NR + 5}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>',
    f'<path class="fade" style="--d:{t_b + 0.9:.2f}s" d="M{bx} {by + NR + 3} l-6 9 h12 z" fill="{LIME}"/>',
    txt(180, 262, "the first four, reached again: a loop", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_b + 1.2),
]
figs["SameOrEqual"] = "\n".join(sameq)

# ---------- The obvious way: a set of seen nodes ----------
O = "Write down every node you pass."
o_walk = at(O, "Walk", 1, 3.0)
o_put = at(O, "Put", 1, 6.0)
o_already = at(O, "already", 1, 9.5)
o_end = at(O, "end", 1, 15.0)
sp = [0, 1, 2, 3, 4, 2]
DT_S = max(0.35, min(0.6, (o_already - o_put - 0.3) / 5))
s_times = [o_put + DT_S * k for k in range(len(sp) - 1)]       # arrival at sp[k + 1]
arrive = [o_put - 0.3] + s_times
chips = [txt(16, 262, "seen", 13, MUT, anchor="start", cls="fade", d=0.3)]
for k in range(5):
    x = 60 + k * 40
    chips.append(f'<g class="pop" style="--d:{arrive[k] + 0.1:.2f}s"><rect x="{x}" y="242" width="34" height="30" rx="6" fill="{LW}"/>'
                 f'<text x="{x + 17}" y="263" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">{MAIN_VALS[k]}</text></g>')
t_again = s_times[-1]
chips.append(f'<g class="pop" style="--d:{t_again + 0.4:.2f}s"><rect x="{60 + 2 * 40}" y="242" width="34" height="30" rx="6" fill="{LIME}"/>'
             f'<text x="{60 + 2 * 40 + 17}" y="263" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">3</text></g>')
figs["SeenSet"] = "\n".join([
    draw_list(MAIN_XY, MAIN_VALS, MAIN_NEXT, head=False),
    txt(36, 168, "head", 13, MUT),
    f'<g class="fade" style="--d:{o_walk:.2f}s">{walk(ring(*MAIN_XY[2], "slow"), walker_path(MAIN_XY, sp), s_times)}</g>',
    *chips,
    hit(MAIN_XY[2], "3", t_again + 0.4),
    txt(180, 24, "3 is in the set already: loop ✓", 15, LIME, extra=' font-weight="600"', cls="fade", d=t_again + 0.6),
])

# ---------- The cost of the set ----------
C1 = "It works, but it remembers every node."
c_each = at(C1, "Each", 1, 4.0)
c_ten = at(C1, "Ten", 1, 8.5)
c_only = at(C1, "only", 1, 11.5)
cost1 = [txt(16, 28, "the list", 13, MUT, anchor="start", cls="fade", d=0.2)]
N = 20
for k in range(N):
    x = 16 + k * 16.4
    cost1.append(f'<rect class="fade" style="--d:{0.3 + 0.02 * k:.2f}s" x="{x:.1f}" y="38" width="12" height="12" rx="3" fill="{LW}"/>')
cost1.append(f'<rect x="8" y="94" width="344" height="116" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
cost1.append(txt(20, 116, "the set", 13, MUT, anchor="start", cls="fade", d=0.3))
step = max(0.1, (c_ten - c_each - 0.5) / N)
for k in range(N):
    row_, col = divmod(k, 10)
    x = 20 + col * 33
    y = 128 + row_ * 36
    cost1.append(f'<g class="pop" style="--d:{c_each + 0.2 + step * k:.2f}s"><rect x="{x}" y="{y}" width="28" height="28" rx="6" fill="{CORAL}"/></g>')
    cost1.append(f'<path class="draw" style="--d:{c_each + 0.1 + step * k:.2f}s" pathLength="1" d="M{16 + k * 16.4 + 6:.1f} 52 V80" stroke="{MID}" stroke-width="1.5" fill="none"/>')
cost1.append(txt(180, 238, "10,000 nodes", 15, LW, extra=' font-weight="600"', cls="fade", d=c_ten))
cost1.append(txt(180, 258, "10,000 entries", 15, CORAL, extra=' font-weight="600"', cls="fade", d=c_ten + 0.5))
cost1.append(caption("A record of the whole walk.", c_only, y=284, color=MUT))
figs["SetCost"] = "\n".join(cost1)

# ---------- A cheaper way: count steps against the biggest possible list ----------
L1 = "Count steps instead of nodes."
l_walker = at(L1, "walker", 1, 5.5)
l_circles = at(L1, "circles", 1, 10.0)
l_only = at(L1, "only", 1, 11.0)
l_tiny = at(L1, "tiny", 1, 15.0)
lp = [0, 1, 2, 3, 4, 2]
DT_L = max(0.4, min(0.7, (l_circles - l_walker - 0.6) / 5))
ltm = [l_walker + 0.2 + DT_L * k for k in range(5)]
sl_arrive = [l_walker] + ltm
figs["StepLimit"] = "\n".join([
    draw_list(MAIN_XY, MAIN_VALS, MAIN_NEXT),
    f'<g class="fade" style="--d:{l_walker - 0.2:.2f}s">{walk(ring(*MAIN_XY[2], "slow"), walker_path(MAIN_XY, lp), ltm)}</g>',
    txt(16, 24, "pretend: at most 5 nodes", 13, MUT, anchor="start", cls="fade", d=0.3),
    txt(310, 24, "steps", 13, MUT, anchor="end", cls="fade", d=0.3),
    swap_text(332, 24, ["0", "1", "2", "3", "4", "5", "6"], [0.3, l_walker] + [t + 0.25 for t in ltm], fs=16, fill=LW, code=True,
              fills=[LW] * 6 + [CORAL]),
    panel(),
    swap_text(180, 272, ["walking the list", "6 steps, only 5 nodes: a loop ✓"], [0.4, ltm[-1] + 0.5], fs=15, final_fill=LIME),
])

# ---------- The key idea: two speeds, two outcomes ----------
KI = "Send two walkers at different speeds."
k_slow = at(KI, "Slow", 2, 8.5)
k_fast = at(KI, "Fast", 2, 10.5)
k_end = at(KI, "reaches", 1, 12.5)
k_lands = at(KI, "lands", 1, 15.0)
k_pat = at(KI, "This", 1, 2.8)
figs["KeyIdea"] = "\n".join([
    f'<g class="pop" style="--d:{k_pat:.2f}s"><rect x="40" y="10" width="280" height="34" rx="17" fill="{LIME}"/>'
    f'<text x="180" y="32" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">Coding Patterns, part 3</text></g>',
    f'<g class="up" style="--d:{k_slow - 0.2:.2f}s"><rect x="8" y="54" width="344" height="60" rx="12" fill="{P}"/>'
    f'{ring(36, 84, "slow")}<circle cx="36" cy="84" r="5" fill="{LW}"/>'
    f'<text x="70" y="80" font-size="15" font-weight="600" fill="{LW}">slow</text><text x="70" y="100" font-size="13" fill="{MUT}">one arrow per step</text>'
    f'<path d="M210 84 H250 m-8 -7 l8 7 l-8 7" fill="none" stroke="{LW}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>',
    f'<g class="up" style="--d:{k_fast - 0.2:.2f}s"><rect x="8" y="122" width="344" height="60" rx="12" fill="{P}"/>'
    f'{ring(36, 152, "fast")}<circle cx="36" cy="152" r="5" fill="{LIME}"/>'
    f'<text x="70" y="148" font-size="15" font-weight="600" fill="{LIME}">fast</text><text x="70" y="168" font-size="13" fill="{MUT}">two arrows per step</text>'
    f'<path d="M210 152 H244 m-8 -7 l8 7 l-8 7 M248 152 H282 m-8 -7 l8 7 l-8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>',
    f'<g class="up" style="--d:{k_end - 0.2:.2f}s"><rect x="8" y="196" width="168" height="76" rx="12" fill="{P}"/>'
    f'<text x="92" y="222" text-anchor="middle" font-size="14" fill="{MUT}">fast reaches the end</text>'
    f'<text x="92" y="252" text-anchor="middle" class="code" font-size="18" font-weight="600" fill="{LW}">no loop</text></g>',
    f'<g class="up" style="--d:{k_lands - 0.2:.2f}s"><rect x="184" y="196" width="168" height="76" rx="12" fill="{LIME}"/>'
    f'<text x="268" y="222" text-anchor="middle" font-size="14" fill="{G}">fast lands on slow</text>'
    f'<text x="268" y="252" text-anchor="middle" class="code" font-size="18" font-weight="600" fill="{G}">loop ✓</text></g>',
])

# ---------- The walk: the looping list ----------
WL = "Fast laps slow inside the loop."
w_steps = [at(WL, "Step", k, 6.0 + 3.0 * k) for k in (1, 2, 3)]
w_same = at(WL, "same", 2, 20.0)
w_loop = at(WL, "loop", 2, 22.0)
H = 0.45
slow_idx = [0, 1, 2, 3]
fast_idx = [0, 1, 2, 3, 4, 2, 3]
fast_t = []
for t in w_steps:
    fast_t += [t, t + H]
figs["WalkLoop"] = "\n".join([
    draw_list(MAIN_XY, MAIN_VALS, MAIN_NEXT),
    legend(),
    f'<g class="fade" style="--d:.3s">{walk(ring(*MAIN_XY[3], "slow"), walker_path(MAIN_XY, slow_idx), w_steps)}</g>',
    f'<g class="fade" style="--d:.3s">{walk(ring(*MAIN_XY[3], "fast"), walker_path(MAIN_XY, fast_idx), fast_t)}</g>',
    hit(MAIN_XY[3], "6", w_same + 0.2),
    txt(306, 24, "step", 13, MUT, anchor="end", cls="fade", d=0.3),
    swap_text(322, 24, ["0", "1", "2", "3"], [0.3] + w_steps, fs=15, fill=LW, code=True),
    panel(),
    swap_text(180, 272, ["both on 5", "slow 8, fast 3", "slow 3, fast 2", "slow 6, fast 6", "same node: a loop ✓"],
              [0.4] + [t + 0.5 for t in w_steps[:3]] + [w_same + 0.2], fs=15, final_fill=LIME),
])

# ---------- The walk: the list that ends ----------
WE = "With no loop, fast falls off the end."
e_steps = [at(WE, "Step", k, 6.0 + 4.0 * k) for k in (1, 2)]
e_ran = at(WE, "ran", 1, 16.0)
hide = []
e_fast = [END_XY[0], END_XY[1], END_XY[2], END_XY[3], END_NONE]
ef_t = [e_steps[0], e_steps[0] + H, e_steps[1], e_steps[1] + H]
figs["WalkEnd"] = "\n".join([
    draw_straight(END_XY, END_VALS),
    legend(),
    f'<g class="fade" style="--d:.3s">{walk(ring(*END_XY[2], "slow"), walker_path(END_XY, [0, 1, 2]), e_steps)}</g>',
    f'<g class="fade" style="--d:.3s">{walk(ring(*END_NONE, "fast"), e_fast, ef_t)}</g>',
    txt(296, 176, "nothing here", 13, CORAL, extra=' font-weight="600"', cls="fade", d=ef_t[-1] + 0.3),
    txt(306, 24, "step", 13, MUT, anchor="end", cls="fade", d=0.3),
    swap_text(322, 24, ["0", "1", "2"], [0.3] + e_steps, fs=15, fill=LW, code=True),
    panel(y=200),
    swap_text(180, 226, ["both on 7", "slow 1, fast 9", "slow 9, fast off the end", "fast ran out: no loop ✓"],
              [0.4, e_steps[0] + 0.5, e_steps[1] + 0.5, e_ran], fs=15, final_fill=LIME),
    caption("No loop: the end was reachable.", e_ran + 1.2, y=272, color=MUT),
])

# ---------- Code: must match solution.py has_cycle exactly ----------
CD = "One loop, two speeds."
c_both = at(CD, "Both", 1, 3.0)
c_while = at(CD, "loop", 2, 6.0)
c_move = at(CD, "Move", 1, 9.0)
c_same = at(CD, "same", 1, 12.0)
c_ends = at(CD, "ends", 1, 16.0)
code_lines = [
    (0, [("def ", K), ("has_cycle(head):", W)]),
    (1, [("slow = fast = head", W)]),
    (1, [("while ", K), ("fast ", W), ("and ", K), ("fast.next:", W)]),
    (2, [("slow = slow.next", W)]),
    (2, [("fast = fast.next.next", W)]),
    (2, [("if ", K), ("slow ", W), ("is ", K), ("fast:", W)]),
    (3, [("return ", K), ("True", W)]),
    (1, [("return ", K), ("False", W)]),
]
CY0, LH = 20, 22


def bar(i, j, t_in, t_out=None):
    y = CY0 + 44 + i * LH - 15
    el = f'<rect class="fade" style="--d:{t_in:.2f}s" x="14" y="{y}" width="332" height="{(j - i + 1) * LH - 1}" rx="4" fill="{MID}"/>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out:.2f}s">{el}</g>'
    return el


bars = [bar(1, 1, c_both, c_while - 0.05), bar(2, 2, c_while, c_move - 0.05), bar(3, 4, c_move, c_same - 0.05),
        bar(5, 6, c_same, c_ends - 0.05), bar(7, 7, c_ends)]
figs["Code"] = code_window(code_lines, y0=CY0, under=bars) + "\n" + caption("is: the very same node, not an equal value.", 2.2, y=262, color=MUT)

# ---------- The cost: memory bars at n = 10,000 ----------
CS = "Two pointers, and no step limit."
k_after = at(CS, "Slow", 1, 3.0)
k_gap = at(CS, "gap", 1, 8.0)
k_within = at(CS, "within", 1, 11.5)
k_set = at(CS, "set", 1, 15.0)
figs["Cost"] = "\n".join([
    txt(180, 26, "extra memory, 10,000 nodes", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 58, "set of seen nodes", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="66" width="328" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 108, "10,000 entries", 13, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.2),
    txt(16, 136, "step counter", 13, MUT, anchor="start", cls="fade", d=1.4),
    f'<rect class="grow" style="--d:1.5s" x="16" y="144" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 161, "1 counter", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=1.7),
    txt(16, 190, "fast and slow", 13, MUT, anchor="start", cls="fade", d=k_set),
    f'<rect class="grow" style="--d:{k_set + 0.1:.2f}s" x="16" y="198" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 215, "2 pointers", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=k_set + 0.4),
    f'<g class="up" style="--d:{k_within - 0.4:.2f}s"><rect x="8" y="232" width="344" height="54" rx="12" fill="{P}"/>'
    f'<text x="180" y="254" text-anchor="middle" font-size="13" fill="{LW}">steps on a loop: the counter always takes 10,001</text>'
    f'<text x="180" y="274" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">the two walkers meet within n steps</text></g>',
])

# ---------- Watch out: two bugs ----------
WO = "Move first, then compare."
w_cmp = at(WO, "Compare", 2, 5.0)
w_test = at(WO, "Also", 1, 11.0)
w_fix = at(WO, "last", 1, 17.0)
bad1 = code_window([
    (0, [("slow = fast = head", W)]),
    (0, [("if ", K), ("slow ", W), ("is ", K), ("fast:", W)]),
    (1, [("return ", K), ("True", CORAL)]),
], y0=10, h=104, d0=0.3, w=344)
bad2 = code_window([
    (0, [("while ", K), ("fast:", W)]),
    (1, [("fast = fast.next.next", CORAL)]),
], y0=122, h=80, d0=0.3, w=344)
figs["WatchOut"] = "\n".join([
    f'<g class="up" style="--d:{w_cmp - 0.3:.2f}s">{bad1}'
    f'<text x="338" y="38" text-anchor="end" font-size="13" font-weight="600" fill="{CORAL}">✗ always true</text></g>',
    f'<g class="up" style="--d:{w_test - 0.3:.2f}s">{bad2}'
    f'<text x="338" y="150" text-anchor="end" font-size="13" font-weight="600" fill="{CORAL}">✗ crashes on the last node</text></g>',
    f'<g class="pop" style="--d:{w_fix + 0.8:.2f}s"><rect x="8" y="216" width="344" height="62" rx="12" fill="{LIME}"/>'
    f'<text x="180" y="240" text-anchor="middle" font-size="13" fill="{G}">while fast and fast.next:</text>'
    f'<text x="180" y="262" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">move, then compare</text></g>',
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
