"""Generate the cr-mpc-signing short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/cr-mpc-signing/figures.py src/components/shorts/figures/cr-mpc-signing
Every toy number comes from sims/_toy.py (the same functions sims/*.py assert on), and the signature bytes
from sims/frost_kat.out. Animation timings come from the narration's word timings in
public/shorts/cr-mpc-signing/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "cr-mpc-signing"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import _toy as T  # noqa: E402
import encoding as E  # noqa: E402  (its checks print once on import)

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


# ---------- checked values (from sims) ----------
LINES, PUBLIC, PIECES, SHARES, KEY = T.keygen()
X = sum(a for a, _ in LINES.values()) % T.N
SIG = T.sign(SHARES, KEY, (1, 3))
ZERO, NEW = T.refresh(SHARES)
MIXED = T.combine({1: SHARES[1], 3: NEW[3]})
assert KEY == T.mul(X) and T.verify(SIG, KEY) and MIXED != X and T.combine({1: SHARES[1], 3: SHARES[3]}) == X
BUMP = {j: sum(ZERO[i, j] for i in T.SERVERS) % T.N for j in T.SERVERS}
assert all((SHARES[j] + BUMP[j]) % T.N == NEW[j] for j in T.SERVERS)

# the last mover (sims/lastmover.py)
Z = T.Z
CRAFTED = T.add(T.mul(Z), T.mul(T.N - 1, T.add(PUBLIC[1][0], PUBLIC[2][0])))
ROGUE = T.total([PUBLIC[1][0], PUBLIC[2][0], CRAFTED])
assert ROGUE == T.mul(Z)

KAT = open(os.path.join(HERE, "sims", "frost_kat.out")).read()
M = re.search(r"-> ([0-9a-f]{8}) ([0-9a-f]{8})", KAT)
SIGHEX = M.group(1)


def pt(p):
    return f"({p[0]},{p[1]})"


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def swap(t, old, new):
    """old is visible until t, then new."""
    return g("out", t, old) + g("fade", t + 0.3, new)


def move(t_move, dx, dy, inner):
    """inner is drawn at its final place and arrives from (dx, dy) away; hidden before it sets off."""
    return g("fade", t_move, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False, dash=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow_down(x, y1, y2, d, color=LIME, w=2.5):
    return drawn(f"M{x:g} {y1:g} V{y2:g} m-6 -7 l6 7 l6 -7", d, color, w)


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def toy(x, y, s="toy numbers"):
    return txt(x, y, s, 12, MUT)


def cross(x, y, r=9, color=CORAL, w=3.5):
    return line(f"M{x - r} {y - r} l{2 * r} {2 * r} M{x + r} {y - r} l{-2 * r} {2 * r}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 9} {y} l6 7 l12 -14", color, w)


# three servers always sit in the same three columns
SX = {1: 12, 2: 128, 3: 244}
SW = 104


def mid(i):
    return SX[i] + SW / 2


def server(i, y, h, name=None, on=True, bad=False):
    stroke = CORAL if bad else (LIME if on else MID)
    ink = LW if on or bad else MUT
    return rect(SX[i], y, SW, h, P, 10, stroke) + txt(mid(i), y + 19, name or f"S{i}", 15, ink, weight=600)


figs = {}

# ---------- cover: three shares, one public key, no whole key ----------
figs["Cover"] = "\n".join(
    [pill(105, 14, 150, 34, "whole key: nowhere", P, CORAL, CORAL, 13, dash=True)]
    + [server(i, 78, 82) + pill(SX[i] + 14, 108, SW - 28, 38, "share", LIME, LIME, G, 15) for i in T.SERVERS]
    + [drawn(f"M{mid(i):g} 164 C{mid(i):g} 196 180 188 180 212", 0.4, LIME) for i in T.SERVERS]
    + [pill(70, 214, 220, 42, "one public key", LW, LW, G, 17),
       txt(180, 284, "one signature when they work together", 13, LIME, weight=600)])

# ---------- card 2: a dealer sees the whole key ----------
t_three, t_any = At(2, "three shares", 0.8), At(2, "Any two", 1.6)
t_who, t_one = At(2, "who cut", 4.0), At(2, "one machine", 5.0)
t_split, t_mal = At(2, "splits it", 6.5), At(2, "Mallory", 8.5)
t_no = At(2, "changes nothing", 10.0)
figs["WhoCut"] = "\n".join([
    g("up", t_who, rect(104, 18, 152, 78, P, 10, MID) + txt(180, 38, "dealer: one machine", 13, LW, weight=600)),
    g("pop", t_one, pill(130, 50, 100, 34, f"key {X}", CORAL, CORAL, INK, 16, code=True)),
    "".join(g("up", t_three + 0.15 * (i - 1), server(i, 166, 72)) for i in T.SERVERS),
    "".join(move(t_split + 0.2 * (i - 1), 180 - mid(i), -143,
                 pill(SX[i] + 10, 193, SW - 20, 32, f"share {SHARES[i]}", LIME, LIME, G, 13, code=True)) for i in T.SERVERS),
    g("fade", t_any, txt(180, 260, "any two can sign", 13, MUT)),
    move(t_mal, 72, 0, pill(8, 50, 84, 34, "Mallory", CORAL, CORAL, INK, 13)),
    drawn("M126 67 H98 m7 -6 l-7 6 l7 6", t_mal + 0.5, CORAL, 3),
    g("pop", t_mal + 0.9, pill(8, 100, 84, 30, f"key {X}", P, CORAL, CORAL, 13, code=True)),
    cap("Splitting it later changes nothing.", t_no, 288, CORAL, 14),
    toy(310, 30),
])

# ---------- card 4: two secret parts, a total nobody knows ----------
t_a, t_b = At(4, "Alice picks", 0.4), At(4, "Bob picks", 1.8)
t_add, t_own = At(4, "added together", 3.6), At(4, "Alice knows", 5.0)
t_nobody, t_mal4 = At(4, "nobody knows", 7.0), At(4, "Mallory", 8.2)
t_mpc = At(4, "multiparty", 11.0)


def person(x, name, part, fill=LIME):
    return rect(x, 24, 120, 82, P, 10, fill) + txt(x + 60, 46, name, 15, LW, weight=600) + \
        pill(x + 24, 60, 72, 34, part, fill, fill, G, 17, code=True)


figs["HiddenSum"] = "\n".join([
    g("up", t_a, person(20, "Alice", "a")),
    g("up", t_b, person(220, "Bob", "b")),
    drawn("M80 112 C80 150 140 132 150 156", t_add, LIME),
    drawn("M280 112 C280 150 220 132 210 156", t_add, LIME),
    g("pop", t_add + 0.3, pill(110, 160, 140, 42, "key = a + b", P, LW, LW, 16, code=True, dash=True)),
    g("fade", t_own, txt(80, 124, "knows a", 13, LIME, weight=600) + txt(280, 124, "knows b", 13, LIME, weight=600)),
    g("pop", t_nobody, txt(180, 222, "written down nowhere", 13, MUT)),
    move(t_mal4, -80, 0, pill(10, 232, 92, 30, "Mallory", CORAL, CORAL, INK, 13)),
    g("fade", t_mal4 + 0.6, txt(236, 252, "one part alone: no key", 14, CORAL, weight=600)),
    cap("Multiparty computation: MPC", t_mpc, 290),
])

# ---------- card 5: three public parts, one public key ----------
t_srv = At(5, "S one", 1.4)
t_pick, t_pub = At(5, "picks its own", 3.0), At(5, "publishes", 5.0)
t_sum, t_never = At(5, "Add the three", 7.0), At(5, "No server", 11.0)
t_dkg = At(5, "distributed key", 13.0)
parts = []
for i in T.SERVERS:
    a = LINES[i][0]
    parts.append(g("up", t_srv + 0.2 * (i - 1), server(i, 14, 76)))
    parts.append(g("pop", t_pick + 0.2 * (i - 1), pill(SX[i] + 8, 42, SW - 16, 36, f"secret {a}", MID, MID, LW, 14, code=True)))
    parts.append(move(t_pub + 0.2 * (i - 1), 0, -58, pill(SX[i] + 8, 106, SW - 16, 32, pt(PUBLIC[i][0]), LIME, LIME, G, 14, code=True)))
    parts.append(drawn(f"M{mid(i):g} 142 C{mid(i):g} 170 180 158 180 176", t_sum, LIME))
parts += [
    g("pop", t_sum + 0.6, pill(80, 180, 200, 40, f"public key {pt(KEY)}", LW, LW, G, 16, code=True)),
    g("fade", t_never, txt(180, 250, " + ".join(str(LINES[i][0]) for i in T.SERVERS) + f" = {X}", 17, MUT, code=True)),
    g("pop", t_never + 0.6, cross(180, 244, 15)),
    g("fade", t_never + 0.6, txt(304, 249, "never done", 13, CORAL, weight=600)),
    cap("Toy curve. Distributed key generation.", t_dkg, 288, LIME, 14),
]
figs["PublicParts"] = "\n".join(parts)

# ---------- card 6: each server adds up the pieces it gets ----------
t_two = At(6, "Any two servers", 0.3)
t_hide, t_send = At(6, "hides its secret", 2.0), At(6, "sends each server", 4.6)
t_addup, t_share = At(6, "adds up", 7.4), At(6, "its share", 9.0)
t_any6 = At(6, "Any two shares", 10.4)
CX = {1: 138, 2: 210, 3: 282}
grid = [g("fade", t_two, txt(66, 36, "line it drew", 13, MUT) + "".join(txt(CX[j] + 29, 36, f"to S{j}", 13, LW, weight=600) for j in T.SERVERS))]
for i in T.SERVERS:
    y = 48 + (i - 1) * 42
    a, b = LINES[i]
    grid.append(g("up", t_hide + 0.25 * (i - 1), rect(8, y, 116, 32, P, 8, MID) +
                  txt(20, y + 21, f"S{i}", 14, LW, anchor="start", weight=600) + txt(86, y + 21, f"{a}+{b}x", 14, LIME, code=True)))
    for j in T.SERVERS:
        grid.append(g("pop", t_send + 0.22 * (i - 1) + 0.12 * (j - 1),
                      pill(CX[j], y, 58, 32, str(PIECES[i, j]), P, LW, LW, 15, code=True)))
for j in T.SERVERS:
    grid.append(arrow_down(CX[j] + 29, 174, 192, t_addup + 0.3 * (j - 1)))
    grid.append(g("pop", t_share + 0.25 * (j - 1), pill(CX[j], 198, 58, 34, str(SHARES[j]), LIME, LIME, G, 17, code=True)))
grid += [
    g("fade", t_share, txt(66, 220, "its share", 14, LIME, weight=600)),
    g("fade", t_addup, txt(180, 258, "toy numbers wrap around at 31", 13, MUT)),
    cap("Any two shares act for the key.", t_any6, 288),
]
figs["ShareGrid"] = "\n".join(grid)

# ---------- card 7: a piece is checked against the sender's public points ----------
t_bad7 = At(7, "bad piece", 1.0)
t_publish, t_recv = At(7, "publishes two", 3.0), At(7, "checks its piece", 6.0)
t_changed, t_vss = At(7, "changed number", 8.0), At(7, "verifiable", 10.0)
a1, b1 = PUBLIC[1]
good = PIECES[1, 2]
assert T.piece_ok(good, 2, PUBLIC[1]) and not T.piece_ok(good + 1, 2, PUBLIC[1])
expect = T.add(a1, T.mul(2, b1))
assert T.mul(good) == expect
figs["PieceCheck"] = "\n".join([
    rect(12, 16, 104, 92, P, 10, LIME) + txt(64, 36, "S1", 15, LW, weight=600),
    rect(244, 16, 104, 92, P, 10, LIME) + txt(296, 36, "S2", 15, LW, weight=600),
    g("out", t_recv - 0.3, g("fade", t_bad7, txt(180, 50, "bad piece?", 14, CORAL, weight=600) + drawn("M128 62 H232 m-8 -7 l8 7 l-8 7", t_bad7 + 0.2, CORAL))),
    g("pop", t_publish, pill(20, 46, 88, 24, "A " + pt(a1), MID, MID, LW, 12, code=True)),
    g("pop", t_publish + 0.3, pill(20, 76, 88, 24, "B " + pt(b1), MID, MID, LW, 12, code=True)),
    g("out", t_changed - 0.3, move(t_recv, -232, 0, pill(268, 56, 56, 34, str(good), LIME, LIME, G, 17, code=True))),
    move(t_changed, -232, 0, pill(268, 56, 56, 34, str(good + 1), CORAL, CORAL, INK, 17, code=True)),
    g("fade", t_recv + 0.5, rect(16, 134, 328, 110, P, 10, MID) + txt(180, 156, "S2 checks: piece·G = A + 2·B", 14, LW, code=True)),
    g("fade", t_recv + 1.0, txt(128, 190, f"{good}·G = {pt(T.mul(good))}", 14, LIME, code=True) + tick(268, 186)),
    g("fade", t_changed + 0.9, txt(128, 224, f"{good + 1}·G = {pt(T.mul(good + 1))}", 14, CORAL, code=True) + cross(268, 219, 8)),
    cap("Verifiable secret sharing", t_vss, 280),
    toy(180, 24),
])

# ---------- card 8: a last mover takes the key, so commit first ----------
t_wait, t_cancel = At(8, "waits to see", 0.6), At(8, "announces", 3.0)
t_only, t_rogue = At(8, "only S three", 6.0), At(8, "rogue key", 8.6)
t_commit, t_reveal = At(8, "commits", 10.4), At(8, "then reveals", 11.6)
t_prove = At(8, "proves", 13.0)


def pubrow(i, s, fill=LIME, ink=G):
    return pill(SX[i] + 8, 56, SW - 16, 32, s, fill, fill, ink, 14, code=True)


figs["LastMover"] = "\n".join(
    [server(i, 14, 80, bad=(i == 3)) for i in T.SERVERS] + [
        toy(180, 110),
        g("pop", t_wait, pubrow(1, pt(PUBLIC[1][0]))),
        g("pop", t_wait + 0.3, pubrow(2, pt(PUBLIC[2][0]))),
        g("out", t_cancel - 0.3, g("fade", t_wait + 0.6, txt(mid(3), 78, "waits", 14, CORAL, weight=600))),
        g("out", t_commit, g("pop", t_cancel, pubrow(3, pt(CRAFTED), CORAL, INK))),
        g("out", t_commit, g("pop", t_cancel + 1.0, pill(58, 122, 244, 38, f"sum {pt(ROGUE)} = {Z}·G", CORAL, CORAL, INK, 16, code=True))),
        g("out", t_commit, g("fade", t_only, txt(180, 188, f"only S3 knows {Z}: it owns the key", 14, CORAL, weight=600))),
        g("out", t_commit, g("fade", t_rogue, txt(180, 214, "a rogue key", 14, MUT))),
        g("fade", t_commit + 0.3, txt(180, 130, "1. commit: a sealed fingerprint", 14, LW, weight=600)
          + "".join(pill(SX[i] + 8, 142, SW - 16, 28, "sealed", MID, LW, LW, 13) for i in T.SERVERS)),
        g("fade", t_reveal, txt(180, 196, "2. reveal: it must match the seal", 14, LW, weight=600)),
        g("pop", t_reveal + 0.3, pubrow(3, pt(PUBLIC[3][0]))),
        g("fade", t_reveal + 0.5, "".join(tick(mid(i), 216) for i in T.SERVERS)),
        g("fade", t_prove, txt(180, 252, "3. prove you know your secret", 14, LW, weight=600)),
        cap("Nobody gets to choose last.", t_prove + 0.8, 286),
    ])

# ---------- card 9: round one, nonce points and one challenge ----------
t_st = At(9, "System Design", 0.3)
t_will, t_off = At(9, "will sign", 4.0), At(9, "switched off", 5.6)
t_draw, t_send9 = At(9, "draws a fresh", 7.0), At(9, "sends only", 8.6)
t_join, t_chal = At(9, "add into one", 10.0), At(9, "one challenge", 12.0)
t_real = At(9, "Full FROST", 14.0)
def signer_box(i, y=14, h=80):
    return server(i, y, h) + txt(mid(i), y + 42, f"share {SHARES[i]}", 14, LIME, code=True)


figs["NonceRound"] = "\n".join([
    g("fade", t_st, signer_box(1) + signer_box(3)),
    g("fade", t_st, server(2, 14, 80) + txt(mid(2), 56, f"share {SHARES[2]}", 14, LIME, code=True)),
    g("fade", t_off, rect(SX[2], 14, SW, 80, G, 10, MID) + txt(mid(2), 33, "S2", 15, MUT, weight=600) + txt(mid(2), 62, "off", 15, MUT)),
    "".join(g("pop", t_draw + 0.3 * k, txt(mid(i), 82, "fresh nonce", 12, LW)) for k, i in enumerate((1, 3))),
    "".join(move(t_send9 + 0.3 * k, 0, -44, pill(SX[i] + 8, 108, SW - 16, 32, pt(SIG["points"][i]), LW, LW, G, 14, code=True))
            for k, i in enumerate((1, 3))),
    drawn(f"M{mid(1):g} 144 C{mid(1):g} 168 150 156 168 172", t_join, LIME),
    drawn(f"M{mid(3):g} 144 C{mid(3):g} 168 210 156 192 172", t_join, LIME),
    g("pop", t_join + 0.4, pill(108, 176, 144, 34, f"R = {pt(SIG['r'])}", LIME, LIME, G, 15, code=True)),
    g("up", t_chal, txt(180, 236, "hash of R, public key, message", 13, MUT) + pill(120, 244, 120, 30, f"e = {SIG['e']}", P, LIME, LW, 15, code=True)),
    cap("Full FROST: two nonce points each.", t_real, 294, LIME, 13),
    toy(52, 198),
])

# ---------- card 10: round two, partial signatures add ----------
t_make, t_scale = At(10, "partial signature", 0.8), At(10, "weighted share", 3.0)
t_add10 = At(10, "Add the two", 6.4)
t_chk, t_vec = At(10, "checked like", 8.4), At(10, "published test", 11.0)
w1, w3 = T.weight(1, (1, 3)), T.weight(3, (1, 3))
for i, w in ((1, w1), (3, w3)):
    assert (T.sign(SHARES, KEY, (1, 3))["parts"][i] - w * SIG["e"] * SHARES[i]) % T.N != 0
parts = []
for i, w in ((1, w1), (3, w3)):
    x0 = 14 if i == 1 else 190
    parts.append(g("up", t_make, rect(x0, 10, 156, 104, P, 10, LIME) + txt(x0 + 78, 30, f"S{i}", 15, LW, weight=600)
                   + txt(x0 + 78, 47, "nonce +", 12, MUT) + txt(x0 + 78, 61, "e × weight × share", 12, MUT)))
    parts.append(g("fade", t_scale, txt(x0 + 78, 77, f"weight {w}, share {SHARES[i]}", 12, LIME, code=True)))
    parts.append(g("pop", t_scale + 0.8, pill(x0 + 20, 84, 116, 26, f"partial {SIG['parts'][i]}", LW, LW, G, 14, code=True)))
parts += [
    drawn("M92 118 C92 138 140 128 156 142", t_add10, LIME),
    drawn("M268 118 C268 138 220 128 204 142", t_add10, LIME),
    g("pop", t_add10 + 0.4, pill(62, 146, 236, 36, f"{SIG['parts'][1]} + {SIG['parts'][3]} = {SIG['s']}   signature", LIME, LIME, G, 15, code=True)),
    g("fade", t_chk, txt(160, 210, f"{SIG['s']}·G = R + {SIG['e']}·public key", 14, LW, code=True) + tick(304, 206)),
    g("up", t_vec, rect(14, 228, 332, 62, P, 10, MID) + txt(180, 249, "RFC 9591 test vector, signers 1 and 3", 13, MUT)
      + txt(160, 276, f"{SIGHEX}… passes Ed25519", 14, LIME, code=True) + tick(310, 272)),
]
parts.append(toy(180, 130))
figs["PartialAdd"] = "\n".join(parts)

# ---------- card 11: refresh ----------
t_leak, t_sched = At(11, "leak slowly", 0.6), At(11, "refresh them", 3.0)
t_deal, t_zero = At(11, "deals out", 4.4), At(11, "worth zero", 5.6)
t_adds, t_del = At(11, "adds its pieces", 7.0), At(11, "deletes the old", 9.0)
t_all, t_pk = At(11, "All three", 10.4), At(11, "public key does not", 12.0)
t_coins = At(11, "no coins move", 13.4)
parts = [g("fade", t_leak, txt(180, 20, "toy numbers: old share above, new below", 13, MUT))]
for i in T.SERVERS:
    parts.append(server(i, 32, 154))
    parts.append(g("fade", t_del, g("gone", t_del, pill(SX[i] + 14, 60, SW - 28, 32, f"{SHARES[i]}", LIME, LIME, G, 17, code=True))))
    parts.append(g("out", t_del, pill(SX[i] + 14, 60, SW - 28, 32, f"{SHARES[i]}", LIME, LIME, G, 17, code=True)))
    got = [ZERO[k, i] for k in T.SERVERS]
    parts.append(g("fade", t_deal + 0.2 * (i - 1), txt(mid(i), 108, "zero pieces", 12, MUT) + txt(mid(i), 124, ", ".join(map(str, got)), 12, LW, code=True)))
    parts.append(g("pop", t_adds + 0.25 * (i - 1), txt(mid(i), 141, f"+{BUMP[i]}", 16, LIME, code=True, weight=600)))
    parts.append(g("pop", t_all + 0.2 * (i - 1), pill(SX[i] + 14, 148, SW - 28, 32, f"{NEW[i]}", LW, LW, G, 17, code=True)))
parts += [
    g("fade", t_zero, txt(180, 204, "the pieces make a secret worth zero", 13, LIME, weight=600)),
    g("pop", t_pk, pill(70, 216, 220, 38, f"public key {pt(KEY)}", LIME, LIME, G, 16, code=True)),
    cap("Same key, same address, new shares.", t_coins, 286),
]
figs["FreshShares"] = "\n".join(parts)

# ---------- card 12: a stolen share goes stale ----------
t_copy1 = At(12, "copied S", 1.0)
t_month, t_new3 = At(12, "This month", 4.0), At(12, "copies its new", 6.0)
t_fit, t_fail = At(12, "no longer fit", 8.0), At(12, "fails the check", 10.0)
t_same = At(12, "same period", 13.0)
figs["StaleShare"] = "\n".join([
    txt(90, 24, "last month", 14, MUT, weight=600) + txt(270, 24, "this month", 14, LW, weight=600),
    line("M180 14 V150", MID, 2, dash=True),
    server(1, 34, 66), pill(26, 60, 76, 30, str(SHARES[1]), LIME, LIME, G, 16, code=True),
    rect(244, 34, 104, 66, P, 10, LIME) + txt(296, 53, "S3", 15, LW, weight=600),
    swap(t_month, pill(258, 60, 76, 30, str(SHARES[3]), LIME, LIME, G, 16, code=True),
         pill(258, 60, 76, 30, str(NEW[3]), LW, LW, G, 16, code=True)),
    move(t_copy1, 0, -62, pill(26, 122, 76, 30, f"old {SHARES[1]}", CORAL, CORAL, INK, 14, code=True)),
    move(t_new3, 0, -62, pill(258, 122, 76, 30, f"new {NEW[3]}", CORAL, CORAL, INK, 14, code=True)),
    g("fade", t_copy1 + 0.5, txt(180, 180, "Mallory holds", 13, CORAL, weight=600)),
    g("up", t_fit, pill(44, 192, 272, 34, f"old S1 + new S3 = {MIXED}, key is {X}", P, CORAL, LW, 14, code=True)),
    g("pop", t_fail, txt(160, 252, "signature check fails", 15, CORAL, weight=600) + cross(262, 247, 9)),
    cap("Mallory needs two from one period.", t_same, 288, LIME, 14),
    toy(180, 270),
])

# ---------- card 13: old shares kept are still the key ----------
t_backup, t_take = At(13, "backup still holds", 0.6), At(13, "takes two", 3.0)
t_still, t_erase = At(13, "still make", 5.0), At(13, "erase old", 8.4)
t_two13, t_moveco = At(13, "two were stolen", 10.6), At(13, "Move the coins", 13.0)
old13 = T.combine({1: SHARES[1], 3: SHARES[3]})
assert old13 == X
figs["OldBackup"] = "\n".join([
    g("up", t_backup, rect(40, 14, 280, 78, P, 10, MID) + txt(180, 34, "last month's backup, toy numbers", 13, MUT)
      + pill(64, 46, 106, 32, f"S1: {SHARES[1]}", MID, LW, LW, 15, code=True) + pill(190, 46, 106, 32, f"S3: {SHARES[3]}", MID, LW, LW, 15, code=True)),
    drawn("M117 96 C117 118 150 112 164 126", t_take, CORAL),
    drawn("M243 96 C243 118 210 112 196 126", t_take, CORAL),
    g("pop", t_still, pill(62, 130, 236, 38, f"{old13} = the key, still", CORAL, CORAL, INK, 16, code=True)),
    g("fade", t_erase, txt(180, 196, "so erase old shares, backups too", 14, LIME, weight=600)),
    g("fade", t_two13, rect(14, 212, 332, 74, P, 10, CORAL) + txt(180, 234, "two shares stolen in one period?", 14, CORAL, weight=600)),
    g("fade", t_moveco, txt(180, 256, "a refresh cannot undo that", 13, MUT) + txt(180, 276, "move the coins to a new key", 14, LW, weight=600)),
])

# ---------- card 14: ECDSA is a longer exchange ----------
t_eth, t_form = At(14, "Ethereum", 0.4), At(14, "It divides", 2.4)
t_shares, t_gg = At(14, "do not multiply", 6.4), At(14, "Gennaro", 9.0)
t_proofs, t_five = At(14, "encryption and proofs", 12.0), At(14, "five phases", 14.6)
t_frost = At(14, "FROST needs", 16.8)
t_p5, t_btc = At(14, "Schnorr halves add", 0.8), At(14, "Bitcoin's Schnorr", 4.0)
steps = ["1", "2", "3", "4", "5A", "5B", "5C", "5D", "5E"]  # Gennaro and Goldfeder, section 4.2
parts = [
    g("out", t_eth - 0.3, g("up", t_p5, pill(16, 14, 160, 28, "Schnorr halves add", LIME, LIME, G, 13))
      + g("up", t_p5 + 1.2, pill(184, 14, 160, 28, "ECDSA halves do not", CORAL, CORAL, INK, 13))
      + g("fade", t_btc, txt(180, 62, "Bitcoin: BIP-340 Schnorr, shared signing fits", 13, LW))),
    g("up", t_eth, rect(16, 10, 328, 66, P, 10, MID) + txt(180, 30, "ECDSA, what Ethereum accounts use", 13, MUT)),
    g("pop", t_form, txt(180, 60, "s = k⁻¹ × (message + r × key)", 16, LW, code=True)),
    g("fade", t_shares, txt(180, 96, "nonce k and the key are both split", 13, CORAL, weight=600)),
    g("fade", t_gg, txt(180, 130, "ECDSA: GG18 signing", 14, LW, weight=600)),
]
for n, s in enumerate(steps):
    d = t_five + 0.16 * n
    parts.append(g("pop", d, pill(12 + n * 37.6, 140, 33, 32, s, P, CORAL, LW, 12, code=True)))
parts += [
    g("fade", t_proofs, txt(180, 194, "plus Paillier encryption and proofs", 13, MUT)),
    g("fade", t_frost, txt(180, 232, "Schnorr: FROST signing", 14, LW, weight=600)),
    g("pop", t_frost + 0.3, pill(96, 242, 80, 32, "round 1", LIME, LIME, G, 13)),
    g("pop", t_frost + 0.6, pill(184, 242, 80, 32, "round 2", LIME, LIME, G, 13)),
]
figs["EcdsaPhases"] = "\n".join(parts)

# ---------- card 15: BitForge ----------
t_bf, t_never15 = At(15, "BitForge", 2.4), At(15, "never checked", 5.0)
t_badsig, t_pull = At(15, "bad signer", 8.0), At(15, "whole key", 9.6)
t_sixteen, t_fix = At(15, "sixteen signatures", 11.6), At(15, "one more proof", 13.6)
figs["MissingCheck"] = "\n".join([
    server(1, 14, 72), server(2, 14, 72),
    pill(26, 46, 76, 28, "share", LIME, LIME, G, 13), pill(142, 46, 76, 28, "share", LIME, LIME, G, 13),
    g("fade", t_bf, server(3, 14, 72, bad=True) + pill(258, 46, 76, 28, "share", LIME, LIME, G, 13)),
    move(t_never15, 130, -52, pill(98, 116, 164, 30, "bad encryption key", CORAL, CORAL, INK, 12)),
    g("out", t_fix, g("fade", t_never15 + 0.6, txt(180, 166, "nobody checks its shape", 13, CORAL, weight=600))),
    g("out", t_fix, drawn("M64 90 C104 114 236 114 290 92 m-11 0 l11 0 l-5 10", t_badsig, CORAL, 3)),
    g("out", t_fix, drawn("M180 90 C204 104 244 104 262 92 m-11 0 l11 0 l-4 10", t_badsig + 0.2, CORAL, 3)),
    g("pop", t_pull, pill(100, 192, 160, 32, "whole key leaks", CORAL, CORAL, INK, 14)),
    g("fade", t_sixteen, txt(180, 248, "16 signatures in some, up to a billion", 14, LW, weight=600)),
    g("up", t_fix, pill(52, 258, 256, 34, "fix: prove it is well formed", LIME, LIME, G, 14)),
])

# ---------- card 16: TSSHOCK ----------
t_ts, t_glued = At(16, "Verichains", 1.8), At(16, "glued values", 7.0)
t_dollar, t_lists = At(16, "dollar sign", 8.4), At(16, "Two different lists", 10.0)
t_same16, t_trust = At(16, "same bytes", 11.6), At(16, "MPC moves", 13.4)
t_one16, t_get, t_cause = At(16, "One bad signer", 4.0), At(16, "whole key after", 5.6), At(16, "One cause", 9.0)
attack = "".join(server(i, 66, 56, bad=(i == 3)) + txt(mid(i), 108, "bad signer" if i == 3 else "honest", 12, CORAL if i == 3 else MUT)
                 for i in T.SERVERS)
leak = (drawn("M64 126 C80 178 190 186 248 168 m-12 -2 l12 2 l-6 10", t_get, CORAL, 3)
        + drawn("M180 126 C190 148 215 156 248 160 m-10 -7 l10 7 l-11 5", t_get + 0.2, CORAL, 3)
        + g("pop", t_get + 0.5, pill(252, 146, 92, 32, "whole key", CORAL, CORAL, INK, 14)))
ga, gb = E.glue(E.a).decode(), E.glue(E.b).decode()
assert ga == gb
assert E.h(E.glue(E.a)) == E.h(E.glue(E.b))


def lst(x, v):
    return pill(x, 72, 148, 34, "[" + ", ".join(f'"{s}"' for s in v) + "]", P, LW, LW, 15, code=True)


figs["GluedValues"] = "\n".join([
    g("fade", t_ts, txt(180, 28, "TSSHOCK: 1 bad signer, 1 or 2 signatures", 14, CORAL, weight=600)),
    g("fade", t_ts + 0.4, txt(180, 48, "then the whole key", 13, MUT)),
    g("out", t_cause, g("up", t_one16, attack)),
    g("out", t_cause, leak),
    g("up", t_glued, lst(16, E.a) + lst(196, E.b)),
    g("fade", t_dollar, txt(180, 128, "glue with $", 13, MUT)),
    drawn("M90 112 C90 134 140 128 158 144", t_dollar, LW),
    drawn("M270 112 C270 134 220 128 202 144", t_dollar, LW),
    g("pop", t_lists + 0.6, pill(128, 148, 104, 34, ga, CORAL, CORAL, INK, 17, code=True)),
    g("fade", t_same16, arrow_down(180, 186, 204, t_same16, CORAL) + pill(96, 208, 168, 30, "same hash", P, CORAL, LW, 13, code=True)),
    cap("The code is part of the key.", t_trust, 280, LIME, 16),
])

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
