"""Generate the sd-price-feed short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-price-feed/figures.py src/components/shorts/figures/sd-price-feed
Every price, count and rate comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py
checks against real runs. Animation timings come from the narration's word timings in
public/shorts/sd-price-feed/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-price-feed"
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


# ---------- checked numbers ----------
sys.path.insert(0, os.path.join(HERE, "sims"))
sys.dont_write_bytecode = True
import _facts  # noqa: E402
import _feed  # noqa: E402


def read(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


def one(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


AGG, FRZ, QRM, EST, PUB, TMO, WLK = (read(n) for n in ("aggregate", "frozen", "quorum", "estimates", "publish", "timeout", "walk"))
SNAP = dict(zip("ABCDE", one(AGG, r"snapshot A (\S+) B (\S+) C (\S+) D (\S+) E (\S+)")))
AVG = one(AGG, r"average ([\d.]+)")[0]
MED = one(AGG, r"median ([\d.]+)")[0]
VW = one(AGG, r"volume weighted ([\d.]+)")[0]
FVW = one(AGG, r"filtered volume weighted ([\d.]+)")[0]
QUOTED, RATE, DOLLARS = one(AGG, r"quoted ([\d.]+) usdt at ([\d.]+) is ([\d.]+) dollars")
COINS = int(one(EST, r"coins (\d+)")[0])
VENUES = int(one(EST, r"venues (\d+)")[0])
PERSEC = int(one(EST, r"per source per second (\d+)")[0])
INGEST = int(one(EST, r"ingest per second (\d+)")[0])
CLIENTS = int(one(EST, r"clients (\d+)")[0])
WATCH = int(one(EST, r"watching (\d+)")[0])
OUTRATE = int(one(EST, r"out per second (\d+)")[0])
ROWS = [re.fullmatch(r"t (\d+) true (\S+) no-timeout median (\S+) fresh (\d) with-timeout (\S+)", l) for l in FRZ]
ROWS = [(int(m[1]), float(m[2]), float(m[3]), int(m[4]), None if m[5] == "stale" else float(m[5])) for m in ROWS if m]
assert len(ROWS) == 8
TWO_A, TWO_B, TWO_MED, _ = one(QRM, r"two sources (\d+) and (\d+): median (\d+) average (\d+)")
MINSRC = int(one(QRM, r"minimum (\d+)")[0])
CALM = dict(zip("ABCDE", one(AGG, r"calm A (\S+) B (\S+) C (\S+) D (\S+) E (\S+)")))
CALM_AVG = one(AGG, r"calm average (\S+)")[0]
BEFORE = one(AGG, r"before (\S+)")[0]
SKIP_A, SKIP_B, NEW_TIME = one(AGG, r"skipped (\S+) (\S+) newest at (\S+)")
DATE, MILLIS = one(AGG, r"instant (\S+) is (\d+) ms")
CLOCK = DATE[11:19]
COPY_MED, COPY_TRUE = one(QRM, r"three of five copy one broken market: median (\S+) true (\S+)")
TICKS = int(one(PUB, r"ticks (\d+)")[0])
THR = [(a, int(b)) for a, b in (m.groups() for m in (re.fullmatch(r"threshold (\S+) percent: published (\d+) heartbeats \d+", l) for l in PUB) if m)]
assert len(THR) == 3
RULE_RATE = int(one(PUB, r"clients per second with the rule (\d+)")[0])
DROPS = [(int(a), int(b), int(c)) for a, b, c in (m.groups() for m in (re.fullmatch(r"timeout (\d+) s: false drops an hour without heartbeat (\d+) with (\d+)", l) for l in TMO) if m)]
assert len(DROPS) == 3
WPR = dict(zip("ABCDE", one(WLK, r"prices A (\S+) B (\S+) C (\S+) D (\S+) E (\S+)")))
WFRESH = one(WLK, r"fresh (\d+)")[0]
WMED = one(WLK, r"median (\S+)")[0]
WLAST, WMOVE, WTHR = one(WLK, r"last sent (\S+) moved (\S+) percent, threshold (\S+)")
assert float(THR[1][0]) == _facts.THRESHOLD_BP / 100


# ---------- helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def swap(t, old, new):
    """old is shown until t, then new."""
    return g("out", t, old) + g("fade", t + 0.35, new)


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


def arrow(x1, y1, x2, y2, color=LW, w=2.5):
    """A short straight arrow ending at (x2, y2)."""
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    h = [(x2 - 7 * math.cos(a - s), y2 - 7 * math.sin(a - s)) for s in (0.6, -0.6)]
    return line(f"M{x1:g} {y1:g} L{x2:g} {y2:g} M{h[0][0]:.1f} {h[0][1]:.1f} L{x2:g} {y2:g} L{h[1][0]:.1f} {h[1][1]:.1f}", color, w)


def cap(s, d, y=288, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def join(*parts):
    return "\n".join(parts)


# ---------- the one diagram: five exchanges on the left ----------
NAMES = "ABCDE"
SY = [14 + 44 * i for i in range(5)]          # row tops; rows are 34 high
MIDY = SY[2] + 17


def src(i, fill=P, stroke=MID, ink=LW, x=8, w=76, label=None):
    y = SY[i]
    return rect(x, y, w, 34, fill, 8, stroke) + txt(x + w / 2, y + 22, label or f"Exch. {NAMES[i]}", 13, ink, weight=600)


def sources(**kw):
    return join(*[src(i, **kw) for i in range(5)])


def price(x, i, s, fill=LW, ink=G, w=68):
    return rect(x, SY[i] + 3, w, 28, fill, 7) + txt(x + w / 2, SY[i] + 22, s, 14, ink, weight=600)


def bad(x, i, s, w=68):
    return price(x, i, s, CORAL, INK, w)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    *[g("up", 0.1 + 0.12 * i, src(i) + price(92, i, SNAP[k]) if k != "D" else src(i) + bad(92, i, SNAP[k]))
      for i, k in enumerate(NAMES)],
    *[drawn(f"M164 {SY[i] + 17} C196 {SY[i] + 17} 196 {MIDY} 214 {MIDY}", 0.8 + 0.08 * i, CORAL if NAMES[i] == "D" else LIME)
      for i in range(5)],
    g("pop", 1.5, rect(216, 80, 136, 74, LIME, 14) + txt(284, 106, "one price", 14, G, weight=600)
      + txt(284, 140, MED, 30, G, weight=600)),
    g("fade", 1.9, txt(284, 180, "and its age", 14, MUT)),
    cap("one number you can trust", 2.2, y=272, fs=17),
)

# ---------- 2 one coin, five prices ----------
t_wal, t_five, t_diff, t_apps, t_wrong = (T(2, "Alice's wallet", 0.4), T(2, "five exchanges", 3.0), T(2, "prices differ", 5.0),
                                          T(2, "Thousands of apps", 7.0), T(2, "wrong one", 9.0))
dots = [(232 + 24 * (i % 5), 168 + 22 * (i // 5)) for i in range(15)]
figs["FivePrices"] = join(
    g("fade", t_five - 0.3, sources()),
    *[g("pop", t_diff + 0.18 * i, price(92, i, CALM[k])) for i, k in enumerate(NAMES)],
    g("up", t_wal, rect(214, 14, 138, 82, P, 12, LW) + txt(283, 36, "Alice's wallet", 13, MUT) + txt(283, 58, "her coin is", 13, MUT)),
    g("fade", t_wal + 0.4, swap(t_apps, txt(283, 84, "?", 24, LIME, weight=600), txt(283, 84, "? one price", 18, LIME, weight=600))),
    *[g("pop", t_apps + 0.06 * i, circle(x, y, 8, LW)) for i, (x, y) in enumerate(dots)],
    g("fade", t_apps + 0.5, txt(280, 150, "thousands of apps", 13, MUT)),
    *[g("pop", t_wrong + 0.03 * i, circle(x, y, 8, CORAL)) for i, (x, y) in enumerate(dots)],
    cap("same coin, same moment", t_diff + 1.0, y=262),
)

# ---------- 3 four needs ----------
needs = [("one bad exchange can't move it", T(3, "One bad exchange", 1.4)),
         ("an old price is marked old", T(3, "An old price", 3.6)),
         ("news in under a second", T(3, "News should arrive", 5.8)),
         ("thousands of clients get it", T(3, "thousands of clients", 7.6))]
t_trust = T(3, "Trust comes before", 9.6)
parts = []
for i, (s, t) in enumerate(needs):
    y = 14 + 52 * i
    trust = i < 2
    parts.append(g("up", t, rect(14, y, 332, 42, P, 10, MID) + circle(40, y + 21, 13, LIME if trust else MUT)
                   + txt(40, y + 26, i + 1, 14, G, weight=600) + txt(64, y + 26, s, 15, LW, "start", weight=600)))
    if trust:
        parts.append(g("fade", t_trust, rect(14, y, 332, 42, "none", 10, LIME, 3)))
parts += [g("pop", t_trust, pill(52, 230, 110, 32, "trust first", LIME, LIME, G, 14)),
          g("fade", t_trust + 0.6, txt(182, 251, "then", 14, MUT) + pill(212, 230, 96, 32, "speed", P, MUT, MUT, 14)),
          cap("the requirements", t_trust + 1.0)]
figs["FourNeeds"] = join(*parts)

# ---------- 4 how big ----------
t_made, t_coins, t_each, t_ten, t_in, t_cli, t_five5, t_pass, t_out = (
    T(4, "made up", 0.4), T(4, "Two hundred coins", 2.4), T(4, "ten updates a second", 4.6), T(4, "That is ten thousand", 6.8),
    T(4, "coming in", 8.2), T(4, "Ten thousand clients", 9.4), T(4, "five coins", 11.0), T(4, "Pass every update", 12.2),
    T(4, "two and a half million", 14.0))
figs["HowBig"] = join(
    g("fade", t_made, txt(180, 20, "made-up numbers for the example", 13, MUT)),
    g("up", t_coins, rect(30, 34, 300, 36, P, 9, MID) + txt(180, 57, f"{COINS} coins × {VENUES} exchanges", 16, LW, weight=600)),
    g("up", t_each, rect(30, 78, 300, 36, P, 9, MID) + txt(180, 101, f"× {PERSEC} updates a second each", 16, LW, weight=600)),
    g("pop", t_ten, txt(180, 142, f"{INGEST:,} a second in", 20, LIME, weight=600)),
    g("up", t_cli, rect(30, 160, 300, 36, P, 9, MID) + txt(180, 183, f"{CLIENTS:,} clients", 16, LW, weight=600)),
    g("fade", t_five5, rect(30, 160, 300, 36, P, 9, MID) + txt(180, 183, f"{CLIENTS:,} clients × {WATCH} coins each", 16, LW, weight=600)),
    g("fade", t_pass, txt(180, 222, "send every update on:", 14, MUT)),
    g("pop", t_out, rect(30, 232, 300, 56, CORAL, 12) + txt(180, 267, f"{OUTRATE:,} a second out", 21, INK, weight=600)),
)

# ---------- 5 first design ----------
t_start, t_ask, t_avg, t_any, t_easy, t_calm = (T(5, "A service", 0.6), T(5, "asks each exchange", 1.6), T(5, "takes the average", 4.0),
                                                T(5, "anyone who asks", 5.6), T(5, "easy to build", 7.2), T(5, "calm day", 8.6))
figs["FirstDesign"] = join(
    sources(),
    g("up", t_start, rect(172, 70, 90, 74, LW, 12) + txt(217, 104, "one", 15, G, weight=600) + txt(217, 124, "service", 15, G, weight=600)),
    *[g("fade", t_ask + 0.42 * i, arrow(172, MIDY, 163, SY[i] + 17, LIME)) for i in range(5)],
    *[g("pop", t_ask + 0.42 * i + 0.25, price(92, i, CALM[k])) for i, k in enumerate(NAMES)],
    g("pop", t_avg, pill(172, 152, 90, 34, "average", P, LIME, LIME, 14)),
    g("up", t_any, rect(292, 80, 60, 54, P, 10, LW) + txt(322, 112, "client", 13, LW, weight=600) + arrow(262, 107, 290, 107, LIME)),
    g("fade", t_easy, txt(262, 224, "five calls, one sum", 14, MUT)),
    g("pop", t_calm, rect(176, 236, 172, 40, LIME, 10) + txt(262, 262, f"average {CALM_AVG}", 17, G, weight=600)),
)

# ---------- 6 one bad price ----------
t_d, t_say, t_jump, t_nobody, t_turn, t_slow, t_wait = (
    T(6, "Exchange D", 0.4), T(6, "other four", 2.6), T(6, "average jumps", 4.6), T(6, "nobody quoted", 6.4),
    T(6, "ask in turn", 8.2), T(6, "one slow exchange", 9.6), T(6, "others wait", 11.0))


def axis_x(v):
    return 30 + (float(v) - 95) / (155 - 95) * 300


bars = []
for i, k in enumerate(NAMES):
    x = 10 + 69 * i
    base = rect(x, 14, 64, 56, P, 9, MID) + txt(x + 32, 34, f"Exch. {k}", 12, MUT)
    bars.append(base + (g("fade", t_say, txt(x + 32, 58, SNAP[k], 15, LW, weight=600)) if k != "D" else ""))
bars.append(g("fade", t_d, rect(217, 14, 64, 56, CORAL, 9) + txt(249, 34, "Exch. D", 12, INK) + txt(249, 58, SNAP["D"], 15, INK, weight=600)))
figs["BadPrice"] = join(
    *bars,
    line("M30 148 H330", MID, 4),
    *[txt(axis_x(v), 170, v, 12, MUT) + line(f"M{axis_x(v):g} 143 V153", MID, 2) for v in (round(float(MED)), round(float(AVG)), round(float(SNAP["D"])))],
    g("fade", t_say + 0.3, "".join(circle(axis_x(SNAP[k]) + (i - 2) * 3, 148, 6, LW) for i, k in enumerate("ABCE"))),
    g("pop", t_d + 0.4, circle(axis_x(SNAP["D"]), 148, 8, CORAL)),
    g("fade", t_jump - 0.4, move(t_jump, axis_x(MED) - axis_x(AVG), 0,
                                  line(f"M{axis_x(AVG):g} 132 V96", CORAL, 3) + circle(axis_x(AVG), 132, 5, CORAL)
                                  + txt(axis_x(AVG), 90, "average", 13, CORAL, weight=600))),
    g("fade", t_jump + 0.6, txt(axis_x(AVG) + 40, 115, AVG, 22, CORAL, "start", weight=600)),
    g("pop", t_nobody, txt(180, 196, "a price nobody quoted", 14, MUT)),
    g("up", t_turn, rect(8, 208, 344, 62, P, 10, MID) + "".join(pill(16 + 66 * i, 224, 58, 32, NAMES[i], P, MID, LW) for i in range(5))),
    g("pop", t_slow, pill(148, 224, 58, 32, "slow", CORAL, CORAL, INK)),
    g("fade", t_wait, "".join(pill(16 + 66 * i, 224, 58, 32, "wait", P, CORAL, CORAL) for i in (3, 4))),
    cap("one bad or slow source hurts all", t_wait + 0.6, color=CORAL),
)

# ---------- 8 a lane per source ----------
t_rdr, t_live, t_tab, t_stall, t_carry, t_six, t_num, t_gap = (
    T(8, "own reader", 0.6), T(8, "live connection", 2.4), T(8, "small table", 4.6), T(8, "reader stalls", 6.2),
    T(8, "carry on", 7.6), T(8, "part six's", 8.8), T(8, "numbers its messages", 11.6), T(8, "a gap", 13.0))
lanes = []
for i, k in enumerate(NAMES):
    y = SY[i] + 17
    lanes.append(g("fade", t_rdr + 0.1 * i, line(f"M84 {y} H216", MID, 4) + pill(120, SY[i] + 4, 56, 26, "reader", P, MID, MUT, 12)))
    if k != "C":
        lanes.append(g("fade", t_live, move(t_live + 0.2 + 0.1 * i, -120, 0, circle(206, y, 6, LIME))))
        lanes.append(g("fade", t_carry, move(t_carry + 0.1 * i, -120, 0, circle(192, y, 6, LIME))))
    lanes.append(g("fade", t_tab, rect(218, SY[i] + 2, 84, 30, LW, 6)))
    lanes.append(g("fade", t_tab + 0.4, txt(260, SY[i] + 22, f"{k}  {CALM[k]}", 13, G, weight=600)))
figs["OwnLane"] = join(
    sources(),
    *lanes,
    g("fade", t_tab, txt(326, 104, "latest", 13, LW, weight=600) + txt(326, 122, "prices", 13, LW, weight=600)),
    g("pop", t_stall, pill(120, SY[2] + 4, 56, 26, "stuck", CORAL, CORAL, INK, 12) + circle(98, MIDY, 6, CORAL)),
    g("up", t_six, txt(180, 244, "each side fails alone", 14, MUT)),
    g("fade", t_num, "".join(pill(x, 254, 44, 28, n, P, LIME, LW) for x, n in ((64, "41"), (114, "42"), (214, "44")))),
    g("pop", t_gap, pill(164, 254, 44, 28, "43?", P, CORAL, CORAL) + txt(312, 273, "a gap", 14, CORAL, weight=600)),
)

# ---------- 9 one shape ----------
t_own, t_names, t_dol, t_tok, t_ms, t_date, t_turn9, t_coin, t_usd, t_time = (
    T(9, "its own way", 1.0), T(9, "different names", 2.6), T(9, "in dollars", 4.2), T(9, "a dollar token", 5.4),
    T(9, "counts milliseconds", 8.2), T(9, "writes out a date", 9.8), T(9, "Turn each message", 11.4), T(9, "shape coin", 12.8),
    T(9, "dollars and", 13.4), T(9, "time.", 14.2))


def msg(y, who, sym, pr, tm, t_in, t_sym, t_pr, pr_col, t_tm, col=LW):
    return g("up", t_in, rect(8, y, 344, 48, P, 9, MID) + txt(20, y + 19, who, 13, MUT, "start", weight=600)
             + g("fade", t_sym, txt(20, y + 39, sym, 13, col, "start", True))
             + g("fade", t_pr, txt(226, y + 20, pr, 14, pr_col, "end", weight=600))
             + g("fade", t_tm, txt(340, y + 39, tm, 12, LW, "end", True)))


figs["OneShape"] = join(
    msg(10, "Coinbase", "XYZ-USD", f"{DOLLARS} USD", DATE, t_own, t_names, t_dol, LW, t_date),
    msg(64, "Binance", "xyzusdt", f"{QUOTED} USDT", MILLIS, t_own + 0.25, t_names + 0.3, t_tok, CORAL, t_ms),
    msg(118, "Kraken", "XYZ/USD", f"{DOLLARS} USD", DATE, t_own + 0.5, t_names + 0.6, t_dol + 0.3, LW, t_date + 0.3),
    g("fade", t_turn9, arrow(180, 172, 180, 196, LIME, 3)),
    g("up", t_turn9 + 0.2, rect(8, 200, 344, 58, LIME, 10) + txt(180, 218, "one shape", 13, G)),
    g("pop", t_coin, txt(52, 246, "XYZ", 17, G, weight=600)),
    g("pop", t_usd, txt(166, 246, f"{DOLLARS} dollars", 17, G, weight=600)),
    g("pop", t_time, txt(300, 246, CLOCK, 17, G, weight=600)),
    g("fade", t_time + 0.6, txt(180, 280, f"toy rate: 1 USDT = {RATE} dollars", 13, MUT)),
)

# ---------- 10 the middle price ----------
t_line, t_mid, t_wild, t_vote, t_stay, t_pyth, t_other, t_weigh = (
    T(10, "Line the five", 0.4), T(10, "in the middle", 3.6), T(10, "wild one", 5.2), T(10, "one vote", 7.0),
    T(10, "median stays", 8.2), T(10, "Pyth and Chainlink", 10.0), T(10, "Another way", 12.0), T(10, "weighs the rest", 13.6))
order = sorted(NAMES, key=lambda k: float(SNAP[k]))
assert order == ["A", "E", "C", "B", "D"]
cells = []
for rank, k in enumerate(order):
    start = NAMES.index(k)
    x = 10 + 69 * rank
    body = rect(x, 46, 64, 58, P, 9, CORAL if k == "D" else MID) + txt(x + 32, 68, k, 13, MUT) + txt(x + 32, 92, SNAP[k], 15, CORAL if k == "D" else LW, weight=600)
    cells.append(move(t_line + 0.5, 69 * (start - rank), 0, body))
figs["MiddlePrice"] = join(
    g("fade", t_line + 1.6, txt(42, 30, "lowest", 13, MUT) + txt(318, 30, "highest", 13, MUT) + arrow(78, 26, 280, 26, MID)),
    *cells,
    g("pop", t_mid, rect(148, 46, 64, 58, LIME, 9) + txt(180, 68, "C", 13, G) + txt(180, 92, MED, 15, G, weight=600)
      + txt(180, 124, "middle", 14, LIME, weight=600)),
    g("pop", t_wild, txt(318, 124, "wild one", 14, CORAL, weight=600)),
    g("fade", t_vote, txt(318, 142, "one vote", 13, MUT)),
    g("up", t_stay, rect(20, 154, 152, 56, LIME, 10) + txt(96, 174, "median", 13, G) + txt(96, 200, MED, 22, G, weight=600)),
    g("up", t_stay + 0.3, rect(188, 154, 152, 56, P, 10, CORAL) + txt(264, 174, "average", 13, MUT) + txt(264, 200, AVG, 22, CORAL, weight=600)),
    g("fade", t_pyth, txt(180, 232, "Pyth and Chainlink: median", 14, LW, weight=600)),
    g("up", t_other, rect(8, 242, 344, 50, P, 10, MID) + txt(20, 262, "by volume, all five", 13, MUT, "start")
      + txt(340, 262, VW, 14, CORAL, "end", weight=600)),
    g("fade", t_weigh, txt(20, 282, "drop far ones first", 13, LW, "start") + txt(340, 282, FVW, 14, LIME, "end", weight=600)),
)

# ---------- 11 a dead source ----------
t_hang, t_hold, t_norm, t_three, t_freeze, t_climb, t_timer, t_nothing, t_drop, t_beat, t_cb = (
    T(11, "link hangs", 0.6), T(11, "still hold", 1.8), T(11, "looks fine", 3.4), T(11, "Let three", 5.0),
    T(11, "median freezes", 6.6), T(11, "real price climbs", 8.0), T(11, "time each source", 10.2), T(11, "Three silent", 11.6),
    T(11, "drops out", 13.2), T(11, "Heartbeats", 14.6), T(11, "Coinbase sends", 18.2))


def cx(t):
    return 54 + 42 * t


def cy(v):
    return 222 - (v - 100) * 17


chips = []
for i, k in enumerate(NAMES):
    x = 10 + 69 * i
    chips.append(rect(x, 10, 64, 30, P, 8, MID) + txt(x + 32, 30, f"Exch. {k}", 12, LW, weight=600))
hung = lambda k: rect(10 + 69 * NAMES.index(k), 10, 64, 30, CORAL, 8) + txt(42 + 69 * NAMES.index(k), 30, f"{k} hung", 12, INK, weight=600)
truth_pts = " ".join(f"{'M' if i == 0 else 'L'}{cx(t):g} {cy(v):g}" for i, (t, v, *_) in enumerate(ROWS))
froz_pts = " ".join(f"{'M' if i == 0 else 'L'}{cx(r[0]):g} {cy(r[2]):g}" for i, r in enumerate(ROWS))
timed = [r for r in ROWS if r[4] is not None]
timed_pts = " ".join(f"{'M' if i == 0 else 'L'}{cx(r[0]):g} {cy(r[4]):g}" for i, r in enumerate(timed))
figs["DeadSource"] = join(
    *chips,
    g("fade", t_hang, hung("E")),
    during(t_norm, t_timer - 0.3, txt(318, 62, "last price looks fine", 13, LW, "end")),
    g("fade", t_three, hung("D")),
    g("fade", t_three + 0.3, hung("C")),
    line(f"M{cx(0):g} 68 V228 H{cx(7) + 6:g}", MID, 2),
    *[txt(cx(0) - 6, cy(v) + 4, f"{v:g}", 12, MUT, "end") for v in (ROWS[0][1], ROWS[-1][1])],
    txt(cx(0), 244, "seconds", 12, MUT, "start"),
    drawn(truth_pts, t_climb - 0.6, LW, 3),
    g("fade", t_climb + 0.4, txt(cx(7), cy(107) - 8, "real price", 13, LW, "end", weight=600)),
    drawn(froz_pts, t_freeze, CORAL, 3.5),
    g("fade", t_freeze + 1.0, txt(cx(7), cy(103) + 20, "median, no timer", 13, CORAL, "end", weight=600)),
    g("fade", t_timer, txt(180, 62, f"timer: {_facts.TIMEOUT_S} s of silence", 13, LIME, weight=600)),
    drawn(timed_pts, t_drop, LIME, 3),
    g("pop", t_drop + 1.0, pill(cx(5) + 6, cy(105) + 2, 52, 22, "stale", LIME, LIME, G, 13)),
    g("up", t_beat, rect(8, 252, 344, 38, P, 10, MID) + txt(22, 276, "heartbeat: “I am here”", 13, LW, "start")
      + "".join(g("pop", t_beat + 0.35 * i, circle(246 + 22 * i, 271, 6, LIME)) for i in range(5))),
    g("fade", t_cb, txt(350, 244, f"Coinbase: every {_facts.COINBASE_HEARTBEAT_S} s", 12, LIME, "end", weight=600)),
)

# ---------- 12 two voices ----------
t_mid12, t_2019, t_thousand, t_filter, t_out12, t_two, t_avg12, t_three12, t_fewer, t_old = (
    T(12, "just their average", 1.6), T(12, "In twenty nineteen", 3.2), T(12, "a thousand times", 6.0), T(12, "had a filter", 7.8),
    T(12, "earlier outage", 9.6), T(12, "only two sources", 11.2), T(12, "averaged them", 12.6), T(12, "at least three", 14.0),
    T(12, "With fewer", 15.4), T(12, "price is old", 17.2))
avg_factor = int(TWO_MED) / int(TWO_A)
figs["TwoVoices"] = join(
    g("fade", t_2019, txt(180, 20, "Synthetix, June 2019", 14, MUT)),
    g("up", t_2019 + 0.3, rect(8, 32, 108, 70, P, 10, MID) + txt(62, 56, "API 1", 13, MUT) + txt(62, 86, "1×", 22, LW, weight=600)),
    g("up", t_2019 + 0.6, rect(126, 32, 108, 70, P, 10, MID) + txt(180, 56, "API 2", 13, MUT)),
    swap(t_thousand, txt(180, 86, "1×", 22, LW, weight=600), ""),
    g("pop", t_thousand, rect(126, 32, 108, 70, CORAL, 10) + txt(180, 56, "API 2", 13, INK) + txt(180, 86, f"{_facts.SYNTHETIX_FACTOR:,}×", 22, INK, weight=600)),
    g("fade", t_out12, rect(244, 32, 108, 70, "none", 10, MID, 2, True) + txt(298, 56, "others", 13, MUT) + txt(298, 86, "down", 18, CORAL, weight=600)),
    g("fade", t_two, drawn("M62 106 V128 H180 V106", t_two, CORAL, 3)),
    g("up", t_avg12, rect(60, 136, 240, 56, P, 10, CORAL) + txt(180, 156, "median of two = average", 13, MUT)
      + txt(180, 183, f"our toy pair: {avg_factor:g}×", 20, CORAL, weight=600)),
    g("up", t_three12, rect(8, 206, 344, 40, LIME, 10) + txt(180, 232, f"need at least {MINSRC} fresh sources", 16, G, weight=600)),
    g("pop", t_fewer, pill(24, 256, 130, 32, "publish nothing", P, LIME, LW, 13)),
    g("pop", t_old, pill(206, 256, 130, 32, "mark it old", P, LIME, LW, 13)),
)

# ---------- 13 publish rule ----------
t_most, t_only, t_tenth, t_not, t_ten13, t_silence, t_cl, t_hour, t_count = (
    T(13, "Most updates", 0.4), T(13, "publish only", 2.0), T(13, "tenth of a percent", 3.6), T(13, "If it has not", 6.6),
    T(13, "ten seconds", 7.8), T(13, "silence never", 9.0), T(13, "Chainlink's", 11.0), T(13, "toy hour", 13.0),
    T(13, "not a hundred", 15.6))
WIN = 40                                              # seconds of the toy path shown
ticks = _feed.path(WIN)
sent = _feed.run(ticks, _facts.THRESHOLD_BP)
assert any(r == "heartbeat" for *_, r in sent) and any(r == "move" for *_, r in sent[1:])
lo, hi = min(ticks), max(ticks)


def px(i):
    return 20 + i / (len(ticks) - 1) * 320


def py(p):
    return 172 - (p - lo) / (hi - lo) * 120


step = 6
path_pts = " ".join(f"{'M' if i == 0 else 'L'}{px(i):.1f} {py(ticks[i]):.1f}" for i in range(0, len(ticks), step))
held = ""
for n, (i, p, _) in enumerate(sent):
    end = sent[n + 1][0] if n + 1 < len(sent) else len(ticks) - 1
    held += f"M{px(i):.1f} {py(p):.1f} H{px(end):.1f} "
moves = "".join(g("pop", t_only + 1.6 * i / len(ticks), circle(px(i), py(p), 5.5, LIME)) for i, p, r in sent if r == "move")
beats = "".join(g("pop", t_ten13 + 1.2 * i / len(ticks), circle(px(i), py(p), 5.5, P, CORAL, 3)) for i, p, r in sent if r == "heartbeat")
figs["PublishRule"] = join(
    txt(20, 24, f"one coin, {WIN} toy seconds", 13, MUT, "start"),
    drawn(path_pts, t_most, MID if False else MUT, 1.8),
    g("fade", t_only, line(held, LIME, 2.5)),
    moves,
    beats,
    g("fade", t_tenth, circle(26, 196, 5.5, LIME) + txt(40, 201, f"moved over {THR[1][0]}%", 13, LW, "start")),
    g("fade", t_ten13, circle(206, 196, 5.5, P, CORAL, 3) + txt(220, 201, f"after {_facts.HEARTBEAT_S} s anyway", 13, LW, "start")),
    g("up", t_hour, rect(8, 216, 344, 30, P, 8, MID) + txt(20, 236, "every update, one hour", 13, MUT, "start")),
    g("up", t_hour + 0.3, rect(8, 252, 344, 38, P, 8, LIME) + txt(20, 276, "with the rule", 14, LW, "start", weight=600)),
    g("pop", t_hour + 0.8, txt(340, 277, f"{THR[1][1]:,}", 21, LIME, "end", weight=600)),
    g("pop", t_count + 0.2, txt(340, 237, f"{TICKS:,}", 16, CORAL, "end", weight=600)),
)

# ---------- 14 fan-out ----------
t_pub, t_topic, t_gw, t_push, t_17, t_repl, t_slow, t_skip, t_each14, t_n = (
    T(14, "publishes each new price", 0.8), T(14, "a topic", 2.8), T(14, "Gateway servers", 4.0), T(14, "push it", 5.6),
    T(14, "part seventeen", 6.6), T(14, "replaces the old", 8.8), T(14, "a slow client", 10.2), T(14, "newest", 11.6),
    T(14, "Each message carries", 13.0), T(14, "how many sources", 14.4))
gws = [14, 132, 250]
figs["FanOut"] = join(
    g("up", t_pub, rect(120, 8, 120, 36, LW, 10) + txt(180, 31, "price service", 14, G, weight=600)),
    g("up", t_topic, arrow(180, 46, 180, 62, LIME) + rect(90, 64, 180, 30, P, 8, LIME) + txt(180, 84, "topic: XYZ price", 13, LW, weight=600)),
    *[g("up", t_gw + 0.15 * i, arrow(180, 94, x + 48, 116, MID) + rect(x, 118, 96, 32, P, 8, MID) + txt(x + 48, 139, "gateway", 13, LW, weight=600))
      for i, x in enumerate(gws)],
    *[g("fade", t_push + 0.1 * (3 * i + j), arrow(x + 48, 152, x + 16 + 32 * j, 170, MID, 2) + circle(x + 16 + 32 * j, 180, 8, LW))
      for i, x in enumerate(gws) for j in range(3)],
    g("fade", t_17, txt(350, 62, "like Part 17", 12, MUT, "end")),
    g("pop", t_slow, circle(330, 180, 9, CORAL) + txt(346, 204, "slow", 13, CORAL, "end", weight=600)),
    g("fade", t_repl - 0.2, "".join(g("out", t_skip, rect(150 + 56 * i, 194, 50, 28, P, 7, MID) + txt(175 + 56 * i, 213, v, 12, MUT))
                                   for i, v in enumerate((SKIP_A, SKIP_B)))),
    g("fade", t_repl, rect(262, 194, 50, 28, LIME, 7) + txt(287, 213, WMED, 12, G, weight=600)),
    g("fade", t_skip, txt(146, 213, "skip to newest", 13, LIME, "end", weight=600)),
    g("up", t_each14, rect(8, 232, 344, 56, P, 10, LW) + txt(22, 252, "price", 12, MUT, "start") + txt(22, 276, WMED, 17, LW, "start", weight=600)
      + txt(150, 252, "made at", 12, MUT, "start") + txt(150, 276, NEW_TIME, 17, LW, "start", weight=600)),
    g("pop", t_n, txt(266, 252, "sources", 12, MUT, "start") + txt(266, 276, f"{WFRESH} of 5", 17, LIME, "start", weight=600)),
)

# ---------- 15 one bad second ----------
t_jumps, t_silent, t_drops, t_alert, t_four, t_med, t_last, t_big, t_go, t_marked = (
    T(15, "jumps to", 0.6), T(15, "has been silent", 2.8), T(15, "drops out", 4.4), T(15, "alerts tell", 5.4),
    T(15, "Four fresh", 7.2), T(15, "median is", 8.8), T(15, "last price sent", 11.4), T(15, "big enough", 13.4),
    T(15, "Out it goes", 14.8), T(15, "marked four", 15.8))
rows15 = []
for i, k in enumerate(NAMES):
    if k in "ABC":
        rows15.append(src(i) + swap(0.4 + 0.1 * i, price(92, i, BEFORE), price(92, i, WPR[k])))
    elif k == "D":
        rows15.append(src(i) + g("out", t_jumps, price(92, i, BEFORE)) + g("pop", t_jumps + 0.2, bad(92, i, WPR[k])))
    else:
        rows15.append(src(i) + g("out", t_drops, price(92, i, WPR[k])))
figs["OneSecond"] = join(
    *rows15,
    g("fade", t_silent, src(4, CORAL, CORAL, INK, label="E silent")),
    g("fade", t_drops + 0.3, price(92, 4, "out", P, CORAL)),
    g("pop", t_alert, pill(8, SY[4] + 40, 76, 26, "alert", P, CORAL, CORAL, 13)),
    g("up", t_four, rect(182, 12, 170, 36, P, 9, LIME) + txt(267, 35, f"{WFRESH} fresh, need {MINSRC}", 14, LW, weight=600)),
    g("up", t_med, rect(182, 58, 170, 56, LIME, 10) + txt(267, 77, "median", 13, G) + txt(267, 104, WMED, 24, G, weight=600)),
    g("up", t_last, rect(182, 122, 170, 30, P, 8, MID) + txt(267, 142, f"last sent {WLAST}", 13, LW)),
    g("pop", t_big, txt(267, 172, f"moved {WMOVE}% > {WTHR}%", 14, LIME, weight=600)),
    g("fade", t_go, arrow(267, 178, 267, 198, LIME, 3)),
    g("up", t_go + 0.2, rect(182, 202, 170, 50, LW, 10) + txt(267, 224, f"send {WMED}", 16, G, weight=600)),
    g("pop", t_marked, txt(267, 244, f"{WFRESH} sources", 13, G)),
    cap("D is just one vote", t_marked + 0.8),
)

# ---------- 16 trade-off ----------
t_small, t_more, t_half, t_short, t_long, t_without, t_cut = (
    T(16, "smaller threshold", 0.4), T(16, "more messages", 2.6), T(16, "halving it", 4.6), T(16, "short timer", 7.0),
    T(16, "A long one", 9.2), T(16, "Without heartbeats", 11.0), T(16, "a hundred and seventy four", 13.6))
big = max(n for _, n in THR)
parts = [g("up", t_small, txt(12, 24, "threshold: messages an hour", 14, LW, "start", weight=600))]
for i, (th, n) in enumerate(THR):
    y = 36 + 32 * i
    parts.append(g("up", t_small + 0.2 * i, txt(58, y + 18, f"{th}%", 13, MUT, "end")))
    parts.append(g("grow", t_more + 0.2 * i, rect(66, y + 3, 216 * n / big, 22, LIME if i == 1 else MUT, 5)))
    parts.append(g("fade", t_more + 0.2 * i + 0.6, txt(348, y + 19, f"{n:,}", 14, LW, "end", weight=600)))
parts.append(g("fade", t_half, rect(8, 36, 344, 60, "none", 9, LIME, 2)))
parts.append(g("up", t_short, txt(12, 156, "timer", 14, LW, "start", weight=600) + txt(348, 156, "quiet coin cut, an hour", 13, MUT, "end")))
for i, (s, bare, beat) in enumerate(DROPS):
    y = 166 + 34 * i
    parts.append(g("up", t_short + 0.2 * i, rect(8, y, 344, 30, P, 8, MID) + txt(22, y + 20, f"{s} s", 14, LW, "start", weight=600)))
    parts.append(g("fade", t_without + 0.2 * i, txt(340, y + 21, f"{bare:,}", 16, CORAL if bare else LIME, "end", weight=600)))
parts.append(g("fade", t_long, txt(120, 254, "dead one trusted longer", 13, CORAL, "start")))
parts.append(g("pop", t_cut, rect(8, 200, 344, 30, "none", 8, CORAL, 3)))
parts.append(cap("no heartbeats here", t_without + 0.8, color=MUT, fs=13, y=288))
figs["TradeOff"] = join(*parts)

# ---------- 17 five readers, one source ----------
t_only17, t_indep, t_three17, t_copy, t_breaks, t_wrong17, t_follow, t_docs, t_know = (
    T(17, "median only helps", 0.3), T(17, "independent", 2.0), T(17, "three of your five", 3.4), T(17, "copy one big market", 4.6),
    T(17, "market breaks", 6.2), T(17, "wrong together", 7.6), T(17, "median follows", 9.0), T(17, "Chainlink's docs", 10.8),
    T(17, "where each number", 16.0))
cols = []
for i, k in enumerate(NAMES):
    x = 8 + 70 * i
    cols.append(rect(x, 100, 64, 56, P, 9, MID) + txt(x + 32, 120, f"Exch. {k}", 12, MUT)
                + (txt(x + 32, 144, COPY_TRUE, 15, LW, weight=600) if k in "AB" else
                   g("out", t_wrong17, txt(x + 32, 144, COPY_TRUE, 15, LW, weight=600))
                   + g("fade", t_wrong17 + 0.3, txt(x + 32, 144, COPY_MED, 15, CORAL, weight=600))))
figs["SameMarket"] = join(
    g("fade", t_three17, rect(188, 14, 164, 46, LW, 10) + txt(270, 43, "one big market", 15, G, weight=600)),
    g("fade", t_breaks, rect(188, 14, 164, 46, CORAL, 10) + txt(270, 43, "market breaks", 15, INK, weight=600)),
    *[drawn(f"M270 62 L{8 + 70 * i + 32} 98", t_copy + 0.2 * (i - 2), CORAL, 3) for i in (2, 3, 4)],
    *cols,
    g("fade", t_copy + 0.6, txt(230, 176, "three copies", 13, CORAL, weight=600)),
    g("up", t_only17, rect(60, 186, 240, 52, P, 10, MID) + txt(80, 219, "median", 15, MUT, "start")),
    g("out", t_follow, g("fade", t_only17 + 0.4, txt(282, 221, COPY_TRUE, 24, LIME, "end", weight=600))),
    g("pop", t_follow + 0.3, txt(282, 221, COPY_MED, 24, CORAL, "end", weight=600)),
    g("fade", t_follow + 0.5, txt(180, 254, f"true price {COPY_TRUE}", 13, MUT)),
    g("pop", t_know, pill(40, 260, 280, 32, "know where each number is from", LIME, LIME, G, 14)),
)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}")
