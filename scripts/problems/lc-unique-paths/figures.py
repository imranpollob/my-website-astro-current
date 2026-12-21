"""Generate the lc-unique-paths short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-unique-paths/figures.py src/components/shorts/figures/lc-unique-paths
Walk timings come from public/shorts/lc-unique-paths/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (all_paths, plain_calls_grid, plain_calls_total, row_off_by_one, row_trace,  # noqa: E402
                      row_updates, table_trace, unique_paths)

OUT = sys.argv[1]
SLUG = "lc-unique-paths"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

M, N = 4, 5
GRID, READS = table_trace(M, N)
assert GRID == [[1, 1, 1, 1, 1], [1, 2, 3, 4, 5], [1, 3, 6, 10, 15], [1, 4, 10, 20, 35]] and unique_paths(M, N) == 35
SMALL = all_paths(2, 4)
assert SMALL == ["RRRD", "RRDR", "RDRR", "DRRR"]
CALLS = plain_calls_grid(M, N)
assert CALLS == [[0, 10, 6, 3, 1], [10, 10, 6, 3, 1], [4, 4, 3, 2, 1], [1, 1, 1, 1, 1]]
assert sum(map(sum, CALLS)) == plain_calls_total(M, N) == 69
CALLS_17 = plain_calls_total(17, 17)
assert CALLS_17 == 1_202_160_779 and unique_paths(17, 17) == 601_080_390
UPDATES = row_updates(M, N)
assert len(UPDATES) == 12 and row_trace(M, N)[-1] == [1, 4, 10, 20, 35]
assert row_off_by_one(2, 3) == 4 and unique_paths(2, 3) == 3
ADDS_17 = len(row_updates(17, 17))
assert ADDS_17 == 256 == 16 * 16


# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("UP_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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
    """Times of the words in `wanted`, found in order, scanning on from the end of `phrase`.
    `skip` words of the phrase are passed over first (0 starts right after the phrase)."""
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


# ---------- helpers (from the two-pointers, coin-change and dynamic-programming templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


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


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def hop(x1, y1, x2, y2, lift, color, w=2.4, head=6):
    """A curved arrow from (x1, y1) to (x2, y2), bowed up by `lift`."""
    cx, cy = (x1 + x2) / 2, min(y1, y2) - lift
    a = math.atan2(y2 - cy, x2 - cx)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<path d="M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and"}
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


# ---------- the grid: 4 rows, 5 columns ----------
GX0, GCW, GY0, GRH, GGAP = 32, 56, 34, 44, 4
GR, GC = M, N


def gx(c):
    return GX0 + c * (GCW + GGAP)


def gy(r):
    return GY0 + r * (GRH + GGAP)


def gcx(c):
    return gx(c) + GCW / 2


def gcy(r):
    return gy(r) + GRH / 2


assert gx(GC - 1) + GCW <= 340 and gy(GR - 1) + GRH <= 230


def gcell(r, c, v="", state="panel", cls="", d=None, fs=18):
    return cell(gx(c), gy(r), GCW, GRH, v, state, fs, cls, d)


def grid_frame(d=0.2, state="panel"):
    return g("fade", d, "".join(gcell(r, c, "", state) for r in range(GR) for c in range(GC)))


def robot(x, y):
    return (f'<line x1="{x}" y1="{y - 16}" x2="{x}" y2="{y - 10}" stroke="{LIME}" stroke-width="2"/>'
            f'<circle cx="{x}" cy="{y - 18}" r="3" fill="{LIME}"/>'
            f'<rect x="{x - 14}" y="{y - 10}" width="28" height="22" rx="6" fill="{LIME}"/>'
            f'<circle cx="{x - 6}" cy="{y + 1}" r="3" fill="{G}"/><circle cx="{x + 6}" cy="{y + 1}" r="3" fill="{G}"/>')


def flag(x, y):
    return (f'<line x1="{x}" y1="{y - 18}" x2="{x}" y2="{y + 14}" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<path d="M{x} {y - 18} l20 7 l-20 7 z" fill="{LW}"/>')


def points(moves):
    r = c = 0
    pts = [(0, 0)]
    for m in moves:
        r, c = (r + 1, c) if m == "D" else (r, c + 1)
        pts.append((r, c))
    return pts


def polyline(pts, color, d, off=(0, 0), w=3, cls="draw"):
    s = " ".join(f"{gcx(c) + off[0]:.1f} {gcy(r) + off[1]:.1f}" for r, c in pts)
    return (f'<path class="{cls}" style="--d:{d:.2f}s" pathLength="1" d="M{s}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def pieces(pts, color, d, w=3, off=(0, 0)):
    return polyline(pts, color, d, off, w)


def robot_start(d=0.5):
    return g("pop", d, robot(gcx(0), gcy(0) + 3))


def goal_flag(d=0.7):
    return g("pop", d, flag(gcx(GC - 1) - 8, gcy(GR - 1) + 2))


# mini grids (for the small examples)
def mini(x0, y0, rows, cols, cw, ch, gap, moves="", d=0.3, body=LIME, last=None, wpath=3, draw_d=None, wlast=4):
    """A small grid with an optional path. If `last` is given, the final move is drawn apart in that colour."""
    out = []
    for r in range(rows):
        for c in range(cols):
            fill = MID if (r, c) == (rows - 1, cols - 1) else P
            out.append(f'<rect x="{x0 + c * (cw + gap):g}" y="{y0 + r * (ch + gap):g}" width="{cw}" height="{ch}" rx="3" fill="{fill}" stroke="{MID}" stroke-width="1"/>')
    frame = g("fade", d, "".join(out))

    def cx(c):
        return x0 + c * (cw + gap) + cw / 2

    def cy(r):
        return y0 + r * (ch + gap) + ch / 2

    def pl(pts, color, t, w):
        s = " ".join(f"{cx(c):.1f} {cy(r):.1f}" for r, c in pts)
        return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{s}" fill="none" stroke="{color}" '
                f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

    body_svg = ""
    if moves:
        pts = points(moves)
        td = d if draw_d is None else draw_d
        if last:
            body_svg += pl(pts[:-1], body, td, wpath) + pl(pts[-2:], last, td + 0.35, wlast)
        else:
            body_svg += pl(pts, body, td, wpath)
    dots = (f'<circle cx="{cx(0):.1f}" cy="{cy(0):.1f}" r="4" fill="{LW}"/>'
            f'<circle cx="{cx(cols - 1):.1f}" cy="{cy(rows - 1):.1f}" r="4" fill="{LIME}"/>')
    return frame + g("fade", d + 0.1, dots) + body_svg


figs = {}

# ---------- Cover ----------
cv = [txt(180, 22, "right or down only", 13, MUT), grid_frame(0.1)]
cv.append(polyline(points("RRDRDDR"), LIME, 0.4, w=4))
cv += [robot_start(0.3), goal_flag(0.5)]
cv.append(bold(180, 256, "35 paths", 22, LIME, cls="fade", d=1.3))
cv.append(txt(180, 278, "4 rows, 5 columns", 14, MUT, cls="fade", d=1.4))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: all four paths on a 2 by 4 grid ----------
C = card("Count the paths across")
q_rule, q_four, q_here = at(C, "each move goes"), at(C, "exactly four paths"), at(C, "here they are")
MW, MH, MG = 34, 26, 3
XS, YS = [22, 196], [58, 150]
qs = [txt(180, 24, "each move: right → or down ↓", 14, LW, extra=' font-weight="600"', cls="fade", d=q_rule)]
for k, moves in enumerate(SMALL):
    x0, y0 = XS[k % 2], YS[k // 2]
    t = q_rule + 0.6 + k * (q_here + 0.9 - q_rule - 0.6) / 3
    qs.append(mini(x0, y0, 2, 4, MW, MH, MG, moves, d=0.3 if k else 0.3, draw_d=t))
    words = {"R": "right", "D": "down"}
    qs.append(txt(x0 + 71, y0 + 78, " ".join(words[m] for m in moves).replace("right right right", "right ×3"), 13, MUT, cls="fade", d=t))
qs.append(txt(36, 50, "start", 13, MUT, cls="fade", d=0.4))
qs.append(txt(160, 50, "goal", 13, LIME, cls="fade", d=0.4))
qs.append(caption("4 paths", q_four, y=268, fs=20))
figs["TheQuestion"] = "\n".join(qs)

# ---------- The problem: a bigger grid ----------
C = card("Now a bigger grid")
b_top, b_down, b_zig, b_how = at(C, "right along the top"), at(C, "down first"), at(C, "zigzag"), at(C, "how many paths")
bg = [txt(180, 22, "4 rows, 5 columns", 13, MUT, cls="fade", d=0.2), grid_frame(0.2)]
bg.append(polyline(points("RRRRDDD"), LIME, b_top, w=4))
bg.append(polyline(points("DDDRRRR"), LW, b_down, w=4))
bg.append(polyline(points("RDRDRDR"), MUT, b_zig, w=4))
bg += [robot_start(0.5), goal_flag(0.7)]
bg.append(caption("How many paths in all?", b_how, y=262, fs=18))
figs["BiggerGrid"] = "\n".join(bg)

# ---------- The rules ----------
C = card("Up to a hundred")
rule_t = [at(C, "between one and one hundred"), at(C, "at most two billion"), at(C, "counted not listed"), at(C, "one row or one column")]
rules = [("1 to 100 rows and columns", "m and n are at most one hundred"),
         ("answer at most 2,000,000,000", "promised by the problem"),
         ("too many to write down", "count the paths, do not list them"),
         ("1 row or 1 column: 1 path", "only one way to go")]
rl = []
for k, ((a, b), t) in enumerate(zip(rules, rule_t)):
    y = 10 + k * 70
    col = CORAL if k == 2 else LW
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
                + bold(24, y + 25, a, 15, col, anchor="start", code=False)
                + bold(24, y + 47, "→ " + b, 14, LIME, anchor="start", code=False)))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: cut off the last move ----------
C = card("What was the robot")
lm_every, lm_cut, lm_left = at(C, "every path ends"), at(C, "cut that last move"), at(C, "what is left")
lm = [grid_frame(0.2)]
# a path that arrives from above (last move down) and one that arrives from the left (last move right)
A, B = "RRRRDDD", "DDDRRRR"
pa, pb = points(A), points(B)
assert pa[-2] == (GR - 2, GC - 1) and pb[-2] == (GR - 1, GC - 2)
lm.append(polyline(pa[:-1], LW, 0.5, w=4))
lm.append(polyline(pb[:-1], MUT, 0.9, w=4))
lm += [robot_start(0.4), goal_flag(0.6)]
last_a = polyline(pa[-2:], LIME, lm_every, w=6)
last_b = polyline(pb[-2:], LIME, lm_every + 0.4, w=6)
lm.append(g("out", lm_cut + 0.3, last_a + last_b))
rings = (ring(gx(GC - 1), gy(GR - 2), GCW, GRH, LIME) + ring(gx(GC - 2), gy(GR - 1), GCW, GRH, LIME)
         + bold(gcx(GC - 1) + 14, gcy(GR - 2) + 18, "?", 15, LIME) + bold(gcx(GC - 2) + 14, gcy(GR - 1) + 18, "?", 15, LIME))
lm.append(g("pop", lm_left, rings))
lm.append(txt(180, 252, "path 1: its last move is down", 13, MUT, cls="fade", d=lm_every + 0.2))
lm.append(txt(180, 272, "path 2: its last move is right", 13, MUT, cls="fade", d=lm_every + 0.6))
figs["LastMove"] = "\n".join(lm)

# ---------- The obvious way: ask above and left ----------
C = card("Ask the cell above")
po_add, po_each, po_so, po_stop = at(C, "add the paths"), at(C, "each of those"), at(C, "and so on"), at(C, "the asking stops")
po_end = end_of(C)


def dist(r, c):
    return (GR - 1 - r) + (GC - 1 - c)


wave_t = {0: po_add, 1: po_each, 2: po_each + (po_so - po_each) * 0.55}
for dd in range(3, 6):
    wave_t[dd] = po_so + (po_stop - po_so) * (dd - 3) / 3.0
po = [grid_frame(0.2)]
inner = [(r, c) for r in range(1, GR) for c in range(1, GC)]
po.append(gcell(GR - 1, GC - 1, "?", "hit", cls="pop", d=0.5, fs=16))
for c in range(GC):
    po.append(gcell(0, c, 1, "on", cls="pop", d=po_stop + 0.1 * c, fs=16))
for r in range(1, GR):
    po.append(gcell(r, 0, 1, "on", cls="pop", d=po_stop + 0.1 * (GC + r), fs=16))
for r, c in inner:
    t = wave_t[dist(r, c)]
    if (r, c) != (GR - 1, GC - 1):
        po.append(gcell(r, c, "?", "off", cls="fade", d=max(0.3, t - 0.05), fs=16))
    ar = (arrow(gcx(c), gy(r) + 12, gcx(c), gy(r) - 12, LIME, 2.4, 6)
          + arrow(gx(c) + 14, gcy(r) + 8, gx(c) - 12, gcy(r) + 8, LIME, 2.4, 6))
    po.append(g("fade", t, ar))
po.append(txt(180, 22, "each cell asks above and left", 13, MUT, cls="fade", d=0.3))
po.append(f'<rect class="fade" style="--d:{po_add:.2f}s" x="40" y="240" width="280" height="46" rx="12" fill="{P}"/>')
po.append(bold(180, 260, "paths(cell) = above + left", 14, LW, cls="fade", d=po_add, code=True))
po.append(bold(180, 278, "top row, left column: 1", 13, LIME, cls="fade", d=po_stop, code=True))
figs["PlainRecursion"] = "\n".join(po)

# ---------- The cost: the same cells are asked again and again ----------
C = card("The same cells")
rp_corner, rp_total, rp_ten, rp_17 = at(C, "the corner makes"), at(C, "sixty nine"), at(C, "asked ten times"), at(C, "seventeen by seventeen")
rp = [txt(180, 22, "times each cell is asked", 13, MUT, cls="fade", d=0.2), grid_frame(0.2)]
order = sorted(((r, c) for r in range(GR) for c in range(GC)), key=lambda rc: dist(*rc))
for r, c in order:
    v = CALLS[r][c]
    t = rp_corner + 0.11 * dist(r, c)
    if v == 0:
        rp.append(gcell(r, c, "", "panel", cls="fade", d=t))
    else:
        rp.append(gcell(r, c, v, "bad" if v >= 2 else "on", cls="pop", d=t, fs=17))
ten = [(r, c) for r in range(GR) for c in range(GC) if CALLS[r][c] == 10]
assert len(ten) == 3
rp.append(flash("".join(ring(gx(c), gy(r), GCW, GRH, LIME) for r, c in ten), rp_ten))
rp.append(swap_text(180, 252, ["", "69 calls to count 35 paths"], [0.3, rp_total], fs=15, fill=LW, code=False))
rp.append(swap_text(180, 276, ["", "17 by 17 grid: 1,202,160,779 calls"], [0.3, rp_17], fs=15, fill=CORAL, code=False))
figs["Repeats"] = "\n".join(rp)

# ---------- The key idea: count each cell once ----------
C = card("Count each cell once")
co_cell, co_start, co_order, co_never, co_dp = (at(C, "a cell's paths"), at(C, "start with the cells"), at(C, "fill the grid in order"),
                                                  at(C, "never ask twice"), at(C, "this is the dynamic"))
co = [grid_frame(0.2)]
for r in range(GR):
    for c in range(GC):
        co.append(txt(gcx(c), gcy(r) + 6, "?", 16, MUT, extra=' font-weight="600"', cls="fade", d=0.3))
co.append(g("pop", co_cell, ring(gx(GC - 1), gy(GR - 1), GCW, GRH, LIME)
            + ring(gx(GC - 1), gy(GR - 2), GCW, GRH, LIME, 1.5) + ring(gx(GC - 2), gy(GR - 1), GCW, GRH, LIME, 1.5)))
edge = (f'<rect x="{gx(0) - 4}" y="{gy(0) - 4}" width="{GC * (GCW + GGAP) + 4}" height="{GRH + 8}" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
        f'<rect x="{gx(0) - 4}" y="{gy(0) - 4}" width="{GCW + 8}" height="{GR * (GRH + GGAP) + 4}" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
co.append(g("fade", co_start, edge))
k = 0
for r in range(1, GR):
    for c in range(1, GC):
        k += 1
        co.append(txt(gx(c) + 7, gy(r) + 15, str(k), 12, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=co_order + 0.17 * (k - 1)))
co.append(g("fade", co_never, f'<rect x="14" y="8" width="150" height="20" rx="9" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + bold(89, 23, "never ask twice", 14, CORAL, code=False)))
co.append(g("up", co_dp, f'<rect x="8" y="236" width="344" height="52" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 258, "Coding Patterns, Part 24", 15, LIME, code=False)
            + bold(180, 277, "dynamic programming", 14, LW, code=False)))
figs["CountOnce"] = "\n".join(co)

# ---------- Why it works: the two groups of paths ----------
C = card("Every path ends")
tg_down, tg_right, tg_none, tg_add = at(C, "one ends with a down"), at(C, "three end with a right"), at(C, "no path is in both"), at(C, "so the two counts")
cw_, ch_, gp_ = 24, 20, 2
tg = [bold(14, 26, "ends with a down move", 14, LIME, anchor="start", code=False, cls="fade", d=tg_down - 0.2),
      bold(14, 118, "ends with a right move", 14, LIME, anchor="start", code=False, cls="fade", d=tg_right - 0.2)]
tg.append(mini(14, 36, 2, 4, cw_, ch_, gp_, "RRRD", d=tg_down - 0.1, body=LW, last=LIME, draw_d=tg_down))
tg.append(g("fade", tg_down + 0.5, bold(138, 62, "1 path", 20, LIME, anchor="start", code=False)
            + txt(138, 82, "paths to the cell above the goal", 13, MUT, anchor="start")))
for k, moves in enumerate(["RRDR", "RDRR", "DRRR"]):
    tg.append(mini(14 + k * 116, 128, 2, 4, cw_, ch_, gp_, moves, d=tg_right - 0.1, body=LW, last=LIME, draw_d=tg_right + 0.3 * k))
tg.append(g("fade", tg_right + 1.2, bold(14, 202, "3 paths", 20, LIME, anchor="start", code=False)
            + txt(14, 222, "paths to the cell on the left of the goal", 13, MUT, anchor="start")))
tg.append(flash(f'<rect x="8" y="26" width="344" height="198" rx="12" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>', tg_none, tg_add - 0.1))
tg.append(g("up", tg_add, f'<rect x="60" y="240" width="240" height="44" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 270, "1 + 3 = 4 paths", 20, LIME, code=True)))
figs["TwoGroups"] = "\n".join(tg)

# ---------- The walk: the edges are ones ----------
C = card("The top row and the left")
ed_line, ed_top, ed_left, ed_every = at(C, "a straight line"), at(C, "right along the top"), at(C, "down the left"), at(C, "so every cell")
ed = [grid_frame(0.2)]
ed.append(flash(polyline([(0, c) for c in range(GC)], LIME, ed_top, w=5), ed_top))
ed.append(flash(polyline([(r, 0) for r in range(GR)], LIME, ed_left, w=5), ed_left))
ed += [robot_start(0.4), goal_flag(0.6)]
ones = [(0, c) for c in range(GC)] + [(r, 0) for r in range(1, GR)]
for k, (r, c) in enumerate(ones):
    ed.append(g("fade", ed_every + 0.1 * k, f'<rect x="{gx(c)}" y="{gy(r)}" width="{GCW}" height="{GRH}" rx="5" fill="{MID}"/>'))
    ed.append(gcell(r, c, 1, "on", cls="pop", d=ed_every + 0.1 * k, fs=18))
ed.append(bold(180, 262, "a straight line: 1 path", 17, LIME, cls="fade", d=ed_line))
figs["Edges"] = "\n".join(ed)

# ---------- The walk: each cell adds above and left ----------
C = card("Each other cell")
r2 = after(C, "one plus one is", ["two", "three", "four", "five"], skip=-1)
r3 = after(C, "one plus two is", ["three", "six", "ten", "fifteen"], skip=-1)
r4 = after(C, "in row four it is", ["four", "ten", "twenty", "thirty"])
wk_corner = at(C, "the bottom right cell")
t_cells = r2 + r3 + r4
order = [(r, c) for r in range(1, GR) for c in range(1, GC)]
assert len(t_cells) == len(order) == 12 and all(t_cells[i] < t_cells[i + 1] for i in range(11)), t_cells
wk = [grid_frame(0.2)]
for c in range(GC):
    wk.append(gcell(0, c, 1, "on", cls="fade", d=0.3, fs=17))
for r in range(1, GR):
    wk.append(gcell(r, 0, 1, "on", cls="fade", d=0.3, fs=17))
reads = []
for k, ((r, c), t) in enumerate(zip(order, t_cells)):
    t_in = max(0.3, (t_cells[k - 1] + 0.05) if k else t - 0.9)
    t_in = min(t_in, t - 0.45)
    t_out = t_cells[k + 1] - 0.45 if k + 1 < len(order) else wk_corner - 0.1
    inputs = (ring(gx(c), gy(r - 1), GCW, GRH, LIME, 2) + ring(gx(c - 1), gy(r), GCW, GRH, LIME, 2)
              + arrow(gcx(c), gy(r) - 2, gcx(c), gy(r) + 14, LIME, 2.6, 7)
              + arrow(gx(c) - 2, gcy(r), gx(c) + 14, gcy(r), LIME, 2.6, 7))
    wk.append(flash(inputs, t_in, t_out))
    final = (r, c) == (GR - 1, GC - 1)
    wk.append(gcell(r, c, GRID[r][c], "hit" if final else "on", cls="pop", d=t, fs=17))
    reads.append(f"{GRID[r - 1][c]} + {GRID[r][c - 1]} = {GRID[r][c]}")
wk.append(f'<rect class="fade" style="--d:{t_cells[0] - 0.9:.2f}s" x="40" y="236" width="280" height="48" rx="12" fill="{P}"/>')
wk.append(txt(180, 254, "above + left", 13, MUT, cls="fade", d=t_cells[0] - 0.9))
wk.append(swap_text(180, 276, [""] + reads, [0.3] + [t - 0.4 for t in t_cells], fs=18, fill=LW, final_fill=LIME))
wk.append(g("pop", wk_corner, ring(gx(GC - 1), gy(GR - 1), GCW, GRH, LIME, 3)))
WALK_END = t_cells[-1]
figs["Walk"] = "\n".join(wk)

# ---------- Save space: only one row ----------
C = card("Only one row")
or_keep = at(C, "keep a single row")
or_cell, or_add = at(C, "a cell still holds"), at(C, "add the two")
P1 = after(C, "after one pass the row reads", ["one", "two", "three", "four", "five"])
P2 = after(C, "after two passes", ["one", "three", "six", "ten", "fifteen"])
P3 = after(C, "after three passes", ["one", "four", "ten", "twenty", "thirty"])
assert P1[0] < P1[-1] < P2[0] < P2[-1] < P3[0], (P1, P2, P3)
upd_t = {}
for p, PT in enumerate([P1, P2, P3], 1):
    for c in range(1, N):
        upd_t[(p, c)] = PT[c]
assert [(p, c) for p, c, *_ in UPDATES] == sorted(upd_t, key=lambda k: (k[0], k[1]))
RY0, RH = 98, 44
orw = [txt(180, 30, "", 14)]
orw.append(swap_text(180, 30, ["", "start: row one of the grid", "after pass 1: row two", "after pass 2: row three", "after pass 3: row four"],
                     [0.3, or_keep, P1[0] - 0.3, P2[0] - 0.3, P3[0] - 0.3], fs=15, fill=LW, final_fill=LIME, code=False))
orw.append(g("fade", 0.3, "".join(f'<rect x="{gx(c)}" y="{RY0}" width="{GCW}" height="{RH}" rx="5" fill="{LW}"/>' for c in range(GC))))
orw.append(txt(gx(0) - 2, RY0 + RH + 18, "the one row", 13, MUT, anchor="start", cls="fade", d=0.3))
trace = row_trace(M, N)
for c in range(N):
    vals = [1] + [trace[p][c] for p in (1, 2, 3)] if c else [1]
    times = [or_keep + 0.05 * c] + ([upd_t[(p, c)] for p in (1, 2, 3)] if c else [])
    orw.append(swap_text(gcx(c), RY0 + RH / 2 + 7, [str(v) for v in vals], times, fs=20, fill=G, final_fill=G))
reads_ = []
for k, (p, c, old, left, new) in enumerate(UPDATES):
    t = upd_t[(p, c)]
    orw.append(flash(hop(gcx(c - 1) + 4, RY0 - 4, gcx(c) - 6, RY0 - 4, 22, LIME, 2.6, 7), t - 0.4, t + 0.15))
    reads_.append(f"{old} + {left} = {new}")
orw.append(f'<rect class="fade" style="--d:{or_cell:.2f}s" x="40" y="190" width="280" height="62" rx="12" fill="{P}"/>')
orw.append(txt(180, 210, "old value + new left cell", 13, MUT, cls="fade", d=or_cell))
orw.append(swap_text(180, 238, [""] + reads_, [0.3] + [upd_t[(p, c)] - 0.4 for p, c, *_ in UPDATES], fs=20, fill=LW, final_fill=LIME))
figs["OneRow"] = "\n".join(orw)

# ---------- The code ----------
code_lines = source_lines("unique_paths")
figs["Code"] = (code_window(code_lines, y0=14, fs=15, lh=32, hl=(1, 4)) + "\n"
                + caption("unique_paths(4, 5) returns 35", 2.2, y=268, color=MUT, fs=14))

# ---------- Another view: choose which moves go down ----------
C = card("Or count the orders")
cm_moves, cm_pick, cm_choose = at(C, "that is seven moves"), at(C, "decided by which"), at(C, "choosing three of seven")
cm_num, cm_den, cm_ten, cm_35 = (at(C, "seven times six times five"), at(C, "three times two times one"),
                                 at(C, "two hundred ten"), at(C, "which is thirty five"))
SW, SH, SG, SX0, SY0 = 40, 34, 4, 28, 52
cm = [txt(180, 24, "4 rows, 5 columns: 3 moves down, 4 moves right", 13, MUT, cls="fade", d=0.3)]
for i in range(7):
    cm.append(txt(SX0 + i * (SW + SG) + SW / 2, SY0 - 6, str(i + 1), 13, MUT, cls="fade", d=cm_moves))
    cm.append(g("fade", cm_moves, f'<rect x="{SX0 + i * (SW + SG)}" y="{SY0}" width="{SW}" height="{SH}" rx="5" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'))
choices = [(1, 3, 5), (0, 1, 2), (4, 5, 6)]
ch_t = [cm_pick + 0.3, cm_pick + 1.5, cm_pick + 2.7]
for j, (downs, t) in enumerate(zip(choices, ch_t)):
    layer = ""
    for i in range(7):
        isd = i in downs
        layer += cell(SX0 + i * (SW + SG), SY0, SW, SH, "D" if isd else "R", "hit" if isd else "on", 16)
    el = g("fade", t, layer)
    cm.append(g("out", ch_t[j + 1] - 0.1, el) if j + 1 < len(ch_t) else el)
cm.append(txt(180, 112, "each choice of 3 slots is one path", 13, LIME, cls="fade", d=cm_pick + 0.3))
cm.append(bold(110, 154, "7 × 6 × 5", 17, LW, cls="fade", d=cm_num, code=True))
cm.append(g("fade", cm_num, f'<line x1="56" y1="164" x2="164" y2="164" stroke="{LW}" stroke-width="2"/>'))
cm.append(bold(110, 184, "3 × 2 × 1", 17, LW, cls="fade", d=cm_den, code=True))
cm.append(bold(232, 176, "= 210 / 6", 17, LW, cls="fade", d=cm_ten, code=True))
cm.append(bold(318, 176, "= 35", 20, LIME, cls="fade", d=cm_35, code=True))
cm_code = code_window(source_lines("paths_comb"), y0=214, fs=13, lh=20, d0=cm_choose)
cm.append(cm_code)
figs["ChooseMoves"] = "\n".join(x for x in cm if x)

# ---------- The cost ----------
C = card("From a billion")
cs_plain, cs_table, cs_row = at(C, "over one point two billion"), at(C, "two hundred fifty six"), at(C, "keeps only seventeen")
cs_grow = at(C, "the work grows")


def bar_w(v):
    return max(3, round(328 * v / CALLS_17))


cs = [txt(180, 26, "work for a 17 by 17 grid, to scale", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(16, 56, "plain recursion", 13, MUT, anchor="start", cls="fade", d=cs_plain - 0.3),
      f'<rect class="grow" style="--d:{cs_plain:.2f}s" x="16" y="64" width="328" height="24" rx="5" fill="{CORAL}"/>',
      txt(344, 108, f"{CALLS_17:,} calls", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=cs_plain + 0.9),
      txt(16, 140, "the table", 13, MUT, anchor="start", cls="fade", d=cs_table - 0.3),
      f'<rect class="grow" style="--d:{cs_table:.2f}s" x="16" y="148" width="{bar_w(ADDS_17)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 166, f"{ADDS_17} additions, 289 cells kept", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_table + 0.3),
      txt(16, 204, "one row", 13, MUT, anchor="start", cls="fade", d=cs_row - 0.3),
      f'<rect class="grow" style="--d:{cs_row:.2f}s" x="16" y="212" width="{bar_w(ADDS_17)}" height="24" rx="1.5" fill="{LIME}"/>',
      txt(28, 230, f"{ADDS_17} additions, 17 numbers kept", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=cs_row + 0.3),
      caption("The work grows with the number of cells.", cs_grow, y=274, fs=14)]
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: start at the second cell ----------
C = card("Start each pass")
so_every, so_neg, so_four, so_true = at(C, "loop over every cell"), at(C, "position minus one"), at(C, "that gives four"), at(C, "the true answer")
PW, PH = 160, 258
PX = [12, 188]
so = []
for px, label, col in [(PX[0], "range(n)", CORAL), (PX[1], "range(1, n)", LIME)]:
    so.append(f'<rect x="{px}" y="14" width="{PW}" height="{PH}" rx="12" fill="{P}" stroke="{col}" stroke-width="2"/>')
    so.append(bold(px + PW / 2, 40, label, 15, col, code=True, cls="fade", d=0.3))
    so.append(txt(px + PW / 2, 60, "2 rows, 3 columns", 13, MUT, cls="fade", d=0.3))


def row3(px, y, vals, d, states, label=None):
    x0 = px + (PW - (3 * 40 + 2 * 4)) / 2
    body = "".join(cell(x0 + i * 44, y, 40, 34, v, s, 17) for i, (v, s) in enumerate(zip(vals, states)))
    if label:
        body += txt(px + PW / 2, y - 6, label, 12, MUT)
    return g("fade", d, body)


lx, rx = PX[0] + PW / 2, PX[1] + PW / 2
so.append(row3(PX[0], 92, [1, 1, 1], 0.4, ["on"] * 3, "before"))
so.append(row3(PX[1], 92, [1, 1, 1], 0.4, ["on"] * 3, "before"))
so.append(g("fade", so_every, arrow(lx, 130, lx, 150, CORAL, 2.4, 6) + txt(lx + 14, 144, "one pass", 13, CORAL, anchor="start")))
so.append(row3(PX[0], 170, [2, 3, 4], so_every + 0.3, ["bad", "bad", "bad"], "after"))
so.append(g("fade", so_neg, bold(lx, 226, "row[0] += row[-1]", 13, CORAL, code=True) + txt(lx, 244, "-1 is the last cell", 12, MUT)))
so.append(g("pop", so_four, g("shake", so_four + 0.3, bold(lx, 266, "returns 4 ✗", 16, CORAL, code=True))))
so.append(g("fade", so_true - 0.3, arrow(rx, 130, rx, 150, LIME, 2.4, 6) + txt(rx + 14, 144, "one pass", 13, LIME, anchor="start")))
so.append(row3(PX[1], 170, [1, 2, 3], so_true, ["on", "on", "hit"], "after"))
so.append(g("fade", so_true + 0.4, txt(rx, 226, "starts at the second cell", 12, MUT)))
so.append(g("pop", so_true + 0.9, bold(rx, 266, "returns 3 ✓", 16, LIME, code=True)))
figs["StartAtOne"] = "\n".join(so)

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

# the code on the card must match the tested file line for line
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings", "; walk ends", round(WALK_END, 2))

if os.environ.get("UP_DEBUG"):
    print("walk", [round(t, 1) for t in t_cells], "corner", round(wk_corner, 1))
    print("onerow", [round(t, 1) for t in sorted(upd_t.values())], round(or_keep, 1))
    print("q", round(q_rule, 1), round(q_here, 1), "po", [round(x, 1) for x in (po_add, po_each, po_so, po_stop)])
