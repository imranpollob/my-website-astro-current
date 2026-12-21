"""Generate the lc-insert-interval short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-insert-interval/figures.py src/components/shorts/figures/lc-insert-interval
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import bug_touch, insert, insert_sort_merge, sweep_trace, trace  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-insert-interval"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

BLOCKS = [(0, 2), (3, 4), (6, 8), (9, 12), (13, 14), (16, 17)]
NEW = (5, 9)
ANS = [(0, 2), (3, 4), (5, 12), (13, 14), (16, 17)]
assert [tuple(b) for b in insert([list(b) for b in BLOCKS], list(NEW))] == ANS
STEPS = trace(BLOCKS, NEW)
assert [s[1] for s in STEPS] == ["before", "before", "touch", "touch", "after", "after"]
SW_LIST, SW_SNAPS = sweep_trace([list(b) for b in BLOCKS], list(NEW))
assert SW_LIST[2] == [5, 9] and SW_SNAPS[-1] == [list(a) for a in ANS]
# the example must not reuse the pattern short's ranges, LeetCode's examples, or the sibling Merge Intervals short
PATTERN = {(1, 2), (4, 6), (8, 9), (11, 13), (5, 10), (4, 10), (1, 6), (7, 10), (1, 4), (12, 14), (3, 6)}
OFFICIAL = {(1, 3), (6, 9), (2, 5), (1, 2), (3, 5), (6, 7), (8, 10), (12, 16), (4, 8)}
SIBLING = {(9, 11), (2, 5), (16, 18), (4, 8), (0, 3), (5, 7), (11, 13), (7, 10), (1, 4), (12, 14), (3, 6), (8, 9), (2, 6), (8, 10), (15, 18), (4, 5), (4, 7), (0, 8), (9, 13)}
# the mini examples on cards 3, 16, 19 and the rules card
THREE = [([(0, 2), (3, 4), (9, 10)], (6, 8)), ([(0, 2), (3, 7), (9, 10)], (5, 8)), ([(0, 2), (3, 4), (5, 6), (9, 10)], (3, 7))]
CAREFUL = [((3, 8), (1, 5)), ((2, 9), (3, 7))]
BUG_BLOCKS, BUG_NEW = [(0, 5), (8, 11)], (5, 8)
RULE_EX = [(10, 11), (11, 14), (10, 14)]
MINI = set(RULE_EX) | {BUG_NEW, (0, 11)} | set(BUG_BLOCKS)
for _b, _n in THREE:
    MINI |= set(_b) | {_n} | {tuple(r) for r in insert([list(x) for x in _b], list(_n))}
for _o, _n in CAREFUL:
    MINI |= {_o, _n, (min(_o[0], _n[0]), max(_o[1], _n[1]))}
assert not MINI & (PATTERN | OFFICIAL | SIBLING), MINI & (PATTERN | OFFICIAL | SIBLING)
assert not (set(BLOCKS) | {NEW} | set(ANS)) & (PATTERN | OFFICIAL | SIBLING), (set(BLOCKS) | {NEW} | set(ANS)) & (PATTERN | OFFICIAL | SIBLING)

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
    if os.environ.get("TDEBUG"):
        print(f"card {card:2d} {c['words'][hits[nth]][0]:6.2f}  pos {hits[nth]:3d}/{len(words)}  {phrase}")
    return c["words"][hits[nth]][0]


def T_end(card):
    return CARDS[card - 1]["words"][-1][1] if CARDS else 20.0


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


def dropin(d, inner):
    """drop has no hidden start, so a fade with the same delay keeps it out of sight until then."""
    return g("fade", d, g("drop", d, inner))


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx, dy) in time order, each layer removes one offset."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=16, fill=LW, final_fill=None, anchor="middle", code=True):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    c = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def swap_el(els, times, keep_last=True, last_end=None):
    """Show els[0] from times[0], replaced by els[1] at times[1], and so on (elements are markup)."""
    parts = []
    for k, (el, t) in enumerate(zip(els, times)):
        el = g("fade", t, el)
        if k < len(els) - 1 or not keep_last:
            end = times[k + 1] - 0.05 if k < len(els) - 1 else (last_end if last_end is not None else t + 1.0)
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


KW = {"def", "for", "in", "if", "elif", "else", "return", "and"}


def colorize(line):
    ind = (len(line) - len(line.lstrip(" "))) // 4
    spans = []
    for tok in re.split(r"(\b(?:def|for|in|if|elif|else|return|and)\b)", line.strip()):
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


# ---------- the number line of ranges ----------
def X(t):
    return 24 + 17.5 * t


STYLE = {"meet": (LW, G), "block": (LIME, G), "done": (MID, MUT), "bad": (CORAL, INK), "ghost": (P, LW)}


def bar(s, e, y, h=16, state="meet", label=None, xf=X, cls="", d=0.0, fs=12, stroke=None):
    """A bar from s to e. The label goes inside when it fits; a narrow bar has none (the ruler gives its ends)."""
    fill, ink = STYLE[state]
    x0, x1 = xf(s), xf(e)
    w = x1 - x0
    label = f"{s}–{e}" if label is None else label
    st = f' stroke="{stroke}" stroke-width="2.5"' if stroke else ""
    parts = [f'<rect x="{x0:g}" y="{y:g}" width="{max(w, 4):g}" height="{h}" rx="5" fill="{fill}"{st}/>']
    if label:
        lw = len(label) * fs * 0.56
        ty = y + h / 2 + fs * 0.36
        if lw + 6 <= w:
            parts.append(txt(x0 + w / 2, ty, label, fs, ink, extra=' font-weight="600"'))
    inner = "".join(parts)
    if cls == "drop":
        return dropin(d, inner)
    return g(cls, d, inner) if cls else f"<g>{inner}</g>"


def axis(y, lo=0, hi=18, step=1, xf=X, cls="fade", d=0.1):
    out = [f'<line x1="{xf(lo):g}" y1="{y}" x2="{xf(hi):g}" y2="{y}" stroke="{MUT}" stroke-width="1.5"/>']
    for t in range(lo, hi + 1, step):
        out.append(f'<line x1="{xf(t):g}" y1="{y - 3}" x2="{xf(t):g}" y2="{y + 3}" stroke="{MUT}" stroke-width="1.5"/>')
        out.append(txt(xf(t), y - 8, str(t), 12, MUT))
    return g(cls, d, "".join(out))


def vline(t, y0, y1, color=LIME, xf=X, w=2):
    return f'<line x1="{xf(t):g}" y1="{y0}" x2="{xf(t):g}" y2="{y1}" stroke="{color}" stroke-width="{w}" stroke-dasharray="4 4"/>'


def outline(s, e, y, h, color=LIME, xf=X, pad=3):
    return f'<rect x="{xf(s) - pad:g}" y="{y - pad:g}" width="{xf(e) - xf(s) + 2 * pad:g}" height="{h + 2 * pad}" rx="7" fill="none" stroke="{color}" stroke-width="2.5"/>'


def check_mark(x, y, color=LIME):
    return f'<path d="M{x - 7:g} {y:g} l5 6 l10 -12" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'


def cross_mark(x, y, color=CORAL):
    return f'<path d="M{x - 6:g} {y - 6:g} l12 12 M{x + 6:g} {y - 6:g} l-12 12" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'


def dim_line(t0, t1, y, label, color=MUT, xf=X, cls="fade", d=0.0, fs=13, dx=0):
    """A little bracket under a stretch of the number line, with a label."""
    inner = (f'<path d="M{xf(t0):g} {y - 6} v6 H{xf(t1):g} v-6" fill="none" stroke="{color}" stroke-width="2"/>'
             + txt((xf(t0) + xf(t1)) / 2 + dx, y + 16, label, fs, color, extra=' font-weight="600"'))
    return g(cls, d, inner)


figs = {}

# ---------- 1 Cover: the example and its answer ----------
cov = [axis(30, d=0.1), txt(24, 56, "sorted list", 13, MUT, anchor="start", cls="fade", d=0.2)]
for k, (s, e) in enumerate(BLOCKS):
    cov.append(bar(s, e, 62, 20, cls="up", d=0.3 + 0.08 * k))
cov.append(txt(X(NEW[0]) - 8, 112, "new", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=1.0))
cov.append(bar(*NEW, 98, 20, "block", cls="drop", d=1.0))
cov.append(txt(24, 156, "answer", 13, MUT, anchor="start", cls="fade", d=1.6))
for k, (s, e) in enumerate(ANS):
    cov.append(bar(s, e, 162, 24, "block", fs=14, cls="pop", d=1.8 + 0.15 * k))
cov.append(caption("Touched ranges become one: 5–12.", 2.8, y=232))
figs["Cover"] = "\n".join(cov)

# ---------- 2 The problem: a new range swallows what it touches ----------
c = 2
t_six = T(c, "Here are six ranges")
t_new = T(c, "A new range five to nine")
t_touch = T(c, "It touches six to eight")
t_join = T(c, "All three join")
t_other = T(c, "The other ranges stay")
sw = [axis(30, d=0.1), txt(24, 54, "sorted list", 13, MUT, anchor="start", cls="fade", d=t_six)]
for k, (s, e) in enumerate(BLOCKS):
    sw.append(bar(s, e, 60, 20, cls="up", d=t_six + 0.12 * k))
sw.append(txt(X(NEW[0]) - 8, 114, "new", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t_new))
sw.append(bar(*NEW, 100, 20, "block", cls="drop", d=t_new))
sw.append(g("fade", t_touch, outline(6, 8, 60, 20) + outline(9, 12, 60, 20)))
sw.append(g("fade", t_touch + 0.3, f'<path d="M{X(7):g} 86 V94 M{X(10.5):g} 86 V94" stroke="{LIME}" stroke-width="2"/>'))
sw.append(txt(24, 158, "result", 13, MUT, anchor="start", cls="fade", d=t_join))
sw.append(bar(5, 12, 164, 24, "block", fs=14, cls="pop", d=t_join))
for k, (s, e) in enumerate([b for b in ANS if b != (5, 12)]):
    sw.append(bar(s, e, 164, 24, "meet", fs=14, cls="fade", d=t_other + 0.15 * k))
sw.append(caption("Three ranges become one.", t_join + 1.0, y=236))
figs["Swallow"] = "\n".join(sw)

# ---------- 3 The problem: three ways to land ----------
c = 3
CASES3 = [("in a gap: nothing merges", THREE[0][0], THREE[0][1], T(c, "It can fall in a gap")),
          ("overlaps one: it stretches", THREE[1][0], THREE[1][1], T(c, "It can overlap one range")),
          ("swallows several: all join", THREE[2][0], THREE[2][1], T(c, "Or it can swallow"))]
t_what = T(c, "Whatever it touches")
f3 = []
for k, (lab, blocks, new, t) in enumerate(CASES3):
    y0 = 12 + k * 78
    res = [tuple(b) for b in insert([list(b) for b in blocks], list(new))]
    f3.append(g("fade", t, f'<rect x="8" y="{y0}" width="344" height="72" rx="10" fill="{P}"/>' + txt(20, y0 + 16, lab, 13, LW, anchor="start", extra=' font-weight="600"')))
    f3.append(g("up", t + 0.2, "".join(bar(s, e, y0 + 24, 12, label="") for s, e in blocks)))
    f3.append(dropin(t + 0.7, bar(*new, y0 + 40, 12, "block", label="")))
    f3.append(g("pop", t + 1.5, "".join(bar(s, e, y0 + 56, 12, "block", label="") for s, e in res)))
    f3.append(txt(346, y0 + 36, "↓", 14, MUT, anchor="end", cls="fade", d=t + 1.4))
f3.append(caption("Whatever it touches becomes one range.", t_what, y=270, color=LW, fs=14))
figs["ThreeWays"] = "\n".join(f3)

# ---------- 4 The rules ----------
c = 4
rt = [T(c, "There are up to ten thousand"), T(c, "They arrive sorted"), T(c, "and no two overlap"), T(c, "Touching counts"), T(c, "That order is a gift")]
rules = [("0 ≤ n ≤ 10,000", "the list may be empty", MUT, rt[0], rt[0] + 1.4),
         ("sorted by start", "the order comes free", LIME, rt[1], rt[1] + 1.0),
         ("no two overlap", "the ends are in order too", LIME, rt[2], rt[2] + 1.0),
         ("touching = overlap", "10–11 and 11–14 join into 10–14", LW, rt[3], rt[3] + 1.4)]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rules):
    y = 8 + k * 66
    rp.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="58" rx="10" fill="{P}"/>' + code_txt(24, y + 24, rule, 16, LW, anchor="start")))
    rp.append(g("fade", d2, txt(24, y + 46, "→ " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
rp.append(caption("Use the order we are given.", rt[4], y=288, color=LW, fs=14))
figs["Rules"] = "\n".join(rp)

# ---------- 5 Think first: which ranges can the new one reach ----------
c = 5
t_sorted = T(c, "The list is sorted")
t_ends = T(c, "So the ranges end in order too")
t_take = T(c, "Take a range that ends before")
t_tell = T(c, "What does that tell you")
rc = [axis(30, d=0.1)]
for k, (s, e) in enumerate(BLOCKS):
    rc.append(bar(s, e, 40, 20, cls="up", d=t_sorted + 0.1 * k))
rc.append(txt(X(NEW[0]) - 8, 128, "new", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t_sorted + 0.8))
rc.append(bar(*NEW, 114, 20, "block", cls="drop", d=t_sorted + 0.8))
for k, (s, e) in enumerate(BLOCKS):
    rc.append(txt(X(e), 78, str(e), 13, MUT, extra=' font-weight="600"', cls="fade", d=t_ends + 0.3 * k))
rc.append(g("draw", t_ends + 0.2, f'<path pathLength="1" d="M{X(0):g} 90 H{X(17):g}" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="1"/>'))
rc.append(txt(X(17) + 4, 93, "→", 14, MUT, anchor="start", cls="fade", d=t_ends + 1.4))
rc.append(g("fade", t_take, vline(5, 36, 140, LIME) + outline(3, 4, 40, 20, LIME)))
rc.append(txt(X(3.5), 164, "ends before 5", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_take))
rc.append(g("fade", t_tell, bar(0, 2, 40, 20, "block", label="?", fs=16) + outline(0, 2, 40, 20, CORAL)))
rc.append(g("draw", t_tell, f'<path pathLength="1" d="M{X(3):g} 178 H{X(0):g}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-linecap="round" stroke-dasharray="1"/>'))
rc.append(caption("What about every range before it?", t_tell + 0.4, y=250, color=LW))
figs["Reach"] = "\n".join(rc)

# ---------- 6 Think first: how can two ranges miss each other ----------
c = 6
t_take = T(c, "Take the new range")
t_gap = T(c, "when there is a gap")
t_left = T(c, "on the left")
t_right = T(c, "or on the right")
t_facts = T(c, "Which two facts")
ms = [axis(30, d=0.1)]
ms.append(g("up", t_take, bar(*NEW, 42, 22, "block", fs=14)))
ms.append(txt(X(NEW[0]) - 8, 58, "new", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t_take))
ms.append(g("fade", t_take + 0.4, vline(5, 66, 210, LIME) + vline(9, 66, 210, LIME)))
ms.append(g("up", t_left - 0.3, bar(1, 3, 96, 22, "meet", fs=14)))
ms.append(dim_line(3, 5, 130, "a gap", CORAL, cls="fade", d=t_left, dx=-14))
ms.append(g("up", t_right - 0.3, bar(11, 14, 160, 22, "meet", fs=14)))
ms.append(dim_line(9, 11, 194, "a gap", CORAL, cls="fade", d=t_right, dx=16))
ms.append(caption("Which two facts tell you there is a gap?", t_facts, y=270, color=LW, fs=14))
figs["Miss"] = "\n".join(ms)

# ---------- 8 The obvious way: add it, then sort ----------
c = 8
RH = 25
Y8 = lambda k: 38 + RH * k
t_plain = T(c, "The plain way")
t_end = T(c, "Put the new range at the end")
t_sort = T(c, "Then sort everything")
t_in = T(c, "Five to nine slides in")
unsorted = list(BLOCKS) + [NEW]
srt = sorted(unsorted)
ad = [axis(30, d=0.1)]
for k, (s, e) in enumerate(BLOCKS):
    # blocks after the new range's slot slide down one row when it is sorted in
    final_row = k if (s, e) < NEW else k + 1
    el = bar(s, e, Y8(final_row), 18)
    if final_row != k:
        el = g("move", t_sort + 0.4, el, f";--dy:{-RH}px")
    ad.append(g("up", t_plain + 0.1 * k, el) if final_row == k else g("fade", t_plain + 0.1 * k, el))
new_row = srt.index(NEW)
ad.append(g("fade", t_end, walk(bar(*NEW, Y8(new_row), 18, "block"), [(t_sort + 0.4, 0, (len(srt) - 1 - new_row) * RH)])))
ad.append(g("fade", t_end, txt(X(NEW[0]) - 8, Y8(6) + 13, "new", 13, LIME, anchor="end", extra=' font-weight="600"')))
ad[-1] = g("out", t_sort + 0.35, ad[-1])
ad.append(swap_text(180, 240, ["new range goes at the end", "sorted by start", "5–9 sits between 3–4 and 6–8"], [t_end + 0.2, t_sort + 0.2, t_in], fs=14, fill=LW, final_fill=LIME, code=False))
ad.append(g("fade", t_sort + 0.9, f'<rect x="{X(NEW[0]) - 4:g}" y="{Y8(new_row) - 3:g}" width="{X(NEW[1]) - X(NEW[0]) + 8:g}" height="24" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
figs["AddSort"] = "\n".join(ad)

# ---------- 9 The obvious way: sweep, and merge everything ----------
c = 9
RH9 = 20
Y9 = lambda k: 36 + RH9 * k
t_sweep = T(c, "Now sweep left to right")
t_stretch = T(c, "stretch the block")
t_other = T(c, "Otherwise start a new block")
t_here = T(c, "Here five to nine")
t_68 = T(c, "six to eight and")
t_912 = T(c, "nine to twelve fold")
t_fold = T(c, "into one block")
t_13 = T(c, "Then thirteen to fourteen")
t_16 = T(c, "sixteen to seventeen each")
end9 = T_end(c)
st9 = [t_sweep + 0.2, t_other + 0.3, t_here, t_68, t_912, t_13 + 0.5, t_16 + 0.4]
# keep the steps in order, even if the narration is short
for k in range(1, 7):
    st9[k] = max(st9[k], st9[k - 1] + 0.5)
sw9 = [axis(26, d=0.1)]
for k, (s, e) in enumerate(SW_LIST):
    state = "block" if [s, e] == list(NEW) else "meet"
    sw9.append(bar(s, e, Y9(k), 14, state, fs=12, cls="up", d=0.3 + 0.08 * k))
    if k < 6:
        sw9.append(g("fade", st9[k + 1] - 0.15, bar(s, e, Y9(k), 14, "done", fs=12)))
mk = f'<path d="M14 {Y9(6) + 7} l-9 -6 v12 z" fill="{LIME}"/>'
sw9.append(g("fade", st9[0] - 0.2, walk(mk, [(st9[k] - 0.3, 0, -RH9) for k in range(1, 7)])))
LANE = 196
sw9.append(txt(24, LANE - 8, "blocks so far", 13, MUT, anchor="start", cls="fade", d=st9[0]))
sw9.append(g("pop", st9[0], bar(0, 2, LANE, 22, "block", fs=13)))
sw9.append(g("pop", st9[1], bar(3, 4, LANE, 22, "block", fs=13)))
sw9.append(swap_el([bar(5, 9, LANE, 22, "block", fs=13), bar(5, 12, LANE, 22, "block", fs=13)], [st9[2], st9[4]]))
sw9.append(g("pop", st9[5], bar(13, 14, LANE, 22, "block", fs=13)))
sw9.append(g("pop", st9[6], bar(16, 17, LANE, 22, "block", fs=13)))
msgs9 = ["0–2: the first block", "3–4: 3 is after 2, new block", "5–9: 5 is after 4, new block", "6–8: 6 ≤ 9, stretch, end stays 9",
         "9–12: 9 ≤ 9, stretch to 12", "13–14: 13 is after 12, new block", "16–17: 16 is after 12, new block"]
sw9.append(swap_text(180, 246, msgs9, st9, fs=14, fill=LW))
sw9.append(caption("Every range gets tested.", end9 - 0.3 if CARDS else st9[6] + 0.8, y=280, color=LW, fs=14))
figs["SweepAll"] = "\n".join(sw9)

# ---------- 10 The obvious way: the sort redoes work ----------
c = 10
t_only = T(c, "Only one range")
t_gen = T(c, "A sort that ignores")
t_133 = T(c, "about a hundred and thirty three")
t_py = T(c, "Python's sort spots")
t_but = T(c, "The sweep still tests")
src = source_lines("insert_sort_merge")
cw = code_window([colorize(l) for l in src], y0=6, lh=20, fs=13.5, d0=0.1,
                 steps=[(t_only, [1]), (t_but, [3, 4, 5, 6, 7])])
figs["SortCost"] = "\n".join([
    cw,
    swap_text(180, 240, ["one range out of place", "a sort that ignores order: n log n", "10,000 ranges: about 133,000 steps", "Python's sort: about 10,000"],
              [t_only, t_gen, t_133, t_py], fs=15, fill=LW, code=False),
    caption("Then the sweep tests every range again.", t_but, y=276, color=CORAL, fs=14),
])

# ---------- 11 The key idea: three groups ----------
c = 11
t_pat = T(c, "This is the merge intervals")
t_every = T(c, "Every range is before")
t_sorted = T(c, "Sorted order puts")
t_copy1 = T(c, "So copy the first")
t_abs = T(c, "absorb the second")
t_copy3 = T(c, "copy the third")
ki = [axis(30, d=0.1)]
for k, (s, e) in enumerate(BLOCKS):
    ki.append(bar(s, e, 40, 20, cls="up", d=0.3 + 0.08 * k))
ki.append(bar(*NEW, 70, 20, "block", cls="drop", d=0.9))
ki.append(txt(X(NEW[0]) - 8, 84, "new", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=0.9))
GR = [("before", 0, 4, MUT, "copy", t_every), ("touched", 6, 12, LIME, "absorb", t_every + 0.9), ("after", 13, 17, MUT, "copy", t_every + 1.8)]
for name, a, b, col, act, t in GR:
    ki.append(dim_line(a, b, 112, name, col, d=t))
ki.append(g("fade", t_sorted, f'<path d="M{X(2):g} 148 H{X(15):g}" fill="none" stroke="{MUT}" stroke-width="2"/><path d="M{X(15) - 8:g} 142 l8 6 l-8 6" fill="none" stroke="{MUT}" stroke-width="2"/>'
          + txt(180, 168, "in sorted order", 13, MUT)))
chips = [(10, "left list", MID, LW, t_copy1), (130, "new range", LIME, G, t_abs), (250, "right list", MID, LW, t_copy3)]
for x, lab, fill, ink, t in chips:
    ki.append(g("pop", t, f'<rect x="{x}" y="196" width="100" height="34" rx="10" fill="{fill}"/>' + txt(x + 50, 218, lab, 14, ink, extra=' font-weight="600"')))
ki.append(g("fade", t_abs, txt(120, 219, "+", 18, LW) + txt(240, 219, "+", 18, LW)))
ki.append(g("fade", t_copy1, txt(60, 250, "copy", 13, MUT, extra=' font-weight="600"')))
ki.append(g("fade", t_abs, txt(180, 250, "absorb", 13, LIME, extra=' font-weight="600"')))
ki.append(g("fade", t_copy3, txt(300, 250, "copy", 13, MUT, extra=' font-weight="600"')))
ki.append(caption("Copy, absorb, copy.", t_copy3 + 0.9, y=284))
figs["KeyIdea"] = "\n".join(ki)

# ---------- 12 Why it works: growing pulls in nothing extra ----------
c = 12
t_grows = T(c, "The new range grows as")
t_ext = T(c, "Does the growth")
t_end = T(c, "It only grows to the end")
t_over = T(c, "no two ranges overlap")
t_orig = T(c, "So any range the grown")
gr = [axis(30, d=0.1)]
gr.append(txt(X(NEW[0]) - 8, 58, "new", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=0.3))
gr.append(g("up", 0.3, bar(*NEW, 44, 22, "block", label="")))
gr.append(g("out", t_grows + 0.9, txt(X(7), 60, "5–9", 14, G, extra=' font-weight="600"', cls="fade", d=0.3)))
gr.append(g("up", 0.6, bar(9, 12, 84, 22, "meet", fs=14)))
gr.append(g("fade", t_grows + 0.3, f'<circle cx="{X(9):g}" cy="75" r="5" fill="{LIME}"/>' + txt(X(9) - 10, 76, "touch at 9", 13, LIME, anchor="end", extra=' font-weight="600"')))
gr.append(f'<rect class="grow" style="--d:{t_grows + 0.9:.2f}s" x="{X(9) - 6:g}" y="44" width="{X(12) - X(9) + 6:g}" height="22" rx="5" fill="{LIME}"/>')
gr.append(txt(X(8.5), 60, "5–12", 14, G, extra=' font-weight="600"', cls="fade", d=t_grows + 1.6))
gr.append(g("up", t_ext - 0.3, bar(13, 14, 124, 22, "meet", label="") + txt(X(14) + 8, 140, "next range", 13, MUT, anchor="start", extra=' font-weight="600"')))
gr.append(g("fade", t_end, vline(12, 40, 150, LIME)))
gr.append(g("fade", t_over, dim_line(12, 13, 168, "a gap", CORAL, d=0)))
gr.append(g("fade", t_over, cross_mark(X(12.5), 196)))
gr.append(caption("The grown range reaches nothing new.", t_orig, y=262, color=LW, fs=14))
figs["Growth"] = "\n".join(gr)


# ---------- 13 to 15 The walk ----------
LANE9 = 196
YN = 66     # the live new range row


def lane_label(t):
    return (txt(24, LANE9 - 8, "left list", 13, MUT, anchor="start", cls="fade", d=t)
            + txt(352, LANE9 - 8, "right list", 13, MUT, anchor="end", cls="fade", d=t))


# 13: ranges before the new one
c = 13
t_keep = T(c, "Keep a left list")
ta = T(c, "Zero to two ends at two")
tb = T(c, "Three to four ends at four")
w13 = [axis(26, d=0.1)]
for k, (s, e) in enumerate(BLOCKS):
    w13.append(bar(s, e, 36, 18, cls="up", d=0.2 + 0.07 * k))
    if k < 2:
        w13.append(g("fade", [ta, tb][k] + 1.4, bar(s, e, 36, 18, "done")))
w13.append(txt(X(NEW[0]) - 8, YN + 14, "new", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t_keep))
w13.append(dropin(t_keep, bar(*NEW, YN, 18, "block")))
w13.append(g("fade", t_keep, lane_label(0) + f'<line x1="{X(5):g}" y1="32" x2="{X(5):g}" y2="104" stroke="{LIME}" stroke-width="1.5" stroke-dasharray="4 4"/>'))
w13.append(g("fade", t_keep, txt(X(5) + 5, 100, "start = 5", 13, LIME, anchor="start", extra=' font-weight="600"')))
# the scan marker steps through the first two ranges
w13.append(swap_el([outline(0, 2, 36, 18, LIME), outline(3, 4, 36, 18, LIME)], [ta - 0.2, tb - 0.2], keep_last=False, last_end=tb + 1.4))
w13.append(g("pop", ta + 0.5, bar(0, 2, LANE9, 22, "block", fs=13)))
w13.append(g("pop", tb + 0.5, bar(3, 4, LANE9, 22, "block", fs=13)))
w13.append(swap_text(180, 124, ["0–2: end 2 is before start 5", "3–4: end 4 is before start 5"], [ta, tb], fs=14, fill=LW))
w13.append(swap_text(180, 146, ["copy it to the left list", "copy it to the left list"], [ta + 0.4, tb + 0.4], fs=14, fill=LIME))
figs["WalkBefore"] = "\n".join(w13)

# 14: touched ranges are absorbed
c = 14
t_68 = T(c, "Six to eight ends at eight")
t_not = T(c, "So it touches")
t_stay = T(c, "The new range stays")
t_912 = T(c, "Nine to twelve starts at nine")
t_str = T(c, "The new range stretches")
w14 = [axis(26, d=0.1)]
for k, (s_, e_) in enumerate(BLOCKS):
    w14.append(bar(s_, e_, 36, 18, "done" if k < 2 else "meet", fs=12))
w14.append(lane_label(0))
w14.append(bar(0, 2, LANE9, 22, "block", fs=13) + bar(3, 4, LANE9, 22, "block", fs=13))
# the touched ranges dim when absorbed
w14.append(g("fade", t_not + 0.6, bar(6, 8, 36, 18, "done")))
w14.append(g("fade", t_str - 0.2, bar(9, 12, 36, 18, "done")))
w14.append(txt(X(NEW[0]) - 8, YN + 14, "new", 13, LIME, anchor="end", extra=' font-weight="600"'))
w14.append(bar(*NEW, YN, 18, "block", label=""))
w14.append(txt(X(7), YN + 14, "5–9", 12, G, extra=' font-weight="600"'))
w14[-1] = g("out", t_str + 0.6, w14[-1])
w14.append(f'<rect class="grow" style="--d:{t_str:.2f}s" x="{X(9) - 6:g}" y="{YN}" width="{X(12) - X(9) + 6:g}" height="18" rx="5" fill="{LIME}"/>')
w14.append(g("fade", t_str + 0.7, txt(X(8.5), YN + 14, "5–12", 12, G, extra=' font-weight="600"')))
w14.append(swap_el([outline(6, 8, 36, 18, LIME), outline(9, 12, 36, 18, LIME)], [t_68 - 0.2, t_912 - 0.2], keep_last=False, last_end=t_str - 0.1))
w14.append(swap_text(180, 124, ["6–8: not before 5, not after 9", "9–12: 9 is not after 9"], [t_68, t_912], fs=14, fill=LW))
w14.append(swap_text(180, 146, ["it touches: absorb", "touching counts: absorb"], [t_not, t_912 + 0.5], fs=14, fill=LIME))
w14.append(g("out", t_912 - 0.1, g("fade", t_stay, txt(180, 174, "end = the larger of 9 and 8 = 9", 13, MUT, extra=' font-weight="600"'))))
w14.append(g("fade", t_str, txt(180, 174, "end = the larger of 9 and 12 = 12", 13, LIME, extra=' font-weight="600"')))
figs["WalkTouch"] = "\n".join(w14)

# 15: ranges after it are copied, then the answer
c = 15
t_13 = T(c, "Thirteen to fourteen starts")
t_16 = T(c, "Sixteen to seventeen does")
t_join = T(c, "Now join the left list")
t_ans = T(c, "That is the answer")
w15 = [axis(26, d=0.1)]
for k, (s, e) in enumerate(BLOCKS):
    w15.append(bar(s, e, 36, 18, "done" if k < 4 else "meet", fs=12))
w15.append(g("fade", t_13 + 1.6, bar(13, 14, 36, 18, "done")))
w15.append(g("fade", t_16 + 1.2, bar(16, 17, 36, 18, "done")))
w15.append(lane_label(0))
w15.append(bar(0, 2, LANE9, 22, "block", fs=13) + bar(3, 4, LANE9, 22, "block", fs=13))
w15.append(bar(5, 12, YN, 18, "block", fs=12))
w15.append(txt(X(5) - 8, YN + 14, "new", 13, LIME, anchor="end", extra=' font-weight="600"'))
w15.append(swap_el([outline(13, 14, 36, 18, LIME), outline(16, 17, 36, 18, LIME)], [t_13 - 0.2, t_16 - 0.2], keep_last=False, last_end=t_16 + 1.2))
w15.append(g("pop", t_13 + 0.7, bar(13, 14, LANE9, 22, "block", fs=13)))
w15.append(g("pop", t_16 + 0.7, bar(16, 17, LANE9, 22, "block", fs=13)))
w15.append(swap_text(180, 124, ["13–14: start 13 is after end 12", "16–17: start 16 is after end 12"], [t_13, t_16], fs=14, fill=LW))
w15.append(swap_text(180, 146, ["copy it to the right list", "copy it to the right list"], [t_13 + 0.4, t_16 + 0.4], fs=14, fill=LIME))
# the new range drops into the answer lane between the two lists
w15.append(g("pop", t_join + 0.6, bar(5, 12, LANE9, 22, "block", fs=13)))
w15.append(g("fade", t_join, outline(5, 12, YN, 18, LIME)))
w15.append(g("fade", t_ans, code_txt(180, 252, "0–2, 3–4, 5–12, 13–14, 16–17", 14, LIME)))
w15.append(caption("Left, new, right: still sorted.", t_ans + 0.8, y=284, color=LW, fs=14))
figs["WalkAfter"] = "\n".join(w15)

# ---------- 16 A careful case: the smaller start and the larger end ----------


def X2(t):
    return 30 + 32 * t


c = 16
t_early = T(c, "If the new range starts earlier")
t_later = T(c, "If the touched range ends later")
t_inside = T(c, "If the new range sits inside")
cases = [(CAREFUL[0][0], CAREFUL[0][1], "new starts earlier, old ends later", t_early),
         (CAREFUL[1][0], CAREFUL[1][1], "new sits inside the old range", t_inside)]
cf = [axis(24, 0, 10, 1, xf=X2, d=0.1)]
for k, (old, new, lab, t) in enumerate(cases):
    y0 = 40 + k * 118
    res = (min(old[0], new[0]), max(old[1], new[1]))
    cf.append(g("fade", t - 0.3, f'<rect x="8" y="{y0 - 4}" width="344" height="108" rx="10" fill="{P}" opacity="0.7"/>' + txt(20, y0 + 12, lab, 13, LW, anchor="start", extra=' font-weight="600"')))
    cf.append(g("up", t, bar(*old, y0 + 20, 16, "meet", label=f"old {old[0]}–{old[1]}", xf=X2, fs=12)))
    cf.append(dropin(t + 0.5, bar(*new, y0 + 42, 16, "block", label=f"new {new[0]}–{new[1]}", xf=X2, fs=12)))
    tt = (t_later if k == 0 else t) + 0.4
    cf.append(g("pop", t + 1.0, bar(*res, y0 + 66, 16, "block", label=f"{res[0]}–{res[1]}", xf=X2, fs=12, stroke=LW)))
    smin = "new" if new[0] < old[0] else "old"
    emax = "old" if old[1] > new[1] else "new"
    cf.append(g("fade", t + 1.4, txt(20, y0 + 98, f"start = smaller of {new[0]}, {old[0]}  ({smin})", 12, LW, anchor="start", extra=' font-weight="600"')))
    cf.append(g("fade", (t_later if k == 0 else t + 1.8), txt(340, y0 + 98, f"end = larger of {new[1]}, {old[1]}  ({emax})", 12, LIME, anchor="end", extra=' font-weight="600"')))
figs["Careful"] = "\n".join(cf)

# ---------- 17 The code ----------
c = 17
t_lists = T(c, "Keep a left list")
t_left = T(c, "If a range ends before start")
t_right = T(c, "If it starts after end")
t_other = T(c, "Otherwise it touches")
t_ret = T(c, "Return left")
ins = source_lines("insert")
assert len(ins) == 12, ins
figs["Code"] = code_window([colorize(l) for l in ins], y0=4, lh=21, fs=14, d0=0.1,
                           steps=[(t_lists, [1, 2]), (t_left, [4, 5]), (t_right, [6, 7]), (t_other, [8, 9, 10]), (t_ret, [11])])

# ---------- 18 The cost ----------
c = 18
t_one = T(c, "The loop looks at each range")
t_gen = T(c, "Sorting first costs")
t_py = T(c, "Python's sort comes close")
t_mem = T(c, "The extra memory")
MAXV = 142877
rows = [("sort, then sweep (any sort)", 142877, "about 143,000", CORAL, t_gen),
        ("sort, then sweep (Python's sort)", 20027, "about 20,000", MUT, t_py),
        ("one pass, no sort", 10000, "10,000", LIME, t_one)]
cs = [txt(180, 26, "steps for n = 10,000 ranges", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
for k, (lab, v, vl, col, t) in enumerate(rows):
    y = 52 + k * 66
    w = max(3, round(328 * v / MAXV))
    cs.append(txt(16, y, lab, 13, MUT, anchor="start", cls="fade", d=t - 0.2))
    cs.append(f'<rect class="grow" style="--d:{t:.2f}s" x="16" y="{y + 8}" width="{w}" height="24" rx="5" fill="{col}"/>')
    if w < 220:
        cs.append(txt(16 + w + 8, y + 26, vl, 14, col, anchor="start", extra=' font-weight="600"', cls="fade", d=t + 0.7))
    else:
        cs.append(txt(344, y + 50, vl, 14, col, anchor="end", extra=' font-weight="600"', cls="fade", d=t + 0.7))
cs.append(txt(16, 258, "extra memory: the new list", 13, MUT, anchor="start", cls="fade", d=t_mem))
cs.append(caption("Bars drawn to scale.", t_mem + 0.9, y=284, color=MUT))
figs["Cost"] = "\n".join(cs)

# ---------- 19 Watch out: touching ranges must still merge ----------
c = 19
BB, BN = BUG_BLOCKS, BUG_NEW
bug = [tuple(b) for b in bug_touch([list(b) for b in BB], list(BN))]
good = [tuple(b) for b in insert([list(b) for b in BB], list(BN))]
assert bug == [(0, 5), (5, 8), (8, 11)] and good == [(0, 11)]
t_slip = T(c, "A common slip")
t_take = T(c, "Take zero to five")
t_both = T(c, "It touches both")
t_ans = T(c, "so the answer is one range")
t_copy = T(c, "The slip copies both")
bw = [axis(26, 0, 12, 1, xf=lambda t: 24 + 26 * t, d=0.1)]
XB = lambda t: 24 + 26 * t
bw.append(txt(24, 52, "list", 13, MUT, anchor="start", cls="fade", d=t_take))
bw.append(g("up", t_take, bar(0, 5, 58, 20, "meet", fs=13, xf=XB) + bar(8, 11, 58, 20, "meet", fs=13, xf=XB)))
bw.append(dropin(t_take + 0.8, bar(5, 8, 88, 20, "block", fs=13, xf=XB)))
bw.append(txt(XB(5) - 8, 102, "new", 13, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t_take + 0.8))
bw.append(g("pop", t_both, f'<circle cx="{XB(5):g}" cy="74" r="5" fill="{LIME}"/><circle cx="{XB(8):g}" cy="74" r="5" fill="{LIME}"/>'))
bw.append(txt(XB(5), 138, "they touch at 5 and at 8", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_both))
bw.append(txt(24, 166, "right answer", 13, MUT, anchor="start", cls="fade", d=t_ans))
bw.append(g("pop", t_ans, bar(0, 11, 172, 22, "block", fs=14, xf=XB)))
bw.append(txt(24, 218, "the slip", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_copy))
bw.append(g("pop", t_copy, "".join(bar(s, e, 224, 22, "bad", fs=13, xf=XB) for s, e in bug)))
bw.append(g("fade", t_copy + 0.5, txt(180, 276, "5 ≤ 5 and 8 ≥ 8 skip both ranges", 13, CORAL, extra=' font-weight="600"')))
figs["TouchingBug"] = "\n".join(bw)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
