"""Generate the two-heaps short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/patterns/two-heaps/figures.py src/components/shorts/figures/two-heaps
Walk times come from public/shorts/two-heaps/audio/manifest.json (word timings), when it exists.
The heap walks are driven by the tested traces in two_heaps.py.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from two_heaps import trace, capital_trace  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
STREAM = [5, 9, 2, 3, 7, 8]
TR = trace(STREAM)
PROFITS, CAPITAL, K, W0 = [2, 4, 1, 6, 8], [1, 2, 3, 5, 9], 3, 2
CT = capital_trace(K, W0, PROFITS, CAPITAL)

# ---------- narration word timings ----------
try:
    MAN = json.load(open(os.path.join(ROOT, "public/shorts/two-heaps/audio/manifest.json")))["cards"]
except FileNotFoundError:
    MAN = []

def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())

def W(title, phrase, nth=0, default=1.0):
    """Start time (s) of the nth occurrence of phrase in the card whose text starts with title."""
    for c in MAN:
        if c["text"].startswith(title):
            words = [norm(w) for w in c["text"].split()]
            ph = [norm(w) for w in phrase.split()]
            hits = [i for i in range(len(words)) if words[i:i + len(ph)] == ph]
            if len(hits) > nth and len(c["words"]) == len(words):
                return c["words"][hits[nth]][0]
            print("WARN: no timing for", repr(phrase), "in", repr(title), file=sys.stderr)
            return default
    if MAN:
        print("WARN: no card titled", repr(title), file=sys.stderr)
    return default

# ---------- helpers (from two-pointers) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')

def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def g(cls, d, inner):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'

def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        t_el = f'<text class="fade code" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            t_el = f'<g class="out" style="--d:{times[k + 1] - 0.3:.2f}s">{t_el}</g>'
        parts.append(t_el)
    return "\n".join(parts)

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    hd = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hd:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

def arrow_down(x, y1, y2, d, color=MUT):
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x:g} {y1} V{y2} m-6 -7 l6 7 l6 -7" '
            f'fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round"/>')

# ---------- the heap scene engine ----------
class Scene:
    """Chips that move between heaps. Each heap shows its top in a framed slot and the rest as a pile.
    Every chip records its path; render() turns it into nested move groups."""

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

    def k(self, cid, h):
        key = self.c[cid]["key"]
        return key[h] if isinstance(key, dict) else key

    def push(self, h, cid, t):
        H = self.H[h]
        if H["top"] is None:
            H["top"] = cid
            self.go(cid, self.top[h], t)
        elif self.better[h](self.k(cid, h), self.k(H["top"], h)):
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
                if self.better[h](self.k(o, h), self.k(best, h)):
                    best = o
            H["pile"].remove(best)
            H["top"] = best
            self.go(best, self.top[h], t_rise)
            for i, o in enumerate(H["pile"]):
                self.go(o, self.pile[h](i), t_rise)
        return cid

    def render(self):
        out = []
        for cid, c in self.c.items():
            path = c["path"]
            fx, fy = path[-1][1]
            el = self.draw(cid, fx, fy)
            for k in range(len(path) - 1, 0, -1):
                (px, py), (t, (qx, qy)) = path[k - 1][1], path[k]
                el = f'<g class="move" style="--d:{t:.2f}s;--dx:{px - qx:g}px;--dy:{py - qy:g}px">{el}</g>'
            if c["leave"] is not None:
                el = g("out", c["leave"], el)
            if c["appear"] is not None:
                el = g("fade", c["appear"], el)
            out.append(el)
        return "\n".join(out)

# Median scenes: left = smaller half (max heap), right = larger half (min heap).
XC = {"L": 92, "R": 268}
TOPY, PILEY = 106, 162
QX = lambda i: 40 + i * 48     # stream queue slots
QY = 12

def med_scene(heads=("smaller half", "larger half"), subs=("max heap", "min heap")):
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
        frame.append(f'<rect x="{x - 25}" y="{TOPY - 5}" width="50" height="50" rx="9" fill="none" stroke="{LIME}" stroke-width="2"/>')
        frame.append(txt(x - 31, TOPY + 25, "top", 13, LIME, anchor="end"))
    return s, "\n".join(frame)

def med_box(y=220, h=56):
    return f'<rect x="40" y="{y}" width="280" height="{h}" rx="12" fill="{P}"/>'

def show_state(s, upto, t=None):
    """Replay the tested trace up to step `upto` (exclusive), placing chips at once (t None)."""
    for k in range(upto):
        num, side, moved, *_ = TR[k]
        s.push(side, f"n{k}", t)
        if moved:
            src, dst = ("L", "R") if moved[0] == "L>R" else ("R", "L")
            cid = s.pop(src, t)
            s.push(dst, cid, t)

def queue(s, start=0, appear=None):
    for k in range(start, len(STREAM)):
        s.chip(f"n{k}", STREAM[k], (QX(k), QY), appear=appear)

def fmt(m):
    return str(int(m)) if m == int(m) else str(m)

def med_text(k):
    num, side, moved, left, right, m = TR[k]
    if len(left) == len(right):
        return f"({max(left)} + {min(right)}) / 2 = {fmt(m)}"
    return f"median = {fmt(m)}"

figs = {}

# ---------- Cover: the final state ----------
s, frame = med_scene()
queue(s)
show_state(s, 6)
figs["Cover"] = "\n".join([
    frame, s.render(),
    med_box(222, 50),
    txt(180, 242, "median from the two tops", 13, MUT),
    f'<text x="180" y="264" text-anchor="middle" class="code" font-size="17" font-weight="600" fill="{LIME}">(5 + 7) / 2 = 6</text>',
])

# ---------- The problem: numbers arrive, a median is due after each ----------
TQ = "Find the middle of a stream."
qt = [W(TQ, w, default=2.5 + 0.5 * i) for i, w in enumerate(["Five,", "nine,", "two,", "three,", "seven,", "eight."])]
tq = []
tq.append(txt(16, 44, "stream", 13, MUT, anchor="start", cls="fade", d=0.2))
tq.append(txt(16, 154, "median so far", 13, MUT, anchor="start", cls="fade", d=0.2))
for i, v in enumerate(STREAM):
    x = QX(i)
    tq.append(g("pop", qt[i], cell(x, 54, 40, 40, v)))
    tq.append(g("fade", qt[i] + 0.15, f'<path d="M{x + 20} 102 V142" stroke="{MID}" stroke-width="2"/>'))
    tq.append(g("pop", qt[i] + 0.25, cell(x, 164, 40, 40, "?", "panel")))
tq.append(caption("One median after every number.", qt[-1] + 0.9, y=262))
figs["TheQuestion"] = "\n".join(tq)

# ---------- The median: sort, then take the middle (or the average of two) ----------
TM = "The median is the middle number in sorted order."
m_sort = W(TM, "sort to", default=3.0)
m_mid = W(TM, "The middle one,", default=4.6)
m_add = W(TM, "Add three,", default=6.4)
m_two = W(TM, "three and five.", default=7.6)
m_avg = W(TM, "their average,", default=9.0)
X4 = lambda i: 82 + i * 52
RY = 96
md = [g("out", m_sort, txt(180, 28, "in arrival order", 13, MUT, cls="fade", d=0.2)),
      txt(180, 28, "sorted", 13, LIME, extra=' font-weight="600"', cls="fade", d=m_sort + 0.4)]
# 5, 9, 2 arrive in order, then slide into sorted order; later 3 slides in and 5, 9 shift right
pos0 = {5: 0, 9: 1, 2: 2}
sorted1 = {2: 0, 5: 1, 9: 2}
sorted2 = {2: 0, 3: 1, 5: 2, 9: 3}
for v in (5, 9, 2):
    el = cell(X4(sorted2[v]), RY, 40, 40, v)
    hops = [(m_sort, X4(pos0[v]) - X4(sorted1[v])), (m_add + 0.1, X4(sorted1[v]) - X4(sorted2[v]))]
    for t, dx in hops[::-1]:
        if dx:
            el = f'<g class="move" style="--d:{t:.2f}s;--dx:{dx:g}px">{el}</g>'
    md.append(g("fade", 0.3, el))
md.append(g("fade", m_add, f'<g class="move" style="--d:{m_add + 0.55:.2f}s;--dy:-56px">{cell(X4(1), RY, 40, 40, 3)}</g>'))
# highlights: 5 alone, then 3 and 5
md.append(g("out", m_add - 0.05, g("fade", m_mid, cell(X4(1), RY, 40, 40, 5, "hit"))))
md.append(g("fade", m_two, cell(X4(1), RY, 40, 40, 3, "hit") + cell(X4(2), RY, 40, 40, 5, "hit")))
md.append(med_box(178, 56))
md.append(swap_text(180, 202, ["3 numbers: one middle", "4 numbers: two middles"], [m_mid, m_add + 0.6], fs=13, fill=MUT))
md.append(swap_text(180, 224, ["median = 5", "(3 + 5) / 2 = 4"], [m_mid + 0.2, m_avg], fs=17, fill=LW, final_fill=LIME))
md.append(caption("Even count: average the two middles.", m_avg + 0.8, y=270))
figs["Median"] = "\n".join(md)

# ---------- The obvious way: a sorted list, insert by shifting ----------
TS = "A sorted list works, but slowly."
s_slide = W(TS, "slides into its place,", default=5.5)
s_shift = W(TS, "shifts one step right.", default=7.0)
s_mid = W(TS, "read the middle.", default=8.4)
s_worst = W(TS, "One insert", default=9.5)
s_big = W(TS, "a hundred thousand", default=11.5)
X5 = lambda i: 56 + i * 52
sl = [txt(16, 26, "sorted list", 13, MUT, anchor="start", cls="fade", d=0.2)]
for i, v in enumerate([2, 3, 5]):
    sl.append(g("fade", 0.3, cell(X5(i), 64, 40, 40, v)))
sl.append(g("fade", 0.3, f'<g class="move" style="--d:{s_shift:.2f}s;--dx:-52px">{cell(X5(4), 64, 40, 40, 9)}</g>'))
sl.append(g("fade", s_slide, f'<g class="move" style="--d:{s_shift + 0.6:.2f}s;--dy:-50px">{cell(X5(3), 64, 40, 40, 7, "hit")}</g>'))
sl.append(txt(X5(3) - 8, 40, "new: 7", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=s_slide))
sl.append(f'<path class="draw" style="--d:{s_shift:.2f}s" pathLength="1" d="M{X5(3) + 20} 116 H{X5(4) + 14} m-7 -6 l7 6 l-7 6" fill="none" stroke="{CORAL}" stroke-width="2" stroke-linecap="round"/>')
sl.append(g("fade", s_mid, f'<rect x="{X5(2) - 3}" y="61" width="46" height="46" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/>'))
sl.append(txt(X5(2) + 20, 136, "middle: 5", 13, LIME, extra=' font-weight="600"', cls="fade", d=s_mid + 0.2))
# worst case: a new smallest number shifts every number
X7 = lambda i: 40 + i * 34
sl.append(txt(344, 166, "a new smallest number", 13, MUT, anchor="end", cls="fade", d=s_worst))
row5 = "".join(cell(X7(i + 1), 176, 30, 30, v, "on", 14) for i, v in enumerate([2, 3, 5, 7, 8, 9]))
sl.append(g("fade", s_worst, f'<g class="move" style="--d:{s_worst + 0.6:.2f}s;--dx:-34px">{row5}</g>'))
sl.append(g("fade", s_worst + 0.3, f'<g class="move" style="--d:{s_worst + 1.1:.2f}s;--dy:-34px">{cell(X7(0), 176, 30, 30, 1, "hit", 14)}</g>'))
sl.append(txt(X7(7) + 6, 196, "6 shifts", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=s_worst + 1.2))
sl.append(txt(180, 246, "100,000 numbers:", 13, MUT, cls="fade", d=s_big))
sl.append(txt(180, 270, "up to 5,000,000,000 shifts", 16, CORAL, extra=' font-weight="600"', cls="fade", d=s_big + 0.3))
figs["SortedList"] = "\n".join(sl)

# ---------- Think first: split, shuffle each half, does the median change? ----------
TH = "Which numbers does the median need?"
h_split = W(TH, "Split", default=2.6)
h_shuf = W(TH, "Now shuffle", default=6.5)
h_q = W(TH, "Does the median change?", default=9.0)
X6 = lambda i: 35 + i * 50
th = []
order = [2, 3, 5, 7, 8, 9]
perm = {0: 1, 1: 2, 2: 0, 3: 4, 4: 5, 5: 3}   # value at slot i ends at slot perm[i]: 5 2 3 | 9 7 8
for i, v in enumerate(order):
    side = -14 if i < 3 else 14
    fin = perm[i]
    el = cell(X6(fin) + side, 70, 40, 40, v, "on")
    if fin != i:
        el = f'<g class="move" style="--d:{h_shuf + 0.4 + 0.15 * (i % 3):.2f}s;--dx:{X6(i) - X6(fin):g}px">{el}</g>'
    el = f'<g class="move" style="--d:{h_split:.2f}s;--dx:{-side}px">{el}</g>'
    th.append(g("fade", 0.3, el))
for x0, x1, label in ((X6(0) - 14, X6(2) + 26, "smaller half"), (X6(3) + 14, X6(5) + 54, "larger half")):
    th.append(g("fade", h_split + 0.4, f'<path d="M{x0} 124 v8 H{x1} v-8" fill="none" stroke="{MUT}" stroke-width="2"/>' + txt((x0 + x1) / 2, 152, label, 13, MUT)))
th.append(g("out", h_shuf + 0.3, txt(180, 40, "sorted", 13, MUT, cls="fade", d=0.3)))
th.append(txt(180, 40, "shuffled", 13, CORAL, extra=' font-weight="600"', cls="fade", d=h_shuf + 0.6))
th.append(med_box(184, 52))
th.append(swap_text(180, 217, ["median = (5 + 7) / 2 = 6", "median = ?"], [h_split + 1.0, h_q], fs=16, fill=LW, final_fill=LIME))
th.append(caption("Shuffle each half. Does the median change?", h_q + 0.6, y=272))
figs["TwoHalves"] = "\n".join(th)

# ---------- The idea: a heap shows its top (same numbers into a max heap and a min heap) ----------
TT = "A heap always shows you its top."
t_max = W(TT, "A max heap", default=4.5)
t_min = W(TT, "a min heap", default=6.0)
t_top = W(TT, "Seeing the top", default=7.8)
t_log = W(TT, "Adding a number", default=9.3)
s, frame = med_scene(heads=("max heap", "min heap"), subs=("largest on top", "smallest on top"))
vals = [5, 2, 9, 3]
QX4 = lambda i: 88 + i * 48
ht = [t_max - 1.4 + 0.75 * i for i in range(4)]
for i, v in enumerate(vals):
    for h in "LR":
        s.chip(f"{h}{i}", v, (QX4(i), QY), appear=0.2)
for i in range(4):
    for h in "LR":
        s.push(h, f"{h}{i}", ht[i])
figs["HeapTop"] = "\n".join([
    frame, s.render(),
    med_box(222, 58),
    txt(180, 244, "see the top: 1 step", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_top),
    txt(180, 266, "add, or remove the top: about log n steps", 13, LW, cls="fade", d=t_log),
])

# ---------- The idea: each half in its own heap, tops face each other ----------
TP = "Put each half in its own heap."
p_small = W(TP, "Keep the smaller half", default=2.4)
p_large = W(TP, "Keep the larger half", default=5.2)
p_face = W(TP, "The two tops face", default=8.2)
s, frame = med_scene()
srt = [2, 3, 5, 7, 8, 9]
for i, v in enumerate(srt):
    s.chip(f"s{i}", v, (QX(i), QY), appear=0.2)
s.push("L", "s2", p_small + 0.4); s.push("L", "s0", p_small + 0.4); s.push("L", "s1", p_small + 0.4)
s.push("R", "s3", p_large + 0.4); s.push("R", "s5", p_large + 0.4); s.push("R", "s4", p_large + 0.4)
figs["Split"] = "\n".join([
    frame,
    g("out", p_small + 0.3, g("fade", 0.2, f'<path d="M{QX(3) - 4} 8 V56" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 4"/>')),
    s.render(),
    med_box(222, 56),
    txt(180, 242, "the tops face each other", 13, MUT, cls="fade", d=p_face),
    f'<text class="fade code" style="--d:{p_face + 0.6:.2f}s" x="180" y="266" text-anchor="middle" font-size="17" font-weight="600" fill="{LIME}">median = (5 + 7) / 2 = 6</text>',
])

# ---------- Rule one: a new number joins its half ----------
TJ = "A new number joins the half it belongs to."
j_cmp = W(TJ, "Compare it", default=2.8)
j_go = W(TJ, "Here two", default=8.0)
s, frame = med_scene()
queue(s, 0)
show_state(s, 2)
s.push("L", "n2", j_go + 0.9)
figs["Join"] = "\n".join([
    frame, s.render(),
    g("out", j_go + 0.9, g("fade", j_cmp, f'<rect x="{QX(2) - 4}" y="{QY - 4}" width="48" height="48" rx="9" fill="none" stroke="{LIME}" stroke-width="2"/>')),
    med_box(222, 56),
    txt(180, 244, "not bigger than the left top: go left", 13, MUT, cls="fade", d=j_cmp + 0.6),
    f'<text class="fade code" style="--d:{j_go:.2f}s" x="180" y="268" text-anchor="middle" font-size="17" font-weight="600" fill="{LIME}">2 ≤ 5, so 2 goes left</text>',
])

# ---------- Rule two: rebalance ----------
TB = "Keep the two halves balanced."
b_in = W(TB, "Three is below five,", default=2.4)
b_count = W(TB, "Now the left", default=4.6)
b_move = W(TB, "When one heap", default=6.8)
b_why = W(TB, "Five is the largest", default=9.4)
s, frame = med_scene()
queue(s, 0)
show_state(s, 3)
s.push("L", "n3", b_in + 0.6)
cid = s.pop("L", b_move + 1.4)
s.push("R", cid, b_move + 0.8)
figs["Rebalance"] = "\n".join([
    frame, s.render(),
    med_box(222, 56),
    swap_text(180, 244, ["3 ≤ 5: left", "left 3, right 1: two extra", "move the left top across"], [b_in + 0.6, b_count, b_move + 0.8], fs=13, fill=MUT),
    swap_text(180, 268, ["left 2, right 2", "every left ≤ every right"], [b_move + 1.9, b_why], fs=16, fill=LW, final_fill=LIME),
])

# ---------- Rule three: read the median from the tops ----------
TR3 = "Read the median from the tops."
r_eq = W(TR3, "Three and five", default=4.6)
r_seven = W(TR3, "Then seven", default=6.4)
r_extra = W(TR3, "The right has", default=8.2)
s, frame = med_scene()
queue(s, 0)
show_state(s, 4)
s.push("R", "n4", r_seven + 0.6)
figs["ReadTops"] = "\n".join([
    frame, s.render(),
    med_box(222, 56),
    swap_text(180, 244, ["equal sizes: average the tops", "one extra on the right: its top"], [1.0, r_extra], fs=13, fill=MUT),
    swap_text(180, 268, ["(3 + 5) / 2 = 4", "median = 5"], [r_eq, r_extra + 0.6], fs=17, fill=LW, final_fill=LIME),
])

# ---------- The walk: the whole stream, synced to the narration ----------
TW = "Six numbers, six medians."
SAY = ["Five", "Nine", "Two", "Three", "Seven", "Eight"]
SO = ["five.", "seven.", "five.", "four.", "five.", "six."]
ta = []   # arrival (spoken number)
tso = []  # "so <median>"
tmv = {}  # "five moves" for steps with a move
for k in range(6):
    ta.append(W(TW, SAY[k] + " goes", default=2.4 + 2.2 * k))
for k in range(6):
    occ = SO[:k].count(SO[k])
    tso.append(W(TW, "so " + SO[k], nth=occ, default=ta[k] + 1.2))
tmv[3] = W(TW, "and five moves across,", default=ta[3] + 1.0)
tmv[5] = W(TW, "and five moves back,", default=ta[5] + 1.0)
s, frame = med_scene()
queue(s, 0, appear=0.2)
for k, (num, side, moved, left, right, m) in enumerate(TR):
    s.push(side, f"n{k}", ta[k] + 0.1)
    if moved:
        src, dst = ("L", "R") if moved[0] == "L>R" else ("R", "L")
        t = tmv[k] + 0.1
        cid = s.pop(src, t + 0.55)
        s.push(dst, cid, t)
notes, note_t = [], []
for k, (num, side, moved, left, right, m) in enumerate(TR):
    ref = None if k == 0 else TR[k - 1][3]
    if ref is None:
        notes.append("5: the first number, left")
    else:
        top = max(ref)
        notes.append(f"{num} ≤ {top}: left" if side == "L" else f"{num} > {top}: right")
    note_t.append(ta[k])
    if moved:
        notes.append(f"{'left' if moved[0] == 'L>R' else 'right'} has two extra: move {moved[1]}")
        note_t.append(tmv[k])
wk = [frame, s.render(), med_box(222, 56),
      swap_text(180, 244, notes, note_t, fs=13, fill=MUT),
      swap_text(180, 268, [med_text(k) for k in range(6)], [t + 0.05 for t in tso], fs=17, fill=LW, final_fill=LIME)]
figs["Trace"] = "\n".join(wk)

# ---------- Cost, bars to scale, n = 100,000 ----------
n = 100_000
shifts = n * (n - 1) // 2           # worst case: every new number is the smallest
heap_steps = 3 * n * 17             # two pushes and one pop, each about log2(100,000) ~ 17 levels
w_heap = max(3, 328 * heap_steps / shifts)
figs["Cost"] = "\n".join([
    txt(180, 28, "steps for n = 100,000 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 66, "sorted list, worst case", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="74" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 120, f"about {round(shifts / 10**9) * 10**9:,} shifts", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.2),
    txt(16, 156, "two heaps: 3 heap steps per number", 13, MUT, anchor="start", cls="fade", d=1.6),
    f'<rect class="grow" style="--d:1.7s" x="16" y="164" width="{w_heap:.0f}" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 182, "about 5,000,000 steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=1.9),
    txt(180, 226, "a heap step is about log n, 17 here", 13, MUT, cls="fade", d=2.3),
    caption("Bars drawn to scale.", 2.7, y=270, color=MUT),
])

# ---------- Code: add (must match two_heaps.py) ----------
K_, Wt = LIME, LW
CODE_ADD = [
    (0, [("def ", K_), ("add(small, large, num):", Wt)]),
    (1, [("if not ", K_), ("small ", Wt), ("or ", K_), ("num <= -small[0]:", Wt)]),
    (2, [("heappush(small, -num)", Wt)]),
    (1, [("else", K_), (":", Wt)]),
    (2, [("heappush(large, num)", Wt)]),
    (1, [("if ", K_), ("len(small) > len(large) + 1:", Wt)]),
    (2, [("heappush(large, -heappop(small))", LIME)]),
    (1, [("elif ", K_), ("len(large) > len(small) + 1:", Wt)]),
    (2, [("heappush(small, -heappop(large))", LIME)]),
]
figs["CodeAdd"] = "\n".join([
    code_window(CODE_ADD, y0=8, hl=(6, 8)),
    txt(16, 266, "small stores each number negated,", 13, MUT, anchor="start", cls="fade", d=1.8),
    txt(16, 286, "so its smallest value is the largest number", 13, MUT, anchor="start", cls="fade", d=1.8),
])

CODE_MED = [
    (0, [("def ", K_), ("median(small, large):", Wt)]),
    (1, [("if ", K_), ("len(small) > len(large):", Wt)]),
    (2, [("return ", K_), ("-small[0]", LIME)]),
    (1, [("if ", K_), ("len(large) > len(small):", Wt)]),
    (2, [("return ", K_), ("large[0]", LIME)]),
    (1, [("return ", K_), ("(-small[0] + large[0]) / 2", LIME)]),
]
neg = [-5, -3, -2]
figs["CodeMedian"] = "\n".join([
    code_window(CODE_MED, y0=8),
    txt(16, 222, "small holds 5, 3, 2 as", 13, MUT, anchor="start", cls="fade", d=1.4),
    g("up", 1.6, "".join(cell(16 + i * 46, 234, 40, 36, v, "hit" if i == 0 else "on", 15) for i, v in enumerate(neg))),
    txt(16, 290, "small[0]", 13, LIME, anchor="start", cls="fade code", d=1.9),
    f'<path class="draw" style="--d:2.1s" pathLength="1" d="M162 252 H214 m-7 -6 l7 6 l-7 6" fill="none" stroke="{LIME}" stroke-width="2" stroke-linecap="round"/>',
    f'<text class="fade code" style="--d:2.4s" x="226" y="258" font-size="17" font-weight="600" fill="{LIME}">-(-5) = 5</text>',
])

# ---------- Second shape: maximize capital ----------
CX = {"L": 92, "R": 268}
ARRIVE = [3, 0, 4, 2, 1]          # the order projects are shown arriving (indexes into CAPITAL/PROFITS)
QXC = lambda i: 34 + i * 60

def cap_scene():
    cs = Scene(top={h: (CX[h] - 26, 104) for h in CX},
               pile={h: (lambda i, h=h: (CX[h] - 55 + (i % 2) * 58, 158 + (i // 2) * 48)) for h in CX},
               better={"L": lambda a, b: a < b, "R": lambda a, b: a > b},
               draw=None)

    def proj(cid, x, y):
        cost, profit = cs.c[cid]["proj"]
        return (f'<g><rect x="{x:g}" y="{y:g}" width="52" height="42" rx="6" fill="{LW}"/>'
                f'<text x="{x + 26:g}" y="{y + 18:g}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{G}">+{profit}</text>'
                f'<text x="{x + 26:g}" y="{y + 35:g}" text-anchor="middle" font-size="12" fill="{G}">needs {cost}</text></g>')
    cs.draw = proj
    for j, i in enumerate(ARRIVE):
        cs.chip(f"p{i}", {"L": CAPITAL[i], "R": PROFITS[i]}, (QXC(j), 4))
        cs.c[f"p{i}"]["proj"] = (CAPITAL[i], PROFITS[i])
    frame = [f'<rect x="{CX[h] - 80}" y="56" width="160" height="202" rx="12" fill="{P}"/>' for h in "LR"] + [
        txt(92, 75, "locked", 14, LW, extra=' font-weight="600"'), txt(92, 92, "min heap by cost", 13, MUT),
        txt(268, 75, "ready", 14, LW, extra=' font-weight="600"'), txt(268, 92, "max heap by profit", 13, MUT),
    ] + [f'<rect x="{CX[h] - 31}" y="99" width="62" height="52" rx="9" fill="none" stroke="{LIME}" stroke-width="2"/>' for h in "LR"]
    return cs, "\n".join(frame)

def coins_box(d=None):
    box = (f'<rect x="124" y="2" width="112" height="46" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
           + txt(150, 31, "coins", 13, MUT))
    return g("fade", d, box) if d is not None else box

# Setup: projects arrive and sink into the locked min heap; the cheapest ends on top.
TCS = "One heap can feed the other."
cs_locked = W(TCS, "A min heap keeps", default=4.5)
cs_ready = W(TCS, "A max heap will keep", default=8.5)
cs_coins = W(TCS, "You start with two coins,", default=12.0)
cs, frame = cap_scene()
for j, i in enumerate(ARRIVE):
    cs.c[f"p{i}"]["appear"] = 0.3 + 0.25 * j
    cs.push("L", f"p{i}", cs_locked + 0.3 + 0.55 * j)
figs["CapitalSetup"] = "\n".join([
    frame, cs.render(),
    g("fade", cs_ready, f'<rect x="{CX["R"] - 31}" y="99" width="62" height="52" rx="9" fill="{MID}" opacity=".5"/>'),
    txt(268, 214, "empty for now", 13, MUT, cls="fade", d=cs_ready + 0.3),
    coins_box(cs_coins),
    f'<text class="fade code" style="--d:{cs_coins + 0.2:.2f}s" x="204" y="33" text-anchor="middle" font-size="20" font-weight="600" fill="{LW}">2</text>',
    txt(16, 282, "3 projects to pick", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_coins + 1.0),
])

# The walk: three rounds, synced to the narration.
TCW = "Unlock what you can afford, then take the best."
u_t = [W(TCW, p, default=1.0 + 4 * r) for r, p in enumerate(["coins unlock two", "Six unlocks", "Twelve unlocks"])]
k_t = [W(TCW, p, default=3.5 + 4 * r) for r, p in enumerate(["Take the best, plus", "Take plus six,", "Take plus eight,"])]
so_t = [W(TCW, w, default=5 + 4 * r) for r, w in enumerate(["so six", "so twelve", "so twenty."])]
cs, frame = cap_scene()
for j, i in enumerate(ARRIVE):
    cs.push("L", f"p{i}", None)
for r, (w_before, unlocked, best, w_after) in enumerate(CT):
    for j, _ in enumerate(unlocked):
        tj = u_t[r] + 0.2 + 0.65 * j
        cid = cs.pop("L", tj + 0.5)
        assert cs.c[cid]["proj"] == unlocked[j], (cs.c[cid]["proj"], unlocked[j])
        cs.push("R", cid, tj)
    cid = cs.pop("R", k_t[r] + 0.7)
    assert cs.c[cid]["proj"][1] == best
    cs.go(cid, (154, 4), k_t[r] + 0.1)
    cs.c[cid]["leave"] = so_t[r] - 0.1
figs["Capital"] = "\n".join([
    frame, coins_box(), cs.render(),
    swap_text(204, 33, [str(CT[0][0])] + [str(r[3]) for r in CT], [0.2] + so_t, fs=20, fill=LW, final_fill=LIME),
    swap_text(180, 282, [f"round {r + 1}: {CT[r][0]} coins, take +{CT[r][2]}" for r in range(3)] + ["3 projects: 2 coins became 20"],
              [u_t[0], u_t[1], u_t[2], so_t[2] + 0.5], fs=14, fill=MUT, final_fill=LIME),
])

CODE_CAP = [
    (0, [("def ", K_), ("max_capital(k, w, profits, capital):", Wt)]),
    (1, [("locked = list(zip(capital, profits))", Wt)]),
    (1, [("heapify(locked)", Wt)]),
    (1, [("ready = []", Wt)]),
    (1, [("for ", K_), ("_ ", Wt), ("in ", K_), ("range(k):", Wt)]),
    (2, [("while ", K_), ("locked ", Wt), ("and ", K_), ("locked[0][0] <= w:", Wt)]),
    (3, [("cost, profit = heappop(locked)", Wt)]),
    (3, [("heappush(ready, -profit)", LIME)]),
    (2, [("if not ", K_), ("ready:", Wt)]),
    (3, [("break", K_)]),
    (2, [("w -= heappop(ready)", LIME)]),
    (1, [("return ", K_), ("w", Wt)]),
]
figs["CodeCapital"] = code_window(CODE_CAP, y0=10, lh=20, hl=(7, 10))

# ---------- Where it shows up: two panels ----------
def panel(y, h, title, body, d):
    return (f'<g class="up" style="--d:{d}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')
win = [4, 1, 6, 3, 8, 2, 5]
XW = lambda i: 24 + i * 46
wcells = "".join(cell(XW(i), 44, 38, 34, v, "off" if i == 0 else "on", 15) for i, v in enumerate(win))
wcells += g("out", 1.6, cell(XW(0), 44, 38, 34, 4, "on", 15))
wcells += g("fade", 1.9, cell(XW(4), 44, 38, 34, 8, "hit", 15))
wbox = f'<g class="move" style="--d:1.6s;--dx:-46px"><rect x="{XW(1) - 5}" y="39" width="{46 * 4 - 2}" height="44" rx="8" fill="none" stroke="{LIME}" stroke-width="2"/></g>'
v1 = wcells + wbox + txt(22, 108, "each step, one joins and one leaves", 13, MUT, anchor="start")
ks = Scene(top={"R": (40, 174)}, pile={"R": (lambda i: (100 + 46 * i, 174))},
           better={"R": lambda a, b: a < b}, draw=lambda cid, x, y: cell(x, y, 40, 36, ks.c[cid]["key"], "on", 15))
for cid, v in (("a", 5), ("b", 7), ("c", 9)):
    ks.chip(cid, v, (0, 0))
    ks.push("R", cid, None)
ks.chip("d", 8, (290, 174), appear=2.6)
ks.push("R", "d", 3.2)
gone = ks.pop("R", 4.0)
ks.c[gone]["leave"] = 3.7
v2 = (f'<rect x="35" y="169" width="50" height="46" rx="8" fill="none" stroke="{LIME}" stroke-width="2"/>' + ks.render() +
      txt(22, 240, "k = 3: a min heap of the 3 largest. A bigger", 13, MUT, anchor="start") +
      txt(22, 260, "number pushes in, and the top pops out.", 13, MUT, anchor="start"))
figs["Variants"] = "\n".join([
    panel(8, 116, "Median of a sliding window", v1, 0.2),
    panel(136, 150, "The k largest: one heap is enough", v2, 2.2),
])

# ---------- Spot it ----------
items = ["Numbers arrive over time", "A median, or a middle", "The best among what is open now"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 52
    sp.append(f'<g class="up" style="--d:{0.2 + 0.35 * k:.2f}s"><rect x="8" y="{y}" width="344" height="44" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 29}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 28}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:1.6s"><rect x="8" y="182" width="344" height="96" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="208" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="236" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">What is the largest of the small ones,</text>'
          f'<text x="180" y="260" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">and the smallest of the big ones?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = "\n".join(l for l in body.split("\n") if l.strip())
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
