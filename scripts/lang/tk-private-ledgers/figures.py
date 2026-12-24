"""Generate the tk-private-ledgers short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/tk-private-ledgers/figures.py src/components/shorts/figures/tk-private-ledgers
Who sees, stores, confirms and learns what comes from the toy in sims/ (imported, not retyped).
Animation timings come from the narration's word timings in public/shorts/tk-private-ledgers/audio/manifest.json;
without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "tk-private-ledgers"
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "sims"))

from _ledger import apply, records_seen, required, shown, stored  # noqa: E402
from _trade import A, B, BONDS, C, CUST, POSITION, PRICE, holding, offer, parties, split, trade  # noqa: E402

G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769",
                                               "#ff6f59", "#2a0a05", "#c4d8cc", "#fff")

# ---------- facts from the toy ----------
TX = trade(holding("held-B", B, BONDS))
BEFORE = {"held-B": holding("held-B", B, BONDS), "offer": offer("offer")}
AFTER = apply(BEFORE, TX, "committed")
assert shown(TX, parties(C)) == [] and shown(TX, parties(CUST)) == ["move bonds", "new bond record"]
assert shown(TX, parties(A)) == shown(TX, parties(B))
assert stored(BEFORE, parties(CUST)) == ["held-B"] and stored(BEFORE, parties(B)) == ["held-B", "offer"]
assert stored(BEFORE, parties(A)) == ["offer"] and stored(BEFORE, parties(C)) == []
assert stored(AFTER, parties(A)) == ["held-A", "pay"] and stored(AFTER, parties(B)) == ["pay"]
assert stored(AFTER, parties(CUST)) == ["held-A"]
assert required(TX) == parties(A, B, CUST)
YES = len(required(TX))
BIG = holding("pos-B", B, POSITION)


def counts(tx):
    return sorted(dict(c.facts)["bonds"] for c in records_seen(tx, parties(A)) if "owner" in dict(c.facts))


assert counts(trade(BIG)) == [BONDS, POSITION - BONDS, POSITION]
CUT = split(BIG)
assert shown(CUT, parties(A)) == [] and counts(trade(CUT.children[0].contract)) == [BONDS, BONDS]
M = f"${PRICE // 1_000_000}m"
REST = POSITION - BONDS

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"')
              for l in open(YML).read().split("\n") if re.match(r"  (- |  )title:", l)]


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


# ---------- helpers ----------
def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("{", "&#123;").replace("}", "&#125;"))


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def until(t_out, inner):
    return g("out", t_out, inner)


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def fly(d, dx, dy, inner):
    """Appear at d, offset by (dx, dy), then slide home."""
    return fade(d, move(d + 0.25, dx, dy, inner))


def shake(d, inner):
    return fade(d, g("shake", d, inner))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=13, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, 600)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, dash=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round"{s}/>')


def drawn(path, d, color=LW, w=2.5):
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def tick(cx, cy, color=LIME, s=1.0):
    return line(f"M{cx - 7 * s:g} {cy:g} l{5 * s:g} {5 * s:g} l{10 * s:g} {-11 * s:g}", color, 3.5)


def cross(cx, cy, color=CORAL, r=7):
    return line(f"M{cx - r:g} {cy - r:g} l{2 * r:g} {2 * r:g} M{cx + r:g} {cy - r:g} l{-2 * r:g} {2 * r:g}", color, 3.5)


def padlock(cx, cy, color=LIME):
    return (line(f"M{cx - 6:g} {cy - 4:g} v-5 a6 6 0 0 1 12 0 v5", color, 3)
            + rect(cx - 10, cy - 4, 20, 16, color, 3))


def eye(cx, cy, color=LW):
    return (line(f"M{cx - 13:g} {cy:g} q13 -12 26 0 q-13 12 -26 0 z", color, 2.5)
            + f'<circle cx="{cx:g}" cy="{cy:g}" r="3.5" fill="{color}"/>')


def cap(s, d, y=288, color=LIME, fs=15):
    return fade(d, txt(180, y, s, fs, color, weight=600))


# The four nodes keep the same column on every card.
X = {A: 46, B: 134, CUST: 226, C: 314}
NAME = {A: "Bank A", B: "Bank B", CUST: "custodian", C: "Bank C"}


def node(p, y, h, stroke=MID, name=None):
    return rect(X[p] - 41, y, 82, h, P, 10, stroke) + bold(X[p], y + 19, name or NAME[p], 13)


def chip(cx, cy, label, fill=WHITE, ink=G, w=72, h=26, fs=12.5):
    return rect(cx - w / 2, cy - h / 2, w, h, fill, 5) + bold(cx, cy + 4.5, label, fs, ink)


def bonds_chip(cx, cy, n=BONDS, w=72):
    return chip(cx, cy, f"{n} bonds", WHITE, G, w)


def money_chip(cx, cy, label=M, w=72):
    return chip(cx, cy, label, LIME, G, w)


def offer_chip(cx, cy):
    return chip(cx, cy, "offer", LW, G)


def envelope(cx, cy, fill=LW, w=44, h=30):
    x, y = cx - w / 2, cy - h / 2
    return rect(x, y, w, h, fill, 3) + line(f"M{x + 2:g} {y + 3:g} L{cx:g} {cy + 3:g} L{x + w - 2:g} {y + 3:g}", G, 2)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = "\n".join(
    [g("up", 0.1, rect(96, 16, 168, 56, WHITE, 8) + bold(180, 40, f"{BONDS} bonds", 16, G)
       + bold(180, 62, f"price {M}", 14, G))]
    + [drawn(f"M180 76 L{X[p]} 138", 0.5, LIME if p != CUST else LW, 3) for p in (A, B, CUST)]
    + [fade(0.9, line("M236 76 L306 136", CORAL, 3, True) + cross(272, 107, CORAL, 9))]
    + [g("up", 0.3, node(A, 142, 84, LIME) + node(B, 142, 84, LIME) + node(CUST, 142, 84, LW) + node(C, 142, 84))]
    + [pop(1.1, bold(X[A], 188, "sees all", 13, LIME) + bold(X[B], 188, "sees all", 13, LIME)
           + bold(X[CUST], 188, "bonds only", 12.5, LW) + padlock(X[C], 184, MUT) + bold(X[C], 214, "nothing", 13, MUT))]
    + [cap("Each sees only its part.", 1.6, y=266, fs=17)]
)

# ---------- 2 the hook ----------
t_three = T(2, "Part three", 0.6)
t_buy = T(2, "buys ten bonds", 2.6)
t_cust = T(2, "custodian keeps", 5.0)
t_rival = T(2, "Bank C", 7.0)
t_same = T(2, "same ledger", 8.4)
t_none = T(2, "learn nothing", 10.0)
figs["RivalReads"] = "\n".join([
    g("out", t_buy - 0.3, fade(t_three, txt(180, 30, "part three: all members read all", 14, CORAL, weight=600))),
    fade(t_buy, rect(92, 12, 176, 46, WHITE, 8) + bold(180, 32, f"{BONDS} bonds for {M}", 14, G)
         + txt(180, 49, "Bank A buys from Bank B", 12, G)),
    node(A, 118, 110) + node(B, 118, 110),
    fade(t_cust, node(CUST, 118, 110)),
    fade(t_cust + 0.3, bonds_chip(X[CUST], 162) + txt(X[CUST], 192, "keeps the", 12) + txt(X[CUST], 208, "records", 12)),
    fade(t_rival, node(C, 118, 110) + txt(X[C], 254, "a rival", 13, CORAL, weight=600)),
    fly(t_same, 180 - X[A], -130, money_chip(X[A], 162)),
    fly(t_same, 180 - X[B], -130, money_chip(X[B], 162)),
    fly(t_same, 180 - X[C], -130, chip(X[C], 162, M, CORAL, INK)),
    fade(t_same + 1.0, eye(X[C], 196, CORAL)),
    cap("Bank C should learn nothing.", t_none, y=284),
])

# ---------- 4 need to know ----------
t_folder = 0.2  # on screen while the title is read
t_copy = T(4, "copies the whole", 2.2)
t_each = T(4, "Each person", 3.6)
t_cust = T(4, "custodian gets", 6.0)
t_price = T(4, "price page", 8.0)
t_need = T(4, "need to know", 10.0)


def page(cx, cy, label, fill):
    return rect(cx - 32, cy - 19, 64, 38, fill, 4) + bold(cx, cy + 5, label, 13, G)


who_y = 164
figs["NeedPages"] = "\n".join(
    [fade(t_folder, rect(104, 10, 152, 72, MID, 10) + txt(180, 28, "the deal folder", 13, LW, weight=600)
          + page(144, 56, "bonds", WHITE) + page(216, 56, "price", LIME))]
    + [fade(t_copy, cross(286, 46, CORAL, 9) + txt(312, 74, "no full", 12, CORAL, weight=600)
            + txt(312, 89, "copies", 12, CORAL, weight=600))]
    + [fade(t_each, node(p, who_y, 100, MID, NAME[p] if p != C else "others")) for p in (A, B, CUST, C)]
    # the bond page reaches the custodian first in the narration, then the price page stays with the banks
    + [fly(t_cust, 144 - X[p], 56 - 204, page(X[p], 204, "bonds", WHITE)) for p in (CUST, A, B)]
    + [fly(t_price, 216 - X[p], 56 - 244, page(X[p], 244, "price", LIME)) for p in (A, B)]
    + [fade(t_price + 0.8, txt(X[C], 214, "no pages", 13, MUT))]
    + [cap("Each gets what concerns them.", t_need, y=290)]
)

# ---------- 5 signatories and observers ----------
t_contract = T(5, "called a contract", 1.0)
t_sig = T(5, "signatories approve", 2.4)
t_obs = T(5, "observers may", 5.0)
t_stake = T(5, "stakeholders", 7.0)
t_here = T(5, "custodian signs", 8.8)
t_move = T(5, "may move it", 11.6)
figs["NamedParties"] = "\n".join([
    g("up", 0.1, rect(108, 14, 144, 72, WHITE, 8) + bold(180, 42, "bond record", 14, G)
      + bold(180, 68, f"{BONDS} bonds", 16, G)),
    fade(t_contract, txt(180, 108, "a contract", 15, LIME, weight=600)),
    fade(t_sig, pill(10, 126, 160, 40, "signatories", P, LIME, LIME, 15)
         + txt(90, 188, "approve it, bound by it", 13, LW)),
    fade(t_obs, pill(190, 126, 160, 40, "observers", P, LW, LW, 15) + txt(270, 188, "may see it", 13, LW)),
    fade(t_stake, line("M14 204 v10 H346 v-10", MUT, 2.5) + txt(180, 232, "together: stakeholders", 14, MUT, weight=600)),
    fly(t_here, 0, 24, pill(32, 244, 116, 30, "custodian", LIME, LIME, G, 13)),
    fly(t_here + 1.4, 0, 24, pill(212, 244, 116, 30, "Bank B", LW, LW, G, 13)),
    fade(t_move, txt(270, 292, "owner: may move it", 12.5, LW)),
])

# ---------- 6 each node keeps its own ----------
t_own = T(6, "own node", 1.6)
t_keeps = T(6, "node keeps", 3.0)
t_cust = T(6, "custodian and Bank B keep", 5.6)
t_off = T(6, "keep the offer", 9.0)
t_c = T(6, "Bank C keeps", 11.0)
figs["OwnNode"] = "\n".join(
    [txt(180, 20, "Canton, before the trade", 14, LW, weight=600)]
    + [fade(t_own + 0.15 * i, node(p, 36, 196)) for i, p in enumerate((A, B, CUST, C))]
    + [fade(t_keeps, txt(180, 254, "kept by the parties it names", 13, MUT))]
    + [pop(t_cust, bonds_chip(X[CUST], 92)), pop(t_cust + 0.9, bonds_chip(X[B], 92))]
    + [pop(t_off, offer_chip(X[B], 134)), pop(t_off + 0.7, offer_chip(X[A], 134))]
    + [fade(t_c, txt(X[C], 114, "empty", 14, LIME, weight=600))]
    + [cap("Records follow the names.", t_c + 0.8, y=286)]
)


# ---------- the trade as a tree (cards 7 and 8 share it) ----------
def box(x, y, w, l1, l2, fill=P, stroke=LW, ink=LW):
    return (rect(x, y, w, 46, fill, 8, stroke) + bold(x + w / 2, y + 19, l1, 13, ink)
            + txt(x + w / 2, y + 37, l2, 12, ink))


ROOT_BOX = box(84, 40, 192, "Bank A accepts", f"{BONDS} bonds for {M}")
MOVE_BOX = box(18, 118, 156, "move the bonds", "from Bank B")
NEW_BOX = box(18, 188, 156, "new bond record", "owner: Bank A")
PAY_BOX = box(188, 118, 154, "record payment", f"Bank A pays {M}")
EDGES = ("M150 86 L96 118", "M210 86 L265 118", "M96 164 V188")

t_offered = 0.2  # on screen while the title is read
t_acc = T(7, "accepts", 4.0)
t_two = T(7, "two moves", 5.6)
t_bond = T(7, "bond record moves", 7.0)
t_pay = T(7, "payment record", 8.8)
t_five = T(7, "happen together", 11.0)
figs["TwoMoves"] = "\n".join([
    g("out", t_acc - 0.2, fade(t_offered, pill(84, 40, 192, 46, f"offer: {BONDS} for {M}", LW, LW, G, 14))),
    fade(t_acc, ROOT_BOX),
    drawn(EDGES[0], t_two), drawn(EDGES[1], t_two),
    fade(t_bond, MOVE_BOX),
    drawn(EDGES[2], t_bond + 0.6),
    fade(t_bond + 0.9, NEW_BOX),
    fade(t_pay, PAY_BOX),
    fade(t_five, rect(6, 26, 348, 222, "none", 12, LIME, 2, True) + txt(265, 214, "one transaction", 13, LIME, weight=600)),
    cap("One action, two moves inside.", t_five + 0.4, y=282),
])

t_cut = T(8, "cut that tree", 0.6)
t_ab = T(8, "Bank A and Bank B", 2.6)
t_all = T(8, "see everything", 5.0)
t_cust = T(8, "custodian is not", 7.0)
t_only = T(8, "sees only", 8.4)
t_never = T(8, "never the price", 9.8)
t_c = T(8, "Bank C sees", 12.0)
figs["SplitViews"] = "\n".join([
    ROOT_BOX, MOVE_BOX, NEW_BOX, PAY_BOX,
    "".join(line(e) for e in EDGES),
    fade(t_ab, rect(6, 30, 348, 216, "none", 12, LIME, 3)),
    fade(t_all, txt(180, 20, "Bank A and Bank B: all of it", 14, LIME, weight=600)),
    fade(t_only, rect(11, 110, 170, 130, "none", 10, LW, 3, True)),
    fade(t_only + 0.3, txt(96, 265, "custodian: this part", 13, LW, weight=600)),
    fade(t_never, txt(265, 190, "hidden from", 13, CORAL, weight=600) + txt(265, 208, "the custodian", 13, CORAL, weight=600)
         + padlock(265, 228, CORAL)),
    fade(t_c, txt(265, 265, "Bank C: nothing", 13, MUT, weight=600)),
    cap("One tree, seen three ways.", t_c + 0.6, y=290),
])

# ---------- 9 the synchronizer ----------
t_del = T(9, "deliver the views", 0.8)
t_sync = T(9, "synchronizer", 3.6)
t_seal = T(9, "sealed", 5.0)
t_seq = T(9, "A sequencer", 7.4)
t_med = T(9, "A mediator", 9.6)
t_neither = T(9, "Neither can read", 11.6)
env_y = 214
figs["PostRoom"] = "\n".join(
    [fade(t_del, pill(120, 6, 120, 30, "Bank A's node", LW, LW, G, 13))]
    + [fade(t_seal, padlock(262, 20, LIME) + txt(306, 25, "sealed", 13, LIME, weight=600))]
    + [rect(14, 56, 332, 92, P, 12, MID), fade(t_sync, bold(180, 76, "synchronizer", 15, LIME))]
    + [fade(t_seq, pill(30, 90, 144, 44, "sequencer: order", P, LW, LW, 12.5))]
    + [fade(t_med, pill(186, 90, 144, 44, "mediator: count", P, LW, LW, 12.5))]
    + [node(p, 176, 78) for p in (A, B, CUST, C)]
    + [fly(t_seq + 0.5, 102 - X[p], 112 - env_y, envelope(X[p], env_y, fill))
       for p, fill in ((A, LIME), (B, LIME), (CUST, LW))]
    + [fade(t_seq + 1.6, txt(X[A], 246, "all of it", 12, LIME) + txt(X[B], 246, "all of it", 12, LIME)
            + txt(X[CUST], 246, "bond move", 12, LW) + txt(X[C], 218, "no mail", 13, MUT))]
    + [cap("It delivers what it cannot read.", t_neither, y=284)]
)

# ---------- 10 each checks its own ----------
t_open = T(10, "opens its view", 0.6)
t_allow = T(10, "action allowed", 3.0)
t_unused = T(10, "still unused", 5.6)
t_yes = T(10, "answer yes", 8.6)
t_c = T(10, "Bank C is", 11.0)
figs["CheckOwn"] = "\n".join(
    [rect(110, 6, 140, 34, P, 8, LW) + bold(180, 28, "mediator", 14)]
    + [node(p, 92, 146) for p in (A, B, CUST, C)]
    + [fade(t_open, envelope(X[A], 132, LIME) + envelope(X[B], 132, LIME) + envelope(X[CUST], 132, LW))]
    + [fade(t_allow + 0.25 * i, txt(X[p], 168, "allowed", 12, LW) + tick(X[p], 182)) for i, p in enumerate((A, B, CUST))]
    + [fade(t_unused, txt(X[B], 208, "unused", 12, LW) + tick(X[B], 222) + txt(X[CUST], 208, "unused", 12, LW)
            + tick(X[CUST], 222))]
    + [fly(t_yes + 0.25 * i, X[p] - (180 + (i - 1) * 66), 132 - 62,
           pill(180 + (i - 1) * 66 - 28, 49, 56, 26, "yes", LIME, LIME, G, 13)) for i, p in enumerate((A, B, CUST))]
    + [fade(t_c, txt(X[C], 156, "not", 14, MUT, weight=600) + txt(X[C], 176, "asked", 14, MUT, weight=600))]
    + [cap("Each answers for its own part.", t_c + 0.8, y=274)]
)

# ---------- 11 one verdict ----------
t_wait = T(11, "waits for every", 0.6)
t_commit = T(11, "trade commits", 3.0)
t_owner = T(11, "new owner", 5.4)
t_pay = T(11, "record the payment", 7.0)
t_never = T(11, "never saw the money", 8.8)
t_two = T(11, "two phase commit", 12.0)
figs["OneVerdict"] = "\n".join(
    [rect(64, 8, 232, 42, P, 10, LW), g("out", t_wait, bold(180, 34, "mediator", 14)),
     fade(t_wait + 0.3, bold(180, 34, f"mediator: {YES} of {YES} yes", 14))]
    + [pop(t_commit, pill(104, 58, 152, 30, "committed", LIME, LIME, G, 15))]
    + [node(p, 100, 130) for p in (A, B, CUST)]
    + [node(C, 100, 130)]
    + [g("out", t_commit + 0.4, bonds_chip(X[B], 144)), fade(t_commit + 0.9, txt(X[B], 148, "no bonds", 12, MUT))]
    # the custodian's record stays; only the owner it names changes
    + [bonds_chip(X[CUST], 144), txt(X[CUST], 174, "owner:", 12, LW),
       g("out", t_owner, bold(X[CUST], 190, "Bank B", 12.5, LW)),
       fade(t_owner + 0.3, bold(X[CUST], 190, "Bank A", 12.5, LIME))]
    + [pop(t_owner + 0.6, bonds_chip(X[A], 144))]
    + [pop(t_pay, money_chip(X[A], 186, f"paid {M}")), pop(t_pay + 0.3, money_chip(X[B], 186, f"got {M}"))]
    + [fade(t_never, txt(X[C], 172, "nothing", 13, MUT))]
    + [fade(t_never, txt(X[CUST], 214, "no price", 12, MUT))]
    + [cap("Both legs landed together.", t_never + 1.2, y=260)]
    + [fade(t_two, txt(180, 284, "ask, then decide", 13, MUT))]
)

# ---------- 12 one no ----------
t_no = T(12, "answers no", 1.0)
t_silent = T(12, "stays silent", 5.0)
t_rej = T(12, "is rejected", 8.0)
t_stay = T(12, "bonds stay", 9.6)
t_none = T(12, "no payment", 11.0)


def answer(p, label, fill, ink):
    return pill(X[p] + 44 - 40, 66, 80, 30, label, fill, fill, ink, 13)


ax = {A: 66, B: 180, CUST: 294}
figs["OneNo"] = "\n".join(
    [bold(ax[p], 30, NAME[p], 14) for p in (A, B, CUST)]
    + [pill(ax[p] - 44, 44, 88, 32, "yes", LIME, LIME, G, 14) for p in (A, B)]
    + [g("out", t_silent, shake(t_no, pill(ax[CUST] - 44, 44, 88, 32, "no", CORAL, CORAL, INK, 14)))]
    + [fade(t_no + 0.4, g("out", t_silent, txt(ax[CUST], 96, "record used", 12, CORAL, weight=600)))]
    + [fade(t_silent + 0.3, pill(ax[CUST] - 44, 44, 88, 32, "silent", P, CORAL, CORAL, 14)
            + txt(ax[CUST], 96, "past deadline", 12, CORAL, weight=600))]
    + [shake(t_rej, pill(90, 116, 180, 40, "rejected", CORAL, CORAL, INK, 17))]
    + [fade(t_stay, rect(24, 176, 148, 64, P, 10, LW) + bonds_chip(98, 198) + txt(98, 230, "still Bank B's", 13, LW))]
    + [fade(t_none, rect(188, 176, 148, 64, P, 10, LW) + bold(262, 204, "payment", 14) + txt(262, 230, "none recorded", 13, LW))]
    + [cap("Both, or neither.", t_none + 0.8, y=278, fs=16)]
)

# ---------- 13 watching is not approving ----------
t_name = T(13, "an auditor", 0.8)
t_copy = T(13, "is sent", 3.0)
t_wait = T(13, "does not wait", 5.6)
t_extra = T(13, "extra observer", 7.8)
t_add = T(13, "Add one", 10.2)
obs_x = {A: 60, B: 180, "aud": 300}
figs["WatchOnly"] = "\n".join(
    [rect(80, 10, 200, 68, WHITE, 8) + bold(180, 32, "loan record", 14, G) + txt(180, 50, "signed: Bank A, Bank B", 12, G),
     fade(t_name, txt(180, 68, "observer: auditor", 12, G, weight=600))]
    + [rect(obs_x[p] - 48, 122, 96, 90, P, 10, MID if p == "aud" else LIME) + bold(obs_x[p], 142, label, 14)
       for p, label in ((A, "Bank A"), (B, "Bank B"), ("aud", "auditor"))]
    + [chip(obs_x[p], 166, "copy", WHITE, G, 64) for p in (A, B)]
    + [fly(t_copy, 180 - 300, 44 - 166, chip(300, 166, "copy", WHITE, G, 64))]
    + [fade(t_wait - 0.8, tick(obs_x[A], 196) + tick(obs_x[B], 196))]
    + [fade(t_wait, txt(300, 201, "no yes needed", 12, MUT))]
    + [pop(t_wait + 0.6, pill(104, 222, 152, 30, "committed", LIME, LIME, G, 14))]
    + [shake(t_extra, rect(252, 122, 96, 90, "none", 10, CORAL, 3))]
    + [fade(t_extra, txt(300, 230, "one more", 12, CORAL, weight=600) + txt(300, 245, "copy", 12, CORAL, weight=600))]
    + [cap("Watching is not approving.", t_add, y=286)]
)

# ---------- 14 divulgence ----------
t_one = T(14, "one record", 1.0)
t_sell = T(14, "Selling ten", 3.6)
t_uses = T(14, "uses that record", 5.0)
t_saw = T(14, "took part", 6.6)
t_knows = T(14, "Bank A knows", 9.6)
t_rest = T(14, "left over", 12.0)
t_div = T(14, "divulgence", 14.0)
figs["TooMuch"] = "\n".join([
    rect(14, 24, 208, 68, WHITE, 8),
    fade(t_one, bold(118, 50, "Bank B's record", 13, G) + bold(118, 76, f"{POSITION} bonds", 18, G)),
    fade(t_uses, rect(10, 20, 216, 76, "none", 10, CORAL, 3)),
    drawn("M80 96 L60 130", t_sell), drawn("M156 96 L176 130", t_sell),
    fade(t_sell + 0.4, chip(60, 146, f"{BONDS} to A", WHITE, G, 88, 30)),
    fade(t_sell + 0.4, chip(176, 146, f"{REST} left", WHITE, G, 88, 30)),
    pop(t_saw, rect(262, 30, 90, 90, P, 10, CORAL) + bold(307, 52, "Bank A", 14) + eye(307, 86, CORAL)),
    fade(t_saw + 0.6, line("M262 62 L232 56", CORAL, 3, True)),
    fade(t_knows, txt(180, 204, f"Bank A learns: Bank B held {POSITION}", 14, CORAL, weight=600)),
    fade(t_rest, rect(128, 128, 96, 36, "none", 8, CORAL, 3) + txt(180, 228, f"and that {REST} are left", 14, CORAL, weight=600)),
    cap("Divulgence: shown, though unnamed.", t_div, y=278, fs=14),
])

# ---------- 15 split first ----------
t_fix = T(15, "split first", 0.8)
t_cut = T(15, "cuts a ten", 2.6)
t_early = T(15, "earlier step", 5.4)
t_trade = T(15, "trade then", 8.0)
t_sees = T(15, "Bank A sees", 10.4)
figs["SplitFirst"] = "\n".join([
    rect(8, 10, 344, 124, "none", 12, MID, 2, True),
    fade(t_fix, txt(22, 32, "step 1: Bank B and custodian", 13, LW, "start", weight=600)),
    chip(74, 84, f"{POSITION} bonds", WHITE, G, 96, 32),
    drawn("M124 76 L222 58", t_cut), drawn("M124 92 L222 106", t_cut),
    fade(t_cut + 0.4, chip(272, 56, f"{BONDS} bonds", WHITE, G, 96, 30)),
    fade(t_cut + 0.4, chip(272, 108, f"{REST} bonds", LW, G, 96, 30)),
    fade(t_early, padlock(30, 116, LIME) + txt(46, 121, "Bank A is shown nothing", 12.5, LIME, "start", weight=600)),
    fade(t_trade - 0.3, rect(8, 148, 344, 100, "none", 12, MID, 2, True)
         + txt(22, 170, "step 2: the trade", 13, LW, "start", weight=600)),
    fly(t_trade, 272 - 74, 56 - 212, chip(74, 212, f"{BONDS} bonds", WHITE, G, 96, 32)),
    fade(t_trade + 0.9, line("M128 212 H214 M205 204 L216 212 L205 220", LIME, 3)),
    fade(t_trade + 0.9, pill(228, 196, 100, 32, "Bank A", LW, LW, G, 14)),
    cap(f"Bank A sees {BONDS}, not {POSITION}.", t_sees, y=280),
])

# ---------- 16 private is not invisible ----------
t_cannot = T(16, "cannot read", 0.8)
t_who = T(16, "who is involved", 3.0)
t_when = T(16, "and when", 4.6)
t_timing = T(16, "Timing alone", 5.6)
t_own = T(16, "own node", 8.2)
t_choose = T(16, "Choose", 10.2)
figs["NotInvisible"] = "\n".join([
    rect(14, 10, 332, 128, P, 12, MID),
    bold(180, 32, "synchronizer", 15, LIME),
    fade(t_cannot, padlock(46, 62, LIME) + txt(72, 68, "the contents: sealed", 14, LW, "start")),
    fade(t_who, eye(46, 92, CORAL) + txt(72, 97, "who is involved: known", 14, LW, "start")),
    fade(t_when, eye(46, 118, CORAL) + txt(72, 123, "when: known", 14, LW, "start")),
    fade(t_timing, txt(300, 123, "hints", 13, CORAL, weight=600)),
    fade(t_own, rect(14, 156, 332, 86, P, 12, CORAL) + bold(180, 178, "whoever runs your node", 14)
         + eye(58, 212, CORAL) + txt(206, 217, "sees all your data", 15, CORAL, weight=600)),
    cap("Pick your node runner with care.", t_choose, y=280),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures")
