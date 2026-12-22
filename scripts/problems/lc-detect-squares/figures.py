"""Generate the lc-detect-squares short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-detect-squares/figures.py src/components/shorts/figures/lc-detect-squares
Walk timings come from public/shorts/lc-detect-squares/audio/manifest.json when it exists;
before narration they are estimated from word positions. The walks replay the tested traces in solution.py.
Set YAML_PATH to read a draft of the YAML instead of src/content/shorts/<slug>.yaml.
"""
import inspect, json, os, re, sys
from math import comb

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import solution  # noqa: E402
from solution import DetectSquares, NoSizeCheck, run, trace_far, trace_triples, worst_total  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-detect-squares"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
WHITE = "#fff"

# ---------- the example, checked against the tested code ----------
STREAM = [(2, 6), (5, 6), (7, 1), (2, 3), (3, 1), (7, 3), (8, 5), (5, 1), (5, 1)]
ASK = (5, 3)
SQ_A = [(2, 3), (2, 6), (5, 6), (5, 3)]     # side 3, up and to the left
SQ_B = [(5, 3), (7, 3), (7, 1), (5, 1)]     # side 2, down and to the right
FIRST = list(dict.fromkeys(STREAM))


def answer(points, cls=DetectSquares):
    return run(cls, [("add", p) for p in points] + [("count", ASK)])[0]


assert answer(STREAM[:8]) == 2 and answer(STREAM) == 3 and answer(STREAM + [(2, 3)]) == 4
assert len(STREAM) == 9 and len(FIRST) == 8

# ---------- narration timings ----------
YAML_PATH = os.environ.get("YAML_PATH") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")
SHORT = yaml.safe_load(open(YAML_PATH))
TITLES, DISPLAY = {}, {}
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]], [e for _, e in c["words"]]))
    return out


WORDS_T = load_words()
if WORDS_T:
    missing = [n for n in DISPLAY if n not in WORDS_T]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title):
    return TITLES[title]


def _ws(c):
    return WORDS_T.get(c) or [(w, 0.4 + 0.36 * i, 0.4 + 0.36 * i + 0.3) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, nth=1, end=False):
    """Start (or end) time of the nth occurrence of phrase in card c's narration."""
    ws = _ws(c)
    p = toks(phrase)
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + len(p) - 1][2] if end else ws[i][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def during(t0, t1, body):
    """Shown from t0 until t1."""
    assert t1 - t0 >= 0.4, (t0, t1)
    return g("fade", t0, g("out", t1 - 0.2, body))


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, code=False, cls="", d=None):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = (f' class="{cl}"' if cl else "") + (f' style="--d:{d:.2f}s"' if d is not None else "")
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(text, d, y=286, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 344, text
    return txt(180, y, text, fs, color, bold=True, cls="fade", d=d)


def pill(x, y, w, h, s, fill=LIME, ink=G, fs=14, cls="", d=None, code=True):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    assert len(s) * fs * (0.6 if code else 0.55) <= w, s
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="{min(h / 2, 12):g}" fill="{fill}"/>'
            + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, bold=True, code=code) + "</g>")


def panel(x, y, w, h, stroke=None, fill=P):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="12" fill="{fill}"{s}/>'


def swap_text(x, y, values, times, fs=16, fills=None, code=True, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        el = txt(x, y, v, fs, fills[k] if fills else LW, anchor=anchor, bold=True, code=code, cls="fade", d=t)
        if not last:
            assert times[k + 1] - t >= 0.4, ("shown too briefly", v, times)
            el = g("out", times[k + 1] - 0.25, el)
        parts.append(el)
    return "".join(parts)


# ---------- the plane ----------
class Plane:
    """x 1 to 9, y 0 to 7, the same unit both ways so squares look square. y grows upwards."""

    def __init__(self, u, x0, top):
        self.u, self.x0, self.top = u, x0, top
        self.bottom = top + 7 * u

    def X(self, x):
        return self.x0 + (x - 1) * self.u

    def Y(self, y):
        return self.bottom - y * self.u

    def xy(self, p):
        return self.X(p[0]), self.Y(p[1])

    def grid(self):
        out = [f'<path d="M{self.X(x):g} {self.top - 4:g} V{self.bottom + 4:g}" stroke="{MID}" stroke-width="1"/>' for x in range(1, 10)]
        out += [f'<path d="M{self.X(1) - 4:g} {self.Y(y):g} H{self.X(9) + 4:g}" stroke="{MID}" stroke-width="1"/>' for y in range(8)]
        out += [txt(self.X(x), self.bottom + 17, str(x), 12, MUT, code=True) for x in range(1, 10)]
        out += [txt(self.X(1) - 13, self.Y(y) + 4, str(y), 12, MUT, code=True) for y in range(8)]
        return "".join(out)

    def dot(self, p, fill=LW, r=None):
        x, y = self.xy(p)
        r = r or self.u * 0.27
        return f'<circle cx="{x:g}" cy="{y:g}" r="{r:.1f}" fill="{fill}" stroke="{G}" stroke-width="1.5"/>'

    def query(self):
        x, y = self.xy(ASK)
        r = self.u * 0.36
        return (f'<circle cx="{x:g}" cy="{y:g}" r="{r:.1f}" fill="{G}" stroke="{WHITE}" stroke-width="3"/>'
                f'<circle cx="{x:g}" cy="{y:g}" r="{r * 0.36:.1f}" fill="{WHITE}"/>')

    def badge(self, p, s="×2", fill=LIME, ink=G, side=1):
        x, y = self.xy(p)
        bx = x + 5 if side > 0 else x - 29
        return (f'<rect x="{bx:g}" y="{y - 22:g}" width="24" height="16" rx="8" fill="{fill}"/>'
                + txt(bx + 12, y - 10, s, 12, ink, bold=True, code=True))

    def poly(self, corners, color=LIME, fill=0.2, dash=False, sw=3):
        pts = " ".join(f"{self.X(a):g},{self.Y(b):g}" for a, b in corners)
        d = ' stroke-dasharray="6 5"' if dash else ""
        return (f'<polygon points="{pts}" fill="{color}" fill-opacity="{fill}" stroke="{color}" '
                f'stroke-width="{sw}" stroke-linejoin="round"{d}/>')

    def line(self, a, b, color=LW, dash=True, sw=2.5):
        d = ' stroke-dasharray="6 5"' if dash else ""
        return (f'<path d="M{self.X(a[0]):g} {self.Y(a[1]):g} L{self.X(b[0]):g} {self.Y(b[1]):g}" stroke="{color}" '
                f'stroke-width="{sw}" fill="none" stroke-linecap="round"{d}/>')

    def ring(self, p, color=LIME, r=None):
        x, y = self.xy(p)
        r = r or self.u * 0.45
        return f'<circle cx="{x:g}" cy="{y:g}" r="{r:.1f}" fill="none" stroke="{color}" stroke-width="3"/>'

    def missing(self, p):
        x, y = self.xy(p)
        r = self.u * 0.45
        k = r * 0.6
        return (f'<circle cx="{x:g}" cy="{y:g}" r="{r:.1f}" fill="{G}" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="3 3"/>'
                f'<path d="M{x - k:g} {y - k:g} L{x + k:g} {y + k:g} M{x + k:g} {y - k:g} L{x - k:g} {y + k:g}" stroke="{CORAL}" stroke-width="2"/>')


figs = {}

# ---------- Cover (its final state is the thumbnail) ----------
pl = Plane(29, 64, 38)
cv = [pill(62, 2, 236, 26, "count((5, 3))", WHITE, G, 14, "fade", 0.2), pl.grid(),
      g("fade", 1.2, pl.poly(SQ_A)), g("fade", 1.5, pl.poly(SQ_B, LW, 0.22))]
cv += [g("pop", 0.2 + 0.08 * i, pl.dot(p)) for i, p in enumerate(FIRST)]
cv += [g("pop", 1.0, pl.query()), g("pop", 1.7, pl.badge((5, 1), side=-1))]
cv += [g("pop", 2.0, pill(92, 264, 176, 27, "3 squares", LIME, G, 17, code=False))]
figs["Cover"] = "\n".join(cv)

# ---------- The problem ----------
c = card("Store points, then count squares.")
t_add = at(c, "Add drops")
t_count = at(c, "Count takes")
t_eight = at(c, "eight points")
t_ask = at(c, "ask about five")
t_up = at(c, "up and to the left")
t_down = at(c, "down and to the right")
t_ans = at(c, "answer is two")
pl = Plane(30, 60, 42)
pr = [swap_text(180, 22, ["add(point)", "count(point)", "add(point), 8 times", "count((5, 3))"],
                [t_add, t_count, t_eight, t_ask], 15),
      pl.grid()]
step = max(0.22, (t_ask - 0.5 - t_eight) / 8)
pr += [g("fade", t_up, pl.poly(SQ_A)), g("fade", t_down, pl.poly(SQ_B, LW, 0.22))]
arrive = [t_add + 0.3] + [t_eight + step * i for i in range(1, 8)]
pr += [g("drop", d, g("fade", d, pl.dot(p))) for d, p in zip(arrive, STREAM[:8])]
pr += [g("pop", t_count + 0.2, pl.query()), g("pop", t_ans, pill(318, 130, 36, 36, "2", LIME, G, 20))]
figs["TheProblem"] = "\n".join(pr)

# ---------- Two copies ----------
c = card("Every copy counts on its own.")
t_again = at(c, "may be added again")
t_add = at(c, "Add five")
t_first = at(c, "the first copy")
t_second = at(c, "or the second")
t_twice = at(c, "counts twice")
t_total = at(c, "The total rises")
pl = Plane(30, 60, 42)
tc = [pill(62, 4, 236, 26, "count((5, 3))", WHITE, G, 14, "fade", 0.2), pl.grid(), pl.poly(SQ_A, LIME, 0.14, sw=2),
      pl.poly(SQ_B, LW, 0.16, sw=2)]
tc += [pl.dot(p) for p in FIRST]
x1, y1 = pl.xy((5, 1))
x2, y2 = x1 + 11, y1 + 9  # where the second copy is drawn


def pick(x, y):
    """The small square using the copy drawn at x, y."""
    pts = " ".join(f"{a:g},{b:g}" for a, b in [pl.xy((5, 3)), pl.xy((7, 3)), pl.xy((7, 1)), (x, y)])
    return (f'<polygon points="{pts}" fill="{LIME}" fill-opacity=".45" stroke="{LIME}" stroke-width="4" stroke-linejoin="round"/>'
            f'<circle cx="{x:g}" cy="{y:g}" r="9" fill="{LIME}" stroke="{G}" stroke-width="2"/>')


tc += [pl.query(),
       g("drop", t_add + 0.2, g("fade", t_add + 0.2, f'<circle cx="{x2:g}" cy="{y2:g}" r="7.5" fill="{LW}" stroke="{G}" stroke-width="2"/>'
                                 + pl.badge((5, 1), side=-1))),
       during(t_first, t_second, pick(x1, y1)),
       during(t_second, t_twice + 0.6, pick(x2, y2)),
       swap_text(180, 290, ["small square: copy 1", "small square: copy 2", "1 + 2 = 3 squares"],
                 [t_first, t_second, t_twice], 15, [LIME, LIME, LIME]),
       txt(326, 126, "total", 13, MUT, bold=True), swap_text(326, 156, ["2", "3"], [0.3, t_total + 0.3], 26, [LW, LIME])]
figs["TwoCopies"] = "\n".join(tc)

# ---------- Rules ----------
c = card("Flat sides, and a real size.")
t_flat = at(c, "straight across")
t_tilt = at(c, "A tilted")
t_size = at(c, "real size", 2)
t_coord = at(c, "Coordinates")
t_calls = at(c, "Add and count")


def mini(x, label, shape, mark, color, d):
    return g("up", d, panel(x, 8, 104, 148)
             + shape + txt(x + 52, 122, label, 13, LW, bold=True)
             + txt(x + 52, 146, mark, 20, color, bold=True))


def dots(pts, color=LW):
    return "".join(f'<circle cx="{a}" cy="{b}" r="6" fill="{color}"/>' for a, b in pts)


ru = [mini(16, "flat", f'<rect x="40" y="36" width="56" height="56" fill="{LIME}" fill-opacity=".2" stroke="{LIME}" stroke-width="3"/>'
           + dots([(40, 36), (96, 36), (40, 92), (96, 92)]), "✓", LIME, t_flat),
      mini(128, "tilted", f'<polygon points="180,24 220,64 180,104 140,64" fill="{CORAL}" fill-opacity=".15" stroke="{CORAL}" stroke-width="3"/>'
           + dots([(180, 24), (220, 64), (180, 104), (140, 64)]), "✗", CORAL, t_tilt),
      mini(240, "size zero", f'<circle cx="292" cy="64" r="16" fill="none" stroke="{WHITE}" stroke-width="3"/>'
           + dots([(292, 64)], CORAL) + txt(292, 100, "4 in one spot", 12, MUT), "✗", CORAL, t_size),
      g("up", t_coord, panel(16, 170, 328, 40) + txt(180, 196, "x and y: 0 to 1,000", 16, LW, bold=True, code=True)),
      g("up", t_calls, panel(16, 218, 328, 40) + txt(180, 244, "add + count: 3,000 calls", 16, LW, bold=True, code=True)),
      caption("Only flat squares with a side.", t_calls + 1.2)]
figs["Rules"] = "\n".join(ru)

# ---------- Think first ----------
c = card("Must you choose all three corners?")
t_one = at(c, "one at a time")
t_above = at(c, "straight above")
t_side = at(c, "the side length")
t_left = at(c, "to the left")
t_right = at(c, "to the right")
t_none = at(c, "Is there")
pl = Plane(30, 60, 40)
tp = [txt(180, 22, "you have the query. pick a second corner", 14, LW, bold=True, cls="fade", d=t_one), pl.grid(),
      g("pop", 0.3, pl.query()),
      g("drop", t_above, g("fade", t_above, pl.dot((5, 6), LIME, 9))),
      g("fade", t_above + 0.2, txt(pl.X(5), pl.Y(6) - 13, "pick", 13, LIME, bold=True)),
      g("fade", t_side, pl.line((5, 3), (5, 6), LIME, False, 4) + txt(pl.X(5) + 17, pl.Y(4.6), "3", 16, LIME, bold=True, code=True)),
      g("fade", t_left, pl.poly([(5, 3), (5, 6), (2, 6), (2, 3)], LW, 0.1, True, 2.5) + txt(pl.X(3.5), pl.Y(4.4), "?", 30, LW, bold=True)),
      g("fade", t_right, pl.poly([(5, 3), (5, 6), (8, 6), (8, 3)], LW, 0.1, True, 2.5) + txt(pl.X(6.8), pl.Y(4.4), "?", 30, LW, bold=True)),
      caption("Which pick leaves no choice?", t_none, y=288)]
figs["ThinkPick"] = "\n".join(tp)

# ---------- The obvious way ----------
c = card("Try every three stored points.")
t_try = at(c, "try every choice")
t_check = at(c, "check that they")
t_84 = at(c, "eighty four")
t_miss = at(c, "Most of them miss")
t_only = at(c, "Only three")
tries = trace_triples(STREAM, ASK)
assert [k for k, _, hit, _ in tries if hit] == [2, 60, 61] and len(tries) == 84
pl = Plane(22, 62, 14)


def around(pts):
    """Order four points by angle, so a polygon through them does not cross itself."""
    from math import atan2
    cx, cy = sum(a for a, _ in pts) / 4, sum(b for _, b in pts) / 4
    return sorted(pts, key=lambda p: atan2(p[1] - cy, p[0] - cx))


shown = [(1, t_try), (2, t_check + 0.6), (3, t_84), (19, t_miss), (37, t_miss + 0.65),
         (60, t_only), (61, t_only + 0.6), (84, t_only + 1.2)]
assert all(b[1] - a[1] >= 0.45 for a, b in zip(shown, shown[1:])), shown
ob = [pl.grid()] + [pl.dot(p) for p in FIRST] + [pl.query(), pl.badge((5, 1), side=-1)]
for i, (k, t) in enumerate(shown):
    _, trio, hit, _ = tries[k - 1]
    pts = [STREAM[j] for j in trio]
    body = pl.poly(around(pts + [ASK]), LIME if hit else CORAL, 0.25 if hit else 0.08, not hit)
    body += "".join(pl.ring(p, LIME if hit else CORAL, 9) for p in pts)
    ob.append(during(t, shown[i + 1][1], body) if i + 1 < len(shown) else during(t, t + 0.8, body))
ob.append(g("fade", t_only + 2.0, pl.poly(SQ_A, LIME, 0.18) + pl.poly(SQ_B, LW, 0.2) + "".join(pl.dot(p) for p in FIRST if p != ASK)
            + pl.query()))
ob.append(panel(8, 196, 344, 58))
ob.append(swap_text(98, 231, [f"try {k} of 84" for k, _ in shown], [t for _, t in shown], 16))
ob.append(txt(262, 222, "squares", 12, MUT, bold=True))
ob.append(swap_text(262, 246, ["0", "1", "2", "3"], [0.3, shown[1][1], shown[5][1], shown[6][1]], 20,
                    [LW, LIME, LIME, LIME]))
ob.append(caption("84 tries for 3 squares.", t_only + 1.5))
figs["TryThrees"] = "\n".join(ob)

# ---------- The cost of the threes ----------
c = card("Almost every three is not a square.")
t_nine = at(c, "Nine points")
t_three = at(c, "only three")
t_cube = at(c, "grow with the cube")
t_split = at(c, "Split the")
t_tril = at(c, "over a trillion")
t_keep = at(c, "Each count")
co = [txt(180, 18, "9 points: every try", 13, MUT, bold=True, cls="fade", d=t_nine)]
hits = {k for k, _, hit, _ in tries if hit}
for k in range(84):
    x, y = 30 + (k % 21) * 15, 34 + (k // 21) * 15
    co.append(f'<circle class="fade" style="--d:{t_nine + 0.012 * k:.2f}s" cx="{x}" cy="{y}" r="5" fill="{MID}"/>')
    if k + 1 in hits:
        co.append(f'<circle class="pop" style="--d:{t_three:.2f}s" cx="{x}" cy="{y}" r="6" fill="{LIME}"/>')
assert comb(9, 3) == 84 and comb(90, 3) == 117_480 and comb(900, 3) == 121_095_300
for i, (n, s) in enumerate([(9, "84"), (90, "117,480"), (900, "121,095,300")]):
    y = 108 + i * 30
    co.append(g("up", t_cube + 0.5 * i, panel(16, y, 328, 26)
                + txt(28, y + 18, f"{n} points", 13, LW, anchor="start", bold=True, code=True)
                + txt(332, y + 18, f"{s} tries", 13, LIME if i == 0 else LW, anchor="end", bold=True, code=True)))
worst3, adds3 = worst_total(lambda a: comb(a, 3))
assert adds3 == 2250 and 10**12 < worst3 < 1.5 * 10**12
co.append(g("fade", t_split, txt(180, 216, "2,250 adds, then 750 counts", 14, MUT, bold=True)))
co.append(g("pop", t_tril, f'<rect x="16" y="226" width="328" height="36" rx="12" fill="{CORAL}"/>'
            + txt(180, 250, f"{worst3 / 1e12:.1f} trillion tries", 17, INK, bold=True, code=True)))
co.append(caption("Most tries never had a chance.", t_keep, color=LW))
figs["ThreesCost"] = "\n".join(co)

# ---------- The key idea ----------
c = card("Pick the far corner. The rest is fixed.")
t_take = at(c, "Take a stored")
t_far = at(c, "its far corner")
t_across = at(c, "as far across")
t_up = at(c, "up or down")
t_side = at(c, "gives the side")
t_forced = at(c, "other two corners")
t_ask = at(c, "how many copies")
pl = Plane(30, 60, 36)
FAR = (2, 6)
ki = [pl.grid(), g("pop", 0.3, pl.query()),
      g("pop", t_take, pl.dot(FAR, LIME, 10)),
      g("fade", t_far, pl.line(ASK, FAR)),
      g("pop", t_far, txt(pl.X(2), pl.Y(6) - 13, "far corner", 13, LIME, bold=True)),
      g("fade", t_across, pl.line((5, 3), (2, 3), LW, False, 3) + txt(pl.X(3.5), pl.Y(3) + 18, "3 across", 13, LW, bold=True)),
      g("fade", t_up, pl.line((2, 3), (2, 6), LW, False, 3) + txt(pl.X(2) - 8, pl.Y(4.5), "3 up", 13, LW, anchor="end", bold=True)),
      g("fade", t_side + 0.3, pl.poly(SQ_A, LIME, 0.16)),
      g("pop", t_forced + 0.2, pl.dot((5, 6), LW, 9) + pl.ring((5, 6))),
      g("pop", t_forced + 0.55, pl.dot((2, 3), LW, 9) + pl.ring((2, 3))),
      g("pop", t_ask, pl.badge((5, 6), "?") + pl.badge((2, 3), "?")),
      caption("One pick. No more choices.", t_forced + 1.0, y=284)]
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works ----------
c = card("Every square has exactly one far corner.")
t_any = at(c, "Take any square")
t_one = at(c, "Only one")
t_try = at(c, "So trying")
t_none = at(c, "none twice")
t_mult = at(c, "Copies multiply")
t_far = at(c, "One far corner", 2)
t_n1 = at(c, "one neighbour")
t_n2 = at(c, "of the other")


def node(x, y, label, sub, fill, ink, d):
    return g("pop", d, f'<circle cx="{x}" cy="{y}" r="17" fill="{fill}" stroke="{G}" stroke-width="2"/>'
             + txt(x, y + 5, label, 14, ink, bold=True, code=True) + sub)


L, R, T, B = 112, 248, 44, 160
wy = [g("fade", t_any, f'<rect x="{L}" y="{T}" width="{R - L}" height="{B - T}" fill="{LIME}" fill-opacity=".14" stroke="{LIME}" stroke-width="3"/>'),
      g("pop", t_any, f'<circle cx="{L}" cy="{T}" r="17" fill="{G}" stroke="{WHITE}" stroke-width="3"/><circle cx="{L}" cy="{T}" r="5" fill="{WHITE}"/>'
        + txt(L - 26, T + 5, "query", 13, WHITE, anchor="end", bold=True)),
      g("fade", t_one, f'<path d="M{L + 18} {T + 15} L{R - 18} {B - 15}" stroke="{LW}" stroke-width="2.5" stroke-dasharray="6 5"/>'),
      node(R, T, "", "", LW, G, t_any + 0.3), node(L, B, "", "", LW, G, t_any + 0.45),
      node(R, B, "", "", LIME, G, t_one),
      g("fade", t_one + 0.3, txt(R + 26, B + 5, "far", 13, LIME, anchor="start", bold=True)),
      g("fade", t_try, txt(180, 22, "try each point as the far corner", 14, LW, bold=True)),
      g("fade", t_none, txt(180, 196, "each square is met once", 14, LIME, bold=True))]
# the second square of the example, as a product of copies: far 1, neighbours 2 and 1
wy += [g("up", t_mult, panel(16, 208, 328, 56) + txt(180, 282, "the small square: 1 × 2 × 1 = 2 ways", 14, LW, bold=True))]
for i, (lab, val, d) in enumerate([("far corner", "1", t_far), ("neighbour", "2", t_n1), ("neighbour", "1", t_n2)]):
    x = 72 + i * 108
    wy.append(g("pop", d, txt(x, 228, lab, 12, MUT, bold=True) + txt(x, 254, val, 22, LIME, bold=True, code=True)))
    if i:
        wy.append(txt(x - 54, 250, "×", 22, LW, bold=True, cls="fade", d=d))
figs["WhyOnce"] = "\n".join(wy)

# ---------- the walks ----------
WPL = Plane(22, 62, 42)
CW = 36


def cx(i):
    return 12 + i * (CW + 1.5)


def list_row(state="on", d=None):
    out = []
    for i, p in enumerate(STREAM):
        out.append(f'<rect x="{cx(i):g}" y="4" width="{CW}" height="24" rx="6" fill="{LW}"/>'
                   + txt(cx(i) + CW / 2, 21, f"{p[0]},{p[1]}", 13, G, bold=True, code=True))
    return "".join(out)


def chip_hl(i, fill, ink):
    p = STREAM[i]
    return (f'<rect x="{cx(i):g}" y="4" width="{CW}" height="24" rx="6" fill="{fill}"/>'
            + txt(cx(i) + CW / 2, 21, f"{p[0]},{p[1]}", 13, ink, bold=True, code=True))


def cursor(i):
    return f'<path d="M{cx(i) + CW / 2:g} 30 l-6 9 h12 z" fill="{LIME}"/>'


def walk_base():
    return [list_row(), WPL.grid()] + [WPL.dot(p) for p in FIRST] + [WPL.query(), WPL.badge((5, 1), side=-1)]


def total_box(values, times):
    return (panel(284, 80, 68, 70) + txt(318, 100, "total", 13, MUT, bold=True)
            + swap_text(318, 136, values, times, 28, [LW] + [LIME] * (len(values) - 1)))


far = trace_far(STREAM, ASK)

c = card("Two far corners find three squares.")
t_read = at(c, "Read the list")
t_26 = at(c, "Two six")
t_ok = at(c, "so it works")
t_nb = at(c, "Its neighbours", 1)
t_1 = at(c, "add one")
t_71 = at(c, "seven one")
t_2a = at(c, "two across")
t_nb2 = at(c, "Its neighbours", 2)
t_add2 = at(c, "Add two")
t_total = at(c, "total is three")
assert far[0][1:5] == ("corner", 1, 1, 1) and far[2][1:5] == ("corner", 2, 1, 2)
wh = walk_base()
wh.append(during(t_26, t_71, chip_hl(0, LIME, G) + cursor(0) + WPL.line(ASK, (2, 6)) + WPL.ring((2, 6), LW)))
wh.append(g("fade", t_71, chip_hl(2, LIME, G) + cursor(2) + WPL.line(ASK, (7, 1)) + WPL.ring((7, 1), LW)))
wh.append(during(t_nb, t_71, WPL.ring((5, 6)) + WPL.ring((2, 3))))
wh.append(g("pop", t_1, WPL.poly(SQ_A)))
wh.append(g("fade", t_nb2, WPL.ring((5, 1)) + WPL.ring((7, 3))))
wh.append(g("pop", t_add2, WPL.poly(SQ_B, LW, 0.25)))
wh.append(total_box(["0", "1", "3"], [0.3, t_1 + 0.2, t_add2 + 0.2]))
wh.append(panel(8, 222, 344, 70))
wh.append(swap_text(180, 248, ["9 stored points, in order", "(2, 6): 3 across, 3 up ✓", "(7, 1): 2 across, 2 down ✓"],
                    [t_read, t_26 + 0.2, t_71 + 0.2], 14))
wh.append(swap_text(180, 278, ["(5, 6) ×1 and (2, 3) ×1", "1 × 1 × 1 = 1", "", "(5, 1) ×2 and (7, 3) ×1", "1 × 2 × 1 = 2"],
                    [t_nb, t_1, t_71, t_nb2, t_add2], 15, [LW, LIME, LW, LW, LIME]))
figs["WalkHits"] = "\n".join(wh)

c = card("The other points add nothing.")
t_31 = at(c, "Three one")
t_33 = at(c, "three three")
t_zero = at(c, "adds zero")
t_85 = at(c, "Eight five")
t_rect = at(c, "a rectangle")
t_rest = at(c, "Every other point")
t_stay = at(c, "stays three")
assert far[4][1:5] == ("corner", 2, 0, 0) and far[6][1] == "rect"
assert [i for i, f in enumerate(far) if f[1] == "level"] == [1, 3, 5, 7, 8]
wm = walk_base()
wm.append(during(t_31, t_85, chip_hl(4, CORAL, INK) + cursor(4) + WPL.line(ASK, (3, 1)) + WPL.ring((3, 1), LW) + WPL.ring((5, 1))))
wm.append(during(t_33, t_85, WPL.missing((3, 3))))
wm.append(during(t_85, t_rest, chip_hl(6, CORAL, INK) + cursor(6) + WPL.line(ASK, (8, 5)) + WPL.ring((8, 5), LW)))
wm.append(during(t_rect, t_rest, WPL.poly([(5, 3), (5, 5), (8, 5), (8, 3)], CORAL, 0.15, True)))
wm.append(g("fade", t_rest, "".join(chip_hl(i, MID, MUT) for i in [1, 3, 5, 7, 8])
            + f'<path d="M{WPL.X(5):g} {WPL.top - 4} V{WPL.bottom + 4} M{WPL.X(1) - 4:g} {WPL.Y(3):g} H{WPL.X(9) + 4:g}" stroke="{CORAL}" stroke-width="3" stroke-dasharray="7 6" fill="none"/>'))
wm.append(g("fade", t_rest + 0.3, "".join(WPL.ring(STREAM[i], CORAL, 9) for i in [1, 3, 5, 7])))
wm.append(total_box(["3"], [0.2]))
wm.append(g("pop", t_stay, f'<rect x="281" y="77" width="74" height="76" rx="14" fill="none" stroke="{LIME}" stroke-width="3"/>'))
wm.append(panel(8, 222, 344, 70))
wm.append(swap_text(180, 248, ["(3, 1): 2 across, 2 down ✓", "(8, 5): 3 across, 2 up ✗", "same row or column as the query"],
                    [t_31 + 0.2, t_85 + 0.2, t_rest + 0.2], 14))
wm.append(swap_text(180, 278, ["(3, 3) was never added", "2 × 0 = 0", "", "not a square: skip", "no side, or no far corner"],
                    [t_33, t_zero, t_85, t_rect, t_rest + 0.6], 15, [CORAL, CORAL, CORAL, CORAL, MUT]))
figs["WalkMisses"] = "\n".join(wm)

# ---------- The cost of counting by reading ----------
c = card("Counting copies rereads the list.")
t_how = at(c, "How many copies")
t_every = at(c, "read every point")
t_twice = at(c, "do that twice")
t_2000 = at(c, "Two thousand")
t_bil = at(c, "eight billion")
t_same = at(c, "same points")


def big_row(y, label, d0, dur, target, result, d_label):
    out = [txt(12, y - 8, label, 13, MUT, anchor="start", bold=True, code=True, cls="fade", d=d_label)]
    step = dur / len(STREAM)
    for i, p in enumerate(STREAM):
        x = cx(i)
        out.append(f'<rect x="{x:g}" y="{y}" width="{CW}" height="26" rx="6" fill="{MID}"/>'
                   + txt(x + CW / 2, y + 18, f"{p[0]},{p[1]}", 13, LW, code=True))
        out.append(g("fade", d0 + step * i, f'<rect x="{x:g}" y="{y}" width="{CW}" height="26" rx="6" fill="{LIME if p == target else LW}"/>'
                     + txt(x + CW / 2, y + 18, f"{p[0]},{p[1]}", 13, G, bold=True, code=True)))
    out.append(txt(348, y - 8, result, 13, LIME, anchor="end", bold=True, code=True, cls="fade", d=d0 + dur))
    return "".join(out)


assert STREAM.count((5, 6)) == 1 and STREAM.count((2, 3)) == 1
scan = max(1.2, t_twice - t_every - 0.3)
lc = [txt(180, 22, "far corner (2, 6): count its neighbours", 14, LW, bold=True, cls="fade", d=t_how),
      big_row(62, "read for (5, 6)", t_every, scan, (5, 6), "1 copy", t_every),
      big_row(118, "read again for (2, 3)", t_twice + 0.2, 1.4, (2, 3), "1 copy", t_twice),
      g("up", t_2000, panel(16, 160, 328, 60) + txt(180, 184, "2,000 points stored", 14, LW, bold=True)
        + txt(180, 208, "1,000 questions", 14, LW, bold=True))]
worstl, addsl = worst_total(lambda a: a * (2 * a + 1))
assert round(worstl / 1e9) == 8 and addsl == 2000
lc.append(g("pop", t_bil, f'<rect x="16" y="228" width="328" height="36" rx="12" fill="{CORAL}"/>'
            + txt(180, 252, "about 8 billion reads", 17, INK, bold=True, code=True)))
lc.append(caption("Counted again every time.", t_same, color=LW))
figs["ListCost"] = "\n".join(lc)

# ---------- The tally ----------
c = card("Keep a tally for every point.")
t_map = at(c, "Keep a hash")
t_copies = at(c, "number of copies")
t_add = at(c, "Add just")
t_one = at(c, "by one")
t_look = at(c, "single look")
t_const = at(c, "constant time")
t_51 = at(c, "Five one")
t_two = at(c, "says two")


def cell_xy(i):
    return 16 + (i % 2) * 168, 40 + (i // 2) * 42


def tally_cell(i, p, v, fill=P, key=LW, val=LIME):
    x, y = cell_xy(i)
    return (f'<rect x="{x}" y="{y}" width="160" height="34" rx="9" fill="{fill}"/>'
            + txt(x + 14, y + 22, f"({p[0]}, {p[1]})", 14, key, anchor="start", bold=True, code=True)
            + (txt(x + 140, y + 23, v, 17, val, anchor="end", bold=True, code=True) if v else ""))


ta = [txt(180, 24, "point → copies", 15, LW, bold=True, code=True, cls="fade", d=t_map)]
step = max(0.25, (t_look - 0.4 - t_copies) / 8)
for i, p in enumerate(FIRST):
    d = t_copies + step * i
    ta.append(g("up", d, tally_cell(i, p, "" if p == (5, 1) else "1")))
x, y = cell_xy(FIRST.index((5, 1)))
ta.append(swap_text(x + 140, y + 23, ["1", "2"], [t_copies + step * 7 + 0.1, max(t_one, t_copies + step * 7 + 0.55)], 17,
                    [LIME, LIME], anchor="end"))
i23 = FIRST.index((2, 3))
ta.append(during(t_look, t_51, tally_cell(i23, (2, 3), "1", LIME, G, G)))
ta.append(g("pop", t_look + 0.2, pill(16, 216, 328, 30, "at[2, 3]  →  1, one look", LW, G, 15)))
ta.append(g("fade", t_51, f'<rect x="{x - 3}" y="{y - 3}" width="166" height="40" rx="11" fill="none" stroke="{LIME}" stroke-width="3"/>'))
ta.append(g("pop", t_two, pill(16, 254, 328, 30, "at[5, 1]  →  2", LIME, G, 15)))
figs["Tally"] = "\n".join(ta)

# ---------- Add one point, ask again ----------
c = card("Add one point, and ask again.")
t_add = at(c, "Add two three")
t_goes = at(c, "goes from one")
t_ask = at(c, "Ask about")
t_first = at(c, "The first square")
t_two = at(c, "makes two")
t_second = at(c, "The second is")
t_total = at(c, "total is four")
t_looks = at(c, "handful of looks")
assert answer(STREAM + [(2, 3)]) == 4
wa = [pill(16, 6, 160, 28, "add((2, 3))", LW, G, 14, "pop", t_add),
      pill(184, 6, 160, 28, "count((5, 3))", WHITE, G, 14, "pop", t_ask), WPL.grid()]
wa += [WPL.dot(p) for p in FIRST] + [WPL.query(), WPL.badge((5, 1), side=-1),
                                     g("drop", t_add + 0.3, g("fade", t_add + 0.3, WPL.badge((2, 3), side=-1)))]
wa.append(during(t_add, t_ask, WPL.ring((2, 3))))
wa.append(g("fade", t_first, WPL.poly(SQ_A) + "".join(WPL.ring(p) for p in [(2, 6)])))
wa.append(g("fade", t_second, WPL.poly(SQ_B, LW, 0.25) + WPL.ring((7, 1), LW)))
wa.append(total_box(["0", "2", "4"], [0.3, t_two, t_total + 0.2]))
wa.append(panel(8, 222, 344, 70))
wa.append(swap_text(180, 248, ["at[2, 3]: 1", "at[2, 3]: 2", "far (2, 6): 1 × 1 × 2 = 2", "far (7, 1): 1 × 2 × 1 = 2"],
                    [0.5, t_goes, t_first + 0.2, t_second + 0.2], 14, [LW, LIME, LIME, LIME]))
wa.append(txt(180, 278, "2 + 2 = 4 squares", 15, LIME, bold=True, code=True, cls="pop", d=t_total))
figs["WalkAgain"] = "\n".join(wa)

# ---------- code cards: solution.py line for line ----------
KW = re.compile(r"\b(from|import|class|def|for|in|if|and|return)\b")


def source(fn, dedent=0):
    return [l[dedent:] for l in inspect.getsource(fn).rstrip().splitlines() if not l.strip().startswith('"""')]


def code_window(lines, hl, y0=8, lh=18, fs=13):
    """hl: ((first, last), time) line ranges, lit one after another."""
    h = 36 + len(lines) * lh
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']

    def ly(i):
        return y0 + 42 + i * lh

    for k, ((a, b), t) in enumerate(hl):
        rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{ly(a) - 13}" width="332" height="{ly(b) - ly(a) + lh}" rx="4" fill="{MID}"/>'
        if k < len(hl) - 1:
            assert hl[k + 1][1] - t >= 0.5, (hl[k + 1][1], t)
            rect = g("out", hl[k + 1][1] - 0.15, rect)
        out.append(rect)
    for i, l in enumerate(lines):
        if not l:
            continue
        ind = (len(l) - len(l.lstrip())) // 4
        text = l.strip()
        spans, pos = [], 0
        for m in KW.finditer(text):
            if m.start() > pos:
                spans.append((text[pos:m.start()], LW))
            spans.append((m.group(0), LIME))
            pos = m.end()
        if pos < len(text):
            spans.append((text[pos:], LW))
        assert "".join(t for t, _ in spans) == text
        assert 24 + 16 * ind + fs * 0.6 * len(text) < 350, text
        body = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in spans)
        out.append(f'<text class="fade code" style="--d:{0.2 + 0.05 * i:.2f}s" x="{24 + 16 * ind}" y="{ly(i)}" font-size="{fs}" fill="{LW}">{body}</text>')
    return out, y0 + h


whole = source(DetectSquares)
cut = next(i for i, l in enumerate(whole) if l.strip().startswith("def count("))
head = whole[:cut]
if not head[1]:
    del head[1]  # the blank line a removed docstring leaves
while not head[-1]:
    head.pop()
assert "from collections import Counter" in open(os.path.join(HERE, "solution.py")).read().splitlines()
lines = ["from collections import Counter", ""] + head
assert len(lines) == 8 and lines[4] == "        self.at = Counter()" and lines[7] == "        self.at[tuple(point)] += 1", lines
c = card("Adding raises one tally.")
t_store = at(c, "The store is")
t_zero = at(c, "reads as zero")
t_tuple = at(c, "Add turns")
t_raise = at(c, "raises its tally")
ca, bottom = code_window(lines, [((4, 4), t_store), ((6, 6), t_tuple), ((7, 7), t_raise)], y0=6, lh=19)
ca.append(g("up", t_zero, panel(16, bottom + 14, 328, 32) + txt(180, bottom + 35, "at[4, 4]  →  0, never added", 14, MUT, bold=True, code=True)))
ca.append(g("up", t_raise + 0.2, panel(16, bottom + 54, 328, 32, LIME)
            + txt(30, bottom + 75, "add([5, 1])", 14, LW, anchor="start", bold=True, code=True)
            + txt(236, bottom + 75, "at[5, 1]:", 14, LW, anchor="end", bold=True, code=True)))
ca.append(swap_text(262, bottom + 75, ["1", "2"], [t_raise + 0.3, t_raise + 1.0], 17, [LW, LIME]))
assert bottom + 86 <= 296, bottom
figs["CodeAdd"] = "\n".join(ca)

count_lines = source(DetectSquares.count, 4)
assert len(count_lines) == 8 and count_lines[0] == "def count(self, point):" and count_lines[-1] == "    return total", count_lines
assert count_lines[5].strip() == "if side and abs(y - qy) == abs(side):"
c = card("Count walks the far corners.")
hl = [((2, 2), at(c, "Start the total")), ((3, 3), at(c, "Visit each")), ((4, 4), at(c, "The side is")),
      ((5, 5), at(c, "must not be zero")), ((6, 6), at(c, "Then multiply"))]
cc, bottom = code_window(count_lines, hl, y0=6, lh=21)
cc.append(caption("at[x, y]: copies stored at that spot", at(c, "Then multiply") + 0.5, y=bottom + 30, color=MUT, fs=13))
assert bottom + 30 <= 292, bottom
figs["CodeCount"] = "\n".join(cc)

# ---------- The cost ----------
c = card("From a trillion tries to a few million looks.")
t_add = at(c, "Add is one")
t_visit = at(c, "Count visits")
t_2m = at(c, "under seven")
t_list = at(c, "Reading the list")
t_three = at(c, "Trying every")
worstt, addst = worst_total(lambda a: 3 * a)  # the visit, and two lookups for a far corner
assert worstt == 6_750_000 and addst == 1500
cs = [txt(180, 20, "worst split of 3,000 calls", 14, LW, bold=True, cls="fade", d=0.3),
      txt(180, 48, "add: 1 step", 14, LIME, bold=True, code=True, cls="fade", d=t_add),
      txt(180, 72, "count: each point, plus 2 lookups per far corner", 13, MUT, bold=True, cls="fade", d=t_visit)]
BW = 328
for k, (label, n, shown_n, col, t) in enumerate([("tally, far corners", worstt, "6.75 million", LIME, t_2m),
                                                ("list, far corners", worstl, "8 billion", LW, t_list),
                                                ("every three points", worst3, "1.4 trillion", CORAL, t_three)]):
    y = 112 + k * 52
    w = max(BW * n / worst3, 2)  # true to scale, but never thinner than 2 pixels
    cs.append(txt(16, y, label, 14, MUT, anchor="start", bold=True, cls="fade", d=t))
    cs.append(txt(344, y, shown_n, 15, col, anchor="end", bold=True, code=True, cls="fade", d=t + 0.3))
    cs.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 9}" width="{w:g}" height="16" fill="{col}"/>')
cs.append(caption("Bars to scale: the fast ones are slivers.", t_three + 1.0, y=282, color=MUT, fs=13))
figs["Cost"] = "\n".join(cs)

# ---------- Watch out ----------
c = card("Skip squares of size zero.")
t_drop = at(c, "Drop the check")
t_say = at(c, "Say five three")
t_far = at(c, "its own far corner")
t_both = at(c, "both neighbours")
t_prod = at(c, "That adds")
t_jump = at(c, "jumps from three")
t_eleven = at(c, "to eleven")
assert answer(STREAM + [ASK, ASK], NoSizeCheck) == 11 and answer(STREAM + [ASK, ASK]) == 3
pl = Plane(22, 62, 46)
zs = [g("fade", t_drop, txt(180, 24, "if abs(y - qy) == abs(side):  no zero check", 12, CORAL, bold=True, code=True)), pl.grid(),
      pl.poly(SQ_A, LIME, 0.14, sw=2), pl.poly(SQ_B, LW, 0.14, sw=2)]
zs += [pl.dot(p) for p in FIRST] + [pl.query(), pl.badge((5, 1), side=-1)]
zs += [g("pop", t_far, pl.ring(ASK, CORAL, 13)),
       g("pop", t_both, pl.ring(ASK, CORAL, 19)),
       g("drop", t_say, g("fade", t_say, pl.badge(ASK, "×2", CORAL, INK))),
       panel(284, 80, 68, 70) + txt(318, 100, "answer", 13, MUT, bold=True),
       swap_text(318, 136, ["3", "11"], [0.3, t_eleven], 28, [LW, CORAL]),
       txt(180, 236, "2 × 2 × 2 = 8 squares of size 0", 15, CORAL, bold=True, code=True, cls="pop", d=t_prod),
       g("up", t_eleven + 0.7, panel(16, 250, 328, 40, LIME) + txt(180, 275, "if side and abs(y - qy) == abs(side):", 13, LIME, bold=True, code=True))]
figs["ZeroSize"] = "\n".join(zs)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)


def kebab(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower()


wanted = {SHORT["cover"]["figure"].split("/")[1]} | {c["figure"].split("/")[1] for c in SHORT["cards"] if "figure" in c}
assert wanted == {kebab(n) for n in figs}, wanted ^ {kebab(n) for n in figs}
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if WORDS_T else "(estimated timings)")
