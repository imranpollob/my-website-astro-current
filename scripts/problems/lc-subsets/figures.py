"""Generate the lc-subsets short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-subsets/figures.py src/components/shorts/figures/lc-subsets
Walk timings come from public/shorts/lc-subsets/audio/manifest.json when it exists;
before narration they are estimated from word positions.
The YAML is read from src/content/shorts/, or from the SHORT_YAML environment variable
(used while the short is still a draft, so the shared dev server never sees a half-made short).
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (decide_calls, decide_trace, order_count, order_trace, subsets,  # noqa: E402
                      subsets_bits, subsets_loop, subsets_no_copy)

OUT = sys.argv[1]
SLUG = "lc-subsets"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

NUMS = [4, 7, 9]
ALL = subsets(NUMS)
assert ALL == [[4, 7, 9], [4, 7], [4, 9], [4], [7, 9], [7], [9], []]
BUILT = order_trace(NUMS)
assert len(BUILT) == 16 and sum(new for _, new in BUILT) == 8
assert sum(sorted(p) == NUMS for p, _ in BUILT) == 6
LOOP = subsets_loop(NUMS)
BITS = subsets_bits(NUMS)
assert BITS[5] == [4, 9]
assert subsets_no_copy(NUMS) == [[]] * 8
ORDERS10, CALLS10 = order_count(10), decide_calls(10)
assert (ORDERS10, CALLS10, 2 ** 10) == (9_864_101, 2_047, 1_024)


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
KW = {"def", "for", "in", "return", "if"}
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
XS3 = [110, 180, 250]   # centres of the three numbers


def num(k, y, state="on", w=48, h=44, fs=22, cls="", d=None, cx=None):
    cx = XS3[k] if cx is None else cx
    return cell(cx - w / 2, y, w, h, NUMS[k], state, fs, cls, d)


def grid(k, y0, w=80, h=38, gx=8, gy=10):
    return 8 + 2 + (k % 4) * (w + gx), y0 + (k // 4) * (h + gy)


# ---------- cover ----------
cv = [txt(180, 26, "nums", 14)]
cv += [num(k, 36) for k in range(3)]
cv.append(arrow_down(180, 92, 120))
for i, s in enumerate(sorted(ALL, key=lambda s: (len(s), s))):
    x, y = grid(i, 130)
    cv.append(cell(x, y, 80, 38, lab(s), "hit", 14))
cv.append(bold(180, 256, "8 subsets", 20, LW))
figs["Cover"] = "\n".join(cv)

# ---------- the problem ----------
C = card("List every subset")
t_nums = at(C, "a list of numbers")
t_keep = at(C, "keeps some of them")
t_drop = at(C, "drops the rest")
t_49 = at(C, "four and nine")
t_7 = at(C, "seven alone")
t_all = at(C, "return every one")
q = [txt(180, 22, "nums", 14, cls="fade", d=0.1)]
q += [num(k, 32, cls="pop", d=t_nums + 0.2 * k) for k in range(3)]
q.append(life(bold(180, 98, "keep some, drop the rest", 14, MUT), t_keep, t_49 - 0.1))
# example one: 4 and 9
ex1 = num(0, 32, "hit") + num(2, 32, "hit") + num(1, 32, "off")
q.append(life(ex1, t_49, t_7 - 0.15))
q.append(life(num(1, 32, "hit") + num(0, 32, "off") + num(2, 32, "off"), t_7))
for i, (s, t, what) in enumerate([((4, 9), t_49, "keep 4 and 9"), ((7,), t_7, "keep 7 only")]):
    y = 108 + 52 * i
    q.append(g("up", t + 0.35, panel(20, y, 320, 44) + txt(36, y + 27, what, 14, LW, "start") + cell(228, y + 6, 96, 32, lab(s), "hit", 15)))
q.append(g("fade", t_all, "".join(f'<rect x="{20 + 82 * i}" y="216" width="74" height="30" rx="6" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 4"/>'
                                  + bold(57 + 82 * i, 236, "?", 15, MUT) for i in range(4))))
q.append(caption("Return all of them.", t_all + 0.5, y=280))
figs["TheQuestion"] = "\n".join(q)

# ---------- empty counts, order does not ----------
C = card("Empty counts")
t_none = at(C, "keeping nothing")
t_empty = at(C, "the empty one")
t_every = at(C, "keeping everything")
t_same = at(C, "four and nine is")
t_nf = at(C, "as nine and four")
t_once = at(C, "list it once")
e = []
for i, (what, s, t, t2) in enumerate([("keep nothing", (), t_none, t_empty), ("keep everything", NUMS, t_every, t_every + 0.5)]):
    y = 14 + 56 * i
    e.append(g("up", t, panel(20, y, 320, 46) + txt(36, y + 28, what, 14, LW, "start")))
    e.append(g("pop", t2, cell(226, y + 7, 100, 32, lab(s), "hit", 15)))
e.append(g("pop", t_same, cell(40, 150, 100, 44, "[4,9]", "hit", 18)))
second = cell(220, 150, 100, 44, "[9,4]", "on", 18)
e.append(g("pop", t_nf, second))
e.append(g("fade", t_nf + 0.5, bold(180, 181, "=", 26, LIME)))
e.append(g("fade", t_once, cell(220, 150, 100, 44, "[9,4]", "bad", 18) + line(230, 188, 310, 156, INK, 3)))
e.append(bold(90, 218, "listed", 14, LIME, cls="fade", d=t_once + 0.3))
e.append(bold(270, 218, "not again", 14, CORAL, cls="fade", d=t_once + 0.3))
e.append(caption("Which numbers matter, not their order.", t_once + 0.9, y=270, fs=14))
figs["EmptyAndOrder"] = "\n".join(e)

# ---------- the rules ----------
C = card("At most ten numbers")
t_ten = at(C, "at most ten numbers")
t_diff = at(C, "no two are equal")
t_rep = at(C, "never make a repeat")
t_small = at(C, "ten numbers is small")
t_order = at(C, "in any order")
TEN = [-10, -7, -3, 0, 1, 4, 5, 7, 9, 10]
r = [txt(16, 24, "at most 10 numbers", 14, LW, "start", cls="fade", d=t_ten),
     txt(344, 24, "from -10 to 10", 13, MUT, "end", cls="fade", d=t_ten + 0.4)]
r += [cell(16 + 33 * k, 34, 31, 34, v, "on", 13, "pop", t_ten + 0.1 * k) for k, v in enumerate(TEN)]
rows = [("✓", "all different", t_diff), ("✓", "so equal numbers make no repeats", t_rep),
        ("✓", "at most 1,024 subsets: list them all", t_small), ("✓", "answers in any order", t_order)]
for k, (mark, msg, t) in enumerate(rows):
    y = 84 + 48 * k
    r.append(g("up", t, panel(16, y, 328, 40) + bold(34, y + 26, mark, 17, LIME, "start") + bold(58, y + 26, msg, 14, LW, "start")))
figs["Rules"] = "\n".join(r)

# ---------- think first ----------
C = card("What must you choose")
t_one = at(C, "only the number four")
t_two_sub = at(C, "there are two subsets")
t_nothing = at(C, "nothing or four")
t_47 = at(C, "now take four and seven")
t_try = at(C, "try to list them")
t_choose = at(C, "what did you have to choose")
th = [txt(16, 24, "only 4", 14, LW, "start", cls="fade", d=t_one),
      cell(100, 34, 44, 40, 4, "on", 20, "pop", t_one),
      g("fade", t_two_sub, txt(196, 59, "2 subsets:", 14, MUT, "middle")),
      cell(240, 37, 46, 34, "[ ]", "hit", 14, "pop", t_nothing),
      cell(294, 37, 46, 34, "[4]", "hit", 14, "pop", t_nothing + 0.6),
      line(16, 96, 344, 96, MID, 2),
      txt(16, 122, "4 and 7", 14, LW, "start", cls="fade", d=t_47)]
for k, v in enumerate((4, 7)):
    x = 108 + 90 * k
    th.append(cell(x, 134, 54, 50, v, "on", 24, "pop", t_47 + 0.25 * k))
    th.append(g("pop", t_choose + 0.25 * k, f'<circle cx="{x + 27}" cy="208" r="15" fill="none" stroke="{LIME}" stroke-width="2"/>' + bold(x + 27, 214, "?", 17, LIME)))
th.append(bold(180, 244, "how many subsets?", 15, LW, cls="fade", d=t_try))
th.append(caption("What do you choose, and how often?", t_choose + 0.6, y=280))
figs["ThinkFirst"] = "\n".join(th)

# ---------- the obvious way: grow any ----------
C = card("Add any unused number")
t_start = at(C, "start with an empty list")
t_a4 = at(C, "add four")
t_a7 = at(C, "then seven")
t_a9 = at(C, "then nine")
t_back = at(C, "back up")
t_b9 = at(C, "add nine before seven")
t_save = at(C, "save it")
assert [p for p, _ in BUILT[:6]] == [(), (4,), (4, 7), (4, 7, 9), (4, 9), (4, 9, 7)]
POS = {(): (180, 28), (4,): (180, 88), (4, 7): (100, 154), (4, 7, 9): (100, 220), (4, 9): (260, 154), (4, 9, 7): (260, 220)}
ts = {(): t_start, (4,): t_a4, (4, 7): t_a7, (4, 7, 9): t_a9, (4, 9): t_b9, (4, 9, 7): max(t_b9 + 1.0, t_b9 + 0.9)}
gr = []
for p, (x, y) in POS.items():
    if p:
        px, py = POS[p[:-1]]
        gr.append(line(px, py + 17, x, y - 17, MUT, 2.5, "draw", ts[p] - 0.15))
        mx, my = (px + x) / 2, (py + y) / 2
        side = -1 if x < px or (x == px and p != (4, 7, 9)) else 1
        gr.append(bold(mx + side * 8, my + 5, f"+{p[-1]}", 14, LIME, "end" if side < 0 else "start", cls="fade", d=ts[p]))
    gr.append(g("pop", ts[p], cell(x - 42, y - 17, 84, 34, lab(p), "on", 15)))
    gr.append(g("fade", t_save + 0.12 * list(POS).index(p), f'<circle cx="{x + 42}" cy="{y - 15}" r="9" fill="{LIME}"/>' + bold(x + 42, y - 10.5, "✓", 12, G)))
back = (f'<path d="M126 216 Q180 176 180 112" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="6 5"/>'
        f'<path d="M180 108 l-6 10 h12 z" fill="{CORAL}"/>' + bold(180, 250, "back up to [4]", 14, CORAL))
gr.append(life(back, t_back, t_b9 + 0.6))
gr.append(caption("Every list on the way is saved.", t_save + 0.7, y=280))
figs["GrowAny"] = "\n".join(gr)

# ---------- sixteen lists ----------
C = card("Sixteen lists")
t_every = at(C, "for every first pick")
t_16 = at(C, "sixteen lists", 0, 2)
t_47 = at(C, "four then seven")
t_74 = at(C, "seven then four")
t_sortl = at(C, "sort each list")
t_drop = at(C, "drop the repeats")
sx = []
step = max(0.06, (t_16 - t_every) / 15)


def spot(k):
    return grid(k, 8, h=40, gy=10)


for k, (p, new) in enumerate(BUILT):
    x, y = spot(k)
    sx.append(cell(x, y, 80, 40, lab(p), "on", 14, "pop", t_every + step * k))
for p, t in (((4, 7), t_47), ((7, 4), t_74)):
    x, y = spot([b for b, _ in BUILT].index(p))
    sx.append(life(ring(x, y, 80, 40, LIME, 3), t, t_drop))
dups = [k for k, (_, new) in enumerate(BUILT) if not new]
assert len(dups) == 8
for i, k in enumerate(dups):
    x, y = spot(k)
    sx.append(g("fade", t_drop + 0.12 * i, cell(x, y, 80, 40, lab(BUILT[k][0]), "bad", 14) + line(x + 8, y + 32, x + 72, y + 8, INK, 2)))
sx.append(life(bold(180, 232, "sorted, 7 then 4 is 4 then 7", 14, MUT), t_sortl, t_drop + 0.8))
sx.append(bold(180, 232, "8 kept, 8 thrown away", 16, LW, cls="fade", d=t_drop + 1.2))
sx.append(caption("Correct, but half the work is waste.", t_drop + 1.7, y=272, color=CORAL))
figs["SixteenLists"] = "\n".join(sx)

# ---------- cost of every order ----------
C = card("One subset is built")
t_six = at(C, "built six times")
t_each = at(C, "once for each order")
t_tenn = at(C, "with ten numbers")
t_1024 = at(C, "one thousand and twenty four")
t_mil = at(C, "almost ten million")
orders = [p for p, _ in BUILT if len(p) == 3]
assert len(orders) == 6
oc = []
for i, p in enumerate(orders):
    x, y = 17 + 112 * (i % 3), 10 + 42 * (i // 3)
    oc.append(cell(x, y, 102, 34, lab(p), "on", 15, "pop", t_six + 0.18 * i))
oc.append(g("fade", t_each, arrow_down(180, 92, 112) + cell(110, 116, 140, 34, "one subset", "hit", 15)))
oc.append(line(16, 164, 344, 164, MID, 2))
oc.append(txt(180, 184, "ten numbers", 13, MUT, cls="fade", d=t_tenn))
oc.append(txt(16, 206, "subsets", 13, LW, "start", cls="fade", d=t_1024))
oc.append(bold(344, 206, "1,024", 15, LIME, "end", cls="fade", d=t_1024))
oc.append(f'<rect class="grow" style="--d:{t_1024:.2f}s" x="16" y="212" width="3" height="14" rx="1" fill="{LIME}"/>')
oc.append(txt(16, 246, "lists built", 13, LW, "start", cls="fade", d=t_mil))
oc.append(bold(344, 246, f"{ORDERS10:,}", 15, CORAL, "end", cls="fade", d=t_mil))
oc.append(f'<rect class="grow" style="--d:{t_mil:.2f}s" x="16" y="252" width="328" height="14" rx="3" fill="{CORAL}"/>')
oc.append(txt(180, 286, "small bar drawn 3 px wide to be seen", 12, MUT, cls="fade", d=t_mil + 0.8))
figs["OrderCost"] = "\n".join(oc)

# ---------- the key idea ----------
C = card("Ask each number once")
t_order = at(C, "one fixed order")
t_each = at(C, "for each one")
t_in = at(C, "in or out", 0, 2)
t_out = at(C, "in or out", 2, 2)
t_pat = at(C, "this is the subsets pattern")
t_copy = at(C, "solved this by copying")
t_follow = at(C, "here we follow")
ak = [txt(180, 18, "one fixed order", 13, MUT, cls="fade", d=t_order)]
ak += [num(k, 42) for k in range(3)]
for k in range(2):
    ak.append(g("fade", t_order + 0.3 + 0.3 * k, bold((XS3[k] + XS3[k + 1]) / 2, 70, "→", 17, LIME)))
tri = f'<path d="M{XS3[0]} 38 l-7 -11 h14 z" fill="{LIME}"/>'
pointer = f'<g class="move" style="--d:{t_each + 0.6:.2f}s;--dx:-70px;--dy:0px"><g class="move" style="--d:{t_each + 1.5:.2f}s;--dx:-70px;--dy:0px"><path d="M{XS3[2]} 38 l-7 -11 h14 z" fill="{LIME}"/></g></g>'
ak.append(g("fade", t_each, pointer))
for k in range(3):
    ak.append(g("pop", t_in + 0.15 * k, cell(XS3[k] - 28, 96, 56, 28, "in", "hit", 14, rx=14)))
    ak.append(g("pop", t_out + 0.15 * k, cell(XS3[k] - 28, 132, 56, 28, "out", "off", 14, rx=14)))
ak.append(g("pop", t_pat, panel(36, 176, 288, 70, LIME, rx=14) + bold(180, 206, "the subsets pattern", 20, LIME)
            + txt(180, 231, "Coding Patterns, part 11", 14, LW)))
ak.append(life(bold(180, 276, "there: copy the list. here: follow each choice", 12, MUT), t_copy))
figs["AskEach"] = "\n".join(ak)

# ---------- why it works ----------
C = card("Each subset has one set")
t_three = at(C, "three questions")
t_eight = at(C, "eight sets of answers")
t_yes = at(C, "yes no yes", 0)
t_no = at(C, "yes no yes", 1)
t_yes2 = at(C, "yes no yes", 2)
t_49 = at(C, "gives four and nine")
t_noother = at(C, "no other answers")
t_none = at(C, "so no subset is missed")
os_ = []
for k in range(3):
    cx = XS3[k]
    os_.append(g("pop", t_three + 0.2 * k, txt(cx, 22, f"{NUMS[k]} in?", 15, LW, weight="600") + num(k, 30, w=44, h=38, fs=20)))
for k, (ans, t, st) in enumerate([("yes", t_yes, "hit"), ("no", t_no, "off"), ("yes", t_yes2, "hit")]):
    os_.append(g("pop", t, cell(XS3[k] - 30, 76, 60, 30, ans, st, 14, rx=15)))
os_.append(g("fade", t_49, arrow_down(180, 112, 130) + cell(130, 134, 100, 34, "[4,9]", "hit", 17)))
os_.append(g("up", t_noother, panel(16, 180, 328, 38) + txt(32, 204, "yes, yes, yes", 14, LW, "start") + txt(216, 204, "→", 15, MUT)
             + cell(238, 184, 92, 30, "[4,7,9]", "on", 14)))
os_.append(bold(180, 248, "2 × 2 × 2 = 8 subsets", 19, LW, code=True, cls="fade", d=t_eight))
os_.append(caption("One set of answers, one subset.", t_none, y=282))
figs["OneSet"] = "\n".join(os_)

# ---------- the walk: decisions as a tree ----------
LEAF = [26 + 44 * k for k in range(8)]
YS = [30, 78, 126, 180]


def key_x(key):
    """key is the string of choices so far, 1 = in, 0 = out. In goes left."""
    lo, hi = 0, 7
    for ch in key:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if ch == "1" else (mid + 1, hi)
    return (LEAF[lo] + LEAF[hi]) / 2


def key_path(key):
    return [NUMS[i] for i, ch in enumerate(key) if ch == "1"]


def node(key, state):
    x, y = key_x(key), YS[len(key)]
    s = key_path(key)
    label = ",".join(map(str, s)) if s else "[ ]"
    w = 40 if len(key) == 3 else 44
    fill, ink = {"new": (LW, G), "leaf": (LIME, G)}[state]
    return (f'<rect x="{x - w / 2:g}" y="{y - 13}" width="{w}" height="26" rx="{13 if len(key) < 3 else 5}" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + 4.4:g}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{ink}">{label}</text>')


STEPS = []   # (kind, i, path, key after the step)
key = ""
for kind, i, path in decide_trace(NUMS):
    if kind == "in":
        key += "1"
    elif kind == "out":
        key += "0"
    elif kind == "undo":
        key = key[:i]
    else:
        key = key[:i]
    assert key_path(key) == list(path), (kind, i, path, key)
    STEPS.append((kind, i, path, key))
CUT = next(n for n, s in enumerate(STEPS) if s[0] == "undo" and s[1] == 0)


def tree(static, evs, times):
    """static steps happened before this card; evs happen at times."""
    place, leaf, lit_out = {}, {}, {}
    for n, (step, t) in enumerate([(s, -1.0) for s in static] + list(zip(evs, times))):
        kind, i, path, key = step
        if kind in ("in", "out"):
            place[key] = t
        elif kind == "save":
            leaf[key] = t
        else:                       # undo: every edge below node i stops being lit
            for child in place:
                if len(child) > len(key) and child.startswith(key) and child not in lit_out:
                    lit_out[child] = t
    out = []
    # ghost tree
    for depth in range(1, 4):
        for m in range(2 ** depth):
            key = format(m, f"0{depth}b")
            out.append(line(key_x(key[:-1]), YS[depth - 1], key_x(key), YS[depth], MID, 2))
            w = 40 if depth == 3 else 44
            out.append(f'<rect x="{key_x(key) - w / 2:g}" y="{YS[depth] - 13}" width="{w}" height="26" rx="{13 if depth < 3 else 5}" fill="{G}" stroke="{MID}" stroke-width="2"/>')
    for key, t in place.items():
        x1, y1, x2, y2 = key_x(key[:-1]), YS[len(key) - 1], key_x(key), YS[len(key)]
        col = LIME if key[-1] == "1" else LW
        out.append(life(line(x1, y1, x2, y2, MUT, 2), t))
        if t >= 0:
            lit = line(x1, y1, x2, y2, col, 4, "draw", t)
            out.append(g("out", lit_out[key], lit) if key in lit_out else lit)
    out.append(node("", "new"))
    for key, t in place.items():
        state = "new"
        if len(key) == 3:
            if key in leaf and leaf[key] < 0:
                out.append(node(key, "leaf"))
            else:
                out.append(g("pop", t, node(key, "new")))
                if key in leaf:
                    out.append(g("pop", leaf[key], node(key, "leaf")))
        else:
            out.append(life(node(key, state), t, None, "pop"))
    for depth, v in enumerate(NUMS):
        out.append(bold(8, (YS[depth] + YS[depth + 1]) / 2 + 5, f"{v}?", 13, MUT, "start"))
    out.append(txt(8, 20, "left: take it", 12, LIME, "start"))
    out.append(txt(352, 20, "right: skip it", 12, LW, "end"))
    return out


def thin(ms, gap=0.7):
    """Drop the less important of two step messages that come closer than gap."""
    ms = list(ms)
    while True:
        close = [k for k in range(len(ms) - 1) if ms[k + 1][0] - ms[k][0] < gap]
        if not close:
            return [m[:3] for m in ms]
        k = close[0]
        del ms[k if ms[k][3] <= ms[k + 1][3] else k + 1]


def walk_card(static, evs, times, cap, cap_t):
    body = tree(static, evs, times)
    saved = sum(k == "save" for k, *_ in static)
    body.append(panel(8, 202, 344, 62))
    body.append(txt(92, 219, "path", 12, MUT))
    body.append(txt(266, 219, "step", 12, MUT))
    before = lab(static[-1][2]) if static else "[ ]"
    paths, ptimes, msgs, mtimes, counts, ctimes = [before], [0.0], [], [], [str(saved)], [0.0]
    for (kind, i, path, key), t in zip(evs, times):
        if lab(path) != paths[-1]:
            paths.append(lab(path))
            ptimes.append(t)
        msg = {"in": f"take {NUMS[i] if i < 3 else ''}", "out": f"skip {NUMS[i] if i < 3 else ''}",
               "undo": f"undo {NUMS[i] if i < 3 else ''}", "save": "save a copy"}[kind]
        msgs.append((msg, LIME if kind == "save" else LW))
        mtimes.append(t)
        if kind == "save":
            saved += 1
            counts.append(str(saved))
            ctimes.append(t)
    body.append(swap_text(92, 248, paths, ptimes, fs=18))
    shown = thin([(t, m, col, {"save a copy": 2, "undo": 0}.get(m.split()[0] if m != "save a copy" else m, 1))
                  for (m, col), t in zip(msgs, mtimes)])
    for k, (t, m, col) in enumerate(shown):
        el = bold(266, 247, m, 16, col, cls="fade", d=t)
        body.append(g("out", shown[k + 1][0] - 0.3, el) if k + 1 < len(shown) else el)
    body.append(txt(150, 287, "saved", 13, MUT, "end"))
    body.append(swap_text(166, 288, counts, ctimes, fs=17, fill=LIME))
    body.append(bold(182, 287, "of 8", 13, MUT, "start"))
    if cap:
        body.append(bold(344, 287, cap, 13, LIME, "end", cls="fade", d=cap_t))
    return "\n".join(body)


def spread(anchors, n):
    """anchors: {index: time}; fill the other indexes evenly, keeping order."""
    idx = sorted(anchors)
    assert idx[0] == 0 and idx[-1] == n - 1, idx
    ts = [None] * n
    for a, b in zip(idx, idx[1:]):
        for k in range(a, b + 1):
            ts[k] = anchors[a] + (anchors[b] - anchors[a]) * (k - a) / (b - a)
    assert all(y - x >= 0.18 for x, y in zip(ts, ts[1:])), [round(t, 2) for t in ts]
    return ts


C = card("First, every subset")
EVA = STEPS[:CUT]
assert [k for k, *_ in EVA] == ["in", "in", "in", "save", "undo", "out", "save", "undo", "out", "in", "save", "undo", "out", "save"]
TA = [at(C, "take four"), at(C, "take seven"), at(C, "take nine"), at(C, "save it"),
      at(C, "undo nine"), at(C, "skip it"), at(C, "save four and seven"),
      at(C, "go back"), at(C, "skip seven"), at(C, "take nine", 0, 2), at(C, "save four and nine"),
      at(C, "skip nine") - 0.3, at(C, "skip nine") + 0.1, at(C, "save four alone")]
assert all(b > a for a, b in zip(TA, TA[1:])), TA
figs["WalkWith"] = walk_card([], EVA, TA, "all four keep 4", TA[-1] + 0.7)

C = card("Then every subset")
EVB = STEPS[CUT:]
kinds = [(k, p) for k, _, p, _ in EVB]
assert kinds[0] == ("undo", ()) and kinds[1] == ("out", ())
iB = {p: n for n, (k, p) in enumerate(kinds) if k == "save"}
assert list(iB) == [(7, 9), (7,), (9,), ()]
TB = spread({0: at(C, "go back"), 1: at(C, "skip four"), 2: at(C, "the same steps"),
             iB[(7, 9)]: at(C, "seven and nine"), iB[(7,)]: at(C, "seven alone"),
             iB[(9,)]: at(C, "nine alone"), iB[()]: at(C, "nothing at all")}, len(EVB))
figs["WalkWithout"] = walk_card(EVA, EVB, TB, "all 8, once each", at(C, "eight subsets"))

# ---------- the code ----------
C = card("Choose, explore")
CODE = fn_lines("subsets")
assert len(CODE) == 13 and CODE[4].strip() == "if i == len(nums):" and CODE[9].strip().startswith("path.pop()")
c_past = at(C, "past the last number")
c_add = at(C, "otherwise it adds")
c_pop = at(C, "then it pops")
c_again = at(C, "goes deeper again")
Y0, LH = 6, 19
cd = [code_window(CODE, Y0, LH)]
cd.append(hl(Y0, LH, 4, 6, c_past, c_add - 0.1))
cd.append(hl(Y0, LH, 7, 8, c_add, c_pop - 0.1))
cd.append(hl(Y0, LH, 9, 9, c_pop, c_again - 0.1))
cd.append(hl(Y0, LH, 10, 10, c_again))
figs["Code"] = "\n".join(cd)

# ---------- watch out ----------
C = card("Save a copy, not")
w_keep = at(C, "it keeps changing")
w_save = at(C, "save the list itself")
w_point = at(C, "all eight answers point")
w_end = at(C, "when the search ends")
w_empty = at(C, "every answer looks empty")
cp = [panel(8, 8, 344, 124, rx=12),
      g("fade", w_save - 0.2, bold(22, 34, "answers.append(path)", 14, CORAL, "start", code=True))]
for k in range(8):
    x, y = 20 + 82 * (k % 4), 48 + 40 * (k // 4)
    cp.append(g("pop", w_point + 0.08 * k, f'<rect x="{x}" y="{y}" width="74" height="32" rx="6" fill="{LW}"/>'))
    cp.append(life(txt(x + 37, y + 21, "→ path", 13, G, weight="600", code=True), w_point + 0.08 * k + 0.1, w_end + 0.08 * k))
    cp.append(g("fade", w_end + 0.1 + 0.08 * k, cell(x, y, 74, 32, "[ ]", "bad", 14)))
cp.append(g("up", w_empty, panel(8, 146, 344, 124, LIME, rx=12)))
cp.append(g("fade", w_empty + 0.3, bold(22, 172, "answers.append(path[:])", 14, LIME, "start", code=True)))
for k, s in enumerate(ALL):
    x, y = 20 + 82 * (k % 4), 186 + 40 * (k // 4)
    cp.append(cell(x, y, 74, 32, lab(s), "hit", 13, "pop", w_empty + 0.5 + 0.1 * k))
cp.append(caption("path[:] makes a copy.", w_empty + 1.5, y=290, fs=14))
figs["CopyPath"] = "\n".join(cp)

# ---------- the loop ----------
C = card("A loop can grow")
LP = fn_lines("subsets_loop")
assert len(LP) == 5 and LP[3].strip() == "answers += [s + [x] for s in answers]"
l_start = at(C, "start with just the empty")
l_each = at(C, "for each number")
l_two = at(C, "becomes two", 1)
l_four = at(C, "then four", 1)
l_eight = at(C, "then eight", 1)
born_t = [l_start] + [l_two] + [l_four] * 2 + [l_eight] * 4
lp = [code_window(LP, 4, 19)]
lp.append(hl(4, 19, 1, 1, l_start, l_each - 0.1))
lp.append(hl(4, 19, 2, 3, l_each))
for k, s in enumerate(LOOP):
    x, y = grid(k, 154, h=34, gy=8)
    lp.append(cell(x, y, 80, 34, lab(s), "hit", 14, "pop", born_t[k] + 0.07 * k))
lp.append(txt(150, 264, "answers:", 14, MUT, "end", cls="fade", d=l_start))
lp.append(swap_text(166, 265, ["1", "2", "4", "8"], [l_start, l_two, l_four, l_eight], fs=20, fill=LIME, anchor="start"))
lp.append(txt(180, 290, "+4, then +7, then +9", 13, MUT, cls="fade", d=l_eight + 0.5))
figs["Loop"] = "\n".join(lp)

# ---------- count in binary ----------
C = card("Or count from zero")
b_digit = at(C, "one binary digit")
b_count = at(C, "count from zero", 0, 2)
b_up = at(C, "shows up once")
b_five = at(C, "five is one")
b_keeps = at(C, "keeps four and nine")
bc = [txt(36, 22, "count", 13, MUT), txt(276, 22, "subset", 13, MUT)]
DX = [96, 140, 184]
bc += [g("pop", b_digit + 0.2 * k, cell(DX[k] - 17, 6, 34, 24, v, "on", 15)) for k, v in enumerate(NUMS)]
step = max(0.12, (b_up - b_count) / 7)
for m in range(8):
    y = 36 + 29 * m
    bits = format(m, "03b")
    assert [NUMS[i] for i in range(3) if bits[i] == "1"] == BITS[m]
    row = panel(12, y, 336, 26, rx=6) + bold(36, y + 18, str(m), 15, LW, code=True)
    row += "".join(cell(DX[i] - 17, y + 2, 34, 22, ch, "hit" if ch == "1" else "off", 14) for i, ch in enumerate(bits))
    row += txt(228, y + 18, "→", 14, MUT) + bold(276, y + 18, lab(BITS[m]), 14, LIME if BITS[m] else LW, code=True)
    bc.append(g("up", b_count + step * m, row))
bc.append(g("fade", b_five, ring(12, 36 + 29 * 5, 336, 26, LW, 2.5)))
for i in (0, 2):
    bc.append(g("fade", b_keeps, ring(DX[i] - 17, 6, 34, 24, LIME, 3, 7)))
bc.append(caption("Each code is one subset.", b_up + 0.2, y=288, fs=14))
figs["BinaryCount"] = "\n".join(bc)

# ---------- code for the counter ----------
C = card("A counter needs")
BC = fn_lines("subsets_bits")
assert len(BC) == 8 and BC[-2].strip() == "if code >> (n - 1 - i) & 1])"
k_count = at(C, "count through every code")
k_digit = at(C, "look at one digit")
k_shift = at(C, "a shift and")
k_keep = at(C, "keep the number")
cb = [code_window(BC, 4, 20)]
cb.append(hl(4, 20, 3, 3, k_count, k_digit - 0.1))
cb.append(hl(4, 20, 5, 5, k_digit, k_shift - 0.1))
cb.append(hl(4, 20, 6, 6, k_shift))
assert 4 + 7 * 20 + 56 == 200
cb.append(g("fade", k_shift, bold(16, 222, "code 5 = 101", 14, LW, "start", code=True)))
for i, (sh, v) in enumerate([(2, 4), (1, 7), (0, 9)]):
    bit = 5 >> sh & 1
    x = 16 + 112 * i
    body = panel(x, 232, 104, 56, LIME if bit else None)
    body += txt(x + 52, 252, f"5 >> {sh} & 1", 13, LW, code=True)
    body += bold(x + 52, 277, f"{bit}: {'keep' if bit else 'drop'} {v}", 14, LIME if bit else MUT)
    cb.append(g("up", k_shift + 0.4 + 0.5 * i, body))
figs["CodeBinary"] = "\n".join(cb)

# ---------- the cost ----------
C = card("From ten million")
k_ten = at(C, "take ten numbers")
k_mil = at(C, "almost ten million")
k_calls = at(C, "two thousand and forty seven")
k_ans = at(C, "one thousand and twenty four")
k_far = at(C, "no method can")
BARS = [("every order: lists built", ORDERS10, CORAL, k_mil),
        ("in or out: calls", CALLS10, LIME, k_calls),
        ("the answer: subsets", 2 ** 10, LW, k_ans)]
cs = [txt(180, 22, "ten numbers", 15, LW, weight="600", cls="fade", d=k_ten)]
for k, (name, v, col, t) in enumerate(BARS):
    y = 58 + 66 * k
    w = max(3, round(328 * v / ORDERS10, 2))
    cs.append(txt(16, y, name, 14, LW, "start", cls="fade", d=t))
    cs.append(bold(344, y, f"{v:,}", 16, col, "end", cls="fade", d=t))
    cs.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 8}" width="{w:g}" height="22" rx="{4 if w > 8 else 1}" fill="{col}"/>')
cs.append(txt(180, 254, "bars to scale, tiny ones drawn 3 px wide", 12, MUT, cls="fade", d=k_calls + 0.6))
cs.append(caption("Every subset must be written out.", k_far, y=282))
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
