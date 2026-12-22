"""Generate the lc-largest-rectangle-in-histogram short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-largest-rectangle-in-histogram/figures.py src/components/shorts/figures/lc-largest-rectangle-in-histogram
Walk timings come from public/shorts/<slug>/audio/manifest.json when it exists;
before narration they are estimated from word positions.
"""
import json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (events, largest_every_range, largest_rectangle, largest_stretch, largest_width_bug,  # noqa: E402
                      stretch_all, stretch_steps)

OUT = sys.argv[1]
SLUG = "lc-largest-rectangle-in-histogram"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

BARS = [3, 1, 4, 5, 3, 6, 2]
N = len(BARS)
STRETCH = stretch_all(BARS)
EVENTS = events(BARS)
assert largest_rectangle(BARS) == largest_stretch(BARS) == largest_every_range(BARS) == 12
assert STRETCH[4] == (2, 5, 12)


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


KW = {"def", "for", "in", "return", "if", "while", "and", "not"}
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


def code_window(lines, y0=10, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    h = len(lines) * lh + 34
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            hd = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
            out.append(f'<rect class="fade" style="--d:{hd:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


# ---------- the row of bars ----------
class Hist:
    """Bars standing on `base`, `u` pixels per unit of height. Values sit under the bars."""
    def __init__(self, vals, x0, step, base, u, gap=2, fs=15):
        self.v, self.x0, self.step, self.base, self.u, self.w, self.fs = vals, x0, step, base, u, step - gap, fs

    def x(self, i):
        return self.x0 + i * self.step

    def cx(self, i):
        return self.x(i) + self.w / 2

    def top(self, h):
        return self.base - h * self.u

    def bar(self, i, state="on"):
        fill = {"on": LW, "off": MID, "hit": LIME, "bad": CORAL}.get(state)
        h = self.v[i]
        if h == 0:
            return ""
        if state == "todo":
            return (f'<rect x="{self.x(i) + 1:g}" y="{self.top(h) + 1:g}" width="{self.w - 2:g}" height="{h * self.u - 1:g}" rx="2" '
                    f'fill="{P}" stroke="{MID}" stroke-width="2" stroke-dasharray="5 4"/>')
        return f'<rect x="{self.x(i):g}" y="{self.top(h):g}" width="{self.w:g}" height="{h * self.u:g}" rx="2" fill="{fill}"/>'

    def val(self, i, fill=LW):
        return txt(self.cx(i), self.base + self.fs + 3, str(self.v[i]), self.fs, fill, bold=True, code=True)

    def floor(self, n=None):
        n = n or len(self.v)
        return f'<rect x="{self.x0 - 6:g}" y="{self.base:g}" width="{n * self.step + 10:g}" height="3" rx="1.5" fill="{MID}"/>'

    def all(self, state="on"):
        return self.floor() + "".join(self.bar(i, state) + self.val(i) for i in range(len(self.v)))

    def rect(self, l, r, h, fill=LIME, op=0.85, stroke=None, dash=False):
        """The rectangle over bars l..r, h tall."""
        s = f' stroke="{stroke or fill}" stroke-width="2.5"' + (' stroke-dasharray="6 4"' if dash else "")
        return (f'<rect x="{self.x(l):g}" y="{self.top(h):g}" width="{self.x(r) + self.w - self.x(l):g}" height="{h * self.u:g}" rx="2" '
                f'fill="{fill}" fill-opacity="{op}"{s}/>')

    def wall(self, side, i, h):
        """A coral wall at the edge of the rectangle, on the side of the bar (i) that stops it."""
        x = self.x(i) + self.w + 1 if side == "left" else self.x(i) - 1
        return f'<path d="M{x:g} {self.top(h) - 8:g} V{self.base + 1:g}" fill="none" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>'

    def ptr(self, i, y):
        return f'<path d="M{self.cx(i):g} {y:g} l-8 12 h16 z" fill="{LIME}"/>'


figs = {}

# ---------- Cover ----------
H = Hist(BARS, 19, 46, 226, 29)
figs["Cover"] = "\n".join([
    H.all(),
    g("fade", 0.6, H.rect(2, 5, 3, op=0.95)),
    g("pop", 1.0, txt((H.x(2) + H.x(6)) / 2 - 1, H.top(1.5) + 13, "12", 38, G, bold=True, code=True)),
    caption("The biggest rectangle has area 12.", 1.3, y=276),
])

# ---------- The problem: fit inside ----------
C = card("Fit a rectangle")
t_wide = at(C, "every bar is one wide")
t_over = at(C, "over the four")
t_tall = at(C, "it can be four tall")
t_two = at(C, "that is two wide")
t_area = at(C, "so the area is eight")
t_push = at(C, "push it over")
t_out = at(C, "and it sticks out")
H = Hist(BARS, 19, 46, 216, 28)
fi = [H.floor()]
fi += [g("up", 0.2 + 0.12 * i, H.bar(i) + H.val(i)) for i in range(N)]
fi.append(show(f'<path d="M{H.x(0):g} {H.top(3) - 10:g} v-6 h{H.w:g} v6" fill="none" stroke="{MUT}" stroke-width="2"/>' + txt(H.cx(0) + 2, H.top(3) - 23, "1 wide", 13, MUT, bold=True), t_wide, t_over))
fi.append(show(H.rect(2, 3, 4), t_over + 0.3))
fi.append(show(f'<path d="M{H.x(2) - 6:g} {H.top(4):g} h-7 V{H.base - 2:g} h7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
               + txt(H.x(2) - 30, H.top(2) + 4, "4", 17, LIME, bold=True, code=True), t_tall, t_push))
fi.append(show(f'<path d="M{H.x(2):g} {H.top(5) - 8:g} v-7 H{H.x(3) + H.w:g} v7" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
               + txt(H.x(3) - 1, H.top(5) - 21, "2", 17, LIME, bold=True, code=True), t_two, t_push))
grow_ = H.rect(4, 4, 4, CORAL, 0.35, CORAL, True)
fi.append(show(grow_, t_push))
fi.append(g("fade", t_out, g("shake", t_out, f'<rect x="{H.x(4):g}" y="{H.top(4):g}" width="{H.w:g}" height="{H.u}" rx="2" fill="{CORAL}"/>'
            + txt(H.cx(4), H.top(3) - 8, "✗", 18, INK, bold=True))))
fi.append(show(f'<path d="M{H.cx(4):g} 42 V{H.top(4) - 6:g}" stroke="{CORAL}" stroke-width="2"/>' + txt(H.cx(4), 36, "sticks out", 13, CORAL, bold=True), t_out + 0.2))
fi.append(g("pop", t_area, txt(180, 270, "4 tall × 2 wide = 8", 18, LIME, bold=True, code=True)))
figs["FitInside"] = "\n".join(fi)

# ---------- The problem: tall against wide ----------
C = card("Neither the tallest")
tr = [at(C, "the tallest bar"), at(C, "the whole row"), at(C, "in between")]
tv = [at(C, "so its area is six"), at(C, "down to seven", 2), at(C, "gives twelve", 1)]
H = Hist(BARS, 19, 46, 168, 24, fs=14)
to = [H.all()]
for k, (l, r, h) in enumerate([(5, 5, 6), (0, 6, 1), (2, 5, 3)]):
    to.append(show(H.rect(l, r, h, op=0.95), tr[k], tr[k + 1] - 0.1 if k < 2 else None))
rows = [("tallest", "6 tall × 1 wide = 6"), ("widest", "1 tall × 7 wide = 7"), ("best", "3 tall × 4 wide = 12")]
for k, (a, b) in enumerate(rows):
    y = 218 + k * 27
    col = LIME if k == 2 else LW
    if k == 2:
        to.append(show(f'<rect x="28" y="{y - 19}" width="304" height="27" rx="6" fill="none" stroke="{LIME}" stroke-width="1.5"/>', tv[2]))
    to.append(txt(42, y, a, 15, LIME if k == 2 else MUT, "start", "fade", tr[k], True))
    to.append(txt(318, y, b, 16, col, "end", "fade", tv[k], True, True))
figs["TradeOff"] = "\n".join(to)

# ---------- The rules ----------
C = card("Up to a hundred thousand")
tt = [at(C, "with that many bars"), at(C, "a bar can have height zero"), at(C, "and the order is fixed")]
t_no = at(C, "and no rectangle gets")
rl = []
for k, (a, b, col, d2) in enumerate([("1 to 100,000 bars", "every pair: billions of steps", CORAL, at(C, "takes billions")),
                                     ("height 0 to 10,000", "a zero splits the row", LIME, t_no),
                                     ("the order is fixed", "no moving, no sorting", LIME, at(C, "you cannot move"))]):
    y = 8 + k * 94
    rl.append(g("up", tt[k], f'<rect x="8" y="{y}" width="344" height="86" rx="12" fill="{P}"/>' + txt(24, y + 34, a, 15, LW, "start", bold=True)))
    rl.append(txt(24, y + 62, b, 13, col, "start", "fade", d2, True))
h1 = Hist([2, 3, 1, 4, 2, 5, 3], 232, 15, 78, 10, gap=1)
rl.append(g("fade", tt[0] + 0.3, "".join(h1.bar(i) for i in range(7))))
h2 = Hist([4, 5, 4, 0, 5, 4, 3], 232, 15, 172, 10, gap=1)
rl.append(g("fade", tt[1] + 0.3, "".join(h2.bar(i) for i in range(7))))
rl.append(g("fade", t_no, h2.rect(0, 2, 4) + h2.rect(4, 5, 4) + f'<rect x="{h2.x(3)}" y="169" width="14" height="3" fill="{CORAL}"/>' + txt(h2.cx(3), 164, "0", 13, CORAL, bold=True, code=True)))
h3 = Hist([5, 1, 5], 250, 26, 266, 10)
rl.append(g("fade", tt[2] + 0.3, "".join(h3.bar(i) for i in range(3))))
rl.append(show(f'<path d="M{h3.cx(0):g} 212 V207 H{h3.cx(2):g} V212" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
               f'<circle cx="{h3.cx(1):g}" cy="207" r="9" fill="{CORAL}"/>' + txt(h3.cx(1), 212, "✗", 12, INK, bold=True), at(C, "you cannot move")))
figs["Rules"] = "\n".join(rl)

# ---------- Think first: it touches a bar top ----------
C = card("How tall can the best")
t_this = at(C, "this rectangle is")
t_room = at(C, "it has room")
t_raise = at(C, "raise it")
t_touch = at(C, "until it touches")
t_grow = at(C, "the area grows")
t_always = at(C, "so the best rectangle")
t_how = at(C, "how many heights")
H = Hist(BARS, 19, 46, 206, 27)
tp = [H.all()]
# the rectangle rises: its upper part slides up from behind the lower part
tp.append(show(H.rect(2, 5, 2, op=1), t_this))
strip = f'<rect x="{H.x(2):g}" y="{H.top(3):g}" width="{H.x(5) + H.w - H.x(2):g}" height="{H.u * 1.5:g}" rx="2" fill="{LIME}" stroke="{LIME}" stroke-width="2.5"/>'
tp.append(g("fade", t_raise, f'<g class="move" style="--d:{t_raise + 0.1:.2f}s;--dy:{H.u}px">{strip}</g>'))
mid = (H.x(2) + H.x(5) + H.w) / 2
tp.append(show(f'<path d="M{H.cx(2):g} {H.top(2) - 6:g} v-15 m-5 6 l5 -6 l5 6 M{H.cx(5):g} {H.top(2) - 6:g} v-15 m-5 6 l5 -6 l5 6" fill="none" stroke="{G}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>', t_room, t_raise))
tp.append(show(f'<path d="M{H.x(4) - 4:g} {H.top(3):g} H{H.x(4) + H.w + 4:g}" stroke="{CORAL}" stroke-width="5" stroke-linecap="round"/>', t_touch))
tp.append(show(f'<path d="M{H.cx(4):g} 38 V{H.top(3) - 6:g}" stroke="{CORAL}" stroke-width="2"/>' + txt(H.cx(4), 31, "touches", 13, CORAL, bold=True), t_touch + 0.2))
tp.append(swap_text(mid, H.top(1) + 6, ["2 × 4 = 8", "3 × 4 = 12"], [t_this + 0.3, t_grow], fs=20, fills=[G, G]))
# every bar top is a candidate
for i in range(N):
    tp.append(show(f'<path d="M{H.x(i) + 3:g} {H.top(BARS[i]):g} h{H.w - 6:g}" stroke="{CORAL}" stroke-width="5" stroke-linecap="round"/>', t_always + 0.9 + 0.15 * i))
tp.append(caption("It always touches the top of a bar.", t_always, y=252, color=LIME))
tp.append(caption("How many heights are worth trying?", t_how, y=280, color=LW))
figs["TouchTop"] = "\n".join(tp)

# ---------- Think first: how wide ----------
C = card("How wide can one bar")
t_take = at(C, "take the bar")
t_left = at(C, "to the left")
t_stopl = at(C, "so stop")
t_right = at(C, "to the right")
t_three = at(C, "then comes a three")
t_stopr = at(C, "so stop", nth=2)
t_walls = at(C, "call those two")
t_what = at(C, "what makes")
H = Hist(BARS, 19, 46, 206, 27)
tw = [H.all()]
tw.append(show(H.rect(2, 2, 4, op=0.95), t_take))
tw.append(show(f'<path d="M12 {H.top(4):g} H348" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 5"/>', t_take + 0.6))
tw.append(txt(14, H.top(4) - 8, "height 4", 13, LIME, "start", "fade", t_take + 0.6, True))
tw.append(show(ring(H.x(1), H.top(1), H.w, H.u, CORAL), t_left, t_stopl))
tw.append(show(H.wall("left", 1, 4), t_stopl))
tw.append(show(H.rect(3, 3, 4, op=0.95), t_right + 0.6))
tw.append(show(ring(H.x(4), H.top(3), H.w, 3 * H.u, CORAL), t_three, t_stopr))
tw.append(show(H.wall("right", 4, 4), t_stopr))
for i, a in ((1, "start"), (4, "start")):
    tw.append(g("pop", t_walls + (0.3 if i == 4 else 0), f'<rect x="{H.cx(i) - 22:g}" y="{H.base + 24}" width="44" height="20" rx="6" fill="{CORAL}"/>' + txt(H.cx(i), H.base + 38, "wall", 13, INK, bold=True)))
tw.append(caption("What makes a bar a wall?", t_what, y=280, color=LW))
figs["TwoWalls"] = "\n".join(tw)

# ---------- The obvious way: stretch every bar ----------
C = card("Stretch every bar")
ts = [at(C, "the first three gets"), at(C, "the one spans"), at(C, "the four gets"), at(C, "and the five gets"), at(C, "the next three covers"), at(C, "the six gets"), at(C, "and the two gets")]
t_best = at(C, "the best is twelve")
H = Hist(BARS, 19, 46, 184, 25, fs=14)
sa = [H.all()]
for i, (l, r, a) in enumerate(STRETCH):
    end = ts[i + 1] - 0.08 if i < N - 1 else t_best - 0.1
    h = BARS[i]
    # own bar first, then one column at a time outward, then the walls
    order = sorted((j for j in range(l, r + 1) if j != i), key=lambda j: abs(j - i))
    parts = [show(H.rect(i, i, h, op=1), ts[i])]
    pace = min(0.16, 0.7 / max(1, len(order)))
    for k, j in enumerate(order):
        a1, b1 = min(i, j), max(i, j)
        parts.append(show(H.rect(j, j, h, op=0.8), ts[i] + 0.25 + pace * k))
    tw_ = ts[i] + 0.3 + pace * len(order)
    if l > 0:
        parts.append(show(H.wall("left", l - 1, h), tw_))
    if r < N - 1:
        parts.append(show(H.wall("right", r + 1, h), tw_))
    sa.append(g("out", end, "".join(parts)))
    sa.append(show(cell(H.x(i), 216, H.w, 32, a, "on" if i != 4 else "on", 16, "pop", tw_), 0.1))
sa.append(txt(14, 24, "stretch, then multiply", 13, MUT, "start", "fade", 0.3))
sa.append(show(H.rect(2, 5, 3, op=0.95), t_best))
sa.append(g("pop", t_best, cell(H.x(4), 216, H.w, 32, 12, "hit", 16)))
sa.append(caption("7 bars, 7 rectangles. Best: 12", t_best, y=280))
figs["StretchAll"] = "\n".join(sa)

# ---------- The obvious way: its cost ----------
C = card("Equal bars make every")
t_pic = at(C, "picture seven")
t_every = at(C, "so every bar walks")
t_hund = at(C, "with a hundred thousand")
t_ten = at(C, "about ten billion")
t_again = at(C, "we check the same")
assert stretch_steps([4] * 7) == 42 and 100_000 * 99_999 == 9_999_900_000
H = Hist([4] * 7, 19, 46, 82, 16, fs=14)
sc = [g("fade", t_pic, H.all())]
gap = max(0.3, (t_hund - 0.3 - t_every) / 7)
for i in range(7):
    y = 114 + i * 13
    d = t_every + gap * i
    sc.append(show(f'<circle cx="{H.cx(i):g}" cy="{y}" r="5" fill="{LIME}"/>', d))
    for j in ([H.cx(0)] if i else []):
        sc.append(f'<path class="draw" style="--d:{d + 0.1:.2f}s" pathLength="1" d="M{H.cx(i) - 6:g} {y} H{j:g}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>')
    if i < 6:
        sc.append(f'<path class="draw" style="--d:{d + 0.1:.2f}s" pathLength="1" d="M{H.cx(i) + 6:g} {y} H{H.cx(6):g}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>')
sc.append(txt(180, 219, "7 bars: 42 steps", 14, MUT, cls="fade", d=t_hund - 0.4, bold=True))
sc.append(txt(180, 246, "100,000 bars: about 10,000,000,000", 16, CORAL, cls="fade", d=t_ten, bold=True))
sc.append(caption("Every walk repeats the last one.", t_again, y=280, color=LW))
figs["StretchCost"] = "\n".join(sc)


# ---------- the stack ----------
def pile(x1, x2, ytop, ybot, d=0.1):
    return f'<path class="fade" style="--d:{d:.2f}s" d="M{x1} {ytop} V{ybot} H{x2} V{ytop}" fill="none" stroke="{MID}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'


def item(h, cx_, y, u=9, hgt=26):
    w = 22 + u * h
    return f'<rect x="{cx_ - w / 2:g}" y="{y:g}" width="{w:g}" height="{hgt}" rx="6" fill="{LW}"/>' + txt(cx_, y + 18, str(h), 15, G, bold=True, code=True)


# ---------- The key idea, and the left wall: a small example, 1 3 5 then 2 ----------
SMALL = [1, 3, 5, 2]
SEV = [e for e in events(SMALL) if e[0] == "pop"][:2]
assert [(e[1], e[2], e[3], e[4], e[5]) for e in SEV] == [(2, 1, 3, 1, 5), (1, 0, 3, 2, 6)]
SH = Hist(SMALL, 20, 50, 200, 28)
SCX, SY0 = 290, 170


def small_y(k):
    return SY0 - 31 * k


C = card("Keep the open bars")
t_open = [at(C, "one three and five", 0), at(C, "one three and five", 1), at(C, "one three and five", 3)]
t_rise = at(C, "and their heights rise")
t_two = at(C, "now two arrives")
t_c5 = at(C, "for five and")
t_c3 = at(C, "for three so")
t_both = at(C, "so both close")
t_stay = at(C, "one stays open")
t_pat = at(C, "this is the monotonic")
ki = [SH.floor()] + [SH.bar(i, "todo") + SH.val(i, MUT) for i in range(4)]
ki.append(pile(238, 342, 98, 202))
ki.append(txt(SCX, 222, "stack: open bars", 13, MUT, bold=True))
for i in range(3):
    ki.append(show(SH.bar(i), t_open[i]))
    el = fly(item(SMALL[i], SCX, small_y(i)), t_open[i] + 0.15, SH.cx(i) - SCX, SH.top(SMALL[i] / 2) - small_y(i) - 13)
    ki.append(g("out", t_both + (0 if i == 2 else 0.4), el) if i else el)
ki.append(g("out", t_both, f'<path class="draw" style="--d:{t_rise:.2f}s" pathLength="1" d="M{SH.cx(0):g} {SH.top(1) - 12:g} L{SH.cx(1):g} {SH.top(3) - 12:g} L{SH.cx(2):g} {SH.top(5) - 12:g}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
            + txt(SH.cx(0) + 2, SH.top(4), "rising", 14, LIME, cls="fade", d=t_rise + 0.2, bold=True)))
ki.append(show(SH.bar(3, "bad"), t_two))
ki.append(show(txt(SH.cx(3), SH.top(2) - 26, "right", 13, CORAL, bold=True) + txt(SH.cx(3), SH.top(2) - 11, "wall", 13, CORAL, bold=True), t_two + 0.6))
ki.append(show(ring(SH.x(2), SH.top(5), SH.w, 5 * SH.u, CORAL, 2.5), t_c5, t_both + 0.2))
ki.append(show(ring(SH.x(1), SH.top(3), SH.w, 3 * SH.u, CORAL, 2.5), t_c3, t_both + 0.6))
for i in (2, 1):
    d = t_both + (0.1 if i == 2 else 0.5)
    ki.append(show(SH.bar(i, "off") + txt(SH.cx(i), SH.top(1), "closed", 12, MUT, bold=True), d))
ki.append(show(ring(SH.x(0), SH.top(1), SH.w, SH.u, LIME, 2.5) , t_stay))
ki.append(show(txt(SH.cx(0), SH.base - 9, "open", 12, G, bold=True), t_stay))
ki.append(caption("A shorter bar closes the taller ones.", t_both, y=252, color=LW))
ki.append(caption("Monotonic stack", t_pat, y=282, fs=17))
figs["KeyIdea"] = "\n".join(ki)

C = card("The left wall is the next")
t5 = at(C, "five closes first")
tu3 = at(C, "under it on the stack")
ta5 = at(C, "one wide area")
t3 = at(C, "then three closes")
tu1 = at(C, "under it is one")
tbt = at(C, "the five between them")
tst = at(C, "so it still counts")
ta6 = at(C, "two wide area")
lw = [SH.floor()] + [SH.bar(i) + SH.val(i) for i in range(3)] + [SH.bar(3, "bad") + SH.val(3)]
lw.append(pile(238, 342, 98, 202))
lw.append(txt(SCX, 222, "stack", 13, MUT, bold=True))
lw.append(item(1, SCX, small_y(0)))
lw.append(g("out", t3 + 0.2, item(3, SCX, small_y(1))))
lw.append(g("out", t5 + 0.3, item(5, SCX, small_y(2))))
# five
lw.append(show(SH.rect(2, 2, 5, op=0.95) + SH.wall("right", 3, 5), t5, t3 - 0.1))
lw.append(show(SH.wall("left", 1, 5), tu3 + 0.7, t3 - 0.1))
lw.append(show(ring(SCX - 24.5, small_y(1), 49, 26, CORAL, 2.5) + txt(SCX, small_y(1) - 12, "left wall", 13, CORAL, bold=True), tu3, t3 - 0.1))
# three
lw.append(show(SH.bar(2, "off"), t3 - 0.1))
lw.append(show(SH.rect(1, 1, 3, op=0.95), t3, None))
lw.append(show(SH.wall("right", 3, 3), t3))
lw.append(show(SH.wall("left", 0, 3), tu1 + 0.3))
lw.append(show(ring(SCX - 15.5, small_y(0), 31, 26, CORAL, 2.5) + txt(SCX, small_y(0) - 12, "left wall", 13, CORAL, bold=True), tu1))
lw.append(show(txt(SH.cx(2), SH.top(5) - 10, "gone, but taller", 13, MUT, bold=True), tbt))
lw.append(show(SH.rect(2, 2, 3, op=0.95), tst))
lw.append(swap_text(125, 252, ["5 tall × 1 wide = 5", "3 tall × 2 wide = 6"], [ta5, ta6], fs=16, fills=[LIME, LIME]))
lw.append(caption("Width: everything between the two walls.", ta6 + 0.8, y=282, color=LW, fs=14))
figs["LeftWall"] = "\n".join(lw)

# ---------- The walk: four cards with one layout ----------
WB = Hist(BARS + [0], 12, 31, 176, 23, fs=14)
WCX = 309
AXY = 198


def wy(k):
    return 176 - 30 * k


def walk_card(seen, stack0, best0, steps, ptr0, ans_at=None, slow=None, extra=()):
    """seen: bars already read; stack0: open bars at the start.
    steps: (event, time, panel lines) in order, events straight from solution.events().
    slow: one bar whose rectangle builds up in stages: (bar, t right wall, t left wall, t area).
    extra: more (time, panel lines)."""
    out = [WB.floor(8 if any(e[1] == 7 for e, *_ in steps if e[0] == "arrive") else 7)]
    stack = list(stack0)
    out += [WB.bar(i, "todo") + WB.val(i, MUT) for i in range(N)]
    out += [WB.bar(i, "on" if i in stack0 else "off") + WB.val(i) for i in range(seen)]
    out.append(pile(268, 350, 106, 206))
    out.append(txt(WCX, 98, "stack", 13, MUT, bold=True))
    pop_t = {e[1]: t for e, t, _ in steps if e[0] == "pop"}
    layer, rects = [], []
    for k, i in enumerate(stack0):
        el = item(BARS[i], WCX, wy(k), 8)
        layer.append(g("out", pop_t[i] + 0.25, el) if i in pop_t else el)
    arr, bests, btimes = [], [str(best0)], [0.2]
    times = [t for _, t, _ in steps]
    for n, (e, t, _) in enumerate(steps):
        nxt = times[n + 1] - 0.1 if n + 1 < len(steps) else (ans_at - 0.1 if ans_at else None)
        if e[0] == "arrive":
            i = e[1]
            arr.append((i, t))
            if i < N:
                out.append(show(WB.bar(i) + WB.val(i), t))
            else:
                out.append(show(txt(WB.cx(7), WB.base - 8, "0", 15, CORAL, bold=True, code=True)
                                + f'<rect x="{WB.x(7):g}" y="{WB.base - 3:g}" width="{WB.w}" height="4" fill="{CORAL}"/>', t))
        elif e[0] == "push":
            i, st = e[1], e[2]
            k = len(st) - 1
            stack.append(i)
            el = fly(item(BARS[i], WCX, wy(k), 8), t, WB.cx(i) - WCX, WB.top(BARS[i] / 2) - wy(k) - 13)
            layer.append(g("out", pop_t[i] + 0.25, el) if i in pop_t else el)
        else:
            _, i, l, r, w, a, b = e
            assert stack.pop() == i
            if not (slow and slow[0] == i):
                out.append(show(WB.bar(i, "off"), t))
            body = WB.rect(l + 1, r - 1, BARS[i], op=0.95) + WB.wall("right", r, BARS[i])
            if l >= 0:
                body += WB.wall("left", l, BARS[i])
            tb = t + 0.7
            if slow and slow[0] == i:
                _, tr_, tl_, ta_ = slow
                body = show(WB.rect(i, i, BARS[i], op=0.95), t) + show(WB.wall("right", r, BARS[i]), tr_) + show(WB.wall("left", l, BARS[i]), tl_)
                body += "".join(show(WB.rect(j, j, BARS[i], op=0.95), tr_ + 0.2) for j in range(i + 1, r))
                body += "".join(show(WB.rect(j, j, BARS[i], op=0.95), tl_ + 0.3 + 0.2 * k) for k, j in enumerate(range(i - 1, l, -1)))
                body += show(WB.rect(l + 1, r - 1, BARS[i], op=0.95), ta_)
                out.append(show(WB.bar(i, "off"), t))
                rects.append(show(ring(WCX - 11 - 4 * BARS[l], wy(len(stack) - 1), 22 + 8 * BARS[l], 26, CORAL, 2.5), tl_, nxt))
                rects.append(g("out", nxt, body))
                tb = ta_ + 0.3
            else:
                rects.append(show(body, t, nxt))
            if str(b) != bests[-1]:
                bests.append(str(b))
                btimes.append(tb)
    out += rects + layer
    last = arr[-1][0]
    path_ = arr if ptr0 is None else [(ptr0, 0)] + arr
    hops = [(t - 0.2, -WB.step * (i - p)) for (p, _), (i, t) in zip(path_, path_[1:])]
    out.append(g("fade", arr[0][1] - 0.2 if ptr0 is None else 0.1, walk(WB.ptr(last, AXY), hops)))
    out.append(txt(WCX, 24, "best", 13, MUT, bold=True))
    out.append(swap_text(WCX, 54, bests, btimes, fs=26, fills=[LW] * (len(bests) - 1) + [LIME if len(bests) > 1 else LW]))
    out.append(panel(8, 222, 344, 66, 0.2))
    msgs = sorted([(t, m) for _, t, m in steps if m] + list(extra))
    out.append(swap_text(180, 249, [m[0] for _, m in msgs], [t for t, _ in msgs], fs=17, fills=[LIME if "=" in m[0] else LW for _, m in msgs]))
    out.append(swap_text(180, 274, [m[1] for _, m in msgs], [t for t, _ in msgs], fs=13, fills=[MUT] * len(msgs)))
    return out


def popmsg(e, note=None):
    _, i, l, r, w, a, b = e
    lw_ = str(BARS[l]) if l >= 0 else "none"
    rw = str(BARS[r]) if r < N else "0"
    return (f"close {BARS[i]}: {BARS[i]} × {w} = {a}", note or f"left wall {lw_} · right wall {rw}")


E1 = [e for e in EVENTS[:9]]
C = card("Three closes early")
tt = [at(C, "three goes on") - 0.5, at(C, "three goes on") + 0.3, at(C, "one arrives"), at(C, "so three closes"), at(C, "push one"),
      at(C, "four is taller"), at(C, "push it"), at(C, "five is taller"), at(C, "push it", nth=2)]
assert [e[0] for e in E1] == ["arrive", "push", "arrive", "pop", "push", "arrive", "push", "arrive", "push"]
ms = [None, ("push 3", "nothing is open yet"), ("1 arrives", "shorter than 3"), popmsg(E1[3]), ("push 1", "1 can reach back to the start"),
      ("4 arrives", "taller than 1, nothing closes"), ("push 4", ""), ("5 arrives", "taller than 4, nothing closes"), ("push 5", "1, 4, 5 are open and rising")]
figs["WalkRise"] = "\n".join(walk_card(0, [], 0, list(zip(E1, tt, ms)), None))

E2 = EVENTS[9:15]
C = card("One short bar closes")
assert [e[0] for e in E2] == ["arrive", "pop", "pop", "push", "arrive", "push"]
t4 = at(C, "four closes next")
tt = [at(C, "now the second three"), at(C, "five closes"), t4, at(C, "push three"), at(C, "then push six") - 0.15, at(C, "then push six") + 0.35]
ms = [("3 arrives", "shorter than 5 and 4"), popmsg(E2[1]), popmsg(E2[2]), ("push 3", "1 is shorter, so it stays"), ("6 arrives", "taller than 3"), ("push 6", "1, 3, 6 are open and rising")]
w2 = walk_card(4, [1, 2, 3], 3, list(zip(E2, tt, ms)), 3)
t_stop2 = at(C, "one is shorter")
w2.append(show(ring(WCX - 15, wy(0), 30, 26, LIME, 2.5), t_stop2, tt[3]))
figs["WalkClose"] = "\n".join(w2)

E3 = EVENTS[15:19]
C = card("The three reaches")
assert [e[0] for e in E3] == ["arrive", "pop", "pop", "push"]
t3c = at(C, "now the three closes")
tt = [at(C, "two arrives"), at(C, "six closes"), t3c, at(C, "then push two")]
ms = [("2 arrives", "shorter than 6 and 3"), popmsg(E3[1]), None, ("push 2", "1 and 2 are open")]
tr3, tl3, tw3, ta3 = at(C, "its right wall"), at(C, "under it on the stack"), at(C, "four bars stand"), at(C, "three times four")
figs["WalkBest"] = "\n".join(walk_card(6, [1, 4, 5], 8, list(zip(E3, tt, ms)), 5, slow=(4, tr3, tl3, ta3), extra=[
    (t3c, ("close 3", "find its two walls")), (tr3, ("right wall: 2", "the bar that just arrived")),
    (tl3, ("left wall: 1", "the next bar down on the stack")), (tw3, ("4 bars between", "4 and 5 are closed, but taller")),
    (ta3, popmsg(E3[2], "new best"))]))

E4 = EVENTS[19:]
C = card("A zero bar closes")
assert [e[0] for e in E4] == ["arrive", "pop", "pop"]
t_ans = at(C, "the answer is twelve")
t_open4 = at(C, "one and two are still")
tt = [at(C, "so add a pretend"), at(C, "two closes"), at(C, "one closes last")]
ms = [("add a bar of height 0", "shorter than every open bar"), popmsg(E4[1]), popmsg(E4[2], "no left wall: it spans the row")]
w4 = walk_card(7, [1, 6], 12, list(zip(E4, tt, ms)), 6, ans_at=t_ans, extra=[
    (t_open4, ("1 and 2 are open", "no more bars to close them")), (t_ans, ("answer = 12", "the best rectangle: 3 × 4"))])
w4.append(show(WB.rect(2, 5, 3, op=0.95), t_ans))
figs["WalkEnd"] = "\n".join(w4)

# ---------- The code ----------
C = card("One loop finds")
SRC_LINES = source_lines("largest_rectangle")
marks = [(3, at(C, "add the zero")), (4, at(C, "while the top")), (5, at(C, "pop it")), (6, at(C, "the new top")), (7, at(C, "the width is")), (9, at(C, "then push"))]
cd = [code_window(SRC_LINES, y0=6, fs=13, lh=22)]
# the highlight bars go under the text: draw them before it, one line at a time
hl = []
for k, (ln, t) in enumerate(marks):
    y = 6 + 44 + ln * 22
    bar_ = f'<rect x="14" y="{y - 15}" width="332" height="21" rx="4" fill="{MID}"/>'
    hl.append(show(bar_, t, marks[k + 1][1] if k + 1 < len(marks) else None))
first = cd[0].index("<text")
figs["Code"] = cd[0][:first] + "\n".join(hl) + "\n" + cd[0][first:]

# ---------- The cost ----------
C = card("Each bar goes on once")
t_h = at(C, "so a hundred thousand")
t_two_ = at(C, "about two hundred")
t_not = at(C, "not ten billion")
t_mem = at(C, "the price is memory")
t_only = at(C, "if the bars only rise")
W = 328
FULL, FAST = 9_999_900_000, 200_000
co = [txt(16, 24, "steps for 100,000 equal bars", 14, LW, "start", "fade", t_h, True)]
co.append(txt(16, 54, "stretch every bar", 13, MUT, "start", "fade", t_h + 0.3))
co.append(f'<rect class="grow" style="--d:{t_not:.2f}s" x="16" y="62" width="{W}" height="24" rx="5" fill="{CORAL}"/>')
co.append(txt(180, 80, "about 10,000,000,000", 15, INK, cls="fade", d=t_not + 0.5, bold=True, code=True))
co.append(txt(16, 114, "rising stack", 13, MUT, "start", "fade", t_h + 0.3))
co.append(f'<rect class="fade" style="--d:{t_two_:.2f}s" x="16" y="122" width="{max(1, W * FAST / FULL):g}" height="24" fill="{LIME}"/>')
co.append(txt(26, 140, "about 200,000", 15, LIME, "start", "fade", t_two_, True, True))
co.append(txt(344, 140, "to scale: under 1 pixel", 12, MUT, "end", "fade", t_two_ + 0.4))
co.append(f'<line class="fade" style="--d:{t_mem:.2f}s" x1="16" y1="164" x2="344" y2="164" stroke="{MID}" stroke-width="2"/>')
co.append(txt(16, 188, "extra memory: the stack", 14, LW, "start", "fade", t_mem, True))
R = Hist([1, 2, 3, 4, 5], 24, 28, 268, 13)
co.append(show(R.floor(), t_only))
for i in range(5):
    co.append(show(R.bar(i), t_only + 0.2 * i))
    co.append(fly(f'<rect x="{270 - (16 + 8 * (i + 1)) / 2 * 1.4:g}" y="{252 - 15 * i}" width="{(16 + 8 * (i + 1)) * 1.4:g}" height="12" rx="4" fill="{LW}"/>', t_only + 0.2 * i + 0.3, R.cx(i) - 270, 0))
co.append(pile(224, 316, 184, 268, t_only))
co.append(txt(270, 287, "all still open", 13, MUT, cls="fade", d=t_only + 1.2, bold=True))
co.append(txt(92, 287, "only rising", 13, MUT, cls="fade", d=t_only, bold=True))
figs["Cost"] = "\n".join(co)

# ---------- Watch out: the width ----------
C = card("Do not measure")
assert largest_width_bug(BARS) == 8
t_w3 = at(C, "when the three closes")
t_own = at(C, "from its own place")
t_only2 = at(C, "that is only two")
t_forg = at(C, "it forgets")
t_bug = at(C, "with this bug")
t_not12 = at(C, "not twelve")
t_cnt = at(C, "count from the left")
H = Hist(BARS, 19, 46, 178, 24, fs=14)
wb = [H.all()]
wb.append(show(ring(H.x(4), H.top(3), H.w, 3 * H.u, LIME, 2.5), t_w3, t_own))
wb.append(show(H.rect(4, 5, 3, CORAL, 0.95), t_own, t_cnt))
wb.append(show(H.wall("right", 6, 3), t_own))
wb.append(show(H.rect(2, 3, 3, LIME, 0.15, CORAL, True), t_forg, t_cnt))
wb.append(show(txt(H.x(3) - 1, H.top(1) + 4, "missed", 15, INK, bold=True), t_forg, t_cnt))
wb.append(show(H.rect(2, 5, 3, op=0.95) + H.wall("left", 1, 3), t_cnt))
wb.append(swap_text(180, 226, ["3 × 2 = 6", "3 × 4 = 12"], [t_only2, t_cnt + 0.3], fs=18, fills=[CORAL, LIME]))
wb.append(txt(180, 252, "bug returns 8, the answer is 12", 14, CORAL, cls="fade", d=t_bug, bold=True))
wb.append(caption("width = right wall − left wall − 1", t_cnt + 0.6, y=282))
figs["WidthBug"] = "\n".join(wb)

# ---------- Watch out: equal bars ----------
EQ = [2, 4, 4, 1]
EP = [e for e in events(EQ) if e[0] == "pop"]
assert [(e[1], e[4], e[5]) for e in EP[:2]] == [(1, 1, 4), (2, 2, 8)] and largest_rectangle(EQ) == 8
C = card("Equal bars still")
t_here = at(C, "here are two")
t_sec = at(C, "the second four closes")
t_four = at(C, "with an area of")
t_sits = at(C, "but now the second")
t_one = at(C, "when the one arrives")
t_two8 = at(C, "two wide area eight")
t_last = at(C, "the last equal")
Q = Hist(EQ, 20, 50, 200, 32)
eq = [Q.floor(), show(Q.bar(0) + Q.val(0), 0.2), show(Q.bar(1) + Q.val(1), 0.3)]
eq += [Q.bar(2, "todo") + Q.bar(3, "todo") + Q.val(3, MUT) + Q.val(2)]
eq.append(show(Q.bar(2), t_here + 0.4))
eq.append(show(Q.bar(1, "off"), t_sec + 0.1))
eq.append(show(Q.rect(1, 1, 4, op=0.95) + Q.wall("left", 0, 4) + Q.wall("right", 2, 4), t_sec + 0.1, t_sits - 0.1))
eq.append(show(Q.bar(3, "bad") + Q.val(3), t_one))
eq.append(show(Q.bar(2, "off") + Q.rect(2, 2, 4, op=1) + Q.wall("right", 3, 4), t_one + 0.6))
eq.append(show(Q.rect(1, 2, 4, op=1) + Q.wall("left", 0, 4), t_two8 - 0.1))
eq.append(pile(238, 342, 98, 202))
eq.append(txt(SCX, 222, "stack", 13, MUT, bold=True))
eq.append(show(item(2, SCX, small_y(0)), 0.3))
eq.append(g("out", t_sec + 0.3, show(item(4, SCX, small_y(1)), 0.4)))
eq.append(g("out", t_one + 0.8, fly(item(4, SCX, small_y(1)), t_sits, Q.cx(2) - SCX, -60)))
eq.append(show(txt(SCX, small_y(1) - 14, "right on the 2", 13, LIME, bold=True), t_sits + 0.5, t_one + 0.7))
eq.append(swap_text(120, 252, ["first 4: 4 × 1 = 4", "second 4: 4 × 2 = 8"], [t_four, t_two8], fs=16, fills=[CORAL, LIME]))
eq.append(caption("The last equal bar gets the full width.", t_last, y=282, fs=15))
figs["EqualBars"] = "\n".join(eq)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(synced to the narration)" if NARRATED else "(estimated timings)")
