"""Generate the lc-best-time-to-buy-and-sell-stock short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-best-time-to-buy-and-sell-stock/figures.py src/components/shorts/figures/lc-best-time-to-buy-and-sell-stock
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace_pairs, trace_window  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-best-time-to-buy-and-sell-stock"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
PR = [6, 3, 8, 5, 9, 1, 4]
N = len(PR)
MINUS = "\u2212"
EV = trace_window(PR)
PAIRS = trace_pairs(PR)
assert max(p for _, _, p in PAIRS) == 6 and len(PAIRS) == 21
assert [e[2] for e in EV] == ["jump", "profit", "profit", "profit", "jump", "profit"]
assert [e[5] for e in EV] == [0, 5, 5, 6, 6, 6]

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


def ptr_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 28:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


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


# ---------- the price chart ----------
class Chart:
    def __init__(self, base, unit, x0=48, step=44, bw=16, n=N):
        self.base, self.u, self.x0, self.step, self.bw, self.n = base, unit, x0, step, bw, n

    def cx(self, i):
        return self.x0 + i * self.step

    def top(self, v):
        return self.base - v * self.u

    def bar(self, i, fill=LW, stroke=None, v=None):
        v = PR[i] if v is None else v
        s = f' stroke="{stroke}" stroke-width="2.5"' if stroke else ""
        return f'<rect x="{self.cx(i) - self.bw / 2:g}" y="{self.top(v):g}" width="{self.bw}" height="{v * self.u:g}" rx="2" fill="{fill}"{s}/>'

    def label(self, i, fill=MUT):
        return txt(self.cx(i), self.top(PR[i]) - 6, str(PR[i]), 13, fill, extra=' font-weight="600"')

    def bars(self, labels=True, cls="", d=0.2, stagger=0.0, upto=None):
        out = []
        for i in range(self.n if upto is None else upto):
            el = self.bar(i) + (self.label(i) if labels else "")
            out.append(g(cls, d + stagger * i, el) if cls else el)
        return "\n".join(out)

    def floor(self, cls="fade", d=0.1):
        return f'<rect class="{cls}" style="--d:{d:.2f}s" x="20" y="{self.base:g}" width="320" height="3" rx="1.5" fill="{MID}"/>'

    def days(self, d=0.1, upto=None, fill=MUT):
        out = [txt(self.cx(i), self.base + 19, str(i + 1), 13, fill, cls="fade", d=d) for i in range(self.n if upto is None else upto)]
        out.append(txt(14, self.base + 19, "day", 13, fill, anchor="start", cls="fade", d=d))
        return "\n".join(out)

    def tag(self, i, s, color=LIME, dy=38):
        return txt(self.cx(i), self.base + dy, s, 14, color, extra=' font-weight="600"')

    def lit(self, i, fill=LIME):
        return self.bar(i, fill=fill) + self.label(i, fill=LW)


figs = {}

# ---------- Cover: the example and its answer ----------
C = Chart(base=196, unit=15)
bx = C.cx(4) + 22
figs["Cover"] = "\n".join([
    code_txt(180, 30, "[6, 3, 8, 5, 9, 1, 4]", 17, LW),
    C.floor(), C.days(),
    C.bars(cls="up", d=0.2, stagger=0.1),
    g("fade", 1.2, C.lit(1) + C.lit(4)),
    g("fade", 1.4, C.tag(1, "buy") + C.tag(4, "sell")),
    g("draw", 1.5, f'<path pathLength="1" d="M{C.cx(1) + 10:g} {C.top(3):g} H{bx:g}" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="1"/>'),
    g("draw", 1.8, f'<path pathLength="1" d="M{bx:g} {C.top(3):g} V{C.top(9):g}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'),
    g("pop", 2.1, code_txt(bx + 8, C.top(6) + 7, "+6", 22, LIME, anchor="start")),
    caption("Buy on day 2, sell on day 5: profit 6.", 2.4, y=270),
])

# ---------- The problem ----------
c = 2
t_bars = T(c, "Each number")
t_form = T(c, "The profit is")
t_buy = T(c, "Buy at three")
t_sell = T(c, "sell at nine")
t_six = T(c, "profit is six")
C = Chart(base=196, unit=15)
figs["TheProblem"] = "\n".join([
    C.floor(), C.days(d=t_bars),
    C.bars(cls="up", d=t_bars, stagger=0.15),
    txt(180, 28, f"profit = sell {MINUS} buy", 17, LW, extra=' font-weight="600"', cls="fade", d=t_form),
    g("fade", t_buy, C.lit(1) + C.tag(1, "buy")),
    g("fade", t_sell, C.lit(4) + C.tag(4, "sell")),
    g("draw", t_six, f'<path pathLength="1" d="M{C.cx(1) + 10:g} {C.top(3):g} H{bx:g}" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="1"/>'),
    g("draw", t_six + 0.3, f'<path pathLength="1" d="M{bx:g} {C.top(3):g} V{C.top(9):g}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'),
    g("pop", t_six + 0.7, code_txt(bx + 8, C.top(6) + 7, "+6", 22, LIME, anchor="start")),
    g("pop", t_six + 0.9, code_txt(180, 270, f"9 {MINUS} 3 = 6", 20, LIME)),
])

# ---------- The problem: you cannot sell before you buy ----------
c = 3
t_low = T(c, "The lowest price")
t_high = T(c, "The highest")
t_but = T(c, "But day five")
t_so = T(c, "So those two days")
t_sale = T(c, "A sale always")
C = Chart(base=190, unit=14)
x_lo, x_hi = C.cx(5), C.cx(1 + 3)
yb = 26
figs["Order"] = "\n".join([
    C.floor(), C.days(),
    C.bars(cls="up", d=0.2, stagger=0.1),
    g("fade", t_low, C.lit(5) + C.tag(5, "low", LIME)),
    g("fade", t_high, C.lit(4) + C.tag(4, "high", LIME)),
    g("fade", t_but, f'<path d="M24 {C.base + 56} H{C.x0 + 6 * C.step + 6:g} m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
      + txt(20, C.base + 74, "time", 13, MUT, anchor="start")),
    g("draw", t_so, arrow(f"M{x_lo:g} {C.top(1) - 22:g} V{yb} H{x_hi:g} V{C.top(9) - 16:g} m-6 -8 l6 8 l6 -8", CORAL)),
    g("pop", t_so + 0.5, txt((x_lo + x_hi) / 2, yb + 44, "\u2717", 24, CORAL, extra=' font-weight="600"')),
    g("fade", t_so + 0.3, txt(x_hi - 10, yb + 5, "sell", 13, CORAL, anchor="end", extra=' font-weight="600"') + txt(x_lo + 10, yb + 5, "buy", 13, CORAL, anchor="start", extra=' font-weight="600"')),
    caption("A sale needs a later day.", t_sale, y=284),
])

# ---------- The rules ----------
c = 4
rt = [T(c, "There is at least"), T(c, "Checking every pair"), T(c, "Prices can also fall"), T(c, "Then no trade makes"), T(c, "and the answer is zero")]
rows = [
    ("1 \u2264 days \u2264 100,000", "every pair: about 5 billion", CORAL, rt[0], rt[1]),
    ("prices can fall every day", "no trade makes money", LW, rt[2], rt[3]),
    ("when no trade pays", "the answer is 0, never negative", LIME, rt[3] + 0.4, rt[4]),
]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rows):
    y = 14 + k * 84
    rp.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>' + code_txt(24, y + 30, rule, 15, LW, anchor="start")))
    rp.append(g("fade", d2, txt(24, y + 56, "\u2192 " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
# mini falling bars on the second row (right side)
y2 = 14 + 84
mini = "".join(f'<rect x="{282 + k * 14}" y="{y2 + 12 + 9 * k}" width="9" height="{40 - 9 * k}" rx="2" fill="{MUT}"/>' for k in range(4))
rp.append(g("fade", rt[2] + 0.4, mini))
figs["Rules"] = "\n".join(rp + [caption("We need far fewer steps than every pair.", rt[1] + 1.4, y=282, color=LW, fs=14)])

# ---------- Think first: pick a sell day ----------
c = 5
t_say = T(c, "Say you sell")
t_cost = T(c, "The earlier days cost")
t_only = T(c, "You can buy")
t_which = T(c, "Which one makes")
C = Chart(base=186, unit=14, n=5)
chips = []
for i in range(4):
    d = t_which + 0.35 * i
    pr = PR[4] - PR[i]
    chips.append(g("fade", d, code_txt(C.cx(i), C.base + 54, f"+{pr}", 16, LW)))
best_i = max(range(4), key=lambda i: PR[4] - PR[i])
figs["PickBuy"] = "\n".join([
    C.floor(), C.days(upto=5),
    C.bars(cls="up", d=0.2, stagger=0.1, upto=5),
    g("fade", t_say, C.lit(4) + C.tag(4, "sell")),
    g("draw", t_say + 0.2, f'<path pathLength="1" d="M{C.cx(0) - 12:g} {C.top(9):g} H{C.cx(4) + 12:g}" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="1"/>'),
    g("fade", t_cost, g("out", t_which - 0.05, "".join(txt(C.cx(i), C.base + 54, "?", 15, MUT, extra=' font-weight="600"') for i in range(4)), "")),
    g("fade", t_only, f'<rect x="{C.cx(0) - 18:g}" y="{C.top(9) - 22:g}" width="{C.cx(3) - C.cx(0) + 36:g}" height="{C.base - C.top(9) + 48:g}" rx="10" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="5 4"/>'),
    *chips,
    g("pop", t_which + 0.35 * 4 + 0.1, f'<rect x="{C.cx(best_i) - 20:g}" y="{C.base + 36}" width="40" height="26" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'),
    caption("Same sell day, different buy days.", t_which + 2.2, y=284, color=LW),
])

# ---------- The obvious way: every pair, as a table ----------
c = 7
TX, TY, CW, CH = 62, 52, 46, 30


def tcell(i, j):
    return TX + (j - 1) * CW, TY + i * CH


t_take, t_then, t_seven = T(c, "Take day one"), T(c, "Then do the same"), T(c, "Seven days make")
t_meas, t_best = T(c, "Measure every profit"), T(c, "The best is six")
tbl = [txt(TX + 3 * CW - 2, 18, "sell day", 13, MUT, cls="fade", d=0.2), txt(10, 18, "buy day", 13, MUT, anchor="start", cls="fade", d=0.2)]
for j in range(1, N):
    x, _ = tcell(0, j)
    tbl.append(txt(x + CW / 2 - 2, 42, str(j + 1), 14, LW, extra=' font-weight="600"', cls="fade", d=0.3))
for i in range(N - 1):
    _, y = tcell(i, 1)
    tbl.append(txt(TX - 20, y + 20, str(i + 1), 14, LW, extra=' font-weight="600"', cls="fade", d=0.3))
row_start = [t_take, t_then] + [t_then + 0.9 + 0.55 * k for k in range(4)]
BEST_PAIR = next((i, j) for i, j, p in PAIRS if p == 6)
cells = []
for i in range(N - 1):
    for j in range(i + 1, N):
        x, y = tcell(i, j)
        p = PR[j] - PR[i]
        stp = 0.42 if i == 0 else 0.12
        d = row_start[i] + (j - i - 1) * stp
        fill, ink = (MID, MUT) if p < 0 else (P, LW)
        label = (MINUS + str(-p)) if p < 0 else ("+" + str(p) if p > 0 else "0")
        cells.append(g("fade", d, f'<rect x="{x}" y="{y}" width="{CW - 4}" height="{CH - 4}" rx="6" fill="{fill}"/>'
                       + code_txt(x + (CW - 4) / 2, y + 20, label, 14, ink)))
bx7, by7 = tcell(*BEST_PAIR)
cells.append(g("pop", t_best, f'<rect x="{bx7 - 2}" y="{by7 - 2}" width="{CW}" height="{CH}" rx="8" fill="{LIME}"/>' + code_txt(bx7 + (CW - 4) / 2, by7 + 20, "+6", 15, G, cls="")))
figs["EveryPair"] = "\n".join(tbl + cells + [
    g("fade", t_seven, txt(180, 262, "7 days \u2192 21 pairs", 15, LW, extra=' font-weight="600"')),
    g("fade", t_best, txt(180, 284, "best profit: 6", 15, LIME, extra=' font-weight="600"')),
])

# ---------- The cost of the obvious way: the same days, searched again ----------
c = 8
t4, t5 = T(c, "Selling on day four"), T(c, "Selling on day five")
t_same = T(c, "those same three")
t_more = T(c, "and one more")
t_every = T(c, "Every sell day")
t_bil = T(c, "five billion")
BW, BH, BX0 = 30, 34, 112
rc = []
for k, s in enumerate([4, 5, 6, 7]):  # sell day number
    y = 28 + k * 52
    if s == 4:
        d_row = t4
    elif s == 5:
        d_row = t5
    else:
        d_row = t_every + 0.5 * (k - 2)
    rc.append(g("fade", d_row, txt(12, y + 22, f"sell day {s}", 14, LW, anchor="start", extra=' font-weight="600"')))
    for day in range(1, 8):
        x = BX0 + (day - 1) * (BW + 4)
        price = PR[day - 1]
        if day < s:  # checked
            repeated = s > 4 and day <= s - 2
            if s == 4:
                fill, ink = LW, G
            elif repeated:
                fill, ink = CORAL, INK
            else:
                fill, ink = LIME, G
            t_el = d_row if s == 4 else (t_same if s == 5 and repeated else (t_more if s == 5 else d_row))
            if s == 5 and repeated:
                # appears light first, turns coral on "those same three"
                rc.append(g("fade", d_row, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{LW}"/>' + code_txt(x + BW / 2, y + 22, str(price), 15, G)))
                rc.append(g("fade", t_same, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{CORAL}"/>' + code_txt(x + BW / 2, y + 22, str(price), 15, INK)))
            elif s == 5:
                rc.append(g("fade", t_more, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{LIME}"/>' + code_txt(x + BW / 2, y + 22, str(price), 15, G)))
            else:
                rc.append(g("fade", t_el, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{fill}"/>' + code_txt(x + BW / 2, y + 22, str(price), 15, ink)))
        elif day == s:  # the sell day itself
            rc.append(g("fade", d_row, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="none" stroke="{LIME}" stroke-width="2.5"/>' + code_txt(x + BW / 2, y + 22, str(price), 15, LIME)))
        else:
            rc.append(g("fade", d_row, f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" fill="{P}"/>'))
figs["RepeatCost"] = "\n".join(rc + [
    caption("Same days, searched again.", t_every + 1.4, y=250, color=CORAL),
    g("pop", t_bil, code_txt(180, 282, "100,000 days \u2248 5,000,000,000 pairs", 14, LW)),
])

# ---------- The key idea: a window from the buy day to today ----------
c = 9
t_win = T(c, "A window")
t_left = T(c, "The left edge")
t_right = T(c, "The right edge is")
t_step = T(c, "steps forward")
t_cheap = T(c, "If today is cheaper")
t_other = T(c, "Otherwise measure")
C = Chart(base=158, unit=12)
li, ri0, ri1 = 1, 2, 3
shade = lambda a, b: (f'<rect x="{C.cx(a) - 18:g}" y="{C.top(9) - 22:g}" width="{C.cx(b) - C.cx(a) + 36:g}" height="{C.base - C.top(9) + 22 + 4:g}" rx="10" fill="{LIME}" fill-opacity="0.22" stroke="{LIME}" stroke-width="2"/>')
# the right pointer: first at day 3, hops to day 4 on "steps forward"
rptr = walk(ptr_up(C.cx(ri1), C.base + 28, "right", LW), [(t_step, -C.step)])
figs["KeyIdea"] = "\n".join([
    C.floor(), C.days(d=0.2),
    g("fade", t_win, shade(li, ri1)),
    C.bars(cls="up", d=0.2, stagger=0.08),
    g("fade", t_left, C.lit(li)),
    g("pop", t_left, ptr_up(C.cx(li), C.base + 28, "left", LIME)),
    g("fade", t_right, rptr),
    txt(180, 22, "buy day \u2192 today", 14, MUT, cls="fade", d=t_win),
    g("up", t_cheap, f'<rect x="8" y="226" width="344" height="30" rx="8" fill="{P}"/>'
      + txt(22, 246, "today cheaper?", 14, LW, anchor="start") + txt(338, 246, "left jumps to right", 14, LIME, anchor="end", extra=' font-weight="600"')),
    g("up", t_other, f'<rect x="8" y="262" width="344" height="30" rx="8" fill="{P}"/>'
      + txt(22, 282, "otherwise", 14, LW, anchor="start") + txt(338, 282, f"profit = right {MINUS} left", 14, LIME, anchor="end", extra=' font-weight="600"')),
])

# ---------- Why it works: a cheaper day is a better buy from then on ----------
c = 10
t_say = T(c, "Say the buy day")
t_today = T(c, "and today costs")
t_sale = T(c, "A later sale")
t_new = T(c, "earns three")
t_old = T(c, "only one")
t_pref = T(c, "Every later sale")
t_meas = T(c, "Sales before today")
t_fin = T(c, "finished")
t_jump = T(c, "Jump to today")
C = Chart(base=178, unit=15)
oi, ti, si = 1, 5, 6
lvl = PR[si]


def gap_col(i, col, label):
    """A dashed column above bar i, up to the sale level, with the profit written inside."""
    h = (lvl - PR[i]) * C.u
    return (f'<rect x="{C.cx(i) - 12:g}" y="{C.top(lvl):g}" width="24" height="{h:g}" rx="4" fill="{col}" fill-opacity="0.25" stroke="{col}" stroke-width="2" stroke-dasharray="4 3"/>'
            + txt(C.cx(i), C.top(lvl) + h / 2 + 5, label, 13 if h < 30 else 15, col, extra=' font-weight="600"'))


def inner_label(i, color=G):
    return txt(C.cx(i), C.base - 5, str(PR[i]), 12, color, extra=' font-weight="600"')


def bare_bars(skip):
    out = []
    for k in range(N):
        el = C.bar(k) + (inner_label(k) if k in skip else C.label(k))
        out.append(g("up", 0.2 + 0.1 * k, el))
    return "\n".join(out)


figs["WhyJump"] = "\n".join([
    C.floor(), C.days(),
    bare_bars({oi, ti}),
    g("draw", t_sale + 0.2, f'<path pathLength="1" d="M{C.cx(oi) - 14:g} {C.top(lvl):g} H{C.cx(si) + 14:g}" fill="none" stroke="{LW}" stroke-width="2" stroke-dasharray="1"/>'),
    g("gone", t_fin, g("fade", t_say, C.bar(oi, fill=LIME) + inner_label(oi) + C.tag(oi, "buy day")) + g("fade", t_old, gap_col(oi, LW, "+1"))),
    g("fade", t_today, C.bar(ti, fill=LIME) + inner_label(ti) + C.tag(ti, "today")),
    g("fade", t_sale, C.bar(si, fill=LW) + C.label(si, LW) + C.tag(si, "sale", LW)),
    g("fade", t_new, gap_col(ti, LIME, "+3")),
    g("fade", t_meas, f'<path d="M{C.cx(oi):g} {C.base + 54} v6 H{C.cx(ti):g} v-6" fill="none" stroke="{MUT}" stroke-width="2"/>' + txt((C.cx(oi) + C.cx(ti)) / 2, C.base + 80, "already measured", 13, MUT)),
    g("draw", t_jump, arrow(f"M{C.cx(oi) + 6:g} {C.base + 100} H{C.cx(ti) - 8:g} m-8 -7 l8 7 l-8 7", LIME)),
    g("fade", t_jump, txt(C.cx(ti) + 6, C.base + 105, "jump", 14, LIME, anchor="start", extra=' font-weight="600"')),
])

# ---------- The walk ----------
c = 11
STEP = 44
C = Chart(base=170, unit=13)
tt = dict(
    start=T(c, "The buy day starts"),
    d2=T(c, "Day two"), cheap2=T(c, "which is cheaper"), jump1=T(c, "buy day jumps there"),
    d3=T(c, "Day three"), p3=T(c, "a profit of five"),
    d4=T(c, "Day four"), p4=T(c, "gives two"),
    d5=T(c, "Day five"), p5=T(c, "gives six"), b5=T(c, "the new best"),
    d6=T(c, "Day six"), cheap6=T(c, "cheaper again"), jump2=T(c, "buy day jumps", 1),
    d7=T(c, "Day seven"), p7=T(c, "gives three"),
    ans=T(c, "The answer is six"),
)
# step events: (right, time right arrives, time status shows, time left jumps or None)
steps = [
    (1, tt["d2"], tt["cheap2"], tt["jump1"]),
    (2, tt["d3"], tt["p3"], None),
    (3, tt["d4"], tt["p4"], None),
    (4, tt["d5"], tt["p5"], None),
    (5, tt["d6"], tt["cheap6"], tt["jump2"]),
    (6, tt["d7"], tt["p7"], None),
]
status, st_t, st_f = [f"buy at 6 (day 1)"], [tt["start"]], [LW]
for (r, t_arr, t_st, t_j), (rr, l_before, kind, profit, l_after, best) in zip(steps, EV):
    assert r == rr
    if kind == "jump":
        status.append(f"{PR[r]} < {PR[l_before]}: cheaper, jump"); st_f.append(LIME)
    else:
        status.append(f"{PR[r]} {MINUS} {PR[l_before]} = {profit}" + (f": best {best}" if profit == best and profit > EV[r - 2][5] else f": best stays {best}")); st_f.append(LIME if profit == best and profit > EV[r - 2][5] else LW)
    st_t.append(t_st)
status.append("answer: 6"); st_t.append(tt["ans"]); st_f.append(LIME)
# window shading: from the left bar to the right bar. On a jump it first spans the old buy day, then collapses onto today.
def win_rect(a, b):
    return (f'<rect x="{C.cx(a) - 14:g}" y="{C.top(9) - 20:g}" width="{C.cx(b) - C.cx(a) + 28:g}" height="{C.base - C.top(9) + 20 + 4:g}" rx="9" fill="{LIME}" fill-opacity="0.2" stroke="{LIME}" stroke-width="1.5"/>')


wins = []
for k, ((r, t_arr, t_st, t_j), ev) in enumerate(zip(steps, EV)):
    t_next = steps[k + 1][1] - 0.05 if k < len(steps) - 1 else None
    if ev[2] == "jump":
        first = g("out", t_j - 0.05, g("fade", t_arr + 0.2, win_rect(ev[1], r)))
        second = g("fade", t_j, win_rect(r, r))
        if t_next:
            second = g("out", t_next, second)
        wins += [first, second]
    else:
        el = g("fade", t_arr + 0.2, win_rect(ev[4], r))
        wins.append(g("out", t_next, el) if t_next else el)
# the left bar is lime from the moment the buy day is set
lefts = [(0, tt["start"], tt["jump1"] - 0.05), (1, tt["jump1"], tt["jump2"] - 0.05), (5, tt["jump2"], None)]
lbars = []
for i, a, b in lefts:
    el = g("fade", a, C.lit(i))
    if b:
        el = g("out", b, el)
    lbars.append(el)
# the best sale so far, marked on its bar
best_mark = g("fade", tt["b5"], f'<rect x="{C.cx(4) - 11:g}" y="{C.top(9) - 20:g}" width="22" height="{C.base - C.top(9) + 20:g}" rx="5" fill="none" stroke="{LW}" stroke-width="2" stroke-dasharray="4 3"/>')
lp = f'<g class="move" style="--d:{tt["jump1"]:.2f}s;--dx:{-STEP}px"><g class="move" style="--d:{tt["jump2"]:.2f}s;--dx:{-4 * STEP}px">' + ptr_up(C.cx(5), C.base + 26, "left", LIME) + "</g></g>"
# the left pointer ends on day 6: it is on day 1 before jump 1, on day 2 before jump 2
rp_hops = [(steps[k][1], -STEP) for k in range(1, len(steps))]
st_h = 46
figs["Walk"] = "\n".join([
    C.floor(), C.days(),
    *wins,
    C.bars(cls="up", d=0.2, stagger=0.08),
    *lbars, best_mark,
    g("fade", tt["start"], lp),
    g("fade", steps[0][1], walk(ptr_down(C.cx(6), C.top(9) - 18, "right", LW), rp_hops)),
    f'<rect class="fade" style="--d:.3s" x="20" y="232" width="320" height="{st_h + 8}" rx="12" fill="{P}"/>',
    swap_text(180, 252, status, st_t, fs=15, fills=st_f),
    swap_text(180, 276, ["best so far: 0", "best so far: 5", "best so far: 6"], [tt["start"], tt["p3"], tt["b5"]], fs=15, fills=[MUT, LIME, LIME]),
])

# ---------- The code ----------
c = 12
SRC = source_lines("max_profit")
CODE = [colorize(l) for l in SRC]
assert len(CODE) == 10, SRC
cues = [((1, 2), T(c, "Start with")), ((3, 3), T(c, "Move right")), ((4, 4), T(c, "Find the profit")),
        ((5, 6), T(c, "A negative profit")), ((7, 8), T(c, "Otherwise")), ((9, 9), T(c, "Return the best"))]
Y0, LH = 8, 22
bars = []
for k, ((a, b), t) in enumerate(cues):
    y = Y0 + 44 + a * LH - 16
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(b - a + 1) * LH - 2}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(cues) - 1:
        rect = f'<g class="out" style="--d:{cues[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = code_window(CODE, y0=Y0, lh=LH, h=len(CODE) * LH + 34, under=bars)

# ---------- The cost ----------
c = 13
t_new, t_mem = T(c, "take about"), T(c, "And the extra memory")
figs["Cost"] = "\n".join([
    txt(180, 26, "100,000 days", 15, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 62, "every pair", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="70" width="328" height="26" rx="5" fill="{CORAL}"/>',
    txt(344, 118, "about 5 billion pairs", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.6),
    txt(16, 150, "one pass", 13, MUT, anchor="start", cls="fade", d=t_new),
    f'<rect class="grow" style="--d:{t_new + 0.1:.2f}s" x="16" y="158" width="3" height="26" rx="1.5" fill="{LIME}"/>',
    txt(28, 176, "about 100,000 steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_new + 0.5),
    g("up", t_mem, f'<rect x="8" y="204" width="344" height="46" rx="10" fill="{P}"/>'
      + txt(22, 232, "extra memory", 14, MUT, anchor="start") + code_txt(338, 232, "left, best", 16, LIME, anchor="end")),
    caption("Bars drawn to scale.", t_mem + 1.6, y=282, color=MUT),
])

# ---------- Watch out ----------
c = 14
t_tempt = T(c, "A tempting shortcut")
t_here = T(c, "Here that is")
t_but = T(c, "But the nine")
t_nobody = T(c, "so nobody")
t_real = T(c, "The real answer")
t_also = T(c, "Also start")
C = Chart(base=150, unit=11)
xl2, xh2 = C.cx(5), C.cx(4)
figs["WatchOut"] = "\n".join([
    C.floor(), C.days(),
    C.bars(cls="up", d=0.2, stagger=0.1),
    g("fade", t_tempt, C.lit(5) + C.lit(4)),
    g("draw", t_but, arrow(f"M{xl2:g} {C.top(1) - 22:g} V16 H{xh2:g} V{C.top(9) - 20:g} m-6 -8 l6 8 l6 -8", CORAL, 2.5)),
    g("pop", t_nobody, txt((xl2 + xh2) / 2, 46, "\u2717", 22, CORAL, extra=' font-weight="600"')),
    g("fade", t_real, C.lit(1, LIME)),
    g("fade", t_here, f'<rect x="8" y="190" width="344" height="30" rx="8" fill="{P}"/>' + code_txt(20, 210, f"highest {MINUS} lowest = 9 {MINUS} 1 = 8", 14, CORAL, anchor="start")),
    g("fade", t_nobody, code_txt(338, 210, "\u2717", 16, CORAL, anchor="end")),
    g("fade", t_real, f'<rect x="8" y="226" width="344" height="30" rx="8" fill="{P}"/>' + code_txt(20, 246, f"buy 3, sell 9 = 6", 14, LIME, anchor="start") + code_txt(338, 246, "\u2713", 16, LIME, anchor="end")),
    g("fade", t_also, f'<rect x="8" y="262" width="344" height="30" rx="8" fill="{P}"/>' + code_txt(20, 282, "best = 0", 14, LW, anchor="start") + txt(338, 282, "falling prices give 0", 14, LIME, anchor="end", extra=' font-weight="600"')),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if CARDS else "(default timings)")
