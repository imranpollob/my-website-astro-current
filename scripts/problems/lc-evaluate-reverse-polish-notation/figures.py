"""Generate the lc-evaluate-reverse-polish-notation short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-evaluate-reverse-polish-notation/figures.py src/components/shorts/figures/lc-evaluate-reverse-polish-notation
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import OPS, reduce_cost, reduce_rounds, trace  # noqa: E402

SLUG = "lc-evaluate-reverse-polish-notation"
OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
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
        print("WARNING default timing used:", title, word, n, file=sys.stderr)
    return default


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def show(s):
    """A token or number as a figure shows it: a real minus sign, and times and divide signs."""
    s = str(s)
    return {"-": "−", "*": "×", "/": "÷"}.get(s, s.replace("-", "−"))


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink, edge = {"on": (LW, G, None), "off": (MID, MUT, None), "hit": (LIME, G, None), "bad": (CORAL, INK, None),
                       "panel": (P, LW, None), "op": (P, LIME, LIME)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{edge}" stroke-width="2"' if edge else ""
    mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(show(v))}</text>')
    return f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"{stroke}/>{mark}</g>'


def kind(t):
    return "op" if t in OPS else "on"


def x0_for(n, w, gap):
    return (360 - (n * w + (n - 1) * gap)) / 2


def row(y, toks, w=40, gap=6, h=40, fs=18, states=None, cls="", d=None):
    """A row of token cells: numbers are light, operators are outlined."""
    states = states or [kind(t) for t in toks]
    x0 = x0_for(len(toks), w, gap)
    body = "".join(cell(x0 + i * (w + gap), y, w, h, t, s, fs) for i, (t, s) in enumerate(zip(toks, states)))
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>' if cls else body


def caption(text, d, y=282, color=LIME, fs=15):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=(), indent=16):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']
    out += list(under)  # highlight bars: above the panel, below the code text
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 37 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.05 * i:.2f}s" x="{20 + indent * ind}" y="{y:g}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def walk(inner, hops):
    """Wrap inner so it starts sum(dx) away and steps into place. hops: (delay, dx) in time order."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out


def timed(el, t_in, t_out=None, cls="fade"):
    """el appears at t_in and, when t_out is given, leaves at t_out."""
    g = f'<g class="{cls}" style="--d:{t_in:.2f}s">{el}</g>'
    if t_out is not None:
        g = f'<g class="out" style="--d:{t_out:.2f}s">{g}</g>'
    return g


def fly(el, t_in, dx, dy, t_out=None):
    """el appears at t_in, flying from (dx, dy) away into its place."""
    return timed(f'<g class="move" style="--d:{t_in:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{el}</g>', t_in, t_out)


def ptr_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-7 10 h14 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 24}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def bracket(xa, xb, y, d, color=LIME, label=None, up=False):
    """A square bracket under (or over) the cells from xa to xb, drawn at time d."""
    h = -9 if up else 9
    out = (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{xa:g} {y} v{h} H{xb:g} v{-h}" fill="none" stroke="{color}" '
           f'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    if label:
        ly = y + h + (-7 if up else 17)
        out += txt((xa + xb) / 2, ly, label, 13, color, cls="fade", d=d + 0.3)
    return out


figs = {}
MAIN = "20 9 4 - / 3 *".split()
EV = trace(MAIN)
ANSWER = EV[-1][2][0]
assert ANSWER == 12

# ---------- Cover: the list and its value, no technique ----------
figs["Cover"] = "\n".join([
    txt(180, 52, "work out the value", 15, MUT, cls="fade", d=0.1),
    row(78, MAIN, w=42, gap=6, h=52, fs=21, cls="up", d=0.3),
    txt(180, 162, "each operator comes after its numbers", 13, MUT, cls="fade", d=0.7),
    f'<path class="draw" style="--d:1.00s" pathLength="1" d="M180 176 v22 m-7 -8 l7 8 l7 -8" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
    f'<text class="pop code" style="--d:1.40s" x="180" y="262" text-anchor="middle" font-size="56" font-weight="600" fill="{LIME}">{ANSWER}</text>',
])

# ---------- The problem: the operator moves from the middle to the end ----------
T2 = "The operator comes after its two numbers."
t_usual = at(T2, "usually", default=1.0)
t_here = at(T2, "here", default=4.5)
t_after = at(T2, "after", 2, default=6.0)
t_seven = at(T2, "thirteen", default=8.0)
CW2, G2 = 52, 10
X2 = x0_for(3, CW2, G2)
two = [txt(180, 34, "usual writing: operator in the middle", 13, MUT, cls="fade", d=0.2)]
two.append(timed(row(46, ["4", "+", "9"], w=CW2, gap=G2, h=50, fs=24), t_usual))
two.append(txt(180, 148, "Reverse Polish Notation: operator last", 13, LIME, cls="fade", d=t_here))
two.append(timed(cell(X2, 160, CW2, 50, "4", "on", 24), t_here + 0.3))
two.append(fly(cell(X2 + CW2 + G2, 160, CW2, 50, "9", "on", 24), t_here + 0.3, CW2 + G2, 0))
two.append(timed(f'<g class="move" style="--d:{t_after:.2f}s;--dx:{-(CW2 + G2)}px;--dy:-114px">{cell(X2 + 2 * (CW2 + G2), 160, CW2, 50, "+", "op", 24)}</g>', t_after))
two.append(bracket(X2 + 4, X2 + 2 * CW2 + G2 - 4, 218, t_after + 1.0, label="its two numbers"))
two.append(f'<text class="pop code" style="--d:{t_seven:.2f}s" x="180" y="284" text-anchor="middle" font-size="24" font-weight="600" fill="{LIME}">both mean 13</text>')
figs["TheProblem"] = "\n".join(two)

# ---------- The problem: a result feeds the next operator ----------
T3 = "A result can feed the next operator."
NEST = "8 2 3 + *".split()
assert reduce_rounds(NEST) == [NEST, ["8", "5", "*"], ["40"]]
t_plus = at(T3, "plus", 2, default=4.0)
t_five = at(T3, "five", default=5.5)
t_times = at(T3, "times", 2, default=7.5)
t_forty = at(T3, "forty", default=9.0)
t_br = at(T3, "brackets", default=11.0)
CW3, G3 = 46, 8
X3 = x0_for(5, CW3, G3)
three = [row(20, NEST, w=CW3, gap=G3, h=44, fs=21, cls="up", d=0.3)]
three.append("".join(timed(cell(X3 + i * (CW3 + G3), 20, CW3, 44, NEST[i], "hit", 21), t_plus) for i in (1, 2, 3)))
three.append(bracket(X3 + (CW3 + G3) + 4, X3 + 3 * (CW3 + G3) + CW3 - 4, 70, t_plus + 0.2, label="2 + 3"))
Y_R2 = 112
x2r = x0_for(3, CW3, G3)
three.append(timed(cell(x2r, Y_R2, CW3, 44, "8", "on", 21) + cell(x2r + 2 * (CW3 + G3), Y_R2, CW3, 44, "*", "op", 21), t_five))
three.append(fly(cell(x2r + CW3 + G3, Y_R2, CW3, 44, "5", "hit", 21), t_five, 0, -80))
three.append(bracket(x2r + 4, x2r + 2 * (CW3 + G3) + CW3 - 4, 162, t_times, label="8 × 5"))
three.append(fly(cell(180 - CW3 / 2, 204, CW3, 44, "40", "hit", 21), t_forty, 0, -60))
three.append(caption("usual writing: 8 × (2 + 3). No brackets above.", t_br, color=MUT, fs=14))
figs["ResultFeeds"] = "\n".join(three)

# ---------- The rules ----------
T4 = "Up to ten thousand tokens."
rules = [("1 to 10,000 tokens", "reading it over and over adds up", 0.3),
         ("numbers: −200 to 200", "a minus sign can belong to a number", at(T4, "Numbers", default=3.5)),
         ("the list is always valid", "every operator has two values to use", at(T4, "valid", default=8.5)),
         ("no divide by zero", "and every value fits in 32 bits", at(T4, "zero", default=11.0))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 6 + k * 64
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="56" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 24}" class="code" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 45}" font-size="13" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("Aim to read each token once.", at(T4, "once", default=14.0), y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- The rules: division cuts toward zero, on a number line ----------
T5 = "Division cuts toward zero."
t_exact = at(T5, "point", default=5.0)
t_three = at(T5, "three", 2, default=7.0)
t_four = at(T5, "four", default=10.0)


def nx(v):
    return 320 + v * 70  # -4 at 40, 0 at 320


five = [f'<text class="fade code" style="--d:.2s" x="180" y="38" text-anchor="middle" font-size="24" font-weight="600" fill="{LW}">−7 ÷ 2</text>',
        f'<rect x="24" y="150" width="312" height="3" rx="1.5" fill="{MUT}"/>']
for v in range(-4, 1):
    five.append(f'<rect x="{nx(v) - 1.5:g}" y="142" width="3" height="19" rx="1.5" fill="{MUT}"/>')
    five.append(f'<text x="{nx(v):g}" y="182" text-anchor="middle" class="code" font-size="15" fill="{LW}">{show(v)}</text>')
five.append(f'<g class="pop" style="--d:{t_exact:.2f}s"><circle cx="{nx(-3.5):g}" cy="151.5" r="8" fill="{LW}"/></g>')
five.append(txt(nx(-3.5), 76, "exact: −3.5", 14, LW, extra=' font-weight="600"', cls="fade", d=t_exact))
five.append(f'<path class="draw" style="--d:{t_three:.2f}s" pathLength="1" d="M{nx(-3.5):g} 140 Q{(nx(-3.5) + nx(-3)) / 2:g} 112 {nx(-3):g} 138" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>')
five.append(f'<g class="pop" style="--d:{t_three + 0.4:.2f}s"><circle cx="{nx(-3):g}" cy="151.5" r="10" fill="{LIME}"/></g>')
five.append(txt(nx(-3) + 26, 210, "−3 ✓", 17, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_three + 0.4))
five.append(txt(nx(-3) + 26, 230, "toward zero", 13, LIME, anchor="start", cls="fade", d=t_three + 0.6))
five.append(f'<g class="pop" style="--d:{t_four:.2f}s"><path d="M{nx(-4) - 8:g} 116 l16 16 m0 -16 l-16 16" stroke="{CORAL}" stroke-width="3.5" stroke-linecap="round"/></g>')
five.append(txt(16, 210, "−4 ✗", 17, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_four))
five.append(txt(16, 230, "rounded down", 13, CORAL, anchor="start", cls="fade", d=t_four))
five.append(f'<path class="draw" style="--d:{t_three + 0.8:.2f}s" pathLength="1" d="M{nx(-2.6):g} 108 H{nx(0) - 8:g} m-9 -7 l9 7 l-9 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
five.append(txt(nx(-1.3), 98, "zero is this way", 13, MUT, cls="fade", d=t_three + 1.0))
five.append(caption("7 ÷ 2 gives 3, and −7 ÷ 2 gives −3.", at(T5, "positive", default=12.5), y=278, color=LW))
figs["TowardZero"] = "\n".join(five)

# ---------- Think first: which operator can be done right away ----------
T6 = "Which operator can you work out first?"
t_m = at(T6, "minus", default=3.0)
t_d = at(T6, "divide", default=3.8)
t_t = at(T6, "times", default=4.6)
t_q = at(T6, "Which", 2, default=6.0)
CW6, G6 = 42, 6
X6 = x0_for(7, CW6, G6)
six = [row(96, MAIN, w=CW6, gap=G6, h=50, fs=21, cls="up", d=0.3)]
for i, t in [(3, t_m), (4, t_d), (6, t_t)]:
    cx = X6 + i * (CW6 + G6) + CW6 / 2
    six.append(f'<g class="pop" style="--d:{t:.2f}s"><rect x="{cx - CW6 / 2 - 4:g}" y="92" width="{CW6 + 8}" height="58" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5"/></g>')
    six.append(f'<text class="pop" style="--d:{t_q:.2f}s" x="{cx:g}" y="186" text-anchor="middle" font-size="24" font-weight="600" fill="{LIME}">?</text>')
six.append(caption("Which one has two plain numbers before it?", t_q + 0.8, y=250, fs=14))
figs["WhichFirst"] = "\n".join(six)

# ---------- Think first: what about a number nobody wants yet ----------
T7 = "What about a number that no operator wants yet?"
t_20 = at(T7, "Twenty", default=2.5)
t_9 = at(T7, "nine", default=5.0)
t_4 = at(T7, "four", default=5.8)
t_mi = at(T7, "minus", default=7.0)
t_q7 = at(T7, "happen", default=9.5)
CW7, G7 = 56, 12
X7 = x0_for(4, CW7, G7)
seven = [txt(180, 40, "read from the left", 13, MUT, cls="fade", d=0.2),
         f'<path class="draw" style="--d:.4s" pathLength="1" d="M96 56 H264 m-9 -7 l9 7 l-9 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>']
for i, (v, t) in enumerate([("20", t_20), ("9", t_9), ("4", t_4), ("-", t_mi)]):
    seven.append(fly(cell(X7 + i * (CW7 + G7), 110, CW7, 60, v, kind(v), 26), t, 110, 0))
seven.append(f'<text class="pop" style="--d:{t_q7:.2f}s" x="{X7 + CW7 / 2:g}" y="216" text-anchor="middle" font-size="34" font-weight="600" fill="{LIME}">?</text>')
seven.append(caption("The minus only takes two numbers.", t_q7 + 0.6, y=260))
figs["Skipped"] = "\n".join(seven)

# ---------- The obvious way: solve the first operator, shrink, start again ----------
T9 = "Solve the first operator, then start again."
ROUNDS = reduce_rounds(MAIN)
t_find = [at(T9, "minus", default=3.5), at(T9, "divided", default=10.5), at(T9, "times", default=13.5)]
t_new = [at(T9, "five", default=7.0), at(T9, "four", 2, default=12.0), at(T9, "twelve", default=15.0)]
t_again = at(T9, "front", default=9.0)
OPAT = []  # index of the first operator in each round
for r in ROUNDS[:-1]:
    OPAT.append(next(i for i, t in enumerate(r) if t in OPS))
assert OPAT == [3, 2, 2]
CW9, G9, H9 = 40, 6, 38
ROWY = [26, 100, 174, 248]
nine = []
for k, r in enumerate(ROUNDS):
    y = ROWY[k]
    x0 = x0_for(len(r), CW9, G9)
    t_show = 0.2 if k == 0 else t_new[k - 1]
    if k == 0:
        nine.append(row(y, r, h=H9, cls="up", d=t_show))
    else:
        j = OPAT[k - 1] - 2  # where the result sits
        nine.append(timed("".join(cell(x0 + i * (CW9 + G9), y, CW9, H9, t, kind(t)) for i, t in enumerate(r) if i != j), t_show))
        nine.append(fly(cell(x0 + j * (CW9 + G9), y, CW9, H9, r[j], "hit"), t_show, 0, -(ROWY[1] - ROWY[0])))
    if k < len(ROUNDS) - 1:
        i = OPAT[k]
        t = t_find[k]
        # the search: a bar that grows from the front to the operator
        nine.append(f'<rect class="grow" style="--d:{max(t - 0.9, 0.4):.2f}s" x="{x0:g}" y="{y - 8}" width="{(i + 1) * (CW9 + G9) - G9:g}" height="4" rx="2" fill="{CORAL}"/>')
        nine.append("".join(timed(cell(x0 + m * (CW9 + G9), y, CW9, H9, r[m], "hit"), t) for m in (i - 2, i - 1, i)))
nine.append(txt(344, ROWY[1] + 58, "from the front again", 13, CORAL, anchor="end", cls="fade", d=t_again))
nine.append(txt(232, ROWY[3] + 25, "the answer", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=at(T9, "answer", default=17.0)))
figs["ShrinkWay"] = "\n".join(nine)

# ---------- Its cost: every round reads past the numbers again ----------
T10 = "Each round searches from the front again."
LIMIT = ["1"] * 5000 + ["+"] * 4999
READS = reduce_cost(LIMIT)
assert READS == 12_507_498
t_put = at(T10, "Put", default=3.0)
t_early = at(T10, "Then", default=7.0)
t_total = at(T10, "Together", default=10.5)
t_under = at(T10, "under", default=14.0)
ten = [txt(16, 30, "5,000 numbers, then 4,999 operators", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t_put),
       f'<g class="fade" style="--d:{t_put + 0.2:.2f}s"><rect x="16" y="40" width="163" height="22" rx="4" fill="{LW}"/>'
       f'<rect x="181" y="40" width="163" height="22" rx="4" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
       f'<text x="97" y="56" text-anchor="middle" font-size="13" font-weight="600" fill="{G}">numbers</text>'
       f'<text x="262" y="56" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">operators</text></g>',
       txt(16, 86, "what each round reads to find an operator", 13, MUT, anchor="start", cls="fade", d=t_early)]
# the reads shrink by one token per round; eight rounds spread over the whole run, drawn to scale
NB = 8
for k in range(NB):
    rnd = round(k * 4998 / (NB - 1))
    w = 164.0 * (5001 - rnd) / 5001
    y = 96 + k * 16
    ten.append(f'<rect class="grow" style="--d:{t_early + 0.18 * k:.2f}s" x="16" y="{y}" width="{max(w, 2):.1f}" height="12" rx="{min(3, max(w, 2) / 2):g}" fill="{CORAL}"/>')
ten.append(txt(196, 108, "round 1: 5,001", 13, LW, anchor="start", cls="fade", d=t_early + 0.3))
ten.append(txt(196, 220, "round 4,999: just 3", 13, LW, anchor="start", cls="fade", d=t_early + 1.6))
ten.append(f'<g class="up" style="--d:{t_total:.2f}s"><rect x="8" y="232" width="344" height="58" rx="10" fill="{P}"/>'
           f'<text x="180" y="256" text-anchor="middle" font-size="18" font-weight="600" fill="{CORAL}">about 12.5 million reads</text>'
           f'<text x="180" y="278" text-anchor="middle" font-size="13" fill="{MUT}">for a list of under 10,000 tokens</text></g>')
figs["ShrinkCost"] = "\n".join(ten)

# ---------- The key idea: a pile of waiting numbers ----------
T11 = "Keep the waiting numbers in a stack."
t_wait = at(T11, "wait", default=4.0)
t_two = at(T11, "takes", default=7.0)
t_back = at(T11, "back", default=9.5)
t_stack = at(T11, "stack", 2, default=11.0)
t_mono = at(T11, "monotonic", default=13.0)
PX, PW, SH, BASE = 44, 72, 40, 236


def sy(j, base=BASE, sh=SH):
    return base - (j + 1) * (sh + 4) + 4


key = [txt(PX + PW / 2, 96, "waiting numbers", 13, MUT, cls="fade", d=0.2),
       f'<rect x="{PX - 10}" y="{BASE + 2}" width="{PW + 20}" height="4" rx="2" fill="{MID}"/>']
for j, v in enumerate(["20", "9", "4"]):
    el = cell(PX, sy(j), PW, SH, v, "on", 22)
    key.append(timed(f'<g class="drop" style="--d:{t_wait + 0.45 * j:.2f}s">{el}</g>', t_wait + 0.45 * j, t_two + 0.6 if j else None))
# the operator takes the two newest
key.append(fly(cell(236, 60, 48, 44, "-", "op", 24), t_two, 80, 0, t_back))
for j, v, x in [(2, "4", 296), (1, "9", 176)]:
    key.append(fly(cell(x, 62, 48, 40, v, "hit", 22), t_two + 0.6, PX + PW / 2 - (x + 24), sy(j) + SH / 2 - 82, t_back))
key.append(txt(248, 130, "− takes the two newest: 9 and 4", 13, LIME, cls="fade", d=t_two + 1.0))
key.append(txt(248, 154, "9 − 4 = 5", 18, LW, extra=' font-weight="600"', cls="fade", d=t_back))
key.append(fly(cell(PX, sy(1), PW, SH, "5", "hit", 22), t_back + 0.3, 188, -(sy(1) - 62)))
key.append(txt(PX + PW + 12, sy(1) + 25, "← put back", 13, LIME, anchor="start", cls="fade", d=t_back + 0.9))
key.append(f'<text class="pop h" style="--d:{t_stack:.2f}s" x="{PX + PW / 2:g}" y="270" text-anchor="middle" font-size="20" fill="{LIME}">stack</text>')
key.append(f'<g class="up" style="--d:{t_mono:.2f}s"><rect x="144" y="196" width="208" height="68" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>'
           f'<text x="248" y="220" text-anchor="middle" font-size="13" fill="{MUT}">Coding Patterns, part 19</text>'
           f'<text x="248" y="239" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">Monotonic Stack</text>'
           f'<text x="248" y="256" text-anchor="middle" font-size="13" fill="{LIME}">same pile, plus an order rule</text></g>')
figs["KeyIdea"] = "\n".join(key)

# ---------- Why it works: each part shrinks to one value first ----------
T12 = "Each part shrinks to one value first."
t_parts = at(T12, "divide", default=3.0)
t_left = at(T12, "left", default=6.5)
t_right = at(T12, "right", 2, default=8.5)
t_shr = at(T12, "shrunk", default=12.0)
t_top = at(T12, "top", default=14.5)
CW12, G12 = 42, 6
X12 = x0_for(7, CW12, G12)


def ex(i):
    return X12 + i * (CW12 + G12)


why = [row(58, MAIN, w=CW12, gap=G12, h=44, fs=20, cls="up", d=0.3),
       f'<g class="pop" style="--d:{t_parts:.2f}s"><rect x="{ex(4) - 4:g}" y="54" width="{CW12 + 8}" height="52" rx="9" fill="none" stroke="{CORAL}" stroke-width="3"/></g>',
       bracket(ex(0) + 4, ex(0) + CW12 - 4, 108, t_left, color=LIME, label="left"),
       bracket(ex(1) + 4, ex(3) + CW12 - 4, 108, t_right, color=LIME, label="right"),
       txt(ex(4) + CW12 / 2, 40, "this divide", 13, CORAL, cls="fade", d=t_parts)]
why.append(txt(180, 168, "by the time the divide arrives:", 13, MUT, cls="fade", d=t_shr))
PX12 = 144
why.append(f'<rect class="fade" style="--d:{t_shr:.2f}s" x="{PX12 - 10}" y="262" width="92" height="4" rx="2" fill="{MID}"/>')
why.append(fly(cell(PX12, 222, 72, 36, "20", "on", 20), t_shr + 0.2, ex(0) - PX12, -164))
why.append(fly(cell(PX12, 182, 72, 36, "5", "hit", 20), t_shr + 0.7, ex(2) - PX12 - 15, -124))
why.append(txt(230, 205, "← right part, on top", 13, LIME, anchor="start", cls="fade", d=t_top))
why.append(txt(230, 245, "← left part, below", 13, LW, anchor="start", cls="fade", d=t_top + 0.4))
why.append(caption("9 4 − has already become 5.", t_top + 0.8, y=288, color=MUT, fs=13))
figs["WhyNewest"] = "\n".join(why)

# ---------- The walk, driven by solution.trace ----------
SX, SW, SLH, SBASE = 30, 68, 38, 254
TW, TG = 40, 6
TX = x0_for(7, TW, TG)
ROW_Y = 14
AX, BX, RX, EY = 140, 224, 298, 150  # where a, b and the result sit in the panel


def slot_y(j):
    return SBASE - (j + 1) * (SLH + 3) + 3


def walk_card(lo, hi, t_tok, t_op, start_stack):
    """Events lo..hi-1 of the main trace. t_tok[k]: when token k is named. t_op[k]: dict of times for an operator."""
    parts = [f'<g class="fade" style="--d:.1s">{row(ROW_Y, MAIN, w=TW, gap=TG, h=38, fs=18)}</g>',
             txt(SX + SW / 2, 112, "stack", 13, MUT, cls="fade", d=0.2),
             f'<rect x="{SX - 8}" y="{SBASE + 2}" width="{SW + 16}" height="4" rx="2" fill="{MID}"/>',
             f'<rect class="fade" style="--d:.2s" x="126" y="116" width="226" height="142" rx="12" fill="{P}"/>']
    if lo:  # tokens already read on the card before
        parts.append("".join(f'<rect x="{TX + i * (TW + TG):g}" y="{ROW_Y}" width="{TW}" height="38" rx="6" fill="{G}" opacity=".65"/>' for i in range(lo)))
    stack = [dict(v=v, y=slot_y(j), t_in=None, t_out=None, fly=None, hit=False) for j, v in enumerate(start_stack)]
    cells = list(stack)
    hops = []
    panel = []  # (t_in, element) pieces of the equation, cleared before the next step
    steps = []
    for n, k in enumerate(range(lo, hi)):
        knd, i, st, eq = EV[k]
        if n:
            hops.append((max(t_tok[k] - 0.45, 0.3), -(TW + TG)))
        if knd == "push":
            t = t_tok[k]
            c = dict(v=st[-1], y=slot_y(len(st) - 1), t_in=t + 0.1, t_out=None, hit=False,
                     fly=(TX + i * (TW + TG) - SX, ROW_Y - slot_y(len(st) - 1)))
            stack.append(c)
            cells.append(c)
            steps.append((t, [txt(239, 182, f"{show(MAIN[i])} is a number", 15, LW),
                              txt(239, 206, "push it", 15, LIME, extra=' font-weight="600"')]))
        else:
            a, op, b, r = eq
            T = t_op[k]
            cb, ca = stack.pop(), stack.pop()
            cb["t_out"], ca["t_out"] = T["b"], T["a"]
            res = dict(v=r, y=slot_y(len(st) - 1), t_in=T["push"], t_out=None, hit=True,
                       fly=(RX - SX - 4, EY - slot_y(len(st) - 1)))
            stack.append(res)
            cells.append(res)
            end = T["end"]
            panel.append(txt(239, 134, f"{show(op)} takes the top two", 13, MUT, cls="fade", d=T["op"]))
            if end is not None:
                panel[-1] = f'<g class="out" style="--d:{end:.2f}s">{panel[-1]}</g>'
            panel.append(fly(cell(BX, EY, 40, 38, b, "on", 18), T["b"], SX + SW / 2 - (BX + 20), cb["y"] - EY, end))
            panel.append(fly(cell(AX, EY, 40, 38, a, "on", 18), T["a"], SX + SW / 2 - (AX + 20), ca["y"] - EY, end))
            panel.append(timed(txt(BX - 22, EY + 27, show(op), 22, LIME, extra=' font-weight="600"'), T["a"] + 0.4, end))
            panel.append(timed(txt(RX - 16, EY + 27, "=", 22, LW), T["r"], end))
            panel.append(timed(cell(RX, EY, 40, 38, r, "hit", 18), T["r"], end, cls="pop"))
            panel.append(timed(txt(AX + 20, EY + 58, "left", 13, MUT), T["a"] + 0.3, end))
            panel.append(timed(txt(BX + 20, EY + 58, "right", 13, MUT), T["b"] + 0.3, end))
            panel.append(timed(txt(239, 240, f"push {show(r)}", 15, LIME, extra=' font-weight="600"'), T["push"], end))
    # stack cells
    for c in cells:
        el = cell(SX, c["y"], SW, SLH, c["v"], "hit" if c["hit"] else "on", 20)
        if c["fly"]:
            parts.append(fly(el, c["t_in"], c["fly"][0], c["fly"][1], c["t_out"]))
        else:
            parts.append(f'<g class="out" style="--d:{c["t_out"]:.2f}s">{el}</g>' if c["t_out"] is not None else el)
    # number notes: each leaves when the next step starts
    starts = sorted([t for t, _ in steps] + [t_op[k]["op"] for k in range(lo, hi) if EV[k][0] == "op"])
    for t, els in steps:
        later = [s for s in starts if s > t]
        parts.append(timed("".join(els), t, later[0] - 0.3 if later else None))
    parts += panel
    parts.append(walk(ptr_up(TX + (hi - 1) * (TW + TG) + TW / 2, ROW_Y + 42, "now"), hops))
    return parts


T13 = "Push each number, and let the operator take two."
tk13 = {0: at(T13, "Twenty", default=2.5), 1: at(T13, "nine", default=4.5), 2: at(T13, "four", default=5.6),
        3: at(T13, "minus", default=7.0)}
op13 = {3: dict(op=tk13[3], b=at(T13, "four", 2, default=8.5), a=at(T13, "nine", 2, default=9.8),
                r=at(T13, "five", default=12.0), push=at(T13, "Push", 6, default=13.0), end=None)}
w13 = walk_card(0, 4, tk13, op13, [])
w13.append(caption("20 waited while 9 and 4 were used.", op13[3]["push"] + 1.4, y=286))
figs["WalkFirst"] = "\n".join(w13)

T14 = "The result waits like any other number."
t_div = at(T14, "divide", default=2.5)
t_tms = at(T14, "times", default=9.5)
tk14 = {4: t_div, 5: at(T14, "Push", 2, default=7.5), 6: t_tms}
op14 = {4: dict(op=t_div, b=at(T14, "five", default=3.8), a=at(T14, "twenty", default=4.6),
                r=at(T14, "four", default=6.0), push=at(T14, "Push", 1, default=6.6) + 0.1, end=tk14[5] - 0.3),
        6: dict(op=t_tms, b=at(T14, "three", 2, default=10.4), a=at(T14, "four", 3, default=11.2),
                r=at(T14, "pushes", default=12.0), push=at(T14, "twelve", default=12.6) + 0.2, end=None)}
w14 = walk_card(4, 7, tk14, op14, [20, 5])
w14.append(caption("One value left: the answer is 12.", at(T14, "answer", default=16.0), y=286))
figs["WalkRest"] = "\n".join(w14)

# ---------- Order matters: the first pop is the right side ----------
T15 = "The first one off the stack goes on the right."
t_five15 = at(T15, "five", default=5.0)
t_tw15 = at(T15, "twenty", default=6.0)
t_four15 = at(T15, "four", default=8.0)
t_swap = at(T15, "Swap", default=9.5)
t_zero = at(T15, "zero", default=12.5)
ox = [txt(64, 30, "stack", 13, MUT, cls="fade", d=0.2),
      f'<rect x="22" y="130" width="84" height="4" rx="2" fill="{MID}"/>',
      f'<g class="out" style="--d:{t_five15:.2f}s">{cell(30, 42, 68, 40, "5", "hit", 20)}</g>',
      f'<g class="out" style="--d:{t_tw15:.2f}s">{cell(30, 86, 68, 40, "20", "on", 20)}</g>']
ox.append(txt(188, 40, "popped second", 13, MUT, cls="fade", d=t_tw15))
ox.append(txt(292, 40, "popped first", 13, LIME, cls="fade", d=t_five15))
ox.append(fly(cell(168, 52, 40, 40, "20", "on", 18), t_tw15, 30 - 168 + 14, 34))
ox.append(fly(cell(272, 52, 40, 40, "5", "hit", 18), t_five15, 30 - 272 + 14, -10))
ox.append(timed(txt(240, 80, "÷", 24, LIME, extra=' font-weight="600"'), t_tw15 + 0.4))
ox.append(txt(188, 112, "left", 13, MUT, cls="fade", d=t_tw15 + 0.3))
ox.append(txt(292, 112, "right", 13, MUT, cls="fade", d=t_five15 + 0.3))
ox.append(f'<g class="up" style="--d:{t_four15:.2f}s"><rect x="8" y="148" width="344" height="56" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
          f'<text x="24" y="183" class="code" font-size="20" font-weight="600" fill="{LW}">20 ÷ 5 = 4</text>'
          f'<text x="336" y="183" text-anchor="end" font-size="20" font-weight="600" fill="{LIME}">✓</text></g>')
ox.append(f'<g class="up" style="--d:{t_swap:.2f}s"><rect x="8" y="214" width="344" height="56" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
          f'<text x="24" y="249" class="code" font-size="20" font-weight="600" fill="{LW}">5 ÷ 20 =</text>'
          f'<text class="fade code" style="--d:{t_zero:.2f}s" x="136" y="249" font-size="20" font-weight="600" fill="{CORAL}">0</text>'
          f'<text x="336" y="249" text-anchor="end" font-size="14" font-weight="600" fill="{CORAL}">swapped ✗</text></g>')
ox.append(caption("Minus and divide care about order.", t_zero + 0.8, y=290, color=MUT, fs=13))
figs["PopOrder"] = "\n".join(ox)

# ---------- The code: must match solution.eval_rpn line for line ----------
CODE = [
    (0, [("def ", K), ("eval_rpn(tokens):", W)]),
    (1, [("stack = []", W)]),
    (1, [("for ", K), ("t ", W), ("in ", K), ("tokens:", W)]),
    (2, [("if ", K), ("t == ", W), ('"+"', MUT), (":", W)]),
    (3, [("stack.append(stack.pop() + stack.pop())", W)]),
    (2, [("elif ", K), ("t == ", W), ('"*"', MUT), (":", W)]),
    (3, [("stack.append(stack.pop() * stack.pop())", W)]),
    (2, [("elif ", K), ("t == ", W), ('"-"', MUT), (":", W)]),
    (3, [("b, a = stack.pop(), stack.pop()", LIME)]),
    (3, [("stack.append(a - b)", W)]),
    (2, [("elif ", K), ("t == ", W), ('"/"', MUT), (":", W)]),
    (3, [("b, a = stack.pop(), stack.pop()", LIME)]),
    (3, [("stack.append(int(a / b))", W)]),
    (2, [("else", K), (":", W)]),
    (3, [("stack.append(int(t))", LIME)]),
    (1, [("return ", K), ("stack[0]", W)]),
]
T16 = "One loop over the tokens does it all."
cues16 = [((3, 6), at(T16, "Plus", default=3.0)), ((7, 11), at(T16, "Minus", default=6.0)),
          ((12, 12), at(T16, "cuts", default=10.0)), ((13, 14), at(T16, "number", default=13.0)),
          ((15, 15), at(T16, "end", default=16.0))]
Y0, LH = 4, 16
bars = []
for k, ((a, b), t) in enumerate(cues16):
    y = Y0 + 37 + a * LH - 12
    hgt = (b - a + 1) * LH
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y:g}" width="332" height="{hgt}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(cues16) - 1:
        rect = f'<g class="out" style="--d:{cues16[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = code_window(CODE, y0=Y0, lh=LH, h=len(CODE) * LH + 34, fs=12, under=bars, indent=14)

# ---------- The cost: old against new, bars to scale ----------
T17 = "Each token is read only once."
c_old = at(T17, "shrinking", default=2.5)
c_new = at(T17, "stack", default=7.0)
c_mem = at(T17, "holds", default=11.0)
ONE = len(LIMIT)
bar_new = max(328 * ONE / READS, 2)
figs["Cost"] = "\n".join([
    txt(180, 26, "9,999 tokens: numbers first, operators after", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 58, "shrinking the list: tokens read", 13, MUT, anchor="start", cls="fade", d=c_old),
    f'<rect class="grow" style="--d:{c_old + 0.1:.2f}s" x="16" y="66" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 110, f"about {READS / 1e6:.1f} million", 16, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_old + 0.8),
    txt(16, 144, "stack: tokens read", 13, MUT, anchor="start", cls="fade", d=c_new),
    f'<rect class="grow" style="--d:{c_new + 0.1:.2f}s" x="16" y="152" width="{bar_new:.1f}" height="24" rx="1" fill="{LIME}"/>',
    txt(28, 196, f"{ONE:,}", 16, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_new + 0.4),
    f'<g class="up" style="--d:{c_mem:.2f}s"><rect x="8" y="212" width="344" height="48" rx="10" fill="{P}"/>'
    f'<text x="24" y="242" font-size="13" fill="{MUT}">stack memory</text>'
    f'<text x="336" y="242" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">at most 5,000 numbers</text></g>',
    caption("Bars drawn to scale.", c_mem + 1.2, y=284, color=MUT, fs=13),
])

# ---------- Watch out: three easy bugs ----------
T18 = "Three easy bugs."
bugs = [("first value popped used as the left side", "6 2 −", "gives −4, not 4", at(T18, "Swap", default=2.0)),
        ("// rounds down, not toward zero", "−7 2 ÷", "gives −4, not −3", at(T18, "Floor", default=7.0)),
        ("isdigit() does not see the minus sign", '"−11".isdigit()', "False", at(T18, "digits", default=12.0))]
bg = []
for k, (label, s_, verdict, d) in enumerate(bugs):
    y = 12 + k * 82
    bg.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
              f'<text x="22" y="{y + 24}" font-size="13" fill="{CORAL}">{esc(label)}</text>'
              f'<text x="22" y="{y + 54}" class="code" font-size="18" font-weight="600" fill="{LW}">{esc(s_)}</text>'
              f'<text x="336" y="{y + 54}" text-anchor="end" class="code" font-size="15" font-weight="600" fill="{CORAL}">{esc(verdict)}</text></g>')
bg.append(caption("Test a minus, a divide and a negative.", bugs[-1][3] + 1.6, y=284))
figs["WatchOut"] = "\n".join(bg)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
