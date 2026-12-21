"""Generate the lc-find-minimum-in-rotated-sorted-array short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-find-minimum-in-rotated-sorted-array/figures.py src/components/shorts/figures/lc-find-minimum-in-rotated-sorted-array
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace_binary, trace_drop, trace_scan  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "lc-find-minimum-in-rotated-sorted-array"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

NUMS = [12, 15, 19, 23, 2, 4, 7, 9]          # main example, smallest at index 4
SORTED = sorted(NUMS)                         # [2, 4, 7, 9, 12, 15, 19, 23]
NEAR_END = [4, 7, 9, 12, 15, 19, 23, 2]       # drop at the end
NEAR_FRONT = [23, 2, 4, 7, 9, 12, 15, 19]     # drop at the front
TURN2 = [7, 9, 12, 15, 19, 23, 2, 4]
WHY2 = [19, 23, 2, 4, 7, 9, 12, 15]
IN_ORDER = [5, 8, 12, 16]
BUG = [14, 3, 6, 9]
assert NUMS == SORTED[4:] + SORTED[:4] and min(NUMS) == 2

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []

def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def at(title, word, n=1, default=None):
    """Start time of the n-th spoken occurrence of word on the card whose narration starts with title."""
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) != len(c["words"]):
                break
            hits = [c["words"][i][0] for i, t in enumerate(toks) if norm(t) == norm(word)]
            if len(hits) >= n:
                return hits[n - 1]
            break
    if default is None:
        raise KeyError((title, word, n))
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

def x0_for(n, w, gap):
    return (360 - (n * w + (n - 1) * gap)) / 2

def X(i, n=8, w=36, gap=4):
    return x0_for(n, w, gap) + i * (w + gap)

def CX(i, n=8, w=36, gap=4):
    return X(i, n, w, gap) + w / 2

STEP = 40

def row(y, vals, states=None, w=36, gap=4, h=44, fs=18, cls="", d=None):
    states = states or ["on"] * len(vals)
    n = len(vals)
    return "\n".join(cell(X(i, n, w, gap), y, w, h, v, s, fs, cls, d) for i, (v, s) in enumerate(zip(vals, states)))

def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=()):
    """lines: list of (indent_level, [(text, color), ...])."""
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
    """Wrap inner so it starts sum(dx) away and steps into place. hops: (delay, dx) in time order."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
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

def ptr_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 30}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')

def ptr_down(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 -12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y - 20}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')

def ring(x, y, w, h, color=LIME, dash=False, sw=2.5):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6:g}" height="{h + 6:g}" rx="9" fill="none" stroke="{color}" stroke-width="{sw}"{da}/>'

def panel_text(a, b, y, d, fa=LW, fb=LIME, h=56):
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 24}" font-size="14" fill="{fa}">{esc(a)}</text>'
            f'<text x="22" y="{y + 44}" font-size="14" font-weight="600" fill="{fb}">{esc(b)}</text></g>')

figs = {}
N = len(NUMS)
HIT = ["on"] * 4 + ["hit"] + ["on"] * 3     # the smallest, lit

# ---------- Cover: the rotated list and its smallest number ----------
figs["Cover"] = "\n".join([
    txt(180, 44, "a rotated list", 13, MUT, cls="fade", d=0.1),
    f'<g class="up" style="--d:.2s">{row(58, NUMS, HIT)}</g>',
    f'<g class="pop" style="--d:1.0s">{ptr_up(CX(4), 112, "smallest")}</g>',
    f'<text class="pop code" style="--d:1.5s" x="180" y="222" text-anchor="middle" font-size="30" font-weight="600" fill="{LIME}">answer: 2</text>',
])

# ---------- The problem 1: turning a sorted list ----------
T = "A sorted list gets turned around."
t_take = at(T, "Take", default=0.4)
t_fly = at(T, "Move", default=3.0)
t_cap = at(T, "no", default=9.5)
RA, RB, RH = 48, 150, 40
S_STATES = ["off"] * 3 + ["off"] + ["on"] * 4
S_STATES[0] = "hit"
parts = [txt(180, 34, "sorted", 13, MUT, cls="fade", d=t_take)]
for i, v in enumerate(SORTED):           # flying copies, drawn first so the sorted row hides them
    j = (i + 4) % 8
    dx = (i - j) * STEP
    delay = t_fly + (0.0 if i >= 4 else 0.7) + 0.08 * (i % 4)
    parts.append(f'<g class="move" style="--d:{delay:.2f}s;--dx:{dx}px;--dy:{RA - RB}px">{cell(X(j), RB, 36, RH, v, S_STATES[i], 18)}</g>')
parts.append(f'<g class="fade" style="--d:{t_take:.2f}s">{row(RA, SORTED, S_STATES, h=RH)}</g>')
parts.append(txt(180, 128, "last four go to the front", 13, MUT, cls="fade", d=t_fly))
parts.append(txt(180, 214, "rotated", 13, MUT, cls="fade", d=t_fly + 1.6))
parts.append(caption("The smallest number, 2, is no longer first.", t_cap, y=270))
figs["Turning"] = "\n".join(parts)

# ---------- The problem 2: only the rotated list is given ----------
T = "Find the smallest number."
t_only = at(T, "only", default=0.6)
t_any = at(T, "any", default=4.5)
t_ret = at(T, "Return", default=7.0)
t_two = at(T, "two", default=8.8)
parts = [txt(180, 30, "you get this", 13, MUT, cls="fade", d=t_only),
         f'<g class="up" style="--d:{t_only:.2f}s">{row(40, NUMS)}</g>',
         txt(180, 118, "or this, turned by a different amount", 13, MUT, cls="fade", d=t_any),
         f'<g class="up" style="--d:{t_any:.2f}s">{row(130, TURN2)}</g>']
for y, vals in ((40, NUMS), (130, TURN2)):
    i = vals.index(2)
    parts.append(cell(X(i), y, 36, 44, 2, "hit", 18, "pop", t_two))
parts.append(f'<g class="fade" style="--d:{t_ret:.2f}s">{txt(180, 220, "return the smallest", 14, LW, extra=" font-weight=\"600\"")}</g>')
parts.append(caption("It is 2, wherever it lands.", t_two + 0.8, y=270))
figs["TheTask"] = "\n".join(parts)

# ---------- The rules ----------
T = "Up to five thousand numbers, all different."
rules = [("1 to 5,000 numbers, all different", "no ties to break", 0.3),
         ("turned 1 to n times", "it may be back in sorted order", at(T, "list", default=3.0)),
         ("must run in log n time", "so we cannot look at every number", at(T, "answer", default=7.0))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 14 + k * 84
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 30}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 54}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("About log n steps, not n.", at(T, "rules", default=9.5), y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first 1: where the order breaks ----------
T = "Where does the order break?"
t_read = at(T, "Read", default=0.5)
t_climb = at(T, "climb", 1, default=4.0)
t_drop = at(T, "drop", 1, default=6.5)
t_again = at(T, "climb", 2, default=7.2)
t_small = at(T, "smallest", default=10.5)
RY = 96
dp = [txt(180, 60, "left to right", 13, MUT, cls="fade", d=t_read), row(RY, NUMS)]
mk = RY + 58
span = (t_drop - 0.6) - t_climb
for i in range(7):
    bx = X(i) + 36 + 2
    if i < 3:
        d = t_climb + span * i / 3
    elif i == 3:
        d = t_drop
    else:
        d = t_again + 0.25 * (i - 4)
    if i == 3:
        dp.append(f'<path class="pop" style="--d:{d:.2f}s" d="M{bx:g} {mk + 12} l-8 -12 h16 z" fill="{CORAL}"/>')
    else:
        dp.append(f'<path class="pop" style="--d:{d:.2f}s" d="M{bx:g} {mk} l-7 11 h14 z" fill="{LIME}"/>')
dp += [txt(X(1) + 38, mk + 38, "climbs", 13, LIME, cls="fade", d=t_climb),
       txt(X(3) + 38, mk + 38, "drop", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t_drop),
       txt(X(5) + 38, mk + 38, "climbs again", 13, LIME, cls="fade", d=t_again),
       cell(X(4), RY, 36, 44, 2, "hit", 18, "pop", t_small),
       caption("The smallest sits right after the drop.", t_small + 0.5, y=270)]
figs["DropSpot"] = "\n".join(dp)

# ---------- Think first 2: which piece is a number in ----------
T = "Which piece is a number in?"
t_two_p = at(T, "splits", default=2.8)
t_last = at(T, "last", default=5.0)
t_front = at(T, "Everything", 1, default=7.4)
t_back = at(T, "Everything", 2, default=10.3)
RY = 112
def bracket(i0, i1, y, color, d, label):
    x1, x2 = X(i0), X(i1) + 36
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y + 10} V{y} H{x2:g} V{y + 10}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
            + txt((x1 + x2) / 2, y - 8, label, 14, color, extra=' font-weight="600"', cls="fade", d=d + 0.2))
wp = [row(RY, NUMS),
      bracket(0, 3, RY - 22, LW, t_two_p, "front piece"),
      bracket(4, 7, RY - 22, LIME, t_two_p + 1.2, "back piece"),
      f'<g class="pop" style="--d:{t_last:.2f}s">{ring(X(7), RY, 36, 44, LIME, True)}{ptr_up(CX(7), RY + 54, "last")}</g>',
      txt((X(0) + X(3) + 36) / 2, RY + 66, "all bigger than 9", 14, LW, extra=' font-weight="600"', cls="fade", d=t_front),
      txt((X(4) + X(7)) / 2 - 12, RY + 100, "9 or smaller", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_back)]
wp.append(f'<path class="draw" style="--d:{t_front:.2f}s" pathLength="1" d="M{X(0):g} {RY + 52} H{X(3) + 36:g}" fill="none" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>')
wp.append(f'<path class="draw" style="--d:{t_back:.2f}s" pathLength="1" d="M{X(4):g} {RY + 86} H{X(6) + 36:g}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
wp.append(caption("The last number tells the pieces apart.", t_back + 1.8, y=270))
figs["WhichPiece"] = "\n".join(wp)

# ---------- The obvious way: look at every number ----------
T = "Look at every number, keep the smallest."
ev = trace_scan(NUMS)
t_start = at(T, "Start", default=0.5)
t_a = at(T, "Look", 2, default=5.7)
t_b = at(T, "end", default=10.6)
dt = (t_b - 0.8 - t_a) / (N - 1)
RY = 82
sc = [row(RY, NUMS)]
hops = [(t_a + k * dt, -STEP) for k in range(1, N)]
sc.append(walk(ptr_up(CX(N - 1), RY + 50, "look"), [(d, dx) for d, dx in hops]))
# the pointer starts at index 0: its group is offset by sum(dx) from the final position
sc.append(f'<g class="up" style="--d:{t_start:.2f}s"><rect x="14" y="170" width="160" height="76" rx="12" fill="{P}"/>'
          f'<rect x="186" y="170" width="160" height="76" rx="12" fill="{P}"/></g>')
sc.append(txt(94, 192, "best so far", 13, MUT, cls="fade", d=t_start))
sc.append(txt(266, 192, "looked at", 13, MUT, cls="fade", d=t_start))
best_vals = [str(ev[0][1]), str(ev[4][1])]
sc.append(swap_text(94, 230, best_vals, [t_start, t_a + 4 * dt], fs=28, fills=[LW, LIME]))
cnt = [f"{k + 1} of {N}" for k in range(N)]
sc.append(swap_text(266, 230, cnt, [t_a + k * dt for k in range(N)], fs=24))
sc.append(caption("Every number gets a look.", t_b + 0.6, y=284))
figs["ScanAll"] = "\n".join(sc)

# ---------- Its cost: ignores the order ----------
T = "It works, but it ignores the order."
t_eight = at(T, "Eight", default=0.4)
t_5k = at(T, "Five", default=3.5)
t_runs = at(T, "rising", 1, default=8.8)
t_only = at(T, "only", default=11.1)
t_waste = at(T, "other", default=13.8)
RY = 50
RUN_START = {0, 4}
cc = [row(RY, NUMS)]
for i in range(N):
    cc.append(f'<text class="pop" style="--d:{t_eight + 0.12 * i:.2f}s" x="{CX(i):g}" y="{RY + 66}" text-anchor="middle" font-size="16" font-weight="600" fill="{LIME}">✓</text>')
cc.append(txt(180, RY + 96, "8 numbers, 8 looks. 5,000 numbers, 5,000 looks.", 13, MUT, cls="fade", d=t_5k))
for a, b, nm in ((0, 3, "rising run"), (4, 7, "rising run")):
    cc.append(f'<path class="draw" style="--d:{t_runs:.2f}s" pathLength="1" d="M{X(a):g} {RY + 118} v8 H{X(b) + 36:g} v-8" fill="none" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>')
    cc.append(txt((X(a) + X(b) + 36) / 2, RY + 146, nm, 13, LW, cls="fade", d=t_runs + 0.3))
for i in range(N):
    if i not in RUN_START:
        cc.append(cell(X(i), RY, 36, 44, NUMS[i], "off", 18, "fade", t_waste))
cc.append(panel_text("In a rising run, only its first number", "can be the smallest.", 212, t_only))
cc.append(caption("Most looks were wasted.", t_waste + 0.6, y=284, color=CORAL))
figs["ScanCost"] = "\n".join(cc)

# ---------- Rung 2: walk to the drop ----------
T = "Stop at the drop."
evd, drop_idx = trace_drop(NUMS)
assert drop_idx == 4 and [d for _, d in evd] == [False, False, False, True]
t_use = at(T, "Use", default=0.4)
t_cmp = at(T, "Compare", default=1.6)
t_c1, t_c2, t_c3 = (at(T, "climb", k, default=4.0 + 0.8 * (k - 1)) for k in (1, 2, 3))
t_tw = at(T, "twenty", default=7.5)
t_dr = at(T, "drops", default=8.0)
t_fin = at(T, "smallest", default=11.7)
RY = 84
dw = [row(RY, NUMS)]
pair_w = 36 + 4 + 36
r1 = ring(X(3), RY, pair_w, 44, CORAL, sw=3)
dw.append(f'<g class="fade" style="--d:{t_cmp:.2f}s">' + walk(ring(X(3), RY, pair_w, 44, LIME), [(t_c2 - 0.05, -STEP), (t_c3 - 0.05, -STEP), (t_tw + 0.1, -STEP)]) + "</g>")
dw.append(f'<g class="fade" style="--d:{t_dr:.2f}s">{r1}</g>')
stat = ["12 < 15: climbs", "15 < 19: climbs", "19 < 23: climbs", "23 > 2: a drop. Stop.", "2 is the smallest ✓"]
st_t = [t_c1, t_c2, t_c3, t_dr, t_fin]
dw.append(f'<rect class="fade" style="--d:.3s" x="30" y="170" width="300" height="52" rx="12" fill="{P}"/>')
dw.append(swap_text(180, 202, stat, st_t, fs=15, fills=[LW, LW, LW, CORAL, LIME]))
dw.append(cell(X(4), RY, 36, 44, 2, "hit", 18, "pop", t_fin))
dw.append(f'<g class="pop" style="--d:{t_fin:.2f}s">{ptr_up(CX(4), RY + 50, "smallest")}</g>')
dw.append(caption("Found after 4 comparisons.", t_fin + 1.2, y=270))
figs["DropWalk"] = "\n".join(dw)

# ---------- Rung 2 cost ----------
T = "It still reads the numbers one by one."
t_front_c = at(T, "This", default=2.9)
t_end_c = at(T, "But", default=5.7)
t_never = at(T, "And", default=9.7)
t_still = at(T, "still", 2, default=13.7)
cw_, cg_, ch_ = 26, 3, 30
rows3 = [("drop near the front", NEAR_FRONT, 2, "reads 2 of 8", LIME, t_front_c),
         ("drop near the end", NEAR_END, 8, "reads 8 of 8", CORAL, t_end_c),
         ("never turned: no drop", SORTED, 8, "reads 8 of 8", CORAL, t_never)]
dc = []
for k, (lab, vals, nread, res, col, d) in enumerate(rows3):
    y = 50 + k * 72
    states = ["on" if i < nread else "off" for i in range(8)]
    dc.append(txt(14, y - 10, lab, 13, MUT, anchor="start", cls="fade", d=d))
    dc.append(f'<g class="up" style="--d:{d:.2f}s">' + "".join(cell(12 + i * (cw_ + cg_), y, cw_, ch_, v, st, 14) for i, (v, st) in enumerate(zip(vals, states))) + "</g>")
    dc.append(txt(346, y + 21, res, 14, col, anchor="end", extra=' font-weight="600"', cls="fade", d=d + 0.6))
dc.append(caption("Still one look per number.", t_still, y=270))
figs["DropCost"] = "\n".join(dc)

# ---------- The key idea: compare the middle with the last number ----------
T = "Compare the middle with the last number."
t_low = at(T, "That", default=7.8)
t_mid = at(T, "middle", 2, default=14.3)
t_half = at(T, "half", default=16.3)
RY = 120
ki = [row(RY, NUMS)]
ki.append(f'<g class="pop" style="--d:{t_low:.2f}s">{ptr_up(CX(0), RY + 50, "low")}{ptr_up(CX(N - 1), RY + 50, "high")}</g>')
ki.append(f'<g class="pop" style="--d:{t_mid:.2f}s">{ring(X(3), RY, 36, 44, LIME)}{ptr_down(CX(3), RY - 6, "mid")}</g>')
ki.append(f'<path class="draw" style="--d:{t_mid + 0.6:.2f}s" pathLength="1" d="M{CX(3):g} {RY - 50} Q{(CX(3) + CX(7)) / 2:g} {RY - 90} {CX(7):g} {RY - 50}" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="5 4"/>')
ki.append(txt((CX(3) + CX(7)) / 2, RY - 80, "bigger than the last?", 14, LW, extra=' font-weight="600"', cls="fade", d=t_mid + 1.0))
for i in range(4):
    ki.append(cell(X(i), RY, 36, 44, NUMS[i], "off", 18, "fade", t_half))
ki.append(caption("One look. Half the list can go.", t_half + 0.8, y=270))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Generic binary-search walk (driven by solution.trace_binary) ----------
def bin_walk(vals, events, final, cues, statuses, st_fills, w, gap, fs, RY, h, panel_y, panel_h=52, t_final=None, final_status=None, final_fill=LIME):
    n = len(vals)
    xs = lambda i: X(i, n, w, gap)
    cs = lambda i: CX(i, n, w, gap)
    step = w + gap
    parts = [row(RY, vals, w=w, gap=gap, h=h, fs=fs)]
    low_hops, high_hops = [], []
    st_text, st_t, st_f = [], [], []
    for k, (low, mid, high, kind) in enumerate(events):
        show, move = cues[k]
        # rings on the middle and on the last number of the range, until the pointer moves
        r = ring(xs(mid), RY, w, h, LIME) + ring(xs(high), RY, w, h, MUT, dash=True) if mid != high else ring(xs(mid), RY, w, h, LIME)
        parts.append(f'<g class="fade" style="--d:{show:.2f}s"><g class="out" style="--d:{move:.2f}s">{r}</g></g>')
        if kind == "right":
            lo, hi = low, mid
            low_hops.append((move, -(mid + 1 - low) * step))
        else:
            lo, hi = mid + 1, high
            high_hops.append((move, (high - mid) * step))
        for i in range(lo, hi + 1):
            parts.append(cell(xs(i), RY, w, h, vals[i], "off", fs, "fade", move))
        st_text.append(statuses[k]); st_t.append(show); st_f.append(st_fills[k])
    lo_end = events[-1][0] if events[-1][3] == "left" else events[-1][1] + 1
    hi_end = events[-1][2] if events[-1][3] == "right" else events[-1][1]
    assert lo_end == hi_end == final, (lo_end, hi_end, final)
    parts.append(walk(ptr_up(cs(final), RY + h + 6, "low"), low_hops))
    parts.append(walk(ptr_down(cs(final), RY - 6, "high"), high_hops))
    if final_status:
        st_text.append(final_status); st_t.append(t_final); st_f.append(final_fill)
        parts.append(cell(xs(final), RY, w, h, vals[final], "hit", fs, "pop", t_final))
    parts.append(f'<rect class="fade" style="--d:.3s" x="20" y="{panel_y}" width="320" height="{panel_h}" rx="12" fill="{P}"/>')
    parts.append(swap_text(180, panel_y + panel_h / 2 + 6, st_text, st_t, fs=15, fills=st_f))
    return parts

def says(vals, events):
    out = []
    for low, mid, high, kind in events:
        a, b = vals[mid], vals[high]
        out.append(f"{a} > {b}: low moves past it" if kind == "right" else f"{a} ≤ {b}: high moves onto it")
    return out

ev1, fin1 = trace_binary(NUMS)

# ---------- Why it works 1: bigger than the last ----------
T = "Bigger than the last means the drop is ahead."
t_mid1 = at(T, "middle", default=3.5)
t_drop1 = at(T, "drop", 2, default=7.3)
t_move1 = at(T, "low", default=12.6)
RY = 104
w1 = [row(RY, NUMS)]
w1.append(f'<g class="fade" style="--d:{t_mid1:.2f}s">{ring(X(3), RY, 36, 44, LIME)}{ring(X(7), RY, 36, 44, MUT, dash=True)}</g>')
w1.append(txt(CX(3), RY - 12, "mid", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_mid1))
w1.append(ptr_down(CX(7), RY - 30, "high"))
w1.append(walk(ptr_down(CX(4), RY - 30, "low"), [(t_move1, -4 * STEP)]))
w1.append(f'<path class="draw" style="--d:{t_drop1:.2f}s" pathLength="1" d="M{X(3) + 40:g} {RY + 66} H{X(7) + 36:g} m-8 -7 l8 7 l-8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
w1.append(txt(346, RY + 92, "the drop and the smallest are here", 13, LIME, anchor="end", cls="fade", d=t_drop1 + 0.3))
for i in range(4):
    w1.append(cell(X(i), RY, 36, 44, NUMS[i], "off", 18, "fade", t_move1))
w1.append(panel_text("23 is bigger than 9, so 23 is in the front piece.", "The smallest is to its right.", 208, t_mid1 + 0.5))
w1.append(caption("Low moves just past the middle.", t_move1 + 0.6, y=284))
figs["WhyBigger"] = "\n".join(w1)

# ---------- Why it works 2: not bigger than the last ----------
T = "Not bigger means the answer is here or left."
t_mid2 = at(T, "middle", default=3.4)
t_climb2 = at(T, "only", default=7.5)
t_left2 = at(T, "or", 2, default=10.8)
t_hi2 = at(T, "high", default=12.5)
RY = 104
w2 = [row(RY, WHY2)]
w2.append(f'<g class="fade" style="--d:{t_mid2:.2f}s">{ring(X(3), RY, 36, 44, LIME)}{ring(X(7), RY, 36, 44, MUT, dash=True)}</g>')
w2.append(f'<g class="out" style="--d:{t_hi2 - 0.05:.2f}s">' + txt(CX(3), RY - 12, "mid", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_mid2) + "</g>")
w2.append(ptr_down(CX(0), RY - 30, "low"))
w2.append(f'<path class="draw" style="--d:{t_climb2:.2f}s" pathLength="1" d="M{X(3):g} {RY + 66} H{X(7) + 36:g} m-8 -7 l8 7 l-8 7" fill="none" stroke="{LW}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
w2.append(txt((X(3) + X(7) + 36) / 2, RY + 92, "only climbs", 13, LW, cls="fade", d=t_climb2 + 0.3))
w2.append(f'<path class="draw" style="--d:{t_left2:.2f}s" pathLength="1" d="M{X(3) - 6:g} {RY + 66} H{X(0):g} m8 -7 l-8 7 l8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
w2.append(txt((X(0) + X(3)) / 2, RY + 92, "or to its left", 13, LIME, cls="fade", d=t_left2 + 0.3))
for i in range(4, 8):
    w2.append(cell(X(i), RY, 36, 44, WHY2[i], "off", 18, "fade", t_hi2))
w2.append(walk(ptr_down(CX(3), RY - 30, "high"), [(t_hi2, 4 * STEP)]))
w2.append(panel_text("4 is not bigger than 15, so the smallest", "is 4 itself, or somewhere left of it.", 208, at(T, "smallest", default=8.9)))
w2.append(caption("High moves onto the middle.", t_hi2 + 0.6, y=284))
figs["WhyNotBigger"] = "\n".join(w2)

# ---------- The walk: three looks on the main example ----------
T = "Three looks find the smallest."
RY = 100
t_lo = at(T, "Low", default=2.6)
t1 = at(T, "middle", 1, default=5.5)
t1m = at(T, "So", default=8.4)
t2 = at(T, "middle", 2, default=10.5)
t2m = at(T, "onto", 1, default=13.2)
t3 = at(T, "middle", 3, default=14.2)
t3m = at(T, "onto", 2, default=17.1)
tfin = at(T, "meets", default=20.0)
cues = [(t1, t1m), (t2, t2m), (t3, t3m)]
sts = says(NUMS, ev1)
wk = bin_walk(NUMS, ev1, fin1, cues, sts, [LW, LW, LW], 36, 4, 18, RY, 44, 196, t_final=tfin, final_status="low meets high: 2 ✓")
wk.insert(0, txt(180, 34, "ring: the middle · dashed: the last number", 12, MUT, cls="fade", d=t_lo))
wk.append(caption("Three looks, not eight.", tfin + 1.0, y=282))
figs["Walk"] = "\n".join(wk)

# ---------- The walk 2: a list turned all the way round ----------
T = "A list turned all the way round works too."
ev2, fin2 = trace_binary(IN_ORDER)
assert ev2 == [(0, 1, 3, "left"), (0, 0, 1, "left")] and fin2 == 0
u1 = at(T, "middle", 1, default=8.3)
u1m = at(T, "onto", 1, default=11.3)
u2 = at(T, "middle", 2, default=12.7)
u2m = at(T, "onto", 2, default=15.3)
ufin = at(T, "meets", default=15.5)
cues2 = [(u1, u1m), (u2, u2m)]
wk2 = bin_walk(IN_ORDER, ev2, fin2, cues2, says(IN_ORDER, ev2), [LW, LW], 60, 8, 24, 100, 56, 204, t_final=ufin, final_status="low meets high: 5 ✓")
wk2.insert(0, txt(180, 54, "no drop at all: already sorted", 14, MUT, cls="fade", d=0.5))
wk2.append(caption("Sorted lists work: the first number wins.", ufin + 1.0, y=282))
figs["WalkInOrder"] = "\n".join(wk2)

# ---------- The code: must match solution.find_min line for line ----------
CODE = [
    (0, [("def ", K), ("find_min(nums):", W)]),
    (1, [("low, high = 0, len(nums) - 1", W)]),
    (1, [("while ", K), ("low < high:", W)]),
    (2, [("mid = (low + high) // 2", W)]),
    (2, [("if ", K), ("nums[mid] > nums[high]:", W)]),
    (3, [("low = mid + 1", W)]),
    (2, [("else", K), (":", W)]),
    (3, [("high = mid", LIME)]),
    (1, [("return ", K), ("nums[low]", LIME)]),
]
T = "The whole search is one short loop."
cues9 = [((1, 1), at(T, "Low", default=0.8)), ((2, 3), at(T, "While", default=5.5)),
         ((4, 5), at(T, "If", default=8.5)), ((6, 7), at(T, "Otherwise", default=13.0)),
         ((8, 8), at(T, "When", default=16.0))]
Y0, LH = 6, 24
bars = []
for k, ((a, b), t) in enumerate(cues9):
    y = Y0 + 44 + a * LH - 17
    hgt = (b - a + 1) * LH - 2
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(cues9) - 1:
        rect = f'<g class="out" style="--d:{cues9[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = code_window(CODE, y0=Y0, lh=LH, h=len(CODE) * LH + 30, fs=14, under=bars)

# ---------- The cost: old against new ----------
T = "Each look halves the range."
c_scan = at(T, "scan", default=0.5)
c_drop = at(T, "drop", default=3.0)
c_half = at(T, "Each", 2, default=5.9)
c_13 = at(T, "thirteen", default=9.8)
c_mem = at(T, "memory", default=11.9)
figs["Cost"] = "\n".join([
    txt(180, 26, "5,000 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 56, "look at every number", 13, MUT, anchor="start", cls="fade", d=c_scan),
    f'<rect class="grow" style="--d:{c_scan + 0.1:.2f}s" x="16" y="62" width="328" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 106, "up to 5,000 looks", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_scan + 0.9),
    txt(16, 136, "stop at the drop", 13, MUT, anchor="start", cls="fade", d=c_drop),
    f'<rect class="grow" style="--d:{c_drop + 0.1:.2f}s" x="16" y="142" width="328" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 186, "up to 5,000 looks", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_drop + 0.9),
    txt(16, 216, "halve the range", 13, MUT, anchor="start", cls="fade", d=c_half),
    f'<rect class="grow" style="--d:{c_half + 0.1:.2f}s" x="16" y="222" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 240, "at most 13 looks", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_13),
    caption("Bars drawn to scale.", c_mem + 0.8, y=280, color=MUT),
])

# ---------- Watch out: high moves onto the middle ----------
T = "Move high onto the middle, not before it."
b_list = at(T, "Take", default=0.4)
b_mid = at(T, "middle", 2, default=5.7)
b_ok = at(T, "might", default=8.8)
b_bug = at(T, "jumps", default=10.7)
b_ret = at(T, "returns", default=13.4)
RY = 56
bw, bg_, bh = 50, 8, 48
bx = lambda i: X(i, 4, bw, bg_)
bc = lambda i: CX(i, 4, bw, bg_)
wo = [f'<g class="up" style="--d:{b_list:.2f}s">{row(RY, BUG, w=bw, gap=bg_, h=bh, fs=22)}</g>',
      f'<g class="fade" style="--d:{b_mid:.2f}s">{ring(bx(1), RY, bw, bh, LIME)}{txt(bc(1), RY - 12, "mid", 13, LIME, extra=" font-weight=\"600\"")}'
      f'{ring(bx(3), RY, bw, bh, MUT, dash=True)}{txt(bc(3), RY - 12, "last", 13, MUT, extra=" font-weight=\"600\"")}</g>']
# two outcomes, one under the other
for k, (lab, vals_states, res, col, d, kept) in enumerate([
        ("high = mid", ["on", "on", "off", "off"], "3 stays in range: answer 3 ✓", LIME, b_ok, True),
        ("high = mid - 1", ["on", "bad", "off", "off"], "3 thrown away: answer 14 ✗", CORAL, b_bug, False)]):
    y = 150 + k * 66
    wo.append(txt(16, y + 24, lab, 14, col, anchor="start", extra=' class="code" font-weight="600"', cls="fade", d=d))
    wo += [cell(150 + i * 40, y, 36, 34, BUG[i], vals_states[i], 16, "fade", d + 0.2) for i in range(4)]
    wo.append(txt(346, y + 54, res, 13, col, anchor="end", extra=' font-weight="600"', cls="fade", d=d + 0.9))
figs["WatchOut"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
