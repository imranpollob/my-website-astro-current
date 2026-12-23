"""Generate the bc-bft-quorums short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-bft-quorums/figures.py src/components/shorts/figures/bc-bft-quorums
Every vote, overlap, quorum size and weight comes from sims/*.out, which scripts/lang/check.py compares
with real runs. Animation timings come from the narration's word timings in
public/shorts/bc-bft-quorums/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-bft-quorums"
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
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


OVL, WLK, BND, STK = read("overlap.out"), read("walk.out"), read("bounds.out"), read("stake.out")


def ids(s):
    return [int(x[1:]) for x in s.split()]


QUORUMS = [ids(q) for (q,) in find(OVL, r"quorum (.+)")]
TA, TB, TSHARE = (ids(x) for x in find(OVL, r"n 3 q 2 groups (.+) and (.+) share (.+)")[0])
WALK = {}
for tag, q, bob, br, carol, cr in find(WLK, r"(\w+): q (\d) bob (.*?) (passes|fails) carol (.*?) ?(passes|fails)"):
    WALK[tag] = (int(q), ids(bob), br == "passes", ids(carol), cr == "passes")
LINE = {int(n): (int(lo), int(up), [int(x) for x in al.split(", ") if x])
        for n, lo, up, al in find(BND, r"line n (\d) f 1 safe from (\d) live up to (\d) allowed \[(.*)\]")}
RECIPE = [tuple(map(int, r)) for r in find(BND, r"recipe f (\d) n (\d+) q (\d) overlap (\d)")]
HUNDRED = [tuple(map(int, r)) for r in find(BND, r"hundred q (\d+) overlap (\d+) liars (\d+) honest (\d+)")]
WEIGHTS = [int(x) for x in find(STK, r"weights (.+) total \d+")[0][0].split()]
NEED, REST = map(int, find(STK, r"need (\d+) without V1 (\d+)")[0])

# The narration says these numbers, so they must stay as they are.
assert all(3 * q > 2 * n for _, n, q, _ in RECIPE)  # just over two thirds
assert len(QUORUMS) == 4 and all(len(q) == 3 for q in QUORUMS)
assert (TA, TB, TSHARE) == ([1, 3], [2, 3], [3])
assert WALK["small"] == (2, [1, 2], True, [3, 4], True)
assert WALK["walk"] == (3, [1, 2, 4], True, [3, 4], False)
assert WALK["three"] == (2, [1, 3], True, [2, 3], True)
assert WALK["liars"] == (3, [1, 3, 4], True, [2, 3, 4], True)
assert WALK["silent"][1:] == ([1, 2], False, [], False)
assert LINE == {3: (3, 2, []), 4: (3, 3, [3])}
assert RECIPE == [(1, 4, 3, 2), (2, 7, 5, 3), (3, 10, 7, 4)]
assert HUNDRED == [(51, 2, 33, 0), (67, 34, 33, 1)]
assert WEIGHTS == [40, 20, 20, 20] and (NEED, REST) == (67, 60)


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + g("fade", t + 0.25, new)


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="4 4"'
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 5"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def voter(x, y, i, liar=False, r=22, edge=None):
    """A validator: a disc with its name. Mallory's validator is coral."""
    fill, ink = (CORAL, INK) if liar else (LW, G)
    return circle(x, y, r, fill, edge, 3) + bold(x, y + 5, f"V{i}", 14, ink)


def mallory(x, y, i=None):
    return bold(x, y, "Mallory's", 12, CORAL)


def ghost(x, y, r=13):
    return circle(x, y, r, P, MID, 2, True)


def token(x, y, i, liar=False, r=13):
    """A yes vote: a small disc carrying the voter's name."""
    fill, ink = (CORAL, INK) if liar else (LIME, G)
    return circle(x, y, r, fill) + bold(x, y + 4.3, f"V{i}", 12, ink)


def block(x, y, who, w=132, h=34):
    """One of the two rival blocks. Bob's is light, Carol's is dark with a light edge."""
    fill, ink, edge = (LW, G, LW) if who == "Bob" else (P, LW, LW)
    return rect(x, y, w, h, fill, 8, edge) + bold(x + w / 2, y + h / 2 + 5, f"pays {who}", 14, ink)


def stamp(x, y, s, good=True, w=None, fs=13):
    w = w or len(s) * fs * 0.6 + 22
    fill, ink = (LIME, G) if good else (CORAL, INK)
    return rect(x - w / 2, y - 14, w, 28, fill, 8) + bold(x, y + fs * 0.36, s, fs, ink)


def slots(cx, y, n, gap=32):
    """x positions of n vote places centred on cx."""
    return [cx - gap * (n - 1) / 2 + gap * i for i in range(n)]


def both(*parts):
    return "\n".join(parts)


XS4 = [54, 138, 222, 306]  # four validators in a row
figs = {}

# ---------- card 1: cover ----------
figs["Cover"] = both(
    *[g("pop", 0.1 + 0.12 * i, voter(x, 74, i + 1, i == 3, 28)) for i, x in enumerate(XS4)],
    g("fade", 0.6, mallory(306, 122)),
    g("up", 0.7, rect(40, 150, 280, 62, P, 14, MID)),
    *[g("pop", 1.0 + 0.3 * i, token(x, 181, i + 1, False, 19)) for i, x in enumerate(slots(180, 181, 3, 66))],
    g("fade", 2.0, line("M290 142 V224", CORAL, 3, True)),
    cap("enough yes votes?", 2.2, 262, LIME, 18),
)

# ---------- card 2: four voters, one of them Mallory's ----------
t_liar = T(2, "mallory controls", 3.0)
t_two = T(2, "tell each one", 4.5)
t_bob = T(2, "one pays bob", 7.0)
t_car = T(2, "one pays carol", 8.2)
t_q = T(2, "how many", 9.5)
figs["FourVoters"] = both(
    *[g("pop", 0.2 + 0.2 * i, voter(x, 48, i + 1)) for i, x in enumerate(XS4[:3])],
    g("out", t_liar, g("pop", 0.8, voter(306, 48, 4))),
    g("pop", t_liar, voter(306, 48, 4, True)),
    g("fade", t_liar, mallory(306, 18)),
    *[drawn(f"M{288 - 3 * i} {66 + 3 * i} Q{(XS4[i] + 306) / 2} {132 - 8 * i} {XS4[i] + 8} 72", t_two + 0.3 * i, CORAL, 2.5) for i in range(3)],
    g("up", t_bob, block(32, 150, "Bob", 136, 44)),
    g("up", t_car, block(192, 150, "Carol", 136, 44)),
    g("pop", t_q, rect(84, 214, 192, 46, P, 12, LIME) + bold(180, 244, "? yes votes", 20, LIME)),
    cap("how many is enough?", t_q + 0.5, 284),
)

# ---------- card 4: a quorum ----------
t_bft = T(4, "voting that survives", 2.5)
t_q = T(4, "enough yes votes", 5.5)
t_name = T(4, "called a quorum", 6.5)
t_one = T(4, "honest validator", 8.0)
figs["QuorumLine"] = both(
    g("fade", 0.2, bold(180, 26, "a block needs yes votes", 14, LW)),
    g("up", 0.4, block(114, 38, "Bob")),
    g("fade", 0.6, rect(52, 100, 256, 54, P, 12, MID)),
    *[g("fade", 0.8, ghost(x, 127, 17)) for x in slots(180, 127, 4, 62)],
    *[move(t_q + 0.35 * i, t_q + 0.35 * i + 0.1, 0, -52, token(x, 127, i + 1, False, 17))
      for i, x in enumerate(slots(180, 127, 4, 62)[:3])],
    g("fade", t_name, line("M242 90 V166", LIME, 3, True) + bold(242, 184, "quorum", 15, LIME)),
    g("up", t_one, rect(20, 204, 320, 46, P, 12, LIME) + bold(180, 232, "one yes per honest voter, per round", 14, LW)),
    cap("Byzantine fault tolerant: BFT", t_bft, 280, MUT, 14),
)


# ---------- cards 5 to 7: ballot rows ----------
def ballot(y, who, n_places, fill_times, voters, liars=(), t0=0.3, need=None, x0=176):
    """A rival block on the left, and its yes votes arriving on the right."""
    xs = [x0 + 38 * i for i in range(n_places)]
    out = [g("up", t0, block(12, y - 19, who, 110, 38))]
    out += [g("fade", t0 + 0.2, ghost(x, y)) for x in xs]
    out += [g("pop", t, token(x, y, v, v in liars)) for x, v, t in zip(xs, voters, fill_times)]
    return "".join(out)


t_q2 = T(5, "quorum of two", 1.5)
t_b = T(5, "v1 and v2", 3.0)
t_c = T(5, "v3 and v4", 5.0)
t_pass = T(5, "both blocks pass", 7.0)
t_nolie = T(5, "nobody lied", 8.5)
t_safe = T(5, "safety is broken", 10.0)
q, bob, _, carol, _ = WALK["small"]
figs["TooSmall"] = both(
    g("fade", t_q2, bold(180, 30, f"quorum: {q} of 4", 16, LIME)),
    ballot(92, "Bob", q, [t_b, t_b + 0.4], bob, x0=166),
    ballot(160, "Carol", q, [t_c, t_c + 0.4], carol, x0=166),
    g("pop", t_pass, stamp(300, 92, "passes")),
    g("pop", t_pass + 0.3, stamp(300, 160, "passes")),
    g("fade", t_nolie, txt(180, 210, "each validator voted once", 14, MUT)),
    g("pop", t_safe, stamp(180, 250, "two histories: safety broken", False, 260, 15)),
)

t_all = T(6, "all four", 1.0)
t_mute = T(6, "says nothing", 5.0)
t_three = T(6, "three votes", 6.0)
t_wait = T(6, "waits forever", 8.0)
t_only = T(6, "wait for only", 11.0)
xs = slots(180, 0, 4, 64)
figs["TooBig"] = both(
    g("fade", t_all, bold(180, 28, "quorum: 4 of 4", 16, LIME)),
    g("up", 0.3, block(114, 40, "Bob")),
    g("fade", 0.6, rect(40, 92, 280, 56, P, 12, MID)),
    *[g("fade", 0.8, ghost(x, 120, 18)) for x in xs],
    *[g("pop", t_three + 0.3 * i, token(x, 120, i + 1, False, 18)) for i, x in enumerate(xs[:3])],
    g("pop", t_mute, voter(xs[3], 180, 4, True, 20)),
    g("fade", t_mute, bold(xs[3] - 62, 185, "silent", 14, CORAL)),
    g("pop", t_wait, stamp(150, 228, "waits forever", False, 160, 15)),
    g("fade", t_only, bold(180, 262, "1 may be faulty: wait for only 3", 15, LIME)),
    g("fade", t_only + 0.4, txt(180, 284, "faulty can mean silent", 13, MUT)),
)

# ---------- card 7: every pair of quorums of three shares two ----------
t_cnt = T(7, "count any two groups", 2.5)
t_four = T(7, "four voters", 5.0)
t_share = T(7, "share at least two", 8.0)
t_slide = T(7, "slide the groups", 10.0)
COL = dict(zip((1, 2, 3, 4), slots(212, 0, 4, 68)))


def members_row(y, members, fill):
    return "".join(circle(COL[i], y, 16, fill) + bold(COL[i], y + 5, f"V{i}", 13, G) if i in members else ghost(COL[i], y, 16)
                   for i in COL)


def pair_view(a, b):
    shared = sorted(set(a) & set(b))
    assert len(shared) == 2
    boxes = "".join(rect(COL[i] - 26, 80, 52, 128, P, 26, LIME, 3) for i in shared)
    return boxes + members_row(114, a, LIME) + members_row(174, b, LW), shared


PAIRS = [(QUORUMS[0], QUORUMS[3]), (QUORUMS[2], QUORUMS[1]), (QUORUMS[3], QUORUMS[2])]
views = [pair_view(a, b) for a, b in PAIRS]
times = [t_share, t_slide + 0.3, t_slide + 1.8]
start = members_row(114, QUORUMS[0], LIME) + members_row(174, QUORUMS[3], LW)
layers = [during(t_cnt, times[0] - 0.1, start)]
for k, ((art, shared), t) in enumerate(zip(views, times)):
    body = art + bold(180, 240, f"both hold V{shared[0]} and V{shared[1]}", 16, LIME)
    layers.append(during(t, times[k + 1] - 0.1, body) if k < 2 else g("fade", t, body))
figs["ShareTwo"] = both(
    g("fade", 0.3, bold(180, 34, "quorum: 3 of 4", 16, LW)),
    g("fade", t_cnt, txt(52, 119, "group A", 14, LIME, weight=600) + txt(52, 179, "group B", 14, LW, weight=600)),
    g("fade", t_four, "".join(txt(COL[i], 66, f"V{i}", 14, MUT, weight=600) for i in COL)),
    *layers,
    cap("any two quorums of three share two", t_share + 0.3, 276, LIME, 14),
)

# ---------- card 8: the walk ----------
q, bob, bob_ok, carol, carol_ok = WALK["walk"]
assert bob_ok and not carol_ok
t_both = T(8, "votes for both", 2.0)
t_v12 = T(8, "v1 and v2", 3.5)
t_gets = T(8, "gets three", 5.5)
t_crl = T(8, "carols block", 7.5)
t_v3 = T(8, "v3 votes", 9.0)
t_mal = T(8, "mallory adds", 10.5)
t_third = T(8, "third vote", 12.0)
t_already = T(8, "both already", 14.0)
t_stop = T(8, "stops at two", 15.5)
xs = [176, 214, 252]
figs["WalkVotes"] = both(
    g("fade", 0.2, bold(180, 30, "quorum: 3", 16, LIME)),
    g("up", 0.3, block(12, 63, "Bob", 110, 38)),
    g("up", 0.5, block(12, 143, "Carol", 110, 38)),
    *[g("fade", 0.7, ghost(x, 82) + ghost(x, 162)) for x in xs],
    g("pop", t_both, token(xs[0], 82, 4, True)),
    g("pop", t_v12, token(xs[1], 82, 1)),
    g("pop", t_v12 + 0.4, token(xs[2], 82, 2)),
    g("pop", t_gets, stamp(310, 82, "passes")),
    g("pop", t_v3, token(xs[0], 162, 3)),
    g("pop", t_mal, token(xs[1], 162, 4, True)),
    g("fade", t_third, circle(xs[2], 162, 17, "none", CORAL, 3, True) + bold(xs[2], 167, "?", 14, CORAL)),
    g("fade", t_already, line(f"M{xs[1] - 4} 101 L{xs[2] - 6} 138 M{xs[2]} 101 L{xs[2]} 138", MUT, 2, True)
      + txt(180, 222, "V1 and V2 already voted for Bob", 14, LW, weight=600)),
    g("pop", t_stop, stamp(310, 162, "stops", False)),
    cap("an honest voter is in both groups", t_stop + 0.5, 270),
)

# ---------- card 9: three validators ----------
q, bob, _, carol, _ = WALK["three"]
t_drop = T(9, "three validators", 1.0)
t_two = T(9, "only wait for two", 3.5)
t_h1 = T(9, "v1 and v3", 6.0)
t_h2 = T(9, "v2 and v3", 8.0)
t_only = T(9, "only voter in both", 10.0)
t_pass = T(9, "both blocks pass", 13.0)
V3 = {1: (72, 98), 2: (288, 98), 3: (180, 98)}
figs["ThreeOnly"] = both(
    g("fade", t_drop, bold(180, 24, "3 validators, quorum 2", 15, LIME)),
    g("fade", t_h1, rect(30, 58, 192, 80, "none", 40, LIME, 3)),
    g("fade", t_h2, rect(138, 64, 192, 68, "none", 34, LW, 3)),
    *[g("pop", 0.2 + 0.2 * i, voter(*V3[i], i, i == 3)) for i in (1, 2, 3)],
    g("fade", 0.8, mallory(180, 50)),
    g("up", t_h1 + 0.3, block(30, 160, "Bob", 132, 36)),
    g("up", t_h2 + 0.3, block(198, 160, "Carol", 132, 36)),
    g("fade", t_only, drawn("M180 140 V150", t_only, CORAL) + bold(180, 221, "shared: only the liar", 16, CORAL)),
    g("pop", t_pass, stamp(96, 252, "passes")),
    g("pop", t_pass + 0.3, stamp(264, 252, "passes")),
    g("fade", t_pass + 0.7, txt(180, 286, "V1 and V2 have not heard each other", 13, MUT)),
)

# ---------- card 10: the two limits on a quorum ----------
t_most = T(10, "at most", 1.5)
t_share = T(10, "must share", 6.0)
t_need = T(10, "three f plus one", 10.0)
t_four = T(10, "four validators", 12.0)


def numline(y, n, t_line, t_live, t_safe, t_res):
    lo, up, allowed = LINE[n]
    X = lambda q: 110 + 62 * (q - 1)
    out = g("fade", t_line, bold(48, y + 5, f"n = {n}", 15, LW)
            + line(f"M{X(1) - 10} {y} H{X(4) + 10}" if n == 4 else f"M{X(1) - 10} {y} H{X(3) + 10}", MID, 4)
            + "".join(circle(X(q), y, 14, P, MUT, 2) + bold(X(q), y + 5, str(q), 13, LW) for q in range(1, n + 1)))
    out += g("fade", t_live, rect(X(1) - 20, y - 30, X(up) - X(1) + 40, 12, LW, 6))
    out += g("fade", t_safe, rect(X(lo) - 20, y + 19, X(n) - X(lo) + 40, 12, LIME, 6))
    if allowed:
        out += g("pop", t_res, "".join(circle(X(a), y, 17, LIME) + bold(X(a), y + 5, str(a), 14, G) for a in allowed))
    else:
        out += g("pop", t_res, stamp(315, y, "none", False, 58))
    return out


figs["TwoLimits"] = both(
    g("fade", t_most, rect(30, 14, 14, 12, LW, 4) + txt(52, 25, "never stalls: q ≤ n − f", 13, LW, "start")),
    g("fade", t_share, rect(30, 36, 14, 12, LIME, 4) + txt(52, 47, "safe: any two share more than f", 13, LIME, "start")),
    numline(104, 3, 0.3, t_most, t_share, t_need),
    numline(182, 4, 0.5, t_most + 0.3, t_share + 0.3, t_four),
    g("fade", t_need + 0.8, bold(180, 246, "both rules fit only when n ≥ 3f + 1", 16, LIME)),
    g("fade", t_need + 1.2, txt(180, 272, "f = 1 in this picture", 13, MUT)),
)

# ---------- card 11: the recipe ----------
t_rec = T(11, "three f plus one", 2.0)
t_over = T(11, "just over two thirds", 4.0)
t_4 = T(11, "four need three", 5.0)
t_7 = T(11, "seven need five", 6.5)
t_10 = T(11, "ten need seven", 8.0)
t_ov = T(11, "share f plus one", 11.0)
rows = [g("fade", t_rec, bold(90, 28, "n = 3f + 1", 17, LW) + bold(262, 28, "quorum = 2f + 1", 17, LIME))]
for k, ((f, n, q, ov), t) in enumerate(zip(RECIPE, [t_4, t_7, t_10])):
    y = 74 + 62 * k
    sq = "".join(rect(70 + 26 * i, y - 13, 22, 26, MID, 5) for i in range(n))
    rows.append(g("fade", t, sq + bold(34, y + 5, f"f = {f}", 14, MUT)))
    rows.append(g("fade", t + 0.3, "".join(rect(70 + 26 * i, y - 13, 22, 26, LIME, 5) for i in range(q))))
    rows.append(g("fade", t + 0.3, txt(70, y + 32, f"{n} validators, wait for {q}", 13, LW, "start")))
    rows.append(g("fade", t_ov + 0.2 * k, txt(338, y + 32, f"share {ov}", 13, LIME, "end", weight=600)))
rows.append(g("fade", t_over, txt(180, 50, "2f + 1 of 3f + 1: just over two thirds", 13, MUT)))
figs["RecipeBars"] = both(*rows, cap("in each shared set, one is honest", t_ov + 0.9, 280))

# ---------- card 12: crash only ----------
t_crash = T(12, "only crash", 2.0)
t_never = T(12, "never says", 4.0)
t_wait = T(12, "two f plus one", 7.0)
t_shared = T(12, "shared voter", 9.5)
t_safe = T(12, "votes twice", 11.0)
figs["CrashOnly"] = both(
    g("fade", 0.2, bold(180, 24, "crashes only: 3 nodes, quorum 2", 15, LIME)),
    g("fade", t_shared, rect(30, 58, 192, 80, "none", 40, LIME, 3)),
    g("fade", t_shared + 0.3, rect(138, 64, 192, 68, "none", 34, LW, 3)),
    *[g("pop", 0.3 + 0.2 * i, voter(*V3[i], i)) for i in (1, 2, 3)],
    g("fade", t_shared + 0.8, circle(180, 98, 27, "none", LIME, 4) + bold(180, 160, "shared voter is not lying", 15, LW)),
    g("up", t_crash, rect(20, 180, 150, 48, P, 10, MID) + bold(95, 201, "crashes only", 14, LW) + txt(95, 219, "2f + 1 nodes", 13, MUT)),
    g("up", t_safe, rect(190, 180, 150, 48, P, 10, CORAL) + bold(265, 201, "can lie", 14, CORAL) + txt(265, 219, "3f + 1 nodes", 13, MUT)),
    cap("silence is easier than lies", t_safe + 0.8, 268),
)

# ---------- card 13: a majority is not enough ----------
t_h = T(13, "a hundred validators", 2.0)
t_l = T(13, "thirty three liars", 3.5)
t_51 = T(13, "fifty one", 5.5)
t_two = T(13, "only two", 7.5)
t_both = T(13, "both can be liars", 9.0)
t_67 = T(13, "sixty seven", 11.0)
t_34 = T(13, "thirty four", 13.0)
W = 3.2  # pixels per validator


def span(y, a, b, color, t):
    return g("grow", t, rect(20 + W * a, y, W * (b - a), 18, color, 4))


def overlap_view(y, q, share, t_q, t_s, t_after, label, good):
    n = 100
    out = [g("fade", t_q - 0.2, rect(20, y, W * n, 18, P, 4) + rect(20, y + 24, W * n, 18, P, 4))]
    out += [span(y, 0, q, LIME, t_q), span(y + 24, n - q, n, LW, t_q + 0.3)]
    x0, x1 = 20 + W * (n - q), 20 + W * q
    out.append(g("fade", t_s, rect(x0, y - 4, x1 - x0, 50, "none", 4, CORAL if not good else LIME, 3)
                 + bold((x0 + x1) / 2, y + 64, f"share {share}", 14, LIME if good else CORAL)))
    out.append(g("fade", t_after, txt(20, y - 10, label, 13, LW, "start", weight=600)))
    return "".join(out)


(q1, s1, liars, h1), (q2, s2, _, h2) = HUNDRED
figs["HalfNot"] = both(
    g("fade", t_h, bold(180, 22, f"100 validators, {liars} liars", 15, LW)),
    overlap_view(62, q1, s1, t_51, t_two, t_51, f"majority: groups of {q1}", False),
    g("fade", t_both, txt(340, 126, "both can lie", 13, CORAL, "end", weight=600)),
    overlap_view(178, q2, s2, t_67, t_34, t_67, f"groups of {q2}", True),
    g("fade", t_34 + 0.5, txt(340, 242, "1 honest at least", 13, LIME, "end", weight=600)),
    cap("half is not enough", t_34 + 1.0, 286),
)

# ---------- card 14: too many liars ----------
q, bob, bob_ok, carol, carol_ok = WALK["liars"]
t_give = T(14, "give mallory two", 2.0)
t_v1 = T(14, "v1 and both", 4.5)
t_v2 = T(14, "v2 and both", 6.5)
t_all = T(14, "all liars", 8.5)
t_gone = T(14, "safety is gone", 10.0)
t_proof = T(14, "signed both", 12.0)
xs = [166, 204, 242]
figs["TwoLiars"] = both(
    g("fade", t_give, bold(180, 26, "2 liars of 4, quorum 3", 15, CORAL)),
    g("up", 0.3, block(12, 61, "Bob", 110, 38)),
    g("up", 0.5, block(12, 129, "Carol", 110, 38)),
    *[g("fade", 0.7, ghost(x, 80) + ghost(x, 148)) for x in xs],
    g("pop", t_v1, token(xs[0], 80, 1)),
    g("pop", t_v1 + 0.3, token(xs[1], 80, 3, True) + token(xs[2], 80, 4, True)),
    g("pop", t_v2, token(xs[0], 148, 2)),
    g("pop", t_v2 + 0.3, token(xs[1], 148, 3, True) + token(xs[2], 148, 4, True)),
    g("pop", t_v1 + 0.8, stamp(306, 80, "passes")),
    g("pop", t_v2 + 0.8, stamp(306, 148, "passes")),
    g("fade", t_all, rect(186, 61, 75, 106, "none", 12, CORAL, 3) + bold(223, 191, "overlap: all liars", 14, CORAL)),
    g("pop", t_gone, stamp(100, 210, "safety is gone", False, 150, 14)),
    g("up", t_proof, rect(20, 232, 320, 50, P, 12, LIME) + bold(180, 254, "their two signatures are proof", 14, LW)
      + txt(180, 273, "they can be slashed", 13, LIME)),
)

# ---------- card 15: too many silent ----------
t_let = T(15, "go silent", 2.5)
t_two = T(15, "only two votes", 4.0)
t_no = T(15, "no block passes", 6.0)
t_wait = T(15, "voting waits", 9.0)
t_safe = T(15, "safety holds", 11.0)
t_live = T(15, "liveness pauses", 12.0)
xs = slots(180, 0, 4, 64)
figs["TwoSilent"] = both(
    g("up", 0.3, block(114, 20, "Bob")),
    g("fade", 0.5, rect(40, 74, 280, 56, P, 12, MID)),
    *[g("fade", 0.7, ghost(x, 102, 18)) for x in xs],
    g("pop", t_two, token(xs[0], 102, 1, False, 18)),
    g("pop", t_two + 0.3, token(xs[1], 102, 2, False, 18)),
    g("fade", t_let, voter(xs[2], 164, 3, True, 20) + voter(xs[3], 164, 4, True, 20) + bold((xs[2] + xs[3]) / 2, 204, "silent", 14, CORAL)),
    g("fade", t_two + 0.6, txt((xs[0] + xs[1]) / 2, 150, "2 votes, need 3", 14, LW, weight=600)),
    g("pop", t_no, stamp(100, 188, "no block", False, 100, 14)),
    g("up", t_safe, rect(20, 224, 150, 48, P, 10, LIME) + bold(95, 254, "safety holds", 15, LIME)),
    g("up", t_live, rect(190, 224, 150, 48, P, 10, CORAL) + bold(265, 254, "liveness pauses", 15, CORAL)),
)

# ---------- card 16: signatures ----------
t_stop = T(16, "stop mallory forging", 2.0)
t_cannot = T(16, "cannot stop", 4.5)
t_delay = T(16, "delays have no", 7.5)
t_need = T(16, "three f plus one", 10.0)
t_proof = T(16, "dwork", 12.0)


def note(x, y, who, t):
    fill, ink = (LW, G) if who == "Bob" else (P, LW)
    return move(t, t + 0.15, 180 - (x + 60), 0, rect(x, y, 120, 52, fill, 8, LW)
                + bold(x + 60, y + 21, f"yes: {who}", 14, ink) + txt(x + 60, y + 41, "signed V4", 13, G if who == "Bob" else LIME))


figs["SignedTwice"] = both(
    g("pop", 0.3, voter(180, 40, 4, True, 24)),
    g("fade", 0.6, mallory(246, 45)),
    g("fade", t_stop, rect(40, 76, 280, 38, P, 10, MID) + bold(180, 100, "cannot forge V1's vote ✓", 14, LIME)),
    note(30, 132, "Bob", t_cannot),
    note(210, 132, "Carol", t_cannot + 0.5),
    g("fade", t_cannot + 1.2, bold(180, 206, "both signatures are real", 14, CORAL)),
    g("up", t_need, rect(20, 222, 320, 44, P, 12, LIME) + bold(180, 250, "unsure delays: still n ≥ 3f + 1", 15, LW)),
    g("fade", t_proof, txt(180, 288, "Dwork, Lynch, Stockmeyer, 1988", 13, MUT)),
)

# ---------- card 17: stake, not heads ----------
t_stake = T(17, "stake or voting power", 1.5)
t_weight = T(17, "total weight", 5.0)
t_toy = T(17, "v1 holds", 7.0)
t_third = T(17, "more than a third", 9.5)
t_freeze = T(17, "freeze", 11.0)
PX = 3.0
x = 30
bars = []


def stake_bar(x, i, w, fill, ink):
    return (rect(x, 86, PX * w - 4, 46, fill, 8)
            + bold(x + PX * w / 2 - 2, 107, f"V{i + 1}", 14, ink)
            + txt(x + PX * w / 2 - 2, 124, str(w), 13, ink))


for i, w in enumerate(WEIGHTS):
    bars.append(g("fade", t_stake + 0.3 * i, stake_bar(x, i, w, LW, G)))
    if i == 0:  # V1 turns coral when the narration names it
        bars.append(g("fade", t_toy, stake_bar(x, i, w, CORAL, INK)))
    x += PX * w
need_x = 30 + PX * NEED
figs["StakeWeight"] = both(
    g("fade", 0.2, bold(180, 34, "votes weighed by stake", 15, LW)),
    *bars,
    g("fade", t_weight, line(f"M{need_x} 66 V83", LIME, 3) + line(f"M{need_x} 135 V156", LIME, 3) + bold(need_x, 58, f"quorum {NEED}", 14, LIME)),
    g("fade", t_third, line("M30 148 V156 H146 V148", CORAL, 2.5) + bold(88, 176, "over a third", 14, CORAL)),
    g("fade", t_freeze, rect(30, 196, PX * REST - 4, 30, MID, 8) + bold(30 + PX * REST / 2, 216, f"without V1: {REST}", 14, LW)),
    g("pop", t_freeze + 0.6, stamp(180, 254, f"{REST} is below {NEED}: vote frozen", False, 270, 14)),
)

os.makedirs(OUT, exist_ok=True)
for name, svg in figs.items():
    assert "{" not in svg and "}" not in svg, name
    open(os.path.join(OUT, name + ".astro"), "w").write(svg + "\n")
print(len(figs), "figures:", " ".join(sorted(figs)))
