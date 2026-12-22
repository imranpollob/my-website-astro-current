"""Generate the lc-sliding-window-maximum short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-sliding-window-maximum/figures.py src/components/shorts/figures/lc-sliding-window-maximum
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json),
and every walk's states come from solution.py's traces.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import max_window, trace, trace_heap  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-sliding-window-maximum"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NUMS, K = [4, 2, 7, 5, 3, 1, 6, 2], 3
N = len(NUMS)
ANS = max_window(NUMS, K)
assert ANS == [7, 7, 7, 5, 6, 6]
B6 = ' font-weight="600"'

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0, end=False):
    """Start (or end) time of the nth occurrence of phrase in a card's narration (cover is card 1)."""
    if not CARDS:
        return 1.0
    c = CARDS[card - 1]
    ws = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(ws) - len(ph) + 1) if ws[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase)
    return c["words"][hits[nth] + (len(ph) - 1 if end else 0)][1 if end else 0]


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{max(d, 0):.2f}s{extra}">{inner}</g>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{B6 if bold else ""}>{esc(s)}</text>'


def code_txt(x, y, s, fs=16, fill=LW, anchor="middle"):
    return f'<text class="code" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{B6} fill="{fill}">{esc(s)}</text>'


def caption(s, d, y=284, color=LIME, fs=15):
    return txt(180, y, s, fs, color, bold=True, cls="fade", d=d)


def show(t0, t1, body, cls="fade"):
    """Show body from t0, and hide it at t1 (None: keep it)."""
    el = g(cls, t0, body)
    return el if t1 is None else g("out", t1, el)


def snaps(items):
    """items: (time, body). Each body replaces the one before it."""
    return "\n".join(show(t, items[k + 1][0] - 0.3 if k + 1 < len(items) else None, b) for k, (t, b) in enumerate(items) if b)


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx) in time order, each layer removes one offset."""
    for d, dx in hops[::-1]:
        inner = f'<g class="move" style="--d:{max(d, 0):.2f}s;--dx:{dx}px">{inner}</g>'
    return inner


def rect(x, y, w, h, fill, rx=6, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{extra}/>'


def cell(x, y, w, h, v, state="on", fs=17):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    return rect(x, y, w, h, fill) + code_txt(x + w / 2, y + h / 2 + fs * 0.36, v, fs, ink)


# ---------- the row of eight numbers ----------
W, STEP, X0 = 34, 40, 23


def X(i):
    return X0 + i * STEP


def cx(i):
    return X(i) + W / 2


def num(i, y, state="on", h=34, v=None):
    return cell(X(i), y, W, h, NUMS[i] if v is None else v, state)


def row(y, h=34, state="on"):
    return "".join(num(i, y, state, h) for i in range(N))


def frame(start, y, h, k=K, color=LIME):
    return f'<rect x="{X(start) - 5:g}" y="{y - 5:g}" width="{k * STEP - (STEP - W) + 10:g}" height="{h + 10:g}" rx="10" fill="none" stroke="{color}" stroke-width="3"/>'


def answer_cell(j, y, h=26):
    """Answer j sits under the number that arrived last, column j + k - 1."""
    return cell(X(j + K - 1), y, W, h, ANS[j], "hit", 16)


figs = {}

# ---------- 1 Cover ----------
figs["Cover"] = "\n".join([
    txt(X0, 62, "a window of three", 14, MUT, "start"),
    row(80, 40),
    g("fade", 1.9, num(6, 80, "hit", 40)),
    walk(frame(5, 80, 40), [(0.4 + 0.3 * k, -STEP) for k in range(5)]),
    f'<path class="draw" style="--d:1.9s" pathLength="1" d="M{cx(6)} 132 V166 m-7 -8 l7 8 l7 -8" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
    txt(X0, 196, "biggest", 14, MUT, "start"),
    "".join(g("pop", 0.3 + 0.3 * j, answer_cell(j, 176, 32)) for j in range(len(ANS))),
    caption("One answer at every stop.", 2.3, y=250),
])

# ---------- 2 The problem: the window slides, answers drop ----------
c = 2
ts = [T(c, "At the first stop"), T(c, "Slide one step"), T(c, "Slide again"), T(c, "Then the seven drops out"), T(c, "Then six"), T(c, "and six again")]
ta = [T(c, "seven"), T(c, "seven", 1), T(c, "seven", 2), T(c, "and five is"), T(c, "Then six") + 0.4, T(c, "and six again") + 0.4]
t_ret = T(c, "Return all six")
mx = [next(i for i in range(s, s + K) if NUMS[i] == ANS[s]) for s in range(len(ANS))]
figs["EveryStop"] = "\n".join([
    row(56, 44),
    *[show(ta[s], ts[s + 1] + 0.1 if s + 1 < len(ANS) else None, num(mx[s], 56, "hit", 44)) for s in range(len(ANS))],
    *[g("fade", ts[s] + 0.1, num(s - 1, 56, "off", 44)) for s in range(1, 6)],
    g("fade", T(c, "and a window"), walk(frame(5, 56, 44), [(ts[s], -STEP) for s in range(1, 6)])),
    snaps([(T(c, "and a window"), txt(180, 32, "window of three", 14, MUT))] +
          [(ts[s], txt(180, 32, f"stop {s + 1} of 6", 14, MUT)) for s in range(6)]),
    *[show(ta[s], ts[s + 1] + 0.1 if s + 1 < len(ANS) else None,
           f'<path d="M{cx(mx[s])} 110 L{cx(s + K - 1)} 146" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="4 4"/>') for s in range(len(ANS))],
    txt(X0, 171, "biggest", 14, MUT, "start"),
    *[g("pop", ta[s] + 0.15, answer_cell(s, 150, 32)) for s in range(len(ANS))],
    g("pop", t_ret, rect(66, 212, 228, 40, P, 10, f' stroke="{LIME}" stroke-width="2"') + code_txt(180, 238, "[7, 7, 7, 5, 6, 6]", 17, LIME)),
])

# ---------- 3 The rules ----------
c = 3
r1, r1b = T(c, "The window can be one wide"), T(c, "so every number")
r2, r2b = T(c, "It can be as wide"), T(c, "which leaves one")
r3, r3b = T(c, "Numbers can be negative"), T(c, "so never start")
r4 = T(c, "With a hundred thousand")


def rule(y, d, d2, label, vals, framed, answers, note=None):
    x0, w, st = 20, 32, 38
    s = rect(10, y, 340, 62, P, 10) + txt(20, y + 17, label, 13, MUT, "start")
    s += "".join(cell(x0 + k * st, y + 25, w, 28, v, "on", 15) for k, v in enumerate(vals))
    fr = "".join(f'<rect x="{x0 + a * st - 3}" y="{y + 22}" width="{b * st - (st - w) + 6}" height="34" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>' for a, b in framed)
    an = f'<path d="M150 {y + 39} H178 m-7 -6 l7 6 l-7 6" fill="none" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>'
    an += "".join(cell(196 + k * st, y + 25, w, 28, v, "hit", 15) for k, v in enumerate(answers))
    if note:
        an += txt(238, y + 44, note, 13, CORAL, "start", True)
    return g("up", d, s + g("fade", d + 0.5, fr)) + g("fade", d2, an)


assert max_window([4, 2, 7], 1) == [4, 2, 7] and max_window([4, 2, 7], 3) == [7] and max_window([-4, -2, -7], 3) == [-2]
M = "\u2212"
figs["Rules"] = "\n".join([
    rule(10, r1, r1b, "window of one", [4, 2, 7], [(0, 1), (1, 1), (2, 1)], [4, 2, 7]),
    rule(80, r2, r2b, "window as wide as the list", [4, 2, 7], [(0, 3)], [7]),
    rule(150, r3, r3b, "negative numbers", [M + "4", M + "2", M + "7"], [(0, 3)], [M + "2"], "zero is wrong"),
    caption("1 to 100,000 numbers", r4, y=246, color=LW),
    caption("Wide windows: rescanning is slow.", T(c, "wide windows make"), y=276, color=CORAL),
])

# ---------- 4 Think first: the biggest leaves ----------
c = 4
t_big, t_one = T(c, "The biggest here"), T(c, "When a one")
t_small, t_push = T(c, "One is smaller"), T(c, "But the same slide")
t_left, t_how = T(c, "Now five"), T(c, "How do you know")
figs["BiggestLeaves"] = "\n".join([
    row(70, 44),
    show(t_big, t_push + 0.3, num(2, 70, "hit", 44)),
    show(t_big, t_push, txt(cx(2), 40, "biggest", 14, LIME, bold=True)),
    show(t_one, t_push, f'<path d="M{cx(5)} 142 v-14 m-6 6 l6 -6 l6 6" fill="none" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>' + txt(cx(5), 160, "1 comes in", 13, LW, bold=True)),
    show(t_small, t_push, code_txt(110, 190, "1 < 7, no change", 16, LW)),
    g("fade", t_push + 0.3, num(2, 70, "bad", 44)),
    g("fade", t_push + 0.4, txt(cx(2), 40, "gone", 14, CORAL, bold=True)),
    walk(frame(3, 70, 44), [(t_push, -STEP)]),
    *[g("pop", t_left + 0.35 * k, txt(cx(i), 150, "?", 24, LIME, bold=True)) for k, i in enumerate((3, 4, 5))],
    g("up", t_how, rect(52, 184, 256, 56, P, 12, f' stroke="{LIME}" stroke-width="2"') + code_txt(180, 219, "biggest = ?", 20, LW)),
    caption("Without reading them all again?", t_how + 0.8, y=272),
])

# ---------- 5 Think first: can every number still win? ----------
c = 5
t_hold = T(c, "with four two and seven")
t_4, t_4l = T(c, "The four came"), T(c, "so it also leaves")
t_2, t_as, t_can = T(c, "So does the two"), T(c, "As long as"), T(c, "Can either one")


def order_tag(i, s, col, y=132):
    return rect(cx(i) - 18, y, 36, 26, P, 8, f' stroke="{col}" stroke-width="1.5"') + txt(cx(i), y + 18, s, 13, col, bold=True)


# after the question, the window slides twice more: four leaves, then two, and seven is still inside
s1, s2 = t_4l + 0.3, t_2 + 0.3
figs["StillWin"] = "\n".join([
    row(70, 44),
    show(t_hold + 0.8, None, num(2, 70, "hit", 44)),
    g("fade", s1, num(0, 70, "bad", 44)),
    g("fade", s2, num(1, 70, "bad", 44)),
    walk(frame(2, 70, 44), [(s1, -STEP), (s2, -STEP)]),
    g("fade", t_4, order_tag(0, "1st", LW)),
    g("fade", t_4 + 0.25, order_tag(1, "2nd", LW)),
    g("fade", t_4 + 0.5, order_tag(2, "3rd", LIME)),
    g("fade", s1 + 0.2, txt(cx(0), 60, "out", 13, CORAL, bold=True)),
    g("fade", s2 + 0.2, txt(cx(1), 60, "out", 13, CORAL, bold=True)),
    g("fade", t_as, txt(cx(2), 60, "in", 13, LIME, bold=True)),
    g("up", t_as, rect(40, 182, 280, 46, P, 12) + txt(180, 211, "4 or 2 inside  →  7 inside too", 16, LW, bold=True)),
    caption("Can the 4 or the 2 ever be the answer?", t_can, y=266),
])

# ---------- 7 The obvious way: every window, every read ----------
c = 7
t_each, t_first = T(c, "At each stop"), T(c, "The first window gives")
t_move, t_six, t_18 = T(c, "Move one step"), T(c, "Six stops"), T(c, "makes eighteen")
SX, SW, SS, SH = 16, 30, 34, 26


def scell(i, r, state):
    return cell(SX + i * SS, 34 + r * 35, SW, SH, NUMS[i], state, 15)


starts = [t_each + 0.3, t_move + 0.2] + [0] * 4
rem = max((t_18 - starts[1] - 1.5) / 5, 0.5)
starts[2:] = [starts[1] + 1.5 + rem * k for k in range(4)]
sa = [txt(SX, 22, "numbers read at each stop", 13, MUT, "start"), txt(322, 22, "biggest", 13, MUT)]
reads_t = []
for r in range(6):
    gap = 0.45 if r == 0 else (0.35 if r == 1 else rem / 4)
    sa.append(g("fade", 0.2, "".join(scell(i, r, "off") for i in range(N) if not r <= i < r + K)))
    sa.append(g("fade", 0.2, "".join(rect(SX + i * SS, 34 + r * 35, SW, SH, P) for i in range(r, r + K))))
    for j in range(K):
        d = starts[r] + gap * j
        reads_t.append(d)
        sa.append(g("pop", d, scell(r + j, r, "on")))
    d = t_first + 0.5 if r == 0 else starts[r] + gap * K
    sa.append(g("fade", d, scell(mx[r], r, "hit")))
    sa.append(g("pop", d + 0.1, cell(306, 34 + r * 35, 32, SH, ANS[r], "hit", 15)))
sa.append(snaps([(t, txt(180, 270, f"reads: {k + 1}", 16, LW, bold=True)) for k, t in enumerate(reads_t) if k % 3 == 2][:5]
                + [(max(t_18, reads_t[-1] + 0.2), txt(180, 270, "6 stops × 3 reads = 18 reads", 16, LIME, bold=True))]))
figs["ScanAll"] = "\n".join(sa)

# ---------- 8 The obvious way: the same numbers again ----------
c = 8
t_cnt, t_mid, t_now, t_bil = T(c, "Count the reads"), T(c, "The ones in the middle"), T(c, "Now take"), T(c, "That is about")
reads = [sum(1 for s in range(len(ANS)) if s <= i < s + K) for i in range(N)]
assert reads == [1, 2, 3, 3, 3, 3, 2, 1]
sw = min(0.5, (t_mid - t_cnt - 0.3) / 6) if CARDS else 0.4
rr = [txt(X0, 20, "reads of each number", 13, MUT, "start"), row(118, 34)]
lvl = [0] * N
for s in range(len(ANS)):
    for i in range(s, s + K):
        rr.append(g("drop", t_cnt + sw * s, g("fade", t_cnt + sw * s, rect(X(i), 94 - lvl[i] * 24, W, 20, CORAL if lvl[i] else LW, 4))))
        lvl[i] += 1
rr.append(walk(frame(5, 118, 34), [(t_cnt + sw * s, -STEP) for s in range(1, 6)]))
rr += [g("fade", t_mid + 0.1 * i, txt(cx(i), 176, f"×{reads[i]}", 15, CORAL if reads[i] == 3 else MUT, bold=True)) for i in range(N)]
rr.append(g("up", t_now, rect(20, 192, 320, 52, P, 12) + txt(180, 213, "100,000 numbers, window of 50,000", 14, LW, bold=True)
            + txt(180, 234, "50,001 stops × 50,000 reads", 14, MUT)))
rr.append(caption("about 2,500,000,000 reads", t_bil, y=276, color=CORAL, fs=17))
figs["Rereads"] = "\n".join(rr)

# ---------- 9 A middle step: the heap ----------
c = 9
HS = trace_heap(NUMS, K)
t_heap = T(c, "A heap keeps")
hp = [T(c, "four"), T(c, "two"), T(c, "and seven"), T(c, "Push five"), T(c, "then three"), T(c, "Push one"), T(c, "Push six"), T(c, "Push two")]
t_rise, t_still = T(c, "Seven rises"), T(c, "Still seven")
t_out, t_pop, t_5 = T(c, "the seven on top"), T(c, "Pop it"), T(c, "and five takes")
t_6, t_6b = T(c, "and it rises"), T(c, "and six stays")
SLOT = [(180, 92), (104, 144), (256, 144), (62, 198), (146, 198), (214, 198), (298, 198)]


def node(slot, p, state):
    x, y = SLOT[slot]
    fill, ink, st = {"on": (LW, G, ""), "top": (LIME, G, ""), "stale": (MID, MUT, f' stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 3"'),
                     "bad": (CORAL, INK, "")}[state]
    return f'<circle cx="{x}" cy="{y}" r="20" fill="{fill}"{st}/>' + code_txt(x, y + 6, NUMS[p], 17, ink)


def heap_states():
    """(time, positions in heap order, stop i), one entry per change."""
    out = []
    for (i, pushed, popped, after, _), t in zip(HS, hp):
        out.append((t, pushed, i))
        if popped:
            out.append((t_pop, after, i))
    return out


def slot_timeline(states):
    parts = []
    for s in range(7):
        prev, items = None, []
        for t, heap, i in states:
            if s < len(heap):
                p = heap[s]
                stale = i >= K - 1 and p <= i - K
                cur = (p, "stale" if stale else ("top" if s == 0 else "on"))
            else:
                cur = None
            if cur != prev:
                # a number that has just gone stale changes colour a moment after the push
                d = t + 0.35 if cur and prev and cur[0] == prev[0] else t
                items.append((d, node(s, *cur) if cur else ""))
                prev = cur
        parts.append(snaps(items))
    return "\n".join(parts)


def edges(states):
    """The edge above slot s shows once the slot is first filled; the heap never loses a slot for long."""
    out = []
    for s in range(1, 7):
        spans, on = [], None
        for t, heap, i in states:
            has = s < len(heap)
            if has and on is None:
                on = t
            if not has and on is not None:
                spans.append((on, t))
                on = None
        if on is not None:
            spans.append((on, None))
        a, b = SLOT[(s - 1) // 2], SLOT[s]
        for t0, t1 in spans:
            out.append(show(t0, t1, f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{MID}" stroke-width="3"/>'))
    return "\n".join(out)


HST = heap_states()
at_ = [t_rise + 0.8, hp[3] + 0.7, t_still, t_5 + 0.3, t_6 + 0.4, t_6b + 0.2]
figs["HeapWalk"] = "\n".join([
    row(14, 30),
    *[show(hp[i], hp[i + 1] - 0.1 if i + 1 < N else None, num(i, 14, "hit", 30)) for i in range(N)],
    *[g("fade", hp[i], num(i - K, 14, "off", 30)) for i in range(3, 8)],
    g("fade", hp[2] + 0.2, walk(frame(5, 14, 30), [(hp[i] - 0.1, -STEP) for i in range(3, 8)])),
    edges(HST), slot_timeline(HST),
    show(t_out, t_pop - 0.1, node(0, 2, "bad") + txt(206, 84, "left the window", 13, CORAL, "start", True)),
    show(t_heap, hp[0] - 0.1, node(0, 2, "top").replace(">7<", ">?<") + txt(180, 134, "the biggest is always on top", 14, LIME, bold=True)),
    g("fade", hp[3] + 0.5, f'<circle cx="{X0 + 8}" cy="70" r="7" fill="{MID}" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 2"/>' + txt(X0 + 20, 75, "out of window", 13, MUT, "start")),
    txt(X0, 250, "answers", 14, MUT, "start"),
    *[g("pop", at_[j], answer_cell(j, 232)) for j in range(6)],
    snaps([(hp[0], txt(180, 286, "push 4, 2, 7", 15, LW, bold=True)),
           (t_rise, txt(180, 286, "7 is on top", 15, LIME, bold=True)),
           (hp[3], txt(180, 286, "push 5, push 3: 7 stays on top", 15, LW, bold=True)),
           (hp[5], txt(180, 286, "push 1", 15, LW, bold=True)),
           (t_pop, txt(180, 286, "pop the 7, 5 is on top", 15, CORAL, bold=True)),
           (hp[6], txt(180, 286, "push 6, it rises to the top", 15, LW, bold=True)),
           (hp[7], txt(180, 286, "push 2: 6 stays on top", 15, LW, bold=True))]),
])

# ---------- 10 The heap's cost ----------
c = 10
last = HS[-1][3]
t_sev, t_three, t_dead, t_lv, t_nl, t_can = (0.3, T(c, "Only three"), T(c, "The other four"),
                                             T(c, "each push or pop"), T(c, "That is n"), T(c, "but can we"))
stale = [s for s, p in enumerate(last) if p <= N - 1 - K]
assert len(last) == 7 and len(stale) == 4
OFF = 62


def lift(body):
    return f'<g transform="translate(0 -{OFF})">{body}</g>'


ed = "".join(f'<path d="M{SLOT[(s - 1) // 2][0]} {SLOT[(s - 1) // 2][1]} L{SLOT[s][0]} {SLOT[s][1]}" stroke="{MID}" stroke-width="3"/>' for s in range(1, 7))
hc = [lift(g("fade", 0.2, ed) + "".join(g("pop", t_sev + 0.12 * s, node(s, p, "on")) for s, p in enumerate(last)))]
hc.append(lift("".join(g("fade", t_three + 0.2, node(s, p, "top")) for s, p in enumerate(last) if s not in stale)))
hc.append(lift("".join(g("fade", t_dead + 0.2 * k, node(s, last[s], "bad")) for k, s in enumerate(stale))))
hc.append(txt(20, 34, "3 in the window", 13, LIME, "start", True, "fade", t_three + 0.2))
hc.append(txt(340, 34, "4 dead weight", 13, CORAL, "end", True, "fade", t_dead))
# seventeen levels, passed one by one
hc.append(txt(20, 190, "100,000 numbers: 17 levels", 14, LW, "start", True, "fade", t_lv))
for k in range(17):
    hc.append(g("pop", t_lv + 0.4 + 0.12 * k, rect(20 + k * 19, 200, 15, 18, CORAL, 3)))
hc.append(txt(180, 246, "n pushes and pops × log n levels", 14, LW, bold=True, cls="fade", d=t_nl))
hc.append(caption("Can we throw the losers out sooner?", t_can, y=280))
figs["HeapCost"] = "\n".join(hc)

# ---------- 11 The key idea: a line that changes at both ends ----------
c = 11
t_keep, t_arr, t_two, t_four, t_join, t_both = (T(c, "Keep a line"), T(c, "A seven arrives"), T(c, "The two is older"), T(c, "So does the four"),
                                               T(c, "Then the seven joins"), T(c, "A line that changes"))
KB, KU, KW, KS = 176, 15, 40, 64
kx = [70 + KS * i for i in range(4)]


def kbar(slot, v, fill=LW, ink=G):
    return rect(kx[slot], KB - v * KU, KW, v * KU, fill, 4) + code_txt(kx[slot] + KW / 2, KB - 9, v, 17, ink)


figs["KeyIdea"] = "\n".join([
    snaps([(0.4, txt(180, 26, "Coding Patterns, part 4: sliding window", 14, LIME, bold=True)),
           (t_keep, txt(180, 26, "the line: numbers that could still win", 14, MUT))]),
    rect(46, KB, 268, 4, MID, 2),
    txt(kx[0] + 20, 198, "front", 13, MUT, bold=True), txt(kx[3] + 20, 198, "back", 13, MUT, bold=True),
    g("out", t_four + 0.9, g("up", 0.3, kbar(0, 4)) + g("fade", t_four, kbar(0, 4, CORAL, INK))),
    g("out", t_two + 1.5, g("up", 0.5, kbar(1, 2)) + g("fade", t_two, kbar(1, 2, CORAL, INK))),
    g("fade", t_arr, walk(kbar(0, 7, LIME), [(t_join, 3 * KS)])),
    snaps([(t_arr, code_txt(180, 226, "7 arrives", 16, LW)), (t_two, code_txt(180, 226, "2 < 7, older: drop", 16, CORAL)),
           (t_four, code_txt(180, 226, "4 < 7, older: drop", 16, CORAL)), (t_join, code_txt(180, 226, "7 joins", 16, LIME))]),
    g("fade", t_both, f'<path d="M58 130 H18 m8 -7 l-8 7 l8 7" fill="none" stroke="{LW}" stroke-width="3" stroke-linecap="round"/>' + txt(32, 154, "out", 13, LW, bold=True)),
    g("fade", t_both + 0.3, f'<path d="M340 110 H300 m8 -7 l-8 7 l8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>' + txt(322, 98, "in", 13, LIME, bold=True)
      + f'<path d="M300 140 H340 m-8 -7 l8 7 l-8 7" fill="none" stroke="{LW}" stroke-width="3" stroke-linecap="round"/>' + txt(322, 164, "out", 13, LW, bold=True)),
    caption("A double ended queue", t_both + 0.6, y=268),
])

# ---------- 12 Why it works: lifetimes ----------
c = 12
t_bar, t_when, t_less, t_beat, t_five, t_after, t_keep5 = (T(c, "Each bar shows"), T(c, "When the seven arrives"), T(c, "the four and the two"), T(c, "They are beaten"),
                                                           T(c, "The five is smaller"), T(c, "After the seven"), T(c, "So keep it"))
LY = [66, 104, 142, 180]


def life(i, a, b, fill, ink=None):
    """Number i's bar, from the arrival in column a to the one in column b."""
    s = rect(X(a) - 3, LY[i], (b - a + 1) * STEP, 30, fill, 6)
    return s + (code_txt(X(a) + 14, LY[i] + 21, NUMS[i], 17, ink) if ink else "")


figs["Lifetimes"] = "\n".join([
    row(12, 30),
    *[g("fade", 0.2, f'<path d="M{X(i) - 3} 48 V214" stroke="{MID}" stroke-width="1"/>') for i in range(7)],
    *[g("grow", t_bar + 0.3 * i, life(i, i, i + K - 1, LW if i != 2 else LIME)) + g("fade", t_bar + 0.3 * i + 0.2, code_txt(X(i) + 14, LY[i] + 21, NUMS[i], 17, G)) for i in range(4)],
    g("draw", t_when, f'<path pathLength="1" d="M{X(2) - 3} 48 V214" stroke="{LIME}" stroke-width="3" class="draw"/>').replace('<g class="draw"', '<g class="fade"'),
    g("fade", t_when, txt(X(2) + 2, 232, "7 arrives", 13, LIME, "start", True)),
    g("fade", t_less, life(0, 2, 2, CORAL)), g("fade", t_less + 0.4, life(1, 2, 3, CORAL)),
    g("fade", t_beat, txt(X(3) + 2, LY[0] + 20, "beaten by 7", 13, CORAL, "start", True) + txt(X(4) + 2, LY[1] + 20, "beaten by 7", 13, CORAL, "start", True)),
    g("fade", t_after, life(3, 5, 5, LIME) + f'<path d="M{X(5) - 3} 142 V214" stroke="{LIME}" stroke-width="3" stroke-dasharray="5 4"/>' + txt(X(5) + 2, 232, "7 is gone", 13, LIME, "start", True)),
    g("pop", t_after + 0.5, txt(X(6) + 2, LY[3] + 20, "5 wins", 14, LIME, "start", True)),
    snaps([(t_bar, txt(180, 270, "time in the window →", 15, LW, bold=True)), (t_beat, txt(180, 270, "Smaller and gone sooner: drop it.", 15, CORAL, bold=True)),
           (t_five, txt(180, 270, "Smaller but stays longer: keep it.", 15, LIME, bold=True))]),
])

# ---------- 13 Why it works: the line falls ----------
c = 13
t_fall, t_front, t_no, t_say, t_b3, t_m5, t_all, t_mono = (T(c, "The line falls"), T(c, "so the front"), T(c, "No searching"), T(c, "Say a four"), T(c, "It beats"),
                                                         T(c, "Then it meets"), T(c, "Everything ahead"), T(c, "The monotonic stack"))
tops = [KB - v * KU for v in (7, 5, 3)]
stair = f"M{kx[0]} {tops[0] - 6} H{kx[0] + KW + 6} V{tops[1] - 6} H{kx[1] + KW + 6} V{tops[2] - 6} H{kx[2] + KW + 4}"
figs["FallingLine"] = "\n".join([
    rect(46, KB, 268, 4, MID, 2),
    txt(kx[0] + 20, 198, "front", 13, MUT, bold=True), txt(kx[3] + 20, 198, "back", 13, MUT, bold=True),
    g("up", 0.2, kbar(0, 7)), g("up", 0.35, kbar(1, 5)),
    g("out", t_b3 + 1.0, g("up", 0.5, kbar(2, 3)) + g("fade", t_b3, kbar(2, 3, CORAL, INK))),
    show(t_fall, t_say - 0.1, f'<path class="draw" style="--d:{t_fall:.2f}s" pathLength="1" d="{stair}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linejoin="round"/>'),
    g("fade", t_front, kbar(0, 7, LIME)), g("fade", t_front + 0.2, txt(kx[0] + 20, KB - 7 * KU - 14, "biggest", 14, LIME, bold=True)),
    g("fade", t_say, walk(kbar(2, 4), [(t_m5 + 0.9, KS)])),
    show(t_m5, t_m5 + 2.2, rect(kx[1] - 4, tops[1] - 4, KW + 8, 5 * KU + 8, "none", 7, f' stroke="{LIME}" stroke-width="3"')),
    g("fade", t_all, txt(kx[1] + 20, KB - 5 * KU - 14, "all 5 or more", 13, LW, "start", True) + f'<path d="M{kx[1] + 14} {KB - 5 * KU - 18} h-22 m7 -6 l-7 6 l7 6" fill="none" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>'),
    snaps([(t_no, txt(180, 232, "answer = front, no searching", 15, LW, bold=True)), (t_say, code_txt(180, 232, "4 arrives", 16, LW)),
           (t_b3, code_txt(180, 232, "3 < 4: drop", 16, CORAL)), (t_m5, code_txt(180, 232, "5 > 4: stop, 4 joins", 16, LIME))]),
    caption("Same falling order as the monotonic stack.", t_mono, y=272, color=MUT, fs=14),
])

# ---------- 14 and 15 The walk ----------
STEPS = trace(NUMS, K)
RY, RH, BASE, U = 12, 32, 162, 12


def wbar(i, fill=LW, ink=G):
    v = NUMS[i]
    return rect(X(i) + 2, BASE - v * U, W - 4, v * U, fill, 3) + (code_txt(cx(i), BASE - v * U - 5, v, 15, fill if fill != MID else MUT))


def chips(line):
    return "".join(cell(108 + 32 * k, 173, 28, 24, NUMS[p], "hit" if k == 0 else "on", 15) for k, p in enumerate(line))


def stage(card_steps, arrive, removed, slides, ans_t, msgs, line0=(), t_line=()):
    """arrive: time per position joining. removed: position to (time, why). slides: window moves (time per step).
    t_line: (time, positions) snapshots of the line readout."""
    out = [rect(X0 - 5, 60, 324, BASE - 60 + 4, P, 8), row(RY, RH)]
    first = card_steps[0]
    for i in range(first):  # already gone or already waiting when the card opens
        if i <= card_steps[0] - 1 - K:
            out.append(num(i, RY, "off", RH))
    for i in card_steps:
        end = slides.get(i + 1, arrive.get(i + 1))
        out.append(show(arrive[i] - 0.1, end, num(i, RY, "hit", RH)))
    for i, t in slides.items():
        if i - K >= 0:
            out.append(g("fade", t + 0.1, num(i - K, RY, "off", RH)))
    # bars: every number that is in the line at some point on this card
    members = list(line0) + list(card_steps)
    front_at = {}
    for t, ln in t_line:
        if ln:
            front_at.setdefault(ln[0], t)
    for i in members:
        body = wbar(i) if i in line0 else g("up", arrive[i], wbar(i))
        if i in front_at:
            body += g("fade", front_at[i], wbar(i, LIME))
        if i in removed:
            t, why = removed[i]
            body = g("out", t + 0.65, body + g("fade", t, wbar(i, CORAL if why == "beaten" else MUT)))
        out.append(body)
    final = card_steps[-1]
    fr = f'<rect x="{X(final - K + 1) - 4:g}" y="6" width="{K * STEP - 6 + 8}" height="{BASE - 6 + 7}" rx="10" fill="none" stroke="{LIME}" stroke-width="3"/>'
    fr = walk(fr, [(slides[i], -STEP) for i in sorted(slides) if i >= K and i > (first if first < K else 0) - 1])
    out.append(g("fade", slides[K - 1], fr) if K - 1 in slides else fr)
    out.append(txt(X0, 190, "the line", 14, MUT, "start"))
    out.append(snaps([(t, chips(ln)) for t, ln in t_line]))
    out.append(txt(X0, 229, "answers", 14, MUT, "start"))
    for j in range(len(ANS)):
        i = j + K - 1
        if i < first:
            out.append(answer_cell(j, 210))
            continue
        out.append(rect(X(i), 210, W, 26, P))
        if i in ans_t:
            out.append(g("pop", ans_t[i], answer_cell(j, 210)))
    out.append(snaps([(t, txt(180, 274, m, 16, col, bold=True)) for t, m, col in msgs]))
    return "\n".join(out)


c = 14
assert [s[3] for s in STEPS[:5]] == [[0], [0, 1], [2], [2, 3], [2, 3, 4]]
a0, a1, a2 = T(c, "Four joins"), T(c, "Two is smaller"), T(c, "Now seven arrives")
b1, b0 = T(c, "Two is beaten"), T(c, "Four is beaten")
al, fu, f7 = T(c, "Seven stands alone"), T(c, "The window is full"), T(c, "so seven is the first")
a3, s3, a4, s4 = T(c, "Five waits"), T(c, "The front is still"), T(c, "Three waits"), T(c, "Seven again")
figs["WalkIn"] = stage(
    range(0, 5), {0: a0, 1: a1, 2: a2, 3: a3, 4: a4}, {1: (b1, "beaten"), 0: (b0, "beaten")},
    {2: fu, 3: a3 - 0.2, 4: a4 - 0.2}, {2: f7 + 0.4, 3: s3 + 0.5, 4: s4 + 0.2},
    [(a0, "4 joins the line", LW), (a1, "2 < 4: 2 waits behind", LW), (a2, "7 arrives", LW), (b1, "2 < 7: drop 2", CORAL), (b0, "4 < 7: drop 4", CORAL),
     (al, "7 stands alone", LW), (f7, "window full: front is 7", LIME), (a3, "5 < 7: 5 waits behind", LW), (s3, "front is still 7", LIME),
     (a4, "3 < 5: 3 waits behind", LW), (s4, "front is still 7", LIME)],
    (), [(a0, [0]), (a1, [0, 1]), (b1 + 0.7, [0]), (b0 + 0.75, [2]), (a3 + 0.1, [2, 3]), (a4 + 0.1, [2, 3, 4])])

c = 15
assert STEPS[5][1:4] == (2, [], [3, 4, 5]) and STEPS[6][1:4] == (3, [5, 4], [6]) and STEPS[7][3] == [6, 7]
w5, d7, a5, f5 = T(c, "The window slides"), T(c, "so it drops off"), T(c, "One joins"), T(c, "and the front is five")
w6, d5, a6 = T(c, "Slide again"), T(c, "and the five drops"), T(c, "Now six arrives")
e1, e3, al6, f6 = T(c, "One is beaten"), T(c, "and three is beaten"), T(c, "Six stands alone"), T(c, "so it is the answer")
a7, f7 = T(c, "Two waits"), T(c, "and six wins")
figs["WalkSlide"] = stage(
    range(5, 8), {5: a5, 6: a6, 7: a7}, {2: (d7, "old"), 3: (d5, "old"), 5: (e1, "beaten"), 4: (e3, "beaten")},
    {5: w5, 6: w6, 7: a7 - 0.2}, {5: f5 + 0.4, 6: f6 + 0.3, 7: f7 + 0.3},
    [(w5, "the window slides past 7", LW), (d7, "7 is too old: drop it from the front", MUT), (a5, "1 < 3: 1 joins the back", LW), (f5, "front is 5", LIME),
     (w6, "the window slides past 5", LW), (d5, "5 is too old: drop it from the front", MUT), (a6, "6 arrives", LW), (e1, "1 < 6: drop 1", CORAL), (e3, "3 < 6: drop 3", CORAL),
     (al6, "6 stands alone", LW), (f6, "front is 6", LIME), (a7, "2 < 6: 2 waits behind", LW), (f7, "front is still 6", LIME)],
    (2, 3, 4), [(0, [2, 3, 4]), (d7 + 0.7, [3, 4]), (a5 + 0.1, [3, 4, 5]), (d5 + 0.7, [4, 5]), (e1 + 0.75, [4]), (e3 + 0.75, [6]), (a7 + 0.1, [6, 7])])

# ---------- 16 The code ----------
c = 16
KWS = r"(\b(?:def|for|in|while|if|and|return)\b)"
src = open(os.path.join(HERE, "solution.py")).read().split("\n")
s0 = src.index("def max_window(nums, k):")
code = src[s0:src.index("", s0)]
groups = [((4, 5), T(c, "If the front"), "old? leave"), ((6, 7), T(c, "While the back"), "beaten? leave"), ((8,), T(c, "Then the new position"), "join"),
          ((9, 10), T(c, "Once the first"), "answer")]
LH = 22
cw = [rect(8, 8, 344, 34 + LH * len(code), P, 12, f' stroke="{MID}" stroke-width="2"'),
      f'<circle cx="26" cy="24" r="4" fill="{CORAL}"/><circle cx="40" cy="24" r="4" fill="{MUT}"/><circle cx="54" cy="24" r="4" fill="{LIME}"/>']
for ls, t, _ in groups:
    cw.append(g("fade", t, rect(13, 51 + ls[0] * LH - 15, 334, LH * len(ls) - 1, MID, 4)))
for n, l in enumerate(code):
    ind = (len(l) - len(l.lstrip())) // 4
    x = 20 + 15 * ind
    assert x + 7.8 * len(l.strip()) < 348, l
    spans = "".join(f'<tspan fill="{LIME if re.fullmatch(KWS, p) else LW}">{esc(p)}</tspan>' for p in re.split(KWS, l.strip()) if p)
    cw.append(f'<text class="fade code" style="--d:{0.1 + 0.08 * n:.2f}s" x="{x}" y="{51 + n * LH}" font-size="13" fill="{LW}">{spans}</text>')
figs["Code"] = "\n".join(cw)
assert len(code) == 12 and code[4].strip().startswith("if line") and code[9].strip().startswith("if i >=")

# ---------- 17 The cost ----------
c = 17
BR, HP, LN = 50_001 * 50_000, 2 * 100_000 * 17, 2 * 100_000
FULL = 328
t_r, t_h, t_l, t_m, t_nv = T(c, "Rescanning can"), T(c, "The heap stays"), T(c, "In the line"), T(c, "That is at most"), T(c, "And the line")
figs["Cost"] = "\n".join([
    txt(180, 22, "most steps for 100,000 numbers", 14, LW, bold=True),
    txt(16, 48, "rescan every window", 13, MUT, "start", cls="fade", d=t_r),
    g("grow", t_r + 0.3, rect(16, 54, FULL, 20, CORAL, 4)),
    txt(344, 48, "2,500,050,000", 14, CORAL, "end", True, "fade", t_r + 0.8),
    g("fade", t_h, rect(16, 82, round(FULL * HP / BR, 2), 20, LW, 0) + txt(24, 97, "heap: too thin to see", 13, MUT, "start")),
    g("fade", t_h + 1.0, f'<path d="M16 106 V130 M17 106 L344 130" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 4" fill="none"/>' + txt(24, 128, "zoom in", 13, MUT, "start", True)),
    g("grow", t_h + 1.4, rect(16, 134, FULL, 20, LW, 4)),
    txt(16, 172, "heap", 13, MUT, "start", cls="fade", d=t_h + 1.4), txt(344, 172, "under 3,500,000", 14, LW, "end", True, "fade", t_h + 1.6),
    g("grow", t_l, rect(16, 184, round(FULL * LN / HP, 1), 20, LIME, 4)),
    txt(16, 222, "the line", 13, MUT, "start", cls="fade", d=t_l), txt(344, 222, "at most 200,000", 14, LIME, "end", True, "fade", t_m),
    txt(44, 199, "each number in once, out once", 13, LIME, "start", cls="fade", d=t_l + 0.6),
    caption("Extra memory: at most one window.", t_nv, y=256, color=LW, fs=14),
    caption("Bars drawn to scale.", t_nv + 0.8, y=282, color=MUT, fs=13),
])

# ---------- 18 Watch out ----------
c = 18
t_take, t_bug, t_eq, t_rep, t_lv, t_dr, t_but, t_ans, t_pos = (T(c, "Take five"), T(c, "This bug"), T(c, "and drops equal"), T(c, "So the second"), T(c, "Then the first"),
                                                              T(c, "and the bug drops"), T(c, "But that was"), T(c, "It answers one"), T(c, "Positions tell"))
ox = [96, 160, 224]


def big(k, v, st="on", sub=None):
    s = cell(ox[k], 40, 48, 44, v, st, 20)
    return s + (txt(ox[k] + 24, 26, sub, 13, MUT) if sub else "")


figs["WatchOut"] = "\n".join([
    "".join(big(k, v, "on", str(k)) for k, v in enumerate([5, 5, 1])) + txt(26, 26, "position", 13, MUT, "start"),
    g("fade", t_lv + 0.3, cell(ox[0], 40, 48, 44, 5, "off", 20)),
    g("fade", t_take + 1.0, walk(f'<rect x="{ox[1] - 6}" y="34" width="124" height="56" rx="10" fill="none" stroke="{LIME}" stroke-width="3"/>', [(t_lv, -64)])),
    rect(14, 104, 332, 62, P, 10), txt(26, 124, "the bug: values", 13, CORAL, "start", True),
    g("out", t_rep, g("pop", t_bug, cell(ox[0], 130, 40, 28, 5, "on", 16))),
    show(t_rep + 0.1, t_dr + 0.9, cell(ox[0], 130, 40, 28, 5, "on", 16) + txt(ox[0] + 50, 149, "the 2nd five", 13, MUT, "start"), "pop"),
    show(t_dr, t_dr + 0.9, cell(ox[0], 130, 40, 28, 5, "bad", 16)),
    g("fade", t_but, cell(ox[1], 40, 48, 44, 5, "bad", 20) + txt(180, 102, "", 13)),
    show(t_but, t_ans - 0.1, txt(ox[0], 149, "empty, but this 5 is still inside", 13, CORAL, "start", True)),
    g("pop", t_ans, cell(ox[0], 130, 40, 28, 1, "bad", 16) + txt(ox[0] + 50, 149, "answers 1, wrong", 14, CORAL, "start", True)),
    g("up", t_pos, rect(14, 178, 332, 62, P, 10) + txt(26, 198, "the fix: positions", 13, LIME, "start", True)
      + cell(ox[0], 204, 40, 28, 1, "hit", 16) + cell(ox[0] + 46, 204, 40, 28, 2, "on", 16) + txt(ox[0] + 98, 223, "1 stays: answer 5", 14, LIME, "start", True)),
    caption("Which five left? Only a position can say.", t_pos + 0.8, y=274, fs=14),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
