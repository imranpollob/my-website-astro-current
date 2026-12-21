"""Generate the lc-maximum-subarray short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-maximum-subarray/figures.py src/components/shorts/figures/lc-maximum-subarray
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
Card numbers in T() count the cover as 1 and the mid-deck quiz as a card.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace_greedy, trace_stretches  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-maximum-subarray"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NUMS = [-3, 2, -5, 3, 4, -2, 6, -8]
N = len(NUMS)
MINUS = "\u2212"
EV = trace_greedy(NUMS)
STR = trace_stretches(NUMS)
assert len(STR) == 36 and max(t for _, _, t in STR) == 11
assert [e[3] for e in EV] == [-3, 2, -3, 3, 7, 5, 11, 3]
assert [e[4] for e in EV] == [-3, 2, 2, 3, 7, 7, 11, 11]
assert [e[2] for e in EV] == [False, True, False, True, False, False, False, False]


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
        return default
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
X0, CW, PITCH = 14, 38, 42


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


def total_tag(a, b, y, label, color=LIME, fs=18):
    return code_txt((cx(a) + cx(b)) / 2, y, label, fs, color)


figs = {}

# ---------- Cover: the example and its answer ----------
Y = 84
figs["Cover"] = "\n".join([
    code_txt(180, 36, "[" + ", ".join(fmt(v) for v in NUMS) + "]", 15, LW),
    row(Y, d=0.2, stagger=0.1),
    g("fade", 1.4, bracket(3, 6, Y - 8, 50, LIME, 0.22)),
    g("fade", 1.6, "".join(cell(i, Y, LIME) for i in range(3, 7))),
    g("pop", 1.9, code_txt(180, 170, "3 + 4 " + MINUS + " 2 + 6", 20, LW)),
    g("pop", 2.3, code_txt(180, 214, "= 11", 30, LIME)),
    caption("The best run of neighbours totals 11.", 2.6, y=268),
])

# ---------- The problem ----------
c = 2
t_row, t_run, t_up = T(c, "Here are eight"), T(c, "Three four minus two"), T(c, "add up to eleven")
t_no = T(c, "No other run")
Y = 70
sums = [3, 7, 5, 11]
figs["TheRun"] = "\n".join([
    row(Y, d=t_row, stagger=0.12),
    g("fade", t_run, bracket(3, 6, Y - 8, 50, LIME, 0.2)),
    *[g("pop", t_run + 0.5 + 0.45 * k, code_txt(cx(3 + k), Y + 74, fmt(s), 18, LIME if k == 3 else LW)) for k, s in enumerate(sums)],
    g("fade", t_run + 0.3, txt(cx(3) - 36, Y + 74, "total", 13, MUT, anchor="end")),
    g("fade", t_up, "".join(cell(i, Y, LIME) for i in range(3, 7))),
    g("pop", t_up + 0.1, code_txt(180, 214, "best total: 11", 24, LIME)),
    caption("A run is a stretch of neighbours.", t_no, y=262, color=LW, fs=14),
])

# ---------- The problem: no gaps ----------
c = 3
t_skip, t_thirteen, t_but, t_notrun, t_one = T(c, "You cannot skip"), T(c, "Three four and six"), T(c, "But the minus two"), T(c, "That is not"), T(c, "And a run")
Y = 90
arc = f"M{cx(4)} {Y - 6} V{Y - 34} H{cx(6)} V{Y - 10} m-6 -8 l6 8 l6 -8"
figs["NoGaps"] = "\n".join([
    row(Y, d=0.2, stagger=0.1),
    g("fade", t_thirteen, "".join(cell(i, Y, LW, G, stroke=CORAL, dash=True) for i in (3, 4, 6))),
    g("draw", t_thirteen + 0.3, arrow(arc, CORAL, 2.5)),
    g("pop", t_thirteen + 0.9, code_txt((cx(4) + cx(6)) / 2, Y - 44, "13?", 18, CORAL)),
    g("fade", t_but, cell(5, Y, MID, MUT, stroke=CORAL)),
    g("pop", t_notrun, txt(cx(5), Y + 74, "\u2717", 30, CORAL, extra=' font-weight="600"')),
    g("fade", t_notrun, txt(cx(5), Y + 100, "skipped", 14, CORAL, extra=' font-weight="600"')),
    g("up", t_one, f'<rect x="8" y="214" width="344" height="40" rx="10" fill="{P}"/>' + txt(22, 240, "a run has at least one number", 15, LW, anchor="start", extra=' font-weight="600"')),
    g("fade", t_one + 0.6, "".join(cell(i, 222, LIME, G, h=24, fs=14) for i in (6,))),
])

# ---------- The rules ----------
c = 4
rt = [T(c, "There is at least"), T(c, "Counting every run"), T(c, "And every number"), T(c, "so the answer can"), T(c, "If every number"), T(c, "closest to zero")]
rows = [
    ("1 \u2264 numbers \u2264 100,000", "every run: about 5 billion", CORAL, rt[0], rt[1]),
    ("numbers can be negative", "the answer can be negative", LW, rt[2], rt[3]),
    ("all numbers negative", "best run: the one closest to 0", LIME, rt[4], rt[5]),
]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rows):
    y = 14 + k * 84
    rp.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>' + code_txt(24, y + 30, rule, 15, LW, anchor="start")))
    rp.append(g("fade", d2, txt(24, y + 56, "\u2192 " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
figs["Rules"] = "\n".join(rp + [caption("We need far fewer steps than every run.", rt[5] + 1.2, y=282, color=LW, fs=14)])

# ---------- Think first: a front part and the rest ----------
c = 5
t_take, t_front, t_minus4, t_rest, t_whole, t_help = T(c, "Take a run"), T(c, "That front part"), T(c, "Say the front"), T(c, "the rest adds up"), T(c, "What does the whole"), T(c, "Is the front")
XA, XB, XC = 20, 140, 340
figs["FrontAndRest"] = "\n".join([
    g("up", t_take, f'<rect x="{XA}" y="96" width="{XC - XA}" height="56" rx="12" fill="{LW}"/>' + txt(180, 130, "one run", 16, G, extra=' font-weight="600"')),
    g("fade", t_front, f'<line x1="{XB}" y1="90" x2="{XB}" y2="158" stroke="{G}" stroke-width="3" stroke-dasharray="5 4"/>'
      + txt((XA + XB) / 2, 78, "front", 15, MUT, extra=' font-weight="600"') + txt((XB + XC) / 2, 78, "rest", 15, MUT, extra=' font-weight="600"')),
    g("pop", t_minus4, f'<rect x="{XA}" y="96" width="{XB - XA}" height="56" rx="12" fill="{CORAL}"/>' + code_txt((XA + XB) / 2, 132, MINUS + "4", 24, INK)),
    g("pop", t_rest, f'<rect x="{XB}" y="96" width="{XC - XB}" height="56" rx="12" fill="{LIME}"/>' + code_txt((XB + XC) / 2, 132, "9", 24, G)),
    g("fade", t_whole, f'<path d="M{XA} 172 v10 H{XC} v-10" fill="none" stroke="{LW}" stroke-width="2.5"/>' + code_txt(180, 214, "whole run = ?", 24, LW)),
    g("pop", t_help, txt(180, 262, "Is the front helping?", 17, LIME, extra=' font-weight="600"')),
])

# ---------- The obvious way: every run, as a table ----------
c = 7
TX, TY, TW, TH, TPX, TPY = 44, 50, 34, 21, 36, 24
t_pick, t_eight, t_each, t_best = T(c, "Pick a start"), T(c, "Eight numbers make"), T(c, "Each one is"), T(c, "The best is eleven")
tbl = [txt(10, 18, "start", 13, MUT, anchor="start", cls="fade", d=0.2), txt(TX + 4 * TPX - 2, 18, "end", 13, MUT, cls="fade", d=0.2)]
for j in range(N):
    tbl.append(txt(TX + j * TPX + TW / 2, 42, str(j + 1), 14, LW, extra=' font-weight="600"', cls="fade", d=0.3))
    tbl.append(txt(TX - 14, TY + j * TPY + 16, str(j + 1), 14, LW, extra=' font-weight="600"', cls="fade", d=0.3))
span = max(3.0, t_best - t_pick - 1.0)
cells_el = []
for n, (s, e, tot) in enumerate(STR):
    x, y = TX + e * TPX, TY + s * TPY
    d = t_pick + 0.4 + n * span / len(STR)
    fill, ink = (MID, MUT) if tot < 0 else (P, LW)
    cells_el.append(g("fade", d, f'<rect x="{x}" y="{y}" width="{TW}" height="{TH}" rx="5" fill="{fill}"/>' + code_txt(x + TW / 2, y + 16, fmt(tot), 13, ink)))
bs, be, _ = next(r for r in STR if r[2] == 11)
bx, by = TX + be * TPX, TY + bs * TPY
cells_el.append(g("pop", t_best, f'<rect x="{bx - 2}" y="{by - 2}" width="{TW + 4}" height="{TH + 4}" rx="7" fill="{LIME}"/>' + code_txt(bx + TW / 2, by + 16, "11", 14, G)))
figs["EveryRun"] = "\n".join(tbl + cells_el + [
    g("fade", t_eight, txt(180, 266, "8 numbers \u2192 36 runs", 15, LW, extra=' font-weight="600"')),
    g("fade", t_best, txt(180, 288, "best total: 11", 15, LIME, extra=' font-weight="600"')),
])

# ---------- The obvious way: keep a running total ----------
c = 8
t_scr, t_same, t_keep, t_move, t_thirty = T(c, "Adding from scratch"), T(c, "A run that ends"), T(c, "keep a running total", 1), T(c, "as the end moves"), T(c, "Thirty six runs")
Y = 74
run = [3, 7, 5, 11, 3]
figs["RunningTotal"] = "\n".join([
    row(Y, d=0.2, stagger=0.06),
    g("fade", t_same, txt(cx(3), Y - 18, "start", 13, LIME, anchor="middle", extra=' font-weight="600"')),
    g("out", t_move - 0.05, g("fade", t_same, bracket(3, 4, Y - 8, 50, LIME, 0.2, dash=True))),
    g("fade", t_keep, cell(3, Y, LIME)),
    txt(cx(2) - 4, Y + 74, "total", 13, MUT, anchor="end", cls="fade", d=t_keep),
    *[g("out", t_move + 0.35 * (k + 1) - 0.05, g("fade", t_move + 0.35 * k, bracket(3, 3 + k, Y - 8, 50, LIME, 0.2))) if k < 4 else g("fade", t_move + 0.35 * k, bracket(3, 3 + k, Y - 8, 50, LIME, 0.2)) for k in range(5)],
    *[g("pop", t_move + 0.35 * k, code_txt(cx(3 + k), Y + 74, fmt(s), 18, LIME if k == 3 else LW)) for k, s in enumerate(run)],
    g("fade", t_scr, f'<rect x="8" y="190" width="344" height="36" rx="10" fill="{P}"/>' + txt(22, 214, "from scratch: 120 additions", 15, CORAL, anchor="start", extra=' font-weight="600"')),
    g("fade", t_thirty, f'<rect x="8" y="232" width="344" height="36" rx="10" fill="{P}"/>' + txt(22, 256, "running total: 36 additions", 15, LIME, anchor="start", extra=' font-weight="600"') + code_txt(338, 256, "\u2713", 16, LIME, anchor="end")),
])

# ---------- The obvious way: every start walks the same road ----------
c = 9
t_look, t_both, t_every, t_hund = T(c, "Look at what repeats"), T(c, "both walk over"), T(c, "Every start walks", 1), T(c, "For a hundred thousand")
BW, BH, BX0 = 30, 34, 76
rc = []
for k in range(4):
    y = 24 + k * 50
    first = k == 0
    d_row = t_look if first else (t_both if k == 1 else t_every + 0.5 * (k - 2))
    rc.append(g("fade", d_row, txt(10, y + 22, f"start {k + 1}", 14, LW, anchor="start", extra=' font-weight="600"')))
    for i in range(k, N):
        x = BX0 + i * (BW + 4)
        v = NUMS[i]
        if first:
            rc.append(g("fade", d_row, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{LIME}"/>' + code_txt(x + BW / 2, y + 22, fmt(v), 14, G)))
        else:
            rc.append(g("fade", d_row, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{LW}"/>' + code_txt(x + BW / 2, y + 22, fmt(v), 14, G)))
            when = t_both + 0.2 + 0.2 * (i - 1) if k == 1 and i <= 6 else d_row + 0.6
            rc.append(g("fade", when, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{CORAL}"/>' + code_txt(x + BW / 2, y + 22, fmt(v), 14, INK)))
figs["SameRoad"] = "\n".join(rc + [
    caption("Same numbers, walked again.", t_every + 1.4, y=252, color=CORAL),
    g("pop", t_hund, code_txt(180, 282, "100,000 numbers \u2248 5,000,000,000 runs", 13, LW)),
])

# ---------- The key idea ----------
c = 10
t_greedy, t_walk, t_one, t_below, t_throw, t_fresh = T(c, "This is the greedy"), T(c, "Walk the row once"), T(c, "keep one running total"), T(c, "below zero", 1), T(c, "throw it away"), T(c, "Start fresh")
Y = 70
figs["KeyIdea"] = "\n".join([
    g("fade", t_greedy, txt(180, 24, "greedy pattern \u00b7 part 22", 14, MUT, extra=' font-weight="600"')),
    row(Y, d=0.2, stagger=0.06),
    g("out", t_throw, g("fade", t_one, bracket(1, 2, Y - 8, 50, MUT, 0.18))),
    g("out", t_below, g("fade", t_one, code_txt((cx(1) + cx(2)) / 2, Y + 74, "total " + MINUS + "3", 17, LW))),
    g("out", t_throw, g("fade", t_below, bracket(1, 2, Y - 8, 50, CORAL, 0.2) + code_txt((cx(1) + cx(2)) / 2, Y + 74, "total " + MINUS + "3", 17, CORAL))),
    g("fade", t_walk, f'<g class="move" style="--d:{t_walk + 0.01:.2f}s;--dx:{-PITCH * 3}px">' + ptr_down(cx(3), Y - 10, "here", LW) + "</g>"),
    g("fade", t_throw, cell(1, Y, MID, MUT) + cell(2, Y, MID, MUT)),
    g("fade", t_fresh, cell(3, Y, LIME) + bracket(3, 3, Y - 8, 50, LIME, 0.22)),
    g("fade", t_below, f'<rect x="8" y="176" width="344" height="36" rx="10" fill="{P}"/>' + txt(22, 200, "total below zero?", 15, LW, anchor="start") + txt(338, 200, "throw it away", 15, LIME, anchor="end", extra=' font-weight="600"')),
    g("fade", t_fresh, f'<rect x="8" y="220" width="344" height="36" rx="10" fill="{P}"/>' + txt(22, 244, "otherwise", 15, LW, anchor="start") + txt(338, 244, "keep adding", 15, LIME, anchor="end", extra=' font-weight="600"')),
    caption("One total, one pass.", t_fresh + 1.2, y=284, color=LW, fs=14),
])

# ---------- Why it works: cut the negative front ----------
c = 11
t_take, t_total5, t_front, t_cut, t_left, t_six, t_never = T(c, "Take the run"), T(c, "It totals five"), T(c, "Its front"), T(c, "Cut that front"), T(c, "What is left"), T(c, "six more"), T(c, "Cutting never hurts")
Y = 66
figs["CutTheFront"] = "\n".join([
    row(Y, d=0.2, stagger=0.06, upto=7),
    g("fade", t_take, bracket(0, 6, Y - 8, 50, LW, 0.15)),
    g("fade", t_total5, code_txt(cx(3), Y + 78, "total 5", 20, LW)),
    g("fade", t_front, bracket(0, 2, Y - 8, 50, CORAL, 0.22) + code_txt(cx(1), Y + 112, "front " + MINUS + "6", 17, CORAL)),
    g("gone", t_cut, "".join(cell(i, Y, MID, MUT) for i in range(3))),
    g("fade", t_cut + 0.2, txt(cx(1), Y - 18, "cut", 14, CORAL, extra=' font-weight="600"')),
    g("fade", t_left, bracket(3, 6, Y - 8, 50, LIME, 0.22) + "".join(cell(i, Y, LIME) for i in range(3, 7))),
    g("fade", t_left, code_txt(cx(4.5), Y + 112, "left 11", 20, LIME)),
    g("pop", t_six, code_txt(180, 214, "5 + 6 = 11", 22, LIME)),
    caption("A front below zero never belongs.", t_never, y=262, color=LW, fs=14),
])

# ---------- The walk ----------
SY = 72   # cell row y
PY = 130  # readout panels


def walk_figure(steps, anchors, intro_total, intro_best, intro_status, start0=0, final_out=None):
    """steps: indexes into EV to animate, in order. anchors[k] = dict(arr, below, drop, val, status)."""
    first = steps[0]
    base = []
    for i in range(N):
        dim = i < start0
        base.append(g("up", 0.2 + 0.06 * i, cell(i, SY, MID if dim else LW, MUT if dim else G)))
    # cells that fall out of the run dim at the drop
    dims = []
    for k, s in enumerate(steps):
        i, before, dropped, total, best, start = EV[s]
        if dropped:
            for j in range(EV[s - 1][5], start):
                dims.append(g("fade", anchors[k]["drop"], cell(j, SY, MID, MUT)))
    # brackets: the run start..i, from its value time until the next change
    brs = []
    if first > 0:
        i0, _, _, _, _, st0 = EV[first - 1]
        t_out = anchors[0]["drop"] if EV[first][2] else anchors[0]["val"]
        brs.append(g("out", t_out - 0.05, g("fade", 0.3, bracket(st0, i0, SY - 8, 50, LIME, 0.2))))
    for k, s in enumerate(steps):
        i, before, dropped, total, best, start = EV[s]
        el = g("fade", anchors[k]["val"], bracket(start, i, SY - 8, 50, LIME, 0.2))
        if k + 1 < len(steps):
            nxt = anchors[k + 1]
            el = g("out", (nxt["drop"] if EV[steps[k + 1]][2] else nxt["val"]) - 0.05, el)
        elif final_out:
            el = g("out", final_out - 0.05, el)
        brs.append(el)
    # readouts
    tv, tt_, tf = [intro_total[0]], [0.3], [intro_total[1]]
    bv, bt, bf = [intro_best[0]], [0.3], [intro_best[1]]
    stv, stt, stf = [intro_status], [0.3], [MUT]
    for k, s in enumerate(steps):
        i, before, dropped, total, best, start = EV[s]
        a = anchors[k]
        new_best = s == 0 or best != EV[s - 1][4]
        if dropped:
            tv += [fmt(before), "0"]; tt_ += [a["below"], a["drop"]]; tf += [CORAL, MUT]
        tv.append(fmt(total)); tt_.append(a["val"]); tf.append(LIME if new_best else LW)
        if new_best:
            bv.append(fmt(best)); bt.append(a["val"]); bf.append(LIME)
        stv.append(a["status"]); stt.append(a["val"]); stf.append(CORAL if dropped else LIME if new_best else LW)
    # the pointer: sits on the cell before the first step (or on the first cell), then hops once per step
    start_cell = EV[first - 1][0] if first > 0 else EV[0][0]
    hops = [(anchors[k]["arr"], -PITCH) for k, s in enumerate(steps) if EV[s][0] != start_cell]
    ptr = g("fade", 0.3, walk(ptr_down(cx(EV[steps[-1]][0]), SY - 14, "now", LW), hops))
    panels = (f'<rect x="12" y="{PY}" width="160" height="78" rx="12" fill="{P}"/><rect x="188" y="{PY}" width="160" height="78" rx="12" fill="{P}"/>'
              + txt(92, PY + 24, "total ending here", 13, MUT) + txt(268, PY + 24, "best so far", 13, MUT))
    return "\n".join([
        *base, *dims, *brs, ptr, panels,
        swap_text(92, PY + 62, tv, tt_, fs=30, fills=tf),
        swap_text(268, PY + 62, bv, bt, fs=30, fills=bf),
        f'<rect x="12" y="228" width="336" height="38" rx="10" fill="{P}"/>',
        swap_text(180, 253, stv, stt, fs=15, fills=stf, code=False),
    ])


# first half
c = 12
A = lambda ph, nth=0: T(c, ph, nth)
anch = [
    dict(arr=A("First is minus three"), val=A("The total is minus three"), status=f"start: total {MINUS}3"),
    dict(arr=A("Next is two"), below=A("Below zero"), drop=A("drop it"), val=A("The total is two"), status=f"{MINUS}3 < 0: drop it, start at 2"),
    dict(arr=A("Next is minus five"), val=A("Two minus five"), status=f"2 {MINUS} 5 = {MINUS}3: keep going"),
    dict(arr=A("Next is three"), below=A("Below zero again"), drop=A("drop it again"), val=A("The total is three"), status=f"{MINUS}3 < 0: drop it, start at 3"),
]
figs["WalkFirst"] = walk_figure([0, 1, 2, 3], anch, ("0", MUT), ("\u2013", MUT), "walk the row once")

# second half: starts where the first stopped (total 3, best 3, the run is just the fourth number)
c = 13
A = lambda ph, nth=0: T(c, ph, nth)
anch2 = [
    dict(arr=A("Next is four"), val=A("Three plus four"), status="3 + 4 = 7: new best"),
    dict(arr=A("Next is minus two"), val=A("Seven minus two"), status=f"7 {MINUS} 2 = 5: best stays 7"),
    dict(arr=A("Next is six"), val=A("Five plus six"), status="5 + 6 = 11: new best"),
    dict(arr=A("Last is minus eight"), val=A("Eleven minus eight"), status=f"11 {MINUS} 8 = 3: best stays 11"),
]
t_ans = A("The answer is eleven")
w2 = walk_figure([4, 5, 6, 7], anch2, ("3", LW), ("3", LIME), "run starts at 3: total 3, best 3", start0=3, final_out=t_ans)
figs["WalkSecond"] = "\n".join([
    w2,
    g("fade", t_ans, "".join(cell(i, SY, LIME) for i in range(3, 7)) + bracket(3, 6, SY - 8, 50, LIME, 0.25)),
    caption("Best run: 3, 4, " + MINUS + "2, 6. Total 11.", t_ans + 0.2, y=290),
])

# ---------- The code ----------
c = 14
SRC = source_lines("max_subarray")
CODE = [colorize(l) for l in SRC]
assert len(CODE) == 9, SRC
cues = [((1, 2), T(c, "Start the best")), ((3, 3), T(c, "For each number")), ((4, 5), T(c, "if the total is below zero")),
        ((6, 6), T(c, "Add the number")), ((7, 7), T(c, "Keep the larger")), ((8, 8), T(c, "Return the best"))]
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
c = 15
t_each, t_plain, t_run, t_mem = T(c, "Each number"), T(c, "The plain way"), T(c, "keeping a running"), T(c, "The extra memory")
figs["Cost"] = "\n".join([
    txt(180, 24, "100,000 numbers", 15, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 52, "add every run from scratch", 13, MUT, anchor="start", cls="fade", d=t_plain),
    f'<rect class="grow" style="--d:{t_plain + 0.1:.2f}s" x="16" y="58" width="328" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 98, "about 167 trillion", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_plain + 0.9),
    txt(16, 124, "running total per start", 13, MUT, anchor="start", cls="fade", d=t_run),
    f'<rect class="grow" style="--d:{t_run + 0.1:.2f}s" x="16" y="130" width="224" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 170, "about 5 billion", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_run + 0.9),
    txt(16, 196, "one pass", 13, MUT, anchor="start", cls="fade", d=t_each),
    f'<rect class="grow" style="--d:{t_each + 0.1:.2f}s" x="16" y="202" width="115" height="22" rx="5" fill="{LIME}"/>',
    txt(344, 242, "about 100,000", 14, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t_each + 0.9),
    g("fade", t_mem, code_txt(180, 268, "memory: best, total", 15, LIME)),
    caption("Bar length = number of digits.", t_mem + 1.4, y=288, color=MUT, fs=13),
])

# ---------- Watch out ----------
c = 16
t_slip, t_row, t_zero, t_but, t_near, t_start = T(c, "A common slip"), T(c, "Then a row"), T(c, "gives zero"), T(c, "But a run needs"), T(c, "the number nearest"), T(c, "Start the best")
Y = 56
neg = [-4, -2, -7]
xs = [cx(2.5) + 0 * k for k in range(3)]
cells_neg = "".join(g("up", t_row + 0.2 * k, f'<rect x="{80 + k * 70}" y="{Y}" width="60" height="40" rx="8" fill="{LW}"/>' + code_txt(110 + k * 70, Y + 28, fmt(v), 20, G)) for k, v in enumerate(neg))
figs["WatchOut"] = "\n".join([
    g("fade", t_slip, f'<rect x="8" y="14" width="344" height="30" rx="8" fill="{P}"/>' + code_txt(20, 34, "best = 0", 15, CORAL, anchor="start") + txt(338, 34, "the slip", 14, CORAL, anchor="end", extra=' font-weight="600"')),
    cells_neg,
    g("fade", t_zero, f'<rect x="8" y="118" width="344" height="40" rx="10" fill="{P}"/>' + txt(22, 144, "answer 0 ?", 16, CORAL, anchor="start", extra=' font-weight="600"') + code_txt(338, 144, "\u2717", 18, CORAL, anchor="end")),
    g("fade", t_but, f'<rect x="{80 + 70 - 4}" y="{Y - 4}" width="68" height="48" rx="10" fill="none" stroke="{LIME}" stroke-width="3"/>'),
    g("fade", t_near, f'<rect x="8" y="166" width="344" height="40" rx="10" fill="{P}"/>' + txt(22, 192, "answer " + MINUS + "2, nearest zero", 16, LIME, anchor="start", extra=' font-weight="600"') + code_txt(338, 192, "\u2713", 18, LIME, anchor="end")),
    g("fade", t_start, f'<rect x="8" y="214" width="344" height="40" rx="10" fill="{P}"/>' + code_txt(20, 240, "best = nums[0]", 15, LW, anchor="start") + txt(338, 240, "first number", 14, LIME, anchor="end", extra=' font-weight="600"')),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if CARDS else "(default timings)")
