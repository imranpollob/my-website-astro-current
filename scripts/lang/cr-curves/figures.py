"""Generate the cr-curves short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/cr-curves/figures.py src/components/shorts/figures/cr-curves
Every dot, count, key prefix and constant comes from sims/. Animation timings come from the narration's word
timings in public/shorts/cr-curves/audio/manifest.json; without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "cr-curves"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import _curves as C  # noqa: E402
import _facts as F  # noqa: E402
import _toy as Y  # noqa: E402
from _vectors import SEC2_SECP256R1 as R1  # noqa: E402

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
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


# ---------- checked values ----------
K_PTS, R_PTS, E_PTS = Y.points(Y.K_A, Y.K_B), Y.points(Y.R_A, Y.R_B), Y.e_points()
SECRET_HOPS = 13
K_PATH = Y.hops(SECRET_HOPS, Y.K_G, Y.K_A)
R_PATH = Y.hops(SECRET_HOPS, Y.R_G, Y.R_A)
assert K_PATH[-1] == (13, 21) and R_PATH[-1] != K_PATH[-1]
PUBS = [C.public_hex(n) for n in C.NAMES]
SIGS = [C.sign(n, b"send 1 coin to bob") for n in C.NAMES]
MATRIX = [[C.verify(c, b"send 1 coin to bob", SIGS[i]) for c in C.NAMES] for i in range(3)]
assert all(MATRIX[i][j] == (i == j) for i in range(3) for j in range(3))
DOUBLES = [(i, i) for i in range(len(K_PTS))]
MIRRORS = [(i, K_PTS.index((p[0], -p[1] % Y.P))) for i, p in enumerate(K_PTS)]
for i, p in enumerate(K_PTS):
    for j, q in enumerate(K_PTS):
        try:
            Y.chord(p, q)
            ok = True
        except ValueError:
            ok = False
        assert ok != ((i, j) in DOUBLES or (i, j) in MIRRORS)
N_PAIRS, N_BROKEN = len(K_PTS) ** 2, len(DOUBLES) + len(MIRRORS)
assert (N_PAIRS, N_BROKEN) == (900, 60)
E_PAIRS = len(E_PTS) ** 2


def _hops_e(g, k):
    here = (0, 1)  # the Edwards zero dot
    for _ in range(k):
        here = Y.e_add(here, g)
    return here


# a start dot whose multiples reach at least 11 dots, then the same 13 hops as on the other boards
E_START = next(g for g in E_PTS if all(_hops_e(g, k) != (0, 1) for k in range(1, 11)))
E_PATH_END = _hops_e(E_START, SECRET_HOPS)
assert E_PATH_END in E_PTS and E_PATH_END != (0, 1)
assert all(Y.e_add(p, q) in E_PTS for p in E_PTS for q in E_PTS)


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def move(t_move, dx, dy, inner):
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=LW, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, r=8, color=LIME, w=3.5):
    return line(f"M{x - r:g} {y:g} L{x - r / 4:g} {y + r * .7:g} L{x + r:g} {y - r * .7:g}", color, w)


def key_icon(x, y, color):
    return circle(x, y, 8, "none", color, 3.5) + line(f"M{x + 8} {y} H{x + 30} M{x + 22} {y} V{y + 8} M{x + 29} {y} V{y + 8}", color, 3.5)


def right(x0, x1, y, color=LW, w=2.5):
    return line(f"M{x0} {y} H{x1} M{x1 - 7} {y - 5} L{x1} {y} L{x1 - 7} {y + 5}", color, w)


def down(x, y0, y1, color=LW, w=2.5):
    return line(f"M{x} {y0} V{y1} M{x - 5} {y1 - 7} L{x} {y1} L{x + 5} {y1 - 7}", color, w)


class Board:
    """A toy curve's dots in a square."""

    def __init__(self, x, y, size):
        self.x, self.y, self.size = x, y, size
        self.s = (size - 12) / (Y.P - 1)

    def xy(self, pt):
        return (round(self.x + 6 + pt[0] * self.s, 1), round(self.y + self.size - 6 - pt[1] * self.s, 1))

    def panel(self):
        return rect(self.x, self.y, self.size, self.size, P, 10, MID, 2)

    def dots(self, pts, r=2.4, color=MUT):
        return "".join(circle(*self.xy(p), r, color) for p in pts)

    def seg(self, a, b):
        ax, ay = self.xy(a)
        bx, by = self.xy(b)
        return f"M{ax} {ay} L{bx} {by}"


FIG = {}


def fig(name):
    def wrap(fn):
        FIG[name] = fn
        return fn
    return wrap


# ---------- cover ----------
@fig("Cover")
def cover():
    out = ""
    cols = [("secp256k1", K_PTS, K_PATH[-1], ["Bitcoin", "Ethereum"]),
            ("P-256", R_PTS, R_PATH[-1], ["phone chips", "passkeys"]),
            ("Curve25519", E_PTS, E_PATH_END, ["Solana", ""])]
    for i, (name, pts, dot, users) in enumerate(cols):
        x = 10 + i * 116
        b = Board(x, 48, 108)
        inner = b.panel() + b.dots(pts, 2.2) + circle(*b.xy(dot), 6, LIME)
        inner += txt(x + 54, 34, name, 15, LW, weight=600)
        for j, u in enumerate(users):
            if u:
                inner += pill(x + 4, 170 + j * 36, 100, 30, u, fs=13)
        out += g("up", .2 + i * .35, inner)
    out += cap("one job, three boards", 1.4, 270, LIME, 17) + g("fade", 1.6, txt(180, 291, "toy dots, for pictures only", 12, MUT))
    return out


# ---------- card 2: the chip ----------
@fig("ChipSaysNo")
def chip_says_no():
    t_chip = .4
    t_makes = T(2, "makes elliptic", 2.4)
    t_eth = T(2, "and so is", 5.0)
    t_no = T(2, "cannot make", 7.0)
    t_why = T(2, "why", 8.6)
    out = g("fade", t_chip, rect(196, 40, 150, 200, P, 16, LW, 2.5) + txt(271, 66, "phone's chip", 14, LW, weight=600)
            + "".join(line(f"M{188} {y} H196 M346 {y} H354", MUT, 3) for y in (86, 126, 166, 206))
            + rect(214, 84, 114, 46, G, 8, LIME, 2, True) + rect(214, 168, 114, 46, G, 8, MUT, 2, True)
            + txt(271, 236, "elliptic curve: P-256", 13, MUT))
    fit = rect(214, 84, 114, 46, LIME, 8) + key_icon(230, 107, G) + txt(296, 100, "P-256", 13, G, weight=600) + txt(296, 119, "32 bytes", 12, G)
    out += g("fade", t_makes, move(t_makes + .1, -150, 0, fit))
    eth = rect(16, 168, 140, 46, LW, 8) + key_icon(32, 191, G) + txt(108, 184, "secp256k1", 13, G, weight=600) + txt(108, 204, "32 bytes", 12, G)
    out += g("fade", t_eth, txt(86, 156, "Ethereum key", 14, LW, weight=600))
    out += g("fade", t_eth, g("out", t_no, eth))
    out += g("fade", t_no + .25, g("shake", t_no + .3, eth))
    out += g("pop", t_no + .4, cross(178, 191, 10, CORAL, 4.5))
    out += g("pop", t_why, txt(86, 128, "?", 40, CORAL, weight=600))
    out += cap("same size, still no", t_no + .9)
    return out


# ---------- card 4: two boards ----------
@fig("TwoBoards")
def two_boards():
    t_board = .4
    t_dots = T(4, "the dots", 2.5)
    t_start = T(4, "starting dot", 3.2)
    t_13 = T(4, "thirteen", 6.5)
    t_a = T(4, "on this toy", 8.0)
    t_a_end = T(4, "land here", 9.6)
    t_b = T(4, "on another", 10.8)
    t_b_end = T(4, "somewhere", 12.0)
    boards = [Board(12, 62, 162), Board(186, 62, 162)]
    out = ""
    for k, (b, pts, path, t0, t1) in enumerate(zip(boards, (K_PTS, R_PTS), (K_PATH, R_PATH), (t_a, t_b), (t_a_end, t_b_end))):
        cx = b.x + b.size / 2
        out += g("fade", t_board + k * .2, b.panel() + txt(cx, 52, f"toy board {k + 1}", 13, MUT, weight=600))
        out += g("fade", t_dots + k * .2, b.dots(pts))
        sx, sy = b.xy(path[0])
        out += g("pop", t_start + k * .2, circle(sx, sy, 5.5, LW) + txt(sx - 9 if sx > b.x + 20 else sx + 10, sy + 4, "G", 13, LW, weight=600))
        step = max(.05, (t1 - t0) / (len(path) - 1))
        for i in range(len(path) - 1):
            out += drawn(b.seg(path[i], path[i + 1]), t0 + i * step, MID if i < len(path) - 2 else LIME, 1.6)
        ex, ey = b.xy(path[-1])
        out += g("pop", t1 + .2, circle(ex, ey, 7, LIME))
        out += g("fade", t1 + .3, txt(cx, 244, f"13 hops: {path[-1][0]}, {path[-1][1]}", 14, LIME, weight=600))
    out += g("pop", t_13, pill(122, 8, 116, 28, "secret: 13", LW, None, G, 14))
    out += cap("same secret, different public dot", t_b_end + .7, 280, LIME, 15)
    return out


# ---------- card 5: no crossing ----------
@fig("NoCrossing")
def no_crossing():
    t_three = T(5, "three real", .8)
    t_secret = T(5, "one secret", 2.2)
    t_pubs = T(5, "three different", 4.0)
    t_sign = T(5, "each key signs", 5.8)
    t_pass = T(5, "passes", 8.0)
    t_fail = T(5, "fails", 9.2)
    t_new = T(5, "moving", 11.0)
    out = g("fade", t_secret, pill(100, 6, 160, 26, "one secret: 32 bytes", LW, None, G, 13))
    xs = [146, 224, 302]
    for i, n in enumerate(C.NAMES):
        out += g("fade", t_three + i * .2, txt(xs[i], 52, n, 13, LW, weight=600))
        out += g("pop", t_pubs + i * .25, txt(xs[i], 71, PUBS[i] + "…", 13, LIME, code=True))
    out += g("fade", t_pubs, txt(14, 71, "public key", 13, MUT, "start"))
    out += g("fade", t_sign, txt(14, 98, "signed on", 13, MUT, "start") + txt(224, 98, "checked on", 13, MUT) + line("M112 104 H340", MID, 2))
    for i, n in enumerate(C.NAMES):
        y = 128 + i * 40
        out += g("up", t_sign + i * .25, rect(10, y - 17, 340, 34, P, 8) + txt(20, y + 5, n, 13, LW, "start", weight=600))
        for j in range(3):
            if MATRIX[i][j]:
                out += g("pop", t_pass + i * .2, tick(xs[j], y, 9))
            else:
                out += g("pop", t_fail + (i + j) * .08, cross(xs[j], y, 6))
    out += cap("new curve: new keys, new addresses", t_new, 268, LIME, 15)
    return out


# ---------- card 6: secp256k1 ----------
@fig("SharedByTwo")
def shared_by_two():
    t_both = T(6, "bitcoin and", .4)
    t_eq = T(6, "y squared", 3.6)
    t_eff = T(6, "efficient", 7.0)
    t_nist = T(6, "nist", 9.4)
    t_aws = T(6, "aws", 12.0)
    out = txt(180, 30, "secp256k1", 20, LW, weight=600)
    out += g("up", t_both, pill(36, 44, 130, 32, "Bitcoin", fs=14)) + g("up", t_both + .5, pill(194, 44, 130, 32, "Ethereum", fs=14))
    out += g("fade", t_eq, rect(60, 90, 240, 46, LW, 10) + txt(180, 121, f"y² = x³ + {F.SECP256K1_B}", 24, G, weight=600))
    out += g("fade", t_eff, sup(180, 160, ["field: p = 2", "256", " − 2", "32", f" − {2**256 - 2**32 - F.SECP256K1_P}"], 14, MUT) + txt(180, 178, "numbers picked for efficiency", 13, LIME, weight=600))
    out += g("up", t_nist, rect(20, 190, 320, 38, P, 9, LIME) + txt(32, 214, "NIST", 14, LIME, "start", weight=600)
             + txt(208, 214, "allowed for blockchain uses", 13, LW))
    out += g("up", t_aws, rect(20, 238, 320, 46, P, 9, LIME) + txt(32, 266, "AWS KMS", 14, LIME, "start", weight=600)
             + txt(232, 258, "“commonly used for", 13, LW) + txt(232, 275, "cryptocurrency”", 13, LW))
    return out


# ---------- card 7: P-256 ----------
@fig("HardwareCurve")
def hardware_curve():
    t_nist = T(7, "nist curve", .5)
    t_seed = T(7, "published seed", 2.6)
    t_hash = T(7, "through a hash", 4.0)
    t_apple = T(7, "apple's", 5.6)
    t_android = T(7, "android's", 9.2)
    t_pass = T(7, "passkey devices", 12.6)
    out = txt(180, 28, "P-256", 22, LW, weight=600)
    out += g("fade", t_nist, txt(180, 48, "also called secp256r1, not secp256k1", 13, MUT))
    out += g("up", t_seed, rect(12, 62, 144, 52, P, 9, MUT) + txt(84, 82, "published seed", 13, LW, weight=600)
             + txt(84, 102, R1["seed"][:8] + "…", 13, LIME, code=True))
    out += g("fade", t_hash, right(160, 182, 88) + pill(186, 70, 58, 36, "hash", LW, None, G, 14) + right(247, 262, 88))
    out += g("pop", t_hash + .6, rect(266, 62, 84, 52, P, 9, LIME) + txt(308, 82, "constant b", 12, LW, weight=600)
             + txt(308, 102, R1["b"][:6] + "…", 13, LIME, code=True))
    rows = [(t_apple, "Apple Secure Enclave", "only P-256"), (t_android, "Android StrongBox", "only P-256"), (t_pass, "passkey devices", "use P-256")]
    for i, (t, name, what) in enumerate(rows):
        y = 134 + i * 48
        out += g("up", t, rect(20, y, 320, 40, P, 9, LIME) + txt(32, y + 25, name, 14, LW, "start", weight=600)
                 + txt(328, y + 25, what, 13, LIME, "end", weight=600))
    out += cap("the curve hardware knows", t_pass + .8, 290, LIME, 14)
    return out


# ---------- card 8: Curve25519 ----------
@fig("CarefulCurve")
def careful_curve():
    t_2006 = T(8, "two thousand", .4)
    t_kx = T(8, "key exchange", 3.6)
    t_fast = T(8, "was fast", 5.0)
    t_branch = T(8, "never branched", 6.0)
    t_timing = T(8, "timing attacks", 7.6)
    t_ed = T(8, "edwards curve", 9.8)
    t_sig = T(8, "signature scheme", 11.2)
    t_sol = T(8, "solana", 12.6)
    out = txt(180, 28, "Curve25519", 21, LW, weight=600)
    out += g("fade", t_2006, sup(180, 49, ["Bernstein, 2006  ·  p = 2", "255", f" − {2**255 - F.ED25519_P}"], 13, MUT))
    out += g("fade", t_kx, pill(108, 58, 144, 28, "for key exchange", P, MUT, LW, 13))
    out += g("up", t_fast, pill(16, 98, 100, 32, "fast", fs=14))
    out += g("up", t_branch, pill(128, 98, 216, 32, "no branch on the secret", fs=13))
    out += g("fade", t_timing, txt(236, 148, "resists timing attacks", 13, LIME, weight=600))
    out += g("fade", t_ed, down(180, 156, 182) + txt(192, 172, "same curve, rewritten", 13, MUT, "start"))
    out += g("up", t_ed + .3, rect(54, 188, 252, 36, LW, 9) + txt(180, 211, "Edwards form: edwards25519", 14, G, weight=600))
    out += g("pop", t_sig, txt(180, 246, "signatures: Ed25519", 15, LW, weight=600))
    out += g("up", t_sol, pill(132, 258, 96, 30, "Solana", LIME, None, G, 14))
    return out


# ---------- card 9: special cases ----------
def sketch():
    """y^2 = x^3 - x + 1 over the real numbers, mapped into a 170 wide box."""
    X0, Y0, SX, SY = 80, 132, 50, 42

    def m(x, y):
        return (round(X0 + x * SX, 1), round(Y0 - y * SY, 1))

    lo, hi = -2.0, -1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mid**3 - mid + 1 < 0 else (lo, mid)
    xs = [hi + (1.82 - hi) * (i / 70) ** 2 for i in range(71)]
    upper = [m(x, math.sqrt(max(0, x**3 - x + 1))) for x in xs]
    lower = [m(x, -math.sqrt(max(0, x**3 - x + 1))) for x in xs]
    pts = list(reversed(upper)) + lower[1:]
    return m, "M" + " L".join(f"{a} {b}" for a, b in pts)


@fig("SpecialCases")
def special_cases():
    t_add = T(9, "draw a line", 1.2)
    t_self = T(9, "added to itself", 4.0)
    t_second = T(9, "second rule", 5.6)
    t_mirror = T(9, "added to its mirror", 6.8)
    t_count = T(9, "sixty", 10.0)
    t_catch = T(9, "code must", 13.0)
    m, curve = sketch()
    y = lambda x: math.sqrt(x**3 - x + 1)
    out = txt(62, 22, "curve sketch", 13, MUT) + line(curve, MUT, 2)

    def dot(pt, label, color=LW, dx=0, dy=-10):
        px, py = m(*pt)
        return circle(px, py, 5, color) + txt(px + dx, py + dy, label, 13, color, weight=600)

    def seg(a, b, color, t, dash=False):
        (ax, ay), (bx, by) = m(*a), m(*b)
        if dash:
            return g("fade", t, line(f"M{ax} {ay} L{bx} {by}", color, 2, True))
        return drawn(f"M{ax} {ay} L{bx} {by}", t, color, 2.2)

    # Case 1: two different dots. The line meets the curve again; mirror that dot.
    px, qx = -1.2, 0.0
    slope = (y(qx) - y(px)) / (qx - px)
    rx = slope**2 - px - qx
    ry = y(qx) + slope * (rx - qx)
    assert abs(ry**2 - (rx**3 - rx + 1)) < 1e-9
    c1 = seg((px - .15, y(px) - .15 * slope), (rx, ry), LIME, t_add) + dot((px, y(px)), "P", LW, -8, -8) + dot((qx, y(qx)), "Q")
    c1 += g("pop", t_add + 1.0, dot((rx, ry), "", MUT) + seg((rx, ry), (rx, -ry), MUT, t_add + 1.0, True))
    c1 += g("pop", t_add + 1.4, dot((rx, -ry), "P+Q", LIME, 0, 21))
    out += g("out", t_self, c1)
    # Case 2: a dot added to itself. No two dots to join: use the tangent.
    tslope = (3 * 1 - 1) / (2 * 1)
    tx = tslope**2 - 2
    ty = 1 + tslope * (tx - 1)
    assert abs(ty**2 - (tx**3 - tx + 1)) < 1e-9
    c2 = g("fade", t_self, dot((1, 1), "P", LW, 10, -8))
    c2 += seg((1.55, 1.55), (tx - .25, ty - .25), CORAL, t_second) + g("pop", t_second + .7, dot((tx, ty), "", MUT) + seg((tx, ty), (tx, -ty), MUT, t_second + .7, True))
    c2 += g("pop", t_second + 1.0, dot((tx, -ty), "P+P", LIME, 2, -10))
    out += g("out", t_mirror, c2)
    c3 = dot((1, 1), "P", LW, 12, -6) + dot((1, -1), "mirror", LW, 26, 16) + seg((1, -2.2), (1, 1.95), CORAL, t_mirror + .4)
    c3 += g("pop", t_mirror + 1.3, txt(m(1, 1.95)[0], 42, "nowhere", 13, CORAL, weight=600))
    out += g("fade", t_mirror, c3)
    # The grid: every ordered pair of the 30 dots on the toy board.
    gx, gy, c = 194, 40, 5
    n = len(K_PTS)
    out += txt(gx + n * c / 2, 22, "toy board: all pairs", 13, MUT) + rect(gx - 1, gy - 1, n * c + 2, n * c + 2, P, 3, MID, 1.5)
    out += "".join(line(f"M{gx + i * c} {gy} V{gy + n * c} M{gx} {gy + i * c} H{gx + n * c}", MID, .6) for i in range(5, n, 5))
    cells = lambda ps: "".join(f'<rect x="{gx + j * c}" y="{gy + i * c}" width="{c}" height="{c}" fill="{CORAL}"/>' for i, j in ps)
    out += g("fade", t_second, cells(DOUBLES)) + g("fade", t_mirror + .6, cells(MIRRORS))
    out += g("fade", t_second, txt(gx + 75, 208, "coral: line rule fails", 12, CORAL))
    out += g("pop", t_count, txt(gx + 75, 236, f"{N_BROKEN} of {N_PAIRS}", 20, CORAL, weight=600))
    out += cap("each special case needs its own code", t_catch, 280, LIME, 15)
    return out


# ---------- card 10: one rule ----------
@fig("OneRule")
def one_rule():
    t_one = T(10, "one formula", 1.0)
    t_none = T(10, "no special", 4.4)
    t_every = T(10, "every pair", 6.0)
    t_fails = T(10, "none fails", 7.0)
    t_strong = T(10, "equally strong", 9.0)
    t_harder = T(10, "safecurves project", 10.4)
    t_lib = T(10, "tested library", 12.8)
    d = Y.E_D
    out = g("fade", t_one, rect(10, 8, 340, 66, P, 10, LIME)
            + txt(180, 34, f"x₃ = (x₁y₂ + y₁x₂) / (1 + {d}·x₁x₂y₁y₂)", 14, LW, code=True)
            + txt(180, 60, f"y₃ = (y₁y₂ − x₁x₂) / (1 − {d}·x₁x₂y₁y₂)", 14, LW, code=True))
    gx, gy, c = 14, 108, 3
    n = len(E_PTS)
    w = n * c
    out += txt(gx + w / 2, 98, "Edwards toy: all pairs", 13, MUT) + rect(gx - 1, gy - 1, w + 2, w + 2, P, 3, MID, 1.5)
    out += g("grow", t_every, rect(gx, gy, w, w, LIME, 2))
    out += g("pop", t_fails, txt(gx + w / 2, gy + w + 22, f"0 of {E_PAIRS} fail", 15, LIME, weight=600))
    out += g("fade", t_strong, txt(258, 98, "strength", 13, MUT))
    for i, name in enumerate(("secp256k1", "P-256", "Curve25519")):
        y = 118 + i * 40
        out += g("fade", t_strong, txt(174, y - 2, name, 13, LW, "start", weight=600))
        out += g("grow", t_strong + i * .2, rect(174, y + 5, 118, 10, LW, 3))
        out += g("fade", t_strong + .6 + i * .2, txt(346, y + 15, "~128-bit", 12, MUT, "end"))
    out += g("fade", t_harder, txt(258, 242, "other two: SafeCurves", 13, CORAL) + txt(258, 259, "calls safe code very hard", 13, CORAL))
    out += cap("use a tested library", t_lib, 290, LIME, 15)
    return out


# ---------- card 11: the list ----------
@fig("SupportList")
def support_list():
    t_where = T(11, "ethereum key live", 1.6)
    t_apple = T(11, "apple's chip", 3.6)
    t_android = T(11, "android's", 6.4)
    t_aws = T(11, "aws", 8.6)
    t_yes = T(11, "so yes", 11.2)
    t_change = T(11, "these lists", 12.4)
    t_hsm = T(11, "hardware security", 14.4)
    xs = [190, 254, 318]
    out = txt(12, 36, "curve list", 13, MUT, "start")
    for x, name in zip(xs, F.CURVES):
        out += txt(x, 36, name, 12, LW, weight=600)
    out += g("fade", t_where, rect(222, 46, 64, 186, "none", 8, LIME, 2, True) + txt(254, 16, "Ethereum", 13, LIME, weight=600))
    rows = [(t_apple, "Apple Secure", "Enclave"), (t_android, "Android", "StrongBox"), (t_aws, "AWS KMS", "")]
    for i, ((t, a, b), (_, has)) in enumerate(zip(rows, F.SUPPORT)):
        y = 56 + i * 60
        label = txt(16, y + (21 if b else 30), a, 14, LW, "start", weight=600) + (txt(16, y + 39, b, 14, LW, "start", weight=600) if b else "")
        out += rect(8, y, 344, 50, P, 9) + g("fade", t, label)
        for j, curve in enumerate(F.CURVES):
            mark = tick(xs[j], y + 25, 9) if curve in has else cross(xs[j], y + 25, 7)
            out += g("pop", t + .5 + j * .25, mark)
    out += g("pop", t_yes, rect(227, 56 + 120 + 5, 54, 40, "none", 8, LIME, 3))
    out += g("fade", t_change, txt(180, 256, "listed by each product's docs, December 2026", 12, MUT))
    out += cap("any HSM: read its curve list", t_hsm, 284, LIME, 15)
    return out


# ---------- card 12: the key comes out ----------
@fig("KeyComesOut")
def key_comes_out():
    t_help = .4
    t_wrap = T(12, "wrapping key", 2.4)
    t_locks = T(12, "locks up", 4.4)
    t_sign = T(12, "to sign", 6.6)
    t_mem = T(12, "ordinary memory", 9.6)
    t_hack = T(12, "hacked app", 11.4)
    out = g("fade", t_help, rect(10, 26, 136, 112, P, 14, LW, 2.5) + txt(78, 48, "chip (P-256)", 13, LW, weight=600))
    out += g("up", t_wrap, key_icon(52, 92, LIME) + txt(78, 124, "wrapping key", 13, LIME, weight=600))
    locked = rect(10, 176, 136, 56, P, 9, MUT) + txt(78, 198, "secp256k1 key", 13, LW, weight=600) + txt(78, 219, "encrypted on disk", 12, MUT)
    out += g("up", t_locks, locked) + g("fade", t_locks + .3, line("M78 140 V170", LIME, 2.5, True))
    out += g("fade", t_sign, rect(196, 26, 154, 206, "none", 14, MUT, 2, True) + txt(273, 48, "app memory", 13, MUT, weight=600))
    out += g("fade", t_sign + .3, right(150, 190, 204))
    plain = rect(208, 92, 130, 54, LW, 9) + key_icon(222, 119, G) + txt(296, 115, "plain key", 13, G, weight=600) + txt(296, 134, "signs", 12, G)
    out += g("fade", t_sign + .6, move(t_sign + .7, -198, 90, plain))
    out += g("pop", t_hack, rect(214, 172, 118, 40, CORAL, 9) + txt(273, 197, "hacked app", 14, INK, weight=600)
             + line("M273 170 V152 M267 159 L273 151 L279 159", CORAL, 3))
    out += cap("signing happens outside the chip", t_mem, 270, CORAL, 15)
    return out


# ---------- card 13: passkey and wallets ----------
def sup(x, y, parts, fs, fill):
    """Text with raised exponents: parts alternate between normal text and an exponent."""
    out, up = "", False
    for i, part in enumerate(parts):
        if i % 2:
            out += f'<tspan dy="-5" font-size="12">{esc(part)}</tspan>'
            up = True
        else:
            out += f'<tspan dy="5">{esc(part)}</tspan>' if up else esc(part)
            up = False
    return f'<text x="{x:g}" y="{y:g}" text-anchor="middle" font-size="{fs}" fill="{fill}">{out}</text>'


def phone(x, y):
    return (rect(x, y, 76, 128, P, 14, LW, 2.5) + line(f"M{x + 28} {y + 10} H{x + 48}", MUT, 3)
            + key_icon(x + 20, y + 56, LIME) + txt(x + 38, y + 90, "passkey", 13, LW, weight=600) + txt(x + 38, y + 108, "P-256", 13, LIME, weight=600))


@fig("PasskeyWallet")
def passkey_wallet():
    t_pass = T(13, "passkey", .8)
    t_normal = T(13, "normal ethereum", 3.6)
    t_no = T(13, "cannot sign", 6.6)
    t_smart = T(13, "smart wallet", 8.0)
    t_code = T(13, "its code", 9.4)
    t_cost = T(13, "too expensive", 13.0)
    out = g("up", t_pass, phone(12, 76))
    out += g("up", t_normal, rect(160, 34, 190, 70, P, 10, MUT) + txt(255, 60, "normal account", 14, LW, weight=600) + txt(255, 86, "secp256k1 only", 13, MUT))
    out += g("fade", t_no, line("M94 118 L154 76", CORAL, 3, True)) + g("pop", t_no + .2, cross(124, 97, 9, CORAL, 4))
    out += g("up", t_smart, rect(160, 150, 190, 92, P, 10, LIME) + txt(255, 176, "smart wallet", 14, LW, weight=600) + txt(255, 198, "a contract", 13, MUT))
    out += drawn("M94 160 L154 192", t_smart + .4, LIME, 3)
    out += g("pop", t_code, pill(178, 208, 154, 26, "if signature ok: pay", G, LIME, LIME, 12, True))
    out += g("up", t_cost, txt(180, 270, "P-256 math in contract code:", 14, LW) + txt(180, 290, "far too expensive", 15, CORAL, weight=600))
    return out


# ---------- card 14: the precompile ----------
@fig("BuiltInChecker")
def built_in_checker():
    t_pre = T(14, "precompile", 2.2)
    t_addr = T(14, "fixed address", 4.4)
    t_fusaka = T(14, "fusaka", 6.0)
    t_hand = T(14, "you hand", 9.0)
    t_hash = T(14, "a hash", 9.5)
    t_sig = T(14, "a signature", 10.2)
    t_key = T(14, "public key", 11.0)
    t_gas = T(14, "six thousand", 12.4)
    t_roll = T(14, "rollups", 14.8)
    assert F.P256VERIFY_INPUT_BYTES == 5 * 32
    out = ""
    for i, (name, t) in enumerate((("hash", t_hash), ("r", t_sig), ("s", t_sig + .2), ("x", t_key), ("y", t_key + .2))):
        x = 14 + i * 67
        out += g("fade", t, move(t + .05, 0, -16, rect(x, 34, 60, 38, LW, 7) + txt(x + 30, 51, name, 13, G, weight=600) + txt(x + 30, 66, "32 bytes", 12, G)))
    out += g("fade", t_hand, txt(180, 20, f"input: {F.P256VERIFY_INPUT_BYTES} bytes", 13, MUT))
    out += g("fade", t_hand + .3, down(180, 76, 96))
    out += g("up", t_pre, rect(60, 100, 240, 66, P, 12, LIME, 2.5) + txt(180, 128, "P256VERIFY", 17, LW, code=True, weight=600))
    out += g("fade", t_addr, txt(180, 153, f"address {F.P256VERIFY_ADDRESS:#x}", 14, LIME, code=True))
    out += g("fade", t_key + .6, down(180, 170, 190)) + g("pop", t_key + .9, pill(120, 194, 120, 28, "valid: 1", LIME, None, G, 14))
    out += g("up", t_gas, txt(96, 250, f"{F.P256VERIFY_GAS} gas", 18, LW, weight=600))
    out += g("fade", t_gas + .5, txt(262, 250, f"ecrecover: {F.ECRECOVER_GAS}", 13, MUT))
    year, month, day = F.FUSAKA_MAINNET.split("-")
    assert (year, month) == ("2025", "12")
    out += g("pop", t_fusaka, txt(180, 280, "Ethereum mainnet since December 2025", 13, LIME, weight=600))
    out += g("fade", t_roll, txt(180, 297, f"rollups first: RIP-7212, {F.RIP7212_GAS} gas", 12, MUT))
    return out


# ---------- card 15: one payment ----------
@fig("PasskeyPayment")
def passkey_payment():
    t_wants = T(15, "wants alice", .6)
    t_chal = T(15, "becomes the challenge", 3.4)
    t_not = T(15, "does not sign", 5.6)
    t_own = T(15, "its own", 7.2)
    t_client = T(15, "client data", 8.8)
    t_rebuild = T(15, "rebuilds", 11.0)
    t_check = T(15, "checks the challenge", 12.2)
    t_ask = T(15, "asks the precompile", 14.6)
    t_one = T(15, "only a one", 16.0)
    out = g("up", t_wants, rect(10, 8, 160, 40, P, 9, LW) + txt(90, 33, "pay Bob 1 coin", 14, LW, weight=600))
    out += g("fade", t_chal, right(174, 196, 28) + rect(200, 8, 150, 40, LW, 9) + txt(275, 25, "challenge =", 12, G) + txt(275, 42, "payment hash", 13, G, weight=600))
    out += g("fade", t_not, txt(10, 72, "Alice's phone signs:", 13, MUT, "start"))
    out += g("up", t_own, rect(10, 80, 118, 56, P, 9, MUT) + txt(69, 104, "phone's own", 13, LW, weight=600) + txt(69, 122, "bytes", 13, LW, weight=600))
    out += g("fade", t_client, txt(138, 114, "+", 18, LW, weight=600) + rect(148, 80, 202, 56, P, 9, LIME)
             + txt(249, 102, "hash of client data", 13, LW, weight=600) + txt(249, 124, "challenge inside", 13, LIME, weight=600))
    out += g("fade", t_rebuild, txt(10, 160, "the contract:", 13, MUT, "start"))
    rows = [(t_rebuild, "rebuild the signed message"), (t_check, "challenge = this payment?"), (t_ask, "ask P256VERIFY")]
    for i, (t, s) in enumerate(rows):
        y = 168 + i * 32
        out += g("up", t, rect(10, y, 280, 27, P, 7) + txt(22, y + 19, s, 13, LW, "start", weight=600))
        out += g("pop", t + (.9 if i < 2 else .7), tick(272, y + 13, 7))
    out += g("pop", t_one, rect(300, 232, 50, 59, LIME, 9) + txt(325, 260, "1", 22, G, weight=600) + txt(325, 280, "pay", 13, G, weight=600))
    out += cap("anything else: refuse", t_one + .9, 290, LIME, 14).replace('x="180"', 'x="150"')
    return out


# ---------- card 16: silent failure ----------
@fig("SilentFailure")
def silent_failure():
    t_never = T(16, "never reverts", 1.0)
    t_nothing = T(16, "returns nothing", 3.4)
    t_succ = T(16, "still succeeds", 5.0)
    t_junk = T(16, "junk signature", 7.2)
    t_only = T(16, "only checks", 8.6)
    t_pays = T(16, "pays them", 10.2)
    t_read = T(16, "read what", 11.4)
    t_chal = T(16, "check the challenge", 13.8)
    out = g("up", t_junk, rect(10, 30, 92, 48, CORAL, 9) + txt(56, 50, "Mallory", 13, INK, weight=600) + txt(56, 69, "junk bytes", 12, INK))
    out += g("fade", t_junk + .4, right(106, 126, 54, CORAL, 3))
    out += rect(130, 26, 104, 56, P, 10, LIME) + txt(182, 58, "P256VERIFY", 13, LW, code=True, weight=600)
    out += g("fade", t_never, txt(182, 18, "never reverts", 13, MUT))
    out += g("fade", t_nothing, right(238, 256, 54) + rect(260, 30, 90, 48, "none", 9, MUT, 2, True) + txt(305, 59, "(empty)", 13, MUT, code=True))
    out += g("pop", t_succ, pill(126, 92, 114, 28, "call: success", P, LIME, LIME, 13))
    bad = rect(10, 138, 164, 100, P, 10, CORAL) + txt(92, 162, "if call succeeded", 13, LW, code=True) + txt(92, 184, "  pay()", 13, LW, code=True)
    out += g("up", t_only, bad) + g("pop", t_pays, pill(42, 198, 100, 30, "PAID ✗", CORAL, None, INK, 15))
    good = rect(186, 138, 164, 100, P, 10, LIME) + txt(268, 162, "if output == 1", 13, LW, code=True) + txt(268, 184, "  pay()", 13, LW, code=True)
    out += g("up", t_read, good) + g("pop", t_read + .9, pill(218, 198, 100, 30, "refused ✓", LIME, None, G, 14))
    out += cap("and check the challenge is this payment", t_chal, 272, LIME, 14)
    return out


os.makedirs(OUT, exist_ok=True)
for name, fn in FIG.items():
    svg = fn()
    assert "{" not in svg and "}" not in svg, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print(f"{len(FIG)} figures, timings {'from narration' if CARDS else 'placeholders'}")
