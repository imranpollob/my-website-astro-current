"""Generate the lc-two-sum-ii-input-array-is-sorted short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-two-sum-ii-input-array-is-sorted/figures.py \
    src/components/shorts/figures/lc-two-sum-ii-input-array-is-sorted
Animation timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json),
so run `npm run narrate -- <slug>` first.
"""
import json, os, re, sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace, trace_binary, trace_brute, two_sum  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-two-sum-ii-input-array-is-sorted"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

A = [-3, 0, 3, 5, 11, 15, 19]
TARGET = 14
N = len(A)
PAIRS = list(combinations(range(N), 2))
WALK = trace(A, TARGET)
BRUTE = trace_brute(A, TARGET)
BIN = trace_binary(A, TARGET)
assert two_sum(A, TARGET) == [3, 5]
assert [(l, r, s) for l, r, s, _ in WALK] == [(0, 6, 16), (0, 5, 12), (1, 5, 15), (1, 4, 11), (2, 4, 14)]
assert len(BRUTE) == 13 and len(PAIRS) == 21
assert [[m for _, _, m in e[2]] for e in BIN] == [[3, 5, 6], [4, 5], [4]]
# counted on the long list in test_solution.py
N_BIG, BRUTE_BIG, BIN_BIG, WALK_BIG = 30_000, 449_985_000, 417_233, 29_999

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"]
YAML_LINES = open(os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")).read().split("\n")


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def body_start(card):
    """Index of the first body word: the narration reads the title before the text."""
    c = CARDS[card - 1]
    titles = [l.split("title:", 1)[1].strip() for l in YAML_LINES if re.match(r"  (- |  )title:", l)]
    words = [norm(w) for w in c["text"].split()]
    for t in titles:
        tw = [norm(w) for w in t.split()]
        if words[:len(tw)] == tw:
            return len(tw)
    return 0


def T(card, phrase, nth=0):
    """Start time of the nth occurrence of phrase in a card's narration body (the cover is card 1)."""
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(body_start(card), len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase)
    return c["words"][hits[nth]][0]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def fmt(v):
    return ("\u2212" if v < 0 else "") + f"{abs(v):,}"


def plus(a, b):
    return f"{fmt(a)} + {fmt(b)}" if b >= 0 else f"{fmt(a)} \u2212 {abs(b)}"


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def gone(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    assert t_out > t_in, (t_in, t_out)
    return g("out", t_out, g("fade", t_in, inner))


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, weight=None, code=False):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cl}"' if cl else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, cls, d, weight=600)


def code_txt(x, y, s, fs=16, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, cls, d, weight=600, code=True)


def caption(s, d, y=282, color=LIME, fs=15):
    return bold(180, y, s, fs, color, cls="fade", d=d)


def swap(x, y, items, fs=18, anchor="middle", code=True):
    """items: (text, time, colour). Each shows from its time and is replaced by the next one."""
    parts = []
    for k, (v, t, col) in enumerate(items):
        if k:
            assert t > items[k - 1][1], (v, t, items[k - 1])
        el = txt(x, y, v, fs, col, anchor, "fade", t, weight=600, code=code)
        if k < len(items) - 1:
            el = g("out", items[k + 1][1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx) in time order, each layer removes one offset."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out


def panel(x, y, w, h, fill=P, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2.5"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="10" fill="{fill}"{s}/>'


# ---------- the row of cells ----------
CW, CH, STEP, X0 = 40, 40, 46, 22


def ccx(i):
    return X0 + CW / 2 + i * STEP


def cell(i, y, v, fill=LW, ink=G, fs=18):
    return (f'<rect x="{X0 + i * STEP:g}" y="{y:g}" width="{CW}" height="{CH}" rx="7" fill="{fill}"/>'
            + code_txt(ccx(i), y + CH / 2 + 6.5, fmt(v), fs, ink))


def row(y, cls="", d=0.2, stagger=0.07):
    return "".join(g(cls, d + stagger * i, cell(i, y, v)) if cls else cell(i, y, v) for i, v in enumerate(A))


def dim(i, y, t, t_out=None):
    el = cell(i, y, A[i], fill=MID, ink=MUT)
    return gone(t, t_out, el) if t_out is not None else g("fade", t, el)


def paint(i, y, fill=LIME, ink=G):
    return cell(i, y, A[i], fill=fill, ink=ink)


def ring(i, y, color=LIME, w=3):
    return f'<rect x="{X0 + i * STEP - 3:g}" y="{y - 3:g}" width="{CW + 6}" height="{CH + 6}" rx="9" fill="none" stroke="{color}" stroke-width="{w}"/>'


def positions(y, t=None, base=1, color=MUT):
    s = "".join(bold(ccx(i), y, str(i + base), 13, color) for i in range(N))
    return g("fade", t, s) if t is not None else s


def tri_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-8 12 h16 z" fill="{color}"/>'
            + bold(x, y + 27, label, 13, color))


# ---------- the table of every pair ----------
TX, TY, TW, TH = 58, 50, 47, 29


def cell_xy(i, j):
    """Top left of the cell for the pair (i, j): row i is the smaller number, column j the larger."""
    return TX + (j - 1) * TW, TY + i * TH


def box(i, j, fill=P, ink=LW, val=True, stroke=None, op=1):
    x, y = cell_xy(i, j)
    s = f' stroke="{stroke}" stroke-width="2.5"' if stroke else ""
    o = f' fill-opacity="{op}"' if op != 1 else ""
    out = f'<rect x="{x:g}" y="{y:g}" width="{TW - 4}" height="{TH - 4}" rx="5" fill="{fill}"{o}{s}/>'
    if val:
        out += code_txt(x + (TW - 4) / 2, y + 17.5, fmt(A[i] + A[j]), 14, ink)
    return out


def table_heads():
    out = [bold(8, 20, "smaller \u2193", 13, MUT, anchor="start"), bold(TX + 3 * TW - 2, 20, "larger \u2192", 13, MUT)]
    for j in range(1, N):
        x, _ = cell_xy(0, j)
        out.append(code_txt(x + (TW - 4) / 2, 42, fmt(A[j]), 15, LW))
    for i in range(N - 1):
        _, y = cell_xy(i, 1)
        out.append(code_txt(TX - 22, y + 18, fmt(A[i]), 15, LW))
    return g("fade", 0.15, "".join(out))


def cross_column(j, rows, t, color=CORAL):
    """A line down the cells of column j that are being ruled out."""
    x, y0 = cell_xy(min(rows), j)
    _, y1 = cell_xy(max(rows), j)
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{x + (TW - 4) / 2:g} {y0 + 2:g} V{y1 + TH - 6:g}" '
            f'fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round"/>')


def cross_row(i, cols, t, color=CORAL):
    x0, y = cell_xy(i, min(cols))
    x1, _ = cell_xy(i, max(cols))
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{x0 + 3:g} {y + (TH - 4) / 2:g} H{x1 + TW - 7:g}" '
            f'fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round"/>')


def ruled_out():
    """For each sum of the walk, the still open pairs it rules out (not the pair itself)."""
    open_pairs = set(PAIRS)
    out = []
    for l, r, _, move in WALK:
        open_pairs.discard((l, r))
        lost = set()
        if move == "right":
            lost = {p for p in open_pairs if p[1] == r}
        elif move == "left":
            lost = {p for p in open_pairs if p[0] == l}
        open_pairs -= lost
        out.append(sorted(lost))
    return out, sorted(open_pairs)


LOST, NEVER = ruled_out()
assert [len(x) for x in LOST] == [5, 4, 3, 2, 0] and len(NEVER) == 2


# ---------- code windows ----------
KWS = r"\b(?:def|for|in|while|if|elif|else|return)\b"


def source_lines(fn_name):
    src = open(os.path.join(HERE, "solution.py")).read().split("\n")
    start = src.index(next(l for l in src if l.startswith(f"def {fn_name}(")))
    out = [src[start]]
    for l in src[start + 1:]:
        if l.strip() == "" or not l.startswith(" "):
            break
        out.append(l)
    return out


def code_window(lines, y0=6, lh=21, fs=12, hls=(), d0=0.2):
    """lines: raw source lines. hls: (line indexes, time in, time out or None) highlights."""
    h = len(lines) * lh + 34
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for idxs, t_in, t_out in hls:
        a, b = min(idxs), max(idxs)
        r = f'<rect x="14" y="{y0 + 44 + a * lh - 15}" width="332" height="{(b - a + 1) * lh - 2}" rx="4" fill="{MID}"/>'
        out.append(gone(t_in, t_out, r) if t_out is not None else g("fade", t_in, r))
    for i, line in enumerate(lines):
        ind = (len(line) - len(line.lstrip(" "))) // 4
        assert 22 + 16 * ind + 0.6 * fs * len(line.strip()) < 346, line
        spans = "".join(f'<tspan fill="{LIME if re.fullmatch(KWS, t) else LW}">{esc(t)}</tspan>'
                        for t in re.split(f"({KWS})", line.strip()) if t)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.09 * i:.2f}s" x="{22 + 16 * ind}" y="{y0 + 44 + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    assert y0 + h < 296
    return "\n".join(out)


def chain(items):
    """items: (line indexes, time). Each highlight leaves when the next arrives."""
    return [(idx, t, items[k + 1][1] - 0.05 if k + 1 < len(items) else None) for k, (idx, t) in enumerate(items)]


figs = {}

# ---------- 1. Cover: the list, the target, the answer ----------
figs["Cover"] = "\n".join([
    g("pop", 0.1, panel(108, 14, 144, 46, P, LIME) + code_txt(180, 44, f"target {TARGET}", 20, LIME)),
    row(102, cls="up", d=0.3),
    positions(96, t=0.9),
    g("pop", 1.3, paint(2, 102) + paint(4, 102)),
    g("fade", 1.6, f'<path d="M{ccx(2):g} 150 v16 H{ccx(4):g} v-16" fill="none" stroke="{LIME}" stroke-width="3" stroke-linejoin="round"/>'),
    g("pop", 1.9, code_txt(ccx(3), 196, "3 + 11 = 14", 22, LW)),
    g("pop", 2.3, code_txt(ccx(3), 238, "answer [3, 5]", 22, LIME)),
    caption("Where do the two numbers stand?", 2.7, y=278, color=MUT, fs=14),
])

# ---------- 2. The problem: tries by hand, then positions ----------
c = 2
t_tar = T(c, "the target here")
t1, t2, t3 = T(c, "Minus three plus"), T(c, "Zero plus nineteen"), T(c, "Three plus eleven")
t_ret, t_count, t_ans = T(c, "Return where"), T(c, "counting from one"), T(c, "so three and five")
Y2 = 70
tries = [(0, 5, t1, T(c, "too small"), "too small", CORAL), (1, 6, t2, T(c, "too big"), "too big", CORAL),
         (2, 4, t3, T(c, "exactly fourteen"), "that is the target", LIME)]
el = [g("pop", t_tar, panel(118, 8, 124, 36) + code_txt(180, 32, f"target {TARGET}", 16, LIME)), row(Y2, cls="up")]
for k, (i, j, t, tv, verdict, col) in enumerate(tries):
    r = ring(i, Y2, col) + ring(j, Y2, col)
    el.append(gone(t, tries[k + 1][2] - 0.1, r) if k < 2 else g("fade", t, r))
el.append(g("pop", tries[2][3], paint(2, Y2) + paint(4, Y2)))
el.append(panel(30, 148, 300, 70))
el.append(swap(180, 178, [(f"{plus(A[i], A[j])} = {A[i] + A[j]}", t + 0.2, LIME if col == LIME else LW) for i, j, t, tv, v, col in tries], fs=22))
# each verdict leaves with its own sum, so it never sits under the next one
for k, (i, j, t, tv, v, col) in enumerate(tries):
    line = bold(180, 205, v, 14, col, cls="fade", d=tv)
    el.append(g("out", tries[k + 1][2] + 0.1, line) if k < 2 else line)
el.append(positions(Y2 - 8, t=t_count, color=MUT))
el.append(g("pop", t_ans, bold(ccx(2), Y2 - 8, "3", 16, LIME) + bold(ccx(4), Y2 - 8, "5", 16, LIME)
            + f'<circle cx="{ccx(2):g}" cy="{Y2 - 13}" r="10" fill="none" stroke="{LIME}" stroke-width="2"/>'
            + f'<circle cx="{ccx(4):g}" cy="{Y2 - 13}" r="10" fill="none" stroke="{LIME}" stroke-width="2"/>'))
el.append(g("fade", t_ret, bold(180, 244, "answer with positions, not values", 13, MUT)))
el.append(g("pop", t_ans + 0.2, code_txt(180, 278, "[3, 5]", 24, LIME)))
figs["TheProblem"] = "\n".join(el)

# ---------- 3. The rules ----------
c = 3
rules = [
    ("up to 30,000 numbers", "sorted, repeats allowed", LIME, T(c, "The list can hold"), T(c, "sorted with")),
    ("exactly one answer", "one place, used only once", MUT, T(c, "Exactly one pair"), T(c, "and one place")),
    ("only a few variables", "so no map of seen numbers", CORAL, T(c, "You may keep"), T(c, "so no map")),
    ("every pair of places", f"up to {BRUTE_BIG:,} sums", CORAL, T(c, "And every pair"), T(c, "almost four hundred")),
]
el = []
for k, (rule, imp, col, d1, d2) in enumerate(rules):
    y = 8 + k * 72
    el.append(g("up", d1, panel(8, y, 344, 64) + code_txt(24, y + 27, rule, 16, LW, anchor="start")))
    el.append(g("fade", d2, bold(24, y + 51, "\u2192 " + imp, 14, col, anchor="start")))
figs["TheRules"] = "\n".join(el)

# ---------- 4. Think first: the partner of each number ----------
c = 4
t_take, t_need = T(c, "Take minus three"), T(c, "it needs seventeen")
t_zero, t_three, t_each, t_where = T(c, "Zero needs"), T(c, "and three needs"), T(c, "Each number has"), T(c, "where could that")
Y4 = 30
el = [row(Y4, cls="up")]
pick = [(0, t_take), (1, t_zero), (2, t_three + 0.3)]
for k, (i, t) in enumerate(pick):
    r = ring(i, Y4, LIME)
    el.append(gone(t, pick[k + 1][1] - 0.05, r) if k < 2 else gone(t, t_each, r))
for k, (i, t) in enumerate([(0, t_need), (1, t_zero + 0.5), (2, t_three + 0.8)]):
    y = 104 + k * 40
    line = f"{TARGET} \u2212 ({fmt(A[i])}) = {TARGET - A[i]}" if A[i] < 0 else f"{TARGET} \u2212 {A[i]} = {TARGET - A[i]}"
    el.append(g("up", t, panel(30, y, 300, 34) + bold(46, y + 22, f"{fmt(A[i])} needs", 14, LW, anchor="start")
                + code_txt(314, y + 23, line, 15, LIME, anchor="end")))
el.append(g("fade", t_each, bold(180, 244, "one partner each", 14, LW)))
el.append(g("fade", t_where, ring(4, Y4, LIME) + f'<path d="M{ccx(3) - 20:g} {Y4 + CH + 10} H{ccx(6) + 16:g} m-9 -7 l9 7 l-9 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'))
el.append(caption("Sorted: where would it be?", t_where + 0.2, y=278))
figs["Partner"] = "\n".join(el)

# ---------- 5. Think first: the table of sums ----------
c = 5
t_lay, t_row, t_grow, t_col, t_so = T(c, "Lay every pair"), T(c, "Read a row"), T(c, "only grow"), T(c, "Read a column"), T(c, "So what can")
el = [table_heads()]
for n, (i, j) in enumerate(PAIRS):
    el.append(g("pop", t_lay + 0.05 * n, box(i, j)))
# one row, read to the right
el.append(gone(t_row, t_col - 0.1, "".join(g("fade", t_row + 0.28 * (j - 1), box(0, j, LIME, G)) for j in range(1, N))))
# one column, read downward
el.append(gone(t_col, t_so - 0.1, "".join(g("fade", t_col + 0.28 * i, box(i, 6, LIME, G)) for i in range(N - 1))))
el.append(swap(180, 252, [("\u2192 sums grow", t_grow, LIME), ("\u2193 sums grow", t_col + 1.0, LIME), ("and the neighbours of this one?", t_so, LW)], fs=15, code=False))
x, y = cell_xy(1, 4)
el.append(g("pop", t_so, box(1, 4, LW, G, stroke=CORAL)))
el.append(caption(f"target {TARGET}", t_so + 0.6, y=282, color=MUT, fs=14))
figs["SumTable"] = "\n".join(el)

# ---------- 7. The obvious way: every pair ----------
c = 7
t_start, t_then, t_zrow, t_three7 = T(c, "Start with minus"), T(c, "Then do the same"), T(c, "for zero"), T(c, "then three")
t_over, t_still, t_13 = T(c, "Zero plus fifteen"), T(c, "yet zero plus nineteen"), T(c, "The thirteenth pair")
when = {}
for k, (i, j, _) in enumerate(BRUTE[:6]):
    when[i, j] = t_start + 0.2 + k * (t_then - t_start - 0.4) / 6
for k, (i, j, _) in enumerate(BRUTE[6:9]):
    when[i, j] = t_zrow + k * 0.22
# the rest of zero's row waits for its own words, then row three runs just before "thirteenth"
when[1, 5] = t_over
when[1, 6] = t_still + 0.3
when[2, 3] = t_13 - 0.6
when[2, 4] = t_13 + 0.1
assert [when[i, j] for i, j, _ in BRUTE] == sorted(when.values()) and len(when) == 13, when
el = [table_heads()]
for i, j in PAIRS:
    el.append(g("fade", 0.3, box(i, j, P, MUT, val=False)))
for i, j, s in BRUTE:
    el.append(g("pop", when[i, j], box(i, j, LW, G)))
el.append(g("fade", t_over + 0.2, box(1, 5, CORAL, INK)))
el.append(g("fade", t_still + 0.5, box(1, 6, CORAL, INK)))
el.append(g("pop", t_13 + 0.5, box(2, 4, LIME, G, stroke=LW)))
el.append(swap(180, 252, [(f"sum {k + 1}: {plus(A[i], A[j])} = {fmt(s)}", when[i, j] + 0.02, LIME if s == TARGET else (CORAL if (i, j) in ((1, 5), (1, 6)) else LW))
                          for k, (i, j, s) in enumerate(BRUTE)], fs=16))
el.append(swap(180, 282, [("15 is already past 14", t_over + 0.5, CORAL), ("19 can only be bigger still", t_still + 0.6, CORAL),
                          ("found on the 13th sum", t_13 + 0.8, LIME)], fs=14, code=False))
figs["EveryPair"] = "\n".join(el)

# ---------- 8. The cost of every pair ----------
c = 8
brute = source_lines("two_sum_brute")
assert len(brute) == 7
t_loops, t_big, t_never, t_still8 = T(c, "Two loops"), T(c, "For thirty thousand"), T(c, "The sorted order"), T(c, "So sums that")
figs["PairCost"] = "\n".join([
    code_window(brute, y0=6, lh=21, hls=chain([((2, 3), t_loops), ((4,), t_never)])),
    bold(180, 208, f"our 7 numbers: {len(BRUTE)} sums to the hit", 14, MUT, cls="fade", d=1.5),
    g("fade", t_big, bold(180, 232, f"{N_BIG:,} numbers, up to:", 13, MUT)),
    g("pop", t_big + 1.6, code_txt(180, 262, f"{BRUTE_BIG:,} sums", 22, CORAL)),
    caption("The order is never used.", t_still8, y=290, color=LW, fs=14),
])

# ---------- 9 and 10. Halving: look for each partner ----------
Y9 = 78


def bracket(lo, hi, color=LW):
    return (f'<path d="M{X0 + lo * STEP:g} {Y9 + CH + 8} v8 H{X0 + hi * STEP + CW:g} v-8" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>'
            + bold((ccx(lo) + ccx(hi)) / 2, Y9 + CH + 34, "search here", 13, color))


def middle(m, color=LIME):
    return ring(m, Y9, color) + tri_down(ccx(m), Y9 - 8, "middle", color)


def tri_down(x, y, label, color=LIME):
    return f'<path d="M{x:g} {y:g} l-8 -11 h16 z" fill="{color}"/>' + bold(x, y - 16, label, 13, color)


def first_tag(i):
    return bold(ccx(i), Y9 - 14, "first", 13, LIME)


c = 9
t_name, t_m3, t_chk = T(c, "This halving"), T(c, "Minus three needs"), T(c, "Check the middle")
t5, t15, t19, t_no = T(c, "Five is too"), T(c, "Fifteen is too"), T(c, "Nineteen is too"), T(c, "Seventeen is not")
t_drop = T(c, "drop the left")
assert BIN[0][2] == [(1, 6, 3), (4, 6, 5), (6, 6, 6)]
el = [
    bold(180, 20, "binary search", 15, LIME, cls="fade", d=t_name),
    row(Y9, cls="up"),
    g("fade", t_m3, paint(0, Y9) + first_tag(0)),
    g("fade", t_m3 + 0.4, code_txt(180, 184, f"needs {TARGET} \u2212 (\u22123) = 17", 17, LW)),
    gone(t_chk, t_drop + 0.2, bracket(1, 6)),
    gone(t_drop + 0.2, t15 + 0.8, bracket(4, 6)),
    gone(t15 + 0.8, t19 + 0.8, bracket(6, 6)),
    gone(t_chk + 0.3, t15 - 0.1, middle(3, LIME)),
    gone(t15, t19 - 0.1, middle(5, LIME)),
    gone(t19, t_no, middle(6, LIME)),
    *[dim(i, Y9, t_drop + 0.2) for i in (1, 2, 3)],
    *[dim(i, Y9, t15 + 0.8) for i in (4, 5)],
    dim(6, Y9, t19 + 0.8),
    panel(30, 200, 300, 44),
    swap(180, 229, [("5 < 17: go right", t5 + 0.4, LW), ("15 < 17: go right", t15 + 0.4, LW), ("19 > 17: go left", t19 + 0.4, LW),
                    ("17 is not there", t_no, CORAL)], fs=18),
    g("fade", t_no + 0.5, bold(180, 274, "3 looks, and no partner for \u22123", 14, MUT)),
]
figs["HalvingFirst"] = "\n".join(el)

c = 10
t_z, t11, t15b, t_none = T(c, "zero needs fourteen"), T(c, "Eleven is too"), T(c, "Fifteen is too"), T(c, "nothing is left")
t_3, t_mid, t_found, t_pos, t_six = T(c, "Then three needs"), T(c, "The first middle"), T(c, "Found"), T(c, "at positions"), T(c, "after six looks")
assert BIN[1][2] == [(2, 6, 4), (5, 6, 5)] and BIN[2][2] == [(3, 6, 4)]
el = [
    row(Y9),
    dim(0, Y9, 0.1),
    # second number: zero
    gone(t_z, t_3 - 0.05, paint(1, Y9) + first_tag(1)),
    gone(t_z + 0.5, t11 + 1.2, bracket(2, 6)),
    gone(t11 + 1.2, t15b + 0.8, bracket(5, 6)),
    gone(t11, t15b - 0.1, middle(4)),
    gone(t15b, t_none, middle(5)),
    *[dim(i, Y9, t11 + 1.2, t_3 - 0.05) for i in (2, 3, 4)],
    *[dim(i, Y9, t15b + 0.8, t_3 - 0.05) for i in (5, 6)],
    # third number: three
    g("fade", t_3, dim(1, Y9, t_3) + paint(2, Y9) + first_tag(2)),
    g("fade", t_3 + 0.4, bracket(3, 6)),
    g("fade", t_mid + 0.4, middle(4)),
    g("pop", t_found, paint(4, Y9)),
    g("fade", t_pos, bold(ccx(2), 26, "3rd", 14, LIME) + bold(ccx(4), 26, "5th", 14, LIME)),
    panel(30, 196, 300, 48),
    swap(180, 226, [("needs 14", t_z + 0.3, LW), ("11 < 14: go right", t11 + 0.4, LW), ("15 > 14: go left", t15b + 0.4, LW),
                    ("nothing left to check", t_none, CORAL), ("needs 14 \u2212 3 = 11", t_3 + 0.3, LW),
                    ("11 = 11: found", t_found, LIME)], fs=18),
    g("pop", t_six, bold(180, 276, "3 + 2 + 1 = 6 looks", 15, LIME)),
]
figs["HalvingRest"] = "\n".join(el)

# ---------- 11. The cost of halving ----------
c = 11
t_hal, t_15, t_long, t_far, t_each = T(c, "Halving means"), T(c, "at most fifteen"), T(c, "On a test list"), T(c, "far better"), T(c, "But each new")
el = [bold(16, 22, "one search among 30,000 numbers", 14, LW, anchor="start", cls="fade", d=0.2)]
left = N_BIG
for k in range(5):
    y = 34 + k * 17
    w = 240 * left / N_BIG
    el.append(f'<rect class="grow" style="--d:{t_hal + 0.3 * k:.2f}s" x="16" y="{y}" width="{w:g}" height="13" rx="3" fill="{LIME}"/>')
    el.append(bold(16 + w + 8, y + 11, f"{left:,}", 13, MUT, anchor="start", cls="fade", d=t_hal + 0.3 * k + 0.2))
    left //= 2
el.append(g("pop", t_15, bold(344, 122, "\u2026 at most 15 looks", 15, LIME, anchor="end")))
el.append(g("fade", t_long, bold(16, 150, "our long list, answer at the very end", 13, LW, anchor="start")))
el.append(g("fade", t_long + 0.2, txt(16, 172, "every pair", 13, MUT, anchor="start")))
el.append(f'<rect class="grow" style="--d:{t_long + 0.3:.2f}s" x="16" y="178" width="328" height="16" rx="3" fill="{CORAL}"/>')
el.append(g("fade", t_long + 0.6, bold(344, 172, f"{BRUTE_BIG:,}", 13, CORAL, anchor="end")))
el.append(g("fade", t_long + 1.0, txt(16, 214, "halving", 13, MUT, anchor="start")))
el.append(f'<rect class="grow" style="--d:{t_long + 1.1:.2f}s" x="16" y="220" width="{328 * BIN_BIG / BRUTE_BIG:.2f}" height="16" fill="{LIME}"/>')
el.append(g("fade", t_long + 1.4, bold(26, 233, f"{BIN_BIG:,} looks", 13, LIME, anchor="start")))
el.append(g("up", t_each, panel(16, 248, 328, 46, P, CORAL) + bold(180, 268, "each new number starts over", 14, LW)
            + bold(180, 286, "and forgets what was learned", 14, CORAL)))
figs["HalvingCost"] = "\n".join(el)

# ---------- the walk row with the two pointers ----------
YW = 40
LOFF = 9


def side_x(i, side):
    return ccx(i) + (-LOFF if side == "left" else LOFF)


def pointer(side, start, moves, t_show, color=LIME):
    """moves: (time, delta in cells). Drawn at its end cell; it slides in from where it started."""
    end = start + sum(d for _, d in moves)
    return g("fade", t_show, walk(tri_up(side_x(end, side), YW + CH + 8, side, color), [(t, -d * STEP) for t, d in moves]))


# ---------- 12. The key idea ----------
c = 12
t_put, t_one, t_add = T(c, "Put one pointer"), T(c, "and one on"), T(c, "Add them")
t_big, t_mr, t_small, t_ml, t_keep = T(c, "If the sum is too big"), T(c, "move the right"), T(c, "If it is too"), T(c, "move the left"), T(c, "Nothing learned")
m_r, m_l = t_mr + 0.5, t_ml + 0.5
figs["KeyIdea"] = "\n".join([
    bold(180, 20, f"target {TARGET}", 14, MUT, cls="fade", d=0.2),
    row(YW, cls="up"),
    dim(6, YW, m_r + 0.4),
    dim(0, YW, m_l + 0.4),
    pointer("right", 6, [(m_r, -1)], t_one),
    pointer("left", 0, [(m_l, 1)], t_put),
    panel(30, 128, 300, 48),
    swap(180, 159, [("\u22123 + 19 = 16", t_add, CORAL), ("\u22123 + 15 = 12", m_r + 0.4, LW), ("0 + 15 = 15", m_l + 0.4, LW)], fs=22),
    g("up", t_big, panel(8, 188, 344, 36) + bold(22, 211, "sum too big", 14, CORAL, anchor="start")
      + bold(338, 211, "right pointer steps in \u2190", 14, LW, anchor="end")),
    g("up", t_small, panel(8, 232, 344, 36) + bold(22, 255, "sum too small", 14, LIME, anchor="start")
      + bold(338, 255, "left pointer steps in \u2192", 14, LW, anchor="end")),
    caption("Each sum drops one number for good.", t_keep, y=290, color=LIME, fs=14),
])

# ---------- 13. Why it works: too big ----------
c = 13
t_sum, t_minus, t_other, t_every, t_one13 = T(c, "Minus three plus nineteen"), T(c, "Minus three is the smallest"), T(c, "Every other partner"), T(c, "so every sum"), T(c, "One sum crosses")
x6, _ = cell_xy(0, 6)
el = [table_heads()]
for i, j in PAIRS:
    el.append(g("fade", 0.3, box(i, j, P, MUT, val=False)))
el.append(g("pop", t_sum, box(0, 6, CORAL, INK)))
el.append(g("fade", t_minus, f'<rect x="{TX - 40}" y="{TY - 1}" width="36" height="27" rx="6" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
for n, i in enumerate(range(1, 6)):
    el.append(g("pop", t_other + 0.4 * n, box(i, 6, CORAL, INK)))
el.append(g("fade", t_every + 0.3, f'<rect x="{x6 - 2}" y="28" width="{TW}" height="20" rx="6" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
el.append(g("fade", t_one13 + 0.4, "".join(box(i, 6, MID, MUT) for i in range(6))))
el.append(cross_column(6, range(6), t_one13 + 0.5))
el.append(swap(180, 252, [("\u22123 + 19 = 16, above 14", t_sum + 0.3, CORAL), ("\u22123 is 19's smallest partner", t_minus, LW),
                          ("all other partners: even bigger", t_other, LW), ("19 can never make 14", t_one13, LIME)], fs=15, code=False))
el.append(caption("One sum, one whole column gone.", t_one13 + 0.9, y=282, color=LW, fs=14))
figs["BigColumn"] = "\n".join(el)

# ---------- 14. Why it works: too small ----------
c = 14
t_sum, t_big15, t_cannot, t_row = T(c, "minus three plus fifteen"), T(c, "Fifteen is the largest"), T(c, "So minus three cannot"), T(c, "Its whole row")
x5, _ = cell_xy(0, 5)
el = [table_heads()]
for i, j in PAIRS:
    el.append(g("fade", 0.2, box(i, j, P, MUT, val=False) if j < 6 else box(i, j, MID, MUT)))
el.append(g("fade", 0.3, f'<path d="M{x6 + (TW - 4) / 2:g} {TY + 2} V{TY + 6 * TH - 6}" stroke="{CORAL}" stroke-width="3.5" stroke-linecap="round"/>'))
el.append(g("pop", t_sum, box(0, 5, LW, G, stroke=CORAL)))
el.append(g("fade", t_big15, f'<rect x="{x5 - 2}" y="28" width="{TW}" height="20" rx="6" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
for n, j in enumerate(range(4, 0, -1)):
    el.append(g("pop", t_cannot + 0.35 * n, box(0, j, LW, G)))
el.append(g("fade", t_row + 0.2, "".join(box(0, j, MID, MUT) for j in range(1, 6))))
el.append(cross_row(0, range(1, 6), t_row + 0.3))
el.append(swap(180, 252, [("\u22123 + 15 = 12, below 14", t_sum + 0.4, CORAL), ("15 is the largest number left", t_big15, LW),
                          ("smaller partners: smaller sums", t_cannot, LW), ("\u22123 can never make 14", t_row, LIME)], fs=15, code=False))
el.append(caption("One sum, one whole row gone.", t_row + 0.7, y=282, color=LW, fs=14))
figs["SmallRow"] = "\n".join(el)

# ---------- 15. The walk ----------
c = 15
st = [T(c, "Minus three plus nineteen"), T(c, "Minus three plus fifteen"), T(c, "Zero plus fifteen"), T(c, "Zero plus eleven"), T(c, "Three plus eleven")]
big = [T(c, "too big", 0), T(c, "too small", 0), T(c, "too big", 1), T(c, "too small", 1)]
goes = [T(c, "so nineteen goes"), T(c, "so minus three goes"), T(c, "so fifteen goes"), T(c, "so zero goes")]
t_found, t_pos = T(c, "Found"), T(c, "at positions")
mv_t = [x + 0.35 for x in goes]
assert all(mv_t[k] + 0.3 < st[k + 1] + 0.35 for k in range(4)), (mv_t, st)
gone_i = [r if m == "right" else l for l, r, _, m in WALK[:4]]
assert gone_i == [6, 0, 5, 1]
el = [bold(180, 15, f"target {TARGET}", 14, MUT, cls="fade", d=0.2), row(YW)]
for k, i in enumerate(gone_i):
    el.append(dim(i, YW, mv_t[k]))
el.append(pointer("left", 0, [(mv_t[1], 1), (mv_t[3], 1)], 0.6))
el.append(pointer("right", 6, [(mv_t[0], -1), (mv_t[2], -1)], 0.6))
el.append(g("pop", t_found, paint(2, YW) + paint(4, YW)))
el.append(panel(30, 126, 300, 76))
el.append(swap(180, 158, [(f"{plus(A[l], A[r])} = {s}", st[k], LIME if m == "found" else LW) for k, (l, r, s, m) in enumerate(WALK)], fs=24))
verd = []
for k in range(4):
    verd.append((("too big: drop " if WALK[k][3] == "right" else "too small: drop ") + fmt(A[gone_i[k]]), big[k], CORAL))
verd.append(("that is the target", t_found, LIME))
# each verdict leaves with its own sum, so it never sits under the next one
for k, (v, t, col) in enumerate(verd):
    line = bold(180, 188, v, 14, col, cls="fade", d=t)
    el.append(g("out", st[k + 1] - 0.05, line) if k < 4 else line)
# the sums so far, one chip each
for k, (l, r, s, m) in enumerate(WALK):
    x = 16 + k * 66
    fill, ink = (LIME, G) if m == "found" else (P, LW)
    when_k = t_found if m == "found" else goes[k]
    el.append(g("pop", when_k, f'<rect x="{x}" y="214" width="62" height="28" rx="6" fill="{fill}"/>' + code_txt(x + 31, 233, str(s), 15, ink)))
el.append(g("fade", t_pos, positions(YW - 6, color=MUT)))
el.append(g("pop", t_pos + 0.3, code_txt(180, 276, "answer [3, 5]", 22, LIME)))
figs["Walk"] = "\n".join(el)

# ---------- 16. The walk on the table ----------
c = 16
ts = [T(c, "Sixteen crosses"), T(c, "Twelve crosses"), T(c, "Then fifteen takes"), T(c, "and eleven takes")]
t_14, t_fifth, t_two = T(c, "Fourteen pairs"), T(c, "The fifth sum"), T(c, "Two pairs were")
ts.append(t_fifth)
el = [table_heads()]
for i, j in PAIRS:
    el.append(g("fade", 0.2, box(i, j, P, MUT, val=False)))
for k, (l, r, s, m) in enumerate(WALK):
    el.append(g("pop", ts[k], box(l, r, LIME if m == "found" else LW, G)))
    if LOST[k]:
        cells = "".join(box(i, j, MID, MUT) for i, j in LOST[k])
        el.append(g("fade", ts[k] + 0.35, cells))
        if m == "right":
            el.append(cross_column(r, [i for i, _ in LOST[k]], ts[k] + 0.45))
        else:
            el.append(cross_row(l, [j for _, j in LOST[k]], ts[k] + 0.45))
el.append(g("pop", t_two, "".join(box(i, j, G, MUT, stroke=MUT) for i, j in NEVER)))
el.append(swap(180, 252, [("16: column 19 is out", ts[0] + 0.3, LW), ("12: row \u22123 is out", ts[1] + 0.3, LW), ("15: column 15 is out", ts[2] + 0.3, LW),
                          ("11: row 0 is out", ts[3] + 0.3, LW), ("14 pairs ruled out", t_14, LIME), ("3 + 11 = 14: the answer", t_fifth, LIME),
                          ("2 pairs never needed", t_two, LW)], fs=15, code=False))
el.append(caption("5 sums + 14 ruled out + 2 unused = 21", t_two + 0.6, y=282, color=LW, fs=14))
figs["TableWalk"] = "\n".join(el)

# ---------- 17. The code ----------
c = 17
code = source_lines("two_sum")
assert len(code) == 11
figs["Code"] = code_window(code, y0=10, lh=21, hls=chain([((1,), T(c, "Start left")), ((2,), T(c, "While they have")), ((3,), T(c, "add the two")),
                                                             ((4, 5), T(c, "On a match")), ((6, 7), T(c, "Too small moves")), ((8, 9), T(c, "Otherwise right"))]))

# ---------- 18. The cost ----------
c = 18
t_each, t_at, t_halv, t_pairs, t_mem = T(c, "Each sum drops"), T(c, "there are at most"), T(c, "Halving took"), T(c, "Every pair took"), T(c, "And the extra")
assert t_each < t_at < t_halv < t_pairs < t_mem
zoom_w = 328 * WALK_BIG / BIN_BIG
figs["Cost"] = "\n".join([
    bold(180, 20, "30,000 numbers, answer at the end", 14, LW, cls="fade", d=0.2),
    g("fade", t_pairs, txt(16, 46, "every pair", 13, MUT, anchor="start") + bold(344, 46, f"{BRUTE_BIG:,} sums", 13, CORAL, anchor="end")),
    f'<rect class="grow" style="--d:{t_pairs + 0.1:.2f}s" x="16" y="52" width="328" height="20" rx="4" fill="{CORAL}"/>',
    g("fade", t_halv, txt(16, 96, "halving", 13, MUT, anchor="start") + bold(344, 96, f"{BIN_BIG:,} looks", 13, MUT, anchor="end")),
    f'<rect class="grow" style="--d:{t_halv + 0.1:.2f}s" x="16" y="102" width="{328 * BIN_BIG / BRUTE_BIG:.2f}" height="20" fill="{MUT}"/>',
    g("fade", t_pairs + 1.0, f'<path d="M16 126 L16 152 M17 126 L344 152" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>'
      + bold(180, 148, "zoom in", 13, MUT)),
    # the small panel follows the narration: our bound first, then halving beside it
    g("fade", t_each, panel(8, 156, 344, 94)),
    g("fade", t_at, txt(16, 222, "two pointers", 13, LW, anchor="start") + bold(344, 222, f"at most {WALK_BIG:,} sums", 13, LIME, anchor="end")),
    f'<rect class="grow" style="--d:{t_at + 0.3:.2f}s" x="16" y="228" width="{zoom_w:.1f}" height="16" rx="3" fill="{LIME}"/>',
    g("fade", t_halv, txt(16, 176, "halving", 13, MUT, anchor="start") + bold(344, 176, f"{BIN_BIG:,}", 13, MUT, anchor="end")),
    f'<rect class="grow" style="--d:{t_halv + 0.2:.2f}s" x="16" y="182" width="328" height="20" rx="4" fill="{MUT}"/>',
    g("up", t_mem, bold(180, 270, "extra memory: two places and a sum", 14, LW)),
    caption("Bars drawn to scale.", t_mem + 1.0, y=292, color=MUT, fs=13),
])

# ---------- 19. Watch out: positions from zero ----------
c = 19
t_walk, t_py, t_finds, t_one, t_add, t_ans = (T(c, "The walk can"), T(c, "Python counts"), T(c, "so it finds"), T(c, "The problem counts"),
                                             T(c, "so add one"), T(c, "The answer is"))
YB = 56
figs["WatchOut"] = "\n".join([
    row(YB, cls="up"),
    g("fade", t_walk, ring(2, YB) + ring(4, YB)),
    g("out", t_one, g("fade", t_py, positions(YB - 10, base=0, color=CORAL) + bold(180, 22, "Python counts from 0", 14, CORAL))),
    g("fade", t_one + 0.1, positions(YB - 10, base=1, color=LIME) + bold(180, 22, "the problem counts from 1", 14, LIME)),
    g("pop", t_finds, panel(20, 116, 320, 48) + code_txt(168, 147, "[left, right] = [2, 4]", 17, CORAL)),
    g("fade", t_finds + 1.2, f'<path d="M308 131 l18 18 m0 -18 l-18 18" fill="none" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>'),
    g("up", t_add, panel(8, 178, 344, 44) + code_txt(180, 206, "return [left + 1, right + 1]", 15, LW)),
    g("pop", t_ans, panel(40, 232, 280, 48, P, LIME) + code_txt(172, 263, "answer [3, 5]", 19, LIME)
      + f'<path d="M286 255 l7 8 l14 -17" fill="none" stroke="{LIME}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    body = "\n".join(l for l in body.split("\n") if l.strip())
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
