"""Generate the lc-multiply-strings short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-multiply-strings/figures.py src/components/shorts/figures/lc-multiply-strings
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import count_steps, multiply, trace_add, trace_carry, trace_drop, trace_rows  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-multiply-strings"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

A, B = "234", "56"
ANSWER = multiply(A, B)
DROPS = trace_drop(A, B)
CARRIES, FINAL = trace_carry(A, B)
ROWS = trace_rows(A, B)
assert ANSWER == "13104" and FINAL == [1, 3, 1, 0, 4]
assert [(r[2], r[3]) for r in ROWS] == [("1404", "1404"), ("11700", "13104")]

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
    assert len(words) == len(c["words"]), (card, "word count")
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase, c["text"])
    return c["words"][hits[nth]][0]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, bold=True, code=False):
    classes = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{classes}"' if classes else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def num(x, y, s, fs=20, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, cls, d, code=True)


def caption(text, d, y=280, color=LIME, fs=15):
    return txt(180, y, text, fs, color, cls="fade", d=d)


def tile(x, y, s, fill=LW, ink=G, w=40, h=42, fs=22, stroke=None):
    """A digit tile centred on x, top at y."""
    st = f' stroke="{stroke}" stroke-width="2.5"' if stroke else ""
    t = num(x, y + h / 2 + fs * 0.35, s, fs, ink) if s != "" else ""
    return f'<rect x="{x - w / 2:g}" y="{y:g}" width="{w}" height="{h}" rx="8" fill="{fill}"{st}/>{t}'


def ring(x, y, w=40, h=42, color=LIME):
    return f'<rect x="{x - w / 2 - 4:g}" y="{y - 4:g}" width="{w + 8}" height="{h + 8}" rx="11" fill="none" stroke="{color}" stroke-width="3"/>'


def window(start, end, inner):
    """Visible from start, gone at end (None keeps it)."""
    el = g("fade", start, inner)
    return g("out", end, el) if end is not None else el


def swap(x, y, values, times, fs=18, fill=LW, fills=None, code=True):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    out = []
    for k, (v, t) in enumerate(zip(values, times)):
        el = txt(x, y, v, fs, fills[k] if fills else fill, cls="fade", d=t, code=code)
        if k + 1 < len(values):
            el = g("out", times[k + 1] - 0.08, el)
        out.append(el)
    return "\n".join(out)


def token(x0, y0, x1, y1, s, d, r=15, fill=LIME, fs=15, hide=None):
    """A value that appears at (x0, y0) at d, glides to (x1, y1), then optionally leaves."""
    body = f'<circle cx="{x1:g}" cy="{y1:g}" r="{r}" fill="{fill}"/>' + num(x1, y1 + fs * 0.35, s, fs, G)
    el = g("fade", d, g("move", d + 0.2, body, f";--dx:{x0 - x1:g}px;--dy:{y0 - y1:g}px"))
    return g("out", hide, el) if hide is not None else el


figs = {}

# Paper columns: five places, the ones digit on the right.
COL = [92, 140, 188, 236, 284]

# ---------- Cover ----------
cv = []
for k, c in enumerate(A):
    cv.append(g("pop", 0.2 + 0.1 * k, tile(COL[2 + k], 24, c)))
for k, c in enumerate(B):
    cv.append(g("pop", 0.6 + 0.1 * k, tile(COL[3 + k], 80, c)))
cv.append(txt(COL[1], 112, "×", 30, LIME, cls="fade", d=0.6))
cv.append(f'<path class="draw" style="--d:.9s" pathLength="1" d="M66 138 H312" stroke="{MID}" stroke-width="4" stroke-linecap="round" fill="none"/>')
for k, c in enumerate(ANSWER):
    cv.append(g("pop", 1.2 + 0.12 * (4 - k), tile(COL[k], 154, c, LIME)))
cv.append(txt(180, 232, '"234" × "56" = "13104"', 16, LW, cls="fade", d=2.0, code=True))
cv.append(caption("Text in, text out.", 2.3, y=270))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: strings in, a string out ----------
c = 2
t_str = T(c, "Each number is a string")
t_mul = T(c, "Multiply the two numbers")
t_ret = T(c, "and return the product")
t_38 = T(c, "The text thirty eight")
t_7 = T(c, "times the text seven")
t_266 = T(c, "gives the text")
pr = [txt(98, 30, "num1", 14, MUT, cls="fade", d=0.2, code=True), txt(268, 30, "num2", 14, MUT, cls="fade", d=0.3, code=True)]
for k, (x, ch) in enumerate([(74, "3"), (122, "8"), (268, "7")]):
    pr.append(g("up", t_str + 0.2 * k, tile(x, 44, ch)))
for k, x in enumerate([40, 156, 234, 302]):
    pr.append(txt(x, 76, '"', 26, MUT, cls="fade", d=t_str, code=True))
pr.append(txt(190, 76, "×", 30, LIME, cls="pop", d=t_mul))
pr.append(g("fade", t_38, ring(74, 44) + ring(122, 44)))
pr.append(g("fade", t_7, ring(268, 44)))
pr.append(f'<path class="draw" style="--d:{t_ret:.2f}s" pathLength="1" d="M180 102 V140 M170 130 L180 141 L190 130" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
for k, ch in enumerate("266"):
    pr.append(g("pop", t_266 + 0.25 * k, tile(132 + 48 * k, 156, ch, LIME)))
pr.append(txt(98, 188, '"', 26, MUT, cls="fade", d=t_266, code=True) + txt(262, 188, '"', 26, MUT, cls="fade", d=t_266, code=True))
pr.append(txt(180, 232, "also a string", 14, MUT, cls="fade", d=t_266 + 0.8))
pr.append(caption("38 × 7 = 266", t_266 + 1.2, y=274, fs=17))
figs["TextInputs"] = "\n".join(pr)

# ---------- The rules ----------
c = 3
r1 = T(c, "Each string has")
r2 = T(c, "You may not turn")
r2b = T(c, "Big integer libraries")
r3 = T(c, "And the answer")
rules = [("1 to 200 digits each", "no extra zero in front", MUT, r1),
         ("no int(num1), no big integers", "read one digit at a time", CORAL, r2),
         ("answer: up to 400 digits", "the two lengths added together", LIME, r3)]
rp = []
for k, (rule, imp, col, d) in enumerate(rules):
    y = 14 + k * 82
    rp.append(g("up", d, f'<rect x="8" y="{y}" width="344" height="72" rx="10" fill="{P}"/>' + num(24, y + 30, rule, 16, LW, anchor="start")))
    rp.append(g("fade", d + 0.9 if k != 1 else r2b, txt(24, y + 55, "→ " + imp, 14, col, anchor="start")))
rp.append(caption("Do it digit by digit.", r3 + 1.8, y=282, color=LW, fs=14))
figs["TheRules"] = "\n".join(rp)

# ---------- Think first: what each digit is worth ----------
c = 4
t_look = T(c, "Look at two hundred")
t_two = T(c, "The two is not")
t_five = T(c, "The five is not")
t_which = T(c, "Which small multiplications")
TX = [80, 180, 280]
BX = [130, 230]
dw = []
for k, ch in enumerate(A):
    dw.append(g("pop", t_look + 0.15 * k, tile(TX[k], 22, ch, w=46)))
for k, ch in enumerate(B):
    dw.append(g("pop", t_look + 0.5 + 0.15 * k, tile(BX[k], 196, ch, w=46)))
dw.append(g("fade", t_two, ring(TX[0], 22, w=46, color=CORAL)))
for k, v in enumerate(["200", "30", "4"]):
    dw.append(num(TX[k], 86, v, 17, LIME, cls="pop", d=t_two + 0.6 + 0.2 * k))
dw.append(g("fade", t_five, ring(BX[0], 196, w=46, color=CORAL)))
for k, v in enumerate(["50", "6"]):
    dw.append(num(BX[k], 262, v, 17, LIME, cls="pop", d=t_five + 0.6 + 0.2 * k))
n = 0
for i in range(3):
    for j in range(2):
        dw.append(f'<path class="draw" style="--d:{t_which + 0.22 * n:.2f}s" pathLength="1" d="M{TX[i]} 96 L{BX[j]} 188" stroke="{MUT}" stroke-width="2" fill="none"/>')
        n += 1
dw.append(g("pop", t_which + 1.5, f'<rect x="126" y="126" width="108" height="32" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>' + txt(180, 147, "which ones?", 14, LIME)))
dw.append(caption("Each digit has a place value.", t_which + 2.0, y=288, color=LW, fs=14))
figs["DigitWorth"] = "\n".join(dw)

# ---------- Think first: how long can the answer be ----------
c = 5
l1 = T(c, "Nine times nine")
l2 = T(c, "Ninety nine times")
l3 = T(c, "Nine hundred ninety nine")
lq = T(c, "What does that tell")
al = []
for k, (eq, digits, d) in enumerate([("9 × 9 = 81", 2, l1), ("99 × 99 = 9801", 4, l2), ("999 × 999 = 998001", 6, l3)]):
    y = 14 + 74 * k
    al.append(g("up", d, f'<rect x="8" y="{y}" width="344" height="62" rx="12" fill="{P}"/>' + num(24, y + 26, eq, 17, LW, anchor="start")))
    for m in range(digits):
        al.append(g("pop", d + 0.7 + 0.12 * m, f'<rect x="{24 + 24 * m}" y="{y + 36}" width="20" height="16" rx="4" fill="{LIME}"/>'))
    al.append(txt(336, y + 50, f"{digits} digits", 14, LIME, anchor="end", cls="fade", d=d + 1.3))
al.append(caption("How much room do you need?", lq, y=266, color=LW, fs=16))
figs["AnswerLength"] = "\n".join(al)

# ---------- The obvious way: one row per digit ----------
c = 7
t_paper = T(c, "Do it as on paper")
t_six = T(c, "Six times")
t_r1 = T(c, "is one thousand", 0)
t_then = T(c, "Then five times")
t_r2 = T(c, "is one thousand", 1)
t_fifty = T(c, "That five means fifty")
t_shift = T(c, "shift the row")
t_zero = T(c, "with a zero")


def paper_top(d=0.2):
    out = []
    for k, ch in enumerate(A):
        out.append(g("fade", d, tile(COL[2 + k], 12, ch)))
    for k, ch in enumerate(B):
        out.append(g("fade", d, tile(COL[3 + k], 62, ch)))
    out.append(txt(COL[2], 94, "×", 28, LIME, cls="fade", d=d))
    out.append(f'<path class="fade" style="--d:{d:.2f}s" d="M66 116 H312" stroke="{MID}" stroke-width="4" stroke-linecap="round" fill="none"/>')
    return "\n".join(out)


pp = [paper_top(t_paper)]
pp.append(window(t_six, t_then - 0.1, ring(COL[4], 62) + "".join(ring(COL[2 + k], 12) for k in range(3))))
pp.append(window(t_then, None, ring(COL[3], 62, color=CORAL)))
for k, ch in enumerate(reversed("1404")):
    pp.append(g("pop", t_r1 + 0.3 * k, tile(COL[4 - k], 128, ch, LIME)))
pp.append(txt(38, 156, "× 6", 15, MUT, cls="fade", d=t_r1))
# the second row: written under the ones column, then shifted one place left
row2 = "".join(g("pop", t_r2 + 0.3 * k, tile(COL[3 - k], 180, ch, LW)) for k, ch in enumerate(reversed("1170")))
pp.append(g("move", t_shift, row2, ";--dx:48px"))
pp.append(txt(38, 208, "× 5", 15, MUT, cls="fade", d=t_r2))
pp.append(g("pop", t_zero, tile(COL[4], 180, "0", CORAL, INK)))
pp.append(g("fade", t_fifty, txt(180, 248, "that 5 is really 50", 15, CORAL)))
pp.append(caption("Two digits below, so two rows.", t_zero + 0.7, y=280, color=LW, fs=14))
figs["PaperRows"] = "\n".join(pp)

# ---------- The obvious way: add the rows ----------
c = 8
t_both = T(c, "Both rows are strings")
ct = [T(c, "Four plus zero"), T(c, "Zero plus zero"), T(c, "Four plus seven"), T(c, "One plus one"), T(c, "Then bring down")]
t_w = T(c, "write one")
t_cy = T(c, "carry one")
t_ans = T(c, "The answer is")
ad = []
for k, ch in enumerate("1404"):
    ad.append(g("up", t_both, tile(COL[1 + k], 46, ch)))
for k, ch in enumerate("11700"):
    ad.append(g("up", t_both + 0.3, tile(COL[k], 98, ch)))
ad.append(txt(40, 130, "+", 30, LIME, cls="fade", d=t_both + 0.3))
ad.append(f'<path class="fade" style="--d:{t_both + 0.4:.2f}s" d="M24 152 H312" stroke="{MID}" stroke-width="4" stroke-linecap="round" fill="none"/>')
ends = ct[1:] + [t_ans]
for k in range(5):
    col = 4 - k
    ad.append(window(ct[k], ends[k] - 0.1, f'<rect x="{COL[col] - 24}" y="38" width="48" height="166" rx="10" fill="none" stroke="{LIME}" stroke-width="2.5"/>'))
for k, ch in enumerate(reversed("13104")):
    d = t_w if k == 2 else ct[k] + (0.9 if k < 4 else 0.5)
    ad.append(g("pop", d, tile(COL[4 - k], 160, ch, LIME)))
ad.append(token(COL[2], 130, COL[1], 24, "1", t_cy, r=13))
ad.append(g("fade", t_cy, txt(COL[1] - 20, 29, "carry", 13, LIME, anchor="end")))
COLS = trace_add(ROWS[0][2], ROWS[1][2])
assert "".join(str(col[3]) for col in COLS[::-1]) == ANSWER and [col[4] for col in COLS] == [0, 0, 1, 0, 0]
sums = [" + ".join(map(str, (a, b, cin) if cin else (a, b))) + f" = {a + b + cin}" for a, b, cin, _, _ in COLS[:4]]
ad.append(swap(180, 236, sums + ["1 comes down"], [t + 0.1 for t in ct], fs=18, fill=LW))
ad.append(caption("234 × 56 = 13104", t_ans, y=276, fs=18))
figs["AddRows"] = "\n".join(ad)

# ---------- The cost of the rows ----------
c = 9
ROWS_STEPS, BOX_STEPS, STRINGS = count_steps("9" * 200, "9" * 200)
assert (ROWS_STEPS, BOX_STEPS, STRINGS) == (100100, 40399, 400)
t_200 = T(c, "that is two hundred rows")
t_tot = T(c, "and a new total")
t_400 = T(c, "That is four hundred")
t_walk = T(c, "Each addition walks")
t_steps = T(c, "about one hundred thousand")
rc = [txt(180, 22, "200 digits × 200 digits", 15, LW, cls="fade", d=0.2)]
# the staircase of shifted rows: 10 bars stand for 200
for k in range(10):
    y = 40 + 13 * k
    x = 136 - 11 * k
    rc.append(g("fade", t_200 + 0.13 * k, f'<rect x="{x}" y="{y}" width="120" height="9" rx="3" fill="{LW}"/>'))
rc.append(txt(304, 100, "200 rows", 14, LW, cls="fade", d=t_200 + 1.0))
rc.append(g("fade", t_tot, f'<rect x="37" y="178" width="219" height="14" rx="4" fill="{LIME}"/>' + txt(304, 190, "total", 14, LIME)))
for k in range(3):
    d = t_walk + 0.75 * k
    rc.append(window(d, d + 0.65 if k < 2 else None,
                     f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M256 200 H38" stroke="{CORAL}" stroke-width="4" stroke-linecap="round" fill="none"/>'))
rc.append(txt(146, 221, "read again for every row", 13, CORAL, cls="fade", d=t_walk + 0.3))
rc.append(g("up", t_400, f'<rect x="12" y="236" width="160" height="52" rx="10" fill="{P}"/>' + num(92, 260, "400", 20, CORAL) + txt(92, 279, "temporary strings", 13, MUT)))
rc.append(g("up", t_steps, f'<rect x="188" y="236" width="160" height="52" rx="10" fill="{P}"/>' + num(268, 260, "100,100", 20, CORAL) + txt(268, 279, "digit steps", 13, MUT)))
figs["RowsCost"] = "\n".join(rc)

# ---------- The key idea ----------
c = 10
t_skip = T(c, "Skip the rows")
t_box = T(c, "Make one box")
t_as = T(c, "as many boxes")
t_nr = T(c, "Number the boxes")
t_pair = T(c, "The digit at i")
t_goes = T(c, "goes into box")
t_add = T(c, "Add it there")
t_fix = T(c, "and fix the carries")
BOX = [72, 126, 180, 234, 288]
AX = [72, 126, 180]
BXX = [274, 322]
ki = []
for k, ch in enumerate(A):
    ki.append(g("fade", 0.2, tile(AX[k], 26, ch, w=42)))
for k, ch in enumerate(B):
    ki.append(g("fade", 0.2, tile(BXX[k] - 8, 26, ch, w=42)))
ki.append(txt(224, 54, "×", 24, LIME, cls="fade", d=0.2))
ki.append(txt(8, 17, "i =", 13, MUT, anchor="start", cls="fade", d=t_nr, code=True))
ki.append(txt(232, 17, "j =", 13, MUT, anchor="start", cls="fade", d=t_nr, code=True))
for k in range(3):
    ki.append(num(AX[k], 17, str(k), 14, MUT, cls="fade", d=t_nr + 0.1 * k))
for k in range(2):
    ki.append(num(BXX[k] - 8, 17, str(k), 14, MUT, cls="fade", d=t_nr + 0.4 + 0.1 * k))
for k in range(5):
    ki.append(g("pop", t_box + 0.18 * k, tile(BOX[k], 182, "", P, w=48, h=46, stroke=MID)))
    ki.append(num(BOX[k], 248, str(k), 14, MUT, cls="fade", d=t_nr + 0.1 * k))
    ki.append(g("out", t_add + 0.6, num(BOX[k], 212, "0", 20, MUT, cls="fade", d=t_box + 0.5)) if k == 3
              else num(BOX[k], 212, "0", 20, MUT, cls="fade", d=t_box + 0.5))
ki.append(txt(18, 248, "box", 13, MUT, cls="fade", d=t_nr))
ki.append(txt(180, 270, "3 digits + 2 digits = 5 boxes", 14, LW, cls="fade", d=t_as))
ki.append(g("fade", t_pair, ring(AX[1], 26, w=42) + ring(BXX[1] - 8, 26, w=42)))
ki.append(g("pop", t_goes, f'<rect x="20" y="88" width="320" height="46" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
             + num(180, 117, "box i + j + 1", 19, LIME)))
ki.append(txt(180, 154, "3 × 6: i = 1, j = 1, so box 3", 14, LW, cls="fade", d=t_goes + 1.0, code=True))
ki.append(token(BOX[3], 176, BOX[3], 205, "18", t_add, r=17, fs=17))
ki.append(caption("Carry once, at the end.", t_fix, y=290))
figs["KeyIdea"] = "\n".join(ki)

# ---------- Why it works: one diagonal, one box ----------
c = 11
t_grid = T(c, "Draw every pair")
t_26 = T(c, "The two times the six")
t_35 = T(c, "and the three times the five")
t_hund = T(c, "are both worth hundreds")
t_pos = T(c, "Their positions add up")
t_diag = T(c, "So each diagonal")
t_lat = T(c, "This is the idea")
GX, GY, CW, CH = 66, 40, 76, 54
sd = []
for i, ch in enumerate(A):
    sd.append(g("fade", t_grid, num(GX + CW * i + CW / 2, 28, ch, 20, LW) + txt(GX + CW * i + CW / 2 + 28, 27, f"i={i}", 13, MUT, code=True)))
for j, ch in enumerate(B):
    sd.append(g("fade", t_grid, num(46, GY + CH * j + CH / 2 + 7, ch, 20, LW) + txt(22, GY + CH * j + CH / 2 + 5, f"j={j}", 13, MUT, code=True)))
for i in range(3):
    for j in range(2):
        x, y = GX + CW * i, GY + CH * j
        sd.append(g("pop", t_grid + 0.25 + 0.12 * (i * 2 + j),
                    f'<rect x="{x + 3}" y="{y + 3}" width="{CW - 6}" height="{CH - 6}" rx="8" fill="{P}" stroke="{MID}" stroke-width="2"/>'
                    + num(x + CW / 2, y + CH / 2 + 6, str(int(A[i]) * int(B[j])), 18, LW)))


def cell_ring(i, j, color):
    return f'<rect x="{GX + CW * i + 3}" y="{GY + CH * j + 3}" width="{CW - 6}" height="{CH - 6}" rx="8" fill="none" stroke="{color}" stroke-width="3.5"/>'


sd.append(g("fade", t_26, cell_ring(0, 1, LIME)))
sd.append(g("fade", t_35, cell_ring(1, 0, LIME)))
sd.append(window(t_hund, t_diag - 0.15,
                 txt(180, 176, "2 × 6: 200 × 6 = 1200", 14, LIME, code=True)
                 + txt(180, 196, "3 × 5: 30 × 50 = 1500", 14, LIME, code=True)))
sd.append(window(t_pos, t_diag - 0.15, txt(180, 220, "i + j = 1 for both", 15, LW)))
# the four diagonals, one box each
KB = [66, 123, 180, 237, 294]
for n_, k in enumerate([1, 2, 3, 4]):
    cells = [(i, j) for i in range(3) for j in range(2) if i + j + 1 == k]
    pts = [(GX + CW * i + CW / 2, GY + CH * j + CH / 2) for i, j in cells]
    d = t_diag + 0.45 * n_
    if len(pts) == 2:
        (x0, y0), (x1, y1) = sorted(pts, key=lambda p: -p[0])
        sd.append(f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x0 - 14:g} {y0 + 10:g} L{x1 + 14:g} {y1 - 10:g}" stroke="{LIME}" stroke-width="4" stroke-linecap="round" fill="none"/>')
    total = " + ".join(str(int(A[i]) * int(B[j])) for i, j in cells)
    sd.append(g("up", d + 0.2, f'<rect x="{KB[k] - 27}" y="182" width="54" height="40" rx="8" fill="{LIME}"/>'
                + num(KB[k], 207, total.replace(" ", ""), 13 if "+" in total else 17, G)
                + txt(KB[k], 242, f"box {k}", 13, MUT)))
sd.append(g("fade", t_diag, f'<rect x="{KB[0] - 27}" y="182" width="54" height="40" rx="8" fill="{P}" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>'
            + txt(KB[0], 242, "box 0", 13, MUT) + txt(KB[0], 207, "carry", 13, MUT)))
sd.append(caption("Same i + j, same box.", t_lat, y=278))
figs["SameDiagonal"] = "\n".join(sd)

# ---------- Why it works: a box may hold more than nine ----------
c = 12
t_grow = T(c, "A box may grow")
t_fine = T(c, "that is fine for now")
t_keep = T(c, "keep the last digit")
t_pass = T(c, "and pass the rest")
t_200d = T(c, "With two hundred digits")
t_max = T(c, "sixteen thousand")
# the two right-hand boxes of the walk: box 4 gets 4 × 6 = 24, box 3 holds 38
assert CARRIES[0] == (4, 24, 4, 2) and CARRIES[1][1] == 40
bb = [g("fade", 0.2, tile(112, 60, "", P, w=92, h=80, stroke=MID) + txt(112, 46, "box 3", 13, MUT)),
      g("fade", 0.2, tile(248, 60, "", P, w=92, h=80, stroke=MID) + txt(248, 46, "box 4", 13, MUT))]
bb.append(swap(248, 112, ["0", "24", "4"], [0.3, t_grow + 0.8, t_keep + 0.5], fs=32, fills=[MUT, LW, LIME]))
bb.append(swap(112, 112, ["38", "40"], [0.3, t_pass + 1.1], fs=32, fills=[LW, LIME]))
bb.append(txt(180, 166, "more than 9 is fine, for now", 14, LW, cls="fade", d=t_fine))
bb.append(token(248, 100, 112, 100, "2", t_pass, r=16, fs=18, hide=t_pass + 1.05))
bb.append(g("fade", t_keep, txt(248, 190, "keep 4", 15, LIME)))
bb.append(g("fade", t_pass, txt(112, 190, "carry 2", 15, LIME)))
bb.append(g("up", t_200d, f'<rect x="16" y="208" width="328" height="56" rx="12" fill="{P}"/>' + txt(180, 232, "200 digits: products in one box", 14, LW)))
bb.append(g("fade", t_max, num(180, 254, "at most 81 × 200 = 16,200", 15, LIME)))
figs["BigBox"] = "\n".join(bb)

# ---------- The walk: drop the six products ----------
c = 13
t_need = T(c, "need five boxes")
ts = [T(c, "Two times five"), T(c, "Two times six"), T(c, "Three times five"), T(c, "Three times six"), T(c, "Four times five"), T(c, "Four times six")]
tk = [T(c, "into box one"), T(c, "box two", 0), T(c, "also box two"), T(c, "box three", 0), T(c, "box three again"), T(c, "box four")]
BOX = [52, 116, 180, 244, 308]
AX = [66, 114, 162]
BXX = [256, 304]
dp = []
for k, ch in enumerate(A):
    dp.append(g("fade", 0.2, tile(AX[k], 14, ch, w=42)))
for k, ch in enumerate(B):
    dp.append(g("fade", 0.2, tile(BXX[k], 14, ch, w=42)))
dp.append(txt(209, 43, "×", 26, LIME, cls="fade", d=0.2))
ends = ts[1:] + [None]
for (i, j, k, p, before, after), start, end in zip(DROPS, ts, ends):
    dp.append(window(start, end - 0.1 if end else None, ring(AX[i], 14, w=42) + ring(BXX[j], 14, w=42)))
dp.append(f'<rect class="fade" style="--d:.2s" x="30" y="74" width="300" height="48" rx="12" fill="{P}"/>')
dp.append(swap(180, 104, [f"{A[i]} × {B[j]} = {p}" for i, j, k, p, *_ in DROPS], ts, fs=20))
for k in range(5):
    dp.append(g("pop", t_need + 0.12 * k, tile(BOX[k], 182, "", P, w=54, h=54, stroke=MID)))
    dp.append(txt(BOX[k], 256, f"box {k}", 13, MUT, cls="fade", d=t_need + 0.12 * k))
    values, times, fills = ["0"], [t_need + 0.5], [MUT]
    for (i, j, kk, p, before, after), at in zip(DROPS, tk):
        if kk == k:
            values.append(str(after))
            times.append(at + 0.65)
            fills.append(LIME)
    dp.append(swap(BOX[k], 217, values, times, fs=22, fills=fills))
for (i, j, k, p, before, after), at in zip(DROPS, tk):
    dp.append(token(180, 104, BOX[k], 164, str(p), at, r=16, fs=16, hide=at + 0.95))
    if before:
        dp.append(window(at + 0.3, at + 1.5, num(BOX[k], 278, f"{before}+{p}", 14, LW)))
figs["DropProducts"] = "\n".join(dp)

# ---------- The walk: the carry sweep ----------
c = 14
t_start = T(c, "Start at the right")
t4 = T(c, "Box four holds")
t_keep4 = T(c, "keep four")
t_car2 = T(c, "carry two")
t3 = T(c, "Forty becomes")
t_car4 = T(c, "carry four")
t2 = T(c, "Thirty one becomes")
t_car3 = T(c, "carry three")
t1 = T(c, "Thirteen becomes")
t_car1 = T(c, "carry one")
t0 = T(c, "The first box")
t_read = T(c, "Read the boxes")
start_vals = [0, 10, 27, 38, 24]
keep_at = {4: t_keep4, 3: T(c, "zero carry four") + 0.2, 2: T(c, "one carry three") + 0.1, 1: T(c, "three carry one") + 0.1}
carry_at = {4: t_car2, 3: t_car4, 2: t_car3, 1: t_car1}
cs = [window(0.2, t_read - 0.1, txt(180, 26, "boxes after the drop", 14, MUT)), txt(180, 26, "one digit in each box", 14, LIME, cls="fade", d=t_read)]
for k in range(5):
    cs.append(g("fade", 0.2, tile(BOX[k], 100, "", P, w=54, h=58, stroke=MID)))
    cs.append(txt(BOX[k], 180, f"box {k}", 13, MUT, cls="fade", d=0.2))
values = [[str(v)] for v in start_vals]
times = [[0.3] for _ in start_vals]
fills = [[LW] for _ in start_vals]
running = list(start_vals)
for k, value, kept, carry in CARRIES:
    assert running[k] == value
    values[k].append(str(kept))
    times[k].append(keep_at[k])
    fills[k].append(LIME)
    running[k - 1] += carry
    values[k - 1].append(str(running[k - 1]))
    times[k - 1].append(carry_at[k] + 0.6)
    fills[k - 1].append(LW)
values[0].append(str(FINAL[0]))
times[0].append(t0 + 0.6)
fills[0].append(LIME)
for k in range(5):
    cs.append(swap(BOX[k], 137, values[k], times[k], fs=24, fills=fills[k]))
starts = [t4, t3, t2, t1, t0]
for n_, k in enumerate([4, 3, 2, 1, 0]):
    end = starts[n_ + 1] - 0.1 if n_ < 4 else t_read - 0.1
    cs.append(window(starts[n_], end, ring(BOX[k], 100, w=54, h=58)))
for k, value, kept, carry in CARRIES:
    at = carry_at[k]
    path = f'M{BOX[k]} 96 Q{(BOX[k] + BOX[k - 1]) / 2:g} 40 {BOX[k - 1]} 92'
    cs.append(window(at, at + 1.6, f'<path class="draw" style="--d:{at:.2f}s" pathLength="1" d="{path}" stroke="{LIME}" stroke-width="2.5" stroke-dasharray="1" fill="none"/>'))
    cs.append(token(BOX[k], 90, BOX[k - 1], 74, f"+{carry}", at, r=15, fs=14, hide=at + 1.1))
forms = [f"{value}: keep {kept}, carry {carry}" for k, value, kept, carry in CARRIES]
cs.append(f'<rect class="fade" style="--d:.2s" x="30" y="200" width="300" height="42" rx="12" fill="{P}"/>')
cs.append(swap(180, 227, ["sweep from the right"] + forms + ["box 0: 0 + 1 = 1"], [t_start, t4 + 0.3, t3, t2, t1, t0], fs=17))
cs.append(g("pop", t_read + 0.5, f'<rect x="100" y="254" width="160" height="38" rx="10" fill="{LIME}"/>' + num(180, 280, f'"{ANSWER}"', 21, G)))
figs["CarrySweep"] = "\n".join(cs)


# ---------- The code ----------
def source_lines(fn_name):
    src = open(os.path.join(HERE, "solution.py")).read().split("\n")
    start = src.index(next(l for l in src if l.startswith(f"def {fn_name}(")))
    out = [src[start]]
    for l in src[start + 1:]:
        if l.strip() == "" or not l.startswith(" "):
            break
        out.append(l)
    return out


KW = r"(\b(?:def|for|in|if|or|return)\b)"


def code_window(lines, y0=8, fs=12.5, lh=21, hl=(), hl_d=None):
    h = len(lines) * lh + 36
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 15}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 15}" r="4" fill="{LIME}"/>']
    for rows, d, end in hl:
        r = f'<rect x="13" y="{y0 + 44 + rows[0] * lh - 15}" width="334" height="{len(rows) * lh - 1}" rx="4" fill="{MID}"/>'
        out.append(window(d, end, r))
    for i, line in enumerate(lines):
        ind = (len(line) - len(line.lstrip(" "))) // 4
        spans = "".join(f'<tspan fill="{LIME if re.fullmatch(KW, t) else LW}">{esc(t)}</tspan>' for t in re.split(KW, line.strip()) if t)
        out.append(f'<text class="fade code" style="--d:{0.2 + 0.08 * i:.2f}s" x="{20 + 16 * ind}" y="{y0 + 44 + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


c = 15
h1 = T(c, "If either number")
h2 = T(c, "Make a list")
h3 = T(c, "Two loops add")
h4 = T(c, "Then walk")
h5 = T(c, "Join the boxes")
code = source_lines("multiply")
assert len(code) == 11
figs["Code"] = code_window(code, y0=8, lh=23,
                           hl=[((1, 2), h1, h2 - 0.1), ((3,), h2, h3 - 0.1), ((4, 5, 6), h3, h4 - 0.1), ((7, 8, 9), h4, h5 - 0.1), ((10,), h5, None)])

# ---------- The cost ----------
c = 16
t_both = T(c, "Both ways multiply")
t_skip = T(c, "But the boxes skip")
t_40 = T(c, "about forty thousand")
t_100 = T(c, "instead of one hundred thousand")
t_one = T(c, "And one list")
W = 328.0
mul_w = W * 40000 / ROWS_STEPS
add_w = W * (ROWS_STEPS - 40000) / ROWS_STEPS
car_w = max(3.0, W * (BOX_STEPS - 40000) / ROWS_STEPS)
co = [txt(180, 26, "digit steps, 200 × 200 digits", 15, LW, cls="fade", d=0.2)]
co.append(txt(16, 62, "row by row", 14, MUT, anchor="start", cls="fade", d=0.3))
co.append(f'<rect class="grow" style="--d:{t_both:.2f}s" x="16" y="72" width="{mul_w:.1f}" height="28" rx="4" fill="{LW}"/>')
co.append(f'<rect class="grow" style="--d:{t_both + 1.0:.2f}s" x="{16 + mul_w + 2:.1f}" y="72" width="{add_w - 2:.1f}" height="28" rx="4" fill="{CORAL}"/>')
co.append(txt(16 + mul_w / 2, 91, "multiply", 13, G, cls="fade", d=t_both + 0.6))
co.append(txt(16 + mul_w + add_w / 2, 91, "add the rows", 13, INK, cls="fade", d=t_both + 1.6))
co.append(num(344, 122, f"{ROWS_STEPS:,}", 16, CORAL, anchor="end", cls="fade", d=t_100))
co.append(txt(16, 150, "boxes", 14, MUT, anchor="start", cls="fade", d=t_skip))
co.append(f'<rect class="grow" style="--d:{t_skip + 0.2:.2f}s" x="16" y="160" width="{mul_w:.1f}" height="28" rx="4" fill="{LW}"/>')
co.append(f'<rect class="fade" style="--d:{t_skip + 1.2:.2f}s" x="{16 + mul_w + 2:.1f}" y="160" width="{car_w:.1f}" height="28" rx="1.5" fill="{LIME}"/>')
co.append(txt(16 + mul_w / 2, 179, "multiply", 13, G, cls="fade", d=t_skip + 0.6))
co.append(txt(16 + mul_w + 12, 179, "+ 399 carries", 13, LIME, anchor="start", cls="fade", d=t_skip + 1.2))
co.append(num(16, 212, f"{BOX_STEPS:,}", 16, LIME, anchor="start", cls="fade", d=t_40))
co.append(g("up", t_one, f'<rect x="16" y="228" width="328" height="36" rx="10" fill="{P}"/>' + txt(180, 251, "400 temporary strings → 1 list", 15, LW)))
co.append(caption("Bars drawn to scale.", t_one + 0.8, y=288, color=MUT, fs=13))
figs["Cost"] = "\n".join(co)

# ---------- Watch out: zeros at the front ----------
c = 17
assert trace_carry("12", "3")[1] == [0, 3, 6] and trace_carry("0", "456")[1] == [0, 0, 0, 0]
z1 = T(c, "Twelve times three")
z2 = T(c, "Joined as they are")
z3 = T(c, "so strip it")
z4 = T(c, "But zero times")
z5 = T(c, "Stripping them all")
z6 = T(c, "That is why")
fz = [txt(16, 28, "12 × 3", 15, LW, anchor="start", cls="fade", d=z1, code=True)]
for k, ch in enumerate("036"):
    fill, ink = (CORAL, INK) if k == 0 else (LW, G)
    el = tile(48 + 46 * k, 42, ch, fill, ink)
    fz.append(g("pop", z1 + 0.6 + 0.25 * k, g("gone", z3, el) if k == 0 else el))
fz.append(txt(186, 70, "→", 22, MUT, cls="fade", d=z2))
fz.append(window(z2, z3, num(270, 71, '"036"', 22, CORAL)))
fz.append(g("pop", z3 + 0.15, num(270, 71, '"36"', 22, LIME)))
fz.append(f'<path class="fade" style="--d:{z4:.2f}s" d="M16 108 H344" stroke="{MID}" stroke-width="3" stroke-linecap="round" fill="none"/>')
fz.append(txt(16, 138, "0 × 456", 15, LW, anchor="start", cls="fade", d=z4, code=True))
for k in range(4):
    el = tile(48 + 46 * k, 152, "0", CORAL, INK)
    fz.append(g("pop", z4 + 0.5 + 0.2 * k, g("gone", z5, el)))
fz.append(txt(240, 180, "→", 22, MUT, cls="fade", d=z5))
fz.append(g("pop", z5 + 0.3, num(296, 181, '""', 22, CORAL)))
fz.append(txt(296, 212, "empty!", 14, CORAL, cls="fade", d=z5 + 0.6))
fz.append(g("up", z6, f'<rect x="16" y="228" width="328" height="42" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + num(180, 255, 'zero input → return "0"', 15, LIME)))
figs["FrontZeros"] = "\n".join(fz)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
