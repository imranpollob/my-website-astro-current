"""Generate the lc-palindromic-substrings short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-palindromic-substrings/figures.py src/components/shorts/figures/lc-palindromic-substrings
Walk timings come from the narration's word timings (public/shorts/lc-palindromic-substrings/audio/manifest.json).
"""
import inspect, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import brute_comparisons, brute_trace, expand_steps, expand_trace, middle_counts, table_trace  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

S = "peeper"
N = len(S)

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-palindromic-substrings", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []
MISSING = []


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
    if MAN:
        MISSING.append((title, word, n))
        print("WARNING: no narration timing for", (title, word, n), file=sys.stderr)
    return default


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


CW, GAP = 40, 6
STEP = CW + GAP


def x0_for(n, w=CW, gap=GAP):
    return (360 - (n * w + (n - 1) * gap)) / 2


def cxn(i, n, w=CW, gap=GAP):
    return x0_for(n, w, gap) + i * (w + gap) + w / 2


def row(y, vals, states=None, w=CW, gap=GAP, h=40, fs=18, x0=None):
    states = states or ["on"] * len(vals)
    x0 = x0_for(len(vals), w, gap) if x0 is None else x0
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def code_window(lines, y0=6, lh=18, fs=13, d0=0.2, under=(), gaps=None):
    """lines: list of (indent_level, [(text, color), ...]). gaps: line index -> extra pixels above it."""
    gaps = gaps or {}
    ys, extra = [], 0
    for i in range(len(lines)):
        extra += gaps.get(i, 0)
        ys.append(y0 + 34 + i * lh + extra)
    h = ys[-1] + 14 - y0
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += under(ys) if callable(under) else list(under)
    for i, (ind, parts) in enumerate(lines):
        width = sum(len(t) for t, _ in parts) * 7.8 + 22 + 16 * ind
        assert width <= 346, (i, width)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.07 * i:.2f}s" x="{22 + 16 * ind}" y="{ys[i]}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out), ys


def walk(inner, hops):
    """Wrap inner so it starts sum(dx) away and steps into place. hops: (delay, dx) in time order."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, code=True, fills=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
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


def arrow_h(x1, x2, y, d, color=LIME):
    head = "m-8 -7 l8 7 l-8 7" if x2 > x1 else "m8 -7 l-8 7 l8 7"
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y} H{x2:g} {head}" fill="none" '
            f'stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


def arrow_down(x, y1, y2, d, color=MUT):
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x:g} {y1} V{y2} m-7 -8 l7 8 l7 -8" fill="none" '
            f'stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')


def arc(a, b, top, y, d, color=LIME, badge=True):
    """Mirror arc from x=a to x=b over cells whose top is y; peak at `top`."""
    out = [f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{a:g} {y - 6} V{top + 10} Q{a:g} {top} {a + 10:g} {top} H{b - 10:g} Q{b:g} {top} {b:g} {top + 10} V{y - 6}" '
           f'fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>']
    if badge:
        m = (a + b) / 2
        out.append(f'<g class="pop" style="--d:{d + 0.35:.2f}s"><rect x="{m - 10:g}" y="{top - 10}" width="20" height="20" rx="5" fill="{G}"/>'
                   f'<text x="{m:g}" y="{top + 6}" text-anchor="middle" font-size="16" font-weight="600" fill="{color}">=</text></g>')
    return "\n".join(out)


def bar(x, y, w, h, color, d, label=None):
    return f'<rect class="grow" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w:g}" height="{h}" rx="{min(5, w / 2):g}" fill="{color}"/>'


def check_chip(x, y, ok, d, fs=18):
    sym, col = ("✓", LIME) if ok else ("✗", CORAL)
    return f'<text class="pop" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{col}">{sym}</text>'


import math


def arrow_line(x1, y1, x2, y2, d, color=LW, w=2.5):
    ang = math.atan2(y2 - y1, x2 - x1)
    h1 = (x2 - 9 * math.cos(ang - 0.45), y2 - 9 * math.sin(ang - 0.45))
    h2 = (x2 - 9 * math.cos(ang + 0.45), y2 - 9 * math.sin(ang + 0.45))
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f} M{h1[0]:.1f} {h1[1]:.1f} L{x2:.1f} {y2:.1f} L{h2[0]:.1f} {h2[1]:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def fail_chip(x, y, w, h, v, fs=13, cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{P}" stroke="{CORAL}" stroke-width="1.5"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{CORAL}">{esc(str(v))}</text></g>')


def travel(inner, hops):
    """inner is drawn at its FINAL place. hops: (delay, dx) in time order, dx = (place before the hop) - (place after it)."""
    return walk(inner, hops)


def outg(inner, t):
    return f'<g class="out" style="--d:{t:.2f}s">{inner}</g>'


def divider(y):
    return f'<line x1="40" y1="{y}" x2="320" y2="{y}" stroke="{MID}" stroke-width="2" stroke-dasharray="5 5"/>'


def bracket(x1, x2, y, color, d, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y} v8 H{x2:g} v-8" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
figs = {}

# ---------- numbers every card quotes: all checked against the solution ----------
WORST = brute_comparisons(1000)
assert WORST == 83_458_250
CELLS = 1000 * 1001 // 2
assert CELLS == 500_500
assert expand_steps("a" * 1000) == CELLS
BT = brute_trace(S)
assert len(BT) == 21 and sum(ok for _, _, ok in BT) == 9
TT = table_trace(S)
OKT = {(i, j): ok for i, j, ok in TT}
YES = {(i, j) for (i, j), ok in OKT.items() if ok}
assert YES == {(0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (1, 2), (2, 4), (0, 3)}
MC = middle_counts(S)
assert MC == [1, 0, 1, 2, 1, 0, 2, 0, 1, 0, 1] and sum(MC) == 9
assert expand_trace(S, 1, 2) == [(1, 2, True), (0, 3, True)]
assert expand_trace(S, 3, 3) == [(3, 3, True), (2, 4, True), (1, 5, False)]

# ---------- Cover: the string and its nine stretches ----------
cv = [txt(180, 28, "the string", 13, MUT, cls="fade", d=0.1),
      f'<g class="up" style="--d:.2s">{row(38, S, h=46, fs=22)}</g>',
      txt(180, 118, "6 single letters", 13, MUT, cls="fade", d=0.8),
      f'<g class="up" style="--d:1s">{row(126, list(S), ["hit"] * 6, w=34, gap=6, h=30, fs=15)}</g>',
      txt(180, 190, "3 longer stretches", 13, MUT, cls="fade", d=1.4)]
xl = (360 - (48 + 58 + 68 + 28)) / 2
for k, (w_, v) in enumerate([(48, "ee"), (58, "epe"), (68, "peep")]):
    cv.append(cell(xl, 196, w_, 28, v, "hit", 15, cls="up", d=1.6 + 0.2 * k))
    xl += w_ + 14
cv.append(f'<text class="pop code" style="--d:2.3s" x="128" y="280" text-anchor="middle" font-size="50" font-weight="600" fill="{LIME}">9</text>')
cv.append(txt(166, 264, "palindromic", 17, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=2.5))
cv.append(txt(166, 286, "stretches", 17, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=2.5))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: palindrome, substring, a few that qualify ----------
T1 = "Count every stretch that reads the same both ways."
t1 = dict(pal=at(T1, "palindrome", default=3.0), sub=at(T1, "substring", default=9.0), p=at(T1, "p", default=13.0),
          ee=at(T1, "ee", default=15.5), epe=at(T1, "epe", default=17.0), peep=at(T1, "peep", default=18.5), cnt=at(T1, "Count", 2, default=21.0))
RY1 = 70
pr = [swap_text(180, 28, ["a string", "palindrome: reads the same both ways", "substring: an unbroken run of letters"],
                [0.1, t1["pal"], t1["sub"]], fs=14, fills=[MUT, LW, LW], code=False),
      f'<g class="up" style="--d:.2s">{row(RY1, S, h=44, fs=20)}</g>']
pr.append(outg(bracket(cxn(1, N) - 20, cxn(3, N) + 20, RY1 + 52, LW, t1["sub"] + 0.3), t1["p"] - 0.05))
seq1 = [("p", [0], t1["p"]), ("ee", [1, 2], t1["ee"]), ("epe", [2, 3, 4], t1["epe"]), ("peep", [0, 1, 2, 3], t1["peep"])]
for k, (nm, idx, t) in enumerate(seq1):
    parts = [cell(x0_for(N) + i * STEP, RY1, CW, 44, S[i], "hit", 20, cls="fade", d=t) for i in idx]
    if len(idx) > 1:
        parts.append(arc(cxn(idx[0], N), cxn(idx[-1], N), RY1 - 24 - 2 * (len(idx) - 2), RY1, t + 0.2, badge=False))
    g_ = "\n".join(parts)
    pr.append(outg(g_, seq1[k + 1][2] - 0.05) if k < len(seq1) - 1 else g_)
pr.append(txt(180, 150, "palindromic stretches", 13, MUT, cls="fade", d=t1["p"] - 0.3))
xc = (360 - (30 + 40 + 52 + 64 + 3 * 14)) / 2
for nm, w_, t in [("p", 30, t1["p"]), ("ee", 40, t1["ee"]), ("epe", 52, t1["epe"]), ("peep", 64, t1["peep"])]:
    pr.append(cell(xc, 160, w_, 34, nm, "hit", 15, cls="pop", d=t))
    xc += w_ + 14
pr.append(txt(180, 226, "and more to find", 13, MUT, cls="fade", d=t1["peep"] + 0.8))
pr.append(caption("Count every one, not just the longest.", t1["cnt"], y=290))
figs["TheProblem"] = "\n".join(pr)

# ---------- The problem 2: a stretch counts once per place ----------
T2 = "A stretch counts once for each place it sits."
t2 = dict(p1=at(T2, "p", 1, default=4.0), p2=at(T2, "p", 2, default=7.0), two=at(T2, "two", 1, default=10.0),
          r1=at(T2, "four", 2, default=14.0), r2=at(T2, "three", default=16.0), r3=at(T2, "two", 2, default=17.5),
          r4=at(T2, "one", default=19.0), ten=at(T2, "Ten", default=21.0))
pl2 = [f'<g class="up" style="--d:.2s">{row(20, S, h=38, fs=18)}</g>',
       cell(x0_for(N), 20, CW, 38, "p", "hit", 18, cls="pop", d=t2["p1"]),
       cell(x0_for(N) + 3 * STEP, 20, CW, 38, "p", "hit", 18, cls="pop", d=t2["p2"]),
       txt(180, 82, "same letter, two places: two stretches", 13, LIME, extra=' font-weight="600"', cls="fade", d=t2["two"] - 0.4),
       divider(100),
       txt(180, 122, "a row of four z letters", 13, MUT, cls="fade", d=t2["r1"] - 1.2)]
for L, t in [(1, t2["r1"]), (2, t2["r2"]), (3, t2["r3"]), (4, t2["r4"])]:
    y = 134 + (L - 1) * 34
    w_ = 18 + 8 * L
    pl2.append(f'<g class="up" style="--d:{t:.2f}s">')
    pl2.append(txt(24, y + 18, f"length {L}", 13, MUT, anchor="start"))
    for c in range(5 - L):
        pl2.append(cell(100 + c * (w_ + 8), y, w_, 26, "z" * L, "hit", 14))
    pl2.append(f'<text x="336" y="{y + 20}" text-anchor="end" class="code" font-size="18" font-weight="600" fill="{LW}">{5 - L}</text>')
    pl2.append("</g>")
pl2.append(caption("4 + 3 + 2 + 1 = 10", t2["ten"], y=290))
figs["SamePlace"] = "\n".join(pl2)

# ---------- The rules ----------
T3 = "Up to a thousand letters."
rules = [("lowercase letters, never empty", "so there is no empty case to handle", 0.3),
         ("every single letter counts", "so the answer is at least the length", at(T3, "Every", default=5.0)),
         ("up to 1,000 letters, all equal", "every one of 500,500 stretches counts", at(T3, "thousand", 2, default=9.0))]
ru = []
for k, (a_, b_, d) in enumerate(rules):
    y = 14 + k * 84
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 30}" font-size="16" font-weight="600" fill="{LW}">{esc(a_)}</text>'
              f'<text x="24" y="{y + 54}" font-size="14" fill="{LIME}">→ {esc(b_)}</text></g>')
ru.append(caption("The answer can reach 500,500.", at(T3, "reach", default=16.0), y=286, color=LIME))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: peel the ends of racecar ----------
T4 = "What is left when you peel off the ends?"
t4 = dict(match=at(T4, "match", default=4.0), peel1=at(T4, "Peel", 2, default=6.0), aceca=at(T4, "aceca", default=7.0),
          again=at(T4, "again", default=11.0), cec=at(T4, "cec", default=12.0), just=at(T4, "just", default=14.0))
RC = "racecar"
X4 = x0_for(7, 38, 6)
pe = [f'<g class="up" style="--d:.2s">{row(28, RC, ["on"] * 7, w=38, gap=6, h=38, fs=18)}</g>']
for i in (0, 6):
    pe.append(cell(X4 + i * 44, 28, 38, 38, RC[i], "hit", 18, cls="fade", d=t4["match"]))
pe.append(arc(X4 + 19, X4 + 6 * 44 + 19, 8, 28, t4["match"] + 0.2, badge=False))
for k, (t, tw) in enumerate([(t4["aceca"], t4["peel1"]), (t4["cec"], t4["again"]), (t4["just"] + 0.2, t4["just"] - 0.4)], start=1):
    y = 28 + 60 * k
    pe.append(arrow_down(180, y - 20, y - 4, tw))
    pe.append(txt(196, y - 8, "peel the ends" if k == 1 else ("peel again" if k == 2 else "peel again"), 13, MUT, anchor="start", cls="fade", d=tw + 0.1))
    cells_ = []
    for c in range(7):
        inside = k <= c <= 6 - k
        cells_.append(cell(X4 + c * 44, y, 38, 38, RC[c], "hit" if inside else "off", 18))
    pe.append(f'<g class="up" style="--d:{t:.2f}s">' + "\n".join(cells_) + "</g>")
pe.append(caption("Every palindrome hides a smaller one.", t4["just"] + 1.8, y=290))
figs["PeelInside"] = "\n".join(pe)

# ---------- The obvious way 1: check one stretch from both ends ----------
T6 = "Check one stretch from both ends."
t6 = dict(marker=at(T6, "marker", default=1.5), m1=at(T6, "match", 1, default=4.0), inward=at(T6, "inward", default=5.5),
          passes=at(T6, "passes", default=11.0), eepe=at(T6, "eepe", default=12.5), m3=at(T6, "match", 3, default=14.5),
          meets=at(T6, "meets", default=17.0), fails=at(T6, "fails", default=19.5))
CWK = 40
XK = x0_for(4, CWK, GAP)


def stretch_block(y, word, c0, hop_t, first_t, second_t, ok_second, appear, final_t, name):
    """A four-letter stretch with a left and a right marker that hop inward once."""
    out = []
    out.append(f'<g class="up" style="--d:{appear:.2f}s">{row(y, word, ["on"] * 4, w=CWK, gap=GAP, h=40, fs=20, x0=XK)}</g>')
    xs = lambda i: XK + i * STEP + CWK / 2
    # markers are drawn at their final place (inner column) and hop in from the ends
    out.append(travel(f'<g class="pop" style="--d:{appear + 0.3:.2f}s">{ptr_down(xs(1), y - 6, "left")}</g>', [(hop_t - 0.2, -STEP)]))
    out.append(travel(f'<g class="pop" style="--d:{appear + 0.3:.2f}s">{ptr_up(xs(2), y + 46, "right")}</g>', [(hop_t - 0.2, STEP)]))
    for i in (0, 3):
        out.append(cell(XK + i * STEP, y, CWK, 40, word[i], "hit", 20, cls="fade", d=first_t))
    if ok_second:
        for i in (1, 2):
            out.append(cell(XK + i * STEP, y, CWK, 40, word[i], "hit", 20, cls="fade", d=second_t))
    else:
        out.append(f'<g class="fade" style="--d:{second_t:.2f}s"><g class="shake" style="--d:{second_t:.2f}s">'
                   f'{cell(XK + STEP, y, CWK, 40, word[1], "bad", 20)}{cell(XK + 2 * STEP, y, CWK, 40, word[2], "bad", 20)}</g></g>')
    sx = 316
    sym = "✓" if ok_second else "✗"
    out.append(swap_text(sx, y + 26, [f"{word[0]} = {word[3]} ✓", f"{word[1]} {'=' if ok_second else '≠'} {word[2]} {sym}", ("passes ✓" if ok_second else "fails ✗")],
                         [first_t, second_t, final_t], fs=14, fills=[LIME, LIME if ok_second else CORAL, LIME if ok_second else CORAL], code=False))
    return out


# peep passes: the inner pair is e, e (matches); eepe fails: inner pair is e, p
ck = []
ck += stretch_block(44, "peep", 0, t6["inward"], t6["m1"], t6["inward"] + 0.6, True, t6["marker"], t6["passes"], "peep")
ck.append(divider(150))
ck += stretch_block(186, "eepe", 0, t6["meets"] - 0.3, t6["m3"], t6["meets"], False, t6["eepe"], t6["fails"], "eepe")
figs["CheckStretch"] = "\n".join(ck)

# ---------- The obvious way 2: try every stretch, keep a count ----------
T7 = "Try every stretch, and keep a count."
t7 = dict(twenty=at(T7, "twenty", default=4.0), test=at(T7, "Test", default=6.5), six=at(T7, "Six", default=12.0), nine=at(T7, "nine", default=22.0))
CWC, CHC, PX, PY = 52, 26, 56, 30
X7 = (360 - (6 * PX - 4)) / 2
te = [txt(180, 18, "21 stretches: a row for each start", 13, MUT, cls="fade", d=0.1)]
pace = (t7["nine"] - 0.6 - t7["test"]) / 21
count, order = 0, 0
cnt_vals, cnt_times = ["count 0"], [0.3]
for i in range(N):
    for j in range(i, N):
        x, y = X7 + j * PX, 28 + i * PY
        te.append(cell(x, y, CWC, CHC, S[i:j + 1], "off", 13, cls="fade", d=t7["twenty"] + 0.04 * (i * 6 + j)))
        t = t7["test"] + pace * order
        ok = OKT[(i, j)]
        if ok:
            te.append(cell(x, y, CWC, CHC, S[i:j + 1], "hit", 13, cls="fade", d=t))
            count += 1
            cnt_vals.append(f"count {count}")
            cnt_times.append(t)
        else:
            te.append(fail_chip(x, y, CWC, CHC, S[i:j + 1], 13, cls="fade", d=t))
        order += 1
assert count == 9
te.append(swap_text(180, 262, cnt_vals, cnt_times, fs=26, fill=LIME, code=False))
te.append(txt(180, 284, "a pass adds one", 13, MUT, cls="fade", d=t7["test"]))
figs["TryEvery"] = "\n".join(te)

# ---------- The cost of the obvious way ----------
T8 = "Testing every stretch repeats the same work."
t8 = dict(half=at(T8, "half", default=2.0), eighty=at(T8, "eighty", default=8.0), worse=at(T8, "Worse", default=12.0),
          ends=at(T8, "ends", default=15.0), again=at(T8, "again", default=17.5), own=at(T8, "own", default=21.0))
X8 = x0_for(4, 40, 6)
cc = [txt(180, 22, "worst case: 1,000 equal letters", 13, MUT, cls="fade", d=0.1),
      f'<g class="up" style="--d:{t8["half"]:.2f}s"><rect x="8" y="32" width="344" height="40" rx="10" fill="{P}"/>'
      f'<text x="22" y="58" font-size="14" fill="{MUT}">stretches</text>'
      f'<text x="338" y="58" text-anchor="end" class="code" font-size="18" font-weight="600" fill="{LW}">{CELLS:,}</text></g>',
      f'<g class="up" style="--d:{t8["eighty"]:.2f}s"><rect x="8" y="80" width="344" height="40" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
      f'<text x="22" y="106" font-size="14" fill="{MUT}">comparisons</text>'
      f'<text x="338" y="106" text-anchor="end" class="code" font-size="18" font-weight="600" fill="{CORAL}">{WORST:,}</text></g>',
      f'<g class="fade" style="--d:{t8["worse"]:.2f}s"><rect x="8" y="136" width="344" height="150" rx="12" fill="{P}"/></g>',
      txt(180, 160, "testing peep", 13, MUT, cls="fade", d=t8["worse"]),
      f'<g class="fade" style="--d:{t8["worse"]:.2f}s">{row(172, "peep", ["on"] * 4, w=40, h=40, x0=X8)}</g>']
for i in (0, 3):
    cc.append(cell(X8 + i * STEP, 172, 40, 40, "peep"[i], "hit", cls="fade", d=t8["ends"]))
cc.append(txt(180, 234, "1  compare the ends: p = p ✓", 14, LW, extra=' font-weight="600"', cls="fade", d=t8["ends"]))
for i in (1, 2):
    cc.append(f'<rect class="fade" style="--d:{t8["again"]:.2f}s" x="{X8 + i * STEP - 3:g}" y="169" width="46" height="46" rx="9" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>')
cc.append(txt(180, 256, "2  test ee again", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t8["again"]))
cc.append(txt(180, 276, "but ee was already tested on its own", 13, MUT, cls="fade", d=t8["own"]))
figs["CheckCost"] = "\n".join(cc)

# ---------- The key idea: ends match and the inside counts ----------
T9 = "A stretch counts when its ends match and its inside counts."
t9 = dict(peep=at(T9, "Peep", default=7.0), ends=at(T9, "ends", 2, default=8.5), inside=at(T9, "inside", 2, default=10.5),
          eepe=at(T9, "Eepe", default=14.0), inside2=at(T9, "inside", 3, default=16.0), save=at(T9, "save", default=20.0))
CWB, STB = 34, 38
blocks = [(14, "peep", True, "p", "e", "ee"), (198, "eepe", False, "e", "e", "ep")]
ky = []
for bx, word, ok, endch, _, inner in blocks:
    cxb = bx + 74
    te_ = t9["ends"] if ok else t9["eepe"] + 0.6
    ti_ = t9["inside"] if ok else t9["inside2"]
    tr_ = ti_ + 1.0
    ky.append(f'<g class="up" style="--d:{(0.2 if ok else t9["eepe"]):.2f}s">{row(40, word, ["on"] * 4, w=CWB, gap=4, h=36, fs=18, x0=bx)}</g>')
    for i in (0, 3):
        ky.append(cell(bx + i * STB, 40, CWB, 36, word[i], "hit", 18, cls="fade", d=te_))
    ky.append(arc(bx + 17, bx + 3 * STB + 17, 20, 40, te_ + 0.2, badge=False))
    ky.append(txt(cxb, 98, f"ends: {endch} = {endch} ✓", 13, LIME, extra=' font-weight="600"', cls="fade", d=te_ + 0.3))
    ky.append(f'<g class="up" style="--d:{ti_ - 0.3:.2f}s">{row(110, inner, ["hit" if ok else "bad"] * 2, w=CWB, gap=4, h=36, fs=18, x0=bx + STB)}</g>')
    ky.append(txt(cxb, 168, f"inside: {inner} {'✓ yes' if ok else '✗ no'}", 13, LIME if ok else CORAL, extra=' font-weight="600"', cls="fade", d=ti_ + 0.3))
    col = LIME if ok else CORAL
    ky.append(f'<g class="pop" style="--d:{tr_:.2f}s"><rect x="{bx}" y="182" width="148" height="34" rx="10" fill="{col}"/>'
              f'<text x="{cxb}" y="205" text-anchor="middle" font-size="15" font-weight="600" fill="{G if ok else INK}">{word} {"counts ✓" if ok else "fails ✗"}</text></g>')
ky.append(f'<g class="up" style="--d:{t9["save"]:.2f}s"><rect x="8" y="232" width="344" height="54" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          f'<text x="180" y="255" text-anchor="middle" font-size="15" font-weight="600" fill="{LW}">matching ends + a yes inside</text>'
          f'<text x="180" y="275" text-anchor="middle" font-size="15" font-weight="600" fill="{LIME}">= a yes for this stretch</text></g>')
figs["KeyIdea"] = "\n".join(ky)

# ---------- Why it works: the shortest stretches have nothing inside ----------
T10 = "Short stretches count without a look inside."
t10 = dict(one=at(T10, "single", default=1.5), two=at(T10, "Two", default=4.5), three=at(T10, "Only", default=11.0))
ti = []
for k, (lab, sub, t) in enumerate([("1 letter", "always counts", t10["one"]), ("2 letters", "count when equal", t10["two"]), ("3 or more", "ends equal, inside yes", t10["three"])]):
    y = 12 + k * 94
    ti.append(f'<g class="up" style="--d:{max(t - 0.4, 0.1):.2f}s"><rect x="8" y="{y}" width="344" height="84" rx="12" fill="{P}"/>'
              f'<text x="22" y="{y + 32}" font-size="16" font-weight="600" fill="{LW}">{lab}</text>'
              f'<text x="22" y="{y + 56}" font-size="13" fill="{LIME}">{sub}</text></g>')
ti.append(f'<g class="pop" style="--d:{t10["one"]:.2f}s">{cell(250, 34, 40, 40, "p", "hit", 18)}</g>')
ti.append(check_chip(318, 62, True, t10["one"] + 0.4, 22))
ti.append(f'<g class="pop" style="--d:{t10["two"]:.2f}s">{cell(190, 128, 34, 34, "e", "hit", 16)}{cell(226, 128, 34, 34, "e", "hit", 16)}</g>')
ti.append(f'<g class="pop" style="--d:{t10["two"] + 0.7:.2f}s">{cell(270, 128, 34, 34, "p", "bad", 16)}{cell(306, 128, 34, 34, "e", "bad", 16)}</g>')
ti.append(txt(225, 180, "equal", 12, LIME, cls="fade", d=t10["two"] + 0.4))
ti.append(txt(305, 180, "differ", 12, CORAL, cls="fade", d=t10["two"] + 1.1))
ti.append(f'<g class="pop" style="--d:{t10["three"]:.2f}s">{cell(190, 222, 34, 34, "e", "hit", 16)}{cell(226, 222, 34, 34, "p", "on", 16)}{cell(262, 222, 34, 34, "e", "hit", 16)}</g>')
ti.append(f'<rect class="pop" style="--d:{t10["three"] + 0.9:.2f}s" x="223" y="219" width="40" height="40" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>')
ti.append(txt(307, 244, "read it", 13, LIME, anchor="start", cls="fade", d=t10["three"] + 1.0))
figs["TinyStretches"] = "\n".join(ti)

# ---------- The table ----------
GX, GY, GS, GP = 112, 64, 30, 3
GST = GS + GP


def gx(j):
    return GX + j * GST


def gy(i):
    return GY + i * GST


def gcentre(i, j):
    return gx(j) + GS / 2, gy(i) + GS / 2


def grid_base(d=0.1, show_axes=True):
    out = []
    for i in range(N):
        for j in range(i, N):
            out.append(f'<rect x="{gx(j)}" y="{gy(i)}" width="{GS}" height="{GS}" rx="5" fill="{P}" stroke="{MID}" stroke-width="1.5"/>')
    for k, ch in enumerate(S):
        out.append(f'<text x="{gx(k) + GS / 2:g}" y="{GY - 8}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{LW}">{ch}</text>')
        out.append(f'<text x="{GX - 10}" y="{gy(k) + GS / 2 + 5:g}" text-anchor="end" class="code" font-size="14" font-weight="600" fill="{LW}">{ch}</text>')
    if show_axes:
        out.append(txt(GX + 3 * GST - 2, 28, "end of the stretch →", 12, MUT, cls="fade", d=d))
        out.append(txt(GX - 8, 46, "start ↓", 12, MUT, anchor="end", cls="fade", d=d))
    return "\n".join(out)


def grid_cell(i, j, ok, d=None, cls="fade"):
    x, y = gx(j), gy(i)
    a = f' class="{cls}" style="--d:{d:.2f}s"' if d is not None else ""
    if ok:
        return (f'<g{a}><rect x="{x}" y="{y}" width="{GS}" height="{GS}" rx="5" fill="{LIME}"/>'
                f'<text x="{x + GS / 2:g}" y="{y + GS / 2 + 6:g}" text-anchor="middle" font-size="17" font-weight="600" fill="{G}">✓</text></g>')
    return (f'<g{a}><text x="{x + GS / 2:g}" y="{y + GS / 2 + 6:g}" text-anchor="middle" font-size="16" font-weight="600" fill="{CORAL}">✗</text></g>')


def count_panel(vals, times, size_txt, size_times, state_txt, state_times):
    out = [swap_text(52, 118, size_txt, size_times, fs=18, fill=LIME, code=False),
           swap_text(52, 142, state_txt, state_times, fs=12, fill=LW, code=False),
           txt(52, 196, "count", 13, MUT, cls="fade", d=0.2),
           swap_text(52, 232, vals, times, fs=36, fill=LIME, code=True)]
    return out


# ---------- Walk 1: sizes one to three ----------
T11 = "Walk the table by size, and count the yeses."
w1 = dict(s1=at(T11, "Size", 2, default=4.5), allyes=at(T11, "All", default=6.0), six=at(T11, "six", 2, default=8.0), s2=at(T11, "Size", 3, default=10.0),
          only1=at(T11, "Only", 1, default=12.5), seven=at(T11, "seven", default=14.0), s3=at(T11, "Size", 4, default=16.0),
          only2=at(T11, "Only", 2, default=19.0), inside=at(T11, "inside", default=22.0), eight=at(T11, "eight", default=26.0))
tw = [grid_base()]
for k in range(6):
    tw.append(grid_cell(k, k, True, w1["allyes"] + 0.2 * k))
for k, (i, j) in enumerate([(i, i + 1) for i in range(5)]):
    if (i, j) in YES:
        tw.append(grid_cell(i, j, True, w1["only1"], cls="pop"))
    else:
        tw.append(grid_cell(i, j, False, w1["s2"] + 0.25 * k))
for k, (i, j) in enumerate([(i, i + 2) for i in range(4)]):
    if (i, j) in YES:
        cxp, cyp = gcentre(3, 3)
        tw.append(f'<rect class="pop" style="--d:{w1["inside"]:.2f}s" x="{gx(3) - 2}" y="{gy(3) - 2}" width="{GS + 4}" height="{GS + 4}" rx="7" fill="none" stroke="{LW}" stroke-width="2.5"/>')
        tw.append(grid_cell(i, j, True, w1["eight"] - 0.6, cls="pop"))
    else:
        tw.append(grid_cell(i, j, False, w1["s3"] + 0.25 * k))
tw += count_panel(["0", "6", "7", "8"], [0.3, w1["six"], w1["seven"], w1["eight"]],
                  ["size 1", "size 2", "size 3"], [w1["s1"], w1["s2"], w1["s3"]],
                  ["", "all yes", "ends differ", "ee is yes", "ends differ", "epe reads p"], [0.3, w1["allyes"], w1["s2"] + 0.3, w1["only1"], w1["s3"] + 0.3, w1["inside"]])
figs["TableWalk"] = "\n".join(tw)

# ---------- Walk 2: sizes four to six ----------
T12 = "Each long stretch reads one cell inside it."
w2 = dict(s4=at(T12, "Size", 1, default=1.5), peep=at(T12, "Peep", default=3.5), in1=at(T12, "inside", 2, default=6.0), nine=at(T12, "nine", 1, default=9.0),
          eepe=at(T12, "Eepe", default=11.0), in2=at(T12, "inside", 3, default=14.0), no=at(T12, "no", default=16.0), third=at(T12, "third", default=18.0),
          s56=at(T12, "Sizes", default=21.0), final=at(T12, "final", default=25.0))
tl = [grid_base(show_axes=False)]
for (i, j), ok in OKT.items():
    if j - i + 1 <= 3:
        tl.append(grid_cell(i, j, ok))
ca, cb = gcentre(0, 3), gcentre(1, 2)
tl.append(f'<rect class="pop" style="--d:{w2["peep"]:.2f}s" x="{gx(3) - 2}" y="{gy(0) - 2}" width="{GS + 4}" height="{GS + 4}" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>')
tl.append(f'<rect class="pop" style="--d:{w2["in1"]:.2f}s" x="{gx(2) - 3}" y="{gy(1) - 3}" width="{GS + 6}" height="{GS + 6}" rx="7" fill="none" stroke="{LW}" stroke-width="2.5"/>')
tl.append(arrow_line(ca[0] - 9, ca[1] + 9, cb[0] + 11, cb[1] - 11, w2["in1"] + 0.1))
tl.append(grid_cell(0, 3, True, w2["nine"], cls="pop"))
ea, eb = gcentre(1, 4), gcentre(2, 3)
tl.append(f'<rect class="pop" style="--d:{w2["eepe"]:.2f}s" x="{gx(4) - 2}" y="{gy(1) - 2}" width="{GS + 4}" height="{GS + 4}" rx="7" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>')
tl.append(f'<rect class="pop" style="--d:{w2["in2"]:.2f}s" x="{gx(3) - 3}" y="{gy(2) - 3}" width="{GS + 6}" height="{GS + 6}" rx="7" fill="none" stroke="{LW}" stroke-width="2.5"/>')
tl.append(arrow_line(ea[0] - 9, ea[1] + 9, eb[0] + 11, eb[1] - 11, w2["in2"] + 0.1))
tl.append(f'<g class="fade" style="--d:{w2["no"]:.2f}s"><g class="shake" style="--d:{w2["no"]:.2f}s">{grid_cell(1, 4, False)}</g></g>')
tl.append(grid_cell(2, 5, False, w2["third"]))
for k, (i, j) in enumerate([(0, 4), (1, 5), (0, 5)]):
    tl.append(grid_cell(i, j, False, w2["s56"] + 0.3 * k))
tl.append(f'<rect class="pop" style="--d:{w2["final"]:.2f}s" x="{GX - 5}" y="{GY - 3}" width="{6 * GST + 7}" height="{6 * GST + 6}" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="6 5"/>')
tl += count_panel(["8", "9"], [0.3, w2["nine"]], ["size 4", "size 5, 6"], [w2["s4"], w2["s56"]],
                  ["", "peep: ee yes", "eepe: ep no", "ends differ"], [0.3, w2["peep"], w2["eepe"], w2["third"]])
tl.append(caption("Nine yeses: the answer is nine.", w2["final"] + 0.4, y=292))
figs["TableWalkLonger"] = "\n".join(tl)


# ---------- code cards ----------
def src_lines(fn_names):
    out = []
    for n in fn_names:
        out += [l for l in inspect.getsource(getattr(solution, n)).splitlines() if l.strip()]
    return out


def check_code(code, fn_names):
    got = [" " * 4 * ind + "".join(t for t, _ in parts) for ind, parts in code]
    assert got == src_lines(fn_names), "code card differs from solution.py:\n" + "\n".join(got)


def bars_for(cues, lh=18):
    def make(ys):
        out = []
        for k, ((a_, b_), t) in enumerate(cues):
            y = ys[a_] - 14
            hgt = ys[b_] - ys[a_] + lh - 2
            rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="4" fill="{MID}" opacity=".9"/>'
            if k < len(cues) - 1:
                rect = outg(rect, cues[k + 1][1] - 0.05)
            out.append(rect)
        return out
    return make


CODE_T = [
    (0, [("def ", K), ("count_table(s):", W)]),
    (1, [("n = len(s)", W)]),
    (1, [("pal = [[", W), ("False", CORAL), ("] * n ", W), ("for ", K), ("_ ", W), ("in ", K), ("range(n)]", W)]),
    (1, [("count = 0", W)]),
    (1, [("for ", K), ("size ", W), ("in ", K), ("range(1, n + 1):", W)]),
    (2, [("for ", K), ("i ", W), ("in ", K), ("range(n - size + 1):", W)]),
    (3, [("j = i + size - 1", W)]),
    (3, [("if ", K), ("s[i] != s[j]:", W)]),
    (4, [("continue", K)]),
    (3, [("if ", K), ("size < 3 ", W), ("or ", K), ("pal[i + 1][j - 1]:", W)]),
    (4, [("pal[i][j] = ", W), ("True", LIME)]),
    (4, [("count += 1", LIME)]),
    (1, [("return ", K), ("count", W)]),
]
check_code(CODE_T, ["count_table"])
T13 = "Count each yes as the table fills."
c1 = [((1, 3), at(T13, "Make", default=1.5)), ((4, 6), at(T13, "Go", default=6.0)), ((7, 8), at(T13, "differ", default=10.5)),
      ((9, 11), at(T13, "fewer", default=13.5)), ((12, 12), at(T13, "Return", default=22.0))]
figs["CodeTable"] = code_window(CODE_T, under=bars_for(c1))[0]

# ---------- The cost of the table ----------
T14 = "Fewer steps, but a million cells of memory."
t14 = dict(fills=at(T14, "fills", default=3.0), eighty=at(T14, "eighty", default=8.0), holds=at(T14, "holds", default=12.0),
           most=at(T14, "half", 2, default=17.0), inside=at(T14, "inside", default=21.0))
tc = [txt(180, 22, "1,000 equal letters, worst case", 13, MUT, cls="fade", d=0.1),
      txt(16, 48, "testing every stretch: comparisons", 13, MUT, anchor="start", cls="fade", d=t14["eighty"] - 0.4),
      bar(16, 56, 328, 18, CORAL, t14["eighty"]),
      txt(344, 92, f"{WORST:,}", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t14["eighty"] + 0.8),
      txt(16, 118, "the table: cells filled", 13, MUT, anchor="start", cls="fade", d=t14["fills"] - 0.3),
      bar(16, 126, 3, 18, LIME, t14["fills"]),
      txt(28, 141, f"{CELLS:,}", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t14["fills"] + 0.6)]
SQ, SX, SY = 108, 24, 166
tc.append(f'<g class="fade" style="--d:{t14["holds"]:.2f}s"><rect x="{SX}" y="{SY}" width="{SQ}" height="{SQ}" rx="6" fill="{MID}"/>'
          f'<path d="M{SX} {SY} H{SX + SQ} V{SY + SQ} Z" fill="{LIME}"/></g>')
tc.append(txt(SX + SQ + 20, SY + 26, "the table holds", 14, LW, anchor="start", cls="fade", d=t14["holds"]))
tc.append(txt(SX + SQ + 20, SY + 50, "1,000,000 cells", 17, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t14["holds"] + 0.3))
tc.append(txt(SX + SQ + 20, SY + 76, f"{CELLS:,} ever filled", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t14["most"]))
tc.append(txt(SX + SQ + 20, SY + 96, "each reads one cell inside", 13, MUT, anchor="start", cls="fade", d=t14["inside"]))
figs["TableCost"] = "\n".join(tc)

# ---------- Another way: grow from a middle ----------
T15 = "Grow outward from each middle, and count every step."
t15 = dict(ee=at(T15, "ee", default=2.0), added=at(T15, "added", default=5.0), pick=at(T15, "pick", default=8.0), match=at(T15, "match", default=10.5),
           add=at(T15, "add", default=13.0), letter2=at(T15, "letter", 2, default=17.0), pointers=at(T15, "pointers", default=23.0))
X15 = x0_for(N, 38, 6)
PIT = 44
fm = [f'<g class="up" style="--d:.2s">{row(16, S, ["off"] * N, w=38, gap=6, h=34, fs=17, x0=X15)}</g>',
      txt(180, 72, "middle: the gap between the es", 13, MUT, cls="fade", d=t15["ee"] - 0.3)]


def grow_row(y, word, c0, d, new_idx, cls_="pop"):
    parts = []
    for k, ch in enumerate(word):
        parts.append(cell(X15 + (c0 + k) * PIT, y, 38, 34, ch, "hit" if k in new_idx else "on", 17, cls=cls_ if k in new_idx else "fade", d=d))
    return "\n".join(parts)


fm.append(grow_row(80, "ee", 1, t15["ee"], [0, 1]))
fm.append(grow_row(122, "peep", 0, t15["added"], [0, 3]))
fm.append(f'<g class="pop" style="--d:{t15["add"] - 1.0:.2f}s"><text x="{X15 + 6 * PIT + 8:g}" y="103" font-size="17" font-weight="600" fill="{LIME}">+1</text></g>')
fm.append(f'<g class="pop" style="--d:{t15["add"]:.2f}s"><text x="{X15 + 6 * PIT + 8:g}" y="145" font-size="17" font-weight="600" fill="{LIME}">+1</text></g>')
fm.append(txt(180, 182, "middle: a letter, the p", 13, MUT, cls="fade", d=t15["letter2"] - 0.3))
fm.append(grow_row(190, "p", 3, t15["letter2"], [0]))
fm.append(grow_row(232, "epe", 2, t15["letter2"] + 1.0, [0, 2]))
fm.append(f'<g class="pop" style="--d:{t15["letter2"] + 0.4:.2f}s"><text x="{X15 + 6 * PIT + 8:g}" y="213" font-size="17" font-weight="600" fill="{LIME}">+1</text></g>')
fm.append(f'<g class="pop" style="--d:{t15["letter2"] + 1.4:.2f}s"><text x="{X15 + 6 * PIT + 8:g}" y="255" font-size="17" font-weight="600" fill="{LIME}">+1</text></g>')
fm.append(caption("Two pointers, moving apart.", t15["pointers"], y=288))
figs["FromMiddle"] = "\n".join(fm)

# ---------- Walk: grow from a middle, counting each step ----------
T16 = "Grow from a middle, and count each step."
g = dict(start=at(T16, "Start", 1, default=1.5), m1=at(T16, "match", 1, default=4.0), hop1=at(T16, "step", 2, default=6.0), m2=at(T16, "match", 2, default=8.5),
         hop2=at(T16, "Left", default=10.5), stopA=at(T16, "stop", 1, default=13.0), gave=at(T16, "gave", default=15.0),
         now=at(T16, "Now", 2, default=16.5), startB=at(T16, "start", 2, default=17.5), one=at(T16, "counts", default=20.0), hopB1=at(T16, "step", 3, default=22.0),
         m3=at(T16, "matches", default=23.0), hopB2=at(T16, "Then", default=26.0), differ=at(T16, "differ", default=29.0), wider=at(T16, "wider", default=32.0))
GRY = 88
x0g = x0_for(N)
gw = [txt(180, 26, "peeper", 15, MUT, cls="fade", d=0.1), f'<g class="up" style="--d:.2s">{row(GRY, S, h=44, fs=20)}</g>']
# walk A: the gap between the two es: left col 1 -> 0 -> off the front, right col 2 -> 3 -> 4
A = []
for i in (1, 2):
    A.append(cell(x0g + i * STEP, GRY, CW, 44, S[i], "hit", 20, cls="fade", d=g["m1"]))
for i in (0, 3):
    A.append(cell(x0g + i * STEP, GRY, CW, 44, S[i], "hit", 20, cls="fade", d=g["m2"]))
A.append(travel(f'<g class="pop" style="--d:{g["start"]:.2f}s">{ptr_up(cxn(-1, N), GRY + 50, "left")}</g>', [(g["hop1"] - 0.2, STEP), (g["hop2"] - 0.2, STEP)]))
A.append(travel(f'<g class="pop" style="--d:{g["start"]:.2f}s">{ptr_down(cxn(4, N), GRY - 6, "right")}</g>', [(g["hop1"] - 0.2, -STEP), (g["hop2"] - 0.2, -STEP)]))
A.append(f'<g class="pop" style="--d:{g["stopA"]:.2f}s"><text x="{cxn(-1, N):g}" y="{GRY + 26}" text-anchor="middle" font-size="18" font-weight="600" fill="{CORAL}">✗</text></g>')
gw.append(outg("\n".join(A), g["now"] - 0.05))
# walk B: the letter p in the fourth place: left col 3 -> 2 -> 1, right col 3 -> 4 -> 5
B = [cell(x0g + 3 * STEP, GRY, CW, 44, "p", "hit", 20, cls="fade", d=g["one"]),
     cell(x0g + 2 * STEP, GRY, CW, 44, "e", "hit", 20, cls="fade", d=g["m3"]),
     cell(x0g + 4 * STEP, GRY, CW, 44, "e", "hit", 20, cls="fade", d=g["m3"]),
     f'<g class="fade" style="--d:{g["differ"]:.2f}s"><g class="shake" style="--d:{g["differ"]:.2f}s">{cell(x0g + 1 * STEP, GRY, CW, 44, "e", "bad", 20)}{cell(x0g + 5 * STEP, GRY, CW, 44, "r", "bad", 20)}</g></g>']
B.append(travel(f'<g class="pop" style="--d:{g["startB"]:.2f}s">{ptr_up(cxn(1, N), GRY + 50, "left")}</g>', [(g["hopB1"] - 0.2, STEP), (g["hopB2"] - 0.2, STEP)]))
B.append(travel(f'<g class="pop" style="--d:{g["startB"]:.2f}s">{ptr_down(cxn(5, N), GRY - 6, "right")}</g>', [(g["hopB1"] - 0.2, -STEP), (g["hopB2"] - 0.2, -STEP)]))
gw.append("\n".join(B))
gw.append(f'<rect class="fade" style="--d:.3s" x="24" y="190" width="312" height="52" rx="12" fill="{P}"/>')
gw.append(swap_text(180, 222, ["start on the two es", "e = e ✓  count 1", "p = p ✓  count 2", "off the front ✗ stop", "this middle gave 2",
                               "start on the p", "p ✓  count 1", "e = e ✓  count 2", "e ≠ r ✗ stop"],
                    [0.3, g["m1"], g["m2"], g["stopA"], g["gave"], g["startB"], g["one"], g["m3"], g["differ"]], fs=16,
                    fills=[MUT, LIME, LIME, CORAL, LIME, MUT, LIME, LIME, CORAL], code=False))
gw.append(caption("A mismatch ends it: nothing wider can match.", g["wider"] + 0.6, y=284, color=LW))
figs["GrowWalk"] = "\n".join(gw)

# ---------- Walk: every middle ----------
T17 = "Try every middle, and add them up."
a = dict(eleven=at(T17, "eleven", default=3.0), gap=at(T17, "gap", default=12.0), fourth=at(T17, "fourth", default=15.0),
         five=at(T17, "five", 2, default=18.0), none=at(T17, "none", default=22.0), nine=at(T17, "nine", default=26.0))
CWD, CST = 28, 31
XM = (360 - 11 * CST + 3) / 2
BASE = 84
am = [txt(180, 22, "every middle of peeper", 13, MUT, cls="fade", d=0.1)]
for k in range(11):
    cxk = XM + k * CST + CWD / 2
    if k % 2 == 0:
        am.append(cell(cxk - CWD / 2, 30, CWD, 34, S[k // 2], "on", 16, cls="up", d=0.2 + 0.05 * k))
    else:
        am.append(f'<path class="fade" style="--d:{a["eleven"]:.2f}s" d="M{cxk:g} 40 l5 7 l-5 7 l-5 -7 z" fill="{MUT}"/>')
    am.append(f'<line class="fade" style="--d:{a["eleven"]:.2f}s" x1="{cxk:g}" y1="68" x2="{cxk:g}" y2="{BASE - 4}" stroke="{MID}" stroke-width="2" stroke-dasharray="3 3"/>')
for k, size in enumerate(MC):
    cxk = XM + k * CST + CWD / 2
    # middle 3 is the gap between the two es; middle 6 is the p in the fourth place
    if k == 3:
        t = a["gap"]
    elif k == 6:
        t = a["fourth"]
    elif k % 2 == 0:
        t = a["five"] + 0.2 * (k // 2 - (1 if k > 6 else 0))
    else:
        t = a["none"] + 0.15 * k
    lime = size == 2
    col = LIME if lime else (MUT if size else MID)
    h_ = max(size * 28, 3)
    am.append(f'<g class="up" style="--d:{t:.2f}s"><rect x="{cxk - 9:g}" y="{BASE}" width="18" height="{h_}" rx="4" fill="{col}"/>'
              f'<text x="{cxk:g}" y="{BASE + h_ + 18}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{LIME if lime else LW}">{size}</text></g>')
am.append(txt(180, 200, "6 letters + 5 gaps = 11 middles", 14, LW, extra=' font-weight="600"', cls="fade", d=a["eleven"]))
am.append(txt(180, 220, "bar = how many palindromes that middle grows", 12, MUT, cls="fade", d=a["eleven"] + 0.5))
am.append(txt(130, 262, "total", 14, MUT, anchor="end", cls="fade", d=0.3))
am.append(swap_text(180, 266, ["0", "2", "4", "9"], [0.3, a["gap"] + 0.8, a["fourth"] + 0.8, a["five"] + 1.6], fs=34, fill=LIME, code=True))
am.append(caption("Two plus two plus five is nine.", a["nine"], y=292))
figs["AllMiddles"] = "\n".join(am)

# ---------- code: grow ----------
CODE_G = [
    (0, [("def ", K), ("expand_count(s, left, right):", W)]),
    (1, [("count = 0", W)]),
    (1, [("while ", K), ("left >= 0 ", W), ("and ", K), ("right < len(s):", W)]),
    (2, [("if ", K), ("s[left] != s[right]:", W)]),
    (3, [("break", K)]),
    (2, [("count += 1", LIME)]),
    (2, [("left, right = left - 1, right + 1", W)]),
    (1, [("return ", K), ("count", W)]),
    (0, [("def ", K), ("count_substrings(s):", W)]),
    (1, [("total = 0", W)]),
    (1, [("for ", K), ("i ", W), ("in ", K), ("range(len(s)):", W)]),
    (2, [("total += expand_count(s, i, i)", LIME)]),
    (2, [("total += expand_count(s, i, i + 1)", LIME)]),
    (1, [("return ", K), ("total", W)]),
]
check_code(CODE_G, ["expand_count", "count_substrings"])
T18 = "Grow outward, and add one per step."
c2 = [((0, 1), at(T18, "Expand", default=1.0)), ((2, 4), at(T18, "While", default=5.0)), ((5, 6), at(T18, "Otherwise", default=10.0)),
      ((7, 7), at(T18, "Then", default=14.0)), ((8, 12), at(T18, "main", default=17.0)), ((13, 13), at(T18, "return", 2, default=26.0))]
figs["CodeGrow"] = code_window(CODE_G, under=bars_for(c2), gaps={8: 8})[0]

# ---------- Watch out: a gap is a middle too ----------
T19 = "Skip the gaps, and the count comes up short."
w = dict(letters=at(T19, "letters", 1, default=3.0), six=at(T19, "six", default=7.0), gaps=at(T19, "gaps", 2, default=10.0), four=at(T19, "four", 2, default=12.0),
         skip=at(T19, "Skipping", default=14.5))
ZW, ZS = 44, 50
XZ = (360 - (4 * ZS - 6)) / 2
ZZ = "zzzz"
lc = [expand_trace(ZZ, i, i) for i in range(4)]
gc = [sum(ok for _, _, ok in expand_trace(ZZ, i, i + 1)) for i in range(3)]
assert [sum(ok for _, _, ok in tr) for tr in lc] == [1, 2, 2, 1] and gc == [1, 2, 1]
gm = [txt(180, 20, "grow only from the letters", 13, MUT, cls="fade", d=w["letters"] - 0.6),
      f'<g class="up" style="--d:{w["letters"] - 0.6:.2f}s">{row(30, ZZ, ["on"] * 4, w=ZW, gap=6, h=36, fs=18, x0=XZ)}</g>']
for i, n_ in enumerate([1, 2, 2, 1]):
    gm.append(f'<text class="fade code" style="--d:{w["letters"] + 0.25 * i:.2f}s" x="{XZ + i * ZS + ZW / 2:g}" y="92" text-anchor="middle" font-size="20" font-weight="600" fill="{LW}">{n_}</text>')
gm.append(txt(180, 118, "letters only: 6", 15, CORAL, extra=' font-weight="600"', cls="fade", d=w["six"]))
gm.append(divider(134))
gm.append(txt(180, 156, "now the gaps between the letters", 13, MUT, cls="fade", d=w["gaps"] - 0.5))
gm.append(f'<g class="up" style="--d:{w["gaps"] - 0.5:.2f}s">{row(166, ZZ, ["on"] * 4, w=ZW, gap=6, h=36, fs=18, x0=XZ)}</g>')
for i, n_ in enumerate([1, 2, 1]):
    gm.append(f'<g class="pop" style="--d:{w["gaps"] + 0.25 * i:.2f}s"><path d="M{XZ + i * ZS + ZW + 3:g} 218 l-6 -9 h12 z" fill="{MUT}"/>'
              f'<text x="{XZ + i * ZS + ZW + 3:g}" y="244" text-anchor="middle" class="code" font-size="20" font-weight="600" fill="{LIME}">{n_}</text></g>')
gm.append(txt(180, 266, "gaps: 4", 15, LIME, extra=' font-weight="600"', cls="fade", d=w["four"]))
gm.append(caption("Skip the gaps: six, not 6 + 4 = 10.", w["skip"], y=290, color=CORAL))
figs["GapsMatter"] = "\n".join(gm)

# ---------- The final cost ----------
T20 = "Growing matches the table, with no extra memory."
k_ = dict(thousand=at(T20, "thousand", default=2.5), holds=at(T20, "holds", default=8.0), none=at(T20, "none", default=10.0),
          ordinary=at(T20, "ordinary", default=12.0), manacher=at(T20, "Manacher's", default=16.0))
co = [txt(180, 20, "1,000 equal letters: steps", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
for r, (lab, val, col, t) in enumerate([("test every stretch", WORST, CORAL, 0.4), ("the table", CELLS, LIME, k_["thousand"]), ("grow from the middles", CELLS, LIME, k_["thousand"] + 0.4)]):
    y = 40 + r * 46
    wd = max(328 * val / WORST, 3)
    co.append(txt(16, y + 10, lab, 13, MUT, anchor="start", cls="fade", d=t))
    co.append(bar(16, y + 16, wd, 16, col, t + 0.1))
    co.append(txt(344 if r == 0 else 30 + wd, y + 10 if r == 0 else y + 29, f"{val:,}", 14, col, anchor="end" if r == 0 else "start", extra=' font-weight="600"', cls="fade", d=t + 0.6))
co.append(f'<g class="up" style="--d:{k_["holds"]:.2f}s"><rect x="8" y="182" width="344" height="48" rx="10" fill="{P}"/>'
          f'<text x="22" y="204" font-size="13" fill="{MUT}">memory</text>'
          f'<text x="22" y="222" font-size="14" font-weight="600" fill="{CORAL}">table: 1,000,000 cells</text>'
          f'<text x="338" y="222" text-anchor="end" font-size="14" font-weight="600" fill="{LIME}">growing: none</text></g>')
co.append(txt(180, 252, "ordinary text: growing stops almost at once", 13, LW, cls="fade", d=k_["ordinary"]))
co.append(txt(180, 274, "Manacher's algorithm: linear time", 13, MUT, cls="fade", d=k_["manacher"]))
figs["Cost"] = "\n".join(co)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN and not MISSING else "(default timings)")
