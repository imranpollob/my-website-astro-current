"""Generate the bc-solana short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-solana/figures.py src/components/shorts/figures/bc-solana
Every account list, round, hash and limit comes from sims/*.out, which scripts/lang/check.py compares
with real runs. Animation timings come from the narration's word timings in
public/shorts/bc-solana/audio/manifest.json; without it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-solana"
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
def read(name):
    return open(os.path.join(HERE, "sims", name + ".out")).read().split("\n")


def find(lines, pattern):
    out = [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]
    assert out, pattern
    return out


WALK, HOT, RULES, LOOK, CLOCK = read("walk"), read("hot"), read("rules"), read("lookahead"), read("clock")
(CORE_N, TXS, SERIAL, PAR), = [tuple(map(int, x)) for x in find(WALK, r"cores (\d+) transactions (\d+) serial_rounds (\d+) parallel_rounds (\d+)")]
ROUND = {int(i): v.split() for i, v in find(WALK, r"round (\d+): (.+)")}
(BUYERS, HOT_ROUNDS, IDLE), = [(int(a), int(b), int(c)) for a, b, c in
                               find(HOT, r"one_account buyers (\d+) cores \d+ rounds (\d+) busy_cores \d+ idle_cores (\d+)")]
(BIG_CORES, BIG_ROUNDS), = [(int(a), int(b)) for a, b in find(HOT, r"one_account cores (\d+) rounds (\d+)")]
(TILL_ROUNDS, PER_ROUND), = [(int(a), [int(x) for x in b.split()]) for a, b in
                             find(HOT, r"four_tills buyers \d+ tills \d+ rounds (\d+) per_round (.+)")]
TILLS = [int(x) for x in find(HOT, r"tills (\d+ \d+ \d+ \d+) total \d+")[0][0].split()]
(START_M, PAY), = [(int(a), int(b)) for a, b in find(RULES, r"start mallory (\d+) pay (\d+)")]
(HONEST_SHOP, HONEST_M), = [(int(a), int(b)) for a, b in find(RULES, r"honest ok shop (\d+) mallory (\d+)")]
(LIE_SHOP, LIE_M, FEE), = [tuple(map(int, x)) for x in find(RULES, r"read_only_lie failed shop (\d+) mallory (\d+) fee_taken (\d+)")]
BEFORE, AFTER = find(LOOK, r"before (.+)")[0][0].split(), find(LOOK, r"after (.+)")[0][0].split()
TICKS = [(int(n), h) for n, h, _ in find(CLOCK, r"step (\d+) ([0-9a-f]{4}) (.+)")]
STAMPS = {int(n): e for n, _, e in find(CLOCK, r"step (\d+) ([0-9a-f]{4}) (.+)") if e != "-"}
(BLOCK_CU, ACC_CU, ACC_PCT), = [tuple(map(int, x)) for x in find(read("limits"), r"block_cu (\d+) account_cu (\d+) account_percent (\d+)")]
(HW_CORES, HW_THREADS, HW_RAM, HW_GBIT), = [tuple(map(int, x)) for x in
                                            find(read("hardware"), r"cores (\d+) threads (\d+) ram_gb (\d+) staked_gbit (\d+)")]

assert (START_M, PAY) == (10, 2) and HONEST_M == START_M - FEE - PAY and HONEST_SHOP == PAY
assert (CORE_N, TXS, SERIAL, PAR) == (4, 6, 6, 2)
assert ROUND == {1: ["alice-bob", "carol-shop", "loan-one", "loan-two"], 2: ["bob-carol", "new-price"]}
assert (BUYERS, HOT_ROUNDS, IDLE, BIG_CORES, BIG_ROUNDS) == (6, 6, 3, 64, 6)
assert (TILL_ROUNDS, PER_ROUND, TILLS) == (2, [4, 2], [2, 2, 1, 1])
assert (HONEST_M, LIE_SHOP, LIE_M, FEE) == (7, 0, START_M - 1, 1)
assert BEFORE == ["payout", "note", "bob"] and AFTER == ["payout", "note", "carol"]
assert len(TICKS) == 8 and sorted(STAMPS) == [3, 6]
assert ACC_PCT == 40 and ACC_CU * 100 == BLOCK_CU * ACC_PCT


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def travel(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:g}px;--dy:{dy:g}px"))


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", code=False, weight=None):
    c = ' class="code"' if code else ""
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text{c} x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def head_pts(x, y, way):
    return dict(r=f"M{x - 8:g} {y - 6:g} L{x:g} {y:g} L{x - 8:g} {y + 6:g}", l=f"M{x + 8:g} {y - 6:g} L{x:g} {y:g} L{x + 8:g} {y + 6:g}",
                d=f"M{x - 6:g} {y - 8:g} L{x:g} {y:g} L{x + 6:g} {y - 8:g}", u=f"M{x - 6:g} {y + 8:g} L{x:g} {y:g} L{x + 6:g} {y + 8:g}")[way]


def arrow(path, head, d, color=LW, w=2.5):
    a = f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    return drawn(path, d, color, w) + g("fade", d + 0.45, f'<path d="{head_pts(*head)}" {a}/>')


def cap(s, d, y=282, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def person(x, y, color=LW):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="8" fill="{color}"/>'
            f'<path d="M{x - 13:g} {y + 26:g} q0 -18 13 -18 q13 0 13 18 z" fill="{color}"/>')


def box(x, y, w, h, s, fill=P, stroke=LW, ink=LW, fs=13, code=False):
    return rect(x, y, w, h, fill, 8, stroke) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, code=code, weight=600)


def chip(x, y, w, s, kind="tx", fs=13, h=28):
    """A transaction (lime-white), or an account that is written (lime) or only read (outlined)."""
    fill, ink, stroke = {"tx": (LW, G, None), "write": (LIME, G, None), "read": (P, LW, MUT),
                         "bad": (CORAL, INK, None), "off": (MID, MUT, None), "panel": (P, LW, LW)}[kind]
    return rect(x, y, w, h, fill, 7, stroke, 1.6) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def tick(x, y, color=LIME):
    return f'<path d="M{x - 7:g} {y:g} l5 6 l10 -12" fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'


def cross(x, y, color=CORAL, r=7):
    return f'<path d="M{x - r:g} {y - r:g} L{x + r:g} {y + r:g} M{x + r:g} {y - r:g} L{x - r:g} {y + r:g}" stroke="{color}" stroke-width="3.5" stroke-linecap="round"/>'


def lane(y, n, x=8, w=344, h=36, busy=True):
    """A core's lane, labelled at the left."""
    return rect(x, y, w, h, P, 9, None if busy else MID) + txt(x + 30, y + h / 2 + 5, f"core {n}", 12, MUT)


LABEL = {"alice-bob": "Alice → Bob", "carol-shop": "Carol → shop", "loan-one": "loan check 1", "loan-two": "loan check 2",
         "bob-carol": "Bob → Carol", "new-price": "new price"}
LANE_Y = [48, 90, 132, 174]
figs = {}

# ---------- cover ----------
cover = [txt(180, 30, "each one lists its accounts", 14, MUT)]
for i, name in enumerate(ROUND[1]):
    y = LANE_Y[i]
    cover.append(lane(y, i + 1))
    cover.append(travel(0.1, 0.4 + 0.15 * i, -120 - 20 * i, 0, chip(84 + 26 * (i % 2), y + 4, 140, LABEL[name])))
    cover.append(g("fade", 1.3 + 0.15 * i, tick(326, y + 18)))
cover.append(cap("No shared writes: they run together.", 2.1, y=246))
figs["Cover"] = "".join(cover)

# ---------- 2 the puzzle: one queue, idle cores ----------
t_alice, t_carol, t_cores, t_wait, t_must = (T(2, "Alice pays", 0.3), T(2, "Carol pays", 1.6), T(2, "four cores", 3.4),
                                              T(2, "Carol waits", 6), T(2, "Must she", 7.5))
two = [g("fade", 0.2, txt(70, 24, "waiting", 13, MUT) + txt(264, 24, "four cores", 13, MUT))]
for i in range(4):
    two.append(g("fade", 0.3 + 0.1 * i, rect(186, 36 + 50 * i, 158, 40, P, 9, MID) + txt(204, 61 + 50 * i, str(i + 1), 13, MUT)))
for i in range(1, 4):
    two.append(g("pop", t_cores + 0.3 * i, txt(274, 61 + 50 * i, "idle", 13, CORAL, weight=600)))
two.append(travel(t_alice, t_cores, -206, 46, chip(222, 42, 112, "Alice → Bob")))
two.append(g("up", t_carol, chip(14, 130, 112, "Carol → shop")))
two.append(g("fade", t_wait, txt(70, 180, "waits", 14, CORAL, weight=600)))
two.append(arrow("M132 144 C158 144 160 106 180 106", (182, 106, "r"), t_must, CORAL, 2.5))
two.append(g("pop", t_must + 0.4, txt(146, 172, "why wait?", 14, LIME, weight=600)))
two.append(cap("Neither touches the other's money.", t_wait + 0.6, y=276))
figs["TwoQueued"] = "".join(two)

# ---------- 4 Ethereum cannot look ahead ----------
t_call, t_note, t_change, t_nobody, t_run, t_one = (T(4, "a call", 0.5), T(4, "reads a note", 3), T(4, "change that note", 6),
                                                     T(4, "nobody knows", 8), T(4, "until it runs", 9.5), T(4, "one by one", 11.5))
look = [g("up", t_call, box(14, 24, 130, 52, "payout contract", P, LW, LW, 14)),
        g("fade", t_note, box(218, 24, 128, 52, "", LW, None, G) + txt(282, 45, "note", 12, G)),
        g("fade", t_note, g("out", t_change + 0.2, txt(282, 66, "pay " + BEFORE[2], 15, G, weight=600))),
        g("fade", t_change + 0.5, txt(282, 66, "pay " + AFTER[2], 15, G, weight=600)),
        arrow("M148 50 H210", (214, 50, "r"), t_note, LIME),
        travel(t_change - 0.3, t_change, 0, -20, chip(230, 88, 104, "earlier tx", "bad")),
        g("fade", t_note + 0.3, txt(180, 140, "accounts it will touch", 13, MUT))]
t_step = T(4, "taking one", 1.5)
steps = txt(180, 130, "the EVM, one instruction at a time", 14, MUT)
look.append(during(0.3, t_call - 0.1, steps))
for i, op in enumerate(["PUSH", "PUSH", "ADD"]):
    look.append(during(t_step + 0.45 * i, t_call - 0.1, chip(66 + 80 * i, 148, 68, op, "panel")))
t_where = T(4, "choose where", 1.5)
targets = "".join(f'<path d="M148 50 L214 {y}" stroke="{MUT}" stroke-width="2.2" stroke-dasharray="6 5" fill="none"/>'
                  + chip(220, y - 14, 100, name, "panel") for y, name in [(26, "Bob?"), (74, "Carol?")])
look.append(during(t_where, t_note - 0.1, targets))
for i, name in enumerate(BEFORE[:2]):
    look.append(g("pop", t_note + 0.2 * i, chip(30 + 108 * i, 152, 94, name, "read")))
look.append(g("fade", t_call, g("out", t_nobody, chip(246, 152, 84, "?", "off"))))
look.append(g("fade", t_nobody, chip(246, 152, 84, "?", "bad", 16)))
look.append(g("pop", t_run, txt(288, 200, f"{BEFORE[2]} or {AFTER[2]}?", 13, CORAL, weight=600)))
for i in range(3):
    look.append(g("fade", t_one + 0.45 * i, chip(52 + 92 * i, 218, 72, f"tx {i + 1}", "panel")))
    if i:
        look.append(g("fade", t_one + 0.45 * i - 0.2, f'<path d="{head_pts(52 + 92 * i - 5, 232, "r")}" fill="none" stroke="{MUT}" stroke-width="2.2" stroke-linecap="round"/>'))
look.append(cap("One call at a time.", t_one + 1.3, y=280))
figs["LookAhead"] = "".join(look)

# ---------- 5 Solana asks for the list ----------
t_nine, t_data, t_code, t_every, t_before, t_change, t_read = (T(5, "Part nine", 0.4), T(5, "all its data", 2.5), T(5, "program code", 4),
                                                             T(5, "Every transaction", 5), T(5, "before anything", 7),
                                                             T(5, "to be changed", 9), T(5, "only to be read", 10.5))
rows = [("alice", "Alice's account", True), ("bob", "Bob's account", True), ("program", "transfer program", False)]
first = [g("fade", t_nine, txt(180, 24, "everything is an account", 13, MUT)),
         g("pop", t_data, chip(46, 34, 108, "data: balances", "panel")),
         g("pop", t_code, chip(206, 34, 108, "program code", "panel")),
         g("up", t_every - 0.2, rect(40, 76, 280, 168, P, 14, LW, 2) + txt(180, 100, "Alice → Bob", 16, LW, weight=600)
           + f'<path d="M56 112 H304" stroke="{MID}" stroke-width="2"/>')]
for i, (key, label, writable) in enumerate(rows):
    y = 122 + 38 * i
    first.append(g("up", t_every + 0.35 * i, txt(56, y + 19, label, 13, LW, "start")))
    when = t_change if writable else t_read
    first.append(g("pop", when + 0.2 * i if writable else when, chip(220, y, 84, "change" if writable else "read", "write" if writable else "read", 13, 26)))
first.append(cap("Listed before anything runs.", t_before, y=276))
figs["ListFirst"] = "".join(first)

# ---------- 6 the list is a rule ----------
t_only, t_may, t_mal, t_beside, t_try, t_fail, t_fee = (T(6, "only use", 0.6), T(6, "may only change", 2.5), T(6, "Mallory marks", 4.5),
                                                       T(6, "run beside", 6.5), T(6, "tries to pay", 8.5), T(6, "It fails", 10),
                                                       T(6, "fee is still", 11.5))
rule = [g("fade", t_only, txt(90, 24, "Mallory's list", 13, MUT)),
        g("up", t_only, rect(14, 36, 156, 88, P, 10, LW) + txt(26, 63, "mallory", 13, LW, "start") + txt(26, 101, "shop", 13, LW, "start")),
        g("pop", t_may, chip(90, 46, 70, "change", "write", 12, 24)),
        g("pop", t_mal + 0.3, chip(90, 84, 70, "read", "read", 12, 24)),
        g("fade", t_beside, txt(264, 24, "shop's balance", 13, MUT) + box(214, 36, 100, 48, str(LIE_SHOP), P, LW, LW, 20)),
        g("fade", t_beside, txt(180, 156, "program tries: pay the shop", 14, LW)),
        g("fade", t_try, rect(120, 168, 120, 34, LW, 8) + txt(180, 190, f"pay {PAY}", 14, G, weight=600)),
        arrow("M244 185 C290 185 278 130 268 96", (268, 92, "u"), t_try, CORAL, 3),
        g("pop", t_fail, f'<circle cx="264" cy="122" r="17" fill="{P}" stroke="{CORAL}" stroke-width="2.5"/>' + cross(264, 122)),
        g("fade", t_fail + 0.2, txt(180, 228, "the whole transaction fails", 14, CORAL, weight=600)),
        g("fade", t_fee, txt(56, 182, "Mallory's coins", 12, MUT) + txt(30, 207, str(START_M), 18, MUT, weight=600)
          + f'<path d="M46 201 h16 m-6 -5 l6 5 l-6 5" stroke="{MUT}" stroke-width="2" fill="none"/>' + txt(80, 207, str(LIE_M), 18, CORAL, weight=600)),
        cap("Lying about the list only costs you.", t_fee + 0.5, y=276)]
figs["ListRule"] = "".join(rule)

# ---------- 7 reads share, writes are alone ----------
t_coll, t_paint, t_many, t_rest, t_wait, t_none = (T(7, "Two transactions", 0.5), T(7, "painting in a", 3), T(7, "Many people", 5),
                                                 T(7, "a restorer", 6.5), T(7, "everyone else", 8), T(7, "No collision", 9.5))


def pair(y, left, lk, right, rk, t, ok):
    out = [g("up", t, chip(14, y, 96, left, lk) + chip(250, y, 96, right, rk)),
           g("fade", t, rect(138, y - 3, 84, 34, P, 8, MUT) + txt(180, y + 19, "account", 13, LW)),
           drawn(f"M112 {y + 14} H134", t + 0.25, MUT), drawn(f"M248 {y + 14} H226", t + 0.25, MUT)]
    out.append(g("pop", t + 0.5, f'<circle cx="180" cy="{y + 44}" r="13" fill="{P}" stroke="{LIME if ok else CORAL}" stroke-width="2"/>'
                 + (tick(180, y + 44) if ok else cross(180, y + 44, r=5))))
    return "".join(out)


rw = [g("fade", t_paint, rect(150, 8, 60, 42, LW, 4) + f'<path d="M156 44 l14 -18 l10 11 l8 -9 l16 16 z" fill="{G}"/><circle cx="196" cy="18" r="4" fill="{G}"/>'),
      pair(64, "write", "write", "read", "read", t_coll, False),
      pair(130, "read", "read", "read", "read", t_many, True),
      g("fade", t_rest, f'<rect x="146" y="4" width="68" height="50" rx="7" fill="none" stroke="{CORAL}" stroke-width="3"/>' + txt(264, 34, "repainting", 13, CORAL, weight=600)),
      pair(196, "write", "write", "write", "write", t_wait, False),
      cap("One writer means no one else.", t_none, y=282)]
figs["ReadWrite"] = "".join(rw)

# ---------- 8 and 9 the walk ----------
t_here, t_cores, t_ab, t_cs, t_loans, t_none = (T(8, "six waiting", 0.3), T(8, "four cores", 1.6), T(8, "Alice pays", 3.5),
                                             T(8, "Carol pays", 4.8), T(8, "Two loan", 6.3), T(8, "None of", 9))
slots = {"alice-bob": (12, 26), "carol-shop": (124, 26), "loan-one": (236, 26), "loan-two": (12, 60),
         "bob-carol": (124, 60), "new-price": (236, 60)}
accts = {"alice-bob": "changes Alice, Bob", "carol-shop": "changes Carol, shop", "loan-one": "reads price", "loan-two": "reads price"}
run = [g("fade", t_here - 0.2, txt(180, 18, "waiting", 13, MUT))]
for i in range(4):
    run.append(g("fade", t_cores + 0.15 * i, lane(104 + 40 * i, i + 1, h=34)))
whens = {"alice-bob": t_ab, "carol-shop": t_cs, "loan-one": t_loans, "loan-two": t_loans + 0.5}
for i, name in enumerate(ROUND[1]):
    sx, sy = slots[name]
    x, y = 72, 107 + 40 * i
    run.append(g("fade", t_here + 0.15 * i, g("out", whens[name], chip(sx, sy, 100, LABEL[name], "tx", 12))))
    run.append(g("fade", whens[name], g("move", whens[name], chip(x, y, 108, LABEL[name], "tx", 12), f";--dx:{sx - x}px;--dy:{sy - y}px")))
    run.append(g("fade", whens[name] + 0.4, txt(196, y + 19, accts[name], 13, LW, "start")))
for i, name in enumerate(ROUND[2]):
    sx, sy = slots[name]
    run.append(g("fade", t_here + 0.6 + 0.15 * i, chip(sx, sy, 100, LABEL[name], "tx", 12)))
run.append(cap("Round 1: four cores, four at once.", t_none, y=284))
figs["FourRun"] = "".join(run)

t_bob, t_busy, t_new, t_loans, t_both, t_six = (T(9, "Bob paying", 0.3), T(9, "are busy", 2.5), T(9, "A new price", 3.5),
                                              T(9, "loan checks read", 5.5), T(9, "Both wait", 7), T(9, "Six transactions", 8.5))
walk2 = [g("fade", 0.2, txt(90, 22, "round 1", 14, LW, weight=600)), g("fade", 0.2, txt(270, 22, "round 2", 14, LW, weight=600)),
         g("fade", 0.2, rect(8, 30, 164, 176, P, 12)), g("fade", 0.2, rect(188, 30, 164, 176, P, 12, MID))]
for i, name in enumerate(ROUND[1]):
    walk2.append(g("fade", 0.3 + 0.08 * i, chip(30, 40 + 40 * i, 120, LABEL[name], "off", 13, 30)))
# highlight what the waiting ones collide with: Alice→Bob and Carol→shop, then the two loan checks
for i, (name, t) in enumerate([("alice-bob", t_busy - 0.5), ("carol-shop", t_busy - 0.2), ("loan-one", t_loans), ("loan-two", t_loans + 0.3)]):
    walk2.append(during(t, t_both + 0.9, rect(28, 38 + 40 * i, 124, 34, "none", 9, CORAL, 2.5)))
# waiting: first below, then moving into round 2
for name, x, y, t_show, t_move, row_y in [("bob-carol", 40, 220, t_bob, t_both, 40), ("new-price", 200, 220, t_new, t_both + 0.35, 80)]:
    tx_, ty = 210, row_y
    walk2.append(g("fade", t_show, g("move", t_move, chip(tx_, ty, 120, LABEL[name], "tx", 13, 30), f";--dx:{x - tx_}px;--dy:{y - ty}px")))
walk2.append(during(t_busy, t_both, txt(100, 266, "Bob and Carol busy", 13, CORAL, weight=600)))
walk2.append(during(t_loans, t_both, txt(262, 266, "price being read", 13, CORAL, weight=600)))
walk2.append(g("pop", t_six, txt(180, 250, f"{PAR} rounds, not {SERIAL}", 20, LIME, weight=600)))
figs["TwoWait"] = "".join(walk2)

# ---------- 10 the hot account ----------
t_six, t_each, t_go, t_rounds, t_idle, t_more = (T(10, "six buyers", 0.3), T(10, "Each payment", 2.2), T(10, "one at a time", 3.6),
                                               T(10, "Six rounds", 5), T(10, "three cores", 6), T(10, "Even sixty", 7.5))
hot = [g("fade", 0.2, box(262, 14, 84, 40, "shop", LIME, None, G, 15))]
for i in range(4):
    hot.append(g("fade", 0.3, lane(68 + 42 * i, i + 1, h=34, busy=i == 0)))
for i in range(BUYERS):
    x = 76 + 45 * i
    hot.append(g("fade", t_six + 0.15 * i, g("out", t_go + 0.5 * i, chip(8 + 40 * i, 20, 34, f"B{i + 1}", "tx", 12, 28))))
    hot.append(g("fade", t_go + 0.5 * i, g("drop", t_go + 0.5 * i, chip(x, 71, 36, f"B{i + 1}", "tx", 12, 28))))
    hot.append(g("fade", t_go + 0.5 * i, txt(x + 18, 249, str(i + 1), 13, MUT)))
hot.append(during(t_each, t_go, txt(127, 62, "each one changes the shop", 13, CORAL, weight=600)))
for i in range(1, 4):
    hot.append(g("pop", t_idle + 0.2 * i, txt(214, 90 + 42 * i, "idle", 14, CORAL, weight=600)))
hot.append(g("fade", t_go, txt(40, 249, "round", 12, MUT)))
hot.append(g("fade", t_rounds, txt(180, 270, f"{HOT_ROUNDS} rounds, one core busy", 14, LW, weight=600)))
hot.append(cap(f"{BIG_CORES} cores? Still {BIG_ROUNDS} rounds.", t_more, y=291, color=CORAL))
figs["HotShop"] = "".join(hot)

# ---------- 11 split into four tills ----------
t_four, t_own, t_spread, t_two, t_catch, t_all = (T(11, "four tills", 0.4), T(11, "own account", 1.5), T(11, "Buyers spread", 2.7),
                                                T(11, "two rounds", 4.2), T(11, "The catch", 5.6), T(11, "all four", 7))
tills = [g("fade", 0.2, txt(180, 22, "one shop, four accounts", 13, MUT))]
for k in range(4):
    x = 10 + 88 * k
    tills.append(g("up", t_four + 0.15 * k, box(x, 130, 76, 46, f"till {k + 1}", P, LIME, LW, 14)))
    tills.append(g("fade", t_own + 0.15 * k, txt(x + 38, 194, "changed", 12, MUT)))
for i in range(BUYERS):
    k, r = i % 4, i // 4
    x, y = 22 + 88 * k, 90 if r == 0 else 204
    sx, sy = 16 + 58 * i, 40
    tills.append(g("fade", t_four, g("out", t_spread + 0.9 * r, chip(sx, sy, 50, f"B{i + 1}", "tx", 13))))
    tills.append(g("fade", t_spread + 0.9 * r, g("move", t_spread + 0.9 * r, chip(x, y, 52, f"B{i + 1}", "tx", 13), f";--dx:{sx - x}px;--dy:{sy - y}px")))
tills.append(g("pop", t_two, txt(180, 62, f"{TILL_ROUNDS} rounds", 20, LIME, weight=600)))
for k, v in enumerate(TILLS):
    tills.append(g("pop", t_catch + 0.15 * k, txt(48 + 88 * k, 250, str(v), 18, LW, weight=600)))
    if k:
        tills.append(g("fade", t_catch + 0.15 * k, txt(4 + 88 * k, 250, "+", 16, MUT)))
tills.append(g("pop", t_all, txt(344, 252, f"= {sum(TILLS)}", 17, LIME, weight=600)))
tills.append(cap("Total: read every till.", t_all + 0.3, y=282))
figs["FourTills"] = "".join(tills)

# ---------- 12 the block cap ----------
t_budget, t_one, t_most, t_rest, t_busy = (T(12, "work budget", 0.5), T(12, "one account", 3.5), T(12, "forty percent", 5),
                                         T(12, "The rest", 7), T(12, "cannot fill", 9.5))
W, X = 320, 20
hot_w = W * ACC_PCT / 100
cap_fig = [g("fade", t_budget, txt(180, 40, "one block's compute budget", 14, LW, weight=600) + rect(X, 90, W, 60, P, 10, LW)),
           g("fade", t_budget, txt(X, 80, "0", 12, MUT, "start") + txt(X + W, 80, f"{BLOCK_CU // 1000000}M units", 12, MUT, "end")),
           g("fade", t_one, g("grow", t_one, rect(X + 3, 93, hot_w - 4, 54, CORAL, 7))),
           g("fade", t_one + 0.8, txt(X + hot_w / 2, 126, "one account", 14, INK, weight=600)),
           g("fade", t_most, f'<path d="M{X + hot_w:g} 76 V168" stroke="{LW}" stroke-width="3" stroke-dasharray="6 4"/>'
             + txt(X + hot_w, 188, f"cap {ACC_PCT}%", 16, CORAL, weight=600) + txt(X + hot_w, 208, f"{ACC_CU // 1000000}M units", 13, MUT)),
           g("fade", t_rest, g("grow", t_rest, rect(X + hot_w + 3, 93, W - hot_w - 6, 54, LIME, 7))),
           g("fade", t_rest + 0.8, txt(X + hot_w + (W - hot_w) / 2, 126, "other accounts", 14, G, weight=600)),
           cap("A busy market cannot take it all.", t_busy, y=258)]
figs["BlockCap"] = "".join(cap_fig)

# ---------- 13 a busy program is not a busy account ----------
t_many, t_same, t_read, t_coll, t_give = (T(13, "Many users", 0.3), T(13, "same program", 1.6), T(13, "only read", 3.5),
                                        T(13, "They collide", 5.5), T(13, "gives each", 7.5))
busy = [g("up", t_same - 0.4, box(120, 92, 120, 46, "program", P, LIME, LW, 15))]
for i in range(4):
    x = 16 + 88 * i
    busy.append(g("fade", t_many + 0.12 * i, person(x + 32, 22)))
    busy.append(drawn(f"M{x + 32} 54 L{160 + 13 * i} 88", t_same + 0.1 * i, MUT, 2))
    busy.append(g("up", t_give + 0.15 * i, box(x, 198, 72, 40, f"user {i + 1}", P, LW, LW, 13)))
    busy.append(drawn(f"M{160 + 13 * i} 140 L{x + 36} 194", t_give + 0.3 + 0.15 * i, LIME, 2.5))
busy.append(g("pop", t_read, chip(250, 101, 94, "only read", "read", 12, 26)))
busy.append(during(t_coll, t_give, txt(180, 262, "collide only where two write", 14, CORAL, weight=600)))
busy.append(g("fade", t_give + 0.5, txt(180, 258, "each writes its own account", 13, MUT)))
busy.append(cap("Same program, no queue.", t_give + 1.0, y=282))
figs["BusyProgram"] = "".join(busy)

# ---------- 14 a clock made of hashes ----------
t_clock, t_feed, t_order, t_mix, t_place, t_side = (T(14, "had a clock", 0.8), T(14, "Each hash", 3), T(14, "in order", 5),
                                                   T(14, "Mix in", 6.5), T(14, "place in time", 8), T(14, "side by side", 10))
hc = [g("fade", t_clock, txt(180, 22, "Proof of History", 16, LW, weight=600))]
for i, (n, h) in enumerate(TICKS):
    row, col = i // 4, i % 4
    x, y = 14 + 88 * col, 70 + 100 * row
    t = t_feed + 0.3 * i
    hc.append(g("fade", t, rect(x, y, 68, 34, LW, 7) + txt(x + 34, y + 22, h, 13, G, code=True, weight=600) + txt(x + 34, y - 6, f"hash {n}", 12, MUT)))
    if col:
        hc.append(g("fade", t, f'<path d="M{x - 18} {y + 17} h14 m-6 -5 l6 5 l-6 5" stroke="{LIME}" stroke-width="2.5" fill="none" stroke-linecap="round"/>'))
    if n in STAMPS:
        t_ev = t_mix + (0 if n == 3 else 0.6)
        hc.append(g("drop", t_ev, g("fade", t_ev, chip(x - 22, y + 40, 112, STAMPS[n].replace(" pays ", " → "), "write", 12, 24))))
for row in range(2):
    y = 68 + 100 * row
    for col in range(2):
        x = 10 + 176 * col
        hc.append(g("fade", t_side + 0.05 * (row * 2 + col), rect(x, y, 164, 40, "none", 9, LIME, 2)))
hc.append(cap("Built in order, checked in parallel.", t_side + 0.4, y=276))
figs["HashClock"] = "".join(hc)

# ---------- 15 the clock stepped back ----------
t_oct, t_alp, t_poh, t_same = (T(15, "October", 0.4), T(15, "Alpenglow changed", 3), T(15, "Proof of History", 5.5), T(15, "Account lists", 7.5))
ret = [g("fade", 0.2, f'<path d="M24 86 H336" stroke="{MID}" stroke-width="4" stroke-linecap="round"/>'),
       g("pop", t_oct, f'<circle cx="180" cy="86" r="9" fill="{LIME}"/>' + txt(180, 62, "October 2026", 14, LW, weight=600)),
       g("fade", t_alp, txt(262, 116, "Alpenglow", 16, LIME, weight=600)),
       g("fade", 0.3, txt(92, 40, "paced by PoH", 13, MUT)),
       g("fade", t_alp + 0.4, txt(268, 40, "paced by votes", 13, LW))]
for i in range(3):
    ret.append(g("fade", 0.4 + 0.2 * i, chip(30 + 44 * i, 74, 30, "•", "panel", 14, 24)))
    ret.append(g("fade", t_alp + 0.3 * i, chip(204 + 44 * i, 74, 30, "✓", "write", 14, 24)))
ret.append(g("fade", 0.3, g("gone", t_poh, box(30, 136, 130, 46, "hash clock", LW, None, G, 14))))
ret.append(g("pop", t_poh + 0.3, txt(95, 204, "no longer paces", 13, CORAL, weight=600)))
ret.append(g("up", t_same - 0.2, box(196, 136, 150, 46, "account lists", P, LIME, LW, 14)))
ret.append(g("up", t_same + 0.4, box(196, 190, 150, 46, "parallel lanes", P, LIME, LW, 14)))
ret.append(g("pop", t_same + 1.0, txt(271, 262, "unchanged ✓", 15, LIME, weight=600)))
figs["ClockRetired"] = "".join(ret)

# ---------- 16 big machines ----------
t_twenty, t_more, t_cores, t_mem, t_fewer = (T(16, "Part twenty", 0.3), T(16, "more speed", 1.5), T(16, "twelve cores", 5),
                                           T(16, "two hundred fifty", 7), T(16, "Fewer people", 9.5))
big = [g("fade", t_more, txt(180, 22, "a Solana validator, at least", 14, MUT)),
       g("up", t_more + 0.2, rect(14, 34, 332, 132, P, 14, LW))]
big.append(during(t_more + 0.6, t_cores - 0.3, txt(180, 92, "more transactions per second", 15, LW, weight=600)
                  + txt(180, 122, "more work for every computer", 15, CORAL, weight=600)))
for i in range(HW_CORES):
    x, y = 30 + 34 * (i % 6), 48 + 32 * (i // 6)
    big.append(g("pop", t_cores + 0.08 * i, rect(x, y, 26, 24, LIME, 5)))
big.append(g("fade", t_cores + 0.9, txt(290, 70, f"{HW_CORES} cores", 15, LW, weight=600) + txt(290, 90, f"{HW_THREADS} threads", 13, MUT)))
big.append(g("fade", t_mem, txt(30, 134, "memory", 13, MUT, "start") + rect(92, 122, 150, 16, MID, 8)))
big.append(g("fade", t_mem, g("grow", t_mem + 0.1, rect(92, 122, 150, 16, LIME, 8))))
big.append(g("fade", t_mem + 0.6, txt(290, 136, f"{HW_RAM} GB", 17, LW, weight=600)))
for i in range(5):
    x = 70 + 55 * i
    body = person(x, 190)
    big.append(g("fade", t_more + 0.3, body))
    if i in (0, 2, 4):
        big.append(g("fade", t_fewer + 0.2 * i, rect(x - 17, 178, 34, 42, G, 4) + person(x, 190, MID)))
big.append(cap("Fewer can afford to check.", t_fewer + 0.9, y=262, color=CORAL))
figs["BigMachines"] = "".join(big)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
