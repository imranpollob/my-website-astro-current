"""Generate the rust-closures short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/rust-closures/figures.py src/components/shorts/figures/rust-closures
Code shown on the cards is read from the checked snippets next to this file (the lines between
the [card]/[call] and [end] comments). Animation timings come from the narration's word timings in
public/shorts/rust-closures/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "rust-closures"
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


def T(card, phrase, fallback):
    """Start time of the first occurrence of phrase in a card's body (card 1 is the cover)."""
    if not CARDS:
        return fallback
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
    part = lines[a + 1:b]
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    out = [l[cut:] for l in part]
    assert all(len(l) <= 40 for l in out), (path, out)
    return out


def compile_error(name, *shown):
    """Compile fail/<name>.rs and check that each shown piece is in rustc's own output."""
    p = subprocess.run(["rustc", "--edition", "2024", "--crate-type", "bin", "-o", "/tmp/claude-1000/lang-rust-closures/figure-check", os.path.join(HERE, "fail", name + ".rs")],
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


def val(x, y, w, s, fill=LW, ink=G, h=34, fs=15, stroke=None):
    return rect(x, y, w, h, fill, 5, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=True, weight=600)


def pill(x, y, w, h, s, stroke=LIME, ink=LW, fs=13, fill=P, is_code=True):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=is_code, weight=600)


def cap(text, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, text, fs, color, weight=600))


def arrow(d_path, head, d, color=LW, w=2.5):
    """head: (x, y, direction) where direction is one of r l u d."""
    x, y, way = head
    pts = dict(r=f"M{x - 8} {y - 6} L{x} {y} L{x - 8} {y + 6}", l=f"M{x + 8} {y - 6} L{x} {y} L{x + 8} {y + 6}",
               d=f"M{x - 6} {y - 8} L{x} {y} L{x + 6} {y - 8}", u=f"M{x - 6} {y + 8} L{x} {y} L{x + 6} {y + 8}")[way]
    a = f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{d_path}" {a}/>'
            + g("fade", d + 0.45, f'<path d="{pts}" {a}/>'))


KEYWORDS = ("fn", "let", "mut", "for", "in", "match", "if", "else", "while", "return", "type", "impl", "move", "dyn")
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|//.*$|\b(?:' + "|".join(KEYWORDS) + r')\b|\w+|\s+|.')


def colour_line(line, bad=False):
    parts = []
    for tok in TOKEN.findall(line):
        if bad:
            col = CORAL
        elif tok[0] == '"' or tok.startswith("//"):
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


def code_line(x, y, line, fs=13, bad=False):
    return f'<text class="code" x="{x:g}" y="{y:g}" font-size="{fs}" fill="{CORAL if bad else LW}">{colour_line(line, bad)}</text>'


def indent_x(line, x=22):
    return x + 4 * (len(line) - len(line.lstrip()))


def code(lines, y0=6, lh=18, fs=13, d0=0.15, marks=(), skip=()):
    """A code window. marks: (line index, t_in, t_out or None) highlight bars.
    Lines in skip are left blank, for the caller to draw."""
    h = len(lines) * lh + 18
    out = [rect(8, y0, 344, h, P, 12, MID)]
    base = y0 + 23
    for i, t_in, t_out in marks:
        assert 0 <= i < len(lines), (i, lines)
        bar = rect(14, base + i * lh - 14, 332, lh, MID, 4)
        out.append(during(t_in, t_out, bar) if t_out is not None else g("fade", t_in, bar))
    for i, line in enumerate(lines):
        if not line.strip() or i in skip:
            continue
        out.append(g("fade", d0 + 0.08 * i, code_line(indent_x(line), base + i * lh, line.strip(), fs)))
    return "\n".join(out)


def steps(times):
    """Highlight bars that follow one another: [(line, t), ...]."""
    return [(i, t, times[k + 1][1] if k + 1 < len(times) else None) for k, (i, t) in enumerate(times)]


def error_box(y, lines, d, fs=13):
    h = 19 * len(lines) + 14
    body = rect(8, y, 344, h, P, 10, CORAL)
    for i, s in enumerate(lines):
        body += txt(20, y + 22 + 19 * i, s, fs, CORAL if i == 0 else LW, "start", code=True)
    return g("fade", d, g("shake", d, body))


def out_panel(x, y, w, h):
    return rect(x, y, w, h, P, 8, MID) + txt(x + 10, y + 16, "output", 12, MUT, "start")


def pack(x, y, w, h, name, stroke=LIME):
    """A closure, drawn as its backpack: a named box that holds what it captured."""
    return (rect(x + w / 2 - 17, y - 9, 34, 16, "none", 8, stroke, 3) + rect(x, y, w, h, P, 14, stroke, 2.5)
            + txt(x + w / 2, y + 19, name, 14, LW, code=True, weight=600))


def hole(x, y, w, h=34, word="moved"):
    return rect(x, y, w, h, "none", 6, MID, 2, True) + txt(x + w / 2, y + h / 2 + 5, word, 13, MUT)


def tick_mark(x, y, d, ok=True, fs=20):
    return g("pop", d, txt(x, y, "\u2713" if ok else "\u2717", fs, LIME if ok else CORAL, weight=600))


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = "\n".join([
    g("pop", 0.2, pack(112, 92, 136, 112, "closure") + txt(180, 134, "|x| x + tax", 13, LIME, code=True)
      + val(132, 154, 96, '"Ana"', h=36)),
    g("fade", 0.6, val(10, 36, 92, "tax = 5", h=36, fs=13)),
    arrow("M114 108 C 80 108, 60 104, 56 76", (56, 74, "u"), 0.8, LW),
    g("fade", 1.0, txt(46, 108, "&", 17, LW, code=True, weight=600)),
    g("fade", 0.9, val(258, 36, 94, "count", h=36, fs=13)),
    arrow("M246 108 C 280 108, 304 104, 305 76", (305, 74, "u"), 1.1, LIME),
    g("fade", 1.3, txt(328, 108, "&mut", 15, LIME, code=True, weight=600)),
    g("fade", 1.5, txt(180, 232, "moved in", 14, MUT)),
    cap("Borrow it, change it, or take it.", 1.8, 270, LIME, 17),
])

# ---------- 2 does it compile ----------
src = snippet("fail/hook.rs")
t_list, t_clo, t_print, t_call, t_q = (T(2, "make a list", 0.5), T(2, "Then a closure", 2.0), T(2, "print the list", 3.5),
                                       T(2, "call the closure", 4.8), T(2, "Does this compile", 6.0))
figs["DoesCompile"] = "\n".join([
    code(src, y0=8, lh=24, fs=14, marks=steps([(0, t_list), (1, t_clo), (2, t_print), (3, t_call)])),
    g("pop", t_list, txt(62, 158, "list", 13, MUT, code=True) + val(14, 168, 48, "1") + val(66, 168, 48, "2")),
    g("pop", t_clo, pack(214, 158, 138, 62, "add") + txt(283, 204, "push(3)", 14, LIME, code=True)),
    arrow("M212 186 H126", (122, 186, "l"), t_clo + 0.4, LIME, 3),
    g("pop", t_q, rect(132, 226, 96, 56, P, 12, CORAL) + txt(180, 266, "?", 34, CORAL, weight=600)),
])

# ---------- 4 syntax ----------
src = snippet("examples/syntax.rs")
assert output("syntax") == ["10"] and output("int_type") == ["i32"]
t_bars, t_body, t_save, t_call, t_left, t_work, t_fixed = (
    T(4, "upright bars", 0.6), T(4, "the body", 1.6), T(4, "Save it", 2.6), T(4, "call it", 3.6),
    T(4, "types can be left out", 4.8), T(4, "Rust works them", 6.0), T(4, "stay fixed", 7.6))
X0, CW = 22, 8.4
L0 = src[0]
bx, by = X0 + CW * L0.index("|n|"), X0 + CW * L0.index("n * 2")
figs["NoName"] = "\n".join([
    code(src, y0=6, lh=24, fs=14, marks=[(0, t_save, t_call), (1, t_call, None)]),
    g("fade", t_bars, rect(bx - 3, 15, CW * 3 + 6, 21, "none", 5, LIME, 2)
      + txt(bx + CW * 1.5, 90, "inputs", 13, LIME, weight=600)),
    g("fade", t_body, rect(by - 3, 15, CW * 5 + 3, 21, "none", 5, LW, 2)
      + txt(by + CW * 2.5 + 14, 90, "body", 13, LW, weight=600)),
    g("pop", t_save, pack(118, 122, 124, 66, "double") + txt(180, 170, "n * 2", 15, LIME, code=True, weight=600)),
    g("fade", t_call, g("move", t_call, val(36, 140, 44, "5"), ";--dx:-26px")),
    arrow("M86 157 H112", (116, 157, "r"), t_call + 0.3, LW),
    arrow("M248 157 H274", (278, 157, "r"), t_call + 0.7, LIME),
    g("pop", t_call + 1.0, val(284, 140, 56, output("syntax")[0], LIME)),
    g("fade", t_left, txt(180, 218, "no types written", 14, MUT)),
    g("pop", t_work, pill(62, 232, 110, 30, "n: i32", LIME, LW, 14) + pill(188, 232, 110, 30, "gives i32", LIME, LW, 14, P, False)),
    cap("Worked out once, then fixed.", t_fixed, 284),
])

# ---------- 5 it sees outside ----------
src = snippet("examples/capture.rs")
assert output("capture") == ["25"]
compile_error("fn_capture", "error[E0434]: can't capture dynamic environment in a fn item")
t_tax, t_fn, t_fail, t_can, t_capt, t_bag = (T(5, "adds a tax", 0.6), T(5, "plain function", 2.4), T(5, "build fails", 4.2),
                                             T(5, "A closure can", 5.4), T(5, "capturing it", 7.4), T(5, "a backpack", 9.0))
figs["SeesOutside"] = "\n".join([
    code(src, y0=6, lh=20, marks=[(0, t_tax, t_fn), (1, t_tax + 0.4, t_fn), (1, t_can, None)]),
    during(t_fn, t_can, rect(8, 96, 344, 66, P, 10, MID)
           + "".join(code_line(indent_x(l), 118 + 18 * i, l.strip()) for i, l in enumerate(snippet("fail/fn_capture.rs")))),
    during(t_fail, t_can, g("shake", t_fail, rect(8, 176, 344, 52, P, 10, CORAL)
                            + txt(20, 198, "error[E0434]: can't capture dynamic", 13, CORAL, "start", code=True)
                            + txt(20, 217, "environment in a fn item", 13, LW, "start", code=True))),
    g("pop", t_can, txt(52, 122, "tax", 13, MUT, code=True) + val(14, 132, 76, "5", h=40)),
    g("pop", t_can + 0.2, pack(208, 116, 144, 108, "total") + txt(280, 156, "price + tax", 13, LW, code=True)
      + val(232, 170, 96, "&tax", MID, LIME, 30, 14)),
    arrow("M230 185 C 170 188, 130 168, 96 156", (92, 154, "l"), t_can + 0.6, LIME, 3),
    g("fade", t_capt, txt(122, 202, "captured", 15, LIME, weight=600)),
    g("pop", t_capt + 0.5, val(14, 238, 112, "total(20)", P, LW, 32, 14, MID) + txt(146, 260, "\u2192", 18, LIME)
      + val(166, 238, 52, output("capture")[0], LIME, G, 32)),
    g("fade", t_bag, txt(280, 250, "its backpack", 14, LW, weight=600) + txt(280, 270, "holds the borrow", 13, MUT)),
])

# ---------- 6 read: shared borrow ----------
src = snippet("examples/read.rs")
assert output("read") == ["2", '["Ana", "Bo"]']
t_prints, t_shared, t_main, t_first, t_then = (T(6, "prints the names", 0.6), T(6, "shared borrow", 2.2), T(6, "Main can still", 4.2),
                                               T(6, "first print works", 5.8), T(6, "the closure prints", 7.4))
figs["ReadBorrow"] = "\n".join([
    code(src, y0=6, lh=19, marks=steps([(1, t_prints), (2, t_main), (3, t_then)])),
    g("fade", 0.4, txt(90, 115, "names", 13, MUT, code=True) + val(14, 122, 74, '"Ana"', h=36, fs=14) + val(92, 122, 74, '"Bo"', h=36, fs=14)),
    g("pop", t_prints, pack(232, 116, 120, 66, "show") + val(248, 144, 88, "&names", MID, LIME, 28, 13)),
    g("fade", t_shared, arrow("M228 150 H174", (170, 150, "l"), t_shared, LIME, 3) + txt(201, 141, "&", 16, LIME, code=True, weight=600)),
    g("pop", t_main, pill(14, 184, 116, 28, "main reads", LW, LW, 13, P, False)),
    arrow("M60 182 V164", (60, 162, "u"), t_main + 0.3, LW),
    g("fade", 0.5, out_panel(8, 222, 344, 70)),
    g("pop", t_first, txt(22, 260, output("read")[0], 14, LW, "start", code=True, weight=600)),
    g("pop", t_then, txt(22, 280, output("read")[1], 14, LIME, "start", code=True, weight=600)),
    g("fade", t_first + 0.6, txt(338, 260, "both read: fine", 14, LIME, "end", weight=600)),
])

# ---------- 7 change: mutable borrow ----------
src = snippet("fail/hook.rs")
fixed = snippet("examples/fixed.rs")
assert fixed == [src[0], src[1], src[3], src[2]] and output("fixed") == ["[1, 2, 3]"]
compile_error("hook", "error[E0502]: cannot borrow `list` as immutable because it is also", "borrowed as mutable")
compile_error("not_mut", "error[E0596]: cannot borrow `add` as mutable")
t_push, t_mbor, t_holds, t_last, t_ref, t_move, t_works, t_mut = (
    T(7, "Push changes", 1.0), T(7, "mutable borrow", 2.0), T(7, "holds it from", 3.0), T(7, "last call", 4.6),
    T(7, "is refused", 6.0), T(7, "Move the print", 7.2), T(7, "it works", 8.8), T(7, "must be marked", 10.2))
base, LH = 29, 22
y_of = [base + LH * i for i in range(4)]


def bracket(y1, y2):
    return (f'<path d="M296 {y1} H304 V{y2} H296" fill="none" stroke="{LIME}" stroke-width="2.5"/>'
            + txt(327, (y1 + y2) / 2 + 5, "&mut", 13, LIME, code=True, weight=600))


print_line = g("move", t_move + 0.3, code_line(22, y_of[3], src[2]), f";--dx:0px;--dy:{-LH}px")
call_line = g("move", t_move + 0.3, code_line(22, y_of[2], src[3]), f";--dx:0px;--dy:{LH}px")
red_print = during(t_ref, t_move, code_line(22, y_of[2], src[2], bad=True))
figs["ChangeBorrow"] = "\n".join([
    code(src, y0=6, lh=LH, marks=[(1, t_push, t_holds)], skip=(2, 3)),
    g("fade", 0.3, g("out", t_ref, call_line)),
    g("fade", t_ref, call_line),
    g("fade", 0.3, g("out", t_ref, print_line)),
    red_print,
    g("fade", t_move, print_line),
    during(t_holds, t_move + 0.3, bracket(y_of[1] - 12, y_of[3] + 2)),
    g("fade", t_move + 0.8, bracket(y_of[1] - 12, y_of[2] + 2)),
    g("fade", 0.4, txt(14, 148, "list", 13, MUT, "start", code=True) + val(52, 126, 44, "1") + val(100, 126, 44, "2") + rect(148, 126, 44, 34, "none", 5, MID, 2, True)),
    g("pop", t_works, val(148, 126, 44, "3", LIME)),
    g("pop", t_mbor, pill(226, 126, 126, 34, "add changes it", LIME, LW, 13, P, False)),
    arrow("M224 143 H200", (196, 143, "l"), t_mbor + 0.3, LIME, 3),
    during(t_ref, t_move, g("shake", t_ref, rect(8, 180, 344, 54, P, 10, CORAL)
                            + txt(20, 203, "error[E0502]: cannot borrow `list`", 13, CORAL, "start", code=True)
                            + txt(20, 222, "as immutable ...", 13, LW, "start", code=True))),
    g("pop", t_works, out_panel(8, 180, 344, 54) + txt(22, 222, output("fixed")[0], 15, LIME, "start", code=True, weight=600)),
    g("fade", t_mut, rect(19, y_of[1] - 15, 91, 20, "none", 5, LW, 2) + txt(180, 262, "let mut add: calling it changes it", 14, LW, weight=600)),
    cap("The borrow lasts to the last call.", t_mut + 0.8, 286),
])

# ---------- 8 walk ----------
src = snippet("examples/walk.rs")
assert output("walk") == ["2"]
t_zero, t_tick, t_one, t_two, t_ends, t_print = (T(8, "starts at zero", 0.5), T(8, "Tick is", 2.0), T(8, "first call", 4.4),
                                                 T(8, "second call", 5.8), T(8, "borrow ends", 7.6), T(8, "print is allowed", 8.8))
CX, CY = 40, 150
figs["CounterWalk"] = "\n".join([
    code(src, y0=6, lh=19, marks=steps([(0, t_zero), (1, t_tick), (2, t_one), (3, t_two), (4, t_print)])),
    g("pop", t_zero, txt(CX + 36, CY - 8, "count", 13, MUT, code=True) + rect(CX, CY, 72, 52, P, 8, MID)),
    during(t_zero, t_one + 0.3, txt(CX + 36, CY + 35, "0", 26, LW, code=True, weight=600)),
    during(t_one + 0.3, t_two + 0.3, txt(CX + 36, CY + 35, "1", 26, LIME, code=True, weight=600)),
    g("fade", t_two + 0.3, txt(CX + 36, CY + 35, "2", 26, LIME, code=True, weight=600)),
    g("pop", t_tick, pack(222, 140, 118, 72, "tick") + txt(281, 192, "count += 1", 13, LW, code=True)),
    during(t_tick + 0.4, t_ends, arrow("M218 176 H122", (118, 176, "l"), t_tick + 0.4, LIME, 3)
           + txt(170, 166, "&mut", 14, LIME, code=True, weight=600)),
    g("fade", t_ends + 0.2, txt(170, 182, "borrow over", 13, MUT)),
    during(t_one, t_two, txt(281, 232, "call 1", 14, LIME, weight=600)),
    during(t_two, t_ends, txt(281, 232, "call 2", 14, LIME, weight=600)),
    g("fade", 0.5, out_panel(8, 238, 344, 54)),
    g("pop", t_print + 0.5, txt(22, 280, output("walk")[0], 16, LIME, "start", code=True, weight=600)),
])

# ---------- 9 give away: once ----------
src = snippet("examples/once.rs")
again = snippet("fail/twice.rs")[3]
compile_error("twice", "error[E0382]: use of moved value: `hand_over`")
assert output("once") == ["Ana"]
t_ret, t_in, t_first, t_empty, t_again, t_fail, t_once = (
    T(9, "returns the name", 0.6), T(9, "name moves into", 2.0), T(9, "first call", 3.8), T(9, "is now empty", 5.4),
    T(9, "Call it again", 6.8), T(9, "build fails", 8.0), T(9, "only one time", 10.0))
NX, BX, GX, VY = 14, 143, 272, 150
figs["GiveAway"] = "\n".join([
    code(src + [""], y0=4, lh=17, marks=[(1, t_ret, t_first), (2, t_first, t_again)]),
    g("fade", t_again, rect(14, 27 + 17 * 4 - 13, 332, 17, MID, 4) + code_line(22, 27 + 17 * 4, again)),
    g("fade", 0.4, txt(NX + 37, VY - 10, "name", 13, MUT, code=True)),
    g("fade", t_ret, pack(128, 124, 104, 68, "hand_over")),
    g("out", t_in, g("fade", 0.4, val(NX, VY, 74, '"Ana"', h=34, fs=14))),
    g("fade", t_in + 0.6, hole(NX, VY, 74)),
    g("out", t_first + 0.4, g("fade", t_in, g("move", t_in, val(BX, VY, 74, '"Ana"', LIME, G, 34, 14), f";--dx:{NX - BX}px"))),
    g("fade", t_empty, hole(BX, VY, 74, 34, "empty")),
    g("fade", t_first + 0.4, txt(GX + 37, VY - 10, "got", 13, MUT, code=True)),
    g("fade", t_first + 0.4, g("move", t_first + 0.4, val(GX, VY, 74, '"Ana"', LIME, G, 34, 14), f";--dx:{BX - GX}px")),
    g("pop", t_again, pill(122, 202, 116, 30, "call 2 ?", CORAL, CORAL, 14)),
    error_box(240, ["error[E0382]: use of moved value:", "`hand_over`"], t_fail),
    g("pop", t_once, txt(62, 222, "one call only", 14, CORAL, weight=600)),
])

# ---------- 10 three traits ----------
t_fn, t_often, t_fnmut, t_fnonce, t_nest, t_every, t_body = (
    T(10, "Fn only reads", 0.5), T(10, "as often", 2.0), T(10, "FnMut may", 3.6), T(10, "FnOnce may", 6.0),
    T(10, "Every closure", 8.0), T(10, "at least", 9.0), T(10, "from what the body", 10.0))


def chip_row(y, name, what, fill=LW):
    return val(84, y, 108, name, fill, G, 30, 14) + txt(204, y + 20, what, 14, LW, "start", weight=600)


figs["ThreeTraits"] = "\n".join([
    g("pop", t_fnonce, rect(8, 8, 344, 254, P, 16, MUT)
      + txt(24, 33, "FnOnce", 16, LW, "start", code=True, weight=600) + txt(336, 32, "one call", 13, MUT, "end")),
    g("pop", t_fnmut, rect(26, 82, 308, 168, MID, 14, LW)
      + txt(42, 107, "FnMut", 16, LW, "start", code=True, weight=600) + txt(318, 106, "many calls", 13, MUT, "end")),
    g("pop", t_fn, rect(44, 156, 272, 82, G, 12, LIME)
      + txt(60, 180, "Fn", 16, LIME, "start", code=True, weight=600) + txt(300, 179, "many calls", 13, MUT, "end")),
    g("fade", t_fn + 0.4, chip_row(194, "show", "only reads", LIME)),
    g("fade", t_fnmut + 0.4, chip_row(118, "tick", "may change")),
    g("fade", t_fnonce + 0.4, chip_row(44, "hand_over", "may give away")),
    cap("The body decides the ring.", t_body, 286),
])

# ---------- 11 taking a closure ----------
src = snippet("examples/params.rs") + [""] + snippet("examples/params.rs", "call")
assert output("params") == ["2"]
compile_error("wrong_bound", "error[E0594]: cannot assign to `n`, as it is a captured variable in a `Fn`")
t_twice, t_ask, t_impl, t_fnn, t_ref, t_once, t_all = (
    T(11, "calls its job twice", 0.6), T(11, "asks for FnMut", 2.6), T(11, "Impl before", 3.8), T(11, "Ask for Fn instead", 6.2),
    T(11, "is refused", 8.0), T(11, "ask for FnOnce", 9.6), T(11, "every closure fits", 10.8))


def bound(x, name, d, ok, note):
    return (g("fade", 0.4, pill(x, 172, 104, 34, name, MID, MUT, 14))
            + g("fade", d, pill(x, 172, 104, 34, name, LIME if ok else CORAL, LW, 14))
            + g("pop", d + 0.3, txt(x + 52, 228, note, 13, LIME if ok else CORAL, weight=600)))


figs["TakeClosure"] = "\n".join([
    code(src, y0=6, lh=18, marks=[(1, t_twice, t_ask), (2, t_twice + 0.4, t_ask), (0, t_ask, t_once), (6, t_fnn, t_once)]),
    bound(10, "Fn", t_ref, False, "\u2717 refused"),
    bound(128, "FnMut", t_ask, True, "\u2713 fits"),
    bound(246, "FnOnce", t_once, True, "\u2713 all fit"),
    g("pop", t_impl, pill(70, 242, 220, 30, "impl = any type with it", MUT, LW, 13, P, False)),
    during(t_fnn, t_once, rect(8, 236, 344, 60, G, 0) + g("shake", t_ref, rect(8, 236, 344, 60, P, 10, CORAL)
                                                        + txt(20, 253, "error[E0594]: cannot assign to `n`,", 13, CORAL, "start", code=True)
                                                        + txt(20, 271, "as it is a captured variable in a", 13, LW, "start", code=True)
                                                        + txt(20, 289, "`Fn` closure", 13, LW, "start", code=True))),
    g("fade", t_all, txt(180, 292, "Ask for the least you need.", 15, LIME, weight=600)),
])

# ---------- 12 move and return ----------
src = snippet("examples/adder.rs") + [""] + snippet("examples/adder.rs", "call")
assert output("adder") == ["6"]
compile_error("no_move", "error[E0373]: closure may outlive the current function, but it borrows `n`")
assert src[1].strip() == "move |x| x + n"
t_back, t_inside, t_without, t_fail, t_write, t_along, t_still, _ = (
    T(12, "hands it back", 0.8), T(12, "lives only inside", 2.4), T(12, "Without move", 4.2), T(12, "build fails", 6.2),
    T(12, "With move", 7.6), T(12, "takes n along", 8.8), T(12, "still Fn", 10.6), T(12, "Threads use", 12.0))
ly = 29 + 18
plain = snippet("fail/no_move.rs")[0]
move_line = code_line(38, ly, src[1].strip())
figs["MoveReturn"] = "\n".join([
    code(src, y0=6, lh=18, marks=[(1, t_back, t_without), (5, t_along + 0.8, None)], skip=(1,)),
    g("fade", 0.3, g("out", t_without, move_line)),
    during(t_without, t_write, code_line(38, ly, plain, bad=True)),
    g("fade", t_write, move_line),
    g("out", t_fail, g("fade", t_inside, rect(10, 146, 128, 92, "none", 10, MUT, 2, True)
                       + txt(74, 164, "inside plus", 13, MUT) + txt(36, 204, "n", 14, MUT, code=True))),
    g("fade", t_fail + 0.3, rect(10, 146, 128, 92, "none", 10, MID, 2, True) + txt(74, 196, "plus is over", 13, MUT)),
    g("out", t_fail, g("fade", t_inside, val(52, 180, 64, "5", h=36))),
    g("pop", t_back, pack(214, 146, 132, 92, "add5") + txt(280, 188, "x + n", 14, LW, code=True)),
    during(t_without, t_write, arrow("M212 206 H124", (120, 206, "l"), t_without + 0.2, CORAL, 3)
           + txt(176, 196, "borrows", 13, CORAL, weight=600)),
    during(t_fail, t_write, g("shake", t_fail, rect(8, 244, 344, 50, P, 10, CORAL)
                              + txt(20, 264, "error[E0373]: closure may outlive", 13, CORAL, "start", code=True)
                              + txt(20, 283, "the current function", 13, LW, "start", code=True))),
    g("fade", t_along, g("move", t_along, val(248, 200, 64, "n = 5", LIME, G, 30, 13), ";--dx:-196px;--dy:-18px")),
    g("fade", t_along + 1.0, txt(176, 196, "add5(1)", 14, LW, code=True) + txt(176, 220, "\u2192 " + output("adder")[0], 18, LIME, code=True, weight=600)),
    g("pop", t_still, pill(108, 250, 144, 32, "still impl Fn", LIME, LIME, 14)),
])

# ---------- 13 move copies a number ----------
src = snippet("examples/copy_move.rs")
assert output("copy_move") == ["2", "0"] and output("by_ref") == ["2", "2"]
t_copy, t_takes, t_own, t_two, t_out, t_without = (
    T(13, "copy types", 0.6), T(13, "takes a copy", 2.0), T(13, "its own copy", 3.8), T(13, "reaches two", 4.8),
    T(13, "still zero", 6.2), T(13, "Without move", 7.6))
BY = 178
figs["MoveCopies"] = "\n".join([
    code(src, y0=6, lh=17, marks=[(0, t_copy, t_takes), (1, t_takes, t_own), (2, t_own, t_two), (6, t_two, t_out), (7, t_out, None)]),
    g("fade", 0.4, txt(52, BY + 5, "count", 13, MUT, code=True) + val(20, BY + 14, 64, "0", h=40, fs=20)),
    g("fade", t_takes, pack(130, BY, 110, 62, "tick")),
    during(t_takes, t_own + 0.4, g("move", t_takes, val(153, BY + 27, 64, "0", LIME, G, 29, 16), f";--dx:-133px;--dy:{-13}px")),
    during(t_own + 0.4, t_two, val(153, BY + 27, 64, "1", LIME, G, 29, 16)),
    g("fade", t_two + 0.1, val(153, BY + 27, 64, "2", LIME, G, 29, 16)),
    g("fade", 0.5, out_panel(262, BY - 6, 90, 70)),
    g("pop", t_two + 0.4, txt(276, BY + 34, output("copy_move")[0], 16, LIME, "start", code=True, weight=600)),
    g("pop", t_out, txt(276, BY + 56, output("copy_move")[1], 16, CORAL, "start", code=True, weight=600)),
    g("pop", t_out + 0.2, rect(16, BY + 10, 72, 48, "none", 8, CORAL, 3)),
    g("fade", t_without, pill(40, 254, 280, 32, "without move: prints 2, then 2", MUT, LW, 13, P, False)),
])

# ---------- 14 boxed closures ----------
src = snippet("examples/boxed.rs") + [""] + snippet("examples/boxed.rs", "call")[:5]
assert src[-1] == "];" and output("boxed") == ["20", "13"]
compile_error("unboxed", "error[E0308]: mismatched types", "no two closures, even if identical, have the same type")
t_own_t, t_plain, t_box, t_dyn, t_list, t_ten, t_out = (
    T(14, "its own type", 0.6), T(14, "plain list", 2.6), T(14, "in a box", 4.4), T(14, "behind dyn", 5.4),
    T(14, "one list holds", 7.2), T(14, "Ten goes in", 9.2), T(14, "Twenty and thirteen", 10.4))


def slot_box(x, body, d):
    return g("pop", d, rect(x, 186, 132, 44, P, 8, LIME) + txt(x + 66, 213, body, 14, LW, code=True, weight=600))


figs["BoxedList"] = "\n".join([
    code(src, y0=6, lh=17, marks=[(4, t_own_t, t_dyn), (5, t_own_t + 0.4, t_dyn), (0, t_dyn, t_list)]),
    during(t_plain, t_box, g("shake", t_plain, rect(8, 140, 344, 76, P, 10, CORAL)
                             + txt(20, 162, "error[E0308]: mismatched types", 13, CORAL, "start", code=True)
                             + txt(20, 184, "no two closures, even if identical,", 12, LW, "start", code=True)
                             + txt(20, 202, "have the same type", 12, LW, "start", code=True))),
    slot_box(32, "n * 2", t_box),
    slot_box(196, "n + tip", t_box + 0.4),
    g("fade", t_list, rect(22, 179, 316, 58, "none", 10, MUT, 2, True)),
    g("fade", t_list, txt(180, 256, "rules", 13, MUT, code=True)),
    g("pop", t_ten, val(153, 138, 54, "10", h=28, fs=14)),
    arrow("M149 152 H98 V174", (98, 178, "d"), t_ten + 0.3, LW),
    arrow("M211 152 H262 V174", (262, 178, "d"), t_ten + 0.3, LW),
    arrow("M98 240 V256", (98, 261, "d"), t_out - 0.1, LIME),
    arrow("M262 240 V256", (262, 261, "d"), t_out + 0.5, LIME),
    g("pop", t_out, val(70, 264, 56, output("boxed")[0], LIME, G, 28, 15)),
    g("pop", t_out + 0.6, val(234, 264, 56, output("boxed")[1], LIME, G, 28, 15)),
])

# ---------- 15 sort by key ----------
src = snippet("examples/sort.rs")
assert output("sort") == ["[9, 12, 3, 20]"]
t_takes, t_calls, t_key, t_goal, t_nine, t_then = (
    T(15, "takes a closure", 0.6), T(15, "FnMut", 2.6), T(15, "the key is", 4.0), T(15, "goal of ten", 5.4),
    T(15, "Nine is one", 7.4), T(15, "Then twelve", 8.8))
XS = [20, 106, 192, 278]
NOW, END = [3, 12, 9, 20], [9, 12, 3, 20]
chips = []
for i, v in enumerate(NOW):
    j = END.index(v)
    body = (val(XS[j], 148, 62, str(v), LW, G, 40, 17)
            + g("fade", t_key + 0.3 * i, txt(XS[j] + 31, 214, str(abs(v - 10)), 18, LIME, code=True, weight=600)))
    chips.append(g("fade", 0.4, g("move", t_nine, body, f";--dx:{XS[i] - XS[j]}px;--dy:0px")))
figs["SortKey"] = "\n".join([
    code(src, y0=6, lh=19, marks=steps([(2, t_takes), (0, t_goal), (3, t_nine)])),
    g("fade", 0.4, txt(14, 136, "bids", 13, MUT, "start", code=True)),
    *chips,
    g("fade", t_key, txt(180, 238, "key: distance from the goal", 14, MUT)),
    g("fade", t_goal, pill(270, 108, 82, 28, "goal 10", LIME, LIME, 13)),
    g("pop", t_then + 1.0, txt(180, 272, output("sort")[0], 17, LIME, code=True, weight=600)),
])

# ---------- 16 lazy fallback ----------
src = snippet("examples/lazy.rs")
assert output("lazy") == ["8", "working...", "0"]
t_gives, t_only, t_first, t_never, t_second, t_runs, t_prints, t_zero, t_once = (
    T(16, "value inside", 0.6), T(16, "only when", 2.4), T(16, "first lookup", 4.0), T(16, "never runs", 5.4),
    T(16, "second finds", 6.8), T(16, "Now it runs", 8.2), T(16, "prints a note", 9.0), T(16, "returns zero", 10.0),
    T(16, "asks for FnOnce", 11.4))
figs["LazyFallback"] = "\n".join([
    code(src, y0=6, lh=17, marks=[(5, t_first, t_second), (6, t_first + 0.3, t_second), (7, t_second, t_runs),
                                  (8, t_second + 0.3, t_prints), (2, t_prints, t_zero), (3, t_zero, t_once), (8, t_once, None)]),
    g("pop", t_first, val(10, 186, 90, "Some(8)", LW, G, 30, 14)),
    g("pop", t_second, val(10, 224, 90, "None", MID, LW, 30, 14)),
    g("fade", t_only - 0.4, pack(152, 196, 90, 46, "spare")),
    during(t_never, t_second, txt(197, 264, "not run", 14, MUT, weight=600)),
    arrow("M104 237 H144", (148, 237, "r"), t_runs, LIME, 3),
    g("fade", t_runs, txt(197, 264, "runs", 14, LIME, weight=600)),
    g("fade", 0.5, out_panel(258, 182, 94, 106)),
    g("pop", t_first + 0.6, txt(268, 218, "8", 14, LW, "start", code=True, weight=600)),
    g("pop", t_prints, txt(268, 246, "working...", 13, LIME, "start", code=True, weight=600)),
    g("pop", t_zero, txt(268, 274, "0", 14, LIME, "start", code=True, weight=600)),
])

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures written")
