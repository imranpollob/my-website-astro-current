"""Generate the lc-maximum-product-subarray short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-maximum-product-subarray/figures.py src/components/shorts/figures/lc-maximum-product-subarray
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
Card numbers in T() count the cover as 1 and the mid-deck quiz as a card.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace_biggest_only, trace_hi_lo, trace_stretches  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-maximum-product-subarray"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NUMS = [3, -2, 4, -1, 0, 5, -2]
N = len(NUMS)
MINUS = "\u2212"
TIMES = "\u00d7"
EV = trace_hi_lo(NUMS)
STR = trace_stretches(NUMS)
BIG = trace_biggest_only(NUMS[:4])
assert len(STR) == 28 and max(t for _, _, t in STR) == 24
assert [e[4] for e in EV] == [3, -2, 4, 24, 0, 5, 0]
assert [e[5] for e in EV] == [3, -6, -24, -4, 0, 0, -10]
assert [e[6] for e in EV] == [3, 3, 4, 24, 24, 24, 24]
assert [e[1] for e in BIG] == [3, -2, 4, -1] and BIG[-1][2] == 4


def fmt(v):
    return (MINUS + str(-v)) if v < 0 else str(v)


# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0, default=1.0):
    """Start time of the nth occurrence of phrase in a card's narration (cover is card 1)."""
    if not CARDS:
        return default + 0.4 * nth
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase)
    return c["words"][hits[nth]][0]


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def caption(text, d, y=270, color=LIME, fs=15):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def code_txt(x, y, s, fs=16, fill=LW, anchor="middle", cls="", d=None):
    a = f' class="{cls} code"' if cls else ' class="code"'
    st = f' style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a}{st} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{fill}">{esc(s)}</text>'


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx) in time order, each layer removes one offset."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=16, fill=LW, fills=None, anchor="middle", code=True):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else fill
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def ptr_down(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-8 -12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y - 18:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def arrow(d_path, color=LIME, w=3):
    return f'<path pathLength="1" d="{d_path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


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


KW = {"def", "for", "in", "if", "else", "return"}


def colorize(line):
    ind = (len(line) - len(line.lstrip(" "))) // 4
    spans = []
    for tok in re.split(r"(\b(?:def|for|in|if|else|return)\b)", line.strip()):
        if tok:
            spans.append((tok, LIME if tok in KW else LW))
    return ind, spans


def source_lines(fn_name):
    src = open(os.path.join(HERE, "solution.py")).read().split("\n")
    start = src.index(next(l for l in src if l.startswith(f"def {fn_name}(")))
    out = [src[start]]
    for l in src[start + 1:]:
        if l.strip() == "" or not l.startswith(" "):
            break
        out.append(l)
    return out


# ---------- the row of numbers ----------
X0, CW, PITCH = 12, 42, 48


def cx(i):
    return X0 + i * PITCH + CW / 2


def cell(i, y, fill=LW, ink=G, h=34, fs=17, stroke=None, dash=False, value=None):
    v = NUMS[i] if value is None else value
    s = f' stroke="{stroke}" stroke-width="2.5"' + (' stroke-dasharray="5 4"' if dash else "") if stroke else ""
    return (f'<rect x="{X0 + i * PITCH}" y="{y}" width="{CW}" height="{h}" rx="7" fill="{fill}"{s}/>'
            + code_txt(cx(i), y + h / 2 + 6, fmt(v), fs, ink))


def row(y, cls="up", d=0.2, stagger=0.08, upto=N, **kw):
    return "\n".join(g(cls, d + stagger * i, cell(i, y, **kw)) if cls else cell(i, y, **kw) for i in range(upto))


def bracket(a, b, y, h, color=LIME, op=0.2, dash=False, pad=4):
    ds = ' stroke-dasharray="6 4"' if dash else ""
    return (f'<rect x="{X0 + a * PITCH - pad}" y="{y}" width="{(b - a) * PITCH + CW + 2 * pad}" height="{h}" rx="10" '
            f'fill="{color}" fill-opacity="{op}" stroke="{color}" stroke-width="2"{ds}/>')


def panel(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{P}"/>'


figs = {}

# ---------- Cover: the example and its answer ----------
Y = 84
figs["Cover"] = "\n".join([
    code_txt(180, 36, "[" + ", ".join(fmt(v) for v in NUMS) + "]", 15, LW),
    row(Y, d=0.2, stagger=0.1),
    g("fade", 1.4, bracket(0, 3, Y - 8, 50, LIME, 0.22)),
    g("fade", 1.6, "".join(cell(i, Y, LIME) for i in range(4))),
    g("pop", 1.9, code_txt(180, 170, f"3 {TIMES} {MINUS}2 {TIMES} 4 {TIMES} {MINUS}1", 20, LW)),
    g("pop", 2.3, code_txt(180, 214, "= 24", 30, LIME)),
    caption("The best run of neighbours multiplies to 24.", 2.6, y=268, fs=14),
])

# ---------- The problem ----------
c = 2
t_row, t_run, t_up, t_no = T(c, "Here are seven"), T(c, "Three minus two four"), T(c, "multiply to twenty four"), T(c, "No other run")
Y = 70
prods = [3, -6, -24, 24]
figs["TheRun"] = "\n".join([
    row(Y, d=t_row, stagger=0.12),
    g("fade", t_run, bracket(0, 3, Y - 8, 50, LIME, 0.2)),
    *[g("pop", t_run + 0.5 + 0.4 * k, code_txt(cx(k), Y + 74, fmt(s), 18, LIME if k == 3 else LW)) for k, s in enumerate(prods)],
    g("fade", t_up, "".join(cell(i, Y, LIME) for i in range(4))),
    g("pop", t_up + 0.1, code_txt(180, 214, "best product: 24", 24, LIME)),
    caption("A run is a stretch of neighbours.", t_no, y=262, color=LW, fs=14),
])

# ---------- The problem: no gaps ----------
c = 3
t_skip, t_345, t_but, t_not, t_one = T(c, "You cannot skip"), T(c, "Three four and five"), T(c, "But the numbers"), T(c, "so that is not"), T(c, "A run can be a single")
Y = 70
figs["NoGaps"] = "\n".join([
    row(Y, d=0.2, stagger=0.1),
    g("fade", t_345, "".join(cell(i, Y, LW, G, stroke=LIME) for i in (0, 2, 5))),
    g("pop", t_345 + 0.6, code_txt(180, Y + 104, f"3 {TIMES} 4 {TIMES} 5 = 60 ?", 20, LW)),
    g("fade", t_but, "".join(cell(i, Y, MID, MUT, stroke=CORAL) for i in (1, 3, 4))),
    g("pop", t_but + 0.2, "".join(txt(cx(i), Y + 56, "\u2717", 22, CORAL, extra=' font-weight="600"') for i in (1, 3, 4))),
    g("pop", t_not, txt(180, Y + 132, "skipped, so not a run", 15, CORAL, extra=' font-weight="600"')),
    g("up", t_one, panel(8, 222, 344, 44) + txt(22, 250, "one number is a run: product = itself", 14, LW, anchor="start", extra=' font-weight="600"')),
    g("fade", t_one + 0.5, cell(5, Y, LIME, G, stroke=LIME)),
])

# ---------- The rules ----------
c = 4
rt = [T(c, "There are at most"), T(c, "That makes about"), T(c, "Every number is between"), T(c, "so negatives and zeros"), T(c, "The product of any"), T(c, "thirty two bit")]
rows = [
    ("up to 20,000 numbers", "about 200 million runs", CORAL, rt[0], rt[1]),
    (f"numbers from {MINUS}10 to 10", "negatives and zeros both appear", LW, rt[2], rt[3]),
    ("any product fits in 32 bits", "no overflow to worry about", LIME, rt[4], rt[5]),
]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rows):
    y = 14 + k * 84
    rp.append(g("up", d1, panel(8, y, 344, 72) + code_txt(24, y + 30, rule, 15, LW, anchor="start")))
    rp.append(g("fade", d2, txt(24, y + 56, "\u2192 " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
figs["Rules"] = "\n".join(rp + [caption("We need far fewer steps than every run.", rt[5] + 1.4, y=282, color=LW, fs=14)])

# ---------- Think first: what a negative does ----------
c = 5
t_a, t_x1, t_r1, t_good, t_b, t_x2, t_q = (T(c, "A run multiplies"), T(c, "Multiply it by minus one"), T(c, "it becomes twenty four"),
                                           T(c, "A bad run turned good"), T(c, "Now a run multiplies"), T(c, "Multiply that by"), T(c, "What does it become"))


def chip(x, y, label, fill, ink, w=88, h=52, fs=26):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}"/>' + code_txt(x + w / 2, y + h / 2 + 9, label, fs, ink)


def times_arrow(y, d, color=LW):
    return g("fade", d, arrow(f"M126 {y + 26} H214 m-9 -8 l9 8 l-9 8", color, 3) + code_txt(170, y + 14, f"{TIMES} {MINUS}1", 17, color))


figs["FlipIt"] = "\n".join([
    g("up", t_a, chip(24, 30, MINUS + "24", CORAL, INK)),
    times_arrow(30, t_x1),
    g("pop", t_r1, chip(248, 30, "24", LIME, G)),
    g("fade", t_good, txt(180, 110, "a bad run turned good", 15, LIME, extra=' font-weight="600"')),
    g("up", t_b, chip(24, 148, "4", LW, G)),
    times_arrow(148, t_x2),
    g("pop", t_q, chip(248, 148, "?", MID, LW)),
    g("fade", t_q, txt(180, 250, "what does 4 become?", 16, LW, extra=' font-weight="600"')),
])

# ---------- The obvious way: every run, as a table ----------
c = 7
TX, TY, TW, TH, TPX, TPY = 44, 44, 40, 21, 44, 25
t_pick, t_seven, t_each, t_best = T(c, "Pick a start"), T(c, "Seven numbers make"), T(c, "Each one is"), T(c, "The best is twenty four")
tbl = [txt(10, 16, "start", 13, MUT, anchor="start", cls="fade", d=0.2), txt(TX + 3 * TPX + TW / 2, 16, "end", 13, MUT, cls="fade", d=0.2)]
for j in range(N):
    tbl.append(txt(TX + j * TPX + TW / 2, 36, str(j + 1), 14, LW, extra=' font-weight="600"', cls="fade", d=0.3))
    tbl.append(txt(TX - 14, TY + j * TPY + 16, str(j + 1), 14, LW, extra=' font-weight="600"', cls="fade", d=0.3))
span = max(3.0, t_best - t_pick - 1.0)
cells_el = []
for n, (s, e, tot) in enumerate(STR):
    x, y = TX + e * TPX, TY + s * TPY
    d = t_pick + 0.4 + n * span / len(STR)
    fill, ink = (MID, MUT) if tot < 0 else (P, LW)
    cells_el.append(g("fade", d, f'<rect x="{x}" y="{y}" width="{TW}" height="{TH}" rx="5" fill="{fill}"/>' + code_txt(x + TW / 2, y + 16, fmt(tot), 13, ink)))
bs, be, _ = next(r for r in STR if r[2] == 24)
bx, by = TX + be * TPX, TY + bs * TPY
cells_el.append(g("pop", t_best, f'<rect x="{bx - 2}" y="{by - 2}" width="{TW + 4}" height="{TH + 4}" rx="7" fill="{LIME}"/>' + code_txt(bx + TW / 2, by + 16, "24", 14, G)))
figs["EveryRun"] = "\n".join(tbl + cells_el + [
    g("fade", t_seven, txt(180, 250, f"7 numbers \u2192 28 runs", 15, LW, extra=' font-weight="600"')),
    g("fade", t_best, txt(180, 274, "best product: 24", 15, LIME, extra=' font-weight="600"')),
])

# ---------- The obvious way: keep a running product ----------
c = 8
t_scr, t_same, t_keep, t_move, t_twe = T(c, "Multiplying from scratch"), T(c, "A run that ends"), T(c, "keep a running product"), T(c, "as the end moves"), T(c, "Twenty eight runs now")
Y = 64
run = [3, -6, -24, 24, 0, 0, 0]
brk = []
for k in range(N):
    start_t = t_move + 0.4 * k
    el = g("fade", start_t, bracket(0, k, Y - 8, 50, LIME, 0.2))
    if k < N - 1:
        el = g("out", t_move + 0.4 * (k + 1) - 0.05, el)
    brk.append(el)
figs["RunningProduct"] = "\n".join([
    row(Y, d=0.2, stagger=0.06),
    g("fade", t_same, txt(cx(0), Y - 18, "start", 13, LIME, extra=' font-weight="600"')),
    g("out", t_move - 0.05, g("fade", t_same, bracket(0, 1, Y - 8, 50, LIME, 0.2, dash=True))),
    g("fade", t_keep, cell(0, Y, LIME)),
    *brk,
    *[g("pop", t_move + 0.4 * k, code_txt(cx(k), Y + 74, fmt(s), 18, LIME if k == 3 else LW)) for k, s in enumerate(run)],
    g("fade", t_scr, panel(8, 184, 344, 36) + txt(22, 208, "from scratch: 84 multiplications", 15, CORAL, anchor="start", extra=' font-weight="600"')),
    g("fade", t_twe, panel(8, 228, 344, 36) + txt(22, 252, "running product: 28 multiplications", 15, LIME, anchor="start", extra=' font-weight="600"') + code_txt(338, 252, "\u2713", 16, LIME, anchor="end")),
])

# ---------- The obvious way: every start walks the same road ----------
c = 9
t_look, t_both, t_every, t_hund = T(c, "Look at what repeats"), T(c, "both walk over"), T(c, "Every start walks"), T(c, "For twenty thousand")
BW, BH, BX0, BP = 36, 34, 64, 38
rc = []
for k in range(4):
    y = 22 + k * 50
    d_row = t_look if k == 0 else (t_both if k == 1 else t_every + 0.5 * (k - 2))
    rc.append(g("fade", d_row, txt(10, y + 22, f"start {k + 1}", 14, LW, anchor="start", extra=' font-weight="600"')))
    for i in range(k, N):
        x = BX0 + i * BP
        v = NUMS[i]
        if k == 0:
            rc.append(g("fade", d_row, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{LIME}"/>' + code_txt(x + BW / 2, y + 22, fmt(v), 14, G)))
        else:
            rc.append(g("fade", d_row, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{LW}"/>' + code_txt(x + BW / 2, y + 22, fmt(v), 14, G)))
            when = t_both + 0.2 + 0.2 * (i - 1) if k == 1 and i >= 1 else d_row + 0.6
            rc.append(g("fade", when, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{CORAL}"/>' + code_txt(x + BW / 2, y + 22, fmt(v), 14, INK)))
figs["SameRoad"] = "\n".join(rc + [
    caption("Same numbers, walked again.", t_every + 1.4, y=250, color=CORAL),
    g("pop", t_hund, code_txt(180, 280, "20,000 numbers \u2248 200,000,000 runs", 13, LW)),
])

# ---------- A quick fix that fails: keep only the biggest ----------
c = 10
t_try, t_seq0, t_seq1, t_seq2, t_m1, t_fresh, t_stays, t_but, t_miss = (
    T(c, "Try the Maximum"), T(c, "Three then"), T(c, "then minus two"), T(c, "then four"), T(c, "four times minus one"),
    T(c, "Starting fresh gives"), T(c, "So the best stays"), T(c, "But three minus two four"), T(c, "multiply to twenty four") + 0.3)
Y = 52
vals = [3, -2, 4]
figs["BiggestOnly"] = "\n".join([
    row(Y, d=0.2, stagger=0.08, upto=4),
    g("fade", t_try, txt(180, 34, "keep only the best product ending here", 13, MUT, extra=' font-weight="600"')),
    g("pop", t_seq0, code_txt(cx(0), Y + 62, "3", 20, LW)),
    g("pop", t_seq1, code_txt(cx(1), Y + 62, MINUS + "2", 20, LW)),
    g("pop", t_seq2, code_txt(cx(2), Y + 62, "4", 20, LW)),
    swap_text(cx(3), Y + 62, [MINUS + "4", MINUS + "1"], [t_m1, t_fresh], fs=20, fills=[CORAL, LW]),
    g("fade", t_m1, txt(cx(3), Y + 82, f"4 {TIMES} {MINUS}1", 12, MUT)),
    g("fade", t_try, panel(8, 150, 344, 40)),
    g("fade", t_try, txt(22, 176, "the trick's best", 15, LW, anchor="start", extra=' font-weight="600"')),
    swap_text(330, 177, ["3", "4"], [t_seq0, t_seq2], fs=22, fills=[LW, CORAL], anchor="end"),
    g("fade", t_but, bracket(0, 3, Y - 8, 50, LIME, 0.22) + panel(8, 200, 344, 40)),
    g("fade", t_but, txt(22, 226, "the true best, 3 \u00d7 \u22122 \u00d7 4 \u00d7 \u22121", 14, LW, anchor="start", extra=' font-weight="600"') + code_txt(330, 227, "24", 22, LIME, anchor="end")),
    g("pop", t_miss, txt(180, 270, "the trick missed it", 17, CORAL, extra=' font-weight="600"')),
])

# ---------- The key idea ----------
c = 11
t_dp, t_built, t_two, t_big, t_small, t_flip = T(c, "This is dynamic programming"), T(c, "The answer for each"), T(c, "save two values"), T(c, "The biggest product"), T(c, "and the smallest"), T(c, "The smallest is the one")
Y = 78
figs["KeyIdea"] = "\n".join([
    g("fade", t_dp, txt(180, 20, "dynamic programming \u00b7 part 24", 14, MUT, extra=' font-weight="600"')),
    row(Y, d=0.2, stagger=0.08, upto=3),
    g("fade", t_built, ptr_down(cx(2), Y - 10, "here", LW)),
    g("fade", t_two, panel(12, 140, 160, 84) + panel(188, 140, 160, 84)),
    g("fade", t_big, bracket(2, 2, Y - 8, 50, LIME, 0.22) + txt(92, 164, "biggest ending here", 13, MUT) + code_txt(92, 208, "4", 32, LIME)),
    g("fade", t_small, bracket(0, 2, Y - 8, 50, CORAL, 0.15, dash=True) + txt(268, 164, "smallest ending here", 13, MUT) + code_txt(268, 208, MINUS + "24", 32, CORAL)),
    g("pop", t_flip, txt(180, 262, "a negative can swap them", 16, LIME, extra=' font-weight="600"')),
])

# ---------- Why it works: a negative flips the order ----------
c = 12
t_runs, t_r1, t_r2, t_r3, t_mul, t_x, t_after, t_flipped, t_became = (T(c, "Take the runs"), T(c, "Four alone"), T(c, "minus two times four"), T(c, "and three times both"),
                                                                    T(c, "They multiply to"), T(c, "Now multiply each"), T(c, "They become"), T(c, "The order flips"), T(c, "The smallest became"))
RY = [56, 108, 160]
labels = ["[4]", f"[{MINUS}2, 4]", f"[3, {MINUS}2, 4]"]
before = [4, -8, -24]
after = [-4, 8, 24]
bfill = [(LIME, G), (LW, G), (CORAL, INK)]     # biggest, middle, smallest
afill = [(CORAL, INK), (LW, G), (LIME, G)]
fl = [g("fade", t_runs, txt(24, 34, "runs ending at 4", 13, MUT, anchor="start", extra=' font-weight="600"')),
      g("fade", t_x, txt(214, 34, f"after {TIMES} {MINUS}1", 13, MUT, extra=' font-weight="600"'))]
for k in range(3):
    y = RY[k]
    t_lab = [t_r1, t_r2, t_r3][k]
    fl.append(g("up", t_lab, code_txt(24, y + 26, labels[k], 13, LW, anchor="start")))
    fl.append(g("pop", t_mul + 0.35 * k, f'<rect x="112" y="{y}" width="68" height="40" rx="10" fill="{MID}"/>' + code_txt(146, y + 27, fmt(before[k]), 18, LW)))
    fl.append(g("fade", t_x + 0.1 * k, arrow(f"M186 {y + 20} H238 m-8 -7 l8 7 l-8 7", LW, 2.5)))
    fl.append(g("pop", t_after + 0.35 * k, f'<rect x="248" y="{y}" width="68" height="40" rx="10" fill="{MID}"/>' + code_txt(282, y + 27, fmt(after[k]), 18, LW)))
    fl.append(g("fade", t_flipped, f'<rect x="248" y="{y}" width="68" height="40" rx="10" fill="{afill[k][0]}"/>' + code_txt(282, y + 27, fmt(after[k]), 18, afill[k][1])))
    fl.append(g("fade", t_flipped, f'<rect x="112" y="{y}" width="68" height="40" rx="10" fill="{bfill[k][0]}"/>' + code_txt(146, y + 27, fmt(before[k]), 18, bfill[k][1])))
fl.append(g("pop", t_became, txt(180, 250, "smallest \u2192 biggest", 18, LIME, extra=' font-weight="600"')))
figs["FlipOrder"] = "\n".join(fl)

# ---------- Why it works: three choices ----------
c = 13
t_best3, t_alone, t_big, t_small, t_pos, t_neg, t_zero = (T(c, "The best run ending at"), T(c, "The number alone"), T(c, "Or the number times the biggest"),
                                                           T(c, "Or the number times the smallest"), T(c, "A positive number wants"), T(c, "and a negative one wants"), T(c, "A zero makes all three"))
ch = [("the number alone", -1, LW, t_alone), (f"{TIMES} biggest before (4)", -4, CORAL, t_big), (f"{TIMES} smallest before ({MINUS}24)", 24, LIME, t_small)]
tc = [g("fade", t_best3, txt(180, 18, f"at {MINUS}1, the three choices", 13, MUT, extra=' font-weight="600"'))]
for k, (lab, v, col, t) in enumerate(ch):
    y = 28 + k * 48
    tc.append(g("up", t, panel(8, y, 344, 42) + txt(20, y + 27, lab, 14, LW, anchor="start", extra=' font-weight="600"') + code_txt(336, y + 29, fmt(v), 20, col, anchor="end")))
tc.append(g("up", t_pos, panel(8, 182, 344, 32) + txt(22, 203, "positive number: wants the biggest", 14, LW, anchor="start", extra=' font-weight="600"')))
tc.append(g("up", t_neg, panel(8, 220, 344, 32) + txt(22, 241, "negative number: wants the smallest", 14, LW, anchor="start", extra=' font-weight="600"')))
tc.append(g("up", t_zero, panel(8, 258, 344, 32) + txt(22, 279, "zero: all three become 0, a fresh start", 14, LIME, anchor="start", extra=' font-weight="600"')))
figs["ThreeChoices"] = "\n".join(tc)

# ---------- The walk ----------
SY = 56   # cell row y
PY = 108  # readout panels
PXS = [12, 126, 240]


def walk_figure(steps, anchors, init, final_out=None):
    """steps: indexes into EV, in order. anchors[k] = dict(arr, cand, hi, lo, best, status). init = (hi, lo, best) strings."""
    first = steps[0]
    base = "".join(g("up", 0.2 + 0.06 * i, cell(i, SY)) for i in range(N))
    start_cell = EV[first - 1][0] if first > 0 else EV[0][0]
    hops = [(anchors[k]["arr"], -PITCH) for k, s in enumerate(steps) if EV[s][0] != start_cell]
    ptr = g("fade", 0.3, walk(ptr_down(cx(EV[steps[-1]][0]), SY - 14, "now", LW), hops))
    cand_v, cand_t = ["\u2013"], [0.3]
    hi_v, hi_t, hi_f = [init[0]], [0.3], [MUT if init[0] == "\u2013" else LIME]
    lo_v, lo_t, lo_f = [init[1]], [0.3], [MUT if init[1] == "\u2013" else CORAL]
    b_v, b_t, b_f = [init[2]], [0.3], [MUT if init[2] == "\u2013" else LW]
    st_v, st_t, st_f = [anchors[0].get("intro", "walk the row once")], [0.3], [MUT]
    for k, s in enumerate(steps):
        i, x, a_, b_, hi, lo, best = EV[s]
        an = anchors[k]
        cand_v.append(fmt(x) if a_ is None else f"{fmt(x)}  |  {fmt(a_)}  |  {fmt(b_)}")
        cand_t.append(an["cand"])
        hi_v.append(fmt(hi)); hi_t.append(an["hi"]); hi_f.append(LIME)
        lo_v.append(fmt(lo)); lo_t.append(an["lo"]); lo_f.append(CORAL)
        prev_best = EV[s - 1][6] if s > 0 else None
        up = prev_best is None or best > prev_best
        if an.get("best") is not None:
            b_v.append(fmt(best)); b_t.append(an["best"]); b_f.append(LIME if up else LW)
        st_v.append(an["status"]); st_t.append(an["hi"]); st_f.append(LIME if up else LW)
    px = [panel(PXS[j], PY, 108, 72) for j in range(3)]
    heads = [txt(PXS[0] + 54, PY + 22, "biggest", 13, MUT), txt(PXS[1] + 54, PY + 22, "smallest", 13, MUT), txt(PXS[2] + 54, PY + 22, "best so far", 13, MUT)]
    return "\n".join([
        base, ptr, *px, *heads,
        swap_text(PXS[0] + 54, PY + 58, hi_v, hi_t, fs=30, fills=hi_f),
        swap_text(PXS[1] + 54, PY + 58, lo_v, lo_t, fs=30, fills=lo_f),
        swap_text(PXS[2] + 54, PY + 58, b_v, b_t, fs=30, fills=b_f),
        panel(12, 190, 336, 40),
        txt(24, 215, "choices", 12, MUT, anchor="start"),
        swap_text(214, 216, cand_v, cand_t, fs=16, fill=LW),
        panel(12, 238, 336, 38),
        swap_text(180, 262, st_v, st_t, fs=14, fills=st_f, code=False),
    ])


c = 14
A = lambda ph, nth=0: T(c, ph, nth)
anch = [
    dict(arr=A("First is three"), cand=A("First is three") + 0.2, hi=A("start at three"), lo=A("start at three") + 0.05, best=A("start at three") + 0.1, status="start: all three are 3"),
    dict(arr=A("Next is minus two"), cand=A("Three times minus two"), hi=A("The biggest is minus two"), lo=A("The smallest is minus six"), best=None,
         status=f"biggest {MINUS}2 (alone), smallest {MINUS}6"),
    dict(arr=A("Next is four"), cand=A("Minus two times four"), hi=A("The biggest is four"), lo=A("The smallest is minus twenty four"), best=A("The best is four"),
         status=f"biggest 4 (alone), smallest {MINUS}24"),
]
figs["WalkFirst"] = walk_figure([0, 1, 2], anch, ("\u2013", "\u2013", "\u2013"))

c = 15
A = lambda ph, nth=0: T(c, ph, nth)
anch2 = [
    dict(arr=A("Next is minus one"), cand=A("Four times minus one"), hi=A("The biggest is twenty four"), lo=A("The smallest is minus four"), best=A("The best is twenty four"),
         status=f"biggest 24, smallest {MINUS}4: new best!"),
    dict(arr=A("Next is zero"), cand=A("Every product times zero"), hi=A("both fall to zero"), lo=A("both fall to zero") + 0.05, best=None, status="everything times 0 is 0"),
]
figs["WalkSecond"] = walk_figure([3, 4], anch2, ("4", f"{MINUS}24", "4"))

c = 16
A = lambda ph, nth=0: T(c, ph, nth)
anch3 = [
    dict(arr=A("Next is five"), cand=A("Zero times five"), hi=A("The biggest is five"), lo=A("the smallest is zero"), best=None, status="5 alone beats 0"),
    dict(arr=A("Next is minus two"), cand=A("Five times minus two"), hi=A("The biggest is zero"), lo=A("the smallest is minus ten"), best=None, status=f"biggest 0, smallest {MINUS}10"),
]
t_ans = A("The answer is twenty four")
w3 = walk_figure([5, 6], anch3, ("0", "0", "24"))
figs["WalkThird"] = "\n".join([
    w3,
    g("fade", t_ans, "".join(cell(i, SY, LIME) for i in range(4)) + bracket(0, 3, SY - 8, 50, LIME, 0.25)),
    g("fade", t_ans, panel(12, 238, 336, 38) + txt(180, 262, f"best run: 3, {MINUS}2, 4, {MINUS}1. Product 24.", 14, LIME, extra=' font-weight="600"')),
])

# ---------- The code ----------
c = 17
SRC = source_lines("max_product")
CODE = [colorize(l) for l in SRC]
assert len(CODE) == 9, SRC
cues = [((1, 1), T(c, "Start best")), ((2, 2), T(c, "For each number after")), ((3, 4), T(c, "multiply it by")), ((5, 5), T(c, "The new biggest is")),
        ((6, 6), T(c, "The new smallest is")), ((7, 7), T(c, "Keep the larger")), ((8, 8), T(c, "Return best"))]
Y0, LH = 8, 24
bars = []
for k, ((a, b), t) in enumerate(cues):
    y = Y0 + 44 + a * LH - 17
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(b - a + 1) * LH - 2}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(cues) - 1:
        rect = f'<g class="out" style="--d:{cues[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = code_window(CODE, y0=Y0, lh=LH, h=len(CODE) * LH + 34, under=bars)

# ---------- The cost ----------
c = 18
t_plain, t_run, t_pass, t_mem = T(c, "multiplying every run from scratch"), T(c, "A running product per start"), T(c, "One pass takes"), T(c, "The extra memory")
figs["Cost"] = "\n".join([
    txt(180, 24, "20,000 numbers", 15, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 52, "multiply every run from scratch", 13, MUT, anchor="start", cls="fade", d=t_plain),
    f'<rect class="grow" style="--d:{t_plain + 0.1:.2f}s" x="16" y="58" width="328" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 98, "about 1.3 trillion", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_plain + 0.9),
    txt(16, 124, "running product per start", 13, MUT, anchor="start", cls="fade", d=t_run),
    f'<rect class="grow" style="--d:{t_run + 0.1:.2f}s" x="16" y="130" width="227" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 170, "about 200 million", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_run + 0.9),
    txt(16, 196, "one pass", 13, MUT, anchor="start", cls="fade", d=t_pass),
    f'<rect class="grow" style="--d:{t_pass + 0.1:.2f}s" x="16" y="202" width="126" height="22" rx="5" fill="{LIME}"/>',
    txt(344, 242, "about 20,000", 14, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t_pass + 0.9),
    g("fade", t_mem, code_txt(180, 268, "memory: best, hi, lo", 15, LIME)),
    caption("Bar length = number of digits.", t_mem + 1.6, y=288, color=MUT, fs=13),
])

# ---------- Watch out ----------
c = 19
t_slip, t_then, t_try, t_four, t_sixteen, t_fix = T(c, "A common slip"), T(c, "Then the smallest uses"), T(c, "Try minus two"), T(c, "The best product is four"), T(c, "But the slip gives"), T(c, "Multiply both before")
figs["WatchOut"] = "\n".join([
    g("fade", t_slip, panel(8, 12, 344, 74)),
    g("fade", t_slip, code_txt(20, 40, "hi = max(x, hi * x, lo * x)", 14, LW, anchor="start") + txt(338, 40, "changes hi", 13, MUT, anchor="end")),
    g("fade", t_then, code_txt(20, 70, "lo = min(x, hi * x, lo * x)", 14, CORAL, anchor="start") + txt(338, 70, "new hi!", 13, CORAL, anchor="end", extra=' font-weight="600"')),
    g("up", t_try, "".join(f'<rect x="{80 + k * 70}" y="104" width="60" height="40" rx="8" fill="{LW}"/>' + code_txt(110 + k * 70, 132, MINUS + "2", 20, G) for k in range(3))),
    g("fade", t_four, panel(8, 156, 344, 36) + txt(22, 180, "the best product", 15, LW, anchor="start", extra=' font-weight="600"') + code_txt(338, 181, "4  \u2713", 18, LIME, anchor="end")),
    g("fade", t_sixteen, panel(8, 198, 344, 36) + txt(22, 222, "the slip gives", 15, LW, anchor="start", extra=' font-weight="600"') + code_txt(338, 223, "16  \u2717", 18, CORAL, anchor="end")),
    g("fade", t_fix, panel(8, 242, 344, 40) + code_txt(20, 267, "a = hi * x ; b = lo * x ; then update", 12, LIME, anchor="start")),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if CARDS else "(default timings)")
