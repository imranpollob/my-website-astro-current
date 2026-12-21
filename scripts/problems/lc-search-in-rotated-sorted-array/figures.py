"""Generate the lc-search-in-rotated-sorted-array short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-search-in-rotated-sorted-array/figures.py src/components/shorts/figures/lc-search-in-rotated-sorted-array
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import inspect, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import trace_one, trace_plain, trace_scan, trace_turn, trace_piece  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "lc-search-in-rotated-sorted-array"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

NUMS = [16, 20, 24, 28, 32, 6, 9, 13]         # main example: the turn is at spot 5
T9, T29 = 9, 29                               # found at spot 6; missing
N = len(NUMS)
assert NUMS == [6, 9, 13, 16, 20, 24, 28, 32][3:] + [6, 9, 13, 16, 20, 24, 28, 32][:3]
assert solution.search(NUMS, T9) == 6 and solution.search(NUMS, T29) == -1 and solution.search_plain(NUMS, T9) == -1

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
STATE_HIT = lambda idx: ["hit" if i == idx else "on" for i in range(N)]

def idx_labels(y, n=N, w=36, gap=4, d=None, cls="fade"):
    out = []
    for i in range(n):
        a = f' class="{cls}" style="--d:{d:.2f}s"' if d is not None else ""
        out.append(f'<text{a} x="{CX(i, n, w, gap):g}" y="{y}" text-anchor="middle" font-size="12" fill="{MUT}">{i}</text>')
    return "".join(out)

def bracket(i0, i1, y, color, d, label, n=N, w=36, gap=4):
    x1, x2 = X(i0, n, w, gap), X(i1, n, w, gap) + w
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y + 10} V{y} H{x2:g} V{y + 10}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
            + txt((x1 + x2) / 2, y - 8, label, 14, color, extra=' font-weight="600"', cls="fade", d=d + 0.2))

def under(i0, i1, y, color, d, n=N, w=36, gap=4, sw=3):
    x1, x2 = X(i0, n, w, gap), X(i1, n, w, gap) + w
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y} H{x2:g}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'

def bold(x, y, s, fs, fill, anchor="middle", cls="", d=None, extra=""):
    return txt(x, y, s, fs, fill, anchor=anchor, extra=f' font-weight="600"{extra}', cls=cls, d=d)

# ---------- Cover ----------
figs["Cover"] = "\n".join([
    txt(180, 38, "a turned list, looking for 9", 14, MUT, cls="fade", d=0.1),
    f'<g class="up" style="--d:.2s">{row(54, NUMS, STATE_HIT(6))}</g>',
    f'<g class="fade" style="--d:.5s">{idx_labels(114)}</g>',
    f'<g class="pop" style="--d:1.0s">{ptr_up(CX(6), 124, "here")}</g>',
    f'<text class="pop code" style="--d:1.5s" x="180" y="232" text-anchor="middle" font-size="30" font-weight="600" fill="{LIME}">answer: 6</text>',
])

# ---------- The problem ----------
T = "Find a number in a turned list."
t_look = at(T, "Look", default=5.0)
t_sits = at(T, "sits", default=7.5)
t_if = at(T, "If", default=11.5)
t_minus = at(T, "minus", default=14.5)
parts = [bold(180, 26, "looking for 9", 15, LW, cls="fade", d=t_look),
         f'<g class="up" style="--d:.3s">{row(38, NUMS)}</g>',
         f'<g class="fade" style="--d:.6s">{idx_labels(96)}</g>',
         cell(X(6), 38, 36, 44, 9, "hit", 18, "pop", t_sits),
         f'<g class="pop" style="--d:{t_sits + 0.3:.2f}s">{ptr_up(CX(6), 104, "spot 6")}</g>',
         f'<text class="pop code" style="--d:{t_sits + 0.8:.2f}s" x="180" y="164" text-anchor="middle" font-size="22" font-weight="600" fill="{LIME}">answer: 6</text>',
         bold(180, 196, "looking for 29", 15, LW, cls="fade", d=t_if),
         f'<g class="up" style="--d:{t_if:.2f}s">{row(206, NUMS, ["off"] * N)}</g>',
         f'<text class="pop code" style="--d:{t_minus:.2f}s" x="180" y="278" text-anchor="middle" font-size="22" font-weight="600" fill="{CORAL}">answer: -1</text>']
figs["TheProblem"] = "\n".join(parts)

# ---------- The rules ----------
T = "Up to five thousand numbers, all different."
rules = [("1 to 5,000 numbers, all different", "a match sits at one spot only", 0.3),
         ("maybe turned, maybe not", "it may already be in order", at(T, "list", default=5.5)),
         ("must run in log n time", "so no looking at every number", at(T, "And", default=9.0))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 14 + k * 84
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 30}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 54}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("About log n steps, not n.", at(T, "cannot", default=13.0), y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: which piece could hold the number ----------
T = "Which piece could hold the number?"
t_turn = at(T, "turn", default=0.8)
t_front = at(T, "front", 1, default=4.8)
t_back = at(T, "back", default=8.6)
t_nine = at(T, "Nine", default=11.5)
t_cannot = at(T, "cannot", default=14.0)
RY = 112
wp = [row(RY, NUMS)]
wp.append(bracket(0, 4, RY - 24, LW, t_turn, "front piece"))
wp.append(bracket(5, 7, RY - 24, LIME, t_turn + 0.6, "back piece"))
wp.append(f'<path class="pop" style="--d:{t_turn + 1.2:.2f}s" d="M{X(5) - 2:g} {RY - 4} v52" stroke="{CORAL}" stroke-width="3" stroke-linecap="round" fill="none"/>')
wp.append(bold((X(0) + X(4) + 36) / 2, RY + 70, "runs 16 up to 32", 14, LW, cls="fade", d=t_front))
wp.append(bold((X(5) + X(7) + 36) / 2, RY + 70, "runs 6 up to 13", 14, LIME, cls="fade", d=t_back))
wp.append(f'<g class="up" style="--d:{t_nine:.2f}s"><rect x="8" y="196" width="344" height="52" rx="10" fill="{P}"/>'
          f'<text x="22" y="226" font-size="16" font-weight="600" fill="{LW}">9 is smaller than 16</text></g>')
wp.append(f'<text class="pop" style="--d:{t_cannot:.2f}s" x="{(X(0) + X(4) + 36) / 2:g}" y="{RY + 100}" text-anchor="middle" font-size="26" font-weight="600" fill="{CORAL}">✗</text>')
wp.append(f'<text class="pop" style="--d:{t_cannot + 0.8:.2f}s" x="{(X(5) + X(7) + 36) / 2:g}" y="{RY + 100}" text-anchor="middle" font-size="26" font-weight="600" fill="{LIME}">✓</text>')
wp.append(caption("The ends of a piece say what it can hold.", t_cannot + 1.6, y=284))
figs["WhichPiece"] = "\n".join(wp)

# ---------- The obvious way: look at every number ----------
T = "Look at each number until one matches."
seen, ans = trace_scan(NUMS, T9)
assert seen == list(range(7)) and ans == 6
t_start = at(T, "Start", default=0.5)
t_seven = at(T, "seven", default=10.0)
t_every = at(T, "every", default=13.0)
dt = (t_seven - 0.4 - (t_start + 2.2)) / 6
RY = 74
sc = [row(RY, NUMS)]
sc.append(walk(ptr_up(CX(6), RY + 50, "look"), [(t_start + 2.2 + k * dt, -STEP) for k in range(1, 7)]))
sc.append(bold(180, 40, "looking for 9", 15, LW, cls="fade", d=t_start))
sc.append(f'<g class="up" style="--d:{t_start:.2f}s"><rect x="14" y="160" width="160" height="80" rx="12" fill="{P}"/>'
          f'<rect x="186" y="160" width="160" height="80" rx="12" fill="{P}"/></g>')
sc.append(txt(94, 182, "this number", 13, MUT, cls="fade", d=t_start))
sc.append(txt(266, 182, "looks so far", 13, MUT, cls="fade", d=t_start))
look_t = [t_start + 2.2 + k * dt for k in range(7)]
sc.append(swap_text(94, 224, [str(NUMS[k]) for k in range(7)], look_t, fs=30, fills=[LW] * 6 + [LIME]))
sc.append(swap_text(266, 224, [str(k + 1) for k in range(7)], look_t, fs=30, fills=[LW] * 6 + [LIME]))
sc.append(cell(X(6), RY, 36, 44, 9, "hit", 18, "pop", look_t[6] + 0.1))
sc.append(caption("Found at spot 6, after 7 looks.", t_seven + 0.3, y=270))
sc.append(txt(180, 292, "A missing number costs all 8 looks.", 13, MUT, cls="fade", d=t_every))
figs["ScanAll"] = "\n".join(sc)

# ---------- Its cost ----------
T = "It works, but it ignores the order."
t_seven2 = at(T, "Seven", default=0.4)
t_5k = at(T, "five", 1, default=3.2)
t_pieces = at(T, "pieces", default=7.5)
t_waste = at(T, "should", default=10.5)
RY = 56
cc = [row(RY, NUMS)]
for i in range(7):
    cc.append(f'<text class="pop" style="--d:{t_seven2 + 0.15 * i:.2f}s" x="{CX(i):g}" y="{RY + 66}" text-anchor="middle" font-size="16" font-weight="600" fill="{LIME}">✓</text>')
cc.append(txt(180, RY + 96, "8 numbers, 7 looks. 5,000 numbers, up to 5,000.", 13, MUT, cls="fade", d=t_5k))
cc.append(bracket(0, 4, RY + 126, LW, t_pieces, "in order"))
cc.append(bracket(5, 7, RY + 126, LIME, t_pieces + 0.4, "in order"))
cc.append(panel_text("Two pieces in order, yet", "every number got a look.", 202, t_waste))
cc.append(caption("Most of those looks were wasted.", t_waste + 1.0, y=284, color=CORAL))
figs["ScanCost"] = "\n".join(cc)

# ---------- The key idea ----------
T = "Use the order to drop half at a time."
t_a = at(T, "One", default=14.0)
t_b = at(T, "half", 2, default=17.0)
t_c = at(T, "pieces", default=21.0)
SRT = sorted(NUMS)
RYA, RYB = 70, 192
ki = [txt(180, 30, "sorted: one look drops half", 14, LW, extra=' font-weight="600"', cls="fade", d=t_a),
      f'<g class="up" style="--d:.3s">{row(RYA, SRT)}</g>',
      f'<g class="pop" style="--d:{t_a:.2f}s">{ring(X(3), RYA, 36, 44, LIME)}{ptr_down(CX(3), RYA - 6, "mid")}</g>']
for i in range(3, 8):
    ki.append(cell(X(i), RYA, 36, 44, SRT[i], "off", 18, "fade", t_b))
ki.append(txt(180, 126, "turned: two sorted pieces", 14, LW, extra=' font-weight="600"', cls="fade", d=t_c))
ki.append(f'<g class="up" style="--d:{t_c:.2f}s">{row(RYB, NUMS)}</g>')
ki.append(bracket(0, 4, RYB - 22, LW, t_c + 0.3, "piece"))
ki.append(bracket(5, 7, RYB - 22, LIME, t_c + 0.7, "piece"))
ki.append(txt(180, 284, "Which piece are we in?", 15, LIME, extra=' font-weight="600"', cls="fade", d=t_c + 1.6))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Plain halving gets lost ----------
T = "Halving by size alone gets lost."
pst, pans = trace_plain(NUMS, T9)
assert pst == [(0, 3, 7), (0, 1, 2), (0, 0, 0)] and pans == -1
t_mid = at(T, "middle", 1, default=3.8)
t_left = at(T, "left", 1, default=7.0)
t_walks = at(T, "walks", default=13.5)
t_minus = at(T, "minus", default=17.5)
RY = 96
pl = [bold(180, 38, "looking for 9", 15, LW, cls="fade", d=0.2), row(RY, NUMS)]
look_t = [t_mid, t_walks, t_walks + 1.4]
drop_t = [t_left, t_walks + 0.8, t_walks + 2.2]
dropped = set()
for k, (lo, mid, hi) in enumerate(pst):
    pl.append(f'<g class="fade" style="--d:{look_t[k]:.2f}s"><g class="out" style="--d:{drop_t[k]:.2f}s">{ring(X(mid), RY, 36, 44, LIME)}</g></g>')
    new = [i for i in range(mid, hi + 1) if i not in dropped]
    dropped.update(new)
    for i in new:
        st = "bad" if i == 6 else "off"
        pl.append(cell(X(i), RY, 36, 44, NUMS[i], st, 18, "fade", drop_t[k]))
sts = ["28 > 9: go left", "20 > 9: go left", "16 > 9: go left", "nothing left: answer -1 ✗"]
pl.append(f'<rect class="fade" style="--d:.3s" x="20" y="176" width="320" height="52" rx="12" fill="{P}"/>')
pl.append(swap_text(180, 208, sts, [t_mid, t_walks, t_walks + 1.4, t_minus], fs=16, fills=[LW, LW, LW, CORAL]))
pl.append(f'<g class="fade" style="--d:{t_left + 1.0:.2f}s">{ptr_up(CX(6), RY + 52, "9 is here")}</g>')
pl.append(caption("The right side held the answer.", t_minus + 1.0, y=270, color=CORAL))
figs["PlainLost"] = "\n".join(pl)

# ---------- generic walks ----------
def bin_walk(vals, events, final, cues, statuses, st_fills, RY, panel_y, t_final, final_status, final_fill=LIME, panel_h=52):
    """Walk of find_turn (the part four search), driven by solution.trace_turn."""
    w, gap, h, fs = 36, 4, 44, 18
    n = len(vals)
    xs = lambda i: X(i, n, w, gap)
    cs = lambda i: CX(i, n, w, gap)
    step = w + gap
    parts = [row(RY, vals)]
    low_hops, high_hops = [], []
    st_text, st_t, st_f = [], [], []
    for k, (low, mid, high, kind) in enumerate(events):
        show, move = cues[k]
        r = ring(xs(mid), RY, w, h, LIME) + (ring(xs(high), RY, w, h, MUT, dash=True) if mid != high else "")
        parts.append(f'<g class="fade" style="--d:{show:.2f}s"><g class="out" style="--d:{move:.2f}s">{r}</g></g>')
        if kind == "right":
            lo, hi, new_low, new_high = low, mid, mid + 1, high
        else:
            lo, hi, new_low, new_high = mid + 1, high, low, mid
        if new_low != low:
            low_hops.append((move, (low - new_low) * step))
        if new_high != high:
            high_hops.append((move, (high - new_high) * step))
        for i in range(lo, hi + 1):
            parts.append(cell(xs(i), RY, w, h, vals[i], "off", fs, "fade", move))
        st_text.append(statuses[k]); st_t.append(show); st_f.append(st_fills[k])
    assert new_low == new_high == final
    parts.append(walk(ptr_up(cs(final), RY + h + 6, "low"), low_hops))
    parts.append(walk(ptr_down(cs(final), RY - 6, "high"), high_hops))
    st_text.append(final_status); st_t.append(t_final); st_f.append(final_fill)
    parts.append(cell(xs(final), RY, w, h, vals[final], "hit", fs, "pop", t_final))
    parts.append(f'<rect class="fade" style="--d:.3s" x="20" y="{panel_y}" width="320" height="{panel_h}" rx="12" fill="{P}"/>')
    parts.append(swap_text(180, panel_y + panel_h / 2 + 6, st_text, st_t, fs=15, fills=st_f))
    return parts

# ---------- Rung 2a: find the turn ----------
T = "Find the turn first."
tev, tfin = trace_turn(NUMS)
t_part = at(T, "Part", default=0.6)
t_first = at(T, "first", 2, default=6.0)
t_six = at(T, "six", default=11.0)
iv = (t_six - t_first) / 3
cues = [(t_first + iv * k - 0.2, t_first + iv * k + iv * 0.5) for k in range(3)]
sts = [f"{NUMS[m]} > {NUMS[h]}: low moves past it" if kd == "right" else f"{NUMS[m]} ≤ {NUMS[h]}: high moves onto it" for lo, m, h, kd in tev]
ft = bin_walk(NUMS, tev, tfin, cues, sts, [LW] * 3, 84, 176, t_six + 0.2, "the turn: 6, at spot 5 ✓")
ft.insert(0, txt(180, 34, "ring: the middle · dashed: the last number", 12, MUT, cls="fade", d=t_part))
ft.append(caption("Three looks find the turn.", t_six + 1.4, y=262))
figs["FindTurn"] = "\n".join(ft)

# ---------- Rung 2b: pick the piece, search it ----------
T = "Then search the piece that can hold it."
pev, pans = trace_piece(NUMS, T9, 5, 7)
assert pev == [(5, 6, 7, "hit")] and pans == 6
t_small = at(T, "smallest", default=0.5)
t_btw = at(T, "between", default=4.8)
t_only = at(T, "only", default=6.5)
t_ord = at(T, "ordinary", default=9.5)
t_one = at(T, "One", default=12.5)
RY = 96
pp = [row(RY, NUMS)]
pp.append(bold(180, 44, "looking for 9", 15, LW, cls="fade", d=0.2))
pp.append(f'<g class="fade" style="--d:{t_small:.2f}s">{ptr_up(CX(5), RY + 52, "smallest")}{ptr_up(CX(7), RY + 52, "last")}</g>')
pp.append(under(5, 7, RY - 8, LIME, t_btw))
pp.append(bold(CX(6), RY - 16, "back piece", 14, LIME, cls="fade", d=t_btw + 0.2))
for i in range(5):
    pp.append(cell(X(i), RY, 36, 44, NUMS[i], "off", 18, "fade", t_only))
pp.append(f'<g class="fade" style="--d:{t_one:.2f}s">{ring(X(6), RY, 36, 44, LIME)}</g>')
pp.append(cell(X(6), RY, 36, 44, 9, "hit", 18, "pop", t_one + 0.6))
pp.append(f'<rect class="fade" style="--d:.3s" x="20" y="186" width="320" height="52" rx="12" fill="{P}"/>')
pp.append(swap_text(180, 218, ["6 ≤ 9 ≤ 13: the back piece", "else: the front piece", "the piece is in order: halve it", "middle is 9: found ✓"],
                    [t_btw, t_only + 1.5, t_ord, t_one + 0.6], fs=15, fills=[LW, MUT, LW, LIME]))
pp.append(caption("Found at spot 6.", t_one + 1.6, y=270))
figs["PickPiece"] = "\n".join(pp)

# ---------- Rung 2 cost ----------
T = "It works, but it looks twice."
t_find = at(T, "Finding", default=0.5)
t_pick = at(T, "searching", default=4.0)
t_26 = at(T, "twenty", default=9.5)
t_use = at(T, "We", default=12.0)
cb = [bold(180, 34, "5,000 numbers", 15, LW, cls="fade", d=0.1)]
cb.append(txt(16, 72, "find the turn", 13, MUT, anchor="start", cls="fade", d=t_find))
cb.append(f'<rect class="grow" style="--d:{t_find + 0.1:.2f}s" x="16" y="80" width="150" height="26" rx="6" fill="{LIME}"/>')
cb.append(bold(91, 98, "up to 13", 14, G, cls="fade", d=t_find + 0.9))
cb.append(txt(194, 72, "search the piece", 13, MUT, anchor="start", cls="fade", d=t_pick))
cb.append(f'<rect class="grow" style="--d:{t_pick + 0.1:.2f}s" x="194" y="80" width="150" height="26" rx="6" fill="{LIME}"/>')
cb.append(bold(269, 98, "up to 13", 14, G, cls="fade", d=t_pick + 0.9))
cb.append(f'<g class="up" style="--d:{t_26:.2f}s"><rect x="40" y="132" width="280" height="56" rx="12" fill="{P}"/>'
          f'<text x="180" y="168" text-anchor="middle" font-size="22" font-weight="600" fill="{LIME}">at most 26 looks</text></g>')
cb.append(panel_text("The turn is only used to pick a piece.", "Could one pass do it all?", 206, t_use, fa=LW, fb=LIME))
figs["TwoPassCost"] = "\n".join(cb)

# ---------- One half is always in order ----------
T = "One half is always in order."
t_skip = at(T, "Skip", default=0.4)
t_mid1 = at(T, "middle", 1, default=3.2)
t_oth = at(T, "other", default=8.2)
t_lft = at(T, "left", 1, default=12.0)
t_if2 = at(T, "If", 2, default=17.0)
t_rgt = at(T, "right", 1, default=20.0)
RA, RB = 58, 198
hf = [txt(180, 18, "range: the whole list", 13, MUT, cls="fade", d=t_skip)]
for RY, lo, mid, hi, label_t in ((RA, 0, 3, 7, t_mid1), (RB, 4, 5, 7, t_if2)):
    t_turn = t_oth if RY == RA else label_t + 0.3
    hf.append(f'<g class="fade" style="--d:{(0.2 if RY == RA else t_if2 - 0.3):.2f}s">{row(RY, NUMS, ["off" if (i < lo or i > hi) else "on" for i in range(N)])}</g>')
    hf.append(f'<g class="fade" style="--d:{label_t:.2f}s">{ring(X(mid), RY, 36, 44, LIME)}{ptr_down(CX(mid), RY - 6, "mid")}</g>')
    hf.append(f'<path class="pop" style="--d:{t_turn:.2f}s" d="M{X(5) - 2:g} {RY - 4} v52" stroke="{CORAL}" stroke-width="3" stroke-linecap="round" fill="none"/>')
    hf.append(txt(X(5) - 7, RY - 8, "turn", 12, CORAL, anchor="end", cls="fade", d=t_turn))
hf.append(under(0, 3, RA + 52, LIME, t_lft))
hf.append(bold(180, RA + 72, "16 ≤ 28: the left half is in order", 14, LIME, cls="fade", d=t_lft))
hf.append(txt(180, 158, "next range: spots 4 to 7", 13, MUT, cls="fade", d=t_if2 - 0.3))
hf.append(under(5, 7, RB + 52, LIME, t_rgt))
hf.append(bold(180, RB + 72, "32 > 6: the right half is in order", 14, LIME, cls="fade", d=t_rgt))
figs["HalfInOrder"] = "\n".join(hf)

# ---------- Keep the sorted half only if it holds the target ----------
T = "Keep the sorted half only if it holds the target."
t_ends = at(T, "ends", default=1.0)
t_btw = at(T, "between", default=6.0)
t_not = at(T, "not", 1, default=11.5)
t_again = at(T, "again", default=15.0)
def box(x, y, w, h, a, b, d, fill=P, fa=LW, fb=LIME):
    return (f'<g class="up" style="--d:{d:.2f}s"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 - 2:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{fa}">{esc(a)}</text>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + 17:g}" text-anchor="middle" font-size="13" fill="{fb}">{esc(b)}</text></g>')
def arrow(x1, y1, x2, y2, d, color=MUT):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>'
kr = [box(60, 14, 240, 52, "find the half in order", "compare first and middle", 0.3),
      arrow(180, 68, 180, 92, t_ends),
      box(60, 94, 240, 52, "target between its ends?", "both ends of that half", t_ends),
      arrow(130, 148, 90, 176, t_btw, LIME), arrow(230, 148, 270, 176, t_not, CORAL),
      box(14, 178, 160, 60, "yes: keep that half", "it can only be there", t_btw, fa=G, fb=G, fill=LIME),
      box(186, 178, 160, 60, "no: use the other half", "it may hold the turn", t_not, fa=INK, fb=INK, fill=CORAL),
      caption("Then look at the middle again.", t_again, y=272)]
figs["KeepRule"] = "\n".join(kr)

# ---------- generic walk for the one-pass search (driven by solution.trace_one) ----------
def one_walk(vals, target, cues, final_status, final_fill, RY=100, panel_y=206, extra_top=None):
    """cues: per event (show, decide, move) times, and the time of the end status."""
    steps, ans = trace_one(vals, target)
    n = len(vals)
    step = 40
    parts = [bold(180, 34, f"looking for {target}", 16, LW, cls="fade", d=0.2),
             txt(180, 54, "ring: the middle · line: the half in order", 12, MUT, cls="fade", d=0.4),
             row(RY, vals)]
    low, high = 0, n - 1
    low_hops, high_hops, st_text, st_t, st_f = [], [], [], [], []
    for k, (lo, mid, hi, half, keep) in enumerate(steps):
        assert (lo, hi) == (low, high)
        show, decide, move = cues[k]
        if half is None:                       # hit
            parts.append(f'<g class="fade" style="--d:{show:.2f}s">{ring(X(mid), RY, 36, 44, LIME)}</g>')
            break
        ring_g = ring(X(mid), RY, 36, 44, LIME)
        ul = under(lo, mid, RY + 49, LIME, show + 0.3) if half == "left" else under(mid, hi, RY + 49, LIME, show + 0.3)
        parts.append(f'<g class="fade" style="--d:{show:.2f}s"><g class="out" style="--d:{move:.2f}s">{ring_g}</g></g>')
        parts.append(f'<g class="out" style="--d:{move:.2f}s">{ul}</g>')
        if half == "left":
            a = f"{vals[lo]} ≤ {vals[mid]}: left half in order"
            b = f"{target} {'is' if keep else 'is not'} between {vals[lo]} and {vals[mid]}"
            drop = range(mid, hi + 1) if keep else range(lo, mid + 1)
            if keep: nl, nh = lo, mid - 1
            else: nl, nh = mid + 1, hi
        else:
            a = f"{vals[lo]} > {vals[mid]}: right half in order"
            b = f"{target} {'is' if keep else 'is not'} between {vals[mid]} and {vals[hi]}"
            drop = range(lo, mid + 1) if keep else range(mid, hi + 1)
            if keep: nl, nh = mid + 1, hi
            else: nl, nh = lo, mid - 1
        for i in drop:
            parts.append(cell(X(i), RY, 36, 44, vals[i], "off", 18, "fade", move))
        if nl != low: low_hops.append((move, (low - nl) * step))
        if nh != high: high_hops.append((move, (high - nh) * step))
        low, high = nl, nh
        st_text += [a, b]; st_t += [show, decide]; st_f += [LW, LW]
    # final pointer positions
    lo_f, hi_f = low, high
    cl = lambda i: CX(min(max(i, 0), n - 1))
    parts.append(walk(ptr_up(cl(lo_f), RY + 58, "low"), low_hops))
    parts.append(walk(ptr_down(cl(hi_f), RY - 6, "high"), high_hops))
    st_text.append(final_status); st_t.append(cues[-1][2] if ans == -1 else cues[-1][1])
    st_f.append(final_fill)
    if ans != -1:
        parts.append(cell(X(ans), RY, 36, 44, vals[ans], "hit", 18, "pop", st_t[-1] + 0.2))
    parts.append(f'<rect class="fade" style="--d:.3s" x="20" y="{panel_y}" width="320" height="50" rx="12" fill="{P}"/>')
    parts.append(swap_text(180, panel_y + 31, st_text, st_t, fs=15, fills=st_f))
    return parts, steps, ans

# ---------- The walk: three looks find nine ----------
T = "Three looks find nine."
c1 = (at(T, "middle", 1, default=3.5), at(T, "Nine", 2, default=8.0), at(T, "moves", 1, default=10.0))
c2 = (at(T, "middle", 3, default=12.0), at(T, "Nine", 3, default=16.0), at(T, "moves", 2, default=18.0))
c3 = (at(T, "middle", 5, default=21.0), at(T, "Found", default=22.5), at(T, "Found", default=22.5))
wk, wsteps, wans = one_walk(NUMS, T9, [c1, c2, c3], "found: 9 is at spot 6 ✓", LIME)
assert wans == 6
wk.append(caption("Three looks, not seven.", c3[1] + 1.4, y=284))
figs["Walk"] = "\n".join(wk)

# ---------- The walk 2: a missing number ----------
T = "A missing number empties the range."
d1 = (at(T, "middle", 1, default=3.5), at(T, "nine", 2, default=7.0), at(T, "moves", 1, default=9.5))
d2 = (at(T, "middle", 3, default=11.5), at(T, "nine", 3, default=15.5), at(T, "moves", 2, default=17.5))
d3 = (at(T, "One", default=19.0), at(T, "match", default=22.0), at(T, "passes", default=24.0))
wm, msteps, mans = one_walk(NUMS, T29, [d1, d2, d3], "low passed high: answer -1 ✗", CORAL)
assert mans == -1
wm.append(caption("Nothing left to look at.", d3[2] + 2.0, y=284, color=CORAL))
figs["WalkMissing"] = "\n".join(wm)

# ---------- The code: a slice of solution.search, line for line ----------
src_lines = inspect.getsource(solution.search).splitlines()
i0 = next(i for i, l in enumerate(src_lines) if l.strip() == "mid = (low + high) // 2")
i1 = next(i for i, l in enumerate(src_lines) if l.strip() == "return -1") - 1
sl = [l[8:] for l in src_lines[i0:i1 + 1]]
assert len(sl) == 12 and sl[0] == "mid = (low + high) // 2" and sl[-1] == "    high = mid - 1", sl
KW = re.compile(r"\b(if|elif|else|return)\b")
CODE = []
for l in sl:
    ind = (len(l) - len(l.lstrip())) // 4
    text = l.strip()
    parts_, pos = [], 0
    for m in KW.finditer(text):
        if m.start() > pos:
            parts_.append((text[pos:m.start()], W))
        parts_.append((m.group(0), K))
        pos = m.end()
    if pos < len(text):
        parts_.append((text[pos:], W))
    assert "".join(t for t, _ in parts_) == text
    CODE.append((ind, parts_))
T = "One test finds the sorted half."
cues9 = [((0, 2), at(T, "Find", default=4.0)), ((3, 3), at(T, "If", 1, default=8.0)),
         ((4, 7), at(T, "Keep", default=12.0)), ((8, 11), at(T, "right", 1, default=17.0))]
Y0, LH = 8, 20
bars = []
for k, ((a, b), t) in enumerate(cues9):
    y = Y0 + 44 + a * LH - 17
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(b - a + 1) * LH - 2}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(cues9) - 1:
        rect = f'<g class="out" style="--d:{cues9[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
code_svg = code_window(CODE, y0=Y0, lh=LH, h=len(CODE) * LH + 30, fs=13, under=bars)
figs["Code"] = code_svg

# ---------- The cost: old against new ----------
T = "One pass beats both older ways."
c_scan = at(T, "Looking", default=3.0)
c_two = at(T, "Finding", default=4.5)
c_one = at(T, "One", 2, default=9.5)
c_mem = at(T, "memory", default=15.0)
figs["Cost"] = "\n".join([
    bold(180, 26, "5,000 numbers", 14, LW, cls="fade", d=0.1),
    txt(16, 56, "look at every number", 13, MUT, anchor="start", cls="fade", d=c_scan),
    f'<rect class="grow" style="--d:{c_scan + 0.1:.2f}s" x="16" y="62" width="328" height="22" rx="5" fill="{CORAL}"/>',
    bold(344, 106, "up to 5,000 looks", 14, CORAL, anchor="end", cls="fade", d=c_scan + 0.9),
    txt(16, 136, "find the turn, then search", 13, MUT, anchor="start", cls="fade", d=c_two),
    f'<rect class="grow" style="--d:{c_two + 0.1:.2f}s" x="16" y="142" width="4" height="22" rx="2" fill="{LIME}"/>',
    bold(28, 160, "at most 26 looks", 14, LIME, anchor="start", cls="fade", d=c_two + 0.9),
    txt(16, 216, "one pass", 13, MUT, anchor="start", cls="fade", d=c_one),
    f'<rect class="grow" style="--d:{c_one + 0.1:.2f}s" x="16" y="222" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    bold(28, 240, "at most 13 looks", 14, LIME, anchor="start", cls="fade", d=c_one + 0.9),
    caption("Bars drawn to scale.", c_mem + 0.8, y=280, color=MUT),
])

# ---------- Watch out: a strict test ----------
T = "Test the sorted half with less than or equal."
BUG = [6, 2]
assert solution.search(BUG, 2) == 1 and solution.search_bug(BUG, 2) == -1
b_list = at(T, "Take", default=0.4)
b_same = at(T, "same", default=5.5)
b_strict = at(T, "strict", default=8.5)
b_trust = at(T, "trusts", default=12.0)
RY = 62
bw, bg_, bh = 56, 8, 48
bx = lambda i: X(i, 2, bw, bg_)
bc = lambda i: CX(i, 2, bw, bg_)
wo = [bold(180, 30, "looking for 2", 15, LW, cls="fade", d=b_list),
      f'<g class="up" style="--d:{b_list:.2f}s">{row(RY, BUG, w=bw, gap=bg_, h=bh, fs=22)}</g>',
      f'<g class="fade" style="--d:{b_same:.2f}s">{ring(bx(0), RY, bw, bh, LIME)}{txt(bc(0), RY + 68, "low and mid", 13, LIME, extra=" font-weight=\"600\"")}</g>']
for k, (lab, sts, res, col, d) in enumerate([
        ("first ≤ mid", ["off", "hit"], "6 ≤ 6: left half in order. low moves. 2 found ✓", LIME, b_same + 1.0),
        ("first < mid", ["on", "bad"], "6 < 6 is false: right half trusted, 2 dropped ✗", CORAL, b_strict)]):
    y = 150 + k * 66
    wo.append(txt(16, y + 22, lab, 14, col, anchor="start", extra=' class="code" font-weight="600"', cls="fade", d=d))
    wo += [cell(150 + i * 50, y, 44, 34, BUG[i], sts[i], 18, "fade", d + 0.3) for i in range(2)]
    wo.append(txt(16, y + 48, res, 13, col, anchor="start", extra=' font-weight="600"', cls="fade", d=d + 0.9))
figs["WatchOut"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
