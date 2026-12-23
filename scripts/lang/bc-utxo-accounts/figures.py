"""Generate the bc-utxo-accounts short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-utxo-accounts/figures.py src/components/shorts/figures/bc-utxo-accounts
Every amount, address and nonce comes from sims/_ledger.py, which the sims in scripts/lang/check.py
assert. Animation timings come from the narration's word timings in
public/shorts/bc-utxo-accounts/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import _ledger as L  # noqa: E402

OUT = sys.argv[1]
SLUG = "bc-utxo-accounts"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"

# ---------- the numbers on the cards ----------
after_bob, FEE1 = L.spend(L.NOTES, L.PAY_BOB)
after_carol, FEE2 = L.spend(after_bob, L.PAY_CAROL)
_, FEE_FORGOT = L.spend(L.NOTES, L.FORGOT_CHANGE)
acc1 = L.transfer(L.ACCOUNTS, L.SEND_BOB)
c = L.coins
FIVE, TWO, ONE = (L.NOTES[k][1] for k in ("five", "two", "one"))
BOB3 = L.PAY_BOB["make"]["bob3"]
CH19 = L.PAY_BOB["make"]["change19"]
CAROL3 = L.PAY_CAROL["make"]["carol3"]
CH08 = L.PAY_CAROL["make"]["change08"]
TOTAL = L.balance(L.NOTES, "Alice")
IN_CAROL = sum(after_bob[k][1] for k in L.PAY_CAROL["spend"])
OUT_CAROL = CAROL3[1] + CH08[1]
A_BEFORE, N_BEFORE = L.ACCOUNTS["Alice"]
A_AFTER, N_AFTER = acc1["Alice"]
B_BEFORE, B_AFTER = L.ACCOUNTS["Bob"][0], acc1["Bob"][0]
B_TWICE = L.transfer(acc1, L.SEND_BOB, check_nonce=False)["Bob"][0]
SENT = c(L.SEND_BOB["value"])
NONCE = L.SEND_BOB["nonce"]
RAN, NEXT, _left = L.run_in_order(L.ORDER_EXPECTS, L.ORDER_ARRIVALS)
FIRST, SECOND = RAN  # the one that arrives second runs first
assert [SECOND, FIRST] == L.ORDER_ARRIVALS and not _left
VOTES = L.votes_after(L.VOTE_CALLS)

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
    card_ = CARDS[card - 1]
    words = [norm(w) for w in card_["text"].split()]
    start = 0
    for t in TITLES:
        tw = [norm(w) for w in t.split()]
        if words[:len(tw)] == tw:
            start = len(tw)
    ph = [norm(w) for w in phrase.split()]
    for i in range(start, len(words) - len(ph) + 1):
        if words[i:i + len(ph)] == ph:
            return card_["words"][i][0]
    raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def swap(t, old, new):
    """old is shown until t, then new takes its place."""
    return g("out", t, old) + g("fade", t + 0.3, new)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    k = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{k} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, d, color=LW, w=2.5):
    """A line that draws itself from (x1, y1) to (x2, y2), then gets a head."""
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    a = (x2 - 9 * ux - 5 * uy, y2 - 9 * uy + 5 * ux)
    b = (x2 - 9 * ux + 5 * uy, y2 - 9 * uy - 5 * ux)
    head = line(f"M{a[0]:.1f} {a[1]:.1f} L{x2:g} {y2:g} L{b[0]:.1f} {b[1]:.1f}", color, w)
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", d, color, w) + g("fade", d + 0.45, head)


def tick(x, y, r=9, color=LIME):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r + 3}" fill="{P}" stroke="{color}" stroke-width="2"/>' + line(
        f"M{x - r * 0.6:g} {y:g} L{x - r * 0.1:g} {y + r * 0.5:g} L{x + r * 0.65:g} {y - r * 0.5:g}", color, 3)


def cross(x, y, r=12, color=CORAL, w=4):
    return line(f"M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}", color, w)


def note(x, y, amount, who, fill=LW, w=72, h=46):
    """An unspent output drawn as a banknote."""
    ink = INK if fill == CORAL else G
    return (rect(x, y, w, h, fill, 6)
            + f'<rect x="{x + 4:g}" y="{y + 4:g}" width="{w - 8:g}" height="{h - 8:g}" rx="3" fill="none" stroke="{ink}" stroke-width="1.2" stroke-dasharray="3 3" opacity=".5"/>'
            + txt(x + w / 2, y + 24, amount, 19, ink, code=True, weight=600)
            + txt(x + w / 2, y + h - 8, who, 12, ink, weight=600))


def ghost(x, y, w=72, h=46, label="spent"):
    return rect(x, y, w, h, "none", 6, MID, 2, True) + txt(x + w / 2, y + h / 2 + 4.5, label, 12, MUT)


def box(x, y, w, h, title="", stroke=MID, fill=P):
    s = rect(x, y, w, h, fill, 10, stroke)
    if title:
        s += txt(x + w / 2, y + 18, title, 12, MUT, weight=600)
    return s


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def envelope(x, y, w, h, top, bottom, color=LW, ink=G):
    body = rect(x, y, w, h, color, 7)
    body += line(f"M{x + 4:g} {y + 4:g} L{x + w / 2:g} {y + 15:g} L{x + w - 4:g} {y + 4:g}", ink, 1.4)
    body += bold(x + w / 2, y + 30, top, 13, ink) + txt(x + w / 2, y + 47, bottom, 13, ink, code=True, weight=600)
    return body


def cap(s, d, y=282, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def miner(x, y):
    """A miner: a head, a helmet and a label."""
    return (f'<circle cx="{x:g}" cy="{y:g}" r="12" fill="{LW}"/>'
            f'<path d="M{x - 14:g} {y - 3:g} Q{x:g} {y - 26:g} {x + 14:g} {y - 3:g} Z" fill="{LIME}"/>'
            + txt(x, y + 30, "miner", 12, MUT, weight=600))


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = "\n".join([
    bold(92, 36, "Bitcoin: notes", 15, LIME),
    g("pop", 0.2, note(30, 62, c(FIVE), "Alice")),
    g("pop", 0.4, note(82, 112, c(TWO), "Alice")),
    g("pop", 0.6, note(40, 164, c(ONE), "Alice")),
    line("M180 50 V232", MID, 2, True),
    f'<circle cx="180" cy="138" r="18" fill="{G}" stroke="{MID}" stroke-width="2"/>' + bold(180, 143, "or", 14, LW),
    bold(272, 36, "Ethereum: balance", 15, LIME),
    g("fade", 0.9, box(208, 80, 128, 112, "account", LIME) + bold(272, 126, "Alice", 14, LW)
      + txt(272, 160, c(A_BEFORE), 30, LIME, code=True, weight=600) + txt(272, 182, f"nonce {N_BEFORE}", 12, MUT, code=True)),
    cap("Same money, two ledgers.", 1.4, y=268),
])

# ---------- 2 where is the balance ----------
t_shows, t_search, t_noline, t_where = T(2, "shows eight", 0.5), T(2, "Search", 2.0), T(2, "no line", 4.0), T(2, "where", 7.0)
blocks = []
for i, pays in enumerate([*((f"to {addr}: {c(v)}",) for addr, v in L.NOTES.values()), ("other", "payments")]):
    x = 14 + i * 85
    b = rect(x, 120, 77, 74, P, 8, MID) + txt(x + 38.5, 138, "block", 12, MUT, weight=600)
    for j, s in enumerate(pays):
        b += txt(x + 38.5, 162 + 17 * j, s, 12, LW, code=(len(pays) == 1))
    if i:
        b += line(f"M{x - 8} 157 H{x}", MID, 2)
    blocks.append(g("fade", 0.3 + 0.12 * i, b))
glass = (f'<circle cx="307" cy="156" r="30" fill="none" stroke="{LIME}" stroke-width="4"/>' + line("M328 178 L342 194", LIME, 6))
step = max(0.55, (t_noline - t_search) / 4)
scan = g("move", t_search + 0.2, g("move", t_search + 0.2 + step, g("move", t_search + 0.2 + 2 * step, glass, ";--dx:-85px"),
                                 ";--dx:-85px"), ";--dx:-85px")
figs["WhereBalance"] = "\n".join([
    g("pop", max(t_shows - 0.2, 0.2), box(96, 14, 168, 66, "Alice's wallet", LIME)
      + txt(180, 64, c(TOTAL) + " BTC", 26, LIME, code=True, weight=600)),
    *blocks,
    g("fade", t_search, scan),
    g("pop", t_noline, pill(70, 212, 220, 34, "no line says: Alice has " + c(TOTAL), CORAL, CORAL, INK, 13)),
    g("pop", t_where, f'<circle cx="300" cy="46" r="20" fill="{LIME}"/>' + bold(300, 54, "?", 24, G)),
    cap("So where is it written?", t_where),
])

# ---------- 4 notes pool ----------
t_cr, t_utxo, t_holds = T(4, "creates", 0.6), T(4, "UTXO", 5.0), T(4, "Alice holds", 7.0)
t5, t2, t1, t8 = T(4, "five", 7.5), T(4, "two", 8.0), T(4, "and one", 8.4), T(4, "eight", 9.2)
spots = [(40, 108, FIVE, L.NOTES["five"][0], t5), (144, 108, TWO, L.NOTES["two"][0], t2), (248, 108, ONE, L.NOTES["one"][0], t1)]
pool = [g("pop", 0.2, box(116, 12, 128, 34, "", LIME) + bold(180, 34, "payments", 13, LW)),
        box(14, 70, 332, 140, ""), txt(180, 90, "unspent outputs", 13, MUT, weight=600)]
for i, (x, y, amt, addr, t_) in enumerate(spots):
    pool.append(move(t_cr + 0.25 * i, t_cr + 0.25 * i + 0.1, 144 - x, -82, note(x, y, c(amt), "Alice " + addr)))
    pool.append(g("pop", t_, rect(x - 4, y - 4, 80, 54, "none", 9, LIME, 3)))
for i, x in enumerate((58, 230)):
    pool.append(g("fade", t_cr + 0.9, rect(x, 168, 72, 32, MID, 6) + txt(x + 36, 188, "others'", 12, MUT)))
pool += [
    g("pop", t_utxo, pill(128, 214, 104, 26, "= UTXOs", P, LIME, LIME, 13)),
    g("pop", t8, txt(180, 272, f"{c(FIVE)} + {c(TWO)} + {c(ONE)} = {c(TOTAL)}", 24, LIME, code=True, weight=600)),
    g("fade", t8 + 0.3, txt(180, 292, "the wallet adds them up", 12, MUT)),
]
figs["NotesPool"] = "\n".join(pool)

# ---------- 5 spent whole ----------
t_want, t_in, t_gone = T(5, "wants", 0.4), T(5, "goes in", 2.6), T(5, "gone", 3.6)
t_out, t_bob, t_back, t_chg = T(5, "Out come", 4.6), T(5, "three for", 5.6), T(5, "one point", 6.6), T(5, "change", 8.6)
figs["SpentWhole"] = "\n".join([
    txt(94, 42, "Alice's note", 13, MUT, weight=600),
    g("fade", t_in + 0.3, ghost(144, 14)),
    g("fade", t_in + 0.3, arrow(180, 64, 180, 92, t_in + 0.3, MUT)),
    box(60, 96, 240, 84, "transaction", LIME),
    move(t_want, t_in, 0, -106, note(144, 120, c(FIVE), "Alice")),
    g("pop", t_gone, cross(180, 143, 22, CORAL, 6)),
    g("pop", t_gone + 0.2, txt(258, 148, "spent", 14, CORAL, weight=600)),
    g("fade", t_out, arrow(140, 182, 94, 214, t_out, LIME)),
    g("fade", t_out, arrow(220, 182, 266, 214, t_out, LIME)),
    move(t_bob, t_bob, 86, -90, note(58, 220, c(BOB3[1]), "Bob " + BOB3[0], LIME)),
    move(t_back, t_back, -86, -90, note(230, 220, c(CH19[1]), "Alice " + CH19[0], LIME)),
    g("pop", t_chg, pill(228, 270, 76, 24, "change", P, LIME, LIME, 13)),
])

# ---------- 6 leftover fee ----------
t_five, t_only, t_miss = T(6, "Five", 0.3), T(6, "only", 1.6), T(6, "missing", 3.6)
t_miner, t_field, t_minus = T(6, "miner", 5.2), T(6, "No field", 7.4), T(6, "inputs", 9.6)
U = 60  # pixels per coin
w3, w19, wf = BOB3[1] / 10 * U, CH19[1] / 10 * U, FEE1 / 10 * U
x0 = 30
figs["LeftoverFee"] = "\n".join([
    txt(x0, 28, "in", 13, MUT, "start", weight=600),
    g("grow", t_five, rect(x0, 36, FIVE / 10 * U, 34, LW, 4) + txt(180, 59, c(FIVE), 17, G, code=True, weight=600)),
    txt(x0, 98, "out", 13, MUT, "start", weight=600),
    g("grow", t_only, rect(x0, 106, w3 - 1, 34, LIME, 4) + txt(x0 + w3 / 2, 129, c(BOB3[1]) + " to Bob", 14, G, weight=600)
      + rect(x0 + w3 + 1, 106, w19 - 1, 34, LIME, 4) + txt(x0 + w3 + w19 / 2, 129, c(CH19[1]) + " change", 14, G, weight=600)),
    g("pop", t_miss, rect(x0 + w3 + w19 + 0.5, 104, wf, 38, CORAL, 2)),
    g("fade", t_miss, line(f"M{x0 + w3 + w19 + wf / 2} 148 V166", CORAL, 2) + bold(x0 + w3 + w19 - 44, 172, "fee " + c(FEE1), 15, CORAL)),
    g("fade", t_miner, miner(316, 214)),
    move(t_miner, t_miner + 0.3, x0 + w3 + w19 - 284, -68, f'<circle cx="284" cy="214" r="9" fill="{CORAL}"/>'),
    g("up", t_field, box(20, 190, 222, 58) + txt(131, 213, "transaction: inputs, outputs", 13, LW)
      + txt(131, 235, "no field for the fee", 13, CORAL, weight=600)),
    g("pop", t_minus, txt(180, 278, f"{c(FIVE)} − {c(BOB3[1])} − {c(CH19[1])} = {c(FEE1)}", 20, LIME, code=True, weight=600)),
])

# ---------- 7 gather notes ----------
t_pays, t_nos, t_pick = T(7, "pays", 0.4), T(7, "No single", 3.2), T(7, "picks", 5.4)
t_gin, t_carol, t_back = T(7, "Two and", 6.6), T(7, "Three go", 8.8), T(7, "eight tenths", 10.0)
tx_ = {"two": 24, "change19": 134, "one": 244}
amt_ = {"two": TWO, "change19": CH19[1], "one": ONE}
gather = [txt(180, 18, "Alice's unspent notes", 13, MUT, weight=600)]
for k in L.PAY_CAROL["spend"]:
    gather.append(g("fade", t_gin + 0.3, ghost(tx_[k], 30, label="used")))
gather.append(box(60, 112, 240, 82, "transaction", LIME))
for k in L.PAY_CAROL["spend"]:
    dest = 92 if k == "two" else 196
    gather.append(move(0.2, t_gin, tx_[k] - dest, 30 - 136, note(dest, 136, c(amt_[k]), "Alice", LW)))
    gather.append(during(t_pick, t_gin, rect(tx_[k] - 4, 26, 80, 54, "none", 9, LIME, 3)))
gather.append(note(244, 30, c(ONE), "Alice"))
for x in (60, 170, 280):
    gather.append(during(t_nos, t_pick, bold(x, 92, "too small", 13, CORAL)))
gather += [
    g("fade", t_pays, bold(180, 108, f"Carol needs {c(CAROL3[1])}, plus {c(FEE2)} fee", 13, LIME)),
    g("pop", t_gin + 0.5, txt(180, 166, "+", 18, LIME, code=True, weight=600)),
    g("fade", t_gin + 0.6, txt(322, 156, c(IN_CAROL), 16, LIME, code=True, weight=600) + txt(322, 172, "in", 12, MUT)),
    move(t_carol, t_carol, 80, -90, note(58, 222, c(CAROL3[1]), "Carol " + CAROL3[0], LIME)),
    move(t_back, t_back, -80, -90, note(230, 222, c(CH08[1]), "Alice " + CH08[0], LIME)),
    g("fade", t_back + 0.4, txt(180, 250, "fee " + c(FEE2), 13, CORAL, weight=600)),
    cap("Whole notes in, new notes out.", t_back + 0.8, y=290, fs=14),
]
figs["GatherNotes"] = "\n".join(gather)

# ---------- 8 node checks ----------
t_un, t_sig, t_within = T(8, "Is each", 1.6), T(8, "signature", 3.4), T(8, "outputs stay", 5.0)
t_cross, t_add, t_block = T(8, "crosses", 6.8), T(8, "adds", 8.0), T(8, "blocks", 9.4)
checks = [pill(30, 10, 300, 32, f"spend {c(TWO)} + {c(CH19[1])}  →  make {c(CAROL3[1])} + {c(CH08[1])}", P, LIME, LW, 13),
          box(14, 52, 150, 210, "unspent set")]
rows = [(L.NOTES["two"][0], TWO, True), (L.NOTES["one"][0], ONE, False), (BOB3[0], BOB3[1], False), (CH19[0], CH19[1], True)]
for i, (addr, amt, used) in enumerate(rows):
    y = 80 + i * 29
    row_ = rect(24, y, 130, 24, MID, 5) + txt(48, y + 17, addr, 13, LW, code=True) + txt(132, y + 17, c(amt), 13, LW, code=True, weight=600)
    if used:
        checks.append(g("gone", t_cross + 0.2, row_))
        checks.append(g("fade", t_un, rect(24, y, 130, 24, "none", 5, LIME, 2)))
        checks.append(drawn(f"M28 {y + 12} H150", t_cross, CORAL, 3))
    else:
        checks.append(row_)
for i, (addr, amt) in enumerate([CAROL3, CH08]):
    y = 80 + (4 + i) * 29
    checks.append(g("up", t_add + 0.25 * i, rect(24, y, 130, 24, LIME, 5) + txt(48, y + 17, addr, 13, G, code=True)
                    + txt(132, y + 17, c(amt), 13, G, code=True, weight=600)))
for i, (t_, q, sub) in enumerate([(t_un, "still unspent?", "both are listed"), (t_sig, "signature fits?", "Alice signed"),
                                  (t_within, "out within in?", f"{c(OUT_CAROL)} ≤ {c(IN_CAROL)}")]):
    y = 82 + i * 56
    checks.append(g("fade", t_, rect(176, y - 18, 170, 46, P, 9, MID) + bold(208, y, q, 13, LW, "start") + txt(208, y + 18, sub, 12, MUT, "start")))
    checks.append(g("pop", t_ + 0.6, tick(192, y + 5, 8)))
checks.append(cap("A spent note is never spent again.", t_block, y=288, fs=14))
figs["NodeChecks"] = "\n".join(checks)

# ---------- 9 forgot change ----------
t_spends, t_pays, t_no = T(9, "spends", 1.4), T(9, "pays", 2.4), T(9, "no change", 3.6)
t_rest, t_all, t_why = T(9, "Nothing", 5.0), T(9, "All two", 6.6), T(9, "That is why", 8.6)
figs["ForgotChange"] = "\n".join([
    g("fade", 0.3, ghost(144, 14, label="")),
    box(60, 78, 240, 82, "", CORAL), txt(180, 96, "hand built", 12, MUT, weight=600),
    move(0.3, t_spends, 0, -88, note(144, 102, c(FIVE), "Alice")),
    move(t_pays, t_pays, 82, -84, note(54, 208, c(BOB3[1]), "Bob " + BOB3[0], LIME)),
    g("fade", t_pays, arrow(138, 164, 96, 200, t_pays, LIME)),
    g("fade", t_no, rect(150, 208, 72, 46, "none", 6, CORAL, 2, True) + txt(186, 228, "no", 12, CORAL, weight=600)
      + txt(186, 244, "change", 12, CORAL, weight=600)),
    g("fade", t_rest, arrow(226, 164, 292, 204, t_rest, CORAL)),
    g("fade", t_rest, miner(316, 232)),
    move(t_all, t_all + 0.2, -100, -52, f'<circle cx="316" cy="186" r="19" fill="{CORAL}"/>' + txt(316, 193, c(FEE_FORGOT), 19, INK, code=True, weight=600)),
    g("pop", t_all + 0.8, bold(258, 230, "all fee!", 14, CORAL)),
    cap("Always send the change back.", t_why, y=288, fs=14),
])

# ---------- 10 one balance ----------
t_bal, t_non, t_pay = T(10, "balance", 1.4), T(10, "nonce", 3.4), T(10, "pays Bob", 4.8)
t_drop, t_fee, t_bob, t_none = T(10, "drops", 6.4), T(10, "fee", 7.6), T(10, "becomes", 9.0), T(10, "Nothing", 10.2)


def acct_row(y, who):
    return rect(20, y, 320, 50, P, 10, MID) + bold(44, y + 31, who, 15, LW, "start")


def bal_(y, v, color=LW):
    return txt(196, y + 33, c(v) + " ETH", 20, color, code=True, weight=600)


def nonce_(y, v, color=LW):
    return txt(296, y + 33, str(v), 20, color, code=True, weight=600)


figs["OneBalance"] = "\n".join([
    txt(44, 34, "account", 13, MUT, "start", weight=600), txt(196, 34, "balance", 13, MUT, weight=600), txt(296, 34, "nonce", 13, MUT, weight=600),
    g("up", 0.2, acct_row(46, "Alice")), g("up", 0.35, acct_row(140, "Bob")),
    during(t_bal, t_pay, rect(144, 40, 104, 158, "none", 9, LIME, 3)),
    during(t_non, t_pay, rect(266, 40, 60, 158, "none", 9, LIME, 3)),
    swap(t_drop, bal_(46, A_BEFORE), bal_(46, A_AFTER, LIME)),
    swap(t_drop + 0.4, nonce_(46, N_BEFORE), nonce_(46, N_AFTER, LIME)),
    swap(t_bob, bal_(140, B_BEFORE), bal_(140, B_AFTER, LIME)),
    nonce_(140, L.ACCOUNTS["Bob"][1]),
    g("fade", t_pay, arrow(86, 98, 86, 138, t_pay, LIME, 3)),
    move(t_pay, t_pay + 0.5, 0, -36, pill(98, 106, 74, 26, SENT + " ETH", LIME, LIME, G, 14, True)),
    g("fade", t_fee, pill(196, 106, 100, 26, "fee " + c(FEE1), P, CORAL, CORAL, 13)),
    g("fade", t_fee + 0.3, txt(196, 218, "fee: part burned, part a tip", 12, MUT)),
    cap("Two numbers change, in place.", t_none, y=264),
])

# ---------- 11 replay refused ----------
t_carries, t_match = T(11, "carries", 0.4), T(11, "match", 2.4)
t_zero, t_once = T(11, "zero", 4.0), T(11, "runs once", 4.8)
t_again, t_ref, t_twice, t_btc = T(11, "again", 6.6), T(11, "refused", 7.6), T(11, "paid twice", 9.2), T(11, "Bitcoin", 10.4)


def env(x, y):
    return envelope(x, y, 108, 56, "to Bob, " + c(L.SEND_BOB["value"]), "nonce " + str(L.SEND_BOB["nonce"]))


def acct(n, color):
    return txt(280, 74, "nonce " + str(n), 18, color, code=True, weight=600)


figs["ReplayRefused"] = "\n".join([
    box(214, 24, 132, 114, "Alice's account", LIME),
    swap(t_once + 0.2, acct(N_BEFORE, LW), acct(N_AFTER, LIME)),
    txt(280, 110, "Bob has", 12, MUT, weight=600),
    swap(t_once + 0.2, txt(280, 130, c(B_BEFORE) + " ETH", 16, LW, code=True, weight=600),
         txt(280, 130, c(B_AFTER) + " ETH", 16, LIME, code=True, weight=600)),
    during(t_match, t_once, rect(232, 56, 96, 26, "none", 7, LIME, 2)),
    move(t_carries, t_zero, -86, 0, env(100, 28)),
    g("pop", t_once, tick(206, 34, 10)),
    move(t_again, t_again + 0.4, -86, 0, envelope(100, 104, 108, 56, "same message", f"nonce {NONCE}")),
    g("pop", t_ref, cross(208, 106, 9)),
    g("fade", t_ref, bold(106, 182, f"{L.SEND_BOB['nonce']} is not {N_AFTER}: refused", 15, CORAL)),
    g("fade", t_twice, txt(270, 182, f"else Bob: {c(B_TWICE)}", 14, CORAL, weight=600) + line("M226 177 H314", CORAL, 2)),
    g("up", t_btc, box(14, 204, 332, 84) + bold(214, 236, "Bitcoin: no counter", 15, LIME) + txt(214, 260, "that note is already spent", 13, MUT)),
    g("fade", t_btc + 0.3, ghost(34, 222, label="") + cross(70, 245, 14, CORAL, 3)),
])

# ---------- 12 waiting line ----------
t_exp, t_three, t_cant = T(12, "expects", 0.5), T(12, "sees", 2.4), T(12, "cannot", 4.4)
t_two, t_runs, t_now, t_too, t_miss = (T(12, "Number two", 5.8), T(12, "and runs", 6.8), T(12, "Now", 7.8),
                                       T(12, "runs too", 9.0), T(12, "One missing", 10.2))


def next_(n, color=LIME):
    return txt(180, 66, str(n), 30, color, code=True, weight=600)


def tx_env(x, y, n):
    return envelope(x, y, 92, 56, "payment", "nonce " + str(n))


figs["WaitingLine"] = "\n".join([
    box(104, 10, 152, 70, "account expects", LIME),
    g("out", t_runs, g("fade", t_exp, next_(FIRST))),
    during(t_runs + 0.3, t_too, next_(SECOND)),
    g("fade", t_too + 0.3, next_(NEXT)),
    box(20, 112, 150, 140, "waiting"),
    box(190, 112, 150, 140, "ran"),
    # number three: arrives first, waits at the bottom, then moves across
    g("out", t_too, move(t_three, t_three + 0.2, 0, -24, tx_env(49, 190, SECOND))),
    move(t_too, t_too + 0.1, -170, 0, tx_env(219, 190, SECOND)),
    during(t_cant, t_runs, bold(95, 102, f"{SECOND} is not {FIRST}", 15, CORAL)),
    # number two: arrives above it, then runs
    g("out", t_runs, move(t_two, t_two + 0.1, 0, -16, tx_env(49, 132, FIRST))),
    move(t_runs, t_runs + 0.1, -170, 0, tx_env(219, 132, FIRST)),
    g("pop", t_runs + 0.6, tick(322, 136, 8)),
    g("pop", t_too + 0.6, tick(322, 194, 8)),
    cap("A gap holds back the whole line.", t_miss, y=280),
])

# ---------- 13 two chains ----------
t_same, t_for, t_other, t_fix, t_sol = (T(13, "same address", 1.0), T(13, "signed for", 3.8), T(13, "also run", 5.0),
                                        T(13, "chain ID", 7.0), T(13, "Solidity", 9.0))


def chain_box(x, name):
    return box(x, 108, 156, 104, name, MID) + txt(x + 78, 146, "Alice, nonce " + str(N_BEFORE), 13, LW, code=True)


figs["TwoChains"] = "\n".join([
    g("up", t_same, chain_box(14, f"chain {L.CHAIN_HOME}")), g("up", t_same + 0.2, chain_box(190, f"chain {L.CHAIN_OTHER}")),
    g("fade", t_for, envelope(126, 14, 108, 56, "to Bob, " + SENT, f"nonce {NONCE}")),
    g("fade", t_for + 0.2, arrow(132, 74, 96, 104, t_for + 0.2, LIME)),
    g("pop", t_for + 0.7, tick(92, 184, 11)),
    g("fade", t_other, arrow(228, 74, 264, 104, t_other, CORAL)),
    during(t_other + 0.5, t_fix + 0.8, tick(268, 182, 11, CORAL) + txt(268, 206, "runs again!", 12, CORAL, weight=600)),
    g("pop", t_fix, pill(128, 74, 104, 26, f"chain ID: {L.CHAIN_HOME}", LIME, LIME, G, 13, True)),
    g("pop", t_fix + 1.1, cross(268, 180, 12) + txt(268, 206, "wrong chain", 12, CORAL, weight=600)),
    cap("Signed for one chain only.", t_fix + 1.4, y=248),
    g("fade", t_sol, txt(180, 276, "More: the Solidity short on signatures", 12, MUT)),
])

# ---------- 14 side by side ----------
t_names, t_side, t_acct, t_say, t_plan = (T(14, "names", 0.8), T(14, "side by side", 5.8),
                                                  T(14, "An account", 7.2), T(14, "not say", 8.2), T(14, "plans", 10.6))


def lane(y, label, n):
    return rect(20, y, 320, 34, P, 8, MID) + bold(34, y + 22, label, 13, LW, "start") + pill(130, y + 4, 130, 26, "spends " + n, MID, MID, LW, 13)


def atx(y, label):
    return rect(20, y, 320, 34, P, 8, MID) + bold(34, y + 22, label, 13, LW, "start")


figs["SideBySide"] = "\n".join([
    txt(20, 20, "notes", 13, LIME, "start", weight=600),
    g("up", 0.3, lane(28, "tx A", "note " + L.NOTES["two"][0])), g("up", 0.45, lane(68, "tx B", "note " + L.NOTES["one"][0])),
    g("fade", t_names, rect(130, 32, 130, 26, "none", 8, LIME, 2) + rect(130, 72, 130, 26, "none", 8, LIME, 2)),
    g("pop", t_side, tick(322, 45, 9) + tick(322, 85, 9)),
    g("fade", t_side + 0.2, txt(340, 20, "checked together", 12, LIME, "end", weight=600)),
    g("fade", t_acct, txt(20, 140, "accounts", 13, LIME, "start", weight=600)),
    g("up", t_acct, atx(150, "tx C")), g("up", t_acct + 0.2, atx(190, "tx D")),
    during(t_say, t_plan, pill(130, 154, 196, 26, "touches: ?", P, CORAL, CORAL, 13)
           + pill(130, 194, 196, 26, "touches: ?", P, CORAL, CORAL, 13)),
    g("fade", t_plan + 0.3, pill(130, 154, 196, 26, "list: Alice, Bob", P, LIME, LIME, 13)
      + pill(130, 194, 196, 26, "list: Carol, Mallory", P, LIME, LIME, 13)),
    g("fade", t_plan, txt(180, 254, "Ethereum's plan: list what each touches", 13, MUT)),
    cap("Know what it touches, and split the work.", t_plan + 0.5, y=284, fs=14),
])

# ---------- 15 contract memory ----------
t_either, t_spent, t_rules, t_mem = T(15, "either", 0.4), T(15, "or spent", 1.8), T(15, "rules", 3.0), T(15, "memory", 4.2)
t_contract, t_upd, t_call, t_vote, t_suits = (T(15, "A contract", 5.0), T(15, "updates", 6.6), T(15, "call after", 7.2),
                                              T(15, "vote", 8.4), T(15, "That suits", 9.8))


def votes(n):
    return txt(264, 140, str(n), 40, LIME, code=True, weight=600)


calls = [t_upd, t_call + 0.3, t_vote + 0.2]
assert len(calls) == L.VOTE_CALLS
mem = [bold(92, 30, "a note", 14, LIME), bold(264, 30, "a contract account", 14, LIME), line("M178 20 V240", MID, 2, True),
       g("out", t_spent, note(56, 58, c(ONE), "Alice")),
       g("fade", t_spent + 0.3, ghost(56, 58, label="") + cross(92, 81, 14)),
       swap(t_spent, pill(42, 120, 100, 28, "unspent", P, LIME, LIME, 14), pill(42, 120, 100, 28, "spent", CORAL, CORAL, INK, 14)),
       g("fade", t_either, txt(92, 172, "only two states", 13, MUT)),
       g("pop", t_rules, pill(34, 186, 116, 28, "spending rules", P, MID, LW, 13)),
       g("fade", t_mem, bold(92, 238, "no running memory", 13, CORAL)),
       g("fade", t_contract, box(196, 72, 136, 110, "storage: votes", LIME)),
       g("out", calls[0], g("fade", t_contract, votes(VOTES[0]))),
       during(calls[0] + 0.3, calls[1], votes(VOTES[1])),
       during(calls[1] + 0.3, calls[2], votes(VOTES[2])),
       g("fade", calls[2] + 0.3, votes(VOTES[3]))]
for i, t_ in enumerate(calls):
    x = 204 + i * 42
    mem.append(g("fade", t_ - 0.3, arrow(x + 18, 214, x + 18, 188, t_ - 0.3, LW) + txt(x + 18, 232, "call", 12, MUT)))
mem.append(cap("Apps that remember fit accounts.", t_suits, y=276))
figs["ContractMemory"] = "\n".join(mem)

# ---------- 16 linked notes ----------
t_change, t_new, t_hard, t_but, t_one, t_acc, t_hist = (T(16, "change", 1.0), T(16, "new address", 1.8), T(16, "harder", 3.4),
                                                        T(16, "But spend", 4.6), T(16, "one owner", 6.8), T(16, "An account", 8.4), T(16, "history", 10.0))
a2, a4 = (after_bob[k][0] for k in L.PAY_CAROL["spend"])
link = [txt(180, 20, "change goes to new addresses", 13, MUT, weight=600)]
for i, (addr, amt) in enumerate([(L.NOTES["five"][0], FIVE), (CH19[0], CH19[1]), (CH08[0], CH08[1])]):
    x = 40 + i * 104
    link.append(g("pop", t_change + 0.5 * i, pill(x, 32, 72, 30, f"{addr}: {c(amt)}", P, LIME, LW, 13, True)))
    if i:
        link.append(g("fade", t_change + 0.5 * i, arrow(x - 30, 47, x - 4, 47, t_change + 0.5 * i, MUT, 2)))
link += [
    g("fade", t_hard, txt(180, 80, "harder to follow", 12, LIME, weight=600)),
    g("up", t_but, note(44, 98, c(TWO), "address " + a2, LW, 88, 46) + note(228, 98, c(CH19[1]), "address " + a4, LW, 88, 46)),
    g("fade", t_but + 0.5, arrow(92, 148, 144, 170, t_but + 0.5, LW) + arrow(268, 148, 216, 170, t_but + 0.5, LW)),
    g("pop", t_but + 0.9, pill(110, 172, 140, 28, "one transaction", P, LIME, LW, 13)),
    g("fade", t_one, rect(34, 90, 292, 60, "none", 14, CORAL, 3, True) + bold(180, 126, "one owner", 14, CORAL)),
    g("up", t_acc, box(14, 212, 332, 60) + bold(70, 248, "account", 14, LW)),
]
for i, s in enumerate(["pay", "receive", "vote"]):
    link.append(g("pop", t_hist + 0.25 * i, pill(124 + i * 72, 229, 66, 26, s, MID, LIME, LW, 13)))
link.append(cap("Privacy takes care in both.", t_hist + 1.0, y=293, fs=13))
figs["LinkedNotes"] = "\n".join(link)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(f"wrote {len(figs)} figures ({'synced' if CARDS else 'placeholder times'})")
