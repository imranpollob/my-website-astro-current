"""Generate the lc-pacific-atlantic-water-flow short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-pacific-atlantic-water-flow/figures.py src/components/shorts/figures/lc-pacific-atlantic-water-flow
Traces come from the tested solution.py. Walk timings come from the narration's word timings
(public/shorts/<slug>/audio/manifest.json) when it exists.
"""
import ast, json, math, os, re, sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import climb_order, edge_seeds, near, reach_order, pacific_atlantic, pacific_atlantic_strict, climb  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-pacific-atlantic-water-flow"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

H = [[4, 6, 6, 1, 4], [3, 6, 4, 7, 8], [8, 1, 8, 8, 9], [3, 9, 4, 3, 2], [9, 3, 5, 8, 5]]
ROWS, COLS = 5, 5
ANSWER = pacific_atlantic(H)
assert ANSWER == [[0, 4], [1, 4], [2, 2], [2, 3], [2, 4], [3, 1], [4, 0]]
ANS = {tuple(p) for p in ANSWER}
PAC_SEEDS, ATL_SEEDS = edge_seeds(H)
PAC_SET, ATL_SET = climb(H, PAC_SEEDS), climb(H, ATL_SEEDS)
assert len(PAC_SET) == 16 and len(ATL_SET) == 14 and PAC_SET & ATL_SET == ANS

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0, default=1.0, end=False):
    """Start (or end) time of the nth occurrence of phrase in a card's narration. The cover is card 1."""
    if not CARDS:
        return default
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


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def caption(text, d, y=286, color=LIME, fs=15):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, weight="600", anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="fade" style="--d:{t:.2f}s" x="{x}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = g("out", times[k + 1] - 0.32, el)
        parts.append(el)
    return "\n".join(parts)


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx, dy) in time order, each the offset before that hop."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def arrow(p1, p2, color, d=None, cls="fade", w=2.6, t0=10, t1=10, head=7):
    (x1, y1), (x2, y2) = p1, p2
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    ax, ay = x1 + ux * t0, y1 + uy * t0
    bx, by = x2 - ux * t1, y2 - uy * t1
    sx, sy = bx - ux * head, by - uy * head
    px, py = -uy * head * 0.62, ux * head * 0.62
    body = (f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{sx:.1f}" y2="{sy:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<polygon points="{bx:.1f},{by:.1f} {sx + px:.1f},{sy + py:.1f} {sx - px:.1f},{sy - py:.1f}" fill="{color}"/>')
    return g(cls, d, body) if cls else body


# ---------- the grid ----------
GEO = (78, 30, 42, 38)  # x0, y0, pitch, cell size


def xy(r, c, gm=GEO):
    return gm[0] + c * gm[2], gm[1] + r * gm[2]


def ctr(r, c, gm=GEO):
    x, y = xy(r, c, gm)
    return x + gm[3] / 2, y + gm[3] / 2


def cell_el(r, c, fill, ink, gm=GEO, fs=16, digits=True):
    x, y = xy(r, c, gm)
    s = gm[3]
    el = f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{6 if s > 30 else 4}" fill="{fill}"/>'
    if digits:
        el += f'<text class="code" x="{x + s / 2:g}" y="{y + s / 2 + fs * 0.36:g}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{ink}">{H[r][c]}</text>'
    return el


def base(gm=GEO, d=0.2, fs=16, digits=True, cls="fade"):
    inner = "".join(cell_el(r, c, MID, MUT, gm, fs, digits) for r in range(ROWS) for c in range(COLS))
    return g(cls, d, inner) if cls else inner


def mark(r, c, fill, ink, d, gm=GEO, fs=16, digits=True, cls="pop", stroke=None):
    el = cell_el(r, c, fill, ink, gm, fs, digits)
    if stroke:
        x, y = xy(r, c, gm)
        s = gm[3]
        el += f'<rect x="{x + 1.5}" y="{y + 1.5}" width="{s - 3}" height="{s - 3}" rx="5" fill="none" stroke="{stroke}" stroke-width="3"/>'
    return g(cls, d, el) if cls else el


def ring(r, c, color, d, gm=GEO, cls="pop", w=3):
    x, y = xy(r, c, gm)
    s = gm[3]
    return g(cls, d, f'<rect x="{x - 4}" y="{y - 4}" width="{s + 8}" height="{s + 8}" rx="9" fill="none" stroke="{color}" stroke-width="{w}"/>')


def oceans(d_p, d_a, gm=GEO, labels=True):
    x0, y0, p, s = gm
    w = 4 * p + s
    pac = (f'<rect x="{x0}" y="{y0 - 12}" width="{w}" height="6" rx="3" fill="{LIME}"/>'
           f'<rect x="{x0 - 12}" y="{y0}" width="6" height="{w}" rx="3" fill="{LIME}"/>')
    atl = (f'<rect x="{x0}" y="{y0 + w + 6}" width="{w}" height="6" rx="3" fill="{LW}"/>'
           f'<rect x="{x0 + w + 6}" y="{y0}" width="6" height="{w}" rx="3" fill="{LW}"/>')
    if labels:
        mx, my = x0 + w / 2, y0 + w / 2
        pac += (txt(mx, y0 - 18, "Pacific", 14, LIME, weight=600)
                + f'<text x="{x0 - 26}" y="{my + 4:g}" transform="rotate(-90)" text-anchor="middle" font-size="14" font-weight="600" fill="{LIME}">Pacific</text>')
        atl += (txt(mx, y0 + w + 28, "Atlantic", 14, LW, weight=600)
                + f'<text x="{x0 + w + 26}" y="{my + 4:g}" transform="rotate(90)" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">Atlantic</text>')
    return g("fade", d_p, pac) + "\n" + g("fade", d_a, atl)


def cell_dot(p, color, r=7):
    return f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{color}" stroke="{G}" stroke-width="2"/>'


def drop_path(pts, t0, step, color, r=7):
    """A drop that hops through pts (centres), leaving a trail. Ends on the last point."""
    out = []
    for k in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[k], pts[k + 1]
        out.append(f'<line class="draw" pathLength="1" style="--d:{t0 + k * step:.2f}s" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="3.2" stroke-linecap="round" opacity="0.9"/>')
    hops = [(t0 + k * step, pts[k][0] - pts[k + 1][0], pts[k][1] - pts[k + 1][1]) for k in range(len(pts) - 1)]
    out.append(g("fade", t0 - 0.25, walk(cell_dot(pts[-1], color, r), hops)))
    return "\n".join(out)


figs = {}

# =============================================================== Cover
cov = [oceans(0.2, 0.4, labels=True), base(d=0.3)]
for k, (r, c) in enumerate(sorted(ANS)):
    cov.append(mark(r, c, LIME, G, 0.9 + 0.12 * k))
cov.append(caption("Seven cells drain to both", 1.9))
figs["Cover"] = "\n".join(cov)

# =============================================================== Card 2: the question
C = 2
t_pac, t_atl, t_flow = T(C, "Pacific"), T(C, "Atlantic"), T(C, "Water flows")
path_p = [ctr(2, 2), ctr(2, 3), ctr(1, 3), ctr(0, 3), (ctr(0, 3)[0], GEO[1] - 9)]
path_a = [ctr(2, 2), ctr(3, 2), ctr(3, 3), ctr(3, 4), (GEO[0] + 4 * GEO[2] + GEO[3] + 9, ctr(3, 4)[1])]
el = [base(d=0.2), oceans(t_pac - 0.1, t_atl - 0.1)]
el.append(drop_path(path_p, t_flow + 0.4, 0.62, LIME))
el.append(drop_path(path_a, t_flow + 0.4, 0.62, LW))
el.append(ring(2, 2, LW, t_flow, w=3))
figs["TheQuestion"] = "\n".join(el)

# =============================================================== Card 3: no climb
C = 3
el = [base(d=0.2), oceans(0.2, 0.2)]
t_down, t_side, t_up = T(C, "steps down"), T(C, "sideways"), T(C, "never up")
t_pit, t_edge, t_corner = T(C, "ringed"), T(C, "on an edge"), T(C, "top right corner")
el.append(arrow(ctr(1, 3), ctr(0, 3), LIME, t_down + 0.1, w=3.2, t0=12, t1=10))
el.append(arrow(ctr(2, 2), ctr(2, 3), LIME, t_side + 0.1, w=3.2, t0=12, t1=10))
bad = arrow(ctr(3, 3), ctr(2, 3), CORAL, None, cls=None, w=3.2, t0=12, t1=10)
xm, ym = (ctr(3, 3)[0] + ctr(2, 3)[0]) / 2 + 17, (ctr(3, 3)[1] + ctr(2, 3)[1]) / 2 + 6
bad += txt(xm, ym, "✗", 20, CORAL, weight=700)
el.append(g("fade", t_up, g("shake", t_up + 0.3, bad)))
el.append(ring(2, 1, CORAL, t_pit, w=3))
el.append(arrow(ctr(3, 0), (GEO[0] - 9, ctr(3, 0)[1]), LIME, t_edge + 0.5, w=3.2, t0=12, t1=0))
el.append(ring(0, 4, LIME, t_corner, w=3))
el.append(arrow(ctr(0, 4), (ctr(0, 4)[0], GEO[1] - 9), LIME, t_corner + 0.3, w=3.2, t0=12, t1=0))
el.append(arrow(ctr(0, 4), (GEO[0] + 4 * GEO[2] + GEO[3] + 9, ctr(0, 4)[1]), LW, t_corner + 0.5, w=3.2, t0=12, t1=0))
el.append(swap_text(180, 286, ["Down is fine", "Flat is fine", "Up is blocked", "A pit keeps its water", "An edge reaches its ocean", "A corner reaches both"],
                    [t_down, t_side, t_up, t_pit, t_edge, t_corner], fs=15, fill=LIME))
figs["NoClimb"] = "\n".join(el)

# =============================================================== Card 4: rules
C = 4
t1, t2, t3 = T(C, "Each side"), T(C, "Heights are"), T(C, "Flat ground")
r1 = [f'<rect x="8" y="12" width="344" height="82" rx="12" fill="{P}"/>']
for k in range(5):
    r1.append(f'<line x1="{24 + k * 10}" y1="26" x2="{24 + k * 10}" y2="76" stroke="{MID}" stroke-width="2"/><line x1="24" y1="{26 + k * 10}" x2="74" y2="{26 + k * 10}" stroke="{MID}" stroke-width="2"/>')
r1.append(f'<rect x="24" y="26" width="50" height="50" rx="4" fill="none" stroke="{LW}" stroke-width="2.5"/>')
r1.append(txt(49, 90, "200", 12, MUT))
r1.append(txt(94, 50, "Up to 200 by 200", 16, LW, anchor="start"))
r1.append(txt(94, 78, "40,000 cells", 22, LIME, anchor="start", weight=700, cls="h"))
r2 = [f'<rect x="8" y="104" width="344" height="82" rx="12" fill="{P}"/>',
      txt(24, 134, "Heights are only compared", 16, LW, anchor="start")]
for k, (lab, sym) in enumerate([("lower", "<"), ("equal", "="), ("higher", ">")]):
    x = 24 + k * 108
    r2.append(f'<rect x="{x}" y="146" width="98" height="30" rx="15" fill="{MID}"/>')
    r2.append(txt(x + 22, 167, sym, 17, LIME, weight=700, cls="code"))
    r2.append(txt(x + 62, 166, lab, 14, LW))
r3 = [f'<rect x="8" y="196" width="344" height="82" rx="12" fill="{P}"/>',
      f'<rect x="24" y="214" width="40" height="40" rx="8" fill="{LW}"/><rect x="104" y="214" width="40" height="40" rx="8" fill="{LW}"/>',
      txt(44, 241, "5", 20, G, weight=700, cls="code"), txt(124, 241, "5", 20, G, weight=700, cls="code"),
      arrow((64, 226), (104, 226), LIME, None, cls=None, w=2.6, t0=2, t1=2, head=7),
      arrow((104, 242), (64, 242), LIME, None, cls=None, w=2.6, t0=2, t1=2, head=7),
      txt(160, 226, "Flat ground goes", 14, LW, anchor="start"), txt(160, 246, "both ways", 14, LW, anchor="start"),
      txt(160, 268, "so remember where you went", 13, CORAL, anchor="start", extra=' opacity="0.95"')]
# ground text is wide: keep the two lines short
figs["Rules"] = g("up", t1 - 0.1, "".join(r1)) + "\n" + g("up", t2 - 0.1, "".join(r2)) + "\n" + g("up", t3 - 0.1, "".join(r3))

# =============================================================== Card 5: coast cells
C = 5
t_take, t_reach, t_sodoes = T(C, "Take a cell"), T(C, "It reaches"), T(C, "So does")
t_patl, t_aatl, t_none = T(C, "The Atlantic"), T(C, "Atlantic"), T(C, "None of them")
el = [base(d=0.2), oceans(T(C, "Pacific") - 0.1, t_patl - 0.1)]
el.append(ring(0, 2, LW, t_take + 0.1))
el.append(arrow(ctr(0, 2), (ctr(0, 2)[0], GEO[1] - 9), LIME, t_reach + 0.2, w=3.2, t0=12, t1=0))
for k, (r, c) in enumerate(PAC_SEEDS):
    el.append(mark(r, c, LIME, G, t_sodoes + 0.3 + 0.19 * k))
for k, (r, c) in enumerate(ATL_SEEDS):
    d = t_patl + 0.3 + 0.24 * k
    both = (r, c) in set(PAC_SEEDS)
    el.append(mark(r, c, LIME if both else LW, G, d, stroke=LW if both else None))
el.append(caption("No search needed", t_none))
figs["CoastCells"] = "\n".join(el)

# =============================================================== Card 6: who pours into a coast cell
C = 6
t_coast, t_hold, t_from, t_ishigh, t_and = T(C, "coast cell"), T(C, "holding"), T(C, "from a neighbour"), T(C, "Is that neighbour"), T(C, "And what")


def big_cell(x, y, v, fill, ink, s=64, d=None, cls="pop"):
    el = (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="10" fill="{fill}"/>'
          f'<text class="code" x="{x + s / 2}" y="{y + s / 2 + 8}" text-anchor="middle" font-size="24" font-weight="700" fill="{ink}">{v}</text>')
    return g(cls, d, el) if cls else el


CX, CY = 112, 148
el = [g("fade", t_coast, f'<rect x="24" y="224" width="240" height="6" rx="3" fill="{LW}"/>' + txt(144, 250, "Atlantic", 14, LW, weight=600)),
      big_cell(CX, CY, 5, LIME, G, d=t_hold),
      big_cell(CX - 88, CY, 3, MID, MUT, d=t_from), big_cell(CX + 88, CY, 8, MID, MUT, d=t_from + 0.2), big_cell(CX, CY - 88, 4, MID, MUT, d=t_from + 0.4)]
# arrows from the neighbours into the five, each with a question mark
el.append(arrow((CX - 24, CY + 32), (CX, CY + 32), MUT, t_from + 0.8, w=3, t0=0, t1=2, head=8))
el.append(arrow((CX + 88, CY + 32), (CX + 64, CY + 32), MUT, t_from + 0.9, w=3, t0=0, t1=2, head=8))
el.append(arrow((CX + 32, CY - 24), (CX + 32, CY), MUT, t_from + 1.0, w=3, t0=0, t1=2, head=8))
for (qx, qy, dd) in [(CX - 12, CY + 22, 1.1), (CX + 76, CY + 22, 1.2), (CX + 42, CY - 12, 1.3)]:
    el.append(txt(qx, qy, "?", 20, LIME, weight=700, cls="pop", d=t_ishigh + dd - 1.0))
# what could pour into that neighbour? a ghost cell beyond the eight
el.append(g("fade", t_and, f'<rect x="288" y="{CY + 8}" width="48" height="48" rx="9" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-dasharray="5 4"/>'
            + txt(312, CY + 41, "?", 22, MUT, weight=700)))
el.append(g("fade", t_and + 0.4, arrow((312 - 24, CY + 32), (CX + 88 + 64, CY + 32), MUT, None, cls=None, w=3, t0=14, t1=2, head=8)))
figs["WhoPours"] = "\n".join(el)

# =============================================================== Card 8: search from one cell
C = 8
seen_order, touches = reach_order(H, 2, 2)
assert len(seen_order) == 9
t_pick, t_mark, t_pacw, t_atlw, t_both = T(C, "Pick a cell"), T(C, "marking every"), T(C, "Pacific"), T(C, "Atlantic"), T(C, "touches both")
el = [base(d=0.2), oceans(0.2, 0.2), ring(2, 2, LIME, t_pick + 0.2)]
for k, (r, c) in enumerate(seen_order):
    el.append(mark(r, c, LW, G, t_mark + 0.12 + 0.26 * k, stroke=LIME if (r, c) == (2, 2) else None))
(pr, pc), _ = touches[0]
(ar_, ac), _ = touches[1]
px, py = ctr(pr, pc)
ax_, ay_ = ctr(ar_, ac)
el.append(arrow((px, py), (px, GEO[1] - 9), LIME, t_pacw + 0.1, w=3.2, t0=12, t1=0))
el.append(arrow((ax_, ay_), (GEO[0] + 4 * GEO[2] + GEO[3] + 9, ay_), LW, t_atlw + 0.1, w=3.2, t0=12, t1=0))
el.append(swap_text(180, 286, ["Searching down", "It touches the Pacific", "and the Atlantic", "Both: it is in the answer"],
                    [t_mark - 0.6, t_pacw + 0.2, t_atlw + 0.2, t_both], fs=15, fill=LIME))
figs["SearchOne"] = "\n".join(el)

# =============================================================== Card 9: repeated searches
C = 9
t_mid, t_flat, t_again, t_forty, t_that = T(C, "sees nine"), T(C, "Its flat"), T(C, "walks the low"), T(C, "forty thousand cells"), T(C, "that is one point")
gmL, gmR = (30, 22, 26, 23), (200, 22, 26, 23)
seen_a, _ = reach_order(H, 2, 2)
seen_b, _ = reach_order(H, 2, 3)
assert set(seen_a) == set(seen_b)
el = [base(gmL, 0.2, fs=12), base(gmR, 0.2, fs=12)]
for k, (r, c) in enumerate(seen_a):
    el.append(mark(r, c, LW, G, t_mid + 0.1 + 0.2 * k, gmL, fs=12))
for k, (r, c) in enumerate(seen_b):
    el.append(mark(r, c, LW, G, t_flat + 0.35 + 0.2 * k, gmR, fs=12))
    el.append(g("fade", t_again + 0.1, f'<rect x="{xy(r, c, gmR)[0]}" y="{xy(r, c, gmR)[1]}" width="23" height="23" rx="4" fill="{CORAL}"/>'
                + f'<text class="code" x="{xy(r, c, gmR)[0] + 11.5:g}" y="{xy(r, c, gmR)[1] + 16:g}" text-anchor="middle" font-size="12" font-weight="600" fill="{INK}">{H[r][c]}</text>'))
el.append(ring(2, 2, LIME, t_mid, gmL, w=2.5))
el.append(ring(2, 3, LIME, t_flat, gmR, w=2.5))
el.append(g("fade", t_mid, txt(95, 172, "from the middle cell", 13, MUT)))
el.append(g("fade", t_flat, txt(265, 172, "from its flat neighbour", 13, MUT)))
el.append(g("fade", t_again + 0.2, txt(180, 196, "the same nine, walked again", 14, CORAL, weight=600)))
el.append(g("up", t_forty, txt(180, 232, "40,000 cells × 40,000 each", 17, LW, weight=600)))
el.append(g("pop", t_that, txt(180, 266, "= 1,600,000,000 visits", 21, CORAL, weight=700, cls="h")))
figs["Repeat"] = "\n".join(el)

# =============================================================== Card 10: the key idea
C = 10
t_turn, t_island, t_start, t_flood, t_both = T(C, "Turn"), T(C, "This is the island"), T(C, "Start with"), T(C, "Flood to"), T(C, "The cells both")
el = [base(d=0.2), oceans(0.2, 0.2)]
for k, (r, c) in enumerate(PAC_SEEDS):
    el.append(mark(r, c, LIME, G, t_start + 0.2 + 0.07 * k))
for k, (r, c) in enumerate(ATL_SEEDS):
    both = (r, c) in set(PAC_SEEDS)
    el.append(mark(r, c, LIME if both else LW, G, t_start + 0.6 + 0.07 * k, stroke=LW if both else None))
ups = [((0, 1), (1, 1), LIME), ((0, 3), (1, 3), LIME), ((3, 0), (3, 1), LIME), ((1, 4), (2, 4), LIME),
       ((4, 1), (3, 1), LW), ((3, 4), (3, 3), LW), ((4, 2), (3, 2), None), ((2, 4), (2, 3), LW)]
for k, (a, b, colr) in enumerate([u for u in ups if u[2]]):
    el.append(arrow(ctr(*a), ctr(*b), colr, t_flood + 0.15 * k, w=3.4, t0=19, t1=6, head=8))
el.append(swap_text(180, 286, ["Before: every cell searches down", "Island pattern, part two", "Now: flood up from each ocean", "Both floods reach it? An answer"],
                    [t_turn + 0.1, t_island, t_start, t_both], fs=15, fill=LIME))
figs["Flip"] = "\n".join(el)

# =============================================================== Card 11: a downhill path read backwards
C = 11
t_run, t_read, t_climbs, t_so, t_two = T(C, "If water"), T(C, "read that path"), T(C, "climbs from"), T(C, "So a flood"), T(C, "Two floods")
vals = [8, 8, 7, 1]
xs = [24, 90, 156, 222]
CELL = 56
Y = 84
el = []
for k, v in enumerate(vals):
    el.append(g("fade", 0.2, f'<rect x="{xs[k]}" y="{Y}" width="{CELL}" height="{CELL}" rx="9" fill="{MID}"/>'
                + f'<text class="code" x="{xs[k] + 28}" y="{Y + 36}" text-anchor="middle" font-size="22" font-weight="700" fill="{MUT}">{v}</text>'))
el.append(g("fade", 0.2, f'<rect x="292" y="{Y}" width="52" height="{CELL}" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>'
            + txt(318, Y + 34, "ocean", 13, LIME, weight=600)))
cx = [x + 28 for x in xs] + [318]
for k in range(4):
    el.append(arrow((cx[k], 58), (cx[k + 1], 58), LW, t_run + 0.3 + 0.55 * k, w=3.2, t0=8, t1=6, head=8))
el.append(g("fade", t_run, txt(180, 38, "water runs down", 15, LW, weight=600)))
for k in range(4):
    el.append(arrow((cx[3 - k + 1], 166), (cx[3 - k], 166), LIME, t_read + 0.3 + 0.7 * k, w=3.2, t0=8, t1=6, head=8))
el.append(g("fade", t_read + 0.1, txt(180, 196, "the flood climbs", 15, LIME, weight=600)))
for k, i in enumerate([3, 2, 1, 0]):
    el.append(f'<rect class="lit" style="--d:{t_so + 0.5 + 0.55 * k:.2f}s" x="{xs[i]}" y="{Y}" width="{CELL}" height="{CELL}" rx="9" fill="{LIME}"/>'
              + f'<text class="code" x="{xs[i] + 28}" y="{Y + 36}" text-anchor="middle" font-size="22" font-weight="700" fill="{MUT}">{vals[i]}</text>'
              + f'<text class="fade code" style="--d:{t_so + 0.7 + 0.55 * k:.2f}s" x="{xs[i] + 28}" y="{Y + 36}" text-anchor="middle" font-size="22" font-weight="700" fill="{G}">{vals[i]}</text>')
el.append(g("up", t_two, f'<rect x="24" y="218" width="150" height="52" rx="12" fill="{LIME}"/>' + txt(99, 242, "2 floods", 20, G, weight=700, cls="h")
            + txt(99, 261, "one per ocean", 12, G)))
el.append(g("up", t_two + 0.6, f'<rect x="186" y="218" width="150" height="52" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + txt(261, 242, "40,000", 20, CORAL, weight=700, cls="h") + txt(261, 261, "searches before", 12, MUT)))
figs["Backwards"] = "\n".join(el)


# =============================================================== Cards 12 and 13: the two floods
def flood_trace(seeds):
    seen = set(seeds)
    queue = deque(seeds)
    ring_of = {s: 0 for s in seeds}
    parent = {}
    order = list(seeds)
    while queue:
        r, c = queue.popleft()
        for a, b in near(H, r, c):
            if (a, b) not in seen and H[a][b] >= H[r][c]:
                seen.add((a, b))
                ring_of[(a, b)] = ring_of[(r, c)] + 1
                parent[(a, b)] = (r, c)
                queue.append((a, b))
                order.append((a, b))
    return order, ring_of, parent


PAC_ORDER, PAC_RING, PAC_PAR = flood_trace(PAC_SEEDS)
ATL_ORDER, ATL_RING, ATL_PAR = flood_trace(ATL_SEEDS)
assert PAC_ORDER == [p for p, _ in climb_order(H, PAC_SEEDS)]
assert ATL_ORDER == [p for p, _ in climb_order(H, ATL_SEEDS)]
assert [sum(1 for v in PAC_RING.values() if v == k) for k in range(4)] == [9, 4, 2, 1]
assert [sum(1 for v in ATL_RING.values() if v == k) for k in range(4)] == [9, 2, 2, 1]


def flood_card(C, seeds, order, ring_of, parent, color, ocean_first, flat_phrase=None, last_phrase="middle eight"):
    t_seed, t_r1, t_r2, t_r3, t_end = T(C, "Mark the nine"), T(C, "first ring"), T(C, "next ring"), T(C, "The last cell"), T(C, "That floods")
    ring_t = {1: t_r1 + 0.25, 2: t_r2 + 0.25, 3: t_r3 + 0.25}
    el = [base(d=0.2), oceans(0.2, 0.2)]
    seen_seed = set(seeds)
    for k, (r, c) in enumerate(seeds):
        el.append(mark(r, c, color, G, t_seed + 0.3 + 0.17 * k, stroke=LW if ((r, c) in ((0, 4), (4, 0)) and color == LIME) else None))
    count = {1: 0, 2: 0, 3: 0}
    for cell in order:
        k = ring_of[cell]
        if k == 0:
            continue
        d = ring_t[k] + 0.25 * count[k]
        count[k] += 1
        pr_, pc_ = parent[cell]
        el.append(mark(cell[0], cell[1], color, G, d))
        el.append(arrow(ctr(pr_, pc_), ctr(*cell), G, d + 0.1, w=3, t0=9, t1=9, head=7))
    el.append(caption(f"{len(order)} cells reached", t_end, color=color if color == LIME else LW))
    return "\n".join(el)


figs["PacificFlood"] = flood_card(12, PAC_SEEDS, PAC_ORDER, PAC_RING, PAC_PAR, LIME, True)
figs["AtlanticFlood"] = flood_card(13, ATL_SEEDS, ATL_ORDER, ATL_RING, ATL_PAR, LW, False)

# =============================================================== Card 14: both floods
C = 14
t_lay, t_keep, t_corner, t_bl, t_seven, t_all = T(C, "Lay"), T(C, "Keep the cells"), T(C, "top right corner"), T(C, "bottom left corner"), T(C, "Seven cells"), T(C, "in all")
gP, gA = (22, 70, 30, 27), (192, 70, 30, 27)
mini = []
for gm, label, color, SET, lx in ((gP, "Pacific flood", LIME, PAC_SET, 95), (gA, "Atlantic flood", LW, ATL_SET, 265)):
    mini.append(g("fade", t_lay, txt(lx, 56, label, 15, color, weight=600) + base(gm, None, digits=False, cls=None)))
    for k, (r, c) in enumerate(sorted(SET)):
        shared = (r, c) in ANS
        cell = mark(r, c, color, G, t_lay + 0.5 + 0.05 * k, gm, digits=False, cls=None)
        mini.append(g("pop", t_lay + 0.5 + 0.05 * k, cell) if shared else g("pop", t_lay + 0.5 + 0.05 * k, g("gone", t_keep + 0.1, cell)))
mini_g = g("out", t_corner - 1.2, "\n".join(mini))
el = [mini_g]
el.append(g("fade", t_corner - 0.8, base(GEO, None, cls=None) + oceans(0.0, 0.0).replace("fade", "")))
for k, (r, c) in enumerate(sorted(ANS)):
    d = {(0, 4): t_corner + 0.1, (4, 0): t_bl + 0.1}.get((r, c), t_seven + 0.1 + 0.2 * k)
    el.append(mark(r, c, LIME, G, d))
el.append(caption("Seven cells in both", t_all))
figs["Both"] = "\n".join(el)


# =============================================================== Cards 15 and 16: code
def source_lines(fn):
    src = open(os.path.join(HERE, "solution.py")).read()
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == fn:
            return ast.get_source_segment(src, node).split("\n")
    raise KeyError(fn)


KW = {"def", "while", "for", "in", "if", "continue", "return", "not", "and", "or"}


def tokens(line):
    ind = (len(line) - len(line.lstrip(" "))) // 4
    parts = []
    for m in re.finditer(r"[A-Za-z_][A-Za-z_0-9]*|\s+|.", line.strip()):
        t = m.group(0)
        if t.isspace() and parts:
            parts[-1] = (parts[-1][0] + t, parts[-1][1])
        else:
            parts.append((t, LIME if t in KW else LW))
    return ind, parts


def code_window(lines, hls, y0=8, lh=20, fs=13, d0=0.2):
    n = len(lines)
    h = 44 + (n - 1) * lh + 14
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for idxs, t_in, t_out in hls:
        for i in idxs:
            y = y0 + 44 + i * lh
            el = f'<rect x="14" y="{y - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>'
            el = g("fade", t_in, el)
            if t_out is not None:
                el = g("out", t_out, el)
            out.append(el)
    for i, line in enumerate(lines):
        ind, parts = tokens(line)
        width = 22 + 16 * ind + 7.85 * sum(len(t) for t, _ in parts)
        assert width <= 346, ("code line too wide", line, width)
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def hl_seq(items):
    """items: list of (line indices, start time); each highlight ends when the next starts."""
    res = []
    for k, (idxs, t) in enumerate(items):
        t_out = items[k + 1][1] - 0.05 if k + 1 < len(items) else None
        res.append((idxs, t, t_out))
    return res


CLIMB = source_lines("climb")
assert len(CLIMB) == 12 and CLIMB[0] == "def climb(h, seeds):"
C = 15
figs["CodeClimb"] = code_window(CLIMB, hl_seq([
    ([5], T(C, "A helper")), ([1, 2], T(C, "Put the edge")), ([3, 4], T(C, "Take a cell")),
    ([6, 7], T(C, "Skip a neighbour")), ([8], T(C, "If it is")), ([9, 10], T(C, "mark it and add"))]))
MAIN = source_lines("pacific_atlantic")
assert len(MAIN) == 10 and MAIN[0] == "def pacific_atlantic(h):"
C = 16
figs["CodeMain"] = code_window(MAIN, hl_seq([
    ([2, 3, 4, 5], T(C, "List the four")), ([6], T(C, "The Pacific")), ([7], T(C, "the Atlantic")),
    ([6, 7], T(C, "Each flood")), ([8, 9], T(C, "Return the cells"))]), lh=22)

# =============================================================== Card 17: cost
C = 17
t_search, t_each, t_queue = T(C, "Searching"), T(C, "Each flood"), T(C, "A queue")
el = [g("fade", t_search - 0.2, txt(28, 42, "Search from every cell", 15, LW, anchor="start", weight=600)),
      g("grow", t_search, f'<rect x="28" y="52" width="304" height="30" rx="8" fill="{CORAL}"/>'),
      g("fade", t_search + 0.9, txt(40, 73, "1,600,000,000 visits", 16, INK, anchor="start", weight=700)),
      g("fade", t_each - 0.2, txt(28, 132, "Two floods", 15, LW, anchor="start", weight=600)),
      g("grow", t_each, f'<rect x="28" y="142" width="4" height="30" rx="2" fill="{LIME}"/>'),
      g("fade", t_each + 0.5, txt(44, 163, "80,000 visits", 16, LIME, anchor="start", weight=700)),
      g("pop", t_each + 1.6, f'<rect x="88" y="196" width="184" height="34" rx="17" fill="{LIME}"/>' + txt(180, 219, "20,000 times fewer", 16, G, weight=700)),
      g("up", t_queue, f'<rect x="28" y="240" width="304" height="40" rx="12" fill="{P}"/>' + txt(46, 266, "✓", 19, LIME, anchor="start", weight=700)
        + txt(74, 265, "A queue, so no deep calls", 15, LW, anchor="start"))]
figs["Cost"] = "\n".join(el)

# =============================================================== Card 18: flat ground
C = 18
t_only, t_stops, t_lost, t_six, t_step = T(C, "Climb only"), T(C, "stops at"), T(C, "is lost"), T(C, "six cells"), T(C, "Step to")
vals = [7, 8, 8]
sx = [104, 184, 264]
S = 56


def strip(y, title, tt, blocked, t_all):
    out = [g("fade", tt, txt(180, y - 8, title, 15, MUT, weight=600)),
           g("fade", 0.2, f'<rect x="16" y="{y}" width="56" height="{S}" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>' + txt(44, y + 34, "ocean", 13, LIME, weight=600))]
    for k in range(3):
        cell_c = (sx[k] + S / 2, y + S / 2)
        prev_c = (44, y + S / 2) if k == 0 else (sx[k - 1] + S / 2, y + S / 2)
        ink = MUT
        out.append(g("fade", 0.2, f'<rect x="{sx[k]}" y="{y}" width="{S}" height="{S}" rx="9" fill="{MID}"/>'
                     f'<text class="code" x="{sx[k] + 28}" y="{y + 36}" text-anchor="middle" font-size="22" font-weight="700" fill="{ink}">{vals[k]}</text>'))
        ts = t_all[k]
        if blocked and k == 2:
            bad = arrow(prev_c, cell_c, CORAL, None, cls=None, w=3.2, t0=30, t1=30, head=8) + txt((prev_c[0] + cell_c[0]) / 2, y + S / 2 - 12, "✗", 19, CORAL, weight=700)
            out.append(g("fade", ts, g("shake", ts + 0.3, bad)))
        else:
            out.append(arrow(prev_c, cell_c, LIME, ts - 0.2, w=3.2, t0=30, t1=30, head=8))
            out.append(f'<rect class="lit" style="--d:{ts:.2f}s" x="{sx[k]}" y="{y}" width="{S}" height="{S}" rx="9" fill="{LIME}"/>'
                       f'<text class="code" x="{sx[k] + 28}" y="{y + 36}" text-anchor="middle" font-size="22" font-weight="700" fill="{MUT}">{vals[k]}</text>'
                       f'<text class="fade code" style="--d:{ts + 0.2:.2f}s" x="{sx[k] + 28}" y="{y + 36}" text-anchor="middle" font-size="22" font-weight="700" fill="{G}">{vals[k]}</text>')
    return "\n".join(out)


el = [strip(34, "climb only if strictly higher", t_only, True, [t_only + 0.9, t_only + 1.9, t_stops]),
      strip(150, "climb if at least as high", t_step, False, [t_step + 0.6, t_step + 1.4, t_step + 2.2]),
      swap_text(180, 266, ["Strict: the middle eight is lost, 6 cells"], [t_six], fs=15, fill=CORAL),
      caption("At least as high: all 7 cells", t_step + 2.6, y=290)]
# the strict count really is six
assert len(pacific_atlantic_strict(H)) == 6
figs["FlatGround"] = "\n".join(el)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not CARDS else "(timed from the manifest)")
