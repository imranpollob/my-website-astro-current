"""Generate the sd-load-balancing short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/sd-load-balancing/figures.py src/components/shorts/figures/sd-load-balancing
Every number comes from sims/*.out (checked by scripts/lang/check.py). Animation timings come from the
narration's word timings in public/shorts/sd-load-balancing/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-load-balancing"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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


# ---------- checked numbers (from sims/*.out) ----------
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


POL, CHO, HERD, FAIL, LAY, WALK = (read(n + ".out") for n in ["policies", "choices", "herding", "failure", "layers", "walk"])


def pol(name):
    p99, mean, share, queues = find(POL, name + r": p99 (\d+) ms, mean (\d+) ms, share \[([\d, ]+)\], queues at 5 s \[([\d, ]+)\]")[0]
    return int(p99), int(mean), [int(x) for x in share.split(",")], [int(x) for x in queues.split(",")]


RR, LC, P2 = pol("round robin"), pol("least connections"), pol("two choices")
NREQ = sum(RR[2])
SHARE_PCT = [round(100 * s / NREQ) for s in LC[2]]
RR_P99_S = round(RR[0] / 1000)
LC_P99 = LC[0]
OFFERED = int(find(FAIL, r"requests sent to the dead copy: (\d+)")[0][0])
MEAN_D = {int(d): float(v) for d, v in find(CHO, r"d (\d+): mean time ([\d.]+) .*")}
GAP = find(CHO, r"two choices closes (\d+)% of the gap.*")[0][0]
LEAST_P99, LEAST_Q = [int(x) for x in find(HERD, r"least loaded: p99 (\d+) ms, mean \d+ ms, longest queue (\d+)")[0]]
TWO_P99, TWO_Q = [int(x) for x in find(HERD, r"two choices: p99 (\d+) ms, mean \d+ ms, longest queue (\d+)")[0]]
VIEW, NOW_EMPTY = [json.loads(x) for x in find(HERD, r"emptiest batch (\[.*\]) -> (\[.*\])")[0]]
NOW_TWO = json.loads(find(HERD, r"two choices batch \[.*\] -> (\[.*\])")[0][0])
HEAD = {int(r): (int(a), int(b)) for r, a, b in find(FAIL, r"(\d+) a second: (\d+)% busy with four, (\d+)% with three")}
LOST = int(find(FAIL, r"carts lost in memory: (\d+); with a shared store: 0")[0][0])
ADDR, PORT = find(LAY, r"layer 4 sees \('([\d.]+)', (\d+)\) for both")[0]
PATH_A, PATH_B = find(LAY, r"layer 7 routes (\S+) to pay and (\S+) to pics")[0]
W_HEALTHY = find(WALK, r"healthy (.*)")[0][0].split()
W_PAIR = find(WALK, r"rolled (\S+) (\S+) with (\d+) (\d+)")[0]
W_PICK = find(WALK, r"pick (\S+)")[0][0]
assert SHARE_PCT[3] < 10 and RR[3][3] == 225 and LC[0] < 250 and HEAD[240] == (60, 80) and HEAD[320] == (80, 107)


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    return g("out", t, old) + g("fade", t + 0.3, new)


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


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def dot(x, y, r=6, fill=LIME):
    return circle(x, y, r, fill)


def join(*parts):
    return "\n".join(parts)


def route(points, times, inner):
    """inner sits at points[-1]; it starts at points[0] and walks to each next point at times[i] (len(times) == len(points) - 1)."""
    token = inner
    for i in range(len(points) - 1, 0, -1):
        token = move(times[i - 1], points[i - 1][0] - points[i][0], points[i - 1][1] - points[i][1], token)
    return token


def flight(t0, times, points, fill=LIME, r=6, stay=False, gone_at=None):
    """A request dot that appears at points[0] at t0 and walks along points."""
    x, y = points[-1]
    inner = route(points, times, dot(x, y, r, fill))
    inner = g("fade", t0, inner)
    if gone_at is not None:
        inner = g("out", gone_at, inner)
    return inner


def server(x, y, w, h, name, state="ok", fs=13):
    if state == "ok":
        return rect(x, y, w, h, P, 9, LIME) + txt(x + w / 2, y + h / 2 + 4.5, name, fs, LW, weight=600)
    if state == "slow":
        return rect(x, y, w, h, P, 9, CORAL, 2.5) + txt(x + w / 2, y + h / 2 + 4.5, name, fs, CORAL, weight=600)
    return rect(x, y, w, h, MID, 9, MID) + txt(x + w / 2, y + h / 2 + 4.5, name, fs, MUT, weight=600)


def balancer(x, y, w, h, fs=13, label=("load", "balancer")):
    out = rect(x, y, w, h, LW, 10)
    if len(label) == 2:
        out += txt(x + w / 2, y + h / 2 - 2, label[0], fs, G, weight=600) + txt(x + w / 2, y + h / 2 + 14, label[1], fs, G, weight=600)
    else:
        out += txt(x + w / 2, y + h / 2 + 5, label[0], fs, G, weight=600)
    return out


def person(x, y, name, r=15):
    return circle(x, y, r, LW) + txt(x, y + 5, name[0], 15, G, weight=600) + txt(x, y + r + 16, name, 12, MUT)


def num_words(n):
    return str(n)


figs = {}

# ---------- 1 cover ----------
SY = [24, 82, 140, 198]
parts = [
    g("fade", 0.1, person(34, 128, "Alice") + person(34, 196, "Bob")),
    drawn("M52 134 L92 158", 0.4, LW, 2.5), drawn("M52 190 L92 168", 0.5, LW, 2.5),
    g("up", 0.3, balancer(92, 118, 72, 90)),
]
for i, y in enumerate(SY):
    parts.append(drawn(f"M164 163 L232 {y + 21}", 0.8 + 0.1 * i, MUT, 2))
    parts.append(g("pop", 0.9 + 0.12 * i, server(232, y, 112, 42, f"copy {i + 1}")))
    parts.append(dot(200 + 8 * (i % 2), 163 + (y + 21 - 163) * (0.52 + 0.04 * (i % 2)), 5.5))
parts.append(cap("One address, many copies", 1.8, y=272))
figs["Cover"] = join(*parts)

# ---------- 2 the puzzle: noon crush ----------
t_noon, t_one, t_line, t_fail, t_four, t_who = (T(2, "At noon", 0.4), T(2, "One server answers", 2.4), T(2, "Its line", 4.6),
                                                 T(2, "start to fail", 6.4), T(2, "four copies", 8.4), T(2, "who decides", 10.6))
crowd = ""
for r in range(4):
    for c in range(4):
        crowd += dot(24 + 20 * c, 96 + 22 * r, 6.5, LW)
phase1 = join(
    g("up", t_one, rect(214, 108, 104, 56, P, 10, LIME) + txt(266, 142, "one server", 14, LW, weight=600)),
    *[g("pop", t_line + 0.25 * i, rect(190 - 16 * i, 130, 12, 12, LIME if i < 4 else CORAL, 3)) for i in range(6)],
    *[g("pop", t_fail + 0.25 * i, cross(236 + 28 * i, 86, 8)) for i in range(3)],
)
phase2 = join(
    g("fade", t_four, "".join(rect(236, y, 100, 34, P, 9, LIME) + txt(286, y + 22, f"copy {i + 1}", 13, LW, weight=600) for i, y in enumerate([58, 104, 150, 196]))),
    g("fade", t_four, "".join(line(f"M170 150 L236 {y + 17}", MUT, 2) for y in [58, 104, 150, 196]) + balancer(110, 112, 60, 76, 12)),
    g("pop", t_who, rect(118, 38, 44, 40, CORAL, 10) + txt(140, 66, "?", 24, INK, weight=600)),
)
figs["NoonCrush"] = join(
    g("fade", t_noon, crowd + txt(54, 80, "10,000 people", 13, MUT) ),
    g("out", t_four, phase1),
    phase2,
)

# ---------- 4 many copies, one address ----------
t_lanes, t_door, t_lb, t_know, t_copies, t_each = (T(4, "several checkout lanes", 3.5), T(4, "one person at the door", 6.0), T(4, "The load balancer", 8.9),
                                                    T(4, "Alice and Bob", 11.9), T(4, "identical copies", 15.4), T(4, "each request", 17.0))
LB = (96, 108, 72, 84)
SX, SYS = 236, [26, 90, 154, 218]
parts = [
    g("pop", t_door, balancer(*LB)),
    g("fade", t_know, person(34, 118, "Alice") + person(34, 196, "Bob")),
    g("fade", t_know + 0.3, pill(86, 52, 92, 26, "one address", P, MUT, MUT, 12)),
]
for i, y in enumerate(SYS):
    parts.append(g("fade", t_lanes + 0.25 * i, rect(SX, y, 108, 34, P, 9, LIME)))
    parts.append(g("out", t_copies, g("fade", t_lanes + 0.25 * i, txt(SX + 54, y + 22, f"lane {i + 1}", 13, LW, weight=600))))
    parts.append(g("fade", t_copies + 0.2 * i, txt(SX + 54, y + 22, f"copy {i + 1}", 13, LW, weight=600)))
    parts.append(g("fade", t_lb, line(f"M168 150 L{SX} {y + 17}", MID, 2)))
who = [(34, 118), (34, 196), (34, 118), (34, 196)]
for i, (cx, cy) in enumerate(who):
    t = t_each + 0.6 * i
    parts.append(flight(t, [t + 0.45], [(cx + 16, cy), (96, 150)], LW, 6, gone_at=t + 0.5))
    parts.append(flight(t + 0.5, [t + 0.5], [(168, 150), (SX + 14, SYS[i] + 17)], LIME, 6))
parts.append(g("fade", t_each + 3.0, txt(180, 282, "any copy can answer", 15, LIME, weight=600)))
figs["OneAddress"] = join(*parts)

# ---------- 5 stateless ----------
t_state, t_nothing, t_store, t_req1, t_next = (T(5, "stateless", 1.6), T(5, "No copy keeps", 3.0), T(5, "shared store", 6.2), T(5, "every copy can read", 8.0), T(5, "send her next request", 9.0))
CX = [14, 134, 254]
parts = [
    g("fade", 0.2, person(180, 34, "Alice", 14)),
    g("up", t_state, "".join(rect(x, 100, 92, 44, P, 9, LIME) + txt(x + 46, 127, f"copy {i + 1}", 14, LW, weight=600) for i, x in enumerate(CX))),
    g("up", t_store, rect(50, 206, 260, 56, P, 12, LW) + txt(180, 228, "shared store", 14, MUT) + txt(180, 250, "Alice: cart", 15, LIME, weight=600)),
]
for i, x in enumerate(CX):
    parts.append(g("fade", t_store + 0.3, line(f"M{x + 46} 144 V206", MID, 2, True)))
# request one to copy one, request two to copy three; the copy reads the cart from the store
parts.append(flight(t_req1 - 0.6, [t_req1 - 0.1], [(180, 52), (60, 100)], LIME, 8, gone_at=t_req1 + 0.5))
parts.append(g("fade", t_req1 + 0.2, drawn(f"M{CX[0] + 46} 144 V206", 0.0, LIME, 3)))
parts.append(flight(t_next - 0.2, [t_next + 0.3], [(180, 52), (300, 100)], LIME, 8, gone_at=t_next + 1.0))
parts.append(g("fade", t_next + 0.9, drawn(f"M{CX[2] + 46} 144 V206", 0.0, LIME, 3)))
parts.append(g("fade", t_next + 0.6, txt(180, 284, "both copies read the same cart", 14, LIME, weight=600)))
figs["StatelessCopies"] = join(*parts)

# ---------- 6 layer four and layer seven ----------
t_four, t_addr, t_hand, t_seven, t_open, t_pay, t_pics = (T(6, "A layer four", 0.6), T(6, "reads only the address", 2.4), T(6, "hands the whole connection", 7.0),
                                                           T(6, "A layer seven", 9.6), T(6, "opens the envelope", 11.2), T(6, "so payments", 14.0), T(6, "pictures to the picture", 17.0))
env4 = rect(14, 36, 138, 56, LW, 6) + line("M14 38 L83 70 L152 38", MUT, 2) + txt(83, 83, f"{ADDR}:{PORT}", 12, G, code=True, weight=600)
parts = [
    g("fade", t_four, txt(14, 24, "layer 4", 14, LIME, "start", weight=600)),
    g("up", t_four + 0.2, env4),
    g("fade", t_addr, rect(8, 70, 150, 22, "none", 5, LIME, 3)),
    g("fade", t_hand - 0.3, "".join(rect(250, 36 + 24 * i, 96, 18, P, 6, LIME if i == 1 else MID) + txt(298, 49 + 24 * i, "copy", 12, LW) for i in range(3))),
    drawn("M156 66 H244", t_hand, LIME, 3),
    g("fade", t_hand + 0.6, txt(200, 58, "connection", 12, MUT)),
    g("fade", t_seven, txt(14, 118, "layer 7", 14, LIME, "start", weight=600)),
    g("up", t_seven + 0.2, rect(14, 156, 138, 70, LW, 6)),
    g("fade", t_open, line("M14 156 L83 128 L152 156", MUT, 2)),
    g("out", t_pics, g("fade", t_open + 0.2, txt(83, 196, f"GET {PATH_A}", 12, G, code=True, weight=600))),
    g("fade", t_pics + 0.3, txt(83, 196, f"GET {PATH_B}", 12, G, code=True, weight=600)),
    g("fade", t_seven + 0.4, rect(236, 142, 110, 36, P, 9, MID) + txt(291, 165, "payment copies", 12, LW, weight=600)),
    g("fade", t_seven + 0.6, rect(236, 192, 110, 36, P, 9, MID) + txt(291, 215, "picture copies", 12, LW, weight=600)),
    g("out", t_pics, g("fade", t_pay, rect(236, 142, 110, 36, "none", 9, LIME, 3) + line("M156 180 L230 162", LIME, 3))),
    g("fade", t_pics, rect(236, 192, 110, 36, "none", 9, LIME, 3) + line("M156 196 L230 208", LIME, 3)),
]
figs["LayersFourSeven"] = join(*parts)


# ---------- 7 and 8 shared rows ----------
RY = [22, 76, 130, 184]
RH = 40
RX = 112


def rows_base(slow_state="ok", t0=0.2, last="slow copy"):
    out = [g("up", t0, balancer(18, 66, 58, 100, 12))]
    for i, y in enumerate(RY):
        name = last if i == 3 else f"copy {i + 1}"
        st = slow_state if i == 3 else "ok"
        out.append(g("fade", t0 + 0.1 * i, line(f"M76 116 L{RX} {y + RH / 2}", MID, 2)))
        out.append(g("pop", t0 + 0.1 * i, server(RX, y, 84, RH, name, st)))
    return out


# ---------- 7 taking turns fails on a slow copy ----------
t_turns, t_deal, t_slow, t_quarter, t_grow, t_p99 = (T(7, "take turns", 1.0), T(7, "one two three four", 2.6), T(7, "five times slower", 6.0),
                                                      T(7, "It still gets a quarter", 8.0), T(7, "never stops growing", 12.4), T(7, "p99 latency", 13.6))
parts = rows_base()
for k in range(8):
    i = k % 4
    t = t_deal + 0.45 * k
    cx, cy = 76, 116
    chip = lambda x, y: circle(x, y, 10, LW) + txt(x, y + 4.5, str(k + 1), 12, G, weight=600)
    ex, ey = 214 + 24 * (k // 4), RY[i] + RH / 2
    parts.append(g("out", t_slow - 0.3, g("fade", t, route([(cx, cy), (ex, ey)], [t + 0.05], chip(ex, ey)))))
parts.append(g("fade", t_slow, rect(RX - 4, RY[3] - 4, 92, RH + 8, "none", 11, CORAL, 3) + txt(RX + 42, RY[3] + RH + 20, "5x slower", 13, CORAL, weight=600)))
QW = 118
for i, y in enumerate(RY):
    q = RR[3][i]
    w = max(3, round(QW * q / RR[3][3])) if q else 0
    if i == 3:
        parts.append(g("grow", t_grow, rect(202, y + 12, QW, 16, CORAL, 4)))
        parts.append(g("fade", t_grow + 1.0, txt(202 + QW + 6, y + 25, str(q), 15, CORAL, "start", weight=600)))
    else:
        parts.append(g("fade", t_grow, (rect(202, y + 12, w, 16, LIME, 4) if w else "") + txt(210 + w, y + 25, str(q), 13, MUT, "start")))
parts.append(g("fade", t_grow, txt(202, 14, "waiting after five seconds", 12, MUT, "start")))
parts.append(g("fade", t_quarter, txt(180, 262, f"gets {round(0.25 * 240)} a second, can do {round(1000 / 50)}", 14, CORAL, weight=600)))
parts.append(cap(f"p99 latency {RR_P99_S} seconds", t_p99, y=286, color=CORAL))
figs["TurnsFail"] = join(*parts)

# ---------- 8 least connections ----------
t_count, t_in, t_fewest, t_skip, t_under, t_fall = (T(8, "count instead", 1.0), T(8, "in progress", 2.8), T(8, "the copy with the fewest", 5.0),
                                                     T(8, "gets skipped", 8.0), T(8, "under a tenth", 10.0), T(8, "p99 latency", 12.0))
parts = rows_base("slow")
parts.append(g("fade", t_count, txt(180, 266, "send to the fewest in progress", 13, MUT)))
# eight dots, steering to the copies with fewer requests in progress; the slow copy keeps each one longer, so it gets fewer
targets = [0, 1, 2, 0, 3, 1, 2, 0]
for k, i in enumerate(targets):
    t = t_fewest + 0.8 * k
    ex, ey = 214 + 24 * targets[:k].count(i), RY[i] + RH / 2
    chip = circle(ex, ey, 10, LW) + txt(ex, ey + 4.5, str(k + 1), 12, G, weight=600)
    parts.append(g("out", t_under - 0.3, g("fade", t, route([(76, 116), (ex, ey)], [t + 0.05], chip))))
SW = 120
for i, y in enumerate(RY):
    w = round(SW * SHARE_PCT[i] / max(SHARE_PCT))
    col = CORAL if i == 3 else LIME
    parts.append(g("grow", t_under, rect(202, y + 12, w, 16, col, 4)))
    parts.append(g("fade", t_under + 0.9, txt(202 + w + 6, y + 25, f"{SHARE_PCT[i]}%", 14, col if i == 3 else LW, "start", weight=600)))
parts.append(g("fade", t_under, txt(202, 14, "share of the requests", 12, MUT, "start")))
parts.append(cap(f"p99 latency {LC_P99} ms, was {RR_P99_S} seconds", t_fall, y=286))
figs["LeastConnections"] = join(*parts)

# ---------- 9 two choices, old numbers ----------
t_count9, t_old, t_emptiest, t_batch, t_dice, t_two, t_envoy = (T(9, "Counting every copy", 0.6), T(9, "never quite fresh", 3.0), T(9, "single emptiest copy", 6.0),
                                                                  T(9, "whole batch", 7.8), T(9, "roll two dice", 10.0), T(9, "look at those two copies", 14.0), T(9, "Envoy", 20.0))
SXS = [14 + 60 * i for i in range(5)]
BW = 52


def panel(y0, counts, final, cls_t, pairs=None, winners=None, color=LIME, ttimes=()):
    out = []
    for i, x in enumerate(SXS):
        out.append(rect(x, y0, BW, 34, P, 8, MID))
        out.append(txt(x + BW / 2, y0 + 23, str(counts[i]), 17, LW, weight=600))
    return join(*out)


# top panel: always the emptiest (numbers are a little old)
y1, y2 = 34, 168
top = [g("fade", t_count9, txt(14, 22, "always the emptiest, numbers a little old", 13, CORAL, "start", weight=600))]
for i, x in enumerate(SXS):
    top.append(g("fade", t_count9, rect(x, y1 + 8, BW, 34, P, 8, MID) + txt(x + BW / 2, y1 + 31, str(VIEW[i]), 17, LW, weight=600)))
best = min(range(5), key=lambda j: (VIEW[j], j))
top.append(g("out", t_batch + 1.0, g("fade", t_old, txt(SXS[best] + BW / 2, y1 + 58, "looks emptiest", 12, LIME))))
for k in range(5):
    t = t_batch + 0.35 * k
    top.append(flight(t, [t + 0.3], [(180, y1 - 4), (SXS[best] + BW / 2, y1 + 25)], CORAL, 8, gone_at=t + 0.45))
top.append(g("fade", t_batch + 0.6, rect(SXS[best], y1 + 8, BW, 34, CORAL, 8) + txt(SXS[best] + BW / 2, y1 + 31, str(NOW_EMPTY[best]), 17, INK, weight=600)))
top.append(g("fade", t_batch + 1.6, txt(346, y1 + 58, f"longest line {LEAST_Q}", 13, CORAL, "end", weight=600)))
# bottom panel: two choices
bot = [g("fade", t_dice, txt(14, y2 - 12, "two random copies, take the lighter", 13, LIME, "start", weight=600))]
for i, x in enumerate(SXS):
    bot.append(g("fade", t_dice, rect(x, y2 + 4, BW, 34, P, 8, MID) + txt(x + BW / 2, y2 + 27, str(VIEW[i]), 17, LW, weight=600)))
PAIRS = [(0, 4), (2, 1), (3, 1), (4, 2), (0, 3)]
cnt = list(VIEW)
for k, (a, b) in enumerate(PAIRS):
    t = t_two - 1.0 + 1.0 * k
    w = a if VIEW[a] <= VIEW[b] else b
    bot.append(during(t, t + 0.9, rect(SXS[a], y2 + 4, BW, 34, "none", 8, LIME, 3) + rect(SXS[b], y2 + 4, BW, 34, "none", 8, LIME, 3)))
    bot.append(flight(t + 0.4, [t + 0.7], [(180, y2 - 20), (SXS[w] + BW / 2, y2 + 21)], LIME, 8, gone_at=t + 0.95))
    cnt[w] += 1
    # the number is replaced as each request lands
bot.append(g("fade", t_two + 4.4, "".join(rect(x, y2 + 4, BW, 34, P, 8, LIME) + txt(x + BW / 2, y2 + 27, str(NOW_TWO[i]), 17, LW, weight=600) for i, x in enumerate(SXS))))
bot.append(g("fade", t_two + 4.6, txt(346, y2 + 58, f"longest line {TWO_Q}", 13, LIME, "end", weight=600)))
figs["TwoChoices"] = join(*top, *bot, cap("a quarter as long", t_two + 5.0, y=282))

# ---------- 10 the second choice is the big win ----------
t_study, t_second, t_third, t_nums = (T(10, "Mitzenmacher studied", 0.6), T(10, "A second choice", 5.0), T(10, "A third adds", 8.0), T(10, "In our toy run", 10.0))
rows = [("one choice", MEAN_D[1], CORAL, t_study + 1.2), ("two choices", MEAN_D[2], LIME, t_second), ("three choices", MEAN_D[3], LW, t_third), ("ask all", MEAN_D[100], MUT, t_third + 1.4)]
parts = [g("fade", 0.2, txt(180, 26, "mean time in the system, toy run of 100 servers", 13, MUT, weight=600))]
scale = 200 / MEAN_D[1]
for i, (name, v, col, t) in enumerate(rows):
    y = 52 + 54 * i
    parts.append(g("fade", 0.4 + 0.1 * i, txt(14, y + 22, name, 14, LW, "start", weight=600)))
    parts.append(g("grow", t, rect(112, y, round(v * scale), 32, col, 5)))
    parts.append(g("fade", t + 0.9, txt(112 + round(v * scale) + 8, y + 22, f"{v:.1f}", 16, col, "start", weight=600)))
parts.append(cap(f"two choices closes {GAP}% of the gap", t_nums + 2.0, y=284))
figs["SweetSpot"] = join(*parts)

# ---------- 11 health checks ----------
t_ask, t_two11, t_back, t_die, t_rec, t_total = (T(11, "asks each copy", 0.8), T(11, "fails twice in a row", 3.2), T(11, "passes again", 6.4),
                                                  T(11, "dies just after", 9.0), T(11, "receives sixty", 11.0), T(11, "one hundred eighty", 14.2))
parts = rows_base("ok", last="copy 4")
# the checks: a ping goes out and a tick comes back, for every copy
for i, y in enumerate(RY):
    t = t_ask + 0.25 * i
    parts.append(flight(t, [t + 0.4], [(76, 116), (RX + 14, y + RH / 2)], MUT, 4.5, gone_at=t + 0.5))
    parts.append(g("fade", t + 0.6, tick(RX + 104, y + RH / 2, LIME, 3)))
# the rule
parts.append(g("fade", t_two11, rect(222, 22, 126, 56, P, 9, MID) + txt(285, 42, "2 fails in a row", 13, CORAL, weight=600) + txt(285, 62, "out of rotation", 13, MUT)))
parts.append(g("fade", t_back, rect(222, 88, 126, 36, P, 9, MID) + txt(285, 111, "1 pass: back in", 13, LIME, weight=600)))
# the death of copy three, timeline at the bottom
DY = RY[2] + RH / 2
parts.append(g("fade", t_die, rect(RX - 4, RY[2] - 4, 92, RH + 8, MID, 11, CORAL, 3) + txt(RX + 42, RY[2] + 25, "copy 3", 13, MUT, weight=600) + cross(RX + 104, DY, 8)))
AX = lambda s: 30 + 75 * s
parts.append(g("fade", t_die, line(f"M{AX(0)} 246 H{AX(4)}", MID, 3) + "".join(line(f"M{AX(s)} 240 V252", MID, 2) + txt(AX(s), 270, f"{s}s", 12, MUT) for s in range(5))))
parts.append(g("pop", t_die, tick(AX(0), 232, LIME, 3)))
parts.append(g("pop", t_die + 0.5, cross(AX(1), 232, 6)))
parts.append(g("grow", t_rec, rect(AX(1), 240, AX(4) - AX(1), 12, CORAL, 3)))
parts.append(g("pop", t_rec + 0.6, cross(AX(2), 232, 6)))
parts.append(g("pop", t_rec + 1.4, cross(AX(4), 232, 6)))
parts.append(g("fade", t_total, txt(AX(2.5), 292, f"{OFFERED} requests fail", 15, CORAL, weight=600)))
parts.append(g("fade", t_rec + 1.9, rect(RX - 4, RY[2] - 4, 92, RH + 8, "none", 11, MUT, 3, True)))
figs["HealthCheck"] = join(*parts)

# ---------- 12 sticky sessions ----------
t_cart, t_sticky, t_crash, t_lost, t_store, t_none = (T(12, "keep Alice's cart", 0.8), T(12, "sticky session", 5.0), T(12, "crashes", 7.4), T(12, "one crash drops", 11.0),
                                                       T(12, "shared store", 13.5), T(12, "no cart is lost", 16.0))
STY = [26, 86, 146, 206]
parts = [
    g("fade", 0.2, person(32, 120, "Alice")),
    g("up", 0.2, balancer(80, 96, 62, 82, 12)),
    drawn("M50 124 L80 134", 0.3, LW, 2.5),
]
for i, y in enumerate(STY):
    parts.append(g("fade", 0.3 + 0.1 * i, line(f"M142 137 L196 {y + 18}", MID, 2)) + g("pop", 0.3 + 0.1 * i, server(196, y, 84, 36, f"copy {i + 1}")))
parts.append(g("fade", t_cart, rect(204, STY[1] + 22, 68, 16, "none", 4, "none")))  # keeps layout stable
parts.append(g("out", t_crash, g("pop", t_cart, rect(204, STY[1] + 38, 68, 20, LIME, 5) + txt(238, STY[1] + 52, "cart", 12, G, weight=600))))
parts.append(g("fade", t_sticky, line(f"M142 137 L196 {STY[1] + 18}", LIME, 4.5)))
parts.append(g("out", t_crash, g("fade", t_sticky, txt(150, STY[1] - 2, "always copy 2", 12, LIME, "start", weight=600))))
parts.append(g("pop", t_crash, rect(194, STY[1] - 2, 88, 40, "none", 11, CORAL, 3) + cross(271, STY[1] + 18, 7)))
parts.append(g("fade", t_lost, rect(204, STY[2] + 38, 68, 20, "none", 5, CORAL, 2, True) + txt(238, STY[2] + 52, "no cart", 12, CORAL, weight=600)))
parts.append(g("fade", t_lost, txt(180, 270, f"{LOST} of 1000 carts gone", 15, CORAL, weight=600)))
# the shared store
parts.append(g("up", t_store, rect(298, 36, 54, 218, P, 10, LIME) + txt(325, 140, "shared", 12, LW, weight=600) + txt(325, 156, "store", 12, LW, weight=600)
               + rect(304, 176, 42, 20, LIME, 5) + txt(325, 190, "cart", 12, G, weight=600)))
parts.append(g("fade", t_store + 0.3, "".join(line(f"M280 {y + 18} H298", LIME, 2, True) for y in STY)))
parts.append(g("fade", t_none, rect(0, 258, 360, 36, G, 0) + txt(180, 276, "0 carts lost", 15, LIME, weight=600)))
figs["StickyTrap"] = join(*parts)

# ---------- 13 the balancer needs a spare ----------
t_one, t_dies, t_two, t_name, t_fail13, t_amz = (T(13, "One balancer", 0.6), T(13, "If it dies", 3.0), T(13, "run at least two", 4.6),
                                                  T(13, "address name", 7.0), T(13, "When one fails", 9.6), T(13, "Amazon's application balancer", 13.0))
SXB = [14 + 85 * i for i in range(4)]
parts = [g("fade", 0.2, person(40, 34, "Alice", 13))]
for i, x in enumerate(SXB):
    parts.append(g("fade", 0.4, server(x, 214, 76, 34, f"copy {i + 1}")))
b1, b2 = (70, 112, 96, 44), (206, 112, 96, 44)
parts.append(g("fade", 0.3, "".join(line(f"M118 156 L{x + 38} 214", MID, 1.5) for x in SXB)))
parts.append(g("up", 0.3, balancer(*b1, label=("balancer",), fs=14) + txt(118, 172, "", 12)))
parts.append(g("fade", t_two, "".join(line(f"M254 156 L{x + 38} 214", MID, 1.5) for x in SXB)))
parts.append(g("up", t_two, balancer(*b2, label=("balancer",), fs=14)))
parts.append(g("fade", t_name, pill(96, 20, 170, 30, "one name, two addresses", P, MUT, MUT, 12)))
# request one goes through balancer one, then balancer one dies and request two uses balancer two
parts.append(flight(t_one + 0.2, [t_one + 1.2, t_one + 2.0], [(58, 38), (118, 112), (SXB[1] + 38, 222)], LW, 6, gone_at=t_dies - 0.2))
parts.append(g("fade", t_dies, rect(b1[0], b1[1], b1[2], b1[3], MID, 10, CORAL, 3) + txt(118, 138, "balancer", 14, MUT, weight=600) + cross(118 + 40, 118, 8)))
parts.append(flight(t_fail13, [t_fail13 + 0.9, t_fail13 + 1.7], [(58, 38), (254, 112), (SXB[2] + 38, 222)], LIME, 6))
parts.append(g("fade", t_fail13 + 2.0, txt(180, 282, "no single point of failure", 15, LIME, weight=600)))
figs["BalancerPair"] = join(*parts)

# ---------- 14 the walk ----------
t_send, t_read, t_out, t_roll, t_pick, t_next = (T(14, "Alice sends a payment request", 0.6), T(14, "reads the path", 3.2), T(14, "Copy three is out", 6.4),
                                                  T(14, "rolls two", 9.4), T(14, "sends Alice to copy four", 14.0), T(14, "next request", 17.5))
PX = [10 + 70 * i for i in range(4)]
CNT = {"pay-1": 3, "pay-2": 5, "pay-3": 0, "pay-4": 2}
name_of = lambda i: f"pay-{i + 1}"
parts = [
    g("up", 0.2, pill(100, 10, 160, 28, f"GET {PATH_A}", P, LW, LW, 13, True)),
    g("fade", t_send, flight(0, [0.01], [(180, 38), (180, 38)], LIME, 0.1)),
    g("fade", t_send, balancer(110, 66, 140, 34, label=("layer 7 balancer",), fs=13)),
    g("fade", 0.4, rect(298, 126, 54, 58, P, 9, MID, 2, True) + txt(325, 150, "picture", 12, MUT) + txt(325, 166, "copies", 12, MUT)),
]
for i, x in enumerate(PX):
    nm = name_of(i)
    healthy = nm in W_HEALTHY
    parts.append(g("fade", 0.4, rect(x, 126, 62, 58, P, 9, MID) + txt(x + 31, 146, nm, 12, MUT, weight=600) + txt(x + 31, 172, str(CNT[nm]), 20, LW, weight=600)))
parts.append(g("fade", t_read, line("M180 100 V112", LIME, 3) + line("M20 112 H270", LIME, 3) + "".join(line(f"M{x + 31} 112 V126", LIME, 3) for x in PX)
               + txt(180, 120, "", 12)))
parts.append(g("fade", t_read + 0.3, txt(180, 211, "1  read the path: payment copies", 13, LIME, weight=600)))
parts.append(g("fade", t_out, rect(PX[2], 126, 62, 58, MID, 9, CORAL, 2) + txt(PX[2] + 31, 146, "pay-3", 12, MUT, weight=600) + cross(PX[2] + 31, 166, 10)))
parts.append(g("fade", t_out + 0.3, txt(180, 231, "2  copy 3 failed its checks: out", 13, CORAL, weight=600)))
a, b = (int(W_PAIR[0][-1]) - 1, int(W_PAIR[1][-1]) - 1)
parts.append(g("fade", t_roll, rect(PX[a], 126, 62, 58, "none", 9, LIME, 3) + rect(PX[b], 126, 62, 58, "none", 9, LIME, 3)))
parts.append(g("fade", t_roll + 0.3, txt(180, 251, "3  roll two: 5 or 2 in progress?", 13, LIME, weight=600)))
parts.append(g("fade", t_pick - 0.4, rect(PX[a], 126, 62, 58, P, 9, MID) + txt(PX[a] + 31, 146, "pay-2", 12, MUT, weight=600) + txt(PX[a] + 31, 172, "5", 20, CORAL, weight=600)))
pk = int(W_PICK[-1]) - 1
parts.append(flight(t_pick, [t_pick + 0.7], [(180, 100), (PX[pk] + 31, 150)], LIME, 7))
parts.append(g("fade", t_pick + 0.9, rect(PX[pk], 126, 62, 58, LIME, 9) + txt(PX[pk] + 31, 146, "pay-4", 12, G, weight=600) + txt(PX[pk] + 31, 172, "3", 20, G, weight=600)))
parts.append(g("fade", t_pick + 0.3, txt(180, 271, "4  take the lighter: pay-4", 13, LIME, weight=600)))
figs["RequestWalk"] = join(*parts)

# ---------- 15 when every check fails ----------
t_say, t_down, t_remove, t_valve, t_amz15, t_envoy15 = (T(15, "Say every copy", 0.4), T(15, "database that is down", 4.0), T(15, "removed them all", 6.8),
                                                         T(15, "safety valve", 10.0), T(15, "Amazon's application balancer", 11.0), T(15, "Envoy stops trusting", 15.0))
FY = [22, 70, 118, 166]
parts = [g("up", 0.2, balancer(18, 62, 58, 100, 12))]
for i, y in enumerate(FY):
    parts.append(g("fade", 0.3, line(f"M76 112 L116 {y + 20}", MID, 2)) + g("pop", 0.3 + 0.1 * i, server(116, y, 88, 40, f"copy {i + 1}")))
    parts.append(g("pop", t_say + 0.2 * i, cross(222, y + 20, 8)))
parts.append(g("up", t_down, rect(274, 56, 76, 112, P, 12, CORAL, 2.5) + txt(312, 106, "database", 13, LW, weight=600) + txt(312, 126, "down", 14, CORAL, weight=600)
               + line("M204 90 H274", CORAL, 1.5, True) + line("M204 138 H274", CORAL, 1.5, True)))
parts.append(g("fade", t_remove, "".join(rect(116, y, 88, 40, MID, 9, MID) + txt(160, y + 25, f"copy {i + 1}", 13, MUT, weight=600) for i, y in enumerate(FY))))
parts.append(during(t_remove + 0.3, t_valve + 0.5, pill(86, 218, 188, 30, "none left: every request fails", P, CORAL, CORAL, 13)))
parts.append(g("fade", t_valve, "".join(line(f"M76 112 L116 {y + 20}", LIME, 3) for y in FY) + "".join(rect(116, y, 88, 40, P, 9, LIME) + txt(160, y + 25, f"copy {i + 1}", 13, LW, weight=600) for i, y in enumerate(FY))))
parts.append(g("fade", t_valve + 0.5, pill(60, 258, 240, 30, "fail open: try all of them", P, LIME, LIME, 14)))
figs["FailOpen"] = join(*parts)

# ---------- 16 room for the copies that remain ----------
t_leaves, t_sixty, t_run80, t_eighty, t_107, t_over = (T(16, "When a copy leaves", 3.0), T(16, "Four copies at sixty", 5.7), T(16, "run at eighty", 9.5), T(16, "But four at eighty", 11.0),
                                                       T(16, "one hundred seven", 13.5), T(16, "Plan for losing one", 17.0))
BH = 64


def bars(x0, n, pct, col, t, y0):
    out = ""
    for i in range(n):
        x = x0 + 40 * i
        fill_h = round(BH * pct / 100)
        out += rect(x, y0, 28, BH, P, 4, MID) + rect(x, y0 + BH - fill_h, 28, fill_h, col, 4)
    return g("up", t, out)


parts = []
for row, (rate, t0, t_lab1, t_lab2) in enumerate([(240, t_leaves, t_sixty, t_run80), (320, t_eighty, t_eighty + 0.5, t_107)]):
    y0 = 44 + 112 * row
    before, after = HEAD[rate]
    bad = after > 100
    parts.append(g("fade", t0, txt(14, y0 - 12, f"{rate} requests a second", 13, MUT, "start", weight=600)))
    parts.append(bars(14, 4, before, LIME, t0, y0))
    parts.append(g("fade", t_lab1, txt(14 + 76, y0 + BH + 18, f"{before}% busy", 13, LW, weight=600)))
    parts.append(g("fade", t0 + 1.0, drawn("M178 {0} H208 m-8 -8 l8 8 l-8 8".format(y0 + 34), 0.0, LW, 3) + txt(193, y0 + 22, "one leaves", 11, MUT)))
    parts.append(bars(228, 3, after, CORAL if bad else LIME, t0 + 1.4, y0))
    parts.append(g("fade", t_lab2, txt(228 + 56, y0 + BH + 18, f"{after}% busy", 13, CORAL if bad else LIME, "middle", weight=600)))
    if bad:
        parts.append(g("fade", t_lab2, line(f"M222 {y0} H350", CORAL, 1.5, True)))
parts.append(cap("plan for losing one", t_over, y=288, color=CORAL))
figs["Headroom"] = join(*parts)


# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body.replace("&#123;", "") and "}" not in body.replace("&#125;", ""), name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print("wrote", len(figs), "figures")
