"""Generate the lc-longest-substring-without-repeating-characters short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-longest-substring-without-repeating-characters/figures.py src/components/shorts/figures/lc-longest-substring-without-repeating-characters
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
Card numbers count the cover as 1.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (  # noqa: E402
    brute_reads, brute_runs, jump_moves, jump_no_max_trace, jump_trace, window_moves, window_trace,
)

OUT = sys.argv[1]
SLUG = "lc-longest-substring-without-repeating-characters"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
S = "pqrqstpu"
N = len(S)
RUNS = brute_runs(S)
WT = window_trace(S)
JT = jump_trace(S)
BUG = jump_no_max_trace(S)
assert [r[1] - r[0] for r in RUNS] == [3, 2, 6, 5, 4, 3, 2, 1]
assert max(t[5] for t in WT) == 6 and WT[3][2] == [0, 1] and WT[3][3] == 2
assert JT[3][2:5] == (1, 0, 2) and JT[6][2:5] == (0, 2, 2)
assert [b[5] for b in BUG][-2:] == [6, 7] and BUG[6][4] == 1
COST = "".join(chr(33 + i % 90) for i in range(100_000))
C_BRUTE, C_WIN, C_JUMP = brute_reads(COST), window_moves(COST), jump_moves(COST)
assert (C_BRUTE, C_WIN, C_JUMP) == (9_095_905, 199_910, 100_000)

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


def swap_text(x, y, values, times, fs=16, fill=LW, final_fill=None, anchor="middle", colors=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = colors[k] if colors else (final_fill if (last and final_fill) else fill)
        el = f'<text class="fade code" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def ptr(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 28:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def ptr_down(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-8 -12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y - 16:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    hd = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hd:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "while", "if", "else", "return"}


def colorize(line):
    ind = (len(line) - len(line.lstrip(" "))) // 4
    spans = []
    for tok in re.split(r"(\b(?:def|for|in|while|if|else|return)\b)", line.strip()):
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


# ---------- the string strip ----------
STEP = 40
CW = 36


def cx(i):
    return 40 + STEP * i


def cell(i, y, fill=P, ink=LW, stroke=MID, ch=None, sw=2, fs=20, h=CW, dash=False):
    ch = S[i] if ch is None else ch
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash and stroke:
        st += ' stroke-dasharray="5 4"'
    return (f'<rect x="{cx(i) - CW / 2:g}" y="{y}" width="{CW}" height="{h}" rx="7" fill="{fill}"{st}/>'
            f'<text x="{cx(i)}" y="{y + h / 2 + 7:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(ch)}</text>')


def strip(y, cls="", d=0.2, stagger=0.0, **kw):
    out = []
    for i in range(N):
        el = cell(i, y, **kw)
        out.append(g(cls, d + stagger * i, el) if cls else el)
    return "\n".join(out)


def ring(i, y, color=CORAL, h=CW, pad=3):
    return f'<rect x="{cx(i) - CW / 2 - pad:g}" y="{y - pad}" width="{CW + 2 * pad}" height="{h + 2 * pad}" rx="9" fill="none" stroke="{color}" stroke-width="2.5"/>'


def idx_labels(y, d=0.2):
    return "\n".join(txt(cx(i), y, str(i), 12, MUT, cls="fade", d=d) for i in range(N))


def bracket(a, b, y, color=LIME, sw=3):
    x1, x2 = cx(a) - CW / 2, cx(b) + CW / 2
    return f'<path d="M{x1:g} {y - 7} v7 H{x2:g} v-7" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


figs = {}

# ---------- Cover ----------
y = 70
figs["Cover"] = "\n".join([
    code_txt(180, 38, 's = "pqrqstpu"', 17, LW),
    strip(y),
    "\n".join(g("fade", 0.6, cell(i, y, LIME, G, None)) for i in range(2, 8)),
    idx_labels(y + 52, 0.3),
    g("draw", 0.9, f'<path pathLength="1" d="M{cx(2) - 18} {y + 76} v7 H{cx(7) + 18} v-7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'),
    g("pop", 1.1, code_txt(180, 188, "6", 64, LIME)),
    txt(180, 224, "letters, all different", 15, LW, extra=' font-weight="600"', cls="fade", d=1.3),
    caption("Longest good stretch: 6 letters.", 1.5, y=270),
])

# ---------- Card 2: a stretch is good if no letter repeats ----------
c = 2
t_good = T(c, "The first three letters")
t_mk = T(c, "make a good stretch")
t_shift = T(c, "Shift over by one")
t_twice = T(c, "because q shows up twice")
ya, yb = 46, 150
figs["GoodAndBad"] = "\n".join([
    strip(ya, "up", 0.2, 0.06),
    g("fade", t_good, "".join(cell(i, ya, LIME, G, None) for i in range(3)) + bracket(0, 2, ya + CW + 16)),
    g("pop", t_mk, txt(cx(2) + 28, ya + CW + 22, "good", 16, LIME, anchor="start", extra=' font-weight="600"') + code_txt(cx(2) + 86, ya + CW + 22, "✓", 20, LIME, anchor="start")),
    g("fade", t_shift - 0.3, strip(yb, "", 0)),
    g("fade", t_shift, "".join(cell(i, yb, CORAL, INK, None) if i in (1, 3) else cell(i, yb, LW, G, None) for i in range(1, 4)) + bracket(1, 3, yb + CW + 16, CORAL)),
    g("pop", t_twice, txt(cx(3) + 28, yb + CW + 22, "bad: q twice", 16, CORAL, anchor="start", extra=' font-weight="600"') + code_txt(cx(3) + 134, yb + CW + 22, "✗", 20, CORAL, anchor="start")),
    caption("Good means no letter twice.", t_twice + 1.0, y=262),
])

# ---------- Card 3: find the longest good stretch ----------
c = 3
t_all = T(c, "Here are all eight")
t_long = T(c, "The longest good stretch")
t_start = T(c, "It starts at the first")
t_end = T(c, "runs to the end")
t_ret = T(c, "We return its length")
t_skip = T(c, "Skipping letters does not count")
y = 54
arcs = ""
for a, b in [(2, 4), (5, 7)]:
    arcs += f'<path d="M{cx(a)} {y - 4} Q{(cx(a) + cx(b)) / 2:g} {y - 40} {cx(b)} {y - 4}" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4" stroke-linecap="round"/>'
figs["TheAnswer"] = "\n".join([
    strip(y, "fade", 0.2),
    idx_labels(y + 52, t_all),
    g("fade", t_long, "".join(cell(i, y, LIME, G, None) for i in range(2, 8))),
    g("pop", t_start, ring(2, y, LIME)),
    g("draw", t_end, f'<path pathLength="1" d="M{cx(2) - 18} {y + 76} v7 H{cx(7) + 18} v-7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'),
    g("pop", t_ret, code_txt(180, 178, "return 6", 30, LIME)),
    g("fade", t_skip, f'<rect x="20" y="198" width="320" height="76" rx="12" fill="{P}"/>'),
    g("fade", t_skip, txt(180, 220, "p q r s t u, hopping over q and p", 14, LW, extra=' font-weight="600"')
      + txt(180, 246, "not neighbours, so not a stretch", 14, CORAL, extra=' font-weight="600"')
      + code_txt(180, 266, "✗", 18, CORAL)),
    g("fade", t_skip, arcs),
])

# ---------- Card 4: the rules ----------
c = 4
rt = [T(c, "The string can be empty"), T(c, "They can be letters"), T(c, "With that many characters")]
t_cap = T(c, "It can hold up to")
rules = [("empty string", "the answer is 0", LIME, rt[0], rt[0] + 1.6),
         ("letters, digits, symbols, spaces", "never assume lowercase only", MUT, rt[1], rt[1] + 3.4),
         ("up to 100,000 characters", "re-reading the same ones is too slow", CORAL, t_cap, rt[2] + 0.8)]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rules):
    yy = 14 + k * 80
    rp.append(g("up", d1, f'<rect x="8" y="{yy}" width="344" height="70" rx="10" fill="{P}"/>' + code_txt(24, yy + 28, rule, 16, LW, anchor="start")))
    rp.append(g("fade", d2, txt(24, yy + 54, "→ " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
figs["Rules"] = "\n".join(rp + [caption("Read each character as few times as we can.", rt[2] + 1.8, y=278, color=LW, fs=14)])

# ---------- Card 5: when does a good stretch go bad ----------
c = 5
t_take = T(c, "Take the good stretch")
t_t = T(c, "Add a t")
t_q = T(c, "Add a second q")
t_brk = T(c, "and it breaks")
t_what = T(c, "So what is the one thing")
y = 76
base = [(1, "r"), (2, "q"), (3, "s")]  # drawn at slots 1..3 for the figure
SL = lambda k: 70 + 44 * k  # slot centres: r q s at 70, 114, 158; the newcomer at 202


def sl_cell(k, ch, fill, ink, stroke=None, y=y):
    return (f'<rect x="{SL(k) - 18}" y="{y}" width="36" height="36" rx="7" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="2"' if stroke else "") + '/>'
            f'<text x="{SL(k)}" y="{y + 25}" text-anchor="middle" class="code" font-size="20" font-weight="600" fill="{ink}">{ch}</text>')


figs["GoesBad"] = "\n".join([
    g("up", t_take, "".join(sl_cell(k, ch, LIME, G) for k, ch in enumerate("rqs"))),
    g("fade", t_take + 0.2, txt(SL(1), y + 56, "a good stretch", 13, LIME, extra=' font-weight="600"')),
    # a t comes in: good
    g("out", t_q - 0.1, g("move", t_t, sl_cell(3, "t", LW, G), ";--dx:60px")),
    g("out", t_q - 0.1, g("pop", t_t + 0.5, code_txt(SL(3), y + 66, "✓", 24, LIME))),
    g("out", t_q - 0.1, g("fade", t_t + 0.5, txt(SL(3), y + 88, "still good", 14, LIME, extra=' font-weight="600"'))),
    # a second q comes in: breaks
    g("move", t_q, sl_cell(3, "q", CORAL, INK), ";--dx:60px"),
    g("draw", t_brk, f'<path pathLength="1" d="M{SL(1)} {y - 4} Q{(SL(1) + SL(3)) / 2:g} {y - 38} {SL(3)} {y - 4}" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-linecap="round"/>'),
    g("fade", t_brk, f'<rect x="{SL(1) - 21}" y="{y - 3}" width="42" height="42" rx="9" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'),
    g("pop", t_brk, code_txt(SL(3), y + 66, "✗", 24, CORAL)),
    g("fade", t_brk, txt(SL(3), y + 88, "two q's: broken", 14, CORAL, extra=' font-weight="600"')),
    g("pop", t_what, txt(180, 208, "?", 44, LW, extra=' font-weight="700"')),
    caption("What do we check when a letter arrives?", t_what + 0.4, y=270, color=LW, fs=14),
])

# ---------- Card 6: where can a good stretch start now ----------
c = 6
t_meets = T(c, "meets a new q")
t_ends = T(c, "that ends at this new q")
t_hold = T(c, "It cannot hold")
t_where = T(c, "So where is the earliest")
y = 40
rows6 = [(0, "p q r q", "two q's", CORAL), (1, "q r q", "two q's", CORAL), (2, "r q", "all different", LIME), (3, "q", "all different", LIME)]
r6 = []
for k, (a, txtv, why, col) in enumerate(rows6):
    yy = 120 + k * 30
    d = t_hold + 0.35 * k
    mark = "✗ " if col == CORAL else "✓ "
    r6.append(g("fade", d, bracket(a, 3, yy, col, 3) + txt(cx(3) + 28, yy + 5, mark + why, 14, col, anchor="start", extra=' font-weight="600"')))
figs["WhereStart"] = "\n".join([
    strip(y, "fade", 0.2),
    "".join(g("fade", 0.2, cell(i, y, P, MUT, MID)) for i in range(4, 8)),
    g("fade", t_meets, "".join(cell(i, y, MID, LW, None) for i in range(3)) + cell(3, y, CORAL, INK, None)),
    g("fade", t_ends, ring(3, y, LIME)),
    *r6,
    caption("Which start is the earliest that works?", t_where + 0.3, y=262, color=LW, fs=14),
])

# ---------- Card 8: start at every letter ----------
c = 8
RX0, RCW, RY0, RRH = 24, 34, 62, 24


def rx(i):
    return RX0 + i * RCW


def run_row(k, d, dim=False, last_col=None, label=True, y0=RY0, rh=RRH):
    s, e, stop = RUNS[k]
    y = y0 + k * rh
    out = []
    for j in range(s, e):
        t = d + 0.13 * (j - s)
        out.append(f'<g class="fade" style="--d:{t:.2f}s"><rect x="{rx(j)}" y="{y}" width="{RCW - 3}" height="{rh - 4}" rx="5" fill="{LIME}"/>'
                   f'<text x="{rx(j) + (RCW - 3) / 2:g}" y="{y + rh - 9}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{G}">{S[j]}</text></g>')
    if stop is not None:
        t = d + 0.13 * (e - s)
        out.append(f'<g class="pop" style="--d:{t:.2f}s"><rect x="{rx(stop)}" y="{y}" width="{RCW - 3}" height="{rh - 4}" rx="5" fill="{CORAL}"/>'
                   f'<text x="{rx(stop) + (RCW - 3) / 2:g}" y="{y + rh - 9}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{INK}">{S[stop]}</text></g>')
    return "\n".join(out)


def head_strip(y=34, d=0.2, fs=15):
    return "\n".join(g("fade", d, f'<text x="{rx(i) + (RCW - 3) / 2:g}" y="{y}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{LW}">{S[i]}</text>') for i in range(N))


times8 = [T(c, "Start at the first letter"), T(c, "Start at the second letter"), T(c, "The third letter"),
          T(c, "Then five"), T(c, "four"), T(c, "three", 1), T(c, "two", 1), T(c, "one")]
times8[3] = times8[3] - 0.15
t_long = T(c, "The longest run")
e8 = [head_strip()]
for k in range(N):
    yk = RY0 + k * RRH
    e8.append(txt(RX0 + N * RCW + 10, yk + RRH - 9, "", 13))
    e8.append(g("pop", times8[k] + 0.13 * (RUNS[k][1] - RUNS[k][0] + (1 if RUNS[k][2] is not None else 0)),
                code_txt(rx(N) + 12, yk + RRH - 8, str(RUNS[k][1] - RUNS[k][0]), 16, LW, anchor="start")))
    e8.append(run_row(k, times8[k]))
e8.append(txt(rx(N) + 12, 34, "run", 13, MUT, anchor="start", cls="fade", d=0.2))
e8.append(g("fade", t_long, f'<rect x="{rx(0) - 6}" y="{RY0 + 2 * RRH - 3}" width="{RCW * N + 60}" height="{RRH + 2}" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
e8.append(caption("Longest run: 6", t_long + 0.4, y=RY0 + N * RRH + 36))
figs["EveryStart"] = "\n".join(e8)

# ---------- Card 9: each restart reads the same letters again ----------
c = 9
reads = [sum(1 for s, e, _ in RUNS if s <= k < e) for k in range(N)]
assert reads == [1, 2, 3, 2, 3, 4, 5, 6] and sum(reads) == 26
t_count = T(c, "Count how often")
t_first = T(c, "The first letter is read once")
t_last = T(c, "The last letter is read six")
t_tot = T(c, "Eight letters were read")
t_work = T(c, "The work grows")
BASE, UNIT = 176, 22
bars = []
for k in range(N):
    h = reads[k] * UNIT
    col = LIME if k == 0 else (CORAL if k == N - 1 else LW)
    bars.append(g("up", t_count + 0.12 * k, f'<rect x="{cx(k) - 14}" y="{BASE - h}" width="28" height="{h}" rx="4" fill="{MID}"/>'
                  + txt(cx(k), BASE - h - 6, str(reads[k]), 14, LW, extra=' font-weight="600"')))
figs["Rereads"] = "\n".join([
    f'<rect x="20" y="{BASE}" width="320" height="3" rx="1.5" fill="{MID}"/>',
    txt(20, 24, "times each letter is read", 14, MUT, anchor="start", cls="fade", d=t_count),
    *bars,
    g("fade", t_first, f'<rect x="{cx(0) - 14}" y="{BASE - reads[0] * UNIT}" width="28" height="{reads[0] * UNIT}" rx="4" fill="{LIME}"/>'),
    g("fade", t_last, f'<rect x="{cx(N - 1) - 14}" y="{BASE - reads[-1] * UNIT}" width="28" height="{reads[-1] * UNIT}" rx="4" fill="{CORAL}"/>'),
    strip(BASE + 12, "fade", 0.2),
    g("pop", t_tot, code_txt(180, 252, "8 letters, 26 reads", 20, LW)),
    caption("reads ≈ letters × stretch length", t_work, y=282, color=LIME, fs=14),
])

# ---------- Card 10: key idea ----------
c = 10
t_put = T(c, "Put a left edge")
t_mv = T(c, "Move the right edge")
t_rep = T(c, "If the new letter repeats")
t_left = T(c, "move the left edge past")
y = 64
PYR, PYL = y - 3, y + CW + 6
hop_r = t_mv + 0.2
hop_l = t_left + 0.1
figs["KeyIdea"] = "\n".join([
    strip(y, "fade", 0.2),
    g("out", hop_r + 0.3, g("fade", t_put, "".join(cell(i, y, LIME, G, None) for i in range(3)))),
    g("out", hop_l + 0.3, g("fade", hop_r + 0.5, "".join(cell(i, y, LIME, G, None) for i in range(3)) + cell(3, y, CORAL, INK, None))),
    g("out", hop_l + 0.2, g("fade", t_rep, ring(1, y, CORAL) + ring(3, y, CORAL))),
    g("fade", hop_l + 0.5, "".join(cell(i, y, MID, MUT, None) for i in range(2)) + cell(3, y, LIME, G, None)),
    g("pop", t_put, walk(ptr_down(cx(3), PYR, "right"), [(hop_r, -STEP)])),
    g("pop", t_put, walk(ptr(cx(2), PYL, "left"), [(hop_l, -2 * STEP)])),
    swap_text(180, 196, ["a good stretch: p q r", "new q: a repeat!", "left edge goes past the old q"], [t_put + 0.3, t_rep, t_left], fs=15,
              colors=[LW, CORAL, LIME]),
    caption("Edges move right. Never back.", t_left + 1.6, y=262, color=LW, fs=14),
])

# ---------- Card 11: the skipped starts were already measured ----------
c = 11
t_look = T(c, "Look at the first three starts")
t_p = T(c, "The start at p")
t_stop = T(c, "and stop")
t_meas = T(c, "Their runs are measured")
t_only = T(c, "Only the start at r")
t_when = T(c, "So when the second q arrives")
t_move = T(c, "the left edge can move straight")
t_lost = T(c, "Nothing is lost")
RY, RH_ = 92, 30
k_t = [t_p, t_p + 1.0, t_only]
r11 = [head_strip(52)]
for k in range(3):
    s_, e_, stop_ = RUNS[k]
    d = k_t[k]
    r11.append(txt(rx(0) - 2, RY + k * RH_ + 15, "", 13))
    r11.append(run_row(k, d, y0=RY, rh=RH_))
    r11.append(g("fade", d - 0.1, txt(rx(N) + 12, RY + k * RH_ + 17, f"start {S[s_]}", 13, MUT, anchor="start")))
figs["SkippedStarts"] = "\n".join(r11 + [
    g("fade", t_stop, f'<rect x="{rx(3) - 3}" y="{RY - 4}" width="{RCW + 3}" height="{2 * RH_ + 2}" rx="7" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'),
    g("pop", t_meas, code_txt(8, RY + 19, "3", 15, LW, anchor="start") + code_txt(8, RY + RH_ + 19, "2", 15, LW, anchor="start")),
    g("fade", t_meas, f'<rect x="{rx(0) - 4}" y="{RY - 4}" width="{RCW * N + 4}" height="{2 * RH_ - 1}" rx="7" fill="{G}" fill-opacity="0.55"/>'),
    g("fade", t_only, f'<rect x="{rx(0) - 4}" y="{RY + 2 * RH_ - 4}" width="{RCW * N + 4}" height="{RH_}" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'),
    g("pop", t_move, ptr(rx(2) + (RCW - 3) / 2, RY + 3 * RH_ + 2, "left edge")),
    caption("Starts p and q are finished.", t_lost, y=282, color=LIME, fs=15),
])

# ---------- Cards 12 and 13: the walk (letters in a set, left edge drops one at a time) ----------
SLOT = lambda ch: "pqrstu".index(ch)
CX_CHIP = lambda k: 50 + 52 * k


def chip(ch, filled=True, color=LIME, ink=G):
    k = SLOT(ch)
    return (f'<rect x="{CX_CHIP(k) - 22}" y="170" width="44" height="30" rx="7" fill="{color if filled else "none"}"'
            + ('' if filled else f' stroke="{color}" stroke-width="2" stroke-dasharray="4 3"') + '/>'
            f'<text x="{CX_CHIP(k)}" y="191" text-anchor="middle" class="code" font-size="17" font-weight="600" fill="{ink if filled else color}">{ch}</text>')


def slots():
    return "\n".join(f'<rect x="{CX_CHIP(k) - 22}" y="170" width="44" height="30" rx="7" fill="none" stroke="{MID}" stroke-width="2"/>' for k in range(6))


def state_rects(states, y):
    """states: (time, a, b, color); each shows until the next one starts."""
    out = []
    for k, (t, a, b, col) in enumerate(states):
        el = g("fade", t, f'<rect x="{cx(a) - CW / 2 - 4:g}" y="{y - 4}" width="{cx(b) - cx(a) + CW + 8}" height="{CW + 8}" rx="10" fill="none" stroke="{col}" stroke-width="2.5"/>')
        if k + 1 < len(states):
            el = g("out", states[k + 1][0] - 0.05, el)
        out.append(el)
    return "\n".join(out)


WY = 50
LP, RP = 92, 47


def walk_base(first_t):
    return "\n".join([
        strip(WY, "fade", 0.1),
        txt(180, 160, "letters inside the window", 13, MUT, cls="fade", d=0.2),
        slots(),
    ])


def lit_cell(i, t_in, t_out=None, color=LIME, ink=G, hide_at_start=True):
    """A lit overlay on cell i from t_in; if t_out, it goes out then and a dim overlay takes its place."""
    el = g("fade", t_in, cell(i, WY, color, ink, None))
    if t_out is not None:
        el = g("out", t_out - 0.05, el) + g("fade", t_out, cell(i, WY, MID, MUT, None))
    return el


def chip_span(ch, t_in, t_out=None):
    el = g("pop", t_in, chip(ch))
    if t_out is not None:
        el = g("out", t_out - 0.05, el)
    return el


# --- card 12 (walk A)
c = 12
tp, tq, tr_ = T(c, "takes p"), T(c, "then q"), T(c, "then r")
t_g3, t_b3 = T(c, "grows to three"), T(c, "the best is three")
t_next, t_in = T(c, "Next comes"), T(c, "already inside")
t_dp, t_dq = T(c, "Drop p"), T(c, "and drop the first q")
t_just, t_join, t_l2 = T(c, "Now the window is just"), T(c, "The new q joins"), T(c, "length is two")
mvR = [tq - 0.2, tr_ - 0.2, t_next - 0.1]
mvL = [t_dp, t_dq]
A = [walk_base(tp)]
A.append(lit_cell(0, tp, t_dp))
A.append(lit_cell(1, tq, t_dq))
A.append(lit_cell(2, tr_))
A.append(g("fade", t_next + 0.15, cell(3, WY, CORAL, INK, None)))
A.append(g("out", t_dq - 0.05, g("fade", t_in, ring(1, WY, CORAL) + ring(3, WY, CORAL))))
A.append(g("fade", t_join, cell(3, WY, LIME, G, None)))
A.append(state_rects([(tp, 0, 0, LIME), (tq, 0, 1, LIME), (tr_, 0, 2, LIME), (t_next + 0.2, 0, 3, CORAL), (t_just, 2, 2, LIME), (t_join, 2, 3, LIME)], WY))
A.append(g("fade", tp - 0.2, walk(ptr_down(cx(3), RP, "right"), [(mvR[0], -STEP), (mvR[1], -STEP), (mvR[2], -STEP)])))
A.append(g("fade", tp - 0.2, walk(ptr(cx(2), LP, "left"), [(mvL[0], -STEP), (mvL[1], -STEP)])))
A.append(chip_span("p", tp, t_dp))
A.append(chip_span("q", tq, t_dq))
A.append(g("out", t_dq - 0.05, g("fade", t_in, f'<rect x="{CX_CHIP(1) - 25}" y="167" width="50" height="36" rx="9" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')))
A.append(chip_span("r", tr_))
A.append(g("pop", t_join, chip("q")))
A.append(swap_text(24, 232, ["length 1", "length 2", "length 3", "length 2"], [tp, tq, tr_, t_l2], fs=16, anchor="start"))
A.append(swap_text(336, 232, ["best 1", "best 2", "best 3"], [tp, tq, tr_], fs=16, fill=LIME, anchor="end"))
A.append(swap_text(180, 266, ["p joins", "q joins", "r joins", "second q: already inside", "drop p", "drop the first q", "now just r", "the new q joins"],
                   [tp, tq, tr_, t_in - 0.2, t_dp, t_dq, t_just, t_join], fs=14, colors=[MUT, MUT, MUT, CORAL, LW, LW, LW, LIME]))
figs["WalkA"] = "\n".join(A)

# --- card 13 (walk B)
c = 13
ts = T(c, "takes s")
t_s3 = T(c, "grows to three")
tt = T(c, "Then t")
t_4 = T(c, "four")
tpp = T(c, "Then p")
t_not = T(c, "so it is not inside")
t_5 = T(c, "grows to five")
tu = T(c, "Then u")
t_6 = T(c, "window is six")
t_lg = T(c, "That is the longest")
t_ans = T(c, "The answer is six")
mvR = [ts - 0.2, tt - 0.2, tpp - 0.2, tu - 0.2]
B = [walk_base(0)]
B.append(g("fade", 0.1, "".join(cell(i, WY, MID, MUT, None) for i in range(2)) + "".join(cell(i, WY, LIME, G, None) for i in (2, 3))))
B.append(lit_cell(4, ts))
B.append(lit_cell(5, tt))
B.append(lit_cell(6, t_5))
B.append(lit_cell(7, tu))
B.append(g("out", t_5 - 0.05, g("fade", tpp + 0.1, cell(6, WY, P, LW, LIME, dash=True))))
B.append(state_rects([(0.1, 2, 3, LIME), (ts, 2, 4, LIME), (tt, 2, 5, LIME), (t_5, 2, 6, LIME), (tu, 2, 7, LIME)], WY))
B.append(g("fade", t_lg, f'<rect x="{cx(2) - CW / 2 - 7:g}" y="{WY - 7}" width="{cx(7) - cx(2) + CW + 14}" height="{CW + 14}" rx="12" fill="none" stroke="{LIME}" stroke-width="3.5"/>'))
B.append(g("fade", 0.1, walk(ptr_down(cx(7), RP, "right"), [(mvR[0], -STEP), (mvR[1], -STEP), (mvR[2], -STEP), (mvR[3], -STEP)])))
B.append(g("fade", 0.1, walk(ptr(cx(2), LP, "left"), [])))
B.append(g("fade", 0.1, chip("q") + chip("r")))
B.append(chip_span("s", ts))
B.append(chip_span("t", tt))
B.append(g("out", t_5 - 0.05, g("fade", t_not, f'<rect x="{CX_CHIP(SLOT("p")) - 25}" y="167" width="50" height="36" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="4 3"/>'
           + txt(CX_CHIP(SLOT("p")) + 6, 215, "not here", 13, LIME, extra=' font-weight="600"'))))
B.append(g("pop", t_5, chip("p")))
B.append(chip_span("u", tu))
B.append(swap_text(24, 232, ["length 2", "length 3", "length 4", "length 5", "length 6"], [0.1, t_s3, t_4, t_5, t_6], fs=16, anchor="start"))
B.append(swap_text(336, 232, ["best 3", "best 4", "best 5", "best 6"], [0.1, t_4, t_5, t_6], fs=16, fill=LIME, anchor="end"))
B.append(swap_text(180, 266, ["window: r q", "s joins", "t joins", "p is not inside", "p joins", "u joins", "longest: 6"],
                   [0.1, ts, tt, t_not - 0.1, t_5, tu, t_lg], fs=14, colors=[MUT, MUT, MUT, LIME, MUT, MUT, LIME]))
B.append(g("pop", t_ans, code_txt(180, 140, "", 1)))
figs["WalkB"] = "\n".join(B)

# ---------- Card 14: the code (set) ----------
figs["CodeSet"] = code_window([colorize(l) for l in source_lines("longest_window")], y0=6, lh=22, hl=(4, 5, 6))

# ---------- Card 15: jump ----------
c = 15
t_rem = T(c, "Instead")
t_arr = T(c, "The second q arrives")
t_old = T(c, "Its old copy sat")
t_jump = T(c, "So the left edge jumps")
t_once = T(c, "at once")
t_no = T(c, "Nothing else needs dropping")
JY = 56
IDXY = JY + CW + 16
JL = IDXY + 8  # left pointer tip
TB_Y = 176


def tcx(k):
    return 46 + 54 * k


def tchip(ch, val, color=LW, fill=P, ink=LW, y=TB_Y):
    k = "pqrstu".index(ch)
    return (f'<rect x="{tcx(k) - 24}" y="{y}" width="48" height="44" rx="8" fill="{fill}" stroke="{color}" stroke-width="2"/>'
            f'<text x="{tcx(k)}" y="{y + 19}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{ink}">{ch}</text>'
            + (f'<text x="{tcx(k)}" y="{y + 37}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{LIME}">{val}</text>' if val is not None else ""))


def tslots():
    return "\n".join(f'<rect x="{tcx(k) - 24}" y="{TB_Y}" width="48" height="44" rx="8" fill="none" stroke="{MID}" stroke-width="2"/>'
                     f'<text x="{tcx(k)}" y="{TB_Y + 19}" text-anchor="middle" class="code" font-size="15" font-weight="600" fill="{MID}">{"pqrstu"[k]}</text>' for k in range(6))


fast = [t_rem + 0.0, t_rem + 0.5, t_rem + 1.0]
hopR = [fast[1] - 0.05, fast[2] - 0.05, t_arr]
J = [
    strip(JY, "fade", 0.1),
    idx_labels(IDXY, 0.2),
    txt(180, TB_Y - 10, "last seen index", 13, MUT, cls="fade", d=0.3),
    tslots(),
    g("fade", fast[0], "".join(cell(i, JY, LIME, G, None) for i in range(1))),
    g("fade", fast[1], cell(1, JY, LIME, G, None)),
    g("fade", fast[2], cell(2, JY, LIME, G, None)),
    g("pop", fast[0], tchip("p", 0)),
    g("pop", fast[1], tchip("q", None)),
    g("pop", fast[2], tchip("r", 2)),
    g("fade", t_arr + 0.15, cell(3, JY, CORAL, INK, None)),
    g("out", t_once + 0.3, g("fade", t_old, ring(1, JY, CORAL)
      + f'<rect x="{tcx(1) - 27}" y="{TB_Y - 3}" width="54" height="50" rx="10" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')),
    g("fade", t_once + 0.4, f'<rect x="{cx(2) - CW / 2 - 4:g}" y="{JY - 4}" width="{cx(3) - cx(2) + CW + 8}" height="{CW + 8}" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>'),
    g("fade", t_once, "".join(cell(i, JY, MID, MUT, None) for i in range(2)) + cell(3, JY, LIME, G, None)),
    g("fade", fast[0] - 0.1, walk(ptr_down(cx(3), JY - 3, "right"), [(hopR[0], -STEP), (hopR[1], -STEP), (hopR[2], -STEP)])),
    g("fade", fast[0] - 0.1, walk(ptr(cx(2), JL, "left"), [(t_jump, -2 * STEP)])),
    swap_text(tcx(1), TB_Y + 37, ["1", "3"], [fast[1], t_once], fs=15, fill=LIME),
    swap_text(180, 264, ["old q at index 1", "left edge: 0 jumps to 2", "index 0 and 1 are out"], [t_old, t_jump, t_no], fs=14, colors=[CORAL, LIME, LW]),
]
# the table chips for q must not draw their own number twice: redraw q's chip without the value
figs["Jump"] = "\n".join(x for x in J if x)

# ---------- Card 16: the code (jump) ----------
figs["CodeJump"] = code_window([colorize(l) for l in source_lines("longest_jump")], y0=6, lh=22, hl=(5,))

# ---------- Card 17: watch out ----------
c = 17
t_p6 = T(c, "The second p arrives")
t_says = T(c, "says p was last seen")
t_jmp = T(c, "Jump to one")
t_both = T(c, "reaches back over both")
t_six = T(c, "reads six")
t_seven = T(c, "seven")
t_real = T(c, "The real answer is six")
t_never = T(c, "so never move")


def wrect(a, b, col, dash=False, pad=4):
    ds = ' stroke-dasharray="6 4"' if dash else ""
    return (f'<rect x="{cx(a) - CW / 2 - pad:g}" y="{JY - pad}" width="{cx(b) - cx(a) + CW + 2 * pad}" height="{CW + 2 * pad}" rx="10" '
            f'fill="none" stroke="{col}" stroke-width="2.5"{ds}/>')


bad = lambda i: i in (1, 3)
W = [
    strip(JY, "fade", 0.1),
    idx_labels(IDXY, 0.2),
    txt(180, TB_Y - 10, "last seen index", 13, MUT, cls="fade", d=0.3),
    tslots(),
    "".join(g("fade", 0.3, cell(i, JY, MID, MUT, None)) for i in (0, 1)),
    "".join(g("fade", 0.3, cell(i, JY, LIME, G, None)) for i in range(2, 6)),
    "".join(g("pop", 0.4, tchip(ch, val)) for ch, val in [("p", 0), ("q", 3), ("r", 2), ("s", 4), ("t", 5)]),
    g("out", t_jmp, g("fade", 0.3, wrect(2, 5, LIME))),
    g("fade", t_p6 + 0.15, cell(6, JY, LW, G, None)),
    g("fade", t_says, f'<rect x="{tcx(0) - 27}" y="{TB_Y - 3}" width="54" height="50" rx="10" fill="none" stroke="{CORAL}" stroke-width="2.5"/>' + ring(0, JY, CORAL)),
    g("fade", t_jmp + 0.3, "".join(cell(i, JY, CORAL, INK, None) if bad(i) else cell(i, JY, LIME if i < 6 else LW, G, None) for i in range(1, 7))),
    g("out", t_seven - 0.3, g("fade", t_jmp + 0.3, wrect(1, 6, CORAL))),
    g("fade", t_both, ring(1, JY, CORAL) + ring(3, JY, CORAL)),
    g("fade", t_seven - 0.3, cell(7, JY, LW, G, None)),
    g("fade", t_seven - 0.3, wrect(1, 7, CORAL)),
    g("fade", t_real, wrect(2, 7, LIME, dash=True, pad=7)),
    g("fade", 0.2, walk(ptr_down(cx(7), JY - 3, "right", CORAL), [(t_p6 - 0.1, -STEP), (t_seven - 0.35, -STEP)])),
    g("fade", 0.2, walk(ptr(cx(1), JL, "left", CORAL), [(t_jmp, STEP)])),
    swap_text(180, 252, ["window r q s t", "p: last seen at 0", "left jumps back to 1", "length 6, then 7: wrong", "the real answer: 6"],
              [0.3, t_says, t_jmp, t_six - 0.1, t_real], fs=14, colors=[MUT, CORAL, CORAL, CORAL, LIME]),
    caption("Never move the left edge backwards.", t_never + 0.3, y=282, color=LIME, fs=14),
]
figs["WatchOut"] = "\n".join(x for x in W if x)

# ---------- Card 18: the cost ----------
c = 18
t_hund = T(c, "Take a hundred thousand")
t_b = T(c, "Starting at every letter reads")
t_w = T(c, "Moving two edges")
t_j = T(c, "The jump takes")
t_m = T(c, "Memory holds")
FULL = 320
def bw(v):
    return max(3, FULL * v / C_BRUTE)
figs["Cost"] = "\n".join([
    txt(180, 26, "100,000 characters, 90 different ones", 14, LW, extra=' font-weight="600"', cls="fade", d=t_hund),
    txt(16, 62, "start at every letter", 13, MUT, anchor="start", cls="fade", d=t_b),
    f'<rect class="grow" style="--d:{t_b + 0.1:.2f}s" x="16" y="70" width="{bw(C_BRUTE):g}" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 112, "9,095,905 reads", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_b + 1.0),
    txt(16, 148, "two edges, one set", 13, MUT, anchor="start", cls="fade", d=t_w),
    f'<rect class="grow" style="--d:{t_w + 0.1:.2f}s" x="16" y="156" width="{bw(C_WIN):g}" height="22" rx="4" fill="{LIME}"/>',
    txt(16 + bw(C_WIN) + 8, 173, "199,910 moves", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_w + 0.8),
    txt(16, 208, "jump", 13, MUT, anchor="start", cls="fade", d=t_j),
    f'<rect class="grow" style="--d:{t_j + 0.1:.2f}s" x="16" y="216" width="{bw(C_JUMP):g}" height="22" rx="4" fill="{LIME}"/>',
    txt(16 + bw(C_JUMP) + 8, 233, "100,000 steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_j + 0.8),
    txt(180, 262, "extra memory: at most 90 entries", 13, MUT, cls="fade", d=t_m),
    caption("Bars drawn to scale.", t_m + 0.8, y=286, color=MUT, fs=13),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
