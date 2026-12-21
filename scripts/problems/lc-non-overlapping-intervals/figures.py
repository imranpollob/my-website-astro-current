"""Generate the lc-non-overlapping-intervals short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-non-overlapping-intervals/figures.py src/components/shorts/figures/lc-non-overlapping-intervals
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import bug_by_start, dp_trace, erase_overlap_intervals, greedy_trace  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-non-overlapping-intervals"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

EX = [(6, 12), (10, 16), (1, 7), (0, 13), (11, 14), (7, 9)]      # the order they arrive
SRT_S = sorted(EX)                                                # by start
SRT_E = sorted(EX, key=lambda r: r[1])                            # by end
KEPT = {(1, 7), (7, 9), (11, 14)}
assert erase_overlap_intervals(EX) == 3 and bug_by_start(EX) == 5
assert {r for r, a, _, _ in greedy_trace(EX) if a == "keep"} == KEPT
# the example must not reuse LeetCode's examples, the pattern shorts' ranges or the sibling shorts' ranges
OFFICIAL = {(1, 2), (2, 3), (3, 4), (1, 3)}
PATTERNS = {(7, 10), (1, 4), (12, 14), (3, 6), (8, 9), (1, 2), (4, 6), (11, 13), (5, 10),     # merge intervals
            (1, 9), (2, 4), (3, 5), (6, 8), (7, 11), (10, 12)}                              # greedy
SIBLINGS = {(9, 11), (2, 5), (16, 18), (4, 8), (0, 3), (5, 7), (5, 9), (6, 9)}
assert not (set(EX) & (OFFICIAL | PATTERNS | SIBLINGS)), set(EX) & (OFFICIAL | PATTERNS | SIBLINGS)
IVS, BEST, FOLLOWS = dp_trace(EX)
assert IVS == SRT_S and BEST == [1, 1, 1, 2, 3, 3] and FOLLOWS == [[], [], [], [1], [1, 3], [1, 3]]
ROWS = greedy_trace(EX)
assert [r[0] for r in ROWS] == SRT_E

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None
_n = [0]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0, default=None):
    """Start time of the nth occurrence of phrase in a card's narration (cover is card 1)."""
    if not CARDS:
        _n[0] += 1
        return 1.0 + 0.5 * (_n[0] % 12) if default is None else default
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
    """inner sits at its final place; hops: (delay, dx, dy) in time order, each layer removes one offset."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def swap_el(els, times, keep_last=True):
    """Show els[0] from times[0], replaced by els[1] at times[1], and so on (elements are markup)."""
    parts = []
    for k, (el, t) in enumerate(zip(els, times)):
        el = g("fade", t, el)
        if k < len(els) - 1 or not keep_last:
            end = times[k + 1] - 0.05 if k < len(els) - 1 else t + 1.0
            el = g("out", end, el)
        parts.append(el)
    return "\n".join(parts)


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, steps=()):
    """lines: list of (indent_level, [(text, color), ...]); steps: (time, [line indexes]) highlights in time order."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for k, (t, idx) in enumerate(steps):
        end = steps[k + 1][0] - 0.05 if k + 1 < len(steps) else None
        for i in idx:
            y = y0 + 44 + i * lh
            r = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>'
            if end is not None:
                r = g("out", end, r)
            out.append(r)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        width = 22 + 16 * ind + fs * 0.6 * sum(len(t) for t, _ in parts)
        assert width <= 344, (width, parts)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "if", "else", "return", "lambda"}


def colorize(line):
    ind = (len(line) - len(line.lstrip(" "))) // 4
    spans = []
    for tok in re.split(r"(\b(?:def|for|in|if|else|return|lambda)\b)", line.strip()):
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


# ---------- the number line of bookings ----------
def X(t):
    return 20 + 20 * t


STYLE = {"meet": (LW, G), "block": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK), "ghost": (P, LW)}


def bar(s, e, y, h=16, state="meet", label=None, xf=X, cls="", d=0.0, fs=12, stroke=None):
    """A bar from s to e. The label goes inside when it fits, else beside it."""
    fill, ink = STYLE[state]
    x0, x1 = xf(s), xf(e)
    w = x1 - x0
    label = f"{s}–{e}" if label is None else label
    st = f' stroke="{stroke}" stroke-width="2.5"' if stroke else ""
    parts = [f'<rect x="{x0:g}" y="{y}" width="{max(w, 4):g}" height="{h}" rx="5" fill="{fill}"{st}/>']
    if label:
        lw = len(label) * fs * 0.56
        ty = y + h / 2 + fs * 0.36
        if lw + 6 <= w:
            parts.append(txt(x0 + w / 2, ty, label, fs, ink, extra=' font-weight="600"'))
        elif x1 + 5 + lw <= 352:
            parts.append(txt(x1 + 5, ty, label, fs, LW if state != "done" else MUT, anchor="start", extra=' font-weight="600"'))
        else:
            parts.append(txt(x0 - 5, ty, label, fs, LW if state != "done" else MUT, anchor="end", extra=' font-weight="600"'))
    inner = "".join(parts)
    return g(cls, d, inner) if cls else f"<g>{inner}</g>"


def axis(y, lo=0, hi=16, step=2, xf=X, cls="fade", d=0.1):
    out = [f'<line x1="{xf(lo):g}" y1="{y}" x2="{xf(hi):g}" y2="{y}" stroke="{MUT}" stroke-width="1.5"/>']
    for t in range(lo, hi + 1, step):
        out.append(f'<line x1="{xf(t):g}" y1="{y - 3}" x2="{xf(t):g}" y2="{y + 3}" stroke="{MUT}" stroke-width="1.5"/>')
        out.append(txt(xf(t), y - 8, str(t), 12, MUT))
    return g(cls, d, "".join(out))


def vline(t, y0, y1, color=LIME, xf=X, w=2):
    return f'<line x1="{xf(t):g}" y1="{y0}" x2="{xf(t):g}" y2="{y1}" stroke="{color}" stroke-width="{w}" stroke-dasharray="4 4"/>'


def X3(t):
    return 24 + 30 * t


def check_mark(x, y, color=LIME):
    return f'<path d="M{x - 7:g} {y:g} l5 6 l10 -12" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'


def cross_mark(x, y, color=CORAL):
    return f'<path d="M{x - 6:g} {y - 6:g} l12 12 M{x + 6:g} {y - 6:g} l-12 12" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'


def row_ptr(y, color=LIME):
    return f'<path d="M3 {y - 6:g} l11 6 l-11 6 z" fill="{color}"/>'


def ring(y, h=22, color=LIME):
    return f'<rect x="16" y="{y - 3}" width="336" height="{h}" rx="6" fill="none" stroke="{color}" stroke-width="2"/>'


def LY(k, y0=34, pitch=26):
    return y0 + pitch * k


figs = {}

# ---------- 1 Cover: the example and its answer ----------
cov = [axis(24, d=0.1)]
for k, (s, e) in enumerate(EX):
    y = 36 + 24 * k
    cov.append(bar(s, e, y, 16, cls="up", d=0.3 + 0.1 * k))
    cov.append(bar(s, e, y, 16, "block" if (s, e) in KEPT else "bad", cls="fade", d=1.7 + 0.1 * k))
cov.append(txt(180, 196, "↓ remove the fewest", 13, MUT, cls="fade", d=1.6))
cov.append(g("pop", 2.4, txt(100, 230, "3 removed", 20, CORAL, extra=' font-weight="700"') + txt(256, 230, "3 stay", 20, LIME, extra=' font-weight="700"')))
cov.append(caption("None of the rest overlap.", 3.0, y=272))
figs["Cover"] = "\n".join(cov)

# ---------- 2 The problem ----------
c = 2
t_here = T(c, "Here are six bookings")
t_ovl = T(c, "Two bookings overlap")
t_rm = T(c, "Remove as few as you can")
t_go = T(c, "three must go")
t_stay = T(c, "three can stay")
tq = [axis(24, d=0.1)]
for k, (s, e) in enumerate(EX):
    tq.append(bar(s, e, 36 + 24 * k, 16, cls="up", d=t_here + 0.12 * k))
band = f'<rect x="{X(1):g}" y="{36 + 24 * 2 - 3}" width="{X(7) - X(1):g}" height="{24 + 22}" rx="6" fill="{CORAL}" fill-opacity="0.45"/>'
tq.append(g("out", t_rm - 0.1, g("fade", t_ovl + 0.3, band + txt(X(7) + 10, 36 + 24 * 2 + 12, "overlap", 13, CORAL, anchor="start", extra=' font-weight="600"'))))
rm_i = [k for k, r in enumerate(EX) if r not in KEPT]
for n, k in enumerate(rm_i):
    tq.append(bar(*EX[k], 36 + 24 * k, 16, "bad", cls="fade", d=t_go + 0.25 * n))
for n, k in enumerate([k for k, r in enumerate(EX) if r in KEPT]):
    tq.append(bar(*EX[k], 36 + 24 * k, 16, "block", cls="fade", d=t_stay + 0.25 * n))
tq.append(g("fade", t_go, txt(100, 214, "3 removed", 18, CORAL, extra=' font-weight="700"')))
tq.append(g("fade", t_stay, txt(256, 214, "3 stay", 18, LIME, extra=' font-weight="700"')))
tq.append(caption("The fewest removals, so nothing overlaps.", t_stay + 1.2, y=262, fs=14))
figs["TheQuestion"] = "\n".join(tq)

# ---------- 3 The rules ----------
c = 3
rt = [T(c, "Checking every pair"), T(c, "The list comes in any order"), T(c, "Bookings that only touch")]
rules = [("1 ≤ n ≤ 100,000", "every pair: about 5 billion", CORAL, rt[0], rt[0] + 1.8),
         ("any order", "the list is not sorted for us", MUT, rt[1], rt[1] + 1.2),
         ("touching is fine", "[1,7] and [7,9] can both stay", LIME, rt[2], rt[2] + 1.2)]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rules):
    y = 14 + k * 80
    rp.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="70" rx="10" fill="{P}"/>' + code_txt(24, y + 28, rule, 16, LW, anchor="start")))
    rp.append(g("fade", d2, txt(24, y + 54, "→ " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
figs["Rules"] = "\n".join(rp + [caption("Pairs are out. Touching is not overlap.", rt[2] + 2.4, y=284, color=LW, fs=14)])

# ---------- 4 The obvious way: keep the earliest start (the trap) ----------
c = 4
t_try = T(c, "Try a shortcut")
t_first = T(c, "Zero to thirteen starts first")
t_all = T(c, "it overlaps all five others")
t_one = T(c, "Only one booking stays")
t_yet = T(c, "Yet three can stay")
tr = [axis(24, d=0.1)]
for k, (s, e) in enumerate(SRT_S):
    tr.append(bar(s, e, LY(k), 16, cls="up", d=t_try + 0.1 * k))
tr.append(bar(0, 13, LY(0), 16, "block", cls="fade", d=t_first + 0.2))
tr.append(g("fade", t_first + 0.3, vline(13, 28, 188, LIME)))
for n in range(1, 6):
    tr.append(bar(*SRT_S[n], LY(n), 16, "bad", cls="fade", d=t_all + 0.2 * (n - 1)))
tr.append(g("pop", t_one, code_txt(180, 214, "shortcut: 1 kept, 5 removed", 15, CORAL)))
for r in sorted(KEPT):
    k = SRT_S.index(r)
    tr.append(g("fade", t_yet + 0.3, f'<rect x="{X(r[0]) - 3:g}" y="{LY(k) - 3}" width="{X(r[1]) - X(r[0]) + 6:g}" height="22" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 3"/>'))
tr.append(g("pop", t_yet + 0.5, code_txt(180, 244, "best: 3 kept, 3 removed", 15, LIME)))
tr.append(caption("The first start can block the rest.", t_yet + 1.8, y=280, color=LW, fs=14))
figs["Trap"] = "\n".join(tr)

# ---------- 5 Think first: count what stays ----------
c = 5
t_ev = T(c, "Every booking is either")
t_same = T(c, "the same as the most kept")
t_four = T(c, "Keep four of six")
t_two = T(c, "Keep only two")
t_look = T(c, "So look for")
fl = []
for k in range(6):
    fl.append(f'<rect class="pop" style="--d:{t_ev + 0.1 * k:.2f}s" x="{42 + 48 * k}" y="48" width="36" height="36" rx="8" fill="{LW}"/>')
fl.append(g("fade", t_ev + 0.2, txt(180, 38, "6 bookings: each one is kept or removed", 13, MUT)))
for row, (keep, t0, y) in enumerate([(4, t_four, 124), (2, t_two, 200)]):
    fl.append(g("fade", t0, txt(180, y - 8, f"keep {keep}  →  remove {6 - keep}", 15, LW, extra=' font-weight="600"')))
    for k in range(6):
        col = LIME if k < keep else CORAL
        fl.append(f'<rect class="pop" style="--d:{t0 + 0.2 + 0.08 * k:.2f}s" x="{42 + 48 * k}" y="{y}" width="36" height="36" rx="8" fill="{col}"/>')
fl.append(caption("The most kept is the fewest removed.", t_look, y=272, fs=14))
figs["Flip"] = "\n".join(fl)

# ---------- 6 Think first: a safe group lined up in time ----------
c = 6
t_take = T(c, "Take a group where nothing overlaps")
t_after = T(c, "Each booking sits after")
t_new = T(c, "Now a new booking arrives")
t_what = T(c, "What must be true")
ch = [axis(34, d=0.1)]
ch.append(g("fade", t_take, txt(16, 62, "a group with no overlap", 13, MUT, anchor="start")))
ch.append(bar(1, 7, 76, 26, "block", fs=14, cls="up", d=t_take + 0.3))
ch.append(bar(7, 9, 76, 26, "block", fs=14, cls="up", d=t_after))
ch.append(g("fade", t_after + 0.4, txt(X(8), 124, "each one starts after the last ends", 13, LW, extra=' font-weight="600"')))
ch.append(g("fade", t_new, f'<rect x="{X(10):g}" y="162" width="{X(16) - X(10):g}" height="26" rx="6" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="6 4"/>' + txt((X(10) + X(16)) / 2, 180, "new", 14, LIME, extra=' font-weight="600"')))
ch.append(g("pop", t_what, txt(X(9.0), 212, "?", 34, LIME, extra=' font-weight="700"')))
ch.append(caption("What must be true to join the end?", t_what + 0.4, y=270, color=LW, fs=14))
figs["Chain"] = "\n".join(ch)

# ---------- 8 The obvious way: try every group ----------
c = 8
t_list = T(c, "List every group")
t_64 = T(c, "Six bookings make sixty four groups")
t_out = T(c, "Throw out each group")
t_big = T(c, "three is the biggest")
GROUPS = [([(0, 13), (7, 9)], "bad", "overlap: throw out", CORAL), ([(6, 12), (11, 14)], "bad", "overlap: throw out", CORAL),
          ([(1, 7), (7, 9)], "block", "safe, size 2", LIME), ([(1, 7), (7, 9), (11, 14)], "block", "safe, size 3", LIME)]
gt = [axis(24, d=0.1)]
for k, (s, e) in enumerate(SRT_S):
    gt.append(bar(s, e, LY(k, 34, 22), 14, "done", label="", cls="fade", d=0.2))
els, times = [], [t_list, t_64 - 0.2, t_out + 0.4, t_big - 0.3]
for n, (grp, st, verdict, col) in enumerate(GROUPS):
    inner = "".join(bar(*r, LY(SRT_S.index(r), 34, 22), 14, st) for r in grp)
    inner += txt(180, 206, verdict, 15, col, extra=' font-weight="700"')
    inner += txt(180, 232, "one of the 64 groups", 13, MUT)
    els.append(inner)
gt.append(swap_el(els, times))
gt.append(g("pop", t_64, code_txt(180, 262, "2 × 2 × 2 × 2 × 2 × 2 = 64", 14, LW)))
gt.append(caption("The biggest safe group has 3.", t_big + 0.4, y=288, fs=14))
figs["EveryGroup"] = "\n".join(gt)

# ---------- 9 The cost: groups double ----------
c = 9
t_20 = T(c, "Twenty bookings")
t_100k = T(c, "A hundred thousand")
t_again = T(c, "The same clash")
t_16 = T(c, "sixteen of the")
tab = [(34, "6 bookings", "64 groups", LW, 0.2), (62, "20 bookings", "1,048,576 groups", LW, t_20), (90, "100,000 bookings", "a 30,103 digit number", CORAL, t_100k)]
gc = []
for y, a, b, col, t0 in tab:
    gc.append(g("up", t0, txt(16, y, a, 14, MUT, anchor="start") + code_txt(344, y, b, 14, col, anchor="end")))
gc.append(g("fade", t_again, txt(180, 124, "all 64 groups for the 6 bookings", 13, MUT)))
for m in range(64):
    r_, c_ = divmod(m, 8)
    x, y = 84 + 24 * c_, 134 + 13 * r_
    gc.append(f'<rect class="fade" style="--d:{t_again + 0.02 * m:.2f}s" x="{x}" y="{y}" width="20" height="10" rx="3" fill="{MID}"/>')
    if m & 3 == 3:
        gc.append(f'<rect class="fade" style="--d:{t_16 + 0.04 * (m // 4):.2f}s" x="{x}" y="{y}" width="20" height="10" rx="3" fill="{CORAL}"/>')
gc.append(g("fade", t_16, txt(180, 256, "groups holding both 0–13 and 1–7: 16", 13, CORAL, extra=' font-weight="600"')))
gc.append(caption("The same clash, checked again and again.", t_16 + 1.6, y=284, color=LW, fs=14))
figs["GroupCost"] = "\n".join(gc)


# ---------- 10 A better rung: the best group ending at each booking ----------
def X10(t):
    return 50 + 15 * t


c = 10
t_sort = T(c, "Sort the bookings by start")
t_look = T(c, "look back at the earlier")
t_three = T(c, "The first three look back")
t_79 = T(c, "Seven to nine follows")
t_1016 = T(c, "Ten to sixteen follows")
t_1114 = T(c, "Eleven to fourteen also")
bt = [axis(24, 0, 16, 2, xf=X10, d=0.1), txt(344, 18, "best", 13, MUT, anchor="end", cls="fade", d=0.3)]
for k, (s, e) in enumerate(SRT_S):
    bt.append(txt(14, LY(k) + 13, str(k + 1), 13, MUT, cls="fade", d=0.3 + 0.1 * k))
    bt.append(bar(s, e, LY(k), 18, xf=X10, cls="up", d=t_sort + 0.15 * k))
val_t = [t_three + 0.1, t_three + 0.9, t_three + 1.6, t_79 + 2.4, t_1016 + 2.2, t_1114 + 2.0]
ring_t = [t_three, t_three + 0.8, t_three + 1.5, t_79, t_1016, t_1114]
hmm_arc = {3: [(1, 1.0)], 4: [(3, 1.0), (1, 0.45)], 5: [(3, 1.0), (1, 0.45)]}
arc_t = {3: t_79 + 0.5, 4: t_1016 + 0.5, 5: t_1114 + 0.4}
# a ring on the lane being worked on
rings = [g("fade", ring_t[k], f'<rect x="8" y="{LY(k) - 3}" width="344" height="24" rx="6" fill="none" stroke="{LIME}" stroke-width="2"/>') for k in range(6)]
for k in range(5):
    rings[k] = g("out", ring_t[k + 1] - 0.05, rings[k])
bt += rings
for i, targets in hmm_arc.items():
    for j, op in targets:
        yi, yj = LY(i) + 9, LY(j) + 9
        xo = max(44 - 7 * (i - j), 22)
        bt.append(f'<path class="draw" style="--d:{arc_t[i]:.2f}s" pathLength="1" d="M{X10(SRT_S[i][0]) - 4:g} {yi} H{xo} V{yj} H{X10(SRT_S[j][0]) - 4:g}" fill="none" stroke="{LIME}" stroke-opacity="{op}" stroke-width="2" stroke-dasharray="1" stroke-linecap="round"/>')
for k in range(6):
    bt.append(g("pop", val_t[k], code_txt(344, LY(k) + 15, str(BEST[k]), 18, LIME if BEST[k] == 3 else LW, anchor="end")))
bt.append(caption("The best number is 3, so 3 stay.", T(c, "also holds three") + 1.0, y=262, fs=14))
figs["BestEnding"] = "\n".join(bt)

# ---------- 11 The cost of the look-backs ----------
c = 11
t_big = T(c, "The biggest number is three")
t_fif = T(c, "fifteen checks")
t_bil = T(c, "about five billion")
t_one = T(c, "Yet each look back")
CW, CH, PX, PY = 28, 22, 32, 28
lb = [txt(180, 22, "each booking checks the ones before it", 13, MUT, cls="fade", d=0.2)]
hits_total = sum(len(f) for f in FOLLOWS)
cells = [(i, j) for i in range(1, 6) for j in range(i)]
assert len(cells) == 15 and hits_total == 5
x0, y0 = 78, 50
step = (t_bil - 0.4 - (t_fif - 0.2)) / 15
for i in range(1, 6):
    lb.append(txt(x0 - 14, y0 + (i - 1) * PY + 16, str(i + 1), 13, MUT, cls="fade", d=0.3))
for j in range(5):
    lb.append(txt(x0 + j * PX + 14, y0 - 6, str(j + 1), 13, MUT, cls="fade", d=0.3))
for n, (i, j) in enumerate(cells):
    hit = j in FOLLOWS[i]
    lb.append(f'<rect class="pop" style="--d:{t_fif - 0.2 + step * n:.2f}s" x="{x0 + j * PX}" y="{y0 + (i - 1) * PY}" width="{CW}" height="{CH}" rx="5" fill="{LIME if hit else MID}"/>')
lb.append(g("fade", t_fif + 0.2, txt(180, 214, "6 bookings: 15 checks", 15, LW, extra=' font-weight="700"')))
lb.append(g("pop", t_bil, code_txt(180, 240, "100,000: about 5,000,000,000", 15, CORAL)))
lb.append(f'<rect class="fade" style="--d:{t_fif:.2f}s" x="38" y="{y0 + 5 * PY + 2}" width="12" height="12" rx="3" fill="{LIME}"/>')
lb.append(txt(56, y0 + 5 * PY + 13, "fits", 12, LIME, anchor="start", cls="fade", d=t_fif, extra=' font-weight="600"'))
lb.append(caption("Does it need to look at all of them?", t_one + 0.3, y=282, color=LW, fs=14))
figs["LookBack"] = "\n".join(lb)

# ---------- 12 The key idea: line them up by end ----------
c = 12
t_sortb = T(c, "So sort by end")
t_keep = T(c, "Keep the booking that ends first")
t_skip = T(c, "skip every booking")
rank = {r: k for k, r in enumerate(SRT_E)}
ki = [axis(24, d=0.1)]
for k, (s, e) in enumerate(EX):
    ny, oy = LY(rank[(s, e)]), LY(k)
    ki.append(g("fade", 0.3 + 0.08 * k, walk(bar(s, e, ny, 16), [(t_sortb + 0.1 * rank[(s, e)], 0, oy - ny)])))
ki.append(g("fade", t_sortb + 1.2, txt(180, 214, "ends, top to bottom:", 13, MUT) + code_txt(180, 238, " ".join(str(e) for s, e in SRT_E), 17, LIME)))
ki.append(g("fade", t_keep, ring(LY(0))))
ki.append(g("fade", t_skip, txt(180, 262, "skip what starts before it ends", 14, LW, extra=' font-weight="600"')))
ki.append(caption("One fact decides: when does it end?", t_skip + 1.8, y=288, fs=14))
figs["KeyIdea"] = "\n".join(ki)

# ---------- 13 Why it works: swapping in the earliest end ----------
c = 13
t_take = T(c, "Take any safe group")
t_nine = T(c, "Its first booking ends at nine")
t_swap = T(c, "Swap in one to seven")
t_sooner = T(c, "It ends sooner")
t_no = T(c, "The group is no smaller")
ex = [axis(24, d=0.1)]
ex.append(g("fade", t_take, txt(16, 52, "a safe group", 13, MUT, anchor="start")))
ex.append(bar(7, 9, 60, 24, "block", fs=14, cls="up", d=t_take + 0.2) + bar(10, 16, 60, 24, "block", fs=14, cls="up", d=t_take + 0.5))
ex.append(g("fade", t_nine, vline(9, 40, 176, CORAL) + txt(X(9), 192, "ends at 9", 13, CORAL, extra=' font-weight="600"')))
ex.append(g("fade", t_swap - 0.2, txt(16, 120, "swap the first booking", 13, MUT, anchor="start")))
ex.append(g("pop", t_swap, bar(1, 7, 128, 24, "block", fs=14) + bar(10, 16, 128, 24, "block", fs=14)))
ex.append(g("fade", t_sooner, vline(7, 40, 176, LIME) + txt(X(7), 208, "ends at 7", 13, LIME, extra=' font-weight="600"')))
ex.append(g("pop", t_no, check_mark(180, 240, LIME)))
ex.append(caption("Same size, still safe.", t_no + 0.5, y=280))
figs["Exchange"] = "\n".join(ex)


# ---------- 14 and 15: the sweep walk, sorted by end ----------
def sweep(card, first, last, ring_ph, verdict_ph, status, final_caption, cap_phrase):
    """Lanes first..last (sorted by end) are processed; earlier lanes are already drawn in their final colour."""
    tr_ = [T(card, p) for p in ring_ph]
    tv = [T(card, p, n) + 0.1 for p, n in verdict_ph]
    wk = [axis(24, d=0.1)]
    for k, (s_, e_) in enumerate(SRT_E):
        done = k < first
        st = ("block" if ROWS[k][1] == "keep" else "bad") if done else "meet"
        wk.append(bar(s_, e_, LY(k), 16, st, cls="fade", d=0.2))
    for n, k in enumerate(range(first, last + 1)):
        st = "block" if ROWS[k][1] == "keep" else "bad"
        wk.append(bar(SRT_E[k][0], SRT_E[k][1], LY(k), 16, st, cls="fade", d=tv[n]))
        el = g("fade", tr_[n] - 0.1, ring(LY(k)))
        if n + 1 < len(tr_):
            el = g("out", tr_[n + 1] - 0.05, el)
        wk.append(el)
    wk.append(g("fade", tr_[0] - 0.4, walk(row_ptr(LY(last) + 8), [(tr_[n] - 0.4, 0, -26) for n in range(1, len(tr_))])))
    # the time the last kept booking ends: a line that moves right
    lines, lt = [], []
    start_free = None if first == 0 else ROWS[first - 1][2]
    if start_free is not None:
        lines.append(vline(start_free, 28, 190, LIME) + txt(X(start_free), 204, f"free at {start_free}", 13, LIME, extra=' font-weight="600"'))
        lt.append(0.3)
    for n, k in enumerate(range(first, last + 1)):
        if ROWS[k][1] == "keep":
            fa = ROWS[k][2]
            lines.append(vline(fa, 28, 190, LIME) + txt(X(fa), 204, f"free at {fa}", 13, LIME, extra=' font-weight="600"'))
            lt.append(tv[n])
    wk.append(swap_el(lines, lt, keep_last=True))
    wk.append(swap_el([txt(180, 238, s_, 15, LW, extra=' font-weight="600"') for s_ in status], [t - 0.05 for t in tr_], keep_last=True))
    # the number removed so far
    base = ROWS[first - 1][3] if first else 0
    counts = [base]
    vt = [0.2]
    for n, k in enumerate(range(first, last + 1)):
        if ROWS[k][1] == "skip":
            counts.append(ROWS[k][3])
            vt.append(tv[n])
    wk.append(txt(16, 266, "removed so far:", 14, MUT, anchor="start", cls="fade", d=0.2))
    wk.append(swap_el([code_txt(166, 266, str(n_), 18, CORAL if n_ else LW, anchor="start") for n_ in counts], vt, keep_last=True))
    wk.append(caption(final_caption, T(card, cap_phrase) + 0.4, y=290, fs=14))
    return "\n".join(wk)


figs["WalkKeep"] = sweep(
    14, 0, 2,
    ["Sorted by end", "Seven to nine starts", "Six to twelve starts"],
    [("Keep it", 0), ("Keep it too", 0), ("Skip it", 0)],
    ["first one: keep it", "7 ≥ 7: only touches, keep", "6 < 9: overlaps, skip"],
    "One removed so far.", "That is one removed")
figs["WalkSkip"] = sweep(
    15, 3, 5,
    ["Zero to thirteen starts", "Eleven to fourteen starts", "Ten to sixteen starts"],
    [("Skip it", 0), ("Keep it", 0), ("Skip it", 1)],
    ["0 < 9: overlaps, skip", "11 ≥ 9: fits, keep", "10 < 14: overlaps, skip"],
    "Three kept. Three removed.", "Three kept")

# ---------- 16 The code ----------
c = 16
body = source_lines("erase_overlap_intervals")
shown = [colorize(l) for l in body]
assert ["    " * ind + "".join(t for t, _ in parts) for ind, parts in shown] == body, body
assert len(body) == 9
t_sorted = T(c, "Sort by end")
t_count = T(c, "Count removals")
t_ifs = T(c, "If a booking starts")
t_move = T(c, "move the end")
t_else = T(c, "Otherwise")
t_ret = T(c, "Return the count")
figs["Code"] = "\n".join([
    code_window(shown, y0=10, lh=22, steps=[(t_sorted, [1]), (t_count, [2]), (t_ifs, [4]), (t_move, [5]), (t_else, [6, 7]), (t_ret, [8])]),
    caption("Three ideas: sort, compare, count.", t_ret + 0.6, y=270, fs=14)])

# ---------- 17 The cost ----------
c = 17
t_out = T(c, "Trying every group is out of reach")
t_look = T(c, "Looking back at every")
t_sort = T(c, "Sorting costs")
t_100 = T(c, "For a hundred thousand bookings")
figs["Cost"] = "\n".join([
    txt(180, 26, "steps for 100,000 bookings", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 58, "every group", 13, MUT, anchor="start", cls="fade", d=t_out),
    f'<rect class="grow" style="--d:{t_out + 0.1:.2f}s" x="16" y="66" width="328" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 106, "a 30,103 digit number", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_out + 0.8),
    txt(16, 138, "look back at every earlier one", 13, MUT, anchor="start", cls="fade", d=t_look),
    f'<rect class="grow" style="--d:{t_look + 0.1:.2f}s" x="16" y="146" width="328" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 186, "about 5,000,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_look + 0.8),
    txt(16, 218, "sort, then one sweep", 13, MUT, anchor="start", cls="fade", d=t_sort),
    f'<rect class="grow" style="--d:{t_sort + 0.1:.2f}s" x="16" y="226" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 243, "about 1,700,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_100),
    caption("Bars drawn to scale.", t_100 + 1.2, y=282, color=MUT),
])

# ---------- 18 Watch out: greater than loses touching bookings ----------
c = 18
t_slip = T(c, "A common slip")
t_touch = T(c, "They only touch")
t_not = T(c, "But five is not greater")
t_ans = T(c, "The answer is zero")
sx = [axis(26, 0, 10, 2, xf=X3, d=0.1)]
sx.append(g("up", 0.4, bar(2, 5, 44, 22, "block", "2–5", xf=X3, fs=14)))
sx.append(g("up", t_touch, bar(5, 8, 74, 22, "meet", "5–8", xf=X3, fs=14)))
sx.append(g("fade", t_touch + 0.3, vline(5, 40, 104, LIME, xf=X3) + g("pop", t_touch + 0.5, f'<circle cx="{X3(5):g}" cy="60" r="9" fill="none" stroke="{LIME}" stroke-width="3"/>')))
sx.append(g("fade", t_slip, code_txt(180, 138, "slip:  5 > 5 ?", 16, CORAL)))
sx.append(g("fade", t_not, code_txt(180, 164, "no, so it removes 5–8", 14, CORAL) + bar(5, 8, 176, 22, "bad", "5–8", xf=X3, fs=14) + cross_mark(X3(8) + 18, 187)))
sx.append(g("fade", t_ans, code_txt(180, 232, "right:  5 ≥ 5 ?  yes, keep it", 15, LIME)))
sx.append(g("pop", t_ans + 0.3, check_mark(180, 252, LIME)))
sx.append(caption("Use at or after. Zero removals.", t_ans + 1.2, y=288, fs=14))
figs["Strict"] = "\n".join(sx)

os.makedirs(OUT, exist_ok=True)
for name, body_ in figs.items():
    assert "{" not in body_ and "}" not in body_, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body_.strip() + "\n")
print(len(figs), "figures")
