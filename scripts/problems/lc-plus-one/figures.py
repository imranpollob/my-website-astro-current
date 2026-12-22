"""Generate the lc-plus-one short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-plus-one/figures.py src/components/shorts/figures/lc-plus-one
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import carry_trace, plus_one, plus_one_number, trace  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-plus-one"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out


def swap_text(x, y, values, times, fs=16, fill=LW, final_fill=None, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = f'<text class="fade code" style="--d:{t:.2f}s" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{f}">{esc(v)}</text>'
        if not last:
            el = f'<g class="out" style="--d:{times[k + 1] - 0.3:.2f}s">{el}</g>'
        parts.append(el)
    return "\n".join(parts)


def ptr(x, y, label, color=LIME):
    return (f'<path d="M{x:g} {y:g} l-8 12 h16 z" fill="{color}"/>'
            f'<text x="{x:g}" y="{y + 28:g}" text-anchor="middle" font-size="13" font-weight="600" fill="{color}">{label}</text>')


def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 44 + i * lh
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.12 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "if", "else", "return"}


def colorize(line):
    """Split a source line into (indent, spans): keywords lime, the rest lime-white."""
    ind = (len(line) - len(line.lstrip(" "))) // 4
    spans = []
    for tok in re.split(r"(\b(?:def|for|in|if|else|return)\b)", line.strip()):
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


# ---------- digit boxes ----------
FILL = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, LW)}


def box(x, y, v, state="on", w=52, h=56, fs=26):
    fill, ink = FILL[state]
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="8" fill="{fill}"/>'
            f'<text x="{x + w / 2:g}" y="{y + h / 2 + fs * 0.36:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{v}</text>')


def row(y, vals, x0=None, w=52, gap=10, h=56, fs=26, states=None):
    x0 = 180 - (len(vals) * (w + gap) - gap) / 2 if x0 is None else x0
    states = states or ["on"] * len(vals)
    return "".join(box(x0 + i * (w + gap), y, v, s, w, h, fs) for i, (v, s) in enumerate(zip(vals, states)))


def flip(x, y, old, new, t, w=52, h=56, fs=26, state="hit", start="on", cls_in="fade"):
    """A box showing old, then new from time t: the old digit leaves before the new one arrives."""
    fill, ink = FILL[start]
    nfill, nink = FILL[state]
    ty = y + h / 2 + fs * 0.36
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="8" fill="{fill}"/>'
            + g("out", t - 0.3, f'<text x="{x + w / 2:g}" y="{ty:g}" text-anchor="middle" class="code" font-size="{fs}" font-weight="600" fill="{ink}">{old}</text>')
            + g(cls_in, t, box(x, y, new, state, w, h, fs)))


def plus_badge(x, y, d):
    return g("pop", d, f'<rect x="{x - 26:g}" y="{y - 15:g}" width="52" height="30" rx="15" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
             + code_txt(x, y + 6, "+1", 17, LIME))


def arrow_down(x, y1, y2, d, color=MUT):
    return g("fade", d, f'<path d="M{x:g} {y1:g} V{y2:g} m-7 -8 l7 8 l7 -8" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


def diff(a, b):
    """States for b: digits that differ from a (right aligned) are lime."""
    pad = len(b) - len(a)
    return ["hit" if i < pad or a[i - pad] != v else "on" for i, v in enumerate(b)]


figs = {}

# ---------- 1 Cover ----------
IN = [4, 1, 9, 9]
OUT_D = plus_one(list(IN))
assert OUT_D == [4, 2, 0, 0]
figs["Cover"] = "\n".join([
    g("fade", 0.2, row(30, IN)),
    plus_badge(180, 126, 0.6),
    arrow_down(236, 104, 146, 0.8),
    g("up", 1.0, row(160, OUT_D, states=diff(IN, OUT_D))),
    caption("Add one to the number in the boxes.", 1.5, y=262),
])

# ---------- 2 The problem: one digit per box ----------
c = 2
a = [2, 7, 4]
b = plus_one(list(a))
assert b == [2, 7, 5]
t_arr, t_big, t_add, t_bec = T(c, "A large number"), T(c, "biggest place first"), T(c, "Add one"), T(c, "becomes")
x0 = 180 - (3 * 62 - 10) / 2
figs["TheBoxes"] = "\n".join([
    txt(180, 26, "the number 274", 15, LW, extra=' font-weight="600"', cls="fade", d=t_arr),
    *[g("up", t_arr + 0.3 + 0.25 * i, box(x0 + 62 * i, 42, v)) for i, v in enumerate(a)],
    *[txt(x0 + 62 * i + 26, 118, name, 13, MUT, cls="fade", d=t_big + 0.2 * i) for i, name in enumerate(["100s", "10s", "1s"])],
    plus_badge(180, 148, t_add),
    arrow_down(246, 130, 168, t_add + 0.3),
    *[g("fade", t_bec + 0.25 * i, box(x0 + 62 * i, 182, v, s)) for i, (v, s) in enumerate(zip(b, diff(a, b)))],
    caption("Give back the new digits.", t_bec + 1.4, y=272),
])

# ---------- 3 The problem: a nine cannot go up ----------
c = 3
t_box, t_ex1, t_two, t_ex2, t_new = (T(c, "A box holds"), T(c, "Three eight nine"), T(c, "Two boxes change"),
                                      T(c, "Nine nine plus one"), T(c, "needs a new box"))
e1, f1 = [3, 8, 9], plus_one([3, 8, 9])
e2, f2 = [9, 9], plus_one([9, 9])
assert f1 == [3, 9, 0] and f2 == [1, 0, 0]
W, GP, H_, FS = 38, 6, 46, 22


def pair_row(y, before, after, d_before, d_after):
    lx = 24
    rx = 204
    pad = len(after) - len(before)
    out = [g("fade", d_before, row(y, before, x0=lx + pad * (W + GP) * 0, w=W, gap=GP, h=H_, fs=FS)),
           g("fade", d_after - 0.2, f'<path d="M162 {y + H_ / 2} h30 m-8 -7 l8 7 l-8 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
             + txt(176, y - 6 + H_ / 2 - 8, "+1", 13, LIME, extra=' font-weight="600"')),
           g("pop", d_after, row(y, after, x0=rx, w=W, gap=GP, h=H_, fs=FS, states=diff(before, after)))]
    return "\n".join(out)


figs["TheNine"] = "\n".join([
    txt(180, 26, "one box holds 0 to 9", 14, LW, extra=' font-weight="600"', cls="fade", d=0.3),
    pair_row(52, e1, f1, t_ex1, t_ex1 + 1.9),
    g("fade", t_two, txt(204 + W * 1.5 + GP * 1.5 + 22, 124, "2 boxes change", 13, LIME, extra=' font-weight="600"')),
    pair_row(158, e2, f2, t_ex2, t_ex2 + 1.7),
    g("draw", t_new, f'<rect x="201" y="155" width="{W + 6}" height="{H_ + 6}" rx="10" fill="none" stroke="{CORAL}" stroke-width="3" pathLength="1"/>'),
    txt(220, 232, "new box", 13, CORAL, extra=' font-weight="600"', cls="fade", d=t_new + 0.3),
    caption("The answer can grow by one box.", t_new + 0.8, y=274, color=LW),
])

# ---------- 4 The rules ----------
c = 4
rt = [T(c, "The list has"), T(c, "There is no zero"), T(c, "So the number can be"), T(c, "And the answer")]
rules = [("1 to 100 digits", "each one from 0 to 9", MUT, rt[0], rt[0] + 1.2),
         ("no zero in front", "like 007, never happens", MUT, rt[1], rt[1] + 0.8),
         ("up to 100 places", "too big for ordinary number types", CORAL, rt[2], rt[2] + 1.0),
         ("answer: n or n + 1 digits", "one new box at most", LIME, rt[3], rt[3] + 1.2)]
rp = []
for k, (rule, imp, col, d1, d2) in enumerate(rules):
    y = 8 + k * 70
    rp.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="62" rx="10" fill="{P}"/>' + code_txt(24, y + 25, rule, 15, LW, anchor="start")))
    rp.append(g("fade", d2, txt(24, y + 49, "→ " + imp, 14, col, anchor="start", extra=' font-weight="600"')))
figs["TheRules"] = "\n".join(rp)

# ---------- 5 Think first: which boxes change ----------
c = 5
tr = [T(c, "five two three"), T(c, "five two nine"), T(c, "five nine nine")]
t_watch, t_where = T(c, "Watch which boxes"), T(c, "Where does the change")
rowsW = [[5, 2, 3], [5, 2, 9], [5, 9, 9]]
W, GP, H_, FS = 36, 5, 44, 21
wc = []
for k, before in enumerate(rowsW):
    after = plus_one(list(before))
    y = 26 + k * 66
    wc.append(g("fade", 0.3 if k == 0 else tr[k], row(y, before, x0=24, w=W, gap=GP, h=H_, fs=FS)))
    wc.append(g("fade", tr[k] + 0.5, f'<path d="M160 {y + H_ / 2} h36 m-8 -7 l8 7 l-8 7" fill="none" stroke="{MUT}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
                + txt(177, y + 12, "+1", 13, MUT, extra=' font-weight="600"')))
    # the new digits appear plain first, then the changed ones light up
    wc.append(g("pop", tr[k] + 0.8, row(y, after, x0=218, w=W, gap=GP, h=H_, fs=FS)))
    hits = "".join(box(218 + i * (W + GP), y, v, "hit", W, H_, FS) for i, (v, s) in enumerate(zip(after, diff(before, after))) if s == "hit")
    wc.append(g("fade", t_watch + 0.25 * k, hits))
figs["WhichChange"] = "\n".join(wc + [
    caption("Where does the change begin and end?", t_where, y=254, color=LW),
])

# ---------- 7 The obvious way: glue the digits into one number ----------
c = 7
t_join, t_value, t_add, t_split = (T(c, "Join the digits"), T(c, "four thousand one hundred"), T(c, "Add one", 1), T(c, "Then split"))
assert plus_one_number(list(IN)) == OUT_D
acc, partial = 0, []
for d in IN:
    acc = acc * 10 + d
    partial.append(str(acc))
step = max(0.35, (t_value + 0.3 - t_join) / len(IN))
times = [t_join + step * i for i in range(len(IN))]
W, GP = 46, 8
x0 = 180 - (4 * (W + GP) - GP) / 2
glue = [g("fade", 0.3, row(12, IN, x0=x0, w=W, gap=GP, h=48, fs=23))]
for i in range(4):
    # a ring steps along the box being glued on
    end = times[i + 1] - 0.15 if i < 3 else times[i] + step
    glue.append(g("out", end, g("fade", times[i] - 0.1, f'<rect x="{x0 + i * (W + GP) - 3:g}" y="9" width="{W + 6}" height="54" rx="10" fill="none" stroke="{LIME}" stroke-width="3"/>')))
glue += [
    f'<rect x="60" y="80" width="240" height="70" rx="12" fill="{P}"/>',
    txt(180, 100, "one number", 13, MUT, cls="fade", d=0.3),
    swap_text(180, 135, partial + ["4200"], times + [t_add + 0.3], fs=30, final_fill=LIME),
    plus_badge(330, 115, t_add),
    arrow_down(180, 158, 186, t_split),
    *[g("pop", t_split + 0.3 + 0.25 * i, box(x0 + i * (W + GP), 196, v, s, W, 48, 23)) for i, (v, s) in enumerate(zip(OUT_D, diff(IN, OUT_D)))],
    caption("Split the number back into boxes.", t_split + 1.4, y=276),
]
figs["GlueNumber"] = "\n".join(glue)

# ---------- 8 The obvious way: too big for 64 bits ----------
c = 8
t_int, t_hold, t_list, t_py, t_still = (T(c, "A sixty four bit"), T(c, "holds at most"), T(c, "This list can hold"),
                                         T(c, "Python integers"), T(c, "But it still"))
BW = 328
LIM = len(str(2**63 - 1))
figs["TooBig"] = "\n".join([
    txt(16, 30, "digits in one number", 14, LW, anchor="start", extra=' font-weight="600"', cls="fade", d=0.2),
    txt(16, 68, "64-bit integer (Java long)", 13, MUT, anchor="start", cls="fade", d=t_int),
    f'<rect class="grow" style="--d:{t_hold:.2f}s" x="16" y="76" width="{BW * LIM / 100:g}" height="26" rx="5" fill="{LIME}"/>',
    txt(16 + BW * LIM / 100 + 10, 95, f"at most {LIM}", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_hold + 0.7),
    txt(16, 134, "this list", 13, MUT, anchor="start", cls="fade", d=t_list),
    f'<rect class="grow" style="--d:{t_list + 0.2:.2f}s" x="16" y="142" width="{BW}" height="26" rx="5" fill="{CORAL}"/>',
    txt(16 + BW / 2, 161, "up to 100", 15, INK, extra=' font-weight="600"', cls="fade", d=t_list + 1.0),
    g("up", t_py, f'<rect x="16" y="190" width="328" height="66" rx="10" fill="{P}"/>'
      + txt(30, 216, "Python: no limit, so it works here", 14, LW, anchor="start", extra=' font-weight="600"')),
    txt(30, 242, "but it rebuilds every digit", 14, CORAL, anchor="start", extra=' font-weight="600"', cls="fade", d=t_still),
])

# ---------- 9 School addition ----------
c = 9
steps = carry_trace(IN)
assert [s[3] for s in steps] == [0, 0, 2, 4]
t_start = T(c, "Start at the right")
t_10 = T(c, "Nine plus one")
t_w0 = T(c, "Write zero")
t_next = T(c, "The next nine")
t_two = T(c, "One plus one")
t_none = T(c, "nothing is left")
t_four = T(c, "Four plus nothing")
# when each result digit lands, and when its column starts being worked
land = [t_w0, t_next + 0.4, t_two + 1.1, t_four + 1.4]
start = [t_10 - 0.2, t_next - 0.1, t_two - 0.1, t_four - 0.1]
W, GP = 52, 14
x0 = 180 - (4 * (W + GP) - GP) / 2
cx = lambda i: x0 + i * (W + GP) + W / 2
pw = [txt(cx(3), 22, "carry", 13, MUT, cls="fade", d=t_start), g("fade", 0.3, row(64, IN, x0=x0, w=W, gap=GP))]
# carry chips: one above each column that receives a carry
arrive = {3: t_start + 0.6, 2: t_w0 + 0.6, 1: t_next + 1.0}
for i, t in arrive.items():
    chip = (f'<circle cx="{cx(i):g}" cy="42" r="14" fill="{CORAL}"/>' + code_txt(cx(i), 47, "1", 15, INK))
    if i == 3:
        pw.append(g("pop", t, chip))
    else:
        pw.append(g("fade", t, g("move", t, chip, f";--dx:{W + GP}px")))
for k, (i, d, cin, out, cout) in enumerate(steps):
    end = start[k + 1] if k < 3 else land[3] + 0.6
    pw.append(g("out", end - 0.1, g("fade", start[k], f'<rect x="{cx(i) - W / 2 - 4:g}" y="60" width="{W + 8}" height="64" rx="11" fill="none" stroke="{LIME}" stroke-width="3"/>')))
    pw.append(g("pop", land[k], box(cx(i) - W / 2, 158, out, "hit" if out != d else "on", W, 56, 26)))
pw.append(f'<path d="M{x0:g} 141 H{x0 + 4 * (W + GP) - GP:g}" stroke="{MUT}" stroke-width="2" fill="none"/>')
forms = ["9 + 1 = 10", "9 + 1 = 10", "1 + 1 = 2", "4 + 0 = 4"]
pw.append(swap_text(180, 252, forms, [s + 0.2 for s in start], fs=20))
# each note leaves when the next column starts, so it never sits under the wrong sum
for k, note in enumerate(["write 0, carry 1", "write 0, carry 1", "write 2, no carry", "write 4"]):
    el = txt(180, 280, note, 13, MUT, cls="fade", d=land[k])
    pw.append(g("out", start[k + 1] - 0.1, el) if k < 3 else el)
figs["PaperWalk"] = "\n".join(pw)

# ---------- 10 School addition: what it wastes ----------
c = 10
t_any, t_after, t_copy, t_hundred, t_even = (T(c, "handles any length"), T(c, "after the one is used up"),
                                              T(c, "just to copy"), T(c, "With one hundred"), T(c, "even when only"))
big = [1] * 100
assert len(carry_trace(big)) == 100 and plus_one(list(big)) == [1] * 99 + [2]
CW, CHt = 29, 19
GX, GY = 180 - (10 * (CW + 4) - 4) / 2, 34
pc = [txt(180, 22, "100 digits, ending in 1", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2)]


def cellxy(n):
    return GX + (n % 10) * (CW + 4), GY + (n // 10) * (CHt + 3)


def small(n, v, fill, ink):
    x, y = cellxy(n)
    return (f'<rect x="{x:g}" y="{y:g}" width="{CW}" height="{CHt}" rx="4" fill="{fill}"/>'
            f'<text x="{x + CW / 2:g}" y="{y + 14}" text-anchor="middle" class="code" font-size="12" font-weight="600" fill="{ink}">{v}</text>')


pc.append(g("fade", 0.3, "".join(small(n, 1, MID, LW) for n in range(100))))
pc.append(g("pop", t_after, small(99, 2, LIME, G)))
# the walk goes on from the right: copied boxes light up row by row, bottom to top
span = max(1.5, t_hundred + 0.6 - t_copy)
for r in range(9, -1, -1):
    cells = "".join(small(n, 1, CORAL, INK) for n in range(r * 10, r * 10 + 10) if n != 99)
    pc.append(g("fade", t_copy + (9 - r) * span / 10, cells))
pc.append(txt(180, 274, "1 box changes, 99 are only copied", 15, CORAL, extra=' font-weight="600"', cls="fade", d=t_even))
figs["PaperCost"] = "\n".join(pc)

# ---------- 11 The key idea ----------
c = 11
K = [7, 2, 5, 9, 9]
KO = plus_one(list(K))
assert KO == [7, 2, 6, 0, 0]
t_look, t_nine, t_first, t_done, t_left, t_why = (T(c, "Look at the boxes"), T(c, "A nine turns into zero"), T(c, "The first digit", 1),
                                                  T(c, "you are done"), T(c, "Everything further left"), T(c, "Nothing reaches"))
W, GP = 52, 10
x0 = 180 - (5 * (W + GP) - GP) / 2
kx = lambda i: x0 + i * (W + GP)


def bracket(i, j, y, color, label, d):
    a_, b_ = kx(i), kx(j) + W
    return g("fade", d, f'<path d="M{a_:g} {y - 7} v7 H{b_:g} v-7" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round"/>'
             + txt((a_ + b_) / 2, y + 20, label, 14, color, extra=' font-weight="600"'))


ki = [g("fade", t_look - 0.2, f'<path d="M{kx(4) + W:g} 46 H{kx(2):g} m9 -8 l-9 8 l9 8" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        + txt(kx(4) + W, 30, "from the right", 13, LIME, anchor="end", extra=' font-weight="600"'))]
ki.append(g("fade", 0.3, "".join(box(kx(i), 72, v, "on", W, 58, 26) for i, v in enumerate(K[:2]))))
for i, (t) in [(4, t_nine + 0.9), (3, t_nine + 1.3)]:
    ki.append(flip(kx(i), 72, 9, 0, t, W, 58, 26, state="bad"))
ki.append(flip(kx(2), 72, 5, 6, t_first + 1.6, W, 58, 26, state="hit"))
ki.append(g("fade", t_left, "".join(box(kx(i), 72, v, "off", W, 58, 26) for i, v in enumerate(K[:2]))))
ki.append(bracket(3, 4, 148, CORAL, "9 → 0", t_nine + 1.3))
ki.append(bracket(2, 2, 148, LIME, "+1, stop", t_done - 0.2))
ki.append(bracket(0, 1, 148, MUT, "stays", t_left + 0.5))
ki.append(g("up", t_why, f'<rect x="40" y="194" width="280" height="44" rx="10" fill="{P}"/>'
            + code_txt(180, 222, "72599 + 1 = 72600", 16, LW)))
ki.append(caption("Stop at the first digit that is not 9.", t_why + 0.7, y=272))
figs["KeyIdea"] = "\n".join(ki)

# ---------- 12 The walk ----------
c = 12
tw = trace(list(IN))
assert [(s[0], s[3]) for s in tw] == [(3, False), (2, False), (1, True)]
t_at = T(c, "Start at the last")
t_z0 = T(c, "write zero", 0)
t_m0 = T(c, "move left", 0)
t_ag = T(c, "Nine again")
t_z1 = T(c, "write zero", 1)
t_m1 = T(c, "move left", 1)
t_one = T(c, "Now a one")
t_two = T(c, "make it two")
t_stop = T(c, "and stop")
t_four = T(c, "The four is never")
t_ans = T(c, "The answer is")
W, GP = 56, 16
x0 = 180 - (4 * (W + GP) - GP) / 2
wx = lambda i: x0 + i * (W + GP)
wk = [g("fade", 0.3, box(wx(0), 60, 4, "on", W, 64, 30)),
      flip(wx(3), 60, 9, 0, t_z0 + 0.1, W, 64, 30, state="bad"),
      flip(wx(2), 60, 9, 0, t_z1 + 0.1, W, 64, 30, state="bad"),
      flip(wx(1), 60, 1, 2, t_two + 0.3, W, 64, 30, state="hit"),
      g("fade", t_four, box(wx(0), 60, 4, "off", W, 64, 30) + txt(wx(0) + W / 2, 46, "untouched", 13, MUT))]
hops = [(t_m0, W + GP), (t_m1, W + GP)]
wk.append(g("fade", t_at, walk(ptr(wx(1) + W / 2, 134, "i"), hops)))
wk.append(f'<rect class="fade" style="--d:.2s" x="30" y="178" width="300" height="72" rx="12" fill="{P}"/>')
wk.append(swap_text(180, 208, ["index 3 holds 9", "9 becomes 0", "index 2 holds 9", "9 becomes 0", "index 1 holds 1", "1 becomes 2", "return now"],
                    [t_at + 0.3, t_z0 + 0.1, t_ag, t_z1 + 0.1, t_one, t_two - 0.1, t_stop + 0.9], fs=18, final_fill=LIME))
wk.append(swap_text(180, 236, ["is it below 9?", "no: keep going", "is it below 9?", "no: keep going", "is it below 9?", "yes: add one", "the 4 is never touched"],
                    [t_at + 0.3, t_z0 + 0.6, t_ag + 0.3, t_z1 + 0.6, t_one + 0.3, t_two - 0.5, t_stop + 0.9], fs=13, fill=MUT))
wk.append(code_txt(180, 280, "[4, 2, 0, 0]", 18, LIME, cls="pop", d=t_ans + 0.3))
figs["Walk"] = "\n".join(wk)

# ---------- 13 All nines ----------
c = 13
N3 = [9, 9, 9]
assert plus_one(list(N3)) == [1, 0, 0, 0] and len(trace(list(N3))) == 3
t_try = T(c, "Now try")
t_l = T(c, "The last becomes zero")
t_m = T(c, "So does the middle")
t_f = T(c, "So does the first")
t_off = T(c, "run off the left")
t_wait = T(c, "still waiting")
t_put = T(c, "So put a one")
t_ans = T(c, "The answer is")
an = [g("fade", t_try - 0.2, f'<rect x="{wx(0)}" y="60" width="{W}" height="64" rx="8" fill="none" stroke="{MID}" stroke-width="3" stroke-dasharray="6 5"/>')]
for i, t in [(3, t_l), (2, t_m), (1, t_f)]:
    an.append(flip(wx(i), 60, 9, 0, t + 0.6, W, 64, 30, state="bad"))
hops = [(t_m, W + GP), (t_f, W + GP), (t_off, W + GP)]
an.append(g("out", t_put, g("fade", t_l - 0.3, walk(ptr(wx(0) + W / 2, 134, "i", CORAL), hops))))
an.append(g("out", t_put, txt(wx(0) + W / 2, 46, "no box left", 13, CORAL, extra=' font-weight="600"', cls="fade", d=t_off + 0.4)))
chip = f'<circle cx="{wx(0) + W / 2:g}" cy="200" r="17" fill="{LIME}"/>' + code_txt(wx(0) + W / 2, 206, "+1", 15, G)
an.append(g("out", t_put + 0.1, g("pop", t_wait, chip)))
an.append(g("fade", t_put + 0.3, g("drop", t_put + 0.3, box(wx(0), 60, 1, "hit", W, 64, 30))))
an.append(code_txt(180, 244, "[1] + [0, 0, 0]", 18, LW, cls="fade", d=t_put + 0.8))
an.append(caption("999 + 1 = 1000", t_ans + 0.3, y=278, fs=18))
figs["AllNines"] = "\n".join(an)

# ---------- 14 The code ----------
c = 14
src = source_lines("plus_one")
assert len(src) == 7
spots = [(T(c, "Go from the last"), 1, 1), (T(c, "If the digit"), 2, 2), (T(c, "add one and return"), 3, 2),
         (T(c, "Otherwise set it"), 5, 1), (T(c, "If the loop finishes"), 6, 1)]
Y0, LH = 30, 28
cd = []
for k, (t, first, n) in enumerate(spots):
    el = g("fade", t, f'<rect x="14" y="{Y0 + 44 + first * LH - 19}" width="332" height="{n * LH - 2}" rx="5" fill="{MID}"/>')
    cd.append(g("out", spots[k + 1][0] - 0.3, el) if k + 1 < len(spots) else el)
panel = code_window([colorize(l) for l in src], y0=Y0, lh=LH, fs=13).split("\n")
# highlight bars sit between the window and its text
figs["Code"] = "\n".join(panel[:2] + cd + panel[2:])

# ---------- 15 The cost ----------
c = 15
usual, worst = [1] * 100, [9] * 100
v_paper, v_usual, v_worst = len(carry_trace(usual)), len(trace(usual)), len(trace(worst))
assert (v_paper, v_usual, v_worst) == (100, 1, 100)
t_not, t_ten, t_all, t_new = (T(c, "When the last digit"), T(c, "Nine of the ten"), T(c, "All nines"), T(c, "builds one new"))
BW = 328
figs["Cost"] = "\n".join([
    txt(180, 26, "boxes visited, 100 digits", 14, LW, extra=' font-weight="600"', cls="fade", d=0.2),
    txt(16, 60, "paper addition, any input", 13, MUT, anchor="start", cls="fade", d=0.4),
    f'<rect class="grow" style="--d:.5s" x="16" y="68" width="{BW}" height="24" rx="5" fill="{MUT}"/>',
    txt(180, 85, str(v_paper), 14, G, extra=' font-weight="600"', cls="fade", d=1.2),
    txt(16, 128, "stop early, last digit not 9", 13, MUT, anchor="start", cls="fade", d=t_not),
    f'<rect class="grow" style="--d:{t_not + 0.3:.2f}s" x="16" y="136" width="{BW * v_usual / 100:g}" height="24" rx="1.5" fill="{LIME}"/>',
    txt(30, 154, f"{v_usual} box", 15, LIME, anchor="start", extra=' font-weight="600"', cls="fade", d=t_not + 0.8),
    txt(344, 154, "9 of 10 last digits", 13, LIME, anchor="end", cls="fade", d=t_ten),
    txt(16, 196, "stop early, all nines", 13, MUT, anchor="start", cls="fade", d=t_all),
    f'<rect class="grow" style="--d:{t_all + 0.3:.2f}s" x="16" y="204" width="{BW * v_worst / 100:g}" height="24" rx="5" fill="{CORAL}"/>',
    txt(180, 221, str(v_worst), 14, INK, extra=' font-weight="600"', cls="fade", d=t_all + 1.0),
    txt(180, 250, "plus one new list of 101", 13, CORAL, extra=' font-weight="600"', cls="fade", d=t_new),
    caption("Bars drawn to scale.", t_new + 0.6, y=282, color=MUT),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
