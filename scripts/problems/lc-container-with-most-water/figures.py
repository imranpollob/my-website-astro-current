"""Generate the lc-container-with-most-water short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-container-with-most-water/figures.py src/components/shorts/figures/lc-container-with-most-water
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import area, trace  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-container-with-most-water"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
H = [3, 4, 7, 2, 9, 5, 8]
N = len(H)
STEPS = trace(H)
BEST = max(s[4] for s in STEPS)
BI, BJ = next((s[0], s[1]) for s in STEPS if s[3] == BEST)
assert (BEST, BI, BJ) == (28, 2, 6)

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0, default=1.0):
    """Start time of the nth occurrence of phrase in a card's narration (cover is card 1)."""
    if not CARDS:
        return default
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase)
    return c["words"][hits[nth]][0]


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def caption(text, d, y=270, color=LIME, fs=15):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def code_txt(x, y, s, fs=16, fill=LW, anchor="middle", cls="", d=None):
    a = f' class="{cls} code"' if cls else ' class="code"'
    st = f' style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a}{st} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{fill}">{esc(s)}</text>'


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx) in time order, each layer removes one offset."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=16, fill=LW, final_fill=None, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="fade code" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def ptr(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 28:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_d=None):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    hd = hl_d if hl_d is not None else d0 + 0.12 * len(lines) + 0.3
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{hd:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "while", "if", "else", "return"}


def colorize(line):
    """Split a source line into (indent, spans): keywords lime, the rest lime-white."""
    ind = (len(line) - len(line.lstrip(" "))) // 4
    spans = []
    for tok in re.split(r"(\b(?:def|for|in|while|if|else|return)\b)", line.strip()):
        if tok:
            spans.append((tok, LIME if tok in KW else LW))
    return ind, spans


def source_lines(fn_name):
    src = open(os.path.join(HERE, "solution.py")).read().split("\n")
    start = src.index(next(l for l in src if l.startswith(f"def {fn_name}(")))
    out = [src[start]]
    for l in src[start + 1:]:
        if l.strip() == "" or not l.startswith(" "):
            break
        out.append(l)
    return out


# ---------- the chart of lines ----------
class Chart:
    def __init__(self, base, unit, x0=48, step=44, bw=14):
        self.base, self.u, self.x0, self.step, self.bw = base, unit, x0, step, bw

    def cx(self, i):
        return self.x0 + i * self.step

    def top(self, hgt):
        return self.base - hgt * self.u

    def bar(self, i, hgt=None, fill=LW, stroke=None):
        hgt = H[i] if hgt is None else hgt
        s = f' stroke="{stroke}" stroke-width="2.5"' if stroke else ""
        return f'<rect x="{self.cx(i) - self.bw / 2:g}" y="{self.top(hgt):g}" width="{self.bw}" height="{hgt * self.u:g}" rx="2" fill="{fill}"{s}/>'

    def label(self, i, fill=MUT, hgt=None):
        hgt = H[i] if hgt is None else hgt
        return txt(self.cx(i), self.top(hgt) - 6, str(hgt), 13, fill, extra=' font-weight="600"')

    def bars(self, labels=True, cls="", d=0.2, stagger=0.0):
        out = []
        for i in range(N):
            el = self.bar(i) + (self.label(i) if labels else "")
            out.append(g(cls, d + stagger * i, el) if cls else el)
        return "\n".join(out)

    def floor(self, cls="fade", d=0.1):
        return f'<rect class="{cls}" style="--d:{d:.2f}s" x="20" y="{self.base:g}" width="320" height="3" rx="1.5" fill="{MID}"/>'

    def water(self, i, j, level=None, fill=LIME, op=0.45, stroke=None, dash=False):
        level = min(H[i], H[j]) if level is None else level
        x = self.cx(i) + self.bw / 2
        w = self.cx(j) - self.cx(i) - self.bw
        s = ""
        if stroke:
            s = f' stroke="{stroke}" stroke-width="2"' + (' stroke-dasharray="5 4"' if dash else "")
        return f'<rect x="{x:g}" y="{self.top(level):g}" width="{w:g}" height="{level * self.u:g}" fill="{fill}" fill-opacity="{op}"{s}/>'

    def mid_x(self, i, j):
        return (self.cx(i) + self.cx(j)) / 2


figs = {}

# ---------- Cover: the example and its answer ----------
C = Chart(base=222, unit=15)
figs["Cover"] = "\n".join([
    code_txt(180, 32, "[3, 4, 7, 2, 9, 5, 8]", 17, LW),
    C.floor(),
    g("fade", 0.5, C.water(BI, BJ, op=0.55)),
    C.bars(),
    g("pop", 0.9, code_txt(C.mid_x(4, 5), C.top(2.4), "28", 24, G)),
    g("fade", 0.7, C.bar(BI, fill=LIME) + C.bar(BJ, fill=LIME)),
    caption("Most water: lines 7 and 8 hold 28.", 1.2, y=262),
])

# ---------- The problem: two lines and the floor ----------
c2 = 2
C = Chart(base=192, unit=15)
t_pick = T(c2, "Pick any two lines")
t_fill = T(c2, "Water fills")
t_short = T(c2, "up to the shorter line")
t_spill = T(c2, "Any higher")
t_size = T(c2, "The water is that height")
i, j = 1, 4
lev = min(H[i], H[j])
slices = []
for k in range(lev):
    y = C.top(k + 1)
    slices.append(f'<rect class="fade" style="--d:{t_fill + 0.25 * k:.2f}s" x="{C.cx(i) + 7:g}" y="{y:g}" width="{C.cx(j) - C.cx(i) - 14:g}" height="{C.u + 0.5:g}" fill="{LIME}" fill-opacity="0.45"/>')
spill = g("out", t_size - 0.2, g("fade", t_spill,
          f'<rect x="{C.cx(i) + 7:g}" y="{C.top(lev + 1.6):g}" width="{C.cx(j) - C.cx(i) - 14:g}" height="{1.6 * C.u:g}" fill="{CORAL}" fill-opacity="0.35"/>'
          f'<path d="M{C.cx(i) + 14:g} {C.top(lev + 1.2):g} Q{C.cx(i):g} {C.top(lev + 2.2):g} {C.cx(i) - 12:g} {C.top(lev - 0.6):g}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>'
          f'<path d="M{C.cx(i) - 19:g} {C.top(lev - 0.1):g} l7 7 l5 -9" fill="none" stroke="{CORAL}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
          + txt(C.cx(i) - 12, C.top(lev - 0.6) + 20, "spills", 13, CORAL, extra=' font-weight="600"')))
figs["TwoLines"] = "\n".join([
    C.floor(),
    C.bars(cls="up", d=0.3, stagger=0.12),
    g("fade", t_pick, C.bar(i, fill=LIME) + C.bar(j, fill=LIME)),
    *slices,
    g("draw", t_short, f'<path pathLength="1" d="M{C.cx(i) - 14:g} {C.top(lev):g} H{C.cx(j) + 14:g}" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="1"/>'),
    spill,
    g("fade", t_size, f'<path d="M{C.cx(i):g} {C.base + 12:g} v8 H{C.cx(j):g} v-8" fill="none" stroke="{LW}" stroke-width="2"/>'
      + txt(C.mid_x(i, j), C.base + 38, "3 apart", 13, LW, extra=' font-weight="600"')),
    g("pop", t_size + 1.4, code_txt(180, 272, "level 4 × 3 apart = 12", 16, LIME)),
])

# ---------- The problem: tall lines alone are not enough ----------
c3 = 3
C = Chart(base=178, unit=13)
tr = [T(c3, "The two tallest lines"), T(c3, "The two end lines"), T(c3, "The best pair")]
pairs3 = [((4, 6), "two tallest", MUT), ((0, 6), "the two ends", MUT), ((BI, BJ), "best pair", LIME)]
parts = [C.floor(), C.bars()]
rows3 = []
for k, ((a, b), name, col) in enumerate(pairs3):
    lv = min(H[a], H[b])
    el = C.water(a, b) + C.bar(a, fill=LIME) + C.bar(b, fill=LIME)
    el = g("fade", tr[k], el)
    if k < 2:
        el = g("out", tr[k + 1] - 0.1, el)
    parts.append(el)
    y = 212 + k * 26
    rows3.append(txt(40, y, name, 14, col if k == 2 else MUT, anchor="start", cls="fade", d=tr[k]))
    rows3.append(code_txt(320, y, f"{lv} × {b - a} = {area(H, a, b)}", 15, LIME if k == 2 else LW, anchor="end", cls="fade", d=tr[k] + 0.3))
figs["TradeOff"] = "\n".join(parts + rows3 + [
    g("fade", tr[2] + 0.4, f'<rect x="28" y="{212 + 2 * 26 - 19}" width="304" height="27" rx="6" fill="none" stroke="{LIME}" stroke-width="1.5"/>'),
])

# ---------- The rules ----------
c4 = 4
rt = [T(c4, "There are at least two lines"), T(c4, "With that many lines"), T(c4, "And the container cannot tilt")]
rules = [("2 ≤ n ≤ 100,000", "every pair: billions of steps", CORAL, rt[0], rt[1]),
         ("0 ≤ height ≤ 10,000", "a zero line holds no water", MUT, rt[0] + 1.6, rt[0] + 2.4),
         ("no tilting", "the shorter line sets the level", LIME, rt[2], rt[2] + 1.6)]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rules):
    y = 14 + k * 80
    rp.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="70" rx="10" fill="{P}"/>' + code_txt(24, y + 28, rule, 16, LW, anchor="start")))
    rp.append(g("fade", d2, txt(24, y + 54, "→ " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
figs["Rules"] = "\n".join(rp + [caption("We need far fewer steps than every pair.", rt[1] + 1.2, y=278, color=LW, fs=14)])

# ---------- Think first: what sets the water level ----------
c5 = 5
t_take = T(c5, "Take the two end lines")
t_hold = T(c5, "They hold eighteen")
t_grow = T(c5, "Now make the taller line")
t_no = T(c5, "The water does not rise")
t_spill5 = T(c5, "spills over the three")
t_what = T(c5, "So what would raise it")
base, U = 214, 15
xl, xr = 60, 300
grow_to = 11
wl = f'<rect class="fade" style="--d:{t_hold:.2f}s" x="{xl + 8}" y="{base - 3 * U}" width="{xr - xl - 16}" height="{3 * U}" fill="{LIME}" fill-opacity="0.45"/>'
tall = f'<rect x="{xr - 8}" y="{base - grow_to * U}" width="16" height="{grow_to * U}" rx="2" fill="{LW}"/>'
figs["WaterLevel"] = "\n".join([
    g("fade", t_take - 0.3, f'<rect x="{xl - 8}" y="{base - 3 * U}" width="16" height="{3 * U}" rx="2" fill="{LW}"/>'
      + txt(xl, base - 3 * U - 8, "3", 14, MUT, extra=' font-weight="600"')),
    # the tall line grows from 8 to 11: a move up, with the part below the floor hidden by a ground-coloured mask
    g("fade", t_take - 0.3, g("move", t_grow + 0.6, tall, f";--dy:{(grow_to - 8) * U}px")),
    f'<rect x="20" y="{base}" width="320" height="{(grow_to - 8) * U + 8}" fill="{G}"/>',
    f'<rect x="20" y="{base}" width="320" height="3" rx="1.5" fill="{MID}"/>',
    g("out", t_grow + 0.6, txt(xr, base - 8 * U - 8, "8", 14, MUT, extra=' font-weight="600"')),
    txt(xr, base - grow_to * U - 8, "11", 14, MUT, extra=' font-weight="600"', cls="fade", d=t_grow + 1.0),
    wl,
    g("pop", t_hold + 0.2, code_txt(180, base - 14, "3 × 6 = 18", 16, G)),
    g("fade", t_take, f'<path d="M{xl} {base + 14} v8 H{xr} v-8" fill="none" stroke="{LW}" stroke-width="2"/>' + txt(180, base + 40, "6 apart", 13, LW, extra=' font-weight="600"')),
    txt(xr - 20, base - 9 * U, "taller", 13, MUT, anchor="end", cls="fade", d=t_grow),
    g("fade", t_no, txt(180, base - 5 * U, "still 18", 16, LIME, extra=' font-weight="600"')),
    g("fade", t_spill5, f'<rect x="{xl - 11}" y="{base - 3 * U - 3}" width="22" height="{3 * U + 6}" rx="4" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'),
    caption("So what would raise the water?", t_what, y=284, color=LW),
])

# ---------- Think first: the widest pair ----------
c6 = 6
C = Chart(base=176, unit=13)
t_wide = T(c6, "The two end lines")
t_narrow = T(c6, "Every other pair is narrower")
t_beat = T(c6, "So to beat eighteen")
t_which = T(c6, "Which line is holding")
br = []
for k, (a, b) in enumerate([(0, 6), (0, 5), (1, 6), (0, 4)]):
    y = 196 + k * 20
    col = LIME if k == 0 else MUT
    d = t_wide + 0.4 if k == 0 else t_narrow + 0.35 * k
    br.append(g("fade", d, f'<path d="M{C.cx(a):g} {y - 6} v6 H{C.cx(b):g} v-6" fill="none" stroke="{col}" stroke-width="2"/>'
              + txt(C.mid_x(a, b), y - 4, f"{b - a} apart", 13, col, extra=' font-weight="600"')))
figs["Widest"] = "\n".join([
    C.floor(),
    g("fade", t_wide, C.water(0, 6)),
    C.bars(),
    g("fade", t_wide, C.bar(0, fill=LIME) + C.bar(6, fill=LIME)),
    code_txt(180, 24, "end lines: 3 × 6 = 18", 15, LW, cls="fade", d=t_wide + 0.6),
    *br,
    g("draw", t_beat, f'<path pathLength="1" d="M{C.cx(0) - 10:g} {C.top(3):g} H{C.cx(6) + 10:g}" fill="none" stroke="{CORAL}" stroke-width="2"/>'),
    g("fade", t_beat, f'<rect x="{C.cx(3) - 8:g}" y="{C.top(H[3]) - 19:g}" width="16" height="16" rx="3" fill="{G}"/>' + C.label(3)),
    caption("A narrower pair needs a level above 3.", t_beat + 0.6, y=284, color=LW),
])

# ---------- The obvious way: every pair, as a table ----------
c8 = 8
TX, TY, CW, CH = 72, 48, 46, 30


def tcell(i, j):
    return TX + (j - 1) * CW, TY + i * CH


def table_frame(d=0.1):
    out = [txt(TX + 3 * CW - 2, 18, "second line", 13, MUT, cls="fade", d=d)]
    for j in range(1, N):
        x, _ = tcell(0, j)
        out.append(txt(x + CW / 2 - 2, 38, str(H[j]), 14, LW, extra=' font-weight="600"', cls="fade", d=d))
    for i in range(N - 1):
        _, y = tcell(i, 1)
        out.append(txt(TX - 14, y + 20, str(H[i]), 14, LW, extra=' font-weight="600"', cls="fade", d=d))
    out.append(txt(10, 18, "first line ↓", 13, MUT, anchor="start", cls="fade", d=d))
    return "\n".join(out)


def tbox(i, j, fill=P, ink=LW, val=None, stroke=None):
    x, y = tcell(i, j)
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    v = area(H, i, j) if val is None else val
    return (f'<rect x="{x}" y="{y}" width="{CW - 4}" height="{CH - 4}" rx="5" fill="{fill}"{s}/>'
            f'<text x="{x + (CW - 4) / 2:g}" y="{y + 18}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{ink}">{v}</text>')


t_pair = T(c8, "Pair the first line")
t_so = T(c8, "and so on")
t_meas = T(c8, "Measure each container")
t_21 = T(c8, "Seven lines make")
t_best8 = T(c8, "and the best one")
pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
gap = min(0.16, (t_meas + 1.2 - t_pair) / len(pairs))
ep = [table_frame()]
for k, (i, j) in enumerate(pairs):
    ep.append(g("pop", t_pair + gap * k, tbox(i, j)))
ep.append(g("pop", t_best8 + 0.4, tbox(BI, BJ, LIME, G)))
ep.append(txt(TX + 3 * CW - 2, 262, "21 pairs, 21 measurements", 14, LW, extra=' font-weight="600"', cls="fade", d=t_21))
ep.append(caption("Best: 28", t_best8 + 0.6, y=286))
figs["EveryPair"] = "\n".join(ep)

# ---------- The obvious way: its cost ----------
c9 = 9
brute = source_lines("max_area_brute")
t_five = T(c9, "about five billion pairs")
t_waste = T(c9, "Most of the work is wasted")
figs["BruteCost"] = "\n".join([
    code_window([colorize(l) for l in brute], y0=8, hl=(2, 3), hl_d=1.4),
    txt(180, 222, "7 lines: 21 pairs", 14, MUT, extra=' font-weight="600"', cls="fade", d=1.8),
    txt(180, 248, "100,000 lines: about 5,000,000,000 pairs", 14, CORAL, extra=' font-weight="600"', cls="fade", d=t_five),
    caption("Most pairs never had a chance.", t_waste, y=282, color=LW),
])

# ---------- The key idea ----------
c10 = 10
C = Chart(base=176, unit=13)
t_put = T(c10, "Put one pointer on each end line")
t_m = T(c10, "Measure it")
t_move = T(c10, "Then move the pointer")
t_again = T(c10, "and measure again")
t_step = T(c10, "one step inward")
PY = C.base + 8
figs["KeyIdea"] = "\n".join([
    C.floor(),
    g("out", t_again - 0.1, g("fade", t_m, C.water(0, 6))),
    g("fade", t_again, C.water(1, 6)),
    C.bars(),
    g("pop", t_put, ptr(C.cx(6), PY, "right")),
    g("pop", t_put, walk(ptr(C.cx(1), PY, "left"), [(t_step, -C.step)])),
    g("fade", t_step + 0.3, C.bar(0, fill=MID)),
    g("fade", t_move + 0.4, f'<rect x="{C.cx(0) - 10:g}" y="{C.top(3) - 3:g}" width="20" height="{3 * C.u + 6:g}" rx="4" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'),
    txt(C.cx(0) + 6, C.top(3) - 24, "shorter", 13, CORAL, extra=' font-weight="600"', cls="fade", d=t_move + 0.4),
    swap_text(180, 252, ["3 × 6 = 18", "4 × 5 = 20"], [t_m, t_again], fs=18),
    caption("Move the shorter side in.", t_again + 0.8, y=284),
])

# ---------- Why it works: the shorter line has nothing better ----------
c11 = 11
C = Chart(base=176, unit=15)
t_left3 = T(c11, "The left line is three")
t_holds = T(c11, "holds eighteen")
t_pairw = T(c11, "Pair that line with any closer line")
t_rise = T(c11, "cannot rise above three")
t_shr = T(c11, "and the width only shrinks")
t_fits = T(c11, "Every one of those containers")
t_done = T(c11, "So the short line is done")
t_drop = T(c11, "Drop it")
partners = [5, 4, 3, 2, 1]
gap11 = (t_fits - 0.2 - t_pairw) / len(partners)
pt = [t_pairw + gap11 * k for k in range(len(partners))]
ws = []
for k, jj in enumerate(partners):
    el = (C.water(0, jj, fill=CORAL, op=0.35, stroke=CORAL)
          + f'<rect x="{C.cx(jj) - 10:g}" y="{C.top(H[jj]) - 3:g}" width="20" height="{H[jj] * C.u + 6:g}" rx="4" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
    ws.append(g("out", (pt[k + 1] if k + 1 < len(partners) else t_fits) - 0.1, g("fade", pt[k], el)))
# all five together at the end, as outlines inside the 18 container
allw = "".join(C.water(0, jj, fill=CORAL, op=0.12, stroke=CORAL) for jj in partners)
vals = ["3 × 6 = 18"] + [f"{min(H[0], H[jj])} × {jj} = {area(H, 0, jj)}  < 18" for jj in partners] + ["all fit inside 18"]
times = [t_holds] + pt + [t_fits]
PY = C.base + 8
figs["WhySafe"] = "\n".join([
    C.floor(),
    g("fade", t_holds, C.water(0, 6, stroke=LIME)),
    C.bars(),
    *ws,
    g("fade", t_fits, allw),
    g("draw", t_rise, f'<path pathLength="1" d="M{C.cx(0) - 10:g} {C.top(3):g} H{C.cx(6) + 10:g}" fill="none" stroke="{LIME}" stroke-width="2" />'),
    g("fade", t_drop, C.bar(0, fill=MID)),
    g("fade", t_left3, ptr(C.cx(6), PY, "right")),
    g("fade", t_left3, walk(ptr(C.cx(1), PY, "left"), [(t_drop + 0.2, -C.step)])),
    swap_text(180, 254, vals, times, fs=16, final_fill=LIME),
    caption("The short line can't do better. Drop it.", t_done, y=284, color=LW, fs=14),
])

# ---------- The walk ----------
c12 = 12
C = Chart(base=176, unit=14)
words12 = ["Eighteen", "Twenty", "Twenty eight", "Six", "sixteen", "five"]
st = [T(c12, "Eighteen is"), T(c12, "Twenty beats it"), T(c12, "Twenty eight beats"), T(c12, "Then six"), T(c12, "Then sixteen"), T(c12, "Then five")]
t_rm = T(c12, "so right moves")
t_meet = T(c12, "and the pointers meet")
t_ans = T(c12, "The answer is")
# a pointer moves just before the next step is spoken (step 5's move waits for "so right moves")
mv = [st[k + 1] - 0.45 for k in range(5)]
mv[4] = t_rm + 0.1
wk = [C.floor(), C.bars()]
best_vals, best_times = [], []
for k, (l, r, lvl, a, b, side) in enumerate(STEPS):
    end = st[k + 1] - 0.1 if k + 1 < len(STEPS) else t_ans - 0.1
    wk.append(g("out", end, g("fade", st[k] - 0.1, C.water(l, r))))
    if not best_vals or b != int(best_vals[-1].split()[-1]):
        best_vals.append(f"best {b}")
        best_times.append(st[k] + 0.15)
    # dropped line dims when its pointer leaves
    if k < len(STEPS) - 1:
        gone = l if side == "left" else r
        wk.append(g("fade", mv[k], C.bar(gone, fill=MID)))
# the best container's outline stays, and fills again at the end
bo = []
for k, (l, r, lvl, a, b, side) in enumerate(STEPS):
    if k == 0 or b > STEPS[k - 1][4]:
        nxt = next((st[m] for m in range(k + 1, len(STEPS)) if STEPS[m][4] > b), None)
        el = g("fade", st[k] + 0.15, C.water(l, r, op=0, stroke=LIME, dash=True))
        bo.append(g("out", nxt + 0.1, el) if nxt else el)
wk += bo
wk.append(g("fade", t_ans, C.bar(BI, fill=LIME) + C.bar(BJ, fill=LIME)))
wk.append(g("fade", t_ans, C.water(BI, BJ, op=0.6) + code_txt(C.mid_x(4, 5), C.top(2.4), "28", 20, G)))
lh = [(mv[k], -C.step) for k in range(5) if STEPS[k][5] == "left"]
rh = [(mv[k], C.step) for k in range(5) if STEPS[k][5] == "right"]
fl, fr = STEPS[-1][0], STEPS[-1][1]
PY = C.base + 8
wk.append(g("fade", 0.3, walk(ptr(C.cx(fl), PY, "left"), lh)))
wk.append(g("fade", 0.3, walk(ptr(C.cx(fr), PY, "right"), rh)))
forms = [f"{lvl} × {r - l} = {a}" for (l, r, lvl, a, b, side) in STEPS]
wk.append(f'<rect class="fade" style="--d:.2s" x="30" y="226" width="300" height="64" rx="12" fill="{P}"/>')
wk.append(swap_text(180, 252, forms + ["answer 28"], [s - 0.1 for s in st] + [t_ans], fs=18, final_fill=LIME))
verd = []
for k, (l, r, lvl, a, b, side) in enumerate(STEPS):
    new = k == 0 or b > STEPS[k - 1][4]
    v = ("new best, " if new and k else "") + (f"move {side}" if k < len(STEPS) - 1 else "pointers meet")
    verd.append(v)
wk.append(swap_text(180, 276, verd, [s + 0.3 for s in st], fs=13, fill=MUT))
wk.append(swap_text(344, 22, best_vals, best_times, fs=15, fill=LIME, anchor="end"))
wk.append(swap_text(16, 22, [f"step {k + 1}" for k in range(len(STEPS))], [s - 0.1 for s in st], fs=13, fill=MUT, anchor="start"))
figs["Walk"] = "\n".join(wk)

# ---------- Why it works: each step rules out a whole row or column ----------
c13 = 13
t_here = T(c13, "Here is the table")
t_each = T(c13, "Each step measures one pair")
t_cross = T(c13, "That crosses out")
t_after = T(c13, "After six steps")
ro = [table_frame()]
for (i, j) in pairs:
    ro.append(g("fade", t_here, tbox(i, j, P, MUT)))
gap13 = (t_after - t_each) / len(STEPS)
alive = set(pairs)
for k, (l, r, lvl, a, b, side) in enumerate(STEPS):
    d = t_each + gap13 * k
    ro.append(g("pop", d, tbox(l, r, LIME if a == BEST else LW, G)))
    alive.discard((l, r))
    gone = [(l, jj) for jj in range(l + 1, r)] if side == "left" else [(ii, r) for ii in range(l + 1, r)]
    gone = [p for p in gone if p in alive]
    alive -= set(gone)
    if gone:
        cells = "".join(f'<rect x="{tcell(*p)[0]}" y="{tcell(*p)[1]}" width="{CW - 4}" height="{CH - 4}" rx="5" fill="{MID}" fill-opacity="0.85"/>' for p in gone)
        ro.append(g("fade", d + 0.35, cells))
        (x1, y1), (x2, y2) = tcell(*gone[0]), tcell(*gone[-1])
        if side == "left":
            path = f"M{x1 + 2} {y1 + 13} H{x2 + CW - 6}"
        else:
            path = f"M{x1 + 21} {y1 + 2} V{y2 + CH - 6}"
        ro.append(f'<path class="draw" style="--d:{d + 0.35:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>')
assert not alive
ro.append(txt(TX + 3 * CW - 2, 262, "6 measured, 15 ruled out", 14, LW, extra=' font-weight="600"', cls="fade", d=t_after))
ro.append(caption("Not one pair is missed.", t_after + 0.8, y=286))
figs["RuleOut"] = "\n".join(ro)

# ---------- The code ----------
fast = source_lines("max_area")
figs["Code"] = code_window([colorize(l) for l in fast], y0=6, lh=21, hl=(8, 10))

# ---------- The cost ----------
figs["Cost"] = "\n".join([
    txt(180, 28, "steps for n = 100,000 lines", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 64, "every pair", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="72" width="328" height="24" rx="5" fill="{CORAL}"/>',
    txt(344, 118, "about 5,000,000,000", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=1.2),
    txt(16, 156, "two pointers", 13, MUT, anchor="start", cls="fade", d=1.5),
    f'<rect class="grow" style="--d:1.6s" x="16" y="164" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    txt(28, 182, "under 100,000", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=1.9),
    txt(16, 226, "extra memory: two pointers and a best", 13, MUT, anchor="start", cls="fade", d=2.3),
    caption("Bars drawn to scale.", 2.7, y=276, color=MUT),
])


# ---------- Watch out: moving the taller line ----------
def bug_trace(h):
    l, r, out = 0, len(h) - 1, []
    while l < r:
        side = "left" if h[l] > h[r] else "right"
        out.append((l, r, min(h[l], h[r]), area(h, l, r), side))
        if side == "left":
            l += 1
        else:
            r -= 1
    return out


c16 = 16
BUG = bug_trace(H)
assert [s[3] for s in BUG] == [18, 15, 12, 6, 4, 2]
C = Chart(base=176, unit=14)
bt = [T(c16, "eighteen"), T(c16, "fifteen"), T(c16, "twelve")]
t_28 = T(c16, "twenty eight")
t_keep = T(c16, "The taller line may")
t_eq = T(c16, "When both lines are equal")
# the last three steps are not spoken: run them quickly, then reveal the miss after the last one
bt += [bt[2] + 0.5, bt[2] + 0.95, bt[2] + 1.4]
t_never = max(t_28, bt[-1] + 0.6)
bmv = [bt[k + 1] - 0.3 for k in range(len(BUG) - 1)]
wo = [C.floor(), C.bars()]
for k, (l, r, lvl, a, side) in enumerate(BUG):
    end = bt[k + 1] - 0.1 if k + 1 < len(BUG) else t_never - 0.1
    wo.append(g("out", end, g("fade", bt[k] - 0.1, C.water(l, r, fill=CORAL, op=0.4))))
    if k < len(BUG) - 1:
        wo.append(g("fade", bmv[k], C.bar(l if side == "left" else r, fill=MID)))
fl, fr = BUG[-1][0], BUG[-1][1]
lh = [(bmv[k], -C.step) for k in range(len(BUG) - 1) if BUG[k][4] == "left"]
rh = [(bmv[k], C.step) for k in range(len(BUG) - 1) if BUG[k][4] == "right"]
PY = C.base + 8
wo.append(walk(ptr(C.cx(fl), PY, "left", CORAL), lh))
wo.append(walk(ptr(C.cx(fr), PY, "right", CORAL), rh))
wo.append(g("fade", t_never, C.water(BI, BJ, op=0.25, stroke=LIME, dash=True) + code_txt(C.mid_x(4, 5), C.top(2.4), "28", 20, LIME)))
wo.append(swap_text(180, 250, [f"{s[2]} × {s[1] - s[0]} = {s[3]}" for s in BUG] + ["returns 18, misses 28"], [b - 0.1 for b in bt] + [t_never], fs=17, fill=CORAL))
wo.append(txt(180, 22, "the bug: move the taller line", 14, CORAL, extra=' font-weight="600"', cls="fade", d=0.3))
wo.append(caption("Move the shorter line. Ties: either.", t_eq, y=284, color=LIME, fs=14))
figs["WatchOut"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
