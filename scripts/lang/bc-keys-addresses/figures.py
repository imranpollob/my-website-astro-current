"""Generate the bc-keys-addresses short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-keys-addresses/figures.py src/components/shorts/figures/bc-keys-addresses
Every number, key, hash and address comes from the sims next to this file. Animation timings come from the
narration's word timings in public/shorts/bc-keys-addresses/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _ec  # noqa: E402
import alice as alice_sim  # noqa: E402
import checksum  # noqa: E402
import toy  # noqa: E402

OUT = sys.argv[1]
SLUG = "bc-keys-addresses"
G_, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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


# ---------- drawing helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def attr(cls, d):
    return f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""


def g(cls, d, *body):
    return f"<g{attr(cls, d)}>" + "".join(body) + "</g>"


def during(t0, t1, *body):
    """Shown from t0 until t1."""
    return g("out", t1, g("fade", t0, *body))


def txt(x, y, s, fs=13, fill=LW, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=None):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += f' stroke-dasharray="{dash}"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def box(x, y, w, h, label, fill=P, ink=LW, stroke=None, fs=14, code=False, weight=600):
    return rect(x, y, w, h, fill, 9, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, "middle", code, weight)


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def path(d, color=LW, sw=3, dash=None):
    s = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def draw(d, color, t, sw=3):
    return (f'<path class="draw" style="--d:{t:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


def down(x, y0, y1, color=LW, sw=3):
    return path(f"M{x} {y0} V{y1} M{x - 6} {y1 - 7} L{x} {y1} L{x + 6} {y1 - 7}", color, sw)


def cap(s, t, y=284, color=LIME, fs=15):
    return g("fade", t, txt(180, y, s, fs, color, weight=600))


def short(h, a=8, b=6):
    return h[:a] + "…" + h[-b:]


def key_icon(x, y, color):
    return (circle(x, y, 9, "none", color, 4) + path(f"M{x + 9} {y} H{x + 36} M{x + 27} {y} V{y + 9} M{x + 35} {y} V{y + 9}", color, 4))


# ---------- numbers ----------
A = alice_sim.alice()
AK = format(A["key"], "064x")
ONE = _ec.mul(1)[0]
ONE_PUB = _ec.pub_bytes(ONE)
ONE_HASH = _ec.keccak256(ONE_PUB).hex()
ONE_ADDR = _ec.eth_address(ONE)
ONE_C = _ec.compressed(ONE).hex()
ONE_H160 = _ec.hash160(_ec.compressed(ONE)).hex()
ONE_B58 = _ec.base58check(0, _ec.hash160(_ec.compressed(ONE)))
ONE_B32 = _ec.segwit_v0(_ec.hash160(_ec.compressed(ONE)))
assert ONE_ADDR == checksum.RIGHT and ONE_HASH[24:] == ONE_ADDR[2:].lower()

PTS = toy.points()
HOPS = toy.hops(toy.KEY)

figs = {}

# ---------- cover ----------
figs["Cover"] = "\n".join([
    g("up", 0.2, rect(30, 14, 300, 62, P, 12, CORAL, 3) + key_icon(52, 45, CORAL) + txt(215, 39, "private key", 15, CORAL, weight=600)
      + txt(215, 62, short(AK), 14, LW, code=True)),
    g("fade", 0.7, down(180, 82, 108, LW) + txt(196, 100, "one way", 13, MUT, "start")),
    g("up", 0.9, rect(30, 114, 300, 62, LW, 12) + txt(180, 139, "public key", 15, G_, weight=600) + txt(180, 162, short(A["pub"], 10, 8), 14, G_, code=True)),
    g("fade", 1.4, down(180, 182, 208, LW) + txt(196, 200, "one way", 13, MUT, "start")),
    g("up", 1.6, rect(10, 214, 340, 68, LIME, 12) + txt(180, 239, "address", 15, G_, weight=600) + txt(180, 265, A["address"], 13, G_, code=True, weight=600)),
])

# ---------- 2 the hook ----------
t_addr, t_pay, t_mal, t_sec, t_work = (T(2, "her address", 0.8), T(2, "pay her", 2.4), T(2, "Mallory sees", 3.6),
                                       T(2, "secret number", 6), T(2, "work that number", 8.5))
figs["WhoCanSee"] = "\n".join([
    g("up", 0.6, rect(8, 12, 344, 70, LW, 12) + txt(22, 36, "Alice's address", 14, G_, "start", weight=600)
      + txt(180, 66, A["address"], 13, G_, code=True, weight=600)),
    g("fade", t_pay, txt(300, 112, "Bob pays", 13, MUT)),
    g("move", t_pay, g("fade", t_pay, circle(316, 34, 13, LIME) + txt(316, 39, "5", 15, G_, weight=600))).replace(
        f'class="move" style="--d:{t_pay:.2f}s"', f'class="move" style="--d:{t_pay + 0.25:.2f}s;--dy:88px"'),
    g("pop", t_mal, circle(56, 132, 26, CORAL) + txt(56, 138, "M", 20, INK, weight=600) + txt(56, 178, "Mallory", 14, CORAL, weight=600)),
    g("fade", t_mal + 0.3, path("M76 112 L104 90 M104 90 l-11 1 M104 90 l-3 11", CORAL) + txt(118, 118, "reads it", 13, CORAL, "start")),
    g("pop", t_sec, rect(176, 140, 168, 84, P, 12, LIME, 3) + txt(260, 164, "secret number", 14, LIME, weight=600)
      + txt(260, 204, "? ? ? ?", 24, LW, code=True, weight=600)),
    g("fade", t_work, path("M92 150 C120 156 140 172 168 182", CORAL, 3, "6 6") + path("M168 182 l-12 2 M168 182 l-8 -9", CORAL) + txt(128, 200, "work it out?", 15, CORAL, weight=600)),
    cap("Public address, secret key.", t_work + 0.8, y=270),
])

# ---------- 4 the random number ----------
t_flip, t_write, t_string, t_count, t_guess = (T(4, "Flip a coin", 0.5), T(4, "write down", 2.8), T(4, "That string", 4.6),
                                               T(4, "The number of possible", 6.8), T(4, "Nobody guesses", 9.5))
CELL, GX, GY = 10, 186, 14
row_t = [t_flip + 0.3 + i * max(0.12, (t_string - t_flip - 0.6) / 16) for i in range(16)]
grid = [rect(GX - 4, GY - 4, 16 * CELL + 8, 16 * CELL + 8, P, 8)]
for r in range(16):
    cells = "".join(rect(GX + c * CELL + 1, GY + r * CELL + 1, CELL - 2, CELL - 2, LIME if A["bits"][r * 16 + c] == "1" else MID, 2)
                    for c in range(16))
    grid.append(g("fade", row_t[r], cells))
coins = []
step = (t_string - t_flip) / 8
for i in range(8):
    b = A["bits"][i]
    face = circle(92, 74, 40, LIME if b == "1" else LW) + txt(92, 88, b, 40, G_, code=True, weight=600)
    coins.append(during(t_flip + i * step, t_flip + (i + 1) * step, face) if i < 7 else g("fade", t_flip + i * step, face))
first = circle(92, 74, 40, LW) + txt(92, 88, "?", 40, G_, code=True, weight=600)
figs["RandomNumber"] = "\n".join([
    during(0.5, t_flip, first),
    *coins,
    g("fade", t_flip, txt(92, 136, "256 coin flips", 15, LW, weight=600)),
    g("fade", t_write, txt(92, 160, "heads 1, tails 0", 13, MUT)),
    *grid,
    g("up", t_string, rect(8, 186, 344, 34, P, 9, CORAL) + txt(180, 208, "private key " + short(AK, 10, 10), 13, LW, code=True, weight=600)),
    g("fade", t_count, txt(180, 244, "possible keys: a 78 digit number", 15, LIME, weight=600)),
    g("fade", t_guess, txt(180, 270, "An example only. Never use it.", 13, CORAL, weight=600)),
])

# ---------- the toy grid ----------
SP = 5.2
X0, Y0 = 180 - 21 * SP, 32


def XY(p):
    return X0 + p[0] * SP, Y0 + (toy.TOY_P - 1 - p[1]) * SP


FRAME = rect(X0 - 10, Y0 - 10, 42 * SP + 20, 42 * SP + 20, P, 10)


def dots(pts, color=MUT, r=3):
    return "".join(circle(*XY(p), r, color) for p in pts)


# ---------- 5 the curve ----------
t_use, t_curve, t_board, t_rule, t_add2, t_start, t_g, t_toy = (
    T(5, "use a curve", 2), T(5, "secp256k1", 4), T(5, "board of dots", 6), T(5, "strict rule", 7), T(5, "adding two", 8),
    T(5, "Everyone starts", 10), T(5, "same dot", 11), T(5, "tiny toy", 13))
pp, qq, rr = HOPS[1], HOPS[2], HOPS[4]
assert _ec.add(pp, qq, toy.TOY_P) == rr
gx, gy = XY(HOPS[0])


def mark(p, label, color, r=6):
    x, y = XY(p)
    return circle(x, y, r, color) + txt(x + 10, y - 6, label, 14, color, "start", weight=600)


others = [p for p in PTS if p != HOPS[0]]
wave = (t_board - t_use) / ((len(others) + 2) // 3)
figs["SharedCurve"] = "\n".join([
    g("fade", t_curve, txt(180, 14, "secp256k1: y² = x³ + 7", 15, LW, weight=600)),
    g("fade", 0.3, FRAME),
    g("fade", t_use, txt(180, 272, "toy: numbers from 0 to 42", 13, CORAL, weight=600)),
    *[g("pop", t_use + wave * i, dots(others[i * 3:i * 3 + 3])) for i in range((len(others) + 2) // 3)],
    g("fade", t_board, dots([HOPS[0]])),
    during(t_rule, t_start, g("fade", t_rule, mark(pp, "P", LW) + mark(qq, "Q", LW)),
           draw("M%g %g L%g %g" % (*XY(pp), *XY(rr)), LIME, t_add2, 2), draw("M%g %g L%g %g" % (*XY(qq), *XY(rr)), LIME, t_add2, 2),
           g("pop", t_add2 + 0.6, circle(*XY(rr), 7, LIME) + txt(XY(rr)[0] - 8, XY(rr)[1] - 8, "P+Q", 14, LIME, "end", weight=600))),
    g("pop", t_g, circle(gx, gy, 8, LIME) + txt(gx - 11, gy + 5, "G", 17, LIME, "end", weight=600)),
    g("fade", t_toy, txt(180, 290, "real: same equation, 256-bit numbers", 13, MUT)),
])

# ---------- 6 hops ----------
t_add, t_each, t_secret, t_land = T(6, "Add G", 0.6), T(6, "Each hop", 4), T(6, "the secret is", 7.6), T(6, "The dot you land", 9)
n = len(HOPS)
hop_t = [t_each + (i - 1) * (t_land - 0.3 - t_each) / (n - 1) for i in range(n)]
hop_t[0] = t_add
trail, counter, moving = [], [], []
for i in range(1, n):
    a, b = XY(HOPS[i - 1]), XY(HOPS[i])
    d = f"M{a[0]:g} {a[1]:g} L{b[0]:g} {b[1]:g}"
    nxt = hop_t[i + 1] if i + 1 < n else hop_t[i] + 0.7
    trail.append(g("fade", nxt, path(d, MID, 1.5)))
    moving.append(during(hop_t[i], nxt, draw(d, LW, hop_t[i], 2.5), g("fade", hop_t[i] + 0.3, circle(*b, 6, LW))))
    trail.append(g("fade", hop_t[i] + 0.3, circle(*b, 4, LW)))
for i in range(n):
    num = txt(324, 112, str(i + 1), 34, LIME, code=True, weight=600)
    start = 0.3 if i == 0 else hop_t[i]
    counter.append(during(start, hop_t[i + 1], num) if i + 1 < n else g("fade", start, num))
ex, ey = XY(HOPS[-1])
figs["HopToKey"] = "\n".join([
    g("fade", 0.1, txt(180, 14, "toy curve", 13, MUT)),
    g("fade", 0.2, FRAME + dots(PTS)),
    *trail,
    *moving,
    g("pop", t_add, circle(gx, gy, 7, LIME) + txt(gx - 11, gy + 5, "G", 17, LIME, "end", weight=600)),
    g("fade", 0.3, txt(324, 74, "G's", 14, MUT)),
    *counter,
    g("fade", t_secret, txt(34, 74, "secret", 13, CORAL, weight=600) + rect(10, 84, 48, 38, P, 8, CORAL) + txt(34, 111, "13", 22, LW, code=True, weight=600)),
    g("pop", t_land, circle(ex, ey, 11, "none", LIME, 4) + circle(ex, ey, 6, LIME)),
    g("up", t_land, g("fade", t_land, txt(180, 276, f"public key: dot ({HOPS[-1][0]}, {HOPS[-1][1]})", 16, LIME, weight=600))),
])

# ---------- 7 the shortcut ----------
t_no, t_double, t_13, t_five, t_real = (T(7, "that many hops", 1), T(7, "double a dot", 3.2), T(7, "Thirteen is", 5.4),
                                        T(7, "five steps", 8.4), T(7, "A real key", 10.8))
chips = []
for i, lab in enumerate(["G", "2G", "4G", "8G"]):
    x = 14 + i * 92
    t = t_double + i * 0.45
    chips.append(g("pop", t, box(x, 70, 56, 40, lab, LW, G_, fs=17, code=True)))
    if i:
        chips.append(g("fade", t - 0.2, path(f"M{x - 34} 90 H{x - 5} m-6 -5 l6 5 l-6 5", LIME, 2.5) + txt(x - 20, 62, "×2", 14, LIME, weight=600)))
hop_row = [circle(17 + i * 27.2, 34, 5, MID) for i in range(13)]
figs["Shortcut"] = "\n".join([
    g("fade", 0.8, "".join(hop_row) + txt(180, 17, "one hop at a time: 12 hops to 13G", 13, MUT)),
    g("fade", t_no + 0.8, path("M14 34 H346", CORAL, 2, "3 7")),
    *chips,
    g("fade", t_13, txt(180, 142, "13 = 8 + 4 + 1", 19, LW, code=True, weight=600)),
    g("up", t_13 + 0.7, g("fade", t_13 + 0.7, box(30, 156, 300, 36, "8G + 4G = 12G", P, LW, LIME, 16, True))),
    g("up", t_13 + 1.5, g("fade", t_13 + 1.5, box(30, 198, 300, 36, "12G + G = 13G", P, LW, LIME, 16, True))),
    g("pop", t_five, txt(180, 258, "5 steps, not 12 hops", 17, LIME, weight=600)),
    g("fade", t_real, txt(180, 286, f"real key: {A['doublings']} doublings + {A['additions']} additions", 14, LW, weight=600)),
])

# ---------- 8 backwards ----------
t_only, t_how, t_toy, t_real2, t_steps = (T(8, "landing dot", 1), T(8, "Which secret", 2.6), T(8, "one by one", 5),
                                          T(8, "On the real curve", 6.6), T(8, "two to the power", 9.6))
tries = []
for i in range(1, 14):
    col, r = (i - 1) % 7, (i - 1) // 7
    x, y = 16 + col * 48, 84 + r * 40
    t = t_toy - 0.6 + (i - 1) * max(0.1, (t_real2 - t_toy) / 13)
    hit = i == toy.KEY
    tries.append(g("fade", t_how, box(x, y, 40, 32, str(i), MID, MUT, fs=15, code=True)))
    tries.append(g("pop", t, box(x, y, 40, 32, str(i), LIME if hit else CORAL, G_ if hit else INK, fs=15, code=True)))
figs["NoWayBack"] = "\n".join([
    g("up", t_only - 1.4, box(14, 14, 160, 36, f"lands on ({HOPS[-1][0]}, {HOPS[-1][1]})", LIME, G_, fs=14)),
    g("pop", t_how, box(186, 14, 160, 36, "secret = ?", P, LW, CORAL, 16)),
    g("fade", t_how, txt(180, 72, "toy: try each secret, one by one", 13, MUT)),
    *tries,
    g("fade", t_real2, txt(14, 188, "real curve", 14, LW, "start", weight=600)),
    g("fade", t_real2 + 0.3, rect(14, 198, 14, 24, LIME, 3) + txt(36, 215, "forwards: a few hundred steps", 13, LIME, "start", weight=600)),
    g("grow", t_steps - 0.3, rect(14, 232, 352, 24, CORAL, 3)),
    g("fade", t_steps + 0.3, txt(22, 249, "backwards: about 2¹²⁸ steps", 14, INK, "start", weight=600)),
    cap("Best known general attacks.", t_steps + 0.9, y=282, fs=13, color=MUT),
])

# ---------- 9 the last twenty bytes ----------
t_run, t_out, t_first, t_last = T(9, "runs the public key", 0.8), T(9, "Out come", 3.6), T(9, "first twelve", 5.4), T(9, "last twenty", 7.4)
h = bytes.fromhex(A["hash"])


def bcell(i, fill, ink):
    x, y = 14 + (i % 16) * 20.75, 140 + (i // 16) * 28
    return rect(x, y, 19, 24, fill, 4) + txt(x + 9.5, y + 16.5, f"{h[i]:02x}", 12, ink, code=True)


figs["LastTwenty"] = "\n".join([
    g("fade", 0.3, rect(8, 8, 344, 50, LW, 10) + txt(180, 27, "public key, 64 bytes", 13, G_, weight=600)
      + txt(180, 48, short(A["pub"], 14, 14), 13, G_, code=True)),
    g("fade", t_run, down(180, 62, 76) + rect(90, 80, 180, 38, P, 19, LIME, 3)),
    g("shake", t_run + 0.6, g("fade", t_run, txt(180, 104, "Keccak-256", 16, LIME, weight=600))),
    g("fade", t_out - 0.2, down(180, 122, 136)),
    *[g("pop", t_out + 0.04 * i, bcell(i, LW, G_)) for i in range(32)],
    *[g("fade", t_first + 0.05 * i, bcell(i, CORAL, INK)) for i in range(12)],
    *[g("fade", t_last + 0.03 * i, bcell(12 + i, LIME, G_)) for i in range(20)],
    during(t_first + 0.4, t_last, txt(180, 214, "drop these 12", 15, CORAL, weight=600)),
    g("fade", t_last + 0.4, txt(180, 214, "keep the last 20 bytes", 15, LIME, weight=600)),
    g("up", t_last + 1.1, g("fade", t_last + 1.1, rect(8, 230, 344, 56, LIME, 10) + txt(180, 250, "Alice's address", 13, G_, weight=600)
                                + txt(180, 274, A["address"], 13, G_, code=True, weight=600))),
])

# ---------- 10 the walk ----------
t_one, t_lands, t_hash, t_cut, t_known = (T(10, "number one", 1.2), T(10, "You take G", 2.6), T(10, "Hash it", 5.4),
                                          T(10, "cut off the front", 6.8), T(10, "Everyone knows", 8.6))


def stage(y, t, label, value, extra="", fill=P, ink=LW, lab=MUT):
    return g("up", t, g("fade", t, rect(8, y, 344, 46, fill, 9) + txt(20, y + 18, label, 13, lab, "start", weight=600)
                        + txt(20, y + 37, value, 13, ink, "start", True) + extra))


hx = ONE_HASH
figs["KeyOneWalk"] = "\n".join([
    stage(6, T(10, "A simple", 0.8), "private key", "0000…0001"),
    stage(58, t_lands, "public key: 1 × G, so G itself", short(ONE_PUB.hex(), 14, 14)),
    stage(110, t_hash, "Keccak-256 of the public key", ""),
    g("fade", t_hash + 0.3, txt(20, 147, hx[:14] + "…", 13, MUT, "start", True) + txt(150, 147, hx[24:40] + "…", 13, LW, "start", True)),
    g("fade", t_cut, rect(16, 134, 124, 18, CORAL, 3) + txt(20, 147, hx[:14] + "…", 13, INK, "start", True)),
    g("fade", t_cut + 0.5, rect(146, 134, 148, 18, LIME, 3) + txt(150, 147, hx[24:40] + "…", 13, G_, "start", True, 600)),
    stage(170, t_cut + 1.0, "address", ONE_ADDR, fill=LIME, ink=G_, lab=G_),
    g("fade", t_known, g("shake", t_known, rect(8, 228, 344, 56, P, 10, CORAL, 3) + txt(180, 251, "Everyone knows key one.", 15, CORAL, weight=600)
                         + txt(180, 273, "Nothing sent here is safe.", 14, LW, weight=600))),
])

# ---------- 11 bitcoin ----------
t_same, t_pack, t_sha, t_second, t_letters, t_tap = (T(11, "same public key", 1), T(11, "thirty", 2.6), T(11, "with SHA-256", 4.4),
                                                      T(11, "second hash", 5.8), T(11, "Letters and a checksum", 8), T(11, "Newer taproot", 10.6))
figs["BitcoinTwice"] = "\n".join([
    g("up", T(11, "Bitcoin starts", 0.8), rect(8, 6, 344, 46, LW, 9) + txt(180, 24, "key one's public key", 13, G_, weight=600)
      + g("fade", t_pack, txt(180, 43, ONE_C[:2] + " " + short(ONE_C[2:], 12, 12) + "  33 bytes", 13, G_, code=True))),
    g("fade", t_sha - 0.2, down(90, 56, 70)),
    g("pop", t_sha, box(14, 74, 152, 34, "SHA-256", P, LIME, LIME, 15)),
    g("fade", t_second - 0.2, path("M170 91 H188 m-6 -5 l6 5 l-6 5", LW)),
    g("pop", t_second, box(194, 74, 152, 34, "RIPEMD-160", P, LIME, LIME, 15)),
    g("up", t_second + 0.8, g("fade", t_second + 0.8, txt(180, 130, "20 bytes", 13, MUT) + txt(180, 148, ONE_H160, 13, LW, code=True))),
    g("fade", t_letters - 0.2, down(180, 154, 166)),
    g("up", t_letters, g("fade", t_letters, rect(8, 170, 344, 40, LIME, 9) + txt(16, 182, "Base58, older", 12, G_, "start", weight=600)
                                + txt(180, 202, ONE_B58, 13, G_, code=True, weight=600))),
    g("up", t_letters + 0.6, g("fade", t_letters + 0.6, rect(8, 214, 344, 40, LIME, 9) + txt(16, 226, "bech32, newer", 12, G_, "start", weight=600)
                                      + txt(180, 246, ONE_B32, 13, G_, code=True, weight=600))),
    g("fade", t_tap, rect(8, 260, 344, 34, P, 9, MUT, 2, "6 5") + txt(180, 282, "taproot: a key in the address, no hash", 13, LW, weight=600)),
])

# ---------- 12 why hash ----------
t_short, t_hide, t_spend, t_sig, t_until = (T(12, "shorter", 1), T(12, "hides your public", 3.4), T(12, "first spend", 5.2),
                                            T(12, "with your signature", 6.8), T(12, "Until then", 8.6))
figs["WhyHash"] = "\n".join([
    g("fade", 0.3, txt(14, 24, "public key", 13, MUT, "start") + txt(346, 24, "64 bytes", 13, MUT, "end")),
    g("grow", 0.4, rect(14, 30, 332, 22, LW, 5)),
    g("fade", t_short - 0.3, txt(14, 74, "address", 13, MUT, "start")),
    g("grow", t_short, rect(14, 80, 332 * 20 / 64, 22, LIME, 5)),
    g("fade", t_short + 0.6, txt(14 + 332 * 20 / 64 + 10, 96, "20 bytes, easier to copy", 14, LIME, "start", weight=600)),
    g("fade", t_hide - 0.5, rect(8, 120, 344, 92, P, 12, MID) + txt(180, 170, "address (a hash)", 14, LIME, weight=600)),
    during(t_hide - 0.5, t_spend, txt(180, 144, "on the chain before you spend", 13, MUT)),
    g("fade", t_spend + 0.3, txt(180, 144, "on the chain after you spend", 13, MUT)),
    during(t_hide, t_spend, box(40, 180, 280, 26, "public key: hidden", MID, LW, fs=13)),
    g("fade", t_spend, txt(180, 197, "public key " + short(A["pub"], 8, 8), 13, LW, code=True)),
    g("pop", t_sig, box(100, 220, 160, 30, "your signature", LW, G_, fs=14)),
    g("fade", t_until, txt(180, 276, "Until you spend, no key to attack.", 15, LIME, weight=600)),
])

# ---------- 13 capital letters ----------
t_mix, t_pattern, t_hashing, t_eight = T(13, "can mix", 1), T(13, "not random", 3.4), T(13, "hashing the address", 4.6), T(13, "matching hash digit", 6.8)
nib = checksum.nibbles(ONE_ADDR)
body = ONE_ADDR[2:]
CW = 16.8


def pos(i):
    return 12 + (i % 20) * CW + CW / 2, 66 if i < 20 else 156


cells, k = [g("fade", 0.3, txt(180, 24, "key one's address, after 0x", 14, MUT))], 0
for i, c in enumerate(body):
    x, y = pos(i)
    cells.append(g("fade", t_hashing + 0.03 * i, txt(x, y + 30, nib[i], 14, MUT, code=True)))
    if c.isalpha():
        t = t_eight + 0.14 * k
        k += 1
        up = c.isupper()
        cells.append(during(0.3, t, txt(x, y, c.lower(), 19, LW, code=True, weight=600)))
        cells.append(g("fade", t, (rect(x - 8, y - 19, 16, 25, LIME, 4) if up else "") + txt(x, y, c, 19, G_ if up else LW, code=True, weight=600)))
        if up:
            cells.append(g("fade", t, txt(x, y + 30, nib[i], 14, LIME, code=True, weight=600)))
    else:
        cells.append(g("fade", 0.3, txt(x, y, c, 19, LW, code=True, weight=600)))
figs["CapitalCheck"] = "\n".join(cells + [
    g("fade", t_hashing, txt(180, 122, "small grey row: Keccak of the lowercase text", 13, MUT)),
    g("up", t_eight, g("fade", t_eight, rect(30, 212, 300, 38, P, 10, LIME) + txt(180, 236, "digit 8 to f: make it a capital", 15, LIME, weight=600))),
    cap("The capitals are the checksum.", t_eight + 0.14 * k + 0.4),
])

# ---------- 14 one typo ----------
t_mis, t_hash2, t_check, t_rej, t_rare, t_small = (T(14, "Mistype", 0.6), T(14, "The hash changes", 2.2), T(14, "expected capitals", 3.8),
                                                    T(14, "rejects", 6), T(14, "slips through", 8), T(14, "all small letters", 10.4))
typed, want, wrong = checksum.typo()
CH = 7.8


def line(y, s, hot=(), color=LW, hotfill=CORAL, hotink=INK):
    out = []
    for i, c in enumerate(s):
        x = 16 + i * CH + CH / 2
        j = i - 2
        if j in hot:
            out.append(rect(x - 4, y - 13, 8.4, 18, hotfill, 2) + txt(x, y, c, 13, hotink, code=True, weight=600))
        else:
            out.append(txt(x, y, c, 13, color, code=True))
    return "".join(out)


figs["OneTypo"] = "\n".join([
    g("fade", 0.3, txt(16, 22, "the real address", 13, MUT, "start") + line(42, ONE_ADDR)),
    g("fade", t_mis, txt(16, 70, "you typed one character wrong", 13, CORAL, "start", weight=600)),
    g("shake", t_mis + 0.1, g("fade", t_mis, line(90, typed, hot=(checksum.AT,)))),
    g("fade", t_hash2, txt(16, 122, "capitals the new hash expects", 13, MUT, "start")),
    g("up", t_check, g("fade", t_check, line(142, want, hot=tuple(wrong), color=LW))),
    g("fade", t_check + 0.6, txt(180, 168, f"{len(wrong)} other letters no longer match", 14, CORAL, weight=600)),
    g("pop", t_rej, box(90, 180, 180, 34, "✗ wallet rejects", CORAL, INK, fs=16)),
    g("fade", t_rare, txt(180, 240, "a random typo passes about 1 in 4,000", 14, LW, weight=600)),
    g("fade", t_small, rect(8, 254, 344, 38, P, 9, CORAL) + txt(180, 270, ONE_ADDR.lower(), 12, MUT, code=True)
      + txt(180, 287, "all lowercase: nothing to check", 12, CORAL, weight=600)),
])

# ---------- 15 weak random ----------
t_2013, t_open, t_tool, t_four, t_search = (T(15, "twenty thirteen", 0.8), T(15, "open to theft", 3.6), T(15, "Later", 5),
                                            T(15, "four billion", 7.4), T(15, "small enough", 9.4))
figs["WeakRandom"] = "\n".join([
    g("up", t_2013, rect(8, 10, 344, 60, P, 10) + txt(20, 34, "2013: Android wallets", 15, LW, "start", weight=600)
      + txt(20, 58, "flawed random numbers", 13, MUT, "start")),
    g("pop", t_open, box(236, 22, 104, 36, "keys at risk", CORAL, INK, fs=13)),
    g("up", t_tool, g("fade", t_tool, rect(8, 82, 344, 190, P, 10) + txt(20, 106, "a vanity address tool", 15, LW, "start", weight=600)
                      + txt(20, 126, "keys meant to be 256-bit", 13, MUT, "start"))),
    g("fade", t_tool + 0.5, rect(24, 138, 190, 124, MID, 8) + txt(119, 192, "all keys", 14, LW, weight=600)
      + txt(119, 214, "a 78 digit number", 13, MUT)),
    g("pop", t_four, rect(246, 186, 82, 40, CORAL, 6) + txt(287, 204, "2³² seeds", 13, INK, weight=600) + txt(287, 220, "≈ 4 billion", 12, INK)),
    g("fade", t_four + 0.3, path("M214 200 H240", CORAL, 2, "4 4") + txt(287, 176, "really used", 13, CORAL, weight=600)),
    g("fade", t_search, circle(287, 244, 11, "none", LW, 3) + path("M295 252 L306 263", LW, 4)),
    g("pop", t_search + 0.7, txt(180, 292, "Search them all, find the key.", 15, CORAL, weight=600)),
])

# ---------- 16 lose it ----------
t_reset, t_desk, t_holds, t_lose, t_back = (T(16, "No reset", 0.5), T(16, "help desk", 2), T(16, "Whoever holds", 4),
                                            T(16, "Lose every", 6), T(16, "Back it up", 9))
figs["NoReset"] = "\n".join([
    g("fade", 0.3, rect(108, 12, 144, 82, P, 14, LIME, 3) + txt(180, 38, "Alice's funds", 14, MUT) + txt(180, 72, "5 ether", 22, LW, weight=600)),
    g("pop", t_reset, rect(14, 112, 156, 38, MID, 19) + txt(92, 136, "Reset password", 14, MUT, weight=600)),
    g("fade", t_reset + 0.5, path("M24 118 L160 144 M160 118 L24 144", CORAL, 4)),
    g("pop", t_desk, rect(190, 112, 156, 38, MID, 19) + txt(268, 136, "Help desk", 14, MUT, weight=600)),
    g("fade", t_desk + 0.5, path("M200 118 L336 144 M336 118 L200 144", CORAL, 4)),
    g("up", t_holds, g("fade", t_holds, key_icon(34, 186, CORAL) + txt(92, 182, "anyone with the key", 14, CORAL, "start", weight=600)
                       + txt(92, 202, "can spend the funds", 14, LW, "start"))),
    g("fade", t_lose, key_icon(34, 236, LW) + txt(92, 232, "lose every copy:", 14, LW, "start", weight=600)),
    g("fade", t_lose + 0.8, txt(92, 252, "the funds stay stuck", 14, CORAL, "start", weight=600)
      + path("M22 220 L76 252 M76 220 L22 252", CORAL, 4)),
    cap("Back it up. Never share it.", t_back),
])

os.makedirs(OUT, exist_ok=True)
for name, inner in figs.items():
    assert "{" not in inner and "}" not in inner, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(inner + "\n")
print(len(figs), "figures")
