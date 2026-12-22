"""Generate the go-embedding short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/go-embedding/figures.py src/components/shorts/figures/go-embedding [draft.yaml]

Code on the cards is sliced from the checked programs (the lines between `// show` and `// end`),
and outputs and errors are read from their out.txt, err.txt and stderr.txt. Animation timings come from
the narration's word timings (public/shorts/go-embedding/audio/manifest.json). Before the first
narration, pass a draft YAML to get rough placeholder timings.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SLUG = "go-embedding"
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


KWS = {"func", "return", "var", "type", "struct", "interface"}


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


def _snip_file(path, tag):
    lines = read(path).split("\n")
    start = next(i for i, l in enumerate(lines) if l.strip() == ("// show " + tag).strip())
    end = next(i for i in range(start + 1, len(lines)) if lines[i].strip() == "// end")
    bodyl = [l for l in lines[start + 1:end] if l.strip()]
    cut = min(len(l) - len(l.lstrip("\t")) for l in bodyl)
    return [l[cut:] for l in bodyl]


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


figs = {}

# ---------- 1. Cover: a part inside, reachable from outside ----------
assert output("badge") == ["admin", "member", "Ana: member"]
figs["Cover"] = "\n".join([
    g("pop", 0.3, pill(120, 14, 120, 34, "a.Badge()", LW, G, 15)),
    g("up", 0.5, box(28, 76, 304, 188, "Admin")),
    g("pop", 1.0, box(64, 112, 232, 132, "User", LW, MID)),
    g("pop", 1.4, code_txt(104, 176, "Name", 15, MUT) + pill(146, 154, 118, 34, '"Ana"', LW, G, 16)),
    g("pop", 1.7, pill(104, 200, 152, 32, "Badge()", LIME, G, 15)),
    arrow(180, 50, 180, 110, 2.0, LIME, 4),
    caption("A part inside, used from outside.", 2.6, y=290),
])

# ---------- 2. The puzzle ----------
c = 2
hook = snip("badge", "badge") + snip("badge", "admin")
assert len(hook) == 7
t_user, t_badge, t_admin, t_own, t_ask, t_what = (T(c, "A user has"), T(c, "Its badge method"), T(c, "An admin holds"),
                                                  T(c, "has its own"), T(c, "Now we ask"), T(c, "What prints"))
figs["BorrowedBadge"] = "\n".join([
    code_window(hook, hls=chain([((0, 1, 2), t_badge), ((3,), t_admin), ((4, 5, 6), t_own)])),
    g("pop", t_user + 0.8, pill(8, 180, 168, 30, 'User: "member"', P, LW, 13, MID)),
    g("pop", t_own + 1.0, pill(184, 180, 168, 30, 'Admin: "admin"', P, LIME, 13, LIME)),
    g("up", t_ask, panel(24, 222, 312, 42, P, MID) + code_txt(92, 249, "a.Badge()", 15, LW)
      + txt(174, 249, "prints", 13, MUT)),
    g("pop", t_what, code_txt(262, 252, "?", 26, CORAL)),
    caption("Which role does the badge show?", t_what + 0.4, y=290),
])

# ---------- 4. Embedding: a type with no field name ----------
c = 4
emb = snip("fields", "types")
assert len(emb) == 5
t_usual, t_only, t_holds, t_level, t_still, t_name = (T(c, "Usually a field"), T(c, "Write only the"), T(c, "The admin now"),
                                                      T(c, "next to its"), T(c, "The field still"), T(c, "It is the name"))
figs["EmbedField"] = "\n".join([
    code_window(emb, hls=chain([((3,), t_usual), ((2,), t_only)])),
    gone(t_usual + 0.2, t_only, txt(200, 111, "name and type", 12, LIME, "start")),
    g("fade", t_only, txt(200, 92, "type only: embedded", 12, LIME, "start")),
    g("up", t_holds, box(16, 148, 328, 114, "Admin")),
    g("fade", t_holds + 0.5, g("move", t_holds + 0.5, box(30, 176, 196, 74, "User", LW, MID)
                               + code_txt(68, 223, "Name", 13, MUT) + pill(100, 204, 104, 30, '"Ana"', LW, G, 14), ";--dy:-70px")),
    g("pop", t_level, rect(240, 176, 90, 74, MID, MUT, 12, sw=2) + code_txt(285, 196, "Level", 13, MUT) + code_txt(285, 232, "2", 20, LW)),
    g("pop", t_name, pill(152, 162, 68, 24, "a.User", LIME, G, 13)),
    caption("The type name is the field name.", t_name + 0.6, y=290),
])

# ---------- 5. Promoted fields ----------
c = 5
fl = snip("fields", "make") + snip("fields", "use")
assert len(fl) == 4 and output("fields") == ["Ana Ana", "Bo"]
t_read, t_short, t_one, t_change, t_long, t_since = (T(c, "You can read"), T(c, "That is short"), T(c, "It is one"),
                                                     T(c, "Change it the"), T(c, "and the long"), T(c, "Since Go"))
figs["PromotedFields"] = "\n".join([
    code_window(fl, hls=chain([((1,), t_read), ((2,), t_change), ((3,), t_long), ((0,), t_since)])),
    g("fade", 0.4, box(8, 130, 344, 112, "Admin") + rect(126, 150, 108, 82, MID, LW, 12) + code_txt(180, 169, "User.Name", 13, LW)),
    g("fade", 0.4, rect(140, 184, 80, 36, LW, rx=8)),
    swap(180, 208, [('"Ana"', 0.5, G), ('"Bo"', t_change + 0.5, G)], fs=17),
    g("fade", t_read, code_txt(54, 207, "a.Name", 14, LIME)),
    arrow(86, 202, 138, 202, t_read + 0.3, LIME, 4),
    g("fade", t_short, code_txt(298, 225, "a.User.Name", 13, LW)),
    arrow(298, 202, 222, 202, t_short + 0.3, LW, 3),
    gone(t_one, t_one + 1.6, rect(136, 180, 88, 44, "none", CORAL, 10, sw=3)),
    g("pop", t_short + 1.0, pill(40, 252, 130, 30, output("fields")[0], P, LW, 14, MID)),
    g("pop", t_long + 0.6, pill(190, 252, 130, 30, output("fields")[1], P, LIME, 14, LIME)),
    g("fade", t_since, txt(180, 297, "Go 1.27: set Name while you build", 12, LIME)),
])

# ---------- 6. Promoted methods, and interfaces ----------
c = 6
sat = snip("satisfy", "iface") + snip("satisfy", "use")
assert len(sat) == 5 and output("satisfy")[0] == "Ana: member"
t_never, t_yet, t_think, t_ask, t_goes, t_count, t_fits, t_anything = (
    T(c, "The admin never"), T(c, "yet it has"), T(c, "Think of a"), T(c, "You ask there"), T(c, "and your request"),
    T(c, "Part ten showed"), T(c, "So an admin"), T(c, "that asks for"))
figs["PromotedMethods"] = "\n".join([
    g("up", 0.3, box(128, 8, 224, 136, "Admin")),
    g("pop", 0.7, box(226, 46, 114, 84, "User", LW, MID) + pill(236, 76, 94, 32, "Badge()", LW, G, 13)),
    g("fade", t_never, txt(177, 46, "writes no", 12, MUT) + code_txt(177, 62, "Badge", 13, MUT)),
    g("pop", t_yet, rect(136, 76, 82, 32, "none", LIME, 8, dash=True, sw=2) + code_txt(177, 97, "Badge()", 13, LIME)),
    g("fade", t_think, txt(177, 132, "front desk", 12, LIME)),
    g("pop", t_ask, pill(8, 76, 96, 32, "a.Badge()", LW, G, 13)),
    arrow(104, 92, 134, 92, t_ask + 0.3, LIME, 4),
    arrow(218, 92, 236, 92, t_goes + 0.4, LIME, 4),
    g("pop", t_goes + 1.0, code_txt(64, 132, output("satisfy")[0], 14, LIME)),
    window(sat, 154, d0=t_count, hls=chain([((0, 1, 2), t_count + 0.4), ((3,), t_fits), ((4,), t_anything)])),
    g("pop", t_fits + 0.6, txt(300, 250, "Admin fits \u2713", 13, LIME)),
    g("pop", t_anything + 0.8, pill(228, 254, 112, 24, output("satisfy")[0], G, LIME, 13, LIME)),
])

# ---------- 7. Has a, not is a ----------
c = 7
greet = snipf("notauser", "greet") + snipf("notauser", "call")
assert len(greet) == 4 and output("pasinner") == ["hi Ana"]
fix = snip("pasinner", "call")
assert fix == ["greet(a.User)"]
msg = wrap(err("notauser"), "type Admin", "argument")
t_comp, t_not, t_func, t_compile, t_pass, t_works = (T(c, "This is composition"), T(c, "It is not"), T(c, "A function that"),
                                                     T(c, "The program does"), T(c, "Pass the user"), T(c, "and it works"))
ADM = box(14, 130, 140, 66, "Admin") + rect(62, 154, 84, 34, MID, LW, 8) + code_txt(104, 176, "User", 13, LW)
figs["HasNotIs"] = "\n".join([
    code_window(greet, hls=chain([((0, 1, 2), t_func), ((3,), t_func + 1.4)]), bad=(3,)),
    g("fade", t_comp, rect(236, 134, 108, 58, "none", MUT, 10, dash=True) + txt(290, 150, "wants a", 12, MUT)),
    g("fade", t_comp, code_txt(290, 176, "User", 15, MUT)),
    g("out", t_pass, g("pop", 0.6, ADM)),
    g("pop", t_not, txt(196, 168, "is not", 13, CORAL)),
    gone(t_func + 1.6, t_pass, g("shake", t_func + 1.6, cross(227, 173, CORAL, 22))),
    gone(t_compile, t_pass, panel(8, 208, 344, 66, P, CORAL) + "".join(code_txt(180, 229 + 17 * i, m, 13, CORAL) for i, m in enumerate(msg))),
    g("fade", t_pass + 0.1, box(14, 130, 140, 66, "Admin") + rect(62, 154, 84, 34, "none", MID, 8, dash=True)),
    g("fade", t_pass + 0.2, g("move", t_pass + 0.2, rect(248, 154, 84, 34, LW, rx=8) + code_txt(290, 176, "User", 13, G), ";--dx:-186px")),
    g("up", t_pass + 0.4, panel(8, 212, 204, 40, P, LIME) + code_txt(110, 237, fix[0], 14, LW)),
    g("pop", t_works, pill(228, 212, 124, 40, output("pasinner")[0], P, LIME, 16, LIME)),
    caption("An admin has a user.", t_works + 0.5, y=286),
])

# ---------- 8. Your own method wins ----------
c = 8
own = snip("badge", "user")[1:] + snip("badge", "admin")[1:] + snip("badge", "calls")[:2]
assert len(own) == 8 and own[6] == "fmt.Println(a.Role())"
t_both, t_picks, t_so, t_hidden, t_through, t_still = (T(c, "User and admin"), T(c, "Go picks the"), T(c, "So an admin"),
                                                       T(c, "The inner one"), T(c, "Go through the"), T(c, "and it still"))
figs["OwnMethodWins"] = "\n".join([
    code_window(own, hls=chain([((0, 1, 2, 3, 4, 5), t_both), ((3, 4, 5), t_picks), ((6,), t_so), ((0, 1, 2), t_hidden), ((7,), t_through)])),
    g("up", t_both, panel(8, 200, 250, 36, P, LIME) + txt(18, 223, "surface", 12, MUT, "start") + code_txt(162, 223, "Admin.Role()", 13, LIME)),
    g("up", t_both + 0.3, panel(40, 244, 218, 36, P, MID) + txt(50, 267, "deeper", 12, MUT, "start") + code_txt(178, 267, "User.Role()", 13, LW)),
    gone(t_picks, t_through, rect(5, 197, 256, 42, "none", LIME, 12, sw=3.5)),
    gone(t_hidden, t_through, rect(40, 244, 218, 36, G, rx=10) + txt(149, 267, "hidden", 13, MUT)),
    g("pop", t_so + 0.5, pill(268, 200, 84, 36, '"' + output("badge")[0] + '"', LIME, G, 13)),
    g("fade", t_through, rect(37, 241, 224, 42, "none", LW, 12, sw=3.5)),
    g("pop", t_still + 0.6, pill(268, 244, 84, 36, '"' + output("badge")[1] + '"', LW, G, 13)),
])

# ---------- 9. Walk: the receiver stays on the inner box ----------
c = 9
walk_code = snip("badge", "user")[1:] + snip("badge", "badge") + snip("badge", "make") + ["fmt.Println(a.Badge())"]
assert len(walk_code) == 8 and snip("badge", "calls")[2] == walk_code[7]
(t_follow, t_no, t_passes, t_runs, t_reads, t_asks, t_knows, t_ans) = (
    T(c, "Follow the badge"), T(c, "The admin has"), T(c, "passes it to"), T(c, "Badge now runs"), T(c, "It reads the"),
    T(c, "Then it asks"), T(c, "The user knows"), T(c, "it answers member"))
figs["BadgeWalk"] = "\n".join([
    code_window(walk_code, hls=chain([((7,), t_follow), ((6,), t_no), ((3,), t_passes), ((4,), t_reads),
                                      ((0,), t_asks), ((1,), t_ans), ((7,), t_ans + 0.6)])),
    g("fade", 0.4, box(8, 198, 244, 96, "Admin") + rect(112, 206, 132, 82, MID, LW, 10) + code_txt(122, 224, "User", 13, LW, "start")),
    g("fade", 0.4, pill(16, 228, 88, 28, 'Role()', P, MUT, 13, MID)),
    g("fade", 0.4, code_txt(140, 250, "Name", 13, MUT) + pill(166, 232, 70, 28, '"Ana"', LW, G, 13)),
    g("fade", t_no, txt(60, 272, "no Badge()", 12, MUT)),
    arrow(64, 212, 106, 212, t_passes + 0.2, LIME, 3),
    g("pop", t_runs, rect(108, 202, 140, 90, "none", LIME, 12, sw=3.5) + pill(196, 209, 40, 20, "u", LIME, G, 13)),
    gone(t_reads, t_asks, rect(162, 228, 78, 36, "none", CORAL, 10, sw=3)),
    g("pop", t_asks, pill(146, 264, 88, 22, "u.Role()", LIME, G, 13)),
    g("fade", t_knows, f'<path d="M20 232 L100 252 M100 232 L20 252" stroke="{CORAL}" stroke-width="3" stroke-linecap="round" fill="none"/>'
      + txt(60, 289, "never asked", 12, CORAL)),
    g("fade", t_reads, panel(260, 198, 92, 96, P, MID) + txt(306, 217, "badge", 12, MUT)),
    g("pop", t_reads + 0.4, code_txt(306, 244, "Ana:", 16, LW)),
    g("pop", t_ans + 0.4, code_txt(306, 272, "member", 16, LIME)),
])

# ---------- 10. Dispatch through an interface ----------
c = 10
dp = snip("dispatch", "free") + snip("dispatch", "calls")
assert len(dp) == 8 and output("dispatch") == ["Ana: admin", "Bo: member"]
t_only, t_make, t_hand, t_own, t_says, t_plain, t_mem = (T(c, "Only an interface"), T(c, "So make badge"), T(c, "Hand it the"),
                                                         T(c, "and the admin's"), T(c, "It says admin"), T(c, "Hand it a"),
                                                         T(c, "it says member"))
figs["InterfaceDispatch"] = "\n".join([
    code_window(dp, hls=chain([((0, 1, 2), t_only), ((3, 4, 5), t_make), ((6,), t_hand), ((7,), t_plain)])),
    g("up", t_make, rect(16, 204, 124, 54, "none", MUT, 10, dash=True) + code_txt(26, 222, "r", 14, LIME, "start")),
    gone(t_hand + 0.2, t_plain, pill(40, 222, 92, 30, "Admin", LIME, G, 14)),
    g("pop", t_plain + 0.3, pill(40, 222, 92, 30, "User", LW, G, 14)),
    arrow(142, 232, 176, 232, t_own, LIME, 4),
    gone(t_own + 0.3, t_plain + 0.4, panel(180, 212, 172, 40, P, LIME) + code_txt(266, 237, "Admin.Role()", 14, LIME)),
    g("fade", t_plain + 0.6, panel(180, 212, 172, 40, P, LW) + code_txt(266, 237, "User.Role()", 14, LW)),
    g("pop", t_says, pill(24, 266, 148, 30, output("dispatch")[0], P, LIME, 14, LIME)),
    g("pop", t_mem, pill(188, 266, 148, 30, output("dispatch")[1], P, LW, 14, MID)),
])

# ---------- 11. Interfaces inside interfaces ----------
c = 11
rw = snip("readwriter", "iface") + snip("readwriter", "use")
assert len(rw) == 8 and output("readwriter") == ["hi"]
t_reader, t_writer, t_put, t_std, t_buf, t_fits, t_write, t_back = (
    T(c, "A reader can"), T(c, "and a writer"), T(c, "Put both inside"), T(c, "The standard library"), T(c, "A bytes buffer"),
    T(c, "so it fits"), T(c, "We write into"), T(c, "then read it"))
figs["InterfaceUnion"] = "\n".join([
    code_window(rw, hls=chain([((1,), t_reader), ((2,), t_writer), ((0, 1, 2, 3), t_put), ((4,), t_buf), ((5,), t_write), ((6, 7), t_back)])),
    g("fade", t_reader, g("move", t_put, pill(20, 222, 90, 30, "Read()", LW, G, 13), ";--dx:-10px")),
    g("fade", t_writer, g("move", t_put, pill(122, 222, 90, 30, "Write()", LW, G, 13), ";--dx:14px")),
    g("pop", t_put + 0.5, rect(12, 200, 208, 60, "none", LIME, 12, sw=3) + code_txt(116, 215, "ReadWriter", 13, LIME)),
    g("fade", t_std, txt(116, 278, "io.ReadWriter does the same", 12, MUT)),
    g("pop", t_buf, rect(244, 200, 108, 60, P, LW, 12) + code_txt(298, 218, "Buffer", 13, LW)),
    g("pop", t_fits, tick(232, 238, LIME, 22)),
    g("fade", t_write + 0.3, g("move", t_write + 0.3, pill(270, 226, 56, 26, '"hi"', LIME, G, 13), ";--dx:-150px;--dy:-10px")),
    g("pop", t_back + 0.5, pill(244, 266, 108, 30, "prints " + output("readwriter")[0], P, LIME, 14, LIME)),
])

# ---------- 12. Wrap one method ----------
c = 12
wr = snip("wrap", "wrap") + snip("wrap", "calls")
assert len(wr) == 8 and output("wrap") == ["set a", "1"]
t_can, t_here, t_writes, t_prints, t_passes, t_never, t_goes, t_change = (
    T(c, "A struct can"), T(c, "Here logged holds"), T(c, "It writes its"), T(c, "which prints a"), T(c, "and passes the"),
    T(c, "It never writes"), T(c, "so get goes"), T(c, "You change one"))
figs["WrapOneMethod"] = "\n".join([
    code_window(wr, hls=chain([((0,), t_can), ((1, 2, 3, 4), t_writes), ((2,), t_prints), ((3,), t_passes), ((7,), t_never)])),
    g("up", t_here, box(84, 198, 150, 100, "logged")),
    g("pop", t_here + 0.5, box(260, 198, 92, 100, "store", LW, MID)),
    g("fade", t_writes, code_txt(30, 241, "Set", 14, LIME) + pill(112, 224, 94, 28, "its Set", LIME, G, 13)),
    arrow(50, 238, 110, 238, t_writes + 0.3, LIME, 4),
    g("pop", t_prints + 0.3, pill(248, 150, 96, 19, output("wrap")[0], G, LIME, 13, LIME)),
    arrow(206, 238, 260, 238, t_passes + 0.3, LIME, 4),
    g("pop", t_passes + 0.9, code_txt(306, 244, 'a: "1"', 13, LW)),
    g("fade", t_never, code_txt(30, 278, "Get", 14, LW)),
    arrow(50, 275, 260, 275, t_goes, LW, 3),
    g("fade", t_goes + 0.4, txt(159, 290, "no Get of its own", 12, MUT)),
    g("pop", t_goes + 1.0, pill(248, 170, 96, 19, output("wrap")[1], G, LW, 13, LW)),
    g("fade", t_change, rect(108, 220, 102, 36, "none", LW, 10, sw=3)),
])

# ---------- 13. A nil interface inside ----------
c = 13
nil_code = snip("wrap", "wrap")[:1] + snip("nilinner", "calls")
assert len(nil_code) == 3 and nil_code[1] == "s := logged{}"
pm = wrap(stderr("nilinner"), "invalid", "or nil")
t_checks, t_not, t_build, t_comp, t_call, t_nobody, t_panic = (
    T(c, "The compiler checks"), T(c, "It does not"), T(c, "Build logged with"), T(c, "and it still"), T(c, "Call get"),
    T(c, "there is nobody"), T(c, "The program panics"))
figs["NilInner"] = "\n".join([
    code_window(nil_code, hls=chain([((0,), t_checks), ((1,), t_build), ((2,), t_call)])),
    g("up", 0.4, box(96, 108, 170, 92, "logged")),
    g("pop", t_checks + 0.4, txt(312, 134, "Get \u2713", 13, LIME) + txt(312, 156, "Set \u2713", 13, LIME)),
    g("fade", t_not, rect(116, 140, 130, 46, "none", CORAL, 10, dash=True) + code_txt(181, 168, "Store: nil", 13, CORAL)),
    g("pop", t_comp + 0.4, txt(312, 186, "builds", 13, LIME)),
    g("fade", t_call, code_txt(30, 148, "Get", 14, LW)),
    arrow(14, 163, 114, 163, t_call + 0.2, LW, 3),
    g("pop", t_nobody, txt(236, 171, "?", 22, CORAL)),
    g("up", t_panic, panel(8, 210, 344, 66, P, CORAL) + "".join(code_txt(180, 231 + 17 * i, m, 13, CORAL) for i, m in enumerate(pm))),
])

# ---------- 14. A name clash at the same depth ----------
c = 14
clash_bad = snipf("clash", "call")
clash_ok = snip("clash", "calls")
assert clash_bad == ["p.Start()"] and len(clash_ok) == 2 and output("clash") == ["lens", "waves"]
t_phone, t_both, t_same, t_still, t_call, t_fail, t_say = (
    T(c, "A phone embeds"), T(c, "and both have"), T(c, "They sit at"), T(c, "It still compiles"), T(c, "Call it"),
    T(c, "and the build"), T(c, "Say which one"))
figs["NameClash"] = "\n".join([
    g("up", 0.3, box(12, 8, 336, 118, "Phone")),
    g("pop", t_phone + 0.3, box(28, 40, 144, 74, "Camera", LW, MID)),
    g("pop", t_phone + 0.8, box(188, 40, 144, 74, "Radio", LW, MID)),
    g("pop", t_both, pill(54, 70, 92, 30, "Start()", LW, G, 13)),
    g("pop", t_both + 0.3, pill(214, 70, 92, 30, "Start()", LW, G, 13)),
    g("fade", t_same, f'<path d="M20 85 H50 M150 85 H210 M310 85 H340" stroke="{CORAL}" stroke-width="2.5" stroke-dasharray="5 4" fill="none"/>'
      + txt(342, 26, "same depth", 12, CORAL, "end")),
    gone(t_still, t_call, panel(40, 150, 280, 44, P, LIME) + txt(180, 177, "not called: builds \u2713", 14, LIME)),
    gone(t_call, t_say, code_window(clash_bad, y0=138, d0=t_call, bad=(0,))),
    gone(t_fail + 0.3, t_say, panel(8, 200, 344, 40, P, CORAL) + code_txt(180, 225, err("clash"), 14, CORAL)),
    window(clash_ok, 138, d0=t_say + 0.2),
    g("pop", t_say + 1.0, pill(264, 167, 74, 20, output("clash")[0], G, LIME, 13, LIME)),
    g("pop", t_say + 1.4, pill(264, 190, 74, 20, output("clash")[1], G, LIME, 13, LIME)),
    caption("Name the part you mean.", t_say + 1.8, y=250),
])

# ---------- 15. An embedded lock is public ----------
c = 15
ctype = _snip_file("run/lock/counter/counter.go", "type")
lk = ctype[:4] + snip("lock", "calls")
assert len(lk) == 7 and lk[1].strip() == "sync.Mutex"
dead = wrap(stderr("lock"), "asleep")
t_embed, t_up, t_any, t_takes, t_asks, t_waits, t_notices = (
    T(c, "Embed a mutex"), T(c, "and its lock"), T(c, "Now any caller"), T(c, "Here a caller"), T(c, "then asks the"),
    T(c, "Counting waits for"), T(c, "In this tiny"))


def lock(x, y, color):
    return (f'<path d="M{x - 9} {y} v-8 a9 9 0 0 1 18 0 v8" fill="none" stroke="{color}" stroke-width="4"/>'
            + rect(x - 16, y, 32, 24, color, rx=5))


figs["PublicLock"] = "\n".join([
    code_window(lk, hls=chain([((1,), t_embed), ((5,), t_takes), ((6,), t_asks)])),
    g("up", t_embed + 0.3, box(112, 180, 136, 62, "Counter")),
    g("out", t_takes + 0.8, g("pop", t_up, lock(196, 214, LIME))),
    g("pop", t_takes + 0.9, lock(196, 214, CORAL)),
    g("pop", t_up + 0.5, txt(311, 188, "Lock", 13, LIME) + txt(311, 202, "Unlock", 13, LIME)),
    g("pop", t_any, pill(8, 207, 70, 30, "caller", LW, G, 13) + txt(43, 249, "any package", 12, MUT)),
    arrow(78, 222, 176, 222, t_takes + 0.3, CORAL, 4),
    g("fade", t_asks, pill(276, 207, 70, 30, "Inc()", LW, G, 13)),
    arrow(276, 222, 216, 222, t_asks + 0.3, CORAL, 4),
    g("fade", t_waits, g("shake", t_waits + 0.5, txt(311, 249, "waits", 13, CORAL))),
    g("up", t_notices + 0.8, panel(8, 256, 344, 42, P, CORAL) + "".join(code_txt(180, 273 + 17 * i, m, 13, CORAL) for i, m in enumerate(dead))),
])

# ---------- 16. A named, lowercase lock ----------
c = 16
ptype = _snip_file("run/private/counter/counter.go", "type")
pv = ptype + snipf("private", "call")
assert len(pv) == 5 and pv[1].strip() == "mu sync.Mutex" and output("private") == ["1"]
em = wrap(err("private"), "has no")
t_give, t_dont, t_out, t_same, t_still, t_works = (T(c, "Give the field"), T(c, "and do not"), T(c, "Code outside the"),
                                                   T(c, "The same lock"), T(c, "The counter still"), T(c, "so counting works"))
figs["PrivateLock"] = "\n".join([
    code_window(pv, hls=chain([((1,), t_give), ((4,), t_same)]), bad=(4,)),
    g("up", t_same + 0.8, panel(8, 142, 344, 48, P, CORAL) + "".join(code_txt(180, 162 + 17 * i, m, 13, CORAL) for i, m in enumerate(em))),
    g("up", t_dont, box(130, 200, 222, 94, "Counter")),
    g("pop", t_dont + 0.4, lock(296, 248, LIME) + code_txt(296, 289, "mu", 13, LIME)),
    g("fade", t_out, f'<path d="M130 204 V290" stroke="{CORAL}" stroke-width="6" stroke-linecap="round"/>'),
    g("pop", t_out, code_txt(42, 228, "c.Lock()", 13, CORAL)),
    arrow(78, 224, 118, 224, t_out + 0.3, CORAL, 4),
    g("pop", t_out + 0.9, g("shake", t_out + 0.9, cross(112, 212, CORAL, 22))),
    g("pop", t_still, code_txt(42, 270, "c.Inc()", 13, LIME)),
    arrow(78, 266, 160, 266, t_still + 0.3, LIME, 4),
    arrow(226, 260, 272, 260, t_still + 0.9, LIME, 3),
    g("pop", t_works + 0.4, pill(164, 252, 58, 30, output("private")[0], LIME, G, 16)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
