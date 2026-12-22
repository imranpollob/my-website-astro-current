"""Generate the lc-best-time-to-buy-and-sell-stock-with-cooldown short's figures (inner SVG only, no braces).

Run: python3 -I scripts/problems/lc-best-time-to-buy-and-sell-stock-with-cooldown/figures.py \
       src/components/shorts/figures/lc-best-time-to-buy-and-sell-stock-with-cooldown
Walk timings come from public/shorts/<slug>/audio/manifest.json when it exists;
before narration they are estimated from word positions.
Set SHORT_YAML to read a draft YAML from another place (used before the YAML is in the repo).
"""
import json, math, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solution import (FREE, HOLD, SOLD, best_from, best_plan, buy_dips_sell_peaks, max_profit,  # noqa: E402
                      max_profit_one_at_a_time, plain_calls_total, plan_tree, table_trace, ask_counts)

OUT = sys.argv[1]
SLUG = "lc-best-time-to-buy-and-sell-stock-with-cooldown"
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
NONE = float("-inf")

PRICES = [1, 5, 7, 2, 8]
N = len(PRICES)
ROWS = table_trace(PRICES)
assert ROWS == [(NONE, NONE, 0), (-1, NONE, 0), (-1, 4, 0), (-1, 6, 4), (2, 1, 6), (2, 10, 6)]
assert max_profit(PRICES) == 10
assert buy_dips_sell_peaks(PRICES) == (6, [(0, 2)])
assert max_profit_one_at_a_time(PRICES) == 12
assert best_plan(PRICES) == [FREE, HOLD, SOLD, FREE, HOLD, SOLD]
TREE = plan_tree(PRICES, 3)
assert [len(x) for x in TREE] == [1, 2, 4, 7]
HOLDING = [m for s, m, _, _ in TREE[3] if s == HOLD]
assert HOLDING == [-7, -5, -1] and ask_counts(N)[3][HOLD] == 3
AHEAD = best_from(PRICES, 3, HOLD)
assert AHEAD == 8 and [m + AHEAD for m in HOLDING] == [1, 3, 7]
assert plain_calls_total(N) == 47
assert [sum(level.values()) for level in ask_counts(N)][4:] == [12, 21]   # the caption under the tree
CALLS_30 = plain_calls_total(30)
assert CALLS_30 == 62_608_679
DIGITS = len(str(plain_calls_total(5000)))
assert DIGITS == 1222


# ---------- narration timings ----------
SHORT = yaml.safe_load(open(os.environ.get("SHORT_YAML") or os.path.join(ROOT, "src", "content", "shorts", f"{SLUG}.yaml")))
TITLES = {}   # title -> 1-based card number (cover is 1)
DISPLAY = {}  # card number -> displayed text (title and body)
for n, c in enumerate(SHORT["cards"], 2):
    if "title" in c:
        TITLES[c["title"]] = n
        DISPLAY[n] = c["title"] + " " + c["text"]


def toks(s):
    return [re.sub(r"[^a-z0-9']", "", w.lower()) for w in s.split()]


def load_words():
    path = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
    if not os.path.exists(path):
        return {}, False
    m = json.load(open(path))
    out = {}
    for n, c in enumerate(m["cards"], 1):
        if not c or "words" not in c or n not in DISPLAY or c["text"] != DISPLAY[n]:
            continue
        t = toks(c["text"])
        if len(t) != len(c["words"]):
            continue
        out[n] = list(zip(t, [s for s, _ in c["words"]]))
    return out, True


WORDS, NARRATED = load_words()
if NARRATED:
    missing = [n for n in DISPLAY if n not in WORDS]
    assert not missing, f"narration timings missing or stale for cards {missing}"


def card(title_start):
    hits = [n for t, n in TITLES.items() if t.startswith(title_start)]
    assert len(hits) == 1, title_start
    return hits[0]


def words_of(c):
    return WORDS.get(c) or [(w, 0.4 + 0.36 * i) for i, w in enumerate(toks(DISPLAY[c]))]


def at(c, phrase, word=0, nth=1):
    """Start time of word `word` of the nth occurrence of phrase in card c's narration."""
    ws = words_of(c)
    p = phrase.lower().split()
    k = 0
    for i in range(len(ws) - len(p) + 1):
        if [w for w, _ in ws[i:i + len(p)]] == p:
            k += 1
            if k == nth:
                return ws[i + word][1]
    raise SystemExit(f"card {c}: phrase {phrase!r} #{nth} not found")


def ordered(*times):
    assert all(a < b for a, b in zip(times, times[1:])), times
    return times


# ---------- helpers (from the two-pointers and house-robber templates) ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def money(v):
    if v == NONE:
        return "–"
    return str(v).replace("-", "−")


def caption(text, d, y=282, color=LIME, fs=15):
    assert len(text) * fs * 0.55 < 342, text
    return f'<text class="fade" style="--d:{d:.2f}s" x="180" y="{y}" text-anchor="middle" font-size="{fs}" font-weight="600" fill="{color}">{esc(text)}</text>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", extra="", cls="", d=None, code=False):
    if code:
        cls = (cls + " code").strip()
    a = f' class="{cls}"' if cls else ""
    if d is not None:
        a += f' style="--d:{d:.2f}s"'
    return f'<text{a} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{extra}>{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", cls="", d=None, code=False):
    return txt(x, y, s, fs, fill, anchor, ' font-weight="600"', cls, d, code)


def g(cls, d, body):
    return f'<g class="{cls}" style="--d:{d:.2f}s">{body}</g>'


def flash(body, t_in, t_out=None):
    el = g("fade", t_in, body)
    return el if t_out is None else g("out", t_out, el)


def swap_text(x, y, values, times, fs=15, fill=LW, final_fill=None, anchor="middle", code=True):
    """values[k] shows from times[k] until times[k+1]. Empty strings show nothing."""
    parts = []
    for k, (v, t) in enumerate(zip(values, times)):
        last = k == len(values) - 1
        if not v:
            continue
        f = final_fill if (last and final_fill) else fill
        el = bold(x, y, v, fs, f, anchor, "fade", t, code)
        if not last:
            el = g("out", times[k + 1] - 0.05, el)
        parts.append(el)
    return "\n".join(parts)


def arrow(x1, y1, x2, y2, color=LIME, w=2.5, head=6, dash=""):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{ds}/>'
            f'<path d="M{x2:.1f} {y2:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def curve(p0, c, p1, color, w=2.5, head=7, dash=""):
    a = math.atan2(p1[1] - c[1], p1[0] - c[0])
    bx, by = p1[0] - head * math.cos(a), p1[1] - head * math.sin(a)
    px, py = -math.sin(a) * head * 0.6, math.cos(a) * head * 0.6
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="M{p0[0]:.1f} {p0[1]:.1f} Q{c[0]:.1f} {c[1]:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{ds}/>'
            f'<path d="M{p1[0]:.1f} {p1[1]:.1f} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


def box(x, y, w, h, label, state="on", fs=14, cls="", d=None):
    fill, ink = {"on": (LW, G), "off": (MID, MUT), "hit": (LIME, G), "bad": (CORAL, INK), "panel": (P, MUT),
                 HOLD: (LIME, G), SOLD: (CORAL, INK), FREE: (LW, G)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    stroke = f' stroke="{MID}" stroke-width="1.5"' if state == "panel" else ""
    return (f'<g{a}><rect x="{x:g}" y="{y:g}" width="{w}" height="{h}" rx="6" fill="{fill}"{stroke}/>'
            + bold(x + w / 2, y + h / 2 + fs * 0.36, str(label), fs, ink, code=True) + "</g>")


def ring(x, y, w, h, color, sw=2.5):
    return f'<rect x="{x - 3:g}" y="{y - 3:g}" width="{w + 6}" height="{h + 6}" rx="8" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def pill(cx, cy, w, text, fill, ink=G, fs=13, cls="pop", d=0.0, code=False):
    return g(cls, d, f'<rect x="{cx - w / 2:g}" y="{cy - 11}" width="{w}" height="22" rx="11" fill="{fill}"/>'
             + bold(cx, cy + 4.5, text, fs, ink, code=code))


# ---------- the price chart ----------
def pcx(i):
    return 48 + 64 * i


def ptop(i, base, scale):
    return base - PRICES[i] * scale


def bars(base, scale, d0=0.2, day_labels=True, colors=None):
    colors = colors or {}
    out = [f'<line x1="14" y1="{base}" x2="346" y2="{base}" stroke="{MID}" stroke-width="2"/>']
    for i, p in enumerate(PRICES):
        d = d0 + 0.1 * i
        h = p * scale
        out.append(g("up", d, f'<rect x="{pcx(i) - 20}" y="{base - h}" width="40" height="{h}" rx="4" fill="{colors.get(i, LW)}"/>'
                     + bold(pcx(i), base - h - 7, f"${p}", 15, LW, code=True)))
        if day_labels:
            out.append(txt(pcx(i), base + 17, f"day {i + 1}", 12, MUT, cls="fade", d=d))
    return "\n".join(out)


def bar_fill(i, base, scale, color, d, cls="fade"):
    h = PRICES[i] * scale
    return g(cls, d, f'<rect x="{pcx(i) - 20}" y="{base - h}" width="40" height="{h}" rx="4" fill="{color}"/>')


figs = {}

# ---------- Cover ----------
cv = [txt(180, 24, "rest one day after every sale", 14, MUT)]
CB, CS = 170, 14
cv.append(bars(CB, CS, 0.2))
for i, (label, col) in enumerate([("buy", LIME), ("sell", LIME), ("rest", CORAL), ("buy", LIME), ("sell", LIME)]):
    cv.append(pill(pcx(i), CB + 36, 46, label, col, G if col == LIME else INK, d=0.9 + 0.15 * i))
cv.append(bold(180, 258, "$10", 42, LIME, cls="pop", d=1.9))
cv.append(txt(180, 283, "the most you can make", 14, MUT, cls="fade", d=2.1))
figs["Cover"] = "\n".join(cv)

# ---------- The problem: trade as often as you like ----------
C = card("Buy and sell as often")
to_day, to_one, to_buy, to_sell, to_four, to_not = ordered(
    at(C, "price of one share"), at(C, "one share at a time"), at(C, "buy at one"), at(C, "sell at five"),
    at(C, "make four"), at(C, "you cannot sell"))
TB, TS_ = 180, 14
to = [txt(180, 24, "price of one share, each day", 14, MUT, cls="fade", d=to_day)]
to.append(bars(TB, TS_, 0.2))
to.append(pill(180, 46, 176, "own one share at most", MID, LW, d=to_one))
to.append(pill(pcx(0), TB + 36, 46, "buy", LIME, d=to_buy))
to.append(pill(pcx(1), TB + 36, 46, "sell", LIME, d=to_sell))
to.append(g("fade", to_four, curve((pcx(0), ptop(0, TB, TS_) - 26), (pcx(0) + 6, 58), (pcx(1) - 4, ptop(1, TB, TS_) - 26), LIME)))
to.append(pill(62, 96, 42, "+4", LIME, fs=15, d=to_four, code=True))
to.append(g("up", to_not, f'<rect x="34" y="240" width="292" height="40" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + bold(180, 265, "✗ selling what you don't own", 15, CORAL)))
figs["TradeOften"] = "\n".join(to)

# ---------- The problem: rest after a sale ----------
C = card("After a sale")
rd_sell, rd_no, rd_four, rd_buy, rd_eight, rd_six, rd_ten = ordered(
    at(C, "sell on day two"), at(C, "you cannot buy"), at(C, "on day four"), at(C, "buy there"),
    at(C, "sell at eight"), at(C, "six more"), at(C, "ten in total"))
RB, RS = 180, 14
rd = [bars(RB, RS, 0.2)]
rd.append(pill(pcx(0), RB + 36, 46, "buy", LIME, d=0.6))
rd.append(pill(pcx(1), RB + 36, 46, "sell", LIME, d=rd_sell))
rd.append(txt(pcx(1) - 32, 100, "+4", 15, LIME, extra=' font-weight="600"', cls="fade", d=rd_sell + 0.3, code=True))
rd.append(bar_fill(2, RB, RS, CORAL, rd_no))
rd.append(pill(pcx(2), RB + 36, 46, "rest", CORAL, INK, d=rd_no))
rd.append(bold(pcx(2), 44, "no buy today", 14, CORAL, cls="pop", d=rd_no + 0.2))
rd.append(g("pop", rd_four, ring(pcx(3) - 20, ptop(3, RB, RS), 40, PRICES[3] * RS, LIME)))
rd.append(pill(pcx(3), RB + 36, 46, "buy", LIME, d=rd_buy))
rd.append(pill(pcx(4), RB + 36, 46, "sell", LIME, d=rd_eight))
rd.append(txt(pcx(3) + 32, 46, "+6", 15, LIME, extra=' font-weight="600"', cls="fade", d=rd_six, code=True))
rd.append(g("fade", rd_six, curve((pcx(3), ptop(3, RB, RS) - 26), (pcx(3) + 4, 40), (pcx(4) - 22, ptop(4, RB, RS) - 8), LIME)))
rd.append(bold(180, 262, "4 + 6 = 10", 28, LIME, cls="pop", d=rd_ten, code=True))
figs["RestDay"] = "\n".join(rd)

# ---------- The rules ----------
C = card("Five thousand days")
ru = [at(C, "one to five thousand"), at(C, "plans pile up"), at(C, "you never have to"), at(C, "with one day")]
ordered(*ru)
rules = [("1 to 5,000 days", "prices are 0 to 1,000", LW),
         ("plans pile up very fast", "checking them one by one is out", CORAL),
         ("you never have to trade", "so the answer is 0 or more", LW),
         ("1 day only", "no sale, so 0", LW)]
rl = []
for k, ((a, b, col), t) in enumerate(zip(rules, ru)):
    y = 10 + k * 70
    rl.append(g("up", t, f'<rect x="8" y="{y}" width="344" height="60" rx="10" fill="{P}"/>'
                + bold(24, y + 25, a, 16, col, anchor="start")
                + bold(24, y + 47, "→ " + b, 14, LIME, anchor="start")))
figs["TheRules"] = "\n".join(rl)

# ---------- Think first: buy low, sell high ----------
C = card("Why not buy every low")
bl_buy, bl_sell, bl_rest, bl_cheap, bl_six, bl_ten, bl_cost = ordered(
    at(C, "buy at one"), at(C, "sell at seven"), at(C, "you must rest"), at(C, "cheap day"),
    at(C, "earns six"), at(C, "ten was possible"), at(C, "cost you"))
BB_, BS = 168, 13
bl = [bars(BB_, BS, 0.2)]
bl.append(pill(pcx(0), BB_ + 34, 46, "buy", LIME, d=bl_buy))
bl.append(pill(pcx(2), BB_ + 34, 46, "sell", LIME, d=bl_sell))
bl.append(bar_fill(3, BB_, BS, CORAL, bl_rest))
bl.append(pill(pcx(3), BB_ + 34, 46, "rest", CORAL, INK, d=bl_rest))
bl.append(g("pop", bl_cheap, ring(pcx(3) - 20, ptop(3, BB_, BS), 40, PRICES[3] * BS, LIME)))
bl.append(bold(pcx(3), ptop(3, BB_, BS) - 28, "cheapest", 13, LIME, cls="fade", d=bl_cheap))
bl.append(g("up", bl_six, f'<rect x="16" y="222" width="156" height="38" rx="10" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + bold(94, 246, "that rule: 6", 16, CORAL)))
bl.append(g("up", bl_ten, f'<rect x="188" y="222" width="156" height="38" rx="10" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(266, 246, "best: 10", 16, LIME)))
bl.append(caption("Selling at 7 blocked the buy at 2.", bl_cost, y=282, color=LW))
figs["BuyLowSellHigh"] = "\n".join(bl)

# ---------- the three spots ----------
FX, HX, SX = 66, 294, 180


def circle(cx, cy, r, state, label, cls="", d=None):
    fill, ink = {FREE: (LW, G), HOLD: (LIME, G), SOLD: (CORAL, INK)}[state]
    a = f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""
    fs = 13 if len(label) > 7 else 15
    return (f'<g{a}><circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>' + bold(cx, cy + 5, label, fs, ink) + "</g>")


def self_loop(cx, cy, r, color, w=2.5):
    y0 = cy - r + 3
    p0, p1 = (cx - 16, y0), (cx + 16, y0)
    a = math.atan2(46, -18)
    hx, hy = p1
    bx, by = hx - 7 * math.cos(a), hy - 7 * math.sin(a)
    px, py = -math.sin(a) * 4.2, math.cos(a) * 4.2
    return (f'<path d="M{p0[0]} {p0[1]} C{cx - 34} {y0 - 46} {cx + 34} {y0 - 46} {bx:.1f} {by:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{hx} {hy} L{bx + px:.1f} {by + py:.1f} L{bx - px:.1f} {by - py:.1f} Z" fill="{color}"/>')


# ---------- Think first: three spots ----------
C = card("What limits your choices")
ts_three, ts_hold, ts_sold, ts_free, ts_fh, ts_ff, ts_fs = ordered(
    at(C, "one of three spots"), at(C, "holding you own"), at(C, "just sold you sold"), at(C, "free you own"),
    at(C, "from holding"), at(C, "from free you wait"), at(C, "from just sold you only"))
R = 36
FY, SY = 112, 228
ts = []
for cx, cy, st, label in [(FX, FY, FREE, "free"), (HX, FY, HOLD, "holding"), (SX, SY, SOLD, "just sold")]:
    ts.append(circle(cx, cy, R, st, label, "pop", ts_three))
for cx, cy, t in [(HX, FY, ts_hold), (SX, SY, ts_sold), (FX, FY, ts_free)]:
    ts.append(g("out", t + 1.4, g("fade", t, f'<circle cx="{cx}" cy="{cy}" r="{R + 6}" fill="none" stroke="{LW}" stroke-width="3"/>')))
ts.append(bold(HX, 170, "you own a share", 12, MUT, cls="fade", d=ts_hold))
ts.append(bold(SX, 283, "tomorrow you rest", 12, CORAL, cls="fade", d=ts_sold))
ts.append(bold(FX, 170, "you may buy", 12, MUT, cls="fade", d=ts_free))
# moves
buy_a = arrow(FX + R + 6, FY, HX - R - 6, FY, LW)
sell_a = arrow(HX - 24, FY + 66, SX + 34, SY - 18, LW)
rest_a = arrow(SX - 34, SY - 18, FX + 24, FY + 66, LW)
ts.append(g("fade", ts_fh, self_loop(HX, FY, R, LW) + bold(HX, 34, "wait", 13) + sell_a + bold(268, 214, "sell", 14, anchor="start")))
ts.append(g("fade", ts_ff, self_loop(FX, FY, R, LW) + bold(FX, 34, "wait", 13) + buy_a + bold(180, FY - 10, "buy", 14)))
ts.append(g("fade", ts_fs, rest_a + bold(92, 214, "rest", 14, CORAL, anchor="end")))
figs["ThreeSpots"] = "\n".join(ts)

# ---------- The obvious way: every choice ----------
C = card("Try every choice")
ec_start, ec_d1, ec_d2, ec_d3, ec_follow, ec_keep, ec_works = ordered(
    at(C, "start free"), at(C, "on day one"), at(C, "on day two"), at(C, "day three"),
    at(C, "follow each branch"), at(C, "keep the most"), at(C, "that always works"))
LY = [32, 92, 154, 218]
XS = [dict() for _ in range(4)]
for i in range(7):
    XS[3][i] = 58 + 47 * i
for lv in (2, 1, 0):
    for k in range(len(TREE[lv])):
        kids = [XS[lv + 1][j] for j, node in enumerate(TREE[lv + 1]) if node[2] == k]
        XS[lv][k] = sum(kids) / len(kids)
NR = 17
ec = []
times = [0.3, ec_d1, ec_d2, ec_d3]   # the root is there from the start
for lv in range(1, 4):
    body = []
    labels = []
    for j, (st, m, par, mv) in enumerate(TREE[lv]):
        x1, y1, x2, y2 = XS[lv - 1][par], LY[lv - 1] + NR, XS[lv][j], LY[lv] - NR
        body.append(f'<line x1="{x1:.1f}" y1="{y1}" x2="{x2:.1f}" y2="{y2}" stroke="{MUT}" stroke-width="1.8"/>')
        u = 0.68 if lv == 3 else 0.5
        mx, my = x1 + (x2 - x1) * u, y1 + (y2 - y1) * u
        lw = len(mv) * 6 + 3
        labels.append(f'<rect x="{mx - lw / 2:.1f}" y="{my - 7:.1f}" width="{lw}" height="14" rx="4" fill="{G}"/>' + txt(round(mx, 1), round(my + 4, 1), mv, 12, LW))
    ec.append(g("fade", times[lv], "".join(body) + "".join(labels)))
ec.append(g("out", ec_d1 - 0.05, g("fade", ec_start, txt(180, 72, "start: free, no money", 13, LW))))
for lv in range(4):
    for j, (st, m, par, mv) in enumerate(TREE[lv]):
        x, y = XS[lv][j], LY[lv]
        fill, ink = {FREE: (LW, G), HOLD: (LIME, G), SOLD: (CORAL, INK)}[st]
        ec.append(g("pop", times[lv] + (0.15 if lv else 0), f'<circle cx="{x:.1f}" cy="{y}" r="{NR}" fill="{fill}"/>'
                    + bold(round(x, 1), y + 5, money(m), 14, ink, code=True)))
for lv, t in [(1, ec_d1), (2, ec_d2), (3, ec_d3)]:
    ec.append(txt(6, LY[lv] + 4, f"day {lv}", 12, MUT, anchor="start", cls="fade", d=t))
fan = "".join(f'<line x1="{XS[3][j]}" y1="{LY[3] + NR + 2}" x2="{XS[3][j] + dx}" y2="{LY[3] + NR + 13}" stroke="{MUT}" stroke-width="1.6" stroke-dasharray="3 3"/>'
              for j in range(7) for dx in (-9, 9))
ec.append(g("fade", ec_follow, fan))
for j, (lab, col) in enumerate([("free", LW), ("holding", LIME), ("just sold", CORAL)]):
    x = 62 + 100 * j
    ec.append(g("fade", 0.3, f'<circle cx="{x}" cy="263" r="6" fill="{col}"/>' + txt(x + 12, 267, lab, 13, LW, anchor="start")))
ec.append(swap_text(180, 290, ["keep the most money", "days 4 and 5: 12, then 21 branches"], [ec_keep, ec_works], fs=14, fill=LIME, code=False))
figs["EveryChoice"] = "\n".join(ec)

# ---------- The cost: the same search again ----------
C = card("The same search runs")
ss_three, ss_each, ss_money, ss_same, ss_47, ss_62 = ordered(
    at(C, "three branches"), at(C, "each one searches"), at(C, "the money so far"), at(C, "exactly the same"),
    at(C, "forty seven calls"), at(C, "thirty days take"))
ss = [txt(180, 22, "start of day 4: three branches hold a share", 13, MUT, cls="fade", d=0.3)]
PW = 108
for k, m in enumerate(HOLDING):
    px = 8 + 118 * k
    cx = px + PW / 2
    ss.append(g("fade", ss_three - 0.2 + 0.15 * k, f'<rect x="{px}" y="30" width="{PW}" height="164" rx="12" fill="{P}"/>'))
    ss.append(g("pop", ss_three + 0.15 * k, f'<circle cx="{cx}" cy="56" r="19" fill="{LIME}"/>' + bold(cx, 61, money(m), 15, G, code=True)))
    nodes = [(cx - 26, 106, HOLD), (cx + 26, 106, SOLD), (cx - 40, 158, HOLD), (cx - 12, 158, SOLD), (cx + 26, 158, FREE)]
    edges = [((cx, 75), (cx - 26, 95)), ((cx, 75), (cx + 26, 95)), ((cx - 26, 117), (cx - 40, 147)),
             ((cx - 26, 117), (cx - 12, 147)), ((cx + 26, 117), (cx + 26, 147))]
    tree = "".join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{MUT}" stroke-width="1.6"/>' for a, b in edges)
    for x, y, st in nodes:
        tree += f'<circle cx="{x}" cy="{y}" r="11" fill="{ {FREE: LW, HOLD: LIME, SOLD: CORAL}[st] }"/>'
    ss.append(g("fade", ss_each + 0.2 * k, tree))
    ss.append(txt(cx, 186, "days 4, 5", 12, MUT, cls="fade", d=ss_each + 0.2 * k))
    ss.append(g("out", ss_same, g("fade", ss_money, f'<circle cx="{cx}" cy="56" r="24" fill="none" stroke="{LW}" stroke-width="3"/>')))
    ss.append(g("pop", ss_same, f'<rect x="{px + 1}" y="31" width="{PW - 2}" height="162" rx="11" fill="none" stroke="{CORAL}" stroke-width="2.5"/>'))
ss.append(bold(180, 216, "three searches, all identical", 15, CORAL, cls="fade", d=ss_same + 0.3))
ss.append(g("up", ss_47, f'<rect x="16" y="230" width="328" height="56" rx="12" fill="{P}"/>'))
ss.append(bold(180, 252, "5 days: 47 calls", 15, LW, cls="fade", d=ss_47, code=True))
ss.append(bold(180, 276, f"30 days: {CALLS_30:,} calls", 15, CORAL, cls="fade", d=ss_62, code=True))
figs["SameSearch"] = "\n".join(ss)

# ---------- the table: three spots per day ----------
CX = [98 + 46 * k for k in range(N + 1)]
BW, BH = 34, 30
RY = {HOLD: 56, SOLD: 110, FREE: 164}
IDX = {HOLD: 0, SOLD: 1, FREE: 2}


def frame(d=0.2, prices=True):
    out = []
    for st, label in [(HOLD, "holding"), (SOLD, "just sold"), (FREE, "free")]:
        out.append(txt(8, RY[st] + 20, label, 13, {HOLD: LIME, SOLD: CORAL, FREE: LW}[st], anchor="start",
                       extra=' font-weight="600"', cls="fade", d=d))
    for k in range(N + 1):
        head = "start" if k == 0 else f"${PRICES[k - 1]}"
        if k:
            out.append(txt(CX[k], 17, f"day {k}", 12, MUT, cls="fade", d=d))
            out.append(bold(CX[k], 40, head, 15, LW, cls="fade", d=d, code=True))
        else:
            out.append(txt(CX[k], 40, head, 12, MUT, cls="fade", d=d))
    return "\n".join(out)


def tbox(k, st, state=None, label=None, cls="fade", d=0.2):
    v = ROWS[k][IDX[st]]
    label = money(v) if label is None else label
    state = state or ("off" if v == NONE else "on")
    return box(CX[k] - BW / 2, RY[st], BW, BH, label, state, 15, cls, d)


def moves(k):
    """Candidate arrows into day k: {target: [(source, value, is_winner), ...]}."""
    hold, sold, free = ROWS[k - 1]
    price = PRICES[k - 1]
    cands = {HOLD: [(HOLD, hold), (FREE, free - price)], SOLD: [(HOLD, hold + price)], FREE: [(FREE, free), (SOLD, sold)]}
    out = {}
    for tgt, cs in cands.items():
        best = max(v for _, v in cs)
        assert best == ROWS[k][IDX[tgt]]
        won = False
        res = []
        for src, v in cs:
            if v == NONE:
                continue
            w = not won and v == best
            won = won or w
            res.append((src, v, w))
        out[tgt] = res
    return out


def marrow(k, src, tgt, color, w=2.2, head=6):
    y1, y2 = RY[src] + BH / 2, RY[tgt] + BH / 2
    return arrow(CX[k - 1] + BW / 2, y1, CX[k] - BW / 2, y2, color, w, head)


def old_arrows(k, d=0.2):
    """The winning arrows into day k, drawn quietly."""
    return g("fade", d, "".join(marrow(k, s, t, MUT, 1.8, 5) for t, cs in moves(k).items() for s, _, w in cs if w))


def src_text(k, tgt):
    """The readout line for one spot on day k."""
    hold, sold, free = ROWS[k - 1]
    p = PRICES[k - 1]
    if tgt == HOLD:
        return f"holding: max({money(hold)}, {money(free)} − {p}) = {money(ROWS[k][0])}"
    if tgt == SOLD:
        return "just sold: nothing to sell yet" if hold == NONE else f"just sold: {money(hold)} + {p} = {money(ROWS[k][1])}"
    return f"free: max({money(free)}, {money(sold)}) = {money(ROWS[k][2])}"


ROWCOL = {HOLD: LIME, SOLD: CORAL, FREE: LW}
PANEL_Y = 200


def readout(t_in, t_out, k, t_lines):
    body = [flash(bold(180, PANEL_Y + 22, f"day {k}: price {PRICES[k - 1]}", 15, LW), t_in, t_out)]
    for i, tgt in enumerate((HOLD, SOLD, FREE)):
        body.append(flash(bold(180, PANEL_Y + 44 + 21 * i, src_text(k, tgt), 13, ROWCOL[tgt], code=True), t_lines[i], t_out))
    return "".join(body)


def walk_card(first, last, events, start_t=None):
    """events[k] = dict(day, hold, sold, free) times. Days before `first` are already filled."""
    out = [frame()]
    out.append(f'<rect class="fade" style="--d:0.2s" x="10" y="{PANEL_Y}" width="340" height="94" rx="12" fill="{P}"/>')
    for k in range(N + 1):
        for st in (HOLD, SOLD, FREE):
            if k < first:
                out.append(tbox(k, st, d=0.25))
            else:
                out.append(box(CX[k] - BW / 2, RY[st], BW, BH, "", "panel", 15, "fade", 0.25))
    for k in range(1, first):
        out.append(old_arrows(k, 0.3))
    if start_t is not None:
        t_free, t_none = start_t
        out.append(tbox(0, FREE, cls="pop", d=t_free))
        out.append(tbox(0, HOLD, cls="pop", d=t_none))
        out.append(tbox(0, SOLD, cls="pop", d=t_none))
        out.append(flash(bold(180, 244, "before day 1: free has 0", 16, LW), t_free, events[first]["day"] - 0.05)
                   + flash(bold(180, 268, "– means it cannot happen yet", 13, MUT), t_none, events[first]["day"] - 0.05))
    order = list(range(first, last + 1))
    for n, k in enumerate(order):
        e = events[k]
        nxt = events[order[n + 1]]["day"] - 0.05 if n + 1 < len(order) else None
        out.append(readout(e["day"], nxt, k, [e[HOLD], e[SOLD], e[FREE]]))
        out.append(g("out", nxt if nxt else 999, g("fade", e["day"], ring(CX[k] - BW / 2, 24, BW, 20, LIME, 2))))
        mv = moves(k)
        for tgt in (HOLD, SOLD, FREE):
            t = e[tgt]
            dec = t + e.get("lag", 0.55)
            for src, v, win in mv[tgt]:
                col = ROWCOL[tgt]
                cand = g("fade", t, marrow(k, src, tgt, col, 2.6, 6))
                if win:
                    out.append(g("out", dec + 0.6, cand) + g("fade", dec + 0.6, marrow(k, src, tgt, MUT, 1.8, 5)))
                else:
                    out.append(g("out", dec, cand))
            state = "off" if ROWS[k][IDX[tgt]] == NONE else "on"
            out.append(tbox(k, tgt, state, cls="pop", d=dec))
    return "\n".join(out)


# ---------- The key idea: keep only the richest ----------
C = card("Keep only the richest")
kr_three, kr_each, kr_hold, kr_sold, kr_free, kr_build, kr_dp = ordered(
    at(C, "only three spots"), at(C, "for each day"), at(C, "when holding"), at(C, "just sold or free"),
    at(C, "or free", 1), at(C, "build each day"), at(C, "this is the dynamic"))
kr = [frame(0.2)]
for st, t in [(HOLD, kr_hold), (SOLD, kr_sold), (FREE, kr_free)]:
    for k in range(N + 1):
        kr.append(box(CX[k] - BW / 2, RY[st], BW, BH, "?", "panel", 15, "fade", kr_each + 0.1 * k))
    kr.append(g("pop", t, ring(CX[1] - BW / 2, RY[st], BW, BH, ROWCOL[st])))
for k in range(1, N + 1):
    for st in (HOLD, SOLD, FREE):
        kr.append(g("fade", kr_build + 0.2 * (k - 1), arrow(CX[k - 1] + BW / 2, RY[st] + BH / 2, CX[k] - BW / 2, RY[st] + BH / 2, LW, 2.2, 5)))
kr.append(bold(180, 216, "richest money for each spot, each day", 14, LIME, cls="fade", d=kr_each + 0.6))
kr.append(g("up", kr_dp, f'<rect x="8" y="232" width="344" height="56" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(180, 256, "Coding Patterns, Part 24", 15, LIME)
            + bold(180, 277, "dynamic programming", 13, LW)))
figs["KeepRichest"] = "\n".join(kr)

# ---------- Why it works: a poorer plan never wins ----------
C = card("A poorer plan")
pn_three, pn_m, pn_same, pn_add, pn_best, pn_end, pn_keep, pn_drop = ordered(
    at(C, "three holding branches"), at(C, "minus seven"), at(C, "the same days"), at(C, "each move adds"),
    at(C, "the best still"), at(C, "they end at"), at(C, "keep minus one"), at(C, "drop the rest"))
pn = [txt(180, 22, "same spot: holding, at the end of day 3", 13, MUT, cls="fade", d=pn_three)]
for x, label in [(62, "money so far"), (178, "best still to come"), (300, "ends at")]:
    pn.append(txt(x, 46, label, 12, MUT, cls="fade", d=pn_m))
word = [pn_m, pn_m + 0.6, pn_m + 1.4]
for k, m in enumerate(HOLDING):
    y = 56 + 56 * k
    row = [g("pop", word[k], f'<rect x="32" y="{y}" width="60" height="40" rx="10" fill="{LIME}"/>' + bold(62, y + 26, money(m), 18, G, code=True)),
           g("fade", pn_add, arrow(100, y + 20, 142, y + 20, MUT, 2, 6)),
           pill(178, y + 20, 56, f"+{AHEAD}", MID, LW, 15, "pop", pn_best, code=True),
           g("fade", pn_end, arrow(214, y + 20, 266, y + 20, MUT, 2, 6)),
           g("pop", pn_end + 0.35 * k, f'<rect x="272" y="{y}" width="56" height="40" rx="10" fill="{LW}"/>' + bold(300, y + 26, str(m + AHEAD), 18, G, code=True))]
    body = "".join(row)
    if m != max(HOLDING):
        body = g("gone", pn_drop, body)
    pn.append(body)
    if m != max(HOLDING):
        pn.append(g("pop", pn_drop + 0.2, bold(343, y + 27, "✗", 18, CORAL)))
pn.append(g("fade", pn_same, bold(180, 248, "same days, same rules, same moves", 15, LW)))
pn.append(g("pop", pn_keep, ring(32, 56 + 56 * 2, 60, 40, LW, 3) + ring(272, 56 + 56 * 2, 56, 40, LW, 3)))
pn.append(caption("Keep only the richest plan.", pn_keep, y=282))
figs["PoorerNeverWins"] = "\n".join(pn)

# ---------- Why it works: the ways into each spot ----------
C = card("Each spot has only")
wi_hy, wi_buy, wi_cost, wi_sold, wi_free, wi_rest, wi_take, wi_no, wi_cool = ordered(
    at(C, "holding comes from holding"), at(C, "from buying"), at(C, "costs the price"), at(C, "just sold comes only"),
    at(C, "free comes from free"), at(C, "from resting"), at(C, "take the richer"), at(C, "no arrow goes"),
    at(C, "that is the cooldown"))
WR = 32
WY, WS = 88, 164
wi = []
for cx, cy, st, label in [(FX, WY, FREE, "free"), (HX, WY, HOLD, "holding"), (SX, WS, SOLD, "just sold")]:
    wi.append(circle(cx, cy, WR, st, label, "fade", 0.2))
h_loop = self_loop(HX, WY, WR, MID)
f_loop = self_loop(FX, WY, WR, MID)
b_a = arrow(FX + WR + 6, WY, HX - WR - 6, WY, MID)
s_a = arrow(HX - 24, WY + 26, SX + 34, WS - 8, MID)
r_a = arrow(SX - 34, WS - 8, FX + 24, WY + 26, MID)
wi.append(g("fade", 0.3, h_loop + f_loop + b_a + s_a + r_a))
wi.append(g("fade", wi_hy, self_loop(HX, WY, WR, LIME, 3.5)))
wi.append(g("fade", wi_buy, arrow(FX + WR + 6, WY, HX - WR - 6, WY, LIME, 3.5, 8) + bold(180, WY - 10, "buy: − price", 14, LIME)))
wi.append(g("fade", wi_sold, arrow(HX - 24, WY + 26, SX + 34, WS - 8, CORAL, 3.5, 8) + bold(194, 120, "sell: + price", 14, CORAL)))
wi.append(g("fade", wi_free, self_loop(FX, WY, WR, LW, 3.5)))
wi.append(g("fade", wi_rest, arrow(SX - 34, WS - 8, FX + 24, WY + 26, LW, 3.5, 8) + bold(94, 152, "rest", 14, LW, anchor="end")))
formulas = [("holding = max(holding, free − price)", LIME, wi_cost), ("just sold = holding + price", CORAL, wi_sold + 0.5),
            ("free = max(free, just sold)", LW, wi_rest + 0.4)]
wi.append(f'<rect class="fade" style="--d:{wi_hy - 0.3:.2f}s" x="10" y="210" width="340" height="80" rx="12" fill="{P}"/>')
for k, (f, col, t) in enumerate(formulas):
    wi.append(bold(180, 232 + 23 * k, f, 14, col, cls="fade", d=t, code=True))
for k, (f, col, t) in enumerate(formulas):
    wi.append(g("out", wi_no, g("fade", wi_take, f'<rect x="20" y="{219 + 23 * k}" width="320" height="18" rx="5" fill="none" stroke="{col}" stroke-width="1.5"/>')))
# the missing arrow
miss = curve((SX + 30, WS + 14), (HX + 34, 200), (HX + 10, WY + 36), CORAL, 2.5, 7, "6 5")
wi.append(g("pop", wi_no, miss))
wi.append(g("pop", wi_no + 0.4, f'<circle cx="286" cy="177" r="12" fill="{CORAL}"/>' + bold(286, 182, "✗", 15, INK)))
wi.append(bold(180, 205, "no way from just sold to holding", 13, CORAL, cls="fade", d=wi_cool))
figs["WaysIn"] = "\n".join(wi)

# ---------- The walk ----------
C = card("The table fills")
w_free, w_none = at(C, "free has zero"), at(C, "cannot happen")
ev = {1: {"day": at(C, "day one", 0, 2), HOLD: at(C, "holding buys"), SOLD: at(C, "so minus one"), FREE: at(C, "free stays zero")},
      2: {"day": at(C, "day two"), HOLD: at(C, "holding keeps"), SOLD: at(C, "just sold is"), FREE: at(C, "free stays zero", 0, 2)}}
ordered(w_free, w_none, ev[1]["day"], ev[1][HOLD], ev[1][SOLD], ev[1][FREE], ev[2]["day"], ev[2][HOLD], ev[2][SOLD], ev[2][FREE])
figs["WalkStart"] = walk_card(1, 2, ev, start_t=(w_free, w_none))

C = card("The rest day shows")
t_still = at(C, "still resting")
ev = {3: {"day": at(C, "day three"), HOLD: at(C, "holding keeps"), SOLD: at(C, "just sold is six"), FREE: at(C, "free takes")},
      4: {"day": at(C, "day four"), HOLD: at(C, "holding buys"), SOLD: at(C, "just sold is one"), FREE: at(C, "free becomes")}}
t_six = at(C, "the six from")
ordered(ev[3]["day"], ev[3][HOLD], ev[3][SOLD], ev[3][FREE], ev[4]["day"], ev[4][HOLD], t_six, t_still, ev[4][SOLD], ev[4][FREE])
wm = walk_card(3, 4, ev)
resting = g("out", ev[4][SOLD], g("pop", t_six, ring(CX[3] - BW / 2, RY[SOLD], BW, BH, CORAL, 3)
              + f'<rect x="{CX[3] - 40}" y="{RY[SOLD] + BH + 1}" width="80" height="17" rx="4" fill="{CORAL}"/>'
              + bold(CX[3], RY[SOLD] + BH + 14, "resting", 12, INK)))
figs["WalkMiddle"] = wm + "\n" + resting

C = card("Day five finds")
ev = {5: {"day": at(C, "day five"), HOLD: at(C, "holding keeps"), SOLD: at(C, "just sold is two"), FREE: at(C, "free keeps")}}
t_better, t_ten, t_never = at(C, "the better of"), at(C, "ten beats six"), at(C, "never counts")
ordered(ev[5]["day"], ev[5][HOLD], ev[5][SOLD], ev[5][FREE], t_better, t_ten, t_never)
wl = walk_card(5, 5, ev)
wl += "\n" + g("pop", t_better, ring(CX[5] - BW / 2, RY[SOLD], BW, BH, LW, 2.5) + ring(CX[5] - BW / 2, RY[FREE], BW, BH, LW, 2.5))
wl += "\n" + g("pop", t_ten, box(CX[5] - BW / 2, RY[SOLD], BW, BH, "10", "hit", 16) + ring(CX[5] - BW / 2, RY[SOLD], BW, BH, LIME, 4))
wl += "\n" + g("pop", t_never, f'<rect x="{CX[5] - BW / 2}" y="{RY[HOLD]}" width="{BW}" height="{BH}" rx="6" fill="{G}" opacity=".6"/>'
               + bold(CX[5], RY[HOLD] + 21, "✗", 20, CORAL))
figs["WalkLastDay"] = wl

# ---------- The walk: follow the winners back ----------
C = card("Follow the winners")
fb_ten, fb_hold, fb_d4, fb_free, fb_sale, fb_rest, fb_one, fb_d1, fb_plan = ordered(
    at(C, "ten came from"), at(C, "holding with two"), at(C, "a buy on day four"), at(C, "free money of four"),
    at(C, "the sale on day two"), at(C, "after one rest"), at(C, "minus one was"), at(C, "buy on day one"),
    at(C, "buy at one"))
fb = [frame()]
for k in range(N + 1):
    for st in (HOLD, SOLD, FREE):
        fb.append(tbox(k, st, d=0.25))
for k in range(1, N + 1):
    fb.append(old_arrows(k, 0.3))


def node_ring(k, st, t, color=LIME):
    return g("pop", t, ring(CX[k] - BW / 2, RY[st], BW, BH, color, 3.5))


path_arrows = [(5, HOLD, SOLD, fb_hold), (4, FREE, HOLD, fb_d4), (3, SOLD, FREE, fb_sale + 0.3),
               (2, HOLD, SOLD, fb_one), (1, FREE, HOLD, fb_d1)]
fb.append(node_ring(5, SOLD, fb_ten))
for k, src, tgt, t in path_arrows:
    assert any(s == src and w for s, _, w in moves(k)[tgt]), (k, src, tgt)
    fb.append(g("fade", t, marrow(k, src, tgt, LIME, 4, 8)))
for k, st, t in [(4, HOLD, fb_hold + 0.3), (3, FREE, fb_free), (2, SOLD, fb_sale), (1, HOLD, fb_one + 0.2), (0, FREE, fb_d1 + 0.2)]:
    fb.append(node_ring(k, st, t))
t_plan = [at(C, "buy at one", 0), at(C, "sell at five"), at(C, "rest buy", 0), at(C, "buy at two"), at(C, "sell at eight")]
ordered(*t_plan)
fb.append(f'<rect class="fade" style="--d:{fb_hold - 0.4:.2f}s" x="10" y="208" width="340" height="82" rx="12" fill="{P}"/>')
for k, ((label, col), t) in enumerate(zip([("buy $1", LIME), ("sell $5", LIME), ("rest", CORAL), ("buy $2", LIME), ("sell $8", LIME)], t_plan)):
    fb.append(pill(45 + 67.5 * k, 236, 62, label, col, G if col == LIME else INK, 13, "pop", t, code=True))
fb.append(bold(180, 276, "(5 − 1) + (8 − 2) = 10", 17, LIME, cls="fade", d=t_plan[-1] + 0.6, code=True))
fb.append(flash(bold(180, 236, "trace back from the 10", 15, LW), fb_hold, t_plan[0] - 0.05))
figs["FollowBack"] = "\n".join(fb)

# ---------- Save space ----------
C = card("Only yesterday's")
tn_five, tn_older, tn_keep, tn_replace, tn_table = ordered(
    at(C, "day five was built"), at(C, "older days"), at(C, "keep just three"), at(C, "replace all three"),
    at(C, "the table becomes"))
tn = [frame()]
for k in range(N + 1):
    for st in (HOLD, SOLD, FREE):
        el = tbox(k, st, d=0.25)
        if k <= 3:
            el = g("gone", tn_older + 0.1 * k, el)
        tn.append(el)
tn.append(g("fade", tn_five, "".join(marrow(5, s, t, LIME, 3, 7) for t, cs in moves(5).items() for s, _, w in cs)))
tn.append(g("fade", tn_five, ring(CX[4] - BW / 2, RY[HOLD], BW, RY[FREE] + BH - RY[HOLD], LW)))
step = max(0.45, (tn_table - tn_keep) / 6)
ROLL = [tn_keep + step * i for i in range(N + 1)]
for j, (st, label) in enumerate([(HOLD, "hold"), (SOLD, "sold"), (FREE, "free")]):
    x = 62 + 118 * j
    tn.append(g("up", tn_keep - 0.3, f'<rect x="{x - 50}" y="212" width="100" height="56" rx="10" fill="{P}" stroke="{ROWCOL[st]}" stroke-width="2"/>'
                + txt(x, 231, label, 13, MUT, code=True)))
    tn.append(swap_text(x, 259, [money(r[IDX[st]]) for r in ROWS], ROLL, fs=22, fill=ROWCOL[st]))
tn.append(caption("3 numbers, not a whole table", tn_table, y=288, color=LIME, fs=14))
figs["ThreeNumbers"] = "\n".join(tn)


# ---------- code ----------
def code_window(lines, y0=10, h=None, fs=13, lh=22, d0=0.2, hl=(), hl_t=None):
    """lines: list of (indent_level, [(text, color), ...])."""
    h = h or (len(lines) * lh + 34)
    assert y0 + h <= 292, (y0, h)
    out = [f'<rect x="8" y="{y0}" width="344" height="{h}" rx="12" fill="{P}" stroke="{MID}" stroke-width="2"/>',
           f'<circle cx="26" cy="{y0 + 14}" r="4" fill="{CORAL}"/><circle cx="40" cy="{y0 + 14}" r="4" fill="{MUT}"/><circle cx="54" cy="{y0 + 14}" r="4" fill="{LIME}"/>']
    for i, (ind, parts) in enumerate(lines):
        y = y0 + 40 + i * lh
        n = sum(len(t) for t, _ in parts)
        assert 22 + 16 * ind + n * fs * 0.6 <= 348, (ind, parts)
        if i in hl:
            t_in, t_out = hl_t[i]
            out.append(flash(f'<rect x="14" y="{y - 15}" width="332" height="{lh - 1}" rx="4" fill="{MID}"/>', t_in, t_out))
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
        out.append(f'<text class="fade code" style="--d:{d0 + 0.08 * i:.2f}s" x="{22 + 16 * ind}" y="{y}" font-size="{fs}" fill="{LW}">{spans}</text>')
    return "\n".join(out)


KW = {"def", "for", "in", "return"}
SRC = open(os.path.join(HERE, "solution.py")).read()
CODE_SHOWN = []


def colour_line(l):
    parts = []
    for tok in re.split(r"(\s+)", l.strip()):
        if not tok:
            continue
        col = LIME if tok in KW else LW
        if parts and parts[-1][1] == col:
            parts[-1] = (parts[-1][0] + tok, col)
        else:
            parts.append((tok, col))
    return parts


def source_of(func):
    src = SRC.split("\n")
    start = next(i for i, l in enumerate(src) if l.startswith(f"def {func}("))
    body = [src[start]]
    for l in src[start + 1:]:
        if l and not l.startswith(" "):
            break
        body.append(l)
    while body and not body[-1].strip():
        body.pop()
    return body


def code_lines(body):
    CODE_SHOWN.extend(body)
    return [((len(l) - len(l.lstrip())) // 4, colour_line(l)) for l in body]


C = card("Three numbers and one loop")
cd_start, cd_free, cd_price, cd_together, cd_answer = ordered(
    at(C, "holding and just sold start"), at(C, "free starts"), at(C, "for each price"), at(C, "from the old ones"),
    at(C, "the answer is"))
final = code_lines(source_of("max_profit"))
assert len(final) == 10, len(final)
hl_t = {1: (cd_start, cd_free - 0.05), 2: (cd_free, cd_price - 0.05), 3: (cd_price, cd_together - 0.05)}
for i in range(4, 9):
    hl_t[i] = (cd_together, cd_answer - 0.05)
hl_t[9] = (cd_answer, None)
figs["Code"] = (code_window(final, y0=4, fs=14, lh=22, hl=tuple(hl_t), hl_t=hl_t) + "\n"
                + caption("max_profit([1, 5, 7, 2, 8]) returns 10", cd_answer, y=290, color=MUT, fs=13))

# ---------- The cost ----------
C = card("From millions")
cs_30, cs_loop, cs_5000, cs_digits, cs_steps, cs_three = ordered(
    at(C, "for thirty days"), at(C, "the loop takes thirty"), at(C, "five thousand days"), at(C, "number over"),
    at(C, "five thousand steps"), at(C, "three numbers"))


def bar(y, v, top, color, d, min_w=2):
    w = max(min_w, 328 * v / top)
    return f'<rect class="grow" style="--d:{d:.2f}s" x="16" y="{y}" width="{w:g}" height="20" rx="{min(5, w / 2):g}" fill="{color}"/>'


cs = [bold(16, 24, "30 days, drawn to scale", 14, LW, anchor="start", cls="fade", d=cs_30 - 0.3),
      bar(34, CALLS_30, CALLS_30, CORAL, cs_30),
      bold(344, 72, f"{CALLS_30:,} calls", 15, CORAL, anchor="end", cls="fade", d=cs_30 + 0.9),
      bar(82, 30, CALLS_30, LIME, cs_loop),
      bold(30, 98, "30 steps", 15, LIME, anchor="start", cls="fade", d=cs_loop + 0.3),
      bold(16, 142, "5,000 days", 14, LW, anchor="start", cls="fade", d=cs_5000),
      bar(152, 1, 1, CORAL, cs_digits - 0.2),
      bold(344, 190, f"a {DIGITS:,}-digit number of calls", 15, CORAL, anchor="end", cls="fade", d=cs_digits + 0.6),
      f'<rect class="grow" style="--d:{cs_steps:.2f}s" x="16" y="200" width="2" height="20" rx="1" fill="{LIME}"/>',
      bold(30, 216, "5,000 steps", 15, LIME, anchor="start", cls="fade", d=cs_steps + 0.3),
      txt(16, 266, "memory:", 14, MUT, anchor="start", cls="fade", d=cs_three - 0.2)]
for j, st in enumerate((HOLD, SOLD, FREE)):
    cs.append(box(90 + 70 * j, 246, 60, 30, ["hold", "sold", "free"][j], st, 14, "pop", cs_three + 0.15 * j))
figs["Cost"] = "\n".join(cs)

# ---------- Watch out: separate lines lose the rest day ----------
C = card("Update all three")
sl_lines, sl_read, sl_next, sl_gone, sl_12, sl_10 = ordered(
    at(C, "written as three"), at(C, "reads today's sale"), at(C, "the next day's buy"), at(C, "the rest day is gone"),
    at(C, "gives twelve"), at(C, "the right answer"))
slip = source_of("max_profit_one_at_a_time")
loop = slip[slip.index("    for price in prices:") + 1:-1]
assert [l.strip() for l in loop] == ["hold = max(hold, free - price)", "sold = hold + price", "free = max(free, sold)"]
CODE_SHOWN.extend(loop)
sl = [f'<rect class="fade" style="--d:0.2s" x="8" y="8" width="344" height="92" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>']
sl.append(f'<rect class="fade" style="--d:{sl_read:.2f}s" x="16" y="68" width="328" height="24" rx="5" fill="{CORAL}" opacity=".35"/>')
for k, l in enumerate(loop):
    sl.append(txt(24, 34 + 26 * k, l.strip(), 15, LW, anchor="start", cls="fade", d=sl_lines + 0.25 * k, code=True))
slip_rows = [(NONE, NONE, 0)]
for p in PRICES:
    hold, sold, free = slip_rows[-1]
    hold = max(hold, free - p)
    sold = hold + p
    free = max(free, sold)
    slip_rows.append((hold, sold, free))
assert slip_rows[3][2] == 6 and slip_rows[4][0] == 4 and max(slip_rows[5][1], slip_rows[5][2]) == 12
for x, head, a, b, t in [(12, "day 3: sell at 7", "free = 6", "today's sale!", sl_read + 0.3), (196, "day 4: buy at 2", "holding = 6 − 2", "no rest at all", sl_next)]:
    sl.append(g("up", t, f'<rect x="{x}" y="114" width="152" height="76" rx="10" fill="{P}"/>'
                + bold(x + 76, 134, head, 13, MUT) + bold(x + 76, 157, a, 15, LW, code=True)
                + bold(x + 76, 179, b, 13, CORAL)))
sl.append(g("fade", sl_next, arrow(166, 152, 194, 152, CORAL, 2.5, 7)))
sl.append(g("shake", sl_gone + 0.2, g("fade", sl_gone, bold(180, 214, "the rest day is gone", 16, CORAL))))
sl.append(g("pop", sl_12, f'<rect x="24" y="230" width="148" height="56" rx="12" fill="{P}" stroke="{CORAL}" stroke-width="2"/>'
            + bold(98, 267, "12 ✗", 28, CORAL, code=True)))
sl.append(g("pop", sl_10, f'<rect x="188" y="230" width="148" height="56" rx="12" fill="{P}" stroke="{LIME}" stroke-width="2"/>'
            + bold(262, 267, "10 ✓", 28, LIME, code=True)))
figs["SeparateLines"] = "\n".join(sl)

# ---------- write ----------
yaml_figs = {SHORT["cover"]["figure"]} | {c["figure"] for c in SHORT["cards"] if "figure" in c}


def pascal(name):
    return "".join(p.capitalize() for p in name.split("/")[1].split("-"))


want = {pascal(f) for f in yaml_figs}
assert want == set(figs), (want ^ set(figs))
# the code on the cards must match the tested file line for line
for l in CODE_SHOWN:
    assert l.strip() == "" or l in SRC.split("\n"), l
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert 'id="' not in body, name
    for m in re.finditer(r'<[^>]*\bclass="[^"]*"[^>]*\bclass="', body):
        raise SystemExit(f"{name}: two class attributes: {m.group(0)[:80]}")
    for m in re.finditer(r'font-size="([\d.]+)"', body):
        assert float(m.group(1)) >= 12, (name, m.group(0))
    with open(os.path.join(OUT, f"{name}.astro"), "w") as f:
        f.write(body.strip() + "\n")
print(len(figs), "figures;", "narration timings" if WORDS else "estimated timings")
