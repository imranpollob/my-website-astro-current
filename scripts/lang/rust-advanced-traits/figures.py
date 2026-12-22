"""Generate the rust-advanced-traits short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/rust-advanced-traits/figures.py src/components/shorts/figures/rust-advanced-traits
Code shown on the cards is read from the checked snippets next to this file (the lines between
the [card]/[call] and [end] comments). Animation timings come from the narration's word timings in
public/shorts/rust-advanced-traits/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "rust-advanced-traits"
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
    p = subprocess.run(["rustc", "--edition", "2024", "--crate-type", "bin", "-o", "/tmp/claude-1000/lang-rust-advanced-traits/figure-check", os.path.join(HERE, "fail", name + ".rs")],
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


TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)\'|//.*$|\b(?:fn|let|mut|for|in|match|if|else|while|return|struct|enum|impl|trait|type|use|pub|self|Self)\b|\w+|\s+|.')


def colour_line(line, bad=False):
    parts = []
    for tok in TOKEN.findall(line):
        if bad:
            col = CORAL
        elif tok[0] in "\"'" or tok.startswith("//"):
            col = MUT
        elif tok in ("fn", "let", "mut", "for", "in", "match", "if", "else", "while", "return", "struct", "enum", "impl", "trait", "type", "use", "pub", "self", "Self"):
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


def T0(card, phrase, fallback):
    return T(card, phrase) if CARDS else fallback


def code_line(x, y, line, fs=13):
    return f'<text class="code" x="{x:g}" y="{y:g}" font-size="{fs}" fill="{LW}">{colour_line(line)}</text>'


def pill(x, y, w, h, s, stroke=LIME, ink=LW, fs=13, fill=P, is_code=True):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=is_code, weight=600)


def swapped(x, y, old, new, t):
    """A code line that is replaced by another at time t."""
    return g("out", t, code_line(x, y, old)) + g("fade", t + 0.35, code_line(x, y, new))


# ---------- cover ----------
chips = [(22, 34, 96, "a + b"), (132, 34, 96, "{}"), (242, 34, 96, ".into()"),
         (22, 206, 96, "=="), (132, 206, 96, "sort()"), (242, 206, 96, "map key")]
figs["Cover"] = "\n".join([
    g("pop", 0.2, rect(100, 108, 160, 62, LW, 14) + txt(180, 147, "Coins(5)", 22, G, code=True, weight=600)),
    *[arrow(f"M{x + w / 2} {76 if y < 100 else 202} L{180 + (x + w / 2 - 180) * 0.35} {102 if y < 100 else 176}",
            (180 + (x + w / 2 - 180) * 0.35, 104 if y < 100 else 174, "d" if y < 100 else "u"), 0.5 + 0.12 * i, LIME, 2.5)
      for i, (x, y, w, s) in enumerate(chips)],
    *[g("pop", 0.5 + 0.12 * i, pill(x, y, w, 40, s, LIME, LW, 15)) for i, (x, y, w, s) in enumerate(chips)],
    cap("Each ability is a trait.", 1.6, 282, LW, 17),
])

# ---------- card 2: two coins and a plus ----------
shown = snippet("fail/hook.rs") + [""] + snippet("fail/hook.rs", "call")
t_wrap, t_two, t_three, t_plus, t_q = (T0(2, "We wrap", 0.5), T0(2, "make two coins", 1.2), T0(2, "three coins", 1.8),
                                       T0(2, "plain plus sign", 2.4), T0(2, "What do you", 3.0))
figs["TwoCoins"] = "\n".join([
    code(shown, y0=8, lh=21, fs=14, dots=False, marks=[(0, t_wrap, t_two, MID), (2, t_two, t_three, MID), (3, t_three, t_plus, MID), (4, t_plus, None, MID)]),
    g("pop", t_two, label(58, 164, "a", MUT, 13, code=True) + val(14, 172, 88, "Coins(2)", h=40)),
    g("pop", t_plus, label(124, 201, "+", LIME, 30, weight=600)),
    g("pop", t_three, label(190, 164, "b", MUT, 13, code=True) + val(146, 172, 88, "Coins(3)", h=40)),
    g("pop", t_plus + 0.3, label(254, 200, "=", LIME, 28, weight=600)),
    g("pop", t_q, rect(276, 170, 66, 44, P, 10, CORAL) + label(309, 201, "?", CORAL, 28, weight=600)),
    cap("Can Rust add your type?", t_q + 0.4, 262, LW, 16),
])

# ---------- card 4: plus is a trait ----------
add = snippet("examples/add.rs")
impl = add[add.index("impl Add for Coins {"):]
assert output("add") == ["5"]
compile_error("hook", "error[E0369]: cannot add `Coins` to `Coins`")
t_short, t_trait, t_ref, t_impl, t_five = (T0(4, "short for", 0.6), T0(4, "comes from a trait", 1.6), T0(4, "compiler refused", 2.6),
                                           T0(4, "Implement Add", 3.6), T0(4, "gives five", 4.4))
figs["PlusTrait"] = "\n".join([
    during(0.4, t_impl, g("shake", t_ref, rect(8, 30, 344, 62, P, 10, CORAL)
                              + txt(20, 56, "error[E0369]: cannot add `Coins`", 13, CORAL, "start", code=True)
                              + txt(20, 76, "to `Coins`", 13, LW, "start", code=True))),
    g("fade", t_impl + 0.35, code(impl, y0=6, lh=18, dots=False, d0=t_impl + 0.35, marks=[(2, t_five, None, MID)])),
    g("pop", t_short, pill(34, 146, 100, 34, "a + b", MID)),
    arrow("M142 163 H196", (200, 163, "r"), t_short + 0.3, LIME, 3),
    g("pop", t_short + 0.7, pill(208, 146, 124, 34, "a.add(b)", LIME, LIME)),
    g("fade", t_trait, label(180, 201, "add comes from the trait Add", MUT, 13)),
    g("pop", t_impl + 0.3, val(10, 214, 78, "Coins(2)", fs=13) + val(10, 254, 78, "Coins(3)", fs=13)),
    arrow("M92 231 L130 248", (134, 251, "r"), t_impl + 0.6, LW),
    arrow("M92 271 L130 254", (134, 251, "r"), t_impl + 0.6, LW),
    g("pop", t_impl + 0.8, pill(140, 232, 80, 38, "add", LIME, LIME, 15)),
    arrow("M224 251 H252", (256, 251, "r"), t_five - 0.2, LIME, 3),
    g("pop", t_five, val(264, 232, 84, "Coins(5)", LIME, h=38, fs=14)),
])

# ---------- card 5: plus moves ----------
src = snippet("fail/moved.rs")
compile_error("moved", "error[E0382]: borrow of moved value: `a`")
assert output("copy") == ["2", "5"]
derive = snippet("examples/copy.rs")
t_look, t_left, t_right, t_use, t_fail, t_derive, t_copies = (
    T0(5, "Look at", 0.5), T0(5, "left value", 1.5), T0(5, "right one", 2.2), T0(5, "Use the first", 3.0),
    T0(5, "build fails", 3.8), T0(5, "derive Clone", 4.8), T0(5, "on copies", 6.0))


def hole(x, y, w=92, h=34):
    return rect(x, y, w, h, "none", 7, MID, 2, True) + txt(x + w / 2, y + 22, "moved", 13, MUT)


sig = "fn add(self, rhs: Coins) -> Coins"
assert any(l.strip() == sig + " \u007b" for l in open(os.path.join(HERE, "fail", "moved.rs")).read().split("\n"))
figs["PlusMoves"] = "\n".join([
    code(src, y0=6, lh=18, dots=False, marks=[(2, t_left, t_use, MID), (3, t_use, t_derive, MID)], bad=[]),
    g("fade", t_look, rect(8, 98, 344, 32, P, 8, LIME) + code_line(30, 119, sig)),
    g("fade", t_look, label(24, 165, "a", LW, 15, "start", code=True, weight=600) + label(194, 165, "b", LW, 15, "start", code=True, weight=600)),
    g("out", t_left + 0.35, g("fade", 0.4, val(46, 142, 92, "Coins(2)"))),
    during(t_left + 0.35, t_derive, hole(46, 142)),
    g("out", t_right + 0.35, g("fade", 0.4, val(216, 142, 92, "Coins(3)"))),
    during(t_right + 0.35, t_derive, hole(216, 142)),
    during(t_fail, t_derive, g("shake", t_fail, rect(8, 190, 344, 48, P, 10, CORAL)
                               + txt(20, 210, "error[E0382]: borrow of moved", 13, CORAL, "start", code=True)
                               + txt(20, 229, "value: `a`", 13, LW, "start", code=True))),
    g("fade", t_derive + 0.35, rect(8, 190, 344, 34, P, 8, LIME) + code_line(68, 212, derive[0])),
    g("fade", t_derive + 0.3, val(46, 142, 92, "Coins(2)", LIME) + val(216, 142, 92, "Coins(3)", LIME)),
    g("fade", t_copies, g("move", t_copies, val(96, 244, 76, "copy 2", P, LIME, 30, 13, LIME), ";--dx:-42px;--dy:-102px")),
    g("fade", t_copies, g("move", t_copies, val(188, 244, 76, "copy 3", P, LIME, 30, 13, LIME), ";--dx:36px;--dy:-102px")),
    g("fade", t_copies + 0.7, label(180, 292, "add gets copies. a and b stay.", LIME, 14, weight=600)),
])

# ---------- card 6: Output, an associated type ----------
inst = snippet("examples/output.rs")
assert output("output") == ["3"]
t_line, t_blank, t_fill, t_need, t_sub, t_dur = (T0(6, "one line names", 0.5), T0(6, "a blank", 1.6), T0(6, "fills in", 2.4),
                                                 T0(6, "need not match", 3.4), T0(6, "Subtract one", 4.6), T0(6, "a duration", 5.8))
figs["OutputBlank"] = "\n".join([
    g("fade", 0.3, rect(8, 6, 344, 86, P, 12, MID) + code_line(22, 28, "trait Add<Rhs = Self> {") + code_line(38, 50, "type Output;") + code_line(38, 68, "...") + code_line(22, 84, "}")),
    g("fade", t_line, rect(30, 36, 112, 20, "none", 5, LIME, 2)),
    g("fade", t_blank, rect(196, 34, 140, 34, "none", 8, MUT, 2, True) + label(266, 25, "impl fills it", MUT, 12)),
    g("out", t_fill, g("fade", t_blank, label(266, 57, "?", MUT, 18, weight=600))),
    g("pop", t_fill + 0.3, val(196, 34, 140, "Coins", LIME, h=34)),
    g("fade", t_need, code(inst, y0=98, lh=19, dots=False, d0=t_need, marks=[(1, t_sub - 0.4, t_sub, MID), (2, t_sub, None, MID)])),
    g("pop", t_sub, val(8, 190, 100, "end", fs=14) + label(58, 242, "Instant", MUT, 13)
      + label(126, 214, "-", LIME, 28, weight=600)
      + val(144, 190, 100, "start", fs=14) + label(194, 242, "Instant", MUT, 13)),
    arrow("M248 207 H264", (268, 207, "r"), t_dur - 0.2, LIME, 3),
    g("pop", t_dur, val(274, 190, 78, "3 s", LIME) + label(313, 242, "Duration", LIME, 13, weight=600)),
    cap("The impl picks the result type.", t_dur + 0.6, 284),
])

# ---------- card 7: one trait, many right hand sides ----------
src = snippet("examples/rhs.rs")
call = snippet("examples/rhs.rs", "call")
assert output("rhs") == ["5 12"]
t_slot, t_gen, t_many, t_coins, t_num, t_picks = (T0(7, "a slot", 0.5), T0(7, "generic parameter", 1.6), T0(7, "many times", 2.6),
                                                  T0(7, "add other coins", 3.6), T0(7, "plain number", 4.8), T0(7, "compiler picks", 6.0))


def route(x, pat, name, d, result):
    return (g("pop", d, pill(x, 146, 160, 34, name, LIME, LW, 14))
            + g("pop", d + 0.3, pill(x, 214, 160, 34, pat, MID, LW, 13))
            + arrow(f"M{x + 80} 212 V186", (x + 80, 184, "u"), t_picks, LIME, 3)
            + g("pop", t_picks + 0.5, label(x + 80, 274, result, LIME, 16, code=True, weight=600)))


x_line, y_line = call
figs["ManyRhs"] = "\n".join([
    code(src, y0=6, lh=18, dots=False, marks=[(0, t_slot, t_coins, MID), (0, t_num, None, MID)]),
    route(10, "a + Coins(3)", "Add<Coins>", t_coins, "Coins(5)"),
    route(190, "a + 10", "Add<u64>", t_num, "Coins(12)"),
    during(t_many, t_coins - 0.35, label(180, 170, "one type, many impls of Add", LW, 15, weight=600)),
])

# ---------- card 8: Item is chosen once ----------
first = snippet("fail/twice.rs") + ["    ...", "}"]
second = snippet("fail/twice.rs", "second") + ["    ...", "}"]
compile_error("twice", "error[E0119]: conflicting implementations of trait `Iterator` for type `Countdown`")
assert output("item") == ["Some(2)", "Some(1)", "None"]
t_item, t_once, t_try, t_fail, t_next = (T0(8, "called Item", 1.4), T0(8, "once", 2.4), T0(8, "second impl", 3.4),
                                         T0(8, "build fails", 4.6), T0(8, "calling next", 5.8))
figs["ItemOnce"] = "\n".join([
    code(first, y0=6, lh=17, dots=False, marks=[(1, t_item, t_try, MID)]),
    g("pop", t_once, label(300, 50, "filled", LIME, 14, weight=600) + mark_ok(336, 51, t_once, fs=17)),
    g("fade", t_try, code(second, y0=92, lh=17, dots=False, d0=t_try, marks=[(1, t_try + 0.3, None, MID)], bad=[(1, t_fail)])),
    error_box(172, ["error[E0119]: conflicting", "implementations of trait `Iterator`", "for type `Countdown`"], t_fail, 64),
    g("fade", t_next, label(14, 262, "c.next()", LW, 14, "start", code=True, weight=600)),
    *[g("pop", t_next + 0.25 + 0.3 * i, val(96 + 84 * i, 244, 76, s, LIME if s != "None" else MID, G if s != "None" else LW, 28, 13))
      for i, s in enumerate(output("item"))],
    g("fade", t_next + 1.0, label(180, 290, "Item is always u32 here", LIME, 14, weight=600)),
])

# ---------- card 9: Display and Debug ----------
src = snippet("examples/display.rs")
impl = src[src.index("impl fmt::Display for Coins {"):]
call = snippet("examples/display.rs", "call")
compile_error("no_display", "error[E0277]: `Coins` doesn't implement `std::fmt::Display`")
assert output("display") == ["5 coins", "Coins(5)"]
t_need, t_not, t_you, t_dbg = (T0(9, "need a trait", 0.5), T0(9, "not write it", 1.6), T0(9, "You say how", 2.8), T0(9, "developer view", 4.6))
figs["DisplayDebug"] = "\n".join([
    during(t_need, t_you, g("shake", t_not, rect(8, 30, 344, 66, P, 10, CORAL)
                            + txt(20, 55, "error[E0277]: `Coins` doesn't", 13, CORAL, "start", code=True)
                            + txt(20, 77, "implement `std::fmt::Display`", 13, LW, "start", code=True))),
    g("fade", t_you + 0.35, code(impl, y0=6, lh=18, dots=False, d0=t_you + 0.35, marks=[(3, t_you + 0.8, t_dbg, MID)])),
    g("fade", t_need, label(14, 166, "who reads it?", MUT, 13, "start")),
    g("fade", t_need, pill(10, 176, 150, 34, call[0], MID)),
    g("fade", t_dbg - 0.3, pill(10, 232, 150, 34, call[1], MID)),
    arrow("M166 193 H196", (200, 193, "r"), t_you + 0.9, LIME, 3),
    g("pop", t_you + 1.3, val(208, 176, 90, "5 coins", LIME, fs=14) + label(326, 197, "users", LW, 13)),
    arrow("M166 249 H196", (200, 249, "r"), t_dbg, LW, 3),
    g("pop", t_dbg + 0.4, val(208, 232, 90, "Coins(5)", LW, fs=14) + label(326, 253, "devs", LW, 13)),
    g("fade", t_dbg + 0.8, label(85, 290, "you write Display", LIME, 13, weight=600) + label(264, 290, "derive writes Debug", LW, 13, weight=600)),
])

# ---------- card 10: From gives Into ----------
src = snippet("examples/from.rs")
call = snippet("examples/from.rs", "call")
assert output("from") == ["5 7"]
t_build, t_std, t_either, t_never, t_try = (T0(10, "how to build", 0.6), T0(10, "standard library", 2.4), T0(10, "either end", 3.8),
                                            T0(10, "never fail", 4.8), T0(10, "try from", 5.8))


def conv(y, src_v, how, d, color):
    return (g("fade", d, val(10, y, 46, src_v)) + arrow(f"M60 {y + 17} H236", (240, y + 17, "r"), d + 0.2, color, 3)
            + g("fade", d + 0.2, label(148, y + 10, how, color, 13, code=True, weight=600))
            + g("pop", d + 0.7, val(248, y, 100, f"Coins({src_v})", color)))


figs["FromInto"] = "\n".join([
    code(src, y0=6, lh=18, dots=False, marks=[(1, t_build, t_std, MID)]),
    conv(132, "5", "Coins::from(5)", t_build, LW),
    g("pop", t_std, pill(60, 182, 240, 30, "Into: written for you", LIME, LIME, 13, P, False)),
    conv(222, "7", "7.into()", t_either, LIME),
    g("fade", t_never, label(14, 286, "From: always works", LW, 13, "start", weight=600)),
    g("fade", t_try, label(346, 286, "TryFrom: may fail", CORAL, 13, "end", weight=600)),
])

# ---------- card 11: Default ----------
src = snippet("examples/default.rs")
call = snippet("examples/default.rs", "call")
assert output("default") == ["Ana 0 0"]
t_der, t_text, t_num, t_list, t_only, t_dots = (T0(11, "Derive Default", 0.5), T0(11, "Text starts", 1.8), T0(11, "number starts", 2.8),
                                                T0(11, "list starts", 3.8), T0(11, "write only", 5.0), T0(11, "two dots", 6.0))


def field(x, name, v, d, color=LW, ink=G):
    return g("pop", d, val(x, 164, 104, v, color, ink, 38, 14)) + g("fade", t_der, label(x + 52, 156, name, MUT, 13, code=True))


figs["DefaultFill"] = "\n".join([
    code(src, y0=6, lh=18, dots=False, marks=[(0, t_der, t_text, MID), (2, t_text, t_num, MID), (3, t_num, t_list, MID), (4, t_list, t_only, MID)]),
    field(128, "coins", "Coins(0)", t_num),
    field(246, "tags", "[ ]", t_list),
    g("fade", t_der, label(62, 156, "owner", MUT, 13, code=True)),
    g("out", t_only, g("pop", t_text, val(10, 164, 104, '""', LW, G, 38, 14))),
    g("pop", t_only + 0.35, val(10, 164, 104, '"Ana"', LIME, G, 38, 14)),
    g("fade", t_only, rect(8, 212, 344, 82, P, 10, MID)),
    *[g("fade", t_only + 0.15 * i, code_line(22 + 4 * (len(l) - len(l.lstrip())), 232 + 18 * i, l.strip())) for i, l in enumerate(call)],
    g("fade", t_dots, rect(30, 255, 190, 20, "none", 5, LIME, 2)),
    g("pop", t_dots + 0.4, label(336, 270, "fills the rest", LIME, 13, "end", weight=600)),
])

# ---------- card 12: equality ----------
shown = snippet("examples/eq.rs") + [""] + snippet("examples/eq.rs", "call")
assert output("eq") == ["true false"]
compile_error("float_eq", "error[E0277]: the trait bound `f64: Eq` is not satisfied")
t_eq, t_der, t_prom, t_dec, t_nan = (T0(12, "double equals sign", 0.5), T0(12, "Derive it", 1.8), T0(12, "Eq adds", 3.4),
                                     T0(12, "Decimal numbers", 4.8), T0(12, "not a number", 5.8))


def compare(y, left, right, res, d, ok):
    return (g("fade", d, val(10, y, 92, left, fs=13) + label(122, y + 23, "==", LW, 16, code=True, weight=600) + val(142, y, 92, right, fs=13))
            + arrow(f"M240 {y + 17} H264", (268, y + 17, "r"), d + 0.3, LIME if ok else CORAL, 3)
            + g("pop", d + 0.7, val(276, y, 70, res, LIME if ok else CORAL, G if ok else INK)))


figs["Equals"] = "\n".join([
    code(shown, y0=6, lh=17, dots=False, marks=[(3, t_der, t_nan, MID), (6, t_nan, None, MID)]),
    compare(166, "Coins(5)", "Coins(5)", "true", t_der + 0.4, True),
    compare(210, "NaN", "NaN", "false", t_nan, False),
    g("fade", t_prom, label(10, 270, "Eq: every value equals itself", LW, 13, "start", weight=600)),
    g("pop", t_nan + 1.2, label(10, 290, "f64 has PartialEq \u2713 but no Eq \u2717", CORAL, 13, "start", weight=600)),
])

# ---------- card 13: a map key ----------
call = snippet("examples/key.rs", "call")
compile_error("no_hash", "error[E0277]: the trait bound `Coins: Eq` is not satisfied", "error[E0277]: the trait bound `Coins: Hash` is not satisfied")
assert output("key") == ['Some("tea")']
old_d, new_d = snippet("fail/no_hash.rs")[0], snippet("examples/key.rs")[0]
assert snippet("fail/no_hash.rs", "call") == call and snippet("fail/no_hash.rs")[1] == snippet("examples/key.rs")[1]
t_hash, t_chk, t_only, t_fail, t_der, t_same = (T0(13, "into a hash", 0.6), T0(13, "must also know", 2.4), T0(13, "With only", 3.6),
                                                T0(13, "will not compile", 4.6), T0(13, "Derive Eq", 5.6), T0(13, "equal hashes", 6.8))
body = rect(8, 6, 344, 126, P, 12, MID)
body += swapped(22, 28, old_d, new_d, t_der)
body += "".join(code_line(22, 50 + 18 * i, l) for i, l in enumerate([snippet("examples/key.rs")[1]] + call))
figs["MapKey"] = "\n".join([
    g("fade", 0.15, body),
    g("pop", t_hash - 0.2, val(10, 148, 88, "Coins(5)", fs=14)),
    arrow("M102 165 H124", (128, 165, "r"), t_hash, LIME, 3),
    g("pop", t_hash + 0.3, pill(134, 148, 64, 34, "hash", LIME, LIME, 14)),
    arrow("M202 165 H224", (228, 165, "r"), t_hash + 0.6, LIME, 3),
    g("pop", t_hash + 0.9, val(234, 148, 112, "a number", LW, G, 34, 13)),
    g("pop", t_chk, pill(70, 192, 220, 30, "and: are two keys equal?", MUT, LW, 13, P, False)),
    during(t_fail, t_der, g("shake", t_fail, rect(8, 228, 344, 64, P, 10, CORAL)
                            + txt(20, 248, "error[E0277]: the trait bound", 13, CORAL, "start", code=True)
                            + txt(20, 266, "`Coins: Eq` is not satisfied", 13, LW, "start", code=True)
                            + txt(20, 284, "`Coins: Hash` is not satisfied", 13, LW, "start", code=True))),
    g("pop", t_der + 0.8, out_panel(8, 232, 160, 56) + txt(18, 274, output("key")[0], 14, LIME, "start", code=True, weight=600)),
    g("fade", t_same, label(262, 254, "equal keys,", LW, 14, weight=600) + label(262, 276, "equal hashes", LIME, 14, weight=600)),
])

# ---------- card 14: ordering ----------
src = snippet("examples/ord.rs")
assert output("ord") == ["1.9", "1.10", "2.0"]
assert output("swapped") == ["2.0", "1.9", "1.10"]
compile_error("no_ord", "error[E0277]: the trait bound `Version: Ord` is not satisfied")
t_needs, t_first, t_der, t_top, t_nine, t_swap = (T0(14, "needs Ord", 0.6), T0(14, "comes first", 2.0), T0(14, "Derive it", 3.0),
                                                  T0(14, "top to bottom", 4.0), T0(14, "one point nine", 5.0), T0(14, "Swap the two", 6.6))
XS = [20, 136, 252]


def chip(v, p0, p1, p2):
    """A version chip that starts in slot p0, sorts to p1, then moves to p2."""
    body = val(XS[p2], 156, 88, v, LW, G, 38, 17)
    inner = g("move", t_nine, body, f";--dx:{XS[p0] - XS[p1]}px;--dy:0px")
    return g("fade", 0.4, g("move", t_swap + 0.8, inner, f";--dx:{XS[p1] - XS[p2]}px;--dy:0px"))


base = 6 + 10 + 13
box = rect(8, 6, 344, len(src) * 19 + 18, P, 12, MID)
for i, l in enumerate(src):
    x = 22 + 4 * (len(l) - len(l.lstrip()))
    if i in (2, 3):
        continue
    box += code_line(x, base + 19 * i, l.strip())
major = g("out", t_swap, code_line(38, base + 38, "major: u32,")) + g("fade", t_swap + 0.35, code_line(38, base + 57, "major: u32,"))
minor = g("out", t_swap, code_line(38, base + 57, "minor: u32,")) + g("fade", t_swap + 0.35, code_line(38, base + 38, "minor: u32,"))
assert src[2].strip() == "major: u32," and src[3].strip() == "minor: u32,"
figs["SortOrder"] = "\n".join([
    g("fade", 0.15, box),
    during(t_top, t_top + 0.8, rect(32, base + 38 - 14, 112, 19, "none", 4, LIME, 2)),
    during(t_top + 0.8, t_top + 1.6, rect(32, base + 57 - 14, 112, 19, "none", 4, LIME, 2)),
    g("fade", 0.15, major + minor),
    g("fade", t_der, label(206, base + 38, "1st", LIME, 14, "start", weight=600) + label(206, base + 57, "2nd", LIME, 14, "start", weight=600)),
    chip("2.0", 0, 2, 0),
    chip("1.10", 1, 1, 2),
    chip("1.9", 2, 0, 1),
    g("fade", 0.6, label(10, 146, "major.minor", MUT, 13, "start", code=True)),
    g("out", t_nine, g("fade", t_needs, label(180, 222, "not sorted yet", MUT, 14))),
    during(t_nine + 0.6, t_swap, label(180, 222, "1.9 < 1.10 < 2.0", LIME, 17, code=True, weight=600)),
    g("fade", t_swap + 1.5, label(180, 222, "minor first: 2.0, 1.9, 1.10", CORAL, 15, weight=600)),
    cap("Field order decides the sort.", t_swap + 2.0, 270),
])

# ---------- card 15: supertrait ----------
src = snippet("examples/supertrait.rs")
assert output("supertrait") == ["Paid 5 coins"]
compile_error("no_super", "error[E0277]: `Ticket` doesn't implement `std::fmt::Display`")
t_colon, t_must, t_default, t_req, t_name, t_ticket = (T0(15, "a colon", 0.5), T0(15, "anyone who", 2.0), T0(15, "default method", 3.2),
                                                       T0(15, "Receipt requires", 4.4), T0(15, "a supertrait", 5.6), T0(15, "A ticket", 6.6))
figs["SuperTrait"] = "\n".join([
    code(src, y0=6, lh=18, dots=False, marks=[(0, t_colon, t_default, MID), (2, t_default, t_req + 1.0, MID), (6, t_req + 1.0, None, MID)]),
    g("pop", t_colon, pill(10, 170, 104, 34, "Receipt", LIME, LW, 14)),
    arrow("M118 187 H228", (232, 187, "r"), t_must, LIME, 3),
    g("fade", t_must, label(174, 180, "requires", MUT, 13)),
    g("pop", t_must + 0.4, pill(238, 170, 112, 34, "Display", LIME, LW, 14)),
    g("pop", t_req, val(10, 216, 80, "Coins", h=30, fs=14) + label(104, 237, "\u2713", LIME, 18, weight=600)),
    arrow("M122 231 H172", (176, 231, "r"), t_req + 0.6, LIME, 3),
    g("pop", t_req + 1.1, val(184, 216, 164, output("supertrait")[0], LIME, h=30, fs=14)),
    g("pop", t_ticket, val(10, 256, 70, "Ticket", MID, LW, 30, 14)),
    g("fade", t_ticket + 0.4, g("shake", t_ticket + 0.4, rect(86, 252, 266, 40, P, 8, CORAL)
      + txt(219, 269, "error[E0277]: `Ticket` doesn't", 13, CORAL, code=True) + txt(219, 286, "implement `std::fmt::Display`", 13, LW, code=True))),
])

# ---------- card 16: walk ----------
src = snippet("examples/walk.rs")
assert output("walk") == ["9 coins", "Coins(9)", "true"]
t_from, t_into, t_def, t_sort, t_zero, t_two, t_seven, t_add, t_disp, t_dbg, t_true = (
    T0(16, "From builds", 0.4), T0(16, "into builds", 1.6), T0(16, "Default adds", 2.8), T0(16, "Sorting puts", 4.0),
    T0(16, "zero first", 4.4), T0(16, "then two", 5.0), T0(16, "then seven", 5.6), T0(16, "Adding them", 6.6),
    T0(16, "Display prints", 7.8), T0(16, "Debug prints", 9.0), T0(16, "last line", 10.4))
marks = [(0, t_from, t_into, MID), (1, t_into, t_def, MID), (2, t_def, t_sort, MID), (3, t_sort, t_add, MID),
         (4, t_add, t_disp, MID), (5, t_disp, t_dbg, MID), (6, t_dbg, t_true, MID), (7, t_true, None, MID)]
SX = [58, 112, 166]


def coin(v, p0, p1, d):
    """A coin that appears in slot p0 and sorts to slot p1."""
    body = val(SX[p1], 176, 46, v, LW, G, 34, 16)
    return g("pop", d, g("move", t_sort + 0.4, body, f";--dx:{SX[p0] - SX[p1]}px;--dy:0px"))


printed = [g("pop", t + 0.4, txt(24, 250 + 18 * k, s, 14, LIME, "start", code=True, weight=600))
           for k, (t, s) in enumerate(zip([t_disp, t_dbg, t_true], output("walk")))]
figs["AllTogether"] = "\n".join([
    code(src, y0=6, lh=18, dots=False, marks=marks),
    g("fade", 0.3, label(12, 198, "row", LW, 14, "start", code=True, weight=600)),
    g("fade", 0.3, "".join(rect(x, 176, 46, 34, "none", 6, MID, 2, True) for x in SX)),
    coin("7", 0, 2, t_from),
    coin("2", 1, 1, t_into),
    coin("0", 2, 0, t_def),
    g("fade", t_add, label(236, 199, "total", LW, 14, "start", code=True, weight=600)),
    g("pop", t_add + 0.4, val(284, 176, 62, "9", LIME, G, 34, 17)),
    g("fade", 0.5, out_panel(8, 216, 344, 78)),
    *printed,
])

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures written")
