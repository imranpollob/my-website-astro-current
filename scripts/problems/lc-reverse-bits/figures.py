"""Generate the lc-reverse-bits short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-reverse-bits/figures.py src/components/shorts/figures/lc-reverse-bits
Walk timings come from the narration's word timings (public/shorts/lc-reverse-bits/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import halves_steps, reverse_bits, trace  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

N = 22
B8 = format(N, "08b")                 # 00010110
R8 = B8[::-1]                         # 01101000
assert int(R8, 2) == 104
B32 = format(N, "032b")
R32 = format(reverse_bits(N), "032b")
assert R32 == B32[::-1] and reverse_bits(N) == 1744830464

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-reverse-bits", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(title, phrase, n=1, default=None):
    """Start time of the n-th spoken occurrence of a word or phrase on the card whose narration starts with title."""
    ph = [norm(w) for w in phrase.split()]
    for c in MAN:
        if c["text"].startswith(title):
            toks = [norm(t) for t in c["text"].split()]
            if len(toks) != len(c["words"]):
                break
            hits = [c["words"][i][0] for i in range(len(toks) - len(ph) + 1) if toks[i:i + len(ph)] == ph]
            if len(hits) >= n:
                return hits[n - 1]
            break
    if default is None:
        raise KeyError((title, phrase, n))
    print("default timing used:", title[:30], "|", phrase, file=sys.stderr)
    return default


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def bstate(v):
    return "on" if str(v) == "1" else "off"


def cell(x, y, w, h, v, state=None, fs=18, cls="", d=None, rx=6):
    state = state or bstate(v)
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    mark = ""
    if str(v) != "":
        mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
                f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return f'<g{a}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>{mark}</g>'


CW, GAP = 32, 4
STEP = CW + GAP


def x0_for(n, w=CW, gap=GAP):
    return (360 - (n * w + (n - 1) * gap)) / 2


def cxn(i, n, w=CW, gap=GAP):
    return x0_for(n, w, gap) + i * (w + gap) + w / 2


def row(y, vals, states=None, w=CW, gap=GAP, h=40, fs=18, x0=None):
    states = states or [None] * len(vals)
    x0 = x0_for(len(vals), w, gap) if x0 is None else x0
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, s, fs) for i, (v, s) in enumerate(zip(vals, states)))


def caption(text, d, y=270, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, under=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    out += list(under)
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


def walk(inner, hops):
    """Wrap inner so it starts sum(dx) away and steps into place. hops: (delay, dx) in time order."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, code=True, fills=None, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def arrow_h(x1, x2, y, d, color=LIME):
    head = "m-8 -7 l8 7 l-8 7" if x2 > x1 else "m8 -7 l-8 7 l8 7"
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y} H{x2:g} {head}" fill="none" '
            f'stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


def arrow_v(x, y1, y2, d, color=LIME, w=3):
    head = "m-7 -8 l7 8 l7 -8" if y2 > y1 else "m-7 8 l7 -8 l7 8"
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x:g} {y1} V{y2} {head}" fill="none" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def seq_cell(x, y, w, h, seq, fs=18, first=0.1):
    """seq: list of (time, value, state). Consecutive equal entries are merged; each one replaces the last."""
    merged = []
    for t, v, s in seq:
        if merged and merged[-1][1:] == (v, s):
            continue
        merged.append((t, v, s))
    out = []
    for k, (t, v, s) in enumerate(merged):
        el = cell(x, y, w, h, v, s, fs, cls="fade", d=(first if k == 0 else t))
        if k < len(merged) - 1:
            el = f'<g class="out" style="--d:{merged[k + 1][0] - 0.05:.2f}s">{el}</g>'
        out.append(el)
    return "\n".join(out)


figs = {}

# ====================================================================
# Cover: 22 in 32 bits, and its reverse. No technique named.
# ====================================================================
CW32, GP32 = 19, 2
S32 = CW32 + GP32
X32 = (360 - (16 * CW32 + 15 * GP32)) / 2


def row32(y, bits, d, ones_state="on", pop=False):
    out = []
    for half in (0, 1):
        yy = y + half * 26
        chunk = bits[half * 16:(half + 1) * 16]
        cells = "\n".join(cell(X32 + i * S32, yy, CW32, 22, v, ones_state if v == "1" else "off", 13, rx=4) for i, v in enumerate(chunk))
        out.append(f'<g class="up" style="--d:{d + 0.12 * half:.2f}s">{cells}</g>')
    return "\n".join(out)


figs["Cover"] = "\n".join([
    txt(180, 26, "n = 22, as 32 bits", 15, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    row32(36, B32, 0.2),
    arrow_v(180, 92, 118, 0.9, MUT),
    txt(196, 112, "bits in the opposite order", 13, MUT, anchor="start", cls="fade", d=1.1),
    row32(128, R32, 1.3, "hit"),
    f'<text class="pop code" style="--d:2.0s" x="180" y="222" text-anchor="middle" font-size="26" font-weight="600" fill="{LIME}">1744830464</text>',
    txt(180, 252, "the zeros in front now sit at the back", 13, MUT, cls="fade", d=2.3),
])

# ====================================================================
# The problem: eight bits, each flies to its mirror place
# ====================================================================
T1 = "Read the bits in the opposite order."
t_bits = at(T1, "Write", default=0.9)
t_back = at(T1, "backwards", default=4.5)
t_dec = at(T1, "Twenty two", default=9.0)
t_real = at(T1, "The real", default=12.5)
R1Y, R2Y = 52, 148
pr = [txt(180, 30, "n = 22, in eight bits", 15, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      f'<g class="up" style="--d:{t_bits:.2f}s">{row(R1Y, B8, h=44)}</g>']
for j in range(8):  # output cell j holds input cell 7 - j: it flies from there
    src = 7 - j
    dx = (src - j) * STEP
    pr.append(f'<g class="fade" style="--d:{t_back:.2f}s"><g class="move" style="--d:{t_back + 0.1:.2f}s;--dx:{dx}px;--dy:{R1Y - R2Y}px">'
              f'{cell(x0_for(8) + j * STEP, R2Y, CW, 44, B8[src], None, 18)}</g></g>')
pr.append(arrow_v(180, R1Y + 52, R2Y - 8, t_back - 0.2, MUT, 2.5))
pr.append(txt(196, R1Y + 82, "read backwards", 13, MUT, anchor="start", cls="fade", d=t_back - 0.1))
pr.append(f'<text class="pop code" style="--d:{t_dec:.2f}s" x="180" y="232" text-anchor="middle" font-size="26" font-weight="600" fill="{LIME}">22 → 104</text>')
pr.append(caption("Eight bits shown. The real one has 32.", t_real, y=272, color=MUT))
figs["TheProblem"] = "\n".join(pr)

# ====================================================================
# The rules
# ====================================================================
T2 = "Always thirty two bits, zeros included."
rules = [("exactly 32 bits", "the zeros in front count: 22 has 27 of them", at(T2, "exactly", default=1.0)),
         ("0 up to 2,147,483,646, even", "never negative, so no sign to worry about", at(T2, "not", default=9.0)),
         ("it may be called many times", "so each call should be cheap", at(T2, "many", default=13.0))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 14 + k * 84
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 30}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 54}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("A small number can become huge.", at(T2, "huge", default=7.5), y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ====================================================================
# Think first: where does each bit end up? (mirror places)
# ====================================================================
T3 = "Where does each bit end up?"
t_numb = at(T3, "Number the places", default=2.2)
t_p0 = at(T3, "zero", 2, default=5.0)
t_among = at(T3, "Among", default=11.5)
t_p1 = at(T3, "one", default=9.0)
t_p3 = at(T3, "three", default=14.0)
RY = 150
mp = [txt(180, 30, "n = 22, eight places", 15, LW, extra=' font-weight="600"', cls="fade", d=0.1),
      f'<g class="fade" style="--d:.2s">{row(RY, B8, h=44)}</g>']
for i in range(8):
    mp.append(txt(cxn(i, 8), RY + 66, str(7 - i), 14, MUT, extra=' font-weight="600"', cls="fade", d=t_numb + 0.1 * (7 - i)))
mp.append(txt(180, RY + 92, "place, counted from the right", 13, MUT, cls="fade", d=t_numb + 0.9))
pairs = [(0, t_p0), (1, t_p1), (2, t_among), (3, t_p3 + 0.8)]
for k, d in pairs:
    a, b = cxn(k, 8), cxn(7 - k, 8)
    top = RY - 22 - (3 - k) * 26
    mp.append(f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{a:g} {RY - 6} V{top + 10} Q{a:g} {top} {a + 10:g} {top} H{b - 10:g} Q{b:g} {top} {b:g} {top + 10} V{RY - 6}" '
              f'fill="none" stroke="{LIME if k < 3 else LW}" stroke-width="2.5" stroke-linecap="round"/>')
mp.append(f'<g class="pop" style="--d:{t_p3 + 1.4:.2f}s"><rect x="150" y="{RY - 22 - 0 * 26 - 11}" width="60" height="22" rx="6" fill="{G}"/>'
          f'<text x="180" y="{RY - 22 - 0 * 26 + 5}" text-anchor="middle" font-size="14" font-weight="600" fill="{LW}">3 → 4</text></g>')
mp.append(caption("Place i lands in place 7 minus i.", t_p3 + 2.2, y=284))
figs["MirrorPlaces"] = "\n".join(mp)

# ====================================================================
# The obvious way: text, flip, read back
# ====================================================================
T4 = "Turn it into text, then flip the text."
t_txt = at(T4, "Write", default=1.0)
t_rev = at(T4, "Reverse", default=5.5)
t_num = at(T4, "Then read", default=8.0)
t_ans = at(T4, "as a number", default=10.0)
t_line = at(T4, "one line", default=11.5)
A1, A2, A3 = 64, 140, 208
tw = [txt(12, 28, "n = 22", 15, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.1),
      txt(348, 28, "eight bits shown", 12, MUT, anchor="end", cls="fade", d=0.1),
      txt(12, A1 - 8, "as text", 13, MUT, anchor="start", cls="fade", d=t_txt),
      f'<g class="up" style="--d:{t_txt:.2f}s">{row(A1, B8, None, h=36, fs=17)}</g>',
      txt(12, A2 - 8, "the text, reversed", 13, MUT, anchor="start", cls="fade", d=t_rev)]
for j in range(8):
    src = 7 - j
    tw.append(f'<g class="fade" style="--d:{t_rev:.2f}s"><g class="move" style="--d:{t_rev + 0.1 + 0.05 * j:.2f}s;--dx:{(src - j) * STEP}px;--dy:{A1 - A2}px">'
              f'{cell(x0_for(8) + j * STEP, A2, CW, 36, B8[src], None, 17)}</g></g>')
tw.append(arrow_v(180, A2 + 42, A2 + 70, t_num - 0.1, MUT, 2.5))
tw.append(txt(196, A2 + 62, "read it as a number", 13, MUT, anchor="start", cls="fade", d=t_num))
tw.append(f'<text class="pop code" style="--d:{t_ans:.2f}s" x="180" y="{A2 + 104}" text-anchor="middle" font-size="26" font-weight="600" fill="{LIME}">104</text>')
tw.append(f'<g class="fade" style="--d:{t_line:.2f}s"><rect x="8" y="248" width="344" height="34" rx="9" fill="{P}"/>'
          f'<text class="code" x="180" y="270" text-anchor="middle" font-size="13" font-weight="600" fill="{LW}">int(format(n, "032b")[::-1], 2)</text></g>')
figs["TextWay"] = "\n".join(tw)

# ====================================================================
# Cost of the text way: two conversions, two strings
# ====================================================================
T5 = "It works, but it goes through text."
t5_chars = at(T5, "thirty two characters", default=2.5)
t5_waste = at(T5, "waste", default=6.5)
t5_two = at(T5, "two strings", default=9.0)
t5_direct = at(T5, "moved directly", default=13.0)
bx = [("number", "22", 0.2, LW), ("text", "32 chars", 1.2, MID), ("flipped text", "32 chars", 1.8, MID), ("number", "answer", 2.4, LW)]
c5 = [txt(180, 30, "what happens inside, per call", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
for k, (a, b, d, f) in enumerate(bx):
    x = 8 + k * 90
    dark = f == LW
    c5.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="{x}" y="52" width="72" height="62" rx="10" fill="{f}"/>'
              f'<text x="{x + 36}" y="78" text-anchor="middle" font-size="13" fill="{G if dark else MUT}">{a}</text>'
              f'<text x="{x + 36}" y="100" text-anchor="middle" class="code" font-size="14" font-weight="600" fill="{G if dark else LW}">{b}</text></g>')
for k, (lab, col) in enumerate([("to text", CORAL), ("flip", LW), ("to number", CORAL)]):
    x1 = 8 + k * 90 + 74
    d = 1.3 + 0.6 * k
    c5.append(arrow_h(x1 + 1, x1 + 14, 83, d, col))
    c5.append(txt(x1 + 8, 134, lab, 12, col, cls="fade", d=d))
c5.append(f'<g class="up" style="--d:{t5_two:.2f}s"><rect x="8" y="160" width="344" height="58" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
          f'<text x="180" y="184" text-anchor="middle" font-size="15" font-weight="600" fill="{CORAL}">two strings, two conversions</text>'
          f'<text x="180" y="206" text-anchor="middle" font-size="14" fill="{LW}">built again on every call</text></g>')
c5.append(txt(180, 248, "time: only 32 characters, so that part is fine", 13, MUT, cls="fade", d=t5_chars))
c5.append(caption("Move the bits directly instead.", t5_direct, y=282))
figs["TextCost"] = "\n".join(c5)

# ====================================================================
# The key idea: peel the lowest bit, push it on
# ====================================================================
T6 = "Peel the lowest bit, push it on."
t6_low = at(T6, "lowest bit of n", default=11.0)
t6_push = at(T6, "push", 2, default=13.0)
t6_rep = at(T6, "Repeat", default=15.0)
KN, KR = 58, 168
ky = [txt(14, KN - 12, "n", 15, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.1),
      f'<g class="fade" style="--d:.2s">{row(KN, B8, h=44)}</g>',
      txt(14, KR - 12, "result", 15, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.1),
      f'<g class="fade" style="--d:.3s">{row(KR, [""] * 8, ["panel"] * 8, h=44)}</g>']
xl = cxn(7, 8)
ky.append(f'<rect class="pop" style="--d:{t6_low:.2f}s" x="{xl - 21:g}" y="{KN - 5}" width="42" height="54" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>')
ky.append(txt(xl - 14, KN + 66, "peel", 14, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t6_low + 0.2))
ky.append(arrow_v(xl, KN + 56, KR - 8, t6_low + 0.3, LIME))
ky.append(f'<g class="move" style="--d:{t6_push:.2f}s;--dy:{KN - KR}px"><g class="fade" style="--d:{t6_push:.2f}s">{cell(x0_for(8) + 7 * STEP, KR, CW, 44, B8[7], "hit", 18)}</g></g>')
ky.append(txt(xl - 14, KR - 14, "push", 14, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=t6_push))
ky.append(txt(180, 24, "Coding Patterns, part 13: bitwise XOR", 13, MUT, cls="fade", d=at(T6, "bitwise XOR", default=4.4)))
ky.append(txt(180, 238, "tools here: AND and shifts", 13, LW, cls="fade", d=at(T6, "AND and", default=11.5)))
ky.append(caption("Peel from one end, push on the other.", t6_rep, y=268))
ky.append(txt(180, 288, "then repeat for every bit", 13, MUT, cls="fade", d=t6_rep + 0.6))
figs["KeyIdea"] = "\n".join(ky)

# ====================================================================
# The tools: AND one, shift right, shift left and OR
# ====================================================================
T7 = "Three small operations do it."
t_and = at(T7, "AND", default=1.0)
t_shr = at(T7, "Shifting right", default=5.5)
t_shl = at(T7, "Shifting left", default=11.0)
t_or = at(T7, "Then", default=14.0)
TW_, TG_ = 22, 3
TS_ = TW_ + TG_
TX0 = 350 - (8 * TW_ + 7 * TG_)
tl = []
panels = [
    (10, "n & 1", "keep the lowest bit", "00000101", "00000001", t_and),
    (98, "n >> 1", "drop the lowest bit", "00000101", "00000010", t_shr),
    (186, "r << 1 | bit", "make room, add the bit", "00000001", "00000011", t_shl),
]
for k, (y, code, desc, before, after, t) in enumerate(panels):
    tl.append(f'<g class="up" style="--d:{t:.2f}s"><rect x="8" y="{y}" width="344" height="80" rx="10" fill="{P}"/>'
              f'<text class="code" x="20" y="{y + 32}" font-size="15" font-weight="600" fill="{LIME}">{esc(code)}</text>'
              f'<text x="20" y="{y + 54}" font-size="12" fill="{MUT}">{esc(desc)}</text></g>')
    tl.append(f'<g class="fade" style="--d:{t + 0.1:.2f}s">{row(y + 8, before, w=TW_, gap=TG_, h=26, fs=14, x0=TX0)}</g>')
    ay = y + 46
    if k == 0:  # AND with one: everything but the lowest bit is cleared
        cells = [cell(TX0 + i * TS_, ay, TW_, 26, after[i], "off" if i < 7 else "hit", 14,
                      cls="fade", d=t + 1.0) for i in range(8)]
        tl.append("\n".join(cells))
        tl.append(f'<rect class="pop" style="--d:{t + 0.5:.2f}s" x="{TX0 + 7 * TS_ - 3}" y="{y + 5}" width="{TW_ + 6}" height="32" rx="7" fill="none" stroke="{LIME}" stroke-width="2.5"/>')
    elif k == 1:  # shift right: everything slides one place to the right
        for i in range(8):
            tl.append(f'<g class="fade" style="--d:{t + 0.8:.2f}s"><g class="move" style="--d:{t + 0.9:.2f}s;--dx:{-TS_}px">'
                      f'{cell(TX0 + i * TS_, ay, TW_, 26, after[i], "hit" if i == 0 else None, 14)}</g></g>')
        tl.append(f'<rect class="pop" style="--d:{t + 0.5:.2f}s" x="{TX0 + 7 * TS_ - 3}" y="{y + 5}" width="{TW_ + 6}" height="32" rx="7" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
    else:  # shift left, then put the bit in
        for i in range(8):
            if i == 7:
                continue
            tl.append(f'<g class="fade" style="--d:{t + 0.8:.2f}s"><g class="move" style="--d:{t + 0.9:.2f}s;--dx:{TS_}px">'
                      f'{cell(TX0 + i * TS_, ay, TW_, 26, after[i], None, 14)}</g></g>')
        tl.append(cell(TX0 + 7 * TS_, ay, TW_, 26, after[7], "hit", 14, cls="pop", d=t_or + 0.2))
figs["Tools"] = "\n".join(tl)

# ====================================================================
# Why it works: the first bit pushed travels furthest
# ====================================================================
T8 = "The first bit in is pushed the furthest."
t8_each = at(T8, "Each push", default=0.9)
t8_first = at(T8, "So the first", default=6.0)
t8_last = at(T8, "The last", default=11.5)
t8_flip = at(T8, "That is", default=14.5)
WY = 112
# turn k happens at time tk; the lime cell starts at place 0 and slides one place left per later turn
tk = [t8_each + 0.9 + 1.0 * k for k in range(8)]
wy = [txt(14, 34, "result, after each turn", 14, MUT, anchor="start", cls="fade", d=0.1),
      f'<g class="fade" style="--d:.2s">{row(WY, [""] * 8, ["panel"] * 8, h=44)}</g>']
for i in range(8):
    wy.append(txt(cxn(i, 8), WY + 66, str(7 - i), 14, MUT, extra=' font-weight="600"', cls="fade", d=0.3))
wy.append(txt(180, WY + 90, "place", 13, MUT, cls="fade", d=0.3))
ORD = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th"]
for k in range(8):  # push k is made at turn k + 1; it slides one place left on every later turn
    hops = [(tk[j], STEP) for j in range(k + 1, 8)]
    st = "hit" if k == 0 else ("on" if k == 7 else "off")
    el = walk(cell(x0_for(8) + k * STEP, WY, CW, 44, ORD[k], st, 13), hops)
    wy.append(f'<g class="fade" style="--d:{tk[k]:.2f}s">{el}</g>')
wy.append(swap_text(344, 34, [f"turn {k + 1}" for k in range(8)], tk, fs=15, fill=LIME, anchor="end"))
wy.append(txt(x0_for(8) + CW / 2, WY - 12, "pushed first", 13, LIME, cls="fade", d=t8_flip - 3.4))
wy.append(txt(x0_for(8) + 7 * STEP + CW / 2, WY - 12, "pushed last", 13, LW, cls="fade", d=t8_last))
wy.append(caption("First in ends highest. The order flips.", t8_flip, y=262))
figs["WhyFirstFirst"] = "\n".join(wy)

# ====================================================================
# Walks: n = 22 in eight bits, driven by solution.trace
# ====================================================================
TR = trace(N, 8)  # (bit, n_after, result_after) for turns 1..8
NS = [N] + [t[1] for t in TR]       # n before turn 1, after turn 1, ...
RS = [0] + [t[2] for t in TR]       # result before turn 1, after turn 1, ...
assert RS[-1] == 104 and RS[4] == 6 and RS[5] == 13 and NS[5] == 0 and NS[4] == 1


def bits8(v):
    return format(v, "08b")


LBL_X, RX0, WCW, WGP = 8, 62, 28, 3
WST = WCW + WGP
DEC_X = 330
NY, RYY = 50, 142


def build_walk(first_turn, last_turn, times, status, status_times, status_fills):
    """times[k] = time turn k starts (k from first_turn to last_turn). Rows update at times[k] + 0.9."""
    parts = []
    for name, y in (("n", NY), ("result", RYY)):
        parts.append(txt(LBL_X, y + 27, name, 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.1))
    # row cells
    for j in range(8):
        for kind, y in (("n", NY), ("r", RYY)):
            seq = []
            for k in range(first_turn - 1, last_turn + 1):
                t = 0.1 if k == first_turn - 1 else times[k] + 0.9
                if kind == "n":
                    v = bits8(NS[k])[j]
                    st = None
                else:
                    v = bits8(RS[k])[j]
                    # the lime marker: the bit pushed first, at index 8 - k once k turns have run
                    st = "hit" if (k >= 1 and j == 8 - k) else None
                seq.append((t, v, st))
            parts.append(seq_cell(RX0 + j * WST, y, WCW, 40, seq, 17))
    # decimals
    for kind, y, arr in (("n", NY, NS), ("r", RYY, RS)):
        vals = [str(arr[k]) for k in range(first_turn - 1, last_turn + 1)]
        ts = [0.1] + [times[k] + 0.9 for k in range(first_turn, last_turn + 1)]
        parts.append(swap_text(DEC_X, y + 27, vals, ts, fs=18, fill=LW))
    # peel, fly, land
    for k in range(first_turn, last_turn + 1):
        t = times[k]
        bit = TR[k - 1][0]
        xl = RX0 + 7 * WST
        parts.append(f'<g class="out" style="--d:{t + 0.9:.2f}s"><rect class="fade" style="--d:{t:.2f}s" x="{xl - 3}" y="{NY - 3}" width="{WCW + 6}" height="46" rx="8" fill="none" stroke="{LIME}" stroke-width="3"/></g>')
        fly = cell(xl, RYY, WCW, 40, bit, "hit" if k == 1 else None, 17)
        parts.append(f'<g class="out" style="--d:{t + 0.9:.2f}s"><g class="fade" style="--d:{t + 0.2:.2f}s">'
                     f'<g class="move" style="--d:{t + 0.3:.2f}s;--dy:{NY - RYY}px">{fly}</g></g></g>')
    # status panel
    parts.append(f'<rect class="fade" style="--d:.3s" x="30" y="206" width="300" height="46" rx="12" fill="{P}"/>')
    parts.append(swap_text(180, 236, status, status_times, fs=15, fills=status_fills, code=False))
    return parts


T9 = "Each turn moves one bit across."
w9 = {k: at(T9, f"Turn {w}", default=5.0 + 2.2 * (k - 1)) for k, w in zip(range(1, 5), ["one", "two", "three", "four"])}
t9_end = at(T9, "Result is", default=18.0)
status9 = ["n is 22, result is 0"] + [f"turn {k}: lowest bit is {TR[k - 1][0]}, push it" for k in range(1, 5)] + ["result is now 6"]
st9_t = [0.3] + [w9[k] - 0.1 for k in range(1, 5)] + [t9_end]
wp = build_walk(1, 4, w9, status9, st9_t, [MUT] + [LW] * 4 + [LIME])
wp.append(caption("The lime bit was pushed first.", t9_end + 1.2, y=284))
figs["WalkOne"] = "\n".join(wp)

T10 = "Keep going after n is empty."
t10_26 = at(T10, "twenty six", default=14.3)
t10_52 = at(T10, "fifty two", default=15.2)
t10_104 = at(T10, "one hundred four", default=16.1)
w10 = {5: at(T10, "Turn five", default=0.8) + 0.2, 6: t10_26 - 0.9, 7: t10_52 - 0.9, 8: t10_104 - 0.9}
t10_empty = at(T10, "Now n", default=4.0)
t10_keep = at(T10, "But the turns", default=6.0)
t10_end = t10_104 + 0.6
status10 = ["n is 1, result is 6", "turn 5: lowest bit is 1, push it", "n is 0: nothing left to read", "turns 6 to 8: push a zero each",
            "result is 104 ✓"]
st10_t = [0.2, w10[5] - 0.1, t10_empty, t10_keep, t10_end]
wp2 = build_walk(5, 8, w10, status10, st10_t, [MUT, LW, MUT, LW, LIME])
wp2.append(caption("Zeros in front became zeros at the back.", t10_end + 1.4, y=284))
figs["WalkTwo"] = "\n".join(wp2)

# ====================================================================
# The code: must match solution.reverse_bits line for line
# ====================================================================
CODE = [
    (0, [("def ", K), ("reverse_bits(n):", W)]),
    (1, [("result = 0", W)]),
    (1, [("for ", K), ("_ ", W), ("in ", K), ("range(32):", W)]),
    (2, [("result = (result << 1) | (n & 1)", W)]),
    (2, [("n >>= 1", W)]),
    (1, [("return ", K), ("result", LIME)]),
]
T11 = "The whole loop is five lines."
cues11 = [((1, 1), at(T11, "Result starts", default=1.0)), ((2, 2), at(T11, "The loop", default=4.0)),
          ((3, 3), at(T11, "Each turn", default=7.0)), ((4, 4), at(T11, "Then n", default=12.0)),
          ((5, 5), at(T11, "After the last", default=14.0))]
Y0, LH = 30, 28
bars = []
for k, ((a, b), t) in enumerate(cues11):
    y = Y0 + 44 + a * LH - 18
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(b - a + 1) * LH - 2}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(cues11) - 1:
        rect = f'<g class="out" style="--d:{cues11[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = code_window(CODE, y0=Y0, lh=LH, fs=14, h=len(CODE) * LH + 34, under=bars) + "\n" + \
    caption("32 turns: shift, OR, drop.", cues11[-1][1] + 1.0, y=284, color=MUT)

# ====================================================================
# Watch out: stopping when n is empty
# ====================================================================
T12 = "Do not stop when n runs out."
t12_five = at(T12, "five turns", default=2.0)
t12_stop = at(T12, "five turns", default=2.5) - 0.2
t12_thirteen = at(T12, "thirteen", default=7.5)
t12_zeros = at(T12, "zeros", default=11.5)
t12_always = at(T12, "Always", default=16.0)
wo = []
panels = [
    (10, "while n:", "stops after 5 turns", "00001101", "13 ✗", CORAL, t12_stop),
    (134, "for _ in range(8):", "all 8 turns", "01101000", "104 ✓", LIME, t12_zeros - 0.5),
]
for k, (y, code, sub, bits, verdict, col, t) in enumerate(panels):
    wo.append(f'<g class="up" style="--d:{t:.2f}s"><rect x="8" y="{y}" width="344" height="112" rx="10" fill="{P}" stroke="{col}" stroke-width="2"/>'
              f'<text class="code" x="20" y="{y + 28}" font-size="15" font-weight="600" fill="{col}">{esc(code)}</text>'
              f'<text x="340" y="{y + 28}" text-anchor="end" font-size="13" fill="{MUT}">{esc(sub)}</text></g>')
    cells = []
    for i, v in enumerate(bits):
        st = None
        if k == 0 and i < 3:
            st = "bad"  # the places that never got pushed
        cells.append(cell(22 + i * 29, y + 44, 26, 40, v, st, 17))
    wo.append(f'<g class="fade" style="--d:{t + 0.3:.2f}s">' + "\n".join(cells) + "</g>")
    wo.append(f'<text class="pop code" style="--d:{(t12_thirteen if k == 0 else t12_always - 1.2):.2f}s" x="334" y="{y + 82}" text-anchor="end" font-size="24" font-weight="600" fill="{col}">{esc(verdict)}</text>')
wo.append(txt(22 + 29 * 1.5 - 1.5, 10 + 104, "3 turns never ran", 12, CORAL, cls="fade", d=t12_thirteen))
wo.append(caption("Eight bits shown. Always run every turn.", t12_always, y=286, color=MUT))
figs["WatchOut"] = "\n".join(wo)

# ====================================================================
# A faster rung: swap halves (eight bits, three swaps)
# ====================================================================
T13 = "Called many times? Swap halves."
t13_loop = at(T13, "The loop", default=1.0)
t13_h = at(T13, "Swap the two halves", default=8.0)
t13_p = at(T13, "Then swap the two", default=11.5)
t13_n = at(T13, "Then swap each", default=15.5)
t13_c = at(T13, "Eight bits", default=19.0)
HS = halves_steps(N, 8)
assert [bits8(v) for v in HS] == ["00010110", "01100001", "10010100", "01101000"]
RYS = [36, 100, 164, 228]
HT = [0.3, t13_h + 0.2, t13_p + 0.2, t13_n + 0.2]
labels = ["start: 22", "swap the two halves", "swap the pairs in each half", "swap each pair of neighbours"]
BLK = [4, 2, 1]
hv = []
CH = 34
for s, (y, lab) in enumerate(zip(RYS, labels)):
    t = HT[s]
    hv.append(txt(x0_for(8), y - 7, lab, 13, MUT, anchor="start", cls="fade", d=t))
    cur = bits8(HS[s])
    if s == 0:
        hv.append(f'<g class="fade" style="--d:{t:.2f}s">{row(y, cur, h=CH, fs=17)}</g>')
    else:
        blk = BLK[s - 1]
        prev = bits8(HS[s - 1])
        for j in range(8):
            src = j ^ blk
            hv.append(f'<g class="fade" style="--d:{t:.2f}s"><g class="move" style="--d:{t + 0.1:.2f}s;--dx:{(src - j) * STEP}px;--dy:{RYS[s - 1] - y}px">'
                      f'{cell(x0_for(8) + j * STEP, y, CW, CH, cur[j], None, 17)}</g></g>')
            assert cur[j] == prev[src]
    if s < 3:  # blocks that the next step swaps, as bars under the row
        blk = BLK[s]
        for b in range(8 // blk):
            xs = x0_for(8) + b * blk * STEP
            hv.append(f'<rect class="fade" style="--d:{t + 0.5:.2f}s" x="{xs:g}" y="{y + CH + 4}" width="{blk * STEP - GAP}" height="4" rx="2" fill="{LIME if b % 2 == 0 else MUT}"/>')
hv.append(txt(344, RYS[3] - 7, "104", 15, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=HT[3] + 0.8))
hv.append(caption("8 bits: three swaps. 32 bits: five.", t13_c, y=288))
figs["SwapHalves"] = "\n".join(hv)

# ====================================================================
# Cost: three rungs, to scale
# ====================================================================
T14 = "Fixed work, but five steps beat thirty two."
c14_text = at(T14, "text way", default=3.5)
c14_loop = at(T14, "loop", default=6.0)
c14_halves = at(T14, "Swapping", default=8.5)
c14_end = at(T14, "Each step", default=12.0)
BARW = 300
items = [
    ("text way", "32 characters, plus 2 strings", 32, CORAL, c14_text),
    ("the loop", "32 turns, no text", 32, LW, c14_loop),
    ("swap halves", "5 steps", 5, LIME, c14_halves),
]
cs = [txt(180, 28, "steps to reverse one number", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1)]
for k, (name, sub, n, col, t) in enumerate(items):
    y = 52 + k * 66
    w = BARW * n / 32
    cs.append(txt(16, y, name, 14, MUT, anchor="start", cls="fade", d=t))
    cs.append(txt(344, y, sub, 13, col, anchor="end", extra=' font-weight="600"', cls="fade", d=t + 0.3))
    cs.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 8}" width="{w:g}" height="24" rx="5" fill="{col}"/>')
cs.append(caption("Bars drawn to scale. Each step is a bit bigger.", c14_end, y=270, color=MUT))
figs["Cost"] = "\n".join(cs)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
