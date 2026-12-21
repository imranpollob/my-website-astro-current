"""Generate the lc-counting-bits short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-counting-bits/figures.py src/components/shorts/figures/lc-counting-bits
Walk timings come from public/shorts/lc-counting-bits/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (count_bits, count_from_scratch, count_no_parens, peel_total, peel_trace,  # noqa: E402
                      table_trace)

OUT = sys.argv[1]
SLUG = "lc-counting-bits"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

N = 10
ANS = count_bits(N)
assert ANS == count_from_scratch(N) == [0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2]
ROWS = table_trace(N)
assert [r[4] for r in ROWS] == ANS[1:]
PEEL = peel_trace(10)
assert PEEL == [(10, 0, 0, 5), (5, 1, 1, 2), (2, 0, 1, 1), (1, 1, 2, 0)]
STEPS = [len(peel_trace(i)) for i in range(N + 1)]
assert STEPS == [0, 1, 2, 2, 3, 3, 3, 3, 4, 4, 4] and peel_total(N) == sum(STEPS) == 29
BIG = 100_000
PEEL_BIG = peel_total(BIG)
assert PEEL_BIG == 1_568_946 and count_bits(BIG) == count_from_scratch(BIG)
assert count_no_parens(3)[3] == 0 and count_bits(3)[3] == 2


def bstr(i):
    return format(i, "b")


# ---------- narration timings ----------
YAML_PATH = os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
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


# ---------- helpers (from the two-pointers, coin-change and climbing-stairs templates) ----------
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


def hop(x1, y1, x2, y2, lift, color, w=2.4, head=6, badge=None, u=0.5):
    """A curved arrow from (x1, y1) to (x2, y2), bowed up by `lift`."""
    cx, cy = (x1 + x2) / 2, min(y1, y2) - lift
    a = math.atan2(y2 - cy, x2 - cx)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<path d="M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def draw_hop(x1, y1, x2, y2, lift, color, d, w=2.2, head=6):
    """Like hop, but the curve draws itself at time d, and the arrowhead fades in as it ends."""
    cx, cy = (x1 + x2) / 2, min(y1, y2) - lift
    a = math.atan2(y2 - cy, x2 - cx)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<path class="draw" pathLength="1" style="--d:{d:.2f}s" d="M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path class="fade" style="--d:{d + 0.45:.2f}s" d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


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


# ---------- the row of counts: 0 to 10, eleven columns ----------
GX0, GW, GP = 10, 29, 31


def gx(i):
    return GX0 + GP * i


def gcx(i):
    return gx(i) + GW / 2


def gcell(i, v, y, h=28, state="on", cls="", d=None, fs=15):
    return cell(gx(i), y, GW, h, v, state, fs, cls, d)


def index_row(y, d=None, fs=13):
    body = "".join(txt(gcx(i), y, str(i), fs, MUT, extra=' font-weight="600"') for i in range(N + 1))
    return g("fade", d, body) if d is not None else body


def bit_cells(i, x_right, y, w=38, gap=4, h=38, last_lime=True, ghost=True, d=None, cls="", fs=18):
    """The binary form of i as cells, right-aligned to x_right. Returns (svg, x_left, x_cut_right, x_last_left).
    A one-bit number gets a ghost zero on its left, which is what is left after the cut."""
    b = bstr(i)
    cells = list(b)
    if ghost and len(cells) == 1:
        cells = ["0"] + cells
        ghosts = 1
    else:
        ghosts = 0
    n = len(cells)
    x_left = x_right - n * w - (n - 1) * gap
    out = []
    for k, ch in enumerate(cells):
        x = x_left + k * (w + gap)
        if k == n - 1 and last_lime:
            state = "hit"
        elif k < ghosts:
            state = "off"
        else:
            state = "on"
        out.append(cell(x, y, w, h, ch, state, fs))
    body = "".join(out)
    if cls:
        body = g(cls, d, body)
    return body, x_left, x_left + (n - 1) * (w + gap) - gap, x_left + (n - 1) * (w + gap)


figs = {}

# ---------- Cover: the bits of 0 to 10, and the counts ----------
CX0, CP = 42, 28


def ccx(i):
    return CX0 + CP * i


cv = [txt(180, 26, "0 to 10 in binary, one column each", 13, MUT), ]
for i in range(N + 1):
    cv.append(txt(ccx(i), 54, str(i), 13, LW, extra=' font-weight="600"'))
ROWY = {8: 80, 4: 102, 2: 124, 1: 146}
for pv, y in ROWY.items():
    cv.append(txt(14, y + 4, str(pv), 12, MUT))
for i in range(N + 1):
    dots = ""
    for pv, y in ROWY.items():
        on = bool(i & pv)
        dots += f'<circle cx="{ccx(i)}" cy="{y}" r="7" fill="{LIME if on else MID}"/>'
    cv.append(g("fade", 0.15 + 0.1 * i, dots))
cv.append(f'<line x1="26" y1="164" x2="344" y2="164" stroke="{MID}" stroke-width="2"/>')
for i in range(N + 1):
    cv.append(cell(ccx(i) - 12, 172, 24, 26, ANS[i], "hit" if ANS[i] == max(ANS) else "on", 14, "pop", 0.9 + 0.08 * i))
cv.append(txt(180, 224, "ones in each column: the answer for n = 10", 13, MUT, cls="fade", d=1.9))
cv.append(bold(180, 252, "[" + ",".join(str(a) for a in ANS) + "]", 16, LIME, cls="fade", d=2.0, code=True))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: a table of 0 to 10 ----------
C = card("Count the ones in every")
tq_write, tq_count = at(C, "write each"), at(C, "count its ones")
tq_zero, tq_one, tq_seven, tq_eight = at(C, "zero has none"), at(C, "one has one"), at(C, "seven has three"), at(C, "eight has one again")
tq_list = at(C, "the answer is the list")
RY0, RS = 44, 20
tq = [txt(100, 22, "number", 12, MUT, anchor="end", cls="fade", d=tq_write), txt(162, 22, "in binary", 12, MUT, cls="fade", d=tq_write),
      txt(248, 22, "ones", 12, MUT, cls="fade", d=tq_count)]
for i in range(N + 1):
    y = RY0 + RS * i
    b = bstr(i).rjust(4, "0")
    row = bold(100, y + 5, str(i), 16, LW, anchor="end", code=True)
    for k, ch in enumerate(b):
        pad = ch == "0" and k < 4 - len(bstr(i))
        col = MID if pad else (LIME if ch == "1" else LW)
        row += bold(128 + 18 * k, y + 5, ch, 16, col, code=True)
    tq.append(g("up", tq_write + 0.22 * i, row))
    tq.append(cell(234, y - 9, 28, 18, ANS[i], "hit" if i in (7, 8) else "on", 13, "pop", tq_count + 0.1 * i))
rings = [(0, tq_zero, tq_one - 0.05), (1, tq_one, tq_seven - 0.05), (7, tq_seven, tq_eight - 0.05), (8, tq_eight, tq_list - 0.05)]
for i, a, b in rings:
    y = RY0 + RS * i
    tq.append(flash(f'<rect x="64" y="{y - 12}" width="206" height="24" rx="7" fill="none" stroke="{LIME}" stroke-width="2.4"/>', a, b))
tq.append(g("fade", tq_list, bold(180, 284, "[" + ",".join(str(a) for a in ANS) + "]", 15, LIME, code=True)))
figs["TheQuestion"] = "\n".join(tq)

# ---------- The rules ----------
C = card("Up to a hundred thousand")
rule_t = [at(C, "the input n"), at(C, "each number needs"), at(C, "the built in"), at(C, "for n of zero")]
rules = [("n from 0 to 100,000", "up to 100,001 counts to return"),
         ("at most 17 bits each", "100,000 is 17 bits long"),
         ("no built-in bit counter", "we count the ones ourselves"),
         ("n = 0", "the answer is just [0]")]
assert BIG.bit_length() == 17 and count_bits(0) == [0]
rl = []
for k, ((a, b), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    col = CORAL if k == 2 else LW
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
                + bold(24, y + 25, a, 15, col, anchor="start", code=False)
                + bold(24, y + 47, "→ " + b, 14, LIME, anchor="start", code=False)))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: cut off the last bit ----------
C = card("What is left when")
cl_nine, cl_cut, cl_small, cl_ten, cl_each = (at(C, "take nine"), at(C, "cut off its"), at(C, "a smaller number"),
                                             at(C, "do the same to ten"), at(C, "what is left each"))
cl = []
EXS = [(9, 86, cl_nine, cl_cut, cl_small), (10, 196, cl_ten, cl_ten + 1.0, cl_each)]
for i, cy, t_show, t_cut, t_left in EXS:
    b = bstr(i)
    x0, W, GAP = 74, 36, 5
    cl.append(g("fade", t_show, bold(50, cy + 8, str(i), 26, LW, anchor="end", code=True) + txt(62, cy + 7, "=", 20, MUT)))
    for k, ch in enumerate(b):
        x = x0 + k * (W + GAP)
        last = k == len(b) - 1
        el = cell(x, cy - 18, W, 36, ch, "on", 18)
        if last:
            el = g("fade", t_show, cell(x, cy - 18, W, 36, ch, "on", 18)) + g("pop", t_cut, f'<rect x="{x - 3}" y="{cy - 21}" width="{W + 6}" height="42" rx="7" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
            el += g("fade", t_cut, txt(x + W / 2, cy + 40, "last bit", 12, CORAL))
        else:
            el = g("fade", t_show, el)
        cl.append(el)
    keep_w = 3 * (W + GAP) - GAP if i == 9 else 3 * (W + GAP) - GAP
    cl.append(g("fade", t_left, f'<rect x="{x0 - 3}" y="{cy - 21}" width="{keep_w + 6}" height="42" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
    cl.append(g("fade", t_left, bold(290, cy + 8, "= " + str(i >> 1), 24, LIME, anchor="middle", code=True)))
    cl.append(g("fade", t_left, txt(290, cy + 30, "left: " + bstr(i >> 1), 12, MUT)))
assert 9 >> 1 == 4 and bstr(4) == "100" and 10 >> 1 == 5 and bstr(5) == "101"
cl.append(caption("A smaller number is left.", cl_small, y=282))
figs["CutLast"] = "\n".join(cl)

# ---------- The obvious way: peel one number ----------
C = card("Count each number from scratch")
pl_take = at(C, "take ten")
pl_five, pl_two, pl_one, pl_zero = at(C, "five is left"), at(C, "two is left"), at(C, "one is left"), at(C, "zero is left")
row_t = [pl_take, pl_five, pl_two, pl_one, pl_zero]
cnt_t = [at(C, "the count stays zero"), at(C, "the count is one"), at(C, "its last bit is zero", 0, 2), at(C, "the count is two")]
PRY = [46, 96, 146, 196, 246]
pl = [txt(70 + 34 * 3 + 15, 18, "last bit", 12, LIME, cls="fade", d=pl_take)]
for k, (x, bit, ones, nxt) in enumerate(PEEL):
    cy = PRY[k]
    b = bstr(x)
    row = f'<circle cx="34" cy="{cy}" r="17" fill="{LW}"/>' + bold(34, cy + 6, str(x), 17, G, code=True)
    for j, ch in enumerate(b):
        last = j == len(b) - 1
        row += cell(70 + 34 * j, cy - 16, 30, 32, ch, "hit" if last else "on", 16)
    pl.append(g("up", row_t[k], row))
    pl.append(g("pop", cnt_t[k], f'<rect x="226" y="{cy - 17}" width="108" height="34" rx="9" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                + bold(280, cy + 6, f"count {ones}", 16, LIME, code=True)))
    if k < 4:
        pl.append(g("fade", row_t[k + 1] - 0.15, arrow(34, cy + 19, 34, cy + 31, MUT, 2, 5) + txt(52, cy + 29, "cut", 12, MUT, anchor="start")))
pl.append(g("up", row_t[4], f'<circle cx="34" cy="{PRY[4]}" r="17" fill="{MID}"/>' + bold(34, PRY[4] + 6, "0", 17, LW, code=True)
            + bold(70, PRY[4] + 6, "nothing left, stop", 15, CORAL, anchor="start")))
pl.append(caption("10 has 2 ones", end_of(C) + 0.1, y=286))
figs["Peel"] = "\n".join(pl)

# ---------- The cost: every number is counted alone ----------
C = card("Every number is counted alone")
rp_each, rp_29, rp_big, rp_ten, rp_five, rp_already = (at(C, "each number takes"), at(C, "twenty nine"), at(C, "one point six"),
                                                      at(C, "ten cut down"), at(C, "counted five from"), at(C, "but five was"))
BB, BS = 168, 24
rp = [swap_text(180, 22, ["", "29 passes for 0 to 10", f"100,000 numbers: {PEEL_BIG:,} passes"], [0.1, rp_29, rp_big], fs=15, fill=LW, final_fill=CORAL, code=False)]
for i in range(N + 1):
    h = max(STEPS[i], 0) * BS
    t = rp_each + 0.12 * i
    if h:
        rp.append(f'<rect class="grow" style="--d:{t:.2f}s" x="{gx(i)}" y="{BB - h}" width="{GW}" height="{h}" rx="3" fill="{LW}"/>')
        rp.append(bold(gcx(i), BB - h - 5, str(STEPS[i]), 13, LW, cls="fade", d=t + 0.25, code=True))
    else:
        rp.append(bold(gcx(i), BB - 5, "0", 13, LW, cls="fade", d=t + 0.25, code=True))
    rp.append(txt(gcx(i), BB + 17, str(i), 13, MUT, extra=' font-weight="600"', cls="fade", d=0.3))
rp.append(txt(180, BB + 36, "passes for each number", 12, MUT, cls="fade", d=rp_each))
rp.append(g("fade", rp_ten, hop(gcx(10) - 4, BB - STEPS[10] * BS - 22, gcx(5) + 4, BB - STEPS[5] * BS - 20, 26, CORAL, 2.6, 7)))
rp.append(flash(f'<rect x="{gx(5) - 3}" y="{BB - STEPS[5] * BS - 3}" width="{GW + 6}" height="{STEPS[5] * BS + 6}" rx="5" fill="none" stroke="{CORAL}" stroke-width="2.5"/>', rp_five))
rp.append(g("up", rp_ten, f'<rect x="14" y="206" width="332" height="78" rx="12" fill="{P}"/>'
            + bold(180, 230, "10 cuts down to 5", 15, LW, code=False)))
rp.append(g("fade", rp_five, bold(180, 252, "then 5 is counted from scratch", 14, CORAL, code=False)))
rp.append(g("fade", rp_already, bold(180, 274, "but 5 was already counted", 14, LIME, code=False)))
figs["Repeats"] = "\n".join(rp)

# ---------- The key idea: reuse the count of the cut number ----------
C = card("The cut number is already")
ru_nine, ru_cut, ru_add, ru_so = at(C, "count the ones in nine"), at(C, "cut off its last bit"), at(C, "add the last bit"), at(C, "so nine has")
ru_shift, ru_and, ru_view = at(C, "a right shift"), at(C, "a bitwise and"), at(C, "this is the bit view")
bits, xl, xcut, xlast = bit_cells(9, 262, 30, w=42, gap=5, h=38, d=ru_nine, cls="fade")
ru = [g("fade", ru_nine, bold(54, 58, "9", 28, LW, code=True) + txt(86, 56, "=", 22, MUT)), bits]
cut_x1, cut_x2 = xl, xcut
ru.append(g("fade", ru_cut, f'<rect x="{xl - 3}" y="27" width="{xcut - xl + 6}" height="44" rx="7" fill="none" stroke="{LW}" stroke-width="2.5"/>'))
cut_mid, last_mid = (xl + xcut) / 2, xlast + 21
ru.append(g("fade", ru_shift, bold(cut_mid, 94, "9 >> 1 = 4", 14, LW, code=True)))
ru.append(g("fade", ru_and, bold(last_mid + 26, 94, "9 & 1 = 1", 14, LIME, code=True)))
ru.append(g("fade", ru_cut, arrow(cut_mid - 40, 102, 80, 124, LW, 2.4, 6)))
ru.append(g("fade", ru_add, arrow(last_mid + 6, 102, 196, 124, LIME, 2.4, 6)))
# the sum: ones in 4, plus the last bit, equals ones in 9
bx_a, bx_b, bx_c = 62, 178, 294
ru.append(g("pop", ru_cut + 0.3, cell(bx_a - 24, 128, 48, 40, ANS[4], "on", 20) + txt(bx_a, 186, "ones in 4", 12, MUT)))
ru.append(g("pop", ru_add, txt(120, 154, "+", 20, MUT, extra=' font-weight="600"') + cell(bx_b - 24, 128, 48, 40, 1, "hit", 20) + txt(bx_b, 186, "last bit", 12, MUT)))
ru.append(g("pop", ru_so, txt(236, 154, "=", 20, MUT, extra=' font-weight="600"') + cell(bx_c - 24, 128, 48, 40, ANS[9], "hit", 20) + txt(bx_c, 186, "ones in 9", 12, MUT)))
ru.append(g("up", ru_view, f'<rect x="14" y="214" width="332" height="68" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 241, "Coding Patterns, Part 13", 15, LIME, code=False)
            + bold(180, 264, "bitwise XOR: numbers as columns of bits", 13, LW, code=False)))
assert ANS[4] == 1 and ANS[9] == 2 and 9 >> 1 == 4 and 9 & 1 == 1
figs["Reuse"] = "\n".join(ru)

# ---------- Why it works: every number looks back ----------
C = card("Every number looks back")
lb_split, lb_none, lb_small, lb_zero = at(C, "every bit is"), at(C, "so no one"), at(C, "the cut number is always"), at(C, "zero is the start")
CELLY = 214
lb = []
tb, txl, txcut, txlast = bit_cells(10, 240, 22, w=34, gap=4, h=34, d=0.2, cls="fade", fs=17)
lb.append(g("fade", 0.2, bold(54, 48, "10", 24, LW, anchor="end", code=True) + txt(70, 46, "=", 20, MUT)))
lb.append(tb)
lb.append(g("fade", lb_split, f'<rect x="{txl - 3}" y="19" width="{txcut - txl + 6}" height="40" rx="7" fill="none" stroke="{LW}" stroke-width="2.5"/>'
            + txt((txl + txcut) / 2, 78, "cut number", 12, LW)
            + f'<rect x="{txlast - 3}" y="19" width="40" height="40" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
            + txt(txlast + 17, 78, "last bit", 12, LIME)))
lb.append(g("pop", lb_none, bold(290, 48, "✓", 24, LIME, code=False)))
lb.append(g("fade", lb_none, txt(290, 70, "none missed", 12, MUT)))
lb.append(index_row(CELLY + 44, d=0.3))
for i in range(N + 1):
    lb.append(gcell(i, ANS[i], CELLY, 28, "on", "fade", 0.3))
for i in range(1, N + 1):
    h = i >> 1
    t = lb_small + 0.28 * (i - 1)
    x1 = gcx(i) + (-4 if i % 2 == 0 else 4) * 0
    x2 = gcx(h) + (-6 if i % 2 == 0 else 6)
    lift = 44 + 30 * ((i - h) - 1)
    lb.append(draw_hop(gcx(i), CELLY - 3, x2, CELLY - 3, lift, LIME if i % 2 else LW, t, 2.0, 5))
lb.append(g("pop", lb_zero, ring(gx(0), CELLY, GW, 28, LIME)))
lb.append(g("fade", lb_zero, txt(gcx(0) + 14, CELLY + 70, "start", 13, LIME, extra=' font-weight="600"')))
lb.append(caption("Counts only come from the left.", lb_zero + 0.6, y=292 - 2, color=LIME, fs=14))
figs["LookBack"] = "\n".join(lb)

# ---------- The walks ----------


def walk_fig(C, steps, prefilled, end_out=None, final_caption=None):
    """Fill the row of counts for the numbers in `steps`; cells for `prefilled` are already there."""
    ws = words_of(C)
    # for each step find its words: "<N> cuts", "has", "last", "so <v>"
    cuts = [j for j in range(len(ws)) if ws[j][0] == "cuts"]
    assert len(cuts) == len([s for s in steps if s > 0]), (len(cuts), steps)
    out = []
    out.append(index_row(18, d=0.2))
    for i in range(N + 1):
        if i in prefilled:
            out.append(gcell(i, ANS[i], 24, 28, "on", "fade", 0.2))
        else:
            out.append(gcell(i, "", 24, 28, "panel", "fade", 0.2))
    out.append(f'<rect class="fade" style="--d:0.2s" x="8" y="66" width="344" height="204" rx="14" fill="{P}"/>')
    ts = []
    ci = 0
    for i in steps:
        if i == 0:
            ts.append(None)
            continue
        j = cuts[ci]
        ci += 1
        # j is the word "cuts"; the number word is at j-1; "has" and "last" and "so" follow
        has = next(m for m in range(j, len(ws)) if ws[m][0] == "has")
        last = next(m for m in range(j, len(ws)) if ws[m][0] == "last")
        so = next(m for m in range(last, len(ws)) if ws[m][0] == "so")
        ts.append(dict(t_in=ws[j - 1][1], t_cut=ws[j][1], t_has=ws[has][1], t_last=ws[last][1], t_v=ws[so + 1][1] if so + 1 < len(ws) else ws[so][1], t_vs=ws[so][1]))
    real = [t for t in ts if t]
    if 0 in steps:
        t0 = at(C, "starts at zero")
        out.append(gcell(0, ANS[0], 24, 28, "on", "pop", t0))
        out.append(g("out", real[0]["t_in"] - 0.05, g("fade", 0.4, bold(180, 168, "zero has no ones", 17, LW, code=False)
                                                       + txt(180, 192, "so its count is 0", 14, MUT))))
    ridx = 0
    for k, i in enumerate(steps):
        if i == 0:
            continue
        s = ts[k]
        half, bit, aH, v = i >> 1, i & 1, ANS[i >> 1], ANS[i]
        nxt = real[ridx + 1]["t_in"] - 0.05 if ridx + 1 < len(real) else None
        ridx += 1
        body = []
        # the number in binary, right-aligned, with the last bit in lime
        bits_svg, xl_, xc_, xlast_ = bit_cells(i, 338, 98, w=38, gap=4, h=38, fs=18)
        body.append(g("fade", s["t_in"], bold(46, 126, str(i), 30, LW, code=True) + txt(80, 124, "=", 22, MUT) + bits_svg))
        # last bit label (above) and ring
        body.append(g("fade", s["t_last"], txt(xlast_ + 19, 90, "last bit", 12, LIME) + f'<rect x="{xlast_ - 3}" y="95" width="44" height="44" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
        # the cut number: ring on its cells, label, arrow to the cell already filled
        cut_mid = (xl_ + xc_) / 2
        body.append(g("fade", s["t_cut"], f'<rect x="{xl_ - 3}" y="95" width="{xc_ - xl_ + 6}" height="44" rx="7" fill="none" stroke="{LW}" stroke-width="2.5"/>'
                      + txt(cut_mid, 158, f"cut off: {half}", 13, LW)
                      + arrow(cut_mid, 93, gcx(half), 58, LW, 2.4, 6)
                      + ring(gx(half), 24, GW, 28, LW, 2.4)))
        # the cell being filled
        body.append(g("fade", s["t_in"], ring(gx(i), 24, GW, 28, LIME, 2.6)))
        # the sum
        parts = [(62, "ones in " + str(half), s["t_has"], cell(40, 194, 44, 38, aH, "on", 20)),
                 (176, "last bit", s["t_last"], txt(120, 220, "+", 22, MUT, extra=' font-weight="600"') + cell(154, 194, 44, 38, bit, "hit" if bit else "on", 20)),
                 (292, "ones in " + str(i), s["t_vs"], txt(236, 220, "=", 22, MUT, extra=' font-weight="600"') + cell(270, 194, 44, 38, v, "hit", 20))]
        for cx, lab, t, svg in parts:
            body.append(g("pop", t, svg + txt(cx, 252, lab, 12, MUT)))
        grp = "".join(body)
        if nxt is None:
            nxt = end_out
        out.append(g("out", nxt, grp) if nxt is not None else grp)
        out.append(gcell(i, v, 24, 28, "hit" if k == len(steps) - 1 else "on", "pop", s["t_v"]))
    if final_caption:
        out.append(final_caption)
    return "\n".join(out), real


C = card("Fill in the counts")
wa, real_a = walk_fig(C, [0, 1, 2, 3, 4, 5], prefilled=set())
figs["WalkStart"] = wa

C = card("Each count comes")
wb, real_b = walk_fig(C, [6, 7, 8, 9, 10], prefilled=set(range(6)), end_out=at(C, "that is the whole list") - 0.05,
                      final_caption=g("fade", at(C, "that is the whole list"), f'<rect x="8" y="66" width="344" height="204" rx="14" fill="{P}"/>'
                                      + txt(180, 124, "the whole list", 15, MUT) + bold(180, 166, "[0,1,1,2,1,2,2,3,1,2,2]", 18, LIME, code=True)
                                      + txt(180, 206, "one add for each number", 15, LW, extra=' font-weight="600"')))
figs["WalkEnd"] = wb
# the walks must show exactly what the tested trace says
for steps, real in [([1, 2, 3, 4, 5], real_a), ([6, 7, 8, 9, 10], real_b)]:
    assert len(real) == len(steps)
for (i, half, bit, aH, v) in ROWS:
    assert v == aH + bit and ANS[half] == aH and ANS[i] == v

# ---------- The code ----------
code_lines = source_lines("count_bits")
figs["Code"] = (code_window(code_lines, y0=14, fs=15, lh=32, hl=(3,)) + "\n"
                + caption("count_bits(10) returns", 2.2, y=240, color=MUT, fs=14) + "\n"
                + bold(180, 266, "[" + ",".join(str(a) for a in ANS) + "]", 16, LIME, cls="fade", d=2.4, code=True))

# ---------- The cost ----------
C = card("From over a million")
cs_plain, cs_loop, cs_add, cs_line = (at(C, "about one point six"), at(C, "the loop makes"), at(C, "each step is"), at(C, "that is linear"))


def bar_w(v):
    return max(3, round(328 * v / PEEL_BIG))


cs = [txt(180, 26, "work for n = 100,000, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 62, "counting each number alone", 13, MUT, anchor="start", cls="fade", d=cs_plain - 0.3),
      f'<rect class="grow" style="--d:{cs_plain:.2f}s" x="16" y="70" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 114, f"{PEEL_BIG:,} passes", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_plain + 0.9),
      txt(16, 146, "the loop", 13, MUT, anchor="start", cls="fade", d=cs_loop - 0.3),
      f'<rect class="grow" style="--d:{cs_loop:.2f}s" x="16" y="154" width="{bar_w(BIG)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(16 + bar_w(BIG) + 10, 172, f"{BIG:,} steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_loop + 0.3),
      txt(16, 208, "each step", 13, MUT, anchor="start", cls="fade", d=cs_add - 0.3),
      g("pop", cs_add, cell(16, 216, 150, 30, "one add", "hit", 14)),
      caption("The work grows in a straight line.", cs_line, y=282)]
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: parentheses ----------
C = card("Keep the parentheses")
pa_without, pa_adds, pa_three, pa_right, pa_wrap = (at(C, "without parentheses"), at(C, "so it adds"), at(C, "for three"),
                                                   at(C, "the right answer"), at(C, "always wrap"))
WRONG, RIGHT = "ans[i >> 1] + i & 1", "ans[i >> 1] + (i & 1)"
READ = "(ans[i >> 1] + i) & 1"
assert count_no_parens(5) != count_bits(5)
pa = [f'<rect class="fade" style="--d:0.2s" x="8" y="10" width="344" height="144" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>',
      txt(24, 34, "without parentheses", 13, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=pa_without),
      bold(24, 60, WRONG, 16, LW, anchor="start", cls="fade", d=pa_without, code=True),
      txt(24, 84, "Python reads it as", 12, MUT, anchor="start", cls="fade", d=pa_adds),
      bold(24, 106, READ, 16, CORAL, anchor="start", cls="fade", d=pa_adds, code=True),
      g("fade", pa_three, txt(24, 138, "i = 3", 13, MUT, anchor="start") + bold(78, 139, "(1 + 3) & 1 = 0", 15, CORAL, anchor="start", code=True)),
      g("shake", pa_three + 0.6, bold(330, 140, "✗", 20, CORAL, anchor="end", code=False)),
      f'<rect class="fade" style="--d:{pa_right:.2f}s" x="8" y="164" width="344" height="94" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>',
      txt(24, 188, "with parentheses", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=pa_right),
      bold(24, 216, RIGHT, 16, LW, anchor="start", cls="fade", d=pa_right + 0.2, code=True),
      g("fade", pa_right + 0.5, txt(24, 242, "i = 3", 13, MUT, anchor="start") + bold(78, 243, "1 + (3 & 1) = 2", 15, LIME, anchor="start", code=True)),
      g("pop", pa_right + 0.8, bold(330, 243, "✓", 20, LIME, anchor="end", code=False)),
      caption("Wrap i & 1 in parentheses.", pa_wrap, y=284)]
figs["Parens"] = "\n".join(pa)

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
