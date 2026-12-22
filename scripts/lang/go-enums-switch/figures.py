"""Generate the go-enums-switch short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/go-enums-switch/figures.py src/components/shorts/figures/go-enums-switch
Code on the cards is read from the checked snippets beside this file (the lines between
"// show" and "// end"). Animation timings come from the narration's word timings
(public/shorts/go-enums-switch/audio/manifest.json); without it they are rough estimates,
so run `npm run narrate -- go-enums-switch` and then run this again.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "go-enums-switch"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- the checked snippets ----------
def read(*parts):
    return open(os.path.join(HERE, *parts), encoding="utf-8").read()


def shown(name):
    """The lines of run/<name>/main.go between the markers, common indent removed, no blank ends."""
    body = read("run", name, "main.go").split("// show\n", 1)[1].split("// end", 1)[0]
    lines = body.rstrip().split("\n")
    cut = min(len(l) - len(l.lstrip("\t")) for l in lines if l.strip())
    return [l[cut:] for l in lines]


def out_of(name):
    return read("run", name, "out.txt").split("\n")[:-1]


# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


TITLES = [l.split("title:", 1)[1].strip() for l in open(os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml"), encoding="utf-8")
          if re.match(r"  (- |  )title:", l)] if CARDS else []


def body_start(words):
    """The narration reads the title before the text: the index of the first body word."""
    for t in TITLES:
        tw = [norm(w) for w in t.split()]
        if words[:len(tw)] == tw:
            return len(tw)
    return 0


def T(card, phrase, est, nth=0):
    """Start time of a phrase in a card's narrated body (the cover is card 1). est is used before narrating."""
    if CARDS is None:
        return est
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(body_start(words), len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase, c["text"])
    return c["words"][hits[nth]][0]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def gone(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    assert t_out > t_in, (t_in, t_out)
    return g("out", t_out, g("fade", t_in, inner))


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", cls="", d=None, weight=None, code=False):
    cl = " ".join(c for c in (cls, "code" if code else "") if c)
    a = f' class="{cl}"' if cl else ""
    if cls:
        a += f' style="--d:{d:.2f}s"'
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=MUT, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def mono(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600, code=True)


def caption(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def box(x, y, w, h, fill=P, stroke=None, rx=10, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def chip(cx, y, s, fill=LW, ink=G, w=None, h=30, fs=14):
    w = w or 8.4 * len(s) * fs / 14 + 20
    return box(cx - w / 2, y, w, h, fill, rx=8) + mono(cx, y + h / 2 + fs * 0.36, s, fs, ink)


def arrow(d_path, t, color=LIME, w=2.5):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d_path}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def tick(x, y, color=LIME):
    return f'<path d="M{x - 6:g} {y:g} l5 5 l9 -11" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'


def cross(x, y, color=CORAL):
    return f'<path d="M{x - 6:g} {y - 6:g} l12 12 m0 -12 l-12 12" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'


def walk(inner, hops):
    """inner sits at its final place; hops: (time, dx, dy) in time order, each removes one offset."""
    out = inner
    for t, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{t:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def swap(x, y, items, fs=14, anchor="middle", code=True):
    """items: (text, time, colour). Each shows from its time and is replaced by the next one."""
    parts = []
    for k, (v, t, col) in enumerate(items):
        el = txt(x, y, v, fs, col, anchor, "fade", t, weight=600, code=code)
        if k < len(items) - 1:
            assert items[k + 1][1] > t, items
            el = g("out", items[k + 1][1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


KW = r"\b(?:func|switch|case|default|if|else|for|range|break|fallthrough|type|const|struct|return)\b"


def code_line(x, y, line, fs=13, color=LW):
    """One line of Go with keywords in lime and strings and comments muted."""
    body, _, comment = line.strip().partition("//")
    if line.strip().startswith("//go:"):
        body, comment = "", line.strip()[2:]
    spans = []
    for t in re.split(f'("[^"]*"|{KW})', body):
        if not t:
            continue
        col = MUT if t.startswith('"') else LIME if re.fullmatch(KW, t) else color
        if color == CORAL:
            col = CORAL
        if spans and not t.strip():
            spans[-1] = (spans[-1][0] + t, spans[-1][1])
        else:
            spans.append((t, col))
    if comment:
        spans.append(("//" + comment, MUT))
    inner = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in spans)
    return f'<text class="code" x="{x:g}" y="{y:g}" font-size="{fs}" fill="{color}" xml:space="preserve">{inner}</text>'


class Window:
    """A code window. Line i has its baseline at y(i)."""

    def __init__(self, lines, y0=6, lh=20, fs=13):
        self.lines, self.y0, self.lh, self.fs = lines, y0, lh, fs
        self.h = len(lines) * lh + 34

    def y(self, i):
        return self.y0 + 42 + i * self.lh

    def x(self, i):
        line = self.lines[i]
        return 22 + 16 * (len(line) - len(line.lstrip("\t")))

    def end(self, i):
        return self.x(i) + 0.6 * self.fs * len(self.lines[i].strip())

    def frame(self):
        y0 = self.y0
        return (box(8, y0, 344, self.h, P, MID, 12)
                + f'<circle cx="26" cy="{y0 + 15}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 15}" r="4" fill="{MUT}"/>'
                  f'<circle cx="54" cy="{y0 + 15}" r="4" fill="{LIME}"/>')

    def line(self, i, color=LW):
        assert self.end(i) <= 346, self.lines[i]
        return code_line(self.x(i), self.y(i), self.lines[i], self.fs, color)

    def bar(self, i, color=MID, n=1):
        return f'<rect x="14" y="{self.y(i) - 15:g}" width="332" height="{n * self.lh - 1}" rx="4" fill="{color}"/>'

    def bars(self, steps):
        """steps: (line index, time). The highlight moves from line to line; the last one stays."""
        out = []
        for k, (i, t) in enumerate(steps):
            if k + 1 < len(steps):
                out.append(gone(t, steps[k + 1][1] - 0.04, self.bar(i)))
            else:
                out.append(g("fade", t, self.bar(i)))
        return "\n".join(out)

    def text(self, d0=0.2, skip=()):
        return "\n".join(g("fade", d0 + 0.08 * i, self.line(i)) for i in range(len(self.lines))
                         if i not in skip and self.lines[i].strip())


def console(y, h=52, label="output"):
    return box(8, y, 344, h, "#00302a", MID, 10) + txt(22, y + 18, label, 12, MUT, "start", weight=600)


figs = {}

# ---------- 1. Cover: three named states, one picked ----------
el = [g("pop", 0.15, box(98, 18, 164, 44, P, LIME) + mono(180, 46, "switch state", 16, LW))]
for k, name in enumerate(["Unknown", "Placed", "Shipped"]):
    y = 98 + k * 52
    hit = k == 2
    el.append(g("up", 0.4 + 0.18 * k, box(76, y, 208, 40, LIME if hit else P, None if hit else MID)
                + mono(98, y + 26, str(k), 15, G if hit else MUT) + mono(190, y + 26, name, 16, G if hit else LW)))
el.append(arrow("M98 40 H44 V222 H70 m-8 -7 l8 7 l-8 7", 1.3, LIME, 3))
el.append(g("pop", 2.0, tick(312, 222)))
el.append(caption("Named states, and a switch.", 2.3, y=284))
figs["Cover"] = "\n".join(el)

# ---------- 2. The puzzle ----------
c = 2
w = Window(shown("hook"), y0=48, lh=21)
t_n, t_one, t_two, t_brk, t_q = (T(c, "The variable n", 0.3), T(c, "case for one", 2.0), T(c, "for two", 3.2),
                                 T(c, "Neither case", 4.4), T(c, "What does", 6.2))
figs["ThePuzzle"] = "\n".join([
    g("pop", t_n, chip(180, 12, "n := 1", LW, G, h=32, fs=16)),
    w.frame(),
    gone(t_one, t_two - 0.05, w.bar(1, n=2)),
    gone(t_two, t_brk - 0.05, w.bar(3, n=2)),
    w.text(),
    g("pop", t_brk, bold(300, w.y(2), "no break", 13, CORAL) + bold(300, w.y(4), "no break", 13, CORAL)),
    console(214, 66),
    g("pop", t_q, mono(180, 262, "?", 30, LIME)),
])

# ---------- 4. Only the matching case runs ----------
c = 4
w = Window(shown("hook"), y0=50, lh=22)
t_chk, t_first, t_run, t_jump, t_never, t_vend = (T(c, "Go checks", 0.3), T(c, "The first match", 2.0), T(c, "runs its lines", 2.8),
                                                  T(c, "Then Go jumps", 3.8), T(c, "You never write", 5.6), T(c, "Think of", 7.4))
assert out_of("hook") == ["one"]
figs["OneCase"] = "\n".join([
    g("fade", 0.2, chip(180, 10, "n is 1", LW, G, h=30, fs=15)),
    w.frame(),
    w.bars([(0, t_chk), (1, t_first), (2, t_run), (5, t_jump + 0.5)]),
    g("gone", t_jump + 0.4, w.line(3) + w.line(4)),
    "\n".join(g("fade", 0.2 + 0.08 * i, w.line(i)) for i in (0, 1, 2, 5)),
    g("pop", t_first + 0.3, tick(122, w.y(1) - 5)),
    arrow(f"M270 {w.y(2) - 5} C340 {w.y(2)} 340 {w.y(5) - 6} 58 {w.y(5) - 5} m9 -6 l-9 6 l9 6", t_jump),
    g("fade", t_jump + 0.6, bold(230, w.y(4) - 2, "skipped", 13, CORAL)),
    console(226, 44),
    g("pop", t_run + 0.3, mono(92, 254, "one", 16, LIME)),
    g("fade", t_vend, txt(214, 254, "one choice, one snack", 13, MUT)),
    caption("No break needed.", t_never, y=292),
])

# ---------- 5. Several values in one case ----------
c = 5
w = Window(shown("several"), y0=6, lh=22)
t_put, t_sat, t_any, t_def = (T(c, "Put several", 0.3), T(c, "Saturday and Sunday", 2.6), T(c, "Any other day", 4.4), T(c, "the catch all", 6.0))
days = ["Sat", "Sun", "Mon"]
results = out_of("several")
assert results == ["rest", "rest", "work"]
times = [t_sat, t_sat + 0.7, t_any + 0.3]
el = [w.frame(), w.bars([(1, t_put), (3, t_any)]), w.text(),
      console(192, 90), txt(22, 232, "day", 13, MUT, "start"), txt(22, 266, "prints", 13, MUT, "start")]
for k, (day, res, t) in enumerate(zip(days, results, times)):
    x = 112 + k * 88
    col = LIME if res == "rest" else LW
    el.append(g("fade", t, walk(chip(x, 214, day, col, G, w=58, h=28), [(t + 0.05, 0, -130 if k < 2 else -80)])))
    el.append(g("pop", t + 0.6, mono(x, 266, res, 15, col)))
el.append(g("pop", t_def, bold(228, w.y(3), "catch all", 13, LIME)))
figs["ManyValues"] = "\n".join(el)

# ---------- 6. fallthrough ----------
c = 6
w = Window(shown("fallthrough"), y0=6, lh=20)
t_want, t_write, t_next, t_noc, t_step, t_rare = (T(c, "Sometimes", 0.3), T(c, "Write fallthrough", 2.2), T(c, "Go runs the next", 4.0),
                                                  T(c, "without checking", 5.0), T(c, "It moves one", 6.4), T(c, "You will rarely", 8.2))
assert out_of("fallthrough") == ["one", "two"]
figs["FallThrough"] = "\n".join([
    w.frame(),
    w.bars([(1, t_want), (2, t_want + 0.8), (3, t_write), (5, t_next)]),
    w.text(),
    arrow(f"M140 {w.y(3) - 5} C262 {w.y(3)} 262 {w.y(5) - 6} 204 {w.y(5) - 5} m10 -7 l-10 7 l10 6", t_next),
    g("pop", t_noc, cross(122, w.y(4) - 5) + bold(302, w.y(4), "not checked", 13, CORAL)),
    g("fade", t_step, f'<path d="M14 {w.y(6) - 14} H346" stroke="{CORAL}" stroke-width="2" stroke-dasharray="5 4"/>'
      + bold(262, w.y(6) + 1, "stops here", 13, CORAL)),
    console(226, 44),
    g("pop", t_want + 1.0, mono(108, 254, "one", 16, LIME)),
    g("pop", t_next + 0.4, mono(164, 254, "two", 16, LIME)),
    caption("One step, then out.", t_rare, y=292),
])

# ---------- 7. No condition ----------
c = 7
w = Window(shown("nocond"), y0=6, lh=22)
t_leave, t_q, t_score, t_90, t_no, t_60, t_yes, t_pass, t_clean = (
    T(c, "Leave out", 0.3), T(c, "Then each case", 1.8), T(c, "The score", 4.2), T(c, "Ninety or more", 5.6), T(c, "No", 6.6),
    T(c, "Sixty or more", 7.2), T(c, "Yes", 8.2), T(c, "so it passes", 8.8), T(c, "It reads cleaner", 10.0))
assert out_of("nocond") == ["pass"]
figs["NoCondition"] = "\n".join([
    w.frame(),
    w.bars([(0, t_leave), (1, t_90), (3, t_60), (4, t_pass)]),
    w.text(),
    g("pop", t_score, chip(276, w.y(0) - 19, "score = 72", LW, G, h=22, fs=13)),
    g("pop", t_no, bold(298, w.y(1), "false", 13, CORAL)),
    g("pop", t_yes, bold(298, w.y(3), "true", 13, LIME)),
    console(226, 44),
    g("pop", t_pass, mono(110, 254, "pass", 16, LIME)),
    caption("First true case wins.", t_clean, y=292),
])

# ---------- 8. if with a short statement ----------
c = 8
lines = shown("ifstmt")
bad = next(l for l in read("fail", "ifscope", "main.go").split("\n") if l.strip() == "fmt.Println(n)").strip()
err = read("fail", "ifscope", "err.txt").strip()
sw = next(l for l in read("run", "ifstmt", "main.go").split("\n") if l.strip().startswith("switch ")).strip()
w = Window(lines + [bad], y0=6, lh=20)
t_write, t_semi, t_here, t_live, t_after, t_fail, t_sw = (
    T(c, "Write a short", 0.3), T(c, "then the test", 1.8), T(c, "Here n holds", 3.2), T(c, "It lives only", 5.0),
    T(c, "Use it afterwards", 7.0), T(c, "the build fails", 8.2), T(c, "A switch can", 9.4))
assert out_of("ifstmt") == ["long: 6", "long"]
first = w.x(0)
ch = 0.6 * w.fs
part = lambda a, b: f'<rect x="{first + ch * lines[0].index(a) - 2:g}" y="{w.y(0) - 14}" width="{ch * len(b) + 4:g}" height="18" rx="4" fill="{MID}"/>'
last = len(lines)
figs["ShortStatement"] = "\n".join([
    w.frame(),
    gone(t_write, t_semi - 0.05, part("n :=", "n := len(name)")),
    gone(t_semi, t_here - 0.05, part("n > 5", "n > 5")),
    g("fade", t_live, f'<rect x="14" y="{w.y(0) - 15}" width="332" height="{last * w.lh - 1}" rx="4" fill="{MID}"/>'),
    "\n".join(g("fade", 0.2 + 0.08 * i, w.line(i)) for i in range(last)),
    g("fade", t_live, bold(292, w.y(1), "n exists", 13, LIME)),
    g("fade", t_after, w.line(last, CORAL)),
    g("pop", t_after + 0.5, bold(268, w.y(last), "n is gone", 13, CORAL)),
    g("pop", t_here, chip(76, 168, "n = 6", LW, G, h=28, fs=15)),
    g("pop", t_here + 0.5, mono(232, 187, "prints long: 6", 14, LIME)),
    g("up", t_fail, g("shake", t_fail + 0.4, box(8, 204, 344, 42, CORAL) + mono(180, 231, err, 16, INK))),
    g("fade", t_sw, box(8, 254, 344, 36, P, MID) + code_line(84, 277, sw)),
])

# ---------- 9. Typed constants ----------
c = 9
w = Window(shown("enum"), y0=6, lh=19)
t_no, t_type, t_list, t_u, t_p, t_s, t_apart, t_but, t_seven = (
    T(c, "Go has no", 0.2), T(c, "make a new type", 1.6), T(c, "list its constants", 3.0), T(c, "unknown", 4.4), T(c, "placed", 5.0),
    T(c, "shipped", 5.6), T(c, "The new type keeps", 6.6), T(c, "But it does", 8.8), T(c, "A state of seven", 10.4))
row = {name: next(i for i, l in enumerate(w.lines) if l.strip().startswith(name)) for name in ("type", "const", "Unknown", "Placed", "Shipped")}
assert out_of("enum") == ["2", "7"]   # without the method a state prints as its number
mix = read("fail", "intmix", "err.txt").strip()
mix_a, mix_b = "cannot use q (variable of type int)", "as State value in variable declaration"
assert mix == mix_a + " " + mix_b
mix_src = [l.strip() for l in read("fail", "intmix", "main.go").split("\n")]
assert "q := 1" in mix_src and "var s State = q" in mix_src
assert "s = State(7)" in read("run", "enum", "main.go")
figs["TypedConstants"] = "\n".join([
    w.frame(),
    w.bars([(row["type"], t_type), (row["const"], t_list), (row["Unknown"], t_u), (row["Placed"], t_p), (row["Shipped"], t_s)]),
    w.text(),
    g("up", t_apart, box(8, 178, 344, 74, P, CORAL) + mono(20, 196, "q := 1", 13, LW, "start")
      + mono(20, 212, "var s State = q", 13, LW, "start") + mono(20, 229, mix_a, 13, CORAL, "start")
      + mono(20, 245, mix_b, 13, CORAL, "start") + cross(330, 200)),
    g("up", t_seven, box(8, 257, 344, 36, P, LIME) + mono(20, 280, "s = State(7)", 14, LW, "start")
      + bold(312, 280, "compiles", 13, LIME, "end") + tick(332, 275)),
])

# ---------- 10. iota ----------
c = 10
w = Window(shown("iota"), y0=6, lh=24)
t_type, t_const, t_zero, t_up, t_below, t_so = (
    T(c, "Typing the numbers", 0.2), T(c, "In a const", 1.8), T(c, "starts at zero", 2.8), T(c, "It goes up", 4.2),
    T(c, "The lines below", 6.0), T(c, "So you get", 8.0))
rows = [next(i for i, l in enumerate(w.lines) if l.strip().startswith(n)) for n in ("Unknown", "Placed", "Shipped")]
assert out_of("iota") == ["0 1 2"]
vt = [t_zero, t_up + 0.3, t_up + 1.0]
el = [w.frame(), w.bars([(0, t_const), (rows[0], vt[0]), (rows[1], vt[1]), (rows[2], vt[2])]), w.text()]
for k, (i, t) in enumerate(zip(rows, vt)):
    el.append(g("pop", t, chip(314, w.y(i) - 16, str(k), LIME, G, w=34, h=22, fs=14)))
for i in rows[1:]:
    el.append(g("fade", t_below, f'<text class="code" x="{w.end(i) + 9:g}" y="{w.y(i)}" font-size="13" fill="{MUT}" opacity=".75">State = iota</text>'))
el.append(g("fade", t_const, box(30, 178, 300, 50, P, MID) + mono(108, 209, "iota =", 18, MUT)))
el.append(swap(188, 211, [("0", vt[0], LIME), ("1", vt[1], LIME), ("2", vt[2], LIME)], fs=26))
for k, name in enumerate(["Unknown", "Placed", "Shipped"]):
    el.append(g("pop", t_so + 0.3 * k, chip(70 + k * 110, 244, f"{name} {k}", LW, G, w=102, h=34, fs=13)))
figs["IotaCounts"] = "\n".join(el)

# ---------- 11. Zero means unknown ----------
c = 11
t_three, t_suppose, t_brand, t_look, t_nobody, t_put, t_now = (
    T(c, "Part three", 0.2), T(c, "Suppose placed", 2.6), T(c, "Then a brand", 4.4), T(c, "would look placed", 5.6),
    T(c, "though nobody", 6.8), T(c, "Put unknown first", 8.4), T(c, "Now an unset", 10.0))
w = Window(shown("zerotrap"), y0=6, lh=19)
assert out_of("zerotrap") == ["true"] and out_of("zerofix") == ["false"]
for n in ("zerotrap", "zerofix"):
    assert "o := Order&#123;ID: 7&#125;".replace("&#123;", chr(123)).replace("&#125;", chr(125)) in read("run", n, "main.go")
    assert "fmt.Println(o.State == Placed)" in read("run", n, "main.go")


def names(items, hot):
    out = [box(178, 120, 174, 108, P, MID), bold(265, 140, "the constants", 12, MUT)]
    for k, n in enumerate(items):
        y = 148 + k * 25
        if k == 0:
            out.append(box(186, y, 158, 23, hot, rx=5))
        out.append(mono(198, y + 16, str(k), 14, INK if k == 0 and hot == CORAL else G if k == 0 else MUT, "start")
                   + mono(222, y + 16, n, 14, INK if k == 0 and hot == CORAL else G if k == 0 else LW, "start"))
    return "".join(out)


figs["UnknownFirst"] = "\n".join([
    w.frame(), w.text(),
    g("up", t_brand, box(8, 120, 160, 108, P, MID) + mono(20, 144, "o := Order{ID: 7}", 13, LW, "start")
      + mono(20, 176, "ID", 14, MUT, "start") + chip(112, 160, "7", LW, G, w=60, h=24)
      + mono(20, 208, "State", 14, MUT, "start") + chip(112, 192, "0", LW, G, w=60, h=24)),
    gone(t_suppose, t_put - 0.1, names(["Placed", "Shipped"], CORAL)),
    g("fade", t_put, names(["Unknown", "Placed", "Shipped"], LIME)),
    box(8, 238, 344, 32, "#00302a", MID, 10),
    g("fade", t_look - 0.3, mono(22, 258, "o.State == Placed", 13, LW, "start")),
    gone(t_look, t_put, bold(190, 258, "true", 14, CORAL, "start")),
    gone(t_nobody, t_put - 0.1, bold(344, 258, "never placed!", 13, CORAL, "end")),
    g("pop", t_put + 0.6, bold(190, 258, "false", 14, LIME, "start")),
    caption("Unset now says unknown.", t_now, y=290),
])

# ---------- 12. A String function ----------
c = 12
w = Window(shown("stringmethod"), y0=6, lh=20)
t_print, t_attach, t_call, t_name, t_part = (
    T(c, "Printing a state", 0.2), T(c, "attach a function", 2.6), T(c, "The print line calls", 4.6), T(c, "shows the name", 5.6),
    T(c, "Part eight", 6.8))
assert out_of("stringmethod") == ["Shipped"] and "fmt.Println(Shipped)" in read("run", "stringmethod", "main.go")
i_case = next(i for i, l in enumerate(w.lines) if l.strip() == "case Shipped:")
figs["StringMethod"] = "\n".join([
    w.frame(),
    gone(t_attach, t_call - 0.05, w.bar(0)),
    w.bars([(0, t_call), (i_case, t_call + 0.5), (i_case + 1, t_name)]),
    w.text(),
    console(226, 44),
    g("fade", t_print, mono(164, 254, "Println(Shipped) →", 14, LW)),
    gone(t_print + 0.6, t_name, mono(280, 254, "2", 18, CORAL)),
    g("pop", t_name + 0.05, mono(298, 254, "Shipped", 16, LIME)),
    caption("Methods: Part 8.", t_part, y=292, color=MUT, fs=13),
])

# ---------- 13. stringer ----------
c = 13
src = shown("stringer")
directive = src[0]
assert directive == "//go:generate stringer -type=State"
gen = read("run", "stringer", "state_string.go")
assert 'const _State_name = "UnknownPlacedShipped"' in gen and "func (i State) String() string" in gen
t_typing, t_tool, t_once, t_comment, t_run, t_file, t_again = (
    T(c, "Typing every name", 0.2), T(c, "The stringer tool", 2.2), T(c, "Install it once", 3.8), T(c, "add one comment", 4.8),
    T(c, "run go generate", 6.0), T(c, "It writes", 7.4), T(c, "Run it again", 9.2))
assert out_of("stringer") == ["Shipped State(9)"]
main_go = read("run", "stringer", "main.go")
assert "type State int" in main_go and "fmt.Println(Shipped, State(9))" in main_go
el = [
    g("up", 0.2, box(8, 6, 344, 42, P, MID) + bold(20, 32, "your file", 12, MUT, "start") + mono(92, 32, "type State int", 13, LW, "start")),
    gone(t_typing, t_tool - 0.05, bold(340, 32, "by hand? risky", 13, CORAL, "end")),
    g("pop", t_tool, chip(302, 13, "stringer", LIME, G, w=84, h=28, fs=13)),
    g("up", t_once, box(8, 52, 344, 46, "#00302a", MID) + mono(20, 70, "$ go install golang.org/x/tools/", 13, LW, "start")
      + mono(52, 89, "cmd/stringer@latest", 13, LW, "start")),
    g("up", t_comment, box(8, 104, 344, 32, MID, LIME) + code_line(20, 125, directive)),
    g("pop", t_run, chip(180, 142, "$ go generate", LIME, G, h=26, fs=14)),
    arrow("M180 170 V182 m-6 -6 l6 6 l6 -6", t_run + 0.5),
    g("up", t_file, box(8, 186, 344, 66, P, LIME) + bold(20, 203, "state_string.go  (written for you)", 12, LIME, "start")
      + code_line(20, 221, "func (i State) String() string")),
]
for k, n in enumerate(["Unknown", "Placed", "Shipped"]):
    el.append(g("pop", t_file + 0.4 + 0.2 * k, chip(64 + k * 92, 227, n, LW, G, w=84, h=20, fs=13)))
el.append(g("fade", t_file + 1.2, mono(180, 270, "Println(State(9)) → State(9)", 13, MUT)))
el.append(caption("New state? Generate again.", t_again, y=292))
figs["StringerTool"] = "\n".join(el)

# ---------- 14. Missing case ----------
c = 14
full = shown("withdefault")
old = shown("missing")
assert full[:len(old) - 1] == old[:-1] and full[-1] == old[-1] and len(full) == len(old) + 2
assert out_of("missing") == ["next order"] and out_of("withdefault") == ["no rule for 3", "next order"]
w = Window(full, y0=42, lh=19)
t_later, t_old, t_build, t_noth, t_add = (
    T(c, "Later you add", 0.2), T(c, "The old switch", 1.8), T(c, "Go builds it", 3.6), T(c, "For that order", 5.6), T(c, "So add a default", 7.6))
d0, br = len(old) - 1, len(full) - 1
figs["MissingCase"] = "\n".join([
    g("pop", t_later, chip(180, 8, "s = Delivered  (3)", CORAL, INK, h=30, fs=14)),
    w.frame(),
    gone(t_old, t_old + 0.7, w.bar(1)),
    gone(t_old + 0.75, t_build, w.bar(3)),
    g("fade", t_add, w.bar(d0, n=2)),
    "\n".join(g("fade", 0.2 + 0.08 * i, w.line(i)) for i in range(d0)),
    g("fade", 0.6, walk(w.line(br), [(t_add - 0.1, 0, -2 * w.lh)])),
    g("fade", t_add + 0.3, w.line(d0) + w.line(d0 + 1)),
    g("pop", t_old + 0.3, cross(170, w.y(1) - 5)),
    g("pop", t_old + 1.0, cross(170, w.y(3) - 5)),
    g("pop", t_build, bold(286, w.y(1), "go vet: ok", 13, LIME)),
    console(232, 62),
    g("pop", t_add + 0.9, mono(24, 267, "no rule for 3", 14, LIME, "start")),
    gone(t_noth, t_add + 0.3, mono(24, 267, "next order", 14, LW, "start")),
    g("fade", t_add + 0.9, mono(24, 286, "next order", 14, LW, "start")),
    gone(t_noth + 0.3, t_add, bold(338, 267, "Delivered: nothing", 13, CORAL, "end")),
])


# ---------- 15 and 16. Break, without and with a label ----------
def states_row(times_now, dim_from=None, t_dim=None):
    """Three orders in a row; a ring moves over them at times_now."""
    out = [txt(20, 27, "states", 13, MUT, "start")]
    xs = [112, 206, 300]
    for k, n in enumerate(["Placed", "Shipped", "Placed"]):
        out.append(g("fade", 0.2 + 0.1 * k, chip(xs[k], 8, n, LW, G, w=84, h=30, fs=13)))
    for k, t in enumerate(times_now):
        r = f'<rect x="{xs[k] - 45}" y="5" width="90" height="36" rx="10" fill="none" stroke="{LIME}" stroke-width="3"/>'
        out.append(gone(t, times_now[k + 1] - 0.05, r) if k + 1 < len(times_now) else g("fade", t, r))
    if dim_from is not None:
        out.append(g("fade", t_dim, box(xs[dim_from] - 42, 8, 84, 30, G, rx=8).replace(f'fill="{G}"', f'fill="{G}" opacity=".7"')))
    return "\n".join(out)


def idx(lines, s):
    return next(i for i, l in enumerate(lines) if l.strip() == s)


c = 15
lines = shown("breaktrap")
w = Window(lines, y0=48, lh=21)
t_loop, t_ins, t_only, t_not, t_still, t_next = (
    T(c, "This loop should", 0.3), T(c, "The break sits", 2.8), T(c, "So it leaves", 4.4), T(c, "not the loop", 5.8),
    T(c, "The shipped order still", 6.8), T(c, "and so does", 8.4))
i_for, i_sw, i_case, i_brk, i_pr = (0, idx(lines, "switch s {"), idx(lines, "case Shipped:"), idx(lines, "break"),
                                    idx(lines, "fmt.Println(s)"))
assert out_of("breaktrap") == ["Placed", "Shipped", "Placed"]
end_sw = i_brk + 1
steps = [(i_for, t_loop), (i_sw, t_loop + 0.7), (i_pr, t_loop + 1.4),       # Placed
         (i_case, t_ins - 0.6), (i_brk, t_ins + 0.1), (end_sw, t_only + 0.3), (i_pr, t_still),  # Shipped
         (i_for, t_next), (i_pr, t_next + 0.6)]                             # Placed
figs["BreakTrap"] = "\n".join([
    states_row([t_loop, t_ins - 0.8, t_next]),
    w.frame(), w.bars(steps), w.text(),
    arrow(f"M110 {w.y(i_brk) - 5} C172 {w.y(i_brk) - 5} 172 {w.y(end_sw) - 5} 52 {w.y(end_sw) - 5} m9 -6 l-9 6 l9 6", t_only, CORAL),
    g("fade", t_not, bold(264, w.y(i_brk) + 8, "still in the loop", 13, CORAL)),
    console(224, 66),
    g("pop", t_loop + 1.6, mono(66, 270, "Placed", 14, LIME)),
    g("pop", t_still + 0.2, mono(172, 270, "Shipped", 14, CORAL)),
    g("pop", t_next + 0.8, mono(278, 270, "Placed", 14, CORAL)),
])

c = 16
lines = shown("breaklabel")
w = Window(lines, y0=46, lh=19)
t_put, t_word, t_write, t_now, t_only = (
    T(c, "Put a label", 0.3), T(c, "the word loop", 1.4), T(c, "Then write break", 2.8), T(c, "Now break leaves", 4.6), T(c, "Only the first", 6.4))
i_lab, i_for, i_case, i_brk, i_pr = (idx(lines, "loop:"), 1, idx(lines, "case Shipped:"), idx(lines, "break loop"), idx(lines, "fmt.Println(s)"))
assert out_of("breaklabel") == ["Placed"]
last = len(lines) - 1
figs["BreakLabel"] = "\n".join([
    states_row([t_put + 0.4, t_write], dim_from=2, t_dim=t_now + 0.8),
    w.frame(),
    w.bars([(i_lab, t_put), (i_pr, t_word + 0.4), (i_case, t_write - 0.1), (i_brk, t_write + 0.6)]),
    w.text(),
    arrow(f"M148 {w.y(i_brk) - 5} H318 V{w.y(last) + 9} H52 m9 -6 l-9 6 l9 6", t_now),
    g("fade", t_now + 0.6, bold(232, w.y(i_brk) - 12, "out of the loop", 13, LIME)),
    console(240, 52),
    g("pop", t_word + 0.6, mono(66, 280, "Placed", 14, LIME)),
    g("fade", t_only, bold(232, 280, "Shipped stops it", 13, MUT)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    body = "\n".join(l for l in body.split("\n") if l.strip())
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
