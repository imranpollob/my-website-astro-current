"""Generate the lc-coin-change short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-coin-change/figures.py src/components/shorts/figures/lc-coin-change
Walk timings come from public/shorts/lc-coin-change/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (INF, coin_change, coin_change_greedy, coin_change_memo, coin_change_plain,  # noqa: E402
                      memo_order, plain_calls, table_trace)

OUT = sys.argv[1]
SLUG = "lc-coin-change"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

COINS, AMOUNT = [1, 4, 5], 8
DP, STEPS = table_trace(COINS, AMOUNT)
assert DP == [0, 1, 2, 3, 1, 1, 2, 3, 2]
assert coin_change(COINS, AMOUNT) == coin_change_memo(COINS, AMOUNT) == coin_change_plain(COINS, AMOUNT) == 2
assert coin_change_greedy(COINS, AMOUNT) == 4
CALLS = plain_calls(COINS, AMOUNT)
assert sum(CALLS) == 35 and CALLS[3] == 4 and CALLS[0] == 11
MEMO_ORDER, MEMO_CALLS, _, _ = memo_order(COINS, AMOUNT)
assert MEMO_ORDER == list(range(1, 9)) and MEMO_CALLS == 18
NO_COINS, NO_AMOUNT = [4, 5], 7
NO_DP, NO_STEPS = table_trace(NO_COINS, NO_AMOUNT)
assert coin_change(NO_COINS, NO_AMOUNT) == -1


def big_calls(n):
    calls = [1] * (n + 1)
    for a in range(1, n + 1):
        calls[a] = 1 + sum(calls[a - c] for c in COINS if c <= a)
    return calls[n]


CALLS_50 = big_calls(50)
assert CALLS_50 == 818_598_723


# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    return ws[-1][1]


# ---------- helpers (from the two-pointers and knapsack templates) ----------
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


def walk(inner, hops):
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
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


def arc(x1, x2, y, h, color=LIME, w=2.5, head=6):
    """An arc above a row from x1 to x2 (arrow at x2), peaking h px above y."""
    mx = (x1 + x2) / 2
    cy = y - 2 * h
    a = math.atan2(y - cy, x2 - mx)
    bx, by = x2 - head * math.cos(a), y - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<path d="M{x1:.1f} {y:.1f} Q{mx:.1f} {cy:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def coin(x, y, v, state="on", r=None, fs=None):
    r = r or {1: 13, 4: 17, 5: 19}.get(v, 16)
    fs = fs or (14 if r < 16 else 16)
    fill, ink, stroke = {"on": (LW, G, MUT), "hit": (LIME, G, G), "bad": (CORAL, INK, INK), "off": (MID, MUT, MID)}[state]
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="{r - 4}" fill="none" stroke="{stroke}" stroke-width="1" opacity=".5"/>'
            f'<text x="{x:g}" y="{y + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')


def coin_r(v):
    return {1: 13, 4: 17, 5: 19}.get(v, 16)


def readout_box(d=0.2, y=194, h=58):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="14" y="{y}" width="332" height="{h}" rx="12" fill="{P}"/>'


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
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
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


# ---------- the row of amounts 0..8 ----------
CW, CG, RH = 34, 4, 34
X0 = (360 - (9 * (CW + CG) - CG)) / 2


def colx(a, x0=X0):
    return x0 + a * (CW + CG)


def ccx(a, x0=X0):
    return colx(a, x0) + CW / 2


def show(v):
    return "∞" if v == INF else str(v)


def rcell(a, y, v, state="on", cls="", d=None, x0=X0):
    return cell(colx(a, x0), y, CW, RH, show(v), state, 16, cls, d)


def blank(a, y, x0=X0):
    return cell(colx(a, x0), y, CW, RH, "∞", "off", 16)


def index_row(y, n=9, x0=X0, d=None):
    body = "".join(txt(ccx(a, x0), y, str(a), 13, MUT, extra=' font-weight="600"') for a in range(n))
    return g("fade", d, body) if d is not None else body


ARC_H = {1: 12, 4: 28, 5: 40}


def read_arc(src, dst, c, y, color, x0=X0, badge=True):
    h = ARC_H[c]
    out = arc(ccx(src, x0) + 3, ccx(dst, x0) - 3, y, h, color, 2.4)
    if badge:
        mx = (ccx(src, x0) + ccx(dst, x0)) / 2
        state = "hit" if color == LIME else "bad" if color == CORAL else "off"
        out += coin(mx, y - h - 1, c, state, r=9, fs=12)
    return out


figs = {}

# ---------- Cover ----------
figs["Cover"] = "\n".join([
    txt(180, 30, "coins you can reuse", 13, MUT),
    coin(132, 64, 1), coin(176, 64, 4), coin(224, 64, 5),
    f'<rect x="96" y="104" width="168" height="44" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>',
    bold(180, 133, "pay exactly 8", 18, LW),
    coin(140, 196, 4, "hit", r=26, fs=20), coin(220, 196, 4, "hit", r=26, fs=20),
    bold(180, 202, "+", 18, LW),
    caption("Fewest coins: 2", 0.3, y=262, fs=18),
])

# ---------- The problem: three ways to pay eight ----------
C = card("Pay exactly eight")
t1, t1n = at(C, "eight ones work"), at(C, "eight coins")
t2, t2n = at(C, "a five and"), at(C, "take four")
t3, t3n = at(C, "four plus four"), at(C, "just two")


def coin_line(vals, x, y, state="on", d0=0.0, dt=0.12, cls="pop"):
    out = []
    for k, v in enumerate(vals):
        r = coin_r(v)
        x += r
        out.append(g(cls, d0 + dt * k, coin(x, y, v, state)))
        x += r + 5
    return out, x


qs = [txt(16, 34, "coins", 13, MUT, anchor="start", cls="fade", d=0.1)]
qs += [g("pop", 0.2 + 0.1 * k, coin(x, 30, v)) for k, (x, v) in enumerate([(70, 1), (104, 4), (144, 5)])]
qs.append(txt(172, 34, "as many as you like", 13, MUT, anchor="start", cls="fade", d=0.4))
qs.append(g("pop", 0.6, f'<rect x="96" y="54" width="168" height="34" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 77, "pay exactly 8", 16, LW)))
rows = [([1] * 8, 126, t1, t1n, "8 coins", LW), ([5, 1, 1, 1], 180, t2, t2n, "4 coins", LW), ([4, 4], 234, t3, t3n, "2 coins", LIME)]
for vals, y, t, tn, label, col in rows:
    els, _ = coin_line(vals, 14, y, "hit" if col == LIME else "on", t, 0.08)
    qs += els
    qs.append(bold(346, y + 5, label, 15, col, anchor="end", cls="fade", d=tn))
qs.append(g("pop", t3n, ring(10, 212, 336, 44, LIME)))
figs["TheQuestion"] = "\n".join(qs)

# ---------- The problem: no way with fours and fives ----------
C = card("Some amounts cannot")
NW, NX0 = 30, 12
reach = {a: s for a, s in [(0, "0"), (4, "4"), (5, "5"), (8, "4+4"), (9, "4+5")]}
assert [a for a in range(10) if coin_change(NO_COINS, a) != -1] == sorted(reach)
tn = {4: at(C, "four five eight", 0), 5: at(C, "four five eight", 1), 8: at(C, "four five eight", 2),
      9: at(C, "and nine", 1), 7: at(C, "makes seven", 1), 0: at(C, "an amount of zero")}
t_m1 = at(C, "minus one")
nw = [txt(16, 34, "coins", 13, MUT, anchor="start", cls="fade", d=0.1),
      g("pop", 0.2, coin(76, 30, 4)), g("pop", 0.3, coin(116, 30, 5)),
      txt(142, 34, "only fours and fives", 13, MUT, anchor="start", cls="fade", d=0.4)]
NY = 84
for a in range(10):
    nw.append(cell(NX0 + a * (NW + 4), NY, NW, 36, a, "panel", 15))
for a, s in reach.items():
    nw.append(cell(NX0 + a * (NW + 4), NY, NW, 36, a, "hit", 15, "pop", tn[a]))
    nw.append(txt(NX0 + a * (NW + 4) + NW / 2, NY + 56, s, 13, LIME, extra=' font-weight="600"', cls="fade", d=tn[a] + 0.1))
nw.append(g("pop", tn[7], g("shake", tn[7] + 0.3, cell(NX0 + 7 * (NW + 4), NY, NW, 36, 7, "bad", 15))))
nw.append(txt(NX0 + 7 * (NW + 4) + NW / 2, NY + 56, "✗", 15, CORAL, extra=' font-weight="600"', cls="fade", d=tn[7]))
nw.append(txt(NX0, NY - 10, "amount", 13, MUT, anchor="start", cls="fade", d=0.4))
nw.append(readout_box(0.5, y=172, h=78))
nw.append(bold(180, 202, "7: no mix works, so return -1", 15, CORAL, cls="fade", d=t_m1, code=False))
nw.append(bold(180, 232, "0: zero coins, so return 0", 15, LIME, cls="fade", d=tn[0], code=False))
figs["NoWay"] = "\n".join(nw)

# ---------- The rules ----------
C = card("Up to twelve coin")
rule_t = [at(C, "any number of times"), at(C, "over two billion"), at(C, "at most ten thousand"), end_of(C) + 0.3]
rules = [("1 to 12 coin types", "use each one any number of times"),
         ("a coin can be 2,147,483,647", "bigger than the amount? skip it"),
         ("amount from 0 to 10,000", "an answer can need 10,000 coins"),
         ("no mix makes the amount", "return -1")]
rl = []
for k, ((a, b), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
                + bold(24, y + 25, a, 15, LW, anchor="start", code=False)
                + bold(24, y + 47, "→ " + b, 14, LIME, anchor="start", code=False)))
figs["Rules"] = "\n".join(rl)

# ---------- The obvious way: biggest coin first ----------
C = card("Grabbing the biggest")
tg5 = at(C, "a five")
tg1 = [at(C, "one one and one", 0), at(C, "one one and one", 1), at(C, "one one and one", 3)]
tg4c, tgpp, tg2, tbest = at(C, "four coins"), at(C, "four plus four"), at(C, "only two"), at(C, "not always best")
gr = [bold(16, 34, "biggest coin first", 14, CORAL, anchor="start", cls="fade", d=0.2, code=False),
      f'<rect class="fade" style="--d:.3s" x="236" y="18" width="110" height="68" rx="12" fill="{P}"/>',
      txt(291, 40, "left to pay", 13, MUT, cls="fade", d=0.3),
      swap_text(291, 74, ["8", "3", "2", "1", "0"], [0.4, tg5 + 0.2] + [t + 0.2 for t in tg1], fs=26, fill=LW, final_fill=LIME)]
x = 14
for k, (v, t) in enumerate(zip([5, 1, 1, 1], [tg5] + tg1)):
    r = coin_r(v)
    x += r
    gr.append(g("pop", t, coin(x, 70, v, "on")))
    x += r + 6
gr.append(bold(16, 118, "4 coins", 16, CORAL, anchor="start", cls="fade", d=tg4c, code=False))
gr.append(f'<line class="fade" style="--d:{tgpp - 0.2:.2f}s" x1="14" y1="140" x2="346" y2="140" stroke="{MID}" stroke-width="2"/>')
gr.append(bold(16, 172, "better", 14, LIME, anchor="start", cls="fade", d=tgpp, code=False))
gr.append(g("pop", tgpp + 0.1, coin(36, 206, 4, "hit")))
gr.append(g("pop", tgpp + 0.3, coin(80, 206, 4, "hit")))
gr.append(bold(112, 212, "4 + 4 = 8", 16, LW, anchor="start", cls="fade", d=tgpp + 0.4, code=True))
gr.append(bold(346, 212, "2 coins", 16, LIME, anchor="end", cls="fade", d=tg2))
gr.append(caption("Biggest first is not always best.", tbest, y=274, color=CORAL))
figs["Greedy"] = "\n".join(gr)

# ---------- Think first: the last coin ----------
C = card("What was the last coin")
tl_last = at(C, "one last coin")
tl_c = [at(C, "a one"), at(C, "a four"), at(C, "a five")]
tl_b = [at(C, "seven four or three", 0), at(C, "seven four or three", 1), at(C, "seven four or three", 3)]
tl_q = at(C, "same question")
lc = [g("pop", 0.3, f'<rect x="140" y="14" width="80" height="48" rx="12" fill="{LW}"/>' + bold(180, 46, "8", 24, G, code=True)),
      txt(232, 44, "paid in full", 13, MUT, anchor="start", cls="fade", d=0.5)]
kids = [(60, 7, 1), (180, 4, 4), (300, 3, 5)]
for k, (x, a, c) in enumerate(kids):
    lc.append(g("fade", tl_last, arrow(180 + (x - 180) * 0.22, 64, x + (180 - x) * 0.12, 156, LW, 2.5, 7)))
    mx, my = (180 + x) / 2 + (x - 180) * 0.05, 108
    lc.append(g("pop", tl_c[k], coin(mx, my, c, "hit")))
    lc.append(g("up", tl_b[k], f'<rect x="{x - 40}" y="164" width="80" height="48" rx="12" fill="{P}" stroke="{LW}" stroke-width="2"/>'
                + bold(x, 196, str(a), 22, LW, code=True)))
    lc.append(bold(x, 236, "fewest?", 14, LIME, cls="fade", d=tl_q + 0.15 * k, code=False))
lc.append(txt(352, 112, "last coin", 13, MUT, anchor="end", cls="fade", d=tl_c[0]))
lc.append(caption("The same question, just smaller.", tl_q + 0.6, y=278))
figs["LastCoin"] = "\n".join(lc)

# ---------- The obvious way: plain recursion ----------
C = card("Try every last coin")
tp_try, tp_solve = at(C, "try each coin"), at(C, "seven four and three")
tp_keep, tp_plus = at(C, "keep the smallest"), at(C, "plus one")
tp_zero, tp_noway = at(C, "zero needs no"), at(C, "no way")
pr = [g("pop", 0.3, f'<circle cx="180" cy="32" r="20" fill="{LW}"/>' + bold(180, 39, "8", 20, G, code=True))]
for k, (x, a, c) in enumerate(kids):
    pr.append(g("fade", tp_try + 0.2 * k, arrow(180 + (x - 180) * 0.15, 52, x + (180 - x) * 0.1, 96, LW, 2.2, 6)))
    pr.append(g("pop", tp_try + 0.2 * k, coin((180 + x) / 2 + (x - 180) * 0.08, 72, c, "on", r=10, fs=12)))
    pr.append(g("pop", tp_try + 0.2 * k + 0.1, f'<circle cx="{x}" cy="114" r="17" fill="{LW}"/>' + bold(x, 120, str(a), 17, G, code=True)))
    fan = "".join(f'<line x1="{x}" y1="132" x2="{x + dx}" y2="152" stroke="{MUT}" stroke-width="1.6" stroke-dasharray="3 3"/>' for dx in (-18, 0, 18))
    pr.append(g("fade", tp_solve + 0.25 * k, fan))
    val = DP[a]
    pr.append(bold(x, 174, f"{val} coin" + ("s" if val > 1 else ""), 15, LIME if a == 4 else LW, cls="fade", d=tp_solve + 0.25 * k + 0.4, code=False))
pr.append(g("pop", tp_keep, f'<circle cx="180" cy="114" r="22" fill="none" stroke="{LIME}" stroke-width="3"/>'))
pr.append(readout_box(0.4, y=192, h=64))
pr.append(swap_text(180, 218, ["", "fewest(8) = 1 + min(3, 1, 3)", "fewest(8) = 1 + 1 = 2"], [0.4, tp_keep, tp_plus], fs=15, final_fill=LIME))
pr.append(swap_text(180, 244, ["", "fewest(0) = 0", "fewest(0) = 0, no coin fits: no way"], [0.4, tp_zero, tp_noway], fs=14, fill=MUT))
figs["PlainRecursion"] = "\n".join(pr)

# ---------- The cost: the call tree ----------
C = card("The same amounts are solved")
tc_l1 = at(C, "eight asks for")
tc_l2a, tc_l2b = at(C, "seven asks for"), at(C, "and so does four")
tc_three, tc_zero = at(C, "three is solved"), at(C, "zero eleven times")
tc_35, tc_50 = at(C, "thirty five calls"), at(C, "for fifty")
NODES = [(8, 180, 30, None), (7, 75, 82, 0), (4, 197, 82, 0), (3, 290, 82, 0),
         (6, 30, 134, 1), (3, 75, 134, 1), (2, 120, 134, 1), (3, 175, 134, 2), (0, 220, 134, 2), (2, 290, 134, 3)]
# check the drawn tree is the real top of the call tree
for i, (a, x, y, par) in enumerate(NODES):
    kids_ = [j for j, n in enumerate(NODES) if n[3] == i]
    if kids_:
        assert [NODES[j][0] for j in kids_] == [a - c for c in COINS if c <= a], (a, kids_)
appear = {0: 0.3, 1: tc_l1 + 0.6, 2: tc_l1 + 0.9, 3: tc_l1 + 1.2, 4: tc_l2a, 5: tc_l2a + 0.3, 6: tc_l2a + 0.6,
          7: tc_l2b, 8: tc_l2b + 0.3, 9: tc_l2b + 0.6}
TRR = 14
ctr = []
for i, (a, x, y, par) in enumerate(NODES):
    if par is not None:
        px, py = NODES[par][1], NODES[par][2]
        ang = math.atan2(y - py, x - px)
        ctr.append(g("fade", appear[i], f'<line x1="{px + TRR * math.cos(ang):.1f}" y1="{py + TRR * math.sin(ang):.1f}" '
                                       f'x2="{x - TRR * math.cos(ang):.1f}" y2="{y - TRR * math.sin(ang):.1f}" stroke="{MUT}" stroke-width="1.6"/>'))
    ctr.append(g("pop", appear[i], f'<circle cx="{x}" cy="{y}" r="{TRR}" fill="{LW}"/>' + bold(x, y + 5, str(a), 14, G, code=True)))
    if y == 134 and a > 0:
        ctr.append(g("fade", appear[i] + 0.2, "".join(f'<line x1="{x}" y1="150" x2="{x + dx}" y2="160" stroke="{MUT}" stroke-width="1.4" stroke-dasharray="2 3"/>' for dx in (-7, 0, 7))))
    if a == 3:
        ctr.append(g("pop", max(appear[i], tc_l2b + 0.6) + 0.3, f'<circle cx="{x}" cy="{y}" r="{TRR + 4}" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
# tally: how often each amount is solved
BX, BS, BB = 30, 37, 244
ctr.append(txt(344, 196, "times each amount is solved", 13, MUT, anchor="end", cls="fade", d=tc_three))
for a in range(9):
    h = CALLS[a] * 5
    col = CORAL if a in (0, 3) else MUT
    ctr.append(f'<rect class="grow" style="--d:{tc_three + 0.05 * a:.2f}s" x="{BX + a * BS - 11}" y="{BB - h}" width="22" height="{h}" rx="3" fill="{col}"/>')
    ctr.append(bold(BX + a * BS, BB - h - 5, str(CALLS[a]), 13, CORAL if a in (0, 3) else LW, cls="fade", d=(tc_zero if a == 0 else tc_three) + 0.3, code=True))
    ctr.append(txt(BX + a * BS, BB + 15, str(a), 13, MUT, extra=' font-weight="600"', cls="fade", d=tc_three))
ctr.append(swap_text(180, 286, ["35 calls for amount 8", "amount 50: 818,598,723 calls"], [tc_35, tc_50], fs=15, fill=LW, final_fill=CORAL, code=False))
assert sum(CALLS) == 35
figs["CallTree"] = "\n".join(ctr)

# ---------- The key idea: save each amount ----------
C = card("Solve each amount once")
ts_save, ts_look = at(C, "save each answer"), at(C, "look it up")
ts_knap, ts_dp = at(C, "this is the knapsack"), at(C, "and dynamic programming")
ts_bag, ts_item = at(C, "the amount is the bag"), at(C, "each coin is an item")
sv = [txt(84, 24, "fewest(3) is asked", 13, MUT, cls="fade", d=0.2)]
for k in range(3):
    y = 36 + k * 44
    col = LW if k == 0 else LIME
    sv.append(g("up", 0.3 + 0.15 * k, f'<rect x="14" y="{y}" width="140" height="34" rx="9" fill="{P}" stroke="{col}" stroke-width="2"/>'
                + bold(84, y + 22, "fewest(3)", 15, col, code=True)))
sv.append(g("up", 0.6, f'<rect x="232" y="40" width="114" height="108" rx="10" fill="{LW}"/>' + bold(289, 64, "saved", 15, G)
            + f'<line x1="246" y1="74" x2="332" y2="74" stroke="{MUT}" stroke-width="1.5"/>'))
sv.append(bold(289, 108, "3 → 3", 17, G, cls="pop", d=ts_save + 0.5, code=True))
sv.append(g("fade", ts_save, arrow(158, 53, 228, 96, LW)))
sv.append(txt(196, 62, "solve", 13, LW, cls="fade", d=ts_save))
for k in (1, 2):
    y = 36 + k * 44 + 17
    sv.append(g("fade", ts_look + 0.3 * (k - 1), arrow(228, 108 + 8 * k, 160, y, LIME)))
sv.append(txt(196, 152, "look up", 13, LIME, extra=' font-weight="600"', cls="fade", d=ts_look))
sv.append(g("up", ts_knap, f'<rect x="8" y="178" width="344" height="80" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(24, 200, "knapsack, Part 20", 14, LIME, anchor="start", code=False)))
sv.append(bold(336, 200, "dynamic programming, 24", 13, MUT, anchor="end", cls="fade", d=ts_dp, code=False))
sv.append(bold(24, 224, "the bag: the amount, 8", 14, LW, anchor="start", cls="fade", d=ts_bag, code=False))
sv.append(bold(24, 246, "the items: coins 1, 4, 5, reusable", 14, LW, anchor="start", cls="fade", d=ts_item, code=False))
sv.append(caption("Solve once. Look it up after.", ts_item + 1.0, y=284))
figs["SaveIt"] = "\n".join(sv)

# ---------- The walk: the memo fills small to big ----------
C = card("The memo fills")
MEMO_LOOKUPS = memo_order(COINS, AMOUNT)[3]
assert MEMO_LOOKUPS[1:4] == [(4, 0), (5, 1), (5, 0)]
tm_down, tm_zero = at(C, "eight calls seven"), at(C, "down to zero", 2)
tm_s = {1: at(C, "one is saved"), 2: at(C, "then two"), 3: at(C, "then three")}
tm_four, tm_memo = at(C, "four gets three"), at(C, "from the memo")
tm_five, tm_five_s = at(C, "five finds"), at(C, "already saved")
tm_once, tm_18 = at(C, "each amount is saved once"), at(C, "eighteen calls")
tm_s[4] = tm_memo + 0.4
tm_s[5] = tm_five_s
for a in range(6, 9):
    tm_s[a] = tm_once + (tm_18 - tm_once) * (a - 5) / 3.4
node_t = {a: tm_down + (tm_zero - tm_down) * (8 - a) / 8 for a in range(9)}
MY_N, MY_R = 62, 130
mw = [txt(16, 24, "each call waits on the next", 13, MUT, anchor="start", cls="fade", d=0.2),
      txt(colx(8) + CW, MY_R - 10, "memo", 13, MUT, anchor="end", cls="fade", d=0.3)]
for a in range(8, -1, -1):
    x = ccx(a)
    if a < 8:
        mw.append(g("fade", node_t[a], arrow(ccx(a + 1) - 15, MY_N, x + 15, MY_N, MUT, 2, 5)))
    node = f'<circle cx="{x:g}" cy="{MY_N}" r="14" fill="{LW}"/>' + bold(x, MY_N + 5, str(a), 14, G, code=True)
    el = g("pop", node_t[a], node)
    done_t = tm_s[a] if a else node_t[0] + 0.6
    mw.append(g("out", done_t, el))
    mw.append(g("fade", done_t, f'<circle cx="{x:g}" cy="{MY_N}" r="14" fill="{MID}"/>' + bold(x, MY_N + 5, str(a), 14, MUT, code=True)))
for a in range(9):
    mw.append(cell(colx(a), MY_R, CW, RH, "", "panel", 16))
mw.append(rcell(0, MY_R, 0, "on", "fade", 0.3))
for a in range(1, 9):
    mw.append(rcell(a, MY_R, DP[a], "hit" if a == 8 else "on", "pop", tm_s[a]))
# four: three comes back from its own call (white), zero from the memo (lime)
mw.append(flash(read_arc(3, 4, 1, MY_R - 2, LW) + read_arc(0, 4, 4, MY_R - 2, LIME), tm_four, tm_five - 0.1))
# five: one and zero both from the memo
mw.append(flash(read_arc(1, 5, 4, MY_R - 2, LIME) + read_arc(0, 5, 5, MY_R - 2, LIME), tm_five, tm_once - 0.1))
mw.append(index_row(MY_R + RH + 16, d=0.3))
mw.append(readout_box(0.4, y=196, h=60))
mw.append(swap_text(180, 222, ["", "going down: 8, 7, 6, ... 0", "coming back up: save 1, 2, 3", "4: 3 came back, 0 from the memo",
                               "5: 1 and 0 from the memo", "each amount saved once"],
                    [0.4, tm_down, tm_s[1] - 0.3, tm_four, tm_five, tm_once], fs=14))
mw.append(swap_text(180, 244, ["", f"{MEMO_CALLS} calls instead of {sum(CALLS)}"], [0.4, tm_18], fs=14, fill=LIME))
mw.append(caption("The memo fills from small to big.", tm_18 + 1.0, y=284))
figs["MemoWalk"] = "\n".join(mw)

# ---------- The cost: too deep ----------
C = card("Fast, but the calls")
td_once, td_mul = at(C, "each amount is solved once"), at(C, "ten thousand times twelve")
td_wait, td_deep, td_crash = at(C, "eight waits on"), at(C, "too deep"), at(C, "it crashes")
td = [bold(16, 40, "each amount solved once", 14, LW, anchor="start", cls="fade", d=td_once, code=False),
      bold(16, 66, "10,000 × 12 coins", 15, LW, anchor="start", cls="fade", d=td_mul, code=True),
      bold(16, 92, "= 120,000 steps ✓", 15, LIME, anchor="start", cls="fade", d=td_mul + 0.5, code=True)]
FRAMES = 11
LIMIT_Y = 125
labels = ["fewest(10000)", "fewest(9999)", "fewest(9998)", "fewest(9997)"] + ["⋮"] * (FRAMES - 4)
for k in range(FRAMES):
    y = 250 - 16 - k * 18
    over = y < LIMIT_Y
    fill, ink = (CORAL, INK) if over else (LW, G)
    t = td_wait + (td_deep - td_wait) * k / FRAMES
    body = f'<rect x="200" y="{y}" width="144" height="16" rx="3" fill="{fill}"/>' + txt(272, y + 12.5, labels[k], 12 if labels[k] != "⋮" else 13, ink, extra=' font-weight="600" class="code"')
    td.append(g("up", t, body))
td.append(g("fade", td_deep, f'<line x1="186" y1="{LIMIT_Y}" x2="352" y2="{LIMIT_Y}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="6 4"/>'))
td.append(bold(182, LIMIT_Y + 5, "Python's limit", 13, CORAL, anchor="end", cls="fade", d=td_deep, code=False))
td.append(txt(16, 160, "with a coin of 1,", 13, MUT, anchor="start", cls="fade", d=td_wait))
td.append(txt(16, 180, "each call waits", 13, MUT, anchor="start", cls="fade", d=td_wait))
td.append(txt(16, 200, "on the next", 13, MUT, anchor="start", cls="fade", d=td_wait))
td.append(g("pop", td_crash, g("shake", td_crash + 0.3, f'<rect x="60" y="258" width="240" height="32" rx="9" fill="{CORAL}"/>' + bold(180, 279, "RecursionError", 15, INK, code=True))))
figs["TooDeep"] = "\n".join(td)

# ---------- Bottom up: look back by each coin ----------
C = card("Fill the amounts from zero")
lb_cell = at(C, "to fill cell eight")
lb_r = {1: at(C, "seven four and three", 0), 4: at(C, "seven four and three", 1), 5: at(C, "seven four and three", 3)}
lb_add, lb_keep, lb_two = at(C, "add one coin"), at(C, "keep the smallest"), at(C, "that is two")
LY = 126
lb = [txt(180, 24, "one cell per amount: the fewest coins", 13, MUT, cls="fade", d=0.2)]
lb += [rcell(a, LY, DP[a], "on", "fade", 0.3 + 0.08 * a) for a in range(8)]
lb.append(cell(colx(8), LY, CW, RH, "?", "panel", 16))
lb.append(index_row(LY + RH + 16, d=0.3))
lb.append(g("pop", lb_cell, ring(colx(8), LY, CW, RH, LIME)))
reads8 = STEPS[7][1]
assert reads8 == [(1, 7, 4), (4, 4, 2), (5, 3, 4)]
lb.append(readout_box(0.4, y=196, h=70))
for k, (c, src, cand) in enumerate(reads8):
    col = LIME if c == 4 else MUT
    lb.append(g("fade", lb_r[c], read_arc(src, 8, c, LY - 2, col)))
    lb.append(g("pop", lb_r[c] + 0.1, ring(colx(src), LY, CW, RH, col, 2)))
    x = 70 + k * 110
    lb.append(txt(x, 218, f"coin {c}: cell {src}", 13, MUT, cls="fade", d=lb_r[c]))
    lb.append(bold(x, 244, f"{DP[src]} + 1 = {cand}", 15, LIME if c == 4 else LW, cls="fade", d=lb_add + 0.25 * k, code=True))
lb.append(g("pop", lb_keep, ring(70 + 110 - 50, 226, 100, 26, LIME)))
lb.append(rcell(8, LY, 2, "hit", "pop", lb_two))
lb.append(caption("Keep the smallest: 2 coins.", lb_two + 0.4, y=288))
figs["LookBack"] = "\n".join(lb)

# ---------- The walk: fill the row (main animation) ----------
C = card("Fill the row one cell")
w0 = at(C, "zero needs no")
hold = [at(C, "hold one two and three", 1), at(C, "hold one two and three", 2), at(C, "hold one two and three", 4)]
w4, w4v = at(C, "four reaches back"), at(C, "so one", 1)
w5, w6, w6v = at(C, "five does the same"), at(C, "six is five"), at(C, "so two", 1, 1)
w7, w7v = at(C, "seven is three"), at(C, "seven is three", 2)
w8, w8v = at(C, "eight reaches back"), at(C, "so two", 1, 2)
# each amount: (time the reads show, time the value lands)
first = at(C, "one two and three", 0, 1)
span = (hold[2] + 0.3 - first) / 3
sched = {k: (first + span * (k - 1), first + span * (k - 1) + span * 0.55) for k in (1, 2, 3)}
sched.update({
         4: (w4, w4v), 5: (w5, w5 + 0.9), 6: (w6, w6v), 7: (w7, w7v), 8: (w8, w8v)})
for a in range(1, 8):
    assert sched[a + 1][0] > sched[a][1] + 0.1, (a, sched[a], sched[a + 1])
TY = 116
tr = [txt(16, 24, "coins", 13, MUT, anchor="start", cls="fade", d=0.1)]
tr += [g("pop", 0.2 + 0.1 * k, coin(x, 20, v, r=12, fs=13)) for k, (x, v) in enumerate([(70, 1), (100, 4), (130, 5)])]
tr.append(txt(344, 24, "fewest coins per amount", 13, MUT, anchor="end", cls="fade", d=0.2))
tr += [blank(a, TY) for a in range(1, 9)]
tr.append(rcell(0, TY, 0, "on", "pop", w0))
tr.append(index_row(TY + RH + 16, d=0.2))
tr.append(txt(colx(0), TY + RH + 34, "amount", 13, MUT, anchor="start", cls="fade", d=0.2))
tr.append(readout_box(0.3, y=196, h=62))
lines1, lines2, times = [""], [""], [0.3]
for a, reads, win, v in STEPS:
    t_in, t_v = sched[a]
    t_out = sched[a + 1][0] - 0.05 if a < 8 else None
    body = ring(colx(a), TY, CW, RH, LW)
    for c, src, cand in reads:
        col = LIME if c == win else MUT
        body += read_arc(src, a, c, TY - 2, col)
    tr.append(flash(body, t_in, t_out))
    tr.append(rcell(a, TY, v, "hit" if a == 8 else "on", "pop", t_v))
    src = a - win
    lines1.append(f"{a} reads " + ", ".join(str(s) for _, s, _ in reads))
    lines2.append(f"from {src}: {DP[src]} + 1 = {v}")
    times.append(t_in)
tr.append(swap_text(180, 222, lines1, times, fs=14))
l2_vals, l2_times = [""], [0.3]
for a in range(1, 9):
    l2_vals += ["", lines2[a]]
    l2_times += [sched[a][0], sched[a][1]]
tr.append(swap_text(180, 246, l2_vals, l2_times, fs=14, fill=LIME))
tr.append(caption("Eight takes two coins.", w8v + 0.6, y=284))
TRACE_END = w8v
figs["Trace"] = "\n".join(tr)

# ---------- Why it works: reuse ----------
C = card("Reading to the left")
ru_84, ru_44 = at(C, "cell eight read"), at(C, "cell four already")
ru_pp, ru_knap = at(C, "so eight is four"), at(C, "in the knapsack short")
ru_rep, ru_unb = at(C, "coins can repeat"), at(C, "this is the unbounded")
UY = 96
ru = [rcell(a, UY, DP[a], "hit" if a in (0, 4, 8) else "on", "fade", 0.2) for a in range(9)]
ru.append(index_row(UY + RH + 16, d=0.2))
ru.append(g("fade", ru_84, read_arc(4, 8, 4, UY - 2, LIME)))
ru.append(g("fade", ru_44, read_arc(0, 4, 4, UY - 2, LIME)))
ru.append(bold(180, 26, "8 = 4 + 4: the four coin, twice", 15, LIME, cls="fade", d=ru_pp, code=False))
ru.append(g("up", ru_knap, f'<rect x="8" y="168" width="166" height="84" rx="10" fill="{P}"/>'
            + bold(91, 192, "knapsack, Part 20", 13, MUT, code=False)
            + bold(91, 216, "each item once", 14, LW, code=False)
            + bold(91, 238, "reuse was a bug ✗", 14, CORAL, code=False)))
ru.append(g("up", ru_rep, f'<rect x="186" y="168" width="166" height="84" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(269, 192, "coin change", 13, MUT, code=False)
            + bold(269, 216, "coins repeat", 14, LW, code=False)
            + bold(269, 238, "reuse is the point ✓", 14, LIME, code=False)))
ru.append(caption("The unbounded knapsack.", ru_unb, y=282))
figs["Reuse"] = "\n".join(ru)

# ---------- Edge case: infinity ----------
C = card("Amounts no mix reaches")
in_start, in_fours = at(C, "starts at infinity"), at(C, "with only fours")
in_seven, in_both = at(C, "cell seven looks"), at(C, "both are still")
in_stays, in_ret = at(C, "seven stays infinity"), at(C, "return minus one")
NX = (360 - (8 * (CW + CG) - CG)) / 2
IY = 116
assert NO_DP == [0, INF, INF, INF, 1, 1, INF, INF]
inf = [txt(16, 24, "coins", 13, MUT, anchor="start", cls="fade", d=0.1),
       g("pop", 0.2, coin(70, 20, 4, r=12, fs=13)), g("pop", 0.3, coin(100, 20, 5, r=12, fs=13)),
       txt(344, 24, "amount 7", 13, MUT, anchor="end", cls="fade", d=0.2)]
inf.append(rcell(0, IY, 0, "on", "fade", 0.3, x0=NX))
inf += [g("fade", in_start + 0.08 * a, rcell(a, IY, INF, "off", x0=NX)) for a in range(1, 8)]
inf.append(index_row(IY + RH + 16, n=8, x0=NX, d=0.2))
quick = {4: in_fours + 0.3, 5: in_fours + 0.9}
for a, t in quick.items():
    reads = NO_STEPS[a - 1][1]
    win = NO_STEPS[a - 1][2]
    body = "".join(read_arc(src, a, c, IY - 2, LIME if c == win else MUT, x0=NX) for c, src, _ in reads)
    inf.append(flash(body, t - 0.1, t + 0.5))
    inf.append(rcell(a, IY, NO_DP[a], "on", "pop", t + 0.2, x0=NX))
assert NO_STEPS[6] == (7, [(4, 3, INF), (5, 2, INF)], None, INF)
inf.append(g("fade", in_seven, read_arc(3, 7, 4, IY - 2, CORAL, x0=NX) + read_arc(2, 7, 5, IY - 2, CORAL, x0=NX)
             + ring(colx(7, NX), IY, CW, RH, LW)))
inf.append(g("pop", in_both, ring(colx(3, NX), IY, CW, RH, CORAL) + ring(colx(2, NX), IY, CW, RH, CORAL)))
inf.append(g("pop", in_stays, g("shake", in_stays + 0.3, rcell(7, IY, INF, "bad", x0=NX))))
inf.append(readout_box(0.3, y=196, h=56))
inf.append(swap_text(180, 222, ["", "∞ means: no way found yet", "4 and 5: one coin each", "7 reads 3 and 2: both ∞"],
                     [0.3, in_start, in_fours, in_seven], fs=14))
inf.append(swap_text(180, 244, ["", "∞ + 1 is still ∞"], [0.3, in_both], fs=14, fill=CORAL))
inf.append(g("pop", in_ret, f'<rect x="110" y="262" width="140" height="30" rx="9" fill="{CORAL}"/>' + bold(180, 282, "return -1", 15, INK, code=True)))
figs["Infinity"] = "\n".join(inf)

# ---------- The code ----------
code_lines = [(0, colour_line('INF = float("inf")'))] + source_lines("coin_change")
assert 'INF = float("inf")' in SRC
CODE_SHOWN.append('INF = float("inf")')
figs["Code"] = code_window(code_lines, y0=8, hl=(2, 6)) + "\n" + caption("coin_change([1, 4, 5], 8) returns 2", 2.2, y=284, color=MUT, fs=14)

# ---------- The cost ----------
C = card("From millions of calls")
cs_plain, cs_row, cs_lim = at(C, "plain recursion makes"), at(C, "the row needs"), at(C, "at the limits")
row50, lim = 50 * 3, 10_000 * 12


def bar_w(v):
    return max(3, round(328 * v / CALLS_50))


cs = [txt(180, 26, "work, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 62, "plain recursion, amount 50", 13, MUT, anchor="start", cls="fade", d=cs_plain),
      f'<rect class="grow" style="--d:{cs_plain + 0.1:.2f}s" x="16" y="70" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 114, f"{CALLS_50:,} calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_plain + 0.9),
      txt(16, 146, "the row, amount 50, 3 coins", 13, MUT, anchor="start", cls="fade", d=cs_row),
      f'<rect class="grow" style="--d:{cs_row + 0.1:.2f}s" x="16" y="154" width="{bar_w(row50)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 172, f"{row50} checks", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_row + 0.3),
      txt(16, 210, "the row at the limits: 10,000 × 12", 13, MUT, anchor="start", cls="fade", d=cs_lim),
      f'<rect class="grow" style="--d:{cs_lim + 0.1:.2f}s" x="16" y="218" width="{bar_w(lim)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 236, f"{lim:,} checks, no deep calls", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_lim + 0.3),
      caption("Tiny bars are drawn at least 3 px wide.", cs_lim + 1.5, y=278, color=MUT, fs=13)]
figs["Cost"] = "\n".join(cs)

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
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings", "; trace ends", round(TRACE_END, 2))
