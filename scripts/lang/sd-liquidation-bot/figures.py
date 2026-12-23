"""Generate the sd-liquidation-bot short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/sd-liquidation-bot/figures.py src/components/shorts/figures/sd-liquidation-bot
Every price, health, count and dollar amount comes from sims/*.out and sims/_market.py, which
scripts/lang/check.py checks. Animation timings come from the narration's word timings in
public/shorts/sd-liquidation-bot/audio/manifest.json; without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "sd-liquidation-bot"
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
import _market as M  # noqa: E402


def read(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


def every(lines, pattern):
    return [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]


def one(lines, pattern):
    out = every(lines, pattern)
    assert len(out) == 1, (pattern, out)
    return out[0]


HLT, EST, FLS, RAC, DSC, CSH, TBL = (read(n) for n in ("health", "estimates", "flash", "race", "discount", "cushion", "table"))
HEALTH = {int(p): (int(v), h) for p, v, h in every(HLT, r"price (\d+) value (\d+) health (\S+)")}
ETH, START, BORROW, THR = (int(x) for x in one(HLT, r"alice locks (\d+) ether at (\d+), borrows (\d+), threshold (\d+)"))
TRIG = int(one(HLT, r"trigger price (\d+)")[0])
MKT, ORA, ORAH = one(HLT, r"exchanges (\d+) contract reads (\d+) health (\S+): reverts, .*")
LOANS, SLOT, RPS = (int(x) for x in one(EST, r"loans (\d+) slot (\d+) reads per second (\d+)"))
UNSAFE = {int(p): int(n) for p, n in every(EST, r"price (\d+) unsafe (\d+) of \d+")}
REPAY, SEIZED, WORTH = one(FLS, r"borrow (\d+) seized ether (\S+) worth (\d+)")
SOLD, OWED, FEE = one(FLS, r"sold for (\S+) paid back (\d+) fee (\d+)")
LEFT, GAS, PROFIT = one(FLS, r"left in the contract (\S+) gas (\d+) profit (\S+)")
HBEF, HAFT = one(FLS, r"health before (\S+) after (\S+)")
TIPS = [(a, int(b), c) for a, b, c in every(RAC, r"(bot \w) tip (\d+) (lands|reverts)")]
DIAL = [(int(b), int(s), int(c), int(l), float(f)) for b, s, c, l, f in every(
    DSC, r"bonus (\d+): smallest debt worth it (\d+), at crash gas (\d+), alice loses (\d+), price may fall (\S+) percent more")]
assert len(DIAL) == 3 and len(TIPS) == 5
EDGE = int(one(CSH, r"liquidation raises health above (\d+), .*")[0])
GAP, GAPVAL, GAPDEBT, COVER, LOST = (int(x) for x in one(CSH, r"at (\d+): collateral (\d+), debt (\d+), a bot repays at most (\d+), left unpaid (\d+)"))
ROWS = [(n, int(t), s) for n, t, s in every(TBL, r"(\w+) trigger (\d+) (safe|unsafe) at \d+")]
NEWP = int(every(TBL, r"\w+ trigger \d+ \w+ at (\d+)")[0][0])
BONUS_GET = int(WORTH) - int(REPAY)


def money(n):
    return f"${n:,}"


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
    a = math.atan2(y2 - y1, x2 - x1)
    h = [(x2 - 7 * math.cos(a - s), y2 - 7 * math.sin(a - s)) for s in (0.6, -0.6)]
    return line(f"M{x1:g} {y1:g} L{x2:g} {y2:g} M{h[0][0]:.1f} {h[0][1]:.1f} L{x2:g} {y2:g} L{h[1][0]:.1f} {h[1][1]:.1f}", color, w)


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 8:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 9:g} {y - 7:g}", color, w)


def join(*parts):
    return "\n".join(parts)


# ---------- the one diagram: market on top, the bot's three stations below ----------
def market(price=None, stroke=LW, note="contract's price"):
    out = rect(8, 12, 344, 58, P, 12, stroke) + txt(104, 38, "Lending market", 15, LW, weight=600) + txt(104, 58, "a smart contract", 13, MUT)
    out += rect(224, 18, 120, 46, MID, 8) + txt(284, 35, note, 12, MUT)
    if price is not None:
        out += txt(284, 56, price, 17, LW, weight=600)
    return out


STX = (8, 125, 242)      # left edges of the three stations
SW, SY, SH = 110, 166, 56


def station(i, title, sub="", stroke=MID, fill=P, ink=LW, subink=MUT):
    x = STX[i]
    out = rect(x, SY, SW, SH, fill, 10, stroke)
    out += txt(x + SW / 2, SY + (24 if sub else 34), title, 14, ink, weight=600)
    if sub:
        out += txt(x + SW / 2, SY + 44, sub, 12, subink)
    return out


figs = {}

# ---------- 1 cover ----------
bx, by, bw = 24, 96, 312


def hx(h):
    """x on the health bar for a health between 0.8 and 1.4."""
    return bx + bw * (h - 0.8) / 0.6


def bar(marks=True):
    out = rect(bx, by, hx(1) - bx, 22, CORAL, 4) + rect(hx(1), by, bx + bw - hx(1), 22, LIME, 4)
    out += line(f"M{hx(1):g} {by - 10:g} L{hx(1):g} {by + 30:g}", LW, 3)
    if marks:
        out += txt(hx(1), by + 48, "1.00", 14, LW, weight=600)
        out += txt(bx + 2, by + 48, "unsafe", 13, CORAL, "start", weight=600) + txt(bx + bw - 2, by + 48, "safe", 13, LIME, "end", weight=600)
    return out


def marker(h, fill=LW):
    x = hx(h)
    return f'<path d="M{x:g} {by - 2:g} L{x - 10:g} {by - 20:g} L{x + 10:g} {by - 20:g} Z" fill="{fill}"/>'


figs["Cover"] = join(
    g("up", 0.1, txt(180, 34, "ether price falls", 15, MUT) + txt(180, 62, f"{money(START)} → {money(int(MKT))}", 26, LW, weight=600)),
    g("fade", 0.3, bar()),
    move(0.9, hx(float(HEALTH[START][1])) - hx(float(HEALTH[int(MKT)][1])), 0, marker(float(HEALTH[int(MKT)][1]))),
    g("pop", 1.8, rect(116, 170, 128, 62, LIME, 14) + txt(180, 196, "a bot", 17, G, weight=600) + txt(180, 218, "repays", 15, G)),
    drawn(f"M180 168 L180 154 L{hx(0.91):g} 154 L{hx(0.91):g} 122", 2.1, LIME),
    cap("someone has to act", 2.5, y=270, fs=18),
)

# ---------- 2 a loan with nobody to call ----------
t_lock, t_borrow, t_name, t_fall, t_lose = (T(2, "Alice locks", 0.3), T(2, "borrows twelve", 2.6), T(2, "does not know", 4.5),
                                             T(2, "falls far", 6.4), T(2, "lenders lose", 9.0))
BASE, SCALE = 232, 0.0075
h_eth, h_low, h_debt = START * ETH * SCALE, GAP * ETH * SCALE, BORROW * SCALE
figs["LockedEther"] = join(
    g("fade", t_lock, rect(8, 12, 104, 40, P, 10, LW) + txt(60, 38, "Alice", 15, LW, weight=600)),
    during(t_borrow, t_fall, arrow(122, 32, 222, 32, LIME)),
    g("fade", t_borrow, txt(230, 28, "borrowed", 13, MUT, "start") + txt(230, 48, money(BORROW), 17, LIME, "start", weight=600)),
    during(t_name, t_fall, rect(196, 60, 130, 28, CORAL, 8) + txt(261, 79, "name: unknown", 13, INK, weight=600)),
    g("fade", t_lock + 0.5,
      during(0, t_fall + 0.3, rect(60, BASE - h_eth, 90, h_eth, LIME, 6) + txt(105, BASE - h_eth - 8, money(START * ETH), 15, LW, weight=600))),
    g("fade", t_fall + 0.6, rect(60, BASE - h_low, 90, h_low, CORAL, 6) + txt(105, BASE - h_low + 24, money(GAP * ETH), 15, INK, weight=600)),
    g("fade", t_borrow + 0.4, rect(210, BASE - h_debt, 90, h_debt, LW, 6) + txt(255, BASE - h_debt - 8, money(BORROW), 15, LW, weight=600)),
    line(f"M30 {BASE} L330 {BASE}", MID, 3),
    g("fade", t_lock + 0.5, txt(105, BASE + 20, f"{ETH} ether, locked", 13, MUT)),
    g("fade", t_borrow + 0.4, txt(255, BASE + 20, "her debt", 13, MUT)),
    g("fade", t_lose, line(f"M46 {BASE - h_debt:g} L314 {BASE - h_debt:g}", CORAL, 2.5, dash=True)),
    cap("coins worth less than the loan", t_lose),
)

# ---------- 3 health says how safe ----------
t_count, t_div, t_start, t_fallh, t_1500, t_unsafe = (T(3, "eighty percent", 1.0), T(3, "Divide that", 3.4), T(3, "starts at", 5.6),
                                                      T(3, "As ether", 7.6), T(3, "At fifteen", 9.4), T(3, "Below one", 11.4))
steps = [(START, t_start), (1800, t_fallh), (1600, t_fallh + 0.9), (TRIG, t_1500), (int(MKT), t_unsafe)]
values = []
for i, (p, t) in enumerate(steps):
    h = HEALTH[p][1]
    col = CORAL if float(h) < 1 else LW
    node = txt(180, 205, f"ether {money(p)}", 15, MUT) + txt(180, 250, h, 38, col, weight=600)
    values.append(during(t, steps[i + 1][1] - 0.35, node) if i + 1 < len(steps) else g("fade", t, node))
mk = marker(float(HEALTH[int(MKT)][1]))
for i in range(len(steps) - 1, 0, -1):
    mk = move(steps[i][1], hx(float(HEALTH[steps[i - 1][0]][1])) - hx(float(HEALTH[steps[i][0]][1])), 0, mk)
figs["HealthBar"] = join(
    g("fade", t_count, txt(180, 24, f"coins' value × {THR}%", 16, LW, weight=600)),
    g("fade", t_div, line("M96 34 L264 34", LW, 2) + txt(180, 54, "debt", 16, LW, weight=600) + txt(300, 40, "= health", 15, LIME, weight=600)),
    g("fade", t_start - 0.4, bar()),
    g("fade", t_start, mk),
    *values,
    cap("below 1: unsafe", t_unsafe + 0.3, color=CORAL),
)

# ---------- 4 a contract cannot wake itself ----------
t_run, t_deal, t_repay, t_recv, t_bonus = (T(4, "only when", 0.5), T(4, "offers anyone", 3.2), T(4, "repay six", 6.4),
                                           T(4, "receive ether", 8.4), T(4, "The extra", 10.8))
figs["OpenDeal"] = join(
    market(money(int(MKT))),
    during(t_run, t_deal - 0.35, txt(104, 98, "waiting for a transaction", 14, MUT)),
    g("fade", t_deal, txt(180, 98, "open to anyone", 14, LIME, weight=600)),
    g("up", t_deal, rect(110, 182, 140, 50, P, 12, LIME) + txt(180, 213, "anyone", 16, LW, weight=600)),
    g("fade", t_repay, arrow(118, 176, 96, 78, LW) + txt(12, 122, "repays", 13, MUT, "start") + txt(12, 144, money(int(REPAY)), 18, LW, "start", weight=600)),
    g("fade", t_recv, arrow(250, 76, 232, 176, LIME) + txt(348, 122, "gets ether", 13, MUT, "end") + txt(348, 144, money(int(WORTH)), 18, LIME, "end", weight=600)),
    g("pop", t_bonus, rect(86, 244, 188, 40, LIME, 12) + txt(180, 270, f"bonus {money(BONUS_GET)}", 17, G, weight=600)),
)

# ---------- 5 requirements ----------
t_closed, t_right, t_early, t_earn, t_first = (T(5, "closed before", 0.6), T(5, "Be right", 4.2), T(5, "Be early", 8.0),
                                               T(5, "earn more", 10.4), T(5, "Right comes", 12.4))


def need(y, head, sub):
    return rect(20, y, 320, 54, P, 12, MID) + txt(40, y + 24, head, 16, LW, "start", weight=600) + txt(40, y + 44, sub, 13, MUT, "start")


figs["ThreeNeeds"] = join(
    g("fade", t_closed, txt(180, 26, "market: close unsafe loans in time", 14, LIME, weight=600)),
    g("up", t_right, need(44, "Right", "a failed try still pays gas")),
    g("up", t_early, need(110, "Early", "others watch the same loan")),
    g("up", t_earn, need(176, "Worth it", "earn more than it spends")),
    g("fade", t_first, rect(20, 44, 320, 54, "none", 12, LIME, 4) + txt(318, 78, "1st", 18, LIME, "end", weight=600)),
    cap("right comes first", t_first + 0.2, y=268),
)

# ---------- 6 how big ----------
t_loans, t_block, t_ask, t_rate, t_slip, t_only = (T(6, "One hundred thousand", 2.0), T(6, "block comes", 4.0), T(6, "Ask a node", 6.0),
                                                    T(6, "over eight", 8.6), T(6, "slip from", 11.0), T(6, "only about", 13.0))
per_dot = LOANS // 100
n_unsafe = UNSAFE[1900]
dots = [(34 + 18 * (i % 10), 40 + 18 * (i // 10)) for i in range(100)]
full, part = divmod(n_unsafe, per_dot)
lit = [circle(*dots[99 - i], 6.5, CORAL) for i in range(full)]
px, py = dots[99 - full]
lit.append(f'<path d="M{px:g} {py - 6.5:g} A6.5 6.5 0 0 1 {px:g} {py + 6.5:g} Z" fill="{CORAL}"/>')
figs["HowBig"] = join(
    g("fade", t_loans, join(*[circle(x, y, 6.5, MID) for x, y in dots]) + txt(115, 232, f"{LOANS:,} loans", 15, LW, weight=600)
      + txt(115, 250, f"one dot = {per_dot:,}", 12, MUT)),
    g("fade", t_block, txt(284, 56, "a block every", 13, MUT) + txt(284, 80, f"{SLOT} s", 20, LW, weight=600)),
    g("fade", t_ask, txt(284, 116, "ask about all", 13, MUT)),
    g("pop", t_rate, rect(222, 126, 126, 56, CORAL, 12) + txt(285, 150, f"{RPS:,}", 20, INK, weight=600) + txt(285, 172, "calls a second", 12, INK, weight=600)),
    g("fade", t_slip, txt(284, 204, f"{money(START)} → $1,900", 14, LW, weight=600)),
    g("pop", t_only, join(*lit)),
    g("fade", t_only + 0.3, txt(284, 228, f"{n_unsafe:,} unsafe", 17, CORAL, weight=600)),
    cap("check only what can break", t_only + 0.8, y=280),
)

# ---------- 7 first design ----------
t_block7, t_askall, t_own, t_coll, t_send, t_work = (T(7, "On each", 0.6), T(7, "asks about", 2.0), T(7, "repays with", 4.6),
                                                     T(7, "collects the", 6.4), T(7, "sends that", 8.0), T(7, "this works", 11.6))
figs["FirstDesign"] = join(
    g("fade", 0.1, market() + station(0, "Bot", "one loop", LW) + station(2, "Wallet", "own money", LW)),
    g("fade", t_block7, txt(284, 56, "new block", 14, LIME, weight=600)),
    g("fade", t_askall, arrow(40, 164, 40, 76, LW)),
    *[during(t_askall + 0.45 * i, t_askall + 0.45 * (i + 1), txt(52, 98, f"loan {i + 1}?", 14, LW, "start", weight=600)) for i in range(3)],
    g("fade", t_askall + 1.35, txt(52, 98, "the rest?", 14, LW, "start", weight=600)),
    g("fade", t_own, arrow(240, 194, 122, 194, LIME) + txt(180, 184, "repay", 13, LIME)),
    g("fade", t_coll, txt(297, 244, "+ ether", 14, LIME, weight=600)),
    g("fade", t_send, rect(140, 96, 130, 44, P, 10, MUT, 2, True) + txt(205, 115, "mempool", 14, LW, weight=600) + txt(205, 132, "public", 12, MUT)),
    g("fade", t_send + 0.4, arrow(100, 164, 152, 142, LW) + arrow(210, 94, 210, 74, LW)),
    cap("simple, fine when small", t_work),
)

# ---------- 8 three breaks ----------
t_many, t_slow, t_open, t_copy, t_empty, t_by = (T(8, "thousands of", 0.8), T(8, "Asking one", 3.4), T(8, "waits in", 5.6),
                                                 T(8, "copy it", 7.4), T(8, "wallet is", 9.4), T(8, "goes by", 11.0))


def row(y, head):
    return rect(8, y, 344, 74, P, 12, MID) + txt(20, y + 22, head, 14, LW, "start", weight=600)


queue = join(*[g("pop", t_many + 0.07 * i, rect(20 + 20 * i, 46, 15, 24, CORAL, 4)) for i in range(16)])
figs["ThreeBreaks"] = join(
    row(12, "Too slow"),
    queue,
    g("fade", t_slow, rect(20, 42, 19, 32, "none", 5, LW, 3)),
    g("fade", t_slow + 0.2, txt(340, 34, "one by one", 13, CORAL, "end", weight=600)),
    row(96, "Copied"),
    g("fade", t_open, pill(20, 128, 130, 32, "yours", MID, LW, LW)),
    g("up", t_copy, pill(206, 128, 134, 32, "copy, pays more", CORAL, CORAL, INK)),
    g("fade", t_copy + 0.5, txt(340, 118, "runs first", 13, CORAL, "end", weight=600)),
    row(180, "Out of cash"),
    g("fade", 0.2, rect(20, 212, 180, 26, MID, 6)),
    g("out", t_empty + 0.5, g("fade", 0.2, rect(20, 212, 180, 26, LIME, 6))),
    g("fade", t_empty + 0.9, txt(110, 230, "wallet empty", 14, CORAL, weight=600)),
    move(t_by, -92, 0, g("fade", t_by - 0.3, pill(232, 209, 108, 32, "next loan", P, CORAL, LW))),
    cap("each one loses the race", t_by + 0.8, y=280, color=CORAL),
)

# ---------- 10 sorted by trigger price ----------
t_read, t_keeps, t_work10, t_sort, t_drop, t_take, t_int = (T(10, "reads each", 1.6), T(10, "table of", 3.4), T(10, "work out", 7.0),
                                                            T(10, "Sort by", 10.0), T(10, "price falls", 11.4), T(10, "take the", 12.6),
                                                            T(10, "Interest adds", 15.0))
ry = [70 + 40 * i for i in range(len(ROWS))]
given = ["Alice", "Dan", "Bob", "Carol"]          # the order blocks happened to deliver them
rowsvg = []
for i, (n, trig, state) in enumerate(ROWS):
    inner = rect(20, ry[i], 230, 32, P, 8, MID) + txt(34, ry[i] + 21, n, 14, LW, "start", weight=600)
    hit = ""
    if state == "unsafe":
        hit = g("fade", t_take + 0.2 * i, rect(20, ry[i], 230, 32, CORAL, 8) + txt(34, ry[i] + 21, n, 14, INK, "start", weight=600)
                + txt(240, ry[i] + 21, money(trig), 14, INK, "end", weight=600))
    old = txt(240, ry[i] + 21, money(trig), 14, LW, "end", weight=600)
    price = g("fade", t_work10 + 0.15 * i, old)
    if n == "Alice":
        later = int(one(TBL, r"alice after one percent interest: trigger (\d+)")[0])
        price = g("out", t_int + 0.6, price) + g("fade", t_int + 0.95, txt(240, ry[i] + 21, money(later), 14, LIME, "end", weight=600))
    node = g("fade", t_keeps + 0.2 * given.index(n), inner) + price + hit
    rowsvg.append(move(t_sort, 0, ry[given.index(n)] - ry[i], node))
linepos = ry[2] - 4          # between the last unsafe row and the first safe one
assert [s for _, _, s in ROWS] == ["unsafe", "unsafe", "safe", "safe"]
figs["SortedTriggers"] = join(
    g("fade", t_read, txt(20, 30, "bot's own table", 15, LW, "start", weight=600)),
    g("fade", t_work10, txt(240, 54, "breaks below", 12, MUT, "end")),
    *rowsvg,
    move(t_drop, 0, ry[0] - 4 - linepos, g("fade", t_drop - 0.2,
         line(f"M14 {linepos} L262 {linepos}", CORAL, 3, dash=True)
         + txt(350, linepos - 4, "price now", 13, CORAL, "end") + txt(350, linepos + 14, money(NEWP), 16, CORAL, "end", weight=600))),
    g("fade", t_int, txt(180, 248, "+ interest: the price creeps up", 14, LIME)),
    cap("only check what the price passed", t_take + 0.8, y=280),
)

# ---------- 11 only the contract's price counts ----------
t_own11, t_exch, t_reads, t_above, t_rev, t_feed, t_test = (T(11, "own price", 1.0), T(11, "exchanges show", 3.0), T(11, "still reads", 4.8),
                                                            T(11, "just above", 7.2), T(11, "reverts", 9.4), T(11, "only warns", 11.4),
                                                            T(11, "Test the", 13.4))
t_upd = t_feed + 0.9
base11 = rect(8, 12, 344, 58, P, 12, LW) + txt(104, 38, "Lending market", 15, LW, weight=600) + txt(104, 58, "a smart contract", 13, MUT) \
    + rect(224, 18, 120, 46, MID, 8) + txt(284, 35, "contract's price", 12, MUT)
figs["TwoPrices"] = join(
    g("fade", 0.1, base11),
    g("fade", t_own11, rect(224, 18, 120, 46, "none", 8, LIME, 3)),
    during(t_reads, t_upd, txt(284, 56, money(int(ORA)), 17, LW, weight=600)),
    g("fade", t_upd + 0.35, txt(284, 56, money(int(MKT)), 17, CORAL, weight=600)),
    g("fade", t_exch, rect(8, 98, 128, 52, P, 10, MUT, 2, True) + txt(72, 118, "exchanges", 13, MUT) + txt(72, 141, money(int(MKT)), 17, CORAL, weight=600)),
    during(t_above, t_upd, txt(250, 98, f"Alice's health {ORAH}", 14, LW, weight=600)),
    g("fade", t_upd + 0.35, txt(250, 98, f"Alice's health {HBEF}", 14, CORAL, weight=600)),
    g("fade", 0.3, station(0, "Watch", "early warning", MID) + station(1, "Test call", "latest state", MID) + station(2, "Send", "", MID)),
    g("fade", t_exch + 0.3, arrow(63, 154, 63, 164, MUT)),
    during(t_above + 0.5, t_upd, move(t_above + 0.7, 0, 66, pill(252, 112, 90, 28, "send now", MID, LW, LW))),
    during(t_rev, t_upd, cross(297, 126, 12) + txt(236, 130, "reverts", 14, CORAL, "end", weight=600)),
    g("fade", t_test, station(1, "Test call", "latest state", LIME)),
    g("pop", t_test + 0.7, circle(228, 168, 12, LIME) + tick(228, 168, G, 3)),
    g("fade", t_test + 1.0, station(2, "Send", "", LIME) + arrow(236, 194, 241, 194, LIME)),
    cap("contract's price, then test, then send", t_test + 1.0, y=260, fs=14),
)

# ---------- 12 flash loan ----------
t_lend, t_bor, t_rep, t_get, t_sell, t_back, t_keep, t_gas, t_short, t_undo = (
    T(12, "lends with", 0.5), T(12, "Borrow six", 4.6), T(12, "Repay Alice's", 6.2), T(12, "Receive her", 7.6), T(12, "Sell it", 8.8),
    T(12, "Pay the", 10.0), T(12, "Our toy", 12.0), T(12, "gas takes", 14.4), T(12, "If any", 16.0), T(12, "everything is", 17.6))


def step(y, t, n, what, amount, col=LW):
    return g("up", t, rect(20, y, 320, 30, P, 8, MID) + circle(36, y + 15, 10, col) + txt(36, y + 19.5, str(n), 13, G, weight=600)
             + txt(54, y + 20, what, 14, LW, "start") + txt(330, y + 20, amount, 14, col, "end", weight=600))


figs["FlashLoan"] = join(
    g("fade", t_lend, txt(180, 24, "one transaction", 15, LIME, weight=600)),
    g("fade", t_lend, rect(10, 34, 340, 190, "none", 12, LIME, 2, True)),
    step(42, t_bor, 1, "borrow", f"+{money(int(REPAY))}", LIME),
    step(78, t_rep, 2, "repay Alice's debt", f"−{money(int(REPAY))}", CORAL),
    step(114, t_get, 3, "get her ether", f"{SEIZED} ETH"),
    step(150, t_sell, 4, "sell it", f"+${float(SOLD):,.0f}", LIME),
    step(186, t_back, 5, "pay back + fee", f"−{money(int(OWED))}", CORAL),
    g("pop", t_keep, txt(180, 250, f"left ${float(LEFT):,.0f}", 20, LIME, weight=600)),
    g("fade", t_gas, txt(180, 272, f"minus ${GAS} gas", 14, MUT)),
    during(t_short, t_undo + 0.3, rect(10, 34, 340, 190, "none", 12, CORAL, 4)),
    g("fade", t_undo, txt(180, 294, "short at any step? all undone", 14, CORAL, weight=600)),
)

# ---------- 13 private send ----------
t_mem, t_cp, t_first13, t_priv, t_drop13, t_cost, t_trust = (T(13, "In the mempool", 0.5), T(13, "copy your", 2.0), T(13, "run first", 3.6),
                                                             T(13, "send it through", 7.0), T(13, "leave out", 9.6), T(13, "costs no", 11.6),
                                                             T(13, "Now you", 13.4))
figs["PrivateSend"] = join(
    g("fade", 0.1, pill(8, 116, 84, 44, "Bot", P, LW, LW, 15) + rect(262, 92, 90, 92, P, 12, LW) + txt(307, 133, "block", 15, LW, weight=600)
      + txt(307, 154, "builder", 15, LW, weight=600)),
    g("fade", t_mem, rect(112, 26, 126, 62, P, 10, CORAL, 2, True) + txt(175, 50, "mempool", 14, LW, weight=600) + txt(175, 70, "public", 13, MUT)
      + arrow(62, 112, 108, 74, MUT) + arrow(242, 58, 286, 88, MUT)),
    g("up", t_cp, pill(246, 12, 104, 34, "copier", CORAL, CORAL, INK) + arrow(244, 30, 230, 38, CORAL)),
    g("fade", t_first13, txt(298, 66, "pays more", 13, CORAL, weight=600)),
    g("pop", t_priv - 0.2, cross(92, 88, 9)),
    g("fade", t_priv, rect(108, 180, 134, 62, P, 10, LIME) + txt(175, 204, "private relay", 14, LW, weight=600) + txt(175, 226, "hidden", 13, MUT)),
    g("fade", t_priv + 0.3, arrow(62, 166, 104, 196, LIME) + arrow(246, 212, 286, 188, LIME)),
    g("fade", t_drop13, txt(175, 264, "would revert? left out", 14, LIME, weight=600)),
    g("fade", t_cost, txt(175, 282, "a lost race costs no gas", 13, MUT)),
    g("fade", t_trust, rect(108, 180, 134, 62, "none", 10, CORAL, 4) + txt(56, 214, "trust it", 14, CORAL, weight=600)),
)

# ---------- 14 the walk ----------
t_pr, t_tab, t_test14, t_five, t_tip, t_land, t_climb, t_rest = (T(14, "price drops", 0.6), T(14, "table hands", 2.8), T(14, "test call", 4.8),
                                                                 T(14, "Five bots", 6.2), T(14, "highest payer", 9.0), T(14, "it lands", 10.6),
                                                                 T(14, "health climbs", 11.8), T(14, "other four", 13.8))
order = sorted(TIPS, key=lambda x: -x[1])
given14 = [n for n, _, _ in TIPS]
oy = [104 + 30 * i for i in range(5)]
txs = []
for i, (n, tip, state) in enumerate(order):
    body = rect(150, oy[i], 130, 25, MID, 6) + txt(160, oy[i] + 17, n, 13, LW, "start", weight=600) + txt(272, oy[i] + 17, f"pays ${tip}", 13, LW, "end")
    res = ""
    if state == "lands":
        res = g("fade", t_land, rect(150, oy[i], 130, 25, LIME, 6) + txt(160, oy[i] + 17, n, 13, G, "start", weight=600)
                + txt(272, oy[i] + 17, f"pays ${tip}", 13, G, "end")) + g("pop", t_land, tick(306, oy[i] + 12))
    else:
        res = g("pop", t_rest + 0.15 * i, cross(306, oy[i] + 12, 6))
    src = given14.index(n)
    txs.append(move(t_tip, 0, oy[src] - oy[i], g("fade", t_five + 0.2 * src, body)) + res)
figs["OneWinner"] = join(
    g("fade", 0.1, rect(8, 12, 344, 58, P, 12, LW) + txt(104, 38, "Lending market", 15, LW, weight=600) + txt(104, 58, "a smart contract", 13, MUT)
      + rect(224, 18, 120, 46, MID, 8) + txt(284, 35, "contract's price", 12, MUT)),
    swap(t_pr, txt(284, 56, money(int(ORA)), 17, LW, weight=600), txt(284, 56, money(int(MKT)), 17, CORAL, weight=600)),
    g("up", t_tab, pill(8, 104, 120, 36, "Alice's loan", CORAL, CORAL, INK, 14)),
    g("fade", t_test14, pill(8, 156, 120, 36, "test call ✓", P, LIME, LIME, 14) + arrow(68, 142, 68, 154, LW)),
    g("fade", t_five, txt(215, 92, "block order", 13, MUT)),
    *txs,
    g("fade", t_climb, txt(68, 222, "Alice's health", 13, MUT) + txt(68, 252, f"{HBEF} → {HAFT}", 20, LIME, weight=600)),
    cap("four revert: she is safe again", t_rest + 0.5, y=286),
)

# ---------- 15 the bonus dial ----------
t_gas15, t_five15, t_bigger, t_borr, t_ten, t_aave, t_comp = (T(15, "thirty dollars", 0.6), T(15, "five percent", 2.0), T(15, "bigger bonus", 7.6),
                                                              T(15, "borrower pays", 9.6), T(15, "Ten times", 11.0), T(15, "Aave's", 14.0),
                                                              T(15, "Compound's", 17.6))


def dial_row(y, b):
    return rect(8, y, 344, 34, P, 8, MID) + txt(46, y + 23, f"{b}%", 17, LW, weight=600)


parts = [g("fade", t_gas15, txt(46, 14, "bonus", 14, MUT) + txt(174, 14, "smallest debt worth it", 14, MUT) + txt(308, 14, "Alice", 14, MUT)
           + txt(132, 30, f"${GAS} gas", 14, LIME) + txt(308, 30, "loses", 14, MUT)),
         g("fade", t_ten, txt(218, 30, f"${int(GAS) * 10} gas", 14, CORAL))]
for i, (b, small, crash, loses, fall) in enumerate(DIAL):
    y = 34 + 40 * i
    assert b in (2, 5, 10)
    t = t_five15 if b == 5 else t_bigger + (0 if b == 10 else 0.4)
    parts.append(g("up", t, dial_row(y, b)))
    parts.append(g("fade", t + 0.3, txt(132, y + 23, money(small), 15, LIME, weight=600)))
    parts.append(g("fade", t_ten + 0.4 + 0.15 * i, txt(218, y + 23, money(crash), 15, CORAL, weight=600)))
    parts.append(g("fade", t_borr + 0.15 * i, txt(308, y + 23, money(loses), 15, LW, weight=600)))
figs["BonusDial"] = join(
    *parts,
    g("fade", t_ten, txt(180, 170, "gas × 10: smallest debt × 10", 14, CORAL, weight=600)),
    g("up", t_aave, rect(8, 186, 168, 58, P, 10, LIME) + txt(92, 208, "Aave v4", 14, LW, weight=600) + txt(92, 230, "bonus grows", 14, MUT)),
    g("up", t_comp, rect(184, 186, 168, 58, P, 10, LIME) + txt(268, 208, "Compound III", 14, LW, weight=600) + txt(268, 230, "takes the loan", 14, MUT)),
    cap("enough to act, not more", t_comp + 1.2, y=276),
)

# ---------- 16 too late ----------
t_helps, t_edge, t_below, t_jump, t_nothing, t_bad, t_study = (T(16, "helps only", 0.6), T(16, "here twelve", 4.4), T(16, "health gets", 7.0),
                                                               T(16, "Jump straight", 8.8), T(16, "nothing behind", 11.6), T(16, "bad debt", 13.4),
                                                               T(16, "study reports", 14.8))


def py16(p):
    """y for an ether price on the ladder."""
    return 40 + (1600 - p) * 0.34


def mark(p, label, col, x=20):
    y = py16(p)
    return line(f"M{x} {y:.1f} L190 {y:.1f}", col, 2, dash=True) + txt(x, y - 6, label, 16, col, "start", weight=600)


figs["BadDebt"] = join(
    g("fade", 0.2, txt(20, 22, "ether price", 15, MUT, "start") + mark(TRIG, f"{money(TRIG)} unsafe", LW)),
    g("fade", t_helps, rect(196, py16(TRIG), 10, py16(EDGE) - py16(TRIG), LIME, 4)),
    g("fade", t_edge, mark(EDGE, f"{money(EDGE)} limit", CORAL) + txt(214, py16((TRIG + EDGE) / 2) + 5, "helps", 17, LIME, "start", weight=600)),
    g("fade", t_below, rect(196, py16(EDGE) + 3, 10, py16(1000) - py16(EDGE) - 3, CORAL, 4)
      + txt(214, py16(EDGE) + 5, "makes it worse", 16, CORAL, "start", weight=600)),
    move(t_jump, 0, py16(1500) - py16(GAP), g("fade", t_jump - 0.3, circle(176, py16(GAP), 8, CORAL, LW) + txt(20, py16(GAP) + 5, f"jumps to {money(GAP)}", 16, LW, "start", weight=600))),
    g("pop", t_nothing, rect(214, 168, 138, 50, CORAL, 10) + txt(283, 190, money(LOST), 21, INK, weight=600) + txt(283, 210, "nothing behind it", 14, INK, weight=600)),
    g("fade", t_bad, txt(283, 236, "bad debt", 18, CORAL, weight=600)),
    g("up", t_study, rect(8, 244, 344, 48, P, 10, MUT) + txt(180, 264, "March 2020: a clogged chain", 17, LW, weight=600)
      + txt(180, 284, "one lender's bots got in too late", 16, MUT)),
)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures, timings from {'manifest' if CARDS else 'placeholders'}")
