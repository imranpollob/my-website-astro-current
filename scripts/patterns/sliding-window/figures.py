"""Generate the sliding-window short's figures (inner SVG only, no braces).

Walk timings come from the narration's word timings in
public/shorts/sliding-window/audio/manifest.json, so re-running this after
`npm run narrate -- sliding-window` re-syncs every walk to the voice.
"""
import json, os, re, sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NUMS, K = [3, 1, 4, 6, 2, 5, 1], 3
WORD = "abcbade"
X0, W, GAP = 16, 40, 8
STEP = W + GAP  # 48: distance between cell centres in a full row
MINUS = "\u2212"

# ---------- narration word timings ----------
MAN = json.load(open(os.path.join(ROOT, "public/shorts/sliding-window/audio/manifest.json")))

def words(card):
    c = MAN["cards"][card - 1]
    toks = c["text"].split()
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    return [(re.sub(r"[^a-z]", "", t.lower()), s) for t, (s, e) in zip(toks, c["words"])]

def at(card, word, n=1, after=0.0):
    """Start time of the n-th occurrence of word on card (1-based), counting only after `after` seconds."""
    hits = [s for w, s in words(card) if w == word and s >= after]
    assert len(hits) >= n, (card, word, n)
    return round(hits[n - 1], 2)

# ---------- helpers (from Part 1) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d}s"' if cls else ""
    return (f'<g{a}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')

def cx(i):
    return X0 + i * STEP + W / 2

def row(y, vals=NUMS, states=None, h=48, fs=18, cls="", d=None, only=None):
    states = states or ["on"] * len(vals)
    idx = only if only is not None else range(len(vals))
    body = "\n".join(cell(X0 + i * STEP, y, W, h, vals[i], states[i], fs) for i in idx)
    return f'<g class="{cls}" style="--d:{d}s">\n{body}\n</g>' if cls else body

def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def walk(inner, hops):
    """inner is drawn at its final place; hops: (delay, dx) per hop, dx = offset before that hop."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out

def swap(x, y, values, times, fs=26, fills=LW, anchor="middle", weight="600"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on. fills: one colour or a list."""
    fills = fills if isinstance(fills, list) else [fills] * len(values)
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        el = (f'<text class="fade code" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" '
              f'font-weight="{weight}" fill="{fills[k]}">{esc(v)}</text>')
        if k < len(values) - 1:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)

def frame(i, y, h=48, n=K, color=LIME, width=3):
    """A rounded outline around n cells starting at cell i."""
    return (f'<rect x="{X0 + i * STEP - 5}" y="{y - 5}" width="{n * STEP - GAP + 10}" height="{h + 10}" rx="10" '
            f'fill="none" stroke="{color}" stroke-width="{width}"/>')

def ptr_up(x, y, label, color=LIME):
    """Triangle under a cell pointing up, label below."""
    return (f'<path d="M{x:g} {y} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 30}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')

def ptr_down(x, y, label, color=LIME):
    """Triangle above a cell pointing down (tip at y), label above."""
    return (f'<path d="M{x:g} {y} l-8 -12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y - 18}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')

def wrap(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), notes=()):
    """lines: list of (indent_level, [(text, color), ...]). notes: (line, text) shown at the right."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    t_hl = d0 + 0.12 * len(lines) + 0.3
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{t_hl:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    for i, note in notes:
        out.append(txt(342, y0 + 44 + i * lh, note, 13, MUT, anchor="end", cls="fade", d=t_hl + 0.3))
    return "\n".join(out)

def check_code(lines, func):
    """The code on a card must match the tested file line for line."""
    src = open(os.path.join(HERE, "sliding_window.py")).read()
    block = re.search(rf"^def {func}\(.*?(?=^\S|\Z)", src, re.S | re.M).group(0).rstrip().split("\n")
    shown = ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines]
    assert shown == block, "\n".join(f"{a!r}\n{b!r}" for a, b in zip(shown, block) if a != b)

K_ = LIME  # keyword colour
figs = {}

# ---------- Cover: the best window, framed; the frame slides in ----------
figs["Cover"] = "\n".join([
    txt(180, 52, "a running sum, one pass", 13, MUT, cls="fade", d=0.2),
    row(96),
    walk(frame(3, 96), [(0.5, -STEP), (0.9, -STEP), (1.3, -STEP)]),
    f'<path class="draw" style="--d:1.7s" pathLength="1" d="M{cx(3) - 20:g} 178 H{cx(5) + 20:g} m-8 -7 l8 7 l-8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>',
    caption("In on the right, out on the left.", 2.0, y=236),
])

# ---------- The question ----------
figs["TheQuestion"] = "\n".join([
    txt(180, 40, "seven numbers", 13, MUT, cls="fade", d=0.2),
    row(56, cls="up", d=0.3),
    f'<rect class="fade" style="--d:.9s" x="{X0 - 5}" y="51" width="{3 * STEP - GAP + 10}" height="58" rx="10" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="6 5"/>',
    txt(cx(1), 134, "three in a row", 13, MUT, cls="fade", d=1.0),
    f'<g class="pop" style="--d:1.4s"><rect x="60" y="158" width="240" height="56" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
    f'<text x="180" y="194" text-anchor="middle" class="code" font-size="22" font-weight="600" fill="{LW}">? + ? + ? = <tspan fill="{LIME}">max</tspan></text></g>',
    caption("Which three neighbours add up to the most?", 2.0, y=262),
])

# ---------- The obvious way: five windows, each added from scratch ----------
ew = []
for k in range(5):
    y = 10 + k * 38
    states = []
    for i in range(7):
        if k <= i < k + K:
            states.append("bad" if k > 0 and i < k + K - 1 else "on")
        else:
            states.append("panel")
    cells = "\n".join(cell(16 + i * 32, y, 28, 30, NUMS[i], st, 14) for i, st in enumerate(states))
    s = sum(NUMS[k:k + K])
    ew.append(f'<g class="up" style="--d:{0.3 + 0.4 * k:.1f}s">\n{cells}\n'
              f'<text x="250" y="{y + 21}" class="code" font-size="15" font-weight="600" fill="{LW}">= {s}</text></g>')
ew += [
    f'<text class="fade" style="--d:2.5s" x="180" y="222" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">'
    f'15 additions, <tspan fill="{CORAL}">8 of them repeats</tspan></text>',
    txt(180, 248, "100,000 numbers, window of 1,000:", 13, MUT, cls="fade", d=2.9),
    txt(180, 272, "about 100,000,000 additions", 15, CORAL, extra=' font-weight="600"', cls="fade", d=3.2),
]
figs["EveryWindow"] = "\n".join(ew)

# ---------- Think first: two neighbouring windows overlap ----------
figs["Overlap"] = "\n".join([
    txt(16, 34, "first window", 13, MUT, anchor="start", cls="fade", d=0.2),
    row(42, h=44, only=range(0, 3), cls="up", d=0.2),
    txt(196, 71, "sum 8", 16, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.5),
    txt(cx(1) - 20, 140, "next window", 13, MUT, anchor="start", cls="fade", d=0.7),
    row(148, h=44, only=range(1, 4), cls="up", d=0.7),
    txt(244, 177, "sum ?", 16, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=1.0),
    *[f'<path class="draw" style="--d:1.3s" pathLength="1" d="M{cx(i):g} 92 V122" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="4 4"/>' for i in (1, 2)],
    txt(cx(2) + 30, 112, "shared", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=1.5),
    wrap("pop", 2.0, cell(X0, 42, W, 44, 3, "bad")),
    txt(cx(0), 112, "leaves", 13, CORAL, extra=' font-weight="600"', cls="fade", d=2.1),
    wrap("pop", 2.4, cell(X0 + 3 * STEP, 148, W, 44, 6, "hit")),
    txt(cx(3), 214, "enters", 13, LIME, extra=' font-weight="600"', cls="fade", d=2.5),
    caption("Two shared. One leaves, one enters.", 3.0, y=262),
])

# ---------- The idea: one slide, synced to card 6 ----------
C = 6
t_keep = at(C, "running") - 0.2          # "Keep a running sum": frame and sum 8 show
t_slide = at(C, "slide", after=t_keep)   # "To slide one step": frame hops (the title also says "slide")
t_add = at(C, "add")                     # "add the number that enters"
t_sub = at(C, "subtract")                # "subtract the number that leaves"
t_eq = at(C, "eight")                    # "Eight, plus six, minus three, makes eleven."
t_11 = at(C, "eleven")
RY = 64
figs["Slide"] = "\n".join([
    txt(180, 30, "window of 3", 13, MUT, cls="fade", d=0.2),
    row(RY),
    wrap("fade", t_keep, walk(frame(1, RY), [(t_slide, -STEP)])),
    wrap("fade", t_add, cell(X0 + 3 * STEP, RY, W, 48, 6, "hit")),
    txt(cx(3), 146, "+6", 16, LIME, extra=' font-weight="600"', cls="pop", d=t_add),
    wrap("fade", t_sub, cell(X0, RY, W, 48, 3, "off")),
    txt(cx(0), 146, MINUS + "3", 16, CORAL, extra=' font-weight="600"', cls="pop", d=t_sub),
    wrap("fade", t_keep, f'<rect x="80" y="168" width="200" height="76" rx="12" fill="{P}"/>'
         + txt(180, 190, "running sum", 13, MUT)),
    swap(180, 228, ["8", "8 + 6 = 14", f"14 {MINUS} 3 = 11", "11"], [t_keep, t_add, t_sub, t_11], fs=24,
         fills=[LW, LW, LW, LIME]),
    caption(f"8 + 6 {MINUS} 3 = 11. No adding again.", t_eq + 0.2, y=278),
])

# ---------- The walk (fixed): synced to card 7 ----------
C = 7
w0 = at(C, "first")                      # "Start with the first three": frame shows
t_s = [at(C, "eight"), at(C, "eleven"), at(C, "twelve"), at(C, "thirteen"), at(C, "eight", 2)]
t_best = at(C, "best")
t_end = at(C, "thirteen", 2)
sums = [sum(NUMS[i:i + K]) for i in range(5)]
bests = [max(sums[:i + 1]) for i in range(5)]
assert sums == [8, 11, 12, 13, 8] and bests == [8, 11, 12, 13, 13]
RY = 70
tw = [txt(180, 28, "window", 13, MUT, anchor="end", cls="fade", d=w0),
      swap(186, 28, [f"{i + 1} of 5" for i in range(5)], [w0] + t_s[1:], fs=13, fills=MUT, anchor="start"),
      row(RY),
      wrap("fade", w0, walk(frame(4, RY), [(t, -STEP) for t in t_s[1:]]))]
# per slide: + under the entering cell, minus under the leaving cell, gone at the next slide
for s in range(1, 5):
    enter, leave = s + K - 1, s - 1
    marks = (txt(cx(enter), 146, f"+{NUMS[enter]}", 16, LIME, extra=' font-weight="600"')
             + txt(cx(leave), 146, f"{MINUS}{NUMS[leave]}", 16, CORAL, extra=' font-weight="600"'))
    el = wrap("fade", t_s[s], marks)
    tw.append(wrap("out", (t_s[s + 1] if s < 4 else t_end) - 0.05, el))
tw += [
    wrap("fade", w0, f'<rect x="24" y="166" width="148" height="84" rx="12" fill="{P}"/><rect x="188" y="166" width="148" height="84" rx="12" fill="{P}"/>'
         + txt(98, 190, "sum", 13, MUT) + txt(262, 190, "best so far", 13, MUT)),
    swap(98, 232, [str(v) for v in sums], t_s, fs=26),
    swap(262, 232, [str(v) for v in bests[:4]], t_s[:4], fs=26, fills=[LW, LW, LW, LIME]),
    wrap("pop", t_best, f'<rect x="188" y="166" width="148" height="84" rx="12" fill="none" stroke="{LIME}" stroke-width="2"/>'),
    wrap("pop", t_end, "".join(cell(X0 + i * STEP, RY, W, 48, NUMS[i], "hit") for i in range(3, 6))),
    txt(cx(4), 146, "best window", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_end),
    caption(f"Best window: 6 + 2 + 5 = 13.", t_end + 0.3, y=282),
]
figs["Trace"] = "\n".join(tw)

# ---------- The cost: bars to scale, n = 100,000, window 1,000 ----------
slow, fast = 99_001_000, 199_000
fast_w = max(2, round(328 * fast / slow))
figs["Cost"] = "\n".join([
    txt(180, 28, "100,000 numbers, window of 1,000", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 66, "every window from scratch", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="74" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 120, "about 100,000,000 steps", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.2),
    txt(16, 156, "sliding window", 13, MUT, anchor="start", cls="fade", d=1.5),
    f'<rect class="grow" style="--d:1.6s" x="16" y="164" width="{fast_w}" height="24" rx="1" fill="{LIME}"/>',
    txt(28, 182, "under 200,000 steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=1.8),
    txt(180, 226, "each number: in once, out at most once", 14, LW, extra=' font-weight="600"', cls="fade", d=2.2),
    caption("Drawn to scale. The thin bar is rounded up.", 2.6, y=270, color=MUT),
])

# ---------- Code: max window sum. Must match sliding_window.py exactly. ----------
CODE_SUM = [
    (0, [("def ", K_), ("max_window_sum(nums, k):", LW)]),
    (1, [("total = sum(nums[:k])", LW)]),
    (1, [("best = total", LW)]),
    (1, [("for ", K_), ("right ", LW), ("in ", K_), ("range(k, len(nums)):", LW)]),
    (2, [("total += nums[right]", LIME)]),
    (2, [("total -= nums[right - k]", LIME)]),
    (2, [("best = max(best, total)", LW)]),
    (1, [("return ", K_), ("best", LW)]),
]
check_code(CODE_SUM, "max_window_sum")
figs["CodeSum"] = code_window(CODE_SUM, y0=24, hl=(4, 5), notes=((4, "enters"), (5, "leaves"))) + "\n" + \
    caption("Two lines slide the window.", 2.2, y=276)

# ---------- Variable window helpers ----------
def letter_walk(events, y, h=48):
    """events: list of (t, left, right, bad) in time order. Draws base cells, the window overlays,
    and the left and right pointers. Cell states: panel (not reached), on (in window),
    bad (part of a repeat), off (left behind)."""
    n = len(WORD)
    hist = [[(0.0, "panel")] for _ in range(n)]
    for t, l, r, bad in events:
        for i in range(n):
            st = "off" if i < l else ("bad" if i in bad else ("on" if i <= r else "panel"))
            if hist[i][-1][1] != st:
                hist[i].append((t, st))
    parts = [cell(X0 + i * STEP, y, W, h, c, "panel") for i, c in enumerate(WORD)]
    for i in range(n):
        segs = hist[i]
        for k, (t, st) in enumerate(segs):
            if st == "panel":
                continue
            el = wrap("fade", t, cell(X0 + i * STEP, y, W, h, WORD[i], st))
            if k + 1 < len(segs):
                el = wrap("out", segs[k + 1][0] - 0.02, el)
            parts.append(el)
    t0 = events[0][0]
    lh = [(t, -STEP) for (t, l, r, b), (_, pl, _, _) in zip(events[1:], events) if l > pl]
    rh = [(t, -STEP) for (t, l, r, b), (_, _, pr, _) in zip(events[1:], events) if r > pr]
    assert all(e[1] - p[1] in (0, 1) and e[2] - p[2] in (0, 1) for p, e in zip(events, events[1:]))
    L, R = events[-1][1], events[-1][2]
    parts.append(wrap("fade", t0, walk(ptr_down(cx(R), y - 4, "right"), rh)))
    parts.append(wrap("fade", t0, walk(ptr_up(cx(L), y + h + 4, "left", LW), lh)))
    return "\n".join(parts)

# ---------- A second shape: grow, then shrink (card 10) ----------
C = 10
g = at(C, "grows")
g_step = 0.45
rep = at(C, "repeat")
sh = at(C, "shrinks")
gone = at(C, "gone")
ev = [(g, 0, 0, set()), (g + g_step, 0, 1, set()), (g + 2 * g_step, 0, 2, set()),
      (rep, 0, 3, {1, 3}), (sh, 1, 3, {1, 3}), (gone - 0.2, 2, 3, set())]
RY = 70
figs["GrowShrink"] = "\n".join([
    txt(180, 22, "longest stretch with no repeats", 13, MUT, cls="fade", d=0.2),
    letter_walk(ev, RY),
    swap(180, 186, ["grow on the right", "a repeat comes in", "shrink on the left", "repeat gone"],
         [g, rep, sh, gone - 0.2], fs=15, fills=[LIME, CORAL, LW, LIME]),
    caption("Grow on the right. Shrink on the left.", gone + 0.4, y=262),
])

# ---------- Why it works: windows still holding the old copy all repeat ----------
RY = 52
ro = [txt(180, 18, "a repeat came in", 13, MUT, cls="fade", d=0.1),
      row(RY, list(WORD[:4]), ["on", "bad", "on", "bad"], only=range(4)),
      row(RY, list(WORD), ["panel"] * 7, only=range(4, 7))]
spans = [(0, "repeat ✗", CORAL, "bad"), (1, "repeat ✗", CORAL, "bad"), (2, "no repeat ✓", LIME, "hit")]
for k, (start, label, col, _) in enumerate(spans):
    y = 120 + k * 32
    d = 0.6 + 0.5 * k
    x1, x2 = X0 + start * STEP, X0 + 3 * STEP + W
    ro.append(f'<g class="up" style="--d:{d:.1f}s"><rect x="{x1}" y="{y}" width="{x2 - x1}" height="22" rx="6" fill="{col}" opacity=".9"/>'
              f'<text x="{x1 + 8}" y="{y + 16}" class="code" font-size="13" font-weight="600" fill="{INK if col == CORAL else G}">{" ".join(WORD[start:4])}</text>'
              f'<text x="{x2 + 10}" y="{y + 16}" font-size="13" font-weight="600" fill="{col}">{esc(label)}</text></g>')
ro += [
    txt(180, 238, "start at a or the old b: always a repeat", 13, LW, cls="fade", d=2.2),
    wrap("fade", 2.6, cell(X0, RY, W, 48, "a", "off") + cell(X0 + STEP, RY, W, 48, "b", "off")),
    wrap("fade", 2.6, walk(ptr_up(cx(2), RY + 52, "", LW), [(2.7, -STEP), (3.1, -STEP)])),
    caption("Drop those starts for good.", 3.4, y=272),
]
figs["RuleOut"] = "\n".join(ro)

# ---------- The walk (variable): synced to card 12 ----------
C = 12
e1 = at(C, "one", after=at(C, "grows"))  # "grows to one, two, three" (the title and "one by one" come first)
e2, e3 = at(C, "two"), at(C, "three")
e4 = at(C, "repeat")
e5 = at(C, "drops")
e6 = at(C, "gone") - 0.1
e7, e8, e9 = at(C, "three", 2), at(C, "four"), at(C, "five")
t_long = at(C, "longest")
ev = [(e1, 0, 0, set()), (e2, 0, 1, set()), (e3, 0, 2, set()), (e4, 0, 3, {1, 3}), (e5, 1, 3, {1, 3}),
      (e6, 2, 3, set()), (e7, 2, 4, set()), (e8, 2, 5, set()), (e9, 2, 6, set())]
times = [e[0] for e in ev]
lens = [r - l + 1 for _, l, r, _ in ev]
best = []
for (t, l, r, bad), n in zip(ev, lens):
    best.append(max(best[-1] if best else 0, n if not bad else 0))
assert lens == [1, 2, 3, 4, 3, 2, 3, 4, 5] and best == [1, 2, 3, 3, 3, 3, 3, 4, 5]
notes = ["a is new", "b is new", "c is new", "b repeats", "drop a, still a repeat", "drop b: no repeat", "a is new again", "d is new", "e is new"]
note_fill = [LW, LW, LW, CORAL, CORAL, LIME, LW, LW, LW]
RY = 60
figs["TraceLetters"] = "\n".join([
    letter_walk(ev, RY),
    swap(180, 166, notes + ["longest: c b a d e"], times + [t_long], fs=14, fills=note_fill + [LIME], weight="600"),
    wrap("fade", e1, f'<rect x="24" y="182" width="148" height="80" rx="12" fill="{P}"/><rect x="188" y="182" width="148" height="80" rx="12" fill="{P}"/>'
         + txt(98, 204, "window length", 13, MUT) + txt(262, 204, "longest so far", 13, MUT)),
    swap(98, 244, [str(n) for n in lens], times, fs=24, fills=[CORAL if b else LW for _, _, _, b in ev]),
    swap(262, 244, ["1", "2", "3", "4", "5"], [e1, e2, e3, e8, e9], fs=24, fills=[LW, LW, LW, LW, LIME]),
    caption("Five letters, found in one pass.", t_long + 0.4, y=286),
])

# ---------- Both edges only move right ----------
figs["Edges"] = "\n".join([
    row(24, list(WORD), h=40),
    f'<path class="draw" style="--d:.4s" pathLength="1" d="M{cx(0):g} 86 H{cx(6) + 6:g} m-8 -7 l8 7 l-8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>',
    *[f'<circle class="pop" style="--d:{0.4 + 0.12 * i:.2f}s" cx="{cx(i):g}" cy="86" r="4" fill="{LIME}"/>' for i in range(7)],
    txt(16, 110, "right edge: 7 letters in", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=1.2),
    f'<path class="draw" style="--d:1.5s" pathLength="1" d="M{cx(0):g} 132 H{cx(2) + 6:g} m-8 -7 l8 7 l-8 7" fill="none" stroke="{LW}" stroke-width="3" stroke-linecap="round"/>',
    *[f'<circle class="pop" style="--d:{1.5 + 0.12 * i:.2f}s" cx="{cx(i):g}" cy="132" r="4" fill="{LW}"/>' for i in range(3)],
    txt(16, 156, "left edge: 2 letters out", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=2.0),
    txt(180, 196, "n letters: at most 2n moves", 16, LIME, extra=' font-weight="600"', cls="fade", d=2.4),
    txt(180, 230, "every stretch, n = 100,000:", 13, MUT, cls="fade", d=2.8),
    txt(180, 254, "about 5,000,000,000 stretches", 15, CORAL, extra=' font-weight="600"', cls="fade", d=3.0),
    caption("Neither edge ever moves back.", 3.4, y=286),
])

# ---------- Code: longest stretch with no repeats ----------
CODE_UNIQUE = [
    (0, [("def ", K_), ("longest_unique(s):", LW)]),
    (1, [("seen = set()", LW)]),
    (1, [("left = best = ", LW), ("0", LW)]),
    (1, [("for ", K_), ("right, ch ", LW), ("in ", K_), ("enumerate(s):", LW)]),
    (2, [("while ", K_), ("ch ", LW), ("in ", K_), ("seen:", LW)]),
    (3, [("seen.remove(s[left])", LIME)]),
    (3, [("left += 1", LIME)]),
    (2, [("seen.add(ch)", LW)]),
    (2, [("best = max(best, right - left + 1)", LW)]),
    (1, [("return ", K_), ("best", LW)]),
]
check_code(CODE_UNIQUE, "longest_unique")
figs["CodeUnique"] = code_window(CODE_UNIQUE, y0=8, hl=(5, 6), notes=((4, "shrink"), (7, "grow"))) + "\n" + \
    caption("Shrink until the repeat is gone.", 2.2, y=284)

# ---------- Where it shows up: three panels ----------
def panel(y, title, body, d):
    return (f'<g class="up" style="--d:{d}s"><rect x="8" y="{y}" width="344" height="82" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')

def mini(vals, y, states=None, x0=22, w=30, gap=6):
    states = states or ["on"] * len(vals)
    return "".join(cell(x0 + i * (w + gap), y, w, 32, v, s, 14) for i, (v, s) in enumerate(zip(vals, states)))

def mini_frame(i, n, y, color=LIME, x0=22, w=30, gap=6):
    return (f'<rect x="{x0 + i * (w + gap) - 3}" y="{y - 3}" width="{n * (w + gap) - gap + 6}" height="38" rx="7" '
            f'fill="none" stroke="{color}" stroke-width="2.5"/>')

avg = [2, 4, 6, 8, 3]
kinds = list("abacc")
mx = [3, 1, 5, 2, 4]
figs["Variants"] = "\n".join([
    panel(4, "Moving average: newest in, oldest out", mini(avg, 38)
          + wrap("fade", 0.3, walk(mini_frame(1, 3, 38), [(1.0, -36)]))
          + txt(250, 60, "average 6", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=1.2), 0.2),
    panel(96, "At most two kinds of letter", mini(kinds, 130, ["on", "on", "on", "bad", "off"])
          + mini_frame(0, 3, 130)
          + txt(212, 152, "third kind: shrink", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=1.6), 0.9),
    panel(188, "Biggest in every window", mini(mx, 222, ["on", "on", "hit", "on", "on"])
          + mini_frame(1, 3, 222)
          + txt(206, 238, "keeps candidates in a", 13, MUT, anchor="start")
          + txt(206, 256, "double ended queue", 13, MUT, anchor="start"), 1.6),
])

# ---------- Spot it: checklist ----------
items = ["A stretch of neighbours", "In a list or a string", "A fixed size, or a rule to keep", "Longest, shortest or best stretch"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 50
    sp.append(f'<g class="up" style="--d:{0.2 + 0.35 * k:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:1.8s"><rect x="8" y="222" width="344" height="58" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="246" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="268" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">One in, one out: what changes?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
