"""Generate the bc-bls short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-bls/figures.py src/components/shorts/figures/bc-bls
Every number and hex string comes from sims/*.out, which scripts/lang/check.py compares with real
runs. Animation timings come from the narration's word timings in
public/shorts/bc-bls/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-bls"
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


# ---------- checked numbers ----------
def out(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def find(name, pattern):
    m = re.search(pattern, out(name), re.M)
    assert m, (name, pattern)
    return m.groups()


KEYS = {n: (k, s) for n, k, s in re.findall(r"^key (V\d) (\w{8}) sig (\w{8})$", out("bls_real"), re.M)}
assert len(KEYS) == 4
AGG_SIG, AGG_KEY, SIG_B, KEY_B = find("bls_real", r"^walk aggsig (\w+) aggkey (\w+) bytes (\d+) (\d+) pass$")
SET_SIG = find("bls_real", r"^set V1\+V2\+V4 aggsig (\w+) right=pass with-V3=fail other-message=fail$")[0]
find("bls_real", r"^different-messages aggregate_verify=pass fast=fail$")
find("bls_real", r"^proof own-key=pass other-key=fail$")
TOY = {n: (s, k, g_) for n, s, k, g_ in re.findall(r"^signer (V\d) secret (\d+) key (\d+) sig (\d+)$", out("toy"), re.M)}
assert len(TOY) == 3
T_SEC, T_KEY, T_SIG = find("toy", r"^sum secret (\d+) key (\d+) sig (\d+)$")
BAL_L, BAL_R = find("toy", r"^scale left (\d+) right (\d+)$")
assert BAL_L == BAL_R
BOB, OWN, ROGUE, BOTH, FORGED = find("toy", r"^rogue bob (\d+) own (\d+) announced (\d+) sum (\d+) forged (\d+)$")
R_L, R_R = find("toy", r"^rogue-scale left (\d+) right (\d+)$")
assert R_L == R_R and BOTH == OWN
find("toy", r"^proof bob=pass rogue-with-own-secret=fail$")
MOD, FIX, MSGP = find("toy", r"^toy modulus (\d+) fixed (\d+) message (\d+)$")
EXAMPLE_V = find("scale", r"^example-validators (\d+)$")[0]
BLS_MS, ECDSA_MS = find("scale", r"^verify-ms bls ([\d.]+) ecdsa ([\d.]+)$")
AGGR = find("scale", r"^aggregators-per-committee (\d+)$")[0]
P_SAME, DISTINCT, P_DIFF = find("scale", r"^agg-pairings same-message (\d+) distinct-messages (\d+) pairings (\d+)$")
assert int(P_SAME) == 2 and int(DISTINCT) == 3
VOTES, PER_S, SECS, SLOT = find("scale", r"^votes (\d+) per-second (\d+) one-by-one-seconds (\d+) slot (\d+)$")
RATIO = find("scale", r"^ratio-vs-ecdsa (\d+)$")[0]
SEP_B, BITS_B, MERGED_B = find("scale", r"^bytes separate (\d+) bits (\d+) merged (\d+)$")


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, *inner):
    return g("fade", d, "".join(inner))


def pop(d, *inner):
    return g("pop", d, "".join(inner))


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def line(x1, y1, x2, y2, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, d, color=LW, w=2.5):
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    a = (x2 - 8 * ux + 5 * uy, y2 - 8 * uy - 5 * ux)
    b = (x2 - 8 * ux - 5 * uy, y2 - 8 * uy + 5 * ux)
    head = f'<path d="M{a[0]:.1f} {a[1]:.1f} L{x2:g} {y2:g} L{b[0]:.1f} {b[1]:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", d, color, w) + g("fade", d + 0.45, head)


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def squiggle(x, y, color=G, w=2.2):
    """A small handwritten mark, 34 wide, starting at (x, y)."""
    return (f'<path d="M{x:g} {y:g} c3 -12 8 -12 8 -3 s4 9 8 -1 s5 -9 7 0 s5 6 11 -3" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def key_icon(x, y, color=G):
    """A key, 30 wide, centred on y."""
    return (f'<circle cx="{x + 7:g}" cy="{y:g}" r="6" fill="none" stroke="{color}" stroke-width="3"/>'
            f'<path d="M{x + 13:g} {y:g} H{x + 30:g} M{x + 24:g} {y:g} v7 M{x + 30:g} {y:g} v6" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')


def sigbox(x, y, w, h, top, bottom, fill=LW, ink=G, fs=13):
    """A signature card: a handwritten mark with a label above and hex below."""
    return (rect(x, y, w, h, fill, 8) + txt(x + w / 2, y + 16, top, fs, ink, weight=600) + squiggle(x + w / 2 - 17, y + h / 2 + 6, ink)
            + txt(x + w / 2, y + h - 8, bottom, 12, ink, code=True))


def keybox(x, y, w, h, top, bottom, fill=LW, ink=G, fs=13):
    return (rect(x, y, w, h, fill, 8) + txt(x + w / 2, y + 16, top, fs, ink, weight=600) + key_icon(x + w / 2 - 15, y + h / 2 + 1, ink)
            + txt(x + w / 2, y + h - 8, bottom, 12, ink, code=True))


def box(x, y, w, h, s, fill=P, stroke=LW, ink=LW, fs=14, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def toytag(x=346, y=18):
    return rect(x - 46, y - 13, 46, 19, "none", 6, MUT, 1.5) + txt(x - 23, y + 1, "TOY", 12, MUT, weight=600)


def scale(tilt, left, right, color=LW):
    """A balance. tilt > 0 means the left pan hangs lower. left/right are lists of (text, fill, ink)."""
    out_ = [f'<path d="M180 76 L160 232 H200 Z" fill="{MID}" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>',
            line(62, 76 + tilt, 298, 76 - tilt, color, 6), circle(180, 76, 7, color)]
    for cx, dy, items in ((88, tilt, left), (272, -tilt, right)):
        ytop = 76 + dy * (abs(cx - 180) / 118)
        out_.append(line(cx, ytop, cx - 54, ytop + 78, color, 1.6) + line(cx, ytop, cx + 54, ytop + 78, color, 1.6))
        out_.append(f'<path d="M{cx - 66:g} {ytop + 78:g} h132 q-14 22 -66 22 t-66 -22 Z" fill="{P}" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>')
        for i, (s, fill, ink) in enumerate(items):
            yy = ytop + 52 - 26 * (len(items) - 1 - i)
            out_.append(rect(cx - 47, yy, 94, 23, fill, 6) + txt(cx, yy + 16, s, 13, ink, code=True, weight=600))
    return "".join(out_)


figs = {}

# ---------- 1 cover ----------
crowd, flying = [], []
for r in range(2):
    for c in range(5):
        x, y = 18 + c * 67, 26 + r * 46
        chip = rect(x, y, 57, 34, LW, 7) + squiggle(x + 11, y + 21)
        crowd.append(g("pop", 0.1 + 0.06 * (r * 5 + c), chip))
        flying.append(during(1.0, 1.9, g("move", 1.05, rect(152, 186, 57, 34, LW, 7) + squiggle(163, 207), f";--dx:{x - 152}px;--dy:{y - 186}px")))
figs["Cover"] = "\n".join(crowd + [
    fade(0.9, *[line(46 + c * 67, 112, 180, 152, MID, 2.5) for c in range(5)]),
    *flying,
    pop(1.85, rect(86, 152, 188, 92, LIME, 16) + squiggle(163, 196, G, 3.5) + txt(180, 226, "one signature", 17, G, weight=600)),
    pop(2.2, circle(274, 156, 19, G, LIME, 3) + txt(274, 164, "\u2713", 22, LIME, weight=600)),
    cap("Many votes, one check.", 2.4, fs=17),
])

# ---------- 2 the puzzle ----------
t_slot, t_vals, t_votes, t_work, t_how = (T(2, "a slot lasts", 1.5), T(2, "five hundred", 3.5), T(2, "fifteen thousand", 5.5),
                                          T(2, "forty seconds", 8.5), T(2, "How can", 11))
dots = "".join(g("pop", t_votes + 0.012 * (r * 22 + c), circle(26 + c * 14.7, 66 + r * 14, 4, LW)) for r in range(5) for c in range(22))
W = 7.4  # pixels per second
figs["TooMany"] = "\n".join([
    during(0.5, t_slot - 0.5, "".join(g("pop", 0.7 + 0.5 * i, sigbox(30 + i * 108, 70, 84, 62, f"V{i + 1}", "vote")) for i in range(3))
           + txt(180, 160, "each one signs a vote", 14, LW, weight=600)),
    fade(t_vals, txt(14, 28, f"{int(EXAMPLE_V):,} validators (example)", 14, LW, "start", weight=600)),
    fade(t_votes, txt(14, 48, f"one slot: {int(VOTES):,} votes to check", 13, MUT, "start")),
    dots,
    fade(t_slot, txt(14, 158, f"the slot: {SLOT} seconds", 13, LW, "start", weight=600), rect(14, 166, int(SLOT) * W, 24, LIME, 5)),
    fade(t_work - 0.4, txt(14, 216, "one by one, on a laptop", 13, CORAL, "start", weight=600)),
    g("grow", t_work, rect(14, 224, int(SECS) * W, 24, CORAL, 5)),
    fade(t_work + 0.9, txt(14 + int(SECS) * W - 8, 241, f"about {SECS} s", 13, INK, "end", True, 600)),
    fade(t_work + 0.9, line(14 + int(SLOT) * W, 162, 14 + int(SLOT) * W, 196, LW, 2, True) + line(14 + int(SLOT) * W, 220, 14 + int(SLOT) * W, 254, LW, 2, True)),
    cap("Too slow. How can a node keep up?", t_how, color=CORAL),
])

# ---------- 4 signatures add ----------
t_part, t_bls, t_point, t_add, t_one, t_big = (T(4, "Part four", 0.3), T(4, "BLS", 2.5), T(4, "is a point", 4.5), T(4, "you can add", 6),
                                               T(4, "become one", 7.5), T(4, "no bigger", 9.5))
els = [fade(0.3, f'<path d="M20 92 C80 22 140 22 190 60 S290 100 342 40" fill="none" stroke="{MUT}" stroke-width="3" opacity=".55"/>'),
       fade(t_bls, txt(14, 20, "BLS signatures, curve BLS12-381", 13, LW, "start", weight=600))]


def on_curve(t, a, b_, c, d_):
    u = 1 - t
    return tuple(u ** 3 * a[i] + 3 * u * u * t * b_[i] + 3 * u * t * t * c[i] + t ** 3 * d_[i] for i in (0, 1))


CURVE1 = ((20, 92), (80, 22), (140, 22), (190, 60))
CURVE2 = ((190, 60), (240, 98), (290, 100), (342, 40))
for i, (px, py) in enumerate((on_curve(0.25, *CURVE1), on_curve(0.75, *CURVE1), on_curve(0.6, *CURVE2))):
    els.append(pop(t_part + 0.5 + 0.4 * i, circle(px, py, 8, LW)))
xs = [14, 132, 250]
for i, n in enumerate(("V1", "V2", "V3")):
    els.append(pop(t_point + 0.2 * i, sigbox(xs[i], 110, 96, 62, "sig " + n, KEYS[n][1] + "\u2026")))
for i, n in enumerate(("V1", "V2", "V3")):
    els.append(during(t_one - 0.15, t_one + 0.85, g("move", t_one, sigbox(132, 204, 96, 62, "sig " + n, KEYS[n][1] + "\u2026"),
                                                      f";--dx:{xs[i] - 132}px;--dy:{110 - 204}px")))
els += [pop(t_add, txt(121, 149, "+", 24, LIME, weight=600)), pop(t_add + 0.2, txt(239, 149, "+", 24, LIME, weight=600)),
        pop(t_one + 0.8, sigbox(104, 196, 152, 70, "one signature", AGG_SIG + "\u2026", LIME, G, 14)),
        fade(t_big, txt(310, 228, f"{SIG_B} bytes,", 13, LIME, weight=600), txt(310, 246, "same as one", 13, LIME, weight=600)),
        cap("Add points, get one point.", t_one + 1.2, y=290)]
figs["FoldSignatures"] = "\n".join(els)

# ---------- 5 keys add ----------
t_key, t_add, t_one, t_any, t_ask = (T(5, "public key", 0.8), T(5, "Add the keys", 2.5), T(5, "one key that", 5), T(5, "by anyone", 7.5), T(5, "do not need", 9.5))
els = []
ys = [20, 100, 180]
for i, n in enumerate(("V1", "V2", "V3")):
    els.append(pop(t_key + 0.2 * i, keybox(14, ys[i], 108, 66, "key " + n, KEYS[n][0] + "\u2026")))
    els.append(arrow(128, ys[i] + 33, 168, 133, t_add + 0.15 * i, MID))
els += [pop(t_add, circle(190, 133, 20, P, LIME, 3) + txt(190, 142, "+", 26, LIME, weight=600)),
        arrow(214, 133, 232, 133, t_one - 0.3, LIME, 3),
        pop(t_one, keybox(236, 96, 116, 76, "one key", AGG_KEY + "\u2026", LIME, G, 14)),
        fade(t_one + 0.6, txt(294, 192, f"{KEY_B} bytes,", 13, LIME, weight=600), txt(294, 210, "like any key", 13, LIME, weight=600)),
        pop(t_any, box(146, 30, 206, 34, "anyone can add", P, LW, LW, 14)),
        fade(t_ask, txt(190, 244, "signers not needed", 13, MUT)),
        cap("Sum the keys of the signers.", t_ask + 0.5, y=286)]
figs["FoldKeys"] = "\n".join(els)

# ---------- 6 why the sums match ----------
t_toy, t_pk, t_sg, t_addk, t_adds, t_same = (T(6, "toy", 0.5), T(6, "public key is", 2), T(6, "signature is", 4.5), T(6, "Add three keys", 7),
                                             T(6, "add three signatures", 8.5), T(6, "same combined", 11))
CX = [52, 126, 216, 304]
els = [toytag(), fade(t_toy, txt(14, 18, f"numbers wrap around at {MOD}", 13, MUT, "start")),
       fade(t_toy, txt(CX[1], 52, "secret", 13, MUT)),
       fade(t_pk, txt(CX[2], 40, "public key", 13, LW, weight=600), txt(CX[2], 56, f"secret \u00d7 {FIX}", 12, MUT, code=True)),
       fade(t_sg, txt(CX[3], 40, "signature", 13, LW, weight=600), txt(CX[3], 56, f"secret \u00d7 {MSGP}", 12, MUT, code=True))]
for i, n in enumerate(("V1", "V2", "V3")):
    y = 66 + i * 38
    s, k, s_ = TOY[n]
    els.append(fade(t_toy + 0.15 * i, txt(CX[0] - 20, y + 21, n, 14, LW, weight=600), rect(CX[1] - 30, y, 60, 30, P, 8, MID),
                    txt(CX[1], y + 20, s, 14, MUT, code=True, weight=600)))
    els.append(pop(t_pk + 0.2 * i, box(CX[2] - 34, y, 68, 30, k, P, LW, LW, 14, True)))
    els.append(pop(t_sg + 0.2 * i, box(CX[3] - 34, y, 68, 30, s_, LW, LW, G, 14, True)))
els += [fade(t_addk, line(14, 188, 346, 188, MID, 2), txt(CX[0] - 20, 218, "sum", 14, LIME, weight=600)),
        pop(t_addk + 0.3, box(CX[2] - 34, 197, 68, 32, T_KEY, LIME, LIME, G, 15, True)),
        pop(t_adds + 0.3, box(CX[3] - 34, 197, 68, 32, T_SIG, LIME, LIME, G, 15, True)),
        pop(t_same, box(CX[1] - 30, 197, 60, 32, T_SEC, P, LIME, LIME, 15, True)),
        fade(t_same + 0.2, txt(CX[2], 248, f"{T_SEC} \u00d7 {FIX}", 12, LIME, code=True), txt(CX[3], 248, f"{T_SEC} \u00d7 {MSGP}", 12, LIME, code=True)),
        cap("The sums act like one signer.", t_same + 0.7, y=282)]
figs["WhyMatch"] = "\n".join(els)

# ---------- 7 balance scale ----------
t_sec, t_pair, t_left, t_right, t_bal = (T(7, "never sees", 0.8), T(7, "a pairing", 2.5), T(7, "One pan", 6), T(7, "The other", 8.5), T(7, "balance only", 11))
SIGI = (f"sig {T_SIG}", LW, G)
PTG = (f"fixed {FIX}", MID, LW)
KEYI = (f"key {T_KEY}", LW, G)
MSG = (f"message {MSGP}", MID, LW)
figs["BalanceScale"] = "\n".join([
    toytag(),
    fade(t_sec, txt(14, 18, "no secret needed to check", 13, MUT, "start")),
    during(0.3, t_left, scale(0, [], [])),
    during(t_left, t_right, scale(18, [SIGI, PTG], [])),
    during(t_right, t_bal, scale(7, [SIGI, PTG], [KEYI, MSG])),
    fade(t_bal, scale(0, [SIGI, PTG], [KEYI, MSG], LIME)),
    fade(t_pair, txt(180, 52, "pairing: two points in, a value out", 14, LW, weight=600)),
    fade(t_bal + 0.3, txt(88, 222, f"pairing = {BAL_L}", 13, LIME, code=True, weight=600),
         txt(272, 222, f"pairing = {BAL_R}", 13, LIME, code=True, weight=600)),
    cap("Balanced: same secret on both sides.", t_bal + 0.6, y=274),
])

# ---------- 8 walk ----------
t_sign, t_agg, t_node, t_run, t_pass = (T(8, "each sign", 0.8), T(8, "An aggregator", 3.5), T(8, "A node adds", 6), T(8, "one check", 8.5), T(8, "It passes", 10))
xs = [14, 128, 242]
els = []
for i, n in enumerate(("V1", "V2", "V3")):
    x = xs[i]
    els.append(fade(0.3, rect(x, 8, 104, 44, P, 10, LW), txt(x + 52, 26, n, 14, LW, weight=600), txt(x + 52, 44, "block X", 12, MUT, code=True)))
    els.append(during(t_sign + 0.3 * i, t_agg + 0.9, g("pop", t_sign + 0.3 * i, box(x + 14, 62, 76, 26, "sig " + n, LW, LW, G, 13))))
    els.append(during(t_agg - 0.05, t_agg + 0.95, g("move", t_agg + 0.1, box(142, 110, 76, 26, "sig " + n, LW, LW, G, 13), f";--dx:{x + 14 - 142}px;--dy:{62 - 110}px")))
els += [fade(t_agg, txt(14, 128, "aggregator", 13, MUT, "start")),
        pop(t_agg + 0.9, box(116, 108, 236, 32, f"one sig {AGG_SIG}\u2026", LIME, LIME, G, 13, True)),
        fade(t_node, txt(14, 174, "node", 13, MUT, "start"))]
for i, n in enumerate(("V1", "V2", "V3")):
    els.append(during(t_node + 0.2 * i, t_node + 1.5, g("move", t_node + 0.7, box(142, 154, 76, 26, "key " + n, P, LW, LW, 13), f";--dx:{(i - 1) * 84}px;--dy:0px")))
els += [pop(t_node + 1.45, box(116, 152, 236, 32, f"one key {AGG_KEY}\u2026", P, LIME, LW, 13, True)),
        pop(t_run, box(62, 204, 236, 34, "check(key, block X, sig)", MID, LW, LW, 13, True)),
        g("pop", t_pass, rect(62, 204, 236, 34, LIME, 8) + txt(180, 226, "\u2713 valid for V1 + V2 + V3", 15, G, weight=600)),
        cap("Three votes, one check.", t_pass + 0.6, y=274)]
figs["ThreeVotes"] = "\n".join(els)

# ---------- 9 who signed ----------
t_cant, t_bits, t_one, t_two, t_sep = (T(9, "cannot say", 0.8), T(9, "sends bits", 2.8), T(9, "A one means", 5), T(9, "two kilobytes", 8), T(9, "one and a half", 11))
bits = "111011110111"
els = [fade(0.3, sigbox(14, 8, 132, 62, "one signature", AGG_SIG + "\u2026", LIME, G)),
       pop(t_cant, txt(176, 52, "?", 38, CORAL, weight=600)),
       fade(t_cant, txt(200, 46, "who is inside?", 13, CORAL, "start")),
       fade(t_bits, txt(14, 94, f"aggregation bits (toy committee of {len(bits)})", 13, MUT, "start"))]
for i, b in enumerate(bits):
    x = 14 + i * 28
    els.append(pop(t_bits + 0.08 * i, rect(x, 102, 24, 30, P, 5, MID) + txt(x + 12, 123, b, 15, MUT, code=True, weight=600)))
    if b == "1":
        els.append(fade(t_one + 0.06 * i, rect(x, 102, 24, 30, LIME, 5) + txt(x + 12, 123, b, 15, G, code=True, weight=600)))
els += [fade(t_two - 1.2, txt(14, 160, f"{int(VOTES):,} votes, all agreeing", 14, LW, "start", weight=600)),
        fade(t_two, txt(14, 184, "signature + bits", 13, LIME, "start"), rect(14, 192, 5, 18, LIME, 2), txt(28, 206, f"{int(MERGED_B):,} bytes", 13, LIME, "start", True, 600)),
        fade(t_sep, txt(14, 234, "signatures sent separately", 13, CORAL, "start")),
        g("grow", t_sep + 0.2, rect(14, 242, 332, 20, CORAL, 4)),
        fade(t_sep + 0.9, txt(338, 257, f"{int(SEP_B):,} bytes", 13, INK, "end", True, 600)),
        cap("A bit is far smaller than a signature.", t_sep + 1.2, y=286, fs=14)]
figs["WhoSigned"] = "\n".join(els)

# ---------- 10 wrong set ----------
t_real, t_who, t_ok, t_v3, t_y = (T(10, "real test", 0.8), T(10, "signed block", 2.5), T(10, "exactly their", 5), T(10, "Add V3's", 7.5), T(10, "Swap in", 10))
els = [fade(t_real, txt(14, 18, "real BLS12-381 run", 13, MUT, "start"))]
for i, n in enumerate(("V1", "V2", "V3", "V4")):
    x = 14 + i * 85
    signed = n != "V3"
    els.append(fade(0.3, rect(x, 28, 77, 42, P, 8, MID), txt(x + 38, 54, n, 14, MUT, weight=600)))
    if signed:
        els.append(pop(t_who + 0.15 * i, rect(x, 28, 77, 42, LW, 8), txt(x + 38, 46, n, 14, G, weight=600), squiggle(x + 22, 64)))
els.append(pop(t_who + 0.8, box(52, 80, 256, 30, f"one sig {SET_SIG}\u2026  block X", P, LIME, LW, 13, True)))


def trial(y, d, keys, msg, ok):
    col = LIME if ok else CORAL
    body = rect(14, y, 332, 42, P, 10, col) + txt(26, y + 18, keys, 13, LW, "start", True, 600) + txt(26, y + 35, "message: " + msg, 12, MUT, "start", True)
    body += txt(336, y + 27, "\u2713 pass" if ok else "\u2717 fail", 16, col, "end", weight=600)
    return g("fade", d, body if ok else g("shake", d + 0.3, body))


els += [trial(124, t_ok, "keys V1 + V2 + V4", "block X", True),
        trial(174, t_v3, "keys V1 + V2 + V4 + V3", "block X", False),
        trial(224, t_y, "keys V1 + V2 + V4", "block Y", False),
        cap("Exact signers, exact message.", t_y + 1.0, y=288, fs=14)]
figs["WrongSet"] = "\n".join(els)

# ---------- 11 merged along the way ----------
t_grp, t_sixteen, t_addup, t_pass, t_prop = (T(11, "one small group", 1), T(11, "About sixteen", 3.5), T(11, "adds up", 6), T(11, "passes the", 7.5), T(11, "block proposer", 9))
els = []
for c, (x0, name) in enumerate(((14, "committee A"), (190, "committee B"))):
    els.append(fade(0.4, rect(x0, 26, 156, 92, P, 12, MID), txt(x0 + 78, 18, name, 13, MUT)))
    cx = x0 + 78
    for i in range(6):
        px, py = x0 + 24 + (i % 3) * 54, 46 + (i // 3) * 24
        els.append(pop(0.6 + 0.08 * i, circle(px, py, 8, LW)))
        els.append(during(t_grp, t_grp + 1.4, g("pop", t_grp + 0.1 * i, circle(px, py, 12, "none", LIME, 2.5))))
        els.append(during(t_addup - 0.1, t_addup + 0.9, g("move", t_addup, circle(cx, 156, 5, LIME), f";--dx:{px - cx}px;--dy:{py - 156}px")))
    els.append(pop(t_sixteen + 0.2 * c, circle(cx, 156, 19, P, LIME, 3) + txt(cx, 165, "+", 24, LIME, weight=600)))
    els.append(pop(t_addup + 0.9, box(cx + 24, 143, 46, 26, "sig", LW, LW, G, 13)))
    els.append(g("pop", t_pass, rect(cx + 21, 140, 52, 32, "none", 10, LIME, 2.5)))
    slot = 121 + 72 * c
    els.append(during(t_prop + 0.4, t_prop + 1.5, g("move", t_prop + 0.5, box(slot, 225, 46, 26, "sig", LW, LW, G, 13), f";--dx:{cx + 24 - slot}px;--dy:{143 - 225}px")))
els += [fade(t_sixteen, txt(180, 190, f"aggregators: about {AGGR} per committee", 13, LIME, weight=600))]
# the block panel goes under the two results that slide into it
els.insert(0, fade(t_prop, rect(62, 200, 236, 56, "none", 12, LW), txt(180, 217, "next block", 13, MUT)))
els += [pop(t_prop + 1.5, box(116, 224, 56, 26, "A \u2713", LIME, LIME, G, 13)), pop(t_prop + 1.7, box(188, 224, 56, 26, "B \u2713", LIME, LIME, G, 13)),
        cap("Merged in steps, not all at once.", t_prop + 2.1, y=282)]
figs["MergeWay"] = "\n".join(els)

# ---------- 12 different messages ----------
t_same, t_diff, t_each, t_slow, t_wallet = (T(12, "exact same", 1), T(12, "messages differ", 3), T(12, "a pairing for", 6), T(12, "pairings are slow", 8), T(12, "wallet's", 11))
els = [fade(0.4, txt(14, 18, "same message", 14, LIME, "start", weight=600)),
       fade(t_same, "".join(box(14 + i * 52, 28, 46, 26, "X", LW, LW, G, 14, True) for i in range(3))),
       arrow(174, 41, 206, 41, t_same + 0.3, LIME),
       pop(t_same + 0.7, box(214, 28, 62, 26, "e(\u2026)", P, LIME, LIME, 13, True) + box(284, 28, 62, 26, "e(\u2026)", P, LIME, LIME, 13, True)),
       fade(t_same + 0.8, txt(280, 72, f"{P_SAME} pairings", 13, LIME, weight=600)),
       fade(t_diff, txt(14, 98, "different messages", 14, CORAL, "start", weight=600),
            "".join(box(14 + i * 52, 108, 46, 26, m, LW, LW, G, 14, True) for i, m in enumerate("XYZ"))),
       arrow(174, 121, 206, 121, t_diff + 0.4, CORAL)]
for i in range(int(P_DIFF)):
    x, y = 214 + (i % 2) * 70, 96 + (i // 2) * 30
    els.append(pop(t_each + 0.25 * i, box(x, y, 62, 24, "e(\u2026)", P, CORAL, CORAL, 13, True)))
BW = 220
els += [fade(t_each + 1.0, txt(280, 174, f"{DISTINCT} messages: {P_DIFF} pairings", 13, CORAL, weight=600)),
        fade(t_slow, txt(14, 198, "time to verify one signature", 13, MUT, "start")),
        fade(t_slow, txt(14, 222, "BLS", 13, LW, "start", weight=600)),
        g("grow", t_slow + 0.2, rect(66, 210, BW, 16, CORAL, 4)),
        fade(t_slow + 0.9, txt(294, 223, f"{BLS_MS} ms", 12, CORAL, "start", True, 600)),
        fade(t_wallet, txt(14, 248, "ECDSA", 13, LW, "start", weight=600), rect(66, 236, BW / int(RATIO), 16, LIME, 2),
             txt(66 + BW / int(RATIO) + 8, 249, f"{ECDSA_MS} ms", 12, LIME, "start", True, 600)),
        cap("One slow check, shared by many signers.", t_wallet + 0.6, y=284, fs=14)]
figs["SameBytes"] = "\n".join(els)

# ---------- 13 rogue key ----------
t_bob, t_ann, t_cancel, t_left, t_toy = (T(13, "Bob's public", 2), T(13, "announces", 3.5), T(13, "cancels out", 7), T(13, "Only Mallory's", 8.5), T(13, "toy numbers", 10.5))
els = [toytag(),
       fade(t_toy, txt(14, 18, f"numbers wrap around at {MOD}", 13, MUT, "start")),
       fade(0.4, txt(14, 54, "Bob's key", 13, MUT, "start")),
       during(0.4, t_cancel + 0.7, box(14, 62, 96, 38, BOB, LW, LW, G, 18, True)),
       during(t_bob, t_bob + 1.4, rect(10, 58, 104, 46, "none", 11, LIME, 2.5)),
       fade(t_cancel + 0.7, rect(14, 62, 96, 38, "none", 8, MID, 2, True)),
       fade(t_ann, txt(154, 54, "Mallory's announced key", 13, CORAL, "start", weight=600)),
       g("up", t_ann, fade(t_ann, rect(150, 62, 202, 38, CORAL, 8))),
       fade(t_ann + 0.5, box(156, 68, 82, 26, f"own {OWN}", P, CORAL, LW, 13, True)),
       during(t_ann + 0.9, t_cancel + 0.7, box(246, 68, 100, 26, f"\u2212 Bob {BOB}", P, CORAL, CORAL, 13, True)),
       fade(t_ann + 1.3, txt(250, 120, f"looks like: {ROGUE}", 14, CORAL, code=True, weight=600)),
       pop(t_ann + 0.4, txt(130, 90, "+", 26, LIME, weight=600)),
       during(t_cancel - 0.3, t_cancel + 0.9, g("move", t_cancel, box(246, 134, 96, 26, f"+ Bob {BOB}", LW, LW, G, 13, True), ";--dx:-232px;--dy:-66px")),
       during(t_cancel - 0.3, t_cancel + 0.9, g("move", t_cancel, box(246, 164, 100, 26, f"\u2212 Bob {BOB}", P, CORAL, CORAL, 13, True), ";--dx:0px;--dy:-96px")),
       pop(t_cancel + 0.9, txt(180, 162, "the two Bob parts cancel", 14, LIME, weight=600)),
       fade(t_left, txt(180, 200, "sum of the two keys", 13, MUT)),
       pop(t_left + 0.3, box(108, 208, 144, 40, BOTH, CORAL, CORAL, INK, 20, True)),
       fade(t_left + 0.9, txt(180, 266, f"= Mallory's own key {OWN}", 14, LW, weight=600)),
       cap("Bob has vanished from the sum.", t_toy, y=290, color=CORAL, fs=14)]
figs["RogueKey"] = "\n".join(els)

# ---------- 14 signs for Bob ----------
t_alone, t_adds, t_bal, t_looks, t_never = (T(14, "signs a message", 0.8), T(14, "A checker", 3), T(14, "scale balances", 5.5), T(14, "both signed", 7), T(14, "Bob never", 8.5))
FS = (f"sig {FORGED}", CORAL, INK)
PT = (f"fixed {FIX}", MID, LW)
K2 = (f"keys {BOTH}", LW, G)
M2 = (f"message {MSGP}", MID, LW)
figs["ForBob"] = "\n".join([
    toytag(),
    during(0.3, t_alone, scale(0, [], [])),
    during(t_alone, t_adds, scale(16, [FS, PT], [])),
    during(t_adds, t_bal, scale(6, [FS, PT], [K2, M2])),
    fade(t_bal, scale(0, [FS, PT], [K2, M2], CORAL)),
    fade(t_alone, txt(14, 18, "signed by Mallory alone", 13, CORAL, "start", weight=600)),
    fade(t_adds, txt(266, 52, f"{BOB} + {ROGUE} = {BOTH} (mod {MOD})", 13, LW, code=True, weight=600)),
    fade(t_bal + 0.3, txt(88, 222, f"pairing = {R_L}", 13, LW, code=True, weight=600), txt(272, 222, f"pairing = {R_R}", 13, LW, code=True, weight=600)),
    pop(t_looks, box(14, 240, 160, 30, "\u2713 check passes", LIME, LIME, G, 14)),
    g("fade", t_never, g("shake", t_never + 0.3, box(186, 240, 160, 30, "\u2717 Bob never signed", CORAL, CORAL, INK, 14))),
    cap("A rogue key attack.", t_never + 1.0, y=291, color=CORAL, fs=14),
])

# ---------- 15 proof of possession ----------
t_fix, t_sig, t_sec, t_cannot, t_away = (T(15, "proof of possession", 1), T(15, "signs something", 3), T(15, "does not know", 6.5), T(15, "cannot make", 8.5), T(15, "turned away", 10))
els = [fade(0.3, rect(226, 16, 14, 236, MID, 4)),
       fade(0.3, rect(250, 16, 102, 244, P, 12, MID), txt(301, 38, "accepted", 13, MUT), txt(301, 54, "keys", 13, MUT)),
       fade(t_fix, txt(14, 20, "proof = a signature by that key", 13, LIME, "start", weight=600)),
       fade(t_sig, keybox(14, 34, 92, 66, "Bob", BOB)),
       pop(t_sig + 0.5, sigbox(114, 34, 100, 66, "proof", "over " + BOB, LIME, G)),
       move(t_sig + 1.3, t_sig + 1.5, -228, 0, keybox(256, 72, 90, 66, "Bob \u2713", BOB, LIME, G)),
       fade(t_sec - 1.0, keybox(14, 148, 92, 66, "rogue", ROGUE, CORAL, INK)),
       pop(t_sec, box(114, 148, 100, 30, "secret: ?", P, CORAL, CORAL, 14)),
       g("fade", t_cannot, g("shake", t_cannot + 0.2, box(114, 186, 100, 30, "\u2717 no proof", P, CORAL, CORAL, 14))),
       pop(t_away, txt(60, 244, "turned away", 14, CORAL, weight=600)),
       fade(t_away + 0.5, txt(14, 268, "other fix: hash-weighted keys", 12, MUT, "start")),
       cap("No secret, no proof, no entry.", t_away + 0.8, y=294, fs=14)]
figs["ProofGate"] = "\n".join(els)

# ---------- 16 deposit ----------
t_dep, t_proof, t_contract, t_layer, t_fail = (T(16, "deposit carries", 0.8), T(16, "proof of possession", 3), T(16, "deposit contract", 5), T(16, "consensus layer", 7), T(16, "check fails", 8.5))


def parcel(x, y, sig_txt, sig_col, ink):
    return rect(x, y, 108, 66, LW, 8) + txt(x + 54, y + 17, "deposit", 13, G, weight=600) + txt(x + 54, y + 35, "public key", 12, G) + rect(x + 8, y + 42, 92, 18, sig_col, 4) + txt(x + 54, y + 55, sig_txt, 12, ink, weight=600)


figs["DepositCheck"] = "\n".join([
    fade(0.3, box(126, 22, 108, 66, "", P, MID), txt(180, 50, "deposit", 13, LW, weight=600), txt(180, 68, "contract", 13, LW, weight=600)),
    fade(0.3, box(246, 22, 108, 66, "", P, LIME), txt(300, 50, "consensus", 13, LW, weight=600), txt(300, 68, "layer", 13, LW, weight=600)),
    fade(t_dep, parcel(6, 22, "signature", LIME, G)),
    arrow(115, 55, 124, 55, t_dep + 0.5, LW),
    fade(t_proof, txt(60, 106, "proof of", 13, LIME, weight=600), txt(60, 122, "possession", 13, LIME, weight=600)),
    fade(t_contract, txt(180, 106, "does not", 13, CORAL, weight=600), txt(180, 122, "check it", 13, CORAL, weight=600)),
    arrow(236, 55, 244, 55, t_layer - 0.4, LW),
    fade(t_layer, txt(300, 106, "checks it", 13, LIME, weight=600)),
    pop(t_layer + 0.5, box(246, 134, 108, 34, "\u2713 validator", LIME, LIME, G, 14)),
    fade(t_fail - 0.6, parcel(6, 178, "bad signature", CORAL, INK)),
    move(t_fail, t_fail + 0.1, -130, 0, box(246, 194, 108, 34, "\u2717 check fails", P, CORAL, CORAL, 13)),
    g("pop", t_fail + 1.2, txt(300, 254, "no validator", 14, CORAL, weight=600)),
    cap("Checked before the key ever counts.", t_fail + 1.6, y=288, fs=14),
])

# ---------- 17 Bitcoin and BLS ----------
t_sch, t_share, t_rounds, t_ord, t_bls, t_later = (T(17, "Schnorr", 0.6), T(17, "Several signers", 3), T(17, "two rounds", 5.5), T(17, "ordinary signature", 8), T(17, "With BLS", 10), T(17, "later", 11))
who = [(44, 46), (116, 46), (80, 100)]
els = [fade(t_sch, txt(14, 18, "Bitcoin: Schnorr, MuSig2", 14, LW, "start", weight=600))]
pairs = [(0, 1), (1, 2), (2, 0)]
for a, b in pairs:
    els.append(fade(t_rounds, line(*who[a], *who[b], MID, 2)))
for i, (x, y) in enumerate(who):
    els.append(pop(t_share + 0.15 * i, circle(x, y, 15, LW) + txt(x, y + 5, "ABC"[i], 14, G, weight=600)))
for r in range(2):
    d = t_rounds + r * 0.9
    for a, b in pairs:
        (x1, y1), (x2, y2) = who[a], who[b]
        els.append(during(d, d + 0.85, g("move", d + 0.05, circle(x2 - (x2 - x1) * 0.2, y2 - (y2 - y1) * 0.2, 5, LIME), f";--dx:{(x1 - x2) * 0.6:.0f}px;--dy:{(y1 - y2) * 0.6:.0f}px")))
    els.append(during(d, d + 0.85, txt(196, 52, f"round {r + 1}", 14, LIME, weight=600)))
els += [fade(t_rounds + 1.9, txt(196, 52, "2 rounds", 14, LIME, weight=600)),
        arrow(136, 72, 226, 72, t_ord - 0.4, LW),
        pop(t_ord, sigbox(234, 40, 112, 66, "one", "signature")),
        fade(t_bls - 0.3, line(14, 140, 346, 140, MID, 2), txt(14, 168, "BLS", 14, LW, "start", weight=600))]
for i in range(3):
    els.append(fade(t_bls + 0.15 * i, box(14, 180 + i * 30, 70, 24, "sig " + "ABC"[i], LW, LW, G, 13)))
    els.append(arrow(90, 192 + i * 30, 138, 222, t_later + 0.12 * i, LIME, 2))
els += [pop(t_later + 0.5, box(142, 206, 80, 34, "anyone +", P, LIME, LIME, 14)),
        arrow(226, 223, 232, 223, t_later + 0.8, LIME),
        pop(t_later + 1.0, sigbox(234, 190, 112, 66, "one", "signature", LIME)),
        cap("Talk first, or add later.", t_later + 1.4, y=288, fs=14)]
figs["TwoStyles"] = "\n".join(els)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    for m in re.findall(r'font-size="([\d.]+)"', body):
        assert float(m) >= 12, (name, m)
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
