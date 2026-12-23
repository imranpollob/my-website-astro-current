"""Generate the sd-estimates short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/sd-estimates/figures.py src/components/shorts/figures/sd-estimates
Every number comes from sims/_facts.py (checked by scripts/lang/check.py through the sims). Animation
timings come from the narration's word timings in public/shorts/sd-estimates/audio/manifest.json;
without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-estimates"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts as F  # noqa: E402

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
    if not CARDS or len(CARDS) < card:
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


def cap(s, d, y=284, color=LIME, fs=15):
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


def num(n):
    return f"{n:,.0f}"


def span(sec):
    """A scaled time in plain words."""
    if sec < 60:
        return f"{sec:g} second" + ("" if sec == 1 else "s")
    if sec < 3600:
        return f"{sec / 60:.0f} minutes"
    if sec < 86400:
        h, m = divmod(round(sec / 60), 60)
        return f"{h} h {m} min"
    return f"{sec / 86400:.0f} days"


AVG, PEAK = F.AVG, F.PEAK
AVG_R = round(F.AVG, -2)       # 2,300
PEAK_R = round(F.PEAK, -3)     # 7,000
assert AVG_R == 2300 and PEAK_R == 7000

figs = {}

# ---------- 1 cover: a calculator ----------
figs["Cover"] = join(
    g("up", 0.2, rect(36, 20, 288, 170, P, 14, LW)
      + txt(56, 54, f"{num(F.USERS)} users × {F.ACTIONS}", 15, LW, "start", code=True)
      + txt(56, 84, f"÷ {num(F.DAY_S)} seconds", 15, LW, "start", code=True)
      + line("M56 100 H304", MID, 2)
      + txt(304, 150, f"≈ {num(AVG_R)} / s", 32, LIME, "end", weight=600)),
    g("fade", 0.9, "".join(rect(48 + c * 66, 206 + r * 24, 54, 18, MID, 6) for r in range(3) for c in range(4))),
    cap("Estimate first. Draw second.", 1.3, y=288),
)

# ---------- 2 the question: one database or fifty ----------
t_ppl, t_small, t_big, t_dec = T(2, "ten million people", 0.5), T(2, "too small", 5.5), T(2, "too big", 8.0), T(2, "how do you decide", 10.5)
GRID = "".join(rect(196 + (i % 10) * 14, 104 + (i // 10) * 14, 10, 10, MID, 3) for i in range(50))
GRID_C = "".join(rect(196 + (i % 10) * 14, 104 + (i // 10) * 14, 10, 10, CORAL, 3) for i in range(50))
figs["SizeQuestion"] = join(
    g("up", t_ppl, txt(180, 38, f"{num(F.USERS)} people", 22, LIME, weight=600)),
    g("fade", t_ppl + 0.4, line("M180 52 V80 M130 80 H230 M130 80 V96 M230 80 V96", MID, 3)),
    g("up", t_ppl + 0.6, rect(24, 100, 120, 60, P, 10, LW) + txt(84, 128, "one", 15, LW, weight=600) + txt(84, 148, "database", 15, LW, weight=600)),
    g("fade", t_ppl + 0.8, GRID),
    g("out", t_big, g("fade", t_ppl + 0.8, txt(266, 190, "fifty", 15, LW, weight=600))),
    g("fade", t_small, g("shake", t_small, rect(24, 100, 120, 60, CORAL, 10) + txt(84, 124, "falls over", 15, INK, weight=600) + txt(84, 146, "at noon", 15, INK, weight=600))),
    g("fade", t_big, GRID_C + txt(266, 190, "you pay for fifty", 15, CORAL, weight=600)),
    g("pop", t_dec, circle(180, 220, 22, LIME) + txt(180, 230, "?", 28, G, weight=600)),
    cap("how big is big enough?", t_dec + 0.5, y=280),
)

# ---------- 4 turn a day into seconds ----------
t_users, t_acts, t_day, t_secs, t_avg = (T(4, "Ten million users", 0.4), T(4, "twenty actions", 1.8), T(4, "two hundred million", 4.0),
                                          T(4, "eighty six thousand", 6.5), T(4, "about two thousand", 9.5))
ROWS = [(t_users, "users", num(F.USERS), LW), (t_acts, "× actions a day", str(F.ACTIONS), LW), (t_day, "= actions a day", num(F.PER_DAY), LIME),
        (t_secs, "÷ seconds in a day", num(F.DAY_S), LW)]
parts = []
for i, (t, lab, val, col) in enumerate(ROWS):
    y = 50 + i * 44
    parts.append(g("up", t, txt(24, y, lab, 15, MUT, "start") + txt(336, y, val, 22, col, "end", weight=600)))
    if i == 2:
        parts.append(g("fade", t, line(f"M24 {y - 28} H336", MID, 2)))
parts += [
    g("fade", t_secs + 0.6, txt(336, 50 + 3 * 44 + 20, "24 × 60 × 60", 13, MUT, "end", code=True)),
    g("fade", t_avg - 0.3, line("M24 236 H336", LW, 2.5)),
    g("pop", t_avg, rect(24, 244, 312, 40, LIME, 10) + txt(36, 271, "≈ per second", 15, G, "start", weight=600)
      + txt(324, 273, f"{num(AVG_R)}", 26, G, "end", weight=600)),
]
figs["DayToSeconds"] = join(*parts)

# ---------- 5 plan for the busy hour ----------
t_flat, t_x3, t_seven, t_size, t_six = (T(5, "not flat", 0.4), T(5, "three times the average", 3.0), T(5, "seven thousand", 6.5),
                                        T(5, "Size for the average", 8.0), T(5, "six hours", 11.5))
X0, PITCH, BW, BASE, SC = 20, 13, 11, 150, 38
bars = []
for i, h in enumerate(F.HOURS):
    hh = h * SC
    bars.append(g("fade", t_flat + 0.04 * i, rect(X0 + i * PITCH, BASE - hh, BW, hh, LW if h < 3 else LIME, 2)))
PEAK_I = F.HOURS.index(max(F.HOURS))
px = X0 + PEAK_I * PITCH + BW / 2
ylev = BASE - SC
over = "".join(rect(X0 + i * PITCH, BASE - h * SC, BW, (h - 1) * SC, CORAL, 2) for i, h in enumerate(F.HOURS) if h > 1)
b1 = F.backlog(1.0)
BB, BS = 252, 10
pts = " ".join(f"{'M' if i == 0 else 'L'}{X0 + i * PITCH + BW / 2:g} {BB - BS * q:g}" for i, q in enumerate(b1))
qmax = max(b1)
qi = b1.index(qmax)
figs["BusyHour"] = join(
    "".join(bars),
    g("fade", t_flat, txt(X0, 166, "0", 12, MUT, "start") + txt(X0 + 12 * PITCH, 166, "12", 12, MUT) + txt(X0 + 24 * PITCH - 2, 166, "24 hours", 12, MUT, "end")),
    drawn(f"M{X0 - 4} {ylev} H{X0 + 24 * PITCH}", t_x3 - 0.3, LIME, 2),
    g("fade", t_x3 - 0.3, txt(X0 + 2, ylev - 6, "average", 12, LIME, "start", weight=600)),
    g("pop", t_x3 + 0.2, txt(px + 22, BASE - 3 * SC + 14, "× 3", 18, LIME, "start", weight=600)),
    g("fade", t_seven, txt(336, 34, f"≈ {num(PEAK_R)} / s", 18, LIME, "end", weight=600)),
    g("fade", t_size, over + txt(X0, 206, "no room to catch up", 12, CORAL, "start")),
    g("fade", t_size + 0.5, line(f"M{X0 - 4} {BB} H{X0 + 24 * PITCH}", MID, 2) + txt(X0, BB + 16, "work waiting", 12, MUT, "start")),
    drawn(pts, t_size + 0.8, CORAL, 3),
    g("pop", t_six, txt(X0 + qi * PITCH + BW / 2 - 6, BB - BS * qmax - 8, f"≈ {round(qmax):.0f} hours", 14, CORAL, "end", weight=600)),
    cap("size for the peak", t_six + 1.0, y=288),
)

# ---------- 6 round to powers of ten ----------
t_call, t_div, t_exact, t_same, t_far = T(6, "call a day", 1.6), T(6, "Two hundred million over", 4.0), T(6, "The exact answer", 7.5), T(6, "same design", 11.0), T(6, "thousand times off", 13.0)
LX0, LX1 = 24, 336


def lx(v):
    return LX0 + (math.log10(v) - 2) / 5 * (LX1 - LX0)


ticks = ""
for k, lab in zip(range(2, 8), ["100", "1k", "10k", "100k", "1M", "10M"]):
    x = lx(10 ** k)
    ticks += line(f"M{x:g} 218 V228", MUT, 2) + txt(x, 246, lab, 12, MUT)
figs["RoundTen"] = join(
    g("up", 0.2, txt(24, 34, "a day lasts", 15, MUT, "start") + txt(336, 34, f"{num(F.DAY_S)} s", 20, LW, "end", weight=600)),
    g("fade", t_call, line("M24 46 H336", MID, 2) + g("up", t_call, txt(24, 74, "call it", 15, MUT, "start") + txt(336, 74, f"≈ {num(F.ROUND_DAY_S)} s", 22, LIME, "end", weight=600))),
    g("up", t_div, txt(24, 114, f"{num(F.PER_DAY)} ÷ {num(F.ROUND_DAY_S)}", 15, LW, "start", code=True) + txt(336, 114, f"≈ {num(F.ROUND_AVG)} / s", 22, LIME, "end", weight=600)),
    g("up", t_exact, txt(24, 154, "exact", 15, MUT, "start") + txt(336, 154, f"{num(F.AVG)} / s", 22, LW, "end", weight=600)),
    line(f"M{LX0} 223 H{LX1}", LW, 3),
    ticks,
    g("pop", t_exact, circle(lx(F.AVG), 223, 7, LW)),
    g("pop", t_exact - 0.2, circle(lx(F.ROUND_AVG), 223, 7, LIME)),
    g("fade", t_same, rect(lx(F.ROUND_AVG) - 13, 210, 36, 26, "none", 9, LIME, 2) + txt(lx(F.ROUND_AVG) + 5, 202, "same design", 13, LIME, weight=600)),
    g("pop", t_far, circle(lx(F.AVG * 1000), 223, 7, CORAL) + txt(lx(F.AVG * 1000) - 6, 205, "1,000 times off", 13, CORAL, "end", weight=600)),
    txt(180, 270, "each tick is ten times the last", 12, MUT),
)

# ---------- 7 count the bytes ----------
t_row, t_rows, t_gb, t_year, t_five = T(7, "two hundred bytes", 1.8), T(7, "ten million rows", 3.8), T(7, "two gigabytes", 5.5), T(7, "seven hundred thirty", 8.0), T(7, "Five years", 10.0)
DX, DY, DW, DH = 214, 36, 120, 220          # a 4 TB disk: 55 px per terabyte
SCT = DH / F.DISK_TB
yr_h = F.YEAR_BYTES / 1e12 * SCT
blocks = ""
for n in range(5):
    y = DY + DH - (n + 1) * yr_h
    t = t_year + 0.2 + (t_five - t_year - 0.4) * n / 4 if n else t_year
    blocks += g("fade", t, g("drop", t, rect(DX + 6, y + 1, DW - 12, yr_h - 2, LW if n < 4 else LIME, 4)
                             + txt(DX + DW / 2, y + yr_h / 2 + 5, f"year {n + 1}: {F.YEAR_BYTES * (n + 1) / 1e12:.2f} TB", 13, G, weight=600)))
cells = ["id", "from", "to", "amount", "time"]
row = "".join(rect(16 + i * 38, 50, 34, 24, MID, 4) for i in range(5)) + txt(16, 92, "id · from · to · amount · time", 12, MUT, "start")
figs["ByteCount"] = join(
    g("up", t_row, txt(16, 40, "one payment row", 13, MUT, "start") + row + txt(16, 114, f"{F.ROW_BYTES} bytes", 16, LIME, "start", weight=600)),
    g("up", t_rows, txt(16, 138, f"× {num(F.WRITES_DAY)} rows a day", 14, LW, "start")),
    g("up", t_gb, txt(16, 166, f"= {F.DAY_BYTES / 1e9:.0f} GB a day", 18, LIME, "start", weight=600)),
    g("up", t_year, txt(16, 200, "× 365 days", 14, LW, "start") + txt(16, 228, f"≈ {round(F.YEAR_GB):.0f} GB a year", 18, LIME, "start", weight=600)),
    g("fade", t_row, rect(DX, DY, DW, DH, P, 8, MID, 2, True) + txt(DX + DW / 2, DY - 8, "one 4 TB disk", 13, MUT)),
    blocks,
    cap("made-up numbers for the example", t_five + 1.0, y=282, color=MUT, fs=13),
)

# ---------- 8 the latency ladder ----------
names = ["Memory read", "Solid state drive read", "Datacenter round trip", "Ocean round trip"]
reals = ["100 ns", "150 µs", "500 µs", "150 ms"]
scaled = [F.SCALED[i][1] for i in (1, 2, 3, 4)]
cues = [T(8, "one memory read", 1.2), T(8, "solid state drive", 3.2), T(8, "round trip inside", 5.0), T(8, "across an ocean", 7.0)]
parts = []
for i, (nm, rl, sc, t) in enumerate(zip(names, reals, scaled, cues)):
    y = 24 + i * 56
    w = 14 + 52 * math.log10(sc) if sc > 1 else 14
    parts.append(g("up", t, txt(16, y + 12, nm, 14, LW, "start", weight=600) + txt(16 + 8 * len(nm) + 14, y + 12, rl, 13, MUT, "start") + txt(344, y + 12, span(sc), 15, LIME, "end", weight=600)
                   + rect(16, y + 22, 328, 18, P, 9)))
    parts.append(g("grow", t + 0.2, rect(16, y + 22, w, 18, LIME if i < 3 else CORAL, 9)))
parts += [
    g("fade", cues[3] + 1.0, txt(180, 262, "bars grow by powers of ten, not evenly", 12, MUT)),
    cap("memory is one second", cues[3] + 1.5, y=284),
]
figs["LatencyLadder"] = join(*parts)

# ---------- 9 compare with one machine ----------
t_mach, t_net, t_wr, t_rd, t_sq = T(9, "Our example machine", 0.4), T(9, "eleven percent", 6.8), T(9, "Writes need", 9.0), T(9, "every read hit", 11.0), T(9, "reads are what", 14.0)
fill_w = 300 * F.NET_PCT / 100
sq = ""
for i in range(F.READ_DISKS):
    sq += g("pop", t_rd + 0.3 + 0.045 * i, rect(16 + (i % 7) * 17, 166 + (i // 7) * 17, 13, 13, CORAL, 3))
figs["OneMachine"] = join(
    g("up", t_mach, txt(16, 22, "64 GB memory · 1 Gbps network · disks at 200 / s", 12, MUT, "start")),
    g("up", t_net, txt(16, 52, "network at peak", 14, LW, "start", weight=600) + txt(344, 52, f"{F.NET_PCT:.0f}%", 16, LIME, "end", weight=600)
      + rect(16, 60, 300, 12, P, 6, MID)),
    g("grow", t_net + 0.3, rect(16, 60, fill_w, 12, LIME, 6)),
    g("fade", t_net + 1.0, tick(332, 66)),
    g("up", t_wr, txt(16, 100, "disks for writes", 14, LW, "start", weight=600) + txt(344, 100, str(F.WRITE_DISKS), 16, LIME, "end", weight=600)),
    "".join(g("pop", t_wr + 0.3 + 0.2 * i, rect(16 + i * 17, 110, 13, 13, LIME, 3)) for i in range(F.WRITE_DISKS)),
    g("fade", t_wr + 0.8, tick(332, 118)),
    g("up", t_rd, txt(16, 150, "disks if every read hit one", 14, LW, "start", weight=600) + txt(344, 150, str(F.READ_DISKS), 16, CORAL, "end", weight=600)),
    sq,
    g("fade", t_rd + 0.3 + 0.045 * F.READ_DISKS, cross(250, 224, 14, CORAL, 5)),
    cap("reads are the squeeze", t_sq, y=286),
)

# ---------- 10 the walk: one request's time ----------
t_tap, t_ocean, t_calls, t_each, t_total, t_mem, t_decides = (T(10, "Alice taps Pay", 0.4), T(10, "crosses the ocean", 3.0), T(10, "three database calls", 7.0),
                                                              T(10, "Each takes", 9.0), T(10, "The total", 12.5), T(10, "memory", 15.0), T(10, "decides the time", 18.0))
BX, BWID = 20, 320
oc_w = BWID * (F.OCEAN / 1e6) / F.WALK_MS
tail_w = BWID - oc_w
call_ms = (F.DC + F.SSD) / 1e6
rt_w = 60.0
disk_w = rt_w * F.SSD / F.DC
ZX = 50
zoom = ""
for i in range(F.CALLS):
    x = ZX + i * (rt_w + disk_w + 14)
    zoom += g("fade", t_each + 0.5 * i, rect(x, 134, rt_w, 30, LW, 4) + rect(x + rt_w, 134, disk_w, 30, CORAL, 4)
              + txt(x + (rt_w + disk_w) / 2, 184, f"{call_ms:.2f} ms", 12, LW))
zoom_disk = "".join(rect(ZX + i * (rt_w + disk_w + 14) + rt_w, 134, disk_w, 30, G, 4) for i in range(F.CALLS))
steps = [F.WALK_STEPS[0][1]]
for i in range(F.CALLS):
    steps.append(steps[-1] + call_ms)
figs["RequestWalk"] = join(
    g("up", t_tap, txt(BX, 30, "Alice taps Pay", 14, LW, "start", weight=600) + rect(BX, 40, BWID, 26, P, 8, MID)),
    g("grow", t_ocean, rect(BX, 40, oc_w, 26, CORAL, 8)),
    g("fade", t_ocean + 0.3, txt(BX + oc_w / 2, 58, f"ocean: {F.WALK_STEPS[0][1]:g} ms", 14, INK, weight=600)),
    g("fade", t_calls, rect(BX + oc_w, 40, tail_w, 26, LIME, 0)),
    g("fade", t_calls, line(f"M{BX + oc_w + tail_w / 2:g} 68 L{ZX} 124 M{BX + oc_w + tail_w / 2:g} 68 L{ZX + 3 * (rt_w + disk_w) + 28:g} 124", MUT, 2, True)),
    zoom,
    g("fade", t_each + 0.2, txt(180, 206, "zoom in: three calls, each a round trip + disk read", 12, MUT)),
    g("out", t_total, g("fade", t_ocean, txt(180, 252, f"{steps[0]:g} ms so far", 20, LW, weight=600))),
    g("fade", t_total, txt(180, 252, f"≈ {F.WALK_MS:.0f} ms in all", 20, LIME, weight=600)),
    g("fade", t_mem, zoom_disk + txt(180, 226, f"data in memory: saves {F.WALK_MS - F.WALK_CACHED_MS:.2f} ms", 13, LIME, weight=600)),
    cap(f"the ocean is {F.OCEAN_SHARE:.0f}% of the time", t_decides, y=284, color=CORAL),
)

# ---------- 11 watch out: bits and bytes ----------
t_bits, t_gbit, t_reply, t_mbs, t_fit, t_real, t_sci = (0.3, T(11, "One gigabit", 2.6), T(11, "Say each reply", 6.5), T(11, "Seven thousand", 8.5),
                                                         T(11, "looks smaller", 11.0), T(11, "five point six", 13.0), T(11, "scientific notation", 17.0))
need_mb = F.BIG_MBS * 8
link_mb = F.NET_GBPS * 1000
sc = 300 / need_mb
figs["UnitSlips"] = join(
    g("up", t_bits, "".join(rect(16 + i * 15, 18, 12, 12, LW, 3) for i in range(8)) + txt(144, 29, "= 1 byte = 8 bits", 14, LW, "start", weight=600)),
    g("up", t_gbit, txt(16, 62, f"1 Gbps = {F.NET_MBS:g} MB/s", 17, LIME, "start", weight=600)),
    g("up", t_reply, txt(16, 94, f"100 KB × {num(PEAK_R)} / s", 14, LW, "start", code=True)),
    g("up", t_mbs, txt(344, 94, f"≈ {num(F.BIG_MBS)} MB/s", 17, LW, "end", weight=600)),
    during(t_fit, t_real, txt(180, 126, f"{num(F.BIG_MBS)} < {num(link_mb)}: fits?", 15, MUT) + line("M120 134 H240", MUT, 2)),
    g("fade", t_real, txt(16, 138, "same unit first: × 8", 14, LW, "start", weight=600)),
    g("up", t_real, txt(16, 172, f"need {num(need_mb)} Mb/s", 14, CORAL, "start", weight=600)),
    g("grow", t_real + 0.3, rect(16, 180, need_mb * sc, 18, CORAL, 6)),
    g("up", t_real + 0.6, txt(16, 222, f"link {num(link_mb)} Mb/s", 14, LIME, "start", weight=600)),
    g("grow", t_real + 0.9, rect(16, 230, link_mb * sc, 18, LIME, 6)),
    g("pop", t_real + 1.4, txt(344, 247, f"{F.BIG_GBITS / F.NET_GBPS:.1f}× too much", 15, CORAL, "end", weight=600)),
    cap("convert to one unit, then compare", t_sci, y=284),
)

# ---------- 12 watch out: false precision ----------
t_dig, t_twenty, t_ten, t_forty, t_say = T(12, "false precision", 1.6), T(12, "twenty actions", 4.0), T(12, "to ten", 6.0), T(12, "forty", 8.5), T(12, "write down", 12.0)
SC12 = 220 / F.SENS[-1][1]
sens = dict(F.SENS)
SROWS = [(t_twenty, F.ACTIONS, LIME, 146), (t_ten, 10, LW, 188), (t_forty, 40, LW, 230)]
parts = [
    g("out", t_dig + 0.8, g("up", 0.2, txt(180, 62, f"{F.AVG:,.1f} / s", 34, LW, weight=600)) + g("fade", t_dig, line("M96 56 H264", CORAL, 3))),
    g("fade", t_dig + 1.2, txt(180, 62, f"≈ {num(AVG_R)} / s", 34, LIME, weight=600)),
    g("fade", t_twenty - 0.6, txt(16, 108, "actions a day per user", 14, MUT, "start")),
]
for t, a_, col, y in SROWS:
    v = sens[a_]
    parts.append(g("up", t, txt(16, y, str(a_), 17, LW, "start", weight=600) + rect(56, y - 16, 220, 22, P, 8)))
    parts.append(g("grow", t + 0.2, rect(56, y - 16, v * SC12, 22, col, 8)))
    parts.append(g("fade", t + 0.6, txt(344, y, num(v), 15, col, "end", weight=600)))
parts.append(cap("the assumptions move it, not the digits", t_say, y=282))
figs["FalseDigits"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body.replace("&#123;", "") and "}" not in body.replace("&#125;", ""), name
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(body + "\n")
print("wrote", ", ".join(sorted(figs)))
