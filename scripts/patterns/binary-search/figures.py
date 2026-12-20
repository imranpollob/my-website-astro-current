"""Generate the binary-search short's figures (inner SVG only, no braces).

    python3 -I scripts/patterns/binary-search/figures.py src/components/shorts/figures/binary-search

The walks come from the tested traces in binary_search.py. Their timings come from the narration's
word timings (public/shorts/binary-search/audio/manifest.json) when it exists.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from binary_search import trace_search, trace_first, trace_rotated, binary_search, first_at_least, search_rotated  # noqa: E402

OUT = sys.argv[1]
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

NUMS = [4, 9, 13, 17, 22, 28, 35, 41, 47, 53, 60]
T = 35
DUPS = [2, 5, 7, 7, 7, 10, 12, 15, 19]
TD = 7
ROT = [40, 46, 51, 3, 8, 14, 19, 25, 33]
TR = 51
assert binary_search(NUMS, T) == 6 and first_at_least(DUPS, TD) == 2 and search_rotated(ROT, TR) == 2

# ---------- narration timings ----------
_man_path = os.path.join(ROOT, "public", "shorts", "binary-search", "audio", "manifest.json")
MAN = json.load(open(_man_path)) if os.path.exists(_man_path) else None
missing = []

def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())

def at(card, phrase, occ=1, default=1.0, end=False):
    """Start (or end) time of a phrase in a card's narration. Card 1 is the cover."""
    if not MAN:
        missing.append(phrase)
        return default
    c = MAN["cards"][card - 1]
    toks = [_norm(w) for w in c["text"].split()]
    assert len(toks) == len(c["words"]), (card, len(toks), len(c["words"]))
    p = [_norm(w) for w in phrase.split()]
    hits = [i for i in range(len(toks)) if toks[i:i + len(p)] == p]
    assert len(hits) >= occ, (card, phrase, hits)
    i = hits[occ - 1]
    return c["words"][i + len(p) - 1][1] if end else c["words"][i][0]

# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

def cell(x, y, w, h, v, state="on", fs=14):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')

class Row:
    """A row of cells with a fixed pitch."""
    def __init__(self, vals, y, pitch, w, h=40, fs=14):
        self.vals, self.y, self.pitch, self.w, self.h, self.fs = vals, y, pitch, w, h, fs
        slots = len(vals)
        self.x0 = (360 - ((slots - 1) * pitch + w)) / 2

    def x(self, i):
        return self.x0 + i * self.pitch

    def cx(self, i):
        return self.x(i) + self.w / 2

    def cells(self, states=None, idx=None):
        idx = range(len(self.vals)) if idx is None else idx
        states = states or {}
        return "".join(cell(self.x(i), self.y, self.w, self.h, self.vals[i], states.get(i, "on"), self.fs) for i in idx)

    def dim(self, idx, d):
        """Cover cells idx with their 'off' look from time d."""
        return g("fade", d, self.cells({i: "off" for i in idx}, idx)) if idx else ""

    def hit(self, i, d, cls="pop"):
        return g(cls, d, cell(self.x(i), self.y, self.w, self.h, self.vals[i], "hit", self.fs))

def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def walk(inner, hops):
    """Wrap inner (drawn at its final place) so it starts away and steps in.
    hops: (delay, dx) in time order; dx is the offset before that hop."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out

def hops_for(positions, times, pitch):
    """positions p0..pk, times t1..tk for each move -> hops for walk()."""
    return [(t, (a - b) * pitch) for (a, b), t in zip(zip(positions, positions[1:]), times) if a != b]

def dropped(ranges):
    """Cells that leave the closed range between consecutive steps: ranges are (low, high) per look."""
    return [sorted(set(range(a, b + 1)) - set(range(c, d + 1))) for (a, b), (c, d) in zip(ranges, ranges[1:])]

def swap_text(x, y, values, times, fs=16, fill=LW, final_fill=None, weight="600", code=True):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    cls = "fade code" if code else "fade"
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else (fill[k] if isinstance(fill, list) else fill)
        el = f'<text class="{cls}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)

def mid_ptr(x, y_top):
    """Pointer above a row, pointing down; y_top is the row's top."""
    return (f'<text x="{x:g}" y="{y_top - 18}" text-anchor="middle" font-size="13" font-weight="600" fill="{LIME}">mid</text>'
            f'<path d="M{x:g} {y_top - 3} l-7 -10 h14 z" fill="{LIME}"/>')

def low_ptr(x, y_bot, label="low", color=LW, line=0):
    """Pointer below a row, pointing up. line 0 or 1 staggers the label so low and high never collide."""
    return (f'<path d="M{x:g} {y_bot + 4} l-7 10 h14 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y_bot + 29 + 16 * line}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')

def panel_box(d, y=196, h=62, x=40, w=280):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

# Code shown on cards must match binary_search.py line for line.
SRC = open(os.path.join(HERE, "binary_search.py")).read().split("\n")
K, W = LIME, LW
KW = ("def ", "while ", "if ", "else", "return ", "for ", "in ")

def code_lines(func, start=None, stop=None):
    """Take a function's lines from the tested file, colour the leading keyword, and check them."""
    i0 = SRC.index(next(l for l in SRC if l.startswith(f"def {func}(")))
    body = [SRC[i0]]
    for l in SRC[i0 + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    body = body[start:stop]
    base = min(len(l) - len(l.lstrip()) for l in body if l.strip())
    out = []
    for l in body:
        ind = (len(l) - len(l.lstrip()) - base) // 4
        s = l.strip()
        kw = next((k for k in KW if s.startswith(k)), None)
        parts = [(kw, K), (s[len(kw):], W)] if kw else [(s, W)]
        out.append((ind, parts))
        assert "".join(t for t, _ in parts) == s
    return out, body

figs = {}

# ---------- main row geometry ----------
P1, W1 = 31, 28                       # pitch and cell width for the 11-number row
RY = 100                              # row top on the walk cards
R = Row(NUMS, RY, P1, W1)

# ---------- Cover ----------
cv = Row(NUMS, 112, P1, W1)
figs["Cover"] = "\n".join([
    txt(180, 52, "sorted list, target 35", 14, MUT),
    cv.cells({i: "off" for i in list(range(0, 6)) + list(range(8, 11))} | {6: "hit"}),
    mid_ptr(cv.cx(6), cv.y),
    low_ptr(cv.cx(6), cv.y + cv.h, "low", LW, 0),
    low_ptr(cv.cx(7), cv.y + cv.h, "high", LW, 1),
    caption("Look at the middle. Drop half.", 0.1, y=262),
])

# ---------- The question ----------
q = Row(NUMS, 70, P1, W1)
figs["TheQuestion"] = "\n".join([
    txt(180, 46, "sorted, smallest to largest", 13, MUT, cls="fade", d=0.2),
    g("up", 0.3, q.cells()),
    f'<path class="draw" style="--d:.8s" pathLength="1" d="M30 128 H330 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>',
    g("pop", 1.2, f'<rect x="90" y="158" width="180" height="56" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
      f'<text x="180" y="194" text-anchor="middle" class="code" font-size="22" font-weight="600" fill="{LW}">where is <tspan fill="{LIME}">35</tspan>?</text>'),
    caption("Eleven numbers, one target.", 1.8, y=262),
])

# ---------- The obvious way: scan from the left ----------
s = Row(NUMS, 70, P1, W1)
t_scan = at(3, "Start at the left", default=2.6)
dt = 0.32
sc = [txt(180, 46, "look at each number in turn", 13, MUT, cls="fade", d=0.2), s.cells()]
for i in range(7):
    d = t_scan + i * dt
    if NUMS[i] == T:
        sc.append(s.hit(i, d))
        sc.append(txt(s.cx(i), 136, "✓", 16, LIME, extra=' font-weight="600"', cls="pop", d=d))
    else:
        sc.append(s.dim([i], d))
        sc.append(txt(s.cx(i), 136, "✗", 15, CORAL, extra=' font-weight="600"', cls="pop", d=d))
t_seven = at(3, "so that takes seven looks", default=t_scan + 2.6)
t_hund = at(3, "In a hundred thousand", default=t_seven + 2.0)
sc += [
    txt(180, 182, "7 looks to find 35", 16, LW, extra=' font-weight="600"', cls="fade", d=t_seven),
    txt(180, 216, "100,000 numbers:", 14, MUT, cls="fade", d=t_hund),
    txt(180, 240, "up to 100,000 looks", 16, CORAL, extra=' font-weight="600"', cls="fade", d=t_hund + 0.3),
]
figs["ScanEach"] = "\n".join(sc)

# ---------- Think first: one look tells you about all the others ----------
k = 5
c4 = Row(NUMS, 96, P1, W1)
t_left = at(4, "every number to the left", default=2.6)
t_right = at(4, "Every number to the right", default=4.6)
t_all = at(4, "So one look", default=6.4)
left_end, right_start = c4.x(0), c4.x(k) - 3
figs["SortedClue"] = "\n".join([
    c4.cells(),
    g("pop", 0.6, cell(c4.x(k), c4.y, W1, 40, NUMS[k], "hit")),
    txt(c4.cx(k), 82, "one look", 13, LIME, extra=' font-weight="600"', cls="fade", d=0.8),
    g("fade", t_left, f'<path d="M{c4.x(0):g} 146 H{c4.x(k) - 4:g}" stroke="{MUT}" stroke-width="2"/>'
      + txt((c4.x(0) + c4.x(k) - 4) / 2, 170, "all smaller", 14, LW, extra=' font-weight="600"')
      + txt((c4.x(0) + c4.x(k) - 4) / 2, 190, "than 28", 13, MUT)),
    g("fade", t_right, f'<path d="M{c4.x(k + 1):g} 146 H{c4.x(10) + W1:g}" stroke="{MUT}" stroke-width="2"/>'
      + txt((c4.x(k + 1) + c4.x(10) + W1) / 2, 170, "all bigger", 14, LW, extra=' font-weight="600"')
      + txt((c4.x(k + 1) + c4.x(10) + W1) / 2, 190, "than 28", 13, MUT)),
    caption("One look rules on every number.", t_all, y=262),
])

# ---------- The idea: low, high, then the middle ----------
t_low = at(5, "low and high", default=2.4)
t_mid = at(5, "The middle sits", default=3.8)
t_28 = at(5, "twenty eight", default=5.6)
t_want = at(5, "but we want", default=6.4)
figs["LookMiddle"] = "\n".join([
    txt(180, 30, "target 35", 14, MUT, extra=' font-weight="600"'),
    R.cells(),
    g("pop", t_low, low_ptr(R.cx(0), RY + 40, "low", LW, 0)),
    g("pop", t_low + 0.3, low_ptr(R.cx(10), RY + 40, "high", LW, 1)),
    g("drop", t_mid, mid_ptr(R.cx(5), RY)),
    g("pop", t_mid + 0.1, cell(R.x(5), RY, W1, 40, NUMS[5], "hit")),
    panel_box(t_28 - 0.2),
    g("fade", t_28, txt(180, 226, "28 vs 35", 20, LW, extra=' font-weight="600" class="code"')),
    txt(180, 248, "too small", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t_want),
    caption("Low, middle, high.", t_want + 0.8, y=284),
])

# ---------- Too small: the left half and the middle are out ----------
t_drop = at(7, "So drop the middle", default=5.0)
t_lowm = at(7, "Low moves", default=7.0)
figs["TooSmall"] = "\n".join([
    txt(180, 30, "28 < 35", 18, LW, extra=' font-weight="600" class="code"'),
    R.cells({5: "hit"}),
    g("out", t_lowm, mid_ptr(R.cx(5), RY)),
    g("fade", 1.0, f'<path d="M{R.x(0):g} 64 H{R.x(5) + W1:g}" stroke="{CORAL}" stroke-width="2"/>'
      + txt((R.x(0) + R.x(5) + W1) / 2, 56, "all smaller than 35", 13, CORAL, extra=' font-weight="600"')),
    R.dim(range(0, 6), t_drop),
    walk(low_ptr(R.cx(6), RY + 40, "low", LW, 0), [(t_lowm, -6 * P1)]),
    low_ptr(R.cx(10), RY + 40, "high", LW, 1),
    txt(180, 222, "6 numbers gone in one look", 15, LW, extra=' font-weight="600"', cls="fade", d=t_lowm + 0.5),
    caption("Low moves past the middle.", t_lowm + 1.0, y=262),
])

# ---------- Too big: the right part is out ----------
t_new = at(8, "The new middle", default=2.6)
t_47 = at(8, "forty seven", default=3.4)
t_out = at(8, "are out", default=6.0)
t_highm = at(8, "High moves", default=7.0)
figs["TooBig"] = "\n".join([
    R.cells({i: "off" for i in range(6)}),
    low_ptr(R.cx(6), RY + 40, "low", LW, 0),
    txt(180, 30, "5 left", 14, MUT, extra=' font-weight="600"', cls="fade", d=0.4),
    g("fade", t_new, g("out", t_highm, mid_ptr(R.cx(8), RY))),
    g("pop", t_new, cell(R.x(8), RY, W1, 40, NUMS[8], "bad")),
    g("fade", t_47, f'<rect x="120" y="14" width="120" height="28" rx="8" fill="{G}"/>'
      + txt(180, 34, "47 > 35", 18, CORAL, extra=' font-weight="600" class="code"')),
    R.dim(range(8, 11), t_out),
    walk(low_ptr(R.cx(7), RY + 40, "high", LW, 1), [(t_highm, 3 * P1)]),
    txt(180, 222, "only 35 and 41 are left", 15, LW, extra=' font-weight="600"', cls="fade", d=t_highm + 0.5),
    caption("High moves before the middle.", t_highm + 1.0, y=262),
])

# ---------- The walk: the whole search ----------
steps = trace_search(NUMS, T)            # [(0,5,10), (6,8,10), (6,6,7)]
assert steps == [(0, 5, 10), (6, 8, 10), (6, 6, 7)]
t_look = [at(9, "Look at the middle", default=2.2), at(9, "Forty seven is", default=6.4), at(9, "Now the middle is", default=9.6)]
t_verd = [at(9, "too small", occ=1, default=4.8), at(9, "too big", occ=1, default=7.4), at(9, "Found", default=11.2)]
t_go = [at(9, "the left half goes", default=5.4), at(9, "the right part goes", default=8.0)]
tw = []
tw.append(txt(180, 30, "target 35", 14, MUT, extra=' font-weight="600"'))
tw.append(R.cells())
tdrop = dropped([(lo, hi) for lo, _, hi in steps])
assert tdrop == [[0, 1, 2, 3, 4, 5], [8, 9, 10]]
tw.append(R.dim(tdrop[0], t_go[0]))
tw.append(R.dim(tdrop[1], t_go[1]))
tw.append(R.hit(6, t_verd[2]))
# mid: 5 -> 8 -> 6, visible from the first look
mids = [s_[1] for s_ in steps]
tw.append(g("fade", t_look[0], walk(mid_ptr(R.cx(mids[-1]), RY), hops_for(mids, t_look[1:], P1))))
# low: 0 -> 6 after look 1; high: 10 -> 7 after look 2
tw.append(walk(low_ptr(R.cx(6), RY + 40, "low", LW, 0), [(t_go[0] + 0.2, -6 * P1)]))
tw.append(walk(low_ptr(R.cx(7), RY + 40, "high", LW, 1), [(t_go[1] + 0.2, 3 * P1)]))
tw.append(panel_box(t_look[0] - 0.2, y=200, h=64))
cmp_ = ["middle is 28", "28 < 35", "47 > 35", "35 = 35"]
t_cmp = [t_look[0], at(9, "Twenty eight is", default=4.4), t_look[1], t_look[2]]
tw.append(swap_text(180, 228, cmp_, t_cmp, fs=20, final_fill=LIME))
verd = ["too small: drop left", "too big: drop right", "found it ✓"]
vtimes = t_verd
for k_, v in enumerate(verd):
    last = k_ == len(verd) - 1
    el = f'<text class="fade" style="--d:{vtimes[k_]:.2f}s" x="180" y="252" text-anchor="middle" font-size="14" font-weight="600" fill="{LIME if last else CORAL}">{esc(v)}</text>'
    tw.append(el if last else g("out", t_look[k_ + 1] - 0.05, el))
tw.append(txt(312, 30, "look", 13, MUT, anchor="end", cls="fade", d=t_look[0]))
tw.append(swap_text(326, 30, ["1", "2", "3"], t_look, fs=14, fill=MUT))
tw.append(caption("Three looks instead of seven.", t_verd[2] + 0.6, y=288))
figs["Trace"] = "\n".join(tw)

# ---------- The cost: halving ----------
t_eleven = at(10, "Eleven became", default=4.0)
t_five = at(10, "five, then two", default=4.8)
t_two = at(10, "then two", default=5.4)
t_100k = at(10, "For a hundred thousand", default=6.2)
t_17 = at(10, "at most seventeen", default=7.6)
U = 26  # px per number in the halving bars
cb = [txt(16, 26, "numbers still in play", 13, MUT, anchor="start", cls="fade", d=0.2)]
for k_, (n, d) in enumerate([(11, t_eleven), (5, t_five), (2, t_two)]):
    y = 36 + k_ * 32
    cb.append(f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y}" width="{n * U}" height="22" rx="5" fill="{LW if k_ == 0 else LIME}"/>')
    cb.append(txt(16 + n * U + 8, y + 16, str(n), 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=d + 0.2))
cb += [
    txt(16, 150, "looks for 100,000 numbers", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=t_100k),
    txt(16, 178, "one by one", 13, MUT, anchor="start", cls="fade", d=t_100k + 0.2),
    f'<rect class="grow" style="--d:{t_100k + 0.3:.2f}s" x="16" y="186" width="328" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 228, "up to 100,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=t_100k + 0.9),
    txt(16, 238, "binary search", 13, MUT, anchor="start", cls="fade", d=t_17),
    f'<rect class="grow" style="--d:{t_17 + 0.1:.2f}s" x="16" y="246" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 262, "at most 17", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_17 + 0.3),
]
figs["Cost"] = "\n".join(cb)

# ---------- Code: binary_search ----------
lines, body = code_lines("binary_search")
assert len(lines) == 11
figs["CodeSearch"] = code_window(lines, y0=12, hl=(7, 9))

# ---------- Second shape: first at or after ----------
P2, W2 = 34, 30
D = Row(DUPS + ["end"], 100, P2, W2)      # slot 9 is "one past the end"
fsteps, (flo, fhi) = trace_first(DUPS, TD)
assert fsteps == [(0, 4, 9), (0, 2, 4), (0, 1, 2)] and flo == fhi == 2
c12 = 12
f_look = [at(c12, "Seven, then", default=12.0), at(c12, "seven again", default=13.0), at(c12, "Five is smaller", default=14.0)]
f_move = [f_look[0] + 0.45, f_look[1] + 0.45, at(c12, "low moves past", default=15.0)]
f_meet = at(c12, "Low and high meet", default=16.5)
f_rule = at(c12, "If the middle is", default=6.0)
fs_ = []
fs_.append(txt(180, 30, "first number at or after 7", 14, MUT, extra=' font-weight="600"'))
fs_.append(D.cells(idx=range(9)))
fs_.append(f'<rect x="{D.x(9):g}" y="100" width="{W2}" height="40" rx="5" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 3"/>'
           + txt(D.cx(9), 124, "end", 12, MUT))
# ruled-out cells: after look 0 cells 5..8, after look 1 cells 3..4, after look 2 cells 0..1
fs_.append(D.dim(range(5, 9), f_move[0]))
fs_.append(D.dim(range(3, 5), f_move[1]))
fs_.append(D.dim(range(0, 2), f_move[2]))
fs_.append(D.hit(2, f_meet))
fmids = [s_[1] for s_ in fsteps]
fs_.append(g("fade", f_look[0], g("out", f_meet, walk(mid_ptr(D.cx(fmids[-1]), 100), hops_for(fmids, f_look[1:], P2)))))
# low 0 -> 2 at the last move; high 9 -> 4 -> 2
fs_.append(walk(low_ptr(D.cx(2), 140, "low", LW, 0), [(f_move[2], -2 * P2)]))
fhighs = [9, 4, 2]
fs_.append(walk(low_ptr(D.cx(2), 140, "high", LW, 1), hops_for(fhighs, f_move[:2], P2)))
fs_.append(panel_box(f_rule - 0.2, y=206, h=56))
fs_.append(swap_text(180, 230, ["middle ≥ 7: high moves onto it", "7 ≥ 7: high moves onto it", "7 ≥ 7: high moves onto it", "5 < 7: low moves past it", "first 7 is at index 2"],
                     [f_rule, f_look[0], f_look[1], f_look[2], f_meet], fs=14, fill=[LW, LW, LW, LW], final_fill=LIME, code=False))
fs_.append(caption("Low and high meet at the answer.", f_meet + 0.6, y=288))
figs["FirstAtLeast"] = "\n".join(fs_)

# ---------- Code: first_at_least ----------
lines, body = code_lines("first_at_least")
assert len(lines) == 9
figs["CodeFirst"] = code_window(lines, y0=14, hl=(1, 7)) + "\n" + caption("Python's bisect_left gives the same answer.", 2.2, y=272, color=MUT)

# ---------- Third shape: a turned list ----------
SORTED = sorted(ROT)
c14 = 14
t_cut = at(c14, "cut it", default=4.0)
t_swap = at(c14, "swap the two pieces", default=4.8)
t_split = at(c14, "But split it", default=7.0)
t_sorted = at(c14, "one half is still sorted", default=8.2)
t_rule = at(c14, "If the low number", default=9.6)
t_right = at(c14, "Otherwise it is the right", default=12.0)
A = Row(SORTED, 30, P2, W2, h=34)
B = Row(ROT, 112, P2, W2, h=34)
cut = 6  # the sorted list is cut before 40
rt = [
    txt(16, 22, "sorted", 13, MUT, anchor="start"),
    A.cells(),
    g("fade", t_cut, f'<path d="M{A.x(cut) - 2:g} 24 V70" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="4 3"/>'),
    txt(16, 104, "turned", 13, MUT, anchor="start", cls="fade", d=t_swap),
    # pieces slide into the turned row: 40 46 51 move left, 3..33 move right
    g("fade", t_swap, f'<g class="move" style="--d:{t_swap:.2f}s;--dx:{6 * P2}px;--dy:-82px">{B.cells(idx=range(0, 3))}</g>'
      f'<g class="move" style="--d:{t_swap:.2f}s;--dx:{-3 * P2}px;--dy:-82px">{B.cells(idx=range(3, 9))}</g>'),
    g("fade", t_split, mid_ptr(B.cx(4), 112)),
    g("fade", t_sorted, f'<path d="M{B.x(4):g} 156 H{B.x(8) + W2:g}" stroke="{LIME}" stroke-width="3"/>'
      + txt((B.x(4) + B.x(8) + W2) / 2, 176, "in order ✓", 14, LIME, extra=' font-weight="600"')),
    g("fade", t_sorted + 0.4, f'<path d="M{B.x(0):g} 156 H{B.x(4) - 4:g}" stroke="{CORAL}" stroke-width="3"/>'
      + txt((B.x(0) + B.x(4) - 4) / 2, 176, "has the cut ✗", 14, CORAL, extra=' font-weight="600"')),
    panel_box(t_rule - 0.2, y=196, h=62),
    txt(180, 222, "low 40 > middle 8", 16, LW, extra=' font-weight="600"', cls="fade", d=t_rule),
    txt(180, 246, "so the right half is sorted", 14, LIME, extra=' font-weight="600"', cls="fade", d=t_right),
    caption("One side of the middle is in order.", t_right + 1.0, y=284),
]
figs["Rotated"] = "\n".join(rt)

# ---------- Rotated walk ----------
c15 = 15
rsteps = trace_rotated(ROT, TR)
assert rsteps == [(0, 4, 8, "right"), (0, 1, 3, "left"), (2, 2, 3, None)]
RW = Row(ROT, 104, P2, W2)
r_look = [at(c15, "the middle is eight", default=2.6), at(c15, "Now the left half", default=8.0), at(c15, "The middle is fifty one", default=14.0)]
r_half = [at(c15, "The right half", default=3.6), r_look[1]]
r_not = [at(c15, "is not in it", default=6.0), at(c15, "not there either", default=10.6)]
r_drop = [at(c15, "Drop it", occ=1, default=7.2), at(c15, "Drop it", occ=2, default=12.0)]
r_found = at(c15, "Found", default=15.4)
rw = [txt(16, 26, "target 51", 14, MUT, extra=' font-weight="600"', anchor="start"), RW.cells()]
rdrop = dropped([(lo, hi) for lo, _, hi, _ in rsteps])
assert rdrop == [[4, 5, 6, 7, 8], [0, 1]]
rw.append(RW.dim(rdrop[0], r_drop[0]))
rw.append(RW.dim(rdrop[1], r_drop[1]))
rw.append(RW.hit(2, r_found))
rmids = [s_[1] for s_ in rsteps]
rw.append(g("fade", r_look[0], walk(mid_ptr(RW.cx(rmids[-1]), 104), hops_for(rmids, r_look[1:], P2))))
rw.append(walk(low_ptr(RW.cx(2), 144, "low", LW, 0), [(r_drop[1] + 0.2, -2 * P2)]))
rw.append(walk(low_ptr(RW.cx(3), 144, "high", LW, 1), [(r_drop[0] + 0.2, 5 * P2)]))
# sorted-half brackets above the row
def bracket(i, j, label, d_in, d_out):
    x1, x2 = RW.x(i), RW.x(j) + W2
    body = (f'<path d="M{x1:g} 68 V60 H{x2:g} V68" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
            + txt((x1 + x2) / 2, 52, label, 13, LIME, extra=' font-weight="600"'))
    return g("fade", d_in, g("out", d_out, body))
rw.append(bracket(4, 8, "sorted: 8 to 33", r_half[0], r_drop[0] + 0.1))
rw.append(bracket(0, 1, "sorted: 40 to 46", r_half[1] + 0.3, r_drop[1] + 0.1))
rw.append(panel_box(r_look[0] - 0.2, y=210, h=56))
rw.append(swap_text(180, 236, ["middle is 8", "51 not in 8 to 33", "middle is 46", "51 not in 40 to 46", "found it ✓"], [r_look[0], r_not[0], r_look[1], r_not[1], r_found], fs=15, final_fill=LIME, code=False))
for lab, d_in, d_out in [("drop the right half", r_drop[0], r_look[1]), ("drop the left half", r_drop[1], r_found)]:
    rw.append(g("out", d_out - 0.05, txt(180, 256, lab, 13, CORAL, extra=' font-weight="600"', cls="fade", d=d_in)))
rw.append(caption("Three looks, even in a turned list.", r_found + 0.6, y=290))
figs["RotatedWalk"] = "\n".join(rw)

# ---------- Code: rotated (overview: the decision inside the loop) ----------
lines, body = code_lines("search_rotated", 6, 16)
assert body[0].strip() == "if nums[low] <= nums[mid]:" and body[-1].strip() == "high = mid - 1", body
figs["CodeRotated"] = (txt(180, 26, "inside the loop, after the match check", 13, MUT, cls="fade", d=0.1) + "\n"
                       + code_window(lines, y0=36, lh=20, hl=(1, 6)) + "\n"
                       + caption("Keep the sorted half only if it holds the target.", 2.4, y=286, color=MUT))

# ---------- Where it shows up ----------
def panel(y, title, body, d):
    return g("up", d, f'<rect x="8" y="{y}" width="344" height="84" rx="10" fill="{P}"/>'
             f'<text x="22" y="{y + 24}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}')

def mini(vals, y, hit, x0=22, pitch=38, w=32):
    return "".join(cell(x0 + i * pitch, y, w, 32, v, "hit" if i == hit else "on", 14) for i, v in enumerate(vals))

figs["Variants"] = "\n".join([
    panel(6, "Ceiling: first number at or above 8", mini([3, 6, 9, 9, 14], 40, 2)
          + txt(240, 62, "ceiling 9", 14, MUT, anchor="start"), 0.2),
    panel(98, "Next letter: first letter after f", mini(["c", "f", "j", "m", "p"], 132, 2)
          + txt(240, 154, "next is j", 14, MUT, anchor="start"), 0.9),
    panel(190, "Yes or no that flips once: find the flip", mini(["no", "no", "no", "yes", "yes"], 224, 3, pitch=40, w=36)
          + txt(240, 246, "first yes", 14, MUT, anchor="start"), 1.6),
])

# ---------- Spot it ----------
items = ["A sorted list, even in pieces", "A first or last position", "The point where something changes"]
sp = []
for k_, it in enumerate(items):
    y = 14 + k_ * 54
    sp.append(g("up", 0.2 + 0.4 * k_, f'<rect x="8" y="{y}" width="344" height="44" rx="10" fill="{P}"/>'
                f'<text x="32" y="{y + 29}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
                f'<text x="58" y="{y + 28}" font-size="15" fill="{LW}">{esc(it)}</text>'))
sp.append(g("pop", 1.6, f'<rect x="8" y="190" width="344" height="74" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="216" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="244" text-anchor="middle" font-size="16" font-weight="600" fill="{G}">Which half cannot hold the answer?</text>'))
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(no manifest: default timings)" if not MAN else "(timed from the manifest)")
