"""Generate the bc-exchange-deposits short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-exchange-deposits/figures.py src/components/shorts/figures/bc-exchange-deposits
Every hash, count and amount comes from sims/*.out and sims/_facts.py, which scripts/lang/check.py
checks against real runs. Animation timings come from the narration's word timings in
public/shorts/bc-exchange-deposits/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-exchange-deposits"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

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
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


WALK, ATTACK, CHECKS = read("walk.out"), read("attack.out"), read("checks.out")
NEED = int(find(WALK, r"need (\d+)")[0][0])
TXID, AMT = find(WALK, r"pay (\w+) amount (\d+)")[0]
AGAIN = find(WALK, r"mined again in block (\d+)")[0][0]
START = find(WALK, r"start (\d+) (\w+)")[0]
OLD = dict((int(n), v) for n, v in find(WALK, r"old (\d+) (\w+)"))
NEW = dict((int(n), v) for n, v in find(WALK, r"new (\d+) (\w+)"))
LOSS = find(ATTACK, r"loss at one confirmation (\d+)")[0][0]
PUB = find(ATTACK, r"public (\d+) (\w+)")[0]
SEC = find(ATTACK, r"secret (\d+) (\w+)")
PAY1, PAY2 = find(CHECKS, r"receipt amounts (\d+) (\d+)")[0]
NAIVE, RIGHT = find(CHECKS, r"receipt naive (\d+) right (\d+)")[0]
TOKENS = find(CHECKS, r"token (\w+) symbol (\w+) (\w+)")
EV, BEFORE, AFTER, ARRIVED = find(CHECKS, r"fee event (\d+) before (\d+) after (\d+) arrived (\d+)")[0]
TOP, REAL, UNDONE, CARELESS = find(CHECKS, r"trace top-level (\d+) real (\d+) undone (\d+) careless (\d+)")[0]
IDX_A, IDX_B, IDX_TX = find(CHECKS, r"log block index first (\d+) again (\d+) inside tx (\d+)")[0]
COLD, HOT, LEDGER = find(CHECKS, r"sweep cold (\d+) hot (\d+) ledger (\d+)")[0]
assert NEED == 3 and sorted(OLD) == [6, 7] and sorted(NEW) == [6, 7, 8, 9, 10, 11]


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


def coin(x, y, v=AMT, r=13):
    return circle(x, y, r, LIME) + txt(x, y + 4.5, v, 13, G, weight=600)


def cross(x, y, r=7, color=CORAL, w=3.5):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def tick(x, y, color=LIME, w=3.5):
    return line(f"M{x - 7:g} {y:g} L{x - 2:g} {y + 6:g} L{x + 8:g} {y - 7:g}", color, w)


def block(x, y, w, h, n, hsh=None, fill=LW, ink=G, sub=None):
    out = rect(x, y, w, h, fill, 9) + txt(x + w / 2, y + (19 if (hsh or sub) else h / 2 + 5), f"block {n}", 13, ink, weight=600)
    if hsh:
        out += txt(x + w / 2, y + 37, hsh, 13, ink, code=True)
    if sub:
        out += txt(x + w / 2, y + 37, sub, 12, ink)
    return out


def ghost(x, y, w, h, n, color=CORAL, sub=None):
    out = rect(x, y, w, h, P, 9, color, 2, True) + txt(x + w / 2, y + (19 if sub else h / 2 + 5), f"block {n}", 13, color, weight=600)
    if sub:
        out += txt(x + w / 2, y + 37, sub, 12, color)
    return out


def join(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = join(
    g("up", 0.2, block(20, 46, 86, 56, 5) + line("M106 74 H134", LW, 3) + rect(134, 36, 96, 76, LIME, 10)
      + txt(182, 58, "block 6", 13, G, weight=600) + circle(182, 87, 17, G) + txt(182, 92, AMT, 15, LIME, weight=600)),
    g("fade", 0.6, ghost(254, 46, 86, 56, 7, MUT) + line("M230 74 H254", MUT, 2.5, True)),
    drawn("M182 114 V160 m-8 -10 l8 10 l8 -10", 0.9, LIME, 3),
    g("up", 1.3, rect(52, 166, 256, 66, P, 12, LW) + txt(70, 192, "balance", 14, MUT, "start")
      + txt(70, 216, "Alice", 14, LW, "start", weight=600) + txt(266, 210, "+" + AMT + " ?", 26, LIME, weight=600)),
    cap("When does a coin count?", 1.8, y=272),
)

# ---------- 2 the puzzle ----------
t_send, t_one, t_adds, t_trades, t_gone, t_how = (T(2, "Mallory sends", 0.4), T(2, "One block", 2.4), T(2, "adds them", 4.4),
                                                  T(2, "Mallory trades", 7.0), T(2, "gone from", 10.0), T(2, "How", 11.6))
figs["VanishedDeposit"] = join(
    g("fade", 0.1, block(16, 34, 92, 56, 5) + line("M108 62 H134", LW, 3)),
    g("fade", t_one, line("M108 62 H134", LW, 3)),
    g("out", t_gone, g("pop", t_one, rect(134, 26, 130, 72, LW, 9) + txt(199, 46, "block 6", 13, G, weight=600)
                       + txt(199, 68, "Mallory pays", 13, G) + txt(199, 86, AMT + " coins", 13, G, weight=600))),
    g("fade", t_gone + 0.35, ghost(134, 26, 130, 72, 6, CORAL, "gone") + cross(199, 82, 9)),
    g("up", t_send, rect(16, 130, 196, 84, P, 12, LW) + txt(32, 156, "Mallory's balance", 14, MUT, "start")),
    g("out", t_adds, g("fade", t_send + 0.2, txt(114, 196, "0", 30, LW, weight=600))),
    during(t_adds + 0.3, t_trades + 0.9, txt(114, 196, AMT, 30, LIME, weight=600)),
    g("fade", t_trades + 1.2, txt(114, 196, "0", 30, LW, weight=600)),
    drawn("M216 172 H256 m-9 -8 l9 8 l-9 8", t_trades + 0.6, LIME, 3),
    g("pop", t_trades + 0.9, pill(264, 148, 82, 48, "taken out", P, LIME, LIME, 13)),
    g("pop", t_how, rect(150, 228, 60, 34, CORAL, 9) + txt(180, 252, "How?", 16, INK, weight=600)),
    cap("the money left, the deposit did not stay", t_gone + 0.8, y=290, color=CORAL, fs=14),
)

# ---------- 4 the sorting line ----------
STATIONS = [("address", 16, 46), ("spot", 134, 46), ("check", 252, 46), ("wait", 252, 168), ("credit", 134, 168), ("store", 16, 168)]
cues = [T(4, "An address says", 2.0), T(4, "spots it", 4.0), T(4, "checks it", 5.0), T(4, "waits", 6.0),
        T(4, "credits the balance", 7.0), T(4, "stores the coins", 9.0)]
t_hole = T(4, "Each station", 10.6)
parts = [g("fade", 0.1, line("M62 98 H298 V220 H62", MID, 10))]
for i, (name, x, y) in enumerate(STATIONS):
    parts.append(g("up", 0.2 + 0.08 * i, rect(x, y, 92, 38, P, 9, MID) + txt(x + 46, y + 24, name, 14, LW, weight=600)))
    parts.append(g("fade", cues[i], rect(x, y, 92, 38, "none", 9, LIME, 3)))
POS = [(x + 46, y + 52) for _, x, y in STATIONS]
token = coin(POS[-1][0], POS[-1][1])
for i in range(len(POS) - 1, 0, -1):
    token = move(cues[i], POS[i - 1][0] - POS[i][0], POS[i - 1][1] - POS[i][1], token)
parts.append(g("pop", cues[0] + 0.3, token))
parts.append(cap("six stations, each one closes a hole", t_hole, y=276))
figs["SortingLine"] = join(*parts)

# ---------- 5 one address each ----------
t_who, t_seed, t_web, t_fresh, t_spend = (T(5, "tells the exchange", 0.6), T(5, "Part thirteen", 3.0), T(5, "A web server", 6.0),
                                          T(5, "fresh address", 8.4), T(5, "cannot spend", 10.4))
parts = [
    g("up", t_seed, pill(16, 16, 116, 40, "one seed", P, LW, LW, 14)),
    drawn("M136 36 H190 m-9 -8 l9 8 l-9 8", t_web - 0.5, LIME, 3),
    g("pop", t_web, rect(196, 8, 150, 60, LW, 10) + txt(271, 31, "web server", 14, G, weight=600)
      + txt(271, 52, "public key only", 13, G)),
]
for i, (who, addr) in enumerate([("Alice", "deposit-1"), ("Bob", "deposit-2"), ("Carol", "deposit-3")]):
    y = 92 + 44 * i
    parts.append(g("up", t_who if i == 0 else t_fresh + 0.3 * (i - 1), rect(150, y, 196, 36, P, 9, MID) + txt(164, y + 23, who, 14, LW, "start", weight=600)
                   + txt(336, y + 23, addr, 13, LIME, "end", code=True)))
parts += [
    g("fade", t_who + 0.6, rect(150, 92, 196, 36, "none", 9, LIME, 3)),
    g("fade", t_who, txt(16, 114, "who paid?", 14, MUT, "start")),
    during(t_who + 0.2, t_seed, coin(116, 110)),
    g("pop", t_spend, rect(16, 148, 112, 74, P, 10, CORAL, 2) + txt(72, 172, "spend", 14, CORAL, weight=600)
      + cross(72, 198, 11)),
    g("fade", t_who + 0.4, txt(180, 250, "toy address names", 12, MUT)),
    cap("can make addresses, cannot sign", t_spend + 0.4, y=280),
]
figs["UserAddresses"] = join(*parts)

# ---------- 6 own node, block by block ----------
t_web, t_own, t_order, t_hash, t_new, t_chg = (T(6, "website", 0.8), T(6, "your own full node", 3.6), T(6, "Take every block", 7.8),
                                               T(6, "save its hash", 9.4), T(6, "If a new block", 10.6), T(6, "chain has changed", 13.0))
figs["OwnNode"] = join(
    g("up", t_web, rect(8, 10, 164, 58, P, 10, CORAL, 2, True) + txt(90, 34, "someone's website", 13, CORAL, weight=600)
      + txt(90, 55, "take their word", 13, MUT)),
    g("fade", t_own, rect(8, 10, 164, 58, P, 10, MID) + txt(90, 34, "someone's website", 13, MUT)
      + line("M30 30 H150", CORAL, 2)),
    g("up", t_own, rect(188, 10, 164, 58, LW, 10) + txt(270, 34, "your own node", 14, G, weight=600)
      + txt(270, 55, "checks every block", 13, G)),
    g("pop", t_order, block(8, 96, 80, 48, START[0], START[1])),
    g("pop", t_order + 0.4, line("M88 120 H104", LW, 3) + block(104, 96, 80, 48, 6, OLD[6])),
    g("pop", t_order + 0.8, line("M184 120 H200", LW, 3) + block(200, 96, 80, 48, 7, OLD[7])),
    g("fade", t_hash, rect(8, 162, 164, 40, P, 9, LIME) + txt(20, 187, "saved tip", 13, MUT, "start")
      + txt(160, 187, OLD[7], 15, LIME, "end", code=True, weight=600)),
    g("up", t_new, rect(188, 162, 164, 66, P, 9, CORAL) + txt(270, 182, "new block 8", 14, LW, weight=600)
      + txt(200, 209, "parent", 13, MUT, "start") + txt(340, 209, NEW[7], 15, CORAL, "end", code=True, weight=600)),
    g("pop", t_chg, circle(180, 190, 15, CORAL) + txt(180, 196, "≠", 18, INK, weight=600)),
    g("fade", t_chg + 0.3, txt(180, 254, f"{NEW[7]} is not {OLD[7]}", 14, LW, code=True)),
    cap("the chain changed: walk back", t_chg + 0.5, y=284, color=CORAL),
)

# ---------- 7 pending then credited ----------
t_pend, t_see, t_trade, t_one, t_top, t_three = (T(7, "into the ledger", 0.8), T(7, "can see it", 3.0), T(7, "cannot trade", 4.0),
                                                 T(7, "confirmation one", 6.0), T(7, "each block on top", 8.0), T(7, "credits at three", 10.0))
t_two, t_thr = t_top + 0.3, max(t_three - 0.1, t_top + 1.4)
parts = [g("fade", 0.1, txt(14, 20, "chain", 13, MUT, "start"))]
for i, (n, t) in enumerate([(6, t_pend), (7, t_two), (8, t_thr)]):
    x = 14 + 116 * i
    fill, ink = (LW, G) if i == 0 else (MID, LW)
    inner = rect(x, 30, 100, 60, fill, 9) + txt(x + 50, 52 if i == 0 else 65, f"block {n}", 13, ink, weight=600)
    if i:
        inner = line(f"M{x - 16} 60 H{x}", LW, 3) + inner
    else:
        inner += circle(x + 50, 73, 12, G) + txt(x + 50, 78, AMT, 13, LIME, weight=600)
    parts.append(g("pop", t, inner))
    parts.append(g("pop", (t_one if i == 0 else t) + 0.3, circle(x + 50, 108, 12, LIME) + txt(x + 50, 113, i + 1, 14, G, weight=600)))
parts += [
    g("up", t_pend, rect(14, 140, 332, 96, P, 12, LW) + txt(30, 168, "ledger", 13, MUT, "start")
      + txt(30, 202, "Alice", 16, LW, "start", weight=600) + txt(108, 202, "+" + AMT, 18, LW, "start", weight=600)),
    during(t_pend + 0.2, t_thr + 0.4, pill(232, 184, 100, 28, "pending", P, MUT, MUT, 14)),
    g("pop", t_thr + 0.8, pill(232, 184, 100, 28, "credited ✓", LIME, LIME, G, 14)),
    g("fade", t_see, txt(30, 226, "visible", 13, LIME, "start")),
    during(t_trade, t_thr + 0.4, txt(332, 226, "trade: locked", 13, CORAL, "end")),
    g("fade", t_thr + 0.8, txt(332, 226, "trade: open", 13, LIME, "end")),
    cap(f"toy rule: credit at {NEED} confirmations", t_thr + 1.0, y=274),
]
figs["PendingRow"] = join(*parts)

# ---------- 8 the reorg ----------
t_al, t_two, t_long, t_off, t_row, t_bal = (T(8, "five coins sit", 0.6), T(8, "two confirmations", 2.6), T(8, "longer branch", 4.6),
                                            T(8, "takes them off", 7.2), T(8, "removes the pending", 8.6), T(8, "balance never moved", 10.2))
X = [8, 80, 152, 224]
parts = [
    g("fade", 0.1, block(X[0], 52, 62, 48, 5, START[1]) + line(f"M70 76 H{X[1]}", LW, 3)),
    g("out", t_off, g("pop", t_al, block(X[1], 52, 62, 48, 6, OLD[6], LIME) + coin(X[1] + 54, 52, r=11))),
    g("out", t_off, g("pop", t_al + 0.3, line(f"M142 76 H{X[2]}", LW, 3) + block(X[2], 52, 62, 48, 7, OLD[7]))),
    during(t_two, t_off, txt(X[2] + 31, 34, "2 confirms", 13, LIME, weight=600)),
    g("fade", t_off + 0.35, ghost(X[1], 52, 62, 48, 6) + ghost(X[2], 52, 62, 48, 7)),
    drawn(f"M39 100 V140 H{X[1]}", t_long, LIME, 3),
]
for i, n in enumerate([6, 7, 8]):
    x = X[1] + 72 * i
    inner = block(x, 116, 62, 48, n, NEW[n])
    if i:
        inner = line(f"M{x - 10} 140 H{x}", LW, 3) + inner
    parts.append(g("pop", t_long + 0.2 + 0.3 * i, inner))
parts += [
    g("fade", t_long + 1.1, txt(296, 145, "longer", 13, LIME, "start", weight=600)),
    g("up", t_al + 0.2, rect(8, 196, 344, 44, P, 10, LW) + txt(24, 224, f"Alice +{AMT}", 15, LW, "start", weight=600)),
    during(t_al + 0.4, t_row, pill(236, 205, 104, 26, "pending", P, MUT, MUT, 13)),
    g("pop", t_row + 0.35, pill(236, 205, 104, 26, "removed", CORAL, CORAL, INK, 13)),
    g("fade", t_row + 0.1, line("M24 219 H104", CORAL, 3)),
    g("pop", t_bal, txt(180, 268, "Alice's balance: 0, before and after", 14, LW, weight=600)),
    cap("nothing to claw back", t_bal + 1.0, y=290),
]
figs["ReorgPullback"] = join(*parts)

# ---------- 9 one row ----------
t_pool, t_lands, t_hash, t_again, t_once, t_tok, t_place = (
    T(9, "waits in the mempool", 0.8), T(9, "lands in block", 2.8), T(9, "knows it by", 4.6), T(9, "counts again", 7.4),
    T(9, "credited once", 9.0), T(9, "For tokens", 10.6), T(9, "place in the block", 13.0))


def chip(x, y):
    return rect(x, y, 92, 28, LIME, 8) + txt(x + 46, y + 19, "tx " + TXID, 13, G, code=True, weight=600)


parts = [
    g("fade", 0.1, rect(8, 8, 130, 62, P, 10, MID, 2, True) + txt(73, 27, "mempool", 13, MUT)),
    g("fade", t_pool, move(t_lands, 27 - 235, 36 - 36, chip(235, 36))),
    g("up", 0.2, rect(206, 8, 146, 62, "none", 10, LW) + txt(279, 27, f"block {AGAIN}", 14, LW, weight=600)),
    g("up", 0.3, rect(8, 84, 344, 66, P, 10, LW) + txt(22, 108, "row key", 13, MUT, "start")
      + txt(22, 136, "tx " + TXID, 15, LIME, "start", code=True, weight=600) + txt(150, 136, "+" + AMT, 16, LW, "start", weight=600)),
    g("fade", t_hash, rect(16, 118, 110, 26, "none", 7, LIME, 2.5)),
    during(t_again, t_again + 0.7, txt(340, 108, f"1 of {NEED}", 13, MUT, "end")),
    during(t_again + 0.75, t_once - 0.1, txt(340, 108, f"2 of {NEED}", 13, MUT, "end")),
    g("fade", t_once, txt(340, 108, f"{NEED} of {NEED}", 13, LIME, "end")),
    g("pop", t_once + 0.2, pill(232, 118, 108, 26, "credited once", LIME, LIME, G, 13)),
    g("up", t_tok, rect(8, 164, 344, 94, P, 10, MID) + txt(22, 188, "a token event's position", 13, MUT, "start")
      + txt(214, 188, "1st time", 13, MUT) + txt(304, 188, "again", 13, MUT)),
    g("fade", t_tok + 0.5, txt(22, 216, "inside the block", 14, LW, "start") + txt(214, 216, IDX_A, 16, LW, code=True)),
    g("pop", t_place + 0.2, txt(304, 216, IDX_B, 16, CORAL, code=True, weight=600)),
    g("fade", t_tok + 1.0, txt(22, 244, "inside the transaction", 14, LW, "start") + txt(214, 244, IDX_TX, 16, LIME, code=True)
      + txt(304, 244, IDX_TX, 16, LIME, code=True, weight=600)),
    cap("key by what never changes", t_place + 0.9, y=284),
]
figs["OneRow"] = join(*parts)

# ---------- 10 the double spend ----------
t_power, t_pub, t_hid, t_credit, t_take, t_long, t_short, t_may = (
    T(10, "a lot of mining", 0.8), T(10, "public chain pays", 2.8), T(10, "a hidden branch", 4.8), T(10, "Credit at one", 7.8),
    T(10, "takes out", 9.6), T(10, "longer branch appears", 11.4), T(10, "five coins short", 13.6), T(10, "In May", 15.4))
parts = [
    g("fade", 0.1, block(8, 58, 62, 48, PUB[0] and 5, START[1])),
    g("fade", t_power, txt(8, 22, "Mallory has much mining power", 13, CORAL, "start", weight=600)),
    g("out", t_long + 0.4, g("pop", t_pub, line("M70 82 H92", LW, 3) + block(92, 52, 108, 60, 6, fill=LIME, sub="pays exchange"))),
    g("fade", t_long + 0.75, ghost(92, 52, 108, 60, 6, CORAL, "replaced")),
    g("fade", 0.2, txt(214, 46, "public", 13, MUT, "start")),
    during(t_hid, t_long, line("M39 106 V154 H92", MUT, 2.5, True) + ghost(92, 124, 108, 60, 6, MUT, "pays Mallory")
           + line("M200 154 H216", MUT, 2.5, True) + ghost(216, 124, 80, 60, 7, MUT)
           + txt(304, 158, "hidden", 13, MUT, "start")),
    g("fade", t_long + 0.3, line("M39 106 V154 H92", CORAL, 3) + block(92, 124, 108, 60, 6, SEC[0][1], CORAL, INK)
      + line("M200 154 H216", CORAL, 3) + block(216, 124, 80, 60, 7, SEC[1][1], CORAL, INK)
      + txt(304, 158, "longer", 13, CORAL, "start", weight=600)),
    g("up", t_credit, rect(8, 200, 190, 44, P, 10, LW) + txt(22, 228, "credited", 14, MUT, "start")
      + txt(184, 228, "+" + AMT, 18, LIME, "end", weight=600)),
    drawn("M202 222 H228 m-8 -7 l8 7 l-8 7", t_take, LIME, 3),
    g("pop", t_take + 0.2, pill(236, 200, 116, 44, "value taken out", P, CORAL, LW, 12)),
    during(t_short, t_may, txt(180, 270, f"exchange is {LOSS} coins short", 15, CORAL, weight=600)),
    g("fade", t_may + 0.3, txt(180, 270, "May 2018: Bitcoin Gold", 15, LW, weight=600)),
    cap("a block is not yet money", t_may + 1.6, y=292),
]
figs["HiddenBranch"] = join(*parts)

# ---------- 11 how long ----------
BTC, ETC = _facts.KRAKEN["Bitcoin"], _facts.KRAKEN["Ethereum Classic"]
t_no, t_more, t_kr, t_btc, t_etc, t_big = (T(11, "No protocol rule", 0.5), T(11, "More confirmations", 2.6), T(11, "Kraken asks", 6.4),
                                           T(11, "three confirmations", 7.4), T(11, "On Ethereum Classic", 9.4),
                                           T(11, "two thousand", 10.8))
figs["ChainWaits"] = join(
    g("pop", t_no, pill(70, 14, 220, 34, "no protocol rule", P, CORAL, LW, 14)),
    g("fade", t_more, txt(180, 76, "more confirmations, harder rewrite", 14, LW)),
    g("fade", t_kr, txt(16, 112, f"confirmations on Kraken, {_facts.KRAKEN_DATE}", 13, MUT, "start")),
    g("up", t_btc, txt(16, 144, "Bitcoin", 15, LW, "start", weight=600) + txt(344, 144, f"{BTC}", 20, LIME, "end", weight=600)),
    f'<rect class="grow" style="--d:{t_btc + 0.2:.2f}s" x="16" y="154" width="{max(2, 328 * BTC / ETC):.1f}" height="22" rx="1" fill="{LIME}"/>',
    g("up", t_etc, txt(16, 208, "Ethereum Classic", 15, LW, "start", weight=600)),
    g("pop", t_big + 0.2, txt(344, 208, f"{ETC:,}", 20, CORAL, "end", weight=600)),
    f'<rect class="grow" style="--d:{t_big:.2f}s" x="16" y="218" width="328" height="22" rx="4" fill="{CORAL}"/>',
    g("fade", t_big + 0.6, txt(180, 262, "bars drawn to scale", 13, MUT)),
    cap("a choice about risk, per chain", t_big + 1.0, y=286),
)

# ---------- 12 finalized ----------
t_tags, t_latest, t_fin, t_credit = (T(12, "latest safe and finalized", 1.0), T(12, "drop the latest", 4.6),
                                     T(12, "Undoing a finalized", 6.6), T(12, "credit a deposit", 10.0))
t_cover = T(12, "finalized block covers", 11.4)
BX = [8 + 50 * i for i in range(7)]
parts = [g("fade", 0.1, line("M28 130 H328", MID, 4))]
for i, x in enumerate(BX):
    fill = MID if i else LW
    parts.append(g("pop", 0.15 + 0.08 * i, rect(x, 108, 42, 44, fill, 8, LW, 1.5)))
parts += [
    g("pop", 0.9, coin(BX[3] + 21, 130, r=12)),
    g("fade", t_tags + 1.2, line(f"M{BX[6] + 21} 100 V76", LW) + txt(BX[6] + 36, 66, "latest", 14, LW, "end", weight=600)),
    g("fade", t_tags + 1.6, line(f"M{BX[4] + 21} 100 V76", MUT) + txt(BX[4] + 21, 66, "safe", 14, MUT, weight=600)),
    g("fade", t_tags + 2.0, move(t_cover, BX[1] - BX[3], 0,
                                 line(f"M{BX[3] + 21} 160 V188", LIME, 3) + txt(BX[3] + 21, 208, "finalized", 14, LIME, weight=600))),
    g("pop", t_latest, rect(BX[6] - 3, 105, 48, 50, "none", 10, CORAL, 3)),
    g("fade", t_latest + 0.3, txt(BX[6] + 40, 40, "can be dropped", 13, CORAL, "end", weight=600)),
    g("fade", t_fin, txt(8, 236, "undo costs a huge stake", 13, MUT, "start")),
    during(1.1, t_cover + 0.6, txt(BX[3] + 21, 96, "pending", 13, LW, weight=600)),
    g("pop", t_cover + 0.9, pill(BX[3] - 21, 78, 84, 24, "credited ✓", LIME, LIME, G, 13)),
    cap("credit at or below finalized", t_cover + 1.1, y=276),
]
figs["FinalizedLine"] = join(*parts)

# ---------- 13 receipts ----------
t_blk, t_fail, t_shows, t_read, t_only = (T(13, "sit in a block", 1.6), T(13, "still fail", 3.0), T(13, "shows the amount", 5.6),
                                          T(13, "read its receipt", 7.6), T(13, "only a status", 9.2))
figs["FailedReceipt"] = join(
    g("up", 0.2, rect(8, 8, 344, 148, P, 12, LW) + txt(22, 32, "one block", 13, MUT, "start")
      + txt(214, 32, "amount", 13, MUT) + txt(304, 32, "status", 13, MUT)),
    g("up", t_blk, rect(18, 46, 324, 44, MID, 8) + txt(32, 74, "payment 1", 14, LW, "start") + txt(214, 75, PAY1, 18, LW, weight=600)),
    g("up", t_blk + 0.35, rect(18, 100, 324, 44, MID, 8) + txt(32, 128, "payment 2", 14, LW, "start") + txt(214, 129, PAY2, 18, LW, weight=600)),
    g("fade", t_fail, rect(18, 100, 324, 44, "none", 8, CORAL, 2.5)),
    g("fade", t_shows, circle(214, 122, 16, "none", CORAL, 2.5)),
    g("pop", t_read, pill(264, 55, 74, 26, "success", LIME, LIME, G, 13)),
    g("pop", t_read + 0.4, pill(264, 109, 74, 26, "failed", CORAL, CORAL, INK, 13)),
    g("up", t_read, txt(24, 196, "scan amounts only", 14, MUT, "start") + txt(336, 196, NAIVE, 22, CORAL, "end", weight=600)),
    g("fade", t_only + 0.3, line("M310 188 H340", CORAL, 3)),
    g("up", t_only, txt(24, 234, "check the receipt", 14, LW, "start", weight=600) + txt(336, 234, RIGHT, 22, LIME, "end", weight=600)),
    cap("in a block is not the same as paid", t_only + 0.8, y=278),
)

# ---------- 14 same symbol ----------
t_words, t_copy, t_addr, t_list, t_rej = (T(14, "are words", 1.0), T(14, "copy both", 3.4), T(14, "Only the contract address", 5.6),
                                          T(14, "Keep a list", 8.0), T(14, "reject everything", 9.8))
(GOOD_A, SYM, _), (BAD_A, SYM2, _) = TOKENS
assert SYM == SYM2


def token_card(x, addr, color):
    return (rect(x, 16, 150, 120, P, 12, color) + circle(x + 75, 62, 30, LW) + txt(x + 75, 68, SYM, 15, G, weight=600)
            + txt(x + 75, 116, "symbol " + SYM, 13, MUT))


figs["SameSymbol"] = join(
    g("up", t_words, token_card(16, GOOD_A, LW)),
    g("up", t_copy, token_card(194, BAD_A, LW)),
    g("pop", t_addr, pill(36, 144, 110, 28, GOOD_A, P, LIME, LIME, 14, True)),
    g("pop", t_addr + 0.4, pill(214, 144, 110, 28, BAD_A, P, CORAL, CORAL, 14, True)),
    g("up", t_list, rect(68, 194, 224, 46, P, 10, LIME) + txt(84, 222, "accepted:", 14, MUT, "start")
      + txt(276, 222, GOOD_A, 15, LIME, "end", code=True, weight=600)),
    drawn("M91 176 V184 H150 V192", t_list + 0.5, LIME, 3),
    g("pop", t_list + 1.0, circle(32, 217, 15, LIME) + tick(32, 217, G)),
    g("pop", t_rej, g("shake", t_rej + 0.3, circle(328, 217, 15, CORAL) + cross(328, 217, 6, INK))),
    g("fade", t_rej + 0.3, rect(194, 16, 150, 120, "none", 12, CORAL, 3)),
    g("fade", 0.2, txt(180, 262, "toy addresses", 12, MUT)),
    cap("check the address, not the name", t_rej + 0.6, y=286),
)

# ---------- 15 what arrived ----------
t_fee, t_event, t_recv, t_cmp, t_after = (T(15, "keep a fee", 1.0), T(15, "event can say", 3.2), T(15, "you receive", 4.8),
                                          T(15, "compare your balance", 6.6), T(15, "before and after", 8.0))
S = 1.5
base = 236
h0, h1 = int(BEFORE) * S, int(AFTER) * S
figs["BalanceChange"] = join(
    g("up", t_event, rect(8, 14, 150, 66, P, 10, LW) + txt(83, 38, "the event says", 13, MUT) + txt(83, 68, EV, 24, LW, code=True, weight=600)),
    g("pop", t_fee, pill(8, 96, 150, 30, "token keeps a fee", P, CORAL, CORAL, 13)),
    g("fade", 0.3, line(f"M178 {base} H346", MUT, 2) + txt(212, base + 20, "before", 13, MUT) + txt(304, base + 20, "after", 13, MUT)),
    g("up", t_cmp, rect(188, base - h0, 48, h0, MID, 3, LW, 1.5) + txt(212, base - h0 - 8, BEFORE, 15, LW, weight=600)),
    g("up", t_after, rect(280, base - h1, 48, h0 and h1, MID, 3, LW, 1.5) + txt(304, base - h1 - 8, AFTER, 15, LW, weight=600)),
    g("pop", t_after + 0.6, rect(280, base - h1, 48, h1 - h0, LIME, 3) + txt(304, base - h1 + (h1 - h0) / 2 + 6, "+" + ARRIVED, 17, G, weight=600)),
    g("up", t_after + 1.0, rect(8, 144, 150, 66, P, 10, LIME) + txt(83, 168, "really arrived", 13, MUT)
      + txt(83, 198, ARRIVED, 24, LIME, code=True, weight=600)),
    cap("credit the change in balance", t_after + 1.6, y=286),
)

# ---------- 16 inner calls ----------
t_send, t_names, t_log, t_scan, t_trace, t_back = (T(16, "contract sends ether", 0.8), T(16, "names the contract", 2.8),
                                                   T(16, "no log appears", 5.0), T(16, "plain scan misses", 6.6),
                                                   T(16, "call trace shows", 8.2), T(16, "rolled back", 11.0))
figs["InnerCall"] = join(
    g("up", 0.2, rect(8, 8, 344, 44, P, 10, LW) + txt(22, 36, "transaction to:", 14, MUT, "start")
      + txt(338, 36, "shop-contract", 14, LW, "end", code=True, weight=600)),
    g("fade", t_names, rect(200, 16, 148, 28, "none", 7, CORAL, 2.5)),
    g("fade", t_log, txt(14, 74, "logs: none", 13, CORAL, "start", weight=600)),
    g("fade", t_scan, txt(346, 74, "scan sees no deposit", 13, CORAL, "end", weight=600)),
    g("fade", t_trace, txt(14, 100, "call trace", 13, LIME, "start", weight=600) + rect(8, 108, 140, 40, LW, 9)
      + txt(78, 133, "shop-contract", 13, G, code=True)),
    drawn("M148 122 H212", t_trace + 0.3, LIME, 3),
    g("pop", t_trace + 0.8, rect(214, 104, 138, 40, LIME, 9) + txt(283, 129, "deposit-1", 13, G, code=True, weight=600)
      + circle(180, 122, 13, LIME) + txt(180, 127, REAL, 14, G, weight=600)),
    drawn("M78 148 V206 H96", t_trace + 1.0, MUT, 2.5),
    g("fade", t_trace + 1.4, rect(96, 186, 90, 40, P, 9, MUT) + txt(141, 211, "helper", 13, LW, code=True)
      + line("M186 206 H212", MUT, 2.5) + rect(214, 186, 138, 40, P, 9, MUT) + txt(283, 211, "deposit-1", 13, LW, code=True)
      + txt(199, 196, UNDONE, 14, LW, weight=600)),
    g("pop", t_back - 0.5, rect(92, 180, 256, 52, "none", 10, CORAL, 2.5, True) + txt(141, 250, "call failed", 13, CORAL, weight=600)),
    g("pop", t_back, cross(283, 206, 13)),
    cap(f"credit {REAL}, not {CARELESS} and not {TOP}", t_back + 0.6, y=284),
)

# ---------- 17 sweep ----------
t_split, t_move, t_little, t_ledger, t_tok, t_gas = (T(17, "hot and cold", 1.0), T(17, "moves coins", 3.2), T(17, "keeps a little", 5.0),
                                                     T(17, "not the customer's balance", 7.2), T(17, "A token address", 9.0),
                                                     T(17, "pay the gas", 11.6))
parts = [
    g("up", 0.2, rect(8, 40, 116, 62, P, 10, LW) + txt(66, 64, "deposit", 14, LW, weight=600) + txt(66, 86, "addresses", 13, MUT)),
    g("up", t_split, rect(236, 8, 116, 62, P, 10, CORAL) + txt(294, 32, "hot", 14, LW, weight=600) + txt(294, 54, "online", 13, MUT)),
    g("up", t_split + 0.3, rect(236, 96, 116, 62, LW, 10) + txt(294, 120, "cold vault", 14, G, weight=600) + txt(294, 142, "offline", 13, G)),
    g("fade", t_move - 0.3, line("M124 62 C170 62 180 127 236 127", MID, 3) + line("M124 62 C170 62 180 39 236 39", MID, 3)),
    g("fade", t_move, move(t_move + 0.3, 140 - 222, 62 - 127, coin(222, 127, COLD, 14))),
    g("fade", t_little, move(t_little + 0.3, 140 - 222, 62 - 39, coin(222, 39, HOT, 12))),
    g("pop", t_ledger, rect(8, 126, 180, 46, P, 10, LIME) + txt(22, 155, "Alice's balance", 14, LW, "start")
      + txt(176, 156, LEDGER, 20, LIME, "end", weight=600)),
    g("up", t_tok, rect(8, 198, 150, 52, P, 10, LW) + txt(83, 220, "token address", 13, LW, weight=600)
      + swap(t_gas, txt(83, 240, "no ether", 13, CORAL), txt(83, 240, "ether for gas", 13, LIME, weight=600))),
    g("fade", t_gas - 0.3, move(t_gas, 130, 0, circle(182, 224, 14, LIME) + txt(182, 229, "Ξ", 15, G, weight=600))),
    g("fade", t_gas + 0.3, line("M234 224 H204 m9 -8 l-9 8 l9 8", LIME, 3) + pill(240, 209, 108, 30, "gas first", P, LIME, LIME, 13)),
    cap("the coins move, the ledger does not", t_ledger + 1.0, y=284),
]
figs["SweepVault"] = join(*parts)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures to {OUT}" + ("" if CARDS else " (placeholder timings)"))
