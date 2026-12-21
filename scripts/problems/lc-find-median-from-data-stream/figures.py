"""Generate the lc-find-median-from-data-stream short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-find-median-from-data-stream/figures.py src/components/shorts/figures/lc-find-median-from-data-stream
Walk timings come from public/shorts/lc-find-median-from-data-stream/audio/manifest.json when it exists;
before narration they are estimated from word positions. The heap walks replay the tested traces in solution.py.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (MedianFinder, MedianFinderInsort, MedianFinderSort, counts_walk,  # noqa: E402
                      heap_trace, run, sizes_only_trace, sort_steps)

OUT = sys.argv[1]
SLUG = "lc-find-median-from-data-stream"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

WALK1 = [("add", 8), ("add", -3), ("find",), ("add", 11), ("find",)]
WALK2 = [("add", 8), ("add", 1), ("add", -6), ("find",)]
OPS = WALK1 + WALK2
TR = heap_trace(OPS)
for cls in (MedianFinderSort, MedianFinderInsort, MedianFinder):
    assert run(cls, OPS) == [2.5, 8, 4.5]

SORT_STEPS = sort_steps(50_000)                 # alternate add, find: 25,000 finds
INSORT_SHIFTS = 25_000 * 24_999 // 2            # 25,000 adds, each the new smallest
LEVELS = math.ceil(math.log2(25_000))           # 15
HEAP_STEPS = 25_000 * 3 * LEVELS                # at most three heap steps per add
assert 4e9 < SORT_STEPS < 5e9 and INSORT_SHIFTS == 312_487_500 and HEAP_STEPS == 1_125_000

# ---------- narration timings ----------
YAML_PATH = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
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


# ---------- helpers (from the two-pointers, two-heaps and coin-change shorts) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    extra = ' font-weight="600"' + (' class="code"' if code else "")
    return txt(x, y, s, fs, fill, anchor, extra, cls, d)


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


def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, anchor="middle", code=True):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        cls = "fade code" if code else "fade"
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.3:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def frame_box(x, y, w, h, color=LIME, sw=2, rx=8):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def arrow_right(x1, x2, y, d, color=CORAL):
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y:g} H{x2:g} m-7 -6 l7 6 l-7 6" '
            f'fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round"/>')


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...]). Indent 16px per level."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    hd = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n_chars = 0
        for t, _ in parts:
            n_chars += len(t)
        assert 20 + 16 * ind + n_chars * fs * 0.6 < 348, parts
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hd:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{20 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def fmt(m):
    return str(int(m)) if m == int(m) else str(m)


# ---------- the heap scene engine (from two-heaps) ----------
class Scene:
    """Chips that move between heaps. Each heap shows its top in a framed slot and the rest as a pile."""

    def __init__(self, top, pile, better, draw):
        self.top, self.pile, self.better, self.draw = top, pile, better, draw
        self.c = {}
        self.H = {h: {"top": None, "pile": []} for h in top}

    def chip(self, cid, key, pos, appear=None, leave=None):
        self.c[cid] = {"key": key, "path": [(None, pos)], "appear": appear, "leave": leave}

    def go(self, cid, pos, t):
        p = self.c[cid]["path"]
        if p[-1][1] == pos:
            return
        if t is None:
            assert len(p) == 1, cid
            p[0] = (None, pos)
        else:
            p.append((t, pos))

    def push(self, h, cid, t, ordered=True):
        H, key = self.H[h], self.c[cid]["key"]
        if H["top"] is None:
            H["top"] = cid
            self.go(cid, self.top[h], t)
        elif ordered and self.better[h](key, self.c[H["top"]]["key"]):
            old = H["top"]
            H["pile"].append(old)
            self.go(old, self.pile[h](len(H["pile"]) - 1), t)
            H["top"] = cid
            self.go(cid, self.top[h], t)
        else:
            H["pile"].append(cid)
            self.go(cid, self.pile[h](len(H["pile"]) - 1), t)

    def pop(self, h, t_rise):
        H = self.H[h]
        cid, H["top"] = H["top"], None
        if H["pile"]:
            best = H["pile"][0]
            for o in H["pile"][1:]:
                if self.better[h](self.c[o]["key"], self.c[best]["key"]):
                    best = o
            H["pile"].remove(best)
            H["top"] = best
            self.go(best, self.top[h], t_rise)
            for i, o in enumerate(H["pile"]):
                self.go(o, self.pile[h](i), t_rise)
        return cid

    def tops(self):
        return {h: (self.c[H["top"]]["key"] if H["top"] else None) for h, H in self.H.items()}

    def render(self):
        out = []
        for cid, c in self.c.items():
            el = walk_path(lambda x, y, cid=cid: self.draw(cid, x, y), c["path"])
            if c["leave"] is not None:
                el = g("out", c["leave"], el)
            if c["appear"] is not None:
                el = g("fade", c["appear"], el)
            out.append(el)
        return "\n".join(out)


XC = {"L": 92, "R": 268}
TOPY, PILEY = 106, 162
QX = lambda i: 40 + i * 52   # op queue slots
QY = 10


def heap_scene(heads=("smaller half", "larger half"), subs=("lo: max heap", "hi: min heap")):
    s = Scene(top={h: (XC[h] - 20, TOPY) for h in XC},
              pile={h: (lambda i, h=h: (XC[h] - 66 + 46 * i, PILEY)) for h in XC},
              better={"L": lambda a, b: a > b, "R": lambda a, b: a < b},
              draw=lambda cid, x, y: cell(x, y, 40, 40, s.c[cid]["key"]))
    frame = []
    for h, head, sub in zip("LR", heads, subs):
        x = XC[h]
        frame.append(f'<rect x="{x - 80}" y="58" width="160" height="152" rx="12" fill="{P}"/>')
        frame.append(txt(x, 77, head, 14, LW, extra=' font-weight="600"'))
        frame.append(txt(x, 94, sub, 13, MUT))
        frame.append(frame_box(x - 25, TOPY - 5, 50, 50, LIME, 2, 9))
        frame.append(txt(x - 31, TOPY + 25, "top", 13, LIME, anchor="end"))
    return s, "\n".join(frame)


def box(y=220, h=58):
    return f'<rect x="40" y="{y}" width="280" height="{h}" rx="12" fill="{P}"/>'


def find_tag(x, y, state="panel", w=40, h=40):
    return cell(x, y, w, h, "find", state, 12)


def replay(s, ops, start, t=None, with_queue=True):
    """Place the chips of ops (indexes from `start` in OPS) at once."""
    for k, op in enumerate(ops):
        if op[0] != "add":
            continue
        _, num, side, moved, *_ = TR[start + k]
        cid = f"n{start + k}"
        if cid not in s.c:
            s.chip(cid, num, (0, 0))
        s.push(side, cid, t)
        if moved:
            src, dst = ("L", "R") if moved[0] == "L>R" else ("R", "L")
            c2 = s.pop(src, t)
            s.push(dst, c2, t)


figs = {}

# ---------- Cover: the call timeline and its three answers (final state) ----------
CX0, CP = 16, 50          # chip x start and pitch on the cover timeline
cv = [txt(16, 40, "calls, in order", 13, MUT, anchor="start")]
adds = [v for op in OPS if op[0] == "add" for v in [op[1]]]
assert adds == [8, -3, 11, 8, 1, -6]
answers = run(MedianFinder, OPS)
k_add = 0
find_after = []           # add index each find follows
for op in OPS:
    if op[0] == "add":
        k_add += 1
    else:
        find_after.append(k_add - 1)
assert find_after == [1, 2, 5]
for i, v in enumerate(adds):
    cv.append(cell(CX0 + i * CP, 54, 38, 40, v, "on", 16))
cv.append(f'<path d="M14 106 H346" stroke="{MID}" stroke-width="2"/>')
for j, (ai, ans) in enumerate(zip(find_after, answers)):
    gx = CX0 + ai * CP + 38 + (CP - 38) / 2 if ai < 5 else CX0 + ai * CP + 38 + 14
    cv.append(f'<path d="M{gx:g} 50 V140" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 4"/>')
    cv.append(txt(gx, 158, "find", 13, LIME))
    cv.append(cell(gx - 24, 166, 48, 40, fmt(ans), "hit", 17))
cv.append(txt(180, 246, "the median of every number so far", 14, LW))
cv.append(txt(180, 272, "after any add, at any moment", 13, MUT))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: two calls, interleaved ----------
C = card("Build a tool with two calls.")
p_add = at(C, "The first call")
p_find = at(C, "The second, find median")
p_arr = at(C, "Eight and minus three arrive")
p_says = at(C, "find median says")
p_half = at(C, "two and a half")
p_11 = at(C, "Then eleven arrives")
p_8 = at(C, "the answer is eight", word=3)
tp = [g("up", p_add, f'<rect x="8" y="8" width="168" height="58" rx="10" fill="{P}"/>'
         + bold(92, 32, "addNum(num)", 15, LIME, code=True) + txt(92, 54, "stores one number", 13, MUT)),
      g("up", p_find, f'<rect x="184" y="8" width="168" height="58" rx="10" fill="{P}"/>'
         + bold(268, 32, "findMedian()", 15, LIME, code=True) + txt(268, 54, "median so far", 13, MUT)),
      txt(16, 96, "calls, in order", 13, MUT, anchor="start", cls="fade", d=p_arr)]
PX = [24, 82, 140, 198, 256]    # 8, -3, find, 11, find
tp.append(g("pop", p_arr + 0.2, cell(PX[0], 108, 44, 44, 8)))
tp.append(g("pop", p_arr + 0.7, cell(PX[1], 108, 44, 44, -3)))
tp.append(g("pop", p_says, find_tag(PX[2], 108, "panel", 44, 44)))
tp.append(g("fade", p_says + 0.3, f'<path d="M{PX[2] + 22} 158 V176" stroke="{LIME}" stroke-width="2"/>'))
tp.append(g("pop", p_half, cell(PX[2] - 8, 180, 60, 40, "2.5", "hit", 17)))
tp.append(g("pop", p_11, cell(PX[3], 108, 44, 44, 11)))
tp.append(g("pop", p_11 + 0.6, find_tag(PX[4], 108, "panel", 44, 44)))
tp.append(g("fade", p_11 + 0.9, f'<path d="M{PX[4] + 22} 158 V176" stroke="{LIME}" stroke-width="2"/>'))
tp.append(g("pop", p_8, cell(PX[4] - 8, 180, 60, 40, "8", "hit", 17)))
tp.append(caption("A find can come after any add.", p_8 + 0.8, y=262))
figs["TheProblem"] = "\n".join(tp)

# ---------- Two middles: sort, then average ----------
C = card("Two middles? Return their average.")
m_sort = at(C, "Sorted,")
m_two = at(C, "two middles")
m_five = at(C, "Minus three plus eight")
m_half = at(C, "half of five")
m_dec = at(C, "can be a decimal")
X2 = {0: 120, 1: 196}
tm = [g("out", m_sort + 0.2, txt(180, 40, "in arrival order", 13, MUT, cls="fade", d=0.2)),
      txt(180, 40, "sorted", 13, LIME, extra=' font-weight="600"', cls="fade", d=m_sort + 0.5)]
tm.append(g("fade", 0.3, move(m_sort + 0.3, X2[0] - X2[1], 0, cell(X2[1], 60, 44, 44, 8))))
tm.append(g("fade", 0.3, move(m_sort + 0.3, X2[1] - X2[0], 0, cell(X2[0], 60, 44, 44, -3))))
tm.append(g("fade", m_two, cell(X2[0], 60, 44, 44, -3, "hit") + cell(X2[1], 60, 44, 44, 8, "hit")))
tm.append(txt(180, 132, "two middles", 13, LIME, extra=' font-weight="600"', cls="fade", d=m_two + 0.2))
tm.append(box(160, 64))
tm.append(swap_text(180, 200, ["(-3 + 8) / 2", "5 / 2 = 2.5"], [m_five, m_half], fs=20, fill=LW, final_fill=LIME))
tm.append(caption("The answer can be a decimal.", m_dec, y=262))
figs["TwoMiddles"] = "\n".join(tm)

# ---------- The rules ----------
C = card("Fifty thousand calls, in any order.")
r_num = at(C, "Numbers run from")
r_calls = at(C, "at most fifty thousand calls")
r_mix = at(C, "adds and finds in any order")
r_first = at(C, "Find median always comes")
r_fast = at(C, "So both calls must stay fast")
r_follow = at(C, "A follow up asks")
rl = []
rl.append(g("up", r_num, f'<rect x="8" y="8" width="344" height="62" rx="10" fill="{P}"/>'
            + txt(22, 26, "every number is between", 13, MUT, anchor="start")
            + f'<path d="M32 40 H328" stroke="{LW}" stroke-width="2"/>'
            + f'<path d="M32 34 V46 M180 34 V46 M328 34 V46" stroke="{LW}" stroke-width="2"/>'
            + bold(180, 62, "0", 13, LW, code=True)
            + bold(24, 62, "-100,000", 13, LIME, "start", code=True) + bold(336, 62, "100,000", 13, LIME, "end", code=True)))
pills = ["add", "add", "find", "add", "find", "find", "add"]
pl = "".join(cell(22 + i * 46, 104, 40, 26, p, "hit" if p == "find" else "on", 12) for i, p in enumerate(pills))
rl.append(g("up", r_calls, f'<rect x="8" y="78" width="344" height="62" rx="10" fill="{P}"/>'
            + txt(22, 96, "at most 50,000 calls", 13, MUT, anchor="start")))
rl.append(g("fade", r_mix, pl))
rl.append(g("up", r_first, f'<rect x="8" y="148" width="344" height="40" rx="10" fill="{P}"/>'
            + txt(22, 173, "find comes after at least one add", 14, LW, anchor="start")))
rl.append(caption("Both calls must stay fast.", r_fast, y=218, fs=16))
rl.append(g("up", r_follow, f'<rect x="8" y="236" width="344" height="48" rx="10" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="5 4"/>'
            + txt(22, 265, "follow up: every number in 0 to 100?", 14, MUT, anchor="start")))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: the middle moves half a step ----------
C = card("How far can the middle move?")
h_mid = at(C, "in the middle, twenty")
h_four = at(C, "Now four arrives")
h_half = at(C, "halfway between")
h_step = at(C, "It moved only half a step")
h_forty = at(C, "Then forty arrives")
h_back = at(C, "it steps back to twenty")
SX = lambda s: 22 + 46 * s
ROWY = 76
mm = [txt(180, 30, "sorted", 13, MUT, cls="fade", d=0.2)]
for s_, v in zip(range(1, 6), [12, 15, 20, 26, 31]):
    mm.append(g("fade", 0.3, cell(SX(s_), ROWY, 40, 40, v)))
mm.append(g("fade", h_four, move(h_four + 0.3, 0, -46, cell(SX(0), ROWY, 40, 40, 4, "hit"))))
mm.append(g("fade", h_forty, move(h_forty + 0.3, 0, -46, cell(SX(6), ROWY, 40, 40, 40, "hit"))))
# the middle marker: under 20, then halfway between 15 and 20, then back under 20
x20 = SX(3) + 20
x_half = (SX(2) + SX(3)) / 2 + 20
mid_el = walk_path(lambda x, y: (f'<path d="M{x:g} 128 l-8 12 h16 z" fill="{LIME}"/>' + bold(x, 160, "middle", 13, LIME)),
                   [(None, (x20, 0)), (h_half, (x_half, 0)), (h_back, (x20, 0))])
mm.append(g("fade", h_mid, mid_el))
mm.append(box(184, 58))
mm.append(swap_text(180, 220, ["median = 20", "(15 + 20) / 2 = 17.5", "median = 20"], [h_mid + 0.2, h_half + 0.3, h_back + 0.3],
                    fs=18, fill=LW, final_fill=LIME))
mm.append(caption("One number moves the middle half a step.", h_step + 0.2, y=272, fs=15))
figs["MiddleMoves"] = "\n".join(mm)

# ---------- The obvious way: a plain list, sort a copy on every find ----------
C = card("Keep every number, and sort when asked.")
o_app = at(C, "just appends")
o_sort = at(C, "sorts a copy")
o_mid = at(C, "reads the middle")
o_half = at(C, "so two and a half")
o_11 = at(C, "Eleven arrives")
o_again = at(C, "the next find sorts")
o_all = at(C, "all three numbers again")
LX = lambda i: 70 + i * 56
LY, CY = 40, 132
sw = [txt(16, 28, "list, in arrival order", 13, MUT, anchor="start", cls="fade", d=0.2),
      txt(16, 120, "sorted copy, made by each find", 13, MUT, anchor="start", cls="fade", d=o_sort)]
sw.append(g("pop", o_app, cell(LX(0), LY, 44, 44, 8)))
sw.append(g("pop", o_app + 0.5, cell(LX(1), LY, 44, 44, -3)))
sw.append(g("pop", o_11, cell(LX(2), LY, 44, 44, 11)))
# find 1: copy of [8, -3] sorted to [-3, 8]
c1 = (g("fade", o_sort, move(o_sort + 0.4, LX(1) - LX(0), LY - CY, cell(LX(0), CY, 44, 44, -3)))
      + g("fade", o_sort, move(o_sort + 0.4, LX(0) - LX(1), LY - CY, cell(LX(1), CY, 44, 44, 8)))
      + g("fade", o_mid, frame_box(LX(0) - 4, CY - 4, 108, 52, LIME, 3)))
sw.append(g("out", o_again, c1))
# find 2: copy of [8, -3, 11] sorted to [-3, 8, 11]
c2 = "".join(g("fade", o_again + 0.2, move(o_again + 0.6, LX(src) - LX(dst), LY - CY, cell(LX(dst), CY, 44, 44, v)))
             for v, src, dst in ((-3, 1, 0), (8, 0, 1), (11, 2, 2)))
sw.append(c2)
sw.append(g("fade", o_all + 0.6, frame_box(LX(1) - 4, CY - 4, 52, 52, LIME, 3)))
sw.append(box(204, 60))
sw.append(swap_text(180, 232, ["find 1: sorts 2 numbers", "find 2: sorts 3 numbers"], [o_sort, o_again], fs=13, fill=MUT, code=False))
sw.append(swap_text(180, 256, ["(-3 + 8) / 2 = 2.5", "median = 8"], [o_half, o_all + 0.8], fs=17, fill=LW, final_fill=LIME))
figs["SortWay"] = "\n".join(sw)

# ---------- The cost of sorting every find ----------
C = card("Every find sorts the same numbers again.")
k_forget = at(C, "Each find forgets")
k_nlog = at(C, "Sorting n numbers")
k_alt = at(C, "Alternate adds and finds")
k_total = at(C, "over four billion steps")
rows = [[8], [-3, 8], [-3, 8, 11], [-3, 8, 8, 11], [-3, 1, 8, 8, 11]]
new_val = [8, -3, 11, 8, 1]
sc = [txt(16, 22, "each find sorts every number again", 13, MUT, anchor="start", cls="fade", d=0.2)]
for r, vals in enumerate(rows):
    y = 34 + r * 30
    d = k_forget + 0.4 * r
    cells = txt(16, y + 18, f"find {r + 1}", 13, MUT, anchor="start")
    for i, v in enumerate(vals):
        is_new = r == 0 or i == vals.index(new_val[r])
        cells += cell(76 + i * 34, y, 30, 24, v, "on" if is_new else "off", 13)
    cells += txt(76 + len(vals) * 34 + 6, y + 18, f"{len(vals)} sorted", 13, CORAL if r else MUT, anchor="start")
    sc.append(g("up", d, cells))
sc.append(txt(16, 200, "dim: sorted before, and sorted again", 13, MUT, anchor="start", cls="fade", d=k_forget + 2.2))
sc.append(txt(16, 220, "one sort of n numbers: about n log n steps", 13, LW, anchor="start", cls="fade", d=k_nlog))
sc.append(box(232, 58))
sc.append(txt(180, 252, "50,000 calls, alternating", 13, MUT, cls="fade", d=k_alt))
sc.append(bold(180, 276, f"over {int(SORT_STEPS) // 10**9:,},000,000,000 steps", 17, CORAL, cls="fade", d=k_total, code=True))
figs["SortCost"] = "\n".join(sc)

# ---------- A better way: keep the list sorted (binary search, then shift) ----------
C = card("Keep the list sorted, and finds are free.")
i_bs = at(C, "Binary search finds")
i_shift = at(C, "But inserting there")
i_one = at(C, "Here one goes in")
i_read = at(C, "A find then just reads")
i_reach = at(C, "the shifts can reach")
i_why = i_reach + 2.6
IX = lambda s: 60 + s * 62
IY = 96
iw = [txt(16, 80, "sorted list", 13, MUT, anchor="start", cls="fade", d=0.2)]
iw.append(g("fade", 0.3, cell(IX(0), IY, 46, 44, -3)))
iw.append(g("fade", 0.3, move(i_one + 0.2, IX(1) - IX(2), 0, cell(IX(2), IY, 46, 44, 8))))
iw.append(g("fade", 0.3, move(i_one + 0.2, IX(2) - IX(3), 0, cell(IX(3), IY, 46, 44, 11))))
iw.append(g("fade", i_bs - 0.2, move(i_one + 0.8, 0, -66, cell(IX(1), IY, 46, 44, 1, "hit"))))
iw.append(g("out", i_one + 0.8, txt(IX(1) - 8, 54, "new: 1", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=i_bs - 0.2)))
# binary search probes: 8 (1 is smaller, go left), then -3 (1 is bigger): slot 1
iw.append(g("out", i_bs + 1.1, g("fade", i_bs + 0.3, frame_box(IX(1) - 4, IY - 4, 54, 52, LIME, 3)
                                   + txt(IX(1) + 23, 166, "1 < 8", 13, LIME, cls="", d=None))))
iw.append(g("out", i_shift - 0.1, g("fade", i_bs + 1.2, frame_box(IX(0) - 4, IY - 4, 54, 52, LIME, 3)
                                     + txt(IX(0) + 23, 166, "1 > -3", 13, LIME))))
iw.append(arrow_right(IX(1) + 6, IX(2) + 30, 156, i_shift + 0.3))
iw.append(arrow_right(IX(2) + 36, IX(3) + 30, 156, i_shift + 0.5))
iw.append(txt(IX(3) + 23, 180, "shift", 13, CORAL, extra=' font-weight="600"', cls="fade", d=i_shift + 0.6))
iw.append(g("fade", i_read, frame_box(IX(1) - 4, IY - 4, 116, 52, LIME, 3)))
iw.append(box(200, 64))
iw.append(swap_text(180, 226, ["find: read the middle", "alternating calls, up to"], [i_read, i_reach], fs=13, fill=MUT, code=False))
iw.append(swap_text(180, 252, ["(1 + 8) / 2 = 4.5", f"{INSORT_SHIFTS:,} shifts"], [i_read + 0.4, i_reach + 0.2], fs=17, fill=LIME, final_fill=CORAL))
iw.append(caption("All in order, but only the middle is read.", i_why, y=290, fs=14, color=MUT))
figs["InsortWay"] = "\n".join(iw)

# ---------- The key idea: the two middles at two tops ----------
C = card("Keep only the two middles within reach.")
k_two = at(C, "The median needs only")
k_max = at(C, "Keep the smaller half")
k_min = at(C, "Keep the larger half")
k_pat = at(C, "This is the two heaps pattern")
s, frame = heap_scene()
srt = [-6, -3, 1, 8, 8, 11]
for i, v in enumerate(srt):
    s.chip(f"s{i}", v, (QX(i) - 6, QY + 2), appear=0.2)
s.push("L", "s2", k_max + 0.5); s.push("L", "s0", k_max + 0.5); s.push("L", "s1", k_max + 0.5)
s.push("R", "s3", k_min + 0.5); s.push("R", "s5", k_min + 0.5); s.push("R", "s4", k_min + 0.5)
figs["KeyIdea"] = "\n".join([
    frame,
    g("out", k_max + 0.4, g("fade", k_two, f'<path d="M{QX(3) - 12} 6 V54" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 4"/>')),
    s.render(),
    box(222, 58),
    txt(180, 244, "largest small, smallest large: 1 and 8", 13, MUT, cls="fade", d=k_min + 1.0),
    bold(180, 268, "Coding Patterns, Part 10: Two Heaps", 15, LIME, cls="fade", d=k_pat),
])

# ---------- Tighten it: the left heap keeps the extra number ----------
C = card("Let the left heap keep the extra number.")
l_rule = at(C, "The left heap holds")
l_odd = at(C, "An odd count reads")
l_even = at(C, "An even count averages")
l_fix = at(C, "If an add breaks")


def mini(px, lo, hi, d, result, title):
    """A panel with two stacks; the top of each stack is framed."""
    out = [f'<rect x="{px}" y="44" width="164" height="190" rx="12" fill="{P}"/>',
           bold(px + 82, 66, title, 14, LW),
           txt(px + 42, 88, "lo", 13, MUT, extra=' class="code"'), txt(px + 122, 88, "hi", 13, MUT, extra=' class="code"')]
    for col, vals in ((px + 24, lo), (px + 104, hi)):
        for j, v in enumerate(vals):
            out.append(cell(col, 96 + j * 34, 36, 30, v, "on", 15))
        out.append(frame_box(col - 3, 93, 42, 36, LIME, 2, 7))
    out.append(bold(px + 82, 222, result, 14, LIME, code=True))
    return g("up", d, "".join(out))


figs["LeftExtra"] = "\n".join([
    bold(180, 24, "size of lo = size of hi, or one more", 14, LW, cls="fade", d=l_rule),
    mini(8, [1, -3, -6], [8, 11], l_odd, "lo top: 1", "odd: 5 numbers"),
    mini(188, [1, -3], [8, 11], l_even, "(1 + 8) / 2 = 4.5", "even: 4 numbers"),
    caption("Rule broken after an add? Move one top.", l_fix, y=270, fs=15),
])


# ---------- The walks ----------
def walk_fig(ops, start, times, notes, note_t, results, res_t, prior):
    s, frame = heap_scene()
    # queue of this walk's ops
    tags = []
    for k, op in enumerate(ops):
        x = QX(k)
        if op[0] == "add":
            s.chip(f"n{start + k}", op[1], (x, QY), appear=0.2)
        else:
            tags.append(g("fade", 0.2, find_tag(x, QY)))
            tags.append(g("fade", times[k], find_tag(x, QY, "hit")))
    # earlier chips, already placed
    for k in range(start):
        if OPS[k][0] == "add":
            s.chip(f"n{k}", OPS[k][1], (0, 0))
    replay(s, OPS[:start], 0)
    for k, op in enumerate(ops):
        if op[0] != "add":
            continue
        _, num, side, moved, lo, hi = TR[start + k]
        s.push(side, f"n{start + k}", times[k])
        if moved:
            src, dst = ("L", "R") if moved[0] == "L>R" else ("R", "L")
            t = moved_t[start + k]
            c2 = s.pop(src, t + 0.55)
            s.push(dst, c2, t)
        tops = s.tops()
        assert tops["L"] == max(lo) and (not hi or tops["R"] == min(hi)), (tops, lo, hi)
    return "\n".join([frame, "\n".join(prior), s.render(), "\n".join(tags), box(222, 58),
                      swap_text(180, 244, notes, note_t, fs=13, fill=MUT, code=False),
                      swap_text(180, 268, results, res_t, fs=17, fill=LW, final_fill=LIME)])


moved_t = {}
C = card("Five calls, two moves.")
w_8 = at(C, "Eight goes left")
w_m3 = at(C, "Minus three is not bigger")
w_mv1 = at(C, "so eight moves right")
w_f1 = at(C, "Find averages")
w_r1 = at(C, "two and a half")
w_11 = at(C, "Eleven goes right")
w_mv2 = at(C, "so eight moves back")
w_f2 = at(C, "Find reads the left top")
w_r2 = at(C, "the left top, eight", word=3)
moved_t[1], moved_t[3] = w_mv1 + 0.1, w_mv2 + 0.1
assert [TR[i][0] for i in range(5)] == ["add", "add", "find", "add", "find"]
assert TR[1][3] == ("L>R", 8) and TR[3][3] == ("R>L", 8)
figs["WalkOne"] = walk_fig(
    WALK1, 0, [w_8 + 0.1, w_m3 + 0.2, w_f1, w_11 + 0.1, w_f2],
    ["8: the first number, left", "-3 ≤ 8: left", "left has two extra: move 8", "equal sizes: average the tops",
     "11 > -3: right", "right is bigger: move 8 back", "left has the extra: its top"],
    [w_8, w_m3, w_mv1, w_f1, w_11, w_mv2, w_f2],
    ["lo 1, hi 0", "lo 2, hi 0", "lo 1, hi 1", "(-3 + 8) / 2 = 2.5", "lo 1, hi 2", "lo 2, hi 1", "median = 8"],
    [w_8 + 0.5, w_m3 + 0.7, w_mv1 + 0.8, w_r1, w_11 + 0.6, w_mv2 + 0.8, w_r2], [])

C = card("Equal numbers can sit on both sides.")
e_8 = at(C, "Another eight equals")
e_left = at(C, "so it goes left", nth=1)
e_mv = at(C, "so an eight moves right")
e_fine = at(C, "Equal numbers on both sides")
e_1 = at(C, "One goes left")
e_m6 = at(C, "Minus six goes left")
e_mv2 = at(C, "and eight moves right again")
e_f = at(C, "Find averages")
e_r = at(C, "four and a half")
moved_t[5], moved_t[7] = e_mv + 0.1, e_mv2 + 0.1
assert TR[5][2:4] == ("L", ("L>R", 8)) and TR[6][3] is None and TR[7][3] == ("L>R", 8)
figs["WalkTwo"] = walk_fig(
    WALK2, 5, [e_left + 0.1, e_1 + 0.1, e_m6 + 0.1, e_f],
    ["8 ≤ 8: equal goes left", "left has two extra: move 8", "8 on both sides: no left > right", "1 ≤ 8: left",
     "-6 ≤ 8: left", "left has two extra: move 8", "equal sizes: average the tops"],
    [e_8, e_mv, e_fine, e_1, e_m6, e_mv2, e_f],
    ["lo 2, hi 1", "lo 3, hi 1", "lo 2, hi 2", "lo 3, hi 2", "lo 4, hi 2", "lo 3, hi 3", "(1 + 8) / 2 = 4.5"],
    [0.3, e_left + 0.6, e_mv + 0.8, e_1 + 0.6, e_m6 + 0.6, e_mv2 + 0.8, e_r], [])

# ---------- Code (must match solution.py line for line) ----------
K_, Wt = LIME, LW
CODE_ADD = [
    (0, [("def ", K_), ("__init__(self):", Wt)]),
    (1, [("self.lo, self.hi = [], []", Wt)]),
    (0, [("def ", K_), ("addNum(self, num):", Wt)]),
    (1, [("if not ", K_), ("self.lo ", Wt), ("or ", K_), ("num <= -self.lo[0]:", Wt)]),
    (2, [("heappush(self.lo, -num)", Wt)]),
    (1, [("else", K_), (":", Wt)]),
    (2, [("heappush(self.hi, num)", Wt)]),
    (1, [("if ", K_), ("len(self.hi) > len(self.lo):", Wt)]),
    (2, [("heappush(self.lo, -heappop(self.hi))", LIME)]),
    (1, [("elif ", K_), ("len(self.lo) > len(self.hi) + 1:", Wt)]),
    (2, [("heappush(self.hi, -heappop(self.lo))", LIME)]),
]
CODE_FIND = [
    (0, [("def ", K_), ("findMedian(self):", Wt)]),
    (1, [("if ", K_), ("len(self.lo) > len(self.hi):", Wt)]),
    (2, [("return ", K_), ("-self.lo[0]", LIME)]),
    (1, [("return ", K_), ("(-self.lo[0] + self.hi[0]) / 2", LIME)]),
]
C = card("Push to a side, then fix the sizes.")
a_flip = at(C, "with its sign flipped")
a_cmp = at(C, "Compare with the left top")
a_fix = at(C, "If hi got bigger")
figs["CodeAdd"] = "\n".join([
    txt(16, 16, "class MedianFinder:", 13, MUT, anchor="start", extra=' class="code"'),
    code_window(CODE_ADD, y0=22, lh=20, hl=(8, 10), hl_d=a_fix),
    g("fade", a_cmp, f'<rect x="14" y="{22 + 44 + 3 * 20 - 15}" width="332" height="19" rx="4" fill="none" stroke="{LIME}" stroke-width="1.5"/>'),
    txt(16, 288, "lo stores -3 as 3, so its smallest is the largest", 13, MUT, anchor="start", cls="fade", d=a_flip),
])

C = card("Find median reads the tops.")
f_odd = at(C, "If lo holds the extra")
f_avg = at(C, "Otherwise, average")
f_half = at(C, "Dividing by two")
lo_store = [-1, 3, 6]   # lo holds 1, -3, -6 with signs flipped; heap order puts -1 first
figs["CodeFind"] = "\n".join([
    code_window(CODE_FIND, y0=8, lh=24),
    txt(16, 152, "after the walk, lo holds 1, -3, -6 as", 13, MUT, anchor="start", cls="fade", d=f_odd),
    g("up", f_odd + 0.3, "".join(cell(16 + i * 46, 162, 40, 34, v, "hit" if i == 0 else "on", 15) for i, v in enumerate(lo_store))),
    bold(170, 185, "-self.lo[0] = 1", 15, LIME, "start", cls="fade", d=f_odd + 0.8, code=True),
    box(214, 60),
    txt(180, 236, "sizes 3 and 3: average the tops", 13, MUT, cls="fade", d=f_avg),
    bold(180, 262, "(1 + 8) / 2 = 4.5", 18, LIME, cls="fade", d=f_half, code=True),
])

# ---------- Cost: three bars to scale ----------
C = card("From billions of steps to about a million.")
c_sort = at(C, "Sorting every find")
c_ins = at(C, "The sorted list can need")
c_heap = at(C, "Two heaps need")
c_look = at(C, "That is about a million steps") + 1.0


def bar_w(v):
    return max(3, 328 * v / SORT_STEPS)


figs["Cost"] = "\n".join([
    bold(180, 24, "50,000 calls, adds and finds alternating", 14, LW, cls="fade", d=0.2),
    txt(16, 56, "sort on every find", 13, MUT, anchor="start", cls="fade", d=c_sort),
    f'<rect class="grow" style="--d:{c_sort + 0.1:.2f}s" x="16" y="64" width="{bar_w(SORT_STEPS):.0f}" height="24" rx="5" fill="{CORAL}"/>',
    bold(344, 108, f"about {SORT_STEPS / 1e9:.1f} billion steps", 14, CORAL, "end", cls="fade", d=c_sort + 0.6),
    txt(16, 136, "keep the list sorted, worst case", 13, MUT, anchor="start", cls="fade", d=c_ins),
    f'<rect class="grow" style="--d:{c_ins + 0.1:.2f}s" x="16" y="144" width="{bar_w(INSORT_SHIFTS):.0f}" height="24" rx="3" fill="{CORAL}"/>',
    bold(16 + bar_w(INSORT_SHIFTS) + 8, 162, f"{INSORT_SHIFTS:,} shifts", 14, CORAL, "start", cls="fade", d=c_ins + 0.5),
    txt(16, 196, "two heaps: 3 heap steps per add", 13, MUT, anchor="start", cls="fade", d=c_heap),
    f'<rect class="grow" style="--d:{c_heap + 0.1:.2f}s" x="16" y="204" width="{bar_w(HEAP_STEPS):.0f}" height="24" rx="1.5" fill="{LIME}"/>',
    bold(28, 222, f"about {HEAP_STEPS:,} steps", 14, LIME, "start", cls="fade", d=c_heap + 0.5),
    caption("Bars to scale. A find is one look at the tops.", c_look, y=270, fs=13, color=MUT),
])

# ---------- Watch out: balancing sizes without comparing ----------
C = card("Balancing the sizes alone is not enough.")
b_7 = at(C, "Seven goes left")
b_1 = at(C, "one goes right")
b_4 = at(C, "four goes left")
b_fine = at(C, "The sizes look fine")
b_top = at(C, "but find returns seven")
b_real = at(C, "The real median is four")
b_fix = at(C, "Always compare")
sides, lo, hi = sizes_only_trace([7, 1, 4])
assert sides == ["L", "R", "L"] and lo == [4, 7] and hi == [1]
s, frame = heap_scene(heads=("left", "right"), subs=("lo: max heap", "hi: min heap"))
for k, v in enumerate([7, 1, 4]):
    s.chip(f"b{k}", v, (QX(k + 2) - 26, QY), appear=0.2)
for k, (side, t) in enumerate(zip(sides, [b_7, b_1, b_4])):
    s.push(side, f"b{k}", t + 0.1)
assert s.tops() == {"L": 7, "R": 1}
figs["WatchOut"] = "\n".join([
    frame, s.render(),
    g("fade", b_top, frame_box(XC["L"] - 25, TOPY - 5, 50, 50, CORAL, 4, 9)),
    g("fade", b_top, frame_box(XC["R"] - 25, TOPY - 5, 50, 50, CORAL, 4, 9)),
    txt(180, 136, "7 > 1", 15, CORAL, extra=' font-weight="600"', cls="fade", d=b_top + 0.3),
    box(222, 58),
    swap_text(180, 244, ["fill the smaller side, no compare", "sizes 2 and 1: fine", "sorted 1, 4, 7: the median is 4"],
              [b_7, b_fine, b_real], fs=13, fill=MUT, code=False),
    swap_text(180, 268, ["returns the left top: 7 ✗", "compare with the left top first ✓"], [b_top + 0.2, b_fix],
              fs=15, fill=CORAL, final_fill=LIME, code=False),
])

# ---------- Follow up: values 0 to 100, one counter each ----------
C = card("Numbers from zero to a hundred? Count them.")
n_keep = at(C, "Keep one counter per value")
n_add = at(C, "Add num adds one")
n_walk = at(C, "adds up the counts from zero")
n_mid = at(C, "With five numbers")
n_land = at(C, "which lands on forty")
n_steps = at(C, "Each find takes at most")
NUMS = [40, 97, 3, 40, 62]
k_pos, steps, med = counts_walk(NUMS)
assert (k_pos, med) == (3, 40)
HX = lambda v: 30 + 3 * v
BASE, BH = 196, 24
cn = [txt(180, 72, "101 counters, one per value", 13, MUT, cls="fade", d=n_keep)]
cn.append(g("fade", n_keep, f'<path d="M{HX(0) - 3} {BASE} H{HX(100) + 3}" stroke="{LW}" stroke-width="2"/>'
            + "".join(f'<path d="M{HX(v)} {BASE} V{BASE + 6}" stroke="{LW}" stroke-width="2"/>' + txt(HX(v), BASE + 22, str(v), 13, MUT)
                      for v in (0, 50, 100))))
cnt = {}
for i, v in enumerate(NUMS):
    t = n_add + 0.55 * i
    cn.append(g("pop", t, cell(66 + i * 48, 12, 40, 36, v, "on", 16)))
    h = cnt.get(v, 0)
    cnt[v] = h + 1
    cn.append(g("fade", t + 0.25, g("drop", t + 0.25, f'<rect x="{HX(v) - 2.5}" y="{BASE - BH * (h + 1)}" width="5" height="{BH - 2}" fill="{LIME}"/>')))
for v, c in cnt.items():
    cn.append(txt(HX(v), BASE - BH * c - 8, str(v), 13, LW, cls="fade", d=n_add + 0.55 * NUMS.index(v) + 0.4))
# the sweep: from 0 to 3 to 40, adding up the counts
sweep = walk_path(lambda x, y: f'<path d="M{x:g} 150 V{BASE + 4}" stroke="{CORAL}" stroke-width="3"/>',
                  [(None, (HX(0), 0)), (n_walk + 0.9, (HX(3), 0)), (n_walk + 2.0, (HX(40), 0))])
cn.append(g("fade", n_walk, sweep))
cn.append(box(226, 60))
assert steps == [(3, 1, 1), (40, 2, 3)]
cn.append(swap_text(180, 248, ["counted so far: 0", "counted so far: 1", "counted so far: 3, the middle"],
                    [n_walk + 0.3, n_walk + 1.3, n_walk + 2.4], fs=13, fill=MUT, code=False))
cn.append(swap_text(180, 274, ["5 numbers: middle is position 3", "position 3 is 40: median = 40", "each find: at most 101 steps"],
                    [n_mid, n_land, n_steps], fs=15, fill=LW, final_fill=LIME, code=False))
figs["Counts"] = "\n".join(cn)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = "\n".join(l for l in body.split("\n") if l.strip())
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the cards must match the tested file line for line
SRC = open(os.path.join(HERE, "solution.py")).read()
src_lines = [l.strip() for l in SRC.splitlines()]
for lines in (CODE_ADD, CODE_FIND):
    for ind, parts in lines:
        l = "".join(t for t, _ in parts)
        assert l.strip() in src_lines, l
# the shown block is the MedianFinder class, in order
cls_src = SRC.split("class MedianFinder:")[1].split("\nclass ")[0]
shown = ["".join(t for t, _ in p) for _, p in CODE_ADD + CODE_FIND]
body = [l.strip() for l in cls_src.splitlines() if l.strip()]
assert body == [l.strip() for l in shown], (body, shown)
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
