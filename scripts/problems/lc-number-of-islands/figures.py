"""Generate the lc-number-of-islands short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-number-of-islands/figures.py src/components/shorts/figures/lc-number-of-islands
Walk timings come from public/shorts/lc-number-of-islands/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (can_flood, count_islands, count_islands_recursive, count_islands_sweeps,  # noqa: E402
                      count_islands_wrap_bug, flood_order, queue_trace, scan_trace, snake, sweep_trace)

OUT = sys.argv[1]
SLUG = "lc-number-of-islands"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K = LIME

# ---------- the example and everything the figures claim about it ----------
GRID = [list(r) for r in ["110001", "010101", "011100", "000010", "100011"]]
ROWS, COLS = len(GRID), len(GRID[0])
assert count_islands(GRID) == count_islands_recursive(GRID) == count_islands_sweeps(GRID) == 4
ISLANDS, SKIPPED = scan_trace(GRID)
STARTS = [s for s, _ in ISLANDS]
ORDERS = [o for _, o in ISLANDS]
assert STARTS == [(0, 0), (0, 5), (3, 4), (4, 0)]
assert [len(o) for o in ORDERS] == [7, 2, 3, 1] and SKIPPED == 9
LAND = sum(row.count("1") for row in GRID)
assert LAND == 13 and ROWS * COLS == 30
STATES, CHANGES = sweep_trace(GRID)
assert len(CHANGES) == 3 and [len(c) for c in CHANGES] == [8, 1, 0]
FINAL_LABELS = sorted({v for row in STATES[-1] for v in row if v})
assert FINAL_LABELS == [1, 6, 23, 25]

PLUS = [list(r) for r in ["010", "111", "010"]]
PLUS_STEPS = queue_trace(PLUS, 0, 1)
PLUS_ORDER, _ = flood_order(PLUS, 0, 1)
assert PLUS_ORDER == [(0, 1), (1, 1), (2, 1), (1, 2), (1, 0)] and len(PLUS_STEPS) == 5

WRAP = [list(r) for r in ["0101", "0000", "0111"]]
assert count_islands(WRAP) == 3 and count_islands_wrap_bug(WRAP) == 2

SNAKE_300_LAND = 150 * 300 + 150
assert sum(row.count("1") for row in snake(300)) == SNAKE_300_LAND == 45_150
SWEEPS_300 = 22_427            # sweeps on the 300 by 300 snake, run in C (see the report); the formula for n = 1 mod 4 is tested
CHECKS_300 = SWEEPS_300 * 300 * 300
assert CHECKS_300 == 2_018_430_000
NEW_300 = 300 * 300 + 4 * 300 * 300
assert NEW_300 == 450_000

# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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


# grid geometry
S, PITCH = 36, 42


def pos(r, c, x0, y0, pitch=PITCH):
    return x0 + c * pitch, y0 + r * pitch


def ctr(r, c, x0, y0, s=S, pitch=PITCH):
    x, y = pos(r, c, x0, y0, pitch)
    return x + s / 2, y + s / 2


def grid_cells(x0, y0, grid=GRID, s=S, pitch=PITCH, digits=False, fs=15, only_rows=None):
    out = []
    for r, row in enumerate(grid):
        if only_rows is not None and r not in only_rows:
            continue
        for c, v in enumerate(row):
            x, y = pos(r, c, x0, y0, pitch)
            land = v == "1"
            out.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="6" fill="{LW if land else MID}"/>')
            if digits:
                out.append(f'<text x="{x + s / 2:g}" y="{y + s / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{G if land else MUT}">{v}</text>')
    return "\n".join(out)


def mark(r, c, label, x0, y0, s=S, pitch=PITCH, fill=LIME, ink=G, fs=15, cls="pop", d=0.0, code=False):
    x, y = pos(r, c, x0, y0, pitch)
    body = f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="6" fill="{fill}"/>'
    if label != "":
        k = ' class="code"' if code else ""
        body += f'<text{k} x="{x + s / 2:g}" y="{y + s / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(label))}</text>'
    return g(cls, d, body) if cls else body


def ring_rect(r, c, x0, y0, color=LW, s=S, pitch=PITCH, w=3):
    x, y = pos(r, c, x0, y0, pitch)
    return f'<rect x="{x - 4}" y="{y - 4}" width="{s + 8}" height="{s + 8}" rx="9" fill="none" stroke="{color}" stroke-width="{w}"/>'


def hops_for(cells, times, pitch=PITCH):
    """walk() hops that carry something drawn at cells[-1] through cells[0..-1]; times[k] is the arrival at cells[k+1]."""
    return [(times[k - 1], (cells[k - 1][1] - cells[k][1]) * pitch, (cells[k - 1][0] - cells[k][0]) * pitch) for k in range(1, len(cells))]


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
            out.append(f'<rect class="fade" style="--d:{t_hl:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        if not parts:
            continue
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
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
        if parts and (tok.isspace() or parts[-1][1] == col):
            parts[-1] = (parts[-1][0] + tok, col)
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
    return body, [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


figs = {}

# ============================================================ Cover
X0, Y0 = 57, 24
ISL_CELLS = {cell: k for k, o in enumerate(ORDERS) for cell in o}
cov = [grid_cells(X0, Y0, digits=True)]
for k, o in enumerate(ORDERS):
    body = "".join(mark(r, c, GRID[r][c], X0, Y0, cls="", code=True) for r, c in o)
    body += mark(*STARTS[k], k + 1, X0, Y0, cls="", fill=LIME, ink=G, fs=17)
    cov.append(g("pop", 0.3 + 0.5 * k, body))
cov.append(caption("4 islands", 2.6, y=270, fs=22))
figs["Cover"] = "\n".join(cov)

# ============================================================ Card 2: the map
C = card("Count the groups")
X, Y = 57, 40
t_zero, t_touch, t_form = at(C, "each zero"), at(C, "touch up"), at(C, "form one island")
t_13, t_four = at(C, "thirteen"), at(C, "four islands")
tm = [txt(180, 24, "1 is land, 0 is water", 13, MUT, cls="fade", d=0.2)]
for r in range(ROWS):
    tm.append(g("up", 0.3 + 0.1 * r, grid_cells(X, Y, digits=True, only_rows=[r])))
cx, cy = ctr(1, 1, X, Y)
arrows = (tri(cx, cy - 33, "up") + tri(cx, cy + 33, "down") + tri(cx - 33, cy, "left") + tri(cx + 33, cy, "right"))
tm.append(g("out", t_13, g("pop", t_touch, ring_rect(1, 1, X, Y, LW) + arrows)))
tm.append(g("fade", t_13, f'<rect x="96" y="256" width="168" height="26" rx="8" fill="{P}"/>'))
tm.append(bold(180, 274, "13 land cells", 15, LW, cls="fade", d=t_13))
dt = (end_of(C) - t_four) / 4 if end_of(C) > t_four else 0.5
for k, o in enumerate(ORDERS):
    body = "".join(mark(r, c, GRID[r][c], X, Y, cls="", code=True) for r, c in o)
    body += mark(*STARTS[k], k + 1, X, Y, cls="", fill=LIME, ink=G, fs=17)
    tm.append(g("pop", t_four + min(0.55, dt) * k, body))
tm.append(g("fade", t_four + 2.4, f'<rect x="96" y="256" width="168" height="26" rx="8" fill="{G}"/>'))
tm.append(bold(180, 275, "4 islands", 17, LIME, cls="fade", d=t_four + 2.5))
figs["TheMap"] = "\n".join(tm)

# ============================================================ Card 3: corners
C = card("Only four directions")
X, Y, s3, p3 = 80, 16, 30, 34
t_corner, t_lower = at(C, "a corner touch"), at(C, "the lower island")
t_small, t_none, t_lone = at(C, "small maps"), at(C, "no land at all"), at(C, "one lone cell")
big = "".join(mark(r, c, "", X, Y, s3, p3, cls="") for r, c in ORDERS[0])
(ax, ay), (bx_, by_) = ctr(2, 3, X, Y, s3, p3), ctr(3, 4, X, Y, s3, p3)
mid_x, mid_y = (ax + bx_) / 2, (ay + by_) / 2
co = [grid_cells(X, Y, s=s3, pitch=p3), g("fade", t_lower, big),
      g("pop", t_corner, ring_rect(3, 4, X, Y, CORAL, s3, p3)),
      f'<line class="draw" style="--d:{t_corner:.2f}s" pathLength="1" x1="{ax:g}" y1="{ay:g}" x2="{bx_:g}" y2="{by_:g}" stroke="{CORAL}" stroke-width="3" stroke-dasharray="4 3"/>',
      cross(mid_x, mid_y, 10, t_corner + 0.5),
      txt(180, 206, "touching at a corner is not joined", 13, CORAL, cls="fade", d=t_lower)]
mini_s, mini_p = 18, 21


def mini_grid(x0, y0, cells, d):
    out = "".join(f'<rect x="{x0 + c * mini_p}" y="{y0 + r * mini_p}" width="{mini_s}" height="{mini_s}" rx="4" fill="{LIME if (r, c) in cells else MID}"/>'
                  for r in range(3) for c in range(3))
    return g("up", d, out)


co.append(mini_grid(68, 222, set(), t_none))
co.append(mini_grid(232, 222, {(1, 1)}, t_lone))
co.append(bold(96, 292, "no land: 0 islands", 13, LW, cls="fade", d=t_none + 0.3))
co.append(bold(260, 292, "one cell: 1 island", 13, LW, cls="fade", d=t_lone + 0.3))
figs["Corners"] = "\n".join(co)

# ============================================================ Card 4: the rules
C = card("Up to three hundred")
t_cells, t_single, t_text, t_plan = at(C, "ninety thousand"), at(C, "a single island"), at(C, "each cell is the text"), at(C, "so the plan")
sq = (22, 46, 150)
snake_pts = [(30, 54), (166, 54), (166, 77), (30, 77), (30, 100), (166, 100), (166, 123), (30, 123), (30, 146), (166, 146), (166, 169), (30, 169), (30, 192), (166, 192)]
d_path = "M" + " L".join(f"{x} {y}" for x, y in snake_pts)
ru = [f'<rect class="fade" style="--d:0.2s" x="{sq[0]}" y="{sq[1]}" width="{sq[2]}" height="{sq[2]}" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      txt(sq[0] + sq[2] / 2, 36, "300 columns", 13, MUT, cls="fade", d=0.3),
      f'<text class="fade" style="--d:0.3s" transform="translate(14 {sq[1] + sq[2] / 2 + 36}) rotate(-90)" font-size="13" fill="{MUT}" text-anchor="middle" x="0" y="0">300 rows</text>',
      bold(272, 70, "90,000 cells", 20, LW, cls="fade", d=t_cells, code=True),
      txt(272, 92, "300 × 300, any can be land", 13, MUT, cls="fade", d=t_cells + 0.2),
      f'<path class="draw" style="--d:{t_single:.2f}s" pathLength="1" d="{d_path}" fill="none" stroke="{LIME}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>',
      txt(272, 124, "one island can wind", 13, LIME, cls="fade", d=t_single + 0.5),
      txt(272, 142, "through about half", 13, LIME, cls="fade", d=t_single + 0.5),
      g("pop", t_text, f'<rect x="208" y="160" width="46" height="34" rx="8" fill="{LW}"/>' + bold(231, 183, '"1"', 17, G, code=True)
        + f'<rect x="262" y="160" width="46" height="34" rx="8" fill="{MID}"/>' + bold(285, 183, '"0"', 17, MUT, code=True)),
      txt(272, 214, "text, not numbers", 13, MUT, cls="fade", d=t_text + 0.3),
      caption("Touch each cell only a few times.", t_plan, y=278)]
figs["Rules"] = "\n".join(ru)

# ============================================================ Card 5: the trail
C = card("How do two cells")
X, Y = 57, 30
t_take, t_far, t_trail, t_how = at(C, "take the top left"), at(C, "far apart"), at(C, "a trail of touching land"), at(C, "how can you follow")
path_cells = ORDERS[0]
pts = [ctr(r, c, X, Y) for r, c in path_cells]
d_trail = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)
tr = [grid_cells(X, Y), g("pop", t_take, ring_rect(0, 0, X, Y, LIME) + ring_rect(1, 3, X, Y, LIME)),
      f'<path class="draw" style="--d:{t_trail:.2f}s" pathLength="1" d="{d_trail}" fill="none" stroke="{LIME}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>']
tr += [f'<circle class="pop" style="--d:{t_trail + 0.15 * k:.2f}s" cx="{x:g}" cy="{y:g}" r="5.5" fill="{G}"/>' for k, (x, y) in enumerate(pts)]
tr.append(bold(X + 21, Y - 10, "here", 13, LIME, cls="fade", d=t_take))
tr.append(bold(ctr(1, 3, X, Y)[0] + 4, Y + 1 * PITCH - 10, "bent end", 13, LIME, cls="fade", d=t_take + 0.3))
tr.append(caption("How do you follow the trail?", t_how, y=276))
figs["Trail"] = "\n".join(tr)

# ============================================================ Card 6: count an island only once
C = card("How do you count")
X, Y = 57, 30
t_first, t_other, t_know = at(C, "meets the first cell"), at(C, "the other cells"), at(C, "what must the scan know")
ring_path = [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2)]
arr_t = [t_other + 0.9 * k for k in range(1, 5)]
hops = hops_for(ring_path, arr_t)
rg_inner = ring_rect(2, 2, X, Y, LW) + g("pop", t_other, bold(X + 2 * PITCH + 18, Y + 2 * PITCH - 12, "?", 17, LIME))
co6 = [grid_cells(X, Y),
       g("pop", t_first, ring_rect(0, 0, X, Y, LIME)),
       mark(0, 0, "1", X, Y, fill=LIME, ink=G, fs=17, cls="fade", d=t_first + 0.3),
       g("fade", t_other, walk(rg_inner, hops)),
       txt(180, 20, "islands counted", 13, MUT, cls="fade", d=t_first),
       swap_text(180 + 62, 20, ["0", "1"], [t_first, t_first + 0.35], fs=16, final_fill=LIME),
       caption("Counted already?", t_know, y=276)]
figs["CountOnce"] = "\n".join(co6)

# ============================================================ Card 8: the obvious way, sweeping numbers
C = card("Number every cell")
X, Y = 16, 22
X = 57
t_give, t_s1, t_s2, t_s3 = at(C, "give every land cell"), at(C, "sweep the grid"), at(C, "sweep again"), at(C, "nothing changes")
t_four = at(C, "four different numbers")
sw = [grid_cells(X, Y)]
# per-cell label history
change_t = {}
order1 = CHANGES[0]
span1 = max(0.6, t_s2 - 0.7 - (t_s1 + 0.9))
for i, cell in enumerate(order1):
    change_t[(0, cell)] = t_s1 + 0.9 + span1 * i / max(1, len(order1) - 1)
change_t[(1, CHANGES[1][0])] = t_s2 + 0.9
for r in range(ROWS):
    for c in range(COLS):
        if GRID[r][c] != "1":
            continue
        vals, times = [str(STATES[0][r][c])], [t_give + 0.04 * (r * COLS + c)]
        for sweep in (0, 1):
            if STATES[sweep + 1][r][c] != STATES[sweep][r][c]:
                vals.append(str(STATES[sweep + 1][r][c]))
                times.append(change_t[(sweep, (r, c))])
                sw.append(flash(mark(r, c, "", X, Y, cls="", fill=LIME), change_t[(sweep, (r, c))] - 0.05, change_t[(sweep, (r, c))] + 0.55))
        cx, cy = ctr(r, c, X, Y)
        sw.append(swap_text(cx, cy + 5, vals, times, fs=15, fill=G, code=True))
for k, lab in enumerate(FINAL_LABELS):
    r, c = next((r, c) for r in range(ROWS) for c in range(COLS) if STATES[-1][r][c] == lab)
    sw.append(g("pop", t_four + 0.25 * k, ring_rect(r, c, X, Y, LIME)))
sw.append(status_panel(240, ["", "each land cell has its own number", "sweep 1: 8 numbers change", "sweep 2: 1 number changes", "sweep 3: nothing changes",
                             "4 different numbers: 1, 6, 23, 25"],
                       [0.2, t_give, t_s1, t_s2, t_s3 + 0.2, t_four], h=44, fs=14))
figs["Sweeps"] = "\n".join(sw)

# ============================================================ Card 9: the sweeps cost
C = card("Numbers creep")
t_here, t_moves, t_settled, t_wind = at(C, "here it took three"), at(C, "a number moves only"), at(C, "settled cells"), at(C, "a winding island")
t_22, t_2b = at(C, "twenty two thousand"), at(C, "two billion")
n9, s9, p9 = 9, 14, 16
SN = snake(n9)
sx0, sy0 = 14, 40
sc = [txt(16, 24, "a winding island", 13, MUT, anchor="start", cls="fade", d=0.2)]
for r in range(n9):
    for c in range(n9):
        if SN[r][c] == "1":
            sc.append(f'<rect x="{sx0 + c * p9}" y="{sy0 + r * p9}" width="{s9}" height="{s9}" rx="3" fill="{LW}"/>')
corner_cells = [(0, 0), (0, 8), (2, 8), (2, 0), (4, 0), (4, 8), (6, 8), (6, 0), (8, 0), (8, 8)]
cpts = [(sx0 + c * p9 + s9 / 2, sy0 + r * p9 + s9 / 2) for r, c in corner_cells]
hop_t = [t_moves + 0.45 * k for k in range(1, len(cpts))]
mk = f'<circle cx="{cpts[-1][0]:g}" cy="{cpts[-1][1]:g}" r="7" fill="{LIME}"/>'
hp = [(hop_t[k - 1], cpts[k - 1][0] - cpts[k][0], cpts[k - 1][1] - cpts[k][1]) for k in range(1, len(cpts))]
sc.append(g("fade", t_moves - 0.2, walk(mk, hp)))
sc.append(txt(sx0 + 70, sy0 + 9 * p9 + 18, "one step per sweep", 13, LIME, cls="fade", d=t_moves + 0.2))
lx = 176
sc += [txt(lx, 56, "this map", 13, MUT, anchor="start", cls="fade", d=t_here),
       bold(lx, 78, "3 sweeps × 30 cells", 15, LW, anchor="start", cls="fade", d=t_here + 0.2, code=True),
       bold(lx, 98, "= 90 checks", 15, LIME, anchor="start", cls="fade", d=t_here + 0.6, code=True),
       txt(lx, 140, "300 × 300 winding island", 13, MUT, anchor="start", cls="fade", d=t_wind),
       bold(lx, 162, f"{SWEEPS_300:,} sweeps", 15, LW, anchor="start", cls="fade", d=t_22, code=True),
       bold(lx, 182, "× 90,000 cells", 15, LW, anchor="start", cls="fade", d=t_22 + 0.3, code=True),
       bold(lx, 206, f"= {CHECKS_300:,}", 15, CORAL, anchor="start", cls="fade", d=t_2b, code=True),
       bold(lx, 226, "checks", 15, CORAL, anchor="start", cls="fade", d=t_2b + 0.2, code=True),
       caption("Settled cells get checked again.", t_settled, y=280)]
figs["SweepCost"] = "\n".join(sc)

# ============================================================ Card 10: the key idea
C = card("Flood the island once")
X, Y = 16, 22
t_pat, t_from, t_rem = at(C, "this is the island pattern"), at(C, "from one land cell"), at(C, "remember each cell")
t_scan, t_only, t_cnt = at(C, "scan the grid"), at(C, "flood only from unseen land"), at(C, "count the floods")
ki = [grid_cells(X, Y)]
A, B = ORDERS[0], ORDERS[1]
ki.append(g("pop", t_from, ring_rect(0, 0, X, Y, LW)))
fa = t_from + 0.5
for j, (r, c) in enumerate(A):
    ki.append(mark(r, c, "", X, Y, d=fa + 0.22 * j))
ki[1] = g("out", t_scan, ki[1])
scan_cells = [(0, 0), (0, 1), (0, 5)]
scan_t = [t_scan + 0.3, max(t_only, t_scan + 1.0)]
ring2 = walk(ring_rect(0, 5, X, Y, LW), hops_for(scan_cells, scan_t))
ki.append(g("fade", t_scan, ring2))
fb = t_only + 0.6
for j, (r, c) in enumerate(B):
    ki.append(mark(r, c, "", X, Y, d=fb + 0.25 * j))
# counter panel
ki.append(f'<g class="fade" style="--d:0.2s"><rect x="288" y="22" width="64" height="100" rx="12" fill="{P}"/><text x="320" y="46" text-anchor="middle" font-size="13" fill="{MUT}">floods</text></g>')
ki.append(swap_text(320, 100, ["0", "1", "2"], [0.2, fa, fb], fs=38, fill=LW, final_fill=LIME, code=True))
ki.append(g("fade", t_rem, f'<rect x="292" y="140" width="22" height="22" rx="5" fill="{LIME}"/>' + txt(322, 156, "seen", 13, LIME, anchor="start")))
ki.append(status_panel(240, ["", "flood from one land cell", "reached cells are remembered as seen", "the scan skips seen land",
                             "unseen land: flood again", "islands = number of floods"],
                       [0.2, t_from, t_rem, t_scan, t_only, t_cnt], fs=14))
figs["KeyIdea"] = "\n".join(c for c in ki if c)

# ============================================================ Card 11: why one flood is one island
C = card("One flood covers")
X, Y = 57, 18
t_keeps, t_water, t_corner, t_each = at(C, "a flood keeps going"), at(C, "it stops at water"), at(C, "it also stops at a corner touch"), at(C, "so each flood covers")
wo = [grid_cells(X, Y)]
for j, (r, c) in enumerate(A):
    wo.append(mark(r, c, "", X, Y, d=t_keeps + 0.5 + 0.28 * j))
water_x = [(1, 0), (0, 2), (1, 2), (3, 1), (3, 2), (2, 4), (1, 4), (0, 3)]
for j, (r, c) in enumerate(water_x):
    cx, cy = ctr(r, c, X, Y)
    wo.append(cross(cx, cy, 10, t_water + 0.12 * j))
(ax, ay), (bx_, by_) = ctr(2, 3, X, Y), ctr(3, 4, X, Y)
wo.append(g("pop", t_corner, ring_rect(3, 4, X, Y, CORAL)))
wo.append(f'<line class="draw" style="--d:{t_corner:.2f}s" pathLength="1" x1="{ax:g}" y1="{ay:g}" x2="{bx_:g}" y2="{by_:g}" stroke="{CORAL}" stroke-width="3" stroke-dasharray="4 3"/>')
wo.append(cross((ax + bx_) / 2, (ay + by_) / 2, 10, t_corner + 0.4))
wo.append(txt(180, 252, "stops at water and at corners", 13, MUT, cls="fade", d=t_water))
wo.append(caption("One flood, one island.", t_each, y=282))
figs["WhyOne"] = "\n".join(wo)

# ============================================================ Card 12: the walk
C = card("Scan, flood, count")
X, Y = 16, 22
t_scan, t_flood1, t_one, t_seven = at(C, "scan in reading order"), at(C, "so flood it"), at(C, "island one"), at(C, "with seven cells")
t_skip, t_new2, t_two = at(C, "the scan skips"), at(C, "the top right is new"), at(C, "island two")
t_next3, t_last, t_four, t_all = at(C, "next comes island three"), at(C, "last the lone cell"), at(C, "island four"), at(C, "all thirteen")
MSTEP = 0.2
t_arr = [None, t_new2 + 0.2, t_next3 + 0.1, t_last + 0.1]
t_fl = [t_flood1, t_arr[1] + 0.5, t_arr[2] + 0.5, t_arr[3] + 0.5]
t_cnt = [max(t_one - 0.5, t_fl[k]) + 0.0 for k in range(4)]
t_cnt[1], t_cnt[2], t_cnt[3] = max(t_two - 0.3, t_fl[1] + 0.3), max(at(C, "island three") - 0.2, t_fl[2] + 0.3), max(t_four - 0.2, t_fl[3] + 0.3)
wk = [grid_cells(X, Y)]
wk.append(g("fade", t_scan, f'<path d="M{X + 6} {Y - 10} H{X + 6 * PITCH - 14}" stroke="{MUT}" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<path d="M{X + 6 * PITCH - 20} {Y - 15} l6 5 l-6 5" stroke="{MUT}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'))
cum = 0
seen_vals, seen_t = ["0"], [0.2]
for k, o in enumerate(ORDERS):
    for j, (r, c) in enumerate(o):
        wk.append(mark(r, c, k + 1, X, Y, d=t_fl[k] + MSTEP * j, fs=16))
    cum += len(o)
    seen_vals.append(str(cum))
    seen_t.append(t_fl[k] + MSTEP * (len(o) - 1) + 0.1)
ring_cells = [STARTS[0], (0, 1)] + STARTS[1:]
hops = hops_for(ring_cells, [t_skip + 0.2] + t_arr[1:])
wk.append(g("out", t_all, g("fade", t_scan, walk(ring_rect(*STARTS[-1], X, Y, LW), hops))))
wk.append(f'<g class="fade" style="--d:0.2s"><rect x="288" y="22" width="64" height="92" rx="12" fill="{P}"/><text x="320" y="44" text-anchor="middle" font-size="13" fill="{MUT}">islands</text></g>')
wk.append(swap_text(320, 98, ["0", "1", "2", "3", "4"], [0.2] + t_cnt, fs=36, fill=LW, final_fill=LIME, code=True))
wk.append(f'<g class="fade" style="--d:0.2s"><rect x="288" y="122" width="64" height="92" rx="12" fill="{P}"/><text x="320" y="144" text-anchor="middle" font-size="13" fill="{MUT}">seen</text></g>')
wk.append(swap_text(320, 196, seen_vals, seen_t, fs=30, fill=LW, final_fill=LIME, code=True))
wk.append(txt(320, 232, "of 13 land", 13, MUT, cls="fade", d=t_all))
panel_t = [0.2, t_scan, t_flood1, t_skip, t_new2 + 0.5, t_next3 + 0.5, t_all]
wk.append(status_panel(244, ["", "scan in reading order", "island 1: flood 7 cells", "seen cells are skipped", "unseen land: island 2",
                             "islands 3 and 4", "13 of 13 land cells seen"][:len(panel_t)], panel_t, fs=14))
figs["Walk"] = "\n".join(wk)

# ============================================================ Card 13: too deep
C = card("Recursive calls")
t_once, t_pile, t_45, t_lim, t_err = at(C, "each cell is reached once"), at(C, "the calls pile up"), at(C, "forty five thousand"), at(C, "pythons default limit"), at(C, "recursion error")
sx0, sy0, n9 = 14, 44, 9
SN = snake(n9)
td = [bold(16, 28, "each cell is reached once: small work ✓", 13, LIME, anchor="start", cls="fade", d=t_once)]
for r in range(n9):
    for c in range(n9):
        if SN[r][c] == "1":
            td.append(f'<rect x="{sx0 + c * p9}" y="{sy0 + r * p9}" width="{s9}" height="{s9}" rx="3" fill="{LW}"/>')
td.append(txt(16, sy0 + 9 * p9 + 20, "one island winds", 13, MUT, anchor="start", cls="fade", d=t_pile))
td.append(txt(16, sy0 + 9 * p9 + 38, "through all of it", 13, MUT, anchor="start", cls="fade", d=t_pile))
FR = 11
LIMIT_Y = 120
labels = ["flood(0, 0)", "flood(0, 1)", "flood(0, 2)", "flood(0, 3)"] + ["⋮"] * (FR - 4)
for k in range(FR):
    y = 250 - 16 - k * 18
    over = y < LIMIT_Y
    fill, ink = (CORAL, INK) if over else (LW, G)
    t = t_pile + (t_45 - t_pile) * k / FR
    body = f'<rect x="196" y="{y}" width="148" height="16" rx="3" fill="{fill}"/>' + txt(270, y + 12.5, labels[k], 12 if labels[k] != "⋮" else 13, ink, extra=' font-weight="600" class="code"')
    td.append(g("up", t, body))
td.append(g("fade", t_lim, f'<line x1="186" y1="{LIMIT_Y}" x2="352" y2="{LIMIT_Y}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="6 4"/>'))
td.append(bold(184, LIMIT_Y + 5, "limit", 13, CORAL, anchor="end", cls="fade", d=t_lim))
td.append(bold(16, 262, "45,150 cells", 14, LW, anchor="start", cls="fade", d=t_45, code=True))
td.append(bold(16, 282, "= 45,150 calls deep", 14, CORAL, anchor="start", cls="fade", d=t_45 + 0.4, code=True))
td.append(g("pop", t_err, g("shake", t_err + 0.3, f'<rect x="200" y="258" width="144" height="30" rx="9" fill="{CORAL}"/>' + bold(272, 278, "RecursionError", 14, INK, code=True))))
figs["TooDeep"] = "\n".join(c for c in td if c)

# ============================================================ Card 14: the queue
C = card("A queue keeps")
t_here, t_put, t_take, t_add, t_empty, t_nopile = (at(C, "here is a plus shaped island"), at(C, "put the first cell"), at(C, "take the cell at the front"),
                                                   at(C, "add each unseen"), at(C, "when the queue is empty"), at(C, "nothing piles up"))
X, Y, s14, p14 = 30, 30, 40, 46
slot_x0, slot_y, slot_w, slot_p = 64, 206, 40, 48
order = PLUS_ORDER
num = {cell: i + 1 for i, cell in enumerate(order)}
# which step adds each cell, and the times
t_take_k = [t_take + 0.1]
for k in range(1, 5):
    t_take_k.append(t_take_k[0] + (t_empty - 0.4 - t_take_k[0]) * k / 4.0 if t_empty - 0.4 > t_take_k[0] else t_take_k[0] + 0.9 * k)
add_t = {0: t_put + 0.3}
for step, (cell, added, qafter) in enumerate(PLUS_STEPS):
    for j, a in enumerate(added):
        add_t[num[a] - 1] = t_take_k[step] + 0.5 + 0.2 * j
assert sorted(add_t) == [0, 1, 2, 3, 4]
qu = [txt(180, 20, "a plus shaped island", 13, MUT, cls="fade", d=t_here)]
qu.append(grid_cells(X, Y, PLUS, s14, p14))
qu.append(txt(262, 64, "number: when a cell", 13, MUT, anchor="middle", cls="fade", d=t_put))
qu.append(txt(262, 82, "joined the queue", 13, MUT, anchor="middle", cls="fade", d=t_put))
qu.append(txt(262, 112, "lime: seen", 13, LIME, anchor="middle", cls="fade", d=t_put))
for i, cell in enumerate(order):
    qu.append(mark(*cell, i + 1, X, Y, s14, p14, fill=LIME, ink=G, fs=16, d=add_t[i]))
qu.append(bold(slot_x0, 196, "front", 13, LIME, anchor="start", cls="fade", d=t_put))
qu.append(bold(slot_x0 + 4 * slot_p + slot_w, 196, "back", 13, LIME, anchor="end", cls="fade", d=t_put))
for i in range(5):
    x = slot_x0 + i * slot_p
    qu.append(f'<rect x="{x}" y="{slot_y}" width="{slot_w}" height="32" rx="7" fill="{P}" stroke="{MID}" stroke-width="1.5"/>')
    chip = f'<rect x="{x}" y="{slot_y}" width="{slot_w}" height="32" rx="7" fill="{LW}"/>' + bold(x + slot_w / 2, slot_y + 22, str(i + 1), 16, G, code=True)
    ghost = f'<rect x="{x}" y="{slot_y}" width="{slot_w}" height="32" rx="7" fill="{MID}"/>' + bold(x + slot_w / 2, slot_y + 22, str(i + 1), 16, MUT, code=True)
    tk = t_take_k[i]
    qu.append(g("out", tk, g("pop", add_t[i], chip)))
    qu.append(g("fade", tk, ghost))
# rings: one on the grid, one on the queue slot
gr_hops = hops_for(order, t_take_k[1:], p14)
qu.append(g("fade", t_take_k[0] - 0.1, walk(ring_rect(*order[-1], X, Y, LIME, s14, p14), gr_hops)))
slot_ring = f'<rect x="{slot_x0 + 4 * slot_p - 4}" y="{slot_y - 4}" width="{slot_w + 8}" height="40" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>'
qu.append(g("fade", t_take_k[0] - 0.1, walk(slot_ring, [(t_take_k[k], -slot_p, 0) for k in range(1, 5)])))
qu.append(caption("Empty queue: the island is covered.", t_empty + 0.2, y=280))
figs["Queue"] = "\n".join(c for c in qu if c)

# ============================================================ Cards 15 and 16: the code
body, lines_flood = source_lines("flood")
dirs_line = "DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))"
assert dirs_line in SRC
CODE_SHOWN.append(dirs_line)
C = card("The flood takes from")
t_mark1, t_while, t_chk, t_marked = at(C, "mark the first cell"), at(C, "while the queue has cells"), at(C, "check the four directions"), at(C, "marked seen and added")
code_flood_lines = [(0, colour_line(dirs_line)), (0, [])] + lines_flood
# lines: 0 DIRS, 1 blank, 2 def, 3 seen.add, 4 queue=, 5 while, 6 popleft, 7 for, 8 nr nc, 9 if can_flood, 10 seen.add, 11 append
assert body[1].strip() == "seen.add((r, c))" and body[-1].strip() == "queue.append((nr, nc))" and len(code_flood_lines) == 12
figs["CodeFlood"] = code_window(code_flood_lines, y0=10, lh=19, hl=(3, 4, 9, 10, 11), hl_d=[t_mark1 + 0.3, t_mark1 + 0.3, t_marked, t_marked, t_marked])

body, lines_count = source_lines("count_islands")
C = card("The scan adds one")
t_loop, t_if, t_add1, t_fl = at(C, "loop over every row"), at(C, "if the cell can be flooded"), at(C, "add one to the count"), at(C, "flood from it")
idx_if = next(i for i, l in enumerate(body) if "can_flood" in l)
idx_cnt = next(i for i, l in enumerate(body) if "count += 1" in l)
idx_fl = next(i for i, l in enumerate(body) if "flood(grid" in l)
figs["CodeCount"] = (code_window(lines_count, y0=16, lh=22, hl=(idx_if, idx_cnt, idx_fl), hl_d=[t_if, t_add1, t_fl])
                     + "\n" + caption("One flood, one island.", t_fl + 1.0, y=282, color=MUT))

# ============================================================ Card 17: the cost
C = card("From billions")
t_sw, t_scan17, t_each, t_450 = at(C, "the sweeps need"), at(C, "the scan visits"), at(C, "each land cell joins"), at(C, "four hundred and fifty thousand")


def bar_w(v):
    return max(3, round(328 * v / CHECKS_300))


co17 = [txt(180, 26, "a 300 × 300 map, worst case", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
        txt(16, 62, "sweeping numbers", 13, MUT, anchor="start", cls="fade", d=t_sw),
        f'<rect class="grow" style="--d:{t_sw + 0.1:.2f}s" x="16" y="70" width="328" height="24" rx="5" fill="{CORAL}"/>',
        txt(344, 114, f"{CHECKS_300:,} checks", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_sw + 0.9),
        txt(16, 150, "scan and flood", 13, MUT, anchor="start", cls="fade", d=t_scan17),
        f'<rect class="grow" style="--d:{t_scan17 + 0.1:.2f}s" x="16" y="158" width="{bar_w(NEW_300)}" height="24" rx="1.5" fill="{LIME}"/>',
        txt(30, 176, f"{NEW_300:,} steps at most", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_each + 0.3),
        txt(16, 212, "scan: 90,000 cells, once", 13, MUT, anchor="start", cls="fade", d=t_scan17 + 0.3),
        txt(16, 232, "flood: 90,000 × 4 neighbour checks", 13, MUT, anchor="start", cls="fade", d=t_each),
        txt(16, 252, f"about {round(CHECKS_300 / NEW_300):,} times fewer", 13, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_450),
        caption("The tiny bar is drawn at least 3 px wide.", t_450 + 1.0, y=282, color=MUT, fs=13)]
figs["Cost"] = "\n".join(co17)

# ============================================================ Card 18: watch out
C = card("Check both ends")
t_minus, t_only, t_leak, t_ans = at(C, "minus one"), at(C, "with only the bottom edge checked"), at(C, "leaks round"), at(C, "answers two")
X, Y, s18, p18 = 24, 28, 28, 32
wo = [grid_cells(X, Y, WRAP, s18, p18)]
cx, cy = ctr(0, 1, X, Y, s18, p18)
bx_, by_ = ctr(2, 1, X, Y, s18, p18)
wo.append(g("pop", t_minus - 0.3, ring_rect(0, 1, X, Y, LW, s18, p18)))
wo.append(f'<path class="draw" style="--d:{t_minus:.2f}s" pathLength="1" d="M{cx:g} {Y - 4} V{Y - 14}" stroke="{CORAL}" stroke-width="3" fill="none" stroke-linecap="round"/>')
wo.append(g("fade", t_minus + 0.6, arrow(bx_, Y + 3 * p18 + 18, bx_, Y + 2 * p18 + s18 + 3, CORAL, 3, 6)))
wo.append(bold(cx + 14, Y - 6, "row -1", 13, CORAL, anchor="start", cls="fade", d=t_minus + 0.2, code=True))
wo.append(bold(bx_ + 10, Y + 3 * p18 + 18, "= last row", 13, CORAL, anchor="start", cls="fade", d=t_minus + 0.7, code=True))
leak = [(2, 1), (2, 2), (2, 3), (0, 3)]
for j, (r, c) in enumerate(leak):
    wo.append(g("pop", t_leak + 0.3 * j, f'<rect x="{pos(r, c, X, Y, p18)[0]}" y="{pos(r, c, X, Y, p18)[1]}" width="{s18}" height="{s18}" rx="5" fill="{CORAL}"/>'))
wo.append(mark(0, 1, "", X, Y, s18, p18, fill=LIME, cls="pop", d=t_only))
wo.append(txt(222, 56, "true answer", 13, MUT, anchor="start", cls="fade", d=t_ans))
wo.append(bold(334, 60, "3", 22, LIME, anchor="end", cls="fade", d=t_ans, code=True))
wo.append(txt(222, 92, "bug answer", 13, MUT, anchor="start", cls="fade", d=t_ans + 0.3))
wo.append(bold(334, 96, "2", 22, CORAL, anchor="end", cls="fade", d=t_ans + 0.3, code=True))
body, lines_can = source_lines("can_flood")
figs["WatchOut"] = "\n".join(wo) + "\n" + code_window(lines_can[:5], y0=150, lh=20, h=5 * 20 + 36, fs=13, hl=(1, 3), hl_d=[t_only, t_only])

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
