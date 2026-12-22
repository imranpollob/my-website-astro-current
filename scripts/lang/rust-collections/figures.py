"""Generate the rust-collections short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/rust-collections/figures.py src/components/shorts/figures/rust-collections
Code shown on the cards is read from the checked snippets next to this file (the lines between
the [card] and [end] comments). Animation timings come from the narration's word timings in
public/shorts/rust-collections/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "rust-collections"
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
def snippet(path, tag="card"):
    lines = open(os.path.join(HERE, path)).read().split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// [{tag}]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    part = lines[a + 1:b]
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


def move(d, dx, dy, inner):
    """inner starts offset by (dx, dy) and slides to where it is drawn at time d."""
    return g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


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


TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)\'|//.*$|\b(?:fn|let|mut|for|in|use)\b|\w+|\s+|.')


def colour_line(line, bad=False):
    parts = []
    for tok in TOKEN.findall(line):
        if bad:
            col = CORAL
        elif tok[0] in "\"'" or tok.startswith("//"):
            col = MUT
        elif tok in ("fn", "let", "mut", "for", "in", "use"):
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


def code(lines, y0=6, lh=18, fs=13, d0=0.15, marks=(), bad=(), dots=False):
    """A code window. marks: (line index, t_in, t_out or None, colour) highlight bars.
    bad: (line index, time) turns a line coral from that time."""
    assert all(18 + 4 * (len(l) - len(l.lstrip())) + len(l.lstrip()) * fs * 0.6 <= 346 for l in lines), lines
    top = 28 if dots else 8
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
        x, y = 18 + ind * 4, base + i * lh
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
        body += txt(20, y + 21 + 18 * i, s, 12, CORAL if i == 0 else LW, "start", code=True)
    return g("fade", d, g("shake", d, body))


def out_panel(x, y, w, h, label="output"):
    return rect(x, y, w, h, P, 8, MID) + txt(x + 10, y + 16, label, 12, MUT, "start")


def chip(x, y, w, v, fill=LW, ink=G, h=30, fs=14):
    return cell(x, y, w, h, v, fill, ink, fs)


figs = {}

# ---------- cover: four shapes of collection ----------
tile = lambda x, y, name: rect(x, y, 166, 108, P, 12, MID) + txt(x + 83, y + 22, name, 15, LIME, code=True, weight=600)
vec = "".join(cell(22 + i * 36, 66, 33, 33, str(v), LW, G, 14) for i, v in enumerate([10, 20, 30, 40]))
pairs = "".join(cell(196, 55 + i * 30, 52, 24, k, LIME, G, 13) + txt(264, 72 + i * 30, "\u2192", 16, LW) + cell(280, 55 + i * 30, 52, 24, v, LW, G, 13) for i, (k, v) in enumerate([("Ana", "30"), ("Bo", "25")]))
guests = (f'<circle cx="91" cy="205" r="36" fill="{MID}" stroke="{LW}" stroke-width="2"/>'
          + cell(66, 181, 40, 24, "Ana", LW, G, 13) + cell(80, 209, 40, 24, "Bo", LW, G, 13))
line = "".join(cell(214 + i * 38, 180, 34, 34, v, LW, G, 13) for i, v in enumerate(["Cy", "Bo", "Di"]))
figs["Cover"] = "\n".join([
    g("up", 0.1, tile(8, 24, "Vec") + vec),
    g("up", 0.35, tile(186, 24, "HashMap") + pairs),
    g("up", 0.6, tile(8, 140, "HashSet") + guests),
    g("up", 0.85, tile(186, 140, "VecDeque") + line + txt(231, 236, "front", 12, MUT) + txt(307, 236, "back", 12, MUT)),
    cap("Which one fits the job?", 1.5, 278, LW, 17),
])

# ---------- card 2: ask for position five ----------
new_card()
src = snippet("examples/index.rs")
assert output("index") == ["None"]
t_list, t_three, t_pos, t_both, t_five, t_what = T(2, "list that can grow"), T(2, "three numbers"), T(2, "positions zero"), T(2, "Both print lines"), T(2, "position five"), T(2, "What do you think")
CW, X0 = 52, 24


def locker(i, v):
    return cell(X0 + i * CW, 140, 48, 40, v, LW, G, 16)


ghost = lambda i: rect(X0 + i * CW, 140, 48, 40, "none", 5, MUT, 1.5, True)
figs["AskFive"] = "\n".join([
    code(src, y0=8, lh=20, marks=[(2, t_both, None, MID), (3, t_both, None, MID)]),
    g("fade", t_list, txt(X0, 130, "v", 15, LW, "start", code=True, weight=600)),
    *[g("pop", t_three + 0.2 * i, locker(i, str(v))) for i, v in enumerate([10, 20, 30])],
    *[g("fade", t_pos + 0.35 * i, txt(X0 + i * CW + 24, 198, str(i), 14, MUT, code=True)) for i in range(3)],
    g("fade", t_both, "".join(ghost(i) + txt(X0 + i * CW + 24, 198, str(i), 14, MUT, code=True) for i in (3, 4, 5))),
    g("drop", t_five, g("fade", t_five, arrow(f"M{X0 + 5 * CW + 24} 232 V208", (X0 + 5 * CW + 24, 206, "u"), t_five, CORAL, 3))),
    g("pop", t_what, txt(X0 + 5 * CW + 24, 168, "?", 26, CORAL, weight=600)),
    cap("Same position. Same answer?", t_what + 0.2, 268, LW),
])

# ---------- card 4: push and pop ----------
new_card()
src = snippet("examples/push.rs")
o = output("push")
assert o == ["[10, 20, 30]", "Some(30)", "[10, 20]"]
t_row, t_push, t_pop, t_opt, t_empty, t_four = T(4, "row of lockers"), T(4, "Push adds"), T(4, "Pop takes"), T(4, "returns an Option"), T(4, "may be empty"), T(4, "Part four")
CW, X0 = 56, 40
third = move(t_pop + 0.2, -96, 0, cell(X0 + 2 * CW + 96, 142, 52, 38, "30", LIME, G, 16))
figs["GrowRow"] = "\n".join([
    code(src, marks=[(1, t_push, t_pop, MID), (3, t_pop, None, MID)]),
    g("fade", t_row, txt(X0 - 20, 167, "v", 15, LW, code=True, weight=600) + cell(X0, 142, 52, 38, "10", LW, G, 16) + cell(X0 + CW, 142, 52, 38, "20", LW, G, 16)),
    g("fade", t_push, g("drop", t_push, third)),
    g("fade", t_pop + 0.7, rect(X0 + 2 * CW, 142, 52, 38, "none", 5, MUT, 1.5, True)),
    g("fade", t_pop + 0.7, txt(300, 196, "popped", 12, LIME)),
    g("fade", t_row, out_panel(8, 202, 344, 80)),
    g("pop", t_push + 0.5, txt(22, 237, o[0], 14, LW, "start", code=True)),
    g("pop", t_opt, txt(22, 256, o[1], 14, LIME, "start", code=True, weight=600)),
    g("pop", t_empty, txt(22, 275, o[2], 14, LW, "start", code=True)),
    g("fade", t_four, txt(338, 256, "push may move", 12, MUT, "end") + txt(338, 273, "the row (part 4)", 12, MUT, "end")),
])

# ---------- card 5: get or panic ----------
new_card()
src = snippet("examples/index.rs")[2:]
panic = open(os.path.join(HERE, "examples", "index.stderr")).read().strip()
assert panic == "index out of bounds: the len is 3 but the index is 5"
t_get, t_past, t_none, t_on, t_br, t_panic, t_use = T(5, "get method"), T(5, "Past the end it"), T(5, "returns None"), T(5, "carries on"), T(5, "Square brackets"), T(5, "they panic"), T(5, "Use get")
CW, X0 = 52, 24
row = "".join(cell(X0 + i * CW, 66, 48, 34, str(v), LW, G, 15) for i, v in enumerate([10, 20, 30]))
row += "".join(rect(X0 + i * CW, 66, 48, 34, "none", 5, MUT, 1.5, True) for i in (3, 4, 5))
row += "".join(txt(X0 + i * CW + 24, 116, str(i), 13, MUT, code=True) for i in range(6))
px = X0 + 5 * CW + 24
figs["GetOrPanic"] = "\n".join([
    code(src, y0=6, lh=20, marks=[(0, t_get, t_br, MID), (1, t_br, t_use, MID), (0, t_use, None, MID)]),
    g("fade", 0.4, row),
    g("fade", t_past, g("up", t_past, f'<path d="M{px} 121 l-7 10 h14 z" fill="{CORAL}"/>')),
    g("up", t_none, rect(40, 142, 280, 40, P, 10, LIME) + txt(56, 167, "v.get(5)", 14, LW, "start", code=True) + txt(304, 167, "None", 16, LIME, "end", code=True, weight=600)),
    g("fade", t_on, txt(180, 201, "the program carries on", 13, LIME, weight=600)),
    g("fade", t_br, txt(22, 229, "v[5]", 14, LW, "start", code=True)),
    error_box(236, ["panicked: index out of bounds: the len", "is 3 but the index is 5"], t_panic, 52),
])

# ---------- card 6: loop by reference ----------
new_card()
src = snippet("examples/loops.rs")
o = output("loops")
assert o == ["11", "21", "31"]
t_mut, t_star, t_watch, t_shared, t_prints = T(6, "Loop over a mutable"), T(6, "The star"), T(6, "Watch each one"), T(6, "Then a shared"), T(6, "It prints")
says = [T(6, "eleven"), T(6, "twenty one"), T(6, "thirty one")]
step = max(0.55, (t_shared - t_watch - 0.2) / 3)
ups = [t_watch + i * step for i in range(3)]
CW, X0 = 60, 92
cells, frames = [], []
for i, v in enumerate([10, 20, 30]):
    x = X0 + i * CW
    cells.append(g("fade", 0.4, cell(x, 190, 52, 32, "", LW)))
    cells.append(g("out", ups[i], g("fade", 0.4, txt(x + 26, 212, str(v), 16, G, code=True, weight=600))))
    cells.append(g("pop", ups[i] + 0.15, cell(x, 190, 52, 32, str(v + 1), LIME, G, 16)))
    f = rect(x - 3, 187, 58, 38, "none", 7, LIME, 3)
    frames.append(during(ups[i], ups[i + 1] if i < 2 else t_shared, f))
    frames.append(during(says[i], says[i + 1] if i < 2 else says[i] + 1.5, rect(x - 3, 187, 58, 38, "none", 7, LW, 3)))
figs["LoopInPlace"] = "\n".join([
    code(src, lh=17, marks=[(2, t_mut, t_star, MID), (3, t_star, t_shared, MID), (5, t_shared, t_prints, MID), (6, t_prints, None, MID)]),
    g("fade", 0.4, txt(52, 211, "v", 15, LW, code=True, weight=600)),
    *cells,
    *frames,
    g("fade", t_shared, out_panel(8, 234, 344, 56)),
    *[g("pop", says[i], txt(X0 + i * CW + 26, 274, o[i], 16, LIME, code=True, weight=600)) for i in range(3)],
])

# ---------- card 7: the loop that eats the vector ----------
new_card()
src = snippet("fail/eaten.rs")
fix = snippet("examples/borrow.rs", "fix")[0].rstrip(" {")
assert output("borrow") == ["Ana", "1"]
t_leave, t_takes, t_move, t_used, t_ask, t_no, t_borrow = T(7, "Leave out"), T(7, "takes the vector"), T(7, "name moves"), T(7, "used up"), T(7, "Ask for its length"), T(7, "compiler refuses"), T(7, "Borrow it")
box = lambda x, label: rect(x, 132, 130, 62, P, 10, LW) + txt(x + 65, 149, label, 13, MUT, code=True)
figs["LoopEats"] = "\n".join([
    code(src, marks=[(1, t_takes, t_ask, MID), (4, t_ask, None, MID)], bad=[(4, t_no)]),
    g("fade", 0.4, box(22, "v")),
    g("fade", t_leave + 0.3, box(208, "name")),
    arrow("M158 172 H202", (204, 172, "r"), t_takes, LIME, 3),
    move(t_move, -186, 0, g("fade", 0.6, chip(232, 156, 82, '"Ana"'))),
    g("fade", t_used, rect(28, 154, 118, 34, G, 6, CORAL, 2, True) + txt(87, 176, "moved away", 14, CORAL, weight=600)),
    error_box(204, ["error[E0382]: borrow of moved value:", "`v`"], t_no, 52),
    g("fade", t_borrow, rect(30, 264, 300, 30, P, 8, LIME) + txt(180, 284, "fix:  " + fix, 14, LIME, code=True, weight=600)),
])

# ---------- card 8: hash map as a coat check ----------
new_card()
src = snippet("examples/map.rs")
o = output("map")
assert o == ["Some(26)", "None"]
t_coat, t_ticket, t_name, t_age, t_again, t_new, t_get, t_missing = T(8, "coat check"), T(8, "hand over a ticket"), T(8, "ticket is a name"), T(8, "coat is an age"), T(8, "Insert the same"), T(8, "new age replaces"), T(8, "Get returns"), T(8, "missing name")


def pair(y, k, inner):
    return chip(48, y, 90, k, LIME) + txt(170, y + 21, "\u2192", 18, LW) + inner


val = lambda y, v, fill=LW: chip(202, y, 90, v, fill)
figs["CoatCheck"] = "\n".join([
    code(src, lh=17, marks=[(1, t_name, t_age, MID), (2, t_age, t_again, MID), (3, t_again, t_get, MID), (4, t_get, t_missing, MID), (5, t_missing, None, MID)]),
    g("fade", t_coat, txt(93, 141, "key (ticket)", 13, MUT) + txt(247, 141, "value (coat)", 13, MUT)),
    g("up", t_name, pair(150, '"Ana"', g("pop", t_age, val(150, "30")))),
    g("up", t_name + 0.4, pair(186, '"Bo"', during(t_age + 0.3, t_new, val(186, "25")) + g("pop", t_new + 0.3, val(186, "26", LIME)))),
    g("fade", t_new + 0.3, txt(322, 207, "new", 12, LIME)),
    g("fade", t_get, out_panel(8, 224, 344, 68)),
    g("pop", t_get + 0.5, txt(22, 262, 'get("Bo")', 13, MUT, "start", code=True) + txt(150, 262, o[0], 15, LIME, "start", code=True, weight=600)),
    g("pop", t_missing + 0.3, txt(22, 282, 'get("Cy")', 13, MUT, "start", code=True) + txt(150, 282, o[1], 15, CORAL, "start", code=True, weight=600)),
])

# ---------- card 9: a String moves into the map ----------
new_card()
src = snippet("fail/moved.rs")
fix = snippet("examples/keep.rs", "fix")[0]
t_owns, t_copy, t_moved, t_empty, t_use, t_fail, t_clone = T(9, "owns what you put"), T(9, "Numbers are copied"), T(9, "String is moved"), T(9, "old variable gives"), T(9, "Use that variable afterwards"), T(9, "build fails"), T(9, "Insert a clone")
box = lambda x, w, label: rect(x, 108, w, 76, P, 10, LW) + txt(x + w / 2, 126, label, 13, MUT, code=True)
figs["MovedIn"] = "\n".join([
    code(src, marks=[(2, t_owns, t_use, MID), (3, t_use, None, MID)], bad=[(3, t_fail)]),
    g("fade", 0.4, box(14, 130, "name") + box(188, 158, "ages (the map)")),
    move(t_moved, -168, -4, g("fade", 0.5, chip(204, 142, 66, '"Ana"'))),
    g("pop", t_copy, chip(278, 142, 56, "30", LIME)),
    g("fade", t_copy + 0.3, txt(306, 198, "copied", 12, LIME)),
    g("fade", t_moved + 0.5, txt(237, 198, "moved", 12, LW)),
    g("fade", t_empty, rect(33, 138, 92, 36, "none", 6, CORAL, 1.5, True) + txt(79, 161, "moved away", 12, CORAL, weight=600)),
    error_box(206, ["error[E0382]: borrow of moved value:", "`name`"], t_fail, 52),
    g("fade", t_clone, rect(20, 264, 320, 30, P, 8, LIME) + txt(180, 284, fix, 13, LIME, code=True, weight=600)),
])

# ---------- card 10: entry, the fork ----------
new_card()
src = snippet("examples/count.rs")
lines = [src[3].strip(), src[4].strip()]
assert lines == ["let n = seen.entry(word).or_insert(0);", "*n += 1;"]
t_count, t_entry, t_or, t_new, t_ref, t_add = T(10, "To count things"), T(10, "the entry of"), T(10, "Or insert"), T(10, "key is new"), T(10, "mutable reference"), T(10, "Add one")
pbox = lambda x, y, w, h, stroke, a, b, col=LW: rect(x, y, w, h, P, 10, stroke) + txt(x + w / 2, y + 20, a, 13, col, weight=600) + txt(x + w / 2, y + 38, b, 12, MUT)
figs["EntryFork"] = "\n".join([
    code(lines, lh=20, marks=[(0, t_entry, t_add, MID), (1, t_add, None, MID)]),
    g("fade", t_count, txt(180, 86, "seen.entry(word)", 15, LW, code=True, weight=600)),
    arrow("M150 94 C130 110 92 106 92 124", (92, 126, "d"), t_entry + 0.2),
    arrow("M210 94 C230 110 268 106 268 124", (268, 126, "d"), t_entry + 0.4),
    g("up", t_entry + 0.5, pbox(20, 130, 144, 48, MID, "key is there", "keep its count")),
    g("up", t_or, pbox(196, 130, 144, 48, LIME, "key is new", "or_insert: put 0", LIME)),
    g("fade", t_new, rect(193, 127, 150, 54, "none", 12, LIME, 2)),
    arrow("M92 182 C92 202 150 190 160 206", (162, 208, "d"), t_ref),
    arrow("M268 182 C268 202 210 190 200 206", (198, 208, "d"), t_ref),
    g("up", t_ref + 0.3, rect(100, 212, 160, 34, LW, 8) + txt(180, 234, "n: &mut count", 14, G, code=True, weight=600)),
    g("pop", t_add, rect(128, 254, 104, 34, LIME, 8) + txt(180, 276, "*n += 1", 15, G, code=True, weight=600)),
])

# ---------- card 11: count three words ----------
new_card()
src = snippet("examples/count.rs")
o = output("count")
assert o == ["Some(2)", "Some(1)"]
t_tea, t_zero, t_one, t_jam, t_jam1, t_again, t_there, t_two, t_print = T(11, "First comes tea"), T(11, "starts at zero"), T(11, "then becomes one"), T(11, "Next is jam"), T(11, "so jam becomes"), T(11, "Then tea again"), T(11, "already there"), T(11, "Tea becomes two"), T(11, "The two print")
words = "".join(cell(70 + i * 62, 186, 56, 26, w, LW, G, 13) for i, w in enumerate(['"tea"', '"jam"', '"tea"']))
word_frames = [during(a, b, rect(67 + i * 62, 183, 62, 32, "none", 7, LIME, 3)) for i, (a, b) in enumerate([(t_tea, t_jam), (t_jam, t_again), (t_again, t_print)])]
key = lambda y, k: cell(30, y, 56, 28, k, LIME, G, 13)
num = lambda y, v, fill=LW: cell(96, y, 44, 28, v, fill, G, 15)
figs["CountWalk"] = "\n".join([
    code(src, lh=17, marks=[(2, t_tea, t_zero, MID), (3, t_zero, t_one, MID), (4, t_one, t_jam, MID), (2, t_jam, t_jam + 0.6, MID),
                            (3, t_jam + 0.6, t_jam1 + 0.3, MID), (4, t_jam1 + 0.3, t_again, MID), (2, t_again, t_there, MID), (3, t_there, t_two, MID),
                            (4, t_two, t_print, MID), (6, t_print, None, MID), (7, t_print, None, MID)]),
    g("fade", 0.4, txt(14, 204, "words", 13, MUT, "start", code=True) + words),
    *word_frames,
    g("fade", 0.5, txt(14, 232, "seen", 13, MUT, "start", code=True) + f'<path d="M8 238 H170" stroke="{MID}" stroke-width="2"/>'),
    g("pop", t_zero, key(242, '"tea"')),
    during(t_zero, t_one, num(242, "0")),
    during(t_one + 0.3, t_two, num(242, "1")),
    g("pop", t_two + 0.3, num(242, "2", LIME)),
    g("pop", t_jam + 0.6, key(272, '"jam"')),
    during(t_jam + 0.6, t_jam1 + 0.3, num(272, "0")),
    g("fade", t_jam1 + 0.6, num(272, "1")),
    during(t_there, t_print, txt(152, 261, "no zero", 12, LIME, "start")),
    g("fade", t_print, out_panel(212, 224, 140, 72)),
    g("pop", t_print + 0.9, txt(224, 262, o[0], 15, LIME, "start", code=True, weight=600)),
    g("pop", t_print + 1.5, txt(224, 286, o[1], 15, LIME, "start", code=True, weight=600)),
])

# ---------- card 12: sorted keys ----------
new_card()
src = snippet("examples/sorted.rs")
o = output("sorted")
assert o == ["10 Ana", "20 Bo", "30 Cy"]
t_hash, t_order, t_use, t_sorted, t_thirty, t_ten, t_small = T(12, "A hash map visits"), T(12, "When order matters"), T(12, "use a B-tree map"), T(12, "keeps the keys sorted"), T(12, "Thirty goes in"), T(12, "ten prints first"), T(12, "smallest key")
CW, X0 = 112, 14


def entry(i, k, v, fill=LW):
    x = X0 + i * CW
    return rect(x, 190, 108, 34, fill, 6) + txt(x + 54, 212, f'{k} "{v}"', 14, G, code=True, weight=600)


in30, in10, in20 = t_sorted, t_sorted + 0.8, t_sorted + 1.6
slots = "".join(rect(X0 + i * CW + 2, 192, 104, 30, "none", 6, MUT, 1.5, True) for i in range(3))
# 30 goes in first (slot 0), then makes room twice as smaller keys arrive.
cy = move(in10, -CW, 0, move(in20, -CW, 0, g("fade", in30, entry(2, 30, "Cy"))))
scatter = "".join(cell(x, y, 56, 28, str(k), MID, LW, 14) for x, y, k in [(70, 190, 20), (156, 212, 30), (238, 186, 10)])
figs["SortedKeys"] = "\n".join([
    code(src, lh=17, marks=[(1, in30, in10, MID), (2, in10, in20, MID), (3, in20, t_thirty, MID), (1, t_thirty, t_ten, MID), (4, t_ten, t_small, MID), (5, t_ten, t_small, MID)]),
    during(t_hash, t_use, txt(180, 180, "HashMap: any order", 13, CORAL, weight=600) + scatter),
    g("fade", t_use, txt(180, 180, "BTreeMap: sorted by key", 13, LIME, weight=600) + slots),
    cy,
    g("fade", in10, entry(0, 10, "Ana")),
    g("pop", in20 + 0.2, entry(1, 20, "Bo")),
    g("fade", t_ten, out_panel(8, 232, 344, 60)),
    *[g("pop", t_ten + 0.35 * i, txt(62 + 116 * i, 273, v, 15, LIME, code=True, weight=600)) for i, v in enumerate(o)],
    g("fade", t_small, rect(X0 - 3, 187, 114, 40, "none", 7, LIME, 3)),
])

# ---------- card 13: hash set as a guest list ----------
new_card()
src = snippet("examples/set.rs")
o = output("set")
assert o == ["true", "true", "false", "2"]
t_list, t_insert, t_true, t_again, t_false, t_size, t_map = T(13, "guest list"), T(13, "Insert answers"), T(13, "value is new"), T(13, "Insert Ana again"), T(13, "answers false"), T(13, "same size"), T(13, "a hash map with")
a1, b1 = t_insert, max(t_true + 0.4, t_insert + 1.0)
row_y = 232
ans = lambda i, x, d, col: g("pop", d, txt(x, 272, o[i], 16, col, code=True, weight=600))
figs["GuestList"] = "\n".join([
    code(src, marks=[(1, a1, b1, MID), (2, b1, t_again, MID), (3, t_again, t_size, MID), (4, t_size, None, MID)]),
    g("fade", t_list, rect(20, 124, 200, 88, MID, 44, LW) + txt(120, 144, "seen", 13, MUT, code=True)),
    g("pop", a1, chip(42, 156, 70, '"Ana"')),
    g("pop", b1, chip(128, 156, 70, '"Bo"')),
    g("fade", t_again, g("shake", t_false, rect(262, 156, 74, 30, "none", 6, CORAL, 2, True) + txt(299, 176, '"Ana"', 14, CORAL, code=True, weight=600))),
    arrow("M258 171 H228", (224, 171, "l"), t_again + 0.3, CORAL, 3),
    g("fade", t_false, txt(299, 205, "already in", 12, CORAL)),
    g("fade", a1, out_panel(8, 228, 344, 58)),
    ans(0, 50, a1 + 0.4, LIME), ans(1, 126, b1 + 0.4, LIME), ans(2, 208, t_false + 0.2, CORAL), ans(3, 300, t_size + 0.2, LW),
    g("fade", t_size + 0.2, txt(300, 244, "len", 12, MUT, code=True)),
    g("fade", t_map, txt(286, 140, "keys, no values", 12, LIME, weight=600)),
])

# ---------- card 14: removing from the front of a Vec ----------
new_card()
src = snippet("examples/front.rs")
assert output("front") == ['Ana ["Bo", "Cy"]']
t_quick, t_slow, t_remove, t_slide, t_three, t_million = T(14, "quick at the end"), T(14, "slow at the front"), T(14, "Remove the first"), T(14, "slides down"), T(14, "With three names"), T(14, "With a million")
CW, X0 = 84, 54
pos = lambda i, v, fill=LW: cell(X0 + i * CW, 150, 78, 36, v, fill, G, 15)
slots = "".join(rect(X0 + i * CW + 2, 152, 74, 32, "none", 5, MUT, 1.5, True) + txt(X0 + i * CW + 39, 204, str(i), 13, MUT, code=True) for i in range(3))
figs["FrontShift"] = "\n".join([
    code(src, lh=20, marks=[(1, t_quick, t_remove, MID), (2, t_remove, t_three, MID), (3, t_three, None, MID)]),
    g("fade", 0.4, slots),
    move(t_remove, 0, 44, g("fade", 0.5, cell(X0, 106, 78, 36, '"Ana"', CORAL, G, 15))),
    move(t_slide, CW, 0, g("fade", 0.6, pos(0, '"Bo"'))),
    move(t_slide + 0.45, CW, 0, g("fade", 0.7, pos(1, '"Cy"'))),
    g("fade", t_remove + 0.3, txt(X0 + 90, 129, "first = Ana", 13, CORAL, "start", code=True, weight=600)),
    arrow(f"M{X0 + CW + 30} 214 H{X0 + CW - 12}", (X0 + CW - 16, 214, "l"), t_slide, LIME),
    arrow(f"M{X0 + 2 * CW + 30} 214 H{X0 + 2 * CW - 12}", (X0 + 2 * CW - 16, 214, "l"), t_slide + 0.45, LIME),
    g("up", t_three, rect(20, 228, 320, 28, P, 8, MID) + txt(180, 247, "3 names: 2 move", 14, LW, code=True)),
    g("up", t_million, rect(20, 262, 320, 28, P, 8, CORAL) + txt(180, 281, "1,000,000 names: 999,999 move", 14, CORAL, code=True, weight=600)),
])

# ---------- card 15: a VecDeque as a ticket line ----------
new_card()
src = snippet("examples/queue.rs")
o = output("queue")
assert o == ['Some("Ana")', 'Some("Bo")', "1"]
t_both, t_line, t_join, t_served, t_nobody, t_opt = T(15, "quick at both"), T(15, "ticket line"), T(15, "join at the back"), T(15, "next one served"), T(15, "nobody else"), T(15, "Pop front returns")
joins = [t_join, t_join + 0.6, t_join + 1.2]
leave1 = max(t_served + 0.6, joins[2] + 0.8)
leave2 = max(t_nobody + 0.3, leave1 + 0.9)
CW, X0 = 76, 66
person = lambda i, v: cell(X0 + i * CW, 184, 70, 32, v, LW, G, 14)
gone = []
for i, (v, t_out) in enumerate([('"Ana"', leave1), ('"Bo"', leave2)]):
    x = X0 + i * CW
    gone.append(g("out", t_out, g("fade", joins[i], g("slide2", joins[i], person(i, v)))))
    # the served person walks off past the front
    gone.append(during(t_out, t_out + 0.7, move(t_out + 0.1, i * CW + 67, 0, cell(X0 - 56, 184, 48, 32, v.strip('"'), LIME, G, 13))))
figs["TicketLine"] = "\n".join([
    code(src, lh=17, marks=[(1, joins[0], joins[1], MID), (2, joins[1], joins[2], MID), (3, joins[2], leave1, MID), (4, leave1, leave2, MID),
                            (5, leave2, t_opt, MID), (6, t_opt, None, MID)]),
    g("fade", t_line, txt(X0, 176, "front", 13, LIME, "start", weight=600) + txt(X0 + 3 * CW - 6, 176, "back", 13, LIME, "end", weight=600)
      + f'<path d="M{X0 - 6} 222 H{X0 + 3 * CW}" stroke="{MID}" stroke-width="4" stroke-linecap="round"/>'),
    *gone,
    g("fade", joins[2], g("slide2", joins[2], person(2, '"Cy"'))),
    g("fade", t_nobody, txt(X0 + 2 * CW + 35, 238, "stays put", 12, MUT)),
    g("fade", leave1, out_panel(8, 244, 344, 48)),
    g("pop", leave1 + 0.3, txt(74, 283, o[0], 14, LIME, code=True, weight=600)),
    g("pop", leave2 + 0.3, txt(210, 283, o[1], 14, LIME, code=True, weight=600)),
    g("pop", t_opt + 0.3, txt(326, 283, o[2], 15, LW, code=True, weight=600)),
    g("fade", t_opt + 0.3, txt(326, 260, "len", 12, MUT, code=True)),
])

# ---------- card 16: which one ----------
new_card()
t_two, t_list, t_key, t_switch, t_sorted, t_seen, t_queue = T(16, "these two"), T(16, "A list in order"), T(16, "A lookup by key"), T(16, "Switch for"), T(16, "Sorted keys"), T(16, "Only asking"), T(16, "A queue calls")


def choice(y, need, name, stroke, col):
    return (rect(8, y, 344, 38, P, 10, stroke) + txt(22, y + 24, need, 14, LW, "start") + txt(338, y + 24, name, 15, col, "end", code=True, weight=600))


figs["WhichOne"] = "\n".join([
    g("fade", t_two, txt(10, 20, "start here", 13, LIME, "start", weight=600)),
    g("up", t_list, choice(28, "a list in order", "Vec", LIME, LIME)),
    g("up", t_key, choice(72, "look up by key", "HashMap", LIME, LIME)),
    g("fade", t_switch, txt(10, 134, "switch for a special need", 13, MUT, "start")),
    g("up", t_sorted, choice(142, "keys kept sorted", "BTreeMap", MID, LW)),
    g("up", t_seen, choice(186, "seen it before?", "HashSet", MID, LW)),
    g("up", t_queue, choice(230, "a queue", "VecDeque", MID, LW)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures")
