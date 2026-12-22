"""Generate the rust-macros short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/rust-macros/figures.py src/components/shorts/figures/rust-macros
Code shown on the cards is read from the checked snippets next to this file (the lines between
the [card] or [call] and [end] comments). Animation timings come from the narration's word timings
in public/shorts/rust-macros/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "rust-macros"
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


FAKE = [0.0]


def T(card, phrase):
    """Start time of the first occurrence of phrase in a card's body (card 1 is the cover)."""
    if not CARDS:
        FAKE[0] += 0.7
        return FAKE[0]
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


def new_card():
    FAKE[0] = 0.0


# ---------- snippets ----------
def read(path):
    return open(os.path.join(HERE, path)).read()


def snippet(path, tag="card"):
    lines = read(path).split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// [{tag}]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    part = lines[a + 1:b]
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    return [l[cut:] for l in part]


def output(name):
    return read(f"examples/{name}.out").rstrip("\n").split("\n")


def compile_error(name):
    return read(f"fail/{name}.err").strip()


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(d, dx, dy, inner):
    """inner starts offset by (dx, dy) and slides to where it is drawn at time d."""
    return g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def fly(d, dx, dy, inner):
    """inner appears at the offset place just before d, then slides to where it is drawn."""
    return g("fade", max(d - 0.25, 0), move(d, dx, dy, inner))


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
    return rect(x, y, w, h, fill, 6, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, v, fs, ink, code=True, weight=600)


def cap(text, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, text, fs, color, weight=600))


def arrow(d_path, head, d, color=LW, w=2.5):
    """head: (x, y, direction) where direction is one of r l u d."""
    x, y, way = head
    pts = dict(r=f"M{x - 8} {y - 6} L{x} {y} L{x - 8} {y + 6}", l=f"M{x + 8} {y - 6} L{x} {y} L{x + 8} {y + 6}",
               d=f"M{x - 6} {y - 8} L{x} {y} L{x + 6} {y - 8}", u=f"M{x - 6} {y + 8} L{x} {y} L{x + 6} {y + 8}")[way]
    a = f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    return (g("fade", d, f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{d_path}" {a}/>')
            + g("fade", d + 0.45, f'<path d="{pts}" {a}/>'))


KEYWORDS = ("fn", "let", "mut", "for", "in", "use", "macro_rules", "struct", "impl", "derive")
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)\'|//.*$|\w+|\s+|.')


def colour_line(line, bad=False):
    parts = []
    for tok in TOKEN.findall(line):
        if bad:
            col = CORAL
        elif tok[0] in "\"'" or tok.startswith("//"):
            col = MUT
        elif tok in KEYWORDS:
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


CW = 7.8  # width of one code character at 13px


def code(lines, y0=6, lh=18, fs=13, d0=0.15, marks=(), times=None, pad=8):
    """A code window. marks: (line index, t_in, t_out or None, colour) highlight bars.
    times: {line index: time it appears}."""
    assert all(18 + 4 * (len(l) - len(l.lstrip())) + len(l.lstrip()) * fs * 0.6 <= 346 for l in lines), lines
    h = 2 * pad + len(lines) * lh
    out = [rect(8, y0, 344, h, P, 12, MID)]
    base = y0 + pad + 13
    for i, t_in, t_out, col in marks:
        assert 0 <= i < len(lines), (i, lines)
        bar = rect(14, base + i * lh - 14, 332, lh, col, 4)
        out.append(during(t_in, t_out, bar) if t_out is not None else g("fade", t_in, bar))
    times = times or {}
    for i, line in enumerate(lines):
        ind = len(line) - len(line.lstrip())
        x, y = 18 + ind * 4, base + i * lh
        if not line.strip():
            continue
        t = f'<text class="code" x="{x}" y="{y}" font-size="{fs}" fill="{LW}">{colour_line(line.lstrip())}</text>'
        out.append(g("fade", times.get(i, d0 + 0.08 * i), t))
    return "\n".join(out)


def error_box(y, lines, d, h=None):
    h = h or 18 * len(lines) + 16
    body = rect(8, y, 344, h, P, 10, CORAL)
    for i, s in enumerate(lines):
        body += txt(20, y + 21 + 18 * i, s, 12, CORAL if i == 0 else LW, "start", code=True)
    return g("fade", d, g("shake", d, body))


def out_panel(x, y, w, h, label="output"):
    return rect(x, y, w, h, P, 8, MID) + txt(x + 10, y + 16, label, 12, MUT, "start")


figs = {}

# ---------- cover: a short call grows into longer code ----------
call = snippet("examples/list.rs", "call")[0]
assert call == "let v = list![10, 20, 30];"
grown = snippet("examples/list_expanded.rs")
assert grown == ["let mut v = Vec::new();", "v.push(10);", "v.push(20);", "v.push(30);", "v"]
figs["Cover"] = "\n".join([
    g("up", 0.1, rect(30, 20, 300, 46, LW, 12) + txt(180, 49, "list![10, 20, 30]", 17, G, code=True, weight=600)),
    arrow("M180 74 V106", (180, 108, "d"), 0.6, LIME, 4),
    txt(196, 96, "while you build", 13, MUT, "start"),
    g("up", 0.9, rect(30, 116, 300, 132, P, 12, LIME)
      + "".join(txt(54 + (0), 142 + i * 22, l, 14, LW, "start", code=True) for i, l in enumerate(grown))),
    cap("Code that writes code", 1.5, 280, LIME, 18),
])

# ---------- card 2: two slots, one value ----------
new_card()
src = snippet("fail/missing_value.rs")
assert src == ['let name = "Ana";', 'println!("{} has {} coins", name);']
t_braces, t_slot, t_one, t_name, t_what = T(2, "two pairs of braces"), T(2, "slot for a value"), T(2, "just one value"), T(2, "the name"), T(2, "What do you think")


def slot(x, y=112, col=LIME):
    return rect(x, y, 62, 48, P, 8, col, 2.5) + txt(x + 31, y + 31, "{}", 18, col, code=True, weight=600)


row = txt(128, 143, "has", 18, LW, code=True) + txt(296, 143, "coins", 18, LW, code=True)
figs["TwoSlots"] = "\n".join([
    code(src, lh=20, marks=[(1, t_braces, None, MID)]),
    g("fade", 0.5, row),
    g("pop", t_braces, slot(30)), g("pop", t_braces + 0.3, slot(164)),
    g("fade", t_slot, txt(61, 180, "slot 1", 13, MUT) + txt(195, 180, "slot 2", 13, MUT)),
    g("pop", t_one, cell(144, 214, 72, 34, '"Ana"')),
    g("fade", t_name, txt(132, 236, "name", 13, MUT, "end", code=True) + txt(228, 236, "the only value", 13, MUT, "start")),
    cap("What happens?", t_what, 282, LW, 17),
])

# ---------- card 4: written while you build ----------
new_card()
dbl = read("examples/double.rs")
assert 'println!("{}", double!(3 + 4));' in dbl
assert 'println!("{}", (3 + 4) * 2);' in read("examples/double_expanded.rs") and output("double") == ["14"] == output("double_expanded")
t_type, t_swap, t_longer, t_compile, t_short, t_macro, t_run, t_print = (
    T(4, "short call"), T(4, "swaps it"), T(4, "longer code"), T(4, "compiles that"),
    T(4, "shorthand note"), T(4, "named double"), T(4, "program runs"), T(4, "prints fourteen"))


def stage(y, label, body, col=LW, stroke=MID):
    return rect(96, y, 256, 48, P, 10, stroke) + txt(224, y + 31, body, 17, col, code=True, weight=600) + txt(84, y + 29, label, 13, MUT, "end")


figs["WritesCode"] = "\n".join([
    g("up", t_type, stage(14, "you type", "double!(3 + 4)")),
    arrow("M224 66 V94", (224, 96, "d"), t_swap, LIME, 3),
    g("up", t_longer, stage(100, "compiler", "(3 + 4) * 2", LIME, LIME)),
    g("fade", t_compile, txt(238, 85, "swapped in", 13, LIME, "start")),
    arrow("M224 152 V190", (224, 192, "d"), t_run, LW, 3),
    g("up", t_print - 0.1, stage(196, "output", output("double")[0], LIME)),
    g("fade", t_longer + 0.4, '<path d="M12 16 H6 V146 H12" fill="none" stroke="#b9e769" stroke-width="2"/>' + txt(12, 170, "build time", 13, LIME, "start", weight=600)),
    g("fade", t_run, '<path d="M12 198 H6 V242 H12" fill="none" stroke="#e6f5c8" stroke-width="2"/>' + txt(12, 264, "run time", 13, LW, "start", weight=600)),
    during(t_short, t_run, txt(180, 284, "like shorthand, typed out in full", 14, MUT)),
])

# ---------- card 5: any number of values ----------
new_card()
sig = snippet("fail/too_many.rs")[0]
assert sig == "fn add(a: i32, b: i32) -> i32 {"
prints = snippet("examples/args.rs")
o = output("args")
assert o == ["hello", "hello Ana", "Ana has 3", "1"] and len(prints) == 3
err = compile_error("too_many")
assert err == "error[E0061]: this function takes 2 arguments but 3 arguments were supplied"
t_mark, t_fixed, t_give, t_fail, t_one, t_two, t_three, t_vec = (
    T(5, "exclamation mark"), T(5, "fixed number"), T(5, "three numbers"), T(5, "build fails"),
    T(5, "takes one value"), T(5, "two"), T(5, "or three"), T(5, "vec and format"))
if CARDS:
    c = CARDS[4]
    words = [norm(w) for w in c["text"].split()]
    i = next(k for k in range(len(words)) if words[k:k + 3] == ["takes", "one", "value"])
    t_two = c["words"][i + 3][0]
slots = lambda x: rect(x, 52, 52, 30, "none", 6, MUT, 1.5, True)
figs["AnyNumber"] = "\n".join([
    code([sig.removesuffix(" {")], pad=6, lh=18),
    g("fade", t_fixed, slots(20) + slots(80) + txt(150, 72, "two places", 13, MUT, "start")),
    fly(t_give, 0, -20, cell(22, 53, 48, 28, "1")),
    fly(t_give + 0.25, 0, -20, cell(82, 53, 48, 28, "2")),
    g("fade", t_give + 0.5, g("shake", t_give + 0.8, cell(290, 53, 48, 28, "3", CORAL, INK))),
    error_box(90, [err[:err.index(" arguments")], err[err.index("arguments"):]], t_fail, 48),
    code(prints, y0=150, lh=20, marks=[(0, t_one, t_two, MID), (1, t_two, t_three, MID), (2, t_three, t_vec, MID)]),
    # a frame on each exclamation mark while the narration names it
    *[g("pop", t_mark + 0.15 * i, rect(18 + prints[i].index("!") * CW - 2, 158 + 20 * i, CW + 4, 18, "none", 4, LIME, 2)) for i in range(3)],
    g("fade", t_one, out_panel(8, 232, 344, 56)),
    g("pop", t_one + 0.2, txt(20, 272, o[0], 14, LIME, "start", code=True, weight=600)),
    g("pop", t_two + 0.2, txt(106, 272, o[1], 14, LIME, "start", code=True, weight=600)),
    g("pop", t_three + 0.2, txt(234, 272, o[2], 14, LIME, "start", code=True, weight=600)),
    g("fade", t_vec, txt(342, 249, "vec!  format!  too", 13, LW, "end", code=True)),
])

# ---------- card 6: the format string is checked ----------
new_card()
src = snippet("fail/missing_value.rs")[1:]
good, bad = snippet("examples/args.rs", "literal")[0], snippet("fail/not_literal.rs")[1]
err = compile_error("missing_value")
assert err == "error: 2 positional arguments in format string, but there is 1 argument"
lit = compile_error("not_literal")
t_read, t_count, t_match, t_first, t_second, t_stop, t_there, t_var = (
    T(6, "reads the text"), T(6, "counts the slots"), T(6, "matches each slot"), T(6, "fills the first"),
    T(6, "second gets nothing"), T(6, "build stops"), T(6, "written right there"), T(6, "in a variable"))


def bslot(x, col=LW):
    return rect(x, 56, 74, 40, P, 8, col, 2.5)


figs["FormatCheck"] = "\n".join([
    code(src, pad=6, marks=[(0, t_read, None, MID)]),
    g("fade", t_read, bslot(30) + bslot(172) + txt(138, 82, "has", 17, LW, code=True) + txt(296, 82, "coins", 17, LW, code=True)),
    g("fade", t_count, during(t_count, t_match + 0.2, txt(67, 82, "{}", 17, LW, code=True)) + txt(67, 114, "1", 14, LIME, weight=600)),
    g("fade", t_count + 0.45, during(t_count + 0.45, t_second, txt(209, 82, "{}", 17, LW, code=True)) + txt(209, 114, "2", 14, LIME, weight=600)),
    fly(t_first, 209, 60, cell(36, 62, 62, 28, '"Ana"', LIME)),
    g("fade", t_match, during(t_match, t_first - 0.25, cell(245, 122, 62, 28, '"Ana"', LIME))),
    g("fade", t_second, g("shake", t_second, bslot(172, CORAL) + txt(209, 83, "?", 20, CORAL, code=True, weight=600))),
    error_box(128 + 28, ["error: 2 positional arguments in format", "string, but there is 1 argument"], t_stop, 52),
    g("fade", t_there, txt(22, 232, good, 13, LW, "start", code=True) + txt(338, 232, "\u2713 text in place", 13, LIME, "end", weight=600)),
    g("fade", t_var, txt(22, 256, bad, 13, CORAL, "start", code=True) + txt(338, 256, "\u2717 text in a variable", 13, CORAL, "end", weight=600)),
    g("fade", t_var + 0.4, txt(180, 284, lit.replace("error: ", ""), 12, MUT, code=True)),
])

# ---------- card 7: pattern and body ----------
new_card()
src = snippet("examples/double.rs")
assert src[1].strip() == "($x:expr) => {" and src[2].strip() == "$x * 2"
t_own, t_pat, t_catch, t_dollar, t_body, t_write, t_piece, t_ans = (
    T(7, "your own macro"), T(7, "pattern on the left"), T(7, "catches a piece"), T(7, "dollar sign"),
    T(7, "body is the code"), T(7, "Three plus four"), T(7, "one piece"), T(7, "you get fourteen"))
figs["PatternBody"] = "\n".join([
    code(src, pad=6, lh=18, marks=[(0, t_own, t_pat, MID), (1, t_pat, t_body, MID), (2, t_body, t_write, MID)]),
    g("fade", t_catch - 0.6, txt(22, 152, "double!(", 15, LW, "start", code=True) + txt(148, 152, ")", 15, LW, "start", code=True)),
    g("fade", t_catch - 0.6, cell(96, 134, 48, 28, "3 + 4", LW, G, 13)),
    g("fade", t_catch, txt(322, 130, "$x", 15, LIME, code=True, weight=600) + rect(292, 136, 60, 34, "none", 8, LIME, 2)),
    arrow("M166 148 C210 130 240 153 286 153", (290, 153, "r"), t_catch + 0.1, LIME, 3),
    fly(t_dollar, -201, -5, cell(298, 139, 48, 28, "3 + 4", LIME, G, 13)),
    g("fade", t_write, txt(22, 206, "writes", 13, MUT, "start")),
    g("up", t_write + 0.2, rect(82, 186, 190, 34, P, 8, LIME) + txt(177, 209, "(3 + 4) * 2", 16, LW, code=True, weight=600)),
    g("pop", t_piece, rect(121, 191, 72, 24, "none", 6, LIME, 2)),
    g("pop", t_ans, cell(284, 186, 62, 34, "14", LIME, G, 17)),
    g("fade", t_ans + 0.3, txt(180, 252, "not  3 + 4 * 2 = 11", 15, CORAL, code=True)),
    cap("Pattern in, code out", t_ans + 0.6, 284),
])

# ---------- card 8: repetition ----------
new_card()
src = snippet("examples/list.rs")
assert len(src) == 7 and src[1].strip() == "($($x:expr),*) => {{" and src[3].strip() == "$(v.push($x);)*"
t_copy, t_expr, t_commas, t_many, t_dollar, t_body, t_push = (
    T(8, "small copy"), T(8, "asks for an expression"), T(8, "commas between"), T(8, "as many as you like"),
    T(8, "dollar sign and the star"), T(8, "matching repeat"), T(8, "one push for each"))
part = lambda x, w, s, col=LW: rect(x, 160, w, 34, P, 7, col) + txt(x + w / 2, 182, s, 15, col, code=True, weight=600)
figs["StarRepeat"] = "\n".join([
    code(src, pad=6, lh=17, marks=[(1, t_expr, t_body, MID), (3, t_body, None, MID)]),
    g("fade", t_expr - 0.3, part(40, 40, "$(") + part(86, 84, "$x:expr") + part(176, 32, ")") + part(214, 32, ",") + part(252, 32, "*")),
    g("pop", t_expr, rect(84, 158, 88, 38, "none", 8, LIME, 3) + txt(128, 214, "any expression", 13, LIME)),
    g("pop", t_commas, rect(212, 158, 36, 38, "none", 8, LIME, 3) + txt(230, 232, "commas between", 13, LIME)),
    g("pop", t_many, rect(250, 158, 36, 38, "none", 8, LIME, 3) + txt(300, 214, "0 or more", 13, LIME)),
    g("pop", t_dollar, rect(38, 158, 44, 38, "none", 8, LW, 3) + txt(60, 232, "repeat", 13, LW)),
    *[g("pop", t_push + 0.35 * i, cell(14 + i * 112, 246, 108, 30, f"v.push({v})", LIME, G, 13)) for i, v in enumerate(["10", "20", "30"])],
    g("fade", t_body, txt(180, 291, "one copy per match", 13, MUT)),
])

# ---------- card 9: the walk, call to code to run ----------
new_card()
src = snippet("examples/list_expanded.rs")
o = output("list")
assert o == ["[10, 20, 30]"] == output("list_expanded")
t_call, t_c10, t_w10, t_c20, t_w20, t_c30, t_plain, t_run, t_fill, t_print = (
    T(9, "We call list"), T(9, "catches ten"), T(9, "one push"), T(9, "catches twenty"), T(9, "writes another"),
    T(9, "Then thirty"), T(9, "ordinary Rust"), T(9, "program runs"), T(9, "vector fills"), T(9, "prints all"))
t_w30 = t_c30 + 0.6
catches, writes = [t_c10, t_c20, t_c30], [t_w10, t_w20, t_w30]
X = lambda col: 18 + col * CW
vals = []
for i, v in enumerate(["10", "20", "30"]):
    col = call.index(v)
    vals.append(during(catches[i], catches[i + 1] if i < 2 else t_plain, rect(X(col) - 3, 9, 2 * CW + 6, 22, "none", 5, LIME, 2)))
    # a copy of the value drops from the call into its push line
    tx, ty = X(len("v.push(")) - 2, 67 + (i + 1) * 18 - 14
    vals.append(during(writes[i] - 0.25, writes[i] + 0.55, move(writes[i], X(col) - 3 - tx, 11 - ty, rect(tx, ty, 2 * CW + 4, 18, LIME, 4) + txt(tx + CW + 2, ty + 14, v, 13, G, code=True, weight=600))))
times = {0: t_call + 0.3, 1: t_w10 + 0.4, 2: t_w20 + 0.4, 3: t_w30 + 0.4, 4: t_plain}
figs["ExpandWalk"] = "\n".join([
    code([call], y0=4, pad=7),
    g("fade", t_call + 0.3, txt(16, 48, "what the compiler sees", 13, MUT, "start")),
    code(src, y0=54, lh=18, pad=6, times=times, marks=[
        (1, t_run, t_fill, MID), (2, t_fill, t_fill + 0.45, MID), (3, t_fill + 0.45, t_fill + 0.9, MID), (4, t_print, None, MID)]),
    *vals,
    g("fade", t_run, txt(34, 191, "v", 15, LW, code=True, weight=600) + "".join(rect(53 + i * 58, 169, 50, 32, "none", 6, MUT, 1.5, True) for i in range(3))),
    g("pop", t_fill, cell(52, 168, 52, 34, "10")),
    g("pop", t_fill + 0.45, cell(110, 168, 52, 34, "20")),
    g("pop", t_fill + 0.9, cell(168, 168, 52, 34, "30")),
    g("fade", t_run, out_panel(8, 218, 344, 58)),
    g("pop", t_print, txt(22, 260, o[0], 16, LIME, "start", code=True, weight=600)),
])

# ---------- card 10: rules tried in order ----------
new_card()
src = snippet("examples/vec_rules.rs")
o = output("vec_rules")
assert o == ["[] [0, 0, 0] [1, 2, 3]"] and [l.split("= ")[1] for l in src] == ["vec![];", "vec![0; 3];", "vec![1, 2, 3];"]
t_sev, t_top, t_wins, t_real, t_empty, t_count, t_list = (
    T(10, "several rules"), T(10, "from the top"), T(10, "first that fits"), T(10, "The real vec"),
    T(10, "An empty call"), T(10, "A value a semicolon"), T(10, "A list makes"))
rules = ["()", "($elem:expr; $n:expr)", "($($x:expr),+ $(,)?)"]
calls, results = ["vec![]", "vec![0; 3]", "vec![1, 2, 3]"], ["[]", "[0, 0, 0]", "[1, 2, 3]"]
starts = [t_empty, t_count, t_list]
parts = [g("fade", t_sev, txt(16, 22, "vec! rules", 13, MUT, "start"))]
for i in range(3):
    y = 32 + i * 80
    parts.append(g("up", t_sev + 0.25 * i, rect(8, y, 344, 68, P, 10, MID) + txt(20, y + 24, rules[i], 14, LW, "start", code=True, weight=600)))
    parts.append(during(starts[i], starts[i + 1] if i < 2 else starts[i] + 30, rect(8, y, 344, 68, "none", 10, LIME, 3)))
    parts.append(g("fade", starts[i], txt(20, y + 53, calls[i], 13, MUT, "start", code=True)))
    parts.append(g("pop", starts[i] + 0.8, txt(150, y + 53, "\u2192  " + results[i], 14, LIME, "start", code=True, weight=600)))
    parts.append(g("pop", starts[i] + 0.35, txt(338, y + 25, "\u2713", 18, LIME, "end", weight=600)))
parts += [during(t_top + 0.6 * i, t_top + 0.6 * (i + 1), rect(8, 32 + i * 80, 344, 68, "none", 10, LW, 3)) for i in range(3)]
parts.append(cap("First fit wins", t_wins, 289, LIME, 14))
figs["RuleOrder"] = "\n".join(parts)

# ---------- card 11: no rule fits ----------
new_card()
src = snippet("fail/no_rule.rs")
assert src == ["let v: Vec<i32> = list![0; 3];"]
err = compile_error("no_rule")
assert err == "error: no rules expected `;`"
t_only, t_comma, t_give, t_real, t_reach, t_up, t_says = (
    T(11, "only one rule"), T(11, "expects commas"), T(11, "Give it a value"), T(11, "as the real vec"),
    T(11, "reaches the semicolon"), T(11, "gives up"), T(11, "The compiler says"))
want = ["$x", ",", "$x"]
have = ["0", ";", "3"]
colx = [76, 180, 284]
parts = [code(src, pad=7, marks=[(0, t_give, None, MID)]),
         g("fade", t_only, txt(16, 63, "the one rule", 13, MUT, "start") + txt(344, 63, "($($x:expr),*)", 14, LW, "end", code=True, weight=600))]
for i, w in enumerate(want):
    parts.append(g("fade", t_comma, rect(colx[i] - 36, 76, 72, 40, P, 8, LW) + txt(colx[i], 102, w, 16, LW, code=True, weight=600)))
for i, h in enumerate(have):
    parts.append(g("pop", t_give + 0.25 * i, cell(colx[i] - 26, 148, 52, 34, h, LW, G, 16)))
parts += [
    g("fade", t_give, txt(16, 170, "call", 13, MUT, "start")),
    g("pop", t_reach - 0.5, txt(colx[0], 139, "\u2713", 20, LIME, weight=600) + rect(colx[0] - 26, 148, 52, 34, LIME, 6) + txt(colx[0], 171, "0", 16, G, code=True, weight=600)),
    g("fade", t_reach, g("shake", t_reach + 0.1, cell(colx[1] - 26, 148, 52, 34, ";", CORAL, INK, 18) + txt(colx[1], 139, "\u2717", 20, CORAL, weight=600))),
    g("fade", t_up, rect(colx[2] - 30, 144, 60, 42, G, 8) + rect(colx[2] - 26, 148, 52, 34, "none", 6, MUT, 1.5, True) + txt(colx[2], 170, "3", 16, MUT, code=True)),
    error_box(198, [err, "no rules expected this token in macro call"], t_says, 52),
    g("fade", t_says + 0.9, txt(180, 280, "the real vec![0; 3] has a rule for it", 14, LIME, weight=600)),
]
figs["NoRule"] = "\n".join(parts)

# ---------- card 12: hygiene ----------
new_card()
mac = snippet("examples/hygiene.rs")
use = snippet("examples/hygiene.rs", "call")
o = output("hygiene")
assert o == ["inside 99", "outside 1"] and use == ["let x = 1;", "own_x!();", 'println!("outside {x}");']
t_own, t_99, t_yours, t_call, t_still, t_local, t_hyg = (
    T(12, "makes its own"), T(12, "ninety nine"), T(12, "Your x is one"), T(12, "The call runs"),
    T(12, "still one"), T(12, "Local variables"), T(12, "calls this hygiene"))
box = lambda x, label, col: rect(x, 176, 150, 52, P, 10, col) + txt(x + 14, 197, label, 13, MUT, "start") + txt(x + 14, 217, "x", 15, LW, "start", code=True)
figs["OwnNames"] = "\n".join([
    code(mac, y0=2, lh=16, pad=4, marks=[(2, t_99, t_yours, MID), (3, t_call + 0.3, t_still, MID)]),
    code(use, y0=112, lh=17, pad=4, marks=[(0, t_yours, t_call, MID), (1, t_call, t_still, MID), (2, t_still, t_local, MID)]),
    g("up", t_99, box(196, "macro's", LIME) + txt(316, 213, "99", 22, LIME, "end", code=True, weight=600)),
    g("up", t_yours, box(14, "yours", LW) + txt(134, 213, "1", 22, LW, "end", code=True, weight=600)),
    g("fade", t_local, '<path d="M180 172 V232" stroke="#ff6f59" stroke-width="3" stroke-dasharray="6 5"/>'),
    g("fade", t_call, out_panel(8, 236, 344, 28, "output")),
    g("pop", t_call + 0.8, txt(100, 255, o[0], 14, LIME, "start", code=True, weight=600)),
    g("pop", t_still + 0.2, txt(228, 255, o[1], 14, LW, "start", code=True, weight=600)),
    cap("hygiene: local variables stay apart", t_hyg, 287, LIME, 14),
])

# ---------- card 13: the input runs twice ----------
new_card()
src = snippet("examples/twice.rs")
call2 = snippet("examples/twice.rs", "call")
grown2 = snippet("examples/twice_expanded.rs", "call")
assert call2 == ["let sum = twice!(next());"] and grown2 == ["let sum = next() + next();"]
assert output("twice") == ["3"] == output("twice_expanded")
t_paste, t_writes, t_give, t_counts, t_two, t_h1, t_h2, t_sum, t_not = (
    T(13, "pastes code"), T(13, "input twice"), T(13, "We give it next"), T(13, "counts up"), T(13, "called two times"),
    T(13, "hands out one"), T(13, "then two"), T(13, "sum is three"), T(13, "Not two"))
a, b = grown2[0].index("next()"), grown2[0].rindex("next()")
ax, bx = 18 + a * CW, 18 + b * CW
figs["RunsTwice"] = "\n".join([
    code(src, y0=4, lh=17, pad=5, marks=[(2, t_writes, t_give, MID)]),
    g("fade", t_give, txt(18, 120, call2[0], 13, LW, "start", code=True)),
    g("fade", t_counts, txt(342, 120, "you write", 13, MUT, "end")),
    g("up", t_two - 0.5, rect(8, 132, 344, 32, P, 8, LIME) + txt(18, 153, grown2[0], 13, LW, "start", code=True) + txt(342, 153, "compiled", 13, MUT, "end")),
    g("pop", t_two, rect(ax - 1.5, 137, 6 * CW + 3, 22, "none", 5, LIME, 2)),
    g("pop", t_two + 0.3, rect(bx - 1.5, 137, 6 * CW + 3, 22, "none", 5, LIME, 2)),
    g("fade", t_counts, rect(14, 196, 92, 56, P, 10, LW) + txt(60, 214, "counter n", 13, MUT)),
    during(t_counts, t_h1, txt(60, 242, "0", 22, LW, code=True, weight=600)),
    during(t_h1 + 0.4, t_h2, txt(60, 242, "1", 22, LIME, code=True, weight=600)),
    g("pop", t_h2 + 0.4, txt(60, 242, "2", 22, CORAL, code=True, weight=600)),
    fly(t_h1, 60 - (ax + 23), 219 - 182, cell(ax, 168, 46, 28, "1", LIME, G, 16)),
    fly(t_h2, 60 - (bx + 23), 219 - 182, cell(bx, 168, 46, 28, "2", LIME, G, 16)),
    g("fade", t_sum, txt((ax + bx) / 2 + 23, 188, "+", 18, LW, weight=600) + txt(150, 232, "1 + 2 =", 18, LW, "start", code=True)),
    g("pop", t_sum + 0.3, cell(232, 212, 60, 34, "3", CORAL, INK, 18)),
    g("fade", t_not, txt(180, 282, "you might expect 1 + 1 = 2", 14, CORAL, weight=600)),
])

# ---------- card 14: derive ----------
new_card()
src = snippet("examples/derived.rs")
body = snippet("examples/by_hand.rs")
o = output("derived")
assert o == ["Point { x: 1, y: 2 }"] == output("by_hand")
t_fif, t_reads, t_fields, t_impl, t_line, t_serde = (
    T(14, "Part fifteen"), T(14, "compiler reads"), T(14, "fields"), T(14, "writes an impl"), T(14, "one line per"), T(14, "serde"))
figs["DeriveImpl"] = "\n".join([
    code(src, y0=4, lh=17, pad=5, marks=[(0, t_fif, t_reads, MID), (2, t_fields, t_impl, MID), (3, t_fields, t_impl, MID), (2, t_line, t_line + 0.5, MID), (3, t_line + 0.5, t_line + 1.2, MID)]),
    g("fade", t_impl - 0.3, txt(196, 94, "compiler writes", 13, LIME, "start")),
    arrow("M100 47 C210 47 320 55 320 108", (320, 112, "d"), t_impl - 0.2, LIME, 3),
    g("up", t_impl, rect(8, 114, 344, 112, P, 10, LIME) + txt(20, 133, "impl Debug for Point, roughly", 13, LIME, "start", weight=600)),
    *[g("fade", t_impl + 0.3 if i == 0 else t_line + 0.5 * (i - 1),
        txt(20 + (len(l) - len(l.lstrip())) * 4, 156 + i * 20, l.lstrip(), 13, LW, "start", code=True)) for i, l in enumerate(body)],
    g("fade", t_line + 1.5, out_panel(8, 234, 344, 30, "") + txt(20, 254, "{p:?}", 13, MUT, "start", code=True) + txt(338, 254, o[0], 13, LIME, "end", code=True, weight=600)),
    g("up", t_serde, rect(8, 270, 344, 28, LW, 8) + txt(180, 289, "serde derive: save and load code", 13, G, weight=600)),
])

# ---------- card 15: attribute macros ----------
new_card()
test = snippet("examples/attr_test.rs")
t_some, t_attr, t_test, t_turns, t_tokio, t_writes, t_starts, t_inside, t_later = (
    T(15, "Some macros"), T(15, "as attributes"), T(15, "test attribute"), T(15, "into a test"), T(15, "main attribute"),
    T(15, "writes an ordinary"), T(15, "starts a runtime"), T(15, "your code inside"), T(15, "async parts"))
figs["AttributeWrap"] = "\n".join([
    code(test, y0=4, lh=17, pad=5, marks=[(0, t_test, t_tokio, MID)]),
    g("pop", t_turns + 0.3, rect(244, 36, 98, 28, LIME, 8) + txt(293, 55, "a test \u2713", 14, G, weight=600)),
    g("up", t_tokio, txt(16, 106, "#[tokio::main]", 14, LIME, "start", code=True, weight=600) + rect(8, 114, 344, 40, P, 10, MID) + txt(20, 139, "async fn main", 14, LW, "start", code=True)),
    g("fade", t_tokio + 0.3, rect(220, 120, 122, 28, LW, 6) + txt(281, 139, "your code", 13, G, weight=600)),
    arrow("M180 158 V176", (180, 178, "d"), t_writes, LIME, 3),
    g("up", t_writes + 0.2, rect(8, 182, 344, 108, P, 10, LIME) + txt(20, 204, "fn main", 14, LW, "start", code=True) + txt(338, 204, "not async", 13, MUT, "end")),
    g("pop", t_starts, rect(20, 214, 320, 26, MID, 6) + txt(180, 232, "1. start a runtime", 14, LW, weight=600)),
    g("fade", t_inside, rect(20, 246, 320, 36, "none", 6, LW, 2) + txt(34, 269, "2. run", 14, LW, "start", weight=600)),
    fly(t_inside + 0.2, -121, -130, rect(160, 250, 122, 28, LW, 6) + txt(221, 269, "your code", 13, G, weight=600)),
])

# ---------- card 16: try a function first ----------
new_card()
src = snippet("examples/twice_fn.rs")
call3 = snippet("examples/twice_fn.rs", "call")
assert call3 == ["let sum = twice(next());"] and output("twice_fn") == ["2"]
t_gets, t_once, t_get2, t_read, t_types, t_use, t_any, t_new = (
    T(16, "gets a finished value"), T(16, "only once"), T(16, "you get two"), T(16, "easier to read"),
    T(16, "checks its types"), T(16, "Use a macro"), T(16, "any number of inputs"), T(16, "writing new code"))
figs["FunctionFirst"] = "\n".join([
    code(src, y0=4, lh=18, pad=6, marks=[(1, t_get2 - 0.5, t_read, MID), (0, t_types, t_use, MID)]),
    g("fade", 0.6, txt(18, 92, call3[0], 13, LW, "start", code=True)),
    g("fade", 0.8, rect(14, 108, 92, 52, P, 10, LW) + txt(60, 126, "counter n", 13, MUT)),
    during(0.8, t_once, txt(60, 152, "0", 20, LW, code=True, weight=600)),
    g("pop", t_once + 0.1, txt(60, 152, "1", 20, LIME, code=True, weight=600)),
    g("fade", t_gets, rect(150, 108, 74, 52, "none", 10, MUT, 1.5, True) + txt(187, 126, "x", 14, MUT, code=True)),
    fly(t_once + 0.3, -127, 0, cell(164, 130, 46, 26, "1", LIME, G, 15)),
    g("fade", t_get2, txt(236, 141, "x + x =", 15, LW, "start", code=True)),
    g("pop", t_get2 + 0.3, cell(300, 120, 44, 32, "2", LIME, G, 18)),
    g("fade", t_use, txt(180, 190, "use a macro when you need", 14, MUT)),
    g("up", t_any, rect(8, 202, 344, 36, P, 9, LIME) + txt(22, 225, "any number of inputs", 14, LW, "start", weight=600) + txt(338, 225, "vec![..]", 13, LIME, "end", code=True)),
    g("up", t_new, rect(8, 244, 344, 36, P, 9, LIME) + txt(22, 267, "new code, like an impl", 14, LW, "start", weight=600) + txt(338, 267, "derive", 13, LIME, "end", code=True)),
])

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    open(os.path.join(OUT, name + ".astro"), "w").write(svg + "\n")
print(len(figs), "figures written")
