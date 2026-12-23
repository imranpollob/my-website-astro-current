"""Generate the sd-observability short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/sd-observability/figures.py src/components/shorts/figures/sd-observability
Every number comes from the sims, which scripts/lang/check.py checks against their .out files.
Animation timings come from the narration's word timings in public/shorts/sd-observability/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-observability"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "sims"))
import burn  # noqa: E402
import combine  # noqa: E402
import fanout  # noqa: E402
import fast_errors  # noqa: E402
import golden  # noqa: E402
import lag  # noqa: E402
import rank  # noqa: E402
import spike  # noqa: E402
import volume  # noqa: E402
import waterfall  # noqa: E402
from _facts import FANOUT, PAGE_BURN, SLOT_SECONDS  # noqa: E402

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


# ---------- drawing helpers ----------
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
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{w}>{esc(s)}</text>'


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, color=LW, w=2.5):
    """A straight horizontal or vertical arrow."""
    if y1 == y2:
        s = 8 if x2 > x1 else -8
        return line(f"M{x1:g} {y1:g} H{x2:g} m{-s:g} -7 l{s:g} 7 l{-s:g} 7", color, w)
    s = 8 if y2 > y1 else -8
    return line(f"M{x1:g} {y1:g} V{y2:g} m-7 {-s:g} l7 {s:g} l7 {-s:g}", color, w)


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def box(x, y, w, h, s, fill=P, stroke=LW, ink=LW, fs=14, sub=None, subink=MUT):
    out = rect(x, y, w, h, fill, 10, stroke)
    if sub is None:
        return out + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)
    return out + txt(x + w / 2, y + h / 2 - 4, s, fs, ink, weight=600) + txt(x + w / 2, y + h / 2 + 15, sub, 12, subink)


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def pts(xs, ys):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in zip(xs, ys))


def join(*parts):
    return "\n".join(parts)


def ms(v):
    return f"{v / 1000:g} s" if v >= 1000 else f"{v:g} ms"


figs = {}

# ---------- 1 cover ----------
W = (("metrics", 12), ("logs", 128), ("traces", 244))
parts = [g("up", 0.1, box(100, 24, 160, 52, "your service", P, LW, LW, 16))]
for i, (name, x) in enumerate(W):
    d = 0.6 + 0.4 * i
    parts.append(g("fade", d - 0.1, line(f"M180 76 V104 H{x + 52} V128", MID, 2.5)))
    parts.append(g("up", d, rect(x, 128, 104, 116, P, 10, LIME) + txt(x + 52, 232, name, 14, LIME, weight=600)))
parts.append(drawn("M24 196 L38 190 L50 194 L62 172 L74 178 L88 150 L102 160", 1.0, LW, 3))
for k, wd in enumerate((76, 58, 70, 46, 64)):
    parts.append(g("fade", 1.4 + 0.1 * k, rect(142, 144 + 15 * k, wd, 7, CORAL if k == 2 else LW, 3)))
for k, (x0, wd) in enumerate(((0, 80), (6, 16), (24, 46), (72, 10))):
    parts.append(g("fade", 1.8 + 0.12 * k, rect(256 + x0, 148 + 18 * k, wd, 10, CORAL if k == 2 else LW, 3)))
parts.append(cap("what is it doing?", 2.3, y=278, fs=17))
figs["Cover"] = join(*parts)

# ---------- 2 green lights ----------
t_tap, t_spin, t_dash, t_up, t_avg, t_who = (
    T(2, "taps Pay", 0.4), T(2, "spins", 1.4), T(2, "opens the dashboard", 4.0), T(2, "Every server", 5.4),
    T(2, "average response", 6.6), T(2, "who is right", 9.4))
parts = [
    g("up", 0.1, rect(16, 30, 108, 200, P, 18, LW) + txt(70, 56, "Alice's app", 13, MUT)),
    g("pop", t_tap, rect(34, 186, 72, 30, LIME, 8) + txt(70, 206, "Pay", 15, G, weight=600)),
]
for k in range(8):
    dx, dy = ((0, -22), (16, -16), (22, 0), (16, 16), (0, 22), (-16, 16), (-22, 0), (-16, -16))[k]
    parts.append(g("fade", t_spin + 0.12 * k, circle(70 + dx, 112 + dy, 5, MID if k < 3 else LW)))
parts.append(g("pop", t_spin + 1.0, txt(70, 166, ms(rank.SLOW_MS) + "…", 17, CORAL, weight=600)))
parts.append(g("up", t_dash, rect(144, 30, 200, 200, P, 12, LW) + txt(244, 54, "dashboard", 13, MUT)))
for k, name in enumerate(("api", "payments", "database")):
    y = 72 + 30 * k
    parts.append(g("fade", t_dash + 0.3, txt(162, y + 5, name, 14, LW, "start") + circle(322, y, 8, MID)))
    parts.append(g("pop", t_up + 0.25 * k, circle(322, y, 8, LIME)))
parts += [
    g("pop", t_avg, rect(160, 164, 168, 52, G, 8) + txt(244, 182, "average response", 12, MUT)
      + txt(244, 206, f"{rank.AVG:.0f} ms", 19, LIME, weight=600)),
    cap("who is right?", t_who, y=274, color=LW, fs=18),
]
figs["GreenLights"] = join(*parts)

# ---------- 4 metrics ----------
t_car, t_meas, t_req, t_mem, t_plot, t_changed, t_not = (
    T(4, "car's dashboard", 0.8), T(4, "measurement taken", 3.0), T(4, "requests each second", 5.2),
    T(4, "memory in use", 6.8), T(4, "Plot it", 8.0), T(4, "something changed", 10.4), T(4, "not which", 11.8))
traffic = golden.TRAFFIC
xs = [46 + 296 * i / (len(traffic) - 1) for i in range(len(traffic))]
ys = [236 - 130 * v / 140 for v in traffic]
dial = ""
for cx, name in ((60, "speed"), (140, "fuel")):
    dial += line(f"M{cx - 30} 58 A30 30 0 0 1 {cx + 30} 58", LW, 4) + line(f"M{cx} 58 L{cx + 14} 40", LIME, 4) + txt(cx, 76, name, 12, MUT)
parts = [
    during(t_car, t_req - 0.4, dial),
    g("pop", t_req, rect(20, 20, 156, 46, P, 8, LW) + txt(98, 48, "requests / second", 13, LW)),
    g("pop", t_mem, rect(188, 20, 156, 46, P, 8, LW) + txt(266, 48, "memory in use", 13, LW)),
    g("fade", t_meas, line("M46 100 V236 H344", MID, 2) + txt(344, 254, "time", 12, MUT, "end")),
    g("fade", t_plot, txt(52, 100, "requests / second", 12, MUT, "start")),
    drawn(pts(xs, ys), t_plot + 0.3, LIME, 3.5),
    g("pop", t_changed, circle(xs[15], ys[15], 9, "none", CORAL, 3.5) + txt(xs[15] - 4, ys[15] - 16, "something changed", 13, CORAL, weight=600)),
    cap("but which request? it cannot say", t_not, y=282, color=LW, fs=14),
]
figs["NumberLine"] = join(*parts)

# ---------- 5 logs ----------
t_stamp, t_user, t_amt, t_err, t_many, t_lines, t_named, t_search = (
    T(5, "timestamped record", 0.8), T(5, "the user", 3.4), T(5, "the amount", 4.0), T(5, "the error", 4.6),
    T(5, "two thousand", 6.6), T(5, "hundred and seventy", 9.0), T(5, "named fields", 12.0), T(5, "search them", 13.4))
parts = [g("up", 0.2, rect(14, 18, 332, 84, P, 10, LW) + txt(30, 40, "one event", 12, MUT, "start"))]
for d, x, y, s, col in ((t_stamp, 30, 64, "time=06:00:01", LW), (t_user, 190, 64, "user=alice", LIME),
                        (t_amt, 30, 88, "amount=5", LW), (t_err, 190, 88, "error=timeout", CORAL)):
    parts.append(g("pop", d, txt(x, y, s, 14, col, "start", code=True)))
for k in range(8):
    col = k % 2
    x, y = 14 + 170 * col, 116 + 24 * (k // 2)
    d = t_many + 0.22 * k
    parts.append(g("up", d, rect(x, y, 162, 18, P, 4) + rect(x + 8, y + 6, 92 + 9 * (k % 4), 6, MID, 3)))
parts.append(g("pop", t_lines, rect(30, 220, 300, 30, G, 8, LIME) + txt(180, 240, f"{volume.LINES_PER_DAY:,} lines a day", 16, LIME, weight=600)))
parts.append(g("fade", t_search, rect(184, 140, 162, 18, LIME, 4) + txt(192, 153, "user=alice", 12, G, "start", code=True, weight=600)))
parts.append(cap("named fields make lines searchable", t_search + 0.5, y=282, fs=14))
parts.append(g("fade", t_named, txt(180, 267, "user=…  amount=…  error=…", 13, MUT, code=True)))
figs["LogLines"] = join(*parts)

# ---------- 6 and 11: one set of span rows ----------
ROWS_Y = [150, 178, 206, 234]
t_path, t_span, t_start, t_parent, t_same, t_pass, t_join = (
    T(6, "path of one", 0.8), T(6, "Each step", 3.6), T(6, "a start", 4.8), T(6, "a parent", 5.8),
    T(6, "same trace id", 7.6), T(6, "passed along", 9.0), T(6, "join up", 11.0))
SVC = (("api", 12), ("login", 134), ("database", 256))
parts = [g("up", 0.15 * i, box(x, 30, 92, 40, name, P, LW, LW, 14)) for i, (name, x) in enumerate(SVC)]
# the request walks api, login, api, database
hop = [(58, 84), (180, 84), (58, 84), (302, 84)]
token = circle(302, 84, 8, LIME)
token = move(t_pass, hop[2][0] - hop[3][0], 0, token)
token = move(t_span + 1.6, hop[1][0] - hop[2][0], 0, token)
token = move(t_span + 0.6, hop[0][0] - hop[1][0], 0, token)
parts.append(g("fade", t_path, line("M58 84 H302", MID, 2, True) + token))
SPAN6 = (("api: pay", 0, 1.0, t_span), ("check login", 0.06, 0.32, t_span + 0.9),
         ("ledger query", 0.36, 0.72, t_span + 1.9), ("save job", 0.76, 0.96, t_pass + 0.4))
for (name, a, b, d), y in zip(SPAN6, ROWS_Y):
    child = name != "api: pay"
    parts.append(g("fade", d, txt(26 if child else 12, y + 12, name, 13, LW if child else LIME, "start")))
    parts.append(f'<rect class="grow" style="--d:{d:.2f}s" x="{124 + 180 * a:g}" y="{y}" width="{180 * (b - a):g}" height="16" rx="4" fill="{LW if child else LIME}"/>')
parts.append(g("fade", t_start, txt(124, 128, "start", 12, MUT, "start") + txt(304, 128, "end", 12, MUT, "end")
               + line("M124 134 V144 M304 134 V144", MUT, 2)))
parts.append(g("fade", t_parent, line("M16 170 V240 M16 184 H22 M16 212 H22 M16 240 H22", LIME, 2)))
for y in ROWS_Y:
    parts.append(g("pop", t_same, rect(310, y - 1, 46, 18, G, 5, LIME, 1.5) + txt(333, y + 12, waterfall.TRACE_ID, 12, LIME, code=True)))
parts.append(cap("one request, one trace id", t_join, y=284))
figs["RequestPath"] = join(*parts)

# ---------- 7 golden signals ----------
t_tr, t_sat, t_lat, t_err, t_climb, t_full, t_ref = (
    T(7, "Traffic, how", 2.4), T(7, "Saturation, how", 4.6), T(7, "Latency, how", 7.0), T(7, "errors, how", 9.0),
    T(7, "traffic climbs", 11.4), T(7, "fills up", 12.8), T(7, "starts refusing", 14.6))
N = len(golden.ROWS)
series = {
    "traffic": ([r[1] for r in golden.ROWS], 140, f"{golden.ROWS[-1][1]}/s", t_tr, LW),
    "saturation": ([r[2] for r in golden.ROWS], 110, "100%", t_sat, LW),
    "latency": ([r[3] for r in golden.ROWS], 1100, ms(golden.ROWS[-1][3]), t_lat, LW),
    "errors": ([r[4] for r in golden.ROWS], 30, f"{golden.ROWS[-1][4]}%", t_err, CORAL),
}
parts = []
for i, (name, (vals, top, final, d, col)) in enumerate(series.items()):
    x0, y0 = 12 + 172 * (i % 2), 18 + 122 * (i // 2)
    sx = [x0 + 10 + 144 * k / (N - 1) for k in range(N)]
    sy = [y0 + 98 - 62 * v / top for v in vals]
    parts.append(g("pop", d, rect(x0, y0, 164, 110, P, 10, MID) + txt(x0 + 12, y0 + 22, name, 14, LIME, "start", weight=600)))
    start = {"traffic": t_climb, "saturation": t_climb + 0.3, "latency": t_full, "errors": t_ref - 0.4}[name]
    parts.append(drawn(pts(sx, sy), start, col, 3))
    fin = {"traffic": t_climb + 0.9, "saturation": t_full + 0.3, "latency": t_full + 0.8, "errors": t_ref + 0.4}[name]
    parts.append(g("fade", fin, txt(x0 + 154, y0 + 22, final, 13, col, "end", weight=600)))
parts.append(cap(f"full at second {golden.FULL}, refusing from second {golden.FAILING}", t_ref + 0.8, y=276, color=LW, fs=13))
figs["GoldenSignals"] = join(*parts)

# ---------- 8 sorted hundred ----------
t_line, t_p50, t_p99, t_one, t_avg, t_nobody = (
    T(8, "Line up", 0.5), T(8, "The p50", 3.4), T(8, "The p99", 6.0), T(8, "Only one request", 8.4),
    T(8, "average says", 10.6), T(8, "nobody", 11.8))


def cell(i):
    return 20 + 17 * (i % 10), 34 + 17 * (i // 10)


parts = [g("fade", 0.1, txt(96, 20, "100 requests, fastest first", 12, MUT))]
for r in range(10):
    dots = ""
    for c in range(10):
        x, y = cell(10 * r + c)
        dots += circle(x, y, 6, LW if rank.TIMES[10 * r + c] == rank.FAST_MS else CORAL)
    parts.append(g("fade", t_line + 0.14 * r, dots))
px, py = cell(49)
qx, qy = cell(98)
lx, ly = cell(99)
parts += [
    g("pop", t_p50, circle(px, py, 9.5, "none", LIME, 3) + line(f"M{px + 10} {py} H204", LIME, 2)
      + txt(212, py - 4, "p50", 17, LIME, "start", weight=600) + txt(212, py + 17, ms(rank.P50), 15, LW, "start")),
    g("pop", t_p99, circle(qx, qy, 9.5, "none", CORAL, 3) + line(f"M{qx} {qy + 10} V216 H204", CORAL, 2)
      + txt(212, 204, "p99", 17, CORAL, "start", weight=600) + txt(212, 225, ms(rank.P99), 15, LW, "start")),
    g("pop", t_one, circle(lx, ly, 9.5, "none", LW, 2) + txt(212, 166, "1 in 100 comes", 13, MUT, "start") + txt(212, 183, "after the p99", 13, MUT, "start")),
    g("pop", t_avg, rect(20, 242, 320, 38, P, 8, MID) + txt(32, 266, f"average {rank.AVG:.0f} ms", 16, LW, "start", weight=600)),
    g("fade", t_nobody, txt(328, 266, "nobody waited that", 13, CORAL, "end", weight=600)),
]
figs["SortedHundred"] = join(*parts)

# ---------- 9 calm average, spiking p99 ----------
t_three, t_two, t_avg, t_scale, t_p99 = (
    T(9, "three minutes", 1.4), T(9, "two requests", 3.0), T(9, "average rises", 5.4), T(9, "barely lifts", 9.0),
    T(9, "p99 leaps", 10.6))


def cx(m):
    return 56 + 280 * (m - 1) / 11


def cy(v):
    return 232 - 180 * v / spike.BAD_P99


parts = [
    g("fade", 0.1, line("M50 40 V232 H344", MID, 2) + txt(44, cy(spike.BAD_P99) + 4, "2 s", 12, MUT, "end")
      + txt(44, cy(1000) + 4, "1 s", 12, MUT, "end") + txt(44, 236, "0", 12, MUT, "end")
      + txt(56, 250, "minute 1", 12, MUT, "start") + txt(336, 250, "12", 12, MUT, "end")),
    g("fade", t_three, rect(cx(spike.BAD[0]) - 6, 40, cx(spike.BAD[-1]) - cx(spike.BAD[0]) + 12, 192, "#ff6f5922", 4)),
    g("fade", t_two, txt(cx(8), 32, "2 in 100 slow", 13, CORAL, weight=600)),
    drawn(pts([cx(m) for m, _, _ in spike.ROWS], [cy(a) for _, a, _ in spike.ROWS]), t_avg, LIME, 3.5),
    g("fade", t_avg + 0.7, txt(60, 160, "average", 14, LIME, "start", weight=600)
      + txt(60, 181, f"{spike.CALM_AVG} → {spike.BAD_AVG} ms", 14, LIME, "start")),
    drawn(pts([cx(m) for m, _, _ in spike.ROWS], [cy(p) for _, _, p in spike.ROWS]), t_p99, CORAL, 3.5),
    g("fade", t_p99 + 0.8, txt(60, 80, "p99", 17, CORAL, "start", weight=600)
      + txt(60, 101, f"{spike.CALM_P99} ms → {ms(spike.BAD_P99)}", 14, CORAL, "start")),
    cap("same requests, two stories", t_p99 + 1.4, y=282, color=LW, fs=14),
]
figs["TailSpike"] = join(*parts)

# ---------- 10 fan out ----------
t_screen, t_wait, t_once, t_1, t_100, t_63 = (
    T(10, "One screen", 0.5), T(10, "wait for them all", 2.6), T(10, "slow only once", 5.0),
    T(10, "With one server", 7.2), T(10, "With a hundred servers", 10.2), T(10, "sixty three", 11.6))
parts = [g("up", 0.15, box(14, 46, 82, 52, "one screen", P, LW, LW, 13))]


def sv(i):
    return 160 + 9.5 * (i % 20), 36 + 17 * (i // 20)


for r in range(5):
    parts.append(g("fade", t_screen + 0.15 * r, "".join(circle(*sv(20 * r + c), 3.6, LW) for c in range(20))))
parts.append(g("fade", t_screen + 0.3, txt(245, 20, f"{FANOUT} servers", 12, MUT)))
parts.append(g("fade", t_wait, arrow(100, 72, 150, 72)))
sx_, sy_ = sv(53)
parts.append(g("pop", t_once, circle(sx_, sy_, 7, CORAL) + txt(245, 124, "one is slow", 13, CORAL, weight=600)))
parts.append(g("pop", t_once + 0.6, rect(14, 46, 82, 52, "none", 10, CORAL, 4) + txt(55, 116, "so it waits", 13, CORAL)))
parts.append(g("fade", t_1 - 0.3, txt(14, 148, "screens that are slow", 13, MUT, "start")))
for k, (n, d) in enumerate(((1, t_1), (10, t_100 - 0.5), (100, t_63))):
    y = 162 + 36 * k
    pc = fanout.PERCENT[n]
    parts.append(g("fade", d, txt(14, y + 15, f"{n} server" + ("s" if n > 1 else ""), 13, LW, "start")))
    parts.append(f'<rect class="grow" style="--d:{d:.2f}s" x="100" y="{y}" width="{3.0 * pc:g}" height="20" rx="3" fill="{CORAL}"/>')
    parts.append(g("fade", d + 0.5, txt(106 + 3.0 * pc, y + 15, f"{pc}%", 15, CORAL, "start", weight=600)))
parts.append(cap("a rare delay becomes a common one", t_63 + 1.2, y=286, color=LW, fs=13))
figs["FanOut"] = join(*parts)

# ---------- 11 the slow span ----------
t_alert, t_open, t_whole, t_login, t_save, t_ledger = (
    T(11, "alert fires", 1.6), T(11, "Open one", 3.2), T(11, "whole request", 5.0), T(11, "Checking the login", 7.0),
    T(11, "Saving the job", 8.6), T(11, "ledger query", 10.2))
X0, SC = 124, 180 / waterfall.TOTAL_MS
parts = [
    g("pop", t_alert, rect(64, 14, 232, 34, CORAL, 9) + txt(180, 36, "alert: p99 of Pay is up", 15, INK, weight=600)),
    g("fade", t_open, txt(12, 84, "one slow trace", 13, MUT, "start") + rect(122, 68, 76, 22, G, 6, LIME, 1.5)
      + txt(160, 84, waterfall.TRACE_ID, 13, LIME, code=True)),
]
cue = {"api: pay": t_whole, "check login": t_login, "ledger query": t_ledger, "save job": t_save}
for (name, a, b, parent), y in zip(waterfall.SPANS, ROWS_Y):
    d = cue[name]
    child = parent is not None
    slow = name == "ledger query"
    col = CORAL if slow else (LW if child else LIME)
    w = max(3, (b - a) * SC)
    parts.append(g("fade", t_open + 0.3, txt(26 if child else 12, y - 24 + 12, name, 13, LW if child else LIME, "start")))
    parts.append(f'<rect class="grow" style="--d:{d:.2f}s" x="{X0 + a * SC:g}" y="{y - 24}" width="{w:g}" height="16" rx="3" fill="{col}"/>')
    parts.append(g("fade", d + 0.5, txt(354, y - 24 + 12, ms(b - a), 12, col, "end", weight=600)))
share = round(100 * waterfall.QUERY_MS / waterfall.TOTAL_MS)
parts.append(g("pop", t_ledger + 0.9, rect(80, 236, 200, 32, P, 8, CORAL) + txt(180, 257, f"{share}% of the time is here", 14, CORAL, weight=600)))
figs["SlowSpan"] = join(*parts)

# ---------- 12 logs say why ----------
t_copy, t_search, t_line, t_wait, t_metric, t_trace, t_log = (
    T(12, "Copy that", 0.4), T(12, "search the logs", 1.8), T(12, "One line", 3.8), T(12, "free database", 6.4),
    T(12, "The metric", 8.4), T(12, "The trace", 10.4), T(12, "The log", 11.8))
parts = [
    g("fade", 0.1, rect(20, 16, 320, 32, P, 16, LW) + txt(36, 37, "search logs:", 13, MUT, "start")),
    g("move", t_copy, rect(128, 21, 92, 22, G, 6, LIME, 1.5) + txt(174, 37, "trace=" + waterfall.TRACE_ID, 12, LIME, code=True), ";--dx:100px;--dy:60px"),
]
for k in range(3):
    y = 60 + 24 * k
    body = rect(20, y, 320, 18, P, 4) + rect(30, y + 6, 180 + 26 * ((k * 2) % 3), 6, MID, 3)
    parts.append(g("fade", t_search, body) if k != 1 else g("out", t_line, g("fade", t_search, body)))
parts.append(g("pop", t_line + 0.3, rect(20, 80, 320, 26, LIME, 5)
               + txt(30, 98, f"{waterfall.TRACE_ID} waited {waterfall.WAITED_MS} ms: no free connection", 12, G, "start", code=True, weight=600)))
parts.append(g("fade", t_wait, txt(180, 140, "waiting for a database connection", 13, CORAL, weight=600)))
for k, (name, says, d, col) in enumerate((("metric", "something is wrong", t_metric, CORAL),
                                          ("trace", "where it is", t_trace, LW), ("log", "why it happened", t_log, LIME))):
    y = 156 + 42 * k
    parts.append(g("up", d, rect(20, y, 320, 34, P, 8, col) + txt(36, y + 22, name, 15, col, "start", weight=600)
                   + txt(324, y + 22, says, 14, LW, "end")))
figs["LogSearch"] = join(*parts)

# ---------- 13 page on symptoms ----------
t_cpu, t_fail, t_budget, t_rate, t_four, t_two, t_page = (
    T(13, "busy processor", 0.5), T(13, "Failing payments", 3.4), T(13, "error budget", 6.0), T(13, "Burn rate", 8.4),
    T(13, "fourteen point four", 10.6), T(13, "two percent", 13.0), T(13, "suggests paging", 15.0))
pct = round(100 * burn.SPENT_IN_HOUR)
parts = [
    g("up", t_cpu, rect(12, 18, 162, 92, P, 10, MID) + txt(93, 44, "one CPU busy", 14, LW, weight=600)
      + txt(93, 64, "a cause", 13, MUT)),
    g("pop", t_cpu + 0.8, cross(70, 90) + txt(84, 95, "no page", 13, CORAL, "start")),
    g("up", t_fail, rect(186, 18, 162, 92, P, 10, LIME) + txt(267, 44, "payments fail", 14, LW, weight=600)
      + txt(267, 64, "a symptom", 13, MUT)),
    g("pop", t_fail + 0.8, tick(246, 89) + txt(260, 95, "page", 14, LIME, "start", weight=600)),
    g("fade", t_budget, txt(20, 140, "error budget, 30 days", 13, MUT, "start") + rect(20, 150, 320, 30, LIME, 6)),
    g("fade", t_four, txt(340, 204, f"burn rate {PAGE_BURN:g}", 15, LW, "end", weight=600)),
    g("pop", t_two, rect(340 - 320 * burn.SPENT_IN_HOUR - 1, 148, 320 * burn.SPENT_IN_HOUR + 1, 34, CORAL, 2)
      + txt(20, 204, f"1 hour: {pct}% gone", 15, CORAL, "start", weight=600)),
    g("fade", t_two + 0.8, txt(20, 228, f"all of it in {burn.HOURS_TO_EMPTY:g} hours", 13, MUT, "start")),
    g("pop", t_page, rect(100, 244, 160, 34, CORAL, 9) + txt(180, 266, "wake someone", 15, INK, weight=600)),
]
figs["PageBurn"] = join(*parts)

# ---------- 14 chain lag ----------
t_up, t_eth, t_need, t_hour, t_behind, t_gap = (
    T(14, "can be up", 2.2), T(14, "Ethereum makes", 4.6), T(14, "needs fifteen", 7.6), T(14, "After an hour", 9.2),
    T(14, "sixty blocks", 10.4), T(14, "Alert on", 13.4))


def lx(t):
    return 44 + 296 * t / lag.SPAN


def ly(n):
    return 212 - 106 * n / lag.LAG


mins = list(range(0, lag.SPAN + 1, 120))
parts = [
    g("up", 0.1, box(12, 18, 158, 46, "chain", P, LW, LW, 15, f"a block every {SLOT_SECONDS} s")),
    g("up", 0.3, box(190, 18, 158, 46, "indexer", P, LW, LW, 15, "reads each block")),
    g("pop", t_up, circle(338, 24, 8, LIME)),
    g("pop", t_need, rect(208, 68, 122, 22, CORAL, 6) + txt(269, 84, f"needs {lag.PROCESS_SECONDS} s each", 13, INK, weight=600)),
    g("fade", t_hour - 0.4, line("M44 98 V212 H340", MID, 2) + txt(38, 216, "0", 12, MUT, "end") + txt(340, 228, "60 minutes", 12, MUT, "end")),
    drawn(pts([lx(t) for t in mins], [ly(lag.at(t)[2]) for t in mins]), t_hour, CORAL, 3.5),
    g("pop", t_behind, circle(lx(lag.SPAN), ly(lag.LAG), 6, CORAL) + txt(60, 130, f"{lag.LAG} blocks behind", 17, CORAL, "start", weight=600)),
    g("fade", t_behind + 1.0, txt(60, 152, f"about {lag.LAG_MINUTES} minutes", 14, LW, "start")),
    g("fade", t_behind + 1.6, txt(180, 250, "up, but showing old balances", 14, MUT)),
    cap("alert on the gap", t_gap, y=280),
]
figs["ChainLag"] = join(*parts)

# ---------- 15 averaging percentiles ----------
t_two, t_quiet, t_busy, t_avg, t_true, t_add, t_then = (
    T(15, "Two copies", 0.5), T(15, "A quiet one", 2.6), T(15, "A busy one", 5.0), T(15, "Average them", 6.8),
    T(15, "true p99", 9.4), T(15, "Add up", 11.4), T(15, "then find", 14.0))
parts = [
    g("up", t_two, rect(12, 16, 162, 74, P, 10, LW) + txt(93, 38, "quiet copy", 13, MUT)),
    g("up", t_two + 0.2, rect(186, 16, 162, 74, P, 10, LW) + txt(267, 38, "busy copy", 13, MUT)),
    g("pop", t_quiet, txt(93, 70, f"p99 {ms(combine.P99_QUIET)}", 18, LIME, weight=600)),
    g("pop", t_busy, txt(267, 70, f"p99 {ms(combine.P99_BUSY)}", 18, CORAL, weight=600)),
    g("up", t_avg, rect(12, 102, 336, 36, P, 8, CORAL) + txt(26, 125, "average of the two", 14, LW, "start")
      + txt(300, 125, f"{combine.AVERAGED:g} ms", 16, CORAL, "end", weight=600)),
    g("pop", t_avg + 0.8, cross(326, 120)),
    g("up", t_true, rect(12, 146, 336, 36, P, 8, LIME) + txt(26, 169, "p99 of all requests", 14, LW, "start")
      + txt(300, 169, ms(combine.TRUE), 16, LIME, "end", weight=600)),
    g("pop", t_true + 0.6, tick(326, 164)),
]
# the summed bucket counts: 30 ms and 3 s buckets hold every request
fast_n, slow_n = combine.SUMMED[1], combine.SUMMED[5]
parts += [
    g("fade", t_add, txt(12, 206, "add the counts from both", 13, MUT, "start")),
    g("fade", t_add + 0.3, txt(12, 228, "fast", 13, LW, "start")),
    f'<rect class="grow" style="--d:{t_add + 0.4:.2f}s" x="56" y="216" width="230" height="16" rx="3" fill="{LW}"/>',
    g("fade", t_add + 1.0, txt(294, 229, f"{fast_n:,}", 13, LW, "start")),
    g("fade", t_add + 0.6, txt(12, 254, "slow", 13, CORAL, "start")),
    f'<rect class="grow" style="--d:{t_add + 0.7:.2f}s" x="56" y="242" width="{230 * slow_n / fast_n:.1f}" height="16" rx="3" fill="{CORAL}"/>',
    g("fade", t_add + 1.3, txt(66, 255, f"{slow_n}, more than 1 in 100", 13, CORAL, "start")),
    cap("merge counts, then take the p99", t_then, y=286, fs=14),
]
figs["MergedTail"] = join(*parts)

# ---------- 16 fast errors ----------
t_down, t_fail, t_drop, t_best, t_chart, t_apart = (
    T(16, "goes down", 0.8), T(16, "eight requests", 2.4), T(16, "average drops", 5.0), T(16, "never looked", 8.4),
    T(16, "chart errors", 10.0), T(16, "time successes", 11.8))
an, ao = fast_errors.AVG_NORMAL, fast_errors.AVG_OUTAGE


def ay(v):
    return 118 - 70 * v / an


def ey(v):
    return 236 - 62 * v / 100


parts = [
    g("fade", 0.1, rect(12, 14, 336, 118, P, 10, MID) + txt(24, 34, "average latency", 13, MUT, "start")),
    drawn(f"M28 {ay(an):g} H160", 0.3, LIME, 3.5),
    g("fade", 0.7, txt(40, ay(an) + 22, f"{an:g} ms", 14, LIME, "start", weight=600)),
    g("pop", t_down, rect(168, 20, 130, 24, CORAL, 6) + txt(233, 37, "database down", 13, INK, weight=600)),
    drawn(f"M160 {ay(an):g} L190 {ay(ao):g} H332", t_drop, LIME, 3.5),
    g("fade", t_drop + 0.8, txt(332, ay(ao) - 10, f"{ao:g} ms", 16, LIME, "end", weight=600)),
    g("pop", t_best, txt(180, 126, "looks faster than ever?", 13, LW, weight=600)),
    g("fade", t_chart - 0.2, rect(12, 142, 336, 108, P, 10, CORAL) + txt(24, 162, "errors", 13, CORAL, "start", weight=600)),
    drawn(f"M28 {ey(0):g} H160 L190 {ey(fast_errors.FAILING):g} H332", t_chart, CORAL, 3.5),
    g("fade", t_chart + 0.9, txt(332, ey(fast_errors.FAILING) - 8, f"{fast_errors.FAILING}%", 16, CORAL, "end", weight=600)),
    cap("time successes and failures apart", t_apart, y=280, fs=14),
]
figs["FastFailures"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    body = "\n".join(l for l in body.split("\n") if l.strip())
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
