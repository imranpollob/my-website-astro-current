"""Generate the solidity-evm short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-evm/figures.py src/components/shorts/figures/solidity-evm
Solidity on the cards is read from the checked snippets in src/ and the OpenZeppelin copy in lib/.
Instructions and bytes are read from cmd/*.out, which the checker compares with a real run.
Animation timings come from the narration's word timings in public/shorts/solidity-evm/audio/manifest.json;
without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "solidity-evm"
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


def T(card, phrase, fallback, nth=0):
    """Start time of the nth occurrence of phrase in a card's body (card 1 is the cover)."""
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
    hits = [i for i in range(start, len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    if len(hits) <= nth:
        raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")
    return c["words"][hits[nth]][0]


# ---------- checked sources ----------
def read(path):
    return open(os.path.join(HERE, path)).read()


def has(path, *lines):
    """Each shown line must be in the checked file."""
    have = [l.strip() for l in read(path).split("\n")]
    for l in lines:
        assert l.strip() in have, (path, l)
    return list(lines)


def shown(path, tag):
    lines = read(path).split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// show: {tag}")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == f"// end: {tag}")
    part = lines[a + 1:b]
    return [l[4:] for l in part]


def listing(name):
    """offset -> instruction, from a checked command output."""
    out = {}
    for l in read(f"cmd/{name}.out").split("\n"):
        if l.strip():
            off, ins = l.split(": ", 1)
            out[int(off, 16)] = ins
    return out


NINE = listing("nine")
DISP = listing("dispatcher")
CHECKED = listing("checked")
assert [NINE[k] for k in (0, 2, 4, 5, 7, 8)] == ["PUSH1 0x02", "PUSH1 0x03", "ADD", "PUSH1 0x00", "SSTORE", "STOP"]
assert [CHECKED[k] for k in (0x19d, 0x1a2, 0x1a7, 0x182)] == ["SUB", "GT", "JUMPI", "REVERT"]
NINE_BYTES = "600260030160005500"
assert f"0x{NINE_BYTES}" in read("cmd/nine.sh") and f'hex"{NINE_BYTES}"' in read("test/Evm.t.sol")
CODE_HEX = read("cmd/bytecode.out").strip()[2:]
HUGE = "115792089237316195423570985008687907853269984665640564039457584007913129639929"
assert int(HUGE) == 2 ** 256 - 7 and len(HUGE) == 78 and f'"{HUGE}"' in read("test/Evm.t.sol")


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


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def code(x, y, s, fs=14, fill=LW, anchor="middle", weight=600):
    return txt(x, y, s, fs, fill, anchor, code=True, weight=weight)


def pill(x, y, w, h, s, stroke=LIME, ink=LW, fs=14, fill=P, is_code=True):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=is_code, weight=600)


def caption(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def path(d_path, color=LW, w=3):
    return f'<path d="{d_path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def drawn(d_path, d, color=LW, w=3):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{d_path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def down_arrow(x, y1, y2, d, color=LW):
    return drawn(f"M{x} {y1} V{y2} m-7 -8 l7 8 l7 -8", d, color)


def up_arrow(x, y1, y2, d, color=LW):
    return drawn(f"M{x} {y1} V{y2} m-7 8 l7 -8 l7 8", d, color)


KEYWORDS = ("function", "external", "pure", "returns", "return", "uint256", "assembly")


def colour(line):
    parts = []
    for tok in re.split(r"(\W+)", line):
        if not tok:
            continue
        col = LIME if tok in KEYWORDS else LW
        if parts and (parts[-1][1] == col or not tok.strip()):
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        else:
            parts.append((tok, col))
    return parts


def code_line(x, y, line, fs=13):
    """One line of code; the indent becomes an x offset, because SVG drops leading spaces."""
    body = line.lstrip()
    x += (len(line) - len(body)) * 4
    assert x + len(body) * fs * 0.6 <= 352, line
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in colour(body))
    return f'<text class="code" x="{x:g}" y="{y:g}" font-size="{fs}" fill="{LW}">{spans}</text>'


def window(y, h, x=8, w=344):
    return (rect(x, y, w, h, P, 12, MID)
            + f'<circle cx="{x + 18}" cy="{y + 14}" r="4" fill="{CORAL}"/><circle cx="{x + 32}" cy="{y + 14}" r="4" fill="{MUT}"/>'
            + f'<circle cx="{x + 46}" cy="{y + 14}" r="4" fill="{LIME}"/>')


figs = {}

# ---------- cover ----------
def plate(x, y, v, w=110, fill=LW, ink=G):
    return rect(x, y, w, 30, fill, 8) + code(x + w / 2, y + 21, v, 16, ink)


# the real opening of the compiled Counter: PUSH1 0x80, PUSH1 0x40, MSTORE
assert CODE_HEX.startswith("6080604052")
has("src/Counter.sol", "contract Counter {")
cov = [g("up", 0.1, pill(90, 14, 180, 36, "contract Counter", fs=15)),
       down_arrow(180, 56, 84, 0.4, LIME), g("fade", 0.5, txt(236, 76, "compiler", 14, MUT))]
for i in range(5):
    cov.append(g("pop", 0.7 + 0.12 * i, pill(68 + i * 46, 92, 40, 36, CODE_HEX[2 * i:2 * i + 2], stroke=MID, fs=15)))
cov += [down_arrow(180, 134, 180, 1.3, LIME),
        g("fade", 1.6, plate(125, 226, "0x80")), g("fade", 1.9, plate(125, 192, "0x40", fill=LIME)),
        g("fade", 2.1, path("M112 262 H248", MUT, 4)), g("fade", 2.2, txt(290, 228, "stack", 14, MUT))]
figs["Cover"] = "\n".join(cov)

# ---------- 2. same subtraction, two endings ----------
c = 2
sol = has("src/Subtract.sol", "        return a - b;")[0].strip()
asm = shown("src/Subtract.sol", "raw")[3:6]
assert [l.strip() for l in asm] == ["assembly {", "r := sub(a, b)", "}"]
t_two, t_plain, t_rev, t_asm, t_end = T(c, "Take three minus ten", 0.4), T(c, "plain Solidity", 2.2), T(c, "reverts", 4.0), T(c, "inside an assembly", 5.8), T(c, "Will it end", 8.0)
figs["TwoEndings"] = "\n".join([
    g("pop", t_two + 0.5, pill(110, 6, 140, 34, "a = 3, b = 10", fs=13)),
    g("up", t_plain, window(52, 70) + code_line(24, 104, sol, 14) + bold(336, 72, "plain Solidity", 13, MUT, "end")),
    g("pop", t_rev, pill(226, 86, 110, 28, "✗ reverts", stroke=CORAL, ink=CORAL, is_code=False)),
    g("up", t_asm, window(136, 106) + "".join(code_line(24, 180 + 20 * i, l[4:], 14) for i, l in enumerate(asm))
      + bold(336, 156, "assembly", 13, MUT, "end")),
    g("pop", t_end, pill(260, 184, 76, 44, "?", stroke=LIME, ink=LIME, fs=24, is_code=False)),
    caption("Same numbers. Same ending?", t_end + 0.5, y=274),
])

# ---------- 4. the chain runs bytecode ----------
c = 4
src_lines = has("src/Counter.sol", "    function add(uint256 n) external {", "        count += n;", "    }")
t_comp, t_long, t_stored, t_recipe = T(c, "compiler turns", 0.6), T(c, "long list", 2.2), T(c, "That is what", 4.0), T(c, "recipe rewritten", 6.2)
rows = [CODE_HEX[i:i + 16] for i in range(0, 64, 16)]
el = [g("up", 0.2, window(4, 90) + "".join(code_line(24, 44 + 19 * i, l[4:], 13) for i, l in enumerate(src_lines))),
      down_arrow(110, 100, 128, t_comp, LIME), g("fade", t_comp, bold(190, 120, "compiler", 14, LIME))]
el.append(g("fade", t_long - 0.3, rect(8, 134, 344, 112, P, 12, MID)))
for r, row in enumerate(rows):
    pairs = " ".join(row[i:i + 2] for i in range(0, 16, 2))
    el.append(g("fade", t_long + 0.3 * r, code(180, 160 + 22 * r, pairs, 15, LW if r % 2 == 0 else MUT, weight=400)))
el.append(g("fade", t_stored, bold(180, 264, "stored at the contract's address ⋯", 14, LW)))
el.append(caption("The chain holds bytes, not source.", t_recipe))
figs["ChainRunsBytes"] = "\n".join(el)

# ---------- 5. nine bytes ----------
c = 5
t_nine, t_op, t_num, t_pc = T(c, "program of nine bytes", 0.4), T(c, "called an opcode", 2.2), T(c, "carries a number", 4.0), T(c, "program counter", 6.0)
BYTES = [NINE_BYTES[i:i + 2] for i in range(0, 18, 2)]
IS_OP = [True, False, True, False, True, True, False, True, True]
bx = lambda i: 11 + i * 38
el = [g("fade", 0.2, bold(180, 22, "nine bytes", 14, MUT))]
for i, b in enumerate(BYTES):
    el.append(g("pop", t_nine + 0.08 * i, rect(bx(i), 56, 34, 40, P, 7, MID) + code(bx(i) + 17, 82, b, 16)))
for i, b in enumerate(BYTES):
    if IS_OP[i]:
        el.append(g("fade", t_op, rect(bx(i), 56, 34, 40, "none", 7, LIME, 3)))
    else:
        el.append(g("fade", t_num, rect(bx(i), 56, 34, 40, LW, 7) + code(bx(i) + 17, 82, b, 16, G)))
el.append(g("fade", t_op, rect(34, 112, 14, 14, "none", 3, LIME, 3) + txt(56, 124, "opcode", 13, LW, "start")))
el.append(g("fade", t_num, rect(230, 112, 14, 14, LW, 3) + txt(252, 124, "pushed number", 13, LW, "start")))
# program counter walks the six instructions
starts = [0, 2, 4, 5, 7, 8]
times = [t_pc + 0.6 * k for k in range(6)]
inner = f'<path d="M{bx(8) + 17} 52 l-8 -12 h16 z" fill="{LIME}"/>'
for k in range(5, 0, -1):
    inner = g("move", times[k], inner, f";--dx:{(starts[k - 1] - starts[k]) * 38}px")
el.append(g("fade", times[0], inner))
el.append(g("fade", t_pc, rect(40, 148, 280, 96, P, 12, MID) + txt(180, 170, "running now", 13, MUT)))
say = ["push the number 2", "push the number 3", "add two values", "push the number 0", "save into storage", "halt"]
names = [NINE[s] for s in starts]
for k in range(6):
    box = code(180, 202, names[k], 20, LIME) + txt(180, 228, say[k], 13, LW)
    el.append(during(times[k], times[k + 1] - 0.05, box) if k < 5 else g("fade", times[k], box))
el.append(caption("One byte names the instruction.", times[5] + 0.3, y=276))
figs["NineBytes"] = "\n".join(el)

# ---------- 6. a pile of plates ----------
c = 6
t_names, t_pile, t_add, t_take, t_bits, t_max = (T(c, "no named variables", 0.3), T(c, "pile of plates", 2.0), T(c, "add to the top", 3.6),
                                                 T(c, "take from the top", 5.0), T(c, "Each plate", 6.4), T(c, "at most", 8.4))
def stack_plate(level, v, fill=LW, w=150, x=60):
    return rect(x, 224 - level * 40, w, 36, fill, 9) + code(x + w / 2, 248 - level * 40, v, 17, G)

el = [g("fade", 0.3, path("M46 264 H224", MUT, 4)),
      g("fade", t_names, bold(180, 22, "no names, only a pile", 14, MUT))]
el.append(g("fade", t_pile, g("drop", t_pile, stack_plate(0, "9"))))
el.append(g("fade", t_pile + 0.5, g("drop", t_pile + 0.5, stack_plate(1, "42"))))
el.append(g("fade", t_add, g("drop", t_add, stack_plate(2, "7"))))
el.append(g("fade", t_add + 0.6, g("drop", t_add + 0.6, during(0, max(t_take + 0.2, t_add + 1.2), stack_plate(3, "1", LIME)))))
el.append(during(t_add, t_take, bold(290, 128, "add on top", 14, LIME)))
el.append(g("fade", t_take, bold(290, 152, "take from top", 14, LIME) + path("M236 148 H220 m8 -7 l-8 7 l8 7", LIME)))
el.append(g("fade", t_bits, rect(232, 186, 120, 46, P, 10, LIME) + code(292, 206, "256 bits", 14, LW) + txt(292, 224, "per plate", 13, MUT)))
el.append(caption("At most 1024 plates.", t_max, y=290))
figs["PlateStack"] = "\n".join(el)

# ---------- 7 and 8. walk the nine bytes ----------
OFFS = [0, 2, 4, 5, 7, 8]
LY = lambda i: 46 + 34 * i


def program():
    out = [rect(8, 4, 156, 228, P, 12, MID), txt(86, 24, "instructions", 13, MUT)]
    for i, o in enumerate(OFFS):
        out.append(code(24, LY(i) + 5, NINE[o], 14, LW, "start", 400))
    return "".join(out)


def mark(i, a, b=None):
    box = rect(14, LY(i) - 13, 144, 26, "none", 6, LIME, 3)
    return during(a, b, box) if b else g("fade", a, box)


def sp(level, v, fill=LW, ink=G):
    """A plate in the walk's stack; level 0 is the bottom."""
    y = 116 - level * 40
    return rect(200, y, 128, 34, fill, 9) + code(264, y + 23, v, 18, ink)


def frame():
    return (program() + txt(264, 24, "stack", 13, MUT) + path("M190 156 H338", MUT, 4)
            + rect(184, 172, 168, 60, P, 10, MID) + txt(268, 193, "storage, slot 0", 13, MUT))


c = 7
t2, t3, ta, t5 = T(c, "Push two", 0.4), T(c, "Push three", 2.4), T(c, "Add takes", 4.4), T(c, "puts back five", 5.6)
t_name = T(c, "Nothing has a name", 7.0)
el = [frame(), code(268, 219, "0", 18, MUT),
      mark(0, t2, t3), mark(1, t3, ta), mark(2, ta),
      during(t2 + 0.2, t5 - 0.15, g("drop", t2 + 0.2, sp(0, "2"))),
      during(t3 + 0.2, t5 - 0.15, g("drop", t3 + 0.2, sp(1, "3"))),
      during(ta + 0.3, t5 - 0.15, g("fade", ta + 0.3, rect(196, 72, 136, 82, "none", 10, LIME, 2, True))),
      g("pop", t5, sp(0, "5", LIME)),
      caption("Take two values, put back one.", t_name, y=272)]
figs["WalkAdd"] = "\n".join(el)

c = 8
t0, ts, tw, tstop, tgone, tstay = (T(c, "Push zero", 0.4), T(c, "store instruction", 3.0), T(c, "writes five", 5.0),
                                   T(c, "Stop ends", 6.6), T(c, "stack is thrown", 8.0), T(c, "five stays", 9.4))
taken = tw - 0.1
el = [frame(),
      mark(3, t0, ts), mark(4, ts, tstop), mark(5, tstop),
      during(0.1, taken, code(268, 219, "0", 18, MUT)),
      during(0.1, taken, sp(0, "5", LIME)),
      during(t0 + 0.2, taken, g("drop", t0 + 0.2, sp(1, "0") + txt(321, 99, "slot", 13, G, "end"))),
      during(ts + 0.2, taken, g("fade", ts + 0.2, rect(196, 72, 136, 82, "none", 10, LIME, 2, True))),
      move(tw, tw + 0.05, 0, -90, code(268, 219, "5", 22, LIME)),
      g("fade", tstop + 0.5, txt(264, 134, "call over", 14, MUT)),
      g("fade", tstay, rect(184, 172, 168, 60, "none", 10, LIME, 3)),
      caption("The stack is gone. The 5 stays.", tstay + 0.2, y=272)]
figs["WalkStore"] = "\n".join(el)

# ---------- 9. four places ----------
c = 9
ts, td, tc, tv, tl = (T(c, "The stack is", 0.3), T(c, "Memory is", 2.6), T(c, "Calldata is", 5.2), T(c, "Storage is", 7.4), T(c, "only storage", 9.0))


def room(x, y, name, analogy, ops, life, life_col=MUT):
    out = rect(x, y, 168, 126, P, 12, MID)
    out += code(x + 12, y + 24, name, 16, LIME, "start") + txt(x + 12, y + 44, analogy, 13, LW, "start")
    for i, o in enumerate(ops):
        out += rect(x + 10, y + 54 + 24 * i, 148, 21, G, 5) + code(x + 84, y + 69 + 24 * i, o, 13)
    return out + txt(x + 12, y + 118, life, 13, life_col, "start")


figs["FourPlaces"] = "\n".join([
    g("up", ts, room(8, 6, "stack", "your hands", ["PUSH", "ADD"], "while it runs")),
    g("up", td, room(184, 6, "memory", "your desk", ["MLOAD", "MSTORE"], "wiped after call")),
    g("up", tc, room(8, 140, "calldata", "the input", ["CALLDATALOAD"], "read only")),
    g("up", tv, room(184, 140, "storage", "the vault", ["SLOAD", "SSTORE"], "lasts")),
    g("fade", tl, rect(184, 140, 168, 126, "none", 12, LIME, 4)),
    caption("Instructions are the doors.", tl + 0.3, y=288),
])

# ---------- 10. the dispatcher, real instructions ----------
c = 10
tr, tcmp, tj, tdisp = T(c, "reads the four byte", 2.0), T(c, "compares it", 5.0), T(c, "jumps on a match", 7.0), T(c, "dispatcher", 8.6)
offs = [0x1a, 0x1b, 0x1d, 0x1e, 0x1f, 0x24, 0x25, 0x28, 0x29, 0x2a, 0x2f, 0x30, 0x33]
DY = lambda i: 40 + 19.4 * i


def band(a, b, i0, n, d_out=None):
    box = rect(14, DY(i0) - 14, 160, 19.4 * n + 1, MID, 5)
    return during(a, d_out, box) if d_out else g("fade", a, box)


el = [rect(8, 2, 344, 290, P, 12, MID), txt(22, 20, "from the real bytecode", 13, MUT, "start"),
      band(tr, None, 0, 3, tcmp), band(tcmp, None, 4, 3, tcmp + 1.1), band(tcmp + 1.1, None, 9, 3, tj),
      band(tj, None, 7, 1), band(tj, None, 12, 1)]
for i, o in enumerate(offs):
    el.append(g("fade", 0.2 + 0.05 * i, code(22, DY(i), DISP[o], 13, LW, "start", 400)))


def note(i0, n, label, d):
    y0, y1 = DY(i0) - 12, DY(i0 + n - 1) + 4
    return g("fade", d, path(f"M180 {y0:g} h8 V{y1:g} h-8", LIME, 2) + bold(196, (y0 + y1) / 2 + 5, label, 13, LW, "start"))


el += [note(0, 3, "first 4 bytes", tr), note(4, 4, "is it count()?", tcmp), note(9, 4, "is it add(uint256)?", tcmp + 1.1),
       g("fade", tdisp, bold(338, 20, "the dispatcher", 14, LIME, "end"))]
figs["SwitchboardCode"] = "\n".join(el)

# ---------- 11. routing one call ----------
c = 11
tarr, tf, tm, tjump, tno = (T(c, "A call to add", 0.3), T(c, "first comparison", 2.0), T(c, "second matches", 4.0),
                            T(c, "jumps to the code", 5.4), T(c, "matches nothing", 7.6))


def row(y, name, sel):
    return rect(30, y, 300, 38, P, 9, MID) + code(46, y + 24, name, 14, LW, "start") + code(286, y + 24, sel, 14, MUT, "end")


add_sel = DISP[0x2a].split()[1][2:]
count_sel = DISP[0x1f].split()[1][2:]
assert add_sel == "1003e2d2" and count_sel == "06661abd"
figs["CallRouted"] = "\n".join([
    move(tarr, tarr + 0.1, 0, -30, pill(96, 14, 168, 32, add_sel + " + 5", stroke=LIME, fs=14)),
    g("fade", tarr, txt(180, 11, "a call to add(5)", 13, MUT)),
    g("up", 0.3, row(60, "count()", count_sel)),
    g("up", 0.5, row(106, "add(uint256)", add_sel)),
    g("pop", tf + 0.5, bold(311, 86, "✗", 20, CORAL)),
    g("fade", tm, rect(30, 106, 300, 38, "none", 9, LIME, 3)),
    g("pop", tm + 0.3, bold(311, 132, "✓", 20, LIME)),
    down_arrow(180, 148, 170, tjump, LIME),
    g("pop", tjump + 0.3, rect(96, 174, 168, 36, LIME, 9) + bold(180, 197, "run the code for add", 14, G)),
    g("fade", tno, rect(30, 228, 300, 56, P, 10, CORAL, 2, True) + code(46, 250, "deadbeef", 14, LW, "start")
      + txt(314, 250, "matches nothing", 13, MUT, "end")),
    g("pop", tno + 0.9, bold(180, 273, "✗ REVERT", 15, CORAL)),
])

# ---------- 12. a safety check is instructions ----------
c = 12
trev, tstop, tundo, tdata, tsub, tbig, tjmp = (T(c, "Revert is an opcode", 0.3), T(c, "stops the run", 1.6), T(c, "undoes the changes", 2.6),
                                              T(c, "returns the error", 3.6), T(c, "after the subtract", 6.4), T(c, "result is bigger", 7.8),
                                              T(c, "jump to the revert", 10.0))


def step(y, op, what):
    return rect(24, y, 260, 38, P, 9, MID) + code(40, y + 24, op, 15, LIME, "start") + txt(108, y + 24, what, 13, LW, "start")


el = [g("pop", trev, rect(24, 10, 312, 64, P, 12, CORAL) + code(40, 36, "REVERT", 17, CORAL, "start"))]
for x, s, d in ((40, "stop", tstop), (116, "undo", tundo), (192, "error data", tdata)):
    w = 66 if s != "error data" else 128
    el.append(g("pop", d, pill(x, 44, w, 24, s, stroke=MID, fs=13, fill=G, is_code=False)))
el += [g("up", tsub - 0.6, step(96, "SUB", "3 − 10 = a huge number")),
       down_arrow(154, 138, 152, tbig - 0.2, MUT),
       g("up", tbig, step(156, "GT", "is the result above 3? yes")),
       down_arrow(154, 198, 212, tjmp - 0.2, MUT),
       g("up", tjmp, step(216, "JUMPI", "so jump to the revert")),
       drawn("M288 235 H344 V42 H338 m8 -7 l-8 7 l8 7", tjmp + 0.5, CORAL),
       g("fade", tjmp + 1.0, rect(24, 10, 312, 64, "none", 12, CORAL, 4)),
       caption("Simplified: the check, in bytecode.", tjmp + 0.9, y=284, color=MUT, fs=13)]
figs["RevertCheck"] = "\n".join(el)

# ---------- 13. assembly is the manual gearbox ----------
c = 13
raw = shown("src/Subtract.sol", "raw")
tin, tyul, tbox, tmove, tbehind = (T(c, "Inline assembly puts", 0.3), T(c, "called Yul", 2.8), T(c, "manual gearbox", 4.6),
                                   T(c, "control every move", 6.2), T(c, "safety checks stay", 7.6))
assert len(raw) == 7
el = [g("up", 0.2, window(4, 166)),
      g("fade", tin, rect(16, 84, 328, 57, MID, 6)),
      g("up", 0.3, "".join(code_line(22, 40 + 19 * i, l, 13) for i, l in enumerate(raw))),
      g("pop", tyul, pill(276, 100, 60, 28, "Yul", stroke=LIME, ink=LIME, is_code=False)),
      g("up", tbox, rect(8, 182, 168, 72, P, 10, MID) + bold(92, 206, "Solidity: a − b", 14, LW)),
      g("fade", tbox, pill(34, 216, 116, 28, "check ✓", stroke=LIME, ink=LIME, is_code=False)),
      g("up", tmove, rect(184, 182, 168, 72, P, 10, LIME) + bold(268, 206, "Yul: sub(a, b)", 14, LW)),
      g("fade", tmove + 0.3, code(268, 236, "SUB, as is", 14, MUT)),
      g("pop", tbehind, pill(196, 216, 144, 28, "no check", stroke=CORAL, ink=CORAL, is_code=False, fill=P)),
      caption("More control, fewer guards.", tbehind + 0.5, y=282)]
figs["ManualGearbox"] = "\n".join(el)

# ---------- 14. it wraps ----------
c = 14
tpuz, tbelow, twrap, tdig, terr, tbal = (T(c, "Back to the puzzle", 0.2), T(c, "goes below zero", 1.8), T(c, "wraps around", 3.6),
                                         T(c, "seventy eight digits", 5.4), T(c, "No error", 7.0), T(c, "were a balance", 8.6))
el = [g("fade", tpuz, bold(180, 22, "3 − 10, one step at a time", 15, LW))]
for i, v in enumerate(["3", "2", "1", "0"]):
    d = tbelow - 0.2 + 0.25 * i
    el.append(g("pop", d, pill(44 + i * 72, 38, 56, 36, v, stroke=MID, fs=17)))
el.append(drawn("M318 56 H340 V92 H30 V118 m-7 -8 l7 8 l7 -8", twrap, CORAL))
for i, v in enumerate(["max", "−1", "−2", "−3", "−4", "−5", "−6"]):
    d = twrap + 0.5 + 0.18 * i
    last = i == 6
    el.append(g("pop", d, rect(10 + i * 49, 122, 45, 36, CORAL if last else P, 8, CORAL)
                + code(32.5 + i * 49, 145, v, 14, INK if last else LW)))
a, b = HUGE[:39], HUGE[39:]
el.append(g("up", tdig, rect(8, 170, 344, 62, P, 10, CORAL) + code(180, 196, a, 13, LW, weight=400) + code(180, 218, b, 13, LW, weight=400)))
el.append(g("pop", terr, bold(180, 256, "no error, no warning", 14, CORAL)))
el.append(caption("As a balance, this is nonsense.", tbal, y=284, color=LW, fs=14))
figs["SilentWrap"] = "\n".join(el)

# ---------- 15. passing an error on ----------
c = 15
line = has("lib/openzeppelin-contracts/contracts/utils/LowLevelCall.sol", "            revert(fmp, returndatasize())")[0].strip()
assert "LowLevelCall.bubbleRevert();" in read("src/Relay.sol") and "error TooSmall(uint256 sent);" in read("src/Relay.sol")
assert read("cmd/selector.out").strip() == "0x42128ec3"
tspeed, toz, tpass, texact, tread = (T(c, "for speed", 1.0), T(c, "OpenZeppelin uses", 3.6), T(c, "pass on", 5.0),
                                     T(c, "exactly as it came", 6.6), T(c, "check every rule", 9.0))
el = [g("up", 0.2, rect(60, 6, 240, 40, P, 10, MID) + bold(180, 31, "your caller", 14, LW)),
      g("up", 0.4, rect(20, 90, 320, 66, P, 10, LIME) + bold(34, 110, "Relay, using OpenZeppelin", 13, MUT, "start")),
      g("fade", toz, code(180, 140, line, 13, LW, weight=400)),
      g("up", 0.6, rect(60, 204, 240, 48, P, 10, CORAL) + bold(180, 223, "called contract", 13, MUT)
        + code(180, 243, "revert TooSmall(7)", 14, CORAL)),
      down_arrow(332, 40, 82, tspeed, MUT), down_arrow(332, 162, 206, tspeed + 0.8, MUT),
      g("fade", tspeed, txt(332, 30, "call", 13, MUT)),
      up_arrow(32, 222, 166, tpass, CORAL), up_arrow(32, 84, 30, tpass + 0.7, CORAL),
      move(tpass + 0.3, tpass + 0.8, 0, 100, pill(76, 165, 208, 30, "42128ec3 + 7", stroke=CORAL, fs=14)),
      move(tpass + 1.4, tpass + 1.6, 0, 110, pill(76, 55, 208, 30, "42128ec3 + 7", stroke=CORAL, fs=14)),
      g("fade", texact + 0.4, txt(318, 75, "same", 13, LIME, "end") + txt(318, 185, "same", 13, LIME, "end")),
      caption("In assembly, you check the rules.", tread, y=282)]
figs["PassItOn"] = "\n".join(el)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
