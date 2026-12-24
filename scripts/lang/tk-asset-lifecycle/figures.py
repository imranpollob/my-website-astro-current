"""Generate the tk-asset-lifecycle short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/tk-asset-lifecycle/figures.py src/components/shorts/figures/tk-asset-lifecycle
Every amount comes from cmd/facts.out (the checked Foundry run) and sims/*.out (the checked toys).
Animation timings come from the narration's word timings in
public/shorts/tk-asset-lifecycle/audio/manifest.json; without it, placeholders are used.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "tk-asset-lifecycle"
G, P, MID, LW, LIME, CORAL, INK, MUT, WHITE = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769",
                                               "#ff6f59", "#2a0a05", "#c4d8cc", "#fff")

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


# ---------- checked numbers ----------
def lines(path):
    return [l for l in open(os.path.join(HERE, path)).read().split("\n") if l.strip()]


F = {}
for _l in lines("cmd/facts.out"):
    if re.fullmatch(r"[a-z]+\.[a-z_]+ \d+", _l):
        k, v = _l.split()
        F[k] = int(v)


def one(path, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines(path)) if m]
    assert len(out) == 1, (pattern, out)
    return out[0]


PER = F["push.per_holder"]
HOLDERS = int(one("sims/push_gas.out", r"holders (\d+)")[0])
TOTAL = int(one("sims/push_gas.out", r"total gas (\d+)")[0])
CAP = int(one("sims/push_gas.out", r"cap per transaction (\d+)")[0])
FITS = int(one("sims/push_gas.out", r"holders that fit in one transaction (\d+)")[0])
TXS = int(one("sims/push_gas.out", r"transactions needed at least (\d+)")[0])
ALICE = F["claim.alice_bonds"]
COUPON_PAID = F["claim.alice_paid"]
RATE = COUPON_PAID // ALICE
CAROL = F["fail.carol_owed"]
TWICE = F["live.mallory_took"]
ONCE = F["list.mallory_paid"]
DAVE = F["lost.paid_to_new_wallet"]
PRINCIPAL = F["mature.alice_paid"]
assert (ALICE, RATE, CAROL, TWICE, ONCE, DAVE, PRINCIPAL) == (30, 25, 250, 2000, 1000, 500, 30000)
assert F["mature.supply_left"] == 0 and F["push.paid_after_failed_loop"] == 0
MALLORY, DAVE_BONDS, CAROL_BONDS = ONCE // RATE, DAVE // RATE, CAROL // RATE
assert (MALLORY, DAVE_BONDS, CAROL_BONDS) == (40, 20, 10)
assert int(one("sims/coupon_run.out", r"holders on the list (\d+)")[0]) == HOLDERS
assert int(one("sims/coupon_run.out", r"money still owed (\d+)")[0]) == CAROL
assert int(one("sims/coupon_run.out", r"breaks after the fix (\d+)")[0]) == 0
FIRST_PAID = int(one("sims/coupon_run.out", r"claims paid at first (\d+)")[0])

PER_K = f"{PER / 1000:.0f}k"
TOTAL_M = f"{TOTAL / 1e6:.0f}M"
CAP_M = f"{CAP / 1e6:.1f}M"
assert (PER_K, TOTAL_M, CAP_M) == ("38k", "384M", "16.8M")


def money(n):
    return f"${n:,}"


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


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def until(t_out, inner):
    return g("out", t_out, inner)


def move(t_move, dx, dy, inner):
    """inner sits offset by (dx, dy) and slides home at t_move."""
    return g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px")


def shake(d, inner):
    return fade(d, g("shake", d, inner))


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, dash=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round"{s}/>')


def drawn(path, d, color=LW, w=2.5):
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def arrow(x1, y1, x2, y2, d=None, color=LW, w=2.5):
    """A straight arrow; with d it draws in."""
    a = math.atan2(y2 - y1, x2 - x1)
    ax, ay = x2 - 9 * math.cos(a - 0.5), y2 - 9 * math.sin(a - 0.5)
    bx, by = x2 - 9 * math.cos(a + 0.5), y2 - 9 * math.sin(a + 0.5)
    head = f"M{ax:.1f} {ay:.1f} L{x2:g} {y2:g} L{bx:.1f} {by:.1f}"
    body = f"M{x1:g} {y1:g} L{x2:g} {y2:g}"
    if d is None:
        return line(body, color, w) + line(head, color, w)
    return drawn(body, d, color, w) + fade(d + 0.45, line(head, color, w))


def cap(s, d, y=288, color=LIME, fs=15):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def coin(cx, cy, label, r=20, fill=LIME, ink=G, fs=13):
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{fill}"/>' + txt(cx, cy + 4.5, label, fs, ink, weight=600)


def bond(cx, cy, label=None, w=72, h=40, fill=WHITE, ink=G):
    label = label or f"{ALICE} bonds"
    return (rect(cx - w / 2, cy - h / 2, w, h, fill, 4)
            + txt(cx, cy + 1, label, 13, ink, weight=600)
            + rect(cx - w / 2 + 10, cy + 9, w - 20, 3, MID, 1))


def tick(cx, cy, color=LIME, s=1.0):
    return line(f"M{cx - 7 * s:g} {cy:g} l{5 * s:g} {5 * s:g} l{10 * s:g} {-11 * s:g}", color, 3.5)


def cross(cx, cy, color=CORAL, r=7):
    return line(f"M{cx - r:g} {cy - r:g} l{2 * r:g} {2 * r:g} M{cx + r:g} {cy - r:g} l{-2 * r:g} {2 * r:g}", color, 3.5)


def padlock(cx, cy, color=LIME):
    return (line(f"M{cx - 6:g} {cy - 4:g} v-5 a6 6 0 0 1 12 0 v5", color, 3)
            + rect(cx - 10, cy - 4, 20, 16, color, 3))


def key(cx, cy, color=LW):
    return (f'<circle cx="{cx - 9:g}" cy="{cy:g}" r="6" fill="none" stroke="{color}" stroke-width="3"/>'
            + line(f"M{cx - 3:g} {cy:g} H{cx + 13:g} M{cx + 7:g} {cy:g} v6 M{cx + 13:g} {cy:g} v7", color, 3))


def person(x, y, name, fill=LW, ink=G, w=86, h=36):
    return rect(x, y, w, h, fill, 8) + txt(x + w / 2, y + h / 2 + 5, name, 14, ink, weight=600)


def box(cx, y, w, h, top, bottom=None, stroke=LIME, fill=P):
    s = rect(cx - w / 2, y, w, h, fill, 10, stroke, 2.5)
    if bottom is None:
        return s + txt(cx, y + h / 2 + 5, top, 14, LW, weight=600)
    return s + txt(cx, y + h / 2 - 3, top, 14, LW, weight=600) + txt(cx, y + h / 2 + 15, bottom, 12, MUT)


def register(x, y, w, title, rows, rh=24, fill=WHITE, ink=G, stroke=None):
    """A page of a register: a title bar and name/value rows. Returns the background only and rows."""
    h = 30 + rh * len(rows)
    out = [rect(x, y, w, h, fill, 8, stroke, 3), txt(x + w / 2, y + 19, title, 13, ink, weight=600),
           line(f"M{x + 8:g} {y + 26:g} H{x + w - 8:g}", MID, 1.5)]
    for i, (name, val) in enumerate(rows):
        yy = y + 30 + rh * i + 16
        out.append(txt(x + 12, yy, name, 13, ink, "start") + txt(x + w - 12, yy, val, 13, ink, "end", weight=600))
    return "".join(out)


figs = {}

# ---------- cover ----------
figs["Cover"] = "\n".join([
    g("up", 0.1, rect(110, 18, 140, 84, WHITE, 8) + txt(180, 48, "BOND", 19, G, weight=600)
      + txt(180, 70, "tokenized", 13, G) + rect(128, 82, 104, 4, MID, 1) + rect(146, 91, 68, 4, MID, 1)),
    line("M30 172 H330", MID, 4),
    pop(0.5, f'<circle cx="30" cy="172" r="11" fill="{LW}"/>' + txt(30, 204, "issued", 13, LW, weight=600)),
    pop(0.8, coin(105, 172, "$", 17, fs=17)),
    pop(1.0, coin(180, 172, "$", 17, fs=17)),
    pop(1.2, coin(255, 172, "$", 17, fs=17)),
    pop(1.5, rect(310, 152, 40, 40, LIME, 8) + tick(330, 172, G, 1.2) + txt(330, 214, "repaid", 13, LW, weight=600)),
    fade(1.2, txt(180, 140, "coupons", 14, MUT)),
    cap("Issued. Then what?", 1.8, y=262, fs=18),
])

# ---------- card 2: the sale is only the start ----------
t_issue = T(2, "issues a", 0.4)
t_hold = T(2, "ten thousand holders", 2.0)
t_coup = T(2, "pays interest", 5.0)
t_name = T(2, "called a coupon", 6.4)
t_mat = T(2, "At maturity", 8.0)
t_paid = T(2, "paid back", 10.2)
t_key = T(2, "keys get lost", 11.6)
t_court = T(2, "courts give orders", 13.0)
dots = "".join(f'<circle cx="{222 + 15 * (i % 8)}" cy="{34 + 15 * (i // 8)}" r="5" fill="{LW}"/>' for i in range(24))
figs["SaleStart"] = "\n".join([
    g("up", t_issue, box(64, 30, 96, 48, "Bank A", "issues", fill=P)),
    fade(t_hold, arrow(120, 54, 208, 54, None, LIME) + dots + txt(274, 92, f"{HOLDERS:,} holders", 13, LIME, weight=600)),
    line("M26 168 H334", MID, 4),
    pop(t_issue, f'<circle cx="26" cy="168" r="10" fill="{LW}"/>' + txt(26, 198, "issue", 12, MUT)),
    "".join(pop(t_coup + 0.45 * i, coin(x, 168, "$", 15, fs=15)) for i, x in enumerate((96, 166, 236))),
    fade(t_name, txt(166, 136, "coupons: interest, year after year", 13, LIME, weight=600)),
    pop(t_mat, rect(304, 150, 40, 36, P, 8, LIME) + txt(324, 172, "end", 12, LW, weight=600)),
    fade(t_paid, txt(322, 206, "repaid", 13, LIME, weight=600)),
    fade(t_key, key(70, 232, CORAL) + txt(72, 262, "lost key", 13, CORAL, weight=600)),
    fade(t_court, rect(264, 214, 26, 32, "none", 3, CORAL, 3) + line("M270 223 H284 M270 230 H284 M270 237 H278", CORAL, 2)
         + txt(276, 262, "court order", 13, CORAL, weight=600)),
    cap("Years of jobs after the sale.", t_court + 0.7, y=290),
])

# ---------- card 3: who gets this coupon ----------
t_bonds = T(3, "thirty bonds", 0.6)
t_rate = T(3, "coupon of twenty five", 2.4)
t_mon = T(3, "On Monday", 4.6)
t_tue = T(3, "On Tuesday", 6.8)
t_sell = T(3, "sells every bond", 8.4)
t_pm = T(3, "goes out", 10.0)
t_who = T(3, "Who should get", 11.6)
figs["WhoGets"] = "\n".join([
    fade(t_mon, rect(8, 10, 168, 40, P, 8, LIME) + txt(92, 27, "Monday evening", 13, LW, weight=600)
         + txt(92, 43, "list fixed", 12, LIME)),
    fade(t_tue, rect(184, 10, 168, 40, P, 8) + txt(268, 27, "Tuesday", 13, LW, weight=600)
         + txt(268, 43, "sale, then payment", 12, MUT)),
    person(24, 74, "Alice"),
    person(250, 74, "Bob"),
    move(t_sell, -226, 0, g("fade", t_bonds, bond(293, 140))),
    fade(t_sell + 0.5, arrow(120, 120, 240, 120, None, MUT) + txt(180, 110, "sold", 12, MUT)),
    fade(t_rate, txt(180, 180, f"coupon: {money(RATE)} a bond", 13, MUT)),
    fade(t_pm, coin(180, 224, money(COUPON_PAID), 30, fs=15)),
    fade(t_who, arrow(142, 214, 82, 186, None, LW) + arrow(218, 214, 278, 186, None, LW)
         + txt(66, 230, "Alice?", 17, LW, weight=600) + txt(294, 230, "Bob?", 17, LW, weight=600)),
    cap("Sold on Tuesday, listed on Monday.", t_who + 0.8, y=286, fs=14),
])

# ---------- card 5: freeze the list ----------
t_club = T(5, "A club", 0.3)
t_copy = T(5, "copies the member list", 3.0)
t_rec = T(5, "record date", 4.8)
t_pay = T(5, "Payment later follows", 6.4)
t_chg = T(5, "Joining or leaving", 8.4)
t_nothing = T(5, "changes nothing", 9.6)
t_bonds5 = T(5, "Bonds pay", 11.0)


def names(x, y, rows):
    out = []
    for i, n in enumerate(rows):
        out.append(txt(x, y + 24 * i, n, 14, G, "start", weight=600))
    return "".join(out)


def page(x, title, stroke=None):
    return (rect(x, 26, 140, 152, WHITE, 8, stroke, 3) + txt(x + 70, 48, title, 13, G, weight=600)
            + line(f"M{x + 10} 58 H{x + 130}", MID, 1.5))


figs["FreezeList"] = "\n".join([
    fade(t_club, page(14, "member list") + names(34, 82, ["Ana", "Ben", "Chen"])),
    fade(t_chg + 0.4, line("M30 101 H96", CORAL, 3) + names(34, 154, ["+ Dee"])),
    pop(t_copy, page(206, "copy", LIME) + names(226, 82, ["Ana", "Ben", "Chen"])),
    fade(t_copy, arrow(158, 100, 200, 100, None, LIME)),
    fade(t_rec, rect(206, 184, 140, 28, LIME, 7) + txt(276, 203, "record date", 13, G, weight=600)),
    fade(t_pay, arrow(276, 216, 276, 236, None, LIME)
         + "".join(coin(236 + 40 * i, 252, "$", 13, fs=14) for i in range(3))),
    fade(t_nothing, txt(84, 204, "live list changed", 13, CORAL, weight=600)
         + txt(84, 224, "copy did not", 13, LIME, weight=600)),
    cap("Pay from the copy.", t_bonds5, y=290),
])

# ---------- card 6: today's chain ----------
t_amt = T(6, "amounts are first reconciled", 2.0)
t_iss = T(6, "issuer pays", 4.4)
t_agent = T(6, "forwards the money", 6.4)
t_csd = T(6, "securities depository", 7.6)
t_hold = T(6, "reaches holders", 10.0)
t_plat = T(6, "token platform", 11.6)
ys6 = [12, 82, 152, 222]
chain = [("issuer", None), ("paying agent", None), ("central depository", "main register"), ("holders", None)]
figs["PaymentChain"] = "\n".join(
    [box(116, y, 176, 46, a, b, stroke=MID if i else LIME) for i, (y, (a, b)) in enumerate(zip(ys6, chain))]
    + [fade(t, arrow(116, y + 47, 116, y + 68, None, LIME)) for y, t in zip(ys6[:-1], (t_iss, t_agent, t_csd + 1.0))]
    + [
        fade(t_iss - 0.4, move(t_hold, 0, -70, move(t_agent, 0, -70, move(t_iss + 0.2, 0, -70, coin(232, 245, "$", 16, fs=16))))),
        fade(t_amt, rect(262, 14, 90, 42, P, 8, LIME) + txt(307, 32, "amounts", 12, LW)
             + txt(307, 48, "reconciled", 12, LIME, weight=600)),
        fade(t_plat, rect(258, 110, 96, 62, P, 8, LIME) + txt(306, 130, "a token", 12, LW)
             + txt(306, 146, "platform can", 12, LW) + txt(306, 162, "work it out", 12, LIME, weight=600)),
    ])

# ---------- card 7: a balance only knows now ----------
t_one = T(7, "one number", 0.8)
t_after = T(7, "After Alice's sale", 4.4)
t_zero = T(7, "zero for Alice", 5.6)
t_gone = T(7, "list is gone", 8.0)
t_pay = T(7, "Pay from those", 9.6)
t_bob = T(7, "Bob collects", 11.0)


def wallet(x, name, old, new, t):
    return (rect(x, 40, 140, 92, P, 10, MID) + txt(x + 70, 62, name, 14, LW, weight=600)
            + until(t, txt(x + 70, 104, old, 32, LW, weight=600))
            + fade(t + 0.35, txt(x + 70, 104, new, 32, LW, weight=600))
            + txt(x + 70, 122, "balance now", 12, MUT))


figs["OnlyNow"] = "\n".join([
    fade(t_one, txt(180, 24, "one number per wallet", 14, LIME, weight=600)),
    wallet(20, "Alice", str(ALICE), "0", t_zero),
    wallet(200, "Bob", "0", str(ALICE), t_zero),
    fade(t_after, arrow(164, 86, 196, 86, None, MUT)),
    fade(t_gone - 0.6, g("gone", t_gone, rect(20, 148, 150, 56, WHITE, 8) + txt(95, 170, "Monday's list", 13, G, weight=600)
                        + txt(95, 191, f"Alice {ALICE}", 13, G))),
    shake(t_gone, cross(188, 176, CORAL, 9) + txt(264, 181, "not stored", 13, CORAL, weight=600)),
    fade(t_pay, coin(180, 240, money(COUPON_PAID), 26, LW, fs=13)),
    fade(t_bob, arrow(208, 232, 262, 214, None, CORAL) + txt(288, 244, "to Bob", 16, CORAL, weight=600)),
    cap("Wrong person gets paid.", t_bob + 0.6, y=290, color=CORAL),
])

# ---------- card 8: balance history ----------
t_note = T(8, "notes every balance change", 1.6)
t_later = T(8, "Later, anyone can ask", 4.4)
t_rec = T(8, "record date", 6.0)
t_thirty = T(8, "still thirty", 8.0)
t_zero = T(8, "today it is zero", 9.6)
t_toy = T(8, "Our toy", 11.2)
t_dv = T(8, "double voting", 13.4)
figs["BalanceHistory"] = "\n".join([
    txt(20, 24, "Alice's balance over time", 13, MUT, "start"),
    line("M36 164 H344", MID, 2),
    txt(26, 77, str(ALICE), 13, LW, "end", weight=600),
    txt(26, 169, "0", 13, LW, "end", weight=600),
    drawn("M40 72 H244", t_note, LW, 3.5),
    drawn("M244 72 V164 H338", t_note + 0.9, LW, 3.5),
    pop(t_note + 0.3, f'<circle cx="62" cy="72" r="6" fill="{LIME}"/>' + txt(62, 58, "bought", 12, MUT)),
    pop(t_note + 1.3, f'<circle cx="244" cy="164" r="6" fill="{LIME}"/>' + txt(262, 120, "sold", 12, MUT, "start")),
    fade(t_rec, line("M178 36 V172", LIME, 2.5, True) + txt(178, 190, "record date", 13, LIME, weight=600)),
    pop(t_later, rect(46, 200, 214, 34, P, 8, LIME) + txt(153, 222, "what did Alice hold then?", 13, LW)),
    pop(t_thirty, f'<circle cx="178" cy="72" r="9" fill="none" stroke="{LIME}" stroke-width="3"/>'
        + rect(268, 200, 78, 34, LIME, 8) + txt(307, 223, str(ALICE), 18, G, weight=600)),
    fade(t_zero, txt(322, 152, "today: 0", 13, CORAL, weight=600)),
    fade(t_toy, txt(180, 260, "history from OpenZeppelin's voting code", 13, MUT)),
    cap("The past can still be asked.", t_dv + 0.5, y=288),
])

# ---------- card 9: the gas ceiling ----------
t_loop = T(9, "one transaction that walks", 1.0)
t_per = T(9, "each payment costs", 3.6)
t_total = T(9, "ten thousand holders need", 6.0)
t_cap = T(9, "is capped near", 10.0)
t_out = T(9, "runs out", 13.0)
t_none = T(9, "nobody is paid", 14.0)
cells = []
for i in range(TXS):
    x = 14 + (i % 12) * 28
    y = 168 + (i // 12) * 28
    cells.append(rect(x, y, 24, 22, P, 4, MID, 1.5))
figs["GasCeiling"] = "\n".join([
    fade(t_loop, txt(20, 24, "one transaction: pay, pay, pay ...", 13, LW, "start", weight=600)),
    rect(14, 38, 332, 30, P, 8, MID),
    line("M346 30 V76", CORAL, 4),
    g("grow", t_loop + 0.4, rect(14, 38, 84, 30, LIME, 6)),
    g("grow", t_per, rect(98, 38, 84, 30, LIME, 2)),
    g("grow", t_total, rect(182, 38, 84, 30, LIME, 2)),
    g("grow", t_cap, rect(266, 38, 78, 30, LIME, 2)),
    fade(t_out, rect(14, 38, 330, 30, CORAL, 6) + txt(180, 58, "out of gas", 14, INK, weight=600)),
    until(t_out, fade(t_per, txt(180, 90, f"about {PER_K} gas a holder", 14, MUT))),
    fade(t_out, txt(180, 90, f"full after about {FITS} holders", 14, CORAL, weight=600)),
    fade(t_cap, txt(346, 24, f"cap {CAP_M}", 13, CORAL, "end", weight=600)),
    fade(t_total, txt(180, 134, f"{HOLDERS:,} holders need {TOTAL_M} gas", 15, LW, weight=600)
         + txt(180, 154, f"that is {TXS} full transactions' worth", 12, MUT)),
    fade(t_total + 0.4, "".join(cells)),
    fade(t_total + 0.9, rect(14, 168, 24, 22, LIME, 4)),
    shake(t_none, rect(70, 232, 220, 30, CORAL, 8) + txt(180, 252, "reverts: nobody is paid", 14, INK, weight=600)),
    cap("All or nothing, and it is nothing.", t_none + 0.7, y=290, color=CORAL, fs=14),
])

# ---------- card 10: claim each ----------
t_pages = T(10, "Paying in pages", 0.6)
t_froz = T(10, "one frozen wallet", 2.2)
t_sink = T(10, "sinks its whole page", 3.4)
t_wait = T(10, "waits in a contract", 5.6)
t_sep = T(10, "claimed separately", 7.2)
t_read = T(10, "reads the list", 8.8)
t_mark = T(10, "marks the claim", 9.8)
t_pay = T(10, "then pays", 11.0)
t_app = T(10, "bank's app", 12.4)
t_only = T(10, "only goes to the listed", 13.8)


def pageblock(x, label):
    return rect(x, 16, 96, 48, P, 8, MID) + txt(x + 48, 36, label, 12, LW, weight=600) + "".join(
        f'<circle cx="{x + 18 + 15 * i}" cy="50" r="4.5" fill="{LW}"/>' for i in range(5))


figs["ClaimEach"] = "\n".join([
    during(t_pages, t_wait, pageblock(22, "page one") + pageblock(132, "page two") + pageblock(242, "page three")),
    during(t_froz, t_wait, f'<circle cx="180" cy="50" r="7" fill="{CORAL}"/>' + txt(180, 82, "frozen wallet", 12, CORAL)),
    during(t_sink, t_wait, rect(132, 16, 96, 48, "none", 8, CORAL, 3.5) + cross(180, 28, CORAL, 8)
           + txt(180, 100, "whole page fails", 13, CORAL, weight=600)),
    fade(t_wait + 0.5, box(180, 16, 150, 62, "coupon contract", "holds the cash")),
    fade(t_sep, "".join(line(f"M180 80 L{x} 196", MID, 2, True) for x in (52, 138, 222, 308))
         + "".join(person(x - 36, 198, n, w=72, h=32) for x, n in ((52, "Alice"), (138, "Carol"), (222, "Dave"), (308, "Mallory")))),
    pop(t_read, pill(16, 98, 100, 30, "1 read list", P, LIME, LW, 12)),
    pop(t_mark, pill(130, 98, 100, 30, "2 mark it", P, LIME, LW, 12)),
    pop(t_pay, pill(244, 98, 100, 30, "3 pay", P, LIME, LW, 12)),
    fade(t_app, txt(180, 156, "the bank's app may send each claim", 13, MUT)),
    fade(t_only, txt(180, 176, "money goes only to the listed holder", 13, LIME, weight=600)
         + "".join(coin(x, 250, "$", 11, fs=12) for x in (52, 138, 222, 308))),
    cap("One claim, one transaction.", t_only + 0.8, y=290),
])

# ---------- card 11: Alice claims ----------
t_claim = T(11, "Alice claims on", 0.3)
t_ask = T(11, "asks the bond", 2.4)
t_thirty = T(11, "thirty bonds", 5.0)
t_mark = T(11, "marks Alice", 6.6)
t_send = T(11, "sends seven hundred", 8.0)
t_bob = T(11, "A claim for Bob", 10.2)
t_bobno = T(11, "finds nothing", 11.4)
t_second = T(11, "A second claim", 14.0)
t_ref = T(11, "is refused", 15.2)
rows11 = [("Alice", str(ALICE)), ("Carol", str(CAROL_BONDS)), ("Dave", str(DAVE_BONDS)), ("Mallory", str(MALLORY))]
figs["AliceClaims"] = "\n".join([
    register(10, 12, 150, "record date list", rows11),
    fade(t_ask, rect(14, 44, 142, 22, "none", 4, MID, 2.5)),
    box(276, 40, 138, 60, "coupon", "contract"),
    fade(t_claim, person(236, 164, "Alice", w=80)),
    fade(t_claim, arrow(276, 160, 276, 106, None, LW) + txt(284, 140, "claim", 12, MUT, "start")),
    fade(t_ask + 0.2, arrow(202, 58, 166, 56, None, LIME)),
    fade(t_thirty, txt(276, 26, f"{ALICE} × {money(RATE)}", 14, LIME, weight=600)),
    pop(t_mark, rect(212, 108, 58, 24, LIME, 6) + txt(241, 125, "claimed", 12, G, weight=600)),
    fade(t_send, move(t_send + 0.1, -60, -130, coin(326, 210, money(COUPON_PAID), 24, fs=13))),
    fade(t_bob, person(10, 180, "Bob", w=80) + txt(104, 203, "claims too", 12, MUT, "start")),
    shake(t_bobno, cross(30, 240, CORAL, 7) + txt(46, 245, "held 0 then: nothing", 13, CORAL, "start", weight=600)),
    fade(t_second, txt(276, 252, "Alice again?", 13, LW)),
    shake(t_ref, rect(220, 260, 112, 28, CORAL, 8) + txt(276, 279, "refused", 14, INK, weight=600)),
])

# ---------- card 12: Carol fails ----------
t_froz = T(12, "wallet is frozen", 1.0)
t_claims = T(12, "When Carol claims", 2.6)
t_refu = T(12, "money is refused", 4.0)
t_undo = T(12, "claim is undone", 5.6)
t_not = T(12, "not marked", 7.0)
t_else = T(12, "Everyone else", 8.8)
t_unfroz = T(12, "is unfrozen", 10.8)
t_through = T(12, "goes through", 12.2)
rows12 = [("Alice", ALICE), ("Carol", CAROL_BONDS), ("Dave", DAVE_BONDS), ("Mallory", MALLORY)]
p12 = [txt(30, 22, "holder", 12, MUT, "start"), txt(188, 22, "coupon", 12, MUT), txt(300, 22, "claimed?", 12, MUT)]
for i, (n, b) in enumerate(rows12):
    y = 32 + 44 * i
    p12.append(rect(14, y, 332, 36, P, 8))
    p12.append(txt(30, y + 23, n, 14, LW, "start", weight=600))
    p12.append(txt(188, y + 23, money(b * RATE), 14, LW))
for i, n in enumerate(("Alice", "Carol", "Dave", "Mallory")):
    y = 32 + 44 * i
    if n != "Carol":
        p12.append(pop(t_else + 0.3 * i, tick(300, y + 18)))
p12 += [
    fade(t_froz, g("out", t_unfroz, padlock(104, 93, CORAL))),
    fade(t_claims, rect(14, 76, 332, 36, "none", 8, LW, 2.5)),
    during(t_claims + 0.6, t_undo, txt(300, 99, "marking", 12, MUT)),
    during(t_refu, t_unfroz, rect(14, 76, 332, 36, "none", 8, CORAL, 3)),
    fade(t_undo, g("out", t_unfroz + 0.2, txt(300, 99, "no", 15, CORAL, weight=600))),
    fade(t_refu, g("out", t_unfroz, txt(180, 232, "transfer refused: the claim reverts", 13, CORAL, weight=600))),
    fade(t_unfroz + 0.4, txt(180, 232, "unfrozen: Carol claims again", 13, LIME, weight=600)),
    pop(t_through, tick(300, 94) + rect(14, 76, 332, 36, "none", 8, LIME, 3)),
    cap("One failure stays with one holder.", t_through + 0.5, y=280),
]
figs["CarolFails"] = "\n".join(p12)

# ---------- card 13: match the books ----------
t_books = T(13, "bank's books list", 0.5)
t_chain = T(13, "chain shows", 2.6)
t_toy = T(13, "In our toy", 4.0)
t_row = T(13, "one row differs", 5.6)
t_short = T(13, "Carol is short", 7.0)
t_left = T(13, "still in the contract", 9.4)
t_fix = T(13, "Unfreeze, claim again", 10.8)
t_green = T(13, "turns green", 12.6)
t_sd = T(13, "proof of reserves", 14.6)
rows13 = [("Alice", COUPON_PAID), ("Carol", CAROL), ("Dave", DAVE), ("Mallory", ONCE)]
p13 = [fade(t_books, txt(130, 20, "books: owed", 13, LW, weight=600)),
       fade(t_chain, txt(274, 20, "chain: paid", 13, LW, weight=600))]
for i, (n, v) in enumerate(rows13):
    y = 30 + 36 * i
    p13.append(rect(14, y, 332, 30, P, 6))
    p13.append(fade(t_books + 0.15 * i, txt(30, y + 20, n, 13, LW, "start", weight=600) + txt(160, y + 20, money(v), 14, LW, "end")))
    if n != "Carol":
        p13.append(fade(t_chain + 0.2 * i, txt(304, y + 20, money(v), 14, LW, "end") + tick(326, y + 15, LIME, 0.8)))
p13 += [
    during(t_chain + 0.2, t_fix + 0.6, txt(304, 86, "$0", 14, LW, "end")),
    during(t_row, t_green, rect(14, 66, 332, 30, "none", 6, CORAL, 3) + cross(326, 81, CORAL, 6)),
    fade(t_fix + 0.9, txt(304, 86, money(CAROL), 14, LIME, "end", weight=600)),
    pop(t_green, rect(14, 66, 332, 30, "none", 6, LIME, 3) + tick(326, 81, LIME, 0.8)),
    fade(t_toy, txt(180, 190, f"toy: {HOLDERS:,} rows, {FIRST_PAID:,} matched at first", 12, MUT)),
    fade(t_left, rect(62, 204, 236, 54, P, 10, LIME) + txt(180, 224, "left in the contract", 12, MUT)),
    during(t_left, t_green, txt(180, 249, money(CAROL), 18, CORAL, weight=600)),
    fade(t_green + 0.2, txt(180, 249, "$0", 18, LIME, weight=600)),
    cap("Owed, paid and held all agree.", t_green + 0.8, y=288),
]
figs["MatchBooks"] = "\n".join(p13)

# ---------- card 14: which record wins ----------
t_two = T(14, "names two kinds", 2.0)
t_twin = T(14, "A digital twin", 4.6)
t_dep = T(14, "stays the golden", 7.6)
t_born = T(14, "born on chain", 9.4)
t_gold = T(14, "the chain is", 10.6)
t_doc = T(14, "documents should say", 11.8)


def crown(cx, cy):
    return (f'<path d="M{cx - 20:g} {cy + 11:g} L{cx - 20:g} {cy - 11:g} L{cx - 9:g} {cy:g} L{cx:g} {cy - 15:g} '
            f'L{cx + 9:g} {cy:g} L{cx + 20:g} {cy - 11:g} L{cx + 20:g} {cy + 11:g} Z" fill="{LIME}"/>')


def ledger(cx, y, a, b):
    return (rect(cx - 82, y, 164, 72, P, 10, MID, 2.5) + txt(cx, y + 32, a, 19, LW, weight=600)
            + txt(cx, y + 57, b, 15, MUT))


figs["WhichRecord"] = "\n".join([
    fade(t_twin, txt(90, 24, "digital twin", 18, LW, weight=600)),
    fade(t_born, txt(270, 24, "born on chain", 18, LW, weight=600)),
    line("M180 10 V228", MID, 2, True),
    fade(t_twin, ledger(90, 68, "depository", "traditional bond") + ledger(90, 164, "chain", "a token copy")
         + arrow(90, 142, 90, 162, None, MUT)),
    fade(t_born, ledger(270, 116, "chain", "the bond itself")),
    pop(t_dep, crown(90, 50) + rect(8, 68, 164, 72, "none", 10, LIME, 4)),
    pop(t_gold, crown(270, 98) + rect(188, 116, 164, 72, "none", 10, LIME, 4)),
    fade(t_gold + 0.3, txt(270, 214, "golden source", 16, LIME, weight=600)),
    g("up", t_doc, rect(20, 248, 320, 46, WHITE, 8) + txt(180, 277, "documents: which record binds", 16, G, weight=600)),
])

# ---------- card 15: hand in the bond ----------
t_due = T(15, "money is due", 1.2)
t_call = T(15, "calls redeem", 3.2)
t_one = T(15, "In one transaction", 4.6)
t_burn = T(15, "bonds are destroyed", 6.0)
t_cash = T(15, "thirty thousand dollars arrive", 7.6)
t_both = T(15, "both happen or neither", 11.0)
t_left = T(15, "no bond is left", 14.0)
figs["HandIn"] = "\n".join([
    person(18, 26, "Alice"),
    box(286, 14, 128, 60, "redemption", "contract"),
    fade(t_call, arrow(112, 44, 214, 44, None, LW) + txt(162, 34, "redeem", 13, MUT)),
    fade(t_one, rect(10, 90, 340, 118, "none", 12, LIME, 2) + txt(180, 110, "one transaction", 13, LIME, weight=600)),
    g("out", t_burn + 0.8, move(t_burn, -214, 0, bond(276, 142))),
    pop(t_burn + 0.9, cross(276, 142, CORAL, 14) + txt(276, 180, "burned", 13, CORAL, weight=600)),
    fade(t_cash, move(t_cash + 0.1, 214, 0, coin(62, 180, "$", 20, fs=17))),
    fade(t_cash + 0.9, txt(92, 185, f"{money(PRINCIPAL)} to Alice", 14, LIME, "start", weight=600)),
    fade(t_both, txt(180, 236, "both happen, or neither", 14, LW, weight=600)),
    fade(t_left, rect(100, 250, 160, 34, P, 8, LIME) + txt(180, 272, "bonds left: 0", 15, LIME, weight=600)),
])

# ---------- card 16: live balances pay twice ----------
t_now = T(16, "whatever a wallet holds now", 1.0)
t_first = T(16, "Mallory holds forty", 4.0)
t_c1 = T(16, "claims a thousand", 5.4)
t_move = T(16, "moves them", 7.0)
t_c2 = T(16, "claims again", 8.8)
t_two = T(16, "pays two thousand", 10.0)
t_list = T(16, "record date list", 11.6)
t_noth = T(16, "gets nothing", 14.0)


def mwallet(x, name):
    return rect(x, 56, 150, 62, P, 10, MID) + txt(x + 75, 74, name, 13, LW, weight=600)


figs["PaysTwice"] = "\n".join([
    fade(t_now, txt(180, 22, "pays today's balance, once a wallet", 13, CORAL, weight=600)),
    mwallet(14, "Mallory, wallet 1"),
    mwallet(196, "Mallory, wallet 2"),
    move(t_move, -182, 0, fade(t_first, bond(271, 98, f"{MALLORY} bonds", h=30))),
    pop(t_c1, coin(89, 156, money(ONCE), 27, fs=13)),
    fade(t_c1, txt(89, 198, "claim one", 12, MUT)),
    pop(t_c2, coin(271, 156, money(ONCE), 27, fs=13)),
    fade(t_c2, txt(271, 198, "claim two", 12, MUT)),
    shake(t_two, rect(92, 208, 176, 30, CORAL, 8) + txt(180, 228, f"paid {money(TWICE)}", 15, INK, weight=600)),
    fade(t_list, txt(180, 262, "record date list: wallet 2 held 0", 13, LW)),
    fade(t_noth, txt(180, 286, f"Mallory gets {money(ONCE)}, once", 15, LIME, weight=600)),
])

# ---------- card 17: a lost key ----------
t_lose = T(17, "loses a key", 1.4)
t_rec = T(17, "recovery from part four", 3.0)
t_list = T(17, "list still names", 5.6)
t_strand = T(17, "strands five hundred", 7.6)
t_toy = T(17, "remembers the replacement", 9.6)
t_new = T(17, "pays the new wallet", 11.2)
t_court = T(17, "court ordered transfer", 13.0)


def dwallet(x, title):
    return rect(x, 74, 144, 66, P, 10, MID) + txt(x + 72, 92, title, 13, LW, weight=600)


figs["LostKey"] = "\n".join([
    g("up", 0.2, rect(92, 10, 176, 46, WHITE, 8) + txt(180, 29, "record date list", 12, G)
      + txt(180, 47, f"Dave's old wallet: {DAVE_BONDS}", 13, G, weight=600)),
    dwallet(14, "old wallet"),
    fade(t_rec, dwallet(202, "new wallet")),
    fade(t_lose, key(66, 122, CORAL) + cross(116, 122, CORAL, 8)),
    move(t_rec + 0.4, -188, 0, bond(274, 118, f"{DAVE_BONDS} bonds", h=30)),
    fade(t_list, arrow(108, 58, 86, 72, None, CORAL, 3)),
    during(t_strand, t_toy, coin(86, 172, money(DAVE), 24, CORAL, INK) + txt(86, 214, "stuck forever", 13, CORAL, weight=600)),
    fade(t_toy, line("M160 150 C 184 184, 222 184, 244 152", LIME, 2.5, True) + line("M233 156 L245 150 L247 163", LIME, 2.5)
         + txt(203, 194, "replaced by", 12, LIME)),
    pop(t_new, coin(274, 214, money(DAVE), 26, fs=13)),
    fade(t_court, rect(14, 246, 332, 40, P, 8, LIME) + txt(180, 271, "forced move: list unchanged too", 13, LW, weight=600)),
])

# ---------- write ----------
for name, body in figs.items():
    body = "\n".join(l for l in body.split("\n") if l)
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as fh:
        fh.write(body + "\n")
print(len(figs), "figures written")
