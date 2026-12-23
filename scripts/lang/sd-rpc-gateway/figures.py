"""Generate the sd-rpc-gateway short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-rpc-gateway/figures.py src/components/shorts/figures/sd-rpc-gateway
Every number comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py checks.
Animation timings come from the narration's word timings in
public/shorts/sd-rpc-gateway/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-rpc-gateway"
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


EST, ROUTE, CACHE, LIM, SUBS = (read(n) for n in ("estimates.out", "routing.out", "cache.out", "limits.out", "subscriptions.out"))
PER_DAY = int(find(EST, r"calls per day (\d+)")[0][0])
AVG = int(find(EST, r"average per second (\d+)")[0][0])
FACTOR = int(find(EST, r"peak factor (\d+)")[0][0])
PEAK = int(find(EST, r"peak per second (\d+)")[0][0])
ONE = int(find(EST, r"one node per second (\d+)")[0][0])
NODES = int(find(EST, r"nodes at peak (\d+)")[0][0])
STUCK, START = find(ROUTE, r"stuck node height (\d+) head at start (\d+) behind \d+")[0]
STUCK, START = int(STUCK), int(START)
OLD_RR = round(float(find(ROUTE, r"old share round robin ([\d.]+)")[0][0]))
OLD_AWARE = round(float(find(ROUTE, r"old share lag aware ([\d.]+)")[0][0]))
FAIL = float(find(ROUTE, r"second call fails unpinned ([\d.]+)")[0][0])
FAIL_PINNED = round(float(find(ROUTE, r"second call fails pinned ([\d.]+)")[0][0]))
FEW0 = int(find(ROUTE, r"limit 0 fewest nodes (\d+) most \d+")[0][0])
FEW1 = int(find(ROUTE, r"limit 1 fewest nodes (\d+) most \d+")[0][0])
HIT_LATEST = int(find(CACHE, r"hit rate latest (\d+)")[0][0])
HIT_FINAL = int(find(CACHE, r"hit rate finalized (\d+)")[0][0])
HASH_A, BAL_A = find(CACHE, r"block 100 before reorg hash (\w+) balance (\d+)")[0]
HASH_B, BAL_B = find(CACHE, r"block 100 after reorg hash (\w+) balance (\d+)")[0]
BY_NUMBER = find(CACHE, r"filed by number says (\d+)")[0][0]
BY_HASH = find(CACHE, r"filed by hash says (\d+)")[0][0]
BUDGET, WINDOW = find(LIM, r"budget (\d+) per (\d+) seconds")[0]
COST = {m: (int(u), int(n)) for m, u, n in find(LIM, r"(eth_\w+) costs (\d+) passes (\d+)")}
CLIENTS = int(find(SUBS, r"clients (\d+)")[0][0])
POLLS = int(find(SUBS, r"polls per second (\d+)")[0][0])
PUSHES = int(find(SUBS, r"pushes per block (\d+)")[0][0])
MISSED = [int(x) for x in find(SUBS, r"fetched (.+)")[0][0].split()]
STALLED = int(find(ROUTE, r"stalled pool passing height check (\d+)")[0][0])
AGE, MAX_AGE = find(ROUTE, r"newest block age (\d+) limit (\d+)")[0]
WALK = read("walk.out")
WBLOCK, WHASH = find(WALK, r"latest is block (\d+) hash (\w+)")[0]
WNODE = int(find(WALK, r"node (\d+)")[0][0])
WBAL = find(WALK, r"balance (\d+)")[0][0]
assert find(WALK, r"first (\w+)")[0][0] == "miss" and find(WALK, r"second (\w+)")[0][0] == "hit"
assert OLD_AWARE == 0 and FAIL_PINNED == 0 and 100 / FAIL > 65 and 100 / FAIL < 80   # "one in seventy"
assert STUCK == 70 and START == 100 and MISSED == [103, 104]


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


def box(x, y, w, h, label, fill=P, stroke=MID, ink=LW, fs=13, code=False, sub=None, subink=MUT, dash=False):
    out = rect(x, y, w, h, fill, 9, stroke, 2, dash)
    if sub is None:
        return out + txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, code=code, weight=600)
    return out + txt(x + w / 2, y + h / 2 - 3, label, fs, ink, code=code, weight=600) + txt(x + w / 2, y + h / 2 + 15, sub, 12, subink)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=282, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def dot(t, pts, color=LIME, r=6, leg=0.4):
    """A request: a dot that travels along pts starting at t, then vanishes."""
    ex, ey = pts[-1]
    inner = circle(ex, ey, r, color)
    for i in range(len(pts) - 1, 0, -1):
        inner = move(t + leg * (i - 1), pts[i - 1][0] - pts[i][0], pts[i - 1][1] - pts[i][1], inner)
    return g("out", t + leg * (len(pts) - 1) + 0.15, g("fade", max(0, t - 0.1), inner))


def join(*parts):
    return "\n".join(parts)


# ---------- the shared picture: apps, gateway, five nodes ----------
NX, NW, NH = 228, 124, 34
NY = [14 + 44 * i for i in range(5)]
APP_R = (76, 112)                       # right edge, middle of the apps box
GW_X, GW_W = 112, 72
GW_IN, GW_OUT = (GW_X, 112), (GW_X + GW_W, 112)


def app_box(label="Alice", sub=None, stroke=MID):
    return box(8, 88, 68, 48, label, P, stroke, LW, 14, sub=sub)


def gateway(sub=None):
    out = rect(GW_X, 14, GW_W, 210, P, 12, LW) + txt(GW_X + GW_W / 2, 108 if sub else 124, "gateway", 14, LW, weight=600)
    if sub:
        out += txt(GW_X + GW_W / 2, 128, sub, 12, MUT)
    return out


def node_box(i, stroke=MID, ink=LW, fill=P, label=None, dash=False):
    return rect(NX, NY[i], NW, NH, fill, 8, stroke, 2, dash) + txt(NX + 10, NY[i] + 22, label or f"node {i + 1}", 13, ink, "start", weight=600)


def height(i, h, color=LIME):
    return txt(NX + NW - 10, NY[i] + 22, h, 14, color, "end", code=True, weight=600)


def wires(color=MID):
    out = line(f"M{APP_R[0]} {APP_R[1]} H{GW_X}", color, 2)
    for y in NY:
        out += line(f"M{GW_X + GW_W} 112 L{NX} {y + NH / 2}", color, 2)
    return out


def to_node(t, i, color=LIME):
    return dot(t, [APP_R, GW_IN, GW_OUT, (NX - 6, NY[i] + NH / 2)], color, leg=0.28)


figs = {}

# ---------- 1 cover ----------
parts = [g("fade", 0.1, wires()), g("up", 0.2, app_box("apps")), g("up", 0.3, gateway())]
for i in range(5):
    bad = i == 4
    parts.append(g("up", 0.45 + 0.08 * i, node_box(i, CORAL if bad else MID) + height(i, STUCK if bad else START + 1, CORAL if bad else LIME)))
parts += [
    g("pop", 1.3, circle(94, 112, 7, LIME) + circle(204, NY[1] + 30, 7, LIME) + circle(208, NY[3] + 8, 7, LIME)),
    g("pop", 1.6, circle(204, NY[4] + 2, 13, CORAL) + cross(204, NY[4] + 2, 5, INK, 3)),
    cap("one front door, many nodes", 1.8, y=262),
    g("fade", 2.0, txt(180, 286, "block heights on the right", 12, MUT)),
]
figs["Cover"] = join(*parts)

# ---------- 2 the problem ----------
t_al, t_bob, t_talk, t_rpc, t_one, t_many = (T(2, "wallet asks", 0.6), T(2, "exchange asks", 2.6), T(2, "Apps talk", 4.6),
                                            T(2, "format called", 6.4), T(2, "One node cannot", 8.0), T(2, "runs many", 10.0))
AY = [30, 100, 170]
parts = [
    g("up", t_al, box(8, AY[0], 96, 44, "Alice's wallet", fs=12)),
    g("up", t_bob, box(8, AY[1], 96, 44, "Bob's exchange", fs=12)),
    g("up", t_bob + 0.7, box(8, AY[2], 96, 44, "more apps", fs=12)),
    g("fade", t_al + 0.3, line("M104 52 L172 118", MID, 2) + txt(141, 66, "balance?", 13, LIME, weight=600)),
    g("fade", t_bob + 0.3, line("M104 122 H172", MID, 2) + txt(137, 114, "new block?", 13, LIME, weight=600)),
    g("fade", t_bob + 1.0, line("M104 192 L172 126", MID, 2)),
    g("out", t_many, g("pop", t_talk + 0.5, box(232, 96, 120, 52, "one node", P, LW, fs=14))
      + g("fade", t_talk + 0.5, line("M172 122 H232", MID, 2))),
    g("fade", t_rpc, txt(180, 250, "calls in JSON-RPC", 14, LW)),
    during(t_one, t_many, rect(232, 96, 120, 52, "none", 9, CORAL, 4) + txt(292, 172, "too many calls", 13, CORAL, weight=600)),
]
for k, (x, y, x0, y0) in enumerate([(218, 122, 104, 52), (204, 122, 104, 122), (190, 122, 104, 192), (218, 106, 104, 122), (204, 138, 104, 52), (218, 138, 104, 192)]):
    parts.append(during(t_one + 0.15 * k, t_many, move(t_one + 0.15 * k, x0 - x, y0 - y, circle(x, y, 6, CORAL))))
parts.append(g("pop", t_many, rect(172, 62, 30, 120, LW, 8)
               + f'<text x="0" y="0" transform="translate(192 122) rotate(-90)" text-anchor="middle" font-size="13" font-weight="600" fill="{G}">one address</text>'))
for i in range(5):
    y = 26 + 40 * i
    parts.append(g("pop", t_many + 0.3 + 0.12 * i, line(f"M202 122 L232 {y + 16}", MID, 2) + box(232, y, 120, 32, f"node {i + 1}", fs=13)))
parts.append(cap("many nodes behind one address", t_many + 1.2, y=280))
figs["Problem"] = join(*parts)

# ---------- 3 requirements ----------
t_many, t_fast, t_lim, t_correct, t_old, t_think = (T(3, "very large number", 0.8), T(3, "answers quickly", 2.6), T(3, "gets a limit", 3.8),
                                                   T(3, "correct comes first", 5.4), T(3, "quick answer from", 7.6), T(3, "would think", 10.4))


def need(y, n, s, sub, stroke=MID, ink=LW):
    return (rect(8, y, 344, 36, P, 9, stroke) + circle(28, y + 18, 11, stroke if stroke != MID else MUT) + txt(28, y + 23, n, 13, G, weight=600)
            + txt(48, y + 23, s, 14, ink, "start", weight=600) + txt(340, y + 23, sub, 12, MUT, "end"))


figs["Needs"] = join(
    g("pop", t_correct, need(10, 1, "correct", "current, not old", LIME, LIME)),
    g("up", t_many, need(52, 2, "a very large load", "calls all day")),
    g("up", t_fast, need(94, 3, "fast", "quick answers")),
    g("up", t_lim, need(136, 4, "fair", "a limit per customer")),
    g("fade", t_correct, rect(8, 10, 344, 36, "none", 9, LIME, 3.5)),
    g("up", t_old, rect(8, 186, 164, 60, P, 10, CORAL) + txt(90, 208, "quick, but old", 13, CORAL, weight=600)
      + txt(90, 234, "balance " + BAL_B, 17, LW, weight=600)),
    g("up", t_old + 0.8, rect(188, 186, 164, 60, P, 10, LIME) + txt(270, 208, "slower, current", 13, LIME, weight=600)
      + txt(270, 234, "balance " + BAL_A, 17, LW, weight=600)),
    g("pop", t_think, g("shake", t_think + 0.4, circle(18, 188, 12, CORAL) + cross(18, 188, 5, INK, 3))),
    cap("Alice: \"where is my payment?\"", t_think + 0.3, y=282, color=CORAL),
)

# ---------- 4 sizes ----------
t_made, t_day, t_sec, t_peak, t_17, t_node, t_18 = (T(4, "made up", 0.3), T(4, "Five hundred million", 2.0), T(4, "about five thousand", 4.0),
                                                   T(4, "peak is three", 6.2), T(4, "about seventeen", 7.8), T(4, "one node handles", 9.6), T(4, "needs eighteen", 11.8))
parts = [
    g("fade", t_made, txt(180, 20, "made-up numbers for the example", 13, MUT)),
    g("up", t_day, box(60, 30, 240, 34, f"{PER_DAY:,} calls a day", P, LW, fs=14)),
    drawn("M180 66 V82 m-6 -7 l6 7 l6 -7", t_sec - 0.4, LIME),
    g("fade", t_sec - 0.4, txt(194, 79, "÷ 86,400 seconds", 12, MUT, "start")),
    g("up", t_sec, box(60, 86, 240, 34, f"{AVG:,} a second, average", P, MID, fs=14)),
    drawn("M180 122 V138 m-6 -7 l6 7 l6 -7", t_peak, LIME),
    g("fade", t_peak, txt(194, 135, f"× {FACTOR} at peak", 12, MUT, "start")),
    g("up", t_17, box(60, 142, 240, 34, f"{PEAK:,} a second, peak", P, CORAL, fs=14)),
    g("fade", t_node, txt(180, 196, f"one node: {ONE:,} a second", 13, LW)),
]
for i in range(NODES):
    x, y = 31 + 34 * (i % 9), 206 + 28 * (i // 9)
    parts.append(g("pop", t_18 + 0.04 * i, rect(x, y, 26, 22, LIME, 5) + txt(x + 13, y + 16, i + 1, 12, G, weight=600)))
parts.append(cap(f"{NODES} nodes at peak", t_18 + 0.9, y=284))
figs["Sizes"] = join(*parts)

# ---------- 5 first design ----------
t_gw, t_nodes, t_turn, t_crash, t_draw = (T(5, "A gateway is", 1.0), T(5, "Behind it", 3.0), T(5, "takes turns", 6.2),
                                          T(5, "node crashes", 8.4), T(5, "We draw", 10.8))
parts = [g("fade", t_nodes, wires()), g("up", 0.2, app_box("apps")), g("pop", t_gw, gateway())]
for i in range(5):
    parts.append(g("up", t_nodes + 0.12 * i, node_box(i)))
for k, i in enumerate([0, 1, 2]):
    parts.append(to_node(t_turn + 0.55 * k, i))
parts.append(during(t_crash, t_draw, node_box(2, CORAL, CORAL) + cross(NX + NW - 18, NY[2] + 17, 7)))
for k, i in enumerate([3, 4, 0]):
    parts.append(to_node(t_crash + 0.3 + 0.55 * k, i))
parts.append(cap("round robin: each takes a turn", t_turn + 0.6, y=256))
parts.append(g("fade", t_draw, txt(180, 282, f"5 of the {NODES} nodes drawn", 13, MUT)))
figs["FirstDesign"] = join(*parts)

# ---------- 6 what breaks ----------
t_stop, t_ans, t_ping, t_fifth, t_one, t_alice = (T(6, "stops receiving", 0.8), T(6, "still answers", 3.0), T(6, "simple ping", 4.6),
                                                  T(6, "gets a fifth", 6.6), T(6, "one in five", 8.6), T(6, "new payment", 11.2))
parts = [g("fade", 0.1, wires()), app_box("Alice"), gateway()]
for i in range(4):
    parts.append(node_box(i))
    parts.append(g("out", t_stop + 0.9, height(i, START)) + g("fade", t_stop + 1.1, height(i, START + 1)))
parts.append(node_box(4) + g("out", t_stop + 1.1, height(4, STUCK)) + g("fade", t_stop + 1.1, height(4, STUCK, CORAL)))
parts.append(g("fade", t_stop + 1.1, rect(NX, NY[4], NW, NH, "none", 8, CORAL, 3)))
parts += [
    dot(t_ans, [GW_OUT, (NX - 6, NY[4] + 17)], MUT, 5),
    g("pop", t_ping, rect(202, NY[4] + 36, 150, 28, P, 8, LIME) + txt(277, NY[4] + 55, "ping: ok, it answers", 12, LIME, weight=600)),
]
for i in range(5):
    parts.append(to_node(t_fifth + 0.3 * i, i, CORAL if i == 4 else LIME))
parts += [
    g("up", t_one, rect(8, 234, 184, 30, P, 8, CORAL) + txt(100, 254, f"old answers: {OLD_RR} in 100", 13, CORAL, weight=600)),
    g("fade", t_alice, rect(8, 88, 68, 48, P, 9, CORAL, 3) + txt(42, 108, "Alice", 14, LW, weight=600) + txt(42, 126, "sees " + BAL_B, 12, CORAL, weight=600)),
    g("fade", t_alice + 0.4, txt(8, 156, "payment", 12, CORAL, "start") + txt(8, 172, "missing", 12, CORAL, "start")),
    cap("up is not the same as current", t_alice + 0.8, y=290, color=CORAL, fs=14),
]
figs["StuckNode"] = join(*parts)

# ---------- 8 health by height ----------
t_ask, t_head, t_behind, t_catch, t_fell, t_none = (T(8, "asks every node", 0.6), T(8, "highest answer", 4.0), T(8, "more than one block behind", 6.0),
                                                    T(8, "until it catches", 8.6), T(8, "answers more than", 10.2), T(8, "to none", 13.0))
H = [START + 1, START + 1, START, START + 1, STUCK]
parts = [g("fade", 0.1, wires()), app_box("apps"), gateway()]
for i in range(5):
    parts.append(node_box(i))
    parts.append(dot(t_ask + 0.1 * i, [GW_OUT, (NX - 6, NY[i] + 17)], MUT, 5))
    parts.append(dot(t_ask + 0.8 + 0.1 * i, [(NX - 6, NY[i] + 17), GW_OUT], LW, 5))
    parts.append(g("fade", t_ask + 1.3 + 0.1 * i, height(i, H[i], CORAL if i == 4 else LIME)))
parts += [
    g("pop", t_head, rect(GW_X + 4, 136, GW_W - 8, 42, LIME, 8) + txt(GW_X + GW_W / 2, 153, "head", 12, G)
      + txt(GW_X + GW_W / 2, 171, START + 1, 15, G, code=True, weight=600)),
    g("fade", t_behind, rect(NX, NY[4], NW, NH, P, 8, CORAL, 2, True) + txt(NX + 10, NY[4] + 22, "node 5", 13, CORAL, "start", weight=600)
      + txt(NX + NW - 10, NY[4] + 22, "out", 13, CORAL, "end", weight=600)
      + txt(NX + NW, NY[4] + 49, f"{START + 1 - STUCK} behind", 12, CORAL, "end")),
        g("fade", t_behind + 0.3, line(f"M{GW_X + GW_W} 112 L{NX} {NY[4] + 17}", G, 3)),
    g("fade", t_behind + 1.0, txt(132, NY[4] + 49, "node 3: 1 behind, still in", 12, LIME)),
]
for k, i in enumerate([0, 1, 2, 3]):
    parts.append(to_node(t_catch + 0.3 * k, i))
parts += [
    g("up", t_fell, rect(8, 246, 344, 28, P, 8, LIME) + txt(20, 265, "answers 2+ blocks old, in 100:", 13, LW, "start")
      + txt(286, 265, OLD_RR, 16, CORAL, "end", weight=600)),
    g("pop", t_none, txt(310, 265, "→", 14, MUT) + txt(336, 265, OLD_AWARE, 16, LIME, weight=600)),
    cap("check the height, not the pulse", t_none + 0.5, y=292, fs=14),
]
figs["HealthHeight"] = join(*parts)

# ---------- 9 pinning ----------
t_diff, t_head, t_next, t_err, t_hit, t_rem, t_has = (T(9, "different moments", 1.0), T(9, "asks for the head", 3.0), T(9, "next call asks", 5.4),
                                                      T(9, "gets an error", 7.2), T(9, "that hit about", 8.6), T(9, "hands out only", 11.4), T(9, "that has that", 14.0))
N1, N3 = 0, 2
parts = [g("fade", 0.1, wires()), app_box("Alice"), gateway()]
for i in range(5):
    if i in (N1, N3):
        parts.append(node_box(i))
    else:
        parts.append(rect(NX, NY[i], NW, NH, P, 8, MID, 1.5, True) + txt(NX + 10, NY[i] + 22, f"node {i + 1}", 13, MID, "start"))
parts += [
    g("fade", t_diff, height(N1, START + 1)),
    g("fade", t_diff + 0.5, height(N3, START)),
    to_node(t_head, N1),
    during(t_head + 1.2, t_next + 0.4, rect(8, 16, 96, 58, P, 9, MID) + txt(56, 38, "newest?", 13, MUT) + txt(56, 62, START + 1, 18, LIME, code=True, weight=600)),
    during(t_next + 0.7, t_hit, rect(8, 16, 96, 58, P, 9, MID) + txt(56, 38, "balance at", 13, MUT) + txt(56, 62, START + 1, 18, LW, code=True, weight=600)),
    to_node(t_next + 0.8, N3, CORAL),
    during(t_err, t_rem, rect(186, NY[N3] + 38, 166, 30, CORAL, 8) + txt(269, NY[N3] + 58, f"no block {START + 1} here", 13, INK, weight=600)),
    g("up", t_hit, rect(8, 236, 344, 30, P, 8, CORAL) + txt(180, 256, "toy run: 1 pair in 70 failed", 13, CORAL, weight=600)),
    g("pop", t_rem, rect(GW_X + 4, 136, GW_W - 8, 78, MID, 8) + txt(GW_X + GW_W / 2, 154, "heights", 12, MUT)
      + txt(GW_X + GW_W / 2, 178, f"n1: {START + 1}", 13, LIME, code=True) + txt(GW_X + GW_W / 2, 202, f"n3: {START}", 13, LW, code=True)),
    g("fade", t_rem + 0.8, rect(8, 16, 96, 58, P, 9, LIME) + txt(56, 38, "balance at", 13, MUT) + txt(56, 62, START + 1, 18, LIME, code=True, weight=600)),
    to_node(t_has, N1),
    g("pop", t_has + 1.2, circle(NX - 14, NY[N1] + 17, 11, LIME) + tick(NX - 14, NY[N1] + 17, G, 3)),
    cap("send it where the block is", t_has + 1.3, y=290, fs=14),
]
figs["PinBlock"] = join(*parts)

# ---------- 10 archive ----------
t_full, t_recent, t_old, t_replay, t_arch, t_disk, t_route = (T(10, "A full node", 1.6), T(10, "for recent blocks", 3.2), T(10, "An older balance", 6.0),
                                                              T(10, "by replaying", 7.4), T(10, "An archive node", 9.2), T(10, "more disk", 11.0), T(10, "routes old state", 13.6))


def shelf(y, label, lit_from, lit=LIME):
    out = txt(16, y + 20, label, 14, LW, "start", weight=600)
    for k in range(14):
        out += rect(16 + 23.5 * k, y + 30, 19, 26, lit if k >= lit_from else P, 4, None if k >= lit_from else MID, 1.5)
    return out


parts = [
    g("up", 0.2, box(120, 8, 120, 32, "gateway", P, LW, fs=14)),
    g("out", t_full, g("fade", T(10, "two kinds", 1.0), rect(8, 62, 344, 76, "none", 10, MID, 2, True) + txt(180, 105, "full", 14, MUT))),
    g("out", t_arch, g("fade", T(10, "two kinds", 1.0) + 0.3, rect(8, 156, 344, 76, "none", 10, MID, 2, True) + txt(180, 199, "archive", 14, MUT))),
    g("up", t_full, rect(8, 62, 344, 76, P, 10, MID) + shelf(62, "full node", 14)),
    g("fade", t_recent, shelf(62, "full node", 10) + txt(340, 82, f"state: last {_facts.FULL_NODE_STATES} blocks", 12, LIME, "end")),
    g("up", t_arch, rect(8, 156, 344, 76, "none", 10, MID) + shelf(156, "archive node", 0)
      + txt(340, 176, "state after every block", 12, LIME, "end")),
    g("fade", t_disk, txt(180, 250, f"archive disk: {_facts.ARCHIVE_TB[0]}, or {_facts.ARCHIVE_TB[1]}, by client", 12, MUT)),
    during(t_old, t_route, rect(4, 8, 108, 32, CORAL, 8) + txt(58, 29, "old balance?", 13, INK, weight=600)),
    during(t_replay, t_route, f'<rect class="grow" style="--d:{t_replay:.2f}s" x="16" y="124" width="200" height="6" rx="3" fill="{CORAL}"/>'
           + txt(224, 131, "replaying: slow", 12, CORAL, "start", weight=600)),
    g("fade", t_route, rect(4, 8, 108, 32, CORAL, 8) + txt(58, 29, "old balance?", 13, INK, weight=600)),
    drawn("M58 42 V52 H4 V194 H8", t_route + 0.3, CORAL, 3),
    g("pop", t_route + 1.0, circle(28, 199, 7, CORAL)),
    g("fade", t_route + 0.8, rect(248, 8, 108, 32, LIME, 8) + txt(302, 29, "newest one?", 13, G, weight=600)),
    drawn("M348 42 V105 H342", t_route + 1.1, LIME, 3),
    g("pop", t_route + 1.7, circle(331, 105, 6, G)),
    cap("route by what the call asks", t_route + 1.6, y=284),
]
figs["ArchiveRoute"] = join(*parts)

# ---------- 11 sending ----------
t_net, t_hand, t_lose, t_copy, t_nonce, t_twice, t_known, t_fail = (
    T(11, "into the network", 1.0), T(11, "hands a signed", 2.6), T(11, "cannot lose it", 5.4), T(11, "Copies are safe", 6.6),
    T(11, "A nonce can", 8.0), T(11, "cannot pay twice", 10.0), T(11, "may answer", 11.8), T(11, "not a failure", 13.6))


def tx(x, y):
    return rect(x, y, 34, 24, LIME, 5) + txt(x + 17, y + 17, "tx", 13, G, weight=600)


parts = [
    g("up", 0.2, box(8, 82, 68, 52, "Alice", P, MID, fs=14)),
    g("up", 0.3, box(108, 74, 72, 68, "gateway", P, LW, fs=13)),
    g("up", t_net, box(276, 66, 76, 84, "network", P, MID, fs=13)),
    g("up", t_hand, box(196, 30, 64, 40, "node 1", fs=13) + box(196, 146, 64, 40, "node 2", fs=13)),
    g("fade", 0.4, line("M76 108 H108", MID, 2)),
    g("fade", t_hand, line("M180 96 L196 62 M180 120 L196 154 M260 50 L276 86 M260 166 L276 130", MID, 2)),
    g("pop", t_hand - 0.4, move(t_hand + 0.2, -90, 0, tx(127, 46))),
    g("fade", t_hand + 0.8, move(t_hand + 0.8, -79, 46, tx(206, 0))),
    g("fade", t_hand + 0.8, move(t_hand + 0.8, -79, -66, tx(206, 190))),
    dot(t_lose, [(228, 50), (290, 96)], LIME, 7),
    dot(t_lose + 0.2, [(228, 166), (290, 120)], LIME, 7),
    g("up", t_copy, rect(8, 224, 164, 34, P, 8, LIME) + txt(90, 246, "same signed bytes", 13, LIME, weight=600)),
    g("up", t_nonce, rect(188, 224, 164, 34, P, 8, LW) + txt(200, 246, "nonce 7 runs:", 13, LW, "start")
      + txt(338, 247, "once", 15, LIME, "end", weight=600)),
    g("pop", t_twice, circle(314, 180, 15, LIME) + tick(314, 180, G)),
    g("pop", t_known, rect(8, 162, 164, 38, P, 9, MUT) + txt(90, 186, "\"already known\"", 13, LW, code=True)),
    drawn("M196 176 H174 m9 -7 l-9 7 l9 7", t_known - 0.2, MUT),
    cap("already known: not a failure", t_fail, y=284),
]
figs["SendTwice"] = join(*parts)

# ---------- 12 cache by finality ----------
t_short, t_cache, t_latest, t_slot, t_mix, t_93, t_65 = (
    T(12, "stepping in by hand", 3.0), T(12, "be cached", 6.0), T(12, "latest block changes", 8.0), T(12, "twelve seconds", 9.4),
    T(12, "our toy mix", 12.2), T(12, "ninety three", 13.6), T(12, "sixty five", 15.6))
BX = [8 + 50 * i for i in range(7)]
parts = [g("fade", 0.1, line("M30 34 H330", MID, 4))]
for i, x in enumerate(BX):
    if i < 6:
        parts.append(g("pop", 0.15 + 0.08 * i, rect(x, 14, 42, 40, LW if i == 2 else MID, 8, LW, 1.5)))
parts += [
    g("fade", 0.8, txt(BX[2] + 21, 72, "finalized", 13, LIME, weight=600)),
    g("pop", t_latest, rect(BX[6], 14, 42, 40, MID, 8, LW, 1.5)),
    during(0.9, t_latest + 0.2, txt(BX[5] + 21, 72, "latest", 13, LW, weight=600)),
    g("fade", t_latest + 0.3, txt(BX[6] + 21, 72, "latest", 13, LW, weight=600)),
    g("fade", t_short, circle(BX[2] + 21, 34, 11, G) + txt(BX[2] + 21, 39, "✓", 14, LIME, weight=600)),
    g("up", t_cache - 0.6, rect(8, 84, 344, 104, P, 10, LW) + txt(22, 104, "cache", 13, MUT, "start")),
    g("pop", t_cache, rect(20, 112, 320, 30, MID, 8) + txt(32, 132, "balance at a finalized block", 13, LW, "start")
      + txt(328, 132, "keep", 13, LIME, "end", weight=600)),
    g("out", t_latest + 0.4, g("pop", t_cache + 0.5, rect(20, 148, 320, 30, MID, 8) + txt(32, 168, "balance at latest", 13, LW, "start")
                             + txt(328, 168, "for one block", 13, MUT, "end"))),
    g("fade", t_latest + 0.8, rect(20, 148, 320, 30, "none", 8, CORAL, 2, True) + txt(180, 168, "new block: ask again", 13, CORAL, weight=600)),
    g("fade", t_slot, txt(340, 104, f"a block every {_facts.SLOT_SECONDS} s", 12, MUT, "end")),
    g("fade", t_mix, txt(8, 208, "cache hits in our toy mix", 13, MUT, "start")),
    g("fade", t_93 - 0.2, txt(8, 232, "finalized", 13, LW, "start")),
    f'<rect class="grow" style="--d:{t_93:.2f}s" x="84" y="220" width="{228 * HIT_FINAL / 100:.0f}" height="16" rx="3" fill="{LIME}"/>',
    g("fade", t_93 + 0.4, txt(350, 233, f"{HIT_FINAL}%", 14, LIME, "end", weight=600)),
    g("fade", t_65 - 0.2, txt(8, 260, "latest", 13, LW, "start")),
    f'<rect class="grow" style="--d:{t_65:.2f}s" x="84" y="248" width="{228 * HIT_LATEST / 100:.0f}" height="16" rx="3" fill="{MUT}"/>',
    g("fade", t_65 + 0.4, txt(350, 261, f"{HIT_LATEST}%", 14, LW, "end", weight=600)),
    cap("settled answers can stay", t_65 + 0.9, y=290, fs=14),
]
figs["CacheFinal"] = join(*parts)

# ---------- 13 the number trap ----------
t_reorg, t_gave, t_repl, t_num, t_says, t_hash, t_look, t_old = (
    T(13, "reorg can put", 1.6), T(13, "gave Alice", 4.4), T(13, "was then replaced", 6.0), T(13, "filed by block number", 7.6),
    T(13, "still says", 9.0), T(13, "file by block hash", 10.6), T(13, "looks up which", 12.4), T(13, "old entry", 15.0))


def chain_block(x, hsh, bal, color):
    return (rect(x, 10, 132, 58, color, 9) + txt(x + 66, 30, f"block 100, {hsh}", 13, G if color != CORAL else INK, weight=600)
            + txt(x + 66, 54, f"Alice: {bal}", 15, G if color != CORAL else INK, weight=600))


parts = [
    g("out", t_repl, g("pop", max(0.3, t_reorg - 0.6), chain_block(24, HASH_A, BAL_A, LW))),
    g("fade", t_repl + 0.35, rect(24, 10, 132, 58, P, 9, CORAL, 2, True) + txt(90, 30, f"block 100, {HASH_A}", 13, CORAL)
      + txt(90, 54, "replaced", 14, CORAL, weight=600)),
    g("pop", t_repl + 0.3, chain_block(204, HASH_B, BAL_B, LIME)),
    drawn("M162 39 H198 m-8 -7 l8 7 l-8 7", t_repl + 0.1, LW),
    g("fade", t_repl + 0.6, txt(180, 90, "same number, different block", 13, MUT)),
    g("up", t_num, rect(8, 104, 164, 132, P, 10, CORAL) + txt(90, 126, "filed by number", 13, CORAL, weight=600)
      + rect(18, 138, 144, 30, MID, 7) + txt(90, 158, f"100 : {BAL_A}", 14, LW, code=True)),
    g("up", t_hash, rect(188, 104, 164, 132, P, 10, LIME) + txt(270, 126, "filed by hash", 13, LIME, weight=600)
      + rect(198, 138, 144, 30, MID, 7) + txt(270, 158, f"{HASH_A} : {BAL_A}", 14, MUT, code=True)),
    g("fade", t_says, txt(90, 196, "asked: 100", 13, MUT) + txt(90, 222, f"says {BY_NUMBER}", 17, CORAL, weight=600)),
    g("pop", t_says + 0.5, cross(148, 215, 7)),
    g("fade", t_look, txt(270, 191, f"100 is now {HASH_B}", 13, LW)),
    g("pop", t_look + 0.8, rect(198, 198, 144, 30, MID, 7, LIME) + txt(270, 218, f"{HASH_B} : {BY_HASH}", 14, LIME, code=True, weight=600)),
    g("fade", t_old, line(f"M206 153 H334", CORAL, 2.5) + txt(270, 251, "old entry: never asked", 12, CORAL)),
    cap("key the cache by block hash", t_old + 0.6, y=280),
]
figs["NumberTrap"] = join(*parts)

# ---------- 14 limits ----------
t_key, t_not, t_cu, t_ten, t_sixty, t_drain, t_429 = (
    T(14, "gets a budget", 0.8), T(14, "not cost the same", 3.4), T(14, "compute units", 5.6), T(14, "newest block number", 7.6),
    T(14, "log search sixty", 9.4), T(14, "drain a budget", 11.2), T(14, "Past the budget", 13.6))
B = int(BUDGET)
U1, _ = COST["eth_blockNumber"]
U6, N6 = COST["eth_getLogs"]
CALLS = N6                                   # the same number of calls for both keys
W = 320
parts = [
    g("fade", t_key, txt(180, 20, f"budget: {B:,} units per {WINDOW} seconds", 13, MUT)),
    g("up", t_key, rect(8, 34, 344, 76, P, 10, MID) + txt(20, 56, "key A: newest block number", 13, LW, "start", weight=600)
      + rect(20, 68, W, 18, MID, 4, LIME, 1.5)),
    g("up", t_key + 0.3, rect(8, 124, 344, 76, P, 10, MID) + txt(20, 146, "key B: log search", 13, LW, "start", weight=600)
      + rect(20, 158, W, 18, MID, 4, LIME, 1.5)),
    g("pop", t_ten, rect(272, 41, 72, 22, LIME, 6) + txt(308, 57, f"{U1} units", 13, G, weight=600)),
    g("pop", t_sixty, rect(272, 131, 72, 22, CORAL, 6) + txt(308, 147, f"{U6} units", 13, INK, weight=600)),
    f'<rect class="grow" style="--d:{t_drain:.2f}s" x="20" y="68" width="{W * CALLS * U1 / B:.1f}" height="18" rx="4" fill="{LIME}"/>',
    f'<rect class="grow" style="--d:{t_drain:.2f}s" x="20" y="158" width="{W * CALLS * U6 / B:.1f}" height="18" rx="4" fill="{CORAL}"/>',
    g("fade", t_drain + 0.6, txt(20, 103, f"{CALLS} calls: {CALLS * U1:,} used", 12, LIME, "start")
      + txt(20, 193, f"{CALLS} calls: {CALLS * U6:,} used", 12, CORAL, "start")),
    g("pop", t_429, g("shake", t_429 + 0.3, rect(84, 214, 192, 36, CORAL, 9) + txt(180, 238, "next log search: 429", 14, INK, weight=600))),
    g("fade", t_cu, txt(180, 272, "Alchemy prices and free limit, at time of writing", 12, MUT)),
    cap("charge by cost, not by call", t_429 + 0.6, y=292, fs=14),
]
figs["Budgets"] = join(*parts)

# ---------- 15 subscriptions ----------
t_ask, t_ten, t_every, t_ws, t_sub, t_push, t_dies, t_other, t_fetch = (
    T(15, "asking for the newest", 0.8), T(15, "ten thousand calls", 3.4), T(15, "comes every twelve", 5.6), T(15, "holds a", 7.4),
    T(15, "subscribes to one", 9.4), T(15, "pushes each new", 11.0), T(15, "node dies", 13.0), T(15, "subscribes to another", 14.4), T(15, "fetches the blocks", 15.8))
CX = [24 + 34.5 * i for i in range(10)]
parts = [g("up", 0.2, box(120, 90, 120, 40, "gateway", P, LW, fs=14))]
for x in CX:
    parts.append(g("pop", 0.3, circle(x, 190, 10, P, MUT)))
parts.append(g("fade", 0.4, txt(180, 216, f"{CLIENTS:,} apps", 13, MUT)))
parts.append(during(t_ask, t_ws, "".join(line(f"M{x} 178 L{150 + 6.7 * i} 134", CORAL, 1.5, True) for i, x in enumerate(CX))))
parts.append(during(t_ten, t_ws, txt(180, 240, f"{POLLS:,} calls a second", 14, CORAL, weight=600)))
parts.append(during(t_every, t_ws, txt(180, 260, f"a new block: every {_facts.SLOT_SECONDS} s", 13, MUT)))
parts.append(g("fade", t_ws, "".join(line(f"M{x} 178 L{150 + 6.7 * i} 134", LIME, 1.5) for i, x in enumerate(CX))
              + txt(180, 240, "open WebSockets", 14, LIME, weight=600)))
parts += [
    g("up", max(0.5, t_ws), box(40, 12, 110, 38, "node A", fs=14) + box(210, 12, 110, 38, "node B", fs=14)),
    g("out", t_dies, g("fade", t_sub, line("M95 50 L160 90", LIME, 3) + txt(92, 76, "1 subscription", 12, LIME, weight=600))),
    dot(t_push, [(95, 56), (170, 90)], LIME, 7),
    g("fade", t_push + 0.5, txt(180, 260, f"{PUSHES:,} pushes per block", 13, LW)),
]
for i, x in enumerate(CX):
    parts.append(dot(t_push + 0.6, [(180, 132), (x, 190)], LIME, 6))
parts += [
    g("fade", t_dies, rect(40, 12, 110, 38, P, 9, CORAL, 3) + txt(95, 36, "node A", 14, CORAL, weight=600) + cross(136, 31, 6)),
    g("fade", t_other, line("M265 50 L200 90", LIME, 3) + txt(272, 76, "resubscribe", 12, LIME, weight=600)),
    g("pop", t_fetch, rect(250, 92, 102, 36, LIME, 8) + txt(301, 107, "fetch blocks", 12, G) + txt(301, 122, f"{MISSED[0]}, {MISSED[1]}", 13, G, code=True, weight=600)),
    cap("one in, many out, no gaps", t_fetch + 0.6, y=288),
]
figs["FanOut"] = join(*parts)

# ---------- 16 walk ----------
t_al, t_key, t_turn, t_hash, t_miss, t_pick, t_save, t_again = (
    T(16, "latest balance", 0.6), T(16, "checks her", 2.4), T(16, "turns latest into", 4.2), T(16, "and its hash", 6.4),
    T(16, "cache has nothing", 7.6), T(16, "picks a node", 9.2), T(16, "saves the answer", 11.6), T(16, "same question", 14.0))
CX, CY = GW_X + GW_W / 2, 182                    # the cache sits inside the gateway
HS = [START + 1, START + 1, START, START + 1, STUCK]
NODE_IN = (NX - 6, NY[WNODE - 1] + NH / 2)
parts = [wires(), app_box("Alice"), rect(GW_X, 14, GW_W, 210, P, 12, LW) + txt(CX, 126, "gateway", 14, LW, weight=600)]
for i in range(5):
    if i == 4:
        parts.append(rect(NX, NY[i], NW, NH, P, 8, MID, 2, True) + txt(NX + 10, NY[i] + 22, "node 5", 13, MID, "start") + height(i, HS[i], MID))
    else:
        parts.append(node_box(i) + height(i, HS[i]))
parts += [
    g("fade", t_al, txt(8, 166, "balance,", 12, LW, "start") + txt(8, 182, "latest?", 12, LW, "start")),
    dot(t_al + 0.2, [APP_R, GW_IN], LW, 6),
    g("pop", t_key, rect(GW_X + 6, 24, GW_W - 12, 30, MID, 7) + txt(CX, 44, "budget ok", 12, LIME)),
    g("pop", t_turn, rect(GW_X + 6, 60, GW_W - 12, 46, MID, 7) + txt(CX, 78, f"block {WBLOCK}", 12, LW)),
    g("fade", t_hash, txt(CX, 97, f"hash {WHASH}", 12, LIME, code=True)),
    g("out", t_save + 0.5, g("fade", t_miss, rect(GW_X + 6, 150, GW_W - 12, 64, P, 8, CORAL) + txt(CX, 170, "cache", 12, MUT)
                             + txt(CX, 198, "miss", 14, CORAL, weight=600))),
    g("fade", t_save + 0.8, rect(GW_X + 6, 150, GW_W - 12, 64, MID, 8, LIME) + txt(CX, 170, "cache", 12, MUT)
      + txt(CX, 190, f"{WHASH}:", 12, LW, code=True) + txt(CX, 207, WBAL, 14, LIME, code=True, weight=600)),
    dot(t_pick, [GW_OUT, NODE_IN], LIME, 7, 0.6),
    g("fade", t_pick + 0.6, rect(NX, NY[WNODE - 1], NW, NH, "none", 8, LIME, 3.5)),
    dot(t_save, [NODE_IN, GW_OUT], LIME, 7, 0.5),
    dot(t_save + 0.8, [GW_IN, APP_R], LIME, 7, 0.4),
    g("pop", t_save + 1.3, rect(8, 190, 90, 30, LIME, 8) + txt(53, 210, f"reply: {WBAL}", 13, G, weight=600)),
    dot(t_again, [APP_R, (CX, 112), (CX, 148)], LW, 7, 0.35),
    dot(t_again + 1.0, [(CX, 148), (CX, 112), APP_R], LIME, 7, 0.35),
    g("up", t_again + 0.6, rect(8, 236, 344, 30, P, 8, LIME) + txt(20, 256, "asked again, same block", 13, LW, "start")
      + txt(340, 256, "cache hit, no node", 13, LIME, "end", weight=600)),
    cap("check, pin, cache, route", t_again + 1.8, y=290, fs=14),
]
figs["Walk"] = join(*parts)

# ---------- 17 trade-off ----------
t_strict, t_fewer, t_zero, t_one, t_all, t_choice, t_gws, t_spof = (
    T(17, "stricter height check", 0.6), T(17, "fewer nodes", 2.8), T(17, "allowing no lag", 4.8), T(17, "one node carrying", 6.6),
    T(17, "whole pool stalls", 9.0), T(17, "how old", 13.0), T(17, "run several gateways", 12.6), T(17, "single point", 14.4))


def panel(x, title, color):
    return rect(x, 8, 164, 132, P, 10, color) + txt(x + 82, 30, title, 13, color, weight=600)


def cell(x, y, k, on):
    return (rect(x, y, 62, 26, LIME if on else P, 6, None if on else MID, 1.5)
            + txt(x + 31, y + 18, f"node {k}", 12, G if on else MID, weight=600))


parts = [g("up", t_strict, panel(8, "no lag allowed", CORAL)), g("up", t_strict + 0.3, panel(188, "one block allowed", LIME))]
for k in range(4):
    dx, dy = 70 * (k % 2), 32 * (k // 2)
    parts.append(g("fade", t_fewer, cell(24 + dx, 42 + dy, k + 1, k < FEW0)))
    parts.append(g("fade", t_fewer + 0.3, cell(204 + dx, 42 + dy, k + 1, k < FEW1)))
parts += [
    g("pop", t_one, txt(90, 126, f"{FEW0} carries it all", 13, CORAL, weight=600)),
    g("pop", t_one + 0.4, txt(270, 126, f"{FEW1} share it", 13, LIME, weight=600)),
    g("fade", t_zero, txt(180, 156, "fewest ready nodes in our toy run", 12, MUT)),
    g("up", t_all, rect(8, 166, 172, 40, P, 8, CORAL) + txt(94, 183, f"all {STALLED} stuck at {START + 1}", 13, LW, weight=600)
      + txt(94, 199, "height check: all ok", 12, CORAL)),
    g("up", t_choice, rect(188, 166, 164, 40, P, 8, LIME) + txt(270, 183, f"block is {AGE} s old", 13, LW, weight=600)
      + txt(270, 199, f"over {MAX_AGE} s: stale", 12, LIME)),
    g("up", t_gws, box(40, 216, 124, 36, "gateway", P, LIME, fs=13) + box(196, 216, 124, 36, "gateway", P, LIME, fs=13)),
    cap("one front door is a single point", t_spof, y=284),
]
figs["Tradeoff"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
