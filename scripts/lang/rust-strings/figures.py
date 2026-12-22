"""Generate the rust-strings short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/rust-strings/figures.py src/components/shorts/figures/rust-strings
Code shown on the cards is read from the checked snippets next to this file (the lines between
the [card]/[call] and [end] comments). Animation timings come from the narration's word timings in
public/shorts/rust-strings/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "rust-strings"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase):
    """Start time of the first occurrence of phrase in a card's body (card 1 is the cover)."""
    if not CARDS:
        return 1.0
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


def cell(x, y, w, h, v, fill=LW, ink=G, fs=15, stroke=None):
    return rect(x, y, w, h, fill, 5, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, v, fs, ink, code=True, weight=600)


def cap(text, d, y=282, color=LIME, fs=15):
    return g("fade", d, txt(180, y, text, fs, color, weight=600))


def arrow(d_path, head, d, color=LW, w=2.5):
    """head: (x, y, direction) where direction is one of r l u d."""
    x, y, way = head
    pts = dict(r=f"M{x - 8} {y - 6} L{x} {y} L{x - 8} {y + 6}", l=f"M{x + 8} {y - 6} L{x} {y} L{x + 8} {y + 6}",
               d=f"M{x - 6} {y - 8} L{x} {y} L{x + 6} {y - 8}", u=f"M{x - 6} {y + 8} L{x} {y} L{x + 6} {y + 8}")[way]
    a = f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{d_path}" {a}/>'
            + g("fade", d + 0.45, f'<path d="{pts}" {a}/>'))


TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)\'|//.*$|\b(?:fn|let|mut|for|in)\b|\w+|\s+|.')


def colour_line(line, bad=False):
    parts = []
    for tok in TOKEN.findall(line):
        if bad:
            col = CORAL
        elif tok[0] in "\"'" or tok.startswith("//"):
            col = MUT
        elif tok in ("fn", "let", "mut", "for", "in"):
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


def code(lines, y0=8, lh=19, fs=13, d0=0.15, marks=(), bad=(), dots=True):
    """A code window. marks: (line index, t_in, t_out or None, colour) highlight bars.
    bad: (line index, time) turns a line coral from that time."""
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
    badmap = dict(bad)
    for i, line in enumerate(lines):
        ind = len(line) - len(line.lstrip())
        x, y = 22 + ind * 4, base + i * lh
        if not line.strip():
            continue
        t = f'<text class="code" x="{x}" y="{y}" font-size="{fs}" fill="{LW}">{colour_line(line.lstrip())}</text>'
        if i in badmap:
            red = f'<text class="code" x="{x}" y="{y}" font-size="{fs}" fill="{CORAL}">{colour_line(line.lstrip(), True)}</text>'
            t = g("out", badmap[i], t) + g("fade", badmap[i], red)
        out.append(g("fade", d0 + 0.08 * i, t))
    return "\n".join(out)


def error_box(y, lines, d, h=None):
    h = h or 18 * len(lines) + 16
    body = rect(8, y, 344, h, P, 10, CORAL)
    for i, s in enumerate(lines):
        body += txt(20, y + 22 + 18 * i, s, 12, CORAL if i == 0 else LW, "start", code=True)
    return g("fade", d, g("shake", d, body))


def out_panel(x, y, w, h, label="output"):
    return rect(x, y, w, h, P, 8, MID) + txt(x + 10, y + 16, label, 12, MUT, "start")


figs = {}

# ---------- cover: an owned row of letters, and a frame that only looks ----------
word = "hello world"
cells = "".join(cell(26 + i * 28, 72, 26, 36, "" if ch == " " else ch, LW if ch != " " else MID) for i, ch in enumerate(word))
figs["Cover"] = "\n".join([
    g("fade", 0.1, txt(26, 56, "String owns the text", 15, LW, "start", weight=600)),
    g("up", 0.2, cells),
    g("pop", 0.9, rect(26 + 6 * 28 - 4, 66, 5 * 28 + 6, 48, "none", 8, LIME, 3.5)),
    arrow("M260 196 V126", (260, 122, "u"), 1.2, LIME, 3),
    g("up", 1.2, rect(180, 198, 160, 46, P, 10, LIME) + txt(260, 227, "&str looks", 17, LIME, code=True, weight=600)),
    cap("One owns. One looks.", 1.7, 278, LW, 17),
])

# ---------- card 2: the call that will not compile ----------
hook = snippet("fail/hook.rs")
t_name, t_no, t_str = T(2, "We pass a name"), T(2, "types do not match"), T(2, "Is quoted text")
figs["WontCompile"] = "\n".join([
    code(hook, marks=[(0, T(2, "asks for a reference"), t_name, MID), (5, t_name, None, MID)], bad=[(5, t_no)]),
    error_box(186, ["error[E0308]: mismatched types", "expected `&String`, found `&str`"], t_no, 52),
    cap("Quoted text is not a String?", t_str, 272, LIME),
])

# ---------- card 4: a String is pointer, length, capacity plus heap bytes ----------
src = snippet("examples/owner.rs")
assert output("owner") == ["length 5, capacity 5", "hello world", "length 11, capacity 11"]
t_own, t_heap, t_ptr, t_len, t_cap = T(4, "your own notebook"), T(4, "lives on the heap"), T(4, "a pointer"), T(4, "a length"), T(4, "a capacity")
t_grow, t_drop = T(4, "it can grow"), T(4, "the text goes too")
CW = 19.6
heap = [txt(130, 142, "heap", 12, MUT, "start")]
first = "".join(cell(130 + i * CW, 150, 18, 30, ch, LW, G, 14) for i, ch in enumerate("hello"))
more = "".join(cell(130 + (5 + i) * CW, 150, 18, 30, ch, LIME, G, 14) for i, ch in enumerate("\u00b7world"))
field = lambda y, name, extra: rect(14, y, 90, 26, MID, 5) + txt(20, y + 18, name, 13, MUT, "start") + extra
figs["OwnsText"] = "\n".join([
    code(src, marks=[(1, t_grow, None, MID)]),
    g("fade", t_own, txt(14, 120, "s (the owner)", 13, LW, "start", weight=600)),
    g("pop", t_ptr, field(128, "ptr", "")),
    g("pop", t_len, field(158, "len", during(t_len, t_grow, txt(96, 176, "5", 14, LW, "end", code=True)) + g("fade", t_grow + 0.35, txt(96, 176, "11", 14, LIME, "end", code=True)))),
    g("pop", t_cap, field(188, "cap", during(t_cap, t_grow, txt(96, 206, "5", 14, LW, "end", code=True)) + g("fade", t_grow + 0.35, txt(96, 206, "11", 14, LIME, "end", code=True)))),
    g("fade", t_heap, "".join(heap) + first),
    arrow("M104 141 C116 141 118 165 126 165", (129, 165, "r"), t_ptr + 0.2),
    g("pop", t_grow, more),
    g("fade", t_drop, f'<path d="M14 224 v8 H348 v-8" fill="none" stroke="{LIME}" stroke-width="2.5"/>' + txt(180, 252, "s goes out of scope: both are freed", 13, LW)),
    cap("Owns it, so it can grow.", t_drop + 0.5, 282),
])

# ---------- card 5: two slices into one String ----------
src = snippet("examples/view.rs")
word = "hello world"
CW, X0 = 29, 21
t_view, t_frame, t_start, t_copy, t_owns = T(5, "a view into text"), T(5, "a frame"), T(5, "a starting point"), T(5, "Nothing is copied"), T(5, "still owns")
cells = "".join(cell(X0 + i * CW, 150, 27, 30, "" if ch == " " else ch, MID if ch == " " else LW) for i, ch in enumerate(word))
nums = "".join(txt(X0 + i * CW + 13.5, 196, str(i), 12, MUT, code=True) for i in range(len(word)))


def view_box(x, name, start, d):
    return g("up", d, rect(x, 214, 130, 48, P, 8, LIME) + txt(x + 65, 234, name, 14, LIME, code=True, weight=600)
             + txt(x + 65, 253, f"start {start}, len 5", 12, LW))


figs["BorrowsPart"] = "\n".join([
    code(src, marks=[(1, t_frame, t_copy, MID), (2, t_copy, None, MID)]),
    g("fade", t_view, txt(X0, 142, "s owns", 13, LW, "start", weight=600) + cells + nums),
    g("pop", t_frame, rect(X0 - 3, 146, 5 * CW + 4, 38, "none", 7, LIME, 3)),
    view_box(X0, "hello", 0, t_start),
    g("pop", t_copy, rect(X0 + 6 * CW - 3, 146, 5 * CW + 4, 38, "none", 7, LIME, 3)),
    view_box(X0 + 6 * CW - 3, "world", 6, t_copy + 0.2),
    cap("No copy. s still owns it all.", t_owns, 284),
])

# ---------- card 6: a literal lives in the program ----------
src = snippet("examples/literal.rs")
assert output("literal") == ["hello"]
t_built, t_point, t_copy, t_run, t_static = T(6, "built into the program"), T(6, "pointing at it"), T(6, "So it stays"), T(6, "the whole run"), T(6, "static lifetime")
letters = "".join(cell(196 + i * 29, 186, 27, 30, ch) for i, ch in enumerate("hello"))
var = lambda y, name: rect(16, y, 76, 28, MID, 6, LIME) + txt(54, y + 19, name, 14, LW, code=True, weight=600)
figs["NeverExpires"] = "\n".join([
    code(src, lh=18, y0=6, dots=False, marks=[(2, t_point, t_copy, MID), (3, t_copy, t_run, MID), (4, t_run, t_run + 0.6, MID), (5, t_run + 0.6, None, MID)]),
    g("up", t_built, rect(184, 160, 168, 68, P, 10, LW) + txt(268, 178, "inside the program", 12, MUT) + letters),
    during(t_point, t_run, rect(10, 170, 92, 40, "none", 8, MUT, 1.5, True) + var(176, "lit")),
    during(t_point + 0.2, t_run, arrow("M92 190 H180", (182, 190, "r"), t_point + 0.2)),
    g("pop", t_copy, var(218, "kept")),
    arrow("M92 232 C140 232 150 208 180 208", (182, 208, "r"), t_copy + 0.2, LIME),
    g("fade", t_run + 0.35, txt(56, 196, "lit is gone", 12, CORAL)),
    g("pop", t_run + 0.6, txt(180, 260, "prints: " + output("literal")[0], 15, LIME, code=True, weight=600)),
    cap("Valid for the whole run", t_static, 286, LW),
])

# ---------- card 7: &String turns into &str ----------
t_borrow, t_conv, t_deref, t_copy, t_way, t_never = T(7, "Borrow a String"), T(7, "converts it"), T(7, "deref coercion"), T(7, "no text is copied"), T(7, "only works one way"), T(7, "never turns into")
box = lambda x, y, w, label, col: rect(x, y, w, 40, P, 8, col) + txt(x + w / 2, y + 25, label, 15, col, code=True, weight=600)
figs["SliceFromString"] = "\n".join([
    g("fade", t_borrow, txt(70, 38, "you pass", 13, MUT) + box(14, 48, 112, "&String", LW)),
    arrow("M130 68 H224", (228, 68, "r"), t_conv, LIME, 3),
    g("pop", t_deref, txt(180, 40, "deref coercion", 13, LIME, weight=600)),
    g("pop", t_conv + 0.4, txt(290, 38, "it wants", 13, MUT) + box(234, 48, 112, "&str", LIME)),
    g("fade", t_borrow + 0.3, txt(180, 192, "the String's text", 13, MUT) + "".join(cell(137 + i * 29, 148, 27, 30, ch) for i, ch in enumerate("Bea"))),
    arrow("M70 90 C70 140 100 163 131 163", (133, 163, "r"), t_borrow + 0.5),
    arrow("M290 90 C290 140 260 163 229 163", (226, 163, "l"), t_conv + 0.6, LIME),
    g("fade", t_copy, txt(180, 216, "same bytes, no copy", 14, LW, weight=600)),
    g("up", t_way, rect(40, 232, 280, 30, P, 8, CORAL) + txt(180, 252, "&str  to  &String :  no", 14, CORAL, code=True, weight=600)),
    cap("One way only.", t_never, 286, CORAL),
])

# ---------- card 8: one &str function, three kinds of caller ----------
fn = snippet("examples/coerce.rs")
calls = snippet("examples/coerce.rs", "call")
src = fn + calls
assert output("coerce") == ["Bea!", "Ana!", "Be!"]
t_own, t_lit, t_part = T(8, "An owned String"), T(8, "A quoted literal"), T(8, "just part")
figs["AllFit"] = "\n".join([
    code(src, lh=19, marks=[(0, 0.6, t_own, MID), (4, t_own, t_lit, MID), (5, t_lit, t_part, MID), (6, t_part, None, MID)]),
    g("fade", 0.5, out_panel(8, 190, 344, 66)),
    *[g("pop", t + 0.4, txt(60 + 110 * i, 238, v, 18, LIME, code=True, weight=600)) for i, (t, v) in enumerate(zip([t_own, t_lit, t_part], output("coerce")))],
    cap("One parameter, every kind of text", t_part + 1.2, 282),
])

# ---------- card 9: slices of arrays and vectors ----------
fn = snippet("examples/slices.rs")
calls = snippet("examples/slices.rs", "call")
src = fn + calls
assert output("slices") == ["10", "60", "50"]
t_same, t_arr, t_vec, t_tail = T(9, "same idea"), T(9, "an array"), T(9, "a vector"), T(9, "the tail")
CW = 30


def nums_row(x, vals, name):
    return txt(x, 214, name, 13, MUT, "start", code=True) + "".join(cell(x + i * (CW + 2), 222, CW, 30, str(v), LW, G, 14) for i, v in enumerate(vals))


frame = lambda x, n: rect(x - 3, 219, n * (CW + 2) + 4, 36, "none", 7, LIME, 3)
result = lambda x, v: txt(x, 284, "total " + v, 16, LIME, code=True, weight=600)
figs["ListSlices"] = "\n".join([
    code(src, lh=17, y0=6, dots=False, marks=[(6, t_arr, t_vec, MID), (7, t_vec, t_tail, MID), (8, t_tail, None, MID)]),
    g("fade", t_same, nums_row(16, [1, 2, 3, 4], "arr") + nums_row(214, [10, 20, 30], "list")),
    during(t_arr, t_vec, frame(16, 4)), during(t_vec, t_tail, frame(214, 3)), g("fade", t_tail, frame(214 + CW + 2, 2)),
    g("fade", t_arr + 0.4, result(80, output("slices")[0])),
    during(t_vec + 0.4, t_tail, result(262, output("slices")[1])),
    g("fade", t_tail + 0.4, result(262, output("slices")[2])),
])

# ---------- card 10: len counts bytes ----------
src = snippet("examples/bytes.rs")
assert output("bytes") == ["6", "5", "[104, 195, 169, 108, 108, 111]"]
t_bytes, t_one, t_two, t_six = T(10, "text as bytes"), T(10, "one byte each"), T(10, "takes two"), T(10, "length of six")
CW, X0 = 52, 24
byte_vals = [104, 195, 169, 108, 108, 111]
bcells = "".join(cell(X0 + i * CW, 158, 48, 36, str(v), LW, G, 15) for i, v in enumerate(byte_vals))


def letter(i, span, ch, fill, d, ink=G):
    return g("pop", d, rect(X0 + i * CW, 112, span * CW - 4, 36, fill, 6) + txt(X0 + i * CW + (span * CW - 4) / 2, 137, ch, 19, ink, code=True, weight=600))


figs["CountsBytes"] = "\n".join([
    code(src, marks=[(1, t_six, None, MID)]),
    g("fade", t_bytes, bcells + txt(180, 214, "6 bytes (UTF-8)", 13, MUT)),
    letter(0, 1, "h", MID, t_one, LW), letter(3, 1, "l", MID, t_one + 0.15, LW), letter(4, 1, "l", MID, t_one + 0.3, LW), letter(5, 1, "o", MID, t_one + 0.45, LW),
    letter(1, 2, "é", LIME, t_two),
    g("pop", t_two + 0.2, rect(X0 + CW - 3, 155, 2 * CW + 2, 42, "none", 7, LIME, 3)),
    g("up", t_six, rect(30, 232, 140, 48, P, 10, LIME) + txt(100, 252, "len()", 13, MUT, code=True) + txt(100, 272, output("bytes")[0], 18, LIME, code=True, weight=600)),
    g("up", t_six + 0.6, rect(190, 232, 140, 48, P, 10, MID) + txt(260, 252, "chars().count()", 13, MUT, code=True) + txt(260, 272, output("bytes")[1], 18, LW, code=True, weight=600)),
])

# ---------- card 11: no indexing ----------
src = snippet("fail/index.rs")
t_ask, t_no, t_q, t_guess = T(11, "you ask for item zero"), T(11, "refuses to compile"), T(11, "a byte, or"), T(11, "will not guess")
figs["NoIndex"] = "\n".join([
    code(src, marks=[(1, t_ask, None, MID)], bad=[(1, t_no)]),
    error_box(94, ["error[E0277]: the type `str` cannot be", "indexed by `&#123;integer&#125;`"], t_no, 52),
    g("up", t_q, rect(30, 166, 140, 70, P, 10, MID) + txt(100, 190, "a byte?", 13, MUT) + txt(100, 220, "104", 22, LW, code=True, weight=600)),
    g("up", t_q + 0.6, rect(190, 166, 140, 70, P, 10, MID) + txt(260, 190, "a character?", 13, MUT) + txt(260, 220, "'h'", 22, LW, code=True, weight=600)),
    cap("Rust will not guess.", t_guess, 272),
])
figs["NoIndex"] = figs["NoIndex"].replace("&amp;#123;", "&#123;").replace("&amp;#125;", "&#125;")

# ---------- card 12: walk the characters ----------
src = snippet("examples/chars.rs")
lines = output("chars")
assert lines == ["0 h", "1 é", "3 l", "4 l", "5 o"]
steps = [T(12, "First the h"), T(12, "Then the accented"), T(12, "The next l"), T(12, "Then four"), T(12, "and five")]
starts = [0, 1, 3, 4, 5]
CW, X0 = 52, 24
marks = [(1, max(0.5, steps[0] - 1.2), steps[0], MID)]
for k, t in enumerate(steps):
    if k == len(steps) - 1:
        marks.append((2, t, None, MID))
    else:
        marks += [(2, t, steps[k + 1] - 0.4, MID), (1, steps[k + 1] - 0.4, steps[k + 1], MID)]
bcells = "".join(cell(X0 + i * CW, 132, 48, 32, str(v), LW, G, 14) + txt(X0 + i * CW + 24, 180, str(i), 13, MUT, code=True) for i, v in enumerate(byte_vals))
frames = []
for k, (t, s) in enumerate(zip(steps, starts)):
    w = 2 if s == 1 else 1
    f = rect(X0 + s * CW - 3, 129, w * CW + 2, 38, "none", 7, LIME, 3.5)
    f += f'<path d="M{X0 + s * CW + 24} 186 l-7 10 h14 z" fill="{LIME}"/>'
    frames.append(g("fade", t, f) if k == len(steps) - 1 else during(t, steps[k + 1], f))
printed = [g("pop", t + 0.3, txt(50 + 65 * k, 250, lines[k], 17, LIME, code=True, weight=600)) for k, t in enumerate(steps)]
figs["WalkChars"] = "\n".join([
    code(src, marks=marks),
    g("fade", 0.4, bcells),
    *frames,
    g("fade", 0.6, out_panel(8, 208, 344, 58, "output: start, character")),
    *printed,
    cap("1 then 3: é took two bytes", steps[2] + 0.8, 288, LW, 14),
])

# ---------- card 13: cutting inside a character ----------
src = snippet("examples/cut.rs")
assert output("get") == ["None", 'Some("hé")']
panic = open(os.path.join(HERE, "examples", "cut.stderr")).read().strip()
assert panic == "is not a char boundary"
t_count, t_cut, t_panic, t_get = T(13, "counts bytes"), T(13, "Cut through"), T(13, "panics"), T(13, "safer get")
CW, X0 = 52, 24
bcells = "".join(cell(X0 + i * CW, 118, 48, 32, str(v), LIME if i in (1, 2) else LW, G, 14) + txt(X0 + i * CW + 24, 164, str(i), 12, MUT, code=True) for i, v in enumerate(byte_vals))
x = X0 + 2 * CW - 2
figs["CutPanics"] = "\n".join([
    code(src, lh=18, marks=[(1, t_cut, None, MID)], bad=[(1, t_panic)]),
    g("fade", t_count, bcells + txt(X0 + CW * 2 - 2, 182, "these two bytes are é", 13, LIME)),
    g("fade", t_cut, g("drop", t_cut, f'<path d="M{x} 108 V168" stroke="{CORAL}" stroke-width="4" stroke-linecap="round"/>')),
    error_box(188, ["panicked: end byte index 2 is not a char", "boundary; it is inside 'é' (bytes 1..3)"], t_panic, 50),
    g("up", t_get, rect(8, 242, 168, 28, P, 8, MID) + txt(92, 261, "s.get(0..2)", 13, LW, code=True) + rect(184, 242, 168, 28, P, 8, MID) + txt(268, 261, "s.get(0..3)", 13, LW, code=True)),
    g("pop", t_get + 0.7, txt(92, 290, output("get")[0], 15, CORAL, code=True, weight=600)),
    g("pop", t_get + 1.2, txt(268, 290, output("get")[1], 15, LIME, code=True, weight=600)),
])

# ---------- card 14: push, push_str, format! ----------
src = snippet("examples/grow.rs")
assert output("grow") == ["log in: Ana", "log in Ana"]
t_push, t_pstr, t_fmt, t_keep = T(14, "Push adds"), T(14, "Push str"), T(14, "format macro"), T(14, "keep using")
CW = 26


def chars_row(x, y, s, fill, ink=G):
    return "".join(cell(x + i * (CW + 2), y, CW, 28, "\u00b7" if ch == " " else ch, fill, ink, 14) for i, ch in enumerate(s))


figs["GrowString"] = "\n".join([
    code(src, lh=18, y0=6, dots=False, marks=[(1, t_push, t_pstr, MID), (2, t_pstr, t_fmt, MID), (4, t_fmt, t_keep, MID), (6, t_keep, None, MID)]),
    g("fade", 0.4, txt(14, 189, "s", 15, LW, "start", code=True, weight=600) + chars_row(48, 170, "lo", LW)),
    g("pop", t_push + 0.3, chars_row(48 + 2 * 28, 170, "g", LIME)),
    g("pop", t_pstr + 0.3, chars_row(48 + 3 * 28, 170, " in", LIME)),
    g("fade", t_fmt, txt(14, 229, "msg", 14, LW, "start", code=True, weight=600)),
    g("up", t_fmt + 0.3, "".join(cell(48 + i * 27, 210, 25, 28, "\u00b7" if ch == " " else ch, LIME, G, 14) for i, ch in enumerate(output("grow")[0]))),
    g("fade", t_keep, out_panel(8, 246, 344, 46)),
    g("pop", t_keep + 0.3, txt(200, 265, output("grow")[0], 13, LW, code=True) + txt(200, 284, output("grow")[1], 13, LIME, code=True, weight=600)),
])

# ---------- card 15: plus takes the left String ----------
bad_line = snippet("fail/plus_moved.rs")[3]
ok = snippet("examples/plus.rs")
assert output("plus") == ["Hello, world", "world"]
t_move, t_buf, t_right, t_copy, t_again = T(15, "moves the left one"), T(15, "buffer is reused"), T(15, "right one is only borrowed"), T(15, "copied on the end"), T(15, "Use the left one again")
CW = 26


def buf_row(x, y, s, fill):
    return "".join(cell(x + i * CW, y, CW - 2, 28, "\u00b7" if ch == " " else ch, fill, G, 14) for i, ch in enumerate(s))


lines15 = ok[:3] + [bad_line]
tag = lambda x, y, s, col: rect(x, y, 56, 24, P, 6, col) + txt(x + 28, y + 17, s, 13, col, code=True, weight=600)
figs["PlusMoves"] = "\n".join([
    code(lines15, lh=18, marks=[(2, t_move, t_again, MID), (3, t_again, None, MID)], bad=[(3, t_again + 0.3)]),
    g("fade", 0.4, buf_row(24, 154, "Hello, ", LW)),
    g("out", t_move + 0.3, g("fade", 0.6, tag(24, 122, "left", LW))),
    g("fade", t_move + 0.65, tag(24, 122, "both", LIME)),
    g("fade", t_move + 0.6, txt(90, 139, "left moved away", 13, CORAL, "start", weight=600)),
    g("fade", t_right, txt(158, 223, "right", 13, LW, "start", code=True, weight=600) + buf_row(206, 204, "world", LW)),
    g("fade", t_copy, g("move", t_copy, buf_row(24 + 7 * CW, 154, "world", LIME), ";--dx:0px;--dy:50px")),
    g("fade", t_buf, txt(24, 196, "same buffer, grown", 12, MUT, "start")),
    error_box(242, ["error[E0382]: borrow of moved value:", "`left`"], t_again + 0.3, 48),
])

# ---------- card 16: walk of push_str, format!, + ----------
src = snippet("examples/walk.rs")
assert output("walk") == ["rust rusty", "rusty"]
s0, s1, s2, s3, s4 = T(16, "base holds two"), T(16, "Push str"), T(16, "Format builds"), T(16, "Plus moves"), T(16, "Two lines print")
t_gone = T(16, "Base itself")
row = lambda y, name: txt(16, y + 18, name, 14, LW, "start", code=True, weight=600)
val = lambda y, v, fill=LW, ink=G: rect(64, y, 130, 26, fill, 6) + txt(129, y + 18, v, 14, ink, code=True, weight=600)
figs["ThreeStrings"] = "\n".join([
    code(src, lh=18, y0=6, dots=False, marks=[(0, s0, s1, MID), (1, s1, s2, MID), (2, s2, s3, MID), (3, s3, s4, MID), (4, s4, s4 + 0.6, MID), (5, s4 + 0.6, None, MID)]),
    g("fade", s0, row(150, "base")),
    during(s0, s1 + 0.2, val(150, '"ru"')),
    during(s1 + 0.55, s3 + 0.2, val(150, '"rust"', LIME)),
    g("fade", s3 + 0.5, rect(64, 150, 130, 26, "none", 6, CORAL, 1.5, True) + txt(129, 168, "moved", 13, CORAL, weight=600)),
    g("fade", s2 + 0.3, row(182, "pet") + g("pop", s2 + 0.3, val(182, '"rusty"', LIME))),
    during(s2 + 0.5, s3, txt(204, 168, "only borrowed", 12, MUT, "start")),
    g("fade", s3 + 0.3, row(214, "all") + g("pop", s3 + 0.3, val(214, '"rust rusty"', LIME))),
    g("fade", s4, out_panel(210, 184, 142, 70)),
    g("pop", s4 + 0.3, txt(220, 222, output("walk")[0], 14, LIME, "start", code=True, weight=600)),
    g("pop", s4 + 0.9, txt(220, 244, output("walk")[1], 14, LIME, "start", code=True, weight=600)),
    cap("base is gone. pet and all remain.", t_gone, 282, LW, 14),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures")
