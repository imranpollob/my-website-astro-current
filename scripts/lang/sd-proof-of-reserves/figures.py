"""Generate the sd-proof-of-reserves short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-proof-of-reserves/figures.py src/components/shorts/figures/sd-proof-of-reserves
Every number comes from sims/_toy.py and sims/*.out, which scripts/lang/check.py checks.
Animation timings come from the narration's word timings in
public/shorts/sd-proof-of-reserves/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-proof-of-reserves"
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769",
                                               "#ff6f59", "#2a0a05", "#c4d8cc", "#fff")

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _toy  # noqa: E402

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n")
              if re.match(r"  (- |  )title:", l)]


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
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


EST, PRIV, TREE, NEG, SUMS, PHOTO = (read(n) for n in
                                     ("estimates.out", "privacy.out", "tree.out", "negative.out", "hashsum.out", "photo.out"))
N_CUST = int(find(EST, r"customers (\d+)")[0][0])
LINE_B = int(find(EST, r"bytes per line (\d+)")[0][0])
LIST_MB = int(find(EST, r"full list bytes (\d+)")[0][0]) // 1_000_000
DEPTH = int(find(EST, r"levels (\d+)")[0][0])
LINES = [(c, int(a), int(b)) for c, a, b in find(PRIV, r"line (\w+) (\d+) (\d+)")]
GREW, BY = find(PRIV, r"grew (\w+) by (\d+)")[0]
ROOT_HASH = find(TREE, r"alice root (\w+)")[0][0]

HONEST = [[s for s, _ in row] for row in _toy.build(_toy.honest_leaves())]
CHEAT = [[s for s, _ in row] for row in _toy.build(_toy.cheating_leaves())]
NAMES = [n for n, _ in _toy.CUSTOMERS]
OWED, HELD, SHORT = HONEST[-1][0], sum(_toy.WALLETS), _toy.SHORT_HELD
BAL = dict(_toy.CUSTOMERS)
BLOCK = _toy.SNAPSHOT_BLOCK
CLAIM = CHEAT[-1][0]
CATCH = find(NEG, r"catch (.+)")[0][0].split()
FOOLED = find(NEG, r"pass (.+)")[0][0].split()
SUM_TRUE = int(find(SUMS, r"true owed (\d+)")[0][0])
SUM_CLAIM = int(find(SUMS, r"claimed (\d+)")[0][0])
TOLD_A = int(find(SUMS, r"told alice bob has (\d+)")[0][0])
TOLD_B = int(find(SUMS, r"told bob alice has (\d+)")[0][0])
DAYS = [(n, int(h)) for n, h, _ in find(PHOTO, r"(\w+) held (\d+) owed (\d+) \w+")]
BORROWED = DAYS[1][1] - DAYS[0][1]
assert (N_CUST, LINE_B, LIST_MB, DEPTH) == (10_000_000, 48, 480, 24)
assert (OWED, HELD, SHORT, CLAIM) == (200, 210, 160, 150)


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old shows until t, then new."""
    return g("out", t, old) + g("fade", t + 0.25, new)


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


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def join(*parts):
    return "\n".join(parts)


# ---------- the shared tree ----------
LX = [27 + 43.7 * i for i in range(8)]
TY = [200, 142, 84, 26]                  # top of each level, leaves first
BW, BH = 38, 32


def nx(d, j):
    span = 2 ** d
    return sum(LX[j * span:(j + 1) * span]) / span


def node(d, j, label, fill=P, stroke=MID, ink=LW, dash=False, w=BW):
    return rect(nx(d, j) - w / 2, TY[d], w, BH, fill, 7, stroke, 2, dash) + txt(nx(d, j), TY[d] + 21, label, 14, ink, weight=600)


def edge(d, j, color=MID, w=2):
    """Lines from node (d, j) down to its two children."""
    return (line(f"M{nx(d, j):g} {TY[d] + BH} L{nx(d - 1, 2 * j):g} {TY[d - 1]}", color, w)
            + line(f"M{nx(d, j):g} {TY[d] + BH} L{nx(d - 1, 2 * j + 1):g} {TY[d - 1]}", color, w))


def edges(color=MID):
    return "".join(edge(d, j, color) for d in (1, 2, 3) for j in range(8 >> d))


def names(fill=MUT, ink=None):
    out = ""
    for i, n in enumerate(NAMES):
        out += txt(LX[i], 250, n, 12, (ink or {}).get(n, fill))
    return out


figs = {}

# ---------- 1 cover ----------
bx = [30, 74, 118, 162]
parts = [g("fade", 0.3, line("M52 112 L30 156 M52 112 L74 156 M140 112 L118 156 M140 112 L162 156 M96 62 L52 88 M96 62 L140 88", MID, 2))]
for k, v in enumerate(HONEST[1]):
    parts.append(g("up", 0.2 + 0.1 * k, rect(bx[k] - 19, 156, 38, 32, P, 7, MID) + txt(bx[k], 177, v, 14, LW, weight=600)))
for k, (v, x) in enumerate(zip(HONEST[2], (52, 140))):
    parts.append(g("up", 0.7 + 0.1 * k, rect(x - 21, 86, 42, 32, P, 7, MID) + txt(x, 107, v, 14, LW, weight=600)))
parts.append(g("pop", 1.1, rect(62, 30, 68, 36, LIME, 8) + txt(96, 54, HONEST[3][0], 18, G, weight=600)))
for k, w in enumerate(_toy.WALLETS):
    y = 40 + 52 * k
    parts.append(g("up", 0.6 + 0.2 * k, rect(228, y, 116, 40, P, 9, LW) + rect(314, y + 13, 30, 14, MID, 4)
                   + circle(321, y + 20, 3, LIME) + txt(266, y + 26, w, 17, LW, weight=600)))
parts += [
    g("fade", 1.4, txt(96, 214, f"owed {OWED}", 17, LW, weight=600) + txt(286, 214, f"held {HELD}", 17, LW, weight=600)),
    g("pop", 1.8, circle(192, 104, 22, LIME) + txt(192, 113, "≥", 26, G, weight=600)),
    cap("can the exchange show this?", 2.1, y=262, fs=16),
]
figs["Cover"] = join(*parts)

# ---------- 2 balance is only a row ----------
t_says, t_row, t_wal, t_see, t_col = (T(2, "thirty coins", 0.6), T(2, "row in the", 2.4), T(2, "coins sit", 5.0),
                                      T(2, "cannot see", 7.5), T(2, "collapses", 9.6))
parts = [
    g("up", 0.2, rect(12, 30, 100, 188, WHITE, 16) + rect(46, 38, 32, 5, "#c4d8cc", 2)
      + txt(62, 72, "Alice", 14, G, weight=600)),
    g("pop", t_says, txt(62, 128, BAL["Alice"], 40, G, weight=600) + txt(62, 152, "coins", 14, G)),
    g("fade", t_row, rect(140, 30, 208, 82, P, 10, MID) + txt(244, 50, "exchange's ledger", 13, MUT)),
    g("up", t_row + 0.4, rect(150, 60, 188, 36, LIME, 7) + txt(164, 83, "Alice", 14, G, "start", weight=600)
      + txt(324, 83, BAL["Alice"], 16, G, "end", weight=600)),
    g("fade", t_row + 0.9, line("M112 120 C128 120 126 78 148 78", LIME, 2.5)),
    g("fade", t_wal, rect(140, 138, 208, 80, P, 10, MID) + txt(244, 158, "exchange's wallets", 13, MUT)),
]
for k in range(3):
    x = 152 + 64 * k
    parts.append(g("up", t_wal + 0.25 * k + 0.2, rect(x, 168, 56, 38, G, 8, LW) + rect(x + 40, 180, 16, 14, MID, 3)))
    parts.append(g("pop", t_see + 0.2 * k, txt(x + 24, 194, "?", 20, CORAL, weight=600)))
parts += [
    g("fade", t_see, line("M112 178 H138", CORAL, 3, True)),
    cap("enough coins behind the number?", t_col, y=262),
]
figs["BalanceRow"] = join(*parts)

# ---------- 3 requirements ----------
t_owe, t_hold, t_ge, t_al, t_exp = (T(3, "Liabilities", 1.0), T(3, "assets", 3.6), T(3, "at least", 6.0),
                                    T(3, "Alice must", 8.0), T(3, "without", 10.5))


def panel(x, title, sub):
    return rect(x, 16, 164, 134, P, 10, MID) + txt(x + 82, 40, title, 16, LW, weight=600) + txt(x + 82, 58, sub, 13, MUT)


parts = [g("up", t_owe, panel(10, "liabilities", "what it owes"))]
for k, (n, b) in enumerate(_toy.CUSTOMERS[:3]):
    y = 70 + 24 * k
    parts.append(g("up", t_owe + 0.3 + 0.2 * k, rect(22, y, 140, 20, G, 4) + txt(32, y + 15, n, 13, LW, "start") + txt(152, y + 15, b, 13, LW, "end", weight=600)))
parts.append(g("up", t_hold, panel(186, "assets", "what it holds")))
for k, w in enumerate(_toy.WALLETS):
    y = 70 + 24 * k
    parts.append(g("up", t_hold + 0.3 + 0.2 * k, rect(198, y, 140, 20, G, 4) + txt(208, y + 15, f"wallet {k + 1}", 13, LW, "start") + txt(328, y + 15, w, 13, LW, "end", weight=600)))
parts += [
    g("pop", t_ge, rect(96, 164, 168, 36, LIME, 9) + txt(180, 188, "assets ≥ liabilities", 15, G, weight=600)),
    g("up", t_al, rect(10, 214, 164, 42, P, 9, LIME) + txt(80, 240, "Alice: counted", 14, LW, weight=600) + tick(152, 235)),
    g("up", t_exp, rect(186, 214, 164, 42, P, 9, MID, 2, True) + txt(268, 240, "others: covered up", 13, MUT)),
    cap("two sides to prove", t_exp + 0.7),
]
figs["OwedHeld"] = join(*parts)

# ---------- 4 estimates ----------
t_c, t_b, t_full, t_phone = (T(4, "ten million", 1.6), T(4, "forty eight", 3.6), T(4, "full list", 5.6), T(4, "phone", 9.6))
parts = [
    txt(180, 26, "made-up numbers", 13, MUT),
    g("up", t_c, rect(20, 42, 190, 50, P, 9, MID) + txt(115, 68, f"{N_CUST:,}", 22, LW, weight=600) + txt(115, 85, "customers", 12, MUT)),
    g("fade", t_b - 0.1, txt(226, 74, "×", 22, LIME, weight=600)),
    g("up", t_b, rect(242, 42, 100, 50, P, 9, MID) + txt(292, 68, f"{LINE_B} bytes", 18, LW, weight=600) + txt(292, 85, "per line", 12, MUT)),
    g("fade", t_full, txt(20, 128, "the full list", 14, LW, "start", weight=600)),
    g("grow", t_full + 0.2, rect(20, 138, 322, 34, CORAL, 7)),
    g("fade", t_full + 1.0, txt(181, 161, f"about {LIST_MB} MB", 17, INK, weight=600)),
    g("up", t_phone - 0.5, rect(150, 190, 60, 76, WHITE, 10) + rect(169, 195, 22, 4, "#c4d8cc", 2) + txt(180, 232, "1 line", 13, G, weight=600)),
    cap("each customer checks on a phone", t_phone),
]
figs["SizeEstimate"] = join(*parts)

# ---------- 5 first design ----------
t_pub, t_add, t_own, t_as, t_cmp = (T(5, "Publish a list", 1.2), T(5, "add the lines", 4.4), T(5, "finds their own", 6.0),
                                    T(5, "For assets", 7.6), T(5, "compare", 11.0))
parts = [g("fade", t_pub, txt(92, 22, "published list", 14, LW, weight=600))]
for k, (c, a, _) in enumerate(LINES):
    y = 32 + 26 * k
    parts.append(g("up", t_pub + 0.2 * k, rect(12, y, 160, 22, P, 5, MID) + txt(22, y + 16, c, 13, MUT, "start", code=True) + txt(162, y + 16, a, 14, LW, "end", weight=600)))
parts += [
    g("pop", t_add, txt(92, 234, f"total owed {OWED}", 15, LIME, weight=600)),
    g("fade", t_own, rect(10, 30, 164, 26, "none", 6, LIME, 3) + txt(190, 48, "Alice", 14, LIME, "start", weight=600) + line("M186 43 H178", LIME, 2.5)),
    g("fade", t_as, txt(280, 76, "wallet addresses", 14, LW, weight=600)),
]
for k, w in enumerate(_toy.WALLETS):
    y = 88 + 40 * k
    parts.append(g("up", t_as + 0.3 + 0.25 * k, rect(214, y, 134, 32, P, 7, LW) + txt(226, y + 21, f"address {k + 1}", 13, MUT, "start") + txt(338, y + 21, w, 15, LW, "end", weight=600)))
parts += [
    g("pop", t_as + 1.2, txt(280, 234, f"held {HELD}", 15, LIME, weight=600)),
    g("up", t_cmp, rect(80, 254, 200, 36, LIME, 9) + txt(180, 278, f"{HELD} ≥ {OWED}", 17, G, weight=600)),
]
figs["FullList"] = join(*parts)

# ---------- 6 what breaks ----------
t_dl, t_read, t_same, t_grow, t_names, t_nobody = (T(6, "downloads", 1.0), T(6, "Every balance", 2.4), T(6, "coded names stay", 4.6),
                                                   T(6, "grow by", 7.4), T(6, "Codes hide", 9.6), T(6, "nobody", 11.8))
parts = [g("fade", t_dl, txt(91, 22, "first list", 14, LW, weight=600)),
         g("fade", t_same + 0.4, txt(269, 22, "a later list", 14, LW, weight=600))]
for k, (c, a, b) in enumerate(LINES):
    y = 30 + 26 * k
    for x, v, t in ((12, a, t_dl + 0.1 * k), (190, b, t_same + 0.6 + 0.1 * k)):
        parts.append(g("up", t, rect(x, y, 158, 22, P, 5, MID) + txt(x + 10, y + 16, c, 13, MUT, "start", code=True) + txt(x + 148, y + 16, v, 14, LW, "end", weight=600)))
    if c == GREW:
        hi = ""
        for x, v in ((12, a), (190, b)):
            hi += rect(x, y, 158, 22, CORAL, 5) + txt(x + 10, y + 16, c, 13, INK, "start", code=True) + txt(x + 148, y + 16, v, 14, INK, "end", weight=600)
        grow_y = y
parts.append(g("pop", t_grow, hi))
parts += [
    during(t_read, t_grow, rect(8, 26, 166, 186, "none", 8, CORAL, 3) + txt(91, 232, "Mallory reads it all", 14, CORAL, weight=600)),
    g("pop", t_grow + 0.4, txt(180, 232, f"one line grew by {BY}", 15, CORAL, weight=600)),
    cap("codes hide names, not money", t_names, y=258),
    g("fade", t_nobody, txt(180, 284, "and whose wallets are those?", 14, MUT)),
]
figs["LeakyList"] = join(*parts)

# ---------- 8 the sum tree ----------
t_fold, t_sum, t_leaf, t_par, t_both, t_root = (T(8, "folded", 1.4), T(8, "carries a sum", 4.0), T(8, "A leaf", 5.6),
                                                 T(8, "A parent", 8.0), T(8, "both hashes", 10.0), T(8, "The root", 11.4))
parts = [g("fade", t_fold, edges() + "".join(node(d, j, "#", G, MID, MUT, True) for d in range(4) for j in range(8 >> d)))]
for j, v in enumerate(HONEST[0]):
    parts.append(g("up", t_leaf + 0.12 * j, node(0, j, v)))
parts.append(g("fade", t_leaf + 1.0, names()))
for j, v in enumerate(HONEST[1]):
    parts.append(g("fade", t_par + 0.2 * j, edge(1, j, LIME)) + g("pop", t_par + 0.3 + 0.2 * j, node(1, j, v)))
for j, v in enumerate(HONEST[2]):
    parts.append(g("fade", t_both + 0.25 * j, edge(2, j, LIME)) + g("pop", t_both + 0.3 + 0.25 * j, node(2, j, v)))
parts += [
    g("fade", t_root, edge(3, 0, LIME)),
    g("pop", t_root + 0.3, node(3, 0, OWED, LIME, LIME, G, w=58)),
    g("fade", t_root + 0.9, txt(216, 47, f"+ hash {ROOT_HASH[:4]}", 13, MUT, "start", code=True)),
    g("fade", t_leaf + 0.6, txt(8, 47, "each box:", 12, MUT, "start") + txt(8, 63, "sum + hash", 12, MUT, "start")),
    cap(f"the root says: {OWED} owed", t_root + 1.6, y=282),
]
figs["SumTree"] = join(*parts)

# ---------- 9 the walk ----------
t_gets, t_three, t_bob, t_60, t_90, t_reach, t_same, t_ten = (
    T(9, "her leaf", 0.6), T(9, "three boxes", 2.0), T(9, "Bob's twenty", 4.0), T(9, "Then sixty", 6.2),
    T(9, "then ninety", 7.4), T(9, "two hundred", 9.4), T(9, "same hash", 10.6), T(9, "Ten million", 13.0))
parts = [edges()]
# every box below the root starts hidden: Alice only ever learns a few of them
for d in (0, 1, 2):
    for j in range(8 >> d):
        parts.append(node(d, j, "?", G, MID, MUT, True))
parts.append(node(3, 0, OWED, P, LW, LW, w=58) + txt(216, 47, f"hash {ROOT_HASH[:4]}", 13, MUT, "start", code=True))
parts.append(txt(8, 47, "published", 12, MUT, "start") + txt(8, 63, "root", 12, MUT, "start"))
parts.append(names(MUT, {"Alice": LIME}))
parts.append(g("pop", t_gets, node(0, 0, HONEST[0][0], LIME, LIME, G)))
for k, (d, j) in enumerate(((0, 1), (1, 1), (2, 1))):
    parts.append(g("pop", t_three + 0.35 * k, node(d, j, HONEST[d][j], P, LW, LW)))
for t, d in ((t_bob + 0.4, 1), (t_60 + 0.3, 2)):
    parts.append(g("fade", t - 0.2, edge(d, 0, LIME, 3)) + g("pop", t, node(d, 0, HONEST[d][0], LIME, LIME, G)))
parts += [
    g("fade", t_90 + 0.1, edge(3, 0, LIME, 3)),
    g("pop", t_90 + 0.3, rect(nx(3, 0) - 29, TY[3], 58, BH, LIME, 7) + txt(nx(3, 0), TY[3] + 21, OWED, 14, G, weight=600)),
    g("pop", t_same, circle(302, 43, 14, LIME) + tick(301, 43, G)),
    during(t_bob, t_60, txt(180, 280, f"{HONEST[0][0]} + {HONEST[0][1]} = {HONEST[1][0]}", 17, LIME, weight=600)),
    during(t_60, t_90, txt(180, 280, f"{HONEST[1][0]} + {HONEST[1][1]} = {HONEST[2][0]}", 17, LIME, weight=600)),
    during(t_90, t_ten, txt(180, 280, f"{HONEST[2][0]} + {HONEST[2][1]} = {OWED}", 17, LIME, weight=600)),
    cap(f"ten million customers: {DEPTH} boxes", t_ten + 0.2, y=280),
]
figs["AliceCheck"] = join(*parts)

# ---------- 10 signed wallets ----------
t_sig, t_signs, t_check, t_read, t_blk, t_tot = (T(10, "the signer", 1.6), T(10, "signs", 3.4), T(10, "check the signature", 6.4),
                                                 T(10, "read the balance", 8.2), T(10, "chosen block", 9.8), T(10, "two hundred and ten", 12.4))
parts = [
    g("up", t_sig, rect(10, 66, 110, 100, P, 10, LW) + txt(65, 108, "signer", 16, LW, weight=600) + txt(65, 128, "holds the keys", 12, MUT)),
    g("fade", t_signs - 0.4, rect(10, 186, 110, 50, WHITE, 6) + txt(65, 207, "“these coins", 12, G) + txt(65, 224, "are ours”", 12, G)),
]
for k, w in enumerate(_toy.WALLETS):
    y = 30 + 70 * k
    parts.append(g("up", 0.3 + 0.2 * k, rect(184, y, 164, 58, P, 9, MID) + txt(196, y + 24, f"wallet {k + 1}", 14, LW, "start", weight=600)))
    parts.append(g("fade", t_signs + 0.5 * k, line(f"M120 116 C150 116 150 {y + 29} 182 {y + 29}", LIME, 2)))
    parts.append(g("pop", t_signs + 0.3 + 0.5 * k, rect(196, y + 32, 70, 20, LIME, 5) + txt(231, y + 47, "signed", 13, G, weight=600)))
    parts.append(g("pop", t_check + 0.3 * k, tick(280, y + 42)))
    parts.append(g("pop", t_read + 0.3 * k, txt(336, y + 40, w, 22, LW, "end", weight=600)))
parts += [
    g("fade", t_blk, txt(266, 252, f"all read at block {BLOCK}", 13, MUT)),
    g("pop", t_tot, rect(100, 262, 160, 32, LIME, 8) + txt(180, 284, f"held: {HELD}", 17, G, weight=600)),
]
figs["SignedWallets"] = join(*parts)

# ---------- 11 the scale ----------
t_scale, t_owed, t_held, t_mom, t_kind, t_acc = (T(11, "scale", 0.8), T(11, "Owed", 1.8), T(11, "Held", 4.6),
                                                  T(11, "same moment", 7.6), T(11, "each kind", 9.0), T(11, "accountant", 12.6))
beam_l, beam_r, pivot = (74, 44), (286, 76), (180, 60)
parts = [
    g("fade", t_scale, line("M180 60 V164 M146 164 H214", LW, 4) + line(f"M{beam_l[0]} {beam_l[1]} L{beam_r[0]} {beam_r[1]}", LW, 5)
      + circle(180, 60, 7, LIME)),
    g("drop", t_owed, g("fade", t_owed, line("M74 44 L36 98 M74 44 L112 98", MUT, 2) + rect(24, 98, 100, 52, P, 9, LW)
      + txt(74, 120, "owed", 13, MUT) + txt(74, 142, OWED, 20, LW, weight=600))),
    g("drop", t_held, g("fade", t_held, line("M286 76 L248 130 M286 76 L324 130", MUT, 2) + rect(236, 130, 100, 52, LIME, 9)
      + txt(286, 152, "held", 13, G) + txt(286, 174, HELD, 20, G, weight=600))),
    g("fade", t_mom, txt(180, 30, f"both at block {BLOCK}", 14, MUT)),
]
for k, coin in enumerate(("bitcoin", "ether")):
    y = 196 + 30 * k
    parts.append(g("up", t_kind + 0.5 * k, rect(52, y, 256, 26, P, 6, MID) + txt(64, y + 18, f"{coin} owed", 13, LW, "start")
                   + txt(180, y + 18, "vs", 12, MUT) + txt(268, y + 18, f"{coin} held", 13, LW, "end") + tick(292, y + 13)))
parts.append(cap("an outside accountant compares", t_acc - 0.6, y=282, fs=14))
figs["HeldCovers"] = join(*parts)

# ---------- 12 the negative balance ----------
t_only, t_short, t_fake, t_minus, t_rootsays, t_fine = (T(12, "one hundred sixty", 2.0), T(12, "forty short", 5.0),
                                                         T(12, "fake account", 6.6), T(12, "minus fifty", 7.8),
                                                         T(12, "The root", 9.4), T(12, "looks fine", 12.0))
t_up = t_minus + 0.3
parts = [edges()]
for d in range(4):
    for j, v in enumerate(HONEST[d]):
        w = 58 if d == 3 else BW
        if CHEAT[d][j] == v:
            parts.append(node(d, j, v, w=w))
            continue
        t = {0: t_fake + 0.3, 1: t_up + 0.3, 2: t_up + 0.8, 3: t_rootsays + 0.3}[d]
        bad = CHEAT[d][j] < 0
        new = node(d, j, CHEAT[d][j], CORAL if (bad or d == 3) else P, CORAL, INK if (bad or d == 3) else CORAL, w=w)
        parts.append(swap(t, node(d, j, v, w=w), new))
parts.append(swap(t_fake + 0.3, names(), names(MUT).replace(">empty<", ">fake<")))
parts += [
    g("fade", t_only, rect(6, 26, 104, 44, P, 8, LIME) + txt(58, 44, "really holds", 12, MUT) + txt(58, 63, SHORT, 17, LW, weight=600)),
    g("fade", t_short, rect(250, 26, 104, 44, P, 8, CORAL) + txt(302, 44, "really owes", 12, MUT) + txt(302, 63, OWED, 17, LW, weight=600)),
    g("pop", t_fine, txt(180, 280, f"“{SHORT} held covers {CLAIM} owed”", 16, CORAL, weight=600)),
]
figs["FakeNegative"] = join(*parts)

# ---------- 13 who catches it ----------
t_every, t_catch, t_see, t_al, t_never = (T(13, "every check", 0.6), T(13, "Erin", 3.6), T(13, "below zero", 7.0),
                                          T(13, "Alice's proof", 9.8), T(13, "never check", 13.4))
parts = [edges()]
for d in (1, 2, 3):
    for j, v in enumerate(CHEAT[d]):
        parts.append(node(d, j, v, w=58 if d == 3 else BW))
for j, v in enumerate(CHEAT[0]):
    parts.append(node(0, j, v))
parts.append(g("pop", t_every, node(0, 6, CHEAT[0][6], CORAL, CORAL, INK) + node(1, 3, CHEAT[1][3], CORAL, CORAL, INK)))
parts.append(names().replace(">empty<", ">fake<"))
for k, n in enumerate(CATCH):
    i = NAMES.index(n)
    parts.append(g("pop", t_catch + 0.45 * k, rect(LX[i] - 21, 198, 42, 36, "none", 8, CORAL, 3)
                   + txt(LX[i], 272, "stop!", 12, CORAL, weight=600)))
for k, n in enumerate(FOOLED):
    i = NAMES.index(n)
    parts.append(g("pop", t_al + 0.2 * k, rect(LX[i] - 21, 198, 42, 36, "none", 8, LIME, 3) + tick(LX[i], 266)))
parts.append(g("fade", t_never, rect(20, 26, 116, 44, P, 8, CORAL) + txt(78, 44, "if those three", 12, MUT) + txt(78, 62, "never look?", 13, CORAL, weight=600)))
parts.append(cap("caught only if those three look", t_never + 0.6, y=292, fs=13))
figs["CatchNegative"] = join(*parts)

# ---------- 14 hash both ----------
t_only, t_claim, t_tells_a, t_tells_b, t_pass, t_fix, t_diff = (
    T(14, "hashed only", 1.0), T(14, "claim a total", 4.0), T(14, "tells Alice", 6.8), T(14, "tells Bob", 8.8),
    T(14, "Both checks pass", 10.8), T(14, "Hash each", 12.2), T(14, "one root", 15.0))


def screen(x, who, cells, t):
    out = rect(x, 68, 164, 130, P, 10, MID) + txt(x + 82, 88, f"{who}'s proof", 14, LW, weight=600)
    for k, (n, v, mine) in enumerate(cells):
        bx = x + 12 + 74 * k
        out += rect(bx, 100, 66, 38, LIME if mine else G, 7, None if mine else LW)
        out += txt(bx + 33, 115, n, 12, G if mine else MUT) + txt(bx + 33, 132, v, 15, G if mine else LW, weight=600)
        out += line(f"M{bx + 33} 138 L{x + 82} 154", MID, 2)
    out += rect(x + 46, 154, 72, 32, G, 7, LW) + txt(x + 82, 175, SUM_CLAIM, 16, LW, weight=600)
    return g("up", t, out)


parts = [
    g("fade", t_only, txt(180, 24, f"true total: {_toy.CUSTOMERS[0][1]} + {_toy.CUSTOMERS[1][1]} = {SUM_TRUE}", 14, MUT)),
    g("pop", t_claim, rect(100, 34, 160, 28, CORAL, 7) + txt(180, 53, f"published total: {SUM_CLAIM}", 14, INK, weight=600)),
    screen(10, "Alice", (("Alice", BAL["Alice"], True), ("Bob", TOLD_A, False)), t_tells_a),
    screen(186, "Bob", (("Alice", TOLD_B, False), ("Bob", BAL["Bob"], True)), t_tells_b),
    g("pop", t_pass, tick(152, 171) + tick(328, 171)),
    g("fade", t_fix, rect(10, 208, 340, 58, P, 10, LIME)
      + txt(180, 230, "hash(left sum, left hash, right sum, right hash)", 13, LW)),
    g("fade", t_diff - 0.8, txt(92, 254, f"{BAL['Alice']}, …, {TOLD_A}, …", 14, MUT, code=True)
      + txt(268, 254, f"{TOLD_B}, …, {BAL['Bob']}, …", 14, MUT, code=True)),
    g("pop", t_diff - 0.3, txt(180, 255, "≠", 22, CORAL, weight=600)),
    cap("two stories, two different roots", t_diff, y=290),
]
figs["HashBoth"] = join(*parts)

# ---------- 15 zero knowledge ----------
t_weak, t_zk, t_neg, t_sum, t_hid, t_okx, t_al = (
    T(15, "Relying", 0.4), T(15, "zero knowledge proof", 3.2), T(15, "no account", 5.8), T(15, "sum is right", 7.4),
    T(15, "without revealing", 8.6), T(15, "OKX", 10.6), T(15, "Alice still", 13.0))
mini = [(58 + 35 * i, 108) for i in range(8)]
parts = []
m1 = [(mini[2 * j][0] + mini[2 * j + 1][0]) / 2 for j in range(4)]
m2 = [(m1[0] + m1[1]) / 2, (m1[2] + m1[3]) / 2]
m3 = (m2[0] + m2[1]) / 2
seg = "".join(f"M{m1[j]:g} 86 L{mini[2 * j][0]:g} 106 M{m1[j]:g} 86 L{mini[2 * j + 1][0]:g} 106 " for j in range(4))
seg += "".join(f"M{m2[k]:g} 62 L{m1[2 * k]:g} 78 M{m2[k]:g} 62 L{m1[2 * k + 1]:g} 78 " for k in range(2))
seg += f"M{m3:g} 38 L{m2[0]:g} 54 M{m3:g} 38 L{m2[1]:g} 54"
parts.append(line(seg, MID, 2))
for j in range(4):
    parts.append(rect(m1[j] - 11, 72, 22, 16, P, 4, MID))
for k in range(2):
    parts.append(rect(m2[k] - 12, 48, 24, 16, P, 4, MID))
parts.append(rect(m3 - 26, 18, 52, 24, LIME, 6) + txt(m3, 36, OWED, 14, G, weight=600))
for i, (x, y) in enumerate(mini):
    parts.append(swap(t_hid + 0.08 * i, rect(x - 16, y, 32, 24, P, 5, MID) + txt(x, y + 17, HONEST[0][i], 13, LW, weight=600),
                      rect(x - 16, y, 32, 24, G, 5, LW) + txt(x, y + 17, "•••", 12, MUT)))
parts += [
    during(t_weak, t_zk, txt(180, 164, "hope someone checks?", 15, CORAL, weight=600)),
    g("fade", t_zk, rect(34, 8, 292, 136, "none", 14, LIME, 3, True)),
    g("pop", t_zk + 0.4, rect(110, 148, 140, 26, LIME, 13) + txt(180, 166, "one proof", 14, G, weight=600)),
    g("up", t_neg, rect(22, 184, 316, 28, P, 7, MID) + txt(36, 203, "no account below zero", 14, LW, "start") + tick(316, 198)),
    g("up", t_sum, rect(22, 216, 316, 28, P, 7, MID) + txt(36, 235, f"the sum is {OWED}", 14, LW, "start") + tick(316, 230)),
    g("fade", t_okx, txt(180, 263, "OKX says it publishes these", 13, MUT)),
    cap("Alice still checks that she is in it", t_al, y=288),
]
figs["WholeProof"] = join(*parts)

# ---------- 16 a photo, not a film ----------
t_mom, t_borrow, t_take, t_ret, t_debt, t_key, t_rep = (
    T(16, "one moment", 1.0), T(16, "Borrow", 2.4), T(16, "take the photo", 4.2), T(16, "return them", 5.6),
    T(16, "debts", 7.8), T(16, "stolen copy", 9.8), T(16, "reviews repeat", 11.6))
BASE, K = 170, 0.6
xs = [62, 180, 298]
line_y = BASE - OWED * K
labels = ("day before", "snapshot", "day after")


def day(i, held):
    h = held * K
    return (rect(xs[i] - 34, BASE - h, 68, h, CORAL if held < OWED else LIME, 4)
            + txt(xs[i], BASE - 12, held, 18, INK if held < OWED else G, weight=600))


parts = [line(f"M14 {BASE} H346", LW, 2)]
for i in (0, 1, 2):
    parts.append(g("fade", 0.3, txt(xs[i], BASE + 20, labels[i], 13, LW)))
parts += [
    g("up", t_mom, day(0, DAYS[0][1])),
    swap(t_take + 0.3, g("up", t_borrow - 0.3, day(1, DAYS[0][1])), day(1, DAYS[1][1])),
    g("up", t_ret + 0.6, day(2, DAYS[2][1])),
    g("fade", 0.3, line(f"M14 {line_y:g} H346", WHITE, 2, True) + txt(14, line_y - 6, f"owed {OWED}", 13, LW, "start")),
]
top = BASE - DAYS[1][1] * K
parts += [
    g("out", t_take + 0.3, g("drop", t_borrow + 0.2, g("fade", t_borrow + 0.2, rect(146, top, 68, BORROWED * K, LIME, 4) + txt(180, top + 19, f"+{BORROWED}", 13, G, weight=600)))),
    g("pop", t_take + 0.3, rect(160, 14, 40, 28, WHITE, 6) + rect(170, 9, 16, 7, WHITE, 2) + circle(180, 28, 8, G) + circle(180, 28, 3, LIME)),
    g("fade", t_take + 0.8, tick(214, 30)),
    g("fade", t_ret + 0.4, line(f"M222 {top + 14:g} C250 {top - 8:g} 266 {top + 4:g} 276 {top + 16:g}", CORAL, 2.5) + txt(298, 62, f"−{BORROWED}", 15, CORAL, weight=600)),
    g("up", t_debt, rect(14, 204, 164, 44, P, 9, CORAL, 2, True) + txt(96, 223, "a loan owed elsewhere", 12, LW) + txt(96, 240, "not in the tree", 12, CORAL)),
    g("up", t_key, rect(182, 204, 164, 44, P, 9, CORAL, 2, True) + txt(264, 223, "a copied key", 12, LW) + txt(264, 240, "signs just as well", 12, CORAL)),
    g("fade", t_rep, txt(180, 268, "repeat it, with an outside checker", 13, MUT)),
    cap("a photo, not a film", t_rep + 1.2, y=290),
]
figs["PhotoFilm"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures", "(timed)" if CARDS else "(placeholder timings)")
