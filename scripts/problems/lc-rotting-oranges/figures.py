"""Generate the lc-rotting-oranges short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-rotting-oranges/figures.py src/components/shorts/figures/lc-rotting-oranges
Walk timings come from public/shorts/lc-rotting-oranges/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (DIRS, extra_minute_bug, in_place_bug, line_cost, minute_by_minute,  # noqa: E402
                      oranges_rotting, reread_cost, rot_minutes, setup, snake, walk_trace)

OUT = sys.argv[1]
SLUG = "lc-rotting-oranges"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the examples and everything the figures claim about them ----------
GRID = [[2, 1, 1, 1, 0, 1],
        [1, 0, 0, 1, 1, 1],
        [1, 1, 0, 1, 0, 1],
        [0, 1, 1, 1, 1, 2]]
ROWS, COLS = len(GRID), len(GRID[0])
CUT_OFF = [[2, 1, 0], [1, 1, 0], [0, 0, 1]]
ROW = [[2, 1, 1, 1, 1]]
assert oranges_rotting(GRID) == minute_by_minute(GRID) == 4
assert oranges_rotting(CUT_OFF) == -1 and oranges_rotting(ROW) == 4 and in_place_bug(ROW) == 1
assert extra_minute_bug(GRID) == 5
STEPS = walk_trace(GRID)
MINUTE = rot_minutes(GRID)
SOURCES = list(setup(GRID)[0])
ADDED = [s[1] for s in STEPS]
FRESH_LEFT = [s[3] for s in STEPS]
assert SOURCES == [(0, 0), (3, 5)] and setup(GRID)[1] == 16
assert [len(a) for a in ADDED] == [4, 4, 6, 2] and FRESH_LEFT == [12, 8, 2, 0]
assert MINUTE[(0, 2)] == 2 and MINUTE[(3, 1)] == MINUTE[(1, 3)] == 4
PATH_A = [(0, 0), (0, 1), (0, 2)]
PATH_B = [(3, 5), (2, 5), (1, 5), (1, 4), (1, 3), (0, 3), (0, 2)]
assert len(PATH_A) - 1 == 2 and len(PATH_B) - 1 == 6
for path in (PATH_A, PATH_B):
    for (r1, c1), (r2, c2) in zip(path, path[1:]):
        assert abs(r1 - r2) + abs(c1 - c2) == 1 and GRID[r2][c2] in (1, 2)
SN = snake(10)
PASSES, READS, CHECKED = reread_cost(SN)
NEW_COST = line_cost(SN)
assert sum(v != 0 for row in SN for v in row) == 55 and oranges_rotting(SN) == 54
assert PASSES == 55 and READS == 5500 and CHECKED[(0, 0)] == 55 and NEW_COST == 316
# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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


# ---------- the crate ----------
S, PITCH, RAD = 40, 44, 15
MX = 50      # grid left edge when centred
WX = 24      # grid left edge when a counter panel sits on the right


def ctr(r, c, x0, y0, s=S, pitch=PITCH):
    return x0 + c * pitch + s / 2, y0 + r * pitch + s / 2


def floor(r, c, x0, y0, v=1, s=S, pitch=PITCH):
    x, y = x0 + c * pitch, y0 + r * pitch
    if v:
        return f'<rect x="{x:g}" y="{y:g}" width="{s}" height="{s}" rx="7" fill="{MID}"/>'
    return f'<rect x="{x:g}" y="{y:g}" width="{s}" height="{s}" rx="7" fill="{P}" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 4"/>'


def fresh(cx, cy, rad=RAD):
    k = rad / 15
    return (f'<circle cx="{cx:g}" cy="{cy:g}" r="{rad:g}" fill="{LIME}"/>'
            f'<path d="M{cx:g} {cy - rad + 1:g} q{5 * k:g} {-8 * k:g} {11 * k:g} {-4 * k:g} q{-4 * k:g} {7 * k:g} {-11 * k:g} {4 * k:g} Z" fill="{LW}"/>')


def rotten(cx, cy, rad=RAD, stamped=False):
    k = rad / 15
    # a stamped orange keeps its spots along the top, so none reads as a decimal point beside the number
    spots = ((-8, -8, 2), (8, -8, 2)) if stamped else ((-8, -6, 2.6), (9, 4, 3), (-4, 10, 2))
    dots = "".join(f'<circle cx="{cx + dx * k:g}" cy="{cy + dy * k:g}" r="{r * k:g}" fill="{INK}"/>' for dx, dy, r in spots)
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{rad:g}" fill="{CORAL}"/>' + dots


def num(cx, cy, v, ink, d=None, fs=16, cls="fade"):
    return bold(cx, cy + fs * 0.36, str(v), fs, ink, cls=cls if d is not None else "", d=d, code=True)


def crate(x0, y0, grid=GRID, s=S, pitch=PITCH, rad=RAD, only_rows=None):
    """The crate as it starts."""
    out = []
    for r, row in enumerate(grid):
        if only_rows is not None and r not in only_rows:
            continue
        for c, v in enumerate(row):
            out.append(floor(r, c, x0, y0, v, s, pitch))
            cx, cy = ctr(r, c, x0, y0, s, pitch)
            if v == 1:
                out.append(fresh(cx, cy, rad))
            elif v == 2:
                out.append(rotten(cx, cy, rad))
    return "\n".join(out)


def turns(cell, x0, y0, d, label=None, s=S, pitch=PITCH, rad=RAD, cls="pop"):
    """A fresh orange turning rotten at time d, optionally stamped with its minute."""
    cx, cy = ctr(*cell, x0, y0, s, pitch)
    body = rotten(cx, cy, rad, stamped=label is not None)
    if label is not None:
        body += num(cx, cy, label, INK)
    return g(cls, d, body) if cls else body


def ring(r, c, x0, y0, color=LW, s=S, pitch=PITCH, w=3, dash=""):
    x, y = x0 + c * pitch, y0 + r * pitch
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x - 2:g}" y="{y - 2:g}" width="{s + 4}" height="{s + 4}" rx="9" fill="none" stroke="{color}" stroke-width="{w}"{da}/>'


def coords(x0, y0, rows=ROWS, cols=COLS, d=0.2):
    out = "".join(txt(x0 + c * PITCH + S / 2, y0 - 6, str(c), 12, MUT, extra=' class="code"') for c in range(cols))
    out += "".join(txt(x0 - 11, y0 + r * PITCH + S / 2 + 4, str(r), 12, MUT, extra=' class="code"') for r in range(rows))
    return g("fade", d, out)


def counter(y, label, values, times, fs=34, h=84, final_fill=LIME):
    return (f'<g class="fade" style="--d:0.2s"><rect x="292" y="{y}" width="62" height="{h}" rx="12" fill="{P}"/>'
            f'<text x="323" y="{y + 22}" text-anchor="middle" font-size="13" fill="{MUT}">{label}</text></g>'
            + swap_text(323, y + h - 18, values, times, fs=fs, fill=LW, final_fill=final_fill, code=True))


def hops_xy(points, times):
    """walk() hops carrying something drawn at points[-1] through points; times[k] is the arrival at points[k+1]."""
    return [(times[k - 1], points[k - 1][0] - points[k][0], points[k - 1][1] - points[k][1]) for k in range(1, len(points))]


def cursor(x0, y0, cells, times, color=LW):
    """A ring that visits cells[0..-1]; times[k] is when it arrives at cells[k+1]."""
    pts = [(x0 + c * PITCH, y0 + r * PITCH) for r, c in cells]
    return walk(ring(*cells[-1], x0, y0, color), hops_xy(pts, times))


figs = {}
ALL = [(r, c) for r in range(ROWS) for c in range(COLS)]

# ============================================================ Cover
Y = 24
cov = [crate(MX, Y)]
for (r, c), m in MINUTE.items():
    if m:
        cx, cy = ctr(r, c, MX, Y)
        cov.append(g("pop", 0.4 + 0.45 * (m - 1), f'<circle cx="{cx:g}" cy="{cy:g}" r="9.5" fill="{G}"/>' + num(cx, cy, m, LW, fs=13)))
cov.append(caption("4 minutes", 2.3, y=242, fs=24))
cov.append(txt(180, 272, "number: the minute it rots", 13, MUT, cls="fade", d=2.4))
figs["Cover"] = "\n".join(cov)

# ============================================================ Card: rot spreads one step each minute
C = card("Rot spreads one step")
Y = 48
t_each, t_every, t_dir, t_two, t_after, t_none = (at(C, "each cell holds"), at(C, "every minute"), at(C, "directly above"),
                                                  at(C, "two start out"), at(C, "after four minutes"), at(C, "nothing is fresh"))
cr = [g("fade", 0.3, fresh(24, 22, 9)) + txt(38, 27, "fresh", 13, MUT, anchor="start", cls="fade", d=0.3),
      g("fade", 0.4, rotten(104, 22, 9)) + txt(118, 27, "rotten", 13, MUT, anchor="start", cls="fade", d=0.4),
      g("fade", 0.5, f'<rect x="184" y="13" width="18" height="18" rx="4" fill="{P}" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 4"/>')
      + txt(208, 27, "empty", 13, MUT, anchor="start", cls="fade", d=0.5)]
for r in range(ROWS):
    cr.append(g("up", 0.2 + 0.1 * r, crate(WX, Y, only_rows=[r])))
ax, ay = ctr(3, 5, WX, Y)
ax0, ay0 = ctr(0, 0, WX, Y)
arrows = arrow(ax, ay - 17, ax, ay - 36, LW) + arrow(ax - 17, ay, ax - 36, ay, LW) + arrow(ax0 + 17, ay0, ax0 + 36, ay0, LW) + arrow(ax0, ay0 + 17, ax0, ay0 + 36, LW)
step = max(0.7, (t_none - 0.2 - (t_two + 1.2)) / 3)
t_m = [t_two + 1.2 + step * k for k in range(4)]
cr.append(g("out", t_m[0], g("pop", t_dir, arrows)))
cr.append(g("out", t_m[0], g("pop", t_two, ring(0, 0, WX, Y) + ring(3, 5, WX, Y))))
for k, added in enumerate(ADDED):
    for cell in added:
        cr.append(turns(cell, WX, Y, t_m[k], k + 1))
cr.append(counter(64, "minute", ["0", "1", "2", "3", "4"], [0.2] + t_m, h=100))
cr.append(caption("4 minutes: nothing is fresh", max(t_after, t_m[3]) + 0.3, y=262, fs=16))
figs["TheCrate"] = "\n".join(cr)

# ============================================================ Card: some never rot
C = card("Some oranges never")
t_cross, t_corner, t_lone, t_minus, t_start, t_zero = (at(C, "rot cannot cross"), at(C, "a corner touch"), at(C, "the lone orange"),
                                                      at(C, "minus one"), at(C, "if nothing is fresh"), at(C, "answer is zero"))
X, Y, s3, p3, r3 = 46, 14, 50, 54, 19
nv = [crate(X, Y, CUT_OFF, s3, p3, r3)]
cut = rot_minutes(CUT_OFF)
for cell, m in cut.items():
    if m:
        nv.append(turns(cell, X, Y, 0.8 + 0.8 * (m - 1), s=s3, pitch=p3, rad=r3))
for j, (r, c) in enumerate([(1, 2), (2, 1)]):
    nv.append(cross(*ctr(r, c, X, Y, s3, p3), 11, t_cross + 0.3 * j))
(x1, y1), (x2, y2) = ctr(1, 1, X, Y, s3, p3), ctr(2, 2, X, Y, s3, p3)
nv.append(f'<line class="draw" style="--d:{t_corner:.2f}s" pathLength="1" x1="{x1 + 8:g}" y1="{y1 + 8:g}" x2="{x2 - 8:g}" y2="{y2 - 8:g}" stroke="{CORAL}" stroke-width="4" stroke-dasharray="5 4"/>')
nv.append(cross((x1 + x2) / 2, (y1 + y2) / 2, 10, t_corner + 0.5))
nv.append(g("pop", t_lone, ring(2, 2, X, Y, LW, s3, p3)))
nv.append(txt(284, 62, "one stays fresh", 13, MUT, cls="fade", d=t_lone))
nv.append(g("pop", t_minus, bold(284, 106, "-1", 34, CORAL, code=True)))
# nothing fresh at the start
mini = f'<rect x="46" y="202" width="264" height="66" rx="12" fill="{P}"/>'
for c, v in enumerate([2, 0, 2]):
    mini += floor(0, c, 58, 212, v, 46, 50)
    if v:
        mini += rotten(*ctr(0, c, 58, 212, 46, 50), 16)
nv.append(g("fade", t_start, mini))
nv.append(txt(258, 229, "nothing fresh:", 13, MUT, cls="fade", d=t_start))
nv.append(bold(258, 253, "0", 22, LIME, cls="pop", d=t_zero, code=True))
figs["Never"] = "\n".join(nv)

# ============================================================ Card: the rules
C = card("At most ten")
t_hundred, t_zero, t_one, t_two, t_speed, t_timing = (at(C, "only a hundred"), at(C, "zero for empty"), at(C, "one for fresh"),
                                                     at(C, "two for rotten"), at(C, "speed is not"), at(C, "timing is"))
ru = [txt(100, 24, "10 columns", 13, MUT, cls="fade", d=0.2),
      f'<text class="fade" style="--d:0.2s" transform="translate(14 119) rotate(-90)" font-size="13" fill="{MUT}" text-anchor="middle" x="0" y="0">10 rows</text>']
for r in range(10):
    row_ = "".join(f'<rect x="{24 + c * 16}" y="{40 + r * 16}" width="13" height="13" rx="3" fill="{MID}"/>' for c in range(10))
    ru.append(g("up", 0.25 + 0.06 * r, row_))
ru.append(bold(100, 224, "100 cells", 17, LW, cls="fade", d=t_hundred, code=True))
legend = [(t_zero, "0", "empty", floor(0, 0, 200, 38, 0, 36, 40)),
          (t_one, "1", "fresh", floor(0, 0, 200, 94, 1, 36, 40) + fresh(218, 112, 13)),
          (t_two, "2", "rotten", floor(0, 0, 200, 150, 2, 36, 40) + rotten(218, 168, 13))]
for k, (t, v, name, body) in enumerate(legend):
    y = 63 + 56 * k
    ru.append(g("slide2", t, body + bold(258, y, v, 20, LW, code=True) + txt(280, y - 1, name, 14, MUT, anchor="start")))
ru.append(caption("All rot spreads at the same moment.", t_timing, y=270))
figs["Rules"] = "\n".join(ru)

# ============================================================ Card: when will this orange rot
C = card("When will this")
t_mark, t_near, t_far, t_both, t_what = (at(C, "look at the marked"), at(C, "two steps away"), at(C, "six steps away"),
                                        at(C, "rot is coming"), at(C, "what decides"))
Y = 40
ts = [crate(MX, Y)]


def path_line(path, d, color):
    pts = [ctr(r, c, MX, Y) for r, c in path]
    dd = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{dd}" fill="none" stroke="{color}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
            + "".join(f'<circle class="pop" style="--d:{d + 0.1 * k:.2f}s" cx="{x:g}" cy="{y:g}" r="4" fill="{color}"/>' for k, (x, y) in enumerate(pts[1:-1], 1)))


ts.append(path_line(PATH_A, t_near - 0.3, LW))
ts.append(path_line(PATH_B, t_far - 0.3, LW))
ts.append(g("pop", t_mark, ring(0, 2, MX, Y, CORAL, w=4) + bold(*[ctr(0, 2, MX, Y)[0], ctr(0, 2, MX, Y)[1] + 6], "?", 18, G)))
ts.append(bold(MX + 36, Y - 12, "2 steps", 14, LW, cls="fade", d=t_near))
ts.append(bold(MX + 4 * PITCH + 40, Y - 12, "6 steps", 14, LW, cls="fade", d=t_far))
ts.append(g("shake", t_both, rotten(*ctr(0, 0, MX, Y))))
ts.append(g("shake", t_both, rotten(*ctr(3, 5, MX, Y))))
ts.append(caption("What decides its minute?", t_what, y=254, fs=16))
figs["TwoSides"] = "\n".join(ts)

# ============================================================ Card: which rotten oranges can still spread
C = card("Which rotten oranges")
t_min, t_six, t_look, t_touch, t_do = (at(C, "after one minute"), at(C, "six oranges are rotten"), at(C, "look at the two"),
                                      at(C, "nothing fresh touches"), at(C, "do they still"))
Y = 36
sp = [crate(MX, Y)]
for cell in ADDED[0]:
    sp.append(turns(cell, MX, Y, t_min + 0.3))
sp.append(bold(180, 22, "after 1 minute: 6 rotten", 14, LW, cls="fade", d=t_six))
for cell in SOURCES:
    sp.append(g("pop", t_look, ring(*cell, MX, Y, LW, w=4)))
for cell in ADDED[0]:
    cx, cy = ctr(*cell, MX, Y)
    sp.append(g("pop", t_touch, f'<circle cx="{cx:g}" cy="{cy:g}" r="8.5" fill="{G}"/>'
                f'<path d="M{cx - 4:g} {cy:g} l3 3 l5 -6" stroke="{MUT}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'))
sp.append(txt(180, 232, "both neighbours of each are already rotten", 13, MUT, cls="fade", d=t_touch))
sp.append(caption("Do they still deserve a look?", t_do, y=268, fs=16))
figs["Spent"] = "\n".join(sp)

# ============================================================ Card: play the clock
C = card("Play the clock")
t_read, t_note, t_whole, t_turn, t_that, t_rep = (at(C, "read every cell"), at(C, "for each rotten"), at(C, "when the whole crate"),
                                                 at(C, "turn them all"), at(C, "that is one minute"), at(C, "repeat until"))
Y = 26
pc = [crate(WX, Y)]
# pass 1 reads the crate from t_read to t_turn
n = len(ALL)
dt = (t_turn - 0.6 - t_read) / (n - 1)
read_t = [t_read + dt * k for k in range(1, n)]
when = {ALL[0]: t_read}
when.update({cell: read_t[k - 1] for k, cell in enumerate(ALL) if k})
for r, c in ADDED[0]:
    src = (0, 0) if (r, c) in [(0, 1), (1, 0)] else (3, 5)
    pc.append(g("out", t_turn, g("pop", when[src] + 0.25, ring(r, c, WX, Y, CORAL, w=3, dash="5 4"))))
# later passes: a band sweeps the rows, then the noted ones turn; all four finish with the narration
start = t_rep - 0.3
span = (end_of(C) + 0.6 - start) / 4
passes_t = [(start + k * span, start + k * span + 0.75 * span) for k in range(4)]
turn_t = [t_turn] + [e for _, e in passes_t[:3]]
for k, added in enumerate(ADDED):
    for cell in added:
        pc.append(turns(cell, WX, Y, turn_t[k], k + 1))
pc.append(g("out", t_turn, g("fade", t_read, cursor(WX, Y, ALL, read_t))))
for s0, e in passes_t:
    band = (f'<rect x="{WX - 3}" y="{Y + (ROWS - 1) * PITCH - 3}" width="{COLS * PITCH + 2}" height="{S + 6}" rx="9" '
            f'fill="none" stroke="{LW}" stroke-width="3"/>')
    hops = [(s0 + (e - s0) * i / ROWS, 0, -PITCH) for i in range(1, ROWS)]
    pc.append(g("out", e, g("fade", s0, walk(band, hops))))
pc.append(counter(26, "pass", ["1", "2", "3", "4", "5"], [t_read] + [s0 for s0, _ in passes_t], h=80, final_fill=LW))
pc.append(counter(114, "minute", ["0", "1", "2", "3", "4"], [0.2] + turn_t, h=80))
pc.append(status_panel(222, ["", "read every cell", "note the fresh neighbours", "turn them all together", "read it all again, and again",
                             "pass 5 turns nothing: stop at 4"],
                       [0.2, t_read, t_note + 0.4, t_turn, t_rep + 0.4, passes_t[-1][1] + 0.2], fs=14))
figs["PlayClock"] = "\n".join(pc)

# ============================================================ Card: turn them together
C = card("Turn them together")
t_sup, t_next, t_at, t_row, t_one, t_four = (at(C, "suppose you turn"), at(C, "gets read next"), at(C, "at once"), at(C, "this whole row"),
                                            at(C, "as if it took one"), at(C, "it really takes"))
s5, p5, r5, X = 46, 54, 17, 49
tg = [txt(180, 26, "turn while still reading", 14, CORAL, cls="fade", d=t_sup),
      crate(X, 38, ROW, s5, p5, r5)]
tt = [t_next - 0.6 + 0.6 * k for k in range(4)]
tt[-1] = max(tt[-1], t_row)
for k in range(4):
    tg.append(turns((0, k + 1), X, 38, tt[k], s=s5, pitch=p5, rad=r5))
ptsx = [(X + c * p5, 38) for c in range(4)]
tg.append(g("out", tt[-1] + 0.5, g("fade", t_sup + 0.3, walk(ring(0, 3, X, 38, LW, s5, p5), hops_xy(ptsx, tt[1:])))))
tg.append(bold(180, 112, "all 4 rot in 1 pass: answer 1 ✗", 15, CORAL, cls="fade", d=t_one))
t_two_ = t_one + 0.6                  # the second method starts here, so it ends with the narration
step9 = (end_of(C) + 0.2 - (t_two_ + 0.4)) / 4
tg.append(g("fade", t_two_, f'<line x1="24" y1="134" x2="336" y2="134" stroke="{MID}" stroke-width="2" stroke-dasharray="5 5"/>'))
tg.append(txt(180, 162, "note first, then turn", 14, LIME, cls="fade", d=t_two_))
tg.append(g("fade", t_two_, crate(X, 176, ROW, s5, p5, r5)))
for k in range(4):
    tg.append(turns((0, k + 1), X, 176, t_two_ + 0.4 + step9 * k, k + 1, s=s5, pitch=p5, rad=r5))
tg.append(bold(180, 250, "one per minute: answer 4 ✓", 15, LIME, cls="fade", d=t_two_ + 0.4 + step9 * 4))
figs["Together"] = "\n".join(tg)

# ============================================================ Card: the reread cost
C = card("Old rot gets checked")
t_trail, t_end, t_54, t_last, t_pass, t_first, t_only = (at(C, "this winding trail"), at(C, "one rotten end"), at(C, "it takes fifty"),
                                                        at(C, "one last pass"), at(C, "each pass reads"), at(C, "the first orange"),
                                                        at(C, "though it only"))
s10, p10, sx, sy = 14, 16, 14, 30
trail = rot_minutes(SN)
rc = [txt(sx, 20, "10 × 10, one winding trail", 13, MUT, anchor="start", cls="fade", d=0.2)]
for r in range(10):
    for c in range(10):
        x, y = sx + c * p10, sy + r * p10
        rc.append(f'<rect x="{x}" y="{y}" width="{s10}" height="{s10}" rx="3" fill="{MID}"/>')
        if SN[r][c]:
            rc.append(f'<circle cx="{x + 7}" cy="{y + 7}" r="6" fill="{CORAL if SN[r][c] == 2 else LIME}"/>')
spread = max(2.0, t_pass - 0.4 - t_54)
for (r, c), m in trail.items():
    if m:
        rc.append(f'<circle class="pop" style="--d:{t_54 + spread * m / 54:.2f}s" cx="{sx + c * p10 + 7}" cy="{sy + r * p10 + 7}" r="6" fill="{CORAL}"/>')
rc.append(g("pop", t_first, f'<rect x="{sx - 3}" y="{sy - 3}" width="20" height="20" rx="6" fill="none" stroke="{LW}" stroke-width="3"/>'))
lx = 192
rc += [txt(lx, 46, "answer", 13, MUT, anchor="start", cls="fade", d=t_54),
       bold(lx, 68, "54 minutes", 17, LW, anchor="start", cls="fade", d=t_54 + 0.2, code=True),
       txt(lx, 100, "passes", 13, MUT, anchor="start", cls="fade", d=t_last),
       bold(lx, 122, "54 + 1 = 55", 17, LW, anchor="start", cls="fade", d=t_last + 0.2, code=True),
       txt(lx, 154, "cells read", 13, MUT, anchor="start", cls="fade", d=t_pass),
       bold(lx, 176, "55 × 100", 17, LW, anchor="start", cls="fade", d=t_pass + 0.2, code=True),
       bold(lx, 198, f"= {READS:,}", 17, CORAL, anchor="start", cls="fade", d=t_pass + 0.8, code=True),
       g("fade", t_first, f'<rect x="12" y="204" width="168" height="50" rx="10" fill="{P}"/>'),
       txt(24, 224, "first orange checked", 13, MUT, anchor="start", cls="fade", d=t_first),
       swap_text(24, 246, ["1×", "14×", "28×", "41×", "55×"], [t_first + 0.35 * k for k in range(5)], fs=17, fill=LW, final_fill=CORAL, anchor="start", code=True),
       caption("It spoils just one neighbour, once.", t_only, y=282)]
figs["Reread"] = "\n".join(rc)


# ---------- the queue drawn as a line of chips ----------
def chips(queue_events, x0, y, w, pitch):
    """queue_events: list of (cell, t_join, t_leave or None) in joining order. A chip sits
    (number that joined before it and already left) places from the front."""
    out = []
    for i, (cell, t_in, t_out) in enumerate(queue_events):
        # moves caused by chips in front leaving while this chip is shown
        gone = [ev[2] for ev in queue_events[:i] if ev[2] is not None]
        before = sum(1 for t in gone if t <= t_in)
        later = sorted(t for t in gone if t > t_in and (t_out is None or t < t_out))
        final = i - before - len(later)
        x = x0 + final * pitch
        body = (f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="6" fill="{LW}"/>'
                + bold(x + w / 2, y + 20, f"{cell[0]},{cell[1]}", 12, G, code=True))
        hops = []
        k = 0
        while k < len(later):
            t = later[k]
            m = later.count(t)
            hops.append((t + 0.15, m * pitch, 0))
            k += m
        el = g("pop", t_in, walk(body, hops)) if t_in > 0 else walk(body, hops)
        if t_out is not None:
            el = g("out", t_out, el)
        out.append(el)
    return "\n".join(out)


def slots(n, x0, y, w, pitch):
    return "".join(f'<rect x="{x0 + i * pitch}" y="{y}" width="{w}" height="30" rx="6" fill="{P}" stroke="{MID}" stroke-width="1.5"/>' for i in range(n))


# ============================================================ Card: the key idea
C = card("Keep only the newest")
t_last, t_keep, t_start, t_every, t_island, t_many, t_name = (at(C, "only last minutes"), at(C, "so keep just those"), at(C, "and start it"),
                                                             at(C, "every rotten orange at once"), at(C, "it is the island"),
                                                             at(C, "many starts"), at(C, "this is multi"))
Y = 26
ki = [crate(MX, Y)]
for cell in ADDED[0]:
    ki.append(turns(cell, MX, Y, 0.5))
for cell in SOURCES:
    cx, cy = ctr(*cell, MX, Y)
    ki.append(g("out", t_every, g("fade", t_last + 0.3, f'<circle cx="{cx:g}" cy="{cy:g}" r="{RAD + 1}" fill="{G}" opacity="0.62"/>')))
for cell in ADDED[0]:
    ki.append(g("pop", t_last, ring(*cell, MX, Y, LW, w=3)))
ki.append(txt(16, 221, "queue: only the newest", 13, MUT, anchor="start", cls="fade", d=t_keep))
ki.append(g("fade", t_keep, slots(4, 16, 228, 46, 52)))
for k, cell in enumerate(ADDED[0]):
    ki.append(g("pop", t_keep + 0.3 + 0.15 * k, f'<rect x="{16 + k * 52}" y="228" width="46" height="30" rx="6" fill="{LW}"/>'
                + bold(39 + k * 52, 248, f"{cell[0]},{cell[1]}", 13, G, code=True)))
# then: how it starts
ki.append(g("pop", t_every, "".join(ring(*cell, MX, Y, LIME, w=4) for cell in SOURCES)))
ki.append(txt(236, 221, "starts with", 13, LIME, anchor="start", cls="fade", d=t_start))
for k, cell in enumerate(SOURCES):
    ki.append(g("pop", t_every + 0.2 * k, f'<rect x="{236 + k * 52}" y="228" width="46" height="30" rx="6" fill="{LIME}"/>'
                + bold(259 + k * 52, 248, f"{cell[0]},{cell[1]}", 13, G, code=True)))
ki.append(caption("multi-source breadth-first search", t_name, y=284))
figs["KeyIdea"] = "\n".join(ki)

# ============================================================ Card: nearest rot arrives first
C = card("The nearest rot")
t_every, t_first, t_dist, t_this, t_large, t_four = (at(C, "every start spreads"), at(C, "so rot reaches"), at(C, "that distance is"),
                                                     at(C, "this orange takes"), at(C, "the answer is"), at(C, "minutes four", 1))
Y = 40
nr_ = [crate(MX, Y)]
span = max(2.4, t_dist - 0.4 - (t_every + 0.3))
for (r, c), m in MINUTE.items():
    if m:
        nr_.append(turns((r, c), MX, Y, t_every + 0.3 + span * (m - 1) / 3, m))
nr_.append(txt(180, 22, "number: steps from the nearest start", 13, MUT, cls="fade", d=t_dist))
nr_.append(g("out", t_large, g("pop", t_this, ring(0, 2, MX, Y, LW, w=4))))
nr_.append(g("out", t_large, g("fade", t_this, bold(180, 238, "2 from the left start, 6 from the right: 2", 13, LW))))
for cell in [(3, 1), (1, 3)]:
    nr_.append(g("pop", t_large, ring(*cell, MX, Y, LIME, w=4)))
nr_.append(caption("answer = the largest minute = 4", t_four - 0.4, y=270, fs=16))
figs["Nearest"] = "\n".join(nr_)

# ============================================================ Card: the walk, setup
C = card("First, queue every")
t_read, t_join, t_count, t_find, t_clock = (at(C, "read the crate"), at(C, "each rotten orange joins"), at(C, "each fresh orange is counted"),
                                           at(C, "we find"), at(C, "the clock starts"))
Y = 24
ws = [coords(WX, Y), crate(WX, Y)]
dt = (t_find + 0.6 - t_read) / (n - 1)
read_t = [t_read + dt * k for k in range(1, n)]
when = {cell: (read_t[k - 1] if k else t_read) for k, cell in enumerate(ALL)}
ws.append(g("out", t_clock, g("fade", t_read, cursor(WX, Y, ALL, read_t))))
ws.append(txt(16, 220, "queue", 13, MUT, anchor="start", cls="fade", d=0.3))
ws.append(g("fade", 0.3, slots(6, 16, 228, 42, 46)))
for i, cell in enumerate(SOURCES):
    t = when[cell] + 0.3
    ws.append(g("pop", t, ring(*cell, WX, Y, CORAL, w=3)))
    ws.append(g("pop", t, f'<rect x="{16 + i * 46}" y="228" width="42" height="30" rx="6" fill="{LW}"/>' + bold(37 + i * 46, 248, f"{cell[0]},{cell[1]}", 13, G, code=True)))
row_fresh = [0]
for r in range(ROWS):
    row_fresh.append(row_fresh[-1] + GRID[r].count(1))
assert row_fresh == [0, 4, 8, 12, 16]
ws.append(counter(24, "fresh", [str(v) for v in row_fresh], [0.2] + [when[(r, COLS - 1)] for r in range(ROWS)], h=80, final_fill=LIME))
ws.append(counter(112, "minute", ["0"], [t_clock], h=80, final_fill=LIME))
ws.append(caption("2 rotten in the queue, 16 fresh", t_find + 0.8, y=284))
figs["WalkSetup"] = "\n".join(ws)


# ============================================================ Cards: the walk, minute by minute
def walk_card(first_minute, take_t, rot_t, extra):
    """Two minutes of the walk, starting at minute index first_minute."""
    Y = 24
    out = [coords(WX, Y), crate(WX, Y)]
    for k in range(first_minute):
        out += [turns(cell, WX, Y, 0, k + 1, cls="") for cell in ADDED[k]]
    start = SOURCES if first_minute == 0 else ADDED[first_minute - 1]
    events = [[cell, 0.0, None] for cell in start]
    idx = 0
    bracket_w = []
    for j in range(2):
        k = first_minute + j
        taken = STEPS[k][0]
        t_take, t_rot = take_t[j], rot_t[j]
        t_leave = (take_t[1] - 0.45) if j == 0 else extra["leave_last"]
        assert [e[0] for e in events[idx:idx + len(taken)]] == taken
        for e in events[idx:idx + len(taken)]:
            e[2] = t_leave
        idx += len(taken)
        for cell in taken:
            out.append(g("out", t_leave, g("pop", t_take, ring(*cell, WX, Y, LW, w=3))))
        for i, cell in enumerate(ADDED[k]):
            t = t_rot + 0.12 * i
            out.append(turns(cell, WX, Y, t, k + 1))
            events.append([cell, t + 0.2, None])
        # outline around the chips being taken this minute
        bw = len(taken) * 33 - 3
        out.append(g("out", t_leave, g("fade", t_take, f'<rect x="13" y="221" width="{bw + 6}" height="36" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
                                   + bold(16, 273, f"minute {k + 1}: take {len(taken)}", 13, LIME, anchor="start"))))
    out.append(txt(16, 214, "queue (row,col)", 13, MUT, anchor="start", cls="fade", d=0.3))
    most = max(sum(1 for e in events if (e[2] is None or e[2] > t) and e[1] <= t) for t in [e[1] for e in events])
    assert 16 + most * 33 <= 352, most
    out.append(g("fade", 0.2, slots(most, 16, 224, 30, 33)))
    out.append(chips(events, 16, 224, 30, 33))
    return out, events


C = card("One round of the queue")
t1, t_rot1, t2, t_rot2, t_drop, t_12, t_8 = (at(C, "in minute one"), at(C, "four neighbours rot"), at(C, "minute two takes"),
                                             at(C, "and four more"), at(C, "fresh drops"), at(C, "to twelve"), at(C, "then to eight"))
we, ev = walk_card(0, [t1, t2], [t_rot1, t_rot2 + 0.2], {"leave_last": t_drop})
we.append(counter(24, "minute", ["0", "1", "2"], [0.2, t_rot1, t_rot2 + 0.2], h=80, final_fill=LIME))
we.append(counter(112, "fresh", ["16", "12", "8"], [0.2, t_rot1 + 0.5, t_rot2 + 0.7], h=80, final_fill=LIME))
we.append(bold(344, 273, "fresh: 16 → 12 → 8", 13, LW, anchor="end", cls="fade", d=t_drop, code=True))
figs["WalkEarly"] = "\n".join(we)

C = card("Stop when nothing")
t3, t_rot3, t_two, t4, t_rot4, t_zero, t_ans = (at(C, "minute three takes"), at(C, "rots six"), at(C, "only two are still"),
                                               at(C, "minute four takes"), at(C, "rots the last"), at(C, "fresh count is zero"),
                                               at(C, "the answer is four"))
wl, ev = walk_card(2, [t3, t4], [t_rot3, t_rot4], {"leave_last": t_zero})
assert [e[0] for e in ev if e[2] is None] == ADDED[3]
wl.append(counter(24, "minute", ["2", "3", "4"], [0.2, t_rot3, t_rot4], h=80, final_fill=LIME))
wl.append(counter(112, "fresh", ["8", "2", "0"], [0.2, t_rot3 + 0.8, t_rot4 + 0.4], h=80, final_fill=LIME))
wl.append(g("pop", t_ans, f'<rect x="212" y="262" width="140" height="30" rx="9" fill="{LIME}"/>' + bold(282, 282, "answer: 4", 16, G)))
wl.append(txt(16, 284, "0 fresh: stop here", 13, MUT, anchor="start", cls="fade", d=t_zero + 0.4))
figs["WalkLate"] = "\n".join(wl)

# ============================================================ Card: code, the setup
body, lines_setup = source_lines("setup")
dirs_line = "DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))"
assert dirs_line in SRC
CODE_SHOWN.append(dirs_line)
C = card("One scan fills")
t_read, t_put, t_cnt, t_need = at(C, "read every cell"), at(C, "put each rotten"), at(C, "count the fresh"), at(C, "those two things")
lines = [(0, colour_line(dirs_line)), (0, [])] + lines_setup
ix = lambda s: next(i for i, (_, p) in enumerate(lines) if s in "".join(t for t, _ in p))
hl = (ix("for r"), ix("for c"), ix("queue.append"), ix("fresh += 1"))
figs["CodeSetup"] = (code_window(lines, y0=10, lh=20, hl=hl, hl_d=[t_read, t_read, t_put, t_cnt])
                     + "\n" + caption("queue: where rot is. fresh: what is left.", t_need, y=284, color=MUT, fs=13))

# ============================================================ Card: code, the loop
body, lines_all = source_lines("oranges_rotting")
first = next(i for i, l in enumerate(body) if "setup(grid)" in l)
loop = [lines_all[0]] + lines_all[first:]      # leaves out only the line that copies the grid
C = card("Each round of the loop")
t_run, t_fresh, t_take, t_rot, t_back, t_end = (at(C, "run while the queue"), at(C, "something is still fresh"), at(C, "take exactly"),
                                               at(C, "rot their fresh"), at(C, "add them to the back"), at(C, "if anything is still"))
ix = lambda s: next(i for i, (_, p) in enumerate(loop) if s in "".join(t for t, _ in p))
hl = (ix("while queue"), ix("for _ in"), ix("popleft"), ix("minutes += 1"), ix("grid[nr][nc] = 2"), ix("fresh -= 1"), ix("queue.append"), ix("return -1"))
figs["CodeLoop"] = code_window(loop, y0=6, lh=18, hl=hl, hl_d=[t_run, t_take, t_take + 0.3, t_take + 0.6, t_rot, t_rot, t_back, t_end])

# ============================================================ Card: the cost
C = card("Each orange spreads")
t_trail, t_clock, t_queue, t_once, t_check, t_about, t_any = (at(C, "on the winding"), at(C, "playing the clock"), at(C, "the queue way"),
                                                             at(C, "a hundred cells once"), at(C, "then checks four"),
                                                             at(C, "about three hundred"), at(C, "on any grid"))
w_new = round(328 * NEW_COST / READS, 1)
co = [bold(180, 26, "the winding trail, 10 × 10", 14, LW, cls="fade", d=t_trail),
      txt(16, 64, "playing the clock", 13, MUT, anchor="start", cls="fade", d=t_clock),
      f'<rect class="grow" style="--d:{t_clock + 0.1:.2f}s" x="16" y="72" width="328" height="24" rx="5" fill="{CORAL}"/>',
      bold(344, 118, f"{READS:,} cells read", 14, CORAL, anchor="end", cls="fade", d=t_clock + 0.9),
      txt(16, 152, "queue of the newest rot", 13, MUT, anchor="start", cls="fade", d=t_queue),
      f'<rect class="grow" style="--d:{t_queue + 0.1:.2f}s" x="16" y="160" width="{w_new}" height="24" rx="3" fill="{LIME}"/>',
      bold(16 + w_new + 10, 177, f"{NEW_COST} steps", 14, LIME, anchor="start", cls="fade", d=t_about),
      txt(16, 214, "100 cells, once", 13, MUT, anchor="start", cls="fade", d=t_once),
      txt(16, 234, "54 oranges leave the queue × 4 neighbours", 13, MUT, anchor="start", cls="fade", d=t_check),
      caption("Time grows with rows × columns.", t_any, y=274)]
figs["Cost"] = "\n".join(co)

# ============================================================ Card: one minute too many
C = card("Do not count one")
t_sup, t_take, t_nothing, t_tick, t_five, t_also = (at(C, "suppose the loop"), at(C, "the last two still"), at(C, "nothing rots"),
                                                   at(C, "the clock ticks"), at(C, "answers five"), at(C, "so also ask"))
Y, s6, p6, r6 = 10, 32, 36, 12
em = [crate(24, Y, GRID, s6, p6, r6)]
for cell, m in MINUTE.items():
    if m:
        em.append(turns(cell, 24, Y, 0, s=s6, pitch=p6, rad=r6, cls=""))
last = ADDED[3]
assert STEPS[3][2] == last
em.append(txt(24, 174, "still in the queue", 13, MUT, anchor="start", cls="fade", d=0.4))
for i, cell in enumerate(last):
    chip = f'<rect x="{24 + i * 46}" y="180" width="42" height="28" rx="6" fill="{LW}"/>' + bold(45 + i * 46, 199, f"{cell[0]},{cell[1]}", 13, G, code=True)
    em.append(g("out", t_nothing, chip))
    em.append(g("pop", t_take, ring(*cell, 24, Y, LW, s6, p6, w=3)))
em.append(txt(130, 199, "nothing rots", 13, CORAL, anchor="start", cls="fade", d=t_nothing))
em.append(f'<g class="fade" style="--d:0.2s"><rect x="260" y="20" width="84" height="100" rx="12" fill="{P}"/><text x="302" y="44" text-anchor="middle" font-size="13" fill="{MUT}">minute</text></g>')
em.append(swap_text(302, 100, ["4", "5"], [0.2, t_tick], fs=40, fill=LW, final_fill=CORAL, code=True))
em.append(g("pop", t_five, cross(302, 140, 12, 0, cls="fade")))
bad, good = "while queue:", "while queue and fresh:"
assert f"    {bad}\n" in SRC and f"    {good}\n" in SRC
CODE_SHOWN.extend([bad, good])
em.append(g("fade", t_sup, f'<rect x="16" y="218" width="328" height="32" rx="9" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            f'<text class="code" x="32" y="239" font-size="13" fill="{CORAL}">{bad}</text>'
            + txt(328, 239, "✗", 15, CORAL, anchor="end")))
em.append(g("up", t_also, f'<rect x="16" y="258" width="328" height="32" rx="9" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            f'<text class="code" x="32" y="279" font-size="13" fill="{LIME}">{good}</text>'
            + txt(328, 279, "✓", 15, LIME, anchor="end")))
figs["ExtraMinute"] = "\n".join(em)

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
