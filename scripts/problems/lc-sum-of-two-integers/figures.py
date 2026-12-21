"""Generate the lc-sum-of-two-integers short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-sum-of-two-integers/figures.py src/components/shorts/figures/lc-sum-of-two-integers
Walk timings come from public/shorts/lc-sum-of-two-integers/audio/manifest.json when it exists;
before narration they are estimated from word positions.
Set SHORT_YAML to read a draft card file from somewhere else (used before the YAML is in place).
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import column_trace, loop_trace, rounds, to_signed  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-sum-of-two-integers"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

A, B = 10, 7
PAIRS = loop_trace(A, B)
assert PAIRS == [(10, 7), (13, 4), (9, 8), (1, 16), (17, 0)]
COLS = column_trace(A, B, 5)
assert COLS == [(0, 1, 0, 1, 0), (1, 1, 0, 0, 1), (0, 1, 1, 0, 1), (1, 0, 1, 0, 1), (0, 0, 1, 1, 0)]
NEG1 = loop_trace(-1, 1, 8)
assert NEG1[0] == (255, 1) and NEG1[-1] == (0, 0) and len(NEG1) == 9
NEG2 = loop_trace(1, -11, 8)
assert NEG2 == [(1, 245), (244, 2), (246, 0)] and to_signed(246, 8) == -10
assert rounds(A, B) == 4 and rounds(1, -1) == 32


# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
TITLES = {}   # title -> 1-based card number (cover is 1)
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


def words_of(c):
    return WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = words_of(c)
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def end_of(c):
    return words_of(c)[-1][1]


# ---------- helpers (from the two-pointers and coin-change templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=15, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="5" fill="{fill}"{stroke}/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 340, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra and cls:
        extra, cls = extra.replace(' class="code"', ""), cls + " code"
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    extra = ' font-weight="600"' + (' class="code"' if code else "")
    return txt(x, y, s, fs, fill, anchor, extra, cls, d)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def flash(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def walk2(inner, hops):
    """hops: (time, dx, dy). Each layer slides from its offset to its place; the first layer is outermost."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px;--dy:{dy}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", weight="600", code=True):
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
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="7" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def readout_box(d=0.2, y=194, h=58):
    return f'<rect class="fade" style="--d:{d:.2f}s" x="14" y="{y}" width="332" height="{h}" rx="12" fill="{P}"/>'


def hop(x1, y1, x2, y2, lift, color, w=2.4, head=6, badge=None, u=0.5):
    """A curved arrow from (x1, y1) to (x2, y2), bowed up by `lift`, with an optional badge on it."""
    cx, cy = (x1 + x2) / 2, min(y1, y2) - lift
    a = math.atan2(y2 - cy, x2 - cx)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    out = (f'<path d="M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
           f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')
    if badge is not None:
        mx = (1 - u) ** 2 * x1 + 2 * u * (1 - u) * cx + u * u * x2
        my = (1 - u) ** 2 * y1 + 2 * u * (1 - u) * cy + u * u * y2
        out += (f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="9" fill="{color}"/>'
                f'<text x="{mx:.1f}" y="{my + 4.3:.1f}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{G}">{badge}</text>')
    return out


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return", "if", "not", "else", "and", "while"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and parts[-1][1] == col:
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
    return [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]




# ---------- bit helpers ----------
CW, GAP = 34, 4


def rw(n, w=CW, gap=GAP):
    return n * (w + gap) - gap


def bx(x0, k, w=CW, gap=GAP):
    """Left edge of the k-th cell from the left."""
    return x0 + k * (w + gap)


def bit_cell(x, y, v, w=CW, h=32, state=None, fs=16, cls="", d=None):
    return cell(x, y, w, h, v, state or ("on" if v else "panel"), fs, cls, d)


def brow(x0, y, value, n, w=CW, gap=GAP, h=32, fs=16, states=None, cls="", d=None):
    """n bit cells for `value`, most significant on the left. states maps a bit position (0 is the lowest) to a cell state."""
    body = "".join(bit_cell(bx(x0, k, w, gap), y, (value >> (n - 1 - k)) & 1, w, h, (states or {}).get(n - 1 - k), fs)
                   for k in range(n))
    return g(cls, d, body) if cls else body


def bcx(x0, i, n, w=CW, gap=GAP):
    """Centre x of bit position i (0 is the lowest) in an n bit row."""
    return bx(x0, n - 1 - i, w, gap) + w / 2


def lbl(x, y, s, anchor="end", fs=13, fill=MUT, cls="", d=None, code=False):
    return txt(x, y, s, fs, fill, anchor, ' class="code"' if code else "", cls, d)


def ring_around(x, y, w, h, color=LIME, d=None, cls="fade"):
    el = ring(x, y, w, h, color)
    return g(cls, d, el) if d is not None else el


def hold(body, t_in, t_out):
    """body shows from t_in to t_out."""
    return g("out", t_out, g("fade", t_in, body))


figs = {}


# ---------- Cover ----------
X0 = 100
cv = []
for lab, v, y in [("10", A, 40), ("7", B, 84)]:
    cv.append(lbl(88, y + 23, lab, "end", 22, LW))
    cv.append(brow(X0, y, v, 5))
# the banned plus
cv.append(f'<circle cx="38" cy="100" r="15" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
          f'<text x="38" y="108" text-anchor="middle" font-size="22" font-weight="600" fill="{CORAL}">+</text>'
          f'<line x1="27" y1="111" x2="49" y2="89" stroke="{CORAL}" stroke-width="2.5" stroke-linecap="round"/>')
cv.append(f'<line x1="28" y1="132" x2="332" y2="132" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>')
cv.append(lbl(88, 172 + 23, "17", "end", 22, LIME))
cv.append(brow(X0, 172, A + B, 5, states={i: "hit" for i in range(5) if ((A + B) >> i) & 1}))
cv.append(bold(180, 244, "no + and no \u2212", 22, CORAL))
cv.append(txt(180, 274, "only bits do the work", 15, MUT))
figs["Cover"] = "\n".join(cv)


# ---------- The problem ----------
C = card("Add two numbers with no plus")
p_sum, p_ban, p_rows = at(C, "return their sum"), at(C, "plus and minus"), at(C, "ten and seven")
p_ans = at(C, "the answer is seventeen")
pq = [g("fade", 0.3, lbl(88, 62, "a", "end", 22, MUT) + lbl(88, 106, "b", "end", 22, MUT) + lbl(88, 194, "sum", "end", 18, MUT))]
pq.append(g("fade", p_rows, lbl(298, 62, "= 10", "start", 18, LW) + lbl(298, 106, "= 7", "start", 18, LW)
            + brow(X0, 40, A, 5) + brow(X0, 84, B, 5)))
pq.append(g("fade", p_sum, f'<line x1="28" y1="132" x2="332" y2="132" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>'))
pq.append(g("pop", p_ban, g("shake", p_ban + 0.5,
          f'<circle cx="38" cy="100" r="15" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'
          f'<text x="38" y="108" text-anchor="middle" font-size="22" font-weight="600" fill="{CORAL}">+</text>'
          f'<line x1="27" y1="111" x2="49" y2="89" stroke="{CORAL}" stroke-width="2.5" stroke-linecap="round"/>')))
pq.append(hold("".join(bit_cell(bx(X0, k), 172, "?", state="panel") for k in range(5)), p_sum, p_ans - 0.05))
pq.append(g("fade", p_ans, brow(X0, 172, A + B, 5, states={i: "hit" for i in range(5) if ((A + B) >> i) & 1})
            + lbl(298, 194, "= 17", "start", 18, LIME)))
pq.append(caption("get there without + or \u2212", p_ans + 1.0, y=262, color=CORAL))
figs["TheProblem"] = "\n".join(pq)


# ---------- The rules ----------
C = card("Bit tricks are allowed")
r_range, r_ban, r_ok = at(C, "each number is between"), at(C, "the plus and minus"), at(C, "working on the bits")
rl = [g("fade", r_range, f'<line x1="30" y1="62" x2="330" y2="62" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round"/>'
        + "".join(f'<line x1="{x}" y1="54" x2="{x}" y2="70" stroke="{LW}" stroke-width="2.5"/>' for x in (30, 180, 330))
        + lbl(30, 94, "\u22121000", "middle", 15, LW) + lbl(180, 94, "0", "middle", 15, LW) + lbl(330, 94, "1000", "middle", 15, LW)
        + lbl(105, 40, "negative too", "middle", 14, LIME) + lbl(255, 40, "positive", "middle", 14, MUT))]
rl.append(g("up", r_ban, f'<rect x="12" y="118" width="160" height="116" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + bold(92, 144, "banned", 16, CORAL)
            + "".join(f'<circle cx="{cx}" cy="186" r="24" fill="none" stroke="{CORAL}" stroke-width="3"/>'
                      f'<text x="{cx}" y="196" text-anchor="middle" font-size="30" font-weight="600" fill="{CORAL}">{ch}</text>'
                      f'<line x1="{cx - 17}" y1="203" x2="{cx + 17}" y2="169" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>'
                      for cx, ch in ((58, "+"), (126, "\u2212")))))
rl.append(g("up", r_ok, f'<rect x="188" y="118" width="160" height="116" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(268, 144, "allowed", 16, LIME)
            + bold(268, 180, "&   |   ^", 20, LW, code=True) + bold(268, 214, "~   <<   >>", 20, LW, code=True)))
rl.append(caption("so the work happens on the bits", r_ok + 1.2, y=272))
figs["Rules"] = "\n".join(rl)


# ---------- Think first: one column of bits ----------
C = card("What does one column")
o_head, o_rows = at(C, "add two bits"), at(C, "look at all four")
o_dig, o_car = at(C, "when is the digit"), at(C, "when is the carry")
OX = {"a": 28, "plus": 76, "b": 92, "eq": 142, "carry": 168, "digit": 212}
CASES = [(0, 0), (0, 1), (1, 0), (1, 1)]
RYS = [74, 120, 166, 212]
oc = [g("fade", o_head, lbl(OX["carry"] + 17, 54, "carry", "middle", 13, MUT) + lbl(OX["digit"] + 17, 54, "digit", "middle", 13, MUT)
        + lbl(OX["a"] + 17, 54, "bit", "middle", 13, MUT) + lbl(OX["b"] + 17, 54, "bit", "middle", 13, MUT))]
for k, ((x, y), ry) in enumerate(zip(CASES, RYS)):
    t = o_rows + 0.35 * k
    carry, digit = (x + y) >> 1, (x + y) & 1
    body = (bit_cell(OX["a"], ry, x, 34, 34, fs=16) + lbl(OX["plus"] + 8, ry + 23, "+", "middle", 20, LW) + bit_cell(OX["b"], ry, y, 34, 34, fs=16)
            + lbl(OX["eq"] + 8, ry + 23, "=", "middle", 20, LW)
            + bit_cell(OX["carry"], ry, carry, 34, 34, "off" if not carry else "on") + bit_cell(OX["digit"], ry, digit, 34, 34, "off" if not digit else "on"))
    oc.append(g("up", t, body))
# the digit is one on the middle two rows; the carry is one on the last row
oc.append(g("fade", o_dig, ring(OX["digit"], RYS[1], 34, RYS[2] + 34 - RYS[1], LIME)))
oc.append(g("fade", o_car, ring(OX["carry"], RYS[3], 34, 34, LIME)))
oc.append(caption("a digit that stays, a carry that moves on", o_car + 1.2, y=272))
figs["OneColumn"] = "\n".join(oc)


# ---------- The obvious way: column by column ----------
C = card("Add column by column")
K0, KW_, KG = 68, 40, 6


def kx(i):
    """Left edge of bit position i (0 is the rightmost column) in the five column grid."""
    return bx(K0, 4 - i, KW_, KG)


t_col = [at(C, "zero plus one is"), at(C, "one plus one"), at(C, "zero plus one plus"), at(C, "one plus the carry", 0, 2), at(C, "last the carry")]
t_ans, t_17 = at(C, "the answer is"), at(C, "which is seventeen")
CY = {"carry": 38, "a": 80, "b": 122, "sum": 178}
cl = [g("fade", 0.3, lbl(60, CY["carry"] + 19, "carry", "end", 13) + lbl(60, CY["a"] + 22, "a", "end", 16, LW) + lbl(60, CY["b"] + 22, "b", "end", 16, LW)
        + lbl(60, CY["sum"] + 24, "sum", "end", 16, LW) + lbl(300, CY["a"] + 22, "= 10", "start", 15, LW) + lbl(300, CY["b"] + 22, "= 7", "start", 15, LW)
        + "".join(f'<rect x="{kx(i)}" y="{CY["carry"]}" width="{KW_}" height="28" rx="5" fill="none" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 3"/>' for i in range(5))
        + brow(K0, CY["a"], A, 5, KW_, KG, 34, 16) + brow(K0, CY["b"], B, 5, KW_, KG, 34, 16)
        + f'<line x1="66" y1="168" x2="294" y2="168" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>')]
for i, (xa, yb, cin, dig, cout) in enumerate(COLS):
    cl.append(g("pop", t_col[i] + 0.35, bit_cell(kx(i), CY["sum"], dig, KW_, 36, "hit" if dig else "panel")))
    if cout and i < 4:
        cl.append(g("pop", t_col[i] + 0.2, bit_cell(kx(i + 1), CY["carry"], 1, KW_, 28, "hit", 14)))
ring_col = f'<rect x="{kx(4) - 4}" y="32" width="{KW_ + 8}" height="194" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
pointer = g("fade", t_col[0] - 0.3, walk2(ring_col, [(t_col[j] - 0.2, KW_ + KG, 0) for j in range(1, 5)]))
cl.append(g("out", t_ans - 0.05, pointer))
cl.append(g("fade", t_ans, ring(K0, CY["sum"], rw(5, KW_, KG), 36, LIME)))
cl.append(g("fade", t_17, lbl(300, CY["sum"] + 24, "= 17", "start", 16, LIME)))
figs["Columns"] = "\n".join(cl)


# ---------- The cost of the column way ----------
C = card("It works, but one column")
cc_start, cc_wait, cc_all = at(C, "the loop makes"), at(C, "each pass waits"), at(C, "could every column")
GX0, GW, GH, GG = 21, 17, 26, 3
GRID_Y = [76, 110]
step = 0.07
cs = [txt(180, 54, "thirty two columns, one pass each", 14, MUT, cls="fade", d=cc_start)]
for row in range(2):
    for k in range(16):
        # the bottom row holds the low bits, and each row is lit from its right end to its left
        order = (1 - row) * 16 + (15 - k)
        cs.append(f'<rect class="lit" style="--d:{cc_start + 0.3 + order * step:.2f}s" x="{GX0 + k * (GW + GG)}" y="{GRID_Y[row]}" width="{GW}" height="{GH}" rx="4" fill="{LW}"/>')
cs.append(g("fade", cc_wait, bold(180, 172, "each one waits for the one before", 15, CORAL)))
cs.append(g("fade", cc_wait + 0.2, arrow(300, 188, 40, 188, CORAL, 2, 6)))
cs.append(g("fade", cc_all, f'<rect x="{GX0 - 6}" y="{GRID_Y[0] - 8}" width="{16 * (GW + GG) + 5}" height="{GRID_Y[1] + GH - GRID_Y[0] + 16}" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
cs.append(g("pop", cc_all + 0.3, bold(180, 244, "all at once?", 26, LIME)))
figs["ColumnsCost"] = "\n".join(cs)


# ---------- The key idea ----------
C = card("Add the digits")
k_xor, k_and, k_shift, k_sum = at(C, "xor gives"), at(C, "and finds"), at(C, "shift the carries"), at(C, "the sum is")
k_pat = at(C, "this is bit")
ki = [g("fade", 0.3, bit_cell(110, 14, "a", 60, 34, "on", 18) + bit_cell(190, 14, "b", 60, 34, "on", 18))]
ki.append(hold(f'<rect x="30" y="92" width="300" height="60" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
               + bold(180, 118, "Coding Patterns, Part 13", 16, LIME) + bold(180, 140, "Bitwise XOR", 16, LW), k_pat, k_xor - 0.4))
ki.append(g("fade", k_xor, arrow(150, 54, 100, 94, LIME, 2.5, 7)))
ki.append(g("up", k_xor, f'<rect x="14" y="98" width="160" height="92" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(94, 134, "a ^ b", 26, LIME, code=True) + txt(94, 160, "digit of every", 14, MUT) + txt(94, 178, "column at once", 14, MUT)))
ki.append(g("fade", k_and, arrow(210, 54, 260, 94, LIME, 2.5, 7)))
ki.append(g("up", k_and, f'<rect x="186" y="98" width="160" height="92" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(266, 134, "(a & b) << 1", 19, LIME, code=True) + txt(266, 160, "every carry, one", 14, MUT) + txt(266, 178, "column to the left", 14, MUT)))
ki.append(g("fade", k_shift, f'<line x1="268" y1="142" x2="326" y2="142" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>'))
ki.append(g("fade", k_sum, arrow(94, 192, 130, 214, LW, 2.5, 7) + arrow(266, 192, 230, 214, LW, 2.5, 7)))
ki.append(g("up", k_sum, f'<rect x="14" y="216" width="332" height="46" rx="12" fill="{P}" stroke="{LW}" stroke-width="2"/>'
            + bold(180, 246, "a + b = digits + carries", 19, LW, code=True)))
ki.append(caption("repeat until no carry is left", k_sum + 1.0, y=284))
figs["KeyIdea"] = "\n".join(ki)


# ---------- Why it works: shifting puts each carry in place ----------
C = card("Shifting puts each carry")
s_carry, s_twice, s_shift = at(C, "a carry belongs"), at(C, "worth twice"), at(C, "shifting left by one")
s_eq, s_new, s_same = at(C, "then ten plus seven"), at(C, "thirteen plus four"), at(C, "the same sum")
SX0, SW, SG = 68, 40, 6
assert (A & B) == 2 and ((A & B) << 1) == 4
sc = [g("fade", s_carry, "".join(lbl(bx(SX0, 4 - i, SW, SG) + SW / 2, 26, str(1 << i), "middle", 13, MUT) for i in range(5)) + lbl(60, 26, "worth", "end", 12))]
sc.append(g("fade", s_carry, lbl(60, 63, "a & b", "end", 13, MUT, code=True) + brow(SX0, 38, A & B, 5, SW, SG, 34, 16, states={1: "hit"})))
sc.append(g("fade", s_twice, lbl(180, 160, "each column is worth twice the one on its right", "middle", 13, MUT)))
sc.append(g("fade", s_shift - 0.3, lbl(60, 129, "<< 1", "end", 13, MUT, code=True)
            + "".join(bit_cell(bx(SX0, k, SW, SG), 104, 0, SW, 34, "panel", 16) for k in range(5) if k != 2)))
sc.append(g("fade", s_shift - 0.3, f'<g class="move" style="--d:{s_shift:.2f}s;--dx:{SW + SG}px">{bit_cell(bx(SX0, 2, SW, SG), 104, 1, SW, 34, "hit", 16)}</g>'))
sc.append(g("fade", s_shift + 0.4, arrow(bcx(SX0, 1, 5, SW, SG), 76, bcx(SX0, 2, 5, SW, SG), 102, LIME, 2.2, 6)))
sc.append(g("fade", s_eq - 0.2, f'<rect x="60" y="172" width="240" height="96" rx="12" fill="{P}"/>'))
sc.append(g("fade", s_eq, bold(180, 202, "10 + 7 = 17", 22, LW, code=True)))
sc.append(g("fade", s_new - 0.2, arrow(180, 210, 180, 226, LIME, 2.2, 6)))
sc.append(g("fade", s_new, bold(180, 254, "13 + 4 = 17", 22, LIME, code=True)))
sc.append(g("fade", s_same, lbl(196, 224, "same sum", "start", 13, LIME)))
figs["ShiftCarry"] = "\n".join(sc)


# ---------- The walk, round one ----------
C = card("One round splits")
w_ab, w_xor, w_13 = at(C, "ten and seven"), at(C, "xor gives"), at(C, "which is thirteen")
w_and, w_one, w_shift, w_pair = at(C, "and gives"), at(C, "one column makes"), at(C, "shift it left"), at(C, "now the pair")
WX = 100
WY = {"a": 22, "b": 62, "xor": 116, "and": 156, "sh": 196}
xor_v, and_v, sh_v = A ^ B, A & B, (A & B) << 1
assert (xor_v, and_v, sh_v) == (13, 2, 4)
wr = [g("fade", w_ab, lbl(92, WY["a"] + 22, "a", "end", 15, LW) + brow(WX, WY["a"], A, 5) + lbl(296, WY["a"] + 22, "10", "start", 15, LW)
        + lbl(92, WY["b"] + 22, "b", "end", 15, LW) + brow(WX, WY["b"], B, 5) + lbl(296, WY["b"] + 22, "7", "start", 15, LW))]
wr.append(g("fade", w_xor, lbl(92, WY["xor"] + 22, "a ^ b", "end", 14, LIME, code=True)
            + brow(WX, WY["xor"], xor_v, 5, states={i: "hit" for i in range(5) if (xor_v >> i) & 1}) + f'<line x1="{WX}" y1="106" x2="{WX + rw(5)}" y2="106" stroke="{MID}" stroke-width="2"/>'))
wr.append(g("fade", w_13, lbl(296, WY["xor"] + 22, "13", "start", 15, LIME)))
wr.append(g("fade", w_and, lbl(92, WY["and"] + 22, "a & b", "end", 14, LIME, code=True) + brow(WX, WY["and"], and_v, 5)))
wr.append(g("fade", w_one, ring(bx(WX, 3), WY["and"], CW, 32, LIME)))
wr.append(g("fade", w_shift - 0.3, lbl(92, WY["sh"] + 22, "<< 1", "end", 14, LIME, code=True)
            + "".join(bit_cell(bx(WX, k), WY["sh"], 0, state="panel") for k in range(5) if k != 2)))
wr.append(g("fade", w_shift - 0.3, f'<g class="move" style="--d:{w_shift:.2f}s;--dx:{CW + GAP}px">{bit_cell(bx(WX, 2), WY["sh"], 1, state="hit")}</g>'))
wr.append(g("fade", w_shift + 0.5, lbl(296, WY["sh"] + 22, "4", "start", 15, LIME)))
wr.append(g("fade", w_pair, bold(100, 264, "10 + 7", 19, LW, code=True) + arrow(150, 258, 200, 258, LIME, 2.5, 7) + bold(262, 264, "13 + 4", 19, LIME, code=True)))
figs["WalkRound"] = "\n".join(wr)


# ---------- The walk, the rest of the rounds ----------
C = card("Repeat until no carry")
r_two, r_three, r_four, r_stop = at(C, "round two"), at(C, "round three"), at(C, "round four"), at(C, "there is no carry")
RX_A, RX_B, RW, RG = 64, 212, 24, 2
RYS5 = [44 + 46 * k for k in range(5)]
rr = [g("fade", 0.2, lbl(8, 30, "a, b", "start", 13, MUT) + lbl(RX_A + rw(5, RW, RG) / 2, 30, "a", "middle", 14, LW) + lbl(RX_B + rw(5, RW, RG) / 2, 30, "b", "middle", 14, LW))]
rrt = [0.3, 0.6, r_two, r_three, r_four]
for k, (a, b) in enumerate(PAIRS):
    last = k == 4
    body = (lbl(8, RYS5[k] + 20, f"{a}, {b}", "start", 14, LIME if last else LW, code=True)
            + brow(RX_A, RYS5[k], a, 5, RW, RG, 30, 14, states={i: "hit" for i in range(5) if (a >> i) & 1} if last else None)
            + brow(RX_B, RYS5[k], b, 5, RW, RG, 30, 14, states={i: "hit" for i in range(5) if (b >> i) & 1} if not last else None))
    rr.append(g("up" if k > 1 else "fade", rrt[k], body))
rr.append(caption("no carry left: a is the answer", r_stop, y=284))
figs["WalkRounds"] = "\n".join(rr)


# ---------- Why it works: the carry only moves left ----------
C = card("The carry only moves left")
y_low, y_move, y_same, y_room, y_took = at(C, "look at the lowest"), at(C, "it moves at least"), at(C, "the sum never"), at(C, "it runs out"), at(C, "ten and seven took")
LOW = [0, 2, 3, 4]       # the lowest carry column of b in each round of ten and seven
assert [(b & -b).bit_length() - 1 for _, b in PAIRS[:4]] == LOW and PAIRS[4][1] == 0


def colx5(c):
    return 270 - 46 * c


def rowy5(r):
    return 56 + 42 * r


ws = [g("fade", 0.3, "".join(lbl(colx5(c), 30, str(c), "middle", 13, MUT) for c in range(5)) + lbl(34, 30, "column", "start", 12, MUT)
        + "".join(f'<line x1="{colx5(c)}" y1="40" x2="{colx5(c)}" y2="226" stroke="{MID}" stroke-width="1.5" stroke-dasharray="4 4"/>' for c in range(5))
        + "".join(lbl(346, rowy5(r) + 4, "start" if r == 0 else f"round {r}", "end", 12, MUT) for r in range(5)))]
for r, c in enumerate(LOW):
    t = y_low + 0.2 + 0.5 * r if r == 0 else y_move + 0.5 * (r - 1)
    ws.append(g("pop", t, f'<circle cx="{colx5(c)}" cy="{rowy5(r)}" r="13" fill="{LIME}"/>'
                f'<text x="{colx5(c)}" y="{rowy5(r) + 5}" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{G}">1</text>'))
    if r:
        x1, y1, x2, y2 = colx5(LOW[r - 1]), rowy5(r - 1), colx5(c), rowy5(r)
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        ws.append(g("fade", t - 0.2, arrow(x1 + dx / L * 16, y1 + dy / L * 16, x2 - dx / L * 17, y2 - dy / L * 17, LW, 2, 6)))
ws.append(g("fade", y_same, bold(180, 252, "a + b = 17 in every round", 15, LW)))
ws.append(g("fade", y_room, bold(colx5(2), rowy5(4) + 5, "no carry left", 15, LIME)))
ws.append(caption("the carry runs out of room", y_room + 0.3, y=282))
figs["WhyStops"] = "\n".join(ws)


# ---------- Negatives: endless ones ----------
C = card("A negative number has endless")
e_py, e_neg, e_add, e_climb, e_never = at(C, "python numbers"), at(C, "minus one is"), at(C, "add one"), at(C, "the carry climbs"), at(C, "the loop never")
EX0, EW, EG = 64, 30, 4
ES = EW + EG
EAY, EBY = 62, 108
NH = 7
hop_step = min(0.5, (e_never - e_climb - 0.1) / NH)
th = [e_climb + 0.15 + hop_step * k for k in range(NH)]     # time of hop k + 1


def ecol(i):
    """Left edge of bit position i in the eight column rows (position 7 is leftmost)."""
    return bx(EX0, 7 - i, EW, EG)


en = [g("fade", 0.3, bold(180, 34, "\u22121 + 1", 22, LW))]
en.append(g("fade", e_neg, txt(EX0 - 24, EAY + 24, "\u2026", 26, LW, extra=' font-weight="600"') + lbl(EX0 + rw(8, EW, EG) + 4, EAY + 21, "a", "start", 15, MUT)))
en.append(g("fade", e_add, txt(EX0 - 24, EBY + 24, "\u2026", 26, MUT, extra=' font-weight="600"') + lbl(EX0 + rw(8, EW, EG) + 4, EBY + 21, "b", "start", 15, MUT)))
# a: ones, and a one turns to zero when the carry passes it
for i in range(8):
    one = bit_cell(ecol(i), EAY, 1, EW, 32, "on", 15)
    if i < NH:
        en.append(g("fade", e_neg, g("out", th[i] - 0.05, one)))
        en.append(g("fade", th[i], bit_cell(ecol(i), EAY, 0, EW, 32, "panel", 15)))
    else:
        en.append(g("fade", e_neg, one))
en.append(g("fade", e_add, "".join(bit_cell(ecol(i), EBY, 0, EW, 32, "panel", 15) for i in range(8))))
en.append(g("fade", e_add, walk2(bit_cell(ecol(NH), EBY, 1, EW, 32, "hit", 15), [(th[k] - 0.1, ES, 0) for k in range(NH)])))
en.append(swap_text(180, 172, [""] + [f"round {k + 1}" for k in range(NH)], [0] + [t - 0.05 for t in th], fs=17, fill=MUT, code=False))
en.append(g("fade", e_never, arrow(EX0 - 4, EBY + 50, 16, EBY + 50, CORAL, 2.5, 7)))
en.append(g("pop", e_never + 0.2, bold(180, 236, "it never stops", 24, CORAL)))
figs["EndlessOnes"] = "\n".join(en)


# ---------- Negatives: cut to a fixed width ----------
C = card("Cut every number to thirty two")
m_mask, m_cut, m_nothing, m_climb, m_screen = at(C, "use a mask"), at(C, "and cuts the rest"), at(C, "now minus one"), at(C, "the carry climbs"), at(C, "here it is")
MX0, MW, MG = 70, 30, 4
MS = MW + MG
MAY, MBY = 90, 132
NH2 = 8
hop2 = min(0.4, (m_screen - m_climb - 0.2) / NH2)
tm = [m_climb + 0.1 + hop2 * k for k in range(NH2)]


def mcol(i):
    return bx(MX0, 7 - i, MW, MG)


mk = [g("fade", 0.3, txt(180, 22, "eight bits here, thirty two in the real thing", 13, MUT))]
mk.append(g("fade", m_mask, lbl(64, 62, "mask", "end", 14, LIME, code=True) + brow(MX0, 42, 255, 8, MW, MG, 28, 14, states={i: "hit" for i in range(8)})))
mk.append(g("fade", 0.3, txt(MX0 - 24, MAY + 24, "\u2026", 26, LW, extra=' font-weight="600"') + txt(MX0 - 24, MBY + 24, "\u2026", 26, MUT, extra=' font-weight="600"')))
mk[-1] = g("out", m_cut + 0.2, mk[-1])
mk.append(lbl(MX0 + rw(8, MW, MG) + 4, MAY + 21, "a", "start", 15, MUT) + lbl(MX0 + rw(8, MW, MG) + 4, MBY + 21, "b", "start", 15, MUT))
mk.append(g("fade", 0.3, "".join(bit_cell(mcol(i), MBY, 0, MW, 32, "panel", 15) for i in range(8))))
mk.append(g("fade", m_cut, f'<line x1="{MX0 - 2}" y1="76" x2="{MX0 - 2}" y2="176" stroke="{CORAL}" stroke-width="3" stroke-dasharray="6 5" stroke-linecap="round"/>'
            + lbl(MX0 - 2, 192, "cut", "middle", 14, CORAL)))
for i in range(8):
    one = bit_cell(mcol(i), MAY, 1, MW, 32, "on", 15)
    mk.append(g("fade", 0.3, g("out", tm[i] - 0.05, one)))
    mk.append(g("fade", tm[i], bit_cell(mcol(i), MAY, 0, MW, 32, "panel", 15)))
token = bit_cell(MX0 - MS, MBY, 1, MW, 32, "hit", 15)    # walk2 places it at its last stop, one cell past the left edge
mk.append(g("fade", 0.3, g("out", tm[-1] + 0.5, walk2(token, [(tm[k] - 0.1, MS, 0) for k in range(NH2)]))))
mk.append(g("pop", tm[-1] + 0.4, txt(MX0 - MS + MW / 2 - 16, MBY + 22, "\u2717", 22, CORAL, extra=' font-weight="600"')))
mk.append(g("fade", tm[-1] + 0.6, bold(180, 248, "\u22121 + 1 = 0", 26, LIME)))
figs["Mask"] = "\n".join(mk)


# ---------- Negatives: one plus minus eleven on eight bits ----------
C = card("The top bit tells")
n_p0, n_top, n_two, n_start, n_topbit, n_neg, n_which = (at(C, "here is one plus"), at(C, "minus eleven has"), at(C, "two rounds give"), at(C, "starts with four"),
                                                         at(C, "the top bit is"), at(C, "the answer is negative"), at(C, "which negative"))
NX0, NW, NG = 44, 30, 4
NYS = [18, 112, 206]
NEGROWS = [(1, 245), (244, 2), (246, 0)]
assert [NEG2[k] for k in range(3)] == NEGROWS
nt = [n_p0, n_two, n_two + 0.9]
ng = []
for k, ((a, b), y0) in enumerate(zip(NEGROWS, NYS)):
    st_b = {i: "hit" for i in range(8) if (b >> i) & 1} if k else None
    body = (lbl(NX0 - 8, y0 + 21, "a", "end", 15, MUT) + brow(NX0, y0, a, 8, NW, NG, 30, 14)
            + lbl(NX0 - 8, y0 + 57, "b", "end", 15, MUT) + brow(NX0, y0 + 36, b, 8, NW, NG, 30, 14, states=st_b))
    ng.append(g("fade", nt[k], body))
ng.append(g("fade", n_p0 + 0.3, lbl(NX0 + rw(8, NW, NG) + 6, NYS[0] + 21, "1", "start", 15, LW) + lbl(NX0 + rw(8, NW, NG) + 6, NYS[0] + 57, "\u221211", "start", 15, LW)))
ng.append(g("fade", n_two - 0.2, lbl(180, 104, "round one: XOR, and AND shifted", "middle", 12, MUT)))
ng.append(g("fade", n_two + 0.7, lbl(180, 198, "round two: no carry is left", "middle", 12, MUT)))
ng.append(g("fade", n_top, ring(NX0, NYS[0] + 36, rw(4, NW, NG), 30, LIME)))
ng.append(g("fade", n_start, ring(NX0, NYS[2], rw(4, NW, NG), 30, LIME)))
ng.append(g("fade", n_topbit, ring(NX0, NYS[2], NW, 30, CORAL)))
ng.append(g("fade", n_which, lbl(NX0 + rw(8, NW, NG) + 6, NYS[2] + 21, "= ?", "start", 17, LIME)))
ng.append(caption("top bit is one, so it is negative", n_neg, y=288))
figs["NegativeSum"] = "\n".join(ng)


# ---------- Negatives: flip it back ----------
C = card("Flip it back")
f_xor, f_zero, f_not, f_endless, f_back, f_minus = (at(C, "xor with the mask"), at(C, "so ones become"), at(C, "then not"), at(C, "even the endless"),
                                                    at(C, "the low bits are back"), at(C, "that is minus ten"))
FX0, FW, FG = 96, 26, 3
FR = 246
assert FR == NEGROWS[2][0] and (FR ^ 255) == 9 and ~9 == -10
fb = [g("fade", 0.3, lbl(6, 22 + 20, "r", "start", 14, LW, code=True) + brow(FX0, 22, FR, 8, FW, FG, 30, 14))]
fb.append(g("fade", f_xor, lbl(6, 58 + 20, "mask", "start", 13, MUT, code=True) + brow(FX0, 58, 255, 8, FW, FG, 30, 14, states={i: "off" for i in range(8)})
            + f'<line x1="{FX0}" y1="96" x2="{FX0 + rw(8, FW, FG)}" y2="96" stroke="{LW}" stroke-width="2.5" stroke-linecap="round"/>'))
fb.append(g("fade", f_zero, lbl(6, 104 + 20, "xor", "start", 13, LIME, code=True) + brow(FX0, 104, FR ^ 255, 8, FW, FG, 30, 14, states={i: "hit" for i in range(8) if ((FR ^ 255) >> i) & 1})))
fb.append(g("fade", f_not - 0.2, lbl(66, 104 + 20, "\u2026000", "middle", 13, MUT, code=True)))
fb[-1] = g("out", f_endless, fb[-1])
fb.append(g("fade", f_not - 0.2, fb.pop()))
fb.append(g("fade", f_not, arrow(180, 140, 180, 166, LIME, 2.5, 7) + lbl(196, 158, "NOT", "start", 14, LIME, code=True)))
fb.append(g("fade", f_not + 0.4, lbl(6, 176 + 20, "not", "start", 13, LIME, code=True) + brow(FX0, 176, ~(FR ^ 255) & 255, 8, FW, FG, 30, 14)))
fb.append(g("fade", f_endless, lbl(66, 176 + 20, "\u2026111", "middle", 13, LIME, code=True)))
fb.append(g("fade", f_back, ring(FX0, 176, rw(8, FW, FG), 30, LIME)))
fb.append(g("pop", f_minus, bold(180, 250, "= \u221210", 28, LIME)))
fb.append(caption("low bits back, endless ones in front", f_back + 0.2, y=284, color=MUT))
figs["FlipBack"] = "\n".join(fb)


# ---------- The code ----------
C = card("The whole loop")
c_cut, c_loop, c_carry, c_digits, c_end = at(C, "cut both numbers"), at(C, "loop while"), at(C, "the carry is and"), at(C, "the digits are"), at(C, "at the end")


def code_window2(lines, steps, y0=10, fs=13, lh=22):
    h = len(lines) * lh + 34
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for idxs, t_in, t_out in steps:
        for i in idxs:
            y = y0 + 44 + i * lh
            out.append(g("out", t_out, g("fade", t_in, f'<rect x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')))
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        n_ = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n_ * fs * 0.6 <= 348, (ind, parts)
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{0.2 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out), y0 + h


body_lines = source_lines("get_sum")
steps = [([1], c_cut, c_loop - 0.05), ([2], c_loop, c_carry - 0.05), ([3], c_carry, c_digits - 0.05), ([4, 5], c_digits, c_end - 0.05), ([6], c_end, 99)]
win, bottom = code_window2(body_lines, steps)
const_lines = [l for l in SRC.split("\n") if l.startswith("MASK = ") or l.startswith("MAX = ")]
assert len(const_lines) == 2
CODE_SHOWN.extend(const_lines)
cd = [win]
cd.append(f'<rect x="8" y="{bottom + 8}" width="344" height="62" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>')
cd.append(g("fade", c_cut - 0.4, "".join(
    f'<text class="code" x="22" y="{bottom + 33 + 22 * k}" font-size="13" fill="{LW}"><tspan fill="{LW}">{esc(l.split("  #")[0])}</tspan>'
    f'<tspan fill="{MUT}">  #{esc(l.split("  #")[1])}</tspan></text>' for k, l in enumerate(const_lines))))
figs["Code"] = "\n".join(cd)


# ---------- The cost ----------
C = card("Thirty two passes")
b_col, b_four, b_worst, b_tie = at(C, "the column way always"), at(C, "ten and seven take"), at(C, "a sum with a negative"), at(C, "in the worst case")
BX, BWMAX = 20, 320
bars = [("Column way: 32 passes", 32, LW, b_col), ("Carry loop, ten and seven: 4 rounds", 4, LIME, b_four), ("Carry loop, worst case: 32 rounds", 32, LW, b_worst)]
cb = []
for k, (label, n_, col, t) in enumerate(bars):
    y = 40 + 78 * k
    cb.append(g("fade", t, txt(BX, y, label, 15, LW if col == LW else LIME, anchor="start", extra=' font-weight="600"')))
    cb.append(f'<rect class="grow" style="--d:{t + 0.2:.2f}s" x="{BX}" y="{y + 12}" width="{BWMAX * n_ / 32:g}" height="26" rx="5" fill="{col}"/>')
cb.append(caption("fixed by the bit width, not the numbers", b_tie, y=282))
figs["Cost"] = "\n".join(cb)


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

# the code on the card must match the tested file line for line
for l in CODE_SHOWN:
    assert l.strip() and l.strip() in SRC, l
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
