"""Generate the k-way-merge short's figures (inner SVG only, no braces).

    python3 -I scripts/patterns/k-way-merge/figures.py src/components/shorts/figures/k-way-merge

The traces come from the tested module k_way_merge.py. The walk timings come from the narration's
word timings (public/shorts/k-way-merge/audio/manifest.json) when it exists.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from k_way_merge import (merge_k, smallest_range, kth_smallest, scan_merge, push_trace,  # noqa: E402
                         merge_trace, range_trace)

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W, C = LIME, LW, MUT

LISTS = [[2, 6, 9], [1, 7, 8], [3, 4, 10]]
NAMES = "ABC"
MERGED = merge_k(LISTS)
TRACE = merge_trace(LISTS)
assert MERGED == [1, 2, 3, 4, 6, 7, 8, 9, 10]
RLISTS = [[1, 9, 14], [5, 10, 20], [8, 12, 16]]
RTRACE = range_trace(RLISTS)
assert smallest_range(RLISTS) == (8, 10)

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "k-way-merge", "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None
missing = []

def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def at(card, phrase, occ=1, default=1.0, end=False, word=0):
    """Start time of word `word` of a phrase in a card's narration (title + text). Card 1 is the cover."""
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
    return c["words"][i + len(p) - 1][1] if end else c["words"][i + word][0]

def increasing(ts, gap=0.0, name=""):
    assert all(b - a >= gap for a, b in zip(ts, ts[1:])), (name, ts)
    return ts

# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def caption(text, d, y=286, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'

def walk(inner, hops):
    """hops: (delay, dx, dy) in time order; each is the offset before that hop."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out

def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", code=False, anchor="middle", fills=None):
    parts = []
    k_cls = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        el = f'<text class="{k_cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = g("out", times[k + 1] - 0.32, el)  # gone (0.3s) before the next value fades in
        parts.append(el)
    return "\n".join(parts)

def code_window(lines, y0=6, h=None, fs=13, lh=19, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (44 + (len(lines) - 1) * lh + 14)
    assert y0 + h <= 294, ("code window too tall", y0 + h)
    hl_d = hl_d if hl_d is not None else d0 + 0.1 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl_d:.2f}s" x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", parts, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

# ---------- the board: three lists, a three-slot heap, the merged row ----------
CW, CH = 34, 30                      # chip size
LX = [62, 102, 142]                  # list cell centres
LY = [34, 74, 114]                   # list row centres
HP = [(282, 46), (240, 112), (324, 112)]   # heap slots: root, left, right (the heap list's order)
HR = 24
MX = [24 + 39 * k for k in range(9)]       # merged row centres
MY = 206

CHIP_STYLE = {"on": (LW, G, MID), "hit": (LIME, G, G), "off": (MID, MUT, MUT), "bad": (CORAL, INK, INK)}

def chip(x, y, v, name=None, state="on"):
    fill, ink, tag = CHIP_STYLE[state]
    body = f'<rect x="{x - CW / 2:g}" y="{y - CH / 2:g}" width="{CW}" height="{CH}" rx="6" fill="{fill}"/>'
    if name:
        body += (f'<text x="{x - 4:g}" y="{y + 5.5:g}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{ink}">{v}</text>'
                 f'<text x="{x + 11:g}" y="{y + 5:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{tag}">{name}</text>')
    else:
        body += f'<text x="{x:g}" y="{y + 5.5:g}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{ink}">{v}</text>'
    return body

def slot(x, y, w=CW, h=CH):
    return f'<rect x="{x - w / 2:g}" y="{y - h / 2:g}" width="{w}" height="{h}" rx="6" fill="none" stroke="{MID}" stroke-width="1.5"/>'

def list_frame(d=None, labels=True):
    body = []
    for i in range(3):
        if labels:
            body.append(txt(22, LY[i] + 5, NAMES[i], 15, MUT, extra=' font-weight="600"'))
        body += [slot(LX[j], LY[i]) for j in range(3)]
    s = "\n".join(body)
    return g("fade", d, s) if d is not None else s

def heap_frame(d=None, label=True, root_ring=True):
    (x0, y0), (x1, y1), (x2, y2) = HP
    body = []
    for (xa, ya) in (HP[1], HP[2]):
        dx, dy = xa - x0, ya - y0
        L = (dx * dx + dy * dy) ** 0.5
        body.append(f'<line x1="{x0 + dx / L * HR:g}" y1="{y0 + dy / L * HR:g}" x2="{xa - dx / L * HR:g}" y2="{ya - dy / L * HR:g}" stroke="{MID}" stroke-width="2.5" stroke-linecap="round"/>')
    for k, (x, y) in enumerate(HP):
        col = LIME if (k == 0 and root_ring) else MID
        body.append(f'<circle cx="{x}" cy="{y}" r="{HR}" fill="{P}" stroke="{col}" stroke-width="2"/>')
    if label:
        body.append(txt(282, 158, "min-heap", 13, MUT, extra=' font-weight="600"'))
        body.append(txt(318, 26, "top", 12, LIME, anchor="start"))
    s = "\n".join(body)
    return g("fade", d, s) if d is not None else s

def merged_frame(d=None, n=9, label="merged"):
    body = [txt(8, MY - 24, label, 13, MUT, anchor="start")] + [slot(MX[k], MY) for k in range(n)]
    s = "\n".join(body)
    return g("fade", d, s) if d is not None else s

def lpos(i, j):
    return (LX[j], LY[i])

def chip_path(i, j, path, state="on", show=None):
    """path: [pos0, (t1, pos1), (t2, pos2), ...]. Drawn at its last position, walked there."""
    pos0, rest = path[0], path[1:]
    hops, prev = [], pos0
    last_t = -9
    for t, pos in rest:
        assert t >= last_t + 0.5, ("hops too close", (i, j), path)
        hops.append((t, prev[0] - pos[0], prev[1] - pos[1]))
        prev, last_t = pos, t
    x, y = prev
    el = walk(chip(x, y, LISTS[i][j], NAMES[i], state), hops)
    return g("fade", show, el) if show is not None else el

def merge_scene(t_pop, t_push, start="heap", mid=False, steps=None, extra_hold=0.55):
    """Chips for the merge walk. t_pop[k], t_push[k]: times of pop k and push k (None: no push).
    start="heap": the fronts begin in the heap. mid: also show the heap after the pop, before the push.
    Returns (chip elements, status texts and times)."""
    steps = TRACE if steps is None else steps
    H0 = push_trace(LISTS)[-1]
    paths = {(i, j): [lpos(i, j)] for i in range(3) for j in range(3)}
    where = {}
    for s, (v, i, j) in enumerate(H0):
        paths[(i, j)] = [HP[s]]
        where[(i, j)] = s
    status, st_t = [], []
    def settle(heap, t):
        for s, (v, i, j) in enumerate(heap):
            if where.get((i, j)) != s:
                prev_t = paths[(i, j)][-1][0] if len(paths[(i, j)]) > 1 else -9
                paths[(i, j)].append((max(t, prev_t + 0.5), HP[s]))
                where[(i, j)] = s
    for k, (v, i, pushed, after_pop, after_push) in enumerate(steps):
        j = LISTS[i].index(v)
        tp = t_pop[k]
        paths[(i, j)].append((tp, (MX[k], MY)))
        where.pop((i, j))
        if pushed is None:
            nxt_pop = t_pop[k + 1] if k + 1 < len(steps) else None
            if nxt_pop is None or nxt_pop - tp >= extra_hold + 0.6:
                settle(after_pop, tp + extra_hold)   # else the next chip leaves straight from its slot
            status.append(f"pop {v}: {NAMES[i]} is empty" if j == len(LISTS[i]) - 1 else f"pop {v}")
            st_t.append(tp)
            continue
        status.append(f"pop {v} from {NAMES[i]}")
        st_t.append(tp)
        tq = t_push[k]
        if mid:
            settle(after_pop, tp + extra_hold)
        # the pushed chip flies from its list to its slot
        s_new = [x[1:] for x in after_push].index((i, j + 1))
        paths[(i, j + 1)].append((tq, HP[s_new]))
        where[(i, j + 1)] = s_new
        settle(after_push, tq)
        status.append(f"push {pushed} from {NAMES[i]}")
        st_t.append(tq)
    return paths, status, st_t

def draw_paths(paths, states=None, only=None):
    states = states or {}
    out = []
    for (i, j), path in paths.items():
        if only and (i, j) not in only:
            continue
        out.append(chip_path(i, j, path, states.get((i, j), "on")))
    return out

figs = {}

# ---------- Cover: a mid-merge snapshot (three pops done) ----------
snap = TRACE[2]                                  # after popping 1, 2, 3 and pushing 4
heap3 = snap[4]
cov = [list_frame(), heap_frame(label=False), merged_frame(n=9, label="")]
in_heap = {(i, j): s for s, (v, i, j) in enumerate(heap3)}
done = {}
for k in range(3):
    v, i = TRACE[k][0], TRACE[k][1]
    done[(i, LISTS[i].index(v))] = k
for i in range(3):
    for j in range(3):
        if (i, j) in in_heap:
            x, y = HP[in_heap[(i, j)]]
            cov.append(g("pop", 0.6 + 0.15 * in_heap[(i, j)], chip(x, y, LISTS[i][j], NAMES[i], "hit" if in_heap[(i, j)] == 0 else "on")))
        elif (i, j) in done:
            cov.append(g("up", 0.9 + 0.12 * done[(i, j)], chip(MX[done[(i, j)]], MY, LISTS[i][j], NAMES[i])))
        else:
            cov.append(chip(LX[j], LY[i], LISTS[i][j], NAMES[i]))
cov.append(f'<path class="draw" style="--d:.3s" pathLength="1" d="M168 74 H216 m-8 -7 l8 7 l-8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>')
cov.append(f'<path class="draw" style="--d:.7s" pathLength="1" d="M282 72 C282 150 200 150 140 180 m4 -10 l-4 10 l11 1" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>')
cov.append(caption("One front per list. Smallest on top.", 1.3, y=262))
figs["Cover"] = "\n".join(cov)

# ---------- The problem: three sorted lists, nine empty slots ----------
q = [list_frame(d=0.1)]
for i in range(3):
    q.append(g("up", 0.3 + 0.25 * i, "".join(chip(LX[j], LY[i], LISTS[i][j], NAMES[i]) for j in range(3))))
q.append(txt(170, LY[1] + 5, "each sorted", 13, MUT, anchor="start", cls="fade", d=1.1))
q.append(f'<path class="draw" style="--d:1.1s" pathLength="1" d="M170 {LY[0] + 6} H260 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>')
q.append(merged_frame(d=1.5, label="merged"))
q.append(g("fade", 1.8, "".join(txt(MX[k], MY + 6, "?", 16, MUT, extra=' font-weight="600"') for k in range(9))))
q.append(caption("One sorted list of all nine.", 2.3, y=262))
figs["TheQuestion"] = "\n".join(q)

# ---------- The obvious way: look at every front, take the smallest ----------
T_LOOK = [at(3, "look at all", default=3.2), None, None]
T_LOOK[1], T_LOOK[2] = T_LOOK[0] + 0.45, T_LOOK[0] + 0.9
T_TAKE = at(3, "take the smallest", default=5.4)
T_THREE = at(3, "three looks", default=7.2)
T_THOUS = at(3, "a thousand looks", default=9.5)
increasing([T_LOOK[0], T_LOOK[2], T_TAKE, T_THREE, T_THOUS], 0.2, "every-front")
ef = [list_frame(), merged_frame(n=9)]
for i in range(3):
    for j in range(3):
        if (i, j) == (1, 0):
            continue
        ef.append(chip(LX[j], LY[i], LISTS[i][j], NAMES[i]))
ef.append(chip_path(1, 0, [lpos(1, 0), (T_TAKE + 0.4, (MX[0], MY))], "hit"))
frame = f'<rect x="{LX[0] - 22}" y="{LY[2] - 20}" width="44" height="40" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
ef.append(g("fade", T_LOOK[0] - 0.3, walk(frame, [(T_LOOK[1], 0, -40), (T_LOOK[2], 0, -40)])))
ef.append(txt(262, 30, "fronts looked at", 13, MUT, cls="fade", d=T_LOOK[0] - 0.3))
for k, t in enumerate(T_LOOK):                   # one pip per front looked at, they add up
    ef.append(g("pop", t, f'<circle cx="{238 + 24 * k}" cy="62" r="9" fill="{LW}"/>'))
ef.append(txt(262, 92, "3 looks", 15, LW, extra=' font-weight="600"', cls="fade", d=T_LOOK[2] + 0.3))
ef.append(txt(262, 116, "smallest: 1", 15, LIME, extra=' font-weight="600"', cls="fade", d=T_TAKE))
ef.append(txt(180, 252, "3 lists: 3 looks per number", 14, LW, extra=' font-weight="600"', cls="fade", d=T_THREE))
ef.append(txt(180, 280, "1,000 lists: 1,000 looks per number", 15, CORAL, extra=' font-weight="600"', cls="fade", d=T_THOUS))
figs["EveryFront"] = "\n".join(ef)

# ---------- Think first: only B's front changed ----------
wc = [list_frame(), merged_frame(n=9)]
for i in range(3):
    for j in range(3):
        if (i, j) == (1, 0):
            continue
        front = j == (1 if i == 1 else 0)
        wc.append(chip(LX[j], LY[i], LISTS[i][j], NAMES[i], "hit" if (front and i == 1) else "on"))
wc.append(chip(MX[0], MY, 1, "B", "off"))
for i in range(3):
    j = 1 if i == 1 else 0
    wc.append(g("fade", 0.4 + 0.15 * i, f'<rect x="{LX[j] - 21}" y="{LY[i] - 19}" width="42" height="38" rx="9" fill="none" stroke="{LIME if i == 1 else MUT}" stroke-width="2"/>'))
T_B = at(4, "now b's front", default=1.6)
T_AC = at(4, "the fronts of a", default=3.0)
wc.append(txt(196, LY[1] + 5, "new front: 7", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=T_B))
wc.append(txt(196, LY[0] + 5, "same as before", 14, MUT, anchor="start", cls="fade", d=T_AC))
wc.append(txt(196, LY[2] + 5, "same as before", 14, MUT, anchor="start", cls="fade", d=T_AC + 0.2))
wc.append(caption("Look at all three again?", at(4, "do you really", default=4.6), y=262))
figs["WhatChanged"] = "\n".join(wc)

# ---------- The idea: push the three fronts into a min-heap ----------
T_P = [at(6, "two one and three", default=4.5, word=w) for w in range(3)]
T_P = [T_P[0], T_P[1], T_P[2] + 0.15]
T_P = increasing([T_P[0], max(T_P[1], T_P[0] + 0.6), max(T_P[2], T_P[0] + 1.2)], 0.5, "heap-idea")
T_TOP = at(6, "one ends up", default=6.0)
hi = [list_frame(), heap_frame(d=0.3)]
for i in range(3):
    for j in range(1, 3):
        hi.append(chip(LX[j], LY[i], LISTS[i][j], NAMES[i]))
# real heappush order: 2 -> [2]; 1 -> [1, 2]; 3 -> [1, 2, 3]
assert [[v for v, _, _ in s] for s in push_trace(LISTS)] == [[2], [1, 2], [1, 2, 3]]
hi.append(chip_path(0, 0, [lpos(0, 0), (T_P[0], HP[0]), (T_P[1], HP[1])]))
hi.append(chip_path(1, 0, [lpos(1, 0), (T_P[1], HP[0])]))
hi.append(chip_path(2, 0, [lpos(2, 0), (T_P[2], HP[2])]))
hi.append(g("pop", T_TOP, f'<circle cx="{HP[0][0]}" cy="{HP[0][1]}" r="{HR + 5}" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
hi.append(txt(180, 214, "smallest item always on top", 15, LW, extra=' font-weight="600"', cls="fade", d=at(6, "a min-heap always", default=1.6)))
hi.append(txt(180, 240, "add or remove: about log k steps", 14, MUT, cls="fade", d=at(6, "adding or removing", default=3.0)))
hi.append(caption("1 ends up on top.", T_TOP + 0.2, y=280))
figs["HeapIdea"] = "\n".join(hi)

# ---------- Why it works: pop the top, push from the same list ----------
T_POP = at(7, "pop the top one", default=3.0, word=3)
T_SEV = at(7, "next number seven", default=5.2, word=2)
T_TWO = at(7, "two is on top", default=6.5)
paths, status, st_t = merge_scene([T_POP], [T_SEV], mid=True, steps=TRACE[:1], extra_hold=0.6)
pp = [list_frame(), heap_frame(), merged_frame(n=9)]
pp += draw_paths(paths)
pp.append(swap_text(180, 252, status, st_t, fs=15, fill=LW))
pp.append(g("pop", T_TWO, f'<circle cx="{HP[0][0]}" cy="{HP[0][1]}" r="{HR + 5}" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
pp.append(caption("Now 2 is on top.", T_TWO + 0.2, y=284))
figs["PopPush"] = "\n".join(pp)

# ---------- Why it works: nothing smaller hides behind a front ----------
fo = [list_frame()]
for i in range(3):
    fo.append(chip(LX[0], LY[i], LISTS[i][0], NAMES[i], "hit"))
    fo.append(g("fade", 0.8 + 0.3 * i, "".join(chip(LX[j], LY[i], LISTS[i][j], NAMES[i], "on") for j in (1, 2))))
    fo.append(txt(180, LY[i] + 5, f"{LISTS[i][1]}, {LISTS[i][2]} ≥ {LISTS[i][0]}", 15, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.9 + 0.3 * i))
fo.append(txt(180, 164, "the fronts: 2, 1, 3", 14, MUT, cls="fade", d=2.0))
fo.append(g("pop", 2.4, f'<rect x="90" y="182" width="180" height="44" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          f'<text x="180" y="210" text-anchor="middle" font-size="16" font-weight="600" fill="{LW}">smallest left: <tspan fill="{LIME}">1</tspan></text>'))
fo.append(caption("The smallest left is always a front.", 2.9, y=266))
figs["FrontsOnly"] = "\n".join(fo)

# ---------- The walk: nine pops ----------
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
t_pop, t_push = [], []
for k, (v, i, pushed, _, _) in enumerate(TRACE):
    if pushed is not None:
        t_pop.append(at(9, f"pop {WORDS[v]}", default=2.0 + 1.6 * k, word=1))
        t_push.append(at(9, f"push {WORDS[pushed]}", default=2.8 + 1.6 * k, word=1))
    else:
        t_push.append(None)
tail = at(9, "pop eight nine and ten", default=14.0, word=1)
t_pop += [tail, at(9, "pop eight nine and ten", default=14.6, word=2), at(9, "pop eight nine and ten", default=15.2, word=4)]
increasing(t_pop, 0.35, "walk pops")
paths, status, st_t = merge_scene(t_pop, t_push)
wk = [list_frame(), heap_frame(), merged_frame(n=9)]
wk += draw_paths(paths)
# one status line per step, shown from its pop to the next pop; the fast tail gets one line
step_txt, step_t = [], []
for k, (v, i, pushed, _, _) in enumerate(TRACE):
    if pushed is not None:
        step_txt.append(f"pop {v}, push {pushed} from {NAMES[i]}")
        step_t.append(t_pop[k])
step_txt.append("lists empty: pop 8, 9, 10")
step_t.append(t_pop[6])
assert [v for v, _, p, _, _ in TRACE[6:]] == [8, 9, 10] and all(p is None for _, _, p, _, _ in TRACE[6:])
increasing(step_t, 0.9, "walk status")
wk.append(swap_text(180, 254, step_txt, step_t, fs=15, fill=LW, final_fill=LW))
wk.append(caption("9 pops, 9 numbers, all in order.", t_pop[-1] + 1.0, y=284))
figs["Walk"] = "\n".join(wk)

# ---------- The cost: bars to scale, n = 100,000 numbers in k = 1,000 lists ----------
N, KL = 100_000, 1_000
SCAN = N * KL                      # every front looked at for every number
HEAP = N * 20                      # about 2 log2(k) comparisons per pick (Wikipedia), log2(1000) is about 10
w_heap = max(3, round(328 * HEAP / SCAN, 1))
figs["Cost"] = "\n".join([
    txt(180, 26, "100,000 numbers in 1,000 lists", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 64, "look at every front", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="72" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 118, "about 100,000,000 looks", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.2),
    txt(16, 152, "min-heap, about 20 per number", 13, MUT, anchor="start", cls="fade", d=1.5),
    f'<rect class="grow" style="--d:1.6s" x="16" y="160" width="{w_heap:g}" height="24" rx="2" fill="{LIME}"/>',
    txt(16 + w_heap + 10, 178, "about 2,000,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=1.8),
    f'<g class="up" style="--d:2.3s"><rect x="16" y="204" width="328" height="40" rx="10" fill="{P}"/>'
    f'<text x="180" y="229" text-anchor="middle" font-size="14" fill="{LW}">heap size: at most <tspan fill="{LIME}" font-weight="600">1,000</tspan> numbers</text></g>',
    caption("Bars drawn to scale.", 2.8, y=280, color=MUT),
])

# ---------- Code: merge (must match k_way_merge.py) ----------
figs["CodeMerge"] = code_window([
    (0, [("def ", K), ("merge_k(lists):", W)]),
    (1, [("heap = []", W)]),
    (1, [("for ", K), ("i, lst ", W), ("in ", K), ("enumerate(lists):", W)]),
    (2, [("if ", K), ("lst:", W)]),
    (3, [("heappush(heap, (lst[0], i, 0))", W)]),
    (1, [("merged = []", W)]),
    (1, [("while ", K), ("heap:", W)]),
    (2, [("val, i, j = heappop(heap)", LIME)]),
    (2, [("merged.append(val)", W)]),
    (2, [("if ", K), ("j + 1 < len(lists[i]):", W)]),
    (3, [("nxt = lists[i][j + 1]", W)]),
    (3, [("heappush(heap, (nxt, i, j + 1))", LIME)]),
    (1, [("return ", K), ("merged", W)]),
], y0=6, lh=19, hl=(7, 11))

# ---------- Second shape: the smallest range on a number line ----------
def nx(v):
    return 30 + v * 15

RY = [46, 88, 130]
AXIS_Y = 162

def number_line(d=0.1):
    body = [f'<line x1="{nx(0)}" y1="{AXIS_Y}" x2="{nx(20)}" y2="{AXIS_Y}" stroke="{MID}" stroke-width="2"/>']
    for v in range(0, 21, 5):
        body.append(f'<line x1="{nx(v)}" y1="{AXIS_Y - 4}" x2="{nx(v)}" y2="{AXIS_Y + 4}" stroke="{MID}" stroke-width="2"/>')
        body.append(txt(nx(v), AXIS_Y + 20, str(v), 12, MUT))
    for i in range(3):
        body.append(txt(12, RY[i] + 5, NAMES[i], 15, MUT, extra=' font-weight="600"'))
        body.append(f'<line x1="{nx(0)}" y1="{RY[i]}" x2="{nx(20)}" y2="{RY[i]}" stroke="{MID}" stroke-width="1" stroke-dasharray="3 5"/>')
    return g("fade", d, "\n".join(body))

def dot(v, i, state="on"):
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "off": (MID, MUT)}[state]
    return (f'<circle cx="{nx(v)}" cy="{RY[i]}" r="13" fill="{fill}"/>'
            f'<text x="{nx(v)}" y="{RY[i] + 4.5:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{v}</text>')

def band(lo, hi, stroke=MUT, fill=P, sw=2):
    # edges through the end dots' centres, so a neighbour one unit away stays outside
    return f'<rect x="{nx(lo)}" y="{RY[0] - 22}" width="{nx(hi) - nx(lo)}" height="{RY[2] - RY[0] + 44}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'

rq = [number_line()]
T_EX = at(12, "one to eight works", default=4.0)
rq.append(g("fade", T_EX, band(1, 8, LIME)))
for i in range(3):
    rq.append(g("up", 0.3 + 0.25 * i, "".join(dot(v, i) for v in RLISTS[i])))
rq.append(g("fade", T_EX + 0.3, "".join(dot(RLISTS[i][0], i, "hit") for i in range(3))))
rq.append(txt(180, 214, "1 to 8 holds 1, 5 and 8", 15, LW, extra=' font-weight="600"', cls="fade", d=T_EX + 0.5))
rq.append(txt(180, 240, "width 7", 14, MUT, cls="fade", d=T_EX + 0.8))
rq.append(caption("Can you find a tighter one?", at(12, "can you find", default=7.0), y=280))
figs["RangeQuestion"] = "\n".join(rq)

# ---------- Range walk: fronts move right, the range follows ----------
RW = {1: "one", 5: "five", 8: "eight", 9: "nine", 10: "ten", 12: "twelve", 14: "fourteen"}
HIW = {8: "eight", 9: "nine", 10: "ten", 12: "twelve", 14: "fourteen", 20: "twenty"}
t_rng = [at(13, "pop one", default=5.0, word=1),
         at(13, "pop five", default=7.0, word=1),
         at(13, "pop eight", default=8.6, word=1),
         at(13, "nine to twelve", default=10.5),
         at(13, "ten to fourteen", default=11.6),
         at(13, "twelve to twenty", default=12.7),
         at(13, "and fourteen to twenty", default=13.8, word=1)]
increasing(t_rng, 0.6, "range walk")
T_STOP = at(13, "so stop", default=16.0, word=1)
T_ANS = at(13, "the answer is", default=17.0)
rw = [number_line()]
# the current range: one band per step
for k, (lo, hi_, i, pushed, best) in enumerate(RTRACE):
    el = g("fade", t_rng[k], band(lo, hi_))
    nxt = t_rng[k + 1] if k + 1 < len(RTRACE) else T_ANS
    rw.append(g("out", nxt - 0.32, el))
# the best range, lime, updated when it improves
best_ts, best_vals = [], []
for k, (lo, hi_, i, pushed, best) in enumerate(RTRACE):
    if not best_vals or best != best_vals[-1]:
        best_ts.append(t_rng[k])
        best_vals.append(best)
for k, (b, t) in enumerate(zip(best_vals, best_ts)):
    el = g("fade", t + 0.1, band(b[0], b[1], LIME, "none", 3))
    if k + 1 < len(best_vals):
        el = g("out", best_ts[k + 1] - 0.22, el)
    rw.append(el)
# dots: used ones dim when popped
pop_t = {}
for k, (lo, hi_, i, pushed, best) in enumerate(RTRACE):
    pop_t[(i, lo)] = t_rng[k]
for i in range(3):
    for v in RLISTS[i]:
        rw.append(dot(v, i))
        if (i, v) in pop_t:
            rw.append(g("fade", pop_t[(i, v)] + 0.5, dot(v, i, "off")))
# front rings walk right along each row as numbers are pushed
for i in range(3):
    hops = []
    for k, (lo, hi_, ii, pushed, best) in enumerate(RTRACE):
        if ii == i and pushed is not None:
            j = RLISTS[i].index(lo)
            hops.append((t_rng[k] + 0.5, nx(RLISTS[i][j]) - nx(RLISTS[i][j + 1]), 0))
    last_v = RLISTS[i][len(hops)]
    ring = f'<circle cx="{nx(last_v)}" cy="{RY[i]}" r="17" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
    rw.append(g("fade", 0.6, walk(ring, hops)))
rw.append(swap_text(180, 214, [f"{lo} to {hi_}: width {hi_ - lo}" for lo, hi_, *_ in RTRACE], t_rng, fs=15, fill=LW, code=False))
rw.append(swap_text(180, 242, [f"best: {b[0]} to {b[1]}" for b in best_vals], best_ts, fs=15, fill=LIME))
rw.append(txt(180, 268, "14 was A's last: stop", 14, CORAL, extra=' font-weight="600"', cls="fade", d=T_STOP))
rw.append(caption("Answer: 8 to 10.", T_ANS, y=290))
figs["RangeWalk"] = "\n".join(rw)

# ---------- Code: smallest range, the loop (must match k_way_merge.py) ----------
figs["CodeRange"] = code_window([
    (0, [("def ", K), ("smallest_range(lists):", W)]),
    (1, [("...", MUT)]),
    (1, [("# heap holds the fronts, hi the max", MUT)]),
    (1, [("while ", K), ("True:", W)]),
    (2, [("lo, i, j = heappop(heap)", LIME)]),
    (2, [("if ", K), ("hi - lo < best[1] - best[0]:", W)]),
    (3, [("best = (lo, hi)", W)]),
    (2, [("if ", K), ("j + 1 == len(lists[i]):", W)]),
    (3, [("return ", K), ("best", W)]),
    (2, [("nxt = lists[i][j + 1]", W)]),
    (2, [("hi = max(hi, nxt)", W)]),
    (2, [("heappush(heap, (nxt, i, j + 1))", LIME)]),
], y0=10, lh=19, hl=(4, 11))

# ---------- Where it shows up: three panels ----------
def panel(y, title, body, d, h=82):
    return (f'<g class="up" style="--d:{d}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')

assert kth_smallest(LISTS, 4) == 4
kth = "".join(chip(40 + 38 * k, 4 + 52, v, None, "hit" if k == 3 else ("on" if k < 3 else "off")) for k, v in enumerate(MERGED[:7]))
kth += txt(318, 61, "stop", 14, CORAL, extra=' font-weight="600"')
ll_vals = [2, 6, 9]
ll = ""
for k, v in enumerate(ll_vals):
    x = 40 + 62 * k
    ll += chip(x, 96 + 52, v, None, "hit" if k == 0 else "on")
    if k < 2:
        ll += f'<path d="M{x + 19} 148 H{x + 41} m-6 -5 l6 5 l-6 5" fill="none" stroke="{LW}" stroke-width="2" stroke-linecap="round"/>'
ll += txt(250, 153, "push the node", 13, MUT, anchor="start")
files = ""
for k in range(3):
    x = 24 + 36 * k
    files += f'<path d="M{x} 222 h18 l8 8 v24 h-26 z" fill="{LW}"/><path d="M{x + 18} 222 v8 h8" fill="none" stroke="{MID}" stroke-width="1.5"/>'
files += f'<path d="M136 240 H176 m-7 -6 l7 6 l-7 6" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'
files += f'<rect x="188" y="230" width="150" height="20" rx="5" fill="{LIME}"/>'
files += txt(263, 245, "one sorted file", 13, G, extra=' font-weight="600"')
figs["Variants"] = "\n".join([
    panel(4, "4th smallest: stop after 4 pops", kth, 0.2),
    panel(94, "Sorted linked lists: heap the head nodes", ll, 0.9),
    panel(184, "Too big for memory: sort pieces, then merge", files, 1.6, h=90),
])

# ---------- Spot it ----------
items = ["Several sorted lists or files", "Read them together, in order", "A range or a rank across them"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 54
    sp.append(f'<g class="up" style="--d:{0.2 + 0.35 * k:.2f}s"><rect x="8" y="{y}" width="344" height="44" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 29}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 28}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:1.6s"><rect x="8" y="190" width="344" height="62" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="215" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="238" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">Which front is the smallest now?</text></g>')
sp.append(caption("Heap the fronts, pop, refill.", 2.2, y=282))
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    for tag in re.findall(r"<[^>]+>", body):
        assert tag.count(" class=") <= 1, (name, tag)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", f"(no manifest: default timings for {len(missing)} phrases)" if missing else "(timed from the manifest)")
