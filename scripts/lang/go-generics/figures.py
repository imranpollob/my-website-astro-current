"""Generate the go-generics short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/go-generics/figures.py src/components/shorts/figures/go-generics [draft.yaml]

Code on the cards is sliced from the checked programs (the lines between `// show` and `// end`),
and outputs and errors are read from their out.txt and err.txt. Animation timings come from
the narration's word timings (public/shorts/go-generics/audio/manifest.json). Before the first
narration, pass a draft YAML to get rough placeholder timings.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "go-generics"
OUT = sys.argv[1]
DRAFT = sys.argv[2] if len(sys.argv) > 2 else None
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YAML_PATH = DRAFT or os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
YAML_LINES = open(YAML_PATH).read().split("\n")
TITLES = [l.split("title:", 1)[1].strip() for l in YAML_LINES if re.match(r"  (- |  )title:", l)]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


if os.path.exists(MAN) and not DRAFT:
    CARDS = json.load(open(MAN))["cards"]
else:
    # placeholder timings, 0.36 s a word, only until the narration exists
    CARDS, title, in_cards = [], None, False
    cover = next(l.split("intro:", 1)[1].strip() for l in YAML_LINES if l.startswith("  intro:"))
    CARDS.append({"text": YAML_LINES[0].split("title:", 1)[1].strip() + " " + cover})
    for l in YAML_LINES:
        in_cards = in_cards or l == "cards:"
        if not in_cards:
            continue
        if l.startswith("  - "):
            CARDS.append({"text": ""})
        m = re.match(r"  (?:- |  )(title|text):\s*(.*)", l)
        if m:
            CARDS[-1]["text"] = (CARDS[-1]["text"] + " " + m.group(2)).strip()
    for c_ in CARDS:
        c_["words"] = [[0.3 + 0.36 * i, 0] for i in range(len(c_["text"].split()))]


def body_start(card):
    """Index of the first body word: the narration reads the title before the text."""
    words = [norm(w) for w in CARDS[card - 1]["text"].split()]
    for t in TITLES:
        tw = [norm(w) for w in t.split()]
        if words[:len(tw)] == tw:
            return len(tw)
    return 0


def T(card, phrase, nth=0):
    """Start time of the nth occurrence of phrase in a card's narration body (the cover is card 1)."""
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(body_start(card), len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase)
    return c["words"][hits[nth]][0]


# ---------- the checked programs ----------
def read(*parts):
    return open(os.path.join(HERE, *parts)).read()


def snip(name, tag="", kind="run"):
    """The lines of kind/name/main.go between `// show [tag]` and the next `// end`, dedented."""
    lines = read(kind, name, "main.go").split("\n")
    start = next(i for i, l in enumerate(lines) if l.strip() == ("// show " + tag).strip())
    end = next(i for i in range(start + 1, len(lines)) if lines[i].strip() == "// end")
    body = [l for l in lines[start + 1:end] if l.strip()]
    cut = min(len(l) - len(l.lstrip("\t")) for l in body)
    return [l[cut:] for l in body]


def output(name):
    return read("run", name, "out.txt").rstrip("\n").split("\n")


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def gone(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    assert t_out > t_in, (t_in, t_out)
    return g("out", t_out, g("fade", t_in, inner))


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, weight=600, code=False):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cl}"' if cl else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{fill}">{esc(s)}</text>'


def code_txt(x, y, s, fs=16, fill=LW, anchor="middle", cls="", d=None):
    return txt(x, y, s, fs, fill, anchor, cls, d, code=True)


def caption(s, d, y=286, color=LIME, fs=14):
    return txt(180, y, s, fs, color, cls="fade", d=d)


def swap(x, y, items, fs=18, anchor="middle"):
    """items: (text, time, colour). Each shows from its time until the next one."""
    parts = []
    for k, (v, t, col) in enumerate(items):
        el = code_txt(x, y, v, fs, col, anchor, "fade", t)
        if k < len(items) - 1:
            assert items[k + 1][1] > t + 0.1, (v, t, items[k + 1])
            el = g("out", items[k + 1][1] - 0.1, el)
        parts.append(el)
    return "".join(parts)


def rect(x, y, w, h, fill=P, stroke=None, rx=10, dash=False, sw=2.5):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="6 5"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def arrow(x1, y1, x2, y2, t, color=LW, w=3):
    """A straight line that draws itself, then gets its head."""
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - 10 * math.cos(a), y2 - 10 * math.sin(a)
    px, py = 6 * math.sin(a), -6 * math.cos(a)
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            + f'<path class="fade" style="--d:{t + 0.45:.2f}s" d="M{x2:g} {y2:g} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


KWS = {"func", "return", "var", "type", "struct", "interface", "for", "range", "if", "map"}


def colour_line(s):
    parts = []
    for tok in re.findall(r'"[^"]*"|//.*|[A-Za-z_]\w*|\s+|.', s):
        col = MUT if tok.startswith(('"', "//")) else LIME if tok in KWS else LW
        if parts and (tok.isspace() or col == parts[-1][1]):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, col))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


def code_window(lines, y0=6, lh=19, fs=13, hls=(), d0=0.2, bad=()):
    """lines: source lines with tab indents. hls: (line indexes, time in, time out or None)."""
    h = len(lines) * lh + 34
    out = [rect(8, y0, 344, h, P, MID, 12, sw=2),
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    top = y0 + 42
    for idxs, t_in, t_out in hls:
        a, b = min(idxs), max(idxs)
        r = rect(14, top + a * lh - 14, 332, (b - a + 1) * lh - 1, MID, rx=4)
        out.append(gone(t_in, t_out, r) if t_out is not None else g("fade", t_in, r))
    for i, line in enumerate(lines):
        ind = len(line) - len(line.lstrip("\t"))
        s = line.strip()
        assert 22 + 16 * ind + 0.6 * fs * len(s) <= 346, line
        spans = f'<tspan fill="{CORAL}">{esc(s)}</tspan>' if i in bad else colour_line(s)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.06 * i:.2f}s" x="{22 + 16 * ind}" y="{top + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "".join(out)


def chain(items):
    """items: (line indexes, time). Each highlight leaves when the next arrives."""
    for a, b in zip(items, items[1:]):
        assert b[1] > a[1] + 0.1, (a, b)
    return [(idx, t, items[k + 1][1] - 0.05 if k + 1 < len(items) else None) for k, (idx, t) in enumerate(items)]



def err(name):
    return read("fail", name, "err.txt").strip()


def wrap(s, *cuts):
    """Split a compiler message before each of the given words, keeping every character."""
    parts = []
    for c in cuts:
        i = s.index(c)
        parts.append(s[:i].rstrip())
        s = s[i:]
    return parts + [s]


def pill(x, y, w, h, label, fill=LW, ink=G, fs=13, stroke=None):
    return rect(x, y, w, h, fill, stroke, 8) + code_txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink)


def lines_panel(x, y, w, lines, color=CORAL, fs=13, lh=17, h=None):
    h = h or len(lines) * lh + 14
    assert max(len(m) for m in lines) * 0.6 * fs <= w - 8, lines
    return rect(x, y, w, h, P, color) + "".join(code_txt(x + w / 2, y + 18 + lh * i, m, fs, color) for i, m in enumerate(lines))


def tick(x, y, color=LIME, fs=20):
    return txt(x, y, "\u2713", fs, color)


def cross(x, y, color=CORAL, fs=20):
    return txt(x, y, "\u2717", fs, color)


def window(lines, y0, lh=19, d0=0.2, hls=(), fs=13):
    """A code window that appears as a whole at d0 (for windows that arrive later)."""
    return g("fade", max(d0 - 0.1, 0), code_window(lines, y0=y0, lh=lh, fs=fs, d0=d0, hls=hls))


def mark(lines, i, sub, t, y0, lh, fs=13, t_out=None, color=LIME, chars=None):
    """A box around the piece `sub` of code line i, in a window at y0."""
    line = lines[i]
    ind = len(line) - len(line.lstrip("\t"))
    col = line.strip().index(sub)
    x = 22 + 16 * ind + 0.6 * fs * col
    r = rect(x - 1.5, y0 + 42 + i * lh - 14, 0.6 * fs * (chars or len(sub)) + 2, 19, "none", color, 4, sw=1.5)
    return gone(t, t_out, r) if t_out is not None else g("pop", t, r)


figs = {}

# ---------- 1. Cover: one body, many types ----------
figs["Cover"] = "\n".join([
    g("drop", 0.3, g("fade", 0.3, pill(12, 16, 104, 36, "[]int", LW, G, 15))),
    g("drop", 0.55, g("fade", 0.55, pill(128, 16, 104, 36, "[]float64", LW, G, 15))),
    g("drop", 0.8, g("fade", 0.8, pill(244, 16, 104, 36, "[]string", LW, G, 15))),
    arrow(64, 58, 118, 98, 1.0, MUT), arrow(180, 58, 180, 98, 1.1, MUT), arrow(296, 58, 242, 98, 1.2, MUT),
    g("up", 1.3, rect(56, 102, 248, 74, P, LIME, 14) + code_txt(180, 134, "Largest[T]", 22, LIME)
      + txt(180, 160, "one body", 14, LW)),
    arrow(118, 180, 64, 218, 1.9, LIME), arrow(180, 180, 180, 218, 2.0, LIME), arrow(242, 180, 296, 218, 2.1, LIME),
    g("pop", 2.4, pill(12, 222, 104, 36, "9", LIME, G, 18)),
    g("pop", 2.55, pill(128, 222, 104, 36, "2.5", LIME, G, 18)),
    g("pop", 2.7, pill(244, 222, 104, 36, '"kiwi"', LIME, G, 16)),
    caption("One function, many types.", 3.0, y=290),
])

# ---------- 2. Two copies, one difference ----------
c = 2
mi = snip("copies", "ints")
assert len(mi) == 9 and mi[0] == "func maxInt(s []int) int {" and output("copies") == ["9", "2.5"]
full = read("run", "copies", "main.go")
mf = full[full.index("func maxFloat"):full.index("func main")].strip().split("\n")
assert mf[0] == "func maxFloat(s []float64) float64 {" and mf[1:] == mi[1:]
t_big, t_need, t_copy, t_type, t_same, t_ten, t_far = (T(c, "finds the biggest"), T(c, "Now we need"), T(c, "So we copy"),
                                                       T(c, "change only the"), T(c, "Every other line"), T(c, "Part ten"), T(c, "Let us go"))
spans = f'<tspan fill="{LIME}">func</tspan> maxFloat(s []float64) float64 &#123;'
figs["TwoCopies"] = "\n".join([
    code_window(mi, y0=2, lh=19, hls=chain([((1, 7), t_big), ((0,), t_copy), ((1, 7), t_same)])),
    g("fade", t_type, rect(14, 30, 332, 19, MID, rx=4) + f'<text x="22" y="44" class="code" font-size="13" fill="{LW}">{spans}</text>'),
    mark([mf[0]], 0, "[]float64", t_type + 0.3, 2, 19, color=CORAL),
    mark([mf[0]], 0, "float64 {", t_type + 0.6, 2, 19, color=CORAL, chars=7),
    g("pop", t_same + 0.4, txt(336, 120, "same", 14, LIME, "end")),
    g("up", t_need, pill(36, 214, 120, 32, "maxInt", LW, G, 14)),
    g("up", t_copy + 0.3, pill(204, 214, 120, 32, "maxFloat", LW, G, 14)),
    arrow(96, 248, 140, 262, t_ten, LIME), arrow(264, 248, 220, 262, t_ten, LIME),
    g("pop", t_ten + 0.6, pill(100, 264, 160, 32, "one for all T", LIME, G, 14)),
])

# ---------- 5. A type parameter is a blank ----------
c = 5
fn = snip("first", "func")
calls = snip("first", "calls")
assert len(fn) == 3 and calls == ["a := First([]int{7, 8})", 'b := First([]string{"go", "up"})'] and output("first") == ["7 go", "int string"]
t_sq, t_called, t_blank, t_each, t_int, t_isint, t_words, t_isstr, t_ret = (
    T(c, "Square brackets"), T(c, "called T"), T(c, "Think of a"), T(c, "Each call writes"), T(c, "Pass whole numbers"),
    T(c, "T is int"), T(c, "Pass words"), T(c, "T is string"), T(c, "This function returns"))
figs["BlankSlot"] = "\n".join([
    code_window(fn, y0=2, lh=22, fs=15, hls=chain([((0,), t_sq), ((1,), t_ret)])),
    mark(fn, 0, "[T any]", t_sq + 0.2, 2, 22, 15, t_each),
    g("fade", t_blank, txt(60, 165, "T =", 22, LIME, "end") + rect(72, 134, 150, 48, "none", LIME, 10, dash=True)),
    g("fade", t_blank + 0.3, g("out", t_int + 0.4, code_txt(147, 166, "?", 24, MUT))),
    g("out", t_words + 0.2, g("fade", t_int + 0.5, g("move", t_int + 0.5, pill(80, 140, 134, 36, "int", LW, G, 19), ";--dy:40px"))),
    g("fade", t_words + 0.5, g("move", t_words + 0.5, pill(80, 140, 134, 36, "string", LW, G, 19), ";--dy:40px")),
    swap(180, 122, [("First([]int{7, 8})", t_int, LW), ('First([]string{"go", "up"})', t_words, LW)], 15),
    g("fade", t_int, txt(285, 147, "returns a", 12, MUT)),
    g("out", t_words, g("pop", t_isint + 0.5, pill(250, 154, 70, 34, "7", LIME, G, 18))),
    g("pop", t_isstr + 0.5, pill(250, 154, 70, 34, '"go"', LIME, G, 17)),
    g("up", t_each, rect(8, 204, 344, 80, P, MID, 10)
      + txt(180, 224, "each call fills the blank", 13, MUT)),
    g("pop", t_isint, code_txt(92, 260, "T = int", 16, LW)),
    g("pop", t_isstr, code_txt(266, 260, "T = string", 16, LW)),
])

# ---------- 6. Type inference ----------
c = 6
calls = snip("infer", "calls")
zero = snip("infer", "zero")
assert calls == ["a := First(nums)", "b := First[int](nums)", "c := Zero[int]()"] and len(zero) == 4 and output("infer") == ["7 7 0"]
msg = err("infer")
assert msg == "in call to Zero, cannot infer T" and snip("infer", "", "fail") == ["c := Zero()"]
t_reads, t_called, t_write, t_some, t_only, t_must, t_fail = (
    T(c, "Go reads the"), T(c, "This is called"), T(c, "You may still"), T(c, "But some functions"), T(c, "This one only"),
    T(c, "Then you must"), T(c, "or the build"))
figs["TypeInference"] = "\n".join([
    code_window(calls, y0=2, lh=20, fs=14, hls=chain([((0,), t_reads), ((1,), t_write), ((2,), t_must)])),
    g("pop", t_reads + 0.5, pill(216, 28, 122, 22, "nums: []int", P, LIME, 13, LIME)),
    g("pop", t_called, txt(277, 67, "T is inferred", 13, LIME)),
    window(zero, y0=108, lh=18, d0=t_some, hls=chain([((0,), t_only)])),
    mark(zero, 0, "() T", t_only + 0.3, 108, 18, color=CORAL),
    g("fade", t_only + 0.5, txt(336, 190, "no argument", 13, CORAL, "end")),
    g("up", t_fail, lines_panel(8, 222, 344, ["c := Zero()", msg], h=46)),
    caption("Nothing to read? Name the type.", t_fail + 0.8, y=291),
])

# ---------- 3. The puzzle: the generic version that fails ----------
c = 3
big = snip("anymax", "", "fail")
assert len(big) == 9 and big[0] == "func Largest[T any](s []T) T {" and big[3].strip() == "if v > m {"
t_same, t_place, t_any, t_reads, t_build, t_why = (T(c, "Here is the"), T(c, "with T in"), T(c, "We let T"),
                                                    T(c, "It reads well"), T(c, "But it does"), T(c, "Why"))
figs["BiggestAny"] = "\n".join([
    code_window(big, y0=2, lh=20, fs=14, hls=chain([((0,), t_place), ((2, 3, 4), t_reads), ((3,), t_build)])),
    mark(big, 0, "[T any]", t_any, 2, 20, 14),
    g("pop", t_build + 0.3, g("shake", t_build + 0.3, pill(58, 234, 188, 36, "does not build", CORAL, INK, 15))),
    g("pop", t_why, code_txt(284, 266, "?", 40, CORAL)),
])

# ---------- 7. The constraint as a gate ----------
c = 7
head_any = big[0]
good = snip("largest", "func")
assert good[0] == "func Largest[T cmp.Ordered](s []T) T {" and good[1:] == big[1:]
msg = err("anymax")
assert msg == "invalid operation: v > m (type parameter T cannot use operator >)"
em = msg[msg.index("(") + 1:-1]
t_word, t_which, t_inside, t_any, t_out, t_use, t_allows, t_builds = (
    T(c, "The word after"), T(c, "It says which"), T(c, "Inside you may"), T(c, "Any includes"), T(c, "so greater than"),
    T(c, "Use the Ordered"), T(c, "It allows numbers"), T(c, "Now it builds"))
rows = []
for i, name in enumerate(["int", "float64", "string", "[]int", "bool"]):
    y = 66 + i * 35
    ok = i < 3
    moved = g("move", t_any + 0.12 * i, pill(180, y, 100, 28, name, LW, G, 14), ";--dx:-172px")
    if ok:
        rows.append(g("fade", t_which + 0.1 * i, moved))
        rows.append(g("pop", t_allows + 0.15 * i, tick(306, y + 21, LIME, 22)))
    else:
        rows.append(g("out", t_allows, g("fade", t_which + 0.1 * i, moved)))
        rows.append(g("fade", t_allows + 0.3, g("shake", t_allows + 0.5, pill(8, y, 100, 28, name, CORAL, INK, 14))))
        rows.append(g("pop", t_allows + 0.5, cross(128, y + 21, CORAL, 22)))
figs["ConstraintGate"] = "\n".join([
    rect(8, 4, 344, 44, P, MID, 10, sw=2),
    g("out", t_use, g("fade", 0.2, f'<text x="22" y="31" class="code" font-size="13" fill="{LW}">{colour_line(head_any)}</text>'
                      + mark([head_any], 0, "any", t_word, -11, 19, 13))),
    g("fade", t_use + 0.1, f'<text x="22" y="31" class="code" font-size="13" fill="{LW}">{colour_line(good[0])}</text>'),
    mark([good[0]], 0, "cmp.Ordered", t_use + 0.4, -11, 19, 13),
    f'<path class="fade" style="--d:{t_which:.2f}s" d="M146 60 V236" stroke="{LIME}" stroke-width="4" stroke-dasharray="10 8" fill="none"/>',
    "".join(rows),
    gone(t_out, t_use, lines_panel(8, 248, 344, [em])),
    gone(t_inside, t_out, txt(180, 268, "only what every allowed type can do", 14, LW)),
    g("pop", t_builds, pill(90, 250, 180, 34, "builds \u2713", LIME, G, 15)),
])

# ---------- 8. Walk the biggest ----------
c = 8
calls = snip("largest", "calls")
assert calls == ["fmt.Println(Largest([]int{3, 9, 4}))", 'fmt.Println(Largest([]string{"fig", "kiwi"}))'] and output("largest") == ["9", "kiwi"]
t_call, t_start, t_nine, t_takes, t_four, t_stays, t_returns, t_two, t_pick, t_sorts = (
    T(c, "Call it with three"), T(c, "The best so"), T(c, "Nine is bigger"), T(c, "takes over"), T(c, "Four is not"),
    T(c, "nine stays"), T(c, "The function returns"), T(c, "Call it with two"), T(c, "pick kiwi"), T(c, "which sorts"))


def cell(x, y, v, w=56, fill=LW, ink=G):
    return pill(x, y, w, 34, v, fill, ink, 16)


def mbox(v, t_in, t_out=None):
    el = g("pop", t_in, code_txt(306, 236, v, 20, LIME))
    return g("out", t_out, el) if t_out is not None else el


def ring(x, t_in, t_out):
    return gone(t_in, t_out, rect(x - 3, 207, 62, 40, "none", LIME, 10, sw=3.5))


figs["BiggestWalk"] = "\n".join([
    code_window(good, y0=2, lh=18, hls=chain([((0,), t_call), ((1,), t_start), ((2, 3), t_nine), ((4,), t_takes),
                                              ((2, 3), t_four), ((7,), t_returns), ((0,), t_two), ((2, 3, 4), t_pick)])),
    gone(t_call, t_two, "".join(cell(12 + i * 66, 210, v) for i, v in enumerate(["3", "9", "4"]))),
    g("fade", t_two + 0.6, cell(12, 210, '"fig"', 76) + cell(98, 210, '"kiwi"', 76)),
    ring(12, t_start, t_nine), ring(78, t_nine, t_four), ring(144, t_four, t_returns),
    g("fade", t_start, rect(262, 206, 88, 44, P, LIME, 10) + txt(250, 234, "m", 15, MUT, "end", code=True)),
    mbox("3", t_start + 0.4, t_takes),
    mbox("9", t_takes + 0.2, t_two),
    mbox('"fig"', t_two + 0.8, t_pick),
    mbox('"kiwi"', t_pick + 0.2),
    gone(t_stays, t_returns, txt(176, 274, "4 > 9 is false", 14, MUT, code=True)),
    gone(t_returns + 0.55, t_two, pill(98, 260, 164, 32, "returns " + output("largest")[0], LIME, G, 15)),
    g("pop", t_pick + 0.6, pill(98, 260, 164, 32, "returns " + output("largest")[1], LIME, G, 15)),
    g("fade", t_sorts, txt(306, 281, "f before k", 12, MUT)),
])

# ---------- 9. comparable ----------
c = 9
has = snip("has", "func")
msg = err("has")
assert len(has) == 8 and output("has") == ["true", "true"] and msg == "[]int does not satisfy comparable"
assert snip("has", "", "fail") == ["Has(rows, []int{2})"]
t_some, t_cons, t_eq, t_str, t_struct, t_slice, t_away = (
    T(c, "Sometimes you only"), T(c, "The comparable constraint"), T(c, "types that work"), T(c, "Strings do"),
    T(c, "So does a"), T(c, "A slice does"), T(c, "turned away"))


def gate_row(y, name, t, good_=True):
    col = LIME if good_ else CORAL
    body = rect(8, y, 192, 30, P, col, 8, sw=2) + code_txt(104, y + 20, name, 13, LW)
    return g("up", t, body) + g("pop", t + 0.4, (tick if good_ else cross)(224, y + 22, col, 22))


figs["ComparableMatch"] = "\n".join([
    code_window(has, y0=2, lh=18, hls=chain([((1, 2, 3), t_some), ((0,), t_cons), ((3,), t_eq)])),
    mark(has, 0, "comparable", t_cons + 0.3, 2, 18),
    g("fade", t_eq, txt(300, 204, "needs ==", 14, LIME, code=True)),
    gate_row(188, "string", t_str),
    gate_row(224, "Point (two ints)", t_struct),
    gate_row(260, "[]int", t_slice, False),
    g("pop", t_away, lines_panel(242, 232, 110, [" ".join(msg.split()[1:3]), *msg.split()[3:]], h=58)),
])

# ---------- 10. Union ----------
c = 10
num = snip("number", "num")
cel = snip("celsius", "", "fail") + snip("celsius", "call", "fail")
msg = err("celsius")
assert len(num) == 3 and num[1] == "\tint | float64" and cel == ["type Celsius float64", "temps := []Celsius{1.5, 2}", "fmt.Println(Sum(temps))"]
assert msg == "Celsius does not satisfy Number (possibly missing ~ for float64 in Number)" and output("number") == ["6", "3.5"]
t_give, t_bar, t_means, t_own, t_built, t_away = (T(c, "You can give"), T(c, "The bar between"), T(c, "Number means"),
                                                  T(c, "Now make your"), T(c, "built on a"), T(c, "It is turned"))
em = wrap(msg, "(possibly")
figs["UnionBar"] = "\n".join([
    code_window(num, y0=2, lh=19, fs=14, hls=chain([((0,), t_give), ((1,), t_bar)])),
    g("pop", t_means, pill(72, 100, 84, 30, "int", LIME, G, 15)),
    g("pop", t_bar + 0.5, txt(180, 121, "or", 16, LW)),
    g("pop", t_means + 0.6, pill(204, 100, 84, 30, "float64", LIME, G, 15)),
    window(cel, y0=138, lh=19, d0=t_own, hls=chain([((0,), t_built), ((2,), t_away)])),
    g("up", t_away + 0.3, lines_panel(8, 236, 344, em, h=50)),
])

# ---------- 11. Tilde ----------
c = 11
tnum = snip("tilde", "num")
tcall = snip("tilde", "call")
assert tnum[1] == "\t~int | ~float64" and tcall[0] == "got := Sum(temps)" and len(tcall) == 2 and output("tilde") == ["3.5 main.Celsius"]
t_put, t_means, t_built, t_fits, t_back, t_plain, t_ord = (
    T(c, "Put a tilde"), T(c, "It means that"), T(c, "any type built"), T(c, "Now the temperature"), T(c, "The sum comes"),
    T(c, "not a plain"), T(c, "The Ordered constraint"))
figs["TildeDoor"] = "\n".join([
    code_window(tnum, y0=2, lh=19, fs=14, hls=chain([((1,), t_put)])),
    mark(tnum, 1, "~int", t_put + 0.3, 2, 19, 14),
    mark(tnum, 1, "~float64", t_put + 0.5, 2, 19, 14),
    g("fade", t_means, txt(336, 61, "built on it", 13, LIME, "end")),
    f'<path class="fade" style="--d:{t_means:.2f}s" d="M180 98 V140" stroke="{LIME}" stroke-width="4" stroke-dasharray="8 6" fill="none"/>',
    g("fade", t_built, g("move", t_fits, pill(214, 104, 108, 30, "Celsius", LW, G, 14), ";--dx:-182px")),
    g("pop", t_fits + 0.7, tick(340, 127, LIME, 22)),
    window(tcall, y0=146, lh=19, d0=t_back - 0.2, hls=chain([((0,), t_back), ((1,), t_plain)])),
    g("pop", t_back + 0.6, pill(80, 224, 200, 32, output("tilde")[0], LIME, G, 15)),
    g("up", t_ord, lines_panel(8, 262, 344, ["cmp.Ordered: ~int | ... | ~string"], LIME, h=30)),
])

# ---------- 12. Stack ----------
c = 12
st = snip("stack", "type")
use = snip("stack", "use")
assert len(st) == 6 and use[:3] == ["var s Stack[int]", "s.Push(1)", "s.Push(2)"] and output("stack") == ["2 true", "1 true", "0 false"]
msg = err("stack")
assert msg == 'cannot use "two" (untyped string constant) as int value in argument to s.Push'
em = wrap(msg, "as int")
t_pile, t_add, t_make, t_name, t_one, t_two, t_pop, t_then, t_empty, t_false, t_refuse = (
    T(c, "A stack is"), T(c, "You add on"), T(c, "Make it generic"), T(c, "Name the type"), T(c, "Push one"), T(c, "then two"),
    T(c, "Pop gives two"), T(c, "then one", 0), T(c, "When it is"), T(c, "pop says false"), T(c, "A stack of"))


def item(v, y, t_in, t_out):
    return g("out", t_out, g("fade", t_in, g("move", t_in, pill(32, y, 80, 30, v, LIME, G, 16), ";--dy:-40px")))


figs["StackWalk"] = "\n".join([
    code_window(st, y0=2, lh=18, hls=chain([((0, 1, 2), t_make), ((3, 4, 5), t_one)])),
    g("fade", t_name, code_txt(72, 156, "Stack[int]", 14, LIME)),
    g("fade", t_pile, f'<path d="M22 162 V236 H122 V162" fill="none" stroke="{LW}" stroke-width="3" stroke-linecap="round"/>'),
    item("1", 202, t_one, T(c, "then one") + 0.5),
    item("2", 168, t_two, T(c, "gives two") + 0.6),
    g("fade", t_pop, rect(146, 146, 206, 92, P, MID, 10) + txt(340, 162, "Pop gives", 12, MUT, "end")),
    g("pop", T(c, "gives two") + 0.6, code_txt(162, 180, output("stack")[0], 15, LIME, "start")),
    g("pop", T(c, "then one") + 0.5, code_txt(162, 204, output("stack")[1], 15, LIME, "start")),
    g("pop", t_false, code_txt(162, 228, output("stack")[2], 15, CORAL, "start")),
    gone(t_empty, t_refuse, txt(72, 210, "empty", 13, MUT)),
    g("up", t_refuse, lines_panel(8, 244, 344, em, h=48)),
    g("pop", t_refuse + 0.2, code_txt(72, 200, '"two"', 16, CORAL)),
    g("pop", t_refuse + 0.7, cross(72, 228, CORAL, 24)),
])

# ---------- 13. Generic method ----------
c = 13
meth = snip("method", "method")
mcall = snip("method", "call")
assert len(meth) == 8 and meth[0] == "func (l List[T]) Map[U any](" and mcall[1] == "words := nums.Map(strconv.Itoa)"
assert output("method") == ['["1" "2" "3"]']
t_since, t_decl, t_here, t_each, t_holds, t_pass, t_text, t_out = (
    T(c, "Since Go"), T(c, "a method may"), T(c, "Here a list"), T(c, "changes each item"), T(c, "The list holds"),
    T(c, "The function you"), T(c, "Pass one that"), T(c, "out come strings"))
items = []
for i, v in enumerate(["1", "2", "3"]):
    x = 62 + i * 84
    items.append(g("pop", t_holds + 0.15 * i, pill(x, 206, 56, 30, v, LW, G, 16)))
    items.append(arrow(x + 28, 238, x + 28, 260, t_text + 0.2 * i, LIME))
    items.append(g("pop", t_out + 0.2 * i, pill(x, 263, 56, 30, '"' + v + '"', LIME, G, 15)))
figs["MethodBlank"] = "\n".join([
    code_window(meth, y0=2, lh=17, hls=chain([((0,), t_decl), ((3, 4, 5), t_each), ((0, 1, 2), t_pass)])),
    mark(meth, 0, "[U any]", t_decl + 0.3, 2, 17, color=LIME),
    g("fade", t_here, code_txt(180, 195, "nums.Map(strconv.Itoa)", 14, LW)),
    g("fade", t_holds, txt(30, 226, "int", 13, MUT, code=True)),
    g("fade", t_out, txt(30, 283, "string", 13, LIME, code=True)),
    *items,
    g("pop", t_pass + 0.4, txt(322, 255, "U = string", 13, LIME, code=True)),
])

# ---------- 14. A generic method does not fit an interface ----------
c = 14
iface = snip("method", "iface", "fail") + snip("method", "use", "fail")
assert len(iface) == 4 and iface[0] == "type Mapper interface {" and iface[3] == "var m Mapper = List[int]{}"
assert err("method").split("\n")[0] == "List[int] does not implement Mapper (wrong type for method Map)"
pm = err("ifaceparam")
assert pm == "interface method must have no type parameters"
t_asks, t_could, t_count, t_never, t_and = (T(c, "This interface asks"), T(c, "The generic method"), T(c, "It still does"),
                                            T(c, "Go never matches"), T(c, "And an interface"))
full = err("method").split("\n")
assert len(full) == 3 and full[1].strip().startswith("have ") and full[2].strip().startswith("want ")
have, want = full[1].strip()[5:], full[2].strip()[5:]
assert want == iface[1].strip()
figs["MethodNoFit"] = "\n".join([
    code_window(iface, y0=2, lh=19, hls=chain([((1,), t_asks), ((3,), t_count)])),
    g("up", t_asks + 0.4, rect(8, 118, 344, 32, P, LIME, 8, sw=2) + txt(20, 139, "asks", 13, MUT, "start") + code_txt(212, 139, want, 13, LIME)),
    g("up", t_could, rect(8, 158, 344, 32, P, LW, 8, sw=2) + txt(20, 179, "has", 13, MUT, "start") + code_txt(212, 179, have, 13, LW)),
    g("up", t_count + 0.3, lines_panel(8, 198, 344, wrap(err("method").split("\n")[0], "(wrong"), h=46)),
    g("up", t_and, rect(8, 250, 344, 46, P, CORAL) + txt(180, 268, "Map[U any] written in an interface:", 13, MUT)
      + code_txt(180, 288, pm[pm.index("must"):], 13, CORAL)),
])

# ---------- 15. The standard library ----------
c = 15
nums = snip("stdlib", "nums")
keys = snip("stdlib", "keys")
assert len(nums) == 4 and len(keys) == 3 and output("stdlib") == ["[1 2 3] 3", "true", "[al bo]"]
t_many, t_slices, t_sorts, t_big, t_looks, t_maps, t_order, t_sorted = (
    T(c, "Many generic helpers"), T(c, "The slices package"), T(c, "sorts finds"), T(c, "finds the biggest"),
    T(c, "and looks for"), T(c, "The maps package"), T(c, "Their order is"), T(c, "so collect them"))
sortcells = []
for v, start, end in [("1", 1, 0), ("2", 2, 1), ("3", 0, 2)]:
    sortcells.append(g("move", t_sorts, pill(12 + end * 50, 124, 42, 28, v, LW, G, 15), f";--dx:{(start - end) * 50}px"))
figs["ReadyMade"] = "\n".join([
    code_window(nums, y0=2, lh=19, hls=chain([((1,), t_sorts), ((2,), t_big), ((3,), t_looks)])),
    g("fade", t_slices, "".join(sortcells)),
    g("pop", t_big + 0.3, pill(174, 124, 76, 28, "max 3", P, LIME, 14, LIME)),
    g("pop", t_looks + 0.3, pill(260, 124, 88, 28, "has 2 \u2713", P, LIME, 14, LIME)),
    window(keys, y0=160, lh=19, d0=t_maps - 0.2, hls=chain([((0,), t_maps), ((1,), t_sorted)])),
    g("pop", t_order, pill(8, 262, 66, 30, "bo: 30", P, LW, 13, MID) + pill(80, 262, 66, 30, "al: 25", P, LW, 13, MID)),
    arrow(154, 277, 190, 277, t_sorted, LIME),
    g("pop", t_sorted + 0.6, pill(198, 260, 120, 34, output("stdlib")[2], LIME, G, 16)),
])

# ---------- 16. When an interface is better ----------
c = 16
total = snip("shapes", "total")
assert len(total) == 6 and output("shapes") == ["10"] and snip("shapes", "call")[0] == "all := []Shape{Square{2}, Rect{2, 3}}"
both = snip("onetype", "func", "fail")
assert both[0] == "func Both[T Shape](a, b T) int {" and snip("onetype", "call", "fail") == ["fmt.Println(Both(Square{2}, Rect{2, 3}))"]
msg = err("onetype")
assert msg == "in call to Both, type Rect of Rect{\u2026} does not match inferred type Square for T"
t_sq, t_call, t_take, t_list, t_one, t_rej, t_keep = (
    T(c, "Squares and rectangles"), T(c, "You only call"), T(c, "so take an"), T(c, "A list of"), T(c, "A type parameter"),
    T(c, "so this version"), T(c, "Keep generics for"))
em = ["type Rect of Rect{\u2026} does not match", "inferred type Square for T"]
assert " ".join(em) in msg
figs["InterfaceWins"] = "\n".join([
    code_window(total, y0=2, lh=18, hls=chain([((2,), t_call), ((0,), t_take)])),
    g("up", t_sq, pill(16, 158, 96, 34, "Square{2}", LW, G, 13)),
    g("up", t_sq + 0.5, pill(124, 158, 96, 34, "Rect{2,3}", LW, G, 13)),
    g("pop", t_call + 0.3, txt(64, 208, "4", 15, LIME, code=True) + txt(172, 208, "6", 15, LIME, code=True)),
    g("fade", t_list, rect(8, 150, 220, 66, "none", LIME, 12, dash=True, sw=2) ),
    g("fade", t_list + 0.2, txt(290, 171, "[]Shape", 14, LIME, code=True)),
    g("pop", t_list + 0.7, code_txt(290, 198, "total " + output("shapes")[0], 16, LW)),
    g("up", t_one, rect(8, 222, 344, 30, P, MID, 8, sw=2) + code_txt(180, 242, "Both[T Shape](a, b T)", 14, LW)),
    g("up", t_rej, lines_panel(8, 256, 344, em, h=42)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
