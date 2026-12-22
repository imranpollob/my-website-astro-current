"""Generate the lc-distinct-subsequences short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-distinct-subsequences/figures.py src/components/shorts/figures/lc-distinct-subsequences [draft.yaml]
Walk timings come from public/shorts/lc-distinct-subsequences/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys
from itertools import combinations
from math import comb

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (count_calls, num_distinct, num_distinct_grid, num_distinct_memo, num_distinct_picks,  # noqa: E402
                      num_distinct_plain, num_distinct_wrong_way, one_row_steps, picks_of, plain_calls, table)

OUT = sys.argv[1]
SLUG = "lc-distinct-subsequences"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

S, T = "cocoon", "coo"
DP = table(S, T)
assert DP == [[1, 0, 0, 0], [1, 1, 0, 0], [1, 1, 1, 0], [1, 2, 1, 0], [1, 2, 3, 1], [1, 2, 5, 4], [1, 2, 5, 4]]
assert all(f(S, T) == 4 for f in (num_distinct_picks, num_distinct_plain, num_distinct_memo, num_distinct_grid, num_distinct))
WAYS = picks_of(S, T)
assert WAYS == [(0, 1, 3), (0, 1, 4), (0, 3, 4), (2, 3, 4)]
CALLS = plain_calls(S, T)
assert len(CALLS) == 24 and CALLS.count((3, 2)) == 2 and len(plain_calls("coc", "co")) == 6
BIG_S, BIG_T = "o" * 33, "o" * 16
BIG_WAYS, BIG_CALLS, BIG_STEPS = num_distinct(BIG_S, BIG_T), count_calls(BIG_S, BIG_T), 33 * 16
assert (BIG_WAYS, BIG_CALLS, BIG_STEPS) == (1_166_803_110, 4_407_922_859, 528) and BIG_WAYS < 2 ** 31
assert len(str(comb(1000, 500))) == 300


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



def box(x, y, w, h, fill=P, stroke=None, sw=2, rx=10):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def line(x1, y1, x2, y2, color=MUT, w=1.6, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"{d}/>'


figs = {}


def chip(x, y, w, h, s, fs=14, fill=P, stroke=LIME, ink=LIME, code=False):
    return box(x, y, w, h, fill, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code)


# ---------- words as rows of letter cells ----------
CW, CG, CH = 42, 6, 38                      # big letter cells for cocoon
WX = (360 - (6 * (CW + CG) - CG)) / 2       # 39


def wx(k):
    return WX + k * (CW + CG)


def wc(k):
    return wx(k) + CW / 2


def word(w, x, y, cw, gap, h, fs, states=None, default="on"):
    states = states or {}
    return "".join(cell(x + k * (cw + gap), y, cw, h, ch, states.get(k, default), fs) for k, ch in enumerate(w))


def kept(w, keep, x, y, cw=30, gap=3, h=26, fs=15):
    """A word with the kept letters lime and the deleted ones dim."""
    return word(w, x, y, cw, gap, h, fs, {k: "hit" for k in keep}, "off")


# ---------- Cover ----------
cv = [word(S, WX, 36, CW, CG, CH, 21)]
TX = [wx(1) + 24 + k * (CW + CG) for k in range(3)]
for src, dst in sorted({(p, j) for w in WAYS for j, p in enumerate(w)}):
    cv.append(line(wc(src), 78, TX[dst] + CW / 2, 134, LIME, 2.2))
cv.append(word(T, TX[0], 138, CW, CG, CH, 21, default="hit"))
cv.append(box(92, 200, 176, 44, P, LIME, 2.5, 14) + bold(180, 230, "4 ways", 23, LW))
cv.append(caption("Delete letters, keep the order.", 0.4, y=276, fs=16))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: cross out letters ----------
C = card("Cross out letters")
c_c, c_o, c_n = at(C, "the second c"), at(C, "the third o"), at(C, "and the n")
c_left, c_never, c_one = at(C, "the letters left read"), at(C, "never move them"), at(C, "that is one way")
co = [g("fade", 0.2, word(S, WX, 36, CW, CG, CH, 21))]
for k, t in [(2, c_c), (4, c_o), (5, c_n)]:
    co.append(g("fade", t, cell(wx(k), 36, CW, CH, S[k], "off", 21)))
    co.append(f'<path class="draw" pathLength="1" style="--d:{t:.2f}s" d="M{wx(k) + 6} {36 + CH - 6} L{wx(k) + CW - 6} 42" stroke="{CORAL}" stroke-width="3.5" stroke-linecap="round" fill="none"/>')
KEEP = WAYS[0]
assert KEEP == (0, 1, 3)
tx0 = 180 - (3 * (CW + CG) - CG) / 2
for j, p in enumerate(KEEP):
    t = c_left + 0.45 * j + 0.5
    x = tx0 + j * (CW + CG)
    co.append(g("fade", t, line(wc(p), 78, x + CW / 2, 126, LIME, 2, "5 4")))
    co.append(f'<g class="fade" style="--d:{t:.2f}s"><g class="move" style="--d:{t:.2f}s;--dx:{wx(p) - x:g}px;--dy:-94px">{cell(x, 130, CW, CH, T[j], "hit", 21)}</g></g>')
co.append(g("fade", c_never, box(40, 192, 280, 40, P) + bold(180, 217, "delete ✓     move ✗", 16, LW)))
co.append(caption("1 way to make coo", c_one, y=272, fs=18))
figs["CrossOut"] = "\n".join(co)

# ---------- The problem: four ways ----------
C = card("Two ways differ")
f_t = [at(C, "keep the first c"), at(C, "or with the first and"), at(C, "or with the last two"), at(C, "or keep the second c")]
f_left, f_which, f_four = at(C, "the word left"), at(C, "which letters you kept"), at(C, "that is four ways")
fw = [bold(16, 26, "the word left:", 14, MUT, anchor="start", cls="fade", d=f_left),
      g("pop", f_left + 0.2, word(T, 118, 8, 26, 3, 26, 15, default="hit")),
      bold(344, 26, "always the same", 14, LW, anchor="end", cls="fade", d=f_left + 0.5)]
fw.append(bold(16, 58, "the letters kept: different each time", 14, LIME, anchor="start", cls="fade", d=f_which))
for k, (w, t) in enumerate(zip(WAYS, f_t)):
    y = 74 + k * 43
    fw.append(g("fade", 0.3 + 0.1 * k, word(S, 56, y, 38, 5, 34, 18, default="off")))
    fw.append(bold(30, y + 23, str(k + 1), 17, LIME, cls="pop", d=t, code=True))
    for j, p in enumerate(w):
        fw.append(g("pop", t + 0.3 + 0.35 * j, cell(56 + p * 43, y, 38, 34, S[p], "hit", 18)))
    fw.append(bold(334, y + 23, "✓", 18, LIME, cls="pop", d=t + 1.4))
fw.append(caption("4 ways to keep coo", f_four, y=276, fs=18))
figs["FourWays"] = "\n".join(fw)

# ---------- The rules ----------
C = card("Both words can have")
rt = [0.4, at(C, "capitals count"), at(C, "if the target is longer"), at(C, "the answer fits"), at(C, "thirty three o letters")]
rl = []
rules = [("up to 1,000 letters in each word", None, LW), ("o and O are different letters", None, LW),
         ("target longer than the word: 0 ways", None, LW), ("the answer fits in 32 bits", None, LW)]
for k, ((a, _, col), t) in enumerate(zip(rules, rt)):
    y = 10 + k * 40
    rl.append(g("up", t, box(8, y, 344, 33, P) + bold(24, y + 22, a, 15, col, anchor="start")))
t = rt[4]
rl.append(g("up", t, box(8, 172, 344, 112, P, CORAL)))
for k in range(33):
    x, y = 24 + (k % 17) * 18.6, 184 + (k // 17) * 19
    rl.append(f'<circle class="pop" style="--d:{t + 0.2 + 0.03 * k:.2f}s" cx="{x + 7:g}" cy="{y + 7}" r="5.5" fill="none" stroke="{LW}" stroke-width="2.6"/>')
t2, t3 = at(C, "with sixteen"), at(C, "over a billion")
rl.append(bold(180, 243, "33 letters, target of 16", 14, MUT, cls="fade", d=t2))
rl.append(bold(180, 270, f"{BIG_WAYS:,} ways", 19, CORAL, cls="pop", d=t3, code=True))
figs["TheRules"] = "\n".join(rl)

# ---------- Think first: drop the n ----------
C = card("Cocoon ends in n")
d_end, d_o, d_no, d_after, d_drop = at(C, "read the word"), at(C, "the target ends"), at(C, "cannot be its last"), at(C, "nothing in the target"), at(C, "just drop the n")
tx1 = wx(2)
dl = [txt(16, 22, "word", 13, MUT, anchor="start", cls="fade", d=0.2), txt(16, 128, "target", 13, MUT, anchor="start", cls="fade", d=0.2)]
dl.append(g("fade", 0.2, word(S[:5], WX, 32, CW, CG, CH, 21)))
dl.append(g("out", d_drop + 0.5, g("fade", 0.2, cell(wx(5), 32, CW, CH, "n", "on", 21))))
dl.append(g("fade", d_drop + 0.5, f'<rect x="{wx(5)}" y="32" width="{CW}" height="{CH}" rx="5" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="5 4"/>'))
dl.append(g("fade", 0.3, word(T, tx1, 138, CW, CG, CH, 21)))
dl.append(g("out", d_drop + 0.5, g("pop", d_end, ring(wx(5), 32, CW, CH, LIME))))
dl.append(g("pop", d_o, cell(tx1 + 2 * (CW + CG), 138, CW, CH, "o", "hit", 21)))
last_x = tx1 + 2 * (CW + CG) + CW / 2
dl.append(g("out", d_drop + 0.4, g("fade", d_no, line(wc(5), 78, last_x + 4, 132, CORAL, 3, "6 5")
                                   + f'<circle cx="{(wc(5) + last_x) / 2 + 2:g}" cy="105" r="13" fill="{CORAL}"/>' + bold((wc(5) + last_x) / 2 + 2, 111, "✗", 17, INK))))
dl.append(g("fade", d_after, f'<rect x="{tx1 + 3 * (CW + CG)}" y="138" width="{CW}" height="{CH}" rx="5" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>'
            + txt(tx1 + 3 * (CW + CG) + CW / 2, 162, "end", 13, MUT)))
dl.append(g("fade", d_drop + 0.6, box(14, 204, 332, 44, P)))
dl.append(bold(180, 232, "ways without the n = ?", 17, LW, cls="fade", d=d_drop + 0.7))
dl.append(caption("Does dropping it change the count?", d_drop + 1.2, y=280, fs=15))
figs["DropLast"] = "\n".join(dl)

# ---------- Think first: two piles ----------
C = card("Now the last letter")
p_w, p_t, p_look, p_use, p_skip, p_each = (at(C, "the word ends in o"), at(C, "so does the target"), at(C, "look at the four"),
                                           at(C, "three of them"), at(C, "one of them"), at(C, "could you count"))
S5 = S[:5]
tp = [g("fade", 0.2, word(S5, 62, 8, 30, 4, 28, 16)), g("fade", 0.2, word(T, 254, 8, 30, 4, 28, 16)), txt(241, 27, "→", 16, MUT, cls="fade", d=0.2)]
tp.append(g("pop", p_w, cell(62 + 4 * 34, 8, 30, 28, "o", "hit", 16)))
tp.append(g("pop", p_t, cell(254 + 2 * 34, 8, 30, 28, "o", "hit", 16)))
mw = 5 * 29 - 3    # width of one mini row
use = [w for w in WAYS if 4 in w]
skip = [w for w in WAYS if 4 not in w]
assert len(use) == 3 and len(skip) == 1
for k, w in enumerate(WAYS):
    if w in use:
        i = use.index(w)
        x, y, t = 20, 86 + i * 35, p_use + 0.25 * i
    else:
        x, y, t = 198, 86, p_use
    sx, sy = 180 - mw / 2, 60 + k * 35
    tp.append(f'<g class="move" style="--d:{t:.2f}s;--dx:{sx - x:g}px;--dy:{sy - y}px">{g("fade", p_look + 0.12 * k, kept(S5, w, x, y, 26, 3, 27, 15))}</g>')
tp.append(bold(20 + mw / 2, 70, "use the last o", 15, LIME, cls="fade", d=p_use + 0.5))
tp.append(bold(198 + mw / 2, 70, "skip it", 15, LW, cls="fade", d=p_skip + 0.4))
tp.append(g("fade", p_use + 0.5, line(180, 58, 180, 190, MID, 2, "5 4")))
tp.append(g("fade", p_use + 0.7, ring(20 + 4 * 29, 86, 26, 97, LIME, 2)))
tp.append(g("pop", p_each, box(20, 204, mw, 46, P, LIME) + bold(20 + mw / 2, 233, "count = ?", 17, LIME)
            + box(198, 204, mw, 46, P, LW) + bold(198 + mw / 2, 233, "count = ?", 17, LW)))
tp.append(caption("Each pile is its own question.", p_each + 0.5, y=282))
figs["TwoPiles"] = "\n".join(tp)

# ---------- The obvious way: every pick ----------
C = card("Pick any three letters")
e_pick, e_20, e_most, e_four, e_but, e_300 = (at(C, "so pick three"), at(C, "twenty picks"), at(C, "most of them"), at(C, "four of them"),
                                              at(C, "with a thousand"), at(C, "three hundred digits"))
PICKS = list(combinations(range(6), 3))
assert len(PICKS) == 20
ep = []
t0, t1 = 0.8, e_20 + 0.6
hits = 0
for k, p in enumerate(PICKS):
    x, y = 9 + (k % 5) * 69, 8 + (k // 5) * 51
    t = t0 + (t1 - t0) * k / 19
    s = "".join(S[q] for q in p)
    dots = lambda col: "".join(f'<rect x="{x + 6 + q * 9:g}" y="{y + 7}" width="7" height="9" rx="1.5" fill="{col if q in p else MID}"/>' for q in range(6))
    ep.append(g("pop", t, box(x, y, 66, 46, P, MID, 1.5, 8) + dots(LW) + bold(x + 33, y + 36, s, 15, LW, code=True)))
    if s == T:
        ep.append(g("pop", e_four + 0.3 * hits, box(x, y, 66, 46, LIME, LIME, 2, 8)
                    + "".join(f'<rect x="{x + 6 + q * 9:g}" y="{y + 7}" width="7" height="9" rx="1.5" fill="{G if q in p else LW}"/>' for q in range(6))
                    + bold(x + 33, y + 36, s, 15, G, code=True)))
        hits += 1
assert hits == 4
ep.append(swap_text(180, 236, ["", "20 picks to read", "4 of the 20 spell coo ✓"], [0.2, e_20, e_four + 0.6], fs=16, final_fill=LIME, code=False))
ep.append(g("up", e_but, box(8, 248, 344, 42, P, CORAL)))
ep.append(bold(22, 274, "1,000 letters, target of 500:", 13, LW, anchor="start", cls="fade", d=e_but + 0.2))
ep.append(bold(340, 274, "300 digits", 16, CORAL, anchor="end", cls="pop", d=e_300))
figs["EveryPick"] = "\n".join(ep)

# ---------- The obvious way: skip or use ----------
C = card("Settle the last letter")
k_skip, k_whole, k_match, k_use, k_short, k_add, k_empty, k_none = (at(C, "you can always skip"), at(C, "make the whole target"), at(C, "if it matches"),
    at(C, "you can also use it"), at(C, "both words get shorter"), at(C, "add the two"), at(C, "an empty target"), at(C, "a word shorter"))
su = [g("fade", 0.2, word(S5, 46, 8, 30, 4, 30, 17)), txt(231, 28, "→", 16, MUT, cls="fade", d=0.2), g("fade", 0.2, word(T, 246, 8, 30, 4, 30, 17)),
      g("pop", 0.8, ring(46 + 4 * 34, 8, 30, 30, LIME)), g("pop", k_match, ring(246 + 2 * 34, 8, 30, 30, LIME))]


def ghost(x, y, w, h):
    return f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="none" stroke="{MUT}" stroke-width="1.6" stroke-dasharray="4 3"/>'


def side(x, title, t, ttxt, col, strip, t_strip):
    """One choice: word above, target below. `strip` lists the letters that leave: 'word', 'target'."""
    body = box(x, 54, 162, 118, P, col) + bold(x + 81, 76, title, 15, col)
    body += word(S5[:4], x + 9, 88, 26, 3, 30, 15) + word(T[:2], x + 9, 130, 26, 3, 30, 15)
    out = [g("up", t, body)]
    wx4, tx2 = x + 9 + 4 * 29, x + 9 + 2 * 29
    keep_t = cell(tx2, 130, 26, 30, "o", "on", 15)
    out.append(g("fade", t_strip, ghost(wx4, 88, 26, 30)))
    lastw = cell(wx4, 88, 26, 30, "o", "off" if "target" not in strip else "hit", 15)
    out.append(g("out", t_strip, g("up", t, lastw)))
    if "target" in strip:
        out.append(g("fade", t_strip, ghost(tx2, 130, 26, 30)))
        out.append(g("out", t_strip, g("up", t, cell(tx2, 130, 26, 30, "o", "hit", 15))))
    else:
        out.append(g("up", t, keep_t))
        out.append(g("fade", ttxt, ring(x + 9, 130, 84, 30, LW, 2)))
    return out


su += side(8, "skip it", k_skip, k_whole, LW, ["word"], k_skip + 0.9)
su += side(190, "use it, on a match", k_match + 0.3, None, LIME, ["word", "target"], k_short)
su.append(g("pop", k_add, f'<circle cx="180" cy="113" r="15" fill="{LIME}"/>' + bold(180, 120, "+", 21, G)))
su.append(g("up", k_empty, box(8, 186, 162, 56, P) + bold(89, 208, "empty target", 14, MUT) + bold(89, 231, "1 way", 17, LIME)))
su.append(g("up", k_none, box(190, 186, 162, 56, P) + bold(271, 208, "word too short", 14, MUT) + bold(271, 231, "0 ways", 17, CORAL)))
su.append(caption("ways = skip + use", k_add + 0.3, y=276, fs=18))
figs["SkipOrUse"] = "\n".join(su)

# ---------- The cost: the same question again ----------
C = card("The same smaller question")
q_drop, q_skip, q_use, q_both, q_same, q_twice, q_six, q_big, q_four = (at(C, "drop the n"), at(C, "then skip the last"), at(C, "or use it"), at(C, "both sides soon"),
    at(C, "how many ways can"), at(C, "worked out twice"), at(C, "with six calls"), at(C, "for thirty three"), at(C, "over four billion"))
NODES = [((6, 3), 180, 20, None, 0.3), ((5, 3), 180, 66, 0, q_drop), ((4, 3), 92, 114, 1, q_skip), ((4, 2), 268, 114, 1, q_use),
         ((3, 3), 47, 166, 2, q_both), ((3, 2), 136, 166, 2, q_both + 0.3), ((3, 2), 224, 166, 3, q_both + 0.6), ((3, 1), 313, 166, 3, q_both + 0.9)]
for idx, (pair, *_r) in enumerate(NODES):
    ks = [n[0] for n in NODES if n[3] == idx]
    i, j = pair
    if ks:
        assert ks == [(i - 1, j)] + ([(i - 1, j - 1)] if S[i - 1] == T[j - 1] else []), (pair, ks)
sq = [bold(8, 25, "word + target", 13, MUT, anchor="start", cls="fade", d=0.3)]
NHH = 13


def nw(i, j):
    return (i + j + 1) * 8.4 + 18


for idx, ((i, j), x, y, par, t) in enumerate(NODES):
    if par is not None:
        px, py = NODES[par][1], NODES[par][2]
        used = NODES[par][0][1] != j
        sq.append(g("fade", t, line(px, py + NHH, x, y - NHH, LIME if used else MUT, 2)))
        lx, ly = (px + x) / 2, (py + y) / 2
        off = 17 if x >= px else -17
        if par:
            sq.append(bold(lx + off, ly + 1, "use" if used else "skip", 12, LIME if used else MUT, cls="fade", d=t))
        else:
            sq.append(bold(lx + 28, ly + 5, "skip n", 12, MUT, cls="fade", d=t))
    w = nw(i, j)
    sq.append(g("pop", t, f'<rect x="{x - w / 2:g}" y="{y - NHH}" width="{w:g}" height="{2 * NHH}" rx="8" fill="{LW}"/>' + bold(x, y + 5, f"{S[:i]} {T[:j]}", 14, G, code=True)))
for k, x in enumerate((136, 224)):
    w = nw(3, 2)
    sq.append(g("pop", q_same + 0.4 + 0.3 * k, f'<rect x="{x - w / 2:g}" y="{166 - NHH}" width="{w:g}" height="{2 * NHH}" rx="8" fill="{CORAL}"/>' + bold(x, 171, "coc co", 14, INK, code=True)))
    for q in range(6):
        sq.append(f'<circle class="pop" style="--d:{q_six + 0.1 * q + 0.3 * k:.2f}s" cx="{x - 27.5 + q * 11:g}" cy="190" r="4" fill="{CORAL}"/>')
    sq.append(txt(x, 210, "6 calls", 13, CORAL, extra=' font-weight="600"', cls="fade", d=q_six + 0.6))
sq.append(g("fade", q_twice, bold(180, 143, "twice", 14, CORAL)))
sq.append(g("up", q_big, box(8, 222, 344, 68, P, CORAL) + bold(180, 246, "33 letters o, target of 16", 14, MUT)))
sq.append(bold(180, 275, f"{BIG_CALLS:,} calls", 19, CORAL, cls="pop", d=q_four, code=True))
figs["SameQuestion"] = "\n".join(sq)

# ---------- the grid ----------
GW, GH, GG, GX0, GY0 = 44, 27, 3, 52, 30
COLS = ["none", "c", "co", "coo"]


def gx(j):
    return GX0 + j * (GW + GG)


def gy(i):
    return GY0 + i * (GH + GG)


def gcell(i, j, v, state="on", cls="", d=None):
    return cell(gx(j), gy(i), GW, GH, v, state, 16, cls, d)


def grid_frame(d=0.2):
    out = [bold(gx(j) + GW / 2, GY0 - 9, COLS[j], 14 if j else 13, LW if j else MUT, cls="fade", d=d, code=bool(j)) for j in range(4)]
    out += [bold(42, gy(i) + 19, S[i - 1] if i else "none", 15 if i else 13, LW if i else MUT, anchor="end", cls="fade", d=d, code=bool(i)) for i in range(7)]
    out += [txt(12, gy(i) + 18, str(i), 12, MUT, cls="fade", d=d) for i in range(1, 7)]
    out += [g("fade", d, gcell(i, j, "", "panel")) for i in range(7) for j in range(4)]
    return out


GR = gx(3) + GW          # right edge of the grid: 237
SX, SW = 248, 104        # side panel
GB = gy(6) + GH          # bottom edge: 237

# ---------- The key idea ----------
C = card("Give every question")
i_word, i_targ, i_seven, i_four, i_once, i_small, i_dp = (at(C, "how many letters of the word"), at(C, "how many letters of the target"), at(C, "seven rows"),
    at(C, "four columns"), at(C, "answer each cell once"), at(C, "from small to big"), at(C, "this is dynamic"))
oc = grid_frame(0.2)
oc.append(g("fade", i_word, f'<rect x="3" y="{GY0 - 2}" width="44" height="{GB - GY0 + 4}" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
oc.append(g("fade", i_targ, f'<rect x="{GX0 - 2}" y="5" width="{GR - GX0 + 4}" height="22" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
oc.append(g("up", i_word, box(SX, 30, SW, 44, P) + bold(SX + SW / 2, 49, "word", 14, LIME) + txt(SX + SW / 2, 66, "letters in play", 13, MUT)))
oc.append(g("up", i_targ, box(SX, 82, SW, 44, P) + bold(SX + SW / 2, 101, "target", 14, LIME) + txt(SX + SW / 2, 118, "letters needed", 13, MUT)))
oc.append(bold(SX + SW / 2, 156, "7 rows", 15, LW, cls="fade", d=i_seven))
oc.append(bold(SX + SW / 2, 178, "4 columns", 15, LW, cls="fade", d=i_four))
oc.append(bold(SX + SW / 2, 208, "28 cells", 20, LIME, cls="pop", d=i_four + 0.7))
span = max(1.2, i_dp - i_once - 0.4)
for k in range(28):
    i, j = divmod(k, 4)
    oc.append(f'<circle class="pop" style="--d:{i_once + span * k / 27:.2f}s" cx="{gx(j) + GW / 2:g}" cy="{gy(i) + GH / 2:g}" r="5" fill="{LIME}"/>')
oc.append(g("up", i_dp, box(8, 250, 344, 38, P, LIME) + bold(180, 275, "dynamic programming, Part 24", 16, LIME)))
figs["OwnCell"] = "\n".join(oc)

# ---------- The first cells ----------
C = card("An empty target")
z_look, z_del, z_one, z_whole, z_top, z_empty, z_zero = (at(C, "look at the first"), at(C, "delete every letter"), at(C, "that is one way"), at(C, "the whole column"),
    at(C, "look at the top"), at(C, "the word is empty"), at(C, "the rest of that row"))
fc = grid_frame(0.2)
fc.append(flash(ring(gx(0), gy(0), GW, GB - GY0, LIME), z_look, z_top))
fc.append(gcell(6, 0, 1, "on", "pop", z_one))
for i in range(5, -1, -1):
    fc.append(gcell(i, 0, 1, "on", "pop", z_whole + 0.15 * (5 - i)))
fc.append(g("out", z_top - 0.1, g("up", z_look + 0.3, box(SX, 60, SW, 118, P) + bold(SX + SW / 2, 82, "target", 13, MUT) + bold(SX + SW / 2, 100, "empty", 15, LW))))
mini = "".join(cell(SX + 7 + k * 15, 112, 14, 20, ch, "on", 12) for k, ch in enumerate(S))
minid = "".join(cell(SX + 7 + k * 15, 112, 14, 20, ch, "off", 12) for k, ch in enumerate(S)) + line(SX + 6, 122, SX + SW - 7, 122, CORAL, 2.5)
fc.append(g("out", z_top - 0.1, g("up", z_look + 0.3, mini)))
fc.append(g("out", z_top - 0.1, g("fade", z_del, minid)))
fc.append(g("out", z_top - 0.1, bold(SX + SW / 2, 162, "1 way", 19, LIME, cls="pop", d=z_one)))
fc.append(g("fade", z_top, ring(gx(0), gy(0), GR - GX0, GH, LIME)))
fc.append(g("up", z_top + 0.3, box(SX, 60, SW, 118, P) + bold(SX + SW / 2, 82, "word", 13, MUT) + bold(SX + SW / 2, 100, "empty", 15, LW)))
fc.append(g("fade", z_empty + 0.6, bold(SX + SW / 2, 126, "no letters", 13, MUT)))
fc.append(bold(SX + SW / 2, 162, "0 ways", 19, CORAL, cls="pop", d=z_zero))
for j in range(1, 4):
    fc.append(gcell(0, j, 0, "off", "pop", z_zero + 0.2 * j))
fc.append(caption("First column 1, rest of the top row 0.", z_zero + 1.2, y=276, fs=15))
figs["FirstCells"] = "\n".join(fc)

# ---------- The rule ----------
C = card("Copy the cell above")
u_skip, u_c, u_need, u_no, u_copy, u_o, u_match, u_add, u_sum = (at(C, "you can always skip"), at(C, "say the new letter is c"), at(C, "needs an o"), at(C, "no match"),
    at(C, "just copy"), at(C, "say the new letter is o"), at(C, "that is a match"), at(C, "add the cell up"), at(C, "makes three"))
BW, BH, BG = 56, 44, 6
ru = []


def two_tone(x1, y1, x2, y2, w=3, col=LIME):
    """A light arrow with a dark edge, readable on light cells and on the ground."""
    a = math.atan2(y2 - y1, x2 - x1)
    tip = w * 0.9
    return (arrow(x1, y1, x2 + tip * math.cos(a), y2 + tip * math.sin(a), G, w * 2.2, w * 4.6)
            + arrow(x1, y1, x2, y2, col, w, w * 3))


def block(x, title_l, title_t, sign, col, t_new, t_need, t_sign, diag, up, ans, t_ans, use_diag, t_diag=None):
    ox, oy = x + 25, 98
    b = [g("up", 0.3, box(x, 8, 168, 208, P, MID)), bold(x + 14, 30, "new", 13, MUT, anchor="start", cls="fade", d=0.4),
         g("pop", t_new + 0.2, cell(x + 44, 16, 28, 28, title_l, "on", 17)),
         bold(x + 100, 30, "needs", 13, MUT, cls="fade", d=0.4), g("pop", t_need, cell(x + 126, 16, 28, 28, title_t, "on", 17)),
         bold(x + 84, 72, sign, 15, col, cls="pop", d=t_sign)]
    x2, y2 = ox + BW + BG, oy + BH + BG
    b.append(g("fade", 0.5, cell(ox, oy, BW, BH, diag, "on" if use_diag else "off", 20) + cell(x2, oy, BW, BH, up, "on", 20) + cell(x2, y2, BW, BH, "", "panel", 20)))
    b.append(bold(x2 + BW / 2, oy - 6, "above", 12, MUT, cls="fade", d=0.5))
    b.append(flash(ring(x2, oy, BW, BH, LW, 2.5), at(C, "start from the cell above"), u_c - 0.2))
    if use_diag:
        b.append(bold(ox + BW / 2, oy - 6, "diagonal", 12, LIME, cls="fade", d=t_diag))
        b.append(g("pop", t_diag, ring(ox, oy, BW, BH, LIME, 2.5)))
    b.append(cell(x2, y2, BW, BH, ans, "hit", 20, "pop", t_ans))
    b.append(g("fade", t_ans - 0.7 if not use_diag else t_match_skip, two_tone(x2 + BW - 9, oy + BH - 8, x2 + BW - 9, y2 + 14, 3, LW)))
    if use_diag:
        b.append(g("fade", t_diag + 0.2, two_tone(ox + BW - 9, oy + BH - 9, x2 + 13, y2 + 14)))
    return b


t_match_skip = u_match + 0.3
assert (DP[2][1], DP[2][2], DP[3][2]) == (1, 1, 1) and (DP[3][1], DP[3][2], DP[4][2]) == (2, 1, 3)
ru += block(8, "c", "o", "no match ✗", CORAL, u_c, u_need, u_no, DP[2][1], DP[2][2], DP[3][2], u_copy + 0.6, False)
ru += block(184, "o", "o", "match ✓", LIME, u_o, u_o + 0.5, u_match, DP[3][1], DP[3][2], DP[4][2], u_sum, True, u_add)
ru.append(bold(92, 244, "copy: 1", 17, LW, cls="fade", d=u_copy + 0.6, code=True))
ru.append(bold(268, 244, "1 + 2 = 3", 17, LIME, cls="fade", d=u_sum, code=True))
ru.append(caption("Always above. On a match, the diagonal too.", u_sum + 0.7, y=280, fs=14))
figs["CopyOrAdd"] = "\n".join(ru)

# ---------- Why it works ----------
C = card("No way is missed")
n_three, n_make, n_one, n_above, n_two, n_first, n_second, n_diag, n_every = (at(C, "check that three"), at(C, "make co from"), at(C, "one way skips"), at(C, "the cell above has"),
    at(C, "two ways use"), at(C, "after the first c"), at(C, "or the second c"), at(C, "the diagonal has"), at(C, "every way does"))
S4 = S[:4]
W4 = picks_of(S4, "co")
assert W4 == [(0, 1), (0, 3), (2, 3)]
no = [g("fade", 0.2, word(S4, 62, 10, 32, 4, 32, 18)), txt(222, 32, "→", 17, MUT, cls="fade", d=0.2), g("fade", 0.2, word("co", 240, 10, 32, 4, 32, 18)),
      g("pop", n_make + 0.6, cell(62 + 3 * 36, 10, 32, 32, "o", "hit", 18)), bold(62 + 3 * 36 + 16, 58, "new", 13, LIME, cls="fade", d=n_make + 0.6)]
no.append(g("up", n_one, box(8, 72, 166, 134, P, LW) + bold(91, 95, "skip the new o", 14, LW)))
no.append(g("up", n_two, box(186, 72, 166, 134, P, LIME) + bold(269, 95, "use the new o", 14, LIME)))


def mini4(w, x, y, t):
    return g("fade", t, word(S4, x, y, 30, 4, 28, 16, default="off")) + "".join(cell(x + p * 34, y, 30, 28, S4[p], "hit", 16, "pop", t + 0.3 + 0.3 * k) for k, p in enumerate(w))


no.append(mini4(W4[0], 24, 106, n_one + 0.3))
no.append(mini4(W4[1], 202, 106, n_first))
no.append(mini4(W4[2], 202, 140, n_second))
no.append(bold(91, 194, "above: 1", 15, LW, cls="pop", d=n_above, code=True))
no.append(bold(269, 194, "diagonal: 2", 15, LIME, cls="pop", d=n_diag, code=True))
no.append(g("out", n_every - 0.1, g("pop", n_three, chip(110, 216, 140, 36, "3 = ? + ?", 18, stroke=MUT, ink=LW, code=True))))
no.append(g("pop", n_every, chip(110, 216, 140, 36, "1 + 2 = 3", 18, code=True)))
no.append(caption("Skip or use, never both.", n_every + 0.7, y=280, fs=16))
figs["NoOverlap"] = "\n".join(no)

# ---------- The walk ----------


def grid_walk(C, upto, start_rows, cues, final):
    """cues: list of (i, j, t) for match cells in order. Copies in a row land once its matches are done."""
    out = grid_frame(0.2)
    for i in range(start_rows):
        for j in range(4):
            out.append(gcell(i, j, DP[i][j], "off" if i == 0 and j else "on", "fade", 0.3))
    rows = {}
    for i, j, t in cues:
        rows.setdefault(i, []).append((j, t))
    order = [i for i in range(start_rows, upto + 1)]
    for n, i in enumerate(order):
        jt = [(j, t) for j, t in rows[i] if j]
        tin = {j: read_at[i, j] for j, _ in jt}
        t_start = row_start[i]
        t_end = (row_start[order[n + 1]] if n + 1 < len(order) else (final or 99)) - 0.1
        out.append(flash(f'<rect x="26" y="{gy(i) + 1}" width="21" height="{GH - 2}" rx="6" fill="none" stroke="{LIME}" stroke-width="2.5"/>', t_start, None if t_end > 90 else t_end))
        out.append(gcell(i, 0, 1, "on", "pop", t_start + 0.25))
        done = {j for j, _ in jt}
        rest = [j for j in range(1, 4) if j not in done]
        t_copy = copy_at.get(i, (jt[-1][1] if jt else t_start) + 0.9)
        for k, j in enumerate(rest):
            assert DP[i][j] == DP[i - 1][j]
            early = jt and j < jt[0][0]          # left of the first match: land with the row's first cell
            out.append(gcell(i, j, DP[i][j], "on", "pop", t_start + 0.4 if early else t_copy + 0.2 * k))
        for k, (j, t) in enumerate(jt):
            a, dg = DP[i - 1][j], DP[i - 1][j - 1]
            assert S[i - 1] == T[j - 1] and DP[i][j] == a + dg
            t_in = tin[j]
            nxt = tin[jt[k + 1][0]] - 0.1 if k + 1 < len(jt) else min(t + 1.5, t_copy + 0.6 if rest else t + 1.5)
            nxt = min(nxt, t_end)
            assert t_start <= t_in < t < nxt, (i, j, t_start, t_in, t, nxt)
            read = ring(gx(j), gy(i - 1), GW, GH, LW, 2.2) + ring(gx(j - 1), gy(i - 1), GW, GH, LIME, 2.2)
            read += two_tone(gx(j) + GW - 8, gy(i - 1) + GH - 7, gx(j) + GW - 8, gy(i) + 10, 2, LW)
            read += two_tone(gx(j - 1) + GW - 8, gy(i - 1) + GH - 7, gx(j) + 11, gy(i) + 10, 2)
            out.append(gcell(i, j, DP[i][j], "on", "pop", t))
            out.append(flash(read, t_in, nxt))
            out.append(flash(box(SX, 60, SW, 146, P) + bold(SX + SW / 2, 84, f"{T[:j]}, row {i}", 15, LW)
                             + bold(SX + 10, 114, "above", 13, MUT, anchor="start") + bold(SX + SW - 12, 114, str(a), 17, LW, anchor="end", code=True)
                             + bold(SX + 10, 140, "diagonal", 13, LIME, anchor="start") + bold(SX + SW - 12, 140, f"+{dg}", 17, LIME, anchor="end", code=True)
                             + line(SX + 10, 151, SX + SW - 10, 151, MUT, 1.5), t_in, nxt))
            out.append(g("out", nxt, bold(SX + SW / 2, 186, f"= {DP[i][j]}", 23, LIME, cls="pop", d=t, code=True)))
        if rest and jt and i in copy_at:
            out.append(flash(box(SX, 60, SW, 146, P) + bold(SX + SW / 2, 126, "no match:", 14, LW) + bold(SX + SW / 2, 148, "copy above", 14, LW), t_copy, t_end if t_end < 90 else None))
    return out


C = card("Fill the first three rows")
a1, a2, a3, a4, a5 = at(C, "makes one"), at(C, "which is one"), at(C, "stays at zero"), at(C, "makes two"), at(C, "the other cells")
row_start = {1: at(C, "the first c matches"), 2: at(C, "then comes o"), 3: at(C, "the next c")}
copy_at = {3: a5}
read_at = {(1, 1): at(C, "so zero plus one"), (2, 2): at(C, "co gets"), (2, 3): at(C, "coo gets"), (3, 1): at(C, "so one plus one")}
wt = grid_walk(C, 3, 1, [(1, 1, a1), (2, 2, a2), (2, 3, a3), (3, 1, a4)], None)
wt.append(swap_text(180, 270, ["start: first column and top row", "row 1: new letter c", "row 2: new letter o", "row 3: new letter c"], [0.4, row_start[1], row_start[2], row_start[3]], fs=16, code=False))
figs["WalkTop"] = "\n".join(wt)

C = card("Two more o letters")
b1, b2, b3, b4, b_n, b_last = at(C, "which is three"), at(C, "which is one"), at(C, "which is five"), at(C, "which is four"), at(C, "the n matches nothing"), at(C, "the last cell")
row_start = {4: at(C, "the next letter is o"), 5: at(C, "then another o"), 6: b_n}
copy_at = {6: at(C, "so its row")}
read_at = {(4, 2): at(C, "co gets one"), (4, 3): at(C, "coo gets zero"), (5, 2): at(C, "co gets three"), (5, 3): at(C, "coo gets one")}
wb = grid_walk(C, 6, 4, [(4, 2, b1), (4, 3, b2), (5, 2, b3), (5, 3, b4), (6, 0, b_n)], b_last)
wb.append(flash(box(SX, 60, SW, 146, P) + bold(SX + SW / 2, 126, "no match:", 14, LW) + bold(SX + SW / 2, 148, "copy above", 14, LW), max(b_n, b4 + 1.7), b_last - 0.1))
wb.append(g("pop", b_last, gcell(6, 3, 4, "hit") + ring(gx(3), gy(6), GW, GH, LIME, 3)))
wb.append(g("pop", b_last + 0.2, box(SX, 60, SW, 146, P, LIME) + bold(SX + SW / 2, 100, "answer", 15, MUT) + bold(SX + SW / 2, 158, "4", 46, LIME, code=True)))
wb.append(swap_text(180, 270, ["three rows are done", "row 4: new letter o", "row 5: new letter o", "row 6: n matches nothing", "cocoon makes coo in 4 ways"],
                    [0.4, row_start[4], row_start[5], row_start[6], b_last], fs=16, final_fill=LIME, code=False))
figs["WalkBottom"] = "\n".join(wb)

# ---------- One row ----------
OW, OGAP, OY, OH = 62, 14, 150, 50
OX = (360 - (4 * (OW + OGAP) - OGAP)) / 2


def ox(j):
    return OX + j * (OW + OGAP)


def row_heads(d=0.2):
    return [bold(ox(j) + OW / 2, OY + OH + 22, COLS[j], 15 if j else 13, LW if j else MUT, cls="fade", d=d, code=bool(j)) for j in range(4)]


def value_row(hist, tone=None):
    """hist[j] = [(time, value)]; the number in cell j changes in place."""
    out = []
    for j in range(4):
        ts, vs = [t for t, _ in hist[j]], [str(v) for _, v in hist[j]]
        assert all(x < y for x, y in zip(ts, ts[1:])), (j, ts)
        out.append(f'<rect class="fade" style="--d:.2s" x="{ox(j):g}" y="{OY}" width="{OW}" height="{OH}" rx="7" fill="{LW}"/>')
        out.append(swap_text(ox(j) + OW / 2, OY + 34, vs, ts, fs=24, fill=G))
    return out


def add_step(j, t, t_out, v, col=LIME, note=None):
    """The left cell feeds cell j at time t."""
    body = arc(ox(j - 1) + OW / 2, ox(j) + OW / 2 - 4, OY - 4, 19, col, 3, 8) + ring(ox(j), OY, OW, OH, col, 3)
    body += bold((ox(j - 1) + ox(j) + OW) / 2, OY - 29, note, 15, col, code=True)
    return flash(body, t - 0.45, t_out)


C = card("One row is enough")
writes, rows1 = one_row_steps(S, T)
assert writes == [(0, 1, 1), (1, 3, 0), (1, 2, 1), (2, 1, 2), (3, 3, 1), (3, 2, 3), (4, 3, 4), (4, 2, 5)] and rows1 == DP[1:]
r_keep, r_dir, r_old = at(C, "keep one row"), at(C, "going right to left"), at(C, "still holds")
r_c1, r_o1, r_c2, r_o2, r_o3, r_n = at(C, "the first c makes"), at(C, "so does the first o"), at(C, "the next c"), at(C, "the next o"), at(C, "the last o"), at(C, "the n changes")
wt_ = [at(C, "makes a one", 2), r_o1 + 0.2, r_o1 + 0.95, at(C, "makes two", 1), at(C, "coo one"), at(C, "then co three", 1), at(C, "coo four"), at(C, "then co five", 1)]
lets = [r_c1, r_o1 - 0.35, r_c2, r_o2, r_o3, r_n]
hist = {j: [(0.3, DP[0][j])] for j in range(4)}
left_note = []
ways = DP[0][:]
for (i, j, v), t in zip(writes, wt_):
    left_note.append(f"{ways[j]}+{ways[j - 1]}")
    ways[j] += ways[j - 1]
    assert ways[j] == v
    if hist[j][-1][1] != v:
        hist[j].append((t, v))
assert ways == [1, 2, 5, 4]
orr = [g("fade", 0.2, word(S, WX, 10, CW, CG, 34, 19, default="off"))]
for i, t in enumerate(lets):
    orr.append(flash(cell(wx(i), 10, CW, 34, S[i], "hit", 19), t, (lets[i + 1] - 0.05) if i < 5 else t + 1.6))
orr += value_row(hist) + row_heads()
for k, ((i, j, v), t) in enumerate(zip(writes, wt_)):
    nxt = min(wt_[k + 1] - 0.5, lets[i + 1]) if k + 1 < len(wt_) else lets[i + 1]
    orr.append(add_step(j, t, min(nxt, t + 1.3), v, LIME, left_note[k]))
orr.append(g("out", r_c1 - 0.2, g("fade", r_dir, arrow(ox(3) + OW, 116, ox(1), 116, LIME, 3.5, 10) + bold((ox(1) + ox(3) + OW) / 2, 104, "right to left", 15, LIME))))
orr.append(readout_box(0.3, y=236, h=46))
orr.append(swap_text(180, 265, ["four numbers, one row", "one row, changed in place", "the left cell is still old", "letter c", "letter o: coo first, then co", "letter c", "letter o: coo first, then co", "letter o: coo first, then co", "4 ways to make coo"],
                     [0.4, r_keep, r_old, lets[0], lets[1], lets[2], lets[3], lets[4], r_n + 0.6], fs=16, final_fill=LIME, code=False))
orr.append(g("pop", r_n + 0.6, box(ox(3), OY, OW, OH, LIME, None, 2, 7) + bold(ox(3) + OW / 2, OY + 34, "4", 24, G, code=True)))
figs["OneRow"] = "\n".join(orr)

# ---------- The code ----------
C = card("Two loops")
code_lines = source_lines("num_distinct")
assert len(code_lines) == 7
LHT = 30
cw = code_window(code_lines, y0=8, fs=14, lh=LHT, d0=0.2)
ct = [at(C, "start with one way"), at(C, "take the letters"), at(C, "walk the target"), at(C, "on a match"), at(C, "add the cell on"), at(C, "the last cell")]
hl = []
for li, t, t2 in zip(range(1, 7), ct, ct[1:] + [None]):
    y = 8 + 44 + li * LHT
    hl.append(flash(f'<rect x="14" y="{y - 20}" width="332" height="29" rx="5" fill="{MID}"/>', t, t2 - 0.05 if t2 else None))
head, rest = cw.split("<text", 1)
figs["Code"] = head + "\n".join(hl) + "\n<text" + rest + "\n" + caption("cocoon and coo: returns 4", ct[5] + 0.6, y=284, color=LIME, fs=16)

# ---------- Watch out: left to right ----------
C = card("Left to right")
l_take, l_o, l_one, l_next, l_fresh, l_coo, l_but, l_whole, l_nine, l_four = (at(C, "take only"), at(C, "the o gives"), at(C, "gives co one", 2), at(C, "the next cell reads"),
    at(C, "that fresh one"), at(C, "gives coo one", 1), at(C, "but there is only"), at(C, "on the whole word"), at(C, "says nine"), at(C, "instead of four"))
ww, wr = one_row_steps("co", T, "left")
assert ww == [(0, 1, 1), (1, 2, 1), (1, 3, 1)] and num_distinct_wrong_way(S, T) == 9 and num_distinct("co", T) == 0
lr = [g("fade", 0.2, word("co", 180 - 45, 10, CW, CG, 34, 19)), g("pop", l_o, cell(183, 10, CW, 34, "o", "hit", 19))]
hist = {0: [(0.3, 1)], 1: [(0.3, 0), (l_take + 0.9, 1)], 2: [(0.3, 0), (l_one, 1)], 3: [(0.3, 0), (l_coo, 1)]}
lr += value_row(hist) + row_heads()
lr.append(g("out", l_o, g("fade", 0.6, arrow(ox(1), 116, ox(3) + OW, 116, CORAL, 3.5, 10) + bold((ox(1) + ox(3) + OW) / 2, 104, "left to right", 15, CORAL))))
lr.append(add_step(2, l_one, l_next, 1, LIME, "0+1"))
lr.append(g("fade", l_fresh, ring(ox(2), OY, OW, OH, CORAL, 3)))
lr.append(add_step(3, l_coo, None, 1, CORAL, "0+1"))
lr.append(g("pop", l_coo, box(ox(3), OY, OW, OH, CORAL, None, 2, 7) + bold(ox(3) + OW / 2, OY + 34, "1", 24, INK, code=True)))
lr.append(g("pop", l_but, ring(183, 10, CW, 34, CORAL, 3) + bold(240, 32, "only one o ✗", 15, CORAL, anchor="start")))
lr.append(g("up", l_whole, box(14, 236, 332, 50, P) + bold(28, 267, "cocoon, coo:", 15, LW, anchor="start")))
lr.append(bold(152, 268, "says 9 ✗", 18, CORAL, anchor="start", cls="pop", d=l_nine))
lr.append(bold(334, 268, "really 4 ✓", 18, LIME, anchor="end", cls="pop", d=l_four))
figs["LeftToRight"] = "\n".join(lr)

# ---------- The cost ----------
C = card("From four billion calls")
s_take, s_plain, s_row, s_lim, s_mem = at(C, "take thirty three"), at(C, "plain recursion makes"), at(C, "the single row"), at(C, "at the limits"), at(C, "the row holds only")


def bar_w(v):
    return max(3, round(328 * v / BIG_CALLS))


cs = [bold(180, 26, "33 letters o, target of 16, drawn to scale", 14, LW, cls="fade", d=0.3),
      g("fade", 0.4, box(16, 66, 328, 28, P, None, 2, 5) + box(16, 146, 328, 28, P, None, 2, 5)),
      txt(16, 58, "plain recursion", 14, MUT, anchor="start", cls="fade", d=0.4),
      f'<rect class="grow" style="--d:{s_plain + 0.1:.2f}s" x="16" y="66" width="328" height="28" rx="5" fill="{CORAL}"/>',
      bold(344, 114, f"{BIG_CALLS:,} calls", 15, CORAL, anchor="end", cls="fade", d=s_plain + 0.9),
      txt(16, 138, "one row", 14, MUT, anchor="start", cls="fade", d=0.4),
      f'<rect class="grow" style="--d:{s_row + 0.1:.2f}s" x="16" y="146" width="{bar_w(BIG_STEPS)}" height="28" rx="1.5" fill="{LIME}"/>',
      bold(28, 166, f"{BIG_STEPS} steps", 17, LIME, anchor="start", cls="fade", d=s_row + 0.4),
      g("up", s_lim, box(8, 192, 344, 68, P, LIME) + bold(24, 216, "1,000 by 1,000 letters", 14, LW, anchor="start")
        + bold(336, 216, "1,000,000 steps", 14, LIME, anchor="end")),
      bold(24, 244, "memory: one row", 14, LW, anchor="start", cls="fade", d=s_mem),
      bold(336, 244, "1,001 numbers", 14, LIME, anchor="end", cls="fade", d=s_mem + 0.3),
      caption("The tiny bar is drawn at least 3 px wide.", s_row + 1.2, y=284, color=MUT, fs=13)]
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
assert CODE_SHOWN
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
