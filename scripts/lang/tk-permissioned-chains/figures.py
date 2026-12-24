"""Generate the tk-permissioned-chains short's figures (inner SVG only, no braces).

Usage: python3 -I scripts/lang/tk-permissioned-chains/figures.py src/components/shorts/figures/tk-permissioned-chains
Every count comes from sims/*.out, which scripts/lang/check.py checks against real runs. Animation timings
come from the narration's word timings in public/shorts/tk-permissioned-chains/audio/manifest.json; without
it, placeholders are used.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = sys.argv[1]
SLUG = "tk-permissioned-chains"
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


def T(card, phrase, fallback, nth=1):
    """Start time of the nth occurrence of phrase in a card's body (card 1 is the cover)."""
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
            nth -= 1
            if not nth:
                return c["words"][i][0]
    raise SystemExit(f"card {card}: phrase not in narration: {phrase!r}")


# ---------- checked numbers ----------
def read(name):
    return open(os.path.join(HERE, "sims", name)).read().split("\n")


def find(lines, pattern):
    return [m.groups() for m in (re.fullmatch(pattern, l) for l in lines) if m]


def one(lines, pattern):
    out = find(lines, pattern)
    assert len(out) == 1, (pattern, out)
    return out[0]


ROUND, JOIN, LISTS = (read(n + ".out") for n in ("round", "join", "lists"))
N, Q, F = map(int, one(ROUND, r"validators (\d+) quorum (\d+) faulty (\d+)"))
DOWN = {int(d): (int(p), int(c), a) for d, p, c, a in
        find(ROUND, r"down (\d) prepares (\d) commits (\d) added (\w+)")}
WAITS = [int(x) for x in one(ROUND, r"waits (.*)")[0].split()]
TOTAL, MINS = map(int, one(ROUND, r"ten failed rounds (\d+) seconds (\d+) minutes"))
RIVAL = int(one(ROUND, r"rival block after a commit: at most (\d+) signatures")[0])
VOTES = find(JOIN, r"block (\d+) proposer (\w) votes (\d) of (\d) (\w+)")
N2, Q2, _ = map(int, one(JOIN, r"validators (\d+) quorum (\d+) faulty (\d+)"))
READERS = one(LISTS, r"payment A to B 5m stored by (.*)")[0].split()
NODE_MOVED = int(one(LISTS, r"node list: refused at A yes, accepted at C yes, moved on (\d) of 5 nodes")[0])
RULE_MOVED = int(one(LISTS, r"contract rule: moved on (\d) of 5 nodes")[0])
BANKS = ["A", "B", "C", "D", "E"]
assert (N, Q, F, N2, Q2) == (5, 4, 1, 6, 4) and READERS == BANKS and (NODE_MOVED, RULE_MOVED) == (5, 0)
assert DOWN[1][2] == "yes" and DOWN[2][2] == "no" and len(VOTES) == 3


# ---------- helpers ----------
def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("{", "&#123;").replace("}", "&#125;"))


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.45), g("fade", t_in, inner))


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


def pill(x, y, w, h, s, fill=P, stroke=LIME, ink=LW, fs=13, dash=False):
    return rect(x, y, w, h, fill, 8, stroke, 2, dash) + txt(x + w / 2, y + h / 2 + fs * 0.36, s, fs, ink, weight=600)


def line(path, color=LW, w=2.5, dash=False):
    s = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round"{s}/>')


def drawn(path, d, color=LW, w=2.5):
    return (f'<path class="draw" style="--d:{d:.2f}s" pathLength="1" d="{path}" fill="none" stroke="{color}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def cap(s, d, y=286, color=LIME, fs=15):
    return g("fade", d, txt(180, y, s, fs, color, weight=600))


def tick(cx, cy, color=LIME, s=1.0):
    return line(f"M{cx - 7 * s:g} {cy:g} l{5 * s:g} {5 * s:g} l{10 * s:g} {-11 * s:g}", color, 3.5)


def cross(cx, cy, color=CORAL, r=7):
    return line(f"M{cx - r:g} {cy - r:g} l{2 * r:g} {2 * r:g} M{cx + r:g} {cy - r:g} l{-2 * r:g} {2 * r:g}", color, 3.5)


def dot(cx, cy, r=8, fill=LIME, stroke=None):
    s = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="{fill}"{s}/>'


def node(cx, cy, name, fill=LW, ink=G, stroke=None, w=72, h=34, dash=False):
    """A bank's node: a box with its name, centred on (cx, cy)."""
    return (rect(cx - w / 2, cy - h / 2, w, h, fill, 7, stroke, 2.5, dash)
            + txt(cx, cy + 5, name, 14, ink, weight=600))


# the five banks sit in the same places on every card
POS = {"A": (180, 40), "B": (294, 106), "C": (250, 196), "D": (110, 196), "E": (66, 106)}


def ring(t=None, pos=POS, skip=()):
    out = []
    for i, k in enumerate(BANKS):
        if k in skip:
            continue
        body = node(*pos[k], f"Bank {k}")
        out.append(body if t is None else g("up", t + 0.08 * i, body))
    return "".join(out)


def links(color=MID, pos=POS):
    keys = BANKS
    return "".join(line(f"M{pos[a][0]} {pos[a][1]} L{pos[b][0]} {pos[b][1]}", color, 1.5)
                   for i, a in enumerate(keys) for b in keys[i + 1:])


figs = {}

# ---------- 1 cover ----------
CP = {"A": (172, 62), "B": (268, 118), "C": (232, 200), "D": (112, 200), "E": (76, 118)}
figs["Cover"] = "\n".join([
    f'<ellipse cx="172" cy="136" rx="150" ry="110" fill="{P}" stroke="{LIME}" stroke-width="3" stroke-dasharray="9 7"/>',
    links(MID, CP),
    ring(0.1, CP),
    g("pop", 0.8, pill(122, 120, 100, 34, "one chain", P, LIME, LW, 14)),
    g("pop", 1.2, dot(328, 36, 17, CORAL) + txt(328, 42, "?", 18, INK, weight=600)),
    g("fade", 1.4, cross(304, 62, CORAL, 8)),
    cap("Only members get in.", 1.7, y=278, fs=16),
])

# ---------- 2 puzzle ----------
t_one = T(2, "one shared record", 0.6)
t_copy = T(2, "full copy", 3.0)
t_pay = T(2, "pays Bank B", 4.6)
t_in = T(2, "gets in", 6.6)
t_dec = T(2, "decides", 7.6)
t_see = T(2, "can see", 8.6)


def copy_icon(k):
    x, y = POS[k]
    return rect(x + 20, y + 9, 24, 28, WHITE, 3) + "".join(rect(x + 25, y + 16 + 6 * i, 14, 2.5, MID, 1) for i in range(3))


figs["FiveBanks"] = "\n".join([
    g("fade", t_one, links()),
    ring(0.1),
    "".join(g("pop", t_copy + 0.1 * i, copy_icon(k)) for i, k in enumerate(BANKS)),
    g("fade", t_pay, move(t_pay + 0.3, -92, -54, pill(246, 140, 50, 26, "5m", LIME, LIME, G, 13))),
    g("pop", t_in, pill(12, 250, 100, 30, "who gets in?", P, LIME, LW, 13)),
    g("pop", t_dec, pill(124, 250, 108, 30, "who decides?", P, LIME, LW, 13)),
    g("pop", t_see, pill(244, 250, 104, 30, "who can see?", P, CORAL, LW, 13)),
])

# ---------- 4 club ----------
t_sq = T(4, "town square", 0.8)
t_walk = T(4, "walk into", 1.6)
t_list = T(4, "checks a list", 3.4)
t_pub = T(4, "public chain", 5.0)
t_perm = T(4, "permissioned chain", 7.0)
t_appr = T(4, "approved members", 9.0)
crowd = [(40, 92), (92, 70), (136, 108), (66, 140), (118, 164), (38, 188)]
figs["ClubDoor"] = "\n".join([
    g("fade", 0.1, txt(88, 24, "town square", 14, LW, weight=600) + txt(272, 24, "members' club", 14, LW, weight=600)),
    rect(12, 36, 152, 196, "none", 12, MID, 2, True),
    "".join(g("pop", t_sq + 0.08 * i, dot(x, y, 11, LW)) for i, (x, y) in enumerate(crowd)),
    g("fade", t_walk, move(t_walk + 0.2, -10, 66, dot(92, 126, 11, LIME) + txt(92, 131, "+", 15, G, weight=600))),
    rect(196, 36, 152, 196, P, 12, LW),
    rect(193, 112, 7, 46, G, 0),
    g("up", t_list, rect(260, 50, 76, 104, WHITE, 6) + txt(298, 70, "list", 13, G, weight=600)
      + "".join(txt(298, 87 + 15 * i, f"Bank {k}", 12, G) for i, k in enumerate("ABCDE"))),
    "".join(g("pop", t_appr + 0.12 * i, dot(x, y, 11, LIME) + txt(x, y + 5, k, 13, G, weight=600))
            for i, (k, x, y) in enumerate(zip("ABCD", (220, 248, 276, 304), (198, 198, 198, 198)))),
    g("pop", t_appr + 0.5, dot(332, 198, 11, LIME) + txt(332, 203, "E", 13, G, weight=600)),
    g("fade", t_list, g("shake", t_list + 0.5, dot(180, 135, 12, CORAL) + txt(180, 140, "?", 14, INK, weight=600))),
    g("fade", t_list + 1.0, cross(180, 166, CORAL, 7)),
    g("fade", t_pub, txt(88, 256, "public chain", 14, LW, weight=600) + txt(88, 274, "anyone joins", 12, MUT)),
    g("fade", t_perm, txt(272, 256, "permissioned chain", 14, LIME, weight=600) + txt(272, 274, "approved only", 12, MUT)),
])

# ---------- 5 same contracts ----------
t_besu = T(5, "Besu", 0.4)
t_sc = T(5, "smart contracts", 3.0)
t_join = T(5, "who may join", 5.6)
t_send = T(5, "who may send", 6.6)
t_agree = T(5, "how blocks are agreed", 7.6)


def rule_row(y, t, label, value):
    return (rect(14, y, 332, 38, P, 9, MID) + txt(28, y + 24, label, 14, MUT, "start")
            + g("fade", t, rect(14, y, 332, 38, "none", 9, LIME, 2.5) + txt(332, y + 24, value, 14, LIME, "end", weight=600)))


figs["SameContracts"] = "\n".join([
    g("up", t_besu, pill(64, 12, 232, 34, "Besu", P, LW, LW, 15)),
    g("up", t_sc, rect(110, 60, 140, 72, WHITE, 8) + txt(180, 82, "smart contract", 13, G, weight=600)
      + rect(126, 92, 108, 4, MID, 2) + rect(126, 103, 90, 4, MID, 2) + rect(126, 114, 100, 4, MID, 2)),
    g("pop", t_sc + 0.7, dot(252, 62, 14, LIME) + tick(252, 63, G, 0.9)),
    g("fade", t_sc, txt(96, 98, "same", 13, LIME, "end", weight=600) + txt(96, 116, "EVM code", 13, LIME, "end", weight=600)),
    rule_row(146, t_join, "who may join", "listed nodes"),
    rule_row(192, t_send, "who may send", "listed accounts"),
    rule_row(238, t_agree, "how blocks agree", "known voters"),
])

# ---------- 6 node list ----------
t_node = T(6, "is called a node", 1.6)
t_only = T(6, "only to nodes", 4.2)
t_lists = T(6, "lists the other four", 6.0)
t_knock = T(6, "knocks", 8.6)
t_away = T(6, "turned away", 9.6)
others = list(zip("BCDE", (34, 82, 130, 178)))
figs["NodeList"] = "\n".join([
    g("up", 0.1, node(68, 58, "Bank A", LW, G, None, 92, 40)),
    g("fade", t_node, txt(68, 26, "node", 13, LIME, weight=600)),
    g("up", t_only, rect(14, 92, 108, 112, WHITE, 6) + txt(68, 112, "node list", 13, G, weight=600)),
    "".join(g("fade", t_lists + 0.3 * i, txt(68, 134 + 20 * i, f"Bank {k}", 13, G)) for i, k in enumerate("BCDE")),
    "".join(drawn(f"M114 58 L248 {y}", t_lists + 0.3 * i, LIME, 2.5) for i, (k, y) in enumerate(others)),
    "".join(g("up", 0.3 + 0.1 * i, node(294, y, f"Bank {k}", LW, G, None, 90, 34)) for i, (k, y) in enumerate(others)),
    g("fade", t_knock - 0.6, move(t_knock - 0.4, 70, 30, g("shake", t_away, node(184, 236, "stranger", CORAL, INK, None, 96, 36)))),
    line("M128 74 L152 214", MID, 2, True),
    g("fade", t_away, cross(143, 162, CORAL, 11)),
    g("fade", t_away, txt(184, 278, "no connection", 14, CORAL, weight=600)),
])

# ---------- 7 account list ----------
t_key = T(7, "signs transactions", 1.4)
t_lists = T(7, "lists the accounts", 3.4)
t_add = T(7, "add a client", 6.0)
t_susp = T(7, "suspend", 7.6)
t_alice = T(7, "Alice is listed", 9.0)
t_unk = T(7, "unknown account", 10.4)


def tx(y, who, fill=LW, ink=G):
    return rect(14, y, 80, 30, fill, 6) + txt(54, y + 20, who, 13, ink, weight=600)


def passed(y, who):
    return rect(134, y, 80, 30, LIME, 6) + txt(174, y + 20, who, 13, G, weight=600)


figs["AccountList"] = "\n".join([
    rect(110, 40, 8, 236, LIME, 3),
    txt(114, 26, "Bank A's node", 13, LIME, weight=600),
    g("up", t_lists, rect(228, 40, 120, 122, WHITE, 6) + txt(288, 62, "account list", 13, G, weight=600)),
    g("fade", t_add, txt(244, 90, "Alice", 14, G, "start", weight=600) + tick(326, 88, G)),
    during(t_add + 0.4, t_susp, txt(244, 118, "Bob", 14, G, "start", weight=600) + tick(326, 116, G)),
    g("fade", t_susp, rect(234, 101, 108, 24, CORAL, 4) + txt(244, 118, "Bob", 14, INK, "start", weight=600)
      + txt(336, 118, "paused", 12, INK, "end", weight=600)),
    g("fade", t_key, move(t_alice, -120, 0, passed(72, "Alice"))),
    g("pop", t_alice + 0.8, txt(174, 122, "accepted", 14, LIME, weight=600)),
    g("fade", t_unk - 0.4, move(t_unk - 0.3, -10, 0, g("shake", t_unk + 0.5, tx(204, "unknown", CORAL, INK)))),
    g("fade", t_unk + 0.5, cross(103, 219, CORAL, 7)),
    g("pop", t_unk + 0.9, txt(170, 224, "refused", 14, CORAL, weight=600)),
])

# ---------- 8 validators ----------
t_val = T(8, "sign blocks", 1.0)
t_each = T(8, "each bank runs one", 2.6)
t_tick = T(8, "validator list is the ticket", 6.0)
t_mine = T(8, "mining power", 7.4)
t_dep = T(8, "deposit", 8.6)
t_turn = T(8, "take turns", 9.8)
t_name = T(8, "QBFT", 12.0)


def glow(k):
    x, y = POS[k]
    return rect(x - 42, y - 23, 84, 46, "none", 11, LIME, 3.5)


hop = 0.55
figs["KnownVoters"] = "\n".join([
    ring(0.1),
    "".join(g("pop", t_val + 0.15 * i, dot(POS[k][0] + 36, POS[k][1] - 17, 9, LIME)
              + txt(POS[k][0] + 36, POS[k][1] - 13, "V", 12, G, weight=600)) for i, k in enumerate(BANKS)),
    g("fade", t_mine, txt(180, 108, "mining", 14, CORAL, weight=600) + line("M152 103 H208", CORAL, 3)),
    g("fade", t_dep, txt(180, 132, "deposits", 14, CORAL, weight=600) + line("M146 127 H214", CORAL, 3)),
    "".join(during(t_turn + hop * i, t_turn + hop * (i + 1), glow(k)) for i, k in enumerate(BANKS)),
    g("fade", t_turn + hop * 5, glow("A")),
    g("fade", t_turn, txt(180, 240, "they take turns to propose", 14, LW, weight=600)),
    g("pop", t_name, pill(114, 254, 132, 32, "QBFT", LIME, LIME, G, 16)),
])

# ---------- 9 one round ----------
t_turn = T(9, "turn", 0.6)
t_block = T(9, "sends a block", 1.6)
t_check = T(9, "checks it", 3.0)
t_prep = T(9, "prepare", 4.2)
t_four = T(9, "four prepares", 6.0)
t_commit = T(9, "says commit", 7.8)
t_fc = T(9, "Four commits", 9.0)
t_add = T(9, "block is added", 10.2)
WP = dict(POS)


def tag(k, s, fill, ink):
    x, y = POS[k]
    ty = y + 21
    return rect(x - 33, ty, 66, 19, fill, 5) + txt(x, ty + 14, s, 12, ink, weight=600)


def mini(x, y):
    return rect(x - 11, y - 9, 22, 18, WHITE, 3) + rect(x - 6, y - 3, 12, 2.5, MID, 1) + rect(x - 6, y + 3, 12, 2.5, MID, 1)


AX, AY = POS["A"]
flying = []
for i, k in enumerate("BCDE"):
    x, y = POS[k]
    ex, ey = x, y - 27           # lands just above the node
    flying.append(during(t_block + 0.06 * i, t_prep, move(t_block + 0.1 + 0.06 * i, AX - ex, AY + 27 - ey, mini(ex, ey))))
slots = [147, 169, 191, 213]
figs["OneRound"] = "\n".join([
    ring(0.1),
    g("fade", t_turn, rect(AX - 42, AY - 23, 84, 46, "none", 11, LIME, 3.5)),
    "".join(flying),
    "".join(during(t_prep + 0.15 * i, t_commit, tag(k, "prepare", P, LW)) for i, k in enumerate(BANKS)),
    "".join(g("fade", t_commit + 0.15 * i, tag(k, "commit", LIME, G)) for i, k in enumerate(BANKS)),
    g("up", t_block, rect(128, 84, 104, 80, P, 10, LW) + txt(180, 106, "new block", 14, LW, weight=600)
      + "".join(dot(x, 142, 8, "none", MUT) for x in slots)),
    g("fade", t_four, during(t_four, t_commit, txt(180, 126, f"need {Q} prepares", 12, LIME, weight=600))),
    g("fade", t_commit, txt(180, 126, f"need {Q} commits", 12, LIME, weight=600)),
    "".join(g("pop", t_fc + 0.25 * i, dot(x, 142, 8, LIME)) for i, x in enumerate(slots[:Q])),
    g("fade", t_add, rect(128, 84, 104, 80, "none", 10, LIME, 4)),
    g("pop", t_add, pill(126, 240, 108, 32, "added", LIME, LIME, G, 15)),
])

# ---------- 10 final ----------
t_two = T(10, "two thirds of five", 0.8)
t_sig = T(10, "carries those four", 2.8)
t_fork = T(10, "no forks", 5.0)
t_wait = T(10, "never waits", 6.4)
t_one = T(10, "at most one", 8.6)


def blk(x, y, label, stroke=LW, w=76, h=58):
    return rect(x, y, w, h, P, 8, stroke, 2.5) + txt(x + w / 2, y + 22, label, 13, LW, weight=600)


figs["SignedFinal"] = "\n".join([
    g("up", 0.1, blk(14, 58, "block 7")),
    g("up", 0.2, blk(108, 58, "block 8")),
    line("M90 87 H108 M184 87 H202", LW, 2.5),
    g("up", 0.4, blk(202, 58, "block 9", LIME, 140)),
    "".join(g("pop", t_two + 0.2 * i, dot(226 + 31 * i, 100, 9, LIME)) for i in range(Q)),
    g("fade", t_two, txt(272, 46, f"{Q} of {N} signatures", 13, LIME, weight=600)),
    g("pop", t_sig + 0.4, pill(232, 124, 80, 30, "FINAL", LIME, LIME, G, 15)),
    g("fade", t_fork, line("M146 116 V190 H202", CORAL, 2.5, True) + rect(202, 168, 140, 56, "none", 8, CORAL, 2, True)
      + txt(272, 188, "a rival block 9", 13, CORAL, weight=600)),
    "".join(g("fade", t_fork + 0.3 + 0.15 * i, dot(226 + 31 * i, 207, 9, CORAL if i < RIVAL else "none", CORAL))
            for i in range(Q)),
    g("fade", t_fork + 1.0, cross(172, 190, CORAL, 10)),
    g("fade", t_fork + 1.0, txt(272, 244, f"only {RIVAL} can sign it", 13, CORAL, weight=600)),
    g("fade", t_wait, txt(78, 150, "no need to", 13, MUT) + txt(78, 168, "wait for more", 13, MUT)
      + txt(78, 186, "blocks on top", 13, MUT)),
    cap(f"With at most {F} validator misbehaving.", t_one, y=280, fs=14),
])


# ---------- 11 one dark / 12 two dark ----------
def dark(k, t):
    x, y = POS[k]
    return (g("fade", t, node(x, y, f"Bank {k}", P, MUT, CORAL, dash=True))
            + g("pop", t + 0.2, cross(x + 36, y - 17, CORAL, 7)))


t_down = T(11, "goes down", 1.0)
t_still = T(11, "still answer", 3.0)
t_enough = T(11, "is enough", 4.4)
t_keep = T(11, "keep coming", 5.8)
t_pay = T(11, "keep moving", 6.8)
chain = []
for i in range(3):
    x = 112 + 50 * i
    chain.append(g("pop", t_keep + 0.45 * i, rect(x, 250, 36, 30, LIME, 5) + txt(x + 18, 270, str(10 + i), 13, G, weight=600))
                 + (g("fade", t_keep + 0.45 * i, line(f"M{x - 14} 265 H{x}", LIME, 2.5)) if i else ""))
figs["OneDark"] = "\n".join([
    ring(None),
    dark("E", t_down),
    "".join(g("pop", t_still + 0.25 * i, dot(POS[k][0], POS[k][1] + 27, 8, LIME)) for i, k in enumerate("ABCD")),
    g("fade", t_still, txt(180, 108, f"{DOWN[1][1]} signatures", 14, LW, weight=600)),
    g("fade", t_enough, txt(180, 130, f"{Q} needed", 14, LIME, weight=600)),
    g("pop", t_enough + 0.3, tick(180, 154, LIME, 1.6)),
    "".join(chain),
    g("fade", t_pay, txt(62, 270, "blocks", 13, MUT) + txt(304, 270, "payments go on", 12, MUT)),
])

t_too = T(12, "goes dark too", 0.8)
t_short = T(12, "one short", 2.6)
t_new = T(12, "new round", 4.6)
t_secs = [T(12, "One second", 7.0), T(12, "two four", 7.8), T(12, "four eight", 8.4), T(12, "eight", 9.0)]
t_ten = T(12, "ten failed rounds", 10.4)
t_min = T(12, "seventeen minutes", 12.0)
t_restart = T(12, "restarting", 14.0)
top = []
for i, k in enumerate(BANKS):
    x = 36 + 72 * i
    top.append(node(x, 30, f"Bank {k}", LW, G, None, 60, 30))
bars = []
for i, w in enumerate(WAITS):
    h = max(3, w / WAITS[-1] * 120)
    x = 16 + 33.5 * i
    t = t_secs[i] if i < 4 else t_ten + 0.2 * (i - 4)
    bars.append(g("up", t, rect(x, 232 - h, 26, h, CORAL, 3) + txt(x + 13, 232 - h - 6, str(w), 12, LW, weight=600)))
figs["TwoDark"] = "\n".join([
    "".join(top[:4]),
    node(36 + 72 * 4, 30, "Bank E", P, MUT, CORAL, 60, 30, True),
    cross(36 + 72 * 4 + 30, 15, CORAL, 6),
    g("fade", t_too, node(36 + 72 * 3, 30, "Bank D", P, MUT, CORAL, 60, 30, True)),
    g("pop", t_too + 0.2, cross(36 + 72 * 3 + 30, 15, CORAL, 6)),
    g("fade", t_short, g("shake", t_short, pill(76, 56, 208, 30, f"{DOWN[2][0]} of {Q} needed: no block", CORAL, CORAL, INK, 14))),
    g("fade", t_new, txt(14, 108, "wait in each round, seconds", 13, MUT, "start")),
    line("M12 233 H348", MID, 2),
    "".join(bars),
    g("fade", t_min, txt(180, 256, f"about {MINS} minutes in all (toy)", 14, CORAL, weight=600)),
    g("up", t_restart, pill(36, 264, 288, 28, "banks back? restart all validators", P, LIME, LW, 13)),
])

# ---------- 13 join ----------
t_wants = T(13, "wants to be", 0.6)
t_each = T(13, "puts its yes vote", 2.6)
t_half = T(13, "more than half", 6.0)
t_three = T(13, "three of five", 7.2)
t_is = T(13, "is in", 8.0)
t_six = T(13, "six validators", 9.4)
t_list = T(13, "node lists", 12.0)
vt = [t_each, (t_each + t_three) / 2, t_three]
out13 = [g("fade", 0.1, txt(180, 20, "a vote in each proposed block", 13, MUT))]
for i, (bn, who, v, n, state) in enumerate(VOTES):
    x = 14 + 114 * i
    out13.append(g("up", vt[i], rect(x, 32, 104, 58, P, 9, LW) + txt(x + 52, 54, f"{who} proposes", 13, LW, weight=600)
                   + txt(x + 52, 76, "yes to F", 13, LIME, weight=600)))
prev = 0.1
for v, t in zip([0, 1, 2, 3], [0.1] + vt):
    nxt = vt[v] if v < 3 else None
    body = txt(180, 126, f"{v} of {N} votes", 20, LIME if v > N / 2 else LW, weight=600)
    out13.append(during(t, nxt, body) if nxt is not None else g("fade", t, body))
out13.append(g("fade", t_half, txt(180, 148, "more than half passes", 12, MUT)))
for i, k in enumerate(BANKS):
    out13.append(g("up", 0.2 + 0.08 * i, node(36 + 57.6 * i, 186, f"Bank {k}", LW, G, None, 52, 30)))
fx = 36 + 57.6 * 5
out13.append(g("fade", t_wants, move(t_is, -30, 58, node(fx, 186, "Bank F", LIME, G, None, 52, 30))))
out13.append(g("fade", t_six, txt(180, 226, f"{N2} validators, {Q2} signatures needed", 14, LW, weight=600)))
out13.append(g("up", t_list, pill(30, 250, 270, 30, "also add F to every node list", P, LIME, LW, 13)))
figs["VoteIn"] = "\n".join(out13)

# ---------- 14 everyone sees ----------
t_check = T(14, "check a block", 1.0)
t_runs = T(14, "runs every transaction", 2.6)
t_stored = T(14, "stored by all", 5.6)
t_rival = T(14, "Bank C", 7.6)
t_door = T(14, "keeps outsiders out", 9.4)
REC = {"A": (180, 68), "B": (294, 134), "C": (250, 224), "D": (110, 224), "E": (66, 134)}
recs = []
for i, k in enumerate(BANKS):
    x, y = REC[k]
    t = t_runs + 0.2 * i if k not in "AB" else t_check + 0.2 * i
    recs.append(g("pop", t, rect(x - 40, y - 11, 80, 22, WHITE, 4) + txt(x, y + 4.5, "A→B 5m", 13, G, code=True)))
cx, cy = POS["C"]
figs["EveryoneReads"] = "\n".join([
    links(),
    ring(None),
    "".join(recs),
    g("fade", t_stored, txt(180, 122, f"{len(READERS)} of {N} nodes", 16, LW, weight=600) + txt(180, 142, "hold it", 13, MUT)),
    g("fade", t_rival, rect(cx - 46, cy - 23, 92, 63, "none", 10, CORAL, 3)),
    g("pop", t_rival + 0.3, pill(130, 248, 210, 28, "Bank C can read it too", CORAL, CORAL, INK, 13)),
    g("fade", t_door, txt(180, 292, "the door only stops outsiders", 14, LIME, weight=600)),
])

# ---------- 15 privacy layer ----------
t_drop = T(15, "dropped", 0.8)
t_pal = T(15, "Paladin", 4.0)
t_priv = T(15, "stays with chosen", 6.4)
t_fp = T(15, "only a fingerprint", 8.4)
t_sep = T(15, "separate network", 10.4)
t_six = T(15, "A later part", 13.0)
figs["PrivacyLayer"] = "\n".join([
    g("up", 0.1, node(60, 30, "Bank A", LW, G, None, 80, 30)),
    g("up", 0.2, node(180, 30, "Bank B", LW, G, None, 80, 30)),
    g("up", 0.3, node(300, 30, "Bank C", LW, G, None, 80, 30)),
    g("up", t_pal, rect(14, 56, 212, 70, P, 10, LIME) + txt(120, 76, "privacy layer", 13, LIME, weight=600)),
    g("pop", t_priv, rect(30, 86, 80, 28, WHITE, 5) + txt(70, 105, "A→B 5m", 13, G, code=True)
      + rect(130, 86, 80, 28, WHITE, 5) + txt(170, 105, "A→B 5m", 13, G, code=True)),
    txt(180, 154, "the shared chain", 13, MUT),
    "".join(rect(14 + 84 * i, 162, 76, 40, P, 8, LW) for i in range(4)),
    drawn("M120 126 V150 L136 172", t_fp, LIME, 2.5),
    g("pop", t_fp + 0.4, rect(102, 168, 68, 28, LIME, 5) + txt(136, 187, "#8f…", 13, G, code=True)),
    g("fade", t_fp + 0.6, txt(136, 220, "fingerprint only", 13, LIME, weight=600)),
    g("pop", t_fp + 0.8, rect(268, 66, 64, 46, "none", 8, CORAL, 2, True) + txt(300, 96, "?", 22, CORAL, weight=600)),
    g("fade", t_drop, txt(346, 220, "built-in: removed", 12, CORAL, "end", weight=600)),
    g("up", t_sep, pill(14, 232, 190, 30, "or a separate network", P, LW, LW, 13)
      + dot(236, 247, 11, LW) + txt(236, 252, "A", 13, G, weight=600) + line("M248 247 H266", LW, 2.5)
      + dot(278, 247, 11, LW) + txt(278, 252, "B", 13, G, weight=600)),
    cap("Later: a ledger built for privacy.", t_six, y=288, fs=14),
])

# ---------- 16 list trap ----------
t_each = T(16, "its own account list", 1.0)
t_block = T(16, "blocks Mallorys", 2.6)
t_c = T(16, "has not updated", 4.4)
t_try = t_block + 0.8    # the payment tries Bank A first and is refused
t_thru = T(16, "through Bank C", 7.4)
t_prop = T(16, "Bank C proposes", 8.8)
t_all = T(16, "every node accepts", 10.8)
t_rules = T(16, "shared rules", 13.4)
t_tok = T(16, "token contract", 16.0)


def alist(x, title):
    return rect(x, 12, 150, 66, WHITE, 6) + txt(x + 75, 32, title, 13, G, weight=600)


squares = []
for i, k in enumerate(BANKS):
    x = 52 + 56 * i
    squares.append(rect(x, 188, 40, 32, P, 6, MID) + txt(x + 20, 209, k, 14, MUT, weight=600))
    squares.append(g("fade", t_all + 0.25 * i, rect(x, 188, 40, 32, CORAL, 6) + txt(x + 20, 209, k, 14, INK, weight=600)))
figs["ListTrap"] = "\n".join([
    g("up", t_each, alist(14, "Bank A's list")),
    g("up", t_each + 0.3, alist(196, "Bank C's list")),
    g("fade", t_block, rect(24, 42, 130, 26, CORAL, 5) + txt(89, 60, "Mallory: no", 13, INK, weight=600)),
    g("fade", t_c, rect(206, 42, 130, 26, LIME, 5) + txt(271, 60, "Mallory: yes", 13, G, weight=600)),
    # Mallory's payment: it starts under Bank A's list, is refused there, then goes to Bank C
    g("fade", t_try, move(t_thru, -164, 0, rect(222, 92, 98, 28, CORAL, 6) + txt(271, 111, "Mallory pays", 12, INK, weight=600))),
    during(t_try + 0.5, t_thru + 0.2, cross(176, 106, CORAL, 9)),
    g("fade", t_thru + 0.7, tick(336, 106, CORAL, 1.1)),
    g("fade", t_prop, line("M271 120 V140 H200", CORAL, 2.5) + rect(100, 128, 100, 40, P, 8, CORAL)
      + txt(150, 153, "C's block", 13, LW, weight=600)),
    g("fade", t_prop + 0.6, "".join(line(f"M150 168 L{72 + 56 * i} 188", MID, 2) for i in range(5))),
    "".join(squares),
    g("fade", t_all + 1.2, txt(180, 240, f"moved on {NODE_MOVED} of {N} nodes (toy)", 14, CORAL, weight=600)),
    g("up", t_tok, rect(20, 250, 320, 40, P, 9, LIME) + txt(180, 267, "rule in the token contract:", 12, LW)
      + txt(180, 283, f"moved on {RULE_MOVED} of {N} nodes (toy)", 13, LIME, weight=600)),
])

os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    open(os.path.join(OUT, name + ".astro"), "w").write(body + "\n")
print(len(figs), "figures")
