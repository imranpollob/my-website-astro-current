"""Generate the lc-3sum short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-3sum/figures.py src/components/shorts/figures/lc-3sum
Animation timings come from the narration's word timings (public/shorts/lc-3sum/audio/manifest.json).
"""
import json, os, re, sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace, three_sum  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-3sum"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
ORIG = [2, -2, 0, -4, 2, 0, -2]
SORT = sorted(ORIG)
N = len(ORIG)
SRC = sorted(range(N), key=lambda i: ORIG[i])  # original place of each sorted cell
assert SRC == [3, 1, 6, 2, 5, 0, 4]
assert three_sum(ORIG) == [[-4, 2, 2], [-2, 0, 2]]
EV = trace(ORIG)

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def _titles():
    """Title word counts per card, so T() can look in the body only."""
    try:
        import yaml
        d = yaml.safe_load(open(os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")))
    except Exception:
        return None
    return [len(str(d["title"]).split())] + [len(str(c["title"]).split()) if "title" in c else 0 for c in d["cards"]]


TITLE_WORDS = _titles()


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0, default=1.0):
    """Start time of the nth occurrence of phrase in a card's narration body (the cover is card 1)."""
    if not CARDS:
        return default
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    skip = TITLE_WORDS[card - 1] if TITLE_WORDS else 0
    hits = [i for i in range(skip, len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase)
    return c["words"][hits[nth]][0]


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def fmt(v):
    return ("\u2212" if v < 0 else "") + str(abs(v))


def tri(a, b, c_):
    return f"{fmt(a)} + {fmt(b)} + {fmt(c_)}"


def caption(text, d, y=270, color=LIME, fs=15):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d)


def code_txt(x, y, s, fs=16, fill=LW, anchor="middle", cls="", d=None):
    a = f' class="{cls} code"' if cls else ' class="code"'
    st = f' style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a}{st} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{fill}">{esc(s)}</text>'


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def gone(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    return g("out", t_out, g("fade", t_in, inner))


def mv(inner, d, dx=0, dy=0):
    st = f"--d:{d:.2f}s"
    if dx:
        st += f";--dx:{dx:g}px"
    if dy:
        st += f";--dy:{dy:g}px"
    return f'<g class="move" style="{st}">{inner}</g>'


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx) in time order, each layer removes one offset."""
    out = inner
    for d, dx in hops[::-1]:
        out = mv(out, d, dx)
    return out


def swap(x, y, items, fs=18, anchor="middle", font="code", weight=600):
    """items: (text, time, colour). Each shows from its time and is replaced by the next one."""
    parts = []
    for k, (v, t, col) in enumerate(items):
        if k:
            assert t > items[k - 1][1], (v, t, items[k - 1])
        el = (f'<text class="fade {font}" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" '
              f'font-size="{fs}" font-weight="{weight}" fill="{col}">{esc(v)}</text>')
        if k < len(items) - 1:
            el = g("out", items[k + 1][1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def checkmark(x, y, color=LIME):
    return f'<path d="M{x} {y} l7 8 l14 -17" fill="none" stroke="{color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'


def crossmark(x, y, color=CORAL):
    return f'<path d="M{x} {y} l16 16 m0 -16 l-16 16" fill="none" stroke="{color}" stroke-width="4" stroke-linecap="round"/>'


# ---------- the row of cells ----------
CW, CH, STEP, X0 = 40, 38, 46, 22


def ccx(i):
    return X0 + CW / 2 + i * STEP


def cell(i, y, v, fill=LW, ink=G, stroke=None, fs=18, dx=0, h=CH):
    x = X0 + i * STEP + dx
    s = f' stroke="{stroke}" stroke-width="2.5"' if stroke else ""
    return (f'<rect x="{x:g}" y="{y:g}" width="{CW}" height="{h}" rx="7" fill="{fill}"{s}/>'
            + code_txt(x + CW / 2, y + h / 2 + 6.5, fmt(v), fs, ink))


def ring(i, y, color=LIME, w=3, h=CH):
    return f'<rect x="{X0 + i * STEP - 3}" y="{y - 3}" width="{CW + 6}" height="{h + 6}" rx="9" fill="none" stroke="{color}" stroke-width="{w}"/>'


def row(vals, y, **kw):
    return "".join(cell(i, y, v, **kw) for i, v in enumerate(vals))


def tri_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 27:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def tri_down(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-8 -12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y - 16:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


LOFF = 13  # the left pointer sits a little left of its cell's centre, the right one a little right


def side_x(i, side):
    return ccx(i) + (-LOFF if side == "left" else LOFF)


# ---------- code windows ----------
KWS = r"\b(?:def|for|in|while|if|elif|else|return|yield|continue|and)\b"


def colorize(line):
    ind = (len(line) - len(line.lstrip(" "))) // 4
    spans = []
    for tok in re.split(f"({KWS})", line.strip()):
        if tok:
            spans.append((tok, LIME if re.fullmatch(KWS, tok) else LW))
    return ind, spans


def source_lines(fn_name, first=None, last=None):
    """The body of a function in solution.py (docstring dropped), optionally cut to the lines from first to last."""
    src = open(os.path.join(HERE, "solution.py")).read().split("\n")
    start = src.index(next(l for l in src if l.startswith(f"def {fn_name}(")))
    out = [src[start]]
    for l in src[start + 1:]:
        if l.strip() == "" or not l.startswith(" "):
            break
        if l.strip().startswith('"""'):
            continue
        out.append(l)
    if first is not None:
        a = next(i for i, l in enumerate(out) if l.strip() == first)
        b = next(i for i, l in enumerate(out) if l.strip() == last)
        out = out[a:b + 1]
    return out


def code_window(lines, y0=6, lh=21, fs=12, hls=(), d0=0.2):
    """lines: raw source lines. hls: (line indexes, time in, time out or None) highlights."""
    h = len(lines) * lh + 34
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for idxs, t_in, t_out in hls:
        a, b = min(idxs), max(idxs)
        r = f'<rect x="14" y="{y0 + 44 + a * lh - 15}" width="332" height="{(b - a + 1) * lh - 2}" rx="4" fill="{MID}"/>'
        out.append(gone(t_in, t_out, r) if t_out is not None else g("fade", t_in, r))
    for i, line in enumerate(lines):
        ind, parts = colorize(line)
        width = 22 + 16 * ind + 0.6 * fs * len(line.strip())
        assert width < 346, (line, width)
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.1 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    assert y0 + h < 296
    return "\n".join(out)


def chain(items):
    """items: (line indexes, time). Each highlight leaves when the next arrives."""
    return [(idx, t, items[k + 1][1] - 0.05 if k + 1 < len(items) else None) for k, (idx, t) in enumerate(items)]


figs = {}

# ---------- 1. Cover: the list and its answer ----------
DXC = 63  # centres a group of three cells and its "= 0"
figs["Cover"] = "\n".join([
    bold(180, 28, "the list", 13, MUT, cls="fade", d=0.1),
    "".join(g("up", 0.2 + 0.08 * i, cell(i, 38, v)) for i, v in enumerate(ORIG)),
    g("fade", 0.9, f'<path d="M180 90 v20 M172 103 l8 9 l8 -9" fill="none" stroke="{LW}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'),
    bold(180, 140, "every triple that adds to zero", 14, LW, cls="fade", d=1.0),
    g("pop", 1.3, "".join(cell(k, 156, v, fill=LIME, dx=DXC) for k, v in enumerate([-4, 2, 2])) + code_txt(X0 + DXC + 144, 182, "= 0", 20, LW, anchor="start")),
    g("pop", 1.6, "".join(cell(k, 206, v, fill=LIME, dx=DXC) for k, v in enumerate([-2, 0, 2])) + code_txt(X0 + DXC + 144, 232, "= 0", 20, LW, anchor="start")),
    caption("Two different triples.", 2.0, y=276),
])

# ---------- 2. The problem: pick three, add them up ----------
c = 2
t_pick, t_no, t_yes, t_col = T(c, "Pick three numbers"), T(c, "Two zero and two"), T(c, "Minus two zero and two"), T(c, "Collect every triple")
YR = 52
figs["TheProblem"] = "\n".join([
    "".join(g("up", 0.2 + 0.08 * i, cell(i, YR, v)) for i, v in enumerate(ORIG)),
    gone(t_no, t_yes - 0.1, "".join(ring(i, YR, CORAL) for i in (0, 2, 4))),
    g("fade", t_yes, "".join(ring(i, YR, LIME) for i in (1, 2, 0))),
    swap(180, 146, [(f"{tri(2, 0, 2)} = 4", t_no, CORAL), (f"{tri(-2, 0, 2)} = 0", t_yes + 0.2, LIME)], fs=22),
    gone(t_no + 1.2, t_yes - 0.1, crossmark(166, 164)),
    g("pop", t_yes + 1.2, checkmark(166, 172)),
    g("fade", t_col, f'<rect x="28" y="196" width="304" height="62" rx="12" fill="{P}"/>' + txt(60, 232, "found", 13, MUT, anchor="start")),
    g("pop", t_col + 0.3, "".join(cell(k, 208, v, fill=LIME, dx=96, fs=16, h=38) for k, v in enumerate([-2, 0, 2]))),
])

# ---------- 3. A repeat counts only once ----------
c = 3
t_either, t_eight, t_once = T(c, "Take either copy"), T(c, "That is eight ways"), T(c, "but the answer lists")
COP = [(2, "A"), (-2, "A"), (0, "A"), (-4, None), (2, "B"), (0, "B"), (-2, "B")]  # A: earlier copy, B: later copy


def chip(x, y, v, copy, w=40, h=30, fs=15):
    if copy == "B":
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{P}" stroke="{LW}" stroke-width="2"/>'
                + code_txt(x + w / 2, y + h / 2 + 5.5, fmt(v), fs, LW))
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{LW if copy else MID}"/>'
            + code_txt(x + w / 2, y + h / 2 + 5.5, fmt(v), fs, G if copy else MUT))


top = "".join(g("up", 0.2 + 0.08 * i, chip(X0 + i * STEP, 12, v, cp, h=32, fs=16)) for i, (v, cp) in enumerate(COP))
combos = [(a, b, d) for a in "AB" for b in "AB" for d in "AB"]
gapt = (t_eight - t_either - 0.3) / 8
rows3 = []
for k, cb in enumerate(combos):
    col, r = divmod(k, 4)
    x0, y = 24 + col * 172, 80 + r * 38
    el = g("pop", t_either + 0.2 + gapt * k, "".join(chip(x0 + 46 * m, y, v, cb[m]) for m, v in enumerate([-2, 0, 2])))
    rows3.append(el if k == 0 else g("out", t_once + 0.2, el))
figs["Repeats"] = "\n".join([
    top,
    bold(180, 68, "pick either copy of each", 13, MUT, cls="fade", d=t_either),
    *rows3,
    g("fade", t_once + 0.3, f'<rect x="20" y="76" width="144" height="38" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>'),
    swap(180, 262, [("8 ways", t_eight, CORAL), ("1 answer: \u22122, 0, 2", t_once + 0.4, LIME)], fs=20),
])

# ---------- 4. The rules ----------
c = 4
rt = [T(c, "The list holds"), T(c, "Checking every triple"), T(c, "About nine million"), T(c, "Numbers can be"), T(c, "If no triple")]
rules = [("3 \u2264 n \u2264 3,000", "every triple: 4.5 billion steps", CORAL, rt[0], rt[1]),
         ("about n \u00d7 n steps", "9 million is fine", LIME, rt[1] + 1.0, rt[2]),
         ("numbers can be negative", "repeats are common", MUT, rt[3], rt[3] + 1.4),
         ("no triple works", "return an empty list", MUT, rt[4], rt[4] + 1.2)]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rules):
    y = 10 + k * 70
    rp.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>' + code_txt(24, y + 26, rule, 16, LW, anchor="start")))
    rp.append(g("fade", d2, bold(24, y + 48, "\u2192 " + imp, 14, col, anchor="start")))
figs["Rules"] = "\n".join(rp)

# ---------- 5. Think first: fix one number ----------
c = 5
t_take, t_total, t_pair, t_met = T(c, "Take minus four"), T(c, "For a total of zero"), T(c, "So once one number"), T(c, "Have you met")
YF = 70
figs["FixOne"] = "\n".join([
    "".join(g("up", 0.2 + 0.08 * i, cell(i, YF, v)) for i, v in enumerate(ORIG)),
    g("fade", t_take, cell(3, YF, -4, fill=LIME) + tri_down(ccx(3), YF - 6, "fixed")),
    swap(180, 170, [(f"{fmt(-4)} + ? + ? = 0", t_total, LW), ("? + ? = 4", t_total + 2.4, LIME)], fs=26),
    g("fade", t_pair, f'<rect x="50" y="196" width="260" height="42" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
      + bold(180, 223, "a question about a pair", 15, LIME)),
    caption("Have you met a pair question before?", t_met, y=276, color=LW, fs=14),
])

# ---------- 6. Think first: equal numbers side by side ----------
c = 6
t_far, t_order, t_equal, t_how = T(c, "The two twos"), T(c, "Now put the numbers"), T(c, "Equal numbers end up"), T(c, "How could that help")
YT, YS = 64, 172
cells6 = []
for k in range(N):
    src = SRC[k]
    cells6.append(mv(g("up", 0.2 + 0.08 * src, cell(k, YS, ORIG[src])), t_order + 0.1, dx=(src - k) * STEP, dy=YT - YS))
arc = (f'<path class="draw" style="--d:{t_far + 0.6:.2f}s" pathLength="1" d="M{ccx(0):g} {YT - 6} Q{ccx(2):g} {YT - 56} {ccx(4):g} {YT - 6}" '
       f'fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
brk = "".join(g("fade", t_equal + 0.6 * m, f'<path d="M{ccx(k):g} {YS + CH + 8} v7 H{ccx(k + 1):g} v-7" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
              for m, k in enumerate((1, 3, 5)))
figs["SideBySide"] = "\n".join([
    "".join(cells6),
    g("out", t_order, arc),
    gone(t_far + 0.6, t_order, bold(ccx(2), 22, "copies?", 13, LIME)),
    g("fade", t_order + 0.6, bold(180, YS - 14, "in order", 13, MUT)),
    brk,
    caption("A repeat matches its neighbour.", t_how, y=268, color=LW),
])

# ---------- 8. The obvious way: every triple ----------
c = 8
TR = list(combinations(range(N), 3))
SUMS = [ORIG[a] + ORIG[b] + ORIG[d] for a, b, d in TR]
assert len(TR) == 35 and SUMS[:4] == [0, -4, 2, 0] and sum(1 for s in SUMS if s == 0) == 9
t_plain, t_first, t_next, t_then, t_again, t_keep, t_seven = (T(c, "The plain way"), T(c, "The first one adds"), T(c, "The next adds to"),
                                                              T(c, "then two"), T(c, "then zero again"), T(c, "Keep going"), T(c, "Seven numbers make"))
YE = 50
sel_t = [t_plain, t_next, t_then, t_again]
sel = []
for k in range(4):
    a, b, d = TR[k]
    el = "".join(cell(i, YE, ORIG[i], fill=(LIME if SUMS[k] == 0 else MUT)) for i in (a, b, d))
    el += "".join(tri_up(ccx(i), YE + CH + 6, nm, LW) for i, nm in zip((a, b, d), ("1st", "2nd", "3rd")))
    sel.append(gone(sel_t[k], (sel_t[k + 1] - 0.05) if k < 3 else t_keep, el))
quick = list(range(4, 12))
qt = [t_keep + 0.3 * m for m in range(len(quick))]
qsel = []
for m, k in enumerate(quick):
    a, b, d = TR[k]
    el = "".join(cell(i, YE, ORIG[i], fill=(LIME if SUMS[k] == 0 else MUT)) for i in (a, b, d))
    qsel.append(gone(qt[m], qt[m + 1] - 0.02 if m + 1 < len(quick) else qt[m] + 0.3, el))
rd = []
for k, t in zip(range(4), [t_first, t_next + 0.3, t_then + 0.3, t_again + 0.3]):
    a, b, d = TR[k]
    rd.append((f"{tri(ORIG[a], ORIG[b], ORIG[d])} = {fmt(SUMS[k])}", t, LIME if SUMS[k] == 0 else LW))
for m, k in enumerate(quick):
    a, b, d = TR[k]
    rd.append((f"{tri(ORIG[a], ORIG[b], ORIG[d])} = {fmt(SUMS[k])}", qt[m] + 0.05, LIME if SUMS[k] == 0 else LW))
t_end = qt[-1] + 0.3
rd.append(("35 triples in all", t_end, LIME))
cnt = [(f"triple {k + 1} of 35", t, MUT) for k, t in zip(range(4), [t_plain + 0.2, t_next, t_then + 0.3, t_again + 0.3])]
cnt += [(f"triple {k + 1} of 35", qt[m], MUT) for m, k in enumerate(quick)]
cnt.append(("all 35 checked", t_end, MUT))
figs["EveryTriple"] = "\n".join([
    "".join(g("up", 0.2 + 0.08 * i, cell(i, YE, v)) for i, v in enumerate(ORIG)),
    *sel, *qsel,
    f'<rect x="30" y="142" width="300" height="60" rx="12" fill="{P}"/>',
    swap(180, 180, rd, fs=22),
    swap(180, 232, cnt, fs=14, font="", weight=600),
    g("fade", t_seven, bold(180, 268, "7 numbers \u2192 35 triples", 15, LW)),
])

# ---------- 9. Nine hits, two answers ----------
c = 9
t_all, t_nine, t_two, t_once9, t_eightx, t_set = (T(c, "Here are all"), T(c, "Nine of them"), T(c, "But those nine"), T(c, "shows up once"),
                                                 T(c, "shows up eight times"), T(c, "A set keeps"))
CWG, CHG, PX, GY0 = 40, 26, 46, 14
hitidx = [k for k, s in enumerate(SUMS) if s == 0]
single = next(k for k in hitidx if sorted(ORIG[i] for i in TR[k]) == [-4, 2, 2])
assert sum(1 for k in hitidx if sorted(ORIG[i] for i in TR[k]) == [-2, 0, 2]) == 8
gap9 = min(0.07, (t_nine - t_all - 0.5) / 35)
gridc = []
for k, s in enumerate(SUMS):
    r, col = divmod(k, 7)
    x, y = X0 + col * PX, GY0 + r * 32
    gridc.append(g("pop", t_all + gap9 * k, f'<rect x="{x}" y="{y}" width="{CWG}" height="{CHG}" rx="6" fill="{P}"/>' + code_txt(x + CWG / 2, y + 18.5, fmt(s), 14, MUT)))
    if s == 0:
        gridc.append(g("pop", t_nine + 0.12 * hitidx.index(k), f'<rect x="{x}" y="{y}" width="{CWG}" height="{CHG}" rx="6" fill="{LIME}"/>' + code_txt(x + CWG / 2, y + 18.5, "0", 14, G)))
        if k == single:
            gridc.append(g("fade", t_once9, f'<rect x="{x - 2}" y="{y - 2}" width="{CWG + 4}" height="{CHG + 4}" rx="7" fill="{LW}"/>' + code_txt(x + CWG / 2, y + 18.5, "0", 14, G)))
LY = 214
figs["NineHits"] = "\n".join(gridc + [
    g("fade", t_two, bold(180, 196, "9 hits, but only 2 different triples", 14, LW)),
    g("pop", t_once9, f'<rect x="40" y="{LY + 2}" width="26" height="18" rx="4" fill="{LW}"/>' + code_txt(80, LY + 17, "[\u22124, 2, 2]  \u00d7 1", 16, LW, anchor="start")),
    g("pop", t_eightx, f'<rect x="40" y="{LY + 32}" width="26" height="18" rx="4" fill="{LIME}"/>' + code_txt(80, LY + 47, "[\u22122, 0, 2]  \u00d7 8", 16, LIME, anchor="start")),
    caption("A set keeps each different triple once.", t_set, y=288, color=LW, fs=13),
])

# ---------- 10. The cost of every triple ----------
c = 10
brute = source_lines("three_sum_brute", "for i in range(n):", "found.add(tuple(t))")
assert len(brute) == 6
t_cube, t_forced, t_again10 = T(c, "For three thousand"), T(c, "Once two numbers"), T(c, "And the same triple")
figs["BruteCost"] = "\n".join([
    code_window(brute, y0=6, lh=21, hls=chain([((2,), t_forced), ((5,), t_again10)])),
    bold(180, 192, "7 numbers: 35 triples", 14, MUT, cls="fade", d=1.6),
    bold(180, 220, "3,000 numbers: about 4,500,000,000", 14, CORAL, cls="fade", d=t_cube + 0.8),
    swap(180, 262, [("Two numbers decide the third.", t_forced + 0.8, LW), ("The same triple, again and again.", t_again10 + 0.8, LW)], fs=14, font=""),
])

# ---------- the sorted row with a first number and two pointers ----------
YW = 66  # y of the cell row on the walk cards


def dim(i, t, y=YW):
    return g("fade", t, cell(i, y, SORT[i], fill=MID, ink=MUT))


# ---------- 11. The key idea ----------
c = 11
t_sort, t_fix, t_opp, t_ends, t_inward, t_nextf = (T(c, "Sort the list"), T(c, "Fix the first number"), T(c, "so the other two"),
                                                  T(c, "Put one pointer"), T(c, "walk them inward"), T(c, "Then fix the next"))
YK_T, YK = 34, 118
slide = "".join(mv(g("up", 0.2 + 0.08 * SRC[k], cell(k, YK, ORIG[SRC[k]])), t_sort + 0.2, dx=(SRC[k] - k) * STEP, dy=YK_T - YK) for k in range(N))
PYK = YK + CH + 8
set_a = "".join([
    g("fade", t_fix, cell(0, YK, SORT[0], fill=LIME) + tri_down(ccx(0), YK - 6, "first")),
    g("pop", t_ends, walk(tri_up(side_x(5, "right"), PYK, "right"), [(t_inward + 0.1, STEP)])),
    g("pop", t_ends, walk(tri_up(side_x(2, "left"), PYK, "left"), [(t_inward, -STEP)])),
])
set_b = "".join([
    cell(0, YK, SORT[0], fill=MID, ink=MUT), cell(1, YK, SORT[1], fill=LIME), tri_down(ccx(1), YK - 6, "first"),
    tri_up(side_x(6, "right"), PYK, "right"), tri_up(side_x(2, "left"), PYK, "left"),
])
figs["KeyIdea"] = "\n".join([
    slide,
    g("out", t_nextf, set_a),
    g("fade", t_nextf + 0.1, set_b),
    swap(180, 232, [(f"first {fmt(-4)}: the pair adds to 4", t_opp, LW), (f"first {fmt(-2)}: the pair adds to 2", t_nextf + 0.5, LW)], fs=16, font=""),
    caption("Fix one. Walk the ends of the rest.", t_ends + 1.0, y=272),
])

# ---------- 12. Why it works: only look right ----------
c = 12
t_small, t_when, t_left = T(c, "In order every"), T(c, "So when a number"), T(c, "The numbers on its left")
YR12 = 92
figs["WhyRight"] = "\n".join([
    row(SORT, YR12),
    gone(t_small + 1.0, t_when - 0.1, "".join(ring(i, YR12, LIME) for i in (1, 3, 6)) + tri_down(ccx(1), YR12 - 6, "smallest")),
    g("fade", t_when, cell(1, YR12, SORT[1], fill=LIME) + tri_down(ccx(1), YR12 - 6, "first")),
    g("fade", t_when + 0.4, f'<path d="M{X0 + 2 * STEP} {YR12 + CH + 14} v8 H{X0 + 6 * STEP + CW} v-8" fill="none" stroke="{LIME}" stroke-width="3"/>'
      + bold(ccx(4) - 2, YR12 + CH + 46, "search only here", 14, LIME)),
    g("fade", t_left, cell(0, YR12, SORT[0], fill=MID, ink=MUT)),
    g("fade", t_left + 0.2, bold(ccx(0), YR12 + CH + 46, "had its turn", 13, MUT)),
    caption("Each triple is found from its smallest number.", t_left + 1.8, y=270, color=LW, fs=14),
])


# ---------- the walk cards ----------
def found_line(entries, y=268):
    """entries: (triple, time). The label is always there."""
    out = [txt(16, y, "found", 13, MUT, anchor="start")]
    for n, (t3, t) in enumerate(entries):
        s = "[" + ", ".join(fmt(v) for v in t3) + "]"
        out.append(g("pop", t, code_txt(70 + n * 124, y, s, 14, LIME, anchor="start")))
    return "\n".join(out)


def pointer(side, start, moves, t_show):
    """moves: (time, delta in cells). Drawn at its end cell; it slides in from where it started."""
    end = start + sum(d for _, d in moves)
    return g("pop", t_show, walk(tri_up(side_x(end, side), YW + CH + 8, side), [(t, -d * STEP) for t, d in moves]))


def first_marker(i, t_show, color=LIME, label="first"):
    return g("pop", t_show, tri_down(ccx(i), YW - 6, label, color))


def panel(y=150):
    return f'<rect x="30" y="{y}" width="300" height="82" rx="12" fill="{P}"/>'


# ---- 13. walk: first number minus four ----
c = 13
t_fix, t_ls = T(c, "Fix minus four"), T(c, "Left starts on")
ev = [T(c, "The total is minus four"), T(c, "Minus four again"), T(c, "Then minus two", 0), T(c, "Then minus two", 1), T(c, "Now minus four two and two")]
t_small1, t_lm, t_match, t_rec = T(c, "too small"), T(c, "so left moves"), T(c, "A match"), T(c, "Record it")
E0 = [e for e in EV if e[0] == "eval" and e[1] == 0]
assert [e[5] for e in E0] == ["left", "left", "left", "left", "match"]
lm = [(t_lm + 0.4, 1)] + [(ev[k] - 0.5, 1) for k in range(2, 5)]
assert all(lm[k][0] < ev[k + 1] for k in range(4))
items, verd = [], []
for k, (_, i, l, r, total, how) in enumerate(E0):
    items.append((f"{tri(SORT[i], SORT[l], SORT[r])} = {fmt(total)}", ev[k], LIME if how == "match" else LW))
    verd.append(("too small: move left" if how == "left" else "match!", t_small1 if k == 0 else ev[k] + 0.3, LIME if how == "match" else MUT))
figs["WalkFirst"] = "\n".join([
    row(SORT, YW),
    *[dim(1 + k, lm[k][0]) for k in range(4)],
    g("fade", t_fix, cell(0, YW, SORT[0], fill=LIME)),
    first_marker(0, t_fix),
    bold(180, 26, f"first {fmt(-4)}: the pair must add to 4", 15, LW, cls="fade", d=t_fix),
    pointer("left", 1, lm, t_ls),
    pointer("right", 6, [], t_ls),
    panel(),
    swap(180, 186, items, fs=21),
    swap(180, 218, verd, fs=14, font="", weight=600),
    g("fade", t_match + 0.2, ring(5, YW) + ring(6, YW)),
    found_line([((-4, 2, 2), t_rec)]),
])

# ---- 14. walk: first number minus two ----
c = 14
t_fix, t_ls = T(c, "Fix minus two"), T(c, "Left starts on")
t_tot, t_sm, t_lm = T(c, "The total is minus two"), T(c, "too small"), T(c, "so left moves")
t_now, t_mt, t_both = T(c, "Now minus two zero"), T(c, "A match"), T(c, "Move both in")
t_but, t_skip = T(c, "Left now sits on another"), T(c, "so left skips it")
E1 = [e for e in EV if e[0] == "eval" and e[1] == 1]
assert [e[5] for e in E1] == ["left", "match"] and ("skip_left", 1, 4) in EV
lmv = [(t_lm + 0.4, 1), (t_both + 0.3, 1), (t_skip + 0.1, 1)]
rmv = [(t_both + 0.3, -1)]
figs["WalkSkip"] = "\n".join([
    row(SORT, YW),
    dim(0, 0.2), dim(2, lmv[0][0]), dim(3, lmv[1][0]), dim(6, rmv[0][0]), dim(4, lmv[2][0]),
    g("fade", t_fix, cell(1, YW, SORT[1], fill=LIME)),
    first_marker(1, t_fix),
    bold(180, 26, f"first {fmt(-2)}: the pair must add to 2", 15, LW, cls="fade", d=t_fix),
    pointer("left", 2, lmv, t_ls),
    pointer("right", 6, rmv, t_ls),
    panel(),
    swap(180, 186, [(f"{tri(-2, -2, 2)} = {fmt(-2)}", t_tot, LW), (f"{tri(-2, 0, 2)} = 0", t_now, LIME), (f"{tri(-2, 0, 2)} = 0", t_but, CORAL)], fs=21),
    swap(180, 218, [("too small: move left", t_sm, MUT), ("match!", t_mt, LIME), ("same triple again", t_but + 0.3, CORAL), ("repeat: left skips it", t_skip, LIME)], fs=14, font="", weight=600),
    gone(t_mt + 0.2, t_both + 0.2, ring(3, YW) + ring(6, YW)),
    g("fade", t_but, ring(4, YW, CORAL) + ring(5, YW, CORAL)),
    found_line([((-4, 2, 2), 0.25), ((-2, 0, 2), t_mt + 0.3)]),
])

# ---- 15. walk: skip repeated first numbers ----
c = 15
t_next, t_rpt = T(c, "Next comes"), T(c, "It repeats the first")
t_fz, t_z, t_big, t_rm = T(c, "Fix zero"), T(c, "Zero zero and two"), T(c, "too big"), T(c, "so right moves")
t_still, t_meet, t_nz, t_ans = T(c, "Still too big"), T(c, "The pointers meet"), T(c, "The next zero"), T(c, "The answer has")
E3 = [e for e in EV if e[0] == "eval" and e[1] == 3]
assert [e[5] for e in E3] == ["right", "right"] and ("skip_dup", 2) in EV and ("skip_dup", 4) in EV
r15 = [(t_rm + 0.3, -1), (t_meet + 0.3, -1)]
figs["WalkRest"] = "\n".join([
    row(SORT, YW),
    dim(0, 0.2), dim(1, 0.2),
    # the second minus two: a repeat of the one before it
    gone(t_next, t_fz, cell(2, YW, SORT[2], fill=CORAL, ink=INK) + ring(1, YW, CORAL)),
    gone(t_next, t_fz, tri_down(ccx(2), YW - 6, "repeat", CORAL)),
    g("fade", t_fz, cell(2, YW, SORT[2], fill=MID, ink=MUT)),
    # zero: the next first number
    gone(t_fz, t_nz, cell(3, YW, SORT[3], fill=LIME)),
    gone(t_fz, t_nz, tri_down(ccx(3), YW - 6, "first")),
    gone(t_fz, t_nz, bold(180, 26, "first 0: the pair must add to 0", 15, LW)),
    g("out", t_nz, g("pop", t_fz + 0.2, walk(tri_up(side_x(4, "left"), YW + CH + 8, "left"), []) + walk(tri_up(side_x(4, "right"), YW + CH + 8, "right"), [(t, -d * STEP) for t, d in r15]))),
    dim(6, r15[0][0]), dim(5, r15[1][0]),
    g("fade", t_nz, cell(3, YW, SORT[3], fill=MID, ink=MUT)),
    # the repeated zero
    g("fade", t_nz, cell(4, YW, SORT[4], fill=CORAL, ink=INK) + ring(3, YW, CORAL)),
    g("pop", t_nz, tri_down(ccx(4), YW - 6, "repeat", CORAL)),
    g("fade", t_fz, panel()),
    swap(180, 186, [("0 + 0 + 2 = 2", t_z, LW), ("pointers meet", t_meet, MUT)], fs=21),
    swap(180, 218, [("too big: move right", t_big, MUT), ("still too big", t_still, MUT), ("no pair adds to 0", t_meet + 0.5, MUT)], fs=14, font="", weight=600),
    found_line([((-4, 2, 2), 0.25), ((-2, 0, 2), 0.3)]),
    g("fade", t_ans, f'<rect x="10" y="249" width="340" height="30" rx="9" fill="none" stroke="{LIME}" stroke-width="2.5"/>'),
])

# ---------- 16/17. The code ----------
c = 16
three = source_lines("three_sum")
assert len(three) == 9
figs["CodeOuter"] = code_window(three, y0=14, lh=24, hls=chain([((1,), T(c, "Sort the list")), ((3,), T(c, "Then take each place")),
                                                                  ((4, 5), T(c, "If it equals")), ((6, 7), T(c, "Otherwise ask"))]))
c = 17
pr = source_lines("pairs")
assert len(pr) == 14
figs["CodePairs"] = code_window(pr, y0=6, lh=17, hls=chain([((1,), T(c, "Low starts")), ((3, 4, 5), T(c, "Too small moves")), ((6, 7), T(c, "Too big moves")),
                                                              ((9,), T(c, "On a match")), ((10, 11), T(c, "move both in")), ((12, 13), T(c, "slide low"))]))

# ---------- 18. The cost ----------
c = 18
t_n3, t_sorting, t_mem = T(c, "For three thousand"), T(c, "Sorting adds"), T(c, "Extra memory")
figs["Cost"] = "\n".join([
    bold(180, 28, "steps for n = 3,000 numbers", 14, LW, cls="fade", d=0.1),
    txt(16, 64, "every triple", 13, MUT, anchor="start", cls="fade", d=0.3),
    f'<rect class="grow" style="--d:.4s" x="16" y="72" width="328" height="24" rx="5" fill="{CORAL}"/>',
    bold(344, 118, "about 4,500,000,000", 14, CORAL, anchor="end", cls="fade", d=1.2),
    txt(16, 156, "sort, then walk", 13, MUT, anchor="start", cls="fade", d=t_n3),
    f'<rect class="grow" style="--d:{t_n3 + 0.1:.2f}s" x="16" y="164" width="3" height="24" rx="1.5" fill="{LIME}"/>',
    bold(28, 182, "at most 9,000,000", 14, LIME, anchor="start", cls="fade", d=t_n3 + 0.5),
    txt(16, 226, "sorting: about 35,000 steps", 13, MUT, anchor="start", cls="fade", d=t_sorting),
    txt(16, 250, "extra memory: just the sorted copy", 13, MUT, anchor="start", cls="fade", d=t_mem),
    caption("Bars drawn to scale.", t_mem + 1.0, y=282, color=MUT),
])

# ---------- 19. Watch out ----------
c = 19
t_none, t_four, t_skipq, t_before, t_nextc, t_loses = (T(c, "With no skipping"), T(c, "four times"), T(c, "So skip repeats"),
                                                       T(c, "But compare with"), T(c, "Comparing with the next"), T(c, "loses the triple"))
bug = bold(180, 26, "no skipping at all:", 14, CORAL, cls="fade", d=0.3)
tags = ["", "first \u22122", "first \u22122, again", "second \u22122", "second \u22122, again"]
vals_bug = [((-4, 2, 2), LIME)] + [((-2, 0, 2), CORAL)] * 4
rr = []
t0 = t_none + 0.8
for k, (t3, col) in enumerate(vals_bug):
    tt = t0 + k * (max(t_four + 0.8, t0 + 2.0) - t0) / 5
    y = 56 + k * 22
    rr.append(g("pop", tt, code_txt(60, y, "[" + ", ".join(fmt(v) for v in t3) + "]", 15, col, anchor="start")))
    if tags[k]:
        rr.append(g("fade", tt + 0.1, txt(180, y, tags[k], 13, CORAL, anchor="start")))
YB, DXB = 188, 92  # the three cells of the second bug sit in the middle of their panel


def bx(i):
    return ccx(i) + DXB


cells_b = "".join(cell(k, YB, v, h=34, fs=16, dx=DXB) for k, v in enumerate([-2, -2, 4]))


def arrow(a, b, color):
    return (f'<path d="M{bx(a):g} {YB + 46} v8 H{bx(b):g} v-8 m-4 5 l4 -6 l4 6" fill="none" stroke="{color}" '
            f'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')


figs["WatchOut"] = "\n".join([
    bug, *rr,
    g("fade", t_before, f'<rect x="16" y="164" width="328" height="118" rx="12" fill="{P}"/>'),
    g("fade", t_before, cells_b),
    gone(t_before + 0.2, t_nextc - 0.05, arrow(1, 0, LIME)),
    g("fade", t_nextc, arrow(0, 1, CORAL) + f'<rect x="{X0 + DXB - 3}" y="{YB - 3}" width="{CW + 6}" height="40" rx="9" fill="none" stroke="{CORAL}" stroke-width="3"/>'),
    swap(180, 270, [("compare with the one before: right", t_before + 0.2, LIME), ("compare with the next one: wrong", t_nextc, CORAL),
                    ("\u22122, \u22122, 4 is lost", t_loses, CORAL)], fs=14, font=""),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    body = "\n".join(l for l in body.split("\n") if l.strip())
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
