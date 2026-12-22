"""Generate the go-io short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/go-io/figures.py src/components/shorts/figures/go-io [draft.yaml]

Code on the cards is sliced from the checked programs (the lines between `// show` and `// end`),
and outputs and errors are read from their out.txt and err.txt. The Reader and Writer method
signatures are read from the installed Go source. Animation timings come from the narration's word
timings (public/shorts/go-io/audio/manifest.json). Before the first narration, pass a draft YAML to
get rough placeholder timings.
"""
import json, math, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "go-io"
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


KWS = {"func", "return", "for", "range", "var", "type", "struct", "defer", "if", "break", "nil", "interface"}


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


# ---------- local helpers ----------
def window(src):
    assert len(src) <= 9, src
    return src


def method_of(iface):
    """The method line of io.Reader or io.Writer, read from the installed Go source."""
    root = subprocess.run(["go", "env", "GOROOT"], capture_output=True, text=True, check=True).stdout.strip()
    lines = open(os.path.join(root, "src", "io", "io.go")).read().split("\n")
    i = lines.index(f"type {iface} interface " + "{")
    return lines[i + 1].strip()


def lockers(x, y, vals, t, w=36, h=36, gap=4, fill=LW, ink=G, fs=18):
    """Empty lockers that appear at t; vals are drawn separately."""
    return "".join(g("fade", t, rect(x + i * (w + gap), y, w, h, fill, rx=7)) for i in range(vals))


def letter(x, y, ch, t, fs=18, color=G):
    return code_txt(x, y, ch, fs, color, "middle", "fade", t)


def out_panel(x, y, w, h, label="output"):
    return rect(x, y, w, h, P, MID, 10, sw=2) + txt(x + 10, y + 17, label, 12, MUT, anchor="start")


WORD = "gophers"

# ---------- 1. Cover: many sources, one Read ----------
el = [g("fade", 0.1, txt(180, 28, "many sources, one method", 16, LIME))]
for i, name in enumerate(["file", "network reply", "string", "buffer"]):
    y = 48 + 54 * i
    el.append(g("up", 0.3 + 0.25 * i, rect(12, y, 128, 42, LW, rx=12) + txt(76, y + 27, name, 15, G)))
    el.append(arrow(140, y + 21, 214, 129 + (i - 1.5) * 12, 1.3 + 0.15 * i, LIME))
el.append(g("pop", 1.9, rect(216, 82, 132, 94, P, LIME, 16) + code_txt(282, 122, "Read", 28, LIME) + txt(282, 154, "one socket", 13, MUT)))
el.append(caption("Your code only needs Read.", 2.4, y=282, color=MUT))
figs["Cover"] = "\n".join(el)

# ---------- 2. The puzzle: a buffer that is printed whole ----------
c = 2
hook = window(snip("stale"))
assert output("stale") == ["goph", "ersh"]
t_word, t_lock, t_turn, t_print, t_first, t_second = (T(c, "We read the"), T(c, "buffer of four"), T(c, "Each turn"), T(c, "then prints"),
                                                      T(c, "The first line"), T(c, "What does the"))
el = [code_window(hook, hls=chain([((0,), t_word), ((1,), t_lock), ((3,), t_turn), ((7,), t_print)]))]
el.append(g("fade", t_lock, code_txt(16, 250, "buf", 14, MUT, anchor="start")))
el.append(lockers(50, 228, 4, t_lock + 0.2))
for i, ch in enumerate(WORD[:4]):
    el.append(letter(68 + 40 * i, 253, ch, t_turn + 0.3 + 0.12 * i))
el.append(g("fade", t_print, out_panel(230, 214, 122, 72)))
el.append(code_txt(291, 251, output("stale")[0], 16, LIME, "middle", "fade", max(t_first, t_print + 0.3)))
el.append(g("pop", t_second + 0.3, code_txt(291, 276, "? ? ? ?", 16, CORAL)))
figs["StaleBuffer"] = "\n".join(el)

# ---------- 4. The contract ----------
c = 4
sig = method_of("Reader")
iface = ["type Reader interface {", "\t" + sig, "}"]
call = snip("contract")
assert call == ["n, err := r.Read(buf)"] and output("contract") == ["4 goph <nil>"]
t_one, t_hand, t_puts, t_many, t_err, t_cup, t_more = (T(c, "just one method"), T(c, "You hand it"), T(c, "It puts bytes"), T(c, "tells you how"),
                                                       T(c, "It also returns"), T(c, "Think of holding"), T(c, "can never give"))
el = [code_window(iface, hls=[((1,), t_one, None)])]
el.append(g("fade", t_hand, rect(8, 104, 344, 30, P, MID, 8, sw=2) + code_txt(180, 124, call[0], 14, LW)))
el.append(g("fade", t_hand, rect(16, 146, 156, 40, MID, rx=10)))
el.append(g("out", t_cup, g("fade", t_hand, txt(94, 171, "source", 13, LW))))
el.append(g("fade", t_cup + 0.2, txt(94, 171, "source (the tap)", 13, LW)))
el.append(arrow(94, 186, 94, 210, t_puts, LIME, 4))
el.append(g("fade", t_hand + 0.2, code_txt(16, 236, "buf", 14, MUT, anchor="start")))
el.append(lockers(50, 214, 4, t_hand + 0.3))
for i, ch in enumerate(WORD[:4]):
    el.append(g("fade", t_puts + 0.2 + 0.15 * i, g("move", t_puts + 0.2 + 0.15 * i, letter(68 + 40 * i, 239, ch, 0), ";--dy:-48px")))
el.append(g("pop", t_many, rect(224, 148, 128, 44, P, LIME, 10) + code_txt(288, 176, "n = 4", 18, LIME)))
el.append(g("pop", t_err, rect(224, 200, 128, 44, P, MID, 10) + code_txt(288, 228, "err = nil", 16, LW)))
el.append(gone(t_more, t_more + 2.6, rect(46, 210, 164, 44, "none", CORAL, 9, sw=3)))
el.append(caption("4 lockers, so at most 4 bytes.", t_more + 0.4, y=282))
figs["ReadContract"] = "\n".join(el)

# ---------- 5. Walk the reads ----------
c = 5
walk = window(snip("walk"))
assert output("walk") == ["4 goph <nil>", "3 ers <nil>", "0  EOF"]
t_step, t_1, t_2, t_over, t_old, t_3, t_eof, t_cut = (T(c, "Step through"), T(c, "The first one"), T(c, "The second gets"), T(c, "writes over"),
                                                      T(c, "The fourth still"), T(c, "The third read"), T(c, "reports end"), T(c, "So cut the"))
assert t_1 < t_2 < t_over < t_old < t_3 < t_eof < t_cut
el = [code_window(walk, hls=chain([((1,), t_1), ((2,), t_1 + 0.9), ((1,), t_2), ((2,), t_over + 1.0), ((1,), t_3), ((2,), t_eof - 0.35), ((3, 4), t_eof + 0.5), ((2,), t_cut)]))]
el.append(g("fade", t_step, txt(14, 196, "source", 12, MUT, anchor="start")))
for i, ch in enumerate(WORD):
    x = 68 + 22 * i
    el.append(g("fade", t_step + 0.05 * i, rect(x, 182, 19, 22, MID, rx=4) + code_txt(x + 9.5, 198, ch, 14, LW)))
    used = t_1 + 0.3 if i < 4 else t_2 + 0.3
    el.append(g("fade", used, rect(x, 182, 19, 22, P, MID, 4, sw=1.5) + code_txt(x + 9.5, 198, ch, 14, MUT)))
el.append(g("fade", t_step, code_txt(14, 240, "buf", 14, MUT, anchor="start")))
el.append(lockers(68, 218, 4, t_step + 0.3))
for i, ch in enumerate(WORD[:4]):
    x = 86 + 40 * i
    if i < 3:
        el.append(g("out", t_2 + 0.45 + 0.1 * i, letter(x, 243, ch, t_1 + 0.3 + 0.1 * i)))
        el.append(letter(x, 243, WORD[4 + i], t_2 + 0.65 + 0.1 * i))
    else:
        el.append(letter(x, 243, ch, t_1 + 0.6))
el.append(g("fade", t_old, rect(188, 218, 36, 36, CORAL, rx=7) + code_txt(206, 243, "h", 18, INK) + txt(206, 270, "old", 12, CORAL)))
el.append(gone(t_1 + 0.5, t_2, rect(65, 215, 162, 42, "none", LIME, 9, sw=3)))
el.append(g("fade", t_2 + 1.0, rect(65, 215, 122, 42, "none", LIME, 9, sw=3)))
el.append(g("fade", t_step, out_panel(240, 180, 112, 94)))
o = output("walk")
for k, t in enumerate([t_1 + 0.9, t_2 + 1.2, t_eof]):
    el.append(code_txt(250, 219 + 22 * k, o[k], 13, CORAL if k == 2 else LIME, "start", "fade", t))
el.append(caption("Use buf[:n], never the whole buf.", t_cut + 0.3, y=292))
figs["ReadWalk"] = "\n".join(el)

# ---------- 6. EOF is the normal finish ----------
c = 6
loop = window(snip("loop"))
assert output("loop") == ["gophers <nil>", "goph line cut"]
t_go, t_nomore, t_keep, t_stop, t_other, t_back = (T(c, "Go marks"), T(c, "there is no"), T(c, "Keep the bytes"), T(c, "Then stop cleanly"),
                                                   T(c, "Any other error"), T(c, "pass it back"))
el = [code_window(loop, hls=chain([((0,), t_go), ((1,), t_keep), ((2, 3, 4), t_stop), ((5, 6, 7), t_other)]))]
el.append(g("fade", t_nomore, rect(8, 200, 344, 40, P, LIME, 10) + txt(20, 225, "end of file:", 13, LIME, anchor="start")))
el.append(code_txt(340, 225, output("loop")[0], 14, LW, "end", "fade", t_stop + 0.5))
el.append(g("fade", t_other, rect(8, 248, 344, 40, P, CORAL, 10) + txt(20, 273, "real failure:", 13, CORAL, anchor="start")))
el.append(code_txt(340, 273, output("loop")[1], 14, LW, "end", "fade", t_back + 0.2))
figs["EofFinish"] = "\n".join(el)

# ---------- 7. Check the count before the error ----------
c = 7
lost = window(snip("lostbytes"))
assert output("lostbytes") == ["goph"] and output("answers") == ["4 goph <nil>", "3 ers EOF"]
t_may, t_first, t_stop, t_throw, t_so, t_use = (T(c, "A reader may"), T(c, "This loop checks"), T(c, "It stops at"), T(c, "throws those bytes"),
                                                 T(c, "So the word"), T(c, "Use the bytes"))
el = [code_window(lost, hls=chain([((1,), t_may), ((2,), t_first), ((3,), t_stop), ((5,), t_so), ((1,), t_use)]))]
ans = [("read 1", "4", "goph", "nil", 0.6, 182), ("read 2", "3", "ers", "EOF", t_may + 0.4, 218)]
for name, n, data, e, t, y in ans:
    el.append(g("up", t, rect(8, y, 344, 30, P, MID, 8, sw=2) + txt(20, y + 20, name, 12, MUT, anchor="start")
                + code_txt(78, y + 20, "n=" + n, 13, LW, "start") + code_txt(136, y + 20, data, 14, LIME, "start")
                + code_txt(204, y + 20, "err=" + e, 13, CORAL if e == "EOF" else MUT, "start")))
el.append(g("pop", t_first + 0.2, txt(340, 202, "printed", 12, LIME, anchor="end")))
el.append(g("fade", t_throw, rect(8, 218, 344, 30, "none", CORAL, 8, sw=3) + txt(340, 238, "lost", 13, CORAL, anchor="end")
            + f'<path d="M132 233 H178" stroke="{CORAL}" stroke-width="3" fill="none"/>'))
el.append(g("pop", t_so, rect(96, 253, 168, 28, P, CORAL, 8) + txt(108, 272, "output:", 13, MUT, anchor="start") + code_txt(214, 273, output("lostbytes")[0], 17, CORAL)))
el.append(caption("First use buf[:n], then check err.", t_use + 0.4, y=297, fs=13))
figs["LostBytes"] = "\n".join(el)

# ---------- 8. A writer takes bytes anywhere ----------
c = 8
greet = window(snip("writer", "func") + snip("writer", "calls"))
assert output("writer") == ["hello", "buffer: hello", "builder: hello"] and len(greet) == 6
wsig = method_of("Writer")
t_one, t_give, t_greet, t_screen, t_buf, t_sb, t_never = (T(c, "also has one"), T(c, "You give it"), T(c, "This greet function"), T(c, "Hand it the"),
                                                          T(c, "a bytes buffer"), T(c, "or a string"), T(c, "The function never"))
el = [code_window(greet, hls=chain([((0, 1, 2), t_greet), ((3,), t_screen), ((4,), t_buf), ((5,), t_sb), ((0, 1, 2), t_never)]))]
el.append(g("fade", t_one, rect(8, 160, 344, 28, P, MID, 8, sw=2) + code_txt(180, 179, wsig, 13, LIME)))
for i, (name, t) in enumerate([("screen", t_screen), ("bytes buffer", t_buf), ("string builder", t_sb)]):
    x = 8 + 118 * i
    el.append(g("fade", t_give + 0.2 * i, rect(x, 208, 108, 66, LW, rx=12) + txt(x + 54, 228, name, 13, G)))
    el.append(g("fade", t + 0.3, g("move", t + 0.3, rect(x + 18, 238, 72, 26, P, rx=7) + code_txt(x + 54, 256, output("writer")[0], 14, LIME),
                                   f";--dy:-90px;--dx:{(1 - i) * 118}px")))
el.append(caption("Same function, three destinations.", t_never + 0.3, y=294))
figs["WriterAnywhere"] = "\n".join(el)

# ---------- 9. One function reads from anything ----------
c = 9
cnt = window(snip("count", "func"))
assert output("count") == ["6 <nil>", "2 <nil>", "11 <nil>", "6 <nil>"]
fix = snip("count", "fix")
assert len(fix) == 1 and fix[0].startswith("n, err := ")
fix_call = fix[0].removeprefix("n, err := ")
bad_line = snip("notreader", kind="fail")[0]
assert bad_line.startswith("fmt.Println(") and bad_line.endswith(")")
bad_call = bad_line.removeprefix("fmt.Println(")[:-1]
err = read("fail", "notreader", "err.txt").strip()
assert err == "string does not implement io.Reader"
t_fn, t_sr, t_bb, t_file, t_fit, t_plain, t_no, t_wrap = (T(c, "This function counts"), T(c, "A strings reader"), T(c, "a bytes buffer"), T(c, "an open file"),
                                                          T(c, "So all three"), T(c, "A plain string"), T(c, "does not compile"), T(c, "Wrap it in"))
el = [code_window(cnt, hls=[((0,), t_fn, None)])]
srcs = [("strings", "Reader", '"gopher"', "6", t_sr), ("bytes", "Buffer", '"go"', "2", t_bb), ("open", "file", "11 bytes", "11", t_file)]
for i, (a, b, data, n, t) in enumerate(srcs):
    x = 8 + 118 * i
    el.append(g("up", t, rect(x, 106, 108, 66, LW, rx=12) + txt(x + 54, 126, a + " " + b, 13, G) + code_txt(x + 54, 156, data, 13, G)))
    el.append(g("pop", t_fit + 0.25 * i, rect(x + 24, 178, 60, 30, P, LIME, 8) + code_txt(x + 54, 199, n, 17, LIME)))
el.append(g("out", t_no - 0.15, g("up", t_plain, rect(8, 216, 344, 38, P, CORAL, 10) + code_txt(180, 240, bad_call, 14, CORAL))))
el.append(g("fade", t_no, rect(8, 216, 344, 38, P, CORAL, 10) + txt(180, 240, err, 13, CORAL)))
el.append(g("up", t_wrap, rect(8, 260, 344, 36, P, LIME, 10) + code_txt(180, 283, fix_call, 13, LIME)))
figs["CountAnything"] = "\n".join(el)

# ---------- 10. Close what you open ----------
c = 10
cl = window(snip("file"))
assert output("file") == ["buy milk", "open nope.txt: no such file or directory"]
t_holds, t_open, t_check, t_defer, t_runs, t_net = (T(c, "An open file"), T(c, "Open it"), T(c, "check the error"), T(c, "then defer"),
                                                    T(c, "The close runs"), T(c, "Network replies"))
el = [code_window(cl, hls=chain([((0,), t_open), ((1, 2, 3), t_check), ((4,), t_defer), ((5,), t_defer + 1.2), ((4,), t_runs)]))]
el.append(g("up", t_holds, rect(16, 184, 150, 56, LW, rx=12) + txt(91, 207, "operating system", 13, G) + code_txt(91, 229, "notes.txt", 14, G)))
el.append(g("out", t_runs + 0.6, g("fade", t_open + 0.3, arrow(226, 212, 170, 212, t_open + 0.3, LIME, 4))))
el.append(g("fade", t_open, rect(228, 184, 116, 56, P, MID, 12) + code_txt(286, 212, "f", 20, LW) + txt(286, 231, "open file", 12, MUT)))
el.append(g("pop", t_defer + 0.3, rect(216, 246, 140, 24, P, LIME, 8, sw=2) + code_txt(286, 263, "defer f.Close()", 12, LIME)))
el.append(g("pop", t_runs + 0.8, rect(16, 246, 150, 24, P, LIME, 8, sw=2) + txt(91, 263, "✓ file released", 13, LIME)))
el.append(g("up", t_net, rect(8, 274, 344, 24, MID, rx=8) + txt(180, 291, "network reply: close its body too (Part 20)", 12, LW)))
figs["CloseFile"] = "\n".join(el)

# ---------- 11. Copy moves data in chunks ----------
c = 11
ch = window(snip("chunks", "write") + snip("chunks", "copy"))
assert output("chunks") == ["got 32768"] * 3 + ["got 1696", "total 100000 <nil>"] and len(ch) == 5
t_copy, t_mem, t_here, t_four, t_same, t_last = (T(c, "The copy function"), T(c, "does not need"), T(c, "Here a small"), T(c, "A hundred thousand"),
                                                 T(c, "Three are the"), T(c, "and the last"))
el = [code_window(ch, hls=chain([((4,), t_copy), ((0, 1, 2, 3), t_here), ((1,), t_four)]))]
el.append(g("fade", t_copy, rect(8, 150, 92, 100, LW, rx=12) + txt(54, 190, "file", 15, G) + code_txt(54, 215, "100000", 14, G) + txt(54, 234, "bytes", 12, G)))
el.append(g("fade", t_here, rect(176, 172, 56, 56, P, MID, 12) + code_txt(204, 206, "spy", 15, LW)))
el.append(g("fade", t_mem, rect(108, 182, 58, 36, "none", MUT, 8, dash=True) + txt(137, 239, "one chunk", 12, MUT)))
el.append(g("fade", t_here, out_panel(244, 140, 108, 124)))
arrive = [t_four + 0.3, t_four + 1.0, t_four + 1.7, t_four + 2.4]
assert arrive[-1] + 0.6 < t_last + 0.8
for k, t in enumerate(arrive):
    leave = arrive[k + 1] - 0.05 if k < 3 else t + 0.9
    el.append(g("out", leave, g("fade", t, g("move", t, rect(111, 185, 52 if k < 3 else 22, 30, LIME, rx=6), ";--dx:-54px"))))
    el.append(code_txt(254, 180 + 22 * k, output("chunks")[k], 13, LIME if k < 3 else LW, "start", "fade", t + 0.4))
el.append(gone(t_same, t_last, rect(248, 165, 98, 66, "none", LIME, 7, sw=2)))
el.append(g("fade", t_last, rect(248, 231, 98, 22, "none", LW, 7, sw=2)))
el.append(caption("Chunk sizes from one run, Go 1.27.5.", t_last + 0.4, y=288, color=MUT, fs=13))
figs["CopyChunks"] = "\n".join(el)

# ---------- 12. Wrappers stack ----------
c = 12
wr = window(snip("wrap"))
assert output("wrap") == ["hello | hello | <nil>"] and len(wr) == 5
t_some, t_tee, t_lim, t_stack, t_read, t_hello, t_copy = (T(c, "Some readers wrap"), T(c, "A tee reader"), T(c, "A limit reader"), T(c, "Stack both"),
                                                          T(c, "read everything"), T(c, "You get hello"), T(c, "and so does"))
el = [code_window(wr, hls=chain([((0,), t_some), ((1, 2), t_tee), ((3,), t_lim), ((4,), t_read)]))]
el.append(g("fade", t_some, rect(6, 154, 112, 40, LW, rx=10) + code_txt(62, 179, '"hello, gopher"', 11, G) + txt(62, 210, "src", 12, MUT)))
el.append(g("fade", t_tee, rect(140, 154, 60, 40, P, LIME, 10) + code_txt(170, 179, "tee", 15, LIME)))
el.append(g("fade", t_lim, rect(222, 154, 68, 40, P, LIME, 10) + code_txt(256, 179, "limit 5", 13, LIME)))
el.append(arrow(118, 174, 140, 174, t_tee + 0.2, LW))
el.append(arrow(200, 174, 222, 174, t_lim + 0.2, LW))
el.append(arrow(290, 174, 310, 174, t_read, LW))
el.append(g("fade", t_read, txt(331, 179, "read", 13, MUT)))
el.append(g("fade", t_tee + 0.4, rect(128, 230, 84, 40, P, MID, 10) + txt(170, 286, "seen", 12, MUT)))
el.append(arrow(170, 194, 170, 230, t_tee + 0.6, LIME))
el.append(g("fade", t_hello, g("move", t_hello, rect(282, 208, 66, 30, LIME, rx=8) + code_txt(315, 229, "hello", 15, G), ";--dx:-145px;--dy:-48px")))
el.append(g("pop", t_hello + 0.4, txt(315, 254, "in b", 12, MUT)))
el.append(g("fade", t_copy, code_txt(170, 256, "hello", 15, LIME)))
el.append(g("fade", t_copy + 0.5, txt(62, 228, '", gopher"', 12, MUT) + txt(62, 244, "stays unread", 12, MUT)))
figs["PipeFittings"] = "\n".join(el)

# ---------- 13. A scanner hands you lines ----------
c = 13
sc = window(snip("lines"))
assert output("lines") == ["tea", "milk", "eggs"] and len(sc) == 4
data = "tea\nmilk\neggs"
t_plain, t_wrap, t_each, t_break, t_left, t_false = (T(c, "Plain reads cut"), T(c, "A scanner wraps"), T(c, "Each call to"), T(c, "and drops the"),
                                                     T(c, "When nothing is"), T(c, "scan returns false"))
assert t_each + 2.2 < t_left
pops = [t_each + 0.2, t_each + 1.0, t_each + 1.8]
el = [code_window(sc, hls=chain([((0,), t_wrap), ((1,), pops[0]), ((2,), pops[0] + 0.5), ((1,), pops[1]), ((2,), pops[1] + 0.5),
                                  ((1,), pops[2]), ((2,), pops[2] + 0.5), ((1,), t_left)]))]
CW = 26
for i, b in enumerate(data):
    x = 11 + CW * i
    nl = b == "\n"
    el.append(g("fade", 0.4 + 0.04 * i, rect(x, 130, 23, 30, MID if nl else LW, rx=5) + code_txt(x + 11.5, 151, "↵" if nl else b, 15, LW if nl else G)))
    if nl:
        el.append(g("fade", t_break, rect(x, 130, 23, 30, P, CORAL, 5, sw=1.5) + code_txt(x + 11.5, 151, "↵", 15, CORAL)))
for k in (4, 8, 12):
    x = 11 + CW * k - 1.5
    el.append(gone(t_plain + 0.1 * (k // 4), t_wrap, f'<path d="M{x:g} 116 V174" stroke="{CORAL}" stroke-width="3" stroke-dasharray="6 5" fill="none"/>'))
el.append(gone(t_plain + 0.4, t_wrap, txt(180, 192, "reads of 4 bytes cut words apart", 13, CORAL)))
starts = {"tea": 0, "milk": 4, "eggs": 9}
for (word, start), t in zip(starts.items(), pops):
    assert data[start:start + len(word)] == word
    x = 11 + CW * start
    w = CW * len(word) - 3
    el.append(gone(t, t + 0.75, rect(x - 3, 126, w + 6, 38, "none", LIME, 8, sw=3)))
    el.append(g("fade", t + 0.2, g("move", t + 0.2, rect(x, 184, w, 34, P, LIME, 8) + code_txt(x + w / 2, 207, word, 15, LIME), ";--dy:-54px")))
el.append(g("pop", t_false, rect(96, 234, 168, 32, P, MID, 10) + code_txt(180, 255, "Scan() = false", 14, LW)))
el.append(caption("Whole lines, breaks removed.", t_false + 0.4, y=288))
figs["ScanLines"] = "\n".join(el)

# ---------- 14. A line that is too long ----------
c = 14
tl = window(snip("toolong"))
o = output("toolong")
assert o == ["ok", "bufio.Scanner: token too long"] and len(tl) == 6
t_def, t_second, t_false, t_third, t_only, t_check = (T(c, "By default"), T(c, "Here the second"), T(c, "Scan returns false"), T(c, "The third line"),
                                                      T(c, "Only the error"), T(c, "check it after"))
el = [code_window(tl, hls=chain([((0, 1), 0.6), ((0, 2), t_false), ((3, 4, 5), t_only)]))]
el.append(g("fade", 0.5, rect(8, 168, 44, 26, LW, rx=7) + code_txt(30, 186, "ok", 14, G)))
el.append(g("grow", t_second, rect(8, 200, 300, 28, CORAL, rx=7)))
el.append(g("fade", t_second + 0.8, code_txt(128, 219, "70,000 x's", 13, INK)))
lx = 8 + 300 * 65536 / 70000
el.append(g("fade", t_def, f'<path d="M{lx:.0f} 182 V232" stroke="{LW}" stroke-width="3" stroke-dasharray="6 5" fill="none"/>' + txt(lx + 4, 176, "64 KiB limit", 12, LW, anchor="end")))
el.append(g("fade", 0.5, rect(8, 234, 60, 26, LW, rx=7) + code_txt(38, 252, "last", 14, G)))
el.append(g("fade", t_third, rect(8, 234, 60, 26, P, MID, 7) + code_txt(38, 252, "last", 14, MUT) + txt(78, 252, "never read", 12, MUT, anchor="start")))
el.append(g("fade", 0.5, rect(8, 266, 344, 30, P, MID, 8, sw=2) + txt(18, 286, "output:", 12, MUT, anchor="start")))
el.append(code_txt(72, 286, o[0], 13, LIME, "start", "fade", t_def))
el.append(code_txt(102, 286, o[1], 12, CORAL, "start", "fade", t_only + 0.6))
figs["LongLine"] = "\n".join(el)

# ---------- 15. An unclosed gzip writer ----------
c = 15
zipa = snip("gzipped")
zipb = snip("gzipped", "close")
gz = window(zipa + zipb)
assert output("gzipped") == ['"" unexpected EOF', '"hello gopher" <nil>'] and len(gz) == 5
t_shr, t_hold, t_close, t_push, t_unzip, t_err, t_after, t_back, t_buf = (
    T(c, "A gzip writer"), T(c, "holds some back"), T(c, "Closing it"), T(c, "adds the ending"), T(c, "Unzip before"),
    T(c, "you get an"), T(c, "After close"), T(c, "comes back whole"), T(c, "A buffered writer"))
el = [code_window(gz, hls=chain([((0, 1), t_shr), ((2,), t_close), ((0, 1), t_unzip), ((2, 3, 4), t_after)]))]
el.append(g("fade", t_shr, rect(8, 146, 140, 62, LW, rx=12) + txt(78, 166, "zw, in memory", 13, G)))
el.append(g("fade", t_shr, rect(212, 146, 140, 62, P, MID, 12) + txt(282, 166, "out", 13, MUT) + rect(222, 176, 34, 24, LIME, rx=5) + txt(239, 193, "start", 11, G)))
el.append(g("out", t_after + 0.3, g("fade", t_hold, rect(36, 176, 84, 24, CORAL, rx=5) + txt(78, 193, "held back", 12, INK))))
el.append(arrow(148, 177, 212, 177, t_close, LIME, 4))
el.append(g("fade", t_after + 0.4, g("move", t_after + 0.4, rect(260, 176, 44, 24, LIME, rx=5) + txt(282, 193, "rest", 12, G), ";--dx:-182px")))
el.append(g("pop", t_after + 0.9, rect(308, 176, 36, 24, LIME, rx=5) + txt(326, 193, "end", 12, G)))
o = output("gzipped")
el.append(g("fade", t_unzip, txt(14, 232, "unzip before close:", 12, MUT, anchor="start")))
el.append(g("up", t_err, rect(154, 214, 198, 30, P, CORAL, 8) + code_txt(253, 234, "unexpected EOF", 14, CORAL)))
el.append(g("fade", t_after, txt(14, 268, "unzip after close:", 12, MUT, anchor="start")))
el.append(g("up", t_back, rect(154, 250, 198, 30, P, LIME, 8) + code_txt(253, 270, '"hello gopher"', 14, LIME)))
el.append(g("fade", t_buf, txt(180, 296, "bufio.Writer: call Flush", 13, LW)))
figs["UnclosedWriter"] = "\n".join(el)

# ---------- 16. A limit on ReadAll ----------
c = 16
lm = window(snip("limit"))
assert output("limit") == ["read small", "<nil>", "body too big", '"pay 1000" <nil>'] and len(lm) == 8
t_keeps, t_never, t_lim, t_noerr, t_extra, t_arrive, t_reject = (T(c, "Read all keeps"), T(c, "A sender who"), T(c, "A limit reader"), T(c, "raises no error"),
                                                                T(c, "allow one byte"), T(c, "If that extra"), T(c, "reject the body"))
el = [code_window(lm, hls=chain([((0,), t_keeps), ((1,), t_lim), ((0, 1), t_extra), ((5, 6, 7), t_arrive)]))]
el.append(g("fade", t_keeps, txt(14, 209, "sender", 12, MUT, anchor="start")))
for i in range(12):
    el.append(code_txt(72 + 22 * i, 210, "a", 15, LW, "middle", "fade", t_keeps + 0.18 * i))
el.append(g("fade", t_never, txt(346, 210, "…", 18, CORAL)))
for i in range(8):
    el.append(g("fade", t_lim + 0.05 * i, rect(33 + 33 * i, 218, 29, 32, LW, rx=6) + code_txt(47.5 + 33 * i, 240, "a", 15, G)))
el.append(g("fade", t_noerr, txt(164, 266, "max = 8 bytes", 12, MUT)))
el.append(g("fade", t_extra, rect(297, 218, 29, 32, "none", CORAL, 6, dash=True)))
el.append(g("pop", t_arrive + 0.3, rect(297, 218, 29, 32, CORAL, rx=6) + code_txt(311.5, 240, "a", 15, INK) + txt(311.5, 266, "+1", 12, CORAL)))
el.append(g("pop", t_reject, rect(60, 272, 240, 26, P, CORAL, 8) + code_txt(180, 290, "len 9 > 8: " + output("limit")[2], 13, CORAL)))
figs["LimitBody"] = "\n".join(el)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
