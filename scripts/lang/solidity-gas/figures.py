"""Generate the solidity-gas short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/solidity-gas/figures.py src/components/shorts/figures/solidity-gas
Code shown on the cards is read from the checked contracts next to this file (the lines between
the [name] and [end] comments). Bar lengths are read from cmd/*.out, which check.py compares with
a real run. Animation timings come from the narration's word timings in
public/shorts/solidity-gas/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "solidity-gas"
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


# ---------- checked snippets and measured numbers ----------
def snippet(path, tag):
    lines = open(os.path.join(HERE, path)).read().split("\n")
    a = next(i for i, l in enumerate(lines) if l.strip() == f"// [{tag}]")
    b = next(i for i in range(a, len(lines)) if lines[i].strip() == "// [end]")
    part = lines[a + 1:b]
    cut = min(len(l) - len(l.lstrip()) for l in part if l.strip())
    out = [l[cut:] for l in part]
    assert all(22 + 4 * (len(l) - len(l.lstrip())) + 7.8 * len(l.lstrip()) <= 350 for l in out), (path, out)
    return out


def cmd_out(name):
    return open(os.path.join(HERE, "cmd", name + ".out")).read().rstrip("\n").split("\n")


MEASURE = {l.split()[0]: [int(x) for x in l.split()[1:]] for l in cmd_out("measure") if l.strip() and not l.split()[0] == "steps"}
STEPS = [int(x) for l in cmd_out("measure") if l.split()[0:1] == ["steps"] for x in l.split()[1:]]
MATH, COLD_READ, WRITE, WARM_READ = STEPS
OPS = {}
for l in cmd_out("opcosts"):
    op, cost = l.split()
    OPS.setdefault(op, []).append(int(cost))
assert OPS["SLOAD"] == [2100, 100] and OPS["SSTORE"] == [2900, 22100]
assert COLD_READ > 10 * WARM_READ and WRITE > COLD_READ > MATH
assert "writes finished: 2, ran dry on write 3" in cmd_out("out-of-gas")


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


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def grow(d, x, y, w, h, fill, rx=4):
    return f'<rect class="grow" style="--d:{d:.2f}s" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle", code=False):
    return txt(x, y, s, fs, fill, anchor, code, 600)


def caption(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def val(x, y, w, s, fill=LW, ink=G, h=34, fs=15, stroke=None):
    return rect(x, y, w, h, fill, 6, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=True)


def drawn(d_path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{d_path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head(x, y, way, d, color=LW):
    p = dict(r=f"M{x - 8} {y - 6} L{x} {y} L{x - 8} {y + 6}", l=f"M{x + 8} {y - 6} L{x} {y} L{x + 8} {y + 6}",
             d=f"M{x - 6} {y - 8} L{x} {y} L{x + 6} {y - 8}", u=f"M{x - 6} {y + 8} L{x} {y} L{x + 6} {y + 8}")[way]
    return g("fade", d + 0.45, f'<path d="{p}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')


KEYWORDS = ("function", "external", "for", "uint256", "public", "immutable", "constant", "address", "calldata")
TOKEN = re.compile(r'//.*$|\b(?:' + "|".join(KEYWORDS) + r')\b|\w+|\s+|.')


def colour_line(line_):
    parts = []
    for tok in TOKEN.findall(line_):
        col = MUT if tok.startswith("//") else LIME if tok in KEYWORDS else LW
        if parts and tok.isspace():
            parts[-1] = (parts[-1][0] + tok, parts[-1][1])
        elif parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)


def code_line(x, y, line_, fs=13):
    return f'<text class="code" x="{x:g}" y="{y:g}" font-size="{fs}" fill="{LW}">{colour_line(line_)}</text>'


def code(lines, y0=6, lh=18, fs=13, d0=0.15, marks=()):
    """A code window. marks: (line index, t_in, t_out or None) highlight bars."""
    out = [rect(8, y0, 344, len(lines) * lh + 16, P, 12, MID)]
    base = y0 + 21
    for i, t_in, t_out in marks:
        bar = rect(14, base + i * lh - 13, 332, lh, MID, 4)
        out.append(during(t_in, t_out, bar) if t_out is not None else g("fade", t_in, bar))
    for i, l in enumerate(lines):
        if l.strip():
            x = 22 + 4 * (len(l) - len(l.lstrip()))
            out.append(g("fade", d0 + 0.06 * i, code_line(x, base + i * lh, l.strip(), fs)))
    return "\n".join(out)


figs = {}
USERS = ["Alice", "Bob", "Carol"]

# ---------- 1 cover: a tank that three steps drink from ----------
tank = [rect(24, 40, 76, 210, P, 14, MID, 3), rect(32, 118, 60, 124, LIME, 8), rect(44, 26, 36, 14, MID, 4),
        bold(62, 190, "gas", 20, G)]
rows = [("ADD", "add", 6, 0.5), ("SLOAD", "read storage", 40, 0.9), ("SSTORE", "write storage", 186, 1.3)]
cover = list(tank)
for i, (op, what, w, d) in enumerate(rows):
    y = 48 + i * 68
    cover.append(g("fade", d, rect(128, y, 214, 56, P, 10) + bold(142, y + 23, op, 16, LW, "start", True)
                   + txt(330, y + 23, what, 13, MUT, "end")))
    cover.append(grow(d + 0.2, 142, y + 34, w, 12, CORAL))
    cover.append(drawn(f"M100 {140 + i * 14} L126 {y + 28}", d, LIME, 2))
cover.append(caption("every step costs gas", 1.8, 276))
figs["Cover"] = "\n".join(cover)

# ---------- 2 hook: three users, fuel for two ----------
drop_code = snippet("src/Airdrop.sol", "card")
t_three, t_small, t_two = T(2, "gives points", 0.8), T(2, "too small", 3.0), T(2, "What happens", 5.0)
hook = [code(drop_code, y0=6, lh=18)]
for i, u in enumerate(USERS):
    x = 16 + i * 114
    hook.append(g("up", t_three + 0.3 * i, rect(x, 170, 100, 52, P, 10, MID) + bold(x + 50, 191, u, 14)
                  + txt(x + 50, 212, "new user", 13, MUT)))
hook.append(g("fade", t_three, txt(16, 244, "gas limit", 13, MUT, "start") + rect(16, 252, 328, 14, P, 7, MID)))
hook.append(grow(t_small, 16, 252, 262, 14, LIME, 7))
hook.append(g("fade", t_small + 0.5, rect(244, 170, 100, 52, "none", 10, CORAL, 2.5) + bold(336, 244, "too short", 13, CORAL, "end")))
for i in range(2):
    hook.append(g("pop", t_two + 0.25 * i, f'<circle cx="{16 + i * 114 + 90:g}" cy="172" r="12" fill="{LIME}"/>' + bold(16 + i * 114 + 90, 177, "?", 15, G)))
hook.append(caption("Who keeps their points?", t_two + 0.6, 290))
figs["ThreeUsers"] = "\n".join(hook)

# ---------- 4 every step has a price: bars from one real trace ----------
t_each, t_add, t_read, t_fill = T(4, "Each one", 1.0), T(4, "Adding two", 2.5), T(4, "Reading storage", 4.0), T(4, "Filling an empty", 5.5)
top = max(OPS["SSTORE"])
price_rows = [("ADD", "add two numbers", OPS["ADD"][0], t_add, MUT),
              ("MSTORE", "write memory", min(OPS["MSTORE"]), t_add + 0.5, MUT),
              ("SLOAD", "read storage", OPS["SLOAD"][0], t_read, LIME),
              ("SSTORE", "change a used slot", OPS["SSTORE"][0], t_read + 0.9, LIME),
              ("SSTORE", "fill an empty slot", OPS["SSTORE"][1], t_fill, CORAL)]
t_run = T(4, "running one", 3.0)
sp = []
for i, (op, what, cost, d, col) in enumerate(price_rows):
    y = 16 + i * 47
    lit = rect(8, y - 3, 344, 43, MID, 8)
    sp.append(during(t_run + 0.4 * i, t_run + 0.4 * (i + 1), lit))
    sp.append(g("fade", 0.4 + 0.25 * i, bold(16, y + 14, op, 14, LW, "start", True) + txt(344, y + 14, what, 13, MUT, "end")))
    sp.append(grow(d, 16, y + 22, max(3, 328 * cost / top), 14, col, 3))
sp.append(g("fade", t_fill + 0.8, txt(180, 270, "costs from one real transaction, to scale", 13, MUT)))
figs["StepPrices"] = "\n".join(sp)

# ---------- 5 the limit is the tank ----------
t_limit, t_tank, t_burn, t_back = T(5, "gas limit", 1.0), T(5, "fuel in the tank", 2.5), T(5, "what the engine", 4.0), T(5, "comes back", 6.0)
tl = [val(16, 14, 100, "you", P, LW, 40, 15, LIME), val(232, 14, 112, "contract", P, LW, 40, 15, MID),
      drawn("M116 34 H228", t_limit, LIME), head(228, 34, "r", t_limit, LIME),
      g("fade", t_limit, txt(172, 26, "with a limit", 13, MUT))]
tl.append(g("fade", t_limit, bold(16, 92, "gas limit: the most you allow", 14, LW, "start") + rect(16, 102, 328, 44, P, 10, MID)))
tl.append(g("out", t_back + 0.9, grow(t_tank, 20, 106, 320, 36, LIME, 7)))
# the engine burns the left part
tl.append(g("fade", t_burn, rect(20, 106, 204, 36, CORAL, 7) + bold(122, 130, "used: you pay", 14, INK)))
tl.append(during(t_back, t_back + 0.9, rect(228, 106, 112, 36, LIME, 7) + bold(284, 130, "unused", 14, G)))
tl.append(g("fade", t_back + 0.9, rect(228, 106, 112, 36, "none", 7, MID, 1.5, True)))
tl.append(move(t_back + 0.2, t_back + 0.9, 196, -66, val(34, 190, 108, "back to you", LIME, G, 38, 13)))
tl.append(drawn("M284 150 C284 214 210 209 150 209", t_back + 0.2, LIME))
tl.append(head(148, 209, "l", t_back + 0.2, LIME))
tl.append(caption("Pay for what runs.", t_back + 1.4, 270))
figs["TankLimit"] = "\n".join(tl)

# ---------- 6 the price: base fee burned, tip to the validator ----------
t_fee, t_price, t_burned, t_tip = T(6, "gas used", 0.8), T(6, "base fee plus", 2.6), T(6, "is burned", 4.4), T(6, "tip goes", 6.2)
fs_ = [g("fade", 0.4, rect(8, 12, 344, 44, P, 10, MID) + bold(180, 40, "fee = gas used × price", 16, LW, code=True))]
fs_.append(g("fade", t_price, txt(180, 82, "price per unit of gas", 13, MUT)))
fs_.append(g("up", t_price, val(32, 92, 190, "base fee", CORAL, INK, 42, 16)))
fs_.append(g("up", t_price + 0.5, val(228, 92, 100, "+ tip", LIME, G, 42, 16)))
fs_.append(drawn("M127 136 V180", t_burned, CORAL) + head(127, 182, "d", t_burned, CORAL))
fs_.append(g("fade", t_burned + 0.3, rect(52, 190, 150, 70, P, 12, CORAL)
                                      + f'<path d="M84 244 C66 232 76 218 82 212 C83 220 88 222 88 222 C86 210 92 204 98 198 C97 212 112 218 108 232 C106 242 96 248 84 244 Z" fill="{CORAL}"/>'
                                      + bold(154, 222, "burned", 15, CORAL) + txt(154, 242, "gone for good", 13, MUT)))
fs_.append(drawn("M278 136 V180", t_tip, LIME) + head(278, 182, "d", t_tip, LIME))
fs_.append(g("fade", t_tip + 0.3, rect(214, 190, 130, 70, P, 12, LIME) + bold(279, 222, "validator", 15, LIME)
             + txt(279, 242, "builds the block", 13, MUT)))
fs_.append(caption("You pay both parts.", t_tip + 1.0, 286, LIME, 14))
figs["FeeSplit"] = "\n".join(fs_)

# ---------- 7 walk: the tank runs dry on the third write ----------
t_step, t_first, t_second = T(7, "Step through", 0.5), T(7, "first user", 1.4), T(7, "So does the second", 3.0)
t_third, t_dry, t_undone, t_paid = T(7, "On the third", 4.2), T(7, "runs dry", 5.0), T(7, "are undone", 6.6), T(7, "whole limit", 8.0)
loop = drop_code[3:6]
rd = [code(loop, y0=6, lh=20, marks=[(1, t_first, t_undone)])]
rd.append(g("fade", t_step, txt(16, 100, "gas left", 13, MUT, "start") + rect(16, 108, 328, 18, P, 9, MID)))
# three states of the gauge: the gas left at each write, as a share of the limit, from the run
left = next(l for l in cmd_out("out-of-gas") if l.startswith("gas left at each write:"))
f1, f2, f3 = [int(x) / 75000 for x in left.split(":")[1].split()]  # 75000 is the limit in out-of-gas.sh
levels = [(t_step, t_first, f1), (t_first, t_second, f2), (t_second, t_dry, f3)]
for a, b, f in levels:
    rd.append(during(a, b, rect(16, 108, 328 * f, 18, LIME, 9)))
rd.append(g("fade", t_dry, rect(16, 108, 328, 18, "none", 9, CORAL, 3) + bold(344, 100, "out of gas", 14, CORAL, "end")))
for i, u in enumerate(USERS):
    x = 16 + i * 114
    rd.append(g("fade", t_step, rect(x, 142, 100, 80, P, 10, MID) + bold(x + 50, 162, u, 14) + txt(x + 50, 215, "points", 13, MUT)))
    zero = val(x + 18, 170, 64, "0", MID, LW, 30)
    if i < 2:
        t_on = [t_first, t_second][i] + 0.3
        rd.append(during(t_step, t_on, zero))
        rd.append(during(t_on, t_undone, val(x + 18, 170, 64, "100", LIME, G, 30)))
        rd.append(g("pop", t_undone + 0.15 * i, zero))
    else:
        rd.append(during(t_step, t_dry, zero))
        rd.append(g("fade", t_dry, val(x + 18, 170, 64, "✗", CORAL, INK, 30)))
rd.append(g("fade", t_undone, bold(180, 240, "both writes undone", 15, LW)))
rd.append(g("pop", t_paid, rect(62, 248, 236, 38, CORAL, 10) + bold(180, 273, "fee paid: the whole limit", 15, INK)))
figs["RunDry"] = "\n".join(rd)

# ---------- 8 a revert returns the rest, running dry does not ----------
t_revert, t_back, t_keeps, t_both = T(8, "A revert stops", 1.6), T(8, "hands back", 3.0), T(8, "Running out keeps", 4.6), T(8, "Both undo", 6.4)
rv = []
for x, name, col, d in [(16, "revert", LIME, t_revert), (192, "out of gas", CORAL, t_keeps)]:
    rv.append(g("fade", 0.3, rect(x, 12, 152, 224, P, 12, MID) + bold(x + 76, 34, name, 15, col)
                + rect(x + 46, 46, 60, 150, G, 8, MID)))
rv.append(g("fade", t_revert, rect(64, 132, 56, 60, CORAL, 6) + bold(92, 167, "used", 13, INK)))
rv.append(g("fade", t_revert, rect(64, 50, 56, 80, LIME, 6)))
rv.append(g("fade", t_back, bold(92, 87, "unused", 13, G)))
rv.append(g("fade", t_back + 0.3, drawn("M92 196 V212", t_back + 0.3, LIME, 0.1) + bold(92, 222, "comes back ↩", 13, LIME)))
rv.append(g("fade", t_revert, rect(240, 132, 56, 60, CORAL, 6) + bold(268, 167, "used", 13, INK)))
rv.append(g("fade", t_keeps, rect(240, 50, 56, 80, CORAL, 6) + bold(268, 87, "kept", 13, INK)))
rv.append(g("fade", t_keeps + 0.3, bold(268, 222, "nothing back", 13, CORAL)))
rv.append(g("pop", t_both, rect(40, 250, 280, 38, P, 10, LW) + bold(180, 274, "either way: changes undone", 15, LW)))
figs["RevertRefund"] = "\n".join(rv)

# ---------- 9 walk: one call's gas, line by line ----------
walk_code = snippet("src/Steps.sol", "math") + snippet("src/Steps.sol", "cold") + snippet("src/Steps.sol", "write") + snippet("src/Steps.sol", "warm")
ts = [T(9, "Doing the math", 1.0), T(9, "Reading the total", 2.8), T(9, "Writing it back", 4.8), T(9, "Reading it again", 6.6)]
gw = [code(walk_code, y0=6, lh=22, fs=13, marks=[(i, t, ts[i + 1] if i < 3 else None) for i, t in enumerate(ts)])]
full = 1.2 * sum([MATH, COLD_READ, WRITE, WARM_READ])  # tank size is illustrative
W = 328
gw.append(g("fade", 0.6, txt(16, 140, "gas tank", 13, MUT, "start") + rect(16, 148, W, 30, LIME, 6)))
costs = [MATH, COLD_READ, WRITE, WARM_READ]
right = 16 + W
for i, c in enumerate(costs):
    w = W * c / full
    right -= w
    gw.append(g("fade", ts[i] + 0.3, rect(right, 148, w, 30, CORAL, 2) + rect(right - 1, 148, 1.5, 30, G, 0)))
names = ["math", "first read", "write", "read again"]
for i, (n, c) in enumerate(zip(names, costs)):
    y = 196 + i * 22
    gw.append(g("fade", ts[i], txt(100, y + 11, n, 13, LW, "end")))
    gw.append(grow(ts[i] + 0.3, 110, y + 1, max(3, 230 * c / max(costs)), 12, CORAL, 3))
gw.append(g("fade", ts[3] + 0.8, txt(180, 292, "measured in one run, to scale", 13, MUT)))
figs["GaugeWalk"] = "\n".join(gw)

# ---------- 10 cold and warm ----------
t_vault, t_first, t_open, t_cold, t_warm = T(10, "vault door", 0.6), T(10, "the first time", 1.8), T(10, "stays open", 3.8), T(10, "cold", 5.6), T(10, "warm", 6.6)
vd = [rect(96, 16, 168, 150, P, 14, MID, 3)]
# closed door, then the open door with the value inside
closed = (f'<circle cx="180" cy="91" r="62" fill="{MID}" stroke="{LW}" stroke-width="4"/>'
          f'<circle cx="180" cy="91" r="20" fill="none" stroke="{LW}" stroke-width="4"/>'
          f'<path d="M180 63 V119 M152 91 H208" stroke="{LW}" stroke-width="4" stroke-linecap="round"/>')
vd.append(during(0.2, t_open, closed))
vd.append(g("fade", t_open, f'<circle cx="180" cy="91" r="62" fill="{G}" stroke="{MID}" stroke-width="4"/>'
            f'<rect x="96" y="30" width="16" height="122" rx="6" fill="{MID}" stroke="{LW}" stroke-width="2"/>'
            + val(134, 74, 92, "total", LW, G, 36, 15)))
vd.append(g("fade", t_first, txt(16, 196, "first touch", 13, LW, "start")))
vd.append(grow(t_first + 0.2, 16, 204, 328, 20, CORAL, 5))
vd.append(g("fade", t_cold, bold(344, 196, "cold", 15, CORAL, "end")))
vd.append(g("fade", t_open, txt(16, 250, "same slot, same transaction", 13, LW, "start")))
vd.append(grow(t_open + 0.3, 16, 258, max(3, 328 * OPS["SLOAD"][1] / OPS["SLOAD"][0]), 20, LIME, 4))
vd.append(g("fade", t_warm, bold(344, 250, "warm", 15, LIME, "end")))
vd.append(g("fade", t_open + 0.6, txt(180, 296, "read costs from one run, to scale", 13, MUT)))
figs["VaultDoor"] = "\n".join(vd)

# ---------- 11 the refund and its cap ----------
change, cleared = MEASURE["refund"]
back = MEASURE["refund-back"][0]
before = cleared + back
earned = 50 * 4800  # EIP-3529: 4800 for each slot set back to zero
assert abs(back - before / 5) < 1 and earned > back
t_zero, t_earn, t_end, t_cap, t_hit = T(11, "back to zero", 0.8), T(11, "earn a refund", 2.2), T(11, "transaction ends", 3.6), T(11, "capped", 4.8), T(11, "Clearing fifty", 6.4)
rc = [g("fade", 0.2, txt(16, 24, "50 used slots", 13, MUT, "start"))]
for i in range(50):
    x, y = 16 + (i % 25) * 13.2, 32 + (i // 25) * 22
    rc.append(during(0.2, t_zero + 0.02 * i, rect(x, y, 11, 18, LW, 2)))
    rc.append(g("fade", t_zero + 0.02 * i, rect(x, y, 11, 18, "none", 2, MID, 1.5)))
rc.append(g("fade", t_zero + 1.0, txt(344, 24, "set to zero", 13, LIME, "end")))
sc = 328 / before
rc.append(g("fade", t_zero, txt(344, 102, "gas the call used", 13, LW, "end")))
rc.append(grow(t_zero + 0.2, 16, 110, 328, 20, MUT, 5))
rc.append(g("fade", t_earn, txt(344, 156, "refund earned", 13, LW, "end")))
rc.append(g("fade", t_earn + 0.2, rect(16, 164, earned * sc, 20, "none", 5, LIME, 2, True)))
rc.append(g("fade", t_end, txt(344, 210, "refund paid", 13, LW, "end")))
rc.append(grow(t_end + 0.2, 16, 218, back * sc, 20, LIME, 5))
capx = 16 + before / 5 * sc
rc.append(drawn(f"M{capx:.1f} 138 V252", t_cap, CORAL, 3))
rc.append(g("fade", t_cap + 0.3, bold(capx + 10, 233, "cap: one fifth", 14, CORAL, "start")))
rc.append(caption("On one run, fifty clears hit the cap.", t_hit, 280))
figs["RefundCap"] = "\n".join(rc)

# ---------- 12 a growing loop against the block limit ----------
club = snippet("src/Club.sol", "card")
reward = club[next(i for i, l in enumerate(club) if "function reward" in l):]
t_block, t_loop, t_grow, t_three, t_thirty, t_never, t_part = (T(12, "A block holds", 0.5), T(12, "reward loop", 1.8), T(12, "it grows", 3.0),
                                                              T(12, "three people", 4.0), T(12, "With thirty", 5.4), T(12, "cannot run", 7.0), T(12, "contract bugs shows", 8.6))
lo = [code(reward, y0=6, lh=18, marks=[(1, t_loop, None)])]
lo.append(g("fade", t_block, txt(16, 132, "one block's gas", 13, MUT, "start") + rect(16, 140, 252, 40, P, 8, LW)))
for i in range(3):
    lo.append(g("pop", t_three + 0.15 * i, rect(20 + i * 9.6, 146, 8, 28, LIME, 2)))
for i in range(3, 30):
    x = 20 + i * 9.6
    lo.append(g("pop", t_thirty + 0.04 * i, rect(x, 146, 8, 28, CORAL if x + 8 > 268 else LW, 2)))
lo.append(during(t_three + 0.5, t_thirty, bold(344, 132, "3 in the team ✓", 13, LIME, "end")))
lo.append(g("fade", t_thirty + 1.3, bold(344, 132, "30 in the team ✗", 13, CORAL, "end")))
err = cmd_out("block-limit")[1]
assert "Out of gas: gas required exceeds allowance" in err
lo.append(g("fade", t_never, rect(8, 196, 344, 58, P, 10, CORAL)
            + bold(180, 220, "Out of gas: gas required", 14, CORAL, code=True)
            + bold(180, 241, "exceeds allowance", 14, CORAL, code=True)))
lo.append(caption("The list grew. The block did not.", t_part, 282, LIME, 14))
figs["LoopOverflow"] = "\n".join(lo)

# ---------- 13 fewer trips to storage ----------
slow, fast = snippet("src/Shop.sol", "slow"), snippet("src/Shop.sol", "fast")
shop_slow, shop_fast = MEASURE["shop"]
t_same, t_slow, t_fast, t_once, t_end = T(13, "Both versions", 0.4), T(13, "The slow one", 1.8), T(13, "The fast one", 5.0), T(13, "writes once", 7.0), T(13, "more habits", 8.4)
ft = [g("fade", 0.2, bold(16, 14, "slow", 13, CORAL, "start")), code(slow, y0=20, lh=16, marks=[(1, t_slow, t_fast)])]
ft.append(g("fade", t_fast - 0.2, bold(16, 102, "fast", 13, LIME, "start")))
ft.append(g("fade", t_fast - 0.2, code(fast, y0=108, lh=16, d0=t_fast, marks=[(0, t_fast + 0.3, t_once), (5, t_once, None)])))
top = max(shop_slow, shop_fast)
for name, c, col, d, y in [("slow", shop_slow, CORAL, t_slow + 0.6, 232), ("fast", shop_fast, LIME, t_once + 0.3, 256)]:
    ft.append(g("fade", d, txt(48, y + 12, name, 13, LW, "end")))
    ft.append(grow(d, 58, y, 286 * c / top, 16, col, 4))
ft.append(g("fade", t_end, txt(180, 291, "100 rounds, one run, to scale", 13, MUT)))
figs["FewerTrips"] = "\n".join(ft)

# ---------- 14 constant and immutable live in the code ----------
fees = snippet("src/Fees.sol", "card")
stored, immut = MEASURE["fees"]
fixed = MEASURE["fees-fixed"][0]
t_imm, t_const, t_tiny, t_never = T(14, "immutable value", 1.0), T(14, "A constant", 3.0), T(14, "tiny beside", 4.6), T(14, "never changes", 6.2)
fv = [code(fees, y0=6, lh=22, marks=[(1, t_imm, t_const), (2, t_const, t_tiny)])]
fv.append(g("fade", 0.3, rect(8, 98, 168, 80, P, 10, MID) + bold(92, 120, "storage", 14, MUT)
            + rect(184, 98, 168, 80, P, 10, LIME) + bold(268, 120, "contract code", 14, LIME)))
fv.append(g("fade", 0.6, val(22, 132, 140, "fromStorage", LW, G, 30, 13)))
fv.append(g("fade", t_imm, val(198, 126, 140, "fromDeploy", LIME, G, 22, 13)))
fv.append(g("fade", t_const, val(198, 151, 140, "FIXED", LIME, G, 22, 13)))
fv.append(g("fade", t_tiny - 0.2, txt(16, 200, "cost of one read, one run", 13, MUT, "start")))
for i, (name, c, col) in enumerate([("fromStorage", stored, CORAL), ("fromDeploy", immut, LIME), ("FIXED", fixed, LIME)]):
    y = 212 + i * 26
    fv.append(g("fade", t_tiny, txt(104, y + 12, name, 13, LW, "end", code=True)))
    fv.append(grow(t_tiny + 0.2 * i, 114, y, max(3, 230 * c / stored), 15, col, 3))
figs["FixedValues"] = "\n".join(fv)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
