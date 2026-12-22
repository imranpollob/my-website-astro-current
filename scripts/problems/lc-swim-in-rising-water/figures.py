"""Generate the lc-swim-in-rising-water short's figures (inner SVG only, no braces).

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
from solution import (flood, halving_trace, heap_trace, join_trace, near, right_down_only, simple_routes,  # noqa: E402
                      swim, swim_by_halving, swim_by_joining, swim_every_minute, worst)

OUT = sys.argv[1]
SLUG = "lc-swim-in-rising-water"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
YAML = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the example and everything the figures claim about it ----------
GRID = [[0, 5, 4, 13], [2, 15, 12, 1], [8, 11, 9, 14], [10, 7, 6, 3]]
assert swim(GRID) == swim_every_minute(GRID) == swim_by_halving(GRID) == swim_by_joining(GRID) == 10
AT = {v: (r, c) for r, row in enumerate(GRID) for c, v in enumerate(row)}      # height -> cell
ROUTE = [0, 2, 8, 10, 7, 6, 3]
OTHER = [0, 5, 4, 13, 1, 14, 3]
ROUTES = [[GRID[r][c] for r, c in p] for p in simple_routes(4)]
assert [p for p in ROUTES if max(p) <= 10] == [ROUTE] and OTHER in ROUTES and max(OTHER) == 14


def pool(minute):
    """The heights you can reach at this minute, nearest first."""
    wet = flood(GRID, minute)
    return sorted((GRID[r][c] for r, c in wet), key=lambda h: (sum(AT[h]), AT[h]))


SIZES = [len(pool(t)) for t in range(11)]
assert SIZES == [1, 1, 2, 2, 2, 4, 4, 4, 5, 5, 10] and sum(SIZES) == 40
EDGE5 = sorted({h for v in pool(5) for h, _ in near(GRID, AT[v]) if h not in pool(5)})
assert sorted(pool(5)) == [0, 2, 4, 5] and EDGE5 == [8, 12, 13, 15]
TRIES = halving_trace(GRID)
assert TRIES == [(7, False), (11, True), (9, False), (10, True)]
HEAP = heap_trace(GRID)
assert [s[0] for s in HEAP] == [0, 2, 5, 4, 8, 10, 7, 6, 3]
TRAP = [[1, 14, 16, 19, 22], [4, 24, 8, 2, 10], [7, 0, 5, 21, 6], [18, 20, 17, 23, 9], [12, 15, 13, 11, 3]]
assert swim(TRAP) == 10 and right_down_only(TRAP) == 16
W = worst(50)
EVERY, HALF, ONCE = 3_126_250, sum(len(flood(W, m)) for m, _ in halving_trace(W)), len(heap_trace(W))
assert (HALF, ONCE) == (25_005, 2_500) and EVERY == sum(range(1, 2501))        # EVERY is counted in the tests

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


KW = {"def", "for", "in", "return", "if", "not", "else", "else:", "and", "while", "continue"}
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
class Geo:
    """Where a grid sits: top left corner, cell size, pitch, number size, and the heights."""
    def __init__(self, x, y, s=48, pitch=55, fs=18, grid=GRID):
        self.x, self.y, self.s, self.pitch, self.fs, self.grid = x, y, s, pitch, fs, grid
        self.at = {v: (r, c) for r, row in enumerate(grid) for c, v in enumerate(row)}

    def xy(self, h):
        r, c = self.at[h]
        return self.x + c * self.pitch, self.y + r * self.pitch

    def mid(self, h):
        x, y = self.xy(h)
        return x + self.s / 2, y + self.s / 2

    def cell(self, h, fill=MID, ink=MUT):
        x, y = self.xy(h)
        return (f'<rect x="{x:g}" y="{y:g}" width="{self.s}" height="{self.s}" rx="{self.s / 6:.1f}" fill="{fill}"/>'
                f'<text class="code" x="{x + self.s / 2:g}" y="{y + self.s / 2 + self.fs * .36:.1f}" text-anchor="middle" '
                f'font-size="{self.fs}" font-weight="600" fill="{ink}">{h}</text>')

    def dry(self):
        return "\n".join(self.cell(h) for h in sorted(self.at))

    def lit(self, h, d, fill=LIME, ink=G, cls="fade"):
        return g(cls, d, self.cell(h, fill, ink))

    def ring(self, h, color=LW, w=3, dash=""):
        x, y = self.xy(h)
        k = 2.5
        da = f' stroke-dasharray="{dash}"' if dash else ""
        return (f'<rect x="{x - k:g}" y="{y - k:g}" width="{self.s + 2 * k:g}" height="{self.s + 2 * k:g}" rx="{self.s / 6 + k:.1f}" '
                f'fill="none" stroke="{color}" stroke-width="{w}"{da}/>')

    def bridge(self, a, b, fill=LIME):
        """Fills the gap between two touching cells, so a route or pool reads as one piece."""
        (ax, ay), (bx, by) = self.mid(a), self.mid(b)
        assert abs(ax - bx) + abs(ay - by) == self.pitch, (a, b)
        gap, t = self.pitch - self.s + 2, self.s * 0.44
        cx, cy = (ax + bx) / 2, (ay + by) / 2
        w, h = (gap, t) if ay == by else (t, gap)
        return f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>'

    def route(self, cells, times, fill=LIME, ink=G):
        out = []
        for k, (h, t) in enumerate(zip(cells, times)):
            if k:
                out.append(g("fade", t, self.bridge(cells[k - 1], h, fill)))
            out.append(self.lit(h, t, fill, ink))
        return "\n".join(out)

    def travel(self, cells, times, color=LW, w=3):
        """A ring that starts on cells[0] at times[0] and steps to cells[k] at times[k]."""
        hops = []
        for k in range(1, len(cells)):
            (ax, ay), (bx, by) = self.mid(cells[k - 1]), self.mid(cells[k])
            hops.append((times[k], ax - bx, ay - by))
        return g("fade", times[0], walk(self.ring(cells[-1], color, w), hops))


MAIN = Geo(12, 10)
WET = dict(fill=MUT, ink=G)          # covered, but not in your pool
SX, SW = 238, 114                    # the side column
SC = SX + SW / 2


def spread(t0, t1, n):
    return [t0 + (t1 - t0) * k / max(n - 1, 1) for k in range(n)]


def side_box(y, h, d=0.2, x=SX, w=SW):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


def gauge(times, x=316, y=10, w=30, h=213, d0=0.2, top=15):
    """A tube with one band per level; times[level] is when the water reaches it."""
    out = [f'<rect class="fade" style="--d:{d0:.2f}s" x="{x - 4}" y="{y}" width="{w + 8}" height="{h}" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>']
    step = (h - 10) / (top + 1)
    for lv, t in sorted(times.items()):
        yy = y + h - 5 - (lv + 1) * step
        out.append(f'<rect class="fade" style="--d:{t:.2f}s" x="{x}" y="{yy:.1f}" width="{w}" height="{step - 1.2:.1f}" rx="2" fill="{MUT}"/>')
    for lv in (0, 5, 10, 15):
        yy = y + h - 5 - (lv + 0.5) * step + 4.4
        ink = G if lv in times else MUT
        if lv in times:
            out.append(g("out", times[lv], txt(x + w / 2, yy, str(lv), 12, MUT, cls="fade", d=d0)))
            out.append(txt(x + w / 2, yy, str(lv), 12, ink, extra=' font-weight="600"', cls="fade", d=times[lv]))
        else:
            out.append(txt(x + w / 2, yy, str(lv), 12, ink, cls="fade", d=d0))
    return "\n".join(out)


def stat(y, label, values, times, fs=30, final_fill=LIME, x=271, fill=LW):
    return txt(x, y, label, 13, MUT, cls="fade", d=0.3) + "\n" + swap_text(x, y + fs * 0.98 + 3, values, times, fs=fs, fill=fill, final_fill=final_fill, code=True)


# ============================================================ Cover
cv = Geo(73.5, 8)
cov = [cv.dry()]
for h in (1, 4, 5, 9):
    cov.append(cv.lit(h, 0.2 + 0.1 * h, **WET))
cov.append(cv.route(ROUTE, [0.9 + 0.25 * k for k in range(7)]))
cov += [g("fade", 0.2, cv.ring(0)), g("fade", 0.2, cv.ring(3))]
cov.append(caption("The way opens at minute 10", 2.6, y=262, fs=20))
figs["Cover"] = "\n".join(cov)

# ============================================================ Card 2: the problem
C = card("Wait until the water")
t_num, t_five, t_cov, t_start, t_swim, t_only, t_no, t_ten = (at(C, "each number is"), at(C, "at minute five"), at(C, "covers every height"), at(C, "start at the top left"), at(C, "swim up down"),
                                                       at(C, "only over covered"), at(C, "swimming takes no time"), at(C, "in this grid"))
tc = [MAIN.dry(), g("out", t_five - 0.2, g("pop", t_num, MAIN.ring(8, LIME)))]
lv = dict(zip(range(6), spread(t_five, t_cov + 1.0, 6)))
lv.update(zip(range(6, 11), spread(t_ten, t_ten + 1.6, 5)))
for h in range(11):
    tc.append(MAIN.lit(h, lv[h], **WET))
t_go = at(C, "that works is ten", 1)
tp = dict(zip([0, 5, 4, 2], [t_start, t_swim + 0.3, t_swim + 0.8, t_swim + 1.4]))
for h, t in tp.items():
    tc.append(MAIN.lit(h, t))
tr = spread(t_go, t_go + 2.1, 7)
tc.append(MAIN.route(ROUTE, tr))
tc.append(g("out", t_go - 0.3, MAIN.travel([0, 5, 4, 5, 0, 2], [t_start, t_swim + 0.3, t_swim + 0.8, t_swim + 1.1, t_swim + 1.25, t_swim + 1.4])))
tc.append(MAIN.travel(ROUTE, tr))
tc.append(gauge(lv))
tc.append(stat(26, "minute", ["0", "5", "10"], [0.3, t_cov, t_ten + 1.6], fs=36))
tc.append(status_panel(236, ["", "each number is a height", "covered: heights 0 to 5", "swim up, down, left or right", "no time at all", "open at minute 10"],
                       [0.2, t_num, t_cov, t_swim, t_no, t_go], fs=16))
figs["TheProblem"] = "\n".join(tc)

# ============================================================ Card 3: two pools
C = card("Being under water")
t_far, t_can, t_no, t_six, t_four, t_two, t_dry, t_need = (at(C, "the far corner goes"), at(C, "can you swim"), at(C, "no look again"), at(C, "at minute six"), at(C, "a pool of four"),
                                                     at(C, "the corner has"), at(C, "dry land lies"), at(C, "you need one"))
tw = [MAIN.dry()]
lv = dict(zip(range(4), [0.3, 0.5, 0.7, t_far + 0.6]))
lv.update({4: t_six, 5: t_six + 0.35, 6: t_six + 0.7})
for h in (0, 2):
    tw.append(MAIN.lit(h, lv[h]))
for h in (1, 3):
    tw.append(MAIN.lit(h, lv[h], **WET))
for h in (4, 5, 6):
    tw.append(MAIN.lit(h, lv[h], **WET))
tw.append(g("out", t_six, g("pop", t_far + 0.6, MAIN.ring(3))))
cx, cy = MAIN.mid(3)
tw.append(g("out", t_six, cross(cx + 21, cy - 21, 10, t_no)))
for h, t in zip((0, 2, 5, 4), spread(t_four, t_four + 0.9, 4)):
    tw.append(MAIN.lit(h, t))
for a, b in ((0, 2), (0, 5), (5, 4)):
    tw.append(g("fade", t_four + 1.0, MAIN.bridge(a, b)))
for h in (3, 6):
    tw.append(MAIN.lit(h, t_two, fill=LW))
tw.append(g("fade", t_two + 0.3, MAIN.bridge(6, 3, LW)))
for k, h in enumerate(EDGE5):
    tw.append(g("pop", t_dry + 0.15 * k, MAIN.ring(h, CORAL)))
tw.append(gauge(lv))
tw.append(stat(26, "minute", ["0", "3", "6"], [0.3, t_far + 0.6, t_six + 0.7], fs=36))
tw.append(stat(96, "your pool", ["2", "4"], [1.0, t_four + 0.9], fs=30))
tw.append(stat(160, "corner's", ["", "1", "2"], [0.3, t_far + 0.6, t_two], fs=30, final_fill=LW))
tw.append(status_panel(236, ["", "3 is covered: swim there?", "no way through", "minute 6: look again", "two pools", "two pools, dry land between", "wait for one pool"],
                       [0.2, t_far + 0.6, t_no, t_six, t_two, t_dry, t_need], fs=16))
figs["TwoPools"] = "\n".join(tw)

# ============================================================ Card 4: the rules
C = card("Every height appears")
t_50, t_2500, t_h, t_gap, t_one, t_last, t_always = (at(C, "up to fifty"), at(C, "so two thousand"), at(C, "the heights count"), at(C, "with no gaps"), at(C, "so each minute"),
                                               at(C, "in the last minute"), at(C, "so there is always"))
ru = [MAIN.dry()]
seq = spread(t_h, t_gap + 1.2, 16)
for h in range(16):                          # count the heights up once
    ru.append(flash(MAIN.ring(h, LW), seq[h], seq[h] + 0.45))
lv = dict(zip(range(16), spread(t_one, t_last + 1.2, 16)))
for h in range(16):
    ru.append(MAIN.lit(h, lv[h], **WET))
for y, a, b, t in ((10, "rows, columns", "≤ 50", t_50), (84, "cells", "≤ 2,500", t_2500), (158, "heights here", "0 to 15", t_h)):
    ru.append(side_box(y, 65))
    ru.append(txt(SC, y + 22, a, 13, MUT, cls="fade", d=0.3))
    ru.append(bold(SC, y + 50, b, 20, LIME, cls="pop", d=t, code=True))
ru.append(status_panel(236, ["", "0, 1, 2, 3 … each one once", "one new cell a minute", "all covered: always an answer"], [0.2, t_h, t_one, t_last + 1.2], fs=16))
figs["Rules"] = "\n".join(ru)

# ============================================================ Card 5: two routes as bars
C = card("What makes one route")
t_here, t_seven, t_rise, t_first, t_10, t_second, t_14, t_what = (at(C, "here are two"), at(C, "both have seven"), at(C, "now let the water"), at(C, "the first route opens"), at(C, "minute ten", 1),
                                                            at(C, "the second opens"), at(C, "minute fourteen", 1), at(C, "what is it about"))
BASE, U, BW, BP = 206, 11, 17, 22
lv = dict(zip(range(1, 11), spread(t_rise + 0.3, t_10, 10)))
lv.update(zip(range(11, 15), spread(t_10 + 0.6, t_14, 4)))
lv[0] = t_rise
tr = []
for x0, cells, t_open, name in ((10, ROUTE, t_10, "first route"), (186, OTHER, t_14, "second route")):
    tr.append(f'<rect class="fade" style="--d:.2s" x="{x0}" y="34" width="164" height="{BASE - 34 + 26}" rx="10" fill="{P}"/>')
    tr.append(txt(x0 + 82, 24, name, 14, LW, cls="fade", d=0.3))
    for k in range(1, 15):
        tr.append(f'<rect class="fade" style="--d:{lv[k]:.2f}s" x="{x0 + 3}" y="{BASE - k * U}" width="158" height="{U + (0.3 if k > 1 else 0)}" fill="{MID}"/>')
    for i, h in enumerate(cells):
        x = x0 + 6.5 + i * BP
        hh = max(h * U, 3)
        t = t_here + 0.4 + 0.12 * i
        tr.append(g("up", t, f'<rect x="{x}" y="{BASE - hh}" width="{BW}" height="{hh}" rx="3" fill="{LW}"/>' + bold(x + BW / 2, BASE + 17, str(h), 13, LW, code=True)))
        tr.append(g("fade", max(lv[h], t + 0.6), f'<rect x="{x}" y="{BASE - hh}" width="{BW}" height="{hh}" rx="3" fill="{LIME}"/>' + bold(x + BW / 2, BASE + 17, str(h), 13, LIME, code=True)))
    xs = [x0 + 6.5 + BW / 2 + i * BP for i in range(7)]
    yy = BASE - max(cells) * U - 9
    dot = f'<circle cx="{xs[-1]}" cy="{yy}" r="7" fill="{LW}" stroke="{G}" stroke-width="2"/>'
    tr.append(g("fade", t_open + 0.2, walk(dot, [(t_open + 0.5 + 0.14 * i, -BP, 0) for i in range(6)])))
tr.append(status_panel(240, ["", "7 cells each", "the water rises", "first: minute 10", "second: minute 14", "what sets the minute?"], [0.2, t_seven, t_rise, t_10, t_14, t_what], fs=16))
figs["TwoRoutes"] = "\n".join(tr)

# ============================================================ Card 6: the stuck pool
C = card("Your pool is stuck")
t_pool, t_dry, t_six, t_sev, t_when, t_how = (at(C, "your pool holds"), at(C, "the dry cells around"), at(C, "minute six changes"), at(C, "minute seven still"), at(C, "when does it grow"), at(C, "could you know"))
st = [MAIN.dry()]
lv = dict(zip(range(6), [0.2 + 0.08 * k for k in range(6)])) | {6: t_six, 7: t_sev}
for h in (1, 3, 6, 7):
    st.append(MAIN.lit(h, lv[h], **WET))
ts_ = [at(C, "zero two five and four", k) for k in (0, 1, 2, 4)]
for a, b, t in ((0, 2, ts_[1]), (0, 5, ts_[2]), (5, 4, ts_[3])):
    st.append(g("fade", t, MAIN.bridge(a, b)))
for h, t in zip((0, 2, 5, 4), ts_):
    st.append(MAIN.lit(h, t))
for h, k in zip(EDGE5, (0, 1, 2, 4)):
    st.append(g("pop", at(C, "eight twelve thirteen and fifteen", k), MAIN.ring(h, LW)))
st.append(gauge(lv))
st.append(stat(26, "minute", ["5", "6", "7"], [0.4, t_six, t_sev], fs=36, final_fill=LW))
st.append(stat(96, "your pool", ["4"], [ts_[3]], fs=30))
st.append(g("pop", t_when, f'<circle cx="271" cy="190" r="21" fill="{LIME}"/>' + bold(271, 199, "?", 26, G)))
st.append(status_panel(236, ["", "your pool at minute 5", "dry cells all around", "6 is covered: no change", "7 is covered: no change", "it grows at minute …", "without checking each one?"], [0.2, t_pool, t_dry, t_six, t_sev, t_when, t_how], fs=16))
figs["StuckPool"] = "\n".join(st)

# ============================================================ Card 8: search every minute
C = card("Search from the start")
tm = {0: at(C, "at minute zero"), 2: at(C, "at minute two"), 5: at(C, "at minute five"), 8: at(C, "at minute eight"), 10: at(C, "at minute ten")}
t_far, t_ff = at(C, "one of them is"), at(C, "this search is")
keys = [0, 2, 5, 8, 10]
lv = {}
for a, b in zip(keys, keys[1:]):
    gap = tm[b] - tm[a]
    for k, m in enumerate(range(a + 1, b + 1)):
        lv[m] = tm[b] - 0.25 * (b - m)
lv[0] = 0.3
ev = [MAIN.dry()]
for h in range(11):
    ev.append(MAIN.lit(h, lv[h], **WET))
for i, m in enumerate(keys):
    cells = pool(m)
    out = tm[keys[i + 1]] - 0.55 if i < 4 else None
    step = 0.22 if m < 10 else 0.26
    times = [tm[m] + 0.45 + step * k for k in range(len(cells))]
    if m == 10:
        order = [0, 5, 2, 4, 8, 10, 7, 6, 9, 3]
        assert sorted(order) == sorted(cells)
        cells = order
    for h, t in zip(cells, times):
        ev.append(flash(MAIN.cell(h, LIME, G), t, out))
ev.append(g("pop", max(t_far, times[-1] + 0.2), MAIN.ring(3, LW)))
ev.append(gauge(lv))
ev.append(stat(26, "minute", [str(m) for m in keys], [0.3] + [tm[m] for m in keys[1:]], fs=36))
ev.append(stat(96, "reached", [str(SIZES[m]) for m in keys], [tm[m] + 0.5 for m in keys], fs=30))
ev.append(stat(160, "all visits", [str(sum(SIZES[:m + 1])) for m in keys], [tm[m] + 0.6 for m in keys], fs=30, final_fill=CORAL))
ev.append(status_panel(236, ["", "minute 0: only the start", "start over: 2 cells", "start over: 4 cells", "start over: 5 cells", "start over: 10 cells", "corner reached", "a flood fill"],
                       [0.2] + [tm[m] + 0.3 for m in keys] + [max(t_far, times[-1] + 0.2), t_ff + 0.4], fs=16))
figs["EveryMinute"] = "\n".join(ev)

# ============================================================ Card 9: visit counts
C = card("Every search starts over")
t_start, t_below, t_forty, t_16, t_worst, t_three = at(C, "so the start is"), at(C, "and the cell below"), at(C, "that is forty"), at(C, "in a grid of"), at(C, "in the worst"), at(C, "over three million")
VIS = {h: sum(h in pool(t) for t in range(11)) for h in range(16)}
assert sum(VIS.values()) == 40 and VIS[0] == 11 and VIS[2] == 9
vc = []
for h in range(16):
    x, y = MAIN.xy(h)
    vc.append(f'<rect x="{x}" y="{y}" width="48" height="48" rx="8" fill="{MID}"/>' + txt(x + 7, y + 17, str(h), 13, MUT, anchor="start", extra=' class="code"'))
rest = [h for h in sorted(VIS, key=lambda h: (-VIS[h], h)) if VIS[h] and h not in (0, 2)]
times = {0: t_start, 2: t_below} | dict(zip(rest, spread(t_below + 0.9, t_forty, len(rest))))
for h, t in times.items():
    x, y = MAIN.xy(h)
    fill, ink = (CORAL, INK) if VIS[h] > 1 else (LIME, G)
    vc.append(g("pop", t, f'<rect x="{x}" y="{y}" width="48" height="48" rx="8" fill="{fill}"/>' + txt(x + 7, y + 17, str(h), 13, ink, anchor="start", extra=' class="code"')
                + bold(x + 41, y + 40, f"×{VIS[h]}", 17, ink, anchor="end", code=True)))
for y, a, b, t, col in ((10, "searches", "11", t_start, LW), (84, "visits", "40", t_forty, CORAL), (158, "cells", "16", t_16, LIME)):
    vc.append(side_box(y, 65))
    vc.append(txt(SC, y + 22, a, 13, MUT, cls="fade", d=0.3))
    vc.append(bold(SC, y + 54, b, 28, col, cls="pop", d=t, code=True))
vc.append(status_panel(236, ["", "× how often it is visited", "50 × 50: 3,126,250 visits"], [0.2, t_start, t_three], final_fill=CORAL, fs=17))
figs["VisitCounts"] = "\n".join(vc)

# ============================================================ Card 10: halve the minutes
C = card("Once a way is open")
t_rise, t_no, t_yes, t_half = at(C, "water only rises"), at(C, "so the answers are"), at(C, "and then yes"), at(C, "that means you")
tt = [at(C, "seven is a no"), at(C, "eleven is a yes"), at(C, "nine is a no"), at(C, "ten is a yes")]
tl = [at(C, "so look later"), at(C, "so look earlier"), tt[2] + 0.7, at(C, "that took four")]
t_bs = at(C, "this is binary search")
CW, CP, CX, CY = 19.4, 21.4, 9.8, 34
hm = [txt(12, 24, "minutes", 13, MUT, anchor="start", cls="fade", d=0.2)]


def mcell(m, fill, ink):
    x = CX + m * CP
    return f'<rect x="{x:.1f}" y="{CY}" width="{CW}" height="34" rx="4" fill="{fill}"/>' + bold(x + CW / 2, CY + 22, str(m), 13, ink, code=True)


for m in range(16):
    hm.append(g("fade", 0.2 + 0.05 * m, mcell(m, LW, G)))
low, high = 0, 15
for (m, ok), a, b in zip(TRIES, tt, tl):
    gone = [k for k in range(low, high + 1) if (k > m if ok else k < m)]
    for k in gone:
        hm.append(g("fade", b, mcell(k, MID, MUT)))
    hm.append(g("fade", a, mcell(m, LIME if ok else CORAL, G if ok else INK)))
    low, high = (low, m) if ok else (m + 1, high)
assert low == high == 10
px = [CX + m * CP + CW / 2 for m, _ in TRIES]
ptr = f'<path d="M{px[-1]:.1f} {CY + 38} l-7 11 h14 Z" fill="{LW}"/>'
hm.append(g("fade", t_half, walk(ptr, [(tt[k] - 0.35, px[k - 1] - px[k], 0) for k in range(1, 4)])))
sm = Geo(14, 100, 28, 31.5, 13)
hm.append(sm.dry())
for i, (m, ok) in enumerate(TRIES):
    out = tt[i + 1] - 0.35 if i < 3 else None
    for h in range(m + 1):
        if h not in pool(m):
            hm.append(flash(sm.cell(h, MUT, G), tt[i], out))
    for h in pool(m):
        hm.append(flash(sm.cell(h, LIME, G), tt[i] + 0.15, out))
hm.append(f'<rect class="fade" style="--d:.2s" x="152" y="100" width="200" height="123" rx="12" fill="{P}"/>')
hm.append(txt(202, 124, "can you cross?", 13, MUT, cls="fade", d=0.3))
hm.append(swap_text(202, 164, ["", "7: no", "11: yes", "9: no", "10: yes"], [0.3] + tt, fs=21, final_fill=LIME, code=True))
hm.append(swap_text(202, 200, ["", "look later", "", "look earlier", "", "look later", "", "found it"], [0.3, tl[0], tt[1], tl[1], tt[2], tl[2], tt[3], tt[3] + 0.6], fs=14, fill=MUT))
hm.append(txt(306, 124, "searches", 13, MUT, cls="fade", d=0.3))
hm.append(swap_text(306, 172, ["0", "1", "2", "3", "4"], [0.3] + tt, fs=36, final_fill=LIME, code=True))
hm.append(status_panel(236, ["", "a pool never shrinks", "no, no, no …", "no, no, no … yes, yes, yes", "ask the middle minute", "4 searches, not 11", "binary search"],
                       [0.2, t_rise, t_no, t_yes, t_half, tl[3], t_bs + 0.4], fs=16))
figs["HalveMinutes"] = "\n".join(hm)

# ============================================================ Card 11: the two search loops
C = card("Same question")
b1, l1 = source_lines("swim_every_minute")
b2, l2 = source_lines("swim_by_halving")
t_first, t_until, t_mid, t_yes, t_no = at(C, "the first counts"), at(C, "until the answer"), at(C, "the second asks"), at(C, "after a yes"), at(C, "after a no")
off = len(b1) + 1
hl = [line_of(b1, "while not"), line_of(b1, "minute += 1"), off + line_of(b2, "mid = "), off + line_of(b2, "high = mid"), off + line_of(b2, "low = mid + 1")]
figs["CodeSearch"] = code_window(l1 + [(0, [])] + l2, y0=4, h=288, lh=16.6, hl=hl, hl_d=[t_until, t_first, t_mid, t_yes, t_no])

# ============================================================ Card 12: found again
C = card("Twelve searches")
t_half, t_12, t_look, t_nine, t_ten, t_same, t_new, t_why = (at(C, "halving two thousand"), at(C, "at most twelve"), at(C, "but look at"), at(C, "the search at nine"), at(C, "the search at ten"),
                                                       at(C, "those same five"), at(C, "anything new"), at(C, "why throw"))
FULL = 336
fa = [txt(12, 22, "every minute: 2,500 searches", 13, MUT, anchor="start", cls="fade", d=t_half),
      f'<rect class="grow" style="--d:{t_half:.2f}s" x="12" y="29" width="{FULL}" height="16" rx="3" fill="{CORAL}"/>',
      txt(12, 65, "halving: 12 searches", 13, LIME, anchor="start", cls="fade", d=t_12),
      f'<rect class="grow" style="--d:{t_12:.2f}s" x="12" y="72" width="{FULL * 12 / 2500:.2f}" height="16" fill="{LIME}"/>']
ga, gb = Geo(16, 118, 32, 36, 14), Geo(204, 118, 32, 36, 14)
fa += [bold(86, 110, "minute 9", 14, LW, cls="fade", d=t_look), bold(274, 110, "minute 10", 14, LW, cls="fade", d=t_look)]
fa += [g("fade", t_look, ga.dry()), g("fade", t_look, gb.dry())]
for h in range(10):
    if h not in pool(9):
        fa.append(ga.lit(h, t_look + 0.2, **WET))
for h in range(11):
    fa.append(gb.lit(h, t_look + 0.2, **WET))
old = [0, 5, 2, 4, 8]
assert sorted(old) == sorted(pool(9))
for h, t in zip(old, spread(t_nine + 0.3, t_nine + 1.6, 5)):
    fa.append(ga.lit(h, t))
for h, t in zip(old, spread(t_ten + 0.3, t_same + 0.9, 5)):
    fa.append(gb.lit(h, t, CORAL, INK))
new = [10, 7, 6, 9, 3]
assert sorted(old + new) == sorted(pool(10))
for h, t in zip(new, spread(t_new, t_new + 1.0, 5)):
    fa.append(gb.lit(h, t))
fa.append(g("fade", t_same, arrow(162, 188, 198, 188, CORAL, 3, 9)))
fa.append(txt(180, 176, "again", 13, CORAL, cls="fade", d=t_same))
fa.append(caption("the same 5 cells, found again", t_same + 0.5, color=CORAL, y=284, fs=16))
figs["FoundAgain"] = "\n".join(fa)

# ============================================================ Card 13: the key idea
C = card("Keep the pool")
t_never, t_list, t_edge, t_low, t_take, t_heap, t_dij, t_cost, t_tot = (at(C, "never start over"), at(C, "keep a list"), at(C, "called the edge"), at(C, "the lowest one"), at(C, "so take it next"), at(C, "a min heap"),
                                                                   at(C, "this is dijkstras"), at(C, "a route costs"), at(C, "not its total"))


def chip(h, i, fill=LW, ink=G, x0=246, y0=112, cw=46, ch=30, gx=6, gy=6):
    x, y = x0 + (i % 2) * (cw + gx), y0 + (i // 2) * (ch + gy)
    return f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="7" fill="{fill}"/>' + bold(x + cw / 2, y + 21, str(h), 16, ink, code=True)


ki = [MAIN.dry()]
for h in (1, 3):
    ki.append(MAIN.lit(h, 0.2, **WET))
for a, b in ((0, 2), (0, 5), (5, 4)):
    ki.append(g("fade", 0.3, MAIN.bridge(a, b)))
for h in (0, 2, 5, 4):
    ki.append(MAIN.lit(h, 0.3))
for h, t in zip(EDGE5, spread(t_list + 0.3, t_edge, 4)):
    ki.append(g("pop", t, MAIN.ring(h, LW)))
ki.append(side_box(10, 213))
ki.append(txt(SC, 34, "the edge", 14, MUT, cls="fade", d=t_edge))
YS = [46, 86, 126, 166]
for h, y, t in zip(EDGE5, YS, spread(t_edge, t_edge + 0.6, 4)):
    ki.append(g("up", t, f'<rect x="258" y="{y}" width="74" height="32" rx="8" fill="{LW}"/>' + bold(295, y + 22, str(h), 17, G, code=True)))
ki.append(g("fade", t_low, f'<rect x="258" y="46" width="74" height="32" rx="8" fill="{LIME}"/>' + bold(295, 68, "8", 17, G, code=True)))
ki.append(g("fade", t_take, MAIN.bridge(2, 8)))
ki.append(MAIN.lit(8, t_take))
ki.append(g("pop", t_low, MAIN.ring(8, LIME, 4)))
ki.append(txt(SC, 215, "min heap", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_heap))
ki.append(status_panel(236, ["", "keep the pool", "the edge: cells that touch it", "the lowest opens first", "Dijkstra, with one change", "0 2 8 10 7 6 3 costs 10", "highest 10, not total 36"],
                       [0.2, t_never, t_list, t_low, t_dij, t_cost, t_tot], fs=16))
assert sum(ROUTE) == 36
figs["KeyIdea"] = "\n".join(ki)

# ============================================================ Card 14: every way out crosses the edge
C = card("Every way out")
t_could, t_e = at(C, "could taking"), [at(C, "eight twelve thirteen and fifteen", k) for k in (0, 1, 2, 4)]
t_every, t_cross, t_low, t_no, t_wait = at(C, "every route to"), at(C, "cross one of"), at(C, "the lowest is eight"), at(C, "so no route"), at(C, "and waiting for it")
wo = [MAIN.dry()]
for h in (1, 3):
    wo.append(MAIN.lit(h, 0.2, **WET))
exits = [[2, 8, 10, 7, 6, 3], [5, 15, 11, 7, 6, 3], [4, 12, 9, 6, 3], [4, 13, 1, 14, 3]]
assert sorted(e[1] for e in exits) == EDGE5
marks = spread(t_every, t_low - 0.75, 4)
for e, t, nxt in zip(exits, marks, marks[1:] + [t_low - 0.1]):
    body = "".join(MAIN.bridge(a, b, LW) for a, b in zip(e, e[1:])) + "".join(MAIN.cell(h, LW, G) for h in e[2:]) + MAIN.cell(e[1], CORAL, INK)
    wo.append(flash(body, t, nxt - 0.12))
for a, b in ((0, 2), (0, 5), (5, 4)):
    wo.append(g("fade", 0.3, MAIN.bridge(a, b)))
for h in (0, 2, 5, 4):
    wo.append(MAIN.lit(h, 0.3))
for h, t in zip(EDGE5, t_e):
    wo.append(g("pop", t, MAIN.ring(h, LW)))
wo.append(MAIN.lit(8, t_low, LW, G))
wo.append(g("pop", t_low, MAIN.ring(8, LIME, 4)))
wo.append(side_box(10, 213))
wo.append(txt(SC, 34, "each way opens", 14, MUT, cls="fade", d=0.3))
for h, y, t, e in zip(EDGE5, YS, t_e, [exits[0], exits[2], exits[3], exits[1]]):
    need = max(e)
    wo.append(g("up", t, f'<rect x="246" y="{y}" width="98" height="32" rx="8" fill="{LW}"/>' + bold(295, y + 21, f"minute {h}+", 14, G, code=True)))
wo.append(g("fade", t_low, f'<rect x="246" y="46" width="98" height="32" rx="8" fill="{LIME}"/>' + bold(295, 67, "minute 8+", 14, G, code=True)))
wo.append(txt(SC, 215, "+ means or later", 13, MUT, cls="fade", d=t_e[3]))
wo.append(status_panel(236, ["", "is the lowest a mistake?", "four ways out of the pool", "each route crosses one", "nothing opens before 8", "so wait for 8"], [0.2, t_could, t_e[0], t_every, t_low, t_wait], fs=16))
figs["WayOut"] = "\n".join(wo)


# ============================================================ Cards 15 and 16: the walk
def heap_walk(first, steps, takes, joins, texts, text_t, start_edge, minute0):
    """steps: indexes into HEAP. takes[k]: when step k pops; joins[k]: when its new cells join (or None)."""
    out = [MAIN.dry()]
    done = [HEAP[i][0] for i in range(first)]
    for h in range(minute0 + 1 if minute0 is not None else 0):
        if h not in done:
            out.append(MAIN.lit(h, 0.15, **WET))
    minute, prev = minute0 or 0, minute0
    for k, i in enumerate(steps):            # newly covered cells, as the minute moves
        m = HEAP[i][1]
        lo = (prev + 1) if prev is not None else 0
        for n, h in enumerate(range(lo, m + 1)):
            out.append(MAIN.lit(h, takes[k] + 0.06 * n, **WET))
        prev = m
    parent = {}
    seen = {0}
    for h, _, new, _ in HEAP:
        for v in new:
            parent[v] = h
    for h in done:
        if h in parent:
            out.append(MAIN.bridge(parent[h], h))
    for h in done:
        out.append(MAIN.cell(h, LIME, G))
    for k, i in enumerate(steps):
        h = HEAP[i][0]
        if h in parent:
            out.append(g("fade", takes[k] + 0.1, MAIN.bridge(parent[h], h)))
        out.append(MAIN.lit(h, takes[k] + 0.1))
    # rings: on the edge from joining until taken
    ring_on = {h: 0.2 for h in start_edge}
    for k, i in enumerate(steps):
        for v in HEAP[i][2]:
            ring_on[v] = joins[k]
    taken = {HEAP[i][0]: takes[k] for k, i in enumerate(steps)}
    for h, t in ring_on.items():
        r = g("pop", t, MAIN.ring(h, LW, 2.5))
        out.append(g("out", taken[h] + 0.1, r) if h in taken else r)
    cells = [HEAP[i][0] for i in steps]
    # the side column: the minute, and the heap, lowest first
    out.append(side_box(10, 66))
    out.append(txt(SC, 28, "minute", 13, MUT, cls="fade", d=0.3))
    mins, mt = [str(minute0) if minute0 is not None else ""], [0.2]
    for k, i in enumerate(steps):
        if str(HEAP[i][1]) != mins[-1]:
            mins.append(str(HEAP[i][1]))
            mt.append(takes[k] + 0.35)
    out.append(swap_text(SC, 65, mins, mt, fs=34, fill=LIME, final_fill=LIME, code=True))
    out.append(side_box(84, 139))
    out.append(txt(SC, 103, "edge, lowest first", 13, MUT, cls="fade", d=0.3))
    states, cur = [(0.2, list(start_edge), [])], list(start_edge)
    for k, i in enumerate(steps):
        h, _, new, after = HEAP[i]
        cur = [v for v in cur if v != h]
        if joins[k] is None:
            states.append((takes[k] + 0.35, list(cur), []))
        else:
            if joins[k] - takes[k] > 1.0:
                states.append((takes[k] + 0.35, list(cur), []))
            cur = sorted(cur + new)
            states.append((joins[k], list(cur), new))
        assert cur == after
    for n, (t, vals, new) in enumerate(states):
        body = "".join(chip(v, j, LIME if j == 0 else LW) for j, v in enumerate(vals))
        t_out = states[n + 1][0] - 0.25 if n + 1 < len(states) else None
        if body:
            out.append(flash(body, t, t_out))
    out.append(status_panel(236, [""] + texts, [0.1] + text_t, fs=16))
    return out


C = card("Take the lowest, and note")
tk = [at(C, "take zero"), at(C, "take two"), at(C, "take five"), at(C, "so take it now", 1)]
jn = [at(C, "two and five join"), at(C, "eight and fifteen join"), at(C, "four joins"), at(C, "twelve and thirteen join")]
t_free, t_stay = at(C, "four is lower"), at(C, "the minute stays")
figs["WalkStart"] = "\n".join(heap_walk(0, [0, 1, 2, 3], tk, jn,
    ["take 0: minute 0", "2 and 5 join", "take 2: minute 2", "8 and 15 join", "take 5: minute 5", "4 joins", "4 is under the water", "take 4: free", "12 and 13 join", "still minute 5"],
    [tk[0], jn[0], tk[1], jn[1], tk[2], jn[2], t_free, tk[3], jn[3], t_stay], [0], None))

C = card("After minute ten")
tk = [at(C, "take eight"), at(C, "take ten"), at(C, "take seven"), at(C, "take six"), at(C, "take three")]
jn = [at(C, "ten and eleven join"), at(C, "seven joins"), at(C, "and six joins", 1), at(C, "and three and nine", 1), None]
t_cov, t_stop, t_ans, t_nine = at(C, "and it is already"), at(C, "that is the far"), at(C, "the answer is ten"), at(C, "with nine cells")
wf = heap_walk(4, [4, 5, 6, 7, 8], tk, jn,
    ["take 8: minute 8", "10 and 11 join", "take 10: minute 10", "7 joins, already covered", "take 7: free", "take 6: free", "take 3: the far corner", "answer: 10", "9 cells, each taken once"],
    [tk[0], jn[0], tk[1], jn[1], tk[2], tk[3], tk[4], t_ans, t_nine], HEAP[3][3], 5)
wf.append(g("pop", t_stop, MAIN.ring(3, LW, 4)))
figs["WalkFinish"] = "\n".join(wf)

# ============================================================ Card 17: the heap code
C = card("Pop the lowest")
body, lines = source_lines("swim")
t_st, t_pop, t_max, t_far, t_push, t_seen = at(C, "the heap starts"), at(C, "pop the lowest cell"), at(C, "the minute is"), at(C, "at the far corner"), at(C, "otherwise push"), at(C, "the seen set")
hl = [line_of(body, "edge, seen"), line_of(body, "heappop"), line_of(body, "minute = max"), line_of(body, "return minute"), line_of(body, "heappush"), line_of(body, "not in seen"), line_of(body, "seen.add")]
figs["CodeHeap"] = code_window(lines, y0=6, h=286, lh=17.7, hl=hl, hl_d=[t_st, t_pop, t_max, t_far, t_push, t_seen, t_seen])

# ============================================================ Card 18: pools join
C = card("Or let the pools")
t_each, t6, t7, t9, t10, t_both, t_uf = (at(C, "each minute one"), at(C, "at minute six"), at(C, "then seven"), at(C, "and nine"), at(C, "at minute ten"), at(C, "now both corners"), at(C, "this is union"))
JOIN = join_trace(GRID, 10)
lv = dict(zip(range(6), spread(t_each, max(t6 - 0.7, t_each + 2.2), 6))) | {6: t6 + 0.5, 7: t7, 8: (t7 + t9) / 2, 9: t9, 10: t10 + 0.4}
assert [lv[k] for k in range(11)] == sorted(lv.values())
pj = [MAIN.dry()]
for h in range(11):
    t = lv[h]
    links = [v for v, _ in near(GRID, AT[h]) if v < h]
    home = next(p for p in JOIN[h] if h in p)
    fill = LIME if 0 in home else LW if 3 in home else MUT
    if h in (4,):                            # four waits alone for one minute, until five joins it to the start
        fill = MUT
    for v in links:
        pj.append(g("fade", t + 0.2, MAIN.bridge(v, h, fill)))
    pj.append(MAIN.lit(h, t, fill))
    if h == 5:
        pj.append(MAIN.lit(4, t + 0.2))
assert JOIN[4] == [[0, 2], [1], [3], [4]] and JOIN[5][0] == [0, 2, 4, 5]
for a, b in ((7, 6), (6, 3), (9, 6)):        # the corner's pool turns lime when ten joins it
    pj.append(g("fade", t10 + 1.0, MAIN.bridge(a, b)))
for h, t in ((7, 0.9), (6, 1.0), (9, 1.1), (3, 1.1)):
    pj.append(MAIN.lit(h, t10 + t))
pj.append(g("fade", t10 + 0.9, MAIN.bridge(10, 7)))
pj += [g("pop", t_both, MAIN.ring(0, LW)), g("pop", t_both, MAIN.ring(3, LW))]
pj.append(gauge(lv))
SHOWN = [0, 3, 5, 6, 7, 9, 10]     # the others pass too quickly to read
pj.append(stat(26, "minute", [str(k) for k in SHOWN], [lv[k] for k in SHOWN], fs=36))
pj.append(stat(96, "pools", [str(len(JOIN[k])) for k in SHOWN], [lv[k] + (0.5 if k == 10 else 0) for k in SHOWN], fs=30))
pj.append(status_panel(236, ["", "one cell a minute", "6 joins 3", "7 joins them", "9 joins too", "10 joins both pools", "both corners, one pool", "union-find"],
                       [0.2, t_each, lv[6], lv[7], lv[9], lv[10], t_both, t_uf + 0.3], fs=16))
figs["PoolsJoin"] = "\n".join(pj)

# ============================================================ Card 19: the cost
C = card("Millions of visits")
t_w, t_ev, t_ha, t_he, t_25, t_push, t_but = (at(C, "take the worst"), at(C, "searching every minute"), at(C, "halving makes"), at(C, "the heap takes"), at(C, "so two thousand"), at(C, "each push"), at(C, "but no cell"))
F1, F2 = 328, 300
cs = [bold(16, 24, "worst 50 × 50 grid, cells visited", 14, LW, anchor="start", cls="fade", d=t_w),
      txt(16, 48, "search every minute", 13, MUT, anchor="start", cls="fade", d=t_ev),
      f'<rect class="grow" style="--d:{t_ev:.2f}s" x="16" y="55" width="{F1}" height="24" rx="4" fill="{CORAL}"/>',
      bold(28, 72, f"{EVERY:,}", 15, INK, anchor="start", cls="fade", d=t_ev + 0.7, code=True),
      txt(16, 98, "halve the minutes", 13, MUT, anchor="start", cls="fade", d=t_ha),
      f'<rect class="grow" style="--d:{t_ha:.2f}s" x="16" y="105" width="{F1 * HALF / EVERY:.2f}" height="24" fill="{LW}"/>',
      bold(28, 122, f"{HALF:,}", 15, LW, anchor="start", cls="fade", d=t_ha + 0.4, code=True)]
t_zoom = t_he - 0.5
cs += [g("fade", t_zoom, f'<path d="M16 131 L16 146 M{16 + F1 * HALF / EVERY:.1f} 131 L344 146" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 3" fill="none"/>'
         f'<rect x="8" y="146" width="344" height="108" rx="12" fill="{P}"/>' + txt(340, 165, "zoomed in", 13, MUT, anchor="end")),
       txt(20, 165, "halve the minutes", 13, MUT, anchor="start", cls="fade", d=t_zoom),
       f'<rect class="grow" style="--d:{t_zoom + 0.1:.2f}s" x="20" y="171" width="{F2}" height="22" rx="4" fill="{LW}"/>',
       bold(32, 187, f"{HALF:,}", 15, G, anchor="start", cls="fade", d=t_zoom + 0.6, code=True),
       txt(20, 213, "one pool, one heap", 13, MUT, anchor="start", cls="fade", d=t_he),
       f'<rect class="grow" style="--d:{t_he + 0.3:.2f}s" x="20" y="220" width="{F2 * ONCE / HALF:.2f}" height="22" rx="3" fill="{LIME}"/>',
       bold(20 + F2 * ONCE / HALF + 10, 236, f"{ONCE:,}", 15, LIME, anchor="start", cls="fade", d=t_25, code=True),
       swap_text(180, 280, ["", "plus a few heap steps for each", "each cell taken only once"], [0.2, t_push, t_but], fs=15, final_fill=LIME)]
figs["Cost"] = "\n".join(cs)

# ============================================================ Card 20: the right and down trap
C = card("Looking only right")
t_any, t_small, t_five, t_16, t_up, t_10, t_all = (at(C, "on any grid"), at(C, "so small tests"), at(C, "here is a five"), at(C, "gives sixteen", 1), at(C, "but one step"), at(C, "at minute ten"), at(C, "always look"))
t_rd = at(C, "right and down gives", nth=2)
tg = Geo(10, 10, 38, 43.5, 15, TRAP)
RD, REAL = [1, 14, 16, 8, 2, 10, 6, 9, 3], [1, 4, 7, 0, 5, 8, 2, 10, 6, 9, 3]
for path in (RD, REAL):
    assert all(abs(tg.at[a][0] - tg.at[b][0]) + abs(tg.at[a][1] - tg.at[b][1]) == 1 for a, b in zip(path, path[1:]))
assert max(RD) == 16 and max(REAL) == 10 and tg.at[8][0] == tg.at[5][0] - 1
rt = [tg.dry()]
t_red = spread(t_five + 0.6, t_16 - 0.3, 9)
assert t_red[0] < t_rd < t_red[-1]
for k, (h, t) in enumerate(zip(RD, t_red)):
    if k:
        rt.append(flash(tg.bridge(RD[k - 1], h, CORAL), t, t_up))
    rt.append(flash(tg.cell(h, CORAL, INK), t, t_up))
t_real = spread(t_up + 0.2, t_10 + 0.6, 11)
rt.append(tg.route(REAL, t_real))
i8 = REAL.index(8)
(ax, ay), (bx, by) = tg.mid(5), tg.mid(8)
rt.append(g("pop", t_real[i8] + 0.1, tg.ring(5, LW) + tg.ring(8, LW)))
rt.append(g("pop", t_real[i8] + 0.2, f'<circle cx="{ax + 15}" cy="{(ay + by) / 2}" r="10" fill="{LW}"/>' + tri(ax + 15, (ay + by) / 2 + 1, "up", G, 6)))
rt.append(side_box(10, 100))
rt.append(txt(SC, 34, "right and down", 13, MUT, cls="fade", d=0.3))
rt.append(bold(SC, 82, "16", 38, CORAL, cls="pop", d=t_16, code=True))
rt.append(side_box(118, 100))
rt.append(txt(SC, 142, "all four sides", 13, MUT, cls="fade", d=0.3))
rt.append(bold(SC, 190, "10", 38, LIME, cls="pop", d=t_10 + 0.4, code=True))
rt.append(status_panel(236, ["", "up to 4 × 4: always correct", "small tests all pass", "5 × 5: 16 is wrong", "5 up to 8 opens a way", "look at all four sides"], [0.2, t_any, t_small, t_16, t_up, t_all], fs=16))
figs["RightDownTrap"] = "\n".join(rt)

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
