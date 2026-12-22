"""Generate the bc-merkle-trees short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-merkle-trees/figures.py src/components/shorts/figures/bc-merkle-trees
Every hash and count comes from the sims next to this file (imported or read from their .out,
which scripts/lang/check.py compares with real runs). Animation timings come from the narration's
word timings in public/shorts/bc-merkle-trees/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.dont_write_bytecode = True
sys.path.append(os.path.join(HERE, "sims"))
from _merkle import EDITED, MINE, TXS, leaves_of, levels, proof, short  # noqa: E402

OUT = sys.argv[1]
SLUG = "bc-merkle-trees"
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


def sim(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


# ---------- checked numbers ----------
ROWS = levels(leaves_of(TXS))
TOP = ROWS[-1][0]
PATH = proof(leaves_of(TXS), MINE)
EDIT_ROWS = levels(leaves_of([EDITED if i == MINE else t for i, t in enumerate(TXS)]))
H = [[short(x) for x in r] for r in ROWS]
E = [[short(x) for x in r] for r in EDIT_ROWS]
assert sim("tree")[:4] == [" ".join(r) for r in H]

SIZES = {}
for line in sim("size"):
    m = re.match(r"(\d+) items: (\d+) hashes in a proof, (\d+) bytes", line)
    if m:
        SIZES[int(m[1])] = (int(m[2]), int(m[3]))
ALL_BYTES = int(next(l for l in sim("size") if l.startswith("a million hashes")).split()[-2])
YEAR = int(next(l for l in sim("size") if l.startswith("headers per year")).split()[-2])
HEADER = int(re.search(r"header (\d+) bytes", "\n".join(sim("vectors")))[1])

SIX = [f"tx{i}" for i in range(1, 7)]
ROWS6 = [[short(x) for x in r] for r in levels(leaves_of(SIX))]
ROWS8 = [[short(x) for x in r] for r in levels(leaves_of(SIX + ["tx5", "tx6"]))]
assert ROWS6[-1] == ROWS8[-1] and sim("twins")[0].split()[2] == ROWS6[-1][0]


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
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


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def line(x1, y1, x2, y2, color=MID, w=2.5):
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


STYLE = dict(on=(LW, G, None), off=(MID, MUT, None), lit=(LIME, G, None), bad=(CORAL, INK, None),
             sib=(P, LIME, LIME), ghost=(P, CORAL, CORAL))


def box(cx, y, s, state="on", w=39, h=26, fs=12):
    fill, ink, stroke = STYLE[state]
    return (rect(cx - w / 2, y, w, h, fill, 6, stroke, 2.5, state == "ghost")
            + txt(cx, y + h / 2 + fs * 0.36, s, fs, ink, code=True, weight=600))


def lx(i):
    """Centre of leaf slot i of an eight leaf tree."""
    return 27.5 + i * 43.5


def nx(lvl, i):
    step = 2 ** lvl
    return (lx(i * step) + lx(i * step + step - 1)) / 2


def edges(ys, lvl, i, color=MID, w=2.5, bh=26):
    """The two lines from node (lvl, i) down to its children."""
    return "".join(line(nx(lvl, i), ys[lvl] + bh, nx(lvl - 1, c), ys[lvl - 1], color, w) for c in (2 * i, 2 * i + 1))


def all_edges(ys, count=8, color=MID):
    return "".join(edges(ys, lvl, i, color) for lvl in (1, 2, 3) for i in range(count >> lvl))


def leaf_labels(ys, names, d=0.2, color=MUT, bh=26):
    return g("fade", d, "".join(txt(lx(i), ys[0] + bh + 17, n, 12, color) for i, n in enumerate(names)))


NAMES = [f"tx{i + 1}" for i in range(8)]
# (level, index) of the path from tx3 to the root, and of its proof siblings.
ONPATH = [(0, 2), (1, 1), (2, 0), (3, 0)]
SIBS = [(0, 3), (1, 0), (2, 1)]
assert [H[l][i] for l, i in SIBS] == [short(x) for _, x in PATH]
assert ONPATH == [(l, i) for l in range(len(ROWS)) for i in range(len(ROWS[l])) if ROWS[l][i] != EDIT_ROWS[l][i]]
assert len(PATH) == 3 and len(TXS) == 8  # the two captions that spell out "three" and "eight"
ALL = [(l, i) for l in range(4) for i in range(8 >> l)]

figs = {}

# ---------- 1 cover ----------
ys = [190, 138, 86, 34]
body = [all_edges(ys)]
for l, i in ALL:
    st = "lit" if (l, i) in ONPATH else "sib" if (l, i) in SIBS else "off"
    body.append(g("pop", 0.2 + 0.25 * l if (l, i) not in SIBS else 1.4 + 0.2 * l, box(nx(l, i), ys[l], H[l][i], st)))
body.append(leaf_labels(ys, NAMES))
body.append(cap("One item, three hashes.", 2.2, y=268))
figs["Cover"] = "\n".join(body)

# ---------- 2 the puzzle ----------
t_pay, t_many, t_store, t_head, t_check = (T(2, "Alice pays", 0.3), T(2, "many others", 2.2), T(2, "does not store", 4.5),
                                           T(2, "short summary", 6), T(2, "Can it check", 8))
listing = [g("fade", 0.1, rect(8, 24, 204, 232, P, 12, MID) + txt(110, 16, "one block", 13, MUT))]
for i, t in enumerate(TXS):
    y = 34 + i * 24
    listing.append(g("fade", 0.2 + 0.08 * i, rect(16, y, 188, 20, MID, 4) + txt(24, y + 15, t, 12, LW, "start")))
listing.append(g("fade", t_pay, rect(16, 34 + MINE * 24, 188, 20, LIME, 4) + txt(24, 49 + MINE * 24, TXS[MINE], 12, G, "start", weight=600)))
listing.append(g("fade", t_many, txt(110, 244, "... and many more", 13, LW)))
phone = rect(232, 24, 120, 232, P, 20, LW, 3) + rect(274, 32, 36, 6, MID, 3) + txt(292, 16, "Bob's phone", 13, LW, weight=600)
figs["BobPhone"] = "\n".join(listing + [
    g("fade", 0.3, phone),
    g("fade", t_store, txt(292, 76, "no full block", 13, CORAL, weight=600)),
    g("drop", t_head, g("fade", t_head, rect(242, 96, 100, 56, LIME, 8) + txt(292, 118, "header", 13, G, weight=600)
                         + txt(292, 140, H[3][0] + "...", 13, G, code=True, weight=600))),
    g("pop", t_check, txt(292, 214, "?", 46, CORAL, weight=600)),
    cap("Check it without the whole block?", t_check + 0.3),
])

# ---------- 4 pairs ----------
t_fp, t_join, t_pair, t_last = T(4, "First fingerprint", 2), T(4, "join two", 4), T(4, "pair by pair", 6), T(4, "one is left", 8)
px4 = [54, 138, 222, 306]
m1 = [(px4[0] + px4[1]) / 2, (px4[2] + px4[3]) / 2]
mtop = (m1[0] + m1[1]) / 2
body = []
for i, x in enumerate(px4):
    body.append(g("up", 0.2 + 0.12 * i, rect(x - 32, 210, 64, 40, LW, 6) + txt(x, 235, NAMES[i], 14, G, weight=600)))
    body.append(move(t_fp, t_fp + 0.1 + 0.15 * i, 0, 60, box(x, 150, H[0][i], "on", 56, 30, 14)))
    body.append(g("fade", t_fp + 0.3, line(x, 180, x, 210)))
for j, x in enumerate(m1):
    d = t_join + j * (t_pair - t_join)
    body.append(drawn(f"M{px4[2 * j]:g} 150 L{x:g} 120 L{px4[2 * j + 1]:g} 150", d, LW))
    body.append(move(d + 0.3, d + 0.4, 0, 30, box(x, 90, H[1][j], "on", 56, 30, 14)))
    body.append(g("fade", d + 0.5, txt(x, 82, f"hash({H[0][2 * j]} + {H[0][2 * j + 1]})", 12, MUT, code=True)))
body.append(drawn(f"M{m1[0]:g} 68 L{mtop:g} 56 L{m1[1]:g} 68", t_last, LIME))
body.append(move(t_last + 0.2, t_last + 0.3, 0, 30, box(mtop, 22, H[2][0], "lit", 64, 32, 15)))
body.append(cap("A knockout, pair by pair.", t_last + 0.8))
figs["PairsUp"] = "\n".join(body)

# ---------- 5 one root ----------
t_root, t_three, t_head, t_32, t_any = (T(5, "Merkle root", 1), T(5, "eight payments", 3), T(5, "block header", 5),
                                         T(5, "thirty two", 7), T(5, "Change any", 9))
ys = [204, 158, 112, 66]
body = [g("fade", 0.2, all_edges(ys))]
for i in range(8):
    body.append(g("pop", 0.3 + 0.06 * i, box(lx(i), ys[0], H[0][i])))
body.append(leaf_labels(ys, NAMES, 0.3))
for l in (1, 2, 3):
    d = t_three + 0.4 + 0.8 * (l - 1)
    for i in range(8 >> l):
        body.append(g("pop", d, box(nx(l, i), ys[l], H[l][i], "lit" if l == 3 else "on")))
body.append(g("fade", t_head, rect(62, 6, 236, 40, P, 10, LIME) + txt(76, 31, "block header", 13, MUT, "start")
              + txt(284, 31, "root " + H[3][0] + "...", 13, LIME, "end", True, 600) + line(180, 46, 180, 66, LIME, 3)))
body.append(g("pop", t_32, txt(346, 66, f"{len(TOP)} bytes", 13, LW, "end", weight=600)))
body.append(cap("Any change shows up here.", t_any, y=278))
figs["OneRoot"] = "\n".join(body)

# ---------- 6 edit one ----------
t_edit, t_fp, t_par, t_next, t_root, t_only, t_head = (T(6, "changes one", 1), T(6, "fingerprint changes", 3), T(6, "its parent", 4.5),
                                                       T(6, "next parent", 5.5), T(6, "finally the root", 6.5),
                                                       T(6, "Only the", 8), T(6, "no longer", 10))
ys = [190, 144, 98, 52]
body = [all_edges(ys)]
for l, i in ALL:
    body.append(box(nx(l, i), ys[l], H[l][i], "off" if (l, i) not in ONPATH else "on"))
for (l, i), d in zip(ONPATH, (t_fp, t_par, t_next, t_root)):
    if l:
        body.append(g("fade", d, edges(ys, l, i, MID) + line(nx(l, i), ys[l] + 26, nx(l - 1, ONPATH[l - 1][1]), ys[l - 1], CORAL, 3.5)))
        body.append("".join(box(nx(l - 1, c), ys[l - 1], H[l - 1][c], "off") for c in (2 * i, 2 * i + 1) if (l - 1, c) not in ONPATH))
        pl, pi = ONPATH[l - 1]
        body.append(g("fade", d, box(nx(pl, pi), ys[pl], E[pl][pi], "bad")))
    body.append(g("fade", d, g("shake", d, box(nx(l, i), ys[l], E[l][i], "bad"))))
body.append(leaf_labels(ys, NAMES, 0.1))
body.append(during(0.2, t_edit, pill(62, 242, 160, 26, TXS[MINE], P, LW, LW)))
body.append(g("fade", t_edit + 0.35, pill(62, 242, 160, 26, EDITED, CORAL, CORAL, INK)))
body.append(g("fade", t_edit, line(lx(MINE), 233, lx(MINE), 242, CORAL)))
body.append(g("fade", t_only, txt(346, 260, f"{len(ONPATH)} of {len(ALL)} change", 13, LW, "end", weight=600)))
body.append(g("fade", 0.3, rect(8, 6, 344, 34, P, 10, MID) + txt(22, 28, "header says " + H[3][0], 13, LIME, "start", True, 600)))
body.append(g("fade", t_head, txt(338, 28, "\u2717 now " + E[3][0], 13, CORAL, "end", True, 600)))
body.append(cap("The new root does not match.", t_head + 0.5, y=290, color=CORAL))
figs["EditOne"] = "\n".join(body)

# ---------- 7 the proof ----------
t_third, t_with, t_one, t_two, t_three, t_sib, t_rest = (T(7, "the third", 1), T(7, "three hashes", 3.5), T(7, "Its neighbour", 5),
                                                         T(7, "neighbouring pair", 6), T(7, "other half", 7), T(7, "siblings", 8.5),
                                                         T(7, "Everything else", 10))
ys = [168, 122, 76, 30]
body = [all_edges(ys)]
rest = []
for l, i in ALL:
    if (l, i) not in SIBS and (l, i) != (0, MINE):
        rest.append(box(nx(l, i), ys[l], H[l][i]))
body.append(g("gone", t_rest, "".join(rest)))
for l, i in [(0, MINE)] + SIBS:
    body.append(box(nx(l, i), ys[l], H[l][i]))
body.append(g("pop", t_third, box(lx(MINE), ys[0], H[0][MINE], "lit")))
for k, ((l, i), d) in enumerate(zip(SIBS, (t_one, t_two, t_three))):
    body.append(g("pop", d, box(nx(l, i), ys[l], H[l][i], "sib")))
    body.append(g("pop", d, f'<circle cx="{nx(l, i) + 22:g}" cy="{ys[l] - 2}" r="10" fill="{LIME}"/>' + txt(nx(l, i) + 22, ys[l] + 2.5, str(k + 1), 13, G, weight=600)))
body.append(leaf_labels(ys, NAMES, 0.1))
body.append(g("fade", t_third, txt(lx(MINE), 227, "Bob's", 13, LIME, weight=600)))
body.append(g("fade", t_with, rect(8, 236, 344, 32, P, 10, LIME) + txt(20, 257, "proof", 13, MUT, "start")))
for k, ((l, i), d) in enumerate(zip(SIBS, (t_one, t_two, t_three))):
    x = 96 + 78 * k
    body.append(move(d, d + 0.25, nx(l, i) - (x + 30), ys[l] - 241, rect(x, 241, 60, 22, P, 5, LIME) + txt(x + 30, 257, H[l][i], 13, LIME, code=True, weight=600)))
body.append(cap("Three hashes, not eight items.", t_rest + 0.3, y=288))
figs["SiblingProof"] = "\n".join(body)

# ---------- 8 the climb ----------
t_hash, t_first, t_next, t_last, t_eq, t_list = (T(8, "hashes the payment", 1), T(8, "first sibling", 3), T(8, "next sibling", 5),
                                                  T(8, "last one", 7), T(8, "result equals", 9), T(8, "is in the list", 11))
steps = [H[0][MINE], H[1][1], H[2][0], H[3][0]]
AX, BX, RX = 66, 162, 300


def chip(cx, y, s, kind):
    st = dict(run=(LW, G, None), sib=(P, LIME, LIME), top=(LIME, G, None))[kind]
    return rect(cx - 34, y, 68, 30, st[0], 6, st[2], 2.5) + txt(cx, y + 20, s, 14, st[1], code=True, weight=600)


body = [g("fade", 0.2, pill(8, 8, 170, 30, TXS[MINE], P, LW, LW)),
        g("fade", t_hash, drawn("M178 23 H256 m-8 -6 l8 6 l-8 6", t_hash, MUT) + txt(217, 17, "hash", 12, MUT)),
        move(t_hash + 0.3, t_hash + 0.4, -60, 0, chip(RX, 8, steps[0], "run"))]
prev_y = 8
for k, ((side, sib), d) in enumerate(zip(PATH, (t_first, t_next, t_last))):
    y = 58 + 50 * k
    run_x, sib_x = (AX, BX) if side == "right" else (BX, AX)
    body.append(move(d, d + 0.15, RX - run_x, prev_y - y, chip(run_x, y, steps[k], "run")))
    body.append(move(d + 0.45, d + 0.55, (-50 if sib_x == AX else 50), 0, chip(sib_x, y, short(sib), "sib")))
    body.append(g("fade", d + 0.9, txt((AX + BX) / 2, y + 21, "+", 18, LW) + drawn(f"M204 {y + 15} H256 m-8 -6 l8 6 l-8 6", d + 0.9, MUT)
                  + txt(230, y + 9, "hash", 12, MUT)))
    body.append(g("fade", d + 1.2, chip(RX, y, steps[k + 1], "top" if k == 2 else "run")))
    body.append(g("fade", d + 0.55, txt(sib_x, y + 44, "sibling on the " + side, 12, LIME)))
    prev_y = y
body.append(g("fade", t_eq, rect(8, 224, 344, 34, P, 10, LIME) + txt(22, 246, "header root " + H[3][0], 14, LIME, "start", True, 600)))
body.append(g("pop", t_eq + 0.8, txt(338, 247, "\u2713 match", 15, LIME, "end", weight=600)))
body.append(cap("The payment is in the list.", t_list, y=286))
figs["ClimbWalk"] = "\n".join(body)

# ---------- 9 doubling ----------
t_halve, t_8, t_1k, t_1m, t_size, t_all = (T(9, "Each level", 0.3), T(9, "Eight items", 2), T(9, "A thousand", 4), T(9, "A million need", 6),
                                           T(9, "That proof", 8), T(9, "million fingerprints", 10))
body = [g("fade", 0.2, txt(14, 18, "items", 13, MUT, "start") + txt(346, 18, "hashes in one proof", 13, MUT, "end"))]
for row, (n, d) in enumerate(((8, t_8), (1024, t_1k), (1_000_000, t_1m))):
    k = SIZES[n][0]
    y = 46 + 46 * row
    body.append(g("fade", d, txt(14, y + 5, f"{n:,}", 15, LW, "start", weight=600)))
    body.append("".join(g("pop", d + 0.2 + 0.04 * i, f'<circle cx="{112 + 10.4 * i:g}" cy="{y}" r="4.6" fill="{LIME}"/>') for i in range(k)))
    body.append(g("fade", d + 0.3 + 0.04 * k, txt(346, y + 5, str(k), 17, LIME, "end", weight=600)))
body.append(g("fade", t_size, txt(14, 190, f"proof: {SIZES[1_000_000][1]:,} bytes", 13, LW, "start", weight=600)))
body.append(g("grow", t_size + 0.2, rect(14, 198, 3, 16, LIME, 1)))
body.append(g("fade", t_all, txt(14, 238, f"all hashes: {ALL_BYTES:,} bytes", 13, LW, "start", weight=600)))
body.append(g("grow", t_all + 0.2, rect(14, 246, 332, 16, CORAL, 4)))
body.append(cap("Double the list, add one.", t_all + 1.0, y=290))
figs["Doubling"] = "\n".join(body)

# ---------- 10 light client ----------
t_only, t_80, t_year, t_ask, t_spv = (T(10, "stores only", 1), T(10, "eighty bytes", 4), T(10, "about four", 6), T(10, "asks a full", 8), T(10, "simplified payment", 10))
body = [g("fade", 0.2, txt(76, 16, "full node", 13, LW, weight=600) + txt(284, 16, "light client", 13, LW, weight=600)),
        g("fade", 0.3, rect(226, 26, 116, 186, P, 16, LW, 3))]
for k in range(4):
    y = 30 + 46 * k
    body.append(g("up", 0.3 + 0.12 * k, rect(24, y, 104, 40, MID, 6) + rect(24, y, 104, 11, LIME, 4) + txt(76, y + 30, "transactions", 12, MUT)))
for k in range(4):
    y = 44 + 30 * k
    body.append(move(t_only + 0.25 * k, t_only + 0.25 * k + 0.1, -212, (30 + 46 * k) - y, rect(248, y, 72, 12, LIME, 4)))
body.append(g("fade", t_80, txt(284, 180, f"{HEADER} bytes each", 13, LIME, weight=600)))
body.append(g("fade", t_year, txt(284, 200, f"{YEAR / 1e6:.1f} MB a year", 13, LW, weight=600)))
body.append(g("fade", t_ask, drawn("M220 66 H136 m8 -6 l-8 6 l8 6", t_ask, LW) + txt(178, 58, "proof?", 13, LW, weight=600)))
body.append(g("fade", t_ask + 0.9, txt(178, 108, "a few hashes", 13, LIME, weight=600)
              + drawn("M136 118 H220 m-8 -6 l8 6 l-8 6", t_ask + 0.9, LIME)))
body.append(g("fade", t_spv, pill(20, 230, 320, 30, "simplified payment verification", P, LIME, LIME, 14)))
body.append(cap("The phone stays small.", t_spv + 0.6, y=286))
figs["LightClient"] = "\n".join(body)

# ---------- 11 included is not valid ----------
t_in, t_coins, t_trust, t_more, t_att, t_fool = (T(11, "in that block", 1), T(11, "cannot check", 3), T(11, "full nodes did", 5),
                                                  T(11, "more blocks", 6.5), T(11, "attackers control", 9), T(11, "be fooled", 11))


def blk(x, y, s, fill=MID, ink=LW, stroke=None, fs=13):
    return rect(x, y, 74, 44, fill, 8, stroke) + txt(x + 37, y + 27, s, fs, ink, weight=600)


body = [g("fade", t_in, rect(8, 14, 344, 34, P, 10, LIME) + txt(22, 36, "\u2713 the payment is in this block", 14, LIME, "start", weight=600)),
        g("fade", t_coins, rect(8, 56, 344, 34, P, 10, CORAL) + txt(22, 78, "? did Alice have the coins", 14, CORAL, "start", weight=600)),
        g("fade", t_trust, txt(180, 112, "full nodes checked that", 13, LW)),
        g("up", 0.3, blk(8, 130, "this block", LIME, G, fs=12))]
for k in range(3):
    x = 98 + 84 * k
    body.append(g("fade", t_more + 0.4 * k, line(x - 10, 152, x, 152, LW, 3)))
    body.append(g("slide2", t_more + 0.4 * k, g("fade", t_more + 0.4 * k, blk(x, 130, f"+{k + 1}"))))
body.append(g("fade", t_more + 1.0, txt(220, 196, "blocks built on top", 13, MUT)))
body.append(g("fade", t_att, rect(8, 212, 344, 46, P, 10, CORAL) + txt(20, 240, "attackers in control", 14, CORAL, "start", weight=600)))
body.append(g("pop", t_fool, txt(340, 240, "can fool it", 14, CORAL, "end", weight=600)))
body.append(cap("Included is not the same as valid.", t_fool + 0.5, y=286))
figs["NotValid"] = "\n".join(body)

# ---------- 12 a lonely hash, 13 two lists ----------
ys = [208, 154, 100, 46]


def six_tree(d):
    """The part of the six item tree that both cards share: every node, in slots 0 to 5 of 8."""
    out = []
    for i in range(6):
        out.append(g("fade", d(0, i), box(lx(i), ys[0], ROWS6[0][i])))
        out.append(g("fade", d(0, i), txt(lx(i), ys[0] + 43, f"tx{i + 1}", 12, MUT)))
    for i in range(3):
        out.append(g("fade", d(1, i), edges(ys, 1, i)) + g("pop", d(1, i), box(nx(1, i), ys[1], ROWS6[1][i])))
    for i in range(2):
        out.append(g("fade", d(2, i), edges(ys, 2, i)) + g("pop", d(2, i), box(nx(2, i), ys[2], ROWS6[2][i])))
    out.append(g("fade", d(3, 0), edges(ys, 3, 0)) + g("pop", d(3, 0), box(nx(3, 0), ys[3], ROWS6[3][0], "lit")))
    return out


t_odd, t_copy, t_six, t_three, t_third = (T(12, "odd number", 1), T(12, "copy of itself", 3), T(12, "Six payments", 5),
                                           T(12, "Those make", 7), T(12, "third is copied", 8.5))
when = {0: lambda i: 0.2 + 0.07 * i, 1: lambda i: max(t_six, 0.9) + 0.35 * i, 2: lambda i: t_third + 0.3, 3: lambda i: t_third + 0.8}
body = six_tree(lambda l, i: when[l](i))
body.append(move(t_third - 0.6, t_third - 0.4, nx(1, 2) - nx(1, 3), 0, box(nx(1, 3), ys[1], ROWS6[1][2], "ghost")))
body.append(g("fade", t_third, txt(nx(1, 3), ys[1] - 8, "copy", 13, CORAL, weight=600)))
body.append(g("fade", t_odd, txt(180, 20, "odd row: the last hash pairs with itself", 13, LW, weight=600)))
body.append(cap("It looks harmless.", T(12, "looks harmless", 10), y=288))
figs["LonelyHash"] = "\n".join(body)

t_rep, t_long, t_same, t_blockhash, t_rej, t_refuse, t_core = (T(13, "repeat the", 1.5), T(13, "list is longer", 4), T(13, "root is identical", 5.5),
                                                              T(13, "block hash", 7), T(13, "A node that", 8.5), T(13, "refuse the real", 11),
                                                              T(13, "Bitcoin Core", 13))
body = six_tree(lambda l, i: 0.1)
body.append(during(0.1, t_rep, box(nx(1, 3), ys[1], ROWS6[1][2], "ghost")))
for i, src in ((6, 4), (7, 5)):
    body.append(move(t_rep + 0.2 * (i - 6), t_rep + 0.2 * (i - 6) + 0.3, lx(src) - lx(i), -22, box(lx(i), ys[0], ROWS8[0][i], "bad")))
    body.append(g("fade", t_rep + 0.9, txt(lx(i), ys[0] + 43, f"tx{src + 1}", 12, CORAL, weight=600)))
body.append(g("fade", t_rep + 0.6, edges(ys, 1, 3)) + g("fade", t_rep + 0.9, box(nx(1, 3), ys[1], ROWS8[1][3], "bad")))
body.append(g("fade", 0.2, txt(346, 20, "CVE-2012-2459", 13, MUT, "end", True)))
body.append(g("fade", t_long, txt(14, 20, f"{len(SIX) + 2} items, not {len(SIX)}", 14, CORAL, "start", weight=600)))
body.append(g("pop", t_same, rect(nx(3, 0) - 32, ys[3] - 7, 64, 40, "none", 10, LW, 3)))
body.append(g("fade", t_same, txt(nx(3, 0) + 42, ys[3] + 10, "same root,", 13, LW, "start", weight=600)))
body.append(g("fade", t_blockhash, txt(nx(3, 0) + 42, ys[3] + 27, "same block hash", 13, LW, "start", weight=600)))
body.append(during(t_rej, t_core, rect(8, 260, 344, 32, P, 10, CORAL) + txt(20, 281, "\u2717 bad copy rejected", 13, CORAL, "start", weight=600)))
body.append(during(t_refuse, t_core, txt(340, 281, "real block refused", 13, CORAL, "end", weight=600)))
body.append(g("fade", t_core + 0.35, rect(8, 260, 344, 32, P, 10, LIME) + txt(180, 281, "Core flags the identical pair", 14, LIME, weight=600)))
body.append(g("pop", t_core + 0.5, rect(nx(1, 2) - 24, ys[1] - 5, nx(1, 3) - nx(1, 2) + 48, 36, "none", 8, LIME, 3)))
figs["TwinLists"] = "\n".join(body)

# ---------- 14 an inner node posing as an item ----------
t_glue, t_parent, t_fake, t_short, t_tag = (T(14, "glued together", 0.5), T(14, "Hash them", 3), T(14, "passed off", 5.5),
                                             T(14, "shorter proof", 7), T(14, "tagging", 9))
cx4 = [48, 136, 224, 312]
mid = [92, 268]
body = [g("fade", 0.1, "".join(line(mid[j], 82, cx4[2 * j + c], 118) for j in (0, 1) for c in (0, 1)) + line(180, 40, mid[0], 56) + line(180, 40, mid[1], 56)),
        g("fade", 0.2, box(180, 14, H[2][0], "on", 56, 26, 13) + "".join(box(mid[j], 56, H[1][j], "on", 56, 26, 13) for j in (0, 1))
          + "".join(box(cx4[i], 118, H[0][i], "on", 56, 26, 13) + txt(cx4[i], 160, NAMES[i], 12, MUT) for i in range(4)))]
for i, x in ((0, 62), (1, 122)):
    body.append(move(t_glue, t_glue + 0.2 + 0.2 * i, cx4[i] - x, 118 - 184, rect(x - 29, 184, 58, 28, CORAL, 4) + txt(x, 203, H[0][i], 13, INK, code=True, weight=600)))
body.append(g("fade", t_glue + 1.0, txt(92, 230, f"{len(ROWS[0][0] + ROWS[0][1])} bytes of data?", 13, CORAL, weight=600)))
body.append(g("fade", t_parent, drawn("M152 198 C200 196 196 100 124 74 m12 -2 l-12 2 l7 10", t_parent, CORAL, 3)))
body.append(g("pop", t_parent + 0.8, box(mid[0], 56, H[1][0], "bad", 56, 26, 13)))
body.append(g("fade", t_fake, txt(238, 196, "poses as an item", 14, CORAL, weight=600)))
body.append(g("pop", t_short, txt(238, 220, "proof skips a level", 13, LW, weight=600)))
body.append(g("fade", t_tag, rect(8, 240, 344, 50, P, 10, LIME) + txt(24, 262, "item:  hash(00 + data)", 14, LIME, "start", True, 600)
              + txt(24, 282, "node:  hash(01 + left + right)", 14, LIME, "start", True, 600)))
figs["PosingNode"] = "\n".join(body)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
