"""Generate the backtracking short's figures (inner SVG only, no braces).

    python3 -I scripts/patterns/backtracking/figures.py src/components/shorts/figures/backtracking

The walks and the code on the code cards come from the tested module backtracking.py. The walk timings
come from the narration's word timings (public/shorts/backtracking/audio/manifest.json) when it exists.
"""
import json, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from backtracking import queens_trace, combo_trace, solve_queens, combo_sum, safe  # noqa: E402

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "backtracking", "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None
missing = []

def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def at(card, phrase, occ=1, default=1.0, end=False, word=0):
    """Start time (or end time) of a phrase in a card's narration. Card 1 is the cover.
    word picks a word inside the phrase (0 = its first word)."""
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
    if end:
        return c["words"][i + len(p) - 1][1]
    return c["words"][i + word][0]

def speech_end(card, default=12.0):
    if not MAN:
        return default
    return MAN["cards"][card - 1]["words"][-1][1]

def increasing(ts, gap=0.25):
    out = []
    for t in ts:
        out.append(max(t, out[-1] + gap) if out else t)
    return out

def spread(a, b, n):
    """n times from a to b, evenly."""
    if n == 1:
        return [a]
    return [a + k * (b - a) / (n - 1) for k in range(n)]

# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def bold(x, y, s, fs=15, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)

def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'

def life(body, t_in, t_out=None, cls="fade"):
    """Shown from t_in (with cls), gone at t_out. A negative t_in means already there (no animation);
    a negative t_out means gone before the figure starts, so it is not drawn."""
    if t_out is not None and t_out < 0:
        return ""
    inner = body if t_in < 0 else g(cls, t_in, body)
    return inner if t_out is None else g("out", t_out, inner)

def walk(inner, hops):
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out

def swap_list(x, y, items, fs=15, anchor="middle"):
    """items: (time, text, colour); each is replaced by the next."""
    parts = []
    items = [it for k, it in enumerate(items) if k + 1 == len(items) or items[k + 1][0] - it[0] >= 0.7]
    for k, (t, s, col) in enumerate(items):
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{col}">{esc(s)}</text>'
        if k + 1 < len(items):
            el = g("out", items[k + 1][0] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)

def line(x1, y1, x2, y2, col=LW, w=2, cls="", d=None, dash=None):
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{da}/>'

# ---------- chess board ----------
def board(x0, y0, s, labels=True):
    out = []
    for r in range(4):
        for c in range(4):
            fill = MID if (r + c) % 2 == 0 else P
            out.append(f'<rect x="{x0 + c * s:g}" y="{y0 + r * s:g}" width="{s}" height="{s}" fill="{fill}"/>')
    out.append(f'<rect x="{x0:g}" y="{y0:g}" width="{4 * s}" height="{4 * s}" fill="none" stroke="{MID}" stroke-width="2" rx="3"/>')
    if labels:
        fs = 12 if s < 40 else 13
        for k in range(4):
            out.append(txt(x0 + k * s + s / 2, y0 - 7, str(k + 1), fs, MUT))
            out.append(txt(x0 - 9, y0 + k * s + s / 2 + 4.5, str(k + 1), fs, MUT))
    return "\n".join(out)

def ctr(x0, y0, s, r, c):
    return x0 + c * s + s / 2, y0 + r * s + s / 2

def queen(x, y, s, col=LIME):
    """A small crown, centred on x, y, sized for a cell of s."""
    k = s / 34
    pts = [(-10, 7), (-12, -6), (-5, 1), (0, -10), (5, 1), (12, -6), (10, 7)]
    d = "M" + " L".join(f"{x + a * k:.1f} {y + b * k:.1f}" for a, b in pts) + " Z"
    tips = "".join(f'<circle cx="{x + a * k:.1f}" cy="{y + b * k:.1f}" r="{2.2 * k:.1f}" fill="{col}"/>' for a, b in [(-12, -7), (0, -11), (12, -7)])
    base = f'<rect x="{x - 10 * k:.1f}" y="{y + 9 * k:.1f}" width="{20 * k:.1f}" height="{3.5 * k:.1f}" rx="{1.5 * k:.1f}" fill="{col}"/>'
    return f'<path d="{d}" fill="{col}"/>{tips}{base}'

def attacked(x0, y0, s, r, c):
    x, y = x0 + c * s, y0 + r * s
    return (f'<rect x="{x + 3:g}" y="{y + 3:g}" width="{s - 6}" height="{s - 6}" rx="4" fill="{CORAL}"/>'
            f'<text x="{x + s / 2:g}" y="{y + s / 2 + s * 0.17:g}" text-anchor="middle" font-size="{max(12, round(s * 0.42))}" font-weight="600" fill="{INK}">✗</text>')

def safe_box(x0, y0, s, r, c):
    x, y = x0 + c * s, y0 + r * s
    return f'<rect x="{x + 2:g}" y="{y + 2:g}" width="{s - 4}" height="{s - 4}" rx="4" fill="none" stroke="{LIME}" stroke-width="3"/>'

# ---------- the queens search scene: board + decision tree ----------
NODE_STYLE = {"on": (LW, G), "path": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK), "panel": (P, LW)}

def tnode(x, y, label, state="path", r=14, fs=14):
    fill, ink = NODE_STYLE[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label))}</text>')

def root_pill(x, y, label="start"):
    return (f'<rect x="{x - 26:g}" y="{y - 11:g}" width="52" height="22" rx="11" fill="{P}" stroke="{MUT}" stroke-width="1.5"/>'
            f'<text x="{x:g}" y="{y + 4.5:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{MUT}">{label}</text>')

QB = (28, 66, 32)        # board x0, y0, cell size in the walk scenes
QT = {(): (262, 34), (0,): (214, 80), (1,): (310, 80), (0, 2): (190, 126), (0, 3): (238, 126), (1, 3): (310, 126),
      (0, 3, 1): (238, 172), (1, 3, 0): (310, 172), (1, 3, 0, 2): (310, 218)}

def answers_below(prefix, answers):
    return any(a[:len(prefix)] == prefix for a in answers)

def queens_scene(events, times, qb=QB, tree=QT, msgs=None, answers=((1, 3, 0, 2),)):
    """Board and decision tree driven by the trace. times[k] < 0 means 'already happened' (static)."""
    x0, y0, s = qb
    out_board, out_marks, out_q, out_edges, out_nodes = [board(x0, y0, s)], [], [], [], []
    cols, q_in, marks = [], {}, {r: [] for r in range(5)}
    node_in, node_col = {}, {}
    edge_in = {}
    found_t = None
    for e, t in zip(events, times):
        kind = e[0]
        if kind == "reject":
            marks[e[1]].append((e[2], t))
        elif kind == "place":
            r, c = e[1], e[2]
            q_in[r] = (c, t)
            cols.append(c)
            node_in[tuple(cols)] = t
        elif kind == "dead":
            pre = tuple(cols)
            if pre:
                node_col[pre] = ("bad", t)
        elif kind == "undo":
            r, c = e[1], e[2]
            pre = tuple(cols)
            assert pre[-1] == c and len(pre) == r + 1
            _, ti = q_in.pop(r)
            out_q.append(life(queen(*ctr(x0, y0, s, r, c), s), ti, t, "pop"))
            for (mc, mt) in marks[r + 1]:
                out_marks.append(life(attacked(x0, y0, s, r + 1, mc), mt, t))
            marks[r + 1] = []
            # tree: the lime path edge is undone; the node keeps its verdict
            edge_in[pre] = (node_in[pre], t)
            if pre not in node_col:
                node_col[pre] = ("bad" if not answers_below(pre, answers) else "done", t)
            cols.pop()
        elif kind == "found":
            found_t = t
    # what is still on the board at the end
    for r, (c, ti) in q_in.items():
        out_q.append(life(queen(*ctr(x0, y0, s, r, c), s), ti, found_t, "pop"))
        if found_t is not None:
            out_q.append(life(queen(*ctr(x0, y0, s, r, c), s, LIME), found_t, None, "pop"))
    for r, ms in marks.items():
        for (mc, mt) in ms:
            out_marks.append(life(attacked(x0, y0, s, r, mc), mt, found_t))
    # tree edges and nodes
    if tree:
        rx, ry = tree[()]
        out_nodes.append(root_pill(rx, ry))
        for pre, t_in in node_in.items():
            px, py = tree[pre[:-1]]
            x, y = tree[pre]
            ti_edge = t_in
            out_edges.append(life(line(px, py, x, y, MUT, 2), ti_edge))
            t_out = edge_in.get(pre, (None, None))[1]
            verdict = node_col.get(pre)
            lit = line(px, py, x, y, LIME, 4, "draw", max(t_in, 0.01)) if t_in >= 0 else line(px, py, x, y, LIME, 4)
            if t_out is None or t_out >= 0:
                out_edges.append(lit if t_out is None else g("out", t_out, lit))
            if verdict and verdict[0] == "bad":
                out_edges.append(life(line(px, py, x, y, CORAL, 3), verdict[1]))
            out_nodes.append(life(tnode(x, y, pre[-1] + 1, "path"), t_in))
            if verdict:
                out_nodes.append(life(tnode(x, y, pre[-1] + 1, verdict[0]), verdict[1]))
            if pre in answers and found_t is not None:
                out_nodes.append(life(bold(x + 24, y + 5, "✓", 17, LIME), found_t, None, "pop"))
    parts = out_board + out_marks + out_q + out_edges + out_nodes
    if msgs:
        parts.append(f'<rect x="8" y="244" width="344" height="40" rx="10" fill="{P}"/>')
        parts.append(swap_list(180, 270, msgs, fs=15))
    return "\n".join(p for p in parts if p)

TRACE = queens_trace(4)
assert TRACE[-1] == ("found", (1, 3, 0, 2)) and tuple(solve_queens(4)[0]) == (1, 3, 0, 2)
SPLIT = TRACE.index(("undo", 0, 0)) + 1      # walk one ends when queen one leaves column one
assert SPLIT == 25

figs = {}

# ---------- Cover: the finished search ----------
cov_t = [0.3 + 0.07 * k for k in range(len(TRACE))]
figs["Cover"] = queens_scene(TRACE, cov_t) + "\n" + caption("Choose, explore, undo.", cov_t[-1] + 0.4, y=272)

# ---------- The question ----------
c = 2
QX, QY, QS = 92, 22, 44
tq = increasing([at(c, "a queen attacks", default=0.8), at(c, "its row", default=2.0), at(c, "its column", default=2.6),
                 at(c, "both of its diagonals", default=3.3), at(c, "can you place", default=6.0)], 0.4)
qc = ctr(QX, QY, QS, 1, 1)
qq = [board(QX, QY, QS)]
L, R_, T_, B_ = QX + 6, QX + 4 * QS - 6, QY + 6, QY + 4 * QS - 6
qq.append(line(L, qc[1], R_, qc[1], CORAL, 3, "draw", tq[1]))
qq.append(line(qc[0], T_, qc[0], B_, CORAL, 3, "draw", tq[2]))
# diagonals through (1,1): from (0,0) to (3,3), and from (0,2) to (2,0)
d1 = (ctr(QX, QY, QS, 0, 0), ctr(QX, QY, QS, 3, 3))
d2 = (ctr(QX, QY, QS, 0, 2), ctr(QX, QY, QS, 2, 0))
qq.append(line(d1[0][0] - 14, d1[0][1] - 14, d1[1][0] + 14, d1[1][1] + 14, CORAL, 3, "draw", tq[3]))
qq.append(line(d2[0][0] + 14, d2[0][1] - 14, d2[1][0] - 14, d2[1][1] + 14, CORAL, 3, "draw", tq[3] + 0.3))
qq.append(g("pop", tq[0], f'<circle cx="{qc[0]:g}" cy="{qc[1]:g}" r="18" fill="{G}"/>' + queen(*qc, QS)))
qq.append(g("pop", tq[4], f'<rect x="64" y="236" width="232" height="44" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                          + "".join(queen(92 + 24 * k, 257, 26) for k in range(4))
                          + f'<text x="200" y="264" font-size="15" font-weight="600" fill="{LW}">none attack?</text>'))
figs["TheQuestion"] = "\n".join(qq)

# ---------- The obvious way: every board ----------
c = 3
te = increasing([at(c, "in every possible way", default=1.2), at(c, "check each board", default=3.0),
                 at(c, "one thousand", default=4.4), at(c, "over four billion", default=7.4)], 0.4)
rng = random.Random(7)
eb = []
def valid(squares):
    qs = [divmod(q, 4) for q in squares]
    return all(not (a[0] == b[0] or a[1] == b[1] or abs(a[0] - b[0]) == abs(a[1] - b[1]))
               for i, a in enumerate(qs) for b in qs[i + 1:])
boards = []
while len(boards) < 18:
    sq = sorted(rng.sample(range(16), 4))
    if not valid(sq):
        boards.append(sq)
ms = 10
for k, sq in enumerate(boards):
    bx, by = 20 + (k % 6) * 56, 14 + (k // 6) * 56
    cells = "".join(f'<rect x="{bx + (i % 4) * ms}" y="{by + (i // 4) * ms}" width="{ms}" height="{ms}" fill="{MID if (i // 4 + i % 4) % 2 == 0 else P}"/>' for i in range(16))
    qs = "".join(f'<circle cx="{bx + (q % 4) * ms + 5}" cy="{by + (q // 4) * ms + 5}" r="3.6" fill="{LW}"/>' for q in sq)
    d = te[0] + k * (te[1] - te[0] + 0.8) / 18
    eb.append(g("pop", d, cells + qs))
    eb.append(bold(bx + 46, by + 12, "✗", 14, CORAL, cls="fade", d=max(d + 0.3, te[1] + 0.04 * k)))
eb.append(bold(180, 198, "4 queens on 16 squares: 1,820 boards", 15, LW, cls="fade", d=te[2]))
eb.append(txt(180, 220, "only 2 of them work", 13, MUT, cls="fade", d=te[2] + 0.4))
eb.append(txt(180, 250, "8 queens on a chessboard:", 13, MUT, cls="fade", d=te[3] - 0.3))
eb.append(bold(180, 274, "4,426,165,368 boards", 17, CORAL, cls="fade", d=te[3]))
figs["EveryBoard"] = "\n".join(eb)

# ---------- Think first: the first two queens already clash ----------
c = 4
tc = increasing([at(c, "rows one and two", default=1.4), at(c, "same diagonal", default=2.6),
                 at(c, "two rows are", default=3.8), at(c, "rescues this board", default=7.0)], 0.4)
ec = [board(QX, QY, QS)]
a0, a1 = ctr(QX, QY, QS, 0, 0), ctr(QX, QY, QS, 1, 1)
ec.append(g("pop", tc[0], queen(*a0, QS, LW)))
ec.append(g("pop", tc[0] + 0.3, queen(*a1, QS, LW)))
ec.append(line(a0[0] - 14, a0[1] - 14, a1[0] + 14, a1[1] + 14, CORAL, 4, "draw", tc[1]))
ec.append(g("fade", tc[1] + 0.3, queen(*a0, QS, CORAL) + queen(*a1, QS, CORAL)))
for r in (2, 3):
    y = QY + r * QS
    ec.append(g("fade", tc[2] + 0.3 * (r - 2), f'<rect x="{QX + 2}" y="{y + 2}" width="{4 * QS - 4}" height="{QS - 4}" rx="6" fill="none" stroke="{LW}" stroke-width="2" stroke-dasharray="5 5"/>'
                                               f'<text x="{QX + 4 * QS + 14}" y="{y + QS / 2 + 6}" font-size="18" font-weight="600" fill="{LW}">?</text>'))
ec.append(caption("Can rows three and four rescue it?", tc[3], y=242, color=LW))
ec.append(caption("Attacks only ever add up.", tc[3] + 1.2, y=272))
figs["EarlyClash"] = "\n".join(ec)

# ---------- The idea: one queen per row ----------
c = 6
to = increasing([at(c, "each row gets", default=2.2), at(c, "row one column one", default=4.0),
                 at(c, "columns one and two", default=5.8), at(c, "are attacked", default=6.8),
                 at(c, "column three is safe", default=7.8), at(c, "goes there", default=9.2)], 0.4)
op = [board(QX, QY, QS)]
for r in range(4):
    y = QY + r * QS + QS / 2 + 5
    op.append(txt(QX + 4 * QS + 10, y, "1 queen", 13, MUT, anchor="start", cls="fade", d=to[0] + 0.15 * r))
q0, b0, b1, s2 = ctr(QX, QY, QS, 0, 0), ctr(QX, QY, QS, 1, 0), ctr(QX, QY, QS, 1, 1), ctr(QX, QY, QS, 1, 2)
op.append(g("pop", to[1], queen(*q0, QS)))
op.append(g("fade", to[2], attacked(QX, QY, QS, 1, 0)))
op.append(line(q0[0], q0[1] + 14, b0[0], b0[1] - 14, CORAL, 3, "draw", to[2]))
op.append(g("fade", to[3], attacked(QX, QY, QS, 1, 1)))
op.append(line(q0[0] + 11, q0[1] + 11, b1[0] - 11, b1[1] - 11, CORAL, 3, "draw", to[3]))
op.append(life(safe_box(QX, QY, QS, 1, 2), to[4], to[5]))
op.append(g("pop", to[5], queen(*s2, QS)))
op.append(txt(QX, 214, "row 2:", 13, MUT, anchor="start", cls="fade", d=to[2]))
op.append(bold(QX + 46, 214, "1 ✗   2 ✗   3 ✓", 15, LW, anchor="start", cls="fade", d=to[4]))
op.append(caption("Check each square before you use it.", to[5] + 0.8, y=262))
figs["OnePerRow"] = "\n".join(op)

# ---------- The idea: choices make a tree ----------
c = 7
tt = increasing([at(c, "start from the empty board", default=0.6), at(c, "four branches", default=3.0),
                 at(c, "four choices for row two", default=5.2), at(c, "and so on", default=6.6),
                 at(c, "every full board", default=8.2)], 0.4)
L1 = [72, 148, 224, 300]
ct = [root_pill(180, 30, "empty")]
lv = []
for k, x in enumerate(L1):
    lv.append(g("fade", tt[1] + 0.12 * k, line(180, 41, x, 86, MUT, 2) + tnode(x, 96, k + 1, "on", 13, 13)))
for k, x in enumerate(L1):
    for j in range(4):
        cx2 = x - 27 + 18 * j
        lv.append(g("fade", tt[2] + 0.05 * (4 * k + j), line(x, 109, cx2, 146, MUT, 1.5) + f'<circle cx="{cx2:g}" cy="{152:g}" r="6" fill="{LW}"/>'))
ct += lv
ct.append(txt(10, 100, "row 1", 12, MUT, anchor="start", cls="fade", d=tt[1]))
ct.append(txt(6, 162, "row 2", 12, MUT, anchor="start", cls="fade", d=tt[2]))
ct.append(txt(180, 186, "⋮      ⋮      ⋮      ⋮", 16, MUT, cls="fade", d=tt[3]))
ct.append(g("up", tt[4], f'<rect x="40" y="204" width="280" height="40" rx="10" fill="{P}"/>'
                         + "".join(f'<rect x="{52 + 8 * k}" y="216" width="5" height="16" rx="1.5" fill="{LW}"/>' for k in range(22))
                         + f'<text x="310" y="229" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">256 leaves</text>'))
ct.append(caption("Each leaf is a full board.", tt[4] + 0.8, y=276))
figs["ChoiceTree"] = "\n".join(ct)

# ---------- Why it works: one attack prunes a branch ----------
c = 8
tp = increasing([at(c, "queens in column one", default=0.8), at(c, "attack", default=2.6),
                 at(c, "every board below", default=4.0), at(c, "skips the whole branch", default=5.6),
                 at(c, "with one check", default=7.2)], 0.4)
pr = [root_pill(180, 30, "empty")]
for k, x in enumerate(L1):
    pr.append(line(180, 41, x, 86, MUT, 2) + tnode(x, 96, k + 1, "on", 13, 13))
    for j in range(4):
        cx2 = x - 27 + 18 * j
        pr.append(line(x, 109, cx2, 146, MUT, 1.5) + f'<circle cx="{cx2:g}" cy="152" r="6" fill="{LW}"/>')
bx = L1[0] - 27 + 18 * 1   # row 1 column 1, then row 2 column 2
pr.append(line(180, 41, L1[0], 86, LIME, 4, "draw", tp[0]))
pr.append(g("fade", tp[0], tnode(L1[0], 96, 1, "path", 13, 13)))
pr.append(line(L1[0], 109, bx, 146, LIME, 3, "draw", tp[0] + 0.5))
pr.append(g("fade", tp[0] + 0.5, f'<circle cx="{bx:g}" cy="152" r="6" fill="{LIME}"/>'))
pr.append(g("fade", tp[1], line(L1[0], 109, bx, 146, CORAL, 3) + f'<circle cx="{bx:g}" cy="152" r="8" fill="{CORAL}"/>'))
# the subtree under it: 16 boards, crossed out
sub = [f'<path d="M{bx:g} 162 L{bx - 40:g} 222 H{bx + 40:g} Z" fill="{P}" stroke="{CORAL}" stroke-width="2" stroke-linejoin="round"/>']
sub += [f'<circle cx="{bx - 30 + 4 * k:g}" cy="214" r="1.8" fill="{LW}"/>' for k in range(16)]
pr.append(g("fade", tp[2], "".join(sub)))
pr.append(bold(bx, 242, "16 boards", 14, CORAL, cls="fade", d=tp[2] + 0.2))
pr.append(g("fade", tp[3], f'<path d="M{bx - 26:g} 180 L{bx + 26:g} 210 M{bx + 26:g} 180 L{bx - 26:g} 210" stroke="{CORAL}" stroke-width="3.5" stroke-linecap="round"/>'))
# mini board with the clash
MB = (150, 174, 20)
pr.append(g("fade", tp[0], board(*MB, labels=False)))
m0, m1 = ctr(*MB, 0, 0), ctr(*MB, 1, 1)
pr.append(g("pop", tp[0] + 0.1, queen(*m0, 20, LW)))
pr.append(g("pop", tp[0] + 0.5, queen(*m1, 20, LW)))
pr.append(line(m0[0] - 7, m0[1] - 7, m1[0] + 7, m1[1] + 7, CORAL, 3, "draw", tp[1]))
pr.append(bold(246, 196, "1 check", 15, LW, anchor="start", cls="fade", d=tp[4]))
pr.append(bold(246, 220, "16 boards", 15, CORAL, anchor="start", cls="fade", d=tp[3]))
pr.append(txt(246, 240, "skipped", 13, MUT, anchor="start", cls="fade", d=tp[3]))
pr.append(caption("Cut the branch, not just one board.", tp[4] + 0.9, y=282))
figs["Prune"] = "\n".join(pr)

# ---------- Why it works: a dead end undoes the last choice ----------
c = 9
U_EV = TRACE[:11]       # place 1, place 3, row 3 all attacked, dead, undo, place 4
assert U_EV[-1] == ("place", 1, 3) and U_EV[8] == ("dead", 2) and U_EV[9] == ("undo", 1, 2)
tu0 = at(c, "every square in row three", default=2.4)
tu1 = at(c, "is attacked", default=4.0, end=True)
tu = [0.2, 0.5, 0.6, 0.8] + spread(tu0, tu1, 4) + [at(c, "no choice is left", default=5.0),
                                                   at(c, "take back the last queen", default=6.6),
                                                   at(c, "try the next column", default=8.4)]
tu = increasing(tu, 0.1)
um = [(tu[3], "queens in columns 1 and 3", LW), (tu[4], "row 3: every square attacked", CORAL),
      (tu[9], "undo: take queen 2 back", LW), (tu[10], "row 2: next column, 4", LIME)]
figs["Undo"] = queens_scene(U_EV, tu, msgs=um)

# ---------- The walk, part one: column one leads nowhere ----------
c = 10
W1 = TRACE[:SPLIT]
anch = {
    0: at(c, "goes in column one", default=0.6, word=2),
    3: at(c, "in column three", default=2.6, word=2),
    4: at(c, "row three has", default=3.6),
    8: at(c, "no safe square", default=4.8),
    9: at(c, "so undo", default=5.6, word=1),
    10: at(c, "to column four", default=7.2, word=2),
    12: at(c, "column two", default=9.0, word=1),
    13: at(c, "row four has", default=9.8),
    17: at(c, "no safe square", occ=2, default=11.0),
    18: at(c, "undo queen three", default=12.0),
    19: at(c, "nothing else fits", default=13.2),
    21: at(c, "nothing else fits", default=14.0, end=True),
    22: at(c, "undo queen two", default=14.6),
    24: at(c, "then queen one", default=15.6, word=2),
}
w1t = [None] * len(W1)
for k, t in anch.items():
    w1t[k] = t
w1t[1], w1t[2] = spread(anch[0] + 0.6, anch[3] - 0.25, 2)
w1t[5], w1t[6], w1t[7] = spread(anch[4] + 0.3, anch[8] - 0.15, 3)
w1t[11] = anch[12] - 0.5
w1t[14], w1t[15], w1t[16] = spread(anch[13] + 0.3, anch[17] - 0.15, 3)
w1t[20] = (anch[19] + anch[21]) / 2
w1t[23] = anch[22] + 0.45
assert all(t is not None for t in w1t)
w1t = increasing(w1t, 0.12)
assert [W1[k][0] for k in anch] == ["place", "place", "reject", "dead", "undo", "place", "place", "reject", "dead",
                                     "undo", "reject", "dead", "undo", "undo"]
w1m = [(w1t[0], "row 1: column 1", LW), (w1t[3], "row 2: column 3 is safe", LW), (w1t[8], "row 3: no safe square ✗", CORAL),
       (w1t[9], "undo queen 2", MUT), (w1t[10], "row 2: column 4", LW), (w1t[12], "row 3: column 2 is safe", LW),
       (w1t[17], "row 4: no safe square ✗", CORAL), (w1t[18], "undo queen 3", MUT), (w1t[19], "row 3: nothing else fits ✗", CORAL),
       (w1t[22], "undo queen 2", MUT), (w1t[24], "undo queen 1: column 1 fails", CORAL)]
figs["WalkOne"] = queens_scene(W1, w1t, msgs=w1m)

# ---------- The walk, part two: column two leads to the answer ----------
c = 11
W2 = TRACE[SPLIT:]
assert [e[0] for e in W2] == ["place", "reject", "reject", "reject", "place", "place", "reject", "reject", "place", "found"]
w2 = [at(c, "to column two", default=1.0, word=2)]
t_c4 = at(c, "in column four", default=3.2, word=2)
w2 += spread(at(c, "queen two only", default=2.0), t_c4 - 0.25, 3) + [t_c4]
w2 += [at(c, "column one", default=4.6, word=1)]
t_q4 = at(c, "column three", default=6.4, word=1)
w2 += spread(at(c, "and queen four", default=5.4), t_q4 - 0.25, 2) + [t_q4]
w2 += [at(c, "four queens and none", default=7.4)]
w2 = increasing(w2, 0.12)
t_mirror = at(c, "its mirror image", default=9.4)
w2m = [(w2[0], "row 1: column 2", LW), (w2[4], "row 2: only column 4", LW), (w2[5], "row 3: column 1", LW),
       (w2[8], "row 4: column 3", LW), (w2[9], "4 queens, no attacks ✓", LIME), (t_mirror, "mirror image: 3 1 4 2", LW)]
figs["WalkTwo"] = queens_scene(TRACE, [-1] * SPLIT + w2, msgs=w2m)

# ---------- The cost: bars to scale ----------
c = 12
tk = increasing([at(c, "over four billion", default=2.4), at(c, "almost seventeen million", default=5.2),
                 at(c, "fifteen thousand", default=7.6), at(c, "all ninety two", default=10.6)], 0.6)
BIG = 4_426_165_368
rows = [("every board", "4,426,165,368", BIG, CORAL), ("one queen per row", "16,777,216", 16_777_216, MUT),
        ("backtracking checks", "15,720 squares", 15_720, LIME)]
co = [bold(180, 26, "8 queens on a chessboard", 14, LW, cls="fade", d=0.2)]
for k, (lab, val, n, col) in enumerate(rows):
    y = 58 + k * 64
    wd = max(2.0, 328 * n / BIG)
    co.append(txt(16, y, lab, 13, MUT, anchor="start", cls="fade", d=tk[k] - 0.2))
    co.append(f'<rect class="grow" style="--d:{tk[k]:.2f}s" x="16" y="{y + 8}" width="{wd:.1f}" height="22" rx="{min(5, wd / 2):g}" fill="{col}"/>')
    if wd > 100:
        co.append(bold(344, y + 48, val, 14, col, anchor="end", cls="fade", d=tk[k] + 0.6))
    else:
        co.append(bold(28, y + 24, val, 14, col, anchor="start", cls="fade", d=tk[k] + 0.6))
co.append(bold(180, 240, "and it finds all 92 answers", 15, LW, cls="fade", d=tk[3]))
co.append(caption("Bars drawn to scale.", tk[3] + 1.0, y=278, color=MUT))
figs["Cost"] = "\n".join(co)

# ---------- Code cards, read from backtracking.py itself ----------
SRC = open(os.path.join(HERE, "backtracking.py")).read().splitlines()
KEYWORDS = {"def", "if", "not", "return", "while", "and", "or", "else", "for", "in", "None", "True", "False", "continue"}

def source_of(name):
    i = SRC.index(next(l for l in SRC if l.startswith(f"def {name}(")))
    j = i + 1
    while j < len(SRC) and SRC[j].strip():
        j += 1
    return SRC[i:j]

def colour(line_):
    code, _, comment = line_.partition("  #")
    parts = []
    for tok in re.split(r"(\W+)", code):
        if not tok:
            continue
        col = LIME if tok in KEYWORDS else LW
        if parts and (parts[-1][1] == col or not tok.strip()):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, col))
    if comment:
        parts.append(("  #" + comment, MUT))
    return parts

def code_lines(name):
    out = []
    for l in source_of(name):
        n = len(l) - len(l.lstrip(" "))
        assert n % 4 == 0, l
        out.append((n // 4, colour(l.strip())))
    return out

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    h = h or (44 + (len(lines) - 1) * lh + 14)
    hl_d = hl_d if hl_d is not None else d0 + 0.1 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl_d:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{col}">{esc(t)}</tspan>' for t, col in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

# Safe: the check, then a small picture of the diagonal rule.
c = 13
SAFE = code_lines("safe")
assert len(SAFE) == 8
ts_ = at(c, "row gap equals", default=9.0)
cs = [code_window(SAFE, y0=6, hl=(3, 4, 5), hl_d=at(c, "if one shares", default=4.4))]
MB2 = (60, 226, 16)
cs.append(g("fade", 1.0, board(*MB2, labels=False)))
qa, qb_ = ctr(*MB2, 0, 1), ctr(*MB2, 2, 3)
cs.append(g("pop", 1.1, queen(*qa, 16)))
cs.append(g("pop", 1.3, queen(*qb_, 16)))
cs.append(line(qa[0] + 6, qa[1] + 6, qb_[0] - 6, qb_[1] - 6, CORAL, 2.5, "draw", ts_))
cs.append(bold(150, 240, "row gap 2", 15, LW, anchor="start", cls="fade", d=ts_))
cs.append(bold(150, 262, "column gap 2", 15, LW, anchor="start", cls="fade", d=ts_ + 0.4))
cs.append(bold(150, 284, "same diagonal ✗", 15, CORAL, anchor="start", cls="fade", d=ts_ + 0.9))
figs["CodeSafe"] = "\n".join(cs)

# Place: choose, explore, undo.
c = 14
PLACE = code_lines("place")
assert len(PLACE) == 9 and "# choose" in SRC[SRC.index("def place(n, cols, out):") + 6]
figs["CodePlace"] = code_window(PLACE, y0=6, hl=(6, 7, 8), hl_d=at(c, "add the queen", default=5.0)) + "\n" + \
    caption("One list: append, explore, pop.", at(c, "there is just one list", default=8.0), y=266)

# ---------- A second shape: combination sum ----------
c = 15
assert combo_sum([2, 3, 4], 6) == [[2, 2, 2], [2, 4], [3, 3]]
tq2 = increasing([at(c, "two three and four", default=1.4), at(c, "used many times", default=3.0),
                  at(c, "adds up to six", default=4.6), at(c, "two plus four", default=6.0),
                  at(c, "four plus two", default=7.4)], 0.4)
cq = []
for k, v in enumerate([2, 3, 4]):
    x = 96 + 84 * k
    cq.append(g("pop", tq2[0] + 0.2 * k, f'<rect x="{x - 28}" y="22" width="56" height="56" rx="12" fill="{LW}"/>'
                                        f'<text x="{x}" y="60" text-anchor="middle" font-size="26" font-weight="600" fill="{G}">{v}</text>'))
cq.append(txt(180, 102, "each as often as you like", 13, MUT, cls="fade", d=tq2[1]))
cq.append(g("pop", tq2[2], f'<rect x="100" y="118" width="160" height="44" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                           f'<text x="180" y="147" text-anchor="middle" font-size="18" font-weight="600" fill="{LW}">sum = <tspan fill="{LIME}">6</tspan></text>'))
cq.append(g("up", tq2[3], f'<rect x="40" y="182" width="280" height="40" rx="10" fill="{P}"/>'
                          f'<text x="120" y="208" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{LW}">2 + 4</text>'))
cq.append(g("fade", tq2[4], f'<text x="180" y="208" text-anchor="middle" font-size="16" font-weight="600" fill="{LIME}">=</text>'
                            f'<text x="240" y="208" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{LW}">4 + 2</text>'))
cq.append(caption("Same group, one answer.", tq2[4] + 0.6, y=250))
figs["ComboQuestion"] = "\n".join(cq)

# The rules: never go back to an earlier number; cut a number that goes past six.
c = 16
tr = increasing([at(c, "after a three", default=0.8), at(c, "three or four", default=2.2), at(c, "never two", default=3.0),
                 at(c, "in one order only", default=4.6), at(c, "go past six", default=7.0), at(c, "cut off at once", default=8.0)], 0.4)
cr = []
def chip(x, y, v, fill=LW, ink=G, w=44):
    return (f'<rect x="{x - w / 2:g}" y="{y}" width="{w}" height="40" rx="10" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + 27}" text-anchor="middle" font-size="20" font-weight="600" fill="{ink}">{v}</text>')
cr.append(txt(16, 24, "path so far", 13, MUT, anchor="start", cls="fade", d=tr[0]))
cr.append(g("pop", tr[0], chip(40, 34, 3, LIME)))
cr.append(txt(78, 60, "next:", 13, MUT, anchor="start", cls="fade", d=tr[1] - 0.2))
cr.append(g("pop", tr[2], chip(146, 34, 2, CORAL, INK) + line(126, 42, 166, 66, INK, 3)))
cr.append(g("pop", tr[1], chip(204, 34, 3)))
cr.append(g("pop", tr[1] + 0.2, chip(262, 34, 4)))
cr.append(bold(180, 104, "3 then 4 is allowed, 4 then 3 is not", 14, LW, cls="fade", d=tr[3]))
cr.append(txt(180, 124, "so each group is built once", 13, MUT, cls="fade", d=tr[3] + 0.4))
# the total bar: 2 + 2 + 3 goes past 6
SC = 40   # px per unit
bx0 = 20
cr.append(txt(16, 156, "running total", 13, MUT, anchor="start", cls="fade", d=tr[4] - 0.4))
for k, (a, v) in enumerate([(0, 2), (2, 2)]):
    cr.append(g("grow", tr[4] - 0.3 + 0.2 * k, f'<rect x="{bx0 + a * SC + 1}" y="166" width="{v * SC - 2}" height="30" rx="5" fill="{LW}"/>'))
    cr.append(bold(bx0 + a * SC + v * SC / 2, 186, str(v), 15, G, cls="fade", d=tr[4] - 0.1 + 0.2 * k))
cr.append(g("grow", tr[4] + 0.3, f'<rect x="{bx0 + 4 * SC + 1}" y="166" width="{3 * SC - 2}" height="30" rx="5" fill="{CORAL}"/>'))
cr.append(bold(bx0 + 5.5 * SC, 186, "3", 15, INK, cls="fade", d=tr[4] + 0.5))
cr.append(line(bx0 + 6 * SC, 158, bx0 + 6 * SC, 206, LIME, 3))
cr.append(bold(bx0 + 6 * SC, 222, "6", 14, LIME))
cr.append(bold(bx0 + 7 * SC, 222, "7 ✗", 14, CORAL, cls="fade", d=tr[5]))
cr.append(caption("Past six: cut the branch right away.", tr[5] + 0.5, y=262))
figs["ComboRules"] = "\n".join(cr)

# The combination walk: decision tree with a running total.
c = 17
CT = {(): (200, 26), (2,): (110, 78), (3,): (240, 78), (4,): (318, 78),
      (2, 2): (50, 130), (2, 3): (125, 130), (2, 4): (175, 130), (3, 3): (222, 130), (3, 4): (262, 130), (4, 4): (318, 130),
      (2, 2, 2): (22, 182), (2, 2, 3): (52, 182), (2, 2, 4): (82, 182), (2, 3, 3): (112, 182), (2, 3, 4): (142, 182)}
CEV = combo_trace([2, 3, 4], 6)
ANS = {(2, 2, 2), (2, 4), (3, 3)}
kinds = [(e[0], e[1]) for e in CEV]
assert kinds[:6] == [("place", (2,)), ("place", (2, 2)), ("place", (2, 2, 2)), ("found", (2, 2, 2)), ("undo", (2, 2, 2)), ("reject", (2, 2, 3))]
ph = {("place", (2,)): ("two two and two", 1, 0), ("place", (2, 2)): ("two two and two", 1, 1),
      ("place", (2, 2, 2)): ("two two and two", 1, 3), ("found", (2, 2, 2)): ("found", 1, 0),
      ("undo", (2, 2, 2)): ("after two and two", 1, 0), ("reject", (2, 2, 3)): ("a three or", 1, 1),
      ("reject", (2, 2, 4)): ("or a four", 1, 2), ("undo", (2, 2)): ("undo and try", 1, 0),
      ("place", (2, 3)): ("two and three", 1, 2), ("reject", (2, 3, 3)): ("every next number", 1, 0),
      ("reject", (2, 3, 4)): ("is too big", 1, 2), ("undo", (2, 3)): ("undo again", 1, 0),
      ("place", (2, 4)): ("two and four", 1, 2), ("found", (2, 4)): ("make six", 2, 1),
      ("place", (3,)): ("then three and three", 1, 1), ("place", (3, 3)): ("then three and three", 1, 3),
      ("place", (4,)): ("four alone", 1, 0), ("reject", (4, 4)): ("another four", 1, 1), ("undo", (4,)): ("too much", 1, 1)}
ctimes = []
for e in CEV:
    key = (e[0], e[1])
    if key in ph:
        p, occ, wd = ph[key]
        ctimes.append(at(c, p, occ, default=0.6 + 0.6 * len(ctimes), word=wd))
    else:
        ctimes.append(None)
# fill the gaps: undo (2,4) and (2,) just before "then three"; (3,3) found, undo, reject (3,4), undo (3,)
for k, e in enumerate(CEV):
    if ctimes[k] is None:
        prev = max(t for t in ctimes[:k] if t is not None)
        ctimes[k] = prev + 0.2
ctimes = increasing(ctimes, 0.12)
cw = []
node_t, verdict = {}, {}
lit_out = {}
for e, t in zip(CEV, ctimes):
    kind, path = e
    if kind == "place":
        node_t[path] = t
    elif kind == "undo":
        lit_out[path] = t
        if path not in verdict:
            verdict[path] = ("path" if path in ANS else "done" if any(a[:len(path)] == path for a in ANS) else "bad", t)
    elif kind == "found":
        verdict[path] = ("path", t)
    elif kind == "reject":
        node_t[path] = -t       # negative marks a rejected node; time is -value
edges, nodes = [], []
for path, t in node_t.items():
    px, py = CT[path[:-1]]
    x, y = CT[path]
    if t < 0:
        t = -t
        edges.append(g("fade", t, line(px, py, x, y, CORAL, 2.5, dash="4 4")))
        nodes.append(g("pop", t, tnode(x, y, path[-1], "bad", 13, 14)))
        continue
    edges.append(g("fade", t, line(px, py, x, y, MUT, 2)))
    lit = line(px, py, x, y, LIME, 4, "draw", t)
    edges.append(g("out", lit_out[path], lit) if path in lit_out else lit)
    nodes.append(g("fade", t, tnode(x, y, path[-1], "on", 13, 14)))
    v = verdict.get(path)
    if v and v[0] != "path":
        nodes.append(g("fade", v[1], tnode(x, y, path[-1], v[0], 13, 14)))
    if path in ANS:
        nodes.append(g("fade", verdict[path][1], tnode(x, y, path[-1], "path", 13, 14)))
        nodes.append(g("pop", verdict[path][1], bold(x, y + 30, "✓", 15, LIME)))
cw += edges + [root_pill(*CT[()], "start")] + nodes
msgs = []
for e, t in zip(CEV, ctimes):
    kind, path = e
    expr = " + ".join(map(str, path))
    if kind == "place":
        msgs.append([t, f"{expr} = {sum(path)}" if len(path) > 1 else f"pick {path[0]}: sum {path[0]}", LW, 1])
    elif kind == "found":
        msgs.append([t, f"{expr} = 6 ✓ found", LIME, 3])
    elif kind == "reject":
        msgs.append([t, f"{expr} = {sum(path)}: too big ✗", CORAL, 2])
    elif kind == "undo":
        rest = path[:-1]
        msgs.append([t, f"undo: back to {' + '.join(map(str, rest)) if rest else 'start'}", MUT, 0])
msgs[-1] = [msgs[-1][0] + 0.7, "done: 3 answers", LIME, 4]

def thin(ms, gap=0.7):
    """Drop the less important of two messages that come closer than gap; a kept one can wait a little."""
    ms = [m[:] for m in ms]
    while True:
        close = [k for k in range(len(ms) - 1) if ms[k + 1][0] - ms[k][0] < gap]
        if not close:
            return [tuple(m[:3]) for m in ms]
        k = close[0]
        drop = k if ms[k][3] < ms[k + 1][3] else k + 1
        if ms[k][3] >= ms[k + 1][3] and ms[k][3] >= 3:     # keep a found message on screen
            drop = k + 1
        del ms[drop]

msgs = thin(msgs)
cw.append(f'<rect x="8" y="220" width="344" height="38" rx="10" fill="{P}"/>')
cw.append(swap_list(180, 245, msgs, fs=15))
cw.append(caption("2 + 2 + 2,  2 + 4,  3 + 3", ctimes[-1] + 1.2, y=284))
figs["ComboWalk"] = "\n".join(cw)

# Code: pick.
c = 18
PICK = code_lines("pick")
assert len(PICK) == 11
figs["CodePick"] = code_window(PICK, y0=6, hl=(5, 6, 7), hl_d=at(c, "a number bigger", default=6.0)) + "\n" + \
    g("fade", at(c, "add it explore", default=8.0), f'<rect x="14" y="{6 + 44 + 8 * 22 - 15}" width="332" height="{3 * 22 - 1}" rx="4" fill="none" stroke="{LIME}" stroke-width="2"/>')

# ---------- Where it shows up ----------
c = 19
tv = increasing([at(c, "every order", default=1.0), at(c, "take it back", default=4.0), at(c, "sudoku solver", default=5.4),
                 at(c, "backs up", default=7.6), at(c, "a path through a maze", default=9.0), at(c, "steps back", default=11.0)], 0.4)
def panel(y, title, body, d):
    return g("up", d, f'<rect x="8" y="{y}" width="344" height="88" rx="10" fill="{P}"/>'
                      f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}')
# every order: path A C, then B added and taken back
v1 = "".join(f'<rect x="{22 + 40 * k}" y="40" width="34" height="34" rx="7" fill="{LW}"/><text x="{39 + 40 * k}" y="63" text-anchor="middle" font-size="17" font-weight="600" fill="{G}">{ch}</text>' for k, ch in enumerate("AC"))
v1 += f'<rect x="102" y="40" width="34" height="34" rx="7" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3"/>'
v1 += life(f'<rect x="102" y="40" width="34" height="34" rx="7" fill="{LIME}"/><text x="119" y="63" text-anchor="middle" font-size="17" font-weight="600" fill="{G}">B</text>', tv[0] + 1.0, tv[1], "pop")
v1 += txt(160, 62, "add, explore, take back", 13, MUT, anchor="start")
# sudoku: a cell tries digits
v2 = "".join(f'<rect x="{22 + 40 * k}" y="{134}" width="34" height="34" rx="4" fill="{LW if k != 2 else P}" stroke="{MUT}" stroke-width="1.5"/>' for k in range(4))
v2 += "".join(bold(39 + 40 * k, 157, ch, 17, G) for k, ch in [(0, "1"), (1, "3"), (3, "4")])
v2 += swap_list(119, 157, [(tv[2] + 0.6, "1", CORAL), (tv[2] + 1.4, "2", LIME)], fs=17)
v2 += txt(184, 156, "1 is taken: try 2", 13, MUT, anchor="start")
# maze: forward, dead end, step back, the other way
v3 = "".join(f'<rect x="{22 + 24 * i}" y="{226 + 24 * j}" width="22" height="22" rx="3" fill="{MID}"/>' for i in range(6) for j in range(2))
v3 += f'<path class="draw" style="--d:{tv[4]:.2f}s" pathLength="1" d="M33 237 H105" fill="none" stroke="{LIME}" stroke-width="4" stroke-linecap="round"/>'
v3 += f'<path class="draw" style="--d:{tv[4] + 0.6:.2f}s" pathLength="1" d="M105 237 H153" fill="none" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>'
v3 += bold(166, 242, "✗", 15, CORAL, cls="fade", d=tv[4] + 1.1)
v3 += f'<path class="draw" style="--d:{tv[5]:.2f}s" pathLength="1" d="M105 237 V261 H153" fill="none" stroke="{LIME}" stroke-width="4" stroke-linecap="round"/>'
v3 += txt(176, 254, "dead end: step back", 13, MUT, anchor="start")
figs["Variants"] = "\n".join([
    panel(4, "Every order of A, B, C", v1, 0.2),
    panel(98, "Sudoku: try digits in a cell", v2.replace('y="134"', 'y="134"'), tv[2] - 0.3),
    panel(192, "A path through a maze", v3, tv[4] - 0.5),
])

# ---------- Spot it ----------
c = 20
ti = increasing([at(c, "every arrangement", default=1.0), at(c, "a puzzle with rules", default=2.6),
                 at(c, "the input is small", default=3.8), at(c, "ask the pattern's question", default=6.0)], 0.35)
items = ["Every arrangement or combination", "A puzzle with rules", "A small input"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 52
    sp.append(g("up", ti[k], f'<rect x="8" y="{y}" width="344" height="44" rx="10" fill="{P}"/>'
                            f'<text x="32" y="{y + 29}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
                            f'<text x="58" y="{y + 28}" font-size="15" fill="{LW}">{esc(it)}</text>'))
sp.append(g("pop", ti[3], f'<rect x="8" y="182" width="344" height="100" rx="12" fill="{LIME}"/>'
                          f'<text x="180" y="208" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
                          f'<text x="180" y="236" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">Which partial answer</text>'
                          f'<text x="180" y="262" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">can never be finished?</text>'))
figs["SpotIt"] = "\n".join(sp)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "None" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
