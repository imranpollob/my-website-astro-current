"""Generate the lc-kth-largest-element-in-a-stream short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-kth-largest-element-in-a-stream/figures.py src/components/shorts/figures/lc-kth-largest-element-in-a-stream
An optional second argument is another YAML file to read (used to draw before the short's YAML exists).
Walk timings come from public/shorts/lc-kth-largest-element-in-a-stream/audio/manifest.json when it exists;
before narration they are estimated from word positions. The heap walks replay the tested trace in solution.py.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (KthLargest, KthLargestNoFill, KthLargestSort, KthLargestSortedK,  # noqa: E402
                      run, sort_steps, trace)

OUT = sys.argv[1]
SLUG = "lc-kth-largest-element-in-a-stream"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

K, START, ADDS = 3, [40, 70, 20, 90], [60, 30, 80, 80]
ANSWERS = [60, 60, 70, 80]
for cls in (KthLargestSort, KthLargestSortedK, KthLargest):
    assert run(cls, K, START, ADDS) == ANSWERS
TRACE = trace(K, START + ADDS)

SORT_STEPS = sort_steps(10_000, 10_000)         # 10,000 starting scores, then 10,000 adds
SHIFTS = 10_000 * 10_000                        # k = 10,000: dropping the first of a list shifts the other k
HEAP_STEPS = 10_000 * 2 * math.ceil(math.log2(10_001))   # one push and one pop per add
assert 2.0e9 < SORT_STEPS < 2.2e9 and SHIFTS == 100_000_000 and HEAP_STEPS == 280_000

# ---------- narration timings ----------
YAML_PATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES, DISPLAY = {}, {}
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
    return out


WORDS = load_words()
if WORDS:
    missing = [n for n in DISPLAY if n not in WORDS]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


# ---------- helpers (from the two-pointers and find-median shorts) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=False, code=False):
    cls = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cls}"' if cls else ""
    if d is not None:
        a += f' style="--d:{d:.2f}s"'
    w = ' font-weight="600"' if bold else ""
    width = len(s) * fs * (0.6 if code else 0.55)
    left = {"middle": x - width / 2, "start": x, "end": x - width}[anchor]
    assert left >= 6 and left + width <= 354, (s, left, width)
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(s, d, y=282, color=LIME, fs=15):
    return txt(180, y, s, fs, color, cls="fade", d=d, bold=True)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def move(d, dx, dy, body):
    if not dx and not dy:
        return body
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{body}</g>'


def walk_path(draw, path):
    """path: [(None, (x, y)), (t1, (x1, y1)), ...]; draw(x, y) at the final place, nested moves back."""
    fx, fy = path[-1][1]
    el = draw(fx, fy)
    for k in range(len(path) - 1, 0, -1):
        (px, py), (t, (qx, qy)) = path[k - 1][1], path[k]
        el = move(t, px - qx, py - qy, el)
    return el


def swap_text(x, y, values, times, fs=15, fills=None, code=False):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    fills = fills or [LW] * len(values)
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        el = txt(x, y, v, fs, fills[k], cls="fade", d=t, bold=True, code=code)
        if k < len(values) - 1:
            el = g("out", times[k + 1] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)


def frame_box(x, y, w, h, color=LIME, sw=3, rx=8, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{sw}"{d}/>'


def panel(x, y, w, h, rx=12):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{P}"/>'


def line(x1, y1, x2, y2, color=LW, sw=2, dash=False):
    d = ' stroke-dasharray="4 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{sw}"{d}/>'


def code_window(lines, y0=10, fs=13, lh=22, d0=0.2, marks=()):
    """lines: list of (indent_level, [(text, color), ...]). marks: (first line, line count, start, end)."""
    h = len(lines) * lh + 34
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for first, count, start, end in marks:
        el = g("fade", start, f'<rect x="14" y="{y0 + 44 + first * lh - 14}" width="332" height="{count * lh - 1}" rx="4" fill="{MID}"/>')
        out.append(g("out", end, el) if end else el)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        assert 20 + 16 * ind + sum(len(t) for t, _ in parts) * fs * 0.6 < 348, parts
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{20 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- the heap tree scene ----------
CW, CH = 46, 40
NODE = [(180, 66), (108, 134), (252, 134), (66, 202)]     # root, left, right, the one extra spot
IN, GONE = (318, 40), (44, 46)     # thrown out to the top left, a path that crosses no node


def corner(c):
    return (c[0] - CW / 2, c[1] - CH / 2)


class Heap:
    """Replays push then pop on a min heap of chips, recording where each chip is over time."""

    def __init__(self, values=()):
        self.chips = []
        self.heap = []
        self.settled = 0.0          # when the last motion ends
        for i, v in enumerate(values):
            assert i == 0 or values[(i - 1) // 2] <= v
            self.chips.append(dict(v=v, path=[(None, corner(NODE[i]))], appear=None, coral=None, gone=None))
            self.heap.append(len(self.chips) - 1)

    def val(self, i):
        return self.chips[self.heap[i]]["v"]

    def go(self, cid, spot, t):
        p = self.chips[cid]["path"]
        if p[-1][1] != corner(spot):
            assert len(p) == 1 or t >= p[-1][0] + 0.44, (self.chips[cid]["v"], p[-1][0], t)
            p.append((t, corner(spot)))
            self.settled = max(self.settled, t + 0.45)

    def swap(self, i, j, t):
        h = self.heap
        h[i], h[j] = h[j], h[i]
        self.go(h[i], NODE[i], t)
        self.go(h[j], NODE[j], t)

    def push(self, v, t_in, t_slot, t_up):
        assert t_in >= self.settled, (v, t_in, self.settled)     # the heap is at rest before the next add
        self.chips.append(dict(v=v, path=[(None, corner(IN))], appear=t_in, coral=None, gone=None))
        self.heap.append(len(self.chips) - 1)
        i = len(self.heap) - 1
        self.go(self.heap[i], NODE[i], t_slot)
        while i and self.val(i) < self.val((i - 1) // 2):
            self.swap(i, (i - 1) // 2, t_up)
            i = (i - 1) // 2
            t_up += 0.55

    def pop(self, t_coral, t_leave, t_down=0.0):
        """Throw out the top. The extra chip refills it: across, then up (to miss the left child), then down."""
        out = self.heap[0]
        self.chips[out]["coral"] = t_coral
        self.go(out, GONE, t_leave)
        self.chips[out]["gone"] = t_leave + 1.1
        assert len(self.heap) == 4                              # k = 3, so there is always one extra
        last = self.heap.pop()
        self.heap[0] = last
        self.go(last, (NODE[0][0], NODE[3][1]), t_leave + 0.25)
        self.go(last, NODE[0], t_leave + 0.7)
        t_down = max(t_down, t_leave + 1.15)
        i = 0
        while 2 * i + 1 < len(self.heap):
            c = 2 * i + 1
            if c + 1 < len(self.heap) and self.val(c + 1) <= self.val(c):
                c += 1
            if not self.val(c) < self.val(i):
                break
            self.swap(i, c, t_down)
            i = c
            t_down += 0.55
        return self.chips[out]["v"]

    def values(self):
        return [self.val(i) for i in range(len(self.heap))]

    def render(self):
        out = []
        for c in self.chips:
            el = walk_path(lambda x, y: cell(x, y, CW, CH, c["v"]), c["path"])
            if c["coral"] is not None:
                el += g("fade", c["coral"], walk_path(lambda x, y: cell(x, y, CW, CH, c["v"], "bad"), c["path"]))
            if c["appear"] is not None:
                el = g("fade", c["appear"], el)
            if c["gone"] is not None:
                el = g("out", c["gone"], el)
            out.append(el)
        return "\n".join(out)


def tree_frame():
    (rx, ry), (lx, ly), (qx, qy), (ex, ey) = NODE
    return "\n".join([
        line(rx, ry, lx, ly, MID, 3), line(rx, ry, qx, qy, MID, 3), line(lx, ly, ex, ey, MID, 2, True),
        *[f'<rect x="{x - CW / 2 - 3:g}" y="{y - CH / 2 - 3:g}" width="{CW + 6}" height="{CH + 6}" rx="8" fill="{P}"/>' for x, y in NODE[:3]],
        frame_box(ex - CW / 2 - 3, ey - CH / 2 - 3, CW + 6, CH + 6, MUT, 1.5, dash=True),
        txt(ex, 240, "one extra", 13, MUT),
        txt(rx - 34, ry + 5, "top", 14, LIME, "end", bold=True),
        txt(GONE[0], 86, "thrown out", 13, MUT),
    ])


def card_end(c):
    """Start of the last word of card c's narration: every result must be on screen by then."""
    return WORDS[c][-1][1] if c in WORDS else 99.0


def top_ring(t):
    rx, ry = NODE[0]
    return g("fade", t, frame_box(rx - CW / 2 - 4, ry - CH / 2 - 4, CW + 8, CH + 8, LIME, 3, 9))


figs = {}

# ---------- Cover: the input and every answer (final state) ----------
CX = lambda i: 104 + i * 60
cv = [txt(180, 30, "k = 3: report the 3rd highest", 15, LW, bold=True),
      txt(20, 76, "start", 14, MUT, "start")]
cv += [cell(CX(i), 50, 46, 40, v) for i, v in enumerate(START)]
cv.append(line(16, 110, 344, 110, MID))
cv.append(txt(20, 153, "add", 14, MUT, "start"))
cv.append(txt(20, 229, "returns", 14, LIME, "start", bold=True))
for i, (v, a) in enumerate(zip(ADDS, ANSWERS)):
    cv.append(cell(CX(i), 128, 46, 40, v))
    x = CX(i) + 23
    cv.append(f'<path d="M{x} 174 V196 m-6 -7 l6 7 l6 -7" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
    cv.append(cell(CX(i), 204, 46, 40, a, "hit"))
cv.append(txt(180, 278, "after every new score", 15, LW, bold=True))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: two calls, then the line ----------
C = card("Build a board that knows third place.")
p_k = at(C, "You get a number")
p_add = at(C, "Each add brings")
p_three = at(C, "Here k is three")
p_vals = [at(C, w) for w in ("forty,", "seventy,", "twenty and", "ninety.")]
p_60 = at(C, "Add sixty")
p_line = at(C, "Best first")
p_third = at(C, "third place is sixty")
LX = lambda i: 37 + i * 60
tp = [g("up", p_k, panel(8, 8, 182, 46, 10) + txt(99, 37, "KthLargest(k, nums)", 13, LIME, bold=True, code=True)),
      g("up", p_add, panel(198, 8, 154, 46, 10) + txt(275, 37, "add(val)", 14, LIME, bold=True, code=True)),
      txt(180, 80, "k = 3", 16, LW, cls="fade", d=p_three, bold=True, code=True)]
arrival = START + [ADDS[0]]
ranked = sorted(arrival, reverse=True)
assert ranked == [90, 70, 60, 40, 20]
for i, v in enumerate(arrival):
    j = ranked.index(v)
    t = p_vals[i] if i < 4 else p_60
    state = "on" if i < 4 else "hit"
    el = walk_path(lambda x, y: cell(x, y, 46, 40, v, state), [(None, (LX(i), 92)), (p_line + 0.1 * j, (LX(j), 172))])
    tp.append(g("fade", t, el))
tp.append(txt(180, 160, "best first", 13, LIME, cls="fade", d=p_line + 0.6, bold=True))
tp += [txt(LX(i) + 23, 232, str(i + 1), 13, MUT, cls="fade", d=p_line + 0.7) for i in range(5)]
tp.append(g("fade", p_third, frame_box(LX(2) - 4, 168, 54, 48)))
tp.append(caption("add(60) returns 60", p_third + 0.3, y=270, fs=17))
figs["TheProblem"] = "\n".join(tp)

# ---------- Every score takes its own place ----------
C = card("Every score takes its own place.")
q_30 = at(C, "Add thirty")
q_st = at(C, "the answer stays sixty")
q_80 = at(C, "Add eighty")
q_70 = at(C, "third place becomes seventy")
q_80b = at(C, "Add eighty again")
q_two = at(C, "Two equal scores")
q_fin = at(C, "third place is eighty")
PX = lambda i: 14 + i * 42
chips = {f"a{v}": dict(v=v, path=[(None, (PX(i), 100))], appear=None) for i, v in enumerate([90, 70, 60, 40, 20])}
order = list(chips)
ep = [txt(180, 28, "all scores, best first", 14, MUT)]
for cid, v, idx, t in (("n30", 30, 4, q_30), ("n80", 80, 1, q_80), ("m80", 80, 2, q_80b)):
    order.insert(idx, cid)
    chips[cid] = dict(v=v, path=[(None, (PX(idx), 48))], appear=t)
    for j, o in enumerate(order):
        pos = (PX(j), 100)
        if chips[o]["path"][-1][1] != pos:
            chips[o]["path"].append((t + 0.4, pos))
    want = {"n30": 60, "n80": 70, "m80": 80}[cid]
    assert chips[order[2]]["v"] == want
assert [chips[o]["v"] for o in order] == [90, 80, 80, 70, 60, 40, 30, 20]
for c in chips.values():
    el = walk_path(lambda x, y: cell(x, y, 38, 40, c["v"], "hit" if c["appear"] else "on", 15), c["path"])
    ep.append(g("fade", c["appear"], el) if c["appear"] else el)
ep.append(frame_box(PX(2) - 3, 96, 44, 48))
ep += [txt(PX(i) + 19, 164, str(i + 1), 13, LIME if i == 2 else MUT, bold=i == 2) for i in range(8)]
ep.append(panel(40, 184, 280, 52))
ep.append(swap_text(180, 216, ["third place: 60", "add(30) returns 60", "add(80) returns 70", "add(80) returns 80"],
                    [0.3, q_st, q_70, q_fin], fs=17, fills=[MUT, LW, LW, LIME]))
ep.append(caption("Equal scores fill two places.", q_two + 0.3, y=272))
figs["EachPlace"] = "\n".join(ep)

# ---------- The rules ----------
C = card("Scores only arrive. They never leave.")
r_start = at(C, "There are up to")
r_calls = at(C, "ten thousand adds")
r_quick = at(C, "So every add")
r_short = at(C, "k can be one more")
r_fill = at(C, "so the first add")
r_never = at(C, "And no score")
rl = [g("up", r_start, panel(8, 8, 344, 40, 10) + txt(22, 33, "up to 10,000 starting scores", 14, LW, "start")),
      g("up", r_calls, panel(8, 54, 344, 40, 10) + txt(22, 79, "up to 10,000 calls to add", 14, LW, "start")),
      caption("So every add must be quick.", r_quick, y=118),
      g("up", r_short, panel(8, 132, 344, 92, 10) + txt(22, 153, "k = 3, but only 2 starting scores", 14, LW, "start")
        + cell(22, 164, 46, 40, 50) + cell(76, 164, 46, 40, 10) + frame_box(130, 164, 46, 40, MUT, 1.5, 6, True)),
      g("pop", r_fill + 0.2, cell(130, 164, 46, 40, "add", "hit", 14)),
      txt(190, 189, "it fills third place", 13, LIME, "start", cls="fade", d=r_fill + 0.5, bold=True),
      g("up", r_never, panel(8, 236, 344, 50, 10) + txt(180, 267, "no score is ever removed", 16, CORAL, bold=True))]
figs["Rules"] = "\n".join(rl)

# ---------- Think first: can a lower score climb back? ----------
C = card("Can a low score ever climb back?")
t_line = at(C, "Look at the line")
t_vals = [at(C, w) for w in ("Ninety,", "seventy,", "forty,", "twenty.")]
t_behind = at(C, "Twenty sits behind")
t_new = at(C, "New scores keep coming")
t_leave = at(C, "none ever leave")
t_what = at(C, "What would have to happen")
TX = lambda i: 66 + i * 60
cb = []
for i, v in enumerate([90, 70, 40, 20]):
    cb.append(g("pop", t_vals[i], cell(TX(i), 128, 48, 44, v, "hit" if v == 20 else "on")))
    cb.append(txt(TX(i) + 24, 196, str(i + 1), 13, MUT, cls="fade", d=t_vals[i]))
cb.append(g("fade", t_behind, frame_box(TX(2) - 4, 124, 56, 52)))
cb.append(g("fade", t_behind + 0.4,
            f'<path d="M{TX(0)} 118 v-8 H{TX(2) + 48} v8" fill="none" stroke="{MUT}" stroke-width="2"/>'
            + txt((TX(0) + TX(2) + 48) / 2, 100, "3 scores ahead of 20", 13, LW, bold=True)))
for k, x in enumerate((TX(0) + 24, TX(1) + 24, TX(3) + 24)):
    cb.append(g("drop", t_new + 0.35 * k, g("fade", t_new + 0.35 * k,
                frame_box(x - 20, 36, 40, 36, LIME, 2, 6, True) + txt(x, 60, "?", 18, LIME, bold=True))))
cb.append(txt(180, 24, "new scores", 13, MUT, cls="fade", d=t_new))
cb.append(txt(180, 232, "none ever leave", 14, MUT, cls="fade", d=t_leave))
cb.append(caption("Can 20 ever be third again?", t_what, y=272, fs=17))
figs["ClimbBack"] = "\n".join(cb)

# ---------- The obvious way: keep all, sort a copy on every add ----------
C = card("Keep every score, and sort on each add.")
o_store = at(C, "Keep all the scores")
o_sort = at(C, "sort a copy")
o_60 = at(C, "Add sixty")
o_c1 = at(C, "and the copy says")
o_s1 = at(C, "the copy says sixty", word=3)
o_30 = at(C, "Add thirty")
o_c2 = at(C, "all six are")
o_s2 = at(C, "just to say sixty")
AX = lambda i: 28 + i * 52
sw = [txt(16, 26, "all scores, in arrival order", 13, MUT, "start", cls="fade", d=o_store),
      txt(16, 118, "a copy, sorted high to low", 13, MUT, "start", cls="fade", d=o_sort)]
values = START + ADDS[:2]
for i, v in enumerate(values):
    t = o_store + 0.2 * i if i < 4 else (o_60 if i == 4 else o_30)
    sw.append(g("pop", t, cell(AX(i), 38, 44, 40, v, "on" if i < 4 else "hit", 17)))


def sorted_copy(n, t):
    vals = values[:n]
    rank = sorted(vals, reverse=True)
    out = []
    for i, v in enumerate(vals):
        j = rank.index(v)
        out.append(g("fade", t, move(t + 0.35, AX(i) - AX(j), 38 - 132, cell(AX(j), 132, 44, 40, v, "on", 17))))
    assert rank[2] == 60
    return "".join(out)


sw.append(g("out", o_30 + 0.1, sorted_copy(5, o_c1) + g("fade", o_s1, frame_box(AX(2) - 4, 128, 52, 48))))
sw.append(sorted_copy(6, o_c2) + g("fade", o_s2, frame_box(AX(2) - 4, 128, 52, 48)))
sw.append(panel(40, 196, 280, 76))
sw.append(swap_text(180, 224, ["sorted 5 scores", "sorted all 6, again"], [o_c1 + 0.4, o_c2 + 0.4], fs=14, fills=[MUT, CORAL]))
sw.append(swap_text(180, 254, ["add(60) returns 60", "add(30) returns 60"], [o_s1 + 0.2, o_s2 + 0.2], fs=17, fills=[LIME, LIME]))
figs["SortWay"] = "\n".join(sw)

# ---------- The cost of sorting on every add ----------
C = card("Every add sorts the old scores again.")
k_one = at(C, "Sorting n scores")
k_grow = at(C, "the list only grows")
k_start = at(C, "Start with ten thousand")
k_total = at(C, "about two billion steps")
k_old = at(C, "mostly redoing")
sc = [txt(16, 24, "add", 13, MUT, "start"), txt(328, 24, "sorts", 13, MUT)]
seen, rowsv = list(START), []
for v in ADDS:
    seen.append(v)
    rowsv.append(sorted(seen, reverse=True))
for r, (vals, new) in enumerate(zip(rowsv, ADDS)):
    y = 36 + r * 32
    d = 0.3 + r * 0.25 if r == 0 else k_grow + 0.3 * (r - 1)
    cells = txt(16, y + 18, str(new), 14, LIME, "start", bold=True, code=True)
    newest = len(vals) - 1 - vals[::-1].index(new)
    for i, v in enumerate(vals):
        cells += cell(62 + i * 31, y, 28, 26, v, "hit" if i == newest else "off", 13)
    cells += txt(328, y + 18, str(len(vals)), 14, CORAL if r else MUT, bold=True)
    sc.append(g("up", d, cells))
sc.append(txt(180, 184, "one sort of n scores: about n log n steps", 13, LW, cls="fade", d=k_one))
sc.append(txt(180, 204, "dim: put in order again", 13, MUT, cls="fade", d=k_old))
sc.append(panel(40, 218, 280, 68))
sc.append(txt(180, 242, "10,000 scores, then 10,000 adds", 13, MUT, cls="fade", d=k_start))
sc.append(txt(180, 270, "about 2,000,000,000 steps", 16, CORAL, cls="fade", d=k_total, bold=True, code=True))
figs["SortCost"] = "\n".join(sc)

# ---------- A better way: only the best three, sorted ----------
C = card("Keep only the best three, in order.")
b_below = at(C, "A score below third place")
b_keep = at(C, "So keep just")
b_first = at(C, "The answer is the first")
b_60 = at(C, "Add sixty")
b_slide = at(C, "It slides into place")
b_drop = at(C, "forty drops off")
b_but = at(C, "But when k is large")
b_shift = at(C, "shift thousands")
BX = lambda i: 98 + i * 58
BY = 108
old = KthLargestSortedK(K, START)
assert old.best == [40, 70, 90] and old.add(60) == 60 and old.best == [60, 70, 90]


def chip(v, path, coral=None, state="on"):
    el = walk_path(lambda x, y: cell(x, y, 48, 44, v, state), path)
    if coral is not None:
        el += g("fade", coral, walk_path(lambda x, y: cell(x, y, 48, 44, v, "bad"), path))
    return el


shift_l = b_keep + 0.4
shift_r = b_slide
close = b_drop + 0.9
bt = [txt(180, 30, "the best three, low to high", 14, MUT, cls="fade", d=b_keep),
      g("out", b_keep + 0.2, chip(20, [(None, (BX(0), BY)), (b_below + 0.9, (BX(0), 184))], coral=b_below + 0.4)),
      chip(70, [(None, (BX(2), BY)), (shift_l, (BX(1), BY)), (shift_r, (BX(2), BY)), (close, (BX(1), BY))]),
      chip(90, [(None, (BX(3), BY)), (shift_l, (BX(2), BY)), (shift_r, (BX(3), BY)), (close, (BX(2), BY))]),
      g("out", close - 0.3, chip(40, [(None, (BX(1), BY)), (shift_l, (BX(0), BY)), (b_drop + 0.3, (BX(0), 184))], coral=b_drop)),
      g("fade", b_60, chip(60, [(None, (BX(1), 44)), (b_slide + 0.1, (BX(1), BY)), (close, (BX(0), BY))], state="hit")),
      g("fade", b_first, frame_box(BX(0) - 4, BY - 4, 56, 52) + txt(BX(0) + 24, 172, "answer", 13, LIME, bold=True)),
      txt(180, 222, "add(60) returns 60", 16, LW, cls="fade", d=close + 0.4, bold=True),
      g("up", b_but, panel(12, 236, 336, 52)),
      txt(180, 258, "keeping order means shifting", 13, MUT, cls="fade", d=b_but + 0.2),
      txt(180, 278, "large k: thousands of moves per add", 14, CORAL, cls="fade", d=b_shift, bold=True)]
figs["BestThree"] = "\n".join(bt)

# ---------- The key idea: the smallest of the best, on top ----------
C = card("Only the lowest of the best matters.")
y_ans = at(C, "The answer is the smallest")
y_drop = at(C, "so is the score you drop")
y_order = at(C, "The others can be")
y_heap = at(C, "A min heap")
y_log = at(C, "about log k steps")
y_pat = at(C, "Part fourteen of Coding")
tree = [(180, 82), (108, 156), (252, 156)]
rowpos = [(122, 82), (180, 82), (238, 82)]
ki = [g("fade", y_heap + 0.3, line(180, 82, 108, 156, MID, 3) + line(180, 82, 252, 156, MID, 3))]
for i, v in enumerate([60, 70, 90]):
    path = [(None, (rowpos[i][0] - 24, rowpos[i][1] - 22)), (y_heap, (tree[i][0] - 24, tree[i][1] - 22))]
    el = walk_path(lambda x, y: cell(x, y, 48, 44, v), path)
    if i == 0:
        el += g("fade", y_ans + 0.3, walk_path(lambda x, y: cell(x, y, 48, 44, v, "hit"), path))
    ki.append(el)
ki.append(g("out", y_heap, txt(122, 40, "answer", 14, LIME, cls="fade", d=y_ans + 0.3, bold=True)
            + txt(122, 132, "next to drop", 13, CORAL, cls="fade", d=y_drop + 0.3, bold=True)))
ki.append(txt(180, 40, "top: the answer, and next to drop", 14, LIME, cls="fade", d=y_heap + 0.5, bold=True))
ki.append(txt(180, 162, "any order", 13, MUT, cls="fade", d=y_order + 0.3))
ki.append(txt(180, 210, "a min heap of k scores", 15, LW, cls="fade", d=y_heap + 0.6, bold=True))
ki.append(txt(180, 232, "add or remove: about log k steps", 13, MUT, cls="fade", d=y_log))
ki.append(g("up", y_pat, panel(16, 248, 328, 40, 10)
            + txt(180, 273, "Coding Patterns, Part 14: Top K Elements", 13, LIME, bold=True)))
figs["KeyIdea"] = "\n".join(ki)


# ---------- The walks ----------
def bottom(notes, note_t, results, res_t):
    return "\n".join([swap_text(180, 262, notes, note_t, fs=13, fills=[MUT] * len(notes)),
                      swap_text(180, 286, results, res_t, fs=16, fills=[LIME] * len(results))])


C = card("Build it from the starting scores.")
w_empty = at(C, "The heap starts empty")
w_40 = at(C, "Forty goes in")
w_70 = at(C, "Seventy sits below")
w_20 = at(C, "Twenty rises")
w_20r = at(C, "rises to the top", nth=1)
w_90 = at(C, "Ninety makes four")
w_small = at(C, "so the smallest")
w_out = at(C, "is thrown out")
w_40r = at(C, "Forty rises")
w_third = at(C, "That is third place")
h = Heap()
h.push(40, w_40 - 0.2, w_40 + 0.1, w_40 + 0.6)
h.push(70, w_70 - 0.2, w_70 + 0.1, w_70 + 0.6)
h.push(20, w_20 - 0.2, w_20 + 0.1, max(w_20r + 0.1, w_20 + 0.55))
assert h.values() == TRACE[2][3]
h.push(90, w_90 - 0.2, w_90 + 0.2, w_90 + 0.8)
assert h.values() == TRACE[3][1]
assert h.pop(w_small + 0.3, w_out + 0.1, w_40r + 0.1) == TRACE[3][2] == 20
w_ring = max(w_third, h.settled)
assert w_ring <= card_end(C)
assert h.values() == TRACE[3][3] == [40, 70, 90]
figs["WalkBuild"] = "\n".join([
    tree_frame(), h.render(), top_ring(w_ring),
    bottom(["empty", "1 score", "2 scores", "3 scores", "4 scores: one too many", "3 scores: the best three"],
           [w_empty, w_40, w_70, w_20, w_90, w_40r],
           ["third place: 40"], [w_ring]),
])

C = card("A low score goes straight back out.")
x_60 = at(C, "Add sixty")
x_four = at(C, "That makes four")
x_40 = at(C, "the smallest, forty")
x_leaves = at(C, "forty, leaves", word=1)
x_top = at(C, "Sixty is on top")
x_30 = at(C, "Add thirty")
x_rise = at(C, "It rises to the top")
x_out = at(C, "is thrown right back")
x_stays = at(C, "The answer stays sixty")
h = Heap(TRACE[3][3])
h.push(60, x_60, x_60 + 0.5, x_four + 0.3)
assert h.values() == TRACE[4][1]
assert h.pop(x_40 + 0.1, x_leaves) == 40
x_done1 = max(x_top + 0.2, h.settled)
assert x_done1 < x_30
assert h.values() == TRACE[4][3] == [60, 70, 90]
h.push(30, x_30, x_30 + 0.5, x_rise + 0.1)
assert h.values() == TRACE[5][1]
assert h.pop(x_out, x_out + 0.3) == 30
x_done2 = max(x_stays, h.settled)
assert x_done2 <= card_end(C)
assert h.values() == TRACE[5][3] == [60, 70, 90]
figs["WalkCalls"] = "\n".join([
    tree_frame(), h.render(), top_ring(x_done1),
    bottom(["start: 40, 70, 90", "add 60: push it", "4 scores: drop the smallest, 40", "add 30: push it", "30 is the smallest: drop it"],
           [0.3, x_60, x_40, x_30, x_out],
           ["add(60) returns 60", "add(30) returns 60"], [x_done1, x_done2]),
])

C = card("Equal scores can both stay.")
e_80 = at(C, "Add eighty")
e_60 = at(C, "Sixty is the smallest")
e_leaves = at(C, "so it leaves")
e_rise = at(C, "and seventy rises")
e_ret = at(C, "Return seventy")
e_80b = at(C, "Add eighty again")
e_70 = at(C, "Now seventy leaves")
e_on = at(C, "and eighty is on top")
e_holds = at(C, "The heap holds")
h = Heap(TRACE[5][3])
h.push(80, e_80, e_80 + 0.5, e_80 + 1.0)
assert h.values() == TRACE[6][1]
assert h.pop(e_60 + 0.3, e_leaves + 0.2, e_rise + 0.35) == 60
e_done1 = max(e_ret, h.settled)
assert e_done1 < e_80b
assert h.values() == TRACE[6][3] == [70, 80, 90]
h.push(80, e_80b, e_80b + 0.5, e_80b + 1.0)
assert h.values() == TRACE[7][1]
assert h.pop(e_70 + 0.1, e_70 + 0.6) == 70
e_done2 = max(e_on + 0.2, h.settled)
assert e_done2 <= card_end(C)
assert sorted(h.values()) == [80, 80, 90] and h.values()[0] == 80 == TRACE[7][3][0]
figs["WalkTies"] = "\n".join([
    tree_frame(), h.render(), top_ring(e_done1),
    bottom(["start: 60, 70, 90", "add 80: drop the smallest, 60", "add 80: drop the smallest, 70", "the best three: 80, 80, 90"],
           [0.3, e_80, e_80b, e_holds],
           ["add(80) returns 70", "add(80) returns 80"], [e_done1, e_done2]),
])

# ---------- Code (must match solution.py line for line) ----------
KW, W = LIME, LW
CODE = [
    (0, [("import ", KW), ("heapq", W)]),
    (0, [("class ", KW), ("KthLargest:", W)]),
    (1, [("def ", KW), ("__init__(self, k, nums):", W)]),
    (2, [("self.k = k", W)]),
    (2, [("self.heap = []", W)]),
    (2, [("for ", KW), ("num ", W), ("in ", KW), ("nums:", W)]),
    (3, [("self.add(num)", LIME)]),
    (1, [("def ", KW), ("add(self, val):", W)]),
    (2, [("heapq.heappush(self.heap, val)", W)]),
    (2, [("if ", KW), ("len(self.heap) > self.k:", W)]),
    (3, [("heapq.heappop(self.heap)", W)]),
    (2, [("return ", KW), ("self.heap[0]", LIME)]),
]
C = card("Push, trim to k, read the top.")
m_push = at(C, "Add pushes")
m_pop = at(C, "If there are now")
m_ret = at(C, "Then it returns")
m_init = at(C, "The constructor just calls")
figs["Code"] = "\n".join([
    code_window(CODE, y0=8, lh=21, marks=[(8, 1, m_push, m_pop), (9, 2, m_pop, m_ret),
                                          (11, 1, m_ret, m_init), (5, 2, m_init, None)]),
])

# ---------- Cost: three bars to scale ----------
C = card("Billions of steps become thousands.")
c_in = at(C, "Take ten thousand")
c_sort = at(C, "Sorting every time")
c_list = at(C, "The sorted best k")
c_heap = at(C, "The heap does")
c_total = at(C, "under three hundred thousand")


def bar(y, v, color, d):
    w = max(3, 328 * v / SORT_STEPS)
    return f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y}" width="{w:.1f}" height="22" rx="{min(5, w / 2):g}" fill="{color}"/>'


figs["Cost"] = "\n".join([
    txt(180, 24, "10,000 adds, k near 10,000", 14, LW, cls="fade", d=c_in, bold=True),
    txt(16, 58, "sort on every add", 13, MUT, "start", cls="fade", d=c_sort),
    bar(66, SORT_STEPS, CORAL, c_sort + 0.1),
    txt(344, 108, "about 2 billion steps", 14, CORAL, "end", cls="fade", d=c_sort + 0.6, bold=True),
    txt(16, 132, "best k, kept sorted", 13, MUT, "start", cls="fade", d=c_list),
    bar(140, SHIFTS, CORAL, c_list + 0.1),
    txt(16 + 328 * SHIFTS / SORT_STEPS + 8, 156, "100,000,000 shifts", 14, CORAL, "start", cls="fade", d=c_list + 0.5, bold=True),
    txt(16, 196, "min heap: a push and a pop per add", 13, MUT, "start", cls="fade", d=c_heap),
    bar(204, HEAP_STEPS, LIME, c_heap + 0.1),
    txt(28, 220, "under 300,000 steps", 14, LIME, "start", cls="fade", d=c_total, bold=True),
    txt(180, 258, "about 14 levels per push or pop", 13, LW, cls="fade", d=c_heap + 0.8),
    txt(180, 282, "bars to scale; the last is a sliver", 13, MUT, cls="fade", d=c_total + 0.6),
])

# ---------- Watch out: only letting in scores that beat the top ----------
C = card("A short heap must not skip anyone.")
u_try = at(C, "A tempting version")
u_short = at(C, "But the start may be")
u_start = at(C, "start with fifty")
u_add = at(C, "then add five")
u_skip = at(C, "so it is skipped")
u_ten = at(C, "the answer is ten")
u_real = at(C, "The real third highest")
u_fix = at(C, "Push first")
assert run(KthLargestNoFill, 3, [50, 10], [5]) == [10] and run(KthLargest, 3, [50, 10], [5]) == [5]
BUG = [
    (0, [("if ", KW), ("val > self.heap[0]:", CORAL)]),
    (1, [("heapq.heapreplace(self.heap, val)", W)]),
]
wo = [code_window(BUG, y0=8, lh=20, d0=u_try),
      txt(16, 106, "heap, k = 3", 13, MUT, "start", cls="fade", d=u_short),
      g("pop", u_start, cell(40, 116, 46, 40, 10)),
      g("pop", u_start + 0.4, cell(96, 116, 46, 40, 50)),
      g("fade", u_short + 0.3, frame_box(152, 116, 46, 40, MUT, 1.5, 6, True)),
      txt(175, 176, "empty", 13, MUT, cls="fade", d=u_short + 0.3),
      txt(63, 176, "top", 13, LIME, cls="fade", d=u_start, bold=True)]
five = [(None, (290, 116)), (u_skip + 0.2, (290, 164))]
wo.append(g("fade", u_add, walk_path(lambda x, y: cell(x, y, 46, 40, 5, "hit"), five)
            + g("fade", u_skip, walk_path(lambda x, y: cell(x, y, 46, 40, 5, "bad"), five))))
wo.append(txt(252, 141, "add", 13, MUT, cls="fade", d=u_add))
wo.append(g("out", u_fix - 0.3, txt(228, 192, "5 > 10? no, skip", 13, CORAL, cls="fade", d=u_skip, bold=True)))
wo.append(panel(30, 204, 300, 58))
wo.append(swap_text(180, 228, ["returns 10 ✗"], [u_ten], fs=17, fills=[CORAL]))
wo.append(txt(180, 251, "scores 50, 10, 5: third is 5", 14, LW, cls="fade", d=u_real))
wo.append(caption("Push first, then trim ✓", u_fix, y=288, fs=16))
figs["WatchOut"] = "\n".join(wo)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))

# the code on the cards must match the tested file line for line
SRC = open(os.path.join(HERE, "solution.py")).read()
cls_src = SRC.split("class KthLargest:")[1].split("\n\n\n")[0]
body = ["import heapq", "class KthLargest:"] + [l.strip() for l in cls_src.splitlines() if l.strip()]
assert body == ["".join(t for t, _ in p) for _, p in CODE], body
assert "\nimport heapq\n" in SRC
for _, parts in BUG:
    assert "".join(t for t, _ in parts) in [l.strip() for l in SRC.split("class KthLargestNoFill:")[1].splitlines()]

os.makedirs(OUT, exist_ok=True)
for name, fig in figs.items():
    fig = "\n".join(l for l in fig.split("\n") if l.strip())
    assert "{" not in fig and "}" not in fig and 'id="' not in fig, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', fig):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', fig):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(fig.strip() + "\n")
print("results land at", [round(t, 2) for t in (w_ring, x_done1, x_done2, e_done1, e_done2)])
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
