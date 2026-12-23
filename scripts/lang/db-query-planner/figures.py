"""Generate the db-query-planner short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/db-query-planner/figures.py \
           src/components/shorts/figures/db-query-planner
Every number comes from sims/. Animation timings come from the narration's word
timings in public/shorts/db-query-planner/audio/manifest.json; without it,
placeholders are used.
"""
import contextlib
import io
import json
import os
import random
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
with contextlib.redirect_stdout(io.StringIO()):
    import _toy as t  # noqa: E402
    import correlated as CR  # noqa: E402
    import crossover as XO  # noqa: E402
    import general as GE  # noqa: E402
    import plans as PL  # noqa: E402
    import stale as ST  # noqa: E402

OUT = sys.argv[1]
SLUG = "db-query-planner"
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
    for title in TITLES:
        tw = [norm(w) for w in title.split()]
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
    return f'<g class="{cls}" style="--d:{max(d, 0):.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def out(d, inner):
    return g("out", d, inner)


def during(t_in, t_out, inner):
    return out(max(t_out, t_in + 0.4), fade(t_in, inner))


def rise(d, dx, dy, inner):
    """Appear at d, sliding in from (dx, dy) away."""
    return fade(d, g("move", d, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None, cls=""):
    c = " ".join(k for k in ("code" if code else "", cls) if k)
    c = f' class="{c}"' if c else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle", code=False):
    return txt(x, y, s, fs, fill, anchor, code, 600)


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{s}/>'


def drawn(path, d, color=LIME, w=3):
    """A path that draws itself at d and is hidden before it."""
    return fade(d, f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def head_r(x, y, color):
    return f'<path d="M{x:g} {y:g} l-8 -5 v10 z" fill="{color}"/>'


def cross(x, y, r=8, color=CORAL):
    return line(x - r, y - r, x + r, y + r, color, 4) + line(x - r, y + r, x + r, y - r, color, 4)


def chip(cx, y, s, w, fill=LW, ink=G, fs=13, h=28, code=False, stroke=None):
    return rect(cx - w / 2, y, w, h, fill, 8, stroke) + bold(cx, y + h / 2 + fs * 0.36, s, fs, ink, code=code)


def caption(s, d, color=LIME, y=288, fs=14):
    return fade(d, bold(180, y, s, fs, color))


def num(v):
    return f"{v:,.0f}"


# ---------- a plan tree: a join on top of two inputs ----------
TREE = {t.SCAN: ("hash join", "scan", "prices"), t.HASH: ("hash join", "index", "prices"), t.LOOP: ("loop join", "index", "lookup")}


def tree(cx, y, plan):
    join, left, right = TREE[plan]
    s = line(cx, y + 26, cx - 27, y + 46, MUT) + line(cx, y + 26, cx + 27, y + 46, MUT)
    s += rect(cx - 42, y, 84, 26, P, 7, MID) + bold(cx, y + 18, join, 13)
    s += rect(cx - 53, y + 46, 51, 24, MID, 6) + txt(cx - 27.5, y + 62, left, 12, LW)
    s += rect(cx + 2, y + 46, 51, 24, MID, 6) + txt(cx + 27.5, y + 62, right, 12, LW)
    return s


def price_tag(cx, y, value, fill=P, ink=LW, stroke=MID):
    return rect(cx - 38, y, 76, 28, fill, 8, stroke) + bold(cx, y + 20, value, 15, ink, code=True)


def lit_frame(cx, y, h, color=LIME):
    return rect(cx - 57, y - 6, 114, h, "none", 10, color, 3)


XS = {t.SCAN: 63, t.HASH: 180, t.LOOP: 297}
figs = {}
WANTED = int(GE.eight / t.JUMP_PAGE)          # pages wanted in the second case
OLD_ONE_IN = round(1 / ST.share)              # Alice's share before the backfill
NEW_ONE_IN = round(t.ROWS / PL.fresh)         # and with fresh statistics
HOT_ONE_IN = round(1 / CR.share_hot)
USDC_ONE_IN = round(1 / CR.share_usdc)

# ---------- cover ----------
f = [chip(180, 10, "value Alice's transfers", 240, LW, G, 15, 34)]
for i, p in enumerate(t.PLANS):
    x = XS[p]
    f.append(fade(0.3 + i * 0.3, line(180, 44, x, 92, LIME if p == t.LOOP else MID, 3) + tree(x, 92, p)))
    best = p == t.LOOP
    f.append(pop(1.2 + i * 0.3, price_tag(x, 180, num(PL.work[p]), LIME if best else P, G if best else LW, LIME if best else MID)))
f.append(fade(2.3, lit_frame(XS[t.LOOP], 92, 122)))
f.append(fade(2.5, txt(180, 236, "cost in our toy model", 13, MUT)))
f.append(caption("one query, many plans", 2.8, y=276, fs=18))
figs["Cover"] = "\n".join(f)

# ---------- 2: same query, suddenly slow ----------
ttr = T(2, "each transfer", 2.0)
tw = T(2, "worth that day", 3.0)
tj = T(2, "joins her", 4.0)
tq = T(2, "It was quick", 4.0)
tb = T(2, "a backfill", 6.0)
tc = T(2, "crawls", 8.0)
tn = T(2, "did not change", 10.0)
tdid = T(2, "What did", 11.0)
f = [chip(180, 8, "Alice's transfers + prices", 250, LW, G, 14, 32)]
GX, GY, COLS, NROWS = 22, 100, 20, 7


def pcell(i, color):
    r, c = divmod(i, COLS)
    return rect(GX + c * 16, GY + r * 15, 13, 12, color, 2)


f.append(fade(ttr, txt(GX, 90, "transfers table", 13, MUT, "start")))
f.append(fade(ttr + 0.3, pcell(0, LW) + pcell(1, LW)))
# what each transfer was worth: the join with the price table
f.append(during(tw, tb - 0.3, rect(210, 100, 128, 70, P, 9, MID) + txt(274, 122, "price table", 13, LW) +
                "".join(rect(222, 132 + k * 11, 104, 7, MID, 2) for k in range(3))))
f.append(during(tj, tb - 0.3, drawn("M56 106 C 110 106 130 135 204 135", tj, LIME, 3) + head_r(210, 135, LIME) + txt(130, 154, "join", 14, LIME, weight=600)))
f.append(during(tq, tc - 0.3, chip(180, 228, f"{t.OLD_ROWS} rows: quick ✓", 180, LIME, G, 15, 34)))
step = 1.2 / (COLS * NROWS)
f.append("".join(fade(tb + i * step, pcell(i, MID)) for i in range(2, COLS * NROWS)))
f.append(pop(tb + 0.3, txt(338, 90, "+ old blocks", 13, LIME, "end", weight=600)))
sweep_step = max(tn - tc, 1.4) / NROWS
f.append("".join(fade(tc + r * sweep_step, "".join(pcell(r * COLS + c, CORAL) for c in range(COLS))) for r in range(NROWS)))
f.append(pop(tc + 0.4, chip(180, 228, f"{t.ROWS:,} rows: slow ✗", 200, CORAL, INK, 15, 34)))
f.append(pop(tn, chip(100, 268, "query: the same", 150, P, LW, 13, 28, stroke=MID)))
f.append(pop(tdid, chip(264, 268, "so what did?", 130, LIME, G, 13, 28)))
figs["SameQuerySlow"] = "\n".join(f)

# ---------- 4: you say what, not how ----------
tm = T(4, "map app", 0.8)
tnm = T(4, "name the place", 2.0)
tsql = T(4, "SQL works", 4.0)
task = T(4, "owner's city", 6.0)
tnev = T(4, "never say", 8.0)
tpl = T(4, "query planner", 11.0)
f = [fade(tm, f'<circle cx="32" cy="160" r="12" fill="{LW}"/>' + txt(32, 192, "you", 13, LW))]
f.append(pop(tnm, f'<circle cx="328" cy="160" r="12" fill="{LIME}"/>' + txt(328, 192, "rows", 13, LW)))
routes = [("M44 152 C 100 70 260 70 316 152", "owners first", 64), ("M46 160 L 314 160", "index or not?", 148),
          ("M44 168 C 100 250 260 250 316 168", "loop or hash?", 236)]
for i, (path, label, ly) in enumerate(routes):
    d = tnm + 0.4 + i * 0.3
    f.append(drawn(path, d, MID, 4))
for i, (path, label, ly) in enumerate(routes):
    f.append(fade(tnev + i * 0.6, rect(124, ly - 4, 112, 24, G, 6) + txt(180, ly + 13, label, 13, MUT)))
f.append(pop(tsql, rect(30, 8, 300, 46, P, 8, MID) + txt(44, 28, "SELECT owner, city", 14, LW, "start", code=True) +
             txt(44, 46, "FROM accounts JOIN owners ...", 14, LW, "start", code=True)))
f.append(fade(task, rect(30, 8, 300, 46, "none", 8, LIME, 3)))
f.append(drawn(routes[0][0], tpl, LIME, 5))
f.append(pop(tpl + 0.5, chip(180, 262, "query planner picks the route", 260, LIME, G, 14, 32)))
figs["WhatNotHow"] = "\n".join(f)

# ---------- 5: read it all, or jump ----------
tten = T(5, "ten pages", 0.8)
tone = T(5, "jumps to one page", 3.0)
tpr = T(5, "prices a jumped page", 5.0)
tord = T(5, "read in order", 7.0)
tbeat = T(5, "four beats ten", 9.0)
teight = T(5, "eight pages", 11.0)
t32 = T(5, "thirty two", 13.0)
tall = T(5, "Reading everything", 15.0)
PX = lambda i: 14 + i * 34
assert GE.PAGES == 10  # the shelf is laid out for ten


def shelf(y, color=MID):
    return "".join(rect(PX(i), y, 28, 34, color, 4) + txt(PX(i) + 14, y + 22, str(i + 1), 12, MUT) for i in range(GE.PAGES))


def lit(y, i, d, color=LIME, ink=G):
    return pop(d, rect(PX(i), y, 28, 34, color, 4) + bold(PX(i) + 14, y + 22, str(i + 1), 12, ink))


def origin(y, d):
    return fade(d, chip(180, y - 46, "index", 58, P, LW, 12, 20, stroke=MID))


def hop(y, i, d, color):
    x = PX(i) + 14
    return drawn(f"M180 {y - 26} Q {(180 + x) / 2:g} {y - 30} {x:g} {y - 3}", d, color, 2.5)


f = [fade(tten, txt(14, 22, "want 1 page", 14, LW, "start", weight=600) + shelf(52))]
f.append(origin(52, tone - 0.2))
f.append(hop(52, 6, tone, LIME))
f.append(lit(52, 6, tone + 0.4))
f.append(pop(tpr, txt(346, 22, f"jump costs {GE.one:.0f}", 14, LIME, "end", weight=600)))
f.append(fade(tord, "".join(line(PX(i) + 2, 93, PX(i) + 26, 93, MUT, 3) for i in range(GE.PAGES)) + txt(180, 112, f"read all {GE.PAGES} in order: {GE.scan:.0f}", 13, MUT)))
f.append(pop(tbeat, chip(180, 116, f"{GE.one:.0f} beats {GE.scan:.0f}: jump", 170, LIME, G, 14, 28)))
f.append(fade(teight, txt(14, 170, f"want {WANTED} pages", 14, LW, "start", weight=600) + shelf(194)))
f.append(origin(194, teight + 0.2))
WANT = [4, 0, 7, 2, 9, 5, 1, 8]
assert len(WANT) == WANTED == len(set(WANT))
for k, i in enumerate(WANT):
    d = teight + 0.3 + k * 0.18
    f.append(during(d, d + 0.55, hop(194, i, d, CORAL)))
    f.append(lit(194, i, d + 0.25, CORAL, INK))
f.append(pop(t32, txt(346, 170, f"{WANTED} jumps: {GE.eight:.0f}", 14, CORAL, "end", weight=600)))
f.append("".join(fade(tall + i * 0.09, line(PX(i) + 2, 235, PX(i) + 26, 235, LIME, 5)) for i in range(GE.PAGES)))
f.append(pop(tall + 0.9, chip(180, 250, f"read all: {GE.scan:.0f}. Just scan.", 210, LIME, G, 14, 32)))
figs["ReadOrJump"] = "\n".join(f)


# ---------- accounts and owners ----------
def acc(x, y, i, owner, fill=P, ink=LW, w=108):
    return rect(x, y, w, 30, fill, 6, MID) + txt(x + 12, y + 20, str(i), 13, ink, "start", code=True) + bold(x + 36, y + 20, owner, 14, ink, "start")


def own(x, y, name, city, w=112):
    return rect(x, y, w, 30, P, 6, MID) + bold(x + 10, y + 20, name, 14, LW, "start") + txt(x + w - 10, y + 20, city, 13, MUT, "end")


AY = lambda k: 56 + k * 40
city_of = dict(GE.OWNERS)

# ---------- 6: nested loop ----------
teach = T(6, "Take each account", 1.0)
tfind = T(6, "find its owner", 2.5)
tq = T(6, "quick", 5.0)
tmil = T(6, "a million rows", 7.0)
OY = [76, 148]
f = [txt(62, 40, "accounts", 14, MUT), txt(214, 40, "owners", 14, MUT), txt(316, 40, "found", 14, MUT)]
for k, (i, o) in enumerate(GE.ACCOUNTS):
    f.append(acc(8, AY(k), i, o))
for k, (n, c) in enumerate(GE.OWNERS):
    f.append(own(158, OY[k], n, c))
gap = max((tq - teach) / 4, 0.7)
for k, (i, o) in enumerate(GE.ACCOUNTS):
    d = teach + k * gap
    j = [n for n, _ in GE.OWNERS].index(o)
    f.append(during(d, d + gap - 0.3, rect(8, AY(k), 108, 30, "none", 6, LIME, 3) + rect(158, OY[j], 112, 30, "none", 6, LIME, 3)))
    f.append(during(d + 0.2, d + gap - 0.3, drawn(f"M118 {AY(k) + 15} L 148 {OY[j] + 15}", d + 0.2) + head_r(156, OY[j] + 15, LIME)))
    f.append(pop(d + 0.5, bold(316, AY(k) + 20, city_of[o], 14, LIME)))
    count = bold(214, 240, f"searches: {k + 1}", 16)
    f.append(during(d, d + gap - 0.3, count) if k < 3 else fade(d, count))
f.append(pop(tq + 0.3, txt(214, 208, "few rows: quick ✓", 13, LIME, weight=600)))
f.append(pop(tmil, rect(20, 252, 320, 36, CORAL, 9) + bold(180, 275, "1,000,000 rows: 1,000,000 searches", 14, INK)))
figs["LoopJoin"] = "\n".join(f)

# ---------- 7: hash join ----------
tread = T(7, "reads the owners once", 1.0)
ttab = T(7, "lookup table", 2.5)
trun = T(7, "runs the accounts", 5.0)
tchk = T(7, "one quick check", 6.5)
tcost = T(7, "Building costs", 8.0)
tpay = T(7, "pays off", 10.0)
f = [txt(62, 40, "accounts", 14, MUT), fade(tread - 0.4, txt(286, 40, "owners", 14, MUT))]
for k, (i, o) in enumerate(GE.ACCOUNTS):
    f.append(acc(8, AY(k), i, o))
HY = {"Bob": 164, "Alice": 204}
for k, (n, c) in enumerate(GE.OWNERS):
    f.append(fade(tread - 0.4 + k * 0.1, own(232, AY(k), n, c)))
f.append(fade(ttab, rect(164, 134, 184, 112, P, 10, LIME) + bold(256, 154, "lookup table, in memory", 13, LIME)))
for k, (n, c) in enumerate(GE.OWNERS):
    f.append(rise(ttab + 0.4 + k * 0.4, 62, AY(k) - HY[n], rect(194, HY[n], 124, 30, MID, 6) + bold(204, HY[n] + 20, n, 14, LW, "start") + txt(308, HY[n] + 20, c, 13, LW, "end")))
gap = max((tcost - trun) / 4, 0.55)
for k, (i, o) in enumerate(GE.ACCOUNTS):
    d = trun + k * gap
    f.append(during(d, d + gap - 0.3, rect(8, AY(k), 108, 30, "none", 6, LIME, 3) + drawn(f"M118 {AY(k) + 15} C 160 {AY(k) + 15} 158 {HY[o] + 15} 190 {HY[o] + 15}", d) +
                    rect(194, HY[o], 124, 30, "none", 6, LIME, 3)))
    f.append(pop(d + 0.35, bold(136, AY(k) + 20, city_of[o], 13, LIME)))
f.append(pop(tcost, chip(98, 254, "build once", 130, LW, G, 14, 32)))
f.append(pop(tpay, chip(262, 254, "then 1 check a row", 160, LIME, G, 14, 32)))
figs["HashJoin"] = "\n".join(f)

# ---------- 8: merge join ----------
tsort = T(8, "sorted by owner", 1.0)
tfin = T(8, "two fingers", 3.0)
tzip = T(8, "like merging", 4.5)
tonce = T(8, "read once", 6.5)
tidx = T(8, "already arrive", 8.5)
left = sorted(GE.ACCOUNTS, key=lambda a: a[1])
right = sorted(GE.OWNERS)
RY = {name: (AY(0) + AY(1)) / 2 if name == "Alice" else (AY(2) + AY(3)) / 2 for name, _ in right}
f = [txt(78, 40, "accounts", 14, MUT), txt(282, 40, "owners", 14, MUT)]
for k, (i, o) in enumerate(left):
    d = tsort + k * 0.1
    start = [a[0] for a in GE.ACCOUNTS].index(i)
    f.append(g("move", d, acc(24, AY(k), i, o), f";--dx:0px;--dy:{AY(start) - AY(k):g}px"))
for n, c in right:
    f.append(own(226, RY[n], n, c))
f.append(pop(tsort + 0.8, chip(180, 6, "both sorted by owner", 190, P, LIME, 13, 22, stroke=LIME)))
gap = max((tonce - tzip) / 4, 0.5)
times = [tfin] + [tzip + k * gap for k in range(1, 4)]
for k, (i, o) in enumerate(left):
    d, until = times[k], times[k + 1] - 0.3 if k < 3 else 99
    f.append(during(d, until, f'<path d="M20 {AY(k) + 15} l-12 -8 v16 z" fill="{LIME}"/>' +
                    f'<path d="M340 {RY[o] + 15} l12 -8 v16 z" fill="{LIME}"/>' + rect(24, AY(k), 108, 30, "none", 6, LIME, 3)))
    f.append(drawn(f"M134 {AY(k) + 15} C 180 {AY(k) + 15} 180 {RY[o] + 15} 224 {RY[o] + 15}", d + 0.2, LW, 2.5))
f.append(pop(tonce, chip(180, 228, "each side read once ✓", 200, LIME, G, 14, 32)))
f.append(pop(tidx, chip(180, 266, "an index can give this order", 250, P, LW, 13, 28, stroke=MID)))
figs["MergeJoin"] = "\n".join(f)

# ---------- 9: statistics come from a sample ----------
trx = T(9, "receiver index", 0.8)
ttry = T(9, "cannot try", 1.0)
tstat = T(9, "statistics", 3.5)
tsam = T(9, "a sample", 5.0)
tmany = T(9, "How many rows", 7.0)
tcom = T(9, "how common", 8.5)
tfr = T(9, "Fresh ones", 11.0)
f = [during(ttry, tsam - 0.3, txt(180, 22, "too slow to try every plan", 14, CORAL, weight=600))]
f.append(fade(tsam, txt(180, 22, "sample, not the whole table", 14, LIME, weight=600)))
f.append(during(trx, ttry - 0.3, chip(180, 8, "receiver index, from part twelve", 270, P, LW, 13, 22, stroke=MID)))
SX, SY = 24, 36
cells = [(SX + c * 16, SY + r * 14) for r in range(6) for c in range(20)]
f.append("".join(rect(x, y, 13, 11, MID, 2) for x, y in cells))
picks = random.Random(7).sample(range(len(cells)), 18)
for k, i in enumerate(picks):
    x, y = cells[i]
    f.append(pop(tsam + 0.2 + k * 0.07, rect(x, y, 13, 11, LIME, 2)))
f.append(drawn("M180 122 L180 146", tstat if tstat > tsam else tsam + 1.2))
f.append(fade(tstat, rect(36, 148, 288, 92, P, 10, MID) + bold(50, 170, "statistics: transfers", 14, LIME, "start")))
f.append(fade(tmany, txt(50, 198, "rows in all", 14, MUT, "start") + bold(310, 198, f"{t.ROWS:,}", 15, LW, "end", code=True)))
alice_share = t.ALICE_ROWS / t.ROWS
assert round(1 / alice_share) == 10_000
f.append(fade(tcom, txt(50, 224, "Alice's share", 14, MUT, "start") + bold(310, 224, f"1 in {round(1 / alice_share):,}", 15, LW, "end", code=True)))
f.append(pop(tfr, chip(180, 254, f"estimate: Alice has about {PL.fresh}", 280, LIME, G, 15, 36)))
figs["SampleStats"] = "\n".join(f)

# ---------- 10: three plans, three price tags ----------
tcand = T(10, "builds candidates", 1.0)
tsc = T(10, "Read every transfer", 3.0)
thi = T(10, "use the receiver index", 5.5)
tlp = T(10, "look up each price", 8.0)
tcost = T(10, "they cost", 10.0)
c1 = T(10, "four thousand", 11.0)
c2 = T(10, "eight hundred", 12.5)
c3 = T(10, "one hundred and sixty", 13.5)
twin = T(10, "The loop wins", 15.0)
f = [chip(180, 8, "value Alice's transfers", 230, LW, G, 14, 32)]
for p, d, label, price_at in ((t.SCAN, tsc, "read all", c1), (t.HASH, thi, "index", c2), (t.LOOP, tlp, "index + loop", c3)):
    x = XS[p]
    f.append(drawn(f"M180 40 L{x} 86", max(d - 0.3, tcand), MID, 3))
    f.append(fade(d, tree(x, 86, p)))
    f.append(pop(price_at, price_tag(x, 174, num(PL.work[p]))))
f.append(fade(tcost, txt(180, 230, "cost in our toy: lower is better", 13, MUT)))
f.append(pop(twin, lit_frame(XS[t.LOOP], 86, 122) + price_tag(XS[t.LOOP], 174, num(PL.work[t.LOOP]), LIME, G, LIME)))
f.append(caption("cheapest plan runs", twin + 0.4, y=272, fs=16))
figs["ThreePlans"] = "\n".join(f)

# ---------- 11: the winner changes with the row count ----------
tdep = T(11, "depends on how many", 1.0)
tadd = T(11, "adds a lookup", 3.0)
tfix = T(11, "fixed price", 5.5)
tlo = T(11, "below about", 8.0)
thash = T(11, "Past that", 11.0)
tsc = T(11, "Past a thousand", 13.0)
NMAX, CMAX = 1300, 11000
CX = lambda n: 40 + n / NMAX * 308
CY = lambda c: 214 - c / CMAX * 180
e1, e2 = XO.loop_until, XO.hash_until


def curve(p, a=0, b=NMAX):
    return f"M{CX(a):.1f} {CY(t.cost(p, a)):.1f} L{CX(b):.1f} {CY(t.cost(p, b)):.1f}"


assert t.cost(t.LOOP, NMAX) < CMAX
f = [line(40, 214, 350, 214, MUT), line(40, 214, 40, 26, MUT)]
f.append(txt(46, 30, "cost", 13, MUT, "start") + txt(348, 207, "rows →", 12, MUT, "end"))
f.append(pop(tdep, f'<circle cx="{CX(t.ALICE_ROWS):.1f}" cy="214" r="5" fill="{LW}"/>' + txt(CX(t.ALICE_ROWS) - 2, 232, f"{t.ALICE_ROWS}", 12, LW)))
f.append(drawn(curve(t.LOOP), tadd, LIME, 4))
f.append(fade(tadd + 0.6, bold(CX(1190), CY(t.cost(t.LOOP, 1190)) - 2, "loop", 14, LIME, "end")))
f.append(drawn(curve(t.HASH), tfix, LW, 4))
f.append(fade(tfix + 0.6, bold(CX(1290), CY(t.cost(t.HASH, 1290)) - 9, "index, hash", 13, LW, "end")))
f.append(fade(tfix, f'<circle cx="40" cy="{CY(t.cost(t.HASH, 0)):.1f}" r="5" fill="{LW}"/>'))
f.append(fade(tlo, rect(40, 244, CX(e1) - 41, 30, LIME, 5) + bold((40 + CX(e1)) / 2, 264, "loop", 13, G) +
              line(CX(e1), 214, CX(e1), 242, MUT, 2, True) + txt(CX(e1) + 4, 232, f"{e1}", 12, LIME, "start")))
f.append(fade(thash, rect(CX(e1) + 1, 244, CX(e2) - CX(e1) - 2, 30, LW, 5) + bold((CX(e1) + CX(e2)) / 2, 264, "index, hash", 13, G) +
              line(CX(e2), CY(t.cost(t.SCAN, e2)), CX(e2), 242, MUT, 2, True)))
f.append(drawn(curve(t.SCAN), tsc, CORAL, 4))
f.append(fade(tsc + 0.4, bold(60, CY(t.cost(t.SCAN, 0)) - 8, "scan all", 13, CORAL, "start")))
f.append(fade(tsc + 0.4, rect(CX(e2) + 1, 244, 347 - CX(e2), 30, CORAL, 5) + bold((CX(e2) + 348) / 2, 264, "scan all", 13, INK) +
              txt(CX(e2) - 4, 232, f"{e2:,}", 12, CORAL, "end")))
f.append(caption("best plan = depends on the rows", tsc + 1.0, y=295, fs=13))
figs["WinnerChanges"] = "\n".join(f)

# ---------- 12: the share is stale ----------
t200 = T(12, "two hundred rows", 1.5)
t20 = T(12, "twenty were", 3.0)
tten = T(12, "one row in ten", 4.5)
tback = T(12, "backfill loaded", 6.5)
tgrew = T(12, "notices the table grew", 8.5)
tstill = T(12, "still believes", 10.5)
DOTS = random.Random(11).sample(range(t.OLD_ROWS), t.ALICE_ROWS)


def dot(i, color):
    r, c = divmod(i, 20)
    return rect(16 + c * 7, 36 + r * 7, 5, 5, color, 1)


f = [fade(0.2, txt(16, 24, "then", 14, LW, "start", weight=600))]
f.append(fade(t200, "".join(dot(i, MID) for i in range(t.OLD_ROWS)) + txt(86, 122, f"{t.OLD_ROWS} rows", 13, MUT)))
f.append("".join(pop(t20 + k * 0.03, dot(i, LIME)) for k, i in enumerate(DOTS)))
f.append(fade(t20, txt(86, 140, f"Alice: {t.ALICE_ROWS}", 13, LIME, weight=600)))
f.append(fade(tback, txt(194, 24, "now", 14, LW, "start", weight=600) + rect(194, 36, 150, 68, MID, 6)))
f.append(fade(tback + 0.3, "".join(rect(202 + (k % 10) * 5, 44 + (k // 10) * 6, 3, 3, LIME, 0) for k in range(t.ALICE_ROWS))))
f.append(fade(tback + 0.4, txt(269, 122, f"{t.ROWS:,} rows", 13, MUT) + txt(269, 140, f"Alice: {t.ALICE_ROWS}", 13, LIME, weight=600)))
f.append(pop(tgrew, rect(244, 10, 104, 20, "none", 6, LIME, 2) + txt(296, 25, "size seen ✓", 13, LIME, weight=600)))
f.append(pop(tten, rect(16, 154, 328, 38, P, 9, MID) + txt(30, 178, "statistics: Alice", 14, MUT, "start") +
             bold(330, 178, f"1 row in {OLD_ONE_IN}", 15, LW, "end", code=True)))
f.append(fade(tstill, rect(16, 154, 328, 38, "none", 9, CORAL, 3)))
f.append(pop(tstill + 0.2, chip(180, 143, "stale", 56, CORAL, INK, 13, 22)))
f.append(pop(tstill + 0.6, txt(180, 222, f"1 in {OLD_ONE_IN} of {t.ROWS:,}", 15, MUT, code=True)))
f.append(pop(tstill + 1.0, chip(110, 238, f"guess {ST.stale:,}", 160, CORAL, INK, 15, 36)))
f.append(pop(tstill + 1.4, chip(268, 238, f"real {t.ALICE_ROWS}", 120, LIME, G, 15, 36)))
figs["StaleShare"] = "\n".join(f)

# ---------- 13: a confident, wrong plan ----------
texp = T(13, "expects twenty thousand", 1.0)
tdear = T(13, "far too dear", 4.0)
tread = T(13, "reads every transfer", 6.0)
trun = T(13, "all two hundred thousand", 8.0)
tx = T(13, "thirty times", 11.0)
f = [pop(texp, chip(180, 8, f"guess: {ST.stale:,} rows for Alice", 270, CORAL, INK, 14, 30))]
f.append(fade(texp + 0.4, txt(20, 58, "plan", 13, MUT, "start") + txt(340, 58, "guessed cost", 13, MUT, "end")))
rows13 = [(t.LOOP, "index, loop"), (t.HASH, "index, hash"), (t.SCAN, "scan all, hash")]
for k, (p, label) in enumerate(rows13):
    y = 66 + k * 34
    d = texp + 0.5 + k * 0.3
    f.append(fade(d, rect(12, y, 336, 28, P, 7, MID) + bold(24, y + 19, label, 14, LW, "start") + bold(336, y + 19, num(ST.believed[p]), 14, LW, "end", code=True)))
    if p != t.SCAN:
        f.append(pop(tdear + k * 0.3, cross(218, y + 14, 7)))
f.append(pop(tread, rect(12, 134, 336, 28, "none", 7, LIME, 3) + bold(214, 153, "✓ run", 14, LIME)))
f.append(fade(trun, txt(14, 188, "real work, counted in the toy", 13, MUT, "start")))
W = 240
f.append(fade(trun, txt(14, 213, "scan", 14, LW, "start") + g("grow", trun, rect(60, 198, W, 20, CORAL, 4))))
f.append(pop(trun + 1.0, bold(346, 213, num(ST.true[t.SCAN]), 14, CORAL, "end", code=True)))
f.append(fade(tx - 0.3, txt(14, 241, "loop", 14, LW, "start") + rect(60, 226, W * ST.true[t.LOOP] / ST.true[t.SCAN], 20, LIME, 2)))
f.append(fade(tx, bold(346, 241, num(ST.true[t.LOOP]), 14, LIME, "end", code=True)))
f.append(pop(tx + 0.3, chip(180, 260, f"about {round(ST.ratio, -1):.0f} times more work", 250, CORAL, INK, 15, 34)))
figs["WrongPlan"] = "\n".join(f)

# ---------- 14: refresh the statistics ----------
tsam = T(14, "sample the table again", 1.0)
tcmd = T(14, "analyze command", 2.5)
test = T(14, "estimates about twenty", 4.5)
tpick = T(14, "picks the loop", 6.0)
tnew = T(14, "new plan", 7.5)
tself = T(14, "by itself", 9.5)
tbig = T(14, "After a big load", 11.5)
f = [chip(180, 8, "same query", 140, LW, G, 14, 30)]
f.append(txt(20, 66, "statistics: Alice", 14, MUT, "start"))
f.append(rect(10, 74, 340, 40, P, 9, MID))
f.append(out(tcmd + 0.4, bold(26, 100, f"1 row in {OLD_ONE_IN}", 15, CORAL, "start", code=True) + bold(334, 100, f"guess {ST.stale:,}", 15, CORAL, "end", code=True)))
f.append(fade(tcmd + 0.8, bold(26, 100, f"1 in {NEW_ONE_IN:,}", 15, LIME, "start", code=True)))
f.append(fade(test, bold(334, 100, f"guess {ST.refreshed}", 15, LIME, "end", code=True)))
f.append(during(tsam, test, "".join(pop(tsam + k * 0.1, rect(152 + (k % 4) * 15, 46 + (k // 4) * 12, 11, 9, LIME, 2)) for k in range(8))))
f.append(pop(tcmd, chip(296, 46, "ANALYZE", 92, LIME, G, 13, 24, code=True)))
f.append(out(tpick, tree(90, 138, t.SCAN) + price_tag(90, 222, num(ST.true[t.SCAN]), P, CORAL, CORAL)))
f.append(fade(tpick + 0.4, tree(90, 138, t.LOOP) + price_tag(90, 222, num(ST.true[t.LOOP]), LIME, G, LIME)))
f.append(pop(tnew, txt(90, 270, "new plan ✓", 15, LIME, weight=600)))
f.append(pop(tself, rect(170, 140, 180, 52, P, 9, MID) + txt(260, 161, "Postgres can do it", 13, LW) + txt(260, 180, "by itself", 13, LW)))
f.append(pop(tbig, rect(170, 204, 180, 68, P, 9, LIME) + bold(260, 226, "after a big load:", 14, LIME) +
             txt(260, 246, "run it yourself", 14, LW) + txt(260, 264, "right away", 13, MUT)))
figs["RefreshStats"] = "\n".join(f)

# ---------- 15: guess and actual ----------
tsh = T(15, "shows the chosen plan", 1.0)
tg = T(15, "guessed row counts", 2.5)
tan = T(15, "Explain analyze", 4.5)
trun = T(15, "runs the query", 7.0)
tw = T(15, "writes included", 8.5)
tgap = T(15, "big gap", 10.5)
tobs = T(15, "observability", 13.0)
tsh2 = T(15, "shows why", 15.0)
f = [pop(tsh - 0.5, chip(92, 8, "EXPLAIN", 110, LW, G, 14, 30, code=True))]
f.append(pop(tan, chip(262, 8, "EXPLAIN ANALYZE", 160, LIME, G, 14, 30, code=True)))
f.append(fade(tsh, txt(20, 66, "step", 13, MUT, "start")))
steps = [("hash join", 0), ("  scan, keep Alice", 1)]
assert ST.stale == 20_000 and PL.fresh == 20
for label, k in steps:
    y = 74 + k * 44
    f.append(fade(tsh + k * 0.3, rect(12, y, 336, 36, P, 8, MID) + bold(24 + k * 16, y + 23, label.strip(), 14, LW, "start")))
    f.append(pop(tg + k * 0.3, bold(262, y + 23, f"{ST.stale:,}", 14, LW, "end", code=True)))
    f.append(pop(trun + k * 0.3, bold(336, y + 23, f"{t.ALICE_ROWS}", 14, LIME, "end", code=True)))
f.append(line(34, 110, 34, 118, MUT))
f.append(fade(tg, txt(262, 66, "guess", 13, MUT, "end")))
f.append(fade(trun, txt(336, 66, "actual", 13, LIME, "end", weight=600)))
f.append(pop(tw, chip(180, 166, "it really runs, writes too", 250, CORAL, INK, 13, 28)))
f.append(pop(tgap, rect(196, 70, 150, 88, "none", 10, CORAL, 3) + bold(180, 218, "big gap: look here first", 15, CORAL)))
f.append(pop(tobs, chip(100, 240, "find the slow step", 160, P, LW, 13, 32, stroke=MID)))
f.append(drawn("M184 256 L206 256", tsh2, LIME, 3))
f.append(pop(tsh2, head_r(212, 256, LIME) + chip(280, 240, "plan: why", 120, LIME, G, 14, 32)))
figs["GuessActual"] = "\n".join(f)

# ---------- 16: linked columns ----------
tun = T(16, "as unrelated", 1.0)
tw1 = T(16, "one transfer in a hundred", 3.5)
tw2 = T(16, "one in twenty", 5.5)
tgs = T(16, "guesses one hundred", 7.0)
tmost = T(16, "mostly USDC", 9.5)
treal = T(16, "eighteen hundred", 11.0)
tlp = T(16, "picks the loop", 13.0)
t3 = T(16, "three times", 14.5)
tfix = T(16, "measure the columns", 16.0)
assert (CR.guess, CR.real) == (100, 1800) and CR.picked == t.LOOP and CR.best == t.SCAN
f = [pop(tun, txt(180, 20, "sender = hot wallet AND token = USDC", 13, LW, code=True, weight=600))]
for k, (label, d) in enumerate(((f"hot wallet: 1 in {HOT_ONE_IN}", tw1), (f"USDC: 1 in {USDC_ONE_IN}", tw2))):
    x = 12 + k * 172
    f.append(fade(d, rect(x, 32, 164, 34, P, 8, MID) + txt(x + 82, 54, label, 13, LW)))
f.append(pop(tgs, txt(180, 88, f"1/{HOT_ONE_IN} × 1/{USDC_ONE_IN} × {t.ROWS:,}", 14, MUT, code=True)))
BW = 200
f.append(fade(tgs, txt(14, 118, "guess", 14, LW, "start") + rect(72, 104, BW * CR.guess / CR.real, 20, LW, 2) +
              bold(72 + BW * CR.guess / CR.real + 10, 119, f"{CR.guess}", 14, LW, "start", code=True)))
f.append(fade(tmost, txt(14, 148, "real", 14, LW, "start") + g("grow", max(treal - 0.6, tmost), rect(72, 134, BW, 20, CORAL, 4))))
f.append(pop(treal, bold(282, 149, f"{CR.real:,}", 14, CORAL, "start", code=True)))
f.append(pop(tlp, chip(180, 168, "it picks: index, loop", 220, P, LW, 14, 30, stroke=CORAL)))
f.append(fade(t3 - 0.3, txt(14, 224, "loop", 14, LW, "start") + rect(72, 210, BW, 18, CORAL, 3) + bold(282, 224, num(CR.work[CR.picked]), 14, CORAL, "start", code=True)))
f.append(fade(t3, txt(14, 250, "best", 14, LW, "start") + rect(72, 236, BW * CR.work[CR.best] / CR.work[CR.picked], 18, LIME, 3) +
              bold(72 + BW * CR.work[CR.best] / CR.work[CR.picked] + 10, 250, num(CR.work[CR.best]), 14, LIME, "start", code=True)))
f.append(pop(tfix, chip(180, 264, "fix: count the pair together", 260, LIME, G, 14, 30)))
figs["LinkedColumns"] = "\n".join(f)


# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(body + "\n")
print(len(figs), "figures;", "timed to narration" if CARDS else "placeholder timings")
