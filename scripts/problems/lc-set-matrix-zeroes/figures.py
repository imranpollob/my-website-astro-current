"""Generate the lc-set-matrix-zeroes short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-set-matrix-zeroes/figures.py src/components/shorts/figures/lc-set-matrix-zeroes
Walk timings come from public/shorts/lc-set-matrix-zeroes/audio/manifest.json when it exists;
before narration they are estimated from word positions. SMZ_YAML points at another copy of the YAML.
"""
import copy, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (marks, set_zeroes, set_zeroes_as_you_go, set_zeroes_copy, set_zeroes_edges_early,  # noqa: E402
                      set_zeroes_no_flags, set_zeroes_notes, zeroed_by_notes)

OUT = sys.argv[1]
SLUG = "lc-set-matrix-zeroes"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

# ---------- the examples and every grid the figures show, all computed by the tested code ----------
A = [[6, 2, 5, 3, 8], [4, 0, 7, 9, 1], [3, 8, 2, 5, 6], [9, 1, 4, 0, 7]]
A_OUT = [[6, 0, 5, 0, 8], [0, 0, 0, 0, 0], [3, 0, 2, 0, 6], [0, 0, 0, 0, 0]]
B = [[5, 0, 6, 2], [0, 4, 8, 3], [7, 1, 9, 5]]
B_OUT = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 9, 5]]
ZEROS_A = [(r, c) for r in range(4) for c in range(5) if A[r][c] == 0]
assert ZEROS_A == [(1, 1), (3, 3)]
ZR = sorted({r for r, _ in ZEROS_A}); ZC = sorted({c for _, c in ZEROS_A})
for f in (set_zeroes_copy, set_zeroes_notes, set_zeroes):
    _m = copy.deepcopy(A); f(_m); assert _m == A_OUT, f.__name__
    _m = copy.deepcopy(B); f(_m); assert _m == B_OUT, f.__name__
WILD = copy.deepcopy(A); set_zeroes_as_you_go(WILD)
assert WILD == [[6, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
NOFLAG = copy.deepcopy(B); set_zeroes_no_flags(NOFLAG)
assert NOFLAG == [[5, 0, 6, 2], [0, 0, 0, 0], [7, 0, 9, 5]]
EARLY = copy.deepcopy(B); set_zeroes_edges_early(EARLY)
assert EARLY == [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
MARKS = marks(A)
assert MARKS == [(1, 0), (0, 1), (3, 0), (0, 3)]
AFTER_MARKS = copy.deepcopy(A)
for (_r, _c) in MARKS:
    AFTER_MARKS[_r][_c] = 0
assert AFTER_MARKS == [[6, 0, 5, 0, 8], [0, 0, 7, 9, 1], [3, 8, 2, 5, 6], [0, 1, 4, 0, 7]]
WIPES = zeroed_by_notes(AFTER_MARKS)
assert WIPES == [(1, 1), (1, 2), (1, 3), (1, 4), (2, 1), (2, 3), (3, 1), (3, 2), (3, 3), (3, 4)]
_m = copy.deepcopy(AFTER_MARKS)
for (_r, _c) in WIPES:
    _m[_r][_c] = 0
assert _m == A_OUT  # both flags are no, so the edges are already right


# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("SMZ_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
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


# ---------- helpers (from the two-pointers, valid-palindrome and rotate-image templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def caption(text, d, y=284, color=LIME, fs=15):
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
        assert len(t) * fs * 0.55 < 340, t
        el = f'<text class="fade" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{col}">{esc(t)}</text>'
        if k < len(items) - 1:
            el = g("out", items[k + 1][1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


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
def geo(x0, y0, cs, gap, rows, cols):
    return dict(x0=x0, y0=y0, cs=cs, gap=gap, rows=rows, cols=cols,
                w=cols * cs + (cols - 1) * gap, h=rows * cs + (rows - 1) * gap)


def gpos(gg, r, c):
    return gg["x0"] + c * (gg["cs"] + gg["gap"]), gg["y0"] + r * (gg["cs"] + gg["gap"])


def fsz(gg):
    return max(12, round(gg["cs"] * 0.42))


def gtok(gg, r, c, v, state="on", cls="", d=None):
    x, y = gpos(gg, r, c)
    return cell(x, y, gg["cs"], gg["cs"], v, state, fsz(gg), cls, d)


def ggrid(gg, vals, states=None, state="on"):
    out = []
    for r in range(gg["rows"]):
        for c in range(gg["cols"]):
            out.append(gtok(gg, r, c, vals[r][c], states[r][c] if states else state))
    return "\n".join(out)


def sc(gg, r, c, v, state, *changes):
    """One cell that changes over time: starts as (v, state); each change is (v, state, time) and replaces the layer before."""
    layers = [(v, state, None)] + sorted(changes, key=lambda t: t[2])
    parts = []
    for k, (vv, st, t) in enumerate(layers):
        el = gtok(gg, r, c, vv, st, "fade" if t is not None else "", t)
        if k < len(layers) - 1:
            el = g("out", layers[k + 1][2] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def ring(gg, r, c, d, color=LIME, cls="pop", dash=None):
    x, y = gpos(gg, r, c)
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x - 4:g}" y="{y - 4:g}" width="{gg["cs"] + 8}" height="{gg["cs"] + 8}" rx="9" '
            f'fill="none" stroke="{color}" stroke-width="2.5"{ds}/>')


def band(gg, kind, i, d, color=LIME, cls="fade", op=0.28):
    if kind == "row":
        x, y = gpos(gg, i, 0); w, h = gg["w"], gg["cs"]
    else:
        x, y = gpos(gg, 0, i); w, h = gg["cs"], gg["h"]
    return f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="8" fill="{color}" opacity="{op}"/>'


def region(gg, r0, c0, d, color=MUT, cls="fade"):
    """A dashed outline around rows r0.. and columns c0.. (the inside of the grid)."""
    x, y = gpos(gg, r0, c0)
    w = gg["x0"] + gg["w"] - x; h = gg["y0"] + gg["h"] - y
    return (f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x - 4:g}" y="{y - 4:g}" width="{w + 8:g}" height="{h + 8:g}" rx="10" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-dasharray="6 5"/>')


def track(stops, times, make):
    """stops: top-left positions the element passes through, in time order. times[k]: when it slides from stops[k] to stops[k+1].
    make(x, y) draws the element with its top-left at (x, y); it is drawn at the last stop and slides in from the earlier ones."""
    x, y = stops[-1]
    el = make(x, y)
    for k in range(len(times) - 1, -1, -1):
        dx, dy = stops[k][0] - stops[k + 1][0], stops[k][1] - stops[k + 1][1]
        el = f'<g class="move" style="--d:{times[k]:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{el}</g>'
    return el


def scan_ring(gg, cells, times, color=LIME, d0=0.2):
    """A ring that appears on cells[0] at d0 and jumps to cells[k+1] at times[k]."""
    stops = [gpos(gg, r, c) for r, c in cells]
    def make(x, y):
        return (f'<rect x="{x - 4:g}" y="{y - 4:g}" width="{gg["cs"] + 8}" height="{gg["cs"] + 8}" rx="9" fill="none" '
                f'stroke="{color}" stroke-width="3"/>')
    return g("fade", d0, track(stops, times, make))


def chip(x, y, w, h, label, value, d, color=LIME, vd=None):
    """A flag box: a label and a value that can change at time vd."""
    out = (f'<g class="up" style="--d:{d:.2f}s"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{P}" stroke="{MID}" stroke-width="2"/>'
           f'<text x="{x + 12}" y="{y + h / 2 + 5:g}" font-size="13" fill="{MUT}">{esc(label)}</text></g>')
    if vd is None:
        out += txt(x + w - 12, y + h / 2 + 5, value, 14, color, "end", ' font-weight="600"', "fade", d + 0.2)
    else:
        out += g("out", vd - 0.05, txt(x + w - 12, y + h / 2 + 5, "?", 14, MUT, "end", ' font-weight="600"', "fade", d + 0.2))
        out += txt(x + w - 12, y + h / 2 + 5, value, 14, color, "end", ' font-weight="600"', "fade", vd)
    return out


def barrow(y, label, frac, color, d, valtext, w=328, minw=4):
    bw = max(minw, w * frac)
    return "\n".join([txt(16, y, label, 13, MUT, anchor="start", cls="fade", d=d),
                      f'<rect class="grow" style="--d:{d + 0.1:.2f}s" x="16" y="{y + 6}" width="{bw:g}" height="22" rx="4" fill="{color}"/>',
                      txt(16 + min(bw, w) + (6 if bw < w - 120 else -8), y + 23, valtext, 14, color if bw < w - 120 else INK, "start" if bw < w - 120 else "end", ' font-weight="600"', "fade", d + 0.8)])


figs = {}
INSIDE = [(r, c) for r in range(1, 4) for c in range(1, 5)]

# ---------- Cover: the grid and its answer, no technique ----------
CL, CR = geo(14, 90, 28, 3, 4, 5), geo(194, 90, 28, 3, 4, 5)
sa = [["bad" if A[r][c] == 0 else "on" for c in range(5)] for r in range(4)]
so = [["bad" if A[r][c] == 0 else ("off" if A_OUT[r][c] == 0 else "on") for c in range(5)] for r in range(4)]
cv = [txt(CL["x0"] + CL["w"] / 2, 74, "the grid", 14, MUT, cls="fade", d=0.1),
      txt(CR["x0"] + CR["w"] / 2, 74, "the answer", 14, MUT, cls="fade", d=1.0),
      g("up", 0.2, ggrid(CL, A, states=sa)),
      f'<path d="M172 150 H186" stroke="{MUT}" stroke-width="3" stroke-linecap="round"/><path d="M188 150 l-8 -7 v14 z" fill="{MUT}"/>',
      g("up", 1.2, ggrid(CR, A_OUT, states=so)),
      txt(CL["x0"] + CL["w"] / 2, 232, "two zeros", 13, CORAL, cls="fade", d=2.0),
      txt(CR["x0"] + CR["w"] / 2, 232, "their lines wiped", 13, LIME, cls="fade", d=2.0)]
figs["Cover"] = "\n".join(cv)

# ---------- The problem: two zeros wipe their lines ----------
c = card("A zero wipes out")
GB = geo(55, 34, 48, 5, 4, 5)
t1 = at(c, "the zero in row one column one", 0)
t1w = at(c, "wipes out its whole row", 0) + 0.2
t2 = at(c, "the zero in row three column three", 0)
t2w = at(c, "does the same", 0)
t_only = at(c, "only the zeros we start with count", 0)
wipe_t = {}
for (zr, zc), tw in zip(ZEROS_A, (t1w, t2w)):
    for r in range(4):
        for cc in range(5):
            if r == zr or cc == zc:
                wipe_t[(r, cc)] = min(wipe_t.get((r, cc), 99), tw)
pr = [band(GB, "row", 1, t1w), band(GB, "col", 1, t1w), band(GB, "row", 3, t2w), band(GB, "col", 3, t2w)]
for r in range(4):
    for cc in range(5):
        if A[r][cc] == 0:
            pr.append(sc(GB, r, cc, 0, "bad"))
        elif (r, cc) in wipe_t:
            pr.append(sc(GB, r, cc, A[r][cc], "on", (0, "off", wipe_t[(r, cc)])))
        else:
            pr.append(sc(GB, r, cc, A[r][cc], "on"))
pr.append(ring(GB, 1, 1, t1, CORAL)); pr.append(ring(GB, 3, 3, t2, CORAL))
pr.append(status(180, 266, [("the grid has two zeros", 0.3, MUT), ("zero at row 1, column 1", t1, CORAL), ("its row and column become 0", t1w, LW),
                            ("zero at row 3, column 3", t2, CORAL), ("again, its row and column", t2w, LW)], fs=14))
pr.append(caption("Only the starting zeros count.", t_only, y=286))
figs["TheProblem"] = "\n".join(pr)

# ---------- The rules ----------
c = card("Up to forty thousand")
rules = [("1 to 200 rows and columns", "up to 40,000 numbers: time is no worry", 0.3, False),
         ("any whole number, big or small", "no value is free to use as a mark", at(c, "any whole number can appear", 0), False),
         ("the grid itself must change", "extra memory counts", at(c, "the grid itself must change", 0), True)]
ru = []
for k, (a, b, d, hot) in enumerate(rules):
    y = 14 + k * 84
    stroke = f' stroke="{CORAL}" stroke-width="2"' if hot else ""
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"{stroke}/>'
              f'<text x="24" y="{y + 30}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 54}" font-size="14" fill="{CORAL if hot else LIME}">→ {esc(b)}</text></g>')
ru.append(caption("The rule is about memory, not time.", end_of(c), y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: wipe as you scan ----------
c = card("What if we wipe")
t_row = at(c, "go row by row", 0)
t_zero = at(c, "at the first zero", 0)
t_w1 = at(c, "wipe its row and column at once", 0)
t_new = at(c, "now the scan meets the zeros", 0)
t_w2 = at(c, "each wipes its own row", 0)
t_end = end_of(c)
w1 = {(r, cc) for r in range(4) for cc in range(5) if r == 1 or cc == 1}
ws = [scan_ring(GB, [(0, 0), (1, 1), (1, 2)], [t_zero, t_new], d0=t_row)]
for r in range(4):
    for cc in range(5):
        v = A[r][cc]
        if (r, cc) == (1, 1):
            ws.append(sc(GB, r, cc, 0, "bad"))
        elif (r, cc) == (0, 0):
            ws.append(sc(GB, r, cc, v, "on"))
        elif (r, cc) in w1:
            ws.append(sc(GB, r, cc, v, "on", (0, "off", t_w1)))
        else:
            ws.append(sc(GB, r, cc, v, "on", (0, "bad", t_w2 + 0.12 * (r + cc))))
ws.append(status(180, 266, [("scan row by row", t_row, MUT), ("a zero: wipe its row and column", t_zero, LW),
                            ("the scan meets the new zeros", t_new, CORAL), ("each one wipes more", t_w2, CORAL)], fs=14))
ws.append(caption("Wrong: only the 6 is left.", t_w2 + 1.4, y=286, color=CORAL))
figs["WipeAsYouScan"] = "\n".join(ws)

# ---------- Think first: what to remember ----------
c = card("What must we remember")
GS = geo(14, 34, 34, 4, 4, 5)
t_two = at(c, "only two facts", 0)
t_one = at(c, "two zeros in one row", 0)
t_later = at(c, "collect facts first", 0)
wr = [band(GS, "row", 1, t_two, op=0.3), band(GS, "col", 1, t_two, op=0.3), band(GS, "row", 3, t_two + 0.6, op=0.3), band(GS, "col", 3, t_two + 0.6, op=0.3)]
wr.append(ggrid(GS, A, states=sa))
chips = [("row 1", t_two + 0.2), ("column 1", t_two + 0.4), ("row 3", t_two + 0.8), ("column 3", t_two + 1.0)]
wr.append(txt(280, 54, "facts to keep", 13, MUT, cls="fade", d=t_two))
for k, (lab, d) in enumerate(chips):
    y = 66 + k * 38
    wr.append(g("up", d, f'<rect x="216" y="{y}" width="128" height="30" rx="8" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
                         f'<text x="280" y="{y + 20}" text-anchor="middle" font-size="14" font-weight="600" fill="{LIME}">{lab}</text>'))
GM = geo(14, 212, 34, 4, 1, 5)
wr.append(g("up", t_one, "\n".join(gtok(GM, 0, cc, 0 if cc in (1, 3) else A[0][cc] , "bad" if cc in (1, 3) else "on") for cc in range(5))
                         + txt(212, 232, "two zeros, one row", 13, MUT, anchor="start", cls="fade", d=t_one + 0.2)))
wr.append(g("fade", t_one + 0.6, txt(212, 252, "= one fact: the row", 13, LIME, anchor="start", extra=' font-weight="600"')))
wr.append(caption("Collect the facts first, wipe later.", t_later, y=286))
figs["WhatToRemember"] = "\n".join(wr)

# ---------- The obvious way: scan a copy ----------
c = card("Scan a copy")
SL, SR = geo(10, 74, 30, 3, 4, 5), geo(188, 74, 30, 3, 4, 5)
t_copy = at(c, "make a copy of the grid", 0)
t_scan = at(c, "scan the copy row by row", 0)
t_z1 = at(c, "whenever the copy shows a zero", 0)
t_wp = at(c, "wipe that row and column", 0)
t_nev = at(c, "the copy never changes", 0)
t_z2 = max(t_wp + 1.0, t_z1 + 1.0)
sc_ = [txt(SL["x0"] + SL["w"] / 2, 62, "the grid", 14, LW, cls="fade", d=0.1),
       txt(SR["x0"] + SR["w"] / 2, 62, "the copy", 14, MUT, cls="fade", d=t_copy),
       band(SL, "row", 1, t_wp), band(SL, "col", 1, t_wp), band(SL, "row", 3, t_z2 + 0.4), band(SL, "col", 3, t_z2 + 0.4)]
for r in range(4):
    for cc in range(5):
        if A[r][cc] == 0:
            sc_.append(sc(SL, r, cc, 0, "bad"))
        elif (r, cc) in wipe_t:
            tw = t_wp if (r == 1 or cc == 1) else t_z2 + 0.4
            sc_.append(sc(SL, r, cc, A[r][cc], "on", (0, "off", tw)))
        else:
            sc_.append(sc(SL, r, cc, A[r][cc], "on"))
sc_.append(g("slide2", t_copy, ggrid(SR, A, states=sa)))
sc_.append(scan_ring(SR, [(0, 0), (1, 1), (3, 3)], [t_z1, t_z2], color=LIME, d0=t_scan))
sc_.append(status(180, 232, [("make a copy", t_copy, MUT), ("scan the copy", t_scan, LW), ("a zero in the copy ...", t_z1, LW),
                             ("... wipe its row and column", t_wp, LIME), ("the next zero in the copy", t_z2, LW), ("the same again", t_z2 + 0.4, LIME)], fs=14))
sc_.append(caption("The copy never changes.", max(t_nev, t_z2 + 1.4), y=270))
figs["ScanTheCopy"] = "\n".join(sc_)

# ---------- The cost of the copy ----------
c = card("It works, but it holds")
t_a = at(c, "the copy holds as many numbers", 0)
t_b = at(c, "at two hundred by two hundred", 0)
t_f = at(c, "and all we needed was a few facts", 0)
figs["CopyCost"] = "\n".join([
    txt(180, 28, "a grid of 200 by 200 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    barrow(62, "the grid itself", 1.0, LW, 0.3, "40,000"),
    barrow(122, "the copy: extra memory", 1.0, CORAL, t_a, "40,000 more"),
    barrow(182, "what we need: which lines to wipe", 0.0, LIME, t_f, "a few facts"),
    caption("Almost all of the copy is wasted.", t_f + 1.2, y=282),
])

# ---------- The key idea: notes ----------
c = card("Keep notes")
GN = geo(72, 62, 44, 5, 4, 5)


def notes_layer(gg, lit_rows, lit_cols, t_lit, t_show, label=True, lit_extra=None):
    """Row notes to the left of the grid and column notes above it; the lit ones show 'yes' from t_lit."""
    out = []
    for r in range(gg["rows"]):
        x, y = gpos(gg, r, 0)
        out.append(g("fade", t_show, f'<rect x="{gg["x0"] - 50}" y="{y:g}" width="40" height="{gg["cs"]}" rx="6" fill="{MID}"/>'
                                     f'<text x="{gg["x0"] - 30}" y="{y + gg["cs"] / 2 + 5:g}" text-anchor="middle" font-size="13" fill="{MUT}">no</text>'))
        if r in lit_rows:
            d = t_lit[("r", r)]
            out.append(g("pop", d, f'<rect x="{gg["x0"] - 50}" y="{y:g}" width="40" height="{gg["cs"]}" rx="6" fill="{LIME}"/>'
                                   f'<text x="{gg["x0"] - 30}" y="{y + gg["cs"] / 2 + 5:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">yes</text>'))
    for cc in range(gg["cols"]):
        x, y = gpos(gg, 0, cc)
        out.append(g("fade", t_show, f'<rect x="{x:g}" y="{gg["y0"] - 36}" width="{gg["cs"]}" height="26" rx="6" fill="{MID}"/>'
                                     f'<text x="{x + gg["cs"] / 2:g}" y="{gg["y0"] - 18}" text-anchor="middle" font-size="13" fill="{MUT}">no</text>'))
        if cc in lit_cols:
            d = t_lit[("c", cc)]
            out.append(g("pop", d, f'<rect x="{x:g}" y="{gg["y0"] - 36}" width="{gg["cs"]}" height="26" rx="6" fill="{LIME}"/>'
                                   f'<text x="{x + gg["cs"] / 2:g}" y="{gg["y0"] - 18}" text-anchor="middle" font-size="14" font-weight="600" fill="{G}">yes</text>'))
    if label:
        out.append(txt(gg["x0"] - 30, gg["y0"] - 8, "rows", 12, MUT, cls="fade", d=t_show))
        out.append(txt(gg["x0"] + gg["w"] / 2, gg["y0"] - 44, "column notes", 12, MUT, cls="fade", d=t_show))
    return "\n".join(out)


t_idea = at(c, "the idea is to keep notes", 0)
t_per = at(c, "one note for each row", 0)
t_says = at(c, "a note says whether that line", 0)
t_once = at(c, "scan once to write the notes", 0)
lit_t = {("r", 1): t_says, ("c", 1): t_says + 0.2, ("r", 3): t_says + 0.5, ("c", 3): t_says + 0.7}
ki = [g("up", 0.2, ggrid(GN, A, states=sa)), notes_layer(GN, (1, 3), (1, 3), lit_t, t_per, label=True),
      status(180, 276, [("one note per row and per column", t_per, LW), ("yes: this line must be wiped", t_says, LIME)], fs=14),
      caption("Scan once to write notes, then wipe.", t_once, y=294 - 4, fs=14)]
figs["KeyIdea"] = "\n".join(ki)

# ---------- Walk 1 (rung two): scan to write notes, then wipe ----------
c = card("Scan to write notes")
t_s = at(c, "scan the grid once", 0)
t_n1 = at(c, "the zero in row one column one", 0)
t_l1 = at(c, "lights the notes for row one", 0)
t_n2 = at(c, "the zero in row three column three", 0)
t_l2 = at(c, "lights its two notes", 0)
t_v = at(c, "now visit every cell", 0)
t_if = at(c, "if its row note", 0)
lit_t = {("r", 1): t_l1, ("c", 1): t_l1 + 0.2, ("r", 3): t_l2, ("c", 3): t_l2 + 0.2}
wn = [notes_layer(GN, (1, 3), (1, 3), lit_t, 0.1), scan_ring(GN, [(0, 0), (1, 1), (3, 3)], [t_n1, t_n2], d0=t_s)]
order = [(r, cc) for r in range(4) for cc in range(5) if A_OUT[r][cc] == 0 and A[r][cc] != 0]
tv = {p: t_if + 0.15 * k for k, p in enumerate(order)}
for r in range(4):
    for cc in range(5):
        if A[r][cc] == 0:
            wn.append(sc(GN, r, cc, 0, "bad"))
        elif (r, cc) in tv:
            wn.append(sc(GN, r, cc, A[r][cc], "on", (0, "off", tv[(r, cc)])))
        else:
            wn.append(sc(GN, r, cc, A[r][cc], "on"))
wn.append(status(180, 276, [("scan once: find the zeros", t_s, MUT), ("zero at row 1, column 1: two notes", t_n1, LW),
                            ("zero at row 3, column 3: two notes", t_n2, LW), ("visit every cell", t_v, LW),
                            ("a lit note: the cell becomes 0", t_if, LIME)], fs=14))
figs["WalkNotes"] = "\n".join(wn)

# ---------- The cost of the notes ----------
c = card("The notes are small")
t_a = at(c, "notes for two hundred rows", 0)
t_b = at(c, "that is far less", 0)
t_c = at(c, "but it is still extra memory", 0)
t_d = at(c, "the grid itself may have room", 0)
figs["NotesCost"] = "\n".join([
    txt(180, 28, "extra memory, 200 by 200 grid", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    barrow(62, "a copy of the grid", 1.0, CORAL, 0.3, "40,000"),
    barrow(122, "notes: 200 rows plus 200 columns", 400 / 40000, LIME, t_a, "400"),
    g("up", t_c, f'<rect x="16" y="190" width="328" height="44" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
                 f'<text x="180" y="218" text-anchor="middle" font-size="15" font-weight="600" fill="{CORAL}">still extra memory</text>'),
    caption("Could the grid hold the notes?", t_d, y=272),
])

# ---------- One more rung: the first row and column hold the notes ----------
c = card("The first row and column can")
t_top = at(c, "each column has a cell at the top", 0)
t_st = at(c, "each row has a cell at its start", 0)
t_w0 = at(c, "write a zero there", 0)
t_nm = at(c, "that is a note", 0)
en = [band(GB, "row", 0, t_top, op=0.25), band(GB, "col", 0, t_st, op=0.25)]
for r in range(4):
    for cc in range(5):
        v = A[r][cc]; zst = "bad" if v == 0 else "on"
        if r == 0 and cc >= 1:
            en.append(sc(GB, r, cc, v, "on", (v, "hit", t_top + 0.1 * cc)))
        elif cc == 0 and r >= 1:
            en.append(sc(GB, r, cc, v, "on", (v, "hit", t_st + 0.1 * r)))
        elif (r, cc) == (0, 0):
            en.append(sc(GB, r, cc, v, "off"))
        else:
            en.append(sc(GB, r, cc, v, zst))
en.append(txt(GB["x0"] + 2 * (GB["cs"] + GB["gap"]) + 24, 24, "one note per column", 13, LIME, cls="fade", d=t_top + 0.4))
en.append(txt(180, GB["y0"] + GB["h"] + 20, "the first column: one note per row", 13, LIME, cls="fade", d=t_st + 0.4))
en.append(status(180, 284, [("write a zero in a note cell", t_w0, LW), ("zero = wipe this line", t_nm, LIME)], fs=14))
figs["EdgeNotes"] = "\n".join(en)

# ---------- Why it works: a note cell is wiped anyway ----------
c = card("A note cell is wiped anyway")
t_nc = at(c, "the note for column one", 0)
t_sits = at(c, "that cell sits in column one", 0)
t_abt = at(c, "is about to be wiped", 0)
t_cost = at(c, "so the note costs nothing", 0)
t_in = at(c, "the scan only reads the inside", 0)
fo = [band(GB, "col", 1, t_sits, CORAL, op=0.25), region(GB, 1, 1, t_in, LIME)]
for r in range(4):
    for cc in range(5):
        v = A[r][cc]
        if (r, cc) == (0, 1):
            fo.append(sc(GB, r, cc, v, "on", (0, "hit", t_cost)))
        elif cc == 1 and r > 0 and v != 0:
            fo.append(sc(GB, r, cc, v, "on", (0, "off", t_abt + 0.12 * r)))
        else:
            fo.append(sc(GB, r, cc, v, "bad" if v == 0 else "on"))
fo.append(ring(GB, 0, 1, t_nc, LIME))
fo.append(status(180, 266, [("the note for column 1", t_nc, LIME), ("it sits inside column 1", t_sits, LW),
                            ("column 1 is going to be wiped", t_abt, CORAL), ("the 2 was lost anyway: free", t_cost, LIME),
                            ("the scan reads only the dashed inside", t_in, LW)], fs=14))
figs["FollowNote"] = "\n".join(fo)

# ---------- The catch: zeros of their own on the edges ----------
c = card("The first row and column have zeros")
GE = geo(68, 36, 52, 5, 3, 4)
t_sec = at(c, "look at a second grid", 0)
t_ask = at(c, "so ask first", 0)
t_r = at(c, "does the first row hold a zero", 0)
t_cc = at(c, "does the first column", 0)
t_fl = at(c, "keep the answers as two flags", 0)
t_own = at(c, "hold zeros of their own", 0)
t_nw = at(c, "notes will be written there too", 0)
t_told = at(c, "could not be told from new notes", 0)
NOTE_CELLS = {(0, 2), (0, 3), (2, 0)}
ez = [status(180, 22, [("a second grid", t_sec, MUT), ("real zeros on the first row and column", t_own, CORAL),
                       ("notes will be written here too", t_nw, LIME), ("old zero or new note? Who can tell?", t_told, CORAL)], fs=13),
      band(GE, "row", 0, t_r, op=0.3), band(GE, "col", 0, t_cc, op=0.3)]
for r in range(3):
    for cc in range(4):
        if B[r][cc] == 0:
            ez.append(sc(GE, r, cc, 0, "bad"))
        elif (r, cc) in NOTE_CELLS:
            ez.append(sc(GE, r, cc, B[r][cc], "on", (B[r][cc], "hit", t_nw + 0.15 * len([q for q in sorted(NOTE_CELLS) if q < (r, cc)]))))
        else:
            ez.append(sc(GE, r, cc, B[r][cc], "on"))
ez.append(ring(GE, 0, 1, t_own, CORAL)); ez.append(ring(GE, 1, 0, t_own + 0.3, CORAL))
ez.append(chip(8, 218, 168, 36, "first row zero?", "yes", t_r, LIME, vd=t_r + 0.7))
ez.append(chip(184, 218, 168, 36, "first column zero?", "yes", t_cc, LIME, vd=t_cc + 0.7))
ez.append(caption("Two flags, asked before any note is written.", t_fl, y=282, fs=14))
figs["EdgeZeros"] = "\n".join(ez)

# ---------- Walk 2: the flags, then the notes ----------
c = card("First the flags")
GW = geo(60, 54, 44, 5, 4, 5)
t_fl = at(c, "both flags say no", 0)
t_ins = at(c, "scan only the inside", 0)
t_z1 = at(c, "the zero in row one column one", 0)
t_note1 = at(c, "row one column zero", 0)
t_note2 = at(c, "row zero column one", 0)
t_z2 = at(c, "the zero in row three column three", 0)
t_note3 = at(c, "writes its two notes", 0)
note_t = {(1, 0): t_note1 + 0.3, (0, 1): t_note2 + 0.3, (3, 0): t_note3 + 0.2, (0, 3): t_note3 + 0.9}
wm = [chip(8, 8, 168, 34, "first row zero?", "no", 0.2, MUT, vd=t_fl), chip(184, 8, 168, 34, "first column zero?", "no", 0.3, MUT, vd=t_fl + 0.3),
      region(GW, 1, 1, t_ins, LIME)]
for r in range(4):
    for cc in range(5):
        v = A[r][cc]
        if (r, cc) in note_t:
            wm.append(sc(GW, r, cc, v, "on", (0, "hit", note_t[(r, cc)])))
        else:
            wm.append(sc(GW, r, cc, v, "bad" if v == 0 else "on"))
wm.append(scan_ring(GW, [(1, 1), (3, 3)], [t_z2], color=CORAL, d0=t_z1))
wm.append(status(180, 280, [("flags first: both no", t_fl, MUT), ("scan only the inside", t_ins, LW),
                            ("zero at row 1, column 1", t_z1, CORAL), ("write 0 at row 1, column 0 ...", t_note1, LIME),
                            ("... and at row 0, column 1", t_note2, LIME), ("zero at row 3, column 3", t_z2, CORAL),
                            ("two more notes", t_note3, LIME)], fs=14))
figs["WalkMarks"] = "\n".join(wm)

# ---------- Walk 3: wipe the inside, edges last ----------
c = card("Wipe the inside, edges last")
t_vis = at(c, "visit the inside again", 0)
t_rule = at(c, "a cell becomes zero if the note", 0)
t_r1 = at(c, "row one goes", 0)
t_r3 = at(c, "row three goes", 0)
t_cc = at(c, "columns one and three go", 0)
t_last = at(c, "last come the flags", 0)
t_edge = at(c, "so the edges keep their notes", 0)
t_done = at(c, "and the grid is done", 0)
wipe_when = {}
for (r, cc) in WIPES:
    if AFTER_MARKS[r][cc] == 0:
        continue
    wipe_when[(r, cc)] = t_r1 + 0.2 + 0.15 * cc if r == 1 else (t_r3 + 0.2 + 0.15 * cc if r == 3 else t_cc + 0.2 + 0.2 * (0 if cc == 1 else 1))
ww = [chip(8, 8, 168, 34, "first row zero?", "no", 0.1, MUT), chip(184, 8, 168, 34, "first column zero?", "no", 0.1, MUT),
      region(GW, 1, 1, t_vis, LIME), band(GW, "row", 1, t_r1, op=0.22), band(GW, "row", 3, t_r3, op=0.22),
      band(GW, "col", 1, t_cc, op=0.22), band(GW, "col", 3, t_cc, op=0.22)]
for r in range(4):
    for cc in range(5):
        v = AFTER_MARKS[r][cc]
        base = "hit" if ((r, cc) in MARKS) else ("bad" if v == 0 else "on")
        if (r, cc) in wipe_when:
            ww.append(sc(GW, r, cc, v, base, (0, "off", wipe_when[(r, cc)])))
        else:
            ww.append(sc(GW, r, cc, v, base))
ww.append(g("out", t_r1 - 0.05, ring(GW, 2, 1, t_rule, LIME)))
ww.append(status(180, 270, [("a lit note on its row or column?", t_rule, LW), ("row 1 goes", t_r1, LIME), ("row 3 goes", t_r3, LIME),
                            ("columns 1 and 3 go", t_cc, LIME), ("last: the flags, both no", t_last, MUT),
                            ("the edges keep their notes", t_edge, LW)], fs=14))
ww.append(caption("Done: this is the answer.", t_done, y=288))
figs["WalkWipe"] = "\n".join(ww)


# ---------- The code: must match solution.set_zeroes line for line ----------
def solution_lines():
    src = open(os.path.join(HERE, "solution.py")).read().split("\n")
    i = src.index("def set_zeroes(m):")
    out = []
    for ln in src[i:]:
        if ln.startswith("def ") and ln != "def set_zeroes(m):":
            break
        out.append(ln)
    while out and not out[-1].strip():
        out.pop()
    return out


SRC = solution_lines()
assert len(SRC) == 18, len(SRC)


def colorize(line):
    """Syntax colours: keywords lime, the rest lime-white; every line is exactly the source line."""
    ind = (len(line) - len(line.lstrip(" "))) // 4
    body = line.strip()
    parts, rest = [], body
    pat = re.compile(r"\b(def|for|in|if|and|or|any|range|len)\b")
    pos = 0
    for m_ in pat.finditer(rest):
        if m_.start() > pos:
            parts.append((rest[pos:m_.start()], W))
        parts.append((m_.group(0), K))
        pos = m_.end()
    if pos < len(rest):
        parts.append((rest[pos:], W))
    merged = []
    for t, col in parts:
        if merged and not t.strip():
            merged[-1] = (merged[-1][0] + t, merged[-1][1])  # a lone space in its own tspan would collapse
        else:
            merged.append((t, col))
    return ind, merged


def code_card(a, b, cues, tail, y0=6, lh=22):
    lines = [colorize(SRC[i]) for i in range(a, b)]
    # the displayed text must be the source line, character for character
    for (ind, parts), i in zip(lines, range(a, b)):
        assert " " * (4 * ind) + "".join(t for t, _ in parts) == SRC[i], SRC[i]
    bars = []
    for k, ((x1, x2), t) in enumerate(cues):
        y = y0 + 44 + x1 * lh - 16
        rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(x2 - x1 + 1) * lh - 2}" rx="4" fill="{MID}" opacity=".9"/>'
        if k < len(cues) - 1:
            rect = g("out", cues[k + 1][1] - 0.05, rect)
        bars.append(rect)
    h = len(lines) * lh + 30
    return code_window(lines, y0=y0, lh=lh, h=h, under=bars) + "\n" + tail(y0 + h + 10)


c = card("Ask first, then write the notes")
cn = [((2, 3), at(c, "two flags are set first", 0)), ((2, 2), at(c, "one test looks along the first row", 0)),
      ((3, 3), at(c, "another looks down the first column", 0)), ((4, 6), at(c, "then the scan covers the inside only", 0)),
      ((7, 7), at(c, "it writes both notes", 0))]


def tail_notes(y):
    return g("up", end_of(c) - 0.6, f'<rect x="8" y="{y}" width="344" height="52" rx="10" fill="{P}"/>'
                                    f'<text x="24" y="{y + 22}" font-size="14" fill="{MUT}">the scan reads</text><text x="336" y="{y + 22}" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">only the inside</text>'
                                    f'<text x="24" y="{y + 42}" font-size="14" fill="{MUT}">the notes go to</text><text x="336" y="{y + 42}" text-anchor="end" font-size="14" font-weight="600" fill="{LIME}">the first row and column</text>')


figs["CodeNotes"] = code_card(0, 8, cn, tail_notes)

c = card("Wipe the inside, then the edges")
cw = [((0, 3), at(c, "the second pass wipes any inside cell", 0)), ((4, 6), at(c, "then the first row is wiped", 0)),
      ((7, 9), at(c, "then the first column", 0))]


def tail_wipe(y):
    return g("up", at(c, "the edges must come last", 0), f'<rect x="8" y="{y}" width="344" height="40" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
                                                          f'<text x="180" y="{y + 25}" text-anchor="middle" font-size="14" font-weight="600" fill="{CORAL}">edges early: every column note turns zero</text>')


figs["CodeWipe"] = code_card(8, 18, cw, tail_wipe)

# ---------- The cost, old against new ----------
c = card("Same time, almost no extra")
c_time = at(c, "all three ways visit each cell", 0)
c_copy = at(c, "the copy holds forty thousand", 0)
c_notes = at(c, "the notes hold four hundred", 0)
c_flags = at(c, "the notes in the grid hold just two flags", 0)
figs["Cost"] = "\n".join([
    txt(180, 26, "a grid of 200 by 200 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    g("up", c_time, f'<rect x="8" y="40" width="344" height="40" rx="10" fill="{P}"/><text x="24" y="65" font-size="14" fill="{MUT}">time</text>'
                    f'<text x="336" y="65" text-anchor="end" font-size="14" font-weight="600" fill="{LW}">all three: about the grid size</text>'),
    txt(16, 108, "extra memory: the copy", 13, MUT, anchor="start", cls="fade", d=c_copy),
    f'<rect class="grow" style="--d:{c_copy + 0.1:.2f}s" x="16" y="114" width="328" height="22" rx="4" fill="{CORAL}"/>',
    txt(336, 130, "40,000", 14, INK, anchor="end", extra=' font-weight="600"', cls="fade", d=c_copy + 0.8),
    txt(16, 168, "extra memory: row and column notes", 13, MUT, anchor="start", cls="fade", d=c_notes),
    f'<rect class="grow" style="--d:{c_notes + 0.1:.2f}s" x="16" y="174" width="4" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 191, "400", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_notes + 0.4),
    txt(16, 228, "extra memory: notes in the grid", 13, MUT, anchor="start", cls="fade", d=c_flags),
    f'<rect class="grow" style="--d:{c_flags + 0.1:.2f}s" x="16" y="234" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 251, "2 flags", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=c_flags + 0.4),
    caption("Bars drawn to scale.", c_flags + 1.4, y=284, color=MUT),
])

# ---------- Watch out: the two slips ----------
c = card("Ask before you write")
t_a = at(c, "wipe the first row early", 0)
t_b = at(c, "skip the flags", 0)
t_c = at(c, "both slips fail", 0)
mi = []
for y, head, line1, grid, t in [(10, "wipe the first row early", "every column note turns zero", EARLY, t_a),
                                (142, "skip the flags", "edges keep old numbers", NOFLAG, t_b)]:
    gg = geo(232, y + 26, 26, 3, 3, 4)
    st = [["bad" if grid[r][cc] != B_OUT[r][cc] else "on" for cc in range(4)] for r in range(3)]
    mi.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="122" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
                         f'<text x="22" y="{y + 28}" font-size="14" font-weight="600" fill="{CORAL}">{esc(head)}</text>'
                         f'<text x="22" y="{y + 54}" font-size="13" fill="{MUT}">{esc(line1)}</text>'
                         f'<text x="22" y="{y + 108}" font-size="13" fill="{LW}">wrong cells in coral</text>'
                         + ggrid(gg, grid, states=st)))
mi.append(caption("Right answer: only the 9 and the 5 survive.", t_c, y=284, color=LIME, fs=14))
figs["Mistakes"] = "\n".join(mi)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if NARRATED else "(estimated timings)")
