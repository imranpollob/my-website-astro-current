"""Generate the rust-structs short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/rust-structs/figures.py src/components/shorts/figures/rust-structs
Code shown on the cards is read from the checked snippets next to this file (the lines between
the [card]/[call] and [end] comments). Animation timings come from the narration's word timings in
public/shorts/rust-structs/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "rust-structs"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]
fake = [1.0]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase):
    """Start time of the first occurrence of phrase in a card's body (card 1 is the cover)."""
    if not CARDS:
        fake[0] += 0.7
        return fake[0] % 9
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    start = 0
    for t in TITLES:
        tw = [norm(w) for w in t.split()]
        if words[:len(tw)] == tw:
            start = len(tw)
    ph = [norm(w) for w in phrase.split()]
    for i in range(start, len(words) - len(ph) + 1):
        if words[i:i + len(ph)] == ph:
            return c["words"][i][0]
    raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")


# ---------- snippets ----------
def snippet(path, tag="card"):
    lines = open(os.path.join(HERE, path)).read().split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// [{tag}]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    part = [l for l in lines[a + 1:b] if not l.endswith("// not shown")]
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    return [l[cut:] for l in part]


def output(name):
    return open(os.path.join(HERE, "examples", name + ".out")).read().rstrip("\n").split("\n")


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def cell(x, y, w, h, v, fill=LW, ink=G, fs=14, stroke=None):
    return rect(x, y, w, h, fill, 5, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, v, fs, ink, code=True, weight=600)


def cap(text, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, text, fs, color, weight=600))


def arrow(d_path, head, d, color=LW, w=2.5, dash=False):
    """head: (x, y, direction) where direction is one of r l u d."""
    x, y, way = head
    pts = dict(r=f"M{x - 8} {y - 6} L{x} {y} L{x - 8} {y + 6}", l=f"M{x + 8} {y - 6} L{x} {y} L{x + 8} {y + 6}",
               d=f"M{x - 6} {y - 8} L{x} {y} L{x + 6} {y - 8}", u=f"M{x - 6} {y + 8} L{x} {y} L{x + 6} {y + 8}")[way]
    a = f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    head_el = g("fade", d + 0.45, f'<path d="{pts}" {a}/>')
    if dash:
        return g("fade", d, f'<path d="{d_path}" {a} stroke-dasharray="6 5"/>') + head_el
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{d_path}" {a}/>' + head_el


TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|//.*$|\b(?:fn|let|mut|struct|impl|self|Self)\b|\w+|\s+|.')
KEYS = ("fn", "let", "mut", "struct", "impl", "self", "Self")


def colour_line(line, bad=False):
    parts = []
    for tok in TOKEN.findall(line):
        if bad:
            col = CORAL
        elif tok[0] == '"' or tok.startswith("//"):
            col = MUT
        elif tok in KEYS:
            col = LIME
        else:
            col = LW
        if parts and tok.isspace():
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        elif parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


def code(lines, y0=6, lh=19, fs=13, d0=0.15, marks=(), bad=(), dots=False, late=(), swap=()):
    """A code window. marks: (line index, t_in, t_out or None, colour) highlight bars.
    bad: (line index, time) turns a line coral from that time. late: (line index, time) shows a line late.
    swap: (line index, time, new line) replaces a line with another one, in coral, from that time."""
    top = 30 if dots else 10
    h = top + len(lines) * lh + 8
    out = [rect(8, y0, 344, h, P, 12, MID)]
    if dots:
        out.append(f'<circle cx="26" cy="{y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 15}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 15}" r="4" fill="{LIME}"/>')
    base = y0 + top + 13
    for i, t_in, t_out, col in marks:
        assert 0 <= i < len(lines), (i, lines)
        bar = rect(14, base + i * lh - 14, 332, lh, col, 4)
        out.append(during(t_in, t_out, bar) if t_out is not None else g("fade", t_in, bar))
    badmap, latemap = dict(bad), dict(late)
    for i, line in enumerate(lines):
        ind = len(line) - len(line.lstrip())
        x, y = 22 + ind * 5, base + i * lh
        if not line.strip():
            continue
        assert x + len(line.lstrip()) * fs * 0.6 <= 348, line
        t = f'<text class="code" x="{x}" y="{y}" font-size="{fs}" fill="{LW}">{colour_line(line.lstrip())}</text>'
        if i in badmap:
            red = f'<text class="code" x="{x}" y="{y}" font-size="{fs}" fill="{CORAL}">{colour_line(line.lstrip(), True)}</text>'
            t = g("out", badmap[i], t) + g("fade", badmap[i], red)
        for j, at, new in swap:
            if j == i:
                red = f'<text class="code" x="{x}" y="{y}" font-size="{fs}" fill="{CORAL}">{colour_line(new, True)}</text>'
                t = g("out", at, t) + g("fade", at + 0.35, red)
        out.append(g("fade", latemap.get(i, d0 + 0.08 * i), t))
    return "\n".join(out)


def error_box(y, lines, d, h=None, shake=True):
    h = h or 18 * len(lines) + 16
    body = rect(8, y, 344, h, P, 10, CORAL)
    for i, s in enumerate(lines):
        body += txt(20, y + 22 + 18 * i, s, 13, CORAL if i == 0 else LW, "start", code=True)
    return g("fade", d, g("shake", d, body) if shake else body)


def out_panel(x, y, w, h, label="output"):
    return rect(x, y, w, h, P, 8, MID) + txt(x + 10, y + 16, label, 12, MUT, "start")


def form(x, y, w, name=None, rh=28, gap=4, lw=68):
    """An empty struct value: a name above two labelled boxes (owner, balance)."""
    s = rect(x, y, w, 2 * rh + gap + 12, P, 10, MID)
    for i, lab in enumerate(("owner", "balance")):
        yy = y + 6 + i * (rh + gap)
        s += txt(x + 8, yy + rh / 2 + 4.5, lab, 12, MUT, "start", code=True)
        s += rect(x + lw, yy, w - lw - 6, rh, MID, 5)
    if name:
        s += txt(x + w / 2, y - 7, name, 14, LW, code=True, weight=600)
    return s


def val(x, y, w, i, v, rh=28, gap=4, lw=68, fill=LW, ink=G):
    """The value inside box i of a form drawn at (x, y, w)."""
    return cell(x + lw, y + 6 + i * (rh + gap), w - lw - 6, rh, v, fill, ink)


def ring(x, y, w, i, rh=28, gap=4, lw=68, color=LIME):
    return rect(x + lw - 3, y + 3 + i * (rh + gap), w - lw, rh + 6, "none", 7, color, 3)


figs = {}

# ---------- cover: one value, three ways in ----------
chips = [("&self", "looks", LIME, 56), ("&mut self", "changes", LW, 126), ("self", "takes", CORAL, 196)]
parts = [g("fade", 0.1, txt(90, 88, "Wallet", 18, LW, code=True, weight=600)),
         g("up", 0.2, form(14, 100, 152) + val(14, 100, 152, 0, '"Ana"') + val(14, 100, 152, 1, "50"))]
for k, (sig, verb, col, y) in enumerate(chips):
    d = 0.7 + 0.35 * k
    parts.append(g("up", d, rect(218, y, 130, 50, P, 10, col) + txt(283, y + 21, sig, 15, col, code=True, weight=600) + txt(283, y + 41, verb, 13, LW)))
    ty = [114, 138, 162][k]
    parts.append(arrow(f"M214 {y + 25} C194 {y + 25} 196 {ty} 174 {ty}", (171, ty, "l"), d + 0.2, col, 3))
parts.append(cap("Data in a struct, methods beside it", 2.0, 278, LW, 16))
figs["Cover"] = "\n".join(parts)

# ---------- card 2: the hook ----------
src = snippet("fail/hook.rs") + snippet("fail/hook.rs", "call")
t_make, t_call, t_ask, t_no, t_why = T(2, "We make a wallet"), T(2, "We call its"), T(2, "Then we ask"), T(2, "Rust refuses"), T(2, "Why")
chip = lambda x, label, v, col: rect(x, 196, 108, 52, P, 10, col) + txt(x + 54, 215, label, 13, MUT, code=True) + txt(x + 54, 239, v, 17, col, code=True, weight=600)
figs["WontCompile"] = "\n".join([
    code(src, marks=[(5, t_make, t_call, MID), (6, t_call, t_ask, MID), (7, t_ask, None, MID)], bad=[(7, t_no)]),
    g("pop", t_make + 0.2, chip(14, "w.balance", "50", LW)),
    g("pop", t_call + 0.4, chip(130, "cash", "50", LIME)),
    g("pop", t_ask + 0.3, rect(246, 196, 108, 52, P, 10, CORAL) + txt(300, 215, "w.balance", 13, MUT, code=True) + txt(300, 240, "?", 20, CORAL, weight=600)),
    g("fade", t_no, g("shake", t_no, rect(60, 258, 240, 30, P, 8, CORAL) + txt(180, 278, "error[E0382]", 14, CORAL, code=True, weight=600))),
])

# ---------- card 4: define and fill the form ----------
src = snippet("examples/define.rs") + snippet("examples/define.rs", "call")
assert output("define") == ["Ana 50"]
t_blank, t_boxes, t_fill, t_dot, t_own = T(4, "the blank form"), T(4, "which boxes exist"), T(4, "Each value you make"), T(4, "A dot reads"), T(4, "Here the owner")
FY = 204
figs["StructForm"] = "\n".join([
    code(src, lh=19, marks=[(0, t_blank, t_boxes, MID), (1, t_boxes, t_fill, MID), (2, t_boxes, t_fill, MID), (4, t_fill, t_dot, MID), (5, t_fill, t_dot, MID), (6, t_fill, t_dot, MID), (8, t_dot, t_own, MID), (1, t_own, None, MID)]),
    g("up", t_blank, form(14, FY, 206, rh=30)),
    g("pop", t_fill + 0.3, val(14, FY, 206, 0, '"Ana"', rh=30)),
    g("pop", t_fill + 0.8, val(14, FY, 206, 1, "50", rh=30)),
    during(t_dot, t_dot + 0.8, ring(14, FY, 206, 0, rh=30)),
    during(t_dot + 0.8, t_own, ring(14, FY, 206, 1, rh=30)),
    g("fade", t_dot, out_panel(232, FY, 120, 74)),
    g("pop", t_dot + 0.8, txt(292, FY + 49, output("define")[0], 15, LIME, code=True, weight=600)),
    g("fade", t_own, ring(14, FY, 206, 0, rh=30)),
    g("fade", t_own + 0.4, txt(117, 295, "a String: the wallet owns it", 12, LIME)),
])

# ---------- card 5: field init shorthand ----------
src = snippet("examples/shorthand.rs")
assert output("shorthand") == ["Ana 0"]
t_build, t_same, t_once, t_goes, t_name = T(5, "A function can build"), T(5, "the same name"), T(5, "just once"), T(5, "goes straight into"), T(5, "field init shorthand")
FY = 196
figs["FieldShorthand"] = "\n".join([
    code(src, lh=20, marks=[(0, t_same, t_once, MID), (2, t_once, None, MID)]),
    g("fade", t_build, form(150, FY, 196) + txt(248, FY - 8, "the new Wallet", 12, MUT)),
    g("fade", t_same, txt(62, FY - 8, "variable owner", 12, LIME) + rect(14, FY + 6, 96, 28, "none", 6, MUT, 1.5, True)),
    during(t_same, t_goes, cell(14, FY + 6, 96, 28, '"Ana"', LIME)),
    g("fade", t_same + 0.3, ring(150, FY, 196, 0)),
    g("fade", t_goes + 0.9, txt(62, FY + 25, "moved in", 12, MUT)),
    g("fade", t_goes, g("move", t_goes, val(150, FY, 196, 0, '"Ana"', fill=LIME), ";--dx:-204px;--dy:0px")),
    g("pop", t_goes + 0.8, val(150, FY, 196, 1, "0")),
    g("up", t_once, rect(30, 272, 140, 24, P, 6, CORAL) + txt(100, 289, "owner: owner", 13, MUT, code=True) + f'<path d="M50 285 H150" stroke="{CORAL}" stroke-width="2"/>'),
    g("up", t_once + 0.5, rect(190, 272, 140, 24, P, 6, LIME) + txt(260, 289, "owner", 13, LIME, code=True, weight=600)),
])

# ---------- card 6: struct update syntax ----------
src = snippet("examples/update.rs")
assert output("update") == ["Bo 50", "Ana"]
t_old, t_write, t_dots, t_bo, t_fifty, t_name = T(6, "like an old one"), T(6, "Write the boxes"), T(6, "Then two dots"), T(6, "Here Bo"), T(6, "the balance of fifty"), T(6, "struct update syntax")
FY = 196
figs["UpdateSyntax"] = "\n".join([
    code(src, lh=19, marks=[(0, t_old, t_write, MID), (2, t_write, t_dots, MID), (3, t_dots, t_name, MID), (5, t_name, None, MID)]),
    g("fade", t_old, form(10, FY, 160, "a", lw=62) + val(10, FY, 160, 0, '"Ana"', lw=62) + val(10, FY, 160, 1, "50", lw=62)),
    g("fade", t_write, form(190, FY, 160, "b", lw=62)),
    g("pop", t_write + 0.4, val(190, FY, 160, 0, '"Bo"', lw=62, fill=LIME)),
    g("fade", t_dots, g("move", t_dots + 0.3, val(190, FY, 160, 1, "50", lw=62, fill=LIME), ";--dx:-180px;--dy:0px")),
    g("fade", t_fifty + 0.4, txt(180, 288, "number copied: a is still whole", 14, LIME, weight=600)),
])

# ---------- card 7: update syntax moves a String ----------
src = snippet("fail/update_moved.rs")
t_only, t_taken, t_moves, t_read, t_bal = T(7, "only the balance"), T(7, "the name is taken"), T(7, "it moves"), T(7, "Reading the old name"), T(7, "The old balance")
FY = 100
figs["UpdateMoves"] = "\n".join([
    code(src, lh=19, marks=[(1, t_only, t_read, MID)], bad=[(2, t_read)]),
    g("fade", 0.3, form(10, FY, 160, lw=66) + val(10, FY, 160, 1, "50", lw=66) + txt(90, FY + 90, "a", 14, LW, code=True, weight=600)),
    g("out", t_taken + 0.5, val(10, FY, 160, 0, '"Ana"', lw=66)),
    g("fade", 0.3, form(190, FY, 160, lw=66) + txt(270, FY + 90, "b", 14, LW, code=True, weight=600)),
    g("pop", t_only, val(190, FY, 160, 1, "0", lw=66, fill=LIME)),
    g("fade", t_taken, g("move", t_taken + 0.3, val(190, FY, 160, 0, '"Ana"', lw=66, fill=LIME), ";--dx:-180px;--dy:0px")),
    g("fade", t_moves + 0.4, rect(72, FY + 6, 92, 28, "none", 5, CORAL, 1.5, True) + txt(118, FY + 25, "moved", 13, CORAL, weight=600)),
    error_box(198, ["error[E0382]: borrow of moved value:", "`a.owner`"], t_read + 0.3, 50),
    g("fade", t_bal + 0.3, ring(10, FY, 160, 1, lw=66)),
    g("pop", t_bal + 0.6, txt(180, 274, "a.balance still reads: 50", 14, LIME, code=True, weight=600)),
])

# ---------- card 8: tuple structs and a unit struct ----------
src = snippet("examples/tuple.rs") + snippet("examples/tuple.rs", "call")
assert output("tuple") == ["100 m in 12 s"]
t_tuple, t_one, t_diff, t_swap, t_fail, t_unit = T(8, "A tuple struct"), T(8, "each hold one number"), T(8, "different types"), T(8, "Swap them"), T(8, "the build fails"), T(8, "A unit struct")
box = lambda x, name, v, col: rect(x, 166, 156, 34, P, 8, col) + txt(x + 12, 188, name, 13, col, "start", code=True, weight=600) + cell(x + 100, 171, 48, 24, v, LW, G, 13)
slot = lambda x, name: rect(x, 204, 156, 22, "none", 6, MUT, 1.5, True) + txt(x + 78, 220, name, 12, MUT, code=True)
swapped = snippet("fail/swapped.rs", "call")
assert swapped == ["run(t, d);"]
figs["TupleStructs"] = "\n".join([
    code(src, lh=19, marks=[(0, t_tuple, t_swap, MID), (1, t_tuple, t_swap, MID), (6, t_swap, t_unit, MID), (2, t_unit, None, MID)], swap=[(6, t_swap, swapped[0])]),
    g("fade", t_one, slot(14, "first: Meters") + slot(190, "second: Seconds")),
    during(t_one, t_swap, box(14, "Meters", "100", LW)),
    during(t_one + 0.3, t_swap, box(190, "Seconds", "12", LIME)),
    g("fade", t_swap, g("move", t_swap + 0.1, box(14, "Seconds", "12", CORAL), ";--dx:176px;--dy:0px")),
    g("fade", t_swap, g("move", t_swap + 0.1, box(190, "Meters", "100", CORAL), ";--dx:-176px;--dy:0px")),
    g("fade", t_fail, g("shake", t_fail, txt(180, 244, "error[E0308]", 13, CORAL, code=True, weight=600) + txt(180, 261, "expected `Meters`, found `Seconds`", 13, LW, code=True))),
    g("up", t_unit, rect(60, 270, 240, 26, P, 8, LIME) + txt(180, 288, "Reset: a name, no data", 14, LIME, weight=600)),
])

# ---------- card 9: an impl block and a method ----------
src = snippet("examples/method.rs") + snippet("examples/method.rs", "call")
assert output("method")[0] == "true"
t_impl, t_in, t_self, t_dot, t_ask, t_hold, t_true = T(9, "Write impl"), T(9, "Functions inside"), T(9, "takes self first"), T(9, "value before the dot"), T(9, "is asked"), T(9, "It holds fifty"), T(9, "answer is true")
figs["ImplBlock"] = "\n".join([
    code(src, lh=20, marks=[(0, t_impl, t_self, MID), (1, t_self, t_dot, MID), (5, t_dot, t_hold, MID), (2, t_hold, None, MID)]),
    g("fade", 0.4, txt(75, 168, "w", 15, LW, code=True, weight=600) + form(8, 176, 136, lw=64) + val(8, 176, 136, 0, '"Ana"', lw=64) + val(8, 176, 136, 1, "50", lw=64)),
    g("up", t_self, rect(226, 176, 126, 72, P, 10, LIME) + txt(289, 198, "inside can_pay", 12, MUT)),
    arrow("M148 196 C180 196 190 196 222 196", (224, 196, "r"), t_dot, LIME, 3),
    g("pop", t_dot + 0.3, txt(186, 188, "self", 13, LIME, code=True, weight=600)),
    g("pop", t_ask, txt(289, 219, "cost = 20", 13, LW, code=True)),
    g("pop", t_hold, txt(289, 240, "50 >= 20", 14, LIME, code=True, weight=600)),
    g("pop", t_true, rect(226, 256, 126, 34, P, 8, LIME) + txt(289, 279, output("method")[0], 17, LIME, code=True, weight=600)),
    g("fade", t_true, txt(210, 279, "prints", 13, MUT, "end")),
])

# ---------- card 10: &self borrows ----------
sig = [l for l in snippet("examples/method.rs") if "fn can_pay" in l][0].strip()
sig = sig.rstrip(" {")
src = [sig] + snippet("examples/autoref.rs")
assert output("autoref")[0] == "true true 50"
t_amp, t_part, t_nowrite, t_adds, t_both, t_yours = T(10, "Write self with"), T(10, "shared borrow"), T(10, "You do not write"), T(10, "Rust adds it"), T(10, "Both of these lines"), T(10, "still yours")
figs["SharedSelf"] = "\n".join([
    code(src, lh=20, marks=[(0, t_amp, t_nowrite, MID), (1, t_nowrite, t_both, MID), (2, t_adds, t_both, MID), (1, t_both, t_yours, MID), (2, t_both, t_yours, MID), (3, t_yours, None, MID)]),
    g("fade", 0.4, txt(75, 140, "w owns", 13, LW, weight=600) + form(8, 148, 136, lw=64) + val(8, 148, 136, 0, '"Ana"', lw=64) + val(8, 148, 136, 1, "50", lw=64)),
    g("pop", t_part, rect(232, 156, 120, 54, P, 10, LIME) + txt(292, 178, "self", 15, LIME, code=True, weight=600) + txt(292, 198, "a borrow", 13, LW)),
    arrow("M228 184 H152", (150, 184, "l"), t_part + 0.3, LIME, 3, dash=True),
    g("fade", t_part + 0.6, txt(190, 175, "reads", 12, LIME)),
    g("pop", t_adds, rect(96, 228, 168, 26, P, 6, LIME) + txt(180, 246, "w  becomes  &w", 13, LIME, code=True, weight=600)),
    g("fade", t_both, out_panel(8, 260, 344, 34)),
    g("pop", t_both + 0.4, txt(200, 282, output("autoref")[0], 15, LIME, code=True, weight=600)),
    g("fade", t_yours, rect(5, 145, 142, 78, "none", 12, LIME, 3)),
])

# ---------- card 11: &mut self changes ----------
src = snippet("examples/deposit.rs") + snippet("examples/deposit.rs", "call")
assert output("deposit")[0] == "80"
t_mut, t_change, t_add, t_eighty, t_decl, t_fail = T(11, "borrows the value"), T(11, "may change it"), T(11, "Deposit adds"), T(11, "becomes eighty"), T(11, "declared mutable"), T(11, "the build fails")
figs["MutableSelf"] = "\n".join([
    code(src, lh=19, marks=[(1, t_mut, t_add, MID), (6, t_add, t_eighty, MID), (2, t_add + 0.5, t_eighty, MID), (7, t_eighty, t_decl, MID), (5, t_decl, None, MID)]),
    g("fade", 0.4, txt(14, 215, "w", 15, LW, "start", code=True, weight=600) + rect(34, 192, 150, 40, P, 10, MID) + txt(44, 217, "balance", 12, MUT, "start", code=True) + rect(108, 198, 68, 28, MID, 5)),
    g("out", t_eighty, g("fade", 0.6, cell(108, 198, 68, 28, "50"))),
    g("pop", t_eighty, cell(108, 198, 68, 28, output("deposit")[0], LIME)),
    g("pop", t_change, rect(228, 192, 124, 40, P, 10, LIME) + txt(290, 217, "&mut self", 14, LIME, code=True, weight=600)),
    arrow("M224 212 H190", (188, 212, "l"), t_change + 0.2, LIME, 3),
    g("pop", t_add + 0.3, txt(206, 205, "+30", 13, LIME, code=True, weight=600)),
    g("fade", t_fail, txt(14, 244, "without mut:", 13, MUT, "start")),
    error_box(249, ["error[E0596]: cannot borrow `w` as", "mutable, as it is not declared as mutable"], t_fail, 47),
])

# ---------- card 12: self takes ----------
src = snippet("examples/close.rs") + snippet("examples/close.rs", "call")
assert output("close") == ["Ana", "50"]
t_no, t_move, t_close, t_cash, t_drop, t_use = T(12, "no ampersand"), T(12, "This is a move"), T(12, "Close takes"), T(12, "hands back the cash"), T(12, "is dropped"), T(12, "Use it when")
FY = 180
figs["PlainSelf"] = "\n".join([
    code(src, lh=19, marks=[(1, t_no, t_close, MID), (5, t_close, t_cash, MID), (2, t_cash, t_drop, MID), (3, t_drop, t_use, MID)]),
    g("fade", 0.3, txt(78, FY - 4, "w", 14, LW, code=True, weight=600)),
    during(0.4, t_close + 0.3, form(10, FY, 136, lw=64) + val(10, FY, 136, 0, '"Ana"', lw=64) + val(10, FY, 136, 1, "50", lw=64)),
    g("fade", t_close + 0.4, rect(10, FY, 136, 72, "none", 10, CORAL, 1.5, True) + txt(78, FY + 41, "moved", 14, CORAL, weight=600)),
    g("fade", t_move, txt(283, FY - 4, "inside close", 12, MUT) + rect(214, FY, 138, 72, "none", 10, LIME, 2, True)),
    arrow("M152 216 H208", (210, 216, "r"), t_close, LIME, 3),
    g("out", t_drop + 0.3, g("fade", t_close + 0.3, g("move", t_close + 0.3, form(214, FY, 138, lw=64) + val(214, FY, 138, 0, '"Ana"', lw=64) + val(214, FY, 138, 1, "50", lw=64), ";--dx:-204px;--dy:0px"))),
    g("pop", t_cash + 0.3, rect(40, 262, 130, 30, P, 8, LIME) + txt(105, 282, "cash = 50", 14, LIME, code=True, weight=600)),
    g("fade", t_drop + 0.5, txt(283, FY + 41, "dropped", 14, CORAL, weight=600)),
])

# ---------- card 13: the wallet is gone ----------
src = snippet("fail/hook.rs") + snippet("fail/hook.rs", "call")
t_moved, t_next, t_even, t_first, t_borrow = T(13, "Close moved"), T(13, "the next line"), T(13, "even the number"), T(13, "Read what you need"), T(13, "borrow instead")
figs["WalletGone"] = "\n".join([
    code(src, lh=19, marks=[(1, t_moved, t_next, MID), (6, t_moved + 0.4, t_next, MID), (7, t_next, None, MID)], bad=[(7, t_next)]),
    error_box(184, ["error[E0382]: borrow of moved value: `w`", "note: `Wallet::close` takes ownership of", "the receiver `self`, which moves `w`"], t_even, 66),
    g("up", t_first, rect(8, 258, 168, 32, P, 8, LIME) + txt(92, 279, "✓ read it first", 14, LIME, weight=600)),
    g("up", t_borrow, rect(184, 258, 168, 32, P, 8, LIME) + txt(268, 279, "✓ or take &self", 14, LIME, weight=600)),
])

# ---------- card 14: new and Self ----------
src = snippet("examples/new.rs") + snippet("examples/new.rs", "call")
assert output("new") == ["Ana 0"]
t_without, t_assoc, t_colons, t_habit, t_self = T(14, "without self"), T(14, "an associated function"), T(14, "with two colons"), T(14, "only a habit"), T(14, "capital Self")
FY = 210
figs["NewFunction"] = "\n".join([
    code(src, lh=19, marks=[(1, t_without, t_colons, MID), (8, t_colons, t_habit, MID), (1, t_habit, t_self, MID), (1, t_self, None, MID), (2, t_self + 0.3, None, MID)]),
    g("up", t_assoc, rect(8, 224, 92, 44, P, 10, LW) + txt(54, 243, "Wallet", 14, LW, code=True, weight=600) + txt(54, 261, "the type", 12, MUT)),
    arrow("M104 246 H176", (178, 246, "r"), t_colons, LIME, 3),
    g("pop", t_colons, txt(140, 236, "::new", 14, LIME, code=True, weight=600)),
    g("fade", t_colons + 0.5, form(184, FY, 168, lw=66)),
    g("pop", t_colons + 0.8, val(184, FY, 168, 0, '"Ana"', lw=66)),
    g("pop", t_colons + 1.1, val(184, FY, 168, 1, "0", lw=66)),
    g("pop", t_self, txt(100, 291, "Self = Wallet", 14, LIME, code=True, weight=600)),
])

# ---------- card 15: derive(Debug) ----------
src = snippet("examples/debug.rs") + snippet("examples/debug.rs", "call")
assert output("debug")[0] == 'Wallet { owner: "Ana", balance: 50 }'
t_fails, t_guess, t_put, t_colon, t_every, t_traits = T(15, "fails at first"), T(15, "does not guess"), T(15, "Put derive"), T(15, "a colon and question mark"), T(15, "prints every field"), T(15, "Traits like")
figs["DeriveDebug"] = "\n".join([
    code(src, lh=20, marks=[(5, t_fails, t_put, MID), (0, t_put, t_colon, MID), (5, t_colon, None, MID)], late=[(0, t_put)]),
    during(t_fails, t_put, error_box(160, ["error[E0277]: `Wallet` doesn't", "implement `Debug`"], t_fails, 52)),
    g("pop", t_put + 0.4, txt(180, 164, "the compiler writes the printing code", 13, LIME)),
    g("fade", t_colon, out_panel(8, 180, 344, 60)),
    g("pop", t_every, txt(180, 222, output("debug")[0], 13, LIME, code=True, weight=600)),
    g("fade", t_traits, txt(180, 272, "Debug is a trait: Part 15", 14, MUT)),
])

# ---------- card 16: the walk ----------
src = snippet("examples/walk.rs")
assert output("walk") == ["true", 'Wallet { owner: "Ana", balance: 30 }', "30"]
s0, s1, s2, s3, s4, s5 = T(16, "New makes"), T(16, "Deposit changes"), T(16, "Can pay looks"), T(16, "Debug printing"), T(16, "Then close takes"), T(16, "After that")
steps = [s0, s1, s2, s3, s4, s5]
FY = 156
badge = lambda s, col: rect(190, 166, 162, 44, P, 10, col) + txt(271, 193, s, 14, col, code=True, weight=600)
marks = [(k, t, steps[k + 1] if k < 5 else None, MID) for k, t in enumerate(steps)]
figs["WalkWallet"] = "\n".join([
    code(src, lh=19, marks=marks),
    g("fade", s0, txt(16, FY + 41, "w", 15, LW, "start", code=True, weight=600)),
    g("out", s4 + 0.4, g("fade", s0 + 0.3, form(32, FY, 146, lw=64) + val(32, FY, 146, 0, '"Ana"', lw=64))),
    g("out", s1 + 0.6, g("fade", s0 + 0.3, val(32, FY, 146, 1, "0", lw=64))),
    g("out", s4 + 0.4, g("pop", s1 + 0.6, val(32, FY, 146, 1, "30", lw=64, fill=LIME))),
    g("fade", s4 + 0.5, rect(32, FY, 146, 72, "none", 10, CORAL, 1.5, True) + txt(105, FY + 41, "moved", 14, CORAL, weight=600)),
    during(s0, s1, badge("new: no self", LW)),
    during(s1, s2, badge("&mut self", LIME)),
    during(s2, s3, badge("&self", LIME)),
    during(s3, s4, badge("print borrows", LIME)),
    g("fade", s4, badge("self: takes w", CORAL)),
    g("pop", s5, txt(271, 224, "cash = 30", 14, LIME, code=True, weight=600)),
    g("fade", s2, out_panel(8, 230, 344, 66)),
    g("pop", s2 + 0.4, txt(20, 262, output("walk")[0], 13, LW, "start", code=True)),
    g("pop", s3 + 0.3, txt(20, 276, output("walk")[1], 13, LW, "start", code=True)),
    g("pop", s5 + 0.4, txt(20, 290, output("walk")[2], 13, LIME, "start", code=True, weight=600)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures")
