"""Generate the lc-merge-intervals short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-merge-intervals/figures.py src/components/shorts/figures/lc-merge-intervals
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import bug_no_sort, bug_strict, checks_log, merge, trace, trace_brute  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-merge-intervals"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

EX = [(9, 11), (2, 5), (16, 18), (4, 8), (0, 3), (5, 7), (11, 13)]   # input order
SRT = sorted(EX)
ANS = [tuple(b) for b in merge(EX)]
assert ANS == [(0, 8), (9, 13), (16, 18)]
# the example must not reuse the pattern short's ranges or LeetCode's three examples
PATTERN = {(7, 10), (1, 4), (12, 14), (3, 6), (8, 9)}
OFFICIAL = {(1, 3), (2, 6), (8, 10), (15, 18), (1, 4), (4, 5), (4, 7)}
assert not (set(EX) & (PATTERN | OFFICIAL)), set(EX) & (PATTERN | OFFICIAL)
BRUTE = trace_brute(EX)
SWEEP = trace(EX)
SCANS = checks_log(EX)
assert len(BRUTE) == 4 and [len(s) for s in SCANS] == [6, 7, 6, 5, 3]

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


KW = {"def", "for", "in", "if", "else", "return", "and"}


def colorize(line):
    ind = (len(line) - len(line.lstrip(" "))) // 4
    spans = []
    for tok in re.split(r"(\b(?:def|for|in|if|else|return|and)\b)", line.strip()):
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


def bar(s, e, y, h=16, state="meet", label=None, xf=X, cls="", d=0.0, fs=12, stroke=None, dy=0):
    """A bar from s to e. The label goes inside when it fits, else on the left of it."""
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


def axis(y, lo=0, hi=18, step=2, xf=X, cls="fade", d=0.1):
    out = [f'<line x1="{xf(lo):g}" y1="{y}" x2="{xf(hi):g}" y2="{y}" stroke="{MUT}" stroke-width="1.5"/>']
    for t in range(lo, hi + 1, step):
        out.append(f'<line x1="{xf(t):g}" y1="{y - 3}" x2="{xf(t):g}" y2="{y + 3}" stroke="{MUT}" stroke-width="1.5"/>')
        out.append(txt(xf(t), y - 8, str(t), 12, MUT))
    return g(cls, d, "".join(out))


def vline(t, y0, y1, color=LIME, xf=X, w=2):
    return f'<line x1="{xf(t):g}" y1="{y0}" x2="{xf(t):g}" y2="{y1}" stroke="{color}" stroke-width="{w}" stroke-dasharray="4 4"/>'


def X3(t):
    return 24 + 30 * t


def LY(k, y0=34, pitch=22):
    return y0 + pitch * k


def check_mark(x, y, color=LIME):
    return f'<path d="M{x - 7:g} {y:g} l5 6 l10 -12" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'


def cross_mark(x, y, color=CORAL):
    return f'<path d="M{x - 6:g} {y - 6:g} l12 12 M{x + 6:g} {y - 6:g} l-12 12" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'


def row_ptr(y, color=LIME):
    return f'<path d="M3 {y - 6:g} l11 6 l-11 6 z" fill="{color}"/>'


figs = {}

# ---------- 1 Cover: the example and its answer ----------
cov = [axis(24, d=0.1)]
for k, (s, e) in enumerate(EX):
    cov.append(bar(s, e, 34 + 20 * k, 15, cls="up", d=0.3 + 0.1 * k))
cov.append(txt(180, 194, "↓ overlapping ranges joined", 13, MUT, cls="fade", d=1.5))
for k, (s, e) in enumerate(ANS):
    cov.append(bar(s, e, 204, 24, "block", fs=14, cls="pop", d=1.8 + 0.2 * k))
cov.append(caption("Seven ranges become three.", 2.6, y=262))
figs["Cover"] = "\n".join(cov)

# ---------- 2 The problem: overlapping ranges join into one ----------
c = 2
t_here = T(c, "Here are seven ranges")
t_ovl = T(c, "Two ranges overlap")
t_join = T(c, "Join each overlapping group")
GROUPS = [[4, 1, 3, 5], [0, 6]]          # input positions that end up in one block
pj = [axis(24, d=0.1)]
for k, (s, e) in enumerate(EX):
    pj.append(bar(s, e, 34 + 20 * k, 15, cls="up", d=t_here + 0.12 * k))
# an example pair lights up: positions 1 and 3 (two to five, four to eight)
pj.append(g("out", t_join - 0.1, g("fade", t_ovl + 0.2, bar(*EX[1], 34 + 20 * 1, 15, "block") + bar(*EX[3], 34 + 20 * 3, 15, "block"))))
for grp in GROUPS:
    pj.append(g("fade", t_join, "".join(bar(*EX[k], 34 + 20 * k, 15, "block") for k in grp)))
pj.append(g("fade", t_join + 0.2, txt(180, 194, "↓ one range per group", 13, MUT)))
for k, (s, e) in enumerate(ANS):
    pj.append(bar(s, e, 204, 24, "block", fs=14, cls="pop", d=t_join + 0.5 + 0.2 * k))
pj.append(caption("Overlapping ranges join into one.", t_join + 1.6, y=262))
figs["Join"] = "\n".join(pj)

# ---------- 3 Chain: overlap can chain ----------
c = 3
t_a = T(c, "Zero to three overlaps")
t_b = T(c, "Two to five overlaps")
t_all = T(c, "So all three join")
t_never = T(c, "never touches")
ch = [axis(26, 0, 10, 2, xf=X3, d=0.1)]
# lanes top to bottom: zero to three, four to eight, two to five (so the gap sits between neighbours)
ch.append(bar(0, 3, 44, 20, "meet", fs=14, xf=X3, cls="up", d=0.3))
ch.append(bar(2, 5, 112, 20, "meet", fs=14, xf=X3, cls="up", d=t_a + 0.2))
ch.append(bar(4, 8, 78, 20, "meet", fs=14, xf=X3, cls="up", d=t_b + 0.2))
ch.append(g("fade", t_a + 0.6, f'<rect x="{X3(2):g}" y="44" width="{X3(3) - X3(2):g}" height="88" rx="3" fill="{LIME}" fill-opacity="0.55"/>'))
ch.append(g("fade", t_b + 0.6, f'<rect x="{X3(4):g}" y="78" width="{X3(5) - X3(4):g}" height="54" rx="3" fill="{LIME}" fill-opacity="0.55"/>'))
ch.append(g("fade", t_never, f'<rect x="{X3(3):g}" y="44" width="{X3(4) - X3(3):g}" height="54" rx="3" fill="{CORAL}" fill-opacity="0.45"/>'
            + txt(X3(3.5), 158, "no overlap", 13, CORAL, extra=' font-weight="600"')))
ch.append(g("fade", t_all - 0.3, txt(180, 190, "↓ all three join", 14, MUT)))
ch.append(bar(0, 8, 200, 28, "block", fs=16, xf=X3, cls="pop", d=t_all + 0.3))
ch.append(caption("Overlap chains: one range can pull in more.", t_all + 1.4, y=268, fs=14))
figs["Chain"] = "\n".join(ch)

# ---------- 4 The rules ----------
c = 4
rt = [T(c, "There are up to"), T(c, "The ranges come in any order"), T(c, "And touching counts")]
rules = [("1 ≤ n ≤ 10,000", "every pair: about 50 million", CORAL, rt[0], rt[0] + 1.6),
         ("any order", "partners can be far apart", MUT, rt[1], rt[1] + 1.2),
         ("touching counts", "[2, 6] and [6, 9] join: [2, 9]", LIME, rt[2], rt[2] + 1.0)]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rules):
    y = 14 + k * 80
    rp.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="70" rx="10" fill="{P}"/>' + code_txt(24, y + 28, rule, 16, LW, anchor="start")))
    rp.append(g("fade", d2, txt(24, y + 54, "→ " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
figs["Rules"] = "\n".join(rp + [caption("We need far fewer than every pair.", rt[2] + 2.6, y=278, color=LW, fs=14)])

# ---------- 5 Think first: where is a range's partner ----------
c = 5


def X2(t):
    return 62 + 16 * t


PAIRS = [(a, b) for a in range(7) for b in range(a + 1, 7) if EX[a][0] <= EX[b][1] and EX[b][0] <= EX[a][1]]
assert PAIRS == [(0, 6), (1, 3), (1, 4), (1, 5), (3, 5)], PAIRS
t_look = T(c, "Look at the list")
t_only = T(c, "only join through")
t_any = T(c, "Partners can sit anywhere")
t_how = T(c, "So how can we find")
LY5 = lambda k: 34 + 26 * k
pt5 = [axis(24, xf=X2, d=0.1)]
for k, (s, e) in enumerate(EX):
    pt5.append(txt(14, LY5(k) + 13, str(k + 1), 13, MUT, anchor="middle", cls="fade", d=0.3 + 0.1 * k))
    pt5.append(bar(s, e, LY5(k), 18, xf=X2, cls="up", d=0.3 + 0.1 * k))
arc_t = {(1, 4): t_only, (1, 3): t_only + 0.9, (1, 5): t_any, (3, 5): t_any + 0.5, (0, 6): t_any + 1.0}
for (a, b), t in arc_t.items():
    ya, yb = LY5(a) + 9, LY5(b) + 9
    xo = 56 - 8 * (b - a)
    xo = max(xo, 22)
    col = LIME if (a, b) in [(1, 4), (1, 3)] else CORAL
    pt5.append(f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{X2(EX[a][0]) - 4:g} {ya} H{xo} V{yb} H{X2(EX[b][0]) - 4:g}" fill="none" stroke="{col}" stroke-width="2" stroke-dasharray="1" stroke-linecap="round"/>')
pt5.append(caption("Partners can sit anywhere in the list.", t_how, y=270, color=LW, fs=14))
figs["Partners"] = "\n".join(pt5)

# ---------- 6 Think first: overlap comes down to one start and one end ----------
c = 6
t_take = T(c, "Take two ranges")
t_before = T(c, "starts before the earlier")
t_right = T(c, "or right when")
t_later = T(c, "If it starts later")
t_dec = T(c, "So one start")


ov = [axis(26, 0, 10, 2, xf=X3, d=0.1)]
ov.append(g("up", t_take, bar(2, 5, 48, 22, "meet", "2–5", xf=X3, fs=14) + txt(X3(2) - 6, 64, "earlier", 14, LW, anchor="end", extra=' font-weight="600"')))
ov.append(g("fade", t_take + 0.6, vline(5, 40, 166, LIME, xf=X3) + txt(X3(5), 182, "the earlier one ends at 5", 13, LIME, extra=' font-weight="600"')))
variants = [((4, 7), LIME, "starts at 4: overlap", "block"), ((5, 8), LIME, "starts at 5: touching, still overlap", "block"), ((7, 10), CORAL, "starts at 7: a gap", "bad")]
vt = [t_before, t_right, t_later]
for k, ((s, e), col, lab, stt) in enumerate(variants):
    el = bar(s, e, 100, 22, stt, f"{s}–{e}", xf=X3, fs=14)
    mark = (check_mark(X3((s + e) / 2), 150, LIME) if col == LIME else cross_mark(X3((s + e) / 2), 150))
    el += mark + txt(180, 222, lab, 14, col, extra=' font-weight="600"')
    ov.append(g("fade", vt[k], el) if k == len(variants) - 1 else g("out", vt[k + 1] - 0.05, g("fade", vt[k], el)))
ov.append(g("pop", t_dec, f'<circle cx="{X3(5):g}" cy="59" r="9" fill="none" stroke="{LIME}" stroke-width="3"/>'))
ov.append(caption("One start against one end.", t_dec + 0.4, y=282, color=LW, fs=14))
figs["OverlapTest"] = "\n".join(ov)

# ---------- 8 The obvious way: merge any pair, then look again ----------
c = 8
t_find = T(c, "Find any two")
t_again = T(c, "Then look again")
mt = [T(c, "Nine to eleven and eleven"), T(c, "Then two to five and four"), T(c, "The new two to eight"), T(c, "Last five to seven")]
t_left = T(c, "Three ranges are left")
rm = [axis(24, d=0.1)]
ids = list(range(7))
LYB = lambda k: 34 + 22 * k
events = {k: [] for k in range(7)}            # lane -> [(time, new range or None)]
for m, (i, j, a, b, mgd, after) in enumerate(BRUTE):
    li, lj = ids[i], ids[j]
    t = mt[m]
    rm.append(g("out", t + 1.5, g("fade", t, bar(*a, LYB(li), 16, "block") + bar(*b, LYB(lj), 16, "block"))))
    events[lj].append((t + 1.4, None))
    events[li].append((t + 1.4, mgd))
    del ids[j]
for lane in range(7):
    first = events[lane][0][0] if events[lane] else None
    orig = bar(*EX[lane], LYB(lane), 16, cls="up", d=0.3 + 0.1 * lane)
    rm.append(g("out", first, orig) if first is not None else orig)
    for n, (t0, rng) in enumerate(events[lane]):
        if rng is None:
            continue
        nxt = events[lane][n + 1][0] if n + 1 < len(events[lane]) else None
        el = g("pop", t0, bar(*rng, LYB(lane), 16, "block"))
        rm.append(g("out", nxt, el) if nxt is not None else el)
counts = [7, 6, 5, 4, 3]
ct = [t_find] + [mt[m] + 1.4 for m in range(4)]
rm.append(txt(16, 226, "ranges left:", 14, MUT, anchor="start", cls="fade", d=t_find))
rm.append(swap_text(128, 226, [str(n) for n in counts], ct, fs=18, fill=LW, final_fill=LIME, anchor="start"))
rm.append(g("fade", t_again, txt(180, 250, "look again after every merge", 13, CORAL, extra=' font-weight="600"')))
rm.append(caption("Four merges. Five scans.", t_left, y=282))
figs["RepeatMerge"] = "\n".join(rm)

# ---------- 9 The cost: every merge restarts the scan ----------
c = 9
t_after = T(c, "Every merge restarts")
t_eight = T(c, "eight of twenty seven")
t_many = T(c, "For ten thousand")
CW, CHH, CX0 = 26, 20, 78
cs = []
seen = set()
tt = t_after + 0.2
step_t = (t_eight - 0.2 - tt) / 27
n_checks = 0
for si, scan in enumerate(SCANS):
    y = 24 + si * 30
    cs.append(txt(16, y + 15, f"scan {si + 1}", 13, MUT, anchor="start", cls="fade", d=0.2))
    for ci, (a, b, hit) in enumerate(scan):
        rep = (a, b) in seen
        seen.add((a, b))
        x = CX0 + ci * (CW + 3)
        fill = LIME if hit else (CORAL if rep else LW)
        cs.append(f'<rect class="pop" style="--d:{tt + step_t * n_checks:.2f}s" x="{x}" y="{y}" width="{CW}" height="{CHH}" rx="5" fill="{fill}"/>')
        n_checks += 1
    cs.append(txt(344, y + 15, str(len(scan)), 14, LW, anchor="end", extra=' font-weight="600"', cls="fade", d=tt + step_t * n_checks))
assert n_checks == 27 and len(seen) == 19
key_y = 24 + 5 * 30 + 6
cs.append(g("fade", t_eight, f'<rect x="16" y="{key_y}" width="14" height="14" rx="3" fill="{CORAL}"/>' + txt(36, key_y + 12, "a pair checked before", 13, CORAL, anchor="start", extra=' font-weight="600"')
            + f'<rect x="206" y="{key_y}" width="14" height="14" rx="3" fill="{LIME}"/>' + txt(226, key_y + 12, "overlap found", 13, LIME, anchor="start", extra=' font-weight="600"')))
cs.append(g("fade", t_eight, code_txt(180, key_y + 42, "27 checks, 19 different pairs", 16, LW)))
cs.append(g("pop", t_many, code_txt(180, key_y + 72, "n = 10,000: 50,000,000 per scan", 15, CORAL)))
figs["RescanCost"] = "\n".join(cs)

# ---------- 10 The key idea: line them up by start ----------
c = 10
t_sort = T(c, "Sort the ranges")
t_next = T(c, "Now a range can only")
rank = {rng: r for r, rng in enumerate(SRT)}
ki = [axis(24, d=0.1)]
for k, (s, e) in enumerate(EX):
    ny = 34 + 22 * rank[(s, e)]
    oy = 34 + 22 * k
    ki.append(g("fade", 0.3 + 0.08 * k, walk(bar(s, e, ny, 16), [(t_sort + 0.1 * rank[(s, e)], 0, oy - ny)])))
starts = " ".join(str(s) for s, e in SRT)
ki.append(g("fade", t_sort + 1.4, txt(180, 214, "starts, top to bottom:", 13, MUT) + code_txt(180, 238, starts, 17, LIME)))
ki.append(caption("Starts always go up. Partners sit side by side.", t_next + 0.5, y=274, color=LW, fs=14))
figs["KeyIdea"] = "\n".join(ki)

# ---------- 11 Why it works: a gap is final ----------
c = 11
t_blk = T(c, "This block ends at eight")
t_gap = T(c, "next range starts at nine")
t_past = T(c, "starts past eight too")
t_back = T(c, "Nothing can reach back")
gf = [axis(26, d=0.1)]
gf.append(g("up", 0.4, bar(0, 8, 44, 22, "block", "block 0–8", fs=14)))
gf.append(g("fade", t_blk, vline(8, 40, 214, CORAL) + txt(X(8), 232, "ends at 8", 13, CORAL, extra=' font-weight="600"')))
later = [(9, 11), (11, 13), (16, 18)]
t_order = T(c, "Ranges are in start order")
for k, (s, e) in enumerate(later):
    gf.append(bar(s, e, 86 + 28 * k, 18, "meet", cls="up", d=t_order + 0.4 * k))
    ring = f'<rect x="{X(s) - 3:g}" y="{83 + 28 * k}" width="{X(e) - X(s) + 6:g}" height="24" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
    gf.append(g("pop", t_gap if k == 0 else t_past + 0.2 * (k - 1), ring))
for k, (s, e) in enumerate(later):
    gf.append(g("fade", t_past + 0.5, f'<path d="M{X(s) - (46 if s >= 15 else 4):g} {95 + 28 * k:g} H{X(8) + 6:g}" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="3 4"/>'))
    gf.append(g("pop", t_back + 0.2 * k, cross_mark(X(8) + 2, 95 + 28 * k)))
gf.append(g("fade", t_back, txt(X(8) - 6, 168, "can't reach back", 13, CORAL, anchor="end", extra=' font-weight="600"')))
gf.append(caption("A gap that starts is a gap that stays.", t_back + 1.2, y=274, fs=14))
figs["GapFinal"] = "\n".join(gf)


# ---------- 12 and 13: the sweep walk ----------
def sweep_walk(card, first, last, phrases, status, ends, done_blocks, final_caption, cap_phrase):
    """Lanes first..last (sorted order) are processed; earlier ones are drawn done. Blocks live on the bottom row."""
    ts = [T(card, p) for p in phrases]
    steps = SWEEP[first:last + 1]
    wk = [axis(24, d=0.1)]
    for k, (s_, e_) in enumerate(SRT):
        wk.append(bar(s_, e_, LY(k), 16, "done" if k < first else "meet", cls="fade", d=0.2))
    ring = lambda k: f'<rect x="20" y="{LY(k) - 3}" width="332" height="22" rx="6" fill="none" stroke="{LIME}" stroke-width="2"/>'
    for n, k in enumerate(range(first, last + 1)):
        el = g("fade", ts[n] - 0.1, ring(k))
        if n + 1 < len(ts):
            el = g("out", ts[n + 1] - 0.05, el)
            wk.append(g("fade", ts[n + 1] - 0.1, bar(*SRT[k], LY(k), 16, "done")))
        wk.append(el)
    # the pointer walks down the lanes, one hop per step
    wk.append(g("fade", ts[0] - 0.4, walk(row_ptr(LY(last) + 8), [(ts[n] - 0.4, 0, -22) for n in range(1, len(ts))])))
    # the block row: a new block pops, a stretched block swaps to its longer bar
    BY = 206
    for (s_, e_) in done_blocks:
        wk.append(bar(s_, e_, BY, 22, "block", fs=14, cls="fade", d=0.3))
    for n, (s_, e_, act, blocks) in enumerate(steps):
        if act == "keep":
            continue
        el = bar(*blocks[-1], BY, 22, "block", fs=14)
        node = g("pop" if act == "new" else "fade", ts[n] + 0.25, el)
        nxt = next((m for m in range(n + 1, len(steps)) if steps[m][2] == "stretch"), None)
        if nxt is not None:
            assert steps[n + 1][2] == "stretch" or act == "stretch"
            node = g("out", ts[nxt] + 0.2, node)
        wk.append(node)
    # the end each range is compared with
    pairs = [(vline(t_end, 28, 190, LIME), ts[n] - 0.1) for n, t_end in enumerate(ends) if t_end is not None]
    wk.append(swap_el([p[0] for p in pairs], [p[1] for p in pairs], keep_last=True))
    wk.append(swap_text(180, 252, status, [t - 0.05 for t in ts], fs=15, fill=LW, final_fill=LIME))
    wk.append(caption(final_caption, T(card, cap_phrase) + 0.3, y=284))
    return "\n".join(wk)


figs["WalkGrow"] = sweep_walk(
    12, 0, 3,
    ["Zero to three starts", "Two to five starts", "Four to eight starts", "Five to seven is inside"],
    ["0–3: start a block", "2 ≤ 3: stretch to 5", "4 ≤ 5: stretch to 8", "5 ≤ 8: inside, end stays 8"],
    [None, 3, 5, 8], [], "The block reaches 0–8.", "the end stays at eight")
figs["WalkGap"] = sweep_walk(
    13, 4, 6,
    ["Nine to eleven starts", "Eleven to thirteen starts", "Sixteen to eighteen starts"],
    ["9 > 8: gap, new block", "11 ≤ 11: touching, stretch to 13", "16 > 13: gap, new block"],
    [8, 11, 13], [(0, 8)], "Three blocks, one pass.", "starts a third block")

# ---------- 14 The code ----------
c = 14
body = source_lines("merge")
shown = [colorize(l) for l in body]
assert ["    " * ind + "".join(t for t, _ in parts) for ind, parts in shown] == body
t_sorted = T(c, "Sort the ranges")
t_list = T(c, "The list out")
t_ask = T(c, "For each range")
t_stretch = T(c, "stretch that end")
t_not = T(c, "If not")
figs["Code"] = code_window(shown, y0=10, lh=22, steps=[
    (t_sorted, [2]), (t_list, [1]), (t_ask, [3]), (t_stretch, [4]), (t_not, [5, 6])])

# ---------- 15 The cost ----------
c = 15
t_big = T(c, "One scan of the obvious")
figs["Cost"] = "\n".join([
    txt(180, 28, "steps for n = 10,000 ranges", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 64, "one scan of every pair", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="72" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 118, "about 50,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_big),
    txt(16, 156, "sort, then one pass", 13, MUT, anchor="start", cls="fade", d=T(c, "For ten thousand ranges")),
    f'<rect class="grow" style="--d:{T(c, "For ten thousand ranges") + 0.2:.2f}s" x="16" y="164" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 182, "about 133,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=T(c, "For ten thousand ranges") + 0.6),
    txt(16, 226, "extra space: the list of blocks", 13, MUT, anchor="start", cls="fade", d=t_big + 0.6),
    caption("Bars drawn to scale.", t_big + 1.2, y=276, color=MUT),
])

# ---------- 16 Watch out: skip the sort ----------
c = 16
NS = [(5, 9), (2, 5)]
assert bug_no_sort([list(r) for r in NS]) == [[5, 9]] and merge(NS) == [[2, 9]]
t_try = T(c, "Try five to nine")
t_joins = T(c, "starts before nine")
t_small = T(c, "its end is smaller")
t_lost = T(c, "is lost")
t_right = T(c, "The right answer")
ns = [axis(26, 0, 10, 2, xf=X3, d=0.1)]
ns.append(g("up", t_try, bar(5, 9, 44, 20, "meet", "5–9", xf=X3, fs=14) + txt(X3(5) - 6, 59, "first", 13, LW, anchor="end", extra=' font-weight="600"')))
ns.append(g("up", t_try + 0.6, bar(2, 5, 72, 20, "meet", "2–5", xf=X3, fs=14) + txt(X3(2) - 6, 87, "second", 13, LW, anchor="end", extra=' font-weight="600"')))
ns.append(g("fade", t_joins, txt(180, 114, "2 ≤ 9, so it joins the block", 13, LW, extra=' font-weight="600"')))
ns.append(txt(16, 152, "no sort:", 14, CORAL, anchor="start", cls="fade", d=t_small, extra=' font-weight="600"'))
ns.append(g("pop", t_small, bar(5, 9, 160, 22, "bad", "5–9", xf=X3, fs=14)))
ns.append(g("fade", t_lost, f'<rect x="{X3(2):g}" y="160" width="{X3(5) - X3(2):g}" height="22" rx="5" fill="none" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 4"/>' + txt((X3(2) + X3(5)) / 2, 198, "lost", 13, CORAL, extra=' font-weight="600"')))
ns.append(txt(16, 232, "sorted:", 14, LIME, anchor="start", cls="fade", d=t_right, extra=' font-weight="600"'))
ns.append(g("pop", t_right + 0.2, bar(2, 9, 240, 22, "block", "2–9", xf=X3, fs=14)))
ns.append(caption("Sort first. Always.", t_right + 1.3, y=288, fs=14))
figs["NoSort"] = "\n".join(ns)

# ---------- 17 Watch out: strictly less than ----------
c = 17
ST = [(2, 6), (6, 9)]
assert bug_strict([list(r) for r in ST]) == [[2, 6], [6, 9]] and merge(ST) == [[2, 9]]
t_touch = T(c, "They touch at six")
t_strict = T(c, "With less than")
t_right = T(c, "The answer must be")
sx = [axis(26, 0, 10, 2, xf=X3, d=0.1)]
sx.append(g("up", 0.4, bar(2, 6, 44, 20, "meet", "2–6", xf=X3, fs=14)))
sx.append(g("up", 0.7, bar(6, 9, 72, 20, "meet", "6–9", xf=X3, fs=14)))
sx.append(g("fade", t_touch, vline(6, 40, 98, LIME, xf=X3) + g("pop", t_touch + 0.2, f'<circle cx="{X3(6):g}" cy="58" r="9" fill="none" stroke="{LIME}" stroke-width="3"/>')))
sx.append(g("fade", t_strict, code_txt(180, 134, "6 < 6 ?  no", 16, CORAL) + bar(2, 6, 150, 20, "bad", "2–6", xf=X3, fs=14) + bar(6, 9, 150, 20, "bad", "6–9", xf=X3, fs=14) + txt(180, 192, "two blocks: wrong", 13, CORAL, extra=' font-weight="600"')))
sx.append(g("fade", t_right, code_txt(180, 222, "6 ≤ 6 ?  yes", 16, LIME)))
sx.append(g("pop", t_right + 0.3, bar(2, 9, 236, 22, "block", "2–9", xf=X3, fs=14)))
sx.append(caption("Use at or before: less than or equal.", t_right + 1.3, y=288, fs=14))
figs["Strict"] = "\n".join(sx)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
