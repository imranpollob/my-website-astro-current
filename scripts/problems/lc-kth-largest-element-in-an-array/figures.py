"""Generate the lc-kth-largest-element-in-an-array short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-kth-largest-element-in-an-array/figures.py src/components/shorts/figures/lc-kth-largest-element-in-an-array
An optional second argument is another YAML file to read (used to draw before the short's YAML exists).
Walk timings come from public/shorts/lc-kth-largest-element-in-an-array/audio/manifest.json when it exists;
before narration they are estimated from word positions. The walks replay the tested traces in solution.py.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (first_pick, kth_largest_heap, kth_largest_select, kth_largest_sort,  # noqa: E402
                      trace_heap, trace_select)

OUT = sys.argv[1]
SLUG = "lc-kth-largest-element-in-an-array"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

NUMS, K, PICKS = [5, 12, 3, 9, 14, 7, 9, 2], 4, [5, 12, 9]
ORDER = sorted(NUMS, reverse=True)
assert ORDER == [14, 12, 9, 9, 7, 5, 3, 2]
for fn in (kth_largest_sort, kth_largest_heap, kth_largest_select):
    assert fn(NUMS, K) == 9
HEAP = trace_heap(NUMS, K)
_picks = iter(PICKS)
ROUNDS = trace_select(NUMS, K, lambda nums: next(_picks))
assert [r[6] for r in ROUNDS] == ["bigger", "smaller", "equal"]
# where each original chip lands in the sorted row (equal values keep their order)
RANK = [0] * len(NUMS)
for place, i in enumerate(sorted(range(len(NUMS)), key=lambda i: -NUMS[i])):
    RANK[i] = place

# ---------- narration timings ----------
YAML_PATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES, DISPLAY = {}, {}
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
    return out


WORDS = load_words()
if WORDS:
    missing = [n for n in DISPLAY if n not in WORDS]
    assert not missing, f"narration timings missing or stale for cards {missing}"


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


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK)}[state]
    return (f'<g><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=False, code=False):
    cls = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cls}"' if cls else ""
    if d is not None:
        a += f' style="--d:{d:.2f}s"'
    w = ' font-weight="600"' if bold else ""
    width = len(s) * fs * (0.6 if code else 0.53)
    left = {"middle": x - width / 2, "start": x, "end": x - width}[anchor]
    assert left >= 6 and left + width <= 354, (s, left, width)
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(s, d, y=282, color=LIME, fs=15):
    return txt(180, y, s, fs, color, cls="fade", d=d, bold=True)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def move(d, dx, dy, body):
    if not dx and not dy:
        return body
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{body}</g>'


def walk_path(draw, path):
    """path: [(None, (x, y)), (t1, (x1, y1)), ...]; draw(x, y) at the final place, nested moves back."""
    fx, fy = path[-1][1]
    el = draw(fx, fy)
    for k in range(len(path) - 1, 0, -1):
        (px, py), (t, (qx, qy)) = path[k - 1][1], path[k]
        el = move(t, px - qx, py - qy, el)
    return el


def swap_text(x, y, values, times, fs=15, fills=None, code=False):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    fills = fills or [LW] * len(values)
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        el = txt(x, y, v, fs, fills[k], cls="fade", d=t, bold=True, code=code)
        if k < len(values) - 1:
            el = g("out", times[k + 1] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)


def frame_box(x, y, w, h, color=LIME, sw=3, rx=8, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{sw}"{d}/>'


def panel(x, y, w, h, rx=12, color=P):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{color}"/>'


def line(x1, y1, x2, y2, color=LW, sw=2, dash=False):
    d = ' stroke-dasharray="4 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{sw}"{d}/>'


def bracket(x1, x2, y, color=MUT, up=False):
    t = -7 if up else 7
    return f'<path d="M{x1:g} {y - t:g} V{y:g} H{x2:g} V{y - t:g}" fill="none" stroke="{color}" stroke-width="2"/>'


def code_window(lines, y0=10, fs=13, lh=18, d0=0.2, marks=()):
    """lines: list of (indent_level, [(text, color), ...]). marks: (first line, line count, start, end)."""
    h = len(lines) * lh + 36
    assert y0 + h <= 296, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']
    top = y0 + 40
    for first, count, start, end in marks:
        el = g("fade", start, f'<rect x="14" y="{top + first * lh - 13}" width="332" height="{count * lh - 1}" rx="4" fill="{MID}"/>')
        out.append(g("out", end, el) if end else el)
    for i, (ind, parts) in enumerate(lines):
        y = top + i * lh
        assert 20 + 13 * ind + sum(len(t) for t, _ in parts) * fs * 0.6 < 348, parts
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.06 * i:.2f}s" x="{20 + 13 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


RX = lambda i: 10 + 43 * i          # the 8-number row
RW, RH = 38, 38
figs = {}

# ---------- Cover (final state) ----------
cv = [txt(180, 36, "k = 4: the 4th largest?", 19, LW, bold=True)]
for i, v in enumerate(NUMS):
    cv.append(g("pop", 0.2 + 0.07 * i, cell(RX(i), 76, RW, 46, v, "on", 19)))
cv.append(f'<path d="M180 136 V176 m-8 -9 l8 10 l8 -10" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
cv.append(g("pop", 1.2, cell(140, 190, 80, 66, 9, "hit", 36)))
cv.append(txt(180, 282, "8 numbers, no particular order", 14, MUT))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: line them up ----------
C = card("Find the fourth largest number.")
a_k = at(C, "and k is four")
a_line = at(C, "Line them up")
a_names = [at(C, "Fourteen,"), at(C, "twelve,"), at(C, "nine,", nth=1), at(C, "nine,", nth=2)]
a_fourth = at(C, "The number in fourth")
a_ans = at(C, "That is the answer")
tp = [txt(16, 26, "nums", 13, MUT, "start", cls="fade", d=0.3, code=True),
      txt(344, 26, "k = 4", 16, LW, "end", cls="fade", d=a_k, bold=True, code=True)]
for i, v in enumerate(NUMS):
    tp.append(g("pop", 0.3 + 0.08 * i, cell(RX(i), 38, RW, RH, v)))
tp.append(txt(16, 130, "largest first", 13, LIME, "start", cls="fade", d=a_line, bold=True))
for i, v in enumerate(NUMS):
    j = RANK[i]
    tp.append(g("fade", a_line, move(a_line + 0.15 + 0.08 * j, RX(i) - RX(j), 38 - 146, cell(RX(j), 146, RW, RH, v))))
for j, t in enumerate(a_names):
    tp.append(g("fade", t, frame_box(RX(j) - 2, 144, RW + 4, RH + 4, MUT, 2)))
tp += [txt(RX(j) + 19, 204, str(j + 1), 13, LIME if j == 3 else MUT, cls="fade", d=a_line + 1.0, bold=j == 3) for j in range(8)]
tp.append(txt(180, 224, "place", 13, MUT, cls="fade", d=a_line + 1.0))
tp.append(g("pop", a_fourth, frame_box(RX(3) - 4, 142, RW + 8, RH + 8, LIME, 4)))
tp.append(caption("4th largest = 9", a_ans, y=268, fs=19))
figs["TheProblem"] = "\n".join(tp)

# ---------- Equal numbers take their own places ----------
C = card("Equal numbers take their own places.")
b_twice = at(C, "Nine appears twice")
b_fill = at(C, "The two nines")
b_third, b_fourth = at(C, "third place"), at(C, "and fourth place")
b_skip = at(C, "We do not skip")
b_if, b_seven = at(C, "If we did"), at(C, "would be seven")
b_wrong = at(C, "and that is wrong")
ep = [txt(16, 24, "every number gets a place", 13, LIME, "start", bold=True)]
for j, v in enumerate(ORDER):
    ep.append(cell(RX(j), 36, RW, RH, v))
    if v == 9:
        ep.append(g("fade", b_twice, cell(RX(j), 36, RW, RH, v, "hit")))
    ep.append(txt(RX(j) + 19, 94, str(j + 1), 13, MUT))
ep.append(g("fade", b_third, frame_box(RX(2) - 3, 33, RW + 6, RH + 6)))
ep.append(g("fade", b_fourth, frame_box(RX(3) - 3, 33, RW + 6, RH + 6)))
ep.append(txt((RX(2) + RX(3) + RW) / 2, 116, "places 3 and 4", 14, LIME, cls="fade", d=b_fill + 0.3, bold=True))
ep.append(g("fade", b_skip, line(12, 138, 348, 138, MID, 2)))
ep.append(txt(16, 164, "if repeats were skipped", 13, CORAL, "start", cls="fade", d=b_if, bold=True))
distinct = sorted(set(NUMS), reverse=True)
assert distinct == [14, 12, 9, 7, 5, 3, 2]
for j, v in enumerate(distinct):
    ep.append(g("fade", b_if + 0.06 * j, cell(RX(j), 176, RW, RH, v, "off")))
    ep.append(txt(RX(j) + 19, 234, str(j + 1), 13, MUT, cls="fade", d=b_if + 0.06 * j))
ep.append(g("fade", b_seven, cell(RX(3), 176, RW, RH, 7, "bad")))
ep.append(caption("fourth would be 7  ✗", b_wrong, y=272, color=CORAL, fs=17))
figs["EachPlace"] = "\n".join(ep)

# ---------- The rules ----------
C = card("Up to a hundred thousand numbers.")
r_k = at(C, "k runs from")
r_val, r_rep = at(C, "Values lie"), at(C, "so many of them")
r_ask = at(C, "The statement also")
rl = [g("up", 0.4, panel(8, 8, 344, 46, 10) + txt(22, 37, "up to 100,000 numbers", 16, LW, "start", bold=True)),
      g("up", r_k, panel(8, 62, 344, 46, 10) + txt(22, 91, "1 ≤ k ≤ length of the list", 16, LW, "start", bold=True)),
      g("up", r_val, panel(8, 116, 344, 84, 10) + txt(22, 141, "values from −10,000 to 10,000", 14, LW, "start"))]
for i, v in enumerate([-7, 40, 40, -7, 40, 0, -7]):
    rl.append(g("pop", r_rep + 0.1 * i, cell(22 + 46 * i, 152, 40, 36, v, "hit" if v == 40 else ("on" if v == -7 else "off"), 15)))
rl.append(g("up", r_ask, panel(8, 214, 344, 72, 10) + txt(180, 244, "the statement's challenge:", 14, MUT)
            + txt(180, 272, "can you do it without sorting?", 16, LIME, bold=True)))
figs["Rules"] = "\n".join(rl)

# ---------- Think first ----------
C = card("Does everyone need to line up?")
h_name = at(C, "To name the fourth")
h_small = at(C, "which small number")
h_large = at(C, "how the large ones")
h_ask = at(C, "So how much")
hm = [txt(180, 30, "places 1 to 8, largest first", 14, MUT, cls="fade", d=h_name),
      txt(180, 56, "trade neighbours: is 4th still 9?", 14, LW, cls="fade", d=h_large + 1.4, bold=True)]
final = {0: 1, 1: 0, 6: 7, 7: 6}       # places that trade while the answer stays put
for j, v in enumerate(ORDER):
    to = final.get(j, j)
    t = h_large if j < 2 else h_small
    el = cell(RX(to), 100, RW, RH, v, "hit" if j == 3 else "on")
    if to != j:
        # the two traders pass above and below the row
        lift = -36 if to > j else 36
        el = walk_path(lambda x, y: cell(x, y, RW, RH, v), [(None, (RX(j), 100)), (t, ((RX(j) + RX(to)) / 2, 100 + lift)), (t + 0.5, (RX(to), 100))])
    hm.append(el)
hm += [txt(RX(j) + 19, 196, str(j + 1), 13, LIME if j == 3 else MUT, bold=j == 3) for j in range(8)]
hm.append(g("pop", h_name + 0.3, frame_box(RX(3) - 4, 96, RW + 8, RH + 8, LIME, 4)))
hm.append(txt((RX(6) + RX(7) + RW) / 2, 222, "who cares?", 13, MUT, cls="fade", d=h_small + 1.0, bold=True))
hm.append(txt((RX(0) + RX(1) + RW) / 2, 222, "who cares?", 13, MUT, cls="fade", d=h_large + 1.0, bold=True))
hm.append(caption("What must you really know?", h_ask, y=272, fs=18))
figs["HowMuch"] = "\n".join(hm)

# ---------- The obvious way: sort, then count to place k ----------
SORT_LINE = "sorted(nums, reverse=True)[k - 1]"
C = card("Sort everything, then read place k.")
s_sort = at(C, "Sort all eight")
s_step = at(C, "Then step along")
s_count = [at(C, "One,"), at(C, "two,"), at(C, "three,"), at(C, "four.", nth=1)]
s_read = at(C, "It reads nine")
s_fine = at(C, "Short, correct")
sw = [txt(16, 30, "nums", 13, MUT, "start", code=True)]
for i, v in enumerate(NUMS):
    sw.append(cell(RX(i), 42, RW, RH, v, "off"))
for i, v in enumerate(NUMS):
    j = RANK[i]
    sw.append(g("fade", s_sort, move(s_sort + 0.2 + 0.16 * j, RX(i) - RX(j), 42 - 128, cell(RX(j), 128, RW, RH, v))))
sw.append(txt(16, 116, "sorted, largest first", 13, LIME, "start", cls="fade", d=s_sort, bold=True))
ring = walk_path(lambda x, y: frame_box(x - 3, y - 3, RW + 6, RH + 6, LIME, 4),
                 [(None, (RX(0), 128))] + [(s_count[j], (RX(j), 128)) for j in range(1, 4)])
sw.append(g("fade", s_step, ring))
for j, t in enumerate(s_count):
    sw.append(txt(RX(j) + 19, 188, str(j + 1), 15, LIME, cls="fade", d=t, bold=True))
sw.append(g("pop", s_read, cell(RX(3), 128, RW, RH, 9, "hit")))
sw.append(g("up", s_fine, panel(20, 210, 320, 36, 8) + txt(180, 233, SORT_LINE, 13, LW, code=True)))
sw.append(caption("Correct ✓", s_fine + 0.4, y=278, fs=16))
figs["SortWalk"] = "\n".join(sw)

# ---------- The cost of sorting ----------
C = card("Sorting orders places nobody asked for.")
o_sort = at(C, "To sort a hundred")
o_many = at(C, "about one and a half")
o_one = at(C, "Yet we read")
o_waste = at(C, "The work of ordering")
heights = [(37 * i + 11) % 30 for i in range(30)]
assert sorted(heights) == list(range(30))
BX = lambda i: 16 + 11 * i
bar = lambda x, h, col: f'<rect x="{x}" y="{170 - 14 - h * 3.6:g}" width="9" height="{14 + h * 3.6:g}" rx="2" fill="{col}"/>'
sc = [g("out", o_sort + 0.6, "".join(bar(BX(i), h, LW) for i, h in enumerate(heights)))]
for j, h in enumerate(sorted(heights, reverse=True)):
    sc.append(g("fade", o_sort + 0.9 + 0.04 * j, bar(BX(j), h, LW)))
place = 14
sc.append(g("pop", o_one, bar(BX(place), 29 - place, LIME)))
sc.append(txt(BX(place) + 4, 188, "place k", 13, LIME, cls="fade", d=o_one, bold=True))
for j, h in enumerate(sorted(heights, reverse=True)):
    if j != place:
        sc.append(g("fade", o_waste + 0.02 * j, bar(BX(j), h, MID)))
sc.append(panel(20, 200, 320, 54, 10))
sc.append(txt(180, 222, "100,000 numbers, one sort:", 13, MUT, cls="fade", d=o_sort))
sc.append(txt(180, 244, "about 1,500,000 comparisons", 15, CORAL, cls="fade", d=o_many, bold=True))
sc.append(caption("all that order, for one place", o_waste + 0.4, y=280))
figs["SortCost"] = "\n".join(sc)

# ---------- the heap tree ----------
CW, CH = 46, 38
NODE = [(180, 90), (108, 154), (252, 154), (62, 218)]
corner = lambda p: (p[0] - CW / 2, p[1] - CH / 2)


def tree_links(color=MID, x0=0, y0=0):
    (a, b), (c, d), (e, f), (h, i) = NODE
    return "\n".join([line(a, b, c, d, color, 3), line(a, b, e, f, color, 3), line(c, d, h, i, color, 3)])


def slots():
    return "\n".join(f'<rect x="{x - CW / 2 - 3:g}" y="{y - CH / 2 - 3:g}" width="{CW + 6}" height="{CH + 6}" rx="8" fill="{P}"/>' for x, y in NODE)


# ---------- The key idea ----------
C = card("Keep only the best k.")
i_never = at(C, "We never needed")
i_four = at(C, "Keep those four")
i_top = at(C, "with the weakest")
i_new = at(C, "A new number")
i_pat = at(C, "This is the top")
final_heap = HEAP[-1][3]
assert final_heap == [9, 9, 14, 12]
ki = [txt(180, 26, "only the top 4 matter", 15, LW, cls="fade", d=i_never, bold=True),
      g("fade", i_four, tree_links() + slots())]
for k, v in enumerate(final_heap):
    ki.append(g("pop", i_four + 0.2 + 0.15 * k, cell(*corner(NODE[k]), CW, CH, v)))
ki.append(g("fade", i_top, cell(*corner(NODE[0]), CW, CH, 9, "hit") + frame_box(NODE[0][0] - 27, NODE[0][1] - 23, 54, 46)))
ki.append(txt(180, 58, "top: the weakest keeper", 13, LIME, cls="fade", d=i_top + 0.2, bold=True))
ki.append(g("fade", i_new, move(i_new + 0.2, 0, 40, cell(284, 72, CW, CH, "new", "on", 15))))
ki.append(g("fade", i_new + 0.6, f'<path d="M278 90 H214 m9 -7 l-9 7 l9 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'))
ki.append(txt(302, 130, "beat the top", 13, MUT, cls="fade", d=i_new + 0.6))
ki.append(txt(214, 214, "a min heap of 4", 14, MUT, "start", cls="fade", d=i_four + 0.6))
ki.append(g("up", i_pat, panel(16, 250, 328, 38, 10) + txt(180, 274, "Coding Patterns, Part 14: Top K Elements", 13, LIME, bold=True)))
figs["KeyIdea"] = "\n".join(ki)

# ---------- The heap walk ----------
C = card("Four keepers, and the weakest on top.")
w = {
    5: at(C, "Five,"), 12: at(C, "twelve,"), 3: at(C, "three and nine"), 9: at(C, "nine fill"),
}
w_rise = at(C, "three rises")
w_14, w_3out = at(C, "Fourteen beats"), at(C, "three is pushed", word=2)
w_7, w_5out = at(C, "Seven beats five"), at(C, "Seven beats five", word=2)
w_9b, w_7out = at(C, "Nine beats seven"), at(C, "Nine beats seven", word=2)
w_2, w_skip = at(C, "Two loses"), at(C, "so it is skipped", word=3)
w_top = at(C, "The top is nine")
INX = lambda i: (RX(i), 8)
OUTSPOT = (306, 62)


class Chip:
    def __init__(self, i):
        self.v, self.path = NUMS[i], [(None, INX(i))]
        self.appear = self.coral = self.gone = self.lime = None

    def go(self, pos, t):
        if self.path[-1][1] != pos:
            self.path.append((t, pos))


heap, chips = [], []


def enter(i, t):
    c = Chip(i)
    c.appear = t
    chips.append(c)
    return c


def swap(a, b, t):
    heap[a], heap[b] = heap[b], heap[a]
    heap[a].go(corner(NODE[a]), t)
    heap[b].go(corner(NODE[b]), t)


def push(i, t, t_up):
    c = enter(i, t - 0.15)
    heap.append(c)
    p = len(heap) - 1
    c.go(corner(NODE[p]), t)
    while p and heap[p].v < heap[(p - 1) // 2].v:
        swap(p, (p - 1) // 2, t_up)
        p = (p - 1) // 2
        t_up += 0.55


def replace(i, t_in, t_out):
    old = heap[0]
    old.coral = t_out - 0.1
    old.go(OUTSPOT, t_out + 0.15)
    old.gone = t_out + 0.9
    c = enter(i, t_in)
    heap[0] = c
    c.go(corner(NODE[0]), max(t_out + 0.3, t_in + 0.3))
    p = 0
    t = max(t_out + 0.3, t_in + 0.3) + 0.5
    while 2 * p + 1 < len(heap):
        k = 2 * p + 1
        if k + 1 < len(heap) and heap[k + 1].v < heap[k].v:
            k += 1
        if not heap[k].v < heap[p].v:
            break
        swap(p, k, t)
        p, t = k, t + 0.55
    return old.v


push(0, w[5], w[5])
push(1, w[12], w[12])
push(2, w[3], w_rise)
push(3, w[9], w[9] + 0.55)
assert [c.v for c in heap] == HEAP[3][3]
assert replace(4, w_14, w_3out) == 3 and [c.v for c in heap] == HEAP[4][3]
assert replace(5, w_7, w_5out) == 5 and [c.v for c in heap] == HEAP[5][3]
assert replace(6, w_9b, w_7out) == 7 and [c.v for c in heap] == HEAP[6][3]
skipped = enter(7, w_2)
skipped.go((262, 71), w_2 + 0.2)
skipped.coral = w_skip
skipped.go((306, 116), w_skip + 0.35)
skipped.gone = w_top - 0.2
assert HEAP[7][1] == "skip"

hw = [tree_links(), slots()]
for i, v in enumerate(NUMS):
    hw.append(cell(RX(i), 8, RW, 38, v, "off"))
    hw.append(g("out", [w[5], w[12], w[3], w[9], w_14, w_7, w_9b, w_2][i] - 0.15, cell(RX(i), 8, RW, 38, v)))
for c in chips:
    draw = lambda state: walk_path(lambda x, y: cell(x, y, CW if state else CW, CH, c.v, state or "on"), c.path)
    el = draw("on")
    if c.coral is not None:
        el += g("fade", c.coral, draw("bad"))
    el = g("fade", c.appear, el)
    if c.gone is not None:
        el = g("out", c.gone, el)
    hw.append(el)
hw.append(g("fade", w_top, frame_box(NODE[0][0] - 27, NODE[0][1] - 23, 54, 46)))
hw.append(txt(136, 95, "top", 14, LIME, "end", bold=True))
hw.append(swap_text(232, 214, ["filling: 4 places", "14 > 3: 3 is out", "7 > 5: 5 is out", "9 > 7: 7 is out", "2 < 9: skip"],
                    [w[5] - 0.1, w_14, w_7, w_9b, w_2], fs=15, fills=[MUT, LW, LW, LW, CORAL]))
hw.append(caption("top = 9 = the 4th largest", w_top + 0.3, y=276, fs=17))
figs["HeapWalk"] = "\n".join(hw)

# ---------- The heap keeps more order than we use ----------
C = card("The heap keeps order we never use.")
l_good, l_tiny = at(C, "The heap is"), at(C, "when k is tiny")
l_arr = at(C, "keeps its numbers")
l_log = at(C, "about log k")
l_ask = at(C, "Could we find")
hl = [tree_links(), slots()]
for k, v in enumerate(final_heap):
    hl.append(cell(*corner(NODE[k]), CW, CH, v, "hit" if k == 0 else "on"))
for k in (1, 2, 3):
    hl.append(g("fade", l_arr + 0.2 * k, cell(*corner(NODE[k]), CW, CH, final_heap[k], "off")))
hl.append(txt(180, 58, "the one we asked for", 13, LIME, cls="fade", d=l_arr, bold=True))
hl.append(txt(214, 214, "held in shape too", 13, MUT, "start", cls="fade", d=l_arr + 0.6))
hl.append(g("up", l_good, panel(8, 6, 344, 30, 8) + txt(180, 26, "good, and great for a tiny k ✓", 13, LIME, bold=True)))
hl.append(txt(180, 254, "each new number: up to about log k steps", 14, LW, cls="fade", d=l_log))
hl.append(caption("Find place 4 with no arranging?", l_ask, y=284, fs=17))
figs["HeapLimit"] = "\n".join(hl)

# ---------- A second idea: split around one number ----------
C = card("One number can find its own place.")
n_pick = at(C, "Pick any number")
n_big = at(C, "Send the bigger")
n_small = at(C, "and the smaller")
n_count = at(C, "Count the bigger")
n_sits = at(C, "where your pick")
n_nobody = at(C, "Nobody else")
n_name = at(C, "This method is")
rnd = ROUNDS[0]
layout = rnd[3] + [rnd[2]] + rnd[5]
assert layout == [12, 9, 14, 7, 9, 5, 3, 2]
si = [cell(RX(i), 20, RW, RH, v, "off") for i, v in enumerate(NUMS)]
used = set()
for i, v in enumerate(NUMS):
    j = next(j for j, x in enumerate(layout) if x == v and j not in used)
    used.add(j)
    if v == rnd[2]:
        el = cell(RX(j), 134, RW, RH, v, "hit")
        t = n_pick + 0.3
        chip_el = g("fade", n_pick, move(t + 0.3, RX(i) - RX(j), 20 - 134, el))
    else:
        t = (n_big if v > rnd[2] else n_small) + 0.1 * (j % 5)
        chip_el = g("fade", t, move(t + 0.1, RX(i) - RX(j), 20 - 134, cell(RX(j), 134, RW, RH, v)))
    si.append(chip_el)
si.append(g("pop", n_pick, frame_box(RX(0) - 3, 17, RW + 6, RH + 6)))
si.append(txt(RX(5) + 19, 120, "pick", 14, LIME, cls="fade", d=n_pick + 0.6, bold=True))
si.append(txt((RX(0) + RX(4) + RW) / 2, 120, "bigger", 14, LW, cls="fade", d=n_big, bold=True))
si.append(txt((RX(6) + RX(7) + RW) / 2, 120, "smaller", 14, LW, cls="fade", d=n_small, bold=True))
si.append(g("fade", n_count, bracket(RX(0), RX(4) + RW, 188, LW) + txt((RX(0) + RX(4) + RW) / 2, 208, "count: 5", 14, LW, bold=True)))
si.append(g("fade", n_sits, frame_box(RX(5) - 4, 130, RW + 8, RH + 8, LIME, 4)
            + txt(RX(5) + 19, 208, "place 6", 15, LIME, bold=True)))
si.append(txt(180, 236, "inside each side: any order", 13, MUT, cls="fade", d=n_nobody))
si.append(g("up", n_name, panel(56, 248, 248, 40, 10) + txt(180, 274, "quickselect", 18, LIME, bold=True, code=True)))
figs["SplitIdea"] = "\n".join(si)

# ---------- Why it works: three cases ----------
C = card("The counts say which side to keep.")
t_say = at(C, "Say five numbers")
t_4, t_4b = at(C, "If we want fourth"), at(C, "so drop the rest")
t_6, t_6b = at(C, "If we want sixth"), at(C, "the pick is it")
t_7, t_7b = at(C, "If we want seventh"), at(C, "so look for first")
SX = lambda i: 33 + 33 * i
ORDINAL = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th"]
tc = []
for row_i, (y, want, t, t2, label) in enumerate([
        (44, 4, t_4, t_4b, "want 4th: it is among the bigger"),
        (134, 6, t_6, t_6b, "want 6th: it is the pick"),
        (224, 7, t_7, t_7b, "want 7th: smaller side, k = 7 − 6 = 1")]):
    d0 = t_say if row_i == 0 else t - 0.2
    cells = ""
    for i in range(9):
        cells += cell(SX(i), y, 30, 30, ORDINAL[i], "hit" if i == 5 else "on", 12)
    tc.append(g("fade", d0, cells))
    keep = range(0, 5) if want == 4 else ([5] if want == 6 else range(6, 9))
    tc.append(g("fade", t2, "".join(cell(SX(i), y, 30, 30, ORDINAL[i], "off", 12) for i in range(9) if i not in keep)))
    tc.append(g("pop", t, frame_box(SX(want - 1) - 3, y - 3, 36, 36, LIME, 4)))
    tc.append(txt(180, y + 52, label, 14, LIME, cls="fade", d=t2, bold=True))
tc.append(txt((SX(0) + SX(4) + 30) / 2, 30, "5 bigger", 13, MUT, cls="fade", d=t_say, bold=True))
tc.append(txt(SX(5) + 15, 30, "pick", 13, LIME, cls="fade", d=t_say, bold=True))
tc.append(txt((SX(6) + SX(8) + 30) / 2, 30, "smaller", 13, MUT, cls="fade", d=t_say, bold=True))
figs["ThreeCases"] = "\n".join(tc)


# ---------- The three rounds ----------
PW = lambda j: 32 + 37 * j          # the 8 places ruler
PY = 232


def ruler(lo, hi):
    """The eight places of the whole list; places outside lo..hi are already ruled out."""
    out = [txt(16, PY - 8, "places in the whole list", 13, MUT, "start")]
    for j in range(8):
        out.append(cell(PW(j) - 14, PY, 32, 28, j + 1, "on" if lo <= j + 1 <= hi else "off", 14))
    out.append(frame_box(PW(K - 1) - 17, PY - 3, 38, 34, LIME, 3))
    return "\n".join(out)


def round_fig(n, t):
    nums, k, pick, bigger, equal, smaller, side = ROUNDS[n]
    m = len(nums)
    x0 = (360 - (m * 43 - 5)) / 2
    topx = lambda i: x0 + 43 * i
    counts = [len(bigger), equal, len(smaller)]
    widths = [max(c, 1) * 37 + 9 for c in counts]
    gap = 6
    left = (360 - sum(widths) - 2 * gap) / 2
    assert left >= 8, widths
    bx = [left, left + widths[0] + gap, left + widths[0] + widths[1] + 2 * gap]
    out = []
    names = ["bigger", "equal", "smaller"]
    for b in range(3):
        out.append(panel(bx[b], 112, widths[b], 50, 8))
        out.append(txt(bx[b] + widths[b] / 2, 106, names[b], 13, MUT, bold=True))
    filled = [0, 0, 0]
    pick_i = nums.index(pick)
    for i, v in enumerate(nums):
        b = 0 if v > pick else (2 if v < pick else 1)
        slot = bx[b] + 6 + 37 * filled[b]
        filled[b] += 1
        state = "hit" if i == pick_i else "on"
        out.append(cell(topx(i), 40, RW, 38, v, "off"))
        src = cell(topx(i), 40, RW, 38, v)
        out.append(g("out", t["drop"][i], src + (g("fade", t["pick"], cell(topx(i), 40, RW, 38, v, "hit")) if i == pick_i else "")))
        out.append(g("fade", t["drop"][i], move(t["drop"][i] + 0.05, topx(i) - slot + 2, 40 - 118, cell(slot, 118, 34, 38, v, state, 17))))
    assert filled == counts
    out.append(g("out", t["drop"][pick_i], g("fade", t["pick"], frame_box(topx(pick_i) - 3, 37, RW + 6, 44))))
    for b in range(3):
        if counts[b] == 0:
            out.append(txt(bx[b] + widths[b] / 2, 143, "0", 15, MUT, cls="fade", d=t["none"], bold=True, code=True))
    keep = {"bigger": 0, "equal": 1, "smaller": 2}[side]
    for b in range(3):
        if b != keep:
            out.append(g("fade", t["keep"], f'<rect x="{bx[b]:g}" y="112" width="{widths[b]:g}" height="50" rx="8" fill="{G}" opacity="0.72"/>'))
    out.append(g("pop", t["keep"], frame_box(bx[keep] - 2, 110, widths[keep] + 4, 54, LIME, 4)))
    return out


def ruler_update(before, after, t_rule):
    out = [ruler(*before)]
    gone = [j for j in range(before[0] - 1, before[1]) if not after[0] <= j + 1 <= after[1]]
    out.append(g("fade", t_rule, "".join(cell(PW(j) - 14, PY, 32, 28, j + 1, "off", 14) for j in gone if j != K - 1)))
    return out


# round one
C = card("Round one: keep the bigger side.")
v_want = at(C, "We want the fourth")
v_pick = at(C, "Pick five")
v_b = [at(C, "Twelve,"), at(C, "nine,", nth=1), at(C, "fourteen,"), at(C, "seven and"), at(C, "nine are")]
v_s = [at(C, "Three and two"), at(C, "and two", word=1)]
v_five = at(C, "Five numbers are")
v_keep = at(C, "so keep only")
drop = {5: v_keep, 12: v_b[0], 3: v_s[0], 14: v_b[2], 7: v_b[3], 2: v_s[1]}
times = []
nine_seen = 0
for v in NUMS:
    if v == 9:
        times.append([v_b[1], v_b[4]][nine_seen])
        nine_seen += 1
    else:
        times.append(drop[v])
times[0] = v_pick + 0.5
r1 = [txt(16, 24, "want place 4", 15, LW, "start", cls="fade", d=v_want, bold=True),
      txt(344, 24, "pick 5", 15, LIME, "end", cls="fade", d=v_pick, bold=True)]
r1 += round_fig(0, dict(pick=v_pick, drop=times, keep=v_keep, none=v_keep))
r1 += ruler_update((1, 8), (1, 5), v_keep + 0.3)
r1.append(txt(180, 190, "5 bigger, and we want 4th", 14, LW, cls="fade", d=v_five, bold=True))
r1.append(caption("keep the bigger side, k stays 4", v_keep + 0.4, y=284))
figs["WalkRoundOne"] = "\n".join(r1)

# round two
C = card("Round two: drop places, and lower k.")
u_five = at(C, "Five numbers remain")
u_pick = at(C, "Pick twelve")
u_14 = at(C, "Only fourteen")
u_12 = at(C, "and twelve takes")
u_two = at(C, "Two places are")
u_keep = at(C, "So keep the smaller")
u_second = at(C, "second largest")
nums2 = ROUNDS[1][0]
assert nums2 == [12, 9, 14, 7, 9]
times = [u_12, u_two - 0.3, u_14, u_two, u_two + 0.3]
r2 = [swap_text(16 + 46, 24, ["want place 4", "want place 2"], [u_five, u_second], fs=15, fills=[LW, LIME]),
      txt(344, 24, "pick 12", 15, LIME, "end", cls="fade", d=u_pick, bold=True)]
r2 += round_fig(1, dict(pick=u_pick, drop=times, keep=u_keep, none=u_keep))
r2 += ruler_update((1, 5), (3, 5), u_keep + 0.3)
r2.append(txt(180, 190, "places 1 and 2 are filled", 14, LW, cls="fade", d=u_two, bold=True))
r2.append(caption("smaller side:  k = 4 − 2 = 2", u_second + 0.2, y=284, fs=16))
figs["WalkRoundTwo"] = "\n".join(r2)

# round three
C = card("Round three: the pick is the answer.")
x_rem = at(C, "Nine, seven and nine remain")
x_pick = at(C, "Pick nine")
x_none = at(C, "Nothing is bigger")
x_twice = at(C, "Nine appears twice")
x_fill = at(C, "so it fills")
x_want = at(C, "We want place")
x_ans = at(C, "so the answer is nine")
x_full = at(C, "That is the fourth")
times = [x_twice, x_none, x_twice + 0.3]
r3 = [txt(16, 24, "want place 2", 15, LW, "start", cls="fade", d=x_rem, bold=True),
      txt(344, 24, "pick 9", 15, LIME, "end", cls="fade", d=x_pick, bold=True)]
r3 += round_fig(2, dict(pick=x_pick, drop=times, keep=x_want, none=x_none))
r3 += [ruler(3, 5)]
r3.append(g("fade", x_fill, frame_box(PW(2) - 17, PY - 3, 75, 34, LIME, 3)))
r3.append(txt(180, 190, "two 9s: places 1 and 2 of these three", 14, LW, cls="fade", d=x_fill, bold=True))
r3.append(caption("answer: 9", x_ans, y=284, fs=19))
r3.append(g("pop", x_full, cell(PW(K - 1) - 14, PY, 32, 28, 9, "hit", 16)))
figs["WalkRoundThree"] = "\n".join(r3)

# ---------- Bad picks on a sorted list ----------
C = card("Do not always pick the first number.")
q_take = at(C, "Take a sorted")
q_first = at(C, "and always pick")
q_each = at(C, "each round removes")
q_big = at(C, "With a hundred")
q_five = at(C, "five billion")
q_rand = at(C, "A random pick")
srt = [2, 3, 5, 7, 9]
bad = trace_select(srt, 1, first_pick)
assert [r[0] for r in bad] == [srt[i:] for i in range(5)]
bp = [txt(180, 22, "sorted list, k = 1, pick the first", 14, LW, cls="fade", d=q_take, bold=True)]
for r, rd in enumerate(bad):
    y = 34 + 33 * r
    d = (q_first if r == 0 else q_each + 0.35 * (r - 1) + 0.2)
    cells = txt(20, y + 19, f"round {r + 1}", 13, MUT, "start")
    for i, v in enumerate(rd[0]):
        cells += cell(98 + 36 * (i + r), y, 32, 27, v, "bad" if i == 0 else "on", 14)
    bp.append(g("fade", d, cells))
bp.append(g("up", q_big, panel(12, 204, 336, 48, 10) + txt(180, 223, "100,000 sorted numbers", 13, MUT)))
bp.append(txt(180, 243, "about 5,000,000,000 looks", 16, CORAL, cls="fade", d=q_five, bold=True))
bp.append(caption("random pick: very unlikely ✓", q_rand, y=280, fs=16))
figs["BadPicks"] = "\n".join(bp)

# ---------- Watch out: forgetting to lower k ----------
C = card("Lower k when you go smaller.")
f_say = at(C, "Say we move")
f_leave = at(C, "but leave k")
f_no = at(C, "Three numbers have")
f_empty = at(C, "The list runs")
f_crash = at(C, "and the program")
f_sub = at(C, "So subtract")
fw = [txt(20, 30, "gone:", 14, MUT, "start", cls="fade", d=f_say),
      g("fade", f_say, cell(72, 12, 36, 28, 14, "off", 14) + cell(112, 12, 36, 28, 12, "off", 14)),
      g("fade", f_say, txt(16, 68, "left to search", 13, MUT, "start"))]
for i, v in enumerate([9, 7, 9]):
    fw.append(g("out", f_empty + 0.25 * i, g("fade", f_say + 0.2 * i, cell(40 + 56 * i, 80, 48, 44, v))))
    fw.append(txt(64 + 56 * i, 146, str(i + 1), 13, MUT, cls="fade", d=f_no))
fw.append(g("fade", f_no + 0.3, g("shake", f_no + 0.4, frame_box(208, 80, 48, 44, CORAL, 3, 6, True)
                                  + txt(232, 108, "?", 20, CORAL, bold=True)) + txt(232, 146, "4", 14, CORAL, bold=True)))
fw.append(txt(308, 108, "k = 4", 18, CORAL, cls="fade", d=f_leave, bold=True, code=True))
fw.append(txt(130, 108, "empty list", 16, CORAL, cls="fade", d=f_empty + 0.9, bold=True))
fw.append(g("pop", f_crash, panel(40, 164, 280, 40, 10, CORAL) + txt(180, 190, "crash: nothing to pick", 15, INK, bold=True)))
fw.append(g("up", f_sub, panel(20, 222, 320, 66, 10) + txt(180, 247, "threw away 2 places (14 and 12)", 13, MUT)
            + txt(180, 274, "k = 4 − 2 = 2  ✓", 18, LIME, bold=True, code=True)))
figs["ForgotLower"] = "\n".join(fw)

# ---------- Code (must match solution.py line for line) ----------
KW, W = LIME, LW
CODE = [
    (0, [("import ", KW), ("random", W)]),
    (0, [("def ", KW), ("kth_largest_select(nums, k):", W)]),
    (1, [("while ", KW), ("True:", W)]),
    (2, [("pivot = random.choice(nums)", LIME)]),
    (2, [("big = [x ", W), ("for ", KW), ("x ", W), ("in ", KW), ("nums ", W), ("if ", KW), ("x > pivot]", W)]),
    (2, [("small = [x ", W), ("for ", KW), ("x ", W), ("in ", KW), ("nums ", W), ("if ", KW), ("x < pivot]", W)]),
    (2, [("same = len(nums) - len(big) - len(small)", W)]),
    (2, [("if ", KW), ("k <= len(big):", W)]),
    (3, [("nums = big", W)]),
    (2, [("elif ", KW), ("k <= len(big) + same:", W)]),
    (3, [("return ", KW), ("pivot", LIME)]),
    (2, [("else", KW), (":", W)]),
    (3, [("k -= len(big) + same", LIME)]),
    (3, [("nums = small", W)]),
]
C = card("Split, then keep one side.")
m_pick = at(C, "Pick a random")
m_col = at(C, "Collect the bigger")
m_eq = at(C, "and count the equal")
m_if = at(C, "If k fits")
m_elif = at(C, "If it lands")
m_else = at(C, "Otherwise subtract")
figs["Code"] = code_window(CODE, y0=4, fs=12.5, lh=18, marks=[
    (3, 1, m_pick, m_col), (4, 2, m_col, m_eq), (6, 1, m_eq, m_if), (7, 2, m_if, m_elif),
    (9, 2, m_elif, m_else), (11, 3, m_else, None)])

# ---------- Cost: comparisons at the limit, bars to scale ----------
C = card("Fast on average, not guaranteed.")
z_in = at(C, "With a hundred")
z_sort = at(C, "sorting makes")
z_heap = at(C, "The heap makes")
z_split = at(C, "Splitting averages")
z_tiny = at(C, "For a tiny k")
z_bad = at(C, "Very bad luck")


def cbar(y, label, v, shown, color, d):
    wdt = 328 * v / 1_530_000
    return "\n".join([
        txt(16, y, label, 13, MUT, "start", cls="fade", d=d),
        txt(344, y, shown, 14, color, "end", cls="fade", d=d + 0.5, bold=True),
        f'<rect class="grow" style="--d:{d + 0.1:.2f}s" x="16" y="{y + 7}" width="{wdt:.1f}" height="18" rx="4" fill="{color}"/>'])


figs["Cost"] = "\n".join([
    txt(180, 22, "n = 100,000 and k = 50,000", 14, LW, cls="fade", d=z_in, bold=True),
    cbar(52, "sort", 1_530_000, "about 1,500,000", CORAL, z_sort),
    cbar(102, "min heap of k", 743_000, "about 740,000", LW, z_heap),
    cbar(152, "split, on average", 641_000, "about 640,000", LIME, z_split),
    cbar(202, "min heap when k = 10", 100_400, "about 100,000", LIME, z_tiny),
    txt(180, 256, "comparisons; bars drawn to scale", 13, MUT, cls="fade", d=z_tiny + 0.6),
    g("up", z_bad, panel(16, 264, 328, 30, 8) + txt(180, 284, "split, worst case: about n² steps", 14, CORAL, bold=True)),
])

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))

# the code on the cards must match the tested file line for line
SRC = open(os.path.join(HERE, "solution.py")).read()
assert f"\n    return {SORT_LINE}\n" in SRC.split("def kth_largest_sort(")[1].split("\n\n\n")[0] + "\n"
fn_src = SRC.split("def kth_largest_select(")[1].split("\n\n\n")[0]
body = [l for l in fn_src.splitlines()[1:] if l.strip() and not l.strip().startswith('"""')]
shown = ["".join(t for t, _ in p) for _, p in CODE]
assert shown[0] == "import random" and "\nimport random\n" in SRC
assert shown[1] == "def kth_largest_select(nums, k):"
assert [("    " * i) + s for (i, _), s in zip(CODE[2:], shown[2:])] == body, body

os.makedirs(OUT, exist_ok=True)
for name, fig in figs.items():
    fig = "\n".join(l for l in fig.split("\n") if l.strip())
    assert "{" not in fig and "}" not in fig and 'id="' not in fig, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', fig):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', fig):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(fig.strip() + "\n")
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
