"""Generate the lc-n-queens short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-n-queens/figures.py src/components/shorts/figures/lc-n-queens
Set SHORT_YAML to read a draft YAML instead of src/content/shorts/lc-n-queens.yaml.
Walk timings come from public/shorts/lc-n-queens/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import attacks, draw, looks, safe, solve_every_board, solve_n_queens, trace  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-n-queens"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- everything the figures claim (the same facts are tested in test_solution.py) ----------
EV = trace(5)
ANSWERS = [e[1] for e in EV if e[0] == "found"]
assert len(ANSWERS) == 10 == len(solve_every_board(5)) and ANSWERS[:2] == [(0, 2, 4, 1, 3), (0, 3, 1, 4, 2)]
COUNTS = [len(solve_n_queens(n)) for n in range(1, 9)] + [352]          # n = 9 is checked by the tests
assert COUNTS == [1, 0, 0, 2, 10, 4, 40, 92, 352]
BOARDS9, SQUARES9, LOOKS9, LOOKUPS9 = 9 ** 9, 72_378, 243_009, 110_963   # measured by the tests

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


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None, hl_out=None):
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
            bar_ = f'<rect class="fade" style="--d:{t_hl:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>'
            t_out = hl_out[hl.index(i)] if hl_out else None
            out.append(bar_ if t_out is None else g("out", t_out, bar_))
        if not parts:
            continue
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "while", "True", "False", "or", "continue"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok.rstrip(":") in KW else LW
        if parts and (tok.isspace() or parts[-1][1] == col):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, col))
    return parts


def body_of(name):
    """The lines of a top level function, without blank lines."""
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {name}("))
    out = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        if l.strip():
            out.append(l)
    return out


SOLVE, DRAW = body_of("solve_n_queens"), body_of("draw")


def pick(body, first, last, left=0):
    """Lines of body from the one starting `first` to the one starting `last`, shown `left` levels further left."""
    i = next(k for k, l in enumerate(body) if l.strip().startswith(first))
    j = next(k for k in range(i, len(body)) if body[k].strip().startswith(last))
    CODE_SHOWN.extend(body[i:j + 1])
    return [((len(l) - len(l.lstrip())) // 4 - left, colour_line(l)) for l in body[i:j + 1]]


def line(x1, y1, x2, y2, col=LW, w=3, cls="", d=0.0, dash=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    pl = ' pathLength="1"' if cls == "draw" else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path{a}{pl} d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{da}/>'


def life(body, t_in, t_out=None, cls="fade"):
    """Shown from t_in, gone at t_out. t_in of None means it is there from the start."""
    el = body if t_in is None else g(cls, t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk(inner, hops):
    """inner is drawn at its last place. hops: (time, from_x - to_x, from_y - to_y)."""
    for d, dx, dy in hops:
        inner = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{inner}</g>'
    return inner


def queen(x, y, s, col=LIME):
    """A small crown centred on x, y, sized for a cell of s (from the backtracking short)."""
    k = s / 34
    pts = [(-10, 7), (-12, -6), (-5, 1), (0, -10), (5, 1), (12, -6), (10, 7)]
    d = "M" + " L".join(f"{x + a * k:.1f} {y + b * k:.1f}" for a, b in pts) + " Z"
    tips = "".join(f'<circle cx="{x + a * k:.1f}" cy="{y + b * k:.1f}" r="{2.2 * k:.1f}" fill="{col}"/>' for a, b in [(-12, -7), (0, -11), (12, -7)])
    base = f'<rect x="{x - 10 * k:.1f}" y="{y + 9 * k:.1f}" width="{20 * k:.1f}" height="{3.5 * k:.1f}" rx="{1.5 * k:.1f}" fill="{col}"/>'
    return f'<path d="{d}" fill="{col}"/>{tips}{base}'


class Chess:
    def __init__(self, x0, y0, s, n=5):
        self.x0, self.y0, self.s, self.n = x0, y0, s, n

    def ctr(self, r, c):
        return self.x0 + (c + 0.5) * self.s, self.y0 + (r + 0.5) * self.s

    def base(self, labels=False, d_labels=None):
        s, n = self.s, self.n
        out = [f'<rect x="{self.x0 + c * s:g}" y="{self.y0 + r * s:g}" width="{s:g}" height="{s:g}" fill="{MID if (r + c) % 2 == 0 else P}"/>'
               for r in range(n) for c in range(n)]
        out.append(f'<rect x="{self.x0:g}" y="{self.y0:g}" width="{n * s:g}" height="{n * s:g}" fill="none" stroke="{MID}" stroke-width="2" rx="3"/>')
        if labels:
            lab = "".join(txt(self.x0 + (k + 0.5) * s, self.y0 - 7, str(k), 13) + txt(self.x0 - 10, self.y0 + (k + 0.5) * s + 5, str(k), 13) for k in range(n))
            out.append(lab if d_labels is None else g("fade", d_labels, lab))
        return "".join(out)

    def queen(self, r, c, col=LIME):
        return queen(*self.ctr(r, c), self.s, col)

    def fill(self, r, c, col, pad=2, op=1):
        o = f' opacity="{op}"' if op != 1 else ""
        return f'<rect x="{self.x0 + c * self.s + pad:g}" y="{self.y0 + r * self.s + pad:g}" width="{self.s - 2 * pad:g}" height="{self.s - 2 * pad:g}" rx="4" fill="{col}"{o}/>'

    def no(self, r, c):
        """An attacked square."""
        x, y = self.ctr(r, c)
        a = self.s * 0.16
        return (self.fill(r, c, CORAL, 3) + f'<path d="M{x - a:g} {y - a:g} L{x + a:g} {y + a:g} M{x + a:g} {y - a:g} L{x - a:g} {y + a:g}" '
                f'stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>')

    def ring(self, r, c, col=LW, w=3):
        return f'<rect x="{self.x0 + c * self.s + 1.5:g}" y="{self.y0 + r * self.s + 1.5:g}" width="{self.s - 3:g}" height="{self.s - 3:g}" rx="5" fill="none" stroke="{col}" stroke-width="{w}"/>'

    def rowframe(self, r, col=LW):
        return f'<rect x="{self.x0 - 2:g}" y="{self.y0 + r * self.s - 1:g}" width="{self.n * self.s + 4:g}" height="{self.s + 2:g}" rx="6" fill="none" stroke="{col}" stroke-width="2.5"/>'

    def lines(self, r, c):
        """End points of the row, column, down diagonal and up diagonal through a square."""
        n, h = self.n, self.s * 0.36
        k1, k2 = min(r, c), min(n - 1 - r, n - 1 - c)
        j1, j2 = min(r, n - 1 - c), min(n - 1 - r, c)
        row = (*self.ctr(r, 0), *self.ctr(r, n - 1))
        col = (*self.ctr(0, c), *self.ctr(n - 1, c))
        dn = (*self.ctr(r - k1, c - k1), *self.ctr(r + k2, c + k2))
        up = (*self.ctr(r + j2, c - j2), *self.ctr(r - j1, c + j1))
        return {"row": (row[0] - h, row[1], row[2] + h, row[3]), "col": (col[0], col[1] - h, col[2], col[3] + h),
                "down": (dn[0] - h, dn[1] - h, dn[2] + h, dn[3] + h), "up": (up[0] - h, up[1] + h, up[2] + h, up[3] - h)}


def tick(cx, cy, r=9, d=0.0):
    return g("pop", d, f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{LIME}"/><path d="M{cx - r * .45:g} {cy:g} L{cx - r * .1:g} {cy + r * .38:g} L{cx + r * .5:g} {cy - r * .42:g}" '
             f'fill="none" stroke="{G}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')


def num(v):
    return str(v).replace("-", "−")


def chip(x, y, v, col=LIME, ink=G, w=24, h=24):
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{col}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + 5:g}" text-anchor="middle" font-size="14" font-weight="600" fill="{ink}">{num(v)}</text>')


class Sets:
    """Three panels: columns, down diagonals (row minus column), up diagonals (row plus column).
    Slot k of each holds the number added by the queen in row k."""
    NAMES = [("col", "columns", ""), ("down", "down", "row − col"), ("up", "up", "row + col")]

    def __init__(self, x=204, y=24, w=148, pitch=54):
        self.x, self.y, self.w, self.p = x, y, w, pitch

    def base(self):
        out = []
        for k, (_, name, how) in enumerate(self.NAMES):
            y = self.y + k * self.p
            out.append(f'<rect x="{self.x}" y="{y}" width="{self.w}" height="48" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>')
            out.append(bold(self.x + 8, y + 15, name, 13, LW, "start"))
            if how:
                out.append(txt(self.x + self.w - 8, y + 15, how, 12, MUT, "end"))
        return "".join(out)

    def spot(self, which, slot):
        k = [n for n, _, _ in self.NAMES].index(which)
        return self.x + 7 + slot * 27, self.y + k * self.p + 20

    def chip(self, which, slot, v, col=LIME, ink=G):
        return chip(*self.spot(which, slot), v, col, ink)

    def ring(self, which, slot, col=CORAL):
        x, y = self.spot(which, slot)
        return f'<rect x="{x - 2:g}" y="{y - 2:g}" width="28" height="28" rx="8" fill="none" stroke="{col}" stroke-width="3"/>'


def three(r, c):
    return {"col": c, "down": r - c, "up": r + c}


def schedule(events, anchors, first=0.3):
    """Times for every event: anchored ones as given, the others evenly between their neighbours."""
    ts = [anchors.get(k) for k in range(len(events))]
    if ts[0] is None:
        ts[0] = first
    known = [k for k, t in enumerate(ts) if t is not None]
    assert known[-1] == len(events) - 1
    for a, b in zip(known, known[1:]):
        assert ts[b] > ts[a], (events[a], ts[a], events[b], ts[b])
        for k in range(a + 1, b):
            ts[k] = ts[a] + (ts[b] - ts[a]) * (k - a) / (b - a)
    return ts


def search_scene(bd, start, events, ts, sets=None, frame=True, end_keep=True):
    """Queens, crosses, the row frame and the sets, driven by the trace. start: queens already placed."""
    n = bd.n
    under, marks, qs, chips, hits = [], [], [], [], []
    live = {r: (c, None) for r, c in enumerate(start)}
    cur = min(len(start), n - 1)
    rows = [(None, cur)]

    def close(r, t_out):
        c, t_in = live.pop(r)
        qs.append(life(bd.queen(r, c), t_in, t_out, "pop"))
        if sets:
            for which, v in three(r, c).items():
                chips.append(life(sets.chip(which, r, v), t_in, t_out, "pop"))

    for k, (e, t) in enumerate(zip(events, ts)):
        if e[0] == "place":
            live[e[1]] = (e[2], t)
            if e[1] + 1 < n:
                rows.append((t + 0.15, e[1] + 1))
        elif e[0] == "undo":
            close(e[1], t)
            rows.append((t, e[1]))
        elif e[0] == "skip":
            nxt = next((ts[j] for j in range(k + 1, len(events)) if events[j][0] not in ("skip", "dead")), None)
            marks.append(life(bd.no(e[1], e[2]), t, None if nxt is None else max(nxt + 0.2, t + 0.5), "fade"))
            if sets:
                why, (r, c) = e[3], e[1:3]
                owner = next(q for q, (qc, _) in live.items() if three(q, qc)[why] == three(r, c)[why])
                hits.append(life(sets.ring(why, owner), t, t + 0.55))
    for r in list(live):
        close(r, None)
    if frame:
        hops = [(t, 0, (rows[i][1] - r) * bd.s) for i, (t, r) in enumerate(rows[1:]) if rows[i][1] != r]
        under.append(walk(bd.rowframe(rows[-1][1]), hops))
    return "\n".join(marks + qs + under + chips + hits)


figs = {}

# ============================================================ Cover
B = Chess(80, 20, 40)
COVER = ANSWERS[4]
cov = [B.base()]
cov += [g("pop", 0.3 + 0.3 * r, B.queen(r, c)) for r, c in enumerate(COVER)]
cov.append(caption("5 queens: 10 ways", 2.0, y=262, fs=22))
figs["Cover"] = "\n".join(cov)

# ============================================================ Card 2: how a queen attacks
C = card("Place the queens")
t_place, t_row, t_col, t_diag, t_off, t_works = (at(C, "a queen attacks"), at(C, "its row", 1), at(C, "its column", 1), at(C, "both diagonals", 1),
                                                 at(C, "every other queen"), at(C, "here is one way"))
A2 = ANSWERS[2]
assert A2 == (1, 3, 0, 2, 4)
ql = [B.base()]
L = B.lines(1, 3)
t_gone = t_works - 0.1
for w_, t in (("row", t_row), ("col", t_col), ("down", t_diag), ("up", t_diag + 0.4)):
    ql.append(g("out", t_gone, line(*L[w_], CORAL, 4, "draw", t)))
ql.append(g("pop", t_place - 0.6, f'<circle cx="{B.ctr(1, 3)[0]:g}" cy="{B.ctr(1, 3)[1]:g}" r="17" fill="{P}"/>' + B.queen(1, 3)))
others = [r for r in range(5) if r != 1]
for k, r in enumerate(others):
    assert not attacks(1, 3, r, A2[r])
    ql.append(g("pop", t_off + 0.45 * k, B.queen(r, A2[r])))
t_five = at(C, "place five queens")
ql.append(life(bold(180, 259, "5 rows, 5 columns", 16), at(C, "five rows"), t_five - 0.3))
for k in range(5):
    ql.append(life(queen(112 + 34 * k, 253, 32), t_five + 0.18 * k, t_place - 0.7, "pop"))
ql.insert(1, g("out", t_five, "".join(g("fade", at(C, "five rows") + 0.12 * k, B.rowframe(k, MUT)) for k in range(5))))
ql.append(status_panel(236, ["", "one queen and its lines", "the others stay off its lines", "no two attack"], [0.0, t_place - 0.3, t_off, t_works], h=34, fs=16))
ql.insert(1, ql.pop())
figs["QueenLines"] = "\n".join(ql)

# ============================================================ Card 3: rows become strings
C = card("Return every answer")
t_wr, t_one, t_ten, t_all = at(C, "write each row"), at(C, "so one answer"), at(C, "five queens have ten"), at(C, "return all ten")
S3 = Chess(22, 16, 32)
bt = [S3.base()] + [S3.queen(r, c) for r, c in enumerate(A2)]
rows3 = draw(A2, 5)
step = (t_one - 0.3 - t_wr) / 5
tr = [t_wr + step * k for k in range(5)]
frame_hops = [(tr[k], 0, -32) for k in range(1, 5)]
bt.append(life(walk(S3.rowframe(4), frame_hops), tr[0], t_one + 0.2))
for r, s in enumerate(rows3):
    y = S3.ctr(r, 0)[1] + 6
    bt.append(line(190, y - 6, 208, y - 6, MUT, 2, "draw", tr[r] + 0.15))
    bt.append(txt(216, y, f'"{s}"', 18, LW, "start", ' font-weight="600" class="code"', "fade", tr[r] + 0.3))
bt.append(g("fade", t_one, f'<rect x="210" y="18" width="98" height="156" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
bt.append(bold(316, 88, "one", 13, LIME, "start", "fade", t_one) + bold(316, 104, "answer", 12, LIME, "start", "fade", t_one))
for k, a in enumerate(ANSWERS):
    m = Chess(18 + 33 * k, 200, 5.4)
    bt.append(g("pop", t_ten + 0.12 * k, m.base() + "".join(f'<circle cx="{m.ctr(r, c)[0]:g}" cy="{m.ctr(r, c)[1]:g}" r="2.5" fill="{LIME}"/>' for r, c in enumerate(a))))
bt.append(caption("all 10 answers for 5 queens", t_all, y=262))
figs["BoardToText"] = "\n".join(bt)

# ============================================================ Card 4: sizes
C = card("The board goes")
t1, t2, t2b, t3, t3b, t9 = (at(C, "one queen has"), at(C, "two queens have"), at(C, "because the first"), at(C, "three queens have"),
                            at(C, "return an empty list"), at(C, "nine queens have"))
sz = []
b1, b2, b3 = Chess(30, 66, 34, 1), Chess(104, 48, 34, 2), Chess(218, 30, 34, 3)
sz.append(g("fade", t1 - 0.2, b1.base()) + g("pop", t1 + 0.2, b1.queen(0, 0)))
sz.append(g("fade", t2 - 0.2, b2.base()) + g("pop", t2 + 0.2, b2.queen(0, 0)))
for k, (r, c) in enumerate([(0, 1), (1, 0), (1, 1)]):
    assert attacks(0, 0, r, c)
    sz.append(g("fade", t2b + 0.4 * k, b2.no(r, c)))
sz.append(g("fade", t3 - 0.2, b3.base()) + g("pop", t3 + 0.1, b3.queen(0, 0)) + g("pop", t3 + 0.5, b3.queen(1, 2)))
for c in range(3):
    assert not safe([0, 2], c)
    sz.append(g("fade", t3 + 0.9 + 0.2 * c, b3.no(2, c)))
sz.append(bold(47, 152, "1 answer", 14, LIME, cls="fade", d=t1 + 0.5))
sz.append(bold(138, 152, "none", 14, CORAL, cls="fade", d=t2b + 1.3))
sz.append(bold(269, 152, "none: return [ ]", 14, CORAL, cls="fade", d=t3b))
sz.append(f'<rect x="12" y="166" width="336" height="124" rx="10" fill="{P}"/>')
sz.append(txt(24, 186, "answers for each n", 13, MUT, "start"))
t_bar = {1: t1 + 0.5, 2: t2b + 1.3, 3: t3b}
for n, v in enumerate(COUNTS, 1):
    x = 24 + (n - 1) * 36
    t = t_bar.get(n, t9 - 0.5 + 0.12 * (n - 4))
    h = 64 * v / 352
    if v:
        sz.append(g("up", t, f'<rect x="{x}" y="{268 - max(h, 1.5):.1f}" width="26" height="{max(h, 1.5):.1f}" fill="{LIME}"/>'))
    sz.append(bold(x + 13, 263 - h, str(v), 13, LIME if v else CORAL, cls="fade", d=t))
    sz.append(txt(x + 13, 284, str(n), 13, LW))
figs["Sizes"] = "\n".join(sz)

# ============================================================ Card 5: what stays the same?
C = card("What do squares")
t0, ta, tb, tc, tq, tw = (at(C, "start at row one"), at(C, "step one row down"), at(C, "then do it again"), at(C, "and again"),
                          at(C, "both numbers keep"), at(C, "something about the pair"))
D5 = Chess(34, 34, 38)
PATH = [(1, 0), (2, 1), (3, 2), (4, 3)]
tp = [t0, ta + 0.9, tb + 0.5, tc + 0.4]
sd = [D5.base(True, 0.4)]
for (r, c), t in zip(PATH, tp):
    sd.append(g("fade", t, D5.fill(r, c, LW, 4, 0.3)))
x, y = D5.ctr(4, 3)
sd.append(g("pop", t0, walk(f'<circle cx="{x:g}" cy="{y:g}" r="11" fill="{LIME}"/>', [(t - 0.2, -38, -38) for t in tp[1:]])))
for k, (name, vals) in enumerate((("row", [r for r, _ in PATH]), ("column", [c for _, c in PATH]))):
    y = 40 + 62 * k
    sd.append(f'<rect x="248" y="{y}" width="100" height="54" rx="10" fill="{P}"/>' + txt(260, y + 32, name, 14, MUT, "start"))
    sd.append(swap_text(328, y + 35, [str(v) for v in vals], tp, fs=24, fill=LW))
    sd.append(g("fade", tq, f'<rect x="248" y="{y}" width="100" height="54" rx="10" fill="none" stroke="{MUT}" stroke-width="2"/>'))
sd.append(g("pop", tw, f'<rect x="248" y="164" width="100" height="60" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="6 5"/>'
            + bold(298, 204, "?", 28, LIME)))
sd.append(caption("What stays the same?", tw + 0.6, y=264, fs=18))
figs["SameDiagonal"] = "\n".join(sd)

# ============================================================ Card 7: every board
C = card("Fill every row")
t_each, t_five, t_try, t_full, t_n = (at(C, "each row holds"), at(C, "each queen has five"), at(C, "try every mix"), at(C, "when a board is full"), at(C, "three thousand one hundred"))
SEQ = [(0, 0, 0, a, b) for a, b in [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (1, 1), (1, 2)]]
assert all(list(q) not in [list(a) for a in ANSWERS] for q in SEQ)
ts = [t_try + (t_n - 0.5 - t_try) * k / len(SEQ) for k in range(len(SEQ))]
F = Chess(20, 34, 36)
fc = [F.base()]
for r in range(5):
    seq_c = [q[r] for q in SEQ]
    hops = [(ts[k], (seq_c[k - 1] - seq_c[k]) * F.s, 0) for k in range(1, len(SEQ)) if seq_c[k] != seq_c[k - 1]]
    fc.append(g("pop", t_each + 0.3 * r, walk(F.queen(r, seq_c[-1], LW), hops)))
    # the wheel beside the row: which column its queen is in
    y = F.y0 + r * F.s
    fc.append(g("fade", t_five + 0.1 * r, f'<rect x="212" y="{y + 3:g}" width="34" height="{F.s - 6}" rx="7" fill="{LW}"/>'))
    vals, tt = [str(seq_c[0])], [t_five + 0.1 * r]
    for k in range(1, len(SEQ)):
        if seq_c[k] != seq_c[k - 1]:
            vals.append(str(seq_c[k]))
            tt.append(ts[k] + 0.1)
    fc.append(swap_text(229, y + F.s / 2 + 6, vals, tt, fs=17, fill=G))
fc.append(txt(229, 26, "column", 13, MUT, cls="fade", d=t_five))
fc.append(f'<rect x="262" y="34" width="86" height="180" rx="12" fill="{P}"/>' + txt(305, 60, "boards", 14, MUT))
fc.append(swap_text(305, 98, [str(k + 1) for k in range(len(SEQ))] + ["3,125"], ts + [t_n], fs=24, fill=LW, final_fill=CORAL))
fc.append(txt(305, 138, "attack?", 13, MUT, cls="fade", d=ts[0]))
for k, t in enumerate(ts):
    fc.append(life(cross(305, 164, 12, t + 0.2), None, (ts + [t_n])[k + 1] - 0.15))
fc.append(g("fade", t_n + 0.7, bold(305, 168, "10", 24, LIME) + txt(305, 190, "work", 14, LIME)))
fc.append(caption("5 × 5 × 5 × 5 × 5 = 3,125 boards", t_n + 0.3, y=258, fs=17, color=LW))
figs["FillAndCheck"] = "\n".join(fc)

# ============================================================ Card 8: bad starts
C = card("One bad pair")
t_f, t_s, t_att, t_125, t_13, t_9 = (at(C, "column zero", 1), at(C, "column one", 1), at(C, "they attack"), at(C, "one hundred and twenty five"),
                                    at(C, "thirteen of"), at(C, "nine queens make"))
M = Chess(20, 40, 28)
bs = [M.base(), txt(90, 30, "one start", 13, MUT)]
bs.append(g("pop", t_f, M.queen(0, 0, LW)) + g("pop", t_s, M.queen(1, 1, LW)))
bs.append(line(M.ctr(0, 0)[0] - 9, M.ctr(0, 0)[1] - 9, M.ctr(1, 1)[0] + 9, M.ctr(1, 1)[1] + 9, CORAL, 4, "draw", t_att))
for r in (2, 3, 4):
    y = M.ctr(r, 0)[1]
    bs.append(g("fade", t_125 - 0.4 + 0.25 * (r - 2), f'<rect x="24" y="{y - 11:g}" width="132" height="22" rx="5" fill="{G}" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 4"/>' + bold(90, y + 5, "5 ways", 13, LW)))
bs.append(bold(90, 200, "125 boards, all fail", 14, CORAL, cls="fade", d=t_125 + 0.6))
TX, TY, TP = 212, 52, 26
bad = [(a, b) for a in range(5) for b in range(5) if attacks(0, a, 1, b)]
assert len(bad) == 13 and (0, 1) in bad
bs.append(txt(TX + 64, 30, "first queen", 13, MUT) + "".join(txt(TX + a * TP + 12, 46, str(a), 12, MUT) for a in range(5)))
bs.append(f'<text x="{TX - 28}" y="{TY + 64}" text-anchor="middle" font-size="13" fill="{MUT}" transform="rotate(-90 {TX - 28} {TY + 64})">second queen</text>')
bs.append("".join(txt(TX - 10, TY + b * TP + 16, str(b), 12, MUT) for b in range(5)))
rank = 0
for b in range(5):
    for a in range(5):
        tile = lambda col: f'<rect x="{TX + a * TP}" y="{TY + b * TP}" width="23" height="23" rx="5" fill="{col}"/>'
        bs.append(tile(MID))
        if (a, b) == (0, 1):
            bs.append(g("pop", t_att + 0.3, tile(CORAL)))
        elif (a, b) in bad:
            rank += 1
            bs.append(g("pop", t_13 + 0.1 * rank, tile(CORAL)))
        else:
            bs.append(g("fade", t_13 + 1.4, tile(LIME)))
bs.append(bold(TX + 64, 200, "13 of 25 starts fail", 14, CORAL, cls="fade", d=t_13 + 0.6))
bs.append(g("fade", t_9 - 0.1, f'<rect x="16" y="220" width="328" height="64" rx="12" fill="{P}"/>' + txt(180, 242, "9 queens", 14, MUT) + bold(180, 270, f"{BOARDS9:,} boards", 22, CORAL)))
figs["BadStarts"] = "\n".join(bs)

# ============================================================ Card 9: check early, take back
C = card("Check each queen")
i = next(k for k, e in enumerate(EV) if e[:3] == ("place", 2, 0) and EV[k + 4][:3] == ("place", 3, 3))
j = next(k for k in range(i, len(EV)) if EV[k][0] == "found")
E9 = EV[i + 1:j]
assert EV[j] == ("found", (1, 4, 2, 0, 3)) and [e[0] for e in E9[:10]] == ["skip"] * 3 + ["place"] + ["skip"] * 5 + ["dead"]
ix = {e[:3]: k for k, e in enumerate(E9)}
t_skip, t_no, t_back, t_else, t_bef, t_mv, t_pat = (at(C, "skip a square"), at(C, "if a row has"), at(C, "take back the last"), at(C, "if that one has nowhere"),
                                                    at(C, "take back the one before"), at(C, "move it on"), at(C, "this is the backtracking"))
last9 = len(E9) - 1
assert E9[last9][:3] == ("place", 4, 3)
anch = {0: t_skip, ix[("place", 3, 3)]: t_no - 0.5, ix[("place", 3, 3)] + 1: t_no + 0.2, 9: t_back - 0.2, ix[("undo", 3, 3)]: t_back + 0.2,
        ix[("skip", 3, 4)]: t_else + 0.5, ix[("undo", 2, 0)]: t_bef + 0.3, ix[("place", 2, 2)]: t_mv + 0.2, ix[("place", 3, 0)]: t_mv + 1.3, last9: t_mv + 2.5}
T9 = schedule(E9, anch)
K = Chess(34, 32, 34)
ce = [K.base(True), search_scene(K, (1, 4, 0), E9, T9)]
pills = [("skip attacked", CORAL, INK, T9[0], [T9[0]]), ("place a safe one", LIME, G, T9[3], []), ("take it back", LW, G, T9[ix[("undo", 3, 3)]], [])]
for k, (s, col, ink, t, _) in enumerate(pills):
    y = 44 + 52 * k
    ce.append(f'<rect x="222" y="{y}" width="130" height="38" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>' + bold(287, y + 24, s, 14, MUT))
    ce.append(g("pop", t, f'<rect x="222" y="{y}" width="130" height="38" rx="10" fill="{col}"/>' + bold(287, y + 24, s, 14, ink)))
t_done = T9[last9] + 0.5
ce.append(g("fade", t_pat, f'<rect x="58" y="246" width="244" height="34" rx="17" fill="{LIME}"/>' + bold(180, 268, "Backtracking · Part 18", 16, G)))
ce.append(swap_text(119, 226, ["row 3", "row 4: no safe square", "take back row 3", "nothing else fits", "take back row 2", "row 2 moves on", "an answer ✓"],
                    [T9[0], T9[4], T9[ix[("undo", 3, 3)]], T9[ix[("skip", 3, 4)]], T9[ix[("undo", 2, 0)]], T9[ix[("place", 2, 2)]], t_done], fs=15, final_fill=LIME))
figs["CheckEarly"] = "\n".join(ce)

# ============================================================ Card 10: looking back
C = card("Every test looks")
t_four, t_cmp, t_12, t_9, t_same = at(C, "four queens stand"), at(C, "we test the last"), at(C, "takes twelve looks"), at(C, "with nine queens"), at(C, "at the same few")
QS = [0, 2, 4, 1]
per = [looks(QS, c) for c in range(5)]
assert per == [1, 4, 2, 4, 1] and sum(per) == 12
tl0, tl1 = t_cmp + 0.2, t_12 + 0.4
lt = [tl0 + (tl1 - tl0) * k / 12 for k in range(12)]
lb = [K.base(True)]
under, over, k, starts = [], [], 0, []
for c in range(5):
    starts.append(lt[k])
    sq_end = lt[k + per[c]] if k + per[c] < 12 else lt[-1] + 0.9
    for q in range(per[c]):
        hit = q == per[c] - 1 and not safe(QS, c)
        x1, y1 = K.ctr(q, QS[q])
        x2, y2 = K.ctr(4, c)
        under.append(life(line(x1, y1, x2, y2, CORAL if hit else LW, 4 if hit else 3), lt[k], sq_end - 0.1, "pop" if hit else "fade"))
        over.append(life(K.ring(q, QS[q], CORAL if hit else LW), lt[k], sq_end - 0.1, "pop"))
        k += 1
    done = lt[k - 1] + 0.3
    over.append(g("fade", done, K.no(4, c) if not safe(QS, c) else tick(*K.ctr(4, c), 12, done)))
    y = 52 + 30 * c
    word = "look" if per[c] == 1 else "looks"
    lb.append(g("fade", done, f'<rect x="222" y="{y - 18}" width="130" height="26" rx="7" fill="{P}"/>' + txt(232, y, f"column {c}", 13, MUT, "start") + bold(342, y, f"{per[c]} {word}", 13, LW, "end")))
hops = [(starts[c], -K.s, 0) for c in range(1, 5)]
lb += under + [K.queen(r, c, LIME) for r, c in enumerate(QS)] + over
lb.append(life(walk(K.ring(4, 4, LW), hops), starts[0] - 0.1, lt[-1] + 0.6))
lb.append(bold(287, 208, "12 looks", 16, CORAL, cls="fade", d=tl1 + 0.5))
lb.append(g("fade", t_9 - 0.1, f'<rect x="16" y="222" width="328" height="62" rx="12" fill="{P}"/>' + txt(180, 244, "9 queens, the whole search", 14, MUT) + bold(180, 270, f"{LOOKS9:,} looks", 21, CORAL)))
figs["LookBack"] = "\n".join(lb)

# ============================================================ Card 11: a number for each diagonal
C = card("Every diagonal has")
t_dn, t_dm, t_up, t_um, t_one = at(C, "some diagonals run"), at(C, "row minus column"), at(C, "the others run"), at(C, "row plus column"), at(C, "so one number")
ln = []
for x0, name, how, f, t_run, t_num, hot in ((26, "down diagonals", "row − column", lambda r, c: r - c, t_dn, t_dm, 1),
                                           (208, "up diagonals", "row + column", lambda r, c: r + c, t_up, t_um, 3)):
    N = Chess(x0, 62, 28)
    lo = min(f(r, c) for r in range(5) for c in range(5))
    ln.append(N.base(True))
    cells = [(r, c) for r in range(5) for c in range(5) if f(r, c) == hot]
    ln += [g("fade", t_num + 1.3, N.fill(r, c, LIME, 1.5)) for r, c in cells]
    k_ = "down" if name.startswith("down") else "up"
    for r, c in ((0, 0), (0, 2), (2, 0)) if k_ == "down" else ((4, 0), (2, 0), (4, 2)):
        ln.append(life(line(*N.lines(r, c)[k_], MUT, 3, "draw", t_run + 0.2), None, t_num - 0.1))
    for r in range(5):
        for c in range(5):
            v = f(r, c)
            t = t_num + 0.12 * (v - lo)
            x, y = N.ctr(r, c)
            ln.append(txt(x, y + 5, num(v), 13, LW, extra=' font-weight="600"', cls="fade", d=t))
            if v == hot:
                ln.append(bold(x, y + 5, num(v), 13, G, cls="fade", d=t_num + 1.3))
    ln.append(bold(x0 + 70, 26, name, 15, LW, cls="fade", d=t_run))
    ln.append(bold(x0 + 70, 226, how, 16, LIME, cls="fade", d=t_num))
ln.append(caption("one number, one whole diagonal", t_one, y=268, fs=17))
figs["LineNumbers"] = "\n".join(ln)

# ============================================================ Card 12: three sets
C = card("Three sets remember")
t_c, t_d, t_u, t_new, t_test, t_any, t_free = (at(C, "a set of columns"), at(C, "a set of down"), at(C, "a set of up"), at(C, "a new queen adds"),
                                               at(C, "to test a square"), at(C, "if any is taken"), at(C, "if all three are free"))
W = Chess(28, 32, 32)
S = Sets()
tsf = [W.base(True)]
for k, t in enumerate((t_c, t_d, t_u)):
    y = S.y + k * S.p
    tsf.append(g("fade", t, f'<rect x="{S.x - 2}" y="{y - 2}" width="{S.w + 4}" height="52" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
tsf.insert(1, S.base())
qr, qc = 1, 3
tsf.append(g("pop", t_new - 0.4, W.queen(qr, qc)))
LQ = W.lines(qr, qc)
qx, qy = W.ctr(qr, qc)
for k, (w_, v) in enumerate(three(qr, qc).items()):
    t = t_new + 0.4 + 0.55 * k
    tsf.append(line(*LQ[w_], CORAL, 3, "draw", t))
    cx_, cy_ = S.spot(w_, 0)
    tsf.append(g("fade", t, walk(S.chip(w_, 0, v), [(t + 0.1, qx - cx_ - 12, qy - cy_ - 12)])))
tsf.append(g("pop", t_new - 0.4, f'<circle cx="{qx:g}" cy="{qy:g}" r="14" fill="{P}"/>' + W.queen(qr, qc)))


def lookup(r, c, t_ring, t_words, t_out):
    """Test one square: its three numbers, each looked up."""
    taken = three(qr, qc)
    mine = three(r, c)
    ok = all(mine[w_] != taken[w_] for w_ in mine)
    out = [life(W.ring(r, c, LW, 3.5), t_ring, t_out)]
    row = [txt(24, 250, f"row {r}, column {c}", 14, LW, "start", ' font-weight="600"')]
    out.append(life(row[0], t_ring, t_out))
    for k, w_ in enumerate(mine):
        hit = mine[w_] == taken[w_]
        x = 160 + 40 * k
        out.append(life(chip(x, 233, mine[w_], CORAL if hit else LW, INK if hit else G, 30, 26), t_ring + 0.3 + 0.35 * k, t_out, "pop"))
        if hit:
            out.append(life(S.ring(w_, 0), t_ring + 0.5 + 0.35 * k, t_out))
    out.append(life((W.no(r, c) if not ok else W.queen(r, c, LW)), t_words, t_out))
    out.append(life(bold(284, 251, "safe" if ok else "taken", 16, LIME if ok else CORAL, "start"), t_words, t_out))
    return ok, "\n".join(out)


tsf.append(f'<rect x="12" y="220" width="336" height="52" rx="10" fill="{P}"/>')
ok1, s1 = lookup(3, 1, t_test, t_any + 0.3, t_free - 0.4)
ok2, s2 = lookup(3, 2, t_free, t_free + 1.4, None)
assert not ok1 and ok2
tsf += [s1, s2]
figs["ThreeSets"] = "\n".join(tsf)

# ============================================================ Card 13: take back
C = card("Taking a queen")
t_nev, t_every, t_back, t_rem, t_stay, t_match = (at(C, "never share a line"), at(C, "every number in the sets"), at(C, "take back the last"), at(C, "remove its three"),
                                                  at(C, "the lines of the other"), at(C, "the sets always"))
OWN = [(0, LIME, G), (2, LW, G), (4, "#fff", G)]
tk = [W.base(True), S.base()]
t_q, crowns = [0.4, 0.8, 1.2], []
for r, (c, col, ink) in enumerate(OWN):
    last = r == 2
    crowns.append(life(W.queen(r, c, col), t_q[r], t_back + 0.3 if last else None, "pop"))
    for k, (w_, v) in enumerate(three(r, c).items()):
        tk.append(life(S.chip(w_, r, v, col, ink), t_nev + 0.3 * r + 0.1 * k, t_rem + 0.45 * k if last else None, "pop"))
        if last:
            tk.append(life(line(*W.lines(r, c)[w_], "#fff", 3, "draw", t_nev + 0.6), None, t_rem + 0.45 * k))
            tk.append(life(S.ring(w_, r), t_back + 0.3, t_rem + 0.45 * k))
        else:
            tk.append(g("fade", t_stay + 0.2 * r, S.ring(w_, r, col)))
            tk.append(line(*W.lines(r, c)[w_], col, 2.5, "draw", t_stay + 0.2 * r + 0.1 * k))
tk += crowns
tk.append(status_panel(222, ["", "3 queens, 3 numbers each", "take back the last queen", "2 queens, their numbers stay"], [0.0, t_every, t_back, t_stay], h=36, fs=16))
tk.append(caption("sets = queens on the board", t_match, y=284, color=LW, fs=15))
figs["TakeBack"] = "\n".join(tk)


# ============================================================ Cards 14 and 15: the walk
def saved(rows_, y=192):
    """The panel under the sets: answers saved so far, as column numbers."""
    out = [f'<rect x="{S.x}" y="{y}" width="{S.w}" height="52" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>', bold(S.x + 8, y + 15, "saved", 13, LW, "start")]
    return "".join(out)


def mini(a, x, y, t):
    m = Chess(x, y, 6.4)
    body = m.base() + "".join(f'<circle cx="{m.ctr(r, c)[0]:g}" cy="{m.ctr(r, c)[1]:g}" r="2.9" fill="{LIME}"/>' for r, c in enumerate(a))
    return body if t is None else g("pop", t, body)


C = card("The first answer")
f1 = EV.index(("found", ANSWERS[0]))
E1 = EV[:f1]
ix = {e[:3]: k for k, e in enumerate(E1)}
T1 = schedule(E1, {0: at(C, "takes column zero", 2), ix[("skip", 1, 0)]: at(C, "column zero is taken", 1), ix[("skip", 1, 1)]: at(C, "column one is on", 1),
                   ix[("place", 1, 2)]: at(C, "column two is free", 1), ix[("skip", 2, 0)]: at(C, "in row two", 1), ix[("place", 2, 4)]: at(C, "only column four", 2),
                   ix[("place", 3, 1)]: at(C, "takes column one", 2), ix[("place", 4, 3)]: at(C, "takes column three", 2)})
t_save = at(C, "save this answer")
WB = Chess(28, 32, 33)
w1 = [WB.base(True), S.base(), saved(1), search_scene(WB, (), E1, T1, S)]
w1.append(mini(ANSWERS[0], S.x + 58, 202, t_save))
w1.append(status_panel(252, ["", "row 0: column 0", "row 1: 0 and 1 are taken", "row 1: column 2", "row 2: only column 4", "row 3: column 1", "row 4: column 3", "answer 1 saved"],
                       [0.0, T1[0], T1[ix[("skip", 1, 0)]], T1[ix[("place", 1, 2)]], T1[ix[("place", 2, 4)]], T1[ix[("place", 3, 1)]], T1[ix[("place", 4, 3)]], t_save], h=34, fs=16))
figs["WalkFirst"] = "\n".join(w1)

C = card("Then step back")
f2 = EV.index(("found", ANSWERS[1]))
E2 = EV[f1 + 1:f2]
ix = {e[:3]: k for k, e in enumerate(E2)}
t_u4, t_u3, t_u2, t_mv, t_c3 = at(C, "in rows four", 2), at(C, "three and two"), at(C, "nothing else fits"), at(C, "the queen in row one", 1), at(C, "on to column three", 3)
anch = {ix[("undo", 4, 3)]: t_u4, ix[("undo", 3, 1)]: t_u3 + 0.2, ix[("undo", 2, 4)]: t_u2 + 0.4, ix[("undo", 1, 2)]: t_mv + 0.3, ix[("place", 1, 3)]: t_c3,
        ix[("place", 2, 1)]: at(C, "takes column one", 2), ix[("place", 3, 4)]: at(C, "row three column four", 3), ix[("place", 4, 2)]: at(C, "row four column two", 3)}
T2 = schedule(E2, anch)
t_sec, t_all = at(C, "a second answer"), at(C, "all ten")
w2 = [WB.base(True), S.base(), saved(2), search_scene(WB, ANSWERS[0], E2, T2, S)]
w2.append(mini(ANSWERS[0], S.x + 58, 202, None) + mini(ANSWERS[1], S.x + 100, 202, t_sec))
w2.append(status_panel(252, ["answer 1 is saved", "take back row 4", "take back row 3", "take back row 2", "row 1 moves on", "row 1: column 3", "row 2: column 1", "row 3: column 4", "row 4: column 2", "answer 2 saved", "10 answers in all"],
                       [0.0, T2[0], T2[ix[("undo", 3, 1)]], T2[ix[("undo", 2, 4)]], T2[ix[("undo", 1, 2)]], T2[ix[("place", 1, 3)]], T2[ix[("place", 2, 1)]],
                        T2[ix[("place", 3, 4)]], T2[ix[("place", 4, 2)]], t_sec, t_all], h=34, fs=16))
figs["WalkNext"] = "\n".join(w2)

# ============================================================ Cards 16 to 18: the code
C = card("Skip a square")
L1 = pick(SOLVE, "def place", "continue", 1)
assert len(L1) == 8
h1 = [at(C, "if every row"), at(C, "draw the board"), at(C, "draw the board"), at(C, "try each column"), at(C, "work out"), at(C, "if the column"), at(C, "go on to")]
figs["CodeCheck"] = "\n".join([
    code_window(L1, y0=10, lh=25, hl=(1, 2, 3, 4, 5, 6, 7),
                hl_d=h1, hl_out=[h1[3] - 0.2] * 3 + [h1[4] - 0.2, h1[5] - 0.2, None, None]),
    caption("d: down diagonal, u: up diagonal", at(C, "work out") + 0.4, y=272)])

C = card("Add it")
L2 = pick(SOLVE, "queens.append", "up.remove", 3)
assert len(L2) == 9
t_ad, t_nu, t_nx, t_rq, t_rn = at(C, "add the queen"), at(C, "add its three"), at(C, "then fill the next"), at(C, "remove the queen"), at(C, "the same three")
cu = [code_window(L2, y0=8, lh=25, hl=tuple(range(9)), hl_d=[t_ad, t_nu, t_nu + 0.3, t_nu + 0.6, t_nx, t_rq, t_rn, t_rn + 0.3, t_rn + 0.6],
                  hl_out=[t_nx - 0.1] * 4 + [t_rq - 0.3] + [None] * 4)]
for y0_, n_, s, t in ((0, 4, "4 in", t_nu + 0.8), (4, 1, "go deeper", t_nx), (5, 4, "4 out", t_rn + 0.8)):
    ya, yb = 40 + y0_ * 25, 40 + (y0_ + n_) * 25 - 6
    cu.append(g("fade", t, f'<path d="M222 {ya} h8 V{yb} h-8" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>' + bold(242, (ya + yb) / 2 + 5, s, 16, LIME, "start")))
figs["CodeUndo"] = "\n".join(cu)

C = card("Set up")
L3a = pick(SOLVE, "def solve", "queens, out")
L3b = pick(SOLVE, "place(0)", "return out")
L3c = pick(DRAW, "def draw", "return rows")
t_st, t_p0, t_dr, t_lf = at(C, "start with three"), at(C, "place row zero"), at(C, "to draw an answer"), at(C, "put dots to the left")
dots = [(1, [("# place, from the last two cards", MUT)])]
allc = L3a + dots + L3b + L3c
figs["CodeDraw"] = code_window(allc, y0=6, h=284, lh=20.4, hl=(1, 2, 4, 5, 8, 9, 10), hl_d=[t_st, t_st + 0.5, t_p0, t_p0 + 0.8, t_dr, t_lf, t_lf + 0.6],
                               hl_out=[t_p0 - 0.1] * 2 + [t_dr - 0.1] * 2 + [None] * 3)

# ============================================================ Card 19: the cost
C = card("Fewer boards")
t_a, t_b, t_c, t_l = at(C, "over three hundred"), at(C, "about seventy two"), at(C, "one hundred and eleven"), at(C, "against two hundred")


def bar(y, v, top, col, label, val, t):
    w = max(2.0, 328 * v / top)
    return "\n".join([txt(16, y, label, 14, MUT, "start", cls="fade", d=t - 0.2), bold(344, y, val, 14, col, "end", "fade", t + 0.3),
                      f'<rect class="grow" style="--d:{t:.2f}s" x="16" y="{y + 8}" width="{w:.1f}" height="20" rx="{min(5, w / 2):g}" fill="{col}"/>'])


co = [bold(180, 24, "9 queens", 16, LW)]
co.append(bar(54, BOARDS9, BOARDS9, CORAL, "every board", f"{BOARDS9:,} boards", t_a))
co.append(bar(104, SQUARES9, BOARDS9, LIME, "check early", f"{SQUARES9:,} squares", t_b))
co.append(line(16, 148, 344, 148, MID, 2))
co.append(txt(180, 168, "work inside those squares", 13, MUT, cls="fade", d=t_c - 1.2))
co.append(bar(194, LOOKS9, LOOKS9, CORAL, "look back", f"{LOOKS9:,} looks", t_l))
co.append(bar(240, LOOKUPS9, LOOKS9, LIME, "three sets", f"{LOOKUPS9:,} lookups", t_c))
co.append(txt(180, 290, "Bars to scale. Each pair has its own scale.", 12, MUT, cls="fade", d=t_l + 0.8))
figs["Cost"] = "\n".join(co)

# ============================================================ Card 20: the missing remove
C = card("Forget one")
t_lv, t_fr, t_st, t_em, t_bl, t_fv, t_on = (at(C, "leave out the line"), at(C, "the first answer"), at(C, "up diagonals stay taken"), at(C, "even on an empty"),
                                            at(C, "they block"), at(C, "five queens now"), at(C, "with one queen"))
BUG = trace(5, free_up=False)
assert [e[1] for e in BUG if e[0] == "found"] == [ANSWERS[0]]
stale = next(e[3] for e in BUG if e[:3] == ("undo", 0, 0))
first_up = [r + c for r, c in enumerate(ANSWERS[0])]
assert stale == {0, 3, 4, 5, 6, 7} and set(first_up) == {0, 3, 6, 4, 7}
assert [e[1] for e in trace(1, free_up=False) if e[0] == "found"] == [(0,)]
Z = Chess(28, 32, 32)
mr = [Z.base(True)]
order = sorted(((r, c) for r in range(5) for c in range(5) if r + c in stale), key=lambda q: (q[0] + q[1], q[0]))
for r, c in order:
    mr.append(g("fade", t_bl + 0.07 * (r + c), Z.no(r, c)))
for r, c in enumerate(ANSWERS[0]):
    mr.append(life(Z.queen(r, c), t_fr + 0.2 * r, t_em + 0.15 * (4 - r), "pop"))
mr.append(f'<rect x="204" y="24" width="148" height="84" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>')
for k, s in enumerate(("cols.remove(c)", "down.remove(d)", "up.remove(u)")):
    CODE_SHOWN.append(next(l for l in SOLVE if l.strip() == s))
    y = 48 + 24 * k
    if k < 2:
        mr.append(txt(216, y, s, 14, LW, "start", ' class="code"'))
    else:
        mr.append(txt(216, y, s, 14, LW, "start", ' class="code"'))
        mr.append(g("fade", t_lv, txt(216, y, s, 14, CORAL, "start", ' class="code"')))
        mr.append(line(212, y - 4, 322, y - 4, CORAL, 2, "draw", t_lv))
mr.append(f'<rect x="204" y="118" width="148" height="76" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>' + bold(212, 134, "up set", 13, LW, "start"))
for k, v in enumerate(first_up):
    x, y = 211 + 27 * k, 140
    mr.append(g("pop", t_fr + 0.2 * k, chip(x, y, v)))
    mr.append(g("fade", t_st + 0.1 * k, chip(x, y, v, CORAL, INK)))
mr.append(g("pop", t_em + 0.9, chip(211, 167, 5, CORAL, INK)) + txt(241, 184, "from a later try", 12, MUT, "start", cls="fade", d=t_em + 0.9))
mr.append(swap_text(Z.x0 + 80, 212, ["", "answer 1 is right", "empty board, still blocked"], [0.0, t_fr + 0.8, t_em + 0.6], fs=14, final_fill=CORAL))
mr.append(g("up", t_fv, f'<rect x="16" y="224" width="328" height="30" rx="9" fill="{P}"/>' + txt(28, 244, "5 queens", 15, MUT, "start") + bold(332, 244, "1 answer, not 10", 15, CORAL, "end")))
mr.append(g("up", t_on, f'<rect x="16" y="258" width="328" height="30" rx="9" fill="{P}"/>' + txt(28, 278, "1 queen", 15, MUT, "start") + bold(332, 278, "1 answer, looks fine", 15, LIME, "end")))
figs["MissingRemove"] = "\n".join(mr)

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
