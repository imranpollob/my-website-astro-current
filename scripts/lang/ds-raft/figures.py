"""Generate the ds-raft short's figures (inner SVG only, no braces).

Usage: ~/.cache/bc-venv/bin/python -s scripts/lang/ds-raft/figures.py src/components/shorts/figures/ds-raft
Walk states come from sims/story.py, toy numbers from sims/safety.out and sims/timers.out.
Animation timings come from the narration's word timings in public/shorts/ds-raft/audio/manifest.json;
without it, placeholders are used.
"""
import contextlib
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "sims"))
with contextlib.redirect_stdout(io.StringIO()):
    import story  # noqa: E402

OUT = sys.argv[1]
SLUG = "ds-raft"
G, P, MID, LW, LIME, CORAL, INK, MUT = ("#00463c", "#003a32", "#0f5a4d", "#e6f5c8", "#b9e769", "#ff6f59",
                                        "#2a0a05", "#c4d8cc")


# ---------- numbers from the sims ----------
def one(name, pattern):
    text = open(os.path.join(HERE, "sims", name + ".out")).read()
    found = re.findall(pattern, text)
    assert len(found) == 1, (pattern, found)
    return int(found[0])


RUNS = one("safety", r"(\d+) runs without the vote check")
LOST = one("safety", r"without the vote check: (\d+) runs lost")
SAME = one("timers", r"same wait, 150 ms: (\d+) in 100")
RANDOM = one("timers", r"random wait, 150 to 300 ms: (\d+) in 100")
assert (RUNS, LOST, SAME, RANDOM) == (300, 262, 98, 7)  # the words on cards 7 and 12

W = story.W
AFTER = W["after_commit"]
CUT = W["during_cut"]
assert AFTER[3] == [101, 102, 103] and AFTER[5] == [101, 102]
assert CUT[3][-1] == 104 and CUT[2][-1] == 204 and CUT[5][-1] == 204
assert sorted(W["election_votes"]) == [2, 4, 5] and all(W["election_votes"].values())
assert story.STALE == {1: False, 2: False, 4: False}
assert story.NAIVE["lost"] and story.SAFE["s5_won"] is False
# the two blocks that share a height are shown as 104 A and 104 B
NAME_A, NAME_B = "104 A", "104 B"

# ---------- narration timings ----------
MAN = os.path.join(ROOT, "public", "shorts", SLUG, "audio", "manifest.json")
YML = os.path.join(ROOT, "src", "content", "shorts", SLUG + ".yaml")
CARDS = json.load(open(MAN))["cards"] if os.path.exists(MAN) else []
TITLES = []
if os.path.exists(YML):
    TITLES = [l.split("title:", 1)[1].strip().strip('"') for l in open(YML).read().split("\n")
              if re.match(r"  (- |  )title:", l)]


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
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("{", "&#123;").replace("}", "&#125;")


def g(cls, d, inner, extra=""):
    return f'<g class="{cls}" style="--d:{d:.2f}s{extra}">{inner}</g>'


def fade(d, inner):
    return g("fade", d, inner)


def pop(d, inner):
    return g("pop", d, inner)


def during(t_in, t_out, inner):
    """Shows from t_in and leaves at t_out."""
    return g("out", max(t_out, t_in + 0.7), fade(t_in, inner))


def move(t_show, t_move, dx, dy, inner, dur=None):
    extra = f";--dx:{dx:g}px;--dy:{dy:g}px" + (f";animation-duration:{dur:g}s" if dur else "")
    return fade(t_show, g("move", t_move, inner, extra))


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


def path(d, color=MID, w=2, dash=False):
    s = ' stroke-dasharray="6 5"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{s}/>'


def line(x1, y1, x2, y2, color=MID, w=2, dash=False):
    return path(f"M{x1:g} {y1:g} L{x2:g} {y2:g}", color, w, dash)


def drawn(d, delay, color=LW, w=2.5):
    return f'<path class="draw" style="--d:{delay:.2f}s" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def cross(x, y, r=8, color=CORAL, w=4):
    return path(f"M{x - r:g} {y - r:g} l{2 * r} {2 * r} M{x + r:g} {y - r:g} l{-2 * r} {2 * r}", color, w)


def chip(cx, cy, w, s, fill=LIME, ink=G, fs=13, h=24, stroke=None):
    return rect(cx - w / 2, cy - h / 2, w, h, fill, 6, stroke) + bold(cx, cy + fs * 0.36, s, fs, ink)


def caption(s, d, color=LIME, y=290, fs=14):
    return fade(d, txt(180, y, s, fs, color, weight=600))


# ---------- the cast on a ring, in the same places on every card ----------
POS = {1: (180, 44), 2: (296, 122), 3: (256, 224), 4: (104, 224), 5: (64, 122)}
NW, NH = 68, 46


def node(i, sub="", state="idle"):
    cx, cy = POS[i]
    fill, stroke, ink, dash = {"idle": (P, MID, LW, False), "lead": (LIME, LIME, G, False),
                               "cand": (P, LW, LW, False), "dead": (G, CORAL, CORAL, True),
                               "stale": (P, CORAL, LW, False)}[state]
    out = rect(cx - NW / 2, cy - NH / 2, NW, NH, fill, 11, stroke, 2.5, dash)
    out += bold(cx, cy - 3, f"S{i}", 16, ink)
    if sub:
        out += bold(cx, cy + 15, sub, 12, ink)
    return out


def states(i, steps):
    """A node that changes over time: steps = [(time, sub, state), ...]; the first time is ignored."""
    out = ""
    for k, (t, sub, state) in enumerate(steps):
        inner = node(i, sub, state)
        if k:
            inner = fade(t, inner)
        if k + 1 < len(steps):
            inner = g("out", steps[k + 1][0], inner)
        out += inner
    return out


def between(a, b, f):
    (x1, y1), (x2, y2) = POS[a], POS[b]
    return x1 + (x2 - x1) * f, y1 + (y2 - y1) * f


def send(a, b, t, label, w=44, fill=LW, ink=G, dur=0.8):
    """A message that leaves node a at t, travels to node b and is gone on arrival."""
    x1, y1 = between(a, b, 0.3)
    x2, y2 = between(a, b, 0.7)
    body = chip(x2, y2, w, label, fill, ink, 12, 22)
    return g("out", t + dur + 0.2, move(t, t + 0.05, x1 - x2, y1 - y2, body, dur))


def link(a, b, color=MID, w=2, dash=False):
    x1, y1 = between(a, b, 0.0)
    x2, y2 = between(a, b, 1.0)
    return line(x1, y1, x2, y2, color, w, dash)


FULL_RING = "".join(link(a, b) for a, b in ((1, 2), (2, 3), (3, 4), (4, 5), (5, 1)))


def cells(x, y, labels, w=30, h=24, fill=LIME, ink=G, gap=4, fs=12):
    return "".join(rect(x + (w + gap) * k, y, w, h, fill, 4) + bold(x + (w + gap) * k + w / 2, y + h / 2 + 4, s, fs, ink)
                   for k, s in enumerate(labels))


def blk(cx, cy, label, kind="done", w=46):
    """A small block: done (committed), wait (stored, not committed), bad (about to be thrown away)."""
    fill, stroke, ink, dash = {"done": (LIME, LIME, G, False), "wait": (G, LW, LW, True),
                               "bad": (G, CORAL, CORAL, True)}[kind]
    return rect(cx - w / 2, cy - 11, w, 22, fill, 5, stroke, 2, dash) + bold(cx, cy + 4, label, 12, ink)


# ---------- the log table: one row per server ----------
CELL_W, CELL_H = 50, 32


def cellx(k):
    return 80 + 56 * k


def rowy(i, top=24):
    return top + 40 * (i - 1)


def rowname(i, state="idle", top=24):
    fill, stroke, ink, dash = {"idle": (P, MID, LW, False), "lead": (LIME, LIME, G, False),
                               "cand": (P, LW, LW, False), "dead": (G, CORAL, CORAL, True)}[state]
    y = rowy(i, top)
    return rect(10, y, 56, CELL_H, fill, 8, stroke, 2.5, dash) + bold(38, y + 21, f"S{i}", 15, ink)


def cell(i, k, label, kind="done", top=24):
    fill, stroke, ink, dash = {"done": (LIME, LIME, G, False), "wait": (P, LW, LW, True),
                               "lost": (G, CORAL, CORAL, True), "slot": (G, MID, MUT, True),
                               "t1": (MID, MID, LW, False), "t2": (LW, LW, G, False),
                               "t3": (CORAL, CORAL, INK, False), "t4": (LIME, LIME, G, False)}[kind]
    x, y = cellx(k), rowy(i, top)
    return rect(x, y, CELL_W, CELL_H, fill, 6, stroke, 2, dash) + (bold(x + CELL_W / 2, y + 21, label, 14, ink) if label else "")


figs = {}

# ---------- 1. Cover ----------
p = [link(1, b, MID, 2.5) for b in (2, 3, 4, 5)]
p.append(node(1, "leader", "lead"))
for i in (2, 3, 4, 5):
    p.append(node(i, "follower"))
p.append(pop(0.4, rect(124, 118, 112, 54, P, 10, LIME) + txt(180, 134, "one log", 13, LIME, weight=600)
             + cells(130, 141, ["101", "102", "103"])))
for n, b in enumerate((2, 3, 4, 5)):
    p.append(send(1, b, 0.9 + 0.15 * n, "beat", 36, LIME, G, 0.9))
p.append(caption("five servers, one agreed order", 2.2, y=284, fs=15))
figs["Cover"] = p

# ---------- 2. The quiet sequencer ----------
t_tx = T(2, "puts transactions", 2.0)
t_blk = T(2, "makes blocks", 3.5)
t_spare = T(2, "Spare machines", 4.5)
t_silent = T(2, "S1 falls silent", 6.0)
t_wait = T(2, "If the spares wait", 7.5)
t_stall = T(2, "payment stalls", 9.0)
t_jump = T(2, "jumps in", 10.5)
t_cut = T(2, "cut off", 11.5)
t_two = T(2, "two chains", 13.0)
t_who = T(2, "Who decides", 14.0)
p = [states(1, [(0, "sequencer", "lead"), (t_silent + 0.2, "silent", "dead"), (t_cut + 0.3, "still alive", "lead")])]
for i in (2, 4, 5):
    p.append(states(i, [(0, "", "idle"), (t_spare, "spare", "idle")]))
p.append(states(3, [(0, "", "idle"), (t_spare, "spare", "idle"), (t_jump + 0.3, "I lead!", "lead")]))
p.append(g("out", t_silent, move(t_tx - 0.1, t_tx, -90, 8, chip(72, 40, 84, "Alice pays", LW, G, 12), dur=0.9)))
p.append(g("out", t_silent, pop(t_blk, blk(252, 32, "101", "done", 40))))
p.append(during(t_wait, t_jump, txt(180, 136, "wait?", 18, LW, weight=600)))
p.append(during(t_stall, t_jump, chip(180, 164, 130, "payment stalls", CORAL, INK, 13, 28)))
p.append(fade(t_cut, line(16, 86, 344, 86, CORAL, 3, True) + bold(34, 78, "cut", 13, CORAL)))
p.append(pop(t_two, blk(246, 32, "101 A", "bad") + blk(298, 32, "102 A", "bad")))
p.append(pop(t_two + 0.3, blk(238, 268, "101 B", "bad") + blk(290, 268, "102 B", "bad")))
p.append(pop(t_who, bold(180, 160, "who leads?", 20, CORAL)))
figs["QuietSequencer"] = p

# ---------- 4. One log ----------
t_list = T(4, "numbered list", 0.6)
t_keep = T(4, "keeps that list", 2.5)
t_run = T(4, "runs the commands", 5.0)
t_reach = T(4, "reach the same state", 7.0)
t_cook = T(4, "cooks", 8.5)
t_same = T(4, "same steps give", 11.5)
t_die = T(4, "one server can die", 13.0)
t_carry = T(4, "carry on", 14.5)
CMDS = ["+5", "-2", "+4"]
VALS = [sum(int(c) for c in CMDS[:k]) for k in range(len(CMDS) + 1)]  # the state after each command
p = [txt(161, 16, "the log", 13, MUT, weight=600), txt(310, 16, "state", 13, MUT, weight=600)]
ROWS = {1: 28, 2: 88, 3: 148}


def srow(i, y):
    return rect(10, y, 54, 36, P, 8, MID, 2.5) + bold(37, y + 24, f"S{i}", 15, LW)


def cmd(i, k, t):
    x = 74 + 58 * k
    return pop(t, rect(x, ROWS[i], 52, 36, LIME, 7) + bold(x + 26, ROWS[i] + 24, CMDS[k], 16, G))


for i, y in ROWS.items():
    p.append(srow(i, y))
    p.append("".join(rect(74 + 58 * k, y, 52, 36, "none", 7, MID, 1.5) for k in range(3)))
for k in range(3):
    p.append(cmd(1, k, t_list + 0.3 * k))
    for n, i in enumerate((2, 3)):
        x = 74 + 58 * k
        body = rect(x, ROWS[i], 52, 36, LIME, 7) + bold(x + 26, ROWS[i] + 24, CMDS[k], 16, G)
        p.append(move(t_keep + 0.25 * k + 0.1 * n, t_keep + 0.25 * k + 0.1 * n + 0.05, 0, ROWS[1] - ROWS[i], body, dur=0.6))
step = max(0.55, (t_reach - t_run) / 3)
for i, y in ROWS.items():
    for k, v in enumerate(VALS):
        inner = rect(278, y, 66, 36, P, 8, LW if v else MID, 2) + bold(311, y + 25, str(v), 18, LIME if v else MUT)
        if k:
            inner = fade(t_run + step * (k - 1) + 0.15, inner)
        if k < 3:
            inner = g("out", t_run + step * k, inner)
        p.append(inner)
p.append(fade(t_cook, chip(180, 214, 190, "same recipe, same dish", P, LW, 13, 30, MID)))
p.append(fade(t_same, txt(180, 248, "same steps, same result", 14, LIME, weight=600)))
p.append(pop(t_die, rect(10, 88, 340, 36, G, 8, CORAL, 2.5, True) + bold(180, 112, "S2 is down", 15, CORAL)))
p.append(pop(t_carry, bold(264, 52, "✓", 18, LIME) + bold(264, 172, "✓", 18, LIME)))
p.append(caption("S1 and S3 carry on", t_carry + 0.4, y=284))
figs["OneLog"] = p

# ---------- 5. Terms ----------
t_num = T(5, "numbers its leaderships", 0.5)
t_each = T(5, "Each one is a term", 2.0)
t_one = T(5, "at most one leader", 4.5)
t_none = T(5, "Some terms have none", 6.5)
t_next = T(5, "the next one starts", 8.5)
t_big = T(5, "bigger term number", 10.5)
t_cap = T(5, "captain's", 13.0)
SEG = [(12, "term 7", "S1 leads"), (96, "term 8", "S3 leads"), (180, "term 9", "no leader"), (264, "term 10", "S2 leads")]


def segment(n):
    x, name, who = SEG[n]
    bad = who == "no leader"
    return (rect(x, 58, 82, 62, P, 10, CORAL if bad else LIME, 2.5, bad) + bold(x + 41, 82, name, 15, CORAL if bad else LW)
            + bold(x + 41, 106, who, 13, CORAL if bad else LIME))


p = [fade(t_num, txt(180, 32, "time runs to the right →", 13, MUT, weight=600) + line(12, 132, 348, 132, MID, 2))]
p.append(pop(t_each, segment(0)))
p.append(pop(t_each + 1.2, segment(1)))
p.append(pop(t_none, segment(2)))
p.append(pop(t_next, segment(3)))
p.append(fade(t_one, txt(180, 156, "one term, one leader at most", 14, LW, weight=600)))


def s5box(label, color=MID, ink=LW):
    return rect(122, 204, 116, 50, P, 11, color, 2.5) + bold(180, 224, "S5", 15, ink) + bold(180, 244, label, 13, ink)


p.append(fade(t_one, g("out", t_big + 0.9, s5box("on term 7"))))
p.append(move(t_big - 0.1, t_big, 130, 0, chip(180, 184, 66, "term 10", LIME, G, 12), dur=0.9))
p.append(fade(t_big + 1.1, s5box("on term 10", LIME, LIME)))
p.append(caption("a term number only goes up", t_cap, y=286))
figs["Terms"] = p

# ---------- 6. Five sequencers ----------
t_five = T(6, "five sequencer machines", 0.5)
t_trust = T(6, "trust each other", 2.0)
t_lead = T(6, "S1 leads", 3.0)
t_foll = T(6, "keep copies", 5.0)
t_beat = T(6, "steady heartbeat", 7.0)
t_stay = T(6, "stay put", 9.0)
t_pick = T(6, "Raft picks", 10.5)
p = [FULL_RING]
p.append(states(1, [(0, "", "idle"), (t_lead, "leader", "lead")]))
for i in (2, 3, 4, 5):
    p.append(states(i, [(0, "", "idle"), (t_lead + 0.4, "follower", "idle")]))
p.append(during(t_five, t_beat - 0.3, chip(180, 122, 118, "one team", P, LW, 13, 28, MID)))
p.append(during(t_trust, t_beat - 0.3, txt(180, 156, "machines trust", 13, LIME, weight=600) + txt(180, 174, "each other", 13, LIME, weight=600)))
for i in (2, 3, 4, 5):
    cx, cy = POS[i]
    p.append(pop(t_foll + 0.15 * i, cells(cx - 15, cy + 26, ["101"], 30, 20)))
for k in range(2):
    for i in (2, 3, 4, 5):
        p.append(send(1, i, t_beat + 1.2 * k, "beat", 36, LIME, G, 0.9))
for i in (2, 3, 4, 5):
    cx, cy = POS[i]
    p.append(pop(t_stay + 0.1 * i, bold(cx + 40, cy - 16, "✓", 16, LIME)))
p.append(caption("Raft chooses the one in charge", t_pick, y=290))
figs["FiveSequencers"] = p

# ---------- 7. Timers ----------
t_crash = T(7, "S1 crashes", 0.5)
t_rand = T(7, "random time", 3.0)
t_end = T(7, "wait ends first", 5.0)
t_why = T(7, "Why random", 6.0)
t_together = T(7, "wake together", 7.0)
t_split = T(7, "nobody wins", 9.0)
t_toy = T(7, "In our toy", 10.5)
t_same = T(7, "equal waits", 11.5)
t_spread = T(7, "Random waits", 14.0)
p = [FULL_RING]
p.append(states(1, [(0, "leader", "lead"), (t_crash + 0.3, "crashed", "dead")]))
for i in (2, 4, 5):
    p.append(node(i, "waiting"))
p.append(states(3, [(0, "waiting", "idle"), (t_end + 0.2, "runs!", "cand")]))
for i in (2, 3, 4, 5):
    p.append(send(1, i, max(0.2, t_crash - 1.1), "beat", 36, LIME, G, 0.8))
# election timers: illustrative waits between 150 and 300 ms; S3's is the shortest
WAITS = {2: 270, 3: 165, 4: 240, 5: 210}
start = t_rand
for i, ms in WAITS.items():
    cx, cy = POS[i]
    width = 66 * ms / 300
    dur = max(1.2, (t_end - start) * ms / WAITS[3])
    bar = (f'<rect class="shrink" style="animation-delay:{start:.2f}s;animation-duration:{dur:.2f}s" '
           f'x="{cx - 33:g}" y="{cy + 27:g}" width="{width:g}" height="8" rx="3" fill="{LIME}"/>')
    p.append(fade(start, rect(cx - 33, cy + 27, 66, 8, MID, 3) + bar))
p.append(during(t_rand, t_why, txt(180, 130, "waits from", 13, MUT) + txt(180, 148, "150 to 300 ms", 14, LW, weight=600)))
p.append(during(t_together, t_split, txt(180, 122, "two at once?", 14, CORAL, weight=600) + txt(180, 146, "votes split", 14, LW)))
p.append(during(t_split, t_toy, chip(180, 134, 132, "2 votes, 2 votes", CORAL, INK, 13, 28) + txt(180, 168, "no majority", 14, CORAL, weight=600)))
p.append(fade(t_toy, txt(180, 108, "toy: first vote fails", 13, MUT)))
p.append(fade(t_same + 0.3, txt(180, 138, "equal waits", 13, LW) + txt(180, 158, f"{SAME} in 100", 17, CORAL, weight=600)))
p.append(fade(t_spread + 0.3, txt(180, 182, "random waits", 13, LW) + txt(180, 202, f"{RANDOM} in 100", 17, LIME, weight=600)))
p.append(caption("spread the waits out", t_spread + 1.0, y=290))
figs["Timers"] = p

# ---------- 8. Votes ----------
t_move = T(8, "moves to term", 0.3)
t_self = T(8, "votes for itself", 2.0)
t_ask = T(8, "asks the others", 3.5)
t_vote = T(8, "one vote per term", 5.5)
t_mem = T(8, "remembers it", 7.0)
t_s2 = T(8, "S2 says yes", 9.0)
t_s4 = T(8, "S4 says yes", 10.0)
t_three = T(8, "three of five", 11.0)
t_lead = T(8, "S3 is leader", 12.0)
t_hb = T(8, "sends a heartbeat", 13.0)
t_rest = T(8, "the rest follow", 14.0)
p = [FULL_RING, node(1, "crashed", "dead")]
p.append(states(3, [(0, "term 1", "cand"), (t_move + 0.4, "term 2", "cand"), (t_lead + 0.3, "leader t2", "lead")]))
for i in (2, 4, 5):
    p.append(states(i, [(0, "term 1", "idle"), (t_ask + 0.9, "term 2", "idle")]))
p.append(pop(t_self, chip(312, 244, 36, "✓ 1", LIME, G)))
for i in (2, 4, 5):
    p.append(send(3, i, t_ask, "vote?", 44))
p.append(during(t_vote, t_s2, txt(180, 126, "one vote", 14, LW, weight=600) + txt(180, 146, "per term", 14, LW, weight=600)))
p.append(during(t_mem, t_s2, txt(180, 172, "saved to disk", 13, LIME, weight=600)))
p.append(send(2, 3, t_s2, "yes", 34, LIME))
p.append(send(4, 3, t_s4, "yes", 34, LIME))
p.append(during(t_s2 + 0.9, t_s4 + 0.9, bold(180, 140, "2 of 5", 22, LW)))
p.append(during(t_s4 + 0.9, t_lead, bold(180, 140, "3 of 5", 22, LIME)))
p.append(fade(t_three, txt(180, 164, "a majority", 14, LIME, weight=600)))
p.append(pop(t_lead, bold(180, 126, "S3 leads", 20, LIME)))
for i in (2, 4, 5):
    p.append(send(3, i, t_hb, "beat", 36, LIME, G, 0.9))
for i in (2, 4, 5):
    cx, cy = POS[i]
    p.append(pop(t_rest + 0.2, bold(cx + 40, cy - 16, "✓", 16, LIME)))
p.append(caption("one vote each, so one winner", t_rest + 0.5, y=292, fs=13))
figs["Votes"] = p

# ---------- 9. Commit ----------
t_leads = T(9, "S3 leads", 0.3)
t_add = T(9, "adds block", 1.5)
t_send = T(9, "sends it out", 3.5)
t_s2 = T(9, "S2 stores it", 5.0)
t_s4 = T(9, "S4 stores it", 7.0)
t_done = T(9, "block is committed", 10.0)
t_leave = T(9, "leave for the network", 12.0)
t_two = T(9, "Two servers can be down", 13.5)
t_three = T(9, "three down", 16.0)
NOB = AFTER[3][-1]
p = [txt(38, 14, "server", 12, MUT), txt(194, 14, "log: blocks", 12, MUT), txt(318, 14, "copies", 12, MUT)]
p.append(rowname(1, "dead") + rowname(2) + rowname(3, "lead") + rowname(4) + rowname(5))
for i in range(1, 6):
    for k, b in enumerate(AFTER[i][:2]):
        p.append(cell(i, k, str(b), "done" if i != 1 else "slot"))
    p.append(cell(i, 2, "", "slot"))
p.append(g("out", t_done, pop(t_add, cell(3, 2, str(NOB), "wait"))))
for i, t in ((2, t_s2), (4, t_s4)):
    y = rowy(i)
    body = cell(i, 2, str(NOB), "wait")
    p.append(g("out", t_done + 0.2 * (i == 4), move(max(t_send, t - 0.9), t - 0.5, 0, rowy(3) - y, body, dur=0.6)))
for i in (2, 3, 4):
    p.append(pop(t_done + 0.1 * i, cell(i, 2, str(NOB), "done")))
p.append(during(t_add + 0.3, t_s2, bold(318, 118, "1 of 5", 16, LW)))
p.append(during(t_s2, t_s4, bold(318, 118, "2 of 5", 16, LW)))
p.append(fade(t_s4, bold(318, 118, "3 of 5", 16, LIME)))
p.append(pop(t_done, txt(318, 134, "committed", 12, LIME, weight=600)))
p.append(pop(t_leave, chip(280, 236, 106, "to network →", LIME, G, 12, 24)))
p.append(pop(t_two, txt(318, rowy(1) + 21, "down", 13, CORAL, weight=600) + txt(318, rowy(5) + 21, "down", 13, CORAL, weight=600)))
p.append(during(t_two, t_three, caption("2 down: 3 left, still commits", t_two, y=270)))
p.append(pop(t_three, rect(10, rowy(4), 56, CELL_H, G, 8, CORAL, 2.5, True) + bold(38, rowy(4) + 21, "S4", 15, CORAL)
             + txt(318, rowy(4) + 21, "down", 13, CORAL, weight=600)))
p.append(caption("3 down: no majority, it stops", t_three + 0.5, CORAL, y=270))
p.append(fade(t_three + 0.9, txt(180, 290, "a majority must be able to answer", 13, MUT)))
figs["Commit"] = p

# ---------- 10. Cut off ----------
t_back = T(10, "restarts", 0.3)
t_cable = T(10, "cable breaks", 0.5)
t_think = T(10, "still thinks", 2.5)
t_add = T(10, "adds a block", 3.5)
t_two = T(10, "Only two servers", 4.5)
t_never = T(10, "never commits", 6.0)
t_s2 = T(10, "S2 wins", 8.0)
t_own = T(10, "commits a block of its own", 10.0)
t_both = T(10, "Two leaders", 11.5)
t_only = T(10, "only one can", 13.0)
CUTY = 176


def cutline(t):
    return fade(t, line(8, CUTY, 352, CUTY, CORAL, 3.5, True) + cross(336, CUTY, 8) + bold(180, CUTY - 8, "cut", 13, CORAL))


def side_link():
    return link(1, 2) + link(5, 1) + link(3, 4)


p = [side_link(), g("out", t_cable, link(2, 3) + link(4, 5))]
p.append(cutline(t_cable))
p.append(states(1, [(0, "crashed", "dead"), (t_back + 0.5, "term 2", "idle"), (t_s2 + 0.9, "term 3", "idle")]))
p.append(states(2, [(0, "term 2", "idle"), (t_s2, "asks votes", "cand"), (t_s2 + 0.9, "leader t3", "lead")]))
p.append(states(5, [(0, "term 2", "idle"), (t_s2 + 0.9, "term 3", "idle")]))
p.append(node(3, "leader t2", "lead") + node(4, "term 2"))
p.append(during(t_think, t_two - 0.3, bold(180, 228, "still leads?", 13, LW)))
p.append(pop(t_add, blk(POS[3][0], POS[3][1] + 38, NAME_A, "wait")))
p.append(send(3, 4, t_add + 0.3, "104 A", 46, LW, G, 0.7))
p.append(pop(t_add + 1.1, blk(POS[4][0], POS[4][1] + 38, NAME_A, "wait")))
p.append(pop(t_two, chip(180, 224, 64, "2 of 5", CORAL, INK, 13, 24)))
p.append(pop(t_never, cross(POS[3][0] + 42, POS[3][1] + 38, 7) + cross(POS[4][0] - 42, POS[4][1] + 38, 7)))
for b in (1, 5):
    p.append(send(2, b, t_s2, "vote?", 44))
p.append(pop(t_own, blk(POS[1][0] + 70, POS[1][1], NAME_B) + blk(POS[2][0], POS[2][1] + 38, NAME_B)
             + blk(POS[5][0], POS[5][1] + 38, NAME_B)))
p.append(fade(t_own + 0.4, txt(180, 108, "3 of 5", 16, LIME, weight=600) + txt(180, 128, "committed", 13, LIME)))
p.append(during(t_both, t_only - 0.3, txt(180, 292, "two leaders, two terms", 14, LW, weight=600)))
p.append(caption("only the side of three finishes", t_only, y=292))
figs["CutOff"] = p

# ---------- 11. Old leader ----------
t_heal = T(11, "cable heals", 0.3)
t_beat = T(11, "sends a heartbeat", 1.5)
t_ans = T(11, "answers with term three", 4.0)
t_step = T(11, "steps down", 6.0)
t_over = T(11, "overwrites", 8.0)
t_nobody = T(11, "Nobody outside", 10.0)
t_fence = T(11, "fencing token", 12.0)
p = [side_link(), fade(t_heal, link(2, 3) + link(4, 5))]
p.append(g("out", t_heal + 0.4, line(8, CUTY, 352, CUTY, CORAL, 3.5, True) + cross(336, CUTY, 8) + bold(180, CUTY - 8, "cut", 13, CORAL)))
p.append(node(1, "term 3") + node(2, "leader t3", "lead") + node(5, "term 3"))
p.append(states(3, [(0, "leader t2", "lead"), (t_step, "follower t3", "idle")]))
p.append(states(4, [(0, "term 2", "idle"), (t_over, "term 3", "idle")]))
for n in (1, 2, 5):
    at = (POS[1][0] + 70, POS[1][1]) if n == 1 else (POS[n][0], POS[n][1] + 38)
    p.append(blk(*at, NAME_B))
p.append(g("out", t_over + 0.5, blk(POS[3][0], POS[3][1] + 38, NAME_A, "wait") + blk(POS[4][0], POS[4][1] + 38, NAME_A, "wait")))
p.append(send(3, 2, t_beat, "term 2", 50, LW, G, 1.0))
p.append(pop(t_beat + 1.2, cross(POS[2][0] - 46, POS[2][1] + 24, 7)))
p.append(send(2, 3, t_ans, "term 3", 50, CORAL, INK, 1.0))
p.append(pop(t_step, bold(180, 232, "stands down", 13, LIME)))
p.append(send(2, 3, t_over, "104 B", 46, LIME, G, 0.8))
p.append(send(2, 4, t_over + 0.2, "104 B", 46, LIME, G, 0.8))
p.append(fade(t_over + 1.0, blk(POS[3][0], POS[3][1] + 38, NAME_B) + blk(POS[4][0], POS[4][1] + 38, NAME_B)))
p.append(during(t_nobody, t_fence, chip(180, 122, 118, "A never left", P, LW, 13, 28, LIME)))
p.append(fade(t_fence, chip(180, 122, 110, "like a fence", P, LIME, 13, 28, LIME)))
p.append(caption("an old term is told to step down", t_fence + 0.5, y=292))
figs["OldLeader"] = p

# ---------- 12. A stale server cannot win ----------
t_could = T(12, "missed blocks", 0.5)
t_take = T(12, "take over", 2.0)
t_no = T(12, "refuses to vote", 3.5)
t_three = T(12, "sits on three", 7.0)
t_need = T(12, "needs three votes", 8.5)
t_share = T(12, "share a server", 10.5)
t_toy = T(12, "In our toy", 12.0)
t_off = T(12, "Without this rule", 14.0)
t_on = T(12, "With it", 17.0)
LOG = {1: 3, 2: 3, 3: 3, 4: 3, 5: 2}
p = [rowname(1, top=14) + rowname(2, top=14) + rowname(3, "dead", top=14) + rowname(4, top=14)]
p.append(g("out", t_take, rowname(5, top=14)) + fade(t_take, rowname(5, "cand", top=14)))
for i in range(1, 6):
    for k in range(LOG[i]):
        p.append(cell(i, k, str(101 + k), "done" if i != 3 else "slot", top=14))
p.append(pop(t_could, cell(5, 2, "none", "lost", top=14)))
for i in (1, 2, 4):
    body = chip(306, rowy(i, 14) + 16, 50, "vote?", LW, G, 12, 22)
    p.append(g("out", t_no + 0.3, move(t_take + 0.3, t_take + 0.35, 0, rowy(5, 14) - rowy(i, 14), body, dur=0.8)))
    p.append(pop(t_no + 0.4, chip(306, rowy(i, 14) + 16, 56, "no ✗", CORAL, INK, 13, 26)))
p.append(pop(t_three, "".join(rect(cellx(2) - 4, rowy(i, 14) - 4, CELL_W + 8, CELL_H + 8, "none", 9, LW, 3) for i in (1, 2, 4))))
p.append(pop(t_need, chip(306, rowy(5, 14) + 16, 86, "1 of 5", CORAL, INK, 13, 26)))
p.append(during(t_share, t_toy, txt(180, 238, "any 3 votes include a holder", 14, LIME, weight=600)))
p.append(fade(t_toy + 0.35, txt(180, 232, f"toy: {RUNS} runs with crashes and cuts", 13, MUT)))
for label, v, t, y in (("rule off", LOST, t_off, 242), ("rule on", 0, t_on, 268)):
    p.append(fade(t, txt(14, y + 16, label, 13, LW, "start", 600) + rect(92, y, 196, 22, P, 5, MID)))
    if v:
        p.append(g("grow", t + 0.3, rect(92, y, 196 * v / RUNS, 22, CORAL, 5)))
    p.append(fade(t + 0.9, bold(348, y + 16, f"{v} lost", 13, CORAL if v else LIME, "end")))
figs["StaleVote"] = p

# ---------- 13. Counting old blocks (the paper's Figure 8) ----------
t_find = T(13, "older block", 1.0)
t_copy = T(13, "copies it", 2.5)
t_crash = T(13, "then crashes", 4.5)
t_missed = T(13, "server that missed", 6.0)
t_over = T(13, "overwrite it", 8.0)
t_so = T(13, "So Raft", 9.5)
t_once = T(13, "Once one of those", 12.0)
t_safe = T(13, "safe too", 14.0)
t_win = t_missed + 1.0          # S5 wins and overwrites while the words say so
t_reset = t_once - 0.8          # then the picture goes back, to show Raft's rule
TOP = 30
p = [txt(38, 18, "server", 12, MUT), txt(cellx(0) + 25, 18, "1", 12, MUT), txt(cellx(1) + 25, 18, "2", 12, MUT),
     txt(cellx(2) + 25, 18, "3", 12, MUT)]
p.append(g("out", t_crash + 0.1, rowname(1, "lead", TOP)) + during(t_crash, t_reset, rowname(1, "dead", TOP))
         + fade(t_reset + 0.3, rowname(1, "lead", TOP)))
p.append(rowname(2, top=TOP) + rowname(3, top=TOP) + rowname(4, top=TOP))
p.append(g("out", t_missed + 0.2, rowname(5, top=TOP)) + during(t_missed, t_reset, rowname(5, "lead", TOP))
         + fade(t_reset + 0.3, rowname(5, "idle", TOP)))
for i in range(1, 6):
    p.append(cell(i, 0, "t1", "t1", TOP))
p.append(cell(1, 1, "t2", "t2", TOP) + cell(2, 1, "t2", "t2", TOP))
p.append(cell(5, 1, "t3", "t3", TOP))
p.append(during(t_find, t_copy, txt(cellx(2) + 58, rowy(1, TOP) + 21, "S1 leads, t4", 13, LIME, weight=600)))
body = cell(3, 1, "t2", "t2", TOP)
p.append(move(t_copy, t_copy + 0.05, 0, rowy(1, TOP) - rowy(3, TOP), body, dur=0.8))
p.append(during(t_copy + 0.9, t_crash, bold(312, rowy(2, TOP) + 21, "3 of 5", 16, LW)))
p.append(during(t_missed + 0.4, t_reset, txt(312, rowy(5, TOP) - 2, "leads t5", 13, CORAL, weight=600)))
for i in (1, 2, 3, 4):
    body = cell(i, 1, "t3", "t3", TOP)
    p.append(during(t_win + 0.12 * i, t_reset, move(t_win + 0.12 * i, t_win + 0.12 * i + 0.05, 0, rowy(5, TOP) - rowy(i, TOP), body, dur=0.6)))
p.append(during(t_win + 0.9, t_reset, txt(312, rowy(2, TOP) + 21, "t2 lost", 14, CORAL, weight=600)))
p.append(during(t_so, t_once - 0.3, txt(180, 246, "old-term copies do not count", 14, CORAL, weight=600)))
for i in (1, 2, 3):
    p.append(pop(t_once + 0.3 * i, cell(i, 2, "t4", "t4", TOP)))
p.append(during(t_once + 1.3, t_safe, bold(312, rowy(2, TOP) + 21, "3 of 5", 16, LIME)))
p.append(pop(t_safe, "".join(rect(cellx(1) - 3, rowy(i, TOP) - 3, CELL_W + 6, CELL_H + 6, "none", 8, LIME, 3) for i in (1, 2, 3))
             + txt(312, rowy(2, TOP) + 21, "safe", 16, LIME, weight=600)))
p.append(pop(t_safe + 0.4, chip(312, rowy(5, TOP) + 16, 74, "cannot win", CORAL, INK, 12, 26)))
p.append(fade(t_reset + 0.3, txt(312, rowy(4, TOP) + 21, "Raft's rule", 12, LIME, weight=600)))
p.append(fade(t_once, txt(180, 246, "a block of this term, on three", 14, LIME, weight=600)))
p.append(caption("count only your own term's blocks", t_safe + 0.6, y=278))
figs["OldEntry"] = p

# ---------- 14. Optimism's conductor ----------
t_tool = T(14, "conductor tool", 1.0)
t_pick = T(14, "choose the active", 3.0)
t_record = T(14, "records each new block", 5.0)
t_cannot = T(14, "cannot send one out", 8.5)
t_trust = T(14, "trusts its machines", 10.0)
t_fail = T(14, "rides out one failure", 11.5)
t_etcd = T(14, "etcd", 13.5)
t_design = T(14, "System Design", 16.0)
XS = {1: 64, 2: 180, 3: 296}


def seq(i, sub, state="idle"):
    cx = XS[i]
    fill, stroke, ink, dash = {"idle": (P, MID, LW, False), "lead": (LIME, LIME, G, False),
                               "dead": (G, CORAL, CORAL, True)}[state]
    return rect(cx - 50, 60, 100, 52, fill, 11, stroke, 2.5, dash) + bold(cx, 82, f"S{i}", 16, ink) + bold(cx, 101, sub, 13, ink)


def seq_states(i, steps):
    out = ""
    for k, (t, sub, state) in enumerate(steps):
        inner = seq(i, sub, state)
        if k:
            inner = fade(t, inner)
        if k + 1 < len(steps):
            inner = g("out", steps[k + 1][0], inner)
        out += inner
    return out


p = [fade(t_tool, txt(180, 20, "op-conductor: one per sequencer", 13, LIME, weight=600))]
p.append(seq_states(1, [(0, "waiting", "idle"), (t_pick, "active", "lead"), (t_fail + 0.3, "down", "dead")]))
p.append(seq_states(2, [(0, "waiting", "idle"), (t_pick, "standby", "idle"), (t_fail + 1.2, "active", "lead")]))
p.append(seq_states(3, [(0, "waiting", "idle"), (t_pick, "standby", "idle")]))
for i in (1, 2, 3):
    p.append(line(XS[i], 112, XS[i], 158, MID, 2))
p.append(rect(14, 158, 332, 58, P, 12, LW, 2) + txt(180, 176, "Raft log: latest block", 13, MUT, weight=600))
p.append(pop(t_record, blk(64, 198, "104")))
p.append(pop(t_record + 0.5, blk(180, 198, "104")) + pop(t_record + 0.8, blk(296, 198, "104")))
p.append(g("out", t_cannot, move(t_record + 1.3, t_record + 1.35, 0, 40, chip(64, 42, 70, "block →", LIME, G, 12, 22), dur=0.7)))
p.append(during(t_cannot - 0.3, t_fail, chip(180, 42, 74, "block ✗", CORAL, INK, 12, 22)))
p.append(during(t_cannot + 0.2, t_fail, txt(180, 136, "not leader", 13, CORAL, weight=600)))
p.append(fade(t_trust, txt(180, 238, "not built for lying nodes", 13, MUT)))
p.append(pop(t_fail + 1.2, txt(180, 136, "term 2", 14, LIME, weight=600)))
p.append(fade(t_fail + 1.6, txt(180, 260, "3 servers: 1 may fail", 14, LIME, weight=600)))
p.append(fade(t_etcd, chip(180, 280, 180, "etcd runs Raft too", P, LW, 13, 24, MID)))
figs["Conductor"] = p

# ---------- 15. Raft or Tendermint ----------
t_raft = T(15, "Raft expects", 0.3)
t_need = T(15, "needs a majority", 2.5)
t_tm = T(15, "Tendermint", 4.5)
t_lie = T(15, "some validators to lie", 7.0)
t_power = T(15, "more than two thirds", 9.0)
t_twice = T(15, "votes twice", 11.0)
t_one = T(15, "one team", 13.0)
t_trust = T(15, "may not trust", 15.0)
p = [fade(t_raft, rect(10, 10, 162, 220, P, 12, LIME, 2) + bold(91, 36, "Raft", 18, LIME)
          + txt(91, 56, "crashes only", 13, MUT))]
DOTS = [(46, 90), (91, 78), (136, 90), (68, 126), (114, 126)]
for n, (x, y) in enumerate(DOTS):
    p.append(fade(t_raft + 0.1 * n, circle(x, y, 15, G, MID, 2.5) + bold(x, y + 5, f"S{n + 1}", 12, LW)))
for n in (0, 1, 2):
    x, y = DOTS[n]
    p.append(pop(t_need + 0.3 * n, circle(x, y, 15, LIME) + bold(x, y + 5, f"S{n + 1}", 12, G)))
p.append(pop(t_need + 1.0, txt(91, 170, "3 of 5", 17, LIME, weight=600)))
p.append(fade(t_need + 1.4, txt(91, 190, "2 may crash", 13, LW)))
p.append(fade(t_tm, rect(188, 10, 162, 220, P, 12, LW, 2) + bold(269, 36, "Tendermint", 17, LW)))
p.append(fade(t_lie, txt(269, 56, "some may lie", 13, CORAL, weight=600)))
VD = [(232, 90), (306, 90), (232, 134), (306, 134)]
for n, (x, y) in enumerate(VD):
    p.append(fade(t_tm + 0.1 * n, circle(x, y, 15, G, MID, 2.5) + bold(x, y + 5, f"V{n + 1}", 12, LW)))
p.append(pop(t_lie + 0.4, circle(*VD[3], 15, CORAL) + bold(VD[3][0], VD[3][1] + 5, "V4", 12, INK)))
for n in (0, 1, 2):
    x, y = VD[n]
    p.append(pop(t_power + 0.25 * n, circle(x, y, 15, LIME) + bold(x, y + 5, f"V{n + 1}", 12, G)))
p.append(pop(t_power + 0.9, txt(269, 170, "over 2/3 of power", 14, LIME, weight=600)))
p.append(fade(t_power + 1.4, txt(269, 190, "under 1/3 may lie", 13, LW)))
p.append(fade(t_twice, txt(269, 208, "prevote,", 13, MUT) + txt(269, 224, "then precommit", 13, MUT)))
p.append(pop(t_one, chip(91, 213, 130, "one team", LIME, G, 14, 26)))
p.append(pop(t_trust, chip(180, 258, 270, "no shared trust? use BFT", CORAL, INK, 14, 34)))
figs["TwoKinds"] = p

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
for name, parts in figs.items():
    svg = "\n".join(x for x in parts if x)
    assert "{" not in svg and "}" not in svg, name
    for tag in re.findall(r"<[a-z]+[^>]*>", svg):
        assert tag.count("class=") <= 1 and tag.count("style=") <= 1, (name, tag)
    with open(os.path.join(OUT, name + ".astro"), "w") as f:
        f.write(svg + "\n")
print("wrote", len(figs), "figures", "with word timings" if CARDS else "with placeholder timings")
