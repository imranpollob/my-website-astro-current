"""Generate the lc-contains-duplicate short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-contains-duplicate/figures.py src/components/shorts/figures/lc-contains-duplicate
Walk timings come from the narration's word timings (public/shorts/lc-contains-duplicate/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace_pairs, trace_set, trace_sorted  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

NUMS = [5, 1, 7, 3, 9, 7]
DISTINCT = [5, 1, 7, 3, 9, 2]
N = len(NUMS)

# ---------- narration timings (by sentence, so a word edit cannot shift the sync) ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-contains-duplicate", "audio", "manifest.json")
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
    if default is None:
        raise KeyError((title, k))
    return default

def E(title, k, default=None):
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            return c["words"][ss[k][-1]][1]
    if default is None:
        raise KeyError((title, k))
    return default

def Wd(title, k, word, n=1, default=None):
    """Start time of the n-th occurrence of word inside sentence k."""
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            hits = [i for i in ss[k] if norm(toks[i]) == norm(word)]
            if len(hits) >= n:
                return c["words"][hits[n - 1]][0]
    if default is None:
        raise KeyError((title, k, word, n))
    return default

# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return f'<g{a}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}"/>{mark}</g>'

CW, GAP = 40, 6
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



def bignum(n):
    return f"{n:,}"


figs = {}
SEVENS = [2, 5]
S_DUP = ["on", "on", "hit", "on", "on", "hit"]

# ---------- Cover: the list, the repeat, the answer ----------
figs["Cover"] = "\n".join([
    txt(180, 40, "does any number repeat?", 18, LIME, extra=' font-weight="600"', cls="fade", d=0.1),
    f'<g class="up" style="--d:.2s">{row(58, NUMS, S_DUP)}</g>',
    idx_labels(122, 0.5),
    arrow_path(f"M{cxn(2):g} 134 v10 H{cxn(5):g} v-10", 0.9),
    txt(180, 178, "7 appears twice ✓", 20, LW, extra=' font-weight="600"', cls="fade", d=1.2),
    f'<text class="pop code" style="--d:1.6s" x="180" y="248" text-anchor="middle" font-size="40" font-weight="600" fill="{LIME}">true</text>',
])

# ---------- The problem: one list with a repeat, one without ----------
T1 = "Does any number show up twice?"
assert trace_pairs(NUMS)[1] is True and trace_pairs(DISTINCT)[1] is False
t_a = S(T1, 1, 1.5)
t_pos = Wd(T1, 3, "positions", default=8.0)
t_true = Wd(T1, 3, "true", default=12.0)
t_b = S(T1, 4, 14.0)
t_false = Wd(T1, 5, "false", default=20.0)
t_none = Wd(T1, 5, "nothing", default=18.0)
AY, BY = 26, 176
figs["TheProblem"] = "\n".join([
    f'<g class="up" style="--d:{t_a:.2f}s">{row(AY, NUMS)}</g>',
    txt(180, 22, "a list", 13, MUT, cls="fade", d=t_a),
    idx_labels(AY + 62, t_pos),
    cell(cxn(2) - 20, AY, CW, 44, 7, "hit", 22, "fade", t_pos + 0.3),
    cell(cxn(5) - 20, AY, CW, 44, 7, "hit", 22, "fade", t_pos + 0.6),
    arrow_path(f"M{cxn(2):g} {AY + 76} v8 H{cxn(5):g} v-8", t_true - 0.4),
    f'<text class="pop code" style="--d:{t_true:.2f}s" x="180" y="{AY + 116}" text-anchor="middle" font-size="28" font-weight="600" fill="{LIME}">true</text>',
    f'<g class="up" style="--d:{t_b:.2f}s">{row(BY, DISTINCT)}</g>',
    txt(180, BY - 12, "another list", 13, MUT, cls="fade", d=t_b),
    txt(180, BY + 66, "every number is different", 14, LW, cls="fade", d=t_none),
    f'<text class="pop code" style="--d:{t_false:.2f}s" x="180" y="{BY + 104}" text-anchor="middle" font-size="28" font-weight="600" fill="{LW}">false</text>',
])

# ---------- The rules ----------
T2 = "Up to a hundred thousand numbers."
rules = [("up to 100,000 numbers", "every pair is about 5 billion checks", S(T2, 1, 1.5), S(T2, 2, 5.5)),
         ("negative, up to a billion", "values can sit far apart", S(T2, 3, 9.5), None),
         ("one number: false", "nothing to repeat with", S(T2, 4, 13.0), None),
         ("only yes or no", "stop at the first repeat", S(T2, 5, 17.0), None)]
ru = []
for k, (a, b, d, d2) in enumerate(rules):
    y = 8 + k * 64
    sub = (f'<text x="24" y="{y + 45}" font-size="14" fill="{LIME}">→ {esc(b)}</text>' if d2 is None else
           f'<text class="fade" style="--d:{d2:.2f}s" x="24" y="{y + 45}" font-size="14" fill="{LIME}">→ {esc(b)}</text>')
    ru.append(f'<g class="up" style="--d:{d - 0.2:.2f}s"><rect x="8" y="{y}" width="344" height="56" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 24}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>{sub if d2 is None else ""}</g>')
    if d2 is not None:
        ru.append(sub.replace('x="24"', 'x="24"'))
ru.append(caption("Yes or no. No need to say where.", E(T2, 5, 20.0) + 0.2, y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: what must you know when a number arrives? ----------
T3 = "When a number arrives, what must you know?"
RYY = 76
hop_t = spread(S(T3, 1, 1.5) + 0.3, S(T3, 2, 4.0) - 0.3, 5)
t_arr = S(T3, 2, 4.0)
t_q = S(T3, 3, 6.0)
t_no = S(T3, 4, 10.0)
t_one = S(T3, 5, 13.0)
ar = [f'<g class="up" style="--d:.2s">{row(RYY, NUMS)}</g>',
      walk(ptr_down(cxn(5), RYY - 6, "reading"), [(t, -STEP) for t in hop_t]),
      f'<g class="fade" style="--d:{t_arr:.2f}s"><rect x="{cxn(5) - 25}" y="{RYY - 4}" width="{CW + 10}" height="52" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/></g>',
      f'<g class="up" style="--d:{t_q:.2f}s"><rect x="24" y="170" width="312" height="42" rx="11" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
      f'<text x="180" y="197" text-anchor="middle" font-size="17" font-weight="600" fill="{LW}">Have I met a 7 before?</text></g>',
      txt(18, 242, "where the sevens stand", 14, MUT, anchor="start", cls="fade", d=t_no),
      f'<text class="pop" style="--d:{t_no + 0.3:.2f}s" x="338" y="242" text-anchor="end" font-size="18" font-weight="600" fill="{CORAL}">✗</text>',
      txt(18, 266, "what comes next", 14, MUT, anchor="start", cls="fade", d=t_no + 1.4),
      f'<text class="pop" style="--d:{t_no + 1.7:.2f}s" x="338" y="266" text-anchor="end" font-size="18" font-weight="600" fill="{CORAL}">✗</text>',
      arrow_path(f"M{cxn(0) - 20:g} {RYY + 54} v8 H{cxn(4) + 20:g} v-8", t_one, LIME, 3),
      txt((cxn(0) + cxn(4)) / 2, RYY + 82, "the numbers before it", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_one + 0.3)]
figs["Arrives"] = "\n".join(ar)

# ---------- The obvious way: every pair ----------
T4 = "Compare every pair of places."
ev_p, _ = trace_pairs(NUMS)
assert len(ev_p) == 12 and ev_p[-1] == (2, 5, True)
GX0, PITCH, CWd, RH, RPITCH, GY0 = 71, 52, 48, 30, 34, 58
t_r0 = spread(S(T4, 1, 1.5) + 0.2, E(T4, 1, 4.0) - 0.3, 5)
t_r1 = spread(S(T4, 2, 5.0) + 0.1, E(T4, 2, 7.0) - 0.2, 4)
t_12 = Wd(T4, 5, "twelve", default=18.0)
t_r2 = spread(S(T4, 3, 8.0) + 0.3, S(T4, 5, 16.0) - 0.6, 2)
times4 = t_r0 + t_r1 + t_r2 + [t_12]
assert len(times4) == 12
pw = [txt(33 + 15, GY0 - 36, "vs", 14, MUT, cls="fade", d=0.1)]
hdr = []
for j in range(1, N):
    hdr.append((GX0 + (j - 1) * PITCH, GY0 - 44, CWd, 26, NUMS[j], j))
for x, y, w, h, v, j in hdr:
    pw.append(cell(x, y, w, h, v, "on", 15, "fade", 0.2))
    if j == 5:
        pw.append(cell(x, y, w, h, v, "hit", 15, "fade", t_12))
for i in range(N - 1):
    pw.append(cell(33, GY0 + i * RPITCH, 30, RH, NUMS[i], "on", 15, "fade", 0.2))
    if i == 2:
        pw.append(cell(33, GY0 + i * RPITCH, 30, RH, NUMS[i], "hit", 15, "fade", t_12))
for k, (i, j, same) in enumerate(ev_p):
    x, y = GX0 + (j - 1) * PITCH, GY0 + i * RPITCH
    if same:
        pw.append(f'<g class="pop" style="--d:{times4[k]:.2f}s">{cell(x, y, CWd, RH, "=", "hit", 16)}</g>')
    else:
        pw.append(cell(x, y, CWd, RH, "≠", "panel", 16, "fade", times4[k]))
for i, j in [(3, 4), (3, 5), (4, 5)]:  # never reached
    x, y = GX0 + (j - 1) * PITCH, GY0 + i * RPITCH
    pw.append(f'<rect class="fade" style="--d:{times4[-1] + 0.4:.2f}s" x="{x}" y="{y}" width="{CWd}" height="{RH}" rx="6" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
pw.append(swap_text(180, 252, [f"{k + 1} of 15 pairs checked" for k in range(12)], times4, fs=15, fill=MUT, code=False,
                    fills=[MUT] * 11 + [LIME]))
pw.append(caption("Found on pair 12. All different: all 15.", times4[-1] + 1.2, y=284))
figs["PairsWay"] = "\n".join(pw)

# ---------- The cost of every pair ----------
T5 = "Each number meets all the others."
SQ, SG = 28, 5
SX0 = 168
scan_rows = [(0, S(T5, 2, 4.0)), (1, Wd(T5, 3, "one", default=8.0)), (2, Wd(T5, 3, "seven", default=9.0)), (3, Wd(T5, 3, "three", default=10.0))]
pc = []
for k, t in scan_rows:
    y = 14 + k * 38
    pc.append(f'<g class="fade" style="--d:{t - 0.2:.2f}s"><text x="14" y="{y + 19}" font-size="15" font-weight="600" fill="{LW}">{NUMS[k]} vs the rest</text></g>')
    for i, v in enumerate(NUMS):
        pc.append(cell(SX0 + i * (SQ + SG) - 18, y, SQ, SQ, v, "off" if i <= k else "on", 14, "fade", t - 0.2))
    a, b = SX0 + (k + 1) * (SQ + SG) - 18, SX0 + (N - 1) * (SQ + SG) + SQ - 18
    pc.append(arrow_path(f"M{a:g} {y + SQ + 4} H{b:g}", t, LIME, 2.5))
    pc.append(f'<text class="pop" style="--d:{t + 0.9:.2f}s" x="{b + 12:g}" y="{y + 20}" text-anchor="middle" font-size="18" font-weight="600" fill="{CORAL}">✗</text>')
t_bar = S(T5, 5, 16.0)
pc += [txt(16, 188, "pairs to check, n = 100,000", 13, MUT, anchor="start", cls="fade", d=t_bar),
       f'<rect class="grow" style="--d:{t_bar + 0.1:.2f}s" x="16" y="194" width="328" height="16" rx="4" fill="{CORAL}"/>',
       txt(344, 228, "about 5,000,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_bar + 0.8),
       txt(16, 228, "the list itself", 13, MUT, anchor="start", cls="fade", d=t_bar + 1.4),
       f'<rect class="grow" style="--d:{t_bar + 1.5:.2f}s" x="16" y="236" width="3" height="16" rx="1.5" fill="{LIME}"/>',
       txt(28, 249, "100,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_bar + 1.7),
       caption("Bars drawn to scale.", t_bar + 2.4, y=284, color=MUT)]
figs["PairsCost"] = "\n".join(pc)

# ---------- A better rung: sort, then compare neighbours ----------
T6 = "Put the list in order first."
srt, ev_s, ans_s = trace_sorted(NUMS)
assert srt == [1, 3, 5, 7, 7, 9] and ans_s and len(ev_s) == 4
OY, SY = 34, 140
order = sorted(range(N), key=lambda i: (NUMS[i], i))     # original positions, in sorted order
t_sort = S(T6, 1, 1.0)
t_side = S(T6, 2, 3.0)
t_ev = [Wd(T6, 4, "One", default=10.0), Wd(T6, 5, "Three", default=12.0), Wd(T6, 6, "Five", default=14.0), Wd(T6, 7, "Seven", default=16.0)]
t_rep = S(T6, 8, 18.0)
so = [txt(180, OY - 12, "the list", 13, MUT, cls="fade", d=0.1), f'<g class="up" style="--d:.2s">{row(OY, NUMS)}</g>']
so.append(txt(180, 118, "sort ↓", 15, LIME, extra=' font-weight="600"', cls="fade", d=t_sort))
for p, o in enumerate(order):
    d = t_sort + 0.15 + 0.12 * p
    so.append(f'<g class="move" style="--d:{d:.2f}s;--dx:{cxn(o) - cxn(p):g}px;--dy:{OY - SY}px">{cell(cxn(p) - 20, SY, CW, 44, srt[p], "on", 22, "fade", d - 0.05)}</g>')
# the originals go dim once their copies leave
for o in range(N):
    so.append(cell(cxn(o) - 20, OY, CW, 44, NUMS[o], "off", 22, "fade", t_sort + 0.3))
for k in range(4):
    ring = (f'<rect class="fade" style="--d:{t_ev[k] - 0.1:.2f}s" x="{cxn(k) - 25}" y="{SY - 5}" width="{cxn(k + 1) - cxn(k) + 50}" height="54" rx="10" '
            f'fill="none" stroke="{LIME}" stroke-width="3"/>')
    if k < 3:
        ring = f'<g class="out" style="--d:{t_ev[k + 1] - 0.15:.2f}s">{ring}</g>'
    so.append(ring)
    mx = (cxn(k) + cxn(k + 1)) / 2
    if ev_s[k][1]:
        so.append(f'<text class="pop code" style="--d:{t_ev[k]:.2f}s" x="{mx:g}" y="{SY + 76}" text-anchor="middle" font-size="22" font-weight="600" fill="{LIME}">=</text>')
    else:
        so.append(f'<text class="fade code" style="--d:{t_ev[k]:.2f}s" x="{mx:g}" y="{SY + 76}" text-anchor="middle" font-size="22" font-weight="600" fill="{MUT}">≠</text>')
so.append(cell(cxn(3) - 20, SY, CW, 44, 7, "hit", 22, "fade", t_ev[3]))
so.append(cell(cxn(4) - 20, SY, CW, 44, 7, "hit", 22, "fade", t_ev[3]))
so.append(swap_text(180, 250, ["Equal numbers stand side by side.", "Four comparisons. A repeat: true."], [t_side, t_rep], fs=15, code=False, fills=[MUT, LIME]))
figs["SortWalk"] = "\n".join(so)

# ---------- Sorting still does too much ----------
T7 = "Sorting still does too much."
t_cheap = S(T7, 1, 1.0)
t_num = Wd(T7, 2, "one", n=1, default=5.0)
t_puts = Wd(T7, 3, "puts", default=9.0)
t_match = Wd(T7, 3, "match", default=14.0)
t_need = S(T7, 4, 17.0)
EX = [3, 3, 8, 1, 9, 5, 2]
EXS = sorted(EX)
EW, EG = 38, 6
ex0 = (360 - (7 * EW + 6 * EG)) / 2
exx = lambda i: ex0 + i * (EW + EG)
sc = [txt(16, 22, "every pair, n = 100,000", 13, MUT, anchor="start", cls="fade", d=t_cheap - 0.5),
      f'<rect class="grow" style="--d:{t_cheap - 0.4:.2f}s" x="16" y="28" width="328" height="14" rx="4" fill="{CORAL}"/>',
      txt(344, 60, "about 5,000,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_cheap + 0.2),
      txt(16, 82, "sort first, then neighbors", 13, MUT, anchor="start", cls="fade", d=t_cheap + 1.2),
      f'<rect class="grow" style="--d:{t_cheap + 1.3:.2f}s" x="16" y="88" width="3" height="14" rx="1.5" fill="{LIME}"/>',
      txt(28, 114, "about 1,700,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_num),
      f'<g class="fade" style="--d:{t_puts - 0.3:.2f}s">']
for i, v in enumerate(EX):
    sc.append(cell(exx(i), 134, EW, 34, v, "on", 17))
sc.append("</g>")
sc.append(txt(180, 190, "sort ↓", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_puts))
for i, v in enumerate(EXS):
    sc.append(cell(exx(i), 198, EW, 34, v, "off", 17, "fade", t_puts + 0.2 + 0.1 * i))
sc.append(cell(exx(0), 134, EW, 34, 3, "hit", 17, "fade", t_match))
sc.append(cell(exx(1), 134, EW, 34, 3, "hit", 17, "fade", t_match))
sc.append(txt(180, 126, "the first two match already", 13, LIME, cls="fade", d=t_match + 0.2))
sc.append(swap_text(180, 262, ["but all seven still get sorted", "Seen before? That is all we need."], [t_match + 1.0, t_need], fs=15, code=False, fills=[MUT, LIME]))
figs["SortCost"] = "\n".join(sc)

# ---------- The key idea: a set of numbers seen ----------
T8 = "Remember what you have already seen."
t_set = S(T8, 1, 1.5)
t_once = S(T8, 2, 4.0)
t_in = S(T8, 4, 11.0)
t_add = S(T8, 5, 14.0)
t_early = S(T8, 6, 16.0)
chips_k = spread(t_once + 0.5, t_once + 3.0, 4)
CX = [37, 111, 185, 259]
ki = [f'<g class="up" style="--d:.2s">{row(24, NUMS, h=40)}</g>',
      f'<g class="fade" style="--d:{t_set:.2f}s"><rect x="24" y="118" width="312" height="96" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
      f'<text x="40" y="142" font-size="14" font-weight="600" fill="{LIME}">the set of numbers seen</text>'
      f'<text x="320" y="142" text-anchor="end" font-size="12" fill="{MUT}">a hash table inside</text></g>']
for v, cx, t in zip([5, 1, 7, 3], CX, chips_k):
    ki.append(cell(cx, 160, 64, 36, v, "on", 18, "pop", t))
ki += [arrow_path("M264 108 V70", t_in, LIME), txt(256, 92, "in the set?", 13, LIME, anchor="end", cls="fade", d=t_in + 0.3),
       arrow_path("M96 70 V108", t_add, LIME), txt(104, 92, "add it", 13, LIME, anchor="start", cls="fade", d=t_add + 0.3),
       f'<g class="fade" style="--d:{t_once:.2f}s"><rect x="24" y="230" width="312" height="32" rx="9" fill="{P}"/></g>',
       swap_text(180, 251, ["each value is held once", "a later copy always finds the earlier one"], [t_once, t_early], fs=14, code=False, fills=[MUT, LIME]),
       caption("Seen before? Then it is a repeat.", E(T8, 6, 20.0) + 0.3, y=286)]
figs["KeyIdea"] = "\n".join(ki)

# ---------- The walk: the set grows ----------
T9 = "The set grows as we read."
evs, ans9 = trace_set(NUMS)
assert ans9 is True and len(evs) == 6
WY = 56
CHW, CHG, CHY = 56, 8, 218
chx = lambda m: 24 + m * (CHW + CHG)
x0 = x0_for(N)
t_rd = [S(T9, 1, 1.5), S(T9, 3, 5.0), Wd(T9, 5, "seven", default=8.0), Wd(T9, 5, "three", default=9.0), Wd(T9, 5, "nine", default=10.0), S(T9, 7, 14.0)]
t_chip = [Wd(T9, 2, "add", default=3.5), Wd(T9, 4, "add", default=6.5)] + spread(S(T9, 6, 11.0) + 0.5, E(T9, 6, 13.0) - 0.2, 3)
t_in9 = S(T9, 8, 16.0)
t_stop = S(T9, 9, 18.0)
t_true9 = S(T9, 10, 19.5)
wk = [f'<g class="up" style="--d:.2s">{row(WY, NUMS)}</g>', idx_labels(WY + 62, 0.5)]
for k in range(5):
    wk.append(cell(x0 + k * STEP, WY, CW, 44, NUMS[k], "off", 22, "fade", t_chip[k] + 0.2))
for k in range(6):
    ring = (f'<rect class="fade" style="--d:{t_rd[k] - 0.1:.2f}s" x="{x0 + k * STEP - 4}" y="{WY - 4}" width="{CW + 8}" height="52" rx="9" '
            f'fill="none" stroke="{LIME}" stroke-width="3"/>')
    if k < 5:
        ring = f'<g class="out" style="--d:{t_rd[k + 1] - 0.15:.2f}s">{ring}</g>'
    wk.append(ring)
wk.append(cell(x0 + 2 * STEP, WY, CW, 44, 7, "hit", 22, "fade", t_in9))
wk.append(cell(x0 + 5 * STEP, WY, CW, 44, 7, "hit", 22, "fade", t_in9))
wk.append(walk(ptr_down(cxn(5), WY - 6, "x"), [(t_rd[k] - 0.4, -STEP) for k in range(1, 6)]))
wk.append(f'<rect x="8" y="168" width="344" height="94" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
wk.append(txt(20, 192, "the set", 13, MUT, anchor="start"))
for m in range(5):
    wk.append(f'<rect x="{chx(m)}" y="{CHY}" width="{CHW}" height="36" rx="6" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
    wk.append(cell(chx(m), CHY, CHW, 36, NUMS[m], "on", 18, "pop", t_chip[m]))
wk.append(f'<g class="fade" style="--d:{t_in9:.2f}s">{cell(chx(2), CHY, CHW, 36, 7, "hit", 18)}</g>')
wk.append(f'<rect x="20" y="126" width="320" height="34" rx="10" fill="{P}"/>')
st_v = ["read 5: in the set? no", "read 1: in the set? no", "read 7, 3, 9: all new", "read 7: in the set? yes", "a repeat, so stop", "answer: true"]
st_t = [t_rd[0], t_rd[1], t_rd[2], t_rd[5], t_stop, t_true9]
wk.append(swap_text(180, 148, st_v, st_t, fs=15, fills=[LW, LW, LW, LIME, LIME, LIME], code=False))
wk.append(caption("The last 7 finds the first one.", t_true9 + 0.9, y=286))
figs["Walk"] = "\n".join(wk)

# ---------- The code: must match solution.contains_duplicate line for line ----------
CODE = [
    (0, [("def ", K), ("contains_duplicate(nums):", W)]),
    (1, [("seen = set()", W)]),
    (1, [("for ", K), ("x ", W), ("in ", K), ("nums:", W)]),
    (2, [("if ", K), ("x ", W), ("in ", K), ("seen:", W)]),
    (3, [("return ", K), ("True", LIME)]),
    (2, [("seen.add(x)", LIME)]),
    (1, [("return ", K), ("False", LIME)]),
]
T10 = "One loop, one set."
cues10 = [((1, 1), S(T10, 1, 2.0)), ((2, 3), S(T10, 2, 5.0)), ((4, 4), S(T10, 3, 8.0)), ((5, 5), S(T10, 4, 10.0)), ((6, 6), S(T10, 5, 12.0))]
Y0, LH = 10, 24
bars = []
for k, ((a, b), t) in enumerate(cues10):
    y = Y0 + 44 + a * LH - 17
    hgt = (b - a + 1) * LH - 3
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="5" fill="{MID}" opacity=".9"/>'
    rect = f'<g class="out" style="--d:{(cues10[k + 1][1] if k < len(cues10) - 1 else S(T10, 6, 15.0)) - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
code_h = len(CODE) * LH + 36
t_short = S(T10, 6, 15.0)
t_whole = S(T10, 7, 18.0)
figs["Code"] = "\n".join([
    code_window(CODE, y0=Y0, lh=LH, fs=15, h=code_h, under=bars),
    f'<g class="up" style="--d:{t_short:.2f}s"><rect x="8" y="{Y0 + code_h + 12}" width="344" height="60" rx="10" fill="{P}"/>'
    f'<text x="22" y="{Y0 + code_h + 34}" font-size="13" fill="{MUT}">the short way</text>'
    f'<text class="code" x="22" y="{Y0 + code_h + 58}" font-size="14" fill="{LW}">len(set(nums)) != len(nums)</text></g>',
    f'<text class="fade" style="--d:{t_whole:.2f}s" x="344" y="{Y0 + code_h + 34}" text-anchor="end" font-size="13" font-weight="600" fill="{CORAL}">always builds the whole set</text>',
])

# ---------- The cost: three rungs ----------
T11 = "One pass instead of every pair."
t_p, t_s, t_o = S(T11, 1, 1.0), S(T11, 2, 5.0), S(T11, 3, 9.0)
t_zoom = Wd(T11, 3, "one", n=2, default=13.0)
t_mem = S(T11, 4, 15.0)
t_mset, t_mcopy = S(T11, 5, 17.0), S(T11, 6, 20.0)
ZW = 328 * 100000 / 1700000
co = [txt(16, 20, "every pair", 13, MUT, anchor="start", cls="fade", d=t_p),
      txt(344, 20, "5,000,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_p + 0.5),
      f'<rect class="grow" style="--d:{t_p + 0.1:.2f}s" x="16" y="26" width="328" height="12" rx="4" fill="{CORAL}"/>',
      txt(16, 62, "sort, then neighbors", 13, MUT, anchor="start", cls="fade", d=t_s),
      txt(344, 62, "1,700,000", 14, LW, anchor="end", extra=' font-weight="600"', cls="fade", d=t_s + 0.4),
      f'<rect class="grow" style="--d:{t_s + 0.1:.2f}s" x="16" y="68" width="3" height="12" rx="1.5" fill="{LW}"/>',
      txt(16, 104, "one pass with a set", 13, MUT, anchor="start", cls="fade", d=t_o),
      txt(344, 104, "100,000", 14, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t_o + 0.4),
      f'<rect class="grow" style="--d:{t_o + 0.1:.2f}s" x="16" y="110" width="3" height="12" rx="1.5" fill="{LIME}"/>',
      txt(180, 144, "zoomed in, without the pairs", 12, MUT, cls="fade", d=t_zoom),
      f'<rect class="grow" style="--d:{t_zoom + 0.1:.2f}s" x="16" y="152" width="328" height="12" rx="4" fill="{LW}"/>',
      txt(344, 182, "sort: 1,700,000", 13, LW, anchor="end", cls="fade", d=t_zoom + 0.4),
      f'<rect class="grow" style="--d:{t_zoom + 0.6:.2f}s" x="16" y="190" width="{ZW:.1f}" height="12" rx="4" fill="{LIME}"/>',
      txt(16 + ZW + 10, 201, "set: 100,000", 13, LIME, anchor="start", cls="fade", d=t_zoom + 1.0),
      f'<g class="up" style="--d:{t_mem:.2f}s"><rect x="8" y="216" width="344" height="68" rx="10" fill="{P}"/>'
      f'<text x="24" y="238" font-size="13" fill="{MUT}">extra memory</text>'
      f'<text class="fade" style="--d:{t_mset:.2f}s" x="24" y="258" font-size="14" fill="{LW}">the set: <tspan font-weight="600" fill="{CORAL}">up to 100,000 numbers</tspan></text>'
      f'<text class="fade" style="--d:{t_mcopy:.2f}s" x="24" y="277" font-size="14" fill="{LW}">a sorted copy: <tspan font-weight="600" fill="{CORAL}">100,000 numbers</tspan></text></g>']
figs["Cost"] = "\n".join(co)

# ---------- Watch out: a number is not its own twin ----------
T12 = "A number is not its own twin."
a1, a2 = S(T12, 1, 2.0), S(T12, 2, 6.0)
a3, a4 = S(T12, 3, 11.0), S(T12, 4, 13.0)
a5, a6 = S(T12, 5, 18.0), S(T12, 6, 22.0)
lf = [f'<rect x="8" y="8" width="344" height="104" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      txt(22, 30, "comparing pairs", 13, MUT, anchor="start"),
      f'<g class="fade" style="--d:{a1:.2f}s"><text class="code" x="22" y="58" font-size="14" fill="{LW}">j from i + 1</text>'
      f'<text class="code" x="344" y="58" text-anchor="end" font-size="14" font-weight="600" fill="{LIME}">right ✓</text></g>',
      f'<g class="fade" style="--d:{a2:.2f}s"><text class="code" x="22" y="84" font-size="14" fill="{LW}">j from i</text>'
      f'<text class="code" x="344" y="84" text-anchor="end" font-size="14" font-weight="600" fill="{CORAL}">5 = 5, true ✗</text></g>',
      f'<rect x="8" y="122" width="344" height="104" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      txt(22, 144, "the set", 13, MUT, anchor="start", cls="fade", d=a3),
      f'<g class="fade" style="--d:{a3:.2f}s"><text class="code" x="22" y="172" font-size="14" fill="{LW}">look, then add</text>'
      f'<text class="code" x="344" y="172" text-anchor="end" font-size="14" font-weight="600" fill="{LIME}">right ✓</text></g>',
      f'<g class="fade" style="--d:{a4:.2f}s"><text class="code" x="22" y="198" font-size="14" fill="{LW}">add, then look</text>'
      f'<text class="code" x="344" y="198" text-anchor="end" font-size="14" font-weight="600" fill="{CORAL}">5 in set, true ✗</text></g>',
      f'<g class="up" style="--d:{a5:.2f}s">' + "".join(cell(14 + i * 34, 238, 30, 30, v, "on", 15) for i, v in enumerate(DISTINCT)) + '</g>',
      f'<text class="pop" style="--d:{a5 + 0.4:.2f}s" x="228" y="258" font-size="14" font-weight="600" fill="{CORAL}">both say true ✗</text>',
      caption("Look first, then add.", a6, y=288, color=LIME)]
figs["OwnTwin"] = "\n".join(lf)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
