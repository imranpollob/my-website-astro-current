"""Generate the lc-target-sum short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-target-sum/figures.py src/components/shorts/figures/lc-target-sum [yaml]
Walk timings come from public/shorts/lc-target-sum/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (row_trace, skips_zeros, target_sum, target_sum_plain, target_sum_totals,  # noqa: E402
                      totals_trace, tree_calls, winners)

OUT = sys.argv[1]
SLUG = "lc-target-sum"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
YAML = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

NUMS, TARGET = [1, 1, 2, 3], 1
TOTAL, GOAL = sum(NUMS), (sum(NUMS) + TARGET) // 2
WINS = winners(NUMS, TARGET)
assert TOTAL == 7 and GOAL == 4 and len(WINS) == 3
assert target_sum(NUMS, TARGET) == target_sum_totals(NUMS, TARGET) == target_sum_plain(NUMS, TARGET) == 3


# ---------- narration timings ----------
SHORT = yaml.safe_load(open(YAML))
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


# ---------- helpers (from the two-pointers, knapsack and coin change templates) ----------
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
            el = g("out", times[k + 1] - 0.25, el)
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


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "or"}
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


# ---------- short specific helpers ----------
MINUS = "−"


def signed(sign, x):
    return ("+" if sign > 0 else MINUS) + str(x)


def num(v):
    return str(v).replace("-", MINUS)


def expr(signs):
    return " ".join(signed(s, x) for s, x in zip(signs, NUMS))


def tile(x, y, v, state="on", w=50, h=44, fs=20, cls="", d=None):
    return cell(x, y, w, h, v, state, fs, cls, d)


def sign_chip(cx, cy, sign, r=13):
    fill, ink = (LIME, G) if sign > 0 else (P, LW)
    return (f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{fill}" stroke="{LIME if sign > 0 else LW}" stroke-width="2"/>'
            f'<text x="{cx:g}" y="{cy + 6:g}" text-anchor="middle" class="code" font-size="17" font-weight="600" fill="{ink}">{"+" if sign > 0 else MINUS}</text>')


def panel(x, y, w, h, stroke=None, rx=12):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{P}"{s}/>'


def line(x1, y1, x2, y2, color=MUT, w=1.5, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>'


figs = {}
TX = [66, 128, 190, 252]  # left edges of the four number tiles

# ---------- Cover ----------
cv = [txt(180, 30, "numbers, each needs a sign", 13, MUT)]
cv += [tile(x, 46, n) for x, n in zip(TX, NUMS)]
cv += [sign_chip(x + 25, 114, s) for x, s in zip(TX, WINS[1])]
cv.append(panel(56, 144, 248, 48, LIME))
cv.append(bold(180, 176, expr(WINS[1]) + " = 1", 20, LW, code=True))
cv.append(txt(180, 222, "target: 1", 15, MUT))
cv.append(caption("3 ways to reach it", 0.3, y=262, fs=20))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: signs on the numbers ----------
C = card("Give every number a sign")
q_nums = at(C, "one one two and three")
q_tar = at(C, "a target of one")
q_put = at(C, "put a plus")
q_all, q_seven = at(C, "all pluses"), at(C, "make seven")
q_pick = [at(C, "plus one minus one minus two plus three", k) for k in (0, 2, 4, 6)]
q_one = at(C, "makes one")
q = [g("pop", q_nums + 0.3 * k, tile(x, 30, n)) for k, (x, n) in enumerate(zip(TX, NUMS))]
q.append(g("pop", q_tar, panel(120, 190, 120, 40, LIME) + bold(180, 217, "target: 1", 17, LW)))
for k, x in enumerate(TX):
    q.append(g("fade", q_put + 0.1 * k, f'<circle cx="{x + 25}" cy="102" r="13" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 3"/>'))
    all_plus = g("pop", q_all + 0.15 * k, sign_chip(x + 25, 102, 1))
    q.append(g("out", q_pick[k] - 0.05, all_plus))
    q.append(g("pop", q_pick[k], sign_chip(x + 25, 102, WINS[1][k])))
q.append(swap_text(180, 156, ["+1 +1 +2 +3 = 7", "+1 = 1", "+1 −1 = 0", "+1 −1 −2 = −2", "+1 −1 −2 +3 = 1"],
                   [q_seven] + q_pick, fs=20, fill=LW, final_fill=LIME))
q.append(g("out", q_pick[0] - 0.1, bold(180, 180, "too big ✗", 14, CORAL, cls="fade", d=q_seven + 0.3, code=False)))
q.append(g("pop", q_one, f'<text x="262" y="218" font-size="22" font-weight="600" fill="{LIME}">✓</text>'))
q.append(caption("One choice of signs that works.", q_one + 0.6, y=272))
figs["TheQuestion"] = "\n".join(q)

# ---------- The problem: three ways ----------
C = card("Count every way")
e_three = at(C, "three ways")
e_two, e_swap = at(C, "the two ones"), at(C, "swapping their signs")
e_list, e_count, e_here = at(C, "return the list"), at(C, "only the count"), at(C, "here it is")
ew = [txt(16, 28, "every way to make 1", 13, MUT, anchor="start", cls="fade", d=0.2),
      txt(306, 28, "ways", 13, MUT, cls="fade", d=0.2)]
row_times = [e_three, e_three + 0.5, e_three + 1.0]
ew.append(swap_text(340, 29, ["0", "1", "2", "3"], [0.2] + row_times, fs=18, fill=LIME))
for k, (signs, t) in enumerate(zip(WINS, row_times)):
    y = 42 + k * 56
    body = panel(8, y, 344, 46)
    for i, (s, n) in enumerate(zip(signs, NUMS)):
        x = 22 + i * 62
        body += bold(x + 16, y + 30, signed(s, n), 20, LIME if s > 0 else LW, code=True)
    body += bold(310, y + 30, "= 1", 18, LW, code=True)
    ew.append(g("up", t, body))
# rows two and three differ only in which of the two ones is plus
for k in (1, 2):
    y = 42 + k * 56
    ew.append(g("pop", e_two + 0.2 * (k - 1), f'<rect x="18" y="{y + 7}" width="112" height="32" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
ew.append(bold(180, 228, "positions differ, so both count", 14, LW, cls="fade", d=e_swap, code=False))
ew.append(g("pop", e_count, panel(100, 242, 160, 42, LIME) + bold(180, 270, "answer: 3", 18, LIME)))
figs["EveryWay"] = "\n".join(ew)

# ---------- The rules ----------
C = card("At most twenty")
r_t = [at(C, "one to twenty"), at(C, "together they add"), at(C, "target can be negative"), at(C, "every running total")]
rules = [("1 to 20 numbers", "each is 0 or more"),
         ("they add to at most 1,000", "so no total can pass it"),
         ("target from −1,000 to 1,000", "it can be negative")]
rl = []
for k, ((a, b), t) in enumerate(zip(rules, r_t[:3])):
    y = 8 + k * 62
    rl.append(g("up", t, panel(8, y, 344, 54, rx=10) + bold(24, y + 22, a, 15, LW, anchor="start", code=False)
                + bold(24, y + 43, "→ " + b, 14, LIME, anchor="start", code=False)))
NLY = 240
nl = line(30, NLY, 330, NLY, MUT, 2)
nl += "".join(line(x, NLY - 7, x, NLY + 7, LW, 2) for x in (30, 180, 330))
nl += f'<rect x="30" y="{NLY - 4}" width="300" height="8" rx="4" fill="{LIME}" opacity=".45"/>'
nl += bold(30, NLY + 30, "−1,000", 14, LW, code=True) + bold(180, NLY + 30, "0", 14, LW, code=True) + bold(330, NLY + 30, "1,000", 14, LW, code=True)
rl.append(g("fade", r_t[3], nl + bold(180, NLY - 20, "every running total stays in here", 13, MUT, code=False)))
figs["Rules"] = "\n".join(rl)


# ---------- Think first: two starts, one total ----------
def node(x, y, s, r=18, fill=LW, ink=G, fs=17):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>' + bold(x, y + fs * 0.36, s, fs, ink, code=True)


C = card("Does it matter how")
h_a, h_b = at(C, "plus one minus one"), at(C, "minus one plus one")
h_zero, h_left, h_q = at(C, "both leave you"), at(C, "a two and a three"), at(C, "can anything")
hz = [g("pop", 0.3, node(180, 26, "0"))]
for (x, t, first, second, mid) in [(78, h_a, "+1", "−1", "1"), (282, h_b, "−1", "+1", "−1")]:
    sgn = 1 if x < 180 else -1
    hz.append(g("fade", t, line(180 - sgn * 20, 33, x + sgn * 18, 70)))
    hz.append(bold(180 - sgn * 70, 44, first, 16, LIME if first[0] == "+" else LW, cls="fade", d=t, code=True))
    hz.append(g("pop", t + 0.4, node(x, 80, mid)))
    hz.append(g("fade", t + 0.7, arrow(x + sgn * 16, 93, 180 - sgn * 22, 130, LW, 2.2, 6)))
    hz.append(bold(x + sgn * 26, 130, second, 16, LIME if second[0] == "+" else LW, cls="fade", d=t + 0.7, code=True))
hz.append(g("pop", h_zero, node(180, 140, "0", 22, LIME, G, 20)))
hz.append(g("up", h_left, panel(90, 182, 180, 62, LIME) + txt(180, 202, "still to sign", 13, MUT)
            + tile(128, 208, 2, w=44, h=30, fs=17) + tile(188, 208, 3, w=44, h=30, fs=17)))
hz.append(caption("Can the rest tell them apart?", h_q, y=276, color=LW, fs=16))
figs["HowZero"] = "\n".join(hz)

# ---------- Think first: the plus numbers ----------
C = card("What do the plus numbers")
p_take, p_add, p_look, p_luck = at(C, "three winning ways"), at(C, "add up only"), at(C, "look at what"), at(C, "just luck")
pn = [txt(16, 26, "the three winners", 13, MUT, anchor="start", cls="fade", d=0.2),
      txt(316, 26, "pluses", 13, MUT, cls="fade", d=p_add)]
for k, signs in enumerate(WINS):
    y = 40 + k * 62
    pn.append(g("up", p_take + 0.2 * k, panel(8, y, 344, 50)))
    plus_vals = []
    for i, (s, n) in enumerate(zip(signs, NUMS)):
        x = 30 + i * 56
        if s > 0:
            plus_vals.append(n)
            pn.append(g("fade", p_add + 0.25 * k, f'<rect x="{x - 20}" y="{y + 8}" width="40" height="34" rx="8" fill="{LIME}"/>'))
        base = bold(x, y + 32, signed(s, n), 19, LW, code=True)
        if s > 0:
            pn.append(g("out", p_add + 0.25 * k, g("fade", p_take + 0.2 * k, base)))
            pn.append(bold(x, y + 32, signed(s, n), 19, G, cls="fade", d=p_add + 0.25 * k, code=True))
        else:
            pn.append(g("fade", p_take + 0.2 * k, base))
    assert sum(plus_vals) == GOAL
    pn.append(swap_text(316, y + 32, ["?", str(GOAL)], [p_add + 0.25 * k, p_look + 0.3 + 0.3 * k], fs=22, fill=MUT, final_fill=LIME))
pn.append(caption("Four, every time. Why?", p_luck, y=260, color=LW, fs=17))
figs["PlusNumbers"] = "\n".join(pn)

# ---------- The obvious way: the whole tree ----------
C = card("Try both signs")
a_zero = at(C, "start at zero")
a_first, a_then, a_keep = at(C, "for the first number"), at(C, "then branch again"), at(C, "and keep going")
a_count, a_three = at(C, "now count the endings"), at(C, "there are three")
calls = tree_calls(NUMS)
assert len(calls) == 31
LEVY = [38, 82, 126, 170, 214]
pos = {}
leaf_signs = [s for i, _, s in calls if i == 4]
for i, total, signs in sorted(calls, key=lambda c: -c[0]):
    if i == 4:
        pos[signs] = 15 + 22 * leaf_signs.index(signs)
    else:
        pos[signs] = (pos[signs + (1,)] + pos[signs + (-1,)]) / 2
level_t = [a_zero, a_first + 0.3, a_then + 0.3, a_keep, a_keep + 0.8]
assert level_t == sorted(level_t)
tree = [txt(12, 16, "left: +   right: −", 13, MUT, anchor="start", cls="fade", d=0.2),
        txt(348, 16, "next: 1, 1, 2, 3", 13, MUT, anchor="end", cls="fade", d=0.3)]
for i, total, signs in calls:
    x, y = pos[signs], LEVY[i]
    step = list(pos).index(signs)
    t = level_t[i] + (0.04 * leaf_signs.index(signs) if i == 4 else 0.0)
    if i:
        tree.append(g("fade", t - 0.15, line(pos[signs[:-1]], LEVY[i - 1] + 10, x, y - 10, MUT, 1.3)))
    tree.append(g("pop", t, node(x, y, num(total), 10.5, LW, G, 12)))
win_x = [pos[s] for s in leaf_signs if sum(a * b for a, b in zip(s, NUMS)) == TARGET]
assert len(win_x) == 3
for k, x in enumerate(win_x):
    t = a_count + 0.7 + 0.45 * k
    tree.append(g("pop", t, node(x, LEVY[4], "1", 11, LIME, G, 13)))
    tree.append(bold(x, LEVY[4] + 29, "✓", 15, LIME, cls="pop", d=t, code=False))
tree.append(swap_text(180, 272, ["16 endings", "3 endings land on 1"], [a_keep + 1.6, a_three], fs=17, fill=LW, final_fill=LIME))
figs["TryAll"] = "\n".join(tree)

# ---------- The cost: doubling and repeated branches ----------
C = card("Each number doubles")
d_four, d_twenty = at(C, "four numbers make"), at(C, "twenty numbers make")
d_look, d_same, d_twice = at(C, "look at the two"), at(C, "everything below them"), at(C, "worked out twice")
db = [txt(180, 18, "endings after each number", 13, MUT, cls="fade", d=0.2)]
for k, v in enumerate([2, 4, 8, 16]):
    x = 44 + k * 76
    db.append(g("pop", d_four + 0.3 * k, panel(x, 28, 44, 34, LW, 8) + bold(x + 22, 51, str(v), 17, LW, code=True)))
    if k < 3:
        db.append(g("fade", d_four + 0.3 * k + 0.2, arrow(x + 48, 45, x + 72, 45, LIME, 2, 6)))
assert 2 ** 20 == 1_048_576
db.append(bold(180, 90, "20 numbers: 1,048,576 endings", 16, CORAL, cls="fade", d=d_twenty, code=False))


def mini(x, t):
    out = node(x, 128, "0", 13, LIME, G, 14)
    kids = [(x - 40, "2"), (x + 40, "−2")]
    for k, (kx, v) in enumerate(kids):
        out += line(x + (kx - x) * 0.25, 138, kx - (kx - x) * 0.2, 164)
        out += node(kx, 174, v, 12, LW, G, 13)
        leaves = ["5", "−1"] if k == 0 else ["1", "−5"]
        for j, lv in enumerate(leaves):
            lx = kx + (-19 if j == 0 else 19)
            out += line(kx + (lx - kx) * 0.3, 185, lx, 208)
            out += node(lx, 220, lv, 12, LW, G, 13)
    return g("fade", t, out)


under = lambda p: [total for i, total, s in calls if s[:2] == p and i > 2]
assert under((1, -1)) == under((-1, 1)) == [2, 5, -1, -2, 1, -5]
db += [mini(92, d_look), mini(268, d_look + 0.3)]
db.append(txt(92, 108, "+1 −1", 13, MUT, extra=' class="code"', cls="fade", d=d_look))
db.append(txt(268, 108, "−1 +1", 13, MUT, extra=' class="code"', cls="fade", d=d_look + 0.3))
for x in (92, 268):
    db.append(g("pop", d_same, f'<rect x="{x - 76}" y="112" width="152" height="126" rx="12" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
db.append(bold(180, 180, "=", 22, CORAL, cls="pop", d=d_same + 0.4, code=True))
db.append(caption("The same work, done twice.", d_twice, y=272, color=CORAL, fs=16))
figs["Doubling"] = "\n".join(db)

# ---------- The key idea: merge equal totals ----------
C = card("Merge equal totals")
m_only, m_keep, m_add = at(C, "only the total"), at(C, "keep one count"), at(C, "add counts")
m_dp, m_knap, m_every = at(C, "this is dynamic"), at(C, "a cousin of"), at(C, "here every number")
mc = [g("pop", 0.3, node(90, 36, "1", 18)), g("pop", 0.5, node(270, 36, "−1", 18)),
      txt(122, 30, "one way", 13, MUT, anchor="start", cls="fade", d=0.4),
      txt(238, 30, "one way", 13, MUT, anchor="end", cls="fade", d=0.6)]
mc.append(g("fade", m_only, arrow(104, 50, 160, 92, LW)))
mc.append(g("fade", m_only, arrow(256, 50, 200, 92, LW)))
mc.append(bold(106, 84, "−1", 16, LW, cls="fade", d=m_only, code=True))
mc.append(bold(254, 84, "+1", 16, LIME, cls="fade", d=m_only, code=True))
mc.append(g("pop", m_keep, node(180, 110, "0", 24, LIME, G, 22)))
mc.append(g("pop", m_add, panel(216, 96, 108, 30, LIME, 9) + bold(270, 117, "ways: 1+1", 14, LW, code=True)))
mc.append(txt(140, 116, "total", 13, MUT, anchor="end", cls="fade", d=m_keep))
mc.append(g("up", m_dp, panel(8, 150, 344, 106, LIME)
            + bold(24, 174, "dynamic programming", 14, LW, anchor="start", code=False)))
mc.append(bold(24, 198, "cousin of the knapsack, Part 20", 14, LIME, anchor="start", cls="fade", d=m_knap, code=False))
mc.append(bold(24, 222, "there: each item in, or out", 14, MUT, anchor="start", cls="fade", d=m_every - 0.6, code=False))
mc.append(bold(24, 244, "here: each number in, as + or −", 14, LW, anchor="start", cls="fade", d=m_every, code=False))
mc.append(caption("One count for each total.", m_every + 1.4, y=284))
figs["MergeCounts"] = "\n".join(mc)

# ---------- The walk: counts per total (main animation) ----------
C = card("Each count splits")
s0 = at(C, "start with one way")
s1 = at(C, "the first one")
s2, s2z = at(C, "after the second one"), at(C, "zero counts two")
s3 = at(C, "then the two")
s4, s4h = at(C, "after the three"), at(C, "holds three ways")
levels = totals_trace(NUMS)
assert levels[4][TARGET] == 3 and levels[2][0] == 2
CW2, CH2, X2 = 20, 26, 16
RY = [34, 82, 130, 178, 226]


def cx2(total):
    return X2 + (total + 7) * 22 + CW2 / 2


ltime = [s0 + 0.2, s1, s2, s3, s4]
assert ltime == sorted(ltime)
tw = [txt(cx2(t), 20, num(t), 12, LIME if t == TARGET else MUT, extra=' font-weight="600" class="code"', cls="fade", d=0.2)
      for t in range(-7, 8)]
for r in range(5):
    tw += [f'<rect x="{cx2(t) - CW2 / 2:g}" y="{RY[r]}" width="{CW2}" height="{CH2}" rx="4" fill="{P}"/>' for t in range(-7, 8)]
for r in range(1, 5):
    x = NUMS[r - 1]
    for total in levels[r - 1]:
        for sign in (1, -1):
            child = total + sign * x
            tw.append(g("fade", ltime[r] + (0 if sign < 0 else 0.25),
                        line(cx2(total), RY[r - 1] + CH2, cx2(child), RY[r], LIME if sign > 0 else LW, 1.3)))
    tw.append(bold(12, RY[r] - 7, "±" + str(x), 13, LIME, anchor="start", cls="fade", d=ltime[r], code=True)
              if r < 3 else txt(12, RY[r] - 7, "", 12))
for r in range(5):
    for k, (total, n) in enumerate(sorted(levels[r].items())):
        t = ltime[r] + 0.45 + 0.08 * k
        if r == 2 and total == 0:
            tw.append(g("out", s2z - 0.25, cell(cx2(total) - CW2 / 2, RY[r], CW2, CH2, 1, "on", 14, "pop", t)))
            tw.append(cell(cx2(total) - CW2 / 2, RY[r], CW2, CH2, 2, "hit", 14, "pop", s2z))
        else:
            tw.append(cell(cx2(total) - CW2 / 2, RY[r], CW2, CH2, n, "on", 14, "pop", t))
# the number used on the last two rows, placed clear of the lines
for r in (3, 4):
    tw.append(bold(348, RY[r] - 7, "±" + str(NUMS[r - 1]), 13, LIME, anchor="end", cls="fade", d=ltime[r], code=True))
tw.append(g("pop", s4h, cell(cx2(TARGET) - CW2 / 2, RY[4], CW2, CH2, 3, "hit", 14) + ring(cx2(TARGET) - CW2 / 2, RY[4], CW2, CH2, LIME)))
tw.append(caption("Three ways end at a total of 1.", s4h + 0.6, y=282))
figs["TotalsWalk"] = "\n".join(tw)

# ---------- The cost: few totals ----------
C = card("At most two thousand")
f_no, f_each = at(C, "no total can pass"), at(C, "each number handles")
f_twenty, f_q = at(C, "twenty numbers need"), at(C, "can we track")
ft = [txt(180, 24, "totals that can exist", 13, MUT, cls="fade", d=0.2)]
line_y = 70
ft.append(g("fade", f_no, line(24, line_y, 336, line_y, MUT, 2)
            + f'<rect x="24" y="{line_y - 6}" width="312" height="12" rx="6" fill="{LIME}" opacity=".5"/>'
            + "".join(line(x, line_y - 10, x, line_y + 10, LW, 2) for x in (24, 180, 336))
            + bold(36, line_y + 32, "−1,000", 14, LW, code=True) + bold(180, line_y + 32, "0", 14, LW, code=True)
            + bold(326, line_y + 32, "1,000", 14, LW, code=True)))
assert 20 * 2001 == 40_020
ft.append(g("up", f_each, panel(8, 120, 344, 50) + bold(180, 151, "at most 2,001 totals per number", 16, LW, code=False)))
ft.append(g("up", f_twenty, panel(8, 178, 344, 50, LIME) + bold(180, 209, "20 × 2,001 = 40,020 steps", 16, LIME, code=True)))
ft.append(g("pop", f_q, bold(180, 266, "Can we track even less?", 17, LW, code=False)))
figs["FewTotals"] = "\n".join(ft)

# ---------- Why it works: the plus group ----------
C = card("The plus group must")
g_split = at(C, "split the numbers")
g_seven, g_one = at(C, "together they add"), at(C, "the plus group less")
g_add, g_eight, g_four = at(C, "add those two"), at(C, "is eight"), at(C, "is four")
signs = WINS[1]
pg = [panel(8, 48, 168, 84, LIME), panel(184, 48, 168, 84, LW),
      bold(92, 68, "plus group", 14, LIME, code=False), bold(268, 68, "minus group", 14, LW, code=False)]
slot = {1: 0, -1: 0}
for i, (s, n) in enumerate(zip(signs, NUMS)):
    start_x = 66 + i * 62
    end_x = (40 if s > 0 else 216) + slot[s] * 54
    slot[s] += 1
    t = g_split + 0.35 * i
    moved = tile(end_x, 80, n, "hit" if s > 0 else "on", w=48, h=40, fs=19)
    pg.append(f'<g class="move" style="--d:{t:.2f}s;--dx:{start_x - end_x}px"><g class="move" style="--d:{t:.2f}s;--dy:-74px">{moved}</g></g>')
rows = [(162, "plus + minus = 7", g_seven, LW), (190, "plus − minus = 1", g_one, LW), (224, "2 × plus = 8", g_add, LIME)]
for y, s, t, col in rows:
    pg.append(bold(180, y, s, 17, col, cls="fade", d=t if s != "2 × plus = 8" else g_eight, code=True))
pg.append(g("fade", g_add, line(90, 202, 270, 202, MUT, 2) + bold(72, 190, "add", 13, MUT, code=False)))
pg.append(g("pop", g_four, panel(112, 244, 136, 40, LIME) + bold(180, 271, "plus = 4", 19, LIME, code=True)))
figs["PlusGroup"] = "\n".join(pg)

# ---------- Why it works: count the groups ----------
C = card("So count the groups")
n_pick, n_each = at(C, "pick the plus"), at(C, "each group that adds")
n_odd, n_beyond = at(C, "is odd"), at(C, "beyond the sum")
cg = [txt(16, 24, "plus group", 13, MUT, anchor="start", cls="fade", d=0.2),
      txt(344, 24, "the one expression", 13, MUT, anchor="end", cls="fade", d=0.2)]
for k, signs in enumerate(WINS):
    y = 34 + k * 44
    t = (n_pick if k == 0 else n_each + 0.45 * (k - 1))
    body = panel(8, y, 344, 36, rx=9)
    for i, (s, n) in enumerate(zip(signs, NUMS)):
        body += cell(16 + i * 34, y + 5, 28, 26, n, "hit" if s > 0 else "off", 15)
    cg.append(g("up", t, body))
    cg.append(g("fade", t + 0.4, arrow(158, y + 18, 190, y + 18, LIME, 2, 6) + bold(342, y + 24, expr(signs), 15, LW, anchor="end", code=True)))
assert target_sum([1, 1, 2, 3], 2) == 0 and target_sum([1, 1, 2, 3], 9) == 0
cg.append(g("up", n_odd, panel(8, 174, 168, 82) + bold(92, 198, "7 + 2 = 9, odd", 14, LW, code=True)
            + bold(92, 220, "no half of 9", 14, MUT, code=False) + bold(92, 244, "answer 0", 15, CORAL, code=False)))
cg.append(g("up", n_beyond, panel(184, 174, 168, 82) + bold(268, 198, "target 9 > 7", 14, LW, code=True)
            + bold(268, 220, "out of reach", 14, MUT, code=False) + bold(268, 244, "answer 0", 15, CORAL, code=False)))
cg.append(caption("Three groups, three ways.", n_each + 1.6, y=282))
figs["CountGroups"] = "\n".join(cg)

# ---------- The walk: the one row ----------
C = card("One row counts")
w_cell, w_zero = at(C, "keep a cell"), at(C, "zero starts with")
w_ones, w_two, w_three = at(C, "the ones fill"), at(C, "the two reaches"), at(C, "the three lifts")
w_end = at(C, "to three ways", 1)
steps = row_trace(NUMS, TARGET)
assert [r for _, _, r in steps][-1] == [1, 2, 2, 3, 3]
BW, BG = 52, 14
BX0 = (360 - (5 * (BW + BG) - BG)) / 2
ROWY = 128


def bx(s):
    return BX0 + s * (BW + BG)


def bcx(s):
    return bx(s) + BW / 2


# only the updates that change a cell, grouped by the narration phrase that covers them
changes = [[(x, s, old, add, new) for s, old, add, new in ups if new != old] for x, ups, _ in steps]
assert [len(c) for c in changes] == [1, 2, 3, 2]
w_add = at(C, "add the cell")
windows = [(w_add, w_ones - 0.1, changes[0], [0]),
           (w_ones, w_two - 0.1, changes[1], [1, 1]),
           (w_two, w_three - 0.1, changes[2], [2, 2, 2]),
           (w_three, w_end + 0.6, changes[3], [3, 3])]
sched = []  # (time, number index, s, old, add, new, x)
for t0, t1, ups, idx in windows:
    span = (t1 - t0) / len(ups)
    assert span > 0.3, (t0, t1, len(ups))
    for k, ((x, s, old, add, new), i) in enumerate(zip(ups, idx)):
        sched.append((t0 + span * k, i, s, old, add, new, x, span))
rw = [txt(16, 36, "numbers", 13, MUT, anchor="start", cls="fade", d=0.2)]
rw += [tile(94 + i * 50, 16, n, "off", w=40, h=32, fs=17, cls="fade", d=0.2) for i, n in enumerate(NUMS)]
first_t = [min(e[0] for e in sched if e[1] == i) for i in range(4)]
for i, n in enumerate(NUMS):
    body = tile(94 + i * 50, 16, n, "hit", w=40, h=32, fs=17)
    el = g("fade", first_t[i], body)
    rw.append(el if i == 3 else g("out", first_t[i + 1] - 0.05, el))
rw.append(txt(16, ROWY + 62, "sum of pluses", 13, MUT, anchor="start", cls="fade", d=0.2))
for s in range(5):
    rw.append(txt(bcx(s), ROWY + 44, str(s), 14, LIME if s == GOAL else MUT, extra=' font-weight="600"', cls="fade", d=0.2))
values = {s: [(1 if s == 0 else 0, w_zero if s == 0 else w_cell)] for s in range(5)}
for e in sched:
    values[e[2]].append((e[5], e[0] + e[7] * 0.55))
for s in range(5):
    rw.append(cell(bx(s), ROWY, BW, 30, "", "panel", 16))
    for k, (v, t) in enumerate(values[s]):
        state = "off" if v == 0 else "on"
        if s == GOAL and k == len(values[s]) - 1:
            state = "hit"
        el = cell(bx(s), ROWY, BW, 30, v, state, 18, "pop", t)
        rw.append(el if k == len(values[s]) - 1 else g("out", values[s][k + 1][1] - 0.25, el))
rw.append(readout_box(0.3, y=214, h=46))
lines, times = [""], [0.2]
for t, i, s, old, add, new, x, span in sched:
    a, b = bcx(s - x), bcx(s)
    body = arc(a + 4, b - 4, ROWY - 4, {1: 16, 2: 26, 3: 36}[x], LIME, 2.4)
    body += ring(bx(s), ROWY, BW, 30, LIME) + ring(bx(s - x), ROWY, BW, 30, LW, 2)
    nxt = [e[0] for e in sched if e[0] > t]
    rw.append(flash(body, t, nxt[0] - 0.2 if nxt else None))
    lines.append(f"cell {s}: {old} + cell {s - x} ({add}) = {new}")
    times.append(t)
rw.append(swap_text(180, 243, lines, times, fs=15))
rw.append(caption("Three plus groups add to 4.", w_end + 1.0, y=284))
figs["RowWalk"] = "\n".join(rw)

# ---------- The code ----------
code = source_lines("target_sum")
assert len(code) == 12
figs["Code"] = code_window(code, y0=6, lh=19, hl=(9, 10)) + "\n" + caption("target_sum([1, 1, 2, 3], 1) returns 3", 2.4, y=288, color=MUT, fs=13)

# ---------- The cost ----------
C = card("From a million endings")
k_plain, k_tot, k_row = at(C, "twenty numbers"), at(C, "merging totals"), at(C, "the plus group row")
PLAIN, TOTALS, ROW = 2 ** 20, 20 * 2001, 20 * 1001
assert TOTALS == 40_020 and ROW == 20_020


def bar(y, v, col, t):
    w = 328 * v / PLAIN
    return f'<rect class="grow" style="--d:{t:.2f}s" x="16" y="{y}" width="{w:.1f}" height="24" rx="{min(5, w / 4):.1f}" fill="{col}"/>'


cs = [txt(180, 26, "work at 20 numbers, drawn to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 62, "every sign choice", 13, MUT, anchor="start", cls="fade", d=k_plain),
      bar(70, PLAIN, CORAL, k_plain + 0.1),
      txt(344, 114, f"{PLAIN:,} endings", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=k_plain + 0.9),
      txt(16, 146, "merged totals", 13, MUT, anchor="start", cls="fade", d=k_tot),
      bar(154, TOTALS, LW, k_tot + 0.1),
      txt(38, 172, f"at most {TOTALS:,} steps", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=k_tot + 0.3),
      txt(16, 210, "plus group row", 13, MUT, anchor="start", cls="fade", d=k_row),
      bar(218, ROW, LIME, k_row + 0.1),
      txt(38, 236, f"at most {ROW:,} updates", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=k_row + 0.3),
      caption("One list, at most 1,001 cells.", k_row + 1.6, y=278, color=MUT, fs=14)]
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: zeros ----------
C = card("A zero still has")
z_pm = at(C, "plus zero and minus")
z_with, z_four, z_not = at(C, "with zero zero and one"), at(C, "there are four"), at(C, "not one")
z_never, z_down, z_dbl = at(C, "never skip"), at(C, "the loop goes down"), at(C, "doubles every cell")
ZN = [0, 0, 1]
zt = [r for _, _, r in row_trace(ZN, 1)]
assert zt == [[2, 0], [4, 0], [4, 4]] and target_sum(ZN, 1) == 4 and skips_zeros(ZN, 1) == 1
zs = [txt(16, 24, "numbers 0, 0, 1 and target 1", 13, MUT, anchor="start", cls="fade", d=0.2)]
exprs = ["+0 +0 +1", "+0 −0 +1", "−0 +0 +1", "−0 −0 +1"]
for k, e in enumerate(exprs):
    x, y = 8 + (k % 2) * 176, 36 + (k // 2) * 42
    zs.append(g("up", z_with + 0.3 * k, panel(x, y, 168, 34, rx=9) + bold(x + 84, y + 23, e, 17, LW, code=True)))
zs.append(g("pop", z_four, bold(180, 140, "4 ways ✓", 17, LIME, code=False)))
zs.append(g("pop", z_not, bold(300, 140, "not 1 ✗", 15, CORAL, code=False)))
t_up = [z_down + 0.6, z_down + 1.6, z_dbl + 0.9]
zs.append(txt(16, 176, "the row, one number at a time", 13, MUT, anchor="start", cls="fade", d=z_never))
for s, x in ((0, 100), (1, 196)):
    zs.append(txt(x + 32, 236, f"sum {s}", 13, MUT, cls="fade", d=z_never))
    seq = [(1 if s == 0 else 0, z_never)] + [(zt[k][s], t_up[k]) for k in range(3)]
    seq = [p for k, p in enumerate(seq) if k == 0 or p[0] != seq[k - 1][0]]
    zs.append(g("fade", z_never, cell(x, 186, 64, 32, "", "panel", 18)))
    for k, (v, t) in enumerate(seq):
        el = cell(x, 186, 64, 32, v, "off" if v == 0 else ("hit" if k == len(seq) - 1 else "on"), 18, "pop", t)
        zs.append(el if k == len(seq) - 1 else g("out", seq[k + 1][1] - 0.25, el))
zs.append(swap_text(180, 262, ["", "first 0: every cell doubles", "second 0: it doubles again", "the 1: sum 1 gets 4"],
                    [0.2] + t_up, fs=14, fill=LW))
zs.append(caption("Do not skip zeros.", t_up[-1] + 0.8, y=287, color=CORAL))
figs["ZeroSigns"] = "\n".join(zs)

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
    assert l.strip() and l in SRC.split("\n"), l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
