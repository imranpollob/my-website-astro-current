"""Generate the lc-walls-and-gates short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-walls-and-gates/figures.py src/components/shorts/figures/lc-walls-and-gates
An optional second argument is a YAML draft to read in place of the published one.
Walk timings come from public/shorts/lc-walls-and-gates/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (GATE, INF, WALL, around, fill_from_gates, fill_from_rooms, fill_one_gate_at_a_time_bug,  # noqa: E402
                      fill_rooms, gate_floods, is_room, rings_from_all_gates, search_rings)

OUT = sys.argv[1]
SLUG = "lc-walls-and-gates"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example and everything the figures claim about it ----------
I, W, Z = INF, WALL, GATE
PLAN = [[Z, I, I, W, I],
        [I, W, I, I, W],
        [I, W, I, I, I],
        [I, I, I, W, Z]]
ROWS, COLS = len(PLAN), len(PLAN[0])
CELLS = [(r, c) for r in range(ROWS) for c in range(COLS)]
ANSWER = [row[:] for row in PLAN]
fill_rooms(ANSWER)
assert ANSWER == [[0, 1, 2, W, I], [1, W, 3, 3, W], [2, W, 3, 2, 1], [3, 4, 4, W, 0]]
GATES = [(r, c) for r, c in CELLS if PLAN[r][c] == Z]
WALLS = [(r, c) for r, c in CELLS if PLAN[r][c] == W]
ROOMS = [(r, c) for r, c in CELLS if PLAN[r][c] == I]
assert (len(GATES), len(WALLS), len(ROOMS)) == (2, 5, 13)
SEALED = (0, 4)
assert ANSWER[0][4] == I
RINGS = rings_from_all_gates(PLAN)
assert [len(x) for x in RINGS] == [2, 3, 3, 4, 2]
FIRST, SECOND = gate_floods(PLAN)
DROPPED = [(r, c) for r, c in CELLS if FIRST[r][c] != SECOND[r][c]]
assert SECOND == ANSWER and len(DROPPED) == 5

LOG_ROOM, LOG_GATE = [], []
fill_from_rooms([row[:] for row in PLAN], LOG_ROOM)
fill_from_gates([row[:] for row in PLAN], LOG_GATE)
assert (len(LOG_ROOM), len(LOG_GATE)) == (53, 28)

BUG = [row[:] for row in PLAN]
fill_one_gate_at_a_time_bug(BUG)
assert BUG[2][4] == 6 and ANSWER[2][4] == 1 and BUG == FIRST


def fifo_trace():
    """The one-queue search, cell by cell: (cell taken, [(cell added, its number)])."""
    work = [row[:] for row in PLAN]
    queue = list(GATES)
    events = []
    k = 0
    while k < len(queue):
        r, c = queue[k]
        added = []
        for nr, nc in around(r, c):
            if is_room(work, nr, nc):
                work[nr][nc] = work[r][c] + 1
                added.append(((nr, nc), work[nr][nc]))
                queue.append((nr, nc))
        events.append(((r, c), added))
        k += 1
    assert work == ANSWER
    return queue, events


QUEUE, EVENTS = fifo_trace()
assert len(QUEUE) == 14 and QUEUE == [cell for ring in RINGS for cell in ring]
DIST = [ANSWER[r][c] for r, c in QUEUE]
assert DIST == [0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3, 4, 4]

# ---------- narration timings ----------
SHORT_PATH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(SHORT_PATH))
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


def words(c):
    return WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = words(c)
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


# ---------- helpers (from the two-pointers and number-of-islands templates) ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, weight="", code=False):
    k = " ".join(p for p in (cls, "code" if code else "") if p)
    a = f' class="{k}"' if k else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    return txt(x, y, s, fs, fill, anchor, cls, d, "600", code)


def caption(text, d, y=284, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 344, text
    return bold(180, y, text, fs, color, cls="fade", d=d)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{max(d, 0):.2f}s">{body}</g>'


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
        el = txt(x, y, v, fs, f, anchor, "fade", t, weight, code)
        if not last:
            el = g("out", times[k + 1] - 0.3, el)
        parts.append(el)
    return "\n".join(parts)


def panel(y, texts, times, final_fill=LIME, h=36, fs=14, d0=0.2):
    for t in texts:
        assert len(t) * fs * 0.55 < 316, t
    return (f'<rect class="fade" style="--d:{d0:.2f}s" x="16" y="{y}" width="328" height="{h}" rx="10" fill="{P}"/>\n'
            + swap_text(180, y + h / 2 + fs * 0.36, texts, times, fs=fs, final_fill=final_fill))


def cross(cx, cy, r=9, d=0.0, cls="pop"):
    return g(cls, d, f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{CORAL}"/>'
             f'<path d="M{cx - r / 2.4:g} {cy - r / 2.4:g} L{cx + r / 2.4:g} {cy + r / 2.4:g} M{cx + r / 2.4:g} {cy - r / 2.4:g} L{cx - r / 2.4:g} {cy + r / 2.4:g}" '
             f'stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')


def arrow(x1, y1, x2, y2, color=LIME, w=3, head=7):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


# ---------- the floor plan ----------
class Plan:
    """A floor plan drawn at (x0, y0): cell side s, spacing s + gap."""

    def __init__(self, x0, y0, s=40, gap=5):
        self.x0, self.y0, self.s, self.p = x0, y0, s, s + gap
        self.w = COLS * self.p - gap
        self.h = ROWS * self.p - gap

    def xy(self, cell):
        r, c = cell
        return self.x0 + c * self.p, self.y0 + r * self.p

    def mid(self, cell):
        x, y = self.xy(cell)
        return x + self.s / 2, y + self.s / 2

    def rect(self, cell, fill, extra=""):
        x, y = self.xy(cell)
        return f'<rect x="{x:g}" y="{y:g}" width="{self.s}" height="{self.s}" rx="6" fill="{fill}"{extra}/>'

    def wall(self, cell):
        x, y = self.xy(cell)
        s = self.s
        lines = (f"M{x + 3:g} {y + s / 3:g} H{x + s - 3:g} M{x + 3:g} {y + 2 * s / 3:g} H{x + s - 3:g} "
                 f"M{x + s / 2:g} {y + 3:g} V{y + s / 3:g} M{x + s / 4:g} {y + s / 3:g} V{y + 2 * s / 3:g} "
                 f"M{x + 3 * s / 4:g} {y + s / 3:g} V{y + 2 * s / 3:g} M{x + s / 2:g} {y + 2 * s / 3:g} V{y + s - 3:g}")
        return (self.rect(cell, P, f' stroke="{MID}" stroke-width="2"')
                + f'<path d="{lines}" stroke="#5f8f82" stroke-width="1.6" fill="none" stroke-linecap="round"/>')

    def gate(self, cell, label="0"):
        x, y = self.xy(cell)
        s = self.s
        a, b, top, base = x + s * 0.2, x + s * 0.8, y + s * 0.34, y + s * 0.9
        door = (f'<path d="M{a:g} {base:g} V{top:g} Q{x + s / 2:g} {y + s * 0.0:g} {b:g} {top:g} V{base:g}" fill="none" '
                f'stroke="{G}" stroke-width="2.5" stroke-linecap="round"/>')
        fs = max(12, round(s * 0.42))
        return self.rect(cell, LIME) + door + bold(x + s / 2, y + s * 0.74, label, fs, G, code=True)

    def number(self, cell, value, fill=LW, ink=G, fs=None):
        x, y = self.xy(cell)
        fs = fs or max(13, round(self.s * 0.46))
        v = "∞" if value == INF else str(value)
        return self.rect(cell, fill) + bold(x + self.s / 2, y + self.s / 2 + fs * 0.36, v, fs, ink, code=True)

    def empty(self, cell, inf=True):
        x, y = self.xy(cell)
        out = self.rect(cell, MID)
        if inf:
            fs = max(13, round(self.s * 0.5))
            out += txt(x + self.s / 2, y + self.s / 2 + fs * 0.34, "∞", fs, MUT, code=True)
        return out

    def base(self, inf=True, values=None):
        """Walls and gates, plus rooms: filled when `values` gives a number for them."""
        out = []
        for cell in CELLS:
            r, c = cell
            if PLAN[r][c] == W:
                out.append(self.wall(cell))
            elif PLAN[r][c] == Z:
                out.append(self.gate(cell))
            elif values and values.get(cell) is not None:
                out.append(self.number(cell, values[cell]))
            else:
                out.append(self.empty(cell, inf))
        return "\n".join(out)

    def ring(self, cell, color=LW, w=3):
        x, y = self.xy(cell)
        return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{self.s + 6}" height="{self.s + 6}" rx="8" fill="none" stroke="{color}" stroke-width="{w}"/>'

    def hops(self, cells, times):
        """walk() hops carrying something drawn at cells[-1] through cells[0..-1]; times[k] is the arrival at cells[k+1]."""
        return [(times[k - 1], (cells[k - 1][1] - cells[k][1]) * self.p, (cells[k - 1][0] - cells[k][0]) * self.p)
                for k in range(1, len(cells))]


def centred(s=40, gap=5, y0=12):
    w = COLS * (s + gap) - gap
    return Plan((360 - w) // 2, y0, s, gap)


figs = {}

# ============================================================ Cover: the filled plan
pl = centred(46, 6, 22)
cov = [pl.base()]
for d in range(1, 5):
    cov.append(g("pop", 0.3 + 0.45 * d, "".join(pl.number(cell, d) for cell in RINGS[d])))
cov.append(caption("steps to the nearest gate", 2.6, y=266, fs=18))
figs["Cover"] = "\n".join(cov)

# ============================================================ Card 2: one step, two steps
C = card("Write in each room")
pl = centred(40, 5, 12)
t_two, t_walls, t_rooms = at(C, "two gates"), at(C, "five walls"), at(C, "thirteen empty rooms")
t_one, t_w1, t_beside, t_w2 = at(C, "one room is a single step"), at(C, "it gets a one"), at(C, "the room beside it"), at(C, "it gets a two")
gate_b = (3, 4)
near, far = (2, 4), (2, 3)
fp = [pl.base(inf=False)]
fp.append(g("out", t_walls, g("pop", t_two, "".join(pl.ring(c, LIME) for c in GATES))))
fp.append(g("out", t_rooms, g("pop", t_walls, "".join(pl.ring(c, CORAL) for c in WALLS))))
fp.append(g("out", t_one, g("pop", t_rooms, "".join(pl.ring(c, LW, 2) for c in ROOMS))))
(ax, ay), (bx, by) = pl.mid(near), pl.mid(gate_b)
fp.append(g("pop", t_one, pl.ring(near, LW)))
fp.append(g("out", t_w1 + 0.2, g("fade", t_one + 0.3, arrow(ax, ay - 4, bx, by - 14, CORAL, 4, 8))))
fp.append(g("pop", t_w1, pl.number(near, 1)))
(cx_, cy_) = pl.mid(far)
fp.append(g("pop", t_beside, pl.ring(far, LW)))
fp.append(g("out", t_w2 + 0.2, g("fade", t_beside + 0.4, f'<path d="M{cx_:g} {cy_ - 13:g} H{ax + 13:g} V{by - 14:g}" fill="none" stroke="{CORAL}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')))
fp.append(g("pop", t_w2, pl.number(far, 2)))
ly = 214
legend = [(Plan(28, ly, 26, 0), "gate", "gate"), (Plan(138, ly, 26, 0), "wall", "wall"), (Plan(248, ly, 26, 0), "room", "room")]
for (mini, kind, label), t in zip(legend, (t_two, t_walls, t_rooms)):
    body = {"gate": mini.gate((0, 0)), "wall": mini.wall((0, 0)), "room": mini.empty((0, 0), False)}[kind]
    count = {"gate": "2 gates", "wall": "5 walls", "room": "13 rooms"}[kind]
    fp.append(g("up", t, body + bold(mini.x0 + 34, ly + 18, count, 14, LW, anchor="start")))
fp.append(caption("A gate counts as zero steps.", t_w2 + 0.8, y=276, color=MUT, fs=14))
figs["FloorPlan"] = "\n".join(fp)

# ============================================================ Card 3: moves and the sealed room
C = card("Walls block")
pl = centred(44, 6, 14)
t_step, t_diag, t_wall = at(C, "a step goes up"), at(C, "never diagonally"), at(C, "never through a wall")
t_huge, t_inf, t_one = at(C, "an empty room starts"), at(C, "stands for infinity"), at(C, "one room here")
me = (2, 2)
assert PLAN[2][1] == W and all(PLAN[r][c] == I for r, c in ((1, 2), (3, 2), (2, 3), (1, 3)))
mv = [pl.base(inf=False)]
mx, my = pl.mid(me)
mv.append(g("pop", t_step - 0.3, pl.ring(me, LW)))
moves = []
for k, to in enumerate(((1, 2), (2, 3), (3, 2))):
    tx, ty = pl.mid(to)
    moves.append(g("fade", t_step + 0.35 * k, arrow(mx + (tx - mx) * 0.2, my + (ty - my) * 0.2, mx + (tx - mx) * 0.85, my + (ty - my) * 0.85, LIME, 4, 9)))
dx, dy = pl.mid((1, 3))
diag = f'<line x1="{mx:g}" y1="{my:g}" x2="{dx:g}" y2="{dy:g}" stroke="{CORAL}" stroke-width="3" stroke-dasharray="5 4"/>'
lx, ly_ = pl.mid((2, 1))
mv.append(g("out", t_huge, "".join(moves)
              + g("fade", t_diag, diag) + cross((mx + dx) / 2, (my + dy) / 2, 10, t_diag + 0.35)
              + cross(lx, ly_, 11, t_wall)))
mv.append(g("fade", t_huge, "".join(pl.empty(cell) for cell in ROOMS)))
mv.append(bold(180, 236, "∞ means no gate found yet", 14, LW, cls="fade", d=t_inf))
mv.append(txt(180, 256, "stored as 2147483647", 13, MUT, cls="fade", d=t_inf + 0.2, code=True))
mv.append(g("pop", t_one, pl.ring(SEALED, CORAL, 4)))
mv.append(g("pop", t_one + 0.4, pl.ring((0, 3), CORAL, 2) + pl.ring((1, 4), CORAL, 2)))
mv.append(caption("Walled in: it stays ∞.", t_one + 0.7, y=284, color=CORAL))
figs["Moves"] = "\n".join(mv)

# ============================================================ Card 4: the rules
C = card("Up to ten thousand")
t_side, t_cells, t_grid, t_none, t_nogate, t_noroom = (at(C, "each side"), at(C, "ten thousand cells", nth=1), at(C, "the answers go"),
                                                      at(C, "nothing is returned"), at(C, "no gate at all"), at(C, "no empty room"))
# title says "ten thousand cells" too: use the body's occurrence
t_cells = at(C, "ten thousand cells", nth=2)
ru = [f'<rect class="fade" style="--d:0.2s" x="30" y="34" width="130" height="130" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>']
for k in range(1, 10):
    ru.append(f'<path class="fade" style="--d:0.3s" d="M{30 + 13 * k} 36 V162 M32 {34 + 13 * k} H158" stroke="{MID}" stroke-width="1.5"/>')
ru.append(txt(95, 24, "100 columns", 13, MUT, cls="fade", d=t_side))
ru.append(f'<text class="fade" style="--d:{t_side:.2f}s" transform="translate(20 99) rotate(-90)" x="0" y="0" text-anchor="middle" font-size="13" fill="{MUT}">100 rows</text>')
ru.append(bold(258, 66, "10,000 cells", 20, LW, cls="fade", d=t_cells, code=True))
ru.append(txt(258, 88, "at most", 13, MUT, cls="fade", d=t_cells + 0.2))
ru.append(bold(258, 122, "grid changed", 15, LIME, cls="fade", d=t_grid))
ru.append(bold(258, 142, "in place", 15, LIME, cls="fade", d=t_grid))
ru.append(txt(258, 164, "return nothing", 13, MUT, cls="fade", d=t_none, code=True))


def mini(x0, y0, row, d, label):
    out = []
    for k, v in enumerate(row):
        m = Plan(x0 + 34 * k, y0, 30, 0)
        out.append(m.empty((0, 0)) if v == I else m.gate((0, 0)) if v == Z else m.wall((0, 0)))
    return g("up", d, "".join(out) + txt(x0 + 49, y0 + 50, label, 13, MUT))


ru.append(mini(30, 204, [I, W, I], t_nogate, "no gate: stays ∞"))
ru.append(mini(228, 204, [Z, W, Z], t_noroom, "no room: no change"))
figs["Rules"] = "\n".join(ru)

# ============================================================ Card 5: the gate that looks close
C = card("Is the gate")
pl = centred(46, 6, 14)
t_room, t_wall, t_how, t_other = at(C, "this room sits"), at(C, "but a wall"), at(C, "how many steps"), at(C, "how would you know")
me, gb = (3, 2), (3, 4)
assert PLAN[3][3] == W and search_rings(PLAN, 3, 2) and ANSWER[3][2] == 4
dt = [pl.base(inf=False)]
dt.append(g("pop", t_room, pl.ring(me, LW) + pl.ring(gb, LIME)))
(x1, y1), (x2, y2) = pl.mid(me), pl.mid(gb)
dt.append(g("fade", t_room + 0.6, f'<path d="M{x1:g} {y1:g} H{x2 - 26:g}" stroke="{LW}" stroke-width="3.5" stroke-dasharray="6 5" fill="none"/>'))
wx, wy = pl.mid((3, 3))
dt.append(cross(wx, wy, 12, t_wall))
dt.append(bold(180, 240, "2 squares apart, on paper", 14, LW, cls="fade", d=t_room + 0.9))
dt.append(bold(180, 262, "on foot: how many steps?", 14, LIME, cls="fade", d=t_how))
qx, qy = pl.mid(me)
dt.append(g("pop", t_how, f'<circle cx="{qx:g}" cy="{qy:g}" r="13" fill="{LIME}"/>' + bold(qx, qy + 6, "?", 17, G)))
dt.append(g("pop", t_other, pl.ring((0, 0), LW)))
dt.append(caption("And the other gate?", t_other + 0.2, y=286, color=MUT, fs=14))
figs["Detour"] = "\n".join(dt)

# ============================================================ Card 7: one room searches, ring by ring
C = card("Let each room")
pl = centred(40, 5, 12)
me = (1, 2)
rs = search_rings(PLAN, *me)
assert len(rs) == 4 and (0, 0) in rs[3] and ANSWER[1][2] == 3
t_take, t_r1, t_r2, t_skip, t_r3, t_get, t_all = (at(C, "take one room"), at(C, "one step away"), at(C, "two steps away"), at(C, "walls are skipped"),
                                                  at(C, "at three steps"), at(C, "gets a three"), at(C, "then do the same"))
sr = [pl.base(inf=False)]
sr.append(g("pop", t_take, pl.ring(me, LW)))


def step_mark(cell, k, d, bright=False):
    mx_, my_ = pl.mid(cell)
    return g("pop", d, f'<circle cx="{mx_:g}" cy="{my_:g}" r="11" fill="{P}" stroke="{LIME if not bright else LW}" stroke-width="2.5"/>'
             + bold(mx_, my_ + 4.8, str(k), 13, LIME, code=True))


for k, t in ((1, t_r1), (2, t_r2), (3, t_r3)):
    for j, cell in enumerate(rs[k]):
        if PLAN[cell[0]][cell[1]] == Z:
            continue
        sr.append(step_mark(cell, k, t + 0.15 * j))
sr.append(g("out", t_r2, g("pop", t_skip if t_skip < t_r2 else t_r1 + 0.5, pl.ring((0, 3), CORAL, 2) + pl.ring((1, 1), CORAL, 2))))
sr.append(g("pop", t_skip, pl.ring((2, 1), CORAL, 2) + pl.ring((1, 1), CORAL, 2) + pl.ring((0, 3), CORAL, 2)))
sr.append(g("pop", t_r3 + 0.6, pl.ring((0, 0), LIME, 4)))
sr.append(g("pop", t_get, pl.number(me, 3) + pl.ring(me, LW)))
sr.append(panel(200, ["", "1 step away", "2 steps away", "a gate, 3 steps away", "write 3, then start again elsewhere"],
                [0.2, t_r1, t_r2, t_r3 + 0.6, t_all]))
sr.append(txt(180, 262, "circles: steps from the chosen room", 13, MUT, cls="fade", d=t_r1))
figs["RoomSearch"] = "\n".join(sr)

# ============================================================ Card 8: how often each cell is walked
C = card("Every room starts")
pl = centred(40, 5, 30)
heat = {cell: LOG_ROOM.count(cell) for cell in CELLS}
assert sum(heat.values()) == 53 and all(heat[c] == 0 for c in GATES + WALLS) and heat[SEALED] == 1
t_13, t_53, t_no, t_each, t_100 = (at(C, "thirteen searches"), at(C, "fifty three times"), at(C, "with no gate"), at(C, "each of ten thousand"),
                                   at(C, "one hundred million"))
top = max(heat.values())
rc = [txt(180, 20, "how many searches walk each cell", 13, MUT, cls="fade", d=0.2), pl.base(inf=False)]
for i, cell in enumerate(ROOMS):
    v = heat[cell]
    col = CORAL if v >= 5 else "#ffab9c" if v >= 3 else LW
    rc.append(g("pop", t_13 + (t_53 - t_13) * i / len(ROOMS), pl.number(cell, v, col, INK)))
rc.append(bold(180, 230, "13 searches, 53 visits", 15, LW, cls="fade", d=t_53, code=True))
rc.append(txt(180, 252, "no gate on 100 × 100:", 13, MUT, cls="fade", d=t_no))
rc.append(bold(180, 278, "10,000 × 10,000 = 100,000,000", 16, CORAL, cls="fade", d=t_100, code=True))
figs["RoomCost"] = "\n".join(rc)

# ============================================================ Card 9: each gate floods in turn
C = card("Let each gate")
pl = centred(40, 5, 12)
t_turn, t_first, t_write, t_second, t_keep, t_drop = (at(C, "turn it around"), at(C, "spread out from the first"), at(C, "write the step count"),
                                                      at(C, "then spread from the second"), at(C, "each room keeps"), at(C, "five rooms drop"))
t_first_gate, t_second_gate = (0, 0), (3, 4)
gt = [pl.base()]
gt.append(g("out", t_second, g("pop", t_first, pl.ring((0, 0), LIME, 4))))
order_a = sorted((cell for cell in ROOMS if FIRST[cell[0]][cell[1]] != I), key=lambda x: FIRST[x[0]][x[1]])
dur = max(2.0, t_second - 0.6 - (t_first + 0.4))
top_a = max(FIRST[r][c] for r, c in order_a)
t_of = {cell: t_first + 0.4 + dur * (FIRST[cell[0]][cell[1]] - 1) / top_a for cell in order_a}
for cell in order_a:
    v = FIRST[cell[0]][cell[1]]
    el = g("pop", t_of[cell], pl.number(cell, v))
    gt.append(el)
gt.append(g("pop", t_second, pl.ring((3, 4), LIME, 4)))
order_b = sorted(DROPPED, key=lambda x: SECOND[x[0]][x[1]])
for i, cell in enumerate(order_b):
    d = t_second + 0.6 + 0.4 * i
    old, new = FIRST[cell[0]][cell[1]], SECOND[cell[0]][cell[1]]
    assert new < old
    gt.append(g("pop", d, pl.number(cell, new, LIME, G)))
gt.append(g("fade", t_drop, "".join(pl.ring(cell, LW, 2) for cell in DROPPED)))
gt.append(panel(200, ["", "gate 1 spreads: write the steps", "gate 2 spreads: keep the smaller", "5 rooms got a smaller number"],
                [0.2, t_first, t_second, t_drop]))
gt.append(txt(180, 262, "lime: lowered by the second gate", 13, MUT, cls="fade", d=t_second + 0.8))
figs["GateTurns"] = "\n".join(gt)

# ============================================================ Card 10: each gate walks it all again
C = card("Every gate walks")
t_28, t_each, t_half, t_5000, t_50 = (at(C, "twenty eight visits"), at(C, "but each gate"), at(C, "with half the cells"), at(C, "five thousand searches"),
                                      at(C, "fifty million"))
gc = []
for k, (x0, gate) in enumerate(((16, (0, 0)), (200, (3, 4)))):
    pl = Plan(x0, 34, 27, 3)
    mine = [c for c in LOG_GATE[14 * k:14 * (k + 1)]]
    assert len(set(mine)) == 14 and mine[0] == gate
    gc.append(txt(x0 + pl.w / 2, 22, f"gate {k + 1} walks", 13, MUT, cls="fade", d=0.2 + 0.2 * k))
    gc.append(pl.base(inf=False))
    for j, cell in enumerate(mine):
        gc.append(g("fade", 0.4 + (t_28 - 0.4) * j / 14, pl.rect(cell, CORAL, ' opacity="0.6"')))
    gc.append(g("pop", t_each, pl.ring(gate, LW, 4)))
    gc.append(bold(x0 + pl.w / 2, 172, "14 cells", 14, CORAL, cls="fade", d=t_28 - 0.2, code=True))
gc.append(bold(180, 198, "here: 2 × 14 = 28, not 53", 15, LIME, cls="fade", d=t_28, code=True))
gc.append(txt(180, 228, "100 × 100, half the cells are gates", 13, MUT, cls="fade", d=t_half))
gc.append(bold(180, 252, "5,000 × 10,000", 16, LW, cls="fade", d=t_5000, code=True))
gc.append(bold(180, 278, "= 50,000,000 visits", 16, CORAL, cls="fade", d=t_50, code=True))
figs["GateCost"] = "\n".join(gc)


# ---------- a queue tape: 14 slots, one for each cell that joins ----------
TAPE_X, TAPE_P, TAPE_W = 16, 23.6, 21


def slot_x(i):
    return TAPE_X + i * TAPE_P


def chip(i, y, state="on", h=28):
    x = slot_x(i)
    fill, ink = {"on": (LW, G), "done": (MID, MUT), "hot": (LIME, G)}[state]
    return (f'<rect x="{x:g}" y="{y}" width="{TAPE_W}" height="{h}" rx="5" fill="{fill}"/>'
            + bold(x + TAPE_W / 2, y + h / 2 + 5, str(DIST[i]), 14, ink, code=True))


def tape_slots(y, h=28):
    return "".join(f'<rect x="{slot_x(i):g}" y="{y}" width="{TAPE_W}" height="{h}" rx="5" fill="{P}" stroke="{MID}" stroke-width="1.5"/>'
                   for i in range(14))


# ============================================================ Card 11: all gates at once
C = card("Start from every gate")
pl = centred(40, 5, 8)
t_put, t_before, t_spread, t_bfs, t_pat, t_rings = (at(C, "put all the gates"), at(C, "before you begin"), at(C, "then spread out"),
                                                    at(C, "this is breadth first"), at(C, "it is the island pattern"), at(C, "grow in rings"))
ao = [pl.base()]
ao.append(g("pop", t_put, "".join(pl.ring(c, LIME, 4) for c in GATES)))
TY = 218
ao.append(txt(TAPE_X, TY - 8, "one queue", 13, MUT, anchor="start", cls="fade", d=t_put))
ao.append(tape_slots(TY))
for i in range(2):
    ao.append(g("pop", t_put + 0.4 + 0.2 * i, chip(i, TY, "hot")))
t_ring = [t_spread + 0.2]
t_end = max(t_pat - 0.4, t_ring[0] + 2.4)
t_ring = [t_spread + 0.2 + (t_end - t_spread - 0.2) * k / 4 for k in range(4)]
i = 2
for d in range(1, 5):
    ao.append(g("pop", t_ring[d - 1], "".join(pl.number(cell, d) for cell in RINGS[d])))
    for j, _ in enumerate(RINGS[d]):
        ao.append(g("pop", t_ring[d - 1] + 0.1 * j, chip(i, TY)))
        i += 1
assert i == 14
ao.append(bold(180, 266, "multi-source breadth-first search", 14, LIME, cls="fade", d=t_bfs))
ao.append(txt(180, 286, "Island pattern: a queue grows rings", 13, MUT, cls="fade", d=t_pat))
figs["AllAtOnce"] = "\n".join(ao)

# ============================================================ Card 12: why the first arrival is the nearest
C = card("The first wave")
pl = centred(27, 3, 10)
t_order, t_gates, t_one, t_two, t_so, t_no, t_never = (at(C, "in order of distance"), at(C, "all the gates come first"), at(C, "one step out"),
                                                      at(C, "then two"), at(C, "so when a room"), at(C, "no shorter way"), at(C, "never needs to change"))
wh = [pl.base(inf=False)]
TY = 172
wh.append(txt(TAPE_X, TY - 12, "front: taken first", 13, MUT, anchor="start", cls="fade", d=t_order))
wh.append(txt(TAPE_X + 14 * TAPE_P - 2, TY - 12, "back", 13, MUT, anchor="end", cls="fade", d=t_order))
wh.append(tape_slots(TY))
groups = [(t_gates, 0, 2), (t_one, 2, 5), (t_two, 5, 8), (t_two + 0.6, 8, 12), (t_two + 1.1, 12, 14)]
for d, (t, a, b) in enumerate(groups):
    body = "".join(chip(i, TY, "on") for i in range(a, b))
    wh.append(g("pop", t, body))
    if d:
        wh.append(g("pop", t, "".join(pl.number(cell, d) for cell in RINGS[d])))
    x1, x2 = slot_x(a), slot_x(b - 1) + TAPE_W
    wh.append(g("fade", t + 0.2, f'<path d="M{x1:g} {TY + 33} v5 H{x2:g} v-5" fill="none" stroke="{LIME}" stroke-width="2"/>'
                + bold((x1 + x2) / 2, TY + 55, f"{d}", 14, LIME, code=True)))
wh.append(txt(180, TY + 76, "steps from a gate, never going down", 13, MUT, cls="fade", d=t_two + 1.4))
wh.append(caption("First arrival = shortest way.", t_no, y=282))
figs["WhyOrder"] = "\n".join(wh)


# ============================================================ Cards 13 to 15: the walk
def walk_card(c, first, last, take_t, add_t, panel_texts, panel_times, extra=""):
    """Events first..last-1 of the queue. take_t[k]: when event k's cell is taken; add_t[k]: when its rooms are written."""
    pl = centred(40, 5, 8)
    done = {}
    for cell, added in EVENTS[:first]:
        for to, v in added:
            done[to] = v
    queued = 2 + sum(len(a) for _, a in EVENTS[:first])
    if first == 0:
        queued = 0
    out = [pl.base(values=done)]
    TY = 236
    out.append(txt(TAPE_X, TY - 6, "queue: front on the left", 13, MUT, anchor="start", cls="fade", d=0.2))
    out.append(tape_slots(TY))
    for i in range(queued):
        out.append(chip(i, TY, "done" if i < first else "on"))
    i = queued
    if first == 0:
        for k in range(2):
            t_in = panel_times[1] + 0.3 * k
            out.append(g("pop", t_in, chip(k, TY)))
        i = 2
    for k in range(first, last):
        cell, added = EVENTS[k]
        for j, (to, v) in enumerate(added):
            d = add_t[k] + 0.2 * j
            out.append(g("pop", d, pl.number(to, v)))
            out.append(g("pop", d + 0.15, chip(i, TY)))
            i += 1
    # taken chips turn dim
    for k in range(first, last):
        out.append(g("fade", take_t[k] + 0.1, chip(k, TY, "done")))
    # the cell being looked at: a ring on the plan and on the tape
    cells = [EVENTS[k][0] for k in range(first, last)]
    times = [take_t[k] for k in range(first + 1, last)]
    ring = walk(pl.ring(cells[-1], LIME, 4), pl.hops(cells, times))
    slot = f'<rect x="{slot_x(last - 1) - 2:g}" y="{TY - 3}" width="{TAPE_W + 4}" height="34" rx="6" fill="none" stroke="{LIME}" stroke-width="3"/>'
    slot = walk(slot, [(take_t[k], -TAPE_P, 0) for k in range(first + 1, last)])
    out.append(g("fade", take_t[first] - 0.1, ring + slot))
    out.append(panel(190, panel_texts, panel_times, h=28))
    out.append(extra)
    return out


C = card("Gates go in first")
t_start, t_zero, t_takea, t_two, t_back, t_b, t_also = (at(C, "both gates start"), at(C, "each holding a zero"), at(C, "take the first gate"),
                                                       at(C, "give its two neighbours"), at(C, "they join the back"), at(C, "the second gate"),
                                                       at(C, "which also gets"))
take = {0: t_takea, 1: t_b}
add = {0: t_two + 0.3, 1: t_also}
w1 = walk_card(C, 0, 2, take, add, ["", "both gates join the queue", "gate 1: two rooms get 1", "gate 2: one room gets 1"],
               [0.2, t_start, t_two, t_also])
figs["WalkOne"] = "\n".join(w1)

C = card("Rings two and three")
t_ones, t_twos, t_threes, t_touch, t_left = (at(C, "the three rooms with a one"), at(C, "hand out twos"), at(C, "then the rooms with a two"),
                                             at(C, "the two waves touch"), at(C, "is left alone"))
take, add = {}, {}
start2 = max(1.0, t_ones + 0.6)
for j, k in enumerate((2, 3, 4)):
    take[k] = start2 + j * max(0.6, (t_threes - 0.4 - start2) / 3)
    add[k] = take[k] + 0.35
for j, k in enumerate((5, 6, 7)):
    take[k] = t_threes + j * max(0.6, (t_touch - 0.5 - t_threes) / 3)
    add[k] = take[k] + 0.35
assert all(take[k] < take[k + 1] for k in range(2, 7))
pl = centred(40, 5, 8)
(ax, ay), (bx, by) = pl.mid((1, 2)), pl.mid((1, 3))


def seam():
    # where rooms reached from gate 1 (left and top) touch rooms reached from gate 2: (1,2) against (1,3) and (2,2)
    x = (ax + bx) / 2
    y_top, y_mid = pl.xy((1, 2))[1] - 3, pl.xy((2, 2))[1] - 2.5
    return f'<path d="M{x:g} {y_top:g} V{y_mid:g} H{pl.xy((1, 2))[0] - 3:g}" fill="none" stroke="{CORAL}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'


assert [c for c, _ in EVENTS[5:8]] == [(2, 0), (0, 2), (2, 3)]
w2 = walk_card(C, 2, 8, take, add, ["rings 0 and 1 are done", "rooms with 1 hand out 2", "rooms with 2 hand out 3", "the two waves meet"],
               [0.2, t_ones, t_threes, t_touch], g("fade", t_touch, seam()))
figs["WalkTwo"] = "\n".join(w2)

C = card("Ring four ends")
t_four, t_dry, t_sealed, t_inf, t_near, t_once = (at(C, "two rooms get a four"), at(C, "the queue runs dry"), at(C, "the walled in room"),
                                                  at(C, "it still shows infinity"), at(C, "every other room"), at(C, "each cell left"))
assert [c for c, _ in EVENTS[8:12]] == [(3, 0), (1, 2), (1, 3), (2, 2)]
assert [len(a) for _, a in EVENTS[8:14]] == [1, 0, 0, 1, 0, 0]
take, add = {}, {}
take[8], take[9], take[10], take[11] = 0.6, 0.9, 1.2, t_four + 0.5
add[8], add[9], add[10], add[11] = max(t_four, 1.0), 0.9, 1.2, take[11] + 0.3
take[9] = add[8] + 0.35
take[10] = take[9] + 0.3
take[11] = take[10] + 0.4
add[11] = take[11] + 0.3
take[12] = max(t_dry - 0.2, add[11] + 0.6)
take[13] = take[12] + 0.5
add[12], add[13] = take[12], take[13]
pl = centred(40, 5, 8)
extra = g("pop", t_sealed, pl.ring(SEALED, CORAL, 4)) + g("pop", t_inf, pl.number(SEALED, I, CORAL, INK))
w3 = walk_card(C, 8, 14, take, add, ["rings 0 to 3 are done", "two rooms get 4", "queue empty: the search ends", "the walled in room stays ∞", "14 cells taken, each once"],
               [0.2, add[8], take[13] + 0.3, t_inf, t_once], extra)
figs["WalkThree"] = "\n".join(w3)

# ============================================================ Cards 16 and 17: the code
KW = {"def", "for", "in", "return", "if", "not", "and", "while"}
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


def code_window(lines, y0=10, fs=13, lh=19, d0=0.2, phases=()):
    """phases: [(time, [line indexes])]; each highlight leaves when the next one starts."""
    h = len(lines) * lh + 36
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for k, (t, idx) in enumerate(phases):
        body = "".join(f'<rect x="14" y="{y0 + 44 + i * lh - 14}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>' for i in idx)
        out.append(flash(body, t, phases[k + 1][0] if k + 1 < len(phases) else None))
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * 7.85 <= 346, (ind, parts)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.06 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


body, lines = source_lines("fill_rooms")
C = card("Every gate goes in")
t_all, t_take, t_look, t_found, t_join = (at(C, "collect all the gates"), at(C, "then take a cell"), at(C, "look at its four"),
                                          at(C, "each room found"), at(C, "joins the back"))
assert len(body) == 12 and "popleft" in body[7] and "around" in body[8] and "is_room" in body[9] and "append" in body[11]
figs["CodeFill"] = code_window(lines, y0=16, lh=20, phases=[(t_all, [1, 2, 3, 4, 5]), (t_take, [6, 7]), (t_look, [8]), (t_found, [9, 10]), (t_join, [11])])

body, lines = source_lines("is_room")
C = card("The room number")
t_in, t_hold, t_walls, t_filled, t_one = (at(C, "inside the grid"), at(C, "still holds infinity"), at(C, "walls and gates"),
                                          at(C, "and so does a filled room"), at(C, "so one check"))
assert len(body) == 5 and "== INF" in body[3]
cc = [code_window(lines, y0=14, lh=22, phases=[(t_in, [1, 2]), (t_hold, [3])])]
cc.append(txt(180, 186, "what is in the cell?", 13, MUT, cls="fade", d=t_hold))
chips = [("∞", "room", True, t_hold), ("-1", "wall", False, t_walls), ("0", "gate", False, t_walls + 0.4), ("3", "filled", False, t_filled)]
for k, (value, name, ok, t) in enumerate(chips):
    x = 26 + k * 82
    col = LIME if ok else CORAL
    ink = G if ok else INK
    cc.append(g("pop", t, f'<rect x="{x}" y="196" width="62" height="40" rx="8" fill="{col}"/>' + bold(x + 31, 222, value, 18, ink, code=True)
              + bold(x + 31, 254, f"{name} {'✓' if ok else '✗'}", 14, col)))
cc.append(caption("One check, no seen set.", t_one, y=284))
figs["CodeCheck"] = "\n".join(cc)

# ============================================================ Card 18: the cost
C = card("Each cell leaves")
t_full, t_four, t_room, t_gate = (at(C, "on a full size grid"), at(C, "with four checks"), at(C, "searching from every room"),
                                  at(C, "searching from every gate"))
BIG = 100_000_000


def bar(y, value, color, d, label):
    w = 328 * value / BIG
    drawn = max(3, round(w, 1))
    return (txt(16, y, label, 13, MUT, anchor="start", cls="fade", d=d)
            + f'<rect class="grow" style="--d:{d + 0.1:.2f}s" x="16" y="{y + 8}" width="{drawn:g}" height="22" rx="{min(4, drawn / 2):g}" fill="{color}"/>')


co = [bold(180, 24, "100 × 100 grid: cell visits", 15, LW, cls="fade", d=0.2)]
co.append(bar(62, 100_000_000, CORAL, t_room, "from every room (no gates)"))
co.append(bold(344, 110, "100,000,000", 14, CORAL, anchor="end", cls="fade", d=t_room + 0.6, code=True))
co.append(bar(134, 50_000_000, CORAL, t_gate, "from every gate (half are gates)"))
co.append(bold(188, 160, "50,000,000", 14, CORAL, anchor="start", cls="fade", d=t_gate + 0.8, code=True))
co.append(bar(206, 10_000, LIME, t_full, "one queue (at most)"))
co.append(bold(28, 231, "10,000, then × 4 checks", 14, LIME, anchor="start", cls="fade", d=t_four, code=True))
co.append(txt(180, 268, "Green bar widened so you can see it.", 13, MUT, cls="fade", d=t_full + 1.0))
co.append(txt(180, 286, "To scale it is 0.03 pixels long.", 13, MUT, cls="fade", d=t_full + 1.0))
figs["Cost"] = "\n".join(co)

# ============================================================ Card 19: watch out
C = card("Never finish")
pl = centred(40, 5, 8)
t_alone, t_never, t_six, t_one, t_second = (at(C, "from the first gate alone"), at(C, "never change a filled"), at(C, "gets a six"),
                                            at(C, "one step is enough"), at(C, "the second gate then"))
wo = [pl.base()]
wo.append(g("out", t_second, g("pop", t_alone, pl.ring((0, 0), LIME, 4))))
order = sorted((cell for cell in ROOMS if BUG[cell[0]][cell[1]] != I), key=lambda x: BUG[x[0]][x[1]])
dur = max(1.6, t_six - t_alone - 0.6)
for cell in order:
    v = BUG[cell[0]][cell[1]]
    wo.append(g("pop", t_alone + 0.3 + dur * (v - 1) / 6, pl.number(cell, v)))
wo.append(g("pop", t_six, pl.number((2, 4), 6, CORAL, INK)))
(ax, ay), (bx, by) = pl.mid((2, 4)), pl.mid((3, 4))
wo.append(g("pop", t_one, pl.ring((2, 4), CORAL, 4)))
wo.append(g("pop", t_second, pl.ring((3, 4), LW, 4)))
wo.append(cross(ax + 17, (ay + by) / 2, 10, t_second + 0.5))
wo.append(panel(196, ["", "gate 1 alone fills every room it can", "6 steps written, but 1 is enough", "gate 2 finds no ∞ beside it"],
                [0.2, t_alone, t_six, t_second], final_fill=CORAL, h=34))
wo.append(caption("Queue every gate before the loop.", t_second + 1.2, y=266))
figs["WrongOrder"] = "\n".join(wo)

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
    assert not l.strip() or l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
