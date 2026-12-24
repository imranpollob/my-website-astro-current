"""Generate the cr-nonce-reuse short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s -B scripts/lang/cr-nonce-reuse/figures.py src/components/shorts/figures/cr-nonce-reuse
Every toy number comes from sims/ (the same functions sims/*.py assert on); the real nonces and signature
bytes are the RFC 6979 vectors in sims/rfc6979.py. Counts from the 2013 study are in sims/_facts.py.
Animation timings come from the narration's word timings in public/shorts/cr-nonce-reuse/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import runpy
import sys
from contextlib import redirect_stdout
from io import StringIO

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "cr-nonce-reuse"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import _facts as F  # noqa: E402
import _toy as T  # noqa: E402


def sim(name):
    """Run a sim (its asserts included) and hand back its variables."""
    with redirect_stdout(StringIO()):
        return runpy.run_path(os.path.join(HERE, "sims", name + ".py"))


REUSE, BIAS, RFC = sim("reuse"), sim("bias"), sim("rfc6979")

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def At(card, phrase, fallback):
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
SIG1, SIG2 = REUSE["sig1"], REUSE["sig2"]
(R, S1), (_, S2) = SIG1, SIG2
Z1, Z2 = T.h(T.MSG1), T.h(T.MSG2)
K, D = REUSE["k"], REUSE["d"]
PUB = REUSE["pub"]
ONE, TWO, BOTH = REUSE["one"], REUSE["two"], REUSE["both"]
ROWS = REUSE["rows"]
assert (R, K, D) == (SIG2[0], T.NONCE, T.KEY) and BOTH == [(K, D)]
DS, DZ = (S1 - S2) % T.N, (Z1 - Z2) % T.N
assert DS * K % T.N == DZ
LEFT1 = (S1 * K - Z1) % T.N          # what r * d must equal
assert R * D % T.N == LEFT1
(R_A, S_A, K_A), (R_B, S_B, K_B) = RFC["sigs"][b"sample"], RFC["sigs"][b"test"]
STEPS = BIAS["steps"]


def hx(n, k=8):
    return f"{n:064X}"[:k] + "…"


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def swap(t, old, new):
    """old is visible until t, then new."""
    return g("out", t, old) + g("fade", t + 0.3, new)


def move(t_move, dx, dy, inner):
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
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


def down(x, y1, y2, d, color=LIME, w=2.5):
    return drawn(f"M{x:g} {y1:g} V{y2:g} m-6 -7 l6 7 l6 -7", d, color, w)


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def wraps(d, y=292):
    return g("fade", d, txt(180, y, f"toy curve: counting wraps at {T.N}", 12, MUT))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def person(x, y, name, fill=LW, ink=G, r=17):
    return circle(x, y, r, fill) + txt(x, y + 6, name[0], 17, ink, weight=600) + txt(x, y + r + 15, name, 12, MUT)


def key_icon(x, y, color=LIME):
    """A small key; (x, y) is the centre of its ring."""
    return circle(x, y, 6, "none", color, 2.5) + line(f"M{x + 6:g} {y:g} H{x + 22:g} M{x + 17:g} {y:g} v6 M{x + 22:g} {y:g} v6", color, 2.5)


def join(*parts):
    return "\n".join(parts)


def sigcard(x, y, title, r, s, w=160):
    """A signature: title, then its two halves side by side."""
    half = (w - 24) / 2
    return (rect(x, y, w, 70, P, 10, LW) + txt(x + w / 2, y + 20, title, 13, LW, weight=600)
            + pill(x + 8, y + 30, half, 30, f"r {r}", MID, MID, LW, 15, True)
            + pill(x + 16 + half, y + 30, half, 30, f"s {s}", MID, MID, LW, 15, True))


def mark_r(x, y, w=160):
    """A coral ring on a sigcard's first half."""
    return rect(x + 8, y + 30, (w - 24) / 2, 30, "none", 8, CORAL, 3.5)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, sigcard(10, 26, "signature 1", R, S1)),
    g("up", 0.5, sigcard(190, 26, "signature 2", R, S2)),
    g("pop", 1.0, mark_r(10, 26) + mark_r(190, 26)),
    drawn("M50 96 V124 H166 V144 m-6 -7 l6 7 l6 -7", 1.3, CORAL, 3),
    drawn("M230 96 V124 H194 V144 m-6 -7 l6 7 l6 -7", 1.3, CORAL, 3),
    g("pop", 1.8, rect(84, 150, 192, 62, CORAL, 14) + key_icon(112, 181, INK) + txt(204, 188, f"key = {D}", 22, INK, code=True, weight=600)),
    cap("one number, used twice", 2.2, y=256, fs=20),
)

# ---------- 2 the puzzle ----------
t_reads, t_two, t_match, t_empty, t_server, t_what = (
    At(2, "reads two", 0.5), At(2, "two numbers", 3.5), At(2, "number matches", 5.0), At(2, "wallet is empty", 7.0),
    At(2, "No server", 8.5), At(2, "What gave", 10.0))


def chainrow(y, n, s):
    return (rect(16, y, 328, 42, P, 10, MID) + txt(28, y + 26, f"withdrawal {n}", 13, LW, "start", weight=600)
            + pill(168, y + 7, 78, 28, f"r {R}", MID, MID, LW, 15, True) + pill(256, y + 7, 78, 28, f"s {s}", MID, MID, LW, 15, True))


figs["TwoWithdrawals"] = join(
    g("fade", 0.2, txt(180, 18, "the public chain", 13, MUT)),
    g("up", t_reads, chainrow(28, 1, S1)),
    g("up", t_reads + 0.5, chainrow(78, 2, S2)),
    g("pop", t_match, rect(168, 35, 78, 28, "none", 8, CORAL, 3.5) + rect(168, 85, 78, 28, "none", 8, CORAL, 3.5) + line("M207 63 V85", CORAL, 3.5)),
    g("up", t_reads, person(44, 162, "Mallory", CORAL, INK)),
    drawn("M62 148 L100 126 m-10 0 l10 0 l-4 9", t_reads + 0.6, CORAL),
    g("up", 0.4, rect(136, 140, 208, 62, P, 12, LW) + txt(240, 162, "exchange wallet", 13, LW, weight=600)
      + rect(152, 172, 176, 18, MID, 5)),
    g("fade", 0.4, g("out", t_empty, rect(152, 172, 176, 18, LIME, 5))),
    g("pop", t_empty + 0.6, txt(240, 186, "empty", 14, CORAL, weight=600)),
    g("up", t_server, rect(70, 222, 220, 30, P, 8, LIME) + txt(166, 242, "no server broken into", 13, LW, weight=600) + tick(272, 237)),
    g("pop", t_what, txt(180, 284, "what gave it away?", 19, CORAL, weight=600)),
)

# ---------- 4 two secrets ----------
t_key, t_nonce, t_first, t_second = (
    At(4, "private key", 1.5), At(4, "the nonce", 4.0), At(4, "first half", 6.5), At(4, "second half", 10.0))
figs["TwoSecrets"] = join(
    g("up", 0.3, pill(248, 30, 104, 34, "message", MID, LW, LW, 14) + txt(300, 82, "public", 12, MUT)),
    g("up", t_key, pill(128, 30, 112, 34, "private key d", P, LIME, LIME, 14) + txt(184, 82, "kept for years", 12, LIME)),
    g("up", t_nonce, rect(8, 30, 112, 34, P, 8, CORAL, 2.5, True) + txt(64, 52, "nonce k", 14, CORAL, weight=600) + txt(64, 82, "used once", 12, CORAL)),
    g("fade", t_key, txt(184, 18, "secret", 12, LIME, weight=600)),
    g("fade", t_nonce, txt(64, 18, "secret", 12, CORAL, weight=600)),
    down(44, 92, 176, t_first, CORAL),
    g("pop", t_first + 0.6, rect(14, 182, 104, 44, LW, 10) + txt(66, 210, "r", 20, G, code=True, weight=600)),
    g("fade", t_first + 0.9, txt(66, 244, "first half", 13, LW)),
    drawn("M92 92 L246 172", t_second, CORAL, 2),
    drawn("M184 92 L264 172", t_second + 0.3, LIME, 2),
    drawn("M304 92 L286 172", t_second + 0.6, LW, 2),
    drawn("M122 204 H218 m-8 -6 l8 6 l-8 6", t_second + 0.9, LW, 2),
    g("pop", t_second + 1.3, rect(226, 182, 104, 44, LW, 10) + txt(278, 210, "s", 20, G, code=True, weight=600)),
    g("fade", t_second + 1.5, txt(278, 244, "second half", 13, LW)),
    cap("one signature is the pair r and s", t_second + 2.0, y=282, fs=14),
)

# ---------- 5 and 6: the grid of (nonce, key) pairs ----------
STEP, X0, Y0 = 5.8, 96, 98


def gx(k):
    return X0 + (k - 1) * STEP


def gy(d):
    return Y0 + (30 - d) * STEP


def board():
    dots = " ".join(f"M{gx(k):g} {gy(d):g}h.01" for k in range(1, 31) for d in range(1, 31))
    return (rect(X0 - 8, Y0 - 8, 29 * STEP + 16, 29 * STEP + 16, P, 8)
            + f'<path d="{dots}" fill="none" stroke="{MID}" stroke-width="2.4" stroke-linecap="round"/>'
            + txt(180, Y0 + 29 * STEP + 24, f"every nonce k →   (toy: wraps at {T.N})", 12, MUT)
            + txt(X0 - 14, Y0 + 2, "key d ↑", 12, MUT, "end"))


def dots(pairs, color, d0, spread, square=False):
    out = []
    for i, (k, d) in enumerate(sorted(pairs)):
        shape = rect(gx(k) - 3, gy(d) - 3, 6, 6, color, 1) if square else circle(gx(k), gy(d), 3.4, color)
        out.append(g("pop", d0 + spread * i / len(pairs), shape))
    return "".join(out)


def eq(y, s, z, color=LIME, fill=P):
    return rect(58, y, 244, 30, fill, 8, color) + txt(180, y + 21, f"{s}·k = {z} + {R}·d", 17, LW, code=True, weight=600)


t_eq, t_unknown, t_two, t_count = (
    At(5, "one equation", 0.4), At(5, "not the key", 3.5), At(5, "two unknowns", 9.0), At(5, "twenty nine", 11.0))
figs["OneEquation"] = join(
    g("up", t_eq, rect(8, 6, 344, 34, P, 8, LIME) + txt(180, 29, "s · k = z + r · d", 18, LW, code=True, weight=600)),
    g("up", t_eq + 0.6, txt(180, 62, f"signature 1:   {S1}·k = {Z1} + {R}·d", 14, LW, code=True)),
    g("pop", t_unknown, txt(180, 82, "k and d are unknown", 13, CORAL, weight=600)),
    g("fade", t_eq + 0.8, board()),
    dots(ONE, LIME, t_two, max(1.2, t_count - t_two)),
    g("pop", t_count, rect(278, 140, 76, 56, P, 10, LIME) + txt(316, 168, str(len(ONE)), 24, LIME, weight=600) + txt(316, 187, "pairs fit", 12, LW)),
)

t_sign, t_rep, t_second6, t_only = (
    At(6, "signs another", 0.5), At(6, "half repeats", 3.5), At(6, "second equation", 6.0), At(6, "Only one pair", 10.0))
figs["SecondEquation"] = join(
    g("up", 0.2, eq(6, S1, Z1)),
    g("up", t_second6, eq(42, S2, Z2, LW)),
    g("pop", t_rep, pill(306, 12, 48, 60, f"r {R}", CORAL, CORAL, INK, 14, True)),
    g("pop", t_sign, pill(4, 24, 48, 30, "same k", P, CORAL, CORAL, 12)),
    board(),
    dots(ONE, LIME, 0.3, 0.8),
    dots(TWO, LW, t_second6 + 0.4, 1.4, square=True),
    g("pop", t_only, circle(gx(K), gy(D), 11, "none", CORAL, 3.5) + circle(gx(K), gy(D), 4.5, CORAL)),
    drawn(f"M{gx(K) - 12:g} {gy(D):g} H62", t_only + 0.4, CORAL),
    g("pop", t_only + 0.9, rect(3, gy(D) - 22, 58, 44, CORAL, 8) + txt(32, gy(D) - 4, f"k = {K}", 13, INK, code=True, weight=600)
      + txt(32, gy(D) + 15, f"d = {D}", 13, INK, code=True, weight=600)),
    g("fade", t_only + 1.0, txt(316, 180, "one pair", 13, CORAL, weight=600) + txt(316, 198, "fits both", 13, CORAL, weight=600)),
)

# ---------- 7 the public list ----------
t_keeps, t_match7, t_study, t_found = (
    At(7, "keeps every", 0.4), At(7, "Matching first", 4.0), At(7, "A study", 7.0), At(7, "one hundred and fifty eight", 10.0))
parts = [g("fade", 0.2, txt(24, 18, "signed by one key", 12, MUT, "start") + txt(248, 18, "r", 13, MUT) + txt(314, 18, "s", 13, MUT))]
for i, (msg, (r, s)) in enumerate(ROWS):
    y = 26 + i * 34
    parts.append(g("up", t_keeps + i * 0.3, rect(12, y, 336, 29, P, 7, MID) + txt(24, y + 20, msg, 13, LW, "start")
                   + txt(248, y + 20, str(r), 15, LW, code=True, weight=600) + txt(314, y + 20, str(s), 15, LW, code=True)))
    if r == R:
        parts.append(g("pop", t_match7, rect(226, y + 2, 44, 25, "none", 6, CORAL, 3.5)))
parts.append(drawn("M226 74 H212 V142 H226", t_match7 + 0.4, CORAL))
parts.append(g("up", t_study, rect(40, 204, 280, 62, P, 12, LW) + txt(180, 224, f"Bitcoin, a {F.STUDY_YEAR} study", 13, MUT)))
parts.append(g("pop", t_found, txt(180, 253, f"{F.KEYS_WITH_REPEATED_R} keys reused an r", 18, CORAL, weight=600)))
parts.append(cap("no secret needed to spot it", t_match7 + 0.8, y=290, fs=14))
figs["PublicList"] = join(*parts)

# ---------- 8 the key part cancels ----------
t_each, t_same, t_sub, t_left, t_div = (
    At(8, "Each signature", 4.0), At(8, "is the same in both", 6.0), At(8, "subtract one", 9.0), At(8, "One unknown", 12.0),
    At(8, "out comes", 13.5))


def eqrow(y, label, s, z):
    return (txt(16, y + 6, label, 12, MUT, "start") + txt(122, y + 8, f"{s}·k", 20, LW, "end", True, 600)
            + txt(142, y + 8, "=", 20, LW, code=True) + txt(188, y + 8, str(z), 20, LW, "end", True, 600)
            + txt(214, y + 8, "+", 20, LW, code=True) + txt(236, y + 8, f"{R}·d", 20, LW, "start", True, 600))


figs["CancelKey"] = join(
    g("up", t_each, eqrow(36, "sig 1", S1, Z1)),
    g("up", t_each + 0.6, eqrow(80, "sig 2", S2, Z2)),
    g("pop", t_same, rect(228, 20, 88, 34, "none", 8, CORAL, 3) + rect(228, 64, 88, 34, "none", 8, CORAL, 3)
      + txt(272, 118, "same in both", 13, CORAL, weight=600)),
    drawn("M232 37 H312", t_sub + 0.8, CORAL, 3.5),
    drawn("M232 81 H312", t_sub + 1.0, CORAL, 3.5),
    g("fade", t_sub, line("M16 132 H344", LW, 2) + txt(16, 160, "subtract", 12, MUT, "start")),
    g("up", t_sub + 1.4, txt(122, 162, f"{DS}·k", 22, LIME, "end", True, 600) + txt(142, 162, "=", 22, LIME, code=True)
      + txt(188, 162, str(DZ), 22, LIME, "end", True, 600)),
    g("pop", t_left, txt(276, 161, "one unknown", 13, LIME, weight=600)),
    down(142, 176, 196, t_div - 0.3),
    g("pop", t_div, rect(72, 204, 140, 46, CORAL, 12) + txt(142, 235, f"k = {K}", 24, INK, code=True, weight=600)),
    g("fade", t_div + 0.3, txt(276, 232, "the nonce", 13, CORAL, weight=600)),
    wraps(t_div + 0.8, y=284),
)

# ---------- 9 the key falls out ----------
t_put, t_solve, t_hops, t_right, t_any, t_tell = (
    At(9, "Put five", 0.3), At(9, "solves to", 3.5), At(9, "Thirteen hops", 5.5), At(9, "it is right", 8.0),
    At(9, "sign anything", 10.0), At(9, "cannot tell", 12.0))
figs["KeyFalls"] = join(
    g("up", t_put, rect(8, 8, 344, 36, P, 8, MID) + txt(24, 32, "sig 1", 12, MUT, "start")
      + txt(196, 33, f"{S1}·{K} = {Z1} + {R}·d", 18, LW, code=True, weight=600)),
    g("up", t_put + 1.0, txt(180, 70, f"{LEFT1} = {R}·d", 18, LW, code=True, weight=600)),
    g("pop", t_solve, rect(84, 82, 192, 42, CORAL, 12) + key_icon(108, 103, INK) + txt(200, 111, f"key d = {D}", 21, INK, code=True, weight=600)),
    g("up", t_hops, rect(8, 136, 344, 36, P, 8, LIME) + txt(166, 159, f"{D} hops from G = ({PUB[0]},{PUB[1]})", 14, LW, code=True)),
    g("pop", t_right, tick(326, 153) + txt(180, 190, "the wallet's public key", 13, LIME, weight=600)),
    g("up", t_any, person(34, 226, "Mallory", CORAL, INK) + pill(68, 210, 156, 34, "send all to Mallory", CORAL, CORAL, INK, 13)),
    drawn("M228 227 H250 m-8 -6 l8 6 l-8 6", t_any + 0.5, CORAL),
    g("up", t_tell, rect(256, 204, 96, 48, P, 10, LIME) + txt(294, 224, "network", 12, MUT) + txt(294, 243, "valid", 15, LIME, weight=600) + tick(334, 236)),
    wraps(t_tell + 0.6, y=290),
)

# ---------- 10 the Android bug ----------
t_android, t_not, t_open, t_study10, t_one = (
    At(10, "Android's random", 3.5), At(10, "not set up", 5.0), At(10, "open to theft", 7.0), At(10, "leading cause", 9.0),
    At(10, "One address", 12.0))
TAKEN = [3, 17, 29, 44, 58, 71, 86, 103, 122, 140]
assert len(TAKEN) == F.TAKEN_FROM
parts = [
    g("up", t_android, rect(8, 8, 60, 100, P, 12, LW) + rect(26, 14, 24, 4, MID, 2) + rect(20, 40, 36, 36, MID, 8)
      + circle(29, 49, 3.5, LW) + circle(38, 58, 3.5, LW) + circle(47, 67, 3.5, LW) + txt(38, 98, "Android", 12, LW)),
    g("pop", t_not, pill(80, 24, 272, 34, "random generator not set up right", CORAL, CORAL, INK, 13)),
    g("up", t_open, pill(80, 68, 272, 32, "its Bitcoin wallets: open to theft", P, CORAL, LW, 13)),
    g("fade", t_study10, txt(8, 132, f"{F.KEYS_WITH_REPEATED_R} keys with a repeated r, several causes", 12, MUT, "start")),
]
for i in range(F.KEYS_WITH_REPEATED_R):
    x, y = 14 + (i % 20) * 11.6, 146 + (i // 20) * 12.5
    parts.append(g("fade", t_study10 + 0.2 + (i // 20) * 0.1, circle(x, y, 3.6, LW)))
for n, i in enumerate(TAKEN):
    x, y = 14 + (i % 20) * 11.6, 146 + (i // 20) * 12.5
    parts.append(g("pop", t_one + 0.8 + n * 0.12, circle(x, y, 4.8, CORAL)))
parts.append(g("up", t_one, rect(262, 158, 90, 66, CORAL, 10) + txt(307, 186, "one", 15, INK, weight=600) + txt(307, 206, "address", 15, INK, weight=600)))
parts.append(drawn("M242 190 H258 m-7 -6 l7 6 l-7 6", t_one + 2.0, CORAL, 3))
parts.append(cap(f"appears to have taken coins from {F.TAKEN_FROM}", t_one + 2.3, y=274, color=CORAL, fs=14))
figs["WeakGenerator"] = join(*parts)

# ---------- 11 the console ----------
t_ps, t_const, t_every, t_work = (
    At(11, "PlayStation", 0.4), At(11, "constant nonce", 5.0), At(11, "every signature", 7.0), At(11, "work out", 10.0))
parts = [
    g("up", t_ps, rect(52, 10, 256, 66, P, 16, LW) + rect(68, 24, 224, 5, MID, 2) + txt(180, 55, "PlayStation 3 software", 14, LW, weight=600)
      + circle(286, 56, 5, LIME)),
    g("pop", t_const, rect(92, 90, 176, 36, G, 8, CORAL, 2.5) + txt(180, 114, "same nonce every time", 13, CORAL, weight=600)),
]
for i in range(4):
    x = 8 + i * 87
    parts.append(g("up", t_every + i * 0.35, rect(x, 144, 82, 66, P, 8, LW) + txt(x + 41, 163, f"signed {i + 1}", 12, MUT)
                   + pill(x + 8, 171, 66, 28, "same r", MID, CORAL, CORAL)))
    parts.append(drawn(f"M180 128 L{x + 41} 142", t_every + i * 0.35 - 0.2, CORAL, 2))
parts.append(down(180, 214, 232, t_work - 0.2, CORAL))
parts.append(g("pop", t_work + 0.2, rect(66, 238, 228, 40, CORAL, 10) + key_icon(86, 258, INK) + txt(196, 263, "Sony's signing key", 15, INK, weight=600)))
figs["ConstantConsole"] = join(*parts)

# ---------- 12 derived nonces ----------
t_norand, t_builds, t_key12, t_msg12, t_hash, t_new, t_ed = (
    At(12, "no random number", 0.8), At(12, "builds the nonce", 5.0), At(12, "private key", 6.0), At(12, "and the message", 7.0),
    At(12, "keyed hash", 8.5), At(12, "A new message", 10.5), At(12, "EdDSA", 13.0))


def lane(x, msg, k, d):
    return (g("up", t_msg12 + d, pill(x, 56, 164, 30, f'message "{msg}"', MID, LW, LW, 13))
            + down(x + 82, 90, 104, t_hash - 0.3 + d)
            + down(x + 82, 146, 162, t_hash + 0.5 + d)
            + g("pop", t_hash + 0.9 + d, pill(x, 168, 164, 36, f"k {hx(k)}", G, LIME, LIME, 15, True)))


figs["DerivedNonce"] = join(
    g("fade", t_norand, rect(8, 10, 68, 32, P, 8, CORAL) + txt(42, 31, "no dice", 13, CORAL, weight=600)),
    g("up", t_key12, pill(96, 10, 168, 32, "one private key", P, LIME, LIME, 14) + key_icon(280, 26)),
    lane(8, "sample", K_A, 0),
    lane(188, "test", K_B, 0.3),
    g("up", t_hash, rect(8, 108, 344, 34, LW, 8) + txt(180, 130, "keyed hash of private key + message", 13, G, weight=600)),
    g("pop", t_new, txt(180, 228, "new message, new nonce", 15, LIME, weight=600)),
    g("fade", t_new + 0.6, txt(180, 250, "RFC 6979 test values, curve P-256", 12, MUT)),
    cap("EdDSA derives its nonce too", t_ed, y=284, color=LW, fs=14),
)

# ---------- 13 the same message twice ----------
t_again, t_rep13, t_very, t_written, t_nothing = (
    At(13, "same message again", 1.0), At(13, "nonce repeats", 3.0), At(13, "very same signature", 5.5), At(13, "written twice", 8.5),
    At(13, "learns nothing", 10.0))


def rfcrow(y, n):
    return (rect(8, y, 344, 36, P, 8, LW) + txt(20, y + 23, f"signing {n}", 13, MUT, "start")
            + txt(156, y + 23, f"r {hx(R_A)}", 13, LW, code=True) + txt(276, y + 23, f"s {hx(S_A)}", 13, LW, code=True))


figs["SameSignature"] = join(
    g("fade", 0.2, txt(180, 22, 'message "sample", signed twice', 13, MUT)),
    g("up", 0.4, rfcrow(32, 1)),
    g("up", t_again, rfcrow(74, 2)),
    g("pop", t_very, pill(116, 116, 128, 28, "identical", LIME, LIME, G, 14)),
    g("up", t_written - 1.0, rect(58, 164, 244, 34, P, 8, LIME) + txt(180, 187, "s·k = z + r·d", 17, LW, code=True, weight=600)),
    g("out", t_written + 0.9, g("fade", t_written - 0.6, move(t_written, 0, 42, rect(58, 164, 244, 34, P, 8, LIME)
                                                           + txt(180, 187, "s·k = z + r·d", 17, LW, code=True, weight=600)))),
    g("pop", t_written + 0.9, txt(180, 222, "one equation, two unknowns", 14, LW, weight=600)),
    cap("nothing new to solve with", t_nothing, y=266, fs=17),
)

# ---------- 14 both ingredients ----------
t_msg, t_too, t_keyonly, t_shares, t_both14, t_lib = (
    At(14, "message alone", 1.0), At(14, "can make it", 3.0), At(14, "key alone", 6.0), At(14, "shares one nonce", 8.0),
    At(14, "needs both", 9.5), At(14, "Use your", 12.0))


def recipe(y, inputs, color):
    return rect(8, y, 344, 66, P, 12, color) + txt(20, y + 24, "nonce from", 12, MUT, "start") + txt(20, y + 49, inputs, 16, LW, "start", weight=600)


figs["TwoIngredients"] = join(
    g("up", t_msg, recipe(10, "message only", CORAL)),
    g("pop", t_too, txt(336, 41, "Mallory can", 13, CORAL, "end", weight=600) + txt(336, 59, "compute it", 13, CORAL, "end", weight=600) + cross(195, 44, 9)),
    g("up", t_keyonly, recipe(86, "key only", CORAL)),
    g("pop", t_shares, txt(336, 117, "same for every", 13, CORAL, "end", weight=600) + txt(336, 135, "message", 13, CORAL, "end", weight=600) + cross(195, 120, 9)),
    g("up", t_both14, recipe(162, "key + message", LIME)),
    g("pop", t_both14 + 0.6, txt(336, 193, "secret, and new", 13, LIME, "end", weight=600) + txt(336, 211, "per message", 13, LIME, "end", weight=600) + tick(195, 196)),
    g("up", t_lib, rect(40, 246, 280, 34, LIME, 8) + txt(180, 268, "use the library's mode", 15, G, weight=600)),
)

# ---------- 15 leaning nonces ----------
t_small, t_rules, t_three, t_one15, t_real, t_hund = (
    At(15, "always come out small", 2.5), At(15, "each signature", 5.0), At(15, "three signatures", 7.5), At(15, "just one", 9.0),
    At(15, "Real attacks", 10.5), At(15, "hundreds", 13.0))
TS = [t_rules + 0.3, max(t_three, t_rules + 1.3), max(t_one15, t_three + 0.8)]


def tile(d):
    return 14 + ((d - 1) % 10) * 33.4, 64 + ((d - 1) // 10) * 38


parts = [
    g("fade", 0.2, txt(180, 20, "every possible key", 13, MUT)),
    g("pop", t_small, pill(66, 28, 228, 28, f"toy: every nonce is under {BIAS['LIMIT']}", P, CORAL, CORAL, 13)),
]
for d in range(1, 31):
    x, y = tile(d)
    body = rect(x, y, 30, 32, LW, 6) + txt(x + 15, y + 21, str(d), 14, G, code=True, weight=600)
    gone_at = next((TS[i] for i, left in enumerate(STEPS) if d not in left), None)
    if gone_at is None:
        parts.append(g("up", 0.3, body))
        parts.append(g("pop", TS[2] + 0.5, rect(x - 2, y - 2, 34, 36, CORAL, 8) + txt(x + 15, y + 21, str(d), 15, INK, code=True, weight=600)))
    else:
        parts.append(g("up", 0.3, rect(x, y, 30, 32, P, 6, MID) + txt(x + 15, y + 21, str(d), 13, MUT, code=True)))
        parts.append(g("out", gone_at + (d % 7) * 0.05, body))
for i, (t, left) in enumerate(zip(TS, STEPS)):
    x = 12 + i * 114
    parts.append(g("pop", t + 0.4, rect(x, 186, 108, 46, P, 10, LIME) + txt(x + 54, 204, f"{i + 1} signature" + ("s" if i else ""), 12, MUT)
                   + txt(x + 54, 224, f"{len(left)} left", 16, LIME, weight=600)))
parts.append(g("up", t_real, rect(8, 244, 344, 48, P, 10, LW) + txt(180, 264, "real keys: lattice math", 13, MUT)))
parts.append(g("pop", t_hund, txt(180, 284, "hundreds of Bitcoin keys computed", 14, CORAL, weight=600)))
figs["LeaningNonce"] = join(*parts)

# ---------- 16 leaked for good ----------
t_old, t_forever, t_update, t_newkey, t_send, t_good = (
    At(16, "Old signatures", 0.4), At(16, "forever", 2.0), At(16, "fixing the generator", 4.0), At(16, "make a new key", 6.0),
    At(16, "send their coins", 8.0), At(16, "good random", 10.0))
parts = [g("fade", t_old, txt(180, 18, "the chain", 13, MUT))]
for i in range(4):
    x = 10 + i * 88
    parts.append(g("up", t_old + i * 0.15, rect(x, 28, 76, 52, P, 8, MID) + (line(f"M{x + 76} 54 H{x + 88}", MID, 3) if i < 3 else "")))
for i, x in ((1, 98), (2, 186)):
    parts.append(g("pop", t_old + 0.8 + i * 0.2, pill(x + 8, 40, 60, 28, f"r {R}", CORAL, CORAL, INK, 14, True)))
parts.append(g("pop", t_forever, txt(180, 100, "stays public forever", 13, CORAL, weight=600)))
parts.append(g("up", t_update, pill(88, 110, 184, 32, "fix the generator", MID, LW, LW, 14)))
parts.append(g("pop", t_update + 0.9, txt(316, 131, "not enough", 12, CORAL, weight=600) + line("M96 126 H264", CORAL, 3)))
parts.append(g("up", 0.6, rect(8, 156, 132, 78, P, 12, CORAL) + key_icon(32, 178, CORAL) + txt(84, 183, "old key", 13, CORAL, weight=600)))
parts.append(g("up", t_newkey, rect(220, 156, 132, 78, P, 12, LIME) + key_icon(244, 178, LIME) + txt(296, 183, "new key", 13, LIME, weight=600)))
for i in range(3):
    x = 34 + i * 28
    parts.append(move(t_send + i * 0.25, -212, 0, circle(x + 212, 212, 10, LIME) + circle(x + 212, 212, 5, "none", G, 2)))
parts.append(drawn("M146 196 H212 m-8 -7 l8 7 l-8 7", t_send - 0.2, LIME, 3))
parts.append(g("up", t_good, rect(40, 252, 280, 34, P, 8, LW) + txt(180, 274, "new key needs good randomness", 13, LW, weight=600)))
figs["LeakedForever"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures written")
