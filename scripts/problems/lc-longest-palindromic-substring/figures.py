"""Generate the lc-longest-palindromic-substring short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-longest-palindromic-substring/figures.py src/components/shorts/figures/lc-longest-palindromic-substring
Walk timings come from the narration's word timings (public/shorts/lc-longest-palindromic-substring/audio/manifest.json).
"""
import inspect, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import brute_comparisons, middle_reach, table_trace  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

S = "cabbad"
N = len(S)

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-longest-palindromic-substring", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []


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


figs = {}

# ---------- numbers every card quotes: all checked against the solution ----------
WORST = brute_comparisons(1000)
assert WORST == 83_458_250
CELLS = 1000 * 1001 // 2
assert CELLS == 500_500

# ---------- Cover: the string and its answer, no technique ----------
figs["Cover"] = "\n".join([
    txt(180, 40, "the string", 13, MUT, cls="fade", d=0.1),
    f'<g class="up" style="--d:.2s">{row(54, S, ["on", "hit", "hit", "hit", "hit", "on"], h=48, fs=22)}</g>',
    f'<path class="draw" style="--d:.9s" pathLength="1" d="M{cxn(1, N) - 20:g} 122 v8 H{cxn(4, N) + 20:g} v-8" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>',
    txt(180, 154, "the longest stretch that reads the same both ways", 13, MUT, cls="fade", d=1.3),
    f'<text class="pop code" style="--d:1.7s" x="180" y="226" text-anchor="middle" font-size="44" font-weight="600" fill="{LIME}">abba</text>',
    f'<text class="fade" style="--d:2.1s" x="180" y="262" text-anchor="middle" font-size="16" font-weight="600" fill="{LW}">abba ✓ backwards: abba</text>',
])

# ---------- The problem: a palindrome, a substring, the answer ----------
T1 = "Find the longest stretch that reads the same both ways."
t1_pal = at(T1, "palindrome", default=2.6)
t1_sub = at(T1, "substring", default=7.0)
t1_in = at(T1, "abba", default=11.0)
t1_long = at(T1, "longer", default=13.0)
t1_give = at(T1, "itself", default=15.0)
RY1 = 118
pr = [txt(180, 30, "a string", 13, MUT, cls="fade", d=0.1), f'<g class="up" style="--d:.2s">{row(RY1, S, h=44)}</g>']
for i in (1, 2, 3, 4):  # abba lights up on "palindrome"
    pr.append(cell(x0_for(N) + i * STEP, RY1, CW, 44, S[i], "hit", cls="fade", d=t1_pal + 0.15 * (i - 1)))
pr.append(arc(cxn(1, N), cxn(4, N), RY1 - 56, RY1, t1_pal + 0.9))
pr.append(arc(cxn(2, N), cxn(3, N), RY1 - 28, RY1, t1_pal + 1.5))
pr.append(f'<path class="draw" style="--d:{t1_sub:.2f}s" pathLength="1" d="M{cxn(1, N) - 20:g} {RY1 + 54} v8 H{cxn(4, N) + 20:g} v-8" fill="none" stroke="{LW}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
pr.append(txt(180, RY1 + 90, "a substring: an unbroken run", 14, LW, extra=' font-weight="600"', cls="fade", d=t1_sub + 0.3))
pr.append(f'<text class="pop code" style="--d:{t1_in:.2f}s" x="180" y="{RY1 + 126}" text-anchor="middle" font-size="26" font-weight="600" fill="{LIME}">abba</text>')
pr.append(txt(180, RY1 + 150, "nothing longer reads both ways", 13, MUT, cls="fade", d=t1_long))
pr.append(caption("Return the stretch itself.", t1_give, y=292))
figs["TheProblem"] = "\n".join(pr)

# ---------- Single letters and ties ----------
T2 = "Single letters and ties are fine."
t2_one = at(T2, "One", default=1.5)
t2_abc = at(T2, "abc", default=6.0)
t2_tie = at(T2, "tie", default=9.0)
t2_either = at(T2, "either", default=13.0)
tp = [txt(180, 24, "one letter alone", 13, MUT, cls="fade", d=0.1),
      f'<g class="up" style="--d:{t2_one:.2f}s">{row(36, "abc", ["hit"] * 3, h=44)}</g>',
      txt(180, 106, "every letter is a palindrome", 14, LW, extra=' font-weight="600"', cls="fade", d=t2_one + 0.6),
      txt(180, 128, "any one will do", 13, LIME, cls="fade", d=t2_abc),
      f'<line x1="40" y1="150" x2="320" y2="150" stroke="{MID}" stroke-width="2" stroke-dasharray="5 5"/>',
      txt(180, 176, "a tie", 13, MUT, cls="fade", d=t2_tie - 0.4)]
xm = x0_for(6)
tp.append(f'<g class="up" style="--d:{t2_tie - 0.4:.2f}s">{row(188, "momdad", ["on"] * 6, h=44)}</g>')
for i in range(3):
    tp.append(cell(xm + i * STEP, 188, CW, 44, "momdad"[i], "hit", cls="fade", d=t2_tie + 0.2 * i))
    tp.append(cell(xm + (i + 3) * STEP, 188, CW, 44, "momdad"[i + 3], "hit", cls="fade", d=t2_tie + 0.9 + 0.2 * i))
for a, b, nm, dd in [(0, 2, "mom", t2_tie + 0.6), (3, 5, "dad", t2_tie + 1.5)]:
    xa, xb = xm + a * STEP, xm + b * STEP + CW
    tp.append(f'<path class="draw" style="--d:{dd:.2f}s" pathLength="1" d="M{xa:g} 242 v6 H{xb:g} v-6" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
    tp.append(txt((xa + xb) / 2, 268, nm, 14, LIME, extra=' font-weight="600" class="code"'.replace(' class="code"', ""), cls="fade", d=dd))
tp.append(caption("Same length: either one is correct.", t2_either, y=292))
figs["TiesSingles"] = "\n".join(tp)

# ---------- The rules ----------
T3 = "Up to a thousand characters."
rules = [("1 to 1,000 characters", "about 500,500 stretches to check", 0.3),
         ("never empty", "a single letter always works", at(T3, "never", default=3.0)),
         ("a tie is allowed", "either longest stretch is accepted", at(T3, "tie", default=8.0))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 14 + k * 84
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 30}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 54}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("A thousand characters, so a slow check adds up.", at(T3, "thousand", 2, default=11.0), y=286, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: peel the ends of abba ----------
T4 = "What is left inside a palindrome?"
t4_peel = at(T4, "peel", 1, default=3.0)
t4_bb = at(T4, "bb", default=5.0)
t4_again = at(T4, "again", default=8.0)
t4_empty = at(T4, "nothing", default=9.0)
AB = "abba"
X4 = x0_for(4, 44, 6)
pl = [f'<g class="up" style="--d:.2s">{row(24, AB, ["on"] * 4, w=44, h=44, x0=X4)}</g>',
      txt(X4 + 4 * 50 + 14, 52, "abba", 13, MUT, anchor="start", cls="fade", d=0.3),
      arrow_down(180, 74, 104, t4_peel),
      txt(206, 94, "peel the ends", 13, MUT, anchor="start", cls="fade", d=t4_peel + 0.1)]
for i in (0, 3):
    pl.append(cell(X4 + i * 50, 112, 44, 44, AB[i], "off", cls="fade", d=t4_peel + 0.2))
for i in (1, 2):
    pl.append(cell(X4 + i * 50, 112, 44, 44, AB[i], "hit", cls="pop", d=t4_bb))
pl.append(txt(X4 + 4 * 50 + 14, 140, "bb ✓", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t4_bb + 0.3))
pl += [arrow_down(180, 166, 196, t4_again),
       txt(206, 186, "peel again", 13, MUT, anchor="start", cls="fade", d=t4_again + 0.1)]
pl.append(f'<rect class="pop" style="--d:{t4_empty:.2f}s" x="{X4 + 50:g}" y="204" width="94" height="44" rx="8" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="6 5"/>')
pl.append(txt(180, 232, "nothing", 14, LIME, extra=' font-weight="600"', cls="fade", d=t4_empty + 0.1))
pl.append(txt(X4 + 4 * 50 + 14, 232, "empty ✓", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t4_empty + 0.3))
pl.append(caption("Every palindrome hides a smaller one.", t4_empty + 1.8, y=284))
figs["PeelInside"] = "\n".join(pl)

# ---------- The obvious way: test every stretch ----------
T5 = "Test every stretch, one at a time."
t5_try = at(T5, "Try", default=1.8)
t5_cabb = at(T5, "cabb", default=11.0)
t5_abba = at(T5, "abba", default=15.0)
t5_two = at(T5, "two", default=18.0)
x0s = x0_for(N)
ce = [txt(180, 18, "every stretch of four letters", 13, MUT, cls="fade", d=0.1),
      f'<g class="up" style="--d:.2s">{row(26, S, h=34, fs=16)}</g>']
WIN = [(0, "cabb", [(0, 3)], False, t5_cabb),
       (1, "abba", [(1, 4), (2, 3)], True, t5_abba),
       (2, "bbad", [(2, 5)], False, t5_abba + 4.0)]
for k, (st, w, pairs, ok, t) in enumerate(WIN):
    y = 92 + k * 62
    ce.append(f'<g class="up" style="--d:{t - 0.6:.2f}s">')
    for j, ch in enumerate(w):
        ce.append(cell(x0s + (st + j) * STEP, y, CW, 34, ch, "panel", 16))
    ce.append("</g>")
    ce.append(f'<rect class="fade" style="--d:{t - 0.6:.2f}s" x="{x0s + st * STEP - 3:g}" y="{y - 3}" width="{4 * STEP - GAP + 6}" height="40" rx="9" fill="none" stroke="{MID}" stroke-width="2"/>')
    for m, (a, b) in enumerate(pairs):
        d = t + 0.7 * m
        col = LIME if ok else CORAL
        for i in (a, b):
            ce.append(cell(x0s + i * STEP, y, CW, 34, S[i], "hit" if ok else "bad", 16, cls="fade", d=d))
        if not ok:
            ce.append(f'<g class="shake" style="--d:{d:.2f}s"><rect x="{x0s + a * STEP:g}" y="{y}" width="{CW}" height="34" rx="6" fill="none"/></g>')
        lab = (f'<g class="fade" style="--d:{d:.2f}s"><text x="{(x0s + a * STEP + x0s + b * STEP + CW) / 2:g}" y="{y + 54}" text-anchor="middle" font-size="13" font-weight="600" fill="{col}">'
               f'{esc(S[a] + (" = " if S[a] == S[b] else " ≠ ") + S[b])}</text></g>')
        if m < len(pairs) - 1:  # the next pair's label takes this one's place
            lab = f'<g class="out" style="--d:{d + 0.65:.2f}s">{lab}</g>'
        ce.append(lab)
    ce.append(check_chip(22, y + 24, ok, t + 0.7 * len(pairs)))
ce.append(caption("Keep the longest that passes: abba.", t5_two + 1.5, y=292))
figs["CheckEvery"] = "\n".join(ce)

# ---------- The cost of testing every stretch ----------
T6 = "Every stretch is checked from scratch."
t6_half = at(T6, "half", default=2.0)
t6_eight = at(T6, "eighty", default=8.0)
t6_worse = at(T6, "Worse", default=11.0)
t6_again = at(T6, "again", 1, default=15.0)
t6_alone = at(T6, "own", default=19.0)
X6 = x0_for(4, 40, 6)
cc = [txt(180, 24, "worst case: 1,000 equal letters", 13, MUT, cls="fade", d=0.1),
      f'<g class="up" style="--d:{t6_half:.2f}s"><rect x="8" y="36" width="344" height="40" rx="10" fill="{P}"/>'
      f'<text x="22" y="62" font-size="14" fill="{MUT}">stretches</text>'
      f'<text x="338" y="62" text-anchor="end" class="code" font-size="18" font-weight="600" fill="{LW}">{CELLS:,}</text></g>',
      f'<g class="up" style="--d:{t6_eight:.2f}s"><rect x="8" y="84" width="344" height="40" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
      f'<text x="22" y="110" font-size="14" fill="{MUT}">comparisons</text>'
      f'<text x="338" y="110" text-anchor="end" class="code" font-size="18" font-weight="600" fill="{CORAL}">{WORST:,}</text></g>',
      f'<g class="fade" style="--d:{t6_worse:.2f}s"><rect x="8" y="140" width="344" height="144" rx="12" fill="{P}"/></g>',
      txt(180, 164, "testing abba", 13, MUT, cls="fade", d=t6_worse),
      f'<g class="fade" style="--d:{t6_worse:.2f}s">{row(176, "abba", ["on"] * 4, w=40, h=40, x0=X6)}</g>']
for i in (0, 3):
    cc.append(cell(X6 + i * STEP, 176, 40, 40, AB[i], "hit", cls="fade", d=t6_worse + 1.0))
cc.append(txt(180, 238, "1  compare the ends: a = a ✓", 14, LW, extra=' font-weight="600"', cls="fade", d=t6_worse + 1.0))
for i in (1, 2):
    cc.append(f'<rect class="fade" style="--d:{t6_again:.2f}s" x="{X6 + i * STEP - 3:g}" y="173" width="46" height="46" rx="9" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>')
cc.append(txt(180, 260, "2  test bb again", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t6_again))
cc.append(txt(180, 278, "but bb was already tested alone", 13, MUT, cls="fade", d=t6_alone))
figs["CheckCost"] = "\n".join(cc)

# ---------- The key idea: ends match + inside is yes ----------
T7 = "Matching ends around a palindrome make a palindrome."
t7_first = at(T7, "first", default=7.0)
t7_inside = at(T7, "inside", default=10.0)
t7_level = at(T7, "Level", default=13.0)
t7_eve = at(T7, "eve", default=17.0)
t7_save = at(T7, "save", default=20.0)
LV = "level"
X7 = x0_for(5, 36, 6)
ST7 = 42
ky = [txt(X7 + 5 * ST7 + 8, 52, "level", 13, MUT, anchor="start", cls="fade", d=0.3)]
ky.append(f'<g class="up" style="--d:.2s">{row(30, LV, ["on"] * 5, w=36, h=40, x0=X7)}</g>')
for i in (0, 4):
    ky.append(cell(X7 + i * ST7, 30, 36, 40, LV[i], "hit", cls="fade", d=t7_first))
ky.append(arc(X7 + 18, X7 + 4 * ST7 + 18, 8, 30, t7_first + 0.3, badge=False))
ky.append(txt(X7 + 5 * ST7 + 8, 70, "ends match", 13, LIME, anchor="start", cls="fade", d=t7_first + 0.5))
ky.append(f'<g class="up" style="--d:{t7_inside:.2f}s">{row(100, "eve", ["hit"] * 3, w=36, h=40, x0=X7 + ST7)}</g>')
ky.append(txt(X7 + 5 * ST7 + 8, 125, "inside: eve ✓", 13, LIME, anchor="start", cls="fade", d=t7_inside + 0.3))
ky.append(f'<path class="draw" style="--d:{t7_inside:.2f}s" pathLength="1" d="M{X7 + ST7 * 2 + 18:g} 74 V96 m-6 -7 l6 7 l6 -7" fill="none" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>')
ky.append(f'<g class="up" style="--d:{t7_eve:.2f}s">{row(170, "v", ["hit"], w=36, h=40, x0=X7 + 2 * ST7)}</g>')
ky.append(f'<path class="draw" style="--d:{t7_eve:.2f}s" pathLength="1" d="M{X7 + ST7 * 2 + 18:g} 144 V166 m-6 -7 l6 7 l6 -7" fill="none" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>')
ky.append(txt(X7 + 5 * ST7 + 8, 195, "one letter ✓", 13, LIME, anchor="start", cls="fade", d=t7_eve + 0.3))
ky.append(f'<g class="up" style="--d:{t7_save:.2f}s"><rect x="8" y="230" width="344" height="54" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          f'<text x="180" y="254" text-anchor="middle" font-size="15" font-weight="600" fill="{LW}">ends match + inside is yes</text>'
          f'<text x="180" y="274" text-anchor="middle" font-size="15" font-weight="600" fill="{LIME}">= this stretch is yes</text></g>')
figs["KeyIdea"] = "\n".join(ky)

# ---------- Why it works: the shortest stretches ----------
T8 = "The shortest stretches have nothing inside."
t8_one = at(T8, "One", default=1.5)
t8_two = at(T8, "Two", default=4.5)
t8_three = at(T8, "Only", default=11.0)
ti = []
for k, (lab, sub, t) in enumerate([("1 letter", "always yes", t8_one), ("2 letters", "yes when equal", t8_two), ("3 or more", "ends equal and inside yes", t8_three)]):
    y = 12 + k * 94
    ti.append(f'<g class="up" style="--d:{max(t - 0.4, 0.1):.2f}s"><rect x="8" y="{y}" width="344" height="84" rx="12" fill="{P}"/>'
              f'<text x="22" y="{y + 32}" font-size="16" font-weight="600" fill="{LW}">{lab}</text>'
              f'<text x="22" y="{y + 56}" font-size="13" fill="{LIME}">{sub}</text></g>')
ti.append(f'<g class="pop" style="--d:{t8_one:.2f}s">{cell(250, 34, 40, 40, "a", "hit", 18)}</g>')
ti.append(check_chip(318, 62, True, t8_one + 0.4, 22))
ti.append(f'<g class="pop" style="--d:{t8_two:.2f}s">{cell(190, 128, 34, 34, "b", "hit", 16)}{cell(226, 128, 34, 34, "b", "hit", 16)}</g>')
ti.append(f'<g class="pop" style="--d:{t8_two + 0.7:.2f}s">{cell(270, 128, 34, 34, "a", "bad", 16)}{cell(306, 128, 34, 34, "b", "bad", 16)}</g>')
ti.append(txt(225, 180, "equal", 12, LIME, cls="fade", d=t8_two + 0.4))
ti.append(txt(305, 180, "differ", 12, CORAL, cls="fade", d=t8_two + 1.1))
ti.append(f'<g class="pop" style="--d:{t8_three:.2f}s">{cell(190, 222, 34, 34, "a", "hit", 16)}{cell(226, 222, 34, 34, "b", "on", 16)}{cell(262, 222, 34, 34, "a", "hit", 16)}</g>')
ti.append(f'<rect class="pop" style="--d:{t8_three + 0.9:.2f}s" x="223" y="219" width="40" height="40" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>')
ti.append(txt(307, 244, "read it", 13, LIME, anchor="start", cls="fade", d=t8_three + 1.0))
figs["TinyStretches"] = "\n".join(ti)

# ---------- The grid (table) ----------
GX, GY, GS, GP = 112, 66, 32, 3
GST = GS + GP
TT = table_trace(S)
YES = {(i, j) for i, j, ok in TT if ok}
assert YES == {(0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (2, 3), (1, 4)}
OK = {(i, j): ok for i, j, ok in TT}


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


# ---------- The walk 1: sizes one to three ----------
T9 = "Fill the grid, shortest stretches first."
w1 = dict(s1=at(T9, "Size", 1, default=4.5), every=at(T9, "Every", default=6.0), s2=at(T9, "Size", 2, default=10.0),
          only=at(T9, "Only", default=13.0), s3=at(T9, "Size", 3, default=16.0), fail=at(T9, "fail", default=18.5))
tw = [grid_base()]
for k in range(6):
    tw.append(grid_cell(k, k, True, w1["every"] + 0.18 * k))
size2 = [(i, i + 1) for i in range(5)]
for k, (i, j) in enumerate(size2):
    if (i, j) in YES:
        tw.append(grid_cell(i, j, True, w1["only"]))
    else:
        tw.append(grid_cell(i, j, False, w1["s2"] + 0.2 * k))
for k, (i, j) in enumerate([(i, i + 2) for i in range(4)]):
    tw.append(grid_cell(i, j, False, w1["s3"] + 0.25 * k))
tw.append(swap_text(52, 130, ["size 1", "size 2", "size 3"], [w1["s1"], w1["s2"], w1["s3"]], fs=18, fill=LIME, code=False))
tw.append(swap_text(52, 154, ["all yes", "five stretches", "only bb is yes", "ends differ"], [w1["every"], w1["s2"], w1["only"], w1["s3"] + 0.3], fs=13, fill=LW, code=False))
tw.append(caption("One cell per stretch.", w1["fail"] + 1.6, y=292, color=MUT))
figs["TableWalk"] = "\n".join(tw)

# ---------- The walk 2: sizes four to six ----------
T10 = "Longer stretches read the cell inside."
w2 = dict(s4=at(T10, "Size", 1, default=1.5), cabb=at(T10, "Cabb", default=3.5), bbad=at(T10, "bbad", default=5.0), abba=at(T10, "Abba", default=6.5),
          inside=at(T10, "inside", 2, default=9.0), so=at(T10, "So", default=11.0), s56=at(T10, "Sizes", default=13.0), longest=at(T10, "longest", default=17.0))
tl = [grid_base(show_axes=False)]
for i, j, ok in TT:
    if j - i + 1 <= 3 and ok:
        tl.append(grid_cell(i, j, True))
    elif j - i + 1 <= 3:
        tl.append(grid_cell(i, j, False))
tl.append(grid_cell(0, 3, False, w2["cabb"]))
tl.append(grid_cell(2, 5, False, w2["bbad"]))
# abba: ring, then an arrow to bb, then filled
cx_a, cy_a = gcentre(1, 4)
cx_b, cy_b = gcentre(2, 3)
tl.append(f'<rect class="pop" style="--d:{w2["abba"]:.2f}s" x="{gx(4) - 2}" y="{gy(1) - 2}" width="{GS + 4}" height="{GS + 4}" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>')
tl.append(f'<rect class="pop" style="--d:{w2["inside"]:.2f}s" x="{gx(3) - 3}" y="{gy(2) - 3}" width="{GS + 6}" height="{GS + 6}" rx="7" fill="none" stroke="{LW}" stroke-width="2.5"/>')
tl.append(f'<path class="draw" style="--d:{w2["inside"] + 0.1:.2f}s" pathLength="1" d="M{cx_a - 6:g} {cy_a + 6:g} L{cx_b + 8:g} {cy_b - 8:g} m-1 -9 l-7 9 l9 4" fill="none" stroke="{LW}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
tl.append(grid_cell(1, 4, True, w2["so"], cls="pop"))
for k, (i, j) in enumerate([(0, 4), (1, 5), (0, 5)]):
    tl.append(grid_cell(i, j, False, w2["s56"] + 0.3 * k))
tl.append(f'<rect class="pop" style="--d:{w2["longest"]:.2f}s" x="{gx(4) - 3}" y="{gy(1) - 3}" width="{GS + 6}" height="{GS + 6}" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/>')
tl.append(swap_text(52, 130, ["size 4", "size 5, 6"], [w2["s4"], w2["s56"]], fs=18, fill=LIME, code=False))
tl.append(swap_text(52, 154, ["reads bb ✓", "ends differ"], [w2["abba"], w2["s56"]], fs=13, fill=LW, code=False))
tl.append(f'<text class="pop code" style="--d:{w2["longest"]:.2f}s" x="52" y="200" text-anchor="middle" font-size="22" font-weight="600" fill="{LIME}">abba</text>')
tl.append(caption("The longest yes is abba.", w2["longest"] + 0.8, y=292))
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


CODE_T = [
    (0, [("def ", K), ("longest_palindrome_table(s):", W)]),
    (1, [("n = len(s)", W)]),
    (1, [("pal = [[", W), ("False", CORAL), ("] * n ", W), ("for ", K), ("_ ", W), ("in ", K), ("range(n)]", W)]),
    (1, [("start, best = 0, 1", W)]),
    (1, [("for ", K), ("size ", W), ("in ", K), ("range(1, n + 1):", W)]),
    (2, [("for ", K), ("i ", W), ("in ", K), ("range(n - size + 1):", W)]),
    (3, [("j = i + size - 1", W)]),
    (3, [("if ", K), ("s[i] != s[j]:", W)]),
    (4, [("continue", K)]),
    (3, [("if ", K), ("size < 3 ", W), ("or ", K), ("pal[i + 1][j - 1]:", W)]),
    (4, [("pal[i][j] = ", W), ("True", LIME)]),
    (4, [("if ", K), ("size > best:", W)]),
    (5, [("start, best = i, size", LIME)]),
    (1, [("return ", K), ("s[start:start + best]", W)]),
]
check_code(CODE_T, ["longest_palindrome_table"])
T11 = "One cell per stretch, filled shortest first."
c1 = [((1, 3), at(T11, "Make", default=1.5)), ((4, 6), at(T11, "Go", default=5.0)), ((7, 8), at(T11, "differ", default=9.5)),
      ((9, 10), at(T11, "under", default=12.5)), ((11, 12), at(T11, "Keep", default=17.0))]


def bars_for(cues, lh=18, hl_pad=4):
    def make(ys):
        out = []
        for k, ((a, b), t) in enumerate(cues):
            y = ys[a] - 14
            hgt = ys[b] - ys[a] + lh - 2
            rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{hgt}" rx="4" fill="{MID}" opacity=".9"/>'
            if k < len(cues) - 1:
                rect = f'<g class="out" style="--d:{cues[k + 1][1] - 0.05:.2f}s">{rect}</g>'
            out.append(rect)
        return out
    return make


figs["CodeTable"] = code_window(CODE_T, under=bars_for(c1))[0]

CODE_G = [
    (0, [("def ", K), ("expand(s, left, right):", W)]),
    (1, [("while ", K), ("left >= 0 ", W), ("and ", K), ("right < len(s):", W)]),
    (2, [("if ", K), ("s[left] != s[right]:", W)]),
    (3, [("break", K)]),
    (2, [("left, right = left - 1, right + 1", W)]),
    (1, [("return ", K), ("left + 1, right - left - 1", W)]),
    (0, [("def ", K), ("longest_palindrome(s):", W)]),
    (1, [("start, best = 0, 1", W)]),
    (1, [("for ", K), ("i ", W), ("in ", K), ("range(len(s)):", W)]),
    (2, [("for ", K), ("j ", W), ("in ", K), ("(i, i + 1):", W)]),
    (3, [("begin, size = expand(s, i, j)", W)]),
    (3, [("if ", K), ("size > best:", W)]),
    (4, [("start, best = begin, size", LIME)]),
    (1, [("return ", K), ("s[start:start + best]", W)]),
]
check_code(CODE_G, ["expand", "longest_palindrome"])
T12 = "Grow outward, and keep the longest."
c2 = [((0, 0), at(T12, "Expand", default=1.0)), ((1, 4), at(T12, "While", default=5.0)), ((5, 5), at(T12, "Then", default=11.0)),
      ((8, 9), at(T12, "loop", default=15.0)), ((10, 12), at(T12, "keeps", default=22.0))]
figs["CodeGrow"] = code_window(CODE_G, under=bars_for(c2), gaps={6: 8})[0]

# ---------- The cost of the grid ----------
T13 = "Far fewer steps, but a big grid."
t13_fills = at(T13, "fills", default=3.0)
t13_eighty = at(T13, "eighty", default=7.0)
t13_holds = at(T13, "holds", default=10.0)
t13_most = at(T13, "most", default=14.0)
t13_grew = at(T13, "grew", default=17.0)
tc = [txt(180, 22, "1,000 equal letters, worst case", 13, MUT, cls="fade", d=0.1),
      txt(16, 48, "testing every stretch: comparisons", 13, MUT, anchor="start", cls="fade", d=t13_eighty - 0.4),
      bar(16, 56, 328, 18, CORAL, t13_eighty),
      txt(344, 92, f"{WORST:,}", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t13_eighty + 0.8),
      txt(16, 118, "the grid: cells filled", 13, MUT, anchor="start", cls="fade", d=t13_fills - 0.3),
      bar(16, 126, 3, 18, LIME, t13_fills),
      txt(28, 141, f"{CELLS:,}", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t13_fills + 0.6)]
SQ, SX, SY = 112, 24, 166
tc.append(f'<g class="fade" style="--d:{t13_holds:.2f}s"><rect x="{SX}" y="{SY}" width="{SQ}" height="{SQ}" rx="6" fill="{MID}"/>'
          f'<path d="M{SX} {SY} H{SX + SQ} V{SY + SQ} Z" fill="{LIME}"/></g>')
tc.append(txt(SX + SQ + 20, SY + 28, "the grid holds", 14, LW, anchor="start", cls="fade", d=t13_holds))
tc.append(txt(SX + SQ + 20, SY + 52, "1,000,000 cells", 17, LW, anchor="start", extra=' font-weight="600" class="code"'.replace(' class="code"', ''), cls="fade", d=t13_holds + 0.3))
tc.append(txt(SX + SQ + 20, SY + 82, f"{CELLS:,} ever filled", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t13_most))
tc.append(txt(SX + SQ + 20, SY + 104, "the rest never used", 14, MUT, anchor="start", cls="fade", d=t13_most + 0.4))
figs["TableCost"] = "\n".join(tc)

# ---------- Another way: grow from a middle ----------
T14 = "Grow each palindrome outward from its middle."
t14_pick = at(T14, "pick", default=5.0)
t14_step = at(T14, "step", default=7.0)
t14_match = at(T14, "match", default=9.5)
t14_letter = at(T14, "letter", 2, default=11.0)
t14_gap = at(T14, "gap", default=13.0)
t14_two = at(T14, "two", 3, default=17.0)
CW2, ST2 = 26, 30
XL, XA = 20, 210
fm = [txt(XL + 73, 50, "level", 14, MUT, extra=' class="code"'.replace(' class="code"', ''), cls="fade", d=0.2),
      txt(XA + 58, 50, "abba", 14, MUT, cls="fade", d=0.2)]
RYS = [66, 108, 150]
rows_level = [("v", [2]), ("eve", [1, 2, 3]), ("level", [0, 1, 2, 3, 4])]
rows_abba = [(None, []), ("bb", [1, 2]), ("abba", [0, 1, 2, 3])]
times = [t14_pick, t14_step, t14_match]
for r in range(3):
    y = RYS[r]
    word, cols = rows_level[r]
    for ch, c in zip(word, cols):
        new = (r == 0) or c in (cols[0], cols[-1]) and r > 0
        fm.append(cell(XL + c * ST2, y, CW2, 34, ch, "hit" if new else "on", 15, cls="pop" if new else "fade", d=times[r]))
    word, cols = rows_abba[r]
    if word:
        for ch, c in zip(word, cols):
            new = c in (cols[0], cols[-1]) if r == 2 else True
            fm.append(cell(XA + c * ST2, y, CW2, 34, ch, "hit" if new else "on", 15, cls="pop" if new else "fade", d=times[r]))
    else:  # a gap has no letter yet: a small diamond between the two middle cells
        fm.append(f'<path class="pop" style="--d:{times[r]:.2f}s" d="M{XA + 2 * ST2 - 2:g} {y + 17} l-7 -9 l-7 9 l7 9 z" fill="{LIME}"/>')
# outward arrows on the last row
fm.append(f'<g class="fade" style="--d:{t14_match:.2f}s"><text x="{XL - 8}" y="{RYS[2] + 24}" text-anchor="middle" font-size="16" font-weight="600" fill="{LIME}">←</text>'
          f'<text x="{XL + 4 * ST2 + CW2 + 8}" y="{RYS[2] + 24}" text-anchor="middle" font-size="16" font-weight="600" fill="{LIME}">→</text></g>')
fm.append(f'<g class="pop" style="--d:{t14_letter:.2f}s">{ptr_up(XL + 2 * ST2 + 13, 196, "middle: a letter", LIME)}</g>')
fm.append(f'<g class="pop" style="--d:{t14_gap:.2f}s">{ptr_up(XA + 2 * ST2 - 2, 196, "middle: a gap", LIME)}</g>')
fm.append(caption("Two pointers, moving apart.", t14_two, y=284))
figs["FromMiddle"] = "\n".join(fm)

# ---------- Walk: grow from the gap between the two bs ----------
T15 = "Grow from the gap between the two bs."
g = dict(start=at(T15, "start", default=2.5), m1=at(T15, "match", 1, default=5.0), out1=at(T15, "out", 1, default=6.5),
         m2=at(T15, "match", 2, default=8.0), out2=at(T15, "out", 2, default=10.0), meets=at(T15, "meets", default=12.0),
         differ=at(T15, "differ", default=13.5), stop=at(T15, "stop", default=14.5), abba=at(T15, "abba", default=17.0))
x0g = x0_for(N)
GRY = 86
gw = [txt(180, 28, "cabbad", 15, MUT, extra=' class="code"'.replace(' class="code"', ''), cls="fade", d=0.1), f'<g class="up" style="--d:.2s">{row(GRY, S, h=44, fs=20)}</g>']
gw.append(cell(x0g + 2 * STEP, GRY, CW, 44, "b", "hit", 20, cls="fade", d=g["m1"]))
gw.append(cell(x0g + 3 * STEP, GRY, CW, 44, "b", "hit", 20, cls="fade", d=g["m1"]))
for i in (1, 4):
    gw.append(cell(x0g + i * STEP, GRY, CW, 44, S[i], "hit", 20, cls="fade", d=g["m2"]))
for i in (0, 5):
    gw.append(f'<g class="fade" style="--d:{g["differ"]:.2f}s"><g class="shake" style="--d:{g["differ"]:.2f}s">{cell(x0g + i * STEP, GRY, CW, 44, S[i], "bad", 20)}</g></g>')
hops_l = [(g["out1"] - 0.2, STEP), (g["out2"] - 0.2, STEP)]       # offsets still to travel, in time order
hops_r = [(g["out1"] - 0.2, -STEP), (g["out2"] - 0.2, -STEP)]
gw.append(walk(f'<g class="pop" style="--d:{g["start"]:.2f}s">{ptr_up(cxn(0, N), GRY + 50, "left")}</g>', hops_l))
gw.append(walk(f'<g class="pop" style="--d:{g["start"]:.2f}s">{ptr_down(cxn(5, N), GRY - 6, "right")}</g>', hops_r))
gw.append(f'<rect class="fade" style="--d:.3s" x="30" y="188" width="300" height="52" rx="12" fill="{P}"/>')
gw.append(swap_text(180, 220, ["start on the two bs", "b = b ✓", "a = a ✓", "c ≠ d ✗ stop", "abba, four letters"],
                    [0.3, g["m1"], g["m2"], g["differ"], g["abba"]], fs=16, fills=[MUT, LIME, LIME, CORAL, LIME], code=False))
gw.append(f'<path class="draw" style="--d:{g["abba"]:.2f}s" pathLength="1" d="M{x0g + STEP - 4:g} {GRY + 56} v8 H{x0g + 4 * STEP + CW + 4:g} v-8" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
gw.append(caption("Grown outward: abba.", g["abba"] + 1.2, y=284))
figs["GrowWalk"] = "\n".join(gw)

# ---------- Walk: every middle ----------
T16 = "Try every middle, letters and gaps."
a = dict(eleven=at(T16, "eleven", default=3.0), each=at(T16, "Each", default=7.5), letter=at(T16, "letter", 1, default=10.0),
         gap=at(T16, "gap", 1, default=12.5), except_=at(T16, "except", default=15.5), best=at(T16, "best", default=19.0))
MR = middle_reach(S)
assert [size for _, size in MR] == [1, 0, 1, 0, 1, 4, 1, 0, 1, 0, 1]
CWD, CST = 28, 31
XM = (360 - 11 * CST + 3) / 2
am = [txt(180, 24, "every middle of cabbad", 13, MUT, cls="fade", d=0.1)]
BASE = 92
for k in range(11):
    cxk = XM + k * CST + CWD / 2
    if k % 2 == 0:
        am.append(cell(cxk - CWD / 2, 36, CWD, 34, S[k // 2], "on", 16, cls="up", d=0.2 + 0.05 * k))
    else:
        am.append(f'<path class="fade" style="--d:{a["eleven"]:.2f}s" d="M{cxk:g} 46 l5 7 l-5 7 l-5 -7 z" fill="{MUT}"/>')
    am.append(f'<line class="fade" style="--d:{a["eleven"]:.2f}s" x1="{cxk:g}" y1="76" x2="{cxk:g}" y2="{BASE - 4}" stroke="{MID}" stroke-width="2" stroke-dasharray="3 3"/>')
for k, (st, size) in enumerate(MR):
    cxk = XM + k * CST + CWD / 2
    if k % 2 == 0:
        t = a["letter"] + 0.15 * (k // 2)
    elif k == 5:
        t = a["except_"]
    else:
        t = a["gap"] + 0.2 * (k // 2 if k < 5 else k // 2 - 1)
    lime = size == 4
    col = LIME if lime else MUT
    h_ = max(size * 30, 3)
    am.append(f'<g class="up" style="--d:{t:.2f}s"><rect x="{cxk - 9:g}" y="{BASE}" width="18" height="{h_}" rx="4" fill="{col if size else MID}"/>'
              f'<text x="{cxk:g}" y="{BASE + h_ + 18}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{LIME if lime else LW}">{size}</text></g>')
am.append(txt(180, 252, "6 letters + 5 gaps = 11 middles", 14, LW, extra=' font-weight="600"', cls="fade", d=a["eleven"]))
am.append(txt(180, 272, "bar = size of the palindrome found", 12, MUT, cls="fade", d=a["each"]))
am.append(caption("Best: the gap between the bs, abba.", a["best"], y=292))
figs["AllMiddles"] = "\n".join(am)

# ---------- Watch out: gaps matter ----------
T17 = "A gap is a middle too."
w = dict(letters=at(T17, "letters", default=1.5), fails=at(T17, "fails", default=7.0), single=at(T17, "single", default=11.0),
         gap=at(T17, "gap", 2, default=13.0), abba=at(T17, "abba", default=17.0))
gm = [txt(180, 22, "grow only from the letter b", 13, MUT, cls="fade", d=w["letters"] - 0.5),
      f'<g class="up" style="--d:{w["letters"] - 0.5:.2f}s">{row(32, S, h=40, fs=18)}</g>',
      cell(x0g + 2 * STEP, 32, CW, 40, "b", "hit", 18, cls="fade", d=w["letters"]),
      f'<g class="fade" style="--d:{w["fails"]:.2f}s"><g class="shake" style="--d:{w["fails"]:.2f}s">{cell(x0g + 1 * STEP, 32, CW, 40, "a", "bad", 18)}{cell(x0g + 3 * STEP, 32, CW, 40, "b", "bad", 18)}</g></g>',
      swap_text(180, 104, ["b alone: size 1", "a ≠ b ✗ stop at size 1"], [w["letters"], w["fails"]], fs=15, fills=[LW, CORAL], code=False),
      f'<line x1="40" y1="128" x2="320" y2="128" stroke="{MID}" stroke-width="2" stroke-dasharray="5 5"/>',
      txt(180, 154, "grow from the gap between the bs", 13, MUT, cls="fade", d=w["gap"] - 0.5),
      f'<g class="up" style="--d:{w["gap"] - 0.5:.2f}s">{row(164, S, h=40, fs=18)}</g>']
for i in (2, 3):
    gm.append(cell(x0g + i * STEP, 164, CW, 40, S[i], "hit", 18, cls="fade", d=w["gap"]))
for i in (1, 4):
    gm.append(cell(x0g + i * STEP, 164, CW, 40, S[i], "hit", 18, cls="fade", d=w["abba"] - 0.8))
gm.append(swap_text(180, 236, ["bb: size 2", "abba ✓ size 4"], [w["gap"], w["abba"] - 0.8], fs=15, fills=[LW, LIME], code=False))
gm.append(caption("Skip the gaps, and abba is missed.", w["abba"] + 1.0, y=284, color=CORAL))
figs["GapsMatter"] = "\n".join(gm)

# ---------- The final cost ----------
T18 = "Same steps in the worst case, and no grid."
k = dict(thousand=at(T18, "thousand", default=2.5), holds=at(T18, "holds", default=8.0), none=at(T18, "none", default=10.0),
         ordinary=at(T18, "ordinary", default=12.0), manacher=at(T18, "Manacher's", default=16.0))
co = [txt(180, 20, "1,000 equal letters: steps", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
for r, (lab, val, col, t) in enumerate([("test every stretch", WORST, CORAL, 0.4), ("the grid", CELLS, LIME, k["thousand"]), ("grow from the middle", CELLS, LIME, k["thousand"] + 0.4)]):
    y = 40 + r * 46
    wd = max(328 * val / WORST, 3)
    co.append(txt(16, y + 10, lab, 13, MUT, anchor="start", cls="fade", d=t))
    co.append(bar(16, y + 16, wd, 16, col, t + 0.1))
    co.append(txt(344 if r == 0 else 30 + wd, y + 10 if r == 0 else y + 29, f"{val:,}", 14, col, anchor="end" if r == 0 else "start", extra=' font-weight="600"', cls="fade", d=t + 0.6))
co.append(f'<g class="up" style="--d:{k["holds"]:.2f}s"><rect x="8" y="182" width="344" height="48" rx="10" fill="{P}"/>'
          f'<text x="22" y="204" font-size="13" fill="{MUT}">memory</text>'
          f'<text x="22" y="222" font-size="14" font-weight="600" fill="{CORAL}">grid: 1,000,000 cells</text>'
          f'<text x="338" y="222" text-anchor="end" font-size="14" font-weight="600" fill="{LIME}">growing: none</text></g>')
co.append(txt(180, 252, "ordinary text: growing stops almost at once", 13, LW, cls="fade", d=k["ordinary"]))
co.append(txt(180, 274, "Manacher's algorithm: linear time", 13, MUT, cls="fade", d=k["manacher"]))
figs["Cost"] = "\n".join(co)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
