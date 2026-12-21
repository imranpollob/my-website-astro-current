"""Generate the lc-missing-number short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-missing-number/figures.py src/components/shorts/figures/lc-missing-number
Walk timings come from the narration's word timings (public/shorts/lc-missing-number/audio/manifest.json).
"""
import inspect, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import trace_scan, trace_xor  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

NUMS = [3, 0, 5, 1, 4]
N = len(NUMS)
RNG = list(range(N + 1))
MISSING = 2
assert solution.missing_number(NUMS) == MISSING

# ---------- narration timings (by sentence, so a word edit cannot shift the sync) ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-missing-number", "audio", "manifest.json")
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
    if MAN:
        raise KeyError((title, k))
    return 1.0 + 2.6 * k if default is None else default

def E(title, k, default=None):
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            return c["words"][ss[k][-1]][1]
    if MAN:
        raise KeyError((title, k))
    return 1.0 + 2.6 * k + 2.2 if default is None else default

def Wd(title, k, word, n=1, default=None):
    """Start time of the n-th occurrence of word inside sentence k."""
    c, toks = _card(title)
    if c:
        ss = _sents(toks)
        if k < len(ss):
            hits = [i for i in ss[k] if norm(toks[i]) == norm(word)]
            if len(hits) >= n:
                return c["words"][hits[n - 1]][0]
    if MAN:
        raise KeyError((title, k, word, n))
    return 1.0 + 2.6 * k + 0.7 if default is None else default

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

def x0_for(n, w=CW, gap=GAP):
    return (360 - (n * w + (n - 1) * gap)) / 2

def cxn(i, n=N, w=CW, gap=GAP):
    return x0_for(n, w, gap) + i * (w + gap) + w / 2

def lcx(i):   # centre of list cell i
    return cxn(i, N)

def rcx(v):   # centre of range cell v
    return cxn(v, N + 1)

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

def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, code=True, fills=None, weight="600"):
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)

def tri(x, y, color=LIME):
    return f'<path d="M{x:g} {y} l-8 -12 h16 z" fill="{color}"/>'

def idx_labels(y, d, xs=None):
    return "\n".join(txt(lcx(i), y, str(i), 13, MUT, cls="fade", d=d) for i in range(N))

def arrow_path(d_attr, t, color=LIME, w=3):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d_attr}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

def spread(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)] if n > 1 else [a]

def box(x, y, w, h, line1, line2=None, fill=LW, ink=G):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}"/>'
    if line2:
        s += (f'<text x="{x + w / 2:g}" y="{y + 19}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{ink}">{esc(line1)}</text>'
              f'<text x="{x + w / 2:g}" y="{y + 37}" text-anchor="middle" class="code" font-size="14" fill="{ink}">{esc(line2)}</text>')
    else:
        s += f'<text x="{x + w / 2:g}" y="{y + h / 2 + 5:g}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{ink}">{esc(line1)}</text>'
    return s

figs = {}

# ---------- Cover: an example and its answer ----------
figs["Cover"] = "\n".join([
    txt(180, 30, "the list", 14, MUT, cls="fade", d=0.1),
    f'<g class="up" style="--d:.2s">{row(40, NUMS)}</g>',
    txt(180, 122, "the range 0 to 5", 14, MUT, cls="fade", d=0.7),
    f'<g class="up" style="--d:.8s">{row(132, RNG, ["on" if v != MISSING else "bad" for v in RNG])}</g>',
    f'<text class="pop code" style="--d:1.5s" x="180" y="244" text-anchor="middle" font-size="32" font-weight="600" fill="{LW}">missing: <tspan fill="{LIME}">2</tspan></text>',
])

# ---------- The problem: check the range against the list ----------
T1 = "One number from the range is missing."
t_rng = S(T1, 2)
t_check = spread(S(T1, 4) + 0.1, E(T1, 4) - 0.2, 6)
t_two = Wd(T1, 5, "Two")
pb = [txt(180, 36, "the list", 13, MUT, cls="fade", d=0.3),
      f'<g class="up" style="--d:.2s">{row(44, NUMS)}</g>',
      txt(180, 124, "the range 0 to 5", 13, MUT, cls="fade", d=t_rng),
      f'<g class="up" style="--d:{t_rng:.2f}s">{row(132, RNG)}</g>']
for v in RNG:
    x, d = rcx(v), t_check[v]
    if v == MISSING:
        pb.append(f'<g class="out" style="--d:{t_two - 0.05:.2f}s">{txt(x, 206, "?", 22, MUT, extra=' font-weight="600"', cls="fade", d=d)}</g>')
    else:
        pb.append(f'<text class="pop" style="--d:{d:.2f}s" x="{x:g}" y="208" text-anchor="middle" font-size="22" font-weight="600" fill="{LIME}">✓</text>')
pb.append(cell(rcx(MISSING) - 20, 132, CW, 44, MISSING, "bad", 22, "fade", t_two))
pb.append(f'<text class="pop" style="--d:{t_two + 0.2:.2f}s" x="{rcx(MISSING):g}" y="208" text-anchor="middle" font-size="22" font-weight="600" fill="{CORAL}">✗</text>')
pb.append(f'<text class="pop code" style="--d:{t_two + 0.6:.2f}s" x="180" y="262" text-anchor="middle" font-size="26" font-weight="600" fill="{LW}">missing: <tspan fill="{LIME}">2</tspan></text>')
figs["TheProblem"] = "\n".join(pb)

# ---------- The rules ----------
T2 = "Up to ten thousand numbers, all different."
rules = [("up to 10,000 numbers", "a slow search is millions of looks", S(T2, 1)),
         ("all different, each from 0 to the length", "no repeats to worry about", S(T2, 2)),
         ("exactly one is missing", "so the answer always exists", S(T2, 3)),
         ("the order is not promised", "so we cannot jump to a spot", S(T2, 4))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 8 + k * 62
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="54" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 23}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 43}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("One answer, and it is always there.", E(T2, 4) + 0.3, y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: the full range with one number taken out ----------
T3 = "What if nothing were missing?"
t_full = spread(S(T3, 1) + 0.6, E(T3, 1) - 0.4, 6)
t_out = Wd(T3, 3, "taken")
t_real = S(T3, 3) + 0.2
t_q = S(T3, 4)
nm = [txt(180, 28, "if nothing were missing", 14, MUT, cls="fade", d=0.3)]
for v in RNG:
    if v == MISSING:
        nm.append(f'<g class="out" style="--d:{t_out:.2f}s">{cell(rcx(v) - 20, 38, CW, 44, v, "on", 22, "fade", t_full[v])}</g>')
    else:
        nm.append(cell(rcx(v) - 20, 38, CW, 44, v, "on", 22, "up", t_full[v]))
nm.append(f'<rect class="fade" style="--d:{t_out + 0.2:.2f}s" x="{rcx(MISSING) - 20}" y="38" width="{CW}" height="44" rx="6" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="5 4"/>')
nm.append(txt(180, 142, "the real list", 14, MUT, cls="fade", d=t_real))
nm.append(f'<g class="up" style="--d:{t_real:.2f}s">{row(152, NUMS)}</g>')
nm.append(caption("Where do the two differ?", t_q, y=246))
figs["NothingMissing"] = "\n".join(nm)

# ---------- The obvious way: scan for 0, then 1, then 2 ----------
T4 = "Look for each number, one at a time."
ev_scan, ans_scan = trace_scan(NUMS)
assert ans_scan == MISSING and [e[1] for e in ev_scan] == [2, 4, 5] and [e[2] for e in ev_scan] == [1, 3, None]
total_looks = sum(e[1] for e in ev_scan)
assert total_looks == 11
LY = 96
# look times, eleven in all
a0 = spread(S(T4, 2) + 0.2, Wd(T4, 3, "one"), 2)
c1_start = S(T4, 4) + 0.1
a1 = spread(c1_start, Wd(T4, 4, "found"), 4)
c2_start = S(T4, 5) + 0.1
a2 = spread(c2_start, Wd(T4, 6, "scanned"), 5)
look_times = a0 + a1 + a2
assert len(look_times) == total_looks
lab_times = [S(T4, 1), c1_start - 0.1, c2_start - 0.1, Wd(T4, 6, "not")]
sc = [swap_text(180, 52, ["looking for 0", "looking for 1", "looking for 2", "2 is not in the list"], lab_times, fs=22,
                fills=[LIME, LIME, LIME, CORAL], weight="600"),
      f'<g class="up" style="--d:.2s">{row(LY, NUMS)}</g>', idx_labels(LY + 66, 0.5),
      txt(180, LY + 86, "position", 13, MUT, cls="fade", d=0.5)]
for (k, looks, pos), times in zip(ev_scan, [a0, a1, a2]):
    xs = [lcx(j) for j in range(looks)]
    hops = [(times[j], xs[j - 1] - xs[j]) for j in range(1, looks)]
    ptr = f'<g class="fade" style="--d:{times[0]:.2f}s">{walk(tri(xs[-1], LY - 6), hops)}</g>'
    end = {0: c1_start - 0.1, 1: c2_start - 0.1, 2: Wd(T4, 6, "not") + 0.6}[k]
    sc.append(f'<g class="out" style="--d:{end:.2f}s">{ptr}</g>')
    if pos is not None:
        sc.append(f'<g class="out" style="--d:{end:.2f}s">{cell(lcx(pos) - 20, LY, CW, 44, k, "hit", 22, "fade", times[-1] + 0.1)}</g>')
sc.append(swap_text(180, 252, [f"looks so far: {k + 1}" for k in range(total_looks)], look_times, fs=17, fill=MUT, code=False,
                    fills=[MUT] * (total_looks - 1) + [CORAL], weight="600"))
sc.append(f'<text class="pop code" style="--d:{Wd(T4, 7, "two"):.2f}s" x="180" y="284" text-anchor="middle" font-size="22" font-weight="600" fill="{LW}">missing: <tspan fill="{LIME}">2</tspan></text>')
figs["ScanWay"] = "\n".join(sc)

# ---------- The cost of scanning: the same list, again and again ----------
T5 = "Every number rescans the same list."
SQ, SG, SX0 = 30, 6, 96
rows5 = [(0, 2, S(T5, 2) + 0.3), (1, 4, Wd(T5, 2, "one") + 0.2), (2, 5, Wd(T5, 2, "two", 2) + 0.2)]
c5 = []
t_cnt = S(T5, 1)
for k, looks, t in rows5:
    y = 12 + k * 40
    c5.append(txt(14, y + 21, f"find {k}", 15, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t - 0.1))
    for i, v in enumerate(NUMS):
        c5.append(cell(SX0 + i * (SQ + SG), y, SQ, SQ, v, "hit" if i < looks else "off", 15, "fade", t))
    c5.append(txt(SX0 + N * (SQ + SG) + 6, y + 21, f"{looks} looks", 13, CORAL if k == 2 else MUT, anchor="start",
                  extra=' font-weight="600"', cls="fade", d=t + 0.3))
t11 = Wd(T5, 3, "eleven")
t_same = S(T5, 4)
t_big = S(T5, 5)
c5 += [txt(180, 150, "2 + 4 + 5 = 11 looks", 18, LIME, extra=' font-weight="600"', cls="pop", d=t11),
       txt(180, 172, "every row starts again at the front", 13, MUT, cls="fade", d=t_same),
       txt(16, 202, "looks for 10,000 numbers", 13, MUT, anchor="start", cls="fade", d=t_big),
       f'<rect class="grow" style="--d:{t_big + 0.1:.2f}s" x="16" y="208" width="328" height="16" rx="4" fill="{CORAL}"/>',
       txt(344, 244, "up to about 50,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=Wd(T5, 5, "fifty")),
       txt(16, 266, "the list itself", 13, MUT, anchor="start", cls="fade", d=t_big + 1.2),
       f'<rect class="grow" style="--d:{t_big + 1.3:.2f}s" x="16" y="272" width="3" height="14" rx="1.5" fill="{LIME}"/>',
       txt(28, 284, "10,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_big + 1.5)]
figs["ScanCost"] = "\n".join(c5)

# ---------- A step up: write the list into a set ----------
T6 = "Write the list down first."
t_put = spread(Wd(T6, 1, "Put") + 0.3, S(T6, 2) - 0.5, N)
t_ask = spread(S(T6, 2) + 0.5, S(T6, 3) - 0.3, 2)
t_lack = Wd(T6, 3, "lacks")
t_steps = S(T6, 4)
t_mem = S(T6, 5)
sw = [f'<g class="up" style="--d:.2s">{row(12, NUMS, h=36, fs=20)}</g>',
      arrow_path("M180 54 V76", Wd(T6, 1, "Put"), LIME, 3),
      f'<rect class="fade" style="--d:{Wd(T6, 1, "set"):.2f}s" x="40" y="80" width="280" height="62" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      txt(54, 98, "set", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=Wd(T6, 1, "set"))]
for i, v in enumerate(NUMS):
    sw.append(cell(lcx(i) - 19, 104, 38, 30, v, "on", 16, "pop", t_put[i]))
sw.append(txt(180, 168, "ask the set, counting up from 0", 13, MUT, cls="fade", d=S(T6, 2)))
for v, t in zip([0, 1], t_ask):
    sw.append(cell(lcx(v) - 20 + 46, 176, CW, 36, v, "on", 18, "fade", t))
    sw.append(f'<text class="pop" style="--d:{t + 0.3:.2f}s" x="{lcx(v) + 46:g}" y="234" text-anchor="middle" font-size="20" font-weight="600" fill="{LIME}">✓</text>')
sw.append(cell(lcx(2) - 20 + 46, 176, CW, 36, 2, "on", 18, "fade", Wd(T6, 3, "first") - 0.2))
sw.append(cell(lcx(2) - 20 + 46, 176, CW, 36, 2, "bad", 18, "fade", t_lack))
sw.append(f'<text class="pop" style="--d:{t_lack + 0.2:.2f}s" x="{lcx(2) + 46:g}" y="234" text-anchor="middle" font-size="20" font-weight="600" fill="{CORAL}">✗</text>')
sw.append(txt(180, 262, "about 20,000 steps", 15, LIME, extra=' font-weight="600"', cls="fade", d=t_steps))
sw.append(txt(180, 284, "memory: all 10,000 numbers", 15, CORAL, extra=' font-weight="600"', cls="fade", d=t_mem))
figs["SetWay"] = "\n".join(sw)

# ---------- The key idea: range and list, XOR them all ----------
T7 = "Let matching numbers cancel."
t_rows = S(T7, 1)
t_xor = Wd(T7, 1, "XOR")
t_self = S(T7, 2)
t_cancel = S(T7, 3)
t_left = S(T7, 4)
t_pat = S(T7, 5)
ki = [txt(180, 18, "the full range", 13, MUT, cls="fade", d=0.2),
      f'<g class="up" style="--d:.3s">{row(26, RNG, h=40, fs=20)}</g>',
      txt(180, 92, "the list", 13, MUT, cls="fade", d=t_rows),
      f'<g class="up" style="--d:{t_rows:.2f}s">{row(100, NUMS, h=40, fs=20)}</g>',
      txt(180, 168, "XOR them all together", 15, LIME, extra=' font-weight="600"', cls="fade", d=t_xor),
      # the two 3s light up
      f'<g class="out" style="--d:{t_cancel - 0.05:.2f}s">' + cell(rcx(3) - 20, 26, CW, 40, 3, "hit", 20, "fade", t_self) + cell(lcx(0) - 20, 100, CW, 40, 3, "hit", 20, "fade", t_self) + "</g>",
      swap_text(180, 208, ["3 ^ 3 = 0", "every twin pair gives 0", "all together: 2"], [t_self + 0.4, t_cancel, t_left],
                fs=20, fills=[LW, MUT, LIME], weight="600"),
      f'<g class="up" style="--d:{t_pat:.2f}s"><rect x="40" y="226" width="280" height="54" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
      f'<text x="180" y="248" text-anchor="middle" font-size="14" fill="{MUT}">Coding Patterns, Part 13</text>'
      f'<text x="180" y="269" text-anchor="middle" font-size="16" font-weight="600" fill="{LIME}">Bitwise XOR</text></g>']
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: slide each number under its twin ----------
T8 = "Every number in the list has a twin."
TY, LY8 = 30, 132
t_slide = spread(Wd(T8, 1, "slide") + 0.4, E(T8, 1) - 0.6, N)
t_any = S(T8, 2)
t_pairs = spread(S(T8, 3) + 0.1, E(T8, 3) - 0.3, N)
t_none = Wd(T8, 4, "Two")
tw = [txt((rcx(0) + rcx(4)) / 2, 22, "positions 0 to 4", 13, MUT, cls="fade", d=0.2),
      txt(rcx(5), 22, "the length", 13, LIME, cls="fade", d=0.2),
      f'<g class="up" style="--d:.2s">{row(TY, RNG)}</g>',
      txt(8, LY8 + 27, "list", 13, MUT, anchor="start", cls="fade", d=0.4)]
for i, v in enumerate(NUMS):
    dx = lcx(i) - rcx(v)
    tw.append(f'<g class="move" style="--d:{t_slide[i]:.2f}s;--dx:{dx:g}px">{cell(rcx(v) - 20, LY8, CW, 44, v, "on", 22)}</g>')
for k, v in enumerate([v for v in RNG if v != MISSING]):
    x = rcx(v)
    tw.append(f'<g class="fade" style="--d:{t_pairs[k]:.2f}s"><path d="M{x:g} {TY + 50} V{LY8 - 6}" stroke="{MID}" stroke-width="2.5" stroke-linecap="round"/>'
              f'<text x="{x:g}" y="{(TY + 44 + LY8) / 2 + 4:g}" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{LIME}">^</text>'
              f'<text x="{x:g}" y="{LY8 + 68}" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{LW}">= 0</text></g>')
tw.append(f'<rect class="fade" style="--d:{t_any - 0.3:.2f}s" x="{rcx(MISSING) - 20}" y="{LY8}" width="{CW}" height="44" rx="6" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="5 4"/>')
tw.append(txt(180, 246, "any order gives the same result", 13, MUT, cls="fade", d=t_any))
tw.append(cell(rcx(MISSING) - 20, TY, CW, 44, MISSING, "hit", 22, "fade", t_none))
tw.append(txt(rcx(MISSING), LY8 + 90, "no twin", 13, CORAL, extra=' font-weight="600"', cls="fade", d=t_none))
tw.append(f'<text class="pop code" style="--d:{t_none + 0.4:.2f}s" x="180" y="278" text-anchor="middle" font-size="24" font-weight="600" fill="{LW}">what remains: <tspan fill="{LIME}">2</tspan></text>')
figs["Twins"] = "\n".join(tw)

# ---------- The walk: result ^= i ^ x ----------
T9 = "Update one result."
ev_x, ans_x = trace_xor(NUMS)
assert ans_x == MISSING and [e[3] for e in ev_x] == [6, 7, 0, 2, 2]
WY = 54
t_start = Wd(T9, 2, "five")
arr = [S(T9, 3 + i) + 0.05 for i in range(N)]               # pointer reaches position i
bec = [Wd(T9, 3 + i, "becomes" if i < 4 else "stays") for i in range(N)]
t_end = S(T9, 8)
# the equation line: start, then "?" on arrival and the answer on "becomes"
eq_v, eq_t, eq_f = [f"start: result = 5"], [t_start], [MUT]
for i, (idx, x, before, after) in enumerate(ev_x):
    eq_v += [f"{before} ^ {idx} ^ {x} = ?", f"{before} ^ {idx} ^ {x} = {after}"]
    eq_t += [arr[i], bec[i]]
    eq_f += [LW, LW]
# the result: decimal and three bits
res = [5] + [e[3] for e in ev_x]
res_t = [t_start] + bec
def collapse(vals, times, fills=None):
    ov, ot = [], []
    for v, t in zip(vals, times):
        if not ov or ov[-1] != v:
            ov.append(v)
            ot.append(t)
    return ov, ot
dv, dt = collapse([str(r) for r in res], res_t)
dv.append(dv[-1]); dt.append(t_end)
wk = [f'<g class="up" style="--d:.2s">{row(WY, NUMS)}</g>', idx_labels(WY + 62, 0.5), txt(180, WY + 80, "position", 13, MUT, cls="fade", d=0.5)]
hops = [(arr[i], lcx(i - 1) - lcx(i)) for i in range(1, N)]
wk.append(f'<g class="fade" style="--d:{arr[0]:.2f}s">{walk(tri(lcx(N - 1), WY - 6), hops)}</g>')
wk.append(swap_text(180, 160, eq_v, eq_t, fs=20, fills=eq_f, weight="600"))
wk.append(f'<rect x="8" y="176" width="344" height="82" rx="12" fill="{P}"/>')
wk.append(txt(24, 200, "result", 13, MUT, anchor="start", cls="fade", d=t_start))
wk.append(swap_text(96, 244, dv, dt, fs=42, fills=[LW] * (len(dv) - 1) + [LIME], weight="600"))
for b, (px, place) in enumerate([(180, 4), (222, 2), (264, 1)]):
    wk.append(txt(px + 19, 198, str(place), 12, MUT, cls="fade", d=t_start))
    wk.append(f'<rect x="{px}" y="206" width="38" height="40" rx="6" fill="{MID}"/>')
    bits = [str((r >> (2 - b)) & 1) for r in res]
    bv, bt = collapse(bits, res_t)
    bv.append(bv[-1]); bt.append(t_end)
    wk.append(swap_text(px + 19, 233, bv, bt, fs=22, fills=[LW] * (len(bv) - 1) + [LIME], weight="600"))
wk.append(f'<text class="pop code" style="--d:{Wd(T9, 8, "two"):.2f}s" x="180" y="284" text-anchor="middle" font-size="22" font-weight="600" fill="{LW}">missing: <tspan fill="{LIME}">2</tspan></text>')
figs["Walk"] = "\n".join(wk)

# ---------- The code: must match solution.missing_number line for line ----------
CODE = [
    (0, [("def ", K), ("missing_number(nums):", W)]),
    (1, [("result ", W), ("= ", W), ("len(nums)", LIME)]),
    (1, [("for ", K), ("i, x ", W), ("in ", K), ("enumerate(nums):", W)]),
    (2, [("result ^= i ^ x", LIME)]),
    (1, [("return ", K), ("result", W)]),
]
src_lines = inspect.getsource(solution.missing_number).rstrip("\n").split("\n")
shown = ["    " * ind + "".join(t for t, _ in parts) for ind, parts in CODE]
assert shown == src_lines, (shown, src_lines)
T10 = "The whole solution is one loop."
cues10 = [((1, 1), S(T10, 1)), ((2, 3), S(T10, 2)), ((4, 4), S(T10, 3)), ((0, 4), S(T10, 4))]
Y0, LH = 10, 28
bars = []
for k, ((a, b), t) in enumerate(cues10):
    y = Y0 + 44 + a * LH - 19
    hgt = (b - a + 1) * LH - 3
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="5" fill="{MID}" opacity=".9"/>'
    if k < len(cues10) - 1:
        rect = f'<g class="out" style="--d:{cues10[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = "\n".join([
    code_window(CODE, y0=Y0, lh=LH, fs=15, h=len(CODE) * LH + 38, under=bars),
    txt(180, 226, "positions give 0 to 4, the length gives 5", 14, LW, cls="fade", d=S(T10, 4)),
    caption("The matching numbers cancel.", E(T10, 4) + 0.2, y=262)])

# ---------- The cost: old against new ----------
T11 = "From fifty million looks to ten thousand steps."
c_scan, c_set, c_xor, c_sum = S(T11, 1), S(T11, 2), S(T11, 3), S(T11, 4)
figs["Cost"] = "\n".join([
    txt(180, 20, "a list of 10,000 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 44, "scan for each value", 13, MUT, anchor="start", cls="fade", d=c_scan),
    f'<rect class="grow" style="--d:{c_scan + 0.1:.2f}s" x="16" y="50" width="328" height="18" rx="5" fill="{CORAL}"/>',
    txt(344, 86, "up to about 50,000,000 looks", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=Wd(T11, 1, "fifty")),
    txt(16, 108, "a set", 13, MUT, anchor="start", cls="fade", d=c_set),
    f'<rect class="grow" style="--d:{c_set + 0.1:.2f}s" x="16" y="114" width="3" height="18" rx="1.5" fill="{LW}"/>',
    txt(28, 128, "about 20,000 steps", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=c_set + 0.4),
    txt(16, 152, "the XOR loop", 13, MUT, anchor="start", cls="fade", d=c_xor),
    f'<rect class="grow" style="--d:{c_xor + 0.1:.2f}s" x="16" y="158" width="3" height="18" rx="1.5" fill="{LIME}"/>',
    txt(28, 172, "10,000 steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_xor + 0.4),
    f'<g class="up" style="--d:{c_set + 0.5:.2f}s"><rect x="8" y="186" width="344" height="78" rx="10" fill="{P}"/>'
    f'<text x="24" y="206" font-size="13" fill="{MUT}">extra memory</text>'
    f'<text x="24" y="224" font-size="15" fill="{LW}">scan: <tspan font-weight="600" fill="{LIME}">none</tspan></text>'
    f'<text class="fade" style="--d:{Wd(T11, 2, "keeps"):.2f}s" x="24" y="242" font-size="15" fill="{LW}">set: <tspan font-weight="600" fill="{CORAL}">10,000 numbers</tspan></text>'
    f'<text class="fade" style="--d:{Wd(T11, 3, "keeps"):.2f}s" x="24" y="260" font-size="15" fill="{LW}">XOR loop: <tspan font-weight="600" fill="{LIME}">one number</tspan></text></g>',
    txt(180, 284, "a sum of 0 to n minus the list's sum costs the same", 12, MUT, cls="fade", d=c_sum),
])

# ---------- Watch out: start at the length, not zero ----------
T12 = "Start at the length, not zero."
a1, a2, a3 = S(T12, 2), Wd(T12, 2, "never"), Wd(T12, 5, "Starting")
b1, b2, b3 = S(T12, 5), S(T12, 5) + 0.8, S(T12, 5) + 1.6
t_list = Wd(T12, 3, "Take")
t_fix = Wd(T12, 6, "Starting")
a1 = S(T12, 2)
bug_t = [Wd(T12, 3, "Take"), Wd(T12, 5, "Starting"), Wd(T12, 5, "gives")]
fix_t = [t_fix - 0.2, t_fix + 0.6, Wd(T12, 6, "gives")]
def arr2(x, y, t):
    return f'<text class="fade" style="--d:{t:.2f}s" x="{x}" y="{y}" text-anchor="middle" font-size="18" fill="{MUT}">→</text>'
st = [txt(180, 26, "the list holds 0, 1, 2, so the length is 3", 14, MUT, cls="fade", d=0.3),
      f'<rect class="fade" style="--d:{a1 - 0.2:.2f}s" x="8" y="38" width="344" height="100" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>',
      txt(22, 58, "start at zero (the bug)", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=a1),
      f'<g class="up" style="--d:{a1:.2f}s">{box(20, 72, 100, 52, "start", "result = 0")}</g>',
      arr2(131, 103, bug_t[0]),
      f'<g class="up" style="--d:{bug_t[0]:.2f}s">{box(142, 72, 100, 52, "every i ^ x", "gives 0")}</g>',
      arr2(253, 103, bug_t[1]),
      f'<g class="pop" style="--d:{bug_t[1]:.2f}s">{box(264, 72, 76, 52, "gives 0", "✗", CORAL, INK)}</g>',
      f'<rect class="fade" style="--d:{fix_t[0] - 0.2:.2f}s" x="8" y="148" width="344" height="100" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>',
      txt(22, 168, "start at the length (right)", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=fix_t[0]),
      f'<g class="up" style="--d:{fix_t[0]:.2f}s">{box(20, 182, 100, 52, "start", "result = 3")}</g>',
      arr2(131, 213, fix_t[1]),
      f'<g class="up" style="--d:{fix_t[1]:.2f}s">{box(142, 182, 100, 52, "every i ^ x", "gives 0")}</g>',
      arr2(253, 213, fix_t[2]),
      f'<g class="pop" style="--d:{fix_t[2]:.2f}s">{box(264, 182, 76, 52, "gives 3", "✓", LIME, G)}</g>',
      caption("The length has no position, so start with it.", E(T12, 6) + 0.3, y=276)]
figs["StartAtLength"] = "\n".join(st)

# the bug and the fix, checked
assert solution.missing_number_bug([0, 1, 2]) == 0 and solution.missing_number([0, 1, 2]) == 3

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
