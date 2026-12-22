"""Generate the lc-valid-sudoku short's figures (inner SVG only, no braces).

    python3 -I scripts/problems/lc-valid-sudoku/figures.py src/components/shorts/figures/lc-valid-sudoku

Boards, walk steps and read counts come from the tested module solution.py. The timings come from
the narration's word timings (public/shorts/lc-valid-sudoku/audio/manifest.json) when it exists.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (BAD, BOXES, FIRST, GOOD, SECOND, STUCK, box_number, is_valid_sudoku,  # noqa: E402
                      read_count, valid_by_groups, valid_by_looking, walk, wrong_box_number)

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "lc-valid-sudoku", "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(card, phrase, default, occ=1, end=False):
    """Start time (or end time) of a phrase in a card's narration. Card 1 is the cover."""
    if not MAN:
        return default
    c = MAN["cards"][card - 1]
    toks = [_norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    p = [_norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (card, phrase, c["text"])
    i = hits[occ - 1]
    return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=15, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def mono(x, y, s, fs=14, fill=LW, anchor="middle"):
    return (f'<text class="code" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}" '
            f'xml:space="preserve">{esc(s)}</text>')


def caption(text, d, y=286, color=LIME):
    return bold(180, y, text, 15, color, cls="fade", d=d)


def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'


def box(x, y, w, h, fill=P, rx=10, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def during(t0, t1, body):
    """Shows from t0 until t1."""
    return g("out", t1, g("fade", t0, body))


def staged(states, times):
    """states[k] shows from times[k] (None: from the start); each is gone before the next fades in."""
    out = []
    for k, (s, t) in enumerate(zip(states, times)):
        el = g("fade", t, s) if t is not None else s
        if k < len(states) - 1:
            el = g("out", times[k + 1] - 0.3, el)
        out.append(el)
    return "\n".join(out)


# ---------- the board ----------
class Grid:
    """A 9 x 9 board at (x, y) with cells of side s. Rows and columns count from 0."""

    def __init__(self, x, y, s, fs):
        self.x, self.y, self.s, self.fs = x, y, s, fs

    def xy(self, r, c):
        return self.x + c * self.s, self.y + r * self.s

    def mid(self, r, c):
        x, y = self.xy(r, c)
        return x + self.s / 2, y + self.s / 2

    def base(self):
        return box(self.x, self.y, 9 * self.s, 9 * self.s, P, 4)

    def row(self, r, fill=MID):
        return box(self.x, self.y + r * self.s, 9 * self.s, self.s, fill, 0)

    def col(self, c, fill=MID):
        return box(self.x + c * self.s, self.y, self.s, 9 * self.s, fill, 0)

    def block(self, b, fill=MID):
        return box(self.x + b % 3 * 3 * self.s, self.y + b // 3 * 3 * self.s, 3 * self.s, 3 * self.s, fill, 0)

    def lines(self):
        x0, y0, w = self.x, self.y, 9 * self.s
        thin = "".join(f"M{x0 + i * self.s:g} {y0:g}v{w:g}M{x0:g} {y0 + i * self.s:g}h{w:g}" for i in range(10) if i % 3)
        thick = "".join(f"M{x0 + i * self.s:g} {y0:g}v{w:g}M{x0:g} {y0 + i * self.s:g}h{w:g}" for i in (0, 3, 6, 9))
        return (f'<path d="{thin}" stroke="{MID}" stroke-width="1" fill="none"/>'
                f'<path d="{thick}" stroke="{MUT}" stroke-width="2" fill="none"/>')

    def digit(self, r, c, d, color=LW):
        x, y = self.mid(r, c)
        return (f'<text x="{x:g}" y="{y + self.fs * 0.36:g}" text-anchor="middle" font-size="{self.fs}" '
                f'font-weight="600" fill="{color}">{d}</text>')

    def digits(self, board, color=LW, dots=False):
        out = []
        for r in range(9):
            for c in range(9):
                if board[r][c] != ".":
                    out.append(self.digit(r, c, board[r][c], color))
                elif dots:
                    x, y = self.mid(r, c)
                    out.append(f'<circle cx="{x:g}" cy="{y:g}" r="1.8" fill="{MUT}"/>')
        return "".join(out)

    def tile(self, r, c, d, fill=LIME, ink=G):
        """A filled cell with its digit, drawn over the board."""
        x, y = self.xy(r, c)
        return box(x + 1, y + 1, self.s - 2, self.s - 2, fill, 4) + (self.digit(r, c, d, ink) if d else "")

    def frame(self, r, c, color=LIME, w=2.5):
        x, y = self.xy(r, c)
        return box(x, y, self.s, self.s, "none", 4, color, w)

    def outline_block(self, b, color=LIME, w=3):
        return box(self.x + b % 3 * 3 * self.s, self.y + b // 3 * 3 * self.s, 3 * self.s, 3 * self.s, "none", 4, color, w)

    def labels(self):
        out = [txt(self.x + i * self.s + self.s / 2, self.y - 6, str(i), 12, MUT) for i in range(9)]
        out += [txt(self.x - 9, self.y + i * self.s + self.s / 2 + 4, str(i), 12, MUT) for i in range(9)]
        return "".join(out)

    def board(self, board, under="", over="", labels=False, dots=False):
        """Background, highlights (under), lines, digits, then overlays (over)."""
        return "\n".join([self.base(), under, self.lines(), self.digits(board, dots=dots),
                          self.labels() if labels else "", over])


# ---------- the facts the cards show ----------
assert is_valid_sudoku(GOOD) and not is_valid_sudoku(BAD) and is_valid_sudoku(STUCK)
assert FIRST == (3, 5) and SECOND == (5, 3) and BAD[3][5] == BAD[5][3] == "3"
STEPS = walk(BAD)
assert len(STEPS) == 20 and STEPS[-1]["hits"] == ("box",)
FULL = [[str((3 * (r % 3) + r // 3 + c) % 9 + 1) for c in range(9)] for r in range(9)]
READS = [read_count(f, FULL)[1] for f in (valid_by_looking, valid_by_groups, is_valid_sudoku)]
assert READS == [2025, 243, 81]
assert not read_count(valid_by_looking, BAD)[0]

figs = {}

# ---------- Card 1: cover ----------
cv = Grid(8, 26, 27, 16)
B4 = 4
figs["Cover"] = "\n".join([
    cv.board(BAD, under=cv.block(B4)),
    g("pop", 0.5, cv.tile(*FIRST, "3", CORAL, INK)),
    g("pop", 0.9, cv.tile(*SECOND, "3", CORAL, INK)),
    g("fade", 1.3, cv.outline_block(B4, CORAL)),
    g("up", 1.5, box(261, 90, 91, 112, P, 12) + txt(306, 118, "valid?", 16, LW)
      + bold(306, 160, "false", 24, CORAL) + txt(306, 186, "two 3s", 13, MUT)),
])

# ---------- Card 2: the three rules ----------
C = 2
t_row = at(C, "once in each row", 1.0)
t_col = at(C, "once in each column", 3.0)
t_box = at(C, "once in each of the nine", 5.0)
t_emp = at(C, "Empty cells", 9.0)
t_true = at(C, "the answer is true", 12.0)
gd = Grid(8, 12, 27, 16)
s = [gd.base()]
s.append(during(t_row, t_col - 0.1, gd.row(3)))
s.append(during(t_col, t_box - 0.1, gd.col(2)))
s.append(during(t_box, t_emp - 0.1, gd.block(2)))
s += [gd.lines(), gd.digits(GOOD)]
for b in range(9):
    s.append(during(t_box + 0.2 + 0.18 * b, t_box + 0.55 + 0.18 * b, gd.outline_block(b)))
s.append(g("fade", t_emp, "".join(
    f'<circle cx="{gd.mid(r, c)[0]:g}" cy="{gd.mid(r, c)[1]:g}" r="2" fill="{MUT}"/>'
    for r in range(9) for c in range(9) if GOOD[r][c] == ".")))
chips = []
for k, (name, t) in enumerate([("row", t_row), ("column", t_col), ("box", t_box)]):
    y = 40 + 46 * k
    chips.append(g("up", t, box(260, y, 92, 38, P, 9) + bold(306, y + 24, name, 14, LIME)))
s += chips
s.append(g("pop", t_true, box(260, 196, 92, 50, LIME, 10) + bold(306, 228, "true", 22, G)))
s.append(caption("No digit twice in any of them.", t_box + 1.6, y=282))
figs["ThreeRules"] = "\n".join(s)

# ---------- Card 3: one extra digit ----------
C = 3
t_zero = at(C, "counted from zero", 1.0)
t_add = at(C, "Now add", 3.0)
t_row = at(C, "Look along its row", 6.0)
t_row_no = at(C, "No other three", 7.5)
t_col = at(C, "Look down its column", 9.0)
t_col_no = at(C, "No other three", 10.5, occ=2)
t_box = at(C, "But its box", 12.0)
t_false = at(C, "the answer is false", 15.0)
gd = Grid(22, 24, 25, 15)
s = [gd.base()]
s.append(during(t_row, t_col - 0.1, gd.row(5)))
s.append(during(t_col, t_box - 0.1, gd.col(3)))
s.append(g("fade", t_box, gd.block(4)))
s += [gd.lines(), gd.digits(GOOD)]
s.append(g("fade", t_zero - 0.6, gd.labels()))
s.append(g("pop", t_add, gd.tile(*SECOND, "3")))
s.append(g("fade", t_box + 0.5, gd.tile(*SECOND, "3", CORAL, INK) + gd.tile(*FIRST, "3", CORAL, INK)
           + gd.outline_block(4, CORAL)))
for k, (name, t, mark, color) in enumerate([("row 5", t_row_no, "✓ no 3", LIME), ("col 3", t_col_no, "✓ no 3", LIME),
                                             ("box", t_box + 0.6, "✗ a 3", CORAL)]):
    y = 46 + 54 * k
    s.append(g("up", t, box(262, y, 90, 46, P, 9) + txt(307, y + 18, name, 13, MUT) + bold(307, y + 37, mark, 14, color)))
s.append(g("pop", t_false, box(262, 210, 90, 40, CORAL, 10) + bold(307, 237, "false", 20, INK)))
s.append(caption("Rows and columns: 0 to 8.", t_zero, y=280, color=MUT))
figs["Broken"] = "\n".join(s)

# ---------- Card 4: valid is not solvable ----------
C = 4
t_only = at(C, "You only check", 0.8)
t_no_sol = at(C, "still have no solution", 4.0)
t_last = at(C, "the last cell", 6.0)
t_col = at(C, "its column has one", 8.5)
t_rule = at(C, "No rule is broken", 10.5)
t_true = at(C, "the answer is true", 12.0)
t_size = at(C, "always nine by nine", 14.0)
gd = Grid(8, 8, 25, 15)
s = [gd.base()]
s.append(g("fade", t_col, gd.col(8)))
s += [gd.lines(), gd.digits(STUCK)]
s.append(g("pop", t_last, gd.tile(0, 8, "?", CORAL, INK)))
s.append(g("fade", t_col + 0.2, gd.frame(5, 8, CORAL, 3) + txt(204, 150, "has a 9", 13, CORAL, "end")))
s.append(g("up", t_only, box(242, 18, 110, 56, P, 10) + txt(297, 40, "only filled", 13, MUT) + bold(297, 62, "cells count", 14, LW)))
s.append(g("up", t_no_sol, box(242, 84, 110, 56, P, 10) + txt(297, 106, "solution?", 13, MUT) + bold(297, 128, "none", 15, CORAL)))
s.append(g("pop", t_true, box(242, 150, 110, 56, LIME, 10) + txt(297, 172, "valid?", 13, G) + bold(297, 196, "true", 20, G)))
s.append(txt(8, 256, "1 to 8 in row 0, then one 9 in column 8", 13, MUT, "start", cls="fade", d=t_last))
s.append(caption("The board is always 9 × 9.", t_size, y=284))
figs["Stuck"] = "\n".join(s)

# ---------- Card 5: think first ----------
C = 5
t_stand = at(C, "Stand on the three", 0.8)
t_81 = at(C, "eighty one cells", 3.5)
t_row = at(C, "its row", 7.0)
t_col = at(C, "its column", 8.0)
t_box = at(C, "its box", 9.0)
t_how = at(C, "How many other", 10.5)
gd = Grid(22, 24, 25, 15)
s = [gd.base(), g("fade", t_row, gd.row(3)), g("fade", t_col, gd.col(5)), g("fade", t_box, gd.block(4)),
     gd.lines(), gd.digits(GOOD), gd.labels(), g("pop", t_stand, gd.tile(*FIRST, "3"))]
s.append(g("up", t_81, box(260, 60, 92, 56, P, 10) + txt(306, 82, "board", 13, MUT) + bold(306, 105, "81 cells", 15, LW)))
s.append(g("pop", t_how, box(260, 136, 92, 76, P, 10, LIME) + txt(306, 158, "can clash", 13, MUT) + bold(306, 196, "?", 30, LIME)))
s.append(caption("Row, column, box: nothing else.", t_box + 0.6, y=282))
figs["Neighbours"] = "\n".join(s)

# ---------- Card 7: the obvious way ----------
C = 7
t_go = at(C, "Go cell by cell", 0.6)
t_each = at(C, "At each digit", 2.5)
t_one = at(C, "The one finds none", 7.0)
t_four = at(C, "Neither does the four", 9.0)
t_reach = at(C, "When we reach", 11.0)
t_shows = at(C, "its box shows", 14.0)
t_false = at(C, "False", 16.5)
gd = Grid(22, 24, 25, 15)


def look(r, c):
    return gd.row(r) + gd.col(c) + gd.block(box_number(r, c))


dur = [(t_each, t_one - 0.1), (t_one, t_four - 0.1), (t_four, t_reach - 0.5)]
s = [gd.base()]
t_r, t_c, t_b = at(C, "look along its row", 3.0), at(C, "down its column", 4.0), at(C, "around its box", 5.0)
s.append(during(t_r, t_c - 0.05, gd.row(0)))
s.append(during(t_c, t_b - 0.05, gd.col(0)))
s.append(during(t_b, t_one - 0.1, gd.block(0)))
s.append(during(t_one, t_four - 0.1, look(0, 0)))
s.append(during(t_four, t_reach - 0.5, look(0, 2)))
s.append(g("fade", t_reach, look(*FIRST)))
s += [gd.lines(), gd.digits(BAD), gd.labels()]
s.append(during(t_go, t_four - 0.1, gd.tile(0, 0, "1")))
s.append(during(t_four, t_reach - 0.5, gd.tile(0, 2, "4")))
# a quick run over the digits between the four and the three at (3, 5)
between = [(x["r"], x["c"]) for x in STEPS[2:10]]
assert (STEPS[10]["r"], STEPS[10]["c"]) == FIRST
step = max(0.12, (t_reach - t_four - 1.2) / len(between))
for k, (r, c) in enumerate(between):
    a = t_four + 1.0 + step * k
    if a + step <= t_reach:
        s.append(during(a, a + step, gd.frame(r, c)))
s.append(g("pop", t_reach, gd.tile(*FIRST, "3")))
s.append(g("fade", t_shows, gd.tile(*FIRST, "3", CORAL, INK) + gd.tile(*SECOND, "3", CORAL, INK)))
for k, (label, t) in enumerate([("1 at 0,0", t_one + 0.6), ("4 at 0,2", t_four + 0.6)]):
    y = 40 + 50 * k
    s.append(g("up", t, box(260, y, 92, 42, P, 9) + txt(306, y + 17, label, 12, MUT) + bold(306, y + 35, "no twin", 14, LIME)))
s.append(g("up", t_shows + 0.3, box(260, 140, 92, 42, P, 9) + txt(306, 157, "3 at 3,5", 12, MUT) + bold(306, 175, "twin!", 14, CORAL)))
s.append(g("pop", t_false, box(260, 196, 92, 42, CORAL, 10) + bold(306, 224, "false", 20, INK)))
s.append(caption("Row, column, box, for every digit.", t_each + 0.6, y=280, color=MUT))
figs["LookAround"] = "\n".join(s)

# ---------- Card 8: the cost of looking around ----------
C = 8
t_four = at(C, "holds four digits", 1.0)
t_walk = at(C, "so we walk along it", 2.5)
t_same = at(C, "Columns and boxes", 5.0)
t_24 = at(C, "twenty four looks", 7.0)
t_full = at(C, "On a full board", 9.0)
t_2025 = at(C, "two thousand and twenty five", 10.0)
t_81 = at(C, "only eighty one", 13.0)
CW = 38
assert [v for v in GOOD[0] if v != "."] == ["1", "4", "2", "9"]
s = [bold(180, 22, "row 0 of our board", 14, MUT)]
for c in range(9):
    x = 9 + c * CW
    v = GOOD[0][c]
    s.append(box(x, 32, CW - 4, 34, P, 6, MID, 1.5))
    if v != ".":
        s.append(bold(x + 17, 55, v, 17, LW))
owners = [c for c in range(9) if GOOD[0][c] != "."]
step = max(0.55, (t_same - t_walk - 0.3) / 4)
for k, c in enumerate(owners):
    y = 76 + 27 * k
    a = t_walk + step * k
    s.append(g("fade", a, txt(9, y + 16, f"for the {GOOD[0][c]}", 13, MUT, "start")))
    s.append(g("grow", a + 0.1, box(84, y + 5, 267, 14, MID, 4)))
    s.append(g("pop", a + 0.5, bold(217, y + 16.5, "walk " + str(k + 1), 12, LIME)))
    s.append(during(a, a + step - 0.05, box(9 + c * CW - 2, 30, CW, 38, "none", 8, LIME, 3)))
s.append(g("fade", t_same, txt(180, 200, "columns and boxes repeat the same way", 13, MUT)))
s.append(g("up", t_24, box(8, 210, 344, 80, P, 12) + bold(180, 234, "81 digits × 24 looks = 1,944", 14, LW)))
s.append(g("fade", t_full, txt(180, 254, "plus 81 to read each digit", 13, MUT)))
s.append(g("pop", t_2025, bold(180, 281, "2,025 reads", 21, CORAL)))
s.append(g("fade", t_81, txt(340, 281, "81 cells", 12, MUT, "end")))
figs["Reread"] = "\n".join(s)

# ---------- Card 9: check each group once ----------
C = 9
t_27 = at(C, "twenty seven groups", 1.0)
t_nr = at(C, "Nine rows", 2.5)
t_nc = at(C, "nine columns", 3.5)
t_nb = at(C, "nine boxes", 4.5)
t_take = at(C, "Take one group", 6.0)
t_rows = at(C, "every row", 10.0)
t_cols = at(C, "every column", 11.5)
t_boxes = at(C, "every box", 13.0)
t_fail = at(C, "the middle box fails", 17.0)
t_pass = at(C, "rows and columns pass", 15.5)
gd = Grid(22, 24, 25, 15)
s = [gd.base()]
for k in range(9):
    stp = (t_cols - t_rows - 0.2) / 9
    s.append(during(t_rows + stp * k, t_rows + stp * (k + 1), gd.row(k)))
    stp = (t_boxes - t_cols - 0.2) / 9
    s.append(during(t_cols + stp * k, t_cols + stp * (k + 1), gd.col(k)))
stp = max(0.16, (t_pass - t_boxes) / 5)
for k in range(5):
    if k < 4:
        s.append(during(t_boxes + stp * k, t_boxes + stp * (k + 1), gd.block(k)))
    else:
        s.append(g("fade", t_boxes + stp * k, gd.block(k)))
s.append(during(t_take, t_rows - 0.1, gd.row(0)))
s += [gd.lines(), gd.digits(BAD), gd.labels()]
for k, (name, t, done) in enumerate([("9 rows", t_nr, t_cols - 0.1), ("9 columns", t_nc, t_boxes - 0.1),
                                      ("9 boxes", t_nb, t_fail)]):
    y = 34 + 58 * k
    s.append(g("up", t, box(258, y, 94, 50, P, 9) + txt(305, y + 20, name, 13, LW)))
    ok = k < 2
    s.append(g("pop", done, bold(305, y + 42, "✓ pass" if ok else "✗ box 4", 14, LIME if ok else CORAL)))
s.append(g("fade", t_fail, gd.outline_block(4, CORAL) + gd.tile(*FIRST, "3", CORAL, INK) + gd.tile(*SECOND, "3", CORAL, INK)))
assert [BAD[r][c] for r, c in BOXES[4] if BAD[r][c] != "."] == ["5", "3", "9", "3", "7", "2"]
s.append(txt(180, 269, "box 4 holds  5 3 9 3 7 2", 15, LW, cls="fade", d=t_fail))
s.append(g("fade", t_fail + 0.3, caption("3 appears twice: false.", 0, y=290, color=CORAL)))
s.append(during(t_take, t_rows - 0.2, txt(180, 272, "row 0 holds 1 4 2 9: no repeat", 14, LIME)))
figs["Groups"] = "\n".join(s)

# ---------- Card 10: every cell is read three times ----------
C = 10
t_243 = at(C, "two hundred and forty three", 2.0)
t_better = at(C, "far better", 4.5)
t_row = at(C, "in a row", 7.0)
t_col = at(C, "a column", 8.0)
t_box = at(C, "and a box", 9.0)
t_once = at(C, "Can we read it once", 11.0)
gd = Grid(8, 8, 22, 14)
s = [gd.base(), during(t_row, t_col - 0.05, gd.row(3)), during(t_col, t_box - 0.05, gd.col(5)),
     during(t_box, t_once - 0.1, gd.block(4)), gd.lines(), gd.digits(BAD), gd.tile(*FIRST, "3")]
for k, (name, t) in enumerate([("row pass", t_row), ("column pass", t_col), ("box pass", t_box)]):
    y = 14 + 50 * k
    s.append(g("up", t, box(220, y, 132, 42, P, 9) + txt(286, y + 17, name, 13, MUT) + bold(286, y + 35, f"read {k + 1}", 15, LIME)))
s.append(g("fade", t_once, gd.frame(*FIRST, CORAL, 3) + box(220, 164, 132, 42, P, 9, LIME)
           + bold(286, 190, "once enough?", 14, LIME)))
s.append(g("up", t_243, box(8, 220, 168, 68, P, 12) + txt(92, 242, "27 groups × 9", 13, MUT) + bold(92, 272, "243 reads", 21, LW)))
s.append(g("up", t_better, box(184, 220, 168, 68, P, 12) + txt(268, 242, "looking around", 13, MUT)
           + bold(268, 272, "2,025 reads", 21, CORAL)))
figs["ThreeReads"] = "\n".join(s)

# ---------- Card 11: the key idea ----------
C = 11
t_keep = at(C, "Keep a hash set", 0.8)
t_r = at(C, "every row", 2.0)
t_c = at(C, "every column", 3.0)
t_b = at(C, "every box", 4.0)
t_27 = at(C, "twenty seven sets", 5.0)
t_const = at(C, "constant time", 9.0)
t_ask = at(C, "ask its three sets", 12.0)
t_yes = at(C, "One yes means", 14.0)
t_add = at(C, "Otherwise", 16.0)
s = []
SX, SW = 92, 29
for k, (name, t, on) in enumerate([("rows", t_r, 3), ("columns", t_c, 5), ("boxes", t_b, 4)]):
    y = 14 + 46 * k
    s.append(g("fade", t, bold(8, y + 22, name, 14, LW, "start")))
    for i in range(9):
        x = SX + i * SW
        s.append(g("pop", t + 0.06 * i, box(x, y, 26, 34, P, 5, MID, 1.5) + txt(x + 13, y + 22, str(i), 12, MUT)))
    s.append(g("fade", t_ask + 0.35 * k, box(SX + on * SW, y, 26, 34, "none", 5, LIME, 3)))
    s.append(g("fade", t_add + 0.35 * k, box(SX + on * SW, y, 26, 34, LIME, 5) + bold(SX + on * SW + 13, y + 23, "3", 16, G)))
s.append(g("fade", t_27, bold(180, 166, "27 sets, all empty", 15, LIME)))
s.append(g("fade", t_const, txt(180, 186, "is it here? constant time on average", 13, MUT)))
s.append(g("up", t_ask - 0.2, box(8, 200, 92, 90, P, 12) + txt(54, 222, "cell 3,5", 13, MUT) + bold(54, 266, "3", 34, LW)))
s.append(g("up", t_ask, box(110, 200, 242, 28, P, 8) + txt(231, 219, "ask row 3, column 5, box 4", 13, LW)))
s.append(g("up", t_yes, box(110, 232, 242, 28, CORAL, 8) + bold(231, 251, "any yes: false", 14, INK)))
s.append(g("up", t_add, box(110, 264, 242, 28, LIME, 8) + bold(231, 283, "all no: add to all three", 14, G)))
figs["KeyIdea"] = "\n".join(s)

# ---------- Card 12: the box number ----------
C = 12
t_div = at(C, "Divide the row", 0.8)
t_band = at(C, "which band", 3.5)
t_col = at(C, "the same with the column", 6.0)
t_three = at(C, "take three times", 8.0)
t_five = at(C, "Row five", 11.0)
t_one = at(C, "gives one and one", 13.0)
t_four = at(C, "box four", 15.0)
assert (5 // 3, 3 // 3, 5 // 3 * 3 + 3 // 3, box_number(5, 3)) == (1, 1, 4, 4)
BX, BY, BS = 112, 30, 52
s = [txt(BX + BS * 1.5, 14, "column // 3", 12, MUT)]
s += [g("fade", t_col, bold(BX + BS * (i + 0.5), BY - 3, str(i), 14, LIME)) for i in range(3)]
s += [txt(8, BY + BS * i + 25, f"rows {3 * i} to {3 * i + 2}", 12, MUT, "start") for i in range(3)]
s += [g("fade", t_band, bold(BX - 12, BY + BS * i + 31, str(i), 14, LIME)) for i in range(3)]
for b in range(9):
    x, y = BX + BS * (b % 3), BY + BS * (b // 3) + 2
    s.append(box(x + 2, y + 2, BS - 4, BS - 4, P, 7, MID, 1.5))
    s.append(g("pop", t_three + 0.1 * b, bold(x + BS / 2, y + 33, str(b), 18, LW)))
s.append(g("fade", t_five, box(BX + 2, BY + BS + 4, 3 * BS - 4, BS - 4, "none", 7, LIME, 2)))
s.append(g("fade", t_one - 0.3, box(BX + BS + 2, BY + 4, BS - 4, 3 * BS - 4, "none", 7, LIME, 2)))
s.append(g("pop", t_four, box(BX + BS + 2, BY + BS + 4, BS - 4, BS - 4, LIME, 7) + bold(BX + BS * 1.5, BY + BS + 35, "4", 20, G)))
s.append(txt(312, 80, "row 5", 13, MUT, cls="fade", d=t_five))
s.append(txt(312, 100, "column 3", 13, MUT, cls="fade", d=t_five + 0.3))
s.append(g("up", t_div, box(8, 196, 344, 94, P, 12) + mono(180, 220, "box = r // 3 * 3 + c // 3", 15, LIME)))
s.append(g("fade", t_one, mono(180, 249, "5 // 3 = 1     3 // 3 = 1", 14)))
s.append(g("fade", t_four - 0.4, mono(180, 277, "1 * 3 + 1 = 4", 15)))
figs["BoxNumber"] = "\n".join(s)

# ---------- Cards 13 to 15: the walk ----------
WG = Grid(22, 24, 24, 15)
PX, PW = 246, 106
KINDS = ("row", "col", "box")
NAMES = {"row": "row", "col": "column", "box": "box"}


def set_panel(k, idx, items, state="plain", new=None):
    """One of the three sets beside the board. state: plain, clear (asked, not there), hit."""
    y = 22 + 68 * k
    stroke = {"plain": MID, "clear": LIME, "hit": CORAL}[state]
    out = [box(PX, y, PW, 60, CORAL if state == "hit" else P, 9, stroke, 2),
           txt(PX + 8, y + 18, f"{NAMES[KINDS[k]]} {idx}", 13, INK if state == "hit" else MUT, "start")]
    if state == "clear":
        out.append(bold(PX + PW - 8, y + 18, "✓", 14, LIME, "end"))
    all_items = list(items) + ([new] if new else [])
    if not all_items:
        out.append(txt(PX + PW / 2, y + 45, "empty", 14, MUT))
    else:
        step = 17 if len(all_items) <= 5 else 15
        x0 = PX + PW / 2 - step * (len(all_items) - 1) / 2
        for i, v in enumerate(all_items):
            color = INK if state == "hit" else (LIME if new and i == len(items) else LW)
            out.append(bold(x0 + step * i, y + 46, v, 18, color))
    return "".join(out)


def keys_of(step):
    return step["r"], step["c"], step["b"]


def added_panels(step):
    return "".join(set_panel(k, keys_of(step)[k], step["before"][k], new=step["d"]) for k in range(3))


def current(step):
    return WG.row(step["r"]) + WG.col(step["c"]) + WG.block(step["b"])


# card 13: the first four digits
C = 13
first = STEPS[:4]
assert [(x["r"], x["c"], x["d"], x["b"]) for x in first] == [(0, 0, "1", 0), (0, 2, "4", 0), (0, 3, "2", 1), (0, 6, "9", 2)]
ts = [at(C, "The one is new", 3.0), at(C, "The four is new", 7.0), at(C, "The two lands", 10.0), at(C, "Then the nine", 12.0)]
t_add1 = at(C, "add it to all three", 5.0)
t_go = at(C, "Nothing clashes", 14.0)
s = [WG.base()]
for k, st in enumerate(first):
    end = ts[k + 1] - 0.1 if k < 3 else None
    s.append(during(ts[k], end, current(st)) if end else g("fade", ts[k], current(st)))
s += [WG.lines(), WG.digits(BAD), WG.labels()]
for k, st in enumerate(first):
    a = ts[k]
    tile = WG.tile(st["r"], st["c"], st["d"])
    s.append(during(a, ts[k + 1] - 0.1, tile) if k < 3 else g("fade", a, tile))
    if k < 3:
        s.append(g("fade", ts[k + 1] - 0.05, WG.frame(st["r"], st["c"], LIME, 1.5)))
empty = "".join(set_panel(k, 0, []) for k in range(3))
asked = "".join(set_panel(k, 0, []) for k in range(3))
added_times = [t_add1, ts[1] + 0.9, ts[2] + 0.7, ts[3] + 0.7]
states, times = [empty], [None]
for k, st in enumerate(first):
    if k:
        states.append("".join(set_panel(i, keys_of(st)[i], st["before"][i]) for i in range(3)))
        times.append(ts[k])
    states.append(added_panels(st))
    times.append(added_times[k])
s.append(staged(states, times))
s.append(staged([txt(180, 264, "three empty sets, for this cell", 14, MUT)]
                + [txt(180, 264, m, 14, LW) for m in ["1 is new: add it three times", "4 goes to column 2",
                                                      "2 lands in box 1", "9 lands in box 2"]],
                [None] + added_times))
s.append(g("fade", t_go, caption("No clash: keep going.", 0, y=287)))
figs["WalkStart"] = "\n".join(s)

# card 14: a nine again
C = 14
st = STEPS[4]
assert (st["r"], st["c"], st["d"], st["b"]) == (1, 2, "9", 0)
t_nine = at(C, "holds a nine", 2.0)
t_seen = at(C, "seen a nine before", 4.0)
q = [at(C, "in this row", 5.5), at(C, "In this column", 8.0), at(C, "In this box", 11.0)]
a = [at(C, "the row is empty", 6.5), at(C, "only a four", 9.0), at(C, "a one and a four", 12.0)]
t_fine = at(C, "So this nine is fine", 14.0)
t_add = at(C, "we add it", 15.5)
s = [WG.base()]
s.append(during(q[0], q[1] - 0.1, WG.row(1)))
s.append(during(q[1], q[2] - 0.1, WG.col(2)))
s.append(during(q[2], t_fine - 0.1, WG.block(0)))
s += [WG.lines(), WG.digits(BAD), WG.labels()]
s += [WG.frame(x["r"], x["c"], LIME, 1.5) for x in STEPS[:4]]
s.append(g("pop", t_nine, WG.tile(1, 2, "9")))
s.append(during(t_seen, q[0] - 0.1, WG.frame(0, 6, LW, 3.5) + WG.outline_block(2, LW, 2)))
for k in range(3):
    idx = keys_of(st)[k]
    s.append(staged([set_panel(k, idx, st["before"][k]), set_panel(k, idx, st["before"][k], "clear"),
                     set_panel(k, idx, st["before"][k], "clear", new="9")],
                    [None, a[k], t_add + 0.12 * k]))
s.append(staged([txt(180, 264, "9 at row 1, column 2", 14, LW),
                 txt(180, 264, "the 9 at row 0 is in box 2", 14, MUT),
                 txt(180, 264, "ask only these three sets", 14, LW),
                 txt(180, 264, "three times no", 14, LIME)],
                [None, t_seen, q[0], t_fine]))
s.append(g("fade", t_fine + 0.3, caption("Same digit, no shared group: fine.", 0, y=287)))
figs["WalkAgain"] = "\n".join(s)

# card 15: the catch
C = 15
six, three = STEPS[-2], STEPS[-1]
assert (six["r"], six["c"], six["d"]) == (5, 2, "6") and (three["r"], three["c"]) == SECOND
assert sum(1 for _ in STEPS[:-1]) == 19
t_go = at(C, "row by row", 1.0)
t_six = at(C, "The six in row five", 2.5)
t_19 = at(C, "nineteen digits", 4.0)
t_three = at(C, "Then comes the three", 6.5)
q_r = at(C, "Row five holds", 9.0)
q_c = at(C, "Column three holds", 11.0)
q_b = at(C, "But box four", 13.5)
t_there = at(C, "already there", 16.0)
t_false = at(C, "Return false", 17.5)
s = [WG.base()]
s.append(during(q_r, q_c - 0.1, WG.row(5)))
s.append(during(q_c, q_b - 0.1, WG.col(3)))
s.append(g("fade", q_b, WG.block(4)))
s += [WG.lines(), WG.digits(BAD), WG.labels()]
s += [WG.frame(x["r"], x["c"], LIME, 1.5) for x in STEPS[:5]]
rest = STEPS[5:-2]
stp = max(0.06, (t_six - t_go - 0.3) / len(rest))
s += [g("fade", t_go + stp * i, WG.frame(x["r"], x["c"], LIME, 1.5)) for i, x in enumerate(rest)]
s.append(during(t_six, t_three - 0.1, WG.tile(5, 2, "6")))
s.append(g("fade", t_three - 0.05, WG.frame(5, 2, LIME, 1.5)))
s.append(g("pop", t_three, WG.tile(*SECOND, "3")))
s.append(g("fade", t_there, WG.tile(*SECOND, "3", CORAL, INK) + WG.tile(*FIRST, "3", CORAL, INK)
           + WG.outline_block(4, CORAL)))
# the panels: empty-handed until the three arrives, then its three sets are asked one by one
waiting = "".join(box(PX, 22 + 68 * k, PW, 60, P, 9, MID) + txt(PX + PW / 2, 22 + 68 * k + 36, "…", 18, MUT) for k in range(3))
s.append(g("out", t_three - 0.3, waiting))
for k in range(3):
    idx = keys_of(three)[k]
    items = three["before"][k]
    t_show = [q_r, q_c, q_b][k]
    states = [set_panel(k, idx, []).replace(">empty<", ">…<"), set_panel(k, idx, items, "clear" if k < 2 else "plain")]
    times = [t_three, t_show]
    if k == 2:
        states.append(set_panel(k, idx, items, "hit"))
        times.append(t_there)
    s.append(staged(states, times))
s.append(staged([txt(180, 264, "carry on, row by row", 14, MUT),
                 txt(180, 264, "19 digits stored, no clash", 14, LIME),
                 txt(180, 264, "3 at row 5, column 3", 14, LW),
                 txt(180, 264, "3 is already in box 4", 14, CORAL)],
                [None, t_19, t_three, t_there]))
s.append(g("pop", t_false, box(PX, 224, PW, 26, CORAL, 8) + bold(PX + PW / 2, 243, "false", 17, INK)))
s.append(txt(180, 287, "cell 49 of 81: stop", 13, MUT, cls="fade", d=t_false + 0.3))
figs["WalkCatch"] = "\n".join(s)

# ---------- Card 16: why no clash slips through ----------
C = 16
t_two = at(C, "Two equal digits", 0.8)
t_share = at(C, "only if they share", 2.5)
t_first = at(C, "The first one", 7.0)
t_second = at(C, "When we reach", 10.0)
t_find = at(C, "finds it", 12.5)
t_none = at(C, "share nothing", 15.5)
s = [g("up", t_two, box(8, 30, 108, 90, P, 12) + txt(62, 52, "cell 3,5", 13, MUT) + bold(62, 98, "3", 36, LW)),
     g("up", t_two + 0.3, box(244, 30, 108, 90, P, 12) + txt(298, 52, "cell 5,3", 13, MUT) + bold(298, 98, "3", 36, LW)),
     g("fade", t_share, bold(180, 20, "both in box 4", 14, LIME)),
     box(130, 44, 100, 66, G, 12, MID) + txt(180, 64, "set: box 4", 13, MUT)]
s.append(g("fade", t_first, g("move", t_first, bold(180, 98, "3", 24, LIME), ";--dx:-118px;--dy:0px")))
s.append(g("fade", t_first, txt(62, 140, "1. written", 14, LIME)))
s.append(g("fade", t_second, txt(298, 140, "2. asks: 3?", 14, LW)
           + f'<path d="M243 77 L238 77" stroke="{LW}" stroke-width="3" fill="none"/>'
           + f'<path d="M231 77 L239 71 L239 83 Z" fill="{LW}"/>'))
s.append(g("pop", t_find, box(130, 44, 100, 66, "none", 12, CORAL, 3) + bold(180, 140, "found", 16, CORAL)))
for k, (share, where) in enumerate([("same row", "that row's set"), ("same column", "that column's set"),
                                     ("same box", "that box's set")]):
    y = 158 + 34 * k
    s.append(g("up", t_share + 0.5 * k, box(8, y, 344, 30, P, 8) + txt(20, y + 20, share, 14, LW, "start")
               + bold(340, y + 20, "they meet in " + where, 13, LIME, "end")))
s.append(g("fade", t_none, caption("No shared group, no meeting, no clash.", 0, y=284, color=MUT)))
figs["Why"] = "\n".join(s)

# ---------- Cards 17 and 18: the code, built from solution.py itself ----------
SRC = open(os.path.join(HERE, "solution.py")).read().split("\n")


def src_slice(first, last):
    i = SRC.index(first)
    j = SRC.index(last, i)
    return SRC[i:j + 1]


def code_lines(lines):
    return [((len(l_) - len(l_.lstrip())) // 4, l_.strip()) for l_ in lines]


KW = {"def", "for", "in", "if", "while", "return", "not", "continue", "True", "False"}


def code_window(lines, y0=6, fs=13, lh=22, d0=0.2):
    h = 44 + (len(lines) - 1) * lh + 14
    assert y0 + h <= 282, ("code window too tall", y0 + h)
    out = [box(8, y0, 344, h, P, 12, MID),
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/>'
           f'<circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (level, s) in enumerate(lines):
        y = y0 + 44 + i * lh
        x = 22 + 16 * level
        assert x + 7.85 * len(s) <= 346, ("code line too wide", s)
        merged = []
        for p in re.split(r"(\W+)", s):
            if not p:
                continue
            c = LIME if p in KW else LW
            if merged and (merged[-1][1] == c or not p.strip()):      # a space takes the colour before it
                merged[-1] = (merged[-1][0] + p, merged[-1][1])
            else:
                merged.append((p, c))
        body = "".join(f'<tspan fill="{c}">{esc(p)}</tspan>' for p, c in merged)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{x:g}" y="{y}" font-size="{fs}" '
                   f'fill="{LW}" xml:space="preserve">{body}</text>')
    return "\n".join(out)


def highlights(marks, y0, lh):
    """marks: (first line, number of lines, start time). One outline at a time, the last one stays."""
    out = []
    for k, (i, n, t) in enumerate(marks):
        rect = box(14, y0 + 44 + i * lh - 15, 332, lh * n - 2, "none", 5, LIME, 2)
        out.append(during(t, marks[k + 1][2] - 0.25, rect) if k + 1 < len(marks) else g("fade", t, rect))
    return "\n".join(out)


CA = src_slice("def is_valid_sudoku(board):", "                continue")
assert len(CA) == 9, CA
C = 17
marks = [(1, 1, at(C, "for the rows", 1.0)), (2, 1, at(C, "nine for the columns", 2.5)), (3, 1, at(C, "for the boxes", 4.0)),
         (4, 2, at(C, "Then visit every cell", 5.0)), (6, 1, at(C, "Read what is there", 8.0)),
         (7, 2, at(C, "If the cell is empty", 9.5))]
chips = "".join(box(x, 254, 108, 34, P, 8) + bold(x + 54, 276, s_, 13, LIME)
                for x, s_ in [(8, "9 row sets"), (126, "9 column sets"), (244, "9 box sets")])
figs["CodeSetup"] = "\n".join([code_window(code_lines(CA), y0=6, lh=23), highlights(marks, 6, 23),
                               g("up", marks[2][2] + 0.4, chips)])

CB = src_slice("            b = r // 3 * 3 + c // 3", "    return True")
assert len(CB) == 7, CB
C = 18
marks = [(0, 1, at(C, "Work out", 0.8)), (1, 1, at(C, "Pick the three", 2.5)), (2, 2, at(C, "If any of them", 5.0)),
         (4, 2, at(C, "Otherwise add", 8.0)), (6, 1, at(C, "If the loop ends", 10.5))]
figs["CodeCheck"] = "\n".join([
    txt(180, 20, "inside both loops, for a cell with a digit", 13, MUT),
    code_window(code_lines(CB), y0=30, lh=24), highlights(marks, 30, 24),
    g("up", marks[1][2] + 0.4, box(8, 250, 344, 40, P, 10) + txt(180, 275, "cell 5,3: row 5, column 3, box 4", 14, LW)),
])

# ---------- Card 19: the cost ----------
C = 19
t_look = at(C, "looking around every digit", 1.0)
t_grp = at(C, "Checking group by group", 5.0)
t_one = at(C, "One pass", 8.0)
t_ask = at(C, "at most three questions", 10.0)
t_mem = at(C, "The price is memory", 12.5)
s = [bold(180, 22, "cell reads on a full board", 14, MUT)]
for k, (name, n, t, color) in enumerate([("look around every digit", READS[0], t_look, CORAL),
                                          ("one group at a time", READS[1], t_grp, LW),
                                          ("one pass with 27 sets", READS[2], t_one, LIME)]):
    y = 40 + 62 * k
    w = 344 * n / READS[0]
    s.append(txt(8, y + 12, name, 13, LW, "start", cls="fade", d=t - 0.3))
    s.append(g("grow", t, box(8, y + 20, w, 26, color, 3)))
    label = f"{n:,}"
    if w > 200:
        s.append(bold(344, y + 39, label, 16, INK, "end", cls="fade", d=t + 0.7))
    else:
        s.append(bold(8 + w + 8, y + 39, label, 17, color, "start", cls="fade", d=t + 0.5))
s.append(g("fade", t_ask, txt(352, 182, "+ at most 3 set checks each", 13, MUT, "end")))
s.append(g("up", t_mem, box(8, 236, 344, 54, P, 12) + txt(180, 258, "price: memory", 13, MUT)
           + bold(180, 280, "up to 81 × 3 = 243 stored digits", 15, LW)))
figs["Cost"] = "\n".join(s)

# ---------- Card 20: watch out ----------
C = 20
t_forget = at(C, "Forget the times three", 0.6)
t_merge = at(C, "boxes merge", 2.0)
t_five = at(C, "Only five numbers", 3.5)
t_n1 = at(C, "the nine in row zero", 7.0)
t_n2 = at(C, "the nine in row four", 8.5)
t_same = at(C, "both land", 10.0)
t_rej = at(C, "a good board is rejected", 11.5)
t_skip = at(C, "always skip", 14.0)
assert wrong_box_number(0, 6) == wrong_box_number(4, 3) == 2 and GOOD[0][6] == GOOD[4][3] == "9"
assert sorted({wrong_box_number(r, c) for r in range(9) for c in range(9)}) == [0, 1, 2, 3, 4]
gd = Grid(8, 40, 21, 13)
s = [gd.board(GOOD)]
s.append(g("pop", t_n1, gd.tile(0, 6, "9", CORAL, INK)))
s.append(g("pop", t_n2, gd.tile(4, 3, "9", CORAL, INK)))
s.append(txt(102, 22, "our valid board", 13, MUT))
WX, WS = 218, 44
s.append(g("fade", t_forget, mono(284, 22, "r // 3 + c // 3", 13, CORAL)))
for b in range(9):
    r, c = divmod(b, 3)
    x, y = WX + c * WS, 40 + r * WS
    n = wrong_box_number(3 * r, 3 * c)
    s.append(g("pop", t_merge + 0.08 * b, box(x + 2, y + 2, WS - 4, WS - 4, P, 6, MID, 1.5) + bold(x + WS / 2, y + 29, str(n), 17, LW)))
    if n == 2:
        s.append(g("fade", t_same, box(x + 2, y + 2, WS - 4, WS - 4, CORAL, 6) + bold(x + WS / 2, y + 29, "2", 17, INK)))
s.append(g("fade", t_five, txt(284, 190, "only 0 to 4", 14, CORAL)))
s.append(g("pop", t_rej, box(218, 200, 132, 30, CORAL, 8) + bold(284, 220, "false, but wrong", 13, INK)))
s.append(g("up", t_rej + 0.4, box(8, 236, 168, 56, P, 10) + txt(92, 257, "correct", 13, MUT) + mono(92, 280, "r//3*3 + c//3", 13, LIME)))
s.append(g("up", t_skip, box(184, 236, 168, 56, P, 10) + txt(268, 257, "empty cells", 13, MUT) + mono(268, 280, "if d == \".\"", 13, LIME)))
figs["WatchOut"] = "\n".join(s)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    for tag in re.findall(r"<[a-z][^>]*>", body):
        assert tag.count(' class="') <= 1 and tag.count(' style="') <= 1, (name, tag)
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
