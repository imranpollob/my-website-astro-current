"""Generate the bc-gasper short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-gasper/figures.py src/components/shorts/figures/bc-gasper
Every number comes from the sims next to this file. Animation timings come from the narration's
word timings in public/shorts/bc-gasper/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-gasper"
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "sims"))
import boost as B  # noqa: E402
import ffg as F  # noqa: E402
import ghost as H  # noqa: E402
import slashing as S  # noqa: E402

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


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def line(x1, y1, x2, y2, color=MUT, w=2.5, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head_pts(x, y, way):
    return dict(r=f"M{x - 8:g} {y - 6:g} L{x:g} {y:g} L{x - 8:g} {y + 6:g}", l=f"M{x + 8:g} {y - 6:g} L{x:g} {y:g} L{x + 8:g} {y + 6:g}",
                d=f"M{x - 6:g} {y - 8:g} L{x:g} {y:g} L{x + 6:g} {y - 8:g}", u=f"M{x - 6:g} {y + 8:g} L{x:g} {y:g} L{x + 6:g} {y + 8:g}")[way]


def arrow(path, head, d, color=LW, w=2.5):
    a = f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    return drawn(path, d, color, w) + g("fade", d + 0.45, f'<path d="{head_pts(*head)}" {a}/>')


def cap(s, d, y=290, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def block(x, y, name, fill=LW, ink=G, stroke=None, w=40, h=30, dash=False, fs=16):
    return rect(x - w / 2, y - h / 2, w, h, fill, 7, stroke, 2.5, dash) + txt(x, y + fs * 0.36, name, fs, ink, code=True, weight=600)


def lock(x, y, color=LIME, hole=G):
    """A padlock about 16 wide, centred on x, y."""
    return (f'<path d="M{x - 4.5:g} {y - 1:g} v-3.5 a4.5 4.5 0 0 1 9 0 v3.5" fill="none" stroke="{color}" stroke-width="2.6"/>'
            + rect(x - 8, y - 2, 16, 12, color, 3) + circle(x, y + 4, 2, hole))


def badge(x, y, n, fill=P, ink=LW, stroke=MUT):
    return rect(x - 12, y - 11, 24, 22, fill, 11, stroke, 1.6) + txt(x, y + 5, str(n), 13, ink, code=True, weight=600)


def both(*parts):
    return "\n".join(parts)


# ---------- the toy tree of ghost.py ----------
POS = {"J": (180, 252), "P": (50, 192), "Q": (50, 132), "R": (50, 72), "S": (148, 192), "X": (266, 192), "Y": (226, 126), "Z": (308, 126)}
assert set(POS) == set(H.TREE) - {"O"}


def edge(a, b, color=MUT, pos=POS):
    (x1, y1), (x2, y2) = pos[a], pos[b]
    return line(x1, y1 - 16, x2, y2 + 16, color)


def votes_of(latest, b):
    return sorted((w for w, (_, v) in latest.items() if v == b), key=lambda w: int(w[1:]))


def dot_xy(b, i, n):
    x, y = POS[b]
    return x + (i - (n - 1) / 2) * 16, y - 29


def dots(latest, b, fill=LW):
    n = len(votes_of(latest, b))
    return "".join(circle(*dot_xy(b, i, n), 6, fill) for i in range(n))


def tree(fills=None, d=None, pos=POS):
    """Edges and blocks. d: delay of the first block, or None for no animation."""
    fills = fills or {}
    out = []
    for i, b in enumerate(pos):
        parent = H.TREE[b]
        body = (edge(parent, b) if parent in pos else "") + block(*pos[b], b, *fills.get(b, (LW, G)))
        out.append(body if d is None else g("fade", d + 0.08 * i, body))
    return both(*out)


W1, W2 = H.weights(H.FIRST), H.weights(H.SECOND)
BADGE = {"P": (90, 192), "Q": (90, 132), "R": (90, 72), "S": (186, 192), "X": (304, 192), "Y": (262, 126), "Z": (344, 126)}

figs = {}

# ---------- 1 cover ----------
figs["Cover"] = both(
    tree(dict(J=(LIME, G), X=(LIME, G), Y=(LIME, G)), d=0.2),
    *[g("pop", 0.9 + 0.1 * i, dots(H.FIRST, b)) for i, b in enumerate("RSYZ")],
    g("fade", 1.9, txt(262, 40, "head", 16, LIME, weight=600) + line(250, 48, 232, 82, LIME, 2.5)),
    g("fade", 1.6, txt(208, 257, "checkpoint", 14, LIME, "start", weight=600)),
)

# ---------- 2 the puzzle ----------
t_three, t_long, t_mid, t_right, t_why = (T(2, "three branches", 0.8), T(2, "longest", 2.4), T(2, "middle", 3.8),
                                          T(2, "right", 6.0), T(2, "why", 7.0))
figs["LongestLoses"] = both(
    tree(d=t_three),
    *[g("pop", t_three + 0.8 + 0.08 * i, dots(H.FIRST, b)) for i, b in enumerate("RSYZ")],
    g("pop", t_long, rect(26, 6, 82, 22, P, 11, MUT, 1.6) + txt(67, 21, "longest", 13, LW, weight=600)),
    g("pop", t_mid, rect(108, 128, 82, 22, P, 11, MUT, 1.6) + txt(149, 143, f"{len(votes_of(H.FIRST, 'S'))} votes", 13, LW, weight=600)),
    g("fade", t_right, block(*POS["Y"], "Y", LIME, G)),
    g("pop", t_right + 0.2, txt(250, 62, "picked", 15, LIME, weight=600) + line(246, 68, 234, 84, LIME)),
    g("pop", t_why, txt(318, 66, "?", 40, CORAL, weight=700)),
)

# ---------- 4 one vote, two jobs ----------
t_vote, t_two, t_head, t_links, t_lmd, t_cas, t_gas = (T(4, "attestations", 0.8), T(4, "two things", 2.6), T(4, "names", 3.8),
                                                       T(4, "links", 6.2), T(4, "lmd ghost", 8.2), T(4, "casper", 10.2), T(4, "together", 12.0))
figs["TwoJobs"] = both(
    g("up", t_vote, rect(60, 12, 240, 108, LW, 12) + txt(180, 35, "attestation", 15, G, weight=600)),
    g("pop", t_two, rect(72, 46, 216, 30, "#fff", 7) + rect(72, 82, 216, 30, "#fff", 7)),
    g("fade", t_head, txt(180, 66, "head: block Y", 14, G, code=True, weight=600)),
    g("fade", t_links, txt(180, 102, "link: 1 → 2", 14, G, code=True, weight=600)),
    arrow("M72 61 H40 V166", (40, 168, "d"), t_lmd, LIME),
    arrow("M288 97 H320 V166", (320, 168, "d"), t_cas, LIME),
    g("up", t_lmd + 0.3, rect(8, 174, 166, 68, P, 10, LIME) + txt(91, 201, "LMD GHOST", 16, LIME, weight=700) + txt(91, 226, "picks the head", 14, LW)),
    g("up", t_cas + 0.3, rect(186, 174, 166, 68, P, 10, LIME) + txt(269, 201, "Casper FFG", 16, LIME, weight=700) + txt(269, 226, "locks old blocks", 14, LW)),
    cap("together: Gasper", t_gas, 278),
)

# ---------- 5 weight of a subtree ----------
t_one, t_w, t_built, t_par, t_five, t_three = (T(5, "each validator", 0.6), T(5, "weight", 3.0), T(5, "built", 5.0),
                                               T(5, "parent", 7.4), T(5, "five", 9.6), T(5, "three", 11.6))
assert W1["X"] == W1["Y"] + W1["Z"] == 5 and W1["P"] == W1["Q"] == W1["R"] == 1 and W1["S"] == 4
figs["FamilyWeight"] = both(
    tree(d=0.1),
    *[g("pop", t_one + 0.1 * i, dots(H.FIRST, b)) for i, b in enumerate("RSYZ")],
    *[g("pop", t_w + 0.15 * i, badge(*BADGE[b], W1[b])) for i, b in enumerate("YZRS")],
    move(t_built, t_built + 0.3, 0, -60, badge(*BADGE["Q"], W1["Q"])),
    move(t_built + 0.8, t_built + 1.1, 0, -60, badge(*BADGE["P"], W1["P"])),
    # the two children's weights slide down into the parent
    g("out", t_par + 1.1, move(t_par, t_par + 0.2, BADGE["Y"][0] - BADGE["X"][0], BADGE["Y"][1] - BADGE["X"][1], badge(*BADGE["X"], W1["Y"]))),
    g("out", t_par + 1.1, move(t_par, t_par + 0.2, BADGE["Z"][0] - BADGE["X"][0], BADGE["Z"][1] - BADGE["X"][1], badge(*BADGE["X"], W1["Z"]))),
    g("pop", t_par + 1.2, badge(*BADGE["X"], W1["X"], LIME, G, LIME)),
    g("fade", t_five, txt(232, 40, f"{W1['Y']} + {W1['Z']} = {W1['X']}", 18, LIME, code=True, weight=600)),
    cap("weight = the block plus all above it", t_three, 290, LIME, 14),
)

# ---------- 6 the walk ----------
t_start, t_look, t_five, t_next, t_three, t_head, t_neither = (T(6, "start", 0.6), T(6, "children", 2.4), T(6, "five beats", 4.0),
                                                               T(6, "next fork", 6.4), T(6, "three beats", 7.2), T(6, "so y", 9.0), T(6, "neither", 10.8))


def ring(b, color=LIME):
    x, y = POS[b]
    return rect(x - 25, y - 20, 50, 40, "none", 11, color, 3.5)


assert H.PATH1 == ["J", "X", "Y"]
figs["HeavyWalk"] = both(
    tree(),
    *[dots(H.FIRST, b) for b in "RSYZ"],
    *[badge(*BADGE[b], W1[b]) for b in "PQRSXYZ"],
    during(t_start, t_five + 0.9, ring("J")),
    during(t_look, t_five, ring("P", MUT) + ring("S", MUT) + ring("X", MUT)),
    g("fade", t_five + 0.5, edge("J", "X", LIME) + block(*POS["X"], "X", LIME, G)),
    during(t_five + 0.6, t_three + 0.7, ring("X")),
    during(t_next, t_three, ring("Y", MUT) + ring("Z", MUT)),
    g("fade", t_three + 0.4, edge("X", "Y", LIME) + block(*POS["Y"], "Y", LIME, G)),
    g("pop", t_head, ring("Y")),
    g("pop", t_head + 0.2, txt(196, 70, "head", 16, LIME, weight=700) + line(204, 76, 214, 84, LIME)),
    g("fade", t_neither, txt(50, 30, "longest: no", 13, CORAL, weight=600)),
    g("fade", t_neither + 0.9, txt(148, 140, "one block: no", 13, CORAL, weight=600)),
)

# ---------- 7 newest vote ----------
t_later, t_drop, t_lat, t_six, t_jump, t_fall, t_reorg = (T(7, "an epoch later", 0.6), T(7, "dropped", 3.4), T(7, "latest", 5.4),
                                                          T(7, "six", 7.6), T(7, "head jumps", 9.6), T(7, "fall off", 11.2), T(7, "reorg", 12.6))
moved = [who for who, _, _ in H.NEWER]
assert moved == ["V6", "V7"] and H.HEAD2 == "S"
old_y, old_s = votes_of(H.FIRST, "Y"), votes_of(H.FIRST, "S")
new_y, new_s = votes_of(H.SECOND, "Y"), votes_of(H.SECOND, "S")


def vote_dot(b, i, n, fill=LW, stroke=None):
    return circle(*dot_xy(b, i, n), 6, fill, stroke)


# S's row is re-centred when two dots arrive, so V2..V5 slide over.
s_stay = "".join(move(0.1, t_drop, dot_xy("S", i, len(old_s))[0] - dot_xy("S", new_s.index(w), len(new_s))[0], 0,
                      vote_dot("S", new_s.index(w), len(new_s))) for i, w in enumerate(old_s))
flying = ""
for k, w in enumerate(moved):
    fx, fy = dot_xy("Y", old_y.index(w), len(old_y))
    tx, ty = dot_xy("S", new_s.index(w), len(new_s))
    flying += move(t_later + 0.3, t_drop + 0.15 * k, fx - tx, fy - ty, circle(tx, ty, 6, CORAL))
y_stay = "".join(move(0.1, t_drop + 0.6, dot_xy("Y", old_y.index(w), len(old_y))[0] - dot_xy("Y", i, len(new_y))[0], 0,
                      vote_dot("Y", i, len(new_y))) for i, w in enumerate(new_y))


def swap_badge(b, t, fill=P, ink=LW, stroke=MUT):
    return during(0.1, t, badge(*BADGE[b], W1[b])) + g("pop", t + 0.3, badge(*BADGE[b], W2[b], fill, ink, stroke))


figs["NewestVote"] = both(
    tree(dict(X=(LIME, G), Y=(LIME, G))),
    dots(H.FIRST, "R"), dots(H.FIRST, "Z"),
    y_stay, s_stay, flying,
    g("fade", t_later, txt(182, 153, "V6, V7", 13, CORAL, code=True, weight=600)),
    badge(*BADGE["P"], W1["P"]), badge(*BADGE["Z"], W1["Z"]), badge(*BADGE["Q"], W1["Q"]), badge(*BADGE["R"], W1["R"]),
    swap_badge("Y", t_drop), swap_badge("S", t_drop, LIME, G, LIME), swap_badge("X", t_drop + 0.3),
    during(0.1, t_jump, txt(300, 64, "head", 16, LIME, weight=700) + line(282, 68, 244, 86, LIME)),
    g("fade", t_jump + 0.2, edge("J", "S", LIME) + block(*POS["S"], "S", LIME, G)),
    g("pop", t_jump + 0.3, txt(148, 126, "head", 16, LIME, weight=700) + line(148, 132, 148, 146, LIME)),
    g("fade", t_fall, block(*POS["X"], "X", MID, MUT) + block(*POS["Y"], "Y", MID, MUT) + edge("J", "X", MID)),
    cap("X and Y left the chain: a reorg", t_reorg, 290, CORAL),
)

# ---------- 8 proposer boost ----------
t_com, t_thirty, t_build, t_secret, t_rel, t_hon, t_beat, t_boost, t_forty, t_win, t_third = (
    T(8, "committee", 0.8), T(8, "thirty", 3.0), T(8, "new block", 4.2), T(8, "secret", 5.4), T(8, "released", 6.6),
    T(8, "honest block", 8.0), T(8, "votes for it beat", 9.4), T(8, "boost", 12.0), T(8, "forty beats", 14.4),
    T(8, "beats thirty", 14.8), T(8, "over a third", 16.4))
M, OVER = 30, 34
r30 = B.attack(M, B.BOOST)
r34 = B.attack(OVER, B.BOOST)
assert r30["winner"] == "C" and r34["winner"] == "B" and r30["seen_b"] == 30 and r30["seen_c"] == 40
BASE, PX = 222, 2.4


def bar(x, v, fill, y0=BASE):
    return rect(x - 22, y0 - v * PX, 44, v * PX, fill, 4)


figs["HeadStart"] = both(
    g("fade", t_com, txt(180, 74, f"committee: {B.COMMITTEE} votes", 13, MUT) + txt(180, 92, f"Mallory holds {M}", 13, CORAL, weight=600)),
    g("pop", t_com + 0.2, block(180, 26, "A")),
    # B hidden: a dashed outline first, solid once released
    during(t_build, t_rel, line(160, 34, 98, 50, MID, 2.5, True) + block(78, 54, "B", "none", CORAL, CORAL, dash=True)),
    during(t_secret, t_rel, txt(34, 26, "secret", 13, CORAL, weight=600)),
    g("fade", t_rel, line(160, 34, 98, 50, CORAL) + block(78, 54, "B", CORAL, INK)),
    g("up", t_hon, line(200, 34, 262, 50, LIME) + block(282, 54, "C", LIME, G)),
    line(30, BASE, 330, BASE, MUT, 2),
    during(t_build + 0.4, t_rel + 0.2, rect(56, BASE - M * PX, 44, M * PX, "none", 4, CORAL, 2, True)),
    g("fade", t_rel + 0.2, bar(78, M, CORAL) + txt(78, BASE - M * PX - 8, str(M), 18, CORAL, code=True, weight=700)),
    during(t_beat, t_boost, txt(282, BASE - 8, "0", 18, LW, code=True, weight=700)),
    g("up", t_boost + 0.2, bar(282, B.BOOST, LIME) + txt(282, BASE - B.BOOST * PX - 8, str(B.BOOST), 18, LIME, code=True, weight=700)),
    g("fade", t_boost + 0.5, txt(282, BASE - 16, "boost", 13, G, weight=700)),
    g("fade", t_forty, txt(180, 180, f"{B.BOOST} > {M}", 18, LIME, code=True, weight=700)),
    g("pop", t_win, txt(282, BASE + 20, "C stays ✓", 14, LIME, weight=700)),
    g("fade", t_third, rect(14, 254, 332, 32, P, 9, CORAL, 1.8) + txt(180, 275, f"with {OVER}: B {r34['b']}, C {r34['c']}, B wins", 14, LW, weight=600)),
)

# ---------- 9 checkpoints ----------
t_head, t_split, t_first, t_empty, t_stand, t_only = (T(9, "head can", 0.6), T(9, "epochs", 3.2), T(9, "first block", 4.6),
                                                      T(9, "empty", 7.0), T(9, "stands in", 8.8), T(9, "casper votes", 10.0))
SX = [20 + 27 * i + (8 if i >= 4 else 0) + (8 if i >= 8 else 0) for i in range(12)]
slots = []
for i, x in enumerate(SX):
    if i == 8:
        slots.append(g("fade", 0.2 + 0.07 * i, rect(x - 11, 139, 22, 22, LW, 5)) + "")
    else:
        slots.append(g("fade", 0.2 + 0.07 * i, rect(x - 11, 139, 22, 22, LW, 5)))
    if i:
        slots.append(g("fade", 0.2 + 0.07 * i, line(SX[i - 1] + 11, 150, x - 11, 150, MUT, 2)))
slots[[k for k, s in enumerate(slots) if f'x="{SX[8] - 11:g}"' in s][0]] = (
    during(0.76, t_empty, rect(SX[8] - 11, 139, 22, 22, LW, 5)) + g("fade", t_empty, rect(SX[8] - 11, 139, 22, 22, G, 5, MUT, 2, True)))
MIDX = [(SX[4 * k] + SX[4 * k + 3]) / 2 for k in range(3)]
figs["EpochFlags"] = both(
    g("fade", 0.2, txt(180, 44, "toy: 4 slots per epoch", 13, MUT)),
    *slots,
    g("fade", t_split, "".join(line((SX[i] + SX[i + 1]) / 2, 90, (SX[i] + SX[i + 1]) / 2, 198, LW, 2, True) for i in (3, 7))
      + "".join(txt(x, 86, f"epoch {k + 1}", 14, LW, weight=600) for k, x in enumerate(MIDX))),
    g("pop", t_first, rect(SX[0] - 13, 137, 26, 26, LIME, 6)),
    g("pop", t_first + 0.2, rect(SX[4] - 13, 137, 26, 26, LIME, 6)),
    during(t_first + 0.4, t_empty, rect(SX[8] - 13, 137, 26, 26, LIME, 6)),
    g("pop", t_stand + 0.5, rect(SX[7] - 13, 137, 26, 26, LIME, 6)),
    arrow(f"M{SX[8]:g} 134 Q{(SX[8] + SX[7]) / 2:g} 108 {SX[7] + 3:g} 133", (SX[7] + 3, 134, "d"), t_stand, LIME),
    arrow(f"M{SX[0]:g} 166 Q{(SX[0] + SX[4]) / 2:g} 262 {SX[4]:g} 168", (SX[4], 167, "u"), t_only + 0.2, LW),
    arrow(f"M{SX[4] + 6:g} 168 Q{(SX[4] + SX[7]) / 2:g} 250 {SX[7]:g} 168", (SX[7], 167, "u"), t_only + 0.6, LW),
    cap("votes link checkpoints only", t_only + 0.9, 270),
)


# ---------- checkpoint boxes for 10 to 12 ----------
def cp(x, y, n, fill=LW, ink=G, stroke=None, w=46):
    return block(x, y, str(n), fill, ink, stroke, w, 38, fs=18)


def arc(x1, x2, y, lift, d, color=LIME, dash=False):
    mid = (x1 + x2) / 2
    path = f"M{x1:g} {y:g} Q{mid:g} {y - 2 * lift:g} {x2:g} {y:g}"
    # end tangent of the quadratic, for the head
    dx, dy = x2 - mid, 2 * lift
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    head = f"M{x2 - 9 * ux + 5 * uy:.1f} {y - 9 * uy - 5 * ux:.1f} L{x2:g} {y:g} L{x2 - 9 * ux - 5 * uy:.1f} {y - 9 * uy + 5 * ux:.1f}"
    h = f'<path d="{head}" fill="none" stroke="{color}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
    if dash:
        return g("fade", d, f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.8" stroke-dasharray="6 5"/>' + h)
    return drawn(path, d, color, 2.8) + g("fade", d + 0.45, h)


# ---------- 10 justified ----------
e2 = F.BY[2]
t_link, _, t_two, t_same, t_just, t_first, t_not = (T(10, "link", 0.8), T(10, "newer one", 3.0), T(10, "two thirds", 4.4),
                                                        T(10, "same link", 6.0), T(10, "becomes justified", 7.6), T(10, "first vote", 9.6), T(10, "not yet", 11.6))
BX, BW = 30, 300
tick = BX + BW * 2 / 3
figs["TwoThirdsStamp"] = both(
    cp(70, 110, 1, LIME), g("fade", 0.3, txt(70, 148, "justified", 13, LIME, weight=600)),
    g("fade", t_link - 0.2, cp(290, 110, 2)),
    arc(76, 284, 88, 30, t_link),
    g("fade", t_link + 0.6, txt(180, 48, "one link", 14, LW, weight=600)),
    g("fade", t_two - 0.3, rect(BX, 182, BW, 24, MID, 7) + txt(BX, 172, "stake that signed it", 13, MUT, "start")),
    g("fade", t_two, line(tick, 176, tick, 212, LW, 3) + txt(tick, 228, "2/3", 14, LW, code=True, weight=600)),
    g("grow", t_same, rect(BX, 182, BW * e2["share"] / 100, 24, LIME, 7)),
    g("fade", t_same + 0.9, txt(BX + 10, 199, f"{e2['share']}%", 14, G, "start", code=True, weight=700)),
    g("pop", t_just, cp(290, 110, 2, LIME) + txt(290, 148, "justified", 13, LIME, weight=600)),
    g("fade", t_first, txt(180, 254, "step one of two", 14, LW, weight=600)),
    cap("justified is not final yet", t_not, 282),
)

# ---------- 11 and 12 the finalization walk ----------
CX = [40, 110, 180, 250, 320]
CY = 168


def plain(n):
    return cp(CX[n - 1], CY, n, w=42)


def justified(n):
    return cp(CX[n - 1], CY, n, LIME, w=42)


def tag(n, s, color=LIME):
    return txt(CX[n - 1], CY + 40, s, 13, color, weight=600)


def final_tag(n):
    return lock(CX[n - 1], CY + 33) + txt(CX[n - 1], CY + 60, "final", 13, LIME, weight=700)


def pct(a, b, lift, s, color=LW):
    return txt((CX[a - 1] + CX[b - 1]) / 2, CY - 24 - lift - 8, s, 15, color, code=True, weight=700)


e3, e4, e5 = F.BY[3], F.BY[4], F.BY[5]
assert (e2["final"], e3["final"], e4["final"], e5["final"]) == (1, 1, 1, 4)

t_one, t_ep2, t_eight, t_just, t_final, t_str, t_ep3, t_six, t_none = (
    T(11, "checkpoint one", 0.6), T(11, "epoch two", 2.8), T(11, "eight", 3.6), T(11, "two becomes", 6.6), T(11, "one becomes", 8.0),
    T(11, "straight", 9.4), T(11, "epoch three", 11.2), T(11, "six", 12.0), T(11, "nothing", 13.6))
NX = {1: 66, 2: 180, 3: 294}


def box(n, fill=LW):
    return cp(NX[n], CY, n, fill, w=50)


def under(n, s, color=LIME):
    return txt(NX[n], CY + 40, s, 14, color, weight=600)


def share_at(a, b, s, color):
    return txt((NX[a] + NX[b]) / 2, CY - 74, s, 17, color, code=True, weight=700)


figs["NextLink"] = both(
    g("fade", 0.2, box(1) + box(2) + box(3)),
    g("fade", t_one, box(1, LIME)), during(t_one, t_final, under(1, "justified")),
    arc(NX[1] + 8, NX[2] - 8, CY - 24, 36, t_eight),
    g("fade", t_eight + 0.4, share_at(1, 2, f"{e2['share']}%", LW)),
    g("pop", t_just + 0.2, box(2, LIME) + under(2, "justified")),
    g("pop", t_final + 0.2, lock(NX[1], CY + 33) + txt(NX[1], CY + 60, "final", 14, LIME, weight=700)),
    g("fade", t_str, txt(180, 260, "linked straight to the next: final", 14, LW, weight=600)),
    arc(NX[2] + 8, NX[3] - 8, CY - 24, 36, t_six, CORAL, True),
    g("fade", t_six + 0.3, share_at(2, 3, f"{e3['share']}%", CORAL)),
    g("fade", t_none, under(3, "no change", CORAL)),
    during(t_ep2, t_ep3, txt(180, 40, "epoch 2", 16, LW, weight=600)),
    g("fade", t_ep3, txt(180, 40, "epoch 3", 16, LW, weight=600)),
)

t_three, t_ep4, t_24, t_four, t_stay, t_skip, t_ep5, t_45, t_now, t_all = (
    T(12, "six in ten", 0.6), T(12, "epoch four", 2.2), T(12, "link two", 3.6), T(12, "four is justified", 5.0), T(12, "two stays", 6.6),
    T(12, "skipped", 8.6), T(12, "epoch five", 9.8), T(12, "four links", 10.8), T(12, "now four", 12.2), T(12, "everything", 13.6))
figs["SkippedLink"] = both(
    g("fade", 0.1, justified(1) + final_tag(1)),
    g("fade", 0.1, justified(2)),
    during(0.1, t_now + 0.9, tag(2, "justified")),
    g("fade", 0.1, plain(3) + plain(4) + plain(5)),
    g("fade", t_three, block(CX[2], CY, "3", MID, MUT, w=42, h=38, fs=18)),
    during(t_three, t_all, tag(3, f"only {e3['share']}%", CORAL)),
    arc(CX[1], CX[3] - 8, CY - 24, 62, t_24),
    g("fade", t_24 + 0.4, pct(2, 4, 62, f"{e4['share']}%")),
    g("pop", t_four, justified(4)), during(t_four, t_now, tag(4, "justified")),
    during(t_stay, t_all, rect(CX[1] - 25, CY - 23, 50, 46, "none", 11, CORAL, 3)),
    g("fade", t_skip, txt(CX[2], CY - 34, "skips 3", 13, CORAL, weight=600)),
    arc(CX[3] + 8, CX[4] - 4, CY - 24, 30, t_45),
    g("fade", t_45 + 0.4, pct(4, 5, 30, f"{e5['share']}%")),
    g("pop", t_45 + 0.6, justified(5) + tag(5, "justified")),
    g("pop", t_now + 0.3, final_tag(4)),
    g("pop", t_all + 0.1, final_tag(2) + final_tag(3)),
    g("fade", t_all + 0.1, block(CX[2], CY, "3", LIME, G, w=42, h=38, fs=18)),
    g("grow", t_all + 0.4, rect(CX[0] - 22, 244, CX[3] - CX[0] + 44, 8, LIME, 4)),
    cap(f"final up to {e5['final']}", t_all + 0.8, 278),
    during(t_ep4, t_ep5, txt(180, 24, "epoch 4", 16, LW, weight=600)),
    g("fade", t_ep5, txt(180, 24, "epoch 5", 16, LW, weight=600)),
)

# ---------- 13 the two forbidden votes ----------
t_two, t_dbl, t_same, t_sur, t_wrap, t_14, t_23, t_break = (
    T(13, "two rules", 0.6), T(13, "double", 1.8), T(13, "same epoch", 4.4), T(13, "surround", 5.6), T(13, "wrap", 7.0),
    T(13, "from one to four", 8.6), T(13, "from two to three", 10.2), T(13, "slashed", 12.4))


def slip(x, y, s):
    return rect(x - 52, y - 16, 104, 32, LW, 7) + txt(x, y + 5, s, 14, G, code=True, weight=600)


assert S.evidence(*S.DOUBLE) and S.is_slashable(S.OUTER, S.INNER)
QX = {1: 60, 2: 140, 3: 220, 4: 300}
figs["ForbiddenVotes"] = both(
    g("fade", t_dbl, txt(14, 24, "double vote", 15, CORAL, "start", weight=700)),
    g("up", t_dbl + 0.3, slip(94, 58, f"epoch {S.DOUBLE[0][1]}: {S.DOUBLE[0][2]}")),
    g("up", t_dbl + 0.8, slip(266, 58, f"epoch {S.DOUBLE[1][1]}: {S.DOUBLE[1][2]}")),
    g("pop", t_same, txt(180, 68, "✗", 28, CORAL, weight=700)),
    g("fade", t_same, txt(180, 94, "same epoch, two targets", 13, LW)),
    line(14, 112, 346, 112, MID, 2),
    g("fade", t_sur, txt(14, 136, "surround vote", 15, CORAL, "start", weight=700)),
    g("fade", t_sur + 0.2, "".join(cp(x, 240, n, w=38) for n, x in QX.items())),
    arc(QX[1], QX[4], 218, 40, t_14, CORAL),
    g("fade", t_14 + 0.4, txt(180, 170, f"{S.OUTER[0]} → {S.OUTER[1]}", 15, CORAL, code=True, weight=700)),
    arc(QX[2], QX[3], 218, 15, t_23, LW),
    g("fade", t_23 + 0.4, txt(180, 196, f"{S.INNER[0]} → {S.INNER[1]}", 14, LW, code=True, weight=700)),
    cap("break either: slashable", t_break, 286, CORAL),
)

# ---------- 14 why surround matters ----------
t_a, t_fin, t_b, t_riv, t_both, t_diff, t_no, t_only, t_third = (
    T(14, "v1 to v4", 0.6), T(14, "finalizes two", 2.8), T(14, "v3 to v6", 4.4), T(14, "rival", 6.4), T(14, "signed both", 8.4),
    T(14, "targets differ", 9.8), T(14, "no double", 11.0), T(14, "only the", 12.6), T(14, "a third", 14.4))
VX = {v: 40 + 56 * i for i, v in enumerate(S.VALIDATORS)}


def who(v, fill=LW, ink=G):
    return circle(VX[v], 118, 19, fill) + txt(VX[v], 123, v, 13, ink, code=True, weight=700)


def brace(a, b, y, way, color):
    return f'<path d="M{VX[a] - 20:g} {y + way:g} V{y:g} H{VX[b] + 20:g} V{y + way:g}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'


assert S.SIDE_A == ["V1", "V2", "V3", "V4"] and S.SIDE_B == ["V3", "V4", "V5", "V6"]
figs["SurroundCatch"] = both(
    g("fade", 0.2, "".join(who(v) for v in S.VALIDATORS)),
    g("fade", t_a, brace("V1", "V4", 82, 10, LIME) + txt(124, 68, f"link {S.INNER[0]} → {S.INNER[1]}", 15, LIME, code=True, weight=700)),
    g("pop", t_fin, rect(56, 18, 136, 28, P, 14, LIME, 1.8) + lock(78, 30) + txt(134, 37, "2 is final", 14, LW, weight=700)),
    g("fade", t_b, brace("V3", "V6", 154, -10, CORAL) + txt(236, 178, f"link {S.OUTER[0]} → {S.OUTER[1]}", 15, CORAL, code=True, weight=700)),
    g("fade", t_riv, txt(236, 197, "on a rival chain", 13, MUT)),
    g("pop", t_both, "".join(who(v, CORAL, INK) for v in S.BOTH)),
    g("fade", t_diff, txt(30, 228, f"targets {S.INNER[1]} and {S.OUTER[1]}", 14, LW, "start", weight=600)),
    g("pop", t_no, txt(330, 228, "double vote? no", 14, MUT, "end", weight=600)),
    g("pop", t_only, txt(330, 252, "surround? yes ✓", 14, LIME, "end", weight=700)),
    cap(f"{len(S.BOTH)} of {len(S.VALIDATORS)}: a third, slashable", t_third, 284, CORAL),
)

# ---------- 15 the floor ----------
t_walk, t_start, t_branch, t_more, t_heavy, t_left = (T(15, "head walk", 0.6), T(15, "starts at the last", 3.2), T(15, "branch that", 5.4),
                                                      T(15, "more votes", 8.0), T(15, "right branch", 9.4), T(15, "stays on the left", 11.2))
LP = {"O": (180, 246), "J": (100, 186), "K": (262, 186), "L": (262, 118), "A": (60, 118), "B": (146, 118)}
low_w = {b: H.weight(H.LOW_TREE, H.LOW_VOTES, b) for b in "JKALB"}
assert H.LOW_HEAD == "A" and low_w["K"] == 6 and low_w["J"] == 4


def ledge(a, b, color=MUT):
    (x1, y1), (x2, y2) = LP[a], LP[b]
    return line(x1, y1 - 16, x2, y2 + 16, color)


def ldots(b):
    n = len(votes_of(H.LOW_VOTES, b))
    x, y = LP[b]
    return "".join(circle(x + (i - (n - 1) / 2) * 16, y - 29, 6, LW) for i in range(n))


right = ledge("O", "K") + ledge("K", "L") + block(*LP["K"], "K") + block(*LP["L"], "L")
right_off = ledge("O", "K", MID) + ledge("K", "L", MID) + block(*LP["K"], "K", MID, MUT) + block(*LP["L"], "L", MID, MUT)
figs["CheckpointFloor"] = both(
    g("fade", 0.1, ledge("O", "J") + ledge("J", "A") + ledge("J", "B") + "".join(block(*LP[b], b) for b in "OJAB") + right),
    g("fade", 0.3, ldots("A") + ldots("B") + ldots("L")),
    during(0.4, t_start, txt(180, 282, "first block: not the start", 13, MUT)),
    g("fade", t_start + 0.2, block(*LP["J"], "J", LIME, G) + txt(126, 191, "justified", 13, LIME, "start", weight=700)),
    g("pop", t_start + 0.4, txt(48, 236, "walk starts", 13, LIME, weight=700) + txt(48, 252, "here", 13, LIME, weight=700)
      + line(62, 222, 78, 202, LIME)),
    g("fade", t_branch, right_off),
    g("pop", t_more, badge(302, 186, low_w["K"], CORAL, INK, CORAL)),
    g("pop", t_more + 0.3, badge(60, 186, low_w["J"], LIME, G, LIME)),
    g("fade", t_heavy, txt(292, 238, "never checked", 14, CORAL, weight=700)),
    g("fade", t_left, ledge("J", "A", LIME) + block(*LP["A"], "A", LIME, G)),
    g("pop", t_left + 0.2, txt(60, 56, "head", 16, LIME, weight=700) + line(60, 62, 60, 76, LIME)),
    cap(f"{low_w['K']} votes lose to {low_w['J']}", t_left + 0.6, 286),
)

# ---------- 16 finality stalls, blocks go on ----------
t_six, t_reach, t_new, t_rule, t_keep, t_other, t_stop, t_later = (
    T(16, "six", 0.8), T(16, "two thirds", 3.0), T(16, "nothing new", 4.4), T(16, "head rule", 6.0), T(16, "keep coming", 8.0),
    T(16, "votes on every", 9.6), T(16, "would stop", 11.4), T(16, "catch up", 13.4))
share = e3["share"]
assert share == 60
BX, BW = 30, 300
tick = BX + BW * 2 / 3


def sq(x, y, fill=LW):
    return rect(x - 11, y - 11, 22, 22, fill, 5)


row1 = "".join(sq(32 + 34 * i, 126) + (line(32 + 34 * (i - 1) + 11, 126, 32 + 34 * i - 11, 126, MUT, 2) if i else "") for i in range(3))
grown = "".join(g("pop", t_keep + 0.35 * k, line(32 + 34 * (i - 1) + 11, 126, 32 + 34 * i - 11, 126, LIME, 2) + sq(32 + 34 * i, 126, LIME))
                for k, i in enumerate(range(3, 10)))
figs["StallGrows"] = both(
    g("fade", 0.2, rect(BX, 34, BW, 20, MID, 6) + txt(BX, 24, "stake voting", 13, MUT, "start")),
    g("grow", t_six, rect(BX, 34, BW * share / 100, 20, CORAL, 6)),
    g("fade", t_six + 0.6, txt(BX + 10, 49, f"{share}%", 14, INK, "start", code=True, weight=700)),
    g("fade", t_reach, line(tick, 28, tick, 60, LW, 3) + txt(tick, 76, "2/3", 14, LW, code=True, weight=600)),
    g("fade", 0.3, txt(20, 102, "Ethereum", 15, LW, "start", weight=700) + row1),
    g("pop", t_new, lock(66, 151) + txt(82, 162, "final stays here", 13, LIME, "start", weight=700)),
    grown,
    g("fade", 0.4, txt(20, 204, "votes on every block", 15, LW, "start", weight=700)
      + "".join(sq(32 + 34 * i, 228) + (line(32 + 34 * (i - 1) + 11, 228, 32 + 34 * i - 11, 228, MUT, 2) if i else "") for i in range(3))),
    g("pop", t_stop, rect(122, 217, 6, 22, CORAL, 2) + rect(134, 217, 6, 22, CORAL, 2) + txt(150, 233, "stops", 14, CORAL, "start", weight=700)),
    cap("finality can catch up later", t_later, 280),
)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert not re.search(r"<[a-z]+[^>]*\sclass=\"[^\"]*\"[^>]*\sclass=", body), name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures", "(timed)" if CARDS else "(placeholder times)")
