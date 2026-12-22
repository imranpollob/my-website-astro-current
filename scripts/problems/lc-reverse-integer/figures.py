"""Generate the lc-reverse-integer short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-reverse-integer/figures.py src/components/shorts/figures/lc-reverse-integer
Walk timings come from the narration's word timings (public/shorts/lc-reverse-integer/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import LIMIT, reverse_integer, reverse_integer_text, trace, wrap32  # noqa: E402

OUT = sys.argv[1]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

SMALL = -4070
BIG = 1563847412
assert reverse_integer(SMALL) == -704 and reverse_integer(BIG) == 0
BIG_REV = int(str(BIG)[::-1])
assert BIG_REV == 2147483651 > LIMIT and BIG < LIMIT
WORST = int(str(1999999999)[::-1])
assert WORST == 9999999991

# ---------- narration timings ----------
MAN_PATH = os.path.join(ROOT, "public", "shorts", "lc-reverse-integer", "audio", "manifest.json")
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


def num(v):
    """A number with thousands separators and a real minus sign."""
    return f"{v:,}".replace("-", "−")


def timed(el, cls, d):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{el}</g>'


def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None, rx=6):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    mark = ""
    if str(v) != "":
        mark = (f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" '
                f'font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text>')
    return f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>{mark}</g>'


def row(y, vals, state="on", w=40, gap=5, h=40, fs=20, x0=None):
    x0 = (360 - (len(vals) * w + (len(vals) - 1) * gap)) / 2 if x0 is None else x0
    return "\n".join(cell(x0 + i * (w + gap), y, w, h, v, state, fs) for i, v in enumerate(vals))


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", bold=False, cls="", d=None, code=False):
    c = " ".join(k for k in (cls, "code" if code else "") if k)
    a = f' class="{c}"' if c else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    w = ' font-weight="600"' if bold else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def caption(text, d, y=276, color=LIME):
    return txt(180, y, text, 15, color, bold=True, cls="fade", d=d)


def panel(y, h, d, stroke=None, x=8, w=344, cls="up"):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect class="{cls}" style="--d:{d:.2f}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{P}"{s}/>'


def swap_text(x, y, values, times, fs=26, fills=None, fill=LW, code=True, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        f = fills[k] if fills else fill
        el = txt(x, y, v, fs, f, anchor, True, "fade", t, code)
        if k < len(values) - 1:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def arrow_v(x, y1, y2, d, color=LIME, w=3):
    head = "m-7 -8 l7 8 l7 -8" if y2 > y1 else "m-7 8 l7 -8 l7 8"
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x:g} {y1} V{y2} {head}" fill="none" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def fly(el, t, dx, dy):
    """Hidden until t, then moves from an offset (dx, dy) into its place."""
    return f'<g class="fade" style="--d:{t:.2f}s"><g class="move" style="--d:{t + 0.05:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{el}</g></g>'


figs = {}

# ====================================================================
# Cover: one that works, one that does not. No technique named.
# ====================================================================
CWc, GPc = 44, 6
xs = (360 - (5 * CWc + 4 * GPc)) / 2
cv = [txt(180, 24, "read the digits backwards", 15, LW, bold=True, cls="fade", d=0.1)]
cv.append(timed(row(36, ["−", "4", "0", "7", "0"], "on", CWc, GPc, 44, 22), "up", 0.2))
cv.append(arrow_v(180, 90, 114, 0.7, MUT))
x2 = xs + 0.5 * (CWc + GPc)
cv.append(timed(row(124, ["−", "7", "0", "4"], "hit", CWc, GPc, 44, 22, x0=x2), "up", 0.9))
cv.append(panel(192, 90, 1.5, CORAL))
cv.append(txt(180, 220, num(BIG) + " backwards", 14, LW, cls="fade", d=1.7, code=True))
cv.append(txt(180, 246, "does not fit in 32 bits", 14, MUT, cls="fade", d=2.0))
cv.append(txt(180, 272, "answer: 0", 19, CORAL, bold=True, cls="pop", d=2.3))
figs["Cover"] = "\n".join(cv)

# ====================================================================
# The problem: digits fly to mirror places, the front zero drops away
# ====================================================================
T1 = "Read the digits backwards. Keep the sign."
t_take = at(T1, "Take", default=2.5)
t_sign = at(T1, "The minus sign", default=6.0)
t_min = at(T1, "Minus four thousand", default=8.5)
t_bec = at(T1, "becomes", default=11.0)
t_zero = at(T1, "The zero", default=13.5)
W4, G4 = 48, 6
X4 = (360 - (5 * W4 + 4 * G4)) / 2
STEP4 = W4 + G4
IN_Y, OUT_Y = 52, 168
digits = "4070"
pr = [txt(180, 30, "x = −4070", 16, LW, bold=True, cls="fade", d=0.1, code=True),
      cell(X4, IN_Y, W4, 52, "−", "off", 24, cls="up", d=t_take),
      timed(row(IN_Y, list(digits), "on", W4, G4, 52, 24, x0=X4 + STEP4), "up", t_take),
      f'<rect class="pop" style="--d:{t_sign:.2f}s" x="{X4 - 4:g}" y="{IN_Y - 4}" width="{W4 + 8}" height="60" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>',
      fly(cell(X4, OUT_Y, W4, 52, "−", "off", 24), t_sign + 0.3, 0, IN_Y - OUT_Y),
      arrow_v(180, IN_Y + 66, OUT_Y - 12, t_bec - 0.2, MUT),
      txt(196, IN_Y + 92, "opposite order", 13, MUT, anchor="start", cls="fade", d=t_bec)]
for j in range(4):  # output place j takes input digit 3 - j
    src = 3 - j
    v = digits[src]
    lead = j == 0
    el = fly(cell(X4 + (j + 1) * STEP4, OUT_Y, W4, 52, v, "on", 24), t_bec + 0.15 * j, (src - j) * STEP4, IN_Y - OUT_Y)
    if lead:
        el = f'<g class="out" style="--d:{t_zero + 0.7:.2f}s">{el}</g>'
    pr.append(el)
lx = X4 + STEP4
pr.append(f'<rect class="pop" style="--d:{t_zero:.2f}s" x="{lx:g}" y="{OUT_Y}" width="{W4}" height="52" rx="6" fill="none" stroke="{CORAL}" stroke-width="3" stroke-dasharray="6 5"/>')
pr.append(txt(lx + W4 / 2, OUT_Y + 72, "a zero in front drops off", 13, CORAL, cls="fade", d=t_zero + 0.3, anchor="middle"))
pr.append(f'<text class="pop code" style="--d:{t_zero + 1.3:.2f}s" x="180" y="276" text-anchor="middle" font-size="26" font-weight="600" fill="{LIME}">−704</text>')
figs["TheProblem"] = "\n".join(pr)

# ====================================================================
# It does not fit: the reverse lands just past the top
# ====================================================================
T2 = "If it does not fit, answer zero."
t_top = at(T2, "Its top value", default=5.0)
t_in = at(T2, "This input fits", default=9.0)
t_back = at(T2, "Read backwards", default=11.0)
t_past = at(T2, "past the top", default=13.0)
t_ans = at(T2, "answer is zero", default=14.5)
AXL, AXR, AY = 24, 304, 122
mid = (AXL + AXR) / 2


def axis_x(v):
    return mid + (AXR - AXL) / 2 * v / LIMIT


df = [txt(180, 26, "the 32 bit range", 15, LW, bold=True, cls="fade", d=0.1),
      f'<g class="up" style="--d:.3s"><rect x="{AXL}" y="{AY - 9}" width="{AXR - AXL}" height="18" rx="5" fill="{MID}"/>'
      f'<rect x="{AXL}" y="{AY - 16}" width="4" height="32" fill="{LW}"/><rect x="{AXR - 4}" y="{AY - 16}" width="4" height="32" fill="{LW}"/></g>',
      txt(AXL, AY + 38, num(-LIMIT - 1), 12, MUT, anchor="start", cls="fade", d=0.5, code=True),
      txt(AXR, AY + 38, num(LIMIT), 12, LW, anchor="end", cls="fade", d=t_top, code=True, bold=True),
      txt(AXR, AY + 56, "the top", 12, MUT, anchor="end", cls="fade", d=t_top),
      f'<circle class="pop" style="--d:{t_in:.2f}s" cx="{axis_x(BIG):g}" cy="{AY}" r="9" fill="{LIME}"/>',
      txt(200, AY - 44, "x = " + num(BIG), 13, LIME, cls="fade", d=t_in, code=True, bold=True),
      txt(axis_x(BIG), AY - 26, "fits ✓", 13, LIME, cls="fade", d=t_in + 0.3),
      f'<g class="fade" style="--d:{t_back:.2f}s"><g class="move" style="--d:{t_back + 0.05:.2f}s;--dx:{axis_x(BIG) - 328:g}px">'
      f'<circle cx="328" cy="{AY}" r="9" fill="{CORAL}"/></g></g>',
      txt(348, 62, "just past", 13, CORAL, anchor="end", cls="fade", d=t_past, bold=True),
      arrow_v(328, 70, AY - 16, t_past, CORAL)]
df.append(panel(196, 50, t_back, CORAL))
df.append(txt(180, 227, "backwards: " + num(BIG_REV), 15, CORAL, cls="fade", d=t_back + 0.2, code=True, bold=True))
df.append(f'<text class="pop h" style="--d:{t_ans:.2f}s" x="180" y="282" text-anchor="middle" font-size="22" fill="{LIME}">answer: 0</text>')
figs["DoesNotFit"] = "\n".join(df)

# ====================================================================
# The rules
# ====================================================================
T3 = "At most ten digits, and no bigger box."
rules = [("x fits in 32 bits", "so at most 10 digits", at(T3, "The input", default=3.0)),
         ("10 digits at most", "speed is not a worry", at(T3, "Speed", default=7.0)),
         ("assume no 64 bit integers", "never store a value past the limit", at(T3, "cannot store", default=11.0))]
ru = []
for k, (a, b, d) in enumerate(rules):
    y = 14 + k * 82
    ru.append(f'<g class="up" style="--d:{d:.2f}s"><rect x="8" y="{y}" width="344" height="70" rx="10" fill="{P}"/>'
              f'<text x="24" y="{y + 29}" font-size="16" font-weight="600" fill="{LW}">{esc(a)}</text>'
              f'<text x="24" y="{y + 53}" font-size="14" fill="{LIME}">→ {esc(b)}</text></g>')
ru.append(caption("Not even for a moment.", at(T3, "not even", default=17.0), y=278, color=CORAL))
figs["TheRules"] = "\n".join(ru)

# ====================================================================
# Think first: which inputs can be too big? Bars to scale.
# ====================================================================
T4 = "Which inputs can ever be too big?"
t_ten = at(T4, "The top value", default=2.5)
t_nev = at(T4, "Reading backwards", default=5.0)
t_nine = at(T4, "nine digits", default=8.5)
t_could = at(T4, "Could", default=11.0)
BW = 320
FULL = 9999999999
wi = [txt(16, 26, "biggest values, to scale", 14, LW, anchor="start", bold=True, cls="fade", d=0.1)]
bars = [("the top value: 10 digits", num(LIMIT), LIMIT, LW, t_ten, 48),
        ("largest 10 digit number", num(FULL), FULL, CORAL, t_nev, 114),
        ("largest 9 digit number", num(999999999), 999999999, LIME, t_nine, 180)]
for name, val, v, col, t, y in bars:
    wi.append(txt(16, y, name, 13, MUT, anchor="start", cls="fade", d=t))
    wi.append(txt(344, y, val, 13, col, anchor="end", cls="fade", d=t + 0.2, code=True, bold=True))
    wi.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 8}" width="{BW * v / FULL:.1f}" height="22" rx="4" fill="{col}"/>')
lx = 16 + BW * LIMIT / FULL
for y0, t in ((53, t_ten), (119, t_nev), (185, t_nine)):  # the top value, marked on every bar
    wi.append(f'<rect class="fade" style="--d:{t + 0.6:.2f}s" x="{lx - 1.5:.1f}" y="{y0}" width="3" height="32" fill="{LW}"/>')
wi.append(f'<text class="pop h" style="--d:{t_could:.2f}s" x="180" y="208" text-anchor="middle" font-size="26" fill="{LIME}">?</text>')
wi.append(txt(180, 252, "reversing never adds a digit", 14, LW, cls="fade", d=t_nev))
wi.append(caption("Can 9 digits ever pass the top?", t_could + 0.3, y=280))
figs["WhichInputs"] = "\n".join(wi)

# ====================================================================
# The obvious way: text, flip, number, sign back
# ====================================================================
T5 = "Turn it into text, then flip it."
t_drop = at(T5, "Drop the sign", default=2.5)
t_rev = at(T5, "Reverse the text", default=5.5)
t_read = at(T5, "Read it back", default=8.0)
t_sgn = at(T5, "Then put", default=10.5)
A1, A2 = 62, 144
STEPt = 48
xt = (360 - (4 * 42 + 3 * 6)) / 2
tw = [txt(180, 26, "x = −4070", 16, LW, bold=True, cls="fade", d=0.1, code=True),
      txt(16, A1 + 25, "text", 13, MUT, anchor="start", cls="fade", d=t_drop),
      timed(row(A1, list("4070"), "on", 42, 6, 40, 20), "up", t_drop),
      txt(344, A1 + 25, "no sign", 13, MUT, anchor="end", cls="fade", d=t_drop + 0.3),
      txt(16, A2 + 25, "flipped", 13, MUT, anchor="start", cls="fade", d=t_rev),
      arrow_v(180, A1 + 48, A2 - 10, t_rev - 0.1, MUT, 2.5)]
for j in range(4):
    src = 3 - j
    tw.append(fly(cell(xt + j * STEPt, A2, 42, 40, "4070"[src], "on", 20), t_rev + 0.15 * j, (src - j) * STEPt, A1 - A2))
tw.append(txt(180, 214, "as a number: 704", 17, LW, cls="up", d=t_read, code=True, bold=True))
tw.append(txt(180, 246, "sign back:", 13, MUT, cls="fade", d=t_sgn))
tw.append(f'<text class="pop code" style="--d:{t_sgn + 0.5:.2f}s" x="180" y="280" text-anchor="middle" font-size="28" font-weight="600" fill="{LIME}">−704</text>')
figs["TextWay"] = "\n".join(tw)

# ====================================================================
# The obvious way: range check at the end, two cases
# ====================================================================
T6 = "Then check the range at the end."
t_cmp = at(T6, "Compare", default=2.0)
t_in6 = at(T6, "Inside", default=5.0)
t_out6 = at(T6, "Outside", default=6.5)
t_704 = at(T6, "For minus", default=8.5)
t_big6 = at(T6, "For our ten", default=12.0)
t_past6 = at(T6, "just past", default=14.0)
ec = [panel(10, 62, t_cmp),
      txt(180, 34, "finished number inside the range?", 14, LW, cls="fade", d=t_cmp + 0.1, bold=True),
      txt(96, 58, "yes: return it", 13, LIME, cls="fade", d=t_in6),
      txt(264, 58, "no: return 0", 13, CORAL, cls="fade", d=t_out6),
      panel(84, 58, t_704, LIME),
      txt(24, 120, "−704", 22, LW, anchor="start", cls="fade", d=t_704 + 0.1, code=True, bold=True),
      txt(336, 119, "inside ✓", 16, LIME, anchor="end", cls="pop", d=t_704 + 1.4, bold=True),
      panel(154, 130, t_big6, CORAL)]
# digits lined up: the top against the finished number
top_s, rev_s = str(LIMIT), str(BIG_REV)
for i, (a, b) in enumerate(zip(top_s, rev_s)):
    x = 96 + i * 24
    ec.append(txt(x, 184, a, 18, MUT, cls="fade", d=t_big6 + 0.2, code=True))
    st = CORAL if i == 8 else LW
    ec.append(txt(x, 216, b, 18, st, cls="fade", d=t_big6 + 0.6, code=True, bold=True))
assert top_s[:8] == rev_s[:8] and rev_s[8] > top_s[8]
ec.append(txt(20, 184, "top", 13, MUT, anchor="start", cls="fade", d=t_big6 + 0.2))
ec.append(txt(20, 216, "built", 13, LW, anchor="start", cls="fade", d=t_big6 + 0.6))
ec.append(f'<rect class="pop" style="--d:{t_past6:.2f}s" x="{96 + 8 * 24 - 11}" y="166" width="22" height="58" rx="5" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
ec.append(txt(180, 250, "5 is bigger than 4: past the top", 13, MUT, cls="fade", d=t_past6 + 0.3))
ec.append(txt(180, 274, "return 0", 18, CORAL, cls="pop", d=t_past6 + 1.0, bold=True))
figs["EndCheck"] = "\n".join(ec)

# ====================================================================
# Cost of the text way: build first, check second, and the size of it
# ====================================================================
T7 = "It builds the very number it must not."
t_time = at(T7, "Time is fine", default=2.5)
t_first = at(T7, "made first", default=8.0)
t_second = at(T7, "checked second", default=9.5)
t_worst = at(T7, "worst case", default=11.0)
t_box = at(T7, "cannot hold", default=15.0)
tc = [txt(180, 26, "time: at most 10 digits, fine", 14, MUT, cls="fade", d=t_time),
      panel(44, 56, t_first, CORAL, x=8, w=160),
      txt(88, 68, "1. build it all", 14, LW, cls="fade", d=t_first + 0.1, bold=True),
      txt(88, 89, "too big or not", 12, MUT, cls="fade", d=t_first + 0.3),
      panel(44, 56, t_second, None, x=192, w=160),
      txt(272, 68, "2. then check", 14, LW, cls="fade", d=t_second + 0.1, bold=True),
      txt(272, 89, "too late", 12, CORAL, cls="fade", d=t_second + 0.4)]
tc.append(txt(16, 134, "the top value", 13, MUT, anchor="start", cls="fade", d=t_worst))
tc.append(txt(344, 134, num(LIMIT), 13, LW, anchor="end", cls="fade", d=t_worst, code=True, bold=True))
tc.append(f'<rect class="grow" style="--d:{t_worst + 0.1:.2f}s" x="16" y="142" width="{320 * LIMIT / WORST:.1f}" height="26" rx="4" fill="{LW}"/>')
tc.append(txt(16, 196, "worst text way", 13, MUT, anchor="start", cls="fade", d=t_worst + 0.8))
tc.append(txt(344, 196, num(WORST), 13, CORAL, anchor="end", cls="fade", d=t_worst + 0.8, code=True, bold=True))
tc.append(f'<rect class="grow" style="--d:{t_worst + 0.9:.2f}s" x="16" y="204" width="320" height="26" rx="4" fill="{CORAL}"/>')
tc.append(txt(180, 258, "bars drawn to scale", 12, MUT, cls="fade", d=t_worst + 1.2))
tc.append(caption("A 32 bit box cannot hold it.", t_box, y=284, color=CORAL))
figs["TextCost"] = "\n".join(tc)

# ====================================================================
# The key idea: one digit across, through a question
# ====================================================================
T8 = "Move one digit at a time. Ask first."
t_name = at(T8, "digit by digit", default=3.0)
t_takeoff = at(T8, "Take the last digit", default=5.0)
t_push = at(T8, "push it", default=7.5)
t_ask = at(T8, "before each push", default=9.5)
t_stop = at(T8, "If it would not", default=13.0)
ky = [txt(180, 24, "digit by digit", 16, LIME, bold=True, cls="pop", d=t_name),
      txt(20, 70, "x", 15, LW, anchor="start", bold=True, cls="fade", d=0.2),
      timed(row(44, ["4", "0", "7"], "on", 40, 6, 40, 20, x0=190 - 3 * 46), "fade", 0.3)]
ky.append(f'<rect class="pop" style="--d:{t_takeoff:.2f}s" x="{190 - 46 - 4}" y="40" width="48" height="48" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>')
ky.append(txt(206, 70, "last digit", 14, LIME, anchor="start", cls="fade", d=t_takeoff + 0.2))
ky.append(arrow_v(158, 94, 118, t_push - 0.3, MUT))
ky.append(f'<g class="up" style="--d:{t_ask:.2f}s"><rect x="88" y="126" width="140" height="46" rx="23" fill="{P}" stroke="{LIME}" stroke-width="3"/>'
          f'<text x="158" y="155" text-anchor="middle" font-size="16" font-weight="600" fill="{LW}">will it fit?</text></g>')
ky.append(arrow_v(158, 178, 202, t_ask + 0.4, LIME))
ky.append(txt(170, 196, "yes", 13, LIME, anchor="start", cls="fade", d=t_ask + 0.5))
ky.append(txt(20, 232, "result", 14, LW, anchor="start", bold=True, cls="fade", d=0.4))
ky.append(f'<g class="fade" style="--d:.4s"><rect x="90" y="208" width="148" height="40" rx="8" fill="{P}"/></g>')
ky.append(fly(cell(144, 208, 40, 40, "7", "hit", 20), t_ask + 0.8, 0, 44 - 208))
ky.append(f'<g class="up" style="--d:{t_stop:.2f}s"><rect x="266" y="126" width="86" height="46" rx="10" fill="{CORAL}"/>'
          f'<text x="309" y="155" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">stop: 0</text></g>')
ky.append(txt(247, 142, "no", 13, CORAL, cls="fade", d=t_stop))
ky.append(f'<path class="draw" style="--d:{t_stop:.2f}s" pathLength="1" d="M232 149 H262" stroke="{CORAL}" stroke-width="3" fill="none"/>')
ky.append(caption("Ask before the push, not after.", t_stop + 0.8, y=282))
figs["KeyIdea"] = "\n".join(ky)

# ====================================================================
# Tools: last digit, drop it, push
# ====================================================================
T9 = "Divide by ten to move a digit."
t_rem = at(T9, "The remainder", default=2.0)
t_div = at(T9, "Whole division", default=5.5)
t_mul = at(T9, "To push", default=8.5)
t_add = at(T9, "add the digit", default=11.0)
dt = []
tools = [(10, "x % 10", "the last digit", "407", "7", t_rem),
         (100, "x // 10", "drop the last digit", "407", "40", t_div),
         (190, "r * 10 + d", "push digit d onto r", "r = 5, d = 7", "57", t_mul)]
for k, (y, code, desc, before, after, t) in enumerate(tools):
    dt.append(f'<g class="up" style="--d:{t:.2f}s"><rect x="8" y="{y}" width="344" height="78" rx="10" fill="{P}"/>'
              f'<text class="code" x="20" y="{y + 32}" font-size="16" font-weight="600" fill="{LIME}">{esc(code)}</text>'
              f'<text x="20" y="{y + 56}" font-size="13" fill="{MUT}">{esc(desc)}</text></g>')
    dt.append(txt(236 if k < 2 else 240, y + 46, before, 18 if k < 2 else 13, LW, anchor="end", cls="fade", d=t + 0.3, code=True))
    dt.append(f'<path class="draw" style="--d:{t + 0.8:.2f}s" pathLength="1" d="M248 {y + 40} H276 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    dt.append(cell(286, y + 18, 56, 44, after, "hit", 22, cls="pop", d=(t_add if k == 2 else t + 1.2)))
figs["DigitTools"] = "\n".join(dt)

# ====================================================================
# The sign: Python's remainder, work on the positive number, one exception
# ====================================================================
T10 = "Set the minus sign aside first."
t_py = at(T10, "In Python", default=2.5)
t_rem10 = at(T10, "last digit", default=6.0)
t_keep = at(T10, "So remember", default=7.5)
t_one = at(T10, "One input", default=12.0)
t_far = at(T10, "Its reverse", default=15.0)
sg = [panel(10, 80, t_py, CORAL),
      txt(20, 38, "Python, on a negative number", 13, MUT, anchor="start", cls="fade", d=t_py + 0.1),
      txt(20, 70, "−407 % 10", 18, LW, anchor="start", cls="fade", d=t_py + 0.3, code=True),
      txt(340, 70, "gives 3, not 7 ✗", 16, CORAL, anchor="end", cls="pop", d=t_rem10, bold=True),
      panel(102, 80, t_keep, LIME),
      txt(20, 130, "keep sign = −1, work on 407", 13, MUT, anchor="start", cls="fade", d=t_keep + 0.1),
      txt(20, 162, "407 % 10", 18, LW, anchor="start", cls="fade", d=t_keep + 0.5, code=True),
      txt(340, 162, "gives 7 ✓", 16, LIME, anchor="end", cls="pop", d=t_keep + 1.2, bold=True),
      panel(194, 90, t_one),
      txt(180, 220, "x = " + num(-LIMIT - 1), 16, LW, cls="fade", d=t_one + 0.2, code=True, bold=True),
      txt(180, 244, "its positive " + num(LIMIT + 1) + " does not fit", 12, MUT, cls="fade", d=t_one + 1.4),
      txt(180, 270, "reverse is far too big: return 0", 14, CORAL, cls="pop", d=t_far + 0.3, bold=True)]
assert int(str(LIMIT + 1)[::-1]) > 3 * LIMIT
figs["SignAside"] = "\n".join(sg)

# ====================================================================
# Why it works: turn the question around
# ====================================================================
T11 = "Do not multiply. Divide the limit."
t_wants = at(T11, "The push wants", default=2.5)
t_may = at(T11, "may already", default=5.0)
t_turn = at(T11, "turn the question", default=7.0)
t_take11 = at(T11, "Take the digit", default=9.0)
t_big11 = at(T11, "If the result", default=12.0)
dl = [panel(10, 80, t_wants, CORAL),
      txt(180, 36, "we want to know", 12, MUT, cls="fade", d=t_wants + 0.1),
      txt(180, 66, "result * 10 + digit > LIMIT", 15, LW, cls="fade", d=t_wants + 0.3, code=True, bold=True),
      txt(180, 84, "the left side may not fit", 12, CORAL, cls="fade", d=t_may),
      arrow_v(180, 96, 116, t_turn, LIME),
      txt(192, 112, "same question", 13, LIME, anchor="start", cls="fade", d=t_turn),
      panel(122, 56, t_take11, LIME),
      txt(180, 156, "result > (LIMIT - digit) // 10", 15, LIME, cls="fade", d=t_take11 + 0.3, code=True, bold=True),
      panel(188, 62, t_big11),
      txt(24, 213, "digit 0 to 7", 13, MUT, anchor="start", cls="fade", d=t_big11 + 0.1),
      txt(336, 213, "at most " + num(214748364), 14, LW, anchor="end", cls="fade", d=t_big11 + 0.3, code=True),
      txt(24, 239, "digit 8 or 9", 13, MUT, anchor="start", cls="fade", d=t_big11 + 0.1),
      txt(336, 239, "at most " + num(214748363), 14, LW, anchor="end", cls="fade", d=t_big11 + 0.5, code=True),
      caption("Nothing here ever leaves the range.", t_big11 + 1.6, y=280)]
figs["DivideLimit"] = "\n".join(dl)

# ====================================================================
# Walk: x = -4070, driven by solution.trace
# ====================================================================
T12 = "Minus four thousand and seventy."
TR = trace(SMALL)
assert [r[5] for r in TR] == [0, 7, 70, 704]
t12_set = at(T12, "Set the sign", default=2.0)
tk = [at(T12, f"Turn {w}", default=4.5 + 2.6 * i) for i, w in enumerate(["one", "two", "three", "four"])]
t12_back = at(T12, "Put the sign back", default=15.5)
land = [t + 0.9 for t in tk]
XW, XG = 44, 6
x0w = (360 - (4 * XW + 3 * XG)) / 2
ws = [txt(16, 24, "sign: −", 14, LIME, anchor="start", bold=True, cls="pop", d=t12_set + 0.4),
      txt(344, 24, "x = −4070", 14, MUT, anchor="end", cls="fade", d=0.1, code=True),
      txt(16, 63, "digits", 13, MUT, anchor="start", cls="fade", d=0.1)]
src_digits = "4070"
for i, ch in enumerate(src_digits):
    x = x0w + i * (XW + XG)
    turn = 3 - i  # the right end goes first
    ws.append(cell(x, 36, XW, 40, "", "off", 20, cls="fade", d=0.1))
    ws.append(f'<g class="out" style="--d:{tk[turn] + 0.25:.2f}s">{cell(x, 36, XW, 40, ch, "on", 20, cls="fade", d=0.2)}</g>')
# check line
ws.append(panel(92, 52, 0.3, x=8, cls="fade"))
checks = ["room?"] + [f"{num(TR[k][2])} ≤ {num(TR[k][3])} ✓" for k in range(4)]
ws.append(swap_text(180, 124, checks, [0.4] + [t + 0.1 for t in tk], fs=15, fills=[MUT] + [LIME] * 4))
# result panel
ws.append(panel(158, 92, 0.3, x=8, cls="fade"))
ws.append(txt(24, 182, "result", 13, MUT, anchor="start", cls="fade", d=0.3))
ws.append(swap_text(180, 208, ["0", "0", "7", "70", "704", "−704"], [0.3] + land + [t12_back + 0.5], fs=34,
                    fills=[LW] * 5 + [LIME]))
sums = [f"{TR[k][2]} × 10 + {TR[k][0]} = {TR[k][5]}" for k in range(4)]
ws.append(swap_text(180, 238, sums, land, fs=14, fill=MUT))
# digits flying down into the result
for k in range(4):
    i = 3 - k
    x = x0w + i * (XW + XG)
    el = fly(cell(x, 158, XW, 40, str(TR[k][0]), "hit", 20), tk[k] + 0.25, 0, 36 - 158)
    el = f'<g class="fade" style="--d:{tk[k]:.2f}s"><g class="out" style="--d:{land[k]:.2f}s">{el}</g></g>'
    ws.append(el)
ws.append(caption("Sign back on: −704", t12_back + 1.0, y=278))
figs["WalkSmall"] = "\n".join(ws)

# ====================================================================
# Walk: ten digits, the first nine pushes
# ====================================================================
T13 = "Nine digits go across safely."
TB = trace(BIG)
assert len(TB) == 10
CW10, G10 = 31, 3
ST10 = CW10 + G10
X10 = (360 - (10 * CW10 + 9 * G10)) / 2
t13_two = at(T13, "two", default=6.0)
t13_21 = at(T13, "twenty one", default=7.5)
t13_214 = at(T13, "two hundred fourteen", default=9.0)
t13_after = at(T13, "After nine", default=11.0)
t13_fit = at(T13, "Every push fit", default=13.5)
# turns 1 to 3 follow the spoken numbers, turns 4 to 9 run on to the closing sentence
gap13 = (t13_after + 0.6 - (t13_214 + 0.7)) / 5
tb = [t13_two - 0.5, t13_21 - 0.5, t13_214 - 0.5] + [t13_214 + 0.7 + gap13 * i for i in range(6)]
FL = 0.45
NY, RY = 56, 176
ws2 = [txt(16, NY - 14, "digits of x left", 13, MUT, anchor="start", cls="fade", d=0.1),
       txt(16, RY - 14, "result", 13, MUT, anchor="start", cls="fade", d=0.1),
       txt(344, 22, "x = " + num(BIG), 13, MUT, anchor="end", cls="fade", d=0.1, code=True)]
s = str(BIG)
for i, ch in enumerate(s):
    x = X10 + i * ST10
    turn = 9 - i
    ws2.append(cell(x, NY, CW10, 40, "", "off", 18, cls="fade", d=0.1))
    ws2.append(cell(x, RY, CW10, 40, "", "panel", 18, cls="fade", d=0.1))
    el = cell(x, NY, CW10, 40, ch, "on", 18, cls="fade", d=0.2)
    if turn < 9:
        el = f'<g class="out" style="--d:{tb[turn]:.2f}s">{el}</g>'
    ws2.append(el)
for k in range(9):
    digit = TB[k][0]
    src = 9 - k
    ws2.append(fly(cell(X10 + k * ST10, RY, CW10, 40, str(digit), "hit", 18), tb[k], (src - k) * ST10, NY - RY))
ws2.append(panel(114, 36, 0.3, x=60, w=240, cls="fade"))
# the last six turns are too quick to print one by one: one status for all of them, then the final value
ws2.append(swap_text(180, 138, ["room?"] + [f"turn {k + 1}: room ✓" for k in range(3)] + ["turns 4 to 9: room ✓"],
                     [0.4] + tb[:4], fs=15, fills=[MUT] + [LIME] * 4))
assert all(t[4] for t in TB[:9])
ws2.append(swap_text(180, 250, ["0"] + [num(TB[k][5]) for k in (0, 1, 2, 8)],
                     [0.3] + [t + FL for t in (tb[0], tb[1], tb[2], tb[8])], fs=24))
ws2.append(caption("Nine digits held. One left.", t13_fit, y=284))
figs["WalkSafe"] = "\n".join(ws2)

# ====================================================================
# Walk: the tenth push is refused
# ====================================================================
T14 = "The tenth push is refused."
t14_one = at(T14, "One digit", default=1.5)
t14_take = at(T14, "Take it from", default=3.5)
t14_lime = at(T14, "The lime number", default=6.5)
t14_bigger = at(T14, "Ours is", default=8.5)
t14_stop = at(T14, "So stop", default=11.0)
t14_never = at(T14, "The big number", default=13.0)
digit, _, held, bound, fits, _ = TB[9]
assert (digit, held, bound, fits) == (1, 214748365, 214748364, False)
wr = [txt(16, 34, "digit left", 13, MUT, anchor="start", cls="fade", d=0.1),
      cell(92, 12, 36, 36, "1", "on", 20, cls="pop", d=t14_one),
      txt(344, 34, "nine digits held", 13, MUT, anchor="end", cls="fade", d=0.1),
      panel(70, 46, 0.2, cls="fade"),
      txt(20, 99, "may hold", 13, MUT, anchor="start", cls="fade", d=t14_take),
      panel(122, 46, 0.2, cls="fade"),
      txt(20, 151, "we hold", 13, MUT, anchor="start", cls="fade", d=0.3),
      txt(180, 63, "(LIMIT - 1) // 10", 12, MUT, cls="fade", d=t14_take + 0.3, code=True)]
for i, (a, b) in enumerate(zip(str(bound), str(held))):
    x = 118 + i * 25
    wr.append(txt(x, 100, a, 20, LIME, cls="fade", d=t14_lime, code=True, bold=True))
    wr.append(txt(x, 152, b, 20, CORAL if i == 8 else LW, cls="fade", d=0.3, code=True, bold=True))
assert str(bound)[:8] == str(held)[:8]
wr.append(f'<rect class="pop" style="--d:{t14_bigger:.2f}s" x="{118 + 8 * 25 - 12}" y="76" width="24" height="86" rx="6" fill="none" stroke="{CORAL}" stroke-width="3"/>')
wr.append(txt(180, 192, "one too big: no room", 16, CORAL, cls="pop", d=t14_bigger + 0.5, bold=True))
wr.append(f'<g class="pop" style="--d:{t14_stop:.2f}s"><rect x="110" y="200" width="140" height="42" rx="10" fill="{LIME}"/>'
          f'<text class="code" x="180" y="227" text-anchor="middle" font-size="18" font-weight="600" fill="{G}">return 0</text></g>')
wr.append(f'<g class="fade" style="--d:{t14_never:.2f}s"><rect x="8" y="254" width="344" height="34" rx="9" fill="none" stroke="{MID}" stroke-width="2" stroke-dasharray="6 5"/>'
          f'<text x="180" y="276" text-anchor="middle" font-size="13" fill="{MUT}">{num(BIG_REV)} was never made</text></g>')
figs["WalkRefused"] = "\n".join(wr)

# ====================================================================
# The code: must match solution.py line for line
# ====================================================================
K, W = LIME, LW
CODE = [
    (0, [("LIMIT = 2147483647", W)]),
    (0, [("def ", K), ("reverse_integer(x):", W)]),
    (1, [("if ", K), ("x == -LIMIT - 1:", W)]),
    (2, [("return ", K), ("0", W)]),
    (1, [("sign = -1 ", W), ("if ", K), ("x < 0 ", W), ("else ", K), ("1", W)]),
    (1, [("x = abs(x)", W)]),
    (1, [("result = 0", W)]),
    (1, [("while ", K), ("x > 0:", W)]),
    (2, [("digit = x % 10", W)]),
    (2, [("x //= 10", W)]),
    (2, [("if ", K), ("result > (LIMIT - digit) // 10:", LIME)]),
    (3, [("return ", K), ("0", W)]),
    (2, [("result = result * 10 + digit", W)]),
    (1, [("return ", K), ("sign * result", W)]),
]
SRC = open(os.path.join(HERE, "solution.py")).read().split("\n")
start = SRC.index("def reverse_integer(x):")
body = [l for l in SRC[start:] if not l.strip().startswith('"""')]
body = body[:body.index("    return sign * result") + 1]
want = ["LIMIT = 2147483647"] + body
assert "LIMIT = 2147483647" in SRC
assert ["    " * i + "".join(t for t, _ in parts) for i, parts in CODE] == want, "code card differs from solution.py"

T15 = "Check, then push."
cues = [((2, 3), at(T15, "First", default=1.5)), ((4, 5), at(T15, "Then save", default=4.5)),
        ((7, 7), at(T15, "Loop", default=7.0)), ((8, 9), at(T15, "Peel", default=8.5)),
        ((10, 11), at(T15, "If the push", default=10.0)), ((12, 12), at(T15, "Otherwise", default=12.5)),
        ((13, 13), at(T15, "At the end", default=14.0))]
Y0, LH = 8, 18
FY = Y0 + 40
co = [f'<rect x="8" y="{Y0}" width="344" height="{len(CODE) * LH + 30}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
      f'<circle cx="26" cy="{Y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{Y0 + 15}" r="4" fill="{MUT}"/><circle cx="54" cy="{Y0 + 15}" r="4" fill="{LIME}"/>']
for k, ((a, b), t) in enumerate(cues):
    rect = f'<rect class="fade" style="--d:{t:.2f}s" x="14" y="{FY + a * LH - 13}" width="332" height="{(b - a + 1) * LH - 1}" rx="4" fill="{MID}"/>'
    if k < len(cues) - 1:
        rect = f'<g class="out" style="--d:{cues[k + 1][1] - 0.05:.2f}s">{rect}</g>'
    co.append(rect)
for i, (ind, parts) in enumerate(CODE):
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
    co.append(f'<text class="fade code" style="--d:{0.15 + 0.05 * i:.2f}s" x="{22 + 16 * ind}" y="{FY + i * LH}" font-size="13" fill="{LW}">{spans}</text>')
figs["Code"] = "\n".join(co)

# ====================================================================
# Cost: largest value ever held, to scale
# ====================================================================
T16 = "Same speed, but it always fits."
t16_both = at(T16, "Both ways", default=2.5)
t16_diff = at(T16, "The difference", default=6.0)
t16_text = at(T16, "text way", default=8.0)
t16_ask = at(T16, "check first", default=11.0)
t16_few = at(T16, "only a few", default=14.0)


def held_max(x):
    return max([abs(x)] + [r[5] for r in trace(x)])


assert all(held_max(x) <= LIMIT for x in (BIG, 1999999999, 2099999999, LIMIT, SMALL, 1463847412))
cs = [txt(180, 26, "largest value ever held", 15, LW, bold=True, cls="fade", d=t16_diff),
      txt(180, 286, "time: at most 10 digits, both ways", 14, MUT, cls="fade", d=t16_both)]
wl = 320 * LIMIT / WORST
items = [("text way", num(WORST), 320, CORAL, t16_text, 62),
         ("check first", "never past " + num(LIMIT), wl, LIME, t16_ask, 140)]
for name, val, w, col, t, y in items:
    cs.append(txt(16, y, name, 14, MUT, anchor="start", cls="fade", d=t))
    cs.append(txt(344, y, val, 13, col, anchor="end", cls="fade", d=t + 0.3, bold=True, code=True))
    cs.append(f'<rect class="grow" style="--d:{t + 0.1:.2f}s" x="16" y="{y + 10}" width="{w:.1f}" height="28" rx="5" fill="{col}"/>')
lx = 16 + wl
for y0 in (68, 146):
    cs.append(f'<rect class="fade" style="--d:{t16_ask + 0.6:.2f}s" x="{lx - 1.5:.1f}" y="{y0}" width="3" height="36" fill="{LW}"/>')
cs.append(txt(lx + 8, 197, "the top", 13, LW, anchor="start", cls="fade", d=t16_ask + 0.8))
cs.append(txt(180, 232, "bars drawn to scale", 12, MUT, cls="fade", d=t16_ask + 1.0))
cs.append(caption("A few plain numbers, no text.", t16_few, y=260))
figs["Cost"] = "\n".join(cs)

# ====================================================================
# Watch out: checking after the push
# ====================================================================
T17 = "Checking after the push is too late."
t17_tempt = at(T17, "tempting", default=2.5)
t17_py = at(T17, "In Python", default=6.0)
t17_java = at(T17, "In Java", default=9.0)
t17_miss = at(T17, "the test misses", default=12.0)
t17_ask = at(T17, "Ask before", default=14.0)
WRAPPED = wrap32(TB[9][2] * 10 + TB[9][0])
assert WRAPPED == -2147483645
wo = [panel(8, 66, t17_tempt, CORAL),
      txt(20, 34, "result = result * 10 + digit", 14, LW, anchor="start", cls="fade", d=t17_tempt + 0.1, code=True),
      txt(20, 60, "if result > LIMIT:  # too late", 14, CORAL, anchor="start", cls="fade", d=t17_tempt + 0.6, code=True),
      panel(84, 62, t17_py),
      txt(20, 108, "Python: numbers grow", 13, MUT, anchor="start", cls="fade", d=t17_py + 0.1),
      txt(20, 134, num(BIG_REV), 17, LW, anchor="start", cls="fade", d=t17_py + 0.4, code=True),
      txt(340, 134, "caught, by luck", 13, MUT, anchor="end", cls="fade", d=t17_py + 0.9),
      panel(156, 82, t17_java, CORAL),
      txt(20, 180, "Java int: the value wraps around", 13, MUT, anchor="start", cls="fade", d=t17_java + 0.1),
      txt(20, 206, num(WRAPPED), 17, CORAL, anchor="start", cls="pop", d=t17_java + 1.0, code=True, bold=True),
      txt(20, 228, "is it above LIMIT? no: missed ✗", 14, CORAL, anchor="start", cls="fade", d=t17_miss, bold=True),
      f'<g class="up" style="--d:{t17_ask:.2f}s"><rect x="8" y="250" width="344" height="36" rx="9" fill="{LIME}"/>'
      f'<text x="180" y="273" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">Ask before you push.</text></g>']
figs["WatchOut"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(timed from manifest)" if MAN else "(default timings)")
