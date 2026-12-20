"""Generate the two-pointers short's figures (inner SVG only, no braces)."""
import os, sys

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NUMS = [1, 3, 4, 6, 8, 11]

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d}s"' if cls else ""
    return (f'<g{a}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')

def row(y, vals=NUMS, states=None, x0=16, w=48, gap=8, h=48, fs=18, cls="", d=None):
    states = states or ["on"] * len(vals)
    out = [cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states))]
    body = "\n".join(out)
    return f'<g class="{cls}" style="--d:{d}s">\n{body}\n</g>' if cls else body

def cx(i, x0=16, w=48, gap=8):
    return x0 + i * (w + gap) + w / 2

def pointer(x, y, label, color=LIME, cls="pop", d=1.0):
    return (f'<g class="{cls}" style="--d:{d}s"><path d="M{x:g} {y} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 30}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text></g>')

def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.15 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

K = LIME  # keyword colour
figs = {}

# Cover: both ends, arrows inward.
figs["Cover"] = "\n".join([
    row(96),
    pointer(cx(0), 154, "left", d=0.4),
    pointer(cx(5), 154, "right", d=0.4),
    f'<path class="draw" style="--d:.9s" pathLength="1" d="M{cx(0) + 26:g} 168 H150 m-8 -7 l8 7 l-8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>',
    f'<path class="draw" style="--d:.9s" pathLength="1" d="M{cx(5) - 26:g} 168 H210 m8 -7 l-8 7 l8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>',
    txt(180, 62, "sorted list", 13, MUT, cls="fade", d=0.2),
    caption("One pointer at each end, moving in.", 1.4, y=246),
])

# The question.
figs["TheQuestion"] = "\n".join([
    txt(180, 40, "sorted, smallest to largest", 13, MUT, cls="fade", d=0.2),
    row(60, cls="up", d=0.3),
    f'<path class="draw" style="--d:.8s" pathLength="1" d="M40 128 H320 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>',
    f'<g class="pop" style="--d:1.2s"><rect x="90" y="160" width="180" height="56" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
    f'<text x="180" y="196" text-anchor="middle" class="code" font-size="22" font-weight="600" fill="{LW}">? + ? = <tspan fill="{LIME}">10</tspan></text></g>',
    caption("Which two numbers make ten?", 1.8, y=262),
])

# Every pair: 15 chips.
chips, y = [], 46
k = 0
for i in range(6):
    x = 16 + 58 * i
    for j in range(i + 1, 6):
        hit = NUMS[i] + NUMS[j] == 10
        cy_ = 46 + (j - i - 1) * 0
        k += 1
pairs = [(i, j) for i in range(6) for j in range(i + 1, 6)]
for n, (i, j) in enumerate(pairs):
    col, r = i, j - i - 1
    x, yy = 16 + col * 66, 22 + r * 34
    hit = NUMS[i] + NUMS[j] == 10
    fill, ink = (LIME, G) if hit else (P, LW)
    chips.append(f'<g class="pop" style="--d:{0.2 + n * 0.09:.2f}s"><rect x="{x}" y="{yy}" width="60" height="26" rx="6" fill="{fill}"/>'
                 f'<text x="{x + 30}" y="{yy + 18}" text-anchor="middle" class="code" font-size="13" fill="{ink}">{NUMS[i]}+{NUMS[j]}</text></g>')
figs["EveryPair"] = "\n".join(chips + [
    txt(352, 200, "6 numbers: 15 pairs", 14, LW, anchor="end", extra=' font-weight="600"', cls="fade", d=1.8),
    txt(352, 222, "100,000 numbers:", 13, MUT, anchor="end", cls="fade", d=2.2),
    txt(352, 244, "about 5 billion pairs", 15, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=2.4),
])

# Sorted is a lever.
figs["SortedClue"] = "\n".join([
    row(30),
    txt(40, 100, "smallest", 13, MUT, cls="fade", d=0.3),
    txt(320, 100, "largest", 13, MUT, cls="fade", d=0.3),
    f'<g class="up" style="--d:.8s"><rect x="16" y="124" width="328" height="56" rx="10" fill="{P}"/>'
    f'<text x="36" y="158" font-size="15" fill="{LW}">Swap in a bigger number</text>'
    f'<text x="320" y="160" text-anchor="middle" font-size="22" font-weight="600" fill="{LIME}">↑</text></g>',
    f'<g class="up" style="--d:1.4s"><rect x="16" y="190" width="328" height="56" rx="10" fill="{P}"/>'
    f'<text x="36" y="224" font-size="15" fill="{LW}">Swap in a smaller number</text>'
    f'<text x="320" y="226" text-anchor="middle" font-size="22" font-weight="600" fill="{LIME}">↓</text></g>',
    txt(270, 160, "sum", 13, MUT, cls="fade", d=1.1),
    txt(270, 226, "sum", 13, MUT, cls="fade", d=1.7),
    caption("You control the sum.", 2.1, y=280),
])

# Both ends.
figs["BothEnds"] = "\n".join([
    row(40, states=["hit", "on", "on", "on", "on", "hit"]),
    pointer(cx(0), 96, "left", d=0.4),
    pointer(cx(5), 96, "right", d=0.4),
    f'<g class="up" style="--d:1s"><text x="180" y="196" text-anchor="middle" class="code" font-size="26" font-weight="600" fill="{LW}">1 + 11 = <tspan fill="{CORAL}">12</tspan></text></g>',
    txt(180, 226, "target is 10", 14, MUT, cls="fade", d=1.4),
    caption("Too big.", 1.8, y=266, color=CORAL),
])

# Too big: every sum with 11 is over 10.
sums11 = [n + 11 for n in NUMS[:5]]
figs["TooBig"] = "\n".join([
    txt(180, 26, "each number plus 11", 13, MUT, cls="fade", d=0.2),
    row(40, states=["on"] * 5 + ["bad"]),
    *[txt(cx(i), 118, str(s), 18, CORAL, extra=' font-weight="600" class="code"'.replace(' class="code"', ''), cls="pop", d=0.5 + 0.15 * i) for i, s in enumerate(sums11)],
    txt(cx(5), 118, "", 1),
    f'<g class="gone" style="--d:1.6s">{cell(16 + 5 * 56, 40, 48, 48, 11, "bad")}</g>',
    pointer(cx(4), 140, "right", d=2.0),
    f'<path class="draw" style="--d:2.0s" pathLength="1" d="M{cx(5):g} 160 H{cx(4) + 18:g} m8 -7 l-8 7 l8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>',
    txt(180, 218, "all over 10, so 11 is out", 15, LW, extra=' font-weight="600"', cls="fade", d=2.4),
    caption("Drop 11. Move right in.", 2.8, y=262),
])

# Too small: every sum with 1 (partners 3..8) is under 10.
sums1 = [1 + n for n in NUMS[1:5]]
figs["TooSmall"] = "\n".join([
    txt(180, 26, "1 plus each number left", 13, MUT, cls="fade", d=0.2),
    row(40, states=["bad", "on", "on", "on", "on", "off"]),
    *[txt(cx(i + 1), 118, str(s), 18, CORAL, extra=' font-weight="600"', cls="pop", d=0.5 + 0.15 * i) for i, s in enumerate(sums1)],
    f'<g class="gone" style="--d:1.5s">{cell(16, 40, 48, 48, 1, "bad")}</g>',
    pointer(cx(1), 140, "left", d=1.9),
    f'<path class="draw" style="--d:1.9s" pathLength="1" d="M{cx(0):g} 160 H{cx(1) - 18:g} m-8 -7 l8 7 l-8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>',
    txt(180, 218, "all under 10, so 1 is out", 15, LW, extra=' font-weight="600"', cls="fade", d=2.3),
    caption("Drop 1. Move left in.", 2.7, y=262),
])

# Trace: five rows.
steps = [(0, 5, set(), "12", "too big", CORAL), (0, 4, {5}, "9", "too small", CORAL), (1, 4, {0, 5}, "11", "too big", CORAL),
         (1, 3, {0, 4, 5}, "9", "too small", CORAL), (2, 3, {0, 1, 4, 5}, "10", "found ✓", LIME)]
tr = []
for k, (l, r, dropped, s, verdict, col) in enumerate(steps):
    y = 10 + k * 46
    states = []
    for i in range(6):
        if i in dropped: states.append("off")
        elif i in (l, r): states.append("hit" if verdict.startswith("found") else "on")
        else: states.append("panel")
    cells = "\n".join(cell(16 + i * 34, y, 30, 36, NUMS[i], st, 14) for i, st in enumerate(states))
    marks = "".join(f'<rect x="{16 + i * 34}" y="{y + 38}" width="30" height="3" rx="1.5" fill="{LIME}"/>' for i in (l, r))
    tr.append(f'<g class="up" style="--d:{0.3 + k * 0.5:.1f}s">\n{cells}\n{marks}'
              f'<text x="236" y="{y + 24}" class="code" font-size="15" font-weight="600" fill="{LW}">{NUMS[l]}+{NUMS[r]}={s}</text>'
              f'<text x="352" y="{y + 24}" text-anchor="end" font-size="13" font-weight="600" fill="{col}">{verdict.split()[-1] if not verdict.startswith("found") else "✓"}</text></g>')
figs["Trace"] = "\n".join(tr + [caption("4 + 6 = 10, in five steps.", 3.0, y=272)])

# Rule out: order of drops.
drops = [(5, "1"), (0, "2"), (4, "3"), (1, "4")]
ro = [row(60, states=["on"] * 6)]
for k, (i, n) in enumerate(drops):
    d = 0.5 + 0.45 * k
    ro.append(f'<g class="fade" style="--d:{d:.2f}s">{cell(16 + i * 56, 60, 48, 48, NUMS[i], "off")}'
              f'<circle cx="{cx(i):g}" cy="40" r="12" fill="{MID}"/><text x="{cx(i):g}" y="45" text-anchor="middle" font-size="13" font-weight="600" fill="{LW}">{n}</text></g>')
ro.append(f'<g class="pop" style="--d:2.4s">{cell(16 + 2 * 56, 60, 48, 48, 4, "hit")}{cell(16 + 3 * 56, 60, 48, 48, 6, "hit")}</g>')
ro += [txt(180, 150, "step numbers show when each was dropped", 13, MUT, cls="fade", d=0.3),
       txt(180, 196, "one number dropped per step", 15, LW, extra=' font-weight="600"', cls="fade", d=2.6),
       txt(180, 222, "so at most n steps", 15, LW, extra=' font-weight="600"', cls="fade", d=2.9),
       caption("Nothing useful is ever dropped.", 3.2, y=266)]
figs["RuleOut"] = "\n".join(ro)

# Cost bars, n = 100,000.
figs["Cost"] = "\n".join([
    txt(180, 28, "steps for n = 100,000 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 64, "every pair", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="72" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 118, "about 5,000,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.2),
    txt(16, 150, "sort first, n log n", 13, MUT, anchor="start", cls="fade", d=1.4),
    f'<rect class="grow" style="--d:1.5s" x="16" y="158" width="4" height="24" rx="2" fill="{MUT}"/>',
    txt(28, 176, "about 1,700,000", 14, MUT, anchor="start", extra=' font-weight="600"', cls="fade", d=1.7),
    txt(16, 210, "two pointers walk", 13, MUT, anchor="start", cls="fade", d=1.9),
    f'<rect class="grow" style="--d:2s" x="16" y="218" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 236, "under 100,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=2.2),
    caption("Bars drawn to scale.", 2.6, y=280, color=MUT),
])

# Code: pair sum. Must match two_pointers.py exactly.
W = LW
figs["CodePair"] = code_window([
    (0, [("def ", K), ("pair_sum(nums, target):", W)]),
    (1, [("left, right = 0, len(nums) - 1", W)]),
    (1, [("while ", K), ("left &lt; right:".replace("&lt;", "<"), W)]),
    (2, [("total = nums[left] + nums[right]", W)]),
    (2, [("if ", K), ("total == target:", W)]),
    (3, [("return ", K), ("left, right", W)]),
    (2, [("if ", K), ("total < target:", W)]),
    (3, [("left += 1", LIME)]),
    (2, [("else", K), (":", W)]),
    (3, [("right -= 1", LIME)]),
    (1, [("return ", K), ("None", W)]),
], y0=8, h=284, hl=(7, 9))

# Read and write pointers.
before = [1, 1, 2, 3, 3, 4]
after = [1, 2, 3, 4, 3, 4]
moves = [(2, 1), (3, 2), (5, 3)]
rw = [txt(16, 26, "before", 13, MUT, anchor="start"), row(34, before),
      txt(16, 166, "after", 13, MUT, anchor="start"),
      f'<g class="fade" style="--d:2.2s">' + row(174, after, ["hit"] * 4 + ["off"] * 2) + '</g>',
      row(174, after[:1], ["hit"])]
for k, (src, dst) in enumerate(moves):
    d = 0.6 + 0.5 * k
    rw.append(f'<path class="draw" style="--d:{d:.1f}s" pathLength="1" d="M{cx(src):g} 86 L{cx(dst):g} 170" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
rw += [txt(cx(1) - 4, 132, "", 1),
       pointer(cx(4), 228, "writer", d=2.4),
       txt(326, 254, "leftover", 13, MUT, anchor="end", cls="fade", d=2.4),
       caption("4 kept values, no new list.", 2.8, y=290)]
figs["ReadWrite"] = "\n".join(rw)

figs["CodeDedupe"] = code_window([
    (0, [("def ", K), ("dedupe(nums):", W)]),
    (1, [("if not ", K), ("nums:", W)]),
    (2, [("return ", K), ("0", W)]),
    (1, [("write = 1", W)]),
    (1, [("for ", K), ("read ", W), ("in ", K), ("range(1, len(nums)):", W)]),
    (2, [("if ", K), ("nums[read] != nums[write - 1]:", W)]),
    (3, [("nums[write] = nums[read]", LIME)]),
    (3, [("write += 1", LIME)]),
    (1, [("return ", K), ("write", W)]),
], y0=26, hl=(6, 7)) + "\n" + caption("Returns how many values were kept.", 2.4, y=284, color=MUT)

# Variants: three panels.
def panel(y, title, body, d):
    return (f'<g class="up" style="--d:{d}s"><rect x="8" y="{y}" width="344" height="82" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')

pal = "racecar"
pal_cells = "".join(cell(22 + i * 34, 2 + 36, 28, 32, c, "hit" if i in (0, 6) else "on", 15) for i, c in enumerate(pal))
tri = [-4, -1, 0, 1, 3]
tri_states = ["bad", "on", "on", "hit", "hit"]
tri_cells = "".join(cell(22 + i * 38, 2 + 128, 32, 32, v, s, 14) for i, v, s in zip(range(5), tri, tri_states))
sq = [-5, -2, 1, 3]
sq_cells = "".join(cell(22 + i * 38, 2 + 218, 32, 32, v, "hit" if i == 0 else "on", 14) for i, v in enumerate(sq))
figs["Variants"] = "\n".join([
    panel(4, "Palindrome: compare the ends", pal_cells.replace('y="38"', 'y="38"') +
          f'<text x="290" y="60" text-anchor="middle" font-size="13" fill="{MUT}">r = r ✓</text>', 0.2),
    panel(96, "Three that make 0: fix one, then pair", tri_cells +
          f'<text x="226" y="152" font-size="13" fill="{MUT}">fixed</text><rect x="210" y="142" width="10" height="10" rx="2" fill="{CORAL}"/>'
          f'<text x="290" y="152" font-size="13" fill="{MUT}">pair</text><rect x="274" y="142" width="10" height="10" rx="2" fill="{LIME}"/>', 0.9),
    panel(188, "Squares: the biggest is at an end", sq_cells +
          f'<text x="200" y="242" font-size="13" fill="{MUT}">25 beats 9</text>', 1.6),
])

# Spot it: checklist.
items = ["Sorted input", "A pair or triple with a target", "Compare from both ends", "Rearrange in place"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 50
    sp.append(f'<g class="up" style="--d:{0.2 + 0.35 * k:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:1.8s"><rect x="8" y="222" width="344" height="58" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="246" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="268" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">Which item can I safely drop?</text></g>')
figs["SpotIt"] = "\n".join(sp)


# ---------- Walk animations (move / out) ----------
STEP = 56  # distance between cell centres in a full row

def walk(inner, hops):
    """Wrap inner so it starts len(hops) positions away and steps into place.
    hops: list of (delay, dx) in time order; each dx is the offset before that hop."""
    out = inner
    # the earliest hop must be the outermost offset that is removed first: nest latest innermost
    for d, dx in reversed(hops):
        pass
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out

def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        t_el = f'<text class="fade code" style="--d:{t:.2f}s" x="{x}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            t_el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{t_el}</g>'
        parts.append(t_el)
    return "\n".join(parts)

def ptr(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 30}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')

# Too big: sums with 11 pop in, 11 dims, right pointer steps in.
figs["TooBig"] = "\n".join([
    txt(180, 26, "each number plus 11", 13, MUT, cls="fade", d=0.2),
    row(40, NUMS[:5]),
    f'<g class="gone" style="--d:1.7s">{cell(16 + 5 * 56, 40, 48, 48, 11, "bad")}</g>',
    *[txt(cx(i), 120, str(s), 18, CORAL, extra=' font-weight="600"', cls="pop", d=0.5 + 0.18 * i) for i, s in enumerate(sums11)],
    walk(ptr(cx(4), 140, "right"), [(2.1, STEP)]),
    txt(180, 218, "all over 10, so 11 is out", 15, LW, extra=' font-weight="600"', cls="fade", d=2.5),
    caption("Drop 11. Move right in.", 2.9, y=262),
])

figs["TooSmall"] = "\n".join([
    txt(180, 26, "1 plus each number left", 13, MUT, cls="fade", d=0.2),
    f'<g class="gone" style="--d:1.6s">{cell(16, 40, 48, 48, 1, "bad")}</g>',
    row(40, NUMS[1:5], x0=16 + 56),
    cell(16 + 5 * 56, 40, 48, 48, 11, "off"),
    *[txt(cx(i + 1), 120, str(s), 18, CORAL, extra=' font-weight="600"', cls="pop", d=0.5 + 0.18 * i) for i, s in enumerate(sums1)],
    ptr(cx(4), 140, "right", MUT),
    walk(ptr(cx(1), 140, "left"), [(2.0, -STEP)]),
    txt(180, 218, "all under 10, so 1 is out", 15, LW, extra=' font-weight="600"', cls="fade", d=2.4),
    caption("Drop 1. Move left in.", 2.8, y=262),
])

# The walk: one row, pointers step inward, dropped numbers dim, the sum updates.
# Synced to the narration's word timings (manifest card 9): "Compare" 2.3s, "Twelve" 4.2,
# "nine" 5.3, "eleven" 6.2, "nine" 7.1, "four plus six" 8.5, "ten" 9.5.
T0 = 2.4
t = [2.4, 5.2, 6.1, 7.0, 8.4]                 # when each comparison shows
vt = [4.3, 5.4, 6.35, 7.25, 9.4]              # when each verdict shows (on the spoken word)
moves_t = [4.75, 5.7, 6.6, 7.9]               # when the pointer moves after comparison k
# comparison k: (l, r) = (0,5) (0,4) (1,4) (1,3) (2,3); after k: 0 R, 1 L, 2 R, 3 L
drop_cell = {0: 5, 1: 0, 2: 4, 3: 1}
walk_parts = [row(56)]
for k, i in drop_cell.items():
    walk_parts.append(f'<g class="fade" style="--d:{moves_t[k] - 0.1:.2f}s">{cell(16 + i * 56, 56, 48, 48, NUMS[i], "off")}</g>')
walk_parts.append(f'<g class="pop" style="--d:{vt[4]:.2f}s">{cell(16 + 2 * 56, 56, 48, 48, 4, "hit")}{cell(16 + 3 * 56, 56, 48, 48, 6, "hit")}</g>')
# left pointer: ends at 2, hops at moves_t[1] (0->1) and moves_t[3] (1->2)
walk_parts.append(walk(ptr(cx(2), 112, "left"), [(moves_t[1], -STEP), (moves_t[3], -STEP)]))
# right pointer: ends at 3, hops at moves_t[0] (5->4) and moves_t[2] (4->3)
walk_parts.append(walk(ptr(cx(3), 112, "right"), [(moves_t[0], STEP), (moves_t[2], STEP)]))
sums = ["1 + 11 = 12", "1 + 8 = 9", "3 + 8 = 11", "3 + 6 = 9", "4 + 6 = 10"]
verdicts = ["too big: drop 11", "too small: drop 1", "too big: drop 8", "too small: drop 3", "found it ✓"]
walk_parts.append(f'<rect class="fade" style="--d:{T0 - 0.2:.2f}s" x="40" y="170" width="280" height="84" rx="12" fill="{P}"/>')
walk_parts.append(swap_text(180, 204, sums, t, fs=22, final_fill=LIME))
for k, v in enumerate(verdicts):
    last = k == len(verdicts) - 1
    el = f'<text class="fade code" style="--d:{vt[k]:.2f}s" x="180" y="236" text-anchor="middle" font-size="14" font-weight="600" fill="{LIME if last else CORAL}">{esc(v)}</text>'
    walk_parts.append(el if last else f'<g class="out" style="--d:{t[k + 1] - 0.05:.2f}s">{el}</g>')
walk_parts.append(txt(180, 30, "target 10", 14, MUT, extra=' font-weight="600"', cls="fade", d=0.2))
# step counter
walk_parts.append(swap_text(332, 30, ["1", "2", "3", "4", "5"], t, fs=14, fill=MUT))
walk_parts.append(txt(312, 30, "step", 13, MUT, anchor="end", cls="fade", d=T0))
walk_parts.append(caption("Five steps instead of fifteen pairs.", 10.0, y=284))
figs["Trace"] = "\n".join(walk_parts)

# Reader and writer, in place: [1,1,2,3,3,4] becomes [1,2,3,4 | 3,4].
vals = [1, 1, 2, 3, 3, 4]
R0, RDT = 6.0, 1.4  # stepping starts on "A reader pointer visits every number" (6.0s)
rt = {r: R0 + (r - 1) * RDT for r in range(1, 6)}   # reader arrives at index r
copies = {2: 1, 3: 2, 5: 3}                            # read index -> write index
rw = []
rw.append("\n".join(cell(16 + i * 56, 70, 48, 48, "", "on") for i in range(6)))
# cell values: some change when a copy lands
for i, v in enumerate(vals):
    landing = [r for r, w in copies.items() if w == i]
    if landing:
        tc = rt[landing[0]] + 0.45
        rw.append(swap_text(cx(i), 101, [str(v), str(vals[landing[0]])], [0.3, tc], fs=18, fill=G))
    else:
        rw.append(f'<text class="fade code" style="--d:.3s" x="{cx(i):g}" y="101" text-anchor="middle" font-size="18" font-weight="600" fill="{G}">{v}</text>')
# kept cells turn lime when written (cell 0 is kept from the start)
rw.append(f'<rect class="fade" style="--d:.5s" x="16" y="114" width="48" height="4" rx="2" fill="{LIME}"/>')
for r, w in copies.items():
    rw.append(f'<rect class="fade" style="--d:{rt[r] + 0.45:.2f}s" x="{16 + w * 56}" y="114" width="48" height="4" rx="2" fill="{LIME}"/>')
# leftovers dim at the end
end = rt[5] + 1.0
rw.append(f'<g class="fade" style="--d:{end:.2f}s"><rect x="{16 + 4 * 56}" y="70" width="104" height="48" rx="6" fill="{G}" opacity=".6"/></g>')
# writer above the row: starts at 1, moves to 2, 3, 4 after each copy
w_hops = [(rt[r] + 0.75, -STEP) for r in sorted(copies)]
writer = (f'<path d="M{cx(4):g} 62 l-8 -12 h16 z" fill="{LIME}"/>'
          f'<text x="{cx(4):g}" y="42" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">write</text>')
rw.append(f'<g class="fade" style="--d:.4s">{walk(writer, w_hops)}</g>')
# reader below the row: starts at 1, steps to 5
r_hops = [(rt[r], -STEP) for r in range(2, 6)]
reader = ptr(cx(5), 126, "read", LW)
rw.append(f'<g class="fade" style="--d:.4s">{walk(reader, r_hops)}</g>')
notes = ["1 = 1: skip", "2 is new: copy", "3 is new: copy", "3 = 3: skip", "4 is new: copy", "4 kept, no new list"]
note_t = [rt[r] + 0.2 for r in range(1, 6)] + [end]
rw.append(f'<rect class="fade" style="--d:.6s" x="40" y="184" width="280" height="52" rx="12" fill="{P}"/>')
rw.append(swap_text(180, 216, notes, note_t, fs=15, fill=LW, final_fill=LIME))
rw.append(caption("Reader scans. Writer keeps.", end + 0.4, y=274))
figs["ReadWrite"] = "\n".join(rw)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
