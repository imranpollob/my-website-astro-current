"""Generate the rust-basics short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/rust-basics/figures.py src/components/shorts/figures/rust-basics
Code on the cards is read from the snippet files (between the "// show" and "// end" marks),
which scripts/lang/check.py compiles and runs. Animation times come from the narration's word
timings (public/shorts/rust-basics/audio/manifest.json), so run `npm run narrate -- rust-basics` first.
"""
import json, os, re, sys, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "rust-basics"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings (the cover is card 1) ----------
CARDS = json.load(open(os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")))["cards"]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0):
    """Start time of the nth occurrence of phrase in a card's narration."""
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase, c["text"])
    return c["words"][hits[nth]][0]


# ---------- snippets ----------
def shown(path):
    """The lines of a checked file between the show and end marks, without their common indent."""
    lines = open(os.path.join(HERE, path)).read().split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == "// show")
    b = next(i for i, l in enumerate(lines) if l.strip() == "// end")
    return textwrap.dedent("\n".join(lines[a + 1:b])).split("\n")


def output(path):
    return open(os.path.join(HERE, path)).read().split()


def out_lines(path):
    return open(os.path.join(HERE, path)).read().strip().split("\n")


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def gone(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    assert t_out > t_in, (t_in, t_out)
    return g("out", t_out, g("fade", t_in, inner))


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, code=False):
    a = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=MUT, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def mono(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600, code=True)


def caption(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def rect(x, y, w, h, fill=P, rx=10, stroke=None, dash=False, sw=2.5):
    s = f' stroke="{stroke}" stroke-width="{sw:g}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="6 5"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def chip(x, y, w, h, s, fill=LW, ink=G, fs=15, rx=8):
    return rect(x, y, w, h, fill, rx) + mono(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def cross(x, y, fs=26):
    return bold(x, y, "\u2717", fs, CORAL)


def tick(x, y, fs=24):
    return bold(x, y, "\u2713", fs, LIME)


KW = {"let", "mut", "fn", "if", "else", "loop", "break", "while", "for", "in", "const", "u64", "u32", "bool"}
TOKEN = re.compile(r'("[^"]*"|\'.\'|//.*|\b\w+\b|\s+|.)')


def spans(line):
    parts = []
    for t in TOKEN.findall(line):
        col = LIME if t in KW else MUT if t.startswith(('"', "'", "//")) else LW
        if parts and (parts[-1][1] == col or t.isspace()):
            parts[-1] = (parts[-1][0] + t, parts[-1][1])
        else:
            parts.append((t, col))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


CHAR = 0.6  # Fira Code advance, in ems


class Window:
    """A code window. Line i sits on baseline self.y(i)."""

    def __init__(self, lines, y0=6, fs=13, lh=21, x=8, w=344):
        self.lines, self.y0, self.fs, self.lh, self.x, self.w = lines, y0, fs, lh, x, w
        self.h = len(lines) * lh + 34

    def y(self, i):
        return self.y0 + 42 + i * self.lh

    def xs(self, i, col):
        """x of character col of line i (indent is drawn as 16px per four spaces)."""
        line = self.lines[i]
        ind = (len(line) - len(line.lstrip(" "))) // 4
        return self.x + 14 + 16 * ind + CHAR * self.fs * (col - ind * 4)

    def mark(self, i, col, n, fill=MID):
        return rect(self.xs(i, col) - 3, self.y(i) - 14, CHAR * self.fs * n + 6, 19, fill, 4)

    def bar(self, i, t_in, t_out=None, fill=MID):
        r = rect(self.x + 6, self.y(i) - 15, self.w - 12, self.lh - 2, fill, 4)
        return gone(t_in, t_out, r) if t_out is not None else g("fade", t_in, r)

    def walk(self, steps):
        """steps: (line, time) in order. Each highlight leaves when the next arrives."""
        return "".join(self.bar(i, t, steps[k + 1][1] - 0.05 if k + 1 < len(steps) else None)
                       for k, (i, t) in enumerate(steps))

    def frame(self):
        return (rect(self.x, self.y0, self.w, self.h, P, 12, MID, sw=2)
                + f'<circle cx="{self.x + 18}" cy="{self.y0 + 14}" r="4" fill="{CORAL}"/>'
                + f'<circle cx="{self.x + 32}" cy="{self.y0 + 14}" r="4" fill="{MUT}"/>'
                + f'<circle cx="{self.x + 46}" cy="{self.y0 + 14}" r="4" fill="{LIME}"/>')

    def text(self, i):
        line = self.lines[i].strip()
        if not line:
            return ""
        x = self.xs(i, len(self.lines[i]) - len(self.lines[i].lstrip(" ")))
        assert x + CHAR * self.fs * len(line) <= self.x + self.w - 6, ("line too wide", line)
        return (f'<text class="code" x="{x:g}" y="{self.y(i):g}" font-size="{self.fs}" '
                f'fill="{LW}">{spans(line)}</text>')

    def draw(self, under="", d=0.15, stagger=0.08, times=None):
        """under: highlights, drawn between the panel and the text. times: per line appear times."""
        out = [self.frame(), under]
        for i in range(len(self.lines)):
            if self.text(i):
                out.append(g("fade", times[i] if times else d + stagger * i, self.text(i)))
        return "".join(out)


figs = {}

# ---------- 1. Cover ----------
chips = [("let", 14, 30), ("mut", 14, 130), ("fn", 14, 230), ("if", 270, 30), ("loop", 270, 130), ("const", 270, 230)]
lock = (f'<path d="M158 98 v-22 a22 22 0 0 1 44 0 v22" fill="none" stroke="{LIME}" stroke-width="9" stroke-linecap="round"/>')
figs["Cover"] = "\n".join(
    [g("pop", 0.15 + 0.12 * i, chip(x, y, 76, 40, s, P, LW, 18)) for i, (s, x, y) in enumerate(chips)]
    + [g("drop", 0.9, lock),
       g("up", 0.5, rect(112, 98, 136, 112, LW, 18)
         + mono(180, 138, "gas", 20, G) + mono(180, 186, "100", 40, G)),
       caption("Fixed until you say mut", 1.5, y=284)])

# ---------- 2. The hook ----------
c = 2
hook = shown("fail/locked.rs")
assert hook == ["let gas = 100;", 'println!("gas &#123;gas&#125;");'.replace("&#123;", "{").replace("&#125;", "}"), "gas = 150;", 'println!("gas {gas}");']
w = Window(hook, lh=24, fs=14)
steps = [(0, T(c, "sets it to")), (1, T(c, "It prints")), (2, T(c, "Then it sets")), (3, T(c, "prints again"))]
t_ask = T(c, "Will you see")
slot = lambda y: rect(70, y, 220, 34, G, 8, MID, dash=True)
figs["LockedHook"] = "\n".join([
    w.draw(w.walk(steps)),
    g("fade", 0.6, bold(180, 166, "what the program asks for") + slot(178) + slot(220)),
    g("pop", steps[1][1] + 0.3, mono(180, 200, "gas 100", 16, LW)),
    g("pop", steps[3][1] + 0.3, mono(180, 242, "gas 150", 16, LW)),
    g("pop", t_ask + 0.4, bold(320, 225, "?", 46, LIME) + bold(40, 225, "?", 46, LIME)),
    caption("Will it even build?", T(c, "two lines") + 0.5, y=286),
])

# ---------- 4. Locked by default ----------
c = 4
lines = [shown("fail/locked.rs")[0], shown("fail/locked.rs")[2]]
w = Window(lines, lh=23, fs=14)
t_let, t_jar = T(c, "word let"), T(c, "Think of a sealed")
t_new, t_err, t_says = T(c, "Putting a new"), T(c, "compile error"), T(c, "Rust says")
assert "cannot assign twice to immutable variable `gas`" in open(os.path.join(HERE, "fail/locked.err")).read()
jar = (rect(52, 122, 112, 88, "none", 22, LW, sw=4) + rect(64, 110, 88, 16, LIME, 6)
       + rect(72, 135, 72, 24, LIME, 6) + mono(108, 152, "gas", 15, G)
       + mono(108, 193, "100", 28, LW))
padlock = (f'<path d="M100 108 v-6 a8 8 0 0 1 16 0 v6" fill="none" stroke="{LW}" stroke-width="3.5"/>'
           + rect(97, 108, 22, 17, LW, 4))
figs["LockedByDefault"] = "\n".join([
    w.draw(w.bar(0, t_let, t_new - 0.05) + w.bar(1, t_new, fill="#6b3327"), times=[0.2, t_new - 0.1]),
    g("pop", t_jar, jar),
    g("pop", T(c, "name is locked"), padlock),
    g("fade", t_new, f'<g class="move" style="--d:{t_new + 0.2:.2f}s;--dx:60px">'
      + g("shake", t_err, chip(186, 114, 60, 34, "150", CORAL, INK, 16)) + "</g>"),
    g("pop", t_err + 0.1, cross(276, 142, 34)),
    g("fade", t_err + 0.3, bold(268, 176, "compile error", 14, CORAL)),
    g("up", t_says, rect(8, 224, 344, 62, P, 10, CORAL, sw=2)
      + mono(20, 249, "error[E0384]: cannot assign twice", 13, CORAL, "start")
      + mono(20, 272, "to immutable variable `gas`", 13, CORAL, "start")),
])

# ---------- 5. mut unlocks it ----------
c = 5
lines = shown("examples/unlocked.rs")
want = out_lines("examples/unlocked.out")
assert want == ["gas 100", "gas 150"]
w = Window(lines, lh=23, fs=14)
t_mut, t_may = T(c, "mut after"), T(c, "may change")
t_p1, t_then = T(c, "prints one"), T(c, "then one")
col = lines[0].index("mut")
jar_open = (rect(60, 182, 104, 84, "none", 22, LW, sw=4)
            + rect(76, 195, 72, 23, LIME, 6) + mono(112, 212, "gas", 15, G))
lid = f'<g transform="rotate(-17 90 158)">{rect(46, 150, 88, 16, LIME, 6)}</g>'
figs["MutUnlocks"] = "\n".join([
    w.draw(g("pop", t_mut, w.mark(0, col, 3, "#3f7a3a"))
           + w.walk([(1, t_p1), (2, t_then - 0.3), (3, t_then + 0.5)])),
    g("fade", 0.6, jar_open),
    g("fade", 0.6, g("out", t_may - 0.05, rect(68, 172, 88, 14, LIME, 6))),
    g("fade", t_may, lid),
    g("fade", 0.9, g("out", t_then - 0.1, mono(112, 251, "100", 28, LW))),
    g("pop", t_then, mono(112, 251, "150", 28, LIME)),
    g("fade", 1.0, rect(176, 150, 170, 110, P, 10) + bold(261, 172, "output")),
    g("pop", t_p1 + 0.2, mono(196, 207, want[0], 16, LW, "start")),
    g("pop", t_then + 0.7, mono(196, 240, want[1], 16, LIME, "start")),
    caption("mut says: this will change", T(c, "tells every reader"), y=286),
])

# ---------- 6. Shadowing walk ----------
c = 6
lines = shown("examples/shadow.rs")
want = out_lines("examples/shadow.out")
assert want == ["in 12", "out 6"]
w = Window(lines, lh=21, fs=13)
t5, t6 = T(c, "Fee starts"), T(c, "A new fee is")
t_open, t_in, t_dbl = T(c, "Inside the braces"), T(c, "another new fee"), T(c, "doubles it")
t_pr, t_close, t_out = T(c, "so it prints"), T(c, "At the closing"), T(c, "outside prints")


def var(x, y, val, fill=LW, ink=G, w_=78):
    return rect(x, y, w_, 46, fill, 9) + mono(x + w_ / 2, y + 17, "fee", 13, ink) + mono(x + w_ / 2, y + 39, val, 20, ink)


figs["ShadowWalk"] = "\n".join([
    w.draw(w.walk([(0, t5), (1, t6), (2, t_open), (3, t_in), (4, t_pr), (5, t_close), (6, t_out - 0.3)])),
    g("pop", t5 + 0.2, var(14, 202, "5")),
    g("fade", t6 + 0.3, var(14, 202, "5", MID, MUT) + bold(53, 263, "shadowed", 12, MUT)),
    g("pop", t6 + 0.3, var(116, 202, "6", LIME, G)),
    gone(t_open + 0.2, t_close + 0.6, rect(226, 192, 126, 76, "none", 12, MUT, dash=True)
         + bold(289, 285, "inner braces", 12)),
    gone(t_dbl, t_close + 0.6, var(246, 198, "12", LW, G, 86)),
    g("fade", 1.0, bold(16, 285, "output", 12, MUT, "start")),
    g("pop", t_pr + 0.4, mono(68, 286, want[0], 15, LW, "start")),
    g("pop", t_out + 0.7, mono(140, 286, want[1], 15, LIME, "start")),
])

# ---------- 7. Shadowing may change the type ----------
c = 7
a, b = shown("examples/retype.rs"), shown("fail/mut_type.rs")
w1 = Window(a, y0=6, lh=22, fs=14)
w2 = Window(b, y0=150, lh=22, fs=14)
t_a1, t_a2 = T(c, "memo starts"), T(c, "then becomes")
t_five = T(c, "five")
t_mut, t_fail, t_keep = T(c, "Try the same"), T(c, "build fails"), T(c, "keeps its type")
assert open(os.path.join(HERE, "fail/mut_type.err")).read().strip() == "expected `&str`, found `usize`"
figs["RetypeByShadow"] = "\n".join([
    w1.draw(w1.walk([(0, t_a1), (1, t_a2)])),
    g("pop", t_a1 + 0.3, chip(20, 98, 96, 32, '"hello"') + bold(68, 144, "text", 12)),
    g("fade", t_a2, f'<path d="M126 114 H196 m-9 -7 l9 7 l-9 7" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'),
    g("pop", t_five, chip(208, 98, 64, 32, "5", LIME, G, 18) + bold(240, 144, "number", 12)),
    g("pop", t_five + 0.3, tick(316, 123, 28)),
    g("fade", t_mut, w2.draw(w2.walk([(0, t_mut + 0.1), (1, T(c, "with mut") + 0.2)]),
                             times=[t_mut + 0.1, t_mut + 0.35])),
    g("up", t_fail, mono(20, 257, "expected `&str`, found `usize`", 13, CORAL, "start") + cross(332, 260)),
    caption("mut keeps the type", t_keep, y=286, color=CORAL),
])

# ---------- 8. Scalar types ----------
c = 8
lines = shown("examples/types.rs")
rows = [l.split() for l in out_lines("examples/types.out")]
kinds = [r[1] for r in rows]
sizes = [int(r[2]) for r in rows]
assert kinds == ["i32", "f64", "bool", "char", "u64", "usize"] and sizes == [4, 8, 1, 4, 8, 8], rows
t_code = [T(c, "whole number"), T(c, "decimal"), T(c, "true or false"), T(c, "character"), T(c, "Often"), T(c, "Often") + 0.2]
t_comp = T(c, "compiler works")
t_type = [t_comp + 0.15 * k for k in range(4)] + [t_comp + 0.0, t_comp + 0.6]
t_i, t_f, t_size, t_14 = T(c, "whole numbers get"), T(c, "decimals sixty"), T(c, "fixed size"), T(c, "part fourteen")
el = [g("fade", 0.3, bold(14, 16, "your code", 12, MUT, "start") + bold(225, 16, "type", 12) + bold(301, 16, "bytes (64-bit)", 12))]
for i, line in enumerate(lines):
    y = 26 + i * 39
    assert len(line) * CHAR * 13 < 180, line
    el.append(g("fade", t_code[i], rect(8, y, 344, 33, P, 8)
                + f'<text class="code" x="16" y="{y + 21}" font-size="13" fill="{LW}">{spans(line)}</text>'))
    el.append(g("pop", t_type[i], chip(198, y + 4, 56, 25, kinds[i], LIME, G, 13, 6)))
    el.append(g("grow", t_size + 0.1 * i, "".join(rect(266 + 10 * k, y + 9, 8, 15, LIME, 2) for k in range(sizes[i]))))
el.append(gone(t_i, t_f - 0.05, rect(6, 24, 348, 37, "none", 9, LIME)))
el.append(gone(t_f, t_size - 0.05, rect(6, 63, 348, 37, "none", 9, LIME)))
el.append(caption("Past the size? See Part 14.", t_14, y=281))
figs["ScalarTypes"] = "\n".join(el)

# ---------- 9. No silent conversion ----------
c = 9
lines = shown("fail/mix.rs")
fixed = shown("examples/mix_fixed.rs")
assert open(os.path.join(HERE, "fail/mix.err")).read().strip() == "expected `u64`, found `u32`"
assert out_lines("examples/mix_fixed.out") == ["105"]
w = Window(lines, lh=22, fs=14)
t_add, t_differ, t_stop = T(c, "fee is added"), T(c, "Their integer"), T(c, "build stops")
t_conv, t_sum = T(c, "You convert"), T(c, "then the sum")
w2 = Window(fixed, y0=204, lh=22, fs=13)
figs["NoMixing"] = "\n".join([
    w.draw(w.walk([(2, t_add)])),
    g("pop", t_add, chip(16, 116, 144, 38, "100") + mono(88, 170, "u64", 13, LIME)),
    g("fade", t_add, bold(182, 143, "+", 24, LW)),
    g("fade", t_add + 0.2, g("out", t_conv + 0.6, chip(204, 116, 72, 38, "5") + mono(240, 170, "u32", 13, CORAL))),
    g("pop", t_conv + 0.8, chip(204, 116, 144, 38, "5") + mono(276, 170, "u64", 13, LIME)),
    g("pop", t_differ + 0.4, f'<g class="shake" style="--d:{t_stop:.2f}s">'
      + g("out", t_conv + 0.6, cross(314, 144, 32)) + "</g>"),
    gone(t_stop, t_conv + 0.6, mono(180, 193, "expected `u64`, found `u32`", 13, CORAL)),
    g("up", t_conv, w2.draw("", times=[t_conv + 0.3])),
    g("pop", t_sum, mono(180, 288, "sum = 105  \u2713", 16, LIME)),
])

# ---------- 10. Functions ----------
c = 10
lines = shown("examples/function.rs")
assert lines == ["fn cost(gas: u64, price: u64) -> u64 {", "    gas * price", "}"]
assert out_lines("examples/function.out") == ["63000"]
w = Window(lines, lh=22, fs=13)
t_in, t_res, t_mach = T(c, "Each input needs"), T(c, "so does the result"), T(c, "Think of a machine")
t_gas, t_price, t_prod, t_outp = T(c, "Gas and"), T(c, "price go"), T(c, "their product"), T(c, "comes out")
under = (g("pop", t_in, w.mark(0, lines[0].index("gas"), len("gas: u64"), "#3f7a3a")
           + w.mark(0, lines[0].index("price"), len("price: u64"), "#3f7a3a"))
         + g("pop", t_res, w.mark(0, lines[0].index("-> u64"), 6, "#3f7a3a"))
         + w.bar(1, t_prod))
machine = (rect(70, 164, 220, 68, LW, 14) + mono(180, 221, "gas * price", 16, G)
           + rect(152, 228, 56, 12, MID, 5))
figs["FunctionTypes"] = "\n".join([
    w.draw(under),
    g("pop", t_mach, machine + mono(116, 150, "gas: u64", 13, MUT) + mono(244, 150, "price: u64", 13, MUT)),
    g("fade", t_gas, f'<g class="move" style="--d:{t_gas + 0.4:.2f}s;--dy:-58px">' + chip(83, 172, 66, 26, "21000", G, LW, 14) + "</g>"),
    g("fade", t_price, f'<g class="move" style="--d:{t_price + 0.4:.2f}s;--dy:-58px">' + chip(211, 172, 66, 26, "3", G, LW, 14) + "</g>"),
    g("fade", t_outp, f'<g class="move" style="--d:{t_outp:.2f}s;--dy:-30px">' + chip(136, 246, 88, 32, "63000", LIME, G, 17) + "</g>"),
    g("fade", t_mach + 0.3, mono(262, 267, "-> u64", 14, LIME)),
])

# ---------- 11. A block has a value ----------
c = 11
lines = shown("examples/block.rs")
assert out_lines("examples/block.out") == ["105"]
w = Window(lines, lh=23, fs=14)
t_block, t_stmt, t_nothing = T(c, "A block is code"), T(c, "A line with let"), T(c, "gives nothing")
t_last, t_nosemi, t_leave = T(c, "The last line"), T(c, "no semicolon"), T(c, "its value leaves")
t_base, t_105, t_take = T(c, "Base plus"), T(c, "one hundred and five"), T(c, "total takes")
brace = f'<path d="M186 {w.y(1) - 13} h8 v40 h-8" fill="none" stroke="{MUT}" stroke-width="2.5"/>'
figs["BlockValue"] = "\n".join([
    w.draw(w.bar(1, t_stmt, t_last - 0.05) + w.bar(2, t_stmt, t_last - 0.05) + w.bar(3, t_last)),
    g("fade", t_stmt + 0.3, brace + bold(202, w.y(1) + 8, "statements", 13, MUT, "start")
      ) + g("fade", t_nothing, bold(202, w.y(1) + 24, "give nothing back", 12, MUT, "start")),
    g("pop", t_nosemi, bold(202, w.y(3), "\u2190 no semicolon", 13, LIME, "start")),
    g("pop", t_base, chip(20, 176, 72, 34, "100") + mono(56, 228, "base", 13, MUT)),
    g("fade", t_base + 0.3, bold(108, 201, "+", 22, LW)),
    g("pop", t_base + 0.4, chip(124, 176, 56, 34, "5") + mono(152, 228, "tip", 13, MUT)),
    g("fade", t_105, f'<path d="M190 196 Q236 196 250 232 m-11 -5 l11 7 l3 -13" fill="none" stroke="{LW}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'),
    g("up", 1.0, rect(246, 244, 100, 40, "none", 9, MUT, dash=True) + mono(296, 238, "total", 13, MUT)),
    g("fade", t_105, f'<g class="move" style="--d:{t_take:.2f}s;--dy:-76px">' + chip(246, 176 + 68, 100, 40, "105", LIME, G, 18) + "</g>"),
    caption("The block's value is 105", t_take + 0.8, y=276, fs=13).replace('x="180"', 'x="124"'),
])

# ---------- 12. A semicolon throws it away ----------
c = 12
lines = shown("fail/semicolon.rs")
assert lines == ["fn cost(gas: u64, price: u64) -> u64 {", "    gas * price;", "}"]
assert open(os.path.join(HERE, "fail/semicolon.err")).read().strip() == "expected `u64`, found `()`"
bare = [lines[0], lines[1][:-1], lines[2]]
w = Window(bare, lh=22, fs=13)
t_semi, t_thrown = T(c, "Put a semicolon"), T(c, "thrown away")
t_unit, t_prom, t_fail, t_tell = T(c, "returns the empty"), T(c, "You promised"), T(c, "build fails"), T(c, "tells you to")
semi_x = w.xs(1, len(bare[1]))
figs["LostValue"] = "\n".join([
    w.draw(w.bar(1, t_semi, fill="#6b3327")),
    g("pop", t_semi + 0.2, mono(semi_x, w.y(1), ";", 18, CORAL, "start")),
    g("fade", 1.0, g("out", t_thrown + 0.7, f'<g class="move" style="--d:{t_thrown:.2f}s;--dx:-150px">'
                     + chip(230, 116, 90, 32, "63000", LW, G, 15) + "</g>")),
    g("fade", t_thrown, rect(226, 110, 98, 44, "none", 9, CORAL, dash=True) + bold(275, 172, "thrown away", 13, CORAL)),
    g("pop", t_prom, bold(70, 194, "promised", 13) + chip(30, 202, 80, 34, "u64", LIME, G, 16)),
    g("pop", t_unit, bold(290, 194, "returned", 13) + chip(250, 202, 80, 34, "()", CORAL, INK, 16)),
    g("pop", t_fail, bold(180, 228, "\u2260", 30, CORAL)),
    g("fade", t_fail + 0.2, mono(180, 263, "expected `u64`, found `()`", 13, CORAL)),
    g("up", t_tell, mono(180, 288, "help: remove this semicolon", 13, LIME)),
])

# ---------- 13. if is an expression ----------
c = 13
lines = shown("examples/if_value.rs")
assert out_lines("examples/if_value.out") == ["fast"]
assert open(os.path.join(HERE, "fail/if_number.err")).read().strip() == "expected `bool`, found integer"
bad = shown("fail/if_number.rs")[0]
assert bad == "if gas {"
w = Window(lines, lh=22, fs=14)
t_gas, t_above, t_fast = T(c, "Gas is"), T(c, "above one"), T(c, "speed becomes")
t_both, t_same, t_cond, t_bare = T(c, "Both branches"), T(c, "same type"), T(c, "The condition"), T(c, "bare number")
under = w.bar(0, t_gas, t_above - 0.05) + w.bar(1, t_above, t_fast - 0.05) + w.bar(2, t_fast, t_both - 0.05)
under += w.bar(2, t_both, t_cond - 0.05) + w.bar(4, t_both, t_cond - 0.05) + w.bar(1, t_cond)
figs["IfValue"] = "\n".join([
    w.draw(under),
    g("fade", 0.9, mono(56, 202, "speed", 15, LW) + rect(100, 178, 120, 38, "none", 9, MUT, dash=True)),
    g("pop", t_fast + 0.3, chip(100, 178, 120, 38, '"fast"', LIME, G, 17)),
    g("pop", t_same, bold(288, 195, "both arms", 13, LIME) + bold(288, 212, "give text", 13, LIME)),
    g("up", t_cond, rect(8, 228, 344, 62, P, 10, CORAL, sw=2) + mono(20, 253, bad, 14, LW, "start")),
    g("pop", t_bare, cross(330, 260) + mono(20, 278, "expected `bool`, found integer", 13, CORAL, "start")),
])

# ---------- 14. loop returns a value ----------
c = 14
lines = shown("examples/loop_value.rs")
assert out_lines("examples/loop_value.out") == ["30"]
w = Window(lines, lh=21, fs=13)
t_word, t_rep = T(c, "word loop"), T(c, "repeats")
t1, t2, t3 = T(c, "to one"), T(c, "then two"), T(c, "then three")
t_at, t_brk, t_ten, t_res = T(c, "At three"), T(c, "break carries"), T(c, "tries times"), T(c, "So result")
steps = [(0, t_word - 0.6), (1, t_word), (2, t1 - 0.4), (3, t1 + 0.25), (2, t2), (3, t2 + 0.25),
         (2, t3), (3, t3 + 0.35), (4, t_brk)]
vals = [("0", 0.8), ("1", t1), ("2", t2 + 0.1), ("3", t3 + 0.1)]
tries = []
for k, (v, t) in enumerate(vals):
    el = g("fade", t, mono(92, 260, v, 28, LW))
    tries.append(g("out", vals[k + 1][1] - 0.05, el) if k + 1 < len(vals) else el)
figs["LoopValue"] = "\n".join([
    w.draw(w.walk(steps)),
    g("fade", 0.6, rect(46, 222, 92, 50, P, 9) + mono(92, 214, "tries", 13, MUT)),
    "".join(tries),
    g("fade", 0.6, rect(222, 222, 92, 50, "none", 9, MUT, dash=True) + mono(268, 214, "result", 13, MUT)),
    g("pop", t_at, bold(92, 290, "three: stop", 13, LIME)),
    g("fade", t_ten, f'<g class="move" style="--d:{t_res:.2f}s;--dx:-88px;--dy:-100px">' + chip(222, 222, 92, 50, "30", LIME, G, 24) + "</g>"),
])

# ---------- 15. while and for ----------
c = 15
lines = shown("examples/ranges.rs")
assert len(lines) == 8, lines
o = out_lines("examples/ranges.out")
assert o == ["3", "2", "1", "1", "2", "3", "1", "2", "3", "4"]
w = Window(lines, lh=21, fs=13)
t_wh, t_c3, t_c2, t_c1 = T(c, "A while loop"), T(c, "three"), T(c, "two one"), T(c, "one", 1)
t_for, t_stop, t_eq, t_inc = T(c, "A for loop"), T(c, "Two dots"), T(c, "Add an equals"), T(c, "end is included")
under = w.bar(1, t_wh, t_for - 0.05) + w.bar(5, t_for)


def num(x, y, v, fill=LW, ink=G):
    return chip(x, y, 36, 30, v, fill, ink, 16)


el = [w.draw(under),
      g("fade", 0.7, mono(14, 241, "while", 14, MUT, "start") + mono(14, 280, "1..4", 14, MUT, "start"))]
for i, (v, t) in enumerate(zip(o[:3], [t_c3, t_c2, t_c1])):
    el.append(g("pop", t, num(84 + 44 * i, 221, v)))
for i, v in enumerate(o[3:6]):
    el.append(g("pop", t_for + 0.5 + 0.4 * i, num(84 + 44 * i, 260, v)))
el.append(g("fade", t_stop, g("out", t_eq, rect(216, 260, 36, 30, "none", 8, CORAL, dash=True) + mono(234, 280, "4", 16, CORAL))))
el.append(g("fade", t_stop + 0.2, g("out", t_eq, bold(306, 280, "end left out", 13, CORAL))))
el.append(g("pop", t_eq, mono(306, 280, "1..=4", 16, LIME)))
el.append(g("pop", t_inc, num(216, 260, "4", LIME, G)))
figs["WhileAndFor"] = "\n".join(el)

# ---------- 16. Constants ----------
c = 16
lines = shown("examples/constant.rs")
assert lines[0] == "const MAX_GAS: u64 = 30_000_000;" and out_lines("examples/constant.out") == ["true"]
w = Window(lines, lh=22, fs=13)
t_decl, t_type, t_never = T(c, "A constant is declared"), T(c, "always with its type"), T(c, "never changes")
t_known, t_outside, t_read, t_caps = T(c, "Its value must"), T(c, "live outside"), T(c, "can read"), T(c, "By habit")
under = (w.bar(0, t_decl, t_known - 0.05)
         + g("pop", t_type, w.mark(0, lines[0].index(": u64"), 5, "#3f7a3a"))
         + g("pop", t_caps, w.mark(0, lines[0].index("MAX_GAS"), 7, "#3f7a3a")))
arrow = lambda x1, x2: (f'<path class="draw" style="--d:{t_read:.2f}s" pathLength="1" d="M{x1} 215 L{x2} 244" '
                        f'fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>')
figs["ConstantFixed"] = "\n".join([
    w.draw(under),
    g("pop", t_known, rect(96, 164, 168, 50, LW, 10) + mono(180, 184, "MAX_GAS", 14, G) + mono(180, 206, "30_000_000", 15, G)),
    g("pop", t_never, rect(280, 184, 26, 20, LIME, 4)
      + f'<path d="M286 184 v-7 a7 7 0 0 1 14 0 v7" fill="none" stroke="{LIME}" stroke-width="3.5"/>'),
    g("fade", T(c, "compiled"), bold(48, 184, "set at", 13, LIME) + bold(48, 201, "compile time", 13, LIME)),
    g("up", t_outside, chip(40, 246, 96, 32, "fits", P, LW, 14) + chip(224, 246, 96, 32, "any fn", P, LW, 14)),
    arrow(140, 92), arrow(220, 268),
    g("fade", t_caps + 0.4, bold(180, 296 - 4, "CAPITAL LETTERS by habit", 13, LIME)),
])

for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    for tag in re.findall(r"<[a-z]+ [^>]*>", body):
        assert tag.count(" class=") <= 1, (name, tag)
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures written to", OUT)
