"""Generate the lc-hand-of-straights short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-hand-of-straights/figures.py src/components/shorts/figures/lc-hand-of-straights
Walk timings come from public/shorts/lc-hand-of-straights/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys
from collections import Counter

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (can_group_every_run, count_steps, count_trace,  # noqa: E402
                      every_run_trace, hand_order_shortcut, is_n_straight_hand,
                      list_moves, list_trace)

OUT = sys.argv[1]
SLUG = "lc-hand-of-straights"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

MAIN = [9, 3, 2, 4, 8, 3, 2, 4, 10, 3, 5, 4]
GAP = [4, 5, 6, 7, 8, 10]
SEARCH = [5, 4, 8, 3, 7, 6]
FEW = [6, 6, 7, 8, 8, 9]
ORDER = [8, 6, 7]
HARD = [10 * g + i for g in range(1, 9) for i in range(3)] + [90, 91, 93]
SORTED = sorted(MAIN)
GROUPS = [g for g, _ in list_trace(MAIN, 3)]
assert GROUPS == [[2, 3, 4], [2, 3, 4], [3, 4, 5], [8, 9, 10]]
assert is_n_straight_hand(MAIN, 3) and not is_n_straight_hand(GAP, 3)
STATS = {"calls": 0, "states": set()}
assert not can_group_every_run(HARD, 3, STATS)
CALLS, STATES = STATS["calls"], len(STATS["states"])
assert (CALLS, STATES) == (109_601, 256)
BIG = list(range(10_000))
MOVES, TAKES = list_moves(BIG, 5), count_steps(BIG, 5)
assert (MOVES, TAKES) == (49_995_000, 10_000)
SORT_BOUND = round(len(BIG) * math.log2(len(BIG)))
COUNT_WORK = len(BIG) + SORT_BOUND + TAKES
assert 150_000 < COUNT_WORK < 155_000

# ---------- narration timings ----------
YAML_PATH = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(YAML_PATH):  # first draw: the YAML is added after its figures exist
    YAML_PATH = f"/tmp/claude-1000/problems-{SLUG}/{SLUG}.yaml"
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


# ---------- helpers (from the two-pointers and task-scheduler templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(str(s))}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, "600", cls, d)


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 344, text
    return bold(180, y, text, fs, color, cls="fade", d=d)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def move(d, dx, dy, body):
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{body}</g>'


STATE = {"on": (LW, G), "hit": (LIME, G), "bad": (CORAL, INK), "off": (MID, MUT)}


def pc(x, y, v, w=26, h=36, state="on", fs=None):
    """A playing card with its value."""
    fill, ink = STATE[state]
    fs = fs or min(17, round(w * 0.6))
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')


def gap_card(x, y, w=26, h=36, v="", color=MID):
    """A dashed outline where a card is missing or has left."""
    out = f'<rect x="{x + 1:g}" y="{y + 1:g}" width="{w - 2}" height="{h - 2}" rx="5" fill="{P}" stroke="{color}" stroke-width="1.6" stroke-dasharray="4 3"/>'
    if v != "":
        fs = min(16, round(w * 0.55))
        out += f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{color}">{v}</text>'
    return out


def panel(x, y, w, h, stroke=MID):
    return f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="10" fill="{P}" stroke="{stroke}" stroke-width="1.5"/>'


def ring(x, y, w, h, color=LIME, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


# ---------- the twelve-card hand ----------
def row_xy(i, y):
    """Position i of a 12-card row."""
    return 13 + i * 28, y


def slot_xy(g_, j, y0=118, dy=74):
    """Card j of group box g_, in a 2 by 2 grid."""
    bx, by = 12 + (g_ % 2) * 174, y0 + (g_ // 2) * dy
    return bx + 17 + j * 44, by + 10


def group_boxes(y0=118, dy=74):
    return "".join(panel(12 + (k % 2) * 174, y0 + (k // 2) * dy, 162, 64) for k in range(4))


def assign(order):
    """For each group and position, the index in `order` of the card it takes."""
    used, out = set(), []
    for grp in GROUPS:
        picks = []
        for v in grp:
            i = next(i for i, c in enumerate(order) if c == v and i not in used)
            used.add(i)
            picks.append(i)
        out.append(picks)
    assert len(used) == 12
    return out


figs = {}

# ---------- Cover ----------
cv = [bold(180, 26, "12 cards, groups of 3", 15, LW)]
cv += [pc(*row_xy(i, 40), v) for i, v in enumerate(MAIN)]
cv.append(group_boxes(y0=96, dy=72))
for k, grp in enumerate(GROUPS):
    cv.append(g("fade", 0.3 + 0.25 * k, "".join(pc(*slot_xy(k, j, 96, 72), v, 40, 44, "hit", 18) for j, v in enumerate(grp))))
cv.append(caption("Every card used: yes ✓", 0.2, y=274, fs=19))
figs["Cover"] = "\n".join(cv)

# ---------- The problem ----------
C = card("Split the whole hand")
t_like, t_every, t_four, t_yes = at(C, "like two"), at(C, "every card goes"), at(C, "four groups"), at(C, "answer is yes")
pr = [bold(13, 24, "hand", 13, MUT, "start", "fade", 0.2), bold(347, 24, "group size 3", 14, LIME, "end", "fade", at(C, "size is three"))]
pr += [gap_card(*row_xy(i, 36)) for i in range(12)]
pr.append(g("fade", at(C, "each group"), group_boxes()))
times = [t_like, t_every, t_every + 0.8, t_every + 1.6]
assert times == sorted(times), times
for k, picks in enumerate(assign(MAIN)):
    for j, i in enumerate(picks):
        x, y = slot_xy(k, j)
        sx, sy = row_xy(i, 36)
        # the same size as the hand card, so cards do not overlap in the row
        pr.append(move(times[k] + 0.18 * j, sx - x - 6, sy - y - 4, pc(x + 6, y + 4, GROUPS[k][j])))
pr.append(caption("4 groups: yes ✓", t_yes, y=284, fs=17))
figs["TheProblem"] = "\n".join(pr)

# ---------- Missing nine ----------
C = card("The right number")
t_six, t_456, t_no9, t_ten, t_take, t_ans = (at(C, "six cards"), at(C, "four five and"), at(C, "no nine"),
                                             at(C, "so the ten"), at(C, "no group can"), at(C, "answer is no"))


def vx(v):
    return 14 + (v - 4) * 49


mn = [bold(14, 24, "6 cards, groups of 3", 14, LW, "start", "fade", t_six)]
mn += [gap_card(vx(v), 40, 38, 48) for v in (4, 5, 6)]
for v in (7, 8):
    mn.append(g("pop", t_six + 0.1 * (v - 4), pc(vx(v), 40, v, 38, 48)))
mn.append(g("pop", t_six + 0.5, g("shake", t_ten, pc(vx(10), 40, 10, 38, 48))))
mn.append(g("fade", t_ten + 0.3, pc(vx(10), 40, 10, 38, 48, "bad")))
mn.append(g("pop", t_no9, gap_card(vx(9), 40, 38, 48, 9, CORAL)))
mn.append(bold(vx(9) + 19, 110, "missing", 13, CORAL, cls="fade", d=t_no9 + 0.2))
mn.append(g("fade", t_456 - 0.2, panel(76, 144, 208, 70)))
for j, v in enumerate((4, 5, 6)):
    x, y = 92 + j * 66, 154
    mn.append(g("pop", t_six + 0.1 * j, move(t_456 + 0.2 * j, vx(v) - x, 40 - y, pc(x, y, v, 44, 50, "hit"))))
mn.append(bold(180, 236, "7 and 8 have no third card either", 13, MUT, cls="fade", d=t_take))
mn.append(caption("No full split exists: no ✗", t_ans, y=276, color=CORAL, fs=17))
figs["MissingNine"] = "\n".join(mn)

# ---------- The rules ----------
C = card("Ten thousand cards")
rules = [(at(C, "at most ten"), "1 to 10,000 cards", "values can repeat", at(C, "can repeat")),
         (at(C, "a card can"), "values from 0 to 1,000,000,000", "a slot per number is too big", at(C, "so a slot")),
         (at(C, "the group size"), "group size from 1 to the hand", "one group can use every card", at(C, "the whole hand")),
         (at(C, "if the cards"), "8 cards in groups of 3?", "they do not divide: no", at(C, "say no"))]
rl = []
for k, (t, a, b, tb) in enumerate(rules):
    y = 8 + k * 72
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="62" rx="10" fill="{P}"/>' + bold(24, y + 25, a, 15, LW, "start")))
    rl.append(bold(24, y + 48, "→ " + b, 14, CORAL if k == 3 else LIME, "start", "fade", max(tb, t + 0.4)))
figs["TheRules"] = "\n".join(rl)

# ---------- Think first: three places ----------
C = card("Which card has the fewest")
t_first, t_second, t_third, t_mid, t_q = (at(C, "first second or", 0), at(C, "first second or", 1),
                                          at(C, "second or third", 2), at(C, "a middle card"), at(C, "is there a card"))
tp = [bold(180, 22, "where can a 7 sit in its group?", 14, LW, cls="fade", d=0.3)]
for k, (start, label, t) in enumerate([(7, "first", t_first), (6, "second", t_second), (5, "third", t_third)]):
    y = 36 + k * 58
    row = bold(20, y + 29, label, 14, MUT, "start")
    row += "".join(pc(118 + j * 48, y, start + j, 40, 46, "hit" if start + j == 7 else "on", 18) for j in range(3))
    tp.append(g("up", t, row))
tp.append(g("pop", t_mid, panel(268, 90, 84, 54, LIME) + bold(310, 114, "3 ways", 16, LIME) + bold(310, 134, "a choice", 13, MUT)))
tp.append(caption("Is any card stuck with one way?", t_q, y=244, fs=16))
tp.append(g("fade", t_q + 0.4, "".join(pc(13 + i * 28, 254, v, 26, 34) for i, v in enumerate(MAIN))))
figs["ThreePlaces"] = "\n".join(tp)

# ---------- The obvious way: try groups ----------
C = card("Try a group")
TRIES = every_run_trace(SEARCH, 3)
assert [(s, ok) for s, _, ok in TRIES] == [(5, False), (4, False), (3, True)]
t_five, t_left, t_back, t_four, t_stuck, t_three, t_678, t_yes = (
    at(C, "first try"), at(C, "three four and"), at(C, "back up", 0, 2), at(C, "try four five"),
    at(C, "three seven and"), at(C, "try three four"), at(C, "now six seven"), at(C, "answer is yes"))
tg = [bold(14, 34, "hand", 13, MUT, "start", "fade", 0.2)]
tg += [g("pop", 0.3 + 0.08 * i, pc(70 + i * 40, 8, v, 32, 40)) for i, v in enumerate(SEARCH)]
tg.append(bold(346, 34, "size 3", 13, MUT, "end", "fade", 0.3))
when = [(t_five, t_left, t_back), (t_four, t_stuck, t_stuck + 1.2), (t_three, t_678, t_yes)]
for k, ((start, rest, ok), (ta, tb, tc)) in enumerate(zip(TRIES, when)):
    y = 74 + k * 60
    tg.append(g("fade", ta, bold(14, y - 5, f"try {start} first", 13, MUT, "start")))
    tg += [g("pop", ta + 0.15 * j, pc(14 + j * 34, y, start + j, 30, 38, "hit")) for j in range(3)]
    tg.append(g("fade", tb, txt(128, y + 24, "left", 13, MUT)))
    state = "hit" if ok else "bad"
    tg += [g("pop", tb + 0.15 * j, pc(150 + j * 34, y, v, 30, 38, state if ok else "on")) for j, v in enumerate(rest)]
    if ok:
        tg.append(g("pop", tc, bold(312, y + 28, "✓", 24, LIME)))
    else:
        tg.append(g("pop", tc, bold(312, y + 27, "✗", 22, CORAL)))
        tg.append(bold(346, y - 5, "back up", 13, CORAL, "end", "fade", tc))
tg.append(caption("A dead end means guess again.", t_yes + 0.5, y=274, color=LW, fs=14))
figs["TryGroups"] = "\n".join(tg)

# ---------- The cost of trying: same leftovers ----------
C = card("The same leftovers")
t_easy, t_bad, t_order, t_calls, t_states = (at(C, "eight easy"), at(C, "three cards that"), at(C, "every order"),
                                             at(C, "over a hundred"), at(C, "two hundred and"))
sl = []
for k in range(8):
    x, y = 8 + (k % 4) * 88, 8 + (k // 4) * 32
    sl.append(g("pop", t_easy + 0.1 * k, panel(x, y, 80, 26) + bold(x + 40, y + 18, f"{10 * k + 10}–{10 * k + 12}", 13, LW)))
sl.append(g("pop", t_bad, "".join(pc(122 + j * 40, 74, v, 34, 30, "bad", 15) for j, v in enumerate((90, 91, 93)))))
sl.append(bold(346, 94, "never fit", 13, CORAL, "end", "fade", t_bad + 0.3))
for k, (a, t) in enumerate((("take A, then B", t_order), ("take B, then A", t_order + 0.5))):
    y = 114 + k * 30
    sl.append(g("fade", t, panel(8, y, 130, 24) + txt(73, y + 17, a, 13, LW)))
    sl.append(f'<path class="draw" style="--d:{t + 0.3:.2f}s" pathLength="1" d="M140 {y + 12} L200 141" stroke="{MUT}" stroke-width="2" fill="none"/>')
sl.append(g("pop", t_order + 1.2, panel(202, 118, 150, 46, LIME) + bold(277, 138, "same 21 cards", 14, LW) + bold(277, 156, "left over", 13, MUT)))
BARW = 320
sl.append(bold(20, 196, "calls made", 13, MUT, "start", "fade", t_calls))
sl.append(f'<rect class="grow" style="--d:{t_calls:.2f}s" x="20" y="202" width="{BARW}" height="20" rx="3" fill="{CORAL}"/>')
sl.append(bold(340, 196, f"{CALLS:,}", 15, CORAL, "end", "fade", t_calls + 0.5))
sl.append(bold(20, 246, "different leftover sets", 13, MUT, "start", "fade", t_states))
sl.append(f'<rect class="grow" style="--d:{t_states:.2f}s" x="20" y="252" width="{BARW * STATES / CALLS:.2f}" height="20" fill="{LIME}"/>')
sl.append(bold(340, 246, str(STATES), 15, LIME, "end", "fade", t_states + 0.4))
sl.append(txt(30, 267, "(drawn to the same scale)", 12, MUT, "start", cls="fade", d=t_states + 0.8))
figs["SameLeftovers"] = "\n".join(sl)

# ---------- The key idea ----------
C = card("The smallest card has")
t_small, t_low, t_sec, t_first, t_so, t_take, t_next, t_next2, t_noguess, t_greedy = (
    at(C, "look at the smallest"), at(C, "nothing lower"), at(C, "cannot be second"), at(C, "must be first"),
    at(C, "so its group"), at(C, "take it"), at(C, "the next number"), at(C, "and the next"),
    at(C, "no guessing"), at(C, "greedy pattern"))
ms = [pc(*row_xy(i, 12), v) for i, v in enumerate(SORTED)]
ms.append(g("pop", t_small + 0.5, ring(13, 12, 26, 36)))
ms.append(bold(13, 70, "smallest: 2, and there is no 1", 14, LIME, "start", "fade", t_low))
ROWS = [("third", 2, t_sec + 0.6), ("second", 1, t_sec), ("first", 0, None)]
for k, (label, pos, t_cross) in enumerate(ROWS):
    y = 86 + k * 52
    body = bold(20, y + 27, label, 14, MUT, "start")
    body += "".join(gap_card(110 + j * 48, y, 40, 42) for j in range(3) if j != pos)
    body += pc(110 + pos * 48, y, 2, 40, 42, "hit", 18)
    ms.append(g("fade", t_low + 0.3, body))
    if t_cross:
        ms.append(g("pop", t_cross, bold(284, y + 29, "✗", 22, CORAL)))
        ms.append(g("fade", t_cross + 0.4, f'<rect x="12" y="{y - 3}" width="250" height="48" fill="{G}" opacity="0.65"/>'))
y = 86 + 2 * 52
ms.append(g("pop", t_first, ring(110, y, 136, 42)))
ms.append(g("pop", t_next, pc(158, y, 3, 40, 42, "hit", 18)))
ms.append(g("pop", t_next2, pc(206, y, 4, 40, 42, "hit", 18)))
ms.append(g("pop", t_next2 + 0.4, bold(284, y + 29, "✓", 24, LIME)))
ms.append(bold(180, 256, "no guessing, no backing up", 14, LW, cls="fade", d=t_noguess))
ms.append(caption("Greedy: make the forced move.", t_greedy, y=284, fs=16))
figs["MustStart"] = "\n".join(ms)

# ---------- Why it works ----------
C = card("Every answer contains")
t_sup, t_two, t_put, t_one, t_none, t_group, t_lose, t_miss, t_nosplit = (
    at(C, "suppose some"), at(C, "the two has"), at(C, "to put two"), at(C, "need a one"), at(C, "there is none"),
    at(C, "so the group"), at(C, "taking it can"), at(C, "if a card"), at(C, "no split exists"))
fg = [bold(180, 22, "any full split puts the 2 somewhere", 14, LW, cls="fade", d=t_two)]
fg.append(g("fade", t_put, gap_card(62, 36, 40, 44, 1, CORAL) + pc(110, 36, 2, 40, 44, "on", 18) + pc(158, 36, 3, 40, 44, "on", 18)))
fg.append(g("pop", t_none, bold(226, 65, "✗", 22, CORAL)))
fg.append(bold(248, 64, "no 1", 14, CORAL, "start", "fade", t_one))
fg.append(g("fade", t_group, "".join(pc(62 + j * 48, 98, v, 40, 44, "hit", 18) for j, v in enumerate((2, 3, 4)))))
fg.append(g("pop", t_group + 0.5, bold(226, 127, "✓", 24, LIME)))
fg.append(bold(248, 126, "the only way", 13, LIME, "start", "fade", t_group + 0.7))
fg.append(bold(180, 168, "so take it: every answer has it", 14, LW, cls="fade", d=t_lose))
fg.append(g("fade", t_miss, bold(14, 222, "4 missing?", 14, MUT, "start") + pc(110, 194, 2, 40, 44, "on", 18)
            + pc(158, 194, 3, 40, 44, "on", 18) + gap_card(206, 194, 40, 44, 4, CORAL)))
fg.append(g("pop", t_nosplit, bold(276, 223, "✗", 22, CORAL)))
fg.append(caption("A forced move is always safe.", t_nosplit + 0.5, y=274, fs=16))
figs["ForcedGroup"] = "\n".join(fg)

# ---------- The walk on a sorted list ----------
C = card("Sort the hand")
t_sort, t_g1, t_g2, t_g3, t_g4, t_empty = (at(C, "sort the cards"), at(C, "take two three"), at(C, "take another"),
                                           at(C, "take three four"), at(C, "last comes"), at(C, "hand is empty"))
t_front = [at(C, "the front is", 0, 1), at(C, "the front is", 0, 2), at(C, "front is three"), t_g4]
ORDERED = sorted(range(12), key=lambda i: MAIN[i])     # sorted position -> hand index
pl = [bold(13, 24, "sorted hand", 13, MUT, "start", "fade", t_sort)]
pl.append(g("fade", t_sort + 0.2, "".join(gap_card(*row_xy(i, 36)) for i in range(12))))
pl.append(group_boxes())
t_fly = [t_g1, t_g2, t_g3, t_g4]
assert t_sort + 0.5 < t_fly[0] and t_fly == sorted(t_fly), t_fly
for k, picks in enumerate(assign(SORTED)):
    for j, s in enumerate(picks):
        x, y = slot_xy(k, j)
        sx, sy = row_xy(s, 36)
        hx, _ = row_xy(ORDERED[s], 36)
        body = pc(x + 6, y + 4, SORTED[s])
        pl.append(move(t_sort + 0.3, hx - sx, 0, move(t_fly[k] + 0.2 * j, sx - x - 6, sy - y - 4, body)))
left = [12, 9, 6, 3, 0]
for k in range(5):
    t_in = t_sort if k == 0 else t_fly[k - 1] + 0.6
    el = bold(347, 96, f"{left[k]} cards left", 14, LW, "end", "fade", t_in)
    if k < 4:
        el = g("out", t_fly[k] + 0.55, el)
    pl.append(el)
for k, t in enumerate(t_front):
    el = g("fade", t - 0.1, bold(13, 96, f"front: {GROUPS[k][0]}", 14, LIME, "start"))
    el = g("out", t_front[k + 1] - 0.15 if k < 3 else t_empty, el)
    pl.append(el)
pl.append(caption("Hand is empty: yes ✓", t_empty, y=284, fs=17))
figs["PeelGroups"] = "\n".join(pl)

# ---------- The cost of the list ----------
C = card("Taking cards out")
t_leaves, t_shift, t_ten, t_fifty, t_two = (at(C, "a card leaves"), at(C, "shifts up"), at(C, "with ten thousand"),
                                            at(C, "fifty million"), at(C, "the two equal"))
sh = [bold(13, 24, "take the front card", 14, LW, "start", "fade", 0.3)]
sh += [gap_card(*row_xy(i, 40)) for i in range(12)]
sh.append(g("out", t_leaves + 0.4, f'<g class="lift" style="--d:{t_leaves:.2f}s">{pc(13, 40, 2, state="bad")}</g>'))
for i, v in enumerate(SORTED[1:]):   # every card behind slides one place to the left
    x, y = row_xy(i, 40)
    sh.append(move(t_shift + 0.07 * i, 28, 0, pc(x, y, v)))
sh.append(bold(180, 96, "← 11 cards move, for one removal", 13, CORAL, cls="fade", d=t_shift + 0.3))
sh.append(bold(14, 132, "10,000 different cards", 13, MUT, "start", "fade", t_ten))
sh.append(f'<rect class="grow" style="--d:{t_fifty:.2f}s" x="14" y="140" width="332" height="26" rx="4" fill="{CORAL}"/>')
sh.append(bold(346, 188, "about 50,000,000 moves", 16, CORAL, "end", "fade", t_fifty + 0.4))
for k in range(2):
    x = 40 + k * 156
    sh.append(g("up", t_two + 0.5 * k, panel(x, 204, 124, 52) + "".join(pc(x + 10 + j * 36, 212, v, 32, 36) for j, v in enumerate((2, 3, 4)))))
sh.append(caption("The same group, built twice.", t_two + 1.2, y=284, color=LW, fs=15))
figs["Shifting"] = "\n".join(sh)

# ---------- A better rung: count copies ----------
C = card("Equal cards start")
t_never, t_start, t_need, t_count, t_both = (at(C, "never share"), at(C, "so two groups"), at(C, "both need"),
                                             at(C, "keep a count"), at(C, "take both groups"))
cc = [g("fade", 0.3, panel(96, 8, 110, 58, CORAL) + pc(108, 16, 2, 38, 42, "on", 18) + pc(156, 16, 2, 38, 42, "on", 18))]
cc.append(g("pop", t_never, bold(232, 45, "✗", 24, CORAL)))
cc.append(bold(254, 43, "no repeats", 13, CORAL, "start", "fade", t_never + 0.3))
for k in range(2):
    x0 = 24 + k * 170
    cc.append(g("fade", t_start, panel(x0, 80, 142, 58)))
    cc.append(g("pop", t_start + 0.25 * k, pc(x0 + 9, 88, 2, 38, 42, "hit", 18)))
    cc.append(g("pop", t_need + 0.25 * k, pc(x0 + 52, 88, 3, 38, 42, "on", 18) + pc(x0 + 95, 88, 4, 38, 42, "on", 18)))
CNT = sorted(Counter(MAIN).items())


def col_x(k):
    return 14 + k * 48


cc.append(bold(14, 166, "how many of each value", 13, MUT, "start", "fade", t_count))
for k, (v, n) in enumerate(CNT):
    cc.append(g("pop", t_count + 0.12 * k, pc(col_x(k), 176, v, 40, 36, "on", 16) + panel(col_x(k), 218, 40, 30) + bold(col_x(k) + 20, 239, f"×{n}", 15, LW)))
cc.append(g("pop", t_both, ring(col_x(0), 176, 136, 72)))
cc.append(caption("Take 2 from each: both at once.", t_both + 0.3, y=282, fs=16))
figs["CountCopies"] = "\n".join(cc)


# ---------- the counting walk ----------
def count_table(changes, pointer):
    """changes: per column [(time, value), ...]; pointer: [(time, column), ...]."""
    out = []
    for k, (v, _) in enumerate(CNT):
        out.append(pc(col_x(k), 36, v, 40, 36, "on", 16) + panel(col_x(k), 78, 40, 34))
        vals = changes[k]
        for i, (t, n) in enumerate(vals):
            colour = MUT if n == 0 else LW
            el = bold(col_x(k) + 20, 101, n, 17, colour, cls="fade", d=t)
            if i + 1 < len(vals):
                el = g("out", vals[i + 1][0] - 0.05, el)
            out.append(el)
    first_t = pointer[0][0]
    # drawn at its last stop, with one move per step back to the first
    last_k = pointer[-1][1]
    body = (f'<path d="M{col_x(last_k) + 20} 116 l7 10 h-14 Z" fill="{LIME}"/>'
            + bold(col_x(last_k) + 20, 141, "here", 13, LIME))
    for i in range(len(pointer) - 1, 0, -1):
        t, k = pointer[i]
        body = move(t, (pointer[i - 1][1] - k) * 48, 0, body)
    out.append(g("fade", first_t, body))
    return "".join(out)


def cluster_x(k):
    return 12 + k * 86


def tray(k, grp, d, state="hit"):
    x = cluster_x(k)
    return g("up", d, panel(x, 178, 80, 44) + "".join(pc(x + 4 + j * 25, 183, v, 22, 34, state, 13) for j, v in enumerate(grp)))


TR = count_trace(MAIN, 3)
assert [(lo, need) for lo, need, _ in TR] == [(2, 2), (3, 1), (4, 0), (5, 0), (8, 1), (9, 0), (10, 0)]
S0 = dict(CNT)
S1, S2, S3 = TR[0][2], TR[1][2], TR[4][2]

C = card("Two groups open")
t_here, t_has, t_take, t_3, t_left, t_starts, t_takes = (
    at(C, "here are the"), at(C, "two has a"), at(C, "take two from"), at(C, "three has one"),
    at(C, "one copy left"), at(C, "so one group"), at(C, "takes one from"))
take1 = [t_take + 0.6, t_take + 1.1, t_take + 1.6]
take2 = [t_takes + 0.5, t_takes + 1.0, t_takes + 1.5]
assert take1[-1] < t_3 < t_takes, (take1, t_3)
changes = []
for k, (v, n) in enumerate(CNT):
    ch = [(0.3, n)]
    if S1[v] != n:
        ch.append((take1[[2, 3, 4].index(v)], S1[v]))
    if S2[v] != S1[v]:
        ch.append((take2[[3, 4, 5].index(v)], S2[v]))
    changes.append(ch)
wc = [bold(14, 22, "value and copies left", 13, MUT, "start", "fade", t_here),
      count_table(changes, [(t_has, 0), (t_3, 1)])]
wc.append(g("out", t_3, bold(347, 22, "need 2", 15, LIME, "end", "fade", t_has + 0.5)))
wc.append(bold(347, 22, "need 1", 15, LIME, "end", "fade", t_left))
wc.append(bold(14, 168, "groups made", 13, MUT, "start", "fade", take1[0]))
wc.append(tray(0, [2, 3, 4], take1[-1] + 0.3))
wc.append(tray(1, [2, 3, 4], take1[-1] + 0.3))
wc.append(tray(2, [3, 4, 5], take2[-1] + 0.3))
wc.append(bold(92, 244, "2 groups, one step", 14, LIME, cls="fade", d=take1[-1] + 0.6))
wc.append(caption("Each card is taken exactly once.", take2[-1] + 0.8, y=280, color=LW, fs=14))
figs["WalkCounts"] = "\n".join(wc)

C = card("A count of zero")
t_45, t_skip, t_8, t_take, t_910, t_zero, t_yes = (
    at(C, "four and five"), at(C, "skip them"), at(C, "next is eight"), at(C, "take one from"),
    at(C, "nine and ten are"), at(C, "every count is"), at(C, "answer is yes"))
take3 = [t_take + 0.5, t_take + 1.0, t_take + 1.5]
assert t_skip < t_8 < t_take and take3[-1] < t_910 + 0.6, (take3, t_910)
changes = []
for k, (v, n) in enumerate(CNT):
    ch = [(0.3, S2[v])]
    if S3[v] != S2[v]:
        ch.append((take3[[8, 9, 10].index(v)], S3[v]))
    changes.append(ch)
wf = [bold(14, 22, "value and copies left", 13, MUT, "start", "fade", 0.3),
      count_table(changes, [(t_45, 2), (t_45 + 0.7, 3), (t_8, 4), (t_910, 5), (t_910 + 0.7, 6)])]
wf.append(g("out", t_8, bold(347, 22, "0: skip", 15, MUT, "end", "fade", t_skip)))
wf.append(g("out", t_910, bold(347, 22, "need 1", 15, LIME, "end", "fade", t_8 + 0.5)))
wf.append(bold(347, 22, "0: skip", 15, MUT, "end", "fade", t_910 + 0.3))
wf.append(bold(14, 168, "groups made", 13, MUT, "start", "fade", 0.3))
wf += [tray(0, [2, 3, 4], 0.3), tray(1, [2, 3, 4], 0.35), tray(2, [3, 4, 5], 0.4)]
wf.append(tray(3, [8, 9, 10], take3[-1] + 0.3))
wf.append(bold(180, 246, "every count is 0", 15, LW, cls="fade", d=t_zero))
wf.append(caption("4 groups: yes ✓", t_yes, y=280, fs=17))
figs["WalkFinish"] = "\n".join(wf)

# ---------- Edge case: too few copies ----------
C = card("Too few copies")
FT = count_trace(FEW, 3)
assert FT == [(6, 2, None)]
t_two6, t_must, t_each, t_only, t_stop, t_missing = (
    at(C, "two sixes"), at(C, "two groups must"), at(C, "each one needs"), at(C, "only one"),
    at(C, "stop right"), at(C, "a missing value"))
tf = [bold(14, 22, "value and copies left", 13, MUT, "start", "fade", 0.3)]
for k, (v, n) in enumerate(sorted(Counter(FEW).items())):
    x = 68 + k * 60
    tf.append(g("pop", 0.3 + 0.1 * k, pc(x, 34, v, 44, 36, "on", 16) + panel(x, 74, 44, 32) + bold(x + 22, 96, f"×{n}", 15, LW)))
tf.append(g("pop", t_two6 + 0.3, ring(68, 34, 44, 72)))
for k in range(2):
    x0 = 24 + k * 170
    tf.append(g("fade", t_must, panel(x0, 126, 142, 58) + gap_card(x0 + 52, 134, 38, 42, 7) + gap_card(x0 + 95, 134, 38, 42, 8)))
    tf.append(g("pop", t_must + 0.25 * k, pc(x0 + 9, 134, 6, 38, 42, "hit", 18)))
tf.append(g("pop", t_each + 0.5, pc(76, 134, 7, 38, 42, "hit", 18)))
tf.append(g("pop", t_only, ring(128, 34, 44, 72, CORAL)))
tf.append(g("shake", t_only + 0.4, g("fade", t_only, gap_card(246, 134, 38, 42, 7, CORAL))))
tf.append(bold(265, 204, "no 7 left", 14, CORAL, cls="fade", d=t_only + 0.4))
tf.append(bold(180, 240, "needs 2 sevens, has 1: answer no ✗", 15, CORAL, cls="fade", d=t_stop))
tf.append(caption("A missing value has a count of 0.", t_missing, y=276, color=LW, fs=14))
figs["TooFew"] = "\n".join(tf)

# ---------- the code ----------
KW = {"def", "for", "in", "return", "if", "not", "else", "and", "or", "while"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else (MUT if tok in ("False", "True") else LW)
        if parts and (parts[-1][1] == col or tok.isspace()):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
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


C = card("Count, then walk")
LINES = source_lines("is_n_straight_hand")
assert len(LINES) == 12
marks = [(1, 2, at(C, "if the cards")), (3, 3, at(C, "count each value")), (4, 4, at(C, "go through")),
         (5, 7, at(C, "if copies remain")), (10, 10, at(C, "take that many")),
         (8, 9, at(C, "if any value")), (11, 11, at(C, "otherwise return"))]
assert [m[2] for m in marks] == sorted(m[2] for m in marks)
Y0, FS, LH = 8, 13, 20
H = len(LINES) * LH + 34
assert Y0 + H <= 292
cd = [f'<rect x="8" y="{Y0}" width="344" height="{H}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      f'<circle cx="26" cy="{Y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{Y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{Y0 + 16}" r="4" fill="{LIME}"/>']
for k, (a, b, t) in enumerate(marks):
    bar = g("fade", t, f'<rect x="14" y="{Y0 + 44 + a * LH - FS - 2}" width="332" height="{(b - a + 1) * LH}" rx="4" fill="{MID}"/>')
    cd.append(bar if k == len(marks) - 1 else g("out", marks[k + 1][2] - 0.15, bar))
for i, (ind, parts) in enumerate(LINES):
    assert 22 + 16 * ind + sum(len(t) for t, _ in parts) * FS * 0.6 <= 346, (ind, parts)
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
    cd.append(f'<text class="fade code" style="--d:{0.2 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{Y0 + 44 + i * LH}" font-size="{FS}" fill="{LW}">{spans}</text>')
figs["CodeCount"] = "\n".join(cd)

# ---------- The cost: bars ----------
C = card("Counting cuts millions")
t_fifty, t_reads, t_sorts, t_takes, t_total = (at(C, "fifty million"), at(C, "reads each card"), at(C, "sorts the values"),
                                               at(C, "takes from counts"), at(C, "a hundred and fifty"))
W = 332
cb = [bold(14, 24, "10,000 different cards, groups of 5", 13, MUT, "start", "fade", 0.3),
      bold(14, 58, "list: remove one by one", 15, CORAL, "start", "fade", 0.5),
      f'<rect class="grow" style="--d:{t_fifty:.2f}s" x="14" y="68" width="{W}" height="28" rx="4" fill="{CORAL}"/>',
      bold(346, 118, f"{MOVES:,} moves", 15, CORAL, "end", "fade", t_fifty + 0.5),
      bold(14, 154, "counts", 15, LIME, "start", "fade", t_reads),
      f'<rect class="grow" style="--d:{t_total:.2f}s" x="14" y="164" width="{W * COUNT_WORK / MOVES:.2f}" height="28" fill="{LIME}"/>',
      bold(346, 154, "same scale", 12, MUT, "end", "fade", t_total + 0.3)]
for k, (label, num, t) in enumerate([("read each card once", f"{len(BIG):,}", t_reads),
                                     ("sort the values, at most about", f"{SORT_BOUND:,}", t_sorts),
                                     ("take from counts", f"{TAKES:,}", t_takes)]):
    y = 214 + k * 22
    cb.append(g("fade", t, txt(30, y, label, 13, MUT, "start") + bold(340, y, num, 14, LW, "end")))
cb.append(caption(f"about {round(COUNT_WORK, -4):,} steps in all", t_total, y=286, fs=15))
figs["CostBars"] = "\n".join(cb)

# ---------- Watch out: hand order ----------
C = card("Start from the smallest")
assert hand_order_shortcut(ORDER, 3) is False and is_n_straight_hand(ORDER, 3) is True
t_walk, t_with, t_start, t_nine, t_no, t_but = (at(C, "do not walk"), at(C, "with eight six"), at(C, "start a group"),
                                                at(C, "needs a nine"), at(C, "say no"), at(C, "but six seven"))
ho = [bold(14, 34, "you hold", 13, MUT, "start", "fade", 0.2)]
ho += [g("pop", t_walk + 0.3 * i, pc(108 + i * 52, 8, v, 44, 46, "on", 18)) for i, v in enumerate(ORDER)]
ho.append(bold(14, 92, "held order: start at 8", 14, CORAL, "start", "fade", t_start))
ho.append(g("fade", t_start + 0.3, pc(84, 104, 8, 44, 46, "on", 18)))
ho.append(g("pop", t_nine, gap_card(136, 104, 44, 46, 9, CORAL) + gap_card(188, 104, 44, 46, 10, CORAL)))
ho.append(g("pop", t_no, bold(266, 135, "✗ no", 20, CORAL)))
ho.append(bold(14, 188, "smallest first: start at 6", 14, LIME, "start", "fade", t_but))
for i, v in enumerate((6, 7, 8)):
    x, y = 84 + i * 52, 200
    ho.append(g("fade", t_but, move(t_but + 0.4 + 0.2 * i, 108 + ORDER.index(v) * 52 - x, 8 - y, pc(x, y, v, 44, 46, "hit", 18))))
ho.append(g("pop", t_but + 1.4, bold(266, 231, "✓ yes", 20, LIME)))
ho.append(caption("Always open a group at the smallest.", t_but + 1.8, y=280, color=LW, fs=14))
figs["HeldOrder"] = "\n".join(ho)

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
    assert not l.strip() or l in SRC.split("\n"), l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
