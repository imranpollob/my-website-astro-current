"""Generate the lc-last-stone-weight short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-last-stone-weight/figures.py src/components/shorts/figures/lc-last-stone-weight
An optional second argument is another YAML file to read (used to draw before the short's YAML exists).
Walk timings come from public/shorts/lc-last-stone-weight/audio/manifest.json when it exists;
before narration they are estimated from word positions. The walks replay the tested traces in solution.py.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (comparisons_heap, comparisons_sort, heap_turns, last_stone_weight,  # noqa: E402
                      last_stone_weight_no_check, sample_pile, sort_turns)

OUT = sys.argv[1]
SLUG = "lc-last-stone-weight"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

STONES = [7, 14, 4, 9, 7, 6]
SORTS = sort_turns(STONES)
FIRST, TURNS = heap_turns(STONES)
assert last_stone_weight(STONES) == 3
assert [(t[0], t[2], t[4]) for t in TURNS] == [(14, 9, 5), (7, 7, 0), (6, 5, 1), (4, 1, 3)]
assert [(t[1], t[2], t[3]) for t in SORTS] == [(14, 9, 5), (7, 7, 0), (6, 5, 1), (4, 1, 3)]

SMALL, BIG = sample_pile(30), sample_pile(10_000)
C_SORT_30, C_HEAP_30 = comparisons_sort(SMALL), comparisons_heap(SMALL)
C_SORT_BIG, C_HEAP_BIG = comparisons_sort(BIG), comparisons_heap(BIG)
assert 500 < C_SORT_30 < 650 and 250 < C_HEAP_30 < 350
assert 25_500_000 < C_SORT_BIG < 26_500_000 and 135_000 < C_HEAP_BIG < 145_000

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
        return {}, {}
    m = json.load(open(path))
    out, ends = {}, {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
        ends[n] = c["words"][-1][1]
    return out, ends


WORDS, ENDS = load_words()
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


# ---------- helpers (from the two-pointers and kth-largest shorts) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None, rx=6):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=False, code=False):
    cls = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cls}"' if cls else ""
    if d is not None:
        a += f' style="--d:{d:.2f}s"'
    w = ' font-weight="600"' if bold else ""
    width = len(s) * fs * (0.6 if code else 0.55)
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
        assert k == 1 or t >= path[k - 1][0] + 0.44, ("moves overlap", path)
        el = move(t, px - qx, py - qy, el)
    return el


def swap_text(x, y, values, times, fs=15, fills=None, code=False):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    fills = fills or [LW] * len(values)
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        el = txt(x, y, v, fs, fills[k], cls="fade", d=t, bold=True, code=code)
        if k < len(values) - 1:
            assert times[k + 1] - 0.3 >= t, (values, times)
            el = g("out", times[k + 1] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)


def frame_box(x, y, w, h, color=LIME, sw=3, rx=8, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="none" stroke="{color}" stroke-width="{sw}"{d}/>'


def panel(x, y, w, h, rx=12):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{P}"/>'


def line(x1, y1, x2, y2, color=LW, sw=2, dash=False):
    d = ' stroke-dasharray="4 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{sw}"{d}/>'


def code_window(lines, y0=10, fs=13, lh=22, d0=0.2, marks=()):
    """lines: list of (indent_level, [(text, color), ...]). marks: (first line, line count, start, end)."""
    h = len(lines) * lh + 34
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for first, count, start, end in marks:
        el = g("fade", start, f'<rect x="14" y="{y0 + 44 + first * lh - 14}" width="332" height="{count * lh - 1}" rx="4" fill="{MID}"/>')
        out.append(g("out", end, el) if end else el)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        assert 20 + 16 * ind + sum(len(t) for t, _ in parts) * fs * 0.6 < 348, parts
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{20 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- stones: the height shows the weight ----------
SW = 46
SX = lambda i: 45 + i * 54          # centre of slot i


def height(w):
    return round(22 + 3.6 * w, 1)


def stone(cx, base, w, state="on", fs=17):
    h = height(w)
    return cell(cx - SW / 2, base - h, SW, h, w, state, fs, rx=min(15, h / 2))


class Stone:
    """One stone over time. Positions are (centre x, baseline y)."""

    def __init__(self, w, pos, appear=None):
        self.w, self.appear, self.gone = w, appear, None
        self.path = [(None, pos)]
        self.marks = []                 # (state, from, to or None)

    def go(self, pos, t):
        if self.path[-1][1] != pos:
            self.path.append((t, pos))

    def mark(self, state, t, end=None):
        self.marks.append((state, t, end))

    def render(self, base="on"):
        el = walk_path(lambda x, y: stone(x, y, self.w, base), self.path)
        for state, t, end in self.marks:
            over = g("fade", t, walk_path(lambda x, y: stone(x, y, self.w, state), self.path))
            el += g("out", end, over) if end else over
        if self.appear is not None:
            el = g("fade", self.appear, el)
        if self.gone is not None:
            el = g("out", self.gone, el)
        return el


def stones_row(ws, base, state="on", cls="", d0=0.0, step=0.0):
    out = []
    for i, w in enumerate(ws):
        el = stone(SX(i), base, w, state)
        out.append(g(cls, d0 + step * i, el) if cls else el)
    return "".join(out)


def ring(cx, base, w, color=LIME):
    h = height(w)
    return frame_box(cx - SW / 2 - 4, base - h - 4, SW + 8, h + 8, color, 3, 10)


def down_arrow(x, y1, y2, color=LIME):
    return f'<path d="M{x} {y1} V{y2} m-7 -8 l7 8 l7 -8" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'


figs = {}

# ---------- Cover: the pile and the answer (final state) ----------
figs["Cover"] = "\n".join([
    txt(180, 30, "stones = [7, 14, 4, 9, 7, 6]", 15, LW, bold=True, code=True),
    stones_row(STONES, 130),
    line(16, 134, 344, 134, MID, 3),
    txt(180, 162, "smash the two heaviest, repeat", 14, MUT),
    down_arrow(180, 174, 196),
    stone(180, 250, 3, "hit", 20),
    line(130, 254, 230, 254, MID, 3),
    txt(180, 280, "last stone: 3", 17, LIME, bold=True),
])

# ---------- The problem: one smash ----------
C = card("Smash the two heaviest stones.")
p_pile = at(C, "Here is a pile")
p_take = at(C, "Take the two heaviest")
p_smash = at(C, "and smash them", word=1)
p_gone = at(C, "The lighter one is destroyed")
p_keep = at(C, "The heavier one keeps")
p_five = at(C, "five", nth=1)
p_stays = at(C, "and stays in the pile")
BASE = 236
pile = [Stone(w, (SX(i), BASE)) for i, w in enumerate(STONES)]
big, light = pile[1], pile[3]
for s in (big, light):
    s.mark("hit", p_take, p_smash + 0.5)
    s.mark("bad", p_smash + 0.5, p_five - 0.1 if s is big else None)
big.go((152, 122), p_smash)
light.go((208, 122), p_smash)
light.gone = p_gone + 0.7
big.gone = max(p_five - 0.1, p_gone + 1.0)
five = Stone(5, (152, 122), appear=big.gone)
five.mark("hit", big.gone)
five.go((SX(1), BASE), max(p_stays, big.gone + 0.6))
tp = [line(16, BASE + 4, 344, BASE + 4, MID, 3)]
tp += [g("pop", p_pile + 0.08 * i, s.render()) for i, s in enumerate(pile)]
tp.append(five.render("hit"))
tp.append(g("out", p_five + 1.4, txt(180, 30, "the two heaviest: 14 and 9", 15, LW, cls="fade", d=p_take, bold=True)))
tp.append(g("fade", p_five + 1.5, txt(180, 30, "the pile is one stone smaller", 15, LW, bold=True)))
tp.append(caption("14 − 9 = 5", p_five, y=272, fs=20))
figs["TheProblem"] = "\n".join(tp)

# ---------- A tie, then play to the end ----------
C = card("Equal stones destroy each other.")
q_77 = at(C, "seven and seven")
q_eq = at(C, "They are equal")
q_van = at(C, "both vanish")
q_65 = at(C, "six and five")
q_1 = at(C, "leave a one", word=2)
q_41 = at(C, "four and one")
q_3 = at(C, "leave a three", word=2)
q_one = at(C, "One stone is left")
q_ans = at(C, "the answer is three")
BASE = 180
start = [7, 5, 4, 7, 6]
assert start == [7, 5, 4, 7, 6] and sorted(start) == sorted(SORTS[0][4])
E = {i: Stone(w, (SX(i) + 27, BASE)) for i, w in enumerate(start)}
for i in (0, 3):
    E[i].mark("hit", q_77, q_eq + 0.3)
    E[i].mark("bad", q_eq + 0.3)
    E[i].gone = q_van + 0.5
# six and five: the heavier becomes the difference
E[4].mark("hit", q_65)
E[1].mark("hit", q_65)
E[1].gone = q_1 - 0.1
E[4].gone = q_1 - 0.1
one = Stone(1, (SX(4) + 27, BASE), appear=q_1 - 0.1)
one.mark("hit", q_1)
E[2].mark("hit", q_41)
E[2].gone = q_3 - 0.1
one.mark("bad", q_3 - 0.45)
one.gone = q_3 - 0.1
three = Stone(3, (SX(2) + 27, BASE), appear=q_3 - 0.1)
three.go((180, BASE), q_one + 0.2)
eq = [line(16, BASE + 4, 344, BASE + 4, MID, 3)]
eq += [E[i].render() for i in E]
eq += [one.render(), three.render("hit")]
eq.append(swap_text(180, 46, ["7 = 7: both vanish", "6 − 5 = 1", "4 − 1 = 3"], [q_77, q_65, q_41], fs=18,
                    fills=[CORAL, LW, LW], code=True))
eq.append(g("fade", q_one + 0.7, ring(180, BASE, 3)))
eq.append(caption("last stone: 3", q_ans, y=240, fs=20))
figs["EqualStones"] = "\n".join(eq)

# ---------- The rules ----------
C = card("At most one stone survives.")
r_many = at(C, "up to thirty stones")
r_w = at(C, "each weighing")
r_turn = at(C, "Every turn removes")
r_29 = at(C, "at most twenty nine")
r_zero = at(C, "If nothing is left")
r_ex = at(C, "Eight five and three")
r_down = at(C, "smash down to nothing")
assert last_stone_weight([8, 5, 3]) == 0
BASE = 262
a8, a5, a3 = Stone(8, (60, BASE), appear=r_zero), Stone(5, (114, BASE), appear=r_zero + 0.3), Stone(3, (168, BASE), appear=r_zero + 0.6)
a8.mark("hit", r_ex, None)
a5.mark("hit", r_ex, None)
a8.gone = a5.gone = r_ex + 0.6
b3 = Stone(3, (60, BASE), appear=r_ex + 0.6)
b3.mark("bad", r_down)
a3.mark("bad", r_down)
b3.gone = a3.gone = r_down + 0.6
rl = [g("up", r_many, panel(8, 8, 344, 38, 10) + txt(22, 32, "1 to 30 stones", 15, LW, "start", bold=True)),
      g("up", r_w, panel(8, 52, 344, 38, 10) + txt(22, 76, "each weighs 1 to 1000", 15, LW, "start", bold=True)),
      g("up", r_turn, panel(8, 96, 344, 38, 10) + txt(22, 120, "a turn removes 1 or 2 stones", 15, LW, "start", bold=True)),
      g("fade", r_29, txt(338, 120, "≤ 29 turns", 14, LIME, "end", bold=True)),
      g("up", r_zero, panel(8, 140, 344, 38, 10) + txt(22, 164, "nothing left: return 0", 15, CORAL, "start", bold=True)),
      a8.render(), a5.render(), a3.render(), b3.render(),
      line(16, BASE + 4, 344, BASE + 4, MID, 3),
      txt(180, 208, "8, 5, 3 → 3, 3 → nothing", 14, MUT, cls="fade", d=r_down + 0.6, code=True),
      txt(290, 244, "return 0", 17, LIME, cls="fade", d=r_down + 0.8, bold=True, code=True)]
figs["Rules"] = "\n".join(rl)

# ---------- Think first: where does the leftover go? ----------
C = card("Where does the new stone go?")
t_line = at(C, "Line the stones up")
t_end = at(C, "Fourteen and nine are easy")
t_right = at(C, "right at the end")
t_left = at(C, "their leftover")
t_new = at(C, "is a new stone")
t_mid = at(C, "It belongs in the middle")
t_later = at(C, "a later turn may need it")
BASE = 200
srt = SORTS[0][0]
assert srt == [4, 6, 7, 7, 9, 14]
L = [Stone(w, (SX(i), BASE)) for i, w in enumerate(srt)]
for s in L[4:]:
    s.mark("hit", t_end, t_left + 0.2)
    s.mark("off", t_left + 0.2)
five = Stone(5, (303, 92), appear=t_left)
for i, s in enumerate(L[1:4], 1):
    s.go((SX(i + 1), BASE), t_mid + 0.1)
five.go((SX(1), 92), t_mid + 0.1)
five.go((SX(1), BASE), t_mid + 0.7)
for s in L[4:]:
    s.gone = t_mid - 0.2
tf = [txt(16, 24, "lightest first →", 13, MUT, "start", cls="fade", d=t_line),
      line(16, BASE + 4, 344, BASE + 4, MID, 3)]
tf += [g("pop", t_line + 0.1 * i, s.render()) for i, s in enumerate(L)]
tf.append(five.render("hit"))
tf.append(g("out", t_mid, g("fade", t_new, txt(303, 40, "new: 5", 14, LIME, bold=True))))
tf.append(g("fade", t_mid + 1.2, ring(SX(1), BASE, 5)))
tf.append(txt(180, 232, "it belongs in the middle", 14, MUT, cls="fade", d=t_mid + 0.6))
tf.append(caption("How do you find the next two?", t_later, y=272, fs=17))
figs["ThinkFirst"] = "\n".join(tf)

# ---------- The obvious way: sort before every turn ----------
C = card("Sort, smash the end, repeat.")
w_sort = at(C, "sort before every turn")
w_end = at(C, "fourteen and nine sit")
w_pop = at(C, "Pop both")
w_app = at(C, "and append five", word=1)
w_again = at(C, "Sort again")
w_slide = at(C, "five slides into place")
w_77 = at(C, "Smash seven and seven")
w_s3 = at(C, "Sort and six")
w_65 = at(C, "six and five")
w_l1 = at(C, "leave one")
w_s4 = at(C, "Sort and four")
w_41 = at(C, "four and one")
w_l3 = at(C, "leave three")
BASE, HAND = 186, 92


class Row:
    def __init__(self, ws):
        self.all = [Stone(w, (SX(i), BASE)) for i, w in enumerate(ws)]
        self.live = list(self.all)

    def sort(self, t):
        self.live.sort(key=lambda s: s.w)
        for i, s in enumerate(self.live):
            s.go((SX(i), BASE), t)

    def pop_two(self, t_mark, t_up, t_gone, color):
        y = self.live.pop()
        x = self.live.pop()
        for s, hx in ((y, 150), (x, 210)):
            s.mark("hit", t_mark, t_up + 0.4)
            s.mark(color, t_up + 0.4)
            s.go((hx, HAND), t_up)
            s.gone = t_gone
        return y.w, x.w

    def add(self, w, t):
        s = Stone(w, (SX(len(self.live)), BASE), appear=t)
        s.mark("hit", t, t + 1.4)
        self.all.append(s)
        self.live.append(s)

    def values(self):
        return [s.w for s in self.live]


row = Row(STONES)
row.sort(w_sort)
assert row.values() == SORTS[0][0]
assert row.pop_two(w_end, w_pop, w_app + 0.3, "bad") == (14, 9)
row.add(5, w_app + 0.3)
assert row.values() == SORTS[0][4]
row.sort(max(w_slide, w_app + 0.9))
assert row.values() == SORTS[1][0]
assert row.pop_two(w_77, w_77 + 0.7, w_s3 - 0.35, "bad") == (7, 7)
assert row.values() == SORTS[2][0]
row.sort(w_s3)
assert row.pop_two(w_65, w_65 + 0.6, w_l1 + 0.2, "bad") == (6, 5)
row.add(1, w_l1 + 0.2)
assert row.values() == SORTS[2][4]
row.sort(w_s4 + 0.1)
assert row.values() == SORTS[3][0]
assert row.pop_two(w_41, w_41 + 0.6, w_l3 + 0.2, "bad") == (4, 1)
row.add(3, w_l3 + 0.2)
assert row.values() == [3]
row.all[-1].marks = [("hit", w_l3 + 0.2, None)]
sw = [line(16, BASE + 4, 344, BASE + 4, MID, 3)]
sw += [s.render() for s in row.all]
sw.append(swap_text(180, 222, ["not sorted yet", "sort 1", "sort 2", "sort 3", "sort 4"],
                    [0.3, w_sort, w_again, w_s3, w_s4], fs=15, fills=[MUT, LW, LW, LW, LW]))
sw.append(swap_text(180, 250, ["14 − 9 = 5", "7 = 7: nothing back", "6 − 5 = 1", "4 − 1 = 3"],
                    [w_pop + 0.4, w_77 + 0.7, w_65 + 0.6, w_41 + 0.6], fs=17, fills=[LW, CORAL, LW, LW], code=True))
sw.append(caption("answer: 3", w_l3 + 0.6, y=284, fs=18))
figs["SortWay"] = "\n".join(sw)

# ---------- The cost: every sort looks at every stone ----------
C = card("Every sort checks the whole pile again.")
k_one = at(C, "After a smash")
k_walk = at(C, "walk the whole pile")
k_py = at(C, "Python's sort is quick")
k_every = at(C, "still looks at every stone")
k_turn = at(C, "And it does that")
rows = [(SORTS[1][0], 5, "1 new"), (SORTS[2][0], None, "none new"), (SORTS[3][0], 1, "1 new")]
assert [r[0] for r in rows] == [[4, 5, 6, 7, 7], [4, 5, 6], [1, 4]]
sc = [txt(16, 24, "the pile each later sort gets", 14, LW, "start", cls="fade", d=k_one, bold=True)]
for r, ((ws, new, note), n) in enumerate(zip(rows, (2, 3, 4))):
    y = 58 + r * 62
    unsorted = SORTS[n - 2][4]
    assert sorted(unsorted) == ws
    body = txt(16, y + 25, f"sort {n}", 14, LIME, "start", bold=True)
    body += "".join(cell(80 + i * 38, y, 34, 40, v, "hit" if v == new else "off", 16) for i, v in enumerate(unsorted))
    body += txt(344, y + 25, note, 13, LIME if new else MUT, "end", bold=True)
    sc.append(g("up", k_one + 0.5 + 0.45 * r, body))
    for i in range(len(unsorted)):
        t = k_walk + 0.14 * i + 0.3 * r
        sc.append(g("fade", t, f'<rect x="{80 + i * 38}" y="{y + 45}" width="34" height="5" rx="2.5" fill="{CORAL}"/>'))
sc.append(txt(180, 250, "red: the sort looks at it", 14, CORAL, cls="fade", d=k_every, bold=True))
sc.append(caption("on every single turn", k_turn, y=280, color=LW))
figs["SortCost"] = "\n".join(sc)

# ---------- The key idea: only the top has to be right ----------
C = card("Only the heaviest needs to be on top.")
y_two = at(C, "asks for just two")
y_loose = at(C, "can wait in a loose order")
y_heap = at(C, "A max heap")
y_top = at(C, "with the heaviest on top")
y_log = at(C, "about log n steps")
y_pat = at(C, "This is the top")
CW, CH = 44, 36
NODE = [(180, 40), (100, 104), (260, 104), (58, 168), (142, 168), (218, 168), (302, 168)]
assert FIRST == [14, 9, 6, 7, 7, 4]
assert all(FIRST[(i - 1) // 2] >= FIRST[i] for i in range(1, len(FIRST)))
corner = lambda c: (c[0] - CW / 2, c[1] - CH / 2)
ki = []
for i in range(1, 6):
    (px, py), (x, y) = NODE[(i - 1) // 2], NODE[i]
    ki.append(g("fade", y_heap + 0.4, line(px, py, x, y, MID, 3)))
rowpos = {14: [315], 9: [261], 7: [153, 207], 6: [99], 4: [45]}
used = {}
for i, v in enumerate(FIRST):
    x0 = rowpos[v][used.get(v, 0)]
    used[v] = used.get(v, 0) + 1
    path = [(None, (x0 - CW / 2, 104 - CH / 2)), (y_heap, corner(NODE[i]))]
    el = walk_path(lambda x, y: cell(x, y, CW, CH, v), path)
    if i < 3 and v in (14, 9):
        el += g("fade", y_two + 0.2, walk_path(lambda x, y: cell(x, y, CW, CH, v, "hit"), path))
    ki.append(el)
ki.append(g("out", y_heap, txt(180, 66, "sorted: more order than we need", 13, MUT, cls="fade", d=y_loose)))
ki.append(g("fade", y_top + 0.2, frame_box(180 - CW / 2 - 4, 40 - CH / 2 - 4, CW + 8, CH + 8, LIME, 3, 9)
            + txt(214, 45, "heaviest", 14, LIME, "start", bold=True)))
ki.append(txt(180, 208, "each parent is at least its children", 13, MUT, cls="fade", d=y_heap + 0.8))
ki.append(txt(180, 232, "push or pop: about log n steps", 15, LW, cls="fade", d=y_log, bold=True))
ki.append(g("up", y_pat, panel(16, 248, 328, 40, 10)
            + txt(180, 273, "Coding Patterns, Part 14: Top K Elements", 13, LIME, bold=True)))
figs["KeyIdea"] = "\n".join(ki)

# ---------- The walks: the heap on a tree ----------
HY, HX, HR = (100, 242), (164, 242), (288, 242)      # the two popped stones, and the leftover


class Tree:
    """Replays heapq on chips and records where each one is over time. One action at a time."""

    def __init__(self, values):
        self.chips, self.heap, self.sizes, self.clock = [], [], [(0.0, len(values))], 0.0
        for i, v in enumerate(values):
            self.chips.append(dict(v=v, path=[(None, corner(NODE[i]))], appear=None, marks=[], gone=None))
            self.heap.append(i)

    def when(self, t, busy=0.45):
        t = max(t, self.clock)
        self.clock = t + busy
        return t

    def val(self, i):
        return self.chips[self.heap[i]]["v"]

    def values(self):
        return [self.val(i) for i in range(len(self.heap))]

    def go(self, cid, spot, t):
        p = self.chips[cid]["path"]
        if p[-1][1] != corner(spot):
            p.append((t, corner(spot)))

    def mark(self, cid, state, t, end=None):
        self.chips[cid]["marks"].append((state, t, end))

    def pop(self, hand, t_pop, t_fill=None, t_sift=None):
        t = self.when(t_pop, 0.2)           # the last stone can set off while the top is still leaving
        out = self.heap[0]
        self.mark(out, "hit", t)
        self.go(out, hand, t)
        last = self.heap.pop()
        self.sizes.append((t + 0.1, len(self.heap)))
        if not self.heap:
            return out
        self.heap[0] = last
        t = self.when(t_fill or 0)
        self.go(last, NODE[0], t)
        i = 0
        while 2 * i + 1 < len(self.heap):
            c = 2 * i + 1
            if c + 1 < len(self.heap) and self.val(c + 1) >= self.val(c):    # heapq's tie break
                c += 1
            if not self.val(c) > self.val(i):
                break
            t = self.when(t_sift or 0)
            h = self.heap
            h[i], h[c] = h[c], h[i]
            self.go(h[i], NODE[i], t)
            self.go(h[c], NODE[c], t)
            i = c
        return out

    def push(self, v, t_in, t_slot):
        t = self.when(t_in, 0.2)
        cid = len(self.chips)
        self.chips.append(dict(v=v, path=[(None, corner(HR))], appear=t, marks=[], gone=None))
        self.heap.append(cid)
        self.mark(cid, "hit", t, None)
        t = self.when(t_slot)
        i = len(self.heap) - 1
        self.go(cid, NODE[i], t)
        self.sizes.append((t, len(self.heap)))
        assert i == 0 or self.val((i - 1) // 2) >= v, "these walks never need a push to climb"
        self.chips[cid]["marks"][-1] = ("hit", self.chips[cid]["appear"], t + 1.6)
        return cid

    def drop(self, cid, t, state=None):
        if state:
            self.mark(cid, state, t)
        self.chips[cid]["gone"] = t + (0.9 if state else 0)

    def render(self):
        out = []
        for c in self.chips:
            el = walk_path(lambda x, y: cell(x, y, CW, CH, c["v"]), c["path"])
            for state, t, end in c["marks"]:
                over = g("fade", t, walk_path(lambda x, y: cell(x, y, CW, CH, c["v"], state), c["path"]))
                el += g("out", end, over) if end else over
            if c["appear"] is not None:
                el = g("fade", c["appear"], el)
            if c["gone"] is not None:
                el = g("out", c["gone"], el)
            out.append(el)
        return "\n".join(out)

    def frame(self, appear=0.0):
        """Edges and empty spots; an edge shows only while the heap reaches its child."""
        out = []
        for i in range(1, 6):
            (px, py), (x, y) = NODE[(i - 1) // 2], NODE[i]
            out.append(line(px, py + CH / 2, x, y - CH / 2, MID, 1.5, True))
            start = None
            for t, n in self.sizes:
                alive = n > i
                if alive and start is None:
                    start = t or appear
                elif not alive and start is not None:
                    el = line(px, py + CH / 2, x, y - CH / 2, LW, 3)
                    if start:
                        el = g("fade", start, el)
                    out.append(g("out", t, el))
                    start = None
            if start is not None:
                el = line(px, py + CH / 2, x, y - CH / 2, LW, 3)
                out.append(g("fade", start, el) if start else el)
        out += [f'<rect x="{x - CW / 2:g}" y="{y - CH / 2:g}" width="{CW}" height="{CH}" rx="6" fill="{P}"/>' for x, y in NODE[:6]]
        out.append(txt(14, 45, "a max heap", 13, MUT, "start"))
        out += [frame_box(x - CW / 2 - 2, y - CH / 2 - 2, CW + 4, CH + 4, MUT, 1.2, 7, True) for x, y in (HY, HX)]
        out.append(txt(132, 214, "popped", 13, MUT))
        return "\n".join(out)


def top_ring(t, end=None):
    x, y = NODE[0]
    el = g("fade", t, frame_box(x - CW / 2 - 4, y - CH / 2 - 4, CW + 8, CH + 8, LIME, 3, 9))
    return g("out", end, el) if end else el


def check_end(name, c, clock):
    if c in ENDS:
        print(f"{name}: last move at {clock - 0.45:.1f}s, narration ends {ENDS[c]:.1f}s")
        assert clock <= ENDS[c] + 1.6, (name, clock, ENDS[c])


C = card("Pop twice, then push the difference.")
a_all = at(C, "All six stones")
a_top = at(C, "with fourteen on top")
a_pop = at(C, "Pop it")
a_last = at(C, "The last stone")
a_sink = at(C, "and sinks", word=1)
a_pop2 = at(C, "Pop nine too")
a_rise = at(C, "and a seven rises", word=1)
a_push = at(C, "Now push")
a_five = at(C, "difference five", word=1)
a_stays = at(C, "Its parent is bigger")
t = Tree(FIRST)
y1 = t.pop(HY, a_pop, a_last + 0.3, a_sink - 0.2)
assert t.chips[y1]["v"] == TURNS[0][0] and t.values() == TURNS[0][1]
x1 = t.pop(HX, a_pop2, a_pop2 + 0.6, a_rise)
assert t.chips[x1]["v"] == TURNS[0][2] and t.values() == TURNS[0][3]
merge = t.when(a_push)
t.drop(y1, merge + 0.3)
t.drop(x1, merge + 0.3)
new = t.push(5, merge + 0.3, max(a_five + 0.2, merge + 1.2))
assert t.values() == TURNS[0][5]
check_end("WalkPop", C, t.clock)
body = t.render()
px, py = NODE[1]
body = "\n".join(g("up", a_all + 0.05 * i, el) for i, el in enumerate(body.split("\n")[:6])) + "\n" + "\n".join(body.split("\n")[6:])
figs["WalkPop"] = "\n".join([
    t.frame(a_all), body,
    top_ring(a_top, a_pop),
    g("fade", a_stays, frame_box(px - CW / 2 - 4, py - CH / 2 - 4, CW + 8, CH + 8, LIME, 3, 9)),
    swap_text(196, 288, ["pop: 14", "pop: 9", "push 14 − 9 = 5", "7 is at least 5: done"],
              [a_pop, a_pop2, merge + 0.3, a_stays], fs=16, fills=[LW, LW, LIME, LIME]),
])

C = card("A tie pushes nothing back.")
b_77 = at(C, "Pop seven")
b_7b = at(C, "then seven again")
b_eq = at(C, "They are equal")
b_65 = at(C, "Pop six and five")
b_p1 = at(C, "and push the difference one", word=1)
b_41 = at(C, "Pop four and one")
b_p3 = at(C, "and push three", word=1)
b_left = at(C, "One stone is left")
b_ret = at(C, "so return three", word=1)
t = Tree(TURNS[0][5])
y = t.pop(HY, b_77)
x = t.pop(HX, b_7b + 0.3)
assert (t.chips[y]["v"], t.chips[x]["v"]) == (7, 7) and t.values() == TURNS[1][3]
tie = t.when(b_eq)
t.drop(y, tie, "bad")
t.drop(x, tie, "bad")
t.clock = tie + 1.3
y = t.pop(HY, b_65)
x = t.pop(HX, b_65 + 0.7)
assert (t.chips[y]["v"], t.chips[x]["v"]) == (6, 5) and t.values() == TURNS[2][3]
m1 = t.when(b_p1)
t.drop(y, m1)
t.drop(x, m1)
t.push(1, m1, m1 + 0.5)
assert t.values() == TURNS[2][5]
y = t.pop(HY, b_41)
x = t.pop(HX, b_41 + 0.6)
assert (t.chips[y]["v"], t.chips[x]["v"]) == (4, 1) and t.values() == []
m3 = t.when(b_p3)
t.drop(y, m3)
t.drop(x, m3)
t.push(3, m3, m3 + 0.5)
assert t.values() == TURNS[3][5] == [3]
check_end("WalkTie", C, t.clock)
figs["WalkTie"] = "\n".join([
    t.frame(), t.render(),
    top_ring(max(b_left, t.clock)),
    swap_text(196, 288, ["start: after turn 1", "pop 7 and 7", "7 = 7: push nothing", "pop 6 and 5",
                         "push 6 − 5 = 1", "pop 4 and 1", "push 4 − 1 = 3", "return 3"],
              [0.3, b_77, tie, b_65, m1, b_41, m3, max(b_ret, m3 + 0.9)], fs=16,
              fills=[MUT, LW, CORAL, LW, LW, LW, LW, LIME]),
])

# ---------- Code (must match solution.py line for line) ----------
KW, W = LIME, LW
CODE = [
    (0, [("import ", KW), ("heapq", W)]),
    (0, [("def ", KW), ("last_stone_weight(stones):", W)]),
    (1, [("heap = [-stone ", W), ("for ", KW), ("stone ", W), ("in ", KW), ("stones]", W)]),
    (1, [("heapq.heapify(heap)", W)]),
    (1, [("while ", KW), ("len(heap) > 1:", W)]),
    (2, [("y = -heapq.heappop(heap)", W)]),
    (2, [("x = -heapq.heappop(heap)", W)]),
    (2, [("if ", KW), ("y != x:", W)]),
    (3, [("heapq.heappush(heap, -(y - x))", W)]),
    (1, [("return ", KW), ("-heap[0] ", LIME), ("if ", KW), ("heap ", W), ("else ", KW), ("0", LIME)]),
]
C = card("Flip the signs to get a max heap.")
m_store = at(C, "So store each weight")
m_pop = at(C, "Pop two")
m_push = at(C, "and push the difference", word=1)
m_ret = at(C, "At the end")
figs["Code"] = "\n".join([
    code_window(CODE, y0=8, lh=21, marks=[(2, 2, m_store, m_pop), (5, 2, m_pop, m_push),
                                          (7, 2, m_push, m_ret), (9, 1, m_ret, None)]),
    g("fade", m_store + 0.3, txt(180, 276, "14 → −14, now the smallest", 16, LIME, bold=True, code=True)),
])

# ---------- Cost: comparisons counted by running both rungs ----------
C = card("The gap opens as the pile grows.")
c_30 = at(C, "At thirty stones")
c_both = at(C, "about six hundred")
c_vs = at(C, "against three hundred", word=1)
c_big = at(C, "Now picture")
c_sort = at(C, "Sorting every turn")
c_heap = at(C, "The heap takes")


def bar(y, v, top, color, d):
    w = max(3, 328 * v / top)
    return f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y}" width="{w:.1f}" height="20" rx="{min(5, w / 2):g}" fill="{color}"/>'


figs["Cost"] = "\n".join([
    txt(16, 24, "30 stones, the limit", 14, LW, "start", cls="fade", d=c_30, bold=True),
    bar(36, C_SORT_30, C_SORT_30, CORAL, c_both),
    txt(26, 51, f"sort every turn: {C_SORT_30:,}", 13, INK, "start", cls="fade", d=c_both + 0.4, bold=True),
    bar(62, C_HEAP_30, C_SORT_30, LIME, c_vs),
    txt(16 + 328 * C_HEAP_30 / C_SORT_30 + 8, 77, f"heap: {C_HEAP_30:,}", 13, LIME, "start", cls="fade", d=c_vs + 0.4, bold=True),
    txt(180, 108, "both are instant", 14, MUT, cls="fade", d=c_vs + 0.6),
    line(16, 130, 344, 130, MID),
    txt(16, 158, "10,000 stones, if the limit allowed", 14, LW, "start", cls="fade", d=c_big, bold=True),
    bar(170, C_SORT_BIG, C_SORT_BIG, CORAL, c_sort),
    txt(26, 185, f"sort every turn: {C_SORT_BIG:,}", 13, INK, "start", cls="fade", d=c_sort + 0.6, bold=True),
    bar(196, C_HEAP_BIG, C_SORT_BIG, LIME, c_heap),
    txt(30, 211, f"heap: {C_HEAP_BIG:,}", 13, LIME, "start", cls="fade", d=c_heap + 0.4, bold=True),
    txt(180, 246, "comparisons counted on one random pile", 13, MUT, cls="fade", d=c_heap + 0.6),
    txt(180, 272, "weights 1 to 1000, bars to scale", 13, MUT, cls="fade", d=c_heap + 0.8),
])

# ---------- Watch out: reading the top of an empty heap ----------
C = card("The heap can end empty.")
u_if = at(C, "If the last two")
u_van = at(C, "both vanish")
u_empty = at(C, "Then the heap is empty")
u_crash = at(C, "reading its top crashes", word=3)
u_ex = at(C, "Eight five and three")
u_check = at(C, "So check for an empty heap")
try:
    last_stone_weight_no_check([8, 5, 3])
    raise SystemExit("the bug did not crash")
except IndexError:
    pass
BUG = [(1, [("return ", KW), ("-heap[0]", CORAL)])]
FIX = [(1, [("return ", KW), ("-heap[0] ", LIME), ("if ", KW), ("heap ", W), ("else ", KW), ("0", LIME)])]
BASE = 182
b8, b5, b3 = Stone(8, (60, BASE)), Stone(5, (114, BASE)), Stone(3, (168, BASE))
b8.mark("hit", 0.6)                  # silent setup while the title is read, so two equal stones are left
b5.mark("hit", 0.6)
b8.gone = b5.gone = min(1.4, u_if - 0.6)
n3 = Stone(3, (60, BASE), appear=b8.gone)
for s in (n3, b3):
    s.mark("hit", u_if, u_van)
    s.mark("bad", u_van)
    s.gone = u_van + 0.9
wo = [code_window(BUG, y0=8, lh=20, d0=0.2),
      txt(236, 91, "example: 8, 5, 3", 13, MUT, cls="fade", d=0.4),
      g("fade", u_ex, frame_box(172, 76, 128, 22, LIME, 1.5, 6)),
      b8.render(), b5.render(), b3.render(), n3.render(),
      line(16, BASE + 4, 236, BASE + 4, MID, 3),
      g("fade", u_empty, frame_box(36, 132, 156, 44, MUT, 1.5, 8, True) + txt(114, 160, "heap = []", 15, LW, code=True)),
      g("shake", u_crash, g("fade", u_crash, cell(248, 132, 100, 44, "crash ✗", "bad", 15))),
      g("fade", u_check, code_window(FIX, y0=200, lh=20, d0=u_check)),
      caption("empty heap: return 0 ✓", u_check + 0.6, y=284, fs=16)]
figs["WatchOut"] = "\n".join(wo)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))

# the code on the cards must match the tested file line for line
SRC = open(os.path.join(HERE, "solution.py")).read()
fn_src = SRC.split("def last_stone_weight(stones):")[1].split("\n\n\n")[0]
body = ["import heapq", "def last_stone_weight(stones):"] + [l.strip() for l in fn_src.splitlines() if l.strip()]
assert body == ["".join(t for t, _ in p) for _, p in CODE], body
assert "\nimport heapq\n" in SRC
assert "".join(t for t, _ in FIX[0][1]) == body[-1]
assert "".join(t for t, _ in BUG[0][1]) in [l.strip() for l in SRC.split("def last_stone_weight_no_check")[1].split("\n\n\n")[0].splitlines()]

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
