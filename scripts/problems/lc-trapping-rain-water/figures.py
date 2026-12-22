"""Generate the lc-trapping-rain-water short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-trapping-rain-water/figures.py src/components/shorts/figures/lc-trapping-rain-water
Walk timings come from public/shorts/<slug>/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from solution import (lists_counted, look_count, per_bar, steps, trap, trap_by_layers, trap_lists, trap_look,  # noqa: E402
                      trap_measure_first_bug)

OUT = sys.argv[1]
SLUG = "lc-trapping-rain-water"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

BARS = [2, 0, 4, 1, 3, 6, 0, 5, 1, 3]
N = len(BARS)
INFO = per_bar(BARS)          # (left wall, right wall, level, water) per bar
LWALLS, RWALLS, LEVEL, WET = (list(t) for t in zip(*INFO))
STEPS = steps(BARS)
assert trap(BARS) == trap_lists(BARS) == trap_look(BARS) == trap_by_layers(BARS) == sum(WET) == 13
assert WET == [0, 2, 0, 3, 1, 0, 5, 0, 2, 0]


# ---------- narration timings ----------
_path = os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
if not os.path.exists(_path):
    _path = f"/tmp/claude-1000/problems-{SLUG}/{SLUG}.yaml"
SHORT = yaml.safe_load(open(_path))
TITLES = {}   # title -> card number (the cover is 1)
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


# ---------- helpers (from the two-pointers and monotonic-stack templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=False, code=False):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cl}"' if cl else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(text, d, y=284, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 344, text
    return txt(180, y, text, fs, color, cls="fade", d=d, bold=True)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def show(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk(inner, hops):
    """Nest one move layer per hop. hops: (delay, dx) in time order; inner is drawn at its final place."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out


def fly(inner, d, dx, dy):
    """Fade in while sliding from an offset (dx, dy) to the drawn place."""
    return f'<g class="fade" style="--d:{d:.2f}s"><g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{inner}</g></g>'


def swap_text(x, y, values, times, fs=15, fills=None, anchor="middle"):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        if not v:
            continue
        el = txt(x, y, v, fs, fills[k] if fills else LW, anchor, cls="fade", d=t + (0.2 if k else 0), bold=True, code=True)
        if k < len(values) - 1:
            el = g("out", times[k + 1] - 0.15, el)
        parts.append(el)
    return "\n".join(parts)


def ring(x, y, w, h, color=LIME, sw=3, dash=""):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6:g}" height="{h + 6:g}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"{ds}/>'


def panel(x, y, w, h, d=0.1):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{P}"/>'


KW = {"def", "for", "in", "return", "if", "else", "while", "and", "not"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\b(?:%s)\b)" % "|".join(KW), l.strip()):
        if tok:
            parts.append((tok, LIME if tok in KW else LW))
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


def code_window(lines, y0=10, fs=13, lh=22, d0=0.2, marks=()):
    """marks: (line numbers, start, end or None); the highlight bars are drawn under the text."""
    h = len(lines) * lh + 32
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']
    ys = [y0 + 40 + i * lh for i in range(len(lines))]
    for nums, a, b in marks:
        out.append(show("".join(f'<rect x="14" y="{ys[i] - lh * 0.5 - 4.5:g}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>' for i in nums), a, b))
    for i, (ind, parts) in enumerate(lines):
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 346, (ind, parts)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.06 * i:.2f}s" x="{22 + 16 * ind}" y="{ys[i]}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- the map: bars, water and walls ----------
class Map:
    """Bars standing on `base`, `u` pixels per unit of height. Values sit under the bars."""
    def __init__(self, vals, x0, step, base, u, gap=2, fs=15):
        self.v, self.x0, self.step, self.base, self.u, self.w, self.fs = vals, x0, step, base, u, step - gap, fs
        self.info = per_bar(vals)

    def x(self, i):
        return self.x0 + i * self.step

    def xr(self, i):
        return self.x(i) + self.w

    def cx(self, i):
        return self.x(i) + self.w / 2

    def top(self, h):
        return self.base - h * self.u

    def bar(self, i, fill=LW, h=None):
        h = self.v[i] if h is None else h
        return f'<rect x="{self.x(i):g}" y="{self.top(h):g}" width="{self.w:g}" height="{h * self.u:g}" rx="2" fill="{fill}"/>' if h else ""

    def val(self, i, fill=LW):
        return txt(self.cx(i), self.base + self.fs + 3, str(self.v[i]), self.fs, fill, bold=True, code=True)

    def floor(self):
        return f'<rect x="{self.x0 - 5:g}" y="{self.base:g}" width="{len(self.v) * self.step + 8:g}" height="3" rx="1.5" fill="{MID}"/>'

    def all(self, fill=LW, vals=True):
        return self.floor() + "".join(self.bar(i, fill) + (self.val(i) if vals else "") for i in range(len(self.v)))

    def unit(self, i, h, op=0.6, fill=LIME):
        """One square of water on bar i, between heights h and h + 1."""
        return f'<rect x="{self.x(i) - 1:g}" y="{self.top(h + 1) + 0.75:g}" width="{self.step:g}" height="{self.u - 1.5:g}" fill="{fill}" fill-opacity="{op}"/>'

    def rise(self, i, t, pace=0.15, op=0.6, upto=None, frm=None):
        """Water rising on bar i, one square at a time, up to its level."""
        a = self.v[i] if frm is None else frm
        b = self.info[i][2] if upto is None else upto
        return "".join(show(self.unit(i, h, op), t + pace * (h - a)) for h in range(a, b))

    def count(self, i, t, fs=17, n=None):
        """The number of units standing on bar i, printed on the water."""
        n = self.info[i][3] if n is None else n
        y = self.top(self.v[i] + n // 2 + 0.5) + fs * 0.36   # inside one square, never on a line
        return g("pop", t, txt(self.cx(i), y, str(n), fs, G, bold=True, code=True))

    def line(self, h, a, b, color=LIME, sw=2.5, dash="5 4"):
        """A level line at height h, from bar a's left edge to bar b's right edge."""
        return f'<path d="M{self.x(a):g} {self.top(h):g} H{self.xr(b):g}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-dasharray="{dash}"/>'

    def ptr(self, i, y, label, color=LIME):
        return (f'<path d="M{self.cx(i):g} {y:g} l-8 11 h16 z" fill="{color}"/>'
                + txt(self.cx(i), y + 25, label, 13, color, bold=True))


def drops(pts, t, t_out=None, fall=34):
    """Rain: short strokes that fall into place and go."""
    body = "".join(f'<path d="M{x:g} {y:g} v9" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>' for x, y in pts)
    el = fly(body, t, 0, -fall)
    return el if t_out is None else g("out", t_out, el)


def arrow(d, color, head):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="{head}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


def build_sum(y, times, t_sum, fs=19):
    """2 + 3 + 1 + 5 + 2 = 13, one piece at a time, each at its final place."""
    pieces = [str(WET[i]) if k == 0 else f" + {WET[i]}" for k, i in enumerate(i for i in range(N) if WET[i])] + [f" = {sum(WET)}"]
    cw = fs * 0.6
    x = 180 - cw * len("".join(pieces)) / 2
    out = []
    for piece, t in zip(pieces, list(times) + [t_sum]):
        lead = len(piece) - len(piece.lstrip())
        out.append(txt(x + cw * lead, y, piece.strip(), fs, LIME if "=" in piece else LW, "start", "fade", t, True, True))
        x += cw * len(piece)
    return "".join(out)


figs = {}
WETS = [i for i in range(N) if WET[i]]
assert WETS == [1, 3, 4, 6, 8]

# ---------- Cover ----------
M = Map(BARS, 11, 34, 214, 27)
figs["Cover"] = "\n".join([
    M.floor(), "".join(M.rise(i, 0.5 + 0.1 * k, 0.08, 0.75) for k, i in enumerate(WETS)),
    "".join(M.bar(i) + M.val(i) for i in range(N)),
    drops([(M.cx(i), 18 + 8 * (i % 3)) for i in range(N)], 0.2),
    caption("This row holds 13 units of water.", 1.4, y=270),
])

# ---------- The problem: rain stays ----------
C = card("Rain stays where")
t_wide = at(C, "every bar is one wide")
t_rain = at(C, "rain fills the dips")
t_run = at(C, "the rest runs off")
t_count = at(C, "now count")
tn = [at(C, w) for w in ("two three one", "three one five", "one five and", "five and two", "two that makes")]
t_sum = at(C, "that makes thirteen")
t_ans = at(C, "is the answer")
M = Map(BARS, 11, 34, 206, 25)
s = [M.floor()]
for r in range(3):
    s.append(drops([(M.cx(i) + 5 * (r - 1), 20 + 8 * ((i + r) % 3)) for i in range(N)], t_rain - 0.3 + 0.45 * r, t_rain + 0.1 + 0.45 * r))
s += [M.rise(i, t_rain + 0.3, 0.2, 0.6) for i in WETS]
s += [g("up", 0.2 + 0.08 * i, M.bar(i) + M.val(i)) for i in range(N)]
s.append(show(f'<path d="M{M.x(5):g} {M.top(6) - 6:g} v-6 h{M.w} v6" fill="none" stroke="{MUT}" stroke-width="2"/>' + txt(M.cx(5), M.top(6) - 17, "1 wide", 13, MUT, bold=True), t_wide, t_rain - 0.3))
s.append(show(arrow(f"M{M.x(0) + 14:g} {M.top(2) - 16:g} q-14 0 -16 20", LIME, f"M{M.x(0) - 8:g} {M.top(2) - 3:g} l6 8 l6 -7")
              + arrow(f"M{M.xr(9) - 14:g} {M.top(3) - 16:g} q14 0 16 20", LIME, f"M{M.xr(9) - 4:g} {M.top(3) - 3:g} l6 8 l5 -8"), t_run, t_count))
s += [M.count(i, t) for i, t in zip(WETS, tn)]
sofar = 0
for k, (i, t) in enumerate(zip(WETS, tn)):
    sofar += WET[i]
s.append(build_sum(252, tn, t_sum))
assert sofar == 13
s.append(caption("Return 13.", t_ans, y=282))
figs["RainStays"] = "\n".join(s)

# ---------- The problem: a wall on both sides ----------
C = card("Water needs a wall")
td = [at(C, "these bars only", k) for k in range(3)]
t_off = at(C, "all the rain")
t_zero = at(C, "so the answer is zero")
t_put = at(C, "now put a three")
t_held = at(C, "the water above")
t_deep = at(C, "two units deep")
W2 = [4, 3, 1, 3]
assert trap(W2) == 2 and trap(W2[:3]) == 0
M = Map(W2, 76, 54, 208, 36, gap=3, fs=17)
s = [f'<rect x="30" y="{M.base}" width="300" height="3" rx="1.5" fill="{MID}"/>']
s += [g("up", td[i], M.bar(i) + M.val(i)) for i in range(3)]
s.append(drops([(M.cx(0), 30), (M.cx(1) - 8, 44), (M.cx(1) + 12, 34), (M.cx(2), 60)], t_off - 0.2, t_off + 0.7))
# water slides down the stairs and off the open end
flow = f"M{M.x(1) + 6:g} {M.top(3) - 7:g} H{M.xr(1) + 8:g} V{M.top(1) - 7:g} H{M.xr(2) + 9:g} V{M.base - 6:g} H{M.xr(3) + 16:g}"
s.append(g("out", t_put, f'<path class="draw" style="--d:{t_off + 0.4:.2f}s" pathLength="1" d="{flow}" fill="none" stroke="{LIME}" stroke-width="7" stroke-opacity=".7" stroke-linecap="round" stroke-linejoin="round"/>'
         + show(txt(M.xr(3) - 4, M.base - 20, "runs off", 14, LIME, bold=True), t_off + 0.9)))
s.append(g("fade", t_put, g("drop", t_put, M.bar(3) + M.val(3))))
s.append(M.rise(2, t_held + 0.2, 0.5, 0.7))
s.append(show(f'<path d="M{M.x(1) - 4:g} {M.top(3):g} H{M.xr(3) + 6:g}" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="5 4"/>', t_held + 0.9))
s.append(M.count(2, t_deep, 24))
s.append(swap_text(180, 262, ["4, 3, 1 holds 0", "", "4, 3, 1, 3 holds 2"], [t_zero, t_put, t_deep], fs=18, fills=[CORAL, LW, LIME]))
figs["BothSides"] = "\n".join(s)

# ---------- The rules ----------
C = card("Up to twenty thousand")
tt = [at(C, "with that many"), at(C, "a bar can have height"), at(C, "and one or two bars")]
t_look = at(C, "about four hundred million")
t_can = at(C, "and water can stand")
t_nev = at(C, "never hold any water")
assert look_count(20_000) == 400_020_000
s = []
for k, (a, b, col, d2) in enumerate([("1 to 20,000 bars", "rereading: 400 million looks", CORAL, t_look),
                                     ("height 0 to 100,000", "a zero can hold water", LIME, t_can),
                                     ("1 or 2 bars", "always 0", LIME, t_nev)]):
    y = 8 + k * 94
    s.append(g("up", tt[k], f'<rect x="8" y="{y}" width="344" height="86" rx="12" fill="{P}"/>' + txt(24, y + 34, a, 15, LW, "start", bold=True)))
    s.append(txt(24, y + 62, b, 13, col, "start", "fade", d2, True))
dense = [3, 5, 2, 6, 1, 4, 7, 2, 5, 3, 6, 4, 1, 5, 7, 3, 2, 6, 4, 5, 1, 3, 6, 2, 4]
s.append(g("fade", tt[0] + 0.3, "".join(f'<rect x="{236 + 4 * i}" y="{82 - 8 * h}" width="3" height="{8 * h}" fill="{LW}"/>' for i, h in enumerate(dense))))
r2 = Map([4, 0, 5, 0, 3], 236, 20, 172, 11)
s.append(g("fade", tt[1] + 0.3, "".join(r2.bar(i) for i in range(5)) + f'<rect x="234" y="172" width="102" height="3" rx="1.5" fill="{MID}"/>'))
s += [r2.rise(1, t_can, 0.15, 0.75), r2.rise(3, t_can + 0.1, 0.15, 0.75)]
r3 = Map([5, 3], 262, 24, 266, 11)
s.append(g("fade", tt[2] + 0.3, r3.bar(0) + r3.bar(1) + f'<rect x="234" y="266" width="102" height="3" rx="1.5" fill="{MID}"/>'))
s.append(show(arrow(f"M{r3.cx(1):g} {r3.top(3) - 8:g} q24 -2 26 30", LIME, f"M{r3.cx(1) + 20:g} {r3.top(3) + 15:g} l6 9 l7 -8"), t_nev))
figs["Rules"] = "\n".join(s)

# ---------- Think first: how high ----------
C = card("How high can the water")
t_this = at(C, "look at this bar")
t_pour = at(C, "and pour water")
t_l = at(C, "the tallest bar on its left")
t_r = at(C, "the tallest on its right")
t_climb = at(C, "the water climbs")
t_spill = at(C, "it spills over")
t_make = at(C, "now make the six")
t_not = at(C, "the water does not rise")
t_why = at(C, "why not")
assert INFO[3] == (4, 6, 4, 3)
M = Map(BARS, 11, 34, 222, 23)
s = [M.floor()]
s.append(show(ring(M.x(3), M.top(1), M.w, M.u, LIME, 2.5), t_this, t_climb))
s.append(M.unit(3, 1, 0) + show(M.unit(3, 1, 0.75), t_pour + 0.2))
s.append(show(M.unit(3, 2, 0.75), t_climb) + show(M.unit(3, 3, 0.75), t_climb + 0.45))
s.append(drops([(M.cx(3) - 6, 100), (M.cx(3) + 6, 90)], t_pour - 0.1, t_pour + 0.6, 50))
s += [M.bar(i, LW if i in (2, 3, 5) else MUT) + M.val(i, LW if i in (2, 3) else MUT) for i in range(N) if i != 5]
# the tall bar grows from six to eight: its extra part slides up from behind
s.append(M.bar(5))
s.append(g("fade", t_make, f'<g class="move" style="--d:{t_make + 0.7:.2f}s;--dy:{2 * M.u}px"><rect x="{M.x(5)}" y="{M.top(8):g}" width="{M.w}" height="{3 * M.u}" rx="2" fill="{LW}"/></g>'))
s.append(swap_text(M.cx(5), M.base + 18, ["6", "8"], [0.1, t_make + 0.8], fs=15, fills=[LW, LIME]))
s.append(show(ring(M.x(2), M.top(4), M.w, 4 * M.u, LIME, 2.5), t_l, t_climb) + txt(M.cx(2), M.top(4) - 10, "4", 18, LIME, cls="fade", d=t_l, bold=True, code=True))
s.append(g("out", t_make + 0.5, show(ring(M.x(5), M.top(6), M.w, 6 * M.u, LIME, 2.5) + txt(M.cx(5), M.top(6) - 10, "6", 18, LIME, bold=True, code=True), t_r)))
s.append(show(M.unit(3, 4, 0.5, CORAL) + arrow(f"M{M.cx(3) - 4:g} {M.top(4) - 17:g} C{M.cx(2):g} {M.top(4) - 40:g} {M.x(1) + 14:g} {M.top(4) - 34:g} {M.x(1) + 12:g} {M.top(3):g}", CORAL,
              f"M{M.x(1) + 4:g} {M.top(3) - 8:g} l8 9 l8 -8") + txt(M.x(1) + 6, M.top(4) - 34, "spills", 14, CORAL, bold=True), t_spill - 0.4, t_make + 0.5))
s.append(show(M.line(4, 2, 4), t_not))
s.append(swap_text(180, 278, ["level 4, and no higher", "still level 4. Why?"], [t_spill, t_not], fs=17, fills=[LW, LIME]))
figs["HowHigh"] = "\n".join(s)

# ---------- Think first: a low bar in between ----------
C = card("Does the next bar")
t_first = at(C, "the first zero")
t_five = at(C, "between a five")
t_two = at(C, "and a two")
t_stop = at(C, "stop at two")
t_no = at(C, "it runs over")
t_keep = at(C, "and keeps rising")
t_four = at(C, "the four at the far")
t_under = at(C, "the two is under")
t_which = at(C, "so which bars")
LB = [5, 0, 2, 0, 4]
assert [p[3] for p in per_bar(LB)] == [0, 4, 2, 4, 0]
M = Map(LB, 40, 57, 208, 32, gap=3, fs=18)
s = [M.floor()]
s.append(show(f'<rect x="{M.x(1):g}" y="{M.base - 5}" width="{M.w}" height="6" rx="3" fill="{LIME}"/>', t_first, t_stop))
s += [show(M.unit(1, h, 0.7), t_stop - 0.3 + 0.3 * h) for h in range(2)]
s += [show(M.unit(3, h, 0.7), t_no + 0.5 + 0.3 * h) for h in range(2)]
s += [show("".join(M.unit(i, h, 0.7) for i in (1, 2, 3)), t) for h, t in ((2, t_keep + 0.2), (3, t_four))]
s.append(show(M.line(2, 1, 1, CORAL) + txt(M.cx(1), M.top(2) - 10, "stop?", 15, CORAL, bold=True), t_stop, t_no))
s.append(show(arrow(f"M{M.cx(1) + 6:g} {M.top(2) - 12:g} Q{M.cx(2):g} {M.top(2) - 40:g} {M.cx(3) - 6:g} {M.top(1) - 14:g}", LIME, f"M{M.cx(3) - 19:g} {M.top(1) - 19:g} l14 6 l2 -14"), t_no, t_keep + 0.1))
s += [M.bar(i) + M.val(i) for i in range(5)]
s += [show(ring(M.x(i), M.top(LB[i]), M.w, LB[i] * M.u, LIME, 2.5), t, t_stop) for i, t in ((0, t_five), (2, t_two))]
s.append(show(M.line(4, 0, 4), t_four + 0.2))
s.append(g("fade", t_under, txt(M.cx(2), M.top(2.5) + 5, "under", 15, G, bold=True)))
s.append(show("".join(ring(M.x(i), M.top(LB[i]), M.w, LB[i] * M.u, LIME, 3) for i in (0, 4)), t_which))
s.append(swap_text(180, 256, ["level 2?", "over the 2", "level 4"], [t_stop, t_no, t_four], fs=18, fills=[CORAL, LW, LIME]))
s.append(caption("Which bars really matter?", t_which, y=284, color=LW))
figs["LowBar"] = "\n".join(s)

# ---------- The obvious way: look both ways ----------
C = card("For every bar")
t_stand = at(C, "stand on the one")
t_ll = at(C, "look left")
t_l4 = at(C, "the tallest is four")
t_lr = at(C, "look right")
t_r6 = at(C, "the tallest is six")
t_low = at(C, "the lower one sets")
t_take = at(C, "take away the bar")
t_three = at(C, "and three units")
t_do = at(C, "do the same")
t_add = at(C, "and add it")
t_13 = at(C, "thirteen")
M = Map(BARS, 11, 34, 190, 23)
s = [M.floor()]
Y = 32
s += [M.bar(i, MUT) + M.val(i, MUT) for i in range(N) if i != 3]
s.append(M.bar(3) + M.val(3))
s.append(M.rise(3, t_low + 0.3, 0.2, 0.75))
eye = lambda i, color=LIME: f'<circle cx="{M.cx(i):g}" cy="{Y}" r="6" fill="{color}"/>'
s.append(g("out", t_do, show(eye(3) + f'<path d="M{M.cx(3):g} {Y + 9} V{M.top(4) - 4:g}" stroke="{LIME}" stroke-width="2" stroke-dasharray="3 4"/>', t_stand)))
sweep = lambda i, j, t, dur="": f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{M.cx(i) + (9 if j > i else -9):g} {Y} H{M.cx(j):g}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>'
s.append(g("out", t_do, sweep(3, 0, t_ll) + sweep(3, 9, t_lr)))
for j, t in [(2, t_ll + 0.1), (1, t_ll + 0.3), (0, t_ll + 0.5)] + [(j, t_lr + 0.1 + 0.12 * (j - 3)) for j in range(4, 10)]:
    s.append(show(ring(M.x(j), M.top(BARS[j]), M.w, max(2, BARS[j] * M.u), CORAL, 2), t, t + 0.3))
s.append(g("out", t_do, show(M.bar(2) + M.val(2) + txt(M.cx(2), M.top(4) - 8, "4", 17, LIME, bold=True, code=True), t_l4)))
s.append(g("out", t_do, show(M.bar(5) + M.val(5) + txt(M.cx(5) + 1, M.top(6) + 18, "6", 17, G, bold=True, code=True), t_r6)))
s.append(g("out", t_do, show(M.line(4, 2, 4), t_low)))
s.append(M.count(3, t_three))
rest = [i for i in range(N) if i != 3]
gap = max(0.12, min(0.3, (t_13 - 0.3 - t_do) / len(rest)))
for k, i in enumerate(rest):
    t = t_do + 0.1 + gap * k
    s.append(show(eye(i), t, t + gap))
    s.append(show(M.bar(i) + M.val(i), t))
    if WET[i]:
        s.append(M.rise(i, t, 0.05, 0.75) + M.count(i, t + 0.15))
s.append(show(f'<path d="M{M.cx(0):g} {Y} H{M.cx(9):g}" stroke="{MID}" stroke-width="2"/>', t_do, t_13 + 0.3))
s.append(panel(8, 220, 344, 68, 0.2))
s.append(swap_text(180, 247, ["a bar of height 1", "left: tallest 4", "left 4, right 6", "level = lower = 4", "4 − 1 = 3", "add up every bar", "2 + 3 + 1 + 5 + 2 = 13"],
                   [t_stand, t_l4, t_r6, t_low, t_three, t_do, t_13], fs=18, fills=[LW, LW, LW, LIME, LIME, LW, LIME]))
s.append(swap_text(180, 274, ["one bar at a time", "read 4 bars", "read 7 bars", "any higher spills over the 4", "level minus bar", "the same search, ten times", "units of water"],
                   [t_stand, t_l4, t_r6, t_low, t_three, t_do, t_13], fs=13, fills=[MUT] * 7))
figs["LookBothWays"] = "\n".join(s)

# ---------- The obvious way: the code, with the slice each line reads ----------
C = card("Two searches")
t_each = at(C, "for each bar")
t_s1 = at(C, "find the tallest")
t_s2 = at(C, "then find the tallest")
t_lv = at(C, "the lower one is")
t_addl = at(C, "add the level")
t_part = at(C, "a bar is part")
t_nev = at(C, "so the result never")
src = source_lines("trap_look")
assert len(src) == 8
s = [code_window(src, y0=6, lh=18, marks=[((2,), t_each, t_s1), ((3,), t_s1, t_s2), ((4,), t_s2, t_lv), ((5,), t_lv, t_addl), ((6,), t_addl, t_part), ((3, 4), t_part, None)])]
M = Map(BARS, 11, 34, 268, 10, fs=13)
s.append(M.floor())
s += [M.bar(i, MID if i != 3 else LW) + M.val(i, MUT if i != 3 else LW) for i in range(N)]
s.append(show(f'<path d="M{M.cx(3):g} {M.top(4) - 20:g} v14 m-5 -6 l5 6 l5 -6" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>', t_each, t_s1))


def span(a, b, t, t2, name, best):
    body = "".join(M.bar(i, LIME if i == best else LW) for i in range(a, b + 1))
    body += f'<rect x="{M.x(a) - 1:g}" y="{M.top(6) - 5:g}" width="{M.xr(b) - M.x(a) + 2:g}" height="{6 * M.u + 6:g}" rx="5" fill="none" stroke="{LIME}" stroke-width="2"/>'
    return show(body, t, t2)


s.append(span(0, 3, t_s1, t_s2, "", 2) + span(3, 9, t_s2, t_lv, "", 5))
s.append(show(M.bar(2) + M.bar(5) + M.line(4, 2, 4), t_lv, t_part))
s.append(show("".join(M.unit(3, h, 0.8) for h in range(1, 4)), t_addl, t_part))
s.append(show(f'<rect x="{M.x(0) - 1:g}" y="{M.top(6) - 5:g}" width="{M.xr(3) - M.x(0) + 2:g}" height="{6 * M.u + 6:g}" rx="5" fill="none" stroke="{LIME}" stroke-width="2"/>'
              f'<rect x="{M.x(3) - 1:g}" y="{M.top(6) - 1:g}" width="{M.xr(9) - M.x(3) + 2:g}" height="{6 * M.u + 2:g}" rx="5" fill="none" stroke="{LW}" stroke-width="2"/>' + M.bar(3, LIME), t_part))
figs["LookCode"] = "\n".join(s)

# ---------- The obvious way: its cost ----------
C = card("The same bars are read")
t_row = at(C, "each row here")
t_reads = at(C, "a turn reads")
t_own = at(C, "and its own bar twice")
t_110 = at(C, "that makes a hundred")
t_six = at(C, "the six is read")
t_20k = at(C, "for twenty thousand")
t_400 = at(C, "about four hundred")
assert look_count(10) == 110
GX, GY, CW, CH = 40, 32, 31, 18
s = []
for j in range(N):
    s.append(txt(GX + j * CW + 14, 24, str(BARS[j]), 15, LW, bold=True, code=True))
drawn = 0
pace = max(0.2, (t_110 - t_reads) / N)
for i in range(N):
    y = GY + i * CH
    d = t_row if i == 0 else t_reads + pace * (i - 0.5)
    s.append(txt(30, y + 13, str(i + 1), 13, MUT, "end", "fade", d))
    row_ = []
    for j in range(N):
        x = GX + j * CW
        if j == i:   # its own bar is read by both searches
            row_.append(f'<rect x="{x}" y="{y}" width="13" height="15" rx="2.5" fill="{LW}"/><rect x="{x + 15}" y="{y}" width="13" height="15" rx="2.5" fill="{LW}"/>')
            drawn += 2
        else:
            row_.append(f'<rect x="{x}" y="{y}" width="28" height="15" rx="3" fill="{MUT}" fill-opacity=".45"/>')
            drawn += 1
    s.append(show("".join(row_), d))
assert drawn == 110
s.append(show("".join(ring(GX + i * CW + 1, GY + i * CH + 1, 26, 13, LIME, 1.5) for i in range(N)), t_own, t_six))
s.append(show("".join(f'<rect x="{GX + 5 * CW}" y="{GY + i * CH}" width="28" height="15" rx="3" fill="{CORAL}"/>' for i in range(N) if i != 5)
              + f'<rect x="{GX + 5 * CW}" y="{GY + 5 * CH}" width="13" height="15" rx="2.5" fill="{CORAL}"/><rect x="{GX + 5 * CW + 15}" y="{GY + 5 * CH}" width="13" height="15" rx="2.5" fill="{CORAL}"/>'
              + txt(GX + 5 * CW + 14, 24, "6", 15, CORAL, bold=True, code=True), t_six))
s.append(txt(180, 236, "10 bars: 10 turns × 11 = 110 looks", 15, LW, cls="fade", d=t_110, bold=True))
s.append(txt(180, 262, "20,000 bars: about 400,000,000", 16, CORAL, cls="fade", d=t_400, bold=True))
s.append(caption("The same walls, found again and again.", at(C, "just to find"), y=286, color=MUT, fs=14))
figs["LookCost"] = "\n".join(s)


# ---------- A better way: the tallest so far, once from each side ----------
def stair(m, walls, color, times=None, off=0.0, dash=None, rev=False):
    """The outline of the tallest so far. With times, each bar's part appears at its own time."""
    out = []
    order = range(N - 1, -1, -1) if rev else range(N)
    prev = None
    for i in order:
        y = m.top(walls[i]) + off
        a, b = m.x(i) - 1, m.x(i) + m.step - 1
        d_ = f"M{a:g} {y:g} H{b:g}"
        if prev is not None and prev != walls[i]:
            x = b if rev else a
            d_ = f"M{x:g} {m.top(prev) + off:g} V{y:g} H{a if rev else b:g}"
        da = f' stroke-dasharray="{dash}"' if dash else ""
        el = f'<path d="{d_}" fill="none" stroke="{color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"{da}/>'
        out.append(show(el, times[i]) if times else el)
        prev = walls[i]
    return "".join(out)


C = card("Write down the tallest")
tl = [at(C, "two two four four four", k) for k in range(5)]
t6 = at(C, "then six all")
tl += [t6 + 0.22 * k for k in range(5)]
tr = [at(C, "three three five five", k) for k in range(4)]
t6b = at(C, "then six all", nth=2)
trr = [None] * N
for k, i in enumerate(range(9, -1, -1)):
    trr[i] = tr[k] if k < 4 else t6b + 0.18 * (k - 4)
t_two = at(C, "after two passes")
M = Map(BARS, 11, 34, 168, 22)
s = [M.floor()] + [M.bar(i, MUT) + M.val(i) for i in range(N)]
t_walk1, t_walk2 = at(C, "walk in from"), at(C, "now walk back")
s.append(g("out", t_walk2, show(f'<path d="M{M.x(0):g} 20 h46 m-8 -6 l8 6 l-8 6" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' + txt(M.x(0) + 58, 25, "tallest so far, from the left", 13, LIME, "start", bold=True), t_walk1)))
s.append(g("out", t_two, show(f'<path d="M{M.xr(9):g} 20 h-46 m8 -6 l-8 6 l8 6" fill="none" stroke="{LW}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' + txt(M.xr(9) - 58, 25, "tallest so far, from the right", 13, LW, "end", bold=True), t_walk2)))
s.append(caption("2 passes, 20 numbers", t_two, y=25))
s.append(stair(M, LWALLS, LIME, tl, -2))
s.append(stair(M, RWALLS, LW, trr, 3, rev=True))
for i in range(N):
    s.append(cell(M.x(i), 198, M.w, 28, LWALLS[i], "hit", 15, "pop", tl[i]))
    s.append(cell(M.x(i), 246, M.w, 28, RWALLS[i], "on", 15, "pop", trr[i]))
s.append(txt(11, 240, "left walls ↑", 13, LIME, "start", "fade", tl[0], True))
s.append(txt(11, 289, "right walls ↑", 13, LW, "start", "fade", trr[9], True))
figs["TallestSoFar"] = "\n".join(s)

# ---------- A better way: the lower line ----------
C = card("The lower line is")
t_put = at(C, "put both lines")
t_low = at(C, "at every bar")
t_take = at(C, "take away the bars")
tn = [at(C, w) for w in ("two three one", "three one five", "one five and", "five and two", "two thirteen")]
t_13 = at(C, "thirteen again")
M = Map(BARS, 11, 34, 190, 25)
s = [M.floor()]
pace = max(0.1, (t_take - 0.5 - t_low) / N)
s += [g("fade", t_low + pace * i, f'<rect x="{M.x(i) - 1:g}" y="{M.top(LEVEL[i]):g}" width="{M.step}" height="{(LEVEL[i]) * M.u:g}" fill="{LIME}" fill-opacity=".6"/>') for i in range(N)]
s += [M.bar(i, MUT) + M.val(i) for i in range(N)]
s.append(g("out", t_take + 0.6, stair(M, LWALLS, LIME, [t_put] * N, -2) + stair(M, RWALLS, LW, [t_put + 0.5] * N, 3, rev=True)))
s.append(show("".join(M.bar(i, MID) for i in range(N)), t_take + 0.3))
s += [M.count(i, t, 18) for i, t in zip(WETS, tn)]
s.append(txt(11, 28, "left walls", 13, LIME, "start", "fade", t_put, True) + txt(349, 28, "right walls", 13, LW, "end", "fade", t_put + 0.5, True))
s.append(swap_text(180, 244, ["level = the lower line", "level − bar = water", ""], [t_low, t_take, tn[0]], fs=18, fills=[LIME, LW, LW]))
s.append(build_sum(244, [tn[0] + 0.15] + tn[1:], t_13))
s.append(caption("One pass over the bars, no searching.", t_13 + 0.6, y=278, color=LW, fs=14))
figs["LowerLine"] = "\n".join(s)

# ---------- A better way: its cost ----------
C = card("Fast now, but")
t_60 = at(C, "that is sixty")
t_400 = at(C, "instead of four")
t_two = at(C, "but it stores", nth=2)   # the first one is in the title
t_40 = at(C, "forty thousand numbers")
t_only = at(C, "only the lower")
t_high = at(C, "the higher one")
full, (_, visits, kept) = look_count(20_000), lists_counted([i % 7 for i in range(20_000)])   # counted on a real run
assert (visits, kept) == (60_000, 40_000)
W = 328
s = [txt(16, 24, "steps for 20,000 bars", 14, LW, "start", "fade", 0.2, True)]
s.append(txt(16, 48, "look both ways", 13, MUT, "start", "fade", 0.4))
s.append(f'<rect class="grow" style="--d:.60s" x="16" y="55" width="{W}" height="22" rx="4" fill="{CORAL}"/>')
s.append(txt(180, 71, "400,020,000", 15, INK, cls="fade", d=t_400, bold=True, code=True))
s.append(txt(16, 98, "two lists", 13, MUT, "start", "fade", 0.4))
s.append(f'<rect class="fade" style="--d:{t_60:.2f}s" x="16" y="105" width="{max(1, W * visits / full):g}" height="22" fill="{LIME}"/>')
s.append(txt(26, 121, "60,000", 15, LIME, "start", "fade", t_60, True, True))
s.append(txt(344, 121, "to scale: under 1 pixel", 12, MUT, "end", "fade", t_60 + 0.4))
s.append(f'<line x1="16" y1="142" x2="344" y2="142" stroke="{MID}" stroke-width="2"/>')
XC = [11 + 34 * i for i in range(N)]
for i in range(N):
    for y, walls, st, t in ((174, LWALLS, "hit", t_two), (208, RWALLS, "on", t_two + 0.4)):
        s.append(cell(XC[i], y, 32, 28, walls[i], st, 15, "pop", t + 0.04 * i))
s.append(txt(16, 164, "numbers it stores", 14, LW, "start", "fade", t_two, True))
s.append(txt(344, 164, "20,000 bars: 40,000", 14, CORAL, "end", "fade", t_40, True))
for i in range(N):
    a, b = LWALLS[i], RWALLS[i]
    if a != b:
        yh = 174 if a > b else 208
        yl = 208 if a > b else 174
        s.append(show(ring(XC[i] + 2, yl + 2, 28, 24, LIME, 2), t_only + 0.05 * i))
        s.append(show(f'<rect x="{XC[i]}" y="{yh}" width="32" height="28" rx="5" fill="{P}" fill-opacity=".8"/><path d="M{XC[i] + 6} {yh + 22} L{XC[i] + 26} {yh + 6}" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>', t_high + 0.05 * i))
s.append(caption("The higher wall never sets the level.", t_high + 0.6, y=270, color=LIME))
figs["ListsCost"] = "\n".join(s)

# ---------- The key idea ----------
C = card("Always work from")
t_put = at(C, "put a pointer")
t_rem = at(C, "each one remembers")
t_lw = at(C, "here the left wall")
t_rw = at(C, "and the right wall")
t_lower = at(C, "two is lower")
t_step = at(C, "steps in")
t_water = at(C, "the water there")
M = Map(BARS, 11, 34, 178, 22)
PY = M.base + 24
s = [M.floor()]
s += [M.bar(i, MID) + M.val(i, MUT) for i in range(N)]
s.append(M.rise(1, t_water + 0.1, 0.3, 0.8))
s += [show(M.bar(i) + M.val(i), t_put) for i in (0, 9)]
s.append(show(M.val(1), t_step))
s.append(show(ring(M.x(0), M.top(2), M.w, 2 * M.u, LIME, 2.5), t_rem, t_step) + show(ring(M.x(9), M.top(3), M.w, 3 * M.u, LIME, 2.5), t_rem, t_lower))
s.append(g("pop", t_put, walk(M.ptr(1, PY, "left"), [(t_step, -M.step)])))
s.append(g("pop", t_put, M.ptr(9, PY, "right", LW)))
s.append(txt(M.cx(0) + 8, M.top(2) - 12, "wall 2", 14, LIME, cls="fade", d=t_lw, bold=True))
s.append(txt(M.cx(9) - 8, M.top(3) - 12, "wall 3", 14, LW, cls="fade", d=t_rw, bold=True))
s.append(show(M.line(2, 0, 1), t_water))
s.append(M.count(1, t_water + 0.7))
s.append(swap_text(180, 256, ["2 < 3: left steps in", "wall 2 − bar 0 = 2"], [t_lower, t_water], fs=18, fills=[LW, LIME]))
s.append(caption("The lower wall sets the level.", t_water + 0.9, y=284))
figs["KeyIdea"] = "\n".join(s)

# ---------- Why it works: hidden bars ----------
C = card("Hidden bars cannot")
t_cov = at(C, "cover the bars")
t_left = at(C, "on the left of")
t_sure = at(C, "we know that")
t_right = at(C, "on the right there is")
t_least = at(C, "at least three")
t_hlow = at(C, "hide low bars")
t_lv1 = at(C, "the level is two")
t_htall = at(C, "hide a very tall")
t_lv2 = at(C, "it is still two")
t_so = at(C, "so we can count")
LOW, TALL = [1, 0, 2, 1, 0, 1, 2], [1, 0, 2, 7, 0, 1, 2]
for mid in (BARS[2:9], LOW, TALL):
    assert per_bar([2, 0, *mid, 3])[1][2:] == (2, 2)
M = Map(BARS, 11, 34, 200, 22)
A, B = Map([2, 0, *LOW, 3], 11, 34, 200, 22), Map([2, 0, *TALL, 3], 11, 34, 200, 22)
s = [M.floor()]
s += [g("out", t_cov + 0.2, "".join(M.bar(i, MID) + M.val(i, MUT) for i in range(2, 9)))]
s += [M.bar(i) + M.val(i) for i in (0, 1, 9)]
cx1, cx2 = M.x(2) - 1, M.xr(8) + 1
curtain = lambda op: f'<rect x="{cx1:g}" y="{M.top(7) - 4:g}" width="{cx2 - cx1:g}" height="{7 * M.u + 4:g}" rx="8" fill="{P}" fill-opacity="{op}" stroke="{MID}" stroke-width="2" stroke-dasharray="6 5"/>'
s.append(show(curtain(1), t_cov))
s.append(show("".join(txt(M.cx(i), M.top(1.5) + 8, "?", 22, MUT, bold=True) for i in range(2, 9)), t_cov + 0.2, t_hlow))
s.append(show("".join(A.bar(i, MUT) for i in range(2, 9)), t_hlow, t_htall))
s.append(g("fade", t_htall, "".join(B.bar(i, MUT) for i in range(2, 9) if i != 5)))
s.append(g("fade", t_htall, f'<g class="move" style="--d:{t_htall + 0.1:.2f}s;--dy:20px">{B.bar(5, LIME)}</g>'))
s.append(M.rise(1, t_lv1, 0.25, 0.8))
s.append(show(ring(M.x(0), M.top(2), M.w, 2 * M.u, LIME, 2.5), t_left, t_right))
s.append(show(ring(M.x(9), M.top(3), M.w, 3 * M.u, LIME, 2.5), t_right, t_hlow))
s.append(swap_text(M.cx(0), M.top(2) - 9, ["2", "= 2"], [t_left, t_sure], fs=17, fills=[LIME, LIME]))
s.append(swap_text(M.cx(9), M.top(3) - 9, ["3", "≥ 3"], [t_right, t_least], fs=17, fills=[LW, LW]))
s.append(show(M.line(2, 0, 1), t_lv1))
s.append(M.count(1, t_so))
s.append(swap_text(180, 252, ["left 2, right at least 3", "low bars inside: level 2", "a 7 inside: still level 2", "2 − 0 = 2, safe to count"], [t_least, t_lv1, t_lv2, t_so], fs=17, fills=[LW, LIME, LIME, LIME]))
s.append(caption("The unknown side is never the lower one.", t_so + 0.5, y=283, color=LW, fs=14))
figs["HiddenBars"] = "\n".join(s)

# ---------- The walk: two cards with one layout ----------
WM = Map(BARS, 11, 34, 184, 22)
WPY = WM.base + 24


def walk_card(first, last, times, says, extra=(), done_at=None):
    """Steps first..last of the walk. times: (pointer moves, result shown) per step.
    says: (time, line one, line two, colour) for the panel."""
    m = WM
    st = {"left": 0, "right": N - 1, "lw": BARS[0], "rw": BARS[-1], "water": 0, "seen": {0, N - 1}}
    for side, l, r, lw, rw, add, water in STEPS[:first]:
        st.update(left=l, right=r, lw=lw, rw=rw, water=water)
        st["seen"] |= {l, r}
    l0, r0 = st["left"], st["right"]
    out = [m.floor()]
    out += [m.bar(i, LW if i in st["seen"] else MID) + m.val(i, LW if i in st["seen"] else MUT) for i in range(N)]
    done = {(l if side == "left" else r) for side, l, r, *_ in STEPS[:first]}
    for i in done:
        if WET[i]:
            out.append("".join(m.unit(i, h, 0.75) for h in range(BARS[i], LEVEL[i])) + txt(m.cx(i), m.top(BARS[i] + WET[i] // 2 + 0.5) + 6, str(WET[i]), 17, G, bold=True, code=True))
    lw_v, lw_t, rw_v, rw_t, wa_v, wa_t = [f"wall {st['lw']}"], [0.1], [f"wall {st['rw']}"], [0.1], [f"{st['water']}"], [0.1]
    lhops, rhops, lines = [], [], []
    seg = [(0.1, "left", st["lw"], l0), (0.1, "right", st["rw"], r0)]
    for (side, l, r, lw, rw, add, water), (tm, tr_) in zip(STEPS[first:last], times):
        i = l if side == "left" else r
        (lhops if side == "left" else rhops).append((tm, -m.step if side == "left" else m.step))
        out.append(show(m.bar(i) + m.val(i), tm + 0.2))
        if add:
            out.append(m.rise(i, tr_, 0.12, 0.75) + m.count(i, tr_ + 0.12 * add + 0.1))
            wa_v.append(str(water))
            wa_t.append(tr_ + 0.12 * add + 0.2)
        new = lw if side == "left" else rw
        old = st["lw"] if side == "left" else st["rw"]
        if new != old:
            (lw_v if side == "left" else rw_v).append(f"wall {new}")
            (lw_t if side == "left" else rw_t).append(tr_)
            out.append(show(ring(m.x(i), m.top(new), m.w, new * m.u, LIME, 2.5), tr_, tr_ + 1.2))
        seg.append((tr_ if new != old else tm + 0.3, side, new, i))
        st.update(left=l, right=r, lw=lw, rw=rw, water=water)
    # each side's wall, drawn as a level line from its wall bar to its pointer
    for side in ("left", "right"):
        mine = [x for x in seg if x[1] == side]
        for k, (t, _, h, i) in enumerate(mine):
            walls = LWALLS if side == "left" else RWALLS
            src_ = min(j for j in range(N) if BARS[j] == h and walls[j] == h) if side == "left" else max(j for j in range(N) if BARS[j] == h and walls[j] == h)
            a, b = (src_, i) if side == "left" else (i, src_)
            out.append(show(m.line(h, min(a, b), max(a, b), LIME if side == "left" else LW, 3, "6 3"), t, mine[k + 1][0] if k + 1 < len(mine) else None))
    lf, rf = st["left"], st["right"]
    meet = lf == rf
    # both stay centred under their bars; on the last step they part a little, so both stay readable
    for side, i, hops, color, sign in (("left", lf, lhops, LIME, -1), ("right", rf, rhops, LW, 1)):
        off = {"tri": 11 * sign, "lab": 26 * sign} if meet else {"tri": 0, "lab": 0}
        tri = f'<path d="M{m.cx(i) + off["tri"]:g} {WPY:g} l-8 11 h16 z" fill="{color}"/>'
        lab = txt(m.cx(i) + off["lab"], WPY + 25, side, 13, color, bold=True)
        for el, o in ((tri, off["tri"]), (lab, off["lab"])):
            hs = list(hops)
            if meet and side == "left":
                hs.append((times[-1][0], -o))
            elif meet:
                hs[-1] = (hs[-1][0], hs[-1][1] - o)
            out.append(g("fade", 0.1, walk(el, hs)))
    out.append(txt(12, 22, "left", 13, LIME, "start", bold=True) + txt(348, 22, "right", 13, LW, "end", bold=True) + txt(180, 18, "water", 13, MUT, bold=True))
    out.append(swap_text(12, 42, lw_v, lw_t, 15, [LIME] * len(lw_v), "start"))
    out.append(swap_text(348, 42, rw_v, rw_t, 15, [LW] * len(rw_v), "end"))
    out.append(swap_text(180, 40, wa_v, wa_t, 22, [LIME] * len(wa_v)))
    out.append(panel(8, 240, 344, 50, 0.1))
    out.append(swap_text(180, 261, [m_[1] for m_ in says], [m_[0] for m_ in says], fs=16, fills=[m_[3] for m_ in says]))
    out.append(swap_text(180, 281, [m_[2] for m_ in says], [m_[0] for m_ in says], fs=13, fills=[MUT] * len(says)))
    out += extra
    return "\n".join(out)


C = card("The side with the lower")
a1, a2, a3 = at(C, "two is lower"), at(C, "so left moves"), at(C, "the zero holds two")
b1, b2, b3 = at(C, "left moves again"), at(C, "the left wall rises"), at(C, "and nothing is added")
c1, c2, c3 = at(C, "now three is lower"), at(C, "so right moves"), at(C, "the one holds two")
d1, d2 = at(C, "right moves again"), at(C, "the right wall rises")
figs["WalkStart"] = walk_card(0, 4, [(a2, a3), (b1, b2), (c2, c3), (d1, d2)], [
    (a1, "2 < 3: left moves", "the lower side steps in", LW), (a3, "wall 2 − bar 0 = 2", "add 2", LIME),
    (b1, "2 < 3: left moves", "the left wall is still lower", LW), (b2, "new left wall: 4", "a taller bar", LIME), (b3, "wall 4 − bar 4 = 0", "nothing to add", LIME),
    (c1, "4 > 3: right moves", "now the right wall is lower", LW), (c3, "wall 3 − bar 1 = 2", "2 + 2 = 4", LIME),
    (d1, "4 > 3: right moves", "the right wall is still lower", LW), (d2, "new right wall: 5", "5 − 5 = 0, nothing to add", LIME)])

C = card("The pointers meet")
e1, e2, e3 = at(C, "now four is lower"), at(C, "so left moves"), at(C, "the one holds three")
f1, f2 = at(C, "the next bar"), at(C, "holds one")
g1, g2 = at(C, "then left lands"), at(C, "and its wall rises")
h1, h2, h3 = at(C, "now five is lower"), at(C, "so right moves"), at(C, "the zero holds five")
i0, i1, i2 = at(C, "and that is thirteen"), at(C, "one last step"), at(C, "and they meet")
figs["WalkEnd"] = walk_card(4, 9, [(e2, e3), (f1, f2), (g1, g2), (h2, h3), (i1, i2)], [
    (e1, "4 < 5: left moves", "the lower side steps in", LW), (e3, "wall 4 − bar 1 = 3", "4 + 3 = 7", LIME),
    (f1, "4 < 5: left moves", "the left wall is still lower", LW), (f2, "wall 4 − bar 3 = 1", "7 + 1 = 8", LIME),
    (g1, "4 < 5: left moves", "onto the tallest bar", LW), (g2, "new left wall: 6", "6 − 6 = 0, nothing to add", LIME),
    (h1, "6 > 5: right moves", "now the right wall is lower", LW), (h3, "wall 5 − bar 0 = 5", "8 + 5 = 13", LIME),
    (i1, "6 > 5: right moves", "onto the same bar", LW), (i2, "they meet: answer 13", "nothing is left between them", LIME)])
assert [x[5] for x in STEPS] == [2, 0, 2, 0, 3, 1, 0, 5, 0]

# ---------- The code ----------
C = card("One loop, two pointers")
src = source_lines("trap")
assert len(src) == 14 and "lwall < rwall" in "".join(t for t, _ in src[5][1])
q = [at(C, "each wall starts"), at(C, "while the pointers"), at(C, "compare the walls"), at(C, "if the left wall"), at(C, "step in"), at(C, "raise the wall"), at(C, "then add the wall"), at(C, "otherwise do the same"), at(C, "if the walls are equal")]
figs["Code"] = code_window(src, y0=6, lh=18, marks=[((2,), q[0], q[1]), ((4,), q[1], q[2]), ((5,), q[2], q[4]), ((6,), q[4], q[5]), ((7,), q[5], q[6]), ((8,), q[6], q[7]), ((9, 10, 11, 12), q[7], q[8]), ((5, 9), q[8], None)])

# ---------- The cost ----------
C = card("One pass, and two walls")
t_u = at(C, "just under twenty")
t_60 = at(C, "needed sixty")
t_mem = at(C, "but the big win")
t_2 = at(C, "we keep two walls")
t_40 = at(C, "instead of forty")
fast = 20_000 - 1
s = [txt(16, 26, "steps for 20,000 bars", 15, LW, "start", "fade", 0.2, True)]
for y, name, v, col, ink, t in ((40, "two pointers", fast, LIME, G, t_u), (88, "two lists", visits, CORAL, INK, t_60)):
    w = W * v / visits
    s.append(txt(16, y + 12, name, 13, MUT, "start", "fade", 0.3))
    s.append(f'<rect class="grow" style="--d:{t:.2f}s" x="16" y="{y + 19}" width="{w:g}" height="22" rx="4" fill="{col}"/>')
    s.append(txt(16 + w / 2, y + 35, f"{v:,}", 15, ink, cls="fade", d=t + 0.5, bold=True, code=True))
s.append(f'<line x1="16" y1="146" x2="344" y2="146" stroke="{MID}" stroke-width="2"/>')
s.append(txt(16, 172, "numbers kept in memory", 15, LW, "start", "fade", t_mem, True))
s.append(txt(16, 198, "two pointers", 13, MUT, "start", "fade", t_mem + 0.2))
s.append(f'<rect class="fade" style="--d:{t_2:.2f}s" x="16" y="205" width="1" height="22" fill="{LIME}"/>' + txt(26, 221, "2 walls", 15, LIME, "start", "fade", t_2, True, True))
s.append(txt(344, 221, "to scale: under 1 pixel", 12, MUT, "end", "fade", t_2 + 0.4))
s.append(txt(16, 246, "two lists", 13, MUT, "start", "fade", t_mem + 0.2))
s.append(f'<rect class="grow" style="--d:{t_40:.2f}s" x="16" y="253" width="{W}" height="22" rx="4" fill="{CORAL}"/>' + txt(180, 269, f"{kept:,}", 15, INK, cls="fade", d=t_40 + 0.5, bold=True, code=True))
figs["Cost"] = "\n".join(s)

# ---------- Watch out ----------
C = card("Raise the wall before")
t_step = at(C, "left steps onto")
t_still = at(C, "but its wall is")
t_neg = at(C, "is minus two")
t_away = at(C, "so it takes water")
t_same = at(C, "the same happens")
t_ret = at(C, "this bug returns")
t_fix = at(C, "raise the wall first and")
BUG = trap_measure_first_bug(BARS)
GOOD = [x[5] for x in STEPS]
assert BUG == [2, -2, 2, -2, 3, 1, -2, 5, -1] and sum(BUG) == 6 and sum(GOOD) == 13
M = Map(BARS[:4], 24, 48, 144, 27, gap=3)
s = [f'<rect x="19" y="144" width="196" height="3" rx="1.5" fill="{MID}"/>']
s += [M.unit(1, 0, 0.75) + M.unit(1, 1, 0.75) + txt(M.cx(1), M.top(1.5) + 6, "2", 18, G, bold=True, code=True)]
s += [M.bar(i, LW if i < 2 else MID) + M.val(i, LW if i < 2 else MUT) for i in range(4)]
s.append(show(M.bar(2) + M.val(2), t_step + 0.2))
s.append(g("fade", 0.1, walk(M.ptr(2, M.base + 23, "left"), [(t_step, -M.step)])))
s.append(show(f'<rect x="{M.x(2):g}" y="{M.top(4):g}" width="{M.w}" height="{2 * M.u}" rx="2" fill="{CORAL}"/>' + txt(M.cx(2), M.top(3) + 7, "−2", 20, INK, bold=True, code=True), t_neg, t_fix))
s.append(show(M.line(2, 0, 2, CORAL, 3), t_still, t_fix) + show(txt(M.x(0), M.top(2) - 9, "old wall 2", 13, CORAL, "start", bold=True), t_still, t_fix))
s.append(show(M.line(4, 2, 3, LIME, 3) + txt(M.xr(1) - 2, M.top(4) + 5, "wall 4", 14, LIME, "end", bold=True), t_fix))
s.append(swap_text(284, 82, ["2 − 4 = −2", "4 − 4 = 0"], [t_neg, t_fix + 0.5], fs=18, fills=[CORAL, LIME]))
s.append(show(txt(284, 106, "takes water away", 13, CORAL, bold=True), t_away, t_fix))
s.append(show(txt(284, 106, "raise, then add", 13, LIME, bold=True), t_fix + 0.5))
s.append(txt(12, 221, "bug", 13, CORAL, "start", "fade", t_same, True) + txt(12, 259, "fixed", 13, LIME, "start", "fade", t_fix, True))
for k in range(9):
    x = 48 + 28 * k
    s.append(cell(x, 204, 26, 26, str(BUG[k]).replace("-", "−"), "bad" if BUG[k] < 0 else "panel", 13, "pop", t_same + 0.12 * k))
    s.append(cell(x, 242, 26, 26, GOOD[k], "panel" if GOOD[k] or BUG[k] >= 0 else "hit", 13, "pop", t_fix + 0.06 * k))
s.append(txt(350, 222, "= 6", 16, CORAL, "end", "fade", t_ret, True, True) + txt(350, 260, "= 13", 16, LIME, "end", "fade", t_fix + 0.7, True, True))
s.append(txt(174, 287, "water added at each of the 9 steps", 13, MUT, cls="fade", d=t_same))
figs["RaiseFirst"] = "\n".join(s)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(synced to the narration)" if NARRATED else "(estimated timings)")
