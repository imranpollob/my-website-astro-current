"""Generate the lc-two-sum short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-two-sum/figures.py src/components/shorts/figures/lc-two-sum
Walk timings come from the narration's word timings (public/shorts/lc-two-sum/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace_map, trace_pairs  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

NUMS, TARGET = [4, 9, 5, 2, 8, 3], 10
N = len(NUMS)

# ---------- narration timings (by sentence, so a word edit cannot shift the sync) ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-two-sum", "audio", "manifest.json")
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
ANS = [3, 4]
assert trace_map(NUMS, TARGET)[1] == ANS and trace_pairs(NUMS, TARGET)[1] == ANS
S_PAIR = ["on", "on", "on", "hit", "hit", "on"]

# ---------- Cover: the list, the target, the answer ----------
figs["Cover"] = "\n".join([
    txt(180, 40, "target = 10", 18, LIME, extra=' font-weight="600"', cls="fade", d=0.1),
    f'<g class="up" style="--d:.2s">{row(58, NUMS, S_PAIR)}</g>',
    idx_labels(122, 0.5),
    arrow_path(f"M{cxn(3):g} 134 v10 H{cxn(4):g} v-10", 0.9),
    txt(180, 178, "2 + 8 = 10 ✓", 20, LW, extra=' font-weight="600"', cls="fade", d=1.2),
    txt(180, 214, "positions", 13, MUT, cls="fade", d=1.5),
    f'<text class="pop code" style="--d:1.8s" x="180" y="254" text-anchor="middle" font-size="34" font-weight="600" fill="{LIME}">[3, 4]</text>',
])

# ---------- The problem: find the pair by hand ----------
T1 = "Find the pair, and report where it stands."
t_tgt = Wd(T1, 1, "target", default=2.0)
t_pos = Wd(T1, 3, "positions", default=6.0)
t_two = Wd(T1, 5, "Two", default=12.0)
t_eight = Wd(T1, 5, "eight", default=13.0)
t_makes = Wd(T1, 5, "makes", default=13.6)
t_ans = Wd(T1, 5, "positions", default=16.0)
t_ten = Wd(T1, 4, "ten", default=10.0)
figs["TheProblem"] = "\n".join([
    f'<g class="up" style="--d:.2s">{row(78, NUMS)}</g>',
    txt(180, 40, "the list", 13, MUT, cls="fade", d=0.3),
    txt(180, 40, "target = 10", 18, LIME, extra=' font-weight="600"', cls="fade", d=t_tgt),
    idx_labels(142, t_pos),
    txt(180, 160, "positions count from zero", 13, MUT, cls="fade", d=t_pos + 0.4),
    cell(cxn(3) - 20, 78, CW, 44, 2, "hit", 22, "fade", t_two),
    cell(cxn(4) - 20, 78, CW, 44, 8, "hit", 22, "fade", t_eight),
    arrow_path(f"M{cxn(3):g} 172 v10 H{cxn(4):g} v-10", t_makes),
    txt(180, 210, "2 + 8 = 10 ✓", 20, LW, extra=' font-weight="600"', cls="fade", d=t_makes + 0.2),
    f'<text class="pop code" style="--d:{t_ans:.2f}s" x="180" y="260" text-anchor="middle" font-size="34" font-weight="600" fill="{LIME}">[3, 4]</text>',
])
# the "the list" label and the target label share a spot: hide the first when the second arrives
figs["TheProblem"] = figs["TheProblem"].replace(
    txt(180, 40, "the list", 13, MUT, cls="fade", d=0.3),
    f'<g class="out" style="--d:{t_tgt - 0.05:.2f}s">' + txt(180, 40, "the list", 13, MUT, cls="fade", d=0.3) + "</g>")

# ---------- The rules ----------
T2 = "Up to ten thousand numbers, and one answer."
rules = [("up to 10,000 numbers", "every pair is about 50 million sums", S(T2, 1, 2.5)),
         ("negative, up to a billion", "too spread out to count each value", S(T2, 2, 8.5)),
         ("exactly one pair works", "stop as soon as you find it", S(T2, 3, 12.0)),
         ("one position, used once", "the lone 5 cannot pair with itself", S(T2, 4, 14.0))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 8 + k * 64
    ru.append(f'<g class="up" style="--d:{d - 0.2:.2f}s"><rect x="8" y="{y}" width="344" height="56" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 24}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 45}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("Exactly one answer, never the same position twice.", E(T2, 4, 20.0), y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: the partner each number needs ----------
T3 = "What does each number need as a partner?"
PX, PY = 58, 150  # number row, partner row
t_need4 = Wd(T3, 2, "six", default=5.0)
t_need9 = Wd(T3, 3, "one", default=9.0)
rest = spread(S(T3, 4, 11.0), E(T3, 4, 14.0) - 0.4, 4)
t_q = Wd(T3, 5, "list", default=19.0)
partner_times = {0: t_need4, 1: t_need9, 2: rest[0], 3: rest[1], 4: rest[2], 5: rest[3]}
pt = [txt(180, 34, "target = 10", 16, LIME, extra=' font-weight="600"', cls="fade", d=0.1),
      f'<g class="up" style="--d:.2s">{row(PX, NUMS)}</g>']
pt.append(txt(18, PY - 10, "needs", 13, MUT, anchor="start", cls="fade", d=t_need4))
for i, v in enumerate(NUMS):
    d = partner_times[i]
    pt.append(arrow_path(f"M{cxn(i):g} {PX + 50} V{PY - 4}", d - 0.25, MUT, 2))
    st = "hit" if v in (2, 8) else "panel"
    pt.append(cell(cxn(i) - 20, PY, CW, 44, TARGET - v, st if v in (2, 8) else "panel", 22, "pop", d))
# the pair 2 and 8 need each other
pt.append(f'<path class="draw" style="--d:{rest[1] + 0.5:.2f}s" pathLength="1" d="M{cxn(3):g} {PY + 52} v12 H{cxn(4):g} v-12" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
pt.append(txt(180, PY + 84, "2 needs 8, and 8 needs 2", 13, LIME, cls="fade", d=rest[1] + 0.8))
pt.append(caption("Is the partner in the list?", t_q, y=272))
figs["Partners"] = "\n".join(pt)

# ---------- The obvious way: every pair ----------
T4 = "Add up every pair, until one works."
ev_p, _ = trace_pairs(NUMS, TARGET)
assert len(ev_p) == 13
GX0, PITCH, CWd, RH, RPITCH, GY0 = 71, 52, 48, 30, 34, 58
t_row0 = spread(S(T4, 1, 2.0) + 0.2, S(T4, 2, 5.0) - 0.5, 5)
t_row1 = spread(S(T4, 2, 5.0) + 0.2, S(T4, 3, 8.0) - 0.4, 4)
t_13 = Wd(T4, 5, "thirteenth", default=18.0)
t_rest = spread(S(T4, 3, 8.0) + 0.5, t_13 - 1.0, 3)
times = t_row0 + t_row1 + t_rest + [t_13]
assert len(times) == 13
pw = [txt(33 + 15, GY0 - 36, "+", 16, MUT, cls="fade", d=0.1)]
for j in range(1, N):
    pw.append(cell(GX0 + (j - 1) * PITCH, GY0 - 44, CWd, 26, NUMS[j], "on", 15, "fade", 0.2))
for i in range(N - 1):
    pw.append(cell(33, GY0 + i * RPITCH, 30, RH, NUMS[i], "on", 15, "fade", 0.2))
for k, (i, j, s) in enumerate(ev_p):
    x, y = GX0 + (j - 1) * PITCH, GY0 + i * RPITCH
    if s == TARGET:
        pw.append(f'<g class="pop" style="--d:{times[k]:.2f}s">{cell(x, y, CWd, RH, s, "hit", 15)}</g>')
    else:
        pw.append(cell(x, y, CWd, RH, s, "panel", 15, "fade", times[k]))
for i, j in [(3, 5), (4, 5)]:  # never reached
    x, y = GX0 + (j - 1) * PITCH, GY0 + i * RPITCH
    pw.append(f'<rect class="fade" style="--d:{times[-1] + 0.4:.2f}s" x="{x}" y="{y}" width="{CWd}" height="{RH}" rx="6" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
pw.append(swap_text(180, 252, [f"{k + 1} of 15 pairs checked" for k in range(13)], times, fs=15, fill=MUT, code=False,
                    fills=[MUT] * 12 + [LIME]))
pw.append(caption("Found on pair 13. Worst case: all 15.", times[-1] + 1.2, y=284))
figs["PairsWay"] = "\n".join(pw)

# ---------- The cost of every pair: the same scan, again and again ----------
T5 = "Every number rescans the list for its partner."
SQ, SG = 28, 5
SX0 = 168
scan_rows = [(0, S(T5, 2, 5.0)), (1, S(T5, 3, 9.0)), (2, S(T5, 4, 12.0)), (3, S(T5, 4, 12.0) + 1.6)]
pc = []
for k, t in scan_rows:
    y = 20 + k * 40
    need = TARGET - NUMS[k]
    pc.append(f'<g class="fade" style="--d:{t - 0.2:.2f}s">'
              f'<text x="14" y="{y + 19}" font-size="15" font-weight="600" fill="{LW}">{NUMS[k]} needs {need}</text></g>')
    for i, v in enumerate(NUMS):
        pc.append(cell(SX0 + i * (SQ + SG) - 18, y, SQ, SQ, v, "off" if i <= k else "on", 14, "fade", t - 0.2))
    a, b = SX0 + (k + 1) * (SQ + SG) - 18, SX0 + (N - 1) * (SQ + SG) + SQ - 18
    pc.append(arrow_path(f"M{a:g} {y + SQ + 5} H{b:g}", t, LIME, 2.5))
    pc.append(f'<text class="pop" style="--d:{t + 0.9:.2f}s" x="{b + 12:g}" y="{y + 20}" text-anchor="middle" font-size="18" font-weight="600" fill="{CORAL}">✗</text>')
t_bar = Wd(T5, 5, "fifty", default=17.0)
pc += [txt(16, 196, "pairs to check, n = 10,000", 13, MUT, anchor="start", cls="fade", d=S(T5, 5, 16.0)),
       f'<rect class="grow" style="--d:{S(T5, 5, 16.0) + 0.1:.2f}s" x="16" y="202" width="328" height="16" rx="4" fill="{CORAL}"/>',
       txt(344, 236, "about 50,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_bar),
       txt(16, 236, "the list itself", 13, MUT, anchor="start", cls="fade", d=t_bar + 0.5),
       f'<rect class="grow" style="--d:{t_bar + 0.6:.2f}s" x="16" y="244" width="3" height="16" rx="1.5" fill="{LIME}"/>',
       txt(28, 257, "10,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_bar + 0.8),
       caption("Bars drawn to scale.", t_bar + 1.8, y=284, color=MUT)]
figs["PairsCost"] = "\n".join(pc)

# ---------- The key idea: a hash map, number to position ----------
T6 = "Remember each number as you pass it."
t_map = S(T6, 1, 2.5)
t_look = Wd(T6, 4, "Look", default=12.0)
t_store = Wd(T6, 4, "store", default=14.0)
t_sorted = S(T6, 5, 16.0)
t_scr = S(T6, 6, 21.0)
chips_t = spread(Wd(T6, 1, "number", 2, default=4.0), E(T6, 1, 7.0) - 0.3, 3)
CHX = [30, 134, 238]
ki = [f'<g class="up" style="--d:.2s">{row(24, NUMS, h=40)}</g>',
      f'<g class="fade" style="--d:{t_map:.2f}s"><rect x="24" y="118" width="312" height="96" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>'
      f'<text x="40" y="142" font-size="14" font-weight="600" fill="{LIME}">hash map</text>'
      f'<text x="320" y="142" text-anchor="end" font-size="13" fill="{MUT}">number → position</text></g>']
for (v, p), cx, t in zip([(4, 0), (9, 1), (5, 2)], CHX, chips_t):
    ki.append(cell(cx, 160, 92, 36, f"{v} → {p}", "on", 16, "pop", t))
ki += [arrow_path("M96 70 V108", t_store, LIME), txt(104, 92, "store", 13, LIME, anchor="start", cls="fade", d=t_store + 0.3),
       arrow_path("M264 108 V70", t_look, LIME), txt(256, 92, "look up 10 − x", 13, LIME, anchor="end", cls="fade", d=t_look + 0.3),
       f'<g class="fade" style="--d:{t_sorted:.2f}s"><rect x="24" y="230" width="312" height="32" rx="9" fill="{P}"/></g>',
       swap_text(180, 251, ["sorted list: Two Pointers, Part 1", "unsorted: sorting loses the positions"],
                 [t_sorted, t_scr], fs=14, code=False, fills=[MUT, CORAL]),
       caption("A map from number to position.", E(T6, 4, 15.0) + 0.3, y=284)]
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: the later number finds the earlier one ----------
T7 = "Every pair is caught by its later number."
RY = 62
t_chips = spread(S(T7, 1, 2.5) + 0.8, E(T7, 1, 6.0) - 0.2, 4)
t_arrive = S(T7, 2, 7.0)
t_find = Wd(T7, 3, "lookup", default=13.0)
t_first = S(T7, 4, 17.0)
wi = [f'<g class="up" style="--d:.2s">{row(RY, NUMS)}</g>', idx_labels(RY + 62, 0.4)]
wi.append(txt(18, 146, "in the map when 8 arrives", 13, MUT, anchor="start", cls="fade", d=t_chips[0]))
for i in range(4):
    wi.append(cell(cxn(i) - 20, 154, CW, 26, f"{NUMS[i]}:{i}", "panel", 13, "fade", t_chips[i]))
wi.append(f'<g class="pop" style="--d:{t_arrive:.2f}s">{ptr_down(cxn(4), RY - 6, "8 arrives")}</g>')
wi.append(arrow_path(f"M{cxn(4):g} {RY + 66} V204 H{cxn(3):g} V186", t_find, LIME, 3))
wi.append(txt((cxn(3) + cxn(4)) / 2, 226, "needs 2: found ✓", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_find + 0.5))
wi.append(f'<g class="up" style="--d:{t_first:.2f}s"><rect x="24" y="238" width="312" height="30" rx="9" fill="{P}"/>'
          f'<text x="180" y="258" text-anchor="middle" font-size="14" fill="{LW}">1 look up the partner, 2 then store</text></g>')
figs["WhyItWorks"] = "\n".join(wi)

# ---------- The walk: the map fills ----------
T8 = "The map fills as we go."
evs, ans8 = trace_map(NUMS, TARGET)
assert ans8 == ANS and len(evs) == 5
WY = 50
CHW, CHG, CHY = 60, 6, 204
chx = lambda m: 18 + m * (CHW + CHG)
x0 = x0_for(N)
lookup_t = [S(T8, 1 + 2 * k, 3.0 + 4 * k) for k in range(5)]
store_t = [Wd(T8, 2 + 2 * k, "store", default=lookup_t[k] + 2.0) for k in range(4)]
t_found = S(T8, 10, 20.0)
t_done = S(T8, 12, 24.0)
wk = [f'<g class="up" style="--d:.2s">{row(WY, NUMS)}</g>', idx_labels(WY + 62, 0.5)]
# stored numbers dim once they are in the map
for k in range(4):
    wk.append(cell(x0 + k * STEP, WY, CW, 44, NUMS[k], "off", 22, "fade", store_t[k] + 0.3))
# the ring on the current number
for k in range(5):
    ring = (f'<rect class="fade" style="--d:{lookup_t[k] - 0.1:.2f}s" x="{x0 + k * STEP - 4}" y="{WY - 4}" width="{CW + 8}" height="52" rx="9" '
            f'fill="none" stroke="{LIME}" stroke-width="3"/>')
    if k < 4:
        ring = f'<g class="out" style="--d:{lookup_t[k + 1] - 0.15:.2f}s">{ring}</g>'
    wk.append(ring)
wk.append(cell(x0 + 3 * STEP, WY, CW, 44, NUMS[3], "hit", 22, "fade", t_found))
wk.append(cell(x0 + 4 * STEP, WY, CW, 44, NUMS[4], "hit", 22, "fade", t_found))
# the pointer
wk.append(walk(ptr_down(cxn(4), WY - 6, "x"), [(lookup_t[k] - 0.4, -STEP) for k in range(1, 5)]))
# the map
wk.append(f'<rect x="8" y="162" width="344" height="100" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
wk.append(txt(20, 186, "seen: number → position", 13, MUT, anchor="start"))
for m in range(5):
    wk.append(f'<rect x="{chx(m)}" y="{CHY}" width="{CHW}" height="36" rx="6" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 3"/>')
    if m < 4:
        wk.append(cell(chx(m), CHY, CHW, 36, f"{NUMS[m]}→{m}", "on", 15, "pop", store_t[m] + 0.45))
wk.append(f'<g class="fade" style="--d:{t_found:.2f}s">{cell(chx(3), CHY, CHW, 36, "2→3", "hit", 15)}</g>')
# the status line
wk.append(f'<rect x="20" y="120" width="320" height="34" rx="10" fill="{P}"/>')
st_v, st_t, st_f = [], [], []
for k in range(4):
    x, need = NUMS[k], TARGET - NUMS[k]
    st_v += [f"{x} needs {need}", f"not in the map: store {x} → {k}"]
    st_t += [lookup_t[k], store_t[k] - 0.1]
    st_f += [LW, MUT]
st_v += ["8 needs 2", "the map has 2 at 3 ✓", "positions 3 and 4"]
st_t += [lookup_t[4], t_found, t_done]
st_f += [LW, LIME, LIME]
wk.append(swap_text(180, 143, st_v, st_t, fs=15, fills=st_f, code=False))
wk.append(caption("Answer: [3, 4]. The last number is never read.", t_done + 0.8, y=284))
figs["Walk"] = "\n".join(wk)

# ---------- The code: must match solution.two_sum line for line ----------
CODE = [
    (0, [("def ", K), ("two_sum(nums, target):", W)]),
    (1, [("seen = {}", W)]),
    (1, [("for ", K), ("i, x ", W), ("in ", K), ("enumerate(nums):", W)]),
    (2, [("need = target - x", W)]),
    (2, [("if ", K), ("need ", W), ("in ", K), ("seen:", W)]),
    (3, [("return ", K), ("[seen[need], i]", LIME)]),
    (2, [("seen[x] = i", LIME)]),
]
T9 = "One loop, one map."
cues9 = [((1, 1), S(T9, 1, 2.0)), ((2, 3), S(T9, 2, 5.0)), ((4, 5), S(T9, 3, 10.0)), ((6, 6), S(T9, 4, 16.0))]
Y0, LH = 10, 28
bars = []
for k, ((a, b), t) in enumerate(cues9):
    y = Y0 + 44 + a * LH - 19
    hgt = (b - a + 1) * LH - 3
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="5" fill="{MID}" opacity=".9"/>'
    if k < len(cues9) - 1:
        rect = f'<g class="out" style="--d:{cues9[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = "\n".join([code_window(CODE, y0=Y0, lh=LH, fs=15, h=len(CODE) * LH + 38, under=bars),
                          caption("Look first, then store.", E(T9, 4, 20.0) + 0.2, y=270)])

# ---------- The cost: old against new ----------
T10 = "One pass instead of every pair."
c_one = Wd(T10, 2, "most", default=7.0)
c_pairs = Wd(T10, 2, "fifty", default=11.0)
c_mem = S(T10, 3, 14.0)
c_entries = S(T10, 4, 16.0)
figs["Cost"] = "\n".join([
    txt(180, 26, "a list of 10,000 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 56, "every pair", 13, MUT, anchor="start", cls="fade", d=S(T10, 2, 6.0)),
    f'<rect class="grow" style="--d:{S(T10, 2, 6.0) + 0.1:.2f}s" x="16" y="62" width="328" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 104, "about 50,000,000 sums", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_pairs),
    txt(16, 134, "one pass with a map", 13, MUT, anchor="start", cls="fade", d=c_one),
    f'<rect class="grow" style="--d:{c_one + 0.1:.2f}s" x="16" y="140" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 157, "at most 10,000 steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_one + 0.4),
    f'<g class="up" style="--d:{c_mem:.2f}s"><rect x="8" y="184" width="344" height="76" rx="10" fill="{P}"/>'
    f'<text x="24" y="208" font-size="13" fill="{MUT}">extra memory</text>'
    f'<text x="24" y="232" font-size="15" fill="{LW}">every pair: <tspan font-weight="600" fill="{LIME}">none</tspan></text>'
    f'<text class="fade" style="--d:{c_entries:.2f}s" x="24" y="251" font-size="15" fill="{LW}">the map: <tspan font-weight="600" fill="{CORAL}">up to 10,000 entries</tspan></text></g>',
    caption("Bars drawn to scale.", E(T10, 4, 20.0) + 0.2, y=284, color=MUT),
])

# ---------- Watch out: store before looking up ----------
T11 = "Look first, then store."
a1, a2, a3 = S(T11, 1, 2.0), Wd(T11, 2, "needs", default=6.0), Wd(T11, 2, "returns", default=10.0)
t_44 = S(T11, 3, 12.0)
t_fix = S(T11, 4, 17.0)
def box(x, y, w, h, line1, line2=None, fill=LW, ink=G):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}"/>'
    if line2:
        s += (f'<text x="{x + w / 2:g}" y="{y + 17}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{ink}">{esc(line1)}</text>'
              f'<text x="{x + w / 2:g}" y="{y + 34}" text-anchor="middle" class="code" font-size="14" fill="{ink}">{esc(line2)}</text>')
    else:
        s += f'<text x="{x + w / 2:g}" y="{y + h / 2 + 5:g}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{ink}">{esc(line1)}</text>'
    return s
def arr(x, y, t):
    return f'<text class="fade" style="--d:{t:.2f}s" x="{x}" y="{y}" text-anchor="middle" font-size="18" fill="{MUT}">→</text>'
lf = [f'<rect x="8" y="8" width="344" height="100" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>',
      txt(22, 30, "store first (the bug)", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=a1),
      f'<g class="up" style="--d:{a1:.2f}s">{box(20, 46, 100, 46, "store", "5 → 2")}</g>',
      arr(131, 74, a2),
      f'<g class="up" style="--d:{a2:.2f}s">{box(142, 46, 100, 46, "5 needs 5", "finds itself")}</g>',
      arr(253, 74, a3),
      f'<g class="pop" style="--d:{a3:.2f}s">{box(264, 46, 76, 46, "[2, 2]", "✗", CORAL, INK)}</g>',
      f'<rect x="8" y="118" width="344" height="100" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>',
      txt(22, 140, "look first (right)", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_fix),
      f'<g class="up" style="--d:{t_fix:.2f}s">{box(20, 156, 100, 46, "5 needs 5", "not in map")}</g>',
      arr(131, 184, t_fix + 0.8),
      f'<g class="up" style="--d:{t_fix + 0.8:.2f}s">{box(142, 156, 100, 46, "store", "5 → 2")}</g>',
      arr(253, 184, t_fix + 1.6),
      f'<g class="pop" style="--d:{t_fix + 1.6:.2f}s">{box(264, 156, 76, 46, "goes on", "✓", LIME, G)}</g>',
      f'<g class="fade" style="--d:{t_44:.2f}s"><rect x="8" y="228" width="344" height="34" rx="9" fill="{P}"/>'
      f'<text x="20" y="250" font-size="14" fill="{MUT}">4 and 4, target 8:</text>'
      f'<text x="150" y="250" class="code" font-size="14" font-weight="600" fill="{CORAL}">bug [0, 0]</text>'
      f'<text x="344" y="250" text-anchor="end" class="code" font-size="14" font-weight="600" fill="{LIME}">right [0, 1]</text></g>',
      caption("Look up the partner, then store the number.", E(T11, 4, 20.0) + 0.3, y=286)]
figs["LookFirst"] = "\n".join(lf)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
