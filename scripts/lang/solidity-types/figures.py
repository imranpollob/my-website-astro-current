"""Generate the solidity-types short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-types/figures.py src/components/shorts/figures/solidity-types
Code shown on the cards is read from the checked files next to this one (the lines between the
[name] and [end] comments), and compiler errors from fail/*.err. Every value on a card is asserted
in test/Types.t.sol. Animation timings come from the narration's word timings in
public/shorts/solidity-types/audio/manifest.json; without it, placeholder times are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "solidity-types"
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


def T(card, phrase, fallback):
    """Start time of the first occurrence of phrase in a card's body (card 1 is the cover)."""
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
    for i in range(start, len(words) - len(ph) + 1):
        if words[i:i + len(ph)] == ph:
            return c["words"][i][0]
    raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")


# ---------- checked sources ----------
def snippet(path, tag):
    lines = open(os.path.join(HERE, path)).read().split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// [{tag}]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    part = lines[a + 1:b]
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    return [l[cut:] for l in part]


def error_lines(name, width):
    """The checked compiler error, wrapped to width characters."""
    words = open(os.path.join(HERE, "fail", name + ".err")).read().split()
    out = [""]
    for w in words:
        if out[-1] and len(out[-1]) + len(w) + 1 > width:
            out.append(w)
        else:
            out[-1] = (out[-1] + " " + w).strip()
    return out


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    """inner appears at t_show offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", code=False):
    return txt(x, y, s, fs, fill, anchor, code, 600)


def pill(x, y, w, h, s, fill=LW, ink=G, fs=14, stroke=None, dash=False, code=True):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def caption(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def swap(x, y, items, fs=18, anchor="middle"):
    """items: (text, time, colour). Each shows from its time and is replaced by the next one."""
    parts = []
    for k, (v, t, col) in enumerate(items):
        el = g("fade", t, bold(x, y, v, fs, col, anchor, True))
        if k < len(items) - 1:
            el = g("out", items[k + 1][1] - 0.1, el)
        parts.append(el)
    return "".join(parts)


def arrow(x1, y1, x2, y2, d, color=LW, w=3):
    a = math.atan2(y2 - y1, x2 - x1)
    h = "".join(f" M{x2:g} {y2:g} L{x2 - 9 * math.cos(a + s):.1f} {y2 - 9 * math.sin(a + s):.1f}" for s in (0.5, -0.5))
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}{h}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def coin(x, y, r=12, fill=LW):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}"/><circle cx="{x:g}" cy="{y:g}" r="{r - 4}" fill="none" stroke="{G}" stroke-width="1.5"/>'


KWS = (r"\b(?:function|public|pure|returns|return|uint256|uint16|uint8|int8|uint|bool|address|string|"
       r"type|ether|max|min)\b")


def code_window(lines, y0=6, lh=20, fs=13, hls=(), d0=0.2, bad=()):
    """lines: source lines. hls: (line indexes, time in, time out or None, colour)."""
    h = len(lines) * lh + 34
    out = [rect(8, y0, 344, h, P, 12, MID),
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for idxs, t_in, t_out, col in hls:
        a, b = min(idxs), max(idxs)
        r = rect(14, y0 + 44 + a * lh - 14.5, 332, (b - a + 1) * lh - 1, col, 4)
        out.append(during(t_in, t_out, r) if t_out is not None else g("fade", t_in, r))
    for i, line in enumerate(lines):
        lead = len(line) - len(line.lstrip(" "))
        assert 22 + (lead + len(line.strip())) * fs * 0.6 < 350, line
        parts = []
        for tok in re.split(f"({KWS})", line.strip()):
            if not tok:
                continue
            col = CORAL if i in bad else LIME if re.fullmatch(KWS, tok) else LW
            if parts and not tok.strip():  # keep a lone space with the word before it
                parts[-1] = (parts[-1][0] + tok, parts[-1][1])
            else:
                parts.append((tok, col))
        spans = "".join(f'<tspan fill="{col}">{esc(tok)}</tspan>' for tok, col in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + lead * fs * 0.6:g}" y="{y0 + 44 + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "".join(out)


def error_box(y, lines, d, lh=19):
    h = len(lines) * lh + 14
    out = rect(8, y, 344, h, CORAL, 10)
    out += "".join(txt(180, y + 20 + i * lh, l, 13, INK, code=True, weight=600) for i, l in enumerate(lines))
    return g("up", d, out)


figs = {}

# ---------- 1. Cover: a fraction is refused, whole wei is kept ----------
figs["Cover"] = "".join([
    g("pop", 0.2, bold(180, 78, "1.5", 62, LW, code=True)),
    f'<path class="draw" style="--d:.8s" pathLength="1" d="M122 88 L238 28" stroke="{CORAL}" stroke-width="7" stroke-linecap="round" fill="none"/>',
    arrow(180, 102, 180, 142, 1.2, LIME, 4),
    g("up", 1.5, rect(16, 156, 328, 76, P, 14, LIME, 3)
      + bold(180, 190, "1500000000000000000", 20, LIME, code=True)
      + bold(180, 217, "wei", 16, LW)),
    caption("Whole numbers only.", 2.0, y=272, color=MUT, fs=16),
])

# ---------- 2. The puzzle ----------
c = 2
fee = snippet("src/Fee.sol", "fee")
t_shop, t_fn, t_div, t_mul, t_call, t_exp = (
    T(c, "A shop", 0.3), T(c, "This function", 2.0), T(c, "divides the amount", 3.0), T(c, "then multiplies", 5.0),
    T(c, "Call it", 7.0), T(c, "You might", 9.0))
el = [code_window(fee, y0=4, lh=19, hls=[([3], t_div, None, MID)])]
el.append(g("fade", t_shop, bold(180, 160, "fee: 3 percent", 14, MUT)))

el.append(g("up", t_fn, rect(130, 178, 100, 58, P, 12, LW) + bold(180, 213, "fee( )", 17, LW, code=True)))
el.append(move(t_call, t_call + 0.2, -60, 0, pill(12, 190, 68, 34, "99", LW, G, 18)))
el.append(arrow(86, 207, 124, 207, t_call + 0.6, LW))
el.append(arrow(236, 207, 274, 207, t_call + 1.0, LW))
el.append(g("pop", t_call + 1.4, pill(280, 190, 68, 34, "?", P, LIME, 20, LIME)))
el.append(g("up", t_exp, bold(180, 272, "you expect about 2.97", 15, LIME)))
figs["FeePuzzle"] = "".join(el)

# ---------- 4. The basic types ----------
c = 4
t_bool, t_uint, t_int, t_addr = (T(c, "A boolean", 0.3), T(c, "An unsigned", 2.5), T(c, "A signed", 5.5), T(c, "An address", 8.0))


def type_row(y, name, t, body):
    return (g("fade", 0.2 + y / 500, rect(8, y, 344, 62, P, 10, MID) + bold(20, y + 37, name, 15, LIME, "start", True))
            + g("up", t, body))


def number_line(y, x0, x1, zero, left=False):
    out = f'<path d="M{x0} {y} H{x1} m-7 -5 l7 5 l-7 5" fill="none" stroke="{LW}" stroke-width="2" stroke-linecap="round"/>'
    if left:
        out += f'<path d="M{x0 + 7} {y - 5} l-7 5 l7 5" fill="none" stroke="{LW}" stroke-width="2" stroke-linecap="round"/>'
    out += f'<circle cx="{zero}" cy="{y}" r="4" fill="{LIME}"/>'
    return out + txt(zero, y + 20, "0", 13, MUT, code=True)


el = [type_row(4, "bool", t_bool, g("pop", t_bool + 0.5, pill(128, 18, 82, 34, "true", LIME))
               + g("pop", t_bool + 1.0, pill(224, 18, 82, 34, "false", MUT, G)))]
el.append(type_row(74, "uint256", t_uint, number_line(98, 128, 320, 134)
                   + g("pop", t_uint + 0.8, f'<circle cx="230" cy="98" r="6" fill="{LIME}"/>' + bold(230, 89, "42", 13, LW, code=True))))
el.append(type_row(144, "int256", t_int, number_line(168, 128, 320, 224, left=True)
                   + g("pop", t_int + 0.8, f'<circle cx="166" cy="168" r="6" fill="{LW}"/>' + bold(166, 159, "-42", 13, LW, code=True))
                   + g("pop", t_int + 1.2, f'<circle cx="282" cy="168" r="6" fill="{LIME}"/>' + bold(282, 159, "42", 13, LW, code=True))))
el.append(type_row(214, "address", t_addr, g("fade", t_addr + 0.5, bold(230, 243, "0x3288…dAc6", 15, LW, code=True)
                                               + txt(230, 264, "20 bytes", 13, MUT))))
figs["BasicTypes"] = "".join(el)

# ---------- 5. Widths ----------
c = 5
limits = snippet("src/Values.sol", "limits")
assert limits == ["type(uint8).max,", "type(int8).min,", "type(int8).max,"]
t_u8, t_holds, t_top, t_signed, t_lo, t_hi, t_steps, t_top256, t_leave = (
    T(c, "An eight", 0.3), T(c, "holds zero", 1.5), T(c, "to two hundred and fiftyfive", 2.5), T(c, "A signed", 5.0),
    T(c, "minus one", 6.0), T(c, "to one hundred and twentyseven", 8.0), T(c, "Widths go", 10.0),
    T(c, "two hundred and fiftysix", 12.0), T(c, "Leave out", 14.0))
el = [g("fade", 0.2, bold(8, 22, "uint8", 15, LIME, "start", True) + txt(352, 22, "8 bits", 13, MUT, "end"))]
for i in range(8):
    x = 8 + i * 25
    el.append(g("fade", 0.3 + 0.04 * i, rect(x, 32, 22, 32, P, 4, MID) + bold(x + 11, 54, "0", 15, MUT, code=True)))
    el.append(g("pop", t_holds + 0.14 * i, rect(x, 32, 22, 32, LIME, 4) + bold(x + 11, 54, "1", 15, G, code=True)))
el.append(swap(284, 56, [("0", t_holds, LW), ("255", t_top + 0.4, LIME)], fs=24))
el.append(g("fade", t_signed, bold(8, 98, "int8", 15, LIME, "start", True)
            + f'<path d="M70 93 H290" stroke="{LW}" stroke-width="4" stroke-linecap="round"/>'
            + f'<path d="M180 85 V101" stroke="{LIME}" stroke-width="3"/>' + txt(180, 116, "0", 13, MUT, code=True)))
el.append(g("pop", t_lo, f'<circle cx="70" cy="93" r="7" fill="{LIME}"/>' + bold(70, 118, "-128", 14, LW, code=True)))
el.append(g("pop", t_hi, f'<circle cx="290" cy="93" r="7" fill="{LIME}"/>' + bold(290, 118, "127", 14, LW, code=True)))
for k, (bits, t) in enumerate(((8, t_steps), (16, t_steps + 0.4), (32, t_steps + 0.8), (256, t_top256))):
    y = 134 + k * 28
    el.append(g("fade", t, txt(48, y + 15, str(bits), 14, LW, "end", True)))
    el.append(g("grow", t, rect(58, y, bits * 1.14, 20, LIME if bits == 256 else LW, 4)))
el.append(g("fade", t_top256 + 0.6, txt(352, 196, "drawn to scale", 13, MUT, "end")))
el.append(g("up", t_leave, pill(60, 252, 240, 34, "uint means uint256", P, LW, 15, LIME)))
figs["WidthBoxes"] = "".join(el)

# ---------- 6. Fixed and dynamic bytes ----------
c = 6
t_fixed, t_hash, t_any, t_text = (T(c, "A fixed", 0.3), T(c, "just right", 2.5), T(c, "Plain bytes", 5.0), T(c, "meant for", 8.0))
digest = "1c8aff950685c2ed4bc3174f3472287b56d9517b9c948127319a09a7a36deac8"
assert digest in open(os.path.join(HERE, "test/Types.t.sol")).read()
pairs = [digest[i:i + 2] for i in range(0, 64, 2)]
el = [g("fade", 0.2, bold(8, 20, "bytes32", 15, LIME, "start", True) + txt(352, 20, "always 32 bytes", 13, MUT, "end"))]
for i, b in enumerate(pairs):
    x, y = 12 + (i % 8) * 42, 30 + (i // 8) * 28
    el.append(g("fade", 0.3 + 0.02 * i, rect(x, y, 39, 25, P, 4, MID, 1.5)))
    el.append(g("pop", t_hash + 0.04 * i, rect(x, y, 39, 25, LW, 4) + txt(x + 19.5, y + 17.5, b, 13, G, code=True, weight=600)))
el.append(g("fade", t_hash + 0.8, txt(180, 156, 'the hash of "hello"', 13, MUT)))
el.append(g("fade", t_any, bold(8, 188, "bytes, string", 15, LIME, "start", True) + txt(352, 188, "any length", 13, MUT, "end")))
word = "hello"
for i, ch in enumerate(word):
    t = t_any + 0.4 + 0.4 * i
    el.append(g("pop", t, rect(12 + i * 42, 200, 39, 36, LIME, 6) + bold(31.5 + i * 42, 224, ch, 17, G, code=True)))
el.append(swap(290, 226, [(f"{i + 1} bytes" if i else "1 byte", t_any + 0.4 + 0.4 * i, LW) for i in range(5)], fs=16))
el.append(caption("A string holds text.", t_text, y=272))
figs["FixedStretchy"] = "".join(el)

# ---------- 7. Zero values ----------
c = 7
zero = snippet("src/Values.sol", "zero")
assert [l.split()[-1] for l in zero] == ["open;", "count;", "owner;", "name;"]
t_never, t_bool, t_num, t_addr, t_str, t_null = (
    T(c, "A variable", 0.3), T(c, "A boolean", 2.5), T(c, "A number", 4.0), T(c, "An address", 5.5),
    T(c, "a string", 7.5), T(c, "no null", 9.0))
el = [code_window(zero, y0=4, lh=34,
                  hls=[([0], t_bool, t_num, MID), ([1], t_num, t_addr, MID), ([2], t_addr, t_str, MID), ([3], t_str, None, MID)])]
for k, (v, t) in enumerate((("false", t_bool), ("0", t_num), ("0x000…000", t_addr), ('""', t_str))):
    el.append(g("pop", t + 0.4, pill(246, 4 + 44 + k * 34 - 19, 96, 28, v, LIME, G, 13)))
el.append(g("up", t_null, pill(128, 206, 104, 40, "null", P, CORAL, 20, CORAL)))
el.append(f'<path class="draw" style="--d:{t_null + 0.5:.2f}s" pathLength="1" d="M118 248 L242 204" stroke="{CORAL}" stroke-width="5" stroke-linecap="round" fill="none"/>')
el.append(caption("Every type has a zero value.", t_null + 0.8, y=280))
figs["ZeroValues"] = "".join(el)

# ---------- 8. No fractions ----------
c = 8
half = snippet("fail/half.sol", "half")
t_nofloat, t_put, t_refuse, t_fixed, t_assign, t_count = (
    T(c, "no floating", 0.3), T(c, "Put one", 2.0), T(c, "compiler refuses", 4.0), T(c, "Fixed point", 5.5),
    T(c, "cannot give", 7.0), T(c, "So count", 9.0))
el = [g("fade", 0.4, pill(96, 2, 168, 32, "float  double", P, MUT, 15, MID)
      + f'<path d="M106 18 H254" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>')]
el.append(code_window(half, y0=44))
el.append(error_box(108, error_lines("half", 38), t_refuse))
el.append(g("up", t_fixed, rect(8, 204, 344, 48, P, 10, MID) + bold(20, 233, "ufixed", 15, LW, "start", True)
            + txt(148, 233, "declare ✓", 14, LIME)))
el.append(g("pop", t_assign, txt(276, 233, "give a value ✗", 14, CORAL, weight=600)))
el.append(caption("Count in whole small units.", t_count, y=282))
figs["NoFractions"] = "".join(el)

# ---------- 9. Wei ----------
c = 9
price = snippet("src/Money.sol", "price")
t_cents, t_wei, t_one, t_write, t_turns, t_whole = (
    T(c, "counting money", 0.4), T(c, "called wei", 3.0), T(c, "One ether is", 4.5), T(c, "Write one", 7.0),
    T(c, "compiler turns", 9.0), T(c, "whole number", 10.5))
el = [g("fade", t_cents, pill(8, 4, 160, 32, "$1 = 100 cents", P, MUT, 13, MID))]
el.append(g("pop", t_wei, pill(184, 4, 168, 32, "smallest: wei", LIME, G, 14)))
el.append(g("up", t_one, bold(180, 66, "1 ether = 1e18 wei", 18, LW, code=True)))
el.append(code_window(price, y0=80))
el.append(g("fade", 0.6, f'<path d="M40 170 H320" stroke="{LW}" stroke-width="3" stroke-linecap="round"/>'
            + "".join(f'<path d="M{x} 163 V177" stroke="{LW}" stroke-width="2"/>' + txt(x, 194, s, 13, MUT)
                      for x, s in ((40, "0"), (180, "1 ether"), (320, "2 ether")))))
el.append(move(t_write + 0.2, t_write + 0.6, -210, 0, f'<path d="M250 168 l-8 -13 h16 z" fill="{LIME}"/>' + bold(250, 151, "1.5", 14, LIME, code=True)))
el.append(arrow(250, 180, 205, 214, t_turns, LIME))
# the wei digits, appearing in groups of three
groups = ["1,", "500,", "000,", "000,", "000,", "000,", "000"]
assert int("".join(groups).replace(",", "")) == 15 * 10 ** 17
el.append(g("fade", t_turns, rect(8, 218, 344, 52, P, 10, LIME)))
x = 180 - sum(len(s) for s in groups) * 17 * 0.6 / 2
for k, s in enumerate(groups):
    el.append(g("pop", t_turns + 0.3 + 0.16 * k, bold(x, 250, s, 17, LIME, "start", True)))
    x += len(s) * 17 * 0.6
el.append(g("fade", t_whole, txt(180, 291, "wei, a whole number", 14, LW, weight=600)))
figs["WeiRuler"] = "".join(el)

# ---------- 10. Token decimals ----------
c = 10
t_bal, t_dec, t_draw, t_oz, t_six, t_stored = (
    T(c, "A token balance", 0.3), T(c, "decimals setting", 2.5), T(c, "draw the point", 4.0), T(c, "OpenZeppelin uses", 5.5),
    T(c, "With six", 7.5), T(c, "is stored as", 9.0))
digits = "1500000"
el = [g("fade", 0.2, txt(180, 20, "the contract stores", 13, MUT))]
for i, ch in enumerate(digits):
    x = 26 + i * 45
    el.append(g("pop", 0.3 + 0.08 * i, rect(x, 30, 38, 46, LW, 6) + bold(x + 19, 62, ch, 24, G, code=True)))
el.append(g("up", t_dec, pill(94, 112, 172, 32, "decimals", P, LW, 14, LIME)))
el.append(g("up", t_draw, rect(70, 172, 220, 72, "#fff", 14) + txt(180, 194, "wallet shows", 13, G)))
el.append(during(t_draw + 0.4, t_six + 1.4, bold(180, 226, "?", 24, G, code=True)))
el.append(during(t_oz, t_six, pill(94, 112, 172, 32, "default: 18", LIME, G, 14)))
el.append(g("pop", t_six, pill(94, 112, 172, 32, "decimals = 6", LIME, G, 14)))
# the point starts after the last digit and hops six places left
px = 26 + 45 - 3.5
el.append(move(t_six + 0.3, t_six + 0.9, 6 * 45, 0, f'<circle cx="{px:g}" cy="76" r="7" fill="{CORAL}" stroke="{G}" stroke-width="2"/>'))
el.append(g("fade", t_six + 1.2, "".join(
    f'<path d="M{26 + i * 45 + 8} 88 h22" stroke="{CORAL}" stroke-width="3" stroke-linecap="round"/>' for i in range(1, 7))))
el.append(g("pop", t_six + 1.5, bold(180, 229, "1.5 tokens", 22, G, code=True)))
el.append(g("fade", t_stored, caption("1.5 tokens is stored as 1500000", 0, y=276, fs=14)))
figs["TokenPoint"] = "".join(el)

# ---------- 11. The remainder ----------
c = 11
t_two, t_seven, t_gone, t_neg, t_minus = (
    T(c, "Divide two", 0.3), T(c, "Seven divided", 3.0), T(c, "half is gone", 5.0), T(c, "Negative results", 6.5),
    T(c, "so minus seven", 8.5))
el = [g("fade", 0.2, bold(150, 24, "7 / 2", 22, LW, code=True))]
el.append(g("fade", 0.3, rect(20, 44, 140, 66, P, 12, MID) + rect(200, 44, 140, 66, P, 12, MID)))
src = [(84 + 32 * i, 137) for i in range(7)]
dst = [(48, 77), (90, 77), (132, 77), (228, 77), (270, 77), (312, 77)]
for i, (hx, hy) in enumerate(dst):
    sx, sy = src[i]
    el.append(move(0.3 + 0.06 * i, t_seven + 0.2 + 0.1 * i, sx - hx, sy - hy, coin(hx, hy, 15)))
el.append(move(0.66, t_gone, src[6][0] - 180, src[6][1] - 137, coin(180, 137, 15, CORAL)))
el.append(g("pop", t_seven + 1.2, bold(222, 24, "= 3", 22, LIME, code=True)))
el.append(g("fade", t_gone, bold(180, 172, "left over: dropped", 14, CORAL)))
X = lambda v: 320 + v * 70
el.append(g("up", t_neg, f'<path d="M{X(-4)} 232 H{X(0)}" stroke="{LW}" stroke-width="3" stroke-linecap="round"/>'
            + "".join(f'<path d="M{X(v)} 225 V239" stroke="{LW}" stroke-width="2"/>' + txt(X(v), 256, str(v), 14, MUT, code=True)
                      for v in (-4, -3, -2, -1, 0))))
el.append(g("fade", t_minus, f'<circle cx="{X(-3.5)}" cy="232" r="6" fill="none" stroke="{MUT}" stroke-width="2"/>'
            + txt(X(-3.5), 217, "-3.5", 13, MUT, code=True)))
el.append(move(t_minus + 0.8, t_minus + 1.2, -35, 0, f'<circle cx="{X(-3)}" cy="232" r="8" fill="{LIME}"/>'))
el.append(g("pop", t_minus + 1.6, bold(180, 290, "-7 / 2 = -3, toward zero", 15, LIME)))
figs["RemainderLost"] = "".join(el)

# ---------- 12. Walk: two orders ----------
c = 12
walk = snippet("src/Fee.sol", "walk")
assert walk == ["uint256 amount = 99;", "uint256 a1 = amount / 100;", "uint256 a2 = a1 * 3;",
                "uint256 b1 = amount * 3;", "uint256 b2 = b1 / 100;"]
t_walk, t_first, t_zero, t_times, t_still, t_now, t_297, t_by, t_two, t_same = (
    T(c, "Walk the", 0.3), T(c, "Divide first", 2.0), T(c, "is zero", 3.5), T(c, "Zero times", 5.0), T(c, "still zero", 6.0),
    T(c, "Now multiply", 7.5), T(c, "is two hundred", 9.5), T(c, "Divide by", 11.5), T(c, "you get two", 13.0),
    T(c, "Same numbers", 14.5))
el = [code_window(walk, y0=4, lh=21, hls=[([0], t_walk, t_first, MID), ([1], t_first, t_times, MID), ([2], t_times, t_now, MID),
                                           ([3], t_now, t_by, MID), ([4], t_by, None, MID)])]
for y, name, col, a, b, va, vb, ta, tb in (
        (154, "divide first", CORAL, "a1", "a2", "0", "0", t_zero, t_still),
        (220, "multiply first", LIME, "b1", "b2", "297", "2", t_297, t_two)):
    el.append(g("fade", t_first if col == CORAL else t_now, rect(8, y, 344, 56, P, 10, col) + bold(20, y + 33, name, 14, col, "start")
                + txt(176, y + 20, a, 13, MUT, code=True) + txt(284, y + 20, b, 13, MUT, code=True)
                + txt(230, y + 43, "→", 16, MUT)))
    el.append(g("pop", ta, bold(176, y + 46, va, 22, LW, code=True)))
    el.append(g("pop", tb, bold(284, y + 46, vb, 22, col, code=True)))
el.append(caption("Multiply first, then divide.", t_same, y=294, fs=14))
figs["FeeWalk"] = "".join(el)

# ---------- 13. Widening and narrowing ----------
c = 13
narrow = snippet("fail/narrow.sol", "narrow")
t_small, t_conv, t_other, t_refuse, t_write = (
    T(c, "A small", 0.3), T(c, "converts it", 3.0), T(c, "Going the", 5.0), T(c, "compiler refuses", 7.0),
    T(c, "You have", 8.5))
el = [g("fade", 0.2, bold(52, 22, "uint8", 14, LW, code=True) + rect(16, 30, 72, 44, P, 8, LW)
        + bold(256, 22, "uint16", 14, LW, code=True) + rect(184, 30, 144, 44, P, 8, LW))]
el.append(g("fade", 0.6, bold(52, 59, "44", 20, LW, code=True)))
el.append(arrow(98, 52, 174, 52, t_conv, LIME))
el.append(move(t_conv + 0.2, t_conv + 0.6, -204, 0, bold(256, 59, "44", 20, LIME, code=True)))
el.append(g("pop", t_conv + 1.0, bold(136, 42, "free ✓", 14, LIME)))
el.append(g("fade", t_other, code_window(narrow, y0=90, d0=t_other, hls=[([1], t_refuse, None, MID)])))
el.append(error_box(176, error_lines("narrow", 40), t_refuse))
el.append(g("up", t_write, pill(52, 250, 256, 36, snippet("src/Casts.sol", "shrink")[1], P, LIME, 14, LIME)))
figs["WidenNarrow"] = "".join(el)

# ---------- 14. The cut ----------
c = 14
shrink = snippet("src/Casts.sol", "shrink")
assert shrink == ["uint16 big = 300;", "uint8 small = uint8(big);"]
t_turn, t_only, t_get, t_no, t_check = (
    T(c, "Turn three", 0.3), T(c, "only the", 3.0), T(c, "You get", 5.5), T(c, "conversion does not", 9.0),
    T(c, "Check that", 11.0))
guard = snippet("src/Casts.sol", "guard")
assert guard == ["require(big <= type(uint8).max);"]
bits = format(300, "016b")
assert int(bits[8:], 2) == 44
el = [code_window(shrink, y0=4)]
el.append(g("fade", 0.4, txt(14, 102, "300 in 16 bits", 13, MUT, "start")))
BX = lambda i: 12 + i * 21 + (4 if i >= 8 else 0)
for i, b in enumerate(bits):
    cellx = BX(i)
    face = lambda fill, ink: rect(cellx, 110, 18, 30, fill, 4) + bold(cellx + 9, 131, b, 14, ink, code=True)
    if i < 8:
        el.append(during(0.4 + 0.03 * i, t_only + 0.4, face(LW, G)))
        el.append(g("fade", t_only + 0.4, rect(cellx, 110, 18, 30, "none", 4, MID, 1.5, True)))
        fallen = rect(cellx, 156, 18, 30, P, 4, CORAL, 1.5) + bold(cellx + 9, 177, b, 14, CORAL, code=True)
        el.append(move(t_only + 0.4, t_only + 0.5, 0, -46, fallen))
    else:
        el.append(g("fade", 0.4 + 0.03 * i, face(LW, G)))
        el.append(g("fade", t_only + 0.2 + 0.05 * (i - 8), face(LIME, G)))
el.append(g("fade", t_only + 1.2, txt(96, 204, "cut off", 14, CORAL, weight=600) + txt(268, 162, "8 bits kept", 14, LIME, weight=600)))
el.append(g("pop", t_get, bold(268, 196, "= 44", 26, LIME, code=True)))
el.append(g("up", t_no, pill(84, 214, 192, 30, "no revert, no error", CORAL, INK, 14, code=False)))
el.append(g("up", t_check, rect(16, 252, 328, 38, P, 10, LIME) + bold(180, 276, guard[0], 13, LIME, code=True)))
figs["BitsFall"] = "".join(el)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert not re.search(r'class="[^"]*"[^>]*\sclass="', body), name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures")
