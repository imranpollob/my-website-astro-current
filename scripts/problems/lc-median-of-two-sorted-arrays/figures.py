"""Generate the lc-median-of-two-sorted-arrays short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-median-of-two-sorted-arrays/figures.py src/components/shorts/figures/lc-median-of-two-sorted-arrays
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
First list: solid cells. Second list: outlined cells.
"""
import inspect, json, os, re, sys
from math import inf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import trace_cut, trace_merge  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "lc-median-of-two-sorted-arrays"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

A, B = [3, 8, 14, 23, 31], [5, 10, 12, 17, 19, 26, 40]      # main example
SA, SB, SB6 = [6, 13], [2, 9, 20], [2, 9, 20, 24]           # small examples
EA, EB = [7, 11], [15, 18, 22, 30]                          # the cut reaches the end
LA, LB = [3, 9, 16, 22, 34], [27]                           # the wrong list is cut
assert solution.median(A, B) == 15.5 and solution.median(SA, SB) == 9 and solution.median(SA, SB6) == 11
assert solution.median(EA, EB) == 16.5 and solution.median(LA, LB) == 19 and solution.median_bug(LA, LB) == 24.5

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []

def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def at(title, phrase, n=1):
    """Start time of the n-th spoken occurrence of phrase in the body of the card with this title."""
    if not MAN:
        return 1.0
    for c in MAN:
        if c["text"].startswith(title):
            toks = [norm(t) for t in c["text"].split()]
            assert len(toks) == len(c["words"]), title
            want = [norm(t) for t in phrase.split()]
            hits = [c["words"][i][0] for i in range(len(title.split()), len(toks)) if toks[i:i + len(want)] == want]
            return hits[n - 1]
    raise KeyError((title, phrase, n))

# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="a", fs=16, cls="", d=None):
    """a: first list (solid). b: second list (outlined). off, hit, bad: overlays."""
    fill, ink, stroke = {"a": (LW, G, LW), "b": (P, LW, LW), "off": (MID, MUT, MID), "hit": (LIME, G, LIME),
                         "bad": (CORAL, INK, CORAL), "slot": (P, P, MID)}[state]
    at_ = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    mark = "" if v == "" else (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
                               f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return (f'<g{at_}><rect x="{x + 0.75:g}" y="{y + 0.75:g}" width="{w - 1.5:g}" height="{h - 1.5:g}" rx="6" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>{mark}</g>')

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=False, code=False):
    c = " ".join(filter(None, [cls, "code" if code else ""]))
    a = (f' class="{c}"' if c else "") + (f' style="--d:{d:.2f}s"' if cls else "") + (' font-weight="600"' if bold else "")
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}">{esc(s)}</text>'

def caption(text, d, y=282, color=LIME):
    return txt(180, y, text, 15, color, cls="fade", d=d, bold=True)

def move(inner, hops):
    """Nest move layers. hops: (delay, dx, dy) in time order; each is the offset undone at that time."""
    for d, dx, dy in hops[::-1]:
        inner = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{inner}</g>'
    return inner

def out(inner, d):
    return f'<g class="out" style="--d:{d:.2f}s">{inner}</g>'

def fade(inner, d):
    return f'<g class="fade" style="--d:{d:.2f}s">{inner}</g>'

def swap_text(x, y, values, times, fs=26, fills=None, fill=LW, anchor="middle", code=True):
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        el = txt(x, y, v, fs, fills[k] if fills else fill, anchor=anchor, cls="fade", d=t, bold=True, code=code)
        parts.append(el if k == len(values) - 1 else out(el, times[k + 1] - 0.25))
    return "\n".join(parts)

def ring(x, y, w, h, color=LIME, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6:g}" height="{h + 6:g}" rx="9" fill="none" stroke="{color}" stroke-width="{sw}"/>'

def line(x1, y1, x2, y2, color, d, sw=3):
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>')

def bracket(x1, x2, y, color, d, label, up=False, fs=14):
    t, ly = (y + 8, y - 8) if up else (y - 8, y + 18)
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {t} V{y} H{x2:g} V{t}" fill="none" '
            f'stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
            + txt((x1 + x2) / 2, ly, label, fs, color, cls="fade", d=d + 0.2, bold=True))

def panel(y, h, d, x=8, w=344):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=()):
    h = h or (len(lines) * lh + 34)
    o = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
         f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    o += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        o.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{20 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(o)

figs = {}

def srow(vals, y, x0, step, w, h, kind, fs=16):
    return "\n".join(cell(x0 + i * step, y, w, h, v, kind, fs) for i, v in enumerate(vals))

def slots(n, y, x0, step, w, h):
    return "\n".join(cell(x0 + i * step, y, w, h, "", "slot") for i in range(n))

def up(inner, d):
    return f'<g class="up" style="--d:{d:.2f}s">{inner}</g>'

def pop(inner, d):
    return f'<g class="pop" style="--d:{d:.2f}s">{inner}</g>'

# ---------- Cover ----------
figs["Cover"] = "\n".join([
    txt(73, 30, "first list", 13, MUT, anchor="start"),
    up(srow(A, 38, 73, 44, 38, 40, "a", 18), 0.2),
    txt(29, 104, "second list", 13, MUT, anchor="start"),
    up(srow(B, 112, 29, 44, 38, 40, "b", 18), 0.5),
    f'<path class="draw" style="--d:1.0s" pathLength="1" d="M180 164 V188 m-8 -8 l8 8 l8 -8" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>',
    pop(f'<rect x="80" y="200" width="200" height="58" rx="14" fill="{LIME}"/>'
        + txt(180, 238, "median: 15.5", 24, G, bold=True, code=True), 1.4),
])

# ---------- The problem: the middle number ----------
T = "The median is the middle number."
merged5 = trace_merge(SA, SB)
assert [v for _, _, v in merged5] == [2, 6, 9, 13, 20]
STP, CWD, CHT = 56, 48, 42
XA, XB, XM = 128, 100, 44
YA, YB, YM = 30, 100, 178
words = ["two six nine", "six nine thirteen", "nine thirteen", "thirteen twenty", "twenty the"]
ts = [at(T, w) for w in words]
p = [txt(XA, 22, "first list", 13, MUT, anchor="start"), txt(XB, 92, "second list", 13, MUT, anchor="start"),
     slots(2, YA, XA, STP, CWD, CHT), slots(3, YB, XB, STP, CWD, CHT), slots(5, YM, XM, STP, CWD, CHT),
     txt(XM, 170, "one sorted line", 13, MUT, anchor="start", cls="fade", d=at(T, "Put all"))]
for k, (src, i, v) in enumerate(merged5):
    sx, sy = (XA + i * STP, YA) if src == "a" else (XB + i * STP, YB)
    fx = XM + k * STP
    p.append(move(cell(fx, YM, CWD, CHT, v, src, 20), [(ts[k], sx - fx, sy - YM)]))
t_mid = at(T, "middle one")
p.append(cell(XM + 2 * STP, YM, CWD, CHT, 9, "hit", 20, "pop", t_mid))
t_side = at(T, "two numbers")
p.append(bracket(XM, XM + STP + CWD, 236, MUT, t_side, "two before"))
p.append(bracket(XM + 3 * STP, XM + 4 * STP + CWD, 236, MUT, t_side + 0.4, "two after"))
p.append(caption("median: 9", at(T, "nine is the median"), y=284))
figs["TheMiddle"] = "\n".join(p)

# ---------- The problem: an even count ----------
T = "An even count has two middle numbers."
line6 = [v for _, _, v in trace_merge(SA, SB6)]
kinds6 = [s for s, _, _ in trace_merge(SA, SB6)]
assert line6 == [2, 6, 9, 13, 20, 24]
t_add, t_now, t_no, t_take, t_avg, t_el = (at(T, x) for x in ("Add", "Now there", "no single", "Take", "average", "The median is"))
X6, S6 = 28, 52
p = [slots(6, 110, X6, S6, 44, 44)]
p += [cell(X6 + i * S6, 110, 44, 44, line6[i], kinds6[i], 19) for i in range(5)]
p.append(out(cell(X6 + 2 * S6, 110, 44, 44, 9, "hit", 19), t_now))
p.append(fade(move(cell(X6 + 5 * S6, 110, 44, 44, 24, "b", 19), [(t_now, 0, -70)]), t_add))
p.append(out(txt(X6 + 5 * S6 + 22, 32, "new", 13, LIME, cls="fade", d=t_add, bold=True), t_now))
p.append(f'<path class="draw" style="--d:{t_no:.2f}s" pathLength="1" d="M180 92 V172" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round"/>')
p.append(txt(94, 188, "three", 14, MUT, cls="fade", d=t_no + 0.3, bold=True))
p.append(txt(266, 188, "three", 14, MUT, cls="fade", d=t_no + 0.3, bold=True))
p.append(cell(X6 + 2 * S6, 110, 44, 44, 9, "hit", 19, "pop", at(T, "nine and")))
p.append(cell(X6 + 3 * S6, 110, 44, 44, 13, "hit", 19, "pop", at(T, "thirteen and")))
p.append(panel(212, 50, t_avg, x=60, w=240))
p.append(txt(160, 244, "(9 + 13) / 2 =", 19, LW, cls="fade", d=t_avg, bold=True, code=True))
p.append(txt(266, 244, "11", 22, LIME, cls="pop", d=t_el, bold=True, code=True))
figs["EvenCount"] = "\n".join(p)

# ---------- The rules ----------
T = "Up to a thousand numbers in each list."
rules = [("0 to 1,000 numbers in each list", "one may be empty, never both", at(T, "One list")),
         ("repeats and negatives are fine", "both lists are still in order", at(T, "Numbers can")),
         ("must run in about log n steps", "so no walk past every number", at(T, "And the"))]
p = []
for k, (a, b, d) in enumerate(rules):
    y = 10 + k * 84
    p.append(up(f'<rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>' + txt(24, y + 30, a, 16, LW, "start", bold=True)
                + txt(24, y + 54, "→ " + b, 14, LIME, "start"), 0.3 if k == 0 else d))
p.append(caption("n counts both lists: up to 2,000.", at(T, "log n") + 0.6, color=MUT))
figs["TheRules"] = "\n".join(p)

# ---------- shared: twelve cells flying from two rows into one line ----------
MT = trace_merge(A, B)
M12 = [v for _, _, v in MT]
assert M12 == [3, 5, 8, 10, 12, 14, 17, 19, 23, 26, 31, 40]
X12, S12, W12 = 12, 28, 26
def src_xy(src, i, ya, yb, x0=12, step=34):
    return (x0 + i * step, ya if src == "a" else yb)

# ---------- Think first: small half and big half ----------
T = "What does the median split?"
t_line, t_split, t_each, t_big, t_small = (at(T, x) for x in ("In one sorted", "splits", "six numbers", "the largest", "the smallest"))
YA, YB, YM = 28, 84, 154
p = [txt(12, 20, "first list", 13, MUT, "start"), txt(12, 76, "second list", 13, MUT, "start"),
     slots(5, YA, 12, 34, W12, 32), slots(7, YB, 12, 34, W12, 32)]
for k, (src, i, v) in enumerate(MT):
    sx, sy = src_xy(src, i, YA, YB)
    fx = X12 + k * S12
    p.append(move(cell(fx, YM, W12, 32, v, src, 14), [(t_line + 0.06 * k, sx - fx, sy - YM)]))
p.append(line(179, 144, 179, 196, LIME, t_split))
p.append(bracket(12, 176, 206, LW, t_split + 0.3, "small half: 6"))
p.append(bracket(182, 346, 206, LW, t_split + 0.6, "big half: 6"))
p.append(cell(X12 + 5 * S12, YM, W12, 32, 14, "hit", 14, "pop", t_big))
p.append(cell(X12 + 6 * S12, YM, W12, 32, 17, "hit", 14, "pop", t_small))
p.append(txt(168, 252, "largest: 14", 14, LIME, "end", cls="fade", d=t_big, bold=True))
p.append(txt(192, 252, "smallest: 17", 14, LIME, "start", cls="fade", d=t_small, bold=True))
p.append(caption("Only these two numbers matter.", t_small + 1.3))
figs["SmallBig"] = "\n".join(p)

# ---------- Think first: how many each ----------
T = "How many does each list give?"
t_one, t_two, t_q = at(T, "If the first list gives"), at(T, "two the second"), at(T, "So which")
t_first = at(T, "it always")
XR, SR, WR, HR = 40, 41, 35, 38
YA, YB = 34, 112
p = [txt(XR, 26, "first list", 13, MUT, "start"), txt(XR, 104, "second list", 13, MUT, "start"),
     srow(A, YA, XR, SR, WR, HR, "a", 17), srow(B, YB, XR, SR, WR, HR, "b", 17)]
arr = lambda y, n, d: f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{XR} {y} H{XR + n * SR - 8} m-7 -5 l7 5 l-7 5" fill="none" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>'
p += [out(arr(YA + HR + 11, 5, t_first), t_one), out(arr(YB + HR + 11, 7, t_first + 0.3), t_one)]
p.append(cell(XR, YA, WR, HR, A[0], "hit", 17, "pop", t_one))
t_five = at(T, "five")
for i in range(5):
    c = cell(XR + i * SR, YB, WR, HR, B[i], "hit", 17, "pop", t_five + 0.08 * i)
    p.append(out(c, t_two + 0.1) if i == 4 else c)
p.append(cell(XR + SR, YA, WR, HR, A[1], "hit", 17, "pop", t_two))
p.append(panel(182, 60, t_one, x=60, w=240))
p.append(swap_text(180, 220, ["1 + 5 = 6", "2 + 4 = 6"], [t_five, t_two + 0.3], fs=24))
p.append(caption("The counts always add to six. Which pair?", t_q, y=274))
figs["CountShare"] = "\n".join(p)

# ---------- The obvious way: merge everything ----------
T = "Merge both lists, then read the middle."
t3, t5, t8, t_all, t_14, t_17, t_ave = (at(T, x) for x in ("Three then", "then five", "then eight", "until all", "fourteen", "seventeen", "Their average"))
t_end = at(T, "in line") + 0.4
ts = [t3, t5, t8] + [t8 + (t_end - t8) * k / 9 for k in range(1, 10)]
YA, YB, YM = 30, 90, 162
p = [txt(12, 22, "first list", 13, MUT, "start"), txt(12, 82, "second list", 13, MUT, "start"), txt(12, 154, "new list", 13, MUT, "start"),
     slots(5, YA, 12, 34, W12, 34), slots(7, YB, 12, 34, W12, 34), slots(12, YM, X12, S12, W12, 34)]
for k, (src, i, v) in reversed(list(enumerate(MT))):   # earlier movers on top
    sx, sy = src_xy(src, i, YA, YB)
    fx = X12 + k * S12
    p.append(move(cell(fx, YM, W12, 34, v, src, 14), [(ts[k], sx - fx, sy - YM)]))
# the two front numbers being compared
fa = fb = 0
for k in range(3):
    src, i, v = MT[k]
    t_show = at(T, "Compare") if k == 0 else ts[k - 1] + 0.5
    ga = ring(12 + fa * 34, YA, W12, 34) + ring(12 + fb * 34, YB, W12, 34)
    p.append(out(fade(ga, t_show), ts[k]))
    fa, fb = fa + (src == "a"), fb + (src == "b")
p.append(txt(322, 52, "steps", 13, MUT, "end", cls="fade", d=t3))
p.append(swap_text(340, 53, [str(k + 1) for k in range(12)], ts, fs=18))
p.append(cell(X12 + 5 * S12, YM, W12, 34, 14, "hit", 14, "pop", t_14))
p.append(cell(X12 + 6 * S12, YM, W12, 34, 17, "hit", 14, "pop", t_17))
p.append(panel(218, 48, t_ave, x=50, w=260))
p.append(txt(160, 249, "(14 + 17) / 2 =", 19, LW, cls="fade", d=t_ave, bold=True, code=True))
p.append(txt(276, 249, "15.5", 20, LIME, cls="pop", d=at(T, "fifteen"), bold=True, code=True))
figs["MergeAll"] = "\n".join(p)

# ---------- Its cost ----------
T = "Twelve steps, just to read two numbers."
t_k, t_new, t_yet, t_after = (at(T, x) for x in ("that is two", "and a new", "Yet", "Everything after"))
YM = 36
p = [txt(12, 24, "built 12, read 2", 14, LW, "start", bold=True)]
p += [cell(X12 + k * S12, YM, W12, 34, v, s, 14) for k, (s, _, v) in enumerate(MT)]
p += [cell(X12 + k * S12, YM, W12, 34, M12[k], "hit", 14, "pop", t_yet + 0.2 * (k - 5)) for k in (5, 6)]
p += [cell(X12 + k * S12, YM, W12, 34, M12[k], "off", 14, "fade", t_after + 0.1 * (k - 7)) for k in range(7, 12)]
p.append(bracket(X12 + 7 * S12, X12 + 12 * S12 - 2, 84, CORAL, t_after + 0.6, "wasted steps"))
p.append(up(f'<rect x="8" y="132" width="344" height="58" rx="10" fill="{P}"/>' + txt(24, 156, "two lists of 1,000", 13, MUT, "start")
            + txt(24, 178, "2,000 steps", 18, CORAL, "start", bold=True), t_k))
p.append(up(f'<rect x="8" y="200" width="344" height="58" rx="10" fill="{P}"/>' + txt(24, 224, "extra memory", 13, MUT, "start")
            + txt(24, 246, "a new list of 2,000 numbers", 18, CORAL, "start", bold=True), t_new))
p.append(caption("The median needs just two of them.", t_after + 1.5))
figs["MergeCost"] = "\n".join(p)

# ---------- Better rung: stop at the middle ----------
T = "Stop at the middle, and keep two numbers."
t_rem, t_seven, t_14, t_17, t_stop = (at(T, x) for x in ("Remember", "After seven", "fourteen", "seventeen", "so stop"))
t0 = at(T, "Take")
ts = [t0 + 0.6 + (t_seven + 0.3 - t0 - 0.6) * k / 6 for k in range(7)]
SS, SW, SH = 40, 34, 38
YA, YB, YS = 28, 90, 176
XBEF, XNOW = 110, 216
p = [txt(12, 20, "first list", 13, MUT, "start"), txt(12, 82, "second list", 13, MUT, "start"),
     slots(3, YA, 12, SS, SW, SH), slots(4, YB, 12, SS, SW, SH),
     f'<rect x="{XBEF - 6}" y="{YS - 6}" width="{SW + 12}" height="{SH + 12}" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>',
     f'<rect x="{XNOW - 6}" y="{YS - 6}" width="{SW + 12}" height="{SH + 12}" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>',
     txt(XBEF + 17, 162, "one before", 13, MUT, cls="fade", d=t0), txt(XNOW + 17, 162, "last", 13, MUT, cls="fade", d=t0)]
for k, (src, i, v) in reversed(list(enumerate(MT))):   # earlier movers on top
    sx, sy = src_xy(src, i, YA, YB, step=SS)
    if k >= 7:                                                   # never read
        p.append(cell(sx, sy, SW, SH, v, src, 17))
        p.append(cell(sx, sy, SW, SH, v, "off", 17, "fade", t_stop))
        continue
    if k == 6:                                                   # ends as the last number
        p.append(move(cell(XNOW, YS, SW, SH, v, src, 17), [(ts[k], sx - XNOW, sy - YS)]))
        continue
    g = move(cell(XBEF, YS, SW, SH, v, src, 17), [(ts[k], sx - XNOW, sy - YS), (ts[k + 1], XNOW - XBEF, 0)])
    p.append(out(g, ts[k + 2] - 0.05) if k + 2 < 7 else g)
p.append(cell(XBEF, YS, SW, SH, 14, "hit", 17, "pop", t_14))
p.append(cell(XNOW, YS, SW, SH, 17, "hit", 17, "pop", t_17))
p.append(txt(324, 52, "steps", 13, MUT, "end", cls="fade", d=ts[0]))
p.append(swap_text(340, 53, [str(k + 1) for k in range(7)], ts, fs=18))
p.append(txt(180, 246, "dark numbers were never read", 13, MUT, cls="fade", d=t_stop + 0.3))
p.append(caption("(14 + 17) / 2 = 15.5", t_stop + 0.9, y=276))
figs["StopMiddle"] = "\n".join(p)

# ---------- Its cost ----------
T = "Less memory, but still a long walk."
t_th, t_but, t_walk, t_learn = (at(T, x) for x in ("now take", "But each", "We walk", "only to learn"))
p = [txt(180, 20, "two lists of 1,000", 14, LW, cls="fade", d=0.1, bold=True),
     txt(16, 46, "merge everything", 13, MUT, "start", cls="fade", d=0.3),
     f'<rect class="grow" style="--d:.4s" x="16" y="52" width="328" height="20" rx="5" fill="{MUT}"/>',
     txt(336, 67, "2,000 steps", 13, G, "end", cls="fade", d=1.2, bold=True),
     txt(16, 98, "stop at the middle", 13, MUT, "start", cls="fade", d=t_th),
     f'<rect class="grow" style="--d:{t_th:.2f}s" x="16" y="104" width="{328 * 1001 / 2000:.1f}" height="20" rx="5" fill="{CORAL}"/>',
     txt(188, 119, "1,001 steps", 13, CORAL, "start", cls="fade", d=t_th + 0.8, bold=True)]
XQ, SQ, WQ = 60, 41, 35
p += [cell(XQ + k * SQ, 160, WQ, 34, MT[k][2], MT[k][0], 16) for k in range(6)]
wt = [t_walk + 0.42 * k for k in range(6)]
p.append(fade(move(f'<path d="M{XQ + 5 * SQ + WQ / 2:g} 200 l-8 12 h16 z" fill="{LIME}"/>', [(wt[k], -SQ, 0) for k in range(1, 6)]), t_but))
p.append(txt(180, 150, "the small half, one step each", 13, MUT, cls="fade", d=t_but))
p.append(panel(226, 38, t_learn, x=40, w=280))
p.append(txt(180, 251, "3 from the first, 3 from the second", 14, LW, cls="fade", d=t_learn + 0.3, bold=True))
p.append(caption("A long walk, just for two counts.", t_learn + 1.4, y=286))
figs["WalkCost"] = "\n".join(p)

# ---------- the cut view: both rows slide under one fixed cut line at x = 180 ----------
class Cut:
    def __init__(self, a, b, step=33, w=30, h=34, ya=40, yb=112, fs=16):
        self.a, self.b, self.step, self.w, self.h, self.ya, self.yb, self.fs = a, b, step, w, h, ya, yb, fs
        self.g = (step - w) / 2

    def x(self, idx, k):
        """x of cell idx when k cells are left of the cut."""
        return 180 + self.g + (idx - k) * self.step

    def rows(self, final, hops=()):
        """final: (i, j) at the end. hops: (time, (i, j) before, (i, j) after)."""
        res = []
        for vals, kind, y, z in ((self.a, "a", self.ya, 0), (self.b, "b", self.yb, 1)):
            body = "\n".join(cell(self.x(t, final[z]), y, self.w, self.h, v, kind, self.fs) for t, v in enumerate(vals))
            res.append(move(body, [(t, (aft[z] - bef[z]) * self.step, 0) for t, bef, aft in hops]))
        return "\n".join(res)

    def tint(self):
        return (f'<rect x="8" y="{self.ya - 8}" width="172" height="{self.yb + self.h + 16 - self.ya}" rx="8" fill="{MID}" opacity=".7"/>')

    def line(self, d):
        return line(180, self.ya - 10, 180, self.yb + self.h + 10, LIME, d, 3)

    # centres of the four numbers beside the cut
    def diag(self, which, d, ok):
        """a: first-left against second-right. b: second-left against first-right."""
        dx = self.step / 2 if which == "a" else -self.step / 2
        return line(180 - dx, self.ya + self.h + 3, 180 + dx, self.yb - 3, LIME if ok else CORAL, d, 3.5)

    def ring4(self, spots, color=LIME):
        """spots: al, ar, bl, br."""
        o = []
        for s in spots:
            x = 180 + self.g - (self.step if s[1] == "l" else 0)
            o.append(ring(x, self.ya if s[0] == "a" else self.yb, self.w, self.h, color))
        return "".join(o)

STEPS = trace_cut(A, B)
assert [(s[2], s[3], s[8]) for s in STEPS] == [(2, 4, "right"), (4, 2, "left"), (3, 3, "fits")]

# ---------- The key idea ----------
T = "Search for a cut, not for a number."
t_c1, t_c2, t_six, t_sl = (at(T, x) for x in ("Cut the first", "Then the second", "must hold six", "Take one more"))
t_less = t_sl + 0.5                       # the second cut follows at once
c = Cut(A, B, ya=62, yb=138)
p = [fade(c.tint(), t_six), txt(94, 44, "left side", 14, LW, cls="fade", d=t_c1, bold=True), txt(266, 44, "right side", 14, LW, cls="fade", d=t_c1, bold=True)]
rows = []
for vals, kind, y, z, f, t in ((A, "a", 62, 0, 2, t_sl), (B, "b", 138, 1, 4, t_less)):
    before = 1 if z == 0 else 5
    rows.append(move("\n".join(cell(c.x(q, f), y, c.w, c.h, v, kind, 16) for q, v in enumerate(vals)), [(t, (f - before) * c.step, 0)]))
p += rows
p += [line(180, 52, 180, 106, LIME, t_c1, 3.5), line(180, 128, 180, 182, LIME, t_c2, 3.5)]
p.append(panel(206, 48, t_six, x=60, w=240))
p.append(swap_text(180, 237, ["1 + 5 = 6 on the left", "2 + 4 = 6 on the left"], [t_six, t_less + 0.3], fs=16))
p.append(caption("One choice sets both cuts.", t_less + 1.4))
figs["KeyIdea"] = "\n".join(p)

# ---------- Why it works: check four numbers ----------
T = "Four numbers tell you if a cut is right."
st6 = trace_cut(SA, SB6)
assert st6 == [(0, 2, 1, 2, 6, 13, 9, 20, "fits")]
t_three, t_every, t_in, t_six, t_nine, t_ok = (at(T, x) for x in ("three and three", "Every", "Inside", "Six is", "nine is", "This cut"))
c = Cut(SA, SB6, step=58, w=50, h=44, ya=48, yb=142, fs=20)
p = [c.tint(), txt(94, 28, "left", 14, LW, bold=True), txt(266, 28, "right", 14, LW, bold=True), c.rows((1, 2)), c.line(t_three)]
p.append(fade(c.ring4(["al", "ar", "bl", "br"]), t_every))
def le(y, d):
    return pop(f'<circle cx="180" cy="{y}" r="11" fill="{G}" stroke="{MUT}" stroke-width="1.5"/>' + txt(180, y + 5, "≤", 14, MUT, bold=True), d)
p += [le(70, t_in), le(164, t_in + 0.4)]
p += [c.diag("a", t_six, True), c.diag("b", t_nine, True)]
p.append(panel(212, 44, t_six, x=30, w=300))
p.append(txt(104, 240, "6 ≤ 20 ✓", 17, LIME, cls="fade", d=t_six + 0.2, bold=True, code=True))
p.append(txt(256, 240, "9 ≤ 13 ✓", 17, LIME, cls="fade", d=t_nine + 0.2, bold=True, code=True))
p.append(caption("Both hold, so the cut is right.", t_ok))
figs["FourCheck"] = "\n".join(p)

# ---------- the strip of cut places ----------
XP, SP, WP, HP = 51, 44, 38, 28
def place(k, y, state, cls="", d=None):
    fill, ink = {"on": (P, LW), "off": (MID, "#5d8f81"), "bad": (CORAL, INK), "hit": (LIME, G)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{XP + k * SP}" y="{y}" width="{WP}" height="{HP}" rx="14" fill="{fill}"/>'
            + txt(XP + k * SP + WP / 2, y + 19, str(k), 15, ink, bold=True, code=True) + "</g>")

# ---------- Why it works: a wrong cut drops a whole side ----------
T = "One wrong cut rules out a whole side."
t_cut, t_23, t_12, t_many, t_later, t_every, t_when = (at(T, x) for x in ("Cut the first", "Twenty three", "but twelve", "so the first", "Cutting even", "so this", "If the second"))
i4 = STEPS[1]
assert i4[4] == 23 and i4[7] == 12
c = Cut(A, B, ya=44, yb=116)
p = [c.tint(), txt(94, 26, "left", 14, LW, bold=True), txt(266, 26, "right", 14, LW, bold=True), c.rows((4, 2)), c.line(t_cut)]
p.append(fade(c.ring4(["al"], CORAL), t_23))
p.append(fade(c.ring4(["br"], CORAL), t_12))
p.append(c.diag("a", t_12 + 0.4, False))
p.append(txt(180, 184, "how many from the first list?", 13, MUT, cls="fade", d=0.4))
p += [place(k, 194, "on") for k in range(6)]
p.append(place(4, 194, "bad", "pop", t_many))
p.append(place(5, 194, "off", "fade", t_later + 0.8))
p.append(place(4, 194, "off", "fade", t_every + 0.6))
p.append(line(XP + 4 * SP + 4, 230, XP + 5 * SP + WP - 4, 230, CORAL, t_every))
p.append(swap_text(180, 256, ["23 > 12: too many from the first", "4 and 5 are out"], [t_12 + 0.6, t_every], fs=15, fills=[CORAL, LW], code=False))
p.append(caption("Too many from the second? Early ones go.", t_when, y=284))
figs["WrongSide"] = "\n".join(p)

# ---------- The walk ----------
T = "Three cuts find the middle."
W1 = (at(T, "Try the middle"), at(T, "Seventeen is bigger"), at(T, "so zero"))
W2 = (at(T, "Next try"), at(T, "Twenty three is bigger"), at(T, "so four"))
W3 = (at(T, "Only three"), at(T, "Fourteen is at"), at(T, "twelve is at"), at(T, "The cut fits"))
t_places = at(T, "There are six")
c = Cut(A, B, ya=26, yb=94)
p = [c.tint(), txt(94, 14, "left: 6", 13, LW, bold=True), txt(266, 14, "right: 6", 13, LW, bold=True)]
p.append(c.rows((3, 3), [(W2[0], (2, 4), (4, 2)), (W3[0], (4, 2), (3, 3))]))
p.append(c.line(W1[0]))
# try 1: b_left 17 > a_right 14
p.append(out(fade(c.ring4(["bl", "ar"], CORAL), W1[1]) + c.diag("b", W1[1] + 0.3, False), W2[0] - 0.3))
# try 2: a_left 23 > b_right 12
p.append(out(fade(c.ring4(["al", "br"], CORAL), W2[1]) + c.diag("a", W2[1] + 0.3, False), W3[0] - 0.3))
# try 3: both fine
p.append(fade(c.ring4(["al", "br"]), W3[1]) + c.diag("a", W3[1] + 0.3, True))
p.append(fade(c.ring4(["bl", "ar"]), W3[2]) + c.diag("b", W3[2] + 0.3, True))
YP = 160
p.append(txt(180, 153, "how many from the first list?", 13, MUT, cls="fade", d=t_places))
p.append(fade("".join(place(k, YP, "on") for k in range(6)), t_places))
def pick(k, d1, d2=None):
    r = f'<rect x="{XP + k * SP - 2}" y="{YP - 2}" width="{WP + 4}" height="{HP + 4}" rx="16" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
    return out(fade(r, d1), d2) if d2 else fade(r, d1)
p += [place(k, YP, "off", "fade", W1[2] + 0.12 * k) for k in (0, 1, 2)]
p += [place(k, YP, "off", "fade", W2[2] + 0.12 * (k - 4)) for k in (4, 5)]
p += [pick(2, W1[0], W1[2] + 0.4), pick(4, W2[0], W2[2] + 0.2), pick(3, W3[0], W3[3])]
p.append(place(3, YP, "hit", "pop", W3[3]))
PX = lambda k: XP + k * SP + WP / 2
def lh(k, name, dx):
    return f'<path d="M{PX(k) + dx:g} 192 l-6 9 h12 z" fill="{MUT}"/>' + txt(PX(k) + dx, 214, name, 13, MUT, bold=True)
p.append(fade(move(lh(3, "low", -17), [(W1[2] + 0.3, -3 * SP, 0)]), t_places))
p.append(fade(move(lh(3, "high", 17), [(W2[2] + 0.3, 2 * SP, 0)]), t_places))
p.append(panel(224, 40, t_places))
p.append(swap_text(180, 249, ["take 2 and 4", "17 > 14 ✗ take more", "take 4 and 2", "23 > 12 ✗ take fewer", "take 3 and 3", "14 ≤ 17 ✓", "14 ≤ 17 ✓ and 12 ≤ 23 ✓"],
                   [W1[0], W1[1] + 0.3, W2[0], W2[1] + 0.3, W3[0], W3[1] + 0.3, W3[2] + 0.3], fs=16, fills=[LW, CORAL, LW, CORAL, LW, LIME, LIME]))
p.append(caption("Three tries, not seven steps.", W3[3] + 0.8, y=287))
figs["Walk"] = "\n".join(p)

# ---------- Reading the answer ----------
T = "The answer sits right at the cut."
t_l, t_r, t_av, t_odd, t_its = (at(T, x) for x in ("On the left", "On the right", "Fifteen", "With an odd", "Then its"))
t_l14, t_r17 = at(T, "fourteen"), at(T, "seventeen")
c = Cut(A, B, ya=14, yb=54, h=32)
p = [c.tint(), c.rows((3, 3)), line(180, 6, 180, 94, LIME, 0.3)]
p.append(cell(c.x(2, 3), 14, 30, 32, 14, "hit", 16, "pop", t_l14))
p.append(cell(c.x(3, 3), 54, 30, 32, 17, "hit", 16, "pop", t_r17))
p.append(txt(168, 114, "largest: 14", 13, LIME, "end", cls="fade", d=t_l14, bold=True))
p.append(txt(192, 114, "smallest: 17", 13, LIME, "start", cls="fade", d=t_r17, bold=True))
p.append(txt(180, 140, "(14 + 17) / 2 = 15.5", 17, LW, cls="fade", d=t_av, bold=True, code=True))
p.append(fade(f'<path d="M20 156 H340" stroke="{MID}" stroke-width="2"/>', t_odd))
c = Cut(SA, SB, step=44, w=38, ya=172, yb=214, h=34, fs=18)
assert trace_cut(SA, SB)[0][2:4] == (1, 2)
p.append(up(c.tint() + c.rows((1, 2)), t_odd))
p.append(line(180, 164, 180, 256, LIME, t_odd + 0.4))
p.append(txt(332, 196, "5 numbers", 13, MUT, "end", cls="fade", d=t_odd))
p.append(txt(332, 236, "3 on the left", 13, MUT, "end", cls="fade", d=at(T, "one extra")))
p.append(cell(c.x(1, 2), 214, 38, 34, 9, "hit", 18, "pop", t_its))
p.append(caption("odd count: median 9", t_its + 0.8, y=282))
figs["ReadAnswer"] = "\n".join(p)

# ---------- A cut at the end ----------
T = "At the end of a list, use infinity."
est = trace_cut(EA, EB)
assert [(s[2], s[3], s[8]) for s in est] == [(1, 2, "right"), (2, 1, "fits")] and est[1][5] == inf
t_first, t_18, t_so, t_use, t_chk, t_md, t_an, t_emp = (at(T, x) for x in ("Cut the first", "Eighteen", "so the cut", "use infinity", "The check", "The middle two", "so the median", "An empty"))
c = Cut(EA, EB, step=54, w=46, h=42, ya=36, yb=122, fs=19)
p = [c.tint(), txt(94, 18, "left: 3", 13, LW, bold=True), txt(266, 18, "right: 3", 13, LW, bold=True)]
p.append(c.rows((2, 1), [(t_so, (1, 2), (2, 1))]))
p.append(c.line(t_first))
p.append(out(fade(c.ring4(["bl", "ar"], CORAL), t_18) + c.diag("b", t_18 + 0.3, False), t_so - 0.3))
xr = 180 + c.g
p.append(pop(f'<rect x="{xr}" y="36" width="46" height="42" rx="6" fill="{G}" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>'
             + txt(xr + 23, 65, "∞", 24, LIME, bold=True), t_use))
p += [c.diag("b", t_chk + 0.2, True), c.diag("a", t_chk + 0.8, True)]
p.append(panel(186, 40, t_18))
p.append(swap_text(180, 212, ["18 > 11 ✗ take more", "nothing on the right", "15 ≤ ∞ ✓ and 11 ≤ 18 ✓", "(15 + 18) / 2 = 16.5"],
                   [t_18 + 0.3, at(T, "Nothing is"), t_chk + 0.4, t_md + 0.4], fs=16, fills=[CORAL, LW, LIME, LIME]))
p += [cell(c.x(0, 1), 122, 46, 42, 15, "hit", 19, "pop", t_md), cell(c.x(1, 1), 122, 46, 42, 18, "hit", 19, "pop", t_md + 0.3)]
p.append(txt(180, 256, "empty on the right: ∞", 14, LW, cls="fade", d=t_use + 0.3, bold=True))
p.append(txt(180, 280, "empty on the left: −∞", 14, LW, cls="fade", d=t_emp, bold=True))
figs["EndOfList"] = "\n".join(p)

# ---------- The code: slices of solution.median, line for line ----------
SRC = [l[4:] for l in inspect.getsource(solution.median).splitlines()[2:]]
KW = re.compile(r"\b(if|elif|else|return|while|break)\b")
def code_lines(sl):
    res = []
    for l in sl:
        ind, text = (len(l) - len(l.lstrip())) // 4, l.strip()
        parts, pos = [], 0
        for m in KW.finditer(text):
            if m.start() > pos: parts.append((text[pos:m.start()], W))
            parts.append((m.group(0), K)); pos = m.end()
        if pos < len(text): parts.append((text[pos:], W))
        assert "".join(t for t, _ in parts) == text
        assert 20 + 16 * ind + 7.85 * len(text) <= 350, (text, 20 + 16 * ind + 7.85 * len(text))
        res.append((ind, parts))
    return res
def code_fig(sl, cues, y0, lh):
    bars = []
    for k, ((a, b), t) in enumerate(cues):
        y = y0 + 44 + a * lh - 0.72 * lh
        r = f'<rect class="fade" style="--d:{t:.2f}s" x="13" y="{y:g}" width="334" height="{(b - a + 1) * lh - 1}" rx="4" fill="{MID}"/>'
        bars.append(out(r, cues[k + 1][1] - 0.05) if k < len(cues) - 1 else r)
    return code_window(code_lines(sl), y0=y0, lh=lh, h=len(sl) * lh + 34, under=bars)
cut_at = next(i for i, l in enumerate(SRC) if l.strip() == "if a_left > b_right:")
S1, S2 = SRC[:cut_at], SRC[cut_at:]
assert len(S1) == 12 and len(S2) == 10 and S1[0] == "if len(a) > len(b):" and S2[-1].startswith("return (left")
T = "Cut both lists, then read four numbers."
figs["CodeCut"] = code_fig(S1, [((0, 1), at(T, "The shorter")), ((2, 3), at(T, "and half")), ((4, 5), at(T, "Low and")),
                                ((6, 7), at(T, "Cut the first")), ((8, 11), at(T, "Then read"))], 6, 21)
T = "Then move the cut, or answer."
figs["CodeAnswer"] = code_fig(S2, [((0, 1), at(T, "If the first")), ((2, 3), at(T, "If the second")), ((4, 5), at(T, "Otherwise")),
                                   ((6, 8), at(T, "An odd")), ((9, 9), at(T, "An even"))], 6, 23) \
    + "\n" + txt(334, 27, "still inside the loop", 12, MUT, "end", cls="fade", d=0.3)

# ---------- The cost ----------
T = "Two thousand steps become ten."
t_m, t_s, t_c, t_mem = (at(T, x) for x in ("Merging", "Stopping", "Cutting", "And it"))
bar = lambda n: 328 * n / 2000
figs["Cost"] = "\n".join([
    txt(180, 24, "two lists of 1,000 numbers", 14, LW, cls="fade", d=0.1, bold=True),
    txt(16, 54, "merge everything", 13, MUT, "start", cls="fade", d=t_m),
    f'<rect class="grow" style="--d:{t_m + 0.1:.2f}s" x="16" y="60" width="{bar(2000):.1f}" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 104, "2,000 steps", 14, CORAL, "end", cls="fade", d=t_m + 0.9, bold=True),
    txt(16, 130, "stop at the middle", 13, MUT, "start", cls="fade", d=t_s),
    f'<rect class="grow" style="--d:{t_s + 0.1:.2f}s" x="16" y="136" width="{bar(1001):.1f}" height="24" rx="5" fill="{MUT}"/>',
    txt(190, 154, "1,001 steps", 14, MUT, "start", cls="fade", d=t_s + 0.9, bold=True),
    txt(16, 196, "cut both lists", 13, MUT, "start", cls="fade", d=t_c),
    f'<rect class="grow" style="--d:{t_c + 0.1:.2f}s" x="16" y="202" width="{bar(10):.2f}" height="24" fill="{LIME}"/>',
    txt(26, 220, "at most 10 tries", 14, LIME, "start", cls="fade", d=t_c + 0.9, bold=True),
    txt(180, 254, "no new list in memory", 13, LW, cls="fade", d=t_mem),
    caption("Bars drawn to scale.", t_mem + 0.8, y=280, color=MUT),
])

# ---------- Watch out ----------
T = "Always cut the shorter list."
bst = trace_cut(LA, LB, swap=False)
assert [(s[2], s[3]) for s in bst] == [(2, 1), (4, -1)]
t_here, t_mis, t_four, t_real, t_py, t_wrong, t_nin = (at(T, x) for x in ("Here the", "Cut the long", "After four", "That is not", "Python reads", "just a wrong", "Cut the short"))
XL, SL = 50, 53
p = [txt(XL, 20, "long list", 13, MUT, "start"), srow(LA, 28, XL, SL, 46, 38, "a", 18),
     txt(XL, 88, "short list", 13, MUT, "start"), srow(LB, 96, XL, SL, 46, 38, "b", 18)]
p.append(line(XL + 4 * SL - 3.5, 20, XL + 4 * SL - 3.5, 74, CORAL, t_four))
p.append(txt(XL + 4 * SL - 3.5, 88, "4 on the left", 13, CORAL, "middle", cls="fade", d=t_four + 0.3, bold=True))
p.append(txt(118, 121, "must give 3 − 4 = −1 ✗", 16, CORAL, "start", cls="fade", d=at(T, "the short list must"), bold=True))
p.append(up(f'<rect x="8" y="150" width="344" height="58" rx="10" fill="{P}"/>' + txt(22, 174, "Python: b[-1] is the last number, 27", 14, LW, "start")
            + txt(22, 196, "no error, just a wrong answer: 24.5 ✗", 14, CORAL, "start", bold=True), t_py))
p.append(up(f'<rect x="8" y="218" width="344" height="58" rx="10" fill="{P}"/>' + txt(22, 242, "cut the short list instead", 14, LW, "start")
            + txt(22, 264, "every place works: 19 ✓", 14, LIME, "start", bold=True), t_nin))
figs["WatchOut"] = "\n".join(p)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
