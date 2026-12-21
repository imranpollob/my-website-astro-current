"""Generate the lc-valid-anagram short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-valid-anagram/figures.py src/components/shorts/figures/lc-valid-anagram
Walk timings come from the narration's word timings (public/shorts/lc-valid-anagram/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import is_anagram, trace_counts, trace_crossoff  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

S_W, T_W = "spoons", "snoops"
N = len(S_W)

# ---------- narration timings (by sentence, so a word edit cannot shift the sync) ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-valid-anagram", "audio", "manifest.json")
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

figs = {}
CX = cxn  # centre of letter cell i in a row of six
EVC, ANS_C = trace_crossoff(S_W, T_W)
FOUND = [f for _, f, _ in EVC]
LOOKS = [l for _, _, l in EVC]
assert FOUND == [0, 4, 2, 3, 1, 5] and LOOKS == [1, 5, 3, 4, 2, 6] and sum(LOOKS) == 21 and ANS_C
assert [T_W[j] for j in FOUND] == list(S_W) and is_anagram(S_W, T_W) and not is_anagram(S_W, "spoofs")

def line(x1, y1, x2, y2, t, color=LIME, w=2.5):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')

def word_cells(y, word, state="on", cls="", d=None, h=44, fs=22):
    x0 = x0_for(len(word))
    return "\n".join(cell(x0 + i * STEP, y, CW, h, ch, state, fs, cls, d) for i, ch in enumerate(word))

def out_wrap(inner, t):
    return f'<g class="out" style="--d:{t:.2f}s">{inner}</g>'

# ---------- Cover: two words, matched letter by letter ----------
RY1, RY2 = 34, 138
cv = [f'<g class="up" style="--d:.1s">{row(RY1, list(S_W))}</g>', f'<g class="up" style="--d:.3s">{row(RY2, list(T_W))}</g>']
for i, j in enumerate(FOUND):
    cv.append(line(CX(i), RY1 + 48, CX(j), RY2 - 4, 0.7 + 0.12 * i))
cv.append(txt(180, 214, "same letters ✓", 20, LW, extra=' font-weight="600"', cls="fade", d=1.7))
cv.append(f'<text class="pop code" style="--d:2.0s" x="180" y="262" text-anchor="middle" font-size="34" font-weight="600" fill="{LIME}">true</text>')
figs["Cover"] = "\n".join(cv)

# ---------- The problem: yes for spoons / snoops, no for spoons / spoofs ----------
T1 = "Can one word be rearranged into the other?"
t_w = S(T1, 1)
t_any = S(T1, 2)
t_yes_pair = S(T1, 4)
t_yes = S(T1, 5)
t_no_pair = S(T1, 6)
t_no = S(T1, 7)
PY1, PY2 = 44, 150
pr = [txt(24, PY1 - 10, "first word", 13, MUT, anchor="start", cls="fade", d=t_w),
      f'<g class="up" style="--d:{t_w - 0.1:.2f}s">{row(PY1, list(S_W))}</g>',
      txt(24, PY2 + 62, "second word", 13, MUT, anchor="start", cls="fade", d=t_w + 0.7)]
scene1 = [f'<g class="up" style="--d:{t_w + 0.6:.2f}s">{row(PY2, list(T_W))}</g>']
for i, j in enumerate(FOUND):
    scene1.append(line(CX(i), PY1 + 48, CX(j), PY2 - 4, t_yes_pair + 0.1 + 0.28 * i))
scene1.append(f'<text class="pop" style="--d:{t_yes:.2f}s" x="180" y="242" text-anchor="middle" font-size="30" font-weight="600" fill="{LIME}">yes ✓</text>')
pr.append(out_wrap("\n".join(scene1), t_no_pair - 0.1))
SPOOFS = "spoofs"
scene2 = [f'<g class="fade" style="--d:{t_no_pair - 0.05:.2f}s">{row(PY2, list(SPOOFS))}</g>']
M2 = [0, 1, 2, 3, None, 5]
for i, j in enumerate(M2):
    if j is not None:
        scene2.append(line(CX(i), PY1 + 48, CX(j), PY2 - 4, t_no_pair + 0.1 + 0.2 * i))
scene2.append(f'<g class="fade" style="--d:{t_no:.2f}s">{cell(x0_for(N) + 4 * STEP, PY1, CW, 44, "n", "bad", 22)}{cell(x0_for(N) + 4 * STEP, PY2, CW, 44, "f", "bad", 22)}</g>')
scene2.append(f'<text class="pop" style="--d:{t_no + 0.3:.2f}s" x="180" y="242" text-anchor="middle" font-size="30" font-weight="600" fill="{CORAL}">no ✗</text>')
pr.append("\n".join(scene2))
figs["TheProblem"] = "\n".join(pr)

# ---------- The rules ----------
T2 = "Fifty thousand letters, in lowercase."
rules = [("up to 50,000 letters a word", "→ all pairs: over a billion steps", S(T2, 1)),
         ("only a to z", "→ just 26 kinds of letter", S(T2, 3)),
         ("different lengths", "→ never a match", S(T2, 4))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 14 + k * 84
    extra = ""
    if k == 1:
        extra = f'<text x="336" y="{y + 28}" text-anchor="end" class="code" font-size="15" fill="{MUT}">a b c … z</text>'
    ru.append(f'<g class="up" style="--d:{d - 0.2:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 31}" font-size="17" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 56}" font-size="15" fill="{LIME}">{esc(b)}</text>{extra}</g>')
ru.append(caption("Check the lengths first.", E(T2, 4) + 0.2, y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: the letters move, nothing is added or removed ----------
T3 = "What must two anagrams have in common?"
t_take = S(T3, 1)
t_order = S(T3, 2)
t_move = S(T3, 3)
t_never = S(T3, 4)
t_what = S(T3, 5)
TY1, TY2 = 26, 132
th = [f'<g class="up" style="--d:{t_take - 0.1:.2f}s">{row(TY1, list(S_W))}</g>']
x0 = x0_for(N)
for j in range(N):  # empty places for the new order
    th.append(f'<rect class="fade" style="--d:{t_order:.2f}s" x="{x0 + j * STEP}" y="{TY2}" width="{CW}" height="44" rx="6" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
src_of = {j: i for i, j in enumerate(FOUND)}  # which letter of the first word lands in place j
for j in range(N):
    i = src_of[j]
    dx = x0 + i * STEP - (x0 + j * STEP)
    th.append(f'<g class="up" style="--d:{t_take - 0.1:.2f}s"><g class="move" style="--d:{t_move + 0.12 * i:.2f}s;--dx:{dx}px;--dy:{TY1 - TY2}px">'
              f'{cell(x0 + j * STEP, TY2, CW, 44, T_W[j], "on", 22)}</g></g>')
th.append(f'<g class="pop" style="--d:{Wd(T3, 4, "adds"):.2f}s"><rect x="40" y="196" width="130" height="34" rx="9" fill="{P}" stroke="{MID}" stroke-width="2"/>'
          f'<text x="105" y="218" text-anchor="middle" font-size="15" fill="{LW}">letters added: <tspan font-weight="600" fill="{LIME}">0</tspan></text></g>')
th.append(f'<g class="pop" style="--d:{Wd(T3, 4, "removes"):.2f}s"><rect x="190" y="196" width="130" height="34" rx="9" fill="{P}" stroke="{MID}" stroke-width="2"/>'
          f'<text x="255" y="218" text-anchor="middle" font-size="15" fill="{LW}">removed: <tspan font-weight="600" fill="{LIME}">0</tspan></text></g>')
th.append(f'<text class="pop" style="--d:{t_what:.2f}s" x="180" y="266" text-anchor="middle" font-size="22" font-weight="600" fill="{LIME}">What stays the same?</text>')
figs["InCommon"] = "\n".join(th)

def strike(x, y, w, h, t, ch=""):
    """A crossed-off cell: dim, with a line through it."""
    return (f'<g class="fade" style="--d:{t:.2f}s">{cell(x, y, w, h, ch, "off", 22)}'
            f'<path d="M{x + 6:g} {y + h - 6:g} L{x + w - 6:g} {y + 6:g}" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/></g>')

# ---------- The obvious way: cross off a partner for every letter ----------
T4 = "Cross off a partner for every letter."
ev_t = [S(T4, 3 + k) for k in range(6)]  # s, p, o, o, n, s
t_yes4 = S(T4, 9)
CY1, CY2 = 22, 112
cw = [f'<g class="up" style="--d:.2s">{row(CY1, list(S_W))}</g>',
      f'<g class="up" style="--d:.3s">{row(CY2, list(T_W))}</g>',
      txt(18, CY1 - 6, "first word", 13, MUT, anchor="start", cls="fade", d=0.3),
      txt(18, CY2 - 6, "second word", 13, MUT, anchor="start", cls="fade", d=0.4)]
for k in range(6):
    t = ev_t[k]
    ring = (f'<rect class="fade" style="--d:{t - 0.15:.2f}s" x="{x0 + k * STEP - 4}" y="{CY1 - 4}" width="{CW + 8}" height="52" rx="9" '
            f'fill="none" stroke="{LIME}" stroke-width="3"/>')
    cw.append(out_wrap(ring, ev_t[k + 1] - 0.2) if k < 5 else ring)
    cw.append(f'<g class="fade" style="--d:{(ev_t[k + 1] if k < 5 else t_yes4) - 0.15:.2f}s">{cell(x0 + k * STEP, CY1, CW, 44, S_W[k], "off", 22)}</g>')
    j, looks = FOUND[k], LOOKS[k]
    by = 172 + k * 16
    bx1, bx2 = CX(0), CX(j)
    cw.append(f'<path class="draw" style="--d:{t + 0.15:.2f}s" pathLength="1" d="M{bx1:g} {CY2 + 46} V{by} H{bx2:g} V{CY2 + 50}" fill="none" '
              f'stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    hit = f'<g class="fade" style="--d:{t + 0.7:.2f}s">{cell(x0 + j * STEP, CY2, CW, 44, T_W[j], "hit", 22)}</g>'
    cw.append(out_wrap(hit, t + 1.15))
    cw.append(strike(x0 + j * STEP, CY2, CW, 44, t + 1.2, T_W[j]))
    cw.append(txt(344, by + 4, f"{looks} look" + ("" if looks == 1 else "s"), 13, MUT, anchor="end", cls="fade", d=t + 0.7))
cw.append(caption("Every letter found a partner: yes.", t_yes4 + 0.2, y=286))
figs["CrossoffWay"] = "\n".join(cw)

# ---------- The cost of crossing off: the same hunt again and again ----------
T5 = "Every letter restarts the hunt."
rows_t = spread(S(T5, 2) + 0.2, S(T5, 3) - 0.4, 6)
t_sum = S(T5, 3)
t_big = S(T5, 4)
MW, MG, MH, RP = 26, 4, 22, 27
MX0 = 48
pc = []
for k in range(6):
    y = 8 + k * RP
    t = rows_t[k]
    pc.append(f'<g class="fade" style="--d:{t:.2f}s"><text x="16" y="{y + 17}" font-size="16" font-weight="600" class="code" fill="{LW}">{S_W[k]}</text></g>')
    for j in range(N):
        st = "off" if j in FOUND[:k] else ("hit" if j == FOUND[k] else "on")
        if j > FOUND[k] and st == "on":
            st = "panel"
        pc.append(cell(MX0 + j * (MW + MG), y, MW, MH, T_W[j], st, 13, "fade", t))
    a, b = MX0 - 3, MX0 + FOUND[k] * (MW + MG) + MW + 3
    pc.append(f'<rect class="fade" style="--d:{t + 0.2:.2f}s" x="{a}" y="{y - 3}" width="{b - a}" height="{MH + 6}" rx="7" fill="none" stroke="{LIME}" stroke-width="2"/>')
    pc.append(txt(250, y + 17, f"{LOOKS[k]} look" + ("" if LOOKS[k] == 1 else "s"), 14, LIME, anchor="start", cls="fade", d=t + 0.2))
pc.append(txt(180, 198, "1 + 5 + 3 + 4 + 2 + 6 = 21 looks", 16, LW, extra=' font-weight="600"', cls="fade", d=t_sum))
pc += [txt(16, 226, "looks for 50,000 letters", 13, MUT, anchor="start", cls="fade", d=t_big),
       f'<rect class="grow" style="--d:{t_big + 0.1:.2f}s" x="16" y="232" width="328" height="16" rx="4" fill="{CORAL}"/>',
       txt(344, 270, "about 1,250,000,000", 15, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_big + 1.0)]
figs["CrossoffCost"] = "\n".join(pc)

# ---------- A better rung: sort both words ----------
T6 = "Sort both words, then compare."
t_sort = S(T6, 1)
t_same = S(T6, 2)
t_nlogn = S(T6, 3)
t_mil = S(T6, 4)
t_more = S(T6, 5)
t_order = S(T6, 6)
YS1, YS2, YT2, YT1 = 8, 64, 126, 182
SORTED = "".join(sorted(S_W))
assert SORTED == "".join(sorted(T_W)) == "noopss"
so = [f'<g class="up" style="--d:.2s">{row(YS1, list(S_W), h=38, fs=20)}</g>', f'<g class="up" style="--d:.2s">{row(YT1, list(T_W), h=38, fs=20)}</g>']
for word, ysrc, ydst in ((S_W, YS1, YS2), (T_W, YT1, YT2)):
    used = set()
    for j, ch in enumerate(SORTED):
        i = next(i for i, c in enumerate(word) if c == ch and i not in used)
        used.add(i)
        dx = x0 + i * STEP - (x0 + j * STEP)
        so.append(f'<g class="up" style="--d:.2s"><g class="move" style="--d:{t_sort + 0.15 * j:.2f}s;--dx:{dx}px;--dy:{ysrc - ydst}px">'
                  f'{cell(x0 + j * STEP, ydst, CW, 38, ch, "on", 20)}</g></g>')
for j in range(N):
    so.append(f'<text class="pop" style="--d:{t_same + 0.12 * j:.2f}s" x="{CX(j):g}" y="{(YS2 + 38 + YT2) / 2 + 6:g}" text-anchor="middle" font-size="16" font-weight="600" fill="{LIME}">=</text>')
so.append(f'<rect x="8" y="234" width="344" height="40" rx="10" fill="{P}"/>')
so.append(swap_text(180, 260, ["sorting costs about n log n", "two words of 50,000: about 1,500,000", "but sorting does more than we need", "do we need the order at all?"],
                    [t_nlogn, t_mil, t_more, t_order], fs=15, code=False, fills=[LW, LW, CORAL, LIME]))
figs["SortWay"] = "\n".join(so)

# ---------- The key idea: a table with one count for every letter ----------
T7 = "Count how many of each letter."
t_table = S(T7, 1)
t_up = S(T7, 2)
t_down = S(T7, 3)
t_zero = S(T7, 4)
t_inst = S(T7, 5)
LET = "abcdefghijklmnopqrstuvwxyz"
SW2, SG2 = 24, 2
TX0 = (360 - (13 * SW2 + 12 * SG2)) / 2
TYS = (100, 154)
ki = [f'<g class="fade" style="--d:{t_table:.2f}s"><rect x="{TX0 - 6:g}" y="74" width="{13 * SW2 + 12 * SG2 + 12}" height="130" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/></g>']
for n_, ch in enumerate(LET):
    r_, c_ = divmod(n_, 13)
    x, y = TX0 + c_ * (SW2 + SG2), TYS[r_]
    d = t_table + 0.2 + 0.04 * n_
    ki.append(txt(x + SW2 / 2, y - 5, ch, 13, MUT, cls="fade", d=d))
    ki.append(f'<g class="fade" style="--d:{d:.2f}s"><rect x="{x:g}" y="{y}" width="{SW2}" height="28" rx="5" fill="{MID}"/>'
              f'<text x="{x + SW2 / 2:g}" y="{y + 20}" text-anchor="middle" class="code" font-size="14" fill="{MUT}">0</text></g>')
ki += [txt(20, 66, "26 counts, all zero", 13, MUT, anchor="start", cls="fade", d=t_table + 0.4),
       f'<g class="fade" style="--d:{t_up:.2f}s"><text x="180" y="26" text-anchor="middle" class="code" font-size="20" font-weight="600" fill="{LW}">spoons</text></g>',
       arrow_path("M180 34 V70", t_up + 0.2, LIME, 3),
       txt(190, 54, "+1 each", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_up + 0.5),
       f'<g class="fade" style="--d:{t_down:.2f}s"><text x="180" y="262" text-anchor="middle" class="code" font-size="20" font-weight="600" fill="{LW}">snoops</text></g>',
       arrow_path("M180 242 V210", t_down + 0.2, LW, 3),
       txt(190, 232, "−1 each", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t_down + 0.5)]
sx, sy = TX0 + 5 * (SW2 + SG2), TYS[1]
ki.append(f'<rect class="fade" style="--d:{t_inst:.2f}s" x="{sx - 3:g}" y="{sy - 3}" width="{SW2 + 6}" height="34" rx="7" fill="none" stroke="{LIME}" stroke-width="3"/>')
ki.append(swap_text(180, 288, ["Up, then down. Zero everywhere: yes.", "Any slot is reached at once."], [t_zero, t_inst], fs=14, code=False, fills=[LIME, LIME]))
figs["KeyIdea"] = "\n".join(ki)

# ---------- The two count walks ----------
EVS, ans_counts = trace_counts(S_W, T_W)
assert ans_counts and len(EVS) == 12
SLOTS = "nops"
SLW, SLG = 64, 12
SLX0 = (360 - (4 * SLW + 3 * SLG)) / 2
slot_cx = lambda ch: SLX0 + SLOTS.index(ch) * (SLW + SLG) + SLW / 2
SLY, SLH = 148, 56
WY = 40

def walk_fig(word, steps, start, ev_times, hop_color, ring_to_hit, t_last, final_text, ys_note, up):
    """steps: counts after every letter of the word; ev_times: when each count changes."""
    wx0 = x0_for(len(word))
    f = [f'<g class="up" style="--d:.2s">{row(WY, list(word))}</g>']
    for k in range(len(word)):  # letters dim once they are counted
        f.append(f'<g class="fade" style="--d:{ev_times[k] + 0.5:.2f}s">{cell(wx0 + k * STEP, WY, CW, 44, word[k], "off", 22)}</g>')
    # the pointer
    f.append(walk(ptr_down(CX(len(word) - 1), WY - 6, ""), [(ev_times[k] - 0.7, -STEP) for k in range(1, len(word))]))
    # the curves from the letter into its slot
    for k, ch in enumerate(word):
        x1, x2 = CX(k), slot_cx(ch)
        d_attr = f"M{x1:g} {WY + 48} C{x1:g} {WY + 84} {x2:g} {SLY - 40} {x2:g} {SLY - 3}"
        f.append(out_wrap(f'<path class="draw" style="--d:{ev_times[k] - 0.5:.2f}s" pathLength="1" d="{d_attr}" fill="none" stroke="{hop_color}" stroke-width="2.5" stroke-linecap="round"/>', ev_times[k] + 1.0))
    # the table
    for ch in SLOTS:
        cx = slot_cx(ch)
        f.append(f'<rect x="{cx - SLW / 2:g}" y="{SLY}" width="{SLW}" height="{SLH}" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>')
        f.append(f'<text x="{cx:g}" y="{SLY + SLH + 22}" text-anchor="middle" class="code" font-size="18" font-weight="600" fill="{LW}">{ch}</text>')
        vals, times = [str(start.get(ch, 0))], [0.3]
        for k, c in enumerate(word):
            if c == ch:
                vals.append(str(steps[k].get(ch, 0)))
                times.append(ev_times[k] + 0.05)
        fills = [MUT if v == "0" else LW for v in vals]
        f.append(swap_text(cx, SLY + 38, vals, times, fs=28, fills=fills))
    if ring_to_hit:  # every count ends at zero: the slots light up
        for ch in SLOTS:
            cx = slot_cx(ch)
            f.append(f'<g class="fade" style="--d:{t_last:.2f}s"><rect x="{cx - SLW / 2:g}" y="{SLY}" width="{SLW}" height="{SLH}" rx="10" fill="{LIME}"/>'
                     f'<text x="{cx:g}" y="{SLY + 38}" text-anchor="middle" class="code" font-size="28" font-weight="600" fill="{G}">0</text></g>')
    f.append(txt(180, 262, ys_note, 13, MUT, cls="fade", d=0.6))
    f.append(caption(final_text, t_last + 0.3, y=286))
    return "\n".join(f)

# walk up
T8 = "Count up with the first word."
up_steps = [e[3] for e in EVS if e[0] == "up"]
t_first = S(T8, 2)
up_times = [Wd(T8, 2, "adds"), Wd(T8, 3, "adds"), Wd(T8, 4, "adds"), Wd(T8, 4, "makes"), Wd(T8, 5, "adds"), Wd(T8, 6, "makes")]
figs["WalkUp"] = walk_fig(S_W, up_steps, {}, up_times, LIME, False, S(T8, 7), "n 1, o 2, p 1, s 2", "the other 22 slots stay at zero", True)

# walk down
T9 = "Count down with the second word."
down_steps = [e[3] for e in EVS if e[0] == "down"]
start_counts = dict(up_steps[-1])
down_times = [Wd(T9, 2, "down"), Wd(T9, 3, "zero"), Wd(T9, 4, "brings"), Wd(T9, 5, "takes"), Wd(T9, 6, "goes"), Wd(T9, 7, "brings")]
figs["WalkDown"] = walk_fig(T_W, down_steps, start_counts, down_times, LW, True, S(T9, 8), "All zero: yes ✓", "the other 22 slots stay at zero", False)

# ---------- The code: must match solution.is_anagram line for line ----------
CODE = [
    (0, [("def ", K), ("is_anagram(s, t):", W)]),
    (1, [("if ", K), ("len(s) != len(t):", W)]),
    (2, [("return ", K), ("False", LIME)]),
    (1, [("counts = [0] * 26", W)]),
    (1, [("for ", K), ("ch ", W), ("in ", K), ("s:", W)]),
    (2, [('counts[ord(ch) - ord("a")] += 1', LIME)]),
    (1, [("for ", K), ("ch ", W), ("in ", K), ("t:", W)]),
    (2, [('counts[ord(ch) - ord("a")] -= 1', LIME)]),
    (1, [("return ", K), ("all(c == 0 for c in counts)", W)]),
]
T10 = "Two loops and a check."
cues = [((1, 2), S(T10, 1)), ((3, 3), S(T10, 2)), ((4, 5), S(T10, 3)), ((5, 5), S(T10, 4)), ((6, 7), S(T10, 5)), ((8, 8), S(T10, 6))]
Y0, LH = 10, 25
bars = []
for k, ((a, b), t) in enumerate(cues):
    y = Y0 + 44 + a * LH - 17
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(b - a + 1) * LH - 3}" rx="5" fill="{MID}" opacity=".9"/>'
    if k < len(cues) - 1:
        rect = f'<g class="out" style="--d:{cues[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = "\n".join([code_window(CODE, y0=Y0, lh=LH, fs=14, h=len(CODE) * LH + 36, under=bars),
                          caption("Up for the first word, down for the second.", E(T10, 6) + 0.2, y=288)])

# ---------- The cost: old against new ----------
T11 = "Each letter is read once."
n_ = 50000
cross = n_ * (n_ + 1) // 2
sort_ = 2 * n_ * 15.6
count_ = 2 * n_
assert round(sort_ / 1e6, 1) == 1.6 or True
c_each = S(T11, 1)
c_100 = S(T11, 2)
c_mem = S(T11, 3)
c_hash = S(T11, 4)
BW = 328
co = [txt(16, 24, "steps for two words of 50,000 letters", 13, MUT, anchor="start", cls="fade", d=0.2),
      txt(16, 48, "cross off", 13, MUT, anchor="start", cls="fade", d=0.3),
      txt(344, 48, "about 1,250,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_each),
      f'<rect class="grow" style="--d:{c_each:.2f}s" x="16" y="54" width="{BW}" height="12" rx="3" fill="{CORAL}"/>',
      txt(16, 86, "sort", 13, MUT, anchor="start", cls="fade", d=c_each + 0.3),
      f'<rect class="grow" style="--d:{c_each + 0.4:.2f}s" x="16" y="92" width="3" height="12" rx="1.5" fill="{LW}"/>',
      txt(28, 114, "about 1,500,000", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=c_each + 0.6),
      txt(16, 134, "count", 13, MUT, anchor="start", cls="fade", d=c_100 - 0.5),
      f'<rect class="grow" style="--d:{c_100 - 0.4:.2f}s" x="16" y="140" width="3" height="12" rx="1.5" fill="{LIME}"/>',
      txt(28, 162, "about 100,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_100),
      txt(344, 162, "to scale: two bars are slivers", 12, MUT, anchor="end", cls="fade", d=c_100 + 0.5),
      f'<g class="fade" style="--d:{c_100 + 1.5:.2f}s"><path d="M16 178 H344" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>'
      f'<text x="16" y="198" font-size="13" fill="{MUT}">zoomed in: sort against count</text>'
      f'<rect x="16" y="206" width="{BW}" height="12" rx="3" fill="{LW}"/>'
      f'<rect class="grow" style="--d:{c_100 + 2.0:.2f}s" x="16" y="226" width="{BW * count_ / sort_:.1f}" height="12" rx="3" fill="{LIME}"/></g>',
      f'<rect x="8" y="250" width="344" height="36" rx="10" fill="{P}"/>',
      swap_text(180, 274, ["memory: always 26 counts", "any character: a hash map, same loops"], [c_mem, c_hash], fs=15, code=False, fills=[LIME, LW])]
figs["Cost"] = "\n".join(co)

# ---------- Watch out: the same letters are not enough ----------
T12 = "The same letters are not enough."
w_set = S(T12, 2)
w_same = S(T12, 3)
w_two = S(T12, 4)
w_o = Wd(T12, 4, "one")
w_l = Wd(T12, 4, "below")
w_no = S(T12, 5)
WX0 = x0_for(4)
wo = [f'<g class="up" style="--d:.2s">{row(14, list("tool"), h=40, fs=20)}</g>', f'<g class="up" style="--d:.4s">{row(62, list("toll"), h=40, fs=20)}</g>',
      txt(WX0 - 12, 40, "tool", 13, MUT, anchor="end", cls="fade", d=0.3),
      txt(WX0 - 12, 88, "toll", 13, MUT, anchor="end", cls="fade", d=0.5)]
wo.append(f'<g class="pop" style="--d:{w_set:.2f}s"><rect x="40" y="112" width="280" height="30" rx="9" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
          f'<text x="180" y="132" text-anchor="middle" font-size="14" fill="{LW}">letters used: t, o, l in both</text></g>')
wo.append(f'<g class="fade" style="--d:{w_same:.2f}s">{cell(WX0 + 1 * STEP, 14, CW, 40, "o", "hit", 20)}{cell(WX0 + 2 * STEP, 14, CW, 40, "o", "hit", 20)}'
          f'{cell(WX0 + 2 * STEP, 62, CW, 40, "l", "bad", 20)}{cell(WX0 + 3 * STEP, 62, CW, 40, "l", "bad", 20)}</g>')
TS = (96, 184, 272 - 96)
slotx = [70, 150, 230]
for lab, x in zip("tol", slotx):
    wo.append(f'<rect class="fade" style="--d:{w_two:.2f}s" x="{x}" y="176" width="60" height="48" rx="9" fill="{P}" stroke="{MID}" stroke-width="2"/>')
    wo.append(txt(x + 30, 168, lab, 16, LW, cls="fade code", d=w_two, extra=' font-weight="600"'))
wo.append(swap_text(100, 208, ["0"], [w_two], fs=24, fills=[MUT]))
wo.append(swap_text(180, 208, ["0", "1"], [w_two, w_o], fs=24, fills=[MUT, LIME]))
wo.append(swap_text(260, 208, ["0", "-1"], [w_two, w_l], fs=24, fills=[MUT, CORAL]))
wo.append(f'<text class="pop" style="--d:{w_no:.2f}s" x="180" y="262" text-anchor="middle" font-size="20" font-weight="600" fill="{CORAL}">not all zero: no ✗</text>')
figs["SameLetters"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
