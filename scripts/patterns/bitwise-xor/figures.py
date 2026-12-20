"""Generate the bitwise-xor short's figures (inner SVG only, no braces).

Run: python3 -I scripts/patterns/bitwise-xor/figures.py src/components/shorts/figures/bitwise-xor
Walk timings are synced to the narration's word timings in public/shorts/bitwise-xor/audio/manifest.json.
"""
import json, os, re, sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

NUMS = [3, 6, 3, 5, 6]          # the example: 5 is alone
MISSING = [5, 2, 6, 1, 3]       # one to six, 4 is missing
SINGLE = 0
for _n in NUMS:
    SINGLE ^= _n
assert SINGLE == 5
B = lambda v: format(v, "03b")  # three bits


# ---------- narration timings ----------
def word_times(card_no):
    """Return [(word, start, end)] for a card (1 = cover), or None before narration exists."""
    path = os.path.join(ROOT, "public/shorts/bitwise-xor/audio/manifest.json")
    if not os.path.exists(path):
        return None
    m = json.load(open(path))
    cards = m["cards"]
    if card_no > len(cards) or not cards[card_no - 1]:
        return None
    c = cards[card_no - 1]
    words = c["text"].split()
    if len(words) != len(c["words"]):
        return None
    return [(w, s, e) for w, (s, e) in zip(words, c["words"])]


def at(card_no, phrase, nth=1, default=1.0, end=False):
    """Start (or end) time of the nth occurrence of a phrase in a card's narration."""
    wt = word_times(card_no)
    if not wt:
        return default
    target = [re.sub(r"[^a-z]", "", w.lower()) for w in phrase.split()]
    words = [re.sub(r"[^a-z]", "", w.lower()) for w, _, _ in wt]
    hits = [i for i in range(len(words) - len(target) + 1) if words[i:i + len(target)] == target]
    if len(hits) < nth:
        raise SystemExit(f"card {card_no}: phrase not found: {phrase!r} #{nth}")
    i = hits[nth - 1]
    return wt[i + len(target) - 1][2] if end else wt[i][1]


# ---------- helpers (from two-pointers) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")

FILL = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW), "dim": (P, MUT)}

def cell(x, y, w, h, v, state="on", fs=18, cls="", d=None):
    fill, ink = FILL[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{esc(str(v))}</text></g>')

def caption(text, d, y=282, color=LIME):
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="15" font-weight="600" fill="{color}">{esc(text)}</text>'

def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None):
    if ' class="code"' in extra:  # one class attribute per element
        extra = extra.replace(' class="code"', "")
        cls = (cls + " code").strip()
    a = (f' class="{cls}" style="--d:{d:.2f}s"' if d is not None else f' class="{cls}"') if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'

def g(cls, d, body, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{body}</g>'

def walk(inner, hops):
    """Wrap inner so it starts away and steps into place. hops: (delay, dx) in time order."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out

def move(inner, d, dx=0, dy=0):
    return f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{inner}</g>'

def swap_text(x, y, values, times, fs=22, fill=LW, final_fill=None, anchor="middle", weight="600"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="fade code" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)

def swap_cell(x, y, w, h, values, states, times, fs=16):
    """A cell whose value and colour change at the given times."""
    parts = []
    for k, (v, s, t) in enumerate(zip(values, states, times)):
        el = cell(x, y, w, h, v, s, fs, cls="fade", d=t)
        if k < len(values) - 1:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.05:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)

def ptr(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 30}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')

def bitcell(x, y, b, w=36, h=30, fs=16, cls="", d=None, state=None):
    state = state or ("on" if b == "1" else "dim")
    return cell(x, y, w, h, b, state, fs, cls, d)

KW = ("def", "for", "in", "return", "while", "if", "else")

def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=()):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        if i in hl:
            out.append(f'<rect class="fade" style="--d:{d0 + 0.12 * len(lines) + 0.3:.2f}s" x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>')
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)

def source_lines(func):
    """The exact lines of a function in bitwise_xor.py, coloured, plus the raw text for checking."""
    src = open(os.path.join(HERE, "bitwise_xor.py")).read().split("\n")
    start = src.index(next(l for l in src if l.startswith(f"def {func}(")))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    lines = []
    for l in body:
        ind = (len(l) - len(l.lstrip(" "))) // 4
        parts = []
        for tok in re.split(r"(\s+)", l.strip()):
            if not tok:
                continue
            c = LIME if tok in KW else LW
            if parts and parts[-1][1] == c:
                parts[-1] = (parts[-1][0] + tok, c)
            else:
                parts.append((tok, c))
        lines.append((ind, parts))
    return lines, body

def check_code(lines, body):
    shown = ["    " * ind + "".join(t for t, _ in parts) for ind, parts in lines]
    assert shown == body, (shown, body)


figs = {}

# ---------- Cover: pairs dimmed, five lit ----------
CX0, CSTEP, CW = 28, 64, 48
ccx = lambda i: CX0 + i * CSTEP + CW / 2
cov = []
for i, v in enumerate(NUMS):
    cov.append(cell(CX0 + i * CSTEP, 96, CW, CW, v, "hit" if v == SINGLE else "off", 20))
for (i, j), d in (((0, 2), 0.3), ((1, 4), 0.6)):
    cov.append(f'<path class="draw" style="--d:{d}s" pathLength="1" d="M{ccx(i):g} 90 C{ccx(i):g} {62 - 6 * (j - i)} {ccx(j):g} {62 - 6 * (j - i)} {ccx(j):g} 90" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round"/>')
cov += [txt(180, 34, "pairs cancel", 14, MUT, cls="fade", d=0.2),
        f'<g class="pop" style="--d:1.1s"><rect x="40" y="176" width="280" height="50" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
        f'<text x="180" y="208" text-anchor="middle" class="code" font-size="19" font-weight="600" fill="{LW}">3^6^3^5^6 = <tspan fill="{LIME}">5</tspan></text></g>',
        caption("Only the odd one out is left.", 1.6, y=262)]
figs["Cover"] = "\n".join(cov)

# ---------- The question ----------
figs["TheQuestion"] = "\n".join([
    g("up", at(2, "here are five", default=0.4), "".join(cell(CX0 + i * CSTEP, 62, CW, CW, v, "on", 20) for i, v in enumerate(NUMS))),
    txt(180, 40, "every number twice, except one", 14, MUT, cls="fade", d=at(2, "every number shows", default=0.8)),
    f'<g class="pop" style="--d:{at(2, "which one is alone", default=1.2):.2f}s"><rect x="80" y="152" width="200" height="56" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
    f'<text x="180" y="188" text-anchor="middle" font-size="19" font-weight="600" fill="{LW}">Which one is <tspan fill="{LIME}">alone</tspan>?</text></g>',
    caption("Use one extra number of memory.", at(2, "try to keep", default=1.8), y=258, color=MUT),
])

# ---------- Count each: a five by five grid of looks ----------
GX0, GST, GW = 96, 34, 26
ce = [txt(GX0 - 30, 30, "list", 13, MUT, anchor="end", cls="fade", d=0.1)]
ce += [cell(GX0 + j * GST, 12, GW, 26, v, "panel", 14, cls="fade", d=0.1) for j, v in enumerate(NUMS)]
for i, v in enumerate(NUMS):
    y = 46 + i * 30
    d = at(3, "take each number", default=0.4) + 0.5 * i
    looks = "".join(cell(GX0 + j * GST, y, GW, 24, "=" if NUMS[j] == v else "", "hit" if NUMS[j] == v else "off", 13) for j in range(5))
    cnt = NUMS.count(v)
    ce.append(g("up", d, cell(30, y, 34, 24, v, "on", 14) + looks +
                txt(290, y + 17, f"count {cnt}", 14, LIME if cnt == 1 else LW, extra=' font-weight="600"', anchor="start")))
ce += [txt(180, 220, "5 numbers: 25 looks", 15, LW, extra=' font-weight="600"', cls="fade", d=at(3, "five numbers take", default=2.6)),
       txt(180, 246, "100,000 numbers: 10,000,000,000 looks", 14, CORAL, extra=' font-weight="600"', cls="fade", d=at(3, "a hundred thousand", default=3.0)),
       txt(180, 276, "a table of counts: extra memory", 13, MUT, cls="fade", d=at(3, "a table of counts", default=3.4))]
figs["CountEach"] = "\n".join(ce)

# ---------- Think first: cancelling ----------
T_TWIN = at(4, "cancel its own twin", default=1.9)
T_VANISH = at(4, "would vanish", default=2.3)
cc = [g("pop", at(4, "plus five", default=0.2), cell(84, 24, 52, 40, "+5", "on", 18)),
      g("pop", at(4, "minus five", default=0.5), cell(152, 24, 52, 40, "-5", "on", 18)),
      g("pop", at(4, "add up to", default=0.9), txt(234, 52, "= 0", 22, LIME, extra=' font-weight="600" class="code"', anchor="start")),
      ]
gone_at = {0: T_VANISH, 2: T_VANISH, 1: T_VANISH + 0.3, 4: T_VANISH + 0.3}
cc.append(g("up", at(4, "suppose every", default=1.4), "".join(
    (f'<g class="gone" style="--d:{gone_at[i]:.2f}s">' + cell(CX0 + i * CSTEP, 140, CW, CW, v, "on", 20) + "</g>") if i in gone_at
    else cell(CX0 + i * CSTEP, 140, CW, CW, v, "on", 20) for i, v in enumerate(NUMS))))
for (i, j), d in (((0, 2), T_TWIN), ((1, 4), T_TWIN + 0.5)):
    cc.append(f'<path class="draw" style="--d:{d}s" pathLength="1" d="M{ccx(i):g} 134 C{ccx(i):g} {108 - 6 * (j - i)} {ccx(j):g} {108 - 6 * (j - i)} {ccx(j):g} 134" fill="none" stroke="{MUT}" stroke-width="2.5" stroke-linecap="round"/>')
cc.append(txt(ccx(3), 218, "?", 26, LIME, extra=' font-weight="600"', cls="pop", d=at(4, "what would be left", default=3.0)))
cc.append(caption("What would be left?", at(4, "what would be left", default=3.2) + 0.3, y=270))
figs["CancelClue"] = "\n".join(cc)

# ---------- Truth table ----------
tt = [txt(120, 36, "a", 15, MUT, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(176, 36, "b", 15, MUT, extra=' font-weight="600"', cls="fade", d=0.1),
      txt(252, 36, "a ^ b", 15, LIME, extra=' font-weight="600" class="code"', cls="fade", d=0.1)]
for k, (a, b) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
    y = 50 + k * 50
    r = a ^ b
    d = at(5, "xor is short", default=0.4) + 0.45 * k
    tr = at(5, "gives one when", default=1.5) if r else at(5, "and zero when", default=2.0)
    tt.append(g("up", d, bitcell(102, y, str(a), 36, 38, 18) + bitcell(158, y, str(b), 36, 38, 18) +
                txt(216, y + 26, "→", 18, MUT)))
    tt.append(g("pop", tr + 0.15 * k, cell(236, y, 36, 38, r, "hit" if r else "off", 18) +
                txt(300, y + 25, "differ" if r else "same", 13, LIME if r else MUT, anchor="start")))
tt.append(caption("Python writes it as a ^ b.", at(5, "in python", default=2.6), y=270))
figs["TruthTable"] = "\n".join(tt)

# ---------- Columns: 6 ^ 3 = 5 ----------
cols_x = [130, 180, 230]
def columns_fig():
    t_cmp = at(6, "compare each column", default=1.2)
    t_end = at(6, "so six xor three", default=3.6)
    tc = [at(6, "where the bits differ", default=1.4), at(6, "where they match", default=2.2), t_end - 0.4]
    a, b, r = B(6), B(3), B(6 ^ 3)
    out = [txt(cols_x[k] + 20, 30, str(4 >> k), 13, MUT, cls="fade", d=0.2) for k in range(3)]
    t_w = at(6, "write six and three", default=0.3)
    out.append(g("up", t_w, txt(92, 70, "6", 20, LW, extra=' font-weight="600"', anchor="end") +
                 "".join(bitcell(cols_x[k], 44, a[k], 40, 38, 18) for k in range(3))))
    out.append(g("up", t_w + 0.4, txt(92, 120, "3", 20, LW, extra=' font-weight="600"', anchor="end") +
                 txt(52, 120, "^", 20, LIME, extra=' font-weight="600"') +
                 "".join(bitcell(cols_x[k], 94, b[k], 40, 38, 18) for k in range(3))))
    out.append(f'<rect class="fade" style="--d:{t_w + 0.7:.2f}s" x="56" y="144" width="236" height="2" fill="{MUT}"/>')
    # frame walks across the columns
    frame = f'<rect x="{cols_x[2] - 5}" y="38" width="50" height="160" rx="8" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
    STEP = cols_x[1] - cols_x[0]
    out.append(g("fade", t_cmp, walk(frame, [(tc[1] - 0.25, -STEP), (tc[2] - 0.25, -STEP)])))
    for k in range(3):
        same = a[k] == b[k]
        out.append(g("pop", tc[k] + 0.3, cell(cols_x[k], 154, 40, 38, r[k], "off" if same else "hit", 18)))
    verdicts = ["differ: 1" if a[j] != b[j] else "same: 0" for j in range(3)]
    out.append(f'<rect class="fade" style="--d:{t_cmp:.2f}s" x="96" y="210" width="168" height="30" rx="8" fill="{P}"/>')
    for k, v in enumerate(verdicts):
        last = k == 2
        el = f'<text class="fade" style="--d:{tc[k] + 0.3:.2f}s" x="180" y="230" text-anchor="middle" font-size="15" font-weight="600" fill="{MUT if v.startswith("same") else LIME}">{v}</text>'
        out.append(el if last else f'<g class="out" style="--d:{tc[k + 1] - 0.05:.2f}s">{el}</g>')
    out.append(g("pop", at(6, "is five", default=t_end + 0.6), txt(304, 180, "= 5", 20, LIME, extra=' font-weight="600"', anchor="start")))
    out.append(caption("6 ^ 3 = 5", at(6, "is five", default=t_end + 0.6) + 0.5, y=278))
    return "\n".join(out)
figs["Columns"] = columns_fig()

# ---------- A number xor itself is zero; xor zero keeps it ----------
def mini(x0, a, b, lab_a, lab_b, d, res_label, good):
    r = B(int(a, 2) ^ int(b, 2))
    out = [g("up", d, txt(x0 + 18, 72, lab_a, 17, LW, extra=' font-weight="600"', anchor="end") +
             "".join(bitcell(x0 + 26 + k * 36, 50, a[k], 32, 30, 16) for k in range(3))),
           g("up", d + 0.3, txt(x0 + 18, 112, lab_b, 17, LW, extra=' font-weight="600"', anchor="end") +
             "".join(bitcell(x0 + 26 + k * 36, 90, b[k], 32, 30, 16) for k in range(3))),
           f'<rect class="fade" style="--d:{d + 0.5:.2f}s" x="{x0 + 22}" y="130" width="112" height="2" fill="{MUT}"/>']
    for k in range(3):
        out.append(g("pop", d + 0.8 + 0.25 * k, bitcell(x0 + 26 + k * 36, 140, r[k], 32, 30, 16, state="hit" if r[k] == "1" else "off")))
    out.append(g("pop", d + 1.7, txt(x0 + 78, 206, res_label, 20, LIME, extra=' font-weight="600"')))
    out.append(txt(x0 + 78, 232, good, 13, MUT, cls="fade", d=d + 1.9))
    return out
def self_zero():
    t2 = at(8, "and a number xor zero", default=3.5)
    t1 = at(8, "every bit meets", default=0.3)
    out = [txt(94, 30, "6 ^ 6", 15, LIME, extra=' font-weight="600"', cls="fade", d=0.2),
           txt(266, 30, "5 ^ 0", 15, LIME, extra=' font-weight="600"', cls="fade", d=t2)]
    out += mini(16, B(6), B(6), "6", "6", t1, "= 0", "every column matches")
    out += mini(188, B(5), B(0), "5", "0", t2 + 0.2, "= 5", "zero flips nothing")
    out.append(f'<rect class="fade" style="--d:{t2 - 0.2:.2f}s" x="179" y="20" width="2" height="220" fill="{MID}"/>')
    out.append(caption("A pair cancels. Zero changes nothing.", at(8, "so a pair cancels", default=t2 + 2.4), y=276))
    return "\n".join(out)
figs["SelfZero"] = self_zero()

# ---------- Order does not matter: slide twins together ----------
def regroup():
    t_slide = at(9, "so slide each", default=3.0)
    t_three = at(9, "three meets three", default=4.5)
    t_six = at(9, "and six meets six", default=5.5)
    t_five = at(9, "and five is left", default=7.0)
    final = [(0, 22), (2, 72), (1, 144), (4, 194), (3, 278)]   # (original index, final x)
    out = [swap_text(180, 34, ["3 ^ 6 ^ 3 ^ 5 ^ 6", "(3 ^ 3) ^ (6 ^ 6) ^ 5"], [0.2, t_slide + 0.5], fs=17, fill=LW)]
    for k, (i, x) in enumerate(final):
        ox = CX0 + i * CSTEP
        out.append(move(cell(x, 66, CW, CW, NUMS[i], "on", 20), t_slide + 0.05 * k, dx=ox - x))
    for (x1, x2, t) in ((22, 120, t_three), (144, 242, t_six)):
        out.append(f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{x1 + 4} 124 v8 H{x2 - 4} v-8" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
        out.append(g("pop", t + 0.3, cell((x1 + x2) / 2 - 20, 144, 40, 36, 0, "off", 18)))
    out.append(g("pop", t_five, cell(278, 144, CW, 36, 5, "hit", 18)))
    out.append(g("fade", t_five + 0.4, txt(180, 226, "0 ^ 0 ^ 5 = 5", 20, LIME, extra=' font-weight="600" class="code"')))
    out.append(caption("Same numbers, any order, same result.", t_five + 0.9, y=272))
    return "\n".join(out)
figs["Regroup"] = regroup()

# ---------- The walk: a running result ----------
def walk_fig():
    names = ["three", "six", "three again", "five", "six again"]
    cues = ["xor in three", "then six makes", "three again makes", "five makes three", "and six again"]
    t = [at(10, c, default=2.0 + 1.3 * k) for k, c in enumerate(cues)]
    accs, acc = [], 0
    for v in NUMS:
        accs.append((acc, v, acc ^ v))
        acc ^= v
    out = [txt(180, 24, "result starts at 0", 13, MUT, cls="fade", d=0.2)]
    for i, v in enumerate(NUMS):
        out.append(cell(CX0 + i * CSTEP, 36, CW, CW, v, "on", 20))
    # pairs dim when the second twin is folded in
    for (i, j) in ((0, 2), (1, 4)):
        for k in (i, j):
            out.append(f'<g class="fade" style="--d:{t[j] + 0.5:.2f}s">{cell(CX0 + k * CSTEP, 36, CW, CW, NUMS[k], "off", 20)}</g>')
    out.append(f'<g class="pop" style="--d:{t[4] + 0.5:.2f}s">{cell(CX0 + 3 * CSTEP, 36, CW, CW, 5, "hit", 20)}</g>')
    # pointer steps along the list
    out.append(g("fade", t[0] - 0.1, walk(ptr(ccx(4), 92, "next"), [(t[k] - 0.15, -CSTEP) for k in range(1, 5)])))
    out.append(f'<rect class="fade" style="--d:{t[0] - 0.3:.2f}s" x="24" y="146" width="312" height="102" rx="12" fill="{P}"/>')
    eqs = [f"{a} ^ {v} = {r}" for a, v, r in accs]
    bits = [f"{B(a)} ^ {B(v)} = {B(r)}" for a, v, r in accs]
    out.append(swap_text(180, 186, eqs, t, fs=24, final_fill=LIME))
    out.append(swap_text(180, 226, bits, t, fs=16, fill=MUT))
    out.append(txt(316, 24, "step", 13, MUT, anchor="end", cls="fade", d=t[0]))
    out.append(swap_text(330, 24, [str(k + 1) for k in range(5)], t, fs=13, fill=MUT))
    t_end = at(10, "the value wanders", default=t[4] + 1.5)
    out.append(caption("Pairs cancel. 5 is left.", t_end + 0.5, y=280))
    return "\n".join(out)
figs["Walk"] = walk_fig()

# ---------- Columns cancel in pairs ----------
def column_cancel():
    cues = ["the first column", "the middle column", "the last has three"]
    tc = [at(11, c, default=3.0 + 2.5 * k) for k, c in enumerate(cues)]
    t_pair = at(11, "the ones pair up", default=2.0)
    t_end = at(11, "that spells five", default=tc[2] + 2.0)
    BX = [150, 210, 270]   # column x (cell left)
    RY = lambda r: 34 + r * 34
    out = [txt(BX[k] + 20, 24, str(4 >> k), 13, MUT, cls="fade", d=0.1) for k in range(3)]
    rows = [B(v) for v in NUMS]
    twins = [(0, 2), (1, 4)]
    dim_at = {}   # (row, column) -> when the cell fades as part of a cancelled pair
    for k in range(3):
        side = 0
        for (i, j) in twins:
            if rows[i][k] == "1" and rows[j][k] == "1":
                for rr in (i, j):
                    dim_at[(rr, k)] = tc[k] + 0.6 + 0.2 * side
                side += 1
    def rcell(r, k):
        c = bitcell(BX[k], RY(r), rows[r][k], 40, 28, 15)
        return f'<g class="gone" style="--d:{dim_at[(r, k)]:.2f}s">{c}</g>' if (r, k) in dim_at else c
    for r, v in enumerate(NUMS):
        out.append(g("up", at(11, "stack the five", default=0.2) + 0.15 * r, txt(96, RY(r) + 21, str(v), 18, LW, extra=' font-weight="600"', anchor="end") +
                     "".join(rcell(r, k) for k in range(3))))
    t_l = at(11, "stack the five", default=0.2) + 0.9
    out.append(f'<rect class="fade" style="--d:{t_l:.2f}s" x="64" y="206" width="262" height="2" fill="{MUT}"/>')
    out.append(txt(96, 236, "=", 18, LIME, extra=' font-weight="600"', anchor="end", cls="fade", d=t_l))
    # pair twins in each column: 3 with 3 (rows 0, 2) and 6 with 6 (rows 1, 4)
    for k in range(3):
        d = tc[k]
        side = 0
        for (i, j) in twins:
            if rows[i][k] == "1" and rows[j][k] == "1":
                x = BX[k] - 6 if side == 0 else BX[k] + 46
                h = -6 if side == 0 else 6
                out.append(f'<path class="draw" style="--d:{d + 0.2 * side:.2f}s" pathLength="1" d="M{x - h} {RY(i) + 14} h{h} V{RY(j) + 14} h{-h}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
                side += 1
        left = [r for r in range(5) if rows[r][k] == "1" and not any(r in tw for tw in twins if rows[tw[0]][k] == "1" and rows[tw[1]][k] == "1")]
        res = "1" if left else "0"
        for r in left:
            out.append(g("pop", d + 1.0, bitcell(BX[k], RY(r), "1", 40, 28, 15, state="hit")))
        out.append(g("pop", d + 1.2, bitcell(BX[k], 216, res, 40, 30, 16, state="hit" if res == "1" else "off")))
        out.append(g("fade", d + 0.1, txt(BX[k] + 20, 266, f"{sum(rw[k] == '1' for rw in rows)} ones", 13, MUT)))
    out.append(g("pop", t_end + 0.2, txt(344, 238, "5", 20, LIME, extra=' font-weight="600"', anchor="end")))
    out.append(caption("Odd count of ones: a 1 is left.", t_end + 0.6, y=290))
    return "\n".join(out)
figs["ColumnCancel"] = column_cancel()

# ---------- Cost ----------
CT = [at(12, "counting each one", default=0.3), at(12, "ten billion looks", default=1.2), at(12, "a table of counts", default=1.4),
      at(12, "plus a slot", default=1.9), at(12, "xor takes", default=2.1), at(12, "and keeps one", default=2.6)]
figs["Cost"] = "\n".join([
    txt(180, 26, "n = 100,000 numbers", 14, LW, extra=' font-weight="600"', cls="fade", d=0.1),
    txt(16, 58, "count each one", 13, MUT, anchor="start", cls="fade", d=CT[0]),
    f'<rect class="grow" style="--d:{CT[0] + 0.1:.2f}s" x="16" y="66" width="328" height="22" rx="5" fill="{CORAL}"/>',
    txt(344, 108, "10,000,000,000 looks", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=CT[1]),
    txt(16, 138, "table of counts", 13, MUT, anchor="start", cls="fade", d=CT[2]),
    f'<rect class="grow" style="--d:{CT[2] + 0.1:.2f}s" x="16" y="146" width="3" height="22" rx="1.5" fill="{MUT}"/>',
    txt(28, 163, "100,000 steps", 14, MUT, anchor="start", extra=' font-weight="600"', cls="fade", d=CT[2] + 0.8),
    txt(344, 163, "+ memory that grows with n", 14, CORAL, anchor="end", extra=' font-weight="600"', cls="fade", d=CT[3]),
    txt(16, 200, "XOR everything", 13, MUT, anchor="start", cls="fade", d=CT[4]),
    f'<rect class="grow" style="--d:{CT[4] + 0.1:.2f}s" x="16" y="208" width="3" height="22" rx="1.5" fill="{LIME}"/>',
    txt(28, 225, "100,000 steps", 14, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=CT[4] + 0.8),
    txt(344, 225, "+1 number", 14, LIME, anchor="end", extra=' font-weight="600"', cls="fade", d=CT[5]),
    caption("Step bars drawn to scale.", CT[5] + 0.6, y=272, color=MUT),
])

# ---------- Code cards: built from bitwise_xor.py, checked line for line ----------
lines, body = source_lines("single_number")
check_code(lines, body)
hl = [i for i, l in enumerate(body) if "^=" in l]
figs["CodeSingle"] = code_window(lines, y0=40, hl=hl) + "\n" + caption("Pairs cancel inside one number.", 1.6, y=250, color=MUT)

lines, body = source_lines("missing_number")
check_code(lines, body)
hl = [i for i, l in enumerate(body) if "^=" in l]
figs["CodeMissing"] = code_window(lines, y0=14, hl=hl) + "\n" + caption("Present numbers cancel. The missing one stays.", 1.8, y=266, color=MUT)

lines, body = source_lines("xor_swap")
check_code(lines, body)
SWAP_CODE = (lines, body)

# ---------- Second shape: the missing number ----------
def missing_fig():
    cues = ["five meets five", "two meets two", "then six", "one and", "and three"]
    t = [at(14, cues[0], default=5.0), at(14, cues[1], default=6.0), at(14, "then six", default=7.0) + 0.2,
         at(14, "one and three", default=7.6), at(14, "and three", default=8.0) + 0.1]
    t_left = at(14, "only four is left", default=t[4] + 1.5)
    t_xor = at(14, "xor the list together", default=2.5)
    W, ST = 42, 52
    tx0 = 180 - (5 * W + 4 * 10) / 2
    bx0 = 180 - (6 * ST - 10) / 2
    TY, BY = 50, 156
    tcx = lambda i: tx0 + i * (W + 10) + W / 2
    bcx = lambda k: bx0 + (k - 1) * ST + W / 2
    out = [txt(180, 36, "the list, one to six with one missing", 13, MUT, cls="fade", d=0.2),
           g("up", 0.3, "".join(f'<g class="gone" style="--d:{t[i] + 0.35:.2f}s">' + cell(tx0 + i * (W + 10), TY, W, 40, v, "on", 18) + "</g>" for i, v in enumerate(MISSING))),
           txt(180, 222, "every number from one to six", 13, MUT, cls="fade", d=t_xor),
           g("up", t_xor, "".join((f'<g class="gone" style="--d:{t[MISSING.index(k)] + 0.35:.2f}s">' + cell(bx0 + (k - 1) * ST, BY, W, 40, k, "on", 18) + "</g>") if k in MISSING
                                  else cell(bx0 + (k - 1) * ST, BY, W, 40, k, "on", 18) for k in range(1, 7)))]
    for i, v in enumerate(MISSING):
        d = t[i]
        out.append(f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{tcx(i):g} {TY + 44} L{bcx(v):g} {BY - 4}" fill="none" stroke="{LIME}" stroke-width="2.5" stroke-linecap="round"/>')
    out.append(g("pop", t_left, cell(bx0 + 3 * ST, BY, W, 40, 4, "hit", 18)))
    out.append(caption("4 is missing.", t_left + 0.5, y=264))
    return "\n".join(out)
figs["Missing"] = missing_fig()

# ---------- Third shape: XOR swap ----------
def swap_fig():
    t1 = at(16, "set x to", default=2.5)
    t2 = at(16, "then y xor x", default=4.5)
    t3 = at(16, "then x xor y", default=6.5)
    t_end = at(16, "it is a neat trick", default=8.5)
    BX = [120, 164, 208]
    rows = {"x": (44, [6, 5, 5, 3]), "y": (100, [3, 3, 6, 6])}
    t_x0 = at(16, "let x be six", default=0.3)
    times = [t_x0, at(16, "which is five", default=t1 + 0.6) + 0.2, at(16, "gives six", default=t2 + 0.6), at(16, "gives three", default=t3 + 0.6)]
    out = []
    for name, (y, vals) in rows.items():
        out.append(txt(60, y + 26, name, 22, LIME, extra=' font-weight="600"', cls="fade", d=t_x0))
        # each register keeps its value until it is written
        changes = [0] + [k for k in range(1, 4) if vals[k] != vals[k - 1]]
        vs = [vals[k] for k in changes]
        ts = [times[k] for k in changes]
        for b in range(3):
            out.append(swap_cell(BX[b], y, 38, 36, [B(v)[b] for v in vs], ["on" if B(v)[b] == "1" else "dim" for v in vs], ts, fs=17))
        out.append(swap_text(300, y + 26, [f"= {v}" for v in vs], ts, fs=20, fill=LW))
    out.append(f'<rect class="fade" style="--d:{t1 - 0.2:.2f}s" x="24" y="160" width="312" height="58" rx="12" fill="{P}"/>')
    ops = ["x = x ^ y  (6 ^ 3)", "y = y ^ x  (3 ^ 5)", "x = x ^ y  (5 ^ 6)"]
    out.append(swap_text(180, 196, ops, [t1, t2, t3], fs=16, fill=LW))
    out.append(g("pop", times[3] + 0.8, txt(180, 246, "swapped, with no spare", 15, LIME, extra=' font-weight="600"')))
    out.append(caption("A neat trick. A spare variable is clearer.", at(16, "in practice", default=t_end + 0.4), y=280, color=MUT))
    return "\n".join(out)
figs["Swap"] = swap_fig()

# ---------- Where it shows up ----------
def panel(y, title, body, d, h=84):
    return (f'<g class="up" style="--d:{d}s"><rect x="8" y="{y}" width="344" height="{h}" rx="10" fill="{P}"/>'
            f'<text x="22" y="{y + 22}" font-size="14" font-weight="600" fill="{LIME}">{esc(title)}</text>{body}</g>')
def bits_eq(x0, y, a, b, r, la, lb, lr):
    s = []
    for k in range(3):
        s.append(bitcell(x0 + k * 26, y, a[k], 22, 24, 13))
        s.append(bitcell(x0 + 112 + k * 26, y, b[k], 22, 24, 13))
        s.append(bitcell(x0 + 224 + k * 26, y, r[k], 22, 24, 13, state=("hit" if r[k] == "1" else "off")))
    for x, l in ((x0 + 37, la), (x0 + 149, lb), (x0 + 261, lr)):
        s.append(txt(x, y + 40, l, 13, MUT))
    s.append(txt(x0 + 88, y + 18, "^", 15, LIME, extra=' font-weight="600"'))
    s.append(txt(x0 + 200, y + 18, "=", 15, LIME, extra=' font-weight="600"'))
    return "".join(s)
v1 = bits_eq(40, 4 + 30, B(6), B(3), B(6 ^ 3), "6", "3", "5")
v2 = bits_eq(40, 96 + 30, B(5), "111", B(5 ^ 7), "5", "7", "2")
par = "".join(bitcell(40 + k * 26, 188 + 38, b, 22, 24, 13) for k, b in enumerate("1011"))
par += txt(178, 188 + 56, "XOR all:", 14, LIME, extra=' font-weight="600"') + bitcell(216, 188 + 38, "1", 22, 24, 13, state="hit") + txt(340, 188 + 56, "3 ones: odd", 13, MUT, anchor="end")
figs["Variants"] = "\n".join([
    panel(4, "Compare: ones mark where bits differ", v1, f"{at(17, 'the ones in x', default=0.2):.2f}"),
    panel(96, "Flip: XOR with all ones", v2, f"{at(17, 'xor with a one', default=0.9):.2f}"),
    panel(188, "Parity: is the count of ones odd?", par, f"{at(17, 'and xor across', default=1.6):.2f}"),
])

# ---------- Spot it ----------
SPT = [at(18, "look for every", default=0.2), at(18, "look for one missing", default=0.55),
       at(18, "look for a limit", default=0.9), at(18, "comparing and flipping", default=1.25)]
items = ["Every number twice but one", "One missing from a known range", "Constant memory", "Comparing or flipping bits"]
sp = []
for k, it in enumerate(items):
    y = 14 + k * 50
    sp.append(f'<g class="up" style="--d:{SPT[k]:.2f}s"><rect x="8" y="{y}" width="344" height="42" rx="10" fill="{P}"/>'
              f'<text x="32" y="{y + 28}" font-size="18" font-weight="600" fill="{LIME}">✓</text>'
              f'<text x="58" y="{y + 27}" font-size="15" fill="{LW}">{esc(it)}</text></g>')
sp.append(f'<g class="pop" style="--d:{at(18, "then ask", default=1.8):.2f}s"><rect x="8" y="222" width="344" height="58" rx="12" fill="{LIME}"/>'
          f'<text x="180" y="246" text-anchor="middle" font-size="13" fill="{G}">then ask</text>'
          f'<text x="180" y="268" text-anchor="middle" font-size="15" font-weight="600" fill="{G}">What cancels out in pairs?</text></g>')
figs["SpotIt"] = "\n".join(sp)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert not re.search(r'class="[^"]*"[^>]*class=', body), name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures; narration timings", "used" if word_times(10) else "not yet available")
