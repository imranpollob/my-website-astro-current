"""Generate the linked-list-reversal short's figures (inner SVG only, no braces)."""
import os, sys

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
VALS = [3, 7, 2, 9, 5]
X = [26, 78, 130, 182, 234, 286, 336]   # slot 0: None or dummy, slots 1 to 5: nodes, slot 6: None
Y = 120
NR = 15


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def cls_g(inner, cls, d):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def ring(x, y, r=21, color=LIME, w=3):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/>'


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


def slot_walk(inner, slots, times, y=Y):
    return walk(inner, [(X[s], y) for s in slots], times)


def panel(y=238, h=40, d=0.3, x=24, w=312):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


# ---------- list pieces ----------
def node(x, y, v, fill=LW, ink=G, r=NR, fs=14, cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def none_txt(x, y=Y, cls="", d=None, color=MUT):
    return txt(x, y + 4, "None", 12, color, extra=' class="code"' if not cls else "", cls=(cls + " code") if cls else "", d=d)


def harrow(x0, x1, y, color=MUT, w=2.5):
    s = 1 if x1 > x0 else -1
    bx = x1 - s * 7
    return (f'<path d="M{x0:g} {y:g} H{bx:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
            f'<path d="M{x1:g} {y:g} L{bx:g} {y - 5:g} L{bx:g} {y + 5:g} z" fill="{color}"/>')


def link(a, b, color=MUT, y=Y, xs=X, r=NR):
    """Arrow from slot a to slot b, edge to edge."""
    s = 1 if xs[b] > xs[a] else -1
    return harrow(xs[a] + s * (r + 3), xs[b] - s * (r + 3), y, color)


def up_ptr(x, label, color=LW, y=Y, r=NR):
    tip = y - r - 4
    return (f'<path d="M{x:g} {tip} l-7 -11 h14 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{tip - 17}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def dn_ptr(x, label, color=LIME, y=Y, r=NR):
    tip = y + r + 4
    return (f'<path d="M{x:g} {tip} l-7 11 h14 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{tip + 28}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def flip(k, t, to=None):
    """Slot k's forward arrow fades out at t, and its reversed arrow pops in, in lime."""
    to = k - 1 if to is None else to
    return cls_g(cls_g(link(k, k + 1), "fade", 0), "out", t) + "\n" + cls_g(link(k, to, LIME), "pop", t + 0.2)


def base_row(y=Y, left_none=True, right_none=True, arrows=True, vals=VALS):
    out = []
    if arrows:
        out += [link(k, k + 1, y=y) for k in range(1, 5 + (1 if right_none else 0))]
    out += [node(X[k + 1], y, v) for k, v in enumerate(vals)]
    if left_none:
        out.append(none_txt(X[0], y))
    if right_none:
        out.append(none_txt(X[6], y))
    return "\n".join(out)


K, W = LIME, LW
figs = {}

# ---------- Cover: halfway through the walk ----------
figs["Cover"] = "\n".join([
    link(1, 0, LIME), link(2, 1, LIME), link(3, 2, LIME), link(4, 5), link(5, 6),
    *[node(X[k + 1], Y, v) for k, v in enumerate(VALS)],
    none_txt(X[0]), none_txt(X[6]),
    cls_g(up_ptr(X[3], "prev"), "pop", 0.4),
    cls_g(up_ptr(X[5], "next", MUT), "pop", 0.6),
    cls_g(dn_ptr(X[4], "curr"), "pop", 0.8),
    bold(X[2], 206, "flipped", 13, LIME, cls="fade", d=1.0),
    bold(X[5] - 10, 206, "not yet", 13, MUT, cls="fade", d=1.0),
    caption("Flip one arrow at a time.", 1.3, y=262),
])

# ---------- The problem: walk forward only; the goal ----------
QY, GY = 96, 214
q_walk_t = [7.5 + 0.22 * k for k in range(5)]   # "so you can only walk forward" 7.28-8.6
figs["TheQuestion"] = "\n".join([
    base_row(QY, left_none=False),
    bold(X[1], QY - 34, "value", 13, MUT, cls="fade", d=5.2),          # "holds a value" 5.2s
    bold((X[1] + X[2]) / 2 + 6, QY - 16, "next", 13, MUT, cls="fade", d=6.0),  # "an arrow to the next" 6.0s
    cls_g(walk(ring(X[6], QY), [(X[s], QY) for s in range(1, 7)], q_walk_t), "fade", 7.3),
    bold(X[4], QY + 44, "forward only →", 13, LIME, cls="fade", d=8.4),
    bold(X[1], QY + 44, "head", 13, LW, cls="pop", d=9.5),              # "starts at three" 9.7s
    txt(16, GY - 34, "goal", 13, MUT, anchor="start", cls="fade", d=11.0),
    *[cls_g(link(k, k + 1, LIME if k < 5 else MUT, y=GY), "fade", t + 0.25)
      for k, t in zip(range(1, 6), [11.71, 12.22, 12.66, 13.14, 13.54])],
    *[node(X[k + 1], GY, v, cls="pop", d=t) for k, (v, t) in enumerate(zip([5, 9, 2, 7, 3], [11.71, 12.22, 12.66, 13.14, 13.54]))],
    none_txt(X[6], GY, cls="fade", d=13.8),
    caption("Same nodes. No new list.", 14.6, y=282),
])

# ---------- The obvious way: push every node, pop them into a new chain ----------
SY = 44                                   # original row
TX = 48                                   # stack tube centre
TUBE = [217 - 30 * k for k in range(5)]   # stack slot centres, bottom up
RX = [130 + 44 * k for k in range(5)]     # rebuilt row x
RY = 168
push_t = [3.7 + 0.42 * k for k in range(5)]   # "Walk the list and push every node onto a stack" 3.25-5.5
pop_t = [6.3 + 0.4 * k for k in range(5)]     # "Then pop them off and link them in that order" 6.05-8.2
st = []
for k in range(5):   # the original arrows vanish as each node leaves
    st.append(cls_g(cls_g(link(k + 1, k + 2, y=SY), "fade", 0), "out", push_t[k]))
st.append(cls_g(cls_g(none_txt(X[6], SY), "fade", 0), "out", push_t[4] + 0.3))
st.append(f'<path d="M{TX - 22} 80 V236 H{TX + 22} V80" stroke="{LW}" stroke-width="2.5" fill="none" stroke-linejoin="round"/>')
st += [f'<circle cx="{TX}" cy="{y}" r="13" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="3 3"/>' for y in TUBE]
st.append(txt(TX, 256, "stack", 13, MUT))
st.append(txt(RX[0] - 22, RY - 34, "popped, in order", 13, MUT, anchor="start", cls="fade", d=pop_t[0]))
for k, v in enumerate(VALS):
    j = 4 - k   # popped j-th: last in, first out
    path = [(X[k + 1], SY), (TX, TUBE[k]), (RX[j], RY)]
    st.append(walk(node(RX[j], RY, v, r=13, fs=14), path, [push_t[k], pop_t[j]]))
for j in range(4):
    st.append(cls_g(harrow(RX[j] + 16, RX[j + 1] - 16, RY, LIME), "fade", pop_t[j + 1] + 0.4))
st.append(cls_g(txt(RX[4] + 22, RY + 4, "None", 12, MUT, anchor="start", extra=' class="code"'), "fade", pop_t[4] + 0.45))
st.append(bold(RX[2], RY + 42, "last in, first out ✓", 14, LIME, cls="fade", d=10.0))        # "comes out first" 10.0s
st += [f'<circle class="fade" style="--d:13.2s" cx="{TX}" cy="{y}" r="13" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="3 3"/>' for y in TUBE]
st.append(bold(TX + 30, 96, "5 entries", 13, CORAL, anchor="start", cls="fade", d=13.5))     # "holds every node" 13.5s
st.append(caption("100,000 nodes: 100,000 entries", 15.6, y=286, color=CORAL))              # "A hundred thousand" 15.2s
figs["StackWay"] = "\n".join(s for s in st if s)

# ---------- Think first: turn the arrows around, and see what breaks ----------
F_ALL, F_BACK = 5.6, 8.9      # "If every arrow pointed back" 4.9-6.6; "But watch" 8.7
F_FLIP, F_LOST = 10.3, 11.5   # "Point three back at nothing" 9.7-10.6; "seven is cut off" 11.3-12.0
ft = [*[node(X[k + 1], Y, v) for k, v in enumerate(VALS)], none_txt(X[0]), none_txt(X[6])]
for k in range(1, 6):
    d = F_ALL + 0.12 * (k - 1)
    fwd = link(k, k + 1)
    ft.append(cls_g(cls_g(fwd, "fade", 0), "out", d))                                   # forward, then gone
    ft.append(cls_g(cls_g(link(k, k - 1, LIME), "pop", d + 0.2), "out", F_BACK))        # the preview
    if k > 1:
        ft.append(cls_g(fwd, "fade", F_BACK + 0.2 + 0.08 * k))                           # back to the start
ft.append(cls_g(cls_g(link(1, 2), "fade", F_BACK + 0.2), "out", F_FLIP))
ft.append(cls_g(link(1, 0, LIME), "pop", F_FLIP + 0.2))
ft.append(f'<g class="fade" style="--d:{F_LOST:.2f}s"><rect x="{X[2] - 22}" y="{Y - 24}" width="{X[6] - X[2] + 44}" height="48" rx="24" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="5 4"/></g>')
ft.append(f'<g class="pop" style="--d:{F_LOST + 0.2:.2f}s"><text x="{(X[1] + X[2]) / 2:g}" y="{Y - 30}" text-anchor="middle" font-size="22" font-weight="600" fill="{CORAL}">✗</text></g>')
ft.append(panel(y=200, h=44, d=0.3))
ft.append(swap_text(180, 228, ["every arrow points forward", "all turned back: 5, 9, 2, 7, 3", "but they turn one at a time", "3 now points to None", "nothing leads to 7: lost ✗"],
                    [0.4, F_ALL + 0.5, F_BACK, F_FLIP + 0.1, F_LOST + 0.3], fs=15, final_fill=CORAL))
ft.append(caption("Flip one arrow, lose the rest.", 13.0, y=280, color=CORAL))   # "No arrow leads to it anymore" 12.8
figs["FlipOne"] = "\n".join(s for s in ft if s)

# ---------- The idea: three pointers ----------
tp = [base_row(),
      cls_g(dn_ptr(X[1], "curr"), "pop", 3.7),        # "Current is the node you are fixing" 3.6
      cls_g(up_ptr(X[0], "prev"), "pop", 6.0),        # "Previous" 5.94
      cls_g(up_ptr(X[2], "next", MUT), "pop", 11.7),  # "Next remembers" 11.6
      f'<g class="fade" style="--d:13.6s"><path d="M{X[2] - 14} {Y + 30} V{Y + 36} H{X[6] + 14} V{Y + 30}" stroke="{LIME}" stroke-width="2" fill="none"/>'
      f'<text x="{(X[2] + X[6]) / 2:g}" y="{Y + 56}" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">still reachable through next</text></g>',
      panel(),
      swap_text(180, 264, ["curr: the node being fixed", "prev: behind it, starts at None", "nothing comes before the head", "next: the node ahead"],
                [3.9, 6.2, 9.3, 11.9], fs=15)]
figs["ThreePointers"] = "\n".join(s for s in tp if s)

# ---------- The idea: one step in four moves ----------
O_SAVE, O_FLIP, O_PREV, O_CURR = 4.7, 7.3, 9.6, 11.6   # "after current in next" 4.4-5.1; "point at previous" 7.4-7.7; "to current" 9.8; "to next" 11.8
figs["OneStep"] = "\n".join([
    *[node(X[k + 1], Y, v) for k, v in enumerate(VALS)], none_txt(X[0]), none_txt(X[6]),
    *[link(k, k + 1) for k in range(2, 6)],
    txt(16, 24, "step 1", 13, MUT, anchor="start", cls="fade", d=0.3),
    slot_walk(up_ptr(X[1], "prev"), [0, 1], [O_PREV]),
    slot_walk(dn_ptr(X[2], "curr"), [1, 2], [O_CURR]),
    cls_g(up_ptr(X[2], "next", MUT), "pop", O_SAVE),
    flip(1, O_FLIP),
    panel(y=222, h=56),
    swap_text(180, 258, ["start: prev None, curr 3", "nxt = curr.next", "curr.next = prev", "prev = curr", "curr = nxt", "one arrow flipped ✓"],
              [0.4, 3.7, 6.2, 8.8, 10.8, 12.9], fs=16, code=True, final_fill=LIME),
])

# ---------- The walk: five steps, one arrow each ----------
C = [4.62, 6.08, 7.61, 9.03, 10.47]   # "Three points to none", "Seven points to three", ... "Five points to nine"
w_stop, w_head = 12.3, 15.0           # "current is none" 12.3-12.8; "Previous is on five" 14.66-15.6
tr = [*[node(X[k + 1], Y, v) for k, v in enumerate(VALS)], none_txt(X[0]), none_txt(X[6])]
for k in range(1, 6):
    tr.append(flip(k, C[k - 1] + 0.05))
tr.append(f'<g class="fade" style="--d:{C[0] - 0.4:.2f}s">{slot_walk(up_ptr(X[6], "next", MUT), [2, 3, 4, 5, 6], [c - 0.35 for c in C[1:]])}</g>')
tr.append(slot_walk(up_ptr(X[5], "prev"), [0, 1, 2, 3, 4, 5], [c + 0.6 for c in C]))
tr.append(slot_walk(dn_ptr(X[6], "curr"), [1, 2, 3, 4, 5, 6], [c + 0.85 for c in C]))
tr.append(node(X[5], Y, 5, LIME, G, cls="pop", d=w_head + 0.5))
tr.append(bold(X[5], Y + 74, "new head", 13, LIME, cls="fade", d=w_head + 0.6))
tr.append(txt(300, 24, "step", 13, MUT, anchor="end", cls="fade", d=0.3))
tr.append(swap_text(316, 24, [str(k) for k in range(6)], [0.3] + C, fs=15, code=True))
tr.append(panel())
tr.append(swap_text(180, 264, ["prev None, curr 3", "3 → None", "7 → 3", "2 → 7", "9 → 2", "5 → 9", "curr is None: stop", "prev is on 5, the new head ✓"],
                    [0.4] + [c + 0.1 for c in C] + [w_stop, w_head], fs=15, final_fill=LIME))
figs["Trace"] = "\n".join(tr)

# ---------- Why it works: two lists, one node moves across each step ----------
COL = [84 + 48 * i for i in range(6)]
TY, BY, R2 = 82, 192, 14
T2 = [9.0, 9.95, 10.85, 11.75, 12.6]   # "Each step moves one node" 8.7-12.3; "When the rest is empty" 13.05


def at(row, i):
    return (COL[i], TY if row == "t" else BY)


def arrow_at(i, y, color):
    return harrow(COL[i] + R2 + 3, COL[i + 1] - R2 - 3, y, color)


tl = [bold(16, TY + 5, "curr", 13, LIME, anchor="start", cls="pop", d=6.8),
      cls_g(harrow(50, COL[0] - R2 - 3, TY, LIME), "pop", 6.8),
      txt(COL[0] - 14, TY - 30, "the rest", 13, MUT, anchor="start", cls="fade", d=7.6),
      bold(16, BY + 5, "prev", 13, LW, anchor="start", cls="pop", d=4.9),
      cls_g(harrow(50, COL[0] - R2 - 3, BY, LW), "pop", 4.9),
      txt(COL[0] - 14, BY - 30, "reversed so far", 13, MUT, anchor="start", cls="fade", d=5.7)]
for k, v in enumerate(VALS):
    path = [at("t", i) for i in range(k, -1, -1)] + [at("b", i) for i in range(0, 5 - k)]
    tl.append(walk(node(*path[-1], v, r=R2), path, T2[:k] + T2[k:]))
    # its arrow in the rest (muted), carried left, gone when it moves down
    tpath = [at("t", i) for i in range(k, -1, -1)]
    tl.append(cls_g(cls_g(walk(arrow_at(0, TY, MUT), tpath, T2[:k]), "fade", 0), "out", T2[k]))
    # its arrow in the reversed list (lime), carried right
    bpath = [at("b", i) for i in range(0, 5 - k)]
    tl.append(cls_g(walk(arrow_at(4 - k, BY, LIME), bpath, T2[k + 1:]), "fade", T2[k] + 0.4))
tl.append(walk(none_txt(COL[0], TY), [at("t", i) for i in range(5, -1, -1)], T2))
tl.append(walk(none_txt(COL[5], BY), [at("b", i) for i in range(0, 6)], T2))
tl.append(caption("The rest is empty: all reversed ✓", 13.6, y=272))
figs["TwoLists"] = "\n".join(s for s in tl if s)

# ---------- The cost: memory bars at n = 100,000 ----------
figs["Cost"] = "\n".join([
    f'<g class="up" style="--d:3.0s"><rect x="16" y="8" width="328" height="40" rx="10" fill="{P}"/>'
    f'<text x="180" y="33" text-anchor="middle" font-size="14" fill="{LW}">time: every way visits each node, n steps</text></g>',
    bold(180, 76, "extra memory for n = 100,000 nodes", 14, LW, cls="fade", d=6.4),
    txt(16, 104, "stack of nodes", 13, MUT, anchor="start", cls="fade", d=6.6),
    f'<rect class="grow" style="--d:6.7s" x="16" y="112" width="328" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 152, "100,000 entries", 14, CORAL, anchor="end", cls="fade", d=9.6),
    txt(16, 170, "recursion", 13, MUT, anchor="start", cls="fade", d=10.9),
    f'<rect class="grow" style="--d:11.0s" x="16" y="178" width="328" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 218, "100,000 open calls", 14, CORAL, anchor="end", cls="fade", d=12.6),
    txt(16, 236, "three pointers", 13, MUT, anchor="start", cls="fade", d=14.6),
    f'<rect class="grow" style="--d:14.7s" x="16" y="244" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    bold(28, 261, "3 pointers, any length", 14, LIME, anchor="start", cls="fade", d=15.2),
    txt(344, 290, "bars drawn to scale", 13, MUT, anchor="end", cls="fade", d=16.0),
])


# ---------- Code ----------
def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=None, tags=None):
    """lines: list of (indent_level, [(text, color), ...]). hl: line -> delay. tags: line -> (text, delay)."""
    h = h or (len(lines) * lh + 34)
    hl, tags = hl or {}, tags or {}
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl[i]:.2f}s" x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
        if i in tags:
            s, d = tags[i]
            out.append(txt(342, y, s, 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=d))
    return "\n".join(out)


REV = [
    (0, [("def ", K), ("reverse(head):", W)]),
    (1, [("prev, curr = ", W), ("None", K), (", head", W)]),
    (1, [("while ", K), ("curr:", W)]),
    (2, [("nxt = curr.next", LIME)]),
    (2, [("curr.next = prev", LIME)]),
    (2, [("prev = curr", LIME)]),
    (2, [("curr = nxt", LIME)]),
    (1, [("return ", K), ("prev", W)]),
]
figs["CodeReverse"] = code_window(REV, y0=24, lh=24, hl={3: 6.8, 4: 7.7, 5: 8.6, 6: 8.6},
                                  tags={3: ("save", 6.9), 4: ("flip", 7.75), 5: ("move", 8.65), 6: ("move", 8.9)}) + "\n" + \
    caption("Returns prev, the new head.", 12.0, y=272)

BETWEEN = [
    (0, [("def ", K), ("reverse_between(head, left, right):", W)]),
    (1, [("dummy = Node(0, head)", W)]),
    (1, [("before = dummy", W)]),
    (1, [("for ", K), ("_ ", W), ("in ", K), ("range(left - 1):", W)]),
    (2, [("before = before.next", W)]),
    (1, [("prev, curr = ", W), ("None", K), (", before.next", W)]),
    (1, [("for ", K), ("_ ", W), ("in ", K), ("range(right - left + 1):", W)]),
    (2, [("nxt = curr.next", LIME)]),
    (2, [("curr.next = prev", LIME)]),
    (2, [("prev = curr", LIME)]),
    (2, [("curr = nxt", LIME)]),
    (1, [("before.next.next = curr", W)]),
    (1, [("before.next = prev", W)]),
    (1, [("return ", K), ("dummy.next", W)]),
]
figs["CodeBetween"] = code_window(BETWEEN, y0=6, lh=18, d0=0.2, hl={1: 3.3, 2: 3.3, 7: 9.4, 8: 9.4, 9: 9.4, 10: 9.4, 11: 13.8, 12: 13.8},
                                  tags={1: ("dummy", 3.4), 7: ("same 4", 9.5), 11: ("stitch", 13.9)})

# Check the code cards against the tested file, line by line.
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reversal.py")).read().split("\n")


def shown(lines):
    return ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines]


def block(name):
    i = next(k for k, l in enumerate(src) if l.startswith(f"def {name}("))
    j = i + 1
    while j < len(src) and (src[j] == "" or src[j].startswith(" ")):
        j += 1
    return [l for l in src[i:j] if l.strip()]


assert shown(REV) == block("reverse"), (shown(REV), block("reverse"))
assert shown(BETWEEN) == block("reverse_between"), (shown(BETWEEN), block("reverse_between"))

# ---------- A second shape: reverse positions 2 to 4 ----------
S_BEFORE = 7.6                       # "to the node just in front of the piece" 6.9-7.7
S_CURR = 12.1                        # "starting at seven" 11.7-12.2
SF = [13.25, 14.7, 15.95]            # "Seven points to none" 13.2, "two points to seven" 14.7, "nine points to two" 15.9
SM = [f + 0.75 for f in SF]          # prev and curr step on together


def none_stub(cls="", d=None):
    inner = (f'<path d="M{X[2]} {Y + NR + 3} V{Y + NR + 13}" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'
             f'<path d="M{X[2]} {Y + NR + 20} l-5 -7 h10 z" fill="{LIME}"/>'
             f'<text x="{X[2]}" y="{Y + NR + 36}" text-anchor="middle" class="code" font-size="12" fill="{MUT}">None</text>')
    return cls_g(inner, cls, d) if cls else inner


def sub_base():
    return [node(X[0], Y, 0, MID, MUT), txt(X[0], Y + 36, "dummy", 13, MUT),
            *[node(X[k + 1], Y, v) for k, v in enumerate(VALS)], none_txt(X[6]), link(0, 1)]


sw = sub_base()
sw.append(link(1, 2))
sw.append(f'<g class="fade" style="--d:1.7s"><path d="M{X[2] - 18} 46 V40 H{X[4] + 18} V46" stroke="{LIME}" stroke-width="2" fill="none"/>'
          f'<text x="{X[3]}" y="32" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">piece: positions 2 to 4</text></g>')
sw += [bold(X[k], 64, str(k), 13, MUT, cls="pop", d=3.3 + 0.15 * k) for k in range(1, 6)]   # "Count positions from one" 3.0-4.1
sw.append(link(5, 6))
for i, f in enumerate(SF):
    k = i + 2
    if i == 0:
        sw.append(cls_g(cls_g(link(2, 3), "fade", 0), "out", f + 0.05))
        sw.append(none_stub("pop", f + 0.25))
    else:
        sw.append(flip(k, f + 0.05))
sw.append(f'<g class="fade" style="--d:5.9s">{slot_walk(dn_ptr(X[1], "before", LW), [0, 1], [S_BEFORE])}</g>')   # "a pointer called before" 5.7
sw.append(f'<g class="pop" style="--d:{SM[0]:.2f}s">{slot_walk(up_ptr(X[4], "prev"), [2, 3, 4], SM[1:])}</g>')
sw.append(f'<g class="pop" style="--d:{S_CURR:.2f}s">{slot_walk(up_ptr(X[5], "curr", LIME), [2, 3, 4, 5], SM)}</g>')
sw.append(panel(y=232, h=44))
sw.append(swap_text(180, 260, ["walk before up to the piece", "before stops on 3", "prev None, curr 7", "7 → None", "2 → 7", "9 → 2", "flipped: prev 9, curr 5"],
                    [0.4, S_BEFORE + 0.4, S_CURR + 0.1, SF[0] + 0.1, SF[1] + 0.1, SF[2] + 0.1, SM[2] + 0.5], fs=15, final_fill=LIME))
figs["SubWalk"] = "\n".join(s for s in sw if s)

# ---------- Two stitches ----------
H_75, H_39 = 7.5, 10.8   # "points on to five" 7.5-8.1; "points to nine" 10.8-11.2
RES = 236
reads = [12.79, 13.15, 13.59, 14.04, 14.43]   # "three, nine, two, seven, five"
arc75 = f'M{X[2] + 10} {Y + 12} C{X[2] + 30} {Y + 52} {X[5] - 30} {Y + 52} {X[5] - 9} {Y + 14}'
arc39 = f'M{X[1] + 10} {Y - 12} C{X[1] + 30} {Y - 78} {X[4] - 30} {Y - 78} {X[4] - 9} {Y - 14}'
stl = sub_base() + [
    cls_g(cls_g(link(1, 2), "fade", 0), "out", H_39),
    link(3, 2, LIME), link(4, 3, LIME), link(5, 6),
    cls_g(cls_g(none_stub(), "fade", 0), "out", H_75),
    dn_ptr(X[1], "before", LW),
    up_ptr(X[4], "prev"), up_ptr(X[5], "curr", LIME),
    f'<circle class="pop" style="--d:3.5s" cx="{X[4]}" cy="{Y}" r="20" fill="none" stroke="{LW}" stroke-width="2.5"/>',     # "previous is on nine" 3.5
    f'<circle class="pop" style="--d:4.85s" cx="{X[5]}" cy="{Y}" r="20" fill="none" stroke="{LIME}" stroke-width="2.5"/>',   # "current is on five" 4.84
    f'<path class="draw" style="--d:{H_75:.2f}s" pathLength="1" d="{arc75}" stroke="{LIME}" stroke-width="2.5" fill="none" stroke-linecap="round"/>',
    f'<path class="draw" style="--d:{H_39:.2f}s" pathLength="1" d="{arc39}" stroke="{LIME}" stroke-width="2.5" fill="none" stroke-linecap="round"/>',
    txt(16, RES - 30, "reads", 13, MUT, anchor="start", cls="fade", d=12.3),
]
# arrow heads at the arc ends
stl.append(f'<path class="pop" style="--d:{H_75 + 0.5:.2f}s" d="M{X[5] - 9} {Y + 14} L{X[5] - 19} {Y + 16} L{X[5] - 12} {Y + 24} z" fill="{LIME}"/>')
stl.append(f'<path class="pop" style="--d:{H_39 + 0.5:.2f}s" d="M{X[4] - 9} {Y - 14} L{X[4] - 19} {Y - 16} L{X[4] - 12} {Y - 24} z" fill="{LIME}"/>')
stl.append(bold(X[2] - 4, Y + 62, "7 → 5", 13, LIME, cls="fade", d=H_75 + 0.6))
stl.append(bold(X[2] + 26, 34, "3 → 9", 13, LIME, cls="fade", d=H_39 + 0.6))
for k, (v, t) in enumerate(zip([3, 9, 2, 7, 5], reads)):
    stl.append(node(X[k + 1], RES, v, cls="pop", d=t))
    stl.append(cls_g(link(k + 1, k + 2, LIME if k < 4 else MUT, y=RES), "fade", t + 0.25))
stl.append(none_txt(X[6], RES, cls="fade", d=reads[-1] + 0.3))
stl.append(caption("Same nodes, two new links.", 15.0, y=286))
figs["Stitch"] = "\n".join(s for s in stl if s)


# ---------- Where it shows up ----------
def vpanel(y, h, title, body, d):
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text></g>\n{body}')


VX = [40 + 46 * i for i in range(6)]
KY = 76
KG = [4.9, 5.6]   # "flip each group of three" 4.76-5.9
kp = []
for g in range(2):
    kp.append(f'<g class="fade" style="--d:{KG[g] - 0.3:.2f}s"><path d="M{VX[3 * g] - 14} {KY + 22} V{KY + 28} H{VX[3 * g + 2] + 14} V{KY + 22}" stroke="{MUT}" stroke-width="2" fill="none"/></g>')
for i in range(5):
    kp.append(cls_g(harrow(VX[i] + 16, VX[i + 1] - 16, KY, LIME if i == 2 else MUT), "fade", 6.5 if i == 2 else 3.0))   # "stitch the groups" 6.34
for i, v in enumerate([1, 2, 3, 4, 5, 6]):
    g, j = divmod(i, 3)
    dst = 3 * g + 2 - j
    kp.append(walk(node(VX[dst], KY, v, r=13, fs=13), [(VX[i], KY), (VX[dst], KY)], [KG[g]]))
kp.append(bold(VX[5] + 22, KY + 5, "k = 3", 13, MUT, anchor="start", cls="fade", d=3.8))
kp.append(bold(VX[2] + 23, KY + 44, "stitch", 13, LIME, cls="fade", d=6.5))

PY = 210
PV = [1, 2, 3, 2, 1]
pp = []
for i in range(4):
    if i < 3:
        pp.append(cls_g(harrow(VX[i] + 16, VX[i + 1] - 16, PY, MUT), "fade", 8.2))
    else:
        pp.append(cls_g(cls_g(harrow(VX[i] + 16, VX[i + 1] - 16, PY, MUT), "fade", 8.2), "out", 14.0))
        pp.append(cls_g(harrow(VX[i + 1] - 16, VX[i] + 16, PY, LIME), "pop", 14.2))
pp += [node(VX[i], PY, v, r=13, fs=13, cls="fade", d=8.2) for i, v in enumerate(PV)]
pp.append(cls_g(walk(ring(VX[2], PY, 18, LW, 2.5), [(VX[0], PY), (VX[1], PY), (VX[2], PY)], [11.8, 12.4]), "fade", 11.0))  # "fast and slow" 11.8
pp.append(bold(VX[2], PY - 26, "middle", 13, LW, cls="fade", d=12.9))
pp.append(bold(VX[4] - 23, PY - 24, "flip", 13, LIME, cls="fade", d=14.3))
pp.append(f'<path class="draw" style="--d:15.6s" pathLength="1" d="M{VX[0]} {PY + 16} Q{(VX[0] + VX[4]) / 2} {PY + 52} {VX[4]} {PY + 16}" stroke="{LIME}" stroke-width="2" stroke-dasharray="1" fill="none"/>')
pp.append(f'<path class="draw" style="--d:16.0s" pathLength="1" d="M{VX[1]} {PY + 16} Q{(VX[1] + VX[3]) / 2} {PY + 36} {VX[3]} {PY + 16}" stroke="{LIME}" stroke-width="2" fill="none"/>')
pp.append(bold(VX[5] + 10, PY + 5, "1 = 1 ✓", 13, LIME, anchor="start", cls="fade", d=15.8))
pp.append(bold(VX[5] + 10, PY + 25, "2 = 2 ✓", 13, LIME, anchor="start", cls="fade", d=16.2))
figs["Variants"] = "\n".join([
    vpanel(6, 124, "Reverse every k nodes", "\n".join(kp), 2.9),
    vpanel(140, 152, "Reads the same both ways?", "\n".join(pp), 8.0),
])

# ---------- Spot it ----------
items = [("A linked list to turn around", 3.6), ("All of it, or just a piece", 5.6), ("No extra memory allowed", 7.2)]
sp = []
for k, (it, d) in enumerate(items):
    y = 14 + k * 50
    sp.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:10.0s"><rect x="8" y="174" width="344" height="86" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="198" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="222" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">Which arrow do I flip next,</text>'
          f'<text x="180" y="244" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">and what must I save first?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
