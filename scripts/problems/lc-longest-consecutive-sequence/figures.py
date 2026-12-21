"""Generate the lc-longest-consecutive-sequence short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-longest-consecutive-sequence/figures.py src/components/shorts/figures/lc-longest-consecutive-sequence
Walk timings come from the narration's word timings (public/shorts/lc-longest-consecutive-sequence/audio/manifest.json).
"""
import inspect, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import trace_naive, trace_set, trace_sorted  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

NUMS = [15, 4, 9, 14, 3, 16, 5, 13]
N = len(NUMS)
SORTED = sorted(NUMS)

# ---------- narration timings (by sentence, so a word edit cannot shift the sync) ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-longest-consecutive-sequence", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []

def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def _card(title):
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) == len(c["words"]):
                return c, toks
    return None, None

def _sents(toks):
    out, cur = [], []
    for i, t in enumerate(toks):
        cur.append(i)
        if re.search(r"[.?!][\"')]*$", t):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out

def S(title, k, default=None):
    """Start time of sentence k (0 is the title)."""
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            return c["words"][ss[k][0]][0]
        raise KeyError((title, k))
    return 2.0 + 3.0 * k

def E(title, k, default=None):
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            return c["words"][ss[k][-1]][1]
        raise KeyError((title, k))
    return 2.0 + 3.0 * k + 2.5

def Wd(title, k, word, n=1, default=None):
    """Start time of the n-th occurrence of word inside sentence k."""
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            hits = [i for i in ss[k] if norm(toks[i]) == norm(word)]
            if len(hits) >= n:
                return c["words"][hits[n - 1]][0]
        raise KeyError((title, k, word, n))
    return 2.0 + 3.0 * k + 0.4 * n

# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return f'<g{a}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}"/>{mark}</g>'

CW, GAP = 36, 5
STEP = CW + GAP

def x0_for(n, w=CW, gap=GAP):
    return (360 - (n * w + (n - 1) * gap)) / 2

def cxn(i, n=N, w=CW, gap=GAP):
    return x0_for(n, w, gap) + i * (w + gap) + w / 2

def row(y, vals, states=None, w=CW, gap=GAP, h=44, fs=22):
    states = states or ["on"] * len(vals)
    x0 = x0_for(len(vals), w, gap)
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))

def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=()):
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

def walk(inner, hops):
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out

def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, code=True, fills=None):
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)

def ptr_down(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 -12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y - 20}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')

def idx_labels(y, d):
    return "\n".join(txt(cxn(i), y, str(i), 13, MUT, cls="fade", d=d) for i in range(N))

def arrow_path(d_attr, t, color=LIME, w=3):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d_attr}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

def spread(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)] if n > 1 else [a]

# ---------- number line (values 2 to 16) ----------
LV0, LV1, LPITCH, LWID = 2, 16, 22, 20
LX0 = (360 - (LV1 - LV0 + 1) * LPITCH + (LPITCH - LWID)) / 2

def lx(v):
    return LX0 + (v - LV0) * LPITCH

def lcx(v):
    return lx(v) + LWID / 2

def nline(y, d, h=26, cls="fade"):
    """All slots of the number line: present numbers as cells, missing numbers as dashed boxes."""
    out = []
    for v in range(LV0, LV1 + 1):
        if v in NUMS:
            out.append(cell(lx(v), y, LWID, h, v, "on", 12, cls, d))
        else:
            out.append(f'<rect class="{cls}" style="--d:{d:.2f}s" x="{lx(v):g}" y="{y}" width="{LWID}" height="{h}" rx="5" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="3 3"/>')
    return "\n".join(out)

def slot(v, y, state, d, h=26, cls="fade"):
    return cell(lx(v), y, LWID, h, v, state, 12, cls, d)

def bracket_under(x1, x2, y, t, color=LIME, w=2.5):
    return arrow_path(f"M{x1:g} {y} v8 H{x2:g} v-8", t, color, w)

def bracket_over(x1, x2, y, t, color=LIME, w=2.5):
    return arrow_path(f"M{x1:g} {y} v-8 H{x2:g} v8", t, color, w)

def tri_down(x, y, t, color=LIME):
    return f'<path class="pop" style="--d:{t:.2f}s" d="M{x:g} {y} l-5 -8 h10 z" fill="{color}"/>'

def ring_row(x, y, w, h, t, color=LIME, cls="fade"):
    return f'<rect class="{cls}" style="--d:{t:.2f}s" x="{x - 4:g}" y="{y - 4}" width="{w + 8:g}" height="{h + 8}" rx="9" fill="none" stroke="{color}" stroke-width="3"/>'

def sq(x, y, w, h, color, t=None, rx=4):
    a = f' class="fade" style="--d:{t:.2f}s"' if t is not None else ""
    return f'<rect{a} x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{color}"/>'

def cap_swap(vals, times, y=284, fs=15, fills=None):
    return swap_text(180, y, vals, times, fs=fs, fills=fills, code=False)

figs = {}
ANS = 4
assert solution.longest_consecutive(NUMS) == ANS == solution.longest_naive(NUMS) == solution.longest_sorted(NUMS)
IDX_OF = {v: i for i, v in enumerate(NUMS)}
FRONTS = [3, 9, 13]
RUNS = [(3, 5), (9, 9), (13, 16)]
S_RUN = ["hit" if v in (13, 14, 15, 16) else "on" for v in NUMS]

# ---------- Cover ----------
figs["Cover"] = "\n".join([
    txt(180, 34, "the list", 14, MUT, cls="fade", d=0.1),
    f'<g class="up" style="--d:.2s">{row(46, NUMS, S_RUN, h=44, fs=20)}</g>',
    txt(180, 130, "the longest run", 14, MUT, cls="fade", d=0.6),
    "\n".join(cell(64 + k * 60, 142, 52, 44, v, "hit", 22, "pop", 0.8 + 0.2 * k) for k, v in enumerate([13, 14, 15, 16])),
    txt(180, 214, "length", 14, MUT, cls="fade", d=1.7),
    f'<text class="pop code" style="--d:1.9s" x="180" y="268" text-anchor="middle" font-size="58" font-weight="600" fill="{LIME}">4</text>',
])

# ---------- The problem: runs on a number line ----------
T1 = "Find the longest stretch of neighbours."
t_line = S(T1, 2)
t13 = [Wd(T1, 4, "thirteen"), None, None, Wd(T1, 4, "sixteen")]
t13[1] = t13[0] + (t13[3] - t13[0]) / 3
t13[2] = t13[0] + 2 * (t13[3] - t13[0]) / 3
t_four = Wd(T1, 4, "four")
t345 = [Wd(T1, 5, "Three", 1), Wd(T1, 5, "four"), Wd(T1, 5, "five")]
t_nine = Wd(T1, 6, "Nine")
t_ans = Wd(T1, 7, "four")
LY = 128
pr = [f'<g class="up" style="--d:.2s">{row(26, NUMS, h=38, fs=18)}</g>',
      txt(180, 18, "the list, in any order", 13, MUT, cls="fade", d=0.3),
      f'<g class="fade" style="--d:{t_line:.2f}s">{txt(180, LY - 14, "the same numbers, on a line", 13, MUT)}</g>',
      nline(LY, t_line)]
for k, v in enumerate([13, 14, 15, 16]):
    pr.append(slot(v, LY, "hit", t13[k]))
    pr.append(cell(x0_for(N) + IDX_OF[v] * STEP, 26, CW, 38, v, "hit", 18, "fade", t13[k]))
pr.append(bracket_under(lcx(13) - 8, lcx(16) + 8, LY + 32, t_four))
pr.append(f'<text class="pop code" style="--d:{t_four:.2f}s" x="{(lcx(13) + lcx(16)) / 2:g}" y="{LY + 64}" text-anchor="middle" font-size="22" font-weight="600" fill="{LIME}">4</text>')
pr.append(bracket_under(lcx(3) - 8, lcx(5) + 8, LY + 32, t345[0], MUT, 2))
pr.append(f'<text class="pop code" style="--d:{t345[2]:.2f}s" x="{lcx(4):g}" y="{LY + 64}" text-anchor="middle" font-size="20" font-weight="600" fill="{MUT}">3</text>')
pr.append(bracket_under(lcx(9) - 8, lcx(9) + 8, LY + 32, t_nine, MUT, 2))
pr.append(f'<text class="pop code" style="--d:{t_nine:.2f}s" x="{lcx(9):g}" y="{LY + 64}" text-anchor="middle" font-size="20" font-weight="600" fill="{MUT}">1</text>')
pr.append(f'<text class="pop code" style="--d:{t_ans:.2f}s" x="180" y="270" text-anchor="middle" font-size="30" font-weight="600" fill="{LIME}">answer: 4</text>')
figs["TheProblem"] = "\n".join(pr)

# ---------- The rules ----------
T2 = "A hundred thousand numbers, in any order."
rules = [("up to 100,000 numbers", "every pair is about 5 billion pairs", S(T2, 1)),
         ("negative, up to a billion", "too wide to give each value a slot", S(T2, 2)),
         ("repeats can appear", "a repeat does not lengthen a run", S(T2, 3)),
         ("the list can be empty", "then the answer is 0", S(T2, 4)),
         ("linear time is asked", "work should grow in step with the list", S(T2, 5))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 8 + k * 56
    ru.append(f'<g class="up" style="--d:{d - 0.2:.2f}s"><rect x="8" y="{y}" width="344" height="50" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 22}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 41}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: which number is worth counting from ----------
T3 = "Which number in a run is worth counting from?"
RW, RG = 52, 10
rx0 = (360 - (4 * RW + 3 * RG)) / 2
def wrow(y, start, t, color_found, ink_state):
    """A row aligned to the 13..16 columns: start cell then the cells it counts."""
    out = []
    for v in range(start, 17):
        x = rx0 + (v - 13) * (RW + RG)
        st = "on" if v == start else ink_state
        out.append(cell(x, y, RW, 34, v, st, 18, "fade", t + 0.25 * (v - start)))
    return out
t_q3 = [S(T3, 2), S(T3, 3), S(T3, 4)]
wh = [f'<g class="up" style="--d:.2s">{"".join(cell(rx0 + k * (RW + RG), 22, RW, 40, v, "on", 20) for k, v in enumerate([13, 14, 15, 16]))}</g>',
      txt(180, 82, "count up from each, and see how far it gets", 13, MUT, cls="fade", d=t_q3[0] - 0.4)]
wh += wrow(96, 14, t_q3[0], LIME, "hit")
wh.append(txt(344, 119, "3", 20, LW, anchor="end", extra=' font-weight="600"', cls="pop", d=t_q3[0] + 0.8))
wh += wrow(138, 13, t_q3[1], LIME, "hit")
wh.append(txt(344, 161, "4", 20, LIME, anchor="end", extra=' font-weight="600"', cls="pop", d=t_q3[1] + 1.0))
wh += wrow(180, 15, t_q3[2], LIME, "off")
wh.append(txt(344, 203, "2", 20, MUT, anchor="end", extra=' font-weight="600"', cls="pop", d=t_q3[2] + 0.6))
wh += wrow(222, 16, t_q3[2] + 0.4, LIME, "off")
wh.append(txt(344, 245, "1", 20, MUT, anchor="end", extra=' font-weight="600"', cls="pop", d=t_q3[2] + 0.9))
wh.append(caption("Which one tells you it is the one?", S(T3, 5), y=282))
figs["WhichStart"] = "\n".join(wh)

# ---------- The obvious way: count up from every number ----------
T4 = "Count up from every number."
ev_n = trace_naive(NUMS)
assert [n for _, _, n in ev_n] == [2, 2, 1, 3, 3, 1, 1, 4] and sum(len(l) for _, l, _ in ev_n) == 17
t15, t14, t13s = Wd(T4, 4, "Fifteen"), Wd(T4, 5, "Fourteen"), Wd(T4, 6, "Thirteen")
tr = [t15, t15 + (t14 - t15) / 3, t15 + 2 * (t14 - t15) / 3, t14,
      t14 + (t13s - t14) / 4, t14 + 2 * (t13s - t14) / 4, t14 + 3 * (t13s - t14) / 4, t13s]
CY0, CP, CH = 36, 29, 25
CCW, CCP = 34, 38
cu = [swap_text(180, 20, ["is the next one up in the list?", "17 questions in all"], [S(T4, 2), S(T4, 7)], fs=14, code=False, fills=[LIME, LW])]
for k, (x, looks, n) in enumerate(ev_n):
    y = CY0 + k * CP
    cu.append(cell(14, y, CCW, CH, x, "on", 14, "fade", S(T4, 1) + 0.1 * k))
    for j, (v, found) in enumerate(looks):
        cu.append(cell(14 + CCP * (j + 1) + 8, y, CCW, CH, v, "hit" if found else "bad", 14, "fade", tr[k] + 0.3 * j))
    cu.append(txt(344, y + 19, f"= {n}", 16, LW if n < 4 else LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=tr[k] + 0.3 * len(looks)))
cu.append(cap_swap(["best so far: 2", "best so far: 3", "best so far: 4"], [tr[0] + 0.9, tr[3] + 1.2, tr[7] + 1.5], y=286, fills=[MUT, MUT, LIME]))
figs["CountUp"] = "\n".join(cu)

# ---------- The cost: the tail is recounted ----------
T5 = "Every number in a run recounts the rest of it."
CX0, CPX = 40, 70
cc = []
t_r = [S(T5, 2), S(T5, 3), S(T5, 4)]
for r, start in enumerate([13, 14, 15]):
    y = 18 + r * 44
    for v in range(start, 17):
        st = "on" if v == start else ("hit" if r == 0 else "bad")
        cc.append(cell(CX0 + (v - 13) * CPX, y, 62, 36, v, st, 18, "fade", t_r[r] + 0.3 * (v - start)))
cc.append(f'<g class="fade" style="--d:{S(T5, 5):.2f}s">{sq(CX0, 160, 14, 14, CORAL, rx=3)}{txt(CX0 + 22, 172, "work done again", 14, CORAL, anchor="start", extra=' font-weight="600"')}</g>')
t6 = S(T5, 6)
cc.append(f'<g class="fade" style="--d:{t6:.2f}s"><rect x="8" y="186" width="344" height="76" rx="12" fill="{P}"/>'
          f'{txt(180, 206, "each question: is 15 in the list?", 13, MUT)}</g>')
for k, v in enumerate(NUMS):
    cc.append(cell(x0_for(N, 34, 6) + k * 40, 214, 34, 30, v, "on", 14, "fade", t6 + 0.1))
cc.append(arrow_path(f"M{x0_for(N, 34, 6) - 2:g} 254 H{x0_for(N, 34, 6) + 7 * 40 + 36:g}", t6 + 0.5, LIME, 2.5))
cc.append(f'<text class="pop" style="--d:{S(T5, 7):.2f}s" x="180" y="288" text-anchor="middle" font-size="19" font-weight="600" fill="{CORAL}">one long run: n × n × n</text>')
figs["CountCost"] = "\n".join(cc)

# ---------- A better rung: sort, then walk once ----------
T6 = "Sorting puts neighbours side by side."
ev_s = trace_sorted(NUMS)
assert [r for _, r, _ in ev_s] == [1, 2, 3, 1, 1, 2, 3, 4] and [b for _, _, b in ev_s] == [1, 2, 3, 3, 3, 3, 3, 4]
SY = 74
ts = [S(T6, 3) + 0.3] + spread(S(T6, 4) + 0.2, S(T6, 7) - 0.4, 7)
sw = [txt(16, 40, "sorted", 14, MUT, anchor="start", cls="fade", d=S(T6, 1)),
      f'<g class="up" style="--d:{S(T6, 1):.2f}s">{row(SY, SORTED, h=44, fs=20)}</g>']
# cells light up as the walk reaches them; an old run dims when a new one starts
for k, v in enumerate(SORTED):
    if k in (3, 4):
        for j in range(0, k) if k == 3 else [3]:
            sw.append(cell(x0_for(N) + j * STEP, SY, CW, 44, SORTED[j], "off", 20, "fade", ts[k] - 0.1))
    sw.append(cell(x0_for(N) + k * STEP, SY, CW, 44, v, "hit", 20, "fade", ts[k]))
sw.append(walk(ptr_down(cxn(N - 1), SY - 8, "x"), [(ts[k] - 0.45, -STEP) for k in range(1, N)]))
sw.append(f'<g class="fade" style="--d:{S(T6, 3):.2f}s">{txt(100, 190, "run", 14, MUT)}{txt(260, 190, "best", 14, MUT)}</g>')
sw.append(swap_text(100, 236, [str(r) for _, r, _ in ev_s], ts, fs=44))
sw.append(swap_text(260, 236, [str(b) for _, _, b in ev_s], ts, fs=44, fills=[LW] * 7 + [LIME]))
sw.append(caption("Order puts neighbours next to each other.", S(T6, 8), y=286))
figs["SortedWalk"] = "\n".join(sw)

# ---------- The cost of sorting ----------
T7 = "Sorting is now the slowest step."
c_sort, c_walk, c_lin, c_need = S(T7, 2), S(T7, 4), S(T7, 5), S(T7, 6)
sc = [txt(180, 28, "a list of 100,000 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 62, "the sort: about n × log n steps", 13, MUT, anchor="start", cls="fade", d=c_sort),
      f'<rect class="grow" style="--d:{c_sort + 0.1:.2f}s" x="16" y="68" width="328" height="22" rx="5" fill="{CORAL}"/>',
      txt(344, 110, "about 1,700,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=S(T7, 3)),
      txt(16, 142, "the walk after it", 13, MUT, anchor="start", cls="fade", d=c_walk),
      f'<rect class="grow" style="--d:{c_walk + 0.1:.2f}s" x="16" y="148" width="19" height="22" rx="3" fill="{LIME}"/>',
      txt(44, 165, "100,000 steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_walk + 0.4),
      f'<g class="up" style="--d:{c_lin:.2f}s"><rect x="8" y="190" width="344" height="46" rx="10" fill="{P}"/>'
      f'<text x="24" y="210" font-size="13" fill="{MUT}">the problem asks for</text>'
      f'<text x="24" y="228" font-size="16" font-weight="600" fill="{LIME}">linear time: about n steps</text></g>',
      caption("Only neighbours matter, not the full order.", c_need, y=284)]
figs["SortCost"] = "\n".join(sc)

# ---------- The key idea: the front of a run ----------
T8 = "Count only from the front of a run."
KY = 84
t1, t2, t3, t4, t5 = (S(T8, k) for k in range(1, 6))
ki = [f'<g class="fade" style="--d:{t1:.2f}s">{txt(180, 40, "every number, in a hash set", 14, LIME, extra=' font-weight="600"')}</g>'.replace(f"{t1:.2f}s", f"{t2:.2f}s"),
      nline(KY, 0.2)]
miss = [2, 8, 12]
ft = spread(t1 + 0.3, E(T8, 1) - 0.3, 3)
for m, f, t in zip(miss, FRONTS, ft):
    ki.append(f'<rect class="fade" style="--d:{t:.2f}s" x="{lx(m) - 1:g}" y="{KY - 1}" width="{LWID + 2}" height="{28}" rx="6" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
    ki.append(tri_down(lcx(f), KY - 4, t + 0.3))
    ki.append(f'<text class="fade" style="--d:{t + 0.3:.2f}s" x="{lcx(f):g}" y="{KY - 20}" text-anchor="middle" font-size="12" font-weight="600" fill="{LIME}">front</text>')
for f, t in zip(FRONTS, ft):
    ki.append(slot(f, KY, "hit", t + 0.3))
others = [v for v in NUMS if v not in FRONTS]
for v in others:
    ki.append(slot(v, KY, "off", t3 + 0.1))
ki.append(arrow_path(f"M{lcx(13) - 8:g} {KY + 38} H{lcx(16) + 8:g}", t4 + 0.2, LIME, 3))
ki.append(arrow_path(f"M{lcx(3) - 8:g} {KY + 38} H{lcx(5) + 8:g}", t4 + 0.5, LIME, 3))
ki.append(f'<rect x="20" y="154" width="320" height="44" rx="10" fill="{P}"/>')
ki.append(swap_text(180, 182, ["is 12 in the set? No. 13 is a front.", "any number is found in constant time", "is 13 in the set? Yes. Skip 14.", "from 13, count 14, 15, 16: a run of 4"],
                    [t1 + 0.3, t2 + 0.2, t3 + 0.2, t4 + 0.2], fs=15, fills=[LIME, LW, MUT, LIME], code=False))
ki.append(caption("Each run is counted once, from its front.", t5, y=262))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: one front per run ----------
T9 = "Every run has exactly one front."
WY2 = 46
u1, u2, u3, u4, u5 = (S(T9, k) for k in range(1, 6))
wi = [nline(WY2, 0.2)]
for f in FRONTS:
    wi.append(slot(f, WY2, "hit", u2 + 0.25 * FRONTS.index(f)))
    wi.append(tri_down(lcx(f), WY2 - 4, u2 + 0.25 * FRONTS.index(f)))
    wi.append(f'<text class="fade" style="--d:{u2 + 0.25 * FRONTS.index(f):.2f}s" x="{lcx(f):g}" y="{WY2 - 20}" text-anchor="middle" font-size="12" font-weight="600" fill="{LIME}">front</text>')
for v in NUMS:
    if v not in FRONTS:
        wi.append(slot(v, WY2, "off", u3 + 0.1))
for (a, b), t in zip(RUNS, [u1 + 0.4, u1 + 1.0, u1 + 1.6]):
    wi.append(bracket_under(lcx(a) - 8, lcx(b) + 8, WY2 + 32, u4 + 0.2 * RUNS.index((a, b)), LIME if b - a == 3 else MUT))
for (a, b), t in zip(RUNS, [3, 1, 4]):
    wi.append(f'<text class="pop code" style="--d:{u4 + 0.2 * RUNS.index((a, b)) + 0.3:.2f}s" x="{(lcx(a) + lcx(b)) / 2:g}" y="{WY2 + 74}" text-anchor="middle" font-size="22" font-weight="600" fill="{LIME if t == 4 else LW}">{t}</text>')
wi.append(f'<g class="up" style="--d:{u5:.2f}s"><rect x="40" y="150" width="280" height="86" rx="12" fill="{P}"/>'
          f'<text x="180" y="196" text-anchor="middle" class="code" font-size="30" font-weight="600" fill="{LIME}">3 + 1 + 4 = 8</text>'
          f'<text x="180" y="222" text-anchor="middle" font-size="14" fill="{MUT}">8 numbers in the set, each counted once</text></g>')
wi.append(caption("One front per run, so no recounting.", E(T9, 5) + 0.3, y=272))
figs["WhyItWorks"] = "\n".join(wi)

# ---------- The walk, part one: find the fronts ----------
T10 = "Go through the list and find the fronts."
ev_f = trace_set(NUMS)
assert [e[1] for e in ev_f] == [False, False, True, False, True, False, False, True]
tf = [Wd(T10, 2, "Fifteen"), Wd(T10, 3, "Four"), Wd(T10, 4, "Nine"), Wd(T10, 5, "Fourteen"),
      Wd(T10, 6, "Three"), Wd(T10, 7, "Sixteen"), Wd(T10, 7, "five"), Wd(T10, 8, "Thirteen")]
FY = 56
wf = [f'<g class="up" style="--d:.2s">{row(FY, NUMS, h=44, fs=20)}</g>']
for k, (x, front, chain, best) in enumerate(ev_f):
    wf.append(cell(x0_for(N) + k * STEP, FY, CW, 44, x, "hit" if front else "off", 20, "fade", tf[k] + 0.5))
wf.append(walk(ptr_down(cxn(N - 1), FY - 8, "x"), [(tf[k] - 0.3, -STEP) for k in range(1, N)]))
wf.append(f'<rect x="12" y="124" width="336" height="44" rx="10" fill="{P}"/>')
vals = ["the set holds all eight numbers"]
fills = [MUT]
times_f = [S(T10, 1)]
for k, (x, front, chain, best) in enumerate(ev_f):
    vals.append(f"{x}: is {x - 1} in the set? " + ("No. A front." if front else "Yes, skip."))
    fills.append(LIME if front else MUT)
    times_f.append(tf[k] + 0.1)
wf.append(swap_text(180, 152, vals, times_f, fs=15, fills=fills, code=False))
wf.append(txt(180, 204, "fronts found", 13, MUT, cls="fade", d=tf[2]))
fx0 = (360 - (3 * 56 + 2 * 12)) / 2
for j, k in enumerate([2, 4, 7]):
    wf.append(cell(fx0 + j * 68, 214, 56, 40, ev_f[k][0], "hit", 20, "pop", tf[k] + 0.6))
figs["WalkFronts"] = "\n".join(wf)

# ---------- The walk, part two: count from the fronts ----------
T11 = "Count up from the fronts only."
chains = [(9, [10], 1), (3, [4, 5, 6], 3), (13, [14, 15, 16, 17], 4)]
assert [c for _, _, c in chains] == [len(e[2]) for e in ev_f if e[1]]
tc = [Wd(T11, 2, "Nine"), Wd(T11, 3, "Three"), Wd(T11, 4, "Thirteen")]
t_run = [Wd(T11, 2, "run"), Wd(T11, 3, "run"), Wd(T11, 4, "run")]
wc = [txt(180, 28, "the three fronts", 14, MUT, cls="fade", d=S(T11, 1))]
for r, (f, rest, n) in enumerate(chains):
    y = 46 + r * 56
    wc.append(cell(16, y, 46, 38, f, "hit", 18, "pop", S(T11, 1) + 0.2 * r))
    for j, v in enumerate(rest):
        last = j == len(rest) - 1
        base = tc[r] + 0.55 * j
        if r == 2:
            base = [Wd(T11, 4, "fourteen"), Wd(T11, 4, "fifteen"), Wd(T11, 4, "sixteen"), t_run[2] - 0.5][j]
        elif r == 1:
            base = [Wd(T11, 3, "four"), Wd(T11, 3, "five"), t_run[1] - 0.5][j]
        else:
            base = Wd(T11, 2, "ten")
        wc.append(cell(70 + 50 * j, y, 44, 38, v, "bad" if last else "on", 18, "fade", base))
    wc.append(txt(344, y + 27, f"run {n}", 20, LIME if n == 4 else LW, anchor="end", extra=' font-weight="600"', cls="fade", d=t_run[r] + 0.2))
wc.append(ring_row(16, 46 + 2 * 56, 328, 38, Wd(T11, 5, "best"), LIME))
wc.append(txt(344, 46 + 2 * 56 - 8, "best", 13, LIME, anchor="end", cls="fade", d=Wd(T11, 5, "best")))
wc.append(caption("1 + 3 + 4 = 8: every number counted once.", S(T11, 6), y=276))
figs["WalkCount"] = "\n".join(wc)

# ---------- The code ----------
CODE = [
    (0, [("def ", K), ("longest_consecutive(nums):", W)]),
    (1, [("seen = set(nums)", W)]),
    (1, [("best = 0", W)]),
    (1, [("for ", K), ("x ", W), ("in ", K), ("seen:", W)]),
    (2, [("if ", K), ("x - 1 ", W), ("not in ", K), ("seen:", W)]),
    (3, [("end = x + 1", LIME)]),
    (3, [("while ", K), ("end ", W), ("in ", K), ("seen:", W)]),
    (4, [("end += 1", LIME)]),
    (3, [("best = max(best, end - x)", LIME)]),
    (1, [("return ", K), ("best", W)]),
]
code_lines = ["    " * ind + "".join(t for t, _ in parts) for ind, parts in CODE]
src_lines = inspect.getsource(solution.longest_consecutive).rstrip("\n").split("\n")
assert code_lines == src_lines, (code_lines, src_lines)
T12 = "A set, a loop, a count."
cues = [((1, 2), S(T12, 1)), ((3, 4), S(T12, 2)), ((5, 5), S(T12, 3)), ((6, 7), S(T12, 4)), ((8, 9), S(T12, 5))]
Y0, LH = 10, 25
bars = []
for k, ((a, b), t) in enumerate(cues):
    y = Y0 + 44 + a * LH - 18
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(b - a + 1) * LH - 3}" rx="5" fill="{MID}" opacity=".9"/>'
    if k < len(cues) - 1:
        rect = f'<g class="out" style="--d:{cues[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = code_window(CODE, y0=Y0, lh=LH, fs=14, h=len(CODE) * LH + 40, under=bars)

# ---------- The cost, old against new ----------
T13 = "One pass, at most four times n."
cs = [txt(180, 24, "a list of 100,000 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 52, "count from every number", 13, MUT, anchor="start", cls="fade", d=0.3),
      f'<rect class="grow" style="--d:.4s" x="16" y="58" width="328" height="18" rx="4" fill="{CORAL}"/>',
      f'<path class="fade" style="--d:1.2s" d="M290 54 l8 12 l-8 12 l-8 12" fill="none" stroke="{G}" stroke-width="5"/>',
      txt(344, 94, "off the chart: about a quadrillion", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.0),
      txt(16, 124, "sort, then walk", 13, MUT, anchor="start", cls="fade", d=S(T13, 1)),
      f'<rect class="grow" style="--d:{S(T13, 1) + 0.1:.2f}s" x="16" y="130" width="328" height="18" rx="4" fill="{MUT}"/>',
      txt(344, 166, "about 1,700,000", 14, MUT, anchor="end", extra=' font-weight="600"', cls="fade", d=S(T13, 1) + 0.5),
      txt(16, 196, "a set, count from fronts", 13, MUT, anchor="start", cls="fade", d=S(T13, 3)),
      f'<rect class="grow" style="--d:{S(T13, 3) + 0.1:.2f}s" x="16" y="202" width="77" height="18" rx="4" fill="{LIME}"/>',
      txt(102, 217, "at most 400,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=S(T13, 4)),
      f'<g class="up" style="--d:{S(T13, 5):.2f}s"><rect x="8" y="232" width="344" height="30" rx="9" fill="{P}"/>'
      f'<text x="20" y="252" font-size="14" fill="{LW}">extra memory: <tspan font-weight="600" fill="{CORAL}">a set, up to 100,000 numbers</tspan></text></g>',
      caption("Bars drawn to scale, except the first.", E(T13, 5) + 0.2, y=286, color=MUT)]
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: a repeat is not a longer run ----------
T14 = "A repeat is not a longer run."
RV = [2, 3, 3, 4]
RWD, RGP = 56, 10
rrx = (360 - (4 * RWD + 3 * RGP)) / 2
assert solution.longest_sorted_bug(RV) == 2 and solution.longest_consecutive(RV) == 3 and solution.longest_sorted(RV) == 3
v1, v2, v3, v4, v5 = (S(T14, k) for k in range(1, 6))
rp = [f'<g class="up" style="--d:.2s">{"".join(cell(rrx + k * (RWD + RGP), 22, RWD, 38, v, "on", 20) for k, v in enumerate(RV))}</g>',
      txt(180, 16, "sorted", 12, MUT, cls="fade", d=0.3)]
# the repeat is highlighted when named
rp.append(ring_row(rrx + 2 * (RWD + RGP), 22, RWD, 38, v1 + 0.4, MUT))
# the bug panel
tb = spread(v2 + 1.0, E(T14, 2) - 1.2, 4)
rp.append(f'<g class="fade" style="--d:{v2:.2f}s"><rect x="8" y="76" width="344" height="82" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
          f'{txt(20, 96, "a repeat treated as a gap", 13, CORAL, anchor="start", extra=' font-weight="600"')}</g>')
for k, r in enumerate([1, 2, 1, 2]):
    rp.append(cell(rrx + k * (RWD + RGP), 108, RWD, 38, r, "bad", 20, "fade", tb[k]))
rp.append(f'<text class="pop" style="--d:{tb[3] + 0.4:.2f}s" x="342" y="96" text-anchor="end" font-size="14" font-weight="600" fill="{CORAL}">reports 2 ✗</text>')
# the right panel
tg = spread(v3 + 0.2, E(T14, 3) + 0.6, 4)
rp.append(f'<g class="fade" style="--d:{v3:.2f}s"><rect x="8" y="168" width="344" height="82" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          f'{txt(20, 188, "skip the repeat", 13, LIME, anchor="start", extra=' font-weight="600"')}</g>')
for k, (r, st) in enumerate([(1, "hit"), (2, "hit"), ("skip", "off"), (3, "hit")]):
    rp.append(cell(rrx + k * (RWD + RGP), 200, RWD, 38, r, st, 20 if r != "skip" else 15, "fade", tg[k]))
rp.append(f'<text class="pop" style="--d:{tg[3] + 0.4:.2f}s" x="342" y="188" text-anchor="end" font-size="14" font-weight="600" fill="{LIME}">reports 3 ✓</text>')
rp.append(cap_swap(["A set drops repeats for you.", "Loop over the set, not the list."], [v4, v5], y=278, fills=[LIME, LIME]))
figs["Repeats"] = "\n".join(rp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
