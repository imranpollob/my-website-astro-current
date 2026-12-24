"""Generate the sol-fees short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/sol-fees/figures.py src/components/shorts/figures/sol-fees
Every fee, limit, rank and price comes from the sims (imported, or their .out files, which
scripts/lang/check.py checks). Animation timings come from the narration's word timings in
public/shorts/sol-fees/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sol-fees"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

sys.path.insert(0, os.path.join(HERE, "sims"))
import _common as S  # noqa: E402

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
            return round(c["words"][i][0], 2)
    raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")


# ---------- checked numbers ----------
def read(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read()


def one(text, pattern):
    out = re.findall(pattern, text)
    assert len(out) == 1, (pattern, out)
    return out[0]


FEES, BLOCK = read("fees"), read("block")
USED = int(one(FEES, r"units used in simulation (\d+)"))
SIZED = int(one(FEES, r"(?m)^sized limit (\d+)$"))
PRICE = int(one(FEES, r"(?m)^price (\d+)$"))
DEFAULT = int(one(FEES, r"(?m)^default limit (\d+)$"))
BID_D, TOTAL_D = map(int, one(FEES, r"default limit \d+ priority (\d+) total (\d+)"))
BID_S, TOTAL_S = map(int, one(FEES, r"sized limit \d+ priority (\d+) total (\d+)"))
SHORT, FAILED = map(int, one(FEES, r"short limit (\d+) fails, fee still (\d+)"))
BASE = S.BASE_FEE
HALF = BASE * S.BURN_PERCENT // 100
assert BID_D == S.priority_fee(PRICE, DEFAULT) and BID_S == S.priority_fee(PRICE, SIZED)

WANT, GOT, CAPB = map(int, one(BLOCK, r"launch wanted (\d+) got (\d+) of block (\d+)"))
L_IN, L_ALL, O_IN, O_ALL = map(int, one(BLOCK, r"launch landed (\d+) of (\d+); others landed (\d+) of (\d+)"))
ZERO_UNITS, COST_Z, RANK_ZERO = map(int, one(BLOCK, r"no tip, default limit (\d+) : cost (\d+) rank (\d+) landed no"))
COST_S, RANK_S = map(int, one(BLOCK, r"sized limit, price \d+ : cost (\d+) rank (\d+) landed yes"))
RANK_D = int(one(BLOCK, r"same price, default rank (\d+) sized rank \d+"))
FLOOR_ALL = int(one(BLOCK, r"recent fee, no accounts (\d+)"))
FLOOR_MINE = int(one(BLOCK, r"recent fee, hot wallet and Alice (\d+)"))
FLOOR_POOL = int(one(BLOCK, r"recent fee, launch pool (\d+)"))
MINE = [int(x) for x in one(BLOCK, r"hot wallet prices that landed ([\d ]+)").split()]
COST_D = S.cost(S.withdrawal(price=PRICE))     # the default limit with a price: cards 9 and 10
assert S.cost(S.withdrawal()) == COST_Z and S.cost(S.withdrawal(price=PRICE, limit=SIZED)) == COST_S
assert S.rank(BID_D, COST_D) == RANK_D and S.rank(BID_S, COST_S) == RANK_S


def c(n):
    return f"{n:,}"


# ---------- drawing helpers ----------
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def a(cls, d):
    return f' class="{cls}" style="--d:{d:.2f}s"' if cls else ""


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", w=None, cls="", d=0, code=False):
    k = (cls + (" code" if code else "")).strip()
    at = f' class="{k}"' if k else ""
    if cls:
        at += f' style="--d:{d:.2f}s"'
    weight = f' font-weight="{w}"' if w else ""
    return f'<text{at} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}"{weight}>{esc(s)}</text>'


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, cls="", d=0, dash=False):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        st += ' stroke-dasharray="6 5"'
    return f'<rect{a(cls, d)} x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{st}/>'


def g(parts, cls, d, extra=""):
    st = f"--d:{d:.2f}s" + (";" + extra if extra else "")
    return f'<g class="{cls}" style="{st}">' + "".join(parts) + "</g>"


def arrow(x1, y1, x2, y2, color=LW, d=0.0, sw=3):
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    h = 8
    p1 = (x2 - h * math.cos(ang - 0.55), y2 - h * math.sin(ang - 0.55))
    p2 = (x2 - h * math.cos(ang + 0.55), y2 - h * math.sin(ang + 0.55))
    return (g([f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'], "fade", d)
            + f'<path class="fade" style="--d:{d + 0.45:.2f}s" d="M{p1[0]:.1f} {p1[1]:.1f} L{x2:g} {y2:g} L{p2[0]:.1f} {p2[1]:.1f}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


def caption(s, d, color=LIME, y=280, fs=15):
    return txt(180, y, s, fs, color, w=600, cls="fade", d=d)


def box(x, y, w, h, label, sub=None, fill=P, ink=LW, stroke=None, fs=14, sfs=12, subink=None, cls="", d=0):
    parts = [rect(x, y, w, h, fill, stroke=stroke)]
    if sub is None:
        parts.append(txt(x + w / 2, y + h / 2 + fs * 0.36, label, fs, ink, w=600))
    else:
        parts.append(txt(x + w / 2, y + h / 2 - 3, label, fs, ink, w=600))
        parts.append(txt(x + w / 2, y + h / 2 + sfs + 3, sub, sfs, subink or (ink if fill != P else MUT)))
    body = "".join(parts)
    return g([body], cls, d) if cls else body


figs = {}

# ---------- 1 cover: a fee bar, and one hot lane beside quiet ones ----------
cov = [txt(180, 30, "one transaction's fee", 13, MUT),
       rect(30, 44, 120, 50, LW), txt(90, 75, "base fee", 15, G, w=600),
       rect(154, 44, 176, 50, LIME), txt(242, 75, "priority fee", 15, G, w=600),
       txt(180, 132, "accounts being written", 13, MUT)]
for i, (name, fill, n) in enumerate((("launch pool", CORAL, 9), ("Alice", LIME, 2), ("Bob", LIME, 1))):
    y = 146 + i * 46
    cov.append(rect(30, y, 300, 36, P))
    for k in range(n):
        cov.append(rect(132 + k * 21.5, y + 7, 18, 22, fill, rx=4))
    cov.append(txt(42, y + 23, name, 14, LW, anchor="start", w=600))
figs["Cover"] = cov

# ---------- 2 launch day ----------
t_flood, t_send, t_min = T(2, "traders flood", 1.0), T(2, "The exchange sends", 2.5), T(2, "only the minimum", 3.6)
t_fill, t_exp = T(2, "Blocks keep filling", 5.0), T(2, "blockhash expires", 6.4)
ld = [txt(20, 28, "the next blocks", 13, MUT, anchor="start")]
for b in range(3):
    x = 20 + b * 110
    ld.append(rect(x, 38, 100, 104, P, stroke=MID))
    start = t_flood + 0.3 if b == 0 else t_fill + (b - 1) * 0.5
    for k in range(12):
        ld.append(rect(x + 8 + (k % 4) * 22, 48 + (k // 4) * 30, 18, 24, CORAL, rx=4, cls="pop", d=start + k * 0.06))
ld.append(txt(340, 28, "launch traders", 13, CORAL, anchor="end", w=600, cls="fade", d=t_flood))
ours_box = [rect(20, 164, 320, 48, LW),
            txt(34, 185, "Alice's withdrawal wd-7421", 14, G, anchor="start", w=600),
            txt(34, 203, f"base fee only: {c(BASE)} lamports", 12, G, anchor="start")]
ld.append(g(ours_box, "up", t_send))
ld.append(g([rect(20, 164, 320, 48, "none", stroke=CORAL, sw=4)], "fade", t_min))
ld.append(txt(20, 238, "its blockhash", 13, MUT, anchor="start", cls="fade", d=t_send))
ld.append(rect(124, 227, 216, 14, MID, rx=7, cls="fade", d=t_send))
# the clock runs out in steps, the last one on the word "expires"
step = max((t_exp - t_min) / 4, 0.25)
for i in range(4):
    on, off = t_send if i == 0 else t_min + i * step, t_min + (i + 1) * step
    w = 216 * (4 - i) / 4
    ld.append(f'<g class="fade" style="--d:{on:.2f}s"><g class="out" style="--d:{off:.2f}s">{rect(124, 227, w, 14, LIME, rx=7)}</g></g>')
ld.append(txt(180, 275, "expired, still not in a block", 15, CORAL, w=600, cls="fade", d=max(t_exp, t_min + 4 * step) + 0.3))
figs["LaunchDay"] = ld

# ---------- 4 ferry ----------
t_deck, t_ticket, t_bid, t_load = T(4, "limited deck", 0.8), T(4, "same ticket", 2.6), T(4, "add a bid", 4.4), T(4, "loader favours", 6.0)
fe = [txt(20, 26, "waiting at the dock", 13, MUT, anchor="start"),
      txt(340, 164, "the ferry deck: room for 6", 13, MUT, anchor="end", cls="fade", d=t_deck),
      g([rect(20, 174, 320, 62, P, stroke=LW)], "up", t_deck)]
for k in range(1, 6):
    fe.append(f'<path class="fade" style="--d:{t_deck + .3:.2f}s" d="M{20 + k * 320 / 6:.1f} 182 v46" stroke="{MID}" stroke-width="2" stroke-dasharray="4 4"/>')
UNIT = 320 / 6
# (name, size in deck spaces, coins bid, x on deck or None). B pays 2 coins a space, A 1, C none.
trucks = [("A", 3, 3, 2 * UNIT + 16), ("B", 2, 4, 16), ("C", 3, 0, None)]
pos = {"A": (20, 44), "B": (206, 44), "C": (20, 104)}
for name, size, coins, deck in trucks:
    w = size * UNIT - 8
    x, y = pos[name]
    def body(x, y, coins=coins, w=w, name=name):
        out = [rect(x + 4, y, w, 46, LW), txt(x + 16, y + 28, name, 16, G, w=600)]
        out.append(g([rect(x + 30, y + 6, 46, 16, MID, rx=3), txt(x + 53, y + 18, "ticket", 12, LW)], "pop", t_ticket))
        for k in range(coins):
            out.append(g([f'<circle cx="{x + 38 + k * 15:g}" cy="{y + 34}" r="6" fill="{G}"/>'], "pop", t_bid + k * 0.1))
        return out
    if deck is None:
        fe.append(g(body(x, y), "fade", 0.2))
        fe.append(txt(x + w + 14, y + 28, "no bid: waits", 13, CORAL, anchor="start", w=600, cls="fade", d=t_load + 1.6))
    else:
        d = t_load + (0.0 if name == "B" else 0.8)
        nx, ny = deck, 182
        fe.append(g(body(nx, ny), "move", d, f"--dx:{x - nx:g}px;--dy:{y - ny}px"))
fe.append(caption("Most paid per space boards first.", t_load + 1.2, y=268))
figs["FerryBid"] = fe

# ---------- 5 base fee ----------
t_sig, t_every, t_burn, t_val, t_fail = T(5, "five thousand", 0.8), T(5, "every signature", 1.8), T(5, "burned", 6.0), T(5, "goes to the validator", 7.2), T(5, "failed transaction", 9.0)
bf = [txt(180, 24, "base fee, per signature", 13, MUT, cls="fade", d=0.2),
      rect(20, 36, 150, 58, LW, cls="up", d=0.3), txt(95, 62, "1 signature", 14, G, w=600, cls="fade", d=0.5),
      txt(95, 82, f"{c(BASE)} lamports", 12, G, cls="pop", d=t_sig),
      rect(190, 36, 150, 58, P, cls="up", d=0.5), txt(265, 62, "2 signatures", 14, LW, w=600, cls="fade", d=0.7),
      txt(265, 82, f"{c(2 * BASE)} lamports", 12, MUT, cls="pop", d=t_every + 0.5),
      arrow(70, 98, 62, 134, CORAL, t_burn), arrow(120, 98, 250, 134, LIME, t_val),
      box(20, 140, 150, 56, f"{c(HALF)} burned", "destroyed", fill=CORAL, ink=INK, cls="pop", d=t_burn + 0.3),
      box(190, 140, 150, 56, f"{c(BASE - HALF)}", "to the validator", fill=LIME, ink=G, cls="pop", d=t_val + 0.3),
      g([rect(20, 216, 320, 44, P, stroke=CORAL), txt(180, 243, f"✗ it failed: still {c(BASE)} charged", 15, CORAL, w=600)], "up", t_fail),
      caption("1 SOL = 1,000,000,000 lamports", T(5, "billionth", 4.0), color=MUT, y=286, fs=13)]
figs["BaseFee"] = bf

# ---------- 6 the formula ----------
t_price, t_limit, t_times, t_all, t_micro = T(6, "price for each", 1.5), T(6, "also set a limit", 4.0), T(6, "price times limit", 5.6), T(6, "all of it", 7.6), T(6, "micro", 9.4)
fo = [rect(16, 26, 146, 70, "none", stroke=MID, cls="fade", d=0.3), rect(198, 26, 146, 70, "none", stroke=MID, cls="fade", d=0.3),
      txt(89, 66, "price ?", 14, MUT, cls="out", d=t_price), txt(271, 66, "limit ?", 14, MUT, cls="out", d=t_limit),
      box(16, 26, 146, 70, c(PRICE), "price per unit", fill=LW, ink=G, fs=20, cls="up", d=t_price),
      txt(180, 70, "×", 26, LIME, w=600, cls="pop", d=t_times),
      box(198, 26, 146, 70, c(DEFAULT), "unit limit", fill=LW, ink=G, fs=20, cls="up", d=t_limit),
      txt(180, 128, c(PRICE * DEFAULT) + " micro lamports", 15, LW, cls="fade", d=t_times + 0.6),
      txt(180, 156, "÷ 1,000,000, rounded up", 14, MUT, cls="fade", d=t_micro),
      arrow(180, 166, 180, 190, LIME, t_times + 1.0),
      g([rect(90, 196, 180, 48, LIME), txt(180, 227, f"{c(BID_D)} lamports", 18, G, w=600)], "pop", t_times + 1.4),
      caption("The priority fee, all to the validator.", t_all, y=280)]
figs["BidFormula"] = fo

# ---------- 7 defaults ----------
t_out, t_built, t_memo, t_total = T(7, "Leave the limit out", 0.8), T(7, "three thousand", 4.0), T(7, "two hundred thousand", 6.4), T(7, "twenty thousand six hundred", 9.0)
df = [txt(20, 24, "no limit set: each instruction gets", 13, MUT, anchor="start", cls="fade", d=0.3)]
for i, (name, units, d) in enumerate((("set the price", S.BUILTIN_CU, t_built), ("transfer to Alice", S.BUILTIN_CU, t_built + 0.5), ("memo wd-7421", S.NON_BUILTIN_CU, t_memo))):
    y = 36 + i * 46
    df.append(box(20, y, 190, 38, name, fill=P, cls="up", d=0.4 + i * 0.2))
    big = units == S.NON_BUILTIN_CU
    df.append(g([rect(220, y, 120, 38, CORAL if big else LW), txt(280, y + 25, c(units), 16, INK if big else G, w=600)], "pop", d))
assert 2 * S.BUILTIN_CU + S.NON_BUILTIN_CU == DEFAULT
df.append(g([f'<path d="M220 176 H340" stroke="{LW}" stroke-width="2"/>', txt(280, 200, c(DEFAULT), 20, LW, w=600),
             txt(210, 199, "units in all", 13, MUT, anchor="end")], "fade", t_memo + 0.7))
df.append(g([rect(40, 218, 280, 42, P, stroke=LIME), txt(180, 244, f"× {c(PRICE)} = {c(BID_D)} lamports", 15, LIME, w=600)], "up", t_total))
df.append(caption("A big guess, and you bid on all of it.", t_total + 0.8, color=CORAL, y=286, fs=14))
figs["DefaultLimit"] = df

# ---------- 8 measure and add a margin ----------
t_sim, t_used, t_ten, t_ask, t_few, t_fail, t_pay = (T(8, "simulate", 0.8), T(8, "seven hundred twenty", 2.8), T(8, "ten percent", 4.6),
                                                     T(8, "seven hundred ninety", 5.8), T(8, "too few", 7.4), T(8, "it fails", 9.0), T(8, "still pay", 10.0))
SC = 300 / 900


def meter(y, fill_units, fill, d_fill):
    return [rect(30, y, 300, 26, P, rx=6),
            rect(30, y, fill_units * SC, 26, fill, rx=6, cls="grow", d=d_fill),
            ]


def mark(y, limit, color, label, d):
    x = 30 + limit * SC
    return g([f'<path d="M{x:g} {y - 8} v42" stroke="{color}" stroke-width="4"/>', txt(x, y - 14, label, 13, color, w=600)], "pop", d)


me = [txt(30, 24, "simulate first", 13, MUT, anchor="start", cls="fade", d=0.3), rect(30, 58, 300, 26, P, rx=6, cls="fade", d=0.3)]
me += meter(58, USED, LIME, t_used)
me.append(txt(40, 76, f"used {c(USED)} units", 13, G, anchor="start", w=600, cls="fade", d=t_used + 0.8))
me.append(mark(58, SIZED, LW, f"limit {c(SIZED)}", t_ask))
me.append(txt(180, 108, f"{c(USED)} + 10%, rounded up = {c(SIZED)}", 14, LW, cls="fade", d=t_ten))
me.append(txt(30, 148, "too tight a limit", 13, MUT, anchor="start", cls="fade", d=t_few))
me += [rect(30, 178, 300, 26, P, rx=6, cls="fade", d=t_few),
       rect(30, 178, SHORT * SC, 26, CORAL, rx=6, cls="grow", d=t_few + 0.5)]
me.append(mark(178, SHORT, CORAL, f"limit {c(SHORT)}", t_few + 0.2))
me.append(g([rect(30, 224, 300, 40, CORAL), txt(180, 249, f"✗ out of units: nothing moves", 15, INK, w=600)], "up", t_fail))
me.append(caption(f"and {c(FAILED)} lamports are still taken", t_pay, color=CORAL, y=286, fs=14))
figs["MeasureMargin"] = me

# ---------- 9 you pay for the limit (to scale) ----------
t_same, t_dflt, t_meas, t_both, t_eth = T(9, "same price", 1.0), T(9, "default limit bids", 2.0), T(9, "measured limit", 5.4), T(9, "same money", 7.4), T(9, "not handed back", 10.4)
W = 320 / TOTAL_D


def feebar(y, bid, label, d):
    base_w = BASE * W
    out = [txt(20, y - 8, label, 13, LW, anchor="start", w=600, cls="fade", d=d),
           rect(20, y, base_w, 40, LW, rx=4, cls="fade", d=d),
           txt(20 + base_w / 2, y + 25, "base", 13, G, w=600, cls="fade", d=d),
           rect(20 + base_w, y, max(bid * W, 2), 40, LIME if bid < 1000 else CORAL, rx=2, cls="grow", d=d + 0.3)]
    return out


pa = [txt(180, 24, f"same price, {c(PRICE)} per unit. Drawn to scale.", 13, MUT, cls="fade", d=0.3),
      rect(20, 66, 320, 40, P, rx=4, cls="fade", d=0.3), rect(20, 162, 320, 40, P, rx=4, cls="fade", d=0.5)]
pa += feebar(66, BID_D, f"limit {c(DEFAULT)}", t_dflt)
pa.append(txt(330, 91, f"bid {c(BID_D)}", 14, INK, anchor="end", w=600, cls="fade", d=t_dflt + 0.9))
pa.append(txt(340, 126, f"total {c(TOTAL_D)} lamports", 13, MUT, anchor="end", cls="fade", d=t_dflt + 1.1))
pa += feebar(162, BID_S, f"limit {c(SIZED)}", t_meas)
pa.append(txt(34 + BASE * W, 187, f"bid {c(BID_S)}", 14, LIME, anchor="start", w=600, cls="fade", d=t_meas + 0.6))
pa.append(txt(340, 222, f"total {c(TOTAL_S)} lamports", 13, MUT, anchor="end", cls="fade", d=t_meas + 0.8))
pa.append(txt(180, 250, f"both send Alice 2 SOL", 14, LW, cls="fade", d=t_both))
pa.append(caption("Unused units are not handed back.", t_eth, y=282))
figs["PayForLimit"] = pa

# ---------- 10 pay against room ----------
t_div, t_room, t_offer, t_fewer, t_ours = T(10, "divides", 0.8), T(10, "room it asks", 2.6), T(10, "same bid", 4.6), T(10, "fewer units goes first", 6.4), T(10, "In our example", 8.8)


def score(y, name, bid, cost, d, fill, ink):
    return g([rect(20, y, 320, 76, fill),
              txt(32, y + 22, name, 14, ink, anchor="start", w=600),
              txt(32, y + 46, f"pays {c(bid + HALF)}", 14, ink, anchor="start"),
              txt(32, y + 66, f"room {c(cost)}", 14, ink, anchor="start")], "up", d)


rk = [txt(20, 22, "score = what it pays ÷ the room it takes", 13, MUT, anchor="start", cls="fade", d=0.3),
      score(36, f"limit {c(DEFAULT)}", BID_D, COST_D, t_div + 0.5, P, LW),
      score(126, f"limit {c(SIZED)}", BID_S, COST_S, t_room + 0.2, LW, G),
      g([txt(326, 80, f"{RANK_D / 1e6:.3f}", 24, LW, anchor="end", w=600), txt(326, 100, "score", 12, MUT, anchor="end")], "pop", t_ours),
      g([txt(326, 170, f"{RANK_S / 1e6:.3f}", 24, G, anchor="end", w=600), txt(326, 190, "score", 12, G, anchor="end")], "pop", t_ours + 0.6),
      g([rect(20, 126, 320, 76, "none", stroke=LIME, sw=5), rect(228, 118, 104, 24, LIME, rx=12), txt(280, 135, "goes first", 13, G, w=600)], "pop", t_ours + 1.2),
      txt(180, 232, "pays: the bid plus half the base fee", 13, MUT, cls="fade", d=t_offer),
      caption("Fewer units asked, a better score.", t_fewer, y=272)]
figs["PayPerRoom"] = rk

# ---------- 11 local fees ----------
t_budget, t_share, t_num, t_fill, t_bid, t_open, t_bc = (T(11, "Each block has a budget", 0.8), T(11, "only a share", 3.0), T(11, "twenty million", 5.0),
                                                        T(11, "launch traders", 7.2), T(11, "outbid each other", 8.0), T(11, "stays open", 10.4), T(11, "writers of one account", 13.0))
BW = 320 / CAPB
lf = [txt(20, 24, f"one block: {c(CAPB)} units", 13, MUT, anchor="start", cls="fade", d=0.3),
      g([rect(20, 36, 320, 48, P, stroke=LW)], "up", 0.4),
      rect(20, 36, GOT * BW, 48, CORAL, rx=6, cls="grow", d=t_fill),
      txt(20 + GOT * BW / 2, 65, "launch pool", 14, INK, w=600, cls="fade", d=t_fill + 0.7),
      g([f'<path d="M{20 + GOT * BW:g} 28 v70" stroke="{LW}" stroke-width="4"/>',
         txt(20 + GOT * BW, 116, f"one account's share: {c(GOT)}", 13, LW, w=600)], "pop", t_num),
      rect(20 + GOT * BW + 4, 40, (CAPB - GOT) * BW - 8, 40, LIME, rx=5, cls="grow", d=t_open),
      txt(20 + GOT * BW + (CAPB - GOT) * BW / 2, 65, "everyone else", 14, G, w=600, cls="fade", d=t_open + 0.7),
      txt(20, 148, f"{L_ALL} launch trades want the pool, {L_ALL // 40} a square", 13, MUT, anchor="start", cls="fade", d=t_fill)]
for k in range(40):
    x, y = 20 + (k % 20) * 16, 158 + (k // 20) * 22
    inside = k < 40 * L_IN / L_ALL
    lf.append(rect(x, y, 13, 17, CORAL if inside else "none", rx=3, stroke=None if inside else CORAL, sw=1.5, cls="pop", d=(t_fill if inside else t_bid) + k * 0.02))
lf.append(txt(180, 224, f"{L_IN} get in. {L_ALL - L_IN} wait and bid higher.", 14, CORAL, w=600, cls="fade", d=t_bid + 0.9))
lf.append(txt(180, 248, "toy block", 12, MUT, cls="fade", d=t_bid + 0.9))
lf.append(caption("Crowding is priced account by account.", t_open + 1.0, y=280))
figs["HotShare"] = lf

# ---------- 12 the walk ----------
t_watch, t_launch, t_ord, t_zero, t_last, t_tight, t_in, t_without = (
    T(12, "toy block", 0.6), T(12, "Launch traders", 1.8), T(12, "Ordinary traffic", 4.0), T(12, "Ours paid no tip", 5.6),
    T(12, "ranked last", 8.6), T(12, "With a tight limit", 9.8), T(12, "it gets in", 11.8), T(12, "without outbidding", 13.0))


def qrow(y, label, sub, fill, ink):
    return [rect(20, y, 320, 36, fill), txt(32, y + 23, label, 14, ink, anchor="start", w=600), txt(328, y + 23, sub, 13, ink, anchor="end")]


wk = [txt(20, 20, "highest score first, in a toy block", 13, MUT, anchor="start", cls="fade", d=0.3),
      g(qrow(30, f"launch trades, {L_IN} of {L_ALL}", "bid high", CORAL, INK), "up", t_launch),
      # ordinary rows move down to make room for the sized withdrawal
      f'<g class="move" style="--d:{t_tight + 0.6:.2f}s;--dy:-42px">' + g(qrow(114, f"other traffic, {O_IN} of {O_ALL}", "small bids", LW, G), "up", t_ord) + "</g>",
      g([f'<path d="M20 160 H340" stroke="{CORAL}" stroke-width="3" stroke-dasharray="8 6"/>', txt(180, 178, "block full: the rest wait", 13, CORAL, w=600)], "fade", t_ord + 0.9),
      g([g(qrow(190, f"ours: no tip, {c(ZERO_UNITS)} units", f"score {RANK_ZERO / 1e6:.3f}", P, LW), "up", t_zero)], "gone", t_tight + 0.4),
      g([g([rect(20, 190, 320, 36, "none", stroke=CORAL, sw=3)], "pop", t_last)], "out", t_tight + 0.4),
      f'<g class="move" style="--d:{t_tight + 0.6:.2f}s;--dy:120px">' + g(qrow(72, f"ours: {c(SIZED)} units, priced", f"score {RANK_S / 1e6:.3f}", LIME, G), "fade", t_tight + 0.5) + "</g>",
      txt(180, 252, "✓ in the block", 16, LIME, w=600, cls="pop", d=t_in),
      caption("No need to match the launch bids.", t_without, color=LW, y=282, fs=14)]
figs["TheWalk"] = wk

# ---------- 13 estimate ----------
t_node, t_name, t_us, t_pool, t_over = T(13, "recent priority fees", 1.0), T(13, "naming the accounts", 2.6), T(13, "hot wallet", 5.0), T(13, "launch pool", 7.4), T(13, "far too much", 10.0)
es = [txt(180, 22, "recent price that got in, micro lamports per unit", 13, MUT, cls="fade", d=0.3)]
rows = [("no account named", FLOOR_ALL, t_name, MUT, "the whole block's floor"),
        ("hot wallet + Alice", FLOOR_MINE, t_us, LIME, "what we write"),
        ("launch pool", FLOOR_POOL, t_pool, CORAL, "not our account")]
for i, (name, val, d, col, note) in enumerate(rows):
    y = 38 + i * 68
    es.append(g([txt(20, y + 14, name, 14, LW, anchor="start", w=600)], "up", 0.4 + i * 0.2))
    es.append(rect(20, y + 24, 320, 12, P, rx=4, cls="fade", d=0.4 + i * 0.2))
    es.append(txt(340, y + 14, c(val), 16, col, anchor="end", w=600, cls="pop", d=d))
    es.append(rect(20, y + 24, max(320 * val / FLOOR_POOL, 2), 12, col, rx=2, cls="grow", d=d + 0.3))
    es.append(txt(20, y + 52, note, 12, MUT, anchor="start", cls="fade", d=d + 0.4))
es.append(g([rect(236, 214, 104, 26, CORAL, rx=13), txt(288, 232, "overpays", 14, INK, w=600)], "pop", t_over))
es.append(caption("Ask with what your transaction writes.", t_us + 1.2, y=268))
es.append(txt(180, 289, "toy block, drawn to scale", 12, MUT, cls="fade", d=t_us + 1.2))
figs["AskAccounts"] = es

# ---------- 14 the floor ----------
t_cheap, t_not, t_bidf, t_others, t_above = T(14, "cheapest price", 1.0), T(14, "not a typical", 4.6), T(14, "Bid the floor", 6.4), T(14, "go ahead of you", 8.4), T(14, "start above", 10.0)
X0, X1, VMAX = 26, 334, 180_000


def px(v):
    return X0 + (X1 - X0) * v / VMAX


fl = [txt(180, 24, "toy block: prices that landed from our hot wallet", 13, MUT, cls="fade", d=0.3),
      f'<path d="M{X0} 130 H{X1}" stroke="{MID}" stroke-width="4" stroke-linecap="round"/>']
for i, v in enumerate(MINE):
    fl.append(g([f'<circle cx="{px(v):.1f}" cy="{130 - (i % 3) * 17}" r="7" fill="{LW}"/>'], "pop", 0.4 + i * 0.1))
x = px(FLOOR_MINE)
fl.append(g([f'<circle cx="{x:.1f}" cy="130" r="13" fill="none" stroke="{LIME}" stroke-width="4"/>',
             txt(x - 12, 164, f"you are told {c(FLOOR_MINE)}", 14, LIME, anchor="start", w=600)], "pop", t_cheap))
fl.append(txt(px(100_000), 66, "most paid far more", 14, LW, w=600, cls="fade", d=t_not))
fl.append(g([f'<path d="M{x:.1f} 214 l-8 12 h16 z" fill="{CORAL}"/>', txt(x - 12, 244, "your bid at the floor", 13, CORAL, anchor="start", w=600)], "up", t_bidf))
fl.append(txt(200, 204, "others go ahead of you", 14, CORAL, w=600, cls="fade", d=t_others))
fl.append(arrow(x + 14, 186, px(120_000), 186, LIME, t_above))
fl.append(caption("A floor to start above, not a target.", t_above + 0.3, y=280))
figs["FloorOnly"] = fl

# ---------- 15 a new price is a new transaction ----------
t_raise, t_inside, t_second, t_alive, t_twice, t_wait, t_check, t_re = (
    T(15, "raise the price", 1.0), T(15, "inside the signed", 3.6), T(15, "second transaction", 5.4), T(15, "old blockhash", 7.0),
    T(15, "paid twice", 9.0), T(15, "Wait for it", 10.4), T(15, "check it did not", 11.6), T(15, "then rebuild", 13.0))
BUMP = read("bump")
TWICE = int(one(BUMP, r"bumped copy at once pays (\d+) SOL"))
LOW, HIGH = map(int, one(BUMP, r"prices (\d+) (\d+)"))


def txbox(x, y, title, price, fill, ink):
    return [rect(x, y, 150, 74, fill), txt(x + 75, y + 22, title, 14, ink, w=600),
            txt(x + 75, y + 44, f"price {c(price)}", 13, ink), txt(x + 75, y + 63, "blockhash B", 12, ink)]


bu = [g(txbox(20, 24, "first send", LOW, LW, G), "up", 0.3),
      g(txbox(190, 24, "resent, raised", HIGH, LIME, G), "up", t_raise),
      txt(180, 118, "two messages, two signatures", 14, LW, w=600, cls="fade", d=t_second),
      g([arrow(95, 126, 160, 148, CORAL, t_alive), arrow(265, 126, 200, 148, CORAL, t_alive)], "fade", t_alive),
      g([rect(60, 154, 240, 42, CORAL), txt(180, 181, f"Alice gets {TWICE} SOL, not 2", 16, INK, w=600)], "pop", t_twice),
      txt(20, 224, "instead:", 13, MUT, anchor="start", cls="fade", d=t_wait)]
for i, (lab, d) in enumerate((("wait to expire", t_wait), ("check it", t_check), ("rebuild", t_re))):
    bu.append(box(20 + i * 112, 234, 96, 40, lab, fill=P, stroke=LIME, fs=13, cls="up", d=d))
    if i:
        bu.append(arrow(118 + (i - 1) * 112, 254, 130 + (i - 1) * 112, 254, LIME, d))
figs["NewPrice"] = bu

# ---------- 16 version one ----------
t_all, t_one, t_total, t_zero1 = T(16, "legacy and version zero", 1.0), T(16, "version one is live", 4.2), T(16, "one total", 6.6), T(16, "it is zero", 10.0)


def col(x, head, fill, ink, d):
    out = [rect(x, 26, 156, 40, fill), txt(x + 78, 51, head, 15, ink, w=600)]
    return g(out, "up", d)


v1 = [col(18, "legacy, v0", LW, G, 0.3), col(186, "version 1", LIME, G, 0.6),
      g([rect(186, 26, 156, 40, "none", stroke=LW, sw=4)], "pop", t_one),
      txt(180, 92, "the bid", 13, MUT, cls="fade", d=0.8),
      box(18, 102, 156, 58, "price × limit", "rounded up", cls="up", d=t_all + 0.4),
      box(186, 102, 156, 58, "one total", "in lamports", cls="up", d=t_total),
      txt(180, 188, "limit left out", 13, MUT, cls="fade", d=t_zero1 - 1.2),
      box(18, 198, 156, 58, "a default", "per instruction", cls="up", d=t_zero1 - 0.8),
      box(186, 198, 156, 58, "zero units", "it fails", fill=CORAL, ink=INK, subink=INK, cls="pop", d=t_zero1),
      caption("Know which format you are building.", t_zero1 + 0.8, y=286, fs=14)]
figs["VersionOne"] = v1

os.makedirs(OUT, exist_ok=True)
for name, parts in figs.items():
    body = "\n".join(parts) + "\n"
    assert "{" not in body and "}" not in body, name
    sizes = [float(s) for s in re.findall(r'font-size="([\d.]+)"', body)]
    assert min(sizes) >= 12, (name, min(sizes))
    open(os.path.join(OUT, name + ".astro"), "w").write(body)
print(len(figs), "figures,", "synced" if CARDS else "placeholder timings")
