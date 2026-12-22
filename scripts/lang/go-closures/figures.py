"""Generate the go-closures short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/go-closures/figures.py src/components/shorts/figures/go-closures [draft.yaml]

Code on the cards is sliced from the checked programs (the lines between `// show` and `// end`),
and outputs and errors are read from their out.txt and err.txt. Animation timings come from the
narration's word timings (public/shorts/go-closures/audio/manifest.json). Before the first
narration, pass a draft YAML to get rough placeholder timings.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "go-closures"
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


KWS = {"func", "return", "for", "range", "var", "type", "struct", "defer"}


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


def cells(x, y, vals, w=44, h=36, gap=4, fill=LW, ink=G, fs=17):
    return "".join(rect(x + i * (w + gap), y, w, h, fill, rx=7) + code_txt(x + i * (w + gap) + w / 2, y + h / 2 + 6, str(v), fs, ink)
                   for i, v in enumerate(vals))


figs = {}

# ---------- 1. Cover: a function that carries its own number ----------
assert output("counter") == ["1 2 3"]
figs["Cover"] = "\n".join([
    g("pop", 0.2, rect(30, 70, 132, 76, LW, rx=16) + code_txt(96, 116, "next()", 24, G)),
    f'<path class="draw" style="--d:.8s" pathLength="1" d="M162 108 C190 108 186 108 214 108" fill="none" stroke="{LIME}" stroke-width="4" stroke-linecap="round"/>',
    g("pop", 1.2, rect(214, 60, 116, 96, P, LIME, 16) + code_txt(272, 94, "n", 18, MUT) + code_txt(272, 137, "3", 38, LIME)),
    "".join(g("up", 1.6 + 0.25 * i, rect(76 + i * 76, 196, 56, 46, P, MID, 10) + code_txt(104 + i * 76, 227, v, 22, LW))
            for i, v in enumerate(output("counter")[0].split())),
    g("fade", 0.3, txt(180, 34, "the function keeps its number", 16, LIME)),
    caption("Three calls, one variable.", 2.4, y=278, color=MUT),
])

# ---------- 2. The puzzle ----------
c = 2
hook = snip("counter", "counter") + snip("counter", "calls")
assert len(hook) == 9
t_start, t_ret, t_call, t_what = T(c, "starts a number"), T(c, "It returns another"), T(c, "Then we call"), T(c, "What do you")
figs["MakeCounter"] = "\n".join([
    code_window(hook, hls=chain([((1,), t_start), ((2, 3, 4, 5), t_ret), ((7, 8), t_call)])),
    g("pop", t_call + 0.6, rect(40, 224, 280, 42, P, MID) + txt(58, 250, "output:", 13, MUT, anchor="start")),
    "".join(g("pop", t_what + 0.2 * i, code_txt(160 + 56 * i, 253, "?", 24, CORAL)) for i in range(3)),
    caption("What do the three calls print?", t_what + 0.7, y=290),
])

# ---------- 4. A function is a value ----------
c = 4
vals = snip("values")
assert len(vals) == 4 and output("values") == ["10", "25"]
t_live, t_hold, t_call, t_put, t_same = T(c, "a function can"), T(c, "Here the variable"), T(c, "Call it and"), T(c, "Now put the"), T(c, "The same call")
slot_y = 148


def fcard(name, body, fill):
    return rect(30, slot_y + 8, 140, 56, fill, rx=10) + code_txt(100, slot_y + 32, name, 15, G) + code_txt(100, slot_y + 52, body, 13, G)


figs["FunctionValue"] = "\n".join([
    code_window(vals, hls=chain([((0,), t_hold), ((1,), t_call), ((2,), t_put), ((3,), t_same)])),
    g("fade", t_live, code_txt(100, 140, "op", 15, LIME) + rect(22, slot_y, 156, 72, P, MUT, 12, dash=True)),
    g("out", t_put + 0.1, g("fade", t_hold + 0.3, g("move", t_hold + 0.3, fcard("double", "n * 2", LW), ";--dy:-14px"))),
    g("fade", t_put + 0.6, g("move", t_put + 0.6, fcard("square", "n * n", LIME), ";--dy:-14px")),
    arrow(180, slot_y + 36, 224, slot_y + 36, t_call),
    g("fade", t_call, code_txt(202, slot_y + 24, "5", 15, LW)),
    g("fade", t_call + 0.3, rect(232, slot_y, 110, 72, P, LIME, 12) + txt(287, slot_y + 18, "result", 12, MUT)),
    swap(287, slot_y + 56, [("10", t_call + 0.8, LIME), ("25", t_same + 0.6, LIME)], fs=30),
    caption("One variable can hold either function.", t_same + 1.2, y=262, color=LIME),
])

# ---------- 5. Anonymous function passed to apply ----------
c = 5
ap = snip("apply", "apply") + snip("apply", "call")
assert len(ap) == 8 and output("apply") == ["[10 20 30]"]
t_anon, t_call, t_run, t_one, t_two, t_three, t_pick = (T(c, "A function without"), T(c, "Here we write"), T(c, "Apply runs it"),
                                                         T(c, "One becomes ten"), T(c, "two becomes"), T(c, "and three becomes"), T(c, "You pick"))
CX = [66, 154, 242]
el = [code_window(ap, lh=19, hls=chain([((5, 6, 7), t_call), ((1, 2), t_run), ((5, 6, 7), t_pick)]))]
el.append(txt(24, 219, "nums", 13, MUT, anchor="start"))
for i, t in enumerate([t_one, t_two, t_three]):
    x = CX[i]
    el.append(g("out", t + 0.4, g("fade", 0.4, cells(x, 224, [i + 1], w=52, h=40))))
    el.append(g("pop", t + 0.55, cells(x, 224, [(i + 1) * 10], w=52, h=40, fill=LIME)))
    el.append(gone(t, t + 1.0, rect(x - 3, 221, 58, 46, "none", LIME, 9)))
el.append(caption("apply does the loop. You pick the rule.", t_pick + 0.3, y=290))
figs["AnonymousApply"] = "\n".join(el)

# ---------- 6. A closure keeps the variable ----------
c = 6
cap = snip("capture")
assert len(cap) == 6 and output("capture") == ["bye"]
t_greet, t_make, t_change, t_call, t_prints, t_key = (T(c, "Greet is a"), T(c, "We make greet"), T(c, "Then we change"),
                                                      T(c, "Call greet"), T(c, "it prints bye"), T(c, "It holds the key"))
figs["ClosureVariable"] = "\n".join([
    code_window(cap, hls=chain([((1, 2, 3), t_make), ((4,), t_change), ((5,), t_call)])),
    g("fade", t_greet, rect(16, 180, 118, 52, LW, rx=12) + code_txt(75, 212, "greet", 18, G)),
    g("fade", t_make, rect(228, 176, 116, 60, P, MID, 12) + code_txt(286, 170, "msg", 14, MUT)),
    swap(286, 213, [('"hi"', t_make + 0.2, LW), ('"bye"', t_change + 0.5, LIME)], fs=20),
    arrow(134, 206, 228, 206, t_make + 0.4, LIME, 4),
    g("fade", t_make + 0.8, txt(181, 196, "uses", 12, MUT)),
    g("pop", t_prints, rect(96, 244, 168, 26, P, rx=8) + txt(108, 262, "output:", 13, MUT, anchor="start") + code_txt(214, 262, output("capture")[0], 16, LIME)),
    caption("It holds the variable, not a copy.", t_key, y=292),
])

# ---------- 7. Walk through the counter ----------
c = 7
t_call, t_make, t_ret, t_fin, t_would, t_still, t_each = (T(c, "Call counter"), T(c, "it creates"), T(c, "It returns the"), T(c, "and finishes"),
                                                          T(c, "Its variables would"), T(c, "But the inner"), T(c, "Each call adds"))
t_1, t_2, t_3 = T(c, "One"), T(c, "Two"), T(c, "Three")
# "One Two Three" come after "Each call adds one and returns it"
t_1 = T(c, "One", 1)
assert t_each < t_1 < t_2 < t_3
el = [code_window(hook, hls=chain([((7,), t_call), ((1,), t_make), ((2,), t_ret), ((6,), t_fin), ((2, 3, 4, 5), t_still),
                                    ((3,), t_each), ((8,), t_1)]))]
# the frame of counter, which ends
el.append(gone(t_call + 0.3, t_fin + 0.3, rect(10, 232, 104, 44, P, LW) + code_txt(62, 252, "counter()", 13, LW) + txt(62, 269, "running", 12, LIME)))
el.append(g("fade", t_fin + 0.4, rect(10, 232, 104, 44, "none", MID, dash=True) + code_txt(62, 252, "counter()", 13, MUT) + txt(62, 269, "done", 12, MUT)))
el.append(g("pop", t_make + 0.2, rect(128, 226, 88, 56, P, MID, 12) + code_txt(150, 261, "n", 18, MUT)))
el.append(g("pop", t_still + 0.6, rect(128, 226, 88, 56, "none", LIME, 12) + txt(172, 221, "stays alive", 12, LIME)))
el.append(swap(188, 263, [("0", t_make + 0.4, LW), ("1", t_1, LIME), ("2", t_2, LIME), ("3", t_3, LIME)], fs=24))
el.append(g("fade", t_1, txt(286, 228, "printed", 12, MUT)))
for i, t in enumerate([t_1, t_2, t_3]):
    el.append(g("pop", t + 0.2, rect(236 + 36 * i, 238, 30, 34, P, LIME, 8, sw=2) + code_txt(251 + 36 * i, 261, str(i + 1), 16, LW)))
figs["CounterWalk"] = "\n".join(el)

# ---------- 8. Two counters ----------
c = 8
two = snip("twocounters", "calls")
assert len(two) == 3 and output("twocounters") == ["1 2 1"]
t_twice, t_sep, t_first, t_then, t_second, t_fresh, t_never = (T(c, "Call counter twice"), T(c, "two separate variables"), T(c, "The first counter"),
                                                               T(c, "then two"), T(c, "The second counter"), T(c, "says one", 1), T(c, "They never"))
el = [code_window(two, hls=chain([((0, 1), t_twice), ((2,), t_first)]))]
for k, (name, x) in enumerate([("a", 24), ("b", 200)]):
    el.append(g("up", t_twice + 0.4 * k, rect(x, 112, 136, 44, LW, rx=12) + code_txt(x + 68, 140, name + "()", 18, G)))
    el.append(arrow(x + 68, 156, x + 68, 180, t_sep + 0.2 * k, LIME))
    el.append(g("pop", t_sep + 0.3 + 0.2 * k, rect(x + 24, 182, 88, 52, P, MID, 12) + code_txt(x + 46, 215, "n", 17, MUT)))
el.append(swap(108, 217, [("0", t_sep + 0.6, LW), ("1", T(c, "says one"), LIME), ("2", t_then + 0.3, LIME)], fs=24))
el.append(swap(284, 217, [("0", t_sep + 0.8, LW), ("1", t_fresh + 0.3, LIME)], fs=24))
el.append(gone(t_first, t_second, rect(18, 106, 148, 134, "none", LIME, 14)))
el.append(gone(t_second, t_never, rect(194, 106, 148, 134, "none", LIME, 14)))
el.append(g("fade", t_never, f'<path d="M180 112 V236" stroke="{CORAL}" stroke-width="3" stroke-dasharray="7 6" fill="none"/>'))
el.append(g("fade", t_fresh + 0.5, txt(112, 268, "output:", 13, MUT, anchor="end") + code_txt(124, 269, output("twocounters")[0], 20, LW, anchor="start")))
el.append(caption("Separate variables, never shared.", t_never + 0.3, y=292))
figs["TwoCounters"] = "\n".join(el)

# ---------- 9. Variadic: arguments gathered into a slice ----------
c = 9
var = snip("variadic", "sum") + snip("variadic", "calls")
assert len(var) == 9 and output("variadic") == ["9", "0"]
t_dots, t_in, t_call, t_gath, t_total, t_none, t_nil, t_zero = (T(c, "Three dots before"), T(c, "Inside the arguments"), T(c, "Call sum with"),
                                                                T(c, "and they are"), T(c, "The total is"), T(c, "Call it with"),
                                                                T(c, "the slice is"), T(c, "The total is", 1))
el = [code_window(var, hls=chain([((0,), t_dots), ((7,), t_call), ((2, 3, 4), t_gath + 0.3), ((8,), t_none)]))]
el.append(g("fade", t_in, txt(16, 253, "nums", 14, LIME, anchor="start") + rect(64, 228, 156, 44, P, MUT, 10, dash=True)))
three = ""
for i, v in enumerate([2, 3, 4]):
    three += g("fade", t_call + 0.3 * i, g("move", t_gath + 0.15 * i, cells(70 + 50 * i, 232, [v]), f";--dy:-13px;--dx:{(i - 1) * 12}px"))
el.append(g("out", t_none, three))
el.append(g("fade", t_nil, code_txt(142, 256, "nil", 18, CORAL)))
el.append(g("fade", t_total, txt(268, 223, "total", 12, MUT) + rect(236, 228, 66, 44, P, LIME, 10)))
el.append(gone(t_total + 0.3, t_none, code_txt(269, 259, "9", 24, LIME)))
el.append(code_txt(269, 259, "0", 24, LIME, "middle", "fade", t_zero + 0.3))
el.append(caption("Any number of arguments, one slice.", t_zero + 0.8, y=292))
figs["VariadicGather"] = "\n".join(el)

# ---------- 10. Spreading a slice ----------
c = 10
bad_src = [l.strip() for l in read("fail", "nospread", "main.go").split("\n")]
bad_lines = [next(l for l in bad_src if l.startswith("scores :=")), next(l for l in bad_src if "sum(scores)" in l)]
good = snip("spread")
assert good[0] == bad_lines[0] and len(good) == 2 and output("spread") == ["9"]
err = read("fail", "nospread", "err.txt").strip()
cut = err.index(" as int")
e1, e2 = err[:cut], err[cut + 1:]
t_exp, t_alone, t_no, t_put, t_pass, t_total = (T(c, "Sum expects"), T(c, "Hand it the"), T(c, "the program does"),
                                                T(c, "Put three dots"), T(c, "and Go passes"), T(c, "Now the total"))
figs["SpreadSlice"] = "\n".join([
    code_window(bad_lines, y0=6, hls=[((1,), t_alone, None)], bad=(1,)),
    g("up", t_no, rect(8, 86, 344, 50, P, CORAL) + code_txt(180, 107, e1, 13, CORAL) + code_txt(180, 126, e2, 13, CORAL)),
    g("fade", t_put, code_window(good, y0=146, d0=t_put, hls=[((1,), t_put + 0.4, None)])),
    g("fade", t_pass, txt(24, 243, "sum gets", 13, MUT, anchor="start") + cells(100, 224, [2, 3, 4], w=34, h=30, fs=15)),
    g("pop", t_total, rect(236, 222, 108, 36, P, LIME) + txt(248, 245, "output:", 12, MUT, anchor="start") + code_txt(322, 247, output("spread")[0], 20, LIME)),
    caption("Three dots pass the slice in.", t_total + 0.5, y=286),
])

# ---------- 11. A spread slice is shared ----------
c = 11
sh = snip("shared", "reset") + snip("shared", "call")
assert len(sh) == 6 and output("shared") == ["[0 3 4]"] and output("cloned") == ["[2 3 4]"]
clone_line = snip("cloned")[0]
t_dots, t_looks, t_zero, t_back, t_keep = (T(c, "With three dots"), T(c, "The function looks"), T(c, "Reset writes"),
                                           T(c, "Back in main"), T(c, "To keep yours"))
LX = [104, 156, 208]
el = [code_window(sh, hls=chain([((4,), t_dots), ((0,), t_looks), ((1,), t_zero), ((5,), t_back), ((4,), t_keep)]))]
el.append(g("fade", 0.6, txt(80, 176, "scores", 13, LW) + "".join(rect(x, 188, 46, 40, LW, rx=7) for x in LX)))
el.append(arrow(104, 174, 118, 188, 0.9))
for i, x in enumerate(LX):
    if i:
        el.append(g("fade", 0.6, code_txt(x + 23, 214, str(i + 2), 18, G)))
el.append(g("out", t_zero + 0.5, g("fade", 0.6, code_txt(LX[0] + 23, 214, "2", 18, G))))
el.append(g("fade", t_zero + 0.65, rect(LX[0], 188, 46, 40, CORAL, rx=7) + code_txt(LX[0] + 23, 214, "0", 18, INK)))
el.append(g("fade", t_looks, txt(290, 244, "nums", 13, LIME)))
el.append(arrow(268, 238, 244, 228, t_looks + 0.2, LIME))
el.append(g("pop", t_back + 0.5, txt(24, 243, "main prints", 12, MUT, anchor="start") + code_txt(108, 244, output("shared")[0], 15, CORAL, anchor="start")))
el.append(g("up", t_keep, rect(8, 252, 344, 40, P, LIME) + code_txt(180, 277, clone_line, 14, LIME)))
figs["SpreadShares"] = "\n".join(el)

# ---------- 12. A method value with a pointer receiver ----------
c = 12
mv = snip("method", "type") + snip("method", "call")
assert len(mv) == 7 and output("method") == ["2"]
t_name, t_get, t_rem, t_ptr, t_call, t_two = (T(c, "Name a method"), T(c, "you get a"), T(c, "It remembers"),
                                              T(c, "This method uses"), T(c, "Call the saved"), T(c, "reaches two"))
el = [code_window(mv, hls=chain([((3,), t_name), ((1,), t_ptr), ((4, 5), t_call), ((6,), t_two)]))]
el.append(g("pop", t_get, rect(16, 200, 112, 52, LW, rx=12) + code_txt(72, 232, "inc", 20, G)))
el.append(g("fade", t_rem, rect(224, 186, 120, 80, P, MID, 12) + code_txt(284, 208, "c", 16, MUT) + code_txt(256, 246, "n", 18, MUT)))
el.append(arrow(128, 226, 224, 226, t_rem + 0.3, LIME, 4))
el.append(g("fade", t_rem + 0.8, txt(176, 216, "points to c", 12, MUT)))
second = t_call + 1.1
el.append(swap(298, 249, [("0", t_rem + 0.2, LW), ("1", t_call + 0.5, LIME), ("2", second, LIME)], fs=28))
for t in (t_call + 0.3, second - 0.2):
    el.append(gone(t, t + 0.5, rect(12, 196, 120, 60, "none", LIME, 14, sw=3)))
el.append(caption("inc still works on the real c.", t_two + 0.4, y=290))
figs["MethodValue"] = "\n".join(el)

# ---------- 13. A value receiver is copied ----------
c = 13
mc = snip("methodcopy", "type") + snip("methodcopy", "call")
assert len(mc) == 7 and output("methodcopy")[0] == "0"
t_val, t_copy, t_set, t_call, t_zero = (T(c, "Now the method"), T(c, "Go copies"), T(c, "After that"), T(c, "Call the saved"), T(c, "prints zero"))
el = [code_window(mc, hls=chain([((0,), t_val), ((4,), t_copy), ((5,), t_set), ((6,), t_call)]))]
el.append(g("fade", 0.6, rect(16, 184, 128, 72, P, MID, 12) + code_txt(80, 206, "c", 16, MUT) + code_txt(50, 240, "n", 18, MUT)))
el.append(swap(98, 243, [("0", 0.6, LW), ("5", t_set + 0.6, LIME)], fs=28))
el.append(g("fade", t_copy + 0.2, g("move", t_copy + 0.2, rect(216, 184, 128, 72, P, CORAL, 12) + code_txt(280, 206, "show's copy", 13, CORAL)
                                  + code_txt(250, 240, "n", 18, MUT) + code_txt(298, 243, "0", 28, LW), ";--dx:-200px")))
el.append(g("fade", t_copy + 0.9, txt(180, 224, "copy", 13, MUT)))
el.append(gone(t_call, t_call + 2.4, rect(212, 180, 136, 80, "none", LIME, 14, sw=3)))
el.append(g("pop", t_zero, rect(96, 264, 168, 28, P, CORAL, 8) + txt(108, 283, "output:", 13, MUT, anchor="start") + code_txt(216, 284, output("methodcopy")[0], 18, CORAL)))
figs["ValueReceiverCopy"] = "\n".join(el)

# ---------- 14. Defer: arguments now, closure later ----------
c = 14
df = snip("deferred")
assert len(df) == 6 and output("deferred") == ["closure: 2", "args: 1"]
t_set, t_first, t_saves, t_second, t_keeps, t_two, t_end, t_cp, t_other = (
    T(c, "We set x"), T(c, "The first passes"), T(c, "so Go saves"), T(c, "The second is"), T(c, "which keeps"),
    T(c, "Then x becomes"), T(c, "At the end"), T(c, "The closure prints"), T(c, "and the other"))
el = [code_window(df, hls=chain([((0,), t_set), ((1,), t_first), ((2, 3, 4), t_second), ((5,), t_two), ((2, 3, 4), t_cp), ((1,), t_other)]))]
el.append(g("fade", t_set, rect(132, 164, 96, 46, P, MID, 12) + code_txt(158, 194, "x", 18, MUT)))
el.append(swap(198, 196, [("1", t_set + 0.3, LW), ("2", t_two + 0.6, LIME)], fs=26))
el.append(g("pop", t_saves, rect(10, 160, 108, 56, LW, rx=10) + txt(64, 180, "saved now", 12, G) + code_txt(64, 204, "x = 1", 16, G)))
el.append(g("fade", t_second, rect(246, 164, 104, 46, LIME, rx=12) + code_txt(298, 193, "closure", 14, G)))
el.append(arrow(246, 187, 228, 187, t_keeps + 0.2, LIME, 4))
el.append(g("fade", t_end, txt(16, 236, "deferred calls run, last one first", 12, MUT, anchor="start")))
o = output("deferred")
el.append(g("up", t_cp + 0.4, rect(8, 244, 168, 34, P, LIME, 8) + code_txt(92, 267, o[0], 15, LIME)))
el.append(g("up", t_other + 0.6, rect(184, 244, 168, 34, P, MID, 8) + code_txt(268, 267, o[1], 15, LW)))
el.append(g("fade", t_cp + 0.4, txt(92, 294, "printed first", 12, MUT)))
el.append(g("fade", t_other + 0.6, txt(268, 294, "printed second", 12, MUT)))
figs["DeferArguments"] = "\n".join(el)

# ---------- 15. An option is a function ----------
c = 15
op = snip("options", "option")
assert len(op) == 6
t_many, t_opt, t_port, t_ret, t_clos, t_keep = (T(c, "A server has"), T(c, "An option is"), T(c, "With port takes"),
                                                T(c, "and returns such"), T(c, "The returned function"), T(c, "keeps that number"))
el = [code_window(op, hls=chain([((0,), t_opt), ((1,), t_port), ((2, 3, 4), t_ret)]))]
# many settings, each with a default, until the option arrives
for i, (name, val) in enumerate([("port", "8080"), ("timeout", "default"), ("logging", "default")]):
    x = 16 + 112 * i
    el.append(gone(t_many + 0.35 * i, t_port, rect(x, 180, 104, 58, P, MID, 10) + txt(x + 52, 201, name, 13, MUT) + code_txt(x + 52, 225, val, 14, LW)))
el.append(g("up", t_port + 0.3, rect(8, 172, 132, 44, P, LW, 12) + code_txt(74, 200, "WithPort(9000)", 13, LW)))
el.append(arrow(140, 194, 182, 194, t_ret, LIME, 4))
el.append(g("pop", t_ret + 0.5, rect(184, 162, 168, 104, LW, rx=14) + txt(268, 182, "a function", 13, G)
            + code_txt(268, 206, "s.port = p", 15, G)))
el.append(g("fade", t_clos, txt(268, 222, "keeps", 12, G)))
el.append(g("pop", t_keep, rect(222, 228, 92, 30, P, rx=8) + code_txt(268, 249, "p = 9000", 14, LIME)))
el.append(caption("Call it later, and it sets the port.", t_keep + 0.6, y=290))
figs["OptionFunction"] = "\n".join(el)

# ---------- 16. The constructor applies each option ----------
c = 16
ns = snip("options", "new") + snip("options", "call")[:2]
assert len(ns) == 9 and output("options") == ["8080 9000"]
t_start, t_every, t_none, t_stays, t_pass, t_becomes = (T(c, "New server starts"), T(c, "Then it runs"), T(c, "Pass nothing"),
                                                        T(c, "and the port stays"), T(c, "Pass the port"), T(c, "it becomes"))
el = [code_window(ns, hls=chain([((1,), t_start), ((2, 3, 4), t_every), ((7,), t_none), ((8,), t_pass)]))]
for name, x, t in [("a", 16, t_none), ("b", 188, t_pass)]:
    el.append(g("up", t_start + (0.3 if name == "b" else 0.0), rect(x, 218, 156, 58, P, MID, 12)
                + txt(x + 78, 237, "server " + name, 13, MUT) + txt(x + 30, 263, "port", 13, MUT, anchor="start")))
el.append(code_txt(118, 265, "8080", 18, LW, "middle", "fade", t_start + 0.4))
el.append(swap(290, 265, [("8080", t_start + 0.7, LW), ("9000", t_becomes + 0.2, LIME)], fs=18))
el.append(gone(t_none, t_pass, rect(14, 216, 160, 62, "none", LIME, 13, sw=3)))
el.append(g("fade", t_pass, rect(186, 216, 160, 62, "none", LIME, 13, sw=3)))
el.append(g("fade", t_stays + 0.3, txt(94, 294, "no options", 12, MUT)))
el.append(g("fade", t_becomes + 0.5, txt(266, 294, "WithPort(9000)", 12, LIME)))
figs["ApplyOptions"] = "\n".join(el)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
