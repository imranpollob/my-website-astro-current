"""Generate the lc-product-of-array-except-self short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-product-of-array-except-self/figures.py src/components/shorts/figures/lc-product-of-array-except-self
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import before_after, product_brute, product_fast, trace_fast  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-product-of-array-except-self"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NUMS = [3, 2, 4, 5]
N = len(NUMS)
BEFORE, AFTER = before_after(NUMS)
ANS = product_fast(NUMS)
assert ANS == product_brute(NUMS) == [40, 60, 30, 24]
assert BEFORE == [1, 3, 6, 24] and AFTER == [40, 20, 5, 1]
ZN = [3, 0, 4, 5]
ZB, ZA = before_after(ZN)
ZANS = product_fast(ZN)
assert (ZB, ZA, ZANS) == ([1, 3, 0, 0], [0, 20, 5, 1], [0, 60, 0, 0])
FINAL, STEPS = trace_fast(NUMS)
assert FINAL == ANS
MULTS_BRUTE = N * (N - 1)  # 12
assert MULTS_BRUTE == 12
BIG = 100_000
assert BIG * (BIG - 1) == 9_999_900_000  # "about ten billion"
assert 3 * BIG == 300_000  # "about three hundred thousand": (n-1) + n + n


def wrong_order(nums):
    """The Watch out bug: update after first."""
    n = len(nums)
    ans = [1] * n
    for i in range(1, n):
        ans[i] = ans[i - 1] * nums[i - 1]
    after, steps = 1, []
    for i in range(n - 1, -1, -1):
        was = ans[i]
        after *= nums[i]
        ans[i] *= after
        steps.append((i, was, after, ans[i]))
    return steps


BUG = wrong_order(NUMS)
assert [s[3] for s in BUG] == [120, 120, 120, 120]

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None
_fallback = {}


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0):
    """Start time of the nth occurrence of phrase in a card's narration (cover is card 1)."""
    if not CARDS:  # no audio yet: stagger the anchors so the draft still shows an order
        _fallback[card] = _fallback.get(card, 0) + 0.5
        return 0.4 + _fallback[card]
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
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=16, fill=LW, final_fill=None, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="fade code" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    hd = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            d_i = hl_d[hl.index(i)] if isinstance(hl_d, (list, tuple)) else hd
            out.append(f'<rect class="fade" style="--d:{d_i:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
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


# ---------- the row of cells ----------
X0, CW, CWID = 30, 76, 72


def cx(i):
    return X0 + i * CW + CWID / 2


def cbox(i, y, h=40, fill=P, stroke=None, dash=False, op=None):
    s = f' stroke="{stroke}" stroke-width="2.5"' + (' stroke-dasharray="5 4"' if dash else "") if stroke else ""
    o = f' fill-opacity="{op}"' if op is not None else ""
    return f'<rect x="{X0 + i * CW}" y="{y}" width="{CWID}" height="{h}" rx="7" fill="{fill}"{o}{s}/>'


def cval(i, y, s, h=40, fs=20, fill=LW):
    return f'<text class="code" x="{cx(i):g}" y="{y + h / 2 + fs * 0.35:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{fill}">{esc(str(s))}</text>'


def ring(i, y, h=40, col=LIME, pad=3):
    return f'<rect x="{X0 + i * CW - pad}" y="{y - pad}" width="{CWID + 2 * pad}" height="{h + 2 * pad}" rx="9" fill="none" stroke="{col}" stroke-width="3"/>'


def nums_cells(y, vals=NUMS, h=40, fs=20, dim=()):
    """Light cells with dark numbers. Returns a list, one string per cell."""
    return [cbox(i, y, h, MID if i in dim else LW) + cval(i, y, v, h, fs, LW if i in dim else G) for i, v in enumerate(vals)]


def result_cells(y, vals, h=40, fs=20, fill=P, ink=LW, stroke=MID):
    return [cbox(i, y, h, fill, stroke) + cval(i, y, v, h, fs, ink) for i, v in enumerate(vals)]


def rowlab(y, s, d=None, x=X0):
    return txt(x, y - 8, s, 13, MUT, anchor="start", extra=' font-weight="600"', cls="fade" if d is not None else "", d=d)


def under(i0, i1, y, col=LIME, label=None, d=0.5):
    x0, x1 = X0 + i0 * CW + 2, X0 + i1 * CW + CWID - 2
    out = f'<path d="M{x0} {y} v8 H{x1} v-8" fill="none" stroke="{col}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
    if label:
        out += txt((x0 + x1) / 2, y + 28, label, 14, col, extra=' font-weight="600"')
    return g("fade", d, out)


figs = {}

# ---------- 1. Cover: the example and its answer ----------
figs["Cover"] = "\n".join([
    rowlab(60, "the list", 0.2),
    *[g("up", 0.3 + 0.1 * i, c) for i, c in enumerate(nums_cells(60))],
    g("fade", 0.9, f'<path d="M180 118 v26 m-8 -8 l8 8 l8 -8" fill="none" stroke="{LW}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'),
    rowlab(176, "the answer", 0.9),
    *[g("pop", 1.0 + 0.2 * i, c) for i, c in enumerate(result_cells(176, ANS, fill=LIME, ink=G, stroke=None))],
    caption("Each place: the product of all the others.", 1.9, y=262, fs=14),
])

# ---------- 2. Cover one number ----------
c = 2
t_cover3 = T(c, "Cover the three")
t_p1 = T(c, "Two times four times five")
t_ans1 = T(c, "is forty")
t_cover4 = T(c, "Cover the four")
t_p2 = T(c, "Three times two times five")
t_ans2 = T(c, "is thirty")
Y_N, Y_A = 52, 190


def covered(i, col=CORAL):
    return cbox(i, Y_N, 40, P, col, dash=True) + cval(i, Y_N, "?", 40, 22, col)


def chain(vals, res, y):
    """Product text for a covered place, centred."""
    return code_txt(180, y, " × ".join(str(v) for v in vals) + f" = {res}", 20, LW)


figs["CoverOne"] = "\n".join([
    rowlab(Y_N, "the list", 0.1),
    rowlab(Y_A, "the answer", 0.1),
    *nums_cells(Y_N),
    *result_cells(Y_A, ["", "", "", ""], fill=P),
    # first cover: the three
    g("out", t_cover4 - 0.1, g("fade", t_cover3, covered(0) + f'<rect x="{X0 + 1}" y="{Y_N + 1}" width="{CWID - 2}" height="38" rx="6" fill="{P}"/>' + cval(0, Y_N, "?", 40, 22, CORAL) + cbox(0, Y_N, 40, P, CORAL, dash=True))),
    g("fade", t_p1, "".join(ring(i, Y_N, 40, LIME) for i in (1, 2, 3))),
    g("out", t_cover4 - 0.1, swap_text(180, 128, ["2 × 4 × 5", "2 × 4 × 5 = 40"], [t_p1, t_ans1], fs=20)),
    g("pop", t_ans1, cbox(0, Y_A, 40, LIME) + cval(0, Y_A, 40, 40, 20, G)),
    # second cover: the four
    g("fade", t_cover4, f'<rect x="{X0 + 2 * CW + 1}" y="{Y_N + 1}" width="{CWID - 2}" height="38" rx="6" fill="{P}"/>' + cval(2, Y_N, "?", 40, 22, CORAL) + cbox(2, Y_N, 40, P, CORAL, dash=True)),
    g("fade", t_p2, "".join(ring(i, Y_N, 40, LIME) for i in (0, 1, 3))),
    swap_text(180, 128, ["3 × 2 × 5", "3 × 2 × 5 = 30"], [t_p2, t_ans2], fs=20),
    g("pop", t_ans2, cbox(2, Y_A, 40, LIME) + cval(2, Y_A, 30, 40, 20, G)),
    caption("Skip one number, multiply the rest.", t_ans2 + 0.5, y=262, fs=14),
])

# ---------- 3. Every place gets its own answer ----------
c = 3
t_do = T(c, "Do this for every place")
t_become = T(c, "becomes forty")
tt = [T(c, "forty"), T(c, "sixty"), T(c, "thirty"), T(c, "twenty four")]
tw = [tt[k] - 0.7 for k in range(4)]
cov = []
for k in range(N):
    nxt = tw[k + 1] if k + 1 < N else tt[3] + 1.3
    cov.append(g("out", nxt - 0.05, g("fade", tw[k], cbox(k, Y_N, 40, P, CORAL, dash=True) + f'<rect x="{X0 + k * CW + 1}" y="{Y_N + 1}" width="{CWID - 2}" height="38" rx="6" fill="{P}"/>' + cval(k, Y_N, "?", 40, 22, CORAL) + cbox(k, Y_N, 40, P, CORAL, dash=True))))
figs["EveryPlace"] = "\n".join([
    rowlab(Y_N, "the list", 0.1),
    rowlab(Y_A, "the answer", 0.1),
    *nums_cells(Y_N),
    *result_cells(Y_A, ["", "", "", ""], fill=P),
    *cov,
    *[g("pop", tt[k], cbox(k, Y_A, 40, LIME) + cval(k, Y_A, ANS[k], 40, 20, G)) for k in range(N)],
    code_txt(180, 128, "the same length as the list", 15, MUT, cls="fade", d=t_do),
    caption("Same list, new numbers.", tt[3] + 0.8, y=262),
])

# ---------- 4. The rules ----------
c = 4
rt = [T(c, "The list holds"), T(c, "Each is from"), T(c, "You may not divide"), T(c, "And the time should")]
rules = [("2 ≤ n ≤ 100,000", "a long list, so be careful", MUT, rt[0], rt[0] + 1.3),
         ("−30 ≤ number ≤ 30", "zeros and negatives can appear", LW, rt[1], rt[1] + 1.4),
         ("no division", "no total divided by a number", CORAL, rt[2], rt[2] + 0.9),
         ("time ~ n", "not one pass per place", LIME, rt[3], rt[3] + 1.2)]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rules):
    y = 10 + k * 64
    rp.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="58" rx="10" fill="{P}"/>' + code_txt(22, y + 24, rule, 16, LW, anchor="start")))
    rp.append(g("fade", d2, txt(22, y + 46, "→ " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
figs["Rules"] = "\n".join(rp + [caption("A fast method must not divide.", rt[3] + 2.2, y=282, color=LW, fs=14)])

# ---------- 5. Think first: what goes wrong if you divide ----------
c = 5
t_mult = T(c, "Multiply everything")
t_div = T(c, "then divide by each number")
t_ban = T(c, "the rules ban division")
t_zero = T(c, "And a zero breaks it")
t_total0 = T(c, "The total becomes zero")
t_imp = T(c, "you cannot divide by the zero")
Y5 = 40
figs["DivideTrap"] = "\n".join([
    rowlab(Y5, "a list with a zero", 0.1),
    *[g("up", 0.2 + 0.1 * i, c_) for i, c_ in enumerate(nums_cells(Y5, ZN))],
    g("fade", t_zero, ring(1, Y5, 40, CORAL)),
    g("fade", t_mult, code_txt(180, 118, "total = 3 × 0 × 4 × 5", 17, LW)),
    g("fade", t_total0, code_txt(180, 118, "total = 0", 17, CORAL).replace('class="fade code"', 'class="fade code"')),
])
# the total line changes from the product to zero: use swap_text instead
figs["DivideTrap"] = "\n".join([
    rowlab(Y5, "a list with a zero", 0.1),
    *[g("up", 0.2 + 0.1 * i, c_) for i, c_ in enumerate(nums_cells(Y5, ZN))],
    g("fade", t_zero, ring(1, Y5, 40, CORAL)),
    swap_text(180, 124, ["total = 3 × 0 × 4 × 5", "total = 0"], [t_mult, t_total0], fs=17, final_fill=CORAL),
    g("fade", t_div, f'<rect x="30" y="146" width="300" height="76" rx="12" fill="{P}"/>'
      + code_txt(180, 172, "total ÷ 3 = 0", 16, LW)
      + code_txt(180, 200, "total ÷ 0 = ???", 16, LW)),
    g("fade", t_ban, f'<path d="M64 156 L296 156" stroke="{CORAL}" stroke-width="0"/>'),
    g("shake", t_imp, g("fade", t_imp, code_txt(180, 200, "total ÷ 0 = ???", 16, CORAL) + f'<rect x="36" y="182" width="288" height="26" rx="6" fill="none" stroke="{CORAL}" stroke-width="2"/>')),
    g("fade", t_ban, txt(180, 246, "division is banned anyway", 14, CORAL, extra=' font-weight="600"')),
    caption("A zero breaks the division idea.", t_imp + 0.8, y=282, color=LW, fs=14),
])

# ---------- 6. Think first: what is left ----------
c = 6
t_cov = T(c, "Cover the four")
t_left = T(c, "on its left")
t_right = T(c, "on its right")
t_3 = T(c, "Three and two stand")
t_5 = T(c, "Five stands")
Y6 = 70
figs["LeftAndRight"] = "\n".join([
    rowlab(Y6, "the list", 0.1),
    *[g("up", 0.2 + 0.1 * i, c_) for i, c_ in enumerate(nums_cells(Y6, dim=()))],
    g("fade", t_cov, f'<rect x="{X0 + 2 * CW + 1}" y="{Y6 + 1}" width="{CWID - 2}" height="38" rx="6" fill="{P}"/>' + cval(2, Y6, "?", 40, 22, CORAL) + cbox(2, Y6, 40, P, CORAL, dash=True)),
    under(0, 1, Y6 + 52, LIME, "left side", t_left if t_left > t_cov else t_3 - 1),
    under(3, 3, Y6 + 52, LW, "right side", t_right),
    g("fade", t_3, "".join(ring(i, Y6, 40, LIME) for i in (0, 1))),
    g("fade", t_5, ring(3, Y6, 40, LW)),
    txt(180, 230, "everything else is on one side or the other", 14, MUT, cls="fade", d=t_5 + 0.6),
])

# ---------- 8. The obvious way: every other number, place by place ----------
c = 8
t_each = T(c, "For each place")
t_skip = T(c, "Skip the place itself")
t_twelve = T(c, "twelve multiplications")
t_ends = T(c, "forty sixty thirty twenty four")
tl = [T(c, "forty"), T(c, "sixty"), T(c, "thirty"), T(c, "twenty four")]
SM, SW, SH = 44, 40, 34  # small cell step, width, height
RY = [18 + k * 52 for k in range(N)]
rows8 = []
tstart = [t_each + 0.2 + k * ((t_twelve - t_each - 0.4) / 4) for k in range(N)]
for k in range(N):
    y = RY[k]
    cells = []
    for j in range(N):
        x = 24 + j * SM
        if j == k:
            cells.append(f'<rect x="{x}" y="{y}" width="{SW}" height="{SH}" rx="6" fill="{P}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>'
                         + f'<text class="code" x="{x + SW / 2}" y="{y + 23}" text-anchor="middle" font-size="17" font-weight="600" fill="{CORAL}">×</text>')
        else:
            cells.append(f'<rect x="{x}" y="{y}" width="{SW}" height="{SH}" rx="6" fill="{LW}"/>'
                         + f'<text class="code" x="{x + SW / 2}" y="{y + 23}" text-anchor="middle" font-size="17" font-weight="600" fill="{G}">{NUMS[j]}</text>')
    rows8.append(g("up", tstart[k], "".join(cells)))
    others = [NUMS[j] for j in range(N) if j != k]
    rows8.append(g("fade", tstart[k] + 0.3, code_txt(214, y + 23, "= " + "×".join(map(str, others)), 14, MUT, anchor="start")))
    rows8.append(g("pop", tl[k], code_txt(330, y + 24, str(ANS[k]), 20, LIME, anchor="end")))
figs["EveryOther"] = "\n".join(rows8 + [
    g("fade", t_skip, txt(180, 244, "the red cross is the skipped place", 13, CORAL, extra=' font-weight="600"')),
    g("fade", t_twelve, code_txt(180, 272, "4 places × 3 others = 12 multiplications", 14, LW)),
])

# ---------- 9. The cost of the obvious way, and the repeated work ----------
c = 9
t_big = T(c, "A hundred thousand numbers")
t_rep = T(c, "much of it repeats")
t_3rd = T(c, "The third place")
t_4th = T(c, "So does the fourth")
t_again = T(c, "built again and again")
Y9 = 118
figs["RepeatedWork"] = "\n".join([
    code_txt(180, 30, "100,000 numbers", 15, LW, cls="fade", d=0.2),
    swap_text(180, 62, ["about 100,000 × 100,000", "about 10,000,000,000 steps"], [t_big, t_big + 1.6], fs=16, final_fill=CORAL),
    # the third and fourth places
    g("fade", t_3rd - 0.2, rowlab(Y9, "third place", None, x=24).replace('<text ', '<text ')),
    g("up", t_3rd, "".join(
        (f'<rect x="{24 + j * SM}" y="{Y9}" width="{SW}" height="{SH}" rx="6" fill="{P}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>'
         if j == 2 else f'<rect x="{24 + j * SM}" y="{Y9}" width="{SW}" height="{SH}" rx="6" fill="{LW}"/>')
        + f'<text class="code" x="{24 + j * SM + SW / 2}" y="{Y9 + 23}" text-anchor="middle" font-size="17" font-weight="600" fill="{CORAL if j == 2 else G}">{"×" if j == 2 else NUMS[j]}</text>'
        for j in range(N))),
    g("fade", t_4th - 0.2, rowlab(Y9 + 64, "fourth place", None, x=24)),
    g("up", t_4th, "".join(
        (f'<rect x="{24 + j * SM}" y="{Y9 + 64}" width="{SW}" height="{SH}" rx="6" fill="{P}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4"/>'
         if j == 3 else f'<rect x="{24 + j * SM}" y="{Y9 + 64}" width="{SW}" height="{SH}" rx="6" fill="{LW}"/>')
        + f'<text class="code" x="{24 + j * SM + SW / 2}" y="{Y9 + 87}" text-anchor="middle" font-size="17" font-weight="600" fill="{CORAL if j == 3 else G}">{"×" if j == 3 else NUMS[j]}</text>'
        for j in range(N))),
    g("fade", t_4th, f'<rect x="21" y="{Y9 - 3}" width="{2 * SM + SW - 4}" height="{SH + 6}" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/>'
      f'<rect x="21" y="{Y9 + 61}" width="{2 * SM + SW - 4}" height="{SH + 6}" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/>'),
    g("fade", t_4th + 0.3, code_txt(260, Y9 + 46, "3 × 2 = 6", 18, LIME) + txt(260, Y9 + 68, "built twice", 13, LIME, extra=' font-weight="600"')),
    caption("The same small products, again and again.", t_again, y=282, color=LW, fs=14),
])

# ---------- 10. The key idea ----------
c = 10
t_pat = T(c, "This is the prefix sum pattern")
t_one = T(c, "For one place")
t_bef = T(c, "multiply everything before it")
t_aft = T(c, "Multiply everything after it")
t_two = T(c, "Then multiply those two")
Y10 = 60
figs["KeyIdea"] = "\n".join([
    rowlab(Y10, "the list", 0.1),
    *[g("up", 0.2 + 0.1 * i, c_) for i, c_ in enumerate(nums_cells(Y10))],
    g("fade", t_one, f'<rect x="{X0 + 2 * CW + 1}" y="{Y10 + 1}" width="{CWID - 2}" height="38" rx="6" fill="{P}"/>' + cval(2, Y10, "?", 40, 22, CORAL) + cbox(2, Y10, 40, P, CORAL, dash=True)),
    g("fade", t_bef, "".join(ring(i, Y10, 40, LIME) for i in (0, 1))),
    under(0, 1, Y10 + 52, LIME, None, t_bef),
    g("fade", t_bef + 0.2, txt(X0 + CW + CWID / 2 - 38, Y10 + 82, "before", 14, LIME, extra=' font-weight="600"') + code_txt(X0 + CW + 36, Y10 + 108, "3 × 2 = 6", 17, LW)),
    g("fade", t_aft, ring(3, Y10, 40, LW)),
    under(3, 3, Y10 + 52, LW, None, t_aft),
    g("fade", t_aft + 0.2, txt(cx(3), Y10 + 82, "after", 14, LW, extra=' font-weight="600"') + code_txt(cx(3), Y10 + 108, "5", 17, LW)),
    g("pop", t_two, f'<rect x="60" y="200" width="240" height="46" rx="12" fill="{LIME}"/>' + code_txt(180, 231, "6 × 5 = 30", 22, G)),
    caption("The answer for the covered place.", t_two + 0.8, y=276, fs=14),
])

# ---------- 11. Why it works: products cannot be undone ----------
c = 11
t_sum = T(c, "With sums")
t_prod = T(c, "With products")
t_ban11 = T(c, "It is banned")
t_keep = T(c, "So keep the left side")
t_cover = T(c, "together they cover")
Y11 = 202
figs["TwoSides"] = "\n".join([
    g("up", t_sum, f'<rect x="8" y="10" width="344" height="44" rx="10" fill="{P}"/>' + txt(22, 29, "sums", 13, MUT, anchor="start", extra=' font-weight="600"') + code_txt(22, 46, "long total − short total", 16, LW, anchor="start") + code_txt(330, 46, "✓", 20, LIME, anchor="end")),
    g("up", t_prod, f'<rect x="8" y="62" width="344" height="44" rx="10" fill="{P}"/>' + txt(22, 81, "products", 13, MUT, anchor="start", extra=' font-weight="600"') + code_txt(22, 98, "long total ÷ short total", 16, LW, anchor="start")),
    g("fade", t_ban11, code_txt(330, 98, "✗", 20, CORAL, anchor="end") + f'<rect x="8" y="62" width="344" height="44" rx="10" fill="none" stroke="{CORAL}" stroke-width="2"/>'),
    g("up", t_keep, f'<rect x="8" y="114" width="344" height="44" rx="10" fill="{P}"/>' + txt(22, 133, "products", 13, MUT, anchor="start", extra=' font-weight="600"') + code_txt(22, 150, "left side × right side", 16, LW, anchor="start") + code_txt(330, 150, "✓", 20, LIME, anchor="end")),
    *[g("fade", t_keep + 0.3, c_) for c_ in nums_cells(Y11 - 28, dim=())],
    g("fade", t_keep + 0.3, f'<rect x="{X0 + 2 * CW + 1}" y="{Y11 - 27}" width="{CWID - 2}" height="38" rx="6" fill="{P}"/>' + cval(2, Y11 - 28, "?", 40, 22, CORAL) + cbox(2, Y11 - 28, 40, P, CORAL, dash=True)),
    under(0, 1, Y11 + 20, LIME, "left", t_keep + 0.6),
    under(3, 3, Y11 + 20, LW, "right", t_keep + 0.9),
    caption("No overlap, and nothing is missed.", t_cover + 0.4, y=282, fs=14),
])

# ---------- 12. Walk: the products before each place ----------
c = 12
ts = [T(c, "so start with one"), T(c, "One times three"), T(c, "Three times two"), T(c, "Six times four")]
t_build = T(c, "Each place builds")
YN, YB = 44, 140
forms = ["start at 1", "1 × 3 = 3", "3 × 2 = 6", "6 × 4 = 24"]
w12 = [
    rowlab(YN, "the list", 0.1),
    rowlab(YB, "before", 0.1),
    *[g("fade", 0.2, c_) for c_ in nums_cells(YN)],
    *[g("fade", 0.2, cbox(i, YB, 40, P, MID)) for i in range(N)],
]
for k in range(N):
    w12.append(g("pop", ts[k], cbox(k, YB, 40, P, LIME) + cval(k, YB, BEFORE[k], 40, 20, LIME)))
for k in range(1, N):
    end = ts[k + 1] - 0.05 if k + 1 < N else t_build
    # the two inputs: the previous before cell and the previous number
    inputs = ring(k - 1, YB, 40, LW) + ring(k - 1, YN, 40, LW)
    arrow = ""
    w12.append(g("out", end, g("fade", ts[k] - 0.1, inputs + arrow)))
w12.append(swap_text(180, 226, forms, [ts[0], ts[1], ts[2], ts[3]], fs=20, final_fill=LIME))
w12.append(caption("Each one builds on the one before.", t_build, y=270, color=LW, fs=14))
figs["WalkBefore"] = "\n".join(w12)

# ---------- 13. Walk: the products after each place ----------
c = 13
t_go = T(c, "Now go from the right")
ts = [T(c, "so start with one"), T(c, "One times five"), T(c, "Five times four"), T(c, "Twenty times two")]
forms = ["start at 1", "1 × 5 = 5", "5 × 4 = 20", "20 × 2 = 40"]
order = [3, 2, 1, 0]
w13 = [
    rowlab(YN, "the list", 0.1),
    rowlab(YB, "after", 0.1),
    *[g("fade", 0.2, c_) for c_ in nums_cells(YN)],
    *[g("fade", 0.2, cbox(i, YB, 40, P, MID)) for i in range(N)],
    g("fade", t_go, txt(344, YN - 8, "go from the right", 13, LIME, anchor="end", extra=' font-weight="600"')),
]
for k, i in enumerate(order):
    w13.append(g("pop", ts[k], cbox(i, YB, 40, P, LIME) + cval(i, YB, AFTER[i], 40, 20, LIME)))
for k in range(1, N):
    i = order[k]
    end = ts[k + 1] - 0.05 if k + 1 < N else ts[3] + 2.0
    inputs = ring(i + 1, YB, 40, LW) + ring(i + 1, YN, 40, LW)
    arrow = ""
    w13.append(g("out", end, g("fade", ts[k] - 0.1, inputs + arrow)))
w13.append(swap_text(180, 226, forms, ts, fs=20, final_fill=LIME))
w13.append(caption("The same idea, from the other end.", ts[3] + 1.2, y=270, color=LW, fs=14))
figs["WalkAfter"] = "\n".join(w13)

# ---------- 14. Walk: multiply the two rows ----------
c = 14
t_each14 = T(c, "Each answer is")
ts = [T(c, "One times forty"), T(c, "Three times twenty"), T(c, "Six times five"), T(c, "Twenty four times one")]
Y1, Y2, Y3 = 30, 96, 176
w14 = [
    rowlab(Y1, "before", 0.1), rowlab(Y2, "after", 0.1), rowlab(Y3, "answer", 0.1),
    *[g("fade", 0.2, c_) for c_ in result_cells(Y1, BEFORE, h=36, fs=18)],
    *[g("fade", 0.2, c_) for c_ in result_cells(Y2, AFTER, h=36, fs=18)],
    *[g("fade", 0.2, cbox(i, Y3, 40, P, MID)) for i in range(N)],
]
forms = [f"{BEFORE[k]} × {AFTER[k]} = {ANS[k]}" for k in range(N)]
for k in range(N):
    end = ts[k + 1] - 0.05 if k + 1 < N else ts[3] + 2.4
    w14.append(g("out", end, g("fade", ts[k] - 0.1, ring(k, Y1, 36, LIME) + ring(k, Y2, 36, LIME))))
    w14.append(g("pop", ts[k], cbox(k, Y3, 40, LIME) + cval(k, Y3, ANS[k], 40, 20, G)))
w14.append(swap_text(180, 244, forms, ts, fs=20, final_fill=LIME))
w14.append(caption("Done: no division.", ts[3] + 1.2, y=282, color=LW, fs=14))
figs["WalkMultiply"] = "\n".join(w14)

# ---------- 15. A better rung: one list and one number ----------
c = 15
t_lin = T(c, "That takes linear time")
t_two = T(c, "two extra lists")
t_drop = T(c, "We can drop both")
t_write = T(c, "Write the before products")
t_sweep = T(c, "Then sweep from the right")
Y15a, Y15b, Y15c = 28, 84, 162
figs["OneList"] = "\n".join([
    rowlab(Y15a, "before list", t_lin),
    g("fade", t_lin, "".join(result_cells(Y15a, BEFORE, h=30, fs=16))),
    rowlab(Y15b, "after list", t_lin),
    g("fade", t_lin, "".join(result_cells(Y15b, AFTER, h=30, fs=16))),
    g("fade", t_drop, f'<path d="M22 {Y15a + 15} H338" stroke="{CORAL}" stroke-width="3.5" stroke-linecap="round"/><path d="M22 {Y15b + 15} H338" stroke="{CORAL}" stroke-width="3.5" stroke-linecap="round"/>'),
    g("fade", t_drop, txt(344, Y15a - 8, "two extra lists", 13, CORAL, anchor="end", extra=' font-weight="600"')),
    rowlab(Y15c, "answer list", t_write),
    g("fade", t_write, "".join(result_cells(Y15c, ["", "", "", ""], h=40))),
    *[g("pop", t_write + 0.2 + 0.25 * i, cval(i, Y15c, BEFORE[i], 40, 20, LIME)) for i in range(N)],
    g("pop", t_sweep, f'<rect x="96" y="226" width="168" height="40" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2.5"/>' + code_txt(180, 253, "after = 1", 18, LIME)),
    g("fade", t_sweep, f'<path d="M{cx(3) + 24:g} {Y15c + 54} H{cx(0) - 24:g}" fill="none" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/><path d="M{cx(0) - 24 + 10:g} {Y15c + 48} l-10 6 l10 6" fill="none" stroke="{LW}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'),
])

# ---------- 16. Walk: sweep from the right, carrying one number ----------
c = 16
t_start = T(c, "Start with after")
ts = [T(c, "At the last place"), T(c, "Next six times five"), T(c, "Then three times twenty"), T(c, "Last one times forty")]
ta = [T(c, "after takes in the five"), T(c, "after takes in the four"), T(c, "after takes in the two"), ts[3] + 1.2]
YN16, YA16, YV = 38, 110, 200
w16 = [
    rowlab(YN16, "the list", 0.1), rowlab(YA16, "answer list", 0.1),
    *[g("fade", 0.2, c_) for c_ in nums_cells(YN16)],
    *[g("fade", 0.2, cbox(i, YA16, 40, P, MID)) for i in range(N)],
    *[g("fade", 0.2, cval(i, YA16, BEFORE[i], 40, 20, MUT)) for i in range(N)],
]
# the answer cells: the old value goes out and the new one comes in at the step time
order = [3, 2, 1, 0]
for k, i in enumerate(order):
    was, after_v, now = STEPS[k][1], STEPS[k][2], STEPS[k][3]
    if now != was:
        w16.append(g("out", ts[k] - 0.05, cval(i, YA16, was, 40, 20, MUT)))
    w16.append(g("pop", ts[k], cbox(i, YA16, 40, P, LIME) + cval(i, YA16, now, 40, 20, LIME)))
    nxt = ts[k + 1] - 0.05 if k + 1 < N else ts[3] + 2.4
    w16.append(g("out", nxt, g("fade", ts[k] - 0.1, ring(i, YN16, 40, LW) + ring(i, YA16, 40, LW))))
# the running number
w16.append(f'<rect class="fade" style="--d:{t_start:.2f}s" x="70" y="{YV}" width="220" height="40" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2.5"/>')
w16.append(txt(88, YV + 26, "after =", 16, MUT, anchor="start", cls="fade", d=t_start))
vals = ["1"] + [str(s[4]) for s in STEPS]
times = [t_start] + ta
w16.append(swap_text(186, YV + 28, vals, times, fs=20, fill=LIME, anchor="start"))
forms = ["24 × 1 = 24", "6 × 5 = 30", "3 × 20 = 60", "1 × 40 = 40"]
w16.append(swap_text(180, 272, forms, ts, fs=18, fill=LW, final_fill=LIME))
figs["WalkOneList"] = "\n".join(w16)

# ---------- 17. Zeros ----------
c = 17
t_try = T(c, "Try three zero four five")
t_zp = T(c, "The place with the zero")
t_sixty = T(c, "which is sixty")
t_other = T(c, "Every other place")
t_so = T(c, "So they come out zero")
t_nodiv = T(c, "No division")
ZY = [22, 82, 142, 202]
zr = [
    rowlab(ZY[0], "the list", 0.1), rowlab(ZY[1], "before", 0.1), rowlab(ZY[2], "after", 0.1), rowlab(ZY[3], "answer", 0.1),
]
zr += [g("up", 0.2 + 0.1 * i, c_) for i, c_ in enumerate(nums_cells(ZY[0], ZN, h=34, fs=18))]
zr += [g("fade", t_try + 0.3, c_) for c_ in result_cells(ZY[1], ZB, h=34, fs=18)]
zr += [g("fade", t_try + 0.7, c_) for c_ in result_cells(ZY[2], ZA, h=34, fs=18)]
zr.append(g("fade", t_zp - 0.5, ring(1, ZY[0], 34, CORAL)))
zr += [g("fade", t_zp, cbox(i, ZY[3], 34, P, MID)) for i in range(N)]
zr.append(g("pop", t_zp + 0.2, cbox(1, ZY[3], 34, LIME) + cval(1, ZY[3], 60, 34, 18, G)))
zr.append(g("fade", t_zp + 0.2, ring(1, ZY[1], 34, LIME) + ring(1, ZY[2], 34, LIME)))
zr.append(g("fade", t_sixty, code_txt(180, 262, "3 × 20 = 60", 16, LIME)))
for i in (0, 2, 3):
    zr.append(g("pop", t_other + 0.2 + 0.2 * i, cbox(i, ZY[3], 34, P, CORAL) + cval(i, ZY[3], 0, 34, 18, CORAL)))
zr.append(g("fade", t_other, ring(2, ZY[1], 34, CORAL) + ring(3, ZY[1], 34, CORAL) + ring(0, ZY[2], 34, CORAL)))
zr.append(caption("No special case needed.", t_nodiv, y=288, fs=14))
figs["Zeros"] = "\n".join(zr)

# ---------- 18. The code ----------
c = 18
fast = source_lines("product_fast")
assert len(fast) == 10
t_fill = T(c, "Fill the answer")
t_sweep18 = T(c, "Then sweep from the right")
t_mult = T(c, "Multiply after into the answer")
t_num = T(c, "then multiply that place's number")
figs["Code"] = code_window([colorize(l) for l in fast], y0=8, lh=24, hl=(4, 7, 8), hl_d=[t_fill, t_mult, t_num])

# ---------- 19. The cost ----------
c = 19
t_obv = T(c, "the obvious way does")
t_this = T(c, "This does about")
t_one = T(c, "And it needs just one extra number")
figs["Cost"] = "\n".join([
    txt(180, 28, "multiplications for n = 100,000", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 64, "one pass per place", 13, MUT, anchor="start", cls="fade", d=t_obv - 0.3),
    f'<rect class="grow" style="--d:{t_obv - 0.2:.2f}s" x="16" y="72" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 118, "about 10,000,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_obv + 0.8),
    txt(16, 156, "two sweeps", 13, MUT, anchor="start", cls="fade", d=t_this - 0.2),
    f'<rect class="grow" style="--d:{t_this:.2f}s" x="16" y="164" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 182, "about 300,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_this + 0.5),
    txt(16, 226, "extra memory: one number", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t_one),
    txt(16, 246, "(the answer list does not count)", 13, MUT, anchor="start", cls="fade", d=t_one + 0.5),
    caption("Bars drawn to scale.", t_one + 1.2, y=282, color=MUT),
])

# ---------- 20. Watch out ----------
c = 20
t_first = T(c, "multiply into the answer first")
t_then = T(c, "Then update after")
t_other = T(c, "Do it the other way")
t_own = T(c, "counts its own number")
t_120 = T(c, "every answer becomes")
tb = [t_other + 0.8 + 1.0 * k for k in range(N)]
YN20, YA20 = 52, 130
w20 = [
    txt(180, 16, "the bug: update after first", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t_other - 0.4),
    rowlab(YN20, "the list", 0.1), rowlab(YA20, "answer list", 0.1),
    *[g("fade", 0.2, c_) for c_ in nums_cells(YN20)],
    *[g("fade", 0.2, cbox(i, YA20, 40, P, MID) + cval(i, YA20, BEFORE[i], 40, 20, MUT)) for i in range(N)],
]
for k, i in enumerate([3, 2, 1, 0]):
    i_, was, after_v, now = BUG[k]
    w20.append(g("out", tb[k] - 0.05, cval(i, YA20, was, 40, 20, MUT)))
    w20.append(g("pop", tb[k], cbox(i, YA20, 40, P, CORAL) + cval(i, YA20, now, 40, 20, CORAL)))
w20.append(swap_text(180, 220, [f"after becomes {s[2]}, then {s[1]} × {s[2]} = {s[3]}" for s in BUG], tb, fs=15, fill=CORAL))
w20.append(g("fade", t_120, txt(180, 250, "every place shows the full product", 14, CORAL, extra=' font-weight="600"')))
w20.append(caption("Use after first. Update it second.", t_120 + 1.2, y=282, fs=14))
figs["WatchOut"] = "\n".join(w20)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
