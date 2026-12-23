"""Generate the bc-proof-of-stake short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/bc-proof-of-stake/figures.py src/components/shorts/figures/bc-proof-of-stake
Every count, share, penalty and protocol constant comes from sims/*.out, which scripts/lang/check.py
compares with real runs. Animation timings come from the narration's word timings in
public/shorts/bc-proof-of-stake/audio/manifest.json; without it, placeholder times are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "bc-proof-of-stake"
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


CON, PRO, REW, SLA, HIS = (read(f"{n}.out") for n in ("constants", "proposer", "rewards", "slashing", "history"))
SLOT_S = int(find(CON, r"slot seconds (\d+)")[0][0])
PER_EPOCH = int(find(CON, r"slots per epoch (\d+)")[0][0])
EPOCH_MIN = find(CON, r"epoch minutes ([\d.]+)")[0][0]
MIN_ETH, MAX_ETH = map(int, find(CON, r"stake min (\d+) max counted (\d+)")[0])
SLOTS = int(find(PRO, r"slots (\d+)")[0][0])
VALS = [(n, int(s), sh, int(e), int(got)) for n, s, sh, e, got in find(PRO, r"(V\d) stake (\d+) share (\S+) expected (\d+) got (\d+)")]
FIRST = find(PRO, r"first (.+)")[0][0].split()
PARTS = [(n, int(a), int(b)) for n, a, b in find(REW, r"(\w+) online ([+-]\d+) offline ([+-]\d+)") if n != "total"]
ON_T, OFF_T = map(int, find(REW, r"total online ([+-]\d+) offline ([+-]\d+)")[0])
SLOT_NO, BLK_A, BLK_B = find(SLA, r"evidence slot (\d+) blocks '([^']+)' '([^']+)' slashable yes")[0]
LOSS = [(n, float(pc)) for n, pc in find(SLA, r"slashed (\S+) first .* percent ([\d.]+)")]
MINER = find(HIS, r"miner power (\d+) splits (\d+) and (\d+)")[0]
SIGNER = find(HIS, r"validator stake (\d+) signs (\d+) and (\d+)")[0]
ENERGY = find(CON, r"energy cut percent ([\d.]+)")[0][0]
NET = int(find(SLA, r"network validators (\d+)")[0][0])
COM = read("committee.out")
N_VAL, N_SLOTS = map(int, find(COM, r"validators (\d+) slots (\d+)")[0])
SEATS = [[int(v[1:]) - 1 for v in c.split()] for _i, c in find(COM, r"slot (\d) committee (.+)")]
SHARED, REAL_LEN, FAKE_LEN = map(int, find(HIS, r"shared (\d+) real (\d+) fake (\d+)")[0])
CHECK = int(find(HIS, r"checkpoint r(\d+) real accepted yes fake accepted no")[0][0])
assert (N_VAL, N_SLOTS, len(SEATS)) == (16, 4, 4) and (SHARED, REAL_LEN, FAKE_LEN, CHECK) == (3, 11, 11, 9)
# spoken on the cards
assert (SLOT_S, PER_EPOCH, EPOCH_MIN, MIN_ETH) == (12, 32, "6.4", 32)
assert SLOTS == 3200 and [v[1] for v in VALS] == [128, 64, 32, 32] and [v[2] for v in VALS] == ["1/2", "1/4", "1/8", "1/8"]
assert VALS[0][4] == 1575 and FIRST[0] == "V1"
assert [n for n, _ in LOSS] == ["alone", "1%", "10%", "34%"] and LOSS[0][1] < 0.1 and LOSS[3][1] == 100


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


def rect(x, y, w, h, fill, rx=8, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def circle(x, y, r, fill, stroke=None, sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def bold(x, y, s, fs=14, fill=LW, anchor="middle"):
    return txt(x, y, s, fs, fill, anchor, weight=600)


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13):
    return rect(x, y, w, h, fill, 8, stroke) + bold(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 5"' if dash else ""
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def drawn(path, d, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arrow(x1, y1, x2, y2, d, color=LW, w=2.5):
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    a = (x2 - 9 * ux - 5 * uy, y2 - 9 * uy + 5 * ux)
    b = (x2 - 9 * ux + 5 * uy, y2 - 9 * uy - 5 * ux)
    head = line(f"M{a[0]:.1f} {a[1]:.1f} L{x2:g} {y2:g} L{b[0]:.1f} {b[1]:.1f}", color, w)
    return drawn(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", d, color, w) + g("fade", d + 0.45, head)


def cap(s, d, y=284, color=LIME, fs=15):
    return g("fade", d, bold(180, y, s, fs, color))


def disc(x, y, name, fill=LW, ink=G, r=21, edge=None):
    return circle(x, y, r, fill, edge, 3) + bold(x, y + 5, name, 14, ink)


def lock(x, y, color=LIME, s=1.0):
    return (line(f"M{x - 8 * s:g} {y:g} v{-8 * s:g} a{8 * s:g} {8 * s:g} 0 0 1 {16 * s:g} 0 v{8 * s:g}", color, 3.5 * s)
            + rect(x - 12 * s, y, 24 * s, 18 * s, color, 4) + circle(x, y + 9 * s, 2.8 * s, G))


def coin(x, y, r=11):
    return circle(x, y, r, LIME, G, 2) + bold(x, y + 4.5, "\u039e", 13, G)


def seal(x, y, color=CORAL):
    """A signature mark."""
    return circle(x, y, 10, color) + bold(x, y + 4.5, "\u270e", 13, INK if color == CORAL else G)


def rig(x, y):
    fans = "".join(circle(x + 22 + 38 * i, y + 30, 14, P, LW, 2) + line(f"M{x + 22 + 38 * i - 9} {y + 30}h18M{x + 22 + 38 * i} {y + 21}v18", LW, 2) for i in range(3))
    return rect(x, y, 120, 60, MID, 8, LW) + fans


def bolt(x, y):
    return f'<path d="M{x} {y} l-9 16 h7 l-4 14 l14 -19 h-7 l6 -11 z" fill="{CORAL}"/>'


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = "\n".join([
    g("fade", 0.2, rig(14, 100) + rig(14, 170)),
    g("fade", 0.9, rect(8, 92, 132, 146, G, 8).replace("/>", ' opacity="0.55"/>') + bold(74, 182, "\u2717", 62, CORAL)),
    g("fade", 0.3, txt(74, 262, "mining", 15, MUT)),
    arrow(150, 165, 192, 165, 1.0, LIME, 4),
    g("pop", 1.3, rect(204, 96, 146, 142, P, 16, LIME, 3)),
    g("pop", 1.7, lock(277, 122, LIME, 1.3)),
    "".join(g("pop", 2.0 + 0.12 * i, coin(232 + 30 * (i % 4), 176 + 28 * (i // 4), 13)) for i in range(8)),
    g("fade", 2.6, bold(277, 262, "stake", 16, LIME)),
    g("pop", 0.4, pill(70, 22, 220, 38, "proof of stake", P, LIME, LW, 18)),
])

# ---------- 2 the puzzle ----------
t_mal, t_turn, t_two, t_bob, t_car, t_cost, t_stop = (
    T(2, "Mallory runs", 0.3), T(2, "turn to add", 1.8), T(2, "signs two", 3.2), T(2, "pays Bob", 4.4),
    T(2, "other pays", 5.6), T(2, "costs almost", 7.6), T(2, "what stops", 9.4))


def signed(x, y, pay, color):
    return (rect(x, y, 134, 74, LW, 10, color, 3) + bold(x + 67, y + 24, f"slot {SLOT_NO}", 14, G)
            + bold(x + 67, y + 50, pay, 16, G) + seal(x + 122, y + 64, color))


figs["TwoBlocks"] = "\n".join([
    g("pop", 0.3, disc(180, 46, "V3", CORAL, INK, 30)),
    g("fade", t_mal + 0.3, bold(250, 44, "Mallory's", 14, CORAL, "start") + txt(250, 62, "validator", 13, CORAL, "start")),
    g("pop", t_turn, pill(16, 30, 96, 32, "my turn", P, LIME, LW, 14)),
    arrow(160, 74, 100, 104, t_two, CORAL), arrow(200, 74, 260, 104, t_two, CORAL),
    g("pop", t_bob, signed(20, 110, BLK_A, CORAL)),
    g("pop", t_car, signed(206, 110, BLK_B, CORAL)),
    g("fade", t_bob + 0.3, bold(87, 208, "to Bob", 14, LW)),
    g("fade", t_car + 0.3, bold(273, 208, "to Carol", 14, LW)),
    g("pop", t_cost, pill(74, 222, 212, 30, "mining cost: none", P, CORAL, CORAL, 14)),
    g("fade", t_stop, g("shake", t_stop, bold(180, 282, "What stops this?", 18, LIME))),
])

# ---------- 4 the switch ----------
t_miners, t_elec, t_sep, t_val, t_flat, t_energy = (
    T(4, "miners guessing", 0.4), T(4, "electricity", 1.6), T(4, "September", 3.6), T(4, "validators now", 5.6),
    T(4, "rented flat", 7.6), T(4, "Energy use", 9.6))
figs["DepositNotRig"] = "\n".join([
    g("gone", t_sep + 0.4, g("fade", 0.2, rig(20, 34)) + g("pop", t_elec, bolt(40, 8) + bolt(80, 8) + bolt(120, 8))),
    g("fade", 0.2, txt(80, 116, "miners", 14, MUT)),
    g("pop", t_sep, pill(30, 122, 100, 28, "Sept 2022", P, CORAL, CORAL, 14)),
    g("fade", t_val - 0.3, rect(210, 28, 130, 96, P, 14, LIME, 3)),
    g("fade", t_val - 0.3, txt(275, 144, "validators", 14, LIME)),
    g("pop", t_val + 0.2, lock(275, 52, LIME, 1.1)),
    "".join(move(t_val + 0.3 + 0.2 * i, t_val + 0.4 + 0.2 * i, -92 - 12 * i, -6, coin(238 + 25 * i, 100)) for i in range(4)),
    arrow(154, 76, 196, 76, t_val, LIME, 3),
    g("pop", t_flat, pill(86, 160, 188, 30, "a deposit at risk", P, LIME, LW, 14)),
    g("fade", t_energy - 0.2, bold(14, 222, "energy", 13, LW, "start") + txt(14, 256, "after", 13, MUT, "start") + txt(14, 236, "before", 13, MUT, "start")),
    g("fade", t_energy - 0.2, g("grow", t_energy - 0.2, rect(72, 225, 268, 13, CORAL, 4))),
    g("fade", t_energy + 0.9, rect(72, 245, 3, 13, LIME, 1) + bold(84, 256, f"{ENERGY}% lower", 14, LIME, "start")),
    cap("No more mining race.", t_energy + 1.5, y=288),
])

# ---------- 5 names are free ----------
t_need, t_six, t_weigh, t_split, t_four, t_same = (
    T(5, "at least thirty two", 0.5), T(5, "Part six", 2.6), T(5, "a vote weighs", 4.6), T(5, "split over", 7),
    T(5, "four names", 7.8), T(5, "same weight", 9.2))
QW = 68  # pixels for 32 ether
figs["NamesFree"] = "\n".join([
    g("pop", t_need, pill(60, 8, 240, 30, f"1 validator: at least {MIN_ETH} ETH", P, LIME, LW, 14)),
    g("fade", t_need + 0.4, txt(180, 56, f"counted: at most {MAX_ETH:,} ETH", 13, MUT)),
    g("fade", t_six, txt(180, 76, "a vote weighs its stake", 13, LIME)),
    g("fade", 0.3, bold(14, 106, "one name", 14, LW, "start") + rect(44, 114, 4 * QW, 34, P, 6, MID)),
    g("fade", t_weigh, g("grow", t_weigh, rect(44, 114, 4 * QW, 34, CORAL, 6))),
    g("fade", t_weigh + 0.8, bold(180, 136, f"Mallory: {VALS[0][1]} ETH", 14, INK)),
    g("fade", t_split - 0.2, bold(14, 184, "four names", 14, LW, "start")),
    "".join(move(t_four + 0.12 * i, t_four + 0.25 + 0.12 * i, 0, -78, rect(45 + QW * i, 192, QW - 2, 34, CORAL, 6) + bold(44 + QW * i + QW / 2, 214, "32", 14, INK)) for i in range(4)),
    g("pop", t_same, line("M44 236 v8 H316 v-8", LIME, 3) + bold(180, 264, f"same total weight: {VALS[0][1]} ETH", 15, LIME)),
    cap("More names add nothing.", t_same + 0.9, y=290),
])

# ---------- 6 the clock ----------
t_mine, t_clock, t_slot, t_one, t_epoch, t_six = (
    T(6, "Mining found", 0.3), T(6, "uses a clock", 2.4), T(6, "twelve seconds", 4.2), T(6, "one block", 5.8),
    T(6, "Thirty two slots", 7.2), T(6, "six minutes", 9.4))
items = [g("fade", t_mine, bold(14, 20, "mining: when luck strikes", 14, CORAL, "start")) + g("fade", t_mine, line("M14 54 H346", MID, 3))]
for i, x in enumerate([24, 46, 130, 232, 248, 322]):  # a toy, uneven on purpose
    items.append(g("pop", t_mine + 0.25 * i, rect(x - 10, 44, 20, 20, CORAL, 4)))
items.append(g("fade", t_clock, bold(14, 100, "stake: a fixed clock", 14, LIME, "start") + line("M14 134 H346", MID, 3)))
for i in range(6):
    x = 34 + 58 * i
    items.append(g("pop", t_clock + 0.18 * i, rect(x - 18, 118, 36, 32, P, 6, LIME) + bold(x, 139, f"{i + 1}", 13, LW)))
items.append(g("fade", t_slot, line("M34 158 v6 H92 v-6", LW, 2) + bold(63, 182, f"{SLOT_S} s", 14, LW)))
items.append(g("fade", t_one, txt(214, 182, "one chance for one block", 13, MUT)))
for i in range(PER_EPOCH):
    x, y = 24 + 20 * (i % 16), 196 + 20 * (i // 16)
    items.append(g("pop", t_epoch + 0.04 * i, rect(x, y, 16, 16, LIME, 3)))
items.append(g("fade", t_epoch + 0.6, bold(180, 252, f"{PER_EPOCH} slots = 1 epoch", 14, LW)))
items.append(cap(f"about {EPOCH_MIN} minutes", t_six, y=282))
figs["SlotClock"] = "\n".join(items)

# ---------- 7 the proposer draw ----------
t_for, t_pick, t_random, t_same, t_grows, t_raffle = (
    T(7, "every slot", 0.4), T(7, "is picked", 1.6), T(7, "looks random", 3.6), T(7, "same answer", 5),
    T(7, "grows with", 6.8), T(7, "raffle", 8.6))
items = [g("fade", 0.2, txt(180, 18, "proposer of each slot (toy)", 13, MUT))]
for i in range(6):
    x = 8 + 58 * i
    items.append(g("fade", 0.3, rect(x, 28, 54, 46, P, 8, MID) + txt(x + 27, 44, f"slot {i + 1}", 12, MUT)))
    items.append(g("pop", t_pick + 0.35 * i, bold(x + 27, 66, FIRST[i], 16, LIME)))
for k, (who, i) in enumerate((("node A", 0), ("node B", 1))):
    x = 14 + 176 * k
    items.append(g("pop", t_same + 0.25 * k, rect(x, 86, 156, 30, P, 8, LIME) + bold(x + 78, 106, f"{who}: {FIRST[0]} \u2713", 13, LW)))
for i, (n, stake, _s, _e, _got) in enumerate(VALS):
    y = 128 + 34 * i
    items.append(g("fade", 0.4, disc(24, y + 14, n, r=15) + txt(78, y + 19, f"{stake} ETH", 13, LW)))
    for k in range(stake // 32):
        x = 120 + 52 * k
        items.append(g("pop", t_grows + 0.1 * (i * 4 + k), rect(x, y + 3, 46, 23, LIME, 4) + txt(x + 23, y + 19, "ticket", 12, G)))
items.append(cap("more stake, more tickets", t_raffle + 0.4, y=286))
figs["Proposer"] = "\n".join(items)

# ---------- 8 the walk: many draws ----------
t_toy, t_v1, t_v2, t_v34, t_slots, t_drew, t_others = (
    T(8, "toy with four", 0.4), T(8, "V1 locked", 1.8), T(8, "V2 locked", 4.4), T(8, "V3 and V4", 5.8),
    T(8, "Over three thousand", 8), T(8, "V1 drew", 9.6), T(8, "others came", 13))
items = [g("fade", t_toy, bold(180, 18, f"{SLOTS:,} slots (toy)", 15, LIME))]
PX = 180 / 1600
for i, ((n, stake, share, exp, got), t_in) in enumerate(zip(VALS, (t_v1, t_v2, t_v34, t_v34 + 0.3))):
    y = 38 + 60 * i
    t_bar = t_drew if i == 0 else t_others + 0.25 * (i - 1)
    items.append(g("fade", t_toy + 0.1 * i, disc(24, y + 18, n, r=17)))
    items.append(g("fade", t_in, txt(52, y + 10, f"{stake} ETH, share {share}", 13, LW, "start")))
    items.append(g("fade", max(t_slots, t_in), rect(52, y + 18, exp * PX, 18, "none", 4, MUT, 2, True)))
    items.append(g("fade", t_bar, g("grow", t_bar, rect(52, y + 18, got * PX, 18, LIME, 4))))
    items.append(g("pop", t_bar + 0.9, bold(52 + max(got, exp) * PX + 10, y + 32, f"{got:,}", 15, LIME, "start")))
items.append(g("fade", t_slots + 0.3, rect(84, 274, 24, 14, "none", 3, MUT, 2, True) + txt(114, 286, "fair share", 13, MUT, "start")
               + rect(204, 274, 24, 14, LIME, 3) + txt(234, 286, "drawn", 13, MUT, "start")))
figs["DrawWalk"] = "\n".join(items)

# ---------- 9 the committee ----------
t_alone, t_com, t_rand, t_check, t_att, t_turn = (
    T(9, "not trusted", 0.4), T(9, "committee", 2.2), T(9, "at random", 4), T(9, "checks the block", 5.6),
    T(9, "attestation", 7.4), T(9, "one turn", 10))


def pool(k):
    return 42 + 39.4 * (k % 8), 202 + 38 * (k // 8)


def joined(s, j):
    return 34 + 86 * s + 34 * (j % 2), 104 + 34 * (j // 2)


def voter(x, y, k, fill=MID, ink=MUT):
    return circle(x, y, 14, fill, G, 2) + txt(x, y + 4.5, f"V{k + 1}", 12, ink)


items = [g("fade", 0.2, txt(180, 18, f"toy: {N_VAL} validators, {N_SLOTS} slots", 13, MUT))]
for s in range(4):
    x = 14 + 86 * s
    items.append(g("fade", t_alone + 0.1 * s, rect(x, 32, 74, 46, LW, 8) + bold(x + 37, 52, f"block {s + 1}", 13, G) + txt(x + 37, 70, f"slot {s + 1}", 12, G)))
for s in range(4):
    t_go = t_com if s == 0 else t_turn - 1.8 + 0.6 * s
    t_yes = t_check if s == 0 else t_go + 0.7
    for j, k in enumerate(SEATS[s]):
        x, y = joined(s, j)
        px, py = pool(k)
        items.append(g("fade", 0.3, g("move", t_go + 0.08 * j, voter(x, y, k, LW, G), f";--dx:{px - x:g}px;--dy:{py - y:g}px")))
        items.append(g("pop", t_yes + 0.12 * j, circle(x + 12, y - 11, 8, LIME, G) + bold(x + 12, y - 7, "\u2713", 12, G)))
items.append(g("pop", t_att, pill(98, 156, 164, 28, "attestation = vote", P, LIME, LW, 14)))
items.append(g("fade", t_rand, txt(180, 272, "each committee picked at random", 13, MUT)))
items.append(cap("one turn each, every epoch", t_turn + 0.8, y=292))
figs["Committee"] = "\n".join(items)

# ---------- 10 walk: one slot ----------
t_begin, t_v2, t_build, t_send, t_check, t_yes, t_next, t_weight, t_later = (
    T(10, "A slot begins", 0.3), T(10, "V2 is", 1.2), T(10, "builds a block", 2.4), T(10, "sends it", 3.6),
    T(10, "committee checks", 4.8), T(10, "signed yes", 6.2), T(10, "next block", 8), T(10, "weight", 9.4),
    T(10, "later part", 10.8))
VX = [70, 180, 290]
items = [
    g("fade", t_begin, pill(8, 8, 86, 28, f"slot {int(SLOT_NO) + 1}", P, MUT, LW, 14)),
    g("pop", t_v2, disc(180, 38, "V2", LIME, G, 24) + bold(214, 43, "proposer", 14, LIME, "start")),
    g("pop", t_build, rect(147, 78, 66, 36, LW, 8) + bold(180, 101, "block", 14, G) + seal(212, 80, LIME)),
    g("fade", 0.4, "".join(disc(x, 186, n, MID, MUT) for x, n in zip(VX, ("V1", "V3", "V4")))),
    g("fade", 0.4, txt(180, 224, "committee", 13, MUT)),
]
for i, (x, n) in enumerate(zip(VX, ("V1", "V3", "V4"))):
    items.append(move(t_send + 0.1 * i, t_send + 0.2 + 0.1 * i, 180 - x, -52, rect(x - 22, 141, 44, 20, LW, 4) + txt(x, 155.5, "block", 12, G)))
    items.append(g("pop", t_check + 0.2 * i, disc(x, 186, n, LIME, G)))
    items.append(move(t_yes + 0.2 * i, t_yes + 0.25 + 0.2 * i, 0, 26, circle(x + 30, 166, 10, LIME, G) + bold(x + 30, 171, "\u2713", 13, G)))
items += [
    arrow(180, 232, 180, 244, t_next - 0.3, LIME, 3),
    g("pop", t_next, rect(84, 248, 192, 40, LW, 8) + bold(180, 265, "next block", 14, G) + txt(180, 282, "carries the votes \u2713\u2713\u2713", 12, G)),
    g("pop", t_weight, pill(230, 84, 122, 30, "+ weight \u2713\u2713\u2713", P, LIME, LIME, 13)),
    g("fade", t_later, txt(64, 96, "how it settles:", 13, MUT) + txt(64, 114, "a later part", 13, MUT)),
]
figs["OneSlot"] = "\n".join(items)

# ---------- 11 pay and penalties ----------
t_earn, t_prop, t_miss, t_less, t_drain, t_cheat = (
    T(11, "earns ether", 0.4), T(11, "proposing blocks", 2.6), T(11, "Miss your votes", 4.2), T(11, "somewhat less", 5.6),
    T(11, "drains you", 7.6), T(11, "Cheating", 9.6))
items = [g("fade", 0.2, bold(180, 18, "one vote has three parts", 14, LW) + bold(196, 48, "on time", 14, LIME) + bold(292, 48, "missed", 14, CORAL))]
for i, (name, on, off) in enumerate(PARTS):
    y = 60 + 38 * i
    items.append(g("fade", 0.3 + 0.1 * i, rect(8, y, 344, 32, P, 8, MID) + txt(20, y + 21, f"{name} vote", 13, LW, "start")))
    items.append(g("pop", t_earn + 0.25 * i, bold(196, y + 22, f"{on:+d}", 16, LIME)))
    items.append(g("pop", t_miss + 0.25 * i, bold(292, y + 22, f"{off:+d}" if off else "0", 16, CORAL if off else MUT)))
items += [
    g("fade", t_prop, txt(180, 186, "proposing a block pays extra", 13, MUT)),
    g("fade", t_less - 0.3, line("M14 198 H346", MID, 2) + txt(20, 224, "total", 13, LW, "start")),
    g("pop", t_earn + 1.0, bold(196, 226, f"{ON_T:+d}", 20, LIME)),
    g("pop", t_less, bold(292, 226, f"{OFF_T:+d}", 20, CORAL)),
    g("fade", t_drain, txt(180, 252, "units of one base reward, all others online", 12, MUT)),
    cap("Offline is a drip, not slashing.", t_cheat - 0.4, y=284),
]
figs["PayPenalty"] = "\n".join(items)

# ---------- 12 slashing proof ----------
t_back, t_sigs, t_pass, t_block, t_check, t_slash, t_out, t_frame, t_votes = (
    T(12, "Back to", 0.2), T(12, "two signatures", 1.4), T(12, "pass the pair", 3.6), T(12, "later block", 5.2),
    T(12, "Every node", 6.4), T(12, "is slashed", 7.8), T(12, "forced out", 9.4), T(12, "frame", 10.8), T(12, "conflicting votes", 13))


def paper(x, y, pay):
    return rect(x, y, 104, 46, LW, 8) + bold(x + 52, y + 19, f"slot {SLOT_NO}", 13, G) + txt(x + 52, y + 37, pay, 13, G) + seal(x + 100, y + 4)


items = [
    g("fade", t_back, disc(46, 40, "V3", CORAL, INK, 24)),
    g("fade", t_block - 0.4, rect(112, 76, 240, 90, P, 12, LIME) + txt(232, 94, "a later block: evidence", 13, LIME)),
    move(t_sigs, t_pass + 0.2, -36, -94, paper(122, 106, BLK_A)),
    move(t_sigs + 0.3, t_pass + 0.5, -38, -94, paper(236, 106, BLK_B)),
]
for i in range(3):
    x = 160 + 72 * i
    items.append(g("fade", t_check - 0.3, disc(x, 194, f"N{i + 1}", MID, MUT, 18)))
    items.append(g("pop", t_check + 0.25 * i, circle(x + 17, 182, 10, LIME, G) + bold(x + 17, 187, "\u2713", 13, G)))
items += [
    g("fade", t_slash - 0.6, txt(14, 90, "deposit", 13, LW, "start") + rect(14, 98, 76, 114, P, 8, MID)),
    g("fade", t_slash - 0.6, rect(20, 116, 64, 90, LIME, 4)),
    g("fade", t_slash, rect(20, 116, 64, max(3, 90 * LOSS[0][1] / 100), CORAL, 1) + bold(52, 232, "slashed", 14, CORAL)),
    g("pop", t_out, g("shake", t_out, pill(112, 224, 114, 30, "forced out", CORAL, CORAL, INK, 14))),
    g("pop", t_frame, pill(232, 224, 122, 30, "only V3's key", P, LIME, LW, 13)),
    cap("Conflicting votes count too.", t_votes - 0.3, y=284, color=CORAL),
]
figs["SlashProof"] = "\n".join(items)

# ---------- 13 alone vs together ----------
t_how, t_tiny, t_tenth, t_drain, t_second, t_grows, t_third, t_whole = (
    T(13, "How much", 0.2), T(13, "tiny", 2), T(13, "tenth of one", 3.2), T(13, "keeps draining", 5),
    T(13, "second cut", 7.6), T(13, "grows with", 8.8), T(13, "a third", 11), T(13, "whole deposit", 13))
rows = [("slashed alone", t_tiny), ("1% slashed together", t_second + 0.4), ("10% together", t_grows + 0.3), ("34% together", t_third)]
items = [g("fade", t_how, bold(180, 18, "cut from one deposit", 14, LW) + txt(180, 36, f"toy: {NET:,} validators", 13, MUT))]
for i, ((label, t), (_n, pc)) in enumerate(zip(rows, LOSS)):
    y = 62 + 50 * i
    items.append(g("fade", t_how + 0.1 * i, txt(14, y, label, 13, LW, "start") + rect(14, y + 8, 250, 18, P, 4, MID)))
    color = CORAL if i else LIME
    items.append(g("fade", t, g("grow", t, rect(14, y + 8, max(3, 250 * pc / 100), 18, color, 4))))
    label_pc = f"{pc:.3f}%" if pc < 1 else f"{pc:.0f}%"
    items.append(g("pop", t + 0.7, bold(272, y + 22, label_pc, 15, color, "start")))
items += [
    g("fade", t_drain, txt(346, 62, "+ slow drain until it leaves", 12, MUT, "end")),
    cap("Cheating together costs most.", t_whole, y=284, color=CORAL),
]
figs["Together"] = "\n".join(items)

# ---------- 14 nothing at stake ----------
t_fork, t_miner, t_split, t_sig, t_both, t_name, t_slash, t_pays = (
    T(14, "chain forks", 0.4), T(14, "A miner", 1.8), T(14, "split its power", 2.6), T(14, "signature costs", 4.6),
    T(14, "back both", 6.4), T(14, "nothing at stake", 7.8), T(14, "Slashing answers", 9.6), T(14, "deposit pays", 12))
_p, A, B = MINER
_s, SA, SB = SIGNER


def branch(x, y, label):
    return rect(x - 42, y, 84, 30, LW, 7) + bold(x, y + 20, label, 14, G)


items = [
    g("fade", t_fork, rect(152, 6, 56, 28, LW, 7) + bold(180, 25, "fork", 13, G)),
    arrow(164, 36, 102, 54, t_fork, LW), arrow(196, 36, 258, 54, t_fork, LW),
    g("fade", t_fork + 0.3, branch(92, 58, "side A") + branch(268, 58, "side B")),
    g("fade", t_miner, bold(14, 120, "miner", 14, MUT, "start") + txt(346, 120, "power", 13, MUT, "end")),
    g("fade", t_split, pill(50, 130, 84, 30, f"{A}%", P, MUT, LW, 14) + pill(226, 130, 84, 30, f"{B}%", P, MUT, LW, 14) + bold(180, 151, "split", 14, MUT)),
    g("fade", t_sig, bold(14, 196, "validator", 14, CORAL, "start") + txt(346, 196, "signed stake", 13, MUT, "end")),
    g("pop", t_both, pill(50, 206, 84, 30, f"{SA}% \u270e", CORAL, CORAL, INK, 14)),
    g("pop", t_both + 0.35, pill(226, 206, 84, 30, f"{SB}% \u270e", CORAL, CORAL, INK, 14)),
    g("pop", t_name, bold(180, 227, "free!", 15, CORAL)),
    g("pop", t_slash, g("shake", t_slash + 0.3, pill(84, 248, 192, 32, "two signatures = proof", P, LIME, LIME, 14))),
    g("pop", t_pays, bold(180, 297, "deposit pays", 14, LIME)),
]
figs["BothSides"] = "\n".join(items)

# ---------- 15 long range ----------
t_left, t_lose, t_keys, t_back, t_name, t_run, t_new, t_check, t_weak = (
    T(15, "held most", 0.4), T(15, "nothing left", 3), T(15, "old keys", 4.4), T(15, "far back", 6), T(15, "long range", 7.4),
    T(15, "running node", 9), T(15, "new or long", 11), T(15, "trusted checkpoint", 12.6), T(15, "weak subjectivity", 14.6))


def cell(x, y, fill, ink, s):
    return rect(x, y, 24, 24, fill, 5) + bold(x + 12, y + 16.5, s, 12, ink)


items = [g("fade", 0.2, bold(14, 82, "real chain", 14, LW, "start"))]
for i in range(REAL_LEN):
    x = 14 + 30 * i
    items.append(g("fade", 0.2 + 0.05 * i, cell(x, 92, LW, G, f"{i + 1}") + (line(f"M{x - 6} 104 H{x}", LW, 3) if i else "")))
# the fake branch forks after block 3
items.append(g("fade", t_keys, line("M86 116 L94 162 H104", CORAL, 3)))
for i in range(FAKE_LEN - SHARED):
    x = 104 + 30 * i
    items.append(g("pop", t_back + 0.12 * i, cell(x, 150, CORAL, INK, f"{i + SHARED + 1}") + (line(f"M{x - 6} 162 H{x}", CORAL, 3) if i else "")))
items += [
    g("pop", t_left, pill(14, 206, 152, 28, "old validators", P, MUT, LW, 13)),
    g("pop", t_lose, pill(176, 206, 170, 28, "deposit withdrawn", P, CORAL, CORAL, 13)),
    g("fade", t_keys, bold(14, 196, "signed with old keys", 14, CORAL, "start")),
    g("pop", t_name, bold(346, 196, "long range attack", 14, CORAL, "end")),
    g("fade", t_run, txt(218, 137, "final blocks are never undone", 13, LIME)),
    g("fade", t_new, disc(46, 34, "new", MID, LW, 23) + txt(92, 24, "node", 13, MUT, "start")),
    g("drop", t_check, g("fade", t_check, line("M266 92 V60", LIME, 3) + f'<path d="M267 60 h30 l-7 8 l7 8 h-30 z" fill="{LIME}"/>')),
    g("fade", t_check, rect(252, 90, 28, 28, "none", 7, LIME, 3)),
    arrow(72, 38, 254, 72, t_check + 0.5, LIME, 3),
    g("pop", t_check + 1.0, pill(176, 14, 170, 28, "trusted checkpoint", P, LIME, LIME, 13)),
    g("pop", t_check + 1.3, pill(84, 246, 192, 26, "\u2717 new node rejects it", CORAL, CORAL, INK, 13)),
    cap("Weak subjectivity.", t_weak, y=292),
]
figs["OldKeys"] = "\n".join(items)

# ---------- 16 what stake cannot do ----------
t_most, t_order, t_censor, t_create, t_spend, t_node, t_seven = (
    T(16, "most of the stake", 0.3), T(16, "reorder", 2.4), T(16, "censor", 3.2), T(16, "create ether", 5),
    T(16, "spend your", 6.2), T(16, "Every node", 8), T(16, "Part seven", 10))


def row(y, s, ok, t):
    color, mark, ink = (CORAL, "!", INK) if ok else (LIME, "\u2717", G)
    return g("pop", t, rect(14, y, 332, 36, P, 9, color) + circle(36, y + 18, 11, color) + bold(36, y + 23, mark, 14, ink) + bold(58, y + 23, s, 14, LW, "start"))


items = [
    g("fade", 0.2, txt(14, 20, "Mallory's share of stake", 13, MUT, "start") + rect(14, 28, 332, 18, P, 5, MID)),
    g("fade", t_most, g("grow", t_most, rect(14, 28, 222, 18, CORAL, 5))),
    g("fade", t_most + 0.9, bold(125, 41.5, "most", 13, INK)),
    g("fade", t_order - 0.2, bold(14, 74, "can", 14, CORAL, "start")),
    row(82, "reorder blocks", True, t_order), row(122, "leave transactions out", True, t_censor),
    g("fade", t_create - 0.2, bold(14, 184, "cannot", 14, LIME, "start")),
    row(192, "create ether from nothing", False, t_create), row(232, "spend without your signature", False, t_spend),
    cap("Every node checks every transaction.", t_node + 0.3, y=290, fs=14),
]
figs["NoForge"] = "\n".join(items)

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    assert "\u2014" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures written to", OUT)
