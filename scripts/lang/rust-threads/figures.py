"""Generate the rust-threads short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/rust-threads/figures.py src/components/shorts/figures/rust-threads
Code shown on the cards is read from the checked snippets next to this file (the lines between
the [card] and [end] comments). Animation timings come from the narration's word timings in
public/shorts/rust-threads/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "rust-threads"
SCRATCH = "/tmp/claude-1000/lang-rust-threads"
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


KEYWORDS = ("fn", "let", "mut", "for", "in", "match", "move", "struct", "use")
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

# ---------- 1 cover ----------
figs["Cover"] = "\n".join([
    txt(18, 74, "main", 15, LW, "start", weight=600),
    drawn("M18 90 H342", 0.2, LW, 6),
    drawn("M80 90 C 118 90, 104 190, 142 190 H232 C 270 190, 256 90, 294 90", 0.7, LIME, 6),
    g("pop", 0.7, '<circle cx="80" cy="90" r="9" fill="#b9e769"/>' + txt(80, 66, "spawn", 14, LIME, code=True, weight=600)),
    g("pop", 1.6, '<circle cx="294" cy="90" r="9" fill="#b9e769"/>' + txt(294, 66, "join", 14, LIME, code=True, weight=600)),
    g("pop", 1.1, rect(132, 168, 110, 44, P, 10, LIME) + cells(147, 176, [1, 2, 3], 24, 28, 4)),
    g("fade", 1.3, txt(187, 236, "new thread", 15, LW, weight=600)),
    g("pop", 1.8, rect(146, 112, 82, 34, LIME, 17) + txt(187, 134, "\u2713 Send", 15, G, weight=600)),
    g("fade", 2.1, txt(180, 280, "Checked before it runs.", 17, LIME, weight=600)),
])

# ---------- 2 the hook ----------
src = snippet("fail/borrow.rs")
rustc("borrow", "error[E0373]: closure may outlive the current function, but it borrows `list`")
t_list, t_thread, t_print, t_wait, t_q = (T(2, "Main makes", 0.5), T(2, "starts a new thread", 2.2), T(2, "print that list", 4.0),
                                          T(2, "Main waits", 5.4), T(2, "Does this compile", 7.0))
figs["CanBorrow"] = "\n".join([
    code(src, y0=6, lh=20, marks=steps([(0, t_list), (1, t_thread), (2, t_print), (4, t_wait)])),
    g("pop", t_list, zone(8, 140, 152, 84, "main") + txt(20, 178, "list", 13, MUT, "start", code=True) + cells(22, 184, [1, 2, 3])),
    g("pop", t_thread, zone(218, 140, 134, 84, "new thread", LIME) + txt(285, 194, "print list", 14, LW, weight=600)),
    arrow("M216 200 H166", (162, 200, "l"), t_print, LIME, 3),
    g("fade", t_print + 0.3, txt(189, 190, "&list", 13, LIME, code=True, weight=600)),
    g("pop", t_q, rect(132, 236, 96, 56, P, 12, CORAL) + txt(180, 276, "?", 34, CORAL, weight=600)),
])

# ---------- 4 spawn ----------
src = snippet("examples/spawn.rs")
t_spawn, t_new, t_nowait, t_both, t_end, t_never = (
    T(4, "Spawn takes", 0.6), T(4, "on a new thread", 2.6), T(4, "Main does not wait", 4.0),
    T(4, "Both run", 5.4), T(4, "when main ends", 7.4), T(4, "may never show", 9.6))
figs["SpawnTwo"] = "\n".join([
    code(src, y0=6, lh=20, marks=[(0, t_spawn, t_nowait), (3, t_nowait, None)]),
    txt(12, 141, "main", 13, LW, "start", weight=600),
    g("fade", 0.4, line(70, 136, 110, 136)),
    g("fade", t_new, txt(12, 193, "helper", 13, LIME, "start", weight=600)),
    drawn("M104 136 C 130 136, 122 188, 150 188", t_new, LIME),
    drawn("M150 188 H256", t_both, LIME),
    drawn("M110 136 H264", t_nowait, LW),
    g("fade", t_both, txt(188, 167, "both running", 13, MUT)),
    g("pop", t_end, rect(266, 114, 66, 44, P, 8, CORAL) + txt(299, 141, "end", 14, CORAL, weight=600)),
    g("pop", t_end + 0.6, txt(270, 196, "\u2717", 24, CORAL, weight=600) + txt(312, 194, "cut off", 13, CORAL, weight=600)),
    g("fade", 0.5, out_panel(8, 214, 344, 76)),
    out_line(22, 244, "hello from main", t_nowait + 0.5),
    g("fade", t_never, rect(16, 254, 218, 26, "none", 6, CORAL, 2, True) + txt(26, 272, "hello from the helper", 13, MUT, "start", code=True)
      + txt(246, 272, "maybe never", 13, CORAL, "start", weight=600)),
])

# ---------- 5 join ----------
src = snippet("examples/join.rs")
assert output("join") == ["main keeps working", "answer: 42"]
t_ticket, t_keeps, t_join, t_stops, t_done, t_back, t_result, t_fortytwo = (
    T(5, "a ticket", 0.6), T(5, "Main keeps working", 2.6), T(5, "you join", 4.2), T(5, "Main stops", 5.2),
    T(5, "is done", 6.4), T(5, "get back", 7.6), T(5, "in a result", 9.4), T(5, "forty two", 11.0))
figs["JoinWait"] = "\n".join([
    code(src, y0=6, lh=20, marks=steps([(0, t_ticket), (1, t_keeps), (2, t_join), (3, t_fortytwo)])),
    txt(12, 141, "main", 13, LW, "start", weight=600),
    g("fade", 0.4, line(62, 136, 96, 136)),
    g("fade", t_ticket, txt(12, 201, "thread", 13, LIME, "start", weight=600)),
    drawn("M92 136 C 118 136, 108 196, 136 196 H250", t_ticket, LIME),
    g("pop", t_ticket + 0.3, rect(108, 111, 84, 30, LW, 6) + txt(150, 131, "job", 14, G, code=True, weight=600)
      + '<circle cx="108" cy="126" r="5" fill="#00463c"/><circle cx="192" cy="126" r="5" fill="#00463c"/>'),
    drawn("M196 136 H226", t_keeps, LW),
    g("pop", t_join, '<circle cx="232" cy="136" r="8" fill="#e6f5c8"/>' + txt(232, 118, "join", 13, LW, code=True, weight=600)),
    g("fade", t_stops, line(246, 136, 292, 136, MUT, 4, True) + txt(304, 118, "waiting", 13, MUT)),
    g("pop", t_done, val(224, 180, 66, "6 * 7", P, LW, 30, 14, LIME)),
    arrow("M290 190 C 316 190, 316 168, 316 156", (316, 150, "u"), t_back, LIME),
    move(t_back, t_back + 0.2, -51, 57, val(296, 124, 40, "42", LIME, G, 24, 14)),
    g("pop", t_result, txt(284, 176, "Ok(42)", 14, LIME, code=True, weight=600)),
    g("fade", 0.5, out_panel(8, 222, 344, 70)),
    out_line(22, 254, output("join")[0], t_keeps + 0.4),
    out_line(22, 278, output("join")[1], t_fortytwo, LIME),
])

# ---------- 6 may outlive ----------
src = snippet("fail/borrow.rs")
t_longer, t_borrows, t_vanish, t_join, t_refuses = (
    T(6, "run longer", 0.8), T(6, "only borrows", 3.2), T(6, "could vanish", 5.0), T(6, "Our join", 7.4), T(6, "spawn refuses", 10.0))
figs["Outlive"] = "\n".join([
    code(src, y0=6, lh=19, marks=steps([(1, t_longer), (2, t_borrows), (4, t_join), (1, t_refuses)])),
    txt(12, 145, "main", 13, LW, "start", weight=600),
    g("fade", 0.4, line(62, 141, 214, 141)),
    g("fade", t_vanish, line(214, 129, 214, 153, CORAL) + txt(280, 145, "main is over", 13, CORAL, weight=600)),
    txt(12, 215, "thread", 13, LIME, "start", weight=600),
    drawn("M80 141 C 104 141, 92 211, 118 211", t_longer, LIME),
    drawn("M118 211 H340", t_longer + 0.4, LIME),
    g("out", t_vanish, g("fade", 0.4, cells(132, 152, [1, 2, 3], 26, 28, 4))),
    g("fade", t_vanish + 0.2, hole(132, 152, 86, 28, "gone")),
    during(t_borrows, t_vanish, arrow("M260 204 C 260 182, 248 168, 228 167", (222, 167, "l"), t_borrows, LIME, 3)
           + txt(296, 186, "borrows", 13, LIME, weight=600)),
    g("fade", t_vanish + 0.2, arrow("M260 204 C 260 182, 248 168, 228 167", (222, 167, "l"), t_vanish + 0.2, CORAL, 3)
      + txt(294, 186, "points at?", 13, CORAL, weight=600)),
    error_box(230, ["error[E0373]: closure may outlive", "the current function"], t_refuses),
])

# ---------- 7 move ----------
src = snippet("fail/moved.rs")
rustc("moved", "error[E0382]: borrow of moved value: `list`")
assert output("moved_ok") == ["[1, 2, 3]"]
t_write, t_owns, t_works, t_given, t_ask, t_fail = (
    T(7, "Write move", 0.5), T(7, "owns the list", 2.0), T(7, "hook works", 4.6), T(7, "given the list away", 6.0),
    T(7, "Ask main", 7.6), T(7, "build fails", 9.4))
bad_y = 27 + 19 * 4
figs["MoveIn"] = "\n".join([
    code(src, y0=6, lh=19, marks=[(1, t_write, t_ask)], skip=(4,)),
    g("fade", t_ask, rect(14, bad_y - 13, 332, 19, MID, 4) + code_line(22, bad_y, src[4], bad=True)),
    g("fade", t_write, rect(20 + 7.8 * src[1].index("move"), 33, 36, 19, "none", 4, LIME, 2)),
    g("fade", 0.4, zone(8, 138, 160, 88, "main") + txt(20, 178, "list", 13, MUT, "start", code=True)),
    g("fade", 0.4, zone(192, 138, 160, 88, "new thread", LIME)),
    g("fade", t_owns + 0.5, hole(22, 184, 128, 32)),
    move(0.4, t_owns, -184, 0, cells(206, 184, [1, 2, 3])),
    g("pop", t_works, txt(272, 176, "prints " + output("moved_ok")[0], 13, LIME, code=True, weight=600)),
    g("pop", t_ask + 0.3, txt(104, 156, "len?", 15, CORAL, code=True, weight=600)),
    error_box(236, ["error[E0382]: borrow of moved value:", "`list`"], t_fail),
])

# ---------- 8 walk ----------
src = snippet("examples/walk.rs")
assert output("walk") == ["waiting", "hi Ana"]
t_name, t_spawn, t_build, t_wprint, t_join, t_back, t_last = (
    T(8, "Main makes", 0.5), T(8, "Spawn moves", 2.0), T(8, "builds a greeting", 3.8), T(8, "prints waiting", 5.4),
    T(8, "main joins", 6.6), T(8, "comes back", 8.8), T(8, "Last", 10.4))
figs["Handover"] = "\n".join([
    code(src, y0=4, lh=18, marks=steps([(0, t_name), (1, t_spawn), (2, t_build), (4, t_wprint), (5, t_join), (6, t_last)])),
    g("fade", 0.4, zone(8, 152, 160, 74, "main")),
    g("pop", t_spawn, zone(192, 152, 160, 74, "new thread", LIME)),
    during(t_spawn + 0.5, t_build + 0.3, hole(22, 182, 70, 34)),
    during(t_name, t_build, g("move", t_spawn, val(206, 182, 70, '"Ana"'), ";--dx:-184px;--dy:0px")),
    during(t_build, t_back, val(206, 182, 100, '"hi Ana"', LIME)),
    during(t_join, t_back, txt(88, 204, "join: waiting", 13, LW, weight=600)),
    g("fade", t_back, hole(206, 182, 100, 34, "done")),
    move(t_back, t_back + 0.1, 184, 0, val(22, 182, 100, '"hi Ana"', LIME)),
    g("fade", 0.5, out_panel(8, 236, 344, 58)),
    out_line(22, 262, output("walk")[0], t_wprint + 0.3),
    out_line(22, 284, output("walk")[1], t_last + 0.4, LIME),
])

# ---------- 9 panic ----------
src = snippet("examples/panic.rs")
assert output("panic") == ["it panicked", "main still runs"]
p = subprocess.run(["cargo", "run", "-q", "--example", "panic"], cwd=HERE, capture_output=True, text=True,
                   env=dict(os.environ, CARGO_TARGET_DIR="/tmp/claude-1000/lang-target/rust-threads"))
assert p.returncode == 0 and "out of ink" in p.stderr and "panicked at" in p.stderr, p.stderr
t_panics, t_only, t_err, t_carries, t_printed, t_match, t_unwrap = (
    T(9, "thread panics", 0.8), T(9, "only that thread", 2.6), T(9, "hands you an error", 4.4), T(9, "main carries on", 6.0),
    T(9, "still gets printed", 7.4), T(9, "Match on", 9.0), T(9, "unwrap it", 10.4))
figs["PanicStays"] = "\n".join([
    code(src, y0=4, lh=17, marks=[(1, t_panics, t_err), (3, t_err, t_carries), (5, t_err + 0.3, t_carries), (7, t_carries, t_match),
                                  (3, t_match, None)]),
    g("fade", 0.4, zone(8, 164, 140, 76, "new thread", LIME)),
    g("pop", t_panics, g("shake", t_panics, rect(8, 164, 140, 76, "none", 10, CORAL, 3) + val(22, 190, 112, "panic!", CORAL, INK, 34, 15))),
    g("fade", t_only, txt(78, 258, "stopped", 13, CORAL, weight=600)),
    move(t_err, t_err + 0.1, -76, 0, val(100, 266, 52, "Err", CORAL, INK, 28, 14)),
    g("fade", 0.5, out_panel(160, 164, 192, 130)),
    out_line(172, 202, "out of ink", t_panics + 0.5, CORAL, 13),
    g("fade", t_printed, txt(340, 202, "panic", 12, CORAL, "end")),
    out_line(172, 236, output("panic")[0], t_carries, LW, 13),
    out_line(172, 260, output("panic")[1], t_carries + 0.6, LIME, 13),
    g("fade", t_unwrap, txt(256, 284, "unwrap: main panics too", 12, MUT)),
])

# ---------- 10 scope ----------
src = snippet("examples/scope.rs")
assert output("scope") == ["10 from [1, 2, 3, 4]"]
t_open, t_must, t_borrow, t_half, t_owns = (
    T(10, "fenced area", 0.6), T(10, "must finish", 3.0), T(10, "safely borrow", 4.8), T(10, "two threads each", 8.0),
    T(10, "Main still owns", 10.4))
XS = [78, 130, 182, 234]
figs["ScopeFence"] = "\n".join([
    code(src, y0=4, lh=16, marks=[(1, t_open, t_borrow), (6, t_must, t_borrow), (2, t_borrow, t_owns), (3, t_borrow + 0.3, t_owns),
                                  (7, t_owns, None)]),
    g("fade", t_open, rect(8, 154, 344, 72, "none", 12, LIME, 2.5, True) + txt(180, 170, "scope", 13, LIME, code=True, weight=600)),
    g("pop", t_must, rect(24, 178, 136, 40, P, 10, MID) + txt(58, 203, "a", 15, LW, code=True, weight=600)),
    g("pop", t_must + 0.3, rect(200, 178, 136, 40, P, 10, MID) + txt(234, 203, "b", 15, LW, code=True, weight=600)),
    g("fade", 0.4, txt(60, 256, "n", 14, MUT, code=True) + "".join(val(x, 236, 48, str(i + 1), h=30) for i, x in enumerate(XS))),
    arrow("M92 219 L 102 231", (103, 233, "d"), t_borrow, LIME),
    arrow("M268 219 L 258 231", (257, 233, "d"), t_borrow + 0.3, LIME),
    g("fade", t_half, line(84, 273, 174, 273, LW, 2) + line(188, 273, 278, 273, LW, 2)),
    g("pop", t_half + 0.3, val(92, 182, 52, "3", LIME, G, 32, 16)),
    g("pop", t_half + 0.6, val(268, 182, 52, "7", LIME, G, 32, 16)),
    g("pop", t_owns, txt(180, 294, output("scope")[0], 15, LIME, code=True, weight=600)),
])

# ---------- 11 borrow rules inside a scope ----------
src = snippet("fail/two_writers.rs")
good = snippet("examples/two_counters.rs")
assert output("two_counters") == ["1 1"] and output("scope_mutex") == ["2"]
assert good[2].strip() == "s.spawn(|| misses += 1);" and good[:2] == src[:2]
rustc("two_writers", "error[E0499]: cannot borrow `hits` as mutable more than once at a time")
t_off, t_same, t_two, t_fail, t_own, t_works, t_share = (
    T(11, "rules off", 0.6), T(11, "same counter", 2.4), T(11, "two mutable borrows", 3.8), T(11, "build fails", 5.4),
    T(11, "its own counter", 7.0), T(11, "it works", 8.4), T(11, "To share one", 9.8))
ly = 27 + 20 * 2
figs["ScopeRules"] = "\n".join([
    code(src, y0=6, lh=20, marks=[(1, t_same, t_own), (2, t_same + 0.3, t_own), (2, t_own, None)], skip=(2,)),
    g("out", t_own, g("fade", 0.3, code_line(38, ly, src[2].strip()))),
    g("fade", t_own, code_line(38, ly, good[2].strip())),
    g("pop", t_off, pill(8, 126, 92, 32, "thread a", LW, LW, 13, P, False) + pill(260, 126, 92, 32, "thread b", LW, LW, 13, P, False)),
    during(0.4, t_own, txt(180, 126, "hits", 13, MUT, code=True) + val(150, 132, 60, "0", h=34)),
    during(t_same, t_own, arrow("M102 142 H144", (148, 142, "r"), t_same, CORAL, 3) + arrow("M258 142 H216", (212, 142, "l"), t_two, CORAL, 3)),
    during(t_two, t_own, txt(122, 176, "&mut", 13, CORAL, code=True, weight=600) + txt(238, 176, "&mut", 13, CORAL, code=True, weight=600)),
    during(t_fail, t_own, error_box(196, ["error[E0499]: cannot borrow `hits`", "as mutable more than once at a time"], t_fail, 12.5)),
    g("fade", t_own, txt(137, 118, "hits", 13, MUT, code=True) + txt(223, 118, "misses", 13, MUT, code=True)),
    g("pop", t_own, rect(112, 126, 50, 34, P, 5, LIME) + rect(198, 126, 50, 34, P, 5, LIME)),
    g("fade", t_own, arrow("M102 143 H107", (110, 143, "r"), t_own, LIME, 3) + arrow("M258 143 H253", (250, 143, "l"), t_own, LIME, 3)),
    during(t_own, t_works, txt(137, 149, "0", 16, LW, code=True, weight=600) + txt(223, 149, "0", 16, LW, code=True, weight=600)),
    g("pop", t_works, txt(137, 149, "1", 16, LIME, code=True, weight=600) + txt(223, 149, "1", 16, LIME, code=True, weight=600)),
    g("pop", t_works, out_panel(8, 188, 344, 48) + txt(22, 218, output("two_counters")[0], 15, LIME, "start", code=True, weight=600)),
    g("fade", t_share, pill(36, 252, 288, 34, "one shared counter: Mutex, Part 8", LIME, LW, 14, P, False)),
])

# ---------- 12 channel ----------
src = snippet("examples/channel.rs")
assert output("channel") == ["got done"]
rustc("sent", "error[E0382]: borrow of moved value: `note`")
t_pipe, t_ends, t_takes, t_drops, t_waits, t_arrives, t_moves = (
    T(12, "a pipe", 0.5), T(12, "One end sends", 1.8), T(12, "takes the sending end", 3.6), T(12, "drops a note", 5.0),
    T(12, "Main waits", 6.2), T(12, "it arrives", 8.0), T(12, "Sending moves", 9.2))
figs["ChannelPipe"] = "\n".join([
    code(src, y0=4, lh=17, marks=steps([(0, t_pipe), (1, t_takes), (3, t_drops), (5, t_waits), (6, t_arrives + 0.6), (3, t_moves)])),
    g("fade", 0.4, zone(8, 156, 104, 86, "thread", LIME) + zone(248, 156, 104, 86, "main")),
    g("pop", t_pipe, rect(112, 188, 136, 34, MID, 4) + line(112, 188, 248, 188, LIME, 3) + line(112, 222, 248, 222, LIME, 3)),
    g("pop", t_ends, txt(130, 178, "tx", 14, LW, code=True, weight=600) + txt(230, 178, "rx", 14, LW, code=True, weight=600)),
    g("fade", t_ends + 0.4, txt(140, 240, "send", 13, MUT) + txt(214, 240, "receive", 13, MUT)),
    g("fade", t_takes, rect(104, 186, 16, 38, LIME, 4)),
    during(t_waits, t_arrives, txt(300, 210, "waiting\u2026", 13, LW, weight=600)),
    move(t_drops, t_arrives - 0.5, -240, 0, val(264, 188, 72, '"done"', LIME, G, 34, 14)),
    g("fade", t_moves, hole(24, 188, 72, 34)),
    g("fade", 0.5, out_panel(8, 252, 344, 42)),
    out_line(22, 280, output("channel")[0], t_arrives + 0.8, LIME),
])

# ---------- 13 many senders ----------
src = snippet("examples/senders.rs")
assert output("senders") == ["total 60"]
t_clone, t_each, t_land, t_order, t_sum, t_name = (
    T(13, "Clone the sending", 0.6), T(13, "each thread", 1.8), T(13, "land in one", 4.0), T(13, "order they arrive", 6.4),
    T(13, "make sixty", 9.0), T(13, "module is called", 10.6))
rows = [168, 204, 240]
arrive = {20: 0, 10: 1, 30: 2}
flights = []
for y, v in zip(rows, [10, 20, 30]):
    k = arrive[v]
    x = 222 - 46 * k  # the first to arrive sits nearest the receiver
    flights.append(move(t_each + 0.3, t_land + 0.7 * k, 52 - x, y + 2 - 205, val(x, 205, 40, str(v), LW, G, 26, 14)))
figs["ManySenders"] = "\n".join([
    code(src, y0=4, lh=17, marks=[(2, t_clone, t_land), (3, t_each, t_land), (6, t_land, None)]),
    "".join(g("pop", t_each + 0.15 * i, rect(8, y, 90, 30, P, 8, LIME) + txt(27, y + 20, "tx", 13, LW, code=True, weight=600)) for i, y in enumerate(rows)),
    g("fade", t_land - 0.3, rect(122, 196, 148, 44, "none", 8, MID, 2, True) + txt(196, 186, "one queue", 13, MUT)),
    g("fade", t_land - 0.3, rect(286, 196, 66, 44, P, 8, LIME) + txt(319, 186, "rx", 14, LW, code=True, weight=600)),
    *flights,
    g("fade", t_order, txt(196, 260, "arrival order can vary", 13, CORAL, weight=600)),
    g("pop", t_sum, txt(319, 224, "60", 18, LIME, code=True, weight=600)),
    g("pop", t_sum + 0.4, txt(319, 276, output("senders")[0], 13, LIME, code=True, weight=600)),
    g("fade", t_name, txt(180, 293, "mpsc: multiple producer, single consumer", 13, LW, weight=600)),
])

# ---------- 14 a spare sender ----------
assert output("still_open") == ["total 60", "Err(Timeout)", "Err(Disconnected)"]
assert src[5] == "drop(tx);"
t_ends, t_clone, t_holds, t_forget, t_never, t_nothing, t_sits = (
    T(14, "every sender", 0.6), T(14, "Each clone", 2.8), T(14, "still holds", 4.6), T(14, "Forget to drop", 6.2),
    T(14, "never ends", 7.6), T(14, "Nothing crashes", 8.8), T(14, "just sits", 10.6))
dy = 25 + 17 * 5
figs["SpareSender"] = "\n".join([
    code(src, y0=4, lh=17, marks=[(6, t_ends, t_forget), (5, t_forget, None)]),
    g("fade", t_forget, line(20, dy - 4, 98, dy - 4, CORAL, 3) + txt(110, dy, "\u2190 forgotten", 13, CORAL, "start", weight=600)),
    "".join(g("out", t_clone + 0.35 * i + 0.3, g("fade", 0.4, pill(8 + 70 * i, 168, 62, 32, "clone", LW, LW, 13, P))) for i in range(3)),
    g("fade", t_clone + 1.3, "".join(hole(8 + 70 * i, 168, 62, 32, "gone") for i in range(3))),
    g("fade", 0.4, pill(226, 168, 126, 32, "main's tx", MID, LW, 13, P)),
    g("pop", t_holds, rect(226, 168, 126, 32, "none", 8, CORAL, 3) + txt(289, 218, "still alive", 13, CORAL, weight=600)),
    g("fade", 0.4, rect(8, 228, 196, 62, P, 10, LIME) + txt(20, 250, "rx loop", 13, LW, "start", weight=600)),
    g("fade", t_ends, txt(20, 275, "is any sender left?", 13, MUT, "start")),
    "".join(g("pop", t_never + 0.5 * i, f'<circle cx="{138 + 18 * i}" cy="246" r="5" fill="#ff6f59"/>') for i in range(3)),
    g("fade", t_nothing, out_panel(214, 228, 138, 62)),
    g("fade", t_sits, txt(226, 270, "(nothing)", 14, CORAL, "start", code=True, weight=600)),
])

# ---------- 15 Send ----------
src = snippet("fail/rc.rs")
rustc("rc", "error[E0277]: `Rc<String>` cannot be sent between threads safely")
t_know, t_marker, t_move, t_rc, t_count, t_fail, t_arc = (
    T(15, "what may cross", 0.4), T(15, "marker called Send", 2.0), T(15, "may move to", 4.4), T(15, "does not have it", 6.6),
    T(15, "two threads could", 8.0), T(15, "build fails", 10.2), T(15, "Arc is", 11.4))
figs["SendGate"] = "\n".join([
    code(src, y0=4, lh=18, marks=[(2, t_rc, t_arc), (0, t_count, t_fail)]),
    g("fade", 0.4, zone(8, 122, 104, 100, "main") + zone(248, 122, 104, 100, "thread", LIME)),
    g("pop", t_marker, pill(146, 123, 68, 24, "Send?", LIME, LIME, 13, G)),
    g("fade", t_marker + 0.2, line(180, 196, 180, 220, LIME, 4)),
    during(t_move, t_rc, move(t_move, t_move + 0.2, -240, 0, val(264, 152, 72, "i32", LIME))),
    during(t_rc, t_arc, val(24, 152, 72, "Rc", LW)),
    g("pop", t_rc + 0.5, g("out", t_arc, txt(140, 177, "\u2717", 24, CORAL, weight=600))),
    during(t_count, t_arc, val(14, 192, 92, "count: 2", CORAL, INK, 24, 13)),
    move(t_arc, t_arc + 0.2, -240, 0, val(264, 152, 72, "Arc", LIME)),
    g("fade", t_arc + 0.9, txt(180, 177, "\u2713", 24, LIME, weight=600)),
    error_box(234, ["error[E0277]: `Rc<String>` cannot", "be sent between threads safely"], t_fail),
])

# ---------- 16 Sync, and the parts decide ----------
rustc("cell", "`Cell<i32>` cannot be shared between threads safely")
rustc("rc_share", "`Rc<i32>` cannot be shared between threads safely")
rustc("parts", "`Rc<String>` cannot be sent between threads safely", "required because it appears within the type `Job`")
t_sync, t_share, t_num, t_cell, t_parts, t_races, t_timing = (
    T(16, "second marker", 0.4), T(16, "many threads", 1.8), T(16, "A number", 4.0), T(16, "A Cell", 5.0),
    T(16, "Rust works both", 7.6), T(16, "no data races", 10.4), T(16, "Deadlocks can", 12.0))


def mark(x, y, ok, d):
    return g("pop", d, txt(x, y, "\u2713" if ok else "\u2717", 18, LIME if ok else CORAL, weight=600))


def row(y, name, send, sync, d):
    return (g("fade", d, rect(8, y - 19, 344, 27, P, 6) + txt(22, y, name, 14, LW, "start", code=True, weight=600))
            + mark(224, y, send, d + 0.2) + mark(306, y, sync, d + 0.5))


figs["SyncParts"] = "\n".join([
    g("fade", 0.3, txt(22, 22, "type", 13, MUT, "start") + txt(224, 22, "Send", 14, LW, code=True, weight=600)),
    g("fade", t_sync, txt(306, 22, "Sync", 14, LIME, code=True, weight=600)),
    g("fade", t_share, txt(180, 46, "Sync: shared borrows may cross", 13, MUT)),
    row(72, "i32", True, True, t_num),
    row(103, "Cell<i32>", True, False, t_cell),
    row(134, "Rc<i32>", False, False, t_parts),
    row(165, "Arc<i32>", True, True, t_parts + 0.4),
    g("fade", t_parts + 0.8, rect(8, 184, 214, 70, P, 10, MID) + txt(20, 204, "struct Job", 13, LW, "start", code=True, weight=600)
      + val(20, 214, 190, "name: Rc<String>", CORAL, INK, 30, 13)),
    g("pop", t_parts + 1.6, txt(288, 214, "so Job is", 13, MUT) + txt(288, 240, "not Send", 15, CORAL, weight=600)),
    g("fade", t_races, txt(180, 275, "Safe Rust: no data races", 15, LIME, weight=600)),
    g("fade", t_timing, txt(180, 294, "Deadlocks can still happen", 13, MUT)),
])

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures written")
