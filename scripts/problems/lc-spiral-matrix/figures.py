"""Generate the lc-spiral-matrix short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-spiral-matrix/figures.py src/components/shorts/figures/lc-spiral-matrix
Set SM_YAML to read a draft YAML instead of src/content/shorts/lc-spiral-matrix.yaml.
Walk timings come from public/shorts/lc-spiral-matrix/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (spiral_no_bottom_guard, spiral_no_left_guard, spiral_order, spiral_visited,  # noqa: E402
                      turns, visited_trace, walls_trace)

OUT = sys.argv[1]
SLUG = "lc-spiral-matrix"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example and the facts the figures show ----------
M = [[4, 9, 2, 7], [8, 1, 6, 3], [5, 11, 10, 12]]
ORDER = spiral_order(M)
assert ORDER == spiral_visited(M) == [4, 9, 2, 7, 3, 12, 10, 11, 5, 8, 1, 6]
SIDES = walls_trace(M)
CELLS = [rc for s in SIDES for rc in s[1]]
assert [M[r][c] for r, c in CELLS] == ORDER and len(CELLS) == 12
EV = visited_trace(M)
assert [(e[0], e[1]) for e in EV] == CELLS
TURN_AT = [k for k, e in enumerate(EV) if e[3]]
assert TURN_AT == [3, 5, 8, 9, 11]
ROW, COL = [[5, 8, 2]], [[5], [8], [2]]
assert spiral_no_bottom_guard(ROW) == [5, 8, 2, 8, 5] and spiral_order(ROW) == [5, 8, 2]
assert spiral_no_left_guard(COL) == [5, 8, 2, 8] and spiral_order(COL) == [5, 8, 2]
# the 5 by 6 grid of the key idea and why-it-works cards, and the 4 by 5 lap of the one-lap card
W56 = walls_trace([[0] * 6 for _ in range(5)])
assert [x[2] for x in W56[:4]] == [(1, 4, 0, 5), (1, 4, 0, 4), (1, 3, 0, 4), (1, 3, 1, 4)]
assert [x[0] for x in W56[:4]] == ["top", "right", "bottom", "left"]
assert [len(x[1]) for x in W56[:4]] == [6, 4, 5, 3]
assert (1, 4, 0, 4) == W56[1][2]  # key idea: after the top row and the right column
W45 = walls_trace([[0] * 5 for _ in range(4)])
assert W45[3][2] == (1, 2, 1, 3) and [rc for x in W45[:4] for rc in x[1]] == [
    (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (2, 4), (3, 4), (3, 3), (3, 2), (3, 1), (3, 0), (2, 0), (1, 0)]
BIG = visited_trace([[0] * 10 for _ in range(10)])
assert len(BIG) == 100 and sum(1 for e in BIG if e[3]) == turns(10, 10) == 19

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("SM_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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


def after(c, phrase, wanted, skip=0):
    """Times of the words in `wanted`, found in order, scanning on from the end of `phrase`."""
    ws = words_of(c)
    p = phrase.lower().split()
    start = next(i for i in range(len(ws) - len(p) + 1) if [w for w, _ in ws[i:i + len(p)]] == p) + len(p) + skip
    out = []
    j = start
    for w in wanted:
        while ws[j][0] != w:
            j += 1
        out.append(ws[j][1])
        j += 1
    return out


def end_of(c):
    return words_of(c)[-1][1]


def spread(t0, t1, n):
    """n times from t0 to t1 inclusive."""
    return [t0] if n == 1 else [t0 + (t1 - t0) * k / (n - 1) for k in range(n)]


def piecewise(anchors, n):
    """Times for steps 0..n-1 from (step, time) anchors, linear in between."""
    out = []
    for k in range(n):
        for (k0, t0), (k1, t1) in zip(anchors, anchors[1:]):
            if k0 <= k <= k1:
                out.append(t0 + (t1 - t0) * (k - k0) / (k1 - k0))
                break
    assert len(out) == n
    return out


# ---------- helpers (from the two-pointers, coin-change and unique-paths templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    label = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" '
             f'font-weight="600" fill="{ink}">{esc(str(v))}</text>') if v != "" else ""
    return f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>{label}</g>'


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
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def code_window(lines, y0=10, h=None, fs=12.5, lh=22, d0=0.2, hl=None):
    """lines: list of (indent_level, [(text, color), ...]). hl: {line index: time} for a highlight bar."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    hl = hl or {}
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hl[i]:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "while"}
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


def func_lines(func):
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    return body


def source_lines(func, a, b):
    """Lines a..b (1-based, inclusive) of the function, as they are in solution.py."""
    body = func_lines(func)[a - 1:b]
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


# ---------- grids ----------
class Grid:
    def __init__(s, rows, cols, cw, rh, gap, x0, y0):
        s.rows, s.cols, s.cw, s.rh, s.gap, s.x0, s.y0 = rows, cols, cw, rh, gap, x0, y0
        s.W = cols * cw + (cols - 1) * gap
        s.H = rows * rh + (rows - 1) * gap
        assert x0 >= 4 and x0 + s.W <= 356 and y0 + s.H <= 292, (x0, s.W, y0, s.H)

    def x(s, c):
        return s.x0 + c * (s.cw + s.gap)

    def y(s, r):
        return s.y0 + r * (s.rh + s.gap)

    def cx(s, c):
        return s.x(c) + s.cw / 2

    def cy(s, r):
        return s.y(r) + s.rh / 2

    def cell(s, r, c, v="", state="on", fs=18, cls="", d=None):
        return cell(s.x(c), s.y(r), s.cw, s.rh, v, state, fs, cls, d)

    def cells(s, vals=None, state="on", fs=18, cls="", d=None):
        out = [s.cell(r, c, "" if vals is None else vals[r][c], state, fs) for r in range(s.rows) for c in range(s.cols)]
        return g(cls, d, "".join(out)) if cls else "".join(out)


def digit(Gd, r, c, v, fill=LW, halo=P, fs=18, cls="", d=None):
    a = f' class="{cls} code"' if cls else ' class="code"'
    if cls:
        a += f' style="--d:{d:.2f}s"'
    return (f'<text{a} x="{Gd.cx(c):g}" y="{Gd.cy(r) + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" '
            f'fill="{fill}" stroke="{halo}" stroke-width="5" stroke-linejoin="round" paint-order="stroke">{esc(str(v))}</text>')


def seg(Gd, a, b, color, d, w=3.5):
    (r1, c1), (r2, c2) = a, b
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{Gd.cx(c1):.1f} {Gd.cy(r1):.1f} L{Gd.cx(c2):.1f} {Gd.cy(r2):.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')


def head(Gd, rc, dr_dc, color, d, size=7):
    """A small arrowhead on cell rc pointing in direction dr_dc."""
    r, c = rc
    dr, dc = dr_dc
    x, y = Gd.cx(c) + dc * 12, Gd.cy(r) + dr * 12
    px, py = -dr, dc
    pts = f"{x + dc * size:.1f},{y + dr * size:.1f} {x - dc * size * 0.2 + px * size * 0.8:.1f},{y - dr * size * 0.2 + py * size * 0.8:.1f} {x - dc * size * 0.2 - px * size * 0.8:.1f},{y - dr * size * 0.2 - py * size * 0.8:.1f}"
    return g("pop", d, f'<polygon points="{pts}" fill="{color}"/>')


SW, SGAP = 25, 3
SX0 = (360 - (12 * SW + 11 * SGAP)) / 2


def strip_cell(k, y, v, state, cls="", d=None, h=26):
    return cell(SX0 + k * (SW + SGAP), y, SW, h, v, state, 13, cls, d)


def strip(y, vals, times, state="on", fs_h=26):
    """The answer so far: cell k appears at times[k]."""
    return "".join(strip_cell(k, y, v, state, "fade", t, fs_h) for k, (v, t) in enumerate(zip(vals, times)))


# ---------- walls ----------
WALLS = ["top", "bottom", "left", "right"]


def wall_pos(Gd, name, i):
    return {"top": Gd.y(i) - Gd.gap / 2, "bottom": Gd.y(i) + Gd.rh + Gd.gap / 2,
            "left": Gd.x(i) - Gd.gap / 2, "right": Gd.x(i) + Gd.cw + Gd.gap / 2}[name]


def wall_lines(Gd, init, moves, color=LIME, w=4, d_in=None):
    """Four lime fences in the gaps between cells. init: {name: index}; moves: {name: [(time, new index), ...]}.
    Drawn first so the cells cover everything but the gaps."""
    out = []
    pad = Gd.gap / 2
    for name in WALLS:
        idx = init[name]
        hops = []
        for t, new in moves.get(name, []):
            hops.append((t, wall_pos(Gd, name, idx) - wall_pos(Gd, name, new)))
            idx = new
        p = wall_pos(Gd, name, idx)
        if name in ("top", "bottom"):
            line = f'<line x1="{Gd.x(0) - pad:g}" y1="{p:g}" x2="{Gd.x(Gd.cols - 1) + Gd.cw + pad:g}" y2="{p:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            axis = "dy"
        else:
            line = f'<line x1="{p:g}" y1="{Gd.y(0) - pad:g}" x2="{p:g}" y2="{Gd.y(Gd.rows - 1) + Gd.rh + pad:g}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            axis = "dx"
        for t, dd in hops[::-1]:
            line = f'<g class="move" style="--d:{t:.2f}s;--{axis}:{dd:g}px">{line}</g>'
        out.append(line if d_in is None else g("fade", d_in[name], line))
    return "\n".join(out)


STAT_X = {"top": 62, "bottom": 150, "left": 238, "right": 326}


def status(y, init, moves, d0=0.1, only=None):
    """The four wall numbers: 'top 0   bottom 2   left 0   right 3'. A value swaps when its wall moves."""
    out = []
    for name in (only or WALLS):
        x = STAT_X[name]
        out.append(txt(x - 4, y, name, 13, MUT, anchor="end", cls="fade", d=d0))
        vals = [str(init[name])] + [str(v) for _, v in moves.get(name, [])]
        times = [d0] + [t for t, _ in moves.get(name, [])]
        out.append(swap_text(x + 4, y, vals, times, fs=15, fill=LIME, anchor="start"))
    return "\n".join(out)


def read_flash(Gd, r, c, v, t, hold=0.7, fs=18):
    """The cell lights up lime when it is read, then settles to the read colour."""
    return (g("fade", t, Gd.cell(r, c, v, "hit", fs)) + g("fade", t + hold, Gd.cell(r, c, v, "off", fs)))


figs = {}

# ---------- Cover: the grid, the spiral, the answer ----------
CG = Grid(3, 4, 66, 42, 4, 42, 34)
cv = [txt(180, 24, "the grid", 13, MUT, cls="fade", d=0.1), CG.cells(None, "panel")]
cv.append(txt(CG.x(0) - 6, CG.cy(0) + 4, "start", 12, MUT, anchor="end", cls="fade", d=0.2))
for k in range(1, 12):
    cv.append(seg(CG, CELLS[k - 1], CELLS[k], LIME, 0.3 + 0.1 * k, 3.5))
cv.append(head(CG, CELLS[-1], (0, 1), LIME, 1.5))
cv += [digit(CG, r, c, M[r][c]) for r in range(3) for c in range(4)]
cv.append(txt(180, 198, "numbers, in the order they are read", 13, MUT, cls="fade", d=1.0))
cv.append(strip(206, ORDER, [1.2 + 0.1 * k for k in range(12)], "hit"))
cv.append(caption("Clockwise, from the top left.", 2.6, y=266))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: the spiral and the numbers, as you reach them ----------
C = card("Read the grid in a clockwise")
p_start = at(C, "start at the top left")
p_top, p_down, p_bot, p_up, p_in = (at(C, "right along the top"), at(C, "down the right side"), at(C, "left along the bottom"),
                                    at(C, "up the left side"), at(C, "keep spiralling inward"))
p_note = at(C, "write down each number")
tk = [p_start + 0.1, p_top + 0.2, p_top + 0.55, p_top + 0.9, p_down + 0.3, p_down + 0.8,
      p_bot + 0.1, p_bot + 0.5, p_bot + 0.9, p_up + 0.3, p_in + 0.3, p_in + 1.0]
assert tk == sorted(tk) and min(b - a for a, b in zip(tk, tk[1:])) >= 0.3, tk
pb = [txt(180, 24, "the grid", 13, MUT, cls="fade", d=0.1), CG.cells(None, "panel")]
pb.append(txt(CG.x(0) - 6, CG.cy(0) + 4, "start", 12, MUT, anchor="end", cls="fade", d=0.2))
for k in range(1, 12):
    pb.append(seg(CG, CELLS[k - 1], CELLS[k], LIME, tk[k], 3.5))
pb.append(head(CG, CELLS[-1], (0, 1), LIME, tk[11] + 0.4))
pb += [digit(CG, r, c, M[r][c]) for r in range(3) for c in range(4)]
pb += [digit(CG, r, c, M[r][c], fill=LIME, cls="fade", d=tk[k]) for k, (r, c) in enumerate(CELLS)]
pb.append(txt(180, 198, "numbers, in the order they are read", 13, MUT, cls="fade", d=p_note))
pb.append(strip(206, ORDER, [t + 0.15 for t in tk], "hit"))
figs["TheProblem"] = "\n".join(pb)

# ---------- The rules ----------
C = card("Up to ten by ten")
rules = [("1 to 10 rows, 1 to 10 columns", "a single row or column is fine", 0.3),
         ("any values, even negative", "only the order of the cells matters", at(C, "the values do not matter")),
         ("every cell is read once", "the answer has rows × columns numbers", at(C, "every cell is read once"))]
ru = []
for k, (a, b, t) in enumerate(rules):
    y = 14 + k * 84
    ru.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>'
                + bold(24, y + 30, a, 16, LW, anchor="start") + bold(24, y + 54, "→ " + b, 14, LIME, anchor="start")))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: where does the walk turn? ----------
C = card("Where does the walk turn")
TG = Grid(3, 4, 64, 44, 4, 46, 40)
t_follow, t_edge, t_second, t_early, t_read = (at(C, "follow the arrow"), at(C, "edge of the grid"), at(C, "on the second lap"),
                                               at(C, "turns early"), at(C, "already read"))
tt = spread(t_follow + 0.3, t_follow + 2.4, 10) + [t_second + 0.5, t_second + 1.2]
t_turns = at(C, "turns at the edge")
tn = [txt(180, 26, "the walk", 13, MUT, cls="fade", d=0.1), TG.cells(None, "panel")]
for k in range(1, 12):
    tn.append(seg(TG, CELLS[k - 1], CELLS[k], LIME, tt[k], 3.5))
tn.append(head(TG, CELLS[-1], (0, 1), LIME, tt[11] + 0.4))
tn += [digit(TG, r, c, M[r][c]) for r in range(3) for c in range(4)]
# blocked by the edge: a coral bar just outside the grid, where the walk would step
edge_bars = {3: (TG.x(3) + TG.cw + 4, TG.y(0) + 4, 5, TG.rh - 8), 5: (TG.x(3) + 6, TG.y(2) + TG.rh + 4, TG.cw - 12, 5),
             8: (TG.x(0) - 9, TG.y(2) + 4, 5, TG.rh - 8)}
for (k, (x, y, w, h)), te in zip(edge_bars.items(), [t_turns, t_edge, t_edge + 0.5]):
    tn.append(g("pop", te, f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="2.5" fill="{CORAL}"/>'))
for k, t in [(9, t_read), (11, t_read + 0.9)]:
    br, bc = EV[k][4]
    tn.append(g("pop", t, ring(TG.x(bc), TG.y(br), TG.cw, TG.rh, CORAL)))
LY = 226
tn.append(g("fade", t_turns, f'<rect x="40" y="{LY - 11}" width="5" height="16" rx="2.5" fill="{CORAL}"/>' + txt(54, LY + 2, "turn: the edge of the grid is next", 13, LW, anchor="start")))
tn.append(g("fade", t_read, f'<rect x="38" y="{LY + 19}" width="9" height="14" rx="3" fill="none" stroke="{CORAL}" stroke-width="2"/>' + txt(54, LY + 31, "turn: a read cell is next", 13, LW, anchor="start")))
tn.append(caption("What do those turns share?", end_of(C) - 0.6, y=282))
figs["TurnSpots"] = "\n".join(tn)

# ---------- Think first: what is left after one lap? ----------
C = card("What is left after one lap")
OG = Grid(4, 5, 52, 38, 4, 42, 44)
ring_cells = [(0, c) for c in range(5)] + [(r, 4) for r in range(1, 4)] + [(3, c) for c in range(3, -1, -1)] + [(r, 0) for r in range(2, 0, -1)]
assert len(ring_cells) == 14 == len(set(ring_cells)) and ring_cells == [rc for x in W45[:4] for rc in x[1]]
o_walk, o_look, o_shape = at(C, "walk once"), at(C, "look at the cells"), at(C, "what shape")
ot = spread(o_walk + 0.5, o_look - 0.3, 14)
on = [txt(180, 28, "4 rows, 5 columns", 13, MUT, cls="fade", d=0.1), OG.cells(None, "panel")]
for k, (r, c) in enumerate(ring_cells):
    on.append(g("fade", ot[k] + 0.3, OG.cell(r, c, "", "off")))
for k in range(1, 14):
    on.append(seg(OG, ring_cells[k - 1], ring_cells[k], LIME, ot[k], 3.5))
on.append(head(OG, ring_cells[-1], (-1, 0), LIME, ot[13] + 0.3))
inner = [(r, c) for r in range(1, 3) for c in range(1, 4)]
on.append(g("fade", o_look + 0.2, "".join(OG.cell(r, c, "", "hit") for r, c in inner)))
mx = OG.x(1) + (3 * OG.cw + 2 * OG.gap) / 2
my = OG.y(1) + (2 * OG.rh + OG.gap) / 2
on.append(g("pop", o_shape, bold(mx, my + 9, "?", 26, G)))
on.append(caption("The cells not read yet: what shape?", end_of(C) - 0.8, y=262))
figs["OneLap"] = "\n".join(on)

# ---------- The obvious way: walk, mark, turn when blocked ----------
C = card("Walk, mark each cell")
WG = Grid(3, 4, 52, 44, 4, 12, 56)
MGd = Grid(3, 4, 20, 20, 3, 256, 56 + (WG.H - (3 * 20 + 2 * 3)) // 2)
w_read, w_stop = at(C, "read a cell and mark it"), at(C, "stop when every cell")
wt = piecewise([(0, w_read), (11, w_stop + 0.9)], 12)
assert min(b - a for a, b in zip(wt, wt[1:])) >= 0.5, wt
facing = ["right"] + ["down", "left", "up", "right"]
face_t = [0.2] + [wt[k] + 0.4 for k in TURN_AT[:4]]
mw = [txt(12, 30, "facing", 13, MUT, anchor="start", cls="fade", d=0.1),
      swap_text(58, 30, facing, face_t, fs=15, fill=LIME, anchor="start"),
      txt(WG.x0 + WG.W / 2, 48, "the grid", 13, MUT, cls="fade", d=0.1),
      txt(MGd.x0 + MGd.W / 2, 48, "marks", 13, MUT, cls="fade", d=0.1),
      WG.cells(M, "on"), MGd.cells(None, "panel")]
for k, (r, c) in enumerate(CELLS):
    mw.append(g("fade", wt[k], WG.cell(r, c, M[r][c], "hit")))
    if k < 11:
        mw.append(g("fade", wt[k + 1], WG.cell(r, c, M[r][c], "off")))
    mw.append(g("pop", wt[k] + 0.25, f'<circle cx="{MGd.cx(c):g}" cy="{MGd.cy(r):g}" r="5" fill="{LIME}"/>'))
for k in TURN_AT[:4]:
    br, bc = EV[k][4]
    r, c = CELLS[k]
    if 0 <= br < 3 and 0 <= bc < 4:
        body = ring(WG.x(bc), WG.y(br), WG.cw, WG.rh, CORAL)
    elif bc >= 4:
        body = f'<rect x="{WG.x(3) + WG.cw + 4:g}" y="{WG.y(r) + 4:g}" width="5" height="{WG.rh - 8}" rx="2.5" fill="{CORAL}"/>'
    elif br >= 3:
        body = f'<rect x="{WG.x(c) + 6:g}" y="{WG.y(2) + WG.rh + 4:g}" width="{WG.cw - 12}" height="5" rx="2.5" fill="{CORAL}"/>'
    else:
        body = f'<rect x="{WG.x(0) - 9:g}" y="{WG.y(r) + 4:g}" width="5" height="{WG.rh - 8}" rx="2.5" fill="{CORAL}"/>'
    mw.append(flash(body, wt[k] + 0.3, wt[k] + 1.2))
mw.append(txt(13.5, 208, "answer so far", 13, MUT, anchor="start", cls="fade", d=0.1))
mw.append(strip(214, ORDER, [t + 0.2 for t in wt], "on"))
figs["MarksWalk"] = "\n".join(mw)

# ---------- The cost of the marks: a check at every step ----------
C = card("It works, but it checks")
c_fine, c_once, c_marks, c_asks, c_fewer, c_turn = (at(C, "time is fine"), at(C, "read once"), at(C, "marks grid is as big"),
                                                    at(C, "step asks"), at(C, "fewer than one"), at(C, "say turn"))
BS, BG = 15, 2
bx0, by0 = 14, 34
ct = spread(c_fine, c_once + 0.4, 100)
turn_t = spread(c_fewer, c_turn + 0.3, 19)
mc = [txt(bx0 + (10 * BS + 9 * BG) / 2, 24, "10 by 10 grid, in reading order", 13, MUT, cls="fade", d=0.1)]
for k, e in enumerate(BIG):
    r, c = e[0], e[1]
    mc.append(g("fade", ct[k], f'<rect x="{bx0 + c * (BS + BG)}" y="{by0 + r * (BS + BG)}" width="{BS}" height="{BS}" rx="3" fill="{MID}"/>'))
j = 0
for k, e in enumerate(BIG):
    if e[3]:
        r, c = e[0], e[1]
        mc.append(g("fade", turn_t[j], f'<rect x="{bx0 + c * (BS + BG)}" y="{by0 + r * (BS + BG)}" width="{BS}" height="{BS}" rx="3" fill="{CORAL}"/>'))
        j += 1
assert j == 19
mc.append(txt(bx0, 220, "one check per step", 13, MUT, anchor="start", cls="fade", d=c_asks))
RX = 214
mc += [g("up", c_marks, bold(RX, 52, "marks grid", 14, MUT, anchor="start") + bold(RX, 76, "100 cells", 19, CORAL, anchor="start")),
       g("up", c_asks, bold(RX, 112, "checks", 14, MUT, anchor="start") + bold(RX, 136, "100", 19, CORAL, anchor="start")),
       g("up", c_fewer - 0.3, f'<rect x="{RX}" y="152" width="14" height="14" rx="3" fill="{MID}"/>' + txt(RX + 22, 164, "go on: 81", 14, LW, anchor="start")
         + f'<rect x="{RX}" y="176" width="14" height="14" rx="3" fill="{CORAL}"/>' + txt(RX + 22, 188, "turn: 19", 14, LW, anchor="start"))]
mc.append(caption("Most checks say: keep going.", end_of(C) - 0.4, y=264))
figs["MarksCost"] = "\n".join(mc)

# ---------- The key idea: the read cells are a frame, four numbers describe the rest ----------
C = card("Cells already read always form")
KG = Grid(5, 6, 38, 30, 6, 51, 34)
k_read, k_rect = at(C, "already read hug"), at(C, "always a rectangle")
kr, kc = "first and last unread row", "first and last unread column"
k_walls = at(C, "four walls")
STATE = dict(top=1, bottom=4, left=0, right=4)
read_cells = [(0, c) for c in range(6)] + [(r, 5) for r in range(1, 5)]
kw_t = {"top": at(C, kr), "bottom": at(C, kr, 2), "left": at(C, kc), "right": at(C, kc, 2)}
kd = [wall_lines(KG, STATE, {}, d_in=kw_t), KG.cells(None, "on")]
kd.append(g("fade", k_read, "".join(KG.cell(r, c, "", "off") for r, c in read_cells)))
ux, uy = KG.x(0) + (5 * KG.cw + 4 * KG.gap) / 2, KG.y(1) + (4 * KG.rh + 3 * KG.gap) / 2
kd.append(g("fade", k_rect, f'<rect x="{ux - 36:g}" y="{uy - 14:g}" width="72" height="28" rx="8" fill="{P}"/>' + bold(ux, uy + 5, "unread", 15, LIME)))
for name in WALLS:
    kd.append(txt(STAT_X[name] - 4, 244, name, 13, MUT, anchor="end", cls="fade", d=kw_t[name]))
    kd.append(bold(STAT_X[name] + 4, 244, str(STATE[name]), 15, LIME, anchor="start", cls="fade", d=kw_t[name], code=True))
kd.append(caption("Four walls fence off the unread cells.", k_walls, y=278))
figs["KeyIdea"] = "\n".join(kd)

# ---------- Why it works: each side read moves its wall in ----------
C = card("Reading a side moves its wall")
Y0 = dict(top=0, bottom=4, left=0, right=5)
tr, tm = at(C, "read the top row"), at(C, "top wall moves down", 2)
rr, rm = at(C, "read the right column"), at(C, "right wall moves left", 2)
br_, bm = at(C, "read the bottom row"), at(C, "bottom wall moves up", 2)
lr, lm = at(C, "read the left column"), at(C, "left wall moves right", 2)
wm = {"top": [(tm, 1)], "right": [(rm, 4)], "bottom": [(bm, 3)], "left": [(lm, 1)]}
sides_y = [(tr, [(0, c) for c in range(6)]), (rr, [(r, 5) for r in range(1, 5)]),
           (br_, [(4, c) for c in range(4, -1, -1)]), (lr, [(r, 0) for r in range(3, 0, -1)])]
wy = [wall_lines(KG, Y0, wm), KG.cells(None, "on")]
for t0, cells_ in sides_y:
    for j, (r, c) in enumerate(cells_):
        wy.append(read_flash(KG, r, c, "", t0 + 0.12 * j, hold=0.9))
wy.append(status(244, Y0, wm))
wy.append(caption("Each side is read once, then walled off.", end_of(C) - 1.0, y=278))
figs["WhyItWorks"] = "\n".join(wy)

# ---------- The walk, first lap ----------
C = card("Read a side, then move")
WK = Grid(3, 4, 64, 46, 6, 43, 38)
vt = after(C, "top row left to right reads", ["four", "nine", "two", "seven"])
tmv = at(C, "top wall moves down", 2)
vr = after(C, "going down reads", ["three", "twelve"])
rmv = at(C, "right wall moves left", 2)
vb = after(C, "going left reads", ["ten", "eleven", "five"])
bmv = at(C, "bottom wall moves up", 2)
vl = after(C, "going up reads", ["eight"])
lmv = at(C, "left wall moves right", 2)
W0 = dict(top=0, bottom=2, left=0, right=3)
wmv = {"top": [(tmv, 1)], "right": [(rmv, 2)], "bottom": [(bmv, 1)], "left": [(lmv, 1)]}
times_cells = vt + vr + vb + vl
assert len(times_cells) == 10 and times_cells == sorted(times_cells)
wk = [wall_lines(WK, W0, wmv), WK.cells(M, "on")]
for t, (r, c) in zip(times_cells, CELLS[:10]):
    wk.append(read_flash(WK, r, c, M[r][c], t, hold=0.8))
wk.append(status(24, W0, wmv))
wk.append(txt(SX0, 206, "answer so far", 13, MUT, anchor="start", cls="fade", d=0.1))
wk.append(strip(212, ORDER[:10], [t + 0.15 for t in times_cells], "on"))
wk.append(caption("One lap read. Two numbers left.", end_of(C) - 0.5, y=272))
figs["WalkLap"] = "\n".join(wk)

# ---------- The walk, the last lap ----------
C = card("The last lap ends early")
vone = after(C, "left to right reads", ["one", "six"])
tmv2 = at(C, "top wall moves down", 2)
rmv2 = at(C, "its wall still moves left", 3)
sk = at(C, "bottom row is skipped")
lmv2 = at(C, "left wall moves right", 2)
stop = at(C, "so the walk stops")
W1 = dict(top=1, bottom=1, left=1, right=2)
wm2 = {"top": [(tmv2, 2)], "right": [(rmv2, 1)], "left": [(lmv2, 2)]}
inner2 = {(1, 1), (1, 2)}
wl = [wall_lines(WK, W1, wm2),
      "".join(WK.cell(r, c, M[r][c], "on" if (r, c) in inner2 else "off") for r in range(3) for c in range(4))]
for t, (r, c) in zip(vone, [(1, 1), (1, 2)]):
    wl.append(read_flash(WK, r, c, M[r][c], t, hold=0.8))
wl.append(status(24, W1, wm2))
wl.append(txt(SX0, 206, "answer so far", 13, MUT, anchor="start", cls="fade", d=0.1))
wl.append(strip(212, ORDER[:10], [0.2 + 0.03 * k for k in range(10)], "off"))
wl.append("".join(strip_cell(10 + j, 212, ORDER[10 + j], "on", "fade", vone[j] + 0.15) for j in range(2)))
wl.append(txt(346, 200, "bottom row: skipped", 13, MUT, anchor="end", cls="fade", d=sk))
wl.append(caption("The walls have met. Stop.", stop, y=272))
figs["WalkLast"] = "\n".join(wl)

# ---------- The code ----------
C = card("Four walls, then one loop")
c_walls, c_loop, c_top, c_tmove, c_right, c_rmove = (at(C, "four numbers are the walls"), at(C, "the loop runs"), at(C, "reads the top row"),
                                                     at(C, "top wall moves down", 2), at(C, "reads the right column"), at(C, "right wall moves left", 2))
code_a = source_lines("spiral_order", 1, 11)
figs["CodeTopRight"] = code_window(code_a, d0=0.1, hl={1: c_walls, 2: c_walls, 4: c_loop, 5: c_top, 6: c_top, 7: c_tmove, 8: c_right, 9: c_right, 10: c_rmove})
C = card("The last two sides check")
d_bl, d_skip = at(C, "the bottom row and the left column"), at(C, "that side is skipped")
code_b = [(1, [("# inside the while loop", MUT)])] + source_lines("spiral_order", 12, 20)
figs["CodeBottomLeft"] = code_window(code_b, d0=0.1, hl={1: d_bl, 5: d_bl, 2: d_skip, 3: d_skip, 4: d_skip, 6: d_skip, 7: d_skip, 8: d_skip})

# ---------- The cost: old against new, at ten by ten ----------
C = card("Same reading, far less")
cr, cm, cb = at(C, "read every number once"), at(C, "marks grid holds"), at(C, "no step asks")
rows = [("numbers read", [("marks", 100, MUT, "100"), ("walls", 100, MUT, "100")], cr),
        ("extra memory", [("marks", 100, CORAL, "100 marks"), ("walls", 4, LIME, "4 numbers")], cm),
        ("blocked checks", [("marks", 100, CORAL, "100"), ("walls", 0, LIME, "none")], cb)]
co = [txt(180, 20, "a ten by ten grid", 13, MUT, cls="fade", d=0.1)]
BX, BWMAX = 74, 190
for k, (title, bars, t) in enumerate(rows):
    y = 40 + k * 82
    co.append(bold(16, y + 8, title, 14, LW, anchor="start", cls="fade", d=t))
    for j, (lab, v, col, vl_) in enumerate(bars):
        by = y + 18 + j * 22
        co.append(txt(BX - 8, by + 13, lab, 13, MUT, anchor="end", cls="fade", d=t))
        w = max(BWMAX * v / 100, 0)
        if w:
            co.append(f'<rect class="grow" style="--d:{t + 0.2 + 0.3 * j:.2f}s" x="{BX}" y="{by}" width="{w:g}" height="16" rx="4" fill="{col}"/>')
        co.append(bold(BX + w + 8, by + 13, vl_, 13, col if col != MUT else LW, anchor="start", cls="fade", d=t + 0.7 + 0.3 * j))
co.append(caption("Same reading, and nothing to mark.", end_of(C) - 0.6, y=282))
figs["Cost"] = "\n".join(co)

# ---------- Watch out: a skipped check reads numbers twice ----------
C = card("Skip a check")
w_row = at(C, "take one row")
w_ans, w_col = at(C, "the answer is five"), at(C, "a column of three")
ra = after(C, "the answer is", ["five", "eight", "two", "eight", "five"])
mini_w = 28


def mini_cells(x0, y0, vals, vertical):
    out = []
    for i, v in enumerate(vals):
        x, y = (x0, y0 + i * (mini_w + 4)) if vertical else (x0 + i * (mini_w + 4), y0)
        out.append(cell(x, y, mini_w, mini_w, v, "panel", 15))
    return "".join(out)


wo = [txt(16, 24, "one row, bottom check missing", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=w_row),
      g("fade", w_row, mini_cells(16, 40, [5, 8, 2], False)),
      txt(190, 62, "right answer: 5 8 2", 13, MUT, anchor="start", cls="fade", d=w_ans),
      txt(16, 100, "answer", 13, MUT, anchor="start", cls="fade", d=w_ans)]
for k, v in enumerate([5, 8, 2, 8, 5]):
    wo.append(cell(16 + k * 38, 106, 34, 28, v, "bad" if k >= 3 else "hit", 15, "fade", ra[k] + 0.1))
wo.append(txt(16 + 5 * 38 + 4, 128, "✗", 20, CORAL, anchor="start", cls="pop", d=ra[4] + 0.5))
wo.append(txt(16, 168, "one column, left check missing", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=w_col))
wo.append(g("fade", w_col, mini_cells(16, 180, [5, 8, 2], True)))
wo.append(txt(100, 200, "answer", 13, MUT, anchor="start", cls="fade", d=w_col + 0.8))
for k, v in enumerate([5, 8, 2, 8]):
    wo.append(cell(100 + k * 38, 208, 34, 28, v, "bad" if k == 3 else "hit", 15, "fade", w_col + 1.0 + 0.3 * k))
wo.append(txt(100 + 4 * 38 + 4, 230, "✗", 20, CORAL, anchor="start", cls="pop", d=w_col + 2.4))
wo.append(txt(100, 262, "right answer: 5 8 2", 13, MUT, anchor="start", cls="fade", d=w_col + 0.8))
figs["WatchOut"] = "\n".join(wo)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
for f in yaml_figs:
    assert f.startswith(SLUG + "/") and len(f.split("/")[1].split("-")[0]) > 1, f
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
    assert l.strip() and l in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")

if os.environ.get("SM_DEBUG"):
    print("marks walk", [round(t, 1) for t in wt])
    print("lap", [round(t, 1) for t in times_cells], "moves", [round(x, 1) for x in (tmv, rmv, bmv, lmv)])
    print("last", [round(t, 1) for t in vone], round(tmv2, 1), round(rmv2, 1), round(sk, 1), round(lmv2, 1), round(stop, 1))
