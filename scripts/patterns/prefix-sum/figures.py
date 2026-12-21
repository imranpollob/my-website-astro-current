"""Generate the prefix-sum short's figures (inner SVG only, no braces).

    python3 -I scripts/patterns/prefix-sum/figures.py src/components/shorts/figures/prefix-sum

The numbers come from the tested module prefix_sum.py. The walk timings come from the narration's
word timings (public/shorts/prefix-sum/audio/manifest.json) when it exists.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from prefix_sum import build_prefix, count_subarrays, build_prefix_2d, rect_sum  # noqa: E402

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

NUMS = [2, 4, 1, 5, 3, 6]
PRE = build_prefix(NUMS)                       # 0 2 6 7 12 15 21
CNUMS, TARGET = [3, 1, -1, 3, 2], 3
CPRE = build_prefix(CNUMS)                     # 0 3 4 3 6 8
GRID = [[2, 1, 3, 1], [1, 4, 2, 2], [4, 2, 5, 1]]
GPRE = build_prefix_2d(GRID)
assert PRE == [0, 2, 6, 7, 12, 15, 21] and CPRE == [0, 3, 4, 3, 6, 8]
assert count_subarrays(CNUMS, TARGET) == 4 and rect_sum(GPRE, 1, 1, 2, 2) == 13

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "prefix-sum", "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None
missing = []


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(card, phrase, occ=1, default=1.0, end=False):
    """Start time (or end time) of a phrase in a card's narration. Card 1 is the cover."""
    if not MAN:
        missing.append(phrase)
        return default
    c = MAN["cards"][card - 1]
    toks = [_norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    p = [_norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (card, phrase, hits)
    i = hits[occ - 1]
    return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def num(v):
    """Display a number with a real minus sign."""
    return str(v).replace("-", "−")


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(num(v))}</text></g>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=15, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def walk(inner, hops):
    """Start len(hops) positions away and step into place. hops: (delay, dx) in time order."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out


def swap(x, y, values, times, fs=22, fills=None, fill=LW, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    fills = fills or [fill] * len(values)
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        el = (f'<text class="fade code" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" '
              f'font-size="{fs}" font-weight="600" fill="{fills[k]}">{esc(v)}</text>')
        if k < len(values) - 1:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def flash(body, t_in, t_out=None):
    """Visible from t_in, gone at t_out (if given)."""
    el = g("fade", t_in, body)
    return g("out", t_out - 0.05, el) if t_out is not None else el


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if not parts:
            continue
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def bracket(x1, x2, y, color=LIME, up=False, cls="draw", d=0.0, sw=2.5):
    v = -8 if up else 8
    return (f'<path class="{cls}" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y - v:g} V{y:g} H{x2:g} V{y - v:g}" '
            f'fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


# ---------- the six-number row and its seven totals ----------
SP, CW, CH = 50, 42, 42


def cx(i):          # centre of number i (0-based)
    return 55 + SP * i


def bx(j):          # boundary j: before number j, after j numbers
    return 30 + SP * j


def nums_row(y, states=None, vals=NUMS, fs=18):
    states = states or ["on"] * len(vals)
    return "\n".join(cell(cx(i) - CW / 2, y, CW, CH, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))


def pos_labels(y, n=6, d=None):
    body = "".join(txt(cx(i), y, str(i + 1), 13, MUT) for i in range(n))
    return g("fade", d, body) if d is not None else body


def chip(j, y, v, state="panel", w=36, h=30, fs=15):
    return cell(bx(j) - w / 2, y, w, h, v, state, fs)


def chips(y, vals=PRE, states=None):
    states = states or ["panel"] * len(vals)
    return "\n".join(chip(j, y, v, s) for j, (v, s) in enumerate(zip(vals, states)))


def ring(j, y, color, w=36, h=30):
    return f'<rect x="{bx(j) - w / 2 - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="8" fill="none" stroke="{color}" stroke-width="2.5"/>'


def ticks(y1, y2, js=range(7), color=MID):
    return "".join(f'<path d="M{bx(j):g} {y1} V{y2}" stroke="{color}" stroke-width="2" stroke-dasharray="3 4"/>' for j in js)


figs = {}

# ---------- Cover ----------
figs["Cover"] = "\n".join([
    txt(180, 40, "numbers", 13, MUT),
    nums_row(52, ["on", "on", "hit", "hit", "hit", "on"]),
    ticks(98, 126),
    txt(180, 182, "running totals", 13, MUT),
    chips(130, states=["panel", "panel", "bad", "panel", "panel", "hit", "panel"]),
    g("fade", 0.5, f'<rect x="70" y="200" width="220" height="48" rx="12" fill="{P}"/>'
      f'<text x="180" y="233" text-anchor="middle" class="code" font-size="24" font-weight="600" fill="{LW}">'
      f'<tspan fill="{LIME}">15</tspan> − <tspan fill="{CORAL}">6</tspan> = <tspan fill="{LIME}">9</tspan></text>'),
    caption("Any stretch: one subtraction.", 0.9, y=280),
])

# ---------- The question ----------
qs = ["1 to 3", "2 to 6", "4 to 5", "1 to 6", "…"]
figs["TheQuestion"] = "\n".join([
    txt(180, 30, "six numbers", 13, MUT, cls="fade", d=0.1),
    pos_labels(70, d=0.2),
    g("up", 0.2, nums_row(80)),
    g("fade", 0.9, nums_row(80, ["on", "on", "hit", "hit", "hit", "on"])),
    bracket(cx(2) - CW / 2, cx(4) + CW / 2, 136, LIME, d=0.9),
    g("pop", 1.3, f'<rect x="130" y="150" width="150" height="40" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
      f'<text x="205" y="177" text-anchor="middle" class="code" font-size="20" font-weight="600" fill="{LW}">sum = <tspan fill="{LIME}">?</tspan></text>'),
    *[g("pop", 2.0 + 0.2 * k, f'<rect x="{16 + 68 * k}" y="208" width="60" height="28" rx="8" fill="{MID}"/>'
                              f'<text x="{46 + 68 * k}" y="227" text-anchor="middle" font-size="13" fill="{LW}">{esc(q)}</text>')
      for k, q in enumerate(qs)],
    caption("100,000 questions, each a new stretch.", 3.0, y=272),
])

# ---------- The obvious way: add each stretch again ----------
def chip_line(y, label, vals, states, d0, step, total, d_tot):
    out = [txt(16, y + 20, label, 13, MUT, anchor="start", cls="fade", d=d0 - 0.1)]
    for k, (v, s) in enumerate(zip(vals, states)):
        out.append(cell(72 + 38 * k, y, 32, 30, v, s, 15, cls="pop", d=d0 + step * k))
    out.append(bold(72 + 38 * len(vals) + 6, y + 21, f"= {total}", 17, LW, anchor="start", cls="fade", d=d_tot))
    return "\n".join(out)


t_again = at(3, "The next question", default=1.6)
figs["AddAgain"] = "\n".join([
    pos_labels(28),
    nums_row(36),
    chip_line(104, "3 to 5", [1, 5, 3], ["on"] * 3, 0.4, 0.3, 9, 1.4),
    chip_line(152, "2 to 6", [4, 1, 5, 3, 6], ["on", "bad", "bad", "bad", "on"], t_again, 0.3, 19, t_again + 1.6),
    txt(72 + 38 * 2 + 16, 202, "added again", 13, CORAL, cls="fade", d=t_again + 1.0),
    txt(180, 238, "100,000 numbers, 100,000 questions:", 13, MUT, cls="fade", d=t_again + 2.2),
    bold(180, 262, "about 10,000,000,000 steps", 16, CORAL, cls="fade", d=t_again + 2.6),
])

# ---------- Think first: two totals ----------
x_left, x5, x2 = cx(0) - CW / 2, cx(4) + CW / 2, cx(1) + CW / 2
figs["TwoTotals"] = "\n".join([
    pos_labels(28),
    nums_row(36),
    txt(x_left, 106, "first five", 13, MUT, anchor="start", cls="fade", d=0.4),
    f'<rect class="grow" style="--d:.5s" x="{x_left:g}" y="114" width="{x5 - x_left:g}" height="32" rx="6" fill="{LW}"/>',
    bold((x_left + x5) / 2, 136, "15", 17, G, cls="fade", d=1.0),
    txt(x_left, 172, "first two", 13, MUT, anchor="start", cls="fade", d=1.3),
    f'<rect class="grow" style="--d:1.4s" x="{x_left:g}" y="180" width="{x2 - x_left:g}" height="32" rx="6" fill="{MID}"/>',
    bold((x_left + x2) / 2, 202, "6", 17, LW, cls="fade", d=1.8),
    g("pop", 2.2, f'<rect x="{x2 + 8:g}" y="180" width="{x5 - x2 - 8:g}" height="32" rx="6" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>'
      f'<text x="{(x2 + 8 + x5) / 2:g}" y="203" text-anchor="middle" font-size="18" font-weight="600" fill="{LIME}">?</text>'),
    caption("What is left over?", 2.6, y=262),
])

# ---------- The idea: running totals grow ----------
words = ["Two", "six", "seven", "twelve", "fifteen", "twenty-one"]
t0 = at(6, "zero", default=0.8)
tw = [at(6, w, default=2.0 + 0.5 * k) for k, w in enumerate(words)]
YR, YC = 40, 176
rt = [txt(180, 26, "numbers", 13, MUT), nums_row(YR), txt(180, 236, "running totals", 13, MUT)]
rt.append(g("pop", t0, chip(0, YC, 0)))
for k in range(6):
    t = tw[k] - 0.15
    t_next = tw[k + 1] - 0.15 if k < 5 else tw[5] + 0.8
    # the number being added lights up, then settles
    rt.append(flash(cell(cx(k) - CW / 2, YR, CW, CH, NUMS[k], "hit"), t, t_next))
    rt.append(g("fade", t, f'<path d="M{cx(k):g} {YR + CH + 4} V128" stroke="{MID}" stroke-width="2" stroke-dasharray="3 4"/>'
                           + txt(cx(k), 144, f"+{NUMS[k]}", 14, LIME, extra=' font-weight="600"')))
    rt.append(f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{bx(k) + 8:g} {YC - 4} Q{cx(k):g} 152 {bx(k + 1) - 8:g} {YC - 4} '
              f'm-1 -9 l1 9 l-9 -1" fill="none" stroke="{LIME}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    rt.append(g("pop", tw[k], chip(k + 1, YC, PRE[k + 1])))
rt.append(caption("Each total: the last total plus one number.", tw[5] + 0.9, y=272))
figs["RunningTotals"] = "\n".join(rt)

# ---------- Why it works: long total minus short total ----------
t_a, t_b, t_c, t_d = (at(7, "The total after five", default=0.4), at(7, "Take away", default=1.3),
                      at(7, "What is left", default=2.1), at(7, "Fifteen minus", default=2.8))
figs["Subtract"] = "\n".join([
    pos_labels(28),
    nums_row(36),
    g("fade", t_c, nums_row(36, ["on", "on", "hit", "hit", "hit", "on"])),
    txt(x_left, 106, "total after five", 13, MUT, anchor="start", cls="fade", d=t_a),
    f'<rect class="grow" style="--d:{t_a:.2f}s" x="{x_left:g}" y="114" width="{x5 - x_left:g}" height="32" rx="6" fill="{LW}"/>',
    bold((x_left + x5) / 2, 136, "15", 17, G, cls="fade", d=t_a + 0.4),
    txt(x_left, 172, "total after two", 13, MUT, anchor="start", cls="fade", d=t_b),
    f'<rect class="grow" style="--d:{t_b:.2f}s" x="{x_left:g}" y="180" width="{x2 - x_left:g}" height="32" rx="6" fill="{CORAL}"/>',
    bold((x_left + x2) / 2, 202, "6", 17, INK, cls="fade", d=t_b + 0.3),
    f'<rect class="grow" style="--d:{t_c:.2f}s" x="{x2 + 8:g}" y="180" width="{x5 - x2 - 8:g}" height="32" rx="6" fill="{LIME}"/>',
    bold((x2 + 8 + x5) / 2, 202, "9", 17, G, cls="fade", d=t_c + 0.3),
    g("fade", t_d, f'<text x="180" y="256" text-anchor="middle" class="code" font-size="24" font-weight="600" fill="{LW}">'
                   f'15 − <tspan fill="{CORAL}">6</tspan> = <tspan fill="{LIME}">9</tspan></text>'),
])

# ---------- Why it works: the zero in front ----------
YC2 = 140
t_z1, t_z2, t_z3 = (at(8, "has nothing before", default=0.6), at(8, "The total of nothing", default=1.4),
                    at(8, "the whole list", default=2.2))
figs["LeadingZero"] = "\n".join([
    pos_labels(28),
    nums_row(36),
    ticks(82, YC2 - 4),
    chips(YC2),
    g("fade", t_z1, nums_row(36, ["hit"] + ["on"] * 5)),
    g("fade", t_z2, chip(0, YC2, 0, "bad") + ring(0, YC2, CORAL)),
    txt(12, YC2 + 54, "total of nothing", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_z2),
    g("fade", t_z3, nums_row(36, ["hit"] * 6)),
    g("fade", t_z3, chip(6, YC2, 21, "hit") + ring(6, YC2, LIME)),
    g("fade", t_z3 + 0.4, f'<text x="180" y="244" text-anchor="middle" class="code" font-size="24" font-weight="600" fill="{LW}">'
                          f'<tspan fill="{LIME}">21</tspan> − <tspan fill="{CORAL}">0</tspan> = <tspan fill="{LIME}">21</tspan></text>'),
    caption("No special case for the first number.", t_z3 + 1.0, y=280),
])

# ---------- The walk: three questions ----------
queries = [(1, 3, "two to four", "numbers 2 to 4"), (2, 4, "three to five", "numbers 3 to 5"), (0, 5, "All six", "all six")]
tq = [at(9, "Numbers two to four", default=0.6), at(9, "Numbers three to five", default=3.0), at(9, "All six", default=5.4)]
t_end = at(9, "Each answer", default=7.8)
YC3 = 140
wk = [pos_labels(28), nums_row(36), ticks(82, YC3 - 4), chips(YC3)]
for k, (l, r, _, label) in enumerate(queries):
    st = ["hit" if l <= i <= r else "on" for i in range(6)]
    body = (nums_row(36, st) + chip(r + 1, YC3, PRE[r + 1], "hit") + ring(r + 1, YC3, LIME)
            + chip(l, YC3, PRE[l], "bad") + ring(l, YC3, CORAL))
    wk.append(flash(body, tq[k], tq[k + 1] if k < 2 else None))
    assert PRE[r + 1] - PRE[l] == sum(NUMS[l:r + 1])
wk.append(f'<rect class="fade" style="--d:{tq[0] - 0.2:.2f}s" x="60" y="190" width="240" height="72" rx="12" fill="{P}"/>')
wk.append(swap(180, 212, [q[3] for q in queries], tq, fs=14, fill=MUT))
te = [at(9, "twelve minus", default=1.1), at(9, "fifteen minus", default=3.5), at(9, "twenty-one minus", default=5.9)]
for k, (l, r, *_) in enumerate(queries):
    wk.append(flash(f'<text class="code" x="180" y="246" text-anchor="middle" font-size="24" font-weight="600" fill="{LW}">{PRE[r + 1]} − {PRE[l]} = {PRE[r + 1] - PRE[l]}</text>',
                    te[k], tq[k + 1] if k < 2 else None))
wk.append(caption("Each answer reads two totals.", t_end, y=286))
figs["Walk"] = "\n".join(wk)

# ---------- The cost ----------
figs["Cost"] = "\n".join([
    bold(180, 28, "100,000 numbers and 100,000 questions", 14, LW, cls="fade", d=0.1),
    txt(16, 66, "add each stretch again", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="74" width="328" height="26" rx="5" fill="{CORAL}"/>',
    bold(344, 122, "about 10,000,000,000", 14, CORAL, anchor="end", cls="fade", d=1.2),
    txt(16, 162, "running totals, then subtract", 13, MUT, anchor="start", cls="fade", d=1.5),
    f'<rect class="grow" style="--d:1.6s" x="16" y="170" width="3" height="26" rx="1.5" fill="{LIME}"/>',
    bold(28, 189, "about 200,000", 14, LIME, anchor="start", cls="fade", d=1.8),
    txt(16, 222, "one pass to build, one step per question", 13, MUT, anchor="start", cls="fade", d=2.1),
    caption("Bars drawn to scale.", 2.5, y=272, color=MUT),
])

# ---------- Code: build and range sum (must match prefix_sum.py) ----------
CODE_RANGE = [
    (0, [("def ", K), ("build_prefix(nums):", W)]),
    (1, [("prefix = [0]", W)]),
    (1, [("for ", K), ("x ", W), ("in ", K), ("nums:", W)]),
    (2, [("prefix.append(prefix[-1] + x)", LIME)]),
    (1, [("return ", K), ("prefix", W)]),
    (0, []),
    (0, [("def ", K), ("range_sum(prefix, left, right):", W)]),
    (1, [("return ", K), ("prefix[right + 1] - prefix[left]", LIME)]),
]
figs["CodeRange"] = code_window(CODE_RANGE, y0=20, hl=(3, 7)) + "\n" + caption("Build once, answer any stretch.", 2.2, y=268, color=MUT)

# ---------- Second shape: the counting question ----------
CX0, CSP, CCW = 40, 58, 48


def ccx(i):
    return CX0 + CCW / 2 + CSP * i


def cbx(j):
    return CX0 - 5 + CSP * j


def cnums_row(y, states=None, h=48, fs=18):
    states = states or ["on"] * 5
    return "\n".join(cell(ccx(i) - CCW / 2, y, CCW, h, v, s, fs) for i, (v, s) in enumerate(zip(CNUMS, states)))


stretches = [(i, j) for i in range(5) for j in range(i, 5)]
cq = [bold(180, 24, "target 3", 15, LIME, cls="fade", d=0.1), g("up", 0.2, cnums_row(36))]
for n, (i, j) in enumerate(stretches):
    hit = sum(CNUMS[i:j + 1]) == TARGET
    y = 104 + n * 7
    cq.append(f'<path class="draw" style="--d:{0.7 + 0.09 * n:.2f}s" pathLength="1" d="M{ccx(i) - 18:g} {y} H{ccx(j) + 18:g}" '
              f'stroke="{LIME if hit else MID}" stroke-width="4" stroke-linecap="round"/>')
assert sum(sum(CNUMS[i:j + 1]) == TARGET for i, j in stretches) == 4
cq += [txt(180, 232, "5 numbers: 15 stretches to check", 13, MUT, cls="fade", d=2.3),
       bold(180, 256, "100,000 numbers: about 5 billion", 15, CORAL, cls="fade", d=2.7),
       caption("How many add up to 3?", 3.1, y=286)]
figs["CountQuestion"] = "\n".join(cq)

# ---------- Second idea: look back for the total you need ----------
YLC = 120
t_l1, t_l2, t_l3 = (at(13, "A stretch ending here", default=0.4), at(13, "exactly three less", default=1.6),
                    at(13, "So keep a hash map", default=3.0))
t_l4 = at(13, "It starts with zero", default=4.4)
lb = [g("up", 0.1, cnums_row(40, ["on", "on", "on", "off", "off"])),
      f'<path d="M{cbx(3):g} 30 V{YLC + 34}" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>',
      bold(cbx(3), 22, "here", 13, LIME)]
for j in range(4):
    lb.append(cell(cbx(j) - 18, YLC, 36, 30, CPRE[j], "panel", 15, cls="pop", d=0.3 + 0.15 * j))
lb.append(g("fade", t_l1, cell(cbx(3) - 18, YLC, 36, 30, 3, "hit", 15) + txt(cbx(3) + 26, YLC + 20, "total now", 13, LIME, anchor="start")))
lb.append(g("fade", t_l2, cell(cbx(0) - 18, YLC, 36, 30, 0, "hit", 15)))
lb.append(bracket(cbx(0), cbx(3), 100, LIME, d=t_l2 + 0.3))
lb.append(bold((cbx(0) + cbx(3)) / 2, 172, "3 − 0 = 3: a stretch!", 15, LIME, cls="fade", d=t_l2 + 0.6))
lb.append(txt(16, 204, "seen so far", 13, MUT, anchor="start", cls="fade", d=t_l3))
for k, (tot, c) in enumerate([(0, 1), (3, 1), (4, 1)]):
    d = t_l4 if tot == 0 else t_l3 + 0.3 * k
    lb.append(g("pop", d, f'<rect x="{16 + 84 * k}" y="212" width="76" height="34" rx="8" fill="{P}" stroke="{LIME if tot == 0 else MID}" stroke-width="2"/>'
                          f'<text x="{54 + 84 * k}" y="235" text-anchor="middle" class="code" font-size="16" font-weight="600" fill="{LW}">{tot} : {c}</text>'))
lb.append(txt(344, 204, "total : times", 13, MUT, anchor="end", cls="fade", d=t_l3 + 0.6))
lb.append(caption("Look up the total minus 3.", t_l4 + 1.0, y=282))
figs["LookBack"] = "\n".join(lb)

# ---------- The counting walk (synced) ----------
c = 14
t_add = [at(c, "Add three", 1, 0.5), at(c, "Add one", 1, 3.0), at(c, "Add minus one", 1, 5.5), at(c, "Add three", 2, 8.0), at(c, "Add two", 1, 11.0)]
t_look = [at(c, "Zero was seen once", 1, 1.4), at(c, "one was never seen", 1, 4.0), at(c, "Zero again", 1, 6.5),
          at(c, "Three was seen twice", 1, 9.0), at(c, "Five was never seen", 1, 12.0)]
t_cnt = {0: at(c, "count one", 1, 2.2), 2: at(c, "count two", 1, 7.2), 3: at(c, "count four", 1, 10.0)}
seen, total, count = {0: 1}, 0, 0
steps = []
for x in CNUMS:
    total += x
    found = seen.get(total - TARGET, 0)
    count += found
    seen[total] = seen.get(total, 0) + 1
    steps.append((total, total - TARGET, found, count))
assert steps == [(3, 0, 1, 1), (4, 1, 0, 1), (3, 0, 1, 2), (6, 3, 2, 4), (8, 5, 0, 4)]

YN = 18
cw = [cnums_row(YN, h=40, fs=17)]
# the current number: a lime bar that steps along under the row
bar = f'<rect x="{ccx(4) - 24:g}" y="{YN + 44}" width="48" height="5" rx="2.5" fill="{LIME}"/>'
cw.append(g("fade", t_add[0], walk(bar, [(t, -CSP) for t in t_add[1:]])))
for k in range(5):
    cw.append(flash(cell(ccx(k) - CCW / 2, YN, CCW, 40, CNUMS[k], "hit", 17), t_add[k], t_add[k + 1] if k < 4 else None))
# left panel: total, look up, found
cw.append(f'<rect x="8" y="78" width="168" height="160" rx="12" fill="{P}"/>')
cw.append(txt(22, 102, "total", 13, MUT, anchor="start"))
cw.append(swap(150, 104, ["0"] + [str(s[0]) for s in steps], [0.2] + [t + 0.15 for t in t_add], fs=24, anchor="end"))
said = {0: "never", 1: "once", 2: "twice"}
cw.append(txt(22, 136, "look up total − 3", 13, MUT, anchor="start"))
for k, st in enumerate(steps):
    t_off = t_add[k + 1] if k < 4 else None
    cw.append(flash(f'<text class="code" x="92" y="164" text-anchor="middle" font-size="18" font-weight="600" fill="{LW}">{st[0]} − 3 = {st[1]}</text>', t_look[k], t_off))
    cw.append(flash(f'<text class="code" x="92" y="226" text-anchor="middle" font-size="18" font-weight="600" fill="{LIME if st[2] else CORAL}">{said[st[2]]}</text>', t_look[k] + 0.35, t_off))
cw.append(txt(22, 196, "seen before", 13, MUT, anchor="start"))

# right panel: the map, entries in the order they are first recorded
cw.append(f'<rect x="184" y="78" width="168" height="160" rx="12" fill="{P}"/>')
cw.append(txt(198, 102, "seen", 13, MUT, anchor="start"))
cw.append(txt(338, 102, "total : times", 13, MUT, anchor="end"))
order = [0, 3, 4, 6, 8]
ey = {tot: 128 + 24 * n for n, tot in enumerate(order)}
t_rec = [min(max(t_look[k] + 0.9, t_cnt.get(k, 0) + 0.4), t_add[k + 1] - 0.15) if k < 4 else t_look[k] + 0.9 for k in range(5)]
for k, s in enumerate(steps):
    if s[2]:  # the looked-up entry lights up while it is read
        y = ey[s[1]]
        cw.append(flash(f'<rect x="196" y="{y - 17}" width="144" height="23" rx="6" fill="{MID}" stroke="{LIME}" stroke-width="2"/>',
                        t_look[k] + 0.2, t_add[k + 1] - 0.1 if k < 4 else t_look[k] + 1.6))
# entry rows (after the highlights, so they draw on top)
cw.append(swap(268, ey[0], ["0 : 1"], [0.2], fs=16))
first3, second3 = t_rec[0], t_rec[2]
cw.append(swap(268, ey[3], ["3 : 1", "3 : 2"], [first3, second3], fs=16))
cw.append(swap(268, ey[4], ["4 : 1"], [t_rec[1]], fs=16))
cw.append(swap(268, ey[6], ["6 : 1"], [t_rec[3]], fs=16))
cw.append(swap(268, ey[8], ["8 : 1"], [t_rec[4]], fs=16))
# count
cw.append(txt(150, 272, "count", 15, MUT, anchor="end", extra=' font-weight="600"'))
ct = [0.2] + [t_cnt[k] for k in (0, 2, 3)]
cw.append(swap(162, 274, ["0", "1", "2", "4"], ct, fs=26, fills=[LW, LW, LW, LIME], anchor="start"))
figs["CountWalk"] = "\n".join(cw)

# ---------- Why the map keeps counts ----------
YR4, YC4 = 30, 108
t_r1, t_r2 = at(15, "after the first number", default=0.8), at(15, "after the third", default=1.8)
t_r3, t_r4 = at(15, "One, minus one, three", default=3.4), at(15, "And the three alone", default=4.6)
rp = [cnums_row(YR4, ["on", "on", "on", "on", "off"])]
rp.append("".join(f'<path d="M{cbx(j):g} {YR4 + 52} V{YC4 - 4}" stroke="{MID}" stroke-width="2" stroke-dasharray="3 4"/>' for j in range(5)))
for j in range(5):
    rp.append(cell(cbx(j) - 18, YC4, 36, 30, CPRE[j], "panel", 15))
rp.append(g("fade", 0.4, cell(cbx(4) - 18, YC4, 36, 30, 6, "on", 15) + txt(cbx(4) + 22, YC4 + 20, "now", 13, LW, anchor="start")))
rp.append(g("fade", t_r1, cell(cbx(1) - 18, YC4, 36, 30, 3, "hit", 15)))
rp.append(g("fade", t_r2, cell(cbx(3) - 18, YC4, 36, 30, 3, "hit", 15)))
rp.append(bold(180, 166, "6 − 3 = 3, seen twice", 15, LIME, cls="fade", d=t_r2 + 0.4))
rp.append(bracket(cbx(1), cbx(4), 192, LIME, d=t_r3))
rp.append(bold((cbx(1) + cbx(4)) / 2, 216, "1 − 1 + 3 = 3", 15, LW, cls="fade", d=t_r3 + 0.2))
rp.append(bracket(cbx(3), cbx(4), 236, LIME, d=t_r4))
rp.append(bold((cbx(3) + cbx(4)) / 2, 260, "3 = 3", 15, LW, cls="fade", d=t_r4 + 0.2))
rp.append(caption("Two earlier totals, two stretches.", t_r4 + 1.0, y=288))
figs["RepeatTotal"] = "\n".join(r for r in rp if r)

# ---------- Code: count stretches (must match prefix_sum.py) ----------
CODE_COUNT = [
    (0, [("def ", K), ("count_subarrays(nums, target):", W)]),
    (1, [("seen = {0: 1}", W)]),
    (1, [("total = count = 0", W)]),
    (1, [("for ", K), ("x ", W), ("in ", K), ("nums:", W)]),
    (2, [("total += x", W)]),
    (2, [("count += seen.get(total - target, 0)", LIME)]),
    (2, [("seen[total] = seen.get(total, 0) + 1", W)]),
    (1, [("return ", K), ("count", W)]),
]
figs["CodeCount"] = code_window(CODE_COUNT, y0=20, hl=(5,)) + "\n" + caption("One pass, one map.", 2.2, y=268, color=MUT)

# ---------- Third shape: grid totals ----------
GW, GG = 34, 4


def gcell(x0, y0, r, c_, v, state, fs=15, cls="", d=None):
    return cell(x0 + c_ * (GW + GG), y0 + r * (GW + GG), GW, GW, v, state, fs, cls, d)


GX1, GX2, GY = 16, 196, 52
t_g1 = at(17, "Now each total covers", default=0.6)
t_g2 = at(17, "Build them", default=2.4)
t_g3 = at(17, "integral image", default=4.0)
gt = [bold(GX1 + 74, 38, "grid", 14, MUT), bold(GX2 + 74, 38, "totals", 14, MUT)]
gt += [gcell(GX1, GY, r, c_, GRID[r][c_], "on") for r in range(3) for c_ in range(4)]
gt += [f'<rect x="{GX2 + c_ * (GW + GG)}" y="{GY + r * (GW + GG)}" width="{GW}" height="{GW}" rx="6" fill="{MID}"/>' for r in range(3) for c_ in range(4)]
# one total and the cells it covers
cover_r, cover_c = 1, 2
gt.append(g("fade", t_g1, f'<rect x="{GX1 - 3}" y="{GY - 3}" width="{(cover_c + 1) * (GW + GG) + 2}" height="{(cover_r + 1) * (GW + GG) + 2}" '
                          f'rx="8" fill="{LIME}" opacity=".3" stroke="{LIME}" stroke-width="2.5"/>'))
gt.append(gcell(GX2, GY, cover_r, cover_c, GPRE[cover_r + 1][cover_c + 1], "hit", cls="pop", d=t_g1 + 0.4))
assert GPRE[2][3] == 13 == sum(GRID[r][c_] for r in range(2) for c_ in range(3))
gt.append(bold(180, 200, "2 + 1 + 3 + 1 + 4 + 2 = 13", 15, LIME, cls="fade", d=t_g1 + 0.8))
k = 0
for r in range(3):
    for c_ in range(4):
        if (r, c_) == (cover_r, cover_c):
            continue
        gt.append(gcell(GX2, GY, r, c_, GPRE[r + 1][c_ + 1], "panel", cls="pop", d=t_g2 + 0.12 * k))
        k += 1
gt.append(txt(180, 232, "each total: everything above and to the left", 13, MUT, cls="fade", d=t_g2 + 1.4))
gt.append(caption("An integral image.", t_g3, y=276))
figs["GridTotals"] = "\n".join(gt)

# ---------- Four totals give any rectangle ----------
RW, RG, RX, RY = 46, 4, 82, 22


def rx(c_):
    return RX + c_ * (RW + RG)


def ry(r):
    return RY + r * (RW + RG)


def region(r1, c1, r2, c2, fill, op, stroke=None):
    x, y = rx(c1) - 2, ry(r1) - 2
    w, h = rx(c2) + RW - rx(c1) + 4, ry(r2) + RW - ry(r1) + 4
    s = f' stroke="{stroke}" stroke-width="2.5"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" opacity="{op}"{s}/>'


t_q1 = at(18, "Start with the total", default=0.6)
t_q2 = at(18, "Subtract the strip above", default=1.6)
t_q3 = at(18, "the strip to the left", default=2.4)
t_q4 = at(18, "add it back", default=3.4)
t_q5 = at(18, "is thirteen", default=5.0)
A, B, C, D = GPRE[3][3], GPRE[1][3], GPRE[3][1], GPRE[1][1]
assert (A, B, C, D) == (24, 6, 7, 2) and A - B - C + D == 13
rc = [cell(rx(c_), ry(r), RW, RW, GRID[r][c_], "panel", 18) for r in range(3) for c_ in range(4)]
rc.append(f'<rect class="fade" style="--d:.3s" x="{rx(1) - 4}" y="{ry(1) - 4}" width="{2 * RW + RG + 8}" height="{2 * RW + RG + 8}" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>')
rc.append(g("fade", t_q1, region(0, 0, 2, 2, LW, ".22", LW) + bold(rx(3) + RW + 8, ry(2) + 30, str(A), 16, LW, anchor="start")))
rc.append(g("fade", t_q2, region(0, 0, 0, 2, CORAL, ".45") + bold(rx(3) + RW + 8, ry(0) + 30, f"−{B}", 16, CORAL, anchor="start")))
rc.append(g("fade", t_q3, region(0, 0, 2, 0, CORAL, ".45") + bold(rx(0) + RW / 2, ry(2) + RW + 22, f"−{C}", 16, CORAL)))
rc.append(g("fade", t_q4, f'<rect x="{rx(0) - 2}" y="{ry(0) - 2}" width="{RW + 4}" height="{RW + 4}" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/>'
                          + bold(rx(0) - 8, ry(0) + 30, f"+{D}", 16, LIME, anchor="end")))
rc.append(g("fade", t_q5 - 0.3, f'<rect x="{rx(1) - 4}" y="{ry(1) - 4}" width="{2 * RW + RG + 8}" height="{2 * RW + RG + 8}" rx="9" fill="none" stroke="{LIME}" stroke-width="3.5"/>'))
# the sum, piece by piece (Fira Code: 0.6em per character)
FS = 22
cwid = 0.6 * FS
expr = [("24", LW, t_q1), (" − 6", CORAL, t_q2), (" − 7", CORAL, t_q3), (" + 2", LIME, t_q4), (" = 13", LIME, t_q5)]
x = 180 - cwid * sum(len(s) for s, _, _ in expr) / 2
for s, col, t in expr:
    lead = len(s) - len(s.lstrip())
    rc.append(f'<text class="fade code" style="--d:{t:.2f}s" x="{x + cwid * lead:.1f}" y="{ry(2) + RW + 66}" font-size="{FS}" font-weight="600" fill="{col}">{esc(s.strip())}</text>')
    x += cwid * len(s)
rc.append(caption("Four totals, any rectangle.", t_q5 + 0.8, y=286))
figs["Rectangle"] = "\n".join(rc)


# ---------- Where it shows up ----------
def panel(y, h, title, body, d):
    return (f'<g class="up" style="--d:{d}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 22}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')


def mini(x, y, v, state, w=30, h=28, fs=13):
    return cell(x, y, w, h, v, state, fs)


tot1 = build_prefix([2, -5, 3, 4, -1])
p1 = "".join(mini(22 + 34 * i, 38, v, "bad" if v == -3 else ("hit" if v == 4 else "on")) for i, v in enumerate(tot1))
p1 += f'<text x="230" y="57" class="code" font-size="14" font-weight="600" fill="{LW}">4 − (−3) = <tspan fill="{LIME}">7</tspan></text>'
marks = [0, 5, 0, -5, 0]
p2 = "".join(mini(22 + 32 * i, 128, ("+" if v > 0 else "") + num(v) if v else "0", "on", w=28) for i, v in enumerate(marks))
p2 += f'<text x="186" y="147" text-anchor="middle" font-size="16" fill="{LIME}">→</text>'
p2 += "".join(mini(200 + 30 * i, 128, v, "hit" if v else "on", w=26) for i, v in enumerate(build_prefix(marks)[1:]))
counts = [2, 1, 3]
p3 = txt(22, 236, "counts", 13, MUT, anchor="start") + "".join(mini(74 + 34 * i, 218, v, "on") for i, v in enumerate(counts))
p3 += f'<text x="190" y="237" text-anchor="middle" font-size="16" fill="{LIME}">→</text>'
p3 += "".join(mini(208 + 34 * i, 218, v, "hit") for i, v in enumerate(build_prefix(counts)[1:]))
figs["Variants"] = "\n".join([
    panel(6, 82, "Largest stretch: minus the smallest total", p1, 0.2),
    panel(96, 82, "Add 5 to a range: mark, then total", p2, 0.9),
    panel(186, 82, "Counting sort: totals of counts", p3 + txt(344, 260, "where each key ends", 13, MUT, anchor="end"), 1.6),
])

# ---------- Spot it ----------
items = ["Many sums over stretches", "A list that does not change", "A stretch that hits a target", "Rectangle sums in a grid"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 50
    sp.append(f'<g class="up" style="--d:{0.2 + 0.35 * k:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:1.8s"><rect x="8" y="222" width="344" height="58" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="246" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="268" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">Which two totals differ by the answer?</text></g>')
figs["SpotIt"] = "\n".join(sp)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", f"(no manifest: {len(missing)} default timings)" if not MAN else "(timed from the manifest)")
