"""Generate the sd-block-builder short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-block-builder/figures.py src/components/shorts/figures/sd-block-builder
Every value, count and curve comes from the toy sims in sims/, which scripts/lang/check.py checks.
Animation timings come from the narration's word timings in
public/shorts/sd-block-builder/audio/manifest.json; without it, placeholders are used.
"""
import contextlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-block-builder"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()):
    import _world as W  # noqa: E402
    import deadline as DL  # noqa: E402  (imports anytime and walk)
    import packing as PK  # noqa: E402
    import walk as WK  # noqa: E402

# ---------- numbers from the sims ----------


def read(name):
    with open(os.path.join(HERE, "sims", name)) as f:
        return f.read()


def find(text, pattern):
    m = re.search(pattern, text, re.M)
    assert m, pattern
    return m.groups()


PACK, RES, EST, WALK = read("packing.out"), read("resim.out"), read("estimates.out"), read("walk.out")
GREEDY_N, BEST_N = find(PACK, r"^example greedy (\d+) best (\d+)$")
SLOTS, MISS1, MISS3 = find(PACK, r"^slots (\d+) bundles \d+ greedy_missed (\d+) rules_missed (\d+)")
ALONE, _ = find(RES, r"^alone alice ([\d.]+) bob ([\d.]+)$")
AFTER = find(RES, r"^after_alice bob (-[\d.]+) reverts$")[0]
BUNDLES, PENDING, SIM_MS, SLOT_S = find(EST, r"^bundles (\d+) pending (\d+) sim_ms (\d+) slot_s (\d+)$")
PASS_S = find(EST, r"^one_pass_s ([\d.]+) core$")[0]
SMALL, SETS = find(EST, r"^sets_of (\d+) bundles (\d+)$")
STEPS = [int(v) for v in re.findall(r"^arrives \w+ block .* value (\d+) gas", WALK, re.M)]
CAP = int(find(WALK, r"gas \d+/(\d+)$")[0])
FINAL, BID, KEEP = find(WALK, r"^final (\d+) bid (\d+) keep (\d+)$")
assert STEPS == [10, 13, 16] and CAP == 10
CURVE = DL.curve
assert " ".join(str(c) for c in CURVE) in read("anytime.out")

ALICE, BOB, CAROL = THREE = PK.three  # the greedy and packing-rule cards
TX1, TX2 = WK.txs  # the walk's bundles and transactions
W_BOB, W_ALICE, W_CAROL = WK.bob, WK.alice, WK.carol
LAST = W.exact(WK.have, CAP)
assert W.value(LAST) == int(FINAL)
SENT = [tuple(int(v) for v in m) for m in re.findall(r"^send (\d+) at_ms (\d+) arrives_ms (\d+) scores (\d+)$", read("deadline.out"), re.M)]
RULE_BLOCKS = [W.greedy(THREE, 10, k) for k in W.RULES]
assert [W.value(b) for b in RULE_BLOCKS] == [10, 10, 13]
assert W.value(W.greedy(THREE, 10, W.by_value)) == int(GREEDY_N) and W.value(W.exact(THREE, 10)) == int(BEST_N)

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


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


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


def arrow(x1, y1, x2, y2, color=LW, w=2.5):
    """A straight horizontal or vertical arrow."""
    if y1 == y2:
        s = 1 if x2 > x1 else -1
        head = f"M{x2 - 7 * s:g} {y2 - 5:g} L{x2:g} {y2:g} L{x2 - 7 * s:g} {y2 + 5:g}"
    else:
        s = 1 if y2 > y1 else -1
        head = f"M{x2 - 5:g} {y2 - 7 * s:g} L{x2:g} {y2:g} L{x2 + 5:g} {y2 - 7 * s:g}"
    return line(f"M{x1:g} {y1:g} L{x2:g} {y2:g} {head}", color, w)


def lock(x, y, color=LIME):
    return (line(f"M{x - 7:g} {y:g} v-6 a7 7 0 0 1 14 0 v6", color, 3) + rect(x - 11, y, 22, 17, color, 4)
            + circle(x, y + 8, 2.5, G))


def person(x, y, name, fill=LW, ink=G, r=25):
    return circle(x, y, r, fill) + txt(x, y + 5, name, 13, ink, weight=600)


def token(x, y, w, h, s, fill=LW, ink=G, fs=13):
    return rect(x, y, w, h, fill, 7) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def bundle_shape(x, y, fill=LW):
    """A bundle: three transactions tied together."""
    return rect(x, y, 56, 24, P, 7, fill) + "".join(rect(x + 7 + 15 * i, y + 6, 12, 12, fill, 3) for i in range(3))


# The pipeline, the same order on every design card.
STAGES = [("inbox", 52), ("sim", 48), ("pack", 48), ("block", 52), ("relay", 52), ("proposer", 64)]


def strip(active, t):
    out, x = [], 9.5
    for i, (name, w) in enumerate(STAGES):
        out.append(rect(x, 8, w, 22, P, 6, MID, 1.5) + txt(x + w / 2, 23.5, name, 12, MUT))
        if name == active:
            out.append(g("pop", t, rect(x, 8, w, 22, LIME, 6) + txt(x + w / 2, 23.5, name, 12, G, weight=600)))
        x += w + 5.0
    return "".join(out)


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
parts = [circle(76, 130, 54, P, LW, 3),
         line("M76 130 L76 90", LW, 4) + line("M76 130 L51 107", LIME, 5) + circle(76, 130, 5, LW),
         g("fade", 0.3, drawn("M76 66 A64 64 0 1 1 30 86", 0.3, LIME, 5)),
         txt(76, 214, f"{SLOT_S} s slot", 14, LW, weight=600),
         rect(168, 46, 172, 178, P, 14, LW, 2.5), txt(254, 70, "next block", 14, MUT)]
assert sorted(b.name for b in LAST) == ["bob", "carol", "tx1", "tx2"]
bricks = [(f"tx  +{TX1.value}", 186, MID, LW), (f"tx  +{TX2.value}", 154, MID, LW),
          (f"Carol  +{W_CAROL.value}", 118, LIME, G), (f"Bob  +{W_BOB.value}", 82, LW, G)]
for i, (name, y, fill, ink) in enumerate(bricks):
    parts.append(g("fade", 0.2 * i, g("drop", 0.2 * i, token(182, y, 144, 28 if i < 2 else 32, name, fill, ink, 14))))
parts.append(g("pop", 1.2, pill(206, 232, 96, 30, f"pays {FINAL}", P, LIME, LIME, 15)))
parts.append(cap("best block, on time", 1.5, y=284))
figs["Cover"] = join(*parts)

# ---------- 2 the problem ----------
t_ab, t_bundle, t_wait, t_prop, t_bid = (T(2, "Alice and Bob", 0.4), T(2, "Each sends", 3.0), T(2, "Ordinary payments", 7.0),
                                         T(2, "This slots validator", 13.0), T(2, "highest bid", 15.0))
parts = [rect(120, 50, 130, 150, P, 14, LW), txt(185, 74, "your builder", 14, LW, weight=600),
         g("pop", t_ab, person(36, 80, "Alice")), g("pop", t_ab + 0.3, person(36, 164, "Bob")),
         g("fade", t_bundle, move(t_bundle + 0.1, -84, -16, bundle_shape(157, 88))),
         g("fade", t_bundle + 0.5, move(t_bundle + 0.6, -84, 26, bundle_shape(157, 122)))]
dots = "".join(circle(136 + 14 * c, 164 + 13 * r, 4.5, MUT) for r in range(3) for c in range(8))
parts.append(g("fade", t_wait, move(t_wait + 0.1, 0, 62, dots)))
parts.append(g("fade", t_wait + 0.3, txt(185, 222, "waiting transactions", 13, MUT)))
parts += [g("pop", t_prop, person(316, 125, "V", LIME) + txt(316, 168, "proposer", 13, LIME, weight=600)),
          g("fade", t_prop + 0.3, arrow(254, 125, 286, 125, LIME, 3)),
          g("pop", t_bid, pill(266, 56, 86, 30, "top bid", P, LIME, LIME, 14)),
          cap("which block do you offer?", t_bid + 0.6, y=270)]
figs["TwoSearchers"] = join(*parts)

# ---------- 3 requirements ----------
t_time, t_whole, t_secret, t_value, t_slot = (T(3, "Your block must be in", 0.3), T(3, "A bundle runs whole", 3.5),
                                              T(3, "no searcher may learn", 6.5), T(3, "value wins", 10.0),
                                              T(3, "twelve seconds", 12.5))
rows = [(14, t_time, "in time", "late means nothing"), (86, t_whole, "all or nothing", "whole and in order"),
        (158, t_secret, "secret", "no one sees your trade")]
parts = []
for y, t, head, sub in rows:
    parts.append(g("up", t, rect(14, y, 332, 62, P, 12, LW) + txt(100, y + 27, head, 16, LW, "start", 600)
                   + txt(100, y + 48, sub, 13, MUT, "start")))
parts += [g("pop", t_time + 0.3, circle(54, 45, 19, G, LIME, 3) + line("M54 45 V33 M54 45 H63", LIME, 3)),
          g("pop", t_whole + 0.3, line("M35 117 H73", LIME, 3) + "".join(rect(29 + 18 * i, 110, 14, 14, LIME, 3) for i in range(3))),
          g("pop", t_secret + 0.3, lock(54, 188)),
          g("fade", t_value, txt(180, 244, "then compete on value", 15, LIME, weight=600)),
          g("pop", t_slot, pill(104, 258, 152, 30, f"one slot: {SLOT_S} s", P, LW, LW, 14))]
figs["ThreeMusts"] = join(*parts)

# ---------- 4 estimates ----------
t_made, t_bun, t_txs, t_one, t_pass, t_thirty = (T(4, "made up", 0.5), T(4, "Four hundred", 2.0), T(4, "two thousand", 3.5),
                                                 T(4, "one millisecond", 6.5), T(4, "One pass", 8.0), T(4, "thirty bundles", 11.0))
parts = [g("fade", t_made, pill(96, 8, 168, 26, "made-up numbers", P, MUT, MUT)),
         g("up", t_bun, rect(14, 46, 158, 60, P, 12, LW) + txt(93, 75, BUNDLES, 24, LW, weight=600) + txt(93, 96, "bundles", 13)),
         g("up", t_txs, rect(188, 46, 158, 60, P, 12, LW) + txt(267, 75, f"{int(PENDING):,}", 24, LW, weight=600)
           + txt(267, 96, "transactions", 13)),
         g("fade", t_one, txt(180, 130, f"× {SIM_MS} ms to test each", 15, LIME, weight=600)),
         g("fade", t_one + 0.4, rect(20, 142, 320, 26, P, 8, MID) + txt(340, 186, f"{SLOT_S} s slot", 12, MUT, "end")),
         g("fade", t_pass, g("grow", t_pass + 0.1, rect(20, 142, 320 * float(PASS_S) / int(SLOT_S), 26, LIME, 8))
           + txt(20, 186, f"one pass: {PASS_S} s", 13, LIME, "start", 600)),
         g("up", t_thirty, rect(14, 200, 332, 70, P, 12, CORAL) + txt(180, 226, f"{SMALL} bundles to choose from", 14, LW)
           + txt(180, 256, f"{int(SETS):,} sets", 22, CORAL, weight=600))]
figs["TooMany"] = join(*parts)

# ---------- 5 first design ----------
t_col, t_simu, t_node, t_sort, t_send, t_show, t_open = (T(5, "Collect", 1.0), T(5, "Simulate each", 3.0), T(5, "your own node", 4.5),
                                                         T(5, "Sort by", 6.5), T(5, "Send the block", 9.5), T(5, "shows the proposer", 12.0),
                                                         T(5, "open source", 13.5))
BOX = dict(inbox=(8, 40), sim=(130, 40), pack=(252, 40), block=(252, 164), relay=(130, 164), proposer=(8, 164))


def station(key, head, sub, stroke=LW):
    x, y = BOX[key]
    return rect(x, y, 100, 58, P, 10, stroke) + txt(x + 50, y + 25, head, 14, LW, weight=600) + txt(x + 50, y + 45, sub, 12, MUT)


def hop(t, x1, y1, x2, y2):
    """An arrow that appears, and a bundle dot that runs along it and then goes."""
    return g("fade", t, arrow(x1, y1, x2, y2, MUT, 2.5)) + during(t, t + 0.9, move(t + 0.15, x1 - x2, y1 - y2, circle(x2, y2, 6, LIME)))


parts = [g("up", t_col, station("inbox", "inbox", "bundles, txs")),
         g("up", t_simu, station("sim", "simulate", "latest state")), hop(t_simu, 109, 69, 129, 69),
         g("fade", t_node, pill(130, 110, 100, 30, "your node", P, MUT, MUT, 13) + line("M180 98 V110", MUT, 2, True)),
         g("up", t_sort, station("pack", "pack", "best first")), hop(t_sort, 231, 69, 251, 69),
         g("up", t_send, station("block", "block", "+ your bid")), hop(t_send, 302, 99, 302, 163),
         g("up", t_send + 0.9, station("relay", "relay", "holds it")), hop(t_send + 0.9, 251, 193, 231, 193),
         g("up", t_show, station("proposer", "proposer", "takes a bid", LIME)), hop(t_show, 129, 193, 109, 193),
         g("fade", t_open, pill(30, 240, 300, 30, "rbuilder: sort, then try each", P, MID, LW, 13)),
         cap("simple, and reasonable", t_open + 0.8, y=290, fs=14)]
figs["FirstPipe"] = join(*parts)

# ---------- 6 what breaks: greedy ----------
t_a, t_b, t_c, t_clash, t_greedy, t_neither, t_pair, t_thou = (
    T(6, "Alice's bundle pays", 0.3), T(6, "Bob's pays", 2.8), T(6, "Carol's pays", 4.8), T(6, "In our toy", 6.5),
    T(6, "Taking the biggest", 8.5), T(6, "neither other fits", 10.0), T(6, "Together they", 11.8), T(6, "In a thousand", 13.8))


def pool_chip(x, y, n):
    return rect(x, y, 36, 20, P, 5, G, 1) + txt(x + 18, y + 14.5, f"pool {n}", 12, LW)


def offer(y, name, val, pools):
    chips = "".join(pool_chip(106 + 40 * (int(p[1]) - 1), y + 10, p[1]) for p in pools)
    return rect(8, y, 182, 40, LW, 9) + txt(16, y + 25, name, 13, G, "start", 600) + txt(72, y + 25, f"+{val}", 15, G, "start", 600) + chips


parts = [strip("pack", 0.2),
         g("up", t_a, offer(40, "Alice", ALICE.value, sorted(ALICE.pools))),
         g("up", t_b, offer(88, "Bob", BOB.value, sorted(BOB.pools))),
         g("up", t_c, offer(136, "Carol", CAROL.value, sorted(CAROL.pools))),
         g("fade", t_clash, txt(99, 196, "one pool, one bundle", 13, MUT))]
parts.append(g("fade", t_greedy, rect(204, 40, 148, 70, P, 10, CORAL) + txt(278, 60, "biggest first", 13, MUT)
               + move(t_greedy + 0.3, -150, 0, token(214, 70, 72, 30, f"Alice {ALICE.value}", LW, G))
               + txt(320, 92, GREEDY_N, 22, CORAL, weight=600)))
parts.append(g("pop", t_neither, cross(196, 92, 7) + cross(196, 140, 7)))
parts.append(g("fade", t_pair, rect(204, 120, 148, 70, P, 10, LIME) + txt(278, 140, "best block", 13, MUT)
               + move(t_pair + 0.2, -150, -56, token(210, 150, 46, 30, "Bob", LIME, G, 13))
               + move(t_pair + 0.4, -150, -12, token(260, 150, 46, 30, "Carol", LIME, G, 13))
               + txt(329, 173, BEST_N, 22, LIME, weight=600)))
bar_w = 304 * int(MISS1) / int(SLOTS)
parts.append(g("fade", t_thou, txt(180, 226, f"{int(SLOTS):,} toy slots", 13, MUT) + rect(28, 236, 304, 20, P, 6, MID)
               + g("grow", t_thou + 0.2, rect(28, 236, bar_w, 20, CORAL, 6))))
parts.append(cap(f"greedy missed the best in {MISS1}", t_thou + 1.2, y=282, color=CORAL))
figs["GreedyMiss"] = join(*parts)

# ---------- 8 change one: test on top ----------
t_chase, t_alone, t_first, t_loses, t_revert, t_listed, t_top = (
    T(8, "chase one price gap", 2.0), T(8, "Alone each gains", 4.0), T(8, "Run Alice first", 6.0), T(8, "now loses", 8.0),
    T(8, "One revert", 10.0), T(8, "unless he listed", 12.5), T(8, "So test each", 15.0))
parts = [strip("sim", 0.2),
         g("fade", t_chase, txt(180, 52, "one price gap, two bots", 13, MUT)),
         g("up", t_alone, rect(14, 62, 158, 44, P, 10, LW) + txt(93, 89, f"Alice alone  +{ALONE}", 14, LW, weight=600)),
         g("up", t_alone + 0.3, rect(188, 62, 158, 44, P, 10, LW) + txt(267, 89, f"Bob alone  +{ALONE}", 14, LW, weight=600))]
parts.append(g("fade", t_first, rect(14, 118, 332, 58, P, 10, MID) + txt(26, 138, "block so far", 12, MUT, "start")
               + move(t_first + 0.2, 0, -46, token(26, 144, 92, 26, "Alice  ✓", LIME, G))))
parts.append(g("fade", t_first + 0.9, move(t_first + 1.0, 80, -40, token(126, 144, 92, 26, "then Bob", LW, G))))
parts.append(g("pop", t_loses, token(126, 144, 92, 26, f"Bob {AFTER}", CORAL, INK) + txt(282, 162, "reverts", 15, CORAL, weight=600)))
bob_bundle = rect(96, 190, 168, 44, P, 10, CORAL) + "".join(
    rect(108 + 50 * i, 199, 44, 26, CORAL if i == 1 else LW, 6) + txt(130 + 50 * i, 217, f"tx {i + 1}", 12, INK if i == 1 else G, weight=600)
    for i in range(3))
parts.append(g("fade", t_revert - 0.2, g("shake", t_revert, bob_bundle)))
parts.append(g("pop", t_revert + 0.6, cross(280, 212, 9) + txt(322, 217, "all out", 13, CORAL, weight=600)))
parts.append(g("fade", t_listed, txt(180, 253, "unless that tx is listed as allowed", 12, MUT)))
parts.append(cap("test on top of the block so far", t_top, y=284))
figs["OnTop"] = join(*parts)

# ---------- 9 change two: several packers ----------
t_side, t_total, t_gas, t_pools, t_keep, t_miss = (
    T(9, "run packers side by side", 2.0), T(9, "One sorts by total", 3.5), T(9, "per unit of gas", 5.0),
    T(9, "counts the pools", 8.0), T(9, "Keep the richest", 10.0), T(9, "two hundred and thirty eight", 13.0))
parts = [strip("pack", 0.2), g("fade", t_side, txt(14, 52, "Alice, Bob and Carol", 12, MUT, "start"))]
lanes = [(60, t_total, "total pay"), (106, t_gas, "pay per gas"), (152, t_pools, "per gas, pools")]
for (y, t, label), block in zip(lanes, RULE_BLOCKS):
    body = rect(14, y, 332, 40, P, 10, MID) + txt(24, y + 25, label, 13, LW, "start", 600)
    for i, b in enumerate(sorted(block, key=lambda b: b.name)):
        body += g("pop", t + 0.4 + 0.2 * i, token(132 + 70 * i, y + 7, 64, 26, b.name.title(), LW, G))
    body += g("pop", t + 0.8, txt(320, y + 28, W.value(block), 20, LW, weight=600))
    parts.append(g("up", t, body))
parts.append(g("fade", t_keep, rect(14, 152, 332, 40, "none", 10, LIME, 3.5) + txt(284, 177, "keep", 13, LIME, weight=600)))
parts.append(g("fade", t_miss - 1.0, txt(14, 214, f"missed best, of {int(SLOTS):,}", 12, MUT, "start")))
for i, (label, n, color, t) in enumerate([("one rule", MISS1, CORAL, t_miss - 0.6), ("three rules", MISS3, LIME, t_miss)]):
    y = 224 + 32 * i
    w = 210 * int(n) / int(MISS1)
    parts.append(g("fade", t, txt(14, y + 16, label, 13, LW, "start") + g("grow", t + 0.1, rect(96, y, w, 22, color, 6))
                   + txt(96 + w + 8, y + 16, n, 14, color, "start", 600)))
figs["ThreeRules"] = join(*parts)

# ---------- 10 change three: always hold a block ----------
t_arr, t_keep, t_out, t_half, t_chain = (T(10, "Bundles keep arriving", 0.3), T(10, "Keep a complete best", 2.8),
                                         T(10, "Run out of time", 6.0), T(10, "first half", 8.5), T(10, "chain moves on", 13.0))
X = lambda s: 40 + s * 24.5  # noqa: E731
Y = lambda v: 220 - v * 0.95  # noqa: E731
path = "M" + " L".join(f"{X(s):.1f} {Y(v):.1f}" for s, v in enumerate(CURVE))
parts = [strip("block", 0.2), txt(40, 50, "value of the block held", 12, MUT, "start"),
         line(f"M40 58 V220 H{X(12):.0f}", MUT, 2), txt(40, 238, "0 s", 12), txt(X(6), 238, "6 s", 12), txt(X(12), 238, "12 s", 12),
         drawn(path, t_arr, LIME, 4)]
for s, v in enumerate(CURVE[1:], 1):
    parts.append(g("pop", t_keep + 0.12 * s, circle(X(s), Y(v), 4, LW)))
parts.append(g("fade", t_keep + 0.5, txt(112, 72, "never goes down", 13, LW, weight=600)))
parts.append(g("pop", t_out, circle(X(8), Y(CURVE[8]), 9, "none", LW, 3) + txt(X(8) + 18, Y(CURVE[8]) + 32, "stop anywhere", 13, LW, weight=600)))
first, second = round(CURVE[6] - CURVE[0]), round(CURVE[12] - CURVE[6])
parts.append(g("fade", t_half, line(f"M{X(6):.0f} 62 V220", MUT, 1.5, True)
               + txt(X(3) + 8, 208, f"+{first}", 18, LIME, weight=600) + txt(X(9), 208, f"+{second}", 18, LW, weight=600)))
parts.append(g("up", t_chain, pill(52, 250, 256, 34, "new chain block: start over", P, CORAL, CORAL, 13)))
figs["AlwaysReady"] = join(*parts)

# ---------- 11 change four: relays ----------
t_each, t_sev, t_tiny, t_two, t_today, t_up = (T(11, "Each proposer", 0.3), T(11, "send your bid", 3.0), T(11, "every tiny gain", 5.0),
                                               T(11, "two submissions", 7.0), T(11, "runs through relays", 11.0),
                                               T(11, "An upgrade planned", 13.0))
RY = [54, 104, 154]
parts = [strip("relay", 0.2), rect(10, 98, 80, 52, P, 10, LW) + txt(50, 121, "your", 13, LW, weight=600) + txt(50, 139, "block", 13, LW, weight=600)]
for i, y in enumerate(RY):
    parts.append(g("up", t_each + 0.2 * i, rect(146, y, 76, 42, P, 9, LW) + txt(184, y + 26, f"relay {i + 1}", 13, LW, weight=600)))
    parts.append(g("fade", t_sev + 0.15 * i, line(f"M90 124 L146 {y + 21}", MUT, 1.5)))
    parts.append(g("fade", t_sev + 0.15 * i, move(t_sev + 0.3 + 0.15 * i, 90 - 140, 124 - (y + 21), circle(140, y + 21, 7, LIME))))
parts += [g("fade", t_each, circle(318, 124, 28, LIME) + txt(318, 129, "V", 15, G, weight=600) + txt(318, 171, "proposer", 13, LIME, weight=600)),
          g("fade", t_each + 0.8, "".join(line(f"M290 124 L222 {y + 21}", MUT, 1.5, True) for y in RY)),
          g("pop", t_two, pill(14, 206, 332, 30, "Flashbots relays: about 2 a second, per IP", P, CORAL, LW, 13)),
          g("fade", t_tiny, txt(50, 172, "resend only", 12, MUT) + txt(50, 188, "if worth it", 12, MUT)),
          g("up", t_today, pill(14, 242, 124, 34, "now: relays", P, LW, LW, 13)),
          g("fade", t_up, arrow(146, 259, 170, 259, MUT) + pill(178, 242, 168, 34, "2027: in protocol", P, MUT, MUT, 13)
            + txt(262, 290, "planned", 12, MUT))]
figs["SeveralRelays"] = join(*parts)

# ---------- 12 the walk ----------
t_watch, t_bob, t_alice, t_clash, t_carol, t_out, t_worth, t_bid, t_keep = (
    T(12, "Watch the block", 0.2), T(12, "Bob's bundle arrives", 1.5), T(12, "Then Alice's arrives", 4.5), T(12, "They clash", 6.0),
    T(12, "Then Carol's arrives", 7.8), T(12, "so Alice's comes out", 10.8), T(12, "The block is worth", 12.5),
    T(12, "You bid fifteen", 14.0), T(12, "and keep one", 17.0))
CW, BX, BY = 31, 12, 112


def cell_x(i):
    return BX + CW * i


def piece(i, n, label, fill=LW, ink=G, y=BY + 5):
    return token(cell_x(i) + 1.5, y, CW * n - 3, 46, label, fill, ink, 13)


parts = [rect(BX - 4, BY, CW * CAP + 8, 56, P, 10, LW), txt(BX, BY - 8, f"block: room for {CAP} gas (toy)", 12, MUT, "start"),
         "".join(line(f"M{cell_x(i)} {BY + 4} v8 M{cell_x(i)} {BY + 44} v8", MID, 2) for i in range(1, CAP)),
         g("up", t_watch + 0.5, piece(0, TX1.gas, f"tx +{TX1.value}", MID, LW) + piece(TX1.gas, TX2.gas, f"tx +{TX2.value}", MID, LW))]
# Bob: arrives, gets set aside for Alice, comes back with Carol. Drawn at home: cells 4 to 7.
first = TX1.gas + TX2.gas  # first free cell
bob = piece(first, W_BOB.gas, f"Bob +{W_BOB.value}", LW, G)
bob_top = (0, 40 - (BY + 5))
aside_bob = (40 - cell_x(first), 222 - (BY + 5))
# Offsets add up: top, then home, then aside, then home again.
bob_nested = move(t_clash, -aside_bob[0], -aside_bob[1], move(t_bob + 0.3, bob_top[0], bob_top[1], bob))
bob_nested = move(t_out + 0.2, aside_bob[0], aside_bob[1], bob_nested)
parts.append(g("fade", t_bob, bob_nested))
# Alice: arrives above, goes in at the clash, is set aside at the end. Drawn at her aside spot.
ax, ay = 190, 222
alice = token(ax, ay, CW * W_ALICE.gas - 3, 46, f"Alice +{W_ALICE.value}", LW, G, 13)
home = (cell_x(first) + 1.5 - ax, BY + 5 - ay)
top = (cell_x(first) + 1.5 - ax, 40 - ay)
alice_nested = move(t_clash + 0.1, top[0] - home[0], top[1] - home[1], alice)
alice_nested = move(t_out, home[0], home[1], alice_nested)
parts.append(g("fade", t_alice, alice_nested))
carol = piece(first + W_BOB.gas, W_CAROL.gas, f"Carol +{W_CAROL.value}", LIME, G)
parts.append(g("fade", t_carol, move(t_out + 0.35, 0, 40 - (BY + 5), carol)))
parts.append(g("fade", t_clash + 0.3, txt(180, 214, "set aside: clashes", 12, MUT)))
vals = [(t_watch + 0.6, t_bob + 0.6, W.value(WK.txs)), (t_bob + 0.6, t_clash + 0.6, STEPS[0]),
        (t_clash + 0.6, t_out + 0.8, STEPS[1]), (t_out + 0.8, None, STEPS[2])]
for t_in, t_off, v in vals:
    body = txt(132, 195, f"pays you {v}", 20, LIME, weight=600)
    parts.append(g("fade", t_in, body) if t_off is None else during(t_in, t_off, body))
parts.append(g("pop", t_bid, rect(cell_x(CAP) + 6, BY, 28, 56, P, 8, LIME) + txt(cell_x(CAP) + 20, BY + 33, BID, 14, LIME, weight=600)
               + txt(cell_x(CAP) + 20, BY - 8, "bid", 12, LIME, weight=600)))
parts.append(g("fade", t_keep, txt(282, 195, f"you keep {KEEP}", 14, LW, weight=600)))
parts.append(cap("Bob and Carol beat Alice", t_worth, y=288, fs=14))
figs["BlockWalk"] = join(*parts)

# ---------- 13 the clock ----------
t_ask, t_after, t_travel, t_later, t_best = (T(13, "the proposer asks", 0.5), T(13, "lands after that", 3.0),
                                             T(13, "takes time to travel", 6.0), T(13, "Send later", 8.5),
                                             T(13, "four tenths", 13.0))
SX = lambda s: 20 + (s - 10) * 110  # noqa: E731
margin = DL.best / 1000
parts = [txt(20, 58, "you send", 13, LW, "start", 600), line("M20 72 H340", MID, 3),
         txt(20, 230, "relay gets it", 13, LW, "start", 600), line("M20 206 H340", MID, 3),
         "".join(txt(SX(s), 252, f"{s} s", 12) + line(f"M{SX(s):.0f} 206 v7", MUT, 2) for s in (10, 11, 12)),
         g("fade", t_ask, line(f"M{SX(12):.0f} 40 V214", CORAL, 3) + txt(SX(12) + 8, 40, "proposer asks", 13, CORAL, "start", 600))]


def send(t, sent, color, lx):
    value_, at_ms, arrives_ms, _ = sent
    x1, x2, label = SX(at_ms / 1000), SX(arrives_ms / 1000), f"pays {value_}"
    return (g("pop", t, circle(x1, 72, 7, color) + txt(x1 + lx, 96, label, 13, color, weight=600))
            + drawn(f"M{x1:.0f} 72 L{x2:.0f} 206", t + 0.2, color, 3)
            + g("pop", t + 1.1, circle(x2, 206, 7, color)))


early, late = SENT
assert early[3] == early[0] and late[3] == 0
x_early, x_late = SX(early[2] / 1000), SX(late[2] / 1000)
parts.append(send(t_travel, early, LW, -30))
parts.append(g("pop", t_travel + 1.4, tick(x_early, 188)))
parts.append(send(t_after, late, CORAL, 34))
parts.append(g("pop", t_after + 1.4, cross(x_late + 22, 190, 9) + txt(x_late + 22, 172, "ignored", 13, CORAL, weight=600)))
parts.append(g("fade", t_travel + 0.6, rect(SX(11.0), 198, 36, 16, "none", 4, MUT, 1.5, True)))
parts.append(g("fade", t_later, txt(62, 140, "later: richer,", 13, MUT) + txt(62, 158, "but riskier", 13, MUT)))
parts.append(g("pop", t_best, circle(SX(12 - margin), 72, 9, "none", LIME, 3.5) + txt(SX(12 - margin), 56, "best", 13, LIME, weight=600)))
parts.append(cap(f"best in our toy: {DL.best / 1000:.1f} s early", t_best + 0.2, y=284))
figs["LateBlock"] = join(*parts)

# ---------- 14 the trade-off ----------
t_wait, t_slow, t_pack, t_prop, t_game = (T(14, "Wait longer", 0.3), T(14, "slow network", 3.0), T(14, "More packers", 6.0),
                                          T(14, "Proposers gamble", 8.5), T(14, "timing game", 11.0))
MX = lambda m: 330 - m * 0.096  # noqa: E731
VY = lambda v: 204 - v * 0.95  # noqa: E731
margins = list(range(3000, -1, -25))
found = "M" + " L".join(f"{MX(m):.1f} {VY(DL.found(DL.LINE_MS - m)):.1f}" for m in margins)
exp = "M" + " L".join(f"{MX(m):.1f} {VY(DL.expected(m)):.1f}" for m in margins)
parts = [line(f"M{MX(3000):.0f} 30 V204 H{MX(0):.0f}", MUT, 2),
         txt(MX(3000), 222, "3 s early", 12, MUT, "start"), txt(MX(1500), 222, "1.5 s", 12), txt(MX(0), 222, "asked", 12, CORAL),
         drawn(found, t_wait, LW, 3), g("fade", t_wait + 0.8, txt(MX(3000) + 8, VY(CURVE[9]) - 14, "block value", 13, LW, "start", 600)),
         g("fade", t_slow, drawn(exp, t_slow + 0.1, LIME, 4)),
         g("fade", t_slow + 0.8, txt(MX(1900), 108, "what you expect", 13, LIME, weight=600)
           + txt(MX(1900), 126, "to get", 13, LIME, weight=600)),
         g("pop", t_slow + 1.2, circle(MX(DL.best), VY(DL.expected(DL.best)), 7, LIME, G)),
         g("pop", t_slow + 1.4, cross(MX(0), 204, 8)),
         g("up", t_pack, pill(14, 232, 160, 30, "more packers: cost", P, MUT, LW, 13)),
         g("up", t_prop, pill(186, 232, 160, 30, "proposers wait too", P, MUT, LW, 13)),
         g("pop", t_game, pill(118, 268, 124, 30, "a timing game", P, LIME, LIME, 14))]
figs["ValueCliff"] = join(*parts)

# ---------- 15 leaked bundle ----------
t_priv, t_lose, t_keep, t_mal, t_stop, t_poor = (T(15, "send bundles privately", 0.5), T(15, "A losing bundle", 3.5),
                                                 T(15, "keep each searcher's", 6.0), T(15, "Say Mallory reads", 10.0),
                                                 T(15, "Alice stops sending", 13.0), T(15, "blocks get poorer", 15.0))
parts = [rect(112, 44, 136, 96, P, 14, LW), txt(180, 66, "your builder", 13, LW, weight=600),
         g("fade", t_priv, person(38, 98, "Alice")),
         g("fade", t_priv + 0.2, move(t_priv + 0.4, -108, 0, bundle_shape(130, 86))),
         g("pop", t_priv + 1.2, lock(218, 92)),
         g("fade", t_lose, txt(180, 130, "losers stay unseen", 12, MUT))]
for i, label in enumerate(["other searchers", "logs", "staff"]):
    x, w = [(14, 140), (164, 80), (254, 92)][i]
    parts.append(g("up", t_keep + 0.35 * i, pill(x, 154, w, 30, label, P, CORAL, LW, 13)))
parts.append(g("pop", t_mal, person(318, 98, "Mallory", CORAL, INK, 30)))
parts.append(g("fade", t_mal + 0.3, move(t_mal + 0.6, -132, 18, bundle_shape(262, 36, CORAL))))
parts.append(g("fade", t_mal + 1.4, txt(290, 30, "copied", 13, CORAL, weight=600)))
parts.append(g("pop", t_stop, cross(86, 98, 11, CORAL, 5) + txt(52, 141, "stops sending", 12, CORAL, weight=600)))
parts.append(g("fade", t_keep + 1.2, txt(14, 214, "your block's value", 13, MUT, "start")))
parts.append(during(t_keep + 1.2, t_poor, rect(14, 224, 300, 26, LIME, 7)))
parts.append(g("fade", t_poor, rect(14, 224, 300, 26, P, 7, MID)))
parts.append(g("fade", t_poor, rect(14, 224, 180, 26, CORAL, 7)))
parts.append(cap("a leak costs you the order flow", t_poor + 0.4, y=284, color=CORAL))
figs["LeakedBundle"] = join(*parts)

# ---------- 16 cancel ----------
t_cancel, t_leave, t_relay, t_win, t_never = (T(16, "cancels", 1.5), T(16, "You leave her bundle", 3.0), T(16, "But the bid already", 6.0),
                                              T(16, "can still win", 9.0), T(16, "So never promise", 12.0))
parts = [person(38, 74, "Alice"), rect(100, 46, 110, 56, P, 10, LW) + txt(155, 79, "your builder", 13, LW, weight=600),
         rect(238, 46, 108, 100, P, 10, LW) + txt(292, 68, "relay", 14, LW, weight=600),
         token(250, 82, 84, 48, "", LIME, G) + txt(292, 101, "old bid", 13, G, weight=600) + txt(292, 119, "Alice inside", 12, G),
         g("fade", t_cancel, arrow(66, 74, 98, 74, CORAL, 3) + txt(66, 120, "cancel", 14, CORAL, weight=600)),
         g("up", t_leave, rect(100, 134, 110, 62, P, 10, MID) + txt(155, 156, "new blocks", 13, LW, weight=600)
           + txt(155, 180, "no Alice", 13, LIME, weight=600)),
         g("fade", t_leave, arrow(155, 104, 155, 132, MUT)),
         g("fade", t_relay, rect(246, 78, 92, 56, "none", 9, CORAL, 4)),
         g("fade", t_relay + 0.3, txt(292, 166, "not lowered", 13, CORAL, weight=600)),
         g("fade", t_win, arrow(292, 176, 292, 210, CORAL, 3.5)),
         g("pop", t_win + 0.3, circle(292, 236, 24, LIME) + txt(292, 241, "V", 14, G, weight=600)
           + txt(218, 241, "can win", 14, CORAL, weight=600)),
         cap("a cancel is not a recall", t_never, y=288, color=CORAL)]
figs["CancelBid"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures;", "narration timings" if CARDS else "placeholder timings")
