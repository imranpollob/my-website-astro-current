"""Generate the lc-word-search short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-word-search/figures.py src/components/shorts/figures/lc-word-search
Set SHORT_YAML to read a draft YAML instead of src/content/shorts/lc-word-search.yaml.
Walk timings come from public/shorts/lc-word-search/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (BIG_BOARD, BIG_WORD, STEPS, count_enters, count_paths, count_steps, exist,  # noqa: E402
                      exist_no_restore, trace)

OUT = sys.argv[1]
SLUG = "lc-word-search"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the examples and everything the figures claim about them ----------
BOARD = [list(r) for r in ["TDLI", "CHMH", "PILC"]]
ROWS, COLS = 3, 4
WORD = "CHILD"
assert exist([r[:] for r in BOARD], WORD) and not exist([r[:] for r in BOARD], "PIP")
EV = trace([r[:] for r in BOARD], WORD)
i2 = EV.index(("start", 2, 3))
EV1, EV2 = EV[:i2], EV[i2:]
assert [e[1:3] for e in EV1 if e[0] == "enter"] == [(1, 0), (1, 1), (2, 1), (2, 2)]
assert [e[1:3] for e in EV1 if e[0] == "leave"] == [(2, 2), (2, 1), (1, 1), (1, 0)]
assert [e[1:3] for e in EV2 if e[0] == "enter"] == [(2, 3), (1, 3), (0, 3), (0, 2), (0, 1)]
assert sum(e[0] == "enter" for e in EV) == 9
PATH2 = [(2, 3), (1, 3), (0, 3), (0, 2), (0, 1)]
assert "".join(BOARD[r][c] for r, c in PATH2) == WORD

SMALL = [list(r) for r in ["TOP", "NET"]]
assert exist([r[:] for r in SMALL], "TENT") and not exist_no_restore([r[:] for r in SMALL], "TENT")
TENT_PATH = [(1, 2), (1, 1), (1, 0), (0, 0)]
assert "".join(SMALL[r][c] for r, c in TENT_PATH) == "TENT"


def paths_from(start, length):
    out = []

    def go(p):
        if len(p) == length:
            out.append(list(p))
            return
        r, c = p[-1]
        for dr, dc in STEPS:
            n = (r + dr, c + dc)
            if 0 <= n[0] < ROWS and 0 <= n[1] < COLS and n not in p:
                p.append(n)
                go(p)
                p.pop()

    go([start])
    return out


FROM_C = paths_from((1, 0), 5)
STRS = ["".join(BOARD[r][c] for r, c in p) for p in FROM_C]
assert len(FROM_C) == 18 and WORD not in STRS and count_paths(BOARD, 5) == 220
BY_FIRST = {}
for p in FROM_C:
    BY_FIRST[p[1]] = BY_FIRST.get(p[1], 0) + 1
assert BY_FIRST == {(1, 1): 10, (0, 0): 4, (2, 0): 4}
assert count_steps(BOARD, 5) == 472 and count_enters(BOARD, "CHILL") == 8
assert exist([r[:] for r in BOARD], "CHILL") is False
# numbers measured by the tests (slow to recompute): see test_solution.py
BIG_PATHS, BIG_STEPS, BIG_CUT = 1_863_024, 4_120_732, 20
ALLX_STEPS = 2_257_708
assert BIG_WORD and BIG_BOARD

# ---------- narration timings ----------
YAML_PATH = os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES = {}
DISPLAY = {}
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()).replace("'", "") for w in s.split()]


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


def _ws(c):
    return WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = _ws(c)
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    return _ws(c)[-1][1]


# ---------- helpers (from the two-pointers, island and knapsack templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    extra = ' font-weight="600"' + (' class="code"' if code else "")
    return txt(x, y, s, fs, fill, anchor, extra, cls, d)


def caption(text, d, y=284, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", weight="600", code=False):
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
            el = g("out", times[k + 1] - 0.32, el)
        parts.append(el)
    return "\n".join(parts)


def status_panel(y, texts, times, final_fill=LIME, d0=0.2, h=30, fs=15):
    return (f'<rect class="fade" style="--d:{d0:.2f}s" x="16" y="{y}" width="328" height="{h}" rx="10" fill="{P}"/>\n'
            + swap_text(180, y + h / 2 + fs * 0.36, texts, times, fs=fs, final_fill=final_fill))


def cross(cx, cy, r=9, d=0.0, cls="pop"):
    return g(cls, d, f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{CORAL}"/>'
             f'<path d="M{cx - r / 2.4:g} {cy - r / 2.4:g} L{cx + r / 2.4:g} {cy + r / 2.4:g} M{cx + r / 2.4:g} {cy - r / 2.4:g} L{cx - r / 2.4:g} {cy + r / 2.4:g}" '
             f'stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')


def flash_cross(cx, cy, t_in, t_out, r=11):
    return g("out", t_out, cross(cx, cy, r, t_in))


def tri(cx, cy, direction, color=LIME, r=6):
    pts = {"up": [(cx, cy - r), (cx - r, cy + r * 0.6), (cx + r, cy + r * 0.6)],
           "down": [(cx, cy + r), (cx - r, cy - r * 0.6), (cx + r, cy - r * 0.6)],
           "left": [(cx - r, cy), (cx + r * 0.6, cy - r), (cx + r * 0.6, cy + r)],
           "right": [(cx + r, cy), (cx - r * 0.6, cy - r), (cx - r * 0.6, cy + r)]}[direction]
    return f'<path d="M{pts[0][0]:g} {pts[0][1]:g} L{pts[1][0]:g} {pts[1][1]:g} L{pts[2][0]:g} {pts[2][1]:g} Z" fill="{color}"/>'


class Board:
    """A letter grid drawn with dark cells and light letters. Overlays turn cells lime, coral or marked."""

    def __init__(self, grid, x0, y0, size=56, pitch=62, fs=22):
        self.grid, self.x0, self.y0, self.s, self.p, self.fs = grid, x0, y0, size, pitch, fs
        self.rows, self.cols = len(grid), len(grid[0])

    def xy(self, r, c):
        return self.x0 + c * self.p, self.y0 + r * self.p

    def ctr(self, r, c):
        x, y = self.xy(r, c)
        return x + self.s / 2, y + self.s / 2

    def base(self, only_rows=None, d_rows=None):
        out = []
        for r in range(self.rows):
            if only_rows is not None and r not in only_rows:
                continue
            row = []
            for c in range(self.cols):
                x, y = self.xy(r, c)
                row.append(f'<rect x="{x}" y="{y}" width="{self.s}" height="{self.s}" rx="9" fill="{P}" stroke="{MID}" stroke-width="2"/>')
                row.append(f'<text x="{x + self.s / 2:g}" y="{y + self.s / 2 + self.fs * 0.36:g}" text-anchor="middle" font-size="{self.fs}" font-weight="600" fill="{LW}">{self.grid[r][c]}</text>')
            body = "".join(row)
            out.append(g("up", d_rows + 0.1 * r, body) if d_rows is not None else body)
        return "\n".join(out)

    def cell(self, r, c, fill=LIME, ink=G, label=None, num=None, fs=None):
        x, y = self.xy(r, c)
        lab = self.grid[r][c] if label is None else label
        fs = fs or self.fs
        body = f'<rect x="{x}" y="{y}" width="{self.s}" height="{self.s}" rx="9" fill="{fill}"/>'
        if lab != "":
            k = ' class="code"' if lab == "#" else ""
            body += f'<text{k} x="{x + self.s / 2:g}" y="{y + self.s / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(lab)}</text>'
        if num is not None:
            body += f'<text x="{x + 9:g}" y="{y + 15:g}" font-size="12" font-weight="600" fill="{ink}">{num}</text>'
        return body

    def ring(self, r, c, color=LW, w=3):
        x, y = self.xy(r, c)
        return f'<rect x="{x - 4}" y="{y - 4}" width="{self.s + 8}" height="{self.s + 8}" rx="12" fill="none" stroke="{color}" stroke-width="{w}"/>'

    def ring_flash(self, r, c, t_in, t_out, color=LW):
        return g("out", t_out, g("fade", t_in, self.ring(r, c, color)))

    def lit(self, r, c, t_in, t_out=None, **kw):
        el = g("pop", t_in, self.cell(r, c, **kw))
        return el if t_out is None else g("out", t_out, el)

    def mark(self, r, c, t_in, t_out=None, **kw):
        """A cell holding a hash sign in place of its letter."""
        el = g("fade", t_in, self.cell(r, c, fill=MID, ink=MUT, label="#", fs=22, **kw))
        return el if t_out is None else g("out", t_out, el)


class Chips:
    """The word as empty slots; slot k is filled when the path reaches letter k."""

    def __init__(self, word, y, size=30, pitch=38, ghost=True):
        self.word, self.y, self.s, self.p, self.ghost = word, y, size, pitch, ghost
        self.x0 = (360 - ((len(word) - 1) * pitch + size)) / 2

    def x(self, k):
        return self.x0 + k * self.p

    def slots(self, d=0.3):
        out = []
        for k, ch in enumerate(self.word):
            out.append(f'<rect class="fade" style="--d:{d:.2f}s" x="{self.x(k):g}" y="{self.y}" width="{self.s}" height="{self.s}" rx="7" fill="none" stroke="{MID}" stroke-width="2"/>')
            if self.ghost:
                out.append(f'<text class="fade" style="--d:{d:.2f}s" x="{self.x(k) + self.s / 2:g}" y="{self.y + self.s / 2 + 6:g}" text-anchor="middle" font-size="17" font-weight="600" fill="{MID}">{ch}</text>')
        return "\n".join(out)

    def fill(self, k, t_in, t_out=None, fill=LIME, ink=G, label=None):
        lab = self.word[k] if label is None else label
        body = (f'<rect x="{self.x(k):g}" y="{self.y}" width="{self.s}" height="{self.s}" rx="7" fill="{fill}"/>'
                f'<text x="{self.x(k) + self.s / 2:g}" y="{self.y + self.s / 2 + 6:g}" text-anchor="middle" font-size="17" font-weight="600" fill="{ink}">{esc(lab)}</text>')
        el = g("pop", t_in, body)
        return el if t_out is None else g("out", t_out, el)


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None, strike=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    hl_d = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * 7.85 <= 346, (ind, parts)
        if i in hl:
            t_hl = hl_d[hl.index(i)] if isinstance(hl_d, (list, tuple)) else hl_d
            out.append(f'<rect class="fade" style="--d:{t_hl:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        if not parts:
            continue
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "while", "True", "False", "or"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and (tok.isspace() or parts[-1][1] == col):
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return parts


def exist_lines():
    """The lines of exist, as (file indent, text)."""
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith("def exist("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    return body


EXIST = exist_lines()


def pick(first, last):
    """Lines of exist from the line starting `first` to the line starting `last`, shown one level left."""
    i = next(k for k, l in enumerate(EXIST) if l.strip().startswith(first))
    j = next(k for k in range(i, len(EXIST)) if EXIST[k].strip().startswith(last))
    out = [l for l in EXIST[i:j + 1] if l.strip()]
    CODE_SHOWN.extend(out)
    return out, [((len(l) - len(l.lstrip())) // 4 - 1, colour_line(l)) for l in out]


figs = {}

# geometry of the main 3 by 4 board
X0, Y0, S, PITCH = 59, 22, 56, 62
B = Board(BOARD, X0, Y0, S, PITCH, 22)
CH = Chips(WORD, 214)

# ============================================================ Cover
cov = [B.base()]
for k, (r, c) in enumerate(PATH2):
    cov.append(g("pop", 0.3 + 0.35 * k, B.cell(r, c, num=k + 1)))
cov.append(CH.slots(0.2))
for k in range(5):
    cov.append(CH.fill(k, 0.5 + 0.35 * k))
cov.append(caption("child: yes", 2.4, y=272, fs=22))
figs["Cover"] = "\n".join(cov)

# ============================================================ Card 2: spell the word
C = card("Spell the word")
t_st, t_h, t_i, t_l, t_d, t_yes = (at(C, "start at the c", 3), at(C, "up to the h", 3), at(C, "up to the i", 3),
                                   at(C, "left to the l", 3), at(C, "left to the d", 3), at(C, "answer is yes", 2))
times = [t_st, t_h, t_i, t_l, t_d]
tg = [B.base(d_rows=0.25)]
tg.append(CH.slots(0.6))
for k, (r, c) in enumerate(PATH2):
    if k == 0:
        tg.append(B.ring_flash(r, c, times[0] - 0.3, times[1]))
    tg.append(g("pop", times[k], B.cell(r, c, num=k + 1)))
    tg.append(CH.fill(k, times[k]))
tg.append(caption("yes", t_yes, y=276, fs=22))
figs["TheGrid"] = "\n".join(tg)

# ============================================================ Card 3: used once
C = card("A cell can be used")
t_p, t_i, t_second, t_behind, t_no, t_corner, t_th = (
    at(C, "start at the p", 3), at(C, "right to the i", 3), at(C, "second p is needed", 1), at(C, "behind you"),
    at(C, "the answer is no", 3), at(C, "corner does not join", 0), at(C, "the t and the h", 1))
PIP = Chips("PIP", 214)
uo = [B.base(d_rows=0.25), PIP.slots(0.6)]
uo.append(g("pop", t_p, B.cell(2, 0, num=1)))
uo.append(PIP.fill(0, t_p))
uo.append(g("pop", t_i, B.cell(2, 1, num=2)))
uo.append(PIP.fill(1, t_i))
uo.append(g("fade", t_second, txt(PIP.x(2) + 15, 214 + 15 + 7, "?", 20, LW, extra=' font-weight="600"')))
# the way back to the only p
x1, y1 = B.ctr(2, 1)
x2, y2 = B.ctr(2, 0)
uo.append(g("fade", t_behind, B.ring(2, 0, CORAL)
            + f'<path d="M{x1 - 10:g} {y1 + 30:g} Q{(x1 + x2) / 2:g} {y1 + 52:g} {x2 + 10:g} {y2 + 30:g}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>'
            + tri(x2 + 8, y2 + 31, "up", CORAL, 6)))
uo.append(g("pop", t_no - 0.25, cross(PIP.x(2) + 15, 214 + 15, 13)))
tx, ty = B.ctr(0, 0)
hx, hy = B.ctr(1, 1)
uo.append(g("fade", t_th, B.ring(0, 0, LW) + B.ring(1, 1, LW)))
uo.append(f'<line class="draw" style="--d:{t_corner:.2f}s" pathLength="1" x1="{tx + 20:g}" y1="{ty + 20:g}" x2="{hx - 20:g}" y2="{hy - 20:g}" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>')
uo.append(cross((tx + hx) / 2 + 4, (ty + hy) / 2 + 4, 10, t_corner + 0.5))
uo.append(status_panel(252, ["", "word: pip", "no second p", "pip: no", "a corner does not join"], [0.0, 0.3, t_second, t_no, t_corner], final_fill=CORAL))
figs["UsedOnce"] = "\n".join(uo)

# ============================================================ Card 4: rules
C = card("Six by six")
t_rows, t_fifteen, t_longer, t_three = at(C, "six rows", 0), at(C, "fifteen letters", 0, 2), at(C, "longer than the grid"), at(C, "three new ways")
ru = []
gx, gy, cs, cp = 24, 40, 20, 24
mini = []
for r in range(6):
    for c in range(6):
        mini.append(f'<rect x="{gx + c * cp}" y="{gy + r * cp}" width="{cs}" height="{cs}" rx="4" fill="{P}" stroke="{MID}" stroke-width="2"/>')
ru.append(g("fade", t_rows - 0.2, "".join(mini)))
ru.append(txt(gx + 70, 30, "at most 6 × 6 = 36", 14, LW, extra=' font-weight="600"', cls="fade", d=t_rows))
wx, wy = 204, 40
ru.append(txt(wx + 68, 30, "at most 15 letters", 14, LW, extra=' font-weight="600"', cls="fade", d=t_fifteen))
for k in range(15):
    rr, cc = divmod(k, 5)
    ru.append(g("pop", t_fifteen + 0.06 * k, f'<rect x="{wx + cc * 28}" y="{wy + rr * 28}" width="22" height="22" rx="5" fill="{LIME}"/>'))
ru.append(txt(wx + 68, wy + 3 * 28 + 14, "never empty", 13, MUT, cls="fade", d=t_fifteen + 0.9))
ru.append(g("fade", t_longer, f'<rect x="16" y="196" width="328" height="26" rx="8" fill="{P}"/>'
            + bold(180, 214, "longer than the grid? always no", 14, LW)))
# three ways to go
by = 252
ru.append(g("fade", t_three - 0.3, f'<rect x="24" y="{by - 14}" width="28" height="28" rx="7" fill="{MID}"/>'))
ru.append(g("fade", t_three - 0.2, f'<rect x="64" y="{by - 14}" width="28" height="28" rx="7" fill="{LIME}"/>'))
for k, dy in enumerate((-24, 0, 24)):
    ru.append(g("fade", t_three + 0.25 * k, f'<line x1="98" y1="{by}" x2="124" y2="{by + dy}" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>'
                f'<rect x="130" y="{by + dy - 10}" width="20" height="20" rx="5" fill="none" stroke="{LW}" stroke-width="2.5"/>'))
ru.append(bold(170, by + 5, "up to 3 new ways", 15, LIME, anchor="start", cls="fade", d=t_three + 0.7))
figs["Rules"] = "\n".join(ru)

# ============================================================ Card 5: wrong second letter
C = card("What if the second")
t_stand, t_t, t_h, t_any = at(C, "stand on a c", 3), at(C, "it is a t", 3), at(C, "wants an h", 2), at(C, "could any path")
ws_ = [B.base(d_rows=0.25), CH.slots(0.6)]
ws_.append(B.ring_flash(1, 0, t_stand - 0.2, t_t))
ws_.append(g("pop", t_stand, B.cell(1, 0, num=1)))
ws_.append(CH.fill(0, t_stand))
cx_, cy_ = B.ctr(1, 0)
ws_.append(g("fade", t_t - 0.3, f'<line x1="{cx_:g}" y1="{cy_ - 30:g}" x2="{cx_:g}" y2="{cy_ - 56 + 28:g}" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>' + tri(cx_, cy_ - 30, "up", LIME, 6)))
ws_.append(g("pop", t_t, B.cell(0, 0, fill=CORAL, ink=INK, num=2)))
ws_.append(CH.fill(1, t_t, fill=CORAL, ink=INK, label="T"))
ws_.append(g("fade", t_h, f'<rect x="{CH.x(1) - 4:g}" y="{CH.y - 4}" width="{CH.s + 8}" height="{CH.s + 8}" rx="10" fill="none" stroke="{LW}" stroke-width="3"/>'))
for k in (2, 3, 4):
    ws_.append(g("pop", t_any + 0.15 * (k - 2), txt(CH.x(k) + 15, CH.y + 22, "?", 20, LW, extra=' font-weight="600"')))
ws_.append(status_panel(256, ["", "word: child", "c, then t", "c, then t: wants h"], [0.0, 0.3, t_t, t_h], final_fill=LW))
figs["WrongSecond"] = "\n".join(ws_)

# ============================================================ Card 7: write out every path
C = card("Write out every path")
t_every, t_write, t_cmp, t_18, t_220 = at(C, "start at every cell"), at(C, "write out every path"), at(C, "compare each path"), at(C, "eighteen paths", 0), at(C, "two hundred and twenty")
SHOW = STRS[:8]
ep = [txt(180, 26, "paths of 5 cells from the c on the left", 13, MUT, cls="fade", d=t_every)]
for k, s in enumerate(SHOW):
    y = 62 + k * 22
    ep.append(txt(70, y, s, 16, LW, anchor="start", extra=' font-weight="600" class="code"', cls="fade", d=t_write + 0.28 * k))
    ep.append(txt(150, y, "≠ child", 14, MUT, anchor="start", cls="fade", d=t_cmp + 0.2 * k))
    ep.append(cross(274, y - 5, 8, t_cmp + 0.2 * k))
ep.append(txt(70, 62 + 8 * 22 - 2, "… and 10 more", 14, MUT, anchor="start", cls="fade", d=t_18 - 0.3))
ep.append(status_panel(252, ["", "18 paths from this c", "220 paths in the whole grid"], [0.0, t_18, t_220], final_fill=CORAL))
figs["EveryPath"] = "\n".join(ep)


# ============================================================ Card 8 and 9: the tree
def tree(d_root, d_kids, show_dots, dots_d, kid_marks=None):
    """Root c with three children; returns (svg, geometry)."""
    rx_, ry_ = 180, 40
    kids = [("H", 64, BY_FIRST[(1, 1)]), ("T", 180, BY_FIRST[(0, 0)]), ("P", 296, BY_FIRST[(2, 0)])]
    out = [g("pop", d_root, f'<circle cx="{rx_}" cy="{ry_}" r="19" fill="{LIME}"/>'
             + bold(rx_, ry_ + 7, "C", 20, G))]
    return out, rx_, ry_, kids


def dots(cx, top, n, color, cols=5):
    out = []
    rows_ = math.ceil(n / cols)
    for k in range(n):
        rr, cc = divmod(k, cols)
        w = min(n, cols)
        x = cx - (w - 1) * 8 + cc * 16
        out.append(f'<circle cx="{x:g}" cy="{top + rr * 14:g}" r="5" fill="{color}"/>')
    return "".join(out)


C = card("A wrong letter")
t_look, t_three, t_four_t, t_four_p, t_wrong, t_grown, t_big = (
    at(C, "look at the c"), at(C, "three neighbours"), at(C, "four paths go through the t", 0),
    at(C, "four through the p", 0), at(C, "wrong from the second letter", 0), at(C, "grown to five cells"), at(C, "over one million"))
rt, rx_, ry_, kids = tree(t_look, 0, True, 0)
do = list(rt)
KY = 98
for (ch, kx, n), t_k in zip(kids, (t_three, t_three + 0.3, t_three + 0.6)):
    do.append(g("fade", t_k, f'<line x1="{rx_}" y1="{ry_ + 19}" x2="{kx}" y2="{KY - 17}" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round"/>'))
    do.append(g("pop", t_k, f'<circle cx="{kx}" cy="{KY}" r="17" fill="{LW}"/>' + bold(kx, KY + 6, ch, 17, G)))
t_dots = {"H": t_three + 0.6, "T": t_four_t, "P": t_four_p}
for ch, kx, n in kids:
    do.append(g("fade", t_dots[ch] + 0.3, dots(kx, 140, n, MUT)))
    do.append(txt(kx, 140 + math.ceil(n / 5) * 14 + 12, f"{n} paths", 13, MUT, cls="fade", d=t_dots[ch] + 0.5))
for ch, kx, n in kids[1:]:
    do.append(g("fade", t_wrong, f'<circle cx="{kx}" cy="{KY}" r="17" fill="{CORAL}"/>' + bold(kx, KY + 6, ch, 17, INK) + dots(kx, 140, n, CORAL)))
do.append(bold(180, 214, "8 paths wrong from the second letter", 13, CORAL, cls="fade", d=t_wrong + 0.5))
do.append(g("fade", t_big - 0.2, f'<rect x="16" y="228" width="328" height="54" rx="12" fill="{P}"/>'
            + txt(180, 248, "6 × 6 grid, 15 letters", 13, MUT) + bold(180, 272, f"{BIG_PATHS:,} paths", 20, CORAL)))
figs["Doomed"] = "\n".join(do)

# ============================================================ Card 9: cut it
C = card("Stop a path")
t_chk, t_wr, t_bt, t_cho = at(C, "check each letter"), at(C, "drop it at once"), at(C, "backtracking pattern"), at(C, "choose a cell")
rt, rx_, ry_, kids = tree(0.2, 0, True, 0)
ct = list(rt)
for (ch, kx, n) in kids:
    ct.append(f'<line x1="{rx_}" y1="{ry_ + 19}" x2="{kx}" y2="{KY - 17}" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round"/>')
    node = f'<circle cx="{kx}" cy="{KY}" r="17" fill="{LW}"/>' + bold(kx, KY + 6, ch, 17, G) + dots(kx, 140, n, MUT)
    ct.append(node if ch == "H" else g("gone", t_wr, node))
# the check marks
ct.append(g("pop", t_chk + 0.2, f'<circle cx="64" cy="{KY - 26}" r="9" fill="{LIME}"/><path d="M59.5 {KY - 26} L63 {KY - 22} L69 {KY - 31}" fill="none" stroke="{G}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'))
ct.append(cross(180 + 24, KY - 22, 9, t_chk + 0.7))
ct.append(cross(296 + 24, KY - 22, 9, t_chk + 1.2))
ct.append(bold(238, 170, "skipped: 8 paths", 14, CORAL, cls="fade", d=t_wr + 0.4))
ct.append(txt(64, 196, "10 left", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_wr + 0.6))
ct.append(g("fade", t_bt, f'<rect x="58" y="212" width="244" height="30" rx="15" fill="{LIME}"/>' + bold(180, 232, "Backtracking · Part 18", 15, G)))
for k, w_ in enumerate(("choose", "explore", "undo")):
    ct.append(g("up", t_cho + 0.5 * k, f'<rect x="{34 + k * 104}" y="252" width="88" height="28" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>' + bold(78 + k * 104, 271, w_, 14, LW)))
figs["CutIt"] = "\n".join(ct)

# ============================================================ Card 10: step back (the small grid)
C = card("Backing up")
SB = Board(SMALL, 90, 24, 56, 62, 22)
TENT = Chips("TENT", 164)
t_tent, t_fails, t_stay, t_never, t_back, t_inuse = (at(C, "the word tent"), at(C, "first t fails"), at(C, "stayed in use"), at(C, "could never end"),
                                                     at(C, "take its last cell back"), at(C, "cells in use"))
sb = [SB.base(d_rows=0.25), TENT.slots(t_tent)]
sb.append(SB.lit(0, 0, t_fails, t_back, num=1))
sb.append(g("out", t_back, SB.lit(0, 0, t_fails + 0.9, fill=CORAL, ink=INK, num=1)))
bx, by_ = SB.ctr(0, 1)
nx, ny = SB.ctr(1, 0)
sb.append(flash_cross(bx, by_, t_fails + 0.35, t_stay, 11))
sb.append(flash_cross(nx, ny, t_fails + 0.55, t_stay, 11))
sb.append(TENT.fill(0, t_fails, t_back, fill=CORAL, ink=INK))
sb.append(SB.mark(0, 0, t_stay, t_back))
sb.append(SB.ring_flash(0, 0, t_never, t_back, CORAL))
sb.append(g("out", t_back, cross(SB.ctr(0, 0)[0] + 24, SB.ctr(0, 0)[1] - 24, 10, t_never + 0.2)))
tt = [t_inuse + 0.5 * k for k in range(4)]
for k, (r, c) in enumerate(TENT_PATH):
    sb.append(SB.lit(r, c, tt[k], num=k + 1))
    sb.append(TENT.fill(k, tt[k]))
sb.append(status_panel(222, ["", "in use: the path you stand on"], [0.0, t_inuse], final_fill=LIME, h=32))
sb.append(g("fade", t_back, bold(SB.ctr(0, 0)[0], SB.y0 - 7, "free", 13, LIME)))
figs["StepBack"] = "\n".join(sb)


# ============================================================ walks on the main board
# ---------------- card 11: the first c
C = card("The first c")
T = {
    "start": at(C, "start at the c", 3), "h": at(C, "right to the h", 3), "i": at(C, "down to the i", 3), "l": at(C, "right to the l", 3),
    "needs": at(C, "needs a d", 2), "c": at(C, "are a c", 2), "m": at(C, "an m", 1), "used": at(C, "the used i", 2), "dead": at(C, "dead end", 0),
    "bi": at(C, "back up", 0), "bh": at(C, "the h and the c", 1), "bc": at(C, "the h and the c", 4), "others": at(C, "other neighbours", 1), "fails": at(C, "the first c fails", 3),
}
CELLS1 = [(1, 0), (1, 1), (2, 1), (2, 2)]
tin = [T["start"], T["h"], T["i"], T["l"]]
tout = [T["bc"], T["bh"], T["bi"] + 0.9, T["bi"]]    # c, h, i, l leave in reverse order
w1 = [B.base(d_rows=0.25), CH.slots(0.6)]
w1.append(B.ring_flash(1, 0, T["start"] - 0.3, T["h"]))
for k, (r, c) in enumerate(CELLS1):
    w1.append(B.lit(r, c, tin[k], tout[k], num=k + 1))
    w1.append(CH.fill(k, tin[k], tout[k]))
# the dead end at the l
w1.append(g("out", T["bi"], g("fade", T["needs"], f'<rect x="{CH.x(4) - 4:g}" y="{CH.y - 4}" width="{CH.s + 8}" height="{CH.s + 8}" rx="10" fill="none" stroke="{LW}" stroke-width="3"/>')))
w1.append(flash_cross(*B.ctr(2, 3), T["c"], T["dead"] + 0.4))
w1.append(flash_cross(*B.ctr(1, 2), T["m"], T["dead"] + 0.4))
w1.append(flash_cross(*B.ctr(2, 1), T["used"], T["dead"] + 0.4))
w1.append(g("out", T["bi"], g("fade", T["dead"], B.cell(2, 2, fill=CORAL, ink=INK, num=4))))
w1.append(g("out", T["bi"], cross(CH.x(4) + 15, CH.y + 15, 11, T["dead"])))
# the other neighbours, all wrong
for (r, c), dt in zip([(2, 0), (0, 1), (0, 0)], (0.0, 0.25, 0.5)):
    w1.append(flash_cross(*B.ctr(r, c), T["others"] + dt, T["others"] + 1.5 + dt, 11))
w1.append(status_panel(252, ["", "c, h, i, l", "the l wants a d: none", "back up, one cell at a time", "other neighbours: wrong or used", "first c: no"],
                       [0.0, T["l"], T["needs"], T["bi"], T["others"], T["fails"]], final_fill=CORAL))
figs["WalkOne"] = "\n".join(w1)

# ---------------- card 12: the second c
C = card("The second c")
T2 = {"start": at(C, "bottom right", 1), "h": at(C, "up to the h", 3), "i": at(C, "up to the i", 3), "l": at(C, "left to the l", 3), "d": at(C, "left to the d", 3),
      "yes": at(C, "the answer is yes", 3), "nine": at(C, "nine cells", 0)}
w2 = [B.base(d_rows=0.25), CH.slots(0.6)]
w2.append(B.ring_flash(2, 3, T2["start"] - 0.3, T2["h"]))
tt2 = [T2["start"], T2["h"], T2["i"], T2["l"], T2["d"]]
for k, (r, c) in enumerate(PATH2):
    w2.append(B.lit(r, c, tt2[k], num=k + 1))
    w2.append(CH.fill(k, tt2[k]))
w2.append(status_panel(252, ["", "yes: child is spelled", "9 cells stepped on in all"], [0.0, T2["yes"], T2["nine"]], final_fill=LIME))
figs["WalkTwo"] = "\n".join(w2)

# ============================================================ Card 13: mark it
C = card("Mark the cell")
t_set, t_short, t_hash, t_fail, t_back2 = at(C, "a separate set"), at(C, "shortcut"), at(C, "write a hash sign"), at(C, "fails the letter check"), at(C, "write the letter back")
mk = [B.base(d_rows=0.25)]
for k, (r, c) in enumerate(CELLS1):
    mk.append(B.mark(r, c, t_hash + 0.55 * k, t_back2 + 0.55 * (3 - k)))
mk.append(B.ring_flash(2, 1, t_fail, t_back2, CORAL))
mk.append(status_panel(252, ["", "a set of used cells works", "mark: # while the path is on it", "# is never a letter: no match", "letters go back as the path leaves"],
                       [0.0, t_set, t_hash, t_fail, t_back2], final_fill=LIME))
figs["MarkIt"] = "\n".join(mk)

# ============================================================ Cards 14 and 15: code
C = card("Reject at once")
body_a, lines_a = pick("def go(", 'board[r][c] = "#"')
t_fn, t_all, t_off, t_wrong, t_mark = at(C, "function go"), at(C, "every letter has matched"), at(C, "off the grid"), at(C, "wrong letter"), at(C, "mark the cell", 0, 2)
idx = {k: next(i for i, l in enumerate(body_a) if k in l) for k in ("def go", "i == len", "0 <= r", "!= word", '= "#"')}
figs["CodeCheck"] = (code_window(lines_a, y0=14, lh=24, hl=(idx["def go"], idx["i == len"], idx["0 <= r"], idx["!= word"], idx['= "#"']),
                                 hl_d=[t_fn, t_all, t_off, t_wrong, t_mark])
                     + "\n" + caption("go(r, c, i): does the word fit from here?", t_mark + 0.8, y=282, color=MUT, fs=14))

C = card("Try four ways")
t_four, t_first, t_back, t_ret, t_outer, t_none = (at(C, "four neighbours"), at(C, "first yes"), at(C, "write the letter back"), at(C, "return the answer"),
                                                   at(C, "outer loops"), at(C, "none says yes"))
body_b, lines_b = pick("found = False", "return found")
body_c, lines_c = pick("for r in range(m)", "return False")
# the outer loops are the last lines of exist
body_c = [l for l in EXIST[-5:]]
CODE_SHOWN.extend(body_c)
lines_c = [((len(l) - len(l.lstrip())) // 4 - 1, colour_line(l)) for l in body_c]
allb, alll = body_b + body_c, lines_b + lines_c
ib = {k: next(i for i, l in enumerate(allb) if k in l) for k in ("for dr", "if go", "= word[i]", "return found", "for r in", "return False")}
figs["CodeExplore"] = (code_window(alll, y0=10, lh=20, hl=(ib["for dr"], ib["if go"], ib["= word[i]"], ib["return found"], ib["for r in"], ib["return False"]),
                                   hl_d=[t_four, t_first, t_back, t_ret, t_outer, t_none]))

# ============================================================ Card 16: the cost
C = card("From millions")
t_g, t_obv, t_cut, t_big, t_dep = at(C, "take our grid"), at(C, "the obvious way"), at(C, "the cut version"), at(C, "sample six by six"), at(C, "depends on the letters")


def bar(y, w, color, label, d, value, inside=True):
    out = [txt(16, y - 5, label, 13, MUT, anchor="start", cls="fade", d=d),
           f'<rect class="grow" style="--d:{d + 0.1:.2f}s" x="16" y="{y}" width="{w:g}" height="22" rx="4" fill="{color}"/>']
    if w > 150:
        out.append(bold(16 + w - 8, y + 16, value, 14, INK if color == CORAL else G, anchor="end", cls="fade", d=d + 0.9))
    else:
        out.append(bold(16 + w + 8, y + 16, value, 14, color, anchor="start", cls="fade", d=d + 0.9))
    return out


co = [txt(180, 22, "our grid, the word chill (not there)", 14, LW, extra=' font-weight="600"', cls="fade", d=t_g)]
co += bar(58, 328, CORAL, "write out every path", t_obv, "472 cells")
co += bar(104, max(3, 328 * 8 / 472), LIME, "stop at a wrong letter", t_cut, "8 cells")
co.append(txt(180, 150, "sample 6 × 6 grid, a 15 letter word", 14, LW, extra=' font-weight="600"', cls="fade", d=t_big))
co += bar(186, 328, CORAL, "write out every path", t_big + 0.4, f"{BIG_STEPS:,} cells")
co += bar(232, 3, LIME, "stop at a wrong letter", t_big + 0.9, f"{BIG_CUT} cells")
co.append(txt(180, 280, "sample word follows a real path for 6 letters", 12, MUT, cls="fade", d=t_dep))
figs["Cost"] = "\n".join(co)

# ============================================================ Card 17: the restore bug
C = card("Always put")
SB2 = Board(SMALL, 20, 24, 56, 62, 22)
t_del, t_fail, t_hash, t_real, t_block, t_no, t_yes2 = (at(C, "delete the restore line"), at(C, "first t fails"), at(C, "hash sign behind"), at(C, "real path ends"),
                                                        at(C, "hash blocks it"), at(C, "bug says no"), at(C, "answer is yes"))
rb = [SB2.base(d_rows=0.25)]
rb.append(SB2.lit(0, 0, t_fail, None, fill=CORAL, ink=INK, num=1))
rb.append(g("fade", t_hash, SB2.cell(0, 0, fill=MID, ink=MUT, label="#", fs=22)))
rt_ = [t_real + 0.5 * k for k in range(3)]
for k, (r, c) in enumerate(TENT_PATH[:3]):
    rb.append(SB2.lit(r, c, rt_[k], num=k + 1))
rb.append(g("fade", t_block, SB2.ring(0, 0, CORAL, 4)))
rb.append(cross(SB2.ctr(0, 0)[0] + 26, SB2.ctr(0, 0)[1] - 26, 11, t_block))
rb.append(txt(284, 52, "bug says", 14, MUT, cls="fade", d=t_no))
rb.append(bold(284, 84, "no", 28, CORAL, cls="fade", d=t_no + 0.1))
rb.append(txt(284, 124, "the answer is", 14, MUT, cls="fade", d=t_yes2))
rb.append(bold(284, 156, "yes", 28, LIME, cls="fade", d=t_yes2 + 0.1))
CODE_RB = [l for l in EXIST if l.strip() in ('board[r][c] = "#"', "board[r][c] = word[i]", "return found")]
assert len(CODE_RB) == 3
CODE_SHOWN.extend(CODE_RB)
y0c = 196
rb.append(f'<rect class="fade" style="--d:{t_del - 0.3:.2f}s" x="8" y="{y0c}" width="344" height="84" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
rb.append(txt(22, y0c + 24, 'board[r][c] = "#"', 13, LW, anchor="start", extra=' class="code"', cls="fade", d=t_del))
rb.append(txt(22, y0c + 44, "...", 13, MUT, anchor="start", extra=' class="code"', cls="fade", d=t_del + 0.1))
rb.append(g("fade", t_del + 0.2, txt(22, y0c + 64, "board[r][c] = word[i]", 13, CORAL, anchor="start", extra=' class="code"')
            + f'<line x1="20" y1="{y0c + 60}" x2="190" y2="{y0c + 60}" stroke="{CORAL}" stroke-width="2.5"/>'))
rb.append(bold(204, y0c + 64, "← deleted", 13, CORAL, anchor="start", cls="fade", d=t_del + 0.5))
figs["RestoreBug"] = "\n".join(rb)

# ============================================================ Card 18: one repeated letter
C = card("One repeated letter")
t_fill, t_ask, t_none2, t_steps, t_count = at(C, "fill a six by six"), at(C, "ask for the letter"), at(C, "nothing is cut"), at(C, "over two million"), at(C, "counting the letters")
ol = []
gx, gy, cs, cp = 20, 22, 20, 24
for r in range(6):
    for c in range(6):
        ol.append(g("fade", t_fill + 0.015 * (r * 6 + c), f'<rect x="{gx + c * cp}" y="{gy + r * cp}" width="{cs}" height="{cs}" rx="4" fill="{P}" stroke="{MID}" stroke-width="2"/>'
                    + txt(gx + c * cp + 10, gy + r * cp + 15, "x", 12, LW, extra=' font-weight="600"')))
ol.append(txt(252, 30, "word", 13, MUT, cls="fade", d=t_ask))
ol.append(g("fade", t_ask, f'<text class="code" x="196" y="52" font-size="13" font-weight="600" fill="{LW}">xxxxxxxxxxxxxx<tspan fill="{CORAL}">y</tspan></text>'))
ol.append(txt(196, 84, "x: need 14, have 36", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_count))
ol.append(txt(196, 108, "y: need 1, have 0", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_count + 0.4))
ol.append(g("fade", t_count + 0.4, f'<text x="334" y="108" text-anchor="end" font-size="16" font-weight="600" fill="{CORAL}">✗</text>'))
ol += bar(196, 328, CORAL, "cut only", t_none2, f"{ALLX_STEPS:,} cells")
ol += bar(246, 3, LIME, "count the letters first", t_count + 0.6, "0 cells")
figs["OneLetter"] = "\n".join(ol)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = "\n".join(l for l in body.split("\n") if l.strip())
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
    assert l.strip() and l in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
