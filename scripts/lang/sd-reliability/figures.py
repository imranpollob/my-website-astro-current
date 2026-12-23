"""Generate the sd-reliability short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-reliability/figures.py src/components/shorts/figures/sd-reliability
Every number comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py checks against real runs.
Animation timings come from the narration's word timings in public/shorts/sd-reliability/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-reliability"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
WHITE = "#fff"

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
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


BUDGET, CHAIN, ZONES, POOL, RETRY, BREAK, WALK = (read(f) for f in (
    "budget", "chain", "zones", "pool", "retries", "breaker", "walk"))
NINES = find(BUDGET, r"slo ([\d.]+) budget minutes ([\d.]+)")
MINS = {s: float(m) for s, m in NINES}
INCIDENTS = [(int(a), float(b), n) for a, b, n in find(BUDGET, r"incident (\d+) left ([\d.]+) name (.+)")]
GOOD, TOTAL = map(int, find(BUDGET, r"sli good (\d+) total (\d+)")[0])
CH = {int(n): (p, float(d)) for n, p, d in find(CHAIN, r"chain (\d+) percent ([\d.]+) down ([\d.]+)")}
PAIR = find(CHAIN, r"pair independent ([\d.]+)")[0][0]
SHARED = find(CHAIN, r"pair shared ([\d.]+)")[0][0]
NZ, ZB, ZA = map(int, find(ZONES, r"zones (\d+) before (\d+) after (\d+)")[0])
STUCK = float(find(POOL, r"no limit: all (\d+) stuck after ([\d.]+) s, .*")[0][1])
WORKERS = int(find(POOL, r"no limit: all (\d+) stuck after .*")[0][0])
HELD = int(find(POOL, r"limit 1 s: price holds at most (\d+), .*")[0][0])
LAYERS = [int(x) for x in find(RETRY, r"layers (.+)")[0][0].split()]
NREQ, PLAIN, CAPPED = map(int, find(RETRY, r"dead service: (\d+) requests, no budget (\d+) calls, budget (\d+) calls")[0])
FIXED_WORST, JIT_WORST = map(int, find(RETRY, r"jitter: worst 0.1 s fixed (\d+) jittered (\d+)")[0])
HIST = [int(x) for x in find(RETRY, r"hist (.+)")[0][0].split()]
BR_DOWN, BR_PLAIN, BR_SENT = map(int, find(BREAK, r"down (\d+) s: without breaker (\d+) calls, with breaker (\d+)")[0])
BR_AT = [int(x) for x in find(BREAK, r"sent at (.+)")[0][0].split()]
EARLIER = int(find(WALK, r"earlier failures (\d+)")[0][0])
W_LIMIT, W_FAILS = map(int, find(WALK, r"alice waits (\d+) s, failures (\d+), breaker open")[0])
W_WAIT = int(find(WALK, r"trial after (\d+) s succeeds, breaker closed")[0][0])

assert WORKERS == 30 and HELD == 10 and STUCK == 3 and LAYERS == [4, 16, 64] and BR_SENT == 7 == len(BR_AT)
assert W_FAILS == _facts.FOWLER_THRESHOLD == EARLIER + 1


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old is there from the start, leaves at t; new arrives just after."""
    return g("out", t, old) + g("fade", t + 0.3, new)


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


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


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


def box(x, y, w, h, name, sub=None, stroke=LIME, ink=LW, fill=P, fs=14):
    out = rect(x, y, w, h, fill, 10, stroke)
    if sub:
        out += txt(x + w / 2, y + h / 2 - 3, name, fs, ink, weight=600) + txt(x + w / 2, y + h / 2 + 15, sub, 12, ink)
    else:
        out += txt(x + w / 2, y + h / 2 + 5, name, fs, ink, weight=600)
    return out


def deadbox(x, y, w, h, name, sub=None):
    return box(x, y, w, h, name, sub, CORAL, INK, CORAL)


def clock(x, y, r=11, color=LW):
    return circle(x, y, r, P, color) + line(f"M{x:g} {y - r + 4:g} V{y:g} H{x + r - 4:g}", color, 2)


figs = {}

# ---------- 1 cover: the app and its three dependencies, one of them down ----------
figs["Cover"] = join(
    g("up", 0.2, box(14, 112, 96, 76, "app", "still up", LIME, G, LIME, 17)),
    g("fade", 0.6, line("M110 130 C160 130 170 62 232 62", CORAL, 3, True) + line("M110 150 H232", LIME, 3)
      + line("M110 170 C160 170 170 238 232 238", LIME, 3)),
    g("up", 0.9, deadbox(232, 36, 114, 52, "prices", "down")),
    g("up", 1.1, box(232, 124, 114, 52, "balance", "live")),
    g("up", 1.3, box(232, 212, 114, 52, "history", "live")),
    g("pop", 1.6, circle(172, 84, 15, G, CORAL, 3) + cross(172, 84, 6)),
)

# ---------- 2 the puzzle: the price service goes quiet, then the whole screen ----------
t_shows, t_noon, t_never, t_soon, t_why = (T(2, "shows prices", 0.6), T(2, "At noon", 3.6), T(2, "never replies", 6.6),
                                            T(2, "Soon Alice", 8.2), T(2, "Why would", 11.0))


def row(y, name, value, t_ok, t_spin):
    spin = circle(150, y + 17, 4, CORAL) + circle(164, y + 17, 4, CORAL) + circle(178, y + 17, 4, CORAL)
    body = rect(30, y, 164, 36, LW, 8) + txt(40, y + 23, name, 14, G, "start", weight=600)
    val = g("fade", t_ok, txt(184, y + 23, value, 14, G, "end"))
    if t_spin is None:
        return body + val
    return body + g("out", t_spin, val) + g("fade", t_spin + 0.3, spin)


figs["FrozenApp"] = join(
    g("up", 0.1, rect(18, 20, 188, 232, WHITE, 22) + txt(112, 48, "Alice's wallet", 14, G, weight=600)),
    row(66, "price", "42", t_shows, t_noon + 0.2),
    row(116, "balance", "10", t_shows + 0.3, t_soon + 0.2),
    row(166, "history", "3 items", t_shows + 0.6, t_soon + 0.9),
    g("fade", 0.3, line("M206 84 H244", LW, 2.5) + line("M206 134 H244", LW, 2.5) + line("M206 184 H244", LW, 2.5)),
    g("up", 0.3, box(244, 64, 102, 40, "prices") + box(244, 114, 102, 40, "balance") + box(244, 164, 102, 40, "history")),
    g("fade", t_noon, deadbox(244, 64, 102, 40, "prices")),
    g("fade", t_never, txt(295, 52, "no reply", 13, CORAL, weight=600)),
    g("pop", t_why, circle(225, 232, 22, P, CORAL, 3) + txt(225, 241, "?", 26, CORAL, weight=600)),
    cap("why does the balance freeze too?", t_why + 0.3, y=282, color=CORAL),
)

# ---------- 4 SLI and SLO ----------
t_pick, t_sli, t_target, t_slo = (T(4, "Pick a measure", 0.4), T(4, "service level indicator", 4.0),
                                   T(4, "pick a target", 6.0), T(4, "service level objective", 12.0))
dots = []
for i in range(40):
    x, y = 46 + (i % 20) * 14.1, 30 + (i // 20) * 18
    bad = i == 27
    dots.append(g("pop", t_pick + i * 0.035, circle(x, y, 5.5, CORAL if bad else LIME)))
figs["MeasureTarget"] = join(
    txt(180, 14, "each request: good or bad?", 12, MUT),
    "".join(dots),
    g("up", t_sli - 0.4, rect(30, 72, 300, 66, P, 12, LW) + txt(48, 98, "SLI: what you measure", 13, MUT, "start")
      + txt(48, 124, "good and fast / all", 16, LW, "start", weight=600)),
    g("pop", t_sli + 0.5, txt(312, 124, f"{100 * GOOD / TOTAL:g}%", 20, LIME, "end", weight=600)),
    g("fade", t_sli + 0.7, txt(312, 98, f"{GOOD} of {TOTAL:,}", 13, MUT, "end")),
    g("up", t_target, rect(30, 156, 300, 92, P, 12, LIME) + txt(48, 182, "SLO: the target", 13, MUT, "start")
      + rect(48, 204, 264, 14, MID, 7)),
    g("grow", t_target + 0.6, rect(48, 204, 251, 14, LIME, 7)),
    g("pop", t_target + 1.6, line("M290 196 V228", WHITE, 3) + txt(290, 241, "99.9%", 13, WHITE, weight=600)),
    g("fade", t_target + 2.4, txt(48, 241, "over 30 days", 13, MUT, "start")),
    cap("SLI: the measure. SLO: the target.", t_slo + 0.6, fs=14),
)

# ---------- 5 the error budget drains ----------
t_take, t_three, t_launch, t_switch, t_setting, t_spent = (
    T(5, "Take the target", 0.4), T(5, "forty three", 5.0), T(5, "bad launch", 9.0), T(5, "database switch", 11.0),
    T(5, "bad setting", 12.6), T(5, "budget is spent", 14.0))
BUDGET_MIN = MINS["99.9"]
BX, BW = 30, 300
xs, segs = BX, []
widths = [BW * m / BUDGET_MIN for m, _, _ in INCIDENTS]
times = [t_launch, t_switch, t_setting]
for (mins, left, name), w, t in zip(INCIDENTS, widths, times):
    segs.append(g("grow", t, rect(xs, 106, w, 40, CORAL, 0) + txt(xs + w / 2, 131, f"{mins}", 14, INK, weight=600)))
    segs.append(g("up", t + 0.2, txt(xs + w / 2, 182 if name == "database switch" else 166, name, 12, MUT)))
    xs += w
left_texts = [f"{BUDGET_MIN:g}"] + [f"{l:g}" for _, l, _ in INCIDENTS]
marks = [t_three] + [t + 0.3 for t in times]
counter = []
for i, (s, t) in enumerate(zip(left_texts, marks)):
    body = txt(180, 218, f"{s} minutes left", 22, LIME if i < 3 else CORAL, weight=600)
    nxt = marks[i + 1] if i + 1 < len(marks) else None
    counter.append(during(t, nxt - 0.05, body) if nxt else g("fade", t, body))
figs["ErrorBudget"] = join(
    g("fade", t_take, txt(180, 34, "100%  −  99.9%  =  0.1%", 18, LW, weight=600)),
    g("fade", t_three, txt(180, 62, f"0.1% of 30 days = {BUDGET_MIN:g} minutes", 14, MUT)),
    g("fade", t_three, txt(30, 96, "error budget", 13, MUT, "start")),
    g("up", t_three - 0.3, rect(BX, 106, BW, 40, LIME, 8)),
    "".join(segs),
    "".join(counter),
    g("pop", t_spent + 0.8, pill(92, 244, 176, 34, "new launches wait", CORAL, CORAL, INK, 15)),
)

# ---------- 6 each nine is ten times tighter ----------
t_two, t_three6, t_four, t_cost = (T(6, "At two nines", 0.4), T(6, "At three nines", 4.0),
                                    T(6, "At four nines", 6.4), T(6, "Each extra nine", 9.0))
SCALE = 236 / MINS["99"]


def nine_row(y, slo, label, t):
    w = max(MINS[slo] * SCALE, 3)
    out = g("fade", t, txt(78, y + 21, f"{slo}%", 16, LW, "end", weight=600))
    out += g("grow", t, rect(90, y, w, 30, LIME, 4))
    if w > 100:
        out += g("fade", t + 0.6, txt(90 + w / 2, y + 21, label, 14, G, weight=600))
    else:
        out += g("fade", t + 0.4, txt(90 + w + 10, y + 21, label, 14, LIME, "start", weight=600))
    return out


figs["NinesLadder"] = join(
    txt(180, 30, "full outage allowed in 30 days", 13, MUT),
    nine_row(48, "99", f"{MINS['99'] / 60:g} hours", t_two),
    nine_row(100, "99.9", f"{MINS['99.9']:g} minutes", t_three6),
    nine_row(152, "99.99", f"{MINS['99.99']:g} minutes", t_four),
    g("up", t_cost, rect(30, 206, 140, 56, P, 10, CORAL) + txt(100, 230, "cost to build", 13, MUT)
      + txt(100, 252, "goes up", 15, CORAL, weight=600)),
    g("up", t_cost + 1.4, rect(190, 206, 140, 56, P, 10, MID) + txt(260, 230, "users notice", 13, MUT)
      + txt(260, 252, "less and less", 15, LW, weight=600)),
)

# ---------- 7 a chain of dependencies ----------
t_lights, t_dead, t_five, t_each, t_manages, t_times = (
    T(7, "party lights", 0.5), T(7, "one dead bulb", 2.8), T(7, "needs five", 5.4), T(7, "each is up", 9.4),
    T(7, "chain manages", 13.0), T(7, "five times", 15.6))
bulbs = [50 + i * 52 for i in range(6)]
wire = line("M30 40 H330", MUT, 2)
lit = "".join(circle(x, 52, 10, LIME) for x in bulbs)
dark = "".join(circle(x, 52, 10, MID, MUT) for x in bulbs if x != bulbs[3]) + circle(bulbs[3], 52, 10, CORAL) + cross(bulbs[3], 52, 5, INK, 2.5)
chain_boxes = []
for i in range(5):
    x = 14 + i * 69
    n = i + 1
    t = t_five + i * 0.45
    chain_boxes.append(g("pop", t, box(x, 122, 56, 46, f"S{n}") ))
    if i:
        chain_boxes.append(g("fade", t, line(f"M{x - 12} 145 H{x - 2}", LW, 2.5)))
    chain_boxes.append(g("fade", t_each, txt(x + 28, 188, "99.9%", 12, MUT)))
pct = []
for n in range(1, 6):
    t = t_manages + (n - 1) * 0.3
    body = txt(180, 232, f"all {n} work: {float(CH[n][0]):.1f}%", 22, LIME if n == 1 else CORAL, weight=600)
    pct.append(during(t, t + 0.3, body) if n < 5 else g("fade", t, body))
figs["Chain"] = join(
    g("fade", t_lights, wire),
    g("out", t_dead, g("fade", t_lights + 0.2, lit)),
    g("fade", t_dead + 0.3, dark),
    txt(180, 108, "one request needs every one", 13, MUT),
    "".join(chain_boxes),
    "".join(pct),
    g("up", t_times, txt(180, 272, f"down {CH[5][1]:.0f} min, not {CH[1][1]:.0f}", 15, LW, weight=600)),
)

# ---------- 8 three zones ----------
t_zones, t_part3, t_room, t_three8, t_lose, t_full, t_static = (
    T(8, "separate zones", 1.0), T(8, "balancer moves", 5.0), T(8, "need room now", 8.0), T(8, "With three zones", 11.0),
    T(8, "Lose one", 14.4), T(8, "carry it all", 16.4), T(8, "static stability", 18.6))
ZX = [16, 130, 244]
BOT, FULL = 244, 132          # bar bottom and the height of 100%
zparts = [g("up", 0.2, box(100, 8, 160, 34, "load balancer"))]
for i, x in enumerate(ZX):
    cx = x + 50
    dead = i == 2
    zparts.append(g("up", t_zones + i * 0.25, rect(x, 82, 100, 192, P, 10, MID) + txt(cx, 266, f"zone {i + 1}", 13, MUT)
                  + rect(x + 26, BOT - FULL, 48, FULL, MID, 4)))
    feed = line(f"M180 44 L{cx} 80", LW, 2.5)
    zparts.append(g("out", t_lose + 0.2, g("fade", t_part3, feed)) if dead else g("fade", t_part3, feed))
    h = FULL * ZB / 100
    bar = rect(x + 26, BOT - h, 48, h, LIME, 4)
    num = txt(cx, BOT - 8, f"{ZB}%", 14, G, weight=600)
    zparts.append(g("out", t_lose + 0.2, g("fade", t_three8 + 1.0, bar + num)) if dead else g("fade", t_three8 + 1.0, bar + num))
    if not dead:
        extra = FULL * (ZA - ZB) / 100
        zparts.append(g("up", t_full, rect(x + 26, BOT - FULL, 48, extra, LIME, 4) + txt(cx, BOT - FULL + 27, f"{ZA}%", 16, G, weight=600)))
zparts.append(g("fade", t_lose + 0.5, rect(244, 82, 100, 192, CORAL, 10) + txt(294, 172, "zone lost", 15, INK, weight=600)
              + cross(294, 196, 10, INK)))
figs_spare = [g("out", t_full, g("fade", t_room, txt(x + 50, BOT - FULL + 27, "spare", 13, LW, weight=600))) for x in ZX[:2]]
zparts += figs_spare
figs["ThreeZones"] = join(*zparts, cap("nothing new has to start", t_static, y=294, fs=14))

# ---------- 9 time limit: worker grids ----------
t_give, t_model, t_nolimit, t_stuck, t_one, t_only, t_bal = (
    T(9, "Give every call", 0.4), T(9, "thirty workers", 4.0), T(9, "With no limit", 8.0), T(9, "all of them", 9.0),
    T(9, "one second limit", 12.0), T(9, "only ten", 13.6), T(9, "balance requests", 15.4))


def grid(x0, y0, n_cols=5, total=WORKERS):
    return [(x0 + (i % n_cols) * 27, y0 + (i // n_cols) * 24) for i in range(total)]


left_g, right_g = grid(36, 122), grid(216, 122)
parts9 = [g("up", t_give, box(16, 14, 92, 40, "app") + box(252, 14, 92, 40, "prices") + line("M108 34 H250", LW, 2.5)),
          g("fade", t_give + 0.8, clock(180, 34, 13)),
          g("fade", t_model, txt(91, 90, "no time limit", 14, CORAL, weight=600) + txt(271, 90, "limit: 1 second", 14, LIME, weight=600)
            + line("M180 76 V254", MID, 2, True) + txt(180, 68, f"{WORKERS} workers each side", 12, MUT))]
for x, y in left_g + right_g:
    parts9.append(g("fade", t_model + 0.2, circle(x, y, 9, LIME)))
span = max(1.6, t_one - t_nolimit - 1.0)
for i, (x, y) in enumerate(left_g):
    parts9.append(g("fade", t_nolimit + span * (i / WORKERS), circle(x, y, 9, CORAL)))
for i, (x, y) in enumerate(right_g[:HELD]):
    parts9.append(g("fade", t_one + 0.3 + i * 0.12, circle(x, y, 9, CORAL)))
parts9.append(g("pop", t_nolimit + span + 0.3, txt(91, 272, f"all stuck after {STUCK:g} s", 14, CORAL, weight=600)))
parts9.append(g("pop", t_only + 0.3, txt(271, 272, f"only {HELD} wait at once", 14, LIME, weight=600)))
parts9.append(g("fade", t_bal, txt(271, 292, "balance still served", 13, LW)))
figs["TimeLimit"] = join(*parts9)

# ---------- 10 retry tree ----------
t_rescue, t_over, t_three10, t_one10, t_tries, t_struggle = (
    T(10, "A retry can", 0.4), T(10, "an overloaded", 4.4), T(10, "three layers", 7.0), T(10, "One tap", 11.0),
    T(10, "sixty four", 12.4), T(10, "struggling database", 14.6))
parts10 = []
# the blip: one try fails, the next works
parts10.append(during(t_rescue, t_three10 - 0.1,
                      txt(180, 112, "a passing blip", 14, MUT)
                      + pill(70, 128, 96, 34, "try 1", P, CORAL, CORAL) + cross(178, 145, 6)
                      + g("fade", t_rescue + 1.0, pill(194, 128, 96, 34, "try 2", P, LIME, LIME) + tick(304, 145))
                      + g("fade", t_over, txt(180, 200, "overloaded? each retry adds load", 14, CORAL, weight=600))))
rootx = 180
parts10.append(g("pop", t_three10, pill(140, 8, 80, 28, "1 tap", LIME, LIME, G)))
L1 = [66 + i * 76 for i in range(LAYERS[0])]
for i, x in enumerate(L1):
    parts10.append(g("fade", t_three10 + 0.5 + i * 0.12, line(f"M{rootx} 36 L{x} 68", LW, 2) + circle(x, 76, 8, LW)))
L2 = [66 + i * 76 + (j - 1.5) * 17 for i in range(LAYERS[0]) for j in range(4)]
for k, x in enumerate(L2):
    parts10.append(g("fade", t_three10 + 1.4 + k * 0.05, line(f"M{L1[k // 4]} 84 L{x} 120", MUT, 1.5) + circle(x, 126, 6, LW)))
for k, x in enumerate(L2):
    for j in range(4):
        parts10.append(g("fade", t_tries + k * 0.04, circle(x + (j % 2) * 8 - 4, 158 + (j // 2) * 9, 3.2, CORAL)))
    parts10.append(g("fade", t_tries + k * 0.04, line(f"M{x} 132 V152", CORAL, 1.2)))
parts10.append(g("fade", t_three10 + 0.8, txt(12, 80, f"{LAYERS[0]}", 15, LW, "start", weight=600)))
parts10.append(g("fade", t_three10 + 2.0, txt(12, 130, f"{LAYERS[1]}", 15, LW, "start", weight=600)))
parts10.append(g("fade", t_tries + 0.3, txt(12, 172, f"{LAYERS[2]}", 15, CORAL, "start", weight=600)))
parts10.append(g("up", t_tries - 0.6, box(90, 196, 180, 44, "database", None, LW)))
parts10.append(g("fade", t_struggle, deadbox(90, 196, 180, 44, "database")))
parts10.append(cap(f"{LAYERS[2]} tries from 1 tap", t_tries + 1.4, y=272, color=CORAL, fs=17))
figs["RetryTree"] = join(*parts10)

# ---------- 11 backoff, jitter and a retry budget ----------
t_longer, t_jitter, t_budget, t_model11, t_three11, t_holds, t_safe = (
    T(11, "wait longer", 0.4), T(11, "random delay", 2.6), T(11, "Allow about", 7.0), T(11, "toy model", 10.4),
    T(11, "three times", 12.0), T(11, "to one point", 15.4), T(11, "only retry", 17.4))
parts11 = [txt(20, 22, "when 100 clients come back", 13, MUT, "start"), line("M20 98 H340", MID, 2)]
# fixed delay: one tall spike
parts11.append(during(t_longer, t_jitter + 0.2, rect(164, 34, 32, 64, CORAL, 3) + txt(180, 116, f"all {FIXED_WORST} at once", 13, CORAL, weight=600)))
hmax = max(HIST)
for i, n in enumerate(HIST):
    h = 52 * n / hmax
    parts11.append(g("up", t_jitter + 0.5 + i * 0.07, rect(30 + i * 31, 98 - h, 26, h, LIME, 3)))
parts11.append(g("fade", t_jitter + 1.4, txt(180, 116, f"random delays: spread out, at most {JIT_WORST} together", 13, LIME)))
parts11.append(g("up", t_budget, rect(20, 130, 320, 36, P, 10, LIME) + txt(180, 153, "budget: about 1 retry per 10 requests", 14, LW, weight=600)))
BL = 190
parts11.append(g("fade", t_model11, txt(20, 190, "calls sent to a dead service", 13, MUT, "start")))
parts11.append(g("fade", t_three11, txt(20, 216, "3 tries each", 13, LW, "start")))
parts11.append(g("grow", t_three11 + 0.3, rect(128, 201, BL, 22, CORAL, 4)))
parts11.append(g("fade", t_three11 + 1.0, txt(128 + BL - 10, 217, f"{PLAIN / NREQ:g}×", 14, INK, "end", weight=600)))
parts11.append(g("fade", t_holds, txt(20, 248, "with budget", 13, LW, "start")))
parts11.append(g("grow", t_holds + 0.2, rect(128, 233, BL * CAPPED / PLAIN, 22, LIME, 4)))
parts11.append(g("fade", t_holds + 0.8, txt(128 + BL * CAPPED / PLAIN + 10, 249, f"{CAPPED / NREQ:g}×", 14, LIME, "start", weight=600)))
parts11.append(cap("retry only what is safe to repeat", t_safe, y=284, fs=14))
figs["RetryBudget"] = join(*parts11)

# ---------- 12 circuit breaker ----------
t_fuse, t_counts, t_five12, t_opens, t_once, t_trial, t_closes, t_run, t_warn = (
    T(12, "fuse box", 1.4), T(12, "After five", 3.6), T(12, "in a row", 5.4), T(12, "it opens", 6.6),
    T(12, "at once", 8.0), T(12, "Later", 10.4), T(12, "closes if", 13.0), T(12, "with one call", 15.0),
    T(12, "hard to test", 21.0))
parts12 = [g("up", 0.2, box(12, 30, 88, 44, "app") + box(260, 30, 88, 44, "prices")),
           g("fade", 0.3, line("M100 52 H138", LW, 3) + line("M222 52 H260", LW, 3) + circle(138, 52, 5, LW) + circle(222, 52, 5, LW))]
closed_sw = line("M138 52 H222", LIME, 4)
open_sw = line("M138 52 L208 16", CORAL, 4)
parts12.append(g("out", t_opens, g("fade", t_fuse, closed_sw)))
parts12.append(during(t_opens + 0.2, t_closes, open_sw))
parts12.append(g("fade", t_closes + 0.2, closed_sw))
parts12.append(g("fade", t_counts, txt(180, 96, "failures in a row", 12, MUT)))
for i in range(W_FAILS):
    t = t_counts + 0.3 + i * max(0.25, (t_five12 - t_counts - 0.3) / W_FAILS)
    parts12.append(g("out", t_closes, g("pop", t, circle(132 + i * 24, 110, 8, CORAL))))
state = [(t_fuse, t_opens, "closed: calls pass", LIME), (t_opens + 0.1, t_trial, "open: fail at once", CORAL),
         (t_trial + 0.1, t_closes, "half open: one trial", LW)]
for a, b, s, c in state:
    parts12.append(during(a, b, pill(80, 130, 200, 32, s, P, c, c, 14)))
parts12.append(g("fade", t_closes + 0.1, pill(80, 130, 200, 32, "closed: calls pass", P, LIME, LIME, 14)))
parts12.append(during(t_once, t_trial, line("M132 68 H106 m7 -5 l-7 5 l7 5", CORAL, 2.5)))
parts12.append(during(t_trial + 0.3, t_closes + 0.3, move(t_trial + 0.5, -150, 0, circle(246, 52, 7, LW))))
# timeline of one call a second to a service that is down
TL, TW = 24, 312
step = TW / BR_DOWN
parts12.append(g("fade", t_run, txt(TL, 188, f"without: {BR_PLAIN} calls reach it", 13, CORAL, "start")
                 + "".join(rect(TL + i * step + 2, 196, step - 4, 18, CORAL, 2) for i in range(BR_PLAIN))))
t_seven = T(12, "only seven", 17.0)
parts12.append(g("fade", t_seven, txt(TL, 236, f"with breaker: {BR_SENT}", 13, LIME, "start")
                 + "".join(rect(TL + i * step + 2, 244, step - 4, 18, MID, 2) for i in range(BR_DOWN))))
for k, at in enumerate(BR_AT):
    parts12.append(g("pop", t_seven + 0.2 + k * 0.2, rect(TL + at * step + 2, 244, step - 4, 18, LIME, 2)))
parts12.append(g("fade", t_run + 0.5, txt(TL, 280, "0 s", 12, MUT, "start") + txt(TL + TW, 280, f"{BR_DOWN} s", 12, MUT, "end")))
parts12.append(g("fade", t_warn, txt(180, 294, "a second mode, hard to test", 13, CORAL, weight=600)))
figs["Breaker"] = join(*parts12)

# ---------- 13 bulkheads ----------
t_ship, t_hole, t_do, t_give13, t_hang, t_only13, t_cost13 = (
    T(13, "A ship", 0.4), T(13, "one hole", 2.6), T(13, "Give price", 5.0), T(13, "ten workers", 7.0),
    T(13, "hanging price", 9.4), T(13, "only price", 13.0), T(13, "The cost", 15.6))
PX = [16, 132, 248]
hull = "M24 30 H336 L308 86 H52 Z"
parts13 = [g("fade", t_ship, f'<path d="{hull}" fill="{P}" stroke="{LW}" stroke-width="2.5"/>' + line("M128 30 V86 M232 30 V86", LW, 2.5)),
           g("up", t_hole, '<path d="M39 58 H126 V84 H52 Z" fill="' + CORAL + '"/>' + txt(84, 76, "flooded", 12, INK, weight=600)),
           g("fade", t_hole + 0.8, txt(180, 62, "dry", 13, LIME, weight=600) + txt(276, 62, "dry", 13, LIME, weight=600))]
names = ["price", "balance", "history"]
for i, (x, name) in enumerate(zip(PX, names)):
    parts13.append(g("up", t_do + i * 0.25, rect(x, 108, 96, 126, P, 10, MID) + txt(x + 48, 130, name, 14, LW, weight=600)))
    for k in range(HELD):
        cx, cy = x + 30 + (k % 2) * 36, 148 + (k // 2) * 19
        parts13.append(g("pop", t_give13 + k * 0.05, circle(cx, cy, 7.5, LIME)))
        if i == 0:
            parts13.append(g("fade", t_hang + 0.2 + k * 0.14, circle(cx, cy, 7.5, CORAL)))
parts13.append(g("pop", t_only13, txt(64, 256, "fails", 14, CORAL, weight=600)))
parts13.append(g("pop", t_only13 + 0.7, txt(180, 256, "works", 14, LIME, weight=600) + tick(180, 270)
                 + txt(296, 256, "works", 14, LIME, weight=600) + tick(296, 270)))
parts13.append(g("fade", t_cost13, txt(180, 294, "cost: idle workers cannot help", 13, MUT)))
figs["Bulkheads"] = join(*parts13)

# ---------- 14 degraded page ----------
t_fail, t_show, t_bal14, t_name, t_never, t_run14, t_break = (
    T(14, "prices fail", 0.4), T(14, "last saved price", 2.4), T(14, "balance still", 5.0), T(14, "graceful", 6.6),
    T(14, "never approve", 8.4), T(14, "run this fallback", 12.0), T(14, "never runs", 14.0))
parts14 = [g("up", 0.1, rect(16, 16, 188, 206, WHITE, 22) + txt(110, 44, "Alice's wallet", 14, G, weight=600)
             + rect(28, 58, 164, 58, LW, 8) + rect(28, 128, 164, 40, LW, 8) + txt(38, 80, "price", 14, G, "start", weight=600)
             + txt(38, 153, "balance", 14, G, "start", weight=600)),
           g("out", t_fail + 0.4, txt(182, 80, "42", 15, G, "end", weight=600) + txt(38, 104, "live", 12, G, "start")),
           g("fade", t_show + 0.4, txt(182, 80, "42", 15, G, "end", weight=600)),
           g("pop", t_show + 0.9, rect(34, 90, 152, 20, CORAL, 6) + txt(110, 104, "delayed, saved earlier", 12, INK, weight=600)),
           g("fade", 0.6, txt(182, 153, "10", 15, G, "end", weight=600)),
           g("pop", t_bal14, txt(110, 194, "balance is live ✓", 13, G, weight=600))]
parts14.append(g("up", 0.3, box(230, 30, 118, 42, "prices") + box(230, 87, 118, 42, "saved price") + box(230, 144, 118, 42, "ledger")))
parts14.append(g("fade", t_fail, deadbox(230, 30, 118, 42, "prices")))
parts14.append(g("fade", t_show, line("M230 108 H212 V86 H194 m8 -5 l-8 5 l8 5", LIME, 2.5)))
parts14.append(g("fade", t_bal14, line("M230 165 H212 V148 H194 m8 -5 l-8 5 l8 5", LIME, 2.5)))
parts14.append(g("fade", t_name, txt(289, 208, "graceful", 14, LIME, weight=600) + txt(289, 226, "degradation", 14, LIME, weight=600)))
parts14.append(g("up", t_never, rect(16, 232, 328, 30, P, 8, CORAL) + txt(180, 252, "never approve a withdrawal from a saved copy", 13, CORAL, weight=600)))
parts14.append(cap("test the fallback before you need it", t_run14, y=286, fs=14))
figs["DelayedPage"] = join(*parts14)

# ---------- 15 the walk ----------
t_hung, t_four15, t_opens15, t_call, t_gives, t_fifth, t_brk, t_page, t_live, t_back, t_succ, t_close = (
    T(15, "just hung", 0.8), T(15, "four calls", 2.4), T(15, "Alice opens", 4.8), T(15, "Her price call", 6.2),
    T(15, "gives up", 8.0), T(15, "fifth failure", 9.2), T(15, "opens the breaker", 10.6), T(15, "saved price", 12.6),
    T(15, "live balance", 14.6), T(15, "Ten seconds", 16.4), T(15, "call succeeds", 19.0), T(15, "breaker closes", 20.4))
AX, AY = 96, 118
parts15 = [g("up", 0.2, box(8, AY, 62, 50, "Alice", None, LW) + box(AX, AY - 4, 74, 58, "app")),
           g("up", 0.4, box(256, 20, 92, 46, "prices") + box(256, 118, 92, 50, "saved price") + box(256, 214, 92, 46, "ledger")),
           g("fade", 0.6, line("M170 122 L196 100", LW, 2.5) + line("M226 78 L256 50", LW, 2.5)
             + line(f"M170 143 H256", MID, 2.5, True) + line("M150 172 L256 232", MID, 2.5, True))]
closed15 = line("M196 100 L226 78", LIME, 4)
open15 = line("M196 100 L196 66", CORAL, 4)
parts15.append(g("out", t_brk, closed15))
parts15.append(during(t_brk + 0.2, t_succ, open15))
parts15.append(g("fade", t_succ + 0.4, closed15))
parts15.append(g("out", t_back, g("fade", t_hung, deadbox(256, 20, 92, 46, "prices", "hung"))))
parts15.append(g("fade", t_back + 0.3, box(256, 20, 92, 46, "prices", "back")))
# the failure count, five dots under the app
parts15.append(g("fade", t_four15, txt(100, 40, "failures", 12, MUT)))
for i in range(W_FAILS):
    t = t_four15 + i * 0.25 if i < EARLIER else t_fifth
    parts15.append(g("out", t_succ + 0.4, g("pop", t, circle(56 + i * 22, 56, 8, CORAL))))
    parts15.append(g("fade", t_four15, circle(56 + i * 22, 56, 8, "none", MUT, 1.5)))
# Alice's request travels to the app, then to prices and waits
parts15.append(during(t_opens15, t_call + 0.2, move(t_opens15 + 0.2, -58, 0, circle(AX - 8, AY + 25, 8, LIME))))
parts15.append(during(t_call, t_gives, move(t_call + 0.1, -76, 64, circle(236, 71, 8, LW))))
parts15.append(during(t_call + 0.5, t_gives, clock(282, 88, 11) + txt(322, 93, f"{W_LIMIT} s", 13, LW)))
parts15.append(during(t_gives, t_page, cross(236, 71, 8)))
parts15.append(during(t_brk, t_back, txt(150, 82, "open", 14, CORAL, weight=600)))
# the page: saved price and live balance travel back
parts15.append(g("fade", t_page, line("M170 143 H256", LIME, 3)))
parts15.append(g("fade", t_page + 0.2, pill(8, 186, 112, 28, "42, delayed", P, CORAL, CORAL)))
parts15.append(g("fade", t_live, line("M150 172 L256 232", LIME, 3)))
parts15.append(g("fade", t_live + 0.2, pill(8, 222, 112, 28, "balance 10", P, LIME, LIME)))
parts15.append(g("fade", t_page + 0.2, line("M39 168 V186", LW, 2)))
# the trial call
parts15.append(g("fade", t_back + 0.4, txt(150, 82, "half open", 13, LW, weight=600)) if False else
               during(t_back + 0.4, t_succ + 0.3, txt(150, 82, "one trial", 13, LW, weight=600)))
parts15.append(during(t_back + 0.6, t_close + 0.6, move(t_back + 0.8, -76, 64, circle(236, 71, 8, LIME))))
parts15.append(g("fade", t_close, txt(150, 82, "closed", 14, LIME, weight=600)))
parts15.append(cap("the app stayed up the whole time", t_close + 0.6, y=288, fs=14))
figs["OutageWalk"] = join(*parts15)

# ---------- 16 shared fate ----------
t_paper, t_six, t_share, t_db, t_alarm, t_cut, t_sum, t_below = (
    T(16, "On paper", 0.4), T(16, "six nines", 3.2), T(16, "often share", 5.4), T(16, "a database", 6.6),
    T(16, "Two alarm clocks", 9.6), T(16, "power cut", 12.0), T(16, "toy sum", 13.4), T(16, "pair below", 16.4))
parts16 = [g("up", t_paper, box(40, 40, 110, 46, "copy A", "99.9%") + box(210, 40, 110, 46, "copy B", "99.9%"))]
parts16.append(g("out", t_below, g("fade", t_six, txt(180, 24, f"on paper: {PAIR}%", 18, LIME, weight=600))))
parts16.append(g("fade", t_db, line("M95 86 L150 138", LW, 2.5) + line("M265 86 L210 138", LW, 2.5)))
parts16.append(g("up", t_db, box(110, 138, 140, 46, "one database", "99.9%", LW)))
# the alarm clocks in one socket
alarm = (rect(132, 236, 96, 30, LW, 8) + circle(162, 251, 5, G) + circle(198, 251, 5, G)
         + clock(70, 214, 18) + clock(290, 214, 18) + line("M70 232 Q70 251 132 251", MUT, 2.5) + line("M290 232 Q290 251 228 251", MUT, 2.5))
parts16.append(during(t_alarm, t_sum, alarm + txt(180, 286, "two alarm clocks, one socket", 13, MUT)))
parts16.append(during(t_cut, t_sum, rect(132, 236, 96, 30, CORAL, 8) + txt(180, 256, "power cut", 13, INK, weight=600)
                      + cross(70, 214, 12) + cross(290, 214, 12)))
parts16.append(g("fade", t_sum + 0.5, deadbox(110, 138, 140, 46, "one database", "fails")))
parts16.append(g("fade", t_sum + 1.0, deadbox(40, 40, 110, 46, "copy A", "down") + deadbox(210, 40, 110, 46, "copy B", "down")
                 + line("M95 86 L150 138", CORAL, 3) + line("M265 86 L210 138", CORAL, 3)))
parts16.append(g("pop", t_below, txt(180, 222, f"both together: {SHARED}%", 18, CORAL, weight=600)))
parts16.append(g("fade", t_below, txt(180, 24, f"on paper: {PAIR}%", 16, MUT)))
parts16.append(cap("ask what both copies depend on", t_below + 1.0, y=270, fs=15))
figs["SharedFate"] = join(*parts16)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print("wrote", len(figs), "figures")
