"""Generate the lc-subsets-ii short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-subsets-ii/figures.py src/components/shorts/figures/lc-subsets-ii
Walk timings come from public/shorts/lc-subsets-ii/audio/manifest.json when it exists;
before narration they are estimated from word positions.
The YAML is read from src/content/shorts/, or from the SHORT_YAML environment variable
(used while the short is still a draft, so the shared dev server never sees a half-made short).
"""
import json, os, re, sys
from math import comb

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (drop_calls, drop_trace, skip_calls, skip_trace,  # noqa: E402
                      subsets_drop_repeats, subsets_forgot_sort, subsets_with_dup)

OUT = sys.argv[1]
SLUG = "lc-subsets-ii"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

NUMS = [3, 8, 3]
SNUMS = sorted(NUMS)                       # [3, 3, 8]
ANS = subsets_with_dup(NUMS)
assert ANS == [[3, 3, 8], [3, 3], [3, 8], [3], [8], []]
BUILT = drop_trace(NUMS)
assert [g_ for _, g_, _ in BUILT] == [(3, 8, 3), (3, 8), (3, 3), (3,), (8, 3), (8,), (3,), ()]
DUPS = [k for k, (*_, new) in enumerate(BUILT) if not new]
assert DUPS == [4, 6] and len(subsets_drop_repeats(NUMS)) == 6
BUG = subsets_forgot_sort(NUMS)
assert BUG == [list(g_) for _, g_, _ in BUILT]
TEN_SEVENS, PAIRS, DIFFERENT = [7] * 10, [1, 1, 2, 2, 3, 3, 4, 4, 5, 5], list(range(10))
assert (len(drop_trace(TEN_SEVENS)), len(subsets_with_dup(TEN_SEVENS)), comb(10, 5)) == (1024, 11, 252)
OLD_CALLS = drop_calls(TEN_SEVENS)
NEW_CALLS = [skip_calls(x) for x in (TEN_SEVENS, PAIRS, DIFFERENT)]
assert (OLD_CALLS, NEW_CALLS) == (2047, [21, 485, 2047])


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


# ---------- helpers (from the two-pointers and lc-subsets templates) ----------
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


def line(x1, y1, x2, y2, col=LW, w=2, cls="", d=None, dash=""):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    a += ' pathLength="1"' if cls == "draw" else ""
    s = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path{a} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(x - r, y - r, x + r, y + r, color, w) + line(x - r, y + r, x + r, y - r, color, w)


def arrow_down(x, y1, y2, color=LIME):
    return (line(x, y1, x, y2 - 6, color, 2.5) +
            f'<path d="M{x:g} {y2:g} l-5 -8 h10 z" fill="{color}"/>')


def lab(s):
    return "[" + ",".join(map(str, s)) + "]" if s else "[ ]"


XS3 = [110, 180, 250]   # centres of the three numbers


def num(k, y, state="on", w=48, h=44, fs=22, cls="", d=None, cx=None, vals=NUMS):
    cx = XS3[k] if cx is None else cx
    return cell(cx - w / 2, y, w, h, vals[k], state, fs, cls, d)


def row3(y, states, vals=NUMS, w=48, h=44, fs=22):
    return "".join(num(k, y, states[k], w, h, fs, vals=vals) for k in range(3))


# ---------- code cards: read straight from the tested file ----------
SRC = open(os.path.join(HERE, "solution.py")).read()
KW = {"def", "for", "in", "return", "if", "while", "and", "continue"}
CODE_SHOWN = []


def fn_body(name):
    src = SRC.split("\n")
    start = next(k for k, l in enumerate(src) if l.startswith(f"def {name}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        if l.strip() and not l.strip().startswith('"""'):
            body.append(l)
    return body


def overview(name, picks):
    """The lines of one function from the first line of each (first, last) pick, one level out."""
    body = fn_body(name)
    out = []
    for first, last in picks:
        i = next(k for k, l in enumerate(body) if l.strip().startswith(first))
        j = next(k for k, l in enumerate(body) if k >= i and l.strip().startswith(last))
        out += body[i:j + 1]
    CODE_SHOWN.extend(out)
    assert all(l.startswith("    ") for l in out)
    return [l[4:] for l in out]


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

# ---------- cover ----------
cv = [txt(180, 26, "nums", 14), row3(36, ["on"] * 3), arrow_down(180, 92, 120)]
for i, s in enumerate(sorted(ANS, key=lambda s: (len(s), s))):
    x, y = 46 + 92 * (i % 3), 132 + 48 * (i // 3)
    cv.append(cell(x, y, 84, 40, lab(s), "hit", 15))
cv.append(bold(180, 260, "6 subsets", 20, LW))
figs["Cover"] = "\n".join(cv)

# ---------- the problem ----------
C = card("List every different subset")
t_nums = at(C, "three eight and three")
t_drop = at(C, "drops the rest")
t_8 = at(C, "eight alone")
t_33 = at(C, "both threes")
t_none = at(C, "keeping nothing")
t_all = at(C, "return them all")
q = [txt(180, 18, "nums", 14, cls="fade", d=0.1)]
q += [num(k, 26, cls="pop", d=t_nums + 0.3 * k) for k in range(3)]
q.append(life(bold(180, 92, "keep some, drop the rest", 14, MUT), t_drop - 0.5, t_8 - 0.1))
q.append(life(row3(26, ["off", "hit", "off"]), t_8, t_33 - 0.1))
q.append(life(row3(26, ["hit", "off", "hit"]), t_33, t_none - 0.1))
q.append(life(row3(26, ["off"] * 3), t_none))
for i, (s, t, what) in enumerate([((8,), t_8, "keep only the 8"), ((3, 3), t_33, "keep both 3s"), ((), t_none, "keep nothing")]):
    y = 100 + 46 * i
    q.append(g("up", t + 0.2, panel(20, y, 320, 40) + txt(36, y + 25, what, 14, LW, "start") + cell(228, y + 5, 96, 30, lab(s), "hit", 15)))
q.append(g("fade", t_all, "".join(f'<rect x="{66 + 80 * i}" y="240" width="68" height="28" rx="6" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 4"/>'
                                  + bold(100 + 80 * i, 259, "?", 15, MUT) for i in range(3))))
q.append(caption("Return every one, once.", t_all + 0.4, y=290, fs=14))
figs["TheQuestion"] = "\n".join(q)

# ---------- equal numbers make equal subsets ----------
C = card("Equal numbers make")
t_first = at(C, "take the first three")
t_other = at(C, "now take the other")
t_both = at(C, "both hold")
t_same = at(C, "same subset")
t_once = at(C, "list it once")
t_two = at(C, "two threes together")
sg = []
for i, (states, t, s) in enumerate([(["hit", "hit", "off"], t_first, (3, 8)), (["off", "hit", "hit"], t_other, (8, 3))]):
    y = 14 + 62 * i
    sg.append(g("fade", 0.2, "".join(num(k, y, "on", 40, 38, 19, cx=36 + 46 * k) for k in range(3))))
    sg.append(g("fade", t + 0.3, "".join(num(k, y, states[k], 40, 38, 19, cx=36 + 46 * k) for k in range(3))))
    sg.append(g("fade", t + 0.6, bold(186, y + 26, "→", 18, LIME)))
    sg.append(g("pop", t + 0.8, cell(212, y + 1, 86, 36, lab(s), "hit", 16)))
sg.append(g("fade", t_both + 0.3, cell(212, 77, 86, 36, "[3,8]", "on", 16)))
sg.append(g("pop", t_same, bold(330, 72, "=", 26, LIME)))
sg.append(g("fade", t_once, cell(212, 77, 86, 36, "[3,8]", "bad", 16) + line(220, 107, 290, 83, INK, 3)))
sg.append(g("fade", t_once + 0.3, bold(330, 102, "once", 13, CORAL)))
sg.append(line(16, 142, 344, 142, MID, 2))
sg.append(g("fade", t_two, row3(158, ["hit", "off", "hit"], w=44, h=40, fs=20)))
sg.append(g("fade", t_two + 0.6, arrow_down(180, 204, 224)))
sg.append(g("pop", t_two + 0.9, cell(130, 228, 100, 36, "[3,3]", "hit", 17)))
sg.append(caption("Fine: the list really holds two 3s.", at(C, "since the list"), y=290, fs=14))
figs["SameGroup"] = "\n".join(sg)

# ---------- the rules ----------
C = card("At most ten numbers")
t_ten = at(C, "at most ten numbers")
t_range = at(C, "from minus ten")
t_eq = at(C, "equal numbers are")
t_small = at(C, "ten numbers is small")
t_twice = at(C, "no subset may")
t_order = at(C, "the order of")
TEN = [-10, -3, -3, 0, 2, 2, 2, 5, 10, 10]
r = [txt(16, 24, "at most 10 numbers", 14, LW, "start", cls="fade", d=t_ten),
     txt(344, 24, "from -10 to 10", 13, MUT, "end", cls="fade", d=t_range)]
r += [cell(16 + 33 * k, 34, 31, 34, v, "on", 13, "pop", t_ten + 0.1 * k) for k, v in enumerate(TEN)]
r += [g("fade", t_eq, ring(16 + 33 * k, 34, 31, 34, CORAL, 3, 6)) for k, v in enumerate(TEN) if TEN.count(v) > 1]
rows = [("✓", "repeats are the challenge", t_eq + 0.4), ("✓", "at most 1,024 choices: list them", t_small),
        ("✓", "no subset twice", t_twice), ("✓", "answers in any order", t_order)]
for k, (mark, msg, t) in enumerate(rows):
    y = 84 + 48 * k
    r.append(g("up", t, panel(16, y, 328, 40) + bold(34, y + 26, mark, 17, LIME, "start") + bold(58, y + 26, msg, 14, LW, "start")))
figs["Rules"] = "\n".join(r)

# ---------- think first: which three ----------
C = card("Does it matter which")
t_one = at(C, "keep just one")
t_left = at(C, "the left one")
t_right = at(C, "the right one")
t_cover = at(C, "cover up")
t_tell = at(C, "can you still")
w = []
for i, (states, t, name) in enumerate([(["hit", "off", "off"], t_left, "left pick"), (["off", "off", "hit"], t_right, "right pick")]):
    cx = 92 + 176 * i
    w.append(g("fade", 0.2, "".join(num(k, 40, "on", 42, 40, 20, cx=cx + 48 * (k - 1)) for k in range(3))))
    w.append(g("fade", t, "".join(num(k, 40, states[k], 42, 40, 20, cx=cx + 48 * (k - 1)) for k in range(3))))
    w.append(g("fade", t + 0.25, bold(cx, 28, name, 14, LW) + arrow_down(cx, 98, 132)))
    w.append(g("pop", t + 0.55, cell(cx - 40, 136, 80, 44, "[3]", "hit", 20)))
    w.append(g("up", t_cover + 0.15 * i, panel(cx - 76, 14, 152, 76, MID) + bold(cx, 63, "?", 30, MUT)))
w.append(g("pop", t_tell, bold(180, 168, "vs", 16, MUT)))
w.append(bold(180, 222, "two picks, one list: [3]", 16, LW, cls="fade", d=t_tell + 0.6))
w.append(caption("So what really decides a subset?", t_tell + 1.2, y=266))
figs["WhichThree"] = "\n".join(w)

# ---------- think first: stand together ----------
C = card("What if the two threes")
t_apart = at(C, "sit apart")
t_order = at(C, "put the numbers in order")
t_touch = at(C, "now touch")
t_rep = at(C, "repeat yourself")
st = [txt(180, 40, "nums", 14, cls="fade", d=0.1)]
T = t_order + 0.7
st.append(life(ring(XS3[0] - 24, 70, 48, 44, CORAL, 3), t_apart, t_order))
st.append(life(ring(XS3[2] - 24, 70, 48, 44, CORAL, 3), t_apart, t_order))
st.append(num(0, 70))
# final order is 3, 3, 8: the second 3 slides left and the 8 slides right
st.append(f'<g class="move" style="--d:{T:.2f}s;--dx:70px;--dy:0px">{cell(XS3[1] - 24, 70, 48, 44, 3, "on", 22)}</g>')
st.append(f'<g class="move" style="--d:{T:.2f}s;--dx:-70px;--dy:0px">{cell(XS3[2] - 24, 70, 48, 44, 8, "on", 22)}</g>')
st.append(bold(180, 144, "put them in order", 14, MUT, cls="fade", d=t_order))
st.append(g("fade", t_touch, f'<path d="M86 160 v10 h118 v-10" fill="none" stroke="{LIME}" stroke-width="3"/>' + bold(145, 192, "equal numbers touch", 14, LIME)))
st.append(g("pop", t_rep, f'<circle cx="180" cy="228" r="17" fill="none" stroke="{LIME}" stroke-width="2"/>' + bold(180, 235, "?", 19, LIME)))
st.append(caption("How could that reveal a repeat?", t_rep + 0.5, y=278))
figs["StandTogether"] = "\n".join(st)

# ---------- the obvious way: all eight choices ----------
C = card("Choose in or out")
t_diff = at(C, "treat the two")
t_each = at(C, "for each place")
t_eight = at(C, "three places give")
t_makes = at(C, "each choice makes")
t_all = at(C, "write all eight")
DX = [60, 104, 148]
ch = [g("fade", t_diff + 0.15 * k, cell(DX[k] - 19, 6, 38, 26, v, "on", 15)) for k, v in enumerate(NUMS)]
ch.append(bold(266, 24, "group", 13, MUT, cls="fade", d=t_makes))
step = max(0.2, (t_makes - t_each - 0.4) / 7)
step2 = max(0.12, (t_all - t_makes) / 8)
for m, (places, group, _) in enumerate(BUILT):
    y = 38 + 29 * m
    row = panel(16, y, 328, 26, rx=6)
    row += "".join(cell(DX[i] - 19, y + 2, 38, 22, "in" if i in places else "out", "hit" if i in places else "off", 12) for i in range(3))
    ch.append(g("up", t_each + step * m, row))
    ch.append(g("fade", t_makes + step2 * m, txt(200, y + 18, "→", 14, MUT) + bold(266, y + 18, lab(group), 14, LW, code=True)))
ch.append(bold(180, 290, "2 × 2 × 2 = 8 groups", 15, LIME, cls="fade", d=max(t_eight, t_all)))
figs["AllChoices"] = "\n".join(ch)

# ---------- the obvious way: sort and drop ----------
C = card("Sort each group")
t_83 = at(C, "eight then three looks")
t_sorted = at(C, "but sorted")
t_there = at(C, "already there")
t_lone = at(C, "the lone three")
t_rep = at(C, "is a repeat")
t_keep = at(C, "keep a record")
t_six = at(C, "six groups remain")
dr = [bold(74, 20, "built", 13, MUT), bold(190, 20, "sorted", 13, MUT), bold(298, 20, "record", 13, MUT)]
ROW = [30 + 29 * m for m in range(8)]
times = [0.3, 0.55, 0.8, 1.05, t_sorted, t_there + 0.7, t_rep, t_rep + 0.6]
assert all(a < b for a, b in zip(times, times[1:])), times
for m, (_, group, new) in enumerate(BUILT):
    y = ROW[m]
    dr.append(panel(16, y, 328, 26, rx=6))
    dr.append(bold(74, y + 18, lab(group), 14, LW, code=True))
    t = times[m]
    dr.append(g("fade", t, txt(132, y + 18, "→", 14, MUT) + bold(190, y + 18, lab(sorted(group)), 14, LW, code=True)))
    if new:
        dr.append(g("pop", t + 0.15, cell(266, y + 2, 64, 22, "keep", "hit", 12)))
    else:
        dr.append(g("pop", t + 0.45, cell(266, y + 2, 64, 22, "repeat", "bad", 12)))
dr.append(life(ring(16, ROW[4], 328, 26, LW), t_83, t_lone))
dr.append(life(ring(16, ROW[1], 328, 26, LIME), t_there, t_lone))
dr.append(life(ring(16, ROW[6], 328, 26, LW), t_lone, t_keep))
dr.append(life(ring(16, ROW[3], 328, 26, LIME), t_rep, t_keep))
dr.append(bold(180, 286, "6 kept, 2 thrown away", 15, CORAL, cls="fade", d=t_six))
figs["DropRepeats"] = "\n".join(dr)

# ---------- cost of the obvious way ----------
C = card("Most of the work")
t_built = at(C, "one thousand and twenty four")
t_eleven = at(C, "only eleven")
t_five = at(C, "picking five")
t_252 = at(C, "two hundred and fifty two")
t_same = at(C, "same group")
t_waste = at(C, "that choice of")
ws_ = [cell(16 + 33 * k, 8, 31, 30, 7, "on", 14, "pop", 0.2 + 0.07 * k) for k in range(10)]
for k, (name, v, col, t) in enumerate([("groups built", 1024, CORAL, t_built), ("different groups", 11, LIME, t_eleven)]):
    y = 62 + 44 * k
    ws_.append(txt(16, y, name, 13, LW, "start", cls="fade", d=t))
    ws_.append(bold(344, y, f"{v:,}", 15, col, "end", cls="fade", d=t))
    ws_.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 6}" width="{max(3.5, 328 * v / 1024):g}" height="14" rx="{3 if v > 100 else 1}" fill="{col}"/>')
ws_.append(line(16, 140, 344, 140, MID, 2))
for i, picks in enumerate([(0, 1, 2, 3, 4), (5, 6, 7, 8, 9), (0, 2, 4, 6, 8)]):
    y = 154 + 26 * i
    t = t_five + 0.35 * i
    ws_.append(g("fade", t, "".join(f'<circle cx="{26 + 17 * k}" cy="{y + 9}" r="7" fill="{LIME if k in picks else MID}"/>' for k in range(10))))
    ws_.append(g("fade", t_same + 0.15 * i, txt(204, y + 14, "→", 14, MUT) + bold(283, y + 14, "[7,7,7,7,7]", 13, LW, code=True)))
ws_.append(bold(180, 246, "252 ways to pick five, 1 group", 15, LW, cls="fade", d=t_252))
ws_.append(caption("Which copy you take never matters.", t_waste, y=282, color=CORAL, fs=14))
figs["Waste"] = "\n".join(ws_)

# ---------- the key idea ----------
C = card("Leave one copy")
t_sort = at(C, "sort first")
t_touch = at(C, "so copies touch")
t_take = at(C, "take it and")
t_leave = at(C, "or leave it")
t_jump = at(C, "jump past all")
t_pat = at(C, "this is the subsets")
t_there = at(C, "that short fixed")
t_here = at(C, "here the fix")
k_ = [bold(180, 18, "sorted", 13, MUT, cls="fade", d=t_sort)]
k_ += [g("pop", t_sort + 0.2 * i, num(i, 62, vals=SNUMS)) for i in range(3)]
k_.append(g("fade", t_touch, f'<path d="M88 112 v8 h114 v-8" fill="none" stroke="{MUT}" stroke-width="2"/>' + txt(145, 138, "copies", 13, MUT)))
k_.append(g("fade", t_take, f'<path d="M{XS3[0]} 58 Q145 30 {XS3[1] - 6} 56" fill="none" stroke="{LIME}" stroke-width="3"/>'
            f'<path d="M{XS3[1] - 2} 60 l-13 -3 l8 -10 z" fill="{LIME}"/>' + bold(122, 34, "take", 14, LIME)))
k_.append(g("fade", t_leave, bold(72, 140, "or leave", 14, CORAL)))
k_.append(g("fade", t_jump, f'<path d="M{XS3[0]} 110 C{XS3[0]} 168 {XS3[2]} 168 {XS3[2]} 118" fill="none" stroke="{CORAL}" stroke-width="3" stroke-dasharray="7 5"/>'
            f'<path d="M{XS3[2]} 108 l-7 13 h14 z" fill="{CORAL}"/>' + bold(198, 172, "jump past every copy", 14, CORAL)))
k_.append(g("pop", t_pat, panel(36, 184, 288, 62, LIME, rx=14) + bold(180, 212, "the subsets pattern", 20, LIME)
            + txt(180, 236, "Coding Patterns, part 11", 14, LW)))
k_.append(txt(180, 270, "there: copy only the newest lists", 13, MUT, cls="fade", d=t_there))
k_.append(bold(180, 292, "here: skip inside the search", 14, LW, cls="fade", d=t_here))
figs["JumpCopies"] = "\n".join(k_)

# ---------- why it works ----------
C = card("Only the count")
t_hold = at(C, "a subset holds")
t_no = at(C, "no threes")
t_1 = at(C, "one three or two")
t_2 = at(C, "or two")
t_tt = at(C, "take then take")
t_tl = at(C, "take then leave")
t_ls = at(C, "leave at the start")
t_lt = at(C, "leaving the first")
t_again = at(C, "one three again")
t_jump = at(C, "so the jump")
hm = [txt(16, 20, "3s kept", 13, MUT, "start", cls="fade", d=t_hold), txt(344, 20, "the only path", 13, MUT, "end", cls="fade", d=t_hold)]
for i, (count, label, path, t_c, t_p) in enumerate([("0", "[ ]", "leave", t_no, t_ls), ("1", "[3]", "take, leave", t_1, t_tl),
                                                    ("2", "[3,3]", "take, take", t_2, t_tt)]):
    y = 28 + 42 * i
    hm.append(g("up", t_c, panel(16, y, 328, 36) + bold(34, y + 24, count, 18, LW, "start", code=True) + cell(64, y + 4, 76, 28, label, "hit", 14)))
    hm.append(g("fade", t_p, bold(330, y + 23, path, 14, LIME, "end", code=True)))
hm.append(g("up", t_lt, f'<rect x="16" y="160" width="328" height="38" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="6 4"/>'
            + bold(34, 184, "1", 18, CORAL, "start", code=True) + cell(64, 165, 76, 28, "[3]", "bad", 14)
            + bold(330, 184, "leave, take", 14, CORAL, "end", code=True)))
hm.append(g("fade", t_again, line(234, 179, 334, 179, LW, 2.5) + bold(180, 218, "one 3 again: a repeat", 14, CORAL)))
hm.append(bold(180, 250, "0, 1 or 2 threes  ×  8 in or out", 14, LW, cls="fade", d=t_jump))
hm.append(bold(180, 282, "3 × 2 = 6 subsets", 19, LIME, cls="fade", d=t_jump + 0.7, code=True))
figs["HowMany"] = "\n".join(hm)

# ---------- the walk: the full in/out tree, with one branch cut ----------
LEAF = [26 + 44 * k for k in range(8)]
YS = [28, 74, 122, 176]
CUT_KEYS = ["01", "011", "010"]   # leave the first 3, then take the second


def key_x(key):
    """key is the string of choices so far, 1 = take, 0 = leave. Take goes left."""
    lo, hi = 0, 7
    for ch in key:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if ch == "1" else (mid + 1, hi)
    return (LEAF[lo] + LEAF[hi]) / 2


def key_path(key):
    return [SNUMS[i] for i, ch in enumerate(key) if ch == "1"]


def size(key):
    return (40, 26, 5) if len(key) == 3 else (44, 26, 13)


def node(key, fill):
    x, y = key_x(key), YS[len(key)]
    s = key_path(key)
    label = ",".join(map(str, s)) if s else "[ ]"
    w_, h, rx = size(key)
    return (f'<rect x="{x - w_ / 2:g}" y="{y - 13}" width="{w_}" height="{h}" rx="{rx}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + 4.4:g}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{G}">{label}</text>')


STEPS = skip_trace(NUMS)
CUT = next(n for n, s in enumerate(STEPS) if s[0] == "undo" and s[1] == 0)


def tree(static, evs, times, jump_t=None, cut_t=None):
    """static steps happened before this card; evs happen at times."""
    place, saved, lit_out, key = {}, {}, {}, ""
    for step, t in [(s, -1.0) for s in static] + list(zip(evs, times)):
        kind, i, path, j = step
        if kind == "take":
            key = key[:i] + "1"
            place[key] = t
        elif kind == "leave":
            for d in range(i + 1, j + 1):   # one edge per place passed
                key = key[:i] + "0" * (d - i)
                place[key] = t if (d == i + 1 or t < 0) else (jump_t if jump_t is not None else t + 0.25)
        elif kind == "undo":
            for k2 in place:
                if len(k2) > i and k2.startswith(key[:i]) and k2 not in lit_out:
                    lit_out[k2] = t
            key = key[:i]
        else:
            saved[key] = t
        assert key_path(key) == list(path), (step, key)
    out = []
    for depth in range(1, 4):   # the ghost of every in/out choice
        for m in range(2 ** depth):
            k2 = format(m, f"0{depth}b")
            out.append(line(key_x(k2[:-1]), YS[depth - 1], key_x(k2), YS[depth], MID, 2))
            w_, h, rx = size(k2)
            out.append(f'<rect x="{key_x(k2) - w_ / 2:g}" y="{YS[depth] - 13}" width="{w_}" height="{h}" rx="{rx}" fill="{G}" stroke="{MID}" stroke-width="2"/>')
    if cut_t is not None:
        cut = []
        for k2 in CUT_KEYS:
            x1, y1, x2, y2 = key_x(k2[:-1]), YS[len(k2) - 1], key_x(k2), YS[len(k2)]
            w_, h, rx = size(k2)
            cut.append(line(x1, y1 + 13, x2, y2 - 13, CORAL, 2.5, dash="4 4"))
            cut.append(f'<rect x="{x2 - w_ / 2:g}" y="{y2 - 13}" width="{w_}" height="{h}" rx="{rx}" fill="{G}" stroke="{CORAL}" stroke-width="2" stroke-dasharray="4 4"/>')
        cut.append(cross((key_x("0") + key_x("01")) / 2, (YS[1] + YS[2]) / 2, 8))
        out.append(life("".join(cut), cut_t))
    for k2, t in place.items():
        assert k2 not in CUT_KEYS, k2
        x1, y1, x2, y2 = key_x(k2[:-1]), YS[len(k2) - 1], key_x(k2), YS[len(k2)]
        col = LIME if k2[-1] == "1" else LW
        out.append(life(line(x1, y1, x2, y2, MUT, 2), t))
        if t >= 0:
            lit = line(x1, y1, x2, y2, col, 4, "draw", t)
            out.append(g("out", lit_out[k2], lit) if k2 in lit_out else lit)
    out.append(node("", LW))
    for k2, t in place.items():
        if len(k2) < 3:
            out.append(life(node(k2, LW), t, None, "pop"))
        elif k2 in saved and saved[k2] < 0:
            out.append(node(k2, LIME))
        else:
            out.append(life(node(k2, LW), t, None, "pop"))
            if k2 in saved:
                out.append(g("pop", saved[k2], node(k2, LIME)))
    for depth, v in enumerate(SNUMS):
        out.append(bold(6, (YS[depth] + YS[depth + 1]) / 2 + 5, f"{v}?", 13, MUT, "start"))
    out.append(txt(8, 20, "left: take", 12, LIME, "start"))
    out.append(txt(352, 20, "right: leave", 12, LW, "end"))
    return out


def walk_card(static, evs, times, cap, cap_t, jump_t=None, cut_t=None):
    body = tree(static, evs, times, jump_t, cut_t)
    saved = sum(k == "save" for k, *_ in static)
    body.append(panel(8, 198, 344, 64))
    body.append(txt(92, 216, "path", 12, MUT))
    body.append(txt(262, 216, "step", 12, MUT))
    before = lab(static[-1][2]) if static else "[ ]"
    paths, ptimes, msgs, mtimes, counts, ctimes = [before], [0.0], [], [], [str(saved)], [0.0]
    for (kind, i, path, j), t in zip(evs, times):
        if lab(path) != paths[-1]:
            paths.append(lab(path))
            ptimes.append(t)
        if kind == "take":
            msg = f"take {SNUMS[i]}"
        elif kind == "undo":
            msg = f"undo {SNUMS[i]}"
        elif kind == "leave":
            msg = "leave both 3s" if j - i == 2 else f"leave {SNUMS[i]}"
        else:
            msg = "save a copy"
        msgs.append((msg, LIME if kind == "save" else LW))
        mtimes.append(t)
        if kind == "save":
            saved += 1
            counts.append(str(saved))
            ctimes.append(t)
    body.append(swap_text(92, 246, paths, ptimes, fs=18))
    for k, ((m, col), t) in enumerate(zip(msgs, mtimes)):
        el = bold(262, 245, m, 15, col, cls="fade", d=t)
        body.append(g("out", mtimes[k + 1] - 0.05, el) if k + 1 < len(msgs) else el)
    body.append(txt(100, 287, "saved", 13, MUT, "end"))
    body.append(swap_text(116, 288, counts, ctimes, fs=17, fill=LIME))
    body.append(bold(132, 287, "of 6", 13, MUT, "start"))
    body.append(bold(344, 287, cap, 13, LIME, "end", cls="fade", d=cap_t))
    return "\n".join(body)


def increasing(ts):
    assert all(b - a >= 0.18 for a, b in zip(ts, ts[1:])), [round(t, 2) for t in ts]
    return ts


C = card("First, everything")
EVA = STEPS[:CUT]
assert [k for k, *_ in EVA] == ["take", "take", "take", "save", "undo", "leave", "save", "undo", "leave", "take", "save", "undo", "leave", "save"]
s33, s3 = at(C, "save three three"), at(C, "save one three")
TA = increasing([at(C, "take the first"), at(C, "take the second"), at(C, "take eight"), at(C, "save all three"),
                 at(C, "undo eight"), s33 - 0.3, s33,
                 at(C, "undo the second"), at(C, "leave it"), at(C, "take eight", 0, 2), at(C, "save three eight"),
                 at(C, "undo eight", 0, 2), s3 - 0.3, s3])
figs["WalkTake"] = walk_card([], EVA, TA, "all four keep a 3", TA[-1] + 0.7)

C = card("Then leave three")
EVB = STEPS[CUT:]
assert [k for k, *_ in EVB] == ["undo", "leave", "take", "save", "undo", "leave", "save"]
leave8 = at(C, "leave eight")
TB = increasing([at(C, "go back"), at(C, "leave the first"), at(C, "take eight"), at(C, "save it"),
                 leave8, leave8 + 0.35, at(C, "save nothing")])
figs["WalkLeave"] = walk_card(EVA, EVB, TB, "all 6, once each", at(C, "six subsets"),
                              jump_t=at(C, "now jump"), cut_t=at(C, "the crossed out"))

# ---------- the code ----------
C = card("Take, undo")
CODE = overview("subsets_with_dup", [("nums = sorted", "n = len"), ("def decide", "decide(j)")])
assert len(CODE) == 13 and CODE[0].strip() == "nums = sorted(nums)" and CODE[12].strip() == "decide(j)", CODE
assert CODE[3].strip() == "if i == n:" and CODE[8].strip().startswith("path.pop()"), CODE
c_sort = at(C, "sort first")
c_look = at(C, "the function looks")
c_past = at(C, "past the end")
c_take = at(C, "otherwise it takes")
c_pop = at(C, "then it pops")
c_skip = at(C, "before going on")
Y0, LH = 4, 19
cd = [code_window(CODE, Y0, LH)]
cd.append(hl(Y0, LH, 0, 0, c_sort, c_look - 0.1))
cd.append(hl(Y0, LH, 2, 2, c_look, c_past - 0.1))
cd.append(hl(Y0, LH, 3, 5, c_past, c_take - 0.1))
cd.append(hl(Y0, LH, 6, 7, c_take, c_pop - 0.1))
cd.append(hl(Y0, LH, 8, 8, c_pop, c_skip - 0.1))
cd.append(hl(Y0, LH, 9, 12, c_skip))
figs["Code"] = "\n".join(cd)

# ---------- watch out ----------
C = card("Forget to sort")
w_next = at(C, "only checks")
w_383 = at(C, "in three eight three")
w_nothing = at(C, "nothing gets skipped")
w_all = at(C, "all eight groups")
w_rep = at(C, "repeats and all")
w_sort = at(C, "sort first", 0, 1)
ns = [row3(10, ["on"] * 3)]
ns.append(g("fade", w_next, ring(XS3[0] - 24, 10, 48, 44, LIME, 3) + ring(XS3[1] - 24, 10, 48, 44, LW, 3)))
ns.append(bold(145, 76, "3 ≠ 8", 15, LW, cls="fade", d=w_383, code=True))
ns.append(bold(262, 76, "no skip", 14, CORAL, cls="fade", d=w_nothing))
for k, s in enumerate(BUG):
    x, y = 20 + 82 * (k % 4), 92 + 42 * (k // 4)
    ns.append(cell(x, y, 74, 34, lab(s), "on", 14, "pop", w_all + 0.1 * k))
    if k in DUPS:
        ns.append(g("fade", w_rep, cell(x, y, 74, 34, lab(s), "bad", 14)))
ns.append(g("fade", w_rep + 0.3, bold(180, 196, "[8,3] is [3,8] again, [3] twice", 14, CORAL)))
ns.append(g("up", w_sort, panel(16, 212, 328, 48, LIME, rx=12) + bold(180, 242, "nums = sorted(nums)", 15, LIME, code=True)))
ns.append(caption("Equal numbers must be neighbours.", w_sort + 0.7, y=288, fs=14))
figs["NoSort"] = "\n".join(ns)

# ---------- the loop form ----------
C = card("A loop can skip")
LOOPC = overview("subsets_start_index", [("def choose", "path.pop()")])
assert len(LOOPC) == 8 and LOOPC[3].strip().startswith("if i > start"), LOOPC
l_loop = at(C, "with a loop")
l_save = at(C, "save the path")
l_step = at(C, "at one step")
l_once = at(C, "start only once")
l_second = at(C, "so the second three")
l_still = at(C, "it can still")
l_deep = at(C, "one step deeper")
lf = [code_window(LOOPC, 4, 18, fs=12)]
lf.append(hl(4, 18, 2, 2, l_loop, l_save - 0.1))
lf.append(hl(4, 18, 1, 1, l_save, l_step - 0.1))
lf.append(hl(4, 18, 3, 4, l_once, l_still - 0.1))
lf.append(hl(4, 18, 5, 6, l_still))


def mini(y, states, marks, label, t, mt):
    out = [g("fade", t, txt(16, y + 20, label, 13, LW, "start"))]
    for k in range(3):
        x = 170 + 60 * k
        if states[k] is None:
            out.append(g("fade", t, f'<rect x="{x}" y="{y}" width="34" height="30" rx="5" fill="none" stroke="{MID}" stroke-width="2"/>'))
            continue
        out.append(g("fade", t, cell(x, y, 34, 30, SNUMS[k], "on", 16)))
        col, m = (LIME, "✓") if marks[k] else (CORAL, "✗")
        out.append(bold(x + 46, y + 21, m, 16, col, cls="fade", d=mt[k]))
    return "".join(out)


lf.append(mini(198, [3, 3, 8], [True, False, True], "first pick:", l_step, [l_once, l_second + 0.4, l_once + 0.5]))
lf.append(mini(236, [None, 3, 8], [None, True, True], "after the first 3:", l_still, [0, l_deep, l_deep + 0.4]))
lf.append(bold(180, 290, "same six subsets", 14, LIME, cls="fade", d=l_deep + 1.0))
figs["LoopForm"] = "\n".join(lf)

# ---------- the cost ----------
C = card("About two calls")
k_ten = at(C, "take ten numbers")
k_old = at(C, "two thousand and forty seven")
k_two = at(C, "about two calls", 0, 2)
k_21 = at(C, "just twenty one")
k_485 = at(C, "four hundred and eighty five")
k_none = at(C, "with no repeats")
k_diff = at(C, "really is different")
BW = 262
cs = [txt(16, 20, "calls, ten numbers", 14, LW, "start", cls="fade", d=k_ten),
      f'<g class="fade" style="--d:{k_old:.2f}s"><rect x="190" y="10" width="11" height="11" rx="2" fill="{CORAL}"/>' + txt(206, 20, "in or out", 12, MUT, "start") + "</g>",
      f'<g class="fade" style="--d:{k_two:.2f}s"><rect x="276" y="10" width="11" height="11" rx="2" fill="{LIME}"/>' + txt(292, 20, "jumping", 12, MUT, "start") + "</g>"]
for i, (name, new, t) in enumerate(zip(["ten sevens", "five pairs", "no repeats"], NEW_CALLS, [k_21, k_485, k_none])):
    y = 36 + 70 * i
    cs.append(bold(16, y + 10, name, 14, LW, "start", cls="fade", d=k_old + 0.15 * i))
    for n_, (v, col, tt) in enumerate([(OLD_CALLS, CORAL, k_old + 0.15 * i), (new, LIME, t)]):
        yy = y + 18 + 20 * n_
        bw = max(3, round(BW * v / OLD_CALLS, 2))
        cs.append(f'<rect class="grow" style="--d:{tt:.2f}s" x="16" y="{yy}" width="{bw:g}" height="15" rx="{3 if bw > 8 else 1}" fill="{col}"/>')
        cs.append(bold(344, yy + 13, f"{v:,}", 14, col, "end", cls="fade", d=tt))
cs.append(txt(180, 262, "bars to scale", 12, MUT, cls="fade", d=k_old))
cs.append(caption("With repeats, the savings are huge.", k_diff, y=288, fs=14))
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
