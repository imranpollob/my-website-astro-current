"""Generate the tree-dfs short's figures (inner SVG only, no braces).

    python3 -I scripts/patterns/tree-dfs/figures.py src/components/shorts/figures/tree-dfs

The traces and the code on the code cards come from the tested module tree_dfs.py. The walk timings
come from the narration's word timings (public/shorts/tree-dfs/audio/manifest.json) when it exists.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from tree_dfs import example, path_sum_trace, greedy_bigger_child, tour, stack_trace  # noqa: E402

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
TARGET = 16
PARENT = {2: 4, 7: 4, 1: 2, 3: 2, 5: 7, 9: 7}
VALS = [4, 2, 7, 1, 3, 5, 9]

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "tree-dfs", "audio", "manifest.json")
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

def speech_end(card, default=12.0):
    if not MAN:
        return default
    return MAN["cards"][card - 1]["words"][-1][1]

def increasing(ts, gap=0.25):
    """Keep a list of times in order, at least gap apart (guards against odd word timings)."""
    out = []
    for t in ts:
        out.append(max(t, out[-1] + gap) if out else t)
    return out

# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'

def life(body, t_in, t_out=None, cls="fade"):
    """Shown from t_in (with cls), gone at t_out."""
    inner = g(cls, t_in, body)
    return g("out", t_out, inner) if t_out is not None else inner

def walk(inner, hops):
    """Nested move layers: hops is a list of (delay, dx, dy), each the offset removed at that time."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out

def path_hops(points, times):
    """points: positions p0..pk (inner drawn at pk); times[j] is when it moves from p[j] to p[j+1]."""
    return [(t, a[0] - b[0], a[1] - b[1]) for t, a, b in zip(times, points, points[1:])]

def swap_list(x, y, items, fs=15, anchor="middle", code=False):
    """items: (time, text, colour); each is replaced by the next."""
    parts = []
    cls = "fade code" if code else "fade"
    # a message with less than 0.7 s before the next is dropped: the next one says it
    items = [it for k, it in enumerate(items) if k + 1 == len(items) or items[k + 1][0] - it[0] >= 0.7]
    for k, (t, s, col) in enumerate(items):
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{col}">{esc(s)}</text>'
        if k + 1 < len(items):
            el = g("out", items[k + 1][0] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)

def layout(cx, top, dx1, dx2, dy):
    return {4: (cx, top), 2: (cx - dx1, top + dy), 7: (cx + dx1, top + dy),
            1: (cx - dx1 - dx2, top + 2 * dy), 3: (cx - dx1 + dx2, top + 2 * dy),
            5: (cx + dx1 - dx2, top + 2 * dy), 9: (cx + dx1 + dx2, top + 2 * dy)}

FULL = layout(180, 44, 80, 44, 72)
NARROW = layout(116, 46, 58, 29, 70)
NODE_STYLE = {"on": (LW, G), "path": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK), "panel": (P, LW)}

def node(pos, v, state="on", r=18, fs=16, label=None):
    x, y = pos[v]
    fill, ink = NODE_STYLE[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label if label is not None else v))}</text>')

def edge(pos, child, color=MUT, w=2, cls="", d=None):
    (x1, y1), (x2, y2) = pos[PARENT[child]], pos[child]
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'

def base_tree(pos, r=18, fs=16, states=None, labels=None):
    states = states or {}
    labels = labels or {}
    out = [edge(pos, c) for c in PARENT]
    out += [node(pos, v, states.get(v, "on"), r, fs, labels.get(v)) for v in VALS]
    return "\n".join(out)

def mark(pos, v, ok, d, r=18):
    x, y = pos[v]
    col = LIME if ok else CORAL
    return g("pop", d, f'<text x="{x:g}" y="{y + r + 20:g}" text-anchor="middle" font-size="17" font-weight="600" fill="{col}">{"✓" if ok else "✗"}</text>')

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...])."""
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
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

# Code cards are read from tree_dfs.py itself, so they match the tested code line for line.
SRC = open(os.path.join(HERE, "tree_dfs.py")).read().splitlines()
KEYWORDS = {"def", "if", "not", "return", "while", "and", "or", "else", "for", "in", "None", "True", "False"}

def source_of(name):
    i = SRC.index(next(l for l in SRC if l.startswith(f"def {name}(")))
    j = i + 1
    while j < len(SRC) and SRC[j].strip():
        j += 1
    return SRC[i:j]

def colour(line):
    parts = []
    for tok in re.split(r"(\W+)", line):
        if not tok:
            continue
        c = LIME if tok in KEYWORDS else LW
        if parts and (parts[-1][1] == c or not tok.strip()):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, c))
    return parts

def code_lines(name):
    out = []
    for l in source_of(name):
        n = len(l) - len(l.lstrip(" "))
        assert n % 4 == 0, l
        out.append((n // 4, colour(l.strip())))
    return out

figs = {}

# ---------- Trace of the walk (from the tested code) ----------
FOUND, EVENTS = path_sum_trace(example(), TARGET)
assert FOUND

def stack_scene(events, times, pos=NARROW, show_leaf=True, end_label=None, end_t=None):
    """Tree with the current path in lime, and the call stack beside it, both driven by the trace."""
    assert len(events) == len(times)
    out = [base_tree(pos)]
    # stack panel
    out.append(f'<rect x="234" y="34" width="118" height="200" rx="12" fill="{P}"/>')
    out.append(txt(293, 56, "call stack", 13, MUT, extra=' font-weight="600"'))
    stack, pushed = [], {}
    tree_parts, frame_parts = [], []
    for e, t in zip(events, times):
        if e[0] == "push":
            pushed[e[1]] = (t, len(stack), e[2])
            stack.append(e[1])
        elif e[0] == "pop":
            v, ok = e[1], e[2]
            assert stack.pop() == v
            t_in, depth, need = pushed.pop(v)
            y = 194 - depth * 40
            frame = (f'<rect x="242" y="{y}" width="102" height="32" rx="7" fill="{LIME if depth == 0 else LW}"/>'
                     f'<text x="293" y="{y + 21}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">{v} · need {need}</text>')
            frame_parts.append(life(frame, t_in, t, "up"))
            keep = ok  # the found path stays lime in the tree
            lit = node(pos, v, "path")
            if v in PARENT:
                lit_edge = edge(pos, v, LIME, 4, "draw", t_in)
                tree_parts.append(lit_edge if keep else g("out", t, lit_edge))
            tree_parts.append(life(lit, t_in, None if keep else t))
            if not keep:
                tree_parts.append(g("fade", t, node(pos, v, "done")))
        elif e[0] == "leaf" and show_leaf:
            tree_parts.append(mark(pos, e[1], e[3], t))
    # frames still on the stack at the end of this scene
    for v in stack:
        t_in, depth, need = pushed[v]
        y = 194 - depth * 40
        frame = (f'<rect x="242" y="{y}" width="102" height="32" rx="7" fill="{LIME if depth == 0 else LW}"/>'
                 f'<text x="293" y="{y + 21}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">{v} · need {need}</text>')
        frame_parts.append(g("up", t_in, frame))
        if v in PARENT:
            tree_parts.append(edge(pos, v, LIME, 4, "draw", t_in))
        tree_parts.append(g("fade", t_in, node(pos, v, "path")))
    # edges go under the nodes: put lit edges first
    tree_parts.sort(key=lambda s: 0 if "<path" in s and "<circle" not in s else 1)
    out += tree_parts + frame_parts
    if end_label:
        out.append(txt(293, 214, end_label, 14, LIME, extra=' font-weight="600"', cls="fade", d=end_t))
    return "\n".join(out)

# ---------- Cover ----------
cov = [base_tree(NARROW)]
for v in (2, 1):
    cov.append(edge(NARROW, v, LIME, 4))
cov += [node(NARROW, v, "path") for v in (4, 2, 1)]
cov.append(f'<rect x="234" y="34" width="118" height="200" rx="12" fill="{P}"/>')
cov.append(txt(293, 56, "call stack", 13, MUT, extra=' font-weight="600"'))
for depth, v in enumerate((4, 2, 1)):
    y = 194 - depth * 40
    cov.append(g("up", 0.3 + 0.35 * depth,
                 f'<rect x="242" y="{y}" width="102" height="32" rx="7" fill="{LIME if depth == 0 else LW}"/>'
                 f'<text x="293" y="{y + 21}" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">call {v}</text>'))
cov.append(caption("Down one branch, then back up.", 1.6, y=272))
figs["Cover"] = "\n".join(cov)

# ---------- The question ----------
q = []
for k, level in enumerate(([4], [2, 7], [1, 3, 5, 9])):
    d = 0.2 + 0.4 * k
    q.insert(0, g("fade", d, "".join(edge(FULL, v) for v in level if v in PARENT)) if k else "")
    q.append(g("up", d, "".join(node(FULL, v, r=20, fs=17) for v in level)))
q.append(txt(FULL[4][0] + 34, FULL[4][1] + 5, "root", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=1.6))
q.append(g("fade", 2.0, f'<path d="M40 232 H320" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 4"/>'))
q.append(txt(180, 248, "leaves: no children", 13, LIME, extra=' font-weight="600"', cls="fade", d=2.0))
q.append(g("pop", 2.6, f'<rect x="64" y="256" width="232" height="34" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                        f'<text x="180" y="281" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{LW}">root to leaf = <tspan fill="{LIME}">16</tspan>?</text>'))
figs["TheQuestion"] = "\n".join(q)

# ---------- The obvious way: always take the bigger child ----------
GREEDY = greedy_bigger_child(example())
assert GREEDY == [4, 7, 9]
c = 3
t_g = increasing([at(c, "four then", default=3.2), at(c, "then seven", default=3.9), at(c, "then nine", default=4.6),
                  at(c, "makes twenty", default=5.3), at(c, "this shortcut says no", default=6.4),
                  at(c, "but four", default=7.6), at(c, "make sixteen", default=8.8)], 0.3)
bc = [base_tree(FULL, r=20, fs=17)]
# greedy path, in coral once it fails
for k, v in enumerate(GREEDY):
    if v in PARENT:
        bc.append(g("out", t_g[5], edge(FULL, v, LW, 4, "draw", t_g[k])))
    lit = life(node(FULL, v, "path", 20, 17), t_g[k])
    bc.append(lit if v == 4 else g("out", t_g[5], lit))
bc.append(g("fade", t_g[3], node(FULL, 9, "bad", 20, 17)))
ring = f'<circle cx="{FULL[9][0]:g}" cy="{FULL[9][1]:g}" r="26" fill="none" stroke="{LW}" stroke-width="3"/>'
bc.append(walk(g("fade", t_g[0], ring), path_hops([FULL[4], FULL[7], FULL[9]], t_g[1:3])))
# the missed path
for v in (7, 5):
    bc.append(edge(FULL, v, LIME, 4, "draw", t_g[5] + 0.3 * (v == 5)))
for v in (4, 7, 5):
    bc.append(g("pop", t_g[5] + 0.3 * (v == 5), node(FULL, v, "path", 20, 17)))
bc.append(txt(FULL[9][0], FULL[9][1] + 44, "bigger", 13, MUT, cls="fade", d=t_g[2]))
bc.append(swap_list(180, 262, [(t_g[0], "4", LW), (t_g[1], "4 + 7 = 11", LW), (t_g[2], "4 + 7 + 9 = 20", LW),
                               (t_g[4], "20 is too big: no path? ✗", CORAL), (t_g[6], "4 + 7 + 5 = 16 ✓", LIME)], fs=17, code=False))
bc.append(caption("It never looked back.", t_g[6] + 1.0, y=290, color=MUT))
figs["BiggerChild"] = "\n".join(bc)

# ---------- Think first: a dead end only rules out the last step ----------
de = [base_tree(FULL, r=20, fs=17)]
for k, v in enumerate((4, 2, 1)):
    d = 0.4 + 0.4 * k
    if v in PARENT:
        de.append(edge(FULL, v, LIME, 4, "draw", d))
    de.append(g("fade", d, node(FULL, v, "path", 20, 17)))
de.append(g("fade", 1.8, node(FULL, 1, "bad", 20, 17)))
de.append(txt(FULL[1][0], FULL[1][1] + 40, "4 + 2 + 1 = 7 ✗", 13, CORAL, extra=' font-weight="600"', cls="fade", d=1.8))
de.append(g("fade", 2.6, f'<circle cx="{FULL[2][0]:g}" cy="{FULL[2][1]:g}" r="26" fill="none" stroke="{LIME}" stroke-width="3"/>'))
de.append(txt(FULL[2][0] - 34, FULL[2][1] - 24, "still fine", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=2.6))
de.append(g("fade", 3.2, f'<path d="M{FULL[2][0] + 14:g} {FULL[2][1] + 14:g} L{FULL[3][0] - 10:g} {FULL[3][1] - 14:g}" stroke="{LW}" stroke-width="3" stroke-dasharray="5 5" stroke-linecap="round"/>'))
de.append(txt(FULL[3][0], FULL[3][1] + 46, "next?", 15, LW, extra=' font-weight="600"', cls="pop", d=3.4))
de.append(caption("Only the last step failed.", 4.0, y=282))
figs["DeadEnd"] = "\n".join(de)

# ---------- The idea: go deep first (walker ring on the full tree) ----------
c = 6
TOUR_NODES = [4, 2, 1, 2, 3, 2, 4, 7, 5, 7, 9, 7, 4]
first = [at(c, "from a node", default=4.0), at(c, "left child", default=5.0), at(c, "keep going down", default=6.0),
         at(c, "back up", default=8.4), at(c, "take the branch", default=9.6)]
rest_start, rest_end = first[-1] + 0.8, speech_end(c, default=14.0) + 1.2
n_rest = len(TOUR_NODES) - 1 - 4
rest = [rest_start + k * (rest_end - rest_start) / max(1, n_rest - 1) for k in range(n_rest)]
hop_t = increasing(first[1:] + rest, 0.45)
gd = [base_tree(FULL, r=20, fs=17)]
seen = {4: first[0]}
for k, v in enumerate(TOUR_NODES[1:]):
    if v not in seen:
        seen[v] = hop_t[k] + 0.4
order = sorted(seen, key=seen.get)
assert order == [4, 2, 1, 3, 7, 5, 9]
for v in order:
    if v in PARENT:
        gd.append(edge(FULL, v, LIME, 4, "draw", seen[v] - 0.4))
for n, v in enumerate(order, 1):
    x, y = FULL[v]
    gd.append(g("fade", seen[v], node(FULL, v, "path", 20, 17)))
    gd.append(g("pop", seen[v], f'<circle cx="{x - 22:g}" cy="{y - 20:g}" r="10" fill="{P}" stroke="{LIME}" stroke-width="1.5"/>'
                                f'<text x="{x - 22:g}" y="{y - 15.5:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{LIME}">{n}</text>'))
ring = f'<circle cx="{FULL[4][0]:g}" cy="{FULL[4][1]:g}" r="27" fill="none" stroke="{LW}" stroke-width="3"/>'
gd.append(walk(g("fade", first[0], ring), path_hops([FULL[v] for v in TOUR_NODES], hop_t)))
gd.append(txt(FULL[1][0], FULL[1][1] + 44, "leaf: back up", 13, MUT, cls="fade", d=hop_t[1] + 0.3))
gd.append(caption("Every node, once, branch by branch.", hop_t[-1] + 0.5, y=284))
figs["GoDeep"] = "\n".join(gd)

# ---------- Why it works: the call stack grows and shrinks ----------
c = 7
cs_events = [e for e in EVENTS[:6] if e[0] != "leaf"]   # push 4, push 2, push 1, pop 1, push 3
assert [(e[0], e[1]) for e in cs_events] == [("push", 4), ("push", 2), ("push", 1), ("pop", 1), ("push", 3)]
cs_t = increasing([at(c, "each node is", default=3.0), at(c, "a call for a child", default=5.0),
                   at(c, "sits on top", default=6.0), at(c, "pops off", default=8.6), at(c, "carries on", default=9.8)], 0.5)
figs["CallStack"] = stack_scene(cs_events, cs_t, show_leaf=False) + "\n" + caption("Push going down. Pop coming back up.", cs_t[-1] + 0.8, y=270)

# ---------- The walk: the whole search, synced to the narration ----------
c = 8
phr = {("push", 4): ("call four", 1), ("push", 2): ("then two", 1), ("push", 1): ("then one", 1),
       ("leaf", 1): ("not ten", 1), ("pop", 1): ("so it pops", 1), ("push", 3): ("three is", 1),
       ("leaf", 3): ("not ten either", 1), ("pop", 3): ("so it pops", 2), ("pop", 2): ("so does two", 1),
       ("push", 7): ("seven needs", 1), ("push", 5): ("leaf five", 1), ("leaf", 5): ("needs five", 1)}
dflt = iter([3.0, 4.6, 6.2, 8.2, 9.0, 9.8, 11.0, 11.8, 12.6, 13.6, 15.0, 16.0])
wt = []
for e in EVENTS:
    key = (e[0], e[1])
    if key in phr:
        p, occ = phr[key]
        t = at(c, p, occ, default=next(dflt), end=(key == ("leaf", 5)))
        wt.append(t + (0.0 if key != ("pop", 2) else 0.15))
    else:
        wt.append(None)
t_found = at(c, "found", default=16.6)
k = 0
for i, e in enumerate(EVENTS):
    if wt[i] is None:      # the three true returns after "Found."
        wt[i] = t_found + 0.5 + 0.5 * k
        k += 1
wt = increasing(wt, 0.3)
w = [stack_scene(EVENTS, wt, end_label="returns true", end_t=wt[-1] + 0.3)]
w.append(txt(NARROW[9][0], NARROW[9][1] + 38, "never asked", 12, MUT, cls="fade", d=wt[-1] + 0.6))
msgs = []
for e, t in zip(EVENTS, wt):
    if e[0] == "push":
        msgs.append((t, f"call {e[1]}: need {e[2]}", LW))
    elif e[0] == "leaf":
        msgs.append((t, f"leaf {e[1]}: {e[1]} {'=' if e[3] else '≠'} {e[2]}", LIME if e[3] else CORAL))
    elif e[0] == "pop" and not e[2]:
        msgs.append((t, f"{e[1]} returns false: pop", MUT))
msgs.append((wt[-3] + 0.3, "true goes back up", LIME))
msgs.append((wt[-1] + 0.3, "4 + 7 + 5 = 16 ✓", LIME))
w.append(f'<rect x="8" y="246" width="344" height="42" rx="10" fill="{P}"/>')
w.append(swap_list(180, 273, msgs, fs=16, code=False))
figs["Walk"] = "\n".join(w)

# ---------- The cost: bars to scale ----------
c = 9
cost_t = increasing([at(c, "a million visits", default=4.0), at(c, "about twenty calls", default=9.0),
                     at(c, "one long line", default=11.0)], 0.6)
co = [txt(180, 26, "a tree of n = 1,000,000 nodes", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2)]
rows = [("visits", "at most 1,000,000", 328, LW, cost_t[0]),
        ("stack, balanced tree", "about 20", 3, LIME, cost_t[1]),
        ("stack, one long line", "1,000,000", 328, CORAL, cost_t[2])]
for k, (lab, val, wd, col, d) in enumerate(rows):
    y = 58 + k * 72
    co.append(txt(16, y, lab, 13, MUT, anchor="start", cls="fade", d=d - 0.2))
    co.append(f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y + 8}" width="{wd}" height="22" rx="{min(5, wd / 2):g}" fill="{col}"/>')
    co.append(txt(344 if wd > 100 else 28, y + 50 if wd > 100 else y + 25, val, 14, col, anchor="end" if wd > 100 else "start", extra=' font-weight="600"', cls="fade", d=d + 0.6))
co.append(caption("Time follows n. Memory follows the height.", cost_t[2] + 1.2, y=278))
figs["Cost"] = "\n".join(co)

# ---------- Code: path sum ----------
figs["CodePathSum"] = code_window(code_lines("has_path_sum"), y0=8, hl=(3, 6, 7)) + "\n" + \
    caption("or stops at the first True.", 2.2, y=262, color=MUT)

# ---------- Three orders: one walk, three moments ----------
c = 11
OP = layout(180, 34, 80, 44, 58)
TOUR = tour(example())
OFF = {"pre": (-25, 0), "in": (0, 25), "post": (25, 0)}
OCOL = {"pre": LIME, "in": LW, "post": CORAL}
t0 = at(c, "passes each node", default=3.0)
t1 = speech_end(c, default=15.0) - 0.6
tt = [t0 + k * (t1 - t0) / (len(TOUR) - 1) for k in range(len(TOUR))]
pts = [(OP[v][0] + OFF[kind][0], OP[v][1] + OFF[kind][1]) for kind, v in TOUR]
to = [base_tree(OP, r=16, fs=15)]
for v in VALS:
    for kind, (dx, dy) in OFF.items():
        to.append(f'<circle cx="{OP[v][0] + dx:g}" cy="{OP[v][1] + dy:g}" r="3.5" fill="{OCOL[kind]}"/>')
dot = f'<circle cx="{pts[-1][0]:g}" cy="{pts[-1][1]:g}" r="8" fill="none" stroke="{LW}" stroke-width="2.5"/>'
to.append(walk(g("fade", tt[0] - 0.3, dot), path_hops(pts, tt[1:])))
names = {"pre": "pre-order", "in": "in-order", "post": "post-order"}
count = {"pre": 0, "in": 0, "post": 0}
for r_, kind in enumerate(("pre", "in", "post")):
    y = 196 + r_ * 32
    to.append(f'<rect x="8" y="{y}" width="344" height="28" rx="8" fill="{P}"/>')
    to.append(f'<circle cx="24" cy="{y + 14}" r="5" fill="{OCOL[kind]}"/>')
    to.append(txt(36, y + 19, names[kind], 13, OCOL[kind], anchor="start", extra=' font-weight="600"'))
for (kind, v), t in zip(TOUR, tt):
    y = 196 + ("pre", "in", "post").index(kind) * 32
    x = 140 + count[kind] * 30
    count[kind] += 1
    to.append(txt(x, y + 20, str(v), 15, OCOL[kind], extra=' font-weight="600"', cls="pop", d=t + 0.1))
figs["ThreeOrders"] = "\n".join(to)

# ---------- Code: the three orders ----------
co2 = [code_window(code_lines("inorder"), y0=6, hl=(4,))]
rows = [("pre-order", "first", "4 2 1 3 7 5 9", LIME, MUT), ("in-order", "middle", "1 2 3 4 5 7 9", LW, LIME),
        ("post-order", "last", "1 3 2 5 9 7 4", CORAL, MUT)]
for k, (name, when, vals, col, vcol) in enumerate(rows):
    y = 182 + k * 38
    co2.append(g("up", 1.2 + 0.4 * k,
                 f'<rect x="8" y="{y}" width="344" height="32" rx="10" fill="{P}"/>'
                 f'<text x="20" y="{y + 21}" font-size="14" font-weight="600" fill="{col}">{name}</text>'
                 f'<text x="112" y="{y + 21}" font-size="13" fill="{MUT}">{when}</text>'
                 f'<text x="340" y="{y + 22}" text-anchor="end" class="code" font-size="14" font-weight="600" fill="{vcol}">{vals}</text>'))
co2.append(txt(164, 182 + 38 + 21, "sorted ✓", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=2.6))
figs["CodeOrders"] = "\n".join(co2)

# ---------- A second shape: your own stack ----------
c = 13
ST = stack_trace(example())
ops = [("push", ST[0][2][0])]
for (k0, _, s0), (k1, v1, s1) in zip(ST, ST[1:]):
    if k1 == "pop":
        assert s0[:-1] == s1 and s0[-1] == v1
        ops.append(("pop", v1))
    else:
        assert s1[:len(s0)] == s0
        ops += [("push", v) for v in s1[len(s0):]]
assert ops[:6] == [("push", 4), ("pop", 4), ("push", 7), ("push", 2), ("pop", 2), ("push", 3)]
anch = [at(c, "keep a list", default=6.0), at(c, "pop a node", default=7.5), at(c, "push its right", default=9.5),
        at(c, "then its left", default=10.4), at(c, "goes next", default=12.4)]
# after "goes next", each step lands on its own words; pushes 3 and 1 share the gap after pop 2
rest_t = [None, None, at(c, "one and", default=17.0), at(c, "come out", default=17.6), at(c, "seven pushes", default=18.6),
          at(c, "nine then", default=19.2), at(c, "then five", default=19.7), at(c, "so five", default=20.6),
          at(c, "before nine", default=21.4) + 0.3]
assert [o for o, _ in ops[len(anch):]] == ["push", "push", "pop", "pop", "pop", "push", "push", "pop", "pop"]
ot = list(anch) + rest_t
ot[5] = ot[4] + (ot[7] - ot[4]) / 3
ot[6] = ot[4] + 2 * (ot[7] - ot[4]) / 3
ot = increasing(ot, 0.15)
os_ = [base_tree(NARROW)]
os_.append(f'<rect x="234" y="34" width="118" height="200" rx="12" fill="{P}"/>')
os_.append(txt(293, 56, "your stack", 13, MUT, extra=' font-weight="600"'))
os_.append(f'<rect x="8" y="246" width="344" height="42" rx="10" fill="{P}"/>')
os_.append(txt(22, 272, "out", 13, MUT, anchor="start", extra=' font-weight="600"'))
stack, written = [], 0
for (op, v), t in zip(ops, ot):
    if op == "push":
        stack.append((v, t))
    else:
        v2, t_in = stack.pop()
        assert v2 == v
        y = 194 - len(stack) * 40
        item = (f'<rect x="242" y="{y}" width="102" height="32" rx="7" fill="{LW}"/>'
                f'<text x="293" y="{y + 22}" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">{v}</text>')
        os_.append(life(item, t_in, t, "up"))
        os_.append(g("fade", t, node(NARROW, v, "path")))
        os_.append(txt(72 + written * 38, 273, str(v), 17, LIME, extra=' font-weight="600"', cls="pop", d=t + 0.15))
        written += 1
assert not stack and written == 7
os_.append(txt(293, 214, "empty: done", 13, LIME, extra=' font-weight="600"', cls="fade", d=ot[-1] + 0.4))
figs["OwnStack"] = "\n".join(os_)

# ---------- Code: the stack version ----------
figs["CodeStack"] = code_window(code_lines("preorder_stack"), y0=8, hl=(6, 7, 8, 9))

# ---------- Where it shows up ----------
def panel(y, title, body, d):
    return g("up", d, f'<rect x="8" y="{y}" width="344" height="88" rx="10" fill="{P}"/>'
                      f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}')

def mini(x0, y0, labels, states=None, d0=None, order=None, only=VALS):
    """A mini tree; labels maps 4,2,7,1,3,5,9 to what is shown."""
    pos = layout(x0, y0, 34, 17, 26)
    states = states or {}
    out = [edge(pos, v, MUT, 1.5) for v in PARENT if v in only]
    for v in only:
        st = states.get(v, "on")
        fill, ink = NODE_STYLE[st]
        x, y = pos[v]
        body = (f'<circle cx="{x:g}" cy="{y:g}" r="10" fill="{fill}"/>'
                f'<text x="{x:g}" y="{y + 4.5:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{ink}">{esc(str(labels[v]))}</text>')
        out.append(g("pop", d0 + 0.25 * order.index(v), body) if order else body)
    return "".join(out)

def lines2(y, a, b):
    return txt(22, y + 50, a, 14, LW, anchor="start", extra=' font-weight="600"') + txt(22, y + 72, b, 13, MUT, anchor="start")

TX = 288
v1 = mini(TX, 16, {v: v for v in VALS}, {4: "path", 2: "path", 3: "path"}) + lines2(4, "sum 9: save 4, 2, 3", "the path is the stack")
sizes = {4: 7, 2: 3, 7: 3, 1: 1, 3: 1, 5: 1, 9: 1}
v2 = mini(TX, 110, sizes, {v: "path" for v in VALS}, d0=1.0, order=[1, 3, 2, 5, 9, 7, 4]) + lines2(98, "size = 1 + children's sizes", "post-order: children first")
expr = {4: "+", 2: "×", 7: "4", 1: "2", 3: "3"}
v3 = mini(TX, 204, expr, only=[4, 2, 7, 1, 3]) + lines2(192, "+ × 2 3 4", "pre-order: no brackets")
figs["Variants"] = "\n".join([
    panel(4, "Every path with a sum", v1, 0.2),
    panel(98, "Size of every subtree", v2, 0.8),
    panel(192, "Write a formula tree", v3, 2.8),
])

# ---------- Spot it ----------
items = ["A tree, or anything nested", "Paths from the root to a leaf", "Answers built from the children"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 52
    sp.append(g("up", 0.2 + 0.35 * k, f'<rect x="8" y="{y}" width="344" height="44" rx="10" fill="{P}"/>'
                                     f'<text x="32" y="{y + 29}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
                                     f'<text x="58" y="{y + 28}" font-size="15" fill="{LW}">{esc(it)}</text>'))
sp.append(g("pop", 1.5, f'<rect x="8" y="182" width="344" height="100" rx="12" fill="{LIME}"/>'
                        f'<text x="180" y="208" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
                        f'<text x="180" y="236" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">What does this call pass down?</text>'
                        f'<text x="180" y="262" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">What does it hand back up?</text>'))
figs["SpotIt"] = "\n".join(sp)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "None" not in body.replace(">None<", ""), name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
