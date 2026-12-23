"""Generate the sd-node-p2p short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-node-p2p/figures.py src/components/shorts/figures/sd-node-p2p
Every count, hop, score and range comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py
checks against real runs. Animation timings come from the narration's word timings in
public/shorts/sd-node-p2p/audio/manifest.json; without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-node-p2p"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402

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


# ---------- checked numbers ----------
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


SPREAD, CATCH, STATE = read("spread.out"), read("catchup.out"), read("statesync.out")
SCORE, ECL, WALK = read("scoring.out"), read("eclipse.out"), read("walk.out")
FL = find(SPREAD, r"flood copies ([\d.]+) sends (\d+) upload_kb (\d+) hops99 (\d+)")[0]
ME = find(SPREAD, r"mesh copies ([\d.]+) sends (\d+) upload_kb (\d+) hops99 (\d+)")[0]
F_COPIES, M_COPIES = str(round(float(FL[0]))), str(round(float(ME[0])))
F_UP, M_UP = f"{int(FL[2]) / 1000:.1f} MB", f"{int(ME[2]) / 1000:.1f} MB"
F_HOPS, M_HOPS = FL[3], ME[3]
MREACH = [int(n) for _, n in find(SPREAD, r"mesh hop (\d+) reached (\d+)")]
NODES, PEERS, KB = find(SPREAD, r"toy nodes (\d+) peers (\d+) block_kb (\d+)")[0]
SILENT = find(SPREAD, r"victim silent_mesh_peers (\d+) .*")[0][0]
RANGES = [(int(a), int(b), who, ok) for a, b, who, ok in find(CATCH, r"range (\d+) (\d+) (\w+) (\w+)")]
ROOTHEX = find(STATE, r"root (\w+)")[0][0]
SC = dict((k, [float(x) for x in find(SCORE, k + r" ([-\d. ]+)")[0][0].split()]) for k in ("honest", "slow", "spammy"))
PRUNE, IGNORE = (float(x) for x in find(SCORE, r"prune_below (-?\d+) ignore_below (-?\d+)")[0])
ONE_IN = find(ECL, r"random all_mallory [\d.]+ one_in (\d+)")[0][0]
MOST = int(find(ECL, r"one_per_group most_mallory (\d+)")[0][0])
BOOT0, BOOT1, BOOT2 = find(WALK, r"boot (\d+) after_one (\d+) after_two (\d+)")[0]
DIAL, HEAD, PIVOT, SINCE, FWD = find(WALK, r"dial (\d+) head (\d+) pivot (\d+) since (\d+) requests 1 forwards (\d+)")[0]
assert (F_COPIES, M_COPIES, F_HOPS, M_HOPS) == ("49", "7", "3", "5")
assert [r[3] for r in RANGES] == ["fits", "breaks", "fits", "fits", "fits"]


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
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


def seg(a, b, color=LW, w=2.5, dash=False):
    return line(f"M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}", color, w, dash)


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def peer(p, r=13, fill=MID, stroke=LW):
    return circle(p[0], p[1], r, fill, stroke, 2)


def blk(x, y, s=12, fill=LIME):
    """The new block: a small square, the same on every card."""
    return rect(x - s / 2, y - s / 2, s, s, fill, 3, G, 1.5)


def fly(t, src, dst, shape=None, hide_before=True):
    """A block leaves src at t and lands on dst."""
    shape = shape or blk(dst[0], dst[1])
    inner = move(t, src[0] - dst[0], src[1] - dst[1], shape)
    return g("fade", max(t - 0.05, 0), inner) if hide_before else inner


def me(p, label="you", r=22):
    return circle(p[0], p[1], r, LW) + txt(p[0], p[1] + 5, label, 13, G, weight=600)


def ring(c, rx, ry, n, turn=0.0):
    return [(c[0] + rx * math.cos(2 * math.pi * (i + turn) / n), c[1] + ry * math.sin(2 * math.pi * (i + turn) / n)) for i in range(n)]


def join(*parts):
    return "\n".join(parts)


figs = {}
C = (180, 128)
NEAR = ring(C, 108, 88, 8, 0.5)          # the eight peers every network card shares

# ---------- 1 cover ----------
far = ring(C, 158, 112, 12, 0.0)
parts = [g("fade", 0.1, "".join(seg(C, p, LW, 2) for p in NEAR))]
parts.append(g("fade", 0.2, "".join(seg(NEAR[i], far[j], MID, 2) for i, j in
             [(0, 0), (0, 1), (1, 3), (2, 4), (3, 6), (4, 6), (5, 8), (6, 9), (7, 11)])))
parts.append(g("fade", 0.3, "".join(peer(p, 8) for p in far)))
for i, p in enumerate(NEAR):
    parts.append(g("pop", 0.3 + 0.05 * i, peer(p, 14, CORAL if i == 6 else MID, CORAL if i == 6 else LW)))
parts.append(g("pop", 0.2, me(C, "node", 27)))
for i, p in enumerate(NEAR):
    if i != 6:
        parts.append(fly(1.0 + 0.07 * i, C, (p[0], p[1]), blk(p[0], p[1], 13)))
parts.append(cap("gossip, catch up, stay safe", 1.9, y=280))
figs["Cover"] = join(*parts)

# ---------- 2 the new node ----------
t_fresh, t_none, t_out, t_mal, t_how = (T(2, "a fresh machine", 0.8), T(2, "holds no blocks", 2.4), T(2, "strangers are passing", 4.4),
                                        T(2, "Mallory", 7.0), T(2, "How does", 8.4))
A = (62, 130)
crowd = [(214, 46), (300, 62), (254, 128), (330, 140), (210, 196), (300, 214)]
links = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (2, 4), (4, 5), (3, 5), (2, 5)]
parts = [g("up", t_fresh, me(A, "Alice", 30)),
         g("fade", t_none, pill(10, 172, 104, 28, "0 blocks", P, MUT, LW) + pill(10, 206, 104, 28, "0 peers", P, MUT, LW)),
         g("fade", t_out, "".join(seg(crowd[a], crowd[b], MID, 2.5) for a, b in links))]
for i, p in enumerate(crowd):
    parts.append(g("pop", t_out + 0.1 * i, peer(p, 15)))
for k, (a, b) in enumerate([(0, 2), (2, 3), (2, 4), (1, 3), (4, 5)]):
    parts.append(fly(t_out + 0.7 + 0.22 * k, crowd[a], crowd[b]))
parts += [g("pop", t_mal, circle(crowd[3][0], crowd[3][1], 17, CORAL) + txt(crowd[3][0], crowd[3][1] + 5, "M", 14, INK, weight=600)
            + txt(318, 176, "Mallory", 13, CORAL, weight=600)),
          g("pop", t_how, circle(140, 130, 17, P, LIME) + txt(140, 137, "?", 20, LIME, weight=600)),
          cap("how does it join safely?", t_how + 0.4, y=278)]
figs["LonelyNode"] = join(*parts)

# ---------- 3 requirements ----------
t_news, t_missed, t_liars, t_first = (T(3, "hear new blocks", 0.8), T(3, "fetch what it missed", 3.4),
                                      T(3, "survive liars", 6.0), T(3, "Safety comes first", 7.6))
rows = [(16, t_news, "hear news fast", "new blocks and transactions"),
        (96, t_missed, "fetch what it missed", "old blocks and state"),
        (176, t_liars, "survive liars", "every peer is a stranger")]
parts = []
for y, t, head, sub in rows:
    parts.append(g("up", t, rect(14, y, 332, 66, P, 12, LW) + txt(78, y + 29, head, 16, LW, "start", weight=600)
                   + txt(78, y + 50, sub, 13, MUT, "start")))
parts += [fly(t_news + 0.5, (26, 49), (62, 49), blk(62, 49, 16)) + g("fade", t_news + 0.5, line("M28 49 H48", LIME, 3)),
          g("pop", t_missed + 0.4, blk(46, 135, 14, LW) + blk(46, 119, 14, LW) + blk(46, 151, 14, LW)),
          g("pop", t_liars + 0.3, line("M46 192 L64 199 V212 C64 222 56 229 46 233 C36 229 28 222 28 212 V199 Z", LIME, 3)),
          g("fade", t_first, rect(14, 176, 332, 66, "none", 12, LIME, 4)),
          g("pop", t_first + 0.2, pill(278, 164, 60, 26, "first", LIME, LIME, G, 13)),
          cap("safety, then speed, then bandwidth", t_first + 1.2, y=276)]
figs["ThreeNeeds"] = join(*parts)

# ---------- 4 estimates ----------
t_made, t_nodes, t_each, t_block, t_every, t_copies = (T(4, "made up", 0.6), T(4, "a thousand nodes", 2.6), T(4, "fifty others", 4.4),
                                                       T(4, "weighs", 6.2), T(4, "Every node needs", 8.0), T(4, "How many copies", 9.4))
parts = [g("fade", t_made, pill(96, 8, 168, 28, "made-up numbers", P, MUT, MUT))]
dots = [(26 + 13 * c, 66 + 13 * r) for r in range(10) for c in range(10)]
parts.append(g("fade", t_nodes, "".join(circle(x, y, 4, MID, LW, 1) for x, y in dots)
               + txt(84, 206, f"{int(NODES):,} nodes", 16, LW, weight=600) + txt(84, 224, "one dot is ten", 12, MUT)))
H = (266, 112)
spokes = ring(H, 68, 54, 14, 0.5)
parts.append(g("fade", t_each, "".join(seg(H, p, LW, 1.5) for p in spokes) + "".join(circle(p[0], p[1], 5, MID, LW, 1.5) for p in spokes)
               + circle(H[0], H[1], 13, LW) + txt(266, 190, f"{PEERS} connections each", 14, LW, weight=600)))
parts += [g("pop", t_block, blk(266, 112, 30) ),
          g("fade", t_block + 0.2, txt(266, 210, f"block: {KB} KB", 15, LIME, weight=600)),
          g("fade", t_every, "".join(circle(x, y, 4, LIME) for x, y in dots)),
          g("pop", t_copies, pill(96, 240, 168, 36, "how many copies?", P, LIME, LIME, 15))]
figs["ToyNetwork"] = join(*parts)

# ---------- 5 flooding ----------
t_send, t_except, t_same, t_easy, t_hops = (T(5, "sends each new block", 1.2), T(5, "except the one", 3.4),
                                            T(5, "Each peer does the same", 5.0), T(5, "easy to build", 7.0), T(5, "ninety nine", 9.0))
src = NEAR[3]
others = [i for i in range(8) if i != 3]
parts = [g("fade", 0.1, "".join(seg(C, p, MID, 3) for p in NEAR) + "".join(seg(NEAR[i], NEAR[j], MID, 2)
           for i in range(8) for j in range(i + 1, 8) if (j - i) % 8 in (2, 3, 5, 6)))]
parts += [g("pop", 0.1 + 0.04 * i, peer(p, 15)) for i, p in enumerate(NEAR)]
parts.append(g("pop", 0.1, me(C, "node", 24)))
parts.append(g("fade", 0.3, blk(src[0], src[1])))
parts.append(fly(t_send - 0.6, src, (C[0], C[1] - 33)))
for k, i in enumerate(others):
    parts.append(fly(t_send + 0.5 + 0.05 * k, C, (NEAR[i][0], NEAR[i][1])))
parts.append(g("pop", t_except, pill(4, 190, 74, 26, "not back", P, MUT, MUT, 12)))
for k, (i, j) in enumerate([(0, 2), (1, 7), (2, 5), (4, 1), (5, 7), (6, 0), (7, 4)]):
    dst = (NEAR[j][0] + 13, NEAR[j][1] + 11)
    parts.append(fly(t_same + 0.12 * k, NEAR[i], dst))
parts += [g("fade", t_easy, txt(180, 250, "simple, sturdy, few hops", 14, LW)),
          cap(f"toy model: 99% of nodes in {F_HOPS} hops", t_hops + 0.4, y=280)]
figs["SendEverywhere"] = join(*parts)

# ---------- 6 the copies pile up ----------
t_watch, t_arrive, t_recv, t_send, t_up, t_tx = (T(6, "Watch Bob's", 0.4), T(6, "Copy after copy", 1.6), T(6, "about forty nine", 5.0),
                                                 T(6, "sends forty nine", 7.0), T(6, "megabytes", 9.0), T(6, "Transactions", 11.4))
B = (112, 122)
around = ring(B, 92, 84, 10, 0.0)
parts = [g("fade", 0.1, "".join(seg(B, p, MID, 3) for p in around) + "".join(peer(p, 11) for p in around)),
         g("pop", t_watch, me(B, "Bob", 27))]
n = len(around)
for k, p in enumerate(around):
    t = t_arrive + 0.3 * k
    land = (B[0] + 40 * math.cos(2 * math.pi * k / n), B[1] + 40 * math.sin(2 * math.pi * k / n))
    parts.append(fly(t, p, land, blk(land[0], land[1], 13)))
counts = [("1", t_arrive + 0.3), ("8", t_arrive + 1.4), ("21", t_arrive + 2.3)]
box = rect(236, 18, 116, 82, P, 12, LW) + txt(294, 42, "copies in", 13, MUT)
parts.append(g("fade", t_arrive, box))
for (v, t), (_, t2) in zip(counts, counts[1:] + [("", t_recv)]):
    parts.append(during(t, t2, txt(294, 84, v, 30, LW, weight=600)))
parts += [g("pop", t_recv, txt(294, 84, F_COPIES, 32, CORAL, weight=600)),
          g("up", t_send, rect(236, 110, 116, 66, P, 12, CORAL) + txt(294, 134, "copies out", 13, MUT)
            + txt(294, 164, F_COPIES, 24, CORAL, weight=600)),
          g("up", t_up, rect(236, 186, 116, 52, CORAL, 12) + txt(294, 208, F_UP, 18, INK, weight=600)
            + txt(294, 228, "upload, one block", 12, INK)),
          g("fade", t_tx, txt(14, 250, "transactions would flood the same way", 14, LW, "start")),
          cap("most copies are wasted", t_tx + 1.0, y=282, color=CORAL)]
figs["CopyPile"] = join(*parts)

# ---------- 8 the mesh ----------
t_keep, t_few, t_eight, t_once, t_gossip, t_seven, t_five = (
    T(8, "Keep the connections", 0.6), T(8, "only a few", 2.4), T(8, "eight", 4.2), T(8, "passes a block on once", 6.2),
    T(8, "This is gossip", 8.0), T(8, "seven copies", 10.4), T(8, "five hops", 12.4))
M = (180, 128)
m1 = ring(M, 66, 52, 8, 0.5)
m2 = ring(M, 116, 84, 14, 0.0)
m3 = ring(M, 164, 98, 22, 0.5)
dash = "".join(seg(M, p, MID, 1.5, True) for p in m2)
l1 = "".join(seg(M, p, LIME, 2.5) for p in m1)
pairs12 = [(min(range(8), key=lambda i: math.dist(m1[i], p)), j) for j, p in enumerate(m2)]
pairs23 = [(min(range(14), key=lambda i: math.dist(m2[i], p)), j) for j, p in enumerate(m3)]
parts = [g("fade", 0.1, dash), g("fade", t_few, l1),
         g("fade", t_once, "".join(seg(m1[i], m2[j], LIME, 2) for i, j in pairs12)),
         g("fade", t_gossip, "".join(seg(m2[i], m3[j], LIME, 1.5) for i, j in pairs23)),
         g("fade", 0.2, "".join(peer(p, 9) for p in m1) + "".join(peer(p, 7) for p in m2) + "".join(peer(p, 6) for p in m3)),
         g("pop", 0.2, me(M, "node", 21))]
for i, p in enumerate(m1):
    parts.append(fly(t_eight + 0.04 * i, M, p, blk(p[0], p[1], 11)))
for k, (i, j) in enumerate(pairs12):
    parts.append(fly(t_once + 0.2 + 0.04 * k, m1[i], m2[j], blk(m2[j][0], m2[j][1], 9)))
for k, (i, j) in enumerate(pairs23):
    parts.append(fly(t_gossip + 0.3 + 0.03 * k, m2[i], m3[j], blk(m3[j][0], m3[j][1], 8)))
parts += [g("fade", t_eight, pill(118, 1, 124, 21, "mesh of eight", G, LIME, LIME, 12)),
          g("up", t_seven, rect(14, 242, 158, 48, P, 10, LIME) + txt(93, 262, "copies per node", 12, MUT)
            + txt(93, 282, f"{F_COPIES} → {M_COPIES}", 18, LIME, weight=600)),
          g("up", t_five, rect(188, 242, 158, 48, P, 10, LW) + txt(267, 262, "hops to reach 99%", 12, MUT)
            + txt(267, 282, f"{F_HOPS} → {M_HOPS}", 18, LW, weight=600))]
figs["MeshRings"] = join(*parts)

# ---------- 9 the short note ----------
t_fail, t_silent, t_note, t_miss, t_ask, t_tx, t_full, t_names = (
    T(9, "can fail you", 0.4), T(9, "stay silent", 2.6), T(9, "send a short note", 5.0), T(9, "Missing it", 7.0),
    T(9, "Ask them", 8.0), T(9, "For transactions", 9.6), T(9, "full copies", 11.6), T(9, "only names", 13.0))
A = (96, 106)
quiet = ring(A, 70, 68, int(SILENT), 0.5)
O = (306, 106)
parts = [g("fade", 0.1, "".join(seg(A, p, LIME, 2.5) for p in quiet) + "".join(peer(p, 11) for p in quiet)),
         g("fade", 0.2, seg(A, O, MID, 2, True) + peer(O, 20) + txt(O[0], 148, "not in mesh", 12, MUT)),
         g("pop", 0.2, me(A, "Alice", 27)),
         g("fade", t_silent, "".join(seg(A, p, CORAL, 2.5, True) for p in quiet) + "".join(peer(p, 11, P, CORAL) + cross(p[0], p[1], 4, CORAL, 2.5) for p in quiet)
           + me(A, "Alice", 27)),
         g("fade", t_silent + 0.3, txt(96, 14, "8 silent mesh peers", 13, CORAL, weight=600)),
         g("pop", 0.6, blk(O[0], O[1], 16)),
         during(t_note - 0.05, t_ask, fly(t_note, (O[0] - 22, 80), (218, 80), pill(176, 66, 84, 28, "I have it", P, LW, LW, 13), False)),
         during(t_ask - 0.05, t_ask + 1.3, fly(t_ask, (206, 134), (222, 134), pill(182, 120, 80, 28, "send it", P, LIME, LIME, 13), False)),
         fly(t_ask + 1.0, O, (A[0] + 38, A[1]), blk(A[0] + 38, A[1], 16))]
parts += [g("up", t_tx, rect(8, 196, 344, 62, P, 10, LW) + txt(22, 218, "a new transaction", 13, MUT, "start")),
          g("pop", t_full, pill(22, 226, 150, 24, "a few: the whole thing", LIME, LIME, G, 12)),
          g("pop", t_names, pill(188, 226, 150, 24, "the rest: its name", P, LW, LW, 12)),
          cap("a note is cheap, a silence is not fatal", t_names + 0.8, y=283, fs=14)]
figs["ShortNote"] = join(*parts)

# ---------- 10 ranges ----------
t_off, t_nobody, t_req, t_cap, t_four, t_name, t_bad, t_again = (
    T(10, "missed five hundred", 1.0), T(10, "Nobody pushes", 2.6), T(10, "requests ranges", 4.0), T(10, "caps one request", 5.8),
    T(10, "She needs four", 8.6), T(10, "name the one before", 10.0), T(10, "Mallory's", 11.6), T(10, "asks another", 13.4))
good = [r for r in RANGES if r[3] == "fits"]
assert len(good) == 4
BX = [14 + 85 * i for i in range(4)]
parts = [g("up", 0.2, me((34, 34), "Alice", 25)),
         g("fade", t_off, txt(72, 30, "has block 499", 13, LW, "start") + txt(72, 50, "missed 500 to 999", 13, CORAL, "start", weight=600))]
for i, (a, b, who, ok) in enumerate(good):
    x = BX[i]
    parts.append(g("fade", t_off + 0.3 + 0.1 * i, rect(x, 160, 77, 50, P, 8, MID, 2, True) + txt(x + 38, 182, f"{a}", 13, MUT, code=True)
                   + txt(x + 38, 200, f"to {b}", 13, MUT, code=True)))
    parts.append(g("pop", t_req + 0.1 * i, peer((x + 38, 96), 17) + txt(x + 38, 101, "peer", 12, LW)))


def filled(i, fill=LIME, ink=G, stroke=None):
    a, b = good[i][0], good[i][1]
    x = BX[i]
    return (rect(x, 160, 77, 50, fill, 8, stroke) + txt(x + 38, 182, f"{a}", 13, ink, code=True, weight=600)
            + txt(x + 38, 200, f"to {b}", 13, ink, code=True, weight=600))


parts.append(g("fade", t_req, "".join(seg((34, 62), (BX[i] + 38, 76), MID, 2) for i in range(4))))
parts.append(g("pop", t_cap, rect(208, 12, 144, 44, P, 8, LIME) + txt(280, 30, "one request", 12, MUT) + txt(280, 49, f"{_facts.MAX_BLOCKS} blocks max", 14, LIME, weight=600)))
fill_at = {0: t_four + 0.4, 2: t_four + 0.8, 3: t_four + 1.2}
for i in (0, 2, 3):
    x = BX[i] + 38
    parts.append(fly(fill_at[i], (x, 100), (x, 185), filled(i)))
x = BX[1] + 38
parts += [during(t_name, t_bad + 0.7, txt(180, 238, "each block names the one before", 14, LW)),
          during(t_bad - 0.05, t_again, g("shake", t_bad + 0.5, fly(t_bad, (x, 100), (x, 185), filled(1, CORAL, INK), False))),
          g("fade", t_bad, circle(x, 96, 19, CORAL) + txt(x, 101, "M", 14, INK, weight=600)),
          during(t_bad + 0.7, t_again + 0.3, txt(180, 238, "chain of hashes breaks", 14, CORAL, weight=600)),
          fly(t_again + 0.3, (BX[2] + 38, 100), (x, 185), filled(1)),
          g("fade", t_again + 0.6, line(f"M{BX[2] + 24} 112 L{x + 14} 156 m0 -11 l0 11 l-11 -2", LIME, 3)),
          g("fade", t_again + 0.9, txt(180, 238, "each block names the one before", 14, LW)),
          cap("4 ranges, every one checked", t_again + 1.2, y=278)]
figs["BlockRanges"] = join(*parts)

# ---------- 11 state with proofs ----------
t_run, t_snap, t_pieces, t_proof, t_forge, t_catch = (
    T(11, "every block", 0.6), T(11, "Part thirteen", 3.6), T(11, "in pieces", 6.4), T(11, "Merkle proof", 8.0),
    T(11, "changed balance", 10.0), T(11, "The catch", 11.8))
pieces = [("Alice 40", "Bob 25"), ("Carol 10", "Dave 5"), ("Erin 30", "Frank 12"), ("Grace 8", "Heidi 20")]
parts = [g("fade", t_run, pill(8, 8, 160, 40, "replay: days to weeks", P, CORAL, LW, 12)),
         g("up", t_proof - 0.6, rect(190, 8, 162, 54, LW, 10) + txt(271, 29, "block header", 13, G, weight=600)
           + txt(271, 51, "state root " + ROOTHEX, 13, G, code=True))]
for i, (a, b) in enumerate(pieces):
    x = 8 + 87 * i
    body = rect(x, 144, 80, 58, P, 9, LW) + txt(x + 40, 168, a, 13, LW) + txt(x + 40, 190, b, 13, LW)
    parts.append(fly(t_pieces + 0.25 * i, (x + 40, 72), (x + 40, 173), body))
    parts.append(g("fade", t_proof + 0.25 * i, line(f"M{x + 40} 142 L{271 - 60 + 40 * i} 64", LIME, 2, True)))
    parts.append(g("pop", t_proof + 0.6 + 0.25 * i, circle(x + 68, 144, 11, LIME) + tick(x + 68, 144, G, 2.5)))
parts += [g("fade", t_snap, txt(88, 70, "no snapshot yet", 13, MUT)),
          g("up", t_forge, rect(52, 214, 132, 40, CORAL, 9) + txt(118, 239, "Bob 2500", 15, INK, weight=600)),
          g("pop", t_forge + 0.8, cross(202, 234, 11)),
          g("fade", t_forge + 1.0, txt(222, 239, "proof fails", 14, CORAL, "start", weight=600)),
          g("fade", t_catch, rect(186, 4, 170, 62, "none", 12, CORAL, 3)),
          cap("you must trust the header", t_catch + 0.6, y=283, color=CORAL)]
figs["ProvenState"] = join(*parts)

# ---------- 12 boot nodes ----------
t_know, t_boot, t_who, t_then, t_sign, t_two, t_weak = (
    T(12, "Her software knows", 1.6), T(12, "boot nodes", 3.4), T(12, "who else is out there", 4.8), T(12, "then asks those", 6.2),
    T(12, "signed by its node", 7.8), T(12, "two rounds", 9.8), T(12, "weak spot", 12.4))
A = (44, 122)
boot = [(128, 62), (128, 122), (128, 182)]
second = [(196 + 22 * (i % 2), 36 + 22 * i) for i in range(9)]
third = [(262 + 24 * (c) + 6 * (r % 2), 34 + 24 * r) for r in range(8) for c in range(4)]
# links first, so every node sits on top of its lines
parts = [g("fade", t_know, "".join(seg(A, p, LW, 2) for p in boot)),
         g("fade", t_who, "".join(seg(boot[i // 3], p, MID, 1.5) for i, p in enumerate(second))),
         g("fade", t_then, "".join(seg(second[i % 9], p, MID, 1) for i, p in enumerate(third))),
         g("up", 0.2, me(A, "Alice", 27))]
for i, p in enumerate(boot):
    parts.append(g("pop", t_boot + 0.15 * i, peer(p, 17, LW, LIME) + txt(p[0], p[1] + 5, "boot", 12, G, weight=600)))
parts += [g("pop", t_who + 0.08 * i, peer(p, 8)) for i, p in enumerate(second)]
parts.append(g("fade", t_then + 0.3, "".join(circle(x, y, 5, MID, LW, 1.5) for x, y in third)))
parts += [g("up", t_sign, rect(10, 224, 196, 34, P, 9, LW) + txt(22, 246, "address record", 13, LW, "start") + txt(194, 246, "signed ✓", 13, LIME, "end", weight=600)),
          g("fade", t_two, txt(348, 246, f"{BOOT0} → {BOOT1} → {BOOT2}", 15, LIME, "end", weight=600)),
          g("fade", t_weak, "".join(circle(p[0], p[1], 23, "none", CORAL, 3) for p in boot)),
          cap("joining is the weak spot", t_weak + 0.2, y=283, color=CORAL)]
figs["BootNodes"] = join(*parts)

# ---------- 13 scores ----------
t_cap_, t_bucket, t_slow, t_score, t_up, t_junk, t_zero, t_far, t_new = (
    T(13, "Cap what each peer", 0.5), T(13, "token bucket", 2.6), T(13, "answers more slowly", 6.4), T(13, "keep score", 8.6),
    T(13, "Useful news", 9.6), T(13, "junk sinks", 10.8), T(13, "Below zero", 12.2), T(13, "Far below", 14.4), T(13, "someone new", 16.0))
ZX, S = 214, 4.6                       # x of score zero, pixels per point
rows = [("honest", 110, SC["honest"][3], LIME), ("slow", 156, SC["slow"][3], MUT), ("spammy", 202, SC["spammy"][1], CORAL)]
parts = [g("up", t_cap_, rect(8, 8, 344, 52, P, 10, LW) + txt(22, 30, "requests per peer: a token bucket", 13, LW, "start")),
         g("pop", t_bucket, "".join(circle(30 + 18 * i, 46, 6, LIME) for i in range(5))),
         g("fade", t_slow, txt(340, 50, "over the limit: slower, no error", 13, LIME, "end")),
         g("fade", t_score, line(f"M{ZX} 88 V222", LW, 2) + txt(ZX, 82, "0", 13, LW)
           + line(f"M{ZX + IGNORE * S:.0f} 96 V222", CORAL, 2, True) + txt(ZX + IGNORE * S, 90, "ignore", 12, CORAL)
           + txt(352, 82, "toy scores", 12, MUT, "end"))]
for name, y, v, color in rows:
    parts.append(g("fade", t_score, txt(14, y + 5, name, 14, LW, "start", weight=600)))
    w = abs(v) * S
    t = t_up if v > 0 else t_junk
    if v > 0:
        parts.append(f'<rect class="grow" style="--d:{t:.2f}s" x="{ZX}" y="{y - 11}" width="{w:.1f}" height="22" rx="3" fill="{color}"/>')
        parts.append(g("fade", t + 0.5, txt(ZX + w + 8, y + 5, f"+{v:.0f}", 14, color, "start", weight=600)))
    else:
        bar = rect(ZX - w, y - 11, w, 22, color, 3)
        parts.append(g("fade", t, move(t, w, 0, bar)))
        parts.append(g("fade", t + 0.6, txt(ZX + 10, y + 5, f"{v:.0f}", 14, color, "start", weight=600)))
parts += [g("pop", t_zero, pill(262, 143, 90, 26, "out of mesh", P, MUT, LW, 12)),
          g("pop", t_far, pill(262, 189, 90, 26, "ignored", CORAL, CORAL, INK, 12)),
          g("fade", t_far, rect(8, 228, 344, 36, P, 9, MID) + txt(20, 251, "mesh", 13, MUT, "start")
            + "".join(circle(84 + 30 * i, 246, 10, MID, LW) for i in range(8) if i != 5)
            + circle(234, 246, 10, P, MID)),
          g("out", t_far + 0.9, g("fade", t_far, circle(234, 246, 10, CORAL) + cross(234, 246, 4, INK, 2.5))),
          g("fade", t_new, move(t_new, 108, 0, circle(234, 246, 10, LIME) + tick(234, 246, G, 2.5))),
          cap("a fresh peer takes the free place", t_new + 0.6, y=287, fs=14)]
figs["PeerScores"] = join(*parts)

# ---------- 14 the walk ----------
t_boot, t_dial, t_state, t_since, t_mesh, t_block, t_check, t_pass = (
    T(14, "asks the boot nodes", 0.4), T(14, "dials eight", 2.8), T(14, "the state", 4.6), T(14, "sixty four", 7.0),
    T(14, "joins the mesh", 9.0), T(14, "A new block", 10.6), T(14, "checks it", 11.8), T(14, "seven others", 13.2))
steps = [("boot nodes", "addresses", t_boot), ("dial " + DIAL, "her own picks", t_dial), ("state", "with proofs", t_state),
         (SINCE + " blocks", "one request", t_since), ("join mesh", "hear news", t_mesh), ("new block", "arrives", t_block),
         ("check it", "every rule", t_check), ("pass it on", "to " + FWD, t_pass)]
pos = []
for i in range(8):
    r, c = divmod(i, 2)
    c = c if r % 2 == 0 else 1 - c
    pos.append((12 + 176 * c, 8 + 64 * r))
parts = []
for i, ((head, sub, t), (x, y)) in enumerate(zip(steps, pos)):
    parts.append(g("fade", 0.1, rect(x, y, 160, 50, P, 10, MID) + txt(x + 13, y + 17, i + 1, 12, MUT)))
    parts.append(g("fade", t, rect(x, y, 160, 50, "none", 10, LIME, 3)))
    parts.append(g("fade", t, txt(x + 80, y + 22, head, 15, LW, weight=600) + txt(x + 80, y + 41, sub, 12, MUT)))
for i in range(7):
    (x0, y0), (x1, y1) = pos[i], pos[i + 1]
    if y0 == y1:
        a, b = (min(x0, x1) + 160, y0 + 25), (max(x0, x1), y0 + 25)
    else:
        a, b = (x0 + 80, y0 + 50), (x1 + 80, y1)
    parts.append(g("fade", steps[i + 1][2] - 0.2, seg(a, b, LIME, 3)))
parts.append(cap("then it does this for every block", t_pass + 0.9, y=282, fs=14))
figs["JoinWalk"] = join(*parts)

# ---------- 15 doors you open ----------
t_easy, t_keep, t_random, t_six, t_core, t_four = (
    T(15, "Anyone can", 3.6), T(15, "open some yourself", 6.0), T(15, "Picking at random", 8.6),
    T(15, "one try in six", 10.4), T(15, "Bitcoin Core dials", 12.2), T(15, "four at most", 15.0))


def slots(y, owners, t, step=0.06):
    out = []
    for i, bad in enumerate(owners):
        x = 40 + 40 * i
        inner = circle(x, y, 15, CORAL if bad else LIME) + txt(x, y + 5, "M" if bad else "✓", 13, INK if bad else G, weight=600)
        out.append(g("pop", t + step * i, inner))
    return "".join(out)


parts = [g("fade", 0.1, txt(20, 18, "others call you", 13, MUT, "start")),
         g("fade", 0.3, "".join(circle(40 + 40 * i, 40, 15, P, MID) for i in range(8))),
         slots(40, [True] * 8, t_easy),
         g("fade", t_keep, line("M14 74 H346", MID, 2, True) + txt(180, 100, "the eight you call yourself", 14, LIME, weight=600)),
         g("fade", t_random - 0.2, txt(20, 132, "picked at random", 13, LW, "start")),
         slots(158, [True] * 8, t_random),
         g("fade", t_six, txt(340, 192, f"about 1 try in {ONE_IN}: all Mallory", 13, CORAL, "end", weight=600)),
         g("fade", t_core - 0.2, txt(20, 220, "one per neighbourhood", 13, LW, "start")),
         slots(244, [True] * MOST + [False] * (8 - MOST), t_core),
         g("fade", t_four, txt(340, 220, f"Mallory: {MOST} at most", 13, LIME, "end", weight=600)),
         cap("toy: Mallory has 4 in 5 addresses, in 4 areas", t_four + 0.6, y=286, color=MUT, fs=13)]
figs["OwnDoors"] = join(*parts)

# ---------- 16 the restart trap ----------
t_book, t_res, t_fill, t_wait, t_bots, t_pct, t_today = (
    T(16, "your address book", 1.2), T(16, "researchers", 3.4), T(16, "filled", 4.4), T(16, "waited for a restart", 6.6),
    T(16, "four thousand", 9.0), T(16, "eighty five", 11.0), T(16, "Today", 13.0))
cells = [(22 + 34 * c, 42 + 26 * r) for r in range(4) for c in range(5)]
good_set = {2, 9, 16}
parts = [g("up", t_book, rect(10, 8, 184, 150, P, 12, LW) + txt(102, 28, "address book", 13, LW, weight=600)),
         g("fade", t_book + 0.2, "".join(rect(x, y, 28, 20, LIME, 5) for x, y in cells))]
for k, (i, (x, y)) in enumerate((i, c) for i, c in enumerate(cells) if i not in good_set):
    parts.append(g("pop", t_fill + 0.09 * k, rect(x, y, 28, 20, CORAL, 5)))
parts += [g("pop", t_wait, pill(214, 66, 132, 34, "restart", P, CORAL, CORAL, 15)),
          drawn("M196 84 H210", t_wait - 0.2, CORAL, 3),
          g("fade", t_wait + 0.6, txt(20, 190, "its 8 outgoing connections", 13, MUT, "start"))]
for i in range(8):
    x = 36 + 41 * i
    parts.append(g("pop", t_wait + 0.8 + 0.07 * i, circle(x, 214, 15, CORAL) + txt(x, 219, "M", 13, INK, weight=600)))
parts += [g("fade", t_bots, txt(280, 130, f"{_facts.PAPER_BOTS:,} bots", 16, LW, weight=600)),
          g("fade", t_pct, txt(280, 152, f"at least {_facts.PAPER_PERCENT}%", 15, CORAL, weight=600)),
          g("fade", t_res, txt(280, 32, f"a {_facts.PAPER_YEAR} study", 13, MUT)),
          g("up", t_today, rect(10, 240, 340, 46, P, 10, LIME) + txt(24, 268, "Bitcoin Core: 2 saved peers", 14, LIME, "start", weight=600)
            + circle(294, 263, 13, LIME) + tick(294, 263, G, 2.5) + circle(328, 263, 13, LIME) + tick(328, 263, G, 2.5))]
figs["RestartTrap"] = join(*parts)

# ---------- 17 trade-offs ----------
t_mesh, t_hops, t_peers, t_cost, t_harsh, t_push, t_sync, t_trust = (
    T(17, "A mesh saves", 0.4), T(17, "adds hops", 2.0), T(17, "More peers", 4.6), T(17, "cost more", 6.2),
    T(17, "Harsh scores", 7.6), T(17, "push out", 9.0), T(17, "quick sync", 11.4), T(17, "trusting", 12.4))
rows = [("small mesh", "less traffic", "more hops", t_mesh, t_hops), ("more peers", "harder to surround", "more cost", t_peers, t_cost),
        ("harsh scores", "stops liars", "drops slow ones", t_harsh, t_push), ("quick sync", "fast start", "trusts a header", t_sync, t_trust)]
parts = []
for i, (name, gain, price, t1, t2) in enumerate(rows):
    y = 8 + 66 * i
    parts.append(g("up", t1, rect(8, y, 344, 58, P, 10, MID) + txt(20, y + 19, name, 13, MUT, "start")
                   + txt(20, y + 44, "+ " + gain, 14, LIME, "start", weight=600)))
    parts.append(g("fade", t2, txt(340, y + 44, "− " + price, 14, CORAL, "end", weight=600)))
parts.append(cap("pick on purpose", t_trust + 1.2, y=290, fs=14))
figs["GuardPrices"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = "\n".join(l for l in body.split("\n") if l)
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
