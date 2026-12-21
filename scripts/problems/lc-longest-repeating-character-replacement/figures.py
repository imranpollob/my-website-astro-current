"""Generate the lc-longest-repeating-character-replacement short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-longest-repeating-character-replacement/figures.py src/components/shorts/figures/lc-longest-repeating-character-replacement
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import changes, trace_fast, trace_window  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-longest-repeating-character-replacement"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
EX, K = "AABCBBABC", 2          # the walk's string and budget
S7 = "BBABCBB"                   # the problem cards' string
S6 = "AABACA"                    # the think-first stretch
N = len(EX)
TW = trace_window(EX, K)
TF = trace_fast(EX, K)
BEST = TW[-1][5]
assert BEST == 6 and len(EX) - TF[-1][1] == 6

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


def swap(x, y, values, times, fills=None, fs=16, fill=LW, anchor="middle", code=True, final_fill=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on. fills: one colour per value."""
    parts = []
    cls = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def swap_g(items, times):
    """items: list of svg strings; item k shows from times[k] until times[k+1]."""
    parts = []
    for k, (el, t) in enumerate(zip(items, times)):
        el = g("fade", t, el)
        if k < len(items) - 1:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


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


# ---------- a row of letter cells ----------
class Row:
    def __init__(self, s, x0, w, gap, y, h, fs=20):
        self.s, self.x0, self.w, self.gap, self.y, self.h, self.fs = s, x0, w, gap, y, h, fs

    def left(self, i):
        return self.x0 + i * (self.w + self.gap)

    def right(self, i):
        return self.left(i) + self.w

    def cx(self, i):
        return self.left(i) + self.w / 2

    def cell(self, i, fill=LW, ink=G, stroke=None, ch=None, dash=False):
        ch = self.s[i] if ch is None else ch
        st = ""
        if stroke:
            st = f' stroke="{stroke}" stroke-width="3"' + (' stroke-dasharray="5 4"' if dash else "")
        return (f'<rect x="{self.left(i):g}" y="{self.y:g}" width="{self.w}" height="{self.h}" rx="7" fill="{fill}"{st}/>'
                f'<text x="{self.cx(i):g}" y="{self.y + self.h / 2 + self.fs * 0.36:g}" text-anchor="middle" class="code" font-size="{self.fs}" font-weight="600" fill="{ink}">{esc(ch)}</text>')

    def base(self, cls="up", d=0.2, stagger=0.06):
        return "\n".join(g(cls, d + stagger * i, self.cell(i)) for i in range(len(self.s)))

    def box(self, l, r, color=LIME, dash=False, pad=4):
        da = ' stroke-dasharray="6 4"' if dash else ""
        return (f'<rect x="{self.left(l) - pad:g}" y="{self.y - pad:g}" width="{self.right(r) - self.left(l) + 2 * pad:g}" height="{self.h + 2 * pad}" rx="10" '
                f'fill="none" stroke="{color}" stroke-width="3"{da}/>')

    def brace(self, l, r, dy=14, color=LIME, up=False):
        y = self.y - dy if up else self.y + self.h + dy
        a, b = self.left(l) + 2, self.right(r) - 2
        d = f"M{a:g} {y + 8:g} v-8 H{b:g} v8" if up else f"M{a:g} {y - 8:g} v8 H{b:g} v-8"
        return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>', y

    def dim(self, i):
        return f'<rect x="{self.left(i):g}" y="{self.y:g}" width="{self.w}" height="{self.h}" rx="7" fill="{MID}"/>' + \
               f'<text x="{self.cx(i):g}" y="{self.y + self.h / 2 + self.fs * 0.36:g}" text-anchor="middle" class="code" font-size="{self.fs}" font-weight="600" fill="{MUT}">{self.s[i]}</text>'


def counts_str(s, l, r):
    c = {}
    for ch in s[l:r + 1]:
        c[ch] = c.get(ch, 0) + 1
    return "   ".join(f"{k} {c[k]}" for k in sorted(c)), max(c.values())


figs = {}

# ---------- Cover: the example and its answer ----------
c = 1
R = Row(S7, 25, 40, 6, 96, 44, fs=22)
t_flip = 1.0
br, by = R.brace(0, 3)
figs["Cover"] = "\n".join([
    code_txt(180, 40, 's = "BBABCBB"    k = 1', 17, LW),
    R.base(d=0.2, stagger=0.07),
    *[g("fade", t_flip + 0.5, R.cell(i, fill=LIME)) for i in (0, 1, 3)],
    g("out", t_flip, R.cell(2)),
    g("fade", t_flip, R.cell(2, fill=LIME, stroke=CORAL, ch="B")),
    g("draw", t_flip + 0.7, br.replace("<path ", '<path pathLength="1" ')),
    g("pop", t_flip + 1.1, code_txt(R.cx(1) + R.w / 2 + 3, by + 28, "4", 24, LIME)),
    caption("Change one letter, and the longest run is 4.", t_flip + 1.4, y=250, fs=15),
])

# ---------- The problem: change a few letters ----------
c2 = 2
R = Row(S7, 25, 40, 6, 112, 48, fs=24)
t_budget = T(c2, "a budget of one change")
t_odd = T(c2, "Change the odd letter")
t_four = T(c2, "four matching letters")
t_atmost = T(c2, "We may change at most")
t_ans = T(c2, "The answer is the length")
t_f2 = t_odd + 0.9
br, by = R.brace(0, 3)
pill = lambda s: f'<rect x="60" y="22" width="240" height="40" rx="20" fill="{P}" stroke="{MID}" stroke-width="2"/>' + code_txt(180, 48, s, 16, LW)
figs["TheProblem"] = "\n".join([
    R.base(d=0.3, stagger=0.07),
    g("fade", t_budget - 0.2, swap(180, 48, ["budget  k = 1", "used 1 of 1"], [0.0, t_f2 + 0.2], fills=[LW, LIME], fs=16).join(
        [f'<rect x="60" y="22" width="240" height="40" rx="20" fill="{P}" stroke="{MID}" stroke-width="2"/>', ""])),
    g("fade", t_odd, f'<rect x="{R.left(2) - 5}" y="{R.y - 5}" width="{R.w + 10}" height="{R.h + 10}" rx="11" fill="none" stroke="{CORAL}" stroke-width="3"/>'),
    g("out", t_f2, R.cell(2)),
    g("fade", t_f2, R.cell(2, fill=LIME, stroke=CORAL, ch="B")),
    *[g("fade", t_four, R.cell(i, fill=LIME)) for i in (0, 1, 3)],
    g("draw", t_four + 0.3, br.replace("<path ", '<path pathLength="1" ')),
    g("pop", t_four + 0.7, code_txt(R.cx(1) + R.w / 2 + 3, by + 30, "run of 4", 20, LIME)),
    g("fade", t_atmost, txt(180, 98, "at most k changes", 14, MUT, extra=' font-weight="600"')),
    caption("Answer: the length of the longest run.", t_ans, y=262, color=LW, fs=14),
])

# ---------- The problem: a bigger budget ----------
c3 = 3
R7 = lambda y: Row(S7, 42, 36, 4, y, 34, fs=19)
t0 = T(c3, "With no changes")
t1 = T(c3, "With one change")
t2 = T(c3, "With two changes")
t3 = T(c3, "So the budget decides")
rows = [(56, 0, [], (0, 1), "longest run 2", t0), (134, 1, [2], (0, 3), "longest run 4", t1), (212, 2, [2, 4], (0, 6), "longest run 7", t2)]
bp = []
for y, kk, chg, (a, b), res, t in rows:
    rr = R7(y)
    bp.append(g("up", 0.2 + 0.25 * kk, "\n".join(rr.cell(i) for i in range(7))))
    bp.append(txt(42, y - 10, ("no changes" if kk == 0 else f"{'one' if kk == 1 else 'two'} change" + ("s" if kk == 2 else "")), 14, MUT, anchor="start", cls="fade", d=0.4 + 0.25 * kk, extra=' font-weight="600"'))
    for i in range(7):
        if a <= i <= b and i not in chg:
            bp.append(g("fade", t + 0.2, rr.cell(i, fill=LIME)))
    for i in chg:
        bp.append(g("out", t + 0.2, rr.cell(i)))
        bp.append(g("fade", t + 0.2, rr.cell(i, fill=LIME, stroke=CORAL, ch="B")))
    bp.append(txt(318, y - 10, res, 14, LIME, anchor="end", cls="fade", d=t + 0.9, extra=' font-weight="600"'))
figs["Budget"] = "\n".join(bp + [caption("More budget, longer run.", t3, y=276, color=LW)])

# ---------- The rules ----------
c4 = 4
rt = [T(c4, "The string has up to"), T(c4, "The budget can be"), T(c4, "Checking every stretch"), T(c4, "But there are only")]
rules = [("1 ≤ n ≤ 100,000", "every stretch: billions of steps", CORAL, rt[0], rt[2]),
         ("0 ≤ k ≤ n", "k = 0 and k = n must both work", MUT, rt[1], rt[1] + 1.8),
         ("capital letters only", "just 26 counts to keep", LIME, rt[0] + 1.6, rt[3])]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rules):
    y = 14 + k * 80
    rp.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="70" rx="10" fill="{P}"/>' + code_txt(24, y + 28, rule, 16, LW, anchor="start")))
    rp.append(g("fade", d2, txt(24, y + 54, "→ " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
figs["Rules"] = "\n".join(rp + [caption("Counting twenty six letters is cheap.", rt[3] + 2.2, y=278, color=LW, fs=14)])

# ---------- Think first: which letter to keep ----------
c5 = 5
R = lambda y: Row(S6, 33, 44, 6, y, 36, fs=21)
t_take = T(c5, "Take a stretch of six")
t_four5 = T(c5, "Four of them match")
t_two5 = T(c5, "and two are different")
t_match = T(c5, "Turn the stretch into the matching letter")
t_odd5 = T(c5, "Turn it into one of the odd ones")
t_which = T(c5, "Which letter should we keep")
r0, r1, r2 = R(46), R(124), R(202)
kp = [g("up", t_take, "\n".join(r0.cell(i) for i in range(6))),
      txt(33, 36, "the stretch", 14, MUT, anchor="start", cls="fade", d=t_take, extra=' font-weight="600"')]
kp += [g("fade", t_four5, r0.cell(i, fill=LIME)) for i in (0, 1, 3, 5)]
kp += [g("fade", t_two5, r0.cell(i, fill=CORAL, ink=INK)) for i in (2, 4)]
# keep the matching letter: the odd ones change
kp.append(g("up", t_match, "\n".join(r1.cell(i, fill=LW) for i in range(6))))
kp.append(txt(33, 114, "keep the matching letter", 14, MUT, anchor="start", cls="fade", d=t_match, extra=' font-weight="600"'))
kp += [g("fade", t_match + 0.5, r1.cell(i, fill=CORAL, ink=INK, ch="A")) for i in (2, 4)]
kp.append(txt(327, 114, "2 changes", 14, LIME, anchor="end", cls="fade", d=t_match + 1.2, extra=' font-weight="600"'))
# keep an odd letter: everything else changes
kp.append(g("up", t_odd5, "\n".join(r2.cell(i, fill=LW) for i in range(6))))
kp.append(txt(33, 192, "keep an odd letter", 14, MUT, anchor="start", cls="fade", d=t_odd5, extra=' font-weight="600"'))
kp += [g("fade", t_odd5 + 0.5, r2.cell(i, fill=CORAL, ink=INK, ch="B")) for i in (0, 1, 3, 4, 5)]
kp.append(txt(327, 192, "5 changes", 14, CORAL, anchor="end", cls="fade", d=t_odd5 + 1.4, extra=' font-weight="600"'))
figs["KeepWhich"] = "\n".join(kp + [caption("Which letter should we keep?", t_which, y=272, color=LW)])

# ---------- Think first: how many changes ----------
c6 = 6
R = Row(S6, 33, 44, 6, 40, 36, fs=21)
t_keep6 = T(c6, "Keep the commonest letter")
t_others = T(c6, "and change all the others")
t_len = T(c6, "So a stretch needs its length")
t_minus = T(c6, "minus the count")
t_ourSix = T(c6, "Our six letters have four")
t_need2 = T(c6, "so they need two changes")
t_fit = T(c6, "They fit when")
bl, bly = R.brace(0, 5)
figs["ChangesNeeded"] = "\n".join([
    R.base(d=0.2, stagger=0.07),
    *[g("fade", t_keep6, R.cell(i, fill=LIME)) for i in (0, 1, 3, 5)],
    *[g("fade", t_others, R.cell(i, fill=CORAL, ink=INK)) for i in (2, 4)],
    g("draw", t_len, bl.replace("<path ", '<path pathLength="1" ')),
    txt(180, bly + 22, "length 6", 16, LW, cls="fade", d=t_len + 0.4, extra=' font-weight="600"'),
    g("fade", t_minus, txt(180, 168, "commonest letter: 4 of them", 15, LIME, extra=' font-weight="600"')),
    swap(180, 214, ["6 − 4 = 2 changes"], [t_need2], fs=22, final_fill=LW),
    g("fade", t_fit, txt(180, 246, "budget is 2, so it fits", 16, LIME, extra=' font-weight="600"')),
])

# ---------- The obvious way: every stretch ----------
c8 = 8
GX, GY, GW, GH, GS, GR = 40, 50, 30, 20, 34, 24
tt_try = T(c8, "Try every start")
tt_nine = T(c8, "Nine letters make")
tt_fit = T(c8, "thirty five of them fit")
tt_long = T(c8, "The longest has six")
cells = [(i, j) for i in range(N) for j in range(i, N)]
CH8 = {p: changes(EX, *p) for p in cells}
fits = [p for p in cells if CH8[p] <= K]
assert len(cells) == 45 and len(fits) == 35
bi, bj = max(fits, key=lambda p: (p[1] - p[0], -p[0]))
assert (bi, bj) == (2, 7)
ev = [txt(8, 18, "start ↓", 13, MUT, anchor="start", cls="fade", d=tt_try - 0.2), txt(352, 18, "end →", 13, MUT, anchor="end", cls="fade", d=tt_try - 0.2)]
for j in range(N):
    ev.append(txt(GX + j * GS + GW / 2, 44, EX[j], 14, LW, extra=' font-weight="600" class="code"', cls="", d=None).replace(' class="code"', ""))
for i in range(N):
    ev.append(txt(24, GY + i * GR + 15, EX[i], 14, LW, extra=' font-weight="600"'))
gap = (tt_nine + 1.0 - tt_try) / len(cells)
for k, (i, j) in enumerate(cells):
    ok = CH8[(i, j)] <= K
    x, y = GX + j * GS, GY + i * GR
    ev.append(g("pop", tt_try + gap * k, f'<rect x="{x}" y="{y}" width="{GW}" height="{GH}" rx="4" fill="{LIME if ok else MID}"/>'
                + f'<text x="{x + GW / 2}" y="{y + 15}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{G if ok else MUT}">{CH8[(i, j)]}</text>'))
ev.append(g("fade", tt_fit, txt(352, 298, "35 fit, 10 do not", 12, LIME, anchor="end", extra=' font-weight="600"')))
ev.append(g("fade", tt_long, f'<rect x="{GX + bj * GS - 3}" y="{GY + bi * GR - 3}" width="{GW + 6}" height="{GH + 6}" rx="6" fill="none" stroke="{CORAL}" stroke-width="3"/>'))
ev.append(g("fade", tt_long, txt(180, 282, "outlined: the longest that fits, 6 letters", 14, LW, extra=' font-weight="600"')))
ev.append(txt(8, 298, "number = changes needed", 12, MUT, anchor="start", cls="fade", d=tt_try))
figs["EveryStretch"] = "\n".join(ev)

# ---------- The obvious way: the repeated work ----------
c9 = 9
R = Row(EX, 11, 34, 4, 38, 38, fs=19)
t_look = T(c9, "Look at what repeats")
t_one = T(c9, "The stretch from the first letter")
t_two = T(c9, "and the one from the second")
t_share = T(c9, "share three letters")
t_yet = T(c9, "Yet each one counts")
t_hund = T(c9, "For a hundred thousand letters")
s1, y1 = R.brace(0, 3)
s2, y2 = R.brace(1, 4)
assert counts_str(EX, 0, 3)[0] == "A 2   B 1   C 1" and counts_str(EX, 1, 4)[0] == "A 1   B 2   C 1"
y1, y2 = 110, 152
s1 = f'<path d="M{R.left(0) + 2} {y1 - 8} v8 H{R.right(3) - 2} v-8" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
s2 = f'<path d="M{R.left(1) + 2} {y2 - 8} v8 H{R.right(4) - 2} v-8" fill="none" stroke="{LW}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
figs["RepeatCost"] = "\n".join([
    R.base(d=0.2, stagger=0.05),
    g("draw", t_one, s1.replace("<path ", '<path pathLength="1" ')),
    code_txt(180, y1 + 24, "count: A 2   B 1   C 1", 14, LIME, cls="fade", d=t_one + 0.5),
    g("draw", t_two, s2.replace("<path ", '<path pathLength="1" ')),
    code_txt(180, y2 + 24, "count: A 1   B 2   C 1", 14, LW, cls="fade", d=t_two + 0.5),
    g("fade", t_share, "".join(f'<rect x="{R.left(i) - 1}" y="{R.y - 1}" width="{R.w + 2}" height="{R.h + 2}" rx="8" fill="none" stroke="{CORAL}" stroke-width="3"/>' for i in (1, 2, 3))),
    g("fade", t_share, txt(R.cx(2), R.y + R.h + 70, "", 13)),
    g("fade", t_yet, txt(180, 210, "the same 3 letters, counted twice", 15, CORAL, extra=' font-weight="600"')),
    txt(180, 242, "9 letters: 45 stretches", 14, MUT, extra=' font-weight="600"', cls="fade", d=t_yet + 1.2),
    txt(180, 266, "100,000 letters: about 5,000,000,000", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t_hund),
])

# ---------- The key idea: a window and a count ----------
c10 = 10
R = Row(EX, 11, 34, 4, 50, 38, fs=19)
t_win = T(c10, "The window is a stretch")
t_grow = T(c10, "Grow it on the right")
t_cnt = T(c10, "keep a count for each letter")
t_many = T(c10, "When it needs too many")
t_in = T(c10, "move the left edge in")
states = [(0, 3), (0, 4), (1, 4)]
times = [t_win, t_grow, t_in]
fm = []
for (l, r), t in zip(states, times):
    cs, top = counts_str(EX, l, r)
    n = r - l + 1
    fm.append((R.box(l, r, LIME if n - top <= K else CORAL), cs, f"{n} − {top} = {n - top}", n - top <= K))
assert [f[3] for f in fm] == [True, False, True]
figs["KeyIdea"] = "\n".join([
    R.base(d=0.2, stagger=0.05),
    swap_g([f[0] for f in fm], times),
    swap(180, 128, [f[1] for f in fm], times, fills=[LW, LW, LW], fs=17),
    swap(180, 176, [f"window 4 letters, needs {fm[0][2][-1]}", f"window 5 letters, needs {fm[1][2][-1]}", f"window 4 letters, needs {fm[2][2][-1]}"],
         times, fills=[LIME, CORAL, LIME], fs=16),
    swap(180, 208, ["fits", "too many", "fits"], times, fills=[LIME, CORAL, LIME], fs=18),
    txt(180, 236, "budget 2", 14, MUT, cls="fade", d=t_win, extra=' font-weight="600"'),
    g("fade", t_cnt, txt(180, 108, "counts", 13, MUT)),
    caption("Too many? Move the left edge in.", t_in + 0.6, y=274),
])

# ---------- Why it works: a failing stretch never recovers ----------
c11 = 11
t_one11 = T(c11, "Look at one start")
t_add = T(c11, "Add a letter")
t_top = T(c11, "The top count goes up")
t_stay = T(c11, "So the changes needed")
t_fail = T(c11, "Once a start fails")
t_back = T(c11, "So the left edge never")
row0 = [changes(EX, 0, j) for j in range(N)]
assert row0 == [0, 0, 1, 2, 3, 3, 4, 4, 5]
U, BASE = 20, 196
cxb = lambda j: 30 + j * 37
w11 = [txt(180, 26, "changes needed, starting at the first letter", 14, MUT, cls="fade", d=t_one11, extra=' font-weight="600"')]
w11.append(f'<rect class="fade" style="--d:{t_one11:.2f}s" x="14" y="{BASE}" width="332" height="3" rx="1.5" fill="{MID}"/>')
gp = (t_stay - t_add) / N
for j in range(N):
    hgt = max(row0[j] * U, 3)
    ok = row0[j] <= K
    w11.append(g("up", t_add + gp * j, f'<rect x="{cxb(j) - 13}" y="{BASE - hgt}" width="26" height="{hgt}" rx="3" fill="{LIME if ok else CORAL}"/>'
                 + txt(cxb(j), BASE - hgt - 6, str(row0[j]), 14, LW if ok else CORAL, extra=' font-weight="600"')))
    w11.append(txt(cxb(j), BASE + 22, EX[j], 14, MUT, extra=' font-weight="600"', cls="fade", d=t_one11))
w11.append(g("draw", t_one11 + 0.3, f'<path pathLength="1" d="M14 {BASE - K * U} H346" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="1"/>'))
w11.append(txt(16, BASE - K * U - 6, "budget 2", 13, LIME, anchor="start", cls="fade", d=t_one11 + 0.6, extra=' font-weight="600"'))
w11.append(g("fade", t_fail, f'<rect x="{cxb(4) - 18}" y="{BASE - 3 * U - 26}" width="{cxb(8) - cxb(4) + 36}" height="{3 * U + 26 + 34}" rx="10" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="6 4"/>'))
w11.append(g("fade", t_fail, txt(cxb(6), BASE + 52, "all fail too", 14, CORAL, extra=' font-weight="600"')))
w11.append(caption("The left edge only moves right.", t_back, y=280, color=LW))
figs["WhyShrink"] = "\n".join(w11)


# ---------- The walk: grow, and move the left edge in ----------
def events_window():
    ev, prev_l = [], 0
    for (r, l_after, lefts, size, chg, best) in TW:
        win = [prev_l] + lefts
        for k, l in enumerate(win):
            cs, top = counts_str(EX, l, r)
            n = r - l + 1
            ev.append(dict(l=l, r=r, cs=cs, top=top, n=n, chg=n - top, ok=(n - top) <= K, kind="add" if k == 0 else "drop", step=r + 1, best=best if k == len(win) - 1 else None))
        prev_l = l_after
    return ev


EVW = events_window()
assert len(EVW) == 13 and EVW[-1]["ok"] and EVW[-1]["n"] == 5
c12 = 12
R = Row(EX, 11, 34, 4, 44, 38, fs=19)
t_gw = T(c12, "Grow the window")
a = {}
a[0] = t_gw
a[1] = t_gw + 0.8
a[2] = t_gw + 1.6
a[3] = T(c12, "The first four letters")
a[4] = T(c12, "The fifth makes")
a[5] = T(c12, "Five letters fit again")
a[6] = T(c12, "The next makes")
a[7] = T(c12, "Now six letters")
a[8] = T(c12, "One more makes")
d4 = T(c12, "so the left edge steps in", 0)
d6 = T(c12, "so the left edge steps in", 1)
d8a = T(c12, "steps in twice")
t_final = T(c12, "The longest window")
times = []
drop_t = {4: [d4], 6: [d6], 8: [d8a - 0.3, d8a + 0.8]}
used = {}
for e in EVW:
    r = e["r"]
    if e["kind"] == "add":
        times.append(a[r])
    else:
        i = used.get(r, 0)
        times.append(drop_t[r][i])
        used[r] = i + 1
assert all(x < y for x, y in zip(times, times[1:])), times
assert times[-1] < t_final
verdict = {("add", True): ("fits", LIME), ("add", False): ("too many", CORAL), ("drop", True): ("fits again", LIME), ("drop", False): ("still too many", CORAL)}
wk = [R.base(d=0.2, stagger=0.04),
      txt(180, 22, "budget 2", 14, MUT, cls="fade", d=0.4, extra=' font-weight="600"'),
      f'<rect class="fade" style="--d:.2s" x="30" y="104" width="300" height="118" rx="12" fill="{P}"/>']
bwin = (2, 7)
tw = times + [t_final]
wk.append(swap_g([R.box(e["l"], e["r"], LIME if e["ok"] else CORAL) for e in EVW] + [R.box(*bwin, LIME)], tw))
wk.append(swap(180, 134, [e["cs"] for e in EVW] + [counts_str(EX, *bwin)[0]], tw, fs=17))
wk.append(swap(180, 170, [f"length {e['n']} − top {e['top']} = {e['chg']}" for e in EVW] + ["length 6 − top 4 = 2"], tw, fills=[LW] * (len(EVW) + 1), fs=16))
wk.append(swap(180, 206, [verdict[(e["kind"], e["ok"])][0] for e in EVW] + ["best window"], tw, fills=[verdict[(e["kind"], e["ok"])][1] for e in EVW] + [LIME], fs=18))
# letter counter and best so far
wk.append(swap(16, 22, [f"letter {e['step']}" for e in EVW], times, fill=MUT, fs=13, anchor="start"))
bt, bv = [], []
cur = 0
for e, t in zip(EVW, times):
    if e["ok"] and e["n"] > cur:
        cur = e["n"]
        bt.append(t + 0.2)
        bv.append(f"best {cur}")
wk.append(swap(344, 22, bv, bt, fill=LIME, fs=15, anchor="end"))
# cells the left edge has passed fade out
for e, t in zip(EVW, times):
    pass
passed = 0
for k, e in enumerate(EVW):
    if e["kind"] == "drop":
        wk.append(g("fade", times[k] + 0.1, R.dim(e["l"] - 1)))
# the answer: the best window, found at the seventh letter
bw = (2, 7)
assert changes(EX, *bw) == K and bw[1] - bw[0] + 1 == BEST
wk.append(g("fade", t_final, "".join(R.cell(i, fill=LIME) for i in range(bw[0], bw[1] + 1))))
wk.append(g("fade", t_final, R.dim(8)))
wk.append(g("fade", t_final, txt(180, 262, "longest window: 6 letters", 16, LIME, extra=' font-weight="600"')))
# hide the last live window box and the status lines when the answer shows
wk.append(f'<rect class="out" style="--d:{t_final - 0.05:.2f}s" x="0" y="0" width="0" height="0"/>')
figs["Walk"] = "\n".join(wk)


# ---------- A faster rung: the record instead of a rescan ----------
c13 = 13
t_find = T(c13, "Finding the top count")
t_26 = T(c13, "up to twenty six counts")
t_inst = T(c13, "Instead, keep one record")
t_never = T(c13, "and never lower it")
t_shr = T(c13, "Then the window never shrinks")
t_sl = T(c13, "it slides")
fast_top = next(l for l in source_lines("longest_fast") if l.strip().startswith("top = max"))
win_max = "max(counts.values())"
assert win_max in "\n".join(source_lines("longest_window")) and fast_top.strip() == "top = max(top, counts[ch])"
sq = []
for i in range(26):
    sq.append(g("fade", t_26 + 0.04 * i, f'<rect x="{26 + i * 12}" y="104" width="10" height="16" rx="2" fill="{CORAL}"/>'))
figs["Faster"] = "\n".join([
    g("up", t_find - 0.2, f'<rect x="8" y="8" width="344" height="130" rx="12" fill="{P}"/>'),
    txt(24, 34, "before: look at every count", 14, MUT, anchor="start", cls="fade", d=t_find, extra=' font-weight="600"'),
    code_txt(180, 70, win_max, 18, LW, cls="fade", d=t_find + 0.3),
    *sq,
    txt(338, 134, "up to 26 looks, every step", 13, CORAL, anchor="end", cls="fade", d=t_26 + 1.0, extra=' font-weight="600"'),
    g("up", t_inst - 0.2, f'<rect x="8" y="150" width="344" height="94" rx="12" fill="{P}"/>'),
    txt(24, 176, "after: keep one record", 14, MUT, anchor="start", cls="fade", d=t_inst, extra=' font-weight="600"'),
    code_txt(180, 210, fast_top.strip(), 15, LW, cls="fade", d=t_inst + 0.3),
    g("fade", t_never, txt(180, 234, "one look, and it never goes down", 13, LIME, extra=' font-weight="600"')),
    g("fade", t_shr, txt(180, 270, "while  →  if", 18, LIME, extra=' font-weight="600" class="code"').replace(' class="code"', "")),
    g("fade", t_sl, txt(180, 290, "slide once, never shrink", 13, MUT, extra=' font-weight="600"')),
])

# ---------- Why it works: a stale record ----------
c14 = 14
R = Row(EX, 11, 34, 4, 44, 38, fs=19)
t_leave = T(c14, "When a letter leaves")
t_fall = T(c14, "may fall below the record")
t_safe = T(c14, "That is safe")
t_seven = T(c14, "A window of seven")
t_five = T(c14, "needs a top count of five")
t_rec4 = T(c14, "If the record is four")
t_only = T(c14, "Only a new record")
assert TF[-1][2] == 4 and TF[-1][3] == 3 and TF[-1][1] == 3
assert changes(EX, 3, 8) == 3 and changes(EX, 2, 7) == 2
assert 7 - 2 == 5 and 4 + 2 == 6
sb, sby = R.brace(2, 8, dy=14)
figs["WhyStale"] = "\n".join([
    R.base(d=0.2, stagger=0.04),
    g("out", t_leave + 1.6, g("fade", t_leave, R.box(2, 7, LIME))),
    g("fade", t_leave + 1.6, R.box(3, 8, MUT, dash=True)),
    swap(180, 154, ["record 4    real top 4", "record 4    real top 3"], [t_leave, t_leave + 1.6], fills=[LW, MUT], fs=16),
    g("fade", t_fall, txt(180, 174, "the window really needs 3 changes", 13, CORAL, extra=' font-weight="600"')),
    g("fade", t_safe, txt(180, 150 + 0, "", 12)),
    g("fade", t_seven, f'<path d="M{R.left(2) + 2} {sby - 8} v8 H{R.right(8) - 2} v-8" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="5 4"/>'),
    g("fade", t_seven, txt(R.cx(5), sby + 20, "7 letters", 14, CORAL, extra=' font-weight="600"')),
    g("fade", t_five, txt(180, 208, "7 − top must be at most 2, so top ≥ 5", 14, LW, extra=' font-weight="600"')),
    g("fade", t_rec4, txt(180, 234, "record 4 + 2 changes = at most 6", 15, LIME, extra=' font-weight="600"')),
    caption("Only a new record grows the window.", t_only, y=274, color=LW, fs=14),
])


# ---------- The walk: slide, never shrink ----------
def events_fast():
    ev, prev_l = [], 0
    for (r, l, top, real, size, slid) in TF:
        n = r - prev_l + 1
        rl = max(EX[prev_l:r + 1].count(ch) for ch in set(EX[prev_l:r + 1]))
        ev.append(dict(l=prev_l, r=r, top=top, real=rl, n=n, need=n - top, slid=False, step=r + 1, kind="add", sl=slid))
        if slid:
            ev.append(dict(l=l, r=r, top=top, real=real, n=r - l + 1, need=None, slid=True, step=r + 1, kind="slide", sl=True))
        prev_l = l
    return ev


EVF = events_fast()
assert len(EVF) == 12
c15 = 15
R = Row(EX, 11, 34, 4, 44, 38, fs=19)
f = {}
f[0] = T(c15, "The window grows to four", 0)
f[1], f[2], f[3] = f[0] + 0.3, f[0] + 0.6, T(c15, "to four")
f[4] = T(c15, "fifth letter")
sl4 = T(c15, "so the window slides one step")
f[5] = T(c15, "It grows to five")
f[6] = T(c15, "slides", 2) - 0.2
sl6 = T(c15, "slides", 2) + 0.2
f[7] = T(c15, "then grows to six")
f[8] = T(c15, "At the last letter")
sl8 = T(c15, "slides again")
t_rec = T(c15, "The record says four")
t_fin = T(c15, "The answer is the final length")
slide_t = {4: sl4, 6: sl6, 8: sl8}
ft = []
for e in EVF:
    ft.append(f[e["r"]] if e["kind"] == "add" else slide_t[e["r"]])
assert all(x < y for x, y in zip(ft, ft[1:])), ft
assert ft[-1] < t_rec < t_fin, (ft[-1], t_rec, t_fin)
fp = [R.base(d=0.2, stagger=0.04),
      txt(180, 22, "budget 2", 14, MUT, cls="fade", d=0.4, extra=' font-weight="600"'),
      f'<rect class="fade" style="--d:.2s" x="30" y="104" width="300" height="130" rx="12" fill="{P}"/>']
fp.append(swap_g([R.box(e["l"], e["r"], (LIME if (e["need"] is not None and e["need"] <= K) or e["kind"] == "slide" else CORAL)) for e in EVF], ft))
fp.append(swap(180, 134, [f"record {e['top']}     real top {e['real']}" for e in EVF], ft, fills=[LW] * len(EVF), fs=16))
fp.append(swap(180, 170, [f"window {e['n']} letters" for e in EVF], ft, fills=[LW] * len(EVF), fs=17))
lbl = []
col = []
for e in EVF:
    if e["kind"] == "add":
        if e["need"] <= K:
            lbl.append("fits: it grew")
            col.append(LIME)
        else:
            lbl.append(f"needs {e['need']}: too many")
            col.append(CORAL)
    else:
        lbl.append("slid one step")
        col.append(LIME)
fp.append(swap(180, 206, lbl, ft, fills=col, fs=17))
fp.append(swap(16, 22, [f"letter {e['step']}" for e in EVF], ft, fill=MUT, fs=13, anchor="start"))
for k, e in enumerate(EVF):
    if e["kind"] == "slide":
        fp.append(g("fade", ft[k] + 0.1, R.dim(e["l"] - 1)))
fp.append(g("fade", t_rec, f'<rect x="38" y="116" width="284" height="26" rx="8" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
fp.append(g("fade", t_fin, txt(180, 262, "answer: final length 6", 17, LIME, extra=' font-weight="600"')))
fp.append(g("fade", t_fin, R.brace(2, 7, dy=14)[0].replace("stroke-width", 'stroke-dasharray="5 4" stroke-width')))
fp.append(g("fade", t_fin, txt(R.cx(4) + R.w / 2 + 2, 118, "", 12)))
figs["WalkFast"] = "\n".join(fp)

# ---------- The code ----------
fast = source_lines("longest_fast")
figs["Code"] = code_window([colorize(l) for l in fast], y0=6, lh=20, hl=(7, 8))

# ---------- The cost ----------
c17 = 17
t_ob = T(c17, "The obvious way checks")
t_rs = T(c17, "Rescanning the counts")
t_kr = T(c17, "Keeping the record")
t_mem = T(c17, "The counts take")
figs["Cost"] = "\n".join([
    txt(180, 26, "steps for n = 100,000 letters", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 60, "every stretch", 13, MUT, anchor="start", cls="fade", d=t_ob - 0.1),
    f'<rect class="grow" style="--d:{t_ob:.2f}s" x="16" y="68" width="328" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 112, "about 5,000,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_ob + 0.8),
    txt(16, 142, "window, rescan the counts", 13, MUT, anchor="start", cls="fade", d=t_rs - 0.1),
    f'<rect class="grow" style="--d:{t_rs:.2f}s" x="16" y="150" width="3" height="22" rx="1.5" fill="{LW}"/>',
    txt(28, 190, "up to 2,600,000", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t_rs + 0.8),
    txt(16, 216, "window, top record", 13, MUT, anchor="start", cls="fade", d=t_kr - 0.1),
    f'<rect class="grow" style="--d:{t_kr:.2f}s" x="16" y="224" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 264, "about 100,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_kr + 0.8),
    txt(344, 290, "extra memory: 26 counts", 13, MUT, anchor="end", cls="fade", d=t_mem),
])


# ---------- Watch out: forgetting to remove the letter ----------
def bug_events(s, k):
    counts, left, top, ev, prev_l = {}, 0, 0, [], 0
    for r in range(len(s)):
        counts[s[r]] = counts.get(s[r], 0) + 1
        top = max(top, counts[s[r]])
        w = s[prev_l:r + 1]
        ev.append(dict(l=prev_l, r=r, top=top, real=max(w.count(c) for c in set(w)), n=r - prev_l + 1, kind="add"))
        if (r - left + 1) - top > k:
            left += 1
            w = s[left:r + 1]
            ev.append(dict(l=left, r=r, top=top, real=max(w.count(c) for c in set(w)), n=r - left + 1, kind="slide"))
        prev_l = left
    return ev, len(s) - left


BE, bug_ans = bug_events(S7, 1)
assert bug_ans == 6 and BE[-1]["real"] == 4 and (BE[-1]["l"], BE[-1]["r"]) == (1, 6) and changes(S7, 1, 6) == 2
c18 = 18
R = Row(S7, 25, 40, 6, 44, 44, fs=22)
t_bug = T(c18, "A common bug")
t_grow18 = T(c18, "the counts keep growing")
t_ans18 = T(c18, "The code answers six")
t_rem = T(c18, "Always remove the letter")
adds = [e for e in BE if e["kind"] == "add"]
bt0 = t_bug + 0.6
span = max(t_grow18 + 2.0 - bt0, 3.0)
n_ev = len(BE)
bgt = [bt0 + span * i / n_ev for i in range(n_ev)]
assert bgt[-1] < t_ans18, (bgt[-1], t_ans18)
wo = [R.base(d=0.2, stagger=0.06),
      txt(180, 22, "one change, counts never lose a letter", 14, CORAL, cls="fade", d=t_bug, extra=' font-weight="600"'),
      f'<rect class="fade" style="--d:.2s" x="30" y="134" width="300" height="104" rx="12" fill="{P}"/>']
wo.append(swap_g([R.box(e["l"], e["r"], CORAL) for e in BE], bgt))
wo.append(swap(180, 164, [f"the code thinks top = {e['top']}" for e in BE], bgt, fills=[CORAL] * n_ev, fs=16))
wo.append(swap(180, 196, [f"the window really has {e['real']}" for e in BE], bgt, fills=[MUT] * n_ev, fs=16))
wo.append(swap(180, 224, [f"window {e['n']} letters" for e in BE], bgt, fills=[LW] * n_ev, fs=16))
for k, e in enumerate(BE):
    if e["kind"] == "slide":
        wo.append(g("fade", bgt[k] + 0.1, R.dim(e["l"] - 1)))
wo.append(g("fade", t_ans18, txt(180, 258, "answers 6, but the window needs 2 changes", 14, CORAL, extra=' font-weight="600"')))
tb = R.brace(0, 3, dy=14)[0].replace("stroke-width", 'stroke-dasharray="5 4" stroke-width')
wo.append(g("fade", t_ans18 + 0.8, tb))
wo.append(g("fade", t_ans18 + 0.8, txt(R.cx(1) + R.w / 2 + 3, 124, "the real best: 4", 13, LIME, extra=' font-weight="600"')))
wo.append(caption("Remove it from the counts too.", t_rem, y=284, color=LIME))
figs["WatchOut"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as fh:
        fh.write(body.strip() + "\n")
print(len(figs), "figures")
