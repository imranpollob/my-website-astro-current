"""Generate the lc-surrounded-regions short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-surrounded-regions/figures.py src/components/shorts/figures/lc-surrounded-regions
Traces come from the tested solution.py. Walk timings come from the narration's word timings
(public/shorts/<slug>/audio/manifest.json) when it exists.
"""
import ast, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import mark_order, on_edge, regions, search, solve, solve_wrong_order  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-surrounded-regions"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example and everything the figures claim about it ----------
BOARD = [list(r) for r in ["XXXXXX", "XOXOXX", "XOOXOX", "XXXOOX", "OXXOXX", "XXXOXX"]]
N = 6
FINAL = [row[:] for row in BOARD]
solve(FINAL)
O_CELLS = [(r, c) for r in range(N) for c in range(N) if BOARD[r][c] == "O"]
SAFE = [(r, c) for r, c in O_CELLS if FINAL[r][c] == "O"]
TRAPPED = [(r, c) for r, c in O_CELLS if FINAL[r][c] == "X"]
MARKS = mark_order(BOARD)
REGIONS = regions(BOARD)
assert len(O_CELLS) == 10 and len(SAFE) == 6 and len(TRAPPED) == 4
assert MARKS == [(4, 0), (5, 3), (4, 3), (3, 3), (3, 4), (2, 4)]
assert [(len(c), s) for c, s in REGIONS] == [(3, False), (1, False), (5, True), (1, True)]
BIG = REGIONS[2][0]
FOUND, WALK_B = search(BOARD, 2, 4)
FOUND_A, WALK_A = search(BOARD, 1, 1)
assert FOUND and len(WALK_B) == 5 and not FOUND_A and len(WALK_A) == 3
_w = [row[:] for row in BOARD]
solve_wrong_order(_w)
assert all(v == "X" for row in _w for v in row)

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None
_fake = {}


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0, end=False):
    """Start (or end) time of the nth occurrence of phrase in a card's narration. The cover is card 1."""
    if not CARDS:  # placeholder timings before the first narration
        _fake[card] = _fake.get(card, 0) + 0.6
        return _fake[card]
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    assert len(words) == len(c["words"]), (card, len(words), len(c["words"]))
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase)
    i = hits[nth]
    return c["words"][i + len(ph) - 1][1] if end else c["words"][i][0]


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None, weight=None):
    a = (f' class="{cls}"' + (f' style="--d:{d:.2f}s"' if d is not None else "")) if cls else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}"{extra}>{esc(s)}</text>'


def g(cls, d, inner):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def between(t_in, t_out, inner):
    """Visible from t_in until t_out."""
    return g("out", t_out, g("fade", t_in, inner))


def caption(text, d, y=286, color=LIME, fs=15):
    return txt(180, y, text, fs, color, cls="fade", d=d, weight=600)


def swap_text(x, y, values, times, fs=15, fill=LIME, weight="600", colors=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        f = colors[k] if colors else fill
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if k < len(values) - 1:
            el = g("out", times[k + 1] - 0.32, el)
        parts.append(el)
    return "\n".join(parts)


def arrow(p1, p2, color, d=None, cls="fade", w=2.6, t0=10, t1=10, head=7, dash=""):
    (x1, y1), (x2, y2) = p1, p2
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    ax, ay = x1 + ux * t0, y1 + uy * t0
    bx, by = x2 - ux * t1, y2 - uy * t1
    sx, sy = bx - ux * head, by - uy * head
    px, py = -uy * head * 0.62, ux * head * 0.62
    da = f' stroke-dasharray="{dash}"' if dash else ""
    body = (f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{sx:.1f}" y2="{sy:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{da}/>'
            f'<polygon points="{bx:.1f},{by:.1f} {sx + px:.1f},{sy + py:.1f} {sx - px:.1f},{sy - py:.1f}" fill="{color}"/>')
    return g(cls, d, body) if cls else body


# ---------- the board ----------
# geometry: (x0, y0, pitch, cell size)
GEO = (62, 14, 40, 36)
LEFT, RIGHT = (11, 48, 28, 25), (184, 48, 28, 25)
KIND = {"x": (MID, MUT), "o": (LW, G), "safe": (LIME, G), "cap": (CORAL, INK)}


def xy(r, c, gm=GEO):
    return gm[0] + c * gm[2], gm[1] + r * gm[2]


def ctr(r, c, gm=GEO):
    x, y = xy(r, c, gm)
    return x + gm[3] / 2, y + gm[3] / 2


def cell(r, c, letter, kind, gm=GEO):
    x, y = xy(r, c, gm)
    s = gm[3]
    fill, ink = KIND[kind]
    fs = 17 if s > 30 else 13
    return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{6 if s > 30 else 4}" fill="{fill}"/>'
            f'<text class="code" x="{x + s / 2:g}" y="{y + s / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{letter}</text>')


def flip(r, c, letter, kind, d, gm=GEO, cls="pop"):
    return g(cls, d, cell(r, c, letter, kind, gm))


def board(rows=BOARD, gm=GEO, d=0.2, kinds=None):
    """The whole board. kinds overrides the look of single cells: (r, c) -> (letter, kind)."""
    kinds = kinds or {}
    out = []
    for r in range(N):
        for c in range(N):
            letter = rows[r][c]
            kind = "o" if letter == "O" else "x"
            letter, kind = kinds.get((r, c), (letter, kind))
            out.append(cell(r, c, letter, kind, gm))
    inner = "".join(out)
    return g("fade", d, inner) if d is not None else f"<g>{inner}</g>"


def ring(r, c, color, d, gm=GEO, cls="pop", w=3, dash=""):
    x, y = xy(r, c, gm)
    s = gm[3]
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return g(cls, d, f'<rect x="{x - 3}" y="{y - 3}" width="{s + 6}" height="{s + 6}" rx="8" fill="none" stroke="{color}" stroke-width="{w}"{da}/>')


def edge_frame(d, gm=GEO, color=LIME, label=False):
    x0, y0, p, s = gm
    w = (N - 1) * p + s
    body = f'<rect x="{x0 - 7}" y="{y0 - 7}" width="{w + 14}" height="{w + 14}" rx="11" fill="none" stroke="{color}" stroke-width="2.5" stroke-dasharray="7 5"/>'
    if label:
        body += txt(x0 + w + 36, y0 + 20, "edge", 14, color, weight=600)
    return g("fade", d, body)


def badge(r, c, n, d, gm=GEO, color=G):
    x, y = xy(r, c, gm)
    s = gm[3]
    return g("pop", d, f'<circle cx="{x + s - 4}" cy="{y + 5}" r="8.5" fill="{color}" stroke="{LW}" stroke-width="1.5"/>'
             + txt(x + s - 4, y + 9.5, str(n), 12, LW, weight=700))


figs = {}

# =============================================================== Cover
cov = [txt(LEFT[0] + 82.5, 32, "before", 14, MUT, cls="fade", d=0.2, weight=600),
       txt(RIGHT[0] + 82.5, 32, "after", 14, MUT, cls="fade", d=0.6, weight=600),
       board(gm=LEFT, d=0.2), board(gm=RIGHT, d=0.6, kinds={p: ("O", "safe") for p in SAFE})]
for k, (r, c) in enumerate(TRAPPED):
    cov.append(flip(r, c, "X", "cap", 1.3 + 0.25 * k, RIGHT))
cov.append(txt(180, 250, "4 cells captured", 16, CORAL, cls="fade", d=2.4, weight=700))
cov.append(caption("6 cells stay", 2.7, y=276, fs=16))
figs["Cover"] = "\n".join(cov)

# =============================================================== Card 2: the question
C = 2
t_touch, t_region, t_walled, t_capt = T(C, "that touch"), T(C, "form one region"), T(C, "walled in"), T(C, "is captured")
t_each, t_here = T(C, "Each of its cells"), T(C, "Here")
el = [board()]
links = []
for r, c in O_CELLS:
    for a, b in ((r + 1, c), (r, c + 1)):
        if (a, b) in O_CELLS:
            (x1, y1), (x2, y2) = ctr(r, c), ctr(a, b)
            links.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{G}" stroke-width="5" stroke-linecap="round"/>')
# join lines, drawn only across the gap between the two cells
gaps = []
for r, c in O_CELLS:
    x, y = xy(r, c)
    if (r + 1, c) in O_CELLS:
        gaps.append(f'<rect x="{x + 13}" y="{y + 31}" width="10" height="14" rx="3" fill="{LW}"/>')
    if (r, c + 1) in O_CELLS:
        gaps.append(f'<rect x="{x + 31}" y="{y + 13}" width="14" height="10" rx="3" fill="{LW}"/>')
el.append(g("fade", t_region, "".join(gaps)))
el.append(edge_frame(t_capt - 0.6, color=MUT))
for r, c in TRAPPED:
    el.append(ring(r, c, CORAL, t_walled))
for k, (r, c) in enumerate(TRAPPED):
    el.append(flip(r, c, "X", "cap", t_each + 0.25 * k))
el.append(swap_text(180, 284, ["Touching O cells: one region", "Walled in, away from the edge", "Captured: O becomes X", "2 regions, 4 cells captured"],
                    [t_touch, t_walled, t_each, t_here]))
figs["TheQuestion"] = "\n".join(el)

# =============================================================== Card 3: one edge cell saves a region
C = 3
t_five, t_one, t_saves, t_corner, t_lone, t_still = (T(C, "five cells"), T(C, "only one"), T(C, "saves all"), T(C, "A corner"),
                                                      T(C, "this lone"), T(C, "still captured"))
el = [board(), edge_frame(t_one, color=LIME)]
for k, (r, c) in enumerate(sorted(BIG)):
    el.append(ring(r, c, LW, t_five + 0.12 * k, w=2.5))
el.append(ring(5, 3, LIME, t_one + 0.2, w=4))
order_from_edge = [p for p in MARKS if p in BIG]
for k, (r, c) in enumerate(order_from_edge):
    el.append(flip(r, c, "O", "safe", t_saves + 0.25 * k))
(x1, y1), (x2, y2) = ctr(1, 3), ctr(2, 4)
cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
bad = (f'<circle cx="{cx}" cy="{cy}" r="11" fill="{CORAL}" stroke="{G}" stroke-width="2"/>'
       + txt(cx, cy + 5.5, "✗", 15, INK, weight=700))
el.append(g("fade", t_corner, g("shake", t_corner + 0.3, bad)))
el.append(ring(1, 3, CORAL, t_lone, w=4))
el.append(flip(1, 3, "X", "cap", t_still + 0.1))
el.append(swap_text(180, 284, ["One region of 5 cells", "Only 1 cell is on the edge", "It saves all 5", "A corner touch is no link", "Still captured"],
                    [t_five, t_one, t_saves, t_corner, t_still], colors=[LIME, LIME, LIME, CORAL, CORAL]))
figs["EdgeSaves"] = "\n".join(el)

# =============================================================== Card 4: rules
C = 4
t1, t2, t3 = T(C, "Each side"), T(C, "You must"), T(C, "A board with")


def panel(y):
    return f'<rect x="8" y="{y}" width="344" height="86" rx="12" fill="{P}"/>'


r1 = [panel(8)]
for k in range(6):
    r1.append(f'<line x1="{24 + k * 10}" y1="24" x2="{24 + k * 10}" y2="74" stroke="{MID}" stroke-width="2"/><line x1="24" y1="{24 + k * 10}" x2="74" y2="{24 + k * 10}" stroke="{MID}" stroke-width="2"/>')
r1.append(f'<rect x="24" y="24" width="50" height="50" rx="4" fill="none" stroke="{LW}" stroke-width="2.5"/>')
r1.append(txt(49, 89, "200", 12, MUT))
r1.append(txt(94, 46, "Up to 200 by 200", 16, LW, anchor="start"))
r1.append(txt(94, 76, "40,000 cells", 22, LIME, anchor="start", weight=700, extra=' class="h"'))
r2 = [panel(102),
      txt(24, 130, "Change the board itself", 16, LW, anchor="start"),
      f'<rect x="24" y="144" width="152" height="32" rx="8" fill="{MID}"/>',
      f'<text class="code" x="36" y="165" font-size="14" fill="{LW}">solve(board)</text>',
      arrow((180, 160), (216, 160), LIME, None, cls=None, t0=2, t1=2),
      txt(224, 165, "returns nothing", 14, LIME, anchor="start", weight=600)]
r3 = [panel(196), txt(24, 224, "One row: every cell is on the edge", 14, LW, anchor="start")]
for k, v in enumerate("OXOOXO"):
    x = 62 + k * 40
    fill, ink = KIND["o" if v == "O" else "x"]
    r3.append(f'<rect x="{x}" y="236" width="36" height="34" rx="6" fill="{fill}"/>'
              f'<text class="code" x="{x + 18}" y="259" text-anchor="middle" font-size="17" font-weight="600" fill="{ink}">{v}</text>')
frame = f'<rect x="56" y="231" width="248" height="44" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="7 5"/>'
kept = g("fade", T(C, "nothing on it"), frame + txt(180, 293, "nothing captured", 14, LIME, weight=600))
figs["Rules"] = g("up", t1 - 0.1, "".join(r1)) + "\n" + g("up", t2 - 0.1, "".join(r2)) + "\n" + g("up", t3 - 0.1, "".join(r3)) + "\n" + kept

# =============================================================== Card 5: it looks trapped
C = 5
t_look, t_above, t_left, t_right, t_trap, t_below, t_follow = (T(C, "ringed"), T(C, "above it"), T(C, "to its left"), T(C, "to its right"),
                                                                T(C, "Is it"), T(C, "cell below"), T(C, "keep following"))
el = [board(), ring(2, 4, LIME, t_look, w=4)]
for (r, c), t in (((1, 4), t_above), ((2, 3), t_left), ((2, 5), t_right)):
    el.append(ring(r, c, CORAL, t, w=3.5))
el.append(arrow(ctr(2, 4), ctr(3, 4), G, t_below, w=3.6, t0=11, t1=10, head=8))
el.append(ring(3, 4, LIME, t_below + 0.2, w=3))
el.append(arrow(ctr(3, 4), ctr(3, 3), G, t_follow, w=3.6, t0=11, t1=10, head=8))
el.append(ring(3, 3, LIME, t_follow + 0.2, w=3))
el.append(flip(4, 3, "?", "o", t_follow + 0.7))
el.append(swap_text(180, 284, ["X on three sides", "Trapped?", "Not walled on the fourth side", "Where does it lead?"],
                    [t_above, t_trap, t_below, t_follow], colors=[CORAL, CORAL, LIME, LIME]))
figs["LooksTrapped"] = "\n".join(el)

# =============================================================== Card 6: can two touching cells differ
C = 6
t_two, t_could, t_path, t_neigh = T(C, "two O cells"), T(C, "Could one"), T(C, "a path"), T(C, "its neighbour")


def big(x, y, d, cls="pop"):
    return g(cls, d, f'<rect x="{x}" y="{y}" width="72" height="72" rx="12" fill="{LW}"/>'
             f'<text class="code" x="{x + 36}" y="{y + 49}" text-anchor="middle" font-size="36" font-weight="700" fill="{G}">O</text>')


el = [big(122, 120, t_two), big(198, 120, t_two + 0.15)]
el.append(g("fade", t_two + 0.4, f'<rect x="190" y="142" width="12" height="28" rx="4" fill="{LW}"/>'))
el.append(g("pop", t_could, txt(146, 96, "captured?", 16, CORAL, weight=700)))
el.append(g("pop", t_could + 0.7, txt(252, 96, "survives?", 16, LIME, weight=700)))
el.append(g("fade", t_path - 0.2, f'<rect x="20" y="60" width="8" height="200" rx="4" fill="{LIME}"/>'
            + f'<text x="14" y="164" transform="rotate(-90 14 164)" text-anchor="middle" font-size="14" font-weight="600" fill="{LIME}">edge</text>'))
el.append(f'<path class="draw" pathLength="1" style="--d:{t_path:.2f}s" d="M158 196 L158 222 L96 222 L96 156 L36 156" fill="none" stroke="{LIME}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
el.append(g("fade", t_path + 0.7, f'<polygon points="29,156 41,149 41,163" fill="{LIME}"/>'))
el.append(g("fade", t_neigh, f'<path d="M234 196 L234 238 L164 238 L164 202" fill="none" stroke="{MUT}" stroke-width="3.5" stroke-dasharray="6 5"/>'
            f'<polygon points="164,195 157,207 171,207" fill="{MUT}"/>' + txt(248, 244, "?", 24, MUT, weight=700)))
el.append(caption("Can they get different answers?", t_could + 0.2))
figs["SharedAnswer"] = "\n".join(el)

# =============================================================== Card 8: search from single cells
C = 8
t_take, t_from, t_walks, t_finds, t_stays = T(C, "Take one"), T(C, "From this"), T(C, "walks five"), T(C, "finds one"), T(C, "it stays")
t_other, t_walks3, t_none, t_capt = T(C, "From this other"), T(C, "walks three"), T(C, "finds none"), T(C, "is captured")
el = [board(), edge_frame(t_take + 0.3, color=LIME)]
el.append(ring(2, 4, LIME, t_from, w=4))
step = max(0.3, (t_finds - t_walks) / 5)
times_b = [t_walks + step * k for k in range(5)]
for k, (r, c) in enumerate(WALK_B):
    el.append(ring(r, c, G, times_b[k], w=2.5))
    el.append(badge(r, c, k + 1, times_b[k]))
for k, (r, c) in enumerate(WALK_B):
    el.append(flip(r, c, "O", "safe", t_stays + 0.08 * k))
    el.append(badge(r, c, k + 1, t_stays + 0.08 * k))
el.append(arrow((ctr(5, 3)[0], ctr(5, 3)[1] + 12), (ctr(5, 3)[0], 268), LIME, t_finds, w=4, t0=0, t1=0, head=9))
el.append(g("pop", t_finds + 0.2, txt(ctr(5, 3)[0] + 18, 270, "✓", 20, LIME, weight=700)))
el.append(ring(1, 1, CORAL, t_other, w=4))
step = max(0.3, (t_none - t_walks3) / 3)
for k, (r, c) in enumerate(WALK_A):
    el.append(badge(r, c, k + 1, t_walks3 + step * k))
for k, (r, c) in enumerate(WALK_A):
    el.append(flip(r, c, "O", "cap", t_capt + 0.1 * k))
    el.append(badge(r, c, k + 1, t_capt + 0.1 * k))
el.append(swap_text(180, 284, ["Look for an edge cell", "Searching from this O", "5 cells walked, edge found", "Searching from the other O", "3 cells walked, no edge: captured"],
                    [t_take, t_from, t_finds, t_other, t_none], colors=[LIME, LIME, LIME, LIME, CORAL]))
figs["SearchEach"] = "\n".join(el)

# =============================================================== Card 9: the same walk again
C = 9
t_next, t_third, t_nine, t_wrap, t_thirty, t_bill = (T(C, "The next"), T(C, "So does"), T(C, "nine visits"), T(C, "Wrap"),
                                                     T(C, "thirty nine"), T(C, "one and a half"))
PIECE = [(1, 1), (2, 1), (2, 2)]
assert sorted(WALK_A) == PIECE
el = []
for k, (start, t) in enumerate(zip(PIECE, [0.3, t_next, t_third])):
    gm = (24 + k * 112 - 34, -8, 34, 31)  # so that cell (1, 1) lands at x = 24 + k * 112
    x0 = 24 + k * 112
    base = "".join(cell(r, c, BOARD[r][c], "o" if BOARD[r][c] == "O" else "x", gm) for r in (1, 2) for c in (1, 2))
    el.append(g("fade", 0.2, base))
    walk = search(BOARD, *start)[1]
    for j, (r, c) in enumerate(walk):
        el.append(flip(r, c, "O", "cap", t + 0.25 + 0.3 * j, gm))
        el.append(badge(r, c, j + 1, t + 0.25 + 0.3 * j, gm))
    el.append(ring(start[0], start[1], LIME, t + 0.1, gm, w=3))
    el.append(g("fade", t + 0.1, txt(x0 + 32, 111, f"search {k + 1}", 13, MUT)))
    el.append(g("pop", t + 1.0, txt(x0 + 32, 132, "3 visits", 14, CORAL, weight=700)))
el.append(g("up", t_nine, txt(180, 162, "3 + 3 + 3 = 9 visits", 17, LW, weight=700)))
bx, by = 24, 180
border = (f'<rect x="{bx}" y="{by}" width="82" height="82" rx="6" fill="{MID}"/>'
          f'<rect x="{bx + 8}" y="{by + 8}" width="66" height="66" rx="3" fill="{LW}"/>')
border += f'<text class="code" x="{bx + 41}" y="{by + 47}" text-anchor="middle" font-size="17" font-weight="700" fill="{G}">all O</text>'
el.append(g("up", t_wrap, border + txt(bx + 41, by + 100, "X border", 12, MUT)))
el.append(g("fade", t_thirty, txt(122, 204, "39,204 cells inside", 16, LW, anchor="start", weight=600)
            + txt(122, 228, "each searches all 39,204", 14, MUT, anchor="start")))
el.append(g("pop", t_bill, txt(122, 258, "≈ 1.5 billion visits", 19, CORAL, anchor="start", weight=700, extra=' class="h"')))
figs["RepeatWalk"] = "\n".join(el)

# =============================================================== Card 10: one region, one answer
C = 10
t_from, t_flood, t_while, t_meet, t_then = T(C, "From one"), T(C, "flood out"), T(C, "While you"), T(C, "meet an edge"), T(C, "the whole region")
el = [board()]
starts = [cells[0] for cells, _ in REGIONS]
for r, c in starts:
    el.append(ring(r, c, LIME, t_from, w=4))
flat = [p for cells, _ in REGIONS for p in cells]
step = max(0.16, (t_while - t_flood) / len(flat))
k = 0
times = {}
for cells, _ in REGIONS:
    for j, (r, c) in enumerate(cells):
        times[(r, c)] = t_flood + step * k
        el.append(ring(r, c, G, times[(r, c)], w=2.5))
        el.append(badge(r, c, j + 1, times[(r, c)]))
        k += 1
el.append(edge_frame(t_meet - 0.3))
for r, c in flat:
    if on_edge(BOARD, r, c):
        el.append(ring(r, c, LIME, t_meet, w=5))
n = 0
for cells, safe in REGIONS:
    for r, c in cells:
        el.append(flip(r, c, "O", "safe" if safe else "cap", t_then + 0.2 + 0.12 * n))
    for j, (r, c) in enumerate(cells):
        el.append(badge(r, c, j + 1, t_then + 0.2 + 0.12 * n))
    n += 1
el.append(swap_text(180, 284, ["Start a flood at one O", "Island pattern, part two", "Did it meet the edge?", "Yes: keep all. No: capture all."],
                    [t_from, t_from + 1.3, t_while, t_then]))
figs["OneAnswer"] = "\n".join(el)

# =============================================================== Card 11: turn it around
C = 11
t_hold, t_turn, t_only, t_flood, t_mark, t_any = (T(C, "must hold"), T(C, "turn it"), T(C, "Only the edge"), T(C, "Flood in"),
                                                  T(C, "mark all"), T(C, "Any O"))
el = [board()]
held = [f'<rect x="4" y="30" width="50" height="170" rx="10" fill="{P}"/>', txt(29, 50, "held", 13, MUT)]
for k, (r, c) in enumerate(BIG):
    held.append(g("pop", t_hold + 0.15 * k, f'<rect x="10" y="{60 + 27 * k}" width="38" height="22" rx="5" fill="{LW}"/>'
                  + txt(29, 76 + 27 * k, f"{r},{c}", 12, G, weight=700)))
el.append(between(t_hold - 0.2, t_turn, "".join(held)))
# before: O cells reaching outward, looking for the edge
outward = [((1, 1), (1, -1)), ((1, 3), (-1, 3)), ((2, 4), (2, 6))]
el.append(between(t_hold, t_turn + 0.2, "".join(arrow(ctr(*a), ctr(*b), CORAL, None, cls=None, w=3, t0=8, t1=14, dash="5 4") for a, b in outward)))
el.append(edge_frame(t_only))
# after: the edge reaches in
el.append(arrow((ctr(4, 0)[0] - 40, ctr(4, 0)[1]), ctr(4, 0), LIME, t_flood, w=4, t0=0, t1=14, head=9))
el.append(arrow((ctr(5, 3)[0], ctr(5, 3)[1] + 36), ctr(5, 3), LIME, t_flood + 0.15, w=4, t0=0, t1=14, head=9))
for k, p in enumerate([(4, 0), (5, 3)]):
    el.append(flip(p[0], p[1], "O", "safe", t_mark + 0.1 * k))
chain = [((5, 3), (4, 3)), ((4, 3), (3, 3)), ((3, 3), (3, 4)), ((3, 4), (2, 4))]
for k, (a, b) in enumerate(chain):
    el.append(flip(b[0], b[1], "O", "safe", t_mark + 0.35 + 0.3 * k))
for a, b in chain:
    el.append(arrow(ctr(*a), ctr(*b), G, t_mark + 1.6, w=3, t0=11, t1=10))
for r, c in TRAPPED:
    el.append(ring(r, c, CORAL, t_any, w=3.5))
el.append(swap_text(180, 290, ["Cells held until the verdict", "Turn it around", "The edge reaches in", "No mark: trapped"],
                    [t_hold, t_turn, t_flood, t_any], colors=[CORAL, LIME, LIME, CORAL]))
figs["FlipAround"] = "\n".join(el)

# =============================================================== Card 12: why it works
C = 12
t_safe, t_back, t_so, t_never = T(C, "A safe"), T(C, "Read that"), T(C, "So a flood"), T(C, "A cell it")
path = [(2, 4), (3, 4), (3, 3), (4, 3), (5, 3)]
assert path == WALK_B
el = [board(), edge_frame(t_safe + 0.3), ring(2, 4, LIME, t_safe, w=4)]
out_arrows = []
for k in range(4):
    out_arrows.append(arrow(ctr(*path[k]), ctr(*path[k + 1]), G, t_safe + 0.8 + 0.4 * k, w=3.6, t0=11, t1=10, head=8))
out_arrows.append(arrow(ctr(5, 3), (ctr(5, 3)[0], ctr(5, 3)[1] + 36), LW, t_safe + 2.4, w=4, t0=12, t1=0, head=9))
el.append(g("out", t_back, "".join(out_arrows)))
back = path[::-1]
el.append(arrow((ctr(5, 3)[0], ctr(5, 3)[1] + 36), ctr(5, 3), LIME, t_back + 0.4, w=4, t0=0, t1=14, head=9))
for k in range(4):
    el.append(arrow(ctr(*back[k]), ctr(*back[k + 1]), G, t_back + 0.9 + 0.45 * k, w=3.6, t0=11, t1=10, head=8))
for k, (r, c) in enumerate(back):
    el.append(flip(r, c, "O", "safe", t_so + 0.6 + 0.25 * k))
for k in range(4):
    el.append(arrow(ctr(*back[k]), ctr(*back[k + 1]), G, t_so + 0.6 + 0.25 * (k + 1), w=3, t0=11, t1=10))
for r, c in TRAPPED:
    el.append(flip(r, c, "O", "cap", t_never))
el.append(swap_text(180, 290, ["A path out to the edge", "Backwards, it leads in", "Every safe cell gets reached", "Never reached: no way out"],
                    [t_safe, t_back, t_so, t_never], colors=[LIME, LIME, LIME, CORAL]))
figs["WayBack"] = "\n".join(el)

# =============================================================== Card 13: the walk, marking
C = 13
t_check, t_lside, t_alone, t_marks, t_bottom, t_starts = (T(C, "Check every"), T(C, "left side"), T(C, "is alone"), T(C, "mark it"),
                                                          T(C, "On the bottom"), T(C, "starts a flood"))
t_climbs, t_right, t_again, t_six, t_four = T(C, "climbs two"), T(C, "turns right"), T(C, "climbs once"), T(C, "Six cells"), T(C, "other four")
el = [board(), edge_frame(t_check)]
# a cursor that runs along the edge cells while we "check every edge cell"
EDGE = ([(0, c) for c in range(N)] + [(r, N - 1) for r in range(1, N)] + [(N - 1, c) for c in range(N - 2, -1, -1)] + [(r, 0) for r in range(N - 2, 0, -1)])
assert len(EDGE) == 20 and all(on_edge(BOARD, r, c) for r, c in EDGE)
run = max(0.6, t_lside - t_check - 0.3)
for k, (r, c) in enumerate(EDGE):
    x, y = xy(r, c)
    t = t_check + 0.1 + run * k / 20
    el.append(g("out", t + 0.15, g("fade", t - 0.25, f'<rect x="{x + 1}" y="{y + 1}" width="34" height="34" rx="6" fill="none" stroke="{LW}" stroke-width="3"/>')))
el.append(between(t_lside, t_bottom, ring(4, 0, LW, t_lside, w=4)))
el.append(flip(4, 0, "S", "safe", t_marks + 0.1))
el.append(between(t_bottom, t_climbs, ring(5, 3, LW, t_bottom, w=4)))
step_times = [t_starts + 0.1, t_climbs + 0.1, t_climbs + 0.65, t_right + 0.1, t_again + 0.1]
cells_b = MARKS[1:]
for (r, c), t in zip(cells_b, step_times):
    el.append(flip(r, c, "S", "safe", t))
for k in range(4):
    el.append(arrow(ctr(*cells_b[k]), ctr(*cells_b[k + 1]), G, step_times[k + 1], w=3.2, t0=11, t1=10, head=7))
for r, c in TRAPPED:
    el.append(ring(r, c, CORAL, t_four, w=3.5))
# running count in the left margin
el.append(g("fade", t_lside, txt(28, 40, "marked", 12, MUT)))
el.append(swap_text(28, 72, ["0", "1", "2", "3", "4", "5", "6"], [t_lside, t_marks + 0.3] + [t + 0.2 for t in step_times], fs=26, fill=LIME, weight="700"))
el.append(swap_text(180, 290, ["Check the edge cells", "Left side: a lone O", "Bottom: flood from here", "6 marked S", "4 O cells never reached"],
                    [t_check, t_lside, t_bottom, t_six, t_four], colors=[LIME, LIME, LIME, LIME, CORAL]))
figs["WalkMark"] = "\n".join(el)

# =============================================================== Card 14: the walk, the last pass
C = 14
t_now, t_plain, t_becomes, t_back, t_four, t_six = T(C, "Now visit"), T(C, "A plain"), T(C, "becomes an"), T(C, "An S"), T(C, "Four cells"), T(C, "six stay")
marked = {p: ("S", "safe") for p in SAFE}
el = [board(kinds=marked)]
t0, t1 = t_plain, max(t_back + 0.9, t_plain + 2.4)
row_t = [t0 + (t1 - t0) * r / 5 for r in range(N)]
span = (t1 - t0) / 5


def row_box(r):
    x, y = xy(r, 0)
    return f'<rect x="{x - 4}" y="{y - 2}" width="244" height="40" rx="8" fill="none" stroke="{LW}" stroke-width="3"/>'


for r in range(N):
    box = g("fade", row_t[r] - 0.1, row_box(r))
    el.append(g("out", row_t[r] + span - 0.3, box) if r < N - 1 else g("out", row_t[r] + 0.5, box))
for r, c in O_CELLS:
    t = row_t[r] + 0.04 * c
    el.append(flip(r, c, "O", "safe", t) if (r, c) in SAFE else flip(r, c, "X", "cap", t))
el.append(swap_text(180, 290, ["One pass over the board", "A plain O becomes X", "An S turns back into O", "4 captured, 6 stay"],
                    [t_now, t_becomes - 0.4, t_back, t_four], colors=[LIME, CORAL, LIME, LIME]))
figs["WalkSweep"] = "\n".join(el)


# =============================================================== Cards 15 and 16: code
def source_lines(fn):
    src = open(os.path.join(HERE, "solution.py")).read()
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == fn:
            return ast.get_source_segment(src, node).split("\n")
    raise KeyError(fn)


KW = {"def", "while", "for", "in", "if", "elif", "return", "not", "and", "or"}


def tokens(line):
    ind = (len(line) - len(line.lstrip(" "))) // 4
    parts = []
    for m in re.finditer(r'"[^"]*"|[A-Za-z_][A-Za-z_0-9]*|\s+|.', line.strip()):
        t = m.group(0)
        if t.isspace() and parts:
            parts[-1] = (parts[-1][0] + t, parts[-1][1])
        else:
            parts.append((t, LIME if t in KW else (MUT if t.startswith('"') else LW)))
    return ind, parts


def code_window(lines, hls, y0=8, lh=20, fs=13, d0=0.2):
    n = len(lines)
    h = 42 + (n - 1) * lh + 12
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 15}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 15}" r="4" fill="{LIME}"/>']
    for k, (idxs, t_in) in enumerate(hls):
        t_out = hls[k + 1][1] - 0.05 if k + 1 < len(hls) else None
        for i in idxs:
            y = y0 + 42 + i * lh
            el = g("fade", t_in, f'<rect x="14" y="{y - 13}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
            if t_out is not None:
                el = g("out", t_out, el)
            out.append(el)
    for i, line in enumerate(lines):
        ind, parts = tokens(line)
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", line, width)
        y = y0 + 42 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.06 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


FLOOD = source_lines("flood")
assert len(FLOOD) == 11 and FLOOD[0] == "def flood(board, r, c):"
C = 15
figs["CodeFlood"] = code_window(FLOOD, [
    ([1, 2], T(C, "If the cell")), ([3, 4], T(C, "Otherwise")), ([5, 6], T(C, "Take a cell")),
    ([7, 8], T(C, "Each neighbour")), ([9, 10], T(C, "gets marked"))], y0=14, lh=23)
SOLVE = source_lines("solve")
assert len(SOLVE) == 14 and SOLVE[0] == "def solve(board):"
C = 16
figs["CodeSolve"] = code_window(SOLVE, [
    ([2, 3, 4], T(C, "First flood")), ([5, 6, 7], T(C, "Then do")), ([8, 9], T(C, "visit each")),
    ([10, 11], T(C, "A leftover")), ([12, 13], T(C, "An S"))], y0=4, lh=18)

# =============================================================== Card 17: cost, bars to scale
C = 17
t_search, t_flood, t_that, t_queue = T(C, "Searching"), T(C, "The edge"), T(C, "That is"), T(C, "The queue")
BRUTE, NEW, FULL = 39_204 ** 2, 80_000, 304
w_new = FULL * NEW / BRUTE  # about 0.016 px: too thin to see, so draw a 1.5 px tick and say so
el = [g("fade", t_search - 0.2, txt(28, 42, "Search from every O", 15, LW, anchor="start", weight=600)),
      g("grow", t_search, f'<rect x="28" y="52" width="{FULL}" height="30" rx="4" fill="{CORAL}"/>'),
      g("fade", t_search + 0.9, txt(40, 73, "≈ 1,500,000,000 visits", 16, INK, anchor="start", weight=700)),
      g("fade", t_flood - 0.2, txt(28, 126, "Flood from the edge, one pass", 15, LW, anchor="start", weight=600)),
      g("grow", t_flood, f'<rect x="28" y="136" width="{max(w_new, 1.5):.2f}" height="30" fill="{LIME}"/>'),
      g("fade", t_that, txt(40, 157, "≤ about 80,000 visits", 16, LIME, anchor="start", weight=700)),
      g("fade", t_that + 0.4, txt(28, 186, "to scale: this bar is far below one pixel", 12, MUT, anchor="start")),
      g("pop", t_that + 1.2, f'<rect x="84" y="200" width="192" height="34" rx="17" fill="{LIME}"/>' + txt(180, 223, "about 19,000× fewer", 16, G, weight=700)),
      g("up", t_queue, f'<rect x="28" y="246" width="304" height="40" rx="12" fill="{P}"/>' + txt(46, 272, "✓", 19, LIME, anchor="start", weight=700)
        + txt(74, 271, "A queue, so no deep recursion", 15, LW, anchor="start"))]
assert 19_000 < BRUTE / NEW < 19_500 and w_new < 1
figs["Cost"] = "\n".join(el)

# =============================================================== Card 18: watch out
C = 18
t_say, t_first, t_second, t_now, t_one = T(C, "two loops"), T(C, "The first"), T(C, "The second"), T(C, "Now the"), T(C, "One loop")
marked_l = {p: ("S", "safe") for p in SAFE}
el = [g("fade", 0.2, txt(LEFT[0] + 82.5, 30, "two loops", 14, CORAL, weight=700)),
      board(gm=LEFT, d=0.2, kinds=marked_l)]
for k, (r, c) in enumerate(SAFE):
    el.append(flip(r, c, "O", "o", t_first + 0.6 + 0.1 * k, LEFT))
for k, (r, c) in enumerate(O_CELLS):
    el.append(flip(r, c, "X", "cap", t_second + 0.6 + 0.09 * k, LEFT))
el.append(swap_text(LEFT[0] + 82.5, 238, ["S back to O", "then every O to X", "all 10 captured ✗"], [t_first, t_second, t_now],
                    fs=14, colors=[LW, LW, CORAL]))
right = [txt(RIGHT[0] + 82.5, 30, "one loop", 14, LIME, weight=700), board(gm=RIGHT, d=None, kinds=marked_l)]
for r, c in O_CELLS:
    t = t_one + 0.8 + 0.12 * r
    right.append(flip(r, c, "O", "safe", t, RIGHT) if (r, c) in SAFE else flip(r, c, "X", "cap", t, RIGHT))
right.append(txt(RIGHT[0] + 82.5, 238, "4 captured, 6 stay ✓", 14, LIME, cls="fade", d=t_one + 2.0, weight=600))
el.append(g("fade", t_one, "\n".join(right)))
el.append(g("fade", t_one + 0.4, f'<rect x="52" y="254" width="256" height="38" rx="10" fill="{P}"/>'
            f'<text class="code" x="180" y="278" text-anchor="middle" font-size="14" fill="{LW}"><tspan fill="{LIME}">if </tspan>"O" … <tspan fill="{LIME}">elif </tspan>"S" …</text>'))
figs["WatchOut"] = "\n".join(el)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: placeholder timings)" if not CARDS else "(timed from the manifest)")
