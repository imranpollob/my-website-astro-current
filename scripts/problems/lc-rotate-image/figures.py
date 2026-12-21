"""Generate the lc-rotate-image short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-rotate-image/figures.py src/components/shorts/figures/lc-rotate-image
Walk timings come from public/shorts/lc-rotate-image/audio/manifest.json when it exists;
before narration they are estimated from word positions. RI_YAML points at another copy of the YAML.
"""
import copy, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (flip_swaps, reverse_swaps, ring_moves, rotate, rotate_double_swap,  # noqa: E402
                      rotate_mirror_first, rotate_straight_write, rotate_copy)

OUT = sys.argv[1]
SLUG = "lc-rotate-image"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- the example and every grid the figures show, all computed by the tested code ----------
A = [[3, 8, 1], [6, 2, 9], [7, 5, 4]]
OUTG = [[7, 6, 3], [5, 2, 8], [4, 9, 1]]
FLIPPED = [[3, 6, 7], [8, 2, 5], [1, 9, 4]]
N = 3
_m = copy.deepcopy(A); rotate(_m); assert _m == OUTG
_m = copy.deepcopy(A); rotate_copy(_m); assert _m == OUTG
_m = copy.deepcopy(A)
for (a, b) in flip_swaps(N):
    _m[a[0]][a[1]], _m[b[0]][b[1]] = _m[b[0]][b[1]], _m[a[0]][a[1]]
assert _m == FLIPPED
for (a, b) in reverse_swaps(N):
    _m[a[0]][a[1]], _m[b[0]][b[1]] = _m[b[0]][b[1]], _m[a[0]][a[1]]
assert _m == OUTG
WRONG_STRAIGHT = copy.deepcopy(A); rotate_straight_write(WRONG_STRAIGHT)
assert WRONG_STRAIGHT == [[7, 6, 3], [8, 2, 8], [3, 8, 3]]
LOST = sorted(set(v for row in A for v in row) - set(v for row in WRONG_STRAIGHT for v in row))
assert LOST == [1, 4, 5, 9]
DOUBLE = copy.deepcopy(A); rotate_double_swap(DOUBLE)
assert DOUBLE == [[1, 8, 3], [9, 2, 6], [4, 5, 7]]
MIRROR = copy.deepcopy(A); rotate_mirror_first(MIRROR)
assert MIRROR == [[1, 9, 4], [8, 2, 5], [3, 6, 7]]
assert [ring_moves(3, 0, 0)[k][0] for k in range(5)] == ["spare", (0, 0), (2, 0), (2, 2), (0, 2)]


def dest(r, c):
    """Where the number at row r, column c lands: row c, column n - 1 - r."""
    return c, N - 1 - r


# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("RI_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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


def words_of(c):
    return WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = words_of(c)
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    return words_of(c)[-1][1]


# ---------- helpers (from the two-pointers, valid-palindrome and unique-paths templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def status(x, y, items, fs=15):
    """items: (text, time, colour). Each replaces the one before it."""
    parts = []
    for k, (t, d, col) in enumerate(items):
        el = f'<text class="fade" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{col}">{esc(t)}</text>'
        if k < len(items) - 1:
            el = g("out", items[k + 1][1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def arrow_h(x1, x2, y, d, color=LIME):
    head = "m-8 -7 l8 7 l-8 7" if x2 > x1 else "m8 -7 l-8 7 l8 7"
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y} H{x2:g} {head}" fill="none" '
            f'stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


def line(x1, y1, x2, y2, d, color=LIME, w=2.5, dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="round"{ds}/>')


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- grid helpers ----------
def geo(x0, y0, cs, gap):
    return dict(x0=x0, y0=y0, cs=cs, gap=gap, w=3 * cs + 2 * gap)


def gpos(gg, r, c):
    return gg["x0"] + c * (gg["cs"] + gg["gap"]), gg["y0"] + r * (gg["cs"] + gg["gap"])


def gctr(gg, r, c):
    x, y = gpos(gg, r, c)
    return x + gg["cs"] / 2, y + gg["cs"] / 2


def fsz(gg):
    return round(gg["cs"] * 0.42)


def gtok(gg, r, c, v, state="on", cls="", d=None):
    x, y = gpos(gg, r, c)
    return cell(x, y, gg["cs"], gg["cs"], v, state, fsz(gg), cls, d)


def gslot(gg, r, c, color=MID, cls="", d=None):
    x, y = gpos(gg, r, c)
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<rect{a} x="{x:g}" y="{y:g}" width="{gg["cs"]}" height="{gg["cs"]}" rx="6" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="5 4"/>')


def ggrid(gg, vals, state="on", cls="", d=None, states=None):
    out = []
    for r in range(N):
        for c in range(N):
            st = states[r][c] if states else state
            out.append(gtok(gg, r, c, vals[r][c], st))
    body = "\n".join(out)
    return g(cls, d, body) if cls else body


def gslots(gg, color=MID, cls="", d=None):
    body = "\n".join(gslot(gg, r, c, color) for r in range(N) for c in range(N))
    return g(cls, d, body) if cls else body


def row_ring(gg, r, d, color=LIME, cls="pop"):
    x, y = gpos(gg, r, 0)
    return (f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x - 4:g}" y="{y - 4:g}" width="{gg["w"] + 8}" height="{gg["cs"] + 8}" rx="9" '
            f'fill="none" stroke="{color}" stroke-width="2.5"/>')


def col_ring(gg, c, d, color=LIME, cls="pop"):
    x, y = gpos(gg, 0, c)
    return (f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x - 4:g}" y="{y - 4:g}" width="{gg["cs"] + 8}" height="{gg["w"] + 8}" rx="9" '
            f'fill="none" stroke="{color}" stroke-width="2.5"/>')


def band(gg, kind, i, d, color=LIME, cls="fade", op=0.28):
    if kind == "row":
        x, y = gpos(gg, i, 0); w, h = gg["w"], gg["cs"]
    else:
        x, y = gpos(gg, 0, i); w, h = gg["cs"], gg["w"]
    return f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="8" fill="{color}" opacity="{op}"/>'


def track(stops, times, make):
    """stops: top-left positions the element passes through, in time order. times[k]: when it slides from stops[k] to stops[k+1].
    make(x, y) draws the element with its top-left at (x, y); it is drawn at the last stop and slides in from the earlier ones."""
    x, y = stops[-1]
    el = make(x, y)
    for k in range(len(times) - 1, -1, -1):
        dx, dy = stops[k][0] - stops[k + 1][0], stops[k][1] - stops[k + 1][1]
        el = f'<g class="move" style="--d:{times[k]:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{el}</g>'
    return el


def htok(cs, v, t_hl, fs, base="on", hl="hit"):
    """A token that turns lime at time t_hl (None: it stays as it is)."""
    def make(x, y):
        body = cell(x, y, cs, cs, v, base, fs)
        if t_hl is not None:
            body += cell(x, y, cs, cs, v, hl, fs, "fade", t_hl)
        return f"<g>{body}</g>"
    return make


# ---------- geometry used by several figures ----------
GL = geo(20, 64, 44, 4)      # left grid of a before and after pair
GR = geo(200, 64, 44, 4)     # right grid
GB = geo(87, 30, 58, 6)      # the big single grid
figs = {}

# ---------- Cover: the grid and its quarter turn, no technique ----------
CL, CR = geo(24, 78, 40, 4), geo(208, 78, 40, 4)
cv = [txt(CL["x0"] + CL["w"] / 2, 62, "the grid", 14, MUT, cls="fade", d=0.1),
      txt(CR["x0"] + CR["w"] / 2, 62, "a quarter turn clockwise", 13, MUT, cls="fade", d=1.0),
      g("up", 0.2, ggrid(CL, A, states=[["hit"] * 3, ["on"] * 3, ["on"] * 3])),
      line(166, 138, 198, 138, 0.8, MUT, 3),
      f'<path class="fade" style="--d:1.3s" d="M200 138 l-9 -7 v14 z" fill="{MUT}"/>',
      g("up", 1.2, ggrid(CR, OUTG, states=[["on", "on", "hit"], ["on", "on", "hit"], ["on", "on", "hit"]])),
      txt(CL["x0"] + CL["w"] / 2, 234, "top row in lime", 13, LIME, cls="fade", d=2.0),
      txt(CR["x0"] + CR["w"] / 2, 234, "now the right column", 13, LIME, cls="fade", d=2.0)]
figs["Cover"] = "\n".join(cv)

# ---------- The problem: the whole grid turns ----------
c = card("Turn the grid a quarter turn clockwise.")
t_turn = at(c, "turn it a quarter turn clockwise", 0)
t_top = max(at(c, "the top row three eight one", 1), t_turn + 0.8)
t_bot = max(at(c, "the bottom row seven five four", 1), t_top + 0.8)
t_mid = max(at(c, "except the one in the middle", 0), t_bot + 0.8)
pr = [txt(180, 22, "before", 13, MUT, cls="out", d=t_turn), txt(180, 22, "after a quarter turn", 13, MUT, cls="fade", d=t_turn + 0.2)]
for r in range(N):
    for cc in range(N):
        dr, dc = dest(r, cc)
        sx, sy = gpos(GB, r, cc)
        fx, fy = gpos(GB, dr, dc)
        pr.append(track([(sx, sy), (fx, fy)], [t_turn], lambda x, y, v=A[r][cc]: cell(x, y, GB["cs"], GB["cs"], v, "on", fsz(GB))))
pr.append(f'<path class="draw" style="--d:{t_turn - 0.2:.2f}s" pathLength="1" d="M292 70 A44 44 0 0 1 332 112" fill="none" stroke="{MUT}" stroke-width="3" stroke-linecap="round"/>')
pr.append(f'<path class="fade" style="--d:{t_turn + 0.2:.2f}s" d="M332 124 l-8 -11 h16 z" fill="{MUT}"/>')
pr.append(g("fade", t_top, "\n".join(gtok(GB, r, 2, OUTG[r][2], "hit") for r in range(N))))
pr.append(g("fade", t_bot, "\n".join(gtok(GB, r, 0, OUTG[r][0], "hit") for r in range(N))))
pr.append(f'<rect class="pop" style="--d:{t_mid:.2f}s" x="{gpos(GB, 1, 1)[0] - 4}" y="{gpos(GB, 1, 1)[1] - 4}" width="{GB["cs"] + 8}" height="{GB["cs"] + 8}" rx="9" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-dasharray="5 4"/>')
pr.append(txt(180, 250, "the middle one stays", 13, MUT, cls="fade", d=t_mid + 0.2))
pr.append(caption("Top row to right side, bottom row to left.", t_mid + 1.0, y=282, fs=14))
figs["TheProblem"] = "\n".join(pr)

# ---------- The rules ----------
c = card("The grid is square")
rules = [("1 to 20 numbers on each side", "at most 400 numbers: time is no worry", 0.3, False),
         ("each between -1000 and 1000", "they are only moved, never added", at(c, "each number is between minus one thousand", 0), False),
         ("turn the grid itself", "no second grid is allowed", at(c, "turn the grid itself", 0, 1), True)]
ru = []
for k, (a, b, d, hot) in enumerate(rules):
    y = 14 + k * 84
    stroke = f' stroke="{CORAL}" stroke-width="2"' if hot else ""
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"{stroke}/>'
              f'<text x="24" y="{y + 30}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 54}" font-size="14" fill="{CORAL if hot else LIME}">→ {esc(b)}</text></g>')
ru.append(caption("The rule is about memory, not time.", end_of(c), y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: where does the top row end up? ----------
c = card("Where does the top row end up?")
t3 = at(c, "the three comes first", 1)
t8 = at(c, "the eight goes just below it", 1)
t1 = at(c, "the one goes to the bottom", 1)
t2r = at(c, "the second row goes down", 1)
tr = [txt(GL["x0"] + GL["w"] / 2, 52, "before", 13, MUT, cls="fade", d=0.1),
      txt(GR["x0"] + GR["w"] / 2, 52, "after", 13, MUT, cls="fade", d=0.1),
      ggrid(GL, A, states=[["hit"] * 3, ["on"] * 3, ["on"] * 3]), gslots(GR, MID)]
for k, (cc, t) in enumerate([(0, t3), (1, t8), (2, t1)]):
    dr, dc = dest(0, cc)
    tr.append(track([gpos(GL, 0, cc), gpos(GR, dr, dc)], [t], lambda x, y, v=A[0][cc]: cell(x, y, GR["cs"], GR["cs"], v, "hit", fsz(GR))))
tr.append(row_ring(GL, 1, t2r))
for cc in range(N):
    dr, dc = dest(1, cc)
    tr.append(track([gpos(GL, 1, cc), gpos(GR, dr, dc)], [t2r + 0.3 * cc], lambda x, y, v=A[1][cc]: cell(x, y, GR["cs"], GR["cs"], v, "on", fsz(GR))))
tr.append(arrow_h(166, 194, 130, 0.5, MUT))
tr.append(caption("A row becomes a column.", t2r + 1.4, y=262))
figs["TopRow"] = "\n".join(tr)

# ---------- Think first: where does one number go? ----------
c = card("Where does one number go?")
t_take = at(c, "take the eight", 2)
t_sits = at(c, "it sits in row zero column one", 0)
t_after = at(c, "after the turn it sits in row one column two", 0)
t_oldcol = at(c, "its old column became its new row", 0)
t_oldrow = at(c, "its old row now counts from the right edge", 0)
t_last = at(c, "row zero is the last column", 0)
on = [txt(GL["x0"] + GL["w"] / 2, 52, "before", 13, MUT, cls="fade", d=0.1),
      txt(GR["x0"] + GR["w"] / 2, 52, "after", 13, MUT, cls="fade", d=0.1),
      ggrid(GL, A), gslots(GR, MID),
      gtok(GL, 0, 1, 8, "hit", "fade", t_take),
      txt(GL["x0"] + GL["w"] / 2, 224, "row 0, column 1", 14, LW, extra=' font-weight="600"', cls="fade", d=t_sits),
      track([gpos(GL, 0, 1), gpos(GR, 1, 2)], [t_after], lambda x, y: cell(x, y, GR["cs"], GR["cs"], 8, "hit", fsz(GR))),
      txt(GR["x0"] + GR["w"] / 2, 224, "row 1, column 2", 14, LW, extra=' font-weight="600"', cls="fade", d=t_after + 0.4),
      g("out", t_oldrow - 0.05, band(GL, "col", 1, t_oldcol) + band(GR, "row", 1, t_oldcol)
        + txt(180, 252, "old column 1 is the new row 1", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_oldcol + 0.3)),
      band(GL, "row", 0, t_oldrow, LW, op=0.3), band(GR, "col", 2, t_oldrow, LW, op=0.3),
      txt(180, 252, "old row 0 counts from the right edge", 14, LW, extra=' font-weight="600"', cls="fade", d=t_oldrow + 0.3),
      caption("Old row 0 is the last column.", t_last + 0.6, y=282)]
figs["OneNumber"] = "\n".join(on)

# ---------- The obvious way: a second grid ----------
c = card("Build a second grid, then copy it back.")
t_make = at(c, "make an empty grid", 0)
t_each = at(c, "take each number", 0)
t_back = at(c, "copy the new grid over the old one", 0)
sg = [txt(GL["x0"] + GL["w"] / 2, 52, "the grid", 13, MUT, cls="fade", d=0.1),
      txt(GR["x0"] + GR["w"] / 2, 52, "second grid", 13, MUT, cls="fade", d=t_make),
      gslots(GR, MID, "fade", t_make)]
for r in range(N):
    for cc in range(N):
        gl_state_old = g("out", t_back, gtok(GL, r, cc, A[r][cc]))
        sg.append(gl_state_old)
        sg.append(gtok(GL, r, cc, OUTG[r][cc], "hit", "fade", t_back + 0.2))
for k, (r, cc) in enumerate([(r, cc) for r in range(N) for cc in range(N)]):
    dr, dc = dest(r, cc)
    sg.append(track([gpos(GL, r, cc), gpos(GR, dr, dc)], [t_each + 0.3 * k], lambda x, y, v=A[r][cc]: cell(x, y, GR["cs"], GR["cs"], v, "on", fsz(GR))))
sg.append(arrow_h(194, 166, 150, t_back, LIME))
sg.append(txt(180, 252, "row r, column c goes to row c, column 2 - r", 13, MUT, cls="fade", d=t_each + 0.2))
sg.append(caption("Two grids in memory.", t_back + 1.0, y=282, color=CORAL))
figs["SecondGrid"] = "\n".join(sg)

# ---------- The cost of the second grid ----------
c = card("It works, but it needs a second grid.")
t_time = at(c, "the time is fine", 0)
t_mem = at(c, "the waste is memory", 0)
t_400 = at(c, "a twenty by twenty grid holds four hundred numbers", 0)
t_more = at(c, "and the copy holds four hundred more", 0)
t_not = at(c, "so this way is not allowed", 0)
figs["SecondGridCost"] = "\n".join([
    txt(180, 26, "a grid of 20 by 20 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    g("up", t_time, f'<rect x="8" y="40" width="344" height="40" rx="10" fill="{P}"/><text x="24" y="65" font-size="14" fill="{MUT}">time</text>'
                    f'<text x="336" y="65" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">each number touched once</text>'),
    txt(16, 112, "the grid we were given", 13, MUT, anchor="start", cls="fade", d=t_400),
    f'<rect class="grow" style="--d:{t_400 + 0.1:.2f}s" x="16" y="118" width="328" height="22" rx="4" fill="{MUT}"/>',
    txt(344, 160, "400 numbers", 13, MUT, anchor="end", cls="fade", d=t_400 + 0.8),
    txt(16, 184, "the second grid", 13, MUT, anchor="start", cls="fade", d=t_more),
    f'<rect class="grow" style="--d:{t_more + 0.1:.2f}s" x="16" y="190" width="328" height="22" rx="4" fill="{CORAL}"/>',
    txt(344, 232, "400 more numbers", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_more + 0.8),
    g("pop", t_not, f'<rect x="96" y="244" width="168" height="30" rx="8" fill="{CORAL}"/>'
                    f'<text x="180" y="265" text-anchor="middle" font-size="15" font-weight="600" fill="{INK}">not allowed ✗</text>'),
])

# ---------- The catch: writing each number straight home ----------
c = card("Writing each number home loses numbers.")
t_go = at(c, "the three goes to its new home", 0)
t_one = at(c, "but the one was living there", 0)
t_gone = at(c, "and now it is gone", 0)
t_taken = at(c, "every home is already taken", 0)
t_end = at(c, "run it to the end", 0)
wrong_states = [["bad" if WRONG_STRAIGHT[r][cc] != OUTG[r][cc] else "on" for cc in range(N)] for r in range(N)]
ov = [txt(GL["x0"] + GL["w"] / 2, 52, "one write", 13, MUT, cls="fade", d=0.1),
      ggrid(GL, A),
      g("out", t_go + 0.4, gtok(GL, 0, 2, 1)),   # the one is replaced as the three lands
      gtok(GL, 0, 0, 3, "hit", "fade", t_go - 0.3),
      track([gpos(GL, 0, 0), gpos(GL, 0, 2)], [t_go], lambda x, y: cell(x, y, GL["cs"], GL["cs"], 3, "hit", fsz(GL))),
      txt(GL["x0"] + GL["w"] / 2, 224, "the 1 is gone", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t_gone + 0.1),
      arrow_h(166, 194, 130, t_end, MUT),
      txt(GR["x0"] + GR["w"] / 2, 52, "run to the end", 13, MUT, cls="fade", d=t_end),
      g("fade", t_end + 0.3, ggrid(GR, WRONG_STRAIGHT, states=wrong_states)),
      caption("1, 4, 5 and 9 are lost.", t_end + 1.4, y=262, color=CORAL)]
figs["Overwrite"] = "\n".join(ov)

# ---------- The key idea: two flips ----------
c = card("A quarter turn is two easy flips.")
t_two = at(c, "a turn is two flips", 3)
t_first = at(c, "first swap each number", 0)
t_diag = at(c, "across the main diagonal", 2)
t_then = at(c, "then reverse every row", 0)
t_pairs = at(c, "each flip only swaps pairs", 0)
t_lost = at(c, "so no number is lost", 0)
KG = geo(14, 56, 44, 4)
dg_states = [["off" if r == cc else "on" for cc in range(N)] for r in range(N)]
ki = [line(KG["x0"] - 24, KG["y0"] - 24, KG["x0"] + KG["w"] + 24, KG["y0"] + KG["w"] + 24, t_diag, LIME, 3, "6 5"),
      ggrid(KG, A, states=dg_states),
      g("fade", t_first + 0.3, "\n".join(gtok(KG, r, cc, A[r][cc], "hit") for r in range(N) for cc in range(N) if r != cc))]
for r in range(N):
    cy = gctr(KG, r, 0)[1]
    ki.append(f'<path class="draw" style="--d:{t_then + 0.15 * r:.2f}s" pathLength="1" d="M{KG["x0"] + KG["w"] + 8} {cy:g} H{KG["x0"] + KG["w"] + 28} '
              f'm-5 -5 l5 5 l-5 5 M{KG["x0"] + KG["w"] + 8} {cy:g} m5 -5 l-5 5 l5 5" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
ki += [g("up", t_first, f'<rect x="190" y="56" width="158" height="62" rx="10" fill="{P}"/>'
                        f'<circle cx="210" cy="87" r="11" fill="{LIME}"/><text x="210" y="92" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">1</text>'
                        f'<text x="230" y="83" font-size="14" font-weight="600" fill="{LW}">swap across</text><text x="230" y="103" font-size="14" font-weight="600" fill="{LW}">the diagonal</text>'),
       g("up", t_then, f'<rect x="190" y="134" width="158" height="62" rx="10" fill="{P}"/>'
                       f'<circle cx="210" cy="165" r="11" fill="{LIME}"/><text x="210" y="170" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">2</text>'
                       f'<text x="230" y="161" font-size="14" font-weight="600" fill="{LW}">reverse</text><text x="230" y="181" font-size="14" font-weight="600" fill="{LW}">every row</text>'),
       txt(86, 232, "diagonal numbers stay", 13, MUT, cls="fade", d=t_diag + 0.4),
       caption("Pairs trade places. Nothing is lost.", t_lost, y=272)]
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: follow the eight ----------
c = card("Follow one number through both flips.")
t_8 = at(c, "take the eight at row zero column one", 0)
t_f1 = at(c, "the first flip swaps row and column", 0)
t_f1b = at(c, "so it lands at row one column zero", 0)
t_f2 = at(c, "the second flip reverses row one", 0)
t_f2b = at(c, "so column zero becomes column two", 0)
t_ex = at(c, "that is row one column two", 0)
FG = [geo(12, 92, 30, 3), geo(132, 92, 30, 3), geo(252, 92, 30, 3)]
f_vals = [A, FLIPPED, OUTG]
f_pos = [(0, 1), (1, 0), (1, 2)]
f_lab = ["start", "after flip one", "after flip two"]
f_where = ["row 0, col 1", "row 1, col 0", "row 1, col 2"]
f_t = [0.2, t_f1b, t_f2b]
fo = []
for k in range(3):
    st = [["hit" if (r, cc) == f_pos[k] else "on" for cc in range(N)] for r in range(N)]
    cxm = FG[k]["x0"] + FG[k]["w"] / 2
    fo.append(g("fade", f_t[k], txt(cxm, 78, f_lab[k], 13, MUT)))
    fo.append(g("up", f_t[k], ggrid(FG[k], f_vals[k], states=st)))
    fo.append(g("fade", f_t[k] + 0.3, txt(cxm, 202, f_where[k], 13, LW, extra=' font-weight="600"')))
fo.append(arrow_h(112, 130, 138, t_f1, MUT))
fo.append(arrow_h(232, 250, 138, t_f2, MUT))
fo.append(txt(180, 232, "swap row and column", 13, MUT, cls="fade", d=t_f1))
fo.append(txt(298, 252, "reverse the row", 13, MUT, cls="fade", d=t_f2))
fo.append(caption("Same place as the turn sends it.", t_ex + 0.6, y=284, fs=14))
figs["FollowOne"] = "\n".join(fo)

# ---------- Walk 1: swap across the diagonal ----------
c = card("First, swap across the diagonal.")
t_dg = at(c, "sit on the diagonal", 0)
swap_t = [at(c, "swap the eight with the six", 3), at(c, "swap the one with the seven", 3), at(c, "swap the nine with the five", 3)]
t_once = at(c, "each pair is swapped once", 0)
t_above = at(c, "only above the diagonal", 0)
wd = [line(GB["x0"] - 8, GB["y0"] - 8, GB["x0"] + GB["w"] + 8, GB["y0"] + GB["w"] + 8, 0.3, MID, 3, "6 5")]
pair_t = {}
for k, (a, b) in enumerate(flip_swaps(N)):
    pair_t[a] = pair_t[b] = swap_t[k]
for r in range(N):
    for cc in range(N):
        v = A[r][cc]
        cs, fs_ = GB["cs"], fsz(GB)
        if r == cc:
            wd.append(htok(cs, v, t_dg, fs_, hl="off")(*gpos(GB, r, cc)))
        else:
            t = pair_t[(r, cc)]
            wd.append(track([gpos(GB, r, cc), gpos(GB, cc, r)], [t], htok(cs, v, t, fs_)))
SW = [("8 swaps with 6", swap_t[0], LIME), ("1 swaps with 7", swap_t[1], LIME), ("9 swaps with 5", swap_t[2], LIME)]
wd.append(status(180, 252, [("3, 2 and 4 stay on the diagonal", t_dg, MUT)] + SW + [("each pair swapped once", t_once, LW)]))
wd.append(caption("Rows are now columns.", t_above + 0.4, y=284))
figs["WalkDiagonal"] = "\n".join(wd)

# ---------- Walk 2: reverse every row ----------
c = card("Then reverse every row.")
rs = [at(c, "swap the three with the seven", 3), at(c, "swap the eight with the five", 3), at(c, "swap the one with the four", 3)]
t_stay = at(c, "and the two stays", 0)
t_reads = at(c, "the grid now reads", 0)
t_done = at(c, "that is the quarter turn", 0)
row_t = {r: rs[r] for r in range(N)}
wr = []
for r in range(N):
    wr.append(g("out", (rs[r + 1] - 0.05) if r + 1 < N else (t_reads - 0.05), row_ring(GB, r, rs[r] - 0.35, LIME, "pop")))
for r in range(N):
    for cc in range(N):
        v = FLIPPED[r][cc]
        cs, fs_ = GB["cs"], fsz(GB)
        if cc == 1:
            wr.append(htok(cs, v, None, fs_)(*gpos(GB, r, cc)))
        else:
            wr.append(track([gpos(GB, r, cc), gpos(GB, r, 2 - cc)], [rs[r]], htok(cs, v, rs[r], fs_)))
wr.append(status(180, 252, [("3 swaps with 7", rs[0], LIME), ("8 swaps with 5, the 2 stays", rs[1], LIME),
                            ("1 swaps with 4", rs[2], LIME), ("7 6 3, 5 2 8, 4 9 1", t_reads, LW)]))
wr.append(caption("That is the quarter turn ✓", t_done, y=284))
figs["WalkRows"] = "\n".join(wr)

# ---------- The code: must match solution.rotate line for line ----------
CODE = [
    (0, [("def ", K), ("rotate(m):", W)]),
    (1, [("n = len(m)", W)]),
    (1, [("for ", K), ("i ", W), ("in ", K), ("range(n):", W)]),
    (2, [("for ", K), ("j ", W), ("in ", K), ("range(i + 1, n):", W)]),
    (3, [("m[i][j], m[j][i] = m[j][i], m[i][j]", LIME)]),
    (1, [("for ", K), ("row ", W), ("in ", K), ("m:", W)]),
    (2, [("row.reverse()", LIME)]),
]
c = card("Two loops and one reverse.")
cue = [((2, 2), at(c, "the outer loop goes down the rows", 1)),
       ((3, 4), at(c, "the inner loop starts one column past the diagonal", 1)),
       ((5, 6), at(c, "then every row is reversed in place", 0))]
Y0, LH = 6, 22
bars = []
for k, ((a, b), t) in enumerate(cue):
    y = Y0 + 44 + a * LH - 16
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(b - a + 1) * LH - 2}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(cue) - 1:
        rect = g("out", cue[k + 1][1] - 0.05, rect)
    bars.append(rect)
t_ng = at(c, "no second grid is made", 0)
figs["Code"] = "\n".join([
    code_window(CODE, y0=Y0, lh=LH, h=len(CODE) * LH + 30, under=bars),
    g("up", t_ng, f'<rect x="8" y="{Y0 + len(CODE) * LH + 44}" width="344" height="58" rx="10" fill="{P}"/>'
                  f'<text x="24" y="{Y0 + len(CODE) * LH + 68}" font-size="14" fill="{MUT}">time</text><text x="336" y="{Y0 + len(CODE) * LH + 68}" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">about n squared swaps</text>'
                  f'<text x="24" y="{Y0 + len(CODE) * LH + 90}" font-size="14" fill="{MUT}">memory</text><text x="336" y="{Y0 + len(CODE) * LH + 90}" text-anchor="end" font-size="14" font-weight="600" fill="{LIME}">no second grid</text>'),
])

# ---------- Another view: four numbers at a time ----------
c = card("Or turn four numbers at a time.")
RG = geo(34, 40, 52, 5)
SPARE = (252, 40)
ring_t = [at(c, "hold the three in a spare spot", 0), at(c, "move the seven up into the corner", 0), at(c, "move the four left", 0),
          at(c, "move the one down", 0), at(c, "then drop the three into the last corner", 1)]
t_edge = at(c, "the edge numbers turn the same way", 0)
t_mid = at(c, "and the middle stays", 1)
edge_t = [t_edge + 0.3 + 0.55 * k for k in range(5)]
rg = [txt(SPARE[0] + 26, SPARE[1] - 8, "spare spot", 13, MUT, cls="fade", d=0.2),
      f'<rect x="{SPARE[0]}" y="{SPARE[1]}" width="52" height="52" rx="6" fill="none" stroke="{MUT}" stroke-width="2" stroke-dasharray="5 4"/>',
      f'<path class="draw" style="--d:.4s" pathLength="1" d="M{RG["x0"] - 6} {RG["y0"] - 6} H{RG["x0"] + RG["w"] + 6} V{RG["y0"] + RG["w"] + 6} H{RG["x0"] - 6} Z" fill="none" stroke="{MID}" stroke-width="2.5"/>']


def ring_tokens(i, j, times, vals_grid):
    """The five writes of one ring: the first cell's number waits in the spare spot, the rest move one corner round."""
    mv = ring_moves(N, i, j)
    pos = lambda p: SPARE if p == "spare" else gpos(RG, *p)
    (_, top), (_, left), (_, bottom), (_, right), _ = mv
    assert mv[1][0] == top and mv[2][0] == left and mv[3][0] == bottom and mv[4][0] == right
    mk = lambda cellrc, t: htok(RG["cs"], vals_grid[cellrc[0]][cellrc[1]], t, fsz(RG))
    return [track([pos(top), SPARE, pos(right)], [times[0], times[4]], mk(top, times[4])),
            track([pos(left), pos(top)], [times[1]], mk(left, times[1])),
            track([pos(bottom), pos(left)], [times[2]], mk(bottom, times[2])),
            track([pos(right), pos(bottom)], [times[3]], mk(right, times[3]))]


_r1 = ring_tokens(0, 0, ring_t, A)
_r2 = ring_tokens(0, 1, edge_t, A)
rg += _r1[1:] + _r2[1:] + [_r1[0], _r2[0]]
rg.append(htok(RG["cs"], A[1][1], None, fsz(RG))(*gpos(RG, 1, 1)))
rg.append(f'<rect class="pop" style="--d:{t_mid:.2f}s" x="{gpos(RG, 1, 1)[0] - 4}" y="{gpos(RG, 1, 1)[1] - 4}" width="{RG["cs"] + 8}" height="{RG["cs"] + 8}" rx="9" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-dasharray="5 4"/>')
rg.append(status(180, 262, [("corners: 3 waits in the spare spot", ring_t[0], MUT), ("7, then 4, then 1 move round", ring_t[1], LIME),
                            ("3 drops into the last corner", ring_t[4], LIME), ("edges: the same four steps", t_edge, LW)], fs=14))
rg.append(caption("One spare spot, four numbers turned.", max(t_mid + 0.8, edge_t[-1] + 0.6), y=288, fs=14))
figs["Ring"] = "\n".join(rg)

# ---------- The cost: old against new ----------
c = card("Same time, almost no extra memory.")
c_time = at(c, "all three ways touch every number", 0)
c_copy = at(c, "the second grid way holds a whole extra grid", 0)
c_flip = at(c, "the flips and the ring hold one spare number", 0)
c_cmp = at(c, "for a twenty by twenty grid", 0)
figs["Cost"] = "\n".join([
    txt(180, 26, "a grid of 20 by 20 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    g("up", c_time, f'<rect x="8" y="40" width="344" height="40" rx="10" fill="{P}"/><text x="24" y="65" font-size="14" fill="{MUT}">time</text>'
                    f'<text x="336" y="65" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">all three: about n squared</text>'),
    txt(16, 110, "extra memory: second grid way", 13, MUT, anchor="start", cls="fade", d=c_copy),
    f'<rect class="grow" style="--d:{c_copy + 0.1:.2f}s" x="16" y="116" width="328" height="22" rx="4" fill="{CORAL}"/>',
    txt(344, 158, "400 numbers", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=c_copy + 0.8),
    txt(16, 186, "extra memory: two flips", 13, MUT, anchor="start", cls="fade", d=c_flip),
    f'<rect class="grow" style="--d:{c_flip + 0.1:.2f}s" x="16" y="192" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 209, "1 spare number", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_flip + 0.4),
    txt(16, 238, "extra memory: rings of four", 13, MUT, anchor="start", cls="fade", d=c_flip + 0.8),
    f'<rect class="grow" style="--d:{c_flip + 0.9:.2f}s" x="16" y="244" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 261, "1 spare number", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_flip + 1.2),
    caption("Bars drawn to scale.", c_cmp + 1.0, y=288, color=MUT),
])

# ---------- Watch out: the two classic slips ----------
c = card("Start the inner loop past the diagonal.")
t_a = at(c, "if the inner loop starts at column zero", 0)
t_b = at(c, "the reverse then leaves each row mirrored", 0)
t_c = at(c, "order matters too", 0)
mi = []
for y, head, line1, grid, t in [(10, "inner loop from column 0", "every pair swapped twice", DOUBLE, t_a),
                                (142, "reverse the rows first", "turns it the other way", MIRROR, t_c)]:
    gg = geo(246, y + 26, 26, 3)
    st = [["bad" if grid[r][cc] != OUTG[r][cc] else "on" for cc in range(N)] for r in range(N)]
    mi.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="122" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
                         f'<text x="22" y="{y + 28}" font-size="14" font-weight="600" fill="{CORAL}">{esc(head)}</text>'
                         f'<text x="22" y="{y + 54}" font-size="13" fill="{MUT}">{esc(line1)}</text>'
                         f'<text x="22" y="{y + 108}" font-size="13" fill="{LW}">top row: {grid[0][0]}, {grid[0][1]}, {grid[0][2]}</text>'
                         + ggrid(gg, grid, states=st)))
mi.append(g("fade", t_b, txt(22, 94, "each row is only mirrored", 13, MUT, anchor="start")))
mi.append(caption("The right top row is 7, 6, 3.", end_of(c) - 0.4, y=284, color=LIME))
figs["Mistakes"] = "\n".join(mi)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if NARRATED else "(estimated timings)")
