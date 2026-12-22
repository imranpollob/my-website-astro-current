"""Generate the rust-unsafe short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/rust-unsafe/figures.py src/components/shorts/figures/rust-unsafe
Code shown on the cards is read from the checked snippets next to this file (the lines between
the [card] and [end] comments). Animation timings come from the narration's word timings in
public/shorts/rust-unsafe/audio/manifest.json; without it, placeholder times are used.
miri/dangling.txt is the saved output of `cargo +nightly miri run --example dangling` (nightly 2026-12-21).
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "rust-unsafe"
SCRATCH = "/tmp/claude-1000/lang-rust-unsafe"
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
    assert all(22 + 4 * (len(l) - len(l.lstrip())) + 7.8 * len(l.lstrip()) <= 348 for l in out), (path, out)  # fits the window
    return out


def rustc(name, *shown):
    """Compile fail/<name>.rs and check that each shown piece is in rustc's own output."""
    p = subprocess.run(["rustc", "--edition", "2024", "--crate-type", "bin", "-o", SCRATCH + "/figure-check",
                        os.path.join(HERE, "fail", name + ".rs")], capture_output=True, text=True)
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


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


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


def zone(x, y, w, h, name, stroke=MID):
    """A thread, drawn as its own box with its name on top."""
    return rect(x, y, w, h, P, 10, stroke) + txt(x + 10, y + 17, name, 13, MUT, "start", weight=600)


def hole(x, y, w, h=30, word="moved"):
    return rect(x, y, w, h, "none", 6, MID, 2, True) + txt(x + w / 2, y + h / 2 + 5, word, 13, MUT)


def line(x1, y1, x2, y2, color=LW, w=4, dash=False):
    s = ' stroke-dasharray="4 6"' if dash else ""
    return f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(d_path, d, color=LW, w=4):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{d_path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head_pts(x, y, way):
    return dict(r=f"M{x - 8} {y - 6} L{x} {y} L{x - 8} {y + 6}", l=f"M{x + 8} {y - 6} L{x} {y} L{x + 8} {y + 6}",
                d=f"M{x - 6} {y - 8} L{x} {y} L{x + 6} {y - 8}", u=f"M{x - 6} {y + 8} L{x} {y} L{x + 6} {y + 8}")[way]


def arrow(d_path, head, d, color=LW, w=2.5):
    """head: (x, y, direction) where direction is one of r l u d."""
    a = f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    return drawn(d_path, d, color, w) + g("fade", d + 0.45, f'<path d="{head_pts(*head)}" {a}/>')


KEYWORDS = ("unsafe", "extern", "impl", "static", "union", "raw", "const", "safe", "if", "else", "fn", "let", "mut", "for", "in", "match", "move", "struct", "use")
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|//.*$|\b(?:' + "|".join(KEYWORDS) + r')\b|\w+|\s+|.')


def colour_line(line_, bad=False):
    parts = []
    for tok in TOKEN.findall(line_):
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


def code_line(x, y, line_, fs=13, bad=False):
    return f'<text class="code" x="{x:g}" y="{y:g}" font-size="{fs}" fill="{CORAL if bad else LW}">{colour_line(line_, bad)}</text>'


def indent_x(line_, x=22):
    return x + 4 * (len(line_) - len(line_.lstrip()))


def code(lines, y0=6, lh=18, fs=13, d0=0.15, marks=(), skip=()):
    """A code window. marks: (line index, t_in, t_out or None) highlight bars.
    Lines in skip are left blank, for the caller to draw."""
    h = len(lines) * lh + 16
    out = [rect(8, y0, 344, h, P, 12, MID)]
    base = y0 + 21
    for i, t_in, t_out in marks:
        assert 0 <= i < len(lines), (i, lines)
        bar = rect(14, base + i * lh - 13, 332, lh, MID, 4)
        out.append(during(t_in, t_out, bar) if t_out is not None else g("fade", t_in, bar))
    for i, l in enumerate(lines):
        if not l.strip() or i in skip:
            continue
        out.append(g("fade", d0 + 0.07 * i, code_line(indent_x(l), base + i * lh, l.strip(), fs)))
    return "\n".join(out)


def steps(times):
    """Highlight bars that follow one another: [(line, t), ...]."""
    return [(i, t, times[k + 1][1] if k + 1 < len(times) else None) for k, (i, t) in enumerate(times)]


def error_box(y, lines, d, fs=13, x=8, w=344):
    h = 19 * len(lines) + 12
    body = rect(x, y, w, h, P, 10, CORAL)
    for i, s in enumerate(lines):
        body += txt(x + 12, y + 21 + 19 * i, s, fs, CORAL if i == 0 else LW, "start", code=True)
    return g("fade", d, g("shake", d, body))


def out_panel(x, y, w, h):
    return rect(x, y, w, h, P, 8, MID) + txt(x + w - 10, y + 16, "output", 12, MUT, "end")


def out_line(x, y, s, d, color=LW, fs=14):
    return g("pop", d, txt(x, y, s, fs, color, "start", code=True, weight=600))


def cells(x, y, values, w=40, h=32, gap=4):
    return "".join(val(x + i * (w + gap), y, w, str(v), h=h, fs=15) for i, v in enumerate(values))


figs = {}


def both(*parts):
    return "".join(parts)


def door(x, y, w, h, d, label="", fs=13):
    """A dark frame whose leaf swings open at d, showing a lit room."""
    leaf = g("door", d, rect(x, y, w, h, MID, 4) + f'<circle cx="{x + w - 8:g}" cy="{y + h / 2:g}" r="2.6" fill="{LW}"/>')
    t = txt(x + w * 0.6, y + h / 2 + fs * 0.36, label, fs, G, code=True, weight=600) if label else ""
    return rect(x, y, w, h, LIME, 4) + t + leaf + rect(x, y, w, h, "none", 4, LW, 2)


def key(x, y, s=1.0, color=LIME):
    return (f'<g transform="translate({x} {y}) scale({s})"><circle cx="0" cy="0" r="14" fill="none" stroke="{color}" stroke-width="7"/>'
            f'<path d="M15 0 H64 M48 0 V14 M61 0 V14" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round"/></g>')


def tick(x, y, d, ok=True, fs=18):
    return g("pop", d, txt(x, y, "\u2713" if ok else "\u2717", fs, LIME if ok else CORAL, weight=600))


def after(t_, inner):
    return g("fade", t_, inner)


# ---------- 1 cover ----------
figs["Cover"] = both(
    g("slide", 0.2, key(118, 54, 1.5) + txt(236, 60, "unsafe", 20, LIME, "start", code=True, weight=600)),
    "".join(door(18 + 66 * i, 100, 60, 84, 0.8 + 0.18 * i, str(i + 1), 18) for i in range(5)),
    g("fade", 1.9, rect(18, 204, 324, 38, P, 10, LIME) + txt(34, 228, "\u2713", 18, LIME, "start", weight=600)
      + txt(58, 228, "borrow checker: still on", 15, LW, "start", weight=600)),
    g("fade", 2.3, txt(180, 276, "A key, not an off switch.", 17, LIME, weight=600)),
)

# ---------- 2 the hook ----------
src = snippet("fail/still_checked.rs")
rustc("still_checked", "error[E0502]: cannot borrow `list` as mutable", "because it is also borrowed as immutable",
      "warning: unnecessary `unsafe` block")
t_bor, t_push, t_use, t_wrap, t_q = (T(2, "borrow the first", 1.5), T(2, "push a new", 3), T(2, "then use", 4),
                                     T(2, "wrap the same", 7), T(2, "Does it compile", 9))
figs["SameMistake"] = both(
    code(src, y0=6, lh=20, marks=[(2, t_bor, t_push), (3, t_push, t_use), (4, t_use, t_wrap)], skip=(1, 5)),
    g("fade", t_wrap, rect(14, 34, 332, 100, "none", 6, LIME, 2) + code_line(22, 47, src[1]) + code_line(22, 127, src[5])),
    txt(16, 190, "list", 14, MUT, "start", code=True),
    g("fade", 0.4, cells(56, 168, [1, 2, 3])),
    g("fade", t_bor, txt(76, 244, "first", 14, LIME, code=True, weight=600)),
    arrow("M76 228 V208", (76, 204, "u"), t_bor, LIME, 3),
    g("drop", t_push, g("fade", t_push, val(188, 168, 40, "4", CORAL, INK, 32, 15) + txt(208, 222, "push", 14, CORAL, code=True, weight=600))),
    g("pop", t_q, rect(262, 164, 82, 74, P, 12, CORAL) + txt(303, 214, "?", 36, CORAL, weight=600)),
    g("fade", t_q, txt(180, 280, "Now it is inside unsafe.", 16, LIME, weight=600)),
)

# ---------- 4 still on ----------
t_fail, t_ref, t_warn, t_key, t_alarm = (T(4, "build fails", 0.5), T(4, "References types", 4), T(4, "even warns", 7),
                                         T(4, "staff key", 11), T(4, "alarms stay", 14))
row_y = 116


def guard(i, name, d):
    x = 8 + 116 * i
    return g("pop", d, rect(x, row_y, 112, 58, P, 10, LIME) + txt(x + 56, row_y + 24, name, 14, LW, weight=600)
             + txt(x + 56, row_y + 46, "\u2713 still on", 14, LIME, weight=600))


figs["StillOn"] = both(
    error_box(8, ["error[E0502]: cannot borrow `list`", "as mutable because it is also", "borrowed as immutable"], t_fail),
    after(t_ref - 0.3, txt(180, 104, "inside the unsafe block", 13, MUT)),
    guard(0, "references", t_ref), guard(1, "types", t_ref + 0.6), guard(2, "lifetimes", t_ref + 1.1),
    g("fade", t_warn, rect(8, 188, 344, 32, P, 10, MID) + txt(20, 209, "warning: unnecessary `unsafe` block", 13, LW, "start", code=True)),
    g("slide", t_key, g("fade", t_key, key(36, 254, 0.9))),
    g("fade", t_key + 0.3, txt(110, 259, "opens extra doors", 14, LW, "start", weight=600)),
    g("fade", t_alarm, txt(110, 284, "every alarm stays on", 14, LIME, "start", weight=600)),
)

# ---------- 5 five doors ----------
terms = open(os.path.join(HERE, "examples", "terms.rs")).read()
assert "first(&list)" in terms
names = [("Follow a raw pointer", "*a"), ("Call an unsafe function", "first(&list)"), ("Use a mutable global", "HITS += 1"),
         ("Implement an unsafe trait", "impl Send"), ("Read a union field", "b.whole")]
ts = [T(5, "Follow a raw", 1.5), T(5, "Call an unsafe", 3), T(5, "Use a global", 5), T(5, "Implement an", 7), T(5, "Read a field", 9)]
t_check, t_ub = T(5, "The compiler cannot", 11), T(5, "undefined behavior", 14)
body = ""
for i, ((name, c), t) in enumerate(zip(names, ts)):
    y = 8 + 43 * i
    body += rect(8, y, 344, 38, P, 8, MID) + door(16, y + 5, 34, 28, t, str(i + 1), 14)
    body += g("fade", t, txt(62, y + 24, name, 14, LW, "start", weight=600) + txt(342, y + 24, c, 13, LIME, "end", code=True))
figs["FiveDoors"] = both(
    body,
    g("fade", t_check, txt(180, 246, "Not checked for you, so you must check.", 15, LIME, weight=600)),
    g("pop", t_ub, rect(40, 258, 280, 34, CORAL, 10) + txt(180, 280, "or: undefined behavior", 15, INK, weight=600)),
)

# ---------- 6 raw pointers ----------
src = snippet("examples/raw.rs")
assert output("raw") == ["6"]
rustc("raw_outside", "error[E0133]: dereference of raw pointer is unsafe")
t_ref, t_addr, t_null, t_freed, t_two, t_make, t_follow, t_write, t_read = (
    T(6, "A reference always", 0.5), T(6, "just an address", 3), T(6, "may be null", 5), T(6, "freed memory", 6.5), T(6, "two may point", 8),
    T(6, "Making one", 10), T(6, "Following it", 13), T(6, "write six", 15), T(6, "read six", 17))
figs["RawPointers"] = both(
    code(src, y0=4, lh=17, marks=[(1, t_make, t_follow), (2, t_make + 0.4, t_follow), (3, t_follow, t_write), (4, t_write, t_read), (5, t_read, None)]),
    # the promises of a reference, then what a raw pointer drops
    during(t_ref, t_make, rect(8, 150, 344, 54, P, 10, LIME) + txt(24, 183, "&T", 18, LIME, "start", code=True, weight=600)
           + txt(80, 182, "always a live value", 15, LW, "start", weight=600) + txt(330, 183, "\u2713", 20, LIME, weight=600)),
    during(t_addr, t_make, rect(8, 214, 344, 76, P, 10, CORAL) + txt(24, 244, "*mut T", 16, CORAL, "start", code=True, weight=600)
           + txt(112, 244, "just an address", 15, LW, "start", weight=600)),
    during(t_null, t_make, txt(24, 274, "null?", 14, CORAL, "start", weight=600)),
    during(t_freed, t_make, txt(92, 274, "freed?", 14, CORAL, "start", weight=600)),
    during(t_two, t_make, txt(168, 274, "two that can write?", 14, CORAL, "start", weight=600)),
    # the walk
    g("pop", t_make, pill(24, 162, 64, 36, "a", LIME, LW, 16) + pill(24, 220, 64, 36, "b", LIME, LW, 16)),
    g("fade", t_make, txt(228, 176, "n", 15, MUT, code=True) + rect(196, 184, 64, 48, LW, 6)),
    g("fade", t_make, arrow("M92 180 C 130 180, 150 200, 184 202", (189, 203, "r"), t_make + 0.2, LIME, 3)
      + arrow("M92 238 C 130 238, 150 218, 184 215", (189, 214, "r"), t_make + 0.5, LIME, 3)),
    g("out", t_write, g("fade", t_make, txt(228, 215, "5", 20, G, code=True, weight=600))),
    g("pop", t_write + 0.25, txt(228, 215, "6", 20, G, code=True, weight=600)),
    during(t_make + 0.3, t_follow, txt(306, 214, "safe", 15, LIME, weight=600)),
    g("fade", t_follow + 0.35, txt(306, 206, "needs", 13, LW, weight=600) + txt(306, 226, "unsafe", 14, LIME, code=True, weight=600)),
    during(t_write, t_read, txt(56, 154, "write", 13, CORAL, weight=600)),
    g("fade", t_read, txt(56, 274, "read", 13, LIME, weight=600)),
    g("pop", t_read + 0.3, txt(228, 268, "prints " + output("raw")[0], 15, LIME, code=True, weight=600)),
)

# ---------- 7 unsafe function ----------
src = snippet("examples/terms.rs")
call = snippet("examples/terms.rs", "call")
assert output("terms") == ["7"]
rustc("terms", "error[E0133]: call to unsafe function `first`")
t_skip, t_empty, t_note, t_caller, t_comment, t_two, t_forget = (
    T(7, "skips the bounds", 1), T(7, "empty list", 3), T(7, "The note", 5), T(7, "Whoever calls", 9), T(7, "A safety comment", 12),
    T(7, "has two items", 14), T(7, "Forget the", 16))
figs["TermsToMeet"] = both(
    code(src, y0=4, lh=17, marks=[(4, t_skip, t_note), (0, t_note, t_caller), (1, t_note + 0.2, t_caller)]),
    during(t_empty, t_note, txt(20, 148, "list", 13, MUT, "start", code=True) + rect(56, 130, 70, 26, "none", 6, MID, 2, True) + txt(91, 148, "empty", 13, MUT)
           + txt(140, 149, "item 0 is not there \u2717", 14, CORAL, "start", weight=600)),
    g("fade", t_caller, txt(16, 146, "the caller", 13, MUT, "start", weight=600)),
    g("fade", t_caller, rect(8, 154, 344, 48, P, 10, LIME)),
    g("fade", t_comment, rect(14, 159, 332, 18, MID, 4) + code_line(22, 173, call[0])),
    g("fade", t_caller, code_line(22, 193, call[1])),
    g("fade", t_two, txt(24, 232, "list", 13, MUT, "start", code=True) + cells(64, 211, [7, 8]) + txt(166, 233, "not empty", 14, LW, "start", weight=600)),
    tick(252, 234, t_two + 0.4),
    error_box(250, ["error[E0133]: call to unsafe function"], t_forget),
)

# ---------- 8 safe Rust refuses ----------
src = snippet("fail/halves.rs")
rustc("halves", "error[E0499]: cannot borrow `list` as mutable more than once at a time")
t_left, t_right, t_never, t_sees, t_ref, t_rather, t_sure = (
    T(8, "the left half", 1), T(8, "the right half", 2), T(8, "never overlap", 4), T(8, "only sees", 6), T(8, "and refuses", 9),
    T(8, "would rather", 11), T(8, "When you are", 14))
xs = [92, 136, 180, 224]
figs["TooCareful"] = both(
    code(src, y0=4, lh=18, marks=[(1, t_left, t_right), (2, t_right, t_never)]),
    g("fade", 0.4, "".join(val(x, 142, 40, str(i + 1), h=34) for i, x in enumerate(xs))),
    g("fade", t_left, line(94, 184, 174, 184, LIME, 4) + txt(134, 204, "left", 14, LIME, code=True, weight=600)),
    g("fade", t_right, line(182, 184, 262, 184, LIME, 4) + txt(222, 204, "right", 14, LIME, code=True, weight=600)),
    during(t_never, t_sees, txt(308, 164, "no overlap", 14, LIME, weight=600)),
    during(t_never, t_sees, line(178, 132, 178, 192, LIME, 2, True)),
    g("fade", t_sees, rect(86, 136, 184, 46, "none", 8, CORAL, 3) + txt(312, 154, "one list,", 13, CORAL, weight=600) + txt(312, 172, "two &mut", 13, CORAL, weight=600)),
    error_box(214, ["error[E0499]: cannot borrow `list`", "as mutable more than once at a time"], t_ref, 13),
    during(t_rather, t_sure, txt(180, 284, "Better to refuse than to risk it.", 15, LW, weight=600)),
    g("fade", t_sure, txt(180, 284, "You know more. Unsafe can help.", 15, LIME, weight=600)),
)

# ---------- 9 the walk ----------
src = snippet("examples/split.rs")
assert output("split") == ["[10, 2, 30, 4]"] and output("split_std") == output("split")
t_takes, t_len, t_ptr, t_chk, t_build, t_one, t_mid, t_cannot, t_caller, t_std = (
    T(9, "Split takes", 0.5), T(9, "the length", 3), T(9, "a raw pointer", 4), T(9, "it checks", 6), T(9, "builds two", 9), T(9, "from the start", 11),
    T(9, "from the middle", 12), T(9, "cannot overlap", 13), T(9, "The caller", 15), T(9, "The standard", 18))
xs = [66, 120, 174, 228]
figs["SafeWrapper"] = both(
    code(src, y0=2, lh=14.5, marks=[(0, t_takes, t_len), (2, t_len, t_ptr), (3, t_ptr, t_chk), (4, t_chk, t_build), (6, t_build, t_one), (8, t_one, t_mid), (7, t_mid, t_cannot), (9, t_mid, t_cannot),
                                  (5, t_cannot, t_caller)]),
    g("fade", 0.4, "".join(rect(x, 206, 50, 32, LW, 5) for x in xs)),
    g("fade", 0.4, "".join(txt(x + 25, 227, str(v), 15, G, code=True, weight=600) for x, v in zip(xs, [1, 2, 3, 4]) if v in (2, 4))),
    g("out", t_caller, g("fade", 0.4, txt(91, 227, "1", 15, G, code=True, weight=600) + txt(199, 227, "3", 15, G, code=True, weight=600))),
    g("pop", t_caller + 0.25, rect(66, 206, 50, 32, LIME, 5) + txt(91, 227, "10", 15, G, code=True, weight=600)),
    g("pop", t_caller + 0.6, rect(174, 206, 50, 32, LIME, 5) + txt(199, 227, "30", 15, G, code=True, weight=600)),
    g("fade", t_takes, txt(54, 227, "list", 13, MUT, "end", code=True)),
    g("fade", t_len, txt(290, 227, "len 4", 13, LW, "start", code=True, weight=600)),
    g("fade", t_ptr, txt(52, 199, "p", 14, LIME, code=True, weight=600)), arrow("M68 189 V201", (68, 205, "d"), t_ptr, LIME, 3),
    g("fade", t_chk, txt(152, 199, "mid", 14, LW, code=True, weight=600) + txt(186, 199, "2 \u2264 4 \u2713", 13, LIME, "start", weight=600)),
    arrow("M172 189 V201", (172, 205, "d"), t_chk, LW, 3),
    g("fade", t_one, line(69, 245, 167, 245, LIME, 4) + txt(118, 262, "left", 14, LIME, code=True, weight=600)),
    g("fade", t_mid, line(177, 245, 275, 245, LIME, 4) + txt(226, 262, "right", 14, LIME, code=True, weight=600)),
    during(t_cannot, t_caller, txt(312, 258, "no overlap", 13, LIME, weight=600)),
    during(t_caller, t_std, txt(180, 287, "caller: no unsafe needed", 15, LW, weight=600)),
    g("fade", t_std, txt(180, 287, "std has it: list.split_at_mut(2)", 14, LIME, code=True, weight=600)),
)

# ---------- 10 C ----------
decl, use = snippet("examples/call_c.rs"), snippet("examples/call_c.rs", "use")
safe_line = snippet("examples/call_c_safe.rs")[0]
assert output("call_c") == ["3"] and output("call_c_safe") == ["3"]
rustc("extern_plain", "error: extern blocks must be unsafe")
t_can, t_block, t_trust, t_marked, t_abs, t_minus, t_back, t_every, t_mark = (
    T(10, "functions written in C", 1), T(10, "An extern block", 3), T(10, "cannot check", 6), T(10, "is marked", 8), T(10, "Here we call", 10),
    T(10, "Minus three", 12), T(10, "three comes", 14), T(10, "The call", 16), T(10, "unless you", 18))
figs["CallC"] = both(
    code(decl, y0=4, lh=19, marks=[(1, t_block, t_marked), (0, t_marked, t_abs)]),
    code(use, y0=82, lh=19, marks=[(1, t_abs, t_back), (2, t_back, t_every), (1, t_every, None)]),
    g("fade", 0.4, zone(8, 164, 146, 88, "Rust", LIME)),
    g("fade", t_can, zone(206, 164, 146, 88, "C", MUT) + txt(279, 214, "abs", 18, LW, code=True, weight=600)),
    line(180, 162, 180, 254, MID, 3, True),
    during(t_trust, t_abs, txt(279, 240, "not checked", 13, CORAL, weight=600)),
    during(t_minus, t_back, g("move", t_minus + 0.2, val(212, 192, 40, "-3", LW, G, 32, 15), ";--dx:-142px")),
    g("fade", t_back, g("move", t_back + 0.1, val(70, 192, 40, "3", LIME, G, 32, 15), ";--dx:142px")),
    g("fade", t_mark, code_line(22, 280, safe_line, 13) + txt(344, 280, "your word", 13, LIME, "end", weight=600)),
)

# ---------- 11 statics and unions ----------
st, un = snippet("examples/counter.rs"), snippet("examples/union.rs")
assert output("counter") == ["1"] and output("union")[0] == "1.0 1065353216"
rustc("static_ref", "error: creating a shared reference to mutable static")
t_stat, t_any, t_race, t_pref, t_union, t_same, t_write, t_read, t_strange, t_know = (
    T(11, "A mutable static", 0.5), T(11, "any code", 3), T(11, "Two threads", 5), T(11, "A Mutex", 8), T(11, "A union", 10), T(11, "same bytes", 12),
    T(11, "Write a decimal", 14), T(11, "read it as", 16), T(11, "huge number", 17), T(11, "cannot know", 19))
figs["RarerDoors"] = both(
    rect(8, 4, 344, 30, P, 8, MID), code_line(20, 24, st[0]),
    g("fade", t_any, rect(150, 46, 60, 42, LW, 6)), g("fade", t_any, txt(180, 73, "HITS", 14, G, code=True, weight=600)),
    g("fade", t_race, pill(8, 50, 84, 34, "thread a", CORAL, LW, 13, P, False) + pill(268, 50, 84, 34, "thread b", CORAL, LW, 13, P, False)),
    arrow("M94 67 H140", (145, 67, "r"), t_race + 0.2, CORAL, 3), arrow("M266 67 H220", (215, 67, "l"), t_race + 0.4, CORAL, 3),
    g("fade", t_race + 0.6, txt(118, 104, "data race", 13, CORAL, weight=600)),
    g("fade", t_pref, txt(238, 104, "safer: a Mutex", 13, LIME, weight=600)),
    g("fade", t_union, code(un, y0=116, lh=17, d0=t_union, marks=[(1, t_write, t_read), (2, t_read, None)])),
    g("fade", t_same, "".join(rect(100 + 40 * i, 214, 36, 28, LW, 4) for i in range(4)) + txt(90, 233, "in memory", 13, MUT, "end")),
    g("fade", t_write, "".join(txt(118 + 40 * i, 233, b, 13, G, code=True, weight=600) for i, b in enumerate(output("union")[1].strip("[]").split(", ")))),
    g("fade", t_write, txt(102, 264, "float", 13, MUT, "start", code=True) + txt(102, 284, "1.0", 15, LIME, "start", code=True, weight=600)),
    g("fade", t_read, txt(178, 264, "whole", 13, MUT, "start", code=True)),
    g("pop", t_strange, txt(178, 284, "1065353216", 15, CORAL, "start", code=True, weight=600)),
    g("pop", t_know, txt(312, 233, "right one?", 14, CORAL, weight=600)),
)

# ---------- 12 unsafe impl ----------
src = snippet("examples/send.rs")
assert output("send") == ["7"]
rustc("send", "error[E0277]: `*mut i32` cannot be sent between threads safely")
t_send, t_raw, t_fails, t_write, t_noth, t_word, t_only, t_true, t_false = (
    T(12, "showed Send", 1), T(12, "holds a raw", 4), T(12, "fails to build", 7), T(12, "Write unsafe", 9), T(12, "checked nothing", 12), T(12, "took your word", 14),
    T(12, "only owner", 16), T(12, "is true", 17), T(12, "A false", 18))
figs["SignedPromise"] = both(
    code(src, y0=4, lh=19, marks=[(0, t_raw, t_write), (3, t_write, t_only), (2, t_only, None)], skip=(2, 3)),
    g("fade", t_write, code_line(22, 25 + 38, src[2]) + code_line(22, 25 + 57, src[3])),
    g("fade", 0.4, zone(8, 104, 104, 88, "main") + zone(248, 104, 104, 88, "thread", LIME)),
    g("fade", t_send, pill(146, 108, 68, 24, "Send?", LIME, LIME, 13, G)),
    g("out", t_write, g("fade", t_send, line(180, 142, 180, 188, CORAL, 5))),
    during(t_raw, t_write + 0.6, val(26, 136, 68, "Slot", LW)),
    during(t_fails, t_write, txt(136, 172, "\u2717", 26, CORAL, weight=600)),
    move(t_write + 0.6, t_write + 0.8, -240, 0, val(266, 136, 68, "Slot", LIME)),
    during(t_fails, t_write, error_box(204, ["error[E0277]: `*mut i32` cannot", "be sent between threads safely"], t_fails)),
    g("fade", t_noth, rect(8, 204, 344, 46, P, 10, LIME) + txt(24, 232, "Compiler check: none", 14, LW, "start", weight=600)),
    g("pop", t_word, txt(338, 232, "signed: you", 14, LIME, "end", weight=600)),
    g("fade", t_only, txt(300, 184, "one owner", 13, LW, weight=600)), tick(342, 185, t_true, True, 14),
    g("fade", t_false, txt(180, 280, "A false promise can be a data race.", 15, CORAL, weight=600)),
)

# ---------- 13 it ran fine ----------
src = snippet("examples/dangling.rs")
t_keep, t_comp, t_push, t_old, t_aims, t_printed, t_luck, t_ub = (
    T(13, "a raw pointer", 3), T(13, "it compiles", 7), T(13, "Push asks", 8), T(13, "old space", 10), T(13, "still aims", 12), T(13, "it printed", 14),
    T(13, "pure luck", 16), T(13, "undefined behavior", 17))
ptr = "M100 122 V132"
figs["RanFine"] = both(
    code(src, y0=4, lh=19, marks=[(1, t_keep, t_push), (2, t_push, t_aims), (3, t_aims, None)]),
    g("pop", t_comp, txt(330, 48, "\u2713", 20, LIME, weight=600)),
    txt(16, 161, "list", 14, MUT, "start", code=True),
    g("out", t_old, g("fade", 0.4, cells(80, 140, [1, 2, 3]))),
    g("fade", t_old + 0.2, hole(80, 140, 128, 32, "freed")),
    move(t_push + 0.3, t_push + 0.5, 0, -44, cells(80, 184, [1, 2, 3])),
    g("pop", t_push + 0.9, val(212, 184, 40, "4", LIME, G, 32, 15)),
    g("fade", t_push + 0.3, txt(16, 205, "new", 13, MUT, "start") + txt(262, 205, "more room", 13, MUT, "start")),
    during(t_keep, t_aims, txt(100, 116, "first", 14, LIME, code=True, weight=600) + arrow(ptr, (100, 136, "d"), t_keep, LIME, 3)),
    g("fade", t_aims + 0.2, txt(100, 116, "first", 14, CORAL, code=True, weight=600) + arrow(ptr, (100, 136, "d"), t_aims + 0.2, CORAL, 3)
      + txt(132, 116, "still aims at the old space", 13, CORAL, "start", weight=600)),
    g("fade", 0.5, out_panel(8, 226, 344, 36)),
    out_line(22, 250, "1", t_printed, LW, 16),
    g("fade", t_luck, txt(44, 250, "right, by luck", 14, CORAL, "start", weight=600)),
    g("fade", t_ub, txt(180, 285, "Undefined behavior", 17, CORAL, weight=600)),
)

# ---------- 14 Miri ----------
miri = open(os.path.join(HERE, "miri", "dangling.txt")).read()
for s in ("error: Undefined Behavior: memory access failed:", "has been freed, so this pointer is dangling", "was allocated here:", "was deallocated here:",
          "3 |     let mut list = vec![1, 2, 3];", "5 |     list.push(4);", '6 |     println!("{}", unsafe { *first });'):
    assert s in miri, s
t_step, t_night, t_stops, t_says, t_made, t_freed, t_only, t_noc, t_nobug = (
    T(14, "runs your program", 1), T(14, "nightly", 5), T(14, "it stops", 7), T(14, "has been freed", 10), T(14, "was made", 12), T(14, "was freed", 14), T(14, "only checks", 15),
    T(14, "most C code", 17), T(14, "No complaint", 18))
sweep = (t_night - t_step) / 3
figs["MiriWatches"] = both(
    code(src, y0=4, lh=20, marks=[(0, t_step, t_step + sweep), (1, t_step + sweep, t_step + 2 * sweep), (2, t_step + 2 * sweep, t_stops), (3, t_stops, t_made), (0, t_made, t_freed),
                                  (2, t_freed, None)]),
    g("fade", t_night, rect(8, 108, 344, 28, P, 8, MID) + txt(20, 127, "$ cargo +nightly miri run", 13, LIME, "start", code=True)),
    g("fade", t_stops, g("shake", t_stops, rect(8, 144, 344, 92, P, 10, CORAL) + txt(20, 164, "error: Undefined Behavior:", 13, CORAL, "start", code=True, weight=600)
      + txt(20, 183, "memory access failed: \u2026", 13, LW, "start", code=True))),
    g("fade", t_says, txt(20, 202, "has been freed, so this pointer is", 13, LW, "start", code=True) + txt(20, 221, "dangling", 13, LW, "start", code=True)),
    g("fade", t_made, txt(338, 25, "\u2190 allocated", 12, LIME, "end", weight=600)),
    g("fade", t_freed, txt(338, 65, "\u2190 deallocated", 12, CORAL, "end", weight=600)),
    g("fade", t_only, txt(18, 260, "\u2022 only the lines that run", 14, LW, "start", weight=600)),
    g("fade", t_noc, txt(212, 260, "\u2022 not most C code", 14, LW, "start", weight=600)),
    g("fade", t_nobug, txt(180, 286, "Silence is not proof.", 16, LIME, weight=600)),
)

# ---------- 15 a safe line breaks it ----------
src, wrong = snippet("examples/pick.rs"), snippet("examples/pick_wrong.rs")
assert [i for i in range(len(src)) if src[i] != wrong[i]] == [1] and "<=" in wrong[1]
assert output("pick") == ["3 0"]
stderr = open(os.path.join(HERE, "examples", "pick_wrong.stderr")).read().strip()
t_first, t_skips, t_change, t_safe, t_ask, t_past, t_debug, t_opt, t_rev = (
    T(15, "checks the position", 1), T(15, "skips the bounds", 3), T(15, "Now change", 5), T(15, "Only a safe", 8), T(15, "Ask for", 10), T(15, "reads past", 13),
    T(15, "debug build", 15), T(15, "is optional", 17), T(15, "So review", 19))
ly = 25 + 16
figs["SafeLineBreaks"] = both(
    code(src, y0=4, lh=16, marks=[(1, t_first, t_skips), (3, t_skips, t_change), (1, t_change, t_past), (3, t_past, None)], skip=(1,)),
    g("out", t_change, g("fade", 0.3, code_line(38, ly, src[1].strip()))),
    g("fade", t_change + 0.2, code_line(38, ly, wrong[1].strip(), bad=True)),
    g("fade", t_safe, txt(338, ly, "\u2190 safe code", 13, CORAL, "end", weight=600)),
    g("fade", 0.4, "".join(txt(98 + 44 * i, 166, str(i), 13, MUT, code=True) for i in range(3)) + cells(78, 172, [1, 2, 3], 40, 32, 4)
      + txt(68, 193, "list", 13, MUT, "end", code=True)),
    g("fade", t_ask, txt(230, 166, "3", 14, CORAL, code=True, weight=600) + rect(210, 172, 40, 32, "none", 5, CORAL, 2, True)),
    g("pop", t_past, txt(230, 195, "?", 18, CORAL, weight=600) + txt(260, 193, "past the end", 13, CORAL, "start", weight=600)),
    g("fade", t_debug, g("shake", t_debug, rect(8, 214, 344, 50, P, 10, CORAL) + txt(20, 234, "debug build: stopped", 13, CORAL, "start", weight=600)
      + txt(20, 253, stderr, 13, LW, "start", code=True))),
    g("fade", t_opt, txt(340, 234, "optional check", 13, MUT, "end", weight=600)),
    g("fade", t_rev, txt(180, 287, "Review what the unsafe line trusts.", 15, LIME, weight=600)),
)

# ---------- 16 clients ----------
t_reth, t_wrap, t_revm, t_terms, t_alloy, t_ci, t_small = (
    T(16, "Reth", 3), T(16, "its wrapper", 6), T(16, "Revm", 8), T(16, "each states", 11), T(16, "Alloy", 13), T(16, "under Miri", 15), T(16, "Small blocks", 17))


def client(y, name, sub, d):
    return g("fade", 0.3, rect(8, y, 344, 74, P, 10, MID)) + g("fade", d, txt(22, y + 28, name, 17, LIME, "start", weight=600) + txt(22, y + 52, sub, 13, MUT, "start"))


figs["KeepItSmall"] = both(
    client(6, "Reth", "Ethereum node", t_reth),
    g("fade", t_reth + 0.8, rect(242, 24, 96, 38, CORAL, 6) + txt(290, 48, "C database", 13, INK, weight=600)),
    g("pop", t_wrap, rect(226, 12, 120, 62, "none", 10, LIME, 3) + txt(180, 48, "wrapper", 13, LW, weight=600)),
    client(88, "Revm", "runs contract code", t_revm),
    g("fade", t_revm + 0.8, txt(342, 116, "pop_unchecked", 13, LW, "end", code=True, weight=600)),
    g("pop", t_terms, rect(228, 126, 116, 26, LIME, 6) + txt(286, 144, "# Safety: \u2026", 13, G, code=True, weight=600)),
    client(170, "Alloy core", "Ethereum types", t_alloy),
    g("fade", t_alloy + 0.6, txt(230, 211, "tests", 14, LW, weight=600)), arrow("M252 207 H270", (274, 207, "r"), t_alloy + 0.7, LW, 3),
    g("pop", t_ci, rect(284, 190, 58, 34, LIME, 8) + txt(313, 212, "Miri \u2713", 14, G, weight=600)),
    "".join(during(0.5 + 0.4 * i, t, code_line(22, 48 + 82 * i, "unsafe { \u2026 }", 14)) for i, t in enumerate((t_reth, t_revm, t_alloy))),
    g("fade", t_small, txt(180, 278, "Small, explained, checked.", 17, LIME, weight=600)),
)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body.replace("</g><g ", "</g>\n<g ") + "\n")
print(len(figs), "figures written")
