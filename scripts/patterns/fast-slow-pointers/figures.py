"""Generate the fast-slow-pointers short's figures (inner SVG only, no braces)."""
import math, os, sys

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NR, RS, RF = 16, 21, 25  # node radius, slow ring, fast ring


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", code=False):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    c = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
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


# ---------- the linked list drawings ----------
LOOP_C = (238, 130)
LR = 76
POS = {"A": (34, 130), "B": (98, 130)}
for k, name in enumerate("CDEFG"):
    a = math.radians(180 - 72 * k)
    POS[name] = (round(LOOP_C[0] + LR * math.cos(a), 1), round(LOOP_C[1] - LR * math.sin(a), 1))
NEXT = {"A": "B", "B": "C", "C": "D", "D": "E", "E": "F", "F": "G", "G": "C"}

ROW = {name: (22 + 44 * i, 120) for i, name in enumerate("ABCDEFG")}  # straight list, no loop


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


def node(x, y, name, fill=P, ink=LW, cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><circle cx="{x:g}" cy="{y:g}" r="{NR}" fill="{fill}" stroke="{MID}" stroke-width="2"/>'
            f'<text x="{x:g}" y="{y + 5:g}" text-anchor="middle" font-size="15" font-weight="600" fill="{ink}">{name}</text></g>')


def loop_graph(head_label=True):
    out = [arrow(POS[a], POS[b]) for a, b in NEXT.items()]
    out += [node(*POS[n], n) for n in "ABCDEFG"]
    if head_label:
        out.append(txt(POS["A"][0], 168, "head", 13, MUT))
    return "\n".join(out)


def row_graph(names="ABCDEFG", pos=ROW, end=True):
    out = [arrow(pos[a], pos[b]) for a, b in zip(names, names[1:])]
    out += [node(*pos[n], n) for n in names]
    if end:
        gx, gy = pos[names[-1]]
        out.append(f'<path d="M{gx + NR + 2} {gy} H{gx + NR + 10}" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>')
        out.append(txt(gx + NR + 28, gy + 5, "None", 12, MUT, extra=' class="code"'))
    out.append(txt(pos[names[0]][0], pos[names[0]][1] + 38, "head", 13, MUT))
    return "\n".join(out)


def ring(x, y, kind):
    r, c = (RS, LW) if kind == "slow" else (RF, LIME)
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{c}" stroke-width="3"/>'


def ring_walk(kind, names, times, pos=POS):
    path = [pos[n] for n in names]
    return walk(ring(*path[-1], kind), path, times)


def legend(y=20, d=0.2, x=16):
    return (f'<g class="fade" style="--d:{d:.2f}s"><circle cx="{x + 7}" cy="{y - 4}" r="6" fill="none" stroke="{LW}" stroke-width="3"/>'
            f'<text x="{x + 20}" y="{y}" font-size="13" font-weight="600" fill="{LW}">slow</text>'
            f'<circle cx="{x + 74}" cy="{y - 4}" r="7" fill="none" stroke="{LIME}" stroke-width="3"/>'
            f'<text x="{x + 88}" y="{y}" font-size="13" font-weight="600" fill="{LIME}">fast</text></g>')


def panel(y=246, h=40, d=0.3, x=30, w=300):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def hit(name, d, pos=POS, color=LIME):
    x, y = pos[name]
    return node(x, y, name, color, G, cls="pop", d=d)


def fast_times(step_times, gap=0.45):
    """Fast makes two hops per step: one at the step time, one right after."""
    return [t + k * gap for t in step_times for k in (0, 1)]


HOP = 0.45
figs = {}

# ---------- Cover: slow and fast in the loop ----------
figs["Cover"] = "\n".join([
    loop_graph(),
    legend(),
    f'<g class="pop" style="--d:.6s">{ring(*POS["D"], "slow")}</g>',
    f'<g class="pop" style="--d:.9s">{ring(*POS["G"], "fast")}</g>',
    caption("Fast catches slow inside the loop.", 1.3, y=272),
])

# ---------- The question: a lone walker goes round and round ----------
Q_T0 = 7.6   # walker starts on "You start at the first node" (7.2-8.5s)
Q_DT = 0.55
q_path = list("ABCDEFGCDEFGCD")
q_times = [Q_T0 + Q_DT * k for k in range(len(q_path) - 1)]
figs["TheQuestion"] = "\n".join([
    loop_graph(),
    f'<g class="fade" style="--d:.3s">{walk(ring(*POS[q_path[-1]], "slow"), [POS[n] for n in q_path], q_times)}</g>',
    txt(270, 24, "steps", 13, MUT, anchor="end", cls="fade", d=0.3),
    swap_text(300, 24, [str(k) for k in range(len(q_path))], [0.3] + [t + 0.2 for t in q_times], fs=15, fill=LW, code=True),
    arrow(POS["G"], POS["C"], color=CORAL, w=3, cls="fade", d=10.4),  # "points back" 10.4s
    caption("Walking alone, you can't tell.", 14.6, y=272),  # "long list" 14.6s
])

# ---------- The obvious way: a set of seen nodes ----------
S_T0 = 3.0   # "Walk the chain" 2.7s; C is reached again on "already in the set" (6.7s)
S_DT = 0.55
s_path = list("ABCDEFGC")
s_times = [S_T0 + S_DT * k for k in range(len(s_path) - 1)]   # arrival at s_path[k + 1]
arrive = [S_T0 - 0.4] + s_times
chips = [txt(16, 262, "seen", 13, MUT, anchor="start", cls="fade", d=0.3)]
for k, n in enumerate("ABCDEFG"):
    x = 60 + k * 40
    chips.append(f'<g class="pop" style="--d:{arrive[k] + 0.45:.2f}s"><rect x="{x}" y="242" width="34" height="30" rx="6" fill="{LW}"/>'
                 f'<text x="{x + 17}" y="263" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">{n}</text></g>')
t_again = arrive[-1] + 0.5   # the walker lands back on C (hop takes 0.45s)
chips.append(f'<g class="pop" style="--d:{t_again:.2f}s"><rect x="140" y="242" width="34" height="30" rx="6" fill="{LIME}"/>'
             f'<text x="157" y="263" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">C</text></g>')
figs["SeenSet"] = "\n".join([
    loop_graph(head_label=False),
    f'<g class="fade" style="--d:{S_T0 - 0.5:.2f}s">{walk(ring(*POS["C"], "slow"), [POS[n] for n in s_path], s_times)}</g>',
    *chips,
    hit("C", t_again),
    txt(180, 24, "C is in the set already: loop ✓", 15, LIME, extra=' font-weight="600"', cls="fade", d=t_again + 0.3),
    txt(344, 296, "one entry per node", 13, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=10.3),  # "grows with the list" 10.3s
])

# ---------- Think first: road and track ----------
R_T0 = 3.2   # "On a straight road" 3.0s; fast arrives on "reaches the end" 5.2s
T_T0 = 7.8   # "On a circular track" 7.0s; fast catches up on "catches" 10.1s
road = [f'<rect x="8" y="10" width="344" height="104" rx="12" fill="{P}"/>',
        txt(22, 32, "straight road", 13, MUT, anchor="start"),
        f'<path d="M30 76 H318" stroke="{MID}" stroke-width="6" stroke-linecap="round"/>',
        f'<path d="M326 52 V92 M326 52 h18 l-5 6 l5 6 h-18" stroke="{LW}" stroke-width="2" fill="{MID}"/>']
rs_path = [(30 + 48 * k, 76) for k in range(4)]
rf_path = [(30 + 48 * k, 76) for k in range(7)]
rs_t = [R_T0 + 0.6 * k for k in range(3)]
rf_t = fast_times(rs_t, 0.3)
road.append(walk(f'<circle cx="{rs_path[-1][0]}" cy="76" r="7" fill="{LW}"/>', rs_path, rs_t))
road.append(walk(f'<circle cx="{rf_path[-1][0]}" cy="76" r="12" fill="none" stroke="{LIME}" stroke-width="3"/>', rf_path, rf_t))
road.append(txt(338, 32, "fast reaches the end", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=rf_t[-1] + 0.4))
TC, TR = (110, 196), 58
tp = [(round(TC[0] + TR * math.cos(math.radians(90 - 45 * k)), 1), round(TC[1] - TR * math.sin(math.radians(90 - 45 * k)), 1)) for k in range(16)]
track = [f'<rect x="8" y="124" width="344" height="144" rx="12" fill="{P}"/>',
         txt(200, 160, "circular track", 13, MUT, anchor="start"),
         f'<circle cx="{TC[0]}" cy="{TC[1]}" r="{TR}" fill="none" stroke="{MID}" stroke-width="6"/>']
# slow starts 3 points ahead; fast starts at the top. They meet after 3 steps.
ts_t = [T_T0 + 0.7 * k for k in range(3)]
tf_t = fast_times(ts_t, 0.35)
ts_path = [tp[(3 + k) % 8] for k in range(4)]
tf_path = [tp[k % 8] for k in range(7)]
track.append(walk(f'<circle cx="{ts_path[-1][0]}" cy="{ts_path[-1][1]}" r="7" fill="{LW}"/>', ts_path, ts_t))
track.append(walk(f'<circle cx="{tf_path[-1][0]}" cy="{tf_path[-1][1]}" r="12" fill="none" stroke="{LIME}" stroke-width="3"/>', tf_path, tf_t))
track.append(txt(200, 196, "fast catches up", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=tf_t[-1] + 0.4))
track.append(txt(200, 220, "from behind", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=tf_t[-1] + 0.4))
figs["Runners"] = "\n".join(road + track + [
    f'<g class="fade" style="--d:.3s"><circle cx="24" cy="287" r="6" fill="{LW}"/></g>',
    txt(36, 291, "slow", 13, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.3),
    f'<g class="fade" style="--d:.3s"><circle cx="90" cy="287" r="7" fill="none" stroke="{LIME}" stroke-width="3"/></g>',
    txt(102, 291, "fast", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=0.3),
    txt(344, 291, "a loop is a track", 13, LW, anchor="end", extra=' font-weight="600"', cls="fade", d=12.6),  # "A loop in a list is a track" 12.5s
])

# ---------- The idea: one step and two steps ----------
I_T = [6.1, 10.1]   # step 1: slow on "follows one arrow" 6.1s; step 2 on "This is Floyd's method" 10.1s
I_F = [7.2, 7.65, 10.1, 10.55]   # fast's hops: step 1 on "fast follows two" 7.2s
figs["OneAndTwo"] = "\n".join([
    loop_graph(),
    legend(),
    ring_walk("slow", "ABC", I_T),
    ring_walk("fast", "ABCDE", I_F),
    txt(268, 24, "step", 13, MUT, anchor="end", cls="fade", d=0.3),
    swap_text(282, 24, ["0", "1", "2"], [0.3, I_T[0], I_T[1]], fs=15, fill=LW, code=True),
    panel(),
    swap_text(180, 272, ["both start at the head", "slow +1 to B, fast +2 to C", "compare: different nodes", "slow +1 to C, fast +2 to E"],
              [0.4, 7.9, 8.9, 10.6], fs=15),  # "compare them" 8.9s
])

# ---------- No loop: fast falls off the end ----------
N_T = [5.0, 5.8, 6.6]   # "After three steps, fast is on the last node" 5.4-7.6s
n_end = 8.3             # "with nothing after it" 8.1s
figs["NoLoop"] = "\n".join([
    row_graph(),
    legend(y=24),
    ring_walk("slow", "ABCD", N_T, ROW),
    walk(ring(*ROW["G"], "fast"), [ROW[n] for n in "ABCDEFG"], fast_times(N_T, 0.3)),
    f'<g class="pop" style="--d:{n_end:.2f}s"><path d="M{ROW["G"][0] + NR + 2} 120 H{ROW["G"][0] + NR + 10}" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/></g>',
    txt(ROW["G"][0], 182, "nothing after G", 13, CORAL, extra=' font-weight="600"', cls="fade", d=n_end),
    panel(y=200),
    swap_text(180, 226, ["step 1: B and C", "step 2: C and E", "step 3: D and G", "fast hit the end: no loop ✓"],
              [N_T[0] + 0.1, N_T[1] + 0.1, N_T[2] + 0.1, 12.0], fs=15, final_fill=LIME),
    caption("Notice where slow stopped.", 13.4, y=272, color=MUT),
    txt(ROW["D"][0], 158, "slow", 13, LW, extra=' font-weight="600"', cls="pop", d=14.0),
])

# ---------- The walk: five steps, the hare laps the tortoise ----------
W_T = [3.02, 5.55, 7.03, 8.53, 12.38]   # on each spoken "Step one" ... "Step five"
w_meet = 13.6                          # "both land on F" 13.5s
w_texts = ["slow B, fast C", "slow C, fast E", "slow D, fast G", "slow E, fast D", "both on F: loop ✓"]
figs["Trace"] = "\n".join([
    loop_graph(),
    legend(),
    ring_walk("slow", "ABCDEF", W_T),
    ring_walk("fast", "ABCDEFGCDEF", fast_times(W_T)),
    hit("F", w_meet),
    txt(306, 24, "step", 13, MUT, anchor="end", cls="fade", d=0.3),
    swap_text(320, 24, [str(k) for k in range(6)], [0.3] + W_T, fs=15, fill=LW, code=True),
    panel(),
    swap_text(180, 272, ["both at the head"] + w_texts[:4] + [w_texts[4]],
              [0.4] + [t + 0.5 for t in W_T[:4]] + [w_meet], fs=15, final_fill=LIME),
])

# ---------- Why it works: the gap shrinks ----------
GAP_T = [6.5, 8.0, 12.63, 13.3]   # gap 3 on "three nodes" 6.8s; step 1 on "Each step" 7.9s; steps 2 and 3 land on "One." 13.12, "Zero." 13.80
GAP_IN = [6.5, 8.5, 13.13, 13.8]   # each gap path shows until the next one replaces it
gap_states = [("C", "E", "EFGC"), ("D", "G", "GCD"), ("E", "D", "DE"), ("F", "F", "")]
gp = [loop_graph()]
for k, (s, f, edges) in enumerate(gap_states):
    if not edges:
        continue
    t_in = GAP_IN[k]
    segs = "".join(arrow(POS[a], POS[b], color=CORAL, w=5) for a, b in zip(edges, edges[1:]))
    el = f'<g class="fade" style="--d:{t_in:.2f}s">{segs}</g>'
    gp.append(f'<g class="out" style="--d:{GAP_IN[k + 1]:.2f}s">{el}</g>')
gp += [legend(),
       ring_walk("slow", "CDEF", GAP_T[1:]),
       walk(ring(*POS["F"], "fast"), [POS[n] for n in "EFGCDEF"], fast_times(GAP_T[1:], 0.25)),
       hit("F", GAP_T[-1] + 0.6),
       panel(),
       swap_text(180, 272, ["fast is 3 behind slow", "gap 2", "gap 1", "gap 0: they meet ✓"],
                 [GAP_IN[0], GAP_IN[1], GAP_IN[2], GAP_IN[3] + 0.1], fs=15, final_fill=LIME)]
figs["Gap"] = "\n".join(gp)

# ---------- The cost: memory bars at n = 100,000 ----------
figs["Cost"] = "\n".join([
    txt(180, 28, "extra memory for n = 100,000 nodes", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 64, "set of seen nodes", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="72" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 118, "100,000 entries", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.2),
    txt(16, 150, "fast and slow", 13, MUT, anchor="start", cls="fade", d=1.4),
    f'<rect class="grow" style="--d:1.5s" x="16" y="158" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 176, "2 pointers", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=1.7),
    f'<g class="up" style="--d:2.1s"><rect x="16" y="200" width="328" height="44" rx="10" fill="{P}"/>'
    f'<text x="180" y="227" text-anchor="middle" font-size="14" fill="{LW}">steps: both about n, slow at most n</text></g>',
    caption("Memory bars drawn to scale.", 2.6, y=280, color=MUT),
])

# ---------- Code. Must match fast_slow.py exactly. ----------
K, W = LIME, LW
figs["CodeCycle"] = code_window([
    (0, [("def ", K), ("has_cycle(head):", W)]),
    (1, [("slow = fast = head", W)]),
    (1, [("while ", K), ("fast ", W), ("and ", K), ("fast.next:", W)]),
    (2, [("slow = slow.next", LIME)]),
    (2, [("fast = fast.next.next", LIME)]),
    (2, [("if ", K), ("slow ", W), ("is ", K), ("fast:", W)]),
    (3, [("return ", K), ("True", W)]),
    (1, [("return ", K), ("False", W)]),
], y0=20, hl=(3, 4)) + "\n" + caption("is: the very same node, not equal values.", 2.2, y=262, color=MUT)

figs["CodeMiddle"] = code_window([
    (0, [("def ", K), ("middle(head):", W)]),
    (1, [("slow = fast = head", W)]),
    (1, [("while ", K), ("fast ", W), ("and ", K), ("fast.next:", W)]),
    (2, [("slow = slow.next", LIME)]),
    (2, [("fast = fast.next.next", LIME)]),
    (1, [("return ", K), ("slow", W)]),
], y0=30, hl=(5,)) + "\n" + caption("No length, no second pass.", 2.0, y=250)

# ---------- A second shape: the middle ----------
M_T = [5.6, 6.6, 7.6]   # "when fast has crossed the whole list, slow has crossed half" 5.5-8.6s
m_end = 12.1            # "slow stands on D" 12.0s
EV = {name: (90 + 36 * i, 248) for i, name in enumerate("ABCDEF")}
even = [txt(180, 222, "even count: the second middle", 13, MUT)]
even += [arrow(EV[a], EV[b], r=13) for a, b in zip("ABCDEF", "BCDEF")]
for n in "ABCDEF":
    x, y = EV[n]
    fill, ink = (LIME, G) if n == "D" else (P, LW)
    even.append(f'<circle cx="{x}" cy="{y}" r="13" fill="{fill}" stroke="{MID}" stroke-width="2"/>'
                f'<text x="{x}" y="{y + 5}" text-anchor="middle" font-size="13" font-weight="600" fill="{ink}">{n}</text>')
figs["Middle"] = "\n".join([
    row_graph(),
    legend(y=24),
    ring_walk("slow", "ABCD", M_T, ROW),
    walk(ring(*ROW["G"], "fast"), [ROW[n] for n in "ABCDEFG"], fast_times(M_T, 0.3)),
    hit("D", m_end, ROW),
    f'<g class="fade" style="--d:{m_end + 0.4:.2f}s"><path d="M{ROW["A"][0] - 12} 168 V174 H{ROW["C"][0] + 12} V168" stroke="{MUT}" stroke-width="2" fill="none"/>'
    f'<path d="M{ROW["E"][0] - 12} 168 V174 H{ROW["G"][0] + 12} V168" stroke="{MUT}" stroke-width="2" fill="none"/>'
    f'<text x="{ROW["B"][0]}" y="192" text-anchor="middle" font-size="13" fill="{MUT}">3 nodes</text>'
    f'<text x="{ROW["F"][0]}" y="192" text-anchor="middle" font-size="13" fill="{MUT}">3 nodes</text></g>',
    f'<g class="up" style="--d:12.90s">' + "\n".join(even) + "</g>",  # "With an even count" 12.6s
    caption("Slow is in the middle.", m_end + 0.5, y=286),
])

# ---------- Going further: where the loop starts ----------
L_BACK = 4.0            # "move slow back to the head" 3.7s
L_T = [6.0, 7.0]        # "step both one node at a time" 5.5-6.9s
l_meet = 8.0            # "They meet again" 7.7s
figs["LoopStart"] = "\n".join([
    loop_graph(),
    legend(),
    walk(ring(*POS["C"], "slow"), [POS["F"], POS["A"], POS["B"], POS["C"]], [L_BACK] + L_T),
    ring_walk("fast", "FGC", L_T),
    hit("C", l_meet),
    panel(),
    swap_text(180, 272, ["they met on F", "slow goes back to the head", "one step each: B and G", "both on C: the loop starts here ✓"],
              [0.3, L_BACK, L_T[0] + 0.1, 8.8], fs=14, final_fill=LIME),
])

# ---------- Where it shows up ----------
def vpanel(y, title, body, d, h=82):
    return (f'<g class="up" style="--d:{d}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')

def mini(x, y, s, fill=LW, ink=G, r=12):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'
            f'<text x="{x}" y="{y + 5}" text-anchor="middle" font-size="13" font-weight="600" fill="{ink}">{s}</text>')

pal = "RADAR"
pal_body = "".join(mini(36 + 38 * i, 56, c, LIME if i == 2 else LW) for i, c in enumerate(pal))
pal_body += f'<text x="224" y="61" font-size="13" fill="{MUT}">middle, then</text><text x="224" y="77" font-size="13" fill="{MUT}">compare halves</text>'
ls_body = "".join(mini(36 + 38 * i, 146, c, LIME if c == "C" else LW) for i, c in enumerate("ABCDE"))
ls_body += f'<path d="M{36 + 38 * 4} 160 v8 H{36 + 38 * 2} v-6" stroke="{MUT}" stroke-width="2" fill="none"/>'
ls_body += f'<text x="224" y="151" font-size="13" fill="{MUT}">add the</text><text x="224" y="167" font-size="13" fill="{MUT}">second walk</text>'
seq = ["4", "9", "2", "7", "2"]
sq_body = ""
for i, s in enumerate(seq):
    x = 36 + 46 * i
    sq_body += f'<text x="{x}" y="243" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{LIME if s == "2" else LW}">{s}</text>'
    if i < len(seq) - 1:
        sq_body += f'<text x="{x + 23}" y="243" text-anchor="middle" font-size="14" fill="{MUT}">→</text>'
sq_body += f'<text x="260" y="243" font-size="13" fill="{MUT}">repeats</text>'
figs["Variants"] = "\n".join([
    vpanel(4, "Reads the same both ways?", pal_body, 0.2),
    vpanel(96, "Where does the loop begin?", ls_body, 0.9),
    vpanel(188, "Any chain where each value gives the next", sq_body, 1.6),
])

# ---------- Spot it ----------
items = ["A linked list, or next values", "A loop or repeat to detect", "The middle in one pass", "Little extra memory allowed"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 50
    sp.append(f'<g class="up" style="--d:{0.2 + 0.35 * k:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:1.8s"><rect x="8" y="222" width="344" height="58" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="246" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="268" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">What if one pointer moves twice as fast?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
