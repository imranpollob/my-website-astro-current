"""Generate the go-type-switch short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/go-type-switch/figures.py src/components/shorts/figures/go-type-switch [draft.yaml]

Code on the cards is sliced from the checked programs (the lines between `// show` and `// end`),
and outputs and errors are read from their out.txt, err.txt and stderr.txt. Animation timings come from
the narration's word timings (public/shorts/go-type-switch/audio/manifest.json). Before the first
narration, pass a draft YAML to get rough placeholder timings.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "go-type-switch"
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


KWS = {"func", "return", "var", "type", "struct", "interface", "switch", "case", "default", "for", "range", "nil"}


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



def stderr(name):
    return read("run", name, "stderr.txt").strip()


def err(name):
    return read("fail", name, "err.txt").strip()


def snipf(name, tag):
    return snip(name, tag, "fail")


def wrap(s, *cuts):
    """Split a compiler or runtime message before each of the given words, keeping every character."""
    parts = []
    for c in cuts:
        i = s.index(c)
        parts.append(s[:i].rstrip())
        s = s[i:]
    return parts + [s]


def panel(x, y, w, h, fill=P, stroke=None, rx=10, dash=False, sw=2.5):
    return rect(x, y, w, h, fill, stroke, rx, dash, sw)


def pill(x, y, w, h, label, fill=LW, ink=G, fs=13, stroke=None):
    return rect(x, y, w, h, fill, stroke, 8) + code_txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink)


def box(x, y, w, h, name, stroke=LIME, fill=P):
    """A struct value: a box with its type name in the top left corner."""
    return rect(x, y, w, h, fill, stroke, 12) + code_txt(x + 10, y + 18, name, 13, stroke, "start")


def tick(x, y, color=LIME, fs=20):
    return txt(x, y, "\u2713", fs, color)


def cross(x, y, color=CORAL, fs=20):
    return txt(x, y, "\u2717", fs, color)


def window(lines, y0, lh=19, d0=0.2, hls=(), bad=()):
    """A code window that appears as a whole at d0 (for windows that arrive later)."""
    return g("fade", max(d0 - 0.1, 0), code_window(lines, y0=y0, lh=lh, d0=d0, hls=hls, bad=bad))


def slots(x, y, types, values, tag="v", t0=0.4, w_type=96, w_val=96, h=40):
    """An interface value as two boxes, the type and the value inside (the picture from Part 10).
    types and values: lists of (text, time); each shows until the next one."""
    out = [code_txt(x - 8, y + h / 2 + 5, tag, 15, MUT, "end"),
           rect(x, y, w_type, h, LW, rx=8), rect(x + w_type + 6, y, w_val, h, MID, LW, 8, sw=2),
           txt(x + w_type / 2, y - 7, "type", 12, MUT), txt(x + w_type + 6 + w_val / 2, y - 7, "value", 12, MUT),
           swap(x + w_type / 2, y + h / 2 + 5, [(v, t, G) for v, t in types], 15),
           swap(x + w_type + 6 + w_val / 2, y + h / 2 + 5, [(v, t, LW) for v, t in values], 15)]
    return g("fade", t0, "".join(out))


def lines_panel(x, y, w, lines, color=CORAL, fs=13, lh=17, h=None):
    h = h or len(lines) * lh + 16
    return panel(x, y, w, h, P, color) + "".join(code_txt(x + w / 2, y + 19 + lh * i, m, fs, color) for i, m in enumerate(lines))


figs = {}

# ---------- 1. Cover: many values go into one box ----------
figs["Cover"] = "\n".join([
    g("drop", 0.3, g("fade", 0.3, pill(46, 16, 72, 34, "5", LW, G, 17))),
    g("drop", 0.55, g("fade", 0.55, pill(144, 16, 72, 34, '"hi"', LW, G, 17))),
    g("drop", 0.8, g("fade", 0.8, pill(242, 16, 72, 34, "true", LW, G, 17))),
    arrow(82, 56, 128, 86, 1.0, MUT, 3), arrow(180, 56, 180, 86, 1.1, MUT, 3), arrow(278, 56, 232, 86, 1.2, MUT, 3),
    g("up", 1.2, box(60, 92, 240, 104, "any") + rect(78, 124, 98, 52, LW, rx=8) + rect(184, 124, 98, 52, MID, LW, 8, sw=2)
      + txt(127, 145, "type", 13, G) + code_txt(127, 167, "?", 18, G) + txt(233, 145, "value", 13, MUT) + code_txt(233, 167, "?", 18, LW)),
    arrow(180, 200, 180, 228, 1.9, LIME, 4),
    g("pop", 2.3, pill(80, 234, 200, 34, "switch v.(type)", LIME, G, 15)),
    caption("Ask the box what it holds.", 2.7, y=292),
])

# ---------- 2. The puzzle ----------
c = 2
hook = snip("add", "", "fail")
assert hook == ["var v any = 5", "fmt.Println(v + 1)"]
t_type, t_five, t_print, t_what = T(c, "the type any"), T(c, "the number five"), T(c, "We try to"), T(c, "What happens")
figs["ThePuzzle"] = "\n".join([
    code_window(hook, lh=24, fs=16, hls=chain([((0,), t_type), ((1,), t_print)])),
    g("up", t_type, box(70, 112, 220, 100, "v  any")),
    g("drop", t_five, g("fade", t_five, pill(146, 148, 68, 46, "5", LW, G, 24))),
    g("pop", t_print + 0.3, pill(70, 230, 112, 36, "v + 1", P, LW, 17, LW)),
    arrow(188, 248, 232, 248, t_print + 0.7, LW, 3),
    g("pop", t_what, code_txt(264, 260, "?", 34, CORAL)),
])

# ---------- 4. any holds every value ----------
c = 4
bx = snip("box")
assert len(bx) == 4 and output("box") == ["int 5", "string hi"]
t_keeps, t_any, t_every, t_only, t_prom, t_adding = (T(c, "keeps a type"), T(c, "The any type"), T(c, "every value fits"),
                                                     T(c, "But you may"), T(c, "Any promises"), T(c, "so adding"))
add_msg = err("add")
assert add_msg.startswith("invalid operation: v + 1 (mismatched types")
figs["AnyBox"] = "\n".join([
    code_window(bx, lh=19, hls=chain([((0,), t_keeps), ((2,), t_every), ((3,), t_every + 0.9)])),
    slots(52, 144, [("int", t_keeps), ("string", t_every + 0.3)], [("5", t_keeps), ('"hi"', t_every + 0.3)], t0=t_keeps),
    g("pop", t_keeps + 0.4, pill(254, 150, 98, 28, output("box")[0], P, LW, 13, MID)),
    g("pop", t_every + 1.2, pill(254, 184, 98, 28, output("box")[1], P, LW, 13, MID)),
    g("up", t_any, panel(8, 196, 236, 34, P, LIME) + txt(126, 218, "any asks for: no methods", 13, LIME)),
    g("pop", t_only, code_txt(60, 260, "v + 1", 17, LW)),
    g("pop", t_prom, g("shake", t_prom, cross(110, 261, CORAL, 24))),
    g("up", t_adding, lines_panel(132, 236, 220, wrap(add_msg[add_msg.index("(") + 1:-1], "any and"))),
])

# ---------- 5. The assertion ----------
c = 5
asr = snip("assert")
assert asr == ["var v any = 5", "n := v.(int)", "fmt.Println(n + 1)"] and output("assert") == ["6"]
t_names, t_checks, t_int, t_back, t_add, t_six = (T(c, "names the type"), T(c, "Go checks"), T(c, "If it is"),
                                                  T(c, "you get the"), T(c, "Now you can"), T(c, "prints six"))
figs["AssertOpen"] = "\n".join([
    code_window(asr, lh=22, fs=15, hls=chain([((0,), 0.6), ((1,), t_names), ((2,), t_add)])),
    slots(50, 136, [("int", 0.6)], [("5", 0.6)], t0=0.5),
    g("pop", t_names + 0.2, pill(268, 141, 84, 30, "(int)?", P, LIME, 14, LIME)),
    gone(t_checks, t_back, rect(46, 132, 104, 48, "none", LIME, 11, sw=3.5)),
    g("pop", t_int, tick(305, 195, LIME, 24)),
    arrow(200, 182, 200, 214, t_back, LIME, 4),
    g("fade", t_back + 0.2, code_txt(112, 243, "n  int", 14, LIME, "end")),
    g("fade", t_back + 0.3, g("move", t_back + 0.3, rect(152, 218, 96, 40, LIME, rx=8) + code_txt(200, 243, "5", 17, G), ";--dy:-82px")),
    g("fade", t_add, txt(96, 284, "n + 1 prints", 13, MUT)),
    g("pop", t_six, pill(164, 266, 64, 30, output("assert")[0], P, LIME, 17, LIME)),
])

# ---------- 6. A wrong guess panics ----------
c = 6
wrong = snip("wrong")
assert wrong == ["var v any = 5", "s := v.(string)", "fmt.Println(s)"]
pm = "panic: " + stderr("wrong")
pm = wrap(pm, "interface {}")
assert " ".join(pm) == "panic: interface conversion: " + " ".join(pm[1:])
t_expect, t_holds, t_conv, t_stops, t_names, t_never = (T(c, "expect a string"), T(c, "while the box"), T(c, "Go does not"),
                                                        T(c, "The program stops"), T(c, "and the message"), T(c, "The print line"))
figs["WrongGuess"] = "\n".join([
    code_window(wrong, lh=22, fs=15, hls=chain([((1,), t_expect), ((0,), t_holds), ((1,), t_conv)])),
    slots(50, 136, [("int", 0.5)], [("5", 0.5)], t0=0.4),
    g("pop", t_expect + 0.3, pill(258, 141, 94, 30, "(string)?", P, CORAL, 14, CORAL)),
    g("pop", t_conv, g("shake", t_conv + 0.2, cross(305, 196, CORAL, 26))),
    g("up", t_stops, lines_panel(8, 198, 344, pm)),
    gone(t_names, t_never, rect(46, 132, 104, 48, "none", CORAL, 11, sw=3.5)),
    g("fade", t_never, rect(18, 78, 324, 19, P, rx=4) + code_txt(22, 92, wrong[2], 15, MID, "start") + txt(342, 92, "never runs", 12, CORAL, "end")),
    caption("Wrong type, no second value: panic.", t_never + 0.6, y=288, color=CORAL),
])

# ---------- 7. Comma ok ----------
c = 7
cok = snip("commaok")
assert len(cok) == 4 and output("commaok") == ['"" false', "5 true"]
t_two, t_cannot, t_second, t_ok, t_wrong, t_empty, t_right, t_value, t_map = (
    T(c, "Put two names"), T(c, "and the assertion"), T(c, "The second value"), T(c, "called ok"), T(c, "A wrong guess"),
    T(c, "and an empty"), T(c, "A right guess"), T(c, "and the value", 0), T(c, "like looking up"))


def pair(y, a_name, a_val, ok_val, t_slots, t_a, t_b, good):
    col = LIME if good else CORAL
    return (g("fade", t_slots, code_txt(30, y + 24, a_name, 15, MUT) + rect(46, y, 120, 36, "none", MID, 8, sw=2)
              + code_txt(208, y + 24, "ok", 15, MUT) + rect(228, y, 120, 36, "none", MID, 8, sw=2))
            + g("pop", t_a, code_txt(106, y + 24, a_val, 17, LW))
            + g("pop", t_b, pill(228, y, 120, 36, ok_val, col, INK if not good else G, 15)))


figs["CommaOk"] = "\n".join([
    code_window(cok, lh=20, fs=14, hls=chain([((0, 1), t_two), ((2, 3), t_right)])),
    g("up", t_cannot, txt(180, 138, "no panic either way", 13, LIME)),
    pair(150, "s", '""', "false", t_two + 0.4, t_empty, t_wrong + 0.5, False),
    pair(196, "n", "5", "true", t_two + 0.6, t_value, t_right + 0.5, True),
    g("fade", t_second, rect(224, 146, 128, 90, "none", LIME, 12, dash=True, sw=2.5)),
    g("up", t_map, panel(8, 246, 344, 40, P, MID) + txt(180, 271, "same two-value shape as a map lookup", 13, LW)),
])

# ---------- 8. The type switch ----------
c = 8
sw = snip("switch")
assert len(sw) == 10 and sw[0] == "switch x := v.(type) {" and sw[1] == "case int:" and sw[3] == "case string:"
t_sev, t_use, t_looks, t_case, t_inside, t_add, t_meas = (
    T(c, "With several"), T(c, "use a type"), T(c, "It looks like"), T(c, "but each case"), T(c, "Inside a case"),
    T(c, "So you can"), T(c, "and measure"))
figs["TypeSwitch"] = "\n".join([
    code_window(sw, y0=2, lh=18, hls=chain([((0,), t_use), ((1,), t_case), ((3,), t_case + 0.5), ((5,), t_case + 1.0),
                                             ((1, 2), t_inside), ((1, 2), t_add), ((3, 4), t_meas)])),
    g("up", t_inside, panel(8, 228, 168, 62, P, LIME) + txt(92, 247, "in case int", 12, MUT) + code_txt(92, 274, "x is an int", 15, LIME)),
    g("up", t_meas, panel(184, 228, 168, 62, P, LW) + txt(268, 247, "in case string", 12, MUT) + code_txt(268, 274, "x is a string", 15, LW)),
])

# ---------- 9. Walk four values ----------
c = 9
calls = snip("switch", "calls")
assert calls == ["describe(5)", 'describe("hi")', "describe(nil)", "describe(2.5)"]
out = output("switch")
assert out == ["int 6", "length 2", "nothing", "other float64"]
t1, t1m, t1p, t2, t2m, t2p, t3, t3m, t4, t4m, t4p = (
    T(c, "First five"), T(c, "matches the integer"), T(c, "and prints six"), T(c, "Next the word"), T(c, "matches the string"),
    T(c, "prints its length"), T(c, "Then nil"), T(c, "matches the nil"), T(c, "Last two point"), T(c, "matches no case"),
    T(c, "so default names"))
figs["SwitchWalk"] = "\n".join([
    code_window(sw, y0=2, lh=18, hls=chain([((0,), t1), ((1, 2), t1m), ((0,), t2), ((3, 4), t2m), ((0,), t3), ((5, 6), t3m),
                                             ((0,), t4), ((7, 8), t4p)])),
    g("fade", 0.3, txt(64, 232, "v holds", 12, MUT) + rect(12, 240, 104, 46, LW, rx=10)),
    swap(64, 270, [("5", t1, G), ('"hi"', t2, G), ("nil", t3, G), ("2.5", t4, G)], fs=20),
    arrow(122, 263, 146, 263, 0.5, LIME, 4),
    g("fade", 0.3, panel(152, 220, 200, 78, P, MID) + txt(342, 234, "output", 12, MUT, "end")),
    g("pop", t1p, code_txt(162, 237, out[0], 13, LIME, "start")),
    g("pop", t2p, code_txt(162, 255, out[1], 13, LIME, "start")),
    g("pop", t3m + 0.5, code_txt(162, 273, out[2], 13, LIME, "start")),
    g("pop", t4p + 0.6, code_txt(162, 291, out[3], 13, LIME, "start")),
])

# ---------- 10. Two types in one case ----------
c = 10
multi = snip("multi", "", "fail")
assert multi == ["switch x := v.(type) {", "case int, float64:", "\tfmt.Println(x + 1)", "}"]
em = wrap(err("multi"), "(mismatched")
t_list, t_know, t_stays, t_adding, t_own = (T(c, "List two number"), T(c, "Go cannot know"), T(c, "so x stays"),
                                            T(c, "Adding one no"), T(c, "Give each type"))
figs["TwoInCase"] = "\n".join([
    code_window(multi, lh=21, fs=14, hls=chain([((1,), t_list), ((2,), t_adding)])),
    g("pop", t_know, pill(8, 140, 80, 30, "int?", P, LW, 14, MID) + pill(264, 140, 88, 30, "float64?", P, LW, 14, MID)),
    arrow(90, 155, 104, 155, t_know + 0.3, MUT, 3), arrow(262, 155, 256, 155, t_know + 0.3, MUT, 3),
    g("up", t_stays, panel(106, 137, 148, 36, P, CORAL) + code_txt(180, 160, "x is still any", 14, CORAL)),
    g("up", t_adding, lines_panel(8, 186, 344, em, h=52)),
    g("up", t_own + 0.2, pill(24, 254, 148, 34, "case int:", LIME, G, 15) + pill(188, 254, 148, 34, "case float64:", LIME, G, 15)),
])

# ---------- 11. Stringer ----------
c = 11
st = snip("stringer", "type") + snip("stringer", "print")
assert len(st) == 6 and output("stringer") == ["$5"] and output("plain") == ["{5}"]
t_know, t_method, t_before, t_does, t_print, t_seven, t_hood = (
    T(c, "know an interface"), T(c, "with one method"), T(c, "Before printing"), T(c, "If it does"), T(c, "they print what"),
    T(c, "Part seven"), T(c, "Under the hood"))
figs["StringerCheck"] = "\n".join([
    code_window(st, lh=19, hls=chain([((1, 2, 3), t_method), ((4, 5), t_before), ((2,), t_print)])),
    g("fade", t_know, txt(180, 186, "fmt.Stringer: one method, String() string", 13, LIME)),
    g("up", t_before, pill(8, 200, 62, 36, "m", LW, G, 16)),
    arrow(72, 218, 98, 218, t_before + 0.3, LW, 3),
    g("up", t_before + 0.4, panel(100, 196, 148, 44, P, LIME) + code_txt(174, 223, "has String()?", 13, LIME)),
    arrow(250, 218, 280, 218, t_does, LIME, 4),
    g("fade", t_does, txt(265, 208, "yes", 12, LIME)),
    g("pop", t_print + 0.3, pill(282, 200, 70, 36, output("stringer")[0], LIME, G, 17)),
    g("up", t_print + 1.0, txt(118, 271, "without the method:", 13, MUT) + pill(200, 252, 70, 30, output("plain")[0], P, LW, 14, MID)),
    g("fade", t_hood, txt(180, 297, "a type check, done at run time", 13, LIME)),
])

# ---------- 12. Verbs ----------
c = 12
vb = snip("verbs")
assert len(vb) == 6
vo, vs = output("verbs"), output("verbsstring")
assert vo == ["{Ana 30}", "{Name:Ana Age:30}", 'main.User{Name:"Ana", Age:30}', "main.User", '"Ana"'] and vs[:2] == ["user Ana"] * 2 and vs[2:] == vo[2:]
t_v, t_plus, t_hash, t_cap, t_q, t_method, t_not = (T(c, "The v verb"), T(c, "Plus v adds"), T(c, "Hash v writes"),
                                                    T(c, "Capital T"), T(c, "and q adds"), T(c, "A String method"),
                                                    T(c, "not hash v"))
ts = [t_v, t_plus, t_hash, t_cap, t_q]
verbs = ["%v", "%+v", "%#v", "%T", "%q"]
rows = []
for i, (verb, t) in enumerate(zip(verbs, ts)):
    y = 148 + i * 30
    rows.append(g("fade", 0.4, pill(8, y, 50, 26, verb, P, MID, 14) if False else rect(8, y, 50, 26, MID, rx=7) + code_txt(33, y + 18, verb, 14, LW)
                  + rect(64, y, 288, 26, P, MID, 7, sw=2)))
    if i < 2:
        rows.append(g("out", t_method + 0.7, g("pop", t + 0.4, code_txt(74, y + 18, vo[i], 13, LW, "start"))))
        rows.append(g("pop", t_method + 0.9, code_txt(74, y + 18, vs[i], 13, LIME, "start")))
        rows.append(g("fade", t_method + 0.9, txt(344, y + 18, "String()", 12, LIME, "end")))
    else:
        rows.append(g("pop", t + 0.4, code_txt(74, y + 18, vo[i], 13, LW, "start")))
figs["VerbViews"] = "\n".join([
    code_window(vb, y0=2, lh=18, hls=chain([((1,), t_v), ((2,), t_plus), ((3,), t_hash), ((4,), t_cap), ((5,), t_q), ((1, 2), t_method)])),
    *rows,
    gone(t_not, t_not + 2.6, rect(64, 208, 288, 26, "none", CORAL, 7, sw=3)),
])

# ---------- 13. First match wins ----------
c = 13
order = snip("order", "switch")
assert len(order) == 6 and order[1] == "case fmt.Stringer:" and order[3] == "case Money:" and output("order") == ["describes itself"]
t_name, t_match, t_top, t_first, t_never, t_build = (T(c, "A case can"), T(c, "It matches any"), T(c, "Cases are tried"),
                                                     T(c, "Put Stringer first"), T(c, "never reaches its"), T(c, "Go builds it"))
figs["CaseOrder"] = "\n".join([
    code_window(order, lh=20, fs=14, hls=chain([((1,), t_name), ((0,), t_top), ((1, 2), t_first)])),
    g("pop", 0.6, pill(10, 176, 116, 34, "Money{5}", LW, G, 15)),
    g("pop", t_match, txt(68, 230, "has String()", 12, LIME)),
    g("up", t_top, panel(178, 168, 174, 34, P, LIME) + code_txt(265, 190, "1. fmt.Stringer", 13, LIME)),
    g("up", t_top + 0.3, panel(178, 210, 174, 34, P, MID) + code_txt(265, 232, "2. Money", 13, LW)),
    arrow(130, 190, 174, 185, t_first, LIME, 4),
    g("pop", t_first + 0.6, tick(166, 172, LIME, 20)),
    g("fade", t_never, rect(178, 210, 174, 34, G, rx=10) + txt(265, 232, "never reached", 13, CORAL)),
    g("pop", t_first + 1.2, pill(10, 256, 172, 32, output("order")[0], P, LIME, 14, LIME)),
    g("pop", t_build, pill(196, 256, 156, 32, "go vet: quiet", P, CORAL, 14, CORAL)),
])

# ---------- 14. Pointer receiver ----------
c = 14
ptr_code = snip("pointer", "type") + snip("pointer", "print")
assert len(ptr_code) == 7 and ptr_code[1].startswith("func (u *User) String()") and output("pointer") == ["{Ana}", "user Ana"]
t_give, t_only, t_plain, t_find, t_raw, t_noerr, t_addr, t_runs = (
    T(c, "Give String a"), T(c, "only a pointer"), T(c, "Print a plain"), T(c, "the check finds"), T(c, "You get the"),
    T(c, "with no error"), T(c, "Print its address"), T(c, "your method runs"))
figs["PointerSkipped"] = "\n".join([
    code_window(ptr_code, lh=19, hls=chain([((1,), t_give), ((5,), t_plain), ((6,), t_addr)])),
    g("up", 0.5, box(8, 190, 104, 50, "User") + code_txt(60, 231, '"Ana"', 13, LW)),
    g("up", 0.8, box(8, 246, 104, 50, "*User", LIME) + code_txt(60, 287, "&u", 13, LW)),
    g("pop", t_only, pill(120, 256, 88, 30, "String()", LIME, G, 13)),
    g("pop", t_only + 0.5, rect(120, 200, 88, 30, "none", MUT, 8, dash=True, sw=2) + txt(164, 220, "no String", 12, MUT)),
    arrow(214, 215, 244, 215, t_plain + 0.4, LW, 3),
    g("pop", t_raw + 0.3, pill(250, 199, 102, 32, output("pointer")[0], P, CORAL, 14, CORAL)),
    g("fade", t_noerr, txt(301, 246, "no error", 12, CORAL)),
    arrow(214, 271, 244, 271, t_addr + 0.4, LIME, 4),
    g("pop", t_runs, pill(250, 255, 102, 32, output("pointer")[1], LIME, G, 14)),
])

# ---------- 15. The forgotten type ----------
c = 15
area = snip("shapes", "area")
assert len(area) == 9 and output("shapes") == ["10"]
t_fn, t_knows, t_later, t_still, t_none, t_total = (T(c, "This function finds"), T(c, "It knows squares"), T(c, "Later someone"),
                                                    T(c, "It still compiles"), T(c, "but the triangle"), T(c, "The total is"))


def shape(x, name, val, t_in, t_val, color=LW):
    return (g("up", t_in, panel(x, 196, 108, 44, P, color) + code_txt(x + 54, 223, name, 13, color))
            + g("pop", t_val, pill(x + 30, 246, 48, 28, val, color, INK if color == CORAL else G, 16)))


figs["ForgottenType"] = "\n".join([
    code_window(area, y0=2, lh=17, hls=chain([((1,), t_fn + 0.8), ((2, 3), t_knows), ((4, 5), t_knows + 0.9), ((7,), t_none)])),
    shape(8, "Square{2}", "4", t_knows, t_knows + 0.6),
    shape(126, "Rect{2,3}", "6", t_knows + 0.9, t_knows + 1.5),
    shape(244, "Triangle{4,3}", "0", t_later, t_none + 0.7, CORAL),
    g("fade", t_still, txt(62, 295, "builds fine", 13, MUT)),
    g("pop", t_total, code_txt(232, 296, "total " + output("shapes")[0] + ", not 16", 15, CORAL)),
])

# ---------- 16. A method instead ----------
c = 16
fix = snip("method", "iface") + snip("method", "total")
assert len(fix) == 7 and output("method") == ["16"]
full = err("noarea")
assert full == "Triangle does not implement Shape (missing method Area)"
em = wrap(full, "(missing")
t_put, t_each, t_gone, t_forget, t_fails, t_write, t_six = (T(c, "Put an area"), T(c, "and each shape"), T(c, "The switch is"),
                                                           T(c, "Forget the method"), T(c, "and the build"), T(c, "Write it"),
                                                           T(c, "total is sixteen"))
figs["MethodFix"] = "\n".join([
    code_window(fix, y0=2, lh=19, hls=chain([((0,), t_put), ((3,), t_each), ((1, 2, 3, 4, 5, 6), t_gone)])),
    "".join(g("up", t_put + 0.3 + 0.2 * i, panel(x, 176, 108, 52, P, LIME) + code_txt(x + 54, 196, n, 13, LW))
            for i, (x, n) in enumerate([(8, "Square"), (126, "Rect"), (244, "Triangle")])),
    g("pop", t_each, code_txt(62, 219, "Area()", 13, LIME)),
    g("pop", t_each + 0.3, code_txt(180, 219, "Area()", 13, LIME)),
    g("out", t_forget, g("pop", t_each + 0.6, code_txt(298, 219, "Area()", 13, LIME))),
    gone(t_forget + 0.2, t_write, rect(244, 176, 108, 52, "none", CORAL, 10, dash=True, sw=3.5) + txt(298, 219, "no Area", 12, CORAL)),
    gone(t_fails, t_write, lines_panel(8, 240, 344, em)),
    g("pop", t_write + 0.3, code_txt(298, 219, "Area()", 13, LIME)),
    g("pop", t_write + 0.6, pill(34, 240, 56, 28, "4", LIME, G, 16)),
    g("pop", t_write + 0.8, pill(152, 240, 56, 28, "6", LIME, G, 16)),
    g("pop", t_write + 1.0, pill(270, 240, 56, 28, "6", LIME, G, 16)),
    g("pop", t_six + 0.3, code_txt(180, 294, "total " + output("method")[0], 17, LIME)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
