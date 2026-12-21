"""Generate the lc-top-k-frequent-elements short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-top-k-frequent-elements/figures.py src/components/shorts/figures/lc-top-k-frequent-elements
Walk timings come from the narration's word timings (public/shorts/lc-top-k-frequent-elements/audio/manifest.json).
The walks are drawn from the tested trace functions in solution.py, and the code cards are checked against it.
"""
import inspect, json, os, re, sys, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import trace_count, trace_sort, trace_heap, trace_buckets  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

NUMS, KK = [6, 1, 6, 9, 4, 6, 4, 4, 2, 4], 2
N = len(NUMS)
CNT = {6: 3, 1: 1, 9: 1, 4: 4, 2: 1}
FIRST = [6, 1, 9, 4, 2]                  # first-seen order
RANKED = [4, 6, 1, 9, 2]                 # sorted by total, biggest first
ANS = [4, 6]

# ---------- narration timings, found by phrase (so a wording tweak cannot shift the sync) ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-top-k-frequent-elements", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []
_fallback = [0.0]


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def _card(title):
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) == len(c["words"]):
                return c, [norm(t) for t in toks]
    if MAN:
        print("WARN: no card starting", repr(title), file=sys.stderr)
    return None, None


def _find(title, phrase, n):
    c, toks = _card(title)
    if c:
        ph = [norm(w) for w in phrase.split()]
        hits = [i for i in range(len(toks)) if toks[i:i + len(ph)] == ph]
        if len(hits) > n:
            return c, hits[n], len(ph)
        print("WARN: phrase", repr(phrase), "not found in", repr(title), file=sys.stderr)
    return None, None, None


def T(title, phrase, n=0):
    """Start time of the n-th occurrence of phrase in the card that starts with title."""
    c, i, _ = _find(title, phrase, n)
    if c:
        return c["words"][i][0]
    _fallback[0] += 0.9
    return 1.5 + _fallback[0] % 30


def TE(title, phrase, n=0):
    """End time of that phrase."""
    c, i, L = _find(title, phrase, n)
    if c:
        return c["words"][i + L - 1][1]
    _fallback[0] += 0.9
    return 2.5 + _fallback[0] % 30


def TCARD(title):
    """End time of the whole card's text."""
    c, _ = _card(title)
    return c["words"][-1][1] if c else 25.0


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None, code=True):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    c = ' class="code"' if code else ""
    mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle"{c} '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>{mark}</g>'


CW, GAP = 30, 4
STEP = CW + GAP


def x0_for(n, w=CW, gap=GAP):
    return (360 - (n * w + (n - 1) * gap)) / 2


def cxn(i, n=N, w=CW, gap=GAP):
    return x0_for(n, w, gap) + i * (w + gap) + w / 2


def row(y, vals, states=None, w=CW, gap=GAP, h=34, fs=17):
    states = states or ["on"] * len(vals)
    x0 = x0_for(len(vals), w, gap)
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def g(cls, d, inner):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def out_at(t, inner):
    return f'<g class="out" style="--d:{t:.2f}s">{inner}</g>'


KW = {"def", "if", "elif", "else", "for", "in", "return", "while", "import", "not", "and", "or"}


def code_parts(src):
    ind = (len(src) - len(src.lstrip(" "))) // 4
    parts = []
    for tok in re.findall(r"[A-Za-z_]+|[^A-Za-z_]+", src.strip()):
        col = LIME if tok in KW else LW
        if parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return ind, parts


def code_window(lines, y0=10, h=None, fs=14, lh=24, d0=0.2, under=()):
    h = h or (len(lines) * lh + 34)
    o = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
         f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    o += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        o.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(o)


def walk(inner, hops):
    o = inner
    for d, dx in hops[::-1]:
        o = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{o}</g>'
    return o


def swap_text(x, y, values, times, fs=15, fill=LW, fills=None, code=False, anchor="middle"):
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else fill
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def ptr_down(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 -12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y - 18}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def ptr_end(x, y, label, color=LIME):
    """A pointer whose label ends at its right edge, so it stays inside the canvas at the last box."""
    return (f'<path d="M{x:g} {y} l-8 -12 h16 z" fill="{color}"/>'
            f'<text x="{x - 2:g}" y="{y - 18}" text-anchor="end" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def arrow_path(d_attr, t, color=LIME, w=3):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d_attr}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def spread(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)] if n > 1 else [a]


def squares(x, y, n, t0, step=0.12, size=14, gap=3, color=LIME):
    return "\n".join(f'<rect class="pop" style="--d:{t0 + j * step:.2f}s" x="{x + j * (size + gap):g}" y="{y}" width="{size}" height="{size}" rx="3" fill="{color}"/>'
                     for j in range(n))


def pill(x, y, w, h, value, total, state="panel", fs=15, cls="", d=None):
    return cell(x, y, w, h, f"{value} ×{total}", state, fs, cls, d)


figs = {}
assert trace_sort(NUMS, KK)[2] == [(4, 4), (6, 3)]
assert FIRST == [x for x, _ in trace_sort(NUMS, KK)[0]] and RANKED == [x for x, _ in trace_sort(NUMS, KK)[1]]
assert solution.top_k_sort(NUMS, KK) == solution.top_k_heap(NUMS, KK)[::-1] or set(solution.top_k_heap(NUMS, KK)) == set(ANS)
S_ANS = ["off" if v not in ANS else "hit" for v in NUMS]

# ============ 1. Cover ============
figs["Cover"] = "\n".join([
    txt(180, 34, "k = 2", 18, LIME, extra=' font-weight="600"', cls="fade", d=0.1),
    f'<g class="up" style="--d:.2s">{row(48, NUMS, S_ANS)}</g>',
    txt(180, 118, "4 appears 4 times", 16, LIME, extra=' font-weight="600"', cls="fade", d=0.9),
    txt(180, 142, "6 appears 3 times", 16, LIME, extra=' font-weight="600"', cls="fade", d=1.2),
    txt(180, 166, "the others appear once", 14, MUT, cls="fade", d=1.5),
    txt(180, 206, "the 2 most frequent values", 13, MUT, cls="fade", d=1.8),
    f'<text class="pop code" style="--d:2.1s" x="180" y="250" text-anchor="middle" font-size="36" font-weight="600" fill="{LIME}">[4, 6]</text>',
])

# ============ 2. The problem ============
T1 = "Find the values that appear most often."
t_four, t_six, t_rest = T(T1, "Four appears"), T(T1, "Six appears"), T(T1, "Each of the other")
t_two, t_ord = T(T1, "So the two"), T(T1, "The order")
RY, RH0 = 98, 30
tally_order = [4, 6, 1, 9, 2]
pr = [f'<g class="up" style="--d:.2s">{row(40, NUMS)}</g>', txt(180, 28, "ten numbers", 13, MUT, cls="fade", d=0.3)]
for v, t in ((4, t_four), (6, t_six)):
    for i, x in enumerate(NUMS):
        if x == v:
            pr.append(cell(x0_for(N) + i * STEP, 40, CW, 34, v, "hit", 17, "fade", t))
t_row = {4: t_four, 6: t_six, 1: t_rest, 9: t_rest + 0.6, 2: t_rest + 1.2}
for r, v in enumerate(tally_order):
    y = RY + r * RH0
    t = t_row[v]
    pr.append(f'<g class="fade" style="--d:{t:.2f}s">{cell(20, y, 30, 24, v, "hit" if v in ANS else "on", 16)}'
              f'{txt(344, y + 18, "×" + str(CNT[v]), 15, LIME if v in ANS else MUT, anchor="end", extra=' font-weight="600"')}</g>')
    pr.append(squares(64, y + 5, CNT[v], t + 0.2, 0.18, 14, 4, LIME if v in ANS else MUT))
pr.append(f'<rect class="fade" style="--d:{t_two:.2f}s" x="10" y="{RY - 5}" width="340" height="{2 * RH0 - 2}" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
pr.append(f'<text class="pop code" style="--d:{t_two + 0.4:.2f}s" x="180" y="276" text-anchor="middle" font-size="26" font-weight="600" fill="{LIME}">[4, 6]</text>')
pr.append(txt(300, 274, "any order", 13, MUT, cls="fade", d=t_ord))
figs["TheProblem"] = "\n".join(pr)
# the "ten numbers" label gives way when the first value lights up
figs["TheProblem"] = figs["TheProblem"].replace(
    txt(180, 28, "ten numbers", 13, MUT, cls="fade", d=0.3), out_at(t_four - 0.05, txt(180, 28, "ten numbers", 13, MUT, cls="fade", d=0.3)))

# ============ 3. The rules ============
T2 = "Many numbers, few different ones."
rules = [("up to 100,000 numbers", "the list can be long", T(T2, "The list holds")),
         ("values from −10,000 to 10,000", "at most 20,001 different values", T(T2, "Each lies")),
         ("rescan the list for each value", "20,001 × 100,000 ≈ 2 billion steps", T(T2, "Rescanning the list")),
         ("the answer is unique, any order", "no tie at the cut-off", T(T2, "The answer is unique"))]
ru = []
for k_, (a, b, d) in enumerate(rules):
    y = 8 + k_ * 64
    ru.append(f'<g class="up" style="--d:{d - 0.2:.2f}s"><rect x="8" y="{y}" width="344" height="56" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 24}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 45}" font-size="14" fill="{CORAL if k_ == 2 else LIME}">→ {esc(b)}</text></g>')
ru.append(caption("k is never more than the number of different values.", T(T2, "And k never"), y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ============ 4. Think first: a notepad ============
T3 = "First, how often does each value appear?"
t_walk, t_pad, t_mark, t_end = T(T3, "Imagine walking"), T(T3, "with a notepad"), T(T3, "you add one mark"), T(T3, "At the end")
t_total = T(T3, "every total")
npd = [f'<g class="up" style="--d:.2s">{row(24, NUMS)}</g>',
       f'<g class="fade" style="--d:{t_pad:.2f}s"><rect x="40" y="86" width="280" height="186" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
       f'<text x="56" y="110" font-size="13" font-weight="600" fill="{MUT}">notepad: a row for each value</text></g>']
for r, v in enumerate(FIRST):
    y = 122 + r * 29
    npd.append(f'<g class="fade" style="--d:{t_pad + 0.2 + 0.12 * r:.2f}s">{cell(60, y, 32, 24, v, "on", 16)}'
               f'<rect x="108" y="{y}" width="120" height="24" rx="6" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/></g>')
    # a few marks, as a demonstration, then the final total
    npd.append(squares(114, y + 5, CNT[v], t_mark + 0.25 * r, 0.1, 14, 4, MUT))
    npd.append(cell(252, y, 48, 24, "= " + str(CNT[v]), "hit" if v in ANS else "panel", 15, "pop", t_end + 0.2 * r))
figs["Notepad"] = "\n".join(npd)

# ============ 5. Think first: how big can a total be ============
T4 = "How big can one total be?"
t_ten, t_whole, t_eleven, t_sofar, t_ours = (T(T4, "A value that fills"), T(T4, "A value that fills"), T(T4, "No value can"),
                                              T(T4, "So every total"), T(T4, "Ours are"))
RUL = 120
bt = [f'<g class="up" style="--d:.2s">{row(20, NUMS, h=28, fs=15)}</g>', txt(180, 66, "ten numbers", 13, MUT, cls="fade", d=0.3)]
for i in range(N):
    bt.append(cell(x0_for(N) + i * STEP, 20, CW, 28, 7, "hit", 15, "fade", t_whole + 0.04 * i))
bt.append(out_at(t_whole - 0.05, txt(180, 66, "ten numbers", 13, MUT, cls="fade", d=0.3)) if False else "")
bt.append(txt(180, 90, "one value fills the list: a total of 10", 14, LIME, cls="fade", d=t_whole + 0.4, extra=' font-weight="600"'))
for i in range(N):
    bt.append(cell(x0_for(N) + i * STEP, RUL, CW, 34, i + 1, "on", 16, "fade", t_sofar + 0.05 * i))
bt.append(txt(180, RUL - 10, "every possible total", 13, MUT, cls="fade", d=t_sofar))
bt.append(f'<g class="pop" style="--d:{t_eleven:.2f}s">{cell(cxn(9) - 24, 176, 48, 32, "11", "bad", 17)}'
          f'{txt(cxn(9) - 52, 198, "never", 14, CORAL, extra=' font-weight="600"')}</g>')
bt.append(arrow_path(f"M{cxn(9):g} 170 V158", t_eleven + 0.3, CORAL, 2.5))
for v, t in ((4, t_ours), (3, t_ours + 0.6), (1, t_ours + 1.2)):
    bt.append(f'<g class="pop" style="--d:{t:.2f}s"><circle cx="{cxn(v - 1):g}" cy="{RUL + 52}" r="9" fill="{LIME}"/></g>')
bt.append(txt(180, 252, "our totals: 4, 3, 1, 1, 1", 15, LIME, cls="fade", d=t_ours, extra=' font-weight="600"'))
figs["BiggestTotal"] = "\n".join(bt)

# ============ 6. The obvious way: write down a total for each value ============
T5 = "Write down a total for each value."
evs = trace_count(NUMS)
assert len(evs) == 10
t_i = [T(T5, "Six is new"), T(T5, "One is new"), T(T5, "The next six"), T(T5, "Nine and four"),
       T(T5, "four are new") , 0, 0, 0, 0, 0]
rest = spread(T(T5, "Keep going") + 0.2, TE(T5, "appears once") - 0.4, 5)
t_i[5:] = rest
t_final = TE(T5, "appears once") - 0.1
WY = 44
cw_ = [f'<g class="up" style="--d:.2s">{row(WY, NUMS)}</g>']
for k_ in range(N):
    ring = (f'<rect class="fade" style="--d:{t_i[k_] - 0.1:.2f}s" x="{x0_for(N) + k_ * STEP - 3:g}" y="{WY - 3}" width="{CW + 6}" height="{40}" rx="8" '
            f'fill="none" stroke="{LIME}" stroke-width="3"/>')
    if k_ < N - 1:
        ring = out_at(t_i[k_ + 1] - 0.12, ring)
    cw_.append(ring)
cw_.append(walk(ptr_down(cxn(9), WY - 6, "here"), [(t_i[k_] - 0.45, -STEP) for k_ in range(1, N)]))
cw_.append(f'<rect x="8" y="104" width="344" height="170" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
cw_.append(txt(20, 124, "value", 13, MUT, anchor="start"))
cw_.append(txt(70, 124, "one mark for each time it appears", 13, MUT, anchor="start"))
row_of = {v: r for r, v in enumerate(FIRST)}
seen_t = {}
for k_, (i, x, c, _m) in enumerate(evs):
    if x not in seen_t:
        seen_t[x] = t_i[k_]
        y = 134 + row_of[x] * 28
        cw_.append(cell(20, y, 32, 24, x, "on", 16, "fade", t_i[k_] + 0.1))
    y = 134 + row_of[x] * 28
    cw_.append(f'<rect class="pop" style="--d:{t_i[k_] + 0.2:.2f}s" x="{70 + (c - 1) * 21}" y="{y + 5}" width="16" height="16" rx="3" fill="{LIME}"/>')
for v in FIRST:
    y = 134 + row_of[v] * 28
    cw_.append(txt(338, y + 18, "= " + str(CNT[v]), 15, LIME if v in ANS else MUT, anchor="end", extra=' font-weight="600"', cls="fade", d=t_final))
figs["CountWalk"] = "\n".join(cw_)

# ============ 7. The obvious way: sort by total ============
T6 = "Sort the values by total, and take the first k."
first_seen, ranked, top = trace_sort(NUMS, KK)
t_rank, t_data, t_front, t_answer = T(T6, "Now rank"), T(T6, "Four has four"), T(T6, "The first two"), T(T6, "That is the answer")
RH, SY0 = 32, 70
sw = [txt(20, 54, "value", 13, MUT, anchor="start", cls="fade", d=0.2), txt(338, 54, "total", 13, MUT, anchor="end", cls="fade", d=0.2)]
idx_first = {v: i for i, (v, _) in enumerate(first_seen)}
idx_rank = {v: i for i, (v, _) in enumerate(ranked)}
for v, c in ranked:
    y = SY0 + idx_rank[v] * RH
    inner = (f'{cell(20, y, 34, 26, v, "hit" if v in ANS else "on", 17)}{squares(68, y + 6, c, 0, 0.0, 14, 4, LIME if v in ANS else MUT).replace("class=\"pop\" style=\"--d:0.00s\"", "")}'
             f'{txt(338, y + 20, str(c), 17, LIME if v in ANS else MUT, anchor="end", extra=' font-weight="600"')}')
    dy = (idx_first[v] - idx_rank[v]) * RH
    sw.append(f'<g class="fade" style="--d:.3s"><g class="move" style="--d:{t_rank + 0.3:.2f}s;--dx:0px;--dy:{dy}px">{inner}</g></g>')
sw.append(f'<rect class="fade" style="--d:{t_front:.2f}s" x="10" y="{SY0 - 5}" width="340" height="{2 * RH - 2}" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
sw.append(txt(180, 252, "the first k = 2", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_front + 0.2))
sw.append(f'<text class="pop code" style="--d:{t_answer:.2f}s" x="180" y="282" text-anchor="middle" font-size="26" font-weight="600" fill="{LIME}">[4, 6]</text>')
figs["SortWalk"] = "\n".join(sw)

# ============ 8. Cost of sorting ============
T7 = "Sorting ranks all of them, even the losers."
t_all, t_need, t_mlog, t_better = T(T7, "The sort puts"), T(T7, "We only needed"), T(T7, "Sorting many"), T(T7, "The statement asks")
sc = []
for v, c in ranked:
    r = idx_rank[v]
    y = 14 + r * 36
    win = v in ANS
    sc.append(f'<g class="fade" style="--d:{t_all + 0.15 * r:.2f}s">{cell(60, y, 34, 28, v, "hit" if win else "on", 17)}'
              f'{txt(32, y + 20, str(r + 1), 15, MUT)}{squares(108, y + 7, c, 0, 0, 14, 4, LIME if win else MUT).replace("class=\"pop\" style=\"--d:0.00s\"", "")}</g>')
    if not win:
        sc.append(f'<text class="pop" style="--d:{t_all + 1.0 + 0.2 * r:.2f}s" x="330" y="{y + 21}" text-anchor="middle" font-size="20" font-weight="600" fill="{CORAL}">✗</text>')
sc.append(txt(180, 8 + 5 * 36 + 16, "ordered for nothing", 13, CORAL, cls="fade", d=t_all + 1.6))
sc.append(f'<rect class="fade" style="--d:{t_need:.2f}s" x="10" y="9" width="340" height="70" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
sc.append(g("up", t_mlog, f'<rect x="8" y="216" width="344" height="46" rx="10" fill="{P}"/>'
            f'<text x="180" y="236" text-anchor="middle" font-size="15" font-weight="600" fill="{LW}">sorting many values: up to n log n</text>'
            f'<text x="180" y="254" text-anchor="middle" font-size="13" fill="{MUT}">if all n values differ</text>'))
sc.append(caption("The statement wants better than n log n.", t_better, y=284, color=CORAL))
figs["SortCost"] = "\n".join(sc)

# ============ 9. The key idea: keep only the best k ============
T8 = "Keep only the best k, not everything."
t_whole, t_keep, t_pat, t_heap, t_beat = (T(T8, "We never needed"), T(T8, "Keep only k"), T(T8, "This is the top"),
                                           T(T8, "A min heap"), T(T8, "A new value only"))
kk = [f'<g class="fade" style="--d:{t_whole:.2f}s"><rect x="14" y="12" width="332" height="40" rx="10" fill="{P}"/>'
      f'<text x="180" y="38" text-anchor="middle" font-size="15" fill="{MUT}">the whole ranking: more than we need</text></g>',
      f'<g class="fade" style="--d:{t_keep:.2f}s"><rect x="30" y="76" width="200" height="104" rx="14" fill="{P}" stroke="{LIME}" stroke-width="2.5"/>'
      f'<text x="130" y="98" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">keepers, k = 2</text></g>',
      cell(46, 112, 76, 48, "×3", "on", 20, "pop", t_keep + 0.3), cell(138, 112, 76, 48, "×1", "on", 20, "pop", t_keep + 0.5),
      f'<g class="fade" style="--d:{t_heap:.2f}s"><path d="M176 172 l-8 10 h16 z" fill="{LIME}"/>'
      f'<text x="176" y="198" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">weakest keeper on top</text></g>',
      f'<g class="fade" style="--d:{t_beat:.2f}s">{cell(268, 112, 70, 48, "×4", "hit", 20)}</g>',
      arrow_path("M266 136 H224", t_beat + 0.2, LIME, 3),
      txt(303, 100, "new value", 13, LIME, cls="fade", d=t_beat),
      txt(303, 178, "must beat it", 13, LIME, cls="fade", d=t_beat + 0.3),
      f'<g class="up" style="--d:{t_pat:.2f}s"><rect x="14" y="214" width="332" height="52" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
      f'<text x="180" y="236" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">Coding Patterns, Part 14</text>'
      f'<text x="180" y="256" text-anchor="middle" font-size="14" fill="{LIME}">Top K Elements</text></g>']
figs["KeepK"] = "\n".join(kk)

# ============ 10. The heap walk ============
T9 = "Five values fight for two places."
hev = trace_heap(NUMS, KK)
assert [e[2] for e in hev] == ["push", "push", "skip", "replace", "skip"]
ht = [T(T9, "Six has three"), T(T9, "one has one"), T(T9, "Nine has one"), T(T9, "Four has four"), T(T9, "Two has one")]
t_weak1, t_pushed, t_weak2, t_end9 = T(T9, "The weakest keeper"), T(T9, "pushed out"), T(T9, "Now the weakest"), T(T9, "Four and six are left")
PW, PX = 62, lambda i: 12 + i * 68
hw = []
for i, v in enumerate(FIRST):
    hw.append(pill(PX(i), 14, PW, 32, v, CNT[v], "on", 16, "up", 0.2))
    act = hev[i][2]
    col = LIME if act != "skip" else CORAL
    ring = (f'<rect class="fade" style="--d:{ht[i] - 0.1:.2f}s" x="{PX(i) - 3}" y="11" width="{PW + 6}" height="38" rx="9" fill="none" stroke="{col}" stroke-width="3"/>')
    if i < 4:
        ring = out_at(ht[i + 1] - 0.12, ring)
    hw.append(ring)
hw.append(f'<rect x="8" y="64" width="344" height="116" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
hw.append(txt(20, 84, "keepers, k = 2", 13, MUT, anchor="start"))
SLOT = [(24, 92), (196, 92)]
for sx, sy in SLOT:
    hw.append(f'<rect x="{sx}" y="{sy}" width="140" height="52" rx="10" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
chip = lambda s, v, t, state="hit": cell(SLOT[s][0] + 4, SLOT[s][1] + 4, 132, 44, f"{v} ×{CNT[v]}", state, 22, "pop", t)
hw.append(chip(0, 6, ht[0]))
hw.append(out_at(t_pushed - 0.1, chip(1, 1, ht[1], "on")))
hw.append(chip(1, 4, t_pushed + 0.15))
hw.append(f'<text class="pop" style="--d:{ht[3] + 0.0:.2f}s" x="{SLOT[1][0] + 70}" y="{SLOT[1][1] + 38}" text-anchor="middle" font-size="26" font-weight="600" fill="{CORAL}" opacity="0">✗</text>' if False else "")
tagB = f'<path d="M{SLOT[1][0] + 70} 156 l-8 10 h16 z" fill="{LIME}"/><text x="{SLOT[1][0] + 70}" y="174" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">weakest</text>'
tagA = f'<path d="M{SLOT[0][0] + 70} 156 l-8 10 h16 z" fill="{LIME}"/><text x="{SLOT[0][0] + 70}" y="174" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">weakest</text>'
hw.append(out_at(t_pushed - 0.1, g("fade", t_weak1, tagB)))
hw.append(g("fade", t_weak2, tagA))
hw.append(f'<rect x="8" y="196" width="344" height="42" rx="10" fill="{P}"/>')
st = [f"{hev[0][0]} ×{hev[0][1]}: not full yet, push it", f"{hev[1][0]} ×{hev[1][1]}: push it, now full",
      f"{hev[2][0]} ×{hev[2][1]} does not beat ×1: skip", f"{hev[3][0]} ×{hev[3][1]} beats ×1: replace it",
      f"{hev[4][0]} ×{hev[4][1]} does not beat ×3: skip", "the keepers: 4 and 6"]
st_t = [ht[0], ht[1], ht[2], ht[3], ht[4], t_end9]
st_f = [LW, LW, CORAL, LIME, CORAL, LIME]
hw.append(swap_text(180, 222, st, st_t, 15, fills=st_f))
hw.append(caption("Skip, or push out the weakest.", t_end9 + 0.5, y=272))
figs["HeapWalk"] = "\n".join(h for h in hw if h)

# ============ 11. Code: the heap ============
def body_lines(fn):
    src = textwrap.dedent(inspect.getsource(fn)).split("\n")
    src = [ln for ln in src if ln.strip() and not ln.strip().startswith(('"""', "#"))]
    return src


HEAP_SRC = body_lines(solution.top_k_heap)
HEAP_SRC = [ln for ln in HEAP_SRC if ln.strip().strip('"') and not ln.strip().startswith('"""')]
HEAP_CODE = [code_parts(ln) for ln in HEAP_SRC]
assert len(HEAP_SRC) == 9 and HEAP_SRC[0].startswith("def top_k_heap"), HEAP_SRC
assert max(22 + 16 * ((len(ln) - len(ln.lstrip())) // 4) + 8.4 * len(ln.strip()) for ln in HEAP_SRC) <= 344
T10 = "Fill the heap, then replace the top."
cues = [((1, 2), T(T10, "Count first")), ((3, 5), T(T10, "Then for each")), ((6, 7), T(T10, "After that")), ((8, 8), T(T10, "The answer is"))]
Y0, LH = 10, 24
bars = []
for k_, ((a, b), t) in enumerate(cues):
    y = Y0 + 44 + a * LH - 18
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(b - a + 1) * LH - 2}" rx="5" fill="{MID}" opacity=".9"/>'
    if k_ < len(cues) - 1:
        rect = out_at(cues[k_ + 1][1] - 0.05, rect)
    bars.append(rect)
figs["CodeHeap"] = "\n".join([code_window(HEAP_CODE, y0=Y0, lh=LH, fs=14, h=len(HEAP_CODE) * LH + 36, under=bars),
                               caption("Compare each total with the top.", TCARD(T10) + 0.2, y=284)])

# ============ 12. Heap cost ============
T11 = "The heap still compares every total."
t_look, t_small, t_large, t_whole2, t_pos = T(T11, "Each different"), T(T11, "That beats sorting"), T(T11, "But when k"), T(T11, "Yet every total"), T(T11, "A number like")
BARW = 300
bars_ = [("sort everything", 390_000, LW, t_look, "about 390,000"),
         ("heap, k = 10", 170_000, LIME, t_small, "about 170,000"),
         ("heap, k = 10,000", 370_000, CORAL, t_large, "about 370,000")]
hc = [txt(180, 24, "100,000 numbers, 20,001 different values", 13, MUT, cls="fade", d=0.2)]
for r, (lab, steps, col, t, shown) in enumerate(bars_):
    y = 46 + r * 56
    w = max(3, round(BARW * steps / 400_000))
    hc += [txt(16, y, lab, 13, MUT, anchor="start", cls="fade", d=t),
           f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 6}" width="{w}" height="20" rx="5" fill="{col}"/>',
           txt(16 + w + 8 if w < 220 else 344, y + 21 if w < 220 else y - 0, shown, 14, col, anchor="start" if w < 220 else "end", extra=' font-weight="600"', cls="fade", d=t + 0.5)]
hc.append(g("up", t_whole2, f'<rect x="8" y="214" width="344" height="52" rx="10" fill="{P}"/>'
            f'<text x="180" y="236" text-anchor="middle" font-size="14" fill="{LW}">every total is a whole number</text>'
            f'<text x="180" y="256" text-anchor="middle" font-size="14" font-weight="600" fill="{LIME}">from 1 up to n</text>'))
hc.append(caption("A whole number can be a position.", t_pos, y=286))
figs["HeapCost"] = "\n".join(hc)

# ============ 13. Boxes ============
T12 = "Use each total as an address."
t_row, t_box3, t_none, t_far = T(T12, "Make a row"), T(T12, "Box three"), T(T12, "A total tells"), T(T12, "The biggest totals")
BW, BG = 27, 4
bx0 = x0_for(11, BW, BG)
bcx = lambda i: bx0 + i * (BW + BG) + BW / 2
bxs = [f'<g class="up" style="--d:{t_row:.2f}s">' + "\n".join(
    cell(bx0 + i * (BW + BG), 120, BW, 34, i, "off" if i == 0 else "panel", 15) for i in range(11)) + "</g>"]
bxs.append(txt(180, 108, "boxes numbered 0 to n, here n = 10", 13, MUT, cls="fade", d=t_row + 0.3))
bxs.append(g("fade", t_box3, cell(bcx(3) - BW / 2, 120, BW, 34, 3, "hit", 15)))
bxs.append(cell(bcx(3) - 13, 168, 26, 26, 6, "on", 15, "drop", t_box3 + 0.4))
bxs.append(g("fade", t_box3 + 0.4, txt(bcx(3) + 22, 186, "6 has total 3", 13, LIME, anchor="start", extra=' font-weight="600"')))
bxs.append(arrow_path(f"M{bcx(3):g} 214 V204", t_none, LIME, 2.5) if False else "")
bxs.append(g("fade", t_none, f'<rect x="8" y="204" width="344" height="30" rx="9" fill="{P}"/>'
            f'<text x="180" y="224" text-anchor="middle" font-size="14" fill="{LW}">the total is the box number: no comparing</text>'))
bxs.append(f'<g class="fade" style="--d:{t_far:.2f}s"><path d="M{bcx(6):g} 106 H{bcx(10):g}" stroke="{LIME}" stroke-width="3" stroke-linecap="round" fill="none" opacity="0"/>'
           f'<rect x="{bcx(7) - BW / 2 - 3:g}" y="114" width="{bcx(10) - bcx(7) + BW + 6:g}" height="46" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/></g>')
bxs.append(g("fade", t_far, txt(344, 254, "biggest totals at the far end", 14, LIME, anchor="end", extra=' font-weight="600"')))
figs["Boxes"] = "\n".join(b for b in bxs if b)

# ============ 14. Fill the boxes ============
T13 = "Drop each value into its box."
fills, reads, rd_out, buckets = trace_buckets(NUMS, KK)
ft = [T(T13, "Six has a total"), T(T13, "One has one"), T(T13, "Nine has one"), T(T13, "Four has four"), T(T13, "Two has one")]
t_three = T(T13, "Box one now")
FY, CY = 118, 160
fl = [f'<g class="up" style="--d:.2s">' + "\n".join(
    cell(bx0 + i * (BW + BG), FY, BW, 34, i, "off" if i == 0 else "panel", 15) for i in range(11)) + "</g>"]
box_first = {}
for (v, c), t in zip(fills, ft):
    box_first.setdefault(c, t)
for c, t in box_first.items():
    fl.append(g("fade", t + 0.45, cell(bx0 + c * (BW + BG), FY, BW, 34, c, "hit", 15)))
stack = {}
for k_, ((v, c), t) in enumerate(zip(fills, ft)):
    pxc = PX(k_) + PW / 2
    slot = stack.get(c, 0)
    stack[c] = slot + 1
    dest_y = CY + slot * 30
    px_ = PX(k_)
    fl.append(pill(px_, 14, PW, 32, v, c, "on", 16, "up", 0.2))
    # the pill dims when its value is dropped, and the chip travels from the pill to the box
    fl.append(g("fade", t, f'<rect x="{px_}" y="14" width="{PW}" height="32" rx="6" fill="{MID}"/>'
                f'<text x="{px_ + PW / 2:g}" y="{14 + 16 + 6:g}" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{MUT}">{v} ×{c}</text>'))
    dx, dy = pxc - bcx(c), 30 - dest_y
    fl.append(g("fade", t - 0.05, f'<g class="move" style="--d:{t:.2f}s;--dx:{dx:.1f}px;--dy:{dy:.1f}px">' + cell(bcx(c) - 13, dest_y, 26, 26, v, "on", 15) + "</g>"))
fl.append(g("fade", t_three, f'<rect x="{bcx(1) - 22:g}" y="{CY - 6}" width="44" height="94" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
fl.append(g("fade", t_three, txt(180, 262, "box 1 holds three values: 1, 9 and 2", 14, LIME, extra=' font-weight="600"')))
figs["FillWalk"] = "\n".join(fl)

# ============ 15. Read the boxes ============
T14 = "Read the boxes from the far end."
RDY, CY2 = 90, 134
t_start, t_empty0, t_empty1 = T(T14, "Start at the last"), T(T14, "Boxes ten"), TE(T14, "are empty")
t_b4, t_v4, t_b3, t_v3, t_done = T(T14, "Box four holds"), T(T14, "Box four holds") + 0.5, T(T14, "Box three holds"), T(T14, "Box three holds") + 0.5, T(T14, "we are done")
rdw = ["\n".join(cell(bx0 + i * (BW + BG), RDY, BW, 34, i, ("hit" if buckets[i] else ("off" if i == 0 else "panel")), 15) for i in range(11))]
rdw[0] = f'<g class="up" style="--d:.2s">{rdw[0]}</g>'
stack = {}
for v, c in fills:
    slot = stack.get(c, 0)
    stack[c] = slot + 1
    rdw.append(g("up", 0.4, cell(bcx(c) - 13, CY2 + slot * 30, 26, 26, v, "on", 15)))
hop_t = spread(t_empty0 + 0.1, t_empty1 - 0.5, 5) + [t_b4 - 0.3, t_b3 - 0.3]
rdw.append(g("fade", t_start, walk(ptr_end(bcx(3), RDY - 6, "here"), [(t, STEP) for t in hop_t][::1])))
# pointer starts at box 10: base at box 3, seven hops of +STEP shift it left; offsets add up to 7 * STEP to the right of box 3
rdw[-1] = g("fade", t_start, walk(ptr_end(bcx(3), RDY - 6, "here"), [(t, STEP) for t in hop_t]))
rdw.append(f'<rect x="8" y="234" width="344" height="44" rx="10" fill="{P}"/>')
rdw.append(txt(20, 261, "answer so far", 13, MUT, anchor="start"))
rdw.append(cell(150, 240, 36, 32, 4, "hit", 18, "pop", t_v4))
rdw.append(cell(194, 240, 36, 32, 6, "hit", 18, "pop", t_v3))
rdw.append(g("fade", t_done, f'<text x="338" y="262" text-anchor="end" font-size="15" font-weight="600" fill="{LIME}">k = 2 ✓</text>'))
figs["ReadWalk"] = "\n".join(rdw)

# ============ 16. Watch out: n plus one boxes ============
T15 = "Make n plus one boxes, not n."
t_trap, t_total, t_none3, t_crash, t_fix = T(T15, "A list of one"), T(T15, "Seven, seven"), T(T15, "With only three"), T(T15, "The program crashes"), T(T15, "So make n plus one")
SB = 40
sbx = lambda n_, i: (360 - (n_ * SB + (n_ - 1) * 6)) / 2 + i * (SB + 6)
wo = [f'<g class="up" style="--d:.2s">{row(16, [7, 7, 7], w=40, h=32, fs=18)}</g>',
      g("fade", t_total, txt(180, 68, "7 appears 3 times, so it needs box 3", 14, LIME, extra=' font-weight="600"')),
      f'<g class="fade" style="--d:{t_none3:.2f}s"><rect x="8" y="82" width="344" height="80" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
      f'<text x="20" y="102" font-size="13" font-weight="600" fill="{CORAL}">n = 3 boxes (the bug)</text></g>']
for i in range(3):
    wo.append(g("fade", t_none3, cell(30 + i * 46, 112, 40, 36, i, "off", 16)))
wo.append(f'<g class="fade" style="--d:{t_none3 + 0.3:.2f}s"><rect x="168" y="112" width="40" height="36" rx="6" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 3"/>'
          f'<text x="188" y="136" text-anchor="middle" class="code" font-size="16" fill="{CORAL}">3</text></g>')
wo.append(g("pop", t_crash, txt(278, 136, "crash ✗", 17, CORAL, extra=' font-weight="600"')))
wo.append(f'<g class="up" style="--d:{t_fix:.2f}s"><rect x="8" y="174" width="344" height="80" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          f'<text x="20" y="194" font-size="13" font-weight="600" fill="{LIME}">n + 1 = 4 boxes (right)</text></g>')
for i in range(4):
    wo.append(g("fade", t_fix + 0.2, cell(30 + i * 46, 204, 40, 36, i, "hit" if i == 3 else "off", 16)))
wo.append(g("pop", t_fix + 0.7, txt(278, 228, "7 goes in ✓", 16, LIME, extra=' font-weight="600"')))
wo.append(caption("Totals run from 1 to n, so n needs a box.", t_fix + 1.2, y=282))
figs["NeedOneMore"] = "\n".join(wo)

# ============ 17. Code: the boxes ============
BUCK_SRC = [ln for ln in body_lines(solution.top_k_buckets)]
assert len(BUCK_SRC) == 11 and BUCK_SRC[0].startswith("def top_k_buckets"), BUCK_SRC
assert max(22 + 16 * ((len(ln) - len(ln.lstrip())) // 4) + 8.4 * len(ln.strip()) for ln in BUCK_SRC) <= 344
BUCK_CODE = [code_parts(ln) for ln in BUCK_SRC]
T16 = "Count, fill the boxes, read from the end."
cues = [((1, 1), T(T16, "Count the values")), ((2, 3), T(T16, "Make n plus")), ((4, 5), T(T16, "Put each value")), ((6, 10), T(T16, "Then walk"))]
Y0, LH = 8, 22
bars = []
for k_, ((a, b), t) in enumerate(cues):
    y = Y0 + 44 + a * LH - 17
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(b - a + 1) * LH - 2}" rx="5" fill="{MID}" opacity=".9"/>'
    if k_ < len(cues) - 1:
        rect = out_at(cues[k_ + 1][1] - 0.05, rect)
    bars.append(rect)
figs["CodeBuckets"] = code_window(BUCK_CODE, y0=Y0, lh=LH, fs=14, h=len(BUCK_CODE) * LH + 34, under=bars)

# ============ 18. Cost ============
T17 = "From sorting to a straight line."
t_set, t_sort, t_heap2, t_box, t_gap, t_price = (T(T17, "At the limits"), T(T17, "Sorting takes"), T(T17, "The heap takes"), T(T17, "The boxes take"),
                                                 T(T17, "The gap is"), T(T17, "for the price"))
cb = [txt(180, 24, "n = 100,000, 20,001 different values, k = 10,000", 13, MUT, cls="fade", d=t_set)]
cost_bars = [("sort everything", 390_000, CORAL, t_sort, "about 390,000 steps"),
             ("heap of the best k", 370_000, LW, t_heap2, "about 370,000 steps"),
             ("boxes by total", 220_000, LIME, t_box, "about 220,000 steps")]
for r, (lab, steps, col, t, shown) in enumerate(cost_bars):
    y = 50 + r * 56
    w = round(BARW * steps / 400_000)
    cb += [txt(16, y, lab, 13, MUT, anchor="start", cls="fade", d=t),
           f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 6}" width="{w}" height="20" rx="5" fill="{col}"/>',
           txt(344, y, shown, 14, col, anchor="end", extra=' font-weight="600"', cls="fade", d=t + 0.5)]
cb.append(g("up", t_gap, f'<rect x="8" y="214" width="344" height="52" rx="10" fill="{P}"/>'
            f'<text x="24" y="236" font-size="14" fill="{LW}">only the boxes keep a straight line</text>'
            f'<text x="24" y="256" font-size="14" fill="{MUT}">the price: a row of 100,001 boxes</text>'))
cb.append(caption("Bars drawn to scale.", t_price + 0.5, y=286, color=MUT))
figs["Cost"] = "\n".join(cb)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
