"""Generate the rust-patterns short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/rust-patterns/figures.py src/components/shorts/figures/rust-patterns
Code shown on the cards is read from the checked snippets next to this file (the lines between
the [card]/[call] and [end] comments). Animation timings come from the narration's word timings in
public/shorts/rust-patterns/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "rust-patterns"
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


def compile_error(name, *shown):
    """Compile fail/<name>.rs and check that each shown piece is in rustc's own output."""
    p = subprocess.run(["rustc", "--edition", "2024", "--crate-type", "bin", "-o", "/tmp/claude-1000/lang-target/rust-patterns/figure-check", os.path.join(HERE, "fail", name + ".rs")],
                       capture_output=True, text=True)
    assert p.returncode != 0, name
    for s in shown:
        assert s in p.stderr, (name, s, p.stderr)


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


TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)\'|//.*$|\b(?:fn|let|mut|for|in|match|if|else|while|return|struct|enum)\b|\w+|\s+|.')


def colour_line(line, bad=False):
    parts = []
    for tok in TOKEN.findall(line):
        if bad:
            col = CORAL
        elif tok[0] in "\"'" or tok.startswith("//"):
            col = MUT
        elif tok in ("fn", "let", "mut", "for", "in", "match", "if", "else", "while", "return", "struct", "enum"):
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


def val(x, y, w, s, fill=LW, ink=G, h=34, fs=15, stroke=None):
    return cell(x, y, w, h, s, fill, ink, fs, stroke)


def slot(x, y, w, s, color=LIME, h=34, fs=15, hole=False):
    """A stencil slot: an outline drawn over or beside a value. A hole is dashed."""
    return rect(x, y, w, h, "none" if not hole else P, 7, color, 3, hole) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, color, code=True, weight=600)


def mark_ok(x, y, d, ok=True, fs=18):
    return g("pop", d, txt(x, y, "\u2713" if ok else "\u2717", fs, LIME if ok else CORAL, weight=600))


def label(x, y, s, fill=MUT, fs=13, anchor="middle", code=False, weight=None):
    return txt(x, y, s, fs, fill, anchor, code, weight)


# ---------- cover: a stencil over a row of values ----------
vals = [(20, 72, "7"), (100, 104, '"ana"'), (212, 56, "40"), (276, 64, "true")]
pats = [(20, 72, "7", False), (100, 104, "_", True), (212, 56, "fee", False), (276, 64, "..", True)]
figs["Cover"] = "\n".join([
    g("fade", 0.1, label(20, 38, "the pattern", LIME, 15, "start", weight=600)),
    *[g("drop", 0.4 + 0.12 * i, slot(x, 50, w, s, MUT if hole else LIME, 40, 17, hole)) for i, (x, w, s, hole) in enumerate(pats)],
    *[g("up", 0.2, val(x, 116, w, s, LW, G, 40, 16)) for x, w, s in vals],
    g("fade", 0.3, label(20, 182, "the value", LW, 15, "start", weight=600)),
    arrow("M240 160 V214", (240, 218, "d"), 1.3, LIME, 3),
    g("pop", 1.7, label(186, 246, "fee =", LIME, 16, code=True, weight=600) + val(214, 224, 56, "40", LIME)),
    cap("Check the shape. Take the parts.", 2.0, 286, LW, 15),
])

# ---------- card 2: which arm? ----------
hook = snippet("examples/hook.rs")
assert output("hook") == ["got 5", "y is 10"]
t_x, t_y, t_arm, t_q = T(2, "X holds"), T(2, "Y holds"), T(2, "The second arm"), T(2, "Does that arm")
figs["WhichArm"] = "\n".join([
    code(hook, lh=18, y0=6, dots=False, marks=[(0, t_x, t_y, MID), (1, t_y, t_arm, MID), (4, t_arm, None, MID)]),
    g("pop", t_x, label(20, 204, "x =", LW, 16, "start", code=True, weight=600) + val(58, 182, 100, "Some(5)")),
    g("pop", t_y, label(212, 204, "y =", LW, 16, "start", code=True, weight=600) + val(250, 182, 60, "10")),
    g("fade", t_q, f'<path d="M108 222 C108 252 280 252 280 222" fill="none" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="6 5"/>'),
    g("pop", t_q + 0.3, rect(172, 226, 44, 36, G, 18, CORAL) + label(194, 252, "?", CORAL, 22, weight=600)),
    cap("Compare, or something else?", t_q + 0.8, 288, LW),
])

# ---------- card 4: a name catches ----------
lines = hook[2:8]
t_lit, t_name, t_fits, t_new, t_after = T(4, "A plain value"), T(4, "A plain name"), T(4, "fits anything"), T(4, "brand new variable"), T(4, "After the match")
figs["NameCatches"] = "\n".join([
    code(lines, y0=6, lh=18, dots=False, marks=[(1, t_lit, t_name, MID), (2, t_name, None, MID)]),
    g("fade", 0.4, label(64, 148, "value", MUT) + val(14, 158, 100, "Some(5)")),
    during(t_lit, t_name, g("drop", t_lit, slot(174, 158, 110, "Some(50)", CORAL)) + g("fade", t_lit + 0.7, g("shake", t_lit + 0.7, label(314, 182, "\u2717", CORAL, 22, weight=600)))
           + label(229, 212, "5 is not 50", CORAL)),
    g("fade", t_name, g("drop", t_name, slot(174, 158, 110, "Some(y)", LIME))),
    mark_ok(314, 182, t_fits, fs=22),
    g("fade", t_new, label(130, 244, "new y =", LIME, 15, "end", code=True, weight=600)),
    g("fade", t_new, g("move", t_new, val(140, 222, 48, "5", LIME), ";--dx:-90px;--dy:-64px")),
    g("fade", t_after, label(272, 244, "old y =", LW, 15, "end", code=True, weight=600) + val(282, 222, 56, "10")),
    cap("y was never compared with 10", t_after + 0.8, 286),
])

# ---------- card 5: match guard ----------
fn = snippet("examples/guard.rs")
assert output("guard") == ["different", "same", "empty"]
t_if, t_shape, t_test, t_five, t_next, t_ten = T(5, "Write an if"), T(5, "The shape must"), T(5, "then the test"), T(5, "Five is not ten"), T(5, "moves to the next"), T(5, "Ten passes")


def gate(y, d_shape, d_test, v, ok):
    return (g("fade", d_shape - 0.2, val(10, y, 92, f"Some({v})")) + g("pop", d_shape, label(120, y + 23, "\u2713", LIME, 18, weight=600) + label(120, y + 46, "shape", MUT, 12))
            + g("pop", d_test, rect(138, y, 104, 34, P, 8, LIME if ok else CORAL) + label(190, y + 23, f"{v} == 10", LW, 14, code=True, weight=600))
            + mark_ok(260, y + 23, d_test + 0.35, ok))


figs["GuardTest"] = "\n".join([
    code(fn, y0=6, lh=17, dots=False, marks=[(3, t_if, t_next, MID), (4, t_next, t_ten - 0.5, MID), (3, t_ten - 0.5, None, MID)]),
    g("fade", t_if, label(190, 176, "guard: y is 10", MUT)),
    gate(182, t_shape, max(t_five, t_test), 5, False),
    g("pop", t_next + 0.3, label(312, 204, output("guard")[0], CORAL, 13, code=True, weight=600)),
    gate(240, t_ten - 0.4, t_ten + 0.2, 10, True),
    g("pop", t_ten + 0.9, label(312, 262, output("guard")[1], LIME, 13, code=True, weight=600)),
])

# ---------- card 6: tuple, slot by slot ----------
fn = snippet("examples/tuple.rs")
assert output("tuple")[0] == "on y at 7"
t_top, t_val = T(6, "tried from the top"), T(6, "Our value")
a1, a2, a3, t_y = T(6, "The first arm"), T(6, "The second wants"), T(6, "The third fits"), T(6, "y catches")


def try_row(pats, oks, name):
    out = ""
    for i, (s, ok) in enumerate(zip(pats, oks)):
        x = 96 + i * 92
        out += slot(x, 232, 72, s, LIME if ok else CORAL)
    return out + label(54, 255, name, MUT, 13)


figs["TupleSlots"] = "\n".join([
    code(fn, y0=6, lh=18, dots=False, marks=[(2, a1, a2, MID), (3, a2, a3, MID), (4, a3, None, MID)]),
    g("fade", t_val, label(54, 207, "value", MUT) + val(96, 184, 72, "0") + val(188, 184, 72, "7")),
    during(a1, a2, g("drop", a1, try_row(["0", "0"], [True, False], "arm 1")) + g("fade", a1 + 0.9, g("shake", a1 + 0.9, label(224, 284, "\u2717 7 is not 0", CORAL, 13, "start", weight=600)))),
    during(a2, a3, g("drop", a2, try_row(["x", "0"], [True, False], "arm 2")) + g("fade", a2 + 0.9, g("shake", a2 + 0.9, label(224, 284, "\u2717 7 is not 0", CORAL, 13, "start", weight=600)))),
    g("fade", a3, g("drop", a3, try_row(["0", "y"], [True, True], "arm 3"))),
    mark_ok(284, 255, a3 + 0.8),
    g("pop", t_y, label(224, 290, "y = 7", LIME, 17, code=True, weight=600)),
])

# ---------- card 7: nested shapes ----------
fn = snippet("examples/nest.rs")
assert output("nest") == ["free", "bob", "empty"]
t_in, a1, t_dots, t_five, a2, t_pull = T(7, "inside shapes"), T(7, "The first arm"), T(7, "two dots skip"), T(7, "This fee is five"), T(7, "the next arm"), T(7, "pulls out")
figs["NestShapes"] = "\n".join([
    code(fn, y0=6, lh=18, dots=False, marks=[(2, a1, a2, MID), (3, a2, None, MID)]),
    g("fade", 0.5, rect(8, 162, 344, 76, "none", 12, LW, 2) + label(20, 181, "Some", LW, 14, "start", code=True, weight=600)
      + rect(70, 172, 272, 56, P, 10, MID) + label(82, 204, "Tx", LW, 14, "start", code=True, weight=600)
      + label(137, 184, "from", MUT, 12, code=True) + val(108, 191, 58, '"bob"', LW, G, 30, 13)
      + label(232, 184, "fee", MUT, 12, code=True) + val(208, 191, 48, "5", LW, G, 30, 13)),
    during(a1, a2, g("fade", a1 + 0.1, rect(204, 188, 56, 36, "none", 7, CORAL, 3)) + g("fade", t_dots, slot(266, 191, 64, "..", MUT, 30, 15, True))
           + g("fade", t_five, g("shake", t_five, label(232, 260, "fee: 0 \u2717 it is 5", CORAL, 14, code=True, weight=600)))),
    g("fade", a2, rect(104, 188, 66, 36, "none", 7, LIME, 3)),
    arrow("M137 228 V250", (137, 254, "d"), t_pull, LIME, 3),
    g("pop", t_pull + 0.4, val(108, 260, 58, '"bob"', LIME, G, 30, 13) + label(178, 280, "from is returned", LIME, 13, "start", weight=600)),
])

# ---------- card 8: ranges ----------
fn = snippet("examples/range.rs")
assert output("range") == ["pending", "seen", "likely", "settled"]
t_bar, t_incl, t_open, t_all = T(8, "A bar means"), T(8, "Two dots with"), T(8, "A range with no end"), T(8, "these arms cover")


def seg(x, w, rng, name, d, fill):
    return g("pop", d, rect(x, 196, w, 34, fill, 6) + label(x + w / 2, 218, rng, G, 14, code=True, weight=600) + label(x + w / 2, 248, name, LW, 13))


figs["RangeArms"] = "\n".join([
    code(fn, y0=6, lh=18, dots=False, marks=[(3, t_bar, t_incl, MID), (4, t_incl, t_open, MID), (5, t_open, t_all, MID)]),
    g("fade", 0.4, rect(8, 196, 344, 34, P, 6, MID) + label(8, 186, "every u32 count", MUT, 13, "start")),
    g("fade", t_bar - 0.4, seg(8, 44, "0", "pending", 0.6, LW)),
    g("fade", t_bar, seg(55, 66, "1 2", "seen", t_bar, LIME)),
    g("fade", t_incl, seg(124, 112, "3 to 11", "likely", t_incl, LW)),
    g("fade", t_open, seg(239, 113, "12 and up", "settled", t_open, LIME)),
    arrow("M300 264 H346", (349, 264, "r"), t_open + 0.4, LIME),
    cap("No gap, so no catch all.", t_all, 290, LIME),
])

# ---------- card 9: at binding ----------
fn = snippet("examples/bind.rs")
assert output("bind") == ["short: 2", "deep: 9"]
t_rng, t_noname, t_front, t_test, t_two, t_holds = T(9, "A range checks"), T(9, "no name"), T(9, "Put a name"), T(9, "test the value"), T(9, "depth of two"), T(9, "name holds two")
ruler = "".join(cell(112 + i * 36, 176, 32, 32, str(i + 1), P, LW, 14) for i in range(6))
figs["KeepValue"] = "\n".join([
    code(fn, y0=6, lh=18, dots=False, marks=[(3, t_front, None, MID)]),
    g("fade", t_rng, ruler + rect(108, 172, 218, 40, "none", 8, LIME, 3) + label(217, 230, "1..=6", LIME, 14, code=True, weight=600)),
    during(t_noname, t_front, label(217, 254, "5 or 2? no name to say", CORAL, 13)),
    g("fade", t_two - 0.3, label(52, 168, "depth", MUT) + val(24, 176, 56, "2", LW, G, 32)),
    g("fade", t_two, g("move", t_two, rect(146, 176, 32, 32, LIME, 5) + label(162, 197, "2", G, 14, code=True, weight=600), ";--dx:-96px;--dy:0px")),
    g("pop", t_front + 0.2, label(64, 254, "d @", LIME, 17, code=True, weight=600)),
    g("pop", t_holds, val(96, 234, 48, "2", LIME)),
    g("pop", t_holds + 0.5, label(266, 280, '"' + output("bind")[0] + '"', LIME, 16, code=True, weight=600)),
])

# ---------- card 10: _ and .. ----------
src = snippet("examples/skip.rs")
assert output("skip") == ["7 40", "7 true"]
t_one, t_take, t_many, t_mid = T(10, "exactly one slot"), T(10, "even take"), T(10, "Two dots skip"), T(10, "jump over")
W = [(14, 62, "7"), (84, 90, '"ana"'), (182, 62, "40"), (252, 94, "true")]
figs["SkipParts"] = "\n".join([
    code(src, y0=6, lh=18, dots=False, marks=[(2, t_one, t_many, MID), (5, t_many, None, MID)]),
    g("fade", 0.4, "".join(val(x, 176, w, s) for x, w, s in W) + label(14, 168, "row", MUT, 13, "start", code=True)),
    during(t_one, t_many, "".join(g("drop", t_one + 0.1 * i, slot(x, 216, w, s, MUT if s == "_" else LIME, 32, 15, s == "_"))
                                  for i, ((x, w, _), s) in enumerate(zip(W, ["id", "_", "fee", "_"])))
           + g("fade", t_take, label(129, 266, "stays put", MUT) + label(299, 266, "stays put", MUT))),
    g("fade", t_many, g("drop", t_many, slot(14, 216, 62, "first", LIME, 32, 14))
      + g("drop", t_many + 0.1, slot(252, 216, 94, "last", LIME, 32, 15))),
    g("fade", t_mid, slot(84, 216, 160, "..", MUT, 32, 18, True)),
    g("fade", t_one + 0.6, label(96, 290, output("skip")[0], LIME, 16, code=True, weight=600)),
    g("fade", t_mid + 0.5, label(264, 290, output("skip")[1], LIME, 16, code=True, weight=600)),
])

# ---------- card 11: matching a reference ----------
src = snippet("examples/refs.rs")
assert output("refs") == ["15", "7"]
t_match, t_name, t_add, t_amp, t_copy = T(11, "Match a mutable"), T(11, "each name is a reference"), T(11, "adding to the balance"), T(11, "Put an ampersand"), T(11, "you get copies")
figs["OpenReference"] = "\n".join([
    code(src, y0=6, lh=17, dots=False, marks=[(1, t_match, t_add, MID), (2, t_add, t_amp, MID), (6, t_amp, None, MID)]),
    g("fade", t_match - 0.3, label(14, 196, "acct", LW, 14, "start", code=True, weight=600) + val(62, 176, 66, '"ana"', LW, G, 32, 14)),
    g("fade", t_match - 0.3, g("out", t_add + 0.5, val(134, 176, 56, "10", LW, G, 32)) + g("fade", t_add + 0.95, val(134, 176, 56, "15", LIME, G, 32))),
    g("pop", t_name, val(262, 176, 76, "bal", P, LIME, 32, 15, LIME)),
    arrow("M258 192 H198", (194, 192, "l"), t_name + 0.3, LIME, 3),
    g("pop", t_add, label(228, 182, "+= 5", LIME, 13, code=True, weight=600)),
    g("fade", t_amp, label(14, 254, "point", LW, 14, "start", code=True, weight=600) + val(72, 234, 40, "3", LW, G, 32) + val(118, 234, 40, "4", LW, G, 32)),
    g("fade", t_copy, g("move", t_copy, val(232, 234, 40, "3", LIME, G, 32), ";--dx:-160px;--dy:0px")),
    g("fade", t_copy, g("move", t_copy + 0.15, val(298, 234, 40, "4", LIME, G, 32), ";--dx:-180px;--dy:0px")),
    g("fade", t_copy + 0.8, label(252, 286, "x", LIME, 14, code=True, weight=600) + label(318, 286, "y", LIME, 14, code=True, weight=600) + label(14, 286, "copies, not references", MUT, 13, "start")),
])

# ---------- card 12: matches! ----------
src = snippet("examples/yesno.rs")
assert output("yesno") == ["true false"]
t_give, t_ret, t_four, t_big, t_no, t_low = T(12, "Give it a value"), T(12, "returns true"), T(12, "Four is more"), T(12, "big is true"), T(12, "Four is not zero"), T(12, "low is false")


def ask(y, pat, d, d_ans, ans, name):
    ok = ans == "true"
    return (g("fade", d, label(14, y + 23, name, LW, 14, "start", code=True, weight=600) + rect(56, y, 190, 34, P, 8, MID) + label(151, y + 23, pat, LW, 13, code=True))
            + arrow(f"M250 {y + 17} H270", (273, y + 17, "r"), d + 0.3)
            + g("pop", d_ans, val(280, y, 66, ans, LIME if ok else CORAL, G if ok else INK)))


big, low = output("yesno")[0].split()
figs["YesOrNo"] = "\n".join([
    code(src, y0=6, lh=19, dots=False, marks=[(2, t_four, t_no, MID), (3, t_no, None, MID)]),
    g("pop", t_give, label(150, 169, "n =", LW, 16, "end", code=True, weight=600) + val(160, 147, 84, "Some(4)")),
    ask(192, "Some(v) if v > 2", t_four, t_big, big, "big"),
    ask(234, "Some(0 | 1)", t_no, t_low, low, "low"),
    cap("A pattern as a question", t_low + 0.7, 290),
])

# ---------- card 13: plain let needs a sure fit ----------
src = snippet("fail/let_some.rs")
compile_error("let_some", "error[E0005]: refutable pattern in local binding", "pattern `None` not covered")
t_no, t_maybe, t_fail, t_ref, t_irr = T(13, "nowhere to go"), T(13, "might be none"), T(13, "will not compile"), T(13, "is called refutable"), T(13, "always fits")
figs["SureFit"] = "\n".join([
    code(src, y0=6, lh=19, dots=False, marks=[(1, t_no, None, MID)], bad=[(1, t_fail)]),
    error_box(86, ["error[E0005]: refutable pattern in", "local binding", "pattern `None` not covered"], t_fail, 66),
    g("fade", t_no, val(14, 156, 92, "Some(5)") + arrow("M112 173 H190", (193, 173, "r"), t_no + 0.3, LIME) + slot(202, 156, 100, "Some(n)", LIME)) ,
    mark_ok(326, 179, t_no + 0.9),
    g("fade", t_maybe, val(14, 198, 92, "None", MID, LW) + arrow("M112 215 H190", (193, 215, "r"), t_maybe + 0.3, CORAL) + slot(202, 198, 100, "Some(n)", CORAL)),
    g("shake", t_maybe + 0.9, g("fade", t_maybe + 0.9, label(326, 221, "\u2717", CORAL, 18, weight=600))),
    g("pop", t_ref, rect(14, 244, 160, 46, P, 10, CORAL) + label(94, 263, "can miss", MUT) + label(94, 282, "refutable", CORAL, 16, weight=600)),
    g("pop", t_irr, rect(186, 244, 160, 46, P, 10, LIME) + label(266, 263, "always fits", MUT) + label(266, 282, "irrefutable", LIME, 16, weight=600)),
])

# ---------- card 14: let else ----------
fn = snippet("examples/let_else.rs")
assert output("let_else") == ["3", "0"]
t_old, t_var, t_fits, t_stays, t_not, t_leave, t_zero = (T(14, "Part ten"), T(14, "like one variant"), T(14, "If it fits"), T(14, "name stays"),
                                                       T(14, "If not"), T(14, "must leave"), T(14, "returns zero"))
figs["ElseLeaves"] = "\n".join([
    code(fn, y0=6, lh=19, dots=False, marks=[(1, t_var, t_fits, MID), (1, t_fits, t_stays, MID), (4, t_stays, t_not, MID), (2, t_leave, None, MID), (1, t_not, t_leave, MID)]),
    g("fade", t_var, val(10, 156, 150, "Reorg depth: 3", LW, G, 34, 13)),
    arrow("M164 173 H206", (209, 173, "r"), t_fits, LIME),
    g("pop", t_fits + 0.3, label(214, 178, "depth = 3", LIME, 14, "start", code=True, weight=600)),
    mark_ok(336, 179, t_fits + 0.3),
    g("pop", t_stays, label(214, 204, "returns 3", LW, 14, "start", code=True, weight=600)),
    g("fade", t_not, val(10, 222, 150, "Tick", MID, LW, 34, 14)),
    arrow("M164 239 H206", (209, 239, "r"), t_not + 0.3, CORAL),
    g("pop", t_leave, label(214, 244, "else: leave", CORAL, 14, "start", code=True, weight=600)),
    g("pop", t_zero, label(214, 270, "returns 0", CORAL, 14, "start", code=True, weight=600)),
    cap("else must not carry on", t_zero + 0.6, 292, LIME, 14),
])

# ---------- card 15: walk of while let ----------
src = snippet("examples/drain.rs")
out = output("drain")
assert out == ["run 3", "run 2", "run 1", "left: 0"]
t_list, t_pop, t_fit, t_three = T(15, "The list holds"), T(15, "Pop takes"), T(15, "It fits"), T(15, "run three")
t_two, t_one, t_none, t_miss, t_left = T(15, "Then two"), T(15, "Then one"), T(15, "Now pop"), T(15, "The shape misses"), T(15, "Nothing is left")
runs = [t_three, t_two, t_one]
pops = [t_pop, max(t_three + 0.5, t_two - 0.6), max(t_two + 0.5, t_one - 0.6)]
marks = [(0, t_list, t_pop, MID), (1, t_pop, t_three - 0.15, MID), (2, t_three - 0.15, pops[1], MID),
         (1, pops[1], t_two, MID), (2, t_two, pops[2], MID), (1, pops[2], t_one, MID), (2, t_one, t_none, MID),
         (1, t_none, t_left - 0.3, MID), (4, t_left - 0.3, None, MID)]
jobs = ""
for i, v in enumerate([1, 2, 3]):
    x = 62 + i * 44
    k = 2 - i  # pop order: 3 first
    jobs += g("out", pops[k] + 0.2, val(x, 140, 38, str(v), LW, G, 34))
    jobs += g("fade", pops[k] + 0.2, rect(x, 140, 38, 34, "none", 5, MID, 1.5, True))
held = ""
for k, v in enumerate([3, 2, 1]):
    t_end = pops[k + 1] if k < 2 else t_none
    held += during(pops[k] + 0.35, t_end, val(258, 140, 88, f"Some({v})", LIME))
held += g("fade", t_none, g("shake", t_miss, val(258, 140, 88, "None", CORAL, INK)))
printed = [g("pop", t + 0.25, label(24, 220 + 16 * k, out[k], LIME, 14, "start", code=True, weight=600)) for k, t in enumerate(runs)]
printed.append(g("pop", t_left, label(24, 268, out[3], LIME, 14, "start", code=True, weight=600)))
figs["DrainLoop"] = "\n".join([
    code(src, y0=6, lh=19, dots=False, marks=marks),
    g("fade", 0.4, label(14, 162, "jobs", LW, 14, "start", code=True, weight=600)),
    g("fade", 0.4, jobs),
    held,
    g("fade", pops[0], label(226, 162, "pop", MUT, 13, code=True)),
    g("fade", 0.6, out_panel(8, 186, 344, 90)),
    *printed,
    g("pop", t_miss + 0.6, label(250, 262, "loop ends", CORAL, 14, weight=600)),
])

# ---------- card 16: guards do not count ----------
fn = snippet("fail/guards.rs")
compile_error("guards", "error[E0004]: non-exhaustive patterns: `i32::MIN..=i32::MAX` not covered")
fix = snippet("examples/guard_fix.rs")[0]
t_two, t_every, t_see, t_count, t_says, t_end = T(16, "two guards"), T(16, "every number"), T(16, "you can see"), T(16, "does not count"), T(16, "it says"), T(16, "End with an arm")
figs["GuardGap"] = "\n".join([
    code(fn, y0=6, lh=18, dots=False, marks=[(2, t_two, t_says, MID), (3, t_two, t_says, MID)], bad=[(1, t_says)]),
    g("fade", t_every, rect(14, 138, 162, 30, LW, 6) + label(95, 158, "n < 0", G, 14, code=True, weight=600)
      + rect(184, 138, 162, 30, LIME, 6) + label(265, 158, "n >= 0", G, 14, code=True, weight=600)),
    g("fade", t_count, rect(14, 138, 162, 30, P, 6, CORAL, 2, True) + label(95, 158, "guard: ?", CORAL, 14, code=True, weight=600)
      + rect(184, 138, 162, 30, P, 6, CORAL, 2, True) + label(265, 158, "guard: ?", CORAL, 14, code=True, weight=600)),
    error_box(180, ["error[E0004]: non-exhaustive patterns:", "`i32::MIN..=i32::MAX` not covered"], t_says, 52),
    g("up", t_end, rect(8, 240, 344, 34, P, 8, LIME) + label(180, 262, fix, LIME, 14, code=True, weight=600)),
    cap("Leave the last arm unguarded", t_end + 0.6, 292, LW, 14),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures")
