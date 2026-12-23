"""Generate the bc-bft-voting short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/bc-bft-voting/figures.py src/components/shorts/figures/bc-bft-voting
Votes, tallies, proposer order and message counts come from the checked sims in sims/.
Animation timings come from the narration's word timings in
public/shorts/bc-bft-voting/audio/manifest.json; without it, placeholder times are used.
"""
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
import _tm  # noqa: E402
import messages  # noqa: E402
import rounds  # noqa: E402

OUT = sys.argv[1]
SLUG = "bc-bft-voting"
G, P, MID, LW, LIME, CORAL, INK, MUT = "#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59", "#2a0a05", "#c4d8cc"
Q, N = _tm.QUORUM, _tm.N

# ---------- facts from the sims ----------
ORDER = [_tm.proposer(r) for r in range(4)]
assert ORDER == ["V1", "V2", "V3", "V4"] and (Q, N) == (3, 4)
rounds.happy()
PUZ = rounds.puzzle()
assert PUZ["b_votes"] == 2 and PUZ["seen"] == {"V1": 3, "V3": 2, "V4": 2}
ONE = rounds.one_vote()
assert (ONE["V1"], ONE["V3"]) == ("A", "B")
assert rounds.newer_polka().decisions() == {"V1": "B", "V3": "B", "V4": "B"}
_, A_VOTES, B_VOTES = rounds.two_blocks_one_liar()
assert rounds.silent().decisions()["V2"] == "B"
assert rounds.two_liars() == {"V1": "A", "V3": "B"}
M10, M100 = messages.all_to_all(10), messages.all_to_all(100)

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


# ---------- helpers ----------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def during(t_in, t_out, inner):
    return g("out", max(t_out, t_in + 0.4), g("fade", t_in, inner))


def move(t_show, t_move, dx, dy, inner):
    """inner shows at t_show, offset by (dx, dy), and slides home at t_move."""
    return g("fade", t_show, g("move", t_move, inner, f";--dx:{dx:.0f}px;--dy:{dy:.0f}px"))


def pop(t, inner):
    return g("pop", t, inner)


def fade(t, inner):
    return g("fade", t, inner)


def rect(x, y, w, h, fill, rx=6, stroke=None, sw=2, dash=False):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if dash:
        s += ' stroke-dasharray="5 4"'
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{s}/>'


def txt(x, y, s, fs=13, fill=MUT, anchor="middle", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-size="{fs}"{w} fill="{fill}">{esc(s)}</text>'


def circle(x, y, r, fill, stroke=None, sw=2.5):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{s}/>'


def pill(cx, cy, s, w=None, h=26, fill=P, stroke=LIME, ink=LW, fs=13):
    w = w or len(s) * fs * 0.6 + 20
    return rect(cx - w / 2, cy - h / 2, w, h, fill, 8, stroke) + txt(cx, cy + fs * 0.36, s, fs, ink, weight=600)


def cap(s, d, y=284, color=LIME, fs=15):
    return fade(d, txt(180, y, s, fs, color, weight=600))


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    d = ' stroke-dasharray="5 5"' if dash else ""
    return f'<path d="M{x1:g} {y1:g} L{x2:g} {y2:g}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}/>'


def node(x, y, name, liar=False, r=22):
    fill, stroke, ink = (CORAL, CORAL, INK) if liar else (P, LW, LW)
    return circle(x, y, r, fill, stroke) + txt(x, y + 5, name, 15, ink, weight=600)


def block(x, y, name, color=LW, ink=G, w=34, h=30):
    return rect(x - w / 2, y - h / 2, w, h, color, 6) + txt(x, y + 6, name, 17, ink, weight=600)


def lock(x, y, color=LIME, name="", ink=G):
    """A padlock; y is the middle of the body."""
    s = f'<path d="M{x - 6:g} {y - 7:g} v-5 a6 6 0 0 1 12 0 v5" fill="none" stroke="{color}" stroke-width="3"/>'
    s += rect(x - 11, y - 8, 22, 18, color, 4)
    if name:
        s += txt(x, y + 6, name, 13, ink, weight=600)
    return s


def tick(x, y, color=LIME):
    return f'<path d="M{x - 7:g} {y:g} l5 5 l9 -10" fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'


def cross(x, y, color=CORAL):
    return f'<path d="M{x - 6:g} {y - 6:g} l12 12 M{x + 6:g} {y - 6:g} l-12 12" fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round"/>'


def countdown(x, y, w, t, secs, h=10, n=10):
    """A timer bar that empties from the right, starting at t. (The player's shrink class ignores --d.)"""
    out = rect(x, y, w, h, MID, 4)
    sw = w / n
    return out + "".join(g("out", t + secs * (n - 1 - i) / n, rect(x + i * sw, y, sw + 0.5, h, CORAL, 2)) for i in range(n))


def final_tag(x, y):
    return pill(x, y, "final A", 66, 24, LIME, LIME, G)


def fly(a, b, t, shape, frac=0.66, hold=0.55):
    """A message that leaves a at time t, lands on the way to b, then disappears."""
    ex, ey = a[0] + (b[0] - a[0]) * frac, a[1] + (b[1] - a[1]) * frac
    return during(t, t + 0.45 + hold, move(t, t + 0.05, a[0] - ex, a[1] - ey, shape(ex, ey)))


def dot(color):
    return lambda x, y: circle(x, y, 7, color, G, 2)


def slots(x, y, filled, t_each, color=LIME, names=None, size=34, gap=8, ink=G, need=Q):
    """Vote slots. filled: how many fill; t_each: time of each. Slot index need-1 ends the quorum."""
    out = ""
    for i in range(N):
        sx = x + i * (size + gap)
        out += rect(sx, y, size, 28, "none", 6, MID, 2, True)
        if i < filled:
            out += pop(t_each[i], rect(sx, y, size, 28, color, 6) + txt(sx + size / 2, y + 19, names[i], 13, ink, weight=600))
    bx = x + need * (size + gap) - gap / 2
    out += line(bx, y - 7, bx, y + 35, LW, 2.5)
    return out


POS = {"V1": (180, 44), "V2": (306, 136), "V3": (180, 228), "V4": (54, 136)}


def mesh():
    names = list(POS)
    return "".join(line(*POS[a], *POS[b]) for i, a in enumerate(names) for b in names[i + 1:])


def table(liars=()):
    return mesh() + "".join(node(*POS[v], v, v in liars) for v in POS)


def both(*parts):
    return "\n".join(parts)


figs = {}

# ---------- 1 cover ----------
figs["Cover"] = both(
    fade(0.1, table()),
    pop(0.5, block(180, 136, "A", LW, G, 58, 52)),
    "".join(pop(0.9 + 0.15 * i, circle(x + 20, y - 18, 11, G) + tick(x + 20, y - 18)) for i, (x, y) in enumerate(POS[v] for v in ("V1", "V3", "V4"))),
    pop(1.6, lock(180, 98, LIME)),
    pop(1.9, final_tag(180, 180)),
    cap("Vote, vote again, commit.", 2.3),
)

# ---------- 2 the puzzle ----------
t_prop, t_vote, t_call, t_not, t_time, t_mal, t_b, t_can = (
    T(2, "proposes block A", 0.8), T(2, "validators vote", 2.2), T(2, "calls", 4), T(2, "have not heard", 5.6),
    T(2, "time runs out", 7.4), T(2, "Mallory", 8.6), T(2, "proposes block B", 10.2), T(2, "Can B", 12))
figs["FinalForOne"] = both(
    fade(0.1, table()),
    "".join(fly(POS["V1"], POS[v], t_prop, lambda x, y: block(x, y, "A", LW, G, 24, 22)) for v in ("V2", "V3", "V4")),
    "".join(fly(POS[v], POS["V1"], t_vote + 0.15 * i, dot(LIME)) for i, v in enumerate(("V2", "V3", "V4"))),
    pop(t_call, final_tag(268, 44) + tick(315, 44)),
    fade(t_not, txt(54, 180, "not sure", 13, MUT) + txt(180, 268, "not sure", 13, MUT)),
    fade(t_time - 0.4, countdown(24, 188, 60, t_time, 1.2, 8, 8) + countdown(150, 274, 60, t_time, 1.2, 8, 8)),
    fade(t_mal, node(*POS["V2"], "V2", True) + txt(306, 176, "Mallory", 13, CORAL, weight=600)),
    move(t_b, t_b + 0.1, 60, 0, block(246, 136, "B", CORAL, INK)),
    pop(t_can, txt(180, 152, "B final?", 24, CORAL, weight=600)),
)

# ---------- 4 one proposer ----------
t_r, t_turn, t_stake = T(4, "rounds", 1), T(4, "turn passes", 4.6), T(4, "more voting power", 8)
steps = [t_r, t_turn, t_turn + 0.9, t_turn + 1.8]
badge = pill(54, 98, "proposer", 76, 24, LIME, LIME, G)
walk = badge
# nest one move per step, inner first: V1 to V2, V2 to V3, V3 to V4
where = {"V1": (180, 98), "V2": (306, 98), "V3": (180, 190), "V4": (54, 98)}
for i in range(3):
    a, b = where[ORDER[i]], where[ORDER[i + 1]]
    walk = g("move", steps[i + 1], walk, f";--dx:{a[0] - b[0]}px;--dy:{a[1] - b[1]}px")
labels = ""
for i in range(4):
    s = txt(180, 142, f"round {i}", 17, LW, weight=600)
    labels += during(steps[i], steps[i + 1], s) if i < 3 else fade(steps[i], s)
figs["TurnPasses"] = both(
    fade(0.1, table()), fade(max(0.2, t_r - 0.4), rect(128, 122, 104, 30, G, 8)),
    labels, fade(steps[0], walk),
    cap("More voting power, more turns.", t_stake),
)

# ---------- 5 propose ----------
t_turn, t_send, t_sug, t_chk = T(5, "turn", 0.8), T(5, "sends block A", 2), T(5, "suggestion", 4), T(5, "checks the block", 6)
figs["BlockOffered"] = both(
    fade(0.1, table()),
    pop(t_turn, pill(268, 44, "my turn", 70, 24, LIME, LIME, G)),
    pop(t_turn + 0.3, block(180, 90, "A")),
    "".join(move(t_send, t_send + 0.1, POS["V1"][0] - x, 90 - y, block(x, y, "A", LW, G, 30, 26))
            for x, y in ((258, 136), (180, 182), (102, 136))),
    fade(t_sug, txt(180, 140, "a suggestion", 13, MUT)),
    "".join(pop(t_chk + 0.25 * i, circle(x, y, 12, G, LIME, 2) + tick(x, y))
            for i, (x, y) in enumerate(((330, 112), (212, 206), (78, 112)))),
    cap("Offered, not yet agreed.", t_chk + 1),
)

# ---------- 6 prevote ----------
t_tell, t_first, t_more, t_three = T(6, "tells all", 1), T(6, "first vote", 3), T(6, "A polka", 5), T(6, "means three", 9)
TOP = {v: (48 + 88 * i, 46) for i, v in enumerate(("V1", "V2", "V3", "V4"))}
arcs = ""
for i, a in enumerate(TOP):
    for j, b in enumerate(TOP):
        if a != b:
            ax, bx = TOP[a][0], TOP[b][0]
            my = 80 + 22 * abs(i - j)
            arcs += (f'<path class="draw" style="--d:{t_tell + 0.18 * i:.2f}s" pathLength="1" d="M{ax} 70 Q{(ax + bx) / 2 + (6 if i < j else -6)} {my + (10 if i > j else 0)} {bx} 70" '
                     f'fill="none" stroke="{MUT}" stroke-width="1.5"/>')
tv = [t_first + 0.3, t_first + 0.6, t_more + 0.8, t_more + 1.4]
figs["PrevotePolka"] = both(
    fade(0.1, "".join(node(*TOP[v], v) for v in TOP)),
    arcs,
    "".join(fly((TOP[a][0], 68), (TOP[b][0], 68 + 14 * abs(int(a[1]) - int(b[1]))), t_tell + 0.3 * i, dot(LW), 0.85, 0.3)
            for i, a in enumerate(TOP) for b in TOP if a != b),
    fade(0.3, txt(180, 162, "prevotes for A", 14, LW, weight=600)),
    fade(0.3, rect(76, 184, 208, 28, G, 0)),
    slots(80, 184, 4, tv, LIME, list(TOP), 44, 8),
    pop(max(t_three, t_more + 0.9), pill(146, 240, "polka: " + str(Q) + " of " + str(N), 130, 30, LIME, LIME, G, 15)),
    cap("Past the line is a polka.", t_three + 0.6),
)

# ---------- 7 precommit ----------
t_sees, t_second, t_locks, t_said, t_says = (T(7, "sees a polka", 1), T(7, "second vote", 3), T(7, "locks on A", 5),
                                             T(7, "prevote said", 6.6), T(7, "precommit says", 9))
figs["PrecommitLock"] = both(
    fade(0.1, "".join(node(*TOP[v], v) for v in TOP)),
    "".join(pop(t_sees + 0.12 * i, "".join(circle(x - 12 + 12 * k, 82, 4.5, LIME) for k in range(Q))) for i, (x, y) in enumerate(TOP.values())),
    "".join(up for up in (g("fade", t_second + 0.15 * i, g("up", t_second + 0.15 * i, pill(x, 110, "precommit A", 84, 24, P, LIME, LW, 12))) for i, (x, y) in enumerate(TOP.values()))),
    fade(t_second, txt(180, 140, "precommits, sent to everyone", 13, MUT)),
    "".join(g("fade", t_locks + 0.12 * i, g("drop", t_locks + 0.12 * i, lock(x, 164, LIME, "A"))) for i, (x, y) in enumerate(TOP.values())),
    fade(t_said, rect(14, 188, 332, 36, P, 10, MID) + txt(28, 211, "prevote", 14, MUT, "start", 600) + txt(332, 211, "this block looks good", 14, LW, "end")),
    fade(t_says, rect(14, 232, 332, 36, P, 10, LIME) + txt(28, 255, "precommit", 14, LIME, "start", 600) + txt(332, 255, "enough of us agree", 14, LW, "end")),
)

# ---------- 8 commit ----------
t_coll, t_com, t_fin, t_nob, t_inst = (T(8, "collects", 0.8), T(8, "commits the block", 3), T(8, "means final", 4.4),
                                       T(8, "Nobody waits", 5.6), T(8, "instant finality", 8))


def chain_block(x, name, color=MID, ink=MUT):
    return rect(x, 130, 62, 50, color, 8) + txt(x + 31, 161, name, 15, ink, weight=600)


figs["CommitFinal"] = both(
    fade(0.1, txt(180, 22, "V1 counts precommits for A", 14, LW, weight=600)),
    slots(80, 36, 3, [t_coll, t_coll + 0.5, t_coll + 1], LIME, ["V1", "V2", "V3"], 44, 8),
    fade(0.3, chain_block(26, "older") + chain_block(112, "parent") + line(88, 155, 112, 155, LW, 3)),
    fade(t_com, line(174, 155, 198, 155, LW, 3)),
    move(t_com, t_com + 0.15, 0, -54, chain_block(198, "A", LIME, G)),
    pop(t_fin, lock(229, 205, LIME) + txt(229, 232, "final", 14, LIME, weight=600)),
    fade(t_nob, rect(284, 130, 62, 50, "none", 8, MID, 2, True) + txt(315, 160, "next", 13, MUT) + txt(315, 204, "not needed", 13, MUT)),
    cap("Final at once.", t_inst),
)

# ---------- 9 one vote ----------
t_one, t_three, t_next, t_forb, t_two, t_gone = (T(9, "only one vote", 1.2), T(9, "hears three", 3.4), T(9, "next round", 5.6),
                                                 T(9, "vote for B", 7.2), T(9, "Two blocks", 8.6), T(9, "safety is gone", 10))
figs["OneVote"] = both(
    fade(0.1, rect(8, 10, 344, 34, P, 10, CORAL) + txt(180, 32, "one vote, no memory", 14, CORAL, weight=600)),
    fade(t_one, txt(14, 70, "round 0", 14, MUT, "start", 600)),
    fade(t_one, rect(80, 80, 200, 28, G, 0)),
    slots(84, 80, 3, [t_three, t_three + 0.3, t_three + 0.6], LW, ["V1", "V2", "V3"], 42, 8),
    pop(t_three + 1.1, final_tag(314, 94)),
    fade(t_next, txt(14, 140, "round 1", 14, MUT, "start", 600)),
    fade(t_next, slots(84, 150, 3, [t_forb, t_forb + 0.3, t_forb + 0.6], CORAL, ["V2", "V3", "V4"], 42, 8, INK)),
    pop(t_forb + 1.1, pill(314, 164, "final B", 66, 24, CORAL, CORAL, INK)),
    fade(t_two, line(180, 198, 110, 232, LW, 3) + line(180, 198, 250, 232, CORAL, 3) + circle(180, 198, 7, LW)
         + block(96, 244, "A", LW, G, 44, 32) + block(264, 244, "B", CORAL, INK, 44, 32)),
    cap("Two histories: safety is gone.", t_gone, color=CORAL),
)

# ---------- 10 the lock ----------
t_need, t_had, t_off, t_no, t_two, t_short = (T(10, "needed three", 1.4), T(10, "V3 is locked", 3.4), T(10, "Mallory offers", 6),
                                              T(10, "says no", 7.4), T(10, "only two", 8.6), T(10, "one short", 11))
LP = {"V1": (58, 56), "V3": (58, 150), "V2": (302, 56), "V4": (302, 150)}
figs["PromiseLock"] = both(
    fade(0.1, "".join(node(*LP[v], v, v == "V2") for v in LP)),
    fade(0.3, txt(302, 98, "Mallory", 13, CORAL, weight=600)),
    pop(0.6, final_tag(130, 56)),
    pop(t_need, txt(130, 86, str(Q) + " precommits", 13, MUT)),
    g("fade", t_had, g("drop", t_had, lock(94, 152, LIME, "A"))),
    fly(LP["V2"], LP["V3"], t_off, lambda x, y: block(x, y, "B", CORAL, INK, 28, 26), 0.72, 0.8),
    fly(LP["V2"], LP["V4"], t_off, lambda x, y: block(x, y, "B", CORAL, INK, 28, 26), 0.6, 0.8),
    g("fade", t_no, g("shake", t_no, pill(96, 112, "no, I locked A", 110, 28, P, LIME, LW))),
    fade(t_two, txt(180, 206, "prevotes for B", 14, LW, weight=600)),
    fade(t_two, slots(80, 216, PUZ["b_votes"], [t_two + 0.2, t_two + 0.6], CORAL, ["V2", "V4"], 44, 8, INK)),
    cap("One short of three.", t_short, color=LIME),
)

# ---------- 11 the late vote ----------
t_saw, t_sent, t_pass, t_third, t_commit = (T(11, "saw only two", 1), T(11, "Mallory sent", 2.8), T(11, "pass signed", 5.6),
                                            T(11, "third one", 7.4), T(11, "commit A too", 8.8))


def tally(y, who, t_two, t_third):
    out = node(34, y, who)
    for i, nm in enumerate(("V1", "V3")):
        out += pop(t_two + 0.25 * i, rect(68 + 48 * i, y - 14, 42, 28, LIME, 6) + txt(89 + 48 * i, y + 5, nm, 13, G, weight=600))
    out += rect(164, y - 14, 42, 28, "none", 6, MID, 2, True)
    out += pop(t_third, rect(164, y - 14, 42, 28, CORAL, 6) + txt(185, y + 5, "V2", 13, INK, weight=600))
    return out


figs["LateVote"] = both(
    fade(0.1, node(180, 46, "V2", True) + node(318, 46, "V1") + txt(180, 86, "Mallory", 13, CORAL, weight=600)),
    fade(t_saw, txt(137, 118, "precommits for A", 13, MUT)),
    tally(146, "V3", t_saw, t_third),
    tally(206, "V4", t_saw + 0.2, t_third + 0.2),
    fly((180, 46), (318, 46), t_sent, dot(CORAL), 0.78, 0.9),
    fade(t_sent, line(208, 46, 290, 46, CORAL, 2, True) + txt(249, 34, "to V1 only", 13, CORAL)),
    fly((318, 46), (186, 146), t_pass, dot(CORAL), 0.9, 0.9),
    fly((318, 46), (186, 206), t_pass + 0.2, dot(CORAL), 0.92, 0.9),
    fade(t_pass, txt(318, 92, "passes it on", 13, MUT)),
    pop(t_commit, final_tag(268, 146)),
    pop(t_commit + 0.2, final_tag(268, 206)),
    cap("Everyone agrees on A.", t_commit + 0.7),
)

# ---------- 12 a newer polka ----------
t_only, t_noth, t_next, t_move, t_wait = (T(12, "only V1 sees", 0.8), T(12, "nothing is committed", 3), T(12, "Next round", 4.6),
                                          T(12, "newer polka", 6.6), T(12, "wait for the precommits", 9))
figs["NewerPolka"] = both(
    fade(0.1, node(48, 66, "V1")),
    fade(t_only, txt(14, 22, "round 0", 14, MUT, "start", 600)),
    fade(t_only, txt(120, 52, "polka for A", 13, LIME, "start")),
    fade(t_only, "".join(circle(127 + 16 * k, 70, 6, LW) for k in range(Q))),
    during(t_only + 0.5, t_move + 0.6, lock(92, 68, LW, "A")),
    pop(t_move + 0.9, lock(92, 68, LIME, "B")),
    pop(t_noth, pill(280, 66, "no commit", 90, 28, P, MID, MUT)),
    fade(t_next, line(14, 108, 346, 108, MID, 2, True) + txt(72, 132, "round 1: prevotes for B", 14, MUT, "start", 600)),
    "".join(fade(t_next + 0.4 + 0.3 * i, node(100 + 80 * i, 170, v, v == "V2") + block(100 + 80 * i, 214, "B", LW, G, 30, 26))
            for i, v in enumerate(("V2", "V3", "V4"))),
    pop(t_move, pill(180, 250, "newer polka", 110, 26, LIME, LIME, G)),
    fade(t_move + 0.3, f'<path d="M122 250 Q40 238 46 98" fill="none" stroke="{LIME}" stroke-width="2.5"/><path d="M39 108 L46 96 L54 107" fill="none" stroke="{LIME}" stroke-width="2.5"/>'),
    cap("Only precommits commit.", t_wait),
)

# ---------- 13 one liar ----------
t_tell, t_offer, t_butb, t_a, t_b, t_once = (T(13, "different things", 1), T(13, "offers A", 2.6), T(13, "but B", 4.4),
                                             T(13, "A reaches", 6.6), T(13, "B stops", 8), T(13, "Honest validators", 9.2))
SP = {"V2": (180, 42), "V1": (46, 92), "V3": (136, 124), "V4": (300, 100)}
figs["LiarSplit"] = both(
    fade(0.1, "".join(line(*SP["V2"], *SP[v]) for v in ("V1", "V3", "V4"))),
    fade(0.1, "".join(node(*SP[v], v, v == "V2") for v in SP)),
    fade(t_tell, txt(260, 40, "Mallory", 13, CORAL, weight=600)),
    move(t_offer, t_offer + 0.1, 90, -26, block(90, 68, "A", LW, G, 28, 26)),
    move(t_offer, t_offer + 0.1, 24, -40, block(156, 80, "A", LW, G, 28, 26)),
    move(t_butb, t_butb + 0.1, -62, -30, block(242, 72, "B", CORAL, INK, 28, 26)),
    fade(t_a, txt(14, 171, "A", 18, LW, "start", 600)),
    fade(t_a, slots(56, 152, A_VOTES, [t_a, t_a + 0.25, t_a + 0.5], LIME, ["V1", "V3", "V2"], 44, 8)),
    pop(t_a + 0.9, tick(310, 166)),
    fade(t_b, txt(14, 223, "B", 18, CORAL, "start", 600)),
    fade(t_b, slots(56, 204, B_VOTES, [t_b, t_b + 0.3], CORAL, ["V4", "V2"], 44, 8, INK)),
    pop(t_b + 0.8, cross(310, 218)),
    cap("One polka per round, at most.", t_once + 0.6),
)

# ---------- 14 silent proposer ----------
t_quiet, t_timer, t_nil, t_next, t_longer = (T(14, "goes quiet", 0.8), T(14, "timer runs", 3), T(14, "vote for nothing", 4.4),
                                             T(14, "next validator", 6.6), T(14, "waits a little longer", 8.6))
SL = {v: (48 + 88 * i, 52) for i, v in enumerate(("V1", "V2", "V3", "V4"))}
badge = pill(SL["V2"][0], 100, "proposer", 76, 24, LIME, LIME, G)
figs["SilentTurn"] = both(
    fade(0.1, "".join(node(*SL[v], v) for v in SL)),
    g("fade", 0.3, g("move", t_next, badge, ";--dx:-88px;--dy:0px")),
    pop(t_quiet, circle(48, 52, 23, MID, MUT) + txt(48, 57, "V1", 15, MUT, weight=600) + txt(84, 26, "z z", 14, CORAL, weight=600)),
    fade(t_timer - 0.6, countdown(20, 128, 320, t_timer, 1.6, 10, 16)),
    "".join(during(t_nil + 0.2 * i, t_next + 0.4, pill(SL[v][0], 162, "nil", 46, 26, P, MUT, MUT)) for i, v in enumerate(("V2", "V3", "V4"))),
    "".join(move(t_next + 0.5, t_next + 0.6, SL["V2"][0] - SL[v][0], -76, block(SL[v][0], 162, "B")) for v in ("V3", "V4")),
    pop(t_next + 0.4, block(SL["V2"][0], 162, "B")),
    fade(t_longer, txt(20, 204, "wait in each new round", 13, MUT, "start")),
    "".join(fade(t_longer + 0.3 * i, g("grow", t_longer + 0.3 * i, rect(90, 214 + 18 * i, 90 + 70 * i, 12, LIME if i else LW, 5))
                 + txt(20, 224 + 18 * i, "round " + str(i), 12, MUT, "start")) for i in range(3)),
    cap("Nobody waits forever.", t_longer + 1.2, y=290),
)

# ---------- 15 two liars ----------
t_two, t_a, t_b, t_both, t_proof = (T(15, "two liars out", 1.2), T(15, "for A", 5),
                                             T(15, "for B", 7), T(15, "Both blocks", 8.5), T(15, "signed both", 10))
TL = {"V1": (52, 130), "V3": (308, 130), "V2": (180, 62), "V4": (180, 198)}
figs["TwoLiars"] = both(
    fade(0.1, "".join(line(*TL[a], *TL[b]) for a in ("V1", "V3") for b in ("V2", "V4"))),
    fade(0.1, "".join(node(*TL[v], v) for v in TL)),
    pop(t_two, node(*TL["V2"], "V2", True) + node(*TL["V4"], "V4", True)),
    fade(t_two, txt(180, 24, "half the votes are Mallory's", 14, CORAL, weight=600)),
    "".join(fly(TL[s], TL["V1"], t_a + 0.15 * i, lambda x, y: block(x, y, "A", LW, G, 24, 22), 0.6) for i, s in enumerate(("V2", "V4"))),
    "".join(fly(TL[s], TL["V3"], t_b + 0.15 * i, lambda x, y: block(x, y, "B", CORAL, INK, 24, 22), 0.6) for i, s in enumerate(("V2", "V4"))),
    pop(t_a + 0.9, lock(96, 130, LIME, "A")),
    pop(t_b + 0.9, lock(264, 130, CORAL, "B", INK)),
    pop(t_both, final_tag(52, 178)),
    pop(t_both + 0.2, pill(308, 178, "final B", 66, 24, CORAL, CORAL, INK)),
    g("fade", t_proof, g("up", t_proof, rect(20, 228, 320, 32, P, 10, CORAL) + txt(180, 249, "signed by V2 and V4: A and B", 14, LW, weight=600))),
    cap("Fork, with proof of who lied.", t_proof + 0.9),
)

# ---------- 16 the price ----------
t_every, t_ten, t_hund, t_hot, t_line = (T(16, "every validator", 0.6), T(16, "Ten validators", 3.4), T(16, "A hundred", 5.6),
                                         T(16, "HotStuff", 8), T(16, "straight line", 11))
ring = [(180 + 92 * math.cos(2 * math.pi * i / 10 - math.pi / 2), 110 + 92 * math.sin(2 * math.pi * i / 10 - math.pi / 2)) for i in range(10)]
edges = ""
for k in range(1, 6):
    for i in range(10 if k < 5 else 5):
        a, b = ring[i], ring[(i + k) % 10]
        edges += (f'<path class="draw" style="--d:{t_every + 0.3 * k:.2f}s" pathLength="1" d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}" '
                  f'fill="none" stroke="{CORAL}" stroke-width="1.2"/>')
assert edges.count("<path") * 2 == M10
star = "".join(line(180, 110, *p, LIME, 2) for p in ring) + circle(180, 110, 16, LIME) + txt(180, 115, "L", 15, G, weight=600)
figs["SquareCost"] = both(
    g("out", t_hot, edges),
    fade(t_hot + 0.2, star),
    fade(0.2, "".join(circle(x, y, 9, P, LW) for x, y in ring)),
    fade(t_ten, rect(8, 218, 166, 40, P, 10, MID) + txt(91, 243, "10: " + format(M10, ",") + " msgs", 15, LW, weight=600)),
    pop(t_hund, rect(186, 218, 166, 40, P, 10, CORAL) + txt(269, 243, "100: " + format(M100, ",") + " msgs", 15, CORAL, weight=600)),
    during(t_hot - 3, t_hot, txt(180, 284, "all to all", 15, CORAL, weight=600)),
    cap("Through a leader: a straight line.", t_line - 1.2),
)

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, body in figs.items():
    assert "{" not in body and "}" not in body, name
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(body + "\n")
print(len(figs), "figures")
