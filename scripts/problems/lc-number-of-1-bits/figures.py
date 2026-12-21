"""Generate the lc-number-of-1-bits short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-number-of-1-bits/figures.py src/components/shorts/figures/lc-number-of-1-bits
Walk timings come from the narration's word timings (public/shorts/lc-number-of-1-bits/audio/manifest.json).
Once that manifest exists, a missing card or word is an error, so default timings never ship by accident.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace_clear, trace_shift  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
K, W = LIME, LW

N = 180
BITS = format(N, "08b")  # 10110100
ONES = [i for i, c in enumerate(BITS) if c == "1"]
assert BITS == "10110100" and len(ONES) == 4

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-number-of-1-bits", "audio", "manifest.json")
MAN = json.load(open(MAN_PATH))["cards"] if os.path.exists(MAN_PATH) else []


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def at(title, word, n=1, default=1.0):
    """Start time of the n-th spoken occurrence of word on the card whose narration starts with title."""
    if not MAN:
        return default
    for c in MAN:
        if c["text"].startswith(title):
            toks = c["text"].split()
            if len(toks) != len(c["words"]):
                raise SystemExit(f"token count differs on card {title!r}")
            hits = [c["words"][i][0] for i, t in enumerate(toks) if norm(t) == norm(word)]
            if len(hits) < n:
                raise SystemExit(f"word {word!r} #{n} not found on card {title!r}")
            return hits[n - 1]
    raise SystemExit(f"card not in manifest: {title!r}")


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
            f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>{mark}</g>'


def caption(text, d, y=284, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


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


def swap_text(x, y, values, times, fs=26, fill=LW, final_fill=None, code=True, fills=None):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = fills[k] if fills else (final_fill if (last and final_fill) else fill)
        c = "fade code" if code else "fade"
        el = f'<text class="{c}" style="--d:{t:.2f}s" x="{x:g}" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def ptr_up(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 30}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def arrow_v(x, y1, y2, d, color=MUT):
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x:g} {y1} V{y2} m-7 -8 l7 8 l7 -8" fill="none" '
            f'stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')


def outline(x, y, w, h, color, d, dash=False, sw=2.5, cls="pop"):
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="9" fill="none" stroke="{color}" stroke-width="{sw}"{da}/>'


# ---------- bit rows ----------
BW, BG = 34, 4  # bit cell width and gap for an eight bit row


def bx(i, x0=30, w=BW, gap=BG):
    return x0 + i * (w + gap)


def bcx(i, x0=30, w=BW, gap=BG):
    return bx(i, x0, w, gap) + w / 2


def brow(y, s, mode="lit", x0=30, w=BW, gap=BG, h=40, fs=20, dstart=None):
    """Cells for a bit string. lit: ones lime, zeros dim. lw: ones light, zeros dim. plain: all light."""
    out = []
    for i, c in enumerate(s):
        st = {"lit": "hit" if c == "1" else "off", "lw": "on" if c == "1" else "off", "plain": "on"}[mode]
        out.append(cell(bx(i, x0, w, gap), y, w, h, c, st, fs))
    return "\n".join(out)


figs = {}

# ---------- Cover: the number in binary and its answer, no technique ----------
dots = "".join(f'<circle class="pop" style="--d:{0.9 + 0.22 * k:.2f}s" cx="{bcx(i):g}" cy="112" r="5" fill="{LIME}"/>' for k, i in enumerate(ONES))
figs["Cover"] = "\n".join([
    txt(180, 38, "180, in binary", 14, MUT, cls="fade", d=0.1),
    f'<g class="up" style="--d:.2s">{brow(52, BITS)}</g>',
    dots,
    f'<text class="pop code" style="--d:1.9s" x="180" y="214" text-anchor="middle" font-size="72" font-weight="600" fill="{LIME}">4</text>',
    txt(180, 250, "of the bits are ones", 15, LW, extra=' font-weight="600"', cls="fade", d=2.2),
])

# ---------- The problem: eight bits, light the ones, count ----------
T1 = "Count the ones in the binary form."
t_take = at(T1, "Take", default=8.0)
t_set = at(T1, "set", 1, default=5.0)
t_four = at(T1, "four", 1, default=13.0)
t_ans = at(T1, "answer", default=16.0)
light = [t_four + 0.5 * k for k in range(len(ONES))]
pr = [txt(180, 30, "180, in binary", 14, MUT, cls="fade", d=0.3),
      f'<g class="up" style="--d:.3s">{brow(44, BITS, "plain")}</g>']
pr.append("".join(cell(bx(i), 44, BW, 40, "0", "off", 20, cls="fade", d=t_four) for i, c in enumerate(BITS) if c == "0"))
pr.append("".join(cell(bx(i), 44, BW, 40, "1", "hit", 20, cls="pop", d=light[k]) for k, i in enumerate(ONES)))
pr.append(f'<g class="up" style="--d:{t_set:.2f}s"><rect x="40" y="108" width="280" height="40" rx="10" fill="{P}"/>'
          f'<text x="180" y="134" text-anchor="middle" font-size="15" fill="{LW}">a bit that is 1 is a <tspan font-weight="600" fill="{LIME}">set bit</tspan></text></g>')
pr.append(txt(180, 184, "set bits so far", 13, MUT, cls="fade", d=t_four - 0.3))
pr.append(swap_text(180, 236, ["0", "1", "2", "3", "4"], [t_four - 0.2] + light, fs=48, fill=LW, final_fill=LIME))
pr.append(caption("Four set bits. The answer is 4.", t_ans))
figs["TheProblem"] = "\n".join(pr)

# ---------- The rules ----------
T2 = "At most thirty one bits."
rules = [("n is positive", "so it has at least one set bit", at(T2, "positive", 1, default=0.4)),
         ("n fits in 31 bits", "at most 31 bits, answer 1 to 31", at(T2, "fits", default=3.0)),
         ("n up to 2,147,483,647", "never loop up to n itself", at(T2, "Looping", default=9.0))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 14 + k * 84
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 30}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 54}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("Look at the bits, not at the value.", at(T2, "Look", 2, default=12.0), y=284, color=MUT))
figs["TheRules"] = "\n".join(ru)

# ---------- Think first: what the last bit tells you ----------
T3 = "What does the last bit tell you?"
t_look = at(T3, "Look", default=0.3)
t_last = at(T3, "last", 2, default=2.4)
t_even = at(T3, "even", default=4.0)
t_halve = at(T3, "Halve", 1, default=5.0)
t_off = at(T3, "falls", default=9.0)
t_again = at(T3, "again", default=11.0)
t_odd = at(T3, "odd", default=15.0)
t_ques = at(T3, "What", 2, default=17.0)
LX0, LW_, LG_ = 50, 28, 3
LROWS = [(46, "10110100", "180"), (126, "01011010", "90"), (206, "00101101", "45")]
lb = []
for k, (y, s, dec) in enumerate(LROWS):
    d = [t_look, t_halve + 0.3, t_again + 0.3][k]
    lb.append(f'<g class="up" style="--d:{d:.2f}s">{brow(y, s, "lw", x0=LX0, w=LW_, gap=LG_, h=36, fs=16)}'
              f'<text x="12" y="{y + 25}" class="code" font-size="17" font-weight="600" fill="{LW}">{dec}</text></g>')
lastx = LX0 + 7 * (LW_ + LG_)
lb.append(outline(lastx - 3, 46 - 3, LW_ + 6, 42, LIME, t_last, sw=3))
lb.append(txt(lastx + LW_ + 12, 70, "even", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_even))
lb.append(arrow_v(180, 90, 122, t_halve))
lb.append(txt(196, 112, "halve", 13, MUT, anchor="start", cls="fade", d=t_halve))
lb.append(txt(352, 112, "last bit falls off", 12, CORAL, anchor="end", cls="fade", d=t_off))
lb.append(arrow_v(180, 170, 202, t_again))
lb.append(txt(196, 192, "halve", 13, MUT, anchor="start", cls="fade", d=t_again))
lb.append(outline(lastx - 3, 206 - 3, LW_ + 6, 42, LIME, t_odd - 0.6, sw=3))
lb.append(txt(lastx + LW_ + 12, 230, "odd", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_odd))
lb.append(caption("Even or odd: the last bit says.", t_ques, y=284))
figs["LastBit"] = "\n".join(lb)

# ---------- The obvious way: check the last bit, halve, repeat ----------
T4 = "Check the last bit, then halve."
ORD = ["First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth"]
t_ord = [at(T4, w, default=6.0 + 1.6 * k) for k, w in enumerate(ORD)]
ev = trace_shift(N)
assert [e[0] for e in ev] == [int(c) for c in BITS[::-1]]
t_tally = {2: at(T4, "tally", 2, default=9.5), 3: at(T4, "tally", 3, default=14.0), 4: at(T4, "tally", 4, default=16.0), 5: at(T4, "tally", 5, default=22.0)}
ones_seen = [k for k, e in enumerate(ev) if e[0] == 1]  # turns 2, 4, 5, 7
tally_times = [t_tally[2], t_tally[3], t_tally[4], t_tally[5]]
RY = 56
sw_parts = []
for k in range(8):
    nbits = 8 - k
    s = BITS[:nbits]
    t_in = 0.3 if k == 0 else t_ord[k] - 0.5
    inner = brow(RY, s, "lw") + outline(bx(nbits - 1) - 3, RY - 3, BW + 6, 46, LIME, t_ord[k], sw=3)
    el = f'<g class="fade" style="--d:{t_in:.2f}s">{inner}</g>'
    if k < 7:
        el = f'<g class="out" style="--d:{t_ord[k + 1] - 0.55:.2f}s">{el}</g>'
    sw_parts.append(el)
dec_times = [0.3] + [t_ord[k] - 0.5 for k in range(1, 8)]
sw_parts.append(txt(172, 42, "n =", 16, MUT, anchor="end", cls="fade", d=0.3))
sw_parts.append(swap_text(204, 42, [str(e[1]) for e in ev], dec_times, fs=20, fill=LW))
sw_parts.append(txt(180, 134, "bits read, last first", 13, MUT, cls="fade", d=t_ord[0] - 0.2))
for k, e in enumerate(ev):
    sw_parts.append(cell(bx(k), 142, BW, 34, e[0], "hit" if e[0] else "off", 18, cls="pop", d=t_ord[k] + 0.45))
sw_parts.append(txt(180, 208, "tally", 13, MUT, cls="fade", d=0.3))
sw_parts.append(swap_text(180, 252, ["0", "1", "2", "3", "4"], [0.3] + tally_times, fs=40, fill=LW, final_fill=LIME))
sw_parts.append(caption("Eight turns to count four ones.", t_ord[7] + 2.2, y=284))
figs["ShiftWay"] = "\n".join(sw_parts)

# ---------- Cost of the obvious way ----------
T5 = "It checks every bit, even zeros."
t_sixty = at(T5, "Sixty", default=4.5)
t_seven = at(T5, "seven", default=7.0)
t_six = at(T5, "Six", default=9.0)
t_bill = at(T5, "billion", default=13.0)
t_rep = at(T5, "repeated", default=19.0)
SB = "1000000"
SX0 = 49
sc = [txt(180, 28, "64, in binary", 14, MUT, cls="fade", d=t_sixty - 0.2),
      f'<g class="up" style="--d:{t_sixty:.2f}s">{brow(38, SB, "lit", x0=SX0, h=38, fs=18)}</g>']
for i in range(7):  # turn boxes under each bit: turn 1 is the right-most bit
    turn = 7 - i
    useful = i == 0
    d = t_seven + 0.1 * (turn - 1)
    sc.append(cell(bx(i, SX0), 84, BW, 26, turn, "hit" if useful else "bad", 14, cls="pop", d=d))
sc.append(txt(180, 132, "6 turns on zeros, 1 on the set bit", 13, CORAL, cls="fade", d=t_six))
sc.append(txt(180, 168, "about a billion, one set bit: 31 turns", 14, LW, extra=' font-weight="600"', cls="fade", d=t_bill))
SQ, SG, SXS = 8.5, 2, 18
for k in range(31):
    sc.append(f'<rect class="fade" style="--d:{t_bill + 0.3 + 0.05 * k:.2f}s" x="{SXS + k * (SQ + SG):g}" y="182" width="{SQ}" height="22" rx="2" fill="{LIME if k == 30 else CORAL}"/>')
sc.append(txt(180, 226, "30 of them step past zeros", 13, CORAL, cls="fade", d=t_bill + 2.0))
sc.append(caption("Stepping past zeros is wasted work.", t_rep, y=272, color=LIME))
figs["ShiftCost"] = "\n".join(sc)

# ---------- The key idea: clear the lowest set bit ----------
T6 = "Jump from one set bit to the next."
t_clear = at(T6, "Clear", default=9.0)
t_count = at(T6, "count", default=11.5)
t_repeat = at(T6, "Repeat", default=13.0)
t_every = at(T6, "Every", default=16.0)
LOW = max(i for i, c in enumerate(BITS) if c == "1")  # index 5
assert LOW == 5
AFTER = BITS[:LOW] + "0" + BITS[LOW + 1:]
assert AFTER == "10110000" and int(AFTER, 2) == 176
ky = [txt(180, 34, "180", 15, MUT, extra=' font-weight="600"', cls="fade code", d=0.1),
      f'<g class="up" style="--d:.2s">{brow(44, BITS)}</g>',
      f'<g class="pop" style="--d:{t_clear - 0.5:.2f}s">{ptr_up(bcx(LOW), 92, "lowest set bit")}</g>',
      outline(bx(LOW) - 3, 41, BW + 6, 46, CORAL, t_clear - 0.5, sw=3),
      arrow_v(180, 134, 158, t_clear),
      f'<g class="up" style="--d:{t_clear + 0.3:.2f}s">{brow(166, AFTER)}</g>',
      cell(bx(LOW), 166, BW, 40, "0", "bad", 20, cls="fade", d=t_clear + 0.3),
      txt(180, 232, "176", 15, MUT, extra=' font-weight="600"', cls="fade code", d=t_clear + 0.3),
      f'<g class="pop" style="--d:{t_count:.2f}s"><rect x="236" y="130" width="100" height="28" rx="8" fill="{P}"/>'
      f'<text x="286" y="149" text-anchor="middle" font-size="14" font-weight="600" fill="{LIME}">count 1</text></g>',
      txt(180, 258, "repeat until the number is 0", 14, LW, extra=' font-weight="600"', cls="fade", d=t_repeat),
      caption("One set bit gone each turn.", t_every, y=284)]
figs["KeyIdea"] = "\n".join(ky)

# ---------- Subtracting one flips the lowest set bit ----------
T7 = "Minus one flips the lowest set bit."
t_th = at(T7, "thousand", default=1.5)
t_nines = at(T7, "nines", default=6.0)
t_bin = at(T7, "Binary", default=8.0)
t_sub = at(T7, "subtract", default=11.0)
t_lowest = at(T7, "lowest", 2, default=13.0)
t_below = at(T7, "below", 2, default=16.0)
t_above = at(T7, "above", default=19.0)
M0, MW = 52, 30
MBITS = format(N - 1, "08b")
assert MBITS == "10110011"
mo = [f'<text class="fade code" style="--d:{t_th:.2f}s" x="180" y="44" text-anchor="middle" font-size="24" font-weight="600" fill="{LW}">1000 <tspan fill="{MUT}">− 1 =</tspan> '
      f'<tspan class="fade" fill="{LW}">0</tspan><tspan fill="{LIME}">999</tspan></text>',
      txt(180, 68, "the 1 drops to 0, the zeros below fill with 9s", 13, MUT, cls="fade", d=t_nines)]
mo.append(f'<text class="fade code" style="--d:{t_bin:.2f}s" x="8" y="136" font-size="16" font-weight="600" fill="{LW}">180</text>')
mo.append(f'<g class="up" style="--d:{t_bin:.2f}s">{brow(108, BITS, "lit", x0=M0, w=MW, h=40)}</g>')
mo.append(f'<text class="fade code" style="--d:{t_sub:.2f}s" x="8" y="188" font-size="16" font-weight="600" fill="{LW}">179</text>')
row2 = []
for i, c in enumerate(MBITS):
    st = "bad" if i == LOW else ("hit" if c == "1" else "off")
    row2.append(cell(bx(i, M0, MW), 160, MW, 40, c, st, 20))
mo.append(f'<g class="up" style="--d:{t_sub:.2f}s">{"".join(row2)}</g>')
mo.append(outline(bx(LOW, M0, MW) - 3, 157, MW + 6, 46, CORAL, t_lowest, sw=3))
mo.append(outline(bx(LOW + 1, M0, MW) - 3, 157, 2 * (MW + BG) - BG + 6, 46, LIME, t_below, sw=3))
x_a1, x_a2 = bx(0, M0, MW), bx(LOW - 1, M0, MW) + MW
mo.append(f'<path class="draw" style="--d:{t_above:.2f}s" pathLength="1" d="M{x_a1:g} 216 v6 H{x_a2:g} v-6" fill="none" stroke="{MUT}" stroke-width="2" stroke-linecap="round"/>')
mo.append(txt((x_a1 + x_a2) / 2, 240, "unchanged", 13, MUT, cls="fade", d=t_above))
x_b1, x_b2 = bx(LOW, M0, MW), bx(7, M0, MW) + MW
mo.append(f'<path class="draw" style="--d:{t_above + 0.5:.2f}s" pathLength="1" d="M{x_b1:g} 216 v6 H{x_b2:g} v-6" fill="none" stroke="{LIME}" stroke-width="2" stroke-linecap="round"/>')
mo.append(txt((x_b1 + x_b2) / 2, 240, "flipped", 13, LIME, cls="fade", d=t_above + 0.5))
mo.append(caption("Flip the lowest one and all below it.", t_above + 1.6, y=284))
figs["MinusOne"] = "\n".join(mo)

# ---------- Bitwise and: the number with the one before it ----------
T8 = "Bitwise and clears one set bit."
t_cmp = at(T8, "compares", default=1.5)
t_put = at(T8, "Put", default=8.0)
t_ab = at(T8, "Above", default=12.0)
t_from = at(T8, "From", default=16.0)
t_res = at(T8, "result", default=19.0)
t_gone = at(T8, "gone", default=22.0)
A0 = 52
RES = format(N & (N - 1), "08b")
assert RES == "10110000" and N & (N - 1) == 176
ad = [f'<g class="up" style="--d:{t_cmp:.2f}s"><rect x="30" y="8" width="300" height="26" rx="8" fill="{P}"/>'
      f'<text x="180" y="26" text-anchor="middle" font-size="13" fill="{LW}">1 and 1 gives 1. Anything else gives 0.</text></g>']
ad.append(f'<text class="fade code" style="--d:{t_put:.2f}s" x="8" y="{70}" font-size="15" font-weight="600" fill="{LW}">180</text>')
ad.append(f'<text class="fade code" style="--d:{t_put:.2f}s" x="8" y="{112}" font-size="15" font-weight="600" fill="{LW}">179</text>')
ad.append(f'<g class="up" style="--d:{t_put:.2f}s">{brow(46, BITS, "lit", x0=A0, w=MW, h=34, fs=18)}{brow(88, MBITS, "lit", x0=A0, w=MW, h=34, fs=18)}</g>')
ad.append(f'<path class="draw" style="--d:{t_res - 0.6:.2f}s" pathLength="1" d="M{A0 - 6} 132 H{bx(7, A0, MW) + MW + 6:g}" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round"/>')
ad.append(txt(8, 137, "and", 13, MUT, anchor="start", cls="fade", d=t_res - 0.6))
ad.append(f'<text class="fade code" style="--d:{t_res:.2f}s" x="8" y="162" font-size="15" font-weight="600" fill="{LIME}">176</text>')
res_cells = []
for i, c in enumerate(RES):
    st = "bad" if i >= LOW else ("hit" if c == "1" else "off")
    res_cells.append(cell(bx(i, A0, MW), 140, MW, 34, c, st, 18))
ad.append(f'<g class="up" style="--d:{t_res:.2f}s">{"".join(res_cells)}</g>')
keep_w = 5 * (MW + BG) - BG + 8
ad.append(outline(A0 - 4, 42, keep_w, 136, LIME, t_ab, dash=True, sw=2.5, cls="fade"))
ad.append(txt(A0 - 4 + keep_w / 2, 200, "same: kept", 13, LIME, extra=' font-weight="600"', cls="fade", d=t_ab))
clr_x = bx(5, A0, MW) - 4
clr_w = 3 * (MW + BG) - BG + 8
ad.append(outline(clr_x, 42, clr_w, 136, CORAL, t_from, dash=True, sw=2.5, cls="fade"))
ad.append(txt(clr_x + clr_w / 2, 200, "cleared", 13, CORAL, extra=' font-weight="600"', cls="fade", d=t_from))
ad.append(caption("180 & 179 = 176. One set bit gone.", t_gone, y=250))
figs["AndStep"] = "\n".join(ad)

# ---------- The walk: repeat until zero ----------
T9 = "Repeat until the number is zero."
tr = trace_clear(N)
assert [(e[0], e[2], e[3]) for e in tr] == [(180, 176, 1), (176, 160, 2), (160, 128, 3), (128, 0, 4)]
t_c = [at(T9, "Clear", 1, default=3.0), at(T9, "Clear", 2, default=8.0), at(T9, "Then", default=12.0), at(T9, "more", default=15.5)]
t_res_w = [at(T9, "six", default=5.5), at(T9, "sixty", default=10.0), at(T9, "eight", default=13.5), at(T9, "zero", 3, default=17.0)]
t_tal = [at(T9, "tally", k, default=7 + 3 * k) for k in range(2, 6)]
t_end = at(T9, "four", 2, default=21.0)
WY = 62
wk = [f'<g class="up" style="--d:.2s">{brow(WY, BITS)}</g>']
low_idx = [7 - ((e[0] & -e[0]).bit_length() - 1) for e in tr]  # column of the lowest set bit at each turn
assert low_idx == [5, 3, 2, 0]
for k in range(4):
    i = low_idx[k]
    wk.append(cell(bx(i), WY, BW, 40, "0", "bad", 20, cls="fade", d=t_c[k]))
    wk.append(cell(bx(i), WY, BW, 40, "0", "off", 20, cls="fade", d=t_c[k] + 0.7))
values = ["180"] + [str(e[2]) for e in tr]
wk.append(swap_text(180, 44, values, [0.2] + [t_res_w[k] - 0.3 for k in range(4)], fs=20, fill=LW))
eqs = [f"{e[0]} & {e[1]} = {e[2]}" for e in tr]
wk.append(swap_text(180, 142, eqs, [t_c[k] + 0.2 for k in range(4)], fs=19, fill=LW))
wk.append(txt(180, 190, "tally", 13, MUT, cls="fade", d=0.3))
wk.append(swap_text(180, 240, ["0", "1", "2", "3", "4"], [0.3] + t_tal, fs=44, fill=LW, final_fill=LIME))
wk.append(caption("Four turns for four set bits.", t_end, y=284))
figs["ClearWalk"] = "\n".join(wk)

# ---------- The code: must match solution.hamming_weight line for line ----------
CODE = [
    (0, [("def ", K), ("hamming_weight(n):", W)]),
    (1, [("count = 0", W)]),
    (1, [("while ", K), ("n:", W)]),
    (2, [("n &= n - 1", LIME)]),
    (2, [("count += 1", W)]),
    (1, [("return ", K), ("count", W)]),
]
T10 = "Each turn is one line of clearing."
cues10 = [((1, 1), at(T10, "Start", default=3.0)), ((2, 2), at(T10, "While", default=5.0)),
          ((3, 3), at(T10, "bitwise", default=8.0)), ((4, 4), at(T10, "Add", default=13.0)),
          ((5, 5), at(T10, "When", default=15.0))]
Y0, LH = 6, 28
bars = []
for k, ((a, b), t) in enumerate(cues10):
    y = Y0 + 44 + a * LH - 17
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{y}" width="332" height="{(b - a + 1) * LH - 2}" rx="4" fill="{MID}" opacity=".9"/>'
    if k < len(cues10) - 1:
        rect = f'<g class="out" style="--d:{cues10[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    bars.append(rect)
figs["Code"] = "\n".join([code_window(CODE, y0=Y0, lh=LH, fs=16, h=len(CODE) * LH + 34, under=bars),
                          txt(180, 242, "n &= n - 1 clears the lowest set bit", 15, LIME, extra=' font-weight="600"', cls="fade", d=at(T10, "bitwise", default=8.0) + 0.8),
                          txt(180, 270, "the turns counted are the set bits", 14, MUT, cls="fade", d=at(T10, "When", default=15.0) + 0.8)])

# ---------- Many calls: look up a byte at a time ----------
T11 = "Many calls? Look up one byte."
BIG = 2**24 + 180
assert BIG == 16777396
BYTES = [format((BIG >> s) & 255, "08b") for s in (24, 16, 8, 0)]
assert BYTES == ["00000001", "00000000", "00000000", "10110100"]
t_table = at(T11, "table", 1, default=4.0)
t_split = at(T11, "split", default=10.0)
t_look = at(T11, "lookups", default=13.0)
t_four2 = at(T11, "four", 3, default=17.0)
bt = [f'<g class="up" style="--d:{t_table:.2f}s"><rect x="40" y="10" width="280" height="40" rx="10" fill="{P}"/>'
      f'<text x="180" y="28" text-anchor="middle" font-size="13" fill="{MUT}">built once: 256 entries</text>'
      f'<text x="180" y="44" text-anchor="middle" font-size="13" fill="{LW}">ones in each byte, 0 to 255</text></g>',
      txt(180, 80, "16,777,396 as four bytes", 13, MUT, cls="fade", d=t_split)]
for k, b in enumerate(BYTES):
    x = 12 + k * 86
    bt.append(f'<g class="up" style="--d:{t_split + 0.15 * k:.2f}s"><rect x="{x}" y="90" width="78" height="38" rx="8" fill="{LW}"/>'
              f'<text x="{x + 39}" y="114" text-anchor="middle" class="code" font-size="13" font-weight="600" fill="{G}">{b}</text></g>')
    cnt = b.count("1")
    bt.append(arrow_v(x + 39, 134, 158, t_look + 0.3 * k))
    bt.append(cell(x + 19, 164, 40, 36, cnt, "hit" if cnt else "off", 20, cls="pop", d=t_look + 0.3 * k + 0.2))
    if k < 3:
        bt.append(txt(x + 82, 188, "+", 18, MUT, cls="fade", d=t_look + 0.3 * k + 0.2))
bt.append(txt(180, 232, "= 5", 36, LIME, extra=' font-weight="600"', cls="fade code", d=t_four2 - 1.0))
bt.append(caption("Four lookups per call, any number.", t_four2 + 0.5, y=284))
figs["ByteTable"] = "\n".join(bt)

# ---------- Cost: old against new ----------
T12 = "Turns follow the set bits."
groups = [("64, one set bit", 7, 1, at(T12, "Sixty", default=9.0)),
          ("about a billion, one set bit", 31, 1, at(T12, "billion", default=13.0)),
          ("2,147,483,647, all ones", 31, 31, at(T12, "All", default=17.0))]
BARW = 240
cs = []
for k, (label, a, b, d) in enumerate(groups):
    y = 12 + k * 78
    cs.append(txt(16, y + 14, label, 14, MUT, anchor="start", cls="fade", d=d))
    wa, wb = max(3.0, a / 31 * BARW), max(3.0, b / 31 * BARW)
    cs.append(f'<rect class="grow" style="--d:{d + 0.1:.2f}s" x="16" y="{y + 22}" width="{wa:g}" height="18" rx="4" fill="{CORAL}"/>')
    cs.append(txt(16 + wa + 8, y + 36, f"{a} turns" if a > 1 else "1 turn", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=d + 0.5))
    cs.append(f'<rect class="grow" style="--d:{d + 0.5:.2f}s" x="16" y="{y + 46}" width="{wb:g}" height="18" rx="4" fill="{LIME}"/>')
    cs.append(txt(16 + wb + 8, y + 60, f"{b} turns" if b > 1 else "1 turn", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=d + 0.9))
ly = 254
cs.append(f'<g class="fade" style="--d:{at(T12, "gain", default=24.0):.2f}s"><rect x="16" y="{ly - 10}" width="12" height="12" rx="3" fill="{CORAL}"/>'
          f'<text x="34" y="{ly}" font-size="13" fill="{MUT}">check and halve</text>'
          f'<rect x="170" y="{ly - 10}" width="12" height="12" rx="3" fill="{LIME}"/>'
          f'<text x="188" y="{ly}" font-size="13" fill="{MUT}">clear the lowest</text></g>')
cs.append(caption("Same worst case. Better when ones are few.", at(T12, "gain", default=24.0) + 0.4, y=284))
figs["Cost"] = "\n".join(cs)

# ---------- Watch out ----------
T13 = "Stop at zero, not at one."
edge = [("bug: loop while n > 1", "n = 1", "0 ✗", True, at(T13, "stops", default=3.5)),
        ("loop while n", "n = 1", "1 ✓", False, at(T13, "extremes", default=9.0)),
        ("one set bit at the top", "n = 1073741824", "1 ✓", False, at(T13, "single", default=11.5)),
        ("all thirty one ones", "n = 2147483647", "31 ✓", False, at(T13, "ones", default=15.0))]
ed = []
for k, (label, a, verdict, bad, d) in enumerate(edge):
    y = 8 + k * 64
    ed.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="56" rx="10" fill="{P}"' +
              (f' stroke="{CORAL}" stroke-width="2"' if bad else "") + "/>"
              f'<text x="22" y="{y + 20}" font-size="13" fill="{CORAL if bad else MUT}">{esc(label)}</text>'
              f'<text x="22" y="{y + 44}" class="code" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="214" y="{y + 44}" font-size="16" fill="{MUT}">→</text>'
              f'<text x="336" y="{y + 44}" text-anchor="end" class="code" font-size="16" font-weight="600" fill="{CORAL if bad else LIME}">{esc(verdict)}</text></g>')
ed.append(caption("Loop until n is zero.", edge[-1][4] + 2.0, y=284))
figs["EdgeCases"] = "\n".join(ed)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
