"""Generate the lc-car-fleet short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/problems/lc-car-fleet/figures.py src/components/shorts/figures/lc-car-fleet
Walk timings come from the narration's word timings (public/shorts/<slug>/audio/manifest.json).
The code figures are built from solution.py, so they match the tested file line for line.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import trace  # noqa: E402

OUT = sys.argv[1]
SLUG = "lc-car-fleet"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc", "#fff"
TARGET = 24
POS = [12, 0, 18, 9, 16]  # input order
SPEED = [6, 4, 2, 3, 8]
STEPS = trace(TARGET, POS, SPEED)  # sorted, the car nearest the finish first
CARS = "PQRST"
MILE = {c: s[0] for c, s in zip(CARS, STEPS)}
MPH = {c: s[1] for c, s in zip(CARS, STEPS)}
HRS = {c: int(s[2]) for c, s in zip(CARS, STEPS)}
assert [HRS[c] for c in CARS] == [3, 1, 2, 5, 6]
assert STEPS[-1][4] == (3, 5, 6)
INPUT = [next(c for c in CARS if MILE[c] == p) for p in POS]
assert INPUT == ["R", "T", "P", "S", "Q"]

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
NCARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else None


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def T(card, phrase, nth=0, default=1.0):
    """Start time of the nth occurrence of phrase in a card's narration (cover is card 1)."""
    if not NCARDS:
        return default
    c = NCARDS[card - 1]
    words = [norm(w) for w in c["text"].split()]
    assert len(words) == len(c["words"]), (card, len(words), len(c["words"]))
    ph = [norm(w) for w in phrase.split()]
    hits = [i for i in range(len(words) - len(ph) + 1) if words[i:i + len(ph)] == ph]
    assert len(hits) > nth, (card, phrase, c["text"])
    return c["words"][hits[nth]][0]


# ---------- helpers (from the two-pointers template) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=600, cls="", d=None):
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="{weight}" fill="{fill}">{esc(s)}</text>'


def code_txt(x, y, s, fs=16, fill=LW, anchor="middle", cls="", d=None):
    a = f' class="{cls} code" style="--d:{d:.2f}s"' if cls else ' class="code"'
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" font-weight="600" fill="{fill}">{esc(s)}</text>'


def caption(text, d, y=280, color=LIME, fs=15):
    return txt(180, y, text, fs, color, cls="fade", d=d)


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def walk(inner, hops):
    """inner sits at its final place; hops: (delay, dx) in time order, each layer removes one offset."""
    out = inner
    for d, dx in hops[::-1]:
        out = f'<g class="move" style="--d:{d:.2f}s;--dx:{dx:g}px">{out}</g>'
    return out


def window(inner, start, end=None):
    """Show inner from start until end."""
    el = g("fade", start, inner)
    return g("out", end - 0.1, el) if end is not None else el


def swap_text(x, y, values, times, fs=16, fill=LW, final_fill=None, anchor="middle"):
    """Show values[0] from times[0], replaced by values[1] at times[1], and so on."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        f = final_fill if (last and final_fill) else fill
        el = code_txt(x, y, v, fs, f, anchor, cls="fade", d=t + (0.15 if k else 0))
        if not last:
            el = g("out", times[k + 1] - 0.1, el)
        parts.append(el)
    return "\n".join(parts)


def car(x, y, name, fill=LW, ink=G):
    """A small car centred on x, with its roof at y - 10."""
    return (f'<circle cx="{x - 6:g}" cy="{y + 8:g}" r="3.5" fill="{MUT}"/><circle cx="{x + 6:g}" cy="{y + 8:g}" r="3.5" fill="{MUT}"/>'
            f'<rect x="{x - 11:g}" y="{y - 10:g}" width="22" height="18" rx="6" fill="{fill}"/>'
            f'<text x="{x:g}" y="{y + 4:g}" text-anchor="middle" font-size="13" font-weight="700" fill="{ink}">{name}</text>')


def ring(x, y, color=LIME):
    return f'<rect x="{x - 14:g}" y="{y - 13:g}" width="28" height="28" rx="8" fill="none" stroke="{color}" stroke-width="2.5"/>'


def finish(x, y0, y1, label=True, cls="", d=0.0):
    """A checkered finish line from y0 to y1."""
    out = []
    y, k = y0, 0
    while y < y1:
        h = min(7, y1 - y)
        out.append(f'<rect x="{x - 5 + (k % 2) * 5:g}" y="{y:g}" width="5" height="{h:g}" fill="{WHITE}"/>')
        y += 7
        k += 1
    if label:
        out.append(txt(x, y0 - 6, f"mile {TARGET}", 12, LW))
    body = "".join(out)
    return g(cls, d, body) if cls else body


# ---------- one row per car (cover, problem, drive) ----------
LX0, LK = 76, 10.0


def lx(m):
    return LX0 + LK * m


def ly(i):
    return 56 + 40 * i


def lanes(cls="", d=0.1):
    out = "".join(f'<path d="M{lx(0) - 12:g} {ly(i) + 13:g} H{lx(TARGET) + 6:g}" stroke="{MID}" stroke-width="2" stroke-dasharray="6 5"/>' for i in range(5))
    return g(cls, d, out) if cls else out


# ---------- one road, finish on the right (walk cards) ----------
def rx(m):
    return 34 + 12 * m


def road(y, cars=True, hours=False, d_cars=None, d_hours=None, fills=None):
    out = [f'<rect x="16" y="{y + 12:g}" width="328" height="3" rx="1.5" fill="{MID}"/>', finish(rx(TARGET), y - 20, y + 13)]
    for i, c in enumerate(CARS):
        if cars:
            el = car(rx(MILE[c]), y, c, (fills or {}).get(c, LW))
            if d_cars is not None:
                el = g("fade", d_cars + 0.1 * i, el)
            out.append(el)
        if hours:
            el = txt(rx(MILE[c]), y - 17, f"{HRS[c]}h", 13, LW)
            if d_hours is not None:
                el = g("fade", d_hours + 0.1 * i, el)
            out.append(el)
    return "\n".join(out)


KW = {"def", "for", "in", "while", "if", "else", "return", "not", "or"}


def source_lines(fn_name):
    src = open(os.path.join(HERE, "solution.py")).read().split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {fn_name}("))
    out = [src[start]]
    for l in src[start + 1:]:
        if l.strip() == "" or not l.startswith(" "):
            break
        out.append(l)
    return out


def code_window(lines, y0=8, fs=13, lh=24, d0=0.2, marks=()):
    """lines: source lines. marks: (start, end or None, line numbers) highlight bars, in time order."""
    h = len(lines) * lh + 36
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 16}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 16}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 16}" r="4" fill="{LIME}"/>']
    for start, end, idx in marks:
        bars = "".join(f'<rect x="14" y="{y0 + 46 + i * lh - 16}" width="332" height="{lh - 2}" rx="4" fill="{MID}"/>' for i in idx)
        out.append(window(bars, start, end))
    pat = r"(\b(?:%s)\b)" % "|".join(sorted(KW))
    for i, line in enumerate(lines):
        ind = (len(line) - len(line.lstrip(" "))) // 4
        x = 22 + 16 * ind
        assert x + len(line.strip()) * fs * 0.6 <= 344, f"code line too wide: {line}"
        parts = []
        for tok in re.split(pat, line.strip()):
            if tok.strip():
                parts.append(tok)
            elif tok and parts:
                parts[-1] += tok  # a tspan holding only a space is dropped by the build
        spans = "".join(f'<tspan fill="{LIME if p.strip() in KW else LW}">{esc(p)}</tspan>' for p in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{x}" y="{y0 + 46 + i * lh}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


figs = {}
FLEET_FILL = {"P": LIME, "Q": LIME, "R": LIME, "S": WHITE, "T": MUT}


def bracket(x, y0, y1, color):
    return f'<path d="M{x:g} {y0:g} h6 V{y1:g} h-6" fill="none" stroke="{color}" stroke-width="2.5"/>'


# ---------- 1 cover: the example and its answer ----------
cov = [lanes(), finish(lx(TARGET), 40, ly(4) + 14)]
for i, c in enumerate(CARS):
    cov.append(txt(8, ly(i) + 4, f"{MPH[c]} mph", 13, MUT, anchor="start"))
    cov.append(g("fade", 0.2 + 0.1 * i, car(lx(MILE[c]), ly(i), c, FLEET_FILL[c])))
cov.append(g("fade", 0.9, bracket(330, ly(0) - 10, ly(2) + 10, LIME) + bracket(330, ly(3) - 10, ly(3) + 10, WHITE)
             + bracket(330, ly(4) - 10, ly(4) + 10, MUT)))
for k, (yy, col) in enumerate([(ly(1), LIME), (ly(3), WHITE), (ly(4), MUT)]):
    cov.append(g("pop", 1.1 + 0.2 * k, txt(346, yy + 5, str(k + 1), 15, col)))
cov.append(caption("3 fleets reach the finish", 1.8, y=260, fs=17))
figs["Cover"] = "\n".join(cov)

# ---------- 2 the problem: the road ----------
c = 2
t_mile = T(c, "its own mile")
t_speed = T(c, "its own speed")
t_fin = T(c, "the finish at mile")
t_lane = T(c, "It is a single lane")
t_pass = T(c, "no car can pass")
road_parts = [lanes("fade", 0.1), finish(lx(TARGET), 40, ly(4) + 14, cls="fade", d=t_fin)]
for i, n in enumerate(CARS):
    road_parts.append(g("slide", 0.3 + 0.15 * i, car(lx(MILE[n]), ly(i), n)))
    side = 1 if MILE[n] < 12 else -1
    road_parts.append(txt(lx(MILE[n]) + side * 18, ly(i) + 4, f"mile {MILE[n]}", 12, LW, anchor="start" if side > 0 else "end", cls="fade", d=t_mile + 0.12 * i))
    road_parts.append(txt(8, ly(i) + 4, f"{MPH[n]} mph", 13, LIME, anchor="start", cls="fade", d=t_speed + 0.12 * i))
road_parts.append(txt(180, 262, "each row follows one car on the same road", 13, MUT, cls="fade", d=t_lane))
road_parts.append(caption("One lane: nobody gets past.", t_pass, y=286))
figs["TheRoad"] = "\n".join(road_parts)

# ---------- 3 the problem: the drive, hour by hour ----------
c = 3
t_q = T(c, "Q catches P")
t_r = T(c, "Then R catches")
t_one = T(c, "they are one fleet")
t_st = T(c, "S and T never")
t_three = T(c, "Three fleets arrive")
t_ans = T(c, "the answer is three")
h = [t_q - 0.3, t_r - 0.1, max(t_one, t_r + 0.8)]
h4 = max(t_st, h[2] + 0.8)
step = max(0.6, (t_three - 0.4 - h4) / 2)
h += [h4, h4 + step, h4 + 2 * step]
AT = []  # AT[hour][car] = mile
for hour in range(7):
    leader, row = TARGET, {}
    for n in CARS:
        leader = min(leader, MILE[n] + MPH[n] * hour)  # nobody passes the car ahead
        row[n] = leader
    AT.append(row)
dr = [lanes(), finish(lx(TARGET), 40, ly(4) + 14)]
for i, n in enumerate(CARS):
    hops = [(h[k], (AT[k][n] - AT[k + 1][n]) * LK) for k in range(6) if AT[k + 1][n] != AT[k][n]]
    body = car(lx(AT[6][n]), ly(i), n)
    joined = {"P": t_q + 0.2, "Q": t_q + 0.2, "R": t_r + 0.35}.get(n)
    if joined:
        body += g("fade", joined, car(lx(AT[6][n]), ly(i), n, LIME))
    elif n == "S":
        body += g("fade", t_three, car(lx(AT[6][n]), ly(i), n, WHITE))
    else:
        body += g("fade", t_three, car(lx(AT[6][n]), ly(i), n, MUT))
    dr.append(walk(body, hops))
# speeds: Q and R slow down to P's speed when they join
dr.append(txt(8, ly(0) + 4, "2 mph", 13, LW, anchor="start"))
for n, i, t in [("Q", 1, t_q + 0.2), ("R", 2, t_r + 0.35)]:
    dr.append(g("out", t, txt(8, ly(i) + 4, f"{MPH[n]} mph", 13, LW, anchor="start")))
    dr.append(txt(8, ly(i) + 4, "2 mph", 13, CORAL, anchor="start", cls="fade", d=t + 0.15))
for n, i in [("S", 3), ("T", 4)]:
    dr.append(txt(8, ly(i) + 4, f"{MPH[n]} mph", 13, LW, anchor="start"))
dr.append(swap_text(20, 22, [f"hour {k}" for k in range(7)], [0.2] + h, fs=16, fill=LIME, anchor="start"))
for i, lab, t in [(1, "3h", h[2] + 0.45), (3, "5h", h[4] + 0.45), (4, "6h", h[5] + 0.45)]:
    dr.append(txt(344, ly(i) + 5, lab, 13, LW, cls="pop", d=t))
dr.append(g("fade", t_three, bracket(lx(TARGET) + 12, ly(0) - 10, ly(2) + 10, LIME)))
dr.append(caption("3 fleets", t_ans, y=272, fs=18))
figs["HourlyDrive"] = "\n".join(dr)

# ---------- 4 the rules ----------
c = 4
t1 = T(c, "With that many")
t1b = T(c, "too slow")
t2 = T(c, "No two cars")
t2b = T(c, "every car keeps moving")
t3 = T(c, "Catching up right")
rl = []
for k, (rule, imp, col, d1, d2) in enumerate([("up to 100,000 cars", "every pair is too slow", CORAL, t1, t1b),
                                              ("unique starts, speed > 0", "no ties in the line-up", MUT, t2, t2b)]):
    y = 10 + k * 76
    rl.append(g("up", d1, f'<rect x="8" y="{y}" width="344" height="66" rx="10" fill="{P}"/>' + code_txt(24, y + 27, rule, 15, LW, anchor="start")))
    rl.append(txt(24, y + 52, "→ " + imp, 14, col, anchor="start", cls="fade", d=d2))
# the tie: two cars meet exactly on the finish line
fx = 318
rl.append(g("up", t3, f'<rect x="8" y="162" width="344" height="124" rx="10" fill="{P}"/>'
          + code_txt(24, 186, "they meet at the finish", 15, LW, anchor="start")))
tie = [finish(fx, 204, 262, label=False)]
for y, m, v, name in [(216, 20, 2, "A"), (246, 16, 4, "B")]:
    x0 = fx - (TARGET - m) * 22
    tie.append(f'<path d="M110 {y + 12} H{fx}" stroke="{MID}" stroke-width="2" stroke-dasharray="6 5"/>')
    tie.append(txt(24, y + 4, f"{v} mph", 13, MUT, anchor="start"))
    tie.append(walk(car(fx - 14, y, name), [(t3 + 0.6, -(fx - 14 - x0) / 2), (t3 + 1.2, -(fx - 14 - x0) / 2)]))
rl.append(g("fade", t3 + 0.2, "".join(tie)))
rl.append(txt(180, 279, "both take 2 hours: 1 fleet", 14, LIME, cls="pop", d=t3 + 1.9))
figs["Rules"] = "\n".join(rl)

# ---------- 5 think first: each car alone ----------
c = 5
t_s = T(c, "S starts at mile nine")
t_far = T(c, "fifteen miles to go")
t_five = T(c, "five hours")
t_oth = T(c, "Now work out")
al = [txt(20, 22, "car", 13, MUT, anchor="start"), txt(172, 22, "miles left ÷ speed", 13, MUT), txt(340, 22, "alone", 13, MUT, anchor="end")]
al.append(window(f'<rect x="8" y="{36 + 3 * 46}" width="344" height="40" rx="8" fill="{MID}"/>', t_s))
for i, n in enumerate(CARS):
    y = 56 + 46 * i
    d_left = t_far if n == "S" else t_oth + 0.45 * [0, 1, 2, 3, 3][i]
    d_res = t_five if n == "S" else d_left + 0.25
    al.append(g("fade", 0.2 + 0.1 * i, car(30, y - 2, n) + txt(62, y + 3, f"mile {MILE[n]}", 13, LW, anchor="start")))
    al.append(code_txt(204, y + 4, f"{TARGET - MILE[n]} ÷ {MPH[n]}", 16, LW, cls="fade", d=d_left))
    al.append(code_txt(340, y + 4, f"{HRS[n]} h", 17, LIME, anchor="end", cls="pop", d=d_res))
figs["AloneHours"] = "\n".join(al)

# ---------- 6 think first: faster behind ----------
c = 6
t_t = T(c, "T drives four")
t_s = T(c, "S, just ahead")
t_gain = T(c, "So T gains")
t_gap = T(c, "nine miles apart")
t_end = T(c, "the road ends")
t_will = T(c, "Will T reach")
x_t, x_s, y = rx(MILE["T"]), rx(MILE["S"]), 120
fb = [f'<rect x="16" y="{y + 12}" width="328" height="3" rx="1.5" fill="{MID}"/>', finish(rx(TARGET), 70, y + 13, cls="fade", d=t_end),
      g("fade", 0.3, car(x_t, y, "T")), g("fade", 0.3, car(x_s, y, "S")),
      txt(x_t + 8, y - 24, "4 mph", 15, LIME, cls="fade", d=t_t), txt(x_s, y - 24, "3 mph", 15, LW, cls="fade", d=t_s),
      g("fade", t_gain, f'<path d="M{x_t + 18} {y} h34" stroke="{LIME}" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M{x_t + 46} {y - 6} l8 6 l-8 6" stroke="{LIME}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'),
      txt(180, 196, "gains 1 mile every hour", 15, LIME, cls="fade", d=t_gain + 0.3),
      g("fade", t_gap, f'<path d="M{x_t} {y + 24} v8 H{x_s} v-8" fill="none" stroke="{LW}" stroke-width="2"/>' + txt((x_t + x_s) / 2, y + 50, "9 miles", 13, LW)),
      g("fade", t_end + 0.2, f'<path d="M{x_s} {y + 24} v8 H{rx(TARGET)} v-8" fill="none" stroke="{MUT}" stroke-width="2"/>' + txt((x_s + rx(TARGET)) / 2, y + 50, "S has 15 left", 13, MUT)),
      g("pop", t_will, f'<circle cx="180" cy="228" r="22" fill="{P}" stroke="{LW}" stroke-width="2"/>' + txt(180, 237, "?", 26, LW)),
      caption("Does T get there in time?", t_will + 0.3, color=LW)]
figs["FasterBehind"] = "\n".join(fb)

# ---------- 8 the obvious way: ask every car ahead ----------
c = 8
t_read = T(c, "Read every car ahead")
t_as = T(c, "as long as you")
t_none = T(c, "If none does")
t_qr = T(c, "Q and R get")
t_s8 = T(c, "S and T need")
times = {"P": max(t_none + 0.3, t_as + 0.8), "Q": t_qr, "R": t_qr + 1.0, "S": t_s8, "T": t_s8 + 1.0}
ROAD_Y = 70
aa = [road(ROAD_Y, hours=True)]
# first, show the looking: from the last car to every car ahead of it
for k, n in enumerate("PQRS"):
    aa.append(window(f'<path d="M{rx(MILE["T"]):g} {ROAD_Y + 18} Q{(rx(MILE["T"]) + rx(MILE[n])) / 2:g} {ROAD_Y + 30 + 9 * (3 - k)} {rx(MILE[n]):g} {ROAD_Y + 18}" fill="none" stroke="{LW}" stroke-width="1.8" stroke-dasharray="5 4"/>',
                     t_read + 0.25 * (3 - k), times["P"] - 0.1))
aa += [txt(20, 140, "car", 12, MUT, anchor="start"), txt(92, 140, "needs", 12, MUT), txt(184, 140, "longest ahead", 12, MUT), txt(294, 140, "result", 12, MUT)]
order = list(CARS)
for i, n in enumerate(order):
    y = 162 + 25 * i
    t = times[n]
    ahead = max([HRS[m] for m in CARS[:i]], default=None)
    lead = ahead is None or HRS[n] > ahead
    nxt = times[order[i + 1]] if i < 4 else None
    aa.append(window(ring(rx(MILE[n]), ROAD_Y), t, nxt))
    aa.append(window(f'<rect x="8" y="{y - 17}" width="344" height="24" rx="6" fill="{P}"/>', t))
    aa.append(txt(28, y, n, 14, LW, cls="fade", d=t))
    aa.append(code_txt(92, y, f"{HRS[n]} h", 14, LW, cls="fade", d=t))
    aa.append(code_txt(184, y, "nobody" if ahead is None else f"{ahead} h", 14, MUT, cls="fade", d=t + 0.2))
    aa.append(txt(294, y, "new fleet" if lead else "stuck", 14, LIME if lead else CORAL, cls="pop", d=t + 0.4))
figs["AskAhead"] = "\n".join(aa)

# ---------- 9 the obvious way: the same numbers again ----------
c = 9
rows = [T(c, "Q reads one"), T(c, "R reads two"), T(c, "S reads three"), T(c, "T reads all")]
t_same = T(c, "mostly the same")
t_loops = T(c, "Written as two loops")
t_ten = T(c, "ten billion")
ra = [txt(180, 22, "hours read by each car", 13, MUT, cls="fade", d=0.2)]
for k, n in enumerate("QRST"):
    y = 36 + 40 * k
    ra.append(g("fade", 0.3 + 0.1 * k, car(36, y + 14, n)))
    for j, m in enumerate(CARS[:k + 1]):
        x = 80 + 52 * j
        d = rows[k] + 0.18 * j
        ra.append(g("pop", d, f'<rect x="{x}" y="{y}" width="44" height="30" rx="6" fill="{LW}"/>' + code_txt(x + 22, y + 21, str(HRS[m]), 15, G)))
    # the repeated read of P's three hours
    if k:
        ra.append(g("fade", t_same + 0.15 * k, f'<rect x="78" y="{y - 2}" width="48" height="34" rx="7" fill="none" stroke="{CORAL}" stroke-width="3"/>'))
ra.append(txt(180, 214, "5 cars: 10 reads of a car ahead", 14, LW, cls="fade", d=t_loops))
ra.append(code_txt(180, 248, "100,000 × 100,000", 16, LW, cls="fade", d=t_loops + 0.6))
ra.append(code_txt(180, 278, "= 10,000,000,000 checks", 16, CORAL, cls="fade", d=t_ten))
figs["ReadAgain"] = "\n".join(ra)

# ---------- 10 the key idea ----------
c = 10
t_sort = T(c, "Sort the cars")
t_keep = T(c, "Keep one arrival")
t_next = T(c, "The next car")
t_pat = T(c, "This is the monotonic")
ki = [road(64, d_cars=t_sort),
      g("draw", t_sort + 0.8, f'<path pathLength="1" d="M286 30 H40" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'),
      g("fade", t_sort + 1.3, f'<path d="M48 23 L36 30 L48 37" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'),
      txt(180, 20, "handle cars from the finish back", 13, LIME, cls="fade", d=t_sort + 0.8),
      g("fade", t_keep, f'<path d="M110 108 V252 H250 V108" fill="none" stroke="{MUT}" stroke-width="3" stroke-linejoin="round"/>')]
for k, lab in enumerate(["front fleet", "next fleet", "newest fleet"]):
    y = 212 - 38 * k
    ki.append(g("drop", t_keep + 0.4 + 0.5 * k, g("fade", t_keep + 0.4 + 0.5 * k, f'<rect x="120" y="{y}" width="120" height="32" rx="7" fill="{LW}"/>' + txt(180, y + 21, lab, 14, G))))
ki.append(g("fade", t_next, f'<rect x="117" y="133" width="126" height="38" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>'
            + txt(258, 149, "only the", 13, LIME, anchor="start") + txt(258, 166, "top is read", 13, LIME, anchor="start")))
ki.append(txt(96, 186, "one time", 13, MUT, anchor="end", cls="fade", d=t_keep + 0.4))
ki.append(txt(96, 203, "per fleet", 13, MUT, anchor="end", cls="fade", d=t_keep + 0.4))
ki.append(caption("Monotonic stack: the times only rise.", t_pat, y=282))
figs["KeyIdea"] = "\n".join(ki)

# ---------- 11 why: position against time ----------
c = 11
t_chart = T(c, "Here is every drive")
t_q = T(c, "Q meets")
t_r = T(c, "Then R does")
t_noth = T(c, "Nothing behind")
t_so = T(c, "So this fleet")


def tx(hr):
    return 52 + 47 * hr


def my(m):
    return 232 - 8 * m


def line(pts, d, color, w=3, pl=True):
    path = "M" + " L".join(f"{tx(a):.1f} {my(b):.1f}" for a, b in pts)
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


tl = [g("fade", 0.2, f'<path d="M{tx(0)} {my(TARGET) - 14} V{my(0)} H{tx(6) + 8}" fill="none" stroke="{MID}" stroke-width="2"/>'
        + "".join(txt(tx(k), my(0) + 17, f"{k}h", 12, MUT) for k in range(7))
        + f'<path d="M{tx(0)} {my(TARGET)} H{tx(6) + 8}" stroke="{WHITE}" stroke-width="2" stroke-dasharray="6 4"/>'
        + txt(tx(6) + 8, my(TARGET) - 7, "finish", 12, LW, anchor="end")
        + txt(14, 20, "mile", 12, MUT, anchor="start"))]
for n in CARS:
    tl.append(txt(tx(0) - 10, my(MILE[n]) + 4, n, 13, LW, cls="fade", d=t_chart))
    tl.append(g("fade", t_chart, f'<circle cx="{tx(0)}" cy="{my(MILE[n])}" r="4" fill="{LW}"/>'))
tl.append(line([(0, 18), (3, 24)], t_chart + 0.4, LIME, 4))
# Q and R: their own drive until the catch, then P's line
tl.append(line([(0, 16), (1 / 3, 18 + 2 / 3)], t_q, LW))
tl.append(g("pop", t_q + 0.6, f'<circle cx="{tx(1 / 3):.1f}" cy="{my(18 + 2 / 3):.1f}" r="6" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
tl.append(line([(0, 12), (1.5, 21)], t_r, LW))
tl.append(g("pop", t_r + 0.6, f'<circle cx="{tx(1.5):.1f}" cy="{my(21):.1f}" r="6" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
tl.append(line([(0, 9), (5, 24)], t_noth, MUT))
tl.append(line([(0, 0), (6, 24)], t_noth + 0.3, MUT))
tl.append(g("fade", t_so, f'<path d="M{tx(3)} {my(24) - 4} V{my(0)}" stroke="{LIME}" stroke-width="2" stroke-dasharray="4 4"/>'))
tl.append(txt(tx(3), my(24) - 9, "P, Q, R: 3h", 14, LIME, cls="pop", d=t_so + 0.3))
tl.append(txt(tx(5), my(24) + 18, "S", 13, MUT, cls="fade", d=t_noth + 0.6))
tl.append(txt(tx(6) - 2, my(24) + 18, "T", 13, MUT, cls="fade", d=t_noth + 0.9))
tl.append(caption("Lines that meet travel on together.", t_so + 0.8, y=284, color=LW, fs=14))
figs["TimeLines"] = "\n".join(tl)

# ---------- 12 why: only the fleet just ahead ----------
c = 12
t_back = T(c, "each new fleet")
t_newest = T(c, "So the newest time")
t_nomore = T(c, "A car that needs no more")
t_join = T(c, "joins it")
t_more = T(c, "A car that needs more")
t_start = T(c, "starts a new fleet")


def hx(hr):
    return 26 + 44 * hr


AY = 170
fo = [g("fade", 0.2, f'<path d="M{hx(0)} {AY} H{hx(7)}" stroke="{MUT}" stroke-width="2"/>'
        + "".join(f'<path d="M{hx(k)} {AY - 4} v8" stroke="{MUT}" stroke-width="2"/>' + txt(hx(k), AY + 22, f"{k}h", 12, MUT) for k in range(8))),
      txt(180, 22, "hours to the finish", 13, MUT, cls="fade", d=0.2)]
flag = (f'<path d="M{hx(3)} {AY} V70" stroke="{LW}" stroke-width="3"/>' + f'<rect x="{hx(3) - 40}" y="44" width="80" height="28" rx="7" fill="{LW}"/>'
        + txt(hx(3), 63, "fleet: 3h", 13, G))
fo.append(g("fade", t_newest, flag))
fo.append(window(f'<rect x="{hx(0)}" y="{AY - 14}" width="{hx(3) - hx(0)}" height="10" rx="3" fill="{LIME}"/>' + txt(hx(1.5), AY - 22, "joins", 14, LIME), t_nomore, t_start + 0.5))
fo.append(window(f'<rect x="{hx(3) + 2}" y="{AY - 14}" width="{hx(7) - hx(3) - 2}" height="10" rx="3" fill="{CORAL}"/>' + txt(hx(6), AY - 22, "new fleet", 14, CORAL), t_more, t_start + 0.5))
# a two hour car joins, a five hour car starts the next fleet
fo.append(g("fade", t_join - 0.4, g("drop", t_join - 0.4, car(hx(2), 212, "Q") )))
fo.append(txt(hx(2), 244, "needs 2h", 13, LW, cls="fade", d=t_join - 0.4))
fo.append(txt(hx(2), 262, "joins", 14, LIME, cls="pop", d=t_join + 0.2))
fo.append(g("fade", t_more + 0.3, g("drop", t_more + 0.3, car(hx(5), 212, "S"))))
fo.append(txt(hx(5), 244, "needs 5h", 13, LW, cls="fade", d=t_more + 0.3))
fo.append(txt(hx(5), 262, "new fleet", 14, CORAL, cls="pop", d=t_start))
fo.append(g("fade", t_start + 0.7, f'<path d="M{hx(5)} {AY} V70" stroke="{LW}" stroke-width="3"/><rect x="{hx(5) - 40}" y="44" width="80" height="28" rx="7" fill="{LW}"/>' + txt(hx(5), 63, "fleet: 5h", 13, G)))
fo.append(caption("Always compare with the newest fleet.", t_start + 1.0, y=288, fs=14))
figs["FleetOnly"] = "\n".join(fo)

# ---------- 13 the walk: sort ----------
c = 13
t_in = T(c, "The input comes")
t_sortb = T(c, "Sort by starting mile")
t_now = T(c, "Now the order")
t_each = T(c, "Each car is handled")
slot = lambda k: 8 + 70 * k
so = [swap_text(180, 30, ["input order", "nearest the finish first"], [0.2, t_sortb], fs=15, fill=LIME)]
for k, n in enumerate(CARS):
    x = slot(k)
    body = (f'<rect x="{x}" y="56" width="64" height="106" rx="10" fill="{P}" stroke="{MID}" stroke-width="2"/>'
            + car(x + 32, 82, n) + txt(x + 32, 117, "mile", 12, MUT) + code_txt(x + 32, 135, str(MILE[n]), 17, LIME)
            + txt(x + 32, 154, f"{MPH[n]} mph", 12, LW))
    d = t_in + 0.45 * INPUT.index(n)
    so.append(g("fade", min(d, 0.3 + 0.1 * INPUT.index(n)), g("move", t_sortb + 0.4, body, f";--dx:{slot(INPUT.index(n)) - x}px")))
    so.append(code_txt(x + 32, 204, f"{HRS[n]} h", 17, LW, cls="pop", d=t_each + 0.18 * k))
so.append(txt(180, 232, "hours alone, in this order", 13, MUT, cls="fade", d=t_each))
so.append(g("draw", t_each + 0.3, f'<path pathLength="1" d="M20 254 H336" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round"/>'))
so.append(g("fade", t_each + 0.8, f'<path d="M328 248 L340 254 L328 260" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'))
so.append(caption("Walk this way, one car at a time.", t_each + 0.8, y=286, color=LW, fs=14))
figs["SortFirst"] = "\n".join(so)


# ---------- 14, 15 the walk: the stack ----------
def stack_frame():
    return (f'<path d="M24 132 V262 H128 V132" fill="none" stroke="{MUT}" stroke-width="3" stroke-linejoin="round"/>'
            + txt(76, 284, "stack of fleet times", 12, MUT))


def stack_item(k, v, d=None):
    y = 224 - 38 * k
    body = f'<rect x="34" y="{y}" width="84" height="32" rx="7" fill="{LW}"/>' + code_txt(76, y + 22, f"{v} h", 16, G)
    return g("fade", d, g("drop", d, body)) if d is not None else body


def pointer(name_from, hops_times, names, y):
    """A pointer under the road that starts under name_from and moves to each of names."""
    last = names[-1] if names else name_from
    seq = [name_from] + names
    hops = [(t, rx(MILE[seq[k]]) - rx(MILE[seq[k + 1]])) for k, t in enumerate(hops_times)]
    return walk(f'<path d="M{rx(MILE[last]):g} {y} l-8 12 h16 z" fill="{LIME}"/>', hops)


def fleet_bar(first, last, y, label, color, d):
    x0, x1 = rx(MILE[last]) - 11, rx(MILE[first]) + 11
    return (f'<rect class="grow" style="--d:{d:.2f}s" x="{x0:g}" y="{y}" width="{x1 - x0:g}" height="5" rx="2.5" fill="{color}"/>'
            + txt((x0 + x1) / 2, y + 20, label, 13, color, cls="fade", d=d + 0.2))


WY = 52
c = 14
t_p = T(c, "P needs")
t_push = T(c, "push three")
t_qn = T(c, "Q needs")
t_qj = T(c, "so Q joins")
t_rn = T(c, "R needs")
t_rj = T(c, "so R joins")
wj = [road(WY, hours=True), stack_frame(),
      window(car(rx(MILE["P"]), WY, "P", LIME), t_push),
      window(car(rx(MILE["Q"]), WY, "Q", LIME), t_qj),
      window(car(rx(MILE["R"]), WY, "R", LIME), t_rj),
      g("fade", t_p - 0.2 if t_p > 0.3 else 0.1, pointer("P", [t_qn - 0.2, t_rn - 0.2], ["Q", "R"], WY + 20)),
      stack_item(0, 3, t_push),
      fleet_bar("P", "P", 92, "fleet 1", LIME, t_push + 0.2)]
# the fleet bar grows to take in Q and R
wj.append(window(f'<rect x="{rx(MILE["Q"]) - 11}" y="92" width="{rx(MILE["P"]) - rx(MILE["Q"]) + 22}" height="5" rx="2.5" fill="{LIME}"/>', t_qj + 0.2))
wj.append(window(f'<rect x="{rx(MILE["R"]) - 11}" y="92" width="{rx(MILE["P"]) - rx(MILE["R"]) + 22}" height="5" rx="2.5" fill="{LIME}"/>', t_rj + 0.2))
for k, (lab, verdict, col, d1, d2) in enumerate([("P: stack is empty", "push 3", LIME, t_p, t_push),
                                                  ("Q: is 1 > 3 ?", "no, Q joins", CORAL, t_qn, t_qj),
                                                  ("R: is 2 > 3 ?", "no, R joins", CORAL, t_rn, t_rj)]):
    end = [t_qn, t_rn, None][k]
    body = code_txt(246, 172, lab, 15, LW) + g("pop", d2, txt(246, 204, verdict, 17, col))
    wj.append(window(body, d1, end))
figs["WalkJoin"] = "\n".join(wj)

c = 15
t_sn = T(c, "S needs five")
t_p5 = T(c, "push five")
t_tn = T(c, "T needs six")
t_p6 = T(c, "push six")
t_each = T(c, "Each time on the stack")
t_three = T(c, "There are three")
t_ans = T(c, "the answer is three")
wn = [road(WY, hours=True, fills={"P": LIME, "Q": LIME, "R": LIME}), stack_frame(), stack_item(0, 3),
      f'<rect x="{rx(MILE["R"]) - 11}" y="92" width="{rx(MILE["P"]) - rx(MILE["R"]) + 22}" height="5" rx="2.5" fill="{LIME}"/>',
      txt((rx(MILE["R"]) + rx(MILE["P"])) / 2, 112, "fleet 1", 13, LIME),
      window(car(rx(MILE["S"]), WY, "S", WHITE), t_p5),
      window(car(rx(MILE["T"]), WY, "T", MUT), t_p6),
      pointer("R", [t_sn - 0.2, t_tn - 0.2], ["S", "T"], WY + 20),
      stack_item(1, 5, t_p5), stack_item(2, 6, t_p6),
      fleet_bar("S", "S", 92, "fleet 2", WHITE, t_p5 + 0.2),
      fleet_bar("T", "T", 92, "fleet 3", MUT, t_p6 + 0.2)]
for lab, verdict, d1, d2, end in [("S: is 5 > 3 ?", "yes, push 5", t_sn, t_p5, t_tn), ("T: is 6 > 5 ?", "yes, push 6", t_tn, t_p6, t_each)]:
    wn.append(window(code_txt(246, 172, lab, 15, LW) + g("pop", d2, txt(246, 204, verdict, 17, LIME)), d1, end))
for k in range(3):
    wn.append(g("fade", t_each + 0.3 * k, f'<rect x="31" y="{221 - 38 * k}" width="90" height="38" rx="9" fill="none" stroke="{LIME}" stroke-width="3"/>'))
wn.append(txt(246, 172, "3 times on the stack", 15, LW, cls="fade", d=t_three))
wn.append(txt(246, 214, "answer 3", 24, LIME, cls="pop", d=t_ans))
figs["WalkNew"] = "\n".join(wn)

# ---------- 16 less memory ----------
c = 16
t_pop = T(c, "Nothing is ever popped")
t_var = T(c, "So one variable")
t_p = T(c, "P sets", default=3.0)
tq = T(c, "Q and R", default=5.0)
tr = T(c, "do not beat", default=6.0)
t5 = T(c, "S lifts", default=7.0)
t6 = T(c, "T lifts", default=9.0)
t_end = T(c, "the count ends", default=10.0)
assert t_p < tq < tr < t5 < t6 < t_end
on = [road(WY, hours=True)]
on.append(g("fade", t_p - 0.3, pointer("P", [tq - 0.15, tr - 0.15, t5 - 0.15, t6 - 0.15], ["Q", "R", "S", "T"], WY + 20)))
for x, lab in [(96, "longest"), (264, "fleets")]:
    on.append(g("fade", t_var, f'<rect x="{x - 68}" y="126" width="136" height="92" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>' + txt(x, 150, lab, 14, MUT)))
on.append(swap_text(96, 198, ["0", "3 h", "5 h", "6 h"], [t_var + 0.2, t_p + 0.4, t5 + 0.4, t6 + 0.4], fs=32, final_fill=LIME))
on.append(swap_text(264, 198, ["0", "1", "2", "3"], [t_var + 0.2, t_p + 0.9, t5 + 1.0, t6 + 0.9], fs=32, final_fill=LIME))
for n, t, end, msg, col in [("P", t_p, tq, "P: 3 > 0, new fleet", LIME), ("Q", tq, tr, "Q: 1 is not more than 3", MUT),
                            ("R", tr, t5, "R: 2 is not more than 3", MUT), ("S", t5, t6, "S: 5 > 3, new fleet", LIME),
                            ("T", t6, None, "T: 6 > 5, new fleet", LIME)]:
    on.append(window(txt(180, 248, msg, 15, col), t, end))
on.append(window(code_txt(180, 248, "no pops, no looking below", 15, LW), t_pop, t_p))
on.append(caption("answer 3", t_end, y=284, fs=18))
figs["OneNumber"] = "\n".join(on)

# ---------- 17 the code: stack ----------
c = 17
t_sort = T(c, "Sort the cars")
t_hours = T(c, "Work out the hours")
t_if = T(c, "If the stack")
t_push = T(c, "push its time")
t_size = T(c, "The size of")
stack_src = source_lines("fleets_stack")
assert len(stack_src) == 8
figs["CodeStack"] = "\n".join([
    code_window(stack_src, marks=[(t_sort, t_hours, (2, 3)), (t_hours, t_if, (4,)), (t_if, t_push, (5,)), (t_push, t_size, (6,)), (t_size, None, (7,))]),
    caption("reversed: nearest the finish comes first", t_sort + 0.8, y=266, color=MUT, fs=13),
])

# ---------- 18 the code: one number ----------
c = 18
t_swap = T(c, "Swap the stack")
t_when = T(c, "When a car needs")
t_add = T(c, "add one fleet")
t_strict = T(c, "Longer means")
count_src = source_lines("car_fleet")
assert len(count_src) == 9
figs["CodeCount"] = "\n".join([
    code_window(count_src, lh=23, marks=[(t_swap, t_when, (1,)), (t_when, t_add, (5,)), (t_add, t_strict, (6, 7)), (t_strict, None, (5,))]),
    caption("> not >=, so equal times join", t_strict + 0.3, y=278, fs=14),
])

# ---------- 19 the cost ----------
c = 19
t_ob = T(c, "the obvious way")
t_ten = T(c, "ten billion")
t_srt = T(c, "Sorting takes")
t_pass = T(c, "the pass visits")
t_one = T(c, "One variable saves")
t_list = T(c, "the sorted list")
WID = 328
sort_w = WID * 1.7e6 / 1e10
assert sort_w < 1
co = [txt(180, 22, "steps for 100,000 cars", 14, LW, cls="fade", d=0.2),
      txt(16, 52, "every pair", 13, MUT, anchor="start", cls="fade", d=t_ob),
      f'<rect class="grow" style="--d:{t_ob + 0.2:.2f}s" x="16" y="60" width="{WID}" height="22" rx="5" fill="{CORAL}"/>',
      txt(344, 102, "10,000,000,000 checks", 14, CORAL, anchor="end", cls="fade", d=t_ten),
      txt(16, 130, "sort, then one pass", 13, MUT, anchor="start", cls="fade", d=t_srt),
      f'<rect class="fade" style="--d:{t_srt + 0.2:.2f}s" x="16" y="138" width="1" height="22" fill="{LIME}"/>',
      txt(26, 154, "under 2,000,000 comparisons", 14, LIME, anchor="start", cls="fade", d=t_srt + 0.4),
      txt(26, 176, "+ 100,000 cars visited", 14, LIME, anchor="start", cls="fade", d=t_pass),
      txt(180, 202, "to scale: the green bar is under a pixel", 12, MUT, cls="fade", d=t_pass + 0.4),
      g("fade", t_one, f'<rect x="8" y="216" width="344" height="74" rx="10" fill="{P}"/>' + txt(24, 240, "extra memory", 13, MUT, anchor="start")),
      txt(24, 261, "stack: sorted list + stack", 14, LW, anchor="start", cls="fade", d=t_one + 0.3),
      txt(24, 281, "one variable: sorted list only", 14, LIME, anchor="start", cls="fade", d=t_list)]
figs["Cost"] = "\n".join(co)

# ---------- 20 watch out: the neighbour ----------
c = 20
t_bug = T(c, "A common bug")
t_rq = T(c, "R needs two")
t_calls = T(c, "calls R a new")
t_but = T(c, "But Q is stuck")
t_arr = T(c, "arrives after three")
t_cnt = T(c, "The bug counts")
t_not = T(c, "not three")
WY = 74
mx = (rx(MILE["R"]) + rx(MILE["Q"])) / 2
wo = [road(WY, hours=True), txt(180, 24, "the bug: compare with the next car only", 14, CORAL, cls="fade", d=t_bug),
      g("fade", t_rq, ring(rx(MILE["R"]), WY, CORAL) + ring(rx(MILE["Q"]), WY, CORAL)),
      g("draw", t_rq + 0.4, f'<path pathLength="1" d="M{rx(MILE["R"]):g} {WY + 20} Q{mx:g} {WY + 52} {rx(MILE["Q"]):g} {WY + 20}" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'),
      code_txt(mx, WY + 68, "2 > 1", 17, CORAL, cls="fade", d=t_rq + 0.8),
      txt(mx, WY + 90, "“new fleet” ✗", 14, CORAL, cls="pop", d=t_calls),
      g("draw", t_but, f'<path pathLength="1" d="M{rx(MILE["Q"]) + 6:g} {WY + 20} Q{(rx(MILE["Q"]) + rx(MILE["P"])) / 2 + 3:g} {WY + 40} {rx(MILE["P"]):g} {WY + 20}" fill="none" stroke="{LIME}" stroke-width="2.5"/>'),
      txt(rx(MILE["P"]) + 8, WY + 54, "Q really", 13, LIME, anchor="start", cls="fade", d=t_but + 0.3),
      txt(rx(MILE["P"]) + 8, WY + 72, "takes 3h", 13, LIME, anchor="start", cls="fade", d=t_arr)]
wo.append(g("fade", t_cnt, f'<rect x="28" y="190" width="146" height="62" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + txt(101, 212, "bug", 13, MUT) + code_txt(101, 240, "4 fleets", 19, CORAL)))
wo.append(g("fade", t_not, f'<rect x="186" y="190" width="146" height="62" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + txt(259, 212, "right", 13, MUT) + code_txt(259, 240, "3 fleets", 19, LIME)))
wo.append(caption("Compare with the fleet's time.", t_not + 0.5, y=282))
figs["WatchOut"] = "\n".join(wo)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures")
