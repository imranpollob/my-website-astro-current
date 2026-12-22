"""Generate the lc-longest-increasing-path-in-a-matrix short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/<slug>/figures.py src/components/shorts/figures/<slug> [draft.yaml]
The YAML defaults to the published one; pass a draft to draw the figures before the YAML goes live.
Walk timings come from public/shorts/<slug>/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (fill_trace, higher, longest_path, longest_path_memo, longest_path_plain,  # noqa: E402
                      longest_paths, memo_trace, plain_calls, slope, slope_calls)

OUT = sys.argv[1]
SLUG = "lc-longest-increasing-path-in-a-matrix"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
YAML = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example and everything the figures claim about it ----------
GRID = [[40, 70, 90], [30, 80, 90], [20, 50, 10]]
assert longest_path(GRID) == longest_path_memo(GRID) == longest_path_plain(GRID) == 6
C40, C70, T90, C30, C80, C90, C20, C50, C10 = [(r, c) for r in range(3) for c in range(3)]   # T90: the top ninety
PATHS = longest_paths(GRID)
assert PATHS == [[C20, C30, C40, C70, C80, C90]]
PATH = PATHS[0]
BEST, STEPS = fill_trace(GRID)
assert [BEST[p] for p in (C40, C70, T90, C30, C80, C90, C20, C50, C10)] == [4, 3, 1, 5, 2, 1, 6, 3, 4]
FILL = [s[0] for s in STEPS]
assert FILL == [T90, C90, C80, C70, C50, C40, C30, C20, C10]
_, EV = memo_trace(GRID)
SAVES = [e[1] for e in EV if e[0] == "save"]
assert SAVES == [C90, C80, T90, C70, C40, C30, C50, C20, C10]
assert sum(e[0] in ("call", "lookup") for e in EV) == 20
VISITS = plain_calls(GRID)
assert sum(VISITS.values()) == 41 and VISITS[C80] == 10 and VISITS[C90] == 12
SLOPE = {n: slope_calls(n) for n in (4, 5, 6, 7, 8)}
assert list(SLOPE.values()) == [226, 887, 3382, 12805, 48538] and len(str(slope_calls(200))) == 120

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(YAML))
TITLES = {}   # title -> 1-based card number (cover is 1)
DISPLAY = {}  # card number -> displayed text (title and body)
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


def end_of(c):
    ws = WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]
    return ws[-1][1]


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


def flash(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk(inner, hops):
    """hops: (delay, dx, dy) in time order, each the offset before that hop; inner is drawn at the last position."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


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


def status_panel(y, texts, times, final_fill=LIME, d0=0.2, h=44, fs=15):
    return (f'<rect class="fade" style="--d:{d0:.2f}s" x="16" y="{y}" width="328" height="{h}" rx="12" fill="{P}"/>\n'
            + swap_text(180, y + h / 2 + fs * 0.36, texts, times, fs=fs, final_fill=final_fill))


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def tri(cx, cy, direction, color=LIME, r=6):
    pts = {"up": [(cx, cy - r), (cx - r, cy + r * 0.6), (cx + r, cy + r * 0.6)],
           "down": [(cx, cy + r), (cx - r, cy - r * 0.6), (cx + r, cy - r * 0.6)],
           "left": [(cx - r, cy), (cx + r * 0.6, cy - r), (cx + r * 0.6, cy + r)],
           "right": [(cx + r, cy), (cx - r * 0.6, cy - r), (cx - r * 0.6, cy + r)]}[direction]
    return f'<path d="M{pts[0][0]:g} {pts[0][1]:g} L{pts[1][0]:g} {pts[1][1]:g} L{pts[2][0]:g} {pts[2][1]:g} Z" fill="{color}"/>'


def cross(cx, cy, r=9, d=0.0, cls="pop"):
    return g(cls, d, f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{CORAL}"/>'
             f'<path d="M{cx - r / 2.4:g} {cy - r / 2.4:g} L{cx + r / 2.4:g} {cy + r / 2.4:g} M{cx + r / 2.4:g} {cy - r / 2.4:g} L{cx - r / 2.4:g} {cy + r / 2.4:g}" '
             f'stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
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
            # highlights go under all the text, so they never cut a letter of the line above
            out.insert(2, f'<rect class="fade" style="--d:{t_hl:.2f}s" x="14" y="{y - lh * 0.74:g}" width="332" height="{lh - 1:g}" rx="4" fill="{MID}"/>')
        if not parts:
            continue
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "while", "continue"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and (tok.isspace() or parts[-1][1] == col):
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
    CODE_SHOWN.extend(l for l in body if l.strip())
    return body, [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


def line_of(body, piece):
    hits = [i for i, l in enumerate(body) if piece in l]
    assert len(hits) == 1, (piece, hits)
    return hits[0]


figs = {}

# ---------- the grid ----------
S, PITCH = 52, 70
GX, GY = 14, 16


def xy(p, x0=GX, y0=GY):
    return x0 + p[1] * PITCH, y0 + p[0] * PITCH


def mid(p, x0=GX, y0=GY):
    x, y = xy(p, x0, y0)
    return x + S / 2, y + S / 2


def num_cell(p, x0=GX, y0=GY, fill=LW, ink=G, badge_room=False):
    x, y = xy(p, x0, y0)
    tx, ty, fs = (x + 19, y + 21, 17) if badge_room else (x + S / 2, y + S / 2 + 7, 19)
    return (f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="9" fill="{fill}"/>'
            f'<text class="code" x="{tx:g}" y="{ty:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{GRID[p[0]][p[1]]}</text>')


ALL = [(r, c) for r in range(3) for c in range(3)]


def base_grid(x0=GX, y0=GY, dim=(), badge_room=False):
    return "\n".join(num_cell(p, x0, y0, MID if p in dim else LW, MUT if p in dim else G, badge_room) for p in ALL)


def lit(p, d, x0=GX, y0=GY, fill=LIME, ink=G, badge_room=False, cls="fade"):
    return g(cls, d, num_cell(p, x0, y0, fill, ink, badge_room))


def ring(p, color=LIME, x0=GX, y0=GY, w=3.5):
    x, y = xy(p, x0, y0)
    return f'<rect x="{x - 4}" y="{y - 4}" width="{S + 8}" height="{S + 8}" rx="12" fill="none" stroke="{color}" stroke-width="{w}"/>'


def hop(a, b, color=LIME, x0=GX, y0=GY, w=3.5):
    """An arrow in the gap from cell a to the touching cell b."""
    assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
    (ax, ay), (bx, by) = mid(a, x0, y0), mid(b, x0, y0)
    k = (S / 2 + 0.5) / PITCH
    return arrow(ax + (bx - ax) * k, ay + (by - ay) * k, bx - (bx - ax) * k, by - (by - ay) * k, color, w, 9)


def badge(p, v, d, x0=GX, y0=GY, fill=G, ink=LIME, cls="pop", r=12.5):
    """The saved answer, in the bottom right corner of the cell."""
    x, y = xy(p, x0, y0)
    cx, cy = x + S - 14, y + S - 14
    return g(cls, d, f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'
             f'<text class="code" x="{cx}" y="{cy + 5.4:g}" text-anchor="middle" font-size="15" font-weight="600" fill="{ink}">{v}</text>')


def hops_for(cells, times):
    return [(times[k - 1], (cells[k - 1][1] - cells[k][1]) * PITCH, (cells[k - 1][0] - cells[k][0]) * PITCH) for k in range(1, len(cells))]


def side_box(y, h, d=0.2, x=220, w=132):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def chips(vals, x, y, d_each, w=23, gap=3, fill=LW, ink=G):
    return "\n".join(g("pop", d, f'<rect x="{x + k * (w + gap)}" y="{y}" width="{w}" height="24" rx="5" fill="{fill}"/>'
                       + bold(x + k * (w + gap) + w / 2, y + 17, str(v), 13, ink, code=True)) for k, (v, d) in enumerate(zip(vals, d_each)))


def value(p):
    return GRID[p[0]][p[1]]


SIDE = 286   # centre of the side column

# ============================================================ Cover
X, Y = 84, 14
cov = [base_grid(X, Y)]
for k, p in enumerate(PATH):
    cov.append(lit(p, 0.3 + 0.3 * k, X, Y))
    if k:
        cov.append(g("fade", 0.2 + 0.3 * k, hop(PATH[k - 1], p, LIME, X, Y, 4)))
cov.append(caption("6 cells, always bigger", 2.3, y=256, fs=20))
figs["Cover"] = "\n".join(cov)

# ============================================================ Card 2: the climb
C = card("Climb through as many")
t_dir, t_big = at(C, "up down left or right"), at(C, "must be bigger")
t_step = [at(C, "from twenty", 1), at(C, "climb to thirty", 2), at(C, "forty"), at(C, "seventy"), at(C, "eighty and ninety"), at(C, "eighty and ninety", 2)]
t_six, t_none = at(C, "that is six cells"), at(C, "no path in this grid")
tc = [base_grid()]
cx, cy = mid(C80)
four = "".join(arrow(cx + dx * 27, cy + dy * 27, cx + dx * 44, cy + dy * 44, LIME, 3.5, 9) for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)))
tc.append(g("out", t_step[0] - 0.4, g("pop", t_dir, ring(C80, LW) + four)))
for k, p in enumerate(PATH):
    tc.append(lit(p, t_step[k]))
    if k:
        tc.append(g("fade", t_step[k] - 0.1, hop(PATH[k - 1], p)))
tc.append(side_box(16, 122))
tc.append(txt(SIDE, 42, "cells in the path", 13, MUT, cls="fade", d=0.3))
tc.append(swap_text(SIDE, 110, [str(k) for k in range(7)], [0.3] + t_step, fs=54, final_fill=LIME, code=True))
tc.append(side_box(150, 58))
tc.append(swap_text(SIDE, 185, ["", "4 directions", "bigger only", "start at 20"], [0.2, t_dir, t_big, t_step[0]], fs=15))
tc.append(status_panel(236, ["", "each step: a bigger number", "20 < 30 < 40 < 70 < 80 < 90", "the longest path has 6 cells"],
                       [0.2, t_big, t_step[0], t_none], fs=15))
figs["TheClimb"] = "\n".join(tc)

# ============================================================ Card 3: corners, ties, any start
C = card("No corners, no ties")
t_corner, t_touch, t_tie, t_eq = at(C, "forty cannot"), at(C, "only touch at a corner"), at(C, "ninety cannot"), at(C, "equal is not bigger")
t_small, t_ten, t_four = at(C, "the smallest number"), at(C, "from ten"), at(C, "only four cells")
ns = [base_grid()]
gapx, gapy = GX + S + 9, GY + S + 9
ns.append(g("out", t_tie - 0.2, g("pop", t_corner, ring(C40, CORAL) + ring(C80, CORAL))))
ns.append(cross(gapx, gapy, 11, t_touch))
ns.append(g("out", t_small - 0.2, g("pop", t_tie, ring(T90, CORAL) + ring(C90, CORAL))))
ns.append(cross(mid(T90)[0], GY + S + 9, 11, t_eq))
p10 = [C10, C50, C80, C90]
assert BEST[C10] == 4 and all(q in higher(GRID, p) for p, q in zip(p10, p10[1:])) and min(map(min, GRID)) == 10
ns.append(g("pop", t_small, ring(C10, LW)))
span = max(0.35, (t_four - t_ten - 0.4) / 3)
for k, p in enumerate(p10):
    ns.append(lit(p, t_ten + span * k))
    if k:
        ns.append(g("fade", t_ten + span * k - 0.1, hop(p10[k - 1], p)))
for k, (y, t, head, sub, col) in enumerate([(16, t_corner, "40 to 80", "corner touch ✗", CORAL), (84, t_tie, "90 to 90", "equal ✗", CORAL), (152, t_ten, "from 10", "4 cells, not 6", LIME)]):
    ns.append(g("up", t, f'<rect x="220" y="{y}" width="132" height="56" rx="12" fill="{P}"/>' + bold(SIDE, y + 24, head, 16, LW, code=True)
                + bold(SIDE, y + 44, sub, 13, col)))
ns.append(status_panel(236, ["", "corners do not count", "ties do not count", "the smallest start is not the best"],
                       [0.2, t_touch, t_eq, t_four], fs=15))
figs["NoShortcuts"] = "\n".join(ns)

# ============================================================ Card 4: the rules
C = card("Up to two hundred")
t_cells, t_start, t_rep, t_wind, t_ans, t_few, t_one = (at(C, "forty thousand cells"), at(C, "any of them"), at(C, "numbers can repeat"), at(C, "one path can wind"),
                                                        at(C, "the answer can be"), at(C, "work on each cell"), at(C, "a grid with one cell"))
sx, sy, sq = 22, 40, 150
cols9 = 9
step = (sq - 20) / (cols9 - 1)
pts = []
for k in range(cols9):
    x = sx + 10 + k * step
    pts += [(x, sy + 10), (x, sy + sq - 10)] if k % 2 == 0 else [(x, sy + sq - 10), (x, sy + 10)]
wind = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
ru = [f'<rect class="fade" style="--d:.2s" x="{sx}" y="{sy}" width="{sq}" height="{sq}" rx="8" fill="{P}" stroke="{LW}" stroke-width="2"/>',
      txt(sx + sq / 2, sy - 10, "up to 200 columns", 13, MUT, cls="fade", d=0.3),
      txt(sx + sq / 2, sy + sq + 20, "up to 200 rows", 13, MUT, cls="fade", d=0.4),
      f'<path class="draw" style="--d:{t_wind:.2f}s" pathLength="1" d="{wind}" fill="none" stroke="{LIME}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
      g("pop", t_wind, f'<circle cx="{pts[0][0]}" cy="{pts[0][1]}" r="6" fill="{LW}"/>'),
      g("pop", t_ans, f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="6" fill="{LW}"/>')]
for k, (t, a, b) in enumerate([(t_cells, "40,000 cells", "any can be the start"), (t_rep, "repeats allowed", "equal is not a step"),
                               (t_ans, "answer up to 40,000", "one path, every cell"), (t_one, "one cell", "answer 1")]):
    y = 24 + k * 50
    ru.append(g("up", t, bold(190, y + 12, a, 15, LIME if k == 2 else LW, anchor="start") + txt(190, y + 30, b, 13, MUT, anchor="start")))
ru.append(caption("Work on each cell only a few times.", t_few, y=262))
figs["Rules"] = "\n".join(ru)

# ============================================================ Card 5: look behind
C = card("Could a path ever")
t_go, t_now, t_look, t_less, t_again = at(C, "you climbed twenty", 2), at(C, "you stand on seventy", 3), at(C, "look at the cells"), at(C, "each one is smaller"), at(C, "what would it take")
LY = 44
lb = [base_grid(y0=LY)]
for k, p in enumerate([C20, C30, C40, C70]):
    t = [t_go, at(C, "thirty"), at(C, "forty"), t_now][k]
    lb.append(lit(p, t, y0=LY))
    if k:
        lb.append(g("fade", t - 0.1, hop(PATH[k - 1], p, y0=LY)))
lb.append(g("pop", t_now + 0.2, ring(C70, LW, y0=LY)))
lb.append(bold(mid(C70)[0], LY + S + 14, "you", 13, LW, cls="fade", d=t_now + 0.2))
lb.append(side_box(LY, 192))
lb.append(txt(SIDE, LY + 28, "behind you", 13, MUT, cls="fade", d=t_look))
for k, p in enumerate([C40, C30, C20]):
    lb.append(g("pop", t_less + 0.35 * k, ring(p, CORAL, y0=LY)))
    lb.append(bold(SIDE, LY + 72 + 44 * k, f"{value(p)} < 70", 21, LW, cls="fade", d=t_less + 0.35 * k, code=True))
x1, x2 = mid(C70)[0], mid(C40)[0]
lb.append(g("fade", t_again, f'<path d="M{x1:g} {LY - 7} C {x1:g} 10, {x2:g} 10, {x2:g} {LY - 16}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-dasharray="6 5"/>'
            + tri(x2, LY - 13, "down", CORAL, 7)))
lb.append(g("pop", t_again + 0.4, f'<circle cx="{(x1 + x2) / 2:g}" cy="18" r="13" fill="{CORAL}"/>' + bold((x1 + x2) / 2, 24, "?", 17, INK)))
lb.append(caption("The numbers only go up.", t_less + 1.2, y=272, fs=17))
figs["LookBehind"] = "\n".join(lb)

# ============================================================ Card 6: ask next door
C = card("What if your neighbours")
t_st, t_40, t_80, t_say, t_left = at(C, "stand on the thirty"), at(C, "forty and eighty"), at(C, "forty and eighty", 2), at(C, "say each"), at(C, "what is left")
an = [base_grid(dim=(C70, T90, C90, C20, C50, C10)), g("pop", t_st, ring(C30, LIME)),
      g("fade", t_40, hop(C30, C40)), g("fade", t_80, hop(C30, C80))]
for k, (y, p, t) in enumerate([(16, C40, t_say), (84, C80, t_say + 0.7)]):
    an.append(g("pop", t, f'<rect x="220" y="{y}" width="132" height="56" rx="12" fill="{LW}"/>'
                + bold(SIDE, y + 23, f"{value(p)} says", 14, G) + bold(SIDE, y + 44, "my longest is …", 14, G)))
an.append(g("pop", t_left, f'<rect x="220" y="152" width="132" height="56" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2.5"/>'
            + bold(SIDE, 175, "30 must", 14, LIME) + bold(SIDE, 198, "?", 20, LIME)))
an.append(caption("Two answers in. What do you do?", t_left + 0.5, y=262, fs=16))
figs["AskNextDoor"] = "\n".join(an)

# ============================================================ Card 8: every climb from thirty
C = card("Walk every climb")
t_take = at(C, "take the thirty")
climbs = [([C30, C40, C70, C80, C90], [t_take, at(C, "one climb goes to forty", 4), at(C, "seventy"), at(C, "eighty"), at(C, "ninety")]),
          ([C30, C40, C70, T90], [at(C, "another goes"), at(C, "another goes to forty", 3), at(C, "seventy", nth=2), at(C, "the top ninety", 1)]),
          ([C30, C80, C90], [at(C, "a third goes"), at(C, "a third goes to eighty", 4), at(C, "then ninety", 1)])]
t_long, t_five, t_same, t_keep = at(C, "the longest has"), at(C, "so thirty gets five"), at(C, "do the same"), at(C, "keep the longest of all")
ends = [climbs[1][1][0] - 0.25, climbs[2][1][0] - 0.25, t_long]
ec = [base_grid()]
for (cells, ts), t_end in zip(climbs, ends):
    body = "".join(lit(p, t) + (g("fade", max(0, t - 0.1), hop(cells[k - 1], p)) if k else "") for k, (p, t) in enumerate(zip(cells, ts)))
    ec.append(g("out", t_end, body))
ec.append(g("fade", t_take, ring(C30, LIME)))
ec.append(lit(C30, t_five, badge_room=True))
ec.append(badge(C30, 5, t_five + 0.1, r=13))
ec.append(side_box(16, 192, x=216, w=136))
for k, (cells, ts) in enumerate(climbs):
    y = 26 + 62 * k
    ec.append(chips([value(p) for p in cells], 223, y, ts, w=22, gap=3))
    ec.append(bold(225, y + 42, f"{len(cells)} cells", 14, LIME if k == 0 else MUT, anchor="start", cls="fade", d=ts[-1] + 0.3))
ec.append(g("pop", t_long, f'<rect x="219" y="22" width="130" height="50" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
for k, p in enumerate([q for q in ALL if q != C30]):
    ec.append(g("fade", t_same + 0.12 * k, ring(p, MUT, w=2)))
ec.append(status_panel(236, ["", "climb 1 from 30", "climb 2 from 30", "climb 3 from 30", "longest from 30: 5 cells", "now the other 8 starts"],
                       [0.2, t_take, climbs[1][1][0], climbs[2][1][0], t_long, t_same], fs=15))
figs["EveryClimb"] = "\n".join(ec)

# ============================================================ Card 9: visit counts
C = card("The same cells are climbed")
t_tw, t_walks, t_count, t_80, t_90, t_41 = at(C, "twenty can go"), at(C, "so it walks"), at(C, "count every visit"), at(C, "eighty is visited"), at(C, "the ninety beside it"), at(C, "nine cells take")
vc = [base_grid(badge_room=True)]
body = lit(C20, t_tw, badge_room=True) + lit(C30, t_tw + 0.6, badge_room=True) + g("fade", t_tw + 0.5, hop(C20, C30))
for k, (a, b) in enumerate([(C30, C40), (C30, C80), (C40, C70), (C80, C90), (C70, C80), (C70, T90)]):
    body += g("fade", t_walks + 0.2 * k, hop(a, b, CORAL)) + (lit(b, t_walks + 0.2 * k, fill=CORAL, ink=INK, badge_room=True) if (a, b) != (C70, C80) else "")
vc.append(g("out", t_count - 0.1, body))
for k, p in enumerate(ALL):
    v = VISITS[p]
    hot = p in (C80, C90)
    t = {C80: t_80, C90: t_90}.get(p, t_count + 0.2 + 0.15 * k)
    if hot:
        vc.append(lit(p, t, fill=CORAL, ink=INK, badge_room=True))
    vc.append(badge(p, v, t, fill=INK if hot else G, ink=LW))
vc.append(side_box(16, 192))
vc.append(txt(SIDE, 42, "total visits", 13, MUT, cls="fade", d=t_count))
vc.append(bold(SIDE, 104, "41", 52, CORAL, cls="pop", d=t_41, code=True))
vc.append(txt(SIDE, 140, "small circle:", 13, MUT, cls="fade", d=t_count + 0.2))
vc.append(txt(SIDE, 158, "visits to that cell", 13, MUT, cls="fade", d=t_count + 0.2))
BW = 328 / 41
vc += [f'<rect class="grow" style="--d:{t_41:.2f}s" x="16" y="226" width="{9 * BW:g}" height="22" rx="4" fill="{LW}"/>',
       bold(24 + 9 * BW, 242, "9 cells", 14, LW, anchor="start", cls="fade", d=t_41 + 0.2),
       f'<rect class="grow" style="--d:{t_41 + 0.5:.2f}s" x="16" y="256" width="328" height="22" rx="4" fill="{CORAL}"/>',
       bold(24, 272, "41 visits", 14, INK, anchor="start", cls="fade", d=t_41 + 0.9)]
figs["VisitCounts"] = "\n".join(vc)

# ============================================================ Card 10: growth
C = card("One more row and column")
t_gr, t_5, t_8, t_200, t_dig = at(C, "take a grid"), at(C, "five by five"), at(C, "eight by eight"), at(C, "at two hundred by"), at(C, "a hundred and twenty")
gw = []
mini = slope(4)
ms, mp, mx0, my0 = 26, 32, 20, 34
for r in range(4):
    for c in range(4):
        x, y = mx0 + c * mp, my0 + r * mp
        gw.append(g("pop", t_gr + 0.12 * (r + c), f'<rect x="{x}" y="{y}" width="{ms}" height="{ms}" rx="5" fill="{LW}"/>' + bold(x + ms / 2, y + 18, str(mini[r][c]), 14, G, code=True)))
gw.append(txt(mx0, 22, "every step right or down goes up", 13, MUT, anchor="start", cls="fade", d=t_gr))
BASE, HMAX = 238, 196
t_bar = {4: t_5 - 0.4, 5: t_5, 6: t_5 + (t_8 - t_5) / 3, 7: t_5 + 2 * (t_8 - t_5) / 3, 8: t_8}
for k, (n, v) in enumerate(SLOPE.items()):
    x = 24 + k * 68
    h = max(1, HMAX * v / SLOPE[8])
    col = CORAL
    t = t_bar[n]
    gw.append(g("up", t, f'<rect x="{x}" y="{BASE - h:.1f}" width="44" height="{h:.1f}" rx="{min(5, h / 2):.1f}" fill="{col}"/>'))
    gw.append(bold(x + 22, BASE - h - 7, f"{v:,}", 14, CORAL if n == 8 else LW, cls="fade", d=t + 0.2, code=True))
    gw.append(txt(x + 22, BASE + 17, f"{n} × {n}", 13, MUT, extra=' font-weight="600"', cls="fade", d=t))
gw.append(caption("200 × 200: a number with 120 digits", t_dig, y=282, color=CORAL, fs=15))
figs["Growth"] = "\n".join(gw)

# ============================================================ Card 11: save it
C = card("Work each cell out once")
t_30, t_70, t_50, t_work, t_write, t_read, t_dp, t_state = (at(C, "thirty seventy and fifty"), at(C, "thirty seventy and fifty", 1), at(C, "thirty seventy and fifty", 3), at(C, "so work out", 1),
                                                          at(C, "write its answer"), at(C, "just read it"), at(C, "this is dynamic"), at(C, "what we save"))
sv = [base_grid(dim=(C40, T90, C20, C10), badge_room=True)]
for p, t in ((C30, t_30), (C70, t_70), (C50, t_50)):
    assert C80 in higher(GRID, p)
    sv.append(g("out", t_read - 0.2, g("fade", t, hop(p, C80, LW) + ring(p, LW))))
sv.append(lit(C80, t_work, badge_room=True))
sv.append(g("fade", t_work + 0.4, hop(C80, C90)))
sv.append(badge(C80, 2, t_write, r=14))
for k, (p, dx, dy) in enumerate([(C30, 1, 0), (C70, 0, 1), (C50, 0, -1)]):
    sv.append(g("fade", t_read + 0.3 * k, hop(C80, p, LIME) + ring(p, LIME)))
rows = [(16, t_work, "work out 80", "80, 90: 2 cells", LW), (84, t_write, "write it down", "80 holds 2", LIME), (152, t_read, "read it", "3 ask, 1 answer", LIME)]
for y, t, a, b, col in rows:
    sv.append(g("up", t, f'<rect x="220" y="{y}" width="132" height="56" rx="12" fill="{P}"/>' + bold(SIDE, y + 24, a, 15, col) + txt(SIDE, y + 43, b, 13, MUT)))
sv.append(g("up", t_dp, f'<rect x="16" y="222" width="328" height="66" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>' + bold(180, 248, "dynamic programming, Part 24", 16, LIME)))
sv.append(bold(180, 273, "save: the longest path from each cell", 14, LW, cls="fade", d=t_state))
figs["SaveIt"] = "\n".join(sv)

# ============================================================ Card 12: the way ahead
C = card("The way in never")
t_in = [at(C, "from thirty", 1), at(C, "from seventy", 1), at(C, "from fifty", 1)]
t_beh, t_ahd, t_block, t_one, t_every = at(C, "behind you"), at(C, "ahead every"), at(C, "so the path behind"), at(C, "the eighty has one"), at(C, "for every way in")
wa = [base_grid(dim=(C40, T90, C20, C10), badge_room=True)]
for p, t in zip((C30, C70, C50), t_in):
    wa.append(g("pop", t, ring(p, LW)))
    wa.append(g("fade", t + 0.2, hop(p, C80, LW)))
    wa.append(lit(p, t_beh, fill=MUT, badge_room=True))
wa.append(lit(C80, t_in[0], fill=LIME, badge_room=True))
wa.append(g("fade", t_ahd, hop(C80, C90)))
wa.append(lit(C90, t_ahd, badge_room=True))
wa.append(badge(C80, 2, t_one, r=14))
wa.append(side_box(16, 192))
wa.append(bold(247, 42, "behind", 13, MUT, cls="fade", d=t_beh))
wa.append(bold(318, 42, "ahead", 13, LIME, cls="fade", d=t_ahd))
for k, (p, t) in enumerate(zip((C30, C70, C50), t_in)):
    y = 56 + 48 * k
    wa.append(g("up", t, f'<rect x="230" y="{y}" width="34" height="30" rx="6" fill="{MUT}"/>' + bold(247, y + 20, str(value(p)), 15, G, code=True)))
    wa.append(g("fade", t_ahd + 0.2 * k, arrow(268, y + 15, 282, y + 15, LIME, 3, 7)
                + f'<rect x="286" y="{y}" width="60" height="30" rx="6" fill="{LIME}"/>' + bold(316, y + 20, "80 90", 15, G, code=True)))
wa.append(status_panel(236, ["", "three ways into the 80", "behind: all below 80", "ahead: all above 80", "behind cannot block ahead", "one answer for every way in: 2"],
                       [0.2, t_in[0], t_beh, t_ahd, t_block, t_one], fs=15))
figs["WayAhead"] = "\n".join(wa)

# ============================================================ Card 13: the first climb
C = card("The first climb")
f40, f70, f80, f90 = at(C, "start at the forty"), at(C, "it asks seventy", 1), at(C, "which asks eighty", 1), at(C, "which asks ninety", 1)
s90, s80, fT, sT, f_l, s70, s40 = (at(C, "so save one"), at(C, "eighty saves two"), at(C, "seventy still has"), at(C, "that saves one"), at(C, "the longer way"),
                                  at(C, "seventy saves three"), at(C, "forty saves four"))
fc = [base_grid(badge_room=True)]
seq = [(C40, f40, s40), (C70, f70, s70), (C80, f80, s80), (C90, f90, s90), (T90, fT + 0.7, sT)]
for p, a, b in seq:                                       # waiting cells are muted green, saved ones lime
    fc.append(g("out", b + 0.2, lit(p, a, fill=MUT, badge_room=True)))
    fc.append(lit(p, b, badge_room=True))
    fc.append(badge(p, BEST[p], b + 0.1, r=13))
for a, b, t in ((C40, C70, f70), (C70, C80, f80), (C80, C90, f90), (C70, T90, fT + 0.7)):
    fc.append(g("fade", t - 0.1, hop(a, b, LW)))
where = [C40, C70, C80, C90, C80, C70, T90, C70, C40]
t_where = [f70, f80, f90, s80 - 0.3, fT - 0.1, fT + 0.7, f_l, s40 - 0.3]
fc.append(g("fade", f40, walk(ring(where[-1], LIME), hops_for(where, t_where))))
fc.append(side_box(16, 192))
fc.append(txt(SIDE, 40, "calls waiting", 13, MUT, cls="fade", d=0.3))
plate_y = {C40: 172, C70: 138, C80: 104, C90: 70, T90: 104}
for p, a, b in seq:
    y = plate_y[p]
    fc.append(g("out", b + 0.5, g("up", a, f'<rect x="236" y="{y}" width="100" height="29" rx="7" fill="{LW}"/>' + bold(SIDE, y + 20, f"climb {value(p)}", 14, G))))
fc.append(bold(SIDE, 126, "5 saved", 18, LIME, cls="fade", d=s40 + 1.0))
fc.append(status_panel(236, ["", "ask the bigger neighbour", "nothing bigger: save 1", "80: 1 + 1 = 2", "70: one more neighbour", "70: 1 + max(2, 1) = 3", "40: 1 + 3 = 4"],
                       [0.2, f70, s90 - 0.8, s80, fT, f_l, s40], fs=15))
figs["FirstClimb"] = "\n".join(fc)

# ============================================================ Card 14: mostly reading
C = card("The other cells mostly")
r30, s30, r20, a50, r50, s50, k20, s20 = (at(C, "thirty reads"), at(C, "it saves five"), at(C, "twenty reads"), at(C, "then asks fifty"), at(C, "fifty reads"),
                                          at(C, "saves three"), at(C, "twenty keeps"), at(C, "saves six"))
r10, s10, t_max, t_20 = at(C, "last ten reads"), at(C, "saves four"), at(C, "the largest is six"), at(C, "twenty visits")
mr = [base_grid(badge_room=True)]
for p in SAVES[:5]:
    mr.append(num_cell(p, fill=LIME, badge_room=True) + badge(p, BEST[p], 0.1, cls="fade", r=13))
reads = [(C40, C30, r30, s30 + 0.6), (C80, C30, r30 + 0.6, s30 + 0.6), (C30, C20, r20, s20 + 0.8), (C80, C50, r50, s50 + 0.6),
         (C50, C20, s50 + 0.7, s20 + 0.8), (C90, C10, r10 + 0.3, s10 + 0.8), (C50, C10, r10 + 0.9, s10 + 0.8)]
assert {(b, a) for a, b, *_ in reads} == {(p, q) for p in (C30, C20, C50, C10) for q in higher(GRID, p)}
for a, b, t0, t1 in reads:
    mr.append(flash(hop(a, b, LIME), t0, t1))
mr.append(flash(hop(C20, C50, LW), a50, r50 + 0.2))
for p, t in ((C30, s30), (C50, s50), (C20, s20), (C10, s10)):
    mr.append(lit(p, t, badge_room=True))
    mr.append(badge(p, BEST[p], t + 0.1, r=13))
where = [C40, C30, C20, C50, C20, C10]
mr.append(g("out", t_max - 0.1, g("fade", 0.3, walk(ring(where[-1], LW), hops_for(where, [r30 - 0.4, r20 - 0.4, a50 + 0.2, k20 - 0.1, r10 - 0.3])))))
mr.append(g("pop", t_max, ring(C20, LW, w=5)))
mr.append(side_box(16, 92))
mr.append(txt(SIDE, 42, "cells saved", 13, MUT, cls="fade", d=0.3))
mr.append(swap_text(SIDE, 90, ["5", "6", "7", "8", "9"], [0.3, s30, s50, s20, s10], fs=40, final_fill=LIME, code=True))
mr.append(side_box(116, 92))
mr.append(txt(SIDE, 142, "longest path", 13, MUT, cls="fade", d=0.3))
mr.append(bold(SIDE, 190, "6", 40, LIME, cls="pop", d=t_max, code=True))
mr.append(status_panel(236, ["", "30 reads 4 and 2", "30: 1 + max(4, 2) = 5", "20 reads 5, asks 50", "50 reads 2", "50: 1 + 2 = 3",
                             "20: 1 + max(5, 3) = 6", "10 reads 1 and 3", "10: 1 + max(1, 3) = 4", "20 visits, not 41"],
                       [0.2, r30, s30, r20, r50, s50, k20, r10, s10, t_20], fs=16))
figs["MostlyRead"] = "\n".join(mr)

# ============================================================ Card 15: the memo code
C = card("Look for a saved")
body, lines = source_lines("longest_path_memo")
t_has, t_ask, t_keepl, t_add, t_end = at(C, "if the cell has"), at(C, "ask each higher"), at(C, "keep the longest"), at(C, "add one"), at(C, "at the end")
hl = [line_of(body, "if cell in best"), line_of(body, "if cell in best") + 1, line_of(body, "for n in"), line_of(body, "ahead = max"), line_of(body, "best[cell] = 1"), line_of(body, "return max")]
figs["CodeMemo"] = code_window(lines, y0=6, lh=19, hl=hl, hl_d=[t_has, t_has, t_ask, t_keepl, t_add, t_end])

# ============================================================ Card 16: too deep
C = card("Fast, but the calls")
t_once, t_wait, t_wind, t_40k, t_lim, t_err = at(C, "each cell is worked"), at(C, "a call waits"), at(C, "if the numbers wind"), at(C, "forty thousand"), at(C, "pythons default limit"), at(C, "recursion error")
ds, dx0, dy0 = 126, 24, 50
stp = (ds - 20) / 6
pts = []
for k in range(7):
    x = dx0 + 10 + k * stp
    pts += [(x, dy0 + 10), (x, dy0 + ds - 10)] if k % 2 == 0 else [(x, dy0 + ds - 10), (x, dy0 + 10)]
wind = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
td = [bold(16, 28, "each cell worked out once ✓", 14, LIME, anchor="start", cls="fade", d=t_once),
      f'<rect class="fade" style="--d:{t_wind - 0.2:.2f}s" x="{dx0}" y="{dy0}" width="{ds}" height="{ds}" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      f'<path class="draw" style="--d:{t_wind:.2f}s" pathLength="1" d="{wind}" fill="none" stroke="{LIME}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
      g("pop", t_wind, f'<circle cx="{pts[0][0]}" cy="{pts[0][1]}" r="5.5" fill="{LW}"/>'),
      txt(dx0, 196, "1, 2, 3 and on,", 13, MUT, anchor="start", cls="fade", d=t_wind),
      txt(dx0, 214, "down and up the grid", 13, MUT, anchor="start", cls="fade", d=t_wind),
      bold(dx0, 240, "40,000 calls wait", 15, CORAL, anchor="start", cls="fade", d=t_40k)]
FR, LIMIT_Y = 11, 122
labels = ["climb 1", "climb 2", "climb 3", "climb 4"] + ["⋮"] * (FR - 4)
for k in range(FR):
    y = 234 - k * 18
    over = y < LIMIT_Y
    fill, ink = (CORAL, INK) if over else (LW, G)
    t = t_wait + 0.35 * k if k < 4 else t_wind + (t_lim - t_wind) * (k - 3) / (FR - 3)
    td.append(g("up", t, f'<rect x="216" y="{y}" width="132" height="16" rx="3" fill="{fill}"/>' + txt(282, y + 12.5, labels[k], 13, ink, extra=' font-weight="600"')))
td.append(g("fade", t_lim, f'<line x1="206" y1="{LIMIT_Y}" x2="352" y2="{LIMIT_Y}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="6 4"/>'))
td.append(bold(202, LIMIT_Y + 5, "limit", 13, CORAL, anchor="end", cls="fade", d=t_lim))
td.append(g("pop", t_err, g("shake", t_err + 0.3, f'<rect x="92" y="258" width="176" height="32" rx="9" fill="{CORAL}"/>' + bold(180, 279, "RecursionError", 15, INK, code=True))))
figs["TooDeep"] = "\n".join(td)

# ============================================================ Card 17: high to low (main walk of the last rung)
C = card("Start from the biggest")
t_need, t_sort = at(C, "a cell only needs"), at(C, "so sort the cells")
tf = {T90: at(C, "both nineties"), C90: at(C, "both nineties") + 0.4, C80: at(C, "eighty reads"), C70: at(C, "seventy saves"), C50: at(C, "so does fifty", 2),
      C40: at(C, "forty saves"), C30: at(C, "next thirty", 1), C20: at(C, "twenty reads"), C10: at(C, "ten saves")}
ts = {T90: tf[T90] + 0.4, C90: tf[C90] + 0.4, C80: at(C, "saves two"), C70: at(C, "saves three"), C50: tf[C50] + 0.5, C40: at(C, "saves four"),
      C30: at(C, "saves five"), C20: at(C, "saves six"), C10: at(C, "saves four", nth=2)}
t_nobody = at(C, "nobody had")
hw = [base_grid(badge_room=True)]
for i, (p, rd, v) in enumerate(STEPS):
    nxt = tf[FILL[i + 1]] if i < 8 else t_nobody
    for q, _ in rd:
        hw.append(flash(hop(q, p, LIME), tf[p], max(nxt - 0.1, ts[p] + 0.3)))
    hw.append(lit(p, ts[p], badge_room=True))
    hw.append(badge(p, v, ts[p] + 0.05, r=13))
hw.append(g("out", t_nobody, g("fade", tf[T90] - 0.3, walk(ring(FILL[-1], LW), hops_for(FILL, [tf[p] - 0.15 for p in FILL[1:]])))))
hw.append(g("pop", t_nobody, ring(C20, LW, w=5)))
CWD, CPT, CX0, CYY = 33, 37, 14.5, 236
hw.append(txt(16, 230, "sorted, high to low", 13, MUT, anchor="start", cls="fade", d=t_sort))
for i, p in enumerate(FILL):
    x = CX0 + i * CPT
    hw.append(g("up", t_sort + 0.12 * i, f'<rect x="{x}" y="{CYY}" width="{CWD}" height="30" rx="6" fill="{LW}"/>' + bold(x + CWD / 2, CYY + 21, str(value(p)), 16, G, code=True)))
    hw.append(g("fade", ts[p], f'<rect x="{x}" y="{CYY}" width="{CWD}" height="30" rx="6" fill="{LIME}"/>' + bold(x + CWD / 2, CYY + 21, str(value(p)), 16, G, code=True)))
ptr = f'<path d="M{CX0 + 8 * CPT + CWD / 2} {CYY + 34} l-8 12 h16 Z" fill="{LW}"/>'
hw.append(g("fade", tf[T90] - 0.3, walk(ptr, [(tf[p] - 0.15, -CPT, 0) for p in FILL[1:]])))
hw.append(side_box(16, 192))
hw.append(txt(SIDE, 42, "this cell", 13, MUT, cls="fade", d=0.3))
hw.append(swap_text(SIDE, 86, [""] + [str(value(p)) for p in FILL], [0.2] + [tf[p] - 0.15 for p in FILL], fs=36, code=True))
hw.append(txt(SIDE, 122, "reads", 13, MUT, cls="fade", d=0.3))
hw.append(swap_text(SIDE, 146, [""] + [" and ".join(str(v) for _, v in rd) or "nothing" for _, rd, _ in STEPS], [0.2] + [tf[p] - 0.1 for p in FILL], fs=17, fill=LIME))
hw.append(txt(SIDE, 172, "saves", 13, MUT, cls="fade", d=0.3))
saves, save_t = [""], [0.2]
for p, _, v in STEPS:                                     # blank while the next cell is still reading
    saves += ["", str(v)]
    save_t += [tf[p] - 0.15, ts[p]]
hw.append(swap_text(SIDE, 198, saves, save_t, fs=20, fill=LW, code=True))
figs["HighToLow"] = "\n".join(hw)

# ============================================================ Card 18: the fill code
C = card("Sort once, then run")
b1, l1 = source_lines("high_to_low")
b2, l2 = source_lines("longest_path")
t_sort, t_each, t_read, t_add, t_topo = at(C, "sort the cells"), at(C, "for each cell"), at(C, "read its higher"), at(C, "add one"), at(C, "a topological order")
off = len(b1) + 1
hl = [line_of(b1, "cells.sort"), off + line_of(b2, "for cell in"), off + line_of(b2, "for n in"), off + line_of(b2, "ahead = max"), off + line_of(b2, "best[cell] = 1")]
figs["CodeFill"] = code_window(l1 + [(0, [])] + l2, y0=4, h=288, lh=16.6, hl=hl, hl_d=[t_sort, t_each, t_read, t_read, t_add])

# ============================================================ Card 19: the cost
C = card("Thousands of visits")
t_six, t_plain, t_loop, t_36, t_full, t_160, t_srt = (at(C, "on a six by six"), at(C, "the plain way"), at(C, "the loop works"), at(C, "thirty six cells"), at(C, "at full size"),
                                                  at(C, "a hundred and sixty"), at(C, "plus one sort"))
FULL = 328
w36 = FULL * 36 / SLOPE[6]
assert 3 <= w36 <= 4
cs = [bold(16, 28, "6 × 6, every step right or down goes up", 14, LW, anchor="start", cls="fade", d=t_six),
      txt(16, 60, "walk every climb", 13, MUT, anchor="start", cls="fade", d=t_plain),
      f'<rect class="grow" style="--d:{t_plain:.2f}s" x="16" y="68" width="{FULL}" height="26" rx="5" fill="{CORAL}"/>',
      bold(28, 86, f"{SLOPE[6]:,} visits", 15, INK, anchor="start", cls="fade", d=t_plain + 0.8),
      txt(16, 124, "high to low", 13, MUT, anchor="start", cls="fade", d=t_loop),
      f'<rect class="grow" style="--d:{t_loop:.2f}s" x="16" y="132" width="{w36:.2f}" height="26" rx="1.5" fill="{LIME}"/>',
      bold(28, 150, "36 cells, each worked out once", 15, LIME, anchor="start", cls="fade", d=t_36),
      g("up", t_full, f'<rect x="16" y="180" width="328" height="74" rx="12" fill="{P}"/>' + bold(180, 206, "200 × 200", 15, LW)),
      bold(180, 234, "40,000 × 4 = 160,000 checks", 17, LIME, cls="fade", d=t_160),
      caption("plus one sort of the 40,000 cells", t_srt, y=280, color=MUT, fs=14)]
figs["Cost"] = "\n".join(cs)

# ============================================================ Card 20: ties loop for ever
C = card("Bigger must mean")
t_eq, t_first, t_back, t_calls, t_err, t_strict = at(C, "lets equal numbers"), at(C, "then ninety steps", 2), at(C, "steps straight back"), at(C, "the calls bounce"), at(C, "recursion error"), at(C, "with strictly bigger")
body, lines = source_lines("higher")
wo = []
AX, BX_, CY_ = 16, 126, 14
for x in (AX, BX_):
    wo.append(f'<rect x="{x}" y="{CY_}" width="50" height="50" rx="9" fill="{LW}"/>' + bold(x + 25, CY_ + 32, "90", 19, G, code=True))
go, back = arrow(AX + 54, CY_ + 15, BX_ - 5, CY_ + 15, CORAL, 3, 8), arrow(BX_ - 5, CY_ + 36, AX + 54, CY_ + 36, CORAL, 3, 8)
wo += [g("fade", t_first, go), g("fade", t_back, back)]
bn = [t_first] + [t_back] + [t_calls + 0.3 * k for k in range(9)]
bn = sorted(bn)
rg = lambda x: f'<rect x="{x - 4}" y="{CY_ - 4}" width="58" height="58" rx="12" fill="none" stroke="{CORAL}" stroke-width="3.5"/>'
n = len(bn)
xs = [AX if k % 2 == 0 else BX_ for k in range(n + 1)]
wo.append(g("out", t_strict - 0.1, g("fade", t_eq, walk(rg(xs[-1]), [(bn[k], xs[k] - xs[k + 1], 0) for k in range(n)]))))
wo.append(txt(268, 26, "calls waiting", 13, MUT, cls="fade", d=t_first))
wo.append(swap_text(268, 56, [str(k) for k in range(1, n)] + ["no end"], [t_eq + 0.1] + bn[:n - 2] + [bn[n - 2]], fs=22, final_fill=CORAL))
wo.append(g("pop", t_err, g("shake", t_err + 0.3, f'<rect x="190" y="12" width="156" height="54" rx="10" fill="{CORAL}"/>' + bold(268, 45, "RecursionError", 15, INK, code=True))))
first = line_of(body, "for nr, nc in near")
tail_, tail_lines = body[first:], lines[first:]
i_if = line_of(tail_, "if grid[nr][nc] >")
win = code_window(tail_lines, y0=88, lh=18.5, hl=(i_if,), hl_d=[t_strict])
wo.append(win)
wo.append(txt(338, 108, "the end of higher(grid, cell)", 13, MUT, anchor="end", cls="fade", d=0.3))
wo.append(swap_text(180, 286, ["", "if the test were >=", "> and not >="], [0.1, t_eq, t_strict + 0.2], fs=16, fill=CORAL, final_fill=LIME, code=True))
figs["TiesLoop"] = "\n".join(wo)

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
    assert l.strip() and l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
