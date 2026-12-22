"""Generate the lc-min-cost-climbing-stairs short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-min-cost-climbing-stairs/figures.py src/components/shorts/figures/lc-min-cost-climbing-stairs
An optional second argument names a draft YAML to read instead of src/content/shorts.
Walk timings come from public/shorts/lc-min-cost-climbing-stairs/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (best_route, greedy_route, min_cost, min_cost_stop_short, plain_calls,  # noqa: E402
                      plain_calls_total, route_count, table_trace, two_trace)

OUT = sys.argv[1]
SLUG = "lc-min-cost-climbing-stairs"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59",
                                               "#2a0a05", "#c4d8cc", "#fff")

# the one example of the short
COST = [4, 7, 9, 1, 3, 2]
N = len(COST)
BEST, TRIES = table_trace(COST)
ROUTE = best_route(COST)
assert BEST == [0, 0, 4, 7, 8, 8, 10] and ROUTE == [1, 3, 5, 6] and min_cost(COST) == 10
assert TRIES == {2: (7, 4), 3: (13, 7), 4: (8, 13), 5: (11, 8), 6: (10, 11)}
assert greedy_route(COST) == (14, [0, 1, 3, 5, 6])
PAIRS = two_trace(COST)
assert PAIRS == [(0, 0), (0, 4), (4, 7), (7, 8), (8, 8), (8, 10)]
CALLS = plain_calls(N)
assert CALLS == [5, 8, 5, 3, 2, 1, 1] and sum(CALLS) == plain_calls_total(N) == 25
CALLS_50 = plain_calls_total(50)
assert CALLS_50 == 40_730_022_147 and CALLS_50 > 40_000_000_000
DIGITS = len(str(route_count(1000)))
assert DIGITS == 210
assert min_cost_stop_short(COST) == 8


# ---------- narration timings ----------
YAML_PATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES = {}   # title -> 1-based card number (cover is 1)
DISPLAY = {}  # card number -> displayed text (title and body)
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}, False
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
    return out, True


WORDS, NARRATED = load_words()
if NARRATED:
    missing = [n for n in DISPLAY if n not in WORDS]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def words_of(c):
    return WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = words_of(c)
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    return words_of(c)[-1][1]


# ---------- helpers (from the two-pointers and climbing-stairs templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    extra = ' font-weight="600"' + (' class="code"' if code else "")
    return txt(x, y, s, fs, fill, anchor, extra, cls, d)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def flash(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk2(inner, hops):
    """hops: (time, dx, dy). Each layer slides from its offset to its place; the first layer is outermost."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px;--dy:{dy}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", weight="600", code=True):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        if not v:
            continue
        f = final_fill if (last and final_fill) else fill
        cls = "fade code" if code else "fade"
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def panel(x, y, w, h, stroke=None, d=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    a = f' class="fade" style="--d:{d:.2f}s"' if d is not None else ""
    return f'<rect{a} x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"{s}/>'


def hop(x1, y1, x2, y2, lift, color, w=2.4, head=6, badge=None, u=0.5):
    """A curved arrow from (x1, y1) to (x2, y2), bowed up by `lift`, with an optional badge on it."""
    cx, cy = (x1 + x2) / 2, min(y1, y2) - lift
    a = math.atan2(y2 - cy, x2 - cx)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    out = (f'<path d="M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
           f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')
    if badge is not None:
        mx = (1 - u) ** 2 * x1 + 2 * u * (1 - u) * cx + u * u * x2
        my = (1 - u) ** 2 * y1 + 2 * u * (1 - u) * cy + u * u * y2
        out += (f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="10" fill="{color}"/>'
                f'<text x="{mx:.1f}" y="{my + 4.6:.1f}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{G}">{badge}</text>')
    return out


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            t_in, t_out = hl[i]
            bar = f'<rect x="14" y="{y - 15}" width="332" height="22" rx="4" fill="{MID}"/>'
            out.append(flash(bar, t_in, t_out))
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return parts


def source_lines(func):
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


# ---------- the staircase: stairs 0 to 5, then the top at position 6 ----------
CW, CG, X0 = 44, 4, 14


def colx(i):
    return X0 + i * (CW + CG)


def ccx(i):
    return colx(i) + CW / 2


def height(i):
    return 36 + 13 * i


def top(i, base):
    return base - height(i)


def stair(i, base, state="on"):
    """One block with its price coin. The top (i == N) is a dashed block with no price."""
    x, y, h = colx(i), top(i, base), height(i)
    if i == N:
        return (f'<rect x="{x}" y="{y}" width="{CW}" height="{h}" rx="4" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="5 4"/>'
                + bold(ccx(i), y + 21, "top", 14, LIME))
    return (f'<rect x="{x}" y="{y}" width="{CW}" height="{h}" rx="4" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'
            + coin(i, base, state))


def coin(i, base, state="on"):
    fill, ink = {"on": (LW, G), "hit": (LIME, G), "bad": (CORAL, INK)}[state]
    cx, cy = ccx(i), top(i, base) + 18
    return (f'<circle cx="{cx:g}" cy="{cy:g}" r="13" fill="{fill}"/>'
            + bold(cx, cy + 5.4, str(COST[i]), 15, ink, code=True))


def staircase(base, d=0.2, labels=True):
    body = "".join(stair(i, base) for i in range(N + 1))
    if labels:
        body += "".join(txt(ccx(i), base + 15, str(i), 13, MUT, extra=' font-weight="600"') for i in range(N))
    return g("fade", d, body)


def stair_hop(src, dst, color, base, badge="cost", w=2.6):
    """The arc for one move from stair src up to stair dst, with the price paid on its badge."""
    size = dst - src
    x1, y1 = ccx(src), top(src, base) - 1
    x2 = ccx(dst) + (-10 if size == 1 else 9)
    y2 = top(dst, base) - 1
    return hop(x1, y1, x2, y2, 20 if size == 1 else 46, color, w=w, badge=COST[src] if badge == "cost" else badge,
               u=0.5 if size == 1 else 0.38)


def coin_ring(i, base, color, sw=3):
    return f'<circle cx="{ccx(i):g}" cy="{top(i, base) + 18:g}" r="17" fill="none" stroke="{color}" stroke-width="{sw}"/>'


figs = {}

# ---------- Cover ----------
CB = 222
cv = [txt(180, 26, "pay a stair's price to leave it", 14, MUT), staircase(CB, 0.1, labels=False)]
for k, (a, b) in enumerate(zip(ROUTE, ROUTE[1:])):
    cv.append(g("fade", 0.6 + 0.35 * k, stair_hop(a, b, LIME, CB, badge=None)))
for k, i in enumerate(ROUTE[:-1]):
    cv.append(g("pop", 0.5 + 0.35 * k, coin(i, CB, "hit")))
cv.append(txt((ccx(0) + ccx(1)) / 2, CB + 17, "start at 0 or 1", 12, MUT))
cv.append(bold(198, 262, "cheapest: 7 + 1 + 2 = 10", 18, LIME, cls="fade", d=1.7))
cv.append(txt(198, 284, "to get past the last stair", 13, MUT, cls="fade", d=1.8))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: one route, paid stair by stair ----------
C = card("Pay a stair's price")
q_start = at(C, "start on stair zero")
q_pay = [at(C, "pay four"), at(C, "pay nine"), at(C, "pay three")]
q_climb = [at(C, "and climb two", 1, 1), at(C, "and climb two", 1, 2), at(C, "and climb two", 1, 3)]
q_top, q_less = at(C, "that is the top"), at(C, "can a route")
QB = 200
HAND = [0, 2, 4, 6]
tq = [txt(180, 22, "climb one or two stairs each time", 13, MUT, cls="fade", d=0.2), staircase(QB, 0.2)]
for k, (a, b) in enumerate(zip(HAND, HAND[1:])):
    tq.append(g("pop", q_pay[k], coin(a, QB, "hit")))
    tq.append(g("fade", q_climb[k], stair_hop(a, b, LIME, QB, badge=None)))
pos = [(ccx(i), top(i, QB) - 9) for i in HAND]
fx, fy = pos[-1]
token = f'<circle cx="{fx:g}" cy="{fy:g}" r="8" fill="{WHITE}" stroke="{G}" stroke-width="2"/>'
hops = [(q_climb[k], round(pos[k][0] - pos[k + 1][0], 1), round(pos[k][1] - pos[k + 1][1], 1)) for k in range(3)]
tq.append(g("fade", q_start, walk2(token, hops)))
tq.append(panel(14, 224, 332, 64, d=0.3))
tq.append(txt(30, 248, "paid so far", 13, MUT, anchor="start", cls="fade", d=0.4))
tq.append(swap_text(30, 275, ["0", "4", "4 + 9 = 13", "4 + 9 + 3 = 16"], [q_start] + q_pay, fs=19, fill=LW, final_fill=LIME, anchor="start"))
tq.append(g("pop", q_less, bold(280, 263, "cheaper?", 17, CORAL)))
figs["TheQuestion"] = "\n".join(tq)

# ---------- The rules ----------
C = card("Start on stair zero or stair one")
ru_start = at(C, "start on stair zero")
ru_top, ru_two, ru_zero = at(C, "the top is"), at(C, "two to a thousand"), at(C, "price can be zero")
ru_thousand, ru_cannot = at(C, "with a thousand stairs"), at(C, "so we cannot")
RB = 128
ru = [staircase(RB, 0.2, labels=False)]
for i, t in ((0, ru_start), (1, at(C, "or stair one", 2))):
    ru.append(g("fade", t, g("drop", t, arrow(ccx(i), top(i, RB) - 30, ccx(i), top(i, RB) - 5, LIME, 3, 8)
                              + bold(ccx(i), top(i, RB) - 36, "start", 13, LIME))))
ru.append(g("pop", ru_top, ring(colx(N), top(N, RB), CW, height(N), LIME, 2.5)))
rows = [("2 to 1,000 stairs", ru_two, LW), ("price of a stair: 0 to 999", ru_zero, LW),
        (f"1,000 stairs: a {DIGITS} digit number of routes", ru_thousand, CORAL)]
for k, (s, t, col) in enumerate(rows):
    y = 140 + k * 40
    ru.append(g("up", t, f'<rect x="14" y="{y}" width="332" height="34" rx="9" fill="{P}"/>' + bold(180, y + 22, s, 14, col)))
ru.append(caption("Too many to try one by one.", ru_cannot, y=280, color=CORAL))
figs["Rules"] = "\n".join(ru)

# ---------- Think first: always the cheaper next stair ----------
C = card("Why not always step")
ch_start = at(C, "cheaper bottom stair")
ch_79, ch_19, ch_23 = at(C, "seven over nine"), at(C, "one over nine"), at(C, "two over three")
ch_14, ch_but, ch_ten, ch_waste = at(C, "that totals fourteen"), at(C, "but starting"), at(C, "only ten"), at(C, "a cheap first step")
HB = 184
ch = [txt(180, 22, "always take the cheaper next stair?", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2), staircase(HB, 0.2)]
_, GP = greedy_route(COST)
gt = [ch_start, ch_79, ch_19, ch_23]
greedy_layer = []
greedy_layer.append(g("pop", gt[0], coin_ring(0, HB, CORAL)))
for k, (a, b) in enumerate(zip(GP, GP[1:])):
    t = gt[k + 1] if k < 3 else ch_14 - 0.3
    greedy_layer.append(g("fade", t + 0.35 if k < 3 else t, stair_hop(a, b, CORAL, HB, badge=None)))
    greedy_layer.append(g("pop", t + 0.3 if k < 3 else t, coin_ring(b, HB, CORAL)) if b < N else "")
# the two stairs compared at each choice
for (a, b), t, t_end in (((1, 2), ch_79, ch_19), ((2, 3), ch_19, ch_23), ((4, 5), ch_23, ch_14)):
    ch.append(flash("".join(f'<rect x="{colx(i) - 1}" y="{top(i, HB) - 1}" width="{CW + 2}" height="{height(i) + 2}" rx="5" fill="none" stroke="{WHITE}" stroke-width="2" stroke-dasharray="4 3"/>' for i in (a, b)), t, t_end - 0.05))
ch.append(g("out", ch_but, "\n".join(greedy_layer)))
for k, (a, b) in enumerate(zip(ROUTE, ROUTE[1:])):
    ch.append(g("fade", ch_but + 0.6 + 0.3 * k, stair_hop(a, b, LIME, HB, badge=None)))
for k, i in enumerate(ROUTE[:-1]):
    ch.append(g("pop", ch_but + 0.45 + 0.3 * k, coin_ring(i, HB, LIME)))
ch.append(panel(14, 204, 332, 84, d=0.3))
ch.append(txt(28, 232, "cheaper step", 13, MUT, anchor="start", cls="fade", d=ch_start))
ch.append(swap_text(332, 232, ["4", "4 + 7", "4 + 7 + 1", "4 + 7 + 1 + 2", "4 + 7 + 1 + 2 = 14"],
                    [ch_start, ch_79 + 0.3, ch_19 + 0.3, ch_23 + 0.3, ch_14], fs=16, fill=CORAL, anchor="end"))
ch.append(txt(28, 264, "start on 1", 13, MUT, anchor="start", cls="fade", d=ch_but))
ch.append(g("fade", ch_ten, bold(332, 264, "7 + 1 + 2 = 10", 16, LIME, anchor="end", code=True)))
ch.append(g("fade", ch_waste, txt(180, 283, "the cheap first step cost extra", 12, MUT)))
figs["CheaperStep"] = "\n".join(ch)

# ---------- Think first: the very last move ----------
C = card("How can the very last move")
lm_five, lm_four = at(C, "from stair five"), at(C, "from stair four")
lm_no, lm_which, lm_how = at(C, "no other way"), at(C, "whichever you pick"), at(C, "how cheaply")
LB = 168
lm = [staircase(LB, 0.2)]
lm.append(g("fade", lm_five, stair_hop(5, 6, LW, LB)))
lm.append(g("pop", lm_five, coin_ring(5, LB, LW)))
lm.append(g("fade", lm_four, stair_hop(4, 6, LIME, LB)))
lm.append(g("pop", lm_four, coin_ring(4, LB, LIME)))
for i, col in ((5, LW), (4, LIME)):
    y = top(i, LB) + 52
    lm.append(g("pop", lm_how, f'<circle cx="{ccx(i):g}" cy="{y:g}" r="13" fill="{G}" stroke="{col}" stroke-width="2"/>'
                + bold(ccx(i), y + 6, "?", 17, col)))
lm.append(g("up", lm_five + 0.3, panel(14, 192, 160, 62, LW)
            + bold(94, 216, "from stair 5", 14, LW) + bold(94, 241, "? + 2", 17, LW, code=True)))
lm.append(g("up", lm_four + 0.3, panel(186, 192, 160, 62, LIME)
            + bold(266, 216, "from stair 4", 14, LIME) + bold(266, 241, "? + 3", 17, LIME, code=True)))
lm.append(caption("? = the cheapest way to arrive there", lm_how + 0.3, y=282, color=WHITE, fs=14))
figs["LastMove"] = "\n".join(lm)

# ---------- The obvious way: the full tree of calls ----------
NODES = []  # (stair, x, depth, parent index, one or two)


def build(i, depth, parent, size, leaf):
    me = len(NODES)
    NODES.append([i, None, depth, parent, size])
    if i <= 1:
        NODES[me][1] = 24 + 26 * leaf[0]
        leaf[0] += 1
    else:
        a = build(i - 1, depth + 1, me, 1, leaf)
        b = build(i - 2, depth + 1, me, 2, leaf)
        NODES[me][1] = (NODES[a][1] + NODES[b][1]) / 2
    return me


build(N, 0, None, 0, [0])
assert len(NODES) == 25 and [sum(1 for n in NODES if n[0] == k) for k in range(N + 1)] == CALLS


def ny(depth):
    return 44 + 36 * depth


def node(k, fill=LW, ink=G):
    i, x, depth = NODES[k][:3]
    return (f'<circle cx="{x:g}" cy="{ny(depth)}" r="{14 if i == N else 11}" fill="{fill}"/>'
            + bold(x, ny(depth) + 4.8, "top" if i == N else str(i), 12 if i == N else 13, ink, code=True))


def edge(k, color=MUT, w=1.2):
    i, x, depth, parent, size = NODES[k]
    px, pd = NODES[parent][1], NODES[parent][2]
    return f'<line x1="{px:g}" y1="{ny(pd) + 10}" x2="{x:g}" y2="{ny(depth) - 10}" stroke="{color}" stroke-width="{w}"/>'


C = card("Try both last moves")
pr_five, pr_four, pr_ask = at(C, "come from stair five"), at(C, "from stair four"), at(C, "each of those asks")
pr_stop, pr_keep = at(C, "the asking stops"), at(C, "keep the cheaper")
pr = [txt(14, 24, "each circle asks: cheapest way to that stair?", 13, MUT, anchor="start", cls="fade", d=0.2),
      g("pop", 0.3, node(0))]
step = max(0.35, (pr_stop - pr_ask) / 5)
for k in range(1, len(NODES)):
    depth = NODES[k][2]
    if depth == 1:
        t = pr_five if NODES[k][4] == 1 else pr_four
    else:
        t = pr_ask + step * (depth - 2)
    pr.append(g("fade", t, edge(k)))
    pr.append(g("pop", t + 0.1, node(k)))
for k in range(len(NODES)):
    if NODES[k][0] <= 1:
        pr.append(g("pop", pr_stop, node(k, LIME)))
# the price on each of the first two edges
for k, col in ((1, LW), ([j for j, n in enumerate(NODES) if n[3] == 0][1], LIME)):
    i, x, depth = NODES[k][:3]
    mx, my = (NODES[0][1] + x) / 2, (ny(0) + ny(1)) / 2
    pr.append(g("pop", pr_five if NODES[k][4] == 1 else pr_four, f'<rect x="{mx - 14:g}" y="{my - 10}" width="28" height="19" rx="5" fill="{G}" stroke="{col}" stroke-width="1.5"/>'
                + bold(mx, my + 4.2, f"+{COST[i]}", 12, col, code=True)))
pr.append(caption("stairs 0 and 1: free start", pr_stop + 0.2, y=262, color=LIME, fs=14))
pr.append(caption("every split keeps the cheaper total", pr_keep, y=284, color=WHITE, fs=14))
figs["PlainRecursion"] = "\n".join(pr)

# ---------- The cost: the same stairs are solved again ----------
C = card("The same stairs are solved")
rp_four, rp_three, rp_two = at(C, "stair four is solved"), at(C, "stair three three"), at(C, "stair two five")
rp_25, rp_50, rp_forty = at(C, "that is twenty five"), at(C, "for fifty stairs"), at(C, "over forty billion")
rp = [txt(14, 24, "all the calls for 6 stairs", 13, MUT, anchor="start", cls="fade", d=0.1)]
rp += [g("fade", 0.2, edge(k)) for k in range(1, len(NODES))]
rp += [g("fade", 0.2, node(k)) for k in range(len(NODES))]
marks = [(4, rp_four, CORAL, INK), (3, rp_three, LIME, G), (2, rp_two, WHITE, G)]
for stair_no, t, fill, ink in marks:
    for k in range(len(NODES)):
        if NODES[k][0] == stair_no:
            rp.append(g("pop", t, node(k, fill, ink)))
for j, (stair_no, t, fill, ink) in enumerate(marks):
    x = 14 + j * 114
    rp.append(g("pop", t, f'<rect x="{x}" y="240" width="104" height="23" rx="7" fill="{fill}"/>'
                + bold(x + 52, 256, f"stair {stair_no}: {CALLS[stair_no]}x", 13, ink)))
rp.append(swap_text(180, 286, ["25 calls", f"50 stairs: {CALLS_50:,} calls"], [rp_25, rp_forty], fs=15, fill=LW, final_fill=CORAL, code=False))
figs["Repeats"] = "\n".join(rp)

# ---------- The key idea: only the cheapest way to a stair matters ----------
C = card("Find each stair's cheapest")
eo_seven, eo_thirteen = at(C, "one costs seven"), at(C, "the other thirteen")
eo_same, eo_only, eo_once = at(C, "climb after it"), at(C, "only seven"), at(C, "work out each stair")
eo_low, eo_dp = at(C, "lowest first"), at(C, "this is dynamic")
EB = 170
eo = [staircase(EB, 0.2, labels=False)]
# route A: start on 1, two stairs up. route B: start on 0, two up, then one up.
eo.append(g("pop", at(C, "reach stair three"), coin_ring(3, EB, WHITE)))
eo.append(g("fade", eo_seven, stair_hop(1, 3, LIME, EB)))
route_b = stair_hop(0, 2, CORAL, EB) + stair_hop(2, 3, CORAL, EB)
eo.append(g("gone", eo_only + 0.2, g("fade", eo_thirteen, route_b)))
eo.append(g("fade", eo_same, f'<path d="M{ccx(3) + 6:g} {top(3, EB) - 8:g} Q{ccx(4):g} {top(6, EB) - 34:g} {ccx(6):g} {top(6, EB) - 8:g}" fill="none" stroke="{WHITE}" stroke-width="2.5" stroke-dasharray="6 5"/>'
            + txt(ccx(4) - 2, top(6, EB) - 25, "same climb after", 12, WHITE)))
eo.append(panel(14, 180, 100, 30, LIME, d=eo_seven))
eo.append(g("fade", eo_seven, bold(64, 200, "7 ✓", 16, LIME, code=True)))
eo.append(g("fade", eo_thirteen, panel(122, 180, 100, 30, CORAL) + bold(172, 200, "4 + 9 = 13", 14, CORAL, code=True)))
eo.append(g("pop", eo_only + 0.2, f'<line x1="130" y1="195" x2="214" y2="195" stroke="{WHITE}" stroke-width="2.5"/>'))
eo.append(g("fade", eo_once, txt(232, 195, "once per stair,", 13, LW, anchor="start", extra=' font-weight="600"')))
eo.append(g("fade", eo_low, txt(232, 211, "lowest first", 13, LIME, anchor="start", extra=' font-weight="600"')))
eo.append(g("up", eo_dp, panel(8, 226, 344, 60, LIME) + bold(180, 250, "dynamic programming", 17, LIME)
            + txt(180, 272, "Coding Patterns, Part 24", 13, LW)))
figs["EachOnce"] = "\n".join(eo)

# ---------- The walk ----------
WB = 158            # base of the stairs
ROW = 174           # top of the row of cheapest totals
CHW, CHH = 40, 26


def total_cell(i, v, state="on", cls="", d=None):
    return cell(colx(i) + 2, ROW, CHW, CHH, v, state, 15, cls, d)


def walk_frame(filled):
    out = [staircase(WB, 0.15, labels=False)]
    out += [total_cell(i, "", "panel", "fade", 0.2) for i in range(N + 1)]
    out += [total_cell(i, BEST[i], "on", "fade", 0.2) for i in range(filled)]
    out.append(txt(180, ROW + 39, "cheapest total to arrive", 12, MUT, cls="fade", d=0.2))
    out.append(panel(14, 220, 332, 70, d=0.3))
    return out


def walk_step(i, t_ask, t_keep, t_out):
    """One stair of the walk: two ways in, then the cheaper one is kept."""
    one, two = TRIES[i]
    win_one = one < two
    body = [flash(stair_hop(i - 1, i, LW, WB) + ring(colx(i) + 2, ROW, CHW, CHH, WHITE, 2), t_ask[0], t_out)]
    body.append(flash(stair_hop(i - 2, i, LIME, WB), t_ask[1], t_out))
    lines = [(f"from {i - 1}:  {BEST[i - 1]} + {COST[i - 1]} = {one}", t_ask[0], 248, win_one, LW),
             (f"from {i - 2}:  {BEST[i - 2]} + {COST[i - 2]} = {two}", t_ask[1], 278, not win_one, LIME)]
    for s, t, y, win, colr in lines:
        row = txt(34, y, s, 16, colr, anchor="start", extra=' font-weight="600" class="code"')
        if win:
            mark = g("fade", t_keep, f'<rect x="22" y="{y - 20}" width="316" height="27" rx="7" fill="none" stroke="{LIME}" stroke-width="2"/>'
                     + bold(318, y, "✓", 17, LIME))
        else:
            mark = ""
            row = g("gone", t_keep, row)
        el = g("fade", t, row) + mark
        body.append(el if t_out is None else g("out", t_out, el))
    body.append(total_cell(i, BEST[i], "hit" if i == N else "on", "pop", t_keep))
    return body


C = card("Stairs zero and one cost nothing")
wl_free = at(C, "stairs zero and one")
steps = {
    2: ((at(C, "seven by way"), at(C, "four by way")), at(C, "keep four")),
    3: ((at(C, "thirteen from stair two"), at(C, "seven from stair one")), at(C, "keep seven")),
    4: ((at(C, "eight from stair three"), at(C, "thirteen from stair two", 0, 2)), at(C, "keep eight")),
}
wl = walk_frame(0)
wl.insert(0, txt(14, 22, "badges: the price paid to make that move", 12, MUT, anchor="start", cls="fade", d=0.2))
wl.append(total_cell(0, 0, "hit", "pop", wl_free))
wl.append(total_cell(1, 0, "hit", "pop", wl_free + 0.3))
starts = {i: steps[i][0][0] - 0.3 for i in steps}
for i in (2, 3, 4):
    t_ask, t_keep = steps[i]
    t_out = starts[i + 1] if i < 4 else None
    assert t_ask[0] < t_ask[1] < t_keep and (t_out is None or t_keep < t_out - 0.1), (i, t_ask, t_keep, t_out)
    wl += walk_step(i, t_ask, t_keep, t_out)
figs["WalkLow"] = "\n".join(wl)

C = card("The top takes the cheaper")
w5 = ((at(C, "eleven from stair four"), at(C, "eight from stair three")), at(C, "keep eight"))
w6 = ((at(C, "ten from stair five"), at(C, "eleven from stair four", 0, 2)), at(C, "keep ten"))
wt_back, wt_five, wt_three, wt_one = (at(C, "follow the winners"), at(C, "through stairs five", 2), at(C, "and three", 1),
                                      at(C, "start on stair one"))
wt = walk_frame(5)
assert w5[0][0] < w5[0][1] < w5[1] < w6[0][0] - 0.4
wt += walk_step(5, w5[0], w5[1], w6[0][0] - 0.3)
wt += walk_step(6, w6[0], w6[1], wt_back - 0.15)
for (a, b), t in zip([(5, 6), (3, 5), (1, 3)], [wt_back, wt_five + 0.2, wt_three + 0.2]):
    wt.append(g("fade", t, stair_hop(a, b, LIME, WB, w=3.5)))
for i, t in zip([5, 3, 1], [wt_five, wt_three, wt_one]):
    wt.append(g("pop", t, coin(i, WB, "hit")))
    wt.append(g("pop", t, ring(colx(i) + 2, ROW, CHW, CHH, LIME, 2.5)))
wt.append(g("fade", wt_back, bold(180, 250, "back from the top: 5, then 3, then 1", 14, LW)))
wt.append(g("fade", wt_one, bold(180, 278, "start on 1, pay 7 + 1 + 2 = 10", 16, LIME)))
figs["WalkTop"] = "\n".join(wt)

# ---------- Save space: only the last two totals ----------
C = card("Only the last two totals")
tn_back, tn_keep = at(C, "one and two stairs back"), at(C, "so keep two numbers")
T = [at(C, "zero and zero"), at(C, "zero and four"), at(C, "four and seven"), at(C, "seven and eight"),
     at(C, "eight and eight"), at(C, "eight and ten")]
assert all(T[k + 1] - T[k] > 0.5 for k in range(len(T) - 1)), T
TY = 76
tn = [txt(180, 30, "cheapest total to arrive on each stair", 13, MUT, cls="fade", d=0.1)]
for i in range(N + 1):
    tn.append(txt(ccx(i), TY - 10, "top" if i == N else str(i), 13, MUT, extra=' font-weight="600"', cls="fade", d=0.1))
    tn.append(cell(colx(i) + 2, TY, CHW, 36, BEST[i], "hit" if i == N else "on", 17, "fade", 0.2))
# before the narration names the two numbers: one stair looking back
look = (hop(ccx(3), TY + 40, ccx(4) - 6, TY + 40, -22, LW) + hop(ccx(2), TY + 40, ccx(4) + 4, TY + 40, -46, LIME)
        + ring(colx(4) + 2, TY, CHW, 36, WHITE, 2.5))
tn.append(flash(look, tn_back, T[0] - 0.1))
# PAIRS[k] is (total for stair k, total for stair k + 1)
win = f'<rect x="{colx(5) - 2}" y="{TY - 5}" width="{2 * CW + CG + 4}" height="46" rx="9" fill="none" stroke="{WHITE}" stroke-width="3"/>'
tn.append(g("fade", T[0], walk2(win, [(T[k], -(CW + CG), 0) for k in range(1, 6)])))
for bx, label, vals in [(44, "prev", [p for p, _ in PAIRS]), (188, "cur", [c for _, c in PAIRS])]:
    tn.append(g("fade", tn_keep, panel(bx, 182, 128, 70, MID) + bold(bx + 64, 204, label, 14, MUT, code=True)))
    tn.append(swap_text(bx + 64, 240, [str(v) for v in vals], T, fs=28, fill=LW, final_fill=LIME))
tn.append(caption("Older totals are never read again.", T[-1] + 0.6, y=280))
figs["TwoNumbers"] = "\n".join(tn)

# ---------- The code ----------
C = card("Two numbers and one short loop")
cd_zero, cd_pass, cd_add, cd_keep = at(C, "start both at zero"), at(C, "each pass"), at(C, "add the price"), at(C, "keep the smaller")
code_lines = source_lines("min_cost")
assert len(code_lines) == 7
figs["Code"] = (code_window(code_lines, y0=12, fs=14, lh=27, hl={1: (cd_zero, cd_pass - 0.1), 2: (cd_pass, cd_add - 0.1), 3: (cd_add, cd_keep - 0.1),
                                                        4: (cd_add + 0.3, cd_keep - 0.1), 5: (cd_keep, None)}) + "\n"
                + txt(180, 262, "one: arrive by a one stair move", 13, MUT, cls="fade", d=cd_add)
                + txt(180, 282, "two: arrive by a two stair move", 13, MUT, cls="fade", d=cd_add + 0.3))

# ---------- The cost ----------
C = card("From billions of calls")
cs_plain, cs_loop, cs_two, cs_thousand = (at(C, "over forty billion"), at(C, "forty nine steps", 0, 2), at(C, "just two numbers"),
                                          at(C, "even a thousand"))
STEPS = 49


def bar_w(v):
    return max(3, round(328 * v / CALLS_50))


cs = [txt(180, 26, "work for 50 stairs, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 60, "plain recursion", 13, MUT, anchor="start", cls="fade", d=cs_plain - 0.3),
      f'<rect class="grow" style="--d:{cs_plain:.2f}s" x="16" y="68" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 112, f"{CALLS_50:,} calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_plain + 0.9),
      txt(16, 144, "the loop", 13, MUT, anchor="start", cls="fade", d=cs_loop - 0.3),
      f'<rect class="grow" style="--d:{cs_loop:.2f}s" x="16" y="152" width="{bar_w(STEPS)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 170, f"{STEPS} steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_loop + 0.3),
      txt(16, 206, "memory kept", 13, MUT, anchor="start", cls="fade", d=cs_two - 0.3),
      g("pop", cs_two, cell(16, 214, 56, 30, "prev", "on", 13) + cell(80, 214, 56, 30, "cur", "hit", 13)),
      txt(150, 234, "just two numbers", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_two + 0.3),
      caption("1,000 stairs: only 999 steps", cs_thousand, y=280)]
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: stopping at the last stair ----------
C = card("The top is past the last stair")
ss_slip, ss_eight = at(C, "stopping at the last"), at(C, "returns eight")
ss_still, ss_unpaid, ss_more, ss_ten = at(C, "still standing"), at(C, "not paid"), at(C, "one more step"), at(C, "to reach ten")


def mini(y, upto, hot, state, t):
    out = []
    for i in range(N + 1):
        v = BEST[i] if i < upto else ""
        out.append(cell(colx(i) + 2, y, CHW, 28, v, "on" if i < upto else "panel", 15))
    out.append(cell(colx(hot) + 2, y, CHW, 28, BEST[hot], state, 15, "pop", t))
    return "".join(out)


ss = [panel(8, 8, 344, 124, CORAL), bold(22, 34, "range(2, len(cost))", 14, CORAL, anchor="start", code=True),
      mini(62, 6, 5, "bad", ss_slip)]
for i in range(N + 1):
    ss.append(txt(ccx(i), 54, "top" if i == N else str(i), 12, MUT, extra=' font-weight="600"'))
ss.append(g("pop", ss_eight, g("shake", ss_eight + 0.4, bold(ccx(5), 116, "8 ✗", 17, CORAL, code=True))))
ss.append(g("fade", ss_unpaid, arrow(ccx(5) + 22, 110, ccx(6) + 4, 110, CORAL, 2.4, 7)
            + txt(22, 115, "stair 5 still costs 2 to leave", 13, CORAL, anchor="start")))
ss.append(g("fade", ss_still, ring(colx(5) + 2, 62, CHW, 28, WHITE, 2)))
ss.append(g("fade", ss_more - 0.3, panel(8, 144, 344, 124, LIME) + bold(22, 170, "range(2, len(cost) + 1)", 14, LIME, anchor="start", code=True)
            + mini(198, 6, 5, "on", ss_more - 0.3)))
ss.append(cell(colx(6) + 2, 198, CHW, 28, 10, "hit", 15, "pop", ss_more + 0.4))
ss.append(g("fade", ss_more, arrow(ccx(5), 236, ccx(6) - 4, 236, LIME, 2.4, 7) + txt(ccx(5) - 8, 241, "8 + 2", 13, LIME, anchor="end", extra=' class="code"')))
ss.append(g("pop", ss_ten, bold(ccx(6), 254, "10 ✓", 17, LIME, code=True)))
ss.append(caption("The top is one past the end.", ss_ten + 0.4, y=286))
figs["StopShort"] = "\n".join(ss)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")

# the code on the card must match the tested file line for line
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
