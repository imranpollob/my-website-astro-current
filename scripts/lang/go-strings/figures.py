"""Generate the go-strings short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/go-strings/figures.py src/components/shorts/figures/go-strings
Code and outputs are read from the checked snippets beside this file. Animation timings come from the
narration's word timings (public/shorts/go-strings/audio/manifest.json); without it, placeholders are used.
"""
import json, os, re, sys

OUT = sys.argv[1]
SLUG = "go-strings"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"


# ---------- checked snippets ----------
def read(*path):
    with open(os.path.join(HERE, *path), encoding="utf-8") as f:
        return f.read()


def snippet(name, kind="run"):
    """The lines of main() between // show and // end, one tab removed."""
    src = read(kind, name, "main.go").split("\n")
    a, b = src.index("\t// show"), src.index("\t// end")
    return [l[1:] for l in src[a + 1:b]]


def out(name):
    return read("run", name, "out.txt").rstrip("\n").split("\n")


WORD = "naïve"
BYTES = list(WORD.encode())
assert out("bytes")[0] == "[" + " ".join(map(str, BYTES)) + "]"
assert out("length") == ["6", "Ã"] and BYTES[2] == 195

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None
if CARDS:
    YAML_LINES = open(os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml"), encoding="utf-8").read().split("\n")


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def body_start(card):
    words = [norm(w) for w in CARDS[card - 1]["text"].split()]
    for l in YAML_LINES:
        if re.match(r"  (- |  )title:", l):
            tw = [norm(w) for w in l.split("title:", 1)[1].split()]
            if words[:len(tw)] == tw:
                return len(tw)
    raise AssertionError(f"no title for card {card}")


_fake = {}


def T(card, phrase, nth=0):
    """Start time of the nth occurrence of phrase in a card's narration body (the cover is card 1)."""
    if not CARDS:
        _fake[card] = _fake.get(card, 0.5) + 0.9
        return _fake[card]
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(body_start(card), len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase, words)
    return c["words"][hits[nth]][0]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;").replace("  ", "\u00a0\u00a0")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def gone(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    assert t_out > t_in, (t_in, t_out)
    return g("out", t_out, g("fade", t_in, inner))


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, code=False):
    a = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=MUT, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600)


def mono(x, y, s, fs=15, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600, True)


def caption(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def rect(x, y, w, h, fill=P, stroke=None, rx=8, sw=2.5, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def box(x, y, w, h, label, fill=LW, ink=G, fs=16):
    return rect(x, y, w, h, fill, rx=6) + mono(x + w / 2, y + h / 2 + fs * 0.36, str(label), fs, ink)


def line(d, color=LIME, w=3, dash=""):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{a}/>'


def cross(x, y, r=8, color=CORAL):
    return line(f"M{x - r} {y - r} l{2 * r} {2 * r} m0 {-2 * r} l{-2 * r} {2 * r}", color, 4)


def tick(x, y, color=LIME):
    return line(f"M{x - 9} {y} l7 7 l12 -15", color, 4)


# ---------- the row of byte boxes for "naïve" ----------
X0, BW, STEP = 22, 46, 54


def bx(i):
    return X0 + i * STEP


def bc(i):
    return bx(i) + BW / 2


def byte(i, y, h=44, fill=LW, ink=G, val=None, fs=16):
    return box(bx(i), y, BW, h, BYTES[i] if val is None else val, fill, ink, fs)


def byte_row(y, h=44, hot=(2, 3)):
    return "".join(byte(i, y, h, LIME if i in hot else LW) for i in range(6))


def indexes(y, color=MUT):
    return "".join(bold(bc(i), y, str(i), 13, color) for i in range(6))


# symbol and the byte boxes it covers
SPANS = [("n", 0, 0), ("a", 1, 1), ("ï", 2, 3), ("v", 4, 4), ("e", 5, 5)]


def span_label(a, b, y, s, color=LW, fs=17):
    """A letter over the boxes it covers, with a bracket under it."""
    x0, x1 = bx(a) + 3, bx(b) + BW - 3
    return mono((x0 + x1) / 2, y, s, fs, color) + line(f"M{x0:g} {y + 11} v-4 H{x1:g} v4", color, 2)


# ---------- code windows ----------
KWS = r"\b(?:for|range|var|func|if|return)\b"


def code_window(lines, y0=6, lh=21, fs=13, hls=(), d0=0.2):
    """lines: Go source lines (tab indented). hls: (line index, time in, time out or None)."""
    h = len(lines) * lh + 30
    res = [rect(8, y0, 344, h, P, MID, 12, 2),
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']
    top = y0 + 39
    for i, t_in, t_out in hls:
        r = rect(14, top + i * lh - 15, 332, lh - 1, MID, rx=4)
        res.append(gone(t_in, t_out, r) if t_out is not None else g("fade", t_in, r))
    for i, raw in enumerate(lines):
        ind = len(raw) - len(raw.lstrip("\t"))
        s = raw.strip()
        assert 22 + 16 * ind + 0.6 * fs * len(s) <= 346, s
        spans = ""
        for tok in re.split(f"(\"(?:[^\"\\\\]|\\\\.)*\"|'[^']*'|{KWS})", s):
            if tok:
                col = MUT if tok[0] in "\"'" else (LIME if re.fullmatch(KWS, tok) else LW)
                spans += f'<tspan fill="{col}">{esc(tok)}</tspan>'
        res.append(f'<text class="fade code" style="--d:{d0 + 0.09 * i:.2f}s" x="{22 + 16 * ind}" y="{top + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(res)


figs = {}

# ---------- 1. cover: five letters over six boxes ----------
el = [g("fade", 0.1, mono(180, 40, 's := "naïve"', 20, LIME))]
for k, (ch, a, b) in enumerate(SPANS):
    wide = a != b
    el.append(g("up", 0.3 + 0.12 * k, box(bx(a), 70, bx(b) + BW - bx(a), 62, ch, LIME if wide else LW, G, 30)))
for i in range(6):
    el.append(g("pop", 1.0 + 0.1 * i, byte(i, 168, 52, LIME if i in (2, 3) else LW)))
el.append(g("fade", 1.7, "".join(line(f"M{bc(i):g} 138 V162", LIME if i in (2, 3) else MUT, 2.5) for i in range(6))))
el.append(caption("5 letters, 6 bytes", 2.0, y=264, fs=20))
figs["Cover"] = "\n".join(el)

# ---------- 2. puzzle ----------
c = 2
t_five, t_len, t_third, t_what = T(c, "five letters"), T(c, "asks for its length"), T(c, "third item"), T(c, "What will")
el = [code_window(snippet("length"), y0=6)]
for k, ch in enumerate(WORD):
    x = 30 + k * 62
    el.append(g("up", 0.5 + 0.1 * k, box(x, 122, 52, 46, ch, LW, G, 22)))
    el.append(g("pop", t_five + 0.14 * k, bold(x + 26, 188, str(k + 1), 14, LIME)))
el.append(g("up", t_len, rect(16, 204, 158, 44, P, LIME) + mono(95, 232, "len(s)  →  ?", 15)))
el.append(g("up", t_third, rect(186, 204, 158, 44, P, LIME) + mono(265, 232, "s[2]  →  ?", 15)))
el.append(caption("What will it print?", t_what, y=280))
figs["Puzzle"] = "\n".join(el)

# ---------- 4. a locked row ----------
c = 4
t_byte, t_row, t_glass, t_read, t_change, t_stop, t_len = (T(c, "A byte is"), T(c, "A string is"), T(c, "behind glass"), T(c, "read any box"),
                                                           T(c, "cannot change"), T(c, "compiler stops"), T(c, "Its length"))
msg = read("fail", "assign", "err.txt").strip()
cut = msg.index("nor ")
assert read("fail", "assign", "main.go").count("s[0] = 'N'") == 1
el = [g("fade", t_byte, bold(180, 72, "one byte: a number from 0 to 255", 13, MUT))]
for i in range(6):
    el.append(g("pop", t_row + 0.1 * i, byte(i, 92, 46)))
el.append(g("fade", t_row + 0.6, indexes(158)))
el.append(g("fade", t_glass, rect(12, 84, 336, 62, "none", MUT, 12, 2.5) + bold(346, 176, "read only", 13, MUT, "end")))
el.append(gone(t_read, t_change - 0.05, rect(bx(1) - 4, 88, BW + 8, 54, "none", LIME, 8, 4) + mono(180, 188, "s[1]  →  97", 15, LIME)))
el.append(g("fade", t_change, g("shake", t_change + 0.3, rect(16, 14, 150, 38, CORAL) + mono(91, 39, "s[0] = 'N'", 16, INK))))
el.append(g("fade", t_change + 0.5, line(f"M{bc(0):g} 56 V78", CORAL, 3) + cross(bc(0), 86, 9)))
el.append(g("up", t_stop, rect(8, 196, 344, 52, P, CORAL) + mono(180, 218, msg[:cut].strip(), 13, CORAL) + mono(180, 237, msg[cut:], 13, CORAL)))
el.append(g("fade", t_len, line(f"M{bx(0):g} 256 v6 H{bx(5) + BW:g} v-6", LIME, 2.5)) + g("pop", t_len + 0.3, mono(180, 284, "len(s) = 6 boxes", 16, LIME)))
figs["LockedRow"] = "\n".join(el)

# ---------- 5. one to four bytes ----------
c = 5
rows = {}
for l in out("bytes")[1:]:
    sym, n, rest = l.split(" ", 2)
    vals = rest.strip("[]").split()
    assert len(vals) == int(n)
    rows[sym] = vals
times = [T(c, "plain English letter"), T(c, "with two dots"), T(c, "euro sign"), T(c, "globe emoji")]
t_five = T(c, "five letters")
el = [g("fade", 0.3, bold(14, 20, "symbol", 13, MUT, "start") + bold(84, 20, "its bytes in UTF-8", 13, MUT, "start"))]
for k, (sym, vals) in enumerate(rows.items()):
    y = 32 + k * 56
    el.append(g("up", times[k], box(14, y, 46, 44, sym, P, LW, 22) + line(f"M66 {y + 22} h10 m-5 -5 l5 5 l-5 5", MUT, 2)))
    for j, v in enumerate(vals):
        el.append(g("pop", times[k] + 0.35 + 0.18 * j, box(84 + j * 50, y, 46, 44, v, LIME if len(vals) > 1 else LW, G, 15)))
    el.append(g("fade", times[k] + 0.5, bold(346, y + 27, f"{len(vals)} byte" + ("s" if len(vals) > 1 else ""), 13, LW, "end")))
el.append(caption('"naïve": 5 letters, 6 bytes', t_five, y=282))
figs["UtfBytes"] = "\n".join(el)

# ---------- 6. a rune is a number ----------
c = 6
t_num, t_rune, t_int, t_239, t_pack, t_count, t_five, t_several = (T(c, "gives symbols numbers"), T(c, "calls one a rune"), T(c, "thirty-two bit"),
                                                                  T(c, "two hundred thirty-nine"), T(c, "packed into two bytes"), T(c, "So naïve has"),
                                                                  T(c, "five runes"), T(c, "take several"))
assert out("rune") == ["239", "ï int32", "5", "2"]
assert all(x in read("run", "rune", "main.go") for x in ("r := 'ï'", "utf8.RuneCountInString(s)", "\\u0300"))
el = [g("up", 0.3, mono(62, 26, "r := 'ï'", 15, LIME) + box(32, 40, 60, 60, "ï", LW, G, 32))]
el.append(g("fade", t_num, line("M102 70 H142 m-8 -7 l8 7 l-8 7", MUT, 2.5) + rect(154, 40, 184, 60, P, LIME)))
el.append(g("pop", t_239, mono(246, 82, "239", 32, LIME)))
el.append(g("fade", t_rune, bold(246, 28, "rune = code point", 14, LW)))
el.append(g("fade", t_int, bold(246, 118, "type int32", 13, MUT)))
el.append(g("fade", t_pack, line("M180 106 V130 m-7 -8 l7 8 l7 -8", MUT, 2.5) + bold(62, 164, "UTF-8", 14, LW)))
for j, v in enumerate(BYTES[2:4]):
    el.append(g("pop", t_pack + 0.3 + 0.2 * j, box(130 + j * 54, 136, 46, 44, v, LIME, G)))
el.append(g("fade", t_pack + 0.7, bold(292, 164, "2 bytes", 13, MUT)))
el.append(g("up", t_count, rect(8, 198, 344, 40) + mono(20, 223, "utf8.RuneCountInString(s)", 13, LW, "start")))
el.append(g("pop", t_five, mono(330, 224, "5", 20, LIME, "end")))
el.append(g("up", t_several, rect(8, 248, 344, 44, P, MUT) + mono(22, 275, "a + U+0300  shows as  à", 13, LW, "start") + bold(340, 275, "2 runes", 14, CORAL, "end")))
figs["RuneNumber"] = "\n".join(el)

# ---------- 7. indexing gives a byte ----------
c = 7
code = snippet("index")
assert out("index") == ["195", "Ã"]
t_pick, t_pos, t_num, t_half, t_turn, t_cap, t_torn = (T(c, "pick one box"), T(c, "Position two"), T(c, "one hundred ninety-five"), T(c, "first half"),
                                                       T(c, "Turn that lone"), T(c, "capital A"), T(c, "torn ticket"))
el = [code_window(code, y0=6, hls=[(0, t_pos, t_num), (1, t_num, t_turn), (2, t_turn, None)])]
el.append(g("fade", 0.4, "".join(span_label(a, b, 124, ch) for ch, a, b in SPANS)))
el.append(g("up", 0.5, byte_row(142, hot=()) + indexes(204)))
el.append(g("fade", t_pick, rect(bx(2) - 4, 138, BW + 8, 52, "none", LIME, 8, 4)))
el.append(g("pop", t_pos, byte(2, 142, fill=LIME)))
el.append(g("fade", t_half, rect(bx(3) - 2, 140, BW + 4, 48, G, rx=6) + rect(bx(3), 142, BW, 44, "none", CORAL, 6, 2.5, True) + bold(bc(3), 169, "?", 18, CORAL)))
el.append(g("up", t_num, rect(16, 216, 158, 42, P, LIME) + mono(95, 243, "b  →  195", 16)))
el.append(g("up", t_turn, rect(186, 216, 158, 42, P, CORAL) + mono(236, 243, "string(b) →", 13)))
el.append(g("pop", t_cap, mono(314, 246, "Ã", 24, CORAL)))
el.append(caption("One byte is only half of ï.", t_torn, y=284, color=CORAL))
figs["IndexByte"] = "\n".join(el)

# ---------- 8. the range walk ----------
c = 8
code = snippet("range")
t_on, t0, t1, t2, t_hand, t4, t_skip, t5 = (T(c, "gives you each rune"), T(c, "Box zero"), T(c, "Box one"), T(c, "At box two"), T(c, "hands you"),
                                            T(c, "jumps to box four"), T(c, "skipping three"), T(c, "Box five"))
starts = [0, 1, 2, 4, 5]
at = [t0, t1, t2, t4, t5]
got = [t0 + 0.5, t1 + 0.5, t_hand, t4 + 0.6, t5 + 0.5]
assert all(got[k] < at[k + 1] for k in range(4)), (got, at)
assert out("range") == [f"{i} {ch}" for i, ch in zip(starts, WORD)]
hl = []
for k in range(5):
    hl.append((0, at[k], got[k]))
    hl.append((1, got[k], at[k + 1] - 0.05 if k < 4 else None))
el = [code_window(code, y0=6, hls=hl)]
el.append(byte_row(148, hot=()) + indexes(208))
for k, (ch, a, b) in enumerate(SPANS):
    # the boxes being read, then the decoded rune above them
    r = rect(bx(a) - 4, 144, bx(b) + BW - bx(a) + 8, 52, "none", LIME, 8, 4)
    el.append(gone(at[k], at[k + 1] - 0.05, r) if k < 4 else g("fade", at[k], r))
    el.append(g("pop", got[k], span_label(a, b, 130, ch, LIME)))
ptr = f'<path d="M{bc(5):g} 214 l-8 12 h16 z" fill="{LIME}"/>' + mono(bc(5), 240, "i", 14, LIME)
for k in range(4, 0, -1):
    ptr = g("move", at[k], ptr, f";--dx:{(starts[k - 1] - starts[k]) * STEP}px")
el.append(g("fade", at[0], ptr))
el.append(g("fade", t_skip, cross(bc(3), 203, 7)))
el.append(g("fade", t_on, bold(14, 266, "output", 13, MUT, "start")))
for k, l in enumerate(out("range")):
    x = 74 + k * 55
    el.append(g("pop", got[k] + 0.15, rect(x, 252, 50, 30, P, LIME, 6, 2) + mono(x + 25, 272, l, 15)))
figs["RangeWalk"] = "\n".join(el)

# ---------- 9. slicing in the middle ----------
c = 9
code = snippet("slice")
t_bytes, t_three, t_inside, t_broken, t_four, t_clean, t_warn = (T(c, "counts in bytes"), T(c, "after three boxes"), T(c, "lands inside"), T(c, "broken byte"),
                                                                 T(c, "Stop after four"), T(c, "is clean"), T(c, "not warn"))
bad, good = out("slice")[:2]
el = [code_window(code, y0=4, lh=20, hls=[(0, t_three, t_four), (1, t_four, None)])]
el.append(g("fade", 0.4, "".join(span_label(a, b, 134, ch) for ch, a, b in SPANS)))
el.append(g("up", 0.5, byte_row(152, 40)) + g("fade", t_bytes, indexes(208)))
el.append(g("drop", t_three, g("fade", t_three, line(f"M{bx(3) - 4} 140 V212", CORAL, 4, "6 5"))))
el.append(gone(t_inside, t_four, rect(bx(2) - 4, 148, bx(3) + BW - bx(2) + 8, 48, "none", CORAL, 8, 4)))
el.append(g("up", t_broken, rect(16, 222, 328, 30, P, CORAL, 6, 2) + mono(30, 242, "s[:3]  →", 14, LW, "start") + mono(330, 242, bad, 16, CORAL, "end")))
el.append(g("fade", t_four, line(f"M{bx(4) - 4} 140 V212", LIME, 4)))
el.append(g("up", t_clean, rect(16, 260, 328, 30, P, LIME, 6, 2) + mono(30, 280, "s[:4]  →", 14, LW, "start") + mono(330, 280, good, 16, LIME, "end")))
figs["SliceCut"] = "\n".join(el)

# ---------- 10. a byte slice is a copy ----------
c = 10
code = snippet("copy")
t_conv, t_own, t_change, t_stays = T(c, "convert it first"), T(c, "its own row"), T(c, "Change the first box"), T(c, "string stays")
assert out("copy") == ["naïve", "Naïve"]
el = [code_window(code, y0=4, lh=19, hls=[(1, t_conv, t_change), (2, t_change, t_stays), (3, t_stays, None)])]
el.append(g("up", 0.5, bold(22, 148, "s: the string", 13, MUT, "start") + byte_row(154, 40, hot=())))
copy = byte_row(226, 40, hot=())
el.append(g("fade", t_own, g("move", t_own, copy, ";--dy:-72px")))
el.append(g("fade", t_own + 0.5, bold(22, 218, "b: your own copy", 13, LIME, "start")))
el.append(g("pop", t_change + 0.2, byte(0, 226, 40, LIME, G, val=ord("N")) + rect(bx(0) - 4, 222, BW + 8, 48, "none", LIME, 8, 3)))
el.append(g("fade", t_stays, mono(338, 148, "prints naïve", 14, LW, "end")))
el.append(g("fade", t_stays + 0.6, mono(338, 218, "prints Naïve", 14, LIME, "end")))
el.append(caption("Two rows, two separate things.", t_stays + 1.0, y=290, fs=14))
figs["ByteCopy"] = "\n".join(el)

# ---------- 11. a rune slice ----------
c = 11
code = snippet("runes")
t_slice, t_one, t_len, t_pos, t_swap, t_back, t_word, t_orig = (T(c, "rune slice"), T(c, "exactly one box"), T(c, "length is five"), T(c, "position two"),
                                                                T(c, "Swap in"), T(c, "convert back"), T(c, "get the word"), T(c, "original never"))
assert out("runes") == ["5", "naive", "naïve"]
RX = [30 + k * 62 for k in range(5)]
el = [code_window(code, y0=4, lh=19, hls=[(0, t_slice, t_len), (1, t_len, t_swap), (2, t_swap, t_back), (3, t_back, t_orig), (4, t_orig, None)])]
el.append(g("up", 0.4, byte_row(142, 30)))
for k, (ch, a, b) in enumerate(SPANS):
    mid = (bx(a) + bx(b) + BW) / 2
    el.append(g("fade", t_one + 0.12 * k, line(f"M{mid:g} 175 L{RX[k] + 26:g} 196", LIME if a != b else MUT, 2)))
    if k != 2:
        el.append(g("pop", t_slice + 0.12 * k, box(RX[k], 200, 52, 40, ch, LW, G, 20)))
el.append(gone(t_slice + 0.24, t_swap, box(RX[2], 200, 52, 40, "ï", LIME, G, 20)))
el.append(g("pop", t_swap + 0.05, box(RX[2], 200, 52, 40, "i", LIME, G, 20)))
el.append(g("fade", t_slice + 0.7, "".join(bold(RX[k] + 26, 256, str(k), 13, MUT) for k in range(5))))
el.append(g("fade", t_pos, rect(RX[2] - 4, 196, 60, 48, "none", LIME, 8, 3)))
el.append(gone(t_len, t_back - 0.05, mono(180, 284, "len(r)  →  5", 16, LIME)))
el.append(gone(t_word, t_orig - 0.05, mono(180, 284, "string(r)  →  naive", 16, LIME)))
el.append(g("fade", t_orig, rect(16, 138, 328, 38, "none", LIME, 8, 2.5) + mono(180, 284, "s is still naïve", 16, LW)))
figs["RuneSlice"] = "\n".join(el)

# ---------- 12. plus in a loop ----------
c = 12
code = snippet("plus")
assert out("plus") == ["goisfun"]
t_add, t_new, t_old, t_piece, t_loop, t_again, t_page = (T(c, "adding to one"), T(c, "brand new string"), T(c, "old text is copied"), T(c, "the new piece"),
                                                        T(c, "in a loop"), T(c, "copied again and"), T(c, "rewriting a whole"))
assert t_add + 0.4 < t_new < t_old < t_piece < t_loop < t_again
CW, CS, CX = 27, 31, 62


def chars(s, y, lo, hi, fill, ink=G):
    return "".join(box(CX + i * CS, y, CW, 30, s[i], fill, ink, 15) for i in range(lo, hi))


Y1, Y2, Y3 = 164, 204, 244
hl = [(3, t_add, None)]
el = [code_window(code, y0=4, lh=19, hls=hl)]
el.append(g("fade", t_add, bold(14, Y1 + 20, "turn 1", 13, MUT, "start") + chars("go", Y1, 0, 2, LW)))
el.append(g("fade", t_new, bold(14, Y2 + 20, "turn 2", 13, MUT, "start") + "".join(rect(CX + i * CS + 1.5, Y2 + 1.5, CW - 3, 27, "none", MUT, 5, 1.5, True) for i in range(4))))
el.append(g("fade", t_old, g("move", t_old, chars("go", Y2, 0, 2, CORAL, INK), f";--dy:{Y1 - Y2}px")))
el.append(g("pop", t_piece, chars("gois", Y2, 2, 4, LIME)))
el.append(g("fade", t_loop, bold(14, Y3 + 20, "turn 3", 13, MUT, "start") + "".join(rect(CX + i * CS + 1.5, Y3 + 1.5, CW - 3, 27, "none", MUT, 5, 1.5, True) for i in range(7))))
el.append(g("fade", t_loop + 0.5, g("move", t_loop + 0.5, chars("gois", Y3, 0, 4, CORAL, INK), f";--dy:{Y2 - Y3}px")))
el.append(g("pop", t_loop + 1.2, chars("goisfun", Y3, 4, 7, LIME)))
el.append(g("fade", t_again + 0.2, bold(346, Y1 + 20, "copied: 0", 13, MUT, "end") + bold(346, Y2 + 20, "copied: 2", 13, CORAL, "end")))
el.append(g("fade", t_again + 0.5, bold(346, Y3 + 20, "copied: 4", 13, CORAL, "end")))
el.append(g("fade", t_page, bold(14, 292, "red boxes are old letters, copied", 13, CORAL, "start")))
figs["PlusLoop"] = "\n".join(el)

# ---------- 13. strings.Builder ----------
c = 13
code = snippet("builder")
assert out("builder") == ["goisfun"]
t_has, t_write, t_note, t_ask, t_min, t_empty, t_never = (T(c, "has a Builder"), T(c, "write each piece"), T(c, "adding lines"), T(c, "Ask for the string"),
                                                          T(c, "minimum"), T(c, "empty Builder"), T(c, "Never copy"))
hl = [(0, t_has, t_write), (2, t_write, t_ask), (4, t_ask, None)]
el = [code_window(code, y0=4, lh=19, hls=hl)]
SX = [28 + i * 44 for i in range(7)]
el.append(g("up", 0.5, rect(14, 164, 332, 62, P, LIME) + bold(22, 157, "b: one growing buffer", 13, LW, "start")
            + "".join(rect(x, 176, 40, 38, "none", MID, 6, 2, True) for x in SX)))
pieces = [("go", 0), ("is", 2), ("fun", 4)]
step = max(0.45, (t_ask - t_write - 0.6) / 3)
for k, (piece, start) in enumerate(pieces):
    t = t_write + 0.2 + k * step
    el.append(g("fade", t, g("drop", t, "".join(box(SX[start + j], 176, 40, 38, ch, LIME if k % 2 == 0 else LW, G, 17) for j, ch in enumerate(piece)))))
el.append(g("up", t_ask, rect(40, 236, 280, 34, P, LIME, 8, 2) + mono(180, 258, 'b.String()  →  "goisfun"', 14)))
el.append(gone(t_empty, t_never - 0.05, bold(180, 290, "a new, empty Builder is ready", 14, LIME)))
el.append(g("fade", t_never, bold(180, 290, "do not copy a Builder you wrote to", 14, CORAL)))
figs["Builder"] = "\n".join(el)

# ---------- 14. everyday strings functions ----------
c = 14
code = "\n".join(snippet("stdlib"))
res = out("stdlib")
assert res == ["[go rust zig] 3", "go + rust + zig", "true", "GO,RUST,ZIG"]
t_trim, t_split, t_join, t_cont, t_up, t_old = (T(c, "Trim space"), T(c, "Split breaks"), T(c, "Join glues"), T(c, "Contains answers"),
                                                T(c, "To upper"), T(c, "old text stays"))
rows = [('s := "  go,rust,zig "', None, 0.3), ("t := strings.TrimSpace(s)", '"go,rust,zig"', t_trim), ('p := strings.Split(t, ",")', None, t_split),
        ('strings.Join(p, " + ")', res[1], t_join), ('strings.Contains(t, "rust")', res[2], t_cont), ("strings.ToUpper(t)", res[3], t_up)]
el = []
for k, (src, val, t) in enumerate(rows):
    assert src in code, src
    y = 8 + k * 46
    el.append(g("up", t, rect(8, y, 344, 40, P) + mono(18, y + 25, src, 13, LW, "start")))
    if val:
        el.append(g("pop", t + 0.45, mono(342, y + 25, val, 13, LIME, "end")))
# the input has blanks at both ends; the split pieces are three boxes
el.append(g("fade", 0.8, bold(342, 33, "blanks at both ends", 13, CORAL, "end")))
for k, w in enumerate(["go", "rust", "zig"]):
    el.append(g("pop", t_split + 0.45 + 0.15 * k, box(230 + k * 37, 106, 35, 28, w, LIME, G, 13)))
el.append(g("fade", t_old, rect(6, 6, 348, 44, "none", LIME, 10, 2)))
figs["DailyChores"] = "\n".join(el)

# ---------- 15. the first letter trap ----------
c = 15
code = snippet("capital-bad")
ec = list("éclair".encode())
assert ec[:2] == [195, 169] and len(ec) == 7
bad = out("capital-bad")[0].strip('"')
assert bad == "\ufffd\\xa9clair"
t_want, t_take, t_half, t_upper, t_junk = T(c, "want to capitalise"), T(c, "Taking the first byte"), T(c, "half of its"), T(c, "Upper casing"), T(c, "printed word")
el = [code_window(code, y0=4, lh=20, hls=[(1, t_take, t_junk), (3, t_junk, None)])]


def ex(i):
    return 22 + i * 46


el.append(g("fade", t_want, mono((ex(0) + ex(1) + 40) / 2, 134, "é", 18, LIME) + line(f"M{ex(0) + 3} 145 v-4 H{ex(1) + 37} v4", LIME, 2)
            + "".join(mono(ex(i + 2) + 20, 134, ch, 18, LW) for i, ch in enumerate("clair"))))
el.append(g("up", 0.5, "".join(box(ex(i), 150, 40, 42, v, LIME if i < 2 else LW, G, 14) for i, v in enumerate(ec))))
el.append(g("fade", t_take, rect(ex(0) - 4, 146, 48, 50, "none", CORAL, 8, 4) + bold(ex(0) + 20, 214, "name[:1]", 13, CORAL)))
el.append(g("fade", t_half, bold(78, 214, "only half of é", 13, CORAL, "start")))
el.append(g("fade", t_upper, g("shake", t_upper + 0.2, box(ex(0), 150, 40, 42, "\ufffd", CORAL, INK, 18))))
el.append(g("fade", t_junk, bold(180, 232, "prints", 13, MUT)))
el.append(g("pop", t_junk, rect(70, 240, 220, 46, P, CORAL) + mono(180, 271, bad, 24, CORAL)))
figs["CapitalBad"] = "\n".join(el)

# ---------- 16. the fix ----------
c = 16
code = snippet("capital-good")
assert out("capital-good") == ["Éclair"]
t_conv, t_fill, t_cap, t_back, t_clean, t_reach = (T(c, "to runes"), T(c, "fills one box"), T(c, "Capitalise that"), T(c, "Convert back"),
                                                   T(c, "clean capital"), T(c, "Reach for runes"))
el = [code_window(code, y0=6, hls=[(0, t_conv, t_cap), (1, t_cap, t_back), (2, t_back, None)])]
for i, ch in enumerate("éclair"):
    if i:
        el.append(g("pop", t_conv + 0.1 * i, box(22 + i * 54, 138, 46, 46, ch, LW, G, 22)))
el.append(gone(t_conv, t_cap + 0.3, box(22, 138, 46, 46, "é", LIME, G, 22)))
el.append(g("fade", t_fill, rect(18, 134, 54, 54, "none", LIME, 8, 4) + bold(45, 208, "one rune", 13, LIME)))
el.append(g("pop", t_cap + 0.35, box(22, 138, 46, 46, "É", LIME, G, 22)))
el.append(g("fade", t_back, line("M180 196 V220 m-7 -8 l7 8 l7 -8", MUT, 2.5)))
el.append(g("pop", t_clean, rect(70, 228, 220, 50, P, LIME) + mono(170, 262, "Éclair", 26, LIME) + tick(262, 253)))
figs["CapitalFix"] = "\n".join(el)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    body = "\n".join(l for l in body.split("\n") if l.strip())
    with open(os.path.join(OUT, f"{name}.astro"), "w", encoding="utf-8") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures", "(narration timings)" if CARDS else "(placeholder timings)")
