"""Generate the solidity-inheritance short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-inheritance/figures.py src/components/shorts/figures/solidity-inheritance
Code on the cards is sliced from src/*.sol (the // show: markers), which check.py compiles and tests.
Animation timings come from the narration's word timings (public/shorts/solidity-inheritance/audio/manifest.json).
Before the first narration the timings are placeholders, so run this again after `npm run narrate`.
"""
import json
import math
import os
import re
import sys
import textwrap

OUT = sys.argv[1]
SLUG = "solidity-inheritance"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


_FAKE = {}

# The narration of a card starts with its title. Phrases are looked up in the body text after it.
YAML = open(os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")).read()
ITEMS = YAML.split("\ncards:\n")[1].split("\n  - ")
TITLE_WORDS = {i + 2: len(m.group(1).split()) for i, item in enumerate(ITEMS)
               if (m := re.match(r"(?:\s*- )?title: (.*)", item))}


def T(card, phrase, nth=0):
    """Start time of the nth occurrence of phrase in a card's body narration (the cover is card 1)."""
    if CARDS is None:  # placeholder: one second per call, in call order
        _FAKE[card] = _FAKE.get(card, 0) + 1.0
        return _FAKE[card]
    c = CARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(TITLE_WORDS.get(card, 0), len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase, c["text"])
    return c["words"][hits[nth]][0]


# ---------- code slices ----------
def snippet(file, name):
    """The lines between every `// show:name` and `// end:name` pair of a source file, in order."""
    lines, on = [], 0
    for line in open(os.path.join(HERE, "src", file)).read().split("\n"):
        s = line.strip()
        if s == f"// show:{name}":
            on += 1
        elif s == f"// end:{name}":
            on -= 1
        elif on and not s.startswith(("// show:", "// end:")):
            lines.append(line)
    assert lines and not on, (file, name)
    pad = min(len(l) - len(l.lstrip()) for l in lines if l.strip())
    return [l[pad:] for l in lines]


def error_lines(name):
    """The compiler error check.py expects from fail/<name>.sol, wrapped for a card."""
    return textwrap.wrap(open(os.path.join(HERE, "fail", name + ".err")).read().strip(), 32)


def fail_line(name, start):
    """The line of fail/<name>.sol that begins with start, without its empty body."""
    src_lines = open(os.path.join(HERE, "fail", name + ".sol")).read().split("\n")
    return next(l for l in src_lines if l.startswith(start)).rstrip(" {}")


KEYWORDS = {"contract", "abstract", "interface", "is", "function", "public", "external", "internal", "pure", "view",
            "returns", "return", "virtual", "override", "constructor", "super", "require", "string", "uint256",
            "bool", "address", "memory"}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def colour(line, base=LW):
    """Split a code line into coloured tspans. Keywords lime, strings and comments muted."""
    parts = []
    for tok in re.findall(r'//.*|"[^"]*"|\w+|\s+|[^\w\s"]', line):
        col = MUT if tok.startswith(("//", '"')) else LIME if tok in KEYWORDS else base
        if parts and (tok.isspace() or parts[-1][1] == col):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, col))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


# ---------- helpers ----------
def g(cls, d, inner):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{inner}</g>'


def during(t_in, t_out, inner):
    """inner appears at t_in and leaves at t_out."""
    assert t_out > t_in, (t_in, t_out)
    return g("out", t_out, g("fade", t_in, inner))


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None, code=False):
    a = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=MUT, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def code(x, y, s, fs=13, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600, code=True)


def src(x, y, line, fs=13, anchor="start"):
    return f'<text class="code" x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}">{colour(line)}</text>'


def caption(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx, dy) in time order, each layer removes one offset."""
    out = inner
    for d, dx, dy in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px;--dy:{dy:g}px">{out}</g>'
    return out


def box(x, y, w, h, fill=P, stroke=None, rx=10, sw=2.5):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def chip(x, y, w, s, fill=P, ink=LW, stroke=None, h=26, fs=13, is_code=False):
    return box(x, y, w, h, fill, stroke, 8, 2) + txt(x + w / 2, y + h / 2 + 4.5, s, fs, ink, weight=600, code=is_code)


def badge(x, y, ok, r=12):
    fill, ink, mark = (LIME, G, "✓") if ok else (CORAL, INK, "✗")
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/>' + bold(x, y + 5, mark, 15, ink)


def head(x1, y1, x2, y2):
    a = math.atan2(y2 - y1, x2 - x1)
    h1 = (x2 - 9 * math.cos(a - 0.55), y2 - 9 * math.sin(a - 0.55))
    h2 = (x2 - 9 * math.cos(a + 0.55), y2 - 9 * math.sin(a + 0.55))
    return f"M{h1[0]:.1f} {h1[1]:.1f} L{x2:g} {y2:g} L{h2[0]:.1f} {h2[1]:.1f}"


def arrow(x1, y1, x2, y2, t, color=LW, w=3):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g} '
            f'{head(x1, y1, x2, y2)}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round"/>')


def line(x1, y1, x2, y2, color=MID, w=3):
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def code_card(lines, y0, lh=19, hl=(), x=8, w=344, appear=0.1):
    """A code window. hl: (first_line, n_lines, t_in, t_out or None, colour). Returns (svg, height)."""
    fs, top = 13, 24
    h = top + len(lines) * lh + 6
    line_y = lambda i: y0 + top + 13 + i * lh
    out = [box(x, y0, w, h, P, MID, 10, 2)]
    out += [f'<circle cx="{x + 16 + 12 * k}" cy="{y0 + 12}" r="3.5" fill="{c}"/>' for k, c in enumerate((CORAL, MUT, LIME))]
    for first, n, t_in, t_out, col in hl:
        r = box(x + 5, line_y(first) - 13.5, w - 10, n * lh, col, None, 4)
        out.append(during(t_in, t_out, r) if t_out is not None else g("fade", t_in, r))
    for i, ln in enumerate(lines):
        ind = len(ln) - len(ln.lstrip(" "))
        out.append(g("fade", appear + 0.05 * i, src(x + 12 + ind * fs * 0.6, line_y(i), ln.strip())))
    return "".join(out), h


def node(x, y, w, h, name, stroke=MID, fill=P, ink=LW, fs=14):
    return box(x, y, w, h, fill, stroke, 10) + code(x + w / 2, y + h / 2 + 5, name, fs, ink)


RED_DIM = "#5a2f28"
figs = {}

# ---------- 1. cover: the diamond, and a call climbing it ----------
s = []
for x1, y1, x2, y2, d in ((132, 66, 80, 112, .3), (228, 66, 280, 112, .3), (80, 164, 132, 210, .5), (280, 164, 228, 210, .5)):
    s.append(g("fade", d, line(x1, y1, x2, y2)))
s.append(g("up", .1, node(120, 18, 120, 48, "Base", LW)))
s.append(g("up", .3, node(20, 114, 120, 48, "Left", LW)))
s.append(g("up", .3, node(220, 114, 120, 48, "Right", LW)))
s.append(g("up", .5, node(120, 212, 120, 48, "Child", LIME, fs=15)))
s.append(arrow(212, 208, 262, 168, 1.0, LIME, 4))
s.append(arrow(214, 140, 146, 140, 1.4, LIME, 4))
s.append(arrow(98, 110, 140, 72, 1.8, LIME, 4))
s.append(g("pop", 2.2, f'<circle cx="180" cy="102" r="21" fill="{CORAL}"/>' + bold(180, 112, "?", 28, INK)))
s.append(caption("Whose code runs?", 2.4, y=286))
figs["Cover"] = "".join(s)

# ---------- 2. two parents ----------
c = 2
t_two, t_base, t_ping = T(c, "two parents"), T(c, "from Base"), T(c, "called ping")
t_name, t_super, t_which = T(c, "writes its name"), T(c, "call super"), T(c, "Which names")
POS = dict(Base=(125, 8), Left=(14, 88), Right=(236, 88), Child=(125, 168))


def card2(name, t, stroke=LW):
    x, y = POS[name]
    return (g("up", t, box(x, y, 110, 52, P, stroke) + code(x + 55, y + 22, name, 14))
            + g("fade", t_ping, code(x + 55, y + 42, "ping()", 13, MUT)))


s = [card2("Child", .15, LIME), card2("Left", t_two), card2("Right", t_two + .2)]
s.append(arrow(122, 180, 78, 144, t_two + .3, MUT, 2))
s.append(arrow(238, 180, 282, 144, t_two + .3, MUT, 2))
s.append(card2("Base", t_base))
s.append(arrow(70, 86, 122, 48, t_base + .2, MUT, 2))
s.append(arrow(290, 86, 238, 48, t_base + .2, MUT, 2))
for k, name in enumerate(("Child", "Left", "Right", "Base")):
    x, y = POS[name]
    s.append(g("pop", t_name + .15 * k, f'<circle cx="{x + 104}" cy="{y + 4}" r="11" fill="{LIME}"/>' + bold(x + 104, y + 9, "✎", 14, G)))
s.append(g("up", t_super, src(180, 244, snippet("Diamond.sol", "child-head")[0].rstrip(" &#123;").rstrip(" {"), 14, "middle")))
s.append(g("fade", t_which, bold(14, 280, "trail:", 14, LW, "start")))
s.append(g("pop", t_which, chip(64, 262, 280, "?", P, CORAL, CORAL, 26, 17)))
figs["TwoParents"] = "".join(s)

# ---------- 4. a child gets what its parent has ----------
c = 4
t_is, t_from, t_var = T(c, "Write Jar"), T(c, "inherits from Owned"), T(c, "owner variable")
t_read, t_shelf, t_priv = T(c, "own function"), T(c, "new shop"), T(c, "Private things")
lines = snippet("Family.sol", "is")
i_child = next(i for i, l in enumerate(lines) if l.startswith("contract Jar"))
card, h = code_card(lines, 4, lh=19, hl=[(i_child, 1, t_is, t_var, MID), (1, 1, t_var, t_read, MID),
                                           (i_child + 1, 3, t_read, None, MID)])
s = [card]
y = h + 12
s.append(g("up", .4, box(8, y, 130, 80, P, MID) + code(73, y + 20, "Owned", 14, LW)))
s.append(g("up", .5, box(222, y, 130, 80, P, MID) + code(287, y + 20, "Jar", 14, LW)))
s.append(g("fade", .6, chip(18, y + 27, 110, "owner", MID, LW, None, 26, 13, True)))
s.append(arrow(142, y + 40, 218, y + 40, t_is + .2, LIME))
s.append(g("fade", t_from + .2, walk(chip(232, y + 27, 110, "owner", LIME, G, None, 26, 13, True),
                                       [(t_from + .4, -214, 0)])))
s.append(g("pop", t_read + .3, badge(346, y + 6, True, 11)))
s.append(g("pop", t_priv, chip(18, y + 55, 110, "private ✗", CORAL, INK, None, 20, 12)))
figs["ChildGets"] = "".join(s)

# ---------- 5. one contract ----------
c = 5
t_comp, t_built, t_one = T(c, "compiled"), T(c, "built into"), T(c, "One contract")
t_addr, t_jump, t_not = T(c, "one address"), T(c, "jump inside"), T(c, "not a call")
s = [g("fade", .2, bold(14, 18, "source code", 13, MUT, "start"))]
dash = f'fill="{P}" stroke="{MUT}" stroke-width="2" stroke-dasharray="6 5"'
s.append(g("up", .2, f'<rect x="14" y="26" width="150" height="62" rx="10" {dash}/>' + code(89, 46, "Owned", 14) ))
s.append(g("up", .4, f'<rect x="196" y="26" width="150" height="62" rx="10" {dash}/>' + code(271, 46, "Jar is Owned", 14)))
s.append(g("fade", .4, chip(34, 56, 110, "owner", MID, LW, None, 24, 13, True)))
s.append(g("fade", .6, chip(216, 56, 110, "mine()", MID, LW, None, 24, 13, True)))
s.append(g("up", t_comp, chip(100, 100, 160, "compiler", MID, LIME, LIME, 28, 14)))
s.append(arrow(89, 92, 110, 100, t_comp, MUT, 2))
s.append(arrow(271, 92, 250, 100, t_comp, MUT, 2))
s.append(arrow(180, 132, 180, 148, t_built, LIME, 3))
s.append(g("up", t_built, box(48, 152, 264, 110, P, LIME, 14)))
s.append(g("fade", t_built + .2, walk(chip(66, 188, 108, "owner", LIME, G, None, 26, 13, True), [(t_built + .4, -32, -132)])))
s.append(g("fade", t_built + .2, walk(chip(186, 188, 108, "mine()", LIME, G, None, 26, 13, True), [(t_built + .4, 30, -132)])))
s.append(g("fade", t_one, bold(180, 176, "one deployed contract", 14, LW)))
s.append(g("pop", t_addr, chip(112, 249, 136, "one address", LIME, G, None, 26, 14)))
s.append(arrow(240, 222, 132, 222, t_jump, LW, 3))
s.append(g("fade", t_jump + .3, bold(186, 241, "a jump, inside", 13, LW)))
s.append(g("pop", t_not, bold(180, 292, "no call to another contract", 14, CORAL)))
figs["OneContract"] = "".join(s)

# ---------- 6. virtual and override ----------
c = 6
t_virt, t_may = T(c, "virtual"), T(c, "may replace")
t_over, t_five, t_sale, t_one = T(c, "override"), T(c, "fee of five"), T(c, "sale child"), T(c, "with one")
lines = snippet("Family.sol", "virtual")
card, h = code_card(lines, 4, lh=19, hl=[(1, 2, t_virt, t_over, MID), (5, 2, t_over, None, MID)])
s = [card]
y = h + 12
s.append(g("up", t_five, box(8, y, 160, 74, P, MID) + code(88, y + 22, "Store", 14) + txt(88, y + 40, "fee", 13, MUT)
           + code(88, y + 66, "5", 26, LW)))
s.append(g("up", t_sale, box(192, y, 160, 74, P, LIME) + code(272, y + 22, "Sale", 14) + txt(272, y + 40, "fee", 13, MUT)))
s.append(g("fade", t_sale, g("out", t_one, code(272, y + 66, "5", 26, MUT))))
s.append(g("fade", t_one + .15, g("drop", t_one + .15, code(272, y + 66, "1", 26, LIME))))
s.append(arrow(172, y + 46, 188, y + 46, t_sale, MUT, 2))
s.append(caption("virtual allows, override replaces", t_one + .5, y=290))
figs["VirtualOverride"] = "".join(s)

# ---------- 7. the parent calls the child ----------
c = 7
t_total, t_never, t_still = T(c, "total function"), T(c, "never touches"), T(c, "Still")
t_eleven, t_not, t_call, t_repl = T(c, "eleven"), T(c, "not fifteen"), T(c, "A call"), T(c, "replacement")
card, h = code_card(snippet("Family.sol", "total"), 4, lh=19, hl=[(3, 1, t_total, None, MID)])
s = [card]
y = h + 12
s.append(g("up", .3, box(8, y, 344, 58, P, MID) + code(20, y + 22, "Store", 14, LW, "start")
           + code(20, y + 46, "total(10) = 10 + fee()", 13, LW, "start")))
s.append(g("up", .5, code(336, y + 22, "fee() → 5", 13, MUT, "end")))
s.append(g("up", t_never, box(8, y + 74, 200, 52, P, LIME) + code(20, y + 96, "Sale is Store", 13, LW, "start")
           + code(20, y + 117, "fee() → 1", 13, LIME, "start")))
s.append(f'<path class="draw" style="--d:{t_still:.2f}s" pathLength="1" d="M178 {y + 52} L120 {y + 72} {head(178, y + 52, 120, y + 72)}" '
         f'fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>')
s.append(f'<path class="draw" style="--d:{t_still + .5:.2f}s" pathLength="1" d="M262 {y + 17} H338" fill="none" stroke="{CORAL}" stroke-width="2.5"/>')
s.append(g("pop", t_eleven, chip(222, y + 72, 130, "11  ✓", LIME, G, None, 30, 18, True)))
s.append(g("pop", t_not, chip(222, y + 106, 130, "15  ✗", CORAL, INK, None, 30, 18, True)))
s.append(g("fade", t_call, box(4, y + 70, 208, 60, "none", LW, 12)))
s.append(caption("The child's replacement wins", t_repl, y=292))
figs["ParentCallsChild"] = "".join(s)

# ---------- 8. super ----------
c = 8
t_super, t_above, t_takes = T(c, "Super means"), T(c, "version above"), T(c, "takes the parent's")
t_five, t_adds, t_seven = T(c, "of five"), T(c, "adds two"), T(c, "seven")
lines = snippet("Family.sol", "super")
i_ret = next(i for i, l in enumerate(lines) if "super.fee()" in l)
card, h = code_card(lines, 4, lh=19, hl=[(i_ret, 1, t_super, None, MID)])
s = [card]
y = h + 14
s.append(g("up", .3, box(8, y, 116, 72, P, MID) + code(66, y + 24, "Store", 14) + code(66, y + 52, "fee: 5", 15, MUT)))
s.append(g("up", .4, box(180, y, 172, 72, P, LIME) + code(266, y + 24, "Express", 14)))
s.append(arrow(176, y + 24, 130, y + 24, t_above, LIME))
s.append(g("fade", t_above, code(152, y + 14, "super", 13, LIME)))
s.append(g("fade", t_takes, walk(chip(192, y + 36, 34, "5", LW, G, None, 28, 15, True), [(t_five, -142, 0)])))
s.append(g("pop", t_adds, chip(234, y + 36, 46, "+ 2", MID, LW, None, 28, 15, True)))
s.append(g("pop", t_seven, chip(288, y + 36, 56, "= 7", LIME, G, None, 28, 15, True)))
s.append(caption("super: run the parent's, then add", t_seven + .3, y=290))
figs["SuperReachesUp"] = "".join(s)

# ---------- 9. abstract ----------
c = 9
t_abs, t_body, t_form = T(c, "abstract contract"), T(c, "no body"), T(c, "blank line")
t_dep, t_fill, t_works, t_three = T(c, "cannot deploy"), T(c, "child fills"), T(c, "it works"), T(c, "fee of three")
card, h = code_card(snippet("Family.sol", "abstract"), 4, lh=18, hl=[(0, 1, t_abs, t_body, MID), (1, 2, t_body, None, MID)])
s = [card]
y = h + 12
s.append(g("up", t_form, box(8, y, 344, 40, P, MID) + code(20, y + 25, "fee() returns", 13, LW, "start")
           + f'<path d="M140 {y + 30} H250" stroke="{MUT}" stroke-width="2.5" stroke-dasharray="7 5" fill="none"/>'))
s.append(g("up", t_dep, box(8, y + 46, 344, 40, P, CORAL, 10, 2)
           + "".join(code(18, y + 63 + 16 * k, ln, 13, CORAL, "start")
                     for k, ln in enumerate(error_lines("deploy_abstract")))))
s.append(g("up", t_fill, chip(8, y + 94, 170, "Kiosk is Checkout", P, LW, LIME, 30, 13, True)))
s.append(g("fade", t_fill + .4, walk(chip(166, y + 7, 58, "3", LIME, G, None, 26, 15, True), [(t_fill + .7, -100, 94)])))
s.append(g("pop", t_works, badge(328, y + 20, True)))
s.append(g("pop", t_three, chip(186, y + 94, 166, "kiosk.fee() → 3", LIME, G, None, 30, 13, True)))
figs["AbstractBlank"] = "".join(s)

# ---------- 10. interface ----------
c = 10
t_list, t_code, t_state, t_ctor = T(c, "lists functions"), T(c, "No code"), T(c, "no state"), T(c, "no constructor")
t_inh, t_every, t_word, t_talk = T(c, "inherits one"), T(c, "every function"), T(c, "word override"), T(c, "Others can talk")
card, h = code_card(snippet("Family.sol", "interface"), 4, lh=18, hl=[(1, 2, t_list, t_inh, MID), (4, 5, t_inh, None, MID)])
s = [card]
y = h + 10
for k, (name, t, x, w) in enumerate((("no code", t_code, 8, 100), ("no state", t_state, 116, 100), ("no constructor", t_ctor, 224, 128))):
    s.append(g("pop", t, chip(x, y, w, name, P, CORAL, CORAL, 28)))
s.append(g("pop", t_every, badge(336, h - 12, True, 11)))
y2 = y + 36
s.append(g("up", t_talk, chip(8, y2, 96, "caller", P, LW, MID, 34, 14)))
s.append(arrow(108, y2 + 17, 142, y2 + 17, t_talk + .3, LIME))
s.append(g("up", t_talk + .1, chip(146, y2, 92, "ITill", P, LIME, LIME, 34, 14, True)))
s.append(arrow(242, y2 + 17, 260, y2 + 17, t_talk + .6, LIME))
s.append(g("up", t_talk + .4, chip(264, y2, 88, "Stall", MID, LW, None, 34, 14, True)))
figs["InterfaceShape"] = "".join(s)

# ---------- 11. flattened into one line ----------
c = 11
t_flat, t_list, t_rtl = T(c, "flattens"), T(c, "most basic"), T(c, "right to left")
t_c, t_r, t_l, t_b = T(c, "Child Right", 0), T(c, "Right Left", 0), T(c, "Left Base", 0), T(c, "Base", 0)
t_walk = T(c, "Super walks")
t_r, t_l, t_b = max(t_r, t_c + .2), max(t_l, t_r + .2), max(t_b, t_l + .2)
dpos = dict(Base=(140, 4), Left=(48, 48), Right=(232, 48), Child=(140, 92))
s = []
for x1, y1, x2, y2 in ((148, 30, 104, 50), (212, 30, 256, 50), (104, 76, 148, 94), (256, 76, 212, 94)):
    s.append(g("fade", .2, line(x1, y1, x2, y2)))
for name, (x, y) in dpos.items():
    s.append(g("fade", .2, node(x, y, 80, 28, name, LIME if name == "Child" else MID, fs=13)))
s.append(g("up", .4, src(180, 142, snippet("Diamond.sol", "child-head")[0].rstrip(" {"), 14, "middle")))
# the order you write: basic to specific
s.append(g("fade", t_list, chip(94, 152, 52, "Left", P, LW, MID, 22, 13, True) + txt(48, 168, "basic", 13, MUT)))
s.append(g("fade", t_list + .4, chip(214, 152, 56, "Right", P, LW, MID, 22, 13, True) + txt(312, 168, "specific", 13, MUT)))
s.append(arrow(150, 163, 210, 163, t_list + .2, MUT, 2))
s.append(arrow(240, 186, 120, 186, t_rtl, LIME, 3))
s.append(g("fade", t_rtl + .1, bold(180, 206, "searched right to left", 13, LIME)))
xs = dict(Child=8, Right=98, Left=188, Base=278)
for name, t in (("Child", t_c), ("Right", t_r), ("Left", t_l), ("Base", t_b)):
    x, y = dpos[name]
    s.append(g("fade", t, walk(node(xs[name], 222, 74, 34, name, LIME, fs=13), [(t + .05, x - xs[name], y - 222)])))
for x, t in ((83, t_r), (173, t_l), (263, t_b)):
    s.append(arrow(x, 239, x + 13, 239, t + .5, LIME, 2.5))
s.append(caption("super walks this line", t_walk, y=286))
figs["FlatLine"] = "".join(s)

# ---------- 12. walk one ping ----------
c = 12
t_call, t_cw, t_goR = T(c, "Call ping"), T(c, "Child writes"), T(c, "goes to Right")
t_rw, t_rs, t_goL = T(c, "Right writes"), T(c, "calls super", 1), T(c, "goes to Left")
t_never, t_pass, t_bw, t_end = T(c, "never mentions"), T(c, "passes it"), T(c, "Base writes"), T(c, "line ends")
rows = [("Child", "child", t_call, t_rw), ("Right", "right", t_rw, t_goL), ("Left", "left", t_goL, t_bw), ("Base", "base", t_bw, None)]
s = []
for i, (name, mark, t_in, t_out) in enumerate(rows):
    y = 6 + i * 46
    s.append(g("fade", .1 + .1 * i, box(8, y, 68, 36, P, MID) + code(42, y + 23, name, 13)
               + box(82, y, 246, 36, P, MID)))
    hl = box(85, y + 3, 240, 30, MID, LIME, 7, 2)
    s.append(during(t_in, t_out, hl) if t_out is not None else g("fade", t_in, hl))
    s.append(g("fade", .1 + .1 * i, src(92, y + 23, snippet("Diamond.sol", mark)[0])))
for i, t in enumerate((t_goR, t_goL - .0, t_pass)):
    y = 6 + i * 46
    d = f"M330 {y + 20} C352 {y + 24} 352 {y + 58} 332 {y + 62} {head(352, y + 56, 332, y + 62)}"
    s.append(f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>')
s.append(g("up", t_never, chip(52, 192, 256, "Right inherits only Base", CORAL, INK, None, 24, 13)))
s.append(g("fade", .3, bold(14, 244, "trail", 14, LW, "start") + box(8, 252, 344, 36, P, MID)))
for k, (name, t) in enumerate((("Child", t_cw), ("Right", t_rw), ("Left", t_goL + .6), ("Base", t_bw))):
    s.append(g("pop", t + .3, chip(16 + 84 * k, 257, 76, name, LIME, G, None, 26, 13, True)))
s.append(g("pop", t_end, badge(344, 238, True, 11)))
figs["WalkPing"] = "".join(s)

# ---------- 13. parents are built first ----------
c = 13
t_ctor, t_pass, t_name = T(c, "constructor"), T(c, "passes it"), T(c, "a name")
t_dep, t_run, t_rev = T(c, "is deployed"), T(c, "run with"), T(c, "reverse of")
lines = snippet("Build.sol", "ctor")
i_pass = next(i for i, l in enumerate(lines) if 'Named("Ada")' in l)
card, h = code_card(lines, 4, lh=17, hl=[(2, 3, t_ctor, t_pass, MID), (i_pass, 1, t_pass, None, MID)])
s = [card]
y = h + 8
s.append(g("fade", t_dep, bold(14, y + 16, "our diamond: constructors", 13, LW, "start")))
names = ("Base", "Left", "Right", "Child")
for k, name in enumerate(names):
    x = 8 + 90 * k
    s.append(g("up", t_run + .4 * k, chip(x, y + 24, 74, name, LIME, G, None, 26, 13, True)))
    if k < 3:
        s.append(arrow(x + 76, y + 37, x + 88, y + 37, t_run + .4 * k + .3, LIME, 2.5))
s.append(g("fade", t_rev, bold(14, y + 72, "super runs", 13, LW, "start")))
for k, name in enumerate(names):
    x = 8 + 90 * k
    s.append(g("fade", t_rev + .1, chip(x, y + 80, 74, name, P, LW, MID, 26, 13, True)))
    if k < 3:
        s.append(arrow(x + 88, y + 93, x + 76, y + 93, t_rev + .4 + .25 * (2 - k), MUT, 2.5))
figs["BuiltFirst"] = "".join(s)

# ---------- 14. the compiler catches the mix ups ----------
c = 14
t_never, t_fail = T(c, "never marked virtual"), T(c, "not compile")
t_forget, t_stop = T(c, "Forget the word"), T(c, "stops you")
t_list, t_no = T(c, "List a parent"), T(c, "no order")


def panel(y, h, t_in, t_err, title, err_lines, extra=""):
    out = [g("up", t_in, box(8, y, 344, h, P, MID) + bold(20, y + 21, title, 14, LW, "start"))]
    out.append(g("fade", t_err, "".join(code(20, y + 41 + 18 * k, ln, 13, CORAL, "start") for k, ln in enumerate(err_lines))))
    out.append(g("pop", t_err, badge(334, y + 18, False, 11)))
    out.append(extra)
    return "".join(out)


s = [panel(4, 70, t_never, t_fail, "no virtual on the parent",
           error_lines("missing_virtual")),
     panel(80, 70, t_forget, t_stop, "no override on the child",
           error_lines("missing_override")),
     panel(156, 134, t_list, t_no, "a parent after its own child",
           error_lines("bad_order"),
           g("fade", t_list + .3, txt(20, 235, "Middle already is Base", 13, MUT, "start") + src(20, 256, fail_line("bad_order", "contract Last")))
           + g("up", t_no + .7, src(20, 279, snippet("Order.sol", "order")[0].rstrip(" {}")) + badge(334, 274, True, 11)))]
figs["CompilerGuards"] = "".join(s)

# ---------- 15. the skipped guard ----------
c = 15
t_check, t_leaky, t_never = T(c, "not paused"), T(c, "leaky child"), T(c, "never calls")
t_pause, t_leave, t_add, t_rev = T(c, "Now pause"), T(c, "still leave"), T(c, "Add one line"), T(c, "reverts with")
guard, leaky = snippet("Guard.sol", "guard"), snippet("Guard.sol", "leaky")
lines = guard + leaky
card, h = code_card(lines, 4, lh=16, hl=[(2, 1, t_check, t_leaky, MID), (len(guard), 3, t_leaky, None, RED_DIM)])
s = [card]
y = h + 6  # 180
s.append(g("fade", t_pause, chip(104, y + 70, 142, "paused = true", CORAL, INK, None, 24, 13, True)))
s.append(g("fade", .4, chip(130, y + 28, 90, "check", P, LW, MID, 36, 14)))
s.append(g("fade", .4, box(264, y + 28, 88, 36, P, LIME) + txt(292, y + 51, "coins", 13, MUT)))
s.append(g("out", t_leave + .6, code(334, y + 52, "10", 14, LW)))
s.append(g("fade", t_leave + .75, code(334, y + 52, "9", 16, CORAL)))
arc = (f'<path class="draw" style="--d:{t_leave:.2f}s" pathLength="1" d="M52 {y + 32} C100 {y - 2} 240 {y - 2} 290 {y + 26} '
         f'{head(240, y + 2, 290, y + 26)}" fill="none" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>')
s.append(g("out", t_add, arc))
s.append(g("fade", t_never, g("out", t_add, bold(302, y + 14, "no super", 13, CORAL))))
s.append(g("up", .5, chip(8, y + 33, 82, "withdraw", LW, G, None, 26, 13)))
s.append(arrow(92, y + 46, 126, y + 46, t_add + .5, LIME))
s.append(g("pop", t_rev, badge(216, y + 28, False, 12)))
s.append(g("up", t_add, code(8, y + 112, "+ " + snippet("Guard.sol", "fix")[0], 13, LIME, "start")))
s.append(g("fade", t_rev, code(352, y + 112, "← [Revert] paused", 13, CORAL, "end")))
figs["SkippedGuard"] = "".join(s)

# ---------- 16. one missing super cuts the line ----------
c = 16
t_rule, t_forg, t_stop = T(c, "long family"), T(c, "forgets super"), T(c, "line stops")
t_never, t_name, t_add = T(c, "never run"), T(c, "by name"), T(c, "add to a parent")
xs = (8, 98, 188, 278)
names = ("Child", "Right", "Left", "Base")
s = [g("fade", .2, bold(14, 18, "Right forgets super", 13, LW, "start"))]
for x, name in zip(xs, names):
    s.append(g("up", .2, node(x, 28, 74, 34, name, MID, fs=13)))
s.append(arrow(83, 45, 96, 45, t_rule, LIME, 2.5))
s.append(g("fade", t_forg, node(98, 28, 74, 34, "Right", CORAL, fs=13)))
for x, name in zip(xs[2:], names[2:]):
    s.append(g("fade", t_never, node(x, 28, 74, 34, name, G, MID, MUT, 13)))
s.append(g("pop", t_stop, badge(180, 45, False, 10)))
s.append(g("fade", t_stop, bold(14, 88, "trail:", 13, MUT, "start")))
for k, name in enumerate(("Child", "Right")):
    s.append(g("pop", t_stop + .2 * k + .1, chip(58 + 72 * k, 72, 66, name, LIME, G, None, 24, 13, True)))
# calling a parent by name
s.append(g("fade", t_name, bold(14, 134, "Child calls Left by name", 13, LW, "start")))
for x, name in zip(xs, names):
    s.append(g("up", t_name, node(x, 164, 74, 34, name, MID, G if name == "Right" else P, MUT if name == "Right" else LW, 13)))
s.append(f'<path class="draw" style="--d:{t_name + .5:.2f}s" pathLength="1" d="M45 162 C60 130 210 130 225 160 {head(200, 134, 225, 160)}" '
         f'fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>')
s.append(arrow(263, 181, 276, 181, t_name + .9, LIME, 2.5))
s.append(g("fade", t_name + .7, bold(14, 224, "trail:", 13, MUT, "start")))
for k, name in enumerate(("Child", "Left", "Base")):
    s.append(g("pop", t_name + .9 + .2 * k, chip(58 + 72 * k, 208, 66, name, LIME, G, None, 24, 13, True)))
s.append(g("up", t_add, chip(52, 254, 256, "super.ping() passes it on", P, LIME, LIME, 32, 14, True)))
figs["CutLine"] = "".join(s)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures;", "narration timings" if CARDS else "placeholder timings")
