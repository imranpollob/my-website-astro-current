"""Generate the lc-permutations short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-permutations/figures.py src/components/shorts/figures/lc-permutations
Walk timings come from public/shorts/lc-permutations/audio/manifest.json when it exists;
before narration they are estimated from word positions.
The YAML is read from src/content/shorts/, or from the SHORT_YAML environment variable
(used while the short is still a draft, so the shared dev server never sees a half-made short).
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (filter_count, filter_trace, grow_count, grow_rounds, permute,  # noqa: E402
                      permute_missing_gap, search_calls, search_trace)

OUT = sys.argv[1]
SLUG = "lc-permutations"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

NUMS = [5, 7, 8]
ORDERS = permute(NUMS)
assert len(ORDERS) == 6
BUILT = filter_trace(NUMS)
assert len(BUILT) == 27 and sum(k for _, k in BUILT) == 6
ROUNDS = grow_rounds(NUMS)
STEPS = search_trace(NUMS)
assert permute_missing_gap(NUMS) == []
FILTER6, GROW6, CALLS6 = filter_count(6), grow_count(6), search_calls(6)
assert (FILTER6, GROW6, CALLS6) == (46_656, 873, 1_957)


# ---------- narration timings ----------
YAML_PATH = os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES = {}   # title -> card number (cover is 1)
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
        return {}
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
    missing = [n for n in DISPLAY if n not in out]
    assert not missing, f"narration timings missing or stale for cards {missing}"
    return out


WORDS = load_words()


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


# ---------- helpers (from the two-pointers and combination-sum templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def life(body, t_in, t_out=None, cls="fade"):
    """Shown from t_in (with cls); a negative t_in means already there. Gone at t_out."""
    inner = body if t_in < 0 else g(cls, t_in, body)
    return inner if t_out is None else g("out", t_out, inner)


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None, rx=5):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight="", code=False, cls="", d=None):
    classes = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{classes}"' if classes else ""
    a += f' style="--d:{d:.2f}s"' if cls else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", code=False, cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, "600", code, cls, d)


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return bold(180, y, text, fs, color, cls="fade", d=d)


def panel(x, y, w, h, stroke=None, fill=P, rx=10, cls="", d=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    r = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'
    return g(cls, d, r) if cls else r


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", code=True):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        if not v:
            continue
        f = final_fill if (last and final_fill) else fill
        el = bold(x, y, v, fs, f, anchor, code, "fade", t)
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def ring(x, y, w, h, color=LIME, sw=2.5, rx=8):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def line(x1, y1, x2, y2, col=LW, w=2, cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s" pathLength="1"' if cls else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'


def arrow_down(x, y1, y2, color=LIME):
    return (line(x, y1, x, y2 - 6, color, 2.5) +
            f'<path d="M{x:g} {y2:g} l-5 -8 h10 z" fill="{color}"/>')


def lab(s):
    return "[" + ",".join(map(str, s)) + "]" if s else "[ ]"


# ---------- code cards: read straight from the tested file ----------
SRC = open(os.path.join(HERE, "solution.py")).read()
KW = {"def", "for", "in", "return", "if", "not"}
CODE_SHOWN = []


def fn_lines(name):
    src = SRC.split("\n")
    start = next(k for k, l in enumerate(src) if l.startswith(f"def {name}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        if l.strip() and not l.strip().startswith('"""'):
            body.append(l)
    CODE_SHOWN.extend(body)
    return body


def colour_line(l):
    code, _, comment = l.strip().partition("  #")
    parts = []
    for tok in re.split(r"(\s+)", code.rstrip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and (parts[-1][1] == col or not tok.strip()):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, col))
    if comment:
        parts.append((" #" + comment, MUT))
    return parts


def code_window(lines, y0, lh, fs=13, d0=0.2):
    h = (len(lines) - 1) * lh + 44 + 12
    assert y0 + h <= 294, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, l in enumerate(lines):
        ind = (len(l) - len(l.lstrip())) // 4
        parts = colour_line(l)
        assert 22 + 16 * ind + sum(len(t) for t, _ in parts) * fs * 0.6 <= 350, l
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y0 + 44 + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def hl(y0, lh, i0, i1, t, t_out=None):
    y = y0 + 44 + i0 * lh - 14
    body = f'<rect x="14" y="{y}" width="332" height="{(i1 - i0 + 1) * lh}" rx="4" fill="none" stroke="{LIME}" stroke-width="2"/>'
    return life(body, t, t_out)



figs = {}


def lst(x, y, nums, state="on", w=28, h=30, gap=3, fs=15, cls="", d=None):
    """An order as a row of small cells, left edge at x."""
    body = "".join(cell(x + i * (w + gap), y, w, h, v, state, fs) for i, v in enumerate(nums))
    return g(cls, d, body) if cls else body


def lst_w(n, w=28, gap=3):
    return n * w + (n - 1) * gap


def moved(body, d, dx, dy=0):
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{body}</g>'


def gap_mark(x, y, color=LIME):
    return f'<path d="M{x:g} {y} l-7 -11 h14 z" fill="{color}"/>'


# ---------- cover ----------
cv = [txt(180, 24, "nums", 14)]
for k, v in enumerate(NUMS):
    cv.append(cell(98 + 60 * k, 34, 44, 44, v, "on", 22))
cv.append(arrow_down(180, 88, 114))
for i, p in enumerate(sorted(ORDERS)):
    x, y = 26 + 170 * (i % 2), 126 + 44 * (i // 2)
    cv.append(panel(x, y - 4, 138, 40))
    cv.append(lst(x + 18, y + 1, p, "hit", 30, 30, 6))
cv.append(bold(180, 280, "6 orders", 20, LW))
figs["Cover"] = "\n".join(cv)

# ---------- the problem ----------
C = card("List every order")
t_list = at(C, "a list of numbers", 1)
t_row = at(C, "arrange all of them")
t_578 = at(C, "five seven eight")
t_857 = at(C, "eight five seven")
t_every = at(C, "return every order")
CX = [112, 162, 212]     # left edges of the three places
q = [txt(180, 18, "nums", 14, cls="fade", d=0.1)]
q += [cell(CX[k], 26, 40, 38, v, "on", 18, "pop", t_list + 0.15 * k) for k, v in enumerate(NUMS)]
q.append(life(bold(180, 90, "all of them, in a row", 14, MUT), t_row, t_578))
q.append(life(txt(20, 123, "order 1", 13, LW, "start"), t_578))
q += [cell(CX[k], 100, 40, 38, v, "hit", 18, "fade", t_578 + 0.2 * k) for k, v in enumerate(NUMS)]
q.append(life(txt(20, 175, "order 2", 13, LW, "start"), t_857))
for k, v in enumerate([8, 5, 7]):
    frm = NUMS.index(v)
    body = moved(cell(CX[k], 152, 40, 38, v, "hit", 18), t_857 + 0.1, CX[frm] - CX[k], -52)
    q.append(g("fade", t_857, body))
for i in range(4):
    x = 24 + 82 * i
    q.append(g("pop", t_every + 0.15 * i, f'<rect x="{x}" y="208" width="68" height="34" rx="6" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 4"/>'
               + bold(x + 34, 231, "?", 16, MUT)))
q.append(caption("Return every one of them.", t_every + 0.7, y=280))
figs["TheQuestion"] = "\n".join(q)

# ---------- a new order is a new answer ----------
C = card("A new order is a new answer")
t_every = at(C, "every answer uses")
t_once = at(C, "only once")
t_swap = at(C, "swap two numbers")
t_diff = at(C, "a different answer")
t_bad = at(C, "five five eight")
t_drop = at(C, "drops the seven")
e = [txt(16, 40, "first", 13, LW, "start", cls="fade", d=t_every)]
e += [cell(CX[k], 18, 40, 36, v, "hit", 18, "pop", t_every + 0.2 * k) for k, v in enumerate(NUMS)]
e.append(bold(316, 41, "✓", 20, LIME, cls="fade", d=t_once))
e.append(txt(16, 118, "swapped", 13, LW, "start", cls="fade", d=t_swap))
for k, v in enumerate([7, 5, 8]):
    frm = NUMS.index(v)
    body = moved(cell(CX[k], 96, 40, 36, v, "hit", 18), t_swap + 0.3, CX[frm] - CX[k], -78)
    e.append(g("fade", t_swap, body))
e.append(bold(316, 119, "✓", 20, LIME, cls="fade", d=t_diff))
e.append(bold(180, 156, "5, 7, 8 and 7, 5, 8: two answers", 14, LIME, cls="fade", d=t_diff + 0.3))
e.append(txt(16, 204, "not one", 13, CORAL, "start", cls="fade", d=t_bad))
for k, (v, st) in enumerate([(5, "bad"), (5, "bad"), (8, "on")]):
    e.append(cell(CX[k], 182, 40, 36, v, st, 18, "pop", t_bad + 0.25 * k))
e.append(bold(316, 205, "✗", 20, CORAL, cls="fade", d=t_drop - 0.3))
e.append(bold(180, 242, "5 twice, and no 7", 14, CORAL, cls="fade", d=t_drop))
e.append(caption("Each number once, order matters.", t_drop + 0.9, y=280))
figs["NewOrder"] = "\n".join(e)

# ---------- the rules ----------
C = card("At most six numbers")
t_range = at(C, "between one and six")
t_eq = at(C, "no two are equal")
t_720 = at(C, "seven hundred and twenty")
t_small = at(C, "small enough")
t_any = at(C, "in any order")
FACT = [1, 2, 6, 24, 120, 720]
BASE, HMAX = 206, 150
r = [txt(16, 20, "orders for n numbers", 14, LW, "start", cls="fade", d=t_range),
     txt(344, 20, "bars to scale", 12, MUT, "end", cls="fade", d=t_range + 0.3)]
r.append(line(16, BASE, 344, BASE, MID, 2))
for n, v in enumerate(FACT, 1):
    x = 22 + 54 * (n - 1)
    h = max(2, round(HMAX * v / 720, 2))
    d = t_range + 0.25 * (n - 1) if n < 6 else t_720
    r.append(g("up", d, f'<rect x="{x}" y="{BASE - h:g}" width="46" height="{h:g}" rx="{3 if h > 6 else 0}" fill="{LIME}"/>'
               + bold(x + 23, BASE - h - 7, f"{v:,}", 14, LW) + txt(x + 23, BASE + 18, f"n = {n}", 12, MUT)))
r.append(bold(16, 250, "✓ all different numbers", 14, LIME, "start", cls="fade", d=t_eq))
r.append(bold(16, 270, "✓ 720 at most: list them all", 14, LIME, "start", cls="fade", d=t_small))
r.append(bold(16, 290, "✓ answers in any order", 14, LIME, "start", cls="fade", d=t_any))
figs["Rules"] = "\n".join(r)

# ---------- think first ----------
C = card("Where could a new")
t_here = at(C, "here is one order")
t_eight = at(C, "now eight arrives")
t_leave = at(C, "leave five and seven")
t_where = at(C, "where could eight")
t_other = at(C, "what about the order")
th = [txt(40, 122, "one order", 13, MUT, "start", cls="fade", d=t_here)]
for k, v in enumerate((5, 7)):
    th.append(cell(134 + 48 * k, 96, 44, 44, v, "on", 22, "pop", t_here + 0.25 * k))
th.append(g("fade", t_eight, cell(158, 18, 44, 44, 8, "hit", 22, "drop", t_eight)))
th.append(g("fade", t_leave, f'<rect x="128" y="90" width="104" height="56" rx="10" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="6 4"/>'
            + txt(246, 122, "stays", 13, MUT, "start")))
th.append(g("pop", t_where, bold(250, 47, "where?", 20, LIME)))
th.append(txt(40, 198, "another", 13, MUT, "start", cls="fade", d=t_other))
for k, v in enumerate((7, 5)):
    th.append(cell(134 + 48 * k, 172, 44, 44, v, "on", 22, "pop", t_other + 0.25 * k))
th.append(caption("Where can the 8 stand?", t_other + 0.8, y=266))
figs["ThinkFirst"] = "\n".join(th)

# ---------- every list ----------
C = card("Try any number")
t_try = at(C, "try every number")
t_555 = at(C, "five five five")
t_557 = at(C, "five five seven")
t_so = at(C, "and so on")
t_keep = at(C, "keep a list only")
t_rep = at(C, "no number repeats")
ev = [txt(180, 18, "all lists of three from 5, 7, 8", 13, LW, cls="fade", d=t_try)]


def spot(k):
    return 12 + 37.5 * (k % 9), 34 + 54 * (k // 9)


last = t_keep - 0.3
step = (last - t_so) / 24
assert step > 0.02
for k, (row, keep) in enumerate(BUILT):
    x, y = spot(k)
    t = [t_555, t_557, t_557 + 0.5][k] if k < 3 else t_so + step * (k - 3)
    lab_ = "".join(map(str, row))
    ev.append(cell(x, y, 34.5, 42, lab_, "on", 13, "pop", t))
    d = t_keep + 0.4 + 0.03 * k if not keep else t_rep + 0.1 * (k % 9) / 2
    ev.append(g("fade", d, cell(x, y, 34.5, 42, lab_, "hit" if keep else "off", 13)))
ev.append(bold(180, 218, "27 lists built", 17, LW, cls="fade", d=t_keep))
ev.append(bold(180, 244, "6 kept, 21 thrown away", 17, CORAL, cls="fade", d=t_rep + 0.6))
ev.append(caption("Correct, but mostly waste.", t_rep + 1.3, y=282))
figs["EveryList"] = "\n".join(ev)

# ---------- doomed early ----------
C = card("A repeat dooms")
t_look = at(C, "look at the lists")
t_three = at(C, "all three are doomed")
t_already = at(C, "already repeats")
t_full = at(C, "built in full")
t_throw = at(C, "thrown away")
dm = []
LX = [24 + 39 * k for k in range(9)]
MX = [LX[1], LX[4], LX[7]]
dm.append(cell(160, 8, 40, 32, 5, "on", 17, "pop", t_look))
under = [row for row, _ in BUILT[:9]]
assert all(r[0] == 5 for r in under)
for j, x in enumerate(MX):
    bad = j == 0
    dm.append(line(180, 40, x, 90, MID, 2))
    dm.append(g("pop", t_look + 0.3 + 0.15 * j, cell(x - 27, 90, 54, 32, "5 " + str(NUMS[j]), "on", 15)))
dm.append(g("fade", t_already, cell(MX[0] - 27, 90, 54, 32, "5 5", "bad", 15)))
dm.append(bold(MX[0], 76, "repeat!", 13, CORAL, cls="fade", d=t_already))
for k, row in enumerate(under):
    x, keep = LX[k], len(set(row)) == 3
    j = k // 3
    doomed = j == 0
    t = t_full + 0.25 * k if doomed else t_look + 0.9 + 0.08 * k
    dm.append(line(MX[j], 122, x, 176, CORAL if doomed else MID, 2))
    dm.append(g("pop", t, cell(x - 18, 176, 36, 32, "".join(map(str, row)), "on", 12)))
    if doomed:
        dm.append(g("fade", t_throw + 0.2 * k, cell(x - 18, 176, 36, 32, "".join(map(str, row)), "bad", 12)))
    else:
        dm.append(g("fade", t_throw + 0.9, cell(x - 18, 176, 36, 32, "".join(map(str, row)), "hit" if keep else "off", 12)))
dm.append(g("fade", t_three, f'<rect x="4" y="170" width="118" height="44" rx="8" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
dm.append(bold(63, 236, "all 3 doomed", 14, CORAL, cls="fade", d=t_three + 0.2))
dm.append(caption("The fault was in place two.", t_throw + 1.2, y=272))
figs["Doomed"] = "\n".join(dm)

# ---------- most of the work builds junk ----------
C = card("Most of the work")
t_six = at(C, "with six numbers")
t_46 = at(C, "forty six thousand")
t_720 = at(C, "only seven hundred")
t_rest = at(C, "all the others")
jk = [txt(180, 22, "six numbers", 15, LW, weight="600", cls="fade", d=t_six)]


def bar(y, name, v, col, t, scale):
    w = max(3, round(328 * v / scale, 2))
    return (txt(16, y, name, 14, LW, "start", cls="fade", d=t) + bold(344, y, f"{v:,}", 16, col, "end", cls="fade", d=t)
            + f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 8}" width="{w:g}" height="24" rx="{4 if w > 8 else 1}" fill="{col}"/>')


jk.append(bar(58, "lists built", FILTER6, LW, t_46, FILTER6))
jk.append(bar(124, "of them, real orders", 720, LIME, t_720, FILTER6))
jk.append(bar(190, "thrown away", FILTER6 - 720, CORAL, t_rest, FILTER6))
jk.append(txt(180, 252, "bars to scale", 12, MUT, cls="fade", d=t_rest + 0.4))
jk.append(caption("About 1.5 lists in 100 are kept.", t_rest + 0.9, y=280))
assert 1.4 < 100 * 720 / FILTER6 < 1.6
figs["Junk"] = "\n".join(jk)

# ---------- the key idea ----------
C = card("Slip each new number")
t_say = at(C, "say you have")
t_new = at(C, "a new number")
t_before = at(C, "go before")
t_between = at(C, "between")
t_after = at(C, "or after them")
t_copy = at(C, "so copy each order")
t_pat = at(C, "this is the subsets pattern")
t_end = at(C, "near the end")
made = [c for p, i, c in ROUNDS[2][1] if p == (5, 7)]
assert made == [(8, 5, 7), (5, 8, 7), (5, 7, 8)]
eg = []
PX = [128, 196]   # the two parent cells, 36 wide, with room for a gap between
for k, v in enumerate((5, 7)):
    eg.append(cell(PX[k], 54, 36, 36, v, "on", 18, "pop", t_say + 0.2 * k))
GX = [112, 180, 248]
for k, t in enumerate((t_before, t_between, t_after)):
    eg.append(g("pop", t, gap_mark(GX[k], 108)))
    eg.append(g("fade", t + 0.01, f'<path d="M{GX[k]} 46 v52" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 4" fill="none"/>'))
eg.append(g("fade", t_new, cell(162, 8, 36, 34, 8, "hit", 18, "drop", t_new)))
for k, (c, t) in enumerate(zip(made, (t_copy, t_copy + 0.45, t_copy + 0.9))):
    x = 14 + 120 * k
    for i, v in enumerate(c):
        body = cell(x + 31 * i, 130, 28, 32, v, "hit" if v == 8 else "on", 16)
        if v == 8:
            body = moved(body, t + 0.2, 0, -30)
        eg.append(g("fade", t, body))
    eg.append(bold(x + 45, 182, ["front", "middle", "end"][k], 13, MUT, cls="fade", d=t + 0.3))
eg.append(g("pop", t_pat, panel(36, 194, 288, 62, LIME, rx=14) + bold(180, 221, "the subsets pattern", 19, LIME)
            + txt(180, 243, "Coding Patterns, part 11", 14, LW)))
eg.append(caption("One order becomes three.", t_end, y=282))
figs["EveryGap"] = "\n".join(eg)

# ---------- one parent ----------
C = card("Every order has exactly")
t_take = at(C, "take any order")
t_like = at(C, "eight five seven")
t_cross = at(C, "cross out the eight")
t_left = at(C, "you are left with")
t_from = at(C, "it came from that order")
t_front = at(C, "in the front gap")
t_none = at(C, "no order is missed")
op = [txt(16, 24, "any order", 13, LW, "start", cls="fade", d=t_take)]
for i, v in enumerate((8, 5, 7)):
    op.append(cell(30 + 40 * i, 34, 36, 36, v, "hit" if v == 8 else "on", 18, "pop", t_like + 0.25 * i))
op.append(g("fade", t_cross, line(33, 67, 63, 37, CORAL, 4)))
op.append(g("fade", t_left, arrow_down(90, 80, 118)))
for i, v in enumerate((5, 7)):
    op.append(cell(50 + 44 * i, 126, 36, 36, v, "on", 18, "pop", t_left + 0.3 * i))
op.append(txt(90, 186, "its parent", 13, MUT, cls="fade", d=t_left + 0.4))
# rebuild it from the parent
op.append(g("fade", t_from, f'<path d="M140 144 Q206 140 236 82" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="6 5"/>'
            f'<path d="M238 76 l-9 7 l9 6 z" fill="{LIME}"/>'))
op.append(txt(268, 24, "only one way back", 13, LW, cls="fade", d=t_from))
for i, v in enumerate((8, 5, 7)):
    body = cell(212 + 40 * i, 34, 36, 36, v, "hit" if v == 8 else "on", 18)
    if v == 8:
        op.append(life(f'<rect x="212" y="34" width="36" height="36" rx="5" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 4"/>', t_from + 0.2, t_front + 0.5))
        op.append(g("fade", t_front, moved(body, t_front, 0, 56)))
    else:
        op.append(g("fade", t_from + 0.2, body))
op.append(bold(268, 156, "+8 in front", 14, LIME, cls="fade", d=t_front))
op.append(g("up", t_none, panel(16, 204, 328, 40) + bold(180, 229, "one parent × one gap = one order", 14, LW)))
op.append(caption("Nothing missed, nothing twice.", t_none + 0.8, y=280))
figs["OneParent"] = "\n".join(op)

# ---------- walk: one number, then two ----------
C = card("First one number")
t_empty = at(C, "one empty order")
t_five = at(C, "five has a single gap")
t_one = at(C, "there is one order")
t_seven = at(C, "now seven arrives")
t_bef = at(C, "put it before five")
t_aft = at(C, "then after five")
t_two = at(C, "that makes two orders")
assert [c for _, _, c in ROUNDS[0][1]] == [(5,)] and [c for _, _, c in ROUNDS[1][1]] == [(7, 5), (5, 7)]
wt = []
wt.append(g("pop", t_empty, cell(152, 8, 56, 34, "[ ]", "on", 16)))
wt.append(g("pop", t_five, gap_mark(180, 62)))
wt.append(g("fade", t_five + 0.3, line(180, 64, 180, 86, MUT, 2.5)))
wt.append(g("fade", t_five + 0.3, moved(cell(162, 88, 36, 34, 5, "on", 17), t_five + 0.35, 0, -40)))
wt.append(g("fade", t_seven, cell(288, 88, 36, 34, 7, "hit", 17)))
wt.append(txt(306, 140, "next: 7", 13, MUT, cls="fade", d=t_seven))
for t, gx in ((t_bef - 0.25, 150), (t_aft - 0.25, 210)):
    wt.append(g("pop", t, gap_mark(gx, 140)))
for x0, c, t, col in ((56, (7, 5), t_bef, LIME), (228, (5, 7), t_aft, LIME)):
    wt.append(g("fade", t, line(180, 124, x0 + 38, 190, MUT, 2.5)))
    for i, v in enumerate(c):
        body = cell(x0 + 40 * i, 192, 36, 34, v, "hit" if v == 7 else "on", 17)
        if v == 7:
            body = moved(body, t + 0.15, 306 - 18 - (x0 + 40 * i), -104)
        wt.append(g("fade", t + (0 if v == 5 else 0.05), body))
wt.append(txt(94, 246, "7 before 5", 13, MUT, cls="fade", d=t_bef + 0.3))
wt.append(txt(266, 246, "7 after 5", 13, MUT, cls="fade", d=t_aft + 0.3))
wt.append(txt(150, 280, "orders:", 15, MUT, "end", cls="fade", d=t_empty))
wt.append(swap_text(166, 281, ["1", "2"], [t_empty, t_two], fs=20, fill=LW, final_fill=LIME, anchor="start"))
figs["WalkTwo"] = "\n".join(wt)

# ---------- walk: eight into every gap ----------
C = card("Eight has three gaps")
t_75 = at(C, "take the order seven five")
t_front = at(C, "put eight in front")
t_mid = at(C, "then in the middle")
t_end1 = at(C, "then at the end")
t_57 = at(C, "now take five seven")
t_front2 = at(C, "goes in front")
t_mid2 = at(C, "in the middle and last")
t_last = at(C, "and last")
t_six = at(C, "six orders")
TIMES = [t_front, t_mid, t_end1, t_front2, t_mid2, t_last]
assert all(b > a + 0.2 for a, b in zip(TIMES, TIMES[1:])), TIMES
we = []
kids = ROUNDS[2][1]
for block, (parent, tp) in enumerate((((7, 5), t_75), ((5, 7), t_57))):
    y0 = 6 + 130 * block
    we.append(panel(8, y0, 344, 122))
    for i, v in enumerate(parent):
        we.append(cell(20 + 38 * i, y0 + 44, 34, 34, v, "on", 16, "pop", tp + 0.2 * i))
    we.append(txt(56, y0 + 100, "parent", 13, MUT, cls="fade", d=tp))
    we.append(cell(98, y0 + 44, 30, 34, 8, "hit", 16, "pop", tp + 0.5))
    mine = [(i, c) for p, i, c in kids if p == parent]
    assert [i for i, _ in mine] == [0, 1, 2]
    for i, c in mine:
        t = TIMES[3 * block + i]
        y = y0 + 6 + 39 * i
        we.append(g("fade", t, line(132, y0 + 61, 162, y + 16, MUT, 2)))
        for j, v in enumerate(c):
            body = cell(168 + 37 * j, y, 34, 32, v, "hit" if v == 8 else "on", 16)
            if v == 8:
                body = moved(body, t + 0.12, 98 - (168 + 37 * j), y0 + 44 - y)
            we.append(g("fade", t, body))
        we.append(txt(314, y + 21, ["front", "middle", "end"][i], 12, MUT, cls="fade", d=t + 0.3))
we.append(txt(150, 284, "orders:", 15, MUT, "end", cls="fade", d=t_75))
we.append(swap_text(166, 285, ["0", "1", "2", "3", "4", "5", "6"],
                    [t_75] + [t + 0.3 for t in TIMES], fs=20, fill=LW, final_fill=LIME, anchor="start"))
we.append(bold(344, 284, "no repeats", 14, LIME, "end", cls="fade", d=t_six + 0.5))
figs["WalkEight"] = "\n".join(we)

# ---------- the code: grow ----------
C = card("Each order is copied")
CODE = fn_lines("permute")
assert len(CODE) == 9 and CODE[4].strip() == "for p in orders:" and CODE[6].strip() == "grown.append(p[:i] + [x] + p[i:])", CODE
c_start = at(C, "start with a list")
c_each = at(C, "for each number")
c_copy = at(C, "copy every old order")
c_then = at(C, "then the new list")
Y0, LH = 4, 19
cg = [code_window(CODE, Y0, LH)]
cg.append(hl(Y0, LH, 1, 1, c_start, c_each - 0.1))
cg.append(hl(Y0, LH, 2, 3, c_each, c_copy - 0.1))
cg.append(hl(Y0, LH, 4, 6, c_copy, c_then - 0.1))
cg.append(hl(Y0, LH, 7, 7, c_then))
assert Y0 + 8 * LH + 56 == 212
p, x, i = [5, 7], 8, 1
assert p[:i] + [x] + p[i:] == [5, 8, 7]
cg.append(g("fade", c_copy + 0.3, txt(16, 232, "p = [5, 7], x = 8, i = 1", 13, LW, "start", code=True)))
for k, (name, val, st, xx, w) in enumerate((("p[:i]", "[5]", "on", 16, 80), ("[x]", "[8]", "hit", 122, 80), ("p[i:]", "[7]", "on", 228, 80))):
    t = c_copy + 0.6 + 0.35 * k
    cg.append(g("up", t, cell(xx, 242, w, 30, val, st, 15) + txt(xx + w / 2, 288, name, 13, MUT, code=True)))
for xx, t in ((109, c_copy + 0.95), (215, c_copy + 1.3)):
    cg.append(bold(xx, 263, "+", 17, LW, cls="fade", d=t))
cg.append(bold(330, 263, "✓", 18, LIME, cls="fade", d=c_copy + 1.7))
figs["CodeGrow"] = "\n".join(cg)

# ---------- watch out ----------
C = card("There is one more gap")
w_two = at(C, "of two numbers")
w_three = at(C, "three gaps")
w_stop = at(C, "stop one short")
w_empty = at(C, "an empty order")
w_first = at(C, "the first number")
w_none = at(C, "get nothing back")
wo = [panel(8, 8, 344, 122, rx=12)]
for k, v in enumerate((5, 7)):
    wo.append(cell(128 + 68 * k, 36, 36, 36, v, "on", 18, "pop", w_two + 0.2 * k))
for k, gx in enumerate((112, 180, 248)):
    wo.append(g("pop", w_three + 0.2 * k, gap_mark(gx, 92) + bold(gx, 112, f"i = {k}", 13, LIME, code=True)))
wo.append(g("fade", w_stop, gap_mark(248, 92, CORAL) + cell(214, 98, 68, 22, "missed", "bad", 13)))
wo.append(bold(16, 28, "range(len(p)) stops at 1", 13, CORAL, "start", code=True, cls="fade", d=w_stop))
wo.append(g("up", w_empty, panel(8, 140, 344, 114, CORAL, rx=12)))
wo.append(g("fade", w_empty + 0.2, cell(24, 152, 60, 34, "[ ]", "on", 16) + bold(98, 174, "range(0): no turns", 14, CORAL, "start", code=True)))
wo.append(g("fade", w_first, cell(24, 204, 60, 34, 5, "hit", 17) + bold(98, 226, "has nowhere to go", 14, LW, "start")))
wo.append(g("pop", w_none, cell(258, 204, 80, 34, "[ ]", "bad", 17)))
wo.append(bold(180, 282, "right: range(len(p) + 1)", 15, LIME, code=True, cls="fade", d=w_none + 0.6))
figs["MissingGap"] = "\n".join(wo)

# ---------- another way: fill places ----------
C = card("Fill places")
YS = [26, 76, 126, 176]
L1X = [60, 180, 300]
L2X = [30, 90, 150, 210, 270, 330]


def node_pos(path):
    """Centre of the tree node for a path of picks."""
    if not path:
        return 180, YS[0]
    if len(path) == 1:
        return L1X[NUMS.index(path[0])], YS[1]
    first = NUMS.index(path[0])
    rest = [v for v in NUMS if v != path[0]]
    x = L2X[2 * first + rest.index(path[1])]
    return x, YS[len(path)]


def node_box(path, state):
    x, y = node_pos(path)
    if not path:
        label, w = "[ ]", 40
    elif len(path) == 3:
        label, w = "".join(map(str, path)), 44
    else:
        label, w = str(path[-1]), 34
    fill, ink, stroke = {"ghost": (G, MID, MID), "on": (LW, G, LW), "hit": (LIME, G, LIME)}[state]
    text = "" if state == "ghost" else (f'<text x="{x:g}" y="{y + 4.6:g}" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{ink}">{label}</text>')
    return f'<rect x="{x - w / 2:g}" y="{y - 13}" width="{w}" height="26" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>' + text


nsteps = len(STEPS)
CUT = 12     # the whole branch that starts with 5
assert nsteps == 36 and [k for k, *_ in STEPS].count("save") == 6
assert STEPS[CUT - 1][:2] == ("undo", 5) and STEPS[CUT][:2] == ("pick", 7)
assert [k for k, *_ in (STEPS[3], STEPS[8], STEPS[15], STEPS[20], STEPS[27], STEPS[32])] == ["save"] * 6


def spread(anchors, first, stop, least=0.12):
    idx = sorted(anchors)
    assert idx[0] == first and idx[-1] == stop - 1, idx
    ts = {}
    for a, b in zip(idx, idx[1:]):
        for k in range(a, b + 1):
            ts[k] = anchors[a] + (anchors[b] - anchors[a]) * (k - a) / (b - a)
    out = [ts[k] for k in range(first, stop)]
    assert all(y - x >= least for x, y in zip(out, out[1:])), [round(t, 2) for t in out]
    return out


def quick(x, y, value, t_in, t_out=None, fs=17, fill=LW, code=False):
    """A label that swaps fast enough for walk steps: old gone before the new one shows."""
    el = bold(x, y, value, fs, fill, "middle", code)
    if t_in > 0:
        el = f'<g class="fade" style="--d:{t_in:.2f}s;animation-duration:.05s">{el}</g>'
    if t_out is not None:
        el = f'<g class="out" style="--d:{t_out - 0.06:.2f}s;animation-duration:.05s">{el}</g>'
    return el


def tree_card(first, stop, times):
    """Steps before `first` are already done; steps first..stop-1 play at `times`."""
    when = [-1.0] * first + list(times)
    wp = []
    allpaths = [path for kind, x, path in STEPS if kind == "pick"]
    assert len(allpaths) == 15
    for path in allpaths:
        (x1, y1), (x2, y2) = node_pos(path[:-1]), node_pos(path)
        wp.append(line(x1, y1 + 13, x2, y2 - 13, MID, 2))
    for path in allpaths:
        wp.append(node_box(path, "ghost"))
    wp.append(node_box((), "on"))
    for n, ((kind, x, path), t) in enumerate(zip(STEPS[:stop], when)):
        if kind == "pick":
            (x1, y1), (x2, y2) = node_pos(path[:-1]), node_pos(path)
            wp.append(life(line(x1, y1 + 13, x2, y2 - 13, MUT, 2), t))
            if t >= 0:
                undo_t = next(t2 for (k2, _, p2), t2 in zip(STEPS[n + 1:], when[n + 1:]) if k2 == "undo" and p2 == path[:-1])
                wp.append(g("out", undo_t, line(x1, y1 + 13, x2, y2 - 13, LIME, 4, "draw", t)))
            wp.append(life(node_box(path, "on"), t, None, "pop"))
        elif kind == "save":
            wp.append(life(node_box(path, "hit"), t, None, "pop"))
    wp.append(panel(8, 202, 344, 62))
    wp.append(txt(92, 220, "path", 13, MUT))
    wp.append(txt(266, 220, "step", 13, MUT))
    saved = sum(k == "save" for k, *_ in STEPS[:first])
    paths, ptimes, counts, ctimes = ["[ ]"], [0.0], [str(saved)], [0.0]
    for k in range(first, stop):
        (kind, x, path), t = STEPS[k], when[k]
        if lab(path) != paths[-1]:
            paths.append(lab(path))
            ptimes.append(t)
        msg = {"pick": f"pick {x}", "undo": f"take back {x}", "save": "save a copy"}[kind]
        wp.append(quick(266, 248, msg, t, when[k + 1] if k + 1 < stop else None, 17, LIME if kind == "save" else LW))
        if kind == "save":
            saved += 1
            counts.append(str(saved))
            ctimes.append(t)
    for k, (v, t) in enumerate(zip(paths, ptimes)):
        wp.append(quick(92, 249, v, t, ptimes[k + 1] if k + 1 < len(paths) else None, 19, LW, True))
    wp.append(txt(166, 287, "saved", 14, MUT, "end"))
    wp.append(swap_text(182, 288, counts, ctimes, fs=18, fill=LIME))
    wp.append(bold(198, 287, "of 6", 14, MUT, "start"))
    wp.append(txt(12, 30, "pick", 13, MUT, "start"))
    return wp


anchors = {
    0: at(C, "pick five"), 1: at(C, "five seven eight", 1), 2: at(C, "five seven eight", 2), 3: at(C, "and save", 1),
    4: at(C, "take back eight"), 5: at(C, "and seven"), 6: at(C, "pick eight"), 7: at(C, "then seven", 1),
    8: at(C, "and save", 1, 2), 9: at(C, "then undo"), 11: at(C, "five too") + 0.2,
}
figs["WalkPlaces"] = "\n".join(tree_card(0, CUT, spread(anchors, 0, CUT)))

C = card("Seven and eight")
anchors = {
    12: at(C, "start with seven", 2), 15: at(C, "add five and eight", 1), 20: at(C, "both ways", 1),
    24: at(C, "start with eight", 2), 27: at(C, "add five and seven", 1), 32: at(C, "five and seven", 2) + 0.4,
    35: at(C, "that makes all", 2),
}
wr = tree_card(CUT, nsteps, spread(anchors, CUT, nsteps))
wr.append(bold(344, 287, "part 18", 14, LIME, "end", cls="fade", d=at(C, "this is the backtracking pattern")))
figs["WalkRest"] = "\n".join(wr)

# ---------- the code: fill places ----------
C = card("Choose, explore")
CODE2 = fn_lines("permute_search")
assert len(CODE2) == 14, len(CODE2)
c_path = at(C, "the path is the row")
c_full = at(C, "when it is full")
c_try = at(C, "otherwise try each")
c_add = at(C, "add it")
idx = {l.strip(): i for i, l in enumerate(CODE2)}
Y0, LH = 4, 17
cp = [code_window(CODE2, Y0, LH)]
cp.append(hl(Y0, LH, idx["path = []"], idx["path = []"], c_path, c_full - 0.1))
cp.append(hl(Y0, LH, idx["if len(path) == len(nums):"], idx["return"], c_full, c_try - 0.1))
cp.append(hl(Y0, LH, idx["for x in nums:"], idx["if x not in path:"], c_try, c_add - 0.1))
cp.append(hl(Y0, LH, idx["path.append(x)"], idx["path.pop()"], c_add))
figs["CodePlaces"] = "\n".join(cp)

# ---------- the cost ----------
C = card("Far less wasted")
k_six = at(C, "with six numbers")
k_grow = at(C, "eight hundred and seventy three")
k_calls = at(C, "one thousand nine hundred")
k_ans = at(C, "seven hundred and twenty")
k_far = at(C, "no method can")
cs = [txt(180, 18, "six numbers", 15, LW, weight="600", cls="fade", d=k_six)]
cs.append(bar(44, "any place: lists built", FILTER6, CORAL, k_six + 0.3, FILTER6))
cs.append(bar(104, "every gap: lists built", GROW6, LIME, k_grow, FILTER6))
cs.append(bar(164, "skip used: calls", CALLS6, LIME, k_calls, FILTER6))
cs.append(bar(224, "the answer: orders", 720, LW, k_ans, FILTER6))
cs.append(txt(344, 18, "to scale", 12, MUT, "end", cls="fade", d=k_grow))
cs.append(caption("Every order must be written out.", k_far, y=284))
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

# the code on the cards must match the tested file line for line
for l in CODE_SHOWN:
    assert l in SRC.split("\n"), l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
